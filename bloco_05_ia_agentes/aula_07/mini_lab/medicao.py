"""Contagem no transporte: inclui chamadas dos gerenciadores de memória/resumo."""
import json
import threading
import time

import httpx
from openai import OpenAI

from config import custo


class Medidor:
    def __init__(self):
        self.chamadas = []
        self.falhas_http = []
        self._lock = threading.Lock()

    def resposta(self, response):
        response.read()
        if not response.is_success:
            with self._lock:
                self.falhas_http.append(response.status_code)
            return
        body = response.json()
        usage = body.get('usage') or {}
        # Nunca registra prompts, cabeçalhos ou a chave.
        item = {
            'modelo': body.get('model'),
            'entrada': usage.get('prompt_tokens'),
            'saida': usage.get('completion_tokens'),
            'cache': (usage.get('prompt_tokens_details') or {}).get('cached_tokens', 0),
            'instante': time.time(),
        }
        with self._lock:
            self.chamadas.append(item)

    def totais(self, inicio=0):
        with self._lock:
            itens = list(self.chamadas[inicio:])
        completas = bool(itens) and all(x['entrada'] is not None and x['saida'] is not None for x in itens)
        entrada = sum(x['entrada'] for x in itens) if completas else None
        saida = sum(x['saida'] for x in itens) if completas else None
        return {'chamadas': len(itens), 'entrada': entrada, 'saida': saida,
                'usd_estimado': custo(entrada, saida),
                'tokens_cache': sum(x['cache'] for x in itens),
                'nota_custo': 'Estimativa sem desconto de cache; não equivale à fatura.'}


def cliente_medido(medidor):
    return OpenAI(timeout=25, max_retries=0,
                  http_client=httpx.Client(event_hooks={'response': [medidor.resposta]}))


def normalizar(texto):
    import re
    import unicodedata
    texto = unicodedata.normalize('NFKD', str(texto).lower())
    return re.sub(r'[^a-z0-9]', '', ''.join(c for c in texto if not unicodedata.combining(c)))


def conferir(texto, verificacao):
    if not verificacao:
        return None
    texto = normalizar(texto)
    return (all(normalizar(x) in texto for x in verificacao.get('deve_conter', []))
            and all(any(normalizar(x) in texto for x in grupo)
                    for grupo in verificacao.get('aceita_grupos', [])))


def ajuste_linear(valores):
    """Mínimos quadrados sobre os pontos efetivamente disponíveis."""
    pontos = [(i + 1, y) for i, y in enumerate(valores) if y is not None]
    if len(pontos) < 2:
        return None
    xm = sum(x for x, _ in pontos) / len(pontos)
    ym = sum(y for _, y in pontos) / len(pontos)
    a = sum((x-xm)*(y-ym) for x, y in pontos) / sum((x-xm)**2 for x, _ in pontos)
    return {'intercepto': ym-a*xm, 'crescimento_por_turno': a}


def ponto_virada(historico, resumo):
    """Extrapolação marginal e acumulada; usa TODAS as chamadas de cada turno."""
    import math
    b = ajuste_linear([t['consumo']['usd_estimado'] for t in historico['turnos']])
    custos = [t['consumo']['usd_estimado'] for t in resumo['turnos']]
    if not b or not custos or any(x is None for x in custos) or b['crescimento_por_turno'] <= 0:
        return {'disponivel': False, 'motivo': 'Medições completas e tarifas são necessárias.'}
    medio = sum(custos) / len(custos)
    a, s = b['intercepto'], b['crescimento_por_turno']
    return {
        'disponivel': True,
        'historico_usd_por_turno': b,
        'resumo_usd_medio_por_turno': medio,
        'turno_marginal_estimado': max(1, math.ceil((medio-a)/s)),
        'turno_acumulado_estimado': max(1, math.ceil(2*(medio-a)/s-1)),
        'hipotese': 'Histórico linear e custo médio do resumo constante; extrapolação de conversa curta, não cruzamento observado.',
    }


def gravar(caminho, valor):
    caminho.parent.mkdir(parents=True, exist_ok=True)
    caminho.write_text(json.dumps(valor, indent=2, ensure_ascii=False)+'\n', encoding='utf-8')
