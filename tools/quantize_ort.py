#!/usr/bin/env python3
"""INT8 estático no ONNX Runtime (plano, F4-T1 e F4-T2; D1/D25: calibração com 500 imagens do LFW).

Uso: python tools/quantize_ort.py [--modelos mbf edgeface_xs yunet scrfd500m] [--saida ~/tcc-modelos/int8]
Para cada modelo: preprocess do ONNX Runtime, depois quantize_static com QDQ, per_channel=True, pesos QInt8,
calibração MinMax e duas ativações (QUInt8 -> *_int8_u8.onnx; QInt8 -> *_int8_s8.onnx). O piloto escolhe uma (F6).
A calibração usa o mesmo pré-processamento da inferência: recortes 112×112 para os extratores e as imagens inteiras
(250×250) redimensionadas para 640×640 (YuNet) ou colocadas no canto do quadrado 640×640 (SCRFD) para os detectores.
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np
from onnxruntime.quantization import CalibrationDataReader, CalibrationMethod, QuantFormat, QuantType, quantize_static

from frpi.align import alinhar
from frpi.config import RAIZ_REPO, caminhos, modelos
from frpi.embed.preproc import preparar


def itens_calibracao(C):
    raiz = C["dados"] / "lfw_sk" / "lfw_home"
    rec = C["dados"] / "recortes" / "lfw"
    arquivos = json.loads((RAIZ_REPO / "configs" / "splits" / "calib.json").read_text())["arquivos"]
    import csv
    idx = list(csv.DictReader(open(RAIZ_REPO / "configs" / "dados" / "recortes_lfw.csv", encoding="utf-8")))
    det = {r["arquivo"]: r["detectado"] == "1" for r in idx}
    pm = np.array([[float(r[f"p{i}{c}"]) for i in range(5) for c in "xy"] for r in idx if r["detectado"] == "1"]).mean(0).reshape(5, 2)
    for a in arquivos:
        img = cv2.imread(str(raiz / a))
        recorte = cv2.imread(str(rec / Path(a).with_suffix(".png"))) if det[a] else alinhar(img, pm)
        yield img, recorte


# D28: no EdgeFace-XS, quantizar Add/Mul/Softmax/LayerNorm destrói a fidelidade (cosseno médio 0,22 no I5);
# só Conv/MatMul/Gemm são quantizados (cosseno médio 0,88). Os demais modelos usam o padrão do ONNX Runtime.
OP_TYPES = {"edgeface_xs": ["Conv", "MatMul", "Gemm"]}


def blob_yunet(img):
    return np.ascontiguousarray(cv2.resize(img, (640, 640)).transpose(2, 0, 1)[None], dtype=np.float32)


def blob_scrfd(img):
    h, w = img.shape[:2]
    s = 640 / max(h, w)
    x = np.zeros((640, 640, 3), np.uint8)
    x[: int(h * s), : int(w * s)] = cv2.resize(img, (int(w * s), int(h * s)))
    return np.ascontiguousarray(((x[..., ::-1].astype(np.float32) - 127.5) / 128.0).transpose(2, 0, 1)[None])


class Leitor(CalibrationDataReader):
    def __init__(self, nome_entrada, lotes):
        self.nome, self.it = nome_entrada, iter(lotes)

    def get_next(self):
        x = next(self.it, None)
        return None if x is None else {self.nome: x}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--modelos", nargs="+", default=["mbf", "edgeface_xs", "yunet", "scrfd500m"])
    ap.add_argument("--saida", type=Path, default=Path("~/tcc-modelos/int8").expanduser())
    a = ap.parse_args()
    C, M = caminhos(), modelos()
    a.saida.mkdir(parents=True, exist_ok=True)
    itens = list(itens_calibracao(C))
    print(f"calibração: {len(itens)} itens (calib.json)")
    for mod in a.modelos:
        orig = C["modelos"] / M[mod]["arquivo"]
        pre = a.saida / f"{mod}_pre.onnx"
        subprocess.run([sys.executable, "-m", "onnxruntime.quantization.preprocess", "--input", str(orig), "--output", str(pre)], check=True)
        import onnx
        from onnx import version_converter
        m_pre = onnx.load(str(pre))
        opset = next(o.version for o in m_pre.opset_import if o.domain in ("", "ai.onnx"))
        if opset < 13:  # DequantizeLinear por canal (atributo axis) exige opset ≥ 13 (F4-T2)
            m_pre = version_converter.convert_version(m_pre, 13)
            onnx.save(m_pre, str(pre))
            print(f"{mod}: opset {opset} -> 13 antes da quantização")
        nome_entrada = m_pre.graph.input[0].name
        if mod in ("mbf", "edgeface_xs"):
            e = M[mod]["entrada"]
            lotes = [preparar(r, e["cor"], e["media"], e["escala"]) for _, r in itens]
        elif mod == "yunet":
            lotes = [blob_yunet(i) for i, _ in itens]
        else:
            lotes = [blob_scrfd(i) for i, _ in itens]
        for sufixo, ativ in (("u8", QuantType.QUInt8), ("s8", QuantType.QInt8)):
            destino = a.saida / f"{mod}_int8_{sufixo}.onnx"
            quantize_static(str(pre), str(destino), Leitor(nome_entrada, lotes), quant_format=QuantFormat.QDQ,
                            per_channel=True, weight_type=QuantType.QInt8, activation_type=ativ,
                            calibrate_method=CalibrationMethod.MinMax,
                            op_types_to_quantize=OP_TYPES.get(mod))
            print(f"{mod} {sufixo}: {destino} ({destino.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
