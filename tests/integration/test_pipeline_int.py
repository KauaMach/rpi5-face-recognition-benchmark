"""I8 — pipeline sequencial × chamadas isoladas, em 50 quadros (plano §6.2): identidades e escores idênticos (±10⁻⁵).

Sem vídeo (D26), os quadros são imagens do LFW. A galeria tem 100 templates aleatórios mais os embeddings reais de
metade das imagens, para haver identificações e desconhecidos.
"""
import cv2
import numpy as np
import pytest

from frpi.align import alinhar
from frpi.bench import fabrica
from frpi.config import caminhos
from frpi.gallery import DESCONHECIDO, Galeria
from frpi.pipeline.sequencial import PipelineSequencial

pytestmark = pytest.mark.integracao
C = caminhos()
IMGS = [cv2.imread(str(p)) for p in sorted((C["dados"] / "lfw_sk" / "lfw_home" / "lfw").glob("*/*.jpg"))[::260][:50]]


def test_i8_pipeline_igual_as_chamadas_isoladas():
    det = fabrica.criar("scrfd500m", "ort", "fp32", 4)
    ext = fabrica.criar("mbf", "ort", "fp32", 4)
    reais = []
    for img in IMGS[::2]:
        _, _, p, _ = det.detectar(img)
        if len(p):
            reais.append(ext.extrair(alinhar(img, p[0]))[0])
    rnd = np.random.default_rng(0).normal(size=(100, 512)).astype(np.float32)
    G = np.vstack([rnd / np.linalg.norm(rnd, axis=1, keepdims=True), np.stack(reais)])
    gal = Galeria(G, list(range(len(G))))
    tau = 0.3
    pipe = PipelineSequencial(det, ext, gal, tau)
    n_ident = 0
    for img in IMGS:
        dec_p, _, tempos = pipe.processar(img)
        _, _, pontos, _ = det.detectar(img)
        dec_i = []
        for p in pontos:
            e, _ = ext.extrair(alinhar(img, p))
            i1, s1, _, _ = gal.buscar(e)
            dec_i.append((i1 if s1 >= tau else DESCONHECIDO, s1))
        assert [d[0] for d in dec_p] == [d[0] for d in dec_i]
        np.testing.assert_allclose([d[1] for d in dec_p], [d[1] for d in dec_i], atol=1e-5)
        assert tempos["quadro"] >= sum(v for k, v in tempos.items() if k != "quadro") * 0.9
        n_ident += sum(d[0] != DESCONHECIDO for d in dec_p)
    assert n_ident > 0
