#!/usr/bin/env bash
# Terceira fila no Pi (29/11/2026, depois do E1): checagens do CelebA e dos INT8 novos (D31, D33, D34) e E2 de detecção.
# Uso (no Pi, em ~/tcc/experimentos):  setsid nohup tools/fila3_pi.sh <data> > ~/fila3.out 2>&1 < /dev/null &
# 1) I5 com os INT8 novos (CelebA); 2) paridade notebook × Pi: embeddings dos 1.000 primeiros recortes do CelebA nas 6
# configurações (inclui o I6); 3) I7 no CelebA; 4) tempo dos INT8 novos por amostra (protocolo do E1); 5) E2 de detecção.
set -uo pipefail
cd "$(dirname "$0")/.."
DATA=${1:-$(date +%Y%m%d)}
PY=$HOME/tcc/.venv/bin/python
F=resultados/FILA3_$DATA
mkdir -p "$F"
passo() { local nome=$1; shift; if "$@" >> "$F/fila.log" 2>&1; then echo "$nome: ok $(date -u +%FT%TZ)" >> "$F/fila.log"; else echo "$nome: FALHOU $(date -u +%FT%TZ)" >> "$F/fila.log"; fi; }
echo "inicio $(date -u +%FT%TZ) commit $(cat GIT_COMMIT)" > "$F/fila.log"
passo I5 "$PY" tools/i5_int8.py --threads 4 --base celeba --json "resultados/I5_pi_celeba_$DATA.json"
for cfg in "mbf ort fp32" "mbf ort int8" "mbf ncnn fp32" "mbf ncnn int8" "edgeface_xs ort fp32" "edgeface_xs ort int8"; do
  set -- $cfg
  passo "paridade $1 $2 $3" "$PY" tools/emb_celeba.py --modelo "$1" --motor "$2" --precisao "$3" --processos 4 --amostra 1000 --dir "$HOME/tcc-dados/emb_celeba_pi"
done
passo I7 "$PY" tools/i7_pontos.py detectar --saida "resultados/I7_pi_celeba_$DATA.csv" --base celeba
passo E1int8 "$PY" -m frpi.bench.e1 --config configs/e1_int8_celeba.yaml --saida "resultados/E1int8celeba_$DATA"
passo E2det "$PY" tools/e2_deteccao.py --n 1000 --csv "resultados/E2det_$DATA.csv"
touch "$F/FIM"
