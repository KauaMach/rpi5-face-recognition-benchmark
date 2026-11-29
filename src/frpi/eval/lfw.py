"""Acurácia de verificação no LFW em 10 partições (plano, F3-T5, F3-T7 e E2).

Para cada partição de teste, o limiar de cosseno é escolhido nas 9 partições de treino (o que maximiza a
acurácia de treino) e aplicado na de teste. Relata média ± desvio das 10 acurácias.
"""
from __future__ import annotations

import numpy as np


def melhor_limiar(escores: np.ndarray, iguais: np.ndarray) -> float:
    """Limiar que maximiza a acurácia (testa os pontos médios entre escores ordenados)."""
    s = np.sort(np.unique(escores))
    candidatos = np.concatenate(([s[0] - 1e-6], (s[1:] + s[:-1]) / 2, [s[-1] + 1e-6]))
    acc = [np.mean((escores >= t) == iguais) for t in candidatos]
    return float(candidatos[int(np.argmax(acc))])


def acuracia_10_particoes(escores: np.ndarray, iguais: np.ndarray, particao: np.ndarray) -> dict:
    escores = np.asarray(escores, dtype=np.float64)
    iguais = np.asarray(iguais, dtype=bool)
    particao = np.asarray(particao)
    accs, limiares = [], []
    for k in np.unique(particao):
        treino, teste = particao != k, particao == k
        t = melhor_limiar(escores[treino], iguais[treino])
        accs.append(float(np.mean((escores[teste] >= t) == iguais[teste])))
        limiares.append(t)
    return {"acuracia_media": float(np.mean(accs)), "acuracia_desvio": float(np.std(accs)),
            "acuracias": accs, "limiares": limiares}
