#!/usr/bin/env python3
"""FN1 (portão do LFW) e I6 (notebook × Pi) a partir dos embeddings gravados pelo tools/e2_lfw.py (D27).

Uso: python tools/fn1_i6.py --emb-dir ~/tcc-dados/emb --exp E2piloto
FN1 (D27): acurácia nas 10 partições sobre os pares com detecção nas duas imagens (falhas de detecção fora e
relatadas, como no E3); também relata a acurácia com todos os 6.000 pares (recorte alternativo nas falhas).
I6: cosseno entre os embeddings do notebook e do Pi (ONNX Runtime FP32) nos 100 primeiros recortes detectados.
"""
import argparse
import csv
from pathlib import Path

import numpy as np

from frpi.config import RAIZ_REPO, caminhos
from frpi.eval.lfw import acuracia_10_particoes
from frpi.io.lfw import ler_pares

PUBLICADO = {"mbf": 0.9970, "edgeface_xs": 0.9973}  # README do InsightFace (buffalo_s/sc) e do EdgeFace

ap = argparse.ArgumentParser()
ap.add_argument("--emb-dir", type=Path, default=caminhos()["dados"] / "emb")
ap.add_argument("--exp", default="E2piloto")
a = ap.parse_args()
raiz = caminhos()["dados"] / "lfw_sk" / "lfw_home"
det = {r["arquivo"]: r["detectado"] == "1" for r in csv.DictReader(open(RAIZ_REPO / "configs" / "dados" / "recortes_lfw.csv", encoding="utf-8"))}
_, _, pares = ler_pares(raiz)
rel = lambda p: str(p.relative_to(raiz))  # noqa: E731
ig = np.array([s for *_, s in pares]); part = np.array([k for k, *_ in pares])
ok_det = np.array([det[rel(x)] and det[rel(y)] for _, x, y, _ in pares])
falhou = False
for mod in ("mbf", "edgeface_xs"):
    z = np.load(a.emb_dir.expanduser() / f"{a.exp}_{mod}_ort_fp32_pi.npz")
    E = dict(zip(z["arquivos"], z["emb"]))
    s = np.array([E[rel(x)] @ E[rel(y)] for _, x, y, _ in pares])
    todos = acuracia_10_particoes(s, ig, part)
    so_det = acuracia_10_particoes(s[ok_det], ig[ok_det], part[ok_det])
    lim = PUBLICADO[mod] - 0.005
    passou = so_det["acuracia_media"] >= lim
    falhou |= not passou
    print(f"FN1 {mod}: {100*so_det['acuracia_media']:.3f} ± {100*so_det['acuracia_desvio']:.3f} em {ok_det.sum()} pares com detecção "
          f"(limiar {100*lim:.2f}): {'ok' if passou else 'FALHOU'} | todos os {len(pares)} pares: {100*todos['acuracia_media']:.3f} ± {100*todos['acuracia_desvio']:.3f}")
zn = np.load(a.emb_dir.expanduser() / f"{a.exp}_mbf_ort_fp32_notebook.npz"); zp = np.load(a.emb_dir.expanduser() / f"{a.exp}_mbf_ort_fp32_pi.npz")
En, Ep = dict(zip(zn["arquivos"], zn["emb"])), dict(zip(zp["arquivos"], zp["emb"]))
sel = [u for u in zn["arquivos"] if det[u]][:100]
cos = np.array([En[u] @ Ep[u] for u in sel])
i6 = cos.min() >= 0.9999
falhou |= not i6
print(f"I6 (MBF, ORT FP32, notebook × Pi, {len(sel)} recortes): cosseno mínimo {cos.min():.7f}, médio {cos.mean():.7f}; critério ≥ 0,9999: {'ok' if i6 else 'FALHOU'}")
raise SystemExit(1 if falhou else 0)
