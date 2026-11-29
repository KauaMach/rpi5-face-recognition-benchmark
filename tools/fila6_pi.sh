#!/usr/bin/env bash
# Fila 6 no Pi (29/11/2026, à noite): E6 com a ventoinha padrão (D39), 3 × 30 min, partida pelo platô ocioso (D38).
set -uo pipefail
cd "$(dirname "$0")/.."
DATA=${1:-$(date +%Y%m%d)}
PY=$HOME/tcc/.venv/bin/python
F=resultados/FILA6_$DATA
mkdir -p "$F"
exec 9> "$HOME/tcc_fila.lock"
flock -n 9 || { echo "outra fila segura a trava; saindo $(date -u +%FT%TZ)" >> "$F/recusada.log"; exit 1; }
if pgrep -f "^bash tools/fila[0-9][a-z]*_pi.sh" | grep -vx "$$" | grep -q .; then echo "outra fila rodando; saindo" >> "$F/recusada.log"; exit 1; fi
passo() { local nome=$1; shift; if "$@" >> "$F/fila.log" 2>&1; then echo "$nome: ok $(date -u +%FT%TZ)" >> "$F/fila.log"; else echo "$nome: FALHOU $(date -u +%FT%TZ)" >> "$F/fila.log"; fi; }
echo "inicio $(date -u +%FT%TZ) commit $(cat GIT_COMMIT)" > "$F/fila.log"
passo E6 "$PY" -m frpi.bench.e1 --config configs/e6.yaml --saida "resultados/E6_$DATA"
touch "$F/FIM"
