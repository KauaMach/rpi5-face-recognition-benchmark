#!/usr/bin/env bash
# Envia ao Pi só o que a medição precisa (arquivos versionados de src, scripts, configs, data, analysis, tests e raiz).
# Não envia results/ (o Pi grava os seus), nem nada fora do Git. Exige árvore limpa e grava o commit em GIT_COMMIT.
# Uso: scripts/sync_pi.sh [--dry-run]
set -euo pipefail
cd "$(dirname "$0")/.."
[ -z "$(git status --porcelain)" ] || { echo "Árvore suja: faça commit antes de sincronizar."; exit 1; }
git rev-parse HEAD > GIT_COMMIT
# Usa configs/ssh_pi5.conf se existir; senão, o Host pi5 do ~/.ssh/config.
SSH_CMD="ssh"
[ -f configs/ssh_pi5.conf ] && SSH_CMD="ssh -F configs/ssh_pi5.conf"
OPCOES=(-a)
[ "${1:-}" = "--dry-run" ] && OPCOES+=(-n -v)
{ git ls-files -z -- src scripts configs data analysis tests docs pyproject.toml requirements-dev.in requirements-dev.txt \
    requirements-pi.in requirements-pi.txt overrides-dev.txt README.md LICENSE; printf 'GIT_COMMIT\0'; } \
  | rsync "${OPCOES[@]}" --from0 --files-from=- -e "$SSH_CMD" ./ pi5:~/tcc/experimentos/
