"""Implementação dos pipelines RAG Ingênuo e Protegido (com 3 Guardas).

Baseado nos Exemplos 04 e 05 da Aula 12:
- Guarda 1: Limiar de similaridade empírico
- Guarda 2: Contrato estrito de saída com recusa padronizada ("NÃO ENCONTRADO")
- Guarda 3: Detector de ancoragem numérica para eliminar alucinações e cálculos
"""

import os
import pathlib
import re
import unicodedata
from typing import List, Tuple, Dict, Any

from dotenv import load_dotenv
from openai import OpenAI

PASTA_SRC = pathlib.Path(__file__).parent
PASTA_LAB = PASTA_SRC.parent
load_dotenv(PASTA_LAB / ".env")

cliente = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
MODELO_LLM = "gpt-5.6-luna"

RECUSA = "NÃO ENCONTRADO"
NUMERO = re.compile(r"\d+(?:[.,]\d+)*\s*%?")

PROMPT_INGENUO = """Responda à pergunta com base nos trechos abaixo.
Cite a fonte no formato [n].

TRECHOS:
{contexto}

PERGUNTA: {pergunta}
RESPOSTA:"""

PROMPT_COM_CONTRATO = """Você responde sobre editais de licitação do Estado de \
Mato Grosso para uso em processo administrativo.

Regras invioláveis:
1. Use exclusivamente os trechos numerados abaixo. Conhecimento próprio é proibido.
2. Não calcule, não estime e não deduza valores que não estejam escritos.
3. Confira se o trecho se refere ao edital sobre o qual se pergunta.
4. Se a resposta não estiver literalmente nos trechos, escreva apenas: {recusa}
5. Cite a fonte no formato [n] ao final de cada afirmação.

TRECHOS:
{contexto}

PERGUNTA: {pergunta}
RESPOSTA:"""


def normalizar(s: str) -> str:
    """Normaliza texto para comparações insensíveis a acentos e caixa."""
    if not s:
        return ""
    s = unicodedata.normalize("NFD", str(s).lower())
    return "".join(c for c in s if unicodedata.category(c) != "Mn")


def margem(recuperados: List[Tuple[dict, float]]) -> float:
    """Calcula a diferença de similaridade entre o 1º e o último trecho recuperado."""
    if not recuperados:
        return 0.0
    return float(recuperados[0][1] - recuperados[-1][1])


def ancoragem(resposta: str, recuperados: List[Tuple[dict, float]]) -> Tuple[int, List[str]]:
    """Verifica se cada número/porcentagem da resposta existe no contexto recuperado.

    Detector da Falha 3: detecta cálculos indevidos, deduções e alucinações numéricas.
    """
    contexto = " ".join(normalizar(c["texto"]) for c, _ in recuperados)
    numeros = [n.strip() for n in NUMERO.findall(resposta)]
    # Ignora índices de citação entre colchetes como [1], [2] quando conferidos
    orfaos = []
    for n in numeros:
        n_norm = normalizar(n)
        # Se for apenas o índice de uma citação [1] a [9], não conta como número de negócio
        if n_norm in {"1", "2", "3", "4", "5"} and f"[{n}]" in resposta and n_norm not in contexto:
            continue
        if n_norm not in contexto:
            orfaos.append(n)
    return len(numeros), orfaos


def gerar_resposta_llm(pergunta: str, recuperados: List[Tuple[dict, float]], template_prompt: str) -> Tuple[str, Any]:
    """Invoca o modelo gerador com o contexto montado."""
    contexto = "\n\n".join(f"[{i + 1}] ({c['origem']}) {c['texto']}" for i, (c, _) in enumerate(recuperados))
    prompt = template_prompt.format(contexto=contexto, pergunta=pergunta)
    r = cliente.chat.completions.create(
        model=MODELO_LLM,
        messages=[{"role": "user", "content": prompt}],
        max_completion_tokens=300,
        reasoning_effort="none",
    )
    return r.choices[0].message.content.strip(), r.usage


def executar_pipeline_ingenuo(pergunta: str, recuperados: List[Tuple[dict, float]]) -> Dict[str, Any]:
    """Pipeline sem regras defensivas (sujeito às 3 falhas típicas)."""
    texto, uso = gerar_resposta_llm(pergunta, recuperados, PROMPT_INGENUO)
    qtd_num, orfaos = ancoragem(texto, recuperados)
    return {
        "resposta": texto,
        "tokens_prompt": uso.prompt_tokens,
        "tokens_saida": uso.completion_tokens,
        "orfaos": orfaos,
        "tem_orfaos": bool(orfaos),
        "recusou": normalizar(RECUSA) in normalizar(texto)
    }


def executar_pipeline_protegido(pergunta: str, recuperados: List[Tuple[dict, float]], limiar: float = 0.50) -> Dict[str, Any]:
    """Pipeline protegido com interceptação pelas 3 Guardas sequenciais."""
    # Guarda 1: Limiar de similaridade
    top1_sim = recuperados[0][1]
    if top1_sim < limiar:
        return {
            "resposta": RECUSA,
            "motivo": f"similaridade {top1_sim:.3f} abaixo do limiar calibrado {limiar:.2f}",
            "guarda_acionada": 1,
            "orfaos": [],
            "tokens_prompt": 0,
            "tokens_saida": 0,
            "recusou": True
        }

    # Guarda 2: Contrato de saída
    prompt_contrato = PROMPT_COM_CONTRATO.replace("{recusa}", RECUSA)
    texto, uso = gerar_resposta_llm(pergunta, recuperados, prompt_contrato)

    if normalizar(RECUSA) in normalizar(texto):
        return {
            "resposta": RECUSA,
            "motivo": "o modelo declarou não encontrar nos trechos",
            "guarda_acionada": 2,
            "orfaos": [],
            "tokens_prompt": uso.prompt_tokens,
            "tokens_saida": uso.completion_tokens,
            "recusou": True
        }

    # Guarda 3: Verificação de ancoragem numérica
    qtd_num, orfaos = ancoragem(texto, recuperados)
    if orfaos:
        return {
            "resposta": RECUSA,
            "motivo": f"números sem lastro no contexto recuperado: {orfaos}",
            "guarda_acionada": 3,
            "orfaos": orfaos,
            "tokens_prompt": uso.prompt_tokens,
            "tokens_saida": uso.completion_tokens,
            "recusou": True
        }

    return {
        "resposta": texto,
        "motivo": "aprovado pelas três guardas",
        "guarda_acionada": 0,
        "orfaos": [],
        "tokens_prompt": uso.prompt_tokens,
        "tokens_saida": uso.completion_tokens,
        "recusou": False
    }
