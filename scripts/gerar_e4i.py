#!/usr/bin/env python3
"""Gera configs/e4i.yaml (D30): pipeline sobre imagens, 4 threads, 1.200 quadros por execução, energia pelo PMIC.

Uso: python scripts/gerar_e4i.py --config "scrfd500m ort fp32 mbf ort fp32 640x640" [--config ...] [--repeticoes 5]
Cada --config: detector motor_det prec_det extrator motor_ext prec_ext entrada. A primeira é a referência pública
(SCRFD-500M + MBF, ORT FP32; D22). Parâmetros do protocolo congelado (D29): W = 29, T₀ = 63 °C, spinning 1.
"""
import argparse

import yaml

ap = argparse.ArgumentParser()
ap.add_argument("--config", action="append", required=True)
ap.add_argument("--repeticoes", type=int, default=5)
ap.add_argument("--M", type=int, default=1200)
ap.add_argument("--saida", default="configs/e4i.yaml")
a = ap.parse_args()
cfgs = []
for c in a.config:
    d, md, pd_, e, me, pe, ent = c.split()
    L, A = map(int, ent.split("x"))
    cid = f"{d}_{md}_{pd_}_{L}x{A}+{e}_{me}_{pe}_t4"
    cfgs.append({"id": cid, "modelo": "pipeline", "detector": d, "motor_det": md, "prec_det": pd_, "extrator": e,
                 "motor_ext": me, "prec_ext": pe, "threads": 4, "entrada": [L, A], "n_galeria": 1000, "tau": 0.5,
                 "otimizacoes": "O1" if (L, A) != (640, 640) else "nenhuma"})
prot = {"exp_id": "E4i", "repeticoes": a.repeticoes, "semente": 20261130, "W": 29, "M": a.M, "T0_c": 63, "espera_max_s": 300,
        "n_entradas": 200, "spinning": 1, "cooler": "ativo", "rotulo": "preliminar (D23, D30); energia estimada pelo PMIC (D19)"}
with open(a.saida, "w", encoding="utf-8") as f:
    f.write("# Gerado por scripts/gerar_e4i.py (D30). Não editar à mão.\n")
    yaml.safe_dump({"protocolo": prot, "configuracoes": cfgs}, f, allow_unicode=True, sort_keys=False)
print(f"{a.saida}: {len(cfgs)} configurações × {a.repeticoes} repetições")
