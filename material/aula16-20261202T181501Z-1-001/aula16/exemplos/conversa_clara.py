# ============================================================
# Aula 16 – ChatBot Humanizado - Projeto Final
# Módulo: Agentes Autônomos | Curso: Formação em IA – UNEMAT/RISC
# Script auxiliar: bateria de conversas com a CLARA pelo endpoint do Chat Trigger
# Seção 7 – Testes dos quatro cenários
# Requisitos: pip install httpx python-dotenv; n8n 2.42 com o workflow publicado
# ============================================================
"""Envia as mensagens de cada cenário ao chat publicado da CLARA, uma sessão por
cenário, e mostra a resposta, o tempo, as ferramentas acionadas e os tokens
estimados pelo n8n para cada mensagem.

Uso:
  python conversa_clara.py cenarios-teste.json
  python conversa_clara.py --sessao minha-sessao "Qual o horário de atendimento?"

Variáveis no .env da raiz do curso:
  N8N_API_KEY   chave criada em Settings > n8n API (usada para ler as execuções)
  N8N_URL       endereço do n8n (padrão http://127.0.0.1:5678)
  CLARA_CHAT_ID identificador do Chat Trigger (padrão clara-setasc-aula16)
"""
import json
import os
import pathlib
import sys
import time

import httpx
from dotenv import load_dotenv

BASE = pathlib.Path(__file__).resolve().parent
load_dotenv(BASE.parents[2] / ".env")

N8N = os.environ.get("N8N_URL", "http://127.0.0.1:5678")
CHAT = f"{N8N}/webhook/{os.environ.get('CLARA_CHAT_ID', 'clara-setasc-aula16')}/chat"
NOME_WORKFLOW = "Aula 16 - CLARA atendimento"
FERRAMENTAS = ("informacoes_institucionais", "consultar_carta_de_servicos", "abrir_atendimento_humano")

api = httpx.Client(base_url=f"{N8N}/api/v1", timeout=60,
                   headers={"X-N8N-API-KEY": os.environ.get("N8N_API_KEY", "")})


def id_do_workflow() -> str | None:
    """Localiza o workflow principal pelo nome, para ler as execuções dele."""
    if not os.environ.get("N8N_API_KEY"):
        return None
    r = api.get("/workflows", params={"limit": 250})
    r.raise_for_status()
    return next((w["id"] for w in r.json()["data"] if w["name"] == NOME_WORKFLOW), None)


def ultima_execucao(workflow_id: str) -> dict:
    """Resume a execução mais recente: ferramentas chamadas, chamadas ao modelo e tokens."""
    r = api.get("/executions", params={"workflowId": workflow_id, "limit": 1, "includeData": "true"})
    r.raise_for_status()
    execucao = r.json()["data"][0]
    dados = execucao["data"]["resultData"]["runData"]
    ferramentas = [nome for nome in FERRAMENTAS if nome in dados]
    chamadas_modelo, tokens = 0, 0
    for run in dados.get("OpenAI Chat Model", []):
        chamadas_modelo += 1
        saida = run.get("data", {}).get("ai_languageModel", [[{}]])[0][0].get("json", {})
        uso = saida.get("tokenUsage") or saida.get("tokenUsageEstimate") or {}
        tokens += uso.get("totalTokens", 0)
    return {"execucao": execucao["id"], "ferramentas": ferramentas,
            "chamadas_modelo": chamadas_modelo, "tokens": tokens}


def conversar(sessao: str, mensagens: list[str], workflow_id: str | None) -> list[dict]:
    registros = []
    with httpx.Client(timeout=180) as cliente:
        for mensagem in mensagens:
            inicio = time.perf_counter()
            r = cliente.post(CHAT, json={"action": "sendMessage", "sessionId": sessao, "chatInput": mensagem})
            r.raise_for_status()
            segundos = time.perf_counter() - inicio
            resposta = r.json().get("output", r.text)
            registro = {"sessao": sessao, "mensagem": mensagem, "resposta": resposta, "segundos": round(segundos, 1)}
            if workflow_id:
                time.sleep(1)  # a execução é gravada logo após a resposta
                registro.update(ultima_execucao(workflow_id))
            registros.append(registro)
            print(f"\nCidadão: {mensagem}\nCLARA:   {resposta}")
            extra = f" | ferramentas: {', '.join(registro.get('ferramentas', [])) or 'nenhuma'}" \
                    f" | chamadas ao modelo: {registro.get('chamadas_modelo', '?')}" \
                    f" | tokens (estimativa do n8n): {registro.get('tokens', '?')}" if workflow_id else ""
            print(f"         [{registro['segundos']} s{extra}]")
    return registros


def main() -> None:
    workflow_id = id_do_workflow()
    if len(sys.argv) >= 4 and sys.argv[1] == "--sessao":
        conversar(sys.argv[2], sys.argv[3:], workflow_id)
        return
    cenarios = json.loads(pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else BASE / "cenarios-teste.json").read_text())
    resultado = []
    for c in cenarios:
        print(f"\n===== {c['cenario']} (sessão {c['sessao']}) =====")
        resultado += conversar(c["sessao"], c["mensagens"], workflow_id)
    saida = BASE / "resultado-cenarios.json"
    saida.write_text(json.dumps(resultado, ensure_ascii=False, indent=1))
    print(f"\nResultado gravado em {saida.name}")


if __name__ == "__main__":
    main()
