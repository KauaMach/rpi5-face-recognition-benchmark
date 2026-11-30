#!/usr/bin/env bash
# Sequências de telemetria do F1, rodadas NO PI (plano v2.0, F1-T4, F1-T5 e F1-T6).
# Uso (no Pi, a partir de ~/tcc/experimentos):
#   scripts/pi_f1_telemetria.sh t4   # 60 s ocioso + 60 s de stress-ng --cpu 4 (sysmon e seu custo de CPU)
#   scripts/pi_f1_telemetria.sh t5   # stress-ng --cpu 4 por 600 s, com sysmon (checagem térmica e elétrica)
#   scripts/pi_f1_telemetria.sh t6   # 30 s ocioso, 30 s de stress-ng, 30 s ocioso, com marcadores (I10)
# Grava em results/F1<modo>_<data>/ e cria o arquivo FIM ao terminar. Nada mais deve rodar no Pi durante a execução.
set -euo pipefail
cd "$(dirname "$0")/.."
MODO=${1:?uso: $0 t4|t5|t6}
PY=${PY:-$HOME/tcc/.venv/bin/python}
DIR="results/F1${MODO^^}_$(date +%Y%m%d_%H%M%S)"
mkdir -p "$DIR"
marca() { echo "$1,$(date +%s%N),$(python3 -c 'import time; print(time.monotonic_ns())')" >> "$DIR/marcadores.csv"; }
echo "evento,epoch_ns,mono_ns" > "$DIR/marcadores.csv"

{
  echo "inicio_utc=$(date -u +%FT%T.%3NZ)"
  echo "throttled_antes=$(vcgencmd get_throttled)"
  echo "temp_antes=$(vcgencmd measure_temp)"
  echo "ext5v_antes=$(vcgencmd pmic_read_adc EXT5V_V | tr -s ' ')"
  echo "governador=$(cat /sys/devices/system/cpu/cpufreq/policy*/scaling_governor | sort -u | paste -sd,)"
  echo "git_commit=$(cat GIT_COMMIT 2>/dev/null || echo ausente)"
} > "$DIR/condicoes.txt"

"$PY" -m frpi.telemetry.sysmon --saida "$DIR/sysmon.csv" &
SYSMON=$!
sleep 2
marca inicio

case "$MODO" in
  t4) sleep 60; marca carga_inicio; stress-ng --cpu 4 --timeout 60 --metrics-brief > "$DIR/stress.txt" 2>&1; marca carga_fim ;;
  t5) marca carga_inicio; stress-ng --cpu 4 --timeout 600 --metrics-brief > "$DIR/stress.txt" 2>&1; marca carga_fim ;;
  t6) sleep 30; marca carga_inicio; stress-ng --cpu 4 --timeout 30 --metrics-brief > "$DIR/stress.txt" 2>&1; marca carga_fim; sleep 30 ;;
  *) echo "modo desconhecido: $MODO"; kill "$SYSMON"; exit 2 ;;
esac

marca fim
sleep 1
kill -TERM "$SYSMON"; wait "$SYSMON" || true
{
  echo "fim_utc=$(date -u +%FT%T.%3NZ)"
  echo "throttled_depois=$(vcgencmd get_throttled)"
  echo "temp_depois=$(vcgencmd measure_temp)"
  echo "ext5v_depois=$(vcgencmd pmic_read_adc EXT5V_V | tr -s ' ')"
} >> "$DIR/condicoes.txt"
touch "$DIR/FIM"
echo "$DIR"
