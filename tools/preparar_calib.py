#!/usr/bin/env python3
"""F4-T1 (D1 = a, D31): os 500 itens de calibração do CelebA, com o mesmo pré-processamento da inferência.

Uso: python tools/preparar_calib.py [--saida ~/tcc-dados/calib_celeba]
Grava, fora do Git:
- recortes/<arquivo>.png: o recorte de referência (F3-T6) ou, se a referência falhou, o alinhamento pelos pontos
  anotados (`list_landmarks_align_celeba.txt`); entrada dos extratores (ONNX Runtime e `ncnn2table`);
- imagens/<arquivo>: a imagem alinhada inteira (178×218); o YuNet a estica para 640×640, como na inferência;
- scrfd640/<arquivo>.png: a imagem no canto superior esquerdo de um quadro 640×640 preto, como o SCRFDRede faz
  na inferência (o `ncnn2table` estica a imagem para a forma pedida, por isso o quadro já vai pronto);
- listas `calib_recortes.txt`, `calib_imagens.txt` e `calib_scrfd640.txt`.
"""
import argparse
import gzip
import csv
import json
import shutil
from pathlib import Path

import cv2
import numpy as np

from frpi.align import alinhar
from frpi.config import RAIZ_REPO, caminhos
from frpi.io.celeba import pontos_alinhados

ap = argparse.ArgumentParser()
ap.add_argument("--saida", type=Path, default=Path("~/tcc-dados/calib_celeba"))
a = ap.parse_args()
C = caminhos()
raiz = C["dados"] / "celeba"
s = a.saida.expanduser()
for sub in ("recortes", "imagens", "scrfd640"):
    (s / sub).mkdir(parents=True, exist_ok=True)
arqs = json.loads((RAIZ_REPO / "configs" / "splits" / "calib.json").read_text())["arquivos"]
idx = {r["arquivo"]: r for r in csv.DictReader(gzip.open(RAIZ_REPO / "configs" / "dados" / "recortes_celeba.csv.gz", "rt", encoding="utf-8"))}
gt = pontos_alinhados(raiz)
ref = fb = 0
listas = {"recortes": [], "imagens": [], "scrfd640": []}
for arq in arqs:
    img = cv2.imread(str(raiz / "img_align_celeba" / arq))
    nome = Path(arq).with_suffix(".png").name
    origem = C["dados"] / "recortes" / "celeba" / nome
    if idx[arq]["detectado"] == "1" and origem.exists():
        shutil.copyfile(origem, s / "recortes" / nome); ref += 1
    else:
        cv2.imwrite(str(s / "recortes" / nome), alinhar(img, np.array(gt[arq], dtype=np.float64).reshape(5, 2))); fb += 1
    shutil.copyfile(raiz / "img_align_celeba" / arq, s / "imagens" / arq)
    h, w = img.shape[:2]
    e = 640 / max(h, w)
    q = np.zeros((640, 640, 3), np.uint8)
    q[: int(h * e), : int(w * e)] = cv2.resize(img, (int(w * e), int(h * e)))
    cv2.imwrite(str(s / "scrfd640" / nome), q)
    listas["recortes"].append(str(s / "recortes" / nome))
    listas["imagens"].append(str(s / "imagens" / arq))
    listas["scrfd640"].append(str(s / "scrfd640" / nome))
for k, v in listas.items():
    (s / f"calib_{k}.txt").write_text("\n".join(v) + "\n")
print(f"calibração: {len(arqs)} itens; recortes da referência {ref}; alinhados pelos pontos anotados {fb}; pasta {s}")
