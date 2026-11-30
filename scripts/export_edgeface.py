#!/usr/bin/env python3
"""Exporta o EdgeFace-XS (γ = 0,6) para ONNX (opset 17, forma fixa) e TorchScript, e confere o I3 (plano, F3-T2).

Uso: python scripts/export_edgeface.py --repo ~/src/edgeface-gh --saida ~/tcc-modelos/onnx [--recortes DIR]
O modelo é montado com o código oficial (`backbones.get_model`) e o checkpoint do repositório.
I3: cosseno entre ONNX Runtime e PyTorch em 100 recortes (≥ 0,9999). Sem recortes, usa 100 entradas aleatórias
e avisa que o I3 definitivo exige recortes reais.
"""
import argparse
import sys
from pathlib import Path

import numpy as np
import onnxruntime as ort
import torch

ap = argparse.ArgumentParser()
ap.add_argument("--repo", type=Path, required=True)
ap.add_argument("--saida", type=Path, required=True)
ap.add_argument("--recortes", type=Path, help="pasta com recortes 112×112 (PNG) para o I3")
a = ap.parse_args()
sys.path.insert(0, str(a.repo.expanduser()))
from backbones import get_model  # noqa: E402

nome = "edgeface_xs_gamma_06"
modelo = get_model(nome)
modelo.load_state_dict(torch.load(a.repo.expanduser() / "checkpoints" / f"{nome}.pt", map_location="cpu"))
modelo.eval()
a.saida.mkdir(parents=True, exist_ok=True)
x = torch.randn(1, 3, 112, 112)
onnx_path, pt_path = a.saida / "edgeface_xs.onnx", a.saida / "edgeface_xs.pt"
with torch.no_grad():
    torch.onnx.export(modelo, x, str(onnx_path), opset_version=17, input_names=["input"], output_names=["emb"], dynamo=False)
    torch.jit.trace(modelo, x).save(str(pt_path))
print(f"exportado: {onnx_path} e {pt_path}")

# I3
if a.recortes:
    import cv2
    arqs = sorted(a.recortes.expanduser().rglob("*.png"))[:100]
    lote = np.stack([cv2.imread(str(p))[..., ::-1] for p in arqs]).astype(np.float32)
    lote = ((lote - 127.5) / 127.5).transpose(0, 3, 1, 2)
    fonte = f"{len(arqs)} recortes reais"
else:
    lote = np.random.default_rng(0).uniform(-1, 1, (100, 3, 112, 112)).astype(np.float32)
    fonte = "100 entradas aleatórias (I3 definitivo exige recortes reais)"
sess = ort.InferenceSession(str(onnx_path), providers=["CPUExecutionProvider"])
cos = []
with torch.no_grad():
    for i in range(lote.shape[0]):
        e_t = modelo(torch.from_numpy(lote[i:i + 1])).numpy()[0]
        e_o = sess.run(None, {"input": lote[i:i + 1]})[0][0]
        cos.append(float(e_t @ e_o / np.linalg.norm(e_t) / np.linalg.norm(e_o)))
cos = np.array(cos)
print(f"I3 ({fonte}): cosseno mínimo {cos.min():.6f}, médio {cos.mean():.6f}; critério ≥ 0,9999: {'ok' if cos.min() >= 0.9999 else 'FALHOU'}")
