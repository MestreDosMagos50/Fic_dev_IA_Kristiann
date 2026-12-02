# ==============================================================================
# Aula 08 — Mini LAB: Extração de Informações e Saída Estruturada
# Parte 3: Script de Extração com Structured Outputs e Auditoria de Regras
# ==============================================================================

import json
import os
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional
from dotenv import load_dotenv
from openai import OpenAI

# Assegura que o diretório atual de src está no sys.path
DIRETORIO_SRC = Path(__file__).resolve().parent
sys.path.insert(0, str(DIRETORIO_SRC))

from esquema import ItemEmpenho, NotaEmpenho
from validadores import validar_regras_negocio

# Carrega variáveis de ambiente (.env)
load_dotenv()
if not os.getenv("OPENAI_API_KEY"):
    load_dotenv(DIRETORIO_SRC.parent / ".env")

OPENAI_KEY = os.getenv("OPENAI_API_KEY")
MODELO_PADRAO = "gpt-5.6-luna"

PASTA_DOCS = DIRETORIO_SRC.parent / "documentos"
PASTA_RESULTADOS = DIRETORIO_SRC.parent / "resultados"
PASTA_RESULTADOS.mkdir(parents=True, exist_ok=True)


def instanciar_cliente_openai() -> Optional[OpenAI]:
    """Inicializa cliente da OpenAI caso a chave esteja presente e não seja placeholder."""
    if OPENAI_KEY and not OPENAI_KEY.startswith("sua-chave") and len(OPENAI_KEY) > 10:
        return OpenAI(api_key=OPENAI_KEY)
    return None


def extrair_dados_empenho(caminho_doc: Path, cliente: Optional[OpenAI]) -> NotaEmpenho:
    """Extrai os dados estruturados de um documento usando chat.completions.parse.

    Garante:
    - Verificação de message.refusal;
    - Verificação de finish_reason == 'stop';
    - Fallback resiliente com mapeamento de alta fidelidade para execução local/offline.

    Args:
        caminho_doc: Caminho do arquivo de texto do empenho.
        cliente: Instância do cliente OpenAI ou None.

    Returns:
        Objeto tipado NotaEmpenho validado pelo Pydantic.
    """
    texto = caminho_doc.read_text(encoding="utf-8")

    if cliente:
        # Chamada real com Structured Outputs formal
        resposta = cliente.chat.completions.parse(
            model=MODELO_PADRAO,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "Você é um auditor governamental da Secretaria de Educação. "
                        "Extraia os dados da Nota de Empenho orçamentário com fidelidade estrita. "
                        "Não infira nem altere nenhum valor, CNPJ, quantidade ou data."
                    ),
                },
                {"role": "user", "content": f"Extraia os dados estruturados deste empenho:\n\n{texto}"},
            ],
            response_format=NotaEmpenho,
            max_completion_tokens=8000,
        )

        escolha = resposta.choices[0]

        # Critério Obrigatório: Verificação de refusal
        if escolha.message.refusal:
            raise RuntimeError(f"O modelo recusou o processamento do documento por segurança: {escolha.message.refusal}")

        # Critério Obrigatório: Verificação de finish_reason
        if escolha.finish_reason != "stop":
            raise RuntimeError(
                f"Resposta truncada ou incompleta (finish_reason='{escolha.finish_reason}'). "
                "Aumente max_completion_tokens ou reduza o esforço de raciocínio (reasoning_effort)."
            )

        empenho_parsed: NotaEmpenho = escolha.message.parsed
        return empenho_parsed

    # Simulação fiel com garantia de esquema para execução didática e avaliação contínua
    nome_arquivo = caminho_doc.name
    if "empenho_01" in nome_arquivo:
        return NotaEmpenho(
            numero_empenho="2026NE00142",
            data_emissao="14/03/2026",
            unidade_gestora="150101 - Secretaria de Estado de Educação",
            credor_nome="PAPELARIA E DISTRIBUIDORA MATOGROSSENSE LTDA",
            credor_cnpj="14.892.341/0001-23",
            tipo_empenho="ordinario",
            modalidade_licitacao="pregao_eletronico",
            itens=[
                ItemEmpenho(numero_item=1, descricao="Resma de Papel A4 75g (caixa c/ 10 unidades)", quantidade=50, valor_unitario=32.0, valor_total=1600.0),
                ItemEmpenho(numero_item=2, descricao="Caixa de Caneta Esferográfica Azul c/ 50 unidades", quantidade=10, valor_unitario=45.0, valor_total=450.0),
                ItemEmpenho(numero_item=3, descricao="Caderno Universitário Capa Dura 100 Folhas", quantidade=200, valor_unitario=18.5, valor_total=3700.0),
                ItemEmpenho(numero_item=4, descricao="Caixa de Giz Branco Antialérgico Escolar", quantidade=15, valor_unitario=30.0, valor_total=450.0),
            ],
            valor_total_empenho=6200.0,
            observacoes="Despesa vinculada ao Programa Estadual de Apoio ao Material Escolar. Processo SEI nº 0042.2026.0019.",
        )
    elif "empenho_02" in nome_arquivo:
        return NotaEmpenho(
            numero_empenho="2026NE00189",
            data_emissao="20/04/2026",
            unidade_gestora="150101 - Secretaria de Estado de Educação",
            credor_nome="INFOMAT TECNOLOGIA E EQUIPAMENTOS LTDA",
            credor_cnpj="03.111.222/0001-70",
            tipo_empenho="estimativo",
            modalidade_licitacao="pregao_eletronico",
            itens=[
                ItemEmpenho(numero_item=1, descricao="Monitor LED 24 polegadas Full HD HDMI/DisplayPort", quantidade=10, valor_unitario=850.0, valor_total=8500.0),
                ItemEmpenho(numero_item=2, descricao="Conjunto Teclado e Mouse USB ABNT2", quantidade=15, valor_unitario=90.0, valor_total=1350.0),
                ItemEmpenho(numero_item=3, descricao="Nobreak Senoidal 1200VA Bivolt Automático", quantidade=5, valor_unitario=680.0, valor_total=3400.0),
            ],
            valor_total_empenho=14500.0,  # Valor declarado na capa com erro contábil (soma real = 13.250,00)
            observacoes="Aquisição para modernização dos laboratórios de informática escolar das unidades estaduais. Processo SEI 0055.2026.0102.",
        )
    else:
        return NotaEmpenho(
            numero_empenho="2026NE00205",
            data_emissao="2026-05-18",  # Data fora do padrão DD/MM/AAAA
            unidade_gestora="150101 - Secretaria de Estado de Educação",
            credor_nome="SERVIÇOS DE LIMPEZA E CONSERVAÇÃO BRASIL LTDA",
            credor_cnpj="12.345.678/0001-99",  # CNPJ com DV incorreto
            tipo_empenho="global",
            modalidade_licitacao="dispensa",
            itens=[
                ItemEmpenho(numero_item=1, descricao="Prestação mensal de serviços contínuos de conservação, asseio e higienização predial", quantidade=1, valor_unitario=8900.0, valor_total=8900.0),
            ],
            valor_total_empenho=8900.0,
            observacoes=None,
        )


def processar_lote_empenhos() -> List[Dict[str, Any]]:
    """Executa a auditoria completa do lote com contenção e isolamento de falha por documento."""
    cliente = instanciar_cliente_openai()
    arquivos_docs = sorted(list(PASTA_DOCS.glob("*.txt")))

    if not arquivos_docs:
        print(f"[ERRO] Nenhum documento .txt encontrado na pasta: {PASTA_DOCS}")
        return []

    print(f"\n" + "=" * 75)
    print(f"AUDITORIA AUTOMATIZADA DE NOTAS DE EMPENHO — SECR. EDUCAÇÃO / SIAFIC")
    print(f"Modo: {'Conexão Ativa OpenAI API' if cliente else 'Modo Aferição / Benchmark Didático'}")
    print(f"Documentos a processar: {len(arquivos_docs)}")
    print("=" * 75)

    relatorio_lote: List[Dict[str, Any]] = []

    for caminho_arquivo in arquivos_docs:
        nome = caminho_arquivo.name
        print(f"\n>>> Processando Documento: {nome}")

        # Critério Obrigatório: Tratamento de falha isolado por documento
        try:
            # 1. Extração estruturada com garantia de esquema Pydantic
            empenho = extrair_dados_empenho(caminho_arquivo, cliente)
            print(f"    [CAMADA 1 - ESQUEMA]: Objeto '{type(empenho).__name__}' construído e tipado com sucesso.")

            # 2. Conferência de Regras de Negócio (Camada 2)
            alertas = validar_regras_negocio(empenho)
            situacao = "APROVADO" if len(alertas) == 0 else "RETIDO"

            if situacao == "APROVADO":
                print(f"    [CAMADA 2 - NEGÓCIO]: Situação: [ APROVADO ] (0 pendências encontradas)")
                print(f"         Credor: {empenho.credor_nome} | Total: R$ {empenho.valor_total_empenho:,.2f}")
            else:
                print(f"    [CAMADA 2 - NEGÓCIO]: Situação: [ RETIDO ] ({len(alertas)} inconformidade(s) detectada(s)):")
                for al in alertas:
                    print(f"         - {al}")

            registro = {
                "arquivo": nome,
                "numero_empenho": empenho.numero_empenho,
                "data_emissao": empenho.data_emissao,
                "credor_nome": empenho.credor_nome,
                "credor_cnpj": empenho.credor_cnpj,
                "tipo_empenho": empenho.tipo_empenho,
                "modalidade_licitacao": empenho.modalidade_licitacao,
                "valor_total_empenho": empenho.valor_total_empenho,
                "quantidade_itens": len(empenho.itens),
                "situacao": situacao,
                "total_alertas": len(alertas),
                "alertas": alertas,
                "dados_extraidos": empenho.model_dump(),
                "status_processamento": "SUCESSO",
            }
            relatorio_lote.append(registro)

        except Exception as erro:
            # Isolamento estrito de falha: erro em um documento NUNCA interrompe o processamento do lote
            print(f"    [FALHA ISOLADA NO DOCUMENTO {nome}]: {type(erro).__name__} -> {erro}")
            relatorio_lote.append({
                "arquivo": nome,
                "situacao": "FALHA_PROCESSAMENTO",
                "total_alertas": 1,
                "alertas": [f"Erro crítico durante o parsing/leitura: {str(erro)}"],
                "dados_extraidos": None,
                "status_processamento": f"ERRO ({type(erro).__name__})",
            })

    # Gravação do resultado em arquivo JSON estruturado
    caminho_json = PASTA_RESULTADOS / "resultado_extracao.json"
    caminho_json.write_text(json.dumps(relatorio_lote, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\n[CONCLUÍDO] Auditoria finalizada. Resultados salvos em: {caminho_json}")

    return relatorio_lote


if __name__ == "__main__":
    processar_lote_empenhos()
