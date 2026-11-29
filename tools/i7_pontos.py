#!/usr/bin/env python3
"""I7: pontos dos recortes de referência (notebook) × detecção no Pi, em 500 imagens (plano, §6.2).

No Pi:       python tools/i7_pontos.py detectar --saida resultados/I7_pi.csv [--base celeba]
No notebook: python tools/i7_pontos.py comparar --pi resultados/I7_pi.csv [--base celeba]
--base celeba (D31, padrão do plano): as 500 primeiras imagens aceitas do índice do CelebA (fora da calibração);
--base lfw: as 500 primeiras do LFW (1ª rodada, D25).
Critério: erro médio dos pontos ≤ 0,5 px.
"""
import csv
import sys

import cv2
import numpy as np

from frpi.config import RAIZ_REPO, caminhos, modelos
from frpi.detect.detectores import YuNetOCV

BASE = sys.argv[sys.argv.index("--base") + 1] if "--base" in sys.argv else "lfw"


def primeiras_500():
    if BASE == "celeba":
        import gzip
        import json
        calib = set(json.loads((RAIZ_REPO / "configs" / "splits" / "calib.json").read_text())["arquivos"])
        idx = csv.DictReader(gzip.open(RAIZ_REPO / "configs" / "dados" / "recortes_celeba.csv.gz", "rt", encoding="utf-8"))
        return [r for r in idx if r["detectado"] == "1" and r["arquivo"] not in calib][:500]
    return [r for r in csv.DictReader(open(RAIZ_REPO / "configs" / "dados" / "recortes_lfw.csv", encoding="utf-8")) if r["detectado"] == "1"][:500]


def detectar(saida):
    C, M = caminhos(), modelos()
    raiz = C["dados"] / "celeba" / "img_align_celeba" if BASE == "celeba" else C["dados"] / "lfw_sk" / "lfw_home"
    det = None
    with open(saida, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["arquivo"] + [f"p{i}{c}" for i in range(5) for c in "xy"])
        for r in primeiras_500():
            img = cv2.imread(str(raiz / r["arquivo"]))
            h, wd = img.shape[:2]
            if det is None or det.entrada != (wd, h):
                det = YuNetOCV(str(C["modelos"] / M["yunet"]["arquivo"]), 4, entrada=(wd, h))
            caixas, _, pontos, _ = det.detectar(img)
            if len(caixas) == 0:
                w.writerow([r["arquivo"]] + [""] * 10); continue
            if BASE == "celeba":  # a detecção mais perto dos pontos do notebook (a referência escolheu pelos pontos anotados)
                ref = np.array([float(r[f"p{i}{c}"]) for i in range(5) for c in "xy"]).reshape(5, 2)
                i = int(np.argmin([np.linalg.norm(p - ref, axis=1).mean() for p in pontos]))
            else:
                c = (caixas[:, :2] + caixas[:, 2:]) / 2
                i = int(np.argmin(np.linalg.norm(c - np.array([wd / 2, h / 2]), axis=1)))
            w.writerow([r["arquivo"]] + [f"{v:.2f}" for v in pontos[i].reshape(-1)])


def comparar(pi_csv):
    ref = {r["arquivo"]: np.array([float(r[f"p{i}{c}"]) for i in range(5) for c in "xy"]).reshape(5, 2) for r in primeiras_500()}
    erros, faltas = [], 0
    for r in csv.DictReader(open(pi_csv, encoding="utf-8")):
        if r["p0x"] == "":
            faltas += 1; continue
        p = np.array([float(r[f"p{i}{c}"]) for i in range(5) for c in "xy"]).reshape(5, 2)
        erros.append(np.linalg.norm(p - ref[r["arquivo"]], axis=1).mean())
    erros = np.array(erros)
    ok = erros.mean() <= 0.5 and faltas == 0
    print(f"I7: {len(erros)} imagens; erro médio {erros.mean():.4f} px; máximo {erros.max():.4f} px; sem detecção no Pi: {faltas}; critério ≤ 0,5 px: {'ok' if ok else 'FALHOU'}")
    return 0 if ok else 1


if __name__ == "__main__":
    if sys.argv[1] == "detectar":
        detectar(sys.argv[sys.argv.index("--saida") + 1])
    else:
        sys.exit(comparar(sys.argv[sys.argv.index("--pi") + 1]))
