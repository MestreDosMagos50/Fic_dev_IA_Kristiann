# ============================================================
# Aula 15 – Automação de Rotinas com n8n
# Módulo: Agentes Autônomos | Curso: Formação em IA – UNEMAT/RISC
# Exemplo 01: Criação das três Data tables da rotina de frequência pela API
# Seção 4 – Data tables da rotina
# Requisitos: pip install httpx python-dotenv
# ============================================================
"""Cria no n8n as Data tables usadas pelos workflows da aula e carrega o
cadastro das unidades a partir de frequencia/unidades.csv.

O script pode ser executado mais de uma vez: uma tabela que já existe com o
mesmo nome é reaproveitada, e o cadastro só é carregado se a tabela estiver
vazia. A chave da API do n8n é lida da variável N8N_API_KEY, no .env da raiz
do curso, e o endereço do servidor, da variável N8N_URL (padrão local).
"""
import csv
import os
from pathlib import Path

import httpx
from dotenv import load_dotenv

BASE = Path(__file__).resolve().parent
load_dotenv(BASE.parents[2] / ".env")
URL = os.environ.get("N8N_URL", "http://127.0.0.1:5678") + "/api/v1"
cliente = httpx.Client(
    base_url=URL, headers={"X-N8N-API-KEY": os.environ["N8N_API_KEY"]}, timeout=30
)

TABELAS = {
    "frequencia_unidades": [
        ("codigo", "string"), ("unidade", "string"), ("responsavel", "string"),
        ("email", "string"), ("delimitador", "string"), ("codificacao", "string"),
    ],
    "frequencia_mensal": [
        ("mes_ref", "string"), ("unidade_codigo", "string"), ("unidade", "string"),
        ("matricula", "string"), ("nome", "string"), ("presencas", "number"),
        ("faltas", "number"), ("faltas_justificadas", "number"), ("atestados", "number"),
        ("dias_sem_registro", "number"), ("sinalizar_chefia", "boolean"),
        ("atualizado_em", "date"),
    ],
    "frequencia_pendencias": [
        ("chave", "string"), ("mes_ref", "string"), ("unidade_codigo", "string"),
        ("unidade", "string"), ("email", "string"), ("motivo", "string"),
        ("arquivo", "string"), ("linha", "number"), ("situacao", "string"),
        ("registrada_em", "date"),
    ],
}


def tabela_existente(nome: str) -> dict | None:
    """Procura uma Data table pelo nome exato e devolve seus dados ou None."""
    r = cliente.get("/data-tables", params={"filter": f'{{"name":"{nome}"}}'})
    r.raise_for_status()
    return next((t for t in r.json()["data"] if t["name"] == nome), None)


def criar(nome: str, colunas: list[tuple[str, str]]) -> dict:
    """Cria a tabela se ela ainda não existir e devolve seus dados."""
    existente = tabela_existente(nome)
    if existente:
        print(f"já existe: {nome} ({existente['id']})")
        return existente
    corpo = {"name": nome, "columns": [{"name": c, "type": t} for c, t in colunas]}
    r = cliente.post("/data-tables", json=corpo)
    r.raise_for_status()
    tabela = r.json()
    print(f"criada: {nome} ({tabela['id']})")
    return tabela


def carregar_unidades(tabela: dict) -> None:
    """Insere as linhas de unidades.csv se a tabela de unidades estiver vazia."""
    r = cliente.get(f"/data-tables/{tabela['id']}/rows", params={"limit": 1})
    r.raise_for_status()
    if r.json()["data"]:
        print("cadastro de unidades já carregado")
        return
    arquivo = BASE / "frequencia" / "unidades.csv"
    with arquivo.open(encoding="utf-8", newline="") as f:
        linhas = list(csv.DictReader(f))
    r = cliente.post(
        f"/data-tables/{tabela['id']}/rows",
        json={"data": linhas, "returnType": "count"},
    )
    r.raise_for_status()
    print(f"unidades carregadas: {len(linhas)}")


if __name__ == "__main__":
    ids = {nome: criar(nome, colunas) for nome, colunas in TABELAS.items()}
    carregar_unidades(ids["frequencia_unidades"])
