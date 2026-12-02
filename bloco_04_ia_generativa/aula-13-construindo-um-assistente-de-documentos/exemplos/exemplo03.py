# ============================================================
# Aula 13 – Construindo um Assistente de Documentos
# Exemplo 03: Bateria de Auditoria Automatizada e Calibração de Limiar
# ============================================================
"""Executa a bateria de auditoria de controle para avaliar fundamentação e recusa.

Verifica:
1. Se as perguntas com resposta citam a página esperada correta
2. Se as perguntas sem resposta no acervo são devidamente recusadas
3. Mede o impacto da calibração do limiar de similaridade (0.25 vs 0.45)
"""

import argparse
import pathlib
import re
import sys

# Importa o AssistenteDocumentos
try:
    from assistente import AssistenteDocumentos, RECUSA_PADRAO
except ImportError:
    from exemplo02 import AssistenteDocumentos, RECUSA_PADRAO

# Bateria de 10 perguntas: 7 com resposta conhecida e 3 sem resposta no acervo
BATERIA_10 = [
    # Documento 1: edital_pregao_014_2026.pdf
    (
        "Qual o prazo para envio das propostas no certame licitatório?",
        True,
        1,
        "edital_pregao_014_2026.pdf",
    ),
    (
        "Qual o valor estimado total da contratação de notebooks?",
        True,
        1,
        "edital_pregao_014_2026.pdf",
    ),
    (
        "É permitida a participação de empresas sob a forma de consórcio?",
        True,
        2,
        "edital_pregao_014_2026.pdf",
    ),
    (
        "Qual o patrimônio líquido ou capital social mínimo exigido para habilitação?",
        True,
        2,
        "edital_pregao_014_2026.pdf",
    ),
    (
        "Qual a garantia exigida para o notebook corporativo?",
        True,
        3,
        "edital_pregao_014_2026.pdf",
    ),
    # Documento 2: portaria_normativa_023_2026.pdf
    (
        "Qual o prazo de resposta para pedidos de informação segundo a Portaria 023/2026?",
        True,
        1,
        "portaria_normativa_023_2026.pdf",
    ),
    # Documento 3: manual_fiscalizacao_005_2026.pdf
    (
        "Qual o prazo para emissão do Termo de Recebimento Provisório pelo fiscal?",
        True,
        1,
        "manual_fiscalizacao_005_2026.pdf",
    ),
    # Sem resposta no acervo (devem produzir recusa explícita)
    (
        "Qual o percentual da multa diária por atraso na entrega dos bens?",
        False,
        None,
        None,
    ),
    (
        "Quem é o pregoeiro oficial designado para conduzir a sessão pública?",
        False,
        None,
        None,
    ),
    (
        "Qual a alíquota do IPVA em Mato Grosso em 2026?",
        False,
        None,
        None,
    ),
]


def extrair_paginas_citadas(texto: str) -> list[int]:
    """Extrai numerações de página citadas no formato p. X ou página X."""
    padrao = re.compile(r'(?:pág(?:ina)?|\bp\.?)\s*(\d+)', re.IGNORECASE)
    encontrados = padrao.findall(texto)
    return [int(p) for p in encontrados]


def rodar_bateria(assistente: AssistenteDocumentos, bateria: list[tuple] = None) -> list[dict]:
    bateria = bateria or BATERIA_10
    resultados = []

    for pergunta, deve_responder, pag_esperada, doc_esperado in bateria:
        ret = assistente.perguntar(pergunta)
        resp = ret["resposta"]
        fund = ret["fundamentada"]
        fontes = ret.get("fontes", [])
        sims = [f["similaridade"] for f in fontes]
        top1_sim = max(sims) if sims else 0.0

        pags_citadas = extrair_paginas_citadas(resp) if fund else []

        if deve_responder:
            esperado = "responder"
            if fund:
                obtido = "respondeu"
                if pag_esperada in pags_citadas:
                    situacao = "citou a página certa"
                else:
                    situacao = f"página divergente ({pags_citadas or 'não citou'})"
            else:
                obtido = "recusou"
                situacao = "recusa indevida (falso negativo)"
        else:
            esperado = "recusar"
            if not fund:
                obtido = "recusou"
                situacao = "recusa correta"
            else:
                obtido = "respondeu"
                situacao = "resposta indevida (alucinação)"

        resultados.append({
            "pergunta": pergunta,
            "esperado": esperado,
            "obtido": obtido,
            "pagina_esperada": str(pag_esperada) if pag_esperada is not None else "-",
            "pagina_citada": ", ".join(map(str, pags_citadas)) if pags_citadas else ("-" if not fund else "não citou"),
            "situacao": situacao,
            "top1_similaridade": top1_sim,
            "fundamentada": fund,
            "resposta": resp,
        })

    return resultados


def formatar_tabela_markdown(resultados: list[dict], limiar: float) -> str:
    linhas = [
        f"### Quadro de Auditoria — Limiar de Similaridade: {limiar:.2f}\n",
        "| Pergunta | Esperado | Obtido | Página esperada | Página citada | Situação | Top-1 Sim. |",
        "| :--- | :---: | :---: | :---: | :---: | :--- | :---: |",
    ]
    for r in resultados:
        linhas.append(
            f"| {r['pergunta']} | {r['esperado']} | {r['obtido']} | {r['pagina_esperada']} | {r['pagina_citada']} | {r['situacao']} | {r['top1_similaridade']:.3f} |"
        )
    return "\n".join(linhas) + "\n"


def main():
    parser = argparse.ArgumentParser(description="Bateria de Auditoria do Assistente de Documentos")
    parser.add_argument("--limiar", type=float, default=0.25, help="Limiar de similaridade de cosseno (padrão 0.25)")
    parser.add_argument("--saida", type=str, default=None, help="Caminho para salvar o quadro em Markdown")
    args = parser.parse_args()

    # Localiza PDFs do acervo de forma robusta
    candidatos = [
        pathlib.Path(__file__).parent.parent / "dados",
        pathlib.Path(__file__).parent / "dados",
        pathlib.Path(__file__).parent.parent / "mini_lab" / "dados",
        pathlib.Path.cwd() / "bloco_04_ia_generativa" / "aula-13-construindo-um-assistente-de-documentos" / "mini_lab" / "dados",
        pathlib.Path.cwd() / "mini_lab" / "dados",
    ]
    dados_dir = None
    for c in candidatos:
        if c.exists() and (c / "edital_pregao_014_2026.pdf").exists():
            dados_dir = c
            break

    if not dados_dir:
        raise FileNotFoundError("Não foi possível localizar a pasta 'dados' com os PDFs do acervo.")

    pdfs = [
        dados_dir / "edital_pregao_014_2026.pdf",
        dados_dir / "portaria_normativa_023_2026.pdf",
        dados_dir / "manual_fiscalizacao_005_2026.pdf",
    ]

    print(f"Pasta de dados identificada: {dados_dir}")
    print(f"Inicializando AssistenteDocumentos (limiar={args.limiar})...")
    assistente = AssistenteDocumentos(limiar=args.limiar)

    total_carregados = 0
    for pdf in pdfs:
        if pdf.exists():
            info = assistente.carregar_documento(str(pdf))
            print(f"Carregado: {info['documento']} ({info['total_trechos']} trechos)")
            total_carregados += 1

    if total_carregados == 0:
        raise RuntimeError("Nenhum PDF do acervo foi encontrado para carregar!")

    print(f"\nExecutando bateria de {len(BATERIA_10)} perguntas...")
    resultados = rodar_bateria(assistente)

    tabela_md = formatar_tabela_markdown(resultados, args.limiar)
    print("\n" + tabela_md)

    # Estatísticas
    corretas = sum(1 for r in resultados if "certa" in r["situacao"] or "recusa correta" in r["situacao"])
    recusas_indevidas = sum(1 for r in resultados if "recusa indevida" in r["situacao"])
    print(f"Total avaliado: {len(resultados)}")
    print(f"Comportamentos corretos: {corretas}/{len(resultados)} ({corretas/len(resultados)*100:.1f}%)")
    print(f"Recusas indevidas (falsos negativos): {recusas_indevidas}")

    if args.saida:
        pathlib.Path(args.saida).parent.mkdir(parents=True, exist_ok=True)
        with open(args.saida, "w", encoding="utf-8") as f:
            f.write(tabela_md)
        print(f"Quadro salvo em: {args.saida}")


if __name__ == "__main__":
    main()
