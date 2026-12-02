# ============================================================
# Aula 13 – Construindo um Assistente de Documentos
# Exemplo 01: Extração de Texto com Rastreabilidade de Páginas e Chunking
# ============================================================
"""Lê arquivos PDF página a página e divide em trechos sem cruzar fronteiras de página.

Garante que cada trecho tenha uma única página de origem rastreável,
descartando páginas sem texto e sinalizando necessidade de OCR.
"""

import pathlib
import sys
import pymupdf


def extrair_paginas(caminho_pdf: str) -> list[dict]:
    """Extrai o texto de cada página, descartando páginas sem texto."""
    documento = pymupdf.open(caminho_pdf)
    paginas = []

    for indice in range(len(documento)):
        texto = documento[indice].get_text().strip()
        if texto:
            paginas.append({
                "pagina": indice + 1,  # numeração humana, começa em 1
                "texto": texto,
                "caracteres": len(texto),
            })

    documento.close()

    if not paginas:
        raise ValueError(
            "Nenhum texto extraído: o arquivo provavelmente é digitalizado "
            "e exige OCR — ver Aula 06."
        )

    return paginas


def dividir_em_trechos(paginas: list[dict], tamanho: int = 600, sobreposicao: int = 100) -> list[dict]:
    """Divide cada página em trechos, mantendo a referência de origem sem cruzar fronteiras de página."""
    trechos, contador = [], 0

    for pagina_info in paginas:
        texto, pagina = pagina_info["texto"], pagina_info["pagina"]
        inicio = 0

        while inicio < len(texto):
            fim = min(inicio + tamanho, len(texto))

            # Preferir o fim de uma sentença, desde que ele esteja na
            # segunda metade do trecho (evita fatias muito curtas).
            if fim < len(texto):
                ponto = texto.rfind(".", inicio + tamanho // 2, fim)
                if ponto != -1:
                    fim = ponto + 1

            conteudo = texto[inicio:fim].strip()
            if conteudo:
                trechos.append({
                    "id": f"p{pagina}_t{contador}",
                    "texto": conteudo,
                    "pagina": pagina,
                    "posicao": inicio,
                })
                contador += 1

            if fim >= len(texto):
                break
            inicio = max(inicio + 1, fim - sobreposicao)

    return trechos


def main():
    if len(sys.argv) < 2:
        print("Uso: python exemplo01.py <arquivo.pdf>")
        sys.exit(1)

    caminho = sys.argv[1]
    nome = pathlib.Path(caminho).name
    print(f"=== Extração: {nome} ===")
    try:
        paginas = extrair_paginas(caminho)
        for p in paginas:
            trecho_prev = p["texto"].replace("\n", " ")[:60]
            print(f"Página {p['pagina']} ({p['caracteres']} chars): {trecho_prev}...")

        trechos = dividir_em_trechos(paginas)
        print(f"\nTotal: {len(trechos)} trechos em {len(paginas)} páginas.")
    except ValueError as erro:
        print(f"Erro na extração: {erro}")


if __name__ == "__main__":
    main()
