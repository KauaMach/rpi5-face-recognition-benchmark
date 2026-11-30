#!/usr/bin/env python3
"""F4-T1 (D31): compara a estrutura dos INT8 calibrados no CelebA com os do LFW (D25, arquivados).

Uso: python scripts/comparar_int8.py [--novo ~/tcc-modelos/int8] [--antigo ~/tcc-modelos/int8_lfw_D25] [--json saída]
ONNX: sequência de operadores, nomes e formas dos inicializadores e tipos (só os valores de escala e ponto zero
podem mudar). NCNN: o .param precisa ser idêntico (as escalas ficam no .bin). Se a estrutura é a mesma, o custo de
inferência é o mesmo, e o tempo do E1 medido com os INT8 do LFW vale para os do CelebA (conferido no Pi por amostra).
"""
import argparse
import json
from pathlib import Path

import numpy as np
import onnx
from onnx import numpy_helper

ap = argparse.ArgumentParser()
ap.add_argument("--novo", type=Path, default=Path("~/tcc-modelos/int8"))
ap.add_argument("--antigo", type=Path, default=Path("~/tcc-modelos/int8_lfw_D25"))
ap.add_argument("--json")
a = ap.parse_args()
novo, antigo = a.novo.expanduser(), a.antigo.expanduser()
res = {}
for p in sorted(novo.glob("*_int8_*.onnx")):
    m1, m0 = onnx.load(str(p)), onnx.load(str(antigo / p.name))
    ops1 = [n.op_type for n in m1.graph.node]; ops0 = [n.op_type for n in m0.graph.node]
    i1 = {t.name: (tuple(t.dims), t.data_type) for t in m1.graph.initializer}
    i0 = {t.name: (tuple(t.dims), t.data_type) for t in m0.graph.initializer}
    dif = [t.name for t in m1.graph.initializer if t.name in i0
           and not np.array_equal(numpy_helper.to_array(t), numpy_helper.to_array(next(u for u in m0.graph.initializer if u.name == t.name)))]
    r = {"mesmos_operadores": ops1 == ops0, "n_nos": len(ops1), "mesmos_inicializadores": i1 == i0,
         "inicializadores_com_valor_diferente": len(dif), "n_inicializadores": len(i1)}
    res[p.name] = r; print(p.name, r)
for p in sorted(novo.glob("*_int8.param")):
    igual = p.read_text() == (antigo / p.name).read_text()
    b1, b0 = (novo / p.with_suffix(".bin").name).read_bytes(), (antigo / p.with_suffix(".bin").name).read_bytes()
    r = {"param_identico": igual, "bin_mesmo_tamanho": len(b1) == len(b0), "bin_identico": b1 == b0}
    res[p.name] = r; print(p.name, r)
ok = all((v.get("mesmos_operadores", True) and v.get("mesmos_inicializadores", True) and v.get("param_identico", True)
          and v.get("bin_mesmo_tamanho", True)) for v in res.values())
res["estrutura_identica"] = ok
print("ESTRUTURA:", "idêntica (só escalas mudam)" if ok else "DIFERENTE")
if a.json:
    Path(a.json).write_text(json.dumps(res, ensure_ascii=False, indent=1))
