#!/usr/bin/env python3
"""Embeddings (L2) de todos os recortes do LFW com detecção, para uma configuração de extrator (E2 e E3; rodar no Pi).

Uso: python tools/emb_todas.py --modelo mbf --motor ort --precisao fp32 [--threads 4]
Grava ~/tcc-dados/emb/E3_<modelo>_<motor>_<precisao>.npz (fora do Git) com `arquivos` e `emb`, e imprime o SHA-256.
O INT8 do ONNX Runtime usa a ativação da D29 (fabrica.ATIVACAO_INT8).
"""
import argparse
import csv
import hashlib
import time
from pathlib import Path

import cv2
import numpy as np

from frpi.bench import fabrica
from frpi.config import RAIZ_REPO, caminhos

ap = argparse.ArgumentParser()
ap.add_argument("--modelo", required=True)
ap.add_argument("--motor", default="ort")
ap.add_argument("--precisao", default="fp32")
ap.add_argument("--threads", type=int, default=4)
ap.add_argument("--dir", type=Path, help="pasta de saída (padrão: ~/tcc-dados/emb)")
a = ap.parse_args()
C = caminhos()
rec = C["dados"] / "recortes" / "lfw"
arqs = [r["arquivo"] for r in csv.DictReader(open(RAIZ_REPO / "configs" / "dados" / "recortes_lfw.csv", encoding="utf-8")) if r["detectado"] == "1"]
ext = fabrica.criar(a.modelo, a.motor, a.precisao, a.threads)
t0 = time.perf_counter()
emb = np.stack([ext.extrair(cv2.imread(str(rec / Path(f).with_suffix(".png"))))[0] for f in arqs]).astype(np.float32)
dur = time.perf_counter() - t0
destino = (a.dir.expanduser() if a.dir else C["dados"] / "emb") / f"E3_{a.modelo}_{a.motor}_{a.precisao}.npz"
destino.parent.mkdir(parents=True, exist_ok=True)
np.savez(destino, arquivos=np.array(arqs), emb=emb)
print(f"{destino.name}: {len(arqs)} recortes em {dur:.1f} s; sha256 {hashlib.sha256(destino.read_bytes()).hexdigest()}")
