"""Testa as rotas sem sockets e o ciclo completo do motor didático em SQLite."""
import io
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import sys
import unittest
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parent))
import servidor
import trabalhador
from fluxos import Documento, classificar_regra

class TestePainel(unittest.TestCase):
    def requisicao(self,path,metodo='GET',corpo=None,token=None,origem=None):
        h=servidor.Handler.__new__(servidor.Handler)
        h.path=path; h.server=SimpleNamespace(server_port=8765)
        dados=json.dumps(corpo or {}).encode()
        h.headers={'Host':'127.0.0.1:8765','Content-Length':str(len(dados))}
        if token is not None: h.headers['X-Lab-Token']=token
        if origem is not None: h.headers['Origin']=origem
        h.rfile=io.BytesIO(dados); h.wfile=io.BytesIO(); status=[]
        h.send_response=status.append; h.send_header=lambda *a:None; h.end_headers=lambda:None
        getattr(h,'do_'+metodo)()
        return status[0],h.wfile.getvalue()

    def test_servidor_entrega_pagina_e_recusa_arquivos_privados(self):
        self.assertEqual(self.requisicao('/')[0],200)
        for path in ('/.env','/../src/config.py','/src/config.py','/dados/manifestacoes.json'):
            self.assertEqual(self.requisicao(path)[0],404)

    def test_post_exige_token_e_origem_local(self):
        self.assertEqual(self.requisicao('/api/acao','POST',{'acao':'testes'})[0],403)
        self.assertEqual(self.requisicao('/api/acao','POST',{'acao':'testes'},servidor.TOKEN,'https://outro.example')[0],403)
        with patch('servidor.iniciar') as iniciar:
            self.assertEqual(self.requisicao('/api/acao','POST',{'acao':'testes'},servidor.TOKEN)[0],202)
            iniciar.assert_called_once_with({'acao':'testes'})

    def test_validacao_nao_permite_comandos_ou_travessia(self):
        with self.assertRaises(ValueError):servidor.validar({'acao':'shell','cmd':'qualquer'})
        with self.assertRaises(ValueError):servidor.validar({'acao':'parecer','id':'../../.env','decisao':'aprovada'})
        with self.assertRaises(ValueError):servidor.validar({'acao':'desafio','com_modelo':'false'})

    def test_validacao_impede_modelo_oculto_em_modo_didatico(self):
        dados={'acao':'novo','motor':'didatico','classificacao':'modelo','caso_id':'M4',
               'texto':'Este é um texto fictício suficiente para testar o fluxo.',
               'documento':{'publicavel':False,'contem_dados_pessoais':False,'restricao_formal':True}}
        with self.assertRaises(ValueError):servidor.validar(dados)

    def test_motor_didatico_percorre_pausa_ajusta_aprova_sem_mock_de_llm(self):
        with TemporaryDirectory() as tmp, patch.object(trabalhador,'PASTA',Path(tmp)):
            dados={'acao':'novo','motor':'didatico','classificacao':'regra','caso_id':'M4',
                   'texto':'Solicito o relatório do processo que tem restrição formal registrada no acervo.',
                   'documento':{'publicavel':False,'contem_dados_pessoais':False,'restricao_formal':True}}
            with patch('fluxos.equipe_restricao',side_effect=AssertionError('não pode chamar equipe real')):
                novo=trabalhador.rodar(dados)
                self.assertTrue(novo['pendente'])
                ajustar={'acao':'parecer','id':novo['id'],'decisao':'ajustar','parecer':'Informe como pedir reavaliação.'}
                revisado=trabalhador.rodar(ajustar)
                self.assertTrue(revisado['pendente'])
                trabalhador.rodar({**ajustar,'decisao':'aprovada','parecer':'Aprovo esta minuta do exercício.'})
            registro=json.loads((Path(tmp)/(novo['id']+'.json')).read_text())
            self.assertTrue(registro['sqlite_conferido']); self.assertTrue(registro['historico_completo'])
            self.assertEqual(registro['chamadas_http'],0)
            self.assertEqual(registro['estado']['revisoes'],1)
            self.assertEqual(registro['estado']['arquivamentos'],1)
            self.assertEqual([x['outcome'] for x in registro['estado']['pareceres']],['ajustar','aprovada'])
            self.assertIn('reavaliação',registro['estado']['resposta'])

    def test_motor_didatico_cobre_publica_e_tarja_sem_llm(self):
        with TemporaryDirectory() as tmp, patch.object(trabalhador,'PASTA',Path(tmp)):
            for pessoal,ramo in [(False,'publica'),(True,'tarja')]:
                resultado=trabalhador.rodar({'acao':'novo','motor':'didatico','classificacao':'regra','caso_id':'X',
                    'texto':'Solicito a cópia do documento presente no acervo para conferência da versão.',
                    'documento':{'publicavel':True,'contem_dados_pessoais':pessoal,'restricao_formal':False}})
                r=json.loads((Path(tmp)/(resultado['id']+'.json')).read_text())
                self.assertEqual(r['estado']['ramo'],ramo);self.assertEqual(r['chamadas_http'],0)
                self.assertFalse(r['pendente']);self.assertTrue(r['sqlite_conferido'])

    def test_regra_python_bate_com_os_tres_gabaritos(self):
        casos=json.loads((servidor.BASE/'dados/manifestacoes.json').read_text())
        for c in casos:
            if 'documento' in c:self.assertEqual(classificar_regra(Documento(**c['documento'])),c['classe_esperada'])

if __name__=='__main__':
    unittest.main(verbosity=2)
