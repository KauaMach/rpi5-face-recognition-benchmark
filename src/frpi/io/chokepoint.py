"""Leitor do ChokePoint: quadros (JPG 800×600) e groundtruth XML com os olhos e o ID por quadro (plano, F2-T3).

Nome da sequência: P<portal><E|L>_S<sessão>_C<câmera> (E = entrando, L = saindo). O groundtruth
(`groundtruth/<seq>.xml`) tem um `<frame number="NNNNNNNN">` por quadro e, nos quadros anotados,
`<person id="NNNN"><leftEye x y/><rightEye x y/></person>`; `leftEye` é o olho à esquerda na imagem.

Uso:
    python -m frpi.io.chokepoint --raiz ~/tcc-dados/chokepoint/ex --checar [--seqs P1E_S1_C1 ...]
"""
from __future__ import annotations

import argparse
import re
import sys
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path

PADRAO = re.compile(r"^P(?P<portal>\d)(?P<sentido>[EL])_S(?P<sessao>\d)_C(?P<camera>\d)$")


@dataclass(frozen=True)
class Olhos:
    pessoa: str
    esq: tuple[float, float]  # olho à esquerda na imagem
    dir: tuple[float, float]

    def caixa_aprox(self, fator: float = 1.0) -> tuple[float, float, float, float]:
        """Caixa aproximada do rosto a partir dos olhos (largura ≈ 2,5 × distância entre os olhos)."""
        (x1, y1), (x2, y2) = self.esq, self.dir
        d = max(((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5, 1.0) * fator
        cx, cy = (x1 + x2) / 2, (y1 + y2) / 2 + 0.5 * d
        return cx - 1.25 * d, cy - 1.4 * d, cx + 1.25 * d, cy + 1.4 * d

    @property
    def dist_olhos(self) -> float:
        (x1, y1), (x2, y2) = self.esq, self.dir
        return ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5


def meta(seq: str) -> dict:
    m = PADRAO.match(seq)
    if not m:
        raise ValueError(f"nome de sequência inesperado: {seq}")
    return {"portal": int(m["portal"]), "sentido": m["sentido"], "sessao": int(m["sessao"]), "camera": int(m["camera"])}


def ler_groundtruth(xml: Path) -> dict[int, list[Olhos]]:
    """{quadro: [Olhos, ...]} com todos os quadros do XML (lista vazia se não houver rosto anotado)."""
    gt: dict[int, list[Olhos]] = {}
    for fr in ET.parse(xml).getroot().iter("frame"):
        lista = []
        for p in fr.iter("person"):
            le, re_ = p.find("leftEye"), p.find("rightEye")
            if le is None or re_ is None:
                continue
            lista.append(Olhos(p.get("id"), (float(le.get("x")), float(le.get("y"))), (float(re_.get("x")), float(re_.get("y")))))
        gt[int(fr.get("number"))] = lista
    return gt


def quadros(raiz: Path, seq: str) -> list[Path]:
    """Caminhos dos quadros da sequência, em ordem."""
    return sorted((raiz / "quadros" / seq).glob("*.jpg"))


def resumo(raiz: Path, seq: str) -> dict:
    gt = ler_groundtruth(raiz / "groundtruth" / f"{seq}.xml")
    q = quadros(raiz, seq)
    anotados = [o for v in gt.values() for o in v]
    pessoas = sorted({o.pessoa for o in anotados})
    d = sorted(o.dist_olhos for o in anotados) or [0.0]
    return {"seq": seq, **meta(seq), "quadros": len(q), "quadros_no_xml": len(gt), "quadros_com_rosto": sum(1 for v in gt.values() if v),
            "anotacoes": len(anotados), "pessoas": len(pessoas), "dist_olhos_mediana_px": d[len(d) // 2]}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Leitor e checagem do ChokePoint (F2-T3).")
    ap.add_argument("--raiz", type=Path, required=True)
    ap.add_argument("--checar", action="store_true")
    ap.add_argument("--seqs", nargs="*")
    a = ap.parse_args(argv)
    raiz = a.raiz.expanduser()
    seqs = a.seqs or sorted(p.name for p in (raiz / "quadros").iterdir() if p.is_dir())
    ok = True
    if a.checar:
        for s in seqs:
            r = resumo(raiz, s)
            print(" ".join(f"{k}={v}" for k, v in r.items()))
            ok &= r["quadros"] == r["quadros_no_xml"]
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
