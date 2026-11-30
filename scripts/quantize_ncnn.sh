#!/usr/bin/env bash
# INT8 no NCNN (plano, F4-T3): ncnnoptimize -> ncnn2table (KL) -> ncnn2int8, para YuNet, MBF e SCRFD-500M.
# O EdgeFace-XS não tem versão NCNN (RC1). Calibração: os 500 itens do calib.json (CelebA; D1 = a, D31).
# Uso: scripts/quantize_ncnn.sh [~/tcc-modelos]
set -euo pipefail
cd "$(dirname "$0")/.."
M="${1:-$HOME/tcc-modelos}"
T="$HOME/src/ncnn/build/tools"
D="$HOME/tcc-dados"
mkdir -p "$M/int8/trabalho"
W="$M/int8/trabalho"
# listas de calibração (os 500 itens do calib.json, CelebA, D31), preparadas por scripts/preparar_calib.py:
# recortes 112×112, imagens alinhadas inteiras (YuNet: esticadas para 640×640, como na inferência) e quadros 640×640
# com a imagem no canto (SCRFD, como na inferência)
for l in recortes imagens scrfd640; do cp "$D/calib_celeba/calib_$l.txt" "$W/calib_$l.txt"; done
wc -l "$W"/calib_*.txt
q() {  # nome lista parâmetros...
  local n=$1 lista=$2; shift 2
  "$T/ncnnoptimize" "$M/ncnn/$n.param" "$M/ncnn/$n.bin" "$W/${n}_opt.param" "$W/${n}_opt.bin" 0 > "$W/$n.opt.log" 2>&1
  "$T/quantize/ncnn2table" "$W/${n}_opt.param" "$W/${n}_opt.bin" "$lista" "$W/$n.table" "$@" thread=8 method=kl > "$W/$n.table.log" 2>&1
  "$T/quantize/ncnn2int8" "$W/${n}_opt.param" "$W/${n}_opt.bin" "$M/int8/${n}_int8.param" "$M/int8/${n}_int8.bin" "$W/$n.table" > "$W/$n.int8.log" 2>&1
  echo "$n: int8 ok; camadas Convolution/InnerProduct int8 no .param: $(grep -cE '^(Convolution|ConvolutionDepthWise|InnerProduct)\s.* 8=2' "$M/int8/${n}_int8.param" || true) de $(grep -cE '^(Convolution|ConvolutionDepthWise|InnerProduct)\s' "$M/int8/${n}_int8.param")"
}
q mbf "$W/calib_recortes.txt" "mean=[127.5,127.5,127.5]" "norm=[0.0078431,0.0078431,0.0078431]" "shape=[112,112,3]" "pixel=RGB"
q yunet "$W/calib_imagens.txt" "mean=[0,0,0]" "norm=[1,1,1]" "shape=[640,640,3]" "pixel=BGR"
# SCRFD: com os quadros 640×640 com borda preta (calib_scrfd640, igual à inferência), o KL do ncnn2table quebra a
# regressão das caixas (0,5% de rostos casados no I5); com as imagens esticadas, 100% (F4-T1, D33).
q scrfd500m "$W/calib_imagens.txt" "mean=[127.5,127.5,127.5]" "norm=[0.0078125,0.0078125,0.0078125]" "shape=[640,640,3]" "pixel=RGB"
