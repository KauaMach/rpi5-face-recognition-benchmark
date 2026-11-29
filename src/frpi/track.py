"""Rastreador guloso por IoU e política de extração do O2 (plano, F5-T3; RF7).

- Associação gulosa: pares (trilha, detecção) em ordem decrescente de IoU, aceitos se IoU ≥ `iou_min` (0,3);
- trilha sem detecção envelhece; some quando passa de `max_age` quadros (5) sem detecção;
- extração no nascimento da trilha e a cada K quadros desde a última extração (K = 1: extrai em todo quadro, sem O2);
- identidade da trilha = decisão sobre a média renormalizada dos embeddings extraídos (`template`).
Valores iniciais registrados no plano; K vem do E5a (F8-T3).
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np


def iou_matriz(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """IoU entre caixas a (n×4) e b (m×4) no formato x1, y1, x2, y2."""
    if len(a) == 0 or len(b) == 0:
        return np.zeros((len(a), len(b)), np.float32)
    x1 = np.maximum(a[:, None, 0], b[None, :, 0]); y1 = np.maximum(a[:, None, 1], b[None, :, 1])
    x2 = np.minimum(a[:, None, 2], b[None, :, 2]); y2 = np.minimum(a[:, None, 3], b[None, :, 3])
    inter = np.clip(x2 - x1, 0, None) * np.clip(y2 - y1, 0, None)
    area = lambda c: (c[:, 2] - c[:, 0]) * (c[:, 3] - c[:, 1])  # noqa: E731
    return inter / (area(a)[:, None] + area(b)[None, :] - inter + 1e-9)


@dataclass
class Trilha:
    tid: int
    caixa: np.ndarray
    nascimento: int
    ultimo_visto: int
    ultima_extracao: int = -10**9
    idade: int = 0  # quadros seguidos sem detecção
    embeddings: list = field(default_factory=list)
    quadros: int = 0  # quadros com detecção associada


class Rastreador:
    def __init__(self, iou_min: float = 0.3, max_age: int = 5, K: int = 1):
        self.iou_min, self.max_age, self.K = iou_min, max_age, max(1, int(K))
        self.ativas: dict[int, Trilha] = {}
        self.encerradas: list[Trilha] = []
        self.proximo = 0
        self.nascimentos = 0
        self.extracoes = 0

    def reiniciar(self):
        """Encerra todas as trilhas (fim do trecho ou nova volta do laço)."""
        self.encerradas.extend(self.ativas.values())
        self.ativas = {}

    def atualizar(self, q: int, caixas: np.ndarray) -> list[tuple[int, int, bool]]:
        """Quadro q com as caixas detectadas → [(tid, índice da detecção, extrair?)] para cada detecção."""
        caixas = np.asarray(caixas, np.float32).reshape(-1, 4)
        tids = list(self.ativas)
        M = iou_matriz(np.stack([self.ativas[t].caixa for t in tids]) if tids else np.zeros((0, 4), np.float32), caixas)
        pares = sorted(((M[i, j], i, j) for i in range(len(tids)) for j in range(len(caixas)) if M[i, j] >= self.iou_min), reverse=True)
        usados_t, usados_d, assoc = set(), set(), {}
        for _, i, j in pares:
            if i in usados_t or j in usados_d:
                continue
            usados_t.add(i); usados_d.add(j); assoc[j] = tids[i]
        for i, t in enumerate(tids):
            if i not in usados_t:
                tr = self.ativas[t]
                tr.idade += 1
                if tr.idade > self.max_age:
                    self.encerradas.append(self.ativas.pop(t))
        saida = []
        for j in range(len(caixas)):
            if j in assoc:
                tr = self.ativas[assoc[j]]
                tr.caixa, tr.ultimo_visto, tr.idade = caixas[j], q, 0
            else:
                tr = Trilha(self.proximo, caixas[j], q, q)
                self.ativas[tr.tid] = tr; self.proximo += 1; self.nascimentos += 1
            tr.quadros += 1
            extrair = q - tr.ultima_extracao >= self.K
            if extrair:
                tr.ultima_extracao = q; self.extracoes += 1
            saida.append((tr.tid, j, extrair))
        return saida

    def trilha(self, tid: int) -> Trilha | None:
        return self.ativas.get(tid) or next((t for t in self.encerradas if t.tid == tid), None)
