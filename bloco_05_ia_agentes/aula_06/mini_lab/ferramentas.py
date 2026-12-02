"""Parte 1: quatro ferramentas Python puras, adaptadas dos exemplos da aula.

Setor adotado: compras e gestão documental. Toda a base é fictícia.
Não consulta sistemas estaduais nem estabelece prazos legais.
"""
import json
import math
import unicodedata
from datetime import date, timedelta
from decimal import Decimal, ROUND_HALF_UP

PROTOCOLOS = {
    "2026001234": {"assunto": "Compra de material de expediente", "situacao": "Em análise no setor de compras", "ultima_movimentacao": "2026-03-14"},
    "2026005678": {"assunto": "Solicitação de cópia de processo", "situacao": "Cópia disponível para conferência", "ultima_movimentacao": "2026-05-02"},
    "2026009012": {"assunto": "Prestação de contas de fornecedor", "situacao": "Aguardando documentação", "ultima_movimentacao": "2026-07-21"},
}
ORIENTACOES = {
    "documentacao": {"regra": "No exercício, a complementação usa 15 dias úteis após a última movimentação.", "dias": 15, "uteis": True},
    "recurso": {"regra": "No exercício, revisão interna usa 10 dias corridos após a ciência; não equivale a prazo legal.", "dias": 10, "uteis": False},
    "debito": {"regra": "Simulação: índice fixo de 0,42% ao mês, juros simples de 1% ao mês sobre o corrigido e multa de 2% apenas se houver atraso."},
}


def _json(fonte, **dados):
    return json.dumps({"fonte": fonte, "natureza": "dados fictícios para treinamento", **dados}, ensure_ascii=False)


def consultar_protocolo(numero: str) -> str:
    """Use para consultar um processo ou obter a data que inicia um cálculo.

    Args:
        numero: protocolo fictício com exatamente dez algarismos, ex. 2026009012.

    Returns:
        JSON com fonte, assunto, situacao e ultima_movimentacao (AAAA-MM-DD),
        ou erro explícito quando o número for inválido ou não estiver na base.
    """
    registro = PROTOCOLOS.get(numero.strip())
    if registro is None:
        return _json("protocolo_local", erro="Protocolo não localizado; confira os dez algarismos.")
    return _json("protocolo_local", numero=numero.strip(), **registro)


def calcular_prazo(data_inicial: str, dias: int, uteis: bool = True) -> str:
    """Use após obter a data de início e o número de dias na fonte ou no pedido.

    Args:
        data_inicial: data estrita AAAA-MM-DD, como 2026-07-21.
        dias: inteiro de 0 a 3660; exclui o dia inicial.
        uteis: True exclui sábados e domingos; False conta dias corridos.

    Returns:
        JSON com fonte, data inicial, vencimento AAAA-MM-DD e aviso de que
        feriados e suspensões não são considerados, ou erro de validação.
    """
    try:
        inicio = date.fromisoformat(data_inicial)
        if inicio.isoformat() != data_inicial:
            raise ValueError
    except (ValueError, TypeError):
        return _json("calendario_local", erro="Use uma data válida no formato AAAA-MM-DD.")
    if isinstance(dias, bool) or not isinstance(dias, int) or not 0 <= dias <= 3660:
        return _json("calendario_local", erro="dias deve ser um inteiro entre 0 e 3660.")
    if not isinstance(uteis, bool):
        return _json("calendario_local", erro="uteis deve ser booleano.")
    atual = inicio
    try:
        if not uteis:
            atual += timedelta(days=dias)
        else:
            restantes = dias
            while restantes:
                atual += timedelta(days=1)
                if atual.weekday() < 5:
                    restantes -= 1
    except OverflowError:
        return _json("calendario_local", erro="Data final fora do calendário suportado.")
    return _json("calendario_local", data_inicial=data_inicial, dias=dias, uteis=uteis,
                 vencimento=atual.isoformat(), ressalva="Exclui o dia inicial. Não considera feriados nem suspensões; conferir calendário do órgão.")


def consultar_manual_setor(assunto: str) -> str:
    """Use para obter a orientação didática antes de informar regras do setor.

    Args:
        assunto: documentação, recurso ou débito, em português.

    Returns:
        JSON com fonte, regra e, quando existir, dias e uteis necessários
        ao cálculo. Retorna erro se não houver orientação; não inventa norma.
    """
    termo = "".join(c for c in unicodedata.normalize("NFD", assunto.lower()) if not unicodedata.combining(c))
    for chave, regra in ORIENTACOES.items():
        if chave in termo:
            return _json("MAN-COMPRAS-01 (manual fictício, versão didática)", **regra)
    return _json("MAN-COMPRAS-01 (manual fictício)", erro="Assunto não cadastrado; solicitar conferência do servidor.")


def calcular_atualizacao_debito(valor_principal: float, meses_atraso: int, aplicar_multa: bool = True) -> str:
    """Use para simulação somente com principal e meses explicitamente informados.

    Args:
        valor_principal: número positivo finito em reais, ex. 4800.0.
        meses_atraso: inteiro de 0 a 1200.
        aplicar_multa: booleano; True aplica 2% somente quando há atraso.

    Returns:
        JSON com fonte, parcelas em reais com duas casas, total e taxas.
        Usa Decimal e arredondamento de centavos por parcela. É simulação,
        sem índice oficial nem guia de pagamento. Erros são explícitos.
    """
    if isinstance(valor_principal, bool) or not isinstance(valor_principal, (int, float)) or not math.isfinite(valor_principal) or not 0 < valor_principal <= 1e12:
        return _json("planilha_simulada", erro="Principal deve ser finito, positivo e até um trilhão.")
    if isinstance(meses_atraso, bool) or not isinstance(meses_atraso, int) or not 0 <= meses_atraso <= 1200 or not isinstance(aplicar_multa, bool):
        return _json("planilha_simulada", erro="Informe meses inteiros de 0 a 1200 e multa booleana.")
    centavo = Decimal("0.01")
    corrigido = (Decimal(str(valor_principal)) * Decimal("1.0042") ** meses_atraso).quantize(centavo, rounding=ROUND_HALF_UP)
    juros = (corrigido * Decimal("0.01") * meses_atraso).quantize(centavo, rounding=ROUND_HALF_UP)
    multa = (corrigido * Decimal("0.02")).quantize(centavo, rounding=ROUND_HALF_UP) if aplicar_multa and meses_atraso else Decimal("0")
    return _json("planilha_simulada", principal=f"{valor_principal:.2f}", corrigido=str(corrigido), juros=str(juros), multa=f"{multa:.2f}", total=str(corrigido + juros + multa), taxas="0,42% a.m.; juros 1% a.m.; multa 2% com atraso", ressalva="Simulação didática; não gera cobrança nem usa IPCA oficial.")


FUNCOES = [consultar_protocolo, calcular_prazo, consultar_manual_setor, calcular_atualizacao_debito]

if __name__ == "__main__":
    for resultado in [consultar_protocolo("2026009012"), calcular_prazo("2026-07-21", 15), consultar_manual_setor("documentação"), calcular_atualizacao_debito(4800, 5)]:
        print(resultado)
