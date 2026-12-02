#!/usr/bin/env bash
set -euo pipefail
AULA_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
export PATH="$AULA_DIR/.tools/bin:$PATH"
cd "$AULA_DIR/mini_lab"
uv run --with openpyxl python3 scripts/consolidar_frequencia.py "${1:-2026-09}"
uv run python3 scripts/gerar_oficios.py "${1:-2026-09}" --numero-inicial "${2:-101}"
if [[ -f scripts/verificar_resultados.py ]]; then
    uv run python3 scripts/verificar_resultados.py "${1:-2026-09}"
fi
