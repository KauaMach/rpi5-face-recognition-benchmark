#!/usr/bin/env python3
"""Imprime as versões do ambiente e confere o mínimo para rodar o frpi.

Uso:
    python scripts/check_env.py          # texto
    python scripts/check_env.py --json   # JSON (para o manifesto)

Sai com código 1 se faltar um pacote obrigatório ou se o OpenCV não tiver o
cv2.FaceDetectorYN (plano, F0-T3 e F1-T3).
"""
from __future__ import annotations

import argparse
import importlib
import importlib.metadata as md
import json
import platform
import sys

# nome do módulo -> nome da distribuição no PyPI
OBRIGATORIOS = {
    "numpy": "numpy",
    "onnxruntime": "onnxruntime",
    "ncnn": "ncnn",
    "cv2": "opencv-python-headless",
    "psutil": "psutil",
    "yaml": "PyYAML",
}
OPCIONAIS = {
    "onnx": "onnx",
    "pnnx": "pnnx",
    "sklearn": "scikit-learn",
    "pandas": "pandas",
    "scipy": "scipy",
    "statsmodels": "statsmodels",
    "matplotlib": "matplotlib",
    "insightface": "insightface",
    "torch": "torch",
    "torchvision": "torchvision",
    "timm": "timm",
    "qdrant_client": "qdrant-client",
    "pytest": "pytest",
    "frpi": "frpi",
}


def versao(modulo: str, distribuicao: str) -> dict:
    """Importa o módulo e devolve a versão (ou o erro)."""
    try:
        mod = importlib.import_module(modulo)
    except Exception as exc:  # noqa: BLE001 - registrar qualquer falha de importação
        return {"ok": False, "erro": f"{type(exc).__name__}: {exc}"}
    v = getattr(mod, "__version__", None)
    if not isinstance(v, str):
        try:
            v = md.version(distribuicao)
        except md.PackageNotFoundError:
            v = "desconhecida"
    return {"ok": True, "versao": v}


def coletar() -> dict:
    info = {
        "python": sys.version.split()[0],
        "implementacao": platform.python_implementation(),
        "sistema": platform.system(),
        "maquina": platform.machine(),
        "plataforma": platform.platform(),
        "obrigatorios": {m: versao(m, d) for m, d in OBRIGATORIOS.items()},
        "opcionais": {m: versao(m, d) for m, d in OPCIONAIS.items()},
    }
    checagens = {}
    if info["obrigatorios"]["cv2"]["ok"]:
        import cv2

        checagens["cv2.FaceDetectorYN"] = hasattr(cv2, "FaceDetectorYN")
    else:
        checagens["cv2.FaceDetectorYN"] = False
    if info["obrigatorios"]["onnxruntime"]["ok"]:
        import onnxruntime as ort

        checagens["ort.providers"] = ort.get_available_providers()
    info["checagens"] = checagens
    info["ok"] = all(r["ok"] for r in info["obrigatorios"].values()) and checagens["cv2.FaceDetectorYN"]
    return info


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--json", action="store_true", help="saída em JSON")
    args = ap.parse_args()
    info = coletar()
    if args.json:
        print(json.dumps(info, ensure_ascii=False, indent=2))
    else:
        print(f"Python {info['python']} ({info['implementacao']}) — {info['plataforma']}")
        for grupo in ("obrigatorios", "opcionais"):
            print(f"[{grupo}]")
            for nome, r in info[grupo].items():
                print(f"  {nome:14s} {r['versao'] if r['ok'] else 'AUSENTE (' + r['erro'] + ')'}")
        print("[checagens]")
        for nome, valor in info["checagens"].items():
            print(f"  {nome}: {valor}")
        print("RESULTADO:", "ok" if info["ok"] else "FALHOU")
    return 0 if info["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
