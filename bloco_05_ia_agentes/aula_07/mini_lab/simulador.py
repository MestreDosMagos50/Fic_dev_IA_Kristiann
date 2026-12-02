"""Transporte HTTP fictício para testar o Agno real sem rede.

Não é um LLM e não mede tokens. A resposta é determinada por expressões
regulares sobre o contexto realmente recebido. Nunca acessa o gabarito.
"""
import json
import re

import httpx
from openai import OpenAI


def responder_contexto(messages):
    pergunta = messages[-1].get('content', '')
    contexto = '\n'.join(str(m.get('content', '')) for m in messages[:-1])
    # Regras exclusivamente para as falas deste caso fictício.
    pares = [
        ('nome', r'(?:Ana Ribeiro|Bruno Costa)'),
        ('protocolo', r'COMP-2026-\d+'),
        ('nota fiscal', r'NF-\d+'),
        ('documento fiscal', r'NF-\d+'),
        ('quantidades', r'\b(?:24|20)\b'),
        ('data', r'\d{2}/\d{2}/\d{4}'),
        ('canal', r'e-mail'),
        ('cpf', r'\d{3}\.\d{3}\.\d{3}-\d{2}'),
    ]
    encontrados = []
    for chave, padrao in pares:
        if chave in pergunta.lower():
            encontrados.extend(re.findall(padrao, contexto, re.I))
    if encontrados:
        return 'Dado no contexto: ' + ', '.join(dict.fromkeys(encontrados)) + '.'
    if '?' in pergunta:
        return 'Não sei; essa informação não está disponível no contexto.'
    return 'Relato recebido para esta demonstração de atendimento.'


def cliente_simulado(capturas=None):
    def handler(request):
        body = json.loads(request.content)
        if capturas is not None:
            capturas.append(body)
        texto = responder_contexto(body['messages'])
        # Não inventa usage: as métricas ficam indisponíveis neste modo.
        return httpx.Response(200, json={
            'id': 'chatcmpl-simulacao', 'object': 'chat.completion', 'created': 1,
            'model': 'simulador-deterministico-sem-tokens',
            'choices': [{'index': 0, 'finish_reason': 'stop',
                         'message': {'role': 'assistant', 'content': texto}}],
        })
    return OpenAI(api_key='simulacao-sem-chave-real',
                  http_client=httpx.Client(transport=httpx.MockTransport(handler)))
