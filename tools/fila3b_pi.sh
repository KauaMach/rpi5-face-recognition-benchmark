#!/usr/bin/env bash
# Fila 3b no Pi (29/11/2026), enquanto o E3 roda no notebook: O1 do SCRFD-500M no NCNN (taxa e tempo; D36) e H5 (tempo).
# Uso (no Pi):  setsid nohup tools/fila3b_pi.sh <data> > ~/fila3b.out 2>&1 < /dev/null &
set -uo pipefail
cd "$(dirname "$0")/.."
DATA=${1:-$(date +%Y%m%d)}
PY=$HOME/tcc/.venv/bin/python
F=resultados/FILA3b_$DATA
mkdir -p "$F"
passo() { local nome=$1; shift; if "$@" >> "$F/fila.log" 2>&1; then echo "$nome: ok $(date -u +%FT%TZ)" >> "$F/fila.log"; else echo "$nome: FALHOU $(date -u +%FT%TZ)" >> "$F/fila.log"; fi; }
echo "inicio $(date -u +%FT%TZ) commit $(cat GIT_COMMIT)" > "$F/fila.log"
passo O1ncnn_taxa "$PY" tools/e2_deteccao.py --so-o1-ncnn --n 1000 --csv "resultados/E2det_o1ncnn_$DATA.csv"
passo O1ncnn_tempo "$PY" -m frpi.bench.e1 --config configs/e1_o1_ncnn.yaml --saida "resultados/E1o1ncnn_$DATA"
passo H5tempo "$PY" tools/h5.py tempo --saida "resultados/H5_$DATA.csv"
touch "$F/FIM"
