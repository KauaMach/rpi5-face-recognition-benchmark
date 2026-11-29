#!/usr/bin/env python3
"""Recomendação de configuração (plano §7.4) e geração do configs/e6.yaml (F9-T4; D38, D39).

Uso: python tools/recomendacao.py --e5 analise/tabelas/tab_video_E5_<data>.csv --e3 resultados/E3pi_<data>/acuracia.csv \
        --selecao resultados/selecao_F7T4_<data>.json --e5cfg resultados/E5_<data>/config.yaml --saida resultados/recomendacao_<data>.json
Regra: entre as configurações do E5 com O1+O2+O3, a de menor J/pessoa (estimado pelo PMIC) cujo FNIR a FPIR de 1% no E3
(N = 10³, k = 1) fique a até 1 p.p. do melhor; empate → maior FPS. Gera configs/e6.yaml: a configuração recomendada,
3 execuções de 30 min (janela de 1.800 s), partida pelo platô ocioso (D38), ventoinha padrão (D39), sysmon a 1 Hz.
"""
import argparse
import json
from pathlib import Path

import pandas as pd
import yaml

ap = argparse.ArgumentParser()
ap.add_argument("--e5", type=Path, required=True)
ap.add_argument("--e3", type=Path, required=True)
ap.add_argument("--e5cfg", type=Path, required=True)
ap.add_argument("--saida", type=Path, required=True)
ap.add_argument("--e6", type=Path, default=Path("configs/e6.yaml"))
a = ap.parse_args()
t = pd.read_csv(a.e5)
t = t[t["otimizacoes"] == "O1+O2+O3"].copy()
e3 = pd.read_csv(a.e3)
e3 = e3[(e3["grupo"] == "todos") & (e3["n_galeria"] == 1000) & (e3["fpir_alvo"] == 0.01) & (e3["k"] == 1)]
cfgs = {c["id"]: c for c in yaml.safe_load(open(a.e5cfg, encoding="utf-8"))["configuracoes"]}


def fnir(c):
    r = e3[(e3["extrator"] == c["extrator"]) & (e3["motor"] == c["motor_ext"]) & (e3["precisao"] == c["prec_ext"])]
    return float(r["fnir"].mean())


t["fnir_e3"] = [fnir(cfgs[i]) for i in t["config"]]
melhor = t["fnir_e3"].min()
ok = t[t["fnir_e3"] <= melhor + 0.01].sort_values(["j_pessoa", "fps"], ascending=[True, False])
rec = ok.iloc[0]
c = dict(cfgs[rec["config"]])
res = {"regra": __doc__.split("Regra:")[1].split("Gera")[0].strip(), "candidatas": t[["config", "fps", "j_pessoa", "fnir_e3"]].to_dict("records"),
       "recomendada": rec["config"], "config": c}
a.saida.write_text(json.dumps(res, ensure_ascii=False, indent=1, default=float))
c6 = {**c, "id": "e6_" + rec["config"], "otimizacoes": c.get("otimizacoes", "O1+O2+O3")}
prot = {"exp_id": "E6", "repeticoes": 3, "semente": 20261204, "W": 29, "duracao_s": 1800, "T0_c": 99.0, "partida": "plato",
        "espera_max_s": 1200, "teto_c": 59.9, "spinning": 1, "cooler": "ventoinha padrão (D39)",
        "rotulo": "E6 só com ventoinha (D39); ambiente 35 °C informado; energia estimada pelo PMIC (D19)"}
with open(a.e6, "w", encoding="utf-8") as f:
    f.write("# Gerado por tools/recomendacao.py (F9-T4; D38, D39). Não editar à mão.\n")
    yaml.safe_dump({"protocolo": prot, "configuracoes": [c6]}, f, allow_unicode=True, sort_keys=False)
print(json.dumps({k: res[k] for k in ("candidatas", "recomendada")}, ensure_ascii=False, indent=1, default=float))
