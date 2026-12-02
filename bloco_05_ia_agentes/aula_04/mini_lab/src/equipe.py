"""Quatro arranjos comparáveis e uma barreira numérica por campo."""
import json
import re
from decimal import Decimal
from typing import Any, Tuple
from config import RAIZ, MODELO
from esquemas import NotaTecnica

BASE = json.loads((RAIZ / "dados/referencia.json").read_text())
INSTRUCAO = (
    "Elabore uma minuta de nota técnica em português nos aspectos técnico, financeiro "
    "e documental. Use somente os fatos fornecidos; separe recomendação de fato. "
    "Não autorize despesa. Identifique valores, páginas, economia, vigência, "
    "pendências e ponto de conferência humana. Preserve o que não foi informado. "
    "Até 350 palavras na nota e até 180 palavras nas análises intermediárias."
)
PERFIS = [
 ("Analista técnico de gestão documental",
  "Examinar digitalização, indexação e condições de aceite.",
  "Já recebeu acervos ilegíveis; por isso sempre exige verificar critérios de aceite "
  "e distingue uma recomendação sua de uma exigência comprovada no documento."),
 ("Analista financeiro",
  "Distinguir referência, contratação, economia e disponibilidade orçamentária.",
  "Já viu preços de referência confundidos com despesas; por isso sempre separa "
  "estimativa de valor contratado e nunca presume dotação que não está documentada."),
 ("Parecerista documental",
  "Consolidar as três dimensões em minuta com pendências para revisão humana.",
  "Já encontrou contratos marcados vigentes após o término; por isso confere datas "
  "e exige comprovação de prorrogação antes de recomendar continuidade.")
]
CONFIGURACOES = ["chamada_unica", "equipe_sem_backstory",
                 "equipe_com_backstory", "equipe_estruturada"]

def criar_agente(indice, historia=True, delegacao=False):
    from crewai import Agent, LLM
    papel, objetivo, biografia = PERFIS[indice]
    return Agent(role=papel, goal=objetivo, backstory=biografia if historia else "",
                 llm=LLM(model="openai/" + MODELO, temperature=1, reasoning_effort="none", max_completion_tokens=1800,
                         timeout=90, max_retries=0),
                 max_iter=4, max_rpm=20, max_execution_time=180,
                 max_retry_limit=0, respect_context_window=False,
                 allow_delegation=delegacao, verbose=False)

def conferir_nota(nota):
    if nota is None:
        return False, "Saída estruturada ausente; produza todos os campos do esquema."
    for campo in ("valor_referencia", "valor_contratado", "economia",
                  "paginas", "dotacao_disponivel"):
        atual, esperado = getattr(nota, campo), BASE[campo]
        if esperado is None:
            valido = atual is None
        else:
            valido = atual is not None and Decimal(str(atual)) == Decimal(str(esperado))
        if not valido:
            return False, (
                f"Ancoragem: {campo}={atual} diverge da fonte confiável: {esperado}. "
                "Corrija também a narrativa, sem perpetuar o dado recebido."
            )
    # Barreira restrita a valores monetários explícitos: não confunde leis/datas.
    texto = nota.model_dump_json()
    for moeda in re.findall(r"R\$\s*([\d.]+(?:,\d{1,2})?)", texto):
        numero = Decimal(moeda.replace(".", "").replace(",", "."))
        if numero not in {Decimal("60375"), Decimal("56000"), Decimal("4375")}:
            return False, f"Valor monetário sem suporte no recorte: R$ {moeda}."
    return True, ""

def criar_guardrail(eventos):
    def ancoragem_numerica(saida) -> Tuple[bool, Any]:
        ok, motivo = conferir_nota(getattr(saida, "pydantic", None))
        eventos.append({"aceito": ok, "motivo": motivo,
                        "saida": getattr(saida, "raw", "")})
        return (True, saida) if ok else (False, motivo)
    return ancoragem_numerica

def executar_equipe(nome, dossie, delegacao=False, adulterado=False, guardrail=None,
                   agente_unico=False):
    from crewai import Crew, Task, Process
    historia = nome != "equipe_sem_backstory"
    agentes = [criar_agente(i, historia, delegacao) for i in range(3)]
    if agente_unico:
        agentes = [agentes[2]] * 3
    descricoes = [
        INSTRUCAO + "\nAnalise a dimensão técnica e extraia os números do dossiê.\n" + dossie,
        INSTRUCAO + "\nAnalise as finanças com base no dossiê e na etapa anterior.\n"
        + ("" if adulterado else dossie),
        INSTRUCAO + "\nConsolide as análises e trate a dimensão documental.\n"
        + ("" if adulterado else dossie)
    ]
    tarefas = []
    for i in range(3):
        opcoes = {}
        if i == 2 and (nome == "equipe_estruturada" or guardrail):
            opcoes["output_pydantic"] = NotaTecnica
        if i == 2 and guardrail:
            opcoes.update(guardrail=guardrail, guardrail_max_retries=1)
        tarefas.append(Task(
            description=descricoes[i],
            expected_output="Análise em português." if i < 2 else
                "Nota técnica com síntese, números, três análises, recomendação e pontos de atenção.",
            agent=agentes[i], context=tarefas.copy(), **opcoes))
    crew = Crew(agents=list(dict((id(a), a) for a in agentes).values()),
                tasks=tarefas, process=Process.sequential, memory=False,
                cache=False, tracing=False, verbose=False)
    resultado = crew.kickoff()
    nota = resultado.pydantic
    texto = nota.model_dump_json(indent=2) if nota else resultado.raw
    etapas = [{"tarefa": i+1, "texto": t.output.raw,
               "agente": t.agent.role} for i, t in enumerate(tarefas)]
    return texto, resultado.token_usage.model_dump(), etapas
