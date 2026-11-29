#!/usr/bin/env python3
"""Galeria do vídeo (F8-T1; D32): pessoas conhecidas do ChokePoint (k = 5, sessão S1) + 1.000 distratores do CelebA.

Uso (no Pi): python tools/galeria_video.py --modelo mbf --motor ort --precisao fp32 [--threads 4]
Cadastro do ChokePoint (regra de chokepoint.json): para cada pessoa conhecida, os quadros anotados de P1E_S1_C1 com
distância entre os olhos ≥ a mediana da pessoa; 5 igualmente espaçados (se um falhar, o próximo candidato). O rosto
vem do detector de referência (FaceDetectorYN FP32) no quadro original 800×600, aceito se o erro de Jesorsky contra
os olhos anotados for ≤ 0,25, e é alinhado para 112×112. Distratores: as 5 primeiras imagens de cada identidade
(recortes de referência do F3-T6 que existirem). Template = média renormalizada (k = 5).
Grava ~/tcc-dados/galerias/<modelo>_<motor>_<precisao>.npz (templates, ids) e, versionado,
resultados/galeria_video_cadastro.csv (quadros usados no cadastro).
"""
import argparse
import csv
import json
from pathlib import Path

import cv2
import numpy as np

from frpi.align import alinhar
from frpi.bench import fabrica
from frpi.config import RAIZ_REPO, caminhos
from frpi.gallery import template
from frpi.io.chokepoint import ler_groundtruth

ap = argparse.ArgumentParser()
ap.add_argument("--modelo", required=True)
ap.add_argument("--motor", default="ort")
ap.add_argument("--precisao", default="fp32")
ap.add_argument("--threads", type=int, default=4)
a = ap.parse_args()
C = caminhos()
D = C["dados"]
sp = RAIZ_REPO / "configs" / "splits"
ck_cfg = json.loads((sp / "chokepoint.json").read_text())
o = json.loads((sp / "celeba_openset.json").read_text())
ext = fabrica.criar(a.modelo, a.motor, a.precisao, a.threads)
ck = D / "chokepoint" / "ex"
seq = ck_cfg["sequencia_cadastro"]
gt = ler_groundtruth(ck / "groundtruth" / f"{seq}.xml")
ref = fabrica.criar("facedetectoryn", "ocv", "fp32", a.threads, entrada=(800, 600))
templates, ids, usados = [], [], []
for pessoa in ck_cfg["conhecidas"]:
    anot = [(q, o_) for q, lista in sorted(gt.items()) for o_ in lista if o_.pessoa == pessoa]
    med = float(np.median([x.dist_olhos for _, x in anot]))
    cand = [(q, x) for q, x in anot if x.dist_olhos >= med]
    alvo = [int(round(v)) for v in np.linspace(0, len(cand) - 1, 5)]
    ordem = alvo + [i for i in range(len(cand)) if i not in alvo]
    embs = []
    for i in ordem:
        if len(embs) == 5:
            break
        q, x = cand[i]
        img = cv2.imread(str(ck / "quadros" / seq / f"{q:08d}.jpg"))
        caixas, _, pontos, _ = ref.detectar(img)
        io = x.dist_olhos
        erros = [max(np.linalg.norm(p[0] - np.array(x.esq)), np.linalg.norm(p[1] - np.array(x.dir))) / io for p in pontos]
        if not erros or min(erros) > 0.25:
            continue
        embs.append(ext.extrair(alinhar(img, pontos[int(np.argmin(erros))]))[0])
        usados.append({"id": f"ck_{pessoa}", "fonte": seq, "item": q, "erro_jesorsky": round(min(erros), 4)})
    templates.append(template(np.stack(embs))); ids.append(f"ck_{pessoa}")
rec = D / "recortes" / "celeba"
for i in ck_cfg["distratores_celeba"]:
    arqs = [f for f in o["imagens"][str(i)][:5] if (rec / Path(f).with_suffix(".png")).exists()]
    if not arqs:
        continue
    embs = [ext.extrair(cv2.imread(str(rec / Path(f).with_suffix(".png"))))[0] for f in arqs]
    templates.append(template(np.stack(embs))); ids.append(f"celeba_{i}")
    usados.extend({"id": f"celeba_{i}", "fonte": "celeba", "item": f, "erro_jesorsky": ""} for f in arqs)
destino = D / "galerias" / f"{a.modelo}_{a.motor}_{a.precisao}.npz"
destino.parent.mkdir(parents=True, exist_ok=True)
np.savez(destino, templates=np.stack(templates).astype(np.float32), ids=np.array(ids))
saida_csv = RAIZ_REPO / "resultados" / "galeria_video_cadastro.csv"
if not saida_csv.exists():
    with open(saida_csv, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(usados[0])); w.writeheader(); w.writerows(usados)
n_ck = sum(1 for x in ids if x.startswith("ck_"))
print(f"{destino}: {len(ids)} identidades ({n_ck} do ChokePoint, {len(ids) - n_ck} distratores); "
      f"imagens do ChokePoint por pessoa: {[sum(1 for u in usados if u['id'] == x) for x in ids if x.startswith('ck_')]}")
