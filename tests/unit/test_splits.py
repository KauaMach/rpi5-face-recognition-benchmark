"""U12 — splits: interseções vazias entre galeria, desconhecidos, calibração e entradas do E1 (configs/splits/*.json)."""
import json
from pathlib import Path

import pytest

SPLITS = Path(__file__).resolve().parents[2] / "configs" / "splits"
pytestmark = pytest.mark.skipif(not (SPLITS / "lfw_openset.json").exists(), reason="splits ainda não gerados")


def carregar(nome):
    return json.loads((SPLITS / nome).read_text(encoding="utf-8"))


def pessoa(arquivo):
    return Path(arquivo).parent.name


def test_calibracao_e_e1_disjuntos():
    calib, bench = carregar("calib.json"), carregar("bench_inputs.json")
    assert len(calib["arquivos"]) == 500 and len(bench["arquivos"]) == 200
    assert not set(calib["pessoas"]) & set(bench["pessoas"])


def test_blocos_sem_vazamento():
    calib, bench, o = carregar("calib.json"), carregar("bench_inputs.json"), carregar("lfw_openset.json")
    reservadas = set(calib["pessoas"]) | set(bench["pessoas"])
    for b in o["blocos"]:
        gal = set(b["galeria"])
        assert len(gal) == b["n"]
        nao = {pessoa(a) for a in b["sondas_nao_cadastradas"]}
        assert not gal & nao, "desconhecido na galeria"
        assert not (gal | nao) & reservadas, "calibração ou entrada do E1 dentro do conjunto aberto"
        for n, cad in b["cadastro"].items():
            sondas = set(b["sondas_cadastradas"][n])
            assert len(cad) == b["k"] and not set(cad) & sondas, "imagem de cadastro usada como sonda"


def test_mesma_semente_mesmo_resultado():
    raiz = Path("~/tcc-dados/lfw_sk/lfw_home").expanduser()
    if not (raiz / "lfw").exists():
        pytest.skip("LFW ausente nesta máquina")
    from importlib import util
    spec = util.spec_from_file_location("make_splits", SPLITS.parents[1] / "tools" / "make_splits.py")
    m = util.module_from_spec(spec); spec.loader.exec_module(m)
    a = m.gerar(raiz, carregar("calib.json")["semente"])
    for nome, conteudo in a.items():
        assert json.dumps(conteudo, ensure_ascii=False, sort_keys=True) == (SPLITS / nome).read_text(encoding="utf-8")
