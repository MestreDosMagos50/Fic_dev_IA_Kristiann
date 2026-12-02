"use strict";

const criterios = ["URGENTE", "NORMAL", "INFORMATIVO", "REVISAR"];
const rotulos = { URGENTE: "Urgente", NORMAL: "Normal", INFORMATIVO: "Informativo", REVISAR: "Revisão manual" };
const cores = { URGENTE: "#cc433e", NORMAL: "#d79b29", INFORMATIVO: "#36a479", REVISAR: "#7385a4" };
const tipos = { RECLAMACAO: "Reclamação", DENUNCIA: "Denúncia", SOLICITACAO: "Solicitação", SUGESTAO: "Sugestão", ELOGIO: "Elogio", OUTRO: "Outro" };

function normalizar(texto) {
  return texto.toLowerCase().normalize("NFD").replace(/\p{Diacritic}/gu, "");
}

function executar(cenario, regraRevisada = false) {
  const perfil = CENARIOS[cenario];
  const avaliacao = new Map(perfil.avaliacao.map(([id, ...campos]) => [id, campos]));
  return perfil.mensagens.map(email => {
    const [tipo, base, unidade, dado_sensivel, resumo, motivo] = avaliacao.get(email.id);
    const texto = normalizar(email.assunto + " " + email.corpo);
    const reclassificado = regraRevisada && cenario === "ses" && /(?:remedio|medicamento) vencido/.test(texto) && /vendendo|a venda/.test(texto);
    const prioridade = reclassificado ? "URGENTE" : base;
    const justificativa = reclassificado ? "A regra revisada trata medicamento vencido à venda como urgente." : motivo;
    const sigilo_denuncia = tipo === "DENUNCIA" && /sigilo|nao quero me identificar/.test(texto);
    const restrito = sigilo_denuncia || dado_sensivel;
    const protocolo = `OUV-${email.recebido_em.slice(0, 10).replaceAll("-", "")}-${email.id.replace(/[^a-z0-9]/gi, "").slice(-6).toUpperCase()}`;
    const acao = {
      URGENTE: "A equipe vai revisar e encaminhar a mensagem com prioridade.",
      NORMAL: "A unidade responsável vai analisar a mensagem.",
      INFORMATIVO: "Agradecemos pelo contato.",
    }[prioridade];
    const resposta_padrao = sigilo_denuncia || !acao ? "" :
      `Olá,\n\nSua mensagem foi registrada sob o protocolo ${protocolo}. ${acao}\n\n${perfil.nome}`;
    return {
      protocolo, mensagem_id: email.id, recebido_em: email.recebido_em,
      remetente: restrito ? "" : email.remetente,
      assunto: restrito ? "Acesso restrito" : email.assunto,
      tipo, prioridade, unidade, resumo, dado_sensivel, sigilo_denuncia,
      justificativa, resposta_padrao,
    };
  });
}

function varianteAcademica(email) {
  const texto = normalizar(email.assunto + " " + email.corpo);
  if (/termina hoje|daqui a uma hora/.test(texto)) return "URGENTE";
  if (/urgente/.test(texto)) return "REVISAR";
  if (/agradec|obrigad|comunicad|para ciencia/.test(texto) && !/corrijam/.test(texto)) return "INFORMATIVO";
  return "NORMAL";
}

function contar(registros) {
  const total = Object.fromEntries(criterios.map(fila => [fila, 0]));
  for (const item of registros) total[item.prioridade]++;
  return total;
}

const $ = id => document.getElementById(id);
function el(tag, texto, classe) {
  const item = document.createElement(tag);
  if (texto !== undefined) item.textContent = texto;
  if (classe) item.className = classe;
  return item;
}
function badge(fila) {
  return el("span", rotulos[fila], "badge " + fila.toLowerCase());
}
function linha(valores) {
  const tr = el("tr");
  for (const valor of valores) {
    const td = el("td");
    if (valor instanceof Node) td.append(valor);
    else td.textContent = valor;
    tr.append(td);
  }
  return tr;
}

let registros = [];
let filtro = "TODOS";
let selecionado;
const listaFalhas = [];

function abrirVisualizacao(view) {
  for (const botao of document.querySelectorAll("[data-view]")) {
    const ativa = botao.dataset.view === view;
    if (ativa) botao.setAttribute("aria-current", "page");
    else botao.removeAttribute("aria-current");
    $(botao.dataset.view).hidden = !ativa;
  }
}

function atualizar() {
  const cenario = $("cenario").value;
  $("regra-label").hidden = cenario !== "ses";
  registros = executar(cenario, $("regra").checked);
  filtro = "TODOS";
  selecionado = null;
  const total = contar(registros);
  $("metricas").replaceChildren(...criterios.map(fila => {
    const card = el("article", undefined, "card metric");
    card.dataset.fila = fila;
    card.style.setProperty("--accent", cores[fila]);
    card.append(el("span", rotulos[fila]), el("strong", total[fila]));
    return card;
  }));
  renderizarFila();
}

function renderizarFila() {
  const botoes = [["TODOS", "Todas"], ...criterios.map(fila => [fila, rotulos[fila]])].map(([valor, titulo]) => {
    const botao = el("button", titulo, "chip");
    botao.type = "button";
    botao.dataset.filter = valor;
    botao.setAttribute("aria-pressed", String(filtro === valor));
    botao.onclick = () => {
      filtro = valor;
      renderizarFila();
      $("filtros").querySelector(`[data-filter="${valor}"]`).focus();
    };
    return botao;
  });
  $("filtros").replaceChildren(...botoes);
  const visiveis = registros.filter(item => filtro === "TODOS" || item.prioridade === filtro);
  visiveis.sort((a, b) => criterios.indexOf(a.prioridade) - criterios.indexOf(b.prioridade));
  if (!visiveis.some(item => item.mensagem_id === selecionado)) selecionado = visiveis[0]?.mensagem_id;

  $("status").textContent = `${visiveis.length} de ${registros.length} mensagens · triagem simulada`;
  const perfil = CENARIOS[$("cenario").value];
  const tabela = visiveis.map(item => {
    const titulo = el("button", item.assunto);
    titulo.type = "button";
    titulo.dataset.id = item.mensagem_id;
    titulo.setAttribute("aria-label", `${item.assunto}, ${item.mensagem_id}`);
    titulo.onclick = () => {
      selecionado = item.mensagem_id;
      renderizarSelecao();
    };
    const msg = el("div", undefined, "message-cell");
    msg.append(titulo, el("small", `${item.mensagem_id} · ${tipos[item.tipo]}`));
    return linha([msg, badge(item.prioridade), perfil.nomes_unidades[item.unidade]]);
  });
  $("mensagens").replaceChildren(...tabela);
  if (!visiveis.length) {
    const vazia = linha(["Nenhuma mensagem nesta fila."]);
    vazia.firstElementChild.colSpan = 3;
    $("mensagens").append(vazia);
  }
  renderizarSelecao();
}

function renderizarSelecao() {
  for (const botao of $("mensagens").querySelectorAll("[data-id]")) {
    const ativo = botao.dataset.id === selecionado;
    botao.closest("tr").classList.toggle("selected", ativo);
    if (ativo) botao.setAttribute("aria-current", "true");
    else botao.removeAttribute("aria-current");
  }
  const item = registros.find(registro => registro.mensagem_id === selecionado);
  const painel = $("detalhes");
  if (!item) {
    painel.replaceChildren(el("h2", "Detalhes da mensagem"), el("p", "Selecione uma fila com mensagens."));
    return;
  }
  const perfil = CENARIOS[$("cenario").value];
  const email = perfil.mensagens.find(mensagem => mensagem.id === item.mensagem_id);
  const id = el("p", item.protocolo, "id");
  const campos = [
    ["Tipo", tipos[item.tipo]],
    ["Unidade", perfil.nomes_unidades[item.unidade]],
    ["Dado sensível", item.dado_sensivel ? "Sim" : "Não"],
    ["Sigilo de identidade", item.sigilo_denuncia ? "Sim" : "Não"],
  ];
  const metadados = el("dl", undefined, "detail-list");
  for (const [chave, valor] of campos) {
    const grupo = el("div");
    grupo.append(el("dt", chave), el("dd", valor));
    metadados.append(grupo);
  }
  const original = el("details");
  original.append(el("summary", "Ver e-mail fictício"), el("p", email.assunto), el("p", email.corpo));
  const rascunho = el("details");
  rascunho.append(el("summary", "Ver rascunho"), el("p", item.resposta_padrao));
  painel.replaceChildren(id, el("h2", item.resumo), badge(item.prioridade), metadados,
    el("h3", "Justificativa"), el("p", item.justificativa));
  if (item.prioridade === "URGENTE") painel.append(el("p", "Alerta simulado para a unidade responsável.", "notice"));
  if (item.sigilo_denuncia) painel.append(el("p", "Remetente omitido no registro. Resposta pelo canal restrito.", "notice"));
  else if (item.resposta_padrao) painel.append(rascunho);
  painel.append(original);
}

function comparar() {
  const original = executar("ses");
  const revisado = executar("ses", true);
  const alterados = original.filter((item, i) => item.prioridade !== revisado[i].prioridade);
  $("mudancas").textContent = alterados.map(item => `${item.mensagem_id} passa de normal para urgente com a regra revisada.`).join(" ") +
    ` As outras ${original.length - alterados.length} mensagens mantêm a fila.`;
  for (const [label, set] of [["Regra original", original], ["Regra revisada", revisado]]) {
    const contagens = contar(set);
    $("comparacao-ses").append(linha([label, ...criterios.map(fila => contagens[fila])]));
  }

  const academia = executar("academico");
  academia.forEach((item, i) => {
    const variante = varianteAcademica(CENARIOS.academico.mensagens[i]);
    const esperada = CENARIOS.academico.avaliacao[i][2];
    const parecer = {
      "acad-007": "Convincente. Identifica o pedido dentro do agradecimento.",
      "acad-008": "Parcial. Confirmar prazo e possível perda do benefício.",
    }[item.mensagem_id] ?? "Convincente. " + item.justificativa;
    $("comparacao-acad").append(linha([item.mensagem_id, badge(esperada), badge(item.prioridade), badge(variante), parecer]));
  });
}

function estimarCusto() {
  const volume = Math.max(0, Math.min(1e7, $("volume").valueAsNumber || 0));
  const custo = (6972 * 0.20 + 1254 * 1.20) / 12 / 1e6 * volume;
  $("custo").textContent = new Intl.NumberFormat("pt-BR", { style: "currency", currency: "USD" }).format(custo);
}

function exportar() {
  const json = JSON.stringify({ modo: "simulacao", cenario: $("cenario").value, registros }, null, 2);
  const url = URL.createObjectURL(new Blob([json], { type: "application/json" }));
  const link = el("a");
  link.href = url;
  link.download = `triagem-${$("cenario").value}.json`;
  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

function simularFalha() {
  const data = new Date();
  listaFalhas.unshift({
    ocorrido_em: data.toLocaleString("pt-BR"),
    workflow: "Simulação de falha",
    no: "Parar com erro",
    erro: "Falha controlada do Mini Lab da Aula 14.",
  });
  $("falhas-itens").replaceChildren(...listaFalhas.map(falha =>
    linha([falha.ocorrido_em, falha.workflow, falha.no, falha.erro])));
  $("falha-status").textContent = `${listaFalhas.length} registro(s) na demonstração local.`;
}

for (const botao of document.querySelectorAll("[data-view]")) {
  botao.addEventListener("click", () => abrirVisualizacao(botao.dataset.view));
}
$("cenario").addEventListener("change", atualizar);
$("regra").addEventListener("change", atualizar);
$("executar").addEventListener("click", () => {
  atualizar();
  $("status").textContent = `${registros.length} mensagens processadas · triagem simulada concluída`;
});
$("exportar").addEventListener("click", exportar);
$("volume").addEventListener("input", estimarCusto);
$("simular").addEventListener("click", simularFalha);
atualizar();
comparar();
estimarCusto();
