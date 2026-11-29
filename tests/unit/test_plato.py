"""D38 — critério de platô ocioso do E6."""
import numpy as np

from frpi.bench.e1 import plato_atingido


def serie(f, dur=600, passo=5):
    return [(float(t), float(f(t))) for t in np.arange(0, dur, passo)]


def test_plato_constante():
    assert plato_atingido(serie(lambda t: 55.0))


def test_resfriando_rapido_nao_e_plato():
    assert not plato_atingido(serie(lambda t: 70 - 0.02 * t))  # 1,2 °C/min


def test_curva_assintotica_chega_ao_plato():
    s = serie(lambda t: 55 + 15 * np.exp(-t / 120), dur=1500)
    assert not plato_atingido(s[:60]) and plato_atingido(s)


def test_pouca_amostra():
    assert not plato_atingido(serie(lambda t: 55.0, dur=200))
