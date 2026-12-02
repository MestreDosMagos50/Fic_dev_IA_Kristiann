"""Mesmos especialistas e tarefas; muda apenas a configuração do gerente."""
import json
from config import modelo
from crewai import Agent, Crew, Task, Process
from crewai.events import TaskStartedEvent, ToolUsageFinishedEvent, crewai_event_bus

PERFIS = {
    'documental': ('Analista de Atendimento Documental',
        'Orientar sobre andamento e documentos públicos de compras.',
        'Você acompanha solicitações de compra e localiza versões públicas. '
        'Não inventa andamento, não decide restrições e não resolve falhas de sistema.'),
    'conformidade': ('Analista de Conformidade Documental',
        'Preparar minutas sobre proteção de dados e restrições documentadas.',
        'Você identifica dados pessoais e decisões formais de restrição. '
        'Não presume sigilo, não inventa leis e não assina a decisão da autoridade.'),
    'tecnologia': ('Analista de Suporte de Sistemas',
        'Diagnosticar falhas de portal, autenticação e anexos.',
        'Você orienta coleta de evidências sem pedir senhas ou dados pessoais. '
        'Não decide compras nem restrições documentais e não afirma que corrigiu um sistema.')
}

def agente(area, delega=False):
    papel, objetivo, historia = PERFIS[area]
    return Agent(role=papel, goal=objetivo, backstory=historia, llm=modelo(),
                 allow_delegation=delega, max_iter=5, max_retry_limit=0,
                 max_execution_time=180, verbose=False)

def entrada(caso):
    return {k:v for k,v in caso.items() if not k.endswith('_esperada')}

def tarefas(casos):
    return [Task(name=c['id'], description=(
        'Trate esta manifestação do setor de compras e gestão documental: '
        + json.dumps(entrada(c), ensure_ascii=False) +
        '\nProduza uma minuta em português de até 100 palavras, com encaminhamento. '
        'Não invente informações do acervo nem afirme envio ou correção efetivados.'),
        expected_output='Minuta de resposta com encaminhamento ao setor competente.') for c in casos]

def montar_hierarquia(casos, tipo):
    especialistas = [agente(a) for a in PERFIS]
    ts = tarefas(casos)
    opcoes = {'manager_llm': modelo()}
    if tipo == 'definido':
        opcoes = {'manager_agent': Agent(
            role='Coordenador de Compras e Gestão Documental',
            goal='Delegar cada manifestação a um especialista e devolver sua minuta.',
            backstory=('Você distribui cada manifestação uma única vez. Andamento de compra '
                'e documento público: Analista de Atendimento Documental. Dados pessoais '
                'e restrição formal: Analista de Conformidade Documental. Falha de portal, '
                'login ou anexo: Analista de Suporte de Sistemas. Não consulte outros '
                'especialistas após a primeira delegação. Preserve a minuta recebida.'),
            llm=modelo(), allow_delegation=True, max_iter=5, max_retry_limit=0)}
    return Crew(agents=especialistas, tasks=ts, process=Process.hierarchical,
                memory=False, cache=False, verbose=False, tracing=False, **opcoes), ts

def hierarquia(casos, tipo):
    crew, ts = montar_hierarquia(casos, tipo)
    eventos = []
    inicios = []
    # task_name vem do próprio evento: não depende de variável global em barramento assíncrono.
    with crewai_event_bus.scoped_handlers():
        @crewai_event_bus.on(TaskStartedEvent)
        def iniciou(origem, evento):
            inicios.append({'tarefa': evento.task_name, 'task_id': evento.task_id})

        @crewai_event_bus.on(ToolUsageFinishedEvent)
        def delegou(origem, evento):
            if 'delegate' not in evento.tool_name.lower() and 'ask' not in evento.tool_name.lower():
                return
            args = evento.tool_args
            if isinstance(args, str):
                try:
                    args = json.loads(args)
                except ValueError:
                    args = {'argumentos_brutos': args}
            eventos.append({'tarefa': evento.task_name, 'task_id': evento.task_id,
                            'ferramenta': evento.tool_name,
                            'colega': args.get('coworker'),
                            'falha': str(evento.failure) if evento.failure else None,
                            'saida_ferramenta': str(evento.output)})
        try:
            resultado = crew.kickoff()
        except Exception as exc:
            crewai_event_bus.flush(timeout=30)
            exc.auditoria = {'tipo':tipo, 'eventos':eventos, 'inicio_tarefas':inicios}
            raise
        finally:
            completo = crewai_event_bus.flush(timeout=30)
        if not completo:
            raise RuntimeError('Barramento não concluiu; delegações podem estar incompletas.')
    return {'tipo': tipo, 'eventos': eventos, 'inicio_tarefas': inicios,
            'token_usage': resultado.token_usage.model_dump(),
            'tarefas': [{'id': t.name, 'executor_registrado': t.output.agent,
                         'resposta': t.output.raw} for t in ts]}

def equipe_restricao():
    analista, redator = agente('conformidade'), agente('documental')
    analisar = Task(agent=analista, description=(
        'Analise o caso {texto}. Metadados conferidos: {documento}. '
        'Protocolo {protocolo}. Orientação de revisão: {orientacao}. '
        'Considere apenas a restrição formal informada; indique pendências para a autoridade. '
        'Não invente dispositivo legal ou prazo.'), expected_output='Análise de até 100 palavras.')
    redigir = Task(agent=redator, context=[analisar], description=(
        'Redija a minuta do protocolo {protocolo} conforme a análise e a orientação '
        '{orientacao}. Explique a restrição formal do caso {texto}, os limites da resposta '
        'e a necessidade de validação da autoridade. Até 120 palavras. Não afirme envio.'),
        expected_output='Minuta de resposta, ainda sujeita a assinatura.')
    return Crew(agents=[analista, redator], tasks=[analisar, redigir],
                process=Process.sequential, cache=False, memory=False, tracing=False, verbose=False)
