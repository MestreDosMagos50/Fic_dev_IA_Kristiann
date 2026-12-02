"""Desafio opcional: gravar fontes e argumentos de LangChain e CrewAI.

LangChain: AIMessage.tool_calls fornece argumentos; ToolMessage fornece o
retorno, associado por tool_call_id. CrewAI: tasks_output[i].messages contém
as mensagens com tool_calls no formato OpenAI. Não depende dos frameworks
para ler um resultado já obtido. As ferramentas de negócio são as mesmas.
"""
import json
from pathlib import Path

from privacidade import sanear


def campo(objeto, nome, padrao=None):
    return objeto.get(nome, padrao) if isinstance(objeto, dict) else getattr(objeto, nome, padrao)


def extrair(mensagens):
    registros, por_id = [], {}
    for mensagem in mensagens:
        for chamada in campo(mensagem, "tool_calls", []) or []:
            funcao = chamada.get("function", {})
            argumentos = chamada.get("args", funcao.get("arguments", {}))
            if isinstance(argumentos, str):
                try:
                    argumentos = json.loads(argumentos)
                except json.JSONDecodeError:
                    argumentos = {"erro": "Argumentos não são JSON válido."}
            registro = {"id": chamada.get("id"), "nome": chamada.get("name", funcao.get("name")),
                        "argumentos": argumentos, "resultado": None}
            registros.append(registro)
            por_id[registro["id"]] = registro
        if campo(mensagem, "type", campo(mensagem, "role")) == "tool":
            registro = por_id.get(campo(mensagem, "tool_call_id"))
            if registro is not None:
                registro["resultado"] = campo(mensagem, "content")
    return sanear(registros)


def gravar_langchain(saida, destino):
    dados = {"framework": "LangChain", "ferramentas": extrair(saida["messages"])}
    Path(destino).write_text(json.dumps(dados, ensure_ascii=False, indent=2), encoding="utf-8")
    return dados


def gravar_crewai(resultado, destino):
    dados = {"framework": "CrewAI", "tarefas": [
        {"indice": i, "ferramentas": extrair(campo(t, "messages", []) or [])}
        for i, t in enumerate(campo(resultado, "tasks_output", []))]}
    Path(destino).write_text(json.dumps(dados, ensure_ascii=False, indent=2), encoding="utf-8")
    return dados


def construir_langchain():
    """Entrega as quatro funções ao agente alternativo, sem mudar seu código."""
    from langchain.agents import create_agent
    from langchain_core.tools import tool
    from langchain_openai import ChatOpenAI
    from assistente import INSTRUCAO_BASE, REGRA_ORDEM
    from config import MODELO
    from ferramentas import FUNCOES

    return create_agent(model=ChatOpenAI(model=MODELO, reasoning_effort="none", max_retries=0,
                                        model_kwargs={"parallel_tool_calls": False}),
                        tools=[tool(f) for f in FUNCOES], system_prompt=INSTRUCAO_BASE + REGRA_ORDEM)


def construir_crewai(pergunta):
    from crewai import Agent, Crew, LLM, Process, Task
    from crewai.tools import tool
    from assistente import INSTRUCAO_BASE, REGRA_ORDEM
    from config import MODELO
    from ferramentas import FUNCOES

    agente = Agent(role="Atendente de compras e gestão documental", goal="Responder com fontes verificáveis",
                   backstory=INSTRUCAO_BASE + REGRA_ORDEM, allow_delegation=False,
                   tools=[tool(f.__name__)(f) for f in FUNCOES], max_iter=6, verbose=False,
                   llm=LLM(model=f"openai/{MODELO}", reasoning_effort="none"))
    tarefa = Task(description=pergunta, expected_output="Resposta com as fontes consultadas.", agent=agente)
    return Crew(agents=[agente], tasks=[tarefa], process=Process.sequential, verbose=False)
