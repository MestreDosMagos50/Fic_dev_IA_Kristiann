"""Flow básico e versão integrada; nenhum método envia mensagens externas."""
import json
from dataclasses import asdict
from typing import Literal
from config import modelo
from pydantic import BaseModel, Field, PrivateAttr
from crewai.flow.flow import Flow, start, listen, router, or_, and_
from crewai.flow.human_feedback import human_feedback, HumanFeedbackResult
from crewai.flow.async_feedback import HumanFeedbackPending
from crewai.flow.persistence import persist
from equipe import equipe_restricao

Rotulo = Literal['publica', 'tarja', 'restrita']

class Classificacao(BaseModel):
    categoria: Rotulo
    motivo: str

class Documento(BaseModel):
    publicavel: bool = False
    contem_dados_pessoais: bool = False
    restricao_formal: bool = False

class Pedido(BaseModel):
    motor: Literal['openai', 'didatico'] = 'openai'
    caso_id: str = ''
    texto: str = ''
    documento: Documento = Field(default_factory=Documento)
    protocolo: str = ''
    registrado: bool = False
    requisitos_ok: bool = False
    classificacao: str = ''
    motivo: str = ''
    ramo: str = ''
    resposta: str = ''
    modo_classificacao: Literal['modelo', 'regra'] = 'modelo'
    modo_revisao: Literal['pendente', 'terminal', 'simulada'] = 'pendente'
    status: str = 'novo'
    revisoes: int = 0
    pareceres: list[dict] = Field(default_factory=list)
    usos_equipe: list[dict] = Field(default_factory=list)
    trilha: list[str] = Field(default_factory=list)
    arquivamentos: int = 0

def classificar_regra(documento: Documento) -> str:
    if documento.restricao_formal:
        return 'restrita'
    if documento.contem_dados_pessoais:
        return 'tarja'
    if documento.publicavel:
        return 'publica'
    # Metadados insuficientes exigem revisão, nunca divulgação presumida.
    return 'restrita'

def classificar_modelo(state):
    resultado = modelo().call(messages=[{'role':'system', 'content':
        'Classifique um pedido de compras e gestão documental. Use apenas os fatos informados. '
        'Decisão formal de restrição tem prioridade: restrita. Sem restrição formal, '
        'dados pessoais: tarja. Documento publicável sem esses impedimentos: publica. '
        'Se metadados não sustentarem divulgação, escolha restrita para revisão humana. '
        'Não invente leis. A decisão é uma triagem didática, não uma autorização de acesso.'},
        {'role':'user', 'content': json.dumps({'texto':state.texto,
            'documento':state.documento.model_dump()}, ensure_ascii=False)}],
        response_model=Classificacao)
    if isinstance(resultado, str):
        resultado = Classificacao.model_validate_json(resultado)
    return resultado

def registrar(state):
    state.protocolo = 'DOC-' + state.id[:8]
    state.registrado = True
    state.trilha.append('registrar')
    return state.protocolo

def rotear(state):
    if state.motor == 'didatico' and state.modo_classificacao != 'regra':
        raise ValueError('O motor didático usa a regra em código; modelo exige OpenAI.')
    if state.modo_classificacao == 'regra':
        state.classificacao = classificar_regra(state.documento)
        state.motivo = 'Política didática aplicada em código aos metadados conferidos.'
    else:
        resultado = classificar_modelo(state)
        state.classificacao, state.motivo = resultado.categoria, resultado.motivo
    state.trilha.append('classificar:' + state.classificacao)
    return state.classificacao

def resposta_simples(state, ramo):
    state.ramo = ramo
    state.trilha.append(ramo)
    state.resposta = {
        'publica': 'Olá! Seu pedido de cópia do contrato pode seguir para atendimento. A equipe responsável vai conferir a versão pública do documento antes de preparar a cópia.',
        'tarja': 'Olá! Podemos preparar uma cópia do processo, mas alguns anexos contêm dados pessoais de outras pessoas. Esses dados precisam ser escondidos antes de disponibilizar a cópia.',
        'restrita': f'{state.protocolo}: minuta de restrição encaminhada à autoridade para fundamentação e assinatura, conforme decisão formal informada. Nenhum documento foi divulgado.'
    }[ramo]
    return state.resposta

class TriagemBasica(Flow[Pedido]):
    # CrewAI 1.15.40 cria Memory/LanceDB mesmo sem uso de memória. A aula usa
    # somente o estado Pydantic; desativamos essa inicialização pelo mesmo
    # atributo empregado nos Flows internos do framework (versão fixada).
    _skip_auto_memory: bool = PrivateAttr(default=True)

    @start()
    def registrar(self):
        return registrar(self.state)

    @router(registrar)
    def classificar(self) -> Rotulo:
        return rotear(self.state)

    @listen('publica')
    def entregar(self):
        return resposta_simples(self.state, 'publica')

    @listen('tarja')
    def entregar_com_tarja(self):
        return resposta_simples(self.state, 'tarja')

    @listen('restrita')
    def preparar_restricao(self):
        return resposta_simples(self.state, 'restrita')

    @listen(or_(entregar, entregar_com_tarja, preparar_restricao))
    def arquivar(self):
        self.state.status = 'minuta_preparada'
        self.state.arquivamentos += 1
        self.state.trilha.append('arquivar')
        return self.state.resposta

class Revisor:
    """Provider nativo: terminal, pausa durável ou roteiro explicitamente simulado."""
    def request_feedback(self, context, flow):
        if flow.state.modo_revisao == 'terminal':
            print('\nMINUTA PARA CONFERÊNCIA\n' + str(context.method_output))
            return input('Aprovar ou pedir ajuste (Enter = ajustar): ')
        if flow.state.modo_revisao == 'simulada':
            if len(flow.state.pareceres) == 0:
                return 'ajustar: explicite que a restrição é temporária e que o acesso pode ser reavaliado pela autoridade.'
            if len(flow.state.pareceres) == 1:
                return 'aprovada: aprovo esta minuta para a simulação didática.'
            raise RuntimeError('Roteiro de simulação esgotado; verificar roteamento do parecer.')
        raise HumanFeedbackPending(context=context,
            callback_info={'origem':'terminal local; nenhum envio externo'})

@persist()
class TriagemCompleta(Flow[Pedido]):
    _skip_auto_memory: bool = PrivateAttr(default=True)

    def _collapse_to_outcome(self, feedback, outcomes, llm):
        if self.state.motor == 'didatico':
            # No painel sem API, os dois botões fornecem o desfecho explicitamente.
            # Texto livre não é interpretado como aprovação por aproximação.
            rotulo = feedback.partition(':')[0].strip()
            return rotulo if rotulo in outcomes else 'ajustar'
        return super()._collapse_to_outcome(feedback, outcomes, llm)

    @start()
    def registrar(self):
        return registrar(self.state)

    @start()
    def conferir(self):
        self.state.requisitos_ok = bool(self.state.caso_id) and len(self.state.texto.split()) >= 8
        self.state.trilha.append('conferir')
        return self.state.requisitos_ok

    @router(and_(registrar, conferir))
    def classificar(self) -> Rotulo:
        if not self.state.registrado or not self.state.requisitos_ok:
            raise ValueError('Requisitos insuficientes: triagem bloqueada antes de chamar o modelo.')
        return rotear(self.state)

    @listen('publica')
    def entregar(self):
        self.state.status = 'minuta_preparada'
        return resposta_simples(self.state, 'publica')

    @listen('tarja')
    def entregar_com_tarja(self):
        self.state.status = 'minuta_preparada'
        return resposta_simples(self.state, 'tarja')

    def copiar_pareceres(self):
        # O histórico de runtime não é campo do Pedido. Copiá-lo explicitamente
        # permite que load_state o devolva, inclusive após reiniciar o processo.
        for parecer in self.human_feedback_history:
            item = asdict(parecer)
            item['timestamp'] = parecer.timestamp.isoformat()
            item['origem'] = self.state.modo_revisao
            if item not in self.state.pareceres:
                self.state.pareceres.append(item)

    @listen('ajustar')
    def registrar_ajuste(self, resultado: HumanFeedbackResult):
        # Uma etapa explícita também permite ao plot representar todo o laço;
        # a versão instalada omite arestas que voltam ao próprio roteador.
        self.copiar_pareceres()
        self.state.trilha.append('registrar_ajuste')
        return resultado.feedback

    @human_feedback(message='Confira a minuta antes de aprovar ou pedir ajuste.',
                    emit=['aprovada', 'ajustar'], default_outcome='ajustar',
                    llm=modelo(), provider=Revisor())
    @listen(or_('restrita', registrar_ajuste))
    def redigir_restricao(self):
        self.copiar_pareceres()
        self.state.ramo = 'restrita'
        self.state.trilha.append('redigir_restricao')
        orientacao = self.state.pareceres[-1]['feedback'] if self.state.pareceres else 'Primeira minuta.'
        if self.state.pareceres:
            self.state.revisoes += 1
        if self.state.motor == 'didatico':
            self.state.resposta = (
                'Olá! Seu pedido envolve um documento com uma restrição de acesso registrada. '
                'A pessoa responsável precisa conferir essa restrição antes de decidir sobre a entrega. '
                'O acesso poderá ser reavaliado. A pessoa responsável poderá orientar como pedir uma nova análise.'
                + ('\n\nComplemento solicitado nesta demonstração: ' + orientacao.partition(': ')[-1]
                   if self.state.pareceres else ''))
            self.state.usos_equipe.append({'motor':'didatico', 'equipe_executada':False,
                'successful_requests':0, 'prompt_tokens':0, 'completion_tokens':0, 'total_tokens':0})
        else:
            resultado = equipe_restricao().kickoff(inputs={
                'texto':self.state.texto, 'protocolo':self.state.protocolo,
                'documento':json.dumps(self.state.documento.model_dump(), ensure_ascii=False),
                'orientacao':orientacao})
            self.state.resposta = resultado.raw
            self.state.usos_equipe.append(resultado.token_usage.model_dump())
        self.state.status = 'aguardando_assinatura'
        return self.state.resposta

    @listen('aprovada')
    def confirmar_aprovacao(self, resultado: HumanFeedbackResult):
        self.copiar_pareceres()
        # Guarda exatamente a saída revisada, sem reescrevê-la após aprovação.
        self.state.resposta = str(resultado.output)
        self.state.status = ('aprovada_em_simulacao' if self.state.modo_revisao == 'simulada'
                             else 'aprovada_localmente')
        self.state.trilha.append('confirmar_aprovacao')
        return self.state.resposta

    @listen(or_(entregar, entregar_com_tarja, confirmar_aprovacao))
    def arquivar(self):
        self.copiar_pareceres()
        self.state.arquivamentos += 1
        self.state.trilha.append('arquivar')
        return self.state.resposta
