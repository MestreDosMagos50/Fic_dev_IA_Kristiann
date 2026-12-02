"""Ações do painel em processos isolados: Flow, parecer ou medição do desafio."""
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from config import BASE
from fluxos import TriagemCompleta
from crewai.flow.persistence import SQLiteFlowPersistence
from crewai.flow.async_feedback import HumanFeedbackPending
from medicao import instrumentar, resumo
from executar import salvar
from desafio import medir

PASTA = BASE / 'resultados/painel'

def rodar(dados):
    if dados['acao'] == 'desafio':
        return medir(dados.get('com_modelo', False))
    PASTA.mkdir(parents=True, exist_ok=True)
    banco = SQLiteFlowPersistence(str(PASTA / 'flow_states.db'))
    instrumentar()
    criado = datetime.now(timezone.utc).isoformat()
    anterior = None
    if dados['acao'] == 'novo':
        fluxo = TriagemCompleta(persistence=banco, tracing=False)
        resultado = fluxo.kickoff(inputs={
            'motor':dados['motor'], 'caso_id':dados['caso_id'], 'texto':dados['texto'],
            'documento':dados['documento'], 'modo_classificacao':dados['classificacao'],
            'modo_revisao':'pendente'})
    elif dados['acao'] == 'parecer':
        if banco.load_pending_feedback(dados['id']) is None:
            raise ValueError('O pedido não tem revisão pendente.')
        anterior = json.loads((PASTA / (dados['id'] + '.json')).read_text())
        fluxo = TriagemCompleta.from_pending(dados['id'], persistence=banco)
        resultado = fluxo.resume(dados['decisao'] + ': ' + dados['parecer'])
    else:
        raise ValueError('Ação inválida.')
    estado = fluxo.state.model_dump(mode='json')
    gravado = banco.load_state(fluxo.state.id)
    if gravado != estado:
        raise AssertionError('A leitura do banco diverge do estado do fluxo.')
    medicao = resumo()
    requisicoes = (anterior or {}).get('requisicoes', []) + medicao['requisicoes']
    registro = {'criado_em':(anterior or {}).get('criado_em', criado),
        'atualizado_em':datetime.now(timezone.utc).isoformat(), 'estado':estado,
        'pendente':isinstance(resultado, HumanFeedbackPending),
        'sqlite_conferido':True, 'historico_completo':gravado['pareceres']==estado['pareceres'],
        'requisicoes':requisicoes, 'chamadas_http':len(requisicoes),
        'modelo_real':estado['motor']=='openai'}
    salvar(PASTA / (estado['id'] + '.json'), registro)
    return {'id':estado['id'],'status':estado['status'],'pendente':registro['pendente']}

if __name__ == '__main__':
    try:
        dados = json.load(sys.stdin)
        resultado = rodar(dados)
        print('PAINEL_RESULTADO=' + json.dumps(resultado,ensure_ascii=False), flush=True)
    except Exception as exc:
        print('Ação não concluída: ' + type(exc).__name__ + '. Consulte a conexão, o modelo e os dados.', flush=True)
        sys.exit(1)
