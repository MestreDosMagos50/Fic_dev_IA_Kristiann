"""Percurso didático determinístico. Não usa Agno nem chama modelos.

As consultas executam as funções Python da atividade. As três sugestões de
redação foram escritas para a demonstração, sem se passar por revisão de IA.
"""
import json
import time

from config import BASE
from ferramentas import calcular_atualizacao_debito, calcular_prazo, consultar_manual_setor, consultar_protocolo
from ferramentas_redacao import consultar_manual_redacao, medir_legibilidade, verificar_dados_pessoais
from privacidade import proteger
from revisor import Alteracao, Revisao


def carregar(nome, chave):
    return json.loads((BASE / "dados" / nome).read_text(encoding="utf-8"))[chave]


def data_br(data):
    ano, mes, dia = data.split("-")
    return f"{dia}/{mes}/{ano}"


def reais(valor):
    return "R$ " + f"{float(valor):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def demonstrar_atendimento(codigo):
    """Executa um dos oito casos de catálogo e mostra a origem de cada dado."""
    inicio = time.perf_counter()
    consulta = next((c for c in carregar("consultas.json", "consultas") if c["id"] == codigo), None)
    if consulta is None:
        raise ValueError("Selecione uma das oito perguntas da demonstração.")
    passos = []

    def chamar(funcao, titulo, explicacao, **argumentos):
        resultado = json.loads(funcao(**argumentos))
        passos.append({"titulo": titulo, "explicacao": explicacao, "ferramenta": funcao.__name__,
                       "argumentos": argumentos, "resultado": resultado})
        return resultado

    if codigo in {"Q01", "Q02", "Q03", "Q05"}:
        numero = {"Q01": "2026005678", "Q02": "2026001234", "Q03": "2026009012", "Q05": "2026009012"}[codigo]
        processo = chamar(consultar_protocolo, "Consultar o processo", "A situação e a data vêm da base de protocolos do exercício.", numero=numero)
        resposta = f"Protocolo {numero}: {processo['situacao']}. Última movimentação: {data_br(processo['ultima_movimentacao'])}."
        if codigo == "Q05":
            prazo = chamar(calcular_prazo, "Calcular a data limite", "Agora que a consulta retornou, o calendário recebe a data de 21/07/2026 e conta 15 dias úteis.",
                           data_inicial=processo["ultima_movimentacao"], dias=15, uteis=True)
            resposta += f" Para os 15 dias úteis informados, a entrega vai até {data_br(prazo['vencimento'])}, sem considerar feriados ou suspensões."
    elif codigo == "Q04":
        prazo = chamar(calcular_prazo, "Contar os dias corridos", "A pergunta já informa a data inicial e o número de dias; basta consultar o calendário.", data_inicial="2026-03-10", dias=30, uteis=False)
        resposta = f"O prazo de 30 dias corridos termina em {data_br(prazo['vencimento'])}, excluindo o dia inicial."
    elif codigo == "Q06":
        regra = chamar(consultar_manual_setor, "Consultar a orientação do setor", "A regra precisa de uma fonte. Aqui usamos um manual fictício, criado para a atividade.", assunto="documentação")
        resposta = regra["regra"] + " Fonte: manual didático do setor."
    elif codigo == "Q07":
        debito = chamar(calcular_atualizacao_debito, "Consultar a planilha de cálculo", "O programa calcula as parcelas e soma os centavos; o modelo não precisa fazer a conta.", valor_principal=4800, meses_atraso=5, aplicar_multa=True)
        resposta = f"Simulação: corrigido {reais(debito['corrigido'])}, juros {reais(debito['juros'])} e multa {reais(debito['multa'])}. Total: {reais(debito['total'])}. Taxas fictícias; não gera cobrança."
    else:
        resposta = "Informe o valor principal e quantos meses de atraso devo considerar. Sem esses dados, não é possível calcular."
    passos.append({"titulo": "Preparar a resposta para conferência", "explicacao": "Este texto foi montado pelo roteiro Python da demonstração. No modo OpenAI, o agente escolhe as ferramentas e redige a resposta.", "resposta": resposta})
    return {"modo": "demonstracao_local", "ia_executada": False, "id": codigo, "pergunta": consulta["pergunta"],
            "status": "concluido", "resposta": resposta, "passos": passos,
            "ferramentas": [p for p in passos if "ferramenta" in p],
            "chamadas_modelo": 0, "tokens_entrada": None, "tokens_saida": None,
            "custo_estimado_usd": None, "segundos": round(time.perf_counter() - inicio, 4)}


SUGESTOES = {
    "M1": {
        "texto": "Prezado(a) cidadão(ã),\n\nO pedido de compra de material de expediente, protocolo 2026001234, está em análise no setor de compras. É necessário entregar os seguintes documentos: [informar os documentos].\n\nO prazo para entrega é [informar o prazo]. A previsão de conclusão depende dessa documentação e deve ser confirmada pelo setor.\n\nO CPF 123.456.789-00 consta do processo.\n\nPara esclarecimentos, utilize [informar o canal institucional].\n\nAtenciosamente,\nSetor de Compras e Gestão Documental",
        "avisos": ["Conferir se é necessário manter o CPF no corpo da resposta.", "Informar quais documentos faltam.", "Informar o prazo de entrega e confirmar a previsão de conclusão.", "Preencher o canal institucional de contato."],
        "alteracoes": [("em sede de análise exordial do pleito", "pedido de compra de material de expediente", "Trocar jargão por linguagem direta."),
                       ("restando pendente a juntada de documentação complementar a ser oportunamente especificada", "É necessário entregar os seguintes documentos: [informar os documentos].", "Separar a frase longa e explicitar a lacuna sem inventar documentos."),
                       ("Qualquer dúvida estamos à disposição.", "Para esclarecimentos, utilize [informar o canal institucional].", "Indicar o canal que ainda precisa ser preenchido.")],
    },
    "M2": {
        "texto": "Ao [informar o setor de destino],\n\nAssunto: complementação documental do protocolo 2026009012.\n\nEncaminhe-se o processo para entrega de [informar os documentos], até [informar o prazo]. Fundamento do encaminhamento: [informar o fundamento].\n\nConsulte o sistema SIGEP ([informar o nome completo]) pelo canal [informar o canal institucional].\n\nContato informado na minuta: (65) 99999-1234 [conferir a necessidade de manter o telefone pessoal].\n\n[informar a data]\n[informar a identificação funcional]",
        "avisos": ["Identificar o setor de destino e os documentos necessários.", "Informar prazo e fundamento do encaminhamento.", "Expandir a sigla SIGEP sem inventar seu significado.", "Conferir o telefone pessoal e indicar o canal institucional.", "Informar data e identificação funcional."],
        "alteracoes": [("Ao responsável", "Ao [informar o setor de destino]", "O despacho precisa de destinatário identificável."),
                       ("juntada de documentação, que será oportunamente informada", "entrega de [informar os documentos], até [informar o prazo]", "Substituir jargão e tornar pendências visíveis."),
                       ("Consulte o SIGEP.", "Consulte o sistema SIGEP ([informar o nome completo])", "O nome completo da sigla precisa ser confirmado.")],
    },
    "M3": {
        "texto": "Prezado(a) cidadão(ã),\n\nSeu pedido de cópia foi indeferido. As informações solicitadas não podem ser fornecidas com base em [informar a norma e o fundamento específico].\n\nPara solicitar a revisão da decisão, utilize [informar o procedimento e o canal], no prazo de [informar o prazo].\n\nO próximo contato será realizado até [informar o prazo de contato] pelo canal [informar o canal institucional].\n\nAtenciosamente,\nSetor de Compras e Gestão Documental",
        "avisos": ["Informar a norma e o fundamento específico da negativa; o indeferimento foi preservado.", "Informar prazo e canal para o contato prometido.", "Explicar procedimento, canal e prazo para solicitar revisão."],
        "alteracoes": [("Sr. Requerente", "Prezado(a) cidadão(ã)", "Usar tratamento previsto no manual didático."),
                       ("As informações solicitada não pode ser fornecida.", "As informações solicitadas não podem ser fornecidas", "Corrigir a concordância."),
                       ("conforme a legislação", "[informar a norma e o fundamento específico]", "Expor o fundamento ausente sem criar uma norma.")],
    },
}


def revisar_demonstracao(minuta, tipo, agente=None, ao_chamar_ferramenta=None):
    """Exibe uma sugestão previamente escrita para uma das três minutas prontas."""
    original = next((m for m in carregar("minutas.json", "minutas") if m["texto"] == minuta and m["tipo"] == tipo), None)
    if original is None:
        raise ValueError("No modo demonstração, carregue uma das três minutas prontas. Para revisar outro texto, selecione OpenAI na barra lateral.")
    inicio = time.perf_counter()
    verificacoes = [
        ("consultar_manual_redacao", consultar_manual_redacao(tipo)),
        ("verificar_dados_pessoais", verificar_dados_pessoais(minuta)),
        ("medir_legibilidade", medir_legibilidade(proteger(minuta)[0])),
    ]
    for nome, _ in verificacoes:
        if ao_chamar_ferramenta:
            ao_chamar_ferramenta(nome)
    sugestao = SUGESTOES[original["id"]]
    revisao = Revisao(texto_revisado=sugestao["texto"], avisos=sugestao["avisos"],
                      alteracoes=[Alteracao(trecho_original=a, trecho_novo=b, motivo=c) for a, b, c in sugestao["alteracoes"]])
    return revisao, {"modo": "demonstracao_local", "ia_executada": False,
                     "segundos": round(time.perf_counter() - inicio, 4), "chamadas_modelo": 0,
                     "tokens_entrada": None, "tokens_saida": None, "custo_estimado_usd": None,
                     "ferramentas": [nome for nome, _ in verificacoes],
                     "checagens_locais": {nome: json.loads(resultado) for nome, resultado in verificacoes}}
