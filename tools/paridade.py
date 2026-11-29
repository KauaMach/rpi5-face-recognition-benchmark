#!/usr/bin/env python3
"""D34 — paridade notebook × Pi dos embeddings do CelebA (estende o I6 às 6 configurações de extrator).

Uso: python tools/paridade.py [--pi ~/tcc-dados/emb_celeba_pi] [--nb ~/tcc-dados/emb_celeba/oficial] [--csv resultados/paridade_<data>.csv]
Para cada configuração, cosseno entre o embedding do Pi (1.000 primeiros recortes) e o do notebook (mesmos arquivos).
Critério do I6 (ORT FP32): cosseno mínimo ≥ 0,9999. Para as outras, relata média e mínimo; o E3 calculado no notebook
vale para o Pi se o cosseno médio ficar ≥ 0,999 (critério fixado na D34).
"""
import argparse
import csv
from pathlib import Path

import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("--pi", type=Path, default=Path("~/tcc-dados/emb_celeba_pi"))
ap.add_argument("--nb", type=Path, default=Path("~/tcc-dados/emb_celeba/oficial"))
ap.add_argument("--csv")
a = ap.parse_args()
linhas = []
for p in sorted(a.pi.expanduser().glob("E3_*.npz")):
    n = a.nb.expanduser() / p.name
    if not n.exists():
        print(f"{p.stem}: sem embedding do notebook ainda"); continue
    zp, zn = np.load(p), np.load(n)
    En = dict(zip(zn["arquivos"].tolist(), zn["emb"]))
    cos = np.array([float(e @ En[f]) for f, e in zip(zp["arquivos"].tolist(), zp["emb"])])
    r = {"config": p.stem[3:], "n": len(cos), "cos_medio": round(float(cos.mean()), 7), "cos_min": round(float(cos.min()), 7),
         "criterio": "I6: mín ≥ 0,9999" if p.stem.endswith("ort_fp32") else "D34: média ≥ 0,999"}
    r["ok"] = r["cos_min"] >= 0.9999 if p.stem.endswith("ort_fp32") else r["cos_medio"] >= 0.999
    linhas.append(r); print(r)
if a.csv and linhas:
    with open(a.csv, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(linhas[0])); w.writeheader(); w.writerows(linhas)
