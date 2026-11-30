#!/usr/bin/env python3
"""Splits sem vazamento no CelebA e no ChokePoint (plano, F2-T5; D31, D32). Grava só IDs e nomes de arquivo.

Uso: python scripts/make_splits_celeba.py --celeba ~/tcc-dados/celeba --chokepoint ~/tcc-dados/chokepoint/ex \
        [--semente 20261129] [--saida configs/splits]

Arquivos:
- calib.json: 500 imagens, uma por identidade, de identidades com < 6 imagens (D1 = a), que ficam fora da galeria,
  das sondas e dos desconhecidos (recortes para os extratores; a imagem alinhada inteira para os detectores);
- celeba_openset.json: para N ∈ {100; 1.000; 5.000} × sorteios 1–5, a galeria (identidades com ≥ 6 imagens, fora
  da calibração), a mesma para k = 1 e k = 5. Regras (aplicadas por frpi.eval.e3 sobre `imagens`):
  cadastro = 5 primeiras imagens da identidade (k = 1 usa a primeira); sondas cadastradas = imagens 6 a 15 (até 10,
  as mesmas para k = 1 e k = 5); sondas não cadastradas = até 10 primeiras imagens de cada identidade fora da galeria
  e da calibração. `imagens` guarda, por identidade, só as imagens usadas (até 15), em ordem numérica;
- chokepoint.json (D32): P1E, câmera C1; cadastro na sessão S1 e teste em S2–S4; metade das 25 pessoas sorteada
  como conhecida; 1.000 distratores do CelebA (identidades com ≥ 6 imagens, fora da calibração; cadastro k = 5).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import random
from pathlib import Path

from frpi.io.celeba import por_identidade
from frpi.io.chokepoint import ler_groundtruth

NS = [100, 1000, 5000]
SORTEIOS = 5
N_CALIB = 500
MIN_GALERIA = 6
MAX_SONDAS = 10


def gerar(celeba: Path, chokepoint: Path | None, semente: int) -> dict[str, dict]:
    g = por_identidade(celeba)
    ids = sorted(g)
    pobres = [i for i in ids if len(g[i]) < MIN_GALERIA]
    ricos = [i for i in ids if len(g[i]) >= MIN_GALERIA]
    rng = random.Random(semente)
    calib_ids = sorted(rng.sample(pobres, N_CALIB))
    calib = {"semente": semente, "base": "celeba", "identidades": calib_ids,
             "arquivos": [g[i][0] for i in calib_ids]}
    imagens = {str(i): g[i][: MIN_GALERIA - 1 + MAX_SONDAS] for i in ids if i not in set(calib_ids)}
    blocos = []
    for n in NS:
        for s in range(1, SORTEIOS + 1):
            r = random.Random(f"{semente}-celeba-{n}-{s}")
            blocos.append({"n": n, "sorteio": s, "galeria": sorted(r.sample(ricos, n))})
    regras = {"k": [1, 5], "cadastro": "imagens[:k]", "sondas_cadastradas": "imagens[5:15]",
              "sondas_nao_cadastradas": "imagens[:10] das identidades fora da galeria e da calibração"}
    openset = {"semente": semente, "base": "celeba", "regras": regras, "calibracao_excluida": calib_ids,
               "imagens": imagens, "blocos": blocos}
    saida = {"calib.json": calib, "celeba_openset.json": openset}
    if chokepoint is not None:
        pessoas = sorted({o.pessoa for v in ler_groundtruth(chokepoint / "groundtruth" / "P1E_S1_C1.xml").values() for o in v})
        r = random.Random(f"{semente}-chokepoint")
        conhecidas = sorted(r.sample(pessoas, len(pessoas) // 2))
        distr = sorted(r.sample([i for i in ricos], 1000))
        saida["chokepoint.json"] = {
            "semente": semente, "portal_sentido": "P1E", "camera": 1, "sessao_cadastro": 1, "sessoes_teste": [2, 3, 4],
            "sequencias_teste": [f"P1E_S{x}_C1" for x in (2, 3, 4)], "sequencia_cadastro": "P1E_S1_C1",
            "conhecidas": conhecidas, "desconhecidas": [p for p in pessoas if p not in set(conhecidas)],
            "cadastro_k": 5, "regra_cadastro": "5 quadros igualmente espaçados entre os quadros anotados da pessoa em S1 "
                                               "com distância entre os olhos ≥ a mediana da pessoa",
            "distratores_celeba": distr, "distratores_cadastro": "5 primeiras imagens (k = 5)",
        }
    return saida


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--celeba", type=Path, required=True)
    ap.add_argument("--chokepoint", type=Path)
    ap.add_argument("--semente", type=int, default=20261129)
    ap.add_argument("--saida", type=Path, default=Path("configs/splits"))
    a = ap.parse_args()
    a.saida.mkdir(parents=True, exist_ok=True)
    ck = a.chokepoint.expanduser() if a.chokepoint else None
    for nome, conteudo in gerar(a.celeba.expanduser(), ck, a.semente).items():
        texto = json.dumps(conteudo, ensure_ascii=False, sort_keys=True)
        (a.saida / nome).write_text(texto, encoding="utf-8")
        print(f"{nome}: sha256 {hashlib.sha256(texto.encode()).hexdigest()[:16]} ({len(texto) / 1e6:.2f} MB)")
    o = json.loads((a.saida / "celeba_openset.json").read_text())
    calib = set(o["calibracao_excluida"])
    for b in o["blocos"]:
        if b["sorteio"] != 1:
            continue
        gal = set(b["galeria"])
        sc = sum(len(o["imagens"][str(i)][5:15]) for i in gal)
        nao = sum(len(v[:10]) for k, v in o["imagens"].items() if int(k) not in gal and int(k) not in calib)
        print(f"N={b['n']}: galeria {len(gal)}, sondas cadastradas {sc}, não cadastradas {nao}, "
              f"falsos positivos esperados a FPIR 0,1%: {nao / 1000:.0f}")


if __name__ == "__main__":
    main()
