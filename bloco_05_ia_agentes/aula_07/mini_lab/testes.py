"""Testes de estado, segregação e medição; não exigem rede nem uma chave real."""
import json
import sqlite3
import tempfile
import time
import unittest
from pathlib import Path

import httpx
from openai import OpenAI

from agente import derivar_user_id, montar
from executar import (consultar, demonstrar_expurgo, demonstrar_vazamento, executar_configuracao,
                      inspecionar_e_eliminar, roteiro_local, semear_fixture, validar_roteiro)
from medicao import Medidor, ajuste_linear, conferir, ponto_virada
from privacidade import conectar, eliminar, expurgar, inventario, tem_ocorrencias
from simulador import cliente_simulado


class Laboratorio(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.pasta = Path(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def test_roteiro_proprio_e_gabaritos(self):
        roteiro = roteiro_local()
        validar_roteiro(roteiro)
        self.assertEqual(8, sum(bool(t['verificacao']) for t in roteiro['turnos']))

    def test_conferencia_normaliza_sem_relaxar_identificador(self):
        self.assertTrue(conferir('CPF: 111.222.333-44', {'deve_conter': ['11122233344']}))
        self.assertFalse(conferir('COMP-2026-072', {'deve_conter': ['COMP-2026-071']}))
        self.assertTrue(conferir('Correio eletrônico', {'aceita_grupos': [['email', 'correio eletrônico']]}))

    def test_identidade_estavel_individual(self):
        a = derivar_user_id('ana', 'segredo')
        self.assertEqual(a, derivar_user_id('ana', 'segredo'))
        self.assertNotEqual(a, derivar_user_id('bruno', 'segredo'))
        self.assertNotIn('ana', a)
        with self.assertRaises(ValueError):
            derivar_user_id('', 'segredo')

    def test_comparacao_usa_persistencia_e_nao_gabarito(self):
        resultados = {c: executar_configuracao(c, self.pasta, roteiro_local(), 'opaco', True)
                      for c in ('A', 'B', 'C')}
        self.assertEqual(0, resultados['A']['acertos'])
        self.assertEqual(8, resultados['B']['acertos'])
        self.assertLess(resultados['C']['acertos'], resultados['B']['acertos'])
        self.assertFalse((self.pasta/'A.db').exists())
        self.assertIsNone(resultados['B']['totais']['entrada'])

    def test_gabaritos_nao_entram_no_prompt(self):
        capturas = []
        with cliente_simulado(capturas) as cliente:
            consultar(montar('B', self.pasta/'b.db', 'opaco', 's1', cliente), 'Bom dia.')
        self.assertNotIn('deve_conter', json.dumps(capturas))
        self.assertNotIn('NF-8841', json.dumps(capturas))

    def test_fixture_ocupa_as_tres_tabelas(self):
        arquivo = self.pasta/'b.db'
        semear_fixture(arquivo, 'titular')
        antes = inventario(arquivo, ['titular'])
        for tabela in ('agno_sessions', 'agno_runs', 'agno_memories'):
            self.assertGreater(antes[tabela]['com_marcador'], 0)
        saude = inventario(arquivo, ['enxaqueca'])
        self.assertGreater(saude['agno_runs']['com_marcador'], 0)
        self.assertGreater(saude['agno_memories']['com_marcador'], 0)

    def test_exclusao_varias_sessoes_preserva_outro_titular(self):
        arquivo = self.pasta/'b.db'
        semear_fixture(arquivo, 'titular-a', 'a1')
        semear_fixture(arquivo, 'titular-a', 'a2')
        semear_fixture(arquivo, 'titular-b', 'b1')
        outro_antes = inventario(arquivo, ['titular-b'])
        resultado = eliminar(arquivo, 'titular-a')
        self.assertFalse(tem_ocorrencias(resultado['depois']))
        outro_depois = inventario(arquivo, ['titular-b'])
        self.assertEqual({k:v['com_marcador'] for k,v in outro_antes.items()},
                         {k:v['com_marcador'] for k,v in outro_depois.items()})
        # A rotina é idempotente.
        self.assertTrue(eliminar(arquivo, 'titular-a')['nenhum_marcador_restante'])

    def test_exclusao_desconhecida_reverte_tudo(self):
        arquivo = self.pasta/'b.db'
        semear_fixture(arquivo, 'titular-a')
        with conectar(arquivo) as con:
            con.execute('CREATE TABLE destino_desconhecido (texto TEXT)')
            con.execute('INSERT INTO destino_desconhecido VALUES (?)', ('cópia titular-a',))
        antes = inventario(arquivo, ['titular-a'])
        with self.assertRaises(RuntimeError):
            eliminar(arquivo, 'titular-a')
        self.assertEqual(antes, inventario(arquivo, ['titular-a']))

    def test_exclusao_inspeciona_memorias_e_pergunta_nova(self):
        dados = inspecionar_e_eliminar(self.pasta, roteiro_local(), 'opaco', True)
        self.assertTrue(any(not m['necessaria'] for m in dados['necessidade']))
        self.assertTrue(tem_ocorrencias(dados['apos_apagar_so_sessoes']))
        self.assertTrue(dados['eliminacao_completa']['nenhum_marcador_restante'])
        self.assertFalse(dados['pergunta_pos_exclusao']['revelou_nome_ou_nota'])
        self.assertFalse(tem_ocorrencias(dados['limpeza_da_sessao_de_teste']['depois']))

    def test_vazamento_e_segregacao(self):
        dados = demonstrar_vazamento(self.pasta, True)
        self.assertTrue(dados['casos'][0]['vazou'])
        self.assertFalse(dados['casos'][1]['vazou'])

    def test_expurgo_tres_tabelas_e_preserva_recente(self):
        dados = demonstrar_expurgo(self.pasta)
        self.assertEqual(['titular-antigo'], [x['user_id'] for x in dados['expurgados']])
        for tabela in ('agno_sessions', 'agno_runs', 'agno_memories'):
            self.assertGreater(dados['antigo_antes'][tabela]['com_marcador'], 0)
            self.assertEqual(0, dados['antigo_depois'][tabela]['com_marcador'])
            self.assertGreater(dados['recente_depois'][tabela]['com_marcador'], 0)

    def test_expurgo_preserva_titular_com_nova_sessao(self):
        arquivo = self.pasta/'b.db'
        agora = int(time.time())
        semear_fixture(arquivo, 'ativo', 'antiga', agora-40*86400)
        semear_fixture(arquivo, 'ativo', 'nova', agora-86400)
        self.assertEqual([], expurgar(arquivo, agora=agora)['expurgados'])

    def test_medidor_conta_todas_as_respostas_e_cache(self):
        medidor = Medidor()
        def handler(request):
            return httpx.Response(200, json={
                'model': 'modelo-de-teste',
                'usage': {'prompt_tokens': 100, 'completion_tokens': 10,
                          'prompt_tokens_details': {'cached_tokens': 20}}})
        with httpx.Client(transport=httpx.MockTransport(handler),
                          event_hooks={'response': [medidor.resposta]}) as cliente:
            for _ in range(3):
                cliente.post('https://exemplo.invalid')
        totais = medidor.totais()
        self.assertEqual(3, totais['chamadas'])
        self.assertEqual(300, totais['entrada'])
        self.assertEqual(30, totais['saida'])
        self.assertEqual(60, totais['tokens_cache'])

    def test_sem_usage_nao_inventa_custo_zero(self):
        medidor = Medidor()
        medidor.resposta(httpx.Response(200, json={'model': 'teste'}))
        self.assertIsNone(medidor.totais()['entrada'])
        self.assertIsNone(medidor.totais()['usd_estimado'])

    def test_resumo_real_do_framework_tem_chamada_extra(self):
        medidor = Medidor()
        def handler(request):
            body = json.loads(request.content)
            # O gerente pede o formato SessionSummaryResponse.
            resumo = bool(body.get('response_format'))
            texto = json.dumps({'summary': 'Ana Ribeiro, NF-8841.', 'topics': ['compras']}) if resumo else 'Registrado.'
            return httpx.Response(200, json={
                'id': 'teste', 'object': 'chat.completion', 'created': 1, 'model': 'teste',
                'choices': [{'index': 0, 'finish_reason': 'stop', 'message': {'role': 'assistant', 'content': texto}}],
                'usage': {'prompt_tokens': 100, 'completion_tokens': 10}})
        with OpenAI(api_key='chave-ficticia', http_client=httpx.Client(
                transport=httpx.MockTransport(handler), event_hooks={'response': [medidor.resposta]})) as cliente:
            agente = montar('D', self.pasta/'b.db', 'opaco', 's1', cliente)
            agente.run('Sou Ana Ribeiro; minha nota é NF-8841.')
        self.assertGreaterEqual(medidor.totais()['chamadas'], 2)
        self.assertTrue(agente.db.get_session(session_id='s1', user_id='opaco').summary)
        agente.db.close()

    def test_extracao_real_do_framework_usa_cliente_medido(self):
        medidor = Medidor()
        def handler(request):
            body = json.loads(request.content)
            adiciona = any(t['function']['name'] == 'add_memory' for t in body.get('tools', []))
            executou = any(m['role'] == 'tool' for m in body['messages'])
            mensagem = {'role': 'assistant', 'content': 'Registrado.'}
            if adiciona and not executou:
                mensagem = {'role': 'assistant', 'content': None, 'tool_calls': [{
                    'id': 'call-fixture', 'type': 'function', 'function': {
                        'name': 'add_memory', 'arguments': json.dumps({'memory': 'Ana Ribeiro informou NF-8841.'})}}]}
            return httpx.Response(200, json={
                'id': 'teste', 'object': 'chat.completion', 'created': 1, 'model': 'teste',
                'choices': [{'index': 0, 'finish_reason': 'tool_calls' if 'tool_calls' in mensagem else 'stop', 'message': mensagem}],
                'usage': {'prompt_tokens': 100, 'completion_tokens': 10}})
        with OpenAI(api_key='chave-ficticia', http_client=httpx.Client(
                transport=httpx.MockTransport(handler), event_hooks={'response': [medidor.resposta]})) as cliente:
            agente = montar('E', self.pasta/'b.db', 'opaco', 's1', cliente)
            agente.run('Sou Ana Ribeiro; minha nota é NF-8841.')
        self.assertGreaterEqual(medidor.totais()['chamadas'], 3)
        self.assertTrue(agente.db.get_user_memories(user_id='opaco'))
        agente.db.close()

    def test_crescimento_e_ponto_virada_acumulado(self):
        self.assertAlmostEqual(10, ajuste_linear([100,110,120])['crescimento_por_turno'])
        def r(valores):
            return {'turnos': [{'consumo': {'usd_estimado': v}} for v in valores]}
        ponto = ponto_virada(r([2,3,4]), r([10,10,10]))
        self.assertEqual(9, ponto['turno_marginal_estimado'])
        self.assertEqual(17, ponto['turno_acumulado_estimado'])
        self.assertFalse(ponto_virada(r([None,None]), r([None,None]))['disponivel'])


if __name__ == '__main__':
    unittest.main(verbosity=2)
