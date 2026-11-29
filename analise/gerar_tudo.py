#!/usr/bin/env python3
"""Gera as tabelas da §7.5 a partir dos CSV brutos (plano F10-T1), sem passo manual. Resultados preliminares (D23).

Uso: python analise/gerar_tudo.py --e1 resultados/E1_<data> --e2 resultados/E2_LFW_<data> --e3 resultados/E3_<data> \
        --e2det resultados/E2det_<data>.csv resultados/E2det_o1ncnn_<data>.csv --o1 resultados/O1_deteccao_<data>.csv \
        [--e3-sens resultados/E3_<data>/acuracia_int8_lfw_D25.csv]
Saídas em analise/tabelas/ (CSV e Markdown) e o SHA-256 das entradas em analise/ENTRADAS.sha256.
- Tab. 3 (E1): por configuração, mediana das medianas das execuções válidas (p50) e da p95, com IC95% por bootstrap
  (10.000 reamostragens das execuções, semente 20261129). Detectores: total (det_pre + det_inf + det_pos) e det_inf.
- Tab. 4 (E2): LFW por configuração × valor publicado. Tab. 5 (E3): FNIR a FPIR de 1% e 0,1% e TPIR rank-1, média ±
  desvio entre sorteios (CelebA, D31; por grupo Male no τ global; sensibilidade à calibração do INT8, D33).
  Tab. E2det: taxa de detecção (CelebA, ChokePoint) e concordância por variante (D3, D36). Tab. O1: taxa de detecção no
  ChokePoint × entrada do detector (F8-T3; NCNN em formas estáticas, D36) e, complementar, no LFW (D26).
  H1: ANOVA sobre log(mediana da execução). H2: redução de latência do extrator INT8 × FP32 (E1, 4 threads, mesmo
  motor) e perda de TPIR a FPIR de 1% (E3, N = 10³, k = 1).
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


def tab_e3(d: Path, arquivo: str = "acuracia.csv") -> pd.DataFrame:
    a = pd.read_csv(d / arquivo)
    chaves = ["extrator", "motor", "precisao"] + [c for c in ("calibracao",) if c in a] + ["n_galeria", "k", "fpir_alvo"] + [c for c in ("grupo",) if c in a]
    g = a.groupby(chaves)
    return g.agg(fnir_media=("fnir", "mean"), fnir_desvio=("fnir", "std"), tpir_rank1_media=("tpir_rank1", "mean"),
                 fpir_obtido_media=("fpir_obtido", "mean"), limiar_medio=("limiar", "mean"), sorteios=("sorteio", "nunique"),
                 n_nao_cadastradas=("n_nao_cadastradas", "mean")).reset_index()


def tab_h2(t3: pd.DataFrame, e3: pd.DataFrame) -> pd.DataFrame:
    """H2 (§7.4): redução de latência do extrator (E1, 4 threads, INT8 × FP32 no mesmo motor, com IC95% do E1) e perda
    de TPIR a FPIR de 1% (E3, N = 10³, k = 1, grupo todos, média dos sorteios)."""
    linhas = []
    e = e3[(e3["n_galeria"] == 1000) & (e3["k"] == 1) & (e3["fpir_alvo"] == 0.01) & (e3.get("grupo", "todos") == "todos")]
    for ext in ("mbf", "edgeface_xs"):
        for mo in ("ort", "ncnn"):
            f = t3[(t3.modelo == ext) & (t3.motor == mo) & (t3.threads == 4) & (t3.precisao == "fp32")]
            i = t3[(t3.modelo == ext) & (t3.motor == mo) & (t3.threads == 4) & (t3.precisao == "int8")]
            af, ai = e[(e.extrator == ext) & (e.motor == mo) & (e.precisao == "fp32")], e[(e.extrator == ext) & (e.motor == mo) & (e.precisao == "int8")]
            if f.empty or i.empty or af.empty or ai.empty:
                continue
            f, i = f.iloc[0], i.iloc[0]
            red = 100 * (1 - i.p50_total_ms / f.p50_total_ms)
            red_lo = 100 * (1 - i.ic95_hi / f.ic95_lo); red_hi = 100 * (1 - i.ic95_lo / f.ic95_hi)
            tp_f, tp_i = 1 - af.fnir_media.iloc[0], 1 - ai.fnir_media.iloc[0]
            perda = 100 * (tp_f - tp_i)
            linhas.append({"extrator": ext, "motor": mo, "p50_fp32_ms": f.p50_total_ms, "p50_int8_ms": i.p50_total_ms,
                           "reducao_pct": red, "reducao_ic95": f"[{red_lo:.1f}; {red_hi:.1f}]", "tpir_fp32": tp_f, "tpir_int8": tp_i,
                           "perda_pp": perda, "reducao_abaixo_30": red < 30, "perda_ate_1pp": perda <= 1.0,
                           "h2_sustentada": bool(red < 30 and perda <= 1.0)})
    return pd.DataFrame(linhas)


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
    ap.add_argument("--e1", type=Path, nargs="*", default=[], help="E1 principal (ANOVA do H1) e complementos (ex.: E1o1ncnn)"); ap.add_argument("--e3", type=Path); ap.add_argument("--o1", type=Path)
    ap.add_argument("--e2", type=Path, help="pasta com e2_lfw.csv (padrão: a do --e3, formato antigo)")
    ap.add_argument("--e2det", type=Path, nargs="*", default=[])
    ap.add_argument("--e3-sens", type=Path, help="acuracia dos INT8 calibrados no LFW (padrão: <e3>/acuracia_int8_lfw_D25.csv)")
    ap.add_argument("--saida", type=Path, default=Path("analise/tabelas"))
    a = ap.parse_args()
    a.saida.mkdir(parents=True, exist_ok=True)
    entradas, partes = [], [f"# Tabelas preliminares\n\n{ROTULO}\n"]
    if a.e1:
        t3 = pd.concat([tab_e1(d) for d in a.e1], ignore_index=True); t3.to_csv(a.saida / "tab3_e1.csv", index=False)
        partes.append(md(t3, "Tab. 3 — E1: latência por configuração (ms)", "p50/p95 = mediana das medianas/p95 das execuções válidas; IC95% por bootstrap das execuções. Pi 5, CPU."))
        h1 = anova_h1(a.e1[0]); h1.to_csv(a.saida / "h1_anova.csv", index=False)
        partes.append(md(h1, "H1 — ANOVA sobre log(mediana da execução)", "η² parcial do motor, da precisão e da interação, por modelo e número de threads (só 640×640/112×112, ORT e NCNN)."))
        entradas += [x for d in a.e1 for x in (d / "brutos.csv.gz", d / "execucoes.csv")]
    t3 = pd.read_csv(a.saida / "tab3_e1.csv") if (a.saida / "tab3_e1.csv").exists() else None
    d_e2 = a.e2 or a.e3
    if d_e2 is not None and (d_e2 / "e2_lfw.csv").exists():
        e2 = pd.read_csv(d_e2 / "e2_lfw.csv"); e2["publicado_pct"] = e2["extrator"].map(PUBLICADO)
        e2["acuracia_pct"] = 100 * e2["acuracia_media"]; e2.to_csv(a.saida / "tab4_e2.csv", index=False)
        partes.append(md(e2[["extrator", "motor", "precisao", "acuracia_pct", "acuracia_desvio", "publicado_pct", "n_pares", "pares_excluidos_sem_deteccao"]],
                         "Tab. 4 — E2: LFW (10 partições)", "Pares com detecção nas duas imagens (D27); embeddings gerados no Pi; INT8 calibrados no LFW (D25)."))
        entradas.append(d_e2 / "e2_lfw.csv")
    if a.e3:
        t5 = tab_e3(a.e3); t5.to_csv(a.saida / "tab5_e3.csv", index=False)
        todos = t5[t5["grupo"] == "todos"] if "grupo" in t5 else t5
        partes.append(md(todos.drop(columns=[c for c in ("grupo",) if c in todos]), "Tab. 5 — E3: conjunto aberto no CelebA (D31)",
                         "Média e desvio entre os 5 sorteios; τ pelo quantil dos escores não cadastrados; INT8 oficiais (CelebA, D33)."))
        if "grupo" in t5:
            g = t5[(t5["grupo"] != "todos") & (t5["n_galeria"] == 1000) & (t5["fpir_alvo"] == 0.01)]
            partes.append(md(g[["extrator", "motor", "precisao", "k", "grupo", "fnir_media", "fnir_desvio", "fpir_obtido_media"]],
                             "Tab. 5b — E3 por grupo (Male), N = 10³, FPIR global de 1%", "FNIR e FPIR de cada grupo no τ global (plano, F7-T3)."))
        entradas.append(a.e3 / "acuracia.csv")
        sens = a.e3_sens or (a.e3 / "acuracia_int8_lfw_D25.csv")
        if sens.exists():
            s = tab_e3(sens.parent, sens.name); s.to_csv(a.saida / "tab5c_e3_int8_lfw.csv", index=False)
            s = s[(s.get("grupo", "todos") == "todos") & (s["n_galeria"] == 1000) & (s["fpir_alvo"] == 0.01)]
            of = t5[(t5.get("grupo", "todos") == "todos") & (t5["n_galeria"] == 1000) & (t5["fpir_alvo"] == 0.01) & (t5["precisao"] == "int8")]
            m = s.merge(of, on=["extrator", "motor", "precisao", "n_galeria", "k", "fpir_alvo"], suffixes=("_lfw", "_celeba"))
            partes.append(md(m[["extrator", "motor", "k", "fnir_media_celeba", "fnir_media_lfw"]],
                             "Tab. 5c — Sensibilidade do INT8 à calibração (E3, N = 10³, FPIR de 1%)", "FNIR médio com os INT8 calibrados no CelebA (oficiais) e no LFW (arquivados, D33). Os embeddings dos INT8 do LFW foram calculados no notebook (x86); onde o E3 oficial usa os do Pi (EdgeFace-XS INT8 e MBF NCNN INT8, D34), a comparação mistura plataformas e mede também a diferença entre kernels."))
            entradas.append(sens)
        if t3 is not None:
            h2 = tab_h2(t3, t5); h2.to_csv(a.saida / "h2.csv", index=False)
            partes.append(md(h2, "H2 — INT8 × FP32 no extrator", f"Redução do p50 (E1, 4 threads, IC95% combinado de forma conservadora) e perda de TPIR a FPIR de 1% (E3, N = 10³, k = 1). Regra da §7.4. Fonte do E3: {a.e3}. Se for o E3 do notebook, EdgeFace-XS INT8 e MBF NCNN INT8 são provisórios (paridade reprovada, D34); o definitivo usa os embeddings do Pi (E3pi)."))
    if a.e2det:
        d = pd.concat([pd.read_csv(x) for x in a.e2det], ignore_index=True)
        det = d[d["parte"].isin(["celeba", "chokepoint"])].pivot_table(index=["detector", "motor", "precisao"], columns="parte", values="taxa_deteccao").reset_index()
        con = d[d["parte"] == "concordancia"][["detector", "motor", "precisao", "rostos_casados_iou09", "erro_medio_pontos_px"]]
        det = det.merge(con, on=["detector", "motor", "precisao"], how="left")
        if t3 is not None:
            tt = t3[(t3.threads == 4) & (t3.entrada == "640x640") & ~t3.config.str.startswith("o1_")][["modelo", "motor", "precisao", "p50_total_ms"]]
            det = det.merge(tt.rename(columns={"modelo": "detector"}), on=["detector", "motor", "precisao"], how="left")
        det.to_csv(a.saida / "tab_e2det.csv", index=False)
        partes.append(md(det, "Tab. E2det — detectores: taxa de detecção, concordância e tempo (D3, D36)",
                         "Taxa contra as anotações (erro de Jesorsky ≤ 0,25): CelebA alinhado e ChokePoint S2–S4 (1.000 cada), 640×640; concordância com a referência (IoU ≥ 0,9); p50 do E1 a 4 threads."))
        o1 = d[d["parte"] == "o1"][["detector", "motor", "precisao", "entrada", "taxa_deteccao"]].copy()
        if t3 is not None:
            to = t3[t3.threads == 4][["modelo", "motor", "precisao", "entrada", "p50_total_ms"]].rename(columns={"modelo": "detector"})
            o1 = o1.merge(to, on=["detector", "motor", "precisao", "entrada"], how="left")
        o1.to_csv(a.saida / "tab_o1_chokepoint.csv", index=False)
        partes.append(md(o1, "Tab. O1 — taxa de detecção no ChokePoint × entrada do detector (F8-T3)",
                         "Regra: a menor entrada com taxa a até 2 p.p. da cheia. SCRFD-500M no NCNN em formas estáticas (D36): tempo das formas reduzidas no E1o1ncnn (tab3_e1_o1ncnn.csv)."))
        entradas += list(a.e2det)
    if a.o1:
        o1 = pd.read_csv(a.o1); o1.to_csv(a.saida / "tab_o1_deteccao.csv", index=False)
        partes.append(md(o1[["detector", "resolucao_equivalente", "taxa_deteccao", "largura_mediana_rosto_px_entrada", "escolhida_pela_regra"]],
                         "Tab. O1-LFW — taxa de detecção × resolução (LFW, complementar; D26/D32)", "Regra do plano: menor resolução a até 2 p.p. da cheia."))
        entradas.append(a.o1)
    (a.saida / "tabelas.md").write_text("\n".join(partes), encoding="utf-8")
    with open("analise/ENTRADAS.sha256", "w", encoding="utf-8") as f:
        for p in entradas:
            f.write(f"{hashlib.sha256(Path(p).read_bytes()).hexdigest()}  {p}\n")
    print(f"tabelas em {a.saida}/ ({len(partes) - 1} blocos)")


if __name__ == "__main__":
    main()
