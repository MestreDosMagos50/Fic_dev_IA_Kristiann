'use strict';
const $ = seletor => document.querySelector(seletor);
const dados = window.AULA15;
const texto = valor => String(valor).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const cidade = nome => nome.replace(/^Unidade Regional de /, '');
const formatarTempo = ms => (ms/1000).toLocaleString('pt-BR',{minimumFractionDigits:2,maximumFractionDigits:2}) + ' s';
const editor = 'http://localhost:5685';
let etapa = 'inicial';

function atualizar() {
  const fechamento = dados.fechamentos[etapa];
  const {conferencia, unidades, pendencias} = fechamento;
  const entregas = unidades.filter(u => u.registros_lidos > 0).length;
  const metricas = [
    ['Registros lidos', conferencia.lidos, fechamento.dias_uteis+' dias úteis'],
    ['Registros válidos', conferencia.validos, 'Incluídos no fechamento'],
    ['Descartados', conferencia.descartados, 'Linhas com inconsistência'],
    ['Servidores sinalizados', fechamento.sinalizados.length, '3 ou mais faltas']
  ];
  $('#indicadores').innerHTML = metricas.map(([rotulo,n,detalhe]) =>
    `<div class="kpi"><span>${rotulo}</span><strong>${n}</strong><small>${detalhe}</small></div>`).join('');
  $('#entregas').textContent = entregas + ' de ' + unidades.length + ' recebidas';
  $('#unidades').innerHTML = unidades.map((u,i) => {
    const [classe,status] = !u.registros_lidos ? ['falta','Aguardando'] :
      u.registros_descartados ? ['alerta','Com ressalvas'] : ['ok','Recebida'];
    return `<tr><td><button class="unidade" data-unidade="${i}">${texto(cidade(u.unidade))}</button></td><td><span class="selo ${classe}">${status}</span></td><td class="num">${u.registros_validos}</td><td class="num">${u.faltas_injustificadas}</td></tr>`;
  }).join('');
  const abertas = pendencias.filter(p => p.situacao === 'aberta').length;
  $('#n-abertas').textContent = abertas+' abertas de '+pendencias.length;
  $('#pendencias').innerHTML = pendencias.map(p =>
    `<li><small>${texto(cidade(p.unidade))} · ${p.linha?'Linha '+p.linha:'Entrega mensal'} · ${texto(p.situacao)}</small><span>${texto(p.motivo)}</span></li>`).join('');
  $('#resumo').textContent = fechamento.resumo;
  $('#relatorio').href = '../resultados/relatorio-'+etapa+'.md';
  document.querySelectorAll('[data-etapa]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.etapa===etapa)));
}

function abrirUnidade(indice) {
  const fechamento = dados.fechamentos[etapa];
  const u = fechamento.unidades[indice];
  const l = fechamento.lembretes.find(l => l.assunto.endsWith(u.unidade));
  const sinalizados = fechamento.sinalizados.filter(s=>s.unidade===u.unidade);
  $('#det-titulo').textContent = cidade(u.unidade);
  $('#det-corpo').innerHTML = `<p>${texto(u.arquivos || 'Planilha aguardada no primeiro fechamento.')}</p>
    <p><b>${u.registros_lidos}</b> linhas lidas · <b>${u.registros_validos}</b> válidas · <b>${u.registros_descartados}</b> descartadas</p>
    <h3>Servidores sinalizados</h3>${sinalizados.length ? '<ul>'+sinalizados.map(s=>`<li>${texto(s.nome)} · ${s.faltas} faltas</li>`).join('')+'</ul>' : '<p>Nenhum servidor sinalizado nesta etapa.</p>'}
    <h3>Lembrete semanal</h3>${l ? `<p>Rascunho para ${texto(l.para)}</p><pre>${texto(l.corpo)}</pre>` : '<p>A unidade está sem pendências abertas para cobrança.</p>'}`;
  $('#detalhe').showModal();
}

function mostrarProvas() {
  const maximo=Math.max(...dados.rodadas.map(r=>r.historico));
  $('#grafico').innerHTML=dados.rodadas.map(r=>`<div class="barra ${r.operacao}" style="height:${100*r.historico/maximo}%">${r.historico}</div>`).join('');
  $('#rodadas').innerHTML=dados.rodadas.map(r=>`<tr><td><a href="${editor}/workflow/aula15Mensal0001/executions/${r.execucao}">Rodada ${r.rodada}</a></td><td>${texto(r.operacao)}</td><td class="num">${r.historico}</td><td class="num">${r.pendencias}</td><td class="num">${r.resolvidas}</td><td class="num">${formatarTempo(r.duracao_ms)}</td></tr>`).join('');
  const fluxos=[
    ['aula15Mensal0001','Dia 3 · 7h','Consolidação mensal','Lê CSV e Excel, confere as faltas e grava o histórico, as pendências e o relatório.'],
    ['aula15Semanal002','Segunda-feira · 8h','Lembrete semanal','Agrupa as pendências abertas e prepara uma mensagem para cada unidade responsável.'],
    ['aula15Backup0003','Diariamente · 23h','Backup dos fluxos','Consulta a API do n8n e grava os fluxos em um arquivo JSON por dia.']
  ];
  $('#lista-fluxos').innerHTML=fluxos.map(([id,hora,nome,detalhe])=>`<article class="cartao"><small>${hora}</small><h3>${nome}</h3><p>${detalhe}</p><a href="${editor}/workflow/${id}" aria-label="Abrir ${nome} no editor do n8n">Abrir no editor</a></article>`).join('');
  const a=dados.agenda;
  const exec=new Date(a.inicio).toLocaleString('pt-BR',{timeZone:'America/Cuiaba'});
  $('#agenda').innerHTML=`<p>O lembrete disparou em ${texto(exec)}. A regra semanal foi restaurada depois do teste. <a href="${editor}/workflow/aula15Semanal002/executions/${a.execucao_agendada}">Ver execução #${a.execucao_agendada}</a></p>
    <p>Durante o teste, a API exportou <b>${a.backups[0].quantidade} fluxos</b>. Com o filtro de publicados desligado explicitamente, exportou <b>${a.backups[1].quantidade} rascunhos</b>. <a href="../resultados/backup-completo.json">Ver backup completo</a></p>`;
}
function navegar() {
  const abas=['fechamento','reprocessamento','fluxos'];
  const alvo=abas.includes(location.hash.slice(1))?location.hash.slice(1):abas[0];
  document.querySelectorAll('.aba').forEach(s=>s.hidden=s.id!==alvo);
  document.querySelectorAll('nav a').forEach(a=>{
    if(a.hash==='#'+alvo) a.setAttribute('aria-current','page'); else a.removeAttribute('aria-current');
  });
}
document.querySelector('.alternar').addEventListener('click', e=>{
  const botao=e.target.closest('[data-etapa]');
  if(botao){etapa=botao.dataset.etapa;atualizar();}
});
$('#unidades').addEventListener('click',e=>{
  const botao=e.target.closest('[data-unidade]');
  if(botao) abrirUnidade(Number(botao.dataset.unidade));
});
$('#fechar').addEventListener('click',()=>$('#detalhe').close());
window.addEventListener('hashchange',navegar);
atualizar();mostrarProvas();navegar();
