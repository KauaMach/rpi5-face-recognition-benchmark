#!/usr/bin/env python3
"""Acurácia por trilha no vídeo (E4/E5a/E5; F8-T2): FNIR e FPIR por trilha nas sessões de teste do ChokePoint (D35).

Uso: python tools/acuracia_video.py --config "scrfd500m ort fp32 mbf ort fp32" --entrada 640x480 --K 1 --tau 0.4 \
        --saida resultados/E4acc_<data> [--rotulo e4_ref] [--threads 8]
Roda o pipeline sequencial sobre P1E_S2_C1, P1E_S3_C1 e P1E_S4_C1 inteiras (uma volta, sem janela de tempo, sem
medir tempo), com a galeria do vídeo (~/tcc-dados/galerias/<extrator>_<motor>_<precisao>.npz, feita no Pi) e o τ dado.
As decisões não dependem do tempo nem do modo (I9), por isso rodam no notebook (D35). Grava
<saida>/trilhas_<rotulo>.csv (uma linha por trilha) e acrescenta o resumo em <saida>/resumo.csv: trilhas com pessoa
conhecida e desconhecida, FNIR e FPIR por trilha com IC95% (bootstrap das trilhas, 10.000, semente 20261129).
"""
import argparse
import csv
from pathlib import Path

import numpy as np

from frpi.bench import fabrica
from frpi.config import RAIZ_REPO, caminhos
from frpi.gallery import Galeria
from frpi.manifest import git_commit
from frpi.pipeline import video

ap = argparse.ArgumentParser()
ap.add_argument("--config", required=True, help="detector motor prec extrator motor prec")
ap.add_argument("--entrada", default="640x480")
ap.add_argument("--K", type=int, default=1)
ap.add_argument("--tau", type=float, required=True)
ap.add_argument("--saida", type=Path, required=True)
ap.add_argument("--rotulo", required=True)
ap.add_argument("--threads", type=int, default=8)
ap.add_argument("--sessoes", default="2,3,4")
a = ap.parse_args()
d, md, pd_, e, me, pe = a.config.split()
L, A = map(int, a.entrada.split("x"))
C = caminhos()
import json  # noqa: E402
ck_cfg = json.loads((RAIZ_REPO / "configs" / "splits" / "chokepoint.json").read_text())
conhecidas = set(ck_cfg["conhecidas"])
z = np.load(C["dados"] / "galerias" / f"{e}_{me}_{pe}.npz")
T, ids = z["templates"], z["ids"].tolist()


class _Nada:
    def linha(self, it, tempos):
        pass

    def fechar(self):
        pass


linhas = []
for s in map(int, a.sessoes.split(",")):
    seq = f"P1E_S{s}_C1"
    quadros, gts, nums = video.carregar_trecho(C["dados"] / "chokepoint" / "ex", seq)
    r = video.rodar(lambda: fabrica.criar(d, md, pd_, a.threads, entrada=(L, A)),
                    lambda: video.Decisor(fabrica.criar(e, me, pe, a.threads), Galeria(T, ids), a.tau),
                    _Nada, quadros, gts, nums, 0, 0, a.K, max_quadros=len(quadros))
    for x in video.avaliar_trilhas(r["gt_trilha"], r["decisao"], ids, conhecidas):
        linhas.append({"seq": seq, **x})
    print(f"{a.rotulo} {seq}: {len(quadros)} quadros, {r['extracoes_medidas']} extrações, {len(r['gt_trilha'])} trilhas", flush=True)
a.saida.mkdir(parents=True, exist_ok=True)
with open(a.saida / f"trilhas_{a.rotulo}.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(linhas[0])); w.writeheader(); w.writerows(linhas)
rng = np.random.default_rng(20261129)


def taxa_ic(v):
    v = np.asarray(v, float)
    if len(v) == 0:
        return float("nan"), float("nan"), float("nan")
    b = rng.choice(v, size=(10_000, len(v))).mean(1)
    return float(v.mean()), float(np.percentile(b, 2.5)), float(np.percentile(b, 97.5))


com_gt = [x for x in linhas if x["pessoa"]]
conh = [x for x in com_gt if x["conhecida"]]
desc = [x for x in com_gt if not x["conhecida"]]
fnir = taxa_ic([0 if x["acerto"] else 1 for x in conh])
fpir = taxa_ic([0 if x["decisao"] in ("desconhecido", "sem_extracao") else 1 for x in desc])
res = {"rotulo": a.rotulo, "config": a.config, "entrada": a.entrada, "K": a.K, "tau": a.tau, "trilhas": len(linhas),
       "trilhas_sem_gt": len(linhas) - len(com_gt), "trilhas_conhecidas": len(conh), "trilhas_desconhecidas": len(desc),
       "fnir_trilha": round(fnir[0], 4), "fnir_ic95_lo": round(fnir[1], 4), "fnir_ic95_hi": round(fnir[2], 4),
       "fpir_trilha": round(fpir[0], 4), "fpir_ic95_lo": round(fpir[1], 4), "fpir_ic95_hi": round(fpir[2], 4),
       "git_commit": git_commit() or ""}
novo = not (a.saida / "resumo.csv").exists()
with open(a.saida / "resumo.csv", "a", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(res)); w.writeheader() if novo else None; w.writerow(res)
print(res)
