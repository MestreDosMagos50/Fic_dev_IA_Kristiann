#!/usr/bin/env bash
set -euo pipefail
PASTA_AULA07="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
python3 "$PASTA_AULA07/interface/exportar.py"
printf '\nAbra este arquivo no navegador:\n%s\n\n' "$PASTA_AULA07/interface/index.html"
if [[ "${1:-}" != "--sem-abrir" ]]; then
  python3 - "$PASTA_AULA07/interface/index.html" <<'PY'
import sys
import webbrowser
from pathlib import Path
if not webbrowser.open(Path(sys.argv[1]).as_uri()):
    print('Abra manualmente o arquivo index.html indicado acima.')
PY
fi
