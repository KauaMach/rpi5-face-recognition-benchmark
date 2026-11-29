"""U14 (manifesto) e SEG1 (integridade dos modelos) — plano, §6.1 e §6.7."""
import gzip

import pytest

from frpi import manifest
from frpi.config import ModeloAdulterado, sha256, verificar_modelo
from frpi.csvio import EscritorDesempenho


def _modelo(tmp_path):
    p = tmp_path / "m.onnx"
    p.write_bytes(bytes(range(256)) * 10)
    return p


def test_u14_chaves_e_recusas(tmp_path):
    p = _modelo(tmp_path)
    sha = sha256(p)
    (tmp_path / "GIT_COMMIT").write_text("abc123\n")
    m = manifest.coletar("r1", "E1", {"x": 1}, {"m": (str(p), sha)}, medicao=True, raiz=tmp_path)
    assert all(k in m for k in manifest.CHAVES)
    assert m["execucao"]["git_commit"] == "abc123" and m["dados_modelos"]["modelos"]["m"]["confere"]
    with pytest.raises(manifest.RecusaMedicao):  # SHA-256 divergente
        manifest.coletar("r2", "E1", {}, {"m": (str(p), "0" * 64)}, medicao=True, raiz=tmp_path)
    (tmp_path / "GIT_COMMIT").unlink()
    with pytest.raises(manifest.RecusaMedicao):  # sem GIT_COMMIT
        manifest.coletar("r3", "E1", {}, {"m": (str(p), sha)}, medicao=True, raiz=tmp_path)


def test_seg1_modelo_adulterado(tmp_path):
    p = _modelo(tmp_path)
    sha = sha256(p)
    assert verificar_modelo(p, sha) == p
    dados = bytearray(p.read_bytes()); dados[100] ^= 0xFF; p.write_bytes(bytes(dados))  # troca 1 byte
    with pytest.raises(ModeloAdulterado, match="não confere"):
        verificar_modelo(p, sha)


def test_csv_desempenho(tmp_path):
    w = EscritorDesempenho(tmp_path / "b.csv.gz")
    w.escrever(exp_id="E1", run_id="r1", rep=1, iter=0, modelo="mbf", motor="ort", precisao="fp32", threads=4, etapa="ext_inf", ns=123)
    with pytest.raises(ValueError):
        w.escrever(exp_id="E1", etapa="inexistente", ns=1)
    w.fechar()
    linhas = gzip.open(tmp_path / "b.csv.gz", "rt").read().splitlines()
    assert linhas[0].startswith("exp_id,run_id,rep,iter,modelo") and linhas[1].split(",")[13] == "ext_inf"
