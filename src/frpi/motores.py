"""Motores de inferência: ONNX Runtime e NCNN, com as opções do plano (F3-T5, F3-T8; §3.4).

As duas classes têm a mesma interface: `saidas = rede.rodar(x)` com x em NCHW float32 (lote 1 no NCNN),
devolvendo a lista de saídas na ordem do modelo ONNX original.
"""
from __future__ import annotations

import numpy as np


class RedeORT:
    """ONNX Runtime na CPU: intra-op = n, inter-op = 1, sequencial, otimização total (plano, F3-T5)."""

    def __init__(self, caminho: str, threads: int, spinning: int = 1):
        import onnxruntime as ort

        so = ort.SessionOptions()
        so.intra_op_num_threads = threads
        so.inter_op_num_threads = 1
        so.execution_mode = ort.ExecutionMode.ORT_SEQUENTIAL
        so.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
        so.add_session_config_entry("session.intra_op.allow_spinning", str(spinning))
        self.sess = ort.InferenceSession(caminho, so, providers=["CPUExecutionProvider"])
        self.entrada = self.sess.get_inputs()[0].name
        self.nomes_saida = [o.name for o in self.sess.get_outputs()]
        self.forma_entrada = self.sess.get_inputs()[0].shape

    def rodar(self, x: np.ndarray) -> list[np.ndarray]:
        return self.sess.run(self.nomes_saida, {self.entrada: x})


class RedeNCNN:
    """NCNN na CPU, sem Vulkan e sem FP16 (FP32 real); INT8 liga `use_int8_inference` (plano, F3-T8)."""

    def __init__(self, param: str, binario: str, threads: int, int8: bool = False,
                 entrada: str = "in0", n_saidas: int = 1, nomes_saida: list[str] | None = None):
        import ncnn

        self.ncnn = ncnn
        self.net = ncnn.Net()
        o = self.net.opt
        o.num_threads = threads
        o.use_vulkan_compute = False
        o.use_fp16_storage = False
        o.use_fp16_arithmetic = False
        o.use_fp16_packed = False
        o.use_int8_inference = bool(int8)
        if self.net.load_param(param) != 0 or self.net.load_model(binario) != 0:
            raise RuntimeError(f"falha ao carregar {param} / {binario}")
        self.entrada = entrada
        self.nomes_saida = nomes_saida or [f"out{i}" for i in range(n_saidas)]

    def rodar(self, x: np.ndarray) -> list[np.ndarray]:
        ex = self.net.create_extractor()
        ex.input(self.entrada, self.ncnn.Mat(np.ascontiguousarray(x[0], dtype=np.float32)))
        saidas = []
        for nome in self.nomes_saida:
            ret, m = ex.extract(nome)
            if ret != 0:
                raise RuntimeError(f"NCNN: falha ao extrair {nome} (código {ret})")
            saidas.append(np.array(m)[None])
        return saidas
