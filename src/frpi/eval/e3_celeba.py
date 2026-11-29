"""E3 — identificação 1:N em conjunto aberto no CelebA (plano, F7-T3; D31) a partir dos embeddings.

Uso: python -m frpi.eval.e3_celeba --emb-dir ~/tcc-dados/emb_celeba/oficial --saida resultados/E3_<data>
     [--calibracao celeba|lfw_D25]   # rótulo da calibração dos INT8 (D33), gravado no CSV

Para cada configuração (E3_<modelo>_<motor>_<precisao>.npz), cada bloco de celeba_openset.json (N, sorteio) e
k ∈ {1, 5}: templates da galeria (média renormalizada das k primeiras imagens detectadas), busca top-1 em blocos,
τ pelo quantil dos escores não cadastrados para FPIR de 1% e de 0,1%, FNIR, TPIR rank-1 e pontos da DET.
FNIR e FPIR por grupo (atributo *Male* da identidade, pela maioria das imagens) no τ global (plano, F7-T3, passo 2).
Recortes sem detecção (F3-T6) ficam fora e são contados; identidades sem nenhuma imagem de cadastro detectada saem
da galeria (contadas), e as sondas delas contam como sem detecção. Grava acuracia.csv (esquema da §7.2, com a coluna
`calibracao`) e det.csv.gz.
"""
from __future__ import annotations

import argparse
import csv
import gzip
import json
from pathlib import Path

import numpy as np

from frpi.config import RAIZ_REPO, caminhos
from frpi.eval.openset import det, fnir, fpir, tau_para_fpir
from frpi.gallery import Galeria, template
from frpi.io.celeba import atributos

COLS = ["exp_id", "extrator", "motor", "precisao", "calibracao", "k", "sorteio", "n_galeria", "fpir_alvo", "fpir_obtido",
        "fnir", "tpir_rank1", "limiar", "n_cadastradas", "n_nao_cadastradas", "grupo", "sondas_sem_deteccao",
        "pessoas_sem_cadastro"]


def male_por_identidade(o: dict, raiz_celeba: Path) -> dict[int, bool]:
    nomes, attr = atributos(raiz_celeba)
    j = nomes.index("Male")
    return {int(i): sum(attr[a][j] == 1 for a in v) * 2 > len(v) for i, v in o["imagens"].items()}


def avaliar(E: dict, o: dict, galeria: list[int], k: int):
    imgs = o["imagens"]
    calib = set(o["calibracao_excluida"])
    gal = set(galeria)
    ids = [i for i in galeria if any(a in E for a in imgs[str(i)][:k])]
    fora = len(galeria) - len(ids)
    T = np.stack([template(np.stack([E[a] for a in imgs[str(i)][:k] if a in E])) for i in ids])
    G = Galeria(T, ids)
    pos = {i: n for n, i in enumerate(ids)}
    cad, verd, id_cad, sem = [], [], [], 0
    for i in galeria:
        for a in imgs[str(i)][5:15]:
            if a in E and i in pos:
                cad.append(E[a]); verd.append(pos[i]); id_cad.append(i)
            else:
                sem += 1
    nao, id_nao = [], []
    for s, v in imgs.items():
        i = int(s)
        if i in gal or i in calib:
            continue
        for a in v[:10]:
            if a in E:
                nao.append(E[a]); id_nao.append(i)
            else:
                sem += 1
    i_c, s_c = G.buscar_lote(np.stack(cad))
    _, s_n = G.buscar_lote(np.stack(nao))
    return s_c, i_c == np.array(verd), np.array(id_cad), s_n, np.array(id_nao), sem, fora


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--emb-dir", type=Path, required=True)
    ap.add_argument("--saida", type=Path, required=True)
    ap.add_argument("--calibracao", default="celeba")
    ap.add_argument("--sufixo", default="", help="sufixo dos arquivos de saída (ex.: _int8_lfw_D25)")
    a = ap.parse_args()
    a.saida.mkdir(parents=True, exist_ok=True)
    o = json.loads((RAIZ_REPO / "configs" / "splits" / "celeba_openset.json").read_text())
    male = male_por_identidade(o, caminhos()["dados"] / "celeba")
    acc = open(a.saida / f"acuracia{a.sufixo}.csv", "w", newline="", encoding="utf-8")
    wa = csv.DictWriter(acc, fieldnames=COLS); wa.writeheader()
    dg = gzip.open(a.saida / f"det{a.sufixo}.csv.gz", "wt", newline="", encoding="utf-8"); wd = csv.writer(dg)
    wd.writerow(["extrator", "motor", "precisao", "calibracao", "k", "sorteio", "n_galeria", "limiar", "fpir", "fnir"])
    for npz in sorted(a.emb_dir.expanduser().glob("E3_*.npz")):
        modelo, motor, prec = npz.stem.split("_", 1)[1].rsplit("_", 2)
        z = np.load(npz); E = dict(zip(z["arquivos"].tolist(), z["emb"]))
        cal = a.calibracao if prec == "int8" else "-"
        base = {"exp_id": "E3", "extrator": modelo, "motor": motor, "precisao": prec, "calibracao": cal}
        for b in o["blocos"]:
            for k in (1, 5):
                s_c, acerto, id_c, s_n, id_n, sem, fora = avaliar(E, o, b["galeria"], k)
                m_c = np.array([male[i] for i in id_c]); m_n = np.array([male[i] for i in id_n])
                for alvo in (0.01, 0.001):
                    t = tau_para_fpir(s_n, alvo)
                    comum = {**base, "k": k, "sorteio": b["sorteio"], "n_galeria": b["n"], "fpir_alvo": alvo,
                             "tpir_rank1": f"{acerto.mean():.6f}", "limiar": f"{t:.6f}",
                             "sondas_sem_deteccao": sem, "pessoas_sem_cadastro": fora}
                    wa.writerow({**comum, "grupo": "todos", "fpir_obtido": f"{fpir(s_n, t):.6f}",
                                 "fnir": f"{fnir(s_c, acerto, t):.6f}", "n_cadastradas": len(s_c), "n_nao_cadastradas": len(s_n)})
                    for g, mc, mn in (("male", m_c, m_n), ("female", ~m_c, ~m_n)):
                        wa.writerow({**comum, "grupo": g, "fpir_obtido": f"{fpir(s_n[mn], t):.6f}",
                                     "fnir": f"{fnir(s_c[mc], acerto[mc], t):.6f}", "tpir_rank1": f"{acerto[mc].mean():.6f}",
                                     "n_cadastradas": int(mc.sum()), "n_nao_cadastradas": int(mn.sum())})
                if b["sorteio"] == 1 or b["n"] == 1000:
                    for tau, fp, fn in det(s_c, acerto, s_n, 100):
                        wd.writerow([modelo, motor, prec, cal, k, b["sorteio"], b["n"], f"{tau:.5f}", f"{fp:.6f}", f"{fn:.6f}"])
            print(f"{npz.stem} N={b['n']} sorteio {b['sorteio']}: ok", flush=True)
    acc.close(); dg.close()


if __name__ == "__main__":
    main()
