#!/usr/bin/env python3
"""I4: NCNN FP32 × ONNX Runtime FP32, por modelo (plano, §6.2).

Uso: python scripts/i4_ncnn.py [--threads 4] [--int8]   (--int8: I5, INT8 × FP32 no mesmo motor, depois do F4)
Extratores: cosseno dos embeddings em 500 recortes (média ≥ 0,999 e mínimo ≥ 0,99).
Detectores: diferença máxima absoluta nas saídas brutas em 200 imagens, saída por saída (registro; a concordância
das detecções é o I1/I11, depois do F5-T1). Também confere que a saída i do NCNN corresponde à saída i do ONNX.
"""
import argparse

import cv2
import numpy as np

from frpi.config import caminhos, modelos
from frpi.embed.preproc import preparar
from frpi.motores import RedeNCNN, RedeORT

ap = argparse.ArgumentParser()
ap.add_argument("--threads", type=int, default=4)
a = ap.parse_args()
C, M = caminhos(), modelos()
rec = sorted((C["dados"] / "recortes" / "lfw").rglob("*.png"))
recortes = rec[::max(1, len(rec) // 500)][:500]
imgs = sorted((C["dados"] / "lfw_sk" / "lfw_home" / "lfw").glob("*/*.jpg"))[::66][:200]
falhou = False
for mod in ("mbf",):  # EdgeFace-XS: RC1, só ONNX Runtime
    ort = RedeORT(str(C["modelos"] / M[mod]["arquivo"]), a.threads)
    nc = RedeNCNN(str(C["modelos"] / "ncnn" / f"{mod}.param"), str(C["modelos"] / "ncnn" / f"{mod}.bin"), a.threads, n_saidas=1)
    e = M[mod]["entrada"]
    cos = []
    for p in recortes:
        x = preparar(cv2.imread(str(p)), e["cor"], e["media"], e["escala"])
        u, v = ort.rodar(x)[0].ravel(), nc.rodar(x)[0].ravel()
        cos.append(float(u @ v / np.linalg.norm(u) / np.linalg.norm(v)))
    cos = np.array(cos)
    ok = cos.mean() >= 0.999 and cos.min() >= 0.99
    falhou |= not ok
    print(f"I4 {mod}: {len(cos)} recortes; cosseno médio {cos.mean():.6f}, mínimo {cos.min():.6f}: {'ok' if ok else 'FALHOU'}")


def blob_yunet(img):
    x = cv2.resize(img, (640, 640))
    return np.ascontiguousarray(x.transpose(2, 0, 1)[None], dtype=np.float32)


def blob_scrfd(img):
    h, w = img.shape[:2]
    s = 640 / max(h, w)
    x = np.zeros((640, 640, 3), np.uint8)
    x[: int(h * s), : int(w * s)] = cv2.resize(img, (int(w * s), int(h * s)))
    return np.ascontiguousarray(((x[..., ::-1].astype(np.float32) - 127.5) / 128.0).transpose(2, 0, 1)[None])


for mod, nome, n, prep in (("yunet", "yunet", 12, blob_yunet), ("scrfd500m", "scrfd500m", 9, blob_scrfd)):
    ort = RedeORT(str(C["modelos"] / M[mod]["arquivo"]), a.threads)
    nc = RedeNCNN(str(C["modelos"] / "ncnn" / f"{nome}.param"), str(C["modelos"] / "ncnn" / f"{nome}.bin"), a.threads, n_saidas=n)
    dif = np.zeros(n); escala = np.zeros(n)
    for p in imgs:
        x = prep(cv2.imread(str(p)))
        uo, un = ort.rodar(x), nc.rodar(x)
        for i in range(n):
            o, q = uo[i].reshape(-1), un[i].reshape(-1)
            if o.size != q.size:
                raise SystemExit(f"{mod}: saída {i} com tamanho {o.size} (ONNX) × {q.size} (NCNN): ordem das saídas diferente")
            dif[i] = max(dif[i], float(np.abs(o - q).max())); escala[i] = max(escala[i], float(np.abs(o).max()))
    print(f"I4 {mod}: {len(imgs)} imagens; diferença máxima absoluta por saída (saída: dif / máx |ONNX|): " +
          ", ".join(f"{ort.nomes_saida[i]}: {dif[i]:.2e}/{escala[i]:.2f}" for i in range(n)))
raise SystemExit(1 if falhou else 0)
