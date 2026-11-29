"""Galeria, busca 1:N e decisão em conjunto aberto (plano, F5-T2).

Templates (k imagens: média dos embeddings L2, renormalizada), matriz float32 contígua, `escores = G @ q`, top-1 e
top-2 por `argpartition`, decisão por τ e filtro por rótulo (H5). Defina `OPENBLAS_NUM_THREADS=1` (registrado).
"""
from __future__ import annotations

import numpy as np

DESCONHECIDO = -1


def template(embs: np.ndarray) -> np.ndarray:
    """Média dos k embeddings normalizados, renormalizada (U6)."""
    e = np.asarray(embs, dtype=np.float32)
    e = e / np.linalg.norm(e, axis=1, keepdims=True)
    m = e.mean(0)
    return (m / np.linalg.norm(m)).astype(np.float32)


class Galeria:
    def __init__(self, templates: np.ndarray, ids: list, rotulos: np.ndarray | None = None):
        self.G = np.ascontiguousarray(templates, dtype=np.float32)
        self.ids = list(ids)
        self.rotulos = None if rotulos is None else np.asarray(rotulos)

    def buscar(self, q: np.ndarray, rotulo=None) -> tuple[int, float, int, float]:
        """(índice top-1, escore, índice top-2, escore) para uma sonda q normalizada; `rotulo` restringe à partição (H5)."""
        G, base = self.G, None
        if rotulo is not None and self.rotulos is not None:
            base = np.nonzero(self.rotulos == rotulo)[0]
            G = G[base]
        s = G @ np.asarray(q, dtype=np.float32)
        if s.size == 1:
            i1 = 0; i2 = 0
        else:
            top = np.argpartition(-s, 1)[:2]
            i1, i2 = (top if s[top[0]] >= s[top[1]] else top[::-1])
        r1, r2 = float(s[i1]), float(s[i2])
        if base is not None:
            i1, i2 = int(base[i1]), int(base[i2])
        return int(i1), r1, int(i2), r2

    def buscar_lote(self, Q: np.ndarray, bloco: int = 4096) -> tuple[np.ndarray, np.ndarray]:
        """Top-1 (índice, escore) de várias sondas, em blocos (para o E3)."""
        Q = np.ascontiguousarray(Q, dtype=np.float32)
        idx = np.empty(len(Q), dtype=np.int64); esc = np.empty(len(Q), dtype=np.float32)
        for i in range(0, len(Q), bloco):
            S = Q[i:i + bloco] @ self.G.T
            j = S.argmax(1)
            idx[i:i + bloco] = j; esc[i:i + bloco] = S[np.arange(len(j)), j]
        return idx, esc


def decidir(indice: int, escore: float, tau: float) -> int:
    """Identidade (índice na galeria) se escore ≥ τ; senão, desconhecido."""
    return indice if escore >= tau else DESCONHECIDO
