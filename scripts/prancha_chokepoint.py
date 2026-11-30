#!/usr/bin/env python3
"""F2-T3: prancha com 5 quadros anotados por câmera de P1E_S1 (olhos em vermelho), para escolher a câmera (D32).
Uso: python scripts/prancha_chokepoint.py <saida.jpg>  (a imagem fica fora do Git)"""
import sys, cv2, numpy as np
from pathlib import Path
from frpi.io.chokepoint import ler_groundtruth, quadros
raiz = Path("~/tcc-dados/chokepoint/ex").expanduser()
out = Path(sys.argv[1])
linhas = []
for cam in (1, 2, 3):
    seq = f"P1E_S1_C{cam}"
    gt = ler_groundtruth(raiz / "groundtruth" / f"{seq}.xml")
    com = [k for k, v in gt.items() if v]
    sel = [com[int(i)] for i in np.linspace(0, len(com) - 1, 5)]
    imgs = []
    for k in sel:
        im = cv2.imread(str(raiz / "quadros" / seq / f"{k:08d}.jpg"))
        for o in gt[k]:
            for p in (o.esq, o.dir):
                cv2.circle(im, (int(p[0]), int(p[1])), 4, (0, 0, 255), -1)
        cv2.putText(im, f"{seq} q{k}", (10, 40), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 0), 3)
        imgs.append(cv2.resize(im, (400, 300)))
    linhas.append(np.hstack(imgs))
cv2.imwrite(str(out), np.vstack(linhas))
