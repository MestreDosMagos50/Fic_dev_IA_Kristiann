"""Demonstra os três ramos sem rede; equipe e interpretação do parecer são dublês.

Não é medição de LLM nem substitui o experimento executar.py. O framework Flow,
os decoradores, a persistência e o ciclo de revisão são executados de verdade.
"""
import json
from types import SimpleNamespace
from unittest.mock import patch
from config import BASE
from fluxos import TriagemCompleta
from crewai.flow.persistence import SQLiteFlowPersistence
from executar import salvar

def equipe_duble():
    def kickoff(inputs):
        return SimpleNamespace(
            raw=(f"{inputs['protocolo']}: MINUTA DE TESTE OFFLINE. O caso informa restrição "
                 'formal temporária. A autoridade deve conferir a fundamentação antes de '
                 'assinar; o acesso poderá ser reavaliado. Orientação incorporada: '
                 + inputs['orientacao']),
            token_usage=SimpleNamespace(model_dump=lambda:{'successful_requests':0,
                'prompt_tokens':0, 'completion_tokens':0, 'total_tokens':0}))
    return SimpleNamespace(kickoff=kickoff)

def main():
    destino = BASE / 'resultados/demonstracao_offline'
    destino.mkdir(parents=True, exist_ok=True)
    banco = SQLiteFlowPersistence(str(destino / 'flow_states.db'))
    casos = json.loads((BASE / 'dados/manifestacoes.json').read_text())
    resumos = []
    for c in [c for c in casos if 'documento' in c]:
        fluxo = TriagemCompleta(persistence=banco, tracing=False)
        with patch('fluxos.equipe_restricao', side_effect=equipe_duble), \
             patch.object(TriagemCompleta, '_collapse_to_outcome',
                          side_effect=lambda feedback, **kw:feedback.split(':',1)[0]):
            fluxo.kickoff(inputs={'caso_id':c['id'], 'texto':c['texto'],
                'documento':c['documento'], 'modo_classificacao':'regra',
                'modo_revisao':'simulada'})
        gravado = banco.load_state(fluxo.state.id)
        assert gravado == fluxo.state.model_dump(mode='json')
        assert gravado['ramo'] == c['classe_esperada']
        assert gravado['arquivamentos'] == 1
        if c['id'] == 'M4':
            assert [p['outcome'] for p in gravado['pareceres']] == ['ajustar','aprovada']
        salvar(destino / f"{c['id']}.json", {
            'natureza':'DEMONSTRAÇÃO OFFLINE COM DUBLÊS; não é resultado de modelos',
            'estado':gravado, 'estado_lido_sqlite':gravado, 'historico_completo':True,
            'chamadas_api':0, 'equipe_real_executada':False,
            'interpretacao_parecer_por_modelo':False})
        resumos.append(f"| {c['id']} | {gravado['ramo']} | {gravado['status']} | {len(gravado['pareceres'])} |")
    (destino / 'LEIA-ME.md').write_text(
        '# Demonstração offline\n\n'
        'Os três ramos executaram no Flow real e foram lidos do SQLite. '
        'A equipe e a interpretação dos pareceres foram substituídas por dublês determinísticos. '
        'Zero chamadas à API; nenhuma aprovação humana real. Esses resultados não permitem '
        'comparar gerentes nem estimar o consumo real de LLMs.\n\n'
        '| Caso | Ramo | Status | Pareceres simulados |\n|---|---|---|---:|\n'
        + '\n'.join(resumos) + '\n', encoding='utf-8')
    print('Demonstração offline verificada em:', destino)

if __name__ == '__main__':
    main()
