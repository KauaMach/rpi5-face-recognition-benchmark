"""Detectores com interface comum (plano, §2.2, F3-T5 e F5-T1).

`detectar(img) -> (caixas[n,4] x1y1x2y2, escores[n], pontos[n,5,2], tempos{det_pre, det_inf, det_pos} em ns)`.
Coordenadas sempre no quadro cheio. `entrada=(L, A)` é a resolução do detector (O1); a imagem é redimensionada
para ela e completada até múltiplo de 32 (YuNet) ou colocada no canto do quadrado de entrada (SCRFD, como no InsightFace).

- `YuNetOCV`: referência, `cv2.FaceDetectorYN` (pré e pós ficam dentro do `det_inf`; plano, F7-T1 relata o total à parte).
- `YuNetRede`: decodificação própria dos strides 8/16/32 + NMS (OpenCV `face_detect.cpp`), sobre ONNX Runtime ou NCNN.
- `SCRFDRede`: âncoras (2 por posição), distâncias × passo e NMS (InsightFace `scrfd.py`), sobre ONNX Runtime ou NCNN.
"""
from __future__ import annotations

import time

import cv2
import numpy as np

STRIDES = (8, 16, 32)


def _pad32(v: int) -> int:
    return int(np.ceil(v / 32) * 32)


def nms(caixas: np.ndarray, escores: np.ndarray, limiar: float) -> np.ndarray:
    """NMS guloso por IoU (caixas x1y1x2y2). Devolve os índices mantidos, do maior escore ao menor."""
    if caixas.size == 0:
        return np.zeros(0, dtype=int)
    x1, y1, x2, y2 = caixas.T
    areas = np.maximum(0, x2 - x1) * np.maximum(0, y2 - y1)
    ordem = np.argsort(-escores, kind="stable")
    manter = []
    while ordem.size:
        i = ordem[0]
        manter.append(i)
        xx1 = np.maximum(x1[i], x1[ordem[1:]]); yy1 = np.maximum(y1[i], y1[ordem[1:]])
        xx2 = np.minimum(x2[i], x2[ordem[1:]]); yy2 = np.minimum(y2[i], y2[ordem[1:]])
        inter = np.maximum(0, xx2 - xx1) * np.maximum(0, yy2 - yy1)
        iou = inter / (areas[i] + areas[ordem[1:]] - inter + 1e-12)
        ordem = ordem[1:][iou <= limiar]
    return np.array(manter, dtype=int)


def _vazio():
    return np.zeros((0, 4), np.float32), np.zeros(0, np.float32), np.zeros((0, 5, 2), np.float32)


class YuNetOCV:
    """Referência: OpenCV FaceDetectorYN (limiar 0,9; NMS 0,3; top-k 5000, os padrões do OpenCV)."""

    def __init__(self, modelo: str, threads: int, entrada=(640, 640), limiar=0.9, nms_limiar=0.3):
        cv2.setNumThreads(threads)
        self.entrada = tuple(entrada)
        self.det = cv2.FaceDetectorYN.create(modelo, "", self.entrada, limiar, nms_limiar, 5000)

    def detectar(self, img: np.ndarray):
        t0 = time.perf_counter_ns()
        h, w = img.shape[:2]
        L, A = self.entrada
        x = img if (w, h) == (L, A) else cv2.resize(img, (L, A), interpolation=cv2.INTER_LINEAR)
        self.det.setInputSize((L, A))
        t1 = time.perf_counter_ns()
        _, faces = self.det.detect(x)
        t2 = time.perf_counter_ns()
        if faces is None or len(faces) == 0:
            c, s, p = _vazio()
        else:
            sx, sy = w / L, h / A
            c = np.stack([faces[:, 0] * sx, faces[:, 1] * sy, (faces[:, 0] + faces[:, 2]) * sx, (faces[:, 1] + faces[:, 3]) * sy], 1)
            p = faces[:, 4:14].reshape(-1, 5, 2) * np.array([sx, sy], np.float32)
            s = faces[:, 14]
        t3 = time.perf_counter_ns()
        return c.astype(np.float32), s.astype(np.float32), p.astype(np.float32), {"det_pre": t1 - t0, "det_inf": t2 - t1, "det_pos": t3 - t2}


class YuNetRede:
    """YuNet (12 saídas: cls, obj, bbox e kps nos strides 8/16/32) com decodificação própria."""

    def __init__(self, rede, entrada=(640, 640), limiar=0.9, nms_limiar=0.3, ordem_saidas=None):
        self.rede, self.entrada, self.limiar, self.nms_limiar = rede, tuple(entrada), limiar, nms_limiar
        nomes = ordem_saidas or getattr(rede, "nomes_saida", None)
        # índice de cada saída por nome (ex.: "cls_8"); o NCNN usa a mesma ordem do ONNX (I4).
        self.idx = {n: i for i, n in enumerate(nomes)} if nomes and "cls_8" in nomes else None

    def _saida(self, outs, tipo, s):
        if self.idx is not None:
            return outs[self.idx[f"{tipo}_{s}"]]
        ordem = [f"{t}_{st}" for t in ("cls", "obj", "bbox", "kps") for st in STRIDES]
        return outs[ordem.index(f"{tipo}_{s}")]

    def detectar(self, img: np.ndarray):
        t0 = time.perf_counter_ns()
        h, w = img.shape[:2]
        L, A = self.entrada
        x = img if (w, h) == (L, A) else cv2.resize(img, (L, A), interpolation=cv2.INTER_LINEAR)
        Lp, Ap = _pad32(L), _pad32(A)
        if (Lp, Ap) != (L, A):
            x = cv2.copyMakeBorder(x, 0, Ap - A, 0, Lp - L, cv2.BORDER_CONSTANT, value=0)
        blob = np.ascontiguousarray(x.transpose(2, 0, 1)[None], dtype=np.float32)  # BGR, 0–255
        t1 = time.perf_counter_ns()
        outs = self.rede.rodar(blob)
        t2 = time.perf_counter_ns()
        caixas, escores, pontos = [], [], []
        for s in STRIDES:
            cols, rows = Lp // s, Ap // s
            cls = np.clip(self._saida(outs, "cls", s).reshape(-1), 0, 1)
            obj = np.clip(self._saida(outs, "obj", s).reshape(-1), 0, 1)
            sc = np.sqrt(cls * obj)
            ok = np.nonzero(sc >= self.limiar)[0]
            if ok.size == 0:
                continue
            bb = self._saida(outs, "bbox", s).reshape(-1, 4)[ok]
            kp = self._saida(outs, "kps", s).reshape(-1, 10)[ok]
            r, c = np.divmod(ok, cols)
            cx, cy = (c + bb[:, 0]) * s, (r + bb[:, 1]) * s
            bw, bh = np.exp(bb[:, 2]) * s, np.exp(bb[:, 3]) * s
            caixas.append(np.stack([cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2], 1))
            pts = np.empty((ok.size, 5, 2), np.float32)
            pts[:, :, 0] = (kp[:, 0::2] + c[:, None]) * s
            pts[:, :, 1] = (kp[:, 1::2] + r[:, None]) * s
            pontos.append(pts); escores.append(sc[ok])
        if caixas:
            caixas, escores, pontos = np.concatenate(caixas), np.concatenate(escores), np.concatenate(pontos)
            k = nms(caixas, escores, self.nms_limiar)
            esc = np.array([w / L, h / A], np.float32)
            caixas = caixas[k] * np.tile(esc, 2); pontos = pontos[k] * esc; escores = escores[k]
        else:
            caixas, escores, pontos = _vazio()
        t3 = time.perf_counter_ns()
        return caixas.astype(np.float32), escores.astype(np.float32), pontos.astype(np.float32), {"det_pre": t1 - t0, "det_inf": t2 - t1, "det_pos": t3 - t2}


class SCRFDRede:
    """SCRFD com 5 pontos (9 saídas: escore, caixa e pontos nos strides 8/16/32), como o InsightFace."""

    def __init__(self, rede, entrada=(640, 640), limiar=0.5, nms_limiar=0.4, media=127.5, desvio=128.0):
        self.rede, self.entrada, self.limiar, self.nms_limiar = rede, tuple(entrada), limiar, nms_limiar
        self.media, self.desvio = media, desvio
        self._centros = {}

    def _ancoras(self, a, l, s):
        chave = (a, l, s)
        if chave not in self._centros:
            c = np.stack(np.mgrid[:a, :l][::-1], axis=-1).astype(np.float32).reshape(-1, 2) * s
            self._centros[chave] = np.repeat(c, 2, axis=0)  # 2 âncoras por posição
        return self._centros[chave]

    def detectar(self, img: np.ndarray):
        t0 = time.perf_counter_ns()
        h, w = img.shape[:2]
        L, A = _pad32(self.entrada[0]), _pad32(self.entrada[1])
        if h / w > A / L:
            nh, nw = A, int(A / (h / w))
        else:
            nw, nh = L, int(L * (h / w))
        escala = nh / h
        x = np.zeros((A, L, 3), np.uint8)
        x[:nh, :nw] = cv2.resize(img, (nw, nh))
        blob = ((x[..., ::-1].astype(np.float32) - self.media) / self.desvio).transpose(2, 0, 1)[None]
        blob = np.ascontiguousarray(blob)
        t1 = time.perf_counter_ns()
        outs = self.rede.rodar(blob)
        t2 = time.perf_counter_ns()
        caixas, escores, pontos = [], [], []
        for i, s in enumerate(STRIDES):
            sc = outs[i].reshape(-1)
            ok = np.nonzero(sc >= self.limiar)[0]
            if ok.size == 0:
                continue
            ctr = self._ancoras(A // s, L // s, s)[ok]
            d = outs[i + 3].reshape(-1, 4)[ok] * s
            k = outs[i + 6].reshape(-1, 10)[ok] * s
            caixas.append(np.stack([ctr[:, 0] - d[:, 0], ctr[:, 1] - d[:, 1], ctr[:, 0] + d[:, 2], ctr[:, 1] + d[:, 3]], 1))
            pts = np.empty((ok.size, 5, 2), np.float32)
            pts[:, :, 0] = ctr[:, 0:1] + k[:, 0::2]
            pts[:, :, 1] = ctr[:, 1:2] + k[:, 1::2]
            pontos.append(pts); escores.append(sc[ok])
        if caixas:
            caixas, escores, pontos = np.concatenate(caixas), np.concatenate(escores), np.concatenate(pontos)
            kk = nms(caixas, escores, self.nms_limiar)
            caixas, escores, pontos = caixas[kk] / escala, escores[kk], pontos[kk] / escala
        else:
            caixas, escores, pontos = _vazio()
        t3 = time.perf_counter_ns()
        return caixas.astype(np.float32), escores.astype(np.float32), pontos.astype(np.float32), {"det_pre": t1 - t0, "det_inf": t2 - t1, "det_pos": t3 - t2}
