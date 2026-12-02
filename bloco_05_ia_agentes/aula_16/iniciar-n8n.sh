#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
umask 077
export N8N_USER_FOLDER="$PWD/.instancia"
export N8N_CUSTOM_EXTENSIONS="$PWD/local"
material="$PWD/../../material/aula16-20261202T181501Z-1-001/aula16/exemplos"
export N8N_RESTRICT_FILE_ACCESS_TO="$PWD/documentos;$(realpath "$material/documentos");$PWD/.ensaio"
export N8N_PORT=5687 N8N_RUNNERS_BROKER_PORT=5688 N8N_LISTEN_ADDRESS=127.0.0.1 N8N_HOST=localhost
export GENERIC_TIMEZONE=America/Cuiaba TZ=America/Cuiaba
export N8N_DIAGNOSTICS_ENABLED=false N8N_VERSION_NOTIFICATIONS_ENABLED=false
# A publicação via CLI 2.42.5 usa a versão ativa do workflow.
export N8N_USE_WORKFLOW_PUBLICATION_SERVICE=false
export EXECUTIONS_DATA_PRUNE=true EXECUTIONS_DATA_MAX_AGE=336 DB_TYPE=sqlite
if [[ ! -f .env ]]; then cp .env.example .env; fi
mkdir -p .instancia
exec 9>.instancia/aula.lock
flock -n 9 || { echo 'A instância já está em uso. Abra http://localhost:5687'; exit 1; }
runtime="$HOME/.local/share/n8n-aula14/runtime/node_modules/.bin"
if [[ -x "$runtime/node" ]]; then export PATH="$runtime:$PATH"; fi
if [[ -x "$PWD/.instancia/runtime/node_modules/.bin/node" ]]; then export PATH="$PWD/.instancia/runtime/node_modules/.bin:$PATH"; fi
for pkg in "$PWD"/.instancia/runtime/node_modules/n8n "$HOME"/.npm/_npx/*/node_modules/n8n; do
    if [[ -f "$pkg/package.json" ]] && [[ "$(node -p 'require(process.argv[1]).version' "$pkg/package.json")" == 2.42.5 ]]; then
        export AULA16_N8N="$pkg"
        break
    fi
done
if [[ -z "${AULA16_N8N:-}" || "$(node -p 'process.versions.node.split(".")[0]')" != 24 ]]; then
    npm install --prefix "$PWD/.instancia/runtime" --no-audit --no-fund node@24 n8n@2.42.5
    export AULA16_N8N="$PWD/.instancia/runtime/node_modules/n8n" PATH="$PWD/.instancia/runtime/node_modules/.bin:$PATH"
fi
export NODE_PATH="$(dirname "$AULA16_N8N")"
case "${1:-}" in
  --motor) exec node scripts/motor.cjs ;;
  --preparar|"") node scripts/instalar.cjs ;;
  *) echo 'Uso: ./iniciar-n8n.sh [--preparar | --motor]'; exit 2 ;;
esac
if [[ "${1:-}" == --preparar ]]; then exit 0; fi
echo 'Editor e execuções em http://localhost:5687'
exec node "$AULA16_N8N/bin/n8n" start
