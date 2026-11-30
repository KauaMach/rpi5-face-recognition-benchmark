#!/usr/bin/env bash
# Executa um comando no Pi: scripts/pi.sh 'comando'  (equivale ao "ssh pi5 '...'" do plano).
# Usa configs/ssh_pi5.conf se existir; senão, o Host pi5 do ~/.ssh/config.
set -euo pipefail
cd "$(dirname "$0")/.."
if [ -f configs/ssh_pi5.conf ]; then
    exec ssh -F configs/ssh_pi5.conf pi5 "$@"
fi
exec ssh pi5 "$@"
