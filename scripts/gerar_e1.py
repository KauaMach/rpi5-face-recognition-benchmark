#!/usr/bin/env python3
"""Gera configs/e1.yaml (plano F7-T1, com D22, D23, RC1, RC16 e D26) a partir dos parâmetros congelados no F6-T2.

Uso: python scripts/gerar_e1.py --W 50 --M 200 --T0 60 [--repeticoes 10] [--saida configs/e1.yaml]
Fatorial: {YuNet 640×640, SCRFD-500M 640×640, MBF, EdgeFace-XS} × {ORT, NCNN} × {FP32, INT8} × {1, 2, 4} threads, sem as
células que falharam no F4 (EdgeFace-XS no NCNN, RC1), mais o FaceDetectorYN FP32 com 1, 2 e 4 threads; o SCRFD-10G
saiu (D22). Tempo do O1 (D26): FaceDetectorYN e SCRFD-500M ORT FP32/INT8 a 640×480, 480×360, 320×240 e 160×120, 4 threads.
"""
import argparse

import yaml

ap = argparse.ArgumentParser()
ap.add_argument("--W", type=int, required=True)
ap.add_argument("--M", type=int, required=True)
ap.add_argument("--T0", type=float, required=True)
ap.add_argument("--repeticoes", type=int, default=10)
ap.add_argument("--semente", type=int, default=20261129)
ap.add_argument("--saida", default="configs/e1.yaml")
a = ap.parse_args()
cfgs = []
for modelo in ("yunet", "scrfd500m", "mbf", "edgeface_xs"):
    for motor in ("ort", "ncnn"):
        if modelo == "edgeface_xs" and motor == "ncnn":
            continue  # RC1
        for prec in ("fp32", "int8"):
            for t in (1, 2, 4):
                c = {"id": f"{modelo}_{motor}_{prec}_t{t}", "modelo": modelo, "motor": motor, "precisao": prec, "threads": t}
                if modelo in ("yunet", "scrfd500m"):
                    c["entrada"] = [640, 640]
                cfgs.append(c)
for t in (1, 2, 4):
    cfgs.append({"id": f"facedetectoryn_ocv_fp32_t{t}", "modelo": "facedetectoryn", "motor": "ocv", "precisao": "fp32", "threads": t, "entrada": [640, 640]})
for L, A in ((640, 480), (480, 360), (320, 240), (160, 120)):
    cfgs.append({"id": f"o1_facedetectoryn_{L}x{A}_t4", "modelo": "facedetectoryn", "motor": "ocv", "precisao": "fp32", "threads": 4, "entrada": [L, A], "otimizacoes": "O1"})
    for prec in ("fp32", "int8"):
        cfgs.append({"id": f"o1_scrfd500m_ort_{prec}_{L}x{A}_t4", "modelo": "scrfd500m", "motor": "ort", "precisao": prec, "threads": 4, "entrada": [L, A], "otimizacoes": "O1"})
prot = {"exp_id": "E1", "repeticoes": a.repeticoes, "semente": a.semente, "W": a.W, "M": a.M, "T0_c": a.T0,
        "espera_max_s": 300, "n_entradas": 200, "spinning": 1, "cooler": "ativo",
        "rotulo": "preliminar (protocolo curto, D23)"}
with open(a.saida, "w", encoding="utf-8") as f:
    f.write("# Gerado por scripts/gerar_e1.py (F6-T2/F7-T1). Não editar à mão.\n")
    yaml.safe_dump({"protocolo": prot, "configuracoes": cfgs}, f, allow_unicode=True, sort_keys=False)
print(f"{a.saida}: {len(cfgs)} configurações × {a.repeticoes} repetições = {len(cfgs) * a.repeticoes} execuções")
