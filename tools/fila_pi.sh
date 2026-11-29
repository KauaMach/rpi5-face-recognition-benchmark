#!/usr/bin/env bash
# Fila de medições do F7, rodada NO PI e destacada (plano §0, regra 7: nada mais roda no Pi durante a fila).
# Uso (no Pi, em ~/tcc/experimentos):  setsid nohup tools/fila_pi.sh <data> > ~/fila.out 2>&1 < /dev/null &
# 1) embeddings de todos os recortes com detecção para as 6 configurações de extrator (E2 e E3);
# 2) E1 completo (configs/e1.yaml). Cada passo grava um marcador em resultados/FILA_<data>/ e a fila termina com FIM.
set -uo pipefail
cd "$(dirname "$0")/.."
DATA=${1:-$(date +%Y%m%d)}
PY=$HOME/tcc/.venv/bin/python
F=resultados/FILA_$DATA
mkdir -p "$F"
echo "inicio $(date -u +%FT%TZ) commit $(cat GIT_COMMIT)" > "$F/fila.log"
for cfg in "mbf ort fp32" "mbf ort int8" "mbf ncnn fp32" "mbf ncnn int8" "edgeface_xs ort fp32" "edgeface_xs ort int8"; do
  set -- $cfg
  if "$PY" tools/emb_todas.py --modelo "$1" --motor "$2" --precisao "$3" --threads 4 >> "$F/fila.log" 2>&1; then
    echo "emb $1 $2 $3: ok $(date -u +%FT%TZ)" >> "$F/fila.log"
  else
    echo "emb $1 $2 $3: FALHOU $(date -u +%FT%TZ)" >> "$F/fila.log"
  fi
done
touch "$F/EMB_FIM"
if "$PY" -m frpi.bench.e1 --config configs/e1.yaml --saida "resultados/E1_$DATA" >> "$F/fila.log" 2>&1; then
  echo "E1: ok $(date -u +%FT%TZ)" >> "$F/fila.log"
else
  echo "E1: FALHOU $(date -u +%FT%TZ)" >> "$F/fila.log"
fi
touch "$F/FIM"
