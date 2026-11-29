"""U10 — energia: potência constante de 5 W por 60 s, amostrada a 2,5 Hz com variação no intervalo (plano, §6.1)."""
import numpy as np
import pytest

from frpi.telemetry import energia


def serie_5w(seed: int = 0):
    rng = np.random.default_rng(seed)
    passos = 0.4 + rng.uniform(-0.1, 0.1, size=200)  # 2,5 Hz com variação de ±25% no intervalo
    t = np.concatenate(([0.0], np.cumsum(passos)))
    t = t[t < 60.0]
    t = np.append(t, 60.0)
    return t, np.full(t.size, 5.0)


def test_u10_300j():
    t, p = serie_5w()
    e = energia.integrar_trapezios(t, p)
    assert e == pytest.approx(300.0, rel=0.005)


def test_u10_cortes_de_borda():
    t, p = serie_5w(seed=1)
    r = energia.resumo_janela(t, p, 0.0, 60.0, borda_s=5.0, p_ociosa_w=2.0)
    assert r["duracao_s"] == pytest.approx(50.0)
    assert r["e_total_j"] == pytest.approx(250.0, rel=0.005)
    assert r["p_media_w"] == pytest.approx(5.0, rel=0.005)
    assert r["e_incremental_j"] == pytest.approx(250.0 - 2.0 * 50.0, rel=0.005)
    assert 2.0 < r["amostras_por_s"] < 3.0
    assert r["maior_lacuna_s"] <= 0.5 + 1e-9


def test_rampa_trapezios_exata():
    # P(t) = t em [0, 10] -> E = 50 J exatamente pelos trapézios
    t = np.linspace(0.0, 10.0, 11)
    assert energia.integrar_trapezios(t, t) == pytest.approx(50.0)


def test_tempo_nao_crescente_falha():
    with pytest.raises(ValueError):
        energia.integrar_trapezios(np.array([0.0, 1.0, 1.0]), np.array([1.0, 1.0, 1.0]))
