"""Pipeline de vídeo no ChokePoint (plano §2.1, F5-T3, F5-T4, F8-T1): sequencial e paralelo (O3), com rastreio (O2).

Quadros: um trecho de uma sequência (P1E_S<s>_C1), decodificado e reduzido para 640×480 na carga (a "câmera" entrega
640×480; não entra no tempo), em RAM (D7). O laço repete o trecho até completar a janela e reinicia o rastreador a
cada volta (F8-T1). A acurácia por trilha usa só a primeira volta.

Etapas por quadro (vocabulário da §7.2): det_pre, det_inf, det_pos, rastreio, alinh, [fila], ext_pre, ext_inf,
ext_pos, busca, decisao e quadro (latência do quadro: do início no processo de detecção ao fim no de extração).
Em cada extração, o embedding entra na trilha e a identidade da trilha é decidida sobre a média renormalizada dos
embeddings da trilha (busca top-1 e τ). Sem O2, K = 1 (extrai todo rosto em todo quadro); com O2, K > 1.
O3: dois processos ligados por uma fila (multiprocessing, fork), fixados em núcleos por sched_setaffinity: o de
detecção faz detecção, rastreio e alinhamento; o de extração faz extração, busca e decisão (RF8).
"""
from __future__ import annotations

import multiprocessing as mp
import os
import time
from collections import Counter

import cv2
import numpy as np

from frpi.align import alinhar
from frpi.gallery import DESCONHECIDO, Galeria, template
from frpi.io.chokepoint import ler_groundtruth
from frpi.track import Rastreador

TAM = (640, 480)
ETAPAS_DET = ("det_pre", "det_inf", "det_pos", "rastreio", "alinh")
ETAPAS_EXT = ("ext_pre", "ext_inf", "ext_pos", "busca", "decisao")


def carregar_trecho(raiz, seq: str, n_max: int | None = None, tam=TAM):
    """(quadros 640×480 BGR, gt por quadro [(pessoa, centro dos olhos em 640×480)], números dos quadros)."""
    gt = ler_groundtruth(raiz / "groundtruth" / f"{seq}.xml")
    nums = sorted(gt)[:n_max] if n_max else sorted(gt)
    sx, sy = tam[0] / 800.0, tam[1] / 600.0
    quadros, gts = [], []
    for q in nums:
        img = cv2.imread(str(raiz / "quadros" / seq / f"{q:08d}.jpg"))
        quadros.append(cv2.resize(img, tam, interpolation=cv2.INTER_AREA))
        gts.append([(o.pessoa, ((o.esq[0] + o.dir[0]) / 2 * sx, (o.esq[1] + o.dir[1]) / 2 * sy)) for o in gt[q]])
    return quadros, gts, nums


def segmentos(nums: list[int]) -> list[int]:
    """Índices (na lista) onde começa um segmento novo: lacuna na numeração dos quadros (F2-T3)."""
    return [0] + [i for i in range(1, len(nums)) if nums[i] - nums[i - 1] > 1]


def _gt_da_caixa(caixa, gts):
    for pessoa, (cx, cy) in gts:
        if caixa[0] <= cx <= caixa[2] and caixa[1] <= cy <= caixa[3]:
            return pessoa
    return None


class Decisor:
    """Lado da extração: embeddings por trilha, busca e decisão (sequencial ou processo B do O3)."""

    def __init__(self, extrator, galeria: Galeria, tau: float):
        self.ext, self.gal, self.tau = extrator, galeria, tau
        self.embs: dict[tuple[int, int], list] = {}
        self.decisao: dict[tuple[int, int], tuple[int, float]] = {}

    def processar(self, volta: int, recortes: list[tuple[int, np.ndarray]]):
        t = dict.fromkeys(ETAPAS_EXT, 0)
        for tid, rec in recortes:
            e, te = self.ext.extrair(rec)
            for k, v in te.items():
                t[k] += v
            b0 = time.perf_counter_ns()
            chave = (volta, tid)
            self.embs.setdefault(chave, []).append(e)
            i1, s1, _, _ = self.gal.buscar(template(np.stack(self.embs[chave])))
            b1 = time.perf_counter_ns()
            self.decisao[chave] = (i1 if s1 >= self.tau else DESCONHECIDO, s1)
            t["busca"] += b1 - b0
            t["decisao"] += time.perf_counter_ns() - b1
        return t


class Detectando:
    """Lado da detecção: detecção, rastreio e alinhamento; guarda o groundtruth das trilhas da 1ª volta."""

    def __init__(self, detector, K: int):
        self.det, self.K = detector, K
        self.rastreador = Rastreador(K=K)
        self.gt_trilha: dict[int, Counter] = {}

    def nova_volta(self):
        self.rastreador.reiniciar()

    def processar(self, q: int, img: np.ndarray, gts, primeira_volta: bool):
        caixas, _, pontos, tempos = self.det.detectar(img)
        t = dict(tempos)
        r0 = time.perf_counter_ns()
        assoc = self.rastreador.atualizar(q, caixas)
        t["rastreio"] = time.perf_counter_ns() - r0
        a0 = time.perf_counter_ns()
        recortes = [(tid, alinhar(img, pontos[j])) for tid, j, extrair in assoc if extrair]
        t["alinh"] = time.perf_counter_ns() - a0
        if primeira_volta:
            for tid, j, _ in assoc:
                p = _gt_da_caixa(caixas[j], gts)
                self.gt_trilha.setdefault(tid, Counter())[p] += 1
        return t, recortes, len(assoc)


def avaliar_trilhas(gt_trilha: dict, decisao: dict, ids_galeria: list, conhecidas: set) -> list[dict]:
    """Uma linha por trilha da 1ª volta: pessoa (maioria do groundtruth), conhecida?, decisão, escore e acerto."""
    linhas = []
    for tid, cont in sorted(gt_trilha.items()):
        votos = Counter({p: n for p, n in cont.items() if p is not None})
        pessoa = votos.most_common(1)[0][0] if votos else None
        ident, esc = decisao.get((1, tid), (None, float("nan")))
        nome = ids_galeria[ident] if ident not in (None, DESCONHECIDO) else ("desconhecido" if ident == DESCONHECIDO else "sem_extracao")
        conhecida = pessoa in conhecidas if pessoa else None
        if pessoa is None:
            acerto = None
        elif conhecida:
            acerto = nome == f"ck_{pessoa}"
        else:
            acerto = nome == "desconhecido"
        linhas.append({"tid": tid, "quadros": sum(cont.values()), "quadros_com_gt": sum(votos.values()), "pessoa": pessoa or "",
                       "conhecida": conhecida, "decisao": nome, "escore": round(float(esc), 6) if esc == esc else "", "acerto": acerto})
    return linhas


def _fixar(nucleos):
    if nucleos:
        os.sched_setaffinity(0, set(nucleos))


def _processo_extracao(fila_in, fila_out, cria_decisor, nucleos, cria_escritor):
    """Processo B do O3: extração, busca e decisão; escreve as linhas de tempo do quadro."""
    _fixar(nucleos)
    dec = cria_decisor()
    esc = cria_escritor()
    fila_out.put("pronto")
    while True:
        item = fila_in.get()
        if item is None:
            break
        volta, it, t_ini, t_put, tempos_det, recortes, medir = item
        t_get = time.perf_counter_ns()
        t = dec.processar(volta, recortes)
        fim = time.perf_counter_ns()
        if medir:
            esc.linha(it, {**tempos_det, "fila": t_get - t_put, **t, "quadro": fim - t_ini})
    esc.fechar()
    fila_out.put({"decisao": dec.decisao})


def rodar(cria_detector, cria_decisor, cria_escritor, quadros, gts, nums, duracao_s: float, W: int, K: int,
          paralelo: bool = False, nucleos_det=None, nucleos_ext=None, max_quadros: int | None = None):
    """Roda o pipeline sobre o trecho em laço: W quadros de aquecimento, depois mede até `duracao_s` (ou `max_quadros`).

    `cria_escritor()` devolve um objeto com `linha(it, tempos_ns)` e `fechar()`; no O3 ele é criado no processo de
    extração. O rastreador recomeça em cada segmento do trecho (lacuna na numeração) e em cada volta do laço.
    Devolve contagens do período medido, o groundtruth das trilhas da 1ª volta e as decisões por (volta, trilha).
    """
    ctx = mp.get_context("fork")
    if paralelo:
        fila_in, fila_out = ctx.Queue(maxsize=4), ctx.Queue()
        pb = ctx.Process(target=_processo_extracao, args=(fila_in, fila_out, cria_decisor, nucleos_ext, cria_escritor), daemon=True)
        pb.start()
        _fixar(nucleos_det)
        assert fila_out.get(timeout=300) == "pronto"
        dec = esc = None
    else:
        dec, esc = cria_decisor(), cria_escritor()
    lado = Detectando(cria_detector(), K)
    seg = set(segmentos(nums))
    n, volta, i, it, aquec = len(quadros), 1, 0, 0, 0
    medindo, t_med0 = False, None
    n_ext = n_rostos = 0
    trilhas_med = set()
    while True:
        if i == n:
            i, volta = 0, volta + 1
            lado.nova_volta()
        elif i in seg and i > 0:
            lado.nova_volta()
        if not medindo and aquec >= W:
            medindo, t_med0 = True, time.perf_counter()
        if medindo and ((max_quadros and it >= max_quadros) or (not max_quadros and time.perf_counter() - t_med0 >= duracao_s)):
            break
        t_ini = time.perf_counter_ns()
        tempos_det, recortes, nr = lado.processar(i, quadros[i], gts[i], volta == 1)
        if paralelo:
            fila_in.put((volta, it, t_ini, time.perf_counter_ns(), tempos_det, recortes, medindo))
        else:
            t = dec.processar(volta, recortes)
            if medindo:
                esc.linha(it, {**tempos_det, **t, "quadro": time.perf_counter_ns() - t_ini})
        if medindo:
            it += 1; n_ext += len(recortes); n_rostos += nr
            trilhas_med.update((volta, tid) for tid, _ in recortes)
        else:
            aquec += 1
        i += 1
    if paralelo:
        fila_in.put(None)
        decisao = fila_out.get(timeout=600)["decisao"]
        pb.join(timeout=60)
    else:
        esc.fechar()
        decisao = dec.decisao
    voltas = volta - 1 if (i == 0 and volta > 1) else volta  # o laço pode ter virado sem processar a nova volta
    return {"quadros_medidos": it, "extracoes_medidas": n_ext, "rostos_medidos": n_rostos, "voltas": voltas,
            "trilhas_com_decisao": len(trilhas_med), "gt_trilha": lado.gt_trilha, "decisao": decisao,
            "duracao_medida_s": time.perf_counter() - t_med0 if t_med0 else 0.0}
