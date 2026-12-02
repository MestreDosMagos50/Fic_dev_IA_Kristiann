"""Testes offline da barreira de revisão, sincronização, isolamento e retomada."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch
from config import BASE
from crewai.flow.persistence import SQLiteFlowPersistence
from crewai.flow.async_feedback import HumanFeedbackPending
from fluxos import Documento, TriagemCompleta, classificar_regra
from equipe import entrada, montar_hierarquia, hierarquia, PERFIS

CASOS = json.loads((BASE / 'dados/manifestacoes.json').read_text())

class TesteFluxo(unittest.TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.banco = SQLiteFlowPersistence(str(Path(self.tmp.name) / 'teste.db'))

    def fluxo(self, caso, revisao='pendente'):
        fluxo = TriagemCompleta(persistence=self.banco, tracing=False)
        dados = {'caso_id':caso['id'], 'texto':caso['texto'], 'documento':caso['documento'],
                 'modo_classificacao':'regra', 'modo_revisao':revisao}
        return fluxo, dados

    def test_regra_prioridade_e_metadados_insuficientes(self):
        self.assertEqual(classificar_regra(Documento(publicavel=True)), 'publica')
        self.assertEqual(classificar_regra(Documento(publicavel=True, contem_dados_pessoais=True)), 'tarja')
        self.assertEqual(classificar_regra(Documento(publicavel=True, contem_dados_pessoais=True, restricao_formal=True)), 'restrita')
        self.assertEqual(classificar_regra(Documento()), 'restrita')

    def test_rotulos_nao_vazam_para_modelos(self):
        for caso in CASOS:
            self.assertNotIn('area_esperada', entrada(caso))
            self.assertNotIn('classe_esperada', entrada(caso))

    def test_hierarquias_sem_tarefas_pre_atribuidas(self):
        for tipo in ['automatico','definido']:
            crew, tarefas = montar_hierarquia(CASOS, tipo)
            self.assertEqual(len(tarefas), 6)
            self.assertTrue(all(t.agent is None for t in tarefas))
            self.assertEqual(len(crew.agents), 3)
            self.assertTrue(all(not a.allow_delegation for a in crew.agents))
            if tipo == 'automatico':
                self.assertIsNotNone(crew.manager_llm)
            else:
                self.assertNotIn(crew.manager_agent, crew.agents)
                self.assertTrue(crew.manager_agent.allow_delegation)

    def test_evento_real_de_delegacao_com_llm_duble(self):
        from crewai.llms.base_llm import BaseLLM
        class Duplo(BaseLLM):
            gestor: bool = False
            chamadas: int = 0
            def supports_function_calling(self):
                return False
            def get_context_window_size(self):
                return 8192
            def call(self, messages, **kwargs):
                self.chamadas += 1
                if self.gestor and self.chamadas == 1:
                    return ('Thought: Delegar ao atendimento.\n'
                        'Action: Delegate work to coworker\nAction Input: '
                        + json.dumps({'coworker':'Analista de Atendimento Documental',
                            'task':'Preparar minuta para acompanhamento de compra.',
                            'context':'Caso fictício M1 em um teste offline.'}))
                return 'Final Answer: Minuta de teste offline para acompanhamento de compra.'
        # Quatro construções comuns (incluindo o manager_llm substituído)
        # e a quinta construção para o manager_agent explícito.
        duplos = [Duplo(model='duplo-offline') for _ in range(4)]
        duplos.append(Duplo(model='duplo-offline', gestor=True))
        with patch('equipe.modelo', side_effect=duplos):
            resultado = hierarquia(CASOS[:1], 'definido')
        eventos = resultado['eventos']
        self.assertEqual(len(eventos), 1)
        self.assertEqual(eventos[0]['tarefa'], 'M1')
        self.assertEqual(eventos[0]['colega'], 'Analista de Atendimento Documental')
        self.assertIsNone(eventos[0]['falha'])
        self.assertEqual(resultado['tarefas'][0]['executor_registrado'],
                         'Coordenador de Compras e Gestão Documental')

    def test_diagrama_inclui_tres_rotulos(self):
        from crewai.flow.visualization import build_flow_structure
        fluxo = TriagemCompleta(persistence=self.banco, tracing=False)
        estrutura = build_flow_structure(fluxo)
        for rotulo in ['publica','tarja','restrita','ajustar','aprovada']:
            self.assertIn(rotulo, str(estrutura))
        arestas = {(a['source'], a['target']) for a in estrutura['edges']}
        self.assertIn(('redigir_restricao','registrar_ajuste'), arestas)
        self.assertIn(('registrar_ajuste','redigir_restricao'), arestas)
        self.assertEqual(estrutura['nodes']['classificar']['trigger_condition_type'], 'AND')

    def test_juncao_unica_sincronizacao_e_isolamento(self):
        estados = []
        for caso in [CASOS[1],CASOS[2]]:
            f, dados = self.fluxo(caso)
            f.kickoff(inputs=dados)
            self.assertEqual(f.state.arquivamentos, 1)
            indice = f.state.trilha.index('classificar:' + caso['classe_esperada'])
            self.assertLess(f.state.trilha.index('registrar'), indice)
            self.assertLess(f.state.trilha.index('conferir'), indice)
            self.assertEqual(f.state.ramo, caso['classe_esperada'])
            self.assertEqual(self.banco.load_state(f.state.id), f.state.model_dump(mode='json'))
            estados.append(f.state)
        self.assertNotEqual(estados[0].id, estados[1].id)
        self.assertNotEqual(estados[0].protocolo, estados[1].protocolo)

    def test_requisitos_invalidos_bloqueiam_modelo(self):
        f, dados = self.fluxo(CASOS[1])
        dados['texto'] = 'curto'
        with patch('fluxos.classificar_modelo') as chamada:
            with self.assertRaises(ValueError):
                f.kickoff(inputs=dados)
            chamada.assert_not_called()

    def equipe_falsa(self):
        return SimpleNamespace(kickoff=lambda inputs: SimpleNamespace(
            raw='Minuta didática temporária, sujeita a reavaliação.',
            token_usage=SimpleNamespace(model_dump=lambda:{'successful_requests':0})))

    def test_pausa_duravel_ajuste_e_aprovacao_apos_reiniciar(self):
        f, dados = self.fluxo(CASOS[3])
        with patch('fluxos.equipe_restricao', side_effect=self.equipe_falsa):
            resultado = f.kickoff(inputs=dados)
            self.assertIsInstance(resultado, HumanFeedbackPending)
            self.assertEqual(f.state.arquivamentos, 0)
            self.assertEqual(self.banco.load_state(f.state.id)['status'], 'aguardando_assinatura')
            # Enter usa default_outcome=ajustar, sem aprovação nem chamada de colapso.
            f2 = TriagemCompleta.from_pending(f.state.id, persistence=self.banco)
            resultado = f2.resume('')
            self.assertIsInstance(resultado, HumanFeedbackPending)
            self.assertEqual(f2.state.revisoes, 1)
            self.assertEqual(f2.state.pareceres[0]['outcome'], 'ajustar')
            self.assertEqual(f2.state.arquivamentos, 0)
            # Só a interpretação do parecer é dublada neste teste OFFLINE.
            f3 = TriagemCompleta.from_pending(f.state.id, persistence=self.banco)
            with patch.object(TriagemCompleta, '_collapse_to_outcome', return_value='aprovada'):
                f3.resume('Aprovo esta minuta no teste offline.')
            gravado = self.banco.load_state(f.state.id)
            self.assertEqual(gravado['status'], 'aprovada_localmente')
            self.assertEqual(gravado['arquivamentos'], 1)
            self.assertEqual([p['outcome'] for p in gravado['pareceres']], ['ajustar','aprovada'])
            self.assertEqual(gravado, f3.state.model_dump(mode='json'))

if __name__ == '__main__':
    unittest.main(verbosity=2)
