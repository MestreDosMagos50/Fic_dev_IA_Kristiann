"""Filtro local e configuração do guardrail brasileiro, sem mascarar protocolo."""
import re

PADROES = {
    "CPF": r"\b\d{3}\.\d{3}\.\d{3}-\d{2}\b|\b\d{11}\b",
    "RG": r"\b\d{2}\.\d{3}\.\d{3}-[\dXx]\b",
    "TELEFONE": r"\(\d{2}\)\s?\d{4,5}-?\d{4}\b",
    "EMAIL": r"\b[\w.\-+]+@[\w.\-]+\.[a-zA-Z]{2,}\b",
}


def proteger(texto):
    """Substitui ocorrências por marcadores; o mapa só existe na memória local."""
    mapa = {}
    for tipo, padrao in PADROES.items():
        def substituir(match):
            marcador = f"⟦{tipo}_{len(mapa) + 1}⟧"
            mapa[marcador] = match.group()
            return marcador
        texto = re.sub(padrao, substituir, texto)
    return texto, mapa


def restaurar(texto, mapa):
    for marcador, valor in mapa.items():
        texto = texto.replace(marcador, valor)
    return texto


def sanear(valor):
    """Aplica a máscara a todos os textos de um registro antes de persistir."""
    if isinstance(valor, str):
        return proteger(valor)[0]
    if isinstance(valor, dict):
        return {k: sanear(v) for k, v in valor.items()}
    if isinstance(valor, (list, tuple)):
        return [sanear(v) for v in valor]
    return valor


def guardrail():
    from agno.guardrails import PIIDetectionGuardrail

    return PIIDetectionGuardrail(
        mask_pii=True,
        enable_ssn_check=False,
        enable_credit_card_check=False,
        enable_phone_check=False,
        enable_email_check=False,
        custom_patterns=PADROES,
    )
