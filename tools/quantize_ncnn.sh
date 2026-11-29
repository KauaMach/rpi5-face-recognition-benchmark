#!/usr/bin/env bash
# INT8 no NCNN (plano, F4-T3): ncnnoptimize -> ncnn2table (KL) -> ncnn2int8, para YuNet, MBF e SCRFD-500M.
# O EdgeFace-XS não tem versão NCNN (RC1). Calibração: os 500 itens do calib.json (D1/D25).
# Uso: tools/quantize_ncnn.sh [~/tcc-modelos]
set -euo pipefail
cd "$(dirname "$0")/.."
M="${1:-$HOME/tcc-modelos}"
T="$HOME/src/ncnn/build/tools"
D="$HOME/tcc-dados"
mkdir -p "$M/int8/trabalho"
W="$M/int8/trabalho"
# listas de calibração (mesmos itens do calib.json): recortes 112×112 e imagens inteiras do LFW
.venv/bin/python - "$D" "$W" <<'EOF'
import json, sys
from pathlib import Path
d, w = Path(sys.argv[1]), Path(sys.argv[2])
arqs = json.loads(Path("configs/splits/calib.json").read_text())["arquivos"]
rec = [d / "recortes" / "lfw" / Path(a).with_suffix(".png") for a in arqs]
rec = [str(p) for p in rec if p.exists()]
(w / "calib_recortes.txt").write_text("\n".join(rec) + "\n")
(w / "calib_imagens.txt").write_text("\n".join(str(d / "lfw_sk" / "lfw_home" / a) for a in arqs) + "\n")
print(f"listas: {len(rec)} recortes, {len(arqs)} imagens")
EOF
q() {  # nome lista parâmetros...
  local n=$1 lista=$2; shift 2
  "$T/ncnnoptimize" "$M/ncnn/$n.param" "$M/ncnn/$n.bin" "$W/${n}_opt.param" "$W/${n}_opt.bin" 0 > "$W/$n.opt.log" 2>&1
  "$T/quantize/ncnn2table" "$W/${n}_opt.param" "$W/${n}_opt.bin" "$lista" "$W/$n.table" "$@" thread=8 method=kl > "$W/$n.table.log" 2>&1
  "$T/quantize/ncnn2int8" "$W/${n}_opt.param" "$W/${n}_opt.bin" "$M/int8/${n}_int8.param" "$M/int8/${n}_int8.bin" "$W/$n.table" > "$W/$n.int8.log" 2>&1
  echo "$n: int8 ok; camadas Convolution/InnerProduct int8 no .param: $(grep -cE '^(Convolution|ConvolutionDepthWise|InnerProduct)\s.* 8=2' "$M/int8/${n}_int8.param" || true) de $(grep -cE '^(Convolution|ConvolutionDepthWise|InnerProduct)\s' "$M/int8/${n}_int8.param")"
}
q mbf "$W/calib_recortes.txt" "mean=[127.5,127.5,127.5]" "norm=[0.0078431,0.0078431,0.0078431]" "shape=[112,112,3]" "pixel=RGB"
q yunet "$W/calib_imagens.txt" "mean=[0,0,0]" "norm=[1,1,1]" "shape=[640,640,3]" "pixel=BGR"
q scrfd500m "$W/calib_imagens.txt" "mean=[127.5,127.5,127.5]" "norm=[0.0078125,0.0078125,0.0078125]" "shape=[640,640,3]" "pixel=RGB"
