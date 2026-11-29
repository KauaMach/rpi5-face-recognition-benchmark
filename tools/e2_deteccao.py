#!/usr/bin/env python3
"""F7-T2 (parte de detecção, D3) e critério do O1 no vídeo (F8-T3/E5a; D32). Rodar no Pi.

Uso (no Pi): python tools/e2_deteccao.py [--n 1000] --csv resultados/E2det_<data>.csv

Variantes: FaceDetectorYN (OpenCV, FP32) e YuNet e SCRFD-500M × ORT/NCNN × FP32/INT8, todas a 640×640, 4 threads.
Partes (coluna `parte`):
- `celeba`: n imagens alinhadas do CelebA (fora da calibração, igualmente espaçadas em celeba_openset.json); taxa de
  detecção contra `list_landmarks_align_celeba.txt` (acerto: alguma detecção com erro de Jesorsky ≤ 0,25 nos olhos);
  concordância com a referência (YuNet → FaceDetectorYN; SCRFD → SCRFD-500M ORT FP32): rostos casados com
  IoU ≥ 0,9 e erro médio dos 5 pontos (px) nos casados;
- `chokepoint`: n anotações das sessões de teste (P1E_S2–S4_C1, igualmente espaçadas); taxa de detecção contra o
  groundtruth (mesmo critério de Jesorsky);
- `o1`: FaceDetectorYN e SCRFD-500M ORT FP32/INT8 com a entrada em 640×480, 480×360, 320×240 e 160×120, nas
  mesmas anotações do ChokePoint (o quadro 800×600 é reduzido para a entrada). Regra do F8-T3: a menor resolução
  com taxa a até 2 p.p. da de 640×480.
"""
import argparse
import csv
import datetime as dt
import json
from pathlib import Path

import cv2
import numpy as np

from frpi.bench import fabrica
from frpi.config import RAIZ_REPO, caminhos
from frpi.io.celeba import pontos_alinhados
from frpi.io.chokepoint import ler_groundtruth
from frpi.manifest import git_commit

ap = argparse.ArgumentParser()
ap.add_argument("--n", type=int, default=1000)
ap.add_argument("--csv", required=True)
ap.add_argument("--threads", type=int, default=4)
ap.add_argument("--so-o1-ncnn", action="store_true",
                help="só a varredura do O1 do SCRFD-500M no NCNN (FP32 e INT8) nas formas estáticas 640×640, 480×384, "
                     "320×256 e 160×128 (D36), nas mesmas anotações do ChokePoint")
a = ap.parse_args()
C = caminhos()
D = C["dados"]

# CelebA
o = json.loads((RAIZ_REPO / "configs" / "splits" / "celeba_openset.json").read_text())
todas = sorted(x for v in o["imagens"].values() for x in v)
sel = todas[:: max(1, len(todas) // a.n)][: a.n]
gt_c = pontos_alinhados(D / "celeba")
celeba = [] if a.so_o1_ncnn else [(cv2.imread(str(D / "celeba" / "img_align_celeba" / f)), np.array(gt_c[f], np.float64).reshape(5, 2)) for f in sel]

# ChokePoint (sessões de teste)
ck = D / "chokepoint" / "ex"
anot = []
for s in (2, 3, 4):
    seq = f"P1E_S{s}_C1"
    for q, lista in sorted(ler_groundtruth(ck / "groundtruth" / f"{seq}.xml").items()):
        for ol in lista:
            anot.append((seq, q, ol))
anot = anot[:: max(1, len(anot) // a.n)][: a.n]
quadros = {}
for seq, q, _ in anot:
    quadros.setdefault((seq, q), None)
quadros = {k: cv2.imread(str(ck / "quadros" / k[0] / f"{k[1]:08d}.jpg")) for k in quadros}


def jesorsky(pontos, olho_e, olho_d):
    """Menor erro de Jesorsky entre as detecções (olho 0 = à esquerda na imagem)."""
    io = np.linalg.norm(np.subtract(olho_d, olho_e))
    if len(pontos) == 0:
        return np.inf
    return min(max(np.linalg.norm(p[0] - olho_e), np.linalg.norm(p[1] - olho_d)) / io for p in pontos)


def iou(p, q):
    x1, y1 = max(p[0], q[0]), max(p[1], q[1]); x2, y2 = min(p[2], q[2]), min(p[3], q[3])
    i = max(0.0, x2 - x1) * max(0.0, y2 - y1)
    return i / ((p[2] - p[0]) * (p[3] - p[1]) + (q[2] - q[0]) * (q[3] - q[1]) - i)


def taxa_chokepoint(det):
    cache = {k: det.detectar(img)[2] for k, img in quadros.items()}
    return float(np.mean([jesorsky(cache[(seq, q)], np.array(ol.esq), np.array(ol.dir)) <= 0.25 for seq, q, ol in anot]))


linhas = []
base = {"git_commit": git_commit() or "", "threads": a.threads}


def gravar(**k):
    k.update(base, data_utc=dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"))
    linhas.append(k)
    print({x: k[x] for x in k if x not in ("git_commit", "data_utc")}, flush=True)


variantes = [] if a.so_o1_ncnn else [("facedetectoryn", "ocv", "fp32")] + [(m, mo, pr) for m in ("yunet", "scrfd500m") for mo in ("ort", "ncnn") for pr in ("fp32", "int8")]
saidas_celeba = {}
for m, mo, pr in variantes:
    det = fabrica.criar(m, mo, pr, a.threads, entrada=(640, 640))
    saidas_celeba[(m, mo, pr)] = [det.detectar(img)[:3] for img, _ in celeba]
    taxa_c = float(np.mean([jesorsky(p, g[0], g[1]) <= 0.25 for (_, _, p), (_, g) in zip(saidas_celeba[(m, mo, pr)], celeba)]))
    gravar(parte="celeba", detector=m, motor=mo, precisao=pr, entrada="640x640", n=len(celeba), taxa_deteccao=round(taxa_c, 4))
    gravar(parte="chokepoint", detector=m, motor=mo, precisao=pr, entrada="640x640", n=len(anot), taxa_deteccao=round(taxa_chokepoint(det), 4))

for (m, mo, pr), saidas in saidas_celeba.items():
    ref = ("facedetectoryn", "ocv", "fp32") if m == "yunet" else ("scrfd500m", "ort", "fp32")
    if m == "facedetectoryn" or (m, mo, pr) == ref:
        continue
    cas = tot = 0; erros = []
    for (cr, _, pr_), (cq, _, pq) in zip(saidas_celeba[ref], saidas):
        tot += len(cr)
        for i, c in enumerate(cr):
            js = [j for j, d in enumerate(cq) if iou(c, d) >= 0.9]
            if js:
                cas += 1; erros.append(float(np.linalg.norm(pq[js[0]] - pr_[i], axis=1).mean()))
    gravar(parte="concordancia", detector=m, motor=mo, precisao=pr, entrada="640x640", n=tot, referencia="_".join(ref),
           rostos_casados_iou09=round(cas / max(tot, 1), 4), erro_medio_pontos_px=round(float(np.mean(erros)) if erros else float("nan"), 3))

VARREDURA = ([((640, 640), ("scrfd500m", "ncnn", p)) for p in ("fp32", "int8")] + [((L, A), ("scrfd500m", "ncnn", p)) for L, A in ((480, 384), (320, 256), (160, 128)) for p in ("fp32", "int8")]
             if a.so_o1_ncnn else [((L, A), v) for L, A in ((640, 480), (480, 360), (320, 240), (160, 120))
                                    for v in (("facedetectoryn", "ocv", "fp32"), ("scrfd500m", "ort", "fp32"), ("scrfd500m", "ort", "int8"))])
for (L, A), (m, mo, pr) in VARREDURA:
    if True:
        det = fabrica.criar(m, mo, pr, a.threads, entrada=(L, A))
        gravar(parte="o1", detector=m, motor=mo, precisao=pr, entrada=f"{L}x{A}", n=len(anot), taxa_deteccao=round(taxa_chokepoint(det), 4))

campos = sorted({k for l in linhas for k in l}, key=lambda k: ["parte", "detector", "motor", "precisao", "entrada", "n"].index(k) if k in ("parte", "detector", "motor", "precisao", "entrada", "n") else 99)
with open(a.csv, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=campos); w.writeheader(); w.writerows(linhas)
print("E2det:", a.csv)
