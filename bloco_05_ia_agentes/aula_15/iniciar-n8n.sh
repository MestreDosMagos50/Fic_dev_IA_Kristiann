#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
export AULA15_DIR="$PWD"
export N8N_USER_FOLDER="$PWD/.instancia/editor"
export N8N_RESTRICT_FILE_ACCESS_TO="$PWD/.arquivos"
export N8N_PORT=5685 N8N_RUNNERS_BROKER_PORT=5686 N8N_LISTEN_ADDRESS=127.0.0.1
export N8N_HOST=localhost GENERIC_TIMEZONE=America/Cuiaba TZ=America/Cuiaba
export N8N_DIAGNOSTICS_ENABLED=false N8N_VERSION_NOTIFICATIONS_ENABLED=false
export EXECUTIONS_DATA_PRUNE=true EXECUTIONS_DATA_MAX_AGE=336
export N8N_CONCURRENCY_PRODUCTION_LIMIT=1
export DB_TYPE=sqlite DB_SQLITE_DATABASE=database.sqlite
umask 077
mkdir -p .instancia
exec 9>.instancia/inicializacao.lock
if ! flock -n 9; then
    echo "A instância da aula já está em uso. Acesse http://localhost:5685. Para reconfigurar, encerre o iniciador no outro terminal." >&2
    exit 1
fi
if [[ ! -f .env ]]; then cp .env.example .env; fi
runtime_aula="${XDG_DATA_HOME:-$HOME/.local/share}/n8n-aula14/runtime/node_modules/.bin"
if [[ -x "$runtime_aula/node" ]]; then export PATH="$runtime_aula:$PATH"; fi
if [[ "$(node -p 'process.versions.node.split(".")[0]')" != 24 ]]; then
    npm install --prefix "$N8N_USER_FOLDER/runtime" --no-save --no-audit --no-fund node@24 npm@11
    export PATH="$N8N_USER_FOLDER/runtime/node_modules/.bin:$PATH"
fi
for pkg in "$N8N_USER_FOLDER/runtime/node_modules/n8n" "$HOME"/.npm/_npx/*/node_modules/n8n; do
    if [[ -f "$pkg/package.json" && "$(node -p 'require(process.argv[1]).version' "$pkg/package.json")" == 2.42.5 ]]; then
        export AULA15_N8N="$pkg"
        break
    fi
done
if [[ -z "${AULA15_N8N:-}" ]]; then
    npm install --prefix "$N8N_USER_FOLDER/runtime" --no-save --no-audit --no-fund node@24 npm@11 n8n@2.42.5
    export AULA15_N8N="$N8N_USER_FOLDER/runtime/node_modules/n8n"
fi
case "${1:-}" in
    --preparar|--configurar-ia|"") ;;
    *) echo "Uso: ./iniciar-n8n.sh [--preparar | --configurar-ia]" >&2; exit 2;;
esac
node scripts/configurar.cjs "${1:-}"
if [[ "${1:-}" == --preparar ]]; then exit 0; fi
echo "Abra http://localhost:5685 no navegador. Mantenha este terminal aberto."
exec node "$AULA15_N8N/bin/n8n" start
