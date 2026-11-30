#!/usr/bin/env python3
"""Lista entradas, saídas, formas, opset e IR de modelos ONNX e roda o onnx.checker (plano, F3-T3).

Uso: python scripts/inspect_onnx.py modelo1.onnx [modelo2.onnx ...]
"""
import sys

import onnx


def forma(v):
    return [d.dim_param or d.dim_value for d in v.type.tensor_type.shape.dim]


for caminho in sys.argv[1:]:
    m = onnx.load(caminho)
    try:
        onnx.checker.check_model(m)
        chk = "ok"
    except Exception as e:  # noqa: BLE001
        chk = f"FALHOU: {e}"
    opset = ",".join(f"{o.domain or 'ai.onnx'}:{o.version}" for o in m.opset_import)
    inic = {i.name for i in m.graph.initializer}
    entradas = [(i.name, forma(i)) for i in m.graph.input if i.name not in inic]
    print(f"== {caminho}\n  IR {m.ir_version}; opset {opset}; checker: {chk}")
    for n, f in entradas:
        print(f"  entrada {n}: {f}")
    for o in m.graph.output:
        print(f"  saída   {o.name}: {forma(o)}")
