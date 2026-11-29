#!/usr/bin/env python3
"""Análise do vídeo (E4, E5a, E5; F8): tempo por etapa, latência por quadro, FPS e energia **estimada pelo PMIC**.

Uso: python analise/video.py resultados/E4_<data> [resultados/E5_<data> ...] [--p-ociosa 2.699] [--saida analise/tabelas]
Por execução válida: p50 e p95 da latência do quadro (etapa `quadro`), FPS = quadros medidos ÷ duração medida (manifest),
tempo médio por quadro de cada etapa, ext_inf por extração (checagem 7.6 contra o E1), energia na janela do primeiro ao
último quadro com 5 s de borda (trapézios sobre o pmic_w do sysmon): J/quadro, J/identificação (extrações) e J/pessoa
(trilhas com decisão), escaladas pela fração da janela; temperatura média e máxima na janela.
Por configuração: mediana das execuções e IC95% por bootstrap (10.000, semente 20261129). Grava
<saida>/tab_video_<exp>.csv, tab_video_etapas_<exp>.csv e um bloco em tabelas_video.md. Rótulo: preliminar (D23).
H3 (E5): FPS de O1+O2+O3 contra O1+O2 (Mann-Whitney unilateral, Holm entre extratores) e p95 ≤ 1,20 × o de O1+O2.
"""
import argparse
import gzip
import json
from pathlib import Path

import numpy as np
import pandas as pd

from frpi.telemetry.energia import resumo_janela

RNG = np.random.default_rng(20261129)
ETAPAS = ["det_pre", "det_inf", "det_pos", "rastreio", "alinh", "fila", "ext_pre", "ext_inf", "ext_pos", "busca", "decisao"]


def ic(x):
    x = np.asarray(x, float)
    if len(x) < 2:
        return float("nan"), float("nan")
    b = np.median(RNG.choice(x, size=(10_000, len(x))), axis=1)
    return float(np.percentile(b, 2.5)), float(np.percentile(b, 97.5))


def por_execucao(d: Path, p_ociosa: float, borda: float = 5.0) -> pd.DataFrame:
    ex = pd.read_csv(d / "execucoes.csv")
    validas = set(ex.loc[ex["valida"].astype(str) == "True", "run_id"])
    sm = pd.concat([pd.read_csv(p) for p in sorted(d.glob("sysmon_*.csv"))]) if list(d.glob("sysmon_*.csv")) else None
    if sm is not None:
        sm["t"] = (pd.to_datetime(sm["timestamp_utc"], utc=True) - pd.Timestamp("1970-01-01", tz="UTC")).dt.total_seconds()  # independe da unidade interna do pandas
        sm = sm.sort_values("t")
    linhas = []
    for arq in sorted((d / "brutos").glob("*.csv.gz")):
        run = arq.name[:-7]
        if run not in validas:
            continue
        with gzip.open(arq, "rt") as f:
            b = pd.read_csv(f, low_memory=False)
        man = json.loads((d / "manifest" / f"{run}.json").read_text())
        o, cfg = man["observacoes"], man["configuracao"]["config"]
        q = b[b["etapa"] == "quadro"]
        lat = q["ns"].to_numpy() / 1e6
        n_q = len(q)
        r = {"run_id": run, "config": run.rsplit("_r", 1)[0], "otimizacoes": cfg.get("otimizacoes", "nenhuma"),
             "extrator": cfg["extrator"], "p50_quadro_ms": np.median(lat), "p95_quadro_ms": np.percentile(lat, 95),
             "fps": o["quadros_medidos"] / o["duracao_medida_s"], "quadros": o["quadros_medidos"],
             "extracoes": o["extracoes_medidas"], "trilhas": o["trilhas_com_decisao"], "rss_mb": o["rss_pico_mb"]}
        for e in ETAPAS:
            r[f"{e}_ms_quadro"] = b.loc[b["etapa"] == e, "ns"].sum() / 1e6 / n_q
        r["ext_inf_ms_extracao"] = b.loc[b["etapa"] == "ext_inf", "ns"].sum() / 1e6 / max(o["extracoes_medidas"], 1)
        r["soma_etapas_ms_quadro"] = sum(r[f"{e}_ms_quadro"] for e in ETAPAS if e != "fila")
        r["quadro_medio_ms"] = lat.mean()
        if sm is not None:
            ini, fim = q["timestamp"].min(), q["timestamp"].max()
            sel = sm[(sm["t"] >= ini - 2) & (sm["t"] <= fim + 2)]
            en = resumo_janela(sel["t"].to_numpy(), sel["pmic_w"].to_numpy(), ini, fim, borda, p_ociosa)
            frac = en["duracao_s"] / (fim - ini)
            janela = sel[(sel["t"] >= ini + borda) & (sel["t"] <= fim - borda)]
            r.update({"janela_s": en["duracao_s"], "e_total_j": en["e_total_j"], "p_media_w": en["p_media_w"],
                      "j_quadro": en["e_total_j"] / (n_q * frac), "j_identificacao": en["e_total_j"] / (o["extracoes_medidas"] * frac),
                      "j_pessoa": en["e_total_j"] / (o["trilhas_com_decisao"] * frac) if o["trilhas_com_decisao"] else np.nan,
                      "temp_media_c": janela["temp_c"].mean() if "temp_c" in janela else np.nan,
                      "temp_max_c": janela["temp_c"].max() if "temp_c" in janela else np.nan})
        linhas.append(r)
    return pd.DataFrame(linhas)


def resumo(df: pd.DataFrame) -> pd.DataFrame:
    cols = ["fps", "p50_quadro_ms", "p95_quadro_ms", "p_media_w", "j_quadro", "j_identificacao", "j_pessoa", "temp_max_c", "rss_mb",
            "ext_inf_ms_extracao"]
    out = []
    for cfg, g in df.groupby("config"):
        r = {"config": cfg, "otimizacoes": g["otimizacoes"].iloc[0], "extrator": g["extrator"].iloc[0], "execucoes": len(g)}
        for c in cols:
            if c in g:
                r[c] = float(np.median(g[c])); lo, hi = ic(g[c]); r[f"{c}_ic95"] = f"[{lo:.4g}; {hi:.4g}]"
        out.append(r)
    return pd.DataFrame(out)


def h3(df: pd.DataFrame) -> pd.DataFrame:
    from scipy.stats import mannwhitneyu
    linhas = []
    for ext, g in df.groupby("extrator"):
        a = g[g["otimizacoes"] == "O1+O2"]; b = g[g["otimizacoes"] == "O1+O2+O3"]
        if a.empty or b.empty:
            continue
        p = mannwhitneyu(b["fps"], a["fps"], alternative="greater").pvalue
        linhas.append({"extrator": ext, "fps_O1O2": a["fps"].median(), "fps_O1O2O3": b["fps"].median(), "p_mw": p,
                       "p95_razao": b["p95_quadro_ms"].median() / a["p95_quadro_ms"].median()})
    t = pd.DataFrame(linhas)
    if not t.empty:
        ordem = t["p_mw"].sort_values().index
        m = len(t)
        t["p_holm"] = np.nan
        acum = 0.0
        for i, idx in enumerate(ordem):
            acum = max(acum, min(1.0, (m - i) * t.loc[idx, "p_mw"]))
            t.loc[idx, "p_holm"] = acum
        t["h3_sustentada"] = (t["p_holm"] < 0.05) & (t["p95_razao"] <= 1.20)
    return t


def md(df: pd.DataFrame) -> str:
    cols = list(df.columns)
    f = lambda v: f"{v:.4g}" if isinstance(v, float) else str(v)  # noqa: E731
    return "\n".join(["| " + " | ".join(cols) + " |", "| " + " | ".join("---" for _ in cols) + " |"] +
                     ["| " + " | ".join(f(v) for v in r) + " |" for r in df.itertuples(index=False)])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dirs", type=Path, nargs="+")
    ap.add_argument("--p-ociosa", type=float, default=2.699)
    ap.add_argument("--saida", type=Path, default=Path("analise/tabelas"))
    a = ap.parse_args()
    a.saida.mkdir(parents=True, exist_ok=True)
    blocos = ["# Vídeo (E4, E5a, E5) — preliminar (D23); energia estimada pelo PMIC (D19)\n"]
    for d in a.dirs:
        exp = d.name
        df = por_execucao(d, a.p_ociosa)
        if df.empty:
            continue
        df.to_csv(a.saida / f"video_execucoes_{exp}.csv", index=False)
        r = resumo(df)
        r.to_csv(a.saida / f"tab_video_{exp}.csv", index=False)
        et = df.groupby("config")[[f"{e}_ms_quadro" for e in ETAPAS] + ["soma_etapas_ms_quadro", "quadro_medio_ms"]].median().reset_index()
        et.to_csv(a.saida / f"tab_video_etapas_{exp}.csv", index=False)
        blocos += [f"## {exp}: por configuração (mediana das execuções)\n", md(r), "",
                   f"## {exp}: tempo médio por quadro de cada etapa (ms; mediana das execuções)\n", md(et.round(3)), ""]
        if exp.startswith("E5"):
            t = h3(df)
            if not t.empty:
                t.to_csv(a.saida / f"h3_{exp}.csv", index=False)
                blocos += [f"## H3 ({exp})\n", md(t), ""]
        print(r.to_string())
    (a.saida / "tabelas_video.md").write_text("\n".join(blocos), encoding="utf-8")


if __name__ == "__main__":
    main()
