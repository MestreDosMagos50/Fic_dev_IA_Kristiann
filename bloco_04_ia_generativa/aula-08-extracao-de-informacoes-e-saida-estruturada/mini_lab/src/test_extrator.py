# ==============================================================================
# Aula 08 — Mini LAB: Testes Automatizados da Solução
# Validação do Esquema Pydantic, Regras de Negócio e Tratamento de Falhas
# ==============================================================================

import pytest
from pydantic import ValidationError
from esquema import ItemEmpenho, NotaEmpenho
from validadores import (
    validar_cnpj_modulo11,
    validar_formato_e_calendario_data,
    validar_integridade_aritmetica,
    validar_regras_negocio,
)


def test_esquema_pydantic_valido():
    """Valida se a classe NotaEmpenho aceita dados regulares e tipados."""
    empenho = NotaEmpenho(
        numero_empenho="2026NE00001",
        data_emissao="15/01/2026",
        unidade_gestora="SEDUC-MT",
        credor_nome="FORNECEDOR MODELO LTDA",
        credor_cnpj="14.892.341/0001-23",
        tipo_empenho="ordinario",
        modalidade_licitacao="pregao_eletronico",
        itens=[
            ItemEmpenho(numero_item=1, descricao="Item 1", quantidade=10, valor_unitario=10.0, valor_total=100.0)
        ],
        valor_total_empenho=100.0,
        observacoes="Nota de teste",
    )
    assert empenho.numero_empenho == "2026NE00001"
    assert empenho.tipo_empenho == "ordinario"
    assert len(empenho.itens) == 1
    assert empenho.observacoes == "Nota de teste"


def test_esquema_pydantic_rejeita_literal_invalido():
    """Garante que valores fora do Literal fechado sejam recusados pelo Pydantic."""
    with pytest.raises(ValidationError):
        NotaEmpenho(
            numero_empenho="2026NE00002",
            data_emissao="15/01/2026",
            unidade_gestora="SEDUC-MT",
            credor_nome="FORNECEDOR MODELO LTDA",
            credor_cnpj="14.892.341/0001-23",
            tipo_empenho="tipo_inventado_invalido",  # Deve falhar
            modalidade_licitacao="pregao_eletronico",
            itens=[],
            valor_total_empenho=0.0,
        )


def test_validador_cnpj_modulo11():
    """Testa a validação matemática de dígitos verificadores do CNPJ."""
    # CNPJ Válido com pontuação
    valido, _ = validar_cnpj_modulo11("14.892.341/0001-23")
    assert valido is True

    # CNPJ com dígito verificador incorreto (esperado 23, enviado 99)
    invalido, msg = validar_cnpj_modulo11("14.892.341/0001-99")
    assert invalido is False
    assert "Dígito verificador" in msg

    # CNPJ com máscara incorreta
    sem_mascara, _ = validar_cnpj_modulo11("14892341000123")
    assert sem_mascara is False

    # CNPJ com dígitos repetidos
    repetido, _ = validar_cnpj_modulo11("11.111.111/1111-11")
    assert repetido is False


def test_validador_data_emissao():
    """Testa a verificação de formato e existência da data."""
    valido, _ = validar_formato_e_calendario_data("14/03/2026")
    assert valido is True

    # Formato ISO (deve ser rejeitado pois exige-se DD/MM/AAAA)
    invalido_formato, _ = validar_formato_e_calendario_data("2026-03-14")
    assert invalido_formato is False

    # Data inexistente (31 de fevereiro)
    data_inexistente, _ = validar_formato_e_calendario_data("31/02/2026")
    assert data_inexistente is False


def test_validador_integridade_aritmetica():
    """Testa a detecção de erros de cálculo entre itens e total geral."""
    empenho_divergente = NotaEmpenho(
        numero_empenho="2026NE00003",
        data_emissao="10/02/2026",
        unidade_gestora="SEDUC-MT",
        credor_nome="FORNECEDOR X LTDA",
        credor_cnpj="14.892.341/0001-23",
        tipo_empenho="estimativo",
        modalidade_licitacao="pregao_eletronico",
        itens=[
            ItemEmpenho(numero_item=1, descricao="Item A", quantidade=2, valor_unitario=100.0, valor_total=200.0),
            ItemEmpenho(numero_item=2, descricao="Item B", quantidade=3, valor_unitario=50.0, valor_total=150.0),
        ],
        valor_total_empenho=500.0,  # Soma real é 350.00
    )
    alertas = validar_integridade_aritmetica(empenho_divergente)
    assert len(alertas) == 1
    assert "Divergência Aritmética" in alertas[0]


def test_conferencia_completa_tres_casos():
    """Valida o comportamento dos 3 documentos oficiais do Mini LAB."""
    # Caso 1: Regular
    e1 = NotaEmpenho(
        numero_empenho="2026NE00142",
        data_emissao="14/03/2026",
        unidade_gestora="SEDUC-MT",
        credor_nome="PAPELARIA E DISTRIBUIDORA MATOGROSSENSE LTDA",
        credor_cnpj="14.892.341/0001-23",
        tipo_empenho="ordinario",
        modalidade_licitacao="pregao_eletronico",
        itens=[
            ItemEmpenho(numero_item=1, descricao="Papel", quantidade=50, valor_unitario=32.0, valor_total=1600.0),
            ItemEmpenho(numero_item=2, descricao="Caneta", quantidade=10, valor_unitario=45.0, valor_total=450.0),
        ],
        valor_total_empenho=2050.0,
    )
    alertas1 = validar_regras_negocio(e1)
    assert len(alertas1) == 0

    # Caso 2: Erro aritmético
    e2 = NotaEmpenho(
        numero_empenho="2026NE00189",
        data_emissao="20/04/2026",
        unidade_gestora="SEDUC-MT",
        credor_nome="INFOMAT LTDA",
        credor_cnpj="03.111.222/0001-70",
        tipo_empenho="estimativo",
        modalidade_licitacao="pregao_eletronico",
        itens=[
            ItemEmpenho(numero_item=1, descricao="Monitor", quantidade=10, valor_unitario=850.0, valor_total=8500.0),
        ],
        valor_total_empenho=9500.0,  # Erro
    )
    alertas2 = validar_regras_negocio(e2)
    assert any("ARITMÉTICA" in a for a in alertas2)

    # Caso 3: CNPJ inválido e data irregular
    e3 = NotaEmpenho(
        numero_empenho="2026NE00205",
        data_emissao="2026-05-18",
        unidade_gestora="SEDUC-MT",
        credor_nome="LIMPEZA BRASIL",
        credor_cnpj="12.345.678/0001-99",
        tipo_empenho="global",
        modalidade_licitacao="dispensa",
        itens=[
            ItemEmpenho(numero_item=1, descricao="Serviço", quantidade=1, valor_unitario=8900.0, valor_total=8900.0),
        ],
        valor_total_empenho=8900.0,
    )
    alertas3 = validar_regras_negocio(e3)
    assert any("CADASTRO" in a for a in alertas3)
    assert any("TEMPORALIDADE" in a for a in alertas3)
