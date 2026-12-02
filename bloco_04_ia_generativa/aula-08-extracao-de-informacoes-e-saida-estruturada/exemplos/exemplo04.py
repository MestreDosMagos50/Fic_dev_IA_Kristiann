# ============================================================
# Aula 08 – Extração de Informações e Saída Estruturada
# Módulo: IA Generativa | Curso: Formação em IA – UNEMAT/RISC
# Exemplo 04: Responses API e Chamada de Função (Tools)
# Seção 6 – Responses API como ponto moderno de entrada e restrição de reasoning em tools
# Requisitos: pip install openai pydantic python-dotenv
# ============================================================

import json
import os
from typing import Literal
from dotenv import load_dotenv
from openai import OpenAI
from pydantic import BaseModel, Field

load_dotenv()
cliente = OpenAI() if os.getenv("OPENAI_API_KEY") else None

MODELO = "gpt-5.6-luna"


# ------------------------------------------------------------
# 1. Esquema do Requerimento Administrativo
# ------------------------------------------------------------
class Requerimento(BaseModel):
    """Dados extraídos de um requerimento administrativo de servidor público."""

    requerente: str = Field(description="Nome completo do servidor requerente")
    matricula: str = Field(description="Matrícula funcional do servidor")
    cargo: str = Field(description="Cargo ocupado")
    lotacao: str = Field(description="Órgão ou unidade administrativa de lotação")
    tipo_pedido: Literal["licenca_saude", "licenca_premio", "ferias", "outro"] = Field(
        description="Classificação do tipo de pedido formulado"
    )
    dias_solicitados: int = Field(description="Total de dias solicitados")
    data_inicio: str = Field(description="Data de início solicitada no formato DD/MM/AAAA")


REQUERIMENTO_TEXTO = """
ILUSTRÍSSIMO SENHOR SECRETÁRIO DE ESTADO DE EDUCAÇÃO
REQUERIMENTO DE LICENÇA-PRÊMIO POR ASSIDUIDADE
Eu, MARCOS AURELIO DA SILVA, matrícula funcional nº 104.992-1, ocupante do cargo de
Professor de Educação Básica, lotado na Escola Estadual Dom Pedro II em Cuiabá-MT,
venho requerer a concessão de 30 dias de Licença-Prêmio relativa ao quinquênio 2018-2023,
com início programado para o dia 01/06/2026.
Nestes termos, pede deferimento.
Cuiabá, 10 de maio de 2026.
"""


def extrair_via_responses_parse():
    """Demonstra o uso de client.responses.parse com verificação de status."""
    print("\n--- 1. Extração Estruturada via Responses API (responses.parse) ---")

    if not cliente:
        print("Aviso: Chave OPENAI_API_KEY não configurada. Simulando resultado:")
        req = Requerimento(
            requerente="MARCOS AURELIO DA SILVA",
            matricula="104.992-1",
            cargo="Professor de Educação Básica",
            lotacao="Escola Estadual Dom Pedro II em Cuiabá-MT",
            tipo_pedido="licenca_premio",
            dias_solicitados=30,
            data_inicio="01/06/2026",
        )
        print(f"Objeto extraído: {req.requerente} | {req.tipo_pedido} | {req.dias_solicitados} dias | Início: {req.data_inicio}")
        return req

    try:
        # Na Responses API usa-se input no lugar de messages e text_format no lugar de response_format
        resposta = cliente.responses.parse(
            model=MODELO,
            input=[
                {"role": "system", "content": "Extraia dados de documentos administrativos com precisão."},
                {"role": "user", "content": f"Extraia os dados deste requerimento:\n\n{REQUERIMENTO_TEXTO}"},
            ],
            text_format=Requerimento,
            max_output_tokens=8000,
        )

        # Verificação do status de conclusão na Responses API
        if resposta.status != "completed":
            detalhes = getattr(resposta, "incomplete_details", "Desconhecido")
            raise RuntimeError(f"Resposta incompleta: {detalhes}")

        pedido: Requerimento = resposta.output_parsed
        print(f"Requerente: {pedido.requerente}")
        print(f"Matrícula: {pedido.matricula}")
        print(f"Tipo: {pedido.tipo_pedido}")
        print(f"Período: {pedido.dias_solicitados} dias a partir de {pedido.data_inicio}")
        return pedido
    except Exception as e:
        print(f"Falha na Responses API: {e}")
        return None


def extrair_via_function_calling_responses():
    """Demonstra disparo de operação com tools na Responses API."""
    print("\n--- 2. Chamada de Função (Tools) na Responses API ---")

    ferramentas = [
        {
            "type": "function",
            "name": "registrar_requerimento",
            "description": "Registra um requerimento de licença no sistema de gestão de pessoas.",
            "strict": True,
            "parameters": {
                "type": "object",
                "properties": {
                    "requerente": {"type": "string", "description": "Nome completo"},
                    "matricula": {"type": "string", "description": "Matrícula funcional"},
                    "tipo": {
                        "type": "string",
                        "enum": ["licenca_saude", "licenca_premio", "ferias", "outro"],
                        "description": "Tipo do pedido",
                    },
                    "dias": {"type": "integer", "description": "Dias solicitados"},
                    "data_inicio": {"type": "string", "description": "Início (DD/MM/AAAA)"},
                },
                "required": ["requerente", "matricula", "tipo", "dias", "data_inicio"],
                "additionalProperties": False,
            },
        }
    ]

    if not cliente:
        print("Aviso: Chave OPENAI_API_KEY não configurada. Simulando chamada de função capturada:")
        args = {
            "requerente": "MARCOS AURELIO DA SILVA",
            "matricula": "104.992-1",
            "tipo": "licenca_premio",
            "dias": 30,
            "data_inicio": "01/06/2026",
        }
        print(f"Função disparada: registrar_requerimento")
        print(f"Argumentos JSON validados: {args}")
        return args

    try:
        resposta = cliente.responses.create(
            model=MODELO,
            input=f"Registre este requerimento no sistema:\n\n{REQUERIMENTO_TEXTO}",
            tools=ferramentas,
            tool_choice="required",
            max_output_tokens=8000,
        )

        for item in resposta.output:
            if getattr(item, "type", None) == "function_call":
                argumentos = json.loads(item.arguments)
                print(f"Chamada de função gerada com sucesso: {item.name}")
                print(f"Argumentos extraídos: {json.dumps(argumentos, indent=2, ensure_ascii=False)}")
                return argumentos
    except Exception as e:
        print(f"Falha na chamada de função: {e}")
        return None


if __name__ == "__main__":
    print("=" * 65)
    print("Aula 08 - Exemplo 04: Responses API e Function Calling")
    print("=" * 65)
    extrair_via_responses_parse()
    extrair_via_function_calling_responses()
