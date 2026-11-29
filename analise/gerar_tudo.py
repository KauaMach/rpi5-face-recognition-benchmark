#!/usr/bin/env python3
"""Gera as tabelas da §7.5 a partir dos CSV brutos (plano F10-T1), sem passo manual. Resultados preliminares (D23).

Uso: python analise/gerar_tudo.py --e1 resultados/E1_<data> --e3 resultados/E3_<data> --o1 resultados/O1_deteccao_<data>.csv
Saídas em analise/tabelas/ (CSV e Markdown) e o SHA-256 das entradas em analise/ENTRADAS.sha256.
- Tab. 3 (E1): por configuração, mediana das medianas das execuções válidas (p50) e da p95, com IC95% por bootstrap
  (10.000 reamostragens das execuções, semente 20261129). Detectores: total (det_pre + det_inf + det_pos) e det_inf.
- Tab. 4 (E2): LFW por configuração × valor publicado. Tab. 5 (E3): FNIR a FPIR de 1% e 0,1% e TPIR rank-1, média ±
  desvio entre sorteios. Tab. O1: taxa de detecção (LFW) e tempo por resolução. H1: ANOVA sobre log(mediana da execução).
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
from pathlib import Path

import numpy as np
import pandas as pd

RNG = np.random.default_rng(20261129)
PUBLICADO = {"mbf": 99.70, "edgeface_xs": 99.73}
ROTULO = "Preliminar (protocolo curto, D23): IC com o número real de execuções válidas."


def ic_boot(x: np.ndarray, n=10_000) -> tuple[float, float]:
    if len(x) < 2:
        return float("nan"), float("nan")
    b = np.median(RNG.choice(x, size=(n, len(x)), replace=True), axis=1)
    return float(np.percentile(b, 2.5)), float(np.percentile(b, 97.5))


def tab_e1(d: Path) -> pd.DataFrame:
    with gzip.open(d / "brutos.csv.gz", "rt") as f:
        b = pd.read_csv(f)
    ex = pd.read_csv(d / "execucoes.csv")
    validas = set(ex.loc[ex["valida"].astype(str) == "True", "run_id"])
    b = b[b["run_id"].isin(validas)]
    b["config"] = b["run_id"].str.rsplit("_r", n=1).str[0]
    linhas = []
    for (cfg, modelo, motor, prec, thr, ent), g in b.groupby(["config", "modelo", "motor", "precisao", "threads", "entrada"]):
        etapa_inf = "ext_inf" if modelo in ("mbf", "edgeface_xs") else "det_inf"
        tot = g.groupby(["run_id", "iter"])["ns"].sum().groupby("run_id")
        inf = g[g["etapa"] == etapa_inf].groupby("run_id")["ns"]
        p50_run = tot.median().to_numpy() / 1e6
        p95_run = tot.quantile(0.95).to_numpy() / 1e6
        inf_run = inf.median().to_numpy() / 1e6
        lo, hi = ic_boot(p50_run)
        linhas.append({"config": cfg, "modelo": modelo, "motor": motor, "precisao": prec, "threads": thr, "entrada": ent,
                       "execucoes_validas": len(p50_run), "p50_total_ms": np.median(p50_run), "ic95_lo": lo, "ic95_hi": hi,
                       "meia_largura_pct": 100 * (hi - lo) / 2 / np.median(p50_run), "p95_total_ms": np.median(p95_run),
                       f"p50_{etapa_inf}_ms": np.median(inf_run)})
    t = pd.DataFrame(linhas).sort_values(["modelo", "motor", "precisao", "threads", "entrada"])
    return t


def anova_h1(d: Path) -> pd.DataFrame:
    import statsmodels.formula.api as smf
    from statsmodels.stats.anova import anova_lm
    with gzip.open(d / "brutos.csv.gz", "rt") as f:
        b = pd.read_csv(f)
    ex = pd.read_csv(d / "execucoes.csv")
    b = b[b["run_id"].isin(set(ex.loc[ex["valida"].astype(str) == "True", "run_id"]))]
    b = b[b["entrada"].isin(["640x640", "112x112"]) & b["motor"].isin(["ort", "ncnn"])]
    med = b.groupby(["run_id", "modelo", "motor", "precisao", "threads", "iter"])["ns"].sum().groupby(["run_id", "modelo", "motor", "precisao", "threads"]).median().reset_index()
    med["log_ms"] = np.log(med["ns"] / 1e6)
    out = []
    for (modelo, thr), g in med.groupby(["modelo", "threads"]):
        if g["motor"].nunique() < 2 or g["precisao"].nunique() < 2:
            continue
        a = anova_lm(smf.ols("log_ms ~ C(motor) * C(precisao)", data=g).fit(), typ=2)
        ss_res = a.loc["Residual", "sum_sq"]
        eta = {k: a.loc[k, "sum_sq"] / (a.loc[k, "sum_sq"] + ss_res) for k in ("C(motor)", "C(precisao)", "C(motor):C(precisao)")}
        out.append({"modelo": modelo, "threads": thr, "eta2p_motor": eta["C(motor)"], "eta2p_precisao": eta["C(precisao)"],
                    "eta2p_interacao": eta["C(motor):C(precisao)"], "motor_maior_que_precisao": eta["C(motor)"] > eta["C(precisao)"]})
    return pd.DataFrame(out)


def tab_e3(d: Path) -> pd.DataFrame:
    a = pd.read_csv(d / "acuracia.csv")
    g = a.groupby(["extrator", "motor", "precisao", "n_galeria", "k", "fpir_alvo"])
    return g.agg(fnir_media=("fnir", "mean"), fnir_desvio=("fnir", "std"), tpir_rank1_media=("tpir_rank1", "mean"),
                 fpir_obtido_media=("fpir_obtido", "mean"), limiar_medio=("limiar", "mean"), sorteios=("sorteio", "nunique"),
                 n_nao_cadastradas=("n_nao_cadastradas", "mean")).reset_index()


def _fmt(v) -> str:
    if isinstance(v, (float, np.floating)):
        return "" if np.isnan(v) else f"{v:.4g}"
    return str(v)


def md(df: pd.DataFrame, titulo: str, nota: str) -> str:
    """Tabela em Markdown sem dependência extra (o lock não tem o tabulate)."""
    cab = "| " + " | ".join(map(str, df.columns)) + " |\n| " + " | ".join("---" for _ in df.columns) + " |\n"
    corpo = "".join("| " + " | ".join(_fmt(v) for v in linha) + " |\n" for linha in df.itertuples(index=False))
    return f"## {titulo}\n\n{nota}\n\n{cab}{corpo}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--e1", type=Path); ap.add_argument("--e3", type=Path); ap.add_argument("--o1", type=Path)
    ap.add_argument("--saida", type=Path, default=Path("analise/tabelas"))
    a = ap.parse_args()
    a.saida.mkdir(parents=True, exist_ok=True)
    entradas, partes = [], [f"# Tabelas preliminares\n\n{ROTULO}\n"]
    if a.e1:
        t3 = tab_e1(a.e1); t3.to_csv(a.saida / "tab3_e1.csv", index=False)
        partes.append(md(t3, "Tab. 3 — E1: latência por configuração (ms)", "p50/p95 = mediana das medianas/p95 das execuções válidas; IC95% por bootstrap das execuções. Pi 5, CPU."))
        h1 = anova_h1(a.e1); h1.to_csv(a.saida / "h1_anova.csv", index=False)
        partes.append(md(h1, "H1 — ANOVA sobre log(mediana da execução)", "η² parcial do motor, da precisão e da interação, por modelo e número de threads (só 640×640/112×112, ORT e NCNN)."))
        entradas += [a.e1 / "brutos.csv.gz", a.e1 / "execucoes.csv"]
    if a.e3:
        e2 = pd.read_csv(a.e3 / "e2_lfw.csv"); e2["publicado_pct"] = e2["extrator"].map(PUBLICADO)
        e2["acuracia_pct"] = 100 * e2["acuracia_media"]; e2.to_csv(a.saida / "tab4_e2.csv", index=False)
        partes.append(md(e2[["extrator", "motor", "precisao", "acuracia_pct", "acuracia_desvio", "publicado_pct", "n_pares", "pares_excluidos_sem_deteccao"]],
                         "Tab. 4 — E2: LFW (10 partições)", "Pares com detecção nas duas imagens (D27); embeddings gerados no Pi."))
        t5 = tab_e3(a.e3); t5.to_csv(a.saida / "tab5_e3.csv", index=False)
        partes.append(md(t5, "Tab. 5 — E3: conjunto aberto no LFW (D25)", "Média e desvio entre sorteios; FPIR de 0,1% com poucas buscas não cadastradas (ver n)."))
        entradas += [a.e3 / "acuracia.csv", a.e3 / "e2_lfw.csv"]
    if a.o1:
        o1 = pd.read_csv(a.o1); o1.to_csv(a.saida / "tab_o1_deteccao.csv", index=False)
        partes.append(md(o1[["detector", "resolucao_equivalente", "taxa_deteccao", "largura_mediana_rosto_px_entrada", "escolhida_pela_regra"]],
                         "Tab. O1 — taxa de detecção × resolução (LFW, D26)", "Regra do plano: menor resolução a até 2 p.p. da cheia."))
        entradas.append(a.o1)
    (a.saida / "tabelas.md").write_text("\n".join(partes), encoding="utf-8")
    with open("analise/ENTRADAS.sha256", "w", encoding="utf-8") as f:
        for p in entradas:
            f.write(f"{hashlib.sha256(Path(p).read_bytes()).hexdigest()}  {p}\n")
    print(f"tabelas em {a.saida}/ ({len(partes) - 1} blocos)")


if __name__ == "__main__":
    main()
