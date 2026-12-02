#!/usr/bin/env python3
"""Executa OpenCode com a credencial autorizada, sem exibi-la ou copiá-la."""
import os
import re
import subprocess
import sys
from pathlib import Path

AULA = Path(__file__).resolve().parent
ambiente = os.environ.copy()
ambiente["PWD"] = str(AULA / "mini_lab")
ambiente["PATH"] = str(AULA / ".tools/bin") + ":" + ambiente.get("PATH", "")
if not ambiente.get("OPENAI_API_KEY"):
    configuracao = AULA.parent / "aula_02/mini_lab/.env"
    if not configuracao.exists():
        raise SystemExit("Defina OPENAI_API_KEY ou disponibilize o arquivo autorizado da aula 02.")
    for linha in configuracao.read_text(encoding="utf-8-sig").splitlines():
        correspondencia = re.match(r"^(?:export\s+)?OPENAI_API_KEY\s*=\s*(.+?)\s*$", linha)
        if correspondencia:
            valor = correspondencia.group(1).strip()
            if valor[:1] in ("\"", "'"):
                valor = valor[1:valor.find(valor[0], 1)]
            else:
                valor = valor.split(" #", 1)[0].strip()
            ambiente["OPENAI_API_KEY"] = valor
            break
if not ambiente.get("OPENAI_API_KEY"):
    raise SystemExit("Credencial não encontrada; nenhum segredo foi exibido.")
programa = AULA / ".tools/node_modules/.bin/opencode"
argumentos = sys.argv[1:]
if argumentos and argumentos[0] == "run":
    argumentos = ["run", "--dir", str(AULA / "mini_lab"), *argumentos[1:]]
raise SystemExit(subprocess.call([str(programa), *argumentos], cwd=AULA / "mini_lab", env=ambiente))
