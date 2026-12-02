"""Auditoria HTTP: inclui conversões, retentativas e delegações reais."""
import json
import time
import httpx
from config import custo

CHAMADAS = []
_ORIGINAL_SEND = httpx.Client.send

def _send(client, request, *args, **kwargs):
    registrar = request.url.host == "api.openai.com" and request.url.path.endswith(
        ("/chat/completions", "/responses"))
    if not registrar:
        return _ORIGINAL_SEND(client, request, *args, **kwargs)
    inicio = time.perf_counter()
    registro = {"endpoint": request.url.path, "status": None}
    try:
        payload = json.loads(request.content)
        registro["modelo_solicitado"] = payload.get("model")
        resposta = _ORIGINAL_SEND(client, request, *args, **kwargs)
        registro["status"] = resposta.status_code
        resposta.read()
        corpo = resposta.json()
        registro["id"] = corpo.get("id")
        registro["modelo_retornado"] = corpo.get("model")
        uso = corpo.get("usage") or {}
        entrada = uso.get("prompt_tokens", uso.get("input_tokens", 0))
        saida = uso.get("completion_tokens", uso.get("output_tokens", 0))
        detalhes = uso.get("prompt_tokens_details", uso.get("input_tokens_details")) or {}
        cache = detalhes.get("cached_tokens", 0)
        registro.update(entrada=entrada, saida=saida, cache=cache,
                        tokens=uso.get("total_tokens", entrada+saida),
                        custo_usd_estimado=custo(payload.get("model"), entrada, cache, saida))
        if resposta.status_code >= 400:
            registro["erro"] = corpo.get("error", {}).get("message", "Erro HTTP")
        return resposta
    except Exception as exc:
        registro["erro_tipo"] = type(exc).__name__
        raise
    finally:
        registro["segundos"] = round(time.perf_counter()-inicio, 4)
        CHAMADAS.append(registro)

def instrumentar():
    httpx.Client.send = _send

def resumir(chamadas):
    custos = [c.get("custo_usd_estimado") for c in chamadas]
    return {
        "chamadas": len(chamadas),
        "chamadas_sucesso": sum(c.get("status") == 200 for c in chamadas),
        "entrada": sum(c.get("entrada", 0) for c in chamadas),
        "saida": sum(c.get("saida", 0) for c in chamadas),
        "cache": sum(c.get("cache", 0) for c in chamadas),
        "tokens": sum(c.get("tokens", 0) for c in chamadas),
        "custo_usd_estimado": sum(custos) if all(c is not None for c in custos) else None,
        "requisicoes": chamadas
    }
