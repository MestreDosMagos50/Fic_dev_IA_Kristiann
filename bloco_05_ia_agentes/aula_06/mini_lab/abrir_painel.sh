#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
if [[ ! -x .venv/bin/python ]]; then
  python3 -m venv .venv
fi
if ! .venv/bin/python -c 'import dotenv, pydantic, streamlit' 2>/dev/null; then
  .venv/bin/python -m pip install -r requirements-interface.txt
fi
printf '%s\n' 'Minilab guiado: abra http://127.0.0.1:'"${PORTA_AULA06:-8506}" \
  'A demonstração funciona sem Agno e sem chamadas à API.' \
  'Para encerrar, pressione Ctrl+C neste terminal.'
exec .venv/bin/python -m streamlit run painel.py \
  --server.address 127.0.0.1 --server.port "${PORTA_AULA06:-8506}" \
  --server.headless true \
  --browser.gatherUsageStats false
