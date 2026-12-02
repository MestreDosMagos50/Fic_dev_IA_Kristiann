"""Painel local: biblioteca padrão, arquivos permitidos e ações Python fixas."""
import argparse
import json
import mimetypes
import os
from pathlib import Path
import re
import secrets
import subprocess
import sys
import threading
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit
from uuid import UUID

PASTA = Path(__file__).resolve().parent
BASE = PASTA.parent
REFERENCIA = BASE.parent / 'exemplos_referencia'
TOKEN = secrets.token_urlsafe(32)
LOCK = threading.Lock()
JOB = {'status':'ocioso', 'acao':None, 'linhas':[], 'codigo':None, 'resultado':None}
EXPLICACOES = [
    ('exemplo01.py','Gerente automático','O framework cria o gerente; os eventos mostram a quem ele delegou.'),
    ('exemplo02.py','Gerente definido','A regra na história do gerente orienta a distribuição a um especialista.'),
    ('exemplo03.py','Estado e sequência','O Flow registra, classifica e responde, compartilhando um estado Pydantic.'),
    ('exemplo04.py','Três caminhos','O router escolhe um ramo; or_ reúne as alternativas no registro final.'),
    ('exemplo05.py','Equipe dentro do Flow','Duas partidas são sincronizadas por and_; uma Crew faz a redação.'),
    ('exemplo06.py','Revisão e persistência','human_feedback aprova ou pede ajuste; persist grava o estado no SQLite.')]

def ler(path, padrao=None):
    try:
        return json.loads(path.read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return padrao

def snapshot():
    casos = ler(BASE / 'dados/manifestacoes.json', [])
    pedidos = [ler(p) for p in (BASE / 'resultados/painel').glob('*.json')]
    pedidos = sorted([p for p in pedidos if p and 'estado' in p],
                     key=lambda p:p.get('atualizado_em',''), reverse=True)
    historico = []
    for pasta in sorted((BASE / 'resultados').glob('[0-9]*'), reverse=True):
        if not pasta.is_dir():
            continue
        hierarquias = []
        for tipo in ('automatico','definido'):
            r = ler(pasta / f'hierarquia_{tipo}.json')
            if r:
                hierarquias.append(r)
        historico.append({'id':pasta.name, 'hierarquias':hierarquias,
                          'falha':ler(pasta/'falha.json'),
                          'manifesto':ler(pasta/'manifesto.json')})
    exemplos = [{'arquivo':nome,'titulo':titulo,'explicacao':texto,
                 'codigo':(REFERENCIA/nome).read_text(encoding='utf-8')}
                for nome,titulo,texto in EXPLICACOES if (REFERENCIA/nome).is_file()]
    return {'casos':casos, 'pedidos':pedidos, 'execucoes':historico,
            'desafio_regra':ler(BASE/'resultados/desafio/regra.json'),
            'desafio_modelo':ler(BASE/'resultados/desafio/comparacao_modelo.json'),
            'api_verificada':ler(BASE/'resultados/verificacao_chave_local.json'),
            'verificacao':ler(BASE/'resultados/verificacao.json'),
            'exemplos':exemplos, 'proveniencia_zip':ler(REFERENCIA/'PROVENIENCIA.json'),
            'fonte_dados':'Seis casos fictícios de compras e gestão documental.',
            'gerado_em':datetime.now(timezone.utc).isoformat()}

def validar(dados):
    if not isinstance(dados, dict):
        raise ValueError('Envie um objeto JSON.')
    acao = dados.get('acao')
    if acao in ('testes','gerentes','experimento'):
        return {'acao':acao}
    if acao == 'desafio':
        com_modelo = dados.get('com_modelo', False)
        if type(com_modelo) is not bool:
            raise ValueError('com_modelo deve ser verdadeiro ou falso.')
        return {'acao':acao,'com_modelo':com_modelo}
    if acao == 'novo':
        motor = dados.get('motor','didatico')
        classificacao = dados.get('classificacao','regra')
        if motor not in ('didatico','openai') or classificacao not in ('regra','modelo'):
            raise ValueError('Motor ou classificador inválido.')
        if motor == 'didatico' and classificacao != 'regra':
            raise ValueError('Classificação com modelo exige OpenAI.')
        texto = dados.get('texto','')
        if not isinstance(texto,str) or not 8 <= len(texto.split()) or len(texto)>4000:
            raise ValueError('O relato precisa ter pelo menos oito palavras e no máximo 4.000 caracteres.')
        caso_id = dados.get('caso_id','P1')
        if not isinstance(caso_id,str) or not re.fullmatch(r'[A-Za-z0-9_-]{1,40}',caso_id):
            raise ValueError('Identificador do caso inválido.')
        documento = dados.get('documento',{})
        campos = ('publicavel','contem_dados_pessoais','restricao_formal')
        if not isinstance(documento,dict) or any(type(documento.get(c)) is not bool for c in campos):
            raise ValueError('Informe os três metadados como valores booleanos.')
        return {'acao':acao,'motor':motor,'classificacao':classificacao,'texto':texto,
                'caso_id':caso_id,'documento':{c:documento[c] for c in campos}}
    if acao == 'parecer':
        identificador = dados.get('id','')
        try:
            if str(UUID(identificador)) != identificador:
                raise ValueError()
        except (ValueError, TypeError, AttributeError):
            raise ValueError('ID de fluxo inválido.') from None
        decisao = dados.get('decisao')
        parecer = dados.get('parecer','')
        if decisao not in ('aprovada','ajustar') or not isinstance(parecer,str) or len(parecer)>2000:
            raise ValueError('Parecer inválido.')
        if decisao=='ajustar' and not parecer.strip():
            raise ValueError('Explique o ajuste desejado.')
        return {'acao':acao,'id':identificador,'decisao':decisao,
                'parecer':parecer.strip() or 'Aprovo a minuta apresentada neste laboratório.'}
    raise ValueError('Ação desconhecida.')

def python_lab():
    for caminho in (BASE/'.venv/bin/python', BASE.parents[1]/'aula_04/mini_lab/.venv/bin/python'):
        if caminho.is_file():
            return str(caminho)
    return sys.executable

def acompanhar(processo, dados):
    try:
        if dados is not None:
            processo.stdin.write(json.dumps(dados,ensure_ascii=False))
            processo.stdin.close()
        for linha in processo.stdout:
            linha = re.sub(r'sk-[A-Za-z0-9_-]+','[credencial omitida]',linha.rstrip())
            with LOCK:
                JOB['linhas'].append(linha)
                JOB['linhas'] = JOB['linhas'][-180:]
                if linha.startswith('PAINEL_RESULTADO='):
                    JOB['resultado'] = json.loads(linha.split('=',1)[1])
        codigo = processo.wait()
        with LOCK:
            JOB.update(status='concluido' if codigo==0 else 'erro',codigo=codigo)
    except Exception as exc:
        with LOCK:
            JOB.update(status='erro',codigo=-1)
            JOB['linhas'].append('Falha no acompanhamento: ' + type(exc).__name__)

def iniciar(dados):
    dados = validar(dados)
    acao = dados['acao']
    fixos = {'testes':['src/testes.py'],
             'gerentes':['src/executar.py','--etapa','hierarquia'],
             'experimento':['src/executar.py','--simular-revisao']}
    argumentos = fixos.get(acao,['interface/trabalhador.py'])
    with LOCK:
        if JOB['status']=='executando':
            raise RuntimeError('Já existe uma ação em execução. Aguarde sua conclusão.')
        processo = subprocess.Popen([python_lab(),'-u',*argumentos],cwd=BASE,
            stdin=subprocess.PIPE if acao not in fixos else subprocess.DEVNULL,
            stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding='utf-8',errors='replace')
        JOB.update(status='executando',acao=acao,linhas=[],codigo=None,resultado=None)
    threading.Thread(target=acompanhar,args=(processo,None if acao in fixos else dados),daemon=True).start()

def arquivo_publico(path):
    estaticos = {'/':'index.html','/index.html':'index.html','/app.js':'app.js',
                 '/modelo.js':'modelo.js','/estilo.css':'estilo.css','/dados.js':'dados.js'}
    if path in estaticos:
        return PASTA / estaticos[path]
    if re.fullmatch(r'/diagramas/(basico|completo)/(basico|completo)(_script\.js|_style\.css|\.html)',path):
        return BASE / path.lstrip('/')
    return None

class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args):
        pass

    def responder(self,conteudo,status=200,tipo='application/json; charset=utf-8'):
        if isinstance(conteudo,(dict,list)):
            conteudo = json.dumps(conteudo,ensure_ascii=False)
        if isinstance(conteudo,str):
            conteudo = conteudo.encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type',tipo)
        self.send_header('Content-Length',str(len(conteudo)))
        self.send_header('Cache-Control','no-store')
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('Referrer-Policy','no-referrer')
        if not self.path.startswith('/diagramas/'):
            self.send_header('Content-Security-Policy',
                "default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; connect-src 'self'; base-uri 'none'; frame-ancestors 'none'")
        self.end_headers()
        self.wfile.write(conteudo)

    def host_valido(self):
        return self.headers.get('Host') in {f'127.0.0.1:{self.server.server_port}',f'localhost:{self.server.server_port}'}

    def do_GET(self):
        if not self.host_valido():
            return self.responder({'erro':'Endereço não permitido.'},403)
        path = urlsplit(self.path).path
        if path=='/api/dados':
            return self.responder(snapshot())
        if path=='/api/sessao':
            return self.responder({'token':TOKEN})
        if path=='/api/atividade':
            with LOCK:
                return self.responder(dict(JOB))
        arquivo = arquivo_publico(path)
        if arquivo is None or not arquivo.is_file():
            return self.responder({'erro':'Arquivo não encontrado.'},404)
        tipo = mimetypes.guess_type(arquivo.name)[0] or 'application/octet-stream'
        return self.responder(arquivo.read_bytes(),tipo=tipo+'; charset=utf-8')

    def do_POST(self):
        origem = self.headers.get('Origin')
        origem_valida = origem is None or origem in {f'http://127.0.0.1:{self.server.server_port}',f'http://localhost:{self.server.server_port}'}
        if not self.host_valido() or not origem_valida or not secrets.compare_digest(self.headers.get('X-Lab-Token',''),TOKEN):
            return self.responder({'erro':'Recarregue o painel local para executar ações.'},403)
        if self.path!='/api/acao':
            return self.responder({'erro':'Ação não encontrada.'},404)
        try:
            tamanho = int(self.headers.get('Content-Length','0'))
            if not 1<=tamanho<=32768:
                raise ValueError('Requisição inválida.')
            iniciar(json.loads(self.rfile.read(tamanho)))
            return self.responder({'ok':True},202)
        except (ValueError,TypeError) as exc:
            return self.responder({'erro':str(exc)},400)
        except RuntimeError as exc:
            return self.responder({'erro':str(exc)},409)
        except OSError:
            return self.responder({'erro':'Não foi possível iniciar o Python do laboratório.'},500)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--porta',type=int,default=8765)
    args = parser.parse_args()
    try:
        servidor = ThreadingHTTPServer(('127.0.0.1',args.porta),Handler)
    except OSError:
        raise SystemExit(f'Não foi possível abrir a porta {args.porta}. Execute este comando no terminal do computador ou use --porta 8766.')
    print(f'Laboratório da aula 05: http://127.0.0.1:{args.porta}',flush=True)
    print('Ctrl+C encerra o painel. Resultados e pareceres permanecem no SQLite.',flush=True)
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        servidor.server_close()

if __name__=='__main__':
    main()
