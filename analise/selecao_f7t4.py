#!/usr/bin/env python3
"""F7-T4 — seleção para o pipeline (regra fixada antes do E4; D3) e parâmetros do E5a (O1 e O2), gerada por script.

Uso: python analise/selecao_f7t4.py --tab3 analise/tabelas/tab3_e1.csv --e3 resultados/E3_<data>/acuracia.csv \
        --e2det resultados/E2det_<data>.csv --o2 resultados/E5a_O2_acc_<data>/resumo.csv --saida resultados/selecao_F7T4_<data>.json

Regras:
- extratores (F7-T4): para cada extrator, a configuração FP32 de menor p50 no E1 (4 threads) e a INT8 de menor p50 cuja
  perda de TPIR a FPIR de 1% (N = 10³, k = 1, média dos 5 sorteios) contra o FP32 do mesmo motor seja ≤ 1 p.p. (H2);
- detector (D3, regra a): entre YuNet (com o FaceDetectorYN) e SCRFD-500M, a variante de menor p50 no E1 (640×640,
  4 threads) cuja taxa de detecção no ChokePoint (E2det, 640×640) fique a até 2 p.p. da melhor;
- τ de cada configuração: E3, N = 10³, FPIR de 1%, k = 5 (a galeria do vídeo usa k = 5), média dos 5 sorteios;
- referência pública (D22): SCRFD-500M ORT FP32 + MBF ORT FP32, sempre no E4, fora da seleção;
- O1 (F8-T3): a menor entrada do detector escolhido com taxa de detecção no ChokePoint a até 2 p.p. da de 640×480
  (E2det, parte o1; no SCRFD-500M do NCNN, formas estáticas 640×640, 480×384, 320×256 e 160×128, D36); se o detector
  escolhido não tiver a varredura do O1, vale a do SCRFD-500M ORT da mesma precisão;
- O2 (F8-T3): o maior K ∈ {5, 10, 15} com FNIR por trilha dentro do IC95% da linha de base (K = 1), na referência.
"""
import argparse
import json
from pathlib import Path

import pandas as pd

ap = argparse.ArgumentParser()
ap.add_argument("--tab3", type=Path, required=True)
ap.add_argument("--e3", type=Path, required=True)
ap.add_argument("--e2det", type=Path, nargs="+", required=True)
ap.add_argument("--o2", type=Path)
ap.add_argument("--saida", type=Path, required=True)
a = ap.parse_args()
t3 = pd.read_csv(a.tab3)
t3 = t3[(t3["threads"] == 4) & (~t3["config"].str.startswith("o1_"))]
e3 = pd.read_csv(a.e3)
e3 = e3[(e3["grupo"] == "todos") & (e3["n_galeria"] == 1000) & (e3["fpir_alvo"] == 0.01)]
e2 = pd.concat([pd.read_csv(x) for x in a.e2det], ignore_index=True)
rel = {"regras": __doc__.split("Regras:")[1].strip()}


def p50(m, mo, pr):
    r = t3[(t3["modelo"] == m) & (t3["motor"] == mo) & (t3["precisao"] == pr)]
    return float(r["p50_total_ms"].iloc[0]) if len(r) else None


def acc(m, mo, pr, k):
    r = e3[(e3["extrator"] == m) & (e3["motor"] == mo) & (e3["precisao"] == pr) & (e3["k"] == k)]
    return (1 - r["fnir"].mean()) if len(r) else None, r["limiar"].mean() if len(r) else None


tab_ext, selecionadas = [], []
for ext in ("mbf", "edgeface_xs"):
    linhas = []
    for mo in ("ort", "ncnn"):
        for pr in ("fp32", "int8"):
            t = p50(ext, mo, pr)
            tp1, _ = acc(ext, mo, pr, 1)
            if t is None or tp1 is None:
                continue
            ref32, _ = acc(ext, mo, "fp32", 1)
            perda = 100 * (ref32 - tp1) if pr == "int8" else 0.0
            _, tau5 = acc(ext, mo, pr, 5)
            linhas.append({"extrator": ext, "motor": mo, "precisao": pr, "p50_ms": t, "tpir_fpir1_n1000_k1": round(tp1, 6),
                           "perda_pp_vs_fp32_mesmo_motor": round(perda, 3), "tau_n1000_k5": round(tau5, 6)})
    tab_ext += linhas
    fp32 = sorted([x for x in linhas if x["precisao"] == "fp32"], key=lambda x: x["p50_ms"])
    int8 = sorted([x for x in linhas if x["precisao"] == "int8" and x["perda_pp_vs_fp32_mesmo_motor"] <= 1.0], key=lambda x: x["p50_ms"])
    selecionadas += fp32[:1] + int8[:1]
rel["extratores"] = tab_ext
rel["extratores_selecionados"] = [f"{x['extrator']} {x['motor']} {x['precisao']}" for x in selecionadas]

ck = e2[(e2["parte"] == "chokepoint") & (e2["entrada"] == "640x640")].copy()
ck["p50_ms"] = [p50(r.detector, r.motor, r.precisao) for r in ck.itertuples()]
melhor = ck["taxa_deteccao"].max()
ck["elegivel"] = ck["taxa_deteccao"] >= melhor - 0.02
det = ck[ck["elegivel"]].sort_values("p50_ms").iloc[0]
rel["detectores"] = ck[["detector", "motor", "precisao", "taxa_deteccao", "p50_ms", "elegivel"]].to_dict("records")
rel["detector"] = {"detector": det["detector"], "motor": det["motor"], "precisao": det["precisao"]}

e4 = [{"rotulo": "referencia", "detector": "scrfd500m", "motor_det": "ort", "prec_det": "fp32", "extrator": "mbf",
       "motor_ext": "ort", "prec_ext": "fp32", "tau": acc("mbf", "ort", "fp32", 5)[1]}]
for x in selecionadas:
    c = {"rotulo": "F7-T4", "detector": det["detector"], "motor_det": det["motor"], "prec_det": det["precisao"],
         "extrator": x["extrator"], "motor_ext": x["motor"], "prec_ext": x["precisao"], "tau": x["tau_n1000_k5"]}
    if not any(all(c[k] == y[k] for k in ("detector", "motor_det", "prec_det", "extrator", "motor_ext", "prec_ext")) for y in e4):
        e4.append(c)
for c in e4:
    c["tau"] = round(float(c["tau"]), 6)
rel["e4"] = e4

o1 = e2[e2["parte"] == "o1"]
alvo = o1[(o1["detector"] == det["detector"]) & (o1["motor"] == det["motor"]) & (o1["precisao"] == det["precisao"])]
if alvo.empty:
    alvo = o1[(o1["detector"] == "scrfd500m") & (o1["motor"] == "ort") & (o1["precisao"] == det["precisao"])]
alvo = alvo.assign(px=alvo["entrada"].str.split("x").apply(lambda v: int(v[0]) * int(v[1])))
cheia = float(alvo.sort_values("px").iloc[-1]["taxa_deteccao"])  # 640×480 (ORT/OpenCV) ou 640×640 (NCNN estático, D36)
ok = alvo[alvo["taxa_deteccao"] >= cheia - 0.02].copy()
rel["o1_varredura"] = alvo[["detector", "motor", "precisao", "entrada", "taxa_deteccao"]].to_dict("records")
rel["o1_regra_cheia"] = cheia
rel["o1_entrada"] = ok.sort_values("px").iloc[0]["entrada"]

if a.o2 and a.o2.exists():
    o2 = pd.read_csv(a.o2).drop_duplicates("rotulo", keep="last")
    b = o2[o2["K"] == 1].iloc[0]
    aceitos = o2[(o2["K"] > 1) & (o2["fnir_trilha"] >= b["fnir_ic95_lo"]) & (o2["fnir_trilha"] <= b["fnir_ic95_hi"])]
    rel["o2_varredura"] = o2[["K", "fnir_trilha", "fnir_ic95_lo", "fnir_ic95_hi", "fpir_trilha", "trilhas_conhecidas", "trilhas_desconhecidas"]].to_dict("records")
    rel["o2_K"] = int(aceitos["K"].max()) if len(aceitos) else 1
a.saida.write_text(json.dumps(rel, ensure_ascii=False, indent=1, default=float))
print(json.dumps({k: rel[k] for k in rel if k != "regras"}, ensure_ascii=False, indent=1, default=float))
