#!/usr/bin/env python3
"""Embeddings (L2) dos recortes do CelebA aceitos no F3-T6, para uma configuração de extrator (E3; D34: notebook).

Uso: python tools/emb_celeba.py --modelo mbf --motor ort --precisao fp32 [--processos 8] [--dir ~/tcc-dados/emb_celeba]
     [--amostra 1000]   # só os primeiros n recortes em ordem (paridade notebook × Pi, D34)
Grava <dir>/E3_<modelo>_<motor>_<precisao>.npz (fora do Git) com `arquivos` e `emb`, e imprime o SHA-256.
Cada processo usa 1 thread. Com FRPI_INT8=lfw_D25, usa os INT8 arquivados (D33).
"""
import argparse
import csv
import gzip
import hashlib
import json
import os
import time
from multiprocessing import Pool
from pathlib import Path

import cv2
import numpy as np

from frpi.bench import fabrica
from frpi.config import RAIZ_REPO, caminhos

_ext = {}


def _init(cfg):
    _ext["e"] = fabrica.criar(*cfg, 1)
    _ext["rec"] = caminhos()["dados"] / "recortes" / "celeba"


def _lote(arqs):
    return np.stack([_ext["e"].extrair(cv2.imread(str(_ext["rec"] / Path(f).with_suffix(".png"))))[0] for f in arqs]).astype(np.float32)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--modelo", required=True)
    ap.add_argument("--motor", default="ort")
    ap.add_argument("--precisao", default="fp32")
    ap.add_argument("--processos", type=int, default=8)
    ap.add_argument("--dir", type=Path, default=Path("~/tcc-dados/emb_celeba"))
    ap.add_argument("--amostra", type=int)
    a = ap.parse_args()
    calib = set(json.loads((RAIZ_REPO / "configs" / "splits" / "calib.json").read_text())["arquivos"])
    arqs = [r["arquivo"] for r in csv.DictReader(gzip.open(RAIZ_REPO / "configs" / "dados" / "recortes_celeba.csv.gz", "rt", encoding="utf-8"))
            if r["detectado"] == "1" and r["arquivo"] not in calib]
    if a.amostra:
        arqs = arqs[: a.amostra]
    lotes = [arqs[i:i + 512] for i in range(0, len(arqs), 512)]
    t0 = time.perf_counter()
    if a.processos <= 1:
        _init((a.modelo, a.motor, a.precisao)); emb = np.concatenate([_lote(l) for l in lotes])
    else:
        with Pool(a.processos, initializer=_init, initargs=((a.modelo, a.motor, a.precisao),)) as pool:
            emb = np.concatenate(pool.map(_lote, lotes))
    dur = time.perf_counter() - t0
    destino = a.dir.expanduser() / f"E3_{a.modelo}_{a.motor}_{a.precisao}.npz"
    destino.parent.mkdir(parents=True, exist_ok=True)
    np.savez(destino, arquivos=np.array(arqs), emb=emb)
    print(f"{destino}: {len(arqs)} recortes em {dur:.1f} s ({os.environ.get('FRPI_INT8', 'int8 oficial')}); "
          f"sha256 {hashlib.sha256(destino.read_bytes()).hexdigest()}")


if __name__ == "__main__":
    main()
