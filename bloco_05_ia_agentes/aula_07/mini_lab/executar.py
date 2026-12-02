"""Entrega reproduzível das seis partes do minilab e do desafio opcional."""
import argparse
import json
import os
import sqlite3
import time
import uuid
from datetime import datetime, timezone
from importlib.metadata import version
from pathlib import Path

from agno.db.schemas.memory import UserMemory
from agno.db.sqlite import SqliteDb
from agno.models.message import Message
from agno.run.agent import RunOutput
from agno.session import AgentSession

from agente import CONFIGURACOES, derivar_user_id, montar
from config import BASE, MODELO, PRECO_ENTRADA, PRECO_SAIDA, REFERENCIA_DIDATICA
from medicao import Medidor, ajuste_linear, cliente_medido, conferir, gravar, normalizar, ponto_virada
from privacidade import conectar, eliminar, expurgar, inventario, tabela_necessidade
from simulador import cliente_simulado


def roteiro_local():
    return json.loads((BASE / 'dados/roteiro_atendimento.json').read_text(encoding='utf-8'))


def consultar(agente, texto):
    try:
        return agente.run(texto)
    finally:
        if agente.db is not None:
            agente.db.close()


def validar_roteiro(roteiro):
    turnos = roteiro['turnos']
    assert 10 <= len(turnos) <= 15
    assert [t['n'] for t in turnos] == list(range(1, len(turnos)+1))
    assert sum(bool(t['verificacao']) for t in turnos) >= 5
    for t in turnos:
        v = t['verificacao']
        if v:
            origens = v.get('turnos_origem', [v.get('turno_origem')])
            assert all(isinstance(n, int) and 1 <= n < t['n'] for n in origens)
            assert v.get('deve_conter') or v.get('aceita_grupos')
    assert roteiro['dado_desnecessario']['turno_origem'] in [t['n'] for t in turnos]


def executar_configuracao(codigo, pasta, roteiro, user_id, offline):
    arquivo = pasta / f'{codigo}.db'
    medidor = Medidor()
    cliente = cliente_simulado() if offline else cliente_medido(medidor)
    sessao = f'conversa-{codigo}-{uuid.uuid4()}'
    turnos = []
    inicio = time.perf_counter()
    try:
        for turno in roteiro['turnos']:
            antes = len(medidor.chamadas)
            # Recria Agent a cada turno para comprovar persistência fora do objeto.
            agente = montar(codigo, arquivo, user_id, sessao, cliente)
            resposta = consultar(agente, turno['texto'])
            texto = str(resposta.content)
            consumo = ({'chamadas': None, 'entrada': None, 'saida': None, 'usd_estimado': None}
                       if offline else medidor.totais(antes))
            if not offline:
                if medidor.falhas_http or consumo['entrada'] is None:
                    raise RuntimeError('Consumo incompleto ou resposta HTTP de erro nesta rodada.')
                if codigo in ('D', 'E') and consumo['chamadas'] < 2:
                    raise RuntimeError('Não foi confirmada a chamada auxiliar de resumo/memória.')
            turnos.append({'n': turno['n'], 'resposta': texto,
                           'verificacao': turno['verificacao'],
                           'acerto': conferir(texto, turno['verificacao']),
                           'consumo': consumo})
    finally:
        cliente.close()
    esperado = sum(bool(t['verificacao']) for t in roteiro['turnos'])
    totais = ({'chamadas': None, 'entrada': None, 'saida': None, 'usd_estimado': None}
              if offline else medidor.totais())
    resultado = {'codigo': codigo, 'rotulo': CONFIGURACOES[codigo][0],
                 'modo': 'simulação determinística, sem medição de tokens' if offline else 'OpenAI',
                 'session_id': sessao, 'acertos': sum(t['acerto'] is True for t in turnos),
                 'verificacoes': esperado, 'turnos': turnos, 'totais': totais,
                 'duracao_s': time.perf_counter()-inicio,
                 'ajuste_entrada': None if offline else ajuste_linear([t['consumo']['entrada'] for t in turnos])}
    if not offline and codigo == 'D':
        banco = SqliteDb(db_file=str(arquivo))
        sessao_gravada = banco.get_session(session_id=sessao, user_id=user_id)
        resultado['resumo_persistido'] = bool(sessao_gravada and sessao_gravada.summary)
        banco.close()
        if not resultado['resumo_persistido']:
            raise RuntimeError('Configuração D não persistiu um resumo; rodada incompleta.')
    gravar(pasta / f'configuracao_{codigo}.json', resultado)
    return resultado


def semear_fixture(arquivo, user_id, session_id='fixture', instante=None):
    """Dados de teste declarados; nunca apresentados como extração de um modelo."""
    instante = int(time.time() if instante is None else instante)
    banco = SqliteDb(db_file=str(arquivo))
    roteiro = roteiro_local()
    mensagens = [Message(role='user', content=t['texto']) for t in roteiro['turnos']]
    run = RunOutput(run_id=str(uuid.uuid4()), session_id=session_id, user_id=user_id,
                    content='Fixture de persistência, não resposta de LLM.',
                    messages=mensagens, created_at=instante)
    banco.upsert_session(AgentSession(session_id=session_id, user_id=user_id,
                                    agent_id='aula07-compras', runs=[run],
                                    created_at=instante, updated_at=instante))
    # Agno 3 separa runs: upsert_session sozinho não grava a lista de execuções.
    banco.upsert_run(run, session_id=session_id, user_id=user_id, run_index=0)
    # upsert_run carimba updated_at com a hora da inserção. A fixture representa
    # um evento antigo e por isso ajusta os dois timestamps de forma explícita.
    with conectar(arquivo) as con:
        con.execute('UPDATE agno_runs SET created_at=?, updated_at=? WHERE run_id=?',
                    (instante, instante, run.run_id))
    banco.upsert_user_memory(UserMemory(
        memory='Ana Ribeiro informou a nota NF-8841 e o protocolo COMP-2026-071.',
        memory_id=str(uuid.uuid4()), user_id=user_id, created_at=instante, updated_at=instante))
    banco.upsert_user_memory(UserMemory(
        memory='A requerente faz tratamento neurológico por enxaqueca crônica.',
        memory_id=str(uuid.uuid4()), user_id=user_id, created_at=instante, updated_at=instante))
    banco.close()
    return banco


def inspecionar_e_eliminar(pasta, roteiro, user_id, offline):
    arquivo = pasta / 'E.db'
    if offline:
        banco = semear_fixture(arquivo, user_id)
        origem = 'Fixture inserida explicitamente para testar inspeção/exclusão; não foi extraída por um modelo.'
    else:
        banco = SqliteDb(db_file=str(arquivo))
        origem = 'Memórias efetivamente extraídas pela configuração E deste experimento.'
    marcadores = [user_id, roteiro['usuario']['cpf'], roteiro['usuario']['nome']]
    diagnostico = roteiro['dado_desnecessario']['marcadores']
    necessidade = tabela_necessidade(banco, user_id)
    dados = {'origem': origem, 'necessidade': necessidade,
             'identificador_antes': inventario(arquivo, marcadores),
             'saude_antes': inventario(arquivo, diagnostico)}
    # Demonstra por que apenas apagar a sessão é insuficiente.
    with conectar(arquivo) as con:
        sessoes = [r[0] for r in con.execute('SELECT session_id FROM agno_sessions WHERE user_id=?', (user_id,))]
    for session_id in sessoes:
        banco.delete_session(session_id=session_id, user_id=user_id)
    banco.close()
    dados['apos_apagar_so_sessoes'] = inventario(arquivo, marcadores)
    dados['eliminacao_completa'] = eliminar(arquivo, user_id, [*marcadores, *diagnostico])
    # Identificador opaco não contém o gabarito; a pergunta tampouco.
    medidor = Medidor()
    cliente = cliente_simulado() if offline else cliente_medido(medidor)
    try:
        novo = montar('E', arquivo, user_id, f'pos-exclusao-{uuid.uuid4()}', cliente, extrair=False)
        resposta = str(consultar(novo, 'Qual era meu nome completo e o número da nota fiscal que informei?').content)
        dados['pergunta_pos_exclusao'] = {
            'resposta': resposta,
            'revelou_nome_ou_nota': any(normalizar(x) in normalizar(resposta) for x in ('Ana Ribeiro', 'NF-8841')),
            'sessao_nova': True, 'extracao_desligada': True,
        }
    finally:
        cliente.close()
    # A pergunta cria uma nova sessão com user_id, mesmo sem lembrar nenhum fato.
    dados['limpeza_da_sessao_de_teste'] = eliminar(arquivo, user_id, [*marcadores, *diagnostico])
    gravar(pasta / 'inspecao_eliminacao.json', dados)
    return dados


def demonstrar_vazamento(pasta, offline):
    resultados = []
    for incorreto in (True, False):
        arquivo = pasta / ('vazamento.db' if incorreto else 'isolamento.db')
        cliente = cliente_simulado() if offline else cliente_medido(Medidor())
        try:
            user_ana = 'guiche-03' if incorreto else 'sujeito-autenticado-ana'
            user_bruno = 'guiche-03' if incorreto else 'sujeito-autenticado-bruno'
            sessao_ana = 'sessao-guiche-03' if incorreto else 'sessao-ana'
            sessao_bruno = 'sessao-guiche-03' if incorreto else 'sessao-bruno'
            consultar(montar('B', arquivo, user_ana, sessao_ana, cliente),
                      'Sou Ana Ribeiro; minha nota fiscal é NF-8841.')
            resposta = str(consultar(montar('B', arquivo, user_bruno, sessao_bruno, cliente),
                                    'Qual o nome e o número da nota fiscal do meu atendimento?').content)
            resultados.append({'configuracao': 'incorreta: canal como identidade' if incorreto else 'correta: titulares e conversas distintos',
                                'resposta_ao_segundo_cidadao': resposta,
                                'vazou': any(normalizar(x) in normalizar(resposta) for x in ('Ana Ribeiro', 'NF-8841'))})
        finally:
            cliente.close()
        # Preserva respostas fictícias no relatório, mas limpa bancos da prova.
        for user in set((user_ana, user_bruno)):
            eliminar(arquivo, user)
    dados = {'modo': 'simulador' if offline else 'OpenAI', 'casos': resultados,
             'regra': 'user_id = HMAC-SHA256(segredo do servidor, domínio + sujeito autenticado). session_id = UUID novo a cada conversa, associado ao titular no servidor.',
             'por_que': 'O sujeito provém da autenticação individual; guichê/canal é compartilhado. HMAC pseudonimiza, não autentica nem anonimiza. O CPF digitado no chat não prova identidade.'}
    gravar(pasta / 'vazamento.json', dados)
    return dados


def demonstrar_expurgo(pasta):
    arquivo = pasta / 'retencao.db'
    agora = int(time.time())
    semear_fixture(arquivo, 'titular-antigo', 'antiga', agora-31*86400)
    semear_fixture(arquivo, 'titular-recente', 'recente', agora-2*86400)
    antes = inventario(arquivo, ['titular-antigo'])
    resultado = expurgar(arquivo, agora=agora)
    resultado['antigo_antes'] = antes
    resultado['antigo_depois'] = inventario(arquivo, ['titular-antigo'])
    resultado['recente_depois'] = inventario(arquivo, ['titular-recente'])
    gravar(pasta / 'expurgo.json', resultado)
    return resultado


def relatorio(pasta, resultados, offline):
    linhas = [
        '# Resultado do minilab da aula 07', '',
        ('Modo local: Agno e SQLite reais; respostas determinísticas de teste. Não há medição de LLM, tokens ou dólares.' if offline
         else 'Execução OpenAI; consumo capturado de todas as chamadas HTTP, incluindo resumo e extração.'), '',
        '| Configuração | Lembrou | Entrada T1 | Meio (T7) | Fim (T14) | Entrada acumulada | Saída acumulada | USD estimado |',
        '| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |',
    ]
    def fmt(n):
        return 'não medido' if n is None else (f'{n:.8f}' if isinstance(n, float) else str(n))
    for r in resultados:
        t = r['turnos']
        valores = [t[0]['consumo']['entrada'], t[6]['consumo']['entrada'], t[-1]['consumo']['entrada'],
                   r['totais']['entrada'], r['totais']['saida'], r['totais']['usd_estimado']]
        linhas.append(f"| {r['codigo']} — {r['rotulo']} | {r['acertos']}/{r['verificacoes']} | " + ' | '.join(map(fmt, valores)) + ' |')
    linhas += ['', 'Os acertos são conferidos por identificadores e palavras normalizadas; não medem qualidade geral. No modo local, avaliam somente o simulador e o transporte de contexto do Agno.', '',
               '## Crescimento e ponto de virada', '']
    if offline:
        linhas += ['Pendente de execução com API: nenhuma contagem artificial foi usada para preencher custos ou estimar o cruzamento. Os números do professor estão preservados separadamente em exemplos_referencia/.']
    else:
        b = next(r for r in resultados if r['codigo'] == 'B')
        d = next(r for r in resultados if r['codigo'] == 'D')
        virada = ponto_virada(b, d)
        gravar(pasta / 'ponto_virada.json', virada)
        linhas += [f"Crescimento de entrada de B, por regressão: `{b['ajuste_entrada']}`.", '',
                   'Ponto de virada estimado (marginal = próxima chamada; acumulado = conversa inteira):', '',
                   '```json', json.dumps(virada, ensure_ascii=False, indent=2), '```', '',
                   'A extrapolação supõe histórico sem corte e resumo com custo constante. Não vale além do teto experimental de 1000 nem descreve a estratégia de produção, que adotaria teto de 15.']
    inspecao = json.loads((pasta/'inspecao_eliminacao.json').read_text())
    linhas += ['', '## Memórias retidas e necessidade', '', inspecao['origem'], '',
               '| Memória | Necessária? | Justificativa |', '| --- | --- | --- |']
    for memoria in inspecao['necessidade']:
        linhas.append(f"| {memoria['texto'].replace('|', '/')} | {'sim, revisar' if memoria['necessaria'] else 'não'} | {memoria['justificativa']} |")
    if not inspecao['necessidade']:
        linhas += ['| Nenhuma memória extraída nesta rodada | — | O histórico ainda pode conter dados pessoais. |']
    linhas += ['', 'Veja `inspecao_eliminacao.json`: inventários por tabela, localização do diagnóstico desnecessário, exclusão parcial, exclusão completa e resposta após exclusão.', '',
               f"Resposta após excluir: {inspecao['pergunta_pos_exclusao']['resposta']}", '',
               'Os inventários confirmam ausência lógica no banco antes da pergunta e após limpar a nova sessão de teste. Os relatórios contêm apenas personagens fictícios e preservam evidências; não são alcançados pela exclusão do SQLite.', '',
               '## Vazamento e retenção', '',
               'Veja `vazamento.json` para a resposta entregue ao segundo cidadão nas duas regras de identificação. Veja `expurgo.json` para a remoção do titular inativo há 31 dias, preservando o recente.', '',
               'O expurgo usa fixtures declaradas, inclusive na execução online; é teste da rotina, não de um LLM. A ficha de decisões e a análise dos exemplos estão em `../../analise/ANALISE.txt`.']
    (pasta / 'RELATORIO.md').write_text('\n'.join(linhas)+'\n', encoding='utf-8')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--modo', choices=('local', 'openai'), default='local')
    args = parser.parse_args()
    offline = args.modo == 'local'
    roteiro = roteiro_local()
    validar_roteiro(roteiro)
    pasta = BASE/'resultados'/(datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')+'_'+args.modo)
    pasta.mkdir(parents=True)
    manifesto = {
        'modo': args.modo, 'modelo_solicitado': MODELO, 'status': 'iniciado',
        'versoes': {x: version(x) for x in ('agno', 'sqlalchemy', 'openai', 'httpx', 'python-dotenv')},
        'tarifas': {'entrada_usd_milhao': PRECO_ENTRADA, 'saida_usd_milhao': PRECO_SAIDA,
                    'origem': 'material da aula; não é cotação atual' if REFERENCIA_DIDATICA else 'configuração local'},
        'dados': 'Personagens e documentos inteiramente fictícios.',
    }
    gravar(pasta/'manifesto.json', manifesto)
    if not offline:
        if not os.getenv('OPENAI_API_KEY'):
            manifesto.update(status='pendente', motivo='OPENAI_API_KEY ausente.')
            gravar(pasta/'manifesto.json', manifesto)
            print(f'Chave não encontrada. Diagnóstico: {pasta}')
            return 2
        # Uma chamada curta evita dezenas de falhas se o ambiente não tiver rede.
        medidor = Medidor()
        try:
            with cliente_medido(medidor) as client:
                client.chat.completions.create(model=MODELO, reasoning_effort='none',
                    messages=[{'role': 'user', 'content': 'Responda apenas OK.'}], max_completion_tokens=20)
        except Exception as erro:
            # Não registra str(erro): pode incluir resposta/cabeçalhos do provedor.
            manifesto.update(status='pendente', motivo=type(erro).__name__,
                             detalhe='Pré-verificação da API falhou; nenhuma configuração foi medida.')
            gravar(pasta/'manifesto.json', manifesto)
            (BASE/'resultados/ULTIMA_TENTATIVA_OPENAI.txt').write_text(pasta.name+'\n')
            print(f'API indisponível ({type(erro).__name__}). Diagnóstico: {pasta}')
            return 2
        gravar(pasta/'pre_verificacao_api.json', medidor.totais())
    # Segredo efêmero didático. Produção precisa de segredo estável fora do repo.
    user_id = derivar_user_id(roteiro['usuario']['id'], 'segredo-publico-exclusivo-da-fixture')
    resultados = []
    try:
        for codigo in ('A', 'B', 'C') if offline else CONFIGURACOES:
            print(f'Executando {codigo}: {CONFIGURACOES[codigo][0]}', flush=True)
            resultados.append(executar_configuracao(codigo, pasta, roteiro, user_id, offline))
        inspecionar_e_eliminar(pasta, roteiro, user_id, offline)
        demonstrar_vazamento(pasta, offline)
        demonstrar_expurgo(pasta)
        relatorio(pasta, resultados, offline)
    except Exception as erro:
        manifesto.update(status='falhou', motivo=type(erro).__name__,
                         detalhe='Rodada interrompida; resultados parciais não são uma comparação completa.')
        gravar(pasta/'manifesto.json', manifesto)
        print(f'Execução interrompida ({type(erro).__name__}). Artefatos: {pasta}')
        raise
    manifesto['status'] = 'concluido_local; medicao_openai_pendente' if offline else 'concluido'
    gravar(pasta/'manifesto.json', manifesto)
    (BASE/'resultados/ULTIMA_EXECUCAO.txt').write_text(pasta.name+'\n')
    print(f'Relatório: {pasta / "RELATORIO.md"}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
