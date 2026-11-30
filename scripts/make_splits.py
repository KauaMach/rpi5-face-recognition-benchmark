#!/usr/bin/env python3
"""Gera os splits sem vazamento a partir do LFW (plano F2-T5, adaptado pela D25). Grava só IDs e nomes de arquivo.

Uso: python scripts/make_splits.py --raiz ~/tcc-dados/lfw_sk/lfw_home [--semente 20261129] [--saida configs/splits]

Arquivos:
- lfw_calib.json (antigo calib.json, da D25; usado pelos INT8 arquivados): 500 imagens, uma por pessoa, de pessoas com uma única imagem (calibração do INT8, D1/D25);
- bench_inputs.json: 200 imagens de outras pessoas com uma única imagem (entradas fixas do E1);
- lfw_openset.json: para N ∈ {100; 1000} × sorteios 1–5 e N = 1680 (sorteio 1): galeria tirada das pessoas com
  ≥ 2 imagens; cadastro = 1ª imagem (k = 1) ou 5 primeiras (k = 5, só para pessoas com ≥ 6 imagens e N ≤ 311);
  até 10 sondas cadastradas por pessoa (imagens que não entram no cadastro de k = 5); sondas não cadastradas:
  as pessoas com uma única imagem que sobram depois da calibração e das entradas do E1, mais até 10 imagens de
  cada pessoa com ≥ 2 imagens que ficou fora da galeria.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import random
from pathlib import Path

from frpi.io.lfw import listar

NS = [100, 1000]
SORTEIOS = 5
K5_MAX = 311


def rel(p: Path, raiz: Path) -> str:
    return str(p.relative_to(raiz))


def gerar(raiz: Path, semente: int) -> dict[str, dict]:
    pessoas = listar(raiz)
    nomes = sorted(pessoas)
    unicas = [n for n in nomes if len(pessoas[n]) == 1]
    multi = [n for n in nomes if len(pessoas[n]) >= 2]
    rng = random.Random(semente)
    rng.shuffle(unicas)
    calib_p, bench_p, unk_p = unicas[:500], unicas[500:700], unicas[700:]
    calib = {"semente": semente, "pessoas": calib_p, "arquivos": [rel(pessoas[n][0], raiz) for n in calib_p]}
    bench = {"semente": semente, "pessoas": bench_p, "arquivos": [rel(pessoas[n][0], raiz) for n in bench_p]}

    def bloco(galeria: list[str], k5: bool) -> dict:
        cadastro = {n: [rel(p, raiz) for p in pessoas[n][: (5 if k5 else 1)]] for n in galeria}
        ini = 5 if k5 else 1
        sondas_cad = {n: [rel(p, raiz) for p in pessoas[n][ini: ini + 10]] for n in galeria}
        fora = [n for n in multi if n not in set(galeria)]
        sondas_nao = [rel(pessoas[n][0], raiz) for n in unk_p] + [rel(p, raiz) for n in fora for p in pessoas[n][:10]]
        return {"galeria": galeria, "cadastro": cadastro, "sondas_cadastradas": sondas_cad, "sondas_nao_cadastradas": sondas_nao}

    openset = {"semente": semente, "blocos": []}
    for n in NS:
        for s in range(1, SORTEIOS + 1):
            r = random.Random(f"{semente}-{n}-{s}")
            galeria = sorted(r.sample(multi, n))
            openset["blocos"].append({"n": n, "sorteio": s, "k": 1, **bloco(galeria, False)})
            if n <= K5_MAX:
                ricos = [x for x in multi if len(pessoas[x]) >= 6]
                gal5 = sorted(r.sample(ricos, n))
                openset["blocos"].append({"n": n, "sorteio": s, "k": 5, **bloco(gal5, True)})
    openset["blocos"].append({"n": len(multi), "sorteio": 1, "k": 1, **bloco(sorted(multi), False)})
    return {"lfw_calib.json": calib, "bench_inputs.json": bench, "lfw_openset.json": openset}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--raiz", type=Path, required=True)
    ap.add_argument("--semente", type=int, default=20261129)
    ap.add_argument("--saida", type=Path, default=Path("configs/splits"))
    a = ap.parse_args()
    a.saida.mkdir(parents=True, exist_ok=True)
    for nome, conteudo in gerar(a.raiz.expanduser(), a.semente).items():
        texto = json.dumps(conteudo, ensure_ascii=False, sort_keys=True)
        (a.saida / nome).write_text(texto, encoding="utf-8")
        print(f"{nome}: sha256 {hashlib.sha256(texto.encode()).hexdigest()[:16]}")
    o = json.loads((a.saida / "lfw_openset.json").read_text())
    for b in o["blocos"]:
        if b["sorteio"] == 1:
            nc = sum(len(v) for v in b["sondas_cadastradas"].values())
            print(f"N={b['n']} k={b['k']}: galeria {len(b['galeria'])}, sondas cadastradas {nc}, não cadastradas {len(b['sondas_nao_cadastradas'])}")


if __name__ == "__main__":
    main()
