#!/usr/bin/env python3
"""Executa o OpenCode local, carregando a chave da aula 02 apenas em memória."""
import os
from pathlib import Path
import re
import subprocess
import sys

AULA = Path(__file__).resolve().parent
LAB = AULA / "mini_lab"
BINARIO = AULA.parent / ".tools/node_modules/.bin/opencode"


def ambiente(usar_api=False):
    env = os.environ.copy()
    env["PWD"] = str(LAB)
    env["OPENCODE_DISABLE_CLAUDE_CODE"] = "1"
    if usar_api and not env.get("OPENAI_API_KEY"):
        origem = AULA.parents[1] / "aula_02/mini_lab/.env"
        if not origem.is_file():
            raise SystemExit("Defina OPENAI_API_KEY ou confira o .env autorizado da aula 02.")
        for linha in origem.read_text(encoding="utf-8-sig").splitlines():
            match = re.match(r"^(?:export\s+)?OPENAI_API_KEY\s*=\s*(.*?)\s*$", linha)
            if match:
                chave = match[1]
                if chave.startswith(('"', "'")):
                    chave = chave[1:].split(chave[0], 1)[0]
                else:
                    chave = chave.split(" #", 1)[0].strip()
                env["OPENAI_API_KEY"] = chave
                break
        if not env.get("OPENAI_API_KEY"):
            raise SystemExit("Credencial não encontrada; nenhum segredo foi exibido.")
    return env


def comando(argumentos):
    if argumentos and argumentos[0] == "run":
        argumentos = ["run", "--dir", str(LAB), *argumentos[1:]]
    return [str(BINARIO), *argumentos]


def main():
    args = sys.argv[1:]
    return subprocess.call(comando(args), cwd=LAB,
                           env=ambiente(not args or args[0] == "run"))


if __name__ == "__main__":
    raise SystemExit(main())
