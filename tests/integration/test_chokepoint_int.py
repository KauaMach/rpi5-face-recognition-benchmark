"""F2-T3 — leitor do ChokePoint com 3 quadros conferidos à mão (olhos desenhados sobre o quadro e conferidos visualmente em
29/11/2026: prancha de P1E_S1_C1, quadros 1160, 2282 e 3413)."""
from pathlib import Path

import pytest

from frpi.io.chokepoint import ler_groundtruth, meta, quadros

RAIZ = Path("~/tcc-dados/chokepoint/ex").expanduser()
pytestmark = pytest.mark.skipif(not (RAIZ / "groundtruth" / "P1E_S1_C1.xml").exists(), reason="ChokePoint ausente")

CONFERIDOS = {  # quadro: (pessoa, olho à esquerda na imagem, olho à direita)
    1160: ("0017", (391.0, 331.0), (441.0, 332.0)),
    2282: ("0018", (535.0, 227.0), (566.0, 228.0)),
    3413: ("0026", (331.0, 398.0), (366.0, 401.0)),
}


def test_tres_quadros_conferidos():
    gt = ler_groundtruth(RAIZ / "groundtruth" / "P1E_S1_C1.xml")
    for q, (pid, esq, dir_) in CONFERIDOS.items():
        assert len(gt[q]) == 1
        o = gt[q][0]
        assert (o.pessoa, o.esq, o.dir) == (pid, esq, dir_)
        assert o.esq[0] < o.dir[0], "leftEye deve ser o olho à esquerda na imagem"
        assert (RAIZ / "quadros" / "P1E_S1_C1" / f"{q:08d}.jpg").exists()


def test_quadros_batem_com_o_xml():
    gt = ler_groundtruth(RAIZ / "groundtruth" / "P1E_S1_C1.xml")
    assert [int(p.stem) for p in quadros(RAIZ, "P1E_S1_C1")] == sorted(gt)


def test_meta():
    assert meta("P1E_S3_C1") == {"portal": 1, "sentido": "E", "sessao": 3, "camera": 1}
    with pytest.raises(ValueError):
        meta("P1X_S1")
