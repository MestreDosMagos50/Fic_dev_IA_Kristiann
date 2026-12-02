#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
for interpretador in python3 .instancia/bateria/bin/python ../aula_10/aula_11/mini_lab/.venv/bin/python; do
  if "$interpretador" -c 'import httpx,dotenv' >/dev/null 2>&1; then exec "$interpretador" -u scripts/bateria.py; fi
done
python3 -m venv .instancia/bateria
.instancia/bateria/bin/python -m pip install httpx python-dotenv
exec .instancia/bateria/bin/python -u scripts/bateria.py
