"""Fábrica de detectores e extratores a partir da configuração (modelo, motor, precisão, threads, entrada).

Confere o SHA-256 de cada arquivo contra `configs/modelos.sha256` antes de carregar (SEG1).
Com `FRPI_INT8=lfw_D25` no ambiente, os INT8 vêm de `<modelos>/int8_lfw_D25/` (calibrados no LFW e arquivados, D33),
conferidos contra `configs/modelos_int8_lfw_D25.sha256`; serve só para a análise de sensibilidade do E3.
Extratores devolvem `extrair(recorte) -> (embedding L2, tempos{ext_pre, ext_inf, ext_pos})`.
"""
from __future__ import annotations

import os
import time
from pathlib import Path

from frpi.config import RAIZ_REPO, caminhos, modelos, verificar_modelo
from frpi.detect.detectores import SCRFDRede, YuNetOCV, YuNetRede
from frpi.embed.preproc import l2, preparar
from frpi.motores import RedeNCNN, RedeORT

ATIVACAO_INT8 = "u8"  # D29 (piloto): u8 e s8 dão o mesmo resultado no Pi
NOMES_YUNET = [f"{t}_{s}" for t in ("cls", "obj", "bbox", "kps") for s in (8, 16, 32)]
N_SAIDAS = {"yunet": 12, "scrfd500m": 9, "mbf": 1, "edgeface_xs": 1}


def _shas() -> dict[str, str]:
    return {linha.split()[1]: linha.split()[0] for linha in (RAIZ_REPO / "configs" / "modelos.sha256").read_text().splitlines() if linha.strip()}


def arquivos(modelo: str, motor: str, precisao: str, entrada=None) -> list[Path]:
    """Arquivos do modelo. O SCRFD-500M no NCNN tem forma estática (RC16): com entrada ≠ 640×640, usa a conversão
    própria daquela forma (`scrfd500m_<L>x<A>`, feita para o O1; D36)."""
    C, M = caminhos(), modelos()
    sufixo = ""
    if modelo == "scrfd500m" and motor == "ncnn" and entrada is not None and tuple(entrada) != (640, 640):
        sufixo = f"_{entrada[0]}x{entrada[1]}"
    if modelo == "facedetectoryn" or (motor == "ort" and precisao == "fp32"):
        rel = [M["yunet" if modelo == "facedetectoryn" else modelo]["arquivo"]]
    elif motor == "ort":
        rel = [f"int8/{modelo}_int8_{ATIVACAO_INT8}.onnx"]
    elif precisao == "fp32":
        rel = [f"ncnn/{modelo}{sufixo}.param", f"ncnn/{modelo}{sufixo}.bin"]
    else:
        rel = [f"int8/{modelo}{sufixo}_int8.param", f"int8/{modelo}{sufixo}_int8.bin"]
    shas = _shas()
    if os.environ.get("FRPI_INT8") == "lfw_D25":
        arq = {l.split()[1]: l.split()[0] for l in (RAIZ_REPO / "configs" / "modelos_int8_lfw_D25.sha256").read_text().splitlines() if l.strip()}
        return [verificar_modelo(C["modelos"] / r.replace("int8/", "int8_lfw_D25/", 1), arq[r]) if r.startswith("int8/")
                else verificar_modelo(C["modelos"] / r, shas[r]) for r in rel]
    return [verificar_modelo(C["modelos"] / r, shas[r]) for r in rel]


class Extrator:
    def __init__(self, rede, cor, media, escala):
        self.rede, self.cor, self.media, self.escala = rede, cor, media, escala

    def extrair(self, recorte):
        t0 = time.perf_counter_ns()
        x = preparar(recorte, self.cor, self.media, self.escala)
        t1 = time.perf_counter_ns()
        e = self.rede.rodar(x)[0]
        t2 = time.perf_counter_ns()
        e = l2(e)[0]
        t3 = time.perf_counter_ns()
        return e, {"ext_pre": t1 - t0, "ext_inf": t2 - t1, "ext_pos": t3 - t2}


def criar(modelo: str, motor: str, precisao: str, threads: int, entrada=(640, 640), spinning: int = 1):
    arqs = [str(a) for a in arquivos(modelo, motor, precisao, entrada if modelo in ("yunet", "scrfd500m") else None)]
    if modelo == "facedetectoryn":
        return YuNetOCV(arqs[0], threads, entrada=entrada)
    if motor == "ort":
        rede = RedeORT(arqs[0], threads, spinning)
    else:
        rede = RedeNCNN(arqs[0], arqs[1], threads, int8=(precisao == "int8"), n_saidas=N_SAIDAS[modelo])
    if modelo == "yunet":
        return YuNetRede(rede, entrada=entrada, ordem_saidas=NOMES_YUNET)
    if modelo == "scrfd500m":
        return SCRFDRede(rede, entrada=entrada)
    e = modelos()[modelo]["entrada"]
    return Extrator(rede, e["cor"], e["media"], e["escala"])
