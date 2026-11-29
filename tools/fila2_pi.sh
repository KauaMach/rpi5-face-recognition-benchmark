#!/usr/bin/env bash
# Segunda fila do F7/F8 no Pi (depois do E1): taxa de detecção por variante (F7-T2, D3) e E4i (D30).
# Uso (no Pi, em ~/tcc/experimentos):  setsid nohup tools/fila2_pi.sh <data> > ~/fila2.out 2>&1 < /dev/null &
set -uo pipefail
cd "$(dirname "$0")/.."
DATA=${1:-$(date +%Y%m%d)}
PY=$HOME/tcc/.venv/bin/python
F=resultados/FILA2_$DATA
mkdir -p "$F"
echo "inicio $(date -u +%FT%TZ) commit $(cat GIT_COMMIT)" > "$F/fila.log"
"$PY" tools/e2_deteccao.py --n 2000 --csv "resultados/E2det_$DATA.csv" >> "$F/fila.log" 2>&1 && echo "E2det: ok" >> "$F/fila.log" || echo "E2det: FALHOU" >> "$F/fila.log"
"$PY" -m frpi.bench.e1 --config configs/e4i.yaml --saida "resultados/E4i_$DATA" >> "$F/fila.log" 2>&1 && echo "E4i: ok" >> "$F/fila.log" || echo "E4i: FALHOU" >> "$F/fila.log"
touch "$F/FIM"
