#!/usr/bin/env bash
set -euo pipefail
AULA_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
cd "$AULA_DIR/mini_lab"
if [[ ! -x .venv/bin/python ]]; then
    echo 'Crie .venv e instale requirements.txt conforme o README.' >&2
    exit 1
fi
.venv/bin/python -m unittest discover -s testes -v
timeout --kill-after=3s 30s .venv/bin/python -u exemplo01.py
