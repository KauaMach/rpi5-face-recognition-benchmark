#!/usr/bin/env bash
# Quinta fila no Pi (29/11/2026): E5 (ablação incremental, gerado aqui a partir do E4 e do E5a) e E4i (D30).
# Uso (no Pi, em ~/tcc/experimentos):  setsid nohup tools/fila5_pi.sh <data> > ~/fila5.out 2>&1 < /dev/null &
# Pré-requisitos: resultados/E4_<data> e resultados/E5a_<data> (fila 4), a seleção com o K do O2 e configs/e4i.yaml.
set -uo pipefail
cd "$(dirname "$0")/.."
DATA=${1:-$(date +%Y%m%d)}
PY=$HOME/tcc/.venv/bin/python
F=resultados/FILA5_$DATA
SEL=resultados/selecao_F7T4_$DATA.json
mkdir -p "$F"
passo() { local nome=$1; shift; if "$@" >> "$F/fila.log" 2>&1; then echo "$nome: ok $(date -u +%FT%TZ)" >> "$F/fila.log"; else echo "$nome: FALHOU $(date -u +%FT%TZ)" >> "$F/fila.log"; fi; }
echo "inicio $(date -u +%FT%TZ) commit $(cat GIT_COMMIT)" > "$F/fila.log"
passo gerar_E5 "$PY" tools/gerar_video.py e5 --selecao "$SEL" --e4 "resultados/E4_$DATA" --e5a "resultados/E5a_$DATA" --saida configs/e5.yaml
passo E5 "$PY" -m frpi.bench.e1 --config configs/e5.yaml --saida "resultados/E5_$DATA"
passo E4i "$PY" -m frpi.bench.e1 --config configs/e4i.yaml --saida "resultados/E4i_$DATA"
touch "$F/FIM"
