#!/usr/bin/env bash
# Fila 4b no Pi (29/11/2026): E4 → E5a (O3) → E5 (ablação) → E4i. Espera as filas 4a e 3c (E3 no Pi, D34) terminarem. Nada mais roda no Pi.
set -uo pipefail
cd "$(dirname "$0")/.."
DATA=${1:-$(date +%Y%m%d)}
PY=$HOME/tcc/.venv/bin/python
F=resultados/FILA4b_$DATA
SEL=resultados/selecao_F7T4_$DATA.json
mkdir -p "$F"
# Trava global: uma fila por vez no Pi (pedido do autor, 29/11/2026). Outra fila com a trava → sai sem rodar.
exec 9> "$HOME/tcc_fila.lock"
flock -n 9 || { echo "outra fila segura a trava $HOME/tcc_fila.lock; saindo $(date -u +%FT%TZ)" >> "$F/recusada.log"; exit 1; }
if pgrep -f "^bash tools/fila[0-9][a-z]*_pi.sh" | grep -vx "$$" | grep -q .; then echo "outra fila rodando; saindo" >> "$F/recusada.log"; exit 1; fi
while [ ! -f "resultados/FILA4a_$DATA/FIM" ] || { [ -d "resultados/FILA3c_$DATA" ] && [ ! -f "resultados/FILA3c_$DATA/FIM" ]; }; do sleep 20; done
passo() { local nome=$1; shift; if "$@" >> "$F/fila.log" 2>&1; then echo "$nome: ok $(date -u +%FT%TZ)" >> "$F/fila.log"; else echo "$nome: FALHOU $(date -u +%FT%TZ)" >> "$F/fila.log"; fi; }
echo "inicio $(date -u +%FT%TZ) commit $(cat GIT_COMMIT)" > "$F/fila.log"
passo E4 "$PY" -m frpi.bench.e1 --config configs/e4.yaml --saida "resultados/E4_$DATA"
passo gerar_E5a "$PY" tools/gerar_video.py e5a_o3 --selecao "$SEL" --e4 "resultados/E4_$DATA" --saida configs/e5a_o3.yaml
passo E5a "$PY" -m frpi.bench.e1 --config configs/e5a_o3.yaml --saida "resultados/E5a_$DATA"
passo gerar_E5 "$PY" tools/gerar_video.py e5 --selecao "$SEL" --e4 "resultados/E4_$DATA" --e5a "resultados/E5a_$DATA" --saida configs/e5.yaml
passo E5 "$PY" -m frpi.bench.e1 --config configs/e5.yaml --saida "resultados/E5_$DATA"
passo E4i "$PY" -m frpi.bench.e1 --config configs/e4i.yaml --saida "resultados/E4i_$DATA"
touch "$F/FIM"
