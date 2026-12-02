"""Construção dos agentes e identidades do experimento."""
import hashlib
import hmac
import uuid

from agno.agent import Agent
from agno.db.sqlite import SqliteDb
from agno.models.openai import OpenAIChat

from config import MODELO

CONFIGURACOES = {
    'A': ('sem memória', {}),
    'B': ('histórico completo (teto experimental de 1000)', {'add_history_to_context': True, 'num_history_runs': 1000}),
    'C': ('janela de 3 execuções', {'add_history_to_context': True, 'num_history_runs': 3}),
    'D': ('resumo + janela de 3', {'add_history_to_context': True, 'num_history_runs': 3, 'enable_session_summaries': True}),
    'E': ('memórias de usuário + janela de 3', {'add_history_to_context': True, 'num_history_runs': 3, 'update_memory_on_run': True}),
}

INSTRUCAO = (
    'Você é o assistente didático de compras e gestão documental. Todos os dados '
    'são fictícios. Responda em português, em até duas frases. Use somente dados '
    'presentes no contexto; se não souber, diga que não sabe. Não invente números, '
    'não abra protocolos e não afirme ter alterado processos. Quando pedirem algo '
    'já informado, reproduza o dado exatamente, inclusive datas e identificadores. '
    'Situações de processos mencionadas pelo cidadão são relatos passados, não '
    'uma consulta atual. Não use diagnóstico de saúde para decidir sobre compras.'
)


class OpenAICompartilhado(OpenAIChat):
    """Preserva o transporte medido nas cópias feitas pelo MemoryManager.

    Model.__deepcopy__ do Agno 3.0.9 zera client/http_client. Compartilhar o
    cliente síncrono (seguro entre threads) mantém todas as chamadas no mesmo
    medidor. O restante do modelo, incluindo ferramentas, continua copiado.
    O cliente é fechado pelo chamador depois que Agent.run aguarda as tarefas.
    """
    def __deepcopy__(self, memo):
        novo = super().__deepcopy__(memo)
        novo.client = self.client
        novo.http_client = self.http_client
        return novo


def derivar_user_id(sujeito_autenticado, segredo):
    """Em produção, sujeito validado pela autenticação, nunca digitado no chat."""
    if not sujeito_autenticado or not segredo:
        raise ValueError('Sujeito autenticado e segredo são obrigatórios.')
    return hmac.new(segredo.encode(), ('compras:'+sujeito_autenticado).encode(), hashlib.sha256).hexdigest()


def montar(configuracao, arquivo, user_id, session_id=None, cliente=None, extrair=None):
    extras = dict(CONFIGURACOES[configuracao][1])
    if extrair is not None:
        extras['update_memory_on_run'] = extrair
    banco = None if configuracao == 'A' else SqliteDb(db_file=str(arquivo))
    return Agent(
        id='aula07-compras', name='Assistente de compras',
        model=OpenAICompartilhado(id=MODELO, reasoning_effort='none', client=cliente,
                         timeout=25, max_retries=0, max_completion_tokens=700),
        db=banco, user_id=user_id, session_id=session_id or str(uuid.uuid4()),
        add_memories_to_context=configuracao == 'E',
        instructions=INSTRUCAO, markdown=False, debug_mode=False,
        **extras,
    )
