"""Pré-processamento dos extratores (plano, F3-T5): ordem de cor, média e escala vêm do `configs/modelos.yaml`.

tensor = (pixel − media) · escala, em NCHW float32. A entrada é um recorte 112×112 BGR uint8 (OpenCV).
"""
from __future__ import annotations

import numpy as np


def preparar(recortes: np.ndarray, cor: str, media: float, escala: float) -> np.ndarray:
    """recortes: (n, 112, 112, 3) ou (112, 112, 3) BGR uint8 -> (n, 3, 112, 112) float32."""
    x = np.asarray(recortes)
    if x.ndim == 3:
        x = x[None]
    if cor.upper() == "RGB":
        x = x[..., ::-1]
    elif cor.upper() != "BGR":
        raise ValueError(f"ordem de cor desconhecida: {cor}")
    x = (x.astype(np.float32) - np.float32(media)) * np.float32(escala)
    return np.ascontiguousarray(x.transpose(0, 3, 1, 2))


def l2(e: np.ndarray) -> np.ndarray:
    """Normalização L2 por linha (etapa ext_pos)."""
    e = np.asarray(e, dtype=np.float32)
    return e / np.linalg.norm(e, axis=1, keepdims=True)
