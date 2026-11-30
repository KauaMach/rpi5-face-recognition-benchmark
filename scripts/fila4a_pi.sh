#!/usr/bin/env bash
# Fila 4a no Pi (29/11/2026): galerias do vídeo dos extratores FP32 (MBF e EdgeFace-XS, ORT) e I9. Não depende da seleção.
set -uo pipefail
cd "$(dirname "$0")/.."
DATA=${1:-$(date +%Y%m%d)}
PY=$HOME/tcc/.venv/bin/python
F=resultados/FILA4a_$DATA
mkdir -p "$F"
passo() { local nome=$1; shift; if "$@" >> "$F/fila.log" 2>&1; then echo "$nome: ok $(date -u +%FT%TZ)" >> "$F/fila.log"; else echo "$nome: FALHOU $(date -u +%FT%TZ)" >> "$F/fila.log"; fi; }
echo "inicio $(date -u +%FT%TZ) commit $(cat GIT_COMMIT)" > "$F/fila.log"
passo "galeria mbf ort fp32" "$PY" tools/galeria_video.py --modelo mbf --motor ort --precisao fp32
passo "galeria edgeface_xs ort fp32" "$PY" tools/galeria_video.py --modelo edgeface_xs --motor ort --precisao fp32
passo I9run "$PY" -m frpi.bench.e1 --config configs/i9.yaml --saida "resultados/I9_$DATA"
passo I9 "$PY" tools/i9.py "resultados/I9_$DATA"
touch "$F/FIM"
