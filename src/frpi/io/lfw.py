"""Leitor do LFW: imagens originais (JPG) e `pairs.txt` com 10 partições (plano, F2-T2).

Uso:
    python -m frpi.io.lfw --raiz ~/tcc-dados/lfw_sk/lfw_home --checar [--sha256 configs/dados/lfw.SHA256SUMS]
A raiz contém `lfw/<Pessoa>/<Pessoa>_0001.jpg` e `pairs.txt`. Os arrays devolvidos pelo scikit-learn não são usados.
"""
from __future__ import annotations

import argparse
import hashlib
import sys
from collections import Counter
from pathlib import Path

ESPERADO = {"imagens": 13233, "pessoas": 5749, "particoes": 10, "pares_por_particao": 600}  # [R2 §10.4]


def listar(raiz: Path) -> dict[str, list[Path]]:
    """{pessoa: [caminhos ordenados]} a partir de raiz/lfw."""
    pessoas: dict[str, list[Path]] = {}
    for p in sorted((raiz / "lfw").glob("*/*.jpg")):
        pessoas.setdefault(p.parent.name, []).append(p)
    return pessoas


def caminho(raiz: Path, pessoa: str, n: int) -> Path:
    return raiz / "lfw" / pessoa / f"{pessoa}_{n:04d}.jpg"


def ler_pares(raiz: Path) -> tuple[int, int, list[tuple[int, Path, Path, bool]]]:
    """Lê o pairs.txt: (n_particoes, n_por_tipo, [(particao, img1, img2, mesma_pessoa)])."""
    linhas = (raiz / "pairs.txt").read_text().split("\n")
    n_part, n_tipo = map(int, linhas[0].split())
    pares, i = [], 1
    for k in range(n_part):
        for _ in range(n_tipo):  # pares da mesma pessoa: nome n1 n2
            nome, a, b = linhas[i].split()
            pares.append((k, caminho(raiz, nome, int(a)), caminho(raiz, nome, int(b)), True)); i += 1
        for _ in range(n_tipo):  # pares de pessoas diferentes: nome1 n1 nome2 n2
            n1, a, n2, b = linhas[i].split()
            pares.append((k, caminho(raiz, n1, int(a)), caminho(raiz, n2, int(b)), False)); i += 1
    return n_part, n_tipo, pares


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for bloco in iter(lambda: f.read(1 << 20), b""):
            h.update(bloco)
    return h.hexdigest()


def checar(raiz: Path) -> dict:
    pessoas = listar(raiz)
    n_img = sum(len(v) for v in pessoas.values())
    n_part, n_tipo, pares = ler_pares(raiz)
    faltando = [str(p) for _, a, b, _ in pares for p in (a, b) if not p.exists()]
    dist = Counter(min(len(v), 10) for v in pessoas.values())
    return {
        "imagens": n_img, "pessoas": len(pessoas), "particoes": n_part, "pares_por_particao": 2 * n_tipo,
        "pares": len(pares), "imagens_dos_pares_ausentes": len(faltando),
        "pessoas_com_2_ou_mais": sum(1 for v in pessoas.values() if len(v) >= 2),
        "pessoas_com_6_ou_mais": sum(1 for v in pessoas.values() if len(v) >= 6),
        "distribuicao_imagens_por_pessoa (10 = 10 ou mais)": dict(sorted(dist.items())),
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Leitor e checagem do LFW (F2-T2).")
    ap.add_argument("--raiz", type=Path, required=True)
    ap.add_argument("--checar", action="store_true")
    ap.add_argument("--sha256", type=Path, help="grava o SHA256SUMS de pairs.txt e de todas as imagens")
    a = ap.parse_args(argv)
    raiz = a.raiz.expanduser()
    ok = True
    if a.checar:
        r = checar(raiz)
        for k, v in r.items():
            print(f"{k}: {v}")
        for k, v in ESPERADO.items():
            bate = r[k] == v
            ok &= bate
            print(f"[{'ok' if bate else 'DIFERENTE'}] {k}: {r[k]} (esperado {v})")
        ok &= r["imagens_dos_pares_ausentes"] == 0
    if a.sha256:
        arquivos = [raiz / "pairs.txt"] + sorted((raiz / "lfw").glob("*/*.jpg"))
        with open(a.sha256, "w", encoding="utf-8") as f:
            for p in arquivos:
                f.write(f"{sha256(p)}  {p.relative_to(raiz)}\n")
        print(f"SHA256SUMS: {len(arquivos)} arquivos -> {a.sha256}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
