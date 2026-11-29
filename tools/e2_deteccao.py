#!/usr/bin/env python3
"""F7-T2 (parte de detecção, D3; adaptado ao LFW pela D25/D26): taxa de detecção de cada variante de detector no Pi.

Uso (no Pi): python tools/e2_deteccao.py [--n 2000] --csv resultados/E2det_<data>.csv
Referência: o rosto central do FaceDetectorYN FP32 na resolução cheia (índice dos recortes, F3-T6). Cada variante
(YuNet e SCRFD-500M × ORT/NCNN × FP32/INT8, e o FaceDetectorYN) detecta a imagem redimensionada para 640×640; o rosto
de referência conta se alguma caixa tiver IoU ≥ 0,5 com ele.
"""
import argparse
import csv
import datetime as dt

import cv2

from frpi.bench import fabrica
from frpi.config import RAIZ_REPO, caminhos
from frpi.manifest import git_commit

ap = argparse.ArgumentParser()
ap.add_argument("--n", type=int, default=2000)
ap.add_argument("--csv", required=True)
a = ap.parse_args()
C = caminhos()
raiz = C["dados"] / "lfw_sk" / "lfw_home"
idx = [r for r in csv.DictReader(open(RAIZ_REPO / "configs" / "dados" / "recortes_lfw.csv", encoding="utf-8")) if r["detectado"] == "1"]
idx = idx[::max(1, len(idx) // a.n)][: a.n]
imgs = [(cv2.imread(str(raiz / r["arquivo"])), [float(r[k]) for k in ("x1", "y1", "x2", "y2")]) for r in idx]


def iou(p, q):
    x1, y1 = max(p[0], q[0]), max(p[1], q[1]); x2, y2 = min(p[2], q[2]), min(p[3], q[3])
    inter = max(0.0, x2 - x1) * max(0.0, y2 - y1)
    return inter / ((p[2] - p[0]) * (p[3] - p[1]) + (q[2] - q[0]) * (q[3] - q[1]) - inter)


variantes = [("facedetectoryn", "ocv", "fp32")] + [(m, mo, pr) for m in ("yunet", "scrfd500m") for mo in ("ort", "ncnn") for pr in ("fp32", "int8")]
linhas = []
for m, mo, pr in variantes:
    det = fabrica.criar(m, mo, pr, 4, entrada=(640, 640))
    acertos = sum(any(iou(ref, c) >= 0.5 for c in det.detectar(img)[0]) for img, ref in imgs)
    taxa = acertos / len(imgs)
    linhas.append({"detector": m, "motor": mo, "precisao": pr, "entrada": "640x640", "taxa_deteccao": f"{taxa:.4f}", "n": len(imgs),
                   "git_commit": git_commit() or "", "data_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")})
    print(f"{m} {mo} {pr}: {100 * taxa:.2f}%")
with open(a.csv, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(linhas[0])); w.writeheader(); w.writerows(linhas)
