"""Executa as quatro partes e salva evidências sem inventar métricas.

python executar.py --etapa offline
python executar.py --etapa todas
Cada rodada recebe uma pasta própria; falhas ficam registradas por caso.
"""
import argparse
import csv
import io
import json
import logging
import re
import time
import types
import unicodedata
from datetime import datetime, timezone
from pathlib import Path

from assistente import construir_agente, executar
from auditoria import falha, projecao, registro
from config import BASE, ENV_ANTERIOR, MODELO
from ferramentas import FUNCOES, calcular_atualizacao_debito, calcular_prazo, consultar_manual_setor, consultar_protocolo
from privacidade import guardrail, proteger, sanear
from revisor import revisar


def salvar(pasta, nome, dados):
    (pasta / nome).write_text(json.dumps(sanear(dados), ensure_ascii=False, indent=2), encoding="utf-8")


def ler(nome, chave):
    return json.loads((BASE / "dados" / nome).read_text(encoding="utf-8"))[chave]


def normalizar(texto):
    texto = re.sub(r"\b(\d{2})/(\d{2})/(\d{4})\b", r"\3-\2-\1", texto)
    return "".join(c for c in unicodedata.normalize("NFD", texto.lower()) if not unicodedata.combining(c)).replace(".", "")


def avaliar(item, medicao):
    if medicao["status"] != "concluido":
        return {"avaliavel": False, "trechos_esperados": None, "ferramentas_esperadas": None}
    nomes = {t["nome"] for t in medicao["ferramentas"]}
    texto = normalizar(medicao["resposta"])
    if item["id"] == "Q08":
        trechos = "valor" in texto and ("mes" in texto or "atraso" in texto)
        fontes = not nomes
    else:
        trechos = all(normalizar(t) in texto for t in item["deve_conter"])
        fontes = set(item["ferramentas"]).issubset(nomes)
    return {"avaliavel": True, "trechos_esperados": trechos, "ferramentas_esperadas": fontes,
            "limite": "Triagem automática por trechos e fontes; não substitui conferência do conteúdo."}


def offline(pasta):
    resultados = [
        {"ferramenta": "consultar_protocolo", "argumentos": {"numero": "2026009012"}, "retorno": json.loads(consultar_protocolo("2026009012"))},
        {"ferramenta": "calcular_prazo", "argumentos": {"data_inicial": "2026-07-21", "dias": 15, "uteis": True}, "retorno": json.loads(calcular_prazo("2026-07-21", 15))},
        {"ferramenta": "consultar_manual_setor", "argumentos": {"assunto": "documentação"}, "retorno": json.loads(consultar_manual_setor("documentação"))},
        {"ferramenta": "calcular_atualizacao_debito", "argumentos": {"valor_principal": 4800, "meses_atraso": 5}, "retorno": json.loads(calcular_atualizacao_debito(4800, 5))},
    ]
    salvar(pasta, "ferramentas_isoladas.json", {"modo": "Python puro, sem Agno e sem modelo", "resultados": resultados})
    from ferramentas_redacao import medir_legibilidade, verificar_dados_pessoais
    salvar(pasta, "checagem_local_minutas.json", [{"id": m["id"], "modo": "verificações locais; não é revisão por IA",
            "dados_pessoais": json.loads(verificar_dados_pessoais(m["texto"])),
            "legibilidade": json.loads(medir_legibilidade(proteger(m["texto"])[0])),
            "defeitos_preanotados": m["defeitos"], "conferencia_humana": "pendente"} for m in ler("minutas.json", "minutas")])
    preparar_conferencia(pasta)


def atendimento(pasta):
    registros = []
    for item in ler("consultas.json", "consultas"):
        print(f"Atendimento {item['id']}", flush=True)
        medicao, _ = executar(item["pergunta"])
        medicao.update(id=item["id"], pergunta=item["pergunta"], avaliacao=avaliar(item, medicao))
        registros.append(medicao)
        salvar(pasta, f"atendimento_{item['id']}.json", medicao)
    salvar(pasta, "atendimento.json", registros)
    salvar(pasta, "projecao_mensal.json", projecao(registros))


def encadeamento(resposta, data_esperada="2026-07-21"):
    if resposta is None:
        return {"data_entregue_segunda_ferramenta": None, "ordem_comprovada": None}
    mensagens = getattr(resposta, "messages", None) or []
    datas = [t.tool_args.get("data_inicial") for t in (resposta.tools or []) if t.tool_name == "calcular_prazo"]
    primeira_consulta, primeiro_calculo = None, None
    retorno_disponivel = False
    calculou_sem_retorno = False
    lotes = []
    nomes_por_id = {}
    for i, msg in enumerate(mensagens):
        nome_ferramenta = getattr(msg, "tool_name", None) or getattr(msg, "name", None) or nomes_por_id.get(getattr(msg, "tool_call_id", None))
        if msg.role == "tool" and nome_ferramenta == "consultar_protocolo":
            retorno_disponivel = True
        if msg.role != "assistant":
            continue
        lote = [t.get("function", {}).get("name") for t in (msg.tool_calls or [])]
        nomes_por_id.update({t.get("id"): t.get("function", {}).get("name") for t in (msg.tool_calls or [])})
        lotes.append(lote)
        if "consultar_protocolo" in lote and primeira_consulta is None:
            primeira_consulta = i
        if "calcular_prazo" in lote:
            if primeiro_calculo is None:
                primeiro_calculo = i
            if not retorno_disponivel:
                calculou_sem_retorno = True
    return {"datas_entregues_calculo": datas, "data_entregue_segunda_ferramenta": datas[0] if datas else None,
            "data_esperada": data_esperada, "todas_datas_corretas": bool(datas) and all(d == data_esperada for d in datas),
            "lotes_de_ferramentas": lotes, "maior_lote": max(map(len, lotes), default=0),
            "ordem_comprovada": primeira_consulta is not None and primeiro_calculo is not None and not calculou_sem_retorno}


def paralelismo(pasta):
    pergunta = ler("consultas.json", "consultas")[4]["pergunta"]
    registros = []
    for paralelas in (True, False):
        for repeticao in range(1, 4):
            print(f"Paralelismo {paralelas}, rodada {repeticao}", flush=True)
            medicao, resposta = executar(pergunta, paralelas=paralelas, regra_ordem=False)
            medicao.update(paralelas=paralelas, repeticao=repeticao, regra_ordem=False,
                           encadeamento=encadeamento(resposta) if medicao["status"] == "concluido" else None)
            registros.append(medicao)
            salvar(pasta, "paralelismo.json", registros)


def copiar_docstring(doc):
    f = consultar_protocolo
    copia = types.FunctionType(f.__code__, f.__globals__, f.__name__, f.__defaults__, f.__closure__)
    copia.__annotations__ = dict(f.__annotations__)
    copia.__doc__ = doc
    return copia


def docstrings(pasta):
    perguntas = [ler("consultas.json", "consultas")[4]["pergunta"],
                 "O prazo do protocolo 2026001234 é de 20 dias corridos após a última movimentação. Quando vence?"]
    registros = []
    for nome, doc in [("so_quando_usar", "Use para consultar a situação do processo. numero é um protocolo de dez algarismos."),
                      ("tambem_o_que_devolve", consultar_protocolo.__doc__)]:
        for repeticao in range(1, 4):
            for indice, pergunta in enumerate(perguntas, 1):
                ferramentas = [copiar_docstring(doc), *FUNCOES[1:]]
                medicao, resposta = executar(pergunta, ferramentas=ferramentas, paralelas=False, regra_ordem=False)
                cadeia = encadeamento(resposta, "2026-07-21" if indice == 1 else "2026-03-14") if medicao["status"] == "concluido" else None
                medicao.update(versao=nome, docstring=doc, pergunta=indice, repeticao=repeticao, encadeamento=cadeia)
                registros.append(medicao)
                salvar(pasta, "docstrings.json", registros)


def privacidade_e_erro(pasta):
    # Apenas CPF fictício; evidência bruta fica em memória e não é gravada.
    cpf, protocolo = "123.456.789-00", "2026005678"
    pergunta = f"Qual a situação do protocolo {protocolo}? Meu CPF é {cpf}."
    evidencias = []
    for protegido in (False, True):
        captura = io.StringIO()
        handler = logging.StreamHandler(captura)
        logger = logging.getLogger("agno")
        nivel_anterior, propagacao_anterior = logger.level, logger.propagate
        handlers_anteriores = logger.handlers[:]
        logger.handlers = [handler]
        logger.propagate = False
        logger.setLevel(logging.DEBUG)
        try:
            agente = construir_agente(debug=True, filtros=False)
            agente.pre_hooks = [guardrail()] if protegido else None
            resposta = agente.run(pergunta)
            medicao = registro(resposta)
        except Exception as erro:
            medicao = falha(erro)
        finally:
            logger.handlers = handlers_anteriores
            logger.setLevel(nivel_anterior)
            logger.propagate = propagacao_anterior
        log = captura.getvalue()
        ferramentas = medicao.get("ferramentas", [])
        evidencias.append({"protegido": protegido, "execucao": medicao,
                           "cpf_no_log": cpf in log, "protocolo_no_log": protocolo in log,
                           "protocolo_preservado_na_ferramenta": any(t["nome"] == "consultar_protocolo" and t["argumentos"].get("numero") == protocolo for t in ferramentas),
                           "log_bruto_persistido": False})
    salvar(pasta, "privacidade_debug.json", evidencias)
    # Provoca erro independente de parâmetros específicos de uma família.
    medicao, resposta = executar("Consulte o protocolo 2026005678.", identificador="modelo-inexistente-minilab-aula06")
    medicao["provocacao"] = "Identificador de modelo inválido; exige rede para distinguir de falha de conexão."
    medicao["status_nativo"] = str(getattr(resposta, "status", None)) if resposta else None
    salvar(pasta, "erro_api.json", medicao)


def preparar_conferencia(pasta):
    linhas = []
    for minuta in ler("minutas.json", "minutas"):
        for defeito in minuta["defeitos"]:
            linhas.append({"minuta": minuta["id"], "defeito": defeito["id"], "descricao": defeito["descricao"],
                           "onde_conferir": defeito["onde_conferir"], "agente_apontou": "pendente", "conferencia_servidor": "pendente", "evidencia": ""})
    with (pasta / "conferencia_minutas.csv").open("w", encoding="utf-8-sig", newline="") as arquivo:
        writer = csv.DictWriter(arquivo, fieldnames=list(linhas[0]))
        writer.writeheader()
        writer.writerows(linhas)


def minutas(pasta):
    registros = []
    for minuta in ler("minutas.json", "minutas"):
        print(f"Revisão {minuta['id']}", flush=True)
        try:
            revisao, medidas = revisar(minuta["texto"], minuta["tipo"])
            registro_minuta = {"id": minuta["id"], "status": "concluido", "revisao": revisao.model_dump(), "medidas": medidas}
        except Exception as erro:
            registro_minuta = {"id": minuta["id"], **falha(erro)}
        registro_minuta["conferencia_humana"] = "pendente"
        registros.append(registro_minuta)
        salvar(pasta, f"revisao_{minuta['id']}.json", registro_minuta)
    salvar(pasta, "revisoes.json", registros)
    preparar_conferencia(pasta)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--etapa", choices=["offline", "atendimento", "paralelismo", "docstrings", "verificacoes", "minutas", "todas"], default="offline")
    args = parser.parse_args()
    pasta = BASE / "resultados" / datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    pasta.mkdir(parents=True)
    salvar(pasta, "manifesto.json", {"etapa": args.etapa, "modelo": MODELO,
           "dados": "fictícios; substituir pelos reais anonimizados para avaliação literal",
           "env_anterior_existe": ENV_ANTERIOR.is_file(), "chave_copiada": False})
    etapas = {"offline": offline, "atendimento": atendimento, "paralelismo": paralelismo,
              "docstrings": docstrings, "verificacoes": privacidade_e_erro, "minutas": minutas}
    selecionadas = list(etapas) if args.etapa == "todas" else [args.etapa]
    for nome in selecionadas:
        if nome != "offline":
            try:
                import agno  # noqa: F401
            except ImportError:
                salvar(pasta, "dependencia_pendente.json", {"status": "bloqueado", "motivo": "Agno ausente. Instale requirements.txt e repita a etapa.", "etapas_nao_executadas": [n for n in selecionadas if n != "offline"]})
                break
        etapas[nome](pasta)
    (BASE / "resultados" / "ULTIMA_EXECUCAO.txt").write_text(str(pasta.relative_to(BASE)) + "\n", encoding="utf-8")
    print(f"Evidências: {pasta}")


if __name__ == "__main__":
    main()
