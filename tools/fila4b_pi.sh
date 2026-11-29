#!/usr/bin/env bash
# Fila 4b no Pi (29/11/2026): E4 → E5a (O3) → E5 (ablação) → E4i → embeddings do E3 no Pi das configurações que
# falharam na paridade (D34: EdgeFace-XS ORT INT8 e MBF NCNN INT8). Espera a fila 4a terminar. Nada mais roda no Pi.
set -uo pipefail
cd "$(dirname "$0")/.."
DATA=${1:-$(date +%Y%m%d)}
PY=$HOME/tcc/.venv/bin/python
F=resultados/FILA4b_$DATA
SEL=resultados/selecao_F7T4_$DATA.json
mkdir -p "$F"
while [ ! -f "resultados/FILA4a_$DATA/FIM" ]; do sleep 20; done
passo() { local nome=$1; shift; if "$@" >> "$F/fila.log" 2>&1; then echo "$nome: ok $(date -u +%FT%TZ)" >> "$F/fila.log"; else echo "$nome: FALHOU $(date -u +%FT%TZ)" >> "$F/fila.log"; fi; }
echo "inicio $(date -u +%FT%TZ) commit $(cat GIT_COMMIT)" > "$F/fila.log"
passo E4 "$PY" -m frpi.bench.e1 --config configs/e4.yaml --saida "resultados/E4_$DATA"
passo gerar_E5a "$PY" tools/gerar_video.py e5a_o3 --selecao "$SEL" --e4 "resultados/E4_$DATA" --saida configs/e5a_o3.yaml
passo E5a "$PY" -m frpi.bench.e1 --config configs/e5a_o3.yaml --saida "resultados/E5a_$DATA"
passo gerar_E5 "$PY" tools/gerar_video.py e5 --selecao "$SEL" --e4 "resultados/E4_$DATA" --e5a "resultados/E5a_$DATA" --saida configs/e5.yaml
passo E5 "$PY" -m frpi.bench.e1 --config configs/e5.yaml --saida "resultados/E5_$DATA"
passo E4i "$PY" -m frpi.bench.e1 --config configs/e4i.yaml --saida "resultados/E4i_$DATA"
for cfg in "edgeface_xs ort int8" "mbf ncnn int8"; do
  set -- $cfg
  passo "E3pi $1 $2 $3" "$PY" tools/emb_celeba.py --modelo "$1" --motor "$2" --precisao "$3" --processos 4 --dir "$HOME/tcc-dados/emb_celeba_pi_completo"
done
touch "$F/FIM"
