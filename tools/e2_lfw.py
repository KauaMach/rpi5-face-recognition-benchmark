#!/usr/bin/env python3
"""Acurácia no LFW (10 partições, 6.000 pares) de uma configuração de extrator (F3-T7 e E2).

Uso: python tools/e2_lfw.py --modelo mbf|edgeface_xs --motor ort|ncnn --precisao fp32|int8 [--threads 4]
        [--exp E2piloto] [--csv resultados/E2piloto_<data>.csv] [--maquina pi]
Usa os recortes de referência (F3-T6). Imagens sem detecção usam um recorte alinhado pelos pontos médios das faces
detectadas no LFW (as imagens do LFW vêm centradas); o número de pares afetados vai para o CSV.
Grava os embeddings (L2) em ~/tcc-dados/emb/<exp>_<modelo>_<motor>_<precisao>_<maquina>.npz (fora do Git).
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import time
from pathlib import Path

import cv2
import numpy as np

from frpi.align import alinhar
from frpi.config import RAIZ_REPO, caminhos, modelos
from frpi.embed.preproc import l2, preparar
from frpi.eval.lfw import acuracia_10_particoes
from frpi.io.lfw import ler_pares
from frpi.manifest import git_commit
from frpi.motores import RedeNCNN, RedeORT

ATIVACAO_INT8 = "u8"  # ativação do INT8 no ONNX Runtime (fixada no piloto, F6)


def arquivo_modelo(C, M, modelo, motor, precisao):
    base = C["modelos"]
    if motor == "ort":
        return (base / M[modelo]["arquivo"],) if precisao == "fp32" else (base / "int8" / f"{modelo}_int8_{ATIVACAO_INT8}.onnx",)
    pasta = "ncnn" if precisao == "fp32" else "int8"
    nome = modelo if precisao == "fp32" else f"{modelo}_int8"
    return base / pasta / f"{nome}.param", base / pasta / f"{nome}.bin"


def criar_rede(C, M, modelo, motor, precisao, threads):
    arqs = arquivo_modelo(C, M, modelo, motor, precisao)
    if motor == "ort":
        return RedeORT(str(arqs[0]), threads)
    return RedeNCNN(str(arqs[0]), str(arqs[1]), threads, int8=(precisao == "int8"), n_saidas=1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--modelo", required=True)
    ap.add_argument("--motor", default="ort")
    ap.add_argument("--precisao", default="fp32")
    ap.add_argument("--threads", type=int, default=4)
    ap.add_argument("--exp", default="E2piloto")
    ap.add_argument("--csv")
    ap.add_argument("--maquina", default="pi")
    a = ap.parse_args()
    C, M = caminhos(), modelos()
    raiz = C["dados"] / "lfw_sk" / "lfw_home"
    rec = C["dados"] / "recortes" / "lfw"
    idx = list(csv.DictReader(open(RAIZ_REPO / "configs" / "dados" / "recortes_lfw.csv", encoding="utf-8")))
    detectado = {r["arquivo"]: r["detectado"] == "1" for r in idx}
    pts = np.array([[float(r[f"p{i}{c}"]) for i in range(5) for c in "xy"] for r in idx if r["detectado"] == "1"])
    pontos_medios = pts.mean(0).reshape(5, 2)
    _, _, pares = ler_pares(raiz)
    unicas = sorted({str(p.relative_to(raiz)) for _, x, y, _ in pares for p in (x, y)})
    rede = criar_rede(C, M, a.modelo, a.motor, a.precisao, a.threads)
    e = M[a.modelo]["entrada"]
    emb, n_fallback, t0 = {}, 0, time.perf_counter()
    for rel in unicas:
        if detectado.get(rel):
            img = cv2.imread(str(rec / Path(rel).with_suffix(".png")))
        else:
            img = alinhar(cv2.imread(str(raiz / rel)), pontos_medios); n_fallback += 1
        emb[rel] = l2(rede.rodar(preparar(img, e["cor"], e["media"], e["escala"]))[0])[0]
    dur = time.perf_counter() - t0
    esc = np.array([float(emb[str(x.relative_to(raiz))] @ emb[str(y.relative_to(raiz))]) for _, x, y, _ in pares])
    iguais = np.array([s for *_, s in pares]); part = np.array([k for k, *_ in pares])
    pares_fb = sum(1 for _, x, y, _ in pares if not detectado.get(str(x.relative_to(raiz))) or not detectado.get(str(y.relative_to(raiz))))
    r = acuracia_10_particoes(esc, iguais, part)
    pasta = C["dados"] / "emb"; pasta.mkdir(parents=True, exist_ok=True)
    nome = f"{a.exp}_{a.modelo}_{a.motor}_{a.precisao}_{a.maquina}"
    np.savez(pasta / f"{nome}.npz", arquivos=np.array(unicas), emb=np.stack([emb[u] for u in unicas]))
    sha = hashlib.sha256((pasta / f"{nome}.npz").read_bytes()).hexdigest()
    linha = {"exp_id": a.exp, "extrator": a.modelo, "motor": a.motor, "precisao": a.precisao, "threads": a.threads,
             "maquina": a.maquina, "acuracia_media": f"{r['acuracia_media']:.6f}", "acuracia_desvio": f"{r['acuracia_desvio']:.6f}",
             "n_pares": len(pares), "pares_com_recorte_alternativo": pares_fb, "imagens_sem_deteccao": n_fallback,
             "imagens": len(unicas), "duracao_s": f"{dur:.1f}", "emb_sha256": sha, "git_commit": git_commit() or "",
             "data_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")}
    print({k: linha[k] for k in ("extrator", "motor", "precisao", "maquina", "acuracia_media", "acuracia_desvio", "pares_com_recorte_alternativo", "duracao_s")})
    if a.csv:
        novo = not Path(a.csv).exists()
        with open(a.csv, "a", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(linha)); novo and w.writeheader(); w.writerow(linha)


if __name__ == "__main__":
    main()
