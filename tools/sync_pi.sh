#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
[ -z "$(git status --porcelain)" ] || { echo "Árvore suja: faça commit antes de sincronizar."; exit 1; }
git rev-parse HEAD > GIT_COMMIT
rsync -a --delete --exclude .venv --exclude resultados/ --exclude .git/ \
      --exclude configs/caminhos.yaml ./ pi5:~/tcc/experimentos/
