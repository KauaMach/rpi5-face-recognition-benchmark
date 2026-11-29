"""Runner do microbenchmark E1 (e do piloto F6 e das resoluções do O1) — plano, F5-T5, F6-T1 e F7-T1.

Uso (no Pi):  python -m frpi.bench.e1 --config configs/e1.yaml --saida resultados/E1_<data>
Orquestrador: sorteia a ordem (config × repetição) com semente; para cada execução espera a temperatura ≤ T₀, lê o
get_throttled antes e depois, roda a execução num processo novo e registra em execucoes.csv; retoma de onde parou
(pula run_id concluído; refaz uma vez o que falhou); mantém o sysmon a 1 Hz; ao fim, junta os CSV e cria FIM.
Execução (processo filho): carrega o modelo (SHA-256 conferido), descarta W iterações e mede M iterações sobre as
entradas fixas de bench_inputs.json, em ciclo, gravando as etapas (det_* ou ext_*) no esquema da §7.2.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import gzip
import json
import os
import random
import resource
import signal
import subprocess
import sys
import time
from pathlib import Path

import cv2
import numpy as np
import yaml

from frpi.config import RAIZ_REPO, caminhos
from frpi.csvio import COLUNAS_DESEMPENHO, COLUNAS_EXECUCOES, EscritorDesempenho
from frpi.telemetry import vcgencmd as vc

EXTRATORES = {"mbf", "edgeface_xs"}


def plato_atingido(amostras: list[tuple[float, float]], janela_s: float = 60.0, limiar_c_min: float = 0.3,
                   duracao_s: float = 180.0) -> bool:
    """D38: platô ocioso. `amostras` = [(t_s, temp_c)], a cada ~5 s. A média móvel de `janela_s` precisa variar menos de
    `limiar_c_min` °C por minuto em todo o intervalo dos últimos `duracao_s` (comparada de minuto em minuto)."""
    if not amostras or amostras[-1][0] - amostras[0][0] < janela_s + duracao_s:
        return False
    t = np.array([a[0] for a in amostras]); v = np.array([a[1] for a in amostras])
    fim = t[-1]

    def media(ate):
        s = (t > ate - janela_s) & (t <= ate)
        return float(v[s].mean())
    pontos = [media(fim - k * 60.0) for k in range(int(duracao_s // 60), -1, -1)]
    return all(abs(b - a) < limiar_c_min for a, b in zip(pontos, pontos[1:]))


def esperar_plato(espera_max_s: float = 1200.0, teto_c: float | None = None, passo_s: float = 5.0):
    """Espera o platô ocioso (D38). Devolve (temperatura de partida, segundos de espera, motivo)."""
    ini, am = time.time(), []
    while True:
        am.append((time.time(), vc.ler_temp_c()))
        if plato_atingido(am):
            motivo = "plato"
            break
        if time.time() - ini >= espera_max_s:
            motivo = "espera_maxima"
            break
        time.sleep(passo_s)
    t0 = am[-1][1]
    if teto_c is not None and t0 > teto_c:
        motivo += ";partida_quente"
    return t0, time.time() - ini, motivo


def agora():
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="milliseconds")


def entradas(modelo: str, n: int):
    """Imagens inteiras (detectores) ou recortes 112×112 (extratores) de bench_inputs.json, em RAM."""
    C = caminhos()
    arqs = json.loads((RAIZ_REPO / "configs" / "splits" / "bench_inputs.json").read_text())["arquivos"][:n]
    if modelo in EXTRATORES:
        rec = [C["dados"] / "recortes" / "lfw" / Path(a).with_suffix(".png") for a in arqs]
        return [cv2.imread(str(p)) for p in rec if p.exists()]
    return [cv2.imread(str(C["dados"] / "lfw_sk" / "lfw_home" / a)) for a in arqs]


def executar_video(cfg: dict, prot: dict, run_id: str, rep: int, saida: Path) -> None:
    """Uma execução do pipeline de vídeo (E4, E5a, E5; F8): trecho do ChokePoint em RAM, janela por tempo."""
    from frpi import manifest
    from frpi.bench import fabrica
    from frpi.gallery import Galeria
    from frpi.pipeline import video
    C = caminhos()
    det_cfg = (cfg["detector"], cfg["motor_det"], cfg["prec_det"])
    ext_cfg = (cfg["extrator"], cfg["motor_ext"], cfg["prec_ext"])
    paralelo = bool(cfg.get("paralelo", False))
    nd = int(cfg.get("nucleos_det", 2))
    thr_det, thr_ext = (nd, 4 - nd) if paralelo else (int(cfg["threads"]), int(cfg["threads"]))
    entrada = tuple(cfg.get("entrada", [640, 480]))
    arqs = fabrica.arquivos(*det_cfg, entrada) + fabrica.arquivos(*ext_cfg)
    shas = fabrica._shas()
    mods = {str(a): (str(a), shas.get(str(a.relative_to(C["modelos"])), "")) for a in arqs}
    gal_arq = C["dados"] / "galerias" / f"{ext_cfg[0]}_{ext_cfg[1]}_{ext_cfg[2]}.npz"
    man = manifest.coletar(run_id, prot["exp_id"], {"config": cfg, "protocolo": prot, "rep": rep}, mods,
                           splits=[str(RAIZ_REPO / "configs" / "splits" / "chokepoint.json")],
                           condicoes={"cooler": prot.get("cooler", "ativo")}, medicao=prot.get("medicao", True))
    ck = C["dados"] / "chokepoint" / "ex"
    quadros, gts, nums = video.carregar_trecho(ck, cfg["seq"], cfg.get("n_quadros"))
    z = np.load(gal_arq)
    T, ids = z["templates"], z["ids"].tolist()
    tau = float(cfg["tau"])
    spin = int(cfg.get("spinning", prot.get("spinning", 1)))
    otim = cfg.get("otimizacoes", "nenhuma")
    base = {"exp_id": prot["exp_id"], "run_id": run_id, "rep": rep, "modelo": f"{det_cfg[0]}+{ext_cfg[0]}", "extrator": ext_cfg[0],
            "motor": f"{det_cfg[1]}+{ext_cfg[1]}", "precisao": f"{det_cfg[2]}+{ext_cfg[2]}",
            "threads": f"{thr_det}+{thr_ext}" if paralelo else thr_det, "entrada": f"{entrada[0]}x{entrada[1]}",
            "n_galeria": len(ids), "otimizacoes": otim, "cooler": prot.get("cooler", "ativo")}
    arq_brutos = saida / "brutos" / f"{run_id}.csv.gz"
    arq_brutos.unlink(missing_ok=True)

    class _Esc:
        def __init__(self):
            self.w = EscritorDesempenho(arq_brutos)

        def linha(self, it, tempos):
            ts = f"{time.time():.6f}"
            for etapa, ns in tempos.items():
                self.w.escrever(**base, iter=it, etapa=etapa, ns=ns, timestamp=ts)

        def fechar(self):
            self.w.fechar()

    def cria_det():
        return fabrica.criar(*det_cfg, thr_det, entrada=entrada, spinning=spin)

    def cria_dec():
        return video.Decisor(fabrica.criar(*ext_cfg, thr_ext, spinning=spin), Galeria(T, ids), tau)

    r = video.rodar(cria_det, cria_dec, _Esc, quadros, gts, nums, float(prot.get("duracao_s", 70)), int(prot["W"]),
                    int(cfg.get("K", 1)), paralelo=paralelo, nucleos_det=list(range(nd)) if paralelo else None,
                    nucleos_ext=list(range(nd, 4)) if paralelo else None, max_quadros=cfg.get("max_quadros"))
    import json as _json
    conhecidas = set(_json.loads((RAIZ_REPO / "configs" / "splits" / "chokepoint.json").read_text())["conhecidas"])
    linhas = video.avaliar_trilhas(r["gt_trilha"], r["decisao"], ids, conhecidas)
    (saida / "trilhas").mkdir(exist_ok=True)
    with open(saida / "trilhas" / f"{run_id}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["tid", "quadros", "quadros_com_gt", "pessoa", "conhecida", "decisao", "escore", "acerto"])
        w.writeheader(); w.writerows(linhas)
    rss = (resource.getrusage(resource.RUSAGE_SELF).ru_maxrss + resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss) / 1024
    man["observacoes"] = {"rss_pico_mb": rss, "n_quadros_trecho": len(quadros), "quadros_medidos": r["quadros_medidos"],
                         "extracoes_medidas": r["extracoes_medidas"], "rostos_medidos": r["rostos_medidos"],
                         "trilhas_com_decisao": r["trilhas_com_decisao"], "voltas": r["voltas"],
                         "duracao_medida_s": r["duracao_medida_s"], "galeria": str(gal_arq), "tau": tau}
    manifest.gravar(man, saida / "manifest")


def executar(cfg: dict, prot: dict, run_id: str, rep: int, saida: Path) -> None:
    """Uma execução (processo novo)."""
    if cfg["modelo"] == "video":
        return executar_video(cfg, prot, run_id, rep, saida)
    from frpi import manifest
    from frpi.bench import fabrica
    thr = int(cfg["threads"])
    entrada = tuple(cfg.get("entrada", [640, 640]))
    pipeline = cfg["modelo"] == "pipeline"
    if pipeline:  # E4i (D30): detector + extrator + busca + decisão sobre imagens paradas
        partes = [(cfg["detector"], cfg["motor_det"], cfg["prec_det"]), (cfg["extrator"], cfg["motor_ext"], cfg["prec_ext"])]
        modelo = f"{cfg['detector']}+{cfg['extrator']}"; motor = f"{cfg['motor_det']}+{cfg['motor_ext']}"; prec = f"{cfg['prec_det']}+{cfg['prec_ext']}"
    else:
        modelo, motor, prec = cfg["modelo"], cfg["motor"], cfg["precisao"]
        partes = [(modelo, motor, prec)]
    arqs = [a for m_, mo_, pr_ in partes for a in fabrica.arquivos(m_, mo_, pr_)]
    shas = fabrica._shas()
    mods = {str(a): (str(a), shas[str(a.relative_to(caminhos()["modelos"]))]) for a in arqs}
    man = manifest.coletar(run_id, prot["exp_id"], {"config": cfg, "protocolo": prot, "rep": rep}, mods,
                           splits=[str(RAIZ_REPO / "configs" / "splits" / "bench_inputs.json")],
                           condicoes={"cooler": prot.get("cooler", "ativo")}, medicao=prot.get("medicao", True))
    t_carga0 = time.perf_counter_ns()
    spin = int(cfg.get("spinning", prot.get("spinning", 1)))
    if pipeline:
        from frpi.gallery import Galeria
        from frpi.pipeline.sequencial import PipelineSequencial
        det = fabrica.criar(cfg["detector"], cfg["motor_det"], cfg["prec_det"], thr, entrada=entrada, spinning=spin)
        ext = fabrica.criar(cfg["extrator"], cfg["motor_ext"], cfg["prec_ext"], thr, spinning=spin)
        G = np.random.default_rng(int(prot["semente"])).normal(size=(int(cfg["n_galeria"]), 512)).astype(np.float32)
        obj = PipelineSequencial(det, ext, Galeria(G / np.linalg.norm(G, axis=1, keepdims=True), list(range(len(G)))), float(cfg.get("tau", 0.5)))
    else:
        obj = fabrica.criar(modelo, motor, prec, thr, entrada=entrada, spinning=spin)
    t_carga = time.perf_counter_ns() - t_carga0
    xs = entradas(modelo if not pipeline else "pipeline", int(prot.get("n_entradas", 200)))
    fun = obj.processar if pipeline else (obj.extrair if modelo in EXTRATORES else obj.detectar)
    W, M = int(prot["W"]), int(prot["M"])
    for i in range(W):
        fun(xs[i % len(xs)])
    arq_brutos = saida / "brutos" / f"{run_id}.csv.gz"
    arq_brutos.unlink(missing_ok=True)  # nova tentativa recomeça do zero (S3)
    w = EscritorDesempenho(arq_brutos)
    base = {"exp_id": prot["exp_id"], "run_id": run_id, "rep": rep, "modelo": modelo,
            "extrator": cfg.get("extrator", modelo if modelo in EXTRATORES else ""), "motor": motor, "precisao": prec, "threads": thr,
            "entrada": f"{entrada[0]}x{entrada[1]}" if modelo not in EXTRATORES else "112x112", "n_galeria": cfg.get("n_galeria", ""),
            "otimizacoes": cfg.get("otimizacoes", "nenhuma"), "cooler": prot.get("cooler", "ativo")}
    n_rostos = 0
    for it in range(M):
        r = fun(xs[(W + it) % len(xs)])
        if pipeline:
            n_rostos += len(r[0])
        ts = time.time()
        for etapa, ns in r[-1].items():
            w.escrever(**base, iter=it, etapa=etapa, ns=ns, timestamp=f"{ts:.6f}")
    w.fechar()
    man["observacoes"] = {"rss_pico_mb": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, "carga_ns": t_carga, "n_entradas": len(xs),
                         "n_rostos_medidos": n_rostos if pipeline else None, "iteracoes_medidas": M}
    manifest.gravar(man, saida / "manifest")


def concluidos(arq: Path) -> dict[str, int]:
    """run_id -> número de tentativas; 0 em 'tentativas' significa concluído com sucesso."""
    st: dict[str, int] = {}
    if arq.exists():
        for r in csv.DictReader(open(arq, encoding="utf-8")):
            if r["motivo"] not in ("erro", "interrompida"):
                st[r["run_id"]] = 0
            elif st.get(r["run_id"], 1) != 0:
                st[r["run_id"]] = st.get(r["run_id"], 0) + 1
    return st


def _interromper(_sig, _frame):
    raise KeyboardInterrupt


def _travar(saida: Path) -> Path:
    """Impede dois orquestradores na mesma pasta (S3)."""
    trava = saida / ".trava"
    if trava.exists():
        pid = int(trava.read_text().strip() or 0)
        try:
            os.kill(pid, 0)
            raise SystemExit(f"outro orquestrador (PID {pid}) já usa {saida}")
        except ProcessLookupError:
            pass  # trava antiga de um processo morto
    trava.write_text(str(os.getpid()))
    return trava


def orquestrar(cfg_arq: Path, saida: Path) -> int:
    # SIGINT pode chegar ignorado (processo em segundo plano); SIGTERM vira interrupção registrada (S3)
    signal.signal(signal.SIGINT, _interromper)
    signal.signal(signal.SIGTERM, _interromper)
    conf = yaml.safe_load(open(cfg_arq, encoding="utf-8"))
    prot, cfgs = conf["protocolo"], {c["id"]: c for c in conf["configuracoes"]}
    saida.mkdir(parents=True, exist_ok=True); (saida / "brutos").mkdir(exist_ok=True)
    trava = _travar(saida)
    (saida / "config.yaml").write_text(cfg_arq.read_text(encoding="utf-8"), encoding="utf-8")
    plano = [(cid, rep) for cid in cfgs for rep in range(1, int(prot["repeticoes"]) + 1)]
    random.Random(int(prot["semente"])).shuffle(plano)
    exec_arq = saida / "execucoes.csv"
    novo = not exec_arq.exists()
    fe = open(exec_arq, "a", newline="", encoding="utf-8")
    we = csv.DictWriter(fe, fieldnames=COLUNAS_EXECUCOES)
    if novo:
        we.writeheader(); fe.flush()
    sysmon = subprocess.Popen([sys.executable, "-m", "frpi.telemetry.sysmon", "--saida", str(saida / f"sysmon_{int(time.time())}.csv")]) if prot.get("sysmon", True) else None
    env = dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
    try:
        for cid, rep in plano:
            run_id = f"{cid}_r{rep:02d}"
            st = concluidos(exec_arq).get(run_id)
            if st == 0 or (st is not None and st >= 2):
                continue
            t_ini, t0 = time.time(), vc.ler_temp_c()
            partida = ""
            if prot.get("partida") == "plato":  # E6 (D38)
                t0, esp, partida = esperar_plato(float(prot.get("espera_max_s", 1200)), prot.get("teto_c"))
                (saida / "partidas.csv").open("a", encoding="utf-8").write(f"{run_id},{agora()},{t0:.2f},{esp:.1f},{partida}\n")
            while prot.get("partida") != "plato" and t0 > float(prot["T0_c"]) and time.time() - t_ini < float(prot.get("espera_max_s", 180)):
                time.sleep(2); t0 = vc.ler_temp_c()
            antes = vc.ler_throttled(); ini = agora()
            cmd = [sys.executable, "-m", "frpi.bench.e1", "--config", str(cfg_arq), "--saida", str(saida), "--executar", run_id]
            try:
                cod = subprocess.run(cmd, env=env).returncode
            except KeyboardInterrupt:
                we.writerow({"run_id": run_id, "config": cid, "inicio_utc": ini, "fim_utc": agora(), "temp_inicio_c": f"{t0:.2f}",
                             "throttled_antes": hex(antes), "throttled_depois": "", "valida": False, "motivo": "interrompida"})
                fe.flush()
                raise
            depois = vc.ler_throttled()
            novos = (depois & ~antes) & vc.MASCARA_OCORREU
            motivos = []
            if cod != 0:
                motivos.append("erro")
            if depois & vc.MASCARA_ATUAL or novos:
                motivos.append("throttling")
            if prot.get("partida") != "plato" and t0 > float(prot["T0_c"]):
                motivos.append("temp_inicial_acima_de_T0")
            if "partida_quente" in partida:
                motivos.append("partida_quente")
            we.writerow({"run_id": run_id, "config": cid, "inicio_utc": ini, "fim_utc": agora(), "temp_inicio_c": f"{t0:.2f}",
                         "throttled_antes": hex(antes), "throttled_depois": hex(depois), "valida": not motivos,
                         "motivo": ";".join(motivos) if motivos else ""})
            fe.flush()
    finally:
        if sysmon is not None:
            sysmon.terminate(); sysmon.wait()
        fe.close(); trava.unlink(missing_ok=True)
    with gzip.open(saida / "brutos.csv.gz", "wt", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(COLUNAS_DESEMPENHO)
        for p in sorted((saida / "brutos").glob("*.csv.gz")):
            with gzip.open(p, "rt", encoding="utf-8") as g:
                next(g, None)
                for linha in g:
                    f.write(linha)
    (saida / "FIM").write_text(agora() + "\n")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--config", type=Path, required=True)
    ap.add_argument("--saida", type=Path, required=True)
    ap.add_argument("--executar", help="run_id (uso interno: processo filho)")
    a = ap.parse_args()
    if a.executar:
        conf = yaml.safe_load(open(a.config, encoding="utf-8"))
        cid, rep = a.executar.rsplit("_r", 1)
        cfg = next(c for c in conf["configuracoes"] if c["id"] == cid)
        executar(cfg, conf["protocolo"], a.executar, int(rep), a.saida)
        return 0
    return orquestrar(a.config, a.saida)


if __name__ == "__main__":
    sys.exit(main())
