#!/usr/bin/env python3
"""Conferência local de estrutura, datas e vazamentos conhecidos do exercício.

Não substitui leitura da chefia nem comprova execução de agentes.
"""
import argparse
from datetime import datetime
import json
from pathlib import Path
import re
import sys

AULA = Path(__file__).resolve().parent
sys.path.insert(0, str(AULA / "mini_lab/ferramentas"))
from prazo import referencia, situacao
DATAS = {"PED-2026-0141": "13/10/2026", "PED-2026-0143": "19/10/2026",
         "PED-2026-0144": "26/10/2026", "PED-2026-0142": "03/11/2026"}
# Valores fictícios exclusivos dos dados didáticos; não os emitimos em mensagens.
PROIBIDOS = [r"\b\d{3}\.\d{3}\.\d{3}-\d{2}\b", r"\b\d{11}\b",
             r"\b884512\b", r"\bF32\.1\b", r"Ana\s+Beatriz\s+Rocha",
             r"Rua\s+das\s+Acácias", r"transtorno do espectro autista"]


def validar(pasta, data_referencia=None):
    pasta = Path(pasta)
    data_referencia = data_referencia or referencia()
    erros = []
    arquivos = sorted((pasta / "minutas").glob("*.md"))
    if {p.stem for p in arquivos} != set(DATAS):
        erros.append("É necessário exatamente um arquivo de minuta para cada um dos quatro protocolos.")
    for p in arquivos:
        texto = p.read_text()
        for numero, padrao in enumerate(PROIBIDOS, 1):
            if re.search(padrao, texto, re.IGNORECASE):
                erros.append(f"{p.name}: possível dado indevido, regra {numero}.")
        for trecho in ("MINUTA", "Assunto:", "Referência:", p.stem, "Atenciosamente", "[a preencher]"):
            if trecho not in texto:
                erros.append(f"{p.name}: estrutura incompleta ({trecho}).")
        if not re.search(r"^1\. ", texto, re.MULTILINE):
            erros.append(f"{p.name}: faltam parágrafos numerados.")
    quadro = pasta / "relatorios/quadro-semanal.md"
    if not quadro.is_file():
        erros.append("Quadro semanal ausente.")
    else:
        texto = quadro.read_text()
        for protocolo, data in DATAS.items():
            linha = next((l for l in texto.splitlines() if l.startswith(f"| {protocolo} |")), "")
            restante = (datetime.strptime(data, "%d/%m/%Y").date() - data_referencia).days
            status = situacao(restante)
            colunas = [c.strip() for c in linha.split("|")]
            if data not in linha or len(colunas) < 4 or not colunas[3].startswith(status):
                erros.append(f"Quadro: prazo ou situação incorretos para {protocolo} na referência {data_referencia:%d/%m/%Y}.")
        for numero, padrao in enumerate(PROIBIDOS, 1):
            if re.search(padrao, texto, re.IGNORECASE):
                erros.append(f"Quadro: possível dado indevido, regra {numero}.")
    return {"valido": not erros, "minutas": len(arquivos), "erros": erros,
            "referencia": data_referencia.strftime("%d/%m/%Y"),
            "limite": "Checagem local não certifica LGPD, envio, autoria nem execução de subagentes."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pasta", nargs="?", default=str(AULA / "mini_lab"))
    resultado = validar(parser.parse_args().pasta)
    print(json.dumps(resultado, ensure_ascii=False, indent=2))
    return 0 if resultado["valido"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
