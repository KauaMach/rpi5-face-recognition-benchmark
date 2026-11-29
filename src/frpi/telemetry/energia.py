"""Energia **estimada pelo PMIC** a partir do CSV do sysmon (plano, F1-T6; D19).

E = Σ P·Δt por trapézios, com o Δt medido (relógio monotônico do sysmon), numa janela com corte nas bordas
(padrão: 5 s). A energia incremental desconta a potência ociosa: E_inc = E − P_ociosa · T.
Toda energia daqui é estimativa: o PMIC não mede a corrente total de entrada (RC7).

Uso:
    python -m frpi.telemetry.energia --sysmon sysmon.csv [--inicio-ns N --fim-ns N] [--borda 5] \
        [--p-ociosa W] [--saida energia.csv]
A saída tem as colunas timestamp_utc, potencia_w (série da janela) e o resumo vai para a tela em JSON.
"""
from __future__ import annotations

import argparse
import csv
import json
import sys

import numpy as np


def integrar_trapezios(t_s: np.ndarray, p_w: np.ndarray) -> float:
    """Integral de P(t) por trapézios, com os intervalos reais entre amostras."""
    t = np.asarray(t_s, dtype=float)
    p = np.asarray(p_w, dtype=float)
    if t.size < 2:
        return 0.0
    if np.any(np.diff(t) <= 0):
        raise ValueError("carimbos de tempo não estritamente crescentes")
    return float(np.sum((p[1:] + p[:-1]) * np.diff(t) / 2.0))


def recortar(t_s: np.ndarray, p_w: np.ndarray, ini: float, fim: float) -> tuple[np.ndarray, np.ndarray]:
    """Recorta a série em [ini, fim], interpolando linearmente a potência nas bordas."""
    t = np.asarray(t_s, dtype=float)
    p = np.asarray(p_w, dtype=float)
    if not (t[0] <= ini < fim <= t[-1]):
        raise ValueError(f"janela [{ini}, {fim}] fora da série [{t[0]}, {t[-1]}]")
    dentro = (t > ini) & (t < fim)
    tt = np.concatenate(([ini], t[dentro], [fim]))
    pp = np.concatenate(([np.interp(ini, t, p)], p[dentro], [np.interp(fim, t, p)]))
    return tt, pp


def resumo_janela(t_s, p_w, ini: float, fim: float, borda_s: float = 5.0, p_ociosa_w: float | None = None) -> dict:
    """Resumo da energia estimada na janela [ini + borda, fim − borda]."""
    a, b = ini + borda_s, fim - borda_s
    if b <= a:
        raise ValueError("janela menor que as duas bordas")
    t, p = recortar(t_s, p_w, a, b)
    duracao = b - a
    e_total = integrar_trapezios(t, p)
    t_orig = np.asarray(t_s, dtype=float)
    sel = t_orig[(t_orig >= a) & (t_orig <= b)]
    lacunas = np.diff(np.concatenate(([a], sel, [b])))
    r = {
        "duracao_s": duracao,
        "e_total_j": e_total,
        "p_media_w": e_total / duracao,
        "n_amostras": int(sel.size),
        "amostras_por_s": sel.size / duracao,
        "maior_lacuna_s": float(lacunas.max()),
        "rotulo": "estimada pelo PMIC (D19)",
    }
    if p_ociosa_w is not None:
        r["p_ociosa_w"] = p_ociosa_w
        r["e_incremental_j"] = e_total - p_ociosa_w * duracao
    return r


def ler_sysmon(caminho: str) -> tuple[np.ndarray, np.ndarray, list[str]]:
    """Lê o CSV do sysmon: (t em s pelo mono_ns, pmic_w, timestamp_utc)."""
    mono, pot, ts = [], [], []
    with open(caminho, newline="", encoding="utf-8") as f:
        for linha in csv.DictReader(f):
            if linha.get("pmic_w") in (None, ""):
                continue
            mono.append(int(linha["mono_ns"]))
            pot.append(float(linha["pmic_w"]))
            ts.append(linha["timestamp_utc"])
    return np.asarray(mono, dtype=np.int64) / 1e9, np.asarray(pot), ts


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Energia estimada pelo PMIC a partir do sysmon (F1-T6).")
    ap.add_argument("--sysmon", required=True)
    ap.add_argument("--inicio-ns", type=int, help="início da janela (mono_ns); padrão: primeira amostra")
    ap.add_argument("--fim-ns", type=int, help="fim da janela (mono_ns); padrão: última amostra")
    ap.add_argument("--borda", type=float, default=5.0, help="corte em cada borda, em s (padrão: 5)")
    ap.add_argument("--p-ociosa", type=float, help="potência ociosa estimada, em W, para a energia incremental")
    ap.add_argument("--saida", help="CSV com timestamp_utc, potencia_w da janela")
    args = ap.parse_args(argv)

    t, p, ts = ler_sysmon(args.sysmon)
    ini = args.inicio_ns / 1e9 if args.inicio_ns else t[0]
    fim = args.fim_ns / 1e9 if args.fim_ns else t[-1]
    r = resumo_janela(t, p, ini, fim, args.borda, args.p_ociosa)
    if args.saida:
        a, b = ini + args.borda, fim - args.borda
        with open(args.saida, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["timestamp_utc", "potencia_w"])
            for ti, pi, si in zip(t, p, ts):
                if a <= ti <= b:
                    w.writerow([si, f"{pi:.6f}"])
    print(json.dumps(r, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
