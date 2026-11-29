"""U2 (decodificação do YuNet), U3 (NMS) e U15 (decodificação do SCRFD), com tensores sintéticos — plano, §6.1."""
import numpy as np
import pytest

from frpi.detect.detectores import SCRFDRede, YuNetRede, nms


class RedeFalsa:
    def __init__(self, saidas, nomes=None):
        self.saidas, self.nomes_saida = saidas, nomes

    def rodar(self, x):
        return self.saidas


def test_u3_nms():
    caixas = np.array([[0, 0, 10, 10], [1, 1, 10, 10], [20, 20, 30, 30], [0, 0, 9, 9]], np.float32)
    escores = np.array([0.9, 0.8, 0.7, 0.95], np.float32)
    assert nms(caixas, escores, 0.3).tolist() == [3, 2]


def test_u2_yunet_uma_face():
    L = A = 64  # strides 8/16/32 -> grades 8×8, 4×4, 2×2
    nomes = [f"{t}_{s}" for t in ("cls", "obj", "bbox", "kps") for s in (8, 16, 32)]
    saidas = []
    for t in ("cls", "obj", "bbox", "kps"):
        for s in (8, 16, 32):
            n = (L // s) * (A // s)
            saidas.append(np.zeros((1, n, {"cls": 1, "obj": 1, "bbox": 4, "kps": 10}[t]), np.float32))
    # uma face na célula (linha 2, coluna 3) do stride 16: índice 2*4+3 = 11
    i = 11
    saidas[nomes.index("cls_16")][0, i, 0] = 0.95
    saidas[nomes.index("obj_16")][0, i, 0] = 0.95
    saidas[nomes.index("bbox_16")][0, i] = [0.5, 0.25, np.log(2.0), np.log(3.0)]
    saidas[nomes.index("kps_16")][0, i] = np.arange(10) / 10.0
    det = YuNetRede(RedeFalsa(saidas, nomes), entrada=(L, A), limiar=0.9)
    caixas, escores, pontos, _ = det.detectar(np.zeros((A, L, 3), np.uint8))
    cx, cy, w, h = (3 + 0.5) * 16, (2 + 0.25) * 16, 2 * 16, 3 * 16
    np.testing.assert_allclose(caixas[0], [cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], atol=1e-4)
    assert escores[0] == pytest.approx(0.95, abs=1e-6)
    kp = np.arange(10) / 10.0
    np.testing.assert_allclose(pontos[0, :, 0], (kp[0::2] + 3) * 16, atol=1e-4)
    np.testing.assert_allclose(pontos[0, :, 1], (kp[1::2] + 2) * 16, atol=1e-4)


def test_u15_scrfd_uma_face():
    L = A = 64
    saidas = []
    for comp, dim in (("sc", 1), ("bb", 4), ("kp", 10)):
        for s in (8, 16, 32):
            saidas.append(np.zeros(((L // s) * (A // s) * 2, dim), np.float32))
    # stride 8, posição (linha 1, coluna 2), âncora 1: índice (1*8+2)*2+1 = 21; centro (16, 8)
    j = 21
    saidas[0][j, 0] = 0.9
    saidas[3][j] = [1.0, 0.5, 2.0, 1.5]  # distâncias em unidades de stride
    saidas[6][j] = [0.1 * k for k in range(10)]
    det = SCRFDRede(RedeFalsa(saidas), entrada=(L, A), limiar=0.5)
    caixas, escores, pontos, _ = det.detectar(np.zeros((A, L, 3), np.uint8))
    cx, cy = 2 * 8, 1 * 8
    np.testing.assert_allclose(caixas[0], [cx - 8, cy - 4, cx + 16, cy + 12], atol=1e-4)
    assert escores[0] == pytest.approx(0.9)
    kp = np.array([0.1 * k for k in range(10)]) * 8
    np.testing.assert_allclose(pontos[0, :, 0], cx + kp[0::2], atol=1e-4)
    np.testing.assert_allclose(pontos[0, :, 1], cy + kp[1::2], atol=1e-4)
