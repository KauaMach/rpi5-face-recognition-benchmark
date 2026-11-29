"""E3 — conjunto aberto no LFW (plano F7-T3, adaptado pela D25) e E2 (LFW 1:1, D27) a partir dos embeddings.

Uso: python -m frpi.eval.e3 --emb-dir ~/tcc-dados/emb --saida resultados/E3_<data>
Para cada configuração (arquivo E3_<modelo>_<motor>_<precisao>.npz) e cada bloco de lfw_openset.json (N, sorteio, k):
templates da galeria, busca top-1 em blocos, τ pelo quantil dos não cadastrados para FPIR de 1% e 0,1%, FNIR,
TPIR rank-1 e pontos da DET. Sondas sem detecção ficam fora e são contadas (F3-T6). Grava acuracia.csv (esquema da
§7.2; grupo = "todos", porque o LFW não tem o atributo Male) e det.csv.gz. Também grava e2_lfw.csv (10 partições,
pares com detecção nas duas imagens, D27).
"""
from __future__ import annotations

import argparse
import csv
import gzip
import json
import os
from pathlib import Path

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")  # registrado (F5-T2)

import numpy as np  # noqa: E402

from frpi.config import RAIZ_REPO, caminhos  # noqa: E402
from frpi.eval.lfw import acuracia_10_particoes  # noqa: E402
from frpi.eval.openset import det, fnir, fpir, tau_para_fpir  # noqa: E402
from frpi.gallery import Galeria, template  # noqa: E402
from frpi.io.lfw import ler_pares  # noqa: E402

COLS = ["exp_id", "extrator", "motor", "precisao", "k", "sorteio", "n_galeria", "fpir_alvo", "fpir_obtido", "fnir",
        "tpir_rank1", "limiar", "n_cadastradas", "n_nao_cadastradas", "grupo", "sondas_sem_deteccao", "pessoas_sem_cadastro"]


def avaliar_bloco(E: dict, b: dict):
    """Pessoas sem nenhuma imagem de cadastro detectada saem da galeria; as sondas delas contam como sem detecção."""
    ids = [p for p in b["galeria"] if any(a in E for a in b["cadastro"][p])]
    fora = len(b["galeria"]) - len(ids)
    T = np.stack([template(np.stack([E[a] for a in b["cadastro"][p] if a in E])) for p in ids])
    gal = Galeria(T, ids)
    pos = {p: i for i, p in enumerate(ids)}
    cad, verd, sem = [], [], 0
    for p, arqs in b["sondas_cadastradas"].items():
        for a in arqs:
            if a in E and p in pos:
                cad.append(E[a]); verd.append(pos[p])
            else:
                sem += 1
    nao = [E[a] for a in b["sondas_nao_cadastradas"] if a in E]
    sem += sum(1 for a in b["sondas_nao_cadastradas"] if a not in E)
    i_c, s_c = gal.buscar_lote(np.stack(cad)); _, s_n = gal.buscar_lote(np.stack(nao))
    acerto = i_c == np.array(verd)
    return s_c, acerto, s_n, sem, fora


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--emb-dir", type=Path, default=caminhos()["dados"] / "emb")
    ap.add_argument("--saida", type=Path, required=True)
    a = ap.parse_args()
    a.saida.mkdir(parents=True, exist_ok=True)
    blocos = json.loads((RAIZ_REPO / "configs" / "splits" / "lfw_openset.json").read_text())["blocos"]
    raiz = caminhos()["dados"] / "lfw_sk" / "lfw_home"
    _, _, pares = ler_pares(raiz)
    acc = open(a.saida / "acuracia.csv", "w", newline="", encoding="utf-8"); wa = csv.DictWriter(acc, fieldnames=COLS); wa.writeheader()
    e2 = open(a.saida / "e2_lfw.csv", "w", newline="", encoding="utf-8")
    we = csv.DictWriter(e2, fieldnames=["exp_id", "extrator", "motor", "precisao", "acuracia_media", "acuracia_desvio", "n_pares", "pares_excluidos_sem_deteccao"]); we.writeheader()
    dg = gzip.open(a.saida / "det.csv.gz", "wt", newline="", encoding="utf-8"); wd = csv.writer(dg)
    wd.writerow(["extrator", "motor", "precisao", "k", "sorteio", "n_galeria", "limiar", "fpir", "fnir"])
    for npz in sorted(a.emb_dir.expanduser().glob("E3_*.npz")):
        _, modelo, motor, prec = npz.stem.split("_", 1)[0], *npz.stem.split("_", 1)[1].rsplit("_", 2)
        z = np.load(npz); E = dict(zip(z["arquivos"].tolist(), z["emb"]))
        base = {"exp_id": "E3", "extrator": modelo, "motor": motor, "precisao": prec, "grupo": "todos"}
        for b in blocos:
            s_c, acerto, s_n, sem, fora = avaliar_bloco(E, b)
            for alvo in (0.01, 0.001):
                t = tau_para_fpir(s_n, alvo)
                wa.writerow({**base, "k": b["k"], "sorteio": b["sorteio"], "n_galeria": b["n"], "fpir_alvo": alvo,
                             "fpir_obtido": f"{fpir(s_n, t):.6f}", "fnir": f"{fnir(s_c, acerto, t):.6f}",
                             "tpir_rank1": f"{acerto.mean():.6f}", "limiar": f"{t:.6f}", "n_cadastradas": len(s_c),
                             "n_nao_cadastradas": len(s_n), "sondas_sem_deteccao": sem, "pessoas_sem_cadastro": fora})
            for tau, fp, fn in det(s_c, acerto, s_n, 100):
                wd.writerow([modelo, motor, prec, b["k"], b["sorteio"], b["n"], f"{tau:.5f}", f"{fp:.6f}", f"{fn:.6f}"])
        rel = lambda p: str(p.relative_to(raiz))  # noqa: E731
        ok = [(k, rel(x), rel(y), s) for k, x, y, s in pares if rel(x) in E and rel(y) in E]
        esc = np.array([float(E[x] @ E[y]) for _, x, y, _ in ok])
        r = acuracia_10_particoes(esc, np.array([s for *_, s in ok]), np.array([k for k, *_ in ok]))
        we.writerow({"exp_id": "E2", "extrator": modelo, "motor": motor, "precisao": prec, "acuracia_media": f"{r['acuracia_media']:.6f}",
                     "acuracia_desvio": f"{r['acuracia_desvio']:.6f}", "n_pares": len(ok), "pares_excluidos_sem_deteccao": len(pares) - len(ok)})
        print(f"{npz.stem}: E2 LFW {100 * r['acuracia_media']:.3f}% ± {100 * r['acuracia_desvio']:.3f} ({len(ok)} pares)")
    acc.close(); e2.close(); dg.close()


if __name__ == "__main__":
    main()
