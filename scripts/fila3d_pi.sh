#!/usr/bin/env bash
# Fila 3d no Pi (29/11/2026): embeddings do E3 no Pi dos INT8 calibrados no LFW reprovados na paridade (D34, D37; sensibilidade).
set -uo pipefail
cd "$(dirname "$0")/.."
DATA=${1:-$(date +%Y%m%d)}
PY=$HOME/tcc/.venv/bin/python
F=results/FILA3d_$DATA
mkdir -p "$F"
exec 9> "$HOME/tcc_fila.lock"
flock -n 9 || { echo "outra fila segura a trava; saindo $(date -u +%FT%TZ)" >> "$F/recusada.log"; exit 1; }
if pgrep -f "^bash scripts/fila[0-9][a-z]*_pi.sh" | grep -vx "$$" | grep -q .; then echo "outra fila rodando; saindo" >> "$F/recusada.log"; exit 1; fi
passo() { local nome=$1; shift; if "$@" >> "$F/fila.log" 2>&1; then echo "$nome: ok $(date -u +%FT%TZ)" >> "$F/fila.log"; else echo "$nome: FALHOU $(date -u +%FT%TZ)" >> "$F/fila.log"; fi; }
echo "inicio $(date -u +%FT%TZ) commit $(cat GIT_COMMIT)" > "$F/fila.log"
for cfg in "edgeface_xs ort int8" "mbf ncnn int8"; do set -- $cfg; passo "emb lfw $1 $2 $3" env FRPI_INT8=lfw_D25 "$PY" scripts/emb_celeba.py --modelo "$1" --motor "$2" --precisao "$3" --processos 4 --dir "$HOME/tcc-dados/emb_celeba_pi_lfw_D25"; done
touch "$F/FIM"
