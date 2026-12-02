#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"

if [[ "${1:-}" == "--experimento" ]]; then
  shift
  exec python3 registrar_experimento.py "$@"
fi
if [[ $# -gt 0 ]]; then
  printf '%s\n' 'Uso: bash executar.sh [--experimento [--limite SEGUNDOS]]' >&2
  exit 2
fi

python3 -m unittest discover -s testes -v
python3 validar_resultados.py
printf '%s\n' 'Conferências locais concluídas. Para executar as rodadas com API: bash executar.sh --experimento'
