#!/usr/bin/env bash
# Fila 3c no Pi (29/11/2026): embeddings completos do CelebA no Pi para as configurações que falharam na paridade
# notebook × Pi (D34): EdgeFace-XS ORT INT8 e MBF NCNN INT8.
set -uo pipefail
cd "$(dirname "$0")/.."
DATA=${1:-$(date +%Y%m%d)}
PY=$HOME/tcc/.venv/bin/python
F=results/FILA3c_$DATA
mkdir -p "$F"
passo() { local nome=$1; shift; if "$@" >> "$F/fila.log" 2>&1; then echo "$nome: ok $(date -u +%FT%TZ)" >> "$F/fila.log"; else echo "$nome: FALHOU $(date -u +%FT%TZ)" >> "$F/fila.log"; fi; }
echo "inicio $(date -u +%FT%TZ) commit $(cat GIT_COMMIT)" > "$F/fila.log"
passo "emb edgeface_xs ort int8" "$PY" scripts/emb_celeba.py --modelo edgeface_xs --motor ort --precisao int8 --processos 4 --dir "$HOME/tcc-dados/emb_celeba_pi_completo"
passo "emb mbf ncnn int8" "$PY" scripts/emb_celeba.py --modelo mbf --motor ncnn --precisao int8 --processos 4 --dir "$HOME/tcc-dados/emb_celeba_pi_completo"
touch "$F/FIM"
