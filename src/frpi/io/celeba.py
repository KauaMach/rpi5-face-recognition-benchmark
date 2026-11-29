"""Leitor do CelebA (versão alinhada `img_align_celeba`): identidades, atributos e pontos (plano, F2-T1).

Uso:
    python -m frpi.io.celeba --raiz ~/tcc-dados/celeba --checar [--sha256 configs/dados/celeba.SHA256SUMS]
A raiz contém `img_align_celeba/*.jpg` (ou o zip), `Anno/identity_CelebA.txt`, `Anno/list_attr_celeba.txt`,
`Anno/list_landmarks_align_celeba.txt` e `Eval/list_eval_partition.txt`. Só a versão alinhada e recortada
(178×218) foi baixada: o enquadramento é mais fácil que o uso real (limitação registrada no LIMITACOES.md).
"""
from __future__ import annotations

import argparse
import hashlib
import sys
import zipfile
from collections import Counter
from pathlib import Path

ESPERADO = {"imagens": 202599, "identidades": 10177}  # [R2 §10.4]
PONTOS = ["lefteye", "righteye", "nose", "leftmouth", "rightmouth"]  # ordem do arquivo; lefteye = olho à esquerda na imagem


def identidades(raiz: Path) -> dict[str, int]:
    """{arquivo: id} do identity_CelebA.txt."""
    d = {}
    for linha in (raiz / "Anno" / "identity_CelebA.txt").read_text().split("\n"):
        if linha.strip():
            a, i = linha.split()
            d[a] = int(i)
    return d


def por_identidade(raiz: Path) -> dict[int, list[str]]:
    """{id: [arquivos em ordem numérica]}."""
    g: dict[int, list[str]] = {}
    for a, i in sorted(identidades(raiz).items()):
        g.setdefault(i, []).append(a)
    return g


def _tabela(caminho: Path) -> tuple[list[str], dict[str, list[int]]]:
    linhas = caminho.read_text().split("\n")
    cab = linhas[1].split()
    dados = {}
    for linha in linhas[2:]:
        if linha.strip():
            v = linha.split()
            dados[v[0]] = [int(x) for x in v[1:]]
    return cab, dados


def atributos(raiz: Path) -> tuple[list[str], dict[str, list[int]]]:
    """(nomes, {arquivo: [±1, ...]}) do list_attr_celeba.txt."""
    return _tabela(raiz / "Anno" / "list_attr_celeba.txt")


def pontos_alinhados(raiz: Path) -> dict[str, list[int]]:
    """{arquivo: [x0, y0, ..., x4, y4]} na imagem alinhada (ordem de PONTOS)."""
    return _tabela(raiz / "Anno" / "list_landmarks_align_celeba.txt")[1]


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for bloco in iter(lambda: f.read(1 << 20), b""):
            h.update(bloco)
    return h.hexdigest()


def checar(raiz: Path) -> dict:
    ids = identidades(raiz)
    g = por_identidade(raiz)
    nomes, attr = atributos(raiz)
    pts = pontos_alinhados(raiz)
    pasta = raiz / "img_align_celeba"
    extraidas = sorted(p.name for p in pasta.glob("*.jpg")) if pasta.exists() else []
    no_zip = []
    zp = raiz / "img_align_celeba.zip"
    if zp.exists():
        with zipfile.ZipFile(zp) as z:
            no_zip = sorted(Path(n).name for n in z.namelist() if n.endswith(".jpg"))
    tam = [len(v) for v in g.values()]
    dist = Counter(min(t, 30) for t in tam)
    male = nomes.index("Male")
    return {
        "imagens": len(ids), "identidades": len(g), "imagens_extraidas": len(extraidas), "imagens_no_zip": len(no_zip),
        "extraidas_iguais_ao_zip": extraidas == no_zip, "imagens_sem_arquivo": len(set(ids) - set(extraidas)),
        "atributos": len(nomes), "linhas_de_atributos": len(attr), "linhas_de_pontos": len(pts),
        "imagens_male": sum(1 for v in attr.values() if v[male] == 1),
        "imagens_por_identidade (min, mediana, max)": (min(tam), sorted(tam)[len(tam) // 2], max(tam)),
        "identidades_com_6_ou_mais": sum(1 for t in tam if t >= 6),
        "identidades_com_15_ou_mais": sum(1 for t in tam if t >= 15),
        "distribuicao_imagens_por_identidade (30 = 30 ou mais)": dict(sorted(dist.items())),
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Leitor e checagem do CelebA (F2-T1).")
    ap.add_argument("--raiz", type=Path, required=True)
    ap.add_argument("--checar", action="store_true")
    ap.add_argument("--testar-zip", action="store_true", help="confere o CRC de todos os membros do zip")
    ap.add_argument("--sha256", type=Path, help="grava o SHA256SUMS do zip, das anotações e do README")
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
        ok &= r["imagens_sem_arquivo"] == 0
    if a.testar_zip:
        with zipfile.ZipFile(raiz / "img_align_celeba.zip") as z:
            ruim = z.testzip()
        print(f"zip: {'íntegro' if ruim is None else 'CRC errado em ' + ruim}")
        ok &= ruim is None
    if a.sha256:
        arquivos = sorted(p for p in raiz.glob("*") if p.is_file()) + sorted(raiz.glob("Anno/*")) + sorted(raiz.glob("Eval/*"))
        with open(a.sha256, "w", encoding="utf-8") as f:
            for p in arquivos:
                f.write(f"{sha256(p)}  {p.relative_to(raiz)}\n")
        print(f"SHA256SUMS: {len(arquivos)} arquivos -> {a.sha256}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
