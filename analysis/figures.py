#!/usr/bin/env python3
"""Figuras da §7.5 a partir das tabelas de analysis/gerar_tudo.py e dos CSV brutos.

Uso: python analysis/figures.py --tabelas analysis/tables --e3 results/E3pi_<data> [--estilo cor|cinza] [--saida DIR]
--estilo cor (padrão): paleta categórica validada (separação para daltônicos ΔE ≥ 8), grava em analysis/figures/.
--estilo cinza: versão legível em preto e branco (tons de cinza, hachuras e estilos de linha), grava em
analysis/figures_cinza/; é o backup para impressão sem cor.
Fig. 1: p50 por modelo × motor × precisão (4 threads, 640×640/112×112), com IC95%. Fig. 2: speedup × threads.
Fig. 3: DET (N = 1.000, k = 1, sorteio 1). Fig. 4: FNIR a FPIR de 1% × N (média ± desvio). Fig. O1: detecção e tempo.
Em cor, cada modelo, variante ou configuração tem sempre a mesma cor em todas as figuras (a cor segue a entidade), e o
estilo de linha e o marcador continuam distinguindo as séries.
"""
import argparse
import gzip
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

plt.rcParams.update({"font.size": 9, "figure.dpi": 150, "axes.grid": True, "grid.alpha": 0.3})
HACH = ["", "//", "..", "xx", "\\\\", "--"]
CINZAS = ["0.1", "0.35", "0.55", "0.75", "0.95"]

COR = True
# Paleta categórica (ordem fixa; os 6 primeiros slots passam na validação de lightness, croma e separação CVD).
PAL = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17"]
TINTA, TINTA2, GRADE = "#191919", "#666666", "#d9d9d9"
VAR_ORDEM = ["ort fp32", "ort int8", "ncnn fp32", "ncnn int8", "ocv fp32"]
MOD_ORDEM = ("facedetectoryn", "yunet", "scrfd500m", "mbf", "edgeface_xs")
CONF_ORDEM = [("mbf", "ort", "fp32"), ("mbf", "ort", "int8"), ("mbf", "ncnn", "fp32"), ("mbf", "ncnn", "int8"),
              ("edgeface_xs", "ort", "fp32"), ("edgeface_xs", "ort", "int8")]
ESTILOS = ["-", "--", ":", "-.", (0, (5, 1)), (0, (3, 1, 1, 1))]


def estilo_cor():
    plt.rcParams.update({
        "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#8a8a8a", "axes.axisbelow": True,
        "grid.color": GRADE, "grid.alpha": 1.0, "grid.linewidth": 0.6,
        "text.color": TINTA, "axes.labelcolor": TINTA, "axes.titlecolor": TINTA,
        "xtick.color": TINTA2, "ytick.color": TINTA2,
        "legend.frameon": True, "legend.facecolor": "white", "legend.edgecolor": "none", "legend.framealpha": 0.9,
    })


def cor_conf(m, mo, pr, k):
    """Cor da configuração (extrator, motor, precisão): fixa em cor; preto e cinza no estilo cinza."""
    if COR and (m, mo, pr) in CONF_ORDEM:
        return PAL[CONF_ORDEM.index((m, mo, pr))]
    return "black" if k < 3 else "0.5"


def salvar(fig, saida: Path, nome: str):
    fig.tight_layout()
    for ext in ("pdf", "png"):
        fig.savefig(saida / f"{nome}.{ext}")
    plt.close(fig)


def fig1(t3: pd.DataFrame, saida: Path):
    t = t3[(t3["threads"] == 4) & t3["entrada"].isin(["640x640", "112x112"])].copy()
    t["variante"] = t["motor"] + " " + t["precisao"]
    mods = [m for m in ("facedetectoryn", "yunet", "scrfd500m", "mbf", "edgeface_xs") if m in set(t["modelo"])]
    vars_ = sorted(t["variante"].unique())
    fig, ax = plt.subplots(figsize=(7, 3.2))
    larg = 0.8 / len(vars_)
    for j, v in enumerate(vars_):
        cor = PAL[VAR_ORDEM.index(v)] if COR and v in VAR_ORDEM else CINZAS[j % 5]
        for i, m in enumerate(mods):
            r = t[(t["modelo"] == m) & (t["variante"] == v)]
            if r.empty:
                continue
            y = float(r["p50_total_ms"].iloc[0]); lo, hi = float(r["ic95_lo"].iloc[0]), float(r["ic95_hi"].iloc[0])
            ax.bar(i + (j - len(vars_) / 2 + 0.5) * larg, y, larg, color=cor, hatch="" if COR else HACH[j % 6],
                   edgecolor="white" if COR else "black", linewidth=0.8 if COR else None,
                   yerr=[[y - lo], [hi - y]], capsize=2, error_kw={"ecolor": TINTA2, "elinewidth": 0.8} if COR else {},
                   label=v if i == next(k for k, mm in enumerate(mods) if not t[(t["modelo"] == mm) & (t["variante"] == v)].empty) else None)
    ax.set_xticks(range(len(mods))); ax.set_xticklabels(mods); ax.set_ylabel("p50 por chamada (ms)")
    ax.set_title("E1 — latência total por modelo (4 threads; preliminar, D23)"); ax.legend(fontsize=7, ncol=3)
    salvar(fig, saida, "fig1_e1_p50")


def fig2(t3: pd.DataFrame, saida: Path):
    t = t3[t3["entrada"].isin(["640x640", "112x112"])].copy()
    fig, ax = plt.subplots(figsize=(4.5, 3.2))
    marc = "osd^v<>p*h"
    ls_motor, mk_prec = {"ort": "-", "ncnn": "--", "ocv": "-."}, {"fp32": "o", "int8": "s"}
    for k, ((m, mo, pr), g) in enumerate(t.groupby(["modelo", "motor", "precisao"])):
        g = g.set_index("threads").sort_index()
        if 1 not in g.index:
            continue
        s = g.loc[1, "p50_total_ms"] / g["p50_total_ms"]
        if COR:
            cor = PAL[MOD_ORDEM.index(m)] if m in MOD_ORDEM else TINTA2
            ax.plot(s.index, s.values, marker=mk_prec.get(pr, "o"), ls=ls_motor.get(mo, "-"), color=cor, lw=1.5, ms=4)
        else:
            ax.plot(s.index, s.values, marker=marc[k % len(marc)], color="black", lw=0.8, alpha=0.7, label=f"{m} {mo} {pr}")
    if COR:
        ax.plot([1, 4], [1, 4], ls=":", color=TINTA2, lw=1)
        h = [Line2D([], [], color=PAL[i], lw=1.5, label=m) for i, m in enumerate(MOD_ORDEM) if m in set(t["modelo"])]
        h += [Line2D([], [], color=TINTA2, ls=ls_motor[e], lw=1.2, label=n)
              for e, n in (("ort", "ONNX Runtime"), ("ncnn", "NCNN"), ("ocv", "OpenCV")) if e in set(t["motor"])]
        h += [Line2D([], [], color=TINTA2, marker=mk_prec[p], ls="", ms=4, label=p.upper()) for p in ("fp32", "int8")]
        h += [Line2D([], [], color=TINTA2, ls=":", lw=1, label="ideal")]
        ax.legend(handles=h, fontsize=6, ncol=2, loc="upper left")
    else:
        ax.plot([1, 4], [1, 4], ls="--", color="0.5", label="ideal")
        ax.legend(fontsize=5, ncol=2)
    ax.set_xlabel("threads"); ax.set_ylabel("speedup t(1)/t(n)"); ax.set_xticks([1, 2, 4])
    ax.set_title("E1 — speedup (preliminar, D23)")
    salvar(fig, saida, "fig2_e1_speedup")


def fig3_4(e3: Path, saida: Path):
    with gzip.open(e3 / "det.csv.gz", "rt") as f:
        d = pd.read_csv(f)
    d = d[(d["n_galeria"] == 1000) & (d["k"] == 1) & (d["sorteio"] == 1)]
    fig, ax = plt.subplots(figsize=(4.5, 3.4))
    for k, ((m, mo, pr), g) in enumerate(d.groupby(["extrator", "motor", "precisao"])):
        g = g[(g["fpir"] > 0) & (g["fnir"] > 0)].sort_values("fpir")
        ax.plot(g["fpir"], g["fnir"], ls=ESTILOS[k % 6], color=cor_conf(m, mo, pr, k), lw=1.5 if COR else None, label=f"{m} {mo} {pr}")
    ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xlabel("FPIR"); ax.set_ylabel("FNIR")
    ax.set_title("E3 — DET, N = 1.000, k = 1 (CelebA; D31)"); ax.legend(fontsize=6)
    salvar(fig, saida, "fig3_e3_det")
    a = pd.read_csv(e3 / "acuracia.csv")
    a = a[(a["fpir_alvo"] == 0.01) & (a["k"] == 1)]
    if "grupo" in a:
        a = a[a["grupo"] == "todos"]
    fig, ax = plt.subplots(figsize=(4.5, 3.2))
    for k, ((m, mo, pr), g) in enumerate(a.groupby(["extrator", "motor", "precisao"])):
        s = g.groupby("n_galeria")["fnir"].agg(["mean", "std"]).fillna(0)
        cor = cor_conf(m, mo, pr, k)
        ax.errorbar(s.index, s["mean"], yerr=s["std"], marker="osd^v<"[k % 6], color=cor, ls=ESTILOS[k % 6], capsize=2,
                    lw=1.5 if COR else None, ms=4 if COR else None, label=f"{m} {mo} {pr}")
    ax.set_xscale("log"); ax.set_xlabel("N (identidades na galeria)"); ax.set_ylabel("FNIR a FPIR de 1%")
    ax.set_title("E3 — FNIR × N (média ± desvio dos sorteios)"); ax.legend(fontsize=6)
    salvar(fig, saida, "fig4_e3_fnir_n")


def fig_o1(tab: Path, t3: pd.DataFrame, saida: Path):
    """O1 no ChokePoint (F8-T3): taxa de detecção e p50 do detector (E1) × pixels da entrada, por variante."""
    o1 = pd.read_csv(tab / "tab_o1_chokepoint.csv")
    o1["pixels"] = o1["entrada"].str.split("x").apply(lambda v: int(v[0]) * int(v[1]))
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(7, 3))
    estilos = ["-", "--", ":", "-.", (0, (5, 1))]
    for k, ((d, mo, pr), g) in enumerate(o1.groupby(["detector", "motor", "precisao"])):
        g = g.sort_values("pixels")
        rot = f"{d} {mo} {pr}"
        cor = PAL[k % len(PAL)] if COR else ("black" if k < 3 else "0.5")
        lw, ms = (1.5, 4) if COR else (None, None)
        a1.plot(g["pixels"] / 1e3, 100 * g["taxa_deteccao"], marker="osd^v"[k % 5], color=cor, ls=estilos[k % 5], lw=lw, ms=ms, label=rot)
        gg = g.dropna(subset=["p50_total_ms"])
        if not gg.empty:
            a2.plot(gg["pixels"] / 1e3, gg["p50_total_ms"], marker="osd^v"[k % 5], color=cor, ls=estilos[k % 5], lw=lw, ms=ms, label=rot)
    a1.set_xlabel("pixels da entrada (mil)"); a1.set_ylabel("taxa de detecção (%)"); a1.legend(fontsize=6); a1.set_title("O1 — detecção (ChokePoint; D32)")
    a2.set_xlabel("pixels da entrada (mil)"); a2.set_ylabel("p50 do detector (ms)"); a2.legend(fontsize=6); a2.set_title("O1 — tempo (Pi 5, 4 threads)")
    salvar(fig, saida, "fig_o1")


def main():
    global COR
    ap = argparse.ArgumentParser()
    ap.add_argument("--tabelas", type=Path, default=Path("analysis/tables"))
    ap.add_argument("--e3", type=Path)
    ap.add_argument("--estilo", choices=["cor", "cinza"], default="cor")
    ap.add_argument("--saida", type=Path, help="padrão: analysis/figures (cor) ou analysis/figures_cinza (cinza)")
    a = ap.parse_args()
    COR = a.estilo == "cor"
    if COR:
        estilo_cor()
    saida = a.saida or Path("analysis/figures" if COR else "analysis/figures_cinza")
    saida.mkdir(parents=True, exist_ok=True)
    t3p = a.tabelas / "tab3_e1.csv"
    t3 = pd.read_csv(t3p) if t3p.exists() else pd.DataFrame()
    if not t3.empty:
        fig1(t3, saida); fig2(t3, saida)
    if a.e3:
        fig3_4(a.e3, saida)
    if (a.tabelas / "tab_o1_chokepoint.csv").exists():
        fig_o1(a.tabelas, t3 if not t3.empty else pd.DataFrame(columns=["config"]), saida)
    print("figuras em", saida)


if __name__ == "__main__":
    main()
