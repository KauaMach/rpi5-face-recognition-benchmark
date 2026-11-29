#!/usr/bin/env python3
"""Recortes de referência 112×112 do LFW com o FaceDetectorYN FP32 (plano, F3-T6; D25).

Uso: python tools/gerar_recortes.py --raiz ~/tcc-dados/lfw_sk/lfw_home --saida ~/tcc-dados/recortes/lfw \
        --modelo ~/tcc-modelos/orig/face_detection_yunet_2023mar.onnx [--threads 8]
Para cada imagem, detecta na resolução original, escolhe o rosto mais próximo do centro (regra do plano para o LFW),
alinha para 112×112 e grava PNG fora do Git. O índice (CSV, versionado) registra caixa, pontos, escore e falhas.
"""
import argparse
import csv
from pathlib import Path

import cv2
import numpy as np

from frpi.align import alinhar
from frpi.detect.detectores import YuNetOCV

ap = argparse.ArgumentParser()
ap.add_argument("--raiz", type=Path, required=True)
ap.add_argument("--saida", type=Path, required=True)
ap.add_argument("--modelo", type=Path, required=True)
ap.add_argument("--indice", type=Path, default=Path("configs/dados/recortes_lfw.csv"))
ap.add_argument("--threads", type=int, default=8)
a = ap.parse_args()
raiz, saida = a.raiz.expanduser(), a.saida.expanduser()
imgs = sorted((raiz / "lfw").glob("*/*.jpg"))
det = None
falhas = 0
with open(a.indice, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["arquivo", "detectado", "n_rostos", "escore", "x1", "y1", "x2", "y2"] + [f"p{i}{c}" for i in range(5) for c in "xy"])
    for p in imgs:
        img = cv2.imread(str(p))
        h, wd = img.shape[:2]
        if det is None or det.entrada != (wd, h):
            det = YuNetOCV(str(a.modelo.expanduser()), a.threads, entrada=(wd, h))
        caixas, escores, pontos, _ = det.detectar(img)
        rel = p.relative_to(raiz)
        if len(caixas) == 0:
            falhas += 1
            w.writerow([str(rel), 0, 0] + [""] * 15)
            continue
        centros = (caixas[:, :2] + caixas[:, 2:]) / 2
        i = int(np.argmin(np.linalg.norm(centros - np.array([wd / 2, h / 2]), axis=1)))
        destino = saida / rel.with_suffix(".png")
        destino.parent.mkdir(parents=True, exist_ok=True)
        cv2.imwrite(str(destino), alinhar(img, pontos[i]))
        w.writerow([str(rel), 1, len(caixas), f"{escores[i]:.4f}"] + [f"{v:.2f}" for v in caixas[i]] + [f"{v:.2f}" for v in pontos[i].reshape(-1)])
print(f"imagens: {len(imgs)}; falhas de detecção: {falhas} ({100 * falhas / len(imgs):.2f}%); índice: {a.indice}")
