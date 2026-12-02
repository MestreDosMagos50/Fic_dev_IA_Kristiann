"""Interface local guiada da aula 06: demonstração Python e modo OpenAI."""
import importlib.util
import json
import os
import uuid
from datetime import date, datetime, timezone
from types import SimpleNamespace

import streamlit as st

from auditoria import MENSAGEM_ERRO, mensagem_segura
from config import BASE
from demonstracao import carregar, data_br, demonstrar_atendimento, reais, revisar_demonstracao
from ferramentas import calcular_atualizacao_debito, calcular_prazo, consultar_manual_setor, consultar_protocolo
from ferramentas_redacao import MANUAL
from privacidade import proteger, sanear

SECOES = ["Comece aqui", "1 · Fontes e ferramentas", "2 · Atendimento", "3 · Verificações", "4 · Revisor de minutas", "5 · Resultados", "Como executar"]
MODO_DEMO, MODO_API = "Demonstração sem API", "OpenAI"


def ir_para(secao):
    st.session_state["secao"] = secao


def comecar():
    st.session_state.update(secao=SECOES[2], caso="Q05")
    st.session_state["atendimento_demo"] = demonstrar_atendimento("Q05")
    st.session_state["passo_demo"] = 0


def avancar():
    st.session_state["passo_demo"] += 1


def registrar(titulo, dados):
    """Preserva a natureza da execução e mascara valores pessoais nos registros."""
    pasta = BASE / "resultados" / "interface"
    registro = sanear({"titulo": titulo, "quando": datetime.now(timezone.utc).isoformat(), **dados})
    try:
        pasta.mkdir(parents=True, exist_ok=True)
        caminho = pasta / (datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ") + ".json")
        caminho.write_text(json.dumps(registro, ensure_ascii=False, indent=2), encoding="utf-8")
    except OSError:
        st.warning("O resultado foi exibido, mas não pôde ser salvo nesta pasta.")
    else:
        st.caption("Registro salvo. Você pode consultá-lo na seção Resultados.")


def api_disponivel():
    faltam = [m for m in ("agno", "openai") if importlib.util.find_spec(m) is None]
    if faltam:
        st.info("Para usar OpenAI, instale as dependências completas pelo passo a passo em Como executar. A demonstração já está disponível.")
        return False
    if not os.getenv("OPENAI_API_KEY"):
        st.info("A chave não foi encontrada. Veja a configuração em Como executar.")
        return False
    st.caption("A chave foi encontrada. A conexão e o acesso ao modelo serão verificados ao executar.")
    return True


def inicio():
    st.caption("BLOCO 05 / AULA 06 / INTRODUÇÃO AO AGNO")
    st.title("Da pergunta à resposta conferível")
    st.write("Acompanhe como um assistente consulta fontes, calcula um prazo e entrega uma sugestão para o servidor conferir.")
    with st.container(border=True):
        st.subheader("Um caso para começar")
        st.write("Um fornecedor precisa entregar documentos em 15 dias úteis após a última movimentação do processo. Como descobrir a data limite?")
        st.button("Começar exemplo guiado", type="primary", on_click=comecar)
        st.caption("Funciona sem API. Você avança uma etapa por vez e vê os dados que passam entre as consultas.")
    colunas = st.columns(4)
    for coluna, numero, titulo, descricao in zip(colunas, range(1, 5),
            ["Consultar fontes", "Atender com rastro", "Conferir falhas", "Revisar a minuta"],
            ["Experimente as quatro ferramentas do setor.", "Veja a origem da situação, da data e do valor.", "Entenda ordem, documentação, privacidade e erros.", "Compare o original, ajuste a sugestão e confira antes de baixar."]):
        with coluna:
            st.markdown(f"### {numero:02d} · {titulo}")
            st.write(descricao)
    st.info("Todos os dados são fictícios. A demonstração usa funções Python e textos preparados; o modo OpenAI executa o agente e pode consumir créditos da API.")


def fontes():
    st.title("1 · Experimente as fontes")
    st.write("Uma ferramenta é uma função que consulta um dado ou faz um cálculo. Você pode testá-la antes de entregar essa função ao agente.")
    fonte = st.radio("O que você quer consultar?", ["Processo", "Prazo", "Orientação do setor", "Débito"], horizontal=True)
    with st.form("consulta_fonte"):
        if fonte == "Processo":
            numero = st.selectbox("Protocolo de exemplo", ["2026009012", "2026001234", "2026005678"])
        elif fonte == "Prazo":
            inicio_prazo = st.date_input("Data inicial", date(2026, 7, 21))
            dias = st.number_input("Quantidade de dias", min_value=0, max_value=3660, value=15, step=1)
            uteis = st.checkbox("Contar apenas segunda a sexta", value=True)
        elif fonte == "Orientação do setor":
            assunto = st.selectbox("Assunto", ["documentação", "recurso", "débito"])
        else:
            valor = st.number_input("Valor principal em reais", min_value=0.01, max_value=1e12, value=4800.0, step=100.0)
            meses = st.number_input("Meses de atraso", min_value=0, max_value=1200, value=5, step=1)
            multa = st.checkbox("Incluir multa quando houver atraso", value=True)
        enviado = st.form_submit_button("Consultar esta fonte", type="primary")
    if enviado:
        if fonte == "Processo":
            resultado = json.loads(consultar_protocolo(numero))
            st.success(resultado["situacao"])
            st.write("Última movimentação: " + data_br(resultado["ultima_movimentacao"]))
        elif fonte == "Prazo":
            resultado = json.loads(calcular_prazo(inicio_prazo.isoformat(), dias, uteis))
            if "erro" in resultado:
                st.error(resultado["erro"])
            else:
                st.success("Data limite: " + data_br(resultado["vencimento"]))
                st.caption(resultado["ressalva"])
        elif fonte == "Orientação do setor":
            resultado = json.loads(consultar_manual_setor(assunto))
            st.success(resultado["regra"])
        else:
            resultado = json.loads(calcular_atualizacao_debito(valor, meses, multa))
            if "erro" in resultado:
                st.error(resultado["erro"])
            else:
                st.metric("Total simulado", reais(resultado["total"]))
                st.write(f"Corrigido: {reais(resultado['corrigido'])} · Juros: {reais(resultado['juros'])} · Multa: {reais(resultado['multa'])}")
                st.caption(resultado["ressalva"])
        st.caption("Fonte: " + resultado["fonte"] + " · Consulta local, sem IA.")
        with st.expander("Ver os dados devolvidos pela função"):
            st.json(resultado)
    st.button("Continuar para o atendimento", on_click=ir_para, args=(SECOES[2],))


def mostrar_medidas(dado):
    colunas = st.columns(3)
    colunas[0].metric("Consultas a ferramentas", len(dado.get("ferramentas", [])))
    chamadas = dado.get("chamadas_modelo")
    colunas[1].metric("Chamadas ao modelo", chamadas if chamadas is not None else "Não disponível")
    custo = dado.get("custo_estimado_usd")
    colunas[2].metric("Custo estimado", f"US$ {custo:.6f}" if custo is not None else "Sem medição de IA")


def atendimento(modo):
    st.title("2 · Acompanhe o atendimento")
    st.write("Escolha um caso. Observe quais fontes são necessárias e quais dados entram na resposta.")
    consultas = {c["id"]: c for c in carregar("consultas.json", "consultas")}
    codigo = st.selectbox("Pergunta de exemplo", list(consultas), key="caso", format_func=lambda k: k + " · " + consultas[k]["pergunta"])
    if modo == MODO_DEMO:
        st.info("Demonstração local: o roteiro escolhe as ferramentas; nenhuma decisão ou resposta vem de um modelo.")
        if st.button("Executar demonstração", type="primary"):
            st.session_state["atendimento_demo"] = demonstrar_atendimento(codigo)
            st.session_state["passo_demo"] = 0
        dado = st.session_state.get("atendimento_demo")
        if dado and dado["id"] == codigo:
            atual = st.session_state.get("passo_demo", 0)
            passos = dado["passos"]
            st.progress((atual + 1) / len(passos), text=f"Etapa {atual + 1} de {len(passos)}")
            for indice, passo in enumerate(passos[:atual + 1], 1):
                with st.container(border=True):
                    st.subheader(f"{indice}. {passo['titulo']}")
                    st.write(passo["explicacao"])
                    if "resposta" in passo:
                        st.success(passo["resposta"])
                    else:
                        resultado = passo["resultado"]
                        if "ultima_movimentacao" in resultado:
                            st.write(f"**Situação:** {resultado['situacao']}  \n**Data obtida:** {data_br(resultado['ultima_movimentacao'])}")
                        elif "vencimento" in resultado:
                            st.write("**Data calculada:** " + data_br(resultado["vencimento"]))
                        with st.expander("Ver fonte, argumentos e retorno"):
                            st.json({"funcao": passo["ferramenta"], "argumentos": passo["argumentos"], "retorno": resultado})
            if atual < len(passos) - 1:
                st.button("Próxima etapa", type="primary", on_click=avancar)
            else:
                mostrar_medidas(dado)
                if st.button("Salvar esta demonstração"):
                    registrar("Atendimento " + codigo, dado)
                st.button("Continuar para as verificações", on_click=ir_para, args=(SECOES[3],))
    else:
        pronto = api_disponivel()
        pergunta = st.text_area("Pergunta para o agente", value=consultas[codigo]["pergunta"], key="pedido_" + codigo, height=130)
        if st.button("Consultar com OpenAI", type="primary", disabled=not pronto):
            if not pergunta.strip():
                st.error("Escreva uma pergunta antes de consultar.")
            else:
                from assistente import executar
                with st.spinner("Consultando as fontes e preparando a resposta…"):
                    dado, _ = executar(pergunta)
                dado.update(modo="openai", ia_executada=True if dado["status"] == "concluido" else None, id=codigo, pergunta=proteger(pergunta)[0])
                st.session_state["atendimento_api"] = dado
                registrar("Atendimento OpenAI", dado)
        dado = st.session_state.get("atendimento_api")
        if dado and dado["id"] == codigo:
            st.caption("Pergunta executada: " + dado["pergunta"])
            (st.success if dado["status"] == "concluido" else st.error)(dado["resposta"])
            mostrar_medidas(dado)
            with st.expander("Ver as fontes e o consumo registrados"):
                st.json(dado)


def experimento_modelo(modo):
    with st.expander("Executar as medições pedidas no minilab"):
        st.write("As demonstrações explicam o mecanismo. As medições abaixo executam agentes e registram o comportamento observado.")
        nomes = {"atendimento": "Oito atendimentos", "paralelismo": "Encadeamento: 3× com e 3× sem paralelo",
                 "docstrings": "Docstrings: duas versões, duas perguntas, três repetições",
                 "verificacoes": "Debug com CPF fictício e erro de API", "minutas": "Revisão das três minutas"}
        etapa = st.selectbox("Experimento", list(nomes), format_func=nomes.get)
        pronto = api_disponivel() if modo == MODO_API else False
        if modo != MODO_API:
            st.caption("Selecione OpenAI na barra lateral para habilitar estas medições.")
        st.caption("Pode levar alguns minutos e consumir créditos. Os registros são salvos a cada caso pelo executor.")
        if st.button("Executar experimento selecionado", disabled=not pronto):
            from executar import atendimento as lote, docstrings, minutas, paralelismo, privacidade_e_erro
            etapas = {"atendimento": lote, "docstrings": docstrings, "minutas": minutas, "paralelismo": paralelismo, "verificacoes": privacidade_e_erro}
            pasta = BASE / "resultados" / datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
            pasta.mkdir(parents=True)
            with st.status("Executando " + nomes[etapa], expanded=True) as status:
                try:
                    etapas[etapa](pasta)
                except Exception as erro:
                    status.update(label="Experimento interrompido", state="error")
                    registrar(nomes[etapa], {"modo": "openai", "status": "erro", "tipo_erro": type(erro).__name__, "pasta": str(pasta.relative_to(BASE))})
                    st.error(MENSAGEM_ERRO)
                else:
                    status.update(label="Rodada registrada; confira sucessos e falhas nos arquivos", state="complete")
                    registrar(nomes[etapa], {"modo": "openai", "status": "rodada_registrada", "pasta": str(pasta.relative_to(BASE))})


def verificacoes(modo):
    st.title("3 · O que conferir antes de entregar")
    st.write("Explore os quatro cuidados do minilab. As ilustrações abaixo não medem o comportamento de um modelo.")
    aba_ordem, aba_docs, aba_pii, aba_erro = st.tabs(["Ordem das consultas", "Descrição da ferramenta", "Dados pessoais", "Falha de API"])
    with aba_ordem:
        st.subheader("O cálculo depende de uma informação que ainda vai chegar")
        st.write("Pergunta → consultar protocolo → obter a data → calcular prazo → responder.")
        a, b = st.columns(2)
        with a:
            st.markdown("**Depois de receber a consulta**")
            processo = json.loads(consultar_protocolo("2026009012"))
            correto = json.loads(calcular_prazo(processo["ultima_movimentacao"], 15))
            st.write("Data recebida: " + data_br(processo["ultima_movimentacao"]))
            st.success("Vencimento: " + data_br(correto["vencimento"]))
        with b:
            st.markdown("**Se a data for suposta antes do retorno**")
            suposta = date(2026, 10, 9)
            errado = json.loads(calcular_prazo(suposta.isoformat(), 15))
            st.write("Data suposta nesta ilustração: 09/10/2026")
            st.warning("O mesmo cálculo iria para " + data_br(errado["vencimento"]))
        st.caption("Desligar chamadas paralelas limita o lote a uma ferramenta. O histórico ainda deve comprovar que o retorno veio antes do cálculo.")
    with aba_docs:
        st.subheader("O agente lê a descrição para escolher a ferramenta")
        a, b = st.columns(2)
        a.info("Descrição curta: consulte esta ferramenta para saber a situação do processo.")
        b.success("Descrição completa: consulte a situação ou a data de início de um prazo. O retorno inclui assunto, situação e data da última movimentação, em AAAA-MM-DD. Envie um protocolo de dez algarismos.")
        st.write("A descrição completa deixa explícito que a ferramenta também fornece a data necessária ao calendário.")
    with aba_pii:
        texto = st.text_area("Texto fictício para verificar", "Protocolo 2026005678; meu CPF é 123.456.789-00.", key="texto_privacidade")
        if st.button("Ver como o texto é protegido"):
            protegido, _ = proteger(texto)
            st.code(protegido, language=None)
            st.caption("A máscara local preserva o protocolo e troca o CPF por um marcador. Esse teste não executa o guardrail do Agno nem comprova o conteúdo de seus logs.")
    with aba_erro:
        st.write("Uma falha técnica precisa virar uma mensagem útil. Seu conteúdo bruto não deve aparecer como resposta ao cidadão.")
        if st.button("Simular uma falha"):
            st.error(mensagem_segura(SimpleNamespace(status="error", content="Detalhe técnico da falha simulada")))
            st.caption("Simulação local de um status de erro; nenhuma requisição foi enviada.")
    experimento_modelo(modo)
    st.button("Continuar para o revisor", on_click=ir_para, args=(SECOES[4],))


def carregar_minuta(codigo):
    minuta = next(m for m in carregar("minutas.json", "minutas") if m["id"] == codigo)
    st.session_state.update(minuta=minuta["texto"], tipo=minuta["tipo"], minuta_rascunho=minuta["texto"], tipo_rascunho=minuta["tipo"], conferencia=False)
    for chave in ("resultado", "texto_conferido", "rascunho_conferido"):
        st.session_state.pop(chave, None)


def revisor(modo):
    from app_revisor import renderizar_revisor

    if st.session_state.get("modo_revisor_anterior") != modo:
        for chave in ("resultado", "texto_conferido", "rascunho_conferido", "conferencia"):
            st.session_state.pop(chave, None)
        st.session_state["modo_revisor_anterior"] = modo
    minutas = {m["id"]: m for m in carregar("minutas.json", "minutas")}
    codigo = st.selectbox("Exemplo para carregar", list(minutas), format_func=lambda k: k + " · " + minutas[k]["tipo"])
    st.button("Carregar minuta de exemplo", on_click=carregar_minuta, args=(codigo,))
    if modo == MODO_DEMO:
        st.info("Carregue uma minuta pronta e clique em Revisar. A sugestão foi escrita para esta demonstração; apenas as verificações locais são executadas agora.")
        funcao = revisar_demonstracao
    else:
        if not api_disponivel():
            return
        funcao = None
    def ao_revisar(revisao, medidas):
        st.session_state["id_conferencia"] = uuid.uuid4().hex
        registrar("Revisão de minuta", {"modo": "demonstracao_local" if modo == MODO_DEMO else "openai", "ia_executada": modo == MODO_API,
                  "status": "sugestao_para_conferencia", "revisao": revisao.model_dump(), "medidas": medidas, "conferencia_humana": "pendente"})
    renderizar_revisor(revisor_func=funcao, apos_revisao=ao_revisar)
    if "resultado" in st.session_state:
        st.caption("O registro salvo é a sugestão anterior à sua conferência. O arquivo baixado contém os seus ajustes.")
        original = st.session_state["resultado"][0]
        exemplo = next((m for m in minutas.values() if m["texto"] == original), None)
        if exemplo:
            with st.expander("Confrontar a sugestão com as faltas esperadas"):
                st.write("Leia o texto, as alterações e os avisos. Para cada falta já anotada no exemplo, indique se ela foi apontada.")
                if modo == MODO_DEMO:
                    st.caption("Esta conferência avalia a sugestão preparada. As medições de comportamento do modelo precisam do modo OpenAI.")
                respostas = []
                for defeito in exemplo["defeitos"]:
                    escolha = st.radio(defeito["descricao"], ["Pendente", "Apontou", "Deixou passar"], horizontal=True,
                                       key=f"falta_{st.session_state['id_conferencia']}_{defeito['id']}")
                    respostas.append({"defeito": defeito["id"], "descricao": defeito["descricao"], "conferencia": escolha})
                apontadas = sum(r["conferencia"] == "Apontou" for r in respostas)
                omitidas = sum(r["conferencia"] == "Deixou passar" for r in respostas)
                pendentes = len(respostas) - apontadas - omitidas
                st.write(f"{apontadas} apontadas · {omitidas} deixadas passar · {pendentes} pendentes")
                if st.button("Salvar conferência das faltas", disabled=pendentes > 0):
                    registrar("Conferência das faltas " + exemplo["id"], {"modo": "demonstracao_local" if modo == MODO_DEMO else "openai",
                              "status": "faltas_conferidas", "minuta": exemplo["id"], "conferencia_faltas": respostas,
                              "apontadas": apontadas, "deixadas_passar": omitidas})


def resultados():
    st.title("5 · Consulte seus resultados")
    st.write("Os registros distinguem demonstrações locais de execuções com OpenAI. Dados pessoais reconhecidos pelos padrões são mascarados antes de salvar.")
    arquivos = sorted((BASE / "resultados" / "interface").glob("*.json"), reverse=True)
    registros = {}
    for caminho in arquivos:
        try:
            registros[caminho.name] = json.loads(caminho.read_text(encoding="utf-8"))
        except (ValueError, OSError):
            continue
    if registros:
        chave = st.selectbox("Registro da interface", list(registros), format_func=lambda k: registros[k]["titulo"] + " · " + registros[k]["modo"] + " · " + registros[k]["quando"][:19])
        dado = registros[chave]
        st.caption("Demonstração sem modelo" if dado["modo"] == "demonstracao_local" else "Execução solicitada no modo OpenAI; confira o status registrado.")
        if "resposta" in dado:
            st.write(dado["resposta"])
        if "revisao" in dado:
            st.write(dado["revisao"]["texto_revisado"])
            st.caption("Sugestão registrada antes da conferência humana.")
        if "conferencia_faltas" in dado:
            st.write(f"{dado['apontadas']} faltas apontadas · {dado['deixadas_passar']} deixadas passar")
            st.dataframe(dado["conferencia_faltas"], hide_index=True)
        with st.expander("Ver o registro completo"):
            st.json(dado)
        st.download_button("Baixar registro", json.dumps(dado, ensure_ascii=False, indent=2), file_name=chave, mime="application/json")
    else:
        st.info("Ainda não há registros da interface. Complete e salve uma demonstração de atendimento ou revise uma minuta.")
    pastas = sorted([p for p in (BASE / "resultados").iterdir() if p.is_dir() and p.name != "interface"], reverse=True)
    with st.expander("Consultar arquivos das rodadas do minilab"):
        if pastas:
            pasta = st.selectbox("Rodada", pastas, format_func=lambda p: p.name)
            arquivos_rodada = sorted(pasta.glob("*.json"))
            if arquivos_rodada:
                arquivo = st.selectbox("Arquivo", arquivos_rodada, format_func=lambda p: p.name)
                st.json(json.loads(arquivo.read_text(encoding="utf-8")))
        else:
            st.write("Nenhuma rodada do executor foi salva ainda.")


def como_executar():
    st.title("Como executar e estudar o minilab")
    st.markdown("1. Abra um terminal e entre na pasta da atividade.")
    st.code("cd " + str(BASE), language="bash")
    st.markdown("2. Inicie a interface. O script prepara as dependências da tela quando necessário.")
    st.code("bash abrir_painel.sh", language="bash")
    st.markdown("3. Abra **http://127.0.0.1:8506** no navegador e mantenha o terminal aberto.")
    st.markdown("4. Clique em **Começar exemplo guiado** e avance em **Próxima etapa**. Depois visite Fontes, Verificações e Revisor de minutas.")
    st.markdown("5. No revisor, clique em **Carregar minuta de exemplo**, depois em **Revisar**. Ajuste o texto, confira as pendências e marque a conferência para baixar.")
    st.markdown("6. Para usar a API, instale as dependências completas em outro terminal, na mesma pasta, e selecione **OpenAI** na barra lateral.")
    st.code(".venv/bin/python -m pip install -r requirements.txt", language="bash")
    st.write("A chave é lida automaticamente da aula 02 do bloco 05. Não é necessário colar a chave na interface. O modo OpenAI precisa de internet e de acesso ao modelo configurado.")
    with st.expander("Executar todos os experimentos pelo terminal"):
        st.code(".venv/bin/python executar.py --etapa todas\n.venv/bin/python testes.py", language="bash")
        st.write("Os resultados são gravados em resultados/. As sugestões ainda precisam de conferência humana.")
    st.caption("Para encerrar a interface, use Ctrl+C no terminal em que ela foi iniciada.")


def main():
    st.set_page_config(page_title="Aula 06 · Minilab guiado", page_icon="🔎", layout="wide")
    st.markdown("""<style>
    .stApp {background: #f7f8fb;}
    h1, h2, h3 {color: #172b42;}
    [data-testid="stSidebar"] {background: #eaf0f6;}
    [data-testid="stMetric"] {background: white; border: 1px solid #dce4ed; padding: 1rem; border-radius: 12px;}
    .block-container {max-width: 1180px; padding-top: 2.2rem; padding-bottom: 3rem;}
    </style>""", unsafe_allow_html=True)
    with st.sidebar:
        st.markdown("## Minilab guiado")
        st.caption("Bloco 05 · Aula 06")
        modo = st.radio("Como você quer experimentar?", [MODO_DEMO, MODO_API], key="modo_painel")
        st.caption("Demonstração: sem chave e sem chamadas ao modelo." if modo == MODO_DEMO else "OpenAI: agente real, com consumo de API.")
        st.divider()
        secao = st.radio("Percurso da atividade", SECOES, key="secao")
    if secao == SECOES[0]:
        inicio()
    elif secao == SECOES[1]:
        fontes()
    elif secao == SECOES[2]:
        atendimento(modo)
    elif secao == SECOES[3]:
        verificacoes(modo)
    elif secao == SECOES[4]:
        revisor(modo)
    elif secao == SECOES[5]:
        resultados()
    else:
        como_executar()


if __name__ == "__main__":
    main()
