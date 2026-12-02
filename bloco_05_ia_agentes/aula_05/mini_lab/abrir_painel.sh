#!/usr/bin/env bash
set -euo pipefail
PASTA_LAB="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
exec python3 "$PASTA_LAB/interface/servidor.py" "$@"
