#!/usr/bin/env bash
# Converte os modelos para NCNN FP32 com o pnnx (plano, F3-T8; §3.4, item 2: fp16=0).
# Uso: scripts/convert_ncnn.sh [~/tcc-modelos]   (pnnx do venv do projeto)
# Os ONNX originais têm IR ≤ 8 (≤ 13), então o ir_down do plano não é necessário. O EdgeFace entra pelo TorchScript.
set -euo pipefail
cd "$(dirname "$0")/.."
PNNX="$PWD/.venv/bin/pnnx"
M="${1:-$HOME/tcc-modelos}"
mkdir -p "$M/ncnn/trabalho"
cd "$M/ncnn/trabalho"
conv() {  # nome entrada argumentos...
  local nome=$1 entrada=$2; shift 2
  if "$PNNX" "$entrada" "$@" fp16=0 "ncnnparam=../$nome.param" "ncnnbin=../$nome.bin" > "$nome.log" 2>&1; then
    echo "$nome: ok ($(stat -c %s "../$nome.bin") bytes)"
  else
    echo "$nome: FALHOU (ver $M/ncnn/trabalho/$nome.log)"; tail -5 "$nome.log"
  fi
}
conv yunet "$M/orig/face_detection_yunet_2023mar.onnx" "inputshape=[1,3,640,640]"
conv mbf "$M/orig/buffalo_sc/w600k_mbf.onnx" "inputshape=[1,3,112,112]"
# EdgeFace-XS: não converte (RC1). Pelo TorchScript sobra torch.unbind; pelo ONNX, normalize 3D sem suporte
# (embeddings errados, cosseno médio 0,086 no I4). Fica só no ONNX Runtime (F3-T8).
# SCRFD-500M com forma estática 640×640: com inputshape2 sobra pnnx.Expression, que o NCNN não carrega (RC16).
conv scrfd500m "$M/orig/buffalo_sc/det_500m.onnx" "inputshape=[1,3,640,640]"
