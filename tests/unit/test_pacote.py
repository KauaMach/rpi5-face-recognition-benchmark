"""Teste mínimo do pacote: importa o frpi e os subpacotes previstos no plano (§2.2)."""
import importlib

import pytest

SUBPACOTES = ["detect", "embed", "pipeline", "bench", "eval", "telemetry", "io"]


def test_versao_definida():
    import frpi

    assert isinstance(frpi.__version__, str) and frpi.__version__


@pytest.mark.parametrize("nome", SUBPACOTES)
def test_subpacote_importa(nome):
    importlib.import_module(f"frpi.{nome}")
