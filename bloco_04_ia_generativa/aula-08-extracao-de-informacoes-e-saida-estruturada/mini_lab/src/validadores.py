# ==============================================================================
# Aula 08 — Mini LAB: Extração de Informações e Saída Estruturada
# Validação de Regras de Negócio (Camada 2: O Domínio e a Verdade)
# ==============================================================================

import re
from datetime import datetime
from typing import List, Tuple
from esquema import NotaEmpenho


def validar_cnpj_modulo11(cnpj_com_mascara: str) -> Tuple[bool, str]:
    """Valida a máscara e calcula os dois dígitos verificadores do CNPJ via Módulo 11.

    Args:
        cnpj_com_mascara: String do CNPJ com ou sem pontuação.

    Returns:
        Tupla (booleano indicando validade, mensagem de diagnóstico).
    """
    if not cnpj_com_mascara:
        return False, "CNPJ não informado ou vazio"

    # 1. Validação estrita do padrão de pontuação XX.XXX.XXX/XXXX-XX
    if not re.fullmatch(r"\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}", cnpj_com_mascara):
        return False, f"CNPJ fora da máscara regulamentar XX.XXX.XXX/XXXX-XX: '{cnpj_com_mascara}'"

    digitos = [int(char) for char in re.sub(r"\D", "", cnpj_com_mascara)]
    if len(digitos) != 14:
        return False, f"CNPJ contém {len(digitos)} algarismos (esperado: 14)"

    # Rejeita sequências conhecidas de dígitos repetidos (ex: 00.000.000/0000-00, 11.111...)
    if len(set(digitos)) == 1:
        return False, f"CNPJ inválido por ser sequência de dígitos repetidos: '{cnpj_com_mascara}'"

    # Cálculo do primeiro dígito verificador (DV1)
    pesos_1 = [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
    soma_1 = sum(num * peso for num, peso in zip(digitos[:12], pesos_1))
    resto_1 = soma_1 % 11
    dv1_esperado = 0 if resto_1 < 2 else 11 - resto_1

    if digitos[12] != dv1_esperado:
        return (
            False,
            f"Dígito verificador 1 inconsistente no CNPJ '{cnpj_com_mascara}': obtido {digitos[12]}, esperado {dv1_esperado}",
        )

    # Cálculo do segundo dígito verificador (DV2)
    pesos_2 = [6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
    soma_2 = sum(num * peso for num, peso in zip(digitos[:13], pesos_2))
    resto_2 = soma_2 % 11
    dv2_esperado = 0 if resto_2 < 2 else 11 - resto_2

    if digitos[13] != dv2_esperado:
        return (
            False,
            f"Dígito verificador 2 inconsistente no CNPJ '{cnpj_com_mascara}': obtido {digitos[13]}, esperado {dv2_esperado}",
        )

    return True, "CNPJ válido e ativo conforme algoritmo da Receita Federal"


def validar_formato_e_calendario_data(data_str: str) -> Tuple[bool, str]:
    """Valida o formato DD/MM/AAAA e a existência cronológica real da data.

    Args:
        data_str: String de data a ser validada.

    Returns:
        Tupla (booleano indicando validade, mensagem de diagnóstico).
    """
    if not data_str:
        return False, "Data de emissão ausente"

    if not re.fullmatch(r"\d{2}/\d{2}/\d{4}", data_str):
        return False, f"Data fora do padrão cronológico brasileiro DD/MM/AAAA: '{data_str}'"

    try:
        data_convertida = datetime.strptime(data_str, "%d/%m/%Y")
    except ValueError as erro:
        return False, f"Data calendariamente inexistente ({data_str}): {erro}"

    if data_convertida.year < 2020 or data_convertida.year > 2030:
        return False, f"Ano da emissão fora do intervalo operacional fiscal (2020-2030): {data_convertida.year}"

    return True, "Data formalmente regular e consistente"


def validar_integridade_aritmetica(empenho: NotaEmpenho) -> List[str]:
    """Aplica a conferência contábil de integridade dos itens e totalização geral.

    Regras aplicadas:
    1. Multiplicação individual: quantidade * valor_unitario == valor_total do item;
    2. Consolidação geral: soma dos valores totais dos itens == valor_total_empenho.

    Args:
        empenho: Instância Pydantic validada estruturalmente.

    Returns:
        Lista de inconsistências matemáticas identificadas.
    """
    alertas_calculo = []
    soma_apurada_itens = 0.0

    if not empenho.itens:
        alertas_calculo.append("Empenho sem nenhum item discriminado no corpo do documento.")
        return alertas_calculo

    for item in empenho.itens:
        calculo_esperado_item = round(item.quantidade * item.valor_unitario, 2)
        if abs(calculo_esperado_item - item.valor_total) > 0.01:
            alertas_calculo.append(
                f"Item {item.numero_item} ('{item.descricao[:30]}...'): "
                f"produto qtd x unit (R$ {calculo_esperado_item:.2f}) difere do total lançado (R$ {item.valor_total:.2f})"
            )
        soma_apurada_itens += item.valor_total

    soma_apurada_itens = round(soma_apurada_itens, 2)
    diferenca = abs(soma_apurada_itens - empenho.valor_total_empenho)

    if diferenca > 0.01:
        alertas_calculo.append(
            f"Divergência Aritmética Contábil: A soma dos itens faturados (R$ {soma_apurada_itens:,.2f}) "
            f"difere do total declarado na capa do empenho (R$ {empenho.valor_total_empenho:,.2f}). "
            f"Diferença apurada: R$ {diferenca:,.2f}"
        )

    return alertas_calculo


def validar_regras_negocio(empenho: NotaEmpenho) -> List[str]:
    """Conferência integral de domínio para Notas de Empenho da Administração Pública.

    Aplica ao menos 3 regras de negócio cruciais:
    - Regra 1: Validação de CNPJ com Módulo 11;
    - Regra 2: Padrão cronológico estrito DD/MM/AAAA;
    - Regra 3: Integridade matemática de itens e valor total;
    - Regra 4: Limite legal para contratações diretas por dispensa (Lei 14.133/2021).

    Args:
        empenho: Objeto Pydantic da Nota de Empenho extraído da API.

    Returns:
        Lista consolidada de alertas de auditoria.
    """
    alertas_gerais: List[str] = []

    # Regra 1: Validação de CNPJ (Módulo 11)
    cnpj_ok, msg_cnpj = validar_cnpj_modulo11(empenho.credor_cnpj)
    if not cnpj_ok:
        alertas_gerais.append(f"[REGRA 1 - CADASTRO] {msg_cnpj}")

    # Regra 2: Validação de Data de Emissão (DD/MM/AAAA)
    data_ok, msg_data = validar_formato_e_calendario_data(empenho.data_emissao)
    if not data_ok:
        alertas_gerais.append(f"[REGRA 2 - TEMPORALIDADE] {msg_data}")

    # Regra 3: Validação Aritmética e de Fechamento Contábil
    alertas_calculo = validar_integridade_aritmetica(empenho)
    for alerta in alertas_calculo:
        alertas_gerais.append(f"[REGRA 3 - ARITMÉTICA] {alerta}")

    # Regra 4 (Bônus Jurídico): Teto de Dispensa de Licitação (Art. 75, II da Lei nº 14.133/2021)
    LIMITE_DISPENSA_COMPRAS = 60000.00
    if empenho.modalidade_licitacao == "dispensa" and empenho.valor_total_empenho > LIMITE_DISPENSA_COMPRAS:
        alertas_gerais.append(
            f"[REGRA 4 - LEGISLAÇÃO] Empenho classificado como 'dispensa' de licitação com valor total "
            f"(R$ {empenho.valor_total_empenho:,.2f}) superior ao teto admitido em compras diretas (R$ {LIMITE_DISPENSA_COMPRAS:,.2f})."
        )

    return alertas_gerais
