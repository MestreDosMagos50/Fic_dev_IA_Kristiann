#!/usr/bin/env bash
set -euo pipefail

pasta_aula14="${XDG_DATA_HOME:-$HOME/.local/share}/n8n-aula14"
porta_aula14="${1:-5680}"

if ! command -v npm >/dev/null 2>&1; then
    printf '%s\n' 'Instale o Node.js com npm para iniciar o n8n.' >&2
    exit 1
fi

mkdir -p -- "$pasta_aula14"
if [[ "$(node -p 'process.versions.node.split(".")[0]')" != 24 ]]; then
    runtime_aula14="$pasta_aula14/runtime"
    bin_aula14="$runtime_aula14/node_modules/.bin"
    if [[ ! -x "$bin_aula14/node" || ! -x "$bin_aula14/npm" ]]; then
        printf '%s\n' 'Preparando Node.js 24 e npm para a Aula 14. O primeiro download pode demorar.'
        npm install --prefix "$runtime_aula14" --no-save --no-package-lock --no-audit --no-fund node@24 npm@11
    fi
    export PATH="$bin_aula14:$PATH"
fi

printf 'Iniciando n8n 2.42.5 com Node %s. Quando o editor estiver pronto, abra http://localhost:%s no navegador.\n' "$(node --version)" "$porta_aula14"
printf '%s\n' 'Mantenha este terminal aberto enquanto usar o editor.'

export N8N_USER_FOLDER="$pasta_aula14"
export N8N_INSTANCE_OWNER_MANAGED_BY_ENV=false
export DB_TYPE=sqlite
export DB_SQLITE_DATABASE=database.sqlite
export N8N_LISTEN_ADDRESS=127.0.0.1
export N8N_PORT="$porta_aula14"
export N8N_RUNNERS_BROKER_PORT="${N8N_RUNNERS_BROKER_PORT:-5682}"
exec npm exec --yes --package=n8n@2.42.5 -- n8n start
