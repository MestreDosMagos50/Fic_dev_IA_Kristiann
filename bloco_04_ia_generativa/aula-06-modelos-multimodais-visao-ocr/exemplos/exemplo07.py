# ============================================================
# Aula 06 – Modelos Multimodais: Visão e OCR
# Módulo: IA Generativa | Curso: Formação em IA – UNEMAT/RISC
# Exemplo 07: Modelo especializado em documento (EXEMPLO ILUSTRATIVO)
# Seção 4 – As Três Rotas do OCR em 2026
# Requisitos: pip install mistralai python-dotenv
# ------------------------------------------------------------
# ATENÇÃO: este exemplo NÃO foi executado na preparação do material,
# porque o ambiente do curso não dispõe de MISTRAL_API_KEY. A sintaxe
# foi conferida na documentação oficial (docs.mistral.ai) em agosto de
# 2026. Com uma chave própria, obtida em console.mistral.ai, ele funciona.
# ============================================================

import base64
import os
from pathlib import Path

from dotenv import load_dotenv
from mistralai.client import Mistral

load_dotenv()

cliente = Mistral(api_key=os.getenv("MISTRAL_API_KEY"))

# "mistral-ocr-latest" aponta para a versão mais recente da linha.
# Fixe uma versão explícita quando o resultado precisar ser reproduzível
# ao longo de um projeto de digitalização que dure meses.
MODELO = "mistral-ocr-latest"


def processar_documento(caminho_pdf: str) -> dict:
    """Processa um PDF local e devolve o texto e os blocos identificados.

    Diferentemente de um modelo de linguagem, o retorno traz a posição de
    cada bloco na página e um score de confiança, o que permite direcionar
    a conferência humana apenas aos trechos de baixa confiança.
    """
    pdf_base64 = base64.standard_b64encode(Path(caminho_pdf).read_bytes()).decode("utf-8")

    resposta = cliente.ocr.process(
        model=MODELO,
        document={
            "type": "document_url",
            "document_url": f"data:application/pdf;base64,{pdf_base64}",
        },
        table_format="html",
        include_blocks=True,
        confidence_scores_granularity="block",
        include_image_base64=False,
    )

    paginas = []
    for pagina in resposta.pages:
        paginas.append(
            {
                "indice": pagina.index,
                "markdown": pagina.markdown,
                "blocos": getattr(pagina, "blocks", []),
            }
        )
    return {"paginas": paginas, "total": len(paginas)}


def blocos_duvidosos(resultado: dict, limite: float = 0.90) -> list:
    """Lista os blocos cuja confiança ficou abaixo do limite estabelecido."""
    suspeitos = []
    for pagina in resultado["paginas"]:
        for bloco in pagina["blocos"]:
            confianca = getattr(bloco, "confidence", 1.0)
            if confianca < limite:
                suspeitos.append(
                    {
                        "pagina": pagina["indice"],
                        "tipo": getattr(bloco, "type", "desconhecido"),
                        "confianca": confianca,
                    }
                )
    return suspeitos


if __name__ == "__main__":
    resultado = processar_documento("documento_teste.pdf")
    print(f"Páginas processadas: {resultado['total']}\n")
    print(resultado["paginas"][0]["markdown"])

    suspeitos = blocos_duvidosos(resultado)
    print(f"\nBlocos abaixo de 90% de confiança: {len(suspeitos)}")
    for bloco in suspeitos:
        print(f"  página {bloco['pagina']} | {bloco['tipo']} | {bloco['confianca']:.2f}")
