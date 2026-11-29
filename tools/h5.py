#!/usr/bin/env python3
"""H5 — teste rápido do filtro por gênero (plano, F8-T5, passos 1 a 5; D6 = b; a escala do sistema anterior saiu pela D22).

Passos:
  preparar (notebook): python tools/h5.py preparar --emb ~/tcc-dados/emb_celeba/oficial/E3_mbf_ort_fp32.npz
      grava ~/tcc-dados/h5/galeria_n5000.npz: templates (1ª imagem detectada entre as 5 de cadastro) da galeria
      N = 5.000 (sorteio 1, só para o tempo da busca) e o rótulo Male da
      identidade (maioria das imagens);
  tempo (Pi): python tools/h5.py tempo --saida resultados/H5_<data>.csv [--execucoes 10] [--buscas 300]
      custo da busca top-1 (Galeria.buscar, OPENBLAS 1 thread) para N ∈ {10²; 10³; 5×10³} com os templates reais e
      N ∈ {10⁴; 3×10⁴; 7×10⁴; 10⁵} com vetores unitários aleatórios (o tempo não depende do conteúdo); sem filtro e
      com o filtro ideal (busca só na partição do rótulo da sonda, pré-separada); tₐ = genderage.onnx (buffalo_s,
      ONNX Runtime FP32) com 1, 2 e 4 threads; protocolo curto (D23): 10 execuções;
  acuracia (notebook): python tools/h5.py acuracia --emb ... --saida resultados/H5acc_<data>.csv
      com os escores do E3 (N = 10³, k = 1, 5 sorteios), FNIR e FPIR com e sem o filtro ideal no mesmo τ (FPIR de 1%
      sem filtro), e FNIR por grupo;
  analisar (notebook): python tools/h5.py analisar --tempo resultados/H5_<data>.csv --saida resultados/H5_resumo_<data>.json
      regressão t(N) = a + c·N (P5: R² ≥ 0,95), p = fração da partição, N* = tₐ / ((1 − p)·c) e veredito (N* > 10⁴).
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import sys
import time
from pathlib import Path

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np  # noqa: E402

from frpi.config import RAIZ_REPO, caminhos  # noqa: E402

NS_REAIS = [100, 1000, 5000]
NS_SINT = [10_000, 30_000, 70_000, 100_000]


def male_ids(o):
    from frpi.eval.e3_celeba import male_por_identidade
    return male_por_identidade(o, caminhos()["dados"] / "celeba")


def preparar(a):
    from frpi.gallery import template
    o = json.loads((RAIZ_REPO / "configs" / "splits" / "celeba_openset.json").read_text())
    z = np.load(Path(a.emb).expanduser()); E = dict(zip(z["arquivos"].tolist(), z["emb"]))
    b = next(x for x in o["blocos"] if x["n"] == 5000 and x["sorteio"] == 1)
    male = male_ids(o)
    prim = {i: next((f for f in o["imagens"][str(i)][:5] if f in E), None) for i in b["galeria"]}  # 1ª imagem detectada
    ids = [i for i in b["galeria"] if prim[i]]
    T = np.stack([template(E[prim[i]][None]) for i in ids])
    d = caminhos()["dados"] / "h5"; d.mkdir(parents=True, exist_ok=True)
    np.savez(d / "galeria_n5000.npz", templates=T, male=np.array([male[i] for i in ids]), ids=np.array(ids))
    print(f"{d / 'galeria_n5000.npz'}: {len(ids)} templates; fração Male {np.mean([male[i] for i in ids]):.4f}")


def tempo(a):
    from frpi.gallery import Galeria
    from frpi.manifest import git_commit
    z = np.load(caminhos()["dados"] / "h5" / "galeria_n5000.npz")
    Treal, Mreal = z["templates"], z["male"]
    p_real = float(Mreal.mean())
    rng = np.random.default_rng(20261129)
    Q = rng.normal(size=(a.buscas, 512)).astype(np.float32); Q /= np.linalg.norm(Q, axis=1, keepdims=True)
    lq = rng.random(a.buscas) < p_real
    linhas = []
    for N in NS_REAIS + NS_SINT:
        if N <= len(Treal):
            G, lab, fonte = Treal[:N], Mreal[:N], "reais"
        else:
            G = rng.normal(size=(N, 512)).astype(np.float32); G /= np.linalg.norm(G, axis=1, keepdims=True)
            lab, fonte = rng.random(N) < p_real, "aleatorios"
        sem = Galeria(G, list(range(N)))
        part = {v: Galeria(G[lab == v], list(np.nonzero(lab == v)[0])) for v in (True, False)}
        for r in range(1, a.execucoes + 1):
            for filtro in ("sem", "com"):
                ts = []
                for q, l in zip(Q, lq):
                    g = sem if filtro == "sem" else part[bool(l)]
                    t0 = time.perf_counter_ns(); g.buscar(q); ts.append(time.perf_counter_ns() - t0)
                linhas.append({"n": N, "fonte": fonte, "execucao": r, "filtro": filtro, "p50_us": np.median(ts) / 1e3,
                               "media_us": np.mean(ts) / 1e3, "p_male_galeria": round(float(lab.mean()), 4)})
        print(f"N={N}: sem {np.median([x['p50_us'] for x in linhas if x['n'] == N and x['filtro'] == 'sem']):.1f} µs; "
              f"com {np.median([x['p50_us'] for x in linhas if x['n'] == N and x['filtro'] == 'com']):.1f} µs", flush=True)
    from frpi.motores import RedeORT
    ga = caminhos()["modelos"] / "orig" / "buffalo_s" / "genderage.onnx"
    for thr in (1, 2, 4):
        rede = RedeORT(str(ga), thr)
        x = rng.random((1, 3, 96, 96)).astype(np.float32)
        for _ in range(29):
            rede.rodar(x)
        for r in range(1, a.execucoes + 1):
            ts = []
            for _ in range(200):
                t0 = time.perf_counter_ns(); rede.rodar(x); ts.append(time.perf_counter_ns() - t0)
            linhas.append({"n": "", "fonte": f"genderage_t{thr}", "execucao": r, "filtro": "ta", "p50_us": np.median(ts) / 1e3,
                           "media_us": np.mean(ts) / 1e3, "p_male_galeria": ""})
        print(f"tₐ genderage {thr} threads: {np.median([x['p50_us'] for x in linhas if x['fonte'] == f'genderage_t{thr}']):.1f} µs", flush=True)
    for x in linhas:
        x["git_commit"] = git_commit() or ""
    with open(a.saida, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(linhas[0])); w.writeheader(); w.writerows(linhas)


def acuracia(a):
    from frpi.eval.e3_celeba import avaliar
    from frpi.eval.openset import fnir, fpir, tau_para_fpir
    from frpi.gallery import Galeria, template
    o = json.loads((RAIZ_REPO / "configs" / "splits" / "celeba_openset.json").read_text())
    z = np.load(Path(a.emb).expanduser()); E = dict(zip(z["arquivos"].tolist(), z["emb"]))
    male = male_ids(o)
    linhas = []
    for b in [x for x in o["blocos"] if x["n"] == 1000]:
        s_c, acerto, id_c, s_n, id_n, _, _ = avaliar(E, o, b["galeria"], 1)
        t = tau_para_fpir(s_n, 0.01)
        ids = [i for i in b["galeria"] if o["imagens"][str(i)][0] in E]
        T = np.stack([template(E[o["imagens"][str(i)][0]][None]) for i in ids])
        lab = np.array([male[i] for i in ids])
        part = {v: (Galeria(T[lab == v], [ids[j] for j in np.nonzero(lab == v)[0]])) for v in (True, False)}
        # sondas com filtro ideal: busca só na partição do rótulo verdadeiro da identidade da sonda
        cad = [(E[f], i) for i in ids for f in o["imagens"][str(i)][5:15] if f in E]
        nao = [(E[f], int(k)) for k, v in o["imagens"].items() if int(k) not in set(b["galeria"]) and int(k) not in set(o["calibracao_excluida"]) for f in v[:10] if f in E]
        def buscar(lst):
            esc, ac = [], []
            for e, i in lst:
                g = part[male[i]]
                j, s = g.buscar_lote(e[None])
                esc.append(float(s[0])); ac.append(g.ids[int(j[0])] == i)
            return np.array(esc), np.array(ac)
        sc_f, ac_f = buscar(cad); sn_f, _ = buscar(nao)
        for filtro, sc, ac, sn, ic, inn in (("sem", s_c, acerto, s_n, id_c, id_n), ("com", sc_f, ac_f, sn_f, np.array([i for _, i in cad]), np.array([i for _, i in nao]))):
            mc = np.array([male[i] for i in ic]); mn = np.array([male[i] for i in inn])
            for g, sel_c, sel_n in (("todos", np.ones_like(mc), np.ones_like(mn)), ("male", mc, mn), ("female", ~mc, ~mn)):
                linhas.append({"sorteio": b["sorteio"], "filtro": filtro, "grupo": g, "tau": round(t, 6),
                               "fnir": round(fnir(sc[sel_c], ac[sel_c], t), 6), "fpir": round(fpir(sn[sel_n], t), 6),
                               "n_cadastradas": int(sel_c.sum()), "n_nao_cadastradas": int(sel_n.sum())})
        print(f"sorteio {b['sorteio']}: ok", flush=True)
    with open(a.saida, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(linhas[0])); w.writeheader(); w.writerows(linhas)


def analisar(a):
    import pandas as pd
    d = pd.read_csv(a.tempo)
    s = d[d["filtro"] == "sem"].groupby("n")["p50_us"].median()
    x, y = s.index.to_numpy(float), s.to_numpy(float)
    c, a0 = np.polyfit(x, y, 1)
    r2 = 1 - ((y - (a0 + c * x)) ** 2).sum() / ((y - y.mean()) ** 2).sum()
    ta = {f: float(d[d["fonte"] == f]["p50_us"].median()) for f in d["fonte"].unique() if str(f).startswith("genderage")}
    p = float(d[(d["filtro"] == "sem") & (d["fonte"] == "reais")]["p_male_galeria"].iloc[-1])
    frac = max(p, 1 - p)  # pior caso: a partição maior (o ganho do filtro é (1 − fração) do custo)
    res = {"c_us_por_identidade": c, "a_us": a0, "r2": r2, "P5_ok": bool(r2 >= 0.95), "p_male": p,
           "fracao_particao_maior": frac, "ta_us": ta,
           "n_estrela": {k: v / ((1 - frac) * c) for k, v in ta.items()},
           "tempo_por_n_us": {int(k): float(v) for k, v in s.items()},
           "tempo_com_filtro_por_n_us": {int(k): float(v) for k, v in d[d["filtro"] == "com"].groupby("n")["p50_us"].median().items()}}
    res["veredito_H5"] = {k: ("sustentada (N* > 10^4)" if v > 1e4 else "não sustentada") for k, v in res["n_estrela"].items()}
    Path(a.saida).write_text(json.dumps(res, ensure_ascii=False, indent=1))
    print(json.dumps(res, ensure_ascii=False, indent=1))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("modo", choices=["preparar", "tempo", "acuracia", "analisar"])
    ap.add_argument("--emb"); ap.add_argument("--saida"); ap.add_argument("--tempo")
    ap.add_argument("--execucoes", type=int, default=10); ap.add_argument("--buscas", type=int, default=300)
    a = ap.parse_args()
    {"preparar": preparar, "tempo": tempo, "acuracia": acuracia, "analisar": analisar}[a.modo](a)


if __name__ == "__main__":
    sys.exit(main())
