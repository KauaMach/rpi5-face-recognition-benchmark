"""Pipeline sequencial: detecção → alinhamento → extração → busca → decisão (plano §2.1, F5-T4).

`processar(img)` devolve as decisões por rosto e os tempos por etapa (ns), no vocabulário da §7.2:
det_pre, det_inf, det_pos, alinh, ext_pre, ext_inf, ext_pos, busca, decisao e quadro (total do quadro).
"""
from __future__ import annotations

import time

import numpy as np

from frpi.align import alinhar
from frpi.gallery import DESCONHECIDO


class PipelineSequencial:
    def __init__(self, detector, extrator, galeria, tau: float):
        self.det, self.ext, self.gal, self.tau = detector, extrator, galeria, tau

    def processar(self, img: np.ndarray):
        t0 = time.perf_counter_ns()
        caixas, escores, pontos, tempos = self.det.detectar(img)
        tempos = dict(tempos)
        for k in ("alinh", "ext_pre", "ext_inf", "ext_pos", "busca", "decisao"):
            tempos[k] = 0
        decisoes = []
        for p in pontos:
            a0 = time.perf_counter_ns()
            rec = alinhar(img, p)
            tempos["alinh"] += time.perf_counter_ns() - a0
            e, te = self.ext.extrair(rec)
            for k, v in te.items():
                tempos[k] += v
            b0 = time.perf_counter_ns()
            i1, s1, _, _ = self.gal.buscar(e)
            b1 = time.perf_counter_ns()
            ident = i1 if s1 >= self.tau else DESCONHECIDO
            tempos["busca"] += b1 - b0
            tempos["decisao"] += time.perf_counter_ns() - b1
            decisoes.append((ident, s1))
        tempos["quadro"] = time.perf_counter_ns() - t0
        return decisoes, caixas, tempos
