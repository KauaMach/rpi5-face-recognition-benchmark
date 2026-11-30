#!/usr/bin/env python3
"""Energia **estimada pelo PMIC** por execução do E4i (pipeline sobre imagens; D30), com as métricas da §7.1.

Uso: python analise/energia_e4i.py resultados/E4i_<data> [--p-ociosa 2.699]
Janela de cada execução = do primeiro ao último quadro medido (carimbos do CSV bruto), com corte de 5 s nas bordas
(a execução precisa durar ≥ 70 s para a janela útil ter ≥ 60 s). Integra o pmic_w do sysmon por trapézios
(frpi.telemetry.energia). Grava energia_resumo.csv (colunas da §7.2) e imprime o resumo por configuração.
Toda energia aqui é estimativa: o PMIC não mede a corrente total de entrada (D19, RC7).
"""
import argparse
import csv
import datetime as dt
import gzip
import json
from pathlib import Path

import numpy as np
import pandas as pd

from frpi.telemetry.energia import resumo_janela

ap = argparse.ArgumentParser()
ap.add_argument("dir", type=Path)
ap.add_argument("--p-ociosa", type=float, default=2.699, help="W, F1-T6 (estimada pelo PMIC)")
ap.add_argument("--borda", type=float, default=5.0)
a = ap.parse_args()
sm = pd.concat([pd.read_csv(p) for p in sorted(a.dir.glob("sysmon_*.csv"))])
sm["t"] = (pd.to_datetime(sm["timestamp_utc"], utc=True) - pd.Timestamp("1970-01-01", tz="UTC")).dt.total_seconds()  # independe da unidade interna do pandas
sm = sm.sort_values("t")
with gzip.open(a.dir / "brutos.csv.gz", "rt") as f:
    b = pd.read_csv(f, low_memory=False)
ex = pd.read_csv(a.dir / "execucoes.csv")
validas = set(ex.loc[ex["valida"].astype(str) == "True", "run_id"])
linhas = []
for run, g in b[b["etapa"] == "quadro"].groupby("run_id"):
    if run not in validas:
        continue
    ini, fim = g["timestamp"].min(), g["timestamp"].max()
    sel = sm[(sm["t"] >= ini - 2) & (sm["t"] <= fim + 2)]
    if fim - ini < 2 * a.borda + 60:
        print(f"{run}: janela curta ({fim - ini:.1f} s); fora"); continue
    r = resumo_janela(sel["t"].to_numpy(), sel["pmic_w"].to_numpy(), ini, fim, a.borda, a.p_ociosa)
    man = json.loads((a.dir / "manifest" / f"{run}.json").read_text())["observacoes"]
    frac = r["duracao_s"] / (fim - ini)  # fração da janela usada (sem as bordas)
    n_q = len(g) * frac; n_id = man["n_rostos_medidos"] * frac
    linhas.append({"exp_id": "E4i", "run_id": run, "janela_ini_utc": dt.datetime.fromtimestamp(ini + a.borda, dt.timezone.utc).isoformat(),
                   "janela_fim_utc": dt.datetime.fromtimestamp(fim - a.borda, dt.timezone.utc).isoformat(), "duracao_s": round(r["duracao_s"], 2),
                   "e_total_j": round(r["e_total_j"], 3), "p_media_w": round(r["p_media_w"], 4), "p_ociosa_w": a.p_ociosa,
                   "e_incremental_j": round(r["e_incremental_j"], 3), "n_quadros": round(n_q, 1), "n_identificacoes": round(n_id, 1),
                   "n_pessoas": "", "j_quadro": round(r["e_total_j"] / n_q, 5), "j_identificacao": round(r["e_total_j"] / n_id, 5) if n_id else "",
                   "j_pessoa": "", "amostras_por_s": round(r["amostras_por_s"], 3), "fps": round(n_q / r["duracao_s"], 3),
                   "rotulo": "estimada pelo PMIC (D19)"})
with open(a.dir / "energia_resumo.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(linhas[0])); w.writeheader(); w.writerows(linhas)
df = pd.DataFrame(linhas); df["config"] = df["run_id"].str.rsplit("_r", n=1).str[0]
print(df.groupby("config")[["fps", "p_media_w", "j_quadro", "j_identificacao"]].median().round(4).to_string())
