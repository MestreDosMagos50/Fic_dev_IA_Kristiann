#!/usr/bin/env python3
"""Abre a continuação da aula 10; carrega a chave autorizada só em memória."""
import os
import subprocess
import sys
from pathlib import Path

AULA = Path(__file__).resolve().parent
LAB = AULA / "mini_lab"
BINARIO = AULA.parent / ".tools/node_modules/.bin/opencode"


def main():
    argumentos = sys.argv[1:]
    ambiente = os.environ.copy()
    ambiente["PWD"] = str(LAB)
    ambiente["OPENCODE_DISABLE_CLAUDE_CODE"] = "1"
    if not argumentos or argumentos[0] == "run":
        if not ambiente.get("OPENAI_API_KEY"):
            # dotenv lê somente o arquivo autorizado; não imprime valores.
            from dotenv import dotenv_values
            origem = AULA.parents[1] / "aula_02/mini_lab/.env"
            chave = dotenv_values(origem).get("OPENAI_API_KEY")
            if not chave:
                raise SystemExit("Defina OPENAI_API_KEY ou confira o .env autorizado da aula 02.")
            ambiente["OPENAI_API_KEY"] = chave
    if argumentos and argumentos[0] == "run":
        argumentos = ["run", "--dir", str(LAB), *argumentos[1:]]
    return subprocess.call([str(BINARIO), *argumentos], cwd=LAB, env=ambiente)


if __name__ == "__main__":
    raise SystemExit(main())
