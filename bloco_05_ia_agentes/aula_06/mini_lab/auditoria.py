"""Fronteira entre RunOutput e registros auditáveis, com falhas explícitas."""
from config import MODELO, ORIGEM_TARIFA, estimar_custo
from privacidade import sanear

MENSAGEM_ERRO = "Não foi possível concluir a consulta. Tente novamente ou solicite atendimento ao setor."


def concluida(resposta):
    status = getattr(resposta, "status", None)
    return str(getattr(status, "value", status)).lower() == "completed"


def mensagem_segura(resposta):
    return str(resposta.content) if concluida(resposta) else MENSAGEM_ERRO


def registro(resposta, segundos=0):
    metricas = getattr(resposta, "metrics", None)
    mensagens = getattr(resposta, "messages", None) or []
    entrada = getattr(metricas, "input_tokens", None)
    saida = getattr(metricas, "output_tokens", None)
    if not concluida(resposta) and entrada == 0 and saida == 0:
        entrada, saida = None, None
    chamadas = [m for m in mensagens if m.role == "assistant" and getattr(m, "metrics", None)]
    ferramentas = [{"nome": t.tool_name, "argumentos": t.tool_args, "resultado": getattr(t, "result", None)} for t in (getattr(resposta, "tools", None) or [])]
    return sanear({
        "status": "concluido" if concluida(resposta) else "erro",
        "modelo": MODELO, "resposta": mensagem_segura(resposta),
        "ferramentas": ferramentas, "chamadas_modelo": len(chamadas) if mensagens else None,
        "tokens_entrada": entrada, "tokens_saida": saida,
        "entrada_por_chamada": [getattr(m.metrics, "input_tokens", None) for m in chamadas],
        "custo_estimado_usd": estimar_custo(entrada, saida), "tarifa": ORIGEM_TARIFA,
        "segundos": round(segundos, 3),
    })


def falha(erro):
    # Não persiste str(erro): exceções de provedores podem conter o pedido.
    return {"status": "erro", "tipo_erro": type(erro).__name__, "resposta": MENSAGEM_ERRO,
            "ferramentas": [], "chamadas_modelo": None, "tokens_entrada": None,
            "tokens_saida": None, "custo_estimado_usd": None}


def projecao(registros, volume_diario=200, dias_mes=22):
    custos = [r["custo_estimado_usd"] for r in registros if r["status"] == "concluido" and r.get("custo_estimado_usd") is not None]
    media = sum(custos) / len(custos) if custos else None
    return {"volume_diario_hipotetico": volume_diario, "dias_mes_hipoteticos": dias_mes,
            "amostras_validas": len(custos), "custo_medio_usd": media,
            "custo_mensal_estimado_usd": media * volume_diario * dias_mes if media is not None else None,
            "ressalva": "Projeção apenas das execuções concluídas com consumo e tarifa conhecidos; não inclui falhas nem tributos."}
