#!/usr/bin/env python3
"""O1 — taxa de detecção × resolução de entrada do detector, no LFW (D26; adapta o critério do F8-T3/E5a).

Uso: python tools/o1_deteccao.py [--n 2000] [--csv resultados/O1_deteccao_<data>.csv]
Referência: o rosto central detectado pelo FaceDetectorYN na resolução cheia (índice dos recortes, F3-T6).
Para cada fator f ∈ {1; 0,75; 0,5; 0,25} (correspondentes a 640×480, 480×360, 320×240 e 160×120 num quadro 640×480),
o detector recebe a imagem reduzida (entrada = f × lado) e devolve as caixas no quadro cheio; o rosto de referência
conta como detectado se alguma caixa tiver IoU ≥ 0,5 com ele. Regra do plano (F8-T3): escolher a menor resolução
cuja taxa fique a até 2 p.p. da resolução cheia.
"""
import argparse
import csv
import datetime as dt
from pathlib import Path

import cv2
import numpy as np

from frpi.config import RAIZ_REPO, caminhos, modelos
from frpi.detect.detectores import SCRFDRede, YuNetOCV
from frpi.manifest import git_commit
from frpi.motores import RedeORT

FATORES = {1.0: "640x480", 0.75: "480x360", 0.5: "320x240", 0.25: "160x120"}

ap = argparse.ArgumentParser()
ap.add_argument("--n", type=int, default=2000)
ap.add_argument("--csv")
a = ap.parse_args()
C, M = caminhos(), modelos()
raiz = C["dados"] / "lfw_sk" / "lfw_home"
idx = [r for r in csv.DictReader(open(RAIZ_REPO / "configs" / "dados" / "recortes_lfw.csv", encoding="utf-8")) if r["detectado"] == "1"]
idx = idx[::max(1, len(idx) // a.n)][: a.n]
yunet = str(C["modelos"] / M["yunet"]["arquivo"])
rede_scrfd = RedeORT(str(C["modelos"] / M["scrfd500m"]["arquivo"]), 4)


def iou(a, b):
    x1, y1 = max(a[0], b[0]), max(a[1], b[1]); x2, y2 = min(a[2], b[2]), min(a[3], b[3])
    inter = max(0.0, x2 - x1) * max(0.0, y2 - y1)
    return inter / ((a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter)


linhas = []
larguras = [float(r["x2"]) - float(r["x1"]) for r in idx]
for det_nome in ("facedetectoryn", "scrfd500m_ort_fp32"):
    taxas = {}
    for f, rotulo in FATORES.items():
        acertos = 0
        for r in idx:
            img = cv2.imread(str(raiz / r["arquivo"]))
            h, w = img.shape[:2]
            ent = (max(32, int(round(w * f))), max(32, int(round(h * f))))
            det = YuNetOCV(yunet, 4, entrada=ent) if det_nome == "facedetectoryn" else SCRFDRede(rede_scrfd, entrada=ent)
            caixas, _, _, _ = det.detectar(img)
            ref = [float(r[k]) for k in ("x1", "y1", "x2", "y2")]
            acertos += any(iou(ref, c) >= 0.5 for c in caixas)
        taxas[f] = acertos / len(idx)
        linhas.append({"detector": det_nome, "fator": f, "resolucao_equivalente": rotulo, "taxa_deteccao": f"{taxas[f]:.4f}",
                       "n": len(idx), "largura_mediana_rosto_px_cheio": f"{np.median(larguras):.1f}",
                       "largura_mediana_rosto_px_entrada": f"{np.median(larguras) * f:.1f}"})
        print(f"{det_nome:20s} fator {f:<4} ({rotulo}): taxa de detecção {100 * taxas[f]:.2f}% (n={len(idx)})")
    escolha = min((f for f in FATORES if taxas[f] >= taxas[1.0] - 0.02), default=1.0)
    print(f"{det_nome}: menor resolução a até 2 p.p. da cheia -> fator {escolha} ({FATORES[escolha]})")
    for l in linhas:
        if l["detector"] == det_nome:
            l["escolhida_pela_regra"] = l["fator"] == escolha
if a.csv:
    with open(a.csv, "w", newline="", encoding="utf-8") as fcsv:
        w = csv.DictWriter(fcsv, fieldnames=list(linhas[0]) + ["git_commit", "data_utc"])
        w.writeheader()
        for l in linhas:
            w.writerow({**l, "git_commit": git_commit() or "", "data_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")})
