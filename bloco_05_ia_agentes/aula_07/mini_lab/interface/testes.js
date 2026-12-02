'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const app = require('./app.js');
const sandbox = { window: {} };
vm.runInNewContext(fs.readFileSync(path.join(__dirname, 'dados.js'), 'utf8'), sandbox);
const dados = JSON.parse(JSON.stringify(sandbox.window.AULA07_DADOS));
const state = () => ({ rodada: app.inicial(dados), exemplo: 1, bloco: 0, passo: 0, config: 'B', turno: 1, etapa: 0, metrica: 'acertos' });

test('a abertura prefere uma rodada OpenAI concluída, não uma tentativa incompleta', () => {
  const escolhido = dados.rodadas.find(r => r.id === app.inicial(dados));
  assert.equal(escolhido.manifesto.modo, 'openai');
  assert.equal(escolhido.manifesto.status, 'concluido');
  assert.equal(app.inicial({ rodadas: [{ id: 'pendente', manifesto: { modo: 'openai', status: 'pendente' } },
    { id: 'local', manifesto: { modo: 'local', status: 'concluido_local' } }] }), 'local');
});

test('todas as telas renderizam em todas as rodadas, inclusive a tentativa sem resultados', () => {
  for (const rodada of dados.rodadas) {
    for (const [rota] of app.ROTAS) {
      const html = app.renderView(rota, dados, { ...state(), rodada: rodada.id });
      assert.ok(html.length > 100, `${rota} / ${rodada.id}`);
      assert.ok(!html.includes('NaN'), `${rota} contém NaN`);
      assert.ok(!html.includes('undefined'), `${rota} contém undefined`);
    }
  }
});

test('os quatro exemplos exibem o código original e seus marcadores existem', () => {
  for (let n = 1; n <= 4; n++) {
    const fonte = dados.exemplos[n];
    assert.equal(fonte.codigo, fs.readFileSync(path.join(__dirname, '../../exemplos_referencia', fonte.nome), 'utf8'));
    for (const [i, bloco] of app.EXEMPLOS[n].blocos.entries()) {
      assert.ok(fonte.codigo.includes(bloco[0]), `Marcador ausente no exemplo ${n}: ${bloco[0]}`);
      const html = app.renderView('exemplos', dados, { ...state(), exemplo: n, bloco: i });
      assert.ok(html.includes('id="linha-foco"'));
      assert.ok(html.includes(app.e(bloco[2])));
    }
  }
});

test('todos os turnos e estratégias mostram a resposta registrada e o gabarito correto', () => {
  const s = state(), r = dados.rodadas.find(r => r.id === s.rodada);
  for (const c of r.configuracoes) {
    for (const t of c.turnos) {
      const html = app.renderView('conversa', dados, { ...s, config: c.codigo, turno: t.n });
      assert.ok(html.includes(app.e(t.resposta)));
      assert.ok(html.includes(app.e(dados.roteiro.turnos[t.n - 1].texto)));
      if (t.verificacao) assert.ok(html.includes('Não foi enviado ao agente.'));
    }
  }
});

test('comparação usa os totais e a virada do JSON, sem arredondar um custo ausente para zero', () => {
  const s = state(), r = dados.rodadas.find(r => r.id === s.rodada);
  const html = app.renderView('comparacao', dados, s);
  for (const c of r.configuracoes) assert.ok(html.includes(app.usd(c.totais.usd_estimado)));
  assert.ok(html.includes('T' + r.virada.turno_acumulado_estimado));
  assert.ok(html.includes('T' + r.virada.turno_marginal_estimado));
  assert.equal(app.usd(null), 'Não medido');
  assert.equal(app.numero(null), 'Não medido');
});

test('ausência de memória na rodada real é distinta das memórias de teste locais', () => {
  const real = dados.rodadas.find(r => app.completa(r) && r.manifesto.modo === 'openai');
  const local = dados.rodadas.find(r => app.completa(r) && r.manifesto.modo === 'local');
  assert.ok(app.renderView('privacidade', dados, { ...state(), rodada: real.id }).includes('Nenhuma memória de usuário foi extraída'));
  assert.ok(app.renderView('privacidade', dados, { ...state(), rodada: local.id }).includes('Excede a finalidade'));
  for (let etapa = 0; etapa <= 4; etapa++) {
    const html = app.renderView('privacidade', dados, { ...state(), etapa });
    if (etapa === 3) assert.ok(html.includes(app.e(real.inspecao.pergunta_pos_exclusao.resposta)));
  }
});

test('vazamento e expurgo mostram evidências dos arquivos selecionados', () => {
  const s = state(), r = dados.rodadas.find(r => r.id === s.rodada);
  const html = app.renderView('falhas', dados, s);
  for (const c of r.vazamento.casos) assert.ok(html.includes(app.e(c.resposta_ao_segundo_cidadao)));
  for (const tabela of ['agno_sessions', 'agno_runs', 'agno_memories']) assert.ok(html.includes(tabela));
  assert.equal(app.totalMarcadores(r.expurgo.antigo_depois), 0);
});

test('conteúdo dos resultados não injeta HTML na interface', () => {
  const copia = structuredClone(dados), s = state();
  const r = copia.rodadas.find(r => r.id === s.rodada);
  r.configuracoes.find(c => c.codigo === 'B').turnos[0].resposta = '<img src=x onerror="alert(1)"><script>alert(2)</script>';
  const html = app.renderView('conversa', copia, s);
  assert.ok(!html.includes('<img src=x'));
  assert.ok(html.includes('&lt;script&gt;'));
});

test('navegação e controles alteram as telas e a execução em análise', async () => {
  class Elemento {
    constructor() { this.innerHTML = ''; this.textContent = ''; this.value = ''; this.listeners = {}; }
    addEventListener(nome, fn) { this.listeners[nome] = fn; }
    querySelector() { return null; }
    focus() {}
  }
  const els = Object.fromEntries(['conteudo', 'rodada', 'navegacao', 'atualizacao', 'metrica', 'configuracao', 'turno-range'].map(id => [id, new Elemento()]));
  const contexto = { AULA07_DADOS: dados, location: { hash: '#inicio' }, navigator: {},
    document: { getElementById: id => els[id], title: '' }, scrollTo() {}, addEventListener(nome, fn) { this[nome] = fn; } };
  vm.runInNewContext(fs.readFileSync(path.join(__dirname, 'app.js'), 'utf8'), contexto);
  const click = async (action, id) => els.conteudo.listeners.click({ target: { closest: () => ({ dataset: { action, id: String(id) }, disabled: false }) } });
  contexto.location.hash = '#exemplos'; contexto.hashchange();
  await click('exemplo', 4);
  assert.ok(els.conteudo.innerHTML.includes('EXEMPLO 04'));
  await click('bloco', 2);
  assert.ok(els.conteudo.innerHTML.includes('3. Deixar o histórico crescer'));
  contexto.location.hash = '#conversa'; contexto.hashchange();
  await click('turno', 9);
  assert.ok(els.conteudo.innerHTML.includes('T9 de 14'));
  const local = dados.rodadas.find(r => app.completa(r) && r.manifesto.modo === 'local');
  els.rodada.value = local.id; els.rodada.listeners.change();
  assert.ok(els.conteudo.innerHTML.includes('RESPOSTA DETERMINÍSTICA'));
  contexto.location.hash = '#privacidade'; contexto.hashchange();
  await click('etapa', 3);
  assert.ok(els.conteudo.innerHTML.includes('RESPOSTA APÓS EXCLUIR'));
});
