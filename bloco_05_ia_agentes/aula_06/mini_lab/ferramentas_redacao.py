"""Três ferramentas Python puras e manual didático do setor escolhido."""
import json
import re

from privacidade import PADROES

MANUAL = {
    "resposta a e-mail do cidadão": [
        "Use 'Senhor(a)' ou 'Prezado(a) cidadão(ã)' quando não houver nome.",
        "Apresente o assunto e a situação sem jargão; preserve números de protocolo.",
        "Informe documentos necessários, próximo passo, prazo e canal institucional quando conhecidos.",
        "Se houver negativa, indique o fundamento informado e como solicitar revisão. Se faltarem dados, sinalize a lacuna sem inventar normas ou prazos.",
        "Feche com 'Atenciosamente' e a identificação do setor de compras e gestão documental.",
    ],
    "despacho": [
        "Dirija ao cargo ou ao setor, com assunto e protocolo identificados.",
        "Indique a decisão já tomada, fundamento informado, setor de destino e providência seguinte.",
        "Informe prazo, data e identificação funcional quando disponíveis; sinalize ausências.",
        "Use frases diretas, explique siglas e mantenha o mérito decidido pelo servidor.",
    ],
}


def consultar_manual_redacao(tipo_documento: str) -> str:
    """Use antes de reescrever para escolher regras do documento.

    Args:
        tipo_documento: 'resposta a e-mail do cidadão' ou 'despacho'.

    Returns:
        JSON com fonte didática, tipo e lista de regras, ou erro de tipo.
    """
    regras = MANUAL.get(tipo_documento.strip().lower())
    return json.dumps({"fonte": "MAN-COMPRAS-RED-01, manual fictício da atividade", "tipo": tipo_documento,
                       **({"regras": regras} if regras else {"erro": "Tipo não cadastrado."})}, ensure_ascii=False)


def verificar_dados_pessoais(texto: str) -> str:
    """Use para localizar dados pessoais ou marcadores na minuta antes de revisar.

    Args:
        texto: minuta completa em português, com dados ou marcadores locais.

    Returns:
        JSON com tipos e quantidades de CPF, RG, telefone e e-mail encontrados;
        nunca devolve os valores. A decisão de suprimir é do servidor.
        Expressões regulares não detectam todos os dados pessoais, como nomes.
    """
    achados = {}
    for tipo, padrao in PADROES.items():
        quantidade = len(re.findall(padrao, texto)) + len(re.findall(r"⟦" + tipo + r"_\d+⟧", texto))
        if quantidade:
            achados[tipo] = quantidade
    return json.dumps({"ocorrencias": achados, "decisao": "Servidor confere necessidade de cada dado; não suprimir automaticamente.",
                       "limite": "Busca por padrões, sem garantia de anonimização completa."}, ensure_ascii=False)


def medir_legibilidade(texto: str) -> str:
    """Use antes de reescrever para localizar frases com mais de trinta palavras.

    Args:
        texto: minuta completa em português.

    Returns:
        JSON com total de palavras e frases, média e número, tamanho e trecho
        de cada frase longa. Devolve zeros no texto vazio, sem dividir por zero.
    """
    frases = [f.strip() for f in re.split(r"(?<=[.!?])\s+|\n+", texto.strip()) if f.strip()]
    palavras = len(texto.split())
    return json.dumps({"palavras": palavras, "frases": len(frases),
                       "media": round(palavras / len(frases), 1) if frases else 0,
                       "longas": [{"numero": i, "palavras": len(f.split()), "trecho": f[:160]} for i, f in enumerate(frases, 1) if len(f.split()) > 30]}, ensure_ascii=False)


FERRAMENTAS = [consultar_manual_redacao, verificar_dados_pessoais, medir_legibilidade]
