#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
[ -z "$(git status --porcelain)" ] || { echo "Árvore suja: faça commit antes de sincronizar."; exit 1; }
git rev-parse HEAD > GIT_COMMIT
# Usa configs/ssh_pi5.conf se existir (F1-T1); senão, o Host pi5 do ~/.ssh/config.
SSH_CMD="ssh"
[ -f configs/ssh_pi5.conf ] && SSH_CMD="ssh -F configs/ssh_pi5.conf"
rsync -a --delete -e "$SSH_CMD" --exclude .venv --exclude resultados/ --exclude .git/ \
      --exclude configs/caminhos.yaml --exclude configs/ssh_pi5.conf ./ pi5:~/tcc/experimentos/
