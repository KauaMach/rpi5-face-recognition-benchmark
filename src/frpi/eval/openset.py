"""Métricas de identificação em conjunto aberto (plano, §7.1; F5-T2 e E3).

- FPIR(τ): fração das buscas não cadastradas com top-1 ≥ τ.
- FNIR(τ): fração das buscas cadastradas em que o top-1 não é o par ou tem escore < τ (rank 1, definição do NIST).
- τ para o FPIR alvo: quantil (1 − alvo) dos escores top-1 não cadastrados.
- TPIR rank-1: fração das buscas cadastradas com o top-1 correto, sem limiar.
"""
from __future__ import annotations

import numpy as np


def fpir(esc_nao: np.ndarray, tau: float) -> float:
    return float(np.mean(np.asarray(esc_nao) >= tau))


def fnir(esc_cad: np.ndarray, acerto_cad: np.ndarray, tau: float) -> float:
    esc_cad, acerto_cad = np.asarray(esc_cad), np.asarray(acerto_cad, dtype=bool)
    return float(np.mean(~acerto_cad | (esc_cad < tau)))


def tau_para_fpir(esc_nao: np.ndarray, alvo: float) -> float:
    """Menor τ com FPIR(τ) ≤ alvo, tomado nos próprios escores (FPIR obtido = alvo ± 1/n)."""
    s = np.sort(np.asarray(esc_nao, dtype=np.float64))[::-1]
    k = int(np.floor(alvo * len(s)))  # até k falsos positivos permitidos
    if k >= len(s):
        return float(s[-1])
    return float(np.nextafter(s[k], np.inf))  # τ logo acima do (k+1)-ésimo maior escore


def det(esc_cad, acerto_cad, esc_nao, n_pontos: int = 200) -> list[tuple[float, float, float]]:
    """Pontos (τ, FPIR, FNIR) da curva DET."""
    taus = np.quantile(np.concatenate([np.asarray(esc_cad), np.asarray(esc_nao)]), np.linspace(0, 1, n_pontos))
    return [(float(t), fpir(esc_nao, t), fnir(esc_cad, acerto_cad, t)) for t in taus]
