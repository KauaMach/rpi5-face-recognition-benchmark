"""Configuração: caminhos da máquina (`configs/caminhos.yaml`) e registro de modelos (`configs/modelos.yaml`).

`verificar_modelo` confere o SHA-256 antes de carregar e levanta `ModeloAdulterado` se não bater (SEG1).
"""
from __future__ import annotations

import hashlib
from pathlib import Path

import yaml

RAIZ_REPO = Path(__file__).resolve().parents[2]


class ModeloAdulterado(RuntimeError):
    """SHA-256 do arquivo diferente do registrado."""


def carregar_yaml(caminho: Path | str) -> dict:
    with open(caminho, encoding="utf-8") as f:
        return yaml.safe_load(f)


def caminhos(arquivo: Path | str | None = None) -> dict[str, Path]:
    """Lê configs/caminhos.yaml (ou o exemplo, se o local não existir) e expande `~`."""
    arq = Path(arquivo) if arquivo else RAIZ_REPO / "configs" / "caminhos.yaml"
    if not arq.exists():
        arq = RAIZ_REPO / "configs" / "caminhos.exemplo.yaml"
    return {k: Path(str(v)).expanduser() for k, v in carregar_yaml(arq).items()}


def modelos(arquivo: Path | str | None = None) -> dict:
    return carregar_yaml(arquivo or RAIZ_REPO / "configs" / "modelos.yaml")


def sha256(caminho: Path | str) -> str:
    h = hashlib.sha256()
    with open(caminho, "rb") as f:
        for bloco in iter(lambda: f.read(1 << 20), b""):
            h.update(bloco)
    return h.hexdigest()


def verificar_modelo(caminho: Path | str, sha_esperado: str) -> Path:
    """Devolve o caminho se o SHA-256 bater; senão, levanta ModeloAdulterado com mensagem clara."""
    real = sha256(caminho)
    if real != sha_esperado:
        raise ModeloAdulterado(f"SHA-256 de {caminho} não confere: esperado {sha_esperado[:16]}…, obtido {real[:16]}…")
    return Path(caminho)
