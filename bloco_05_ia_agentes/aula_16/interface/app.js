'use strict';

const dados = window.AULA16;
const n8n = 'http://localhost:5687';
const estado = {
  grupo: 'minilab',
  aba: 'conversas',
  selecao: 0
};
const titulos = ['Plantão e identidade', 'Consulta à Carta', 'Atendimento humano', 'Memória da conversa', 'Isolamento de sessão'];
const descricoes = ['Organiza os documentos em trechos pesquisáveis e guarda a origem de cada trecho.', 'Lê os dados atuais da tabela institucional em cada solicitação.', 'Gera o protocolo, grava o pedido e devolve o prazo de retorno.', 'Recebe a pergunta, recupera o contexto da sessão e aciona as ferramentas de atendimento.', 'Importa documentos de uma pasta do Google Drive. O exemplo aguarda uma pasta e uma credencial Google OAuth2.'];
const nomesNos = {
  'When clicking ‘Execute workflow’': 'Execução manual',
  'When Executed by Another Workflow': 'Chamada pelo agente',
  'When chat message received': 'Mensagem do cidadão',
  'Simple Memory': 'Memória da sessão',
  'Default Data Loader': 'Divisão do documento',
  'Carta de Serviços (inserir)': 'Índice da Carta',
  'consultar_carta_de_servicos': 'Consulta à Carta',
  'informacoes_institucionais': 'Tabela institucional',
  'abrir_atendimento_humano': 'Registro de protocolo'
};
const $ = seletor => document.querySelector(seletor);
function el(tag, classe, texto) {
  const n = document.createElement(tag);
  if (classe) n.className = classe;
  if (texto !== undefined) n.textContent = texto;
  return n;
}
function botao(texto, classe, aoClicar) {
  const n = el('button', classe, texto);
  n.type = 'button';
  n.addEventListener('click', aoClicar);
  return n;
}
function link(texto, url, classe) {
  const a = el('a', classe, texto);
  a.href = url;
  a.target = '_blank';
  a.rel = 'noopener';
  return a;
}
const lab = () => estado.grupo === 'minilab';
const grupo = () => dados[estado.grupo];
const fluxos = () => dados.fluxos[estado.grupo];
const agente = () => lab() ? 'Lia' : 'CLARA';
const execUrl = (id, fluxo = 3) => n8n + '/workflow/' + fluxos()[fluxo].id + '/executions/' + id;
const chatUrl = () => n8n + '/webhook/' + (lab() ? 'qualifica-aula16' : 'clara-setasc-aula16') + '/chat';
const casas = (n, digitos = 2) => n.toLocaleString('pt-BR', {
  minimumFractionDigits: digitos,
  maximumFractionDigits: digitos
});
const tituloDoc = t => t.split('\n')[0].replace(/^# (Carta de Serviços SETASC-MT: )?/, '');
function nomeNo(n) {
  if (n === 'CLARA') return agente();
  if (n === 'OpenAI Chat Model') return grupo()[0].provedor;
  if (n === 'Embeddings OpenAI' && grupo()[0].provedor.includes('local')) return 'Vetores lexicais locais';
  return nomesNos[n] || n;
}
function cabecalho(titulo, sub, acao) {
  const h = el('div', 'titulo-painel'),
    bloco = el('div');
  bloco.append(el('h2', '', titulo), el('span', 'sub', sub));
  h.append(bloco);
  if (acao) h.append(acao);
  return h;
}
function layout(titulo, opcoes, parte) {
  const g = el('div', 'grade'),
    aside = el('aside', 'cartao lateral'),
    painel = el('div', 'cartao');
  aside.append(el('h2', '', titulo));
  for (const [i, [nome, legenda]] of opcoes.entries()) {
    const b = botao('', 'item', () => {
      estado.selecao = i;
      render();
      $('.item[aria-pressed="true"]').focus({
        preventScroll: true
      });
    });
    b.setAttribute('aria-pressed', String(estado.selecao === i));
    b.append(el('strong', '', nome), el('small', '', legenda));
    aside.append(b);
  }
  parte(painel, estado.selecao);
  g.append(aside, painel);
  return g;
}
function documento(arquivo) {
  const texto = dados.cartas[estado.grupo][arquivo],
    artigo = el('article', 'documento corpo');
  artigo.append(el('h2', '', tituloDoc(texto)), el('span', 'arquivo', arquivo));
  for (const bloco of texto.trim().split(/\n\s*\n/)) {
    const corpo = bloco.split('\n').filter(l => !l.startsWith('# ')).join('\n');
    if (!corpo) continue;
    if (corpo.startsWith('## ')) {
      const [titulo, ...linhas] = corpo.slice(3).split('\n');
      artigo.append(el('h3', '', titulo));
      if (linhas.length) artigo.append(el('p', '', linhas.join('\n')));
    } else artigo.append(el('p', '', corpo));
  }
  return artigo;
}
function abrirFonte(arquivo) {
  $('#texto-fonte').replaceChildren(documento(arquivo));
  $('#fonte').showModal();
}
function fala(autor, texto, ia = false) {
  const b = el('div', 'fala' + (ia ? ' ia' : ''));
  const icon = el('span', 'avatar', ia ? agente()[0] : 'P');
  icon.setAttribute('aria-hidden', 'true');
  const corpo = el('div');
  corpo.append(el('span', 'falante', autor), el('p', '', texto));
  b.append(icon, corpo);
  return b;
}
function fichaProtocolo(p) {
  const box = el('div', 'registro');
  box.append(el('h3', '', 'Encaminhamento registrado'), el('p', '', p.protocolo + ' · ' + p.situacao));
  const d = el('details'),
    dl = el('dl');
  d.append(el('summary', '', 'Conferir registro na Data Table'));
  for (const [key, val] of Object.entries(p)) {
    if (['id', 'protocolo', 'situacao', 'createdAt', 'updatedAt'].includes(key)) continue;
    dl.append(el('dt', '', key), el('dd', '', String(val)));
  }
  d.append(dl, link('Abrir tabela no n8n', dados.tabelas[(lab() ? 'qualifica' : 'clara') + '_escalonamentos']));
  box.append(d);
  return box;
}
function conversas() {
  const sessoes = Array.from(new Set(grupo().map(r => r.sessao)));
  const opcoes = sessoes.map((s, i) => {
    const n = grupo().filter(r => r.sessao === s).length;
    return [titulos[i], n + (n === 1 ? ' mensagem' : ' mensagens')];
  });
  return layout('Cenários da bateria', opcoes, (painel, i) => {
    const turnos = grupo().filter(r => r.sessao === sessoes[i]);
    painel.append(cabecalho(titulos[i], agente() + ' · Conversa registrada', link('Conversar ao vivo', chatUrl(), 'botao')));
    const corpo = el('div', 'corpo');
    for (const r of turnos) {
      const box = el('div', 'turno'),
        meta = el('div', 'meta');
      const [texto, fonte] = r.resposta.split('\nFonte: ');
      const resposta = fala(agente(), texto, true);
      if (fonte && Object.hasOwn(dados.cartas[estado.grupo], fonte)) {
        const f = botao('Ler documento de origem', 'link fonte-resposta', () => abrirFonte(fonte));
        resposta.lastChild.append(f);
      }
      meta.append(el('span', r.correta ? 'selo' : 'selo falha', r.correta ? '✓ Conferida' : 'Revisar · ' + r.desvio), el('span', '', r.ferramentas.map(nomeNo).join(', ') || 'Sem ferramenta'), el('span', '', casas(r.segundos, 3) + ' s'), el('span', '', String(r.tokens ?? '—') + ' tokens'), link('Execução #' + r.execucao, execUrl(r.execucao)));
      box.append(fala('Participante', r.mensagem), resposta, meta);
      corpo.append(box);
    }
    const protocolo = dados.verificacoes[estado.grupo].protocolos.find(p => p.sessao === sessoes[i]);
    if (protocolo) corpo.append(fichaProtocolo(protocolo));
    painel.append(corpo);
  });
}
function arquitetura() {
  const nomes = fluxos().map(w => w.nome.split(' · ')[1]);
  return layout('Workflows', nomes.map((n, i) => [n, i === 4 ? 'Requer Google OAuth2' : 'Publicado no n8n']), (painel, i) => {
    const w = fluxos()[i],
      corpo = el('div', 'corpo');
    painel.append(cabecalho(nomes[i], w.nome.split(' · ')[0] + ' · ' + w.nos.length + ' nós', link('Abrir fluxo no n8n', n8n + '/workflow/' + w.id, 'botao')));
    corpo.append(el('p', '', descricoes[i]), el('span', 'etiqueta', 'Percurso principal'));
    const mapa = el('div', 'diagrama');
    const rotas = [['Documentos', 'Trechos com origem', 'Índice vetorial'], ['Pergunta', 'Data Table', 'Informações'], ['Nome e contato', 'Protocolo', 'Data Table', 'Prazo de retorno'], ['Mensagem', 'Agente com memória', 'Ferramenta', 'Resposta'], ['Pasta do Drive', 'Download', 'Índice vetorial']];
    rotas[i].forEach((s, j) => {
      if (j) {
        const sep = el('span', '', '›');
        sep.setAttribute('aria-hidden', 'true');
        mapa.append(sep);
      }
      mapa.append(el('span', 'etapa', s));
    });
    corpo.append(mapa, el('span', 'etiqueta', 'Conexões no canvas'));
    const ul = el('ul', 'nos');
    for (const [origem, destino, tipo] of w.ligacoes) {
      const off = w.nos.some(n => n.off && [origem, destino].includes(n.nome));
      ul.append(el('li', '', nomeNo(origem) + ' → ' + nomeNo(destino) + (off ? ' · Gmail desativado' : '') + (tipo === 'ai_memory' ? ' · memória' : '')));
    }
    corpo.append(ul);
    const links = el('div', 'flow-actions');
    links.append(link('Abrir JSON exportado', '../' + w.arquivo));
    if (i === 1 || i === 2) links.append(link('Abrir Data Table', dados.tabelas[(lab() ? 'qualifica' : 'clara') + (i === 1 ? '_informacoes' : '_escalonamentos')]));
    corpo.append(links);
    painel.append(corpo);
  });
}
function base() {
  const cartas = dados.cartas[estado.grupo],
    arquivos = Object.keys(cartas);
  return layout('Documentos da base', arquivos.map(f => [tituloDoc(cartas[f]), 'Carta de Serviços']), (painel, i) => painel.append(documento(arquivos[i])));
}
function prova(titulo, texto) {
  const p = el('article', 'cartao prova');
  p.append(el('h2', '', titulo), el('p', '', texto));
  return p;
}
function comparacao(titulo, resumo, ab) {
  const p = prova(titulo, resumo),
    d = el('details');
  d.append(el('summary', '', 'Comparar respostas'));
  for (const k of ['antes', 'depois']) {
    d.append(el('span', 'etiqueta', k), el('p', '', ab[k].resposta), link('Execução #' + ab[k].execucao, execUrl(ab[k].execucao)));
  }
  p.append(d);
  return p;
}
function verificacoes() {
  const grade = el('div', 'provas'),
    e = dados.verificacoes,
    ensaio = e[estado.grupo],
    [a, b] = ensaio.ingestoes;
  const ingestao = prova('Recarga da Carta', a.trechos + ' trechos na primeira ingestão e ' + b.trechos + ' na segunda. O metadado de origem foi comparado com o texto de cada arquivo.');
  const dt = el('details');
  dt.append(el('summary', '', 'Conferir medições e fontes'));
  for (const r of [a, b]) {
    const par = el('p');
    par.append(link('Execução #' + r.execucao, execUrl(r.execucao, 0)), document.createTextNode(' · ' + casas(r.segundos, 3) + ' s · ' + r.trechos + ' trechos'));
    dt.append(par);
  }
  const ul = el('ul', 'nos');
  for (const arquivo of new Set(b.fontes.map(f => f.arquivo))) ul.append(el('li', '', arquivo));
  dt.append(ul);
  ingestao.append(dt);
  grade.append(ingestao);
  const m = prova('Memória e encaminhamento', 'A bateria testa a retomada de nome e cidade, uma nova sessão e a gravação do protocolo com prazo de retorno.');
  ensaio.protocolos.forEach(p => m.append(fichaProtocolo(p)));
  grade.append(m);
  if (lab()) grade.append(comparacao('Correção documental', e.correcao_documental.mensagem, e.correcao_documental), comparacao('Plantão atualizado', 'O horário foi alterado na Data Table e restaurado depois do teste. A versão publicada permaneceu a mesma.', e.mudanca_plantao), comparacao('Descrição da ferramenta', 'A descrição de encaminhamento passou a incluir certificados atrasados.', e.descricao_ferramenta));
  const r = prova('Origem das medições', 'O auxiliar conversa_clara.py enviou a bateria para o Chat Trigger pelo roteador do n8n em memória. O modelo usado nesta rodada foi ' + grupo()[0].provedor + '.');
  const links = el('div', 'flow-actions');
  links.append(link('Abrir resultado em JSON', '../resultados/' + estado.grupo + '.json'), link('Planilha de conferência', '../resultados/conferencia.csv'));
  r.append(links);
  grade.append(r);
  return grade;
}
function render() {
  const total = grupo().length,
    corretas = grupo().filter(r => r.correta).length;
  const tempo = grupo().reduce((s, r) => s + r.segundos, 0) / total;
  $('#escopo').textContent = lab() ? 'Acompanhe como a Lia orienta participantes do Qualifica Cidadania, consulta a Carta de Serviços e encaminha pedidos à secretaria do curso.' : 'Explore o atendimento da CLARA na SETASC fictícia, da consulta institucional ao registro de um pedido de atendimento humano.';
  $('#metricas').replaceChildren(...[[corretas + '/' + total, 'Respostas conferidas'], [String(dados.verificacoes[estado.grupo].ingestoes[1].trechos), 'Trechos na base'], [String(dados.verificacoes[estado.grupo].protocolos.length), 'Protocolo na bateria'], [casas(tempo, 2) + ' s', 'Tempo médio por mensagem']].map(([v, t]) => {
    const bloco = el('div', 'metrica');
    bloco.append(el('strong', '', v), el('span', '', t));
    return bloco;
  }));
  document.querySelectorAll('[data-grupo]').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.grupo === estado.grupo)));
  document.querySelectorAll('[data-aba]').forEach(b => {
    if (b.dataset.aba === estado.aba) b.setAttribute('aria-current', 'page');else b.removeAttribute('aria-current');
  });
  $('#conteudo').replaceChildren({
    conversas,
    fluxos: arquitetura,
    base,
    provas: verificacoes
  }[estado.aba]());
}
document.querySelectorAll('[data-grupo]').forEach(b => b.addEventListener('click', () => {
  estado.grupo = b.dataset.grupo;
  estado.selecao = 0;
  render();
}));
document.querySelectorAll('[data-aba]').forEach(b => b.addEventListener('click', () => {
  estado.aba = b.dataset.aba;
  estado.selecao = estado.aba === 'fluxos' ? 3 : 0;
  render();
}));
$('#fechar').addEventListener('click', () => $('#fonte').close());
render();
