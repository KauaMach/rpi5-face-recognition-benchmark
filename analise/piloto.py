#!/usr/bin/env python3
"""Análise do piloto curto (plano F6-T1; D23): W, M, spinning, P4 e duração estimada do E1.

Uso: python analise/piloto.py resultados/PILOTO_<data> [resultados/PILOTO_<data>_P4] > analise/piloto.md
- Tempo por iteração = soma das etapas (det_* ou ext_*) da iteração.
- W: primeira iteração em que a mediana móvel (janela de 20) entra e fica a ±2% da mediana final (iterações 500–999),
  mais 50% de folga; vale o maior entre as execuções.
- M: menor M (em passos de 10) cujo IC95% da mediana (estatísticas de ordem) das M iterações após W fica a ±1% da
  mediana; vale o maior entre as execuções.
"""
import gzip
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
import pandas as pd


def carregar(d: Path) -> pd.DataFrame:
    with gzip.open(d / "brutos.csv.gz", "rt") as f:
        b = pd.read_csv(f)
    t = b.groupby(["run_id", "iter"], as_index=False)["ns"].sum()
    t["config"] = t["run_id"].str.rsplit("_r", n=1).str[0]
    return t


def w_execucao(ms: np.ndarray, janela=20, tol=0.02) -> int:
    final = np.median(ms[500:]) if len(ms) >= 1000 else np.median(ms[len(ms) // 2:])
    mov = pd.Series(ms).rolling(janela).median().to_numpy()
    fora = np.nonzero(np.abs(mov[janela - 1:] - final) > tol * final)[0]
    return int(fora[-1] + janela) if fora.size else janela - 1


def ic_mediana(x: np.ndarray) -> tuple[float, float]:
    x = np.sort(x); n = len(x)
    k = int(np.floor(n / 2 - 1.96 * np.sqrt(n) / 2)); j = int(np.ceil(n / 2 + 1.96 * np.sqrt(n) / 2))
    return x[max(k, 0)], x[min(j, n - 1)]


def m_execucao(ms: np.ndarray, W: int, tol=0.01) -> int:
    for M in range(10, len(ms) - W + 1, 10):
        x = ms[W:W + M]; med = np.median(x); lo, hi = ic_mediana(x)
        if (med - lo) <= tol * med and (hi - med) <= tol * med:
            return M
    return len(ms) - W


def main():
    d = Path(sys.argv[1]); t = carregar(d)
    ex = pd.read_csv(d / "execucoes.csv")
    print(f"# Piloto curto (D23) — {d.name}\n")
    print(f"Execuções: {len(ex)}; válidas: {int(ex['valida'].astype(str).eq('True').sum())}; temperatura inicial: {ex['temp_inicio_c'].min():.1f}–{ex['temp_inicio_c'].max():.1f} °C\n")
    print("| Configuração | Execução | W da execução | M da execução | p50 (ms) após W | p95 (ms) após W |\n| --- | --- | --- | --- | --- | --- |")
    Ws, Ms, p50 = [], [], defaultdict(list)
    for run, g in t.groupby("run_id"):
        ms = g.sort_values("iter")["ns"].to_numpy() / 1e6
        W = w_execucao(ms); M = m_execucao(ms, W)
        Ws.append(W); Ms.append(M); cfg = g["config"].iloc[0]; p50[cfg].append(np.median(ms[W:]))
        print(f"| {cfg} | {run} | {W} | {M} | {np.median(ms[W:]):.3f} | {np.percentile(ms[W:], 95):.3f} |")
    W_final = int(np.ceil(1.5 * max(Ws))); M_final = int(max(Ms))
    print(f"\n**W proposto = ⌈1,5 × {max(Ws)}⌉ = {W_final} iterações; M proposto = {M_final} iterações** (maiores valores entre as execuções).\n")
    med = {c: float(np.median(v)) for c, v in p50.items()}
    if "mbf_ort_fp32_t4" in med and "mbf_ort_fp32_t4_spin0" in med:
        print(f"Spinning (MBF, ORT FP32, 4 threads): p50 com allow_spinning=1: {med['mbf_ort_fp32_t4']:.3f} ms; com 0: {med['mbf_ort_fp32_t4_spin0']:.3f} ms.\n")
    if len(sys.argv) > 2:
        t4 = carregar(Path(sys.argv[2]))
        sem = float(np.median([np.median(g.sort_values('iter')['ns'].to_numpy()[W_final:] / 1e6) for _, g in t4.groupby('run_id')]))
        com = med.get("mbf_ort_fp32_t4")
        print(f"P4 (custo do sysmon, MBF ORT FP32 4 threads): p50 com sysmon {com:.3f} ms; sem sysmon {sem:.3f} ms; diferença {100 * (com - sem) / sem:+.2f}% (critério < 1%).\n")
    print("Medianas por configuração (ms):", {k: round(v, 3) for k, v in med.items()})


if __name__ == "__main__":
    main()
