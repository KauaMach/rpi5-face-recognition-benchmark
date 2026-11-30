"""U12 — splits: interseções vazias entre galeria, desconhecidos, calibração e entradas do E1 (configs/splits/*.json).

CelebA (D31): calib.json e celeba_openset.json; ChokePoint (D32): chokepoint.json. LFW (D25, complementar):
lfw_calib.json (calibração dos INT8 arquivados), bench_inputs.json (entradas do E1) e lfw_openset.json.
"""
import json
from pathlib import Path

import pytest

SPLITS = Path(__file__).resolve().parents[2] / "configs" / "splits"
pytestmark = pytest.mark.skipif(not (SPLITS / "celeba_openset.json").exists(), reason="splits ainda não gerados")


def carregar(nome):
    return json.loads((SPLITS / nome).read_text(encoding="utf-8"))


def pessoa(arquivo):
    return Path(arquivo).parent.name


def _carregar_modulo(nome):
    from importlib import util
    spec = util.spec_from_file_location(nome, SPLITS.parents[1] / "scripts" / f"{nome}.py")
    m = util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


# ---------- CelebA ----------

def test_celeba_calibracao():
    c = carregar("calib.json")
    assert c["base"] == "celeba" and len(c["arquivos"]) == 500 == len(set(c["identidades"]))


def test_celeba_blocos_sem_vazamento():
    c, o = carregar("calib.json"), carregar("celeba_openset.json")
    calib = set(c["identidades"])
    assert set(o["calibracao_excluida"]) == calib
    assert not {int(k) for k in o["imagens"]} & calib, "calibração dentro do conjunto aberto"
    arquivos_calib = set(c["arquivos"])
    ns = sorted({b["n"] for b in o["blocos"]})
    assert ns == [100, 1000, 5000]
    for b in o["blocos"]:
        gal = set(b["galeria"])
        assert len(gal) == b["n"] and not gal & calib
        for i in gal:
            imgs = o["imagens"][str(i)]
            assert len(imgs) >= 6, "identidade da galeria com menos de 6 imagens"
            cad, sondas = set(imgs[:5]), set(imgs[5:15])
            assert sondas and not cad & sondas, "imagem de cadastro usada como sonda"
        todos = {a for v in o["imagens"].values() for a in v}
        assert not todos & arquivos_calib


def test_celeba_mesma_semente_mesmo_resultado():
    celeba = Path("~/tcc-dados/celeba").expanduser()
    ck = Path("~/tcc-dados/chokepoint/ex").expanduser()
    if not (celeba / "Anno" / "identity_CelebA.txt").exists():
        pytest.skip("CelebA ausente nesta máquina")
    m = _carregar_modulo("make_splits_celeba")
    a = m.gerar(celeba, ck if (ck / "groundtruth").exists() else None, carregar("calib.json")["semente"])
    for nome, conteudo in a.items():
        assert json.dumps(conteudo, ensure_ascii=False, sort_keys=True) == (SPLITS / nome).read_text(encoding="utf-8")


def test_chokepoint():
    if not (SPLITS / "chokepoint.json").exists():
        pytest.skip("chokepoint.json não gerado")
    k, c = carregar("chokepoint.json"), carregar("calib.json")
    assert not set(k["conhecidas"]) & set(k["desconhecidas"])
    assert len(k["conhecidas"]) + len(k["desconhecidas"]) == 25
    assert k["sessao_cadastro"] not in k["sessoes_teste"]
    assert len(set(k["distratores_celeba"])) == 1000 and not set(k["distratores_celeba"]) & set(c["identidades"])


# ---------- LFW (complementar) ----------

def test_lfw_calibracao_e_e1_disjuntos():
    calib, bench = carregar("lfw_calib.json"), carregar("bench_inputs.json")
    assert len(calib["arquivos"]) == 500 and len(bench["arquivos"]) == 200
    assert not set(calib["pessoas"]) & set(bench["pessoas"])


def test_lfw_blocos_sem_vazamento():
    calib, bench, o = carregar("lfw_calib.json"), carregar("bench_inputs.json"), carregar("lfw_openset.json")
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


def test_lfw_mesma_semente_mesmo_resultado():
    raiz = Path("~/tcc-dados/lfw_sk/lfw_home").expanduser()
    if not (raiz / "lfw").exists():
        pytest.skip("LFW ausente nesta máquina")
    m = _carregar_modulo("make_splits")
    a = m.gerar(raiz, carregar("lfw_calib.json")["semente"])
    for nome, conteudo in a.items():
        assert json.dumps(conteudo, ensure_ascii=False, sort_keys=True) == (SPLITS / nome).read_text(encoding="utf-8")
