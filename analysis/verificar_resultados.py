#!/usr/bin/env python3
"""Checagens dos resultados (plano §7.6 e F10; equivale ao `analise/checagens.py` do plano), só sobre CSV/JSON já gravados.

Uso: python analise/verificar_resultados.py [--tabelas analise/tabelas] [--resultados resultados] [--data 20261129]
Checagens (cada uma vira uma linha ok / FALHOU / AVISO / sem dados em analise/tabelas/verificacao.{csv,md}):
- C1 E1, execuções válidas por configuração: 30 pelo P1; 10 pelo protocolo curto (D23) → AVISO se < 30, FALHOU se < 10;
- C2 E1, meia-largura do IC95% da mediana ≤ 5% (P1);
- C3 E1, cada execução válida com M = 200 iterações medidas (brutos);
- C4 E3, FPIR obtido a no máximo 1/n acima do alvo, e τ crescente com N (todas as configurações);
- C5 I5 (Pi), operadores inteiros presentes em todos os INT8 (reprova = falso);
- C6 paridade notebook × Pi (D34): critério da própria tabela;
- C7 vídeo, soma das etapas × latência média do quadro por execução, só no sequencial (no O3 a `fila` é separada e
  as etapas correm em paralelo): |soma − quadro| ≤ 5% do quadro;
- C8 vídeo (E4), ext_inf por extração a ±10% do p50 do ext_inf no E1 (mesmo extrator, motor e precisão, 4 threads).
Para C7 e C8 lê analise/tabelas/video_execucoes_<exp>.csv (gerado por analise/video.py, da sessão do Pi).
"""
from __future__ import annotations

import argparse
import gzip
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd

linhas: list[dict] = []


def reg(cod, item, estado, detalhe):
    linhas.append({"checagem": cod, "item": item, "estado": estado, "detalhe": detalhe})


def c1_c3(res: Path, t3: pd.DataFrame | None, data: str):
    if t3 is None:
        reg("C1", "E1", "sem dados", "tab3_e1.csv ausente"); return
    for r in t3.itertuples():
        n = int(r.execucoes_validas)
        reg("C1", r.config, "ok" if n >= 30 else ("AVISO" if n >= 10 else "FALHOU"), f"{n} válidas (P1: 30; D23: 10)")
        mlp = float(r.meia_largura_pct)
        reg("C2", r.config, "ok" if mlp <= 5 else "FALHOU", f"meia-largura {mlp:.2f}%")
    for d in sorted(res.glob(f"E1*_{data}")):
        if not (d / "brutos.csv.gz").exists():
            continue
        with gzip.open(d / "brutos.csv.gz", "rt") as f:
            b = pd.read_csv(f, usecols=["run_id", "iter", "etapa"], low_memory=False)
        ex = pd.read_csv(d / "execucoes.csv")
        val = set(ex.loc[ex["valida"].astype(str) == "True", "run_id"])
        it = b[b["run_id"].isin(val)].groupby("run_id")["iter"].nunique()
        ruins = it[it != 200]
        faltam = val - set(it.index)
        reg("C3", d.name, "ok" if ruins.empty and not faltam else "FALHOU",
            f"{len(it)} execuções válidas com brutos; com iterações ≠ 200: {len(ruins)}; sem brutos: {len(faltam)}")


def c4(res: Path, data: str):
    for d in sorted(res.glob(f"E3*_{data}")):
        for arq in sorted(d.glob("acuracia*.csv")):
            a = pd.read_csv(arq)
            if "grupo" in a:
                a = a[a["grupo"] == "todos"]
            excesso = a["fpir_obtido"] - a["fpir_alvo"] - 1.0 / a["n_nao_cadastradas"]
            ruins = int((excesso > 1e-9).sum())
            reg("C4", f"{d.name}/{arq.name} FPIR", "ok" if ruins == 0 else "FALHOU", f"{len(a)} linhas; acima de alvo + 1/n: {ruins}")
            chaves = ["extrator", "motor", "precisao", "k", "fpir_alvo"]
            m = a.groupby(chaves + ["n_galeria"])["limiar"].mean().reset_index()
            nao_cresc = sum(1 for _, g in m.groupby(chaves) if not np.all(np.diff(g.sort_values("n_galeria")["limiar"].to_numpy()) > 0))
            reg("C4", f"{d.name}/{arq.name} τ×N", "ok" if nao_cresc == 0 else "AVISO", f"grupos com τ não crescente em N: {nao_cresc}")


def c5_c6(res: Path, data: str):
    i5 = sorted(res.glob(f"I5_pi*_{data}.json"))
    if not i5:
        reg("C5", "I5", "sem dados", "nenhum I5_pi*.json")
    for p in i5:
        j = json.loads(p.read_text())
        sem = [k for k, v in j.get("perfil_ort", {}).items() if not v]
        reg("C5", p.name, "ok" if not j.get("reprova") and not sem else "FALHOU", f"INT8 sem operador inteiro: {sem or 'nenhum'}")
    par = sorted(res.glob(f"paridade*_{data}.csv"))
    if not par:
        reg("C6", "paridade", "sem dados", "nenhum paridade*.csv")
    for p in par:
        for r in pd.read_csv(p).itertuples():
            reg("C6", r.config, "ok" if str(r.ok) == "True" else "FALHOU", f"cos médio {r.cos_medio}, mín {r.cos_min} ({r.criterio})")


PADRAO_EXT = re.compile(r"\+(mbf|edgeface_xs)_(ort|ncnn)_(fp32|int8)")


def c7_c8(tab: Path, t3: pd.DataFrame | None):
    arqs = sorted(tab.glob("video_execucoes_*.csv"))
    if not arqs:
        reg("C7", "vídeo", "sem dados", "nenhum video_execucoes_*.csv (analise/video.py)")
        reg("C8", "vídeo", "sem dados", "idem"); return
    for p in arqs:
        v = pd.read_csv(p)
        seq = v[~v["otimizacoes"].astype(str).str.contains("O3")]
        if not seq.empty:
            dif = (seq["soma_etapas_ms_quadro"] - seq["quadro_medio_ms"]).abs() / seq["quadro_medio_ms"]
            reg("C7", p.stem, "ok" if (dif <= 0.05).all() else "FALHOU",
                f"{len(seq)} execuções sequenciais; maior diferença {100 * dif.max():.2f}% (limite 5%)")
        if "_E4_" not in p.stem:  # C8 só no E4 (sem otimizações)
            continue
        if t3 is None:
            reg("C8", p.stem, "sem dados", "tab3_e1.csv ausente"); continue
        for cfg, g in v.groupby("config"):
            m = PADRAO_EXT.search(cfg)
            if not m:
                continue
            e1 = t3[(t3["modelo"] == m[1]) & (t3["motor"] == m[2]) & (t3["precisao"] == m[3]) & (t3["threads"] == 4)]
            if e1.empty or "p50_ext_inf_ms" not in e1:
                reg("C8", cfg, "sem dados", "sem referência no E1"); continue
            ref = float(e1["p50_ext_inf_ms"].iloc[0])
            obs = float(np.median(g["ext_inf_ms_extracao"]))
            reg("C8", cfg, "ok" if abs(obs / ref - 1) <= 0.10 else "FALHOU",
                f"ext_inf por extração {obs:.3f} ms × E1 {ref:.3f} ms ({100 * (obs / ref - 1):+.1f}%; limite ±10%)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tabelas", type=Path, default=Path("analise/tabelas"))
    ap.add_argument("--resultados", type=Path, default=Path("resultados"))
    ap.add_argument("--data", default="20261129")
    a = ap.parse_args()
    t3p = a.tabelas / "tab3_e1.csv"
    t3 = pd.read_csv(t3p) if t3p.exists() else None
    c1_c3(a.resultados, t3, a.data)
    c4(a.resultados, a.data)
    c5_c6(a.resultados, a.data)
    c7_c8(a.tabelas, t3)
    df = pd.DataFrame(linhas)
    df.to_csv(a.tabelas / "verificacao.csv", index=False)
    resumo = df.groupby(["checagem", "estado"]).size().unstack(fill_value=0)
    falhas = df[df["estado"].isin(["FALHOU", "AVISO"])]
    txt = ["# Verificação dos resultados (§7.6)\n", "Gerado por `analise/verificar_resultados.py` a partir dos CSV/JSON gravados.\n",
           "## Resumo\n", "| checagem | " + " | ".join(resumo.columns) + " |", "| --- |" + " --- |" * len(resumo.columns)]
    txt += [f"| {i} | " + " | ".join(str(x) for x in r) + " |" for i, r in resumo.iterrows()]
    txt += ["", "## Falhas e avisos\n", "| checagem | item | estado | detalhe |", "| --- | --- | --- | --- |"]
    txt += [f"| {r.checagem} | {r.item} | {r.estado} | {r.detalhe} |" for r in falhas.itertuples()]
    (a.tabelas / "verificacao.md").write_text("\n".join(txt) + "\n", encoding="utf-8")
    print(resumo.to_string())
    print(f"falhas: {int((df['estado'] == 'FALHOU').sum())}; avisos: {int((df['estado'] == 'AVISO').sum())}")


if __name__ == "__main__":
    main()
