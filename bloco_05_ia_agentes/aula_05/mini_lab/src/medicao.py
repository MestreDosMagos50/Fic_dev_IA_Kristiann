"""Conta requisições HTTP reais, inclusive erros e conversões de estrutura."""
import json
import threading
import time
import httpx

CHAMADAS = []
_ORIGINAL = httpx.Client.send
_LOCK = threading.Lock()

def _send(client, request, *args, **kwargs):
    if request.url.host != 'api.openai.com' or not request.url.path.endswith(('/chat/completions', '/responses')):
        return _ORIGINAL(client, request, *args, **kwargs)
    inicio = time.perf_counter()
    registro = {'endpoint': request.url.path}
    try:
        registro['modelo'] = json.loads(request.content).get('model')
        resposta = _ORIGINAL(client, request, *args, **kwargs)
        resposta.read()
        corpo = resposta.json()
        uso = corpo.get('usage') or {}
        registro.update(status=resposta.status_code, id=corpo.get('id'),
                        entrada=uso.get('prompt_tokens', uso.get('input_tokens', 0)),
                        saida=uso.get('completion_tokens', uso.get('output_tokens', 0)))
        return resposta
    except Exception as exc:
        registro['erro_tipo'] = type(exc).__name__
        raise
    finally:
        registro['segundos'] = round(time.perf_counter() - inicio, 3)
        with _LOCK:
            CHAMADAS.append(registro)

def instrumentar():
    httpx.Client.send = _send

def resumo(inicio=0):
    itens = CHAMADAS[inicio:]
    return {'chamadas_http': len(itens),
            'sucessos_http': sum(x.get('status') == 200 for x in itens),
            'tokens_entrada': sum(x.get('entrada', 0) for x in itens),
            'tokens_saida': sum(x.get('saida', 0) for x in itens),
            'requisicoes': itens.copy()}
