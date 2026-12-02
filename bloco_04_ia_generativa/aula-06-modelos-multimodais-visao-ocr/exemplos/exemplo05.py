# ============================================================
# Aula 06 – Modelos Multimodais: Visão e OCR
# Módulo: IA Generativa | Curso: Formação em IA – UNEMAT/RISC
# Exemplo 05: Pipeline de digitalização de acervo com controle de custo
# Seção 6 – Riscos, Custo e Controle de Qualidade
# Requisitos: pip install openai python-dotenv
# ============================================================

import base64
import hashlib
import json
import time
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
cliente = OpenAI()

MODELO = "gpt-5.6-luna"

# Preços por 1 milhão de tokens, em dólares, para gpt-5.6-luna em contexto curto.
# Fonte: https://developers.openai.com/api/docs/pricing (consultada em ago. 2026).
# Confira sempre na página oficial antes de estimar orçamento: o valor muda,
# mas o consumo de tokens medido pelo script permanece válido.
PRECO_ENTRADA = 0.20
PRECO_SAIDA = 1.20

TIPOS_MIME = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg"}

PROMPT_TRANSCRICAO = """Você transcreve documentos de arquivo público. Siga estas regras:

1. Transcreva o texto integralmente, na ordem de leitura da página.
2. Preserve a grafia original, inclusive a ausência de acentos e os erros do documento.
3. Não corrija, não complete e não modernize nenhuma informação.
4. Escreva [ilegível] em cada trecho que não puder ser lido com segurança.
5. Reproduza quadros e tabelas como tabela em Markdown.
6. Descreva carimbos, brasões e assinaturas entre colchetes, por exemplo [carimbo: APROVADO].

Devolva apenas a transcrição, sem comentários."""

PROMPT_METADADOS = """A partir da transcrição abaixo, devolva um objeto JSON com estes campos,
exigidos pelo Anexo II do Decreto nº 10.278/2020:

titulo, tipo_documental, autor, assunto, data_documento (DD/MM/AAAA ou null),
numero_documento, numero_processo, interessado, valores_monetarios (lista),
trechos_ilegiveis (quantidade de ocorrências de [ilegível]).

Use null quando a informação não constar do documento. Não invente nenhum valor.
Responda somente com o JSON.

TRANSCRIÇÃO:
"""


def data_url(caminho: Path) -> str:
    tipo = TIPOS_MIME[caminho.suffix.lower()]
    dados = base64.standard_b64encode(caminho.read_bytes()).decode("utf-8")
    return f"data:{tipo};base64,{dados}"


def custo(entrada: int, saida: int) -> float:
    return entrada / 1e6 * PRECO_ENTRADA + saida / 1e6 * PRECO_SAIDA


def transcrever_pagina(caminho: Path) -> dict:
    """Transcreve uma página e devolve texto, consumo e custo."""
    inicio = time.time()
    resposta = cliente.responses.create(
        model=MODELO,
        input=[
            {
                "role": "user",
                "content": [
                    {"type": "input_text", "text": PROMPT_TRANSCRICAO},
                    # detail="high" evita que uma digitalização em 300 dpi seja
                    # enviada em resolução original, o que multiplica o custo.
                    {"type": "input_image", "image_url": data_url(caminho), "detail": "high"},
                ],
            }
        ],
        max_output_tokens=6000,
    )
    uso = resposta.usage
    raciocinio = getattr(uso.output_tokens_details, "reasoning_tokens", 0)
    return {
        "texto": resposta.output_text.strip(),
        "segundos": round(time.time() - inicio, 1),
        "tokens_entrada": uso.input_tokens,
        "tokens_saida": uso.output_tokens,
        "tokens_raciocinio": raciocinio,
        "custo_usd": round(custo(uso.input_tokens, uso.output_tokens), 5),
    }


def extrair_metadados(transcricao: str) -> dict:
    """Deriva os metadados exigidos pelo Decreto nº 10.278/2020 da transcrição."""
    resposta = cliente.responses.create(
        model=MODELO,
        input=PROMPT_METADADOS + transcricao,
        text={"format": {"type": "json_object"}},
        max_output_tokens=2000,
    )
    return json.loads(resposta.output_text)


def digitalizar(caminho_imagem: str, pasta_saida: str = "saida") -> dict:
    """Executa o ciclo completo de uma página: transcrição, metadados e registro."""
    origem = Path(caminho_imagem)
    destino = Path(pasta_saida)
    destino.mkdir(exist_ok=True)

    pagina = transcrever_pagina(origem)
    metadados = extrair_metadados(pagina["texto"])

    registro = {
        "identificador_documento": hashlib.sha256(origem.read_bytes()).hexdigest()[:16],
        "arquivo_origem": origem.name,
        "hash_sha256": hashlib.sha256(origem.read_bytes()).hexdigest(),
        "data_digitalizacao": datetime.now().isoformat(timespec="seconds"),
        "local_digitalizacao": "Cuiabá-MT",
        "responsavel_digitalizacao": "SEMA-MT / Superintendência de Gestão Documental",
        "motor_ocr": MODELO,
        "metadados": metadados,
        "consumo": {
            "tokens_entrada": pagina["tokens_entrada"],
            "tokens_saida": pagina["tokens_saida"],
            "tokens_raciocinio": pagina["tokens_raciocinio"],
            "custo_usd": pagina["custo_usd"],
            "segundos": pagina["segundos"],
        },
        # Página com trecho ilegível vai obrigatoriamente para conferência humana.
        "revisao_humana_obrigatoria": "[ilegível]" in pagina["texto"],
    }

    (destino / f"{origem.stem}.md").write_text(pagina["texto"], encoding="utf-8")
    (destino / f"{origem.stem}.json").write_text(
        json.dumps(registro, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return registro


if __name__ == "__main__":
    total = 0.0
    for arquivo in ("documento_teste.png", "documento_degradado.png"):
        r = digitalizar(arquivo)
        total += r["consumo"]["custo_usd"]
        print(f"\n=== {arquivo}")
        print(f"  título ............ {r['metadados'].get('titulo')}")
        print(f"  tipo documental ... {r['metadados'].get('tipo_documental')}")
        print(f"  nº do documento ... {r['metadados'].get('numero_documento')}")
        print(f"  nº do processo .... {r['metadados'].get('numero_processo')}")
        print(f"  data .............. {r['metadados'].get('data_documento')}")
        print(f"  trechos ilegíveis . {r['metadados'].get('trechos_ilegiveis')}")
        print(f"  revisão humana .... {r['revisao_humana_obrigatoria']}")
        print(
            f"  consumo ........... {r['consumo']['tokens_entrada']} entrada + "
            f"{r['consumo']['tokens_saida']} saída "
            f"({r['consumo']['tokens_raciocinio']} de raciocínio) "
            f"= US$ {r['consumo']['custo_usd']:.5f} em {r['consumo']['segundos']}s"
        )

    print(f"\nCusto das duas páginas: US$ {total:.5f}")
    print(f"Projeção para 372.000 páginas: US$ {total / 2 * 372_000:,.2f}")
