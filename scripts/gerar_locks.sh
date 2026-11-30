#!/usr/bin/env bash
# Regenera os locks de dependências a partir dos requirements-*.in (D21).
# Uso: scripts/gerar_locks.sh   (exige o uv; UV=/caminho/do/uv para outro binário)
set -euo pipefail
cd "$(dirname "$0")/.."
UV=${UV:-uv}

# Notebook (x86-64). PyTorch do índice de CPU; o override tira o opencv-python declarado pelo insightface.
"$UV" pip compile --only-binary :all: requirements-dev.in --override overrides-dev.txt \
    --python-version 3.13 --python-platform x86_64-manylinux_2_28 \
    --index-url https://pypi.org/simple --extra-index-url https://download.pytorch.org/whl/cpu \
    --index-strategy unsafe-best-match --emit-index-url -o requirements-dev.txt

# Raspberry Pi 5 (aarch64, Debian 13).
"$UV" pip compile --only-binary :all: requirements-pi.in --python-version 3.13 \
    --python-platform aarch64-manylinux_2_28 -o requirements-pi.txt
