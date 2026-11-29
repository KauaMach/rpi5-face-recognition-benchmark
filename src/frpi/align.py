"""Alinhamento por similaridade (Umeyama, 1991) dos 5 pontos para o modelo ArcFace 112×112 (plano, F3-T5).

Ordem dos pontos: olho direito, olho esquerdo, nariz, canto direito da boca, canto esquerdo da boca
(a mesma ordem do YuNet e do SCRFD, que coincide com o modelo abaixo; conferida no I1/I11).
"""
from __future__ import annotations

import cv2
import numpy as np

ARCFACE_112 = np.array([[38.2946, 51.6963], [73.5318, 51.5014], [56.0252, 71.7366],
                        [41.5493, 92.3655], [70.7299, 92.2041]], dtype=np.float64)


def umeyama(src: np.ndarray, dst: np.ndarray) -> np.ndarray:
    """Similaridade (rotação, escala uniforme, translação) que leva src a dst por mínimos quadrados. Devolve 2×3."""
    src = np.asarray(src, dtype=np.float64)
    dst = np.asarray(dst, dtype=np.float64)
    n = src.shape[0]
    mu_s, mu_d = src.mean(0), dst.mean(0)
    s_c, d_c = src - mu_s, dst - mu_d
    cov = d_c.T @ s_c / n
    u, sv, vt = np.linalg.svd(cov)
    d = np.eye(2)
    if np.linalg.det(u) * np.linalg.det(vt) < 0:
        d[1, 1] = -1
    r = u @ d @ vt
    var_s = (s_c ** 2).sum() / n
    escala = np.trace(np.diag(sv) @ d) / var_s
    t = mu_d - escala * r @ mu_s
    return np.hstack([escala * r, t[:, None]])


def alinhar(img: np.ndarray, pontos: np.ndarray, tamanho: int = 112) -> np.ndarray:
    """Recorte 112×112 alinhado (warpAffine bilinear), tirado da imagem cheia."""
    m = umeyama(np.asarray(pontos, dtype=np.float64).reshape(5, 2), ARCFACE_112 * (tamanho / 112.0))
    return cv2.warpAffine(img, m, (tamanho, tamanho), flags=cv2.INTER_LINEAR, borderValue=0)
