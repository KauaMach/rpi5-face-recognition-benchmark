#!/usr/bin/env python3
"""Recortes de referência 112×112 do CelebA com o FaceDetectorYN FP32 (plano, F3-T6; D31).

Uso: python tools/gerar_recortes_celeba.py --raiz ~/tcc-dados/celeba --saida ~/tcc-dados/recortes/celeba \
        --modelo ~/tcc-modelos/orig/face_detection_yunet_2023mar.onnx [--processos 14]
Imagens: as de `celeba_openset.json` (até 15 por identidade) e as 500 de `calib.json`. Só há a versão alinhada
(178×218, menor que 640): detecta na resolução original. Entre as detecções, escolhe a de olhos mais perto dos
pontos de `list_landmarks_align_celeba.txt` e aceita se o erro de Jesorsky (maior erro dos dois olhos ÷ distância
entre os olhos anotados) for ≤ 0,25 (Jesorsky et al., 2001; validar a referência antes de citar). Alinha o recorte
com os pontos detectados, grava PNG fora do Git e um índice CSV versionado com caixa, pontos, escore e erro.
"""
import argparse
import csv
import json
from multiprocessing import Pool
from pathlib import Path

import cv2
import numpy as np

from frpi.align import alinhar
from frpi.config import RAIZ_REPO
from frpi.detect.detectores import YuNetOCV
from frpi.io.celeba import pontos_alinhados

LIMIAR = 0.25
_det = {}
_cfg = {}


def _init(modelo, raiz, saida, gt):
    _cfg.update(modelo=modelo, raiz=raiz, saida=saida, gt=gt)


def _um(arquivo):
    img = cv2.imread(str(_cfg["raiz"] / "img_align_celeba" / arquivo))
    h, w = img.shape[:2]
    if (w, h) not in _det:
        _det[(w, h)] = YuNetOCV(_cfg["modelo"], 1, entrada=(w, h))
    caixas, escores, pontos, _ = _det[(w, h)].detectar(img)
    g = np.array(_cfg["gt"][arquivo], dtype=np.float64).reshape(5, 2)
    io = np.linalg.norm(g[0] - g[1])
    if len(caixas) == 0:
        return [arquivo, 0, 0, "", ""] + [""] * 14
    erros = np.array([max(np.linalg.norm(p[0] - g[0]), np.linalg.norm(p[1] - g[1])) / io for p in pontos.reshape(-1, 5, 2)])
    i = int(np.argmin(erros))
    ok = erros[i] <= LIMIAR
    if ok:
        destino = _cfg["saida"] / Path(arquivo).with_suffix(".png")
        cv2.imwrite(str(destino), alinhar(img, pontos[i]))
    return ([arquivo, int(ok), len(caixas), f"{escores[i]:.4f}", f"{erros[i]:.4f}"]
            + [f"{v:.2f}" for v in caixas[i]] + [f"{v:.2f}" for v in pontos[i].reshape(-1)])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raiz", type=Path, required=True)
    ap.add_argument("--saida", type=Path, required=True)
    ap.add_argument("--modelo", type=Path, required=True)
    ap.add_argument("--indice", type=Path, default=RAIZ_REPO / "configs" / "dados" / "recortes_celeba.csv.gz")
    ap.add_argument("--processos", type=int, default=14)
    a = ap.parse_args()
    raiz, saida = a.raiz.expanduser(), a.saida.expanduser()
    saida.mkdir(parents=True, exist_ok=True)
    sp = RAIZ_REPO / "configs" / "splits"
    o = json.loads((sp / "celeba_openset.json").read_text())
    arquivos = sorted({x for v in o["imagens"].values() for x in v} | set(json.loads((sp / "calib.json").read_text())["arquivos"]))
    gt = pontos_alinhados(raiz)
    with Pool(a.processos, initializer=_init, initargs=(str(a.modelo.expanduser()), raiz, saida, gt)) as pool:
        linhas = pool.map(_um, arquivos, chunksize=256)
    import gzip
    with gzip.open(a.indice, "wt", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["arquivo", "detectado", "n_rostos", "escore", "erro_jesorsky", "x1", "y1", "x2", "y2"]
                   + [f"p{i}{c}" for i in range(5) for c in "xy"])
        w.writerows(linhas)
    sem = sum(1 for r in linhas if r[2] == 0)
    rej = sum(1 for r in linhas if r[2] != 0 and r[1] == 0)
    n = len(linhas)
    print(f"imagens: {n}; sem detecção: {sem} ({100 * sem / n:.2f}%); detectadas com erro > {LIMIAR}: {rej} "
          f"({100 * rej / n:.2f}%); falhas totais: {sem + rej} ({100 * (sem + rej) / n:.2f}%); índice: {a.indice}")


if __name__ == "__main__":
    main()
