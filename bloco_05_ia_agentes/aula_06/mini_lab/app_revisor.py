"""Formulário Streamlit: original, sugestão editável e conferência humana."""
import streamlit as st

from ferramentas_redacao import MANUAL
from revisor import RevisaoIndisponivel

ROTULOS = {
    "consultar_manual_redacao": "Consultando o manual do setor",
    "verificar_dados_pessoais": "Verificando dados pessoais",
    "medir_legibilidade": "Verificando o tamanho das frases",
}

def renderizar_revisor(revisor_func=None, apos_revisao=None):
    """Usa a mesma conferência na tela isolada e no painel guiado."""
    if revisor_func is None:
        from revisor import revisar as revisor_func
    funcao = revisor_func
    st.title("Revisor de minutas")
    st.caption("Compras e gestão documental · Manual didático da aula 06")
    st.write("Cole uma minuta, peça a revisão e confira o resultado antes de baixar.")


    def invalidar_conferencia():
        st.session_state["conferencia"] = False
        st.session_state["rascunho_conferido"] = st.session_state["texto_conferido"]

    st.session_state.setdefault("minuta", st.session_state.get("minuta_rascunho", ""))
    st.session_state.setdefault("tipo", st.session_state.get("tipo_rascunho", list(MANUAL)[0]))

    with st.form("formulario_minuta"):
        minuta = st.text_area("Minuta original", height=220, key="minuta")
        tipo = st.selectbox("Tipo de documento", list(MANUAL), key="tipo")
        enviado = st.form_submit_button("Revisar", type="primary")

    if enviado:
        st.session_state["minuta_rascunho"] = minuta
        st.session_state["tipo_rascunho"] = tipo
        # Impede baixar o resultado de um pedido anterior após um novo pedido falhar.
        st.session_state.pop("resultado", None)
        st.session_state.pop("texto_conferido", None)
        st.session_state.pop("rascunho_conferido", None)
        st.session_state["conferencia"] = False
        if not minuta.strip():
            st.error("Cole a minuta antes de pedir a revisão.")
        else:
            with st.status("Revisando a minuta", expanded=True) as status:
                try:
                    # Agente novo por envio: evita estado mutável entre sessões.
                    revisao, medidas = funcao(minuta, tipo, ao_chamar_ferramenta=lambda nome: st.write(ROTULOS.get(nome, nome)))
                except (RevisaoIndisponivel, ValueError) as erro:
                    status.update(label="Revisão não concluída", state="error")
                    st.error(str(erro))
                else:
                    status.update(label=f"Revisão concluída em {medidas['segundos']:.1f} s", state="complete")
                    st.session_state["resultado"] = (minuta, revisao, medidas)
                    st.session_state["texto_conferido"] = revisao.texto_revisado
                    st.session_state["rascunho_conferido"] = revisao.texto_revisado
                    if apos_revisao is not None:
                        apos_revisao(revisao, medidas)

    if "resultado" in st.session_state:
        original, revisao, medidas = st.session_state["resultado"]
        st.session_state.setdefault("texto_conferido", st.session_state.get("rascunho_conferido", revisao.texto_revisado))
        antes, depois = st.columns(2)
        with antes:
            st.subheader("Original")
            st.text_area("Texto recebido", value=original, height=300, disabled=True)
        with depois:
            st.subheader("Sugestão para conferência")
            st.text_area("Confira e ajuste o texto", height=300, key="texto_conferido", on_change=invalidar_conferencia)
        if revisao.avisos:
            st.warning("Pendências para o servidor\n\n" + "\n".join(f"- {a}" for a in revisao.avisos))
        if revisao.alteracoes:
            st.dataframe([a.model_dump() for a in revisao.alteracoes], hide_index=True)
        st.checkbox("Conferi os fatos, os dados pessoais e as pendências do texto atual.", key="conferencia")
        st.download_button("Baixar texto conferido", data=st.session_state["texto_conferido"],
                           file_name="minuta-conferida.txt", mime="text/plain",
                           disabled=not st.session_state["conferencia"])
        custo = medidas.get("custo_estimado_usd")
        if medidas.get("modo") == "demonstracao_local":
            st.caption("Demonstração local · 0 chamadas à API · sugestão preparada para o exercício.")
        else:
            with st.expander("Ver consumo desta revisão"):
                st.write(f"{medidas.get('chamadas_modelo')} chamadas · {medidas.get('tokens_entrada')} tokens de entrada · "
                         f"{medidas.get('tokens_saida')} de saída · "
                         + (f"estimativa US$ {custo:.6f}" if custo is not None else "custo indisponível"))
        st.caption("O texto fica nesta sessão. O download contém seus ajustes.")


if __name__ == "__main__":
    st.set_page_config(page_title="Aula 06 · Revisor de minutas", page_icon="📝", layout="wide")
    renderizar_revisor()
