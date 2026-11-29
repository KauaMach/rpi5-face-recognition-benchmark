#!/usr/bin/env python3
"""I5: INT8 × FP32 no mesmo motor (plano, §6.2; F4-T2, F4-T3, F4-T4). Rodar no Pi (kernels INT8 do ARM).

Uso: python tools/i5_int8.py [--threads 4] [--base celeba|lfw] [--int8 ~/tcc-modelos/int8] [--json resultados/I5_<data>.json]
--base celeba (D31): 500 recortes de referência e 200 imagens alinhadas do CelebA fora da calibração;
--base lfw: os itens usados na 1ª rodada (D25). --int8 aponta para outra pasta de INT8 (ex.: os arquivados do LFW).
Extratores: cosseno em 500 recortes (alerta se a média < 0,98; não reprova). Detectores: concordância das detecções
(rostos casados com IoU ≥ 0,9 e mesmo número de rostos) em 200 imagens. ONNX Runtime: o perfil (enable_profiling)
precisa mostrar operadores inteiros (QLinear*, *Integer, QGemm), senão reprova. NCNN: camadas int8 no .param (RC2).
"""
import argparse
import json
import tempfile
from pathlib import Path

import cv2
import numpy as np
import onnxruntime as ort

from frpi.config import caminhos, modelos
from frpi.detect.detectores import SCRFDRede, YuNetRede
from frpi.embed.preproc import preparar
from frpi.motores import RedeNCNN, RedeORT

ap = argparse.ArgumentParser()
ap.add_argument("--threads", type=int, default=4)
ap.add_argument("--json")
ap.add_argument("--base", choices=["celeba", "lfw"], default="celeba")
ap.add_argument("--int8", type=Path, help="pasta dos INT8 (padrão: <modelos>/int8)")
a = ap.parse_args()
C, M = caminhos(), modelos()
B = C["modelos"]
I8 = a.int8.expanduser() if a.int8 else B / "int8"
if a.base == "lfw":
    rec = sorted((C["dados"] / "recortes" / "lfw").rglob("*.png"))
    recortes = [cv2.imread(str(p)) for p in rec[::max(1, len(rec) // 500)][:500]]
    imgs = [cv2.imread(str(p)) for p in sorted((C["dados"] / "lfw_sk" / "lfw_home" / "lfw").glob("*/*.jpg"))[::66][:200]]
else:
    import csv, gzip
    from frpi.config import RAIZ_REPO
    calib = set(json.loads((RAIZ_REPO / "configs" / "splits" / "calib.json").read_text())["arquivos"])
    ok = [r["arquivo"] for r in csv.DictReader(gzip.open(RAIZ_REPO / "configs" / "dados" / "recortes_celeba.csv.gz", "rt", encoding="utf-8"))
          if r["detectado"] == "1" and r["arquivo"] not in calib]
    recortes = [cv2.imread(str(C["dados"] / "recortes" / "celeba" / Path(f).with_suffix(".png"))) for f in ok[::max(1, len(ok) // 500)][:500]]
    imgs = [cv2.imread(str(C["dados"] / "celeba" / "img_align_celeba" / f)) for f in ok[7::max(1, len(ok) // 200)][:200]]
res = {"base": a.base, "int8": str(I8), "extratores": [], "detectores": [], "perfil_ort": {}, "ncnn_int8": {}}


def ops_inteiros(caminho):
    so = ort.SessionOptions(); so.enable_profiling = True
    so.profile_file_prefix = str(Path(tempfile.mkdtemp()) / "perfil")
    s = ort.InferenceSession(str(caminho), so, providers=["CPUExecutionProvider"])
    i = s.get_inputs()[0]
    forma = [d if isinstance(d, int) else (112 if j >= 2 else 1) for j, d in enumerate(i.shape)]
    if "yunet" in str(caminho) or "scrfd" in str(caminho):
        forma = [1, 3, 640, 640]
    s.run(None, {i.name: np.random.rand(*forma).astype(np.float32)})
    eventos = json.load(open(s.end_profiling()))
    tipos = {e["args"].get("op_name") for e in eventos if e.get("cat") == "Node" and "op_name" in e.get("args", {})}
    return sorted(t for t in tipos if t and ("QLinear" in t or "Integer" in t or t in ("QGemm", "QAttention", "DynamicQuantizeLinear")))


def iou(a, b):
    x1, y1 = np.maximum(a[0], b[0]), np.maximum(a[1], b[1]); x2, y2 = np.minimum(a[2], b[2]), np.minimum(a[3], b[3])
    inter = max(0, x2 - x1) * max(0, y2 - y1)
    return inter / ((a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter)


def concordancia(det_ref, det_q):
    mesmo_n, casados, total = 0, 0, 0
    for img in imgs:
        cr, _, _, _ = det_ref.detectar(img); cq, _, _, _ = det_q.detectar(img)
        mesmo_n += len(cr) == len(cq); total += len(cr)
        casados += sum(1 for c in cr if any(iou(c, d) >= 0.9 for d in cq))
    return {"imagens_mesmo_numero": mesmo_n / len(imgs), "rostos_casados_iou09": casados / max(total, 1), "rostos_ref": total}


for mod in ("mbf", "edgeface_xs"):
    e = M[mod]["entrada"]
    xs = [preparar(r, e["cor"], e["media"], e["escala"]) for r in recortes]
    fp32 = RedeORT(str(B / M[mod]["arquivo"]), a.threads)
    ref = [fp32.rodar(x)[0].ravel() for x in xs]
    variantes = [("ort", s, RedeORT(str(I8 / f"{mod}_int8_{s}.onnx"), a.threads)) for s in ("u8", "s8")]
    if mod == "mbf":
        variantes.append(("ncnn", "int8", RedeNCNN(str(I8 / "mbf_int8.param"), str(I8 / "mbf_int8.bin"), a.threads, int8=True)))
        nc32 = RedeNCNN(str(B / "ncnn" / "mbf.param"), str(B / "ncnn" / "mbf.bin"), a.threads)
        ref_nc = [nc32.rodar(x)[0].ravel() for x in xs]
    for motor, var, rede in variantes:
        base = ref_nc if motor == "ncnn" else ref
        cos = np.array([float(u @ v / np.linalg.norm(u) / np.linalg.norm(v)) for u, v in zip(base, [rede.rodar(x)[0].ravel() for x in xs])])
        r = {"modelo": mod, "motor": motor, "variante": var, "cos_medio": round(float(cos.mean()), 6), "cos_min": round(float(cos.min()), 6), "alerta": bool(cos.mean() < 0.98)}
        res["extratores"].append(r); print("I5", r)

for mod, cls in (("yunet", YuNetRede), ("scrfd500m", SCRFDRede)):
    ref = cls(RedeORT(str(B / M[mod]["arquivo"]), a.threads))
    for s in ("u8", "s8"):
        r = {"modelo": mod, "motor": "ort", "variante": s, **concordancia(ref, cls(RedeORT(str(I8 / f"{mod}_int8_{s}.onnx"), a.threads)))}
        res["detectores"].append(r); print("I5", r)
    n = 12 if mod == "yunet" else 9
    ref_nc = cls(RedeNCNN(str(B / "ncnn" / f"{mod}.param"), str(B / "ncnn" / f"{mod}.bin"), a.threads, n_saidas=n))
    q_nc = cls(RedeNCNN(str(I8 / f"{mod}_int8.param"), str(I8 / f"{mod}_int8.bin"), a.threads, int8=True, n_saidas=n))
    r = {"modelo": mod, "motor": "ncnn", "variante": "int8", **concordancia(ref_nc, q_nc)}
    res["detectores"].append(r); print("I5", r)

reprova = False
for arq in sorted(I8.glob("*_int8_*.onnx")):
    ops = ops_inteiros(arq); res["perfil_ort"][arq.name] = ops; reprova |= not ops
    print(f"I5 perfil ORT {arq.name}: {ops or 'NENHUM operador inteiro'}")
for arq in sorted(I8.glob("*_int8.param")):
    linhas = [l.split()[0] for l in arq.read_text().splitlines()[2:] if l.strip()]
    q = sum(1 for l in arq.read_text().splitlines() if l.split()[:1] and l.split()[0] in ("Convolution", "ConvolutionDepthWise", "InnerProduct") and " 8=2" in l)
    tot = sum(1 for t in linhas if t in ("Convolution", "ConvolutionDepthWise", "InnerProduct"))
    res["ncnn_int8"][arq.name] = {"camadas_int8": q, "camadas_conv_fc": tot}; print(f"I5 NCNN {arq.name}: {q} de {tot} camadas de convolução/FC em int8")
res["reprova"] = reprova
if a.json:
    Path(a.json).write_text(json.dumps(res, ensure_ascii=False, indent=1))
print("RESULTADO I5:", "reprovado (sem operador int8)" if reprova else "ok (valores relatados; alertas não reprovam)")
