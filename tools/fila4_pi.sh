#!/usr/bin/env bash
# Quarta fila no Pi (29/11/2026): galerias do vídeo, I9, E4 e E5a (O3). A quinta (fila5_pi.sh) faz o E5 e o E4i. Nada mais roda no Pi durante a fila (regra 8).
# Uso (no Pi, em ~/tcc/experimentos):  setsid nohup tools/fila4_pi.sh <data> > ~/fila4.out 2>&1 < /dev/null &
# Pré-requisitos (gerados no notebook e versionados): resultados/selecao_F7T4_<data>.json, configs/e4.yaml,
# configs/i9.yaml. O E5a (O3) é gerado aqui, por script, a partir do E4 (gerar_video.py).
set -uo pipefail
cd "$(dirname "$0")/.."
DATA=${1:-$(date +%Y%m%d)}
PY=$HOME/tcc/.venv/bin/python
F=resultados/FILA4_$DATA
SEL=resultados/selecao_F7T4_$DATA.json
mkdir -p "$F"
passo() { local nome=$1; shift; if "$@" >> "$F/fila.log" 2>&1; then echo "$nome: ok $(date -u +%FT%TZ)" >> "$F/fila.log"; else echo "$nome: FALHOU $(date -u +%FT%TZ)" >> "$F/fila.log"; fi; }
echo "inicio $(date -u +%FT%TZ) commit $(cat GIT_COMMIT)" > "$F/fila.log"
for c in $("$PY" -c "import json;print(' '.join(sorted({e['extrator']+':'+e['motor_ext']+':'+e['prec_ext'] for e in json.load(open('$SEL'))['e4']})))"); do
  IFS=: read -r m mo pr <<< "$c"
  passo "galeria $m $mo $pr" "$PY" tools/galeria_video.py --modelo "$m" --motor "$mo" --precisao "$pr"
done
passo I9run "$PY" -m frpi.bench.e1 --config configs/i9.yaml --saida "resultados/I9_$DATA"
passo I9 "$PY" tools/i9.py "resultados/I9_$DATA"
passo E4 "$PY" -m frpi.bench.e1 --config configs/e4.yaml --saida "resultados/E4_$DATA"
passo gerar_E5a "$PY" tools/gerar_video.py e5a_o3 --selecao "$SEL" --e4 "resultados/E4_$DATA" --saida configs/e5a_o3.yaml
passo E5a "$PY" -m frpi.bench.e1 --config configs/e5a_o3.yaml --saida "resultados/E5a_$DATA"
touch "$F/FIM"
