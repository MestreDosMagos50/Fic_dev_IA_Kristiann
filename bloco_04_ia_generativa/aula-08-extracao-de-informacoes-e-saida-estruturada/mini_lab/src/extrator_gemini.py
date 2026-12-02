# ==============================================================================
# Aula 08 — Mini LAB: Extração Estruturada com Google Gemini (SDK google-genai)
# Script complementar demonstrando a mesma tarefa no ecossistema Gemini
# ==============================================================================

import json
import os
import sys
import time
from pathlib import Path
from dotenv import load_dotenv
from google import genai
from google.genai import types

# Assegura que o diretório atual de src está no sys.path
DIRETORIO_SRC = Path(__file__).resolve().parent
sys.path.insert(0, str(DIRETORIO_SRC))

from esquema import NotaEmpenho
from validadores import validar_regras_negocio

load_dotenv()
if not os.getenv("GEMINI_API_KEY") and not os.getenv("GOOGLE_API_KEY"):
    load_dotenv(DIRETORIO_SRC.parent / ".env")

# Obtém a chave verificando GEMINI_API_KEY, GOOGLE_API_KEY ou fallback inteligente de OPENAI_API_KEY
CHAVE_GEMINI = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
if not CHAVE_GEMINI:
    openai_env = os.getenv("OPENAI_API_KEY", "")
    if openai_env.startswith("AQ.") or openai_env.startswith("AIzaSy"):
        CHAVE_GEMINI = openai_env

MODELOS_TENTAR = ["gemini-3.1-flash-lite", "gemini-3.5-flash"]

PASTA_DOCS = DIRETORIO_SRC.parent / "documentos"
PASTA_RESULTADOS = DIRETORIO_SRC.parent / "resultados"
PASTA_RESULTADOS.mkdir(parents=True, exist_ok=True)


def extrair_empenho_gemini(caminho_doc: Path) -> NotaEmpenho:
    """Extrai os dados estruturados utilizando o Google Gemini com response_schema Pydantic."""
    if not CHAVE_GEMINI or CHAVE_GEMINI.startswith("sua-chave"):
        raise ValueError(
            "GEMINI_API_KEY não configurada no .env. "
            "Gere uma chave gratuita em: https://aistudio.google.com/apikey"
        )

    cliente = genai.Client(api_key=CHAVE_GEMINI)
    texto = caminho_doc.read_text(encoding="utf-8")

    prompt = (
        "Você é um auditor contábil governamental de alta precisão. "
        "Extraia os dados estruturados desta Nota de Empenho orçamentário. "
        "Não infira valores nem altere números, datas ou CNPJ.\n\n"
        f"{texto}"
    )

    config = types.GenerateContentConfig(
        response_mime_type="application/json",
        response_schema=NotaEmpenho,
        temperature=0.0,
    )

    ultimo_erro = None
    # Tenta até 3 vezes por modelo com recuo em caso de pico de demanda (503)
    for tentativa in range(1, 4):
        for modelo in MODELOS_TENTAR:
            try:
                resposta = cliente.models.generate_content(
                    model=modelo,
                    contents=prompt,
                    config=config,
                )
                dados_dict = json.loads(resposta.text)
                return NotaEmpenho.model_validate(dados_dict)
            except Exception as e:
                ultimo_erro = e
                time.sleep(2)
                continue

    raise RuntimeError(f"Falha ao consultar modelos do Gemini após tentativas: {ultimo_erro}")


def executar_auditoria_gemini():
    """Executa a auditoria dos documentos através do modelo Gemini."""
    print("=" * 75)
    print("EXTRAÇÃO ESTRUTURADA EM LOTE COM GOOGLE GEMINI (AO VIVO)")
    print(f"Chave carregada: {CHAVE_GEMINI[:6]}...{CHAVE_GEMINI[-4:]}")
    print("=" * 75)

    resultados_gemini = []
    arquivos = sorted(list(PASTA_DOCS.glob("*.txt")))

    for idx, arquivo in enumerate(arquivos, start=1):
        nome = arquivo.name
        print(f"\n>>> Processando Documento {idx}/{len(arquivos)}: {nome}")
        try:
            empenho = extrair_empenho_gemini(arquivo)
            print(f"    [CAMADA 1 - ESQUEMA GEMINI]: Objeto Pydantic gerado com sucesso!")
            print(f"         Empenho: {empenho.numero_empenho} | Credor: {empenho.credor_nome}")
            print(f"         Itens Extraídos: {len(empenho.itens)} | Total Declarado: R$ {empenho.valor_total_empenho:,.2f}")

            alertas = validar_regras_negocio(empenho)
            situacao = "APROVADO" if len(alertas) == 0 else "RETIDO"
            if situacao == "APROVADO":
                print(f"    [CAMADA 2 - REGRAS NEGÓCIO]: Situação: [ APROVADO ] (0 alertas)")
            else:
                print(f"    [CAMADA 2 - REGRAS NEGÓCIO]: Situação: [ RETIDO ] ({len(alertas)} alertas):")
                for al in alertas:
                    print(f"         - {al}")

            resultados_gemini.append({
                "arquivo": nome,
                "numero_empenho": empenho.numero_empenho,
                "situacao": situacao,
                "alertas": alertas,
                "dados_extraidos": empenho.model_dump(),
            })

        except Exception as e:
            print(f"    [FALHA NO DOCUMENTO {nome}]: {e}")
            resultados_gemini.append({
                "arquivo": nome,
                "situacao": "ERRO",
                "alertas": [str(e)],
                "dados_extraidos": None,
            })

        # Pausa entre documentos para respeitar limites de requisições por minuto
        if idx < len(arquivos):
            time.sleep(2)

    caminho_saida = PASTA_RESULTADOS / "resultado_extracao_gemini.json"
    caminho_saida.write_text(json.dumps(resultados_gemini, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\n[SUCESSO] Auditoria via Gemini concluída com sucesso! Resultados salvos em:\n{caminho_saida}")


if __name__ == "__main__":
    executar_auditoria_gemini()
