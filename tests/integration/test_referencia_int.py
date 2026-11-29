"""Testes de integração com modelos e bases (pytest -m integracao): I2 e I3 (plano, §6.2)."""
from pathlib import Path

import cv2
import numpy as np
import pytest

from frpi.config import caminhos, modelos
from frpi.embed.preproc import preparar
from frpi.motores import RedeORT

pytestmark = pytest.mark.integracao
C, M = caminhos(), modelos()
RECORTES = sorted((C["dados"] / "recortes" / "lfw").rglob("*.png"))[:100]


def _cos(a, b):
    return float(a @ b / np.linalg.norm(a) / np.linalg.norm(b))


@pytest.mark.skipif(len(RECORTES) < 100, reason="recortes ausentes")
def test_i2_mbf_igual_ao_insightface():
    from insightface.model_zoo.arcface_onnx import ArcFaceONNX
    arq = str(C["modelos"] / M["mbf"]["arquivo"])
    ref = ArcFaceONNX(model_file=arq)
    rede = RedeORT(arq, threads=4)
    e = M["mbf"]["entrada"]
    cos = []
    for p in RECORTES:
        img = cv2.imread(str(p))
        nosso = rede.rodar(preparar(img, e["cor"], e["media"], e["escala"]))[0][0]
        cos.append(_cos(nosso, ref.get_feat(img)[0]))
    assert min(cos) >= 0.9999, f"cosseno mínimo {min(cos):.6f}"


@pytest.mark.skipif(len(RECORTES) < 100, reason="recortes ausentes")
def test_i3_edgeface_onnx_igual_ao_pytorch():
    import sys
    import torch
    sys.path.insert(0, str(Path("~/src/edgeface-gh").expanduser()))
    from backbones import get_model
    m = get_model("edgeface_xs_gamma_06")
    m.load_state_dict(torch.load(Path("~/src/edgeface-gh/checkpoints/edgeface_xs_gamma_06.pt").expanduser(), map_location="cpu"))
    m.eval()
    rede = RedeORT(str(C["modelos"] / M["edgeface_xs"]["arquivo"]), threads=4)
    e = M["edgeface_xs"]["entrada"]
    cos = []
    with torch.no_grad():
        for p in RECORTES:
            x = preparar(cv2.imread(str(p)), e["cor"], e["media"], e["escala"])
            cos.append(_cos(rede.rodar(x)[0][0], m(torch.from_numpy(x)).numpy()[0]))
    assert min(cos) >= 0.9999, f"cosseno mínimo {min(cos):.6f}"
