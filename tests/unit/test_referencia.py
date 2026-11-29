"""U1 (alinhamento), U4 (pré-processamento) e U8 (LFW em 10 partições) — plano, §6.1."""
import numpy as np
import pytest

from frpi.align import ARCFACE_112, alinhar, umeyama
from frpi.embed.preproc import l2, preparar
from frpi.eval.lfw import acuracia_10_particoes


def test_u1_umeyama_recupera_similaridade():
    ang, s, t = np.deg2rad(10), 1.3, np.array([25.0, -7.0])
    r = np.array([[np.cos(ang), -np.sin(ang)], [np.sin(ang), np.cos(ang)]])
    src = ARCFACE_112 @ (s * r).T + t  # pontos do modelo transformados
    m = umeyama(src, ARCFACE_112)  # deve desfazer a transformação
    reproj = src @ m[:, :2].T + m[:, 2]
    assert np.abs(reproj - ARCFACE_112).max() < 1e-3


def test_u1_recorte_112():
    img = np.random.default_rng(0).integers(0, 255, (300, 400, 3), dtype=np.uint8)
    rec = alinhar(img, ARCFACE_112 * 2 + 50)
    assert rec.shape == (112, 112, 3) and rec.dtype == np.uint8


def test_u4_imagem_constante_e_canais():
    img = np.zeros((112, 112, 3), np.uint8)
    img[..., 0], img[..., 1], img[..., 2] = 10, 128, 250  # B, G, R
    x = preparar(img, "RGB", 127.5, 1 / 127.5)
    assert x.shape == (1, 3, 112, 112) and x.dtype == np.float32
    np.testing.assert_allclose(x[0, :, 0, 0], [(250 - 127.5) / 127.5, (128 - 127.5) / 127.5, (10 - 127.5) / 127.5], rtol=1e-6)
    y = preparar(img, "BGR", 0.0, 1.0)
    np.testing.assert_array_equal(y[0, :, 5, 5], [10, 128, 250])


def test_l2():
    e = l2(np.array([[3.0, 4.0], [0.0, 2.0]]))
    np.testing.assert_allclose(np.linalg.norm(e, axis=1), 1.0, rtol=1e-6)


def test_u8_separaveis_e_aleatorios():
    rng = np.random.default_rng(1)
    part = np.repeat(np.arange(10), 600)
    iguais = np.tile(np.r_[np.ones(300, bool), np.zeros(300, bool)], 10)
    sep = np.where(iguais, rng.uniform(0.6, 1.0, 6000), rng.uniform(-0.2, 0.4, 6000))
    assert acuracia_10_particoes(sep, iguais, part)["acuracia_media"] == pytest.approx(1.0)
    alea = rng.uniform(-1, 1, 6000)
    assert abs(acuracia_10_particoes(alea, iguais, part)["acuracia_media"] - 0.5) < 0.05
