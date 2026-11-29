"""U5 (busca 1:N), U6 (template k) e U7 (FNIR, FPIR e τ) — plano, §6.1."""
import numpy as np
import pytest

from frpi.eval.openset import fnir, fpir, tau_para_fpir
from frpi.gallery import DESCONHECIDO, Galeria, decidir, template


def unit(n, d=512, seed=0):
    v = np.random.default_rng(seed).normal(size=(n, d)).astype(np.float32)
    return v / np.linalg.norm(v, axis=1, keepdims=True)


def test_u5_busca_igual_ao_laco():
    G = unit(1000); q = unit(1, seed=1)[0]
    gal = Galeria(G, list(range(1000)))
    i1, s1, i2, s2 = gal.buscar(q)
    esc = [float(g @ q) for g in G]  # laço explícito
    ordem = np.argsort(esc)[::-1]
    assert (i1, i2) == (ordem[0], ordem[1]) and s1 == pytest.approx(esc[ordem[0]], abs=1e-6)
    assert all(-1.0 <= e <= 1.0 for e in esc)
    idx, sc = gal.buscar_lote(unit(50, seed=2))
    assert idx.shape == (50,) and np.all(sc <= 1.0 + 1e-6)


def test_u5_filtro_por_rotulo():
    G = unit(10); rot = np.array([0, 1] * 5)
    i1, _, _, _ = Galeria(G, list(range(10)), rot).buscar(G[3], rotulo=1)
    assert i1 == 3 and rot[i1] == 1


def test_u6_template():
    e = unit(5, seed=3)
    t = template(e)
    assert np.linalg.norm(t) == pytest.approx(1.0, abs=1e-6)
    m = e.mean(0); np.testing.assert_allclose(t, m / np.linalg.norm(m), rtol=0, atol=1e-6)  # float32


def test_u7_metricas_a_mao():
    nao = np.array([0.9, 0.8, 0.7, 0.6, 0.5, 0.4, 0.3, 0.2, 0.1, 0.0])
    assert fpir(nao, 0.65) == pytest.approx(0.3)
    cad = np.array([0.95, 0.7, 0.6, 0.85]); acerto = np.array([True, True, True, False])
    assert fnir(cad, acerto, 0.65) == pytest.approx(0.5)  # 0,6 abaixo de τ e um erro de identidade
    t = tau_para_fpir(nao, 0.2)  # até 2 falsos positivos em 10
    assert abs(fpir(nao, t) - 0.2) <= 1 / len(nao) and fpir(nao, t) <= 0.2
    assert decidir(3, 0.7, 0.65) == 3 and decidir(3, 0.6, 0.65) == DESCONHECIDO
