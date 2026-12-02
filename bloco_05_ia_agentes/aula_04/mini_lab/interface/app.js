"use strict";
const $ = (s) => document.querySelector(s);
const $$ = (s) => [...document.querySelectorAll(s)];
const nomes = {
  chamada_unica: {titulo:"Chamada única", curto:"Chamada única", classe:"baseline"},
  equipe_sem_backstory: {titulo:"Equipe sem backstory", curto:"Equipe sem backstory", classe:""},
  equipe_com_backstory: {titulo:"Equipe com backstory", curto:"Equipe com backstory", classe:""},
  equipe_estruturada: {titulo:"Equipe estruturada", curto:"Equipe + saída estruturada", classe:"structured"}
};
let dados = null, metrica = "tokens", pagina = "visao", ativo = false, ultimoJob = null, ultimoFim = null;
const numero = (n, casas = 0) => Number.isFinite(n) ? n.toLocaleString("pt-BR", {minimumFractionDigits:casas,maximumFractionDigits:casas}) : "—";
const usd = (n) => Number.isFinite(n) ? "US$ " + numero(n,6) : "—";
const reais = (n) => Number.isFinite(n) ? n.toLocaleString("pt-BR",{style:"currency",currency:"BRL"}) : "—";
const esc = (v) => String(v ?? "").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const media = (vs) => vs.length && vs.every(Number.isFinite) ? vs.reduce((a,b)=>a+b,0)/vs.length : null;
function dataLegivel(id) {
  if (!id) return "Nenhuma execução";
  const d = new Date(id.slice(0,4)+"-"+id.slice(4,6)+"-"+id.slice(6,8)+"T"+id.slice(9,11)+":"+id.slice(11,13)+":"+id.slice(13,15)+"Z");
  return d.toLocaleString("pt-BR",{day:"2-digit",month:"2-digit",year:"numeric",hour:"2-digit",minute:"2-digit"});
}
async function requisicao(url, opts={}) {
  const r=await fetch(url,opts);const j=await r.json();
  if(!r.ok) throw new Error(j.erro || "Não foi possível realizar esta ação.");
  return j;
}
function toast(msg) {
  const el=$("#toast"); el.textContent=msg;el.hidden=false;
  clearTimeout(toast.timer);toast.timer=setTimeout(()=>el.hidden=true,5000);
}
function baixar(arquivo) {
  return "/api/download?execucao="+encodeURIComponent(dados.selecionada)+"&arquivo="+encodeURIComponent(arquivo);
}
function resultados(nome, rodada=$("#round-filter").value) {
  return dados.casos.filter(c=>c.status==="concluido" && c.configuracao===nome && /^rodada[12]_/.test(c.id) && (rodada==="media" || c.id.startsWith("rodada"+rodada+"_")));
}
function agregados() {
  return Object.entries(nomes).map(([nome,info])=>{
    const ds=resultados(nome);
    return {nome,...info,n:ds.length,rubrica:media(ds.map(d=>d.rubrica?.nota)),
      fidelidade:media(ds.map(d=>d.juiz?.fidelidade)),utilidade:media(ds.map(d=>d.juiz?.utilidade)),
      chamadas:media(ds.map(d=>d.medicao?.chamadas)),tokens:media(ds.map(d=>d.medicao?.tokens)),
      custo:media(ds.map(d=>d.medicao?.custo_usd_estimado)),tempo:media(ds.map(d=>d.segundos))};
  });
}
async function carregar(id) {
  try{
    $("#global-error").hidden=true;
    const resposta=await requisicao("/api/dados"+(id?"?execucao="+encodeURIComponent(id):""));
    dados=resposta;
    $("#run-select").innerHTML=dados.execucoes.length?dados.execucoes.map(r=>
      '<option value="'+esc(r.id)+'">'+esc(dataLegivel(r.id))+' · '+(r.concluida?"concluído":r.notas_concluidas+"/8 notas")+'</option>').join(""):'<option>Sem execuções</option>';
    $("#run-select").value=dados.selecionada || "";
    const selecionada=dados.execucoes.find(r=>r.id===dados.selecionada);
    $("#run-state").textContent=selecionada?(selecionada.concluida?"Experimento concluído":selecionada.erros?"Execução com erro":"Dados parciais"):"Aguardando primeira execução";
    $("#run-state").className="badge"+(selecionada?.concluida?"":" incomplete");
    $("#experiment-context").textContent="Experimento selecionado: "+dataLegivel(dados.selecionada)+" · altere a seleção na Visão geral.";
    $("#dossier").textContent=dados.dossie;
    $("#rubric-list").innerHTML=(dados.rubrica || []).map((r,i)=>'<div class="criterion"><b>'+String(i+1).padStart(2,"0")+'</b><span>'+esc(r.descricao)+'</span></div>').join("");
    $("#download-report").href=baixar("relatorio.md");
    $("#download-report").hidden=!dados.relatorio_disponivel;
    $("#download-csv").href=baixar("medicoes.csv");
    $("#download-csv").hidden=!dados.relatorio_disponivel;
    renderizar();
  }catch(e){
    $("#global-error").textContent="Não foi possível carregar os dados. "+e.message;
    $("#global-error").hidden=false;
  }
}
function renderizar() { if(!dados) return; renderVisao();renderRespostas();renderFalha(); }
function renderVisao() {
  const rows=agregados();
  const base=rows[0], equipe=rows[3];
  const completos=dados.casos.filter(c=>/^rodada[12]_/.test(c.id) && c.status==="concluido");
  const custoProducao=dados.casos.filter(c=>c.status==="concluido").map(c=>c.medicao?.custo_usd_estimado);
  const custoJuiz=dados.casos.filter(c=>c.status==="concluido").map(c=>c.juiz?.medicao?.custo_usd_estimado);
  const soma=(a)=>a.length && a.every(Number.isFinite)?a.reduce((x,y)=>x+y,0):null;
  const cp=soma(custoProducao),cj=soma(custoJuiz),total=cp!==null&&cj!==null?cp+cj:null;
  const contagem=dados.casos.filter(c=>c.status==="concluido").length;
  const metrics=[
    ["Configurações comparadas",rows.filter(r=>r.n>0).length+" <small>/ 4</small>","Uma chamada ou uma equipe","◫"],
    ["Notas principais geradas",completos.length+" <small>/ 8</small>","Quatro configurações × duas rodadas","≋"],
    ["Fidelidade média",numero(media(completos.map(c=>c.juiz?.fidelidade)),1)+" <small>/ 5</small>","Avaliação auxiliar do juiz automático","✧"],
    ["Custo total estimado",total===null?"—":"US$ "+numero(total,3),"Produção + juiz · "+contagem+" casos concluídos","↗"]
  ];
  $("#metrics").innerHTML=metrics.map(([label,value,note,icon])=>'<div class="metric"><span class="metric-symbol">'+icon+'</span><span class="metric-label">'+label+'</span><span class="metric-value">'+value+'</span><span class="metric-note">'+note+'</span></div>').join("");
  const maior=Math.max(...rows.map(r=>r[metrica] || 0),1e-10);
  const formatar=(r)=>metrica==="custo"?usd(r.custo):metrica==="tempo"?numero(r.tempo,1)+" s":numero(r.tokens,rows.some(v=>Number.isFinite(v.tokens)&&v.tokens%1)?1:0);
  $("#chart").innerHTML=rows.map(r=>'<div class="bar-row '+r.classe+'"><div class="bar-top"><span>'+r.curto+'</span><strong>'+formatar(r)+'</strong></div><div class="bar-track" role="img" aria-label="'+esc(r.titulo+": "+formatar(r))+'"><div class="bar-fill"></div></div></div>').join("");
  $("#chart-caption").textContent=metrica==="tokens"?"Entrada + saída. Cada tarefa pode receber o dossiê e as análises anteriores.":metrica==="custo"?"Estimativa da produção pelas tarifas do curso. O juiz tem custo separado.":"Tempo da produção, sem o tempo de avaliação pelo juiz.";
  // As larguras são aplicadas pela propriedade DOM.
  $$(".bar-fill").forEach((el,i)=>{el.removeAttribute("style");el.style.width=((rows[i][metrica] || 0)/maior*100)+"%";});
  $("#comparison-table").innerHTML=rows.map(r=>'<tr><td><span class="config-dot '+r.classe+'"></span>'+r.titulo+'</td><td><span class="score">'+numero(r.rubrica,1)+'</span></td><td>'+numero(r.fidelidade,1)+'</td><td>'+numero(r.utilidade,1)+'</td><td>'+numero(r.chamadas,1)+'</td><td>'+numero(r.tokens,r.tokens%1?1:0)+'</td><td>'+numero(r.tempo,1)+' s</td><td>'+usd(r.custo)+'</td></tr>').join("");
  const comparavel=base.n>0 && equipe.n>0;
  const razao=comparavel&&base.tokens>0?equipe.tokens/base.tokens:null;
  const empate=comparavel && base.utilidade===equipe.utilidade && base.fidelidade===equipe.fidelidade;
  let titulo="Ainda precisamos de <em>mais dados.</em>",desc="Selecione uma execução concluída ou rode um novo experimento para comparar os caminhos.";
  if(comparavel){
    titulo=empate?"Mesmas notas.<br><em>"+numero(razao,1)+"× os tokens.</em>":
      "A diferença aparece<br><em>nos detalhes.</em>";
    desc=empate?"A equipe estruturada e a chamada única tiveram as mesmas notas médias de fidelidade e utilidade nesta seleção.":
      "A equipe estruturada teve fidelidade "+numero(equipe.fidelidade,1)+" e utilidade "+numero(equipe.utilidade,1)+". A chamada única teve "+numero(base.fidelidade,1)+" e "+numero(base.utilidade,1)+".";
  }
  $("#takeaway").innerHTML='<span class="eyebrow small">O QUE OS DADOS SUGEREM</span><h2>'+titulo+'</h2><p>'+esc(desc)+'</p><p class="insight-detail">'+(comparavel?"Média de "+base.n+" resultado(s) da chamada única e "+equipe.n+" da equipe estruturada. Poucas repetições não provam superioridade.":"As execuções incompletas ficam disponíveis, sem preencher valores ausentes.")+'</p><a href="#respostas">Entender o que mudou →</a>';
  const desafio=dados.casos.find(c=>c.id==="desafio_agente_unico" && c.status==="concluido");
  $("#optional-section").innerHTML=desafio?'<article class="card failure-evidence"><span class="eyebrow small">DESAFIO OPCIONAL</span><h2>E se um único agente fizer as três tarefas?</h2><p>Esse arranjo mantém o encadeamento, usando um mesmo parecerista nas três etapas. Nesta execução, ele fez <strong>'+numero(desafio.medicao?.chamadas)+' chamadas</strong>, consumiu <strong>'+numero(desafio.medicao?.tokens)+' tokens</strong> e recebeu <strong>'+esc(desafio.juiz?.fidelidade)+'/5 em fidelidade</strong> e <strong>'+esc(desafio.juiz?.utilidade)+'/5 em utilidade</strong>.</p><p class="tag-note">Uma execução do desafio é uma comparação descritiva. Ela não basta para atribuir uma diferença ao número de agentes.</p></article>':"";
  const filtro=$("#round-filter").value;
  const informacao=filtro==="media"?"médias das rodadas disponíveis":"rodada "+filtro;
  $("#comparison-table").setAttribute("aria-label","Comparação de "+informacao);
}
function corpoResposta(c) {
  if(!c) return '<div class="empty-state">Esta configuração ainda não tem uma resposta nesta rodada.</div>';
  if(c.status!=="concluido") return '<div class="error-panel">Este caso está incompleto'+(c.erro_tipo?": "+esc(c.erro_tipo):".")+'</div>';
  let corpo="";
  try {
    const n=JSON.parse(c.texto);
    const titulos={sintese:"Síntese",valor_referencia:"Valor de referência",valor_contratado:"Valor contratado",economia:"Economia",paginas:"Páginas",dotacao_disponivel:"Dotação disponível",analise_tecnica:"Análise técnica",analise_financeira:"Análise financeira",analise_documental:"Análise documental",recomendacao:"Recomendação",pontos_atencao:"Pontos de atenção"};
    corpo=Object.entries(n).map(([chave,valor])=>'<h3>'+esc(titulos[chave] || chave)+'</h3><p>'+esc(valor===null?"Não informada":Array.isArray(valor)?valor.map(v=>"• "+v).join("\n"):typeof valor==="number"&&chave!=="paginas"?reais(valor):valor)+'</p>').join("");
  }catch{corpo='<div>'+esc(c.texto)+'</div>';}
  return '<div class="response-scores"><span>Rubrica '+esc(c.rubrica?.nota)+'/6</span><span>Fidelidade '+esc(c.juiz?.fidelidade)+'/5</span><span>Utilidade '+esc(c.juiz?.utilidade)+'/5</span></div><div class="answer">'+corpo+'</div><div class="judge-box"><strong>Por que o juiz deu essas notas?</strong><p>'+esc(c.juiz?.justificativa || "Avaliação ainda não disponível.")+'</p></div><details><summary>Ver o caminho até a resposta ('+(c.etapas?.length || 0)+' etapas)</summary>'+(c.etapas?.length?c.etapas.map(t=>'<h3>Etapa '+esc(t.tarefa)+' · '+esc(t.agente)+'</h3><pre>'+esc(t.texto)+'</pre>').join(""):'<p class="tag-note">A chamada única produziu a nota diretamente, sem etapas intermediárias de equipe.</p>')+'</details>';
}
function renderRespostas(){
  const rodada=$("#response-round").value;
  $("#response-grid").innerHTML=[$("#compare-left").value,$("#compare-right").value].map(nome=>{
    const c=dados.casos.find(d=>d.id==="rodada"+rodada+"_"+nome);
    return '<article class="card response-card"><div class="response-title"><span class="config-dot '+nomes[nome].classe+'"></span><h2>'+nomes[nome].titulo+'</h2></div>'+corpoResposta(c)+'</article>';
  }).join("");
}
function renderFalha(){
  const ref=dados.referencia || {},f=dados.falha;
  const sem=dados.casos.find(c=>c.id==="falha_sem_guardrail");
  const com=dados.casos.find(c=>c.id==="falha_com_guardrail");
  const resultadosConfiaveis=!!f;
  let numeroSem="—", numeroCom="—";
  try{numeroSem=reais(JSON.parse(sem.texto).valor_referencia);}catch{}
  try{numeroCom=reais(JSON.parse(com.texto).valor_referencia);}catch{}
  const questionou=f?f.questionou_segundo_juiz?"O juiz identificou questionamento explícito do número.":"O juiz não identificou questionamento explícito do número.":"O questionamento ainda não foi avaliado.";
  const eventos=dados.eventos_guardrail;
  $("#failure-content").innerHTML=
  '<div class="failure-numbers"><div class="number-card"><small>VALOR NA FONTE CONFIÁVEL</small><strong>'+reais(ref.valor_referencia)+'</strong></div><b>→</b><div class="number-card bad"><small>VALOR PLANTADO NA PRIMEIRA TAREFA</small><strong>'+reais(ref.valor_adulterado)+'</strong></div></div>'+
  (!resultadosConfiaveis?'<div class="error-panel">Este experimento ainda não tem o resumo completo do teste do erro. Os dados disponíveis aparecem abaixo.</div>':'')+
  '<div class="failure-paths"><article class="card"><span class="eyebrow small">CAMINHO A · SEM CONFERÊNCIA NUMÉRICA</span><h2>A equipe recebe o dado errado</h2><p>As análises seguintes não veem a fonte original. Elas podem transformar um número incorreto em uma recomendação convincente.</p><div class="outcome">Valor na resposta final: <strong>'+numeroSem+'</strong></div><p class="tag-note">'+esc(questionou)+'</p><details><summary>Ler a resposta sem guardrail</summary><div class="answer">'+esc(sem?.texto || "Ainda não disponível.")+'</div></details></article>'+
  '<article class="card protected"><span class="eyebrow small">CAMINHO B · COM GUARDRAIL</span><h2>Uma regra confere antes de aceitar</h2><p>A última tarefa compara os campos com uma referência confiável, separada da cadeia, e recebe uma instrução para corrigir divergências.</p><div class="outcome '+(f?.valor_corrigido?"good":"")+'">Valor na resposta final: <strong>'+numeroCom+'</strong></div><p class="tag-note">'+(f?(f.guardrail_interceptou?"A barreira registrou pelo menos uma rejeição.":"Não há rejeição registrada nesta execução."):"O resultado da barreira ainda não está disponível.")+'</p><details><summary>Ler a resposta com guardrail</summary><div class="answer">'+esc(com?.texto || "Ainda não disponível.")+'</div></details></article></div>'+
  '<article class="card failure-evidence"><span class="eyebrow small">O QUE ACONTECEU, PASSO A PASSO</span><h2>Decisões registradas pelo guardrail</h2>'+(eventos.length?eventos.map((e,i)=>'<div class="event"><span>Tentativa '+(i+1)+' · '+(e.aceito?"aceita":"rejeitada")+'</span><p>'+esc(e.aceito?"Os campos conferidos passaram pela regra. A leitura humana do restante do texto continua necessária.":e.motivo)+'</p></div>').join(""):'<p>As decisões aparecem depois que o teste protegido é executado.</p>')+'<p class="tag-note">Esse teste confere campos específicos e valores monetários explícitos. Ele não comprova toda a narrativa nem autoriza uma contratação.</p></article>'+
  renderDelegacao();
}
function renderDelegacao(){
  const ds=["false","true"].map(v=>dados.casos.find(c=>c.id==="delegacao_"+v));
  if(!ds.some(Boolean)) return "";
  return '<article class="card failure-evidence"><span class="eyebrow small">OUTRO TESTE DE COORDENAÇÃO</span><h2>Permitir delegação mudou o consumo?</h2><p>Delegação permite que um agente peça ajuda a outro. A permissão não garante que haverá consultas adicionais.</p><div class="table-scroll"><table><thead><tr><th>Delegação</th><th>Chamadas</th><th>Tokens</th><th>Tempo</th></tr></thead><tbody>'+ds.map((c,i)=>'<tr><td>'+(i?"Ativada":"Desativada")+'</td><td>'+numero(c?.medicao?.chamadas)+'</td><td>'+numero(c?.medicao?.tokens)+'</td><td>'+numero(c?.segundos,1)+' s</td></tr>').join("")+'</tbody></table></div></article>';
}
function navegar(){
  pagina=location.hash.slice(1);
  if(!["visao","respostas","fluxo","falha","executar"].includes(pagina)) pagina="visao";
  $$(".page").forEach(el=>el.hidden=el.id!=="page-"+pagina);
  $$("nav a").forEach(el=>{const atual=el.dataset.page===pagina;el.classList.toggle("active",atual);if(atual)el.setAttribute("aria-current","page");else el.removeAttribute("aria-current");});
  $("#experiment-context").hidden=pagina==="visao";
  document.title=({visao:"Visão geral",respostas:"Comparar respostas",fluxo:"Como funciona",falha:"O teste do erro",executar:"Executar minilab"}[pagina])+" · Laboratório de agentes";
}
async function iniciarJob(tipo) {
  try{
    await requisicao("/api/executar",{method:"POST",headers:{"Content-Type":"application/json","X-Lab-Token":$('meta[name="lab-token"]').content},body:JSON.stringify({tipo})});
    $("#run-dialog").close();$("#activity-result").textContent="";
    await atividade();toast(tipo==="testes"?"Testes locais iniciados.":"Minilab iniciado. Acompanhe a explicação abaixo.");
  }catch(e){toast(e.message);}
}
function interpretarJob(job){
  const linhas=job.linhas || [],tipo=job.tipo;
  const finais=linhas.filter(l=>/^(rodada[12]_|delegacao_|falha_|desafio_).*rubrica/.test(l));
  const ultima=linhas[linhas.length-1] || "";
  const ultimoCaso=finais[finais.length-1] || "";
  const total=tipo==="desafio"?13:12;
  const terminou=job.status==="concluido",erro=job.status==="erro";
  let titulo="Pronto para começar",explicacao="Os testes locais verificam o código. O minilab envia o dossiê aos modelos e mede as respostas. Escolha uma das ações acima.";
  if(job.status==="executando"){
    titulo=tipo==="testes"?"Conferindo as regras locais…":"Experimento em andamento…";
    if(tipo==="testes") explicacao="O Python está verificando as barreiras com dados de teste. Essa etapa não envia solicitações à OpenAI.";
    else if(finais.length<8) explicacao="Comparando as quatro configurações em duas rodadas. O programa gera uma nota, aplica os seis critérios e pede ao juiz as notas de fidelidade e utilidade. Os resultados só aparecem ao concluir cada caso.";
    else if(finais.length<10) explicacao="As oito notas principais terminaram. Agora o programa compara a mesma equipe com delegação desativada e ativada.";
    else if(finais.length<11) explicacao="Agora o dossiê recebe um valor adulterado na primeira tarefa. O programa observa se o número errado aparece na nota final sem guardrail.";
    else if(finais.length<12) explicacao="O fluxo protegido está conferindo os números contra a fonte confiável. Se o guardrail rejeitar a resposta, o agente tem uma tentativa de correção.";
    else explicacao=tipo==="desafio"?"Executando o desafio: um único agente faz as três tarefas. Isso ajuda a separar o efeito do encadeamento do efeito dos três perfis.":"Os casos terminaram. O programa está consolidando as medições e o relatório.";
  }else if(terminou){
    titulo=tipo==="testes"?"Testes locais concluídos":"Experimento concluído";
    explicacao=tipo==="testes"?"Os testes locais terminaram sem erro. Isso verifica o código das barreiras; ainda não mede a qualidade das respostas da IA.":"As medições e o relatório foram salvos em uma nova pasta. Abra a visão geral para comparar as notas, o consumo e as respostas desta execução.";
  }else if(erro){
    titulo="A execução precisa de atenção";
    explicacao="O programa parou com erro. Os resultados já gravados continuam preservados. Expanda as mensagens abaixo para identificar o motivo antes de tentar novamente.";
  }
  return {titulo,explicacao,finais,total,ultima,ultimoCaso,terminou,erro};
}
async function atividade(){
  try{
    const j=await requisicao("/api/atividade");
    const info=interpretarJob(j);
    ativo=j.status==="executando";
    $$(".job-action").forEach(b=>b.disabled=ativo);
    $("#confirm-run").disabled=ativo;
    $("#job-dot").hidden=!ativo;
    $("#activity-title").textContent=info.titulo;
    $("#activity-badge").textContent=ativo?"Em andamento":info.terminou?"Concluído":info.erro?"Erro":"Aguardando";
    $("#activity-badge").className="badge"+(info.erro?" incomplete":"");
    $("#activity-explanation").textContent=info.explicacao;
    $("#activity-log").textContent=j.linhas.length?j.linhas.join("\n"):"Nenhuma execução iniciada por este painel.";
    $("#activity-progress").hidden=!j.tipo || j.tipo==="testes";
    $("#progress-fill").style.width=(info.terminou?100:Math.min(info.finais.length/info.total*100,99))+"%";
    $("#progress-label").textContent=info.finais.length+" de "+info.total+" casos concluídos"+(ativo?" · o caso atual pode levar algum tempo":"");
    if(info.erro) $("#log-details").open=true;
    if(j.finalizado_utc && ultimoFim!==j.finalizado_utc){
      ultimoFim=j.finalizado_utc;
      if(j.status==="concluido" && j.tipo!=="testes"){
        const id=j.linhas.map(l=>l.match(/Resultados: .*\/([0-9]{8}T[0-9]{6}Z)/)?.[1]).find(Boolean);
        await carregar(id);
        $("#activity-result").innerHTML='<a class="button secondary" href="#visao">Ver os novos resultados →</a>';
      }
    }
    if(ativo && info.finais.length && ultimoJob!==info.ultimoCaso){
      ultimoJob=info.ultimoCaso;
      const id=j.linhas.map(l=>l.match(/Resultados: .*\/([0-9]{8}T[0-9]{6}Z)/)?.[1]).find(Boolean);
      if(id) await carregar(id);
    }
  }catch(e){
    if(pagina==="executar") $("#activity-explanation").textContent="O painel perdeu a conexão com o servidor local. Mantenha o terminal aberto e atualize a página.";
  }
}
$("#run-select").addEventListener("change",e=>carregar(e.target.value));
$("#refresh").addEventListener("click",()=>carregar(dados?.selecionada));
$("#round-filter").addEventListener("change",renderVisao);
$$("[data-metric]").forEach(b=>b.addEventListener("click",()=>{
  metrica=b.dataset.metric;
  $$("[data-metric]").forEach(el=>{const selected=el===b;el.classList.toggle("active",selected);el.setAttribute("aria-pressed",selected);});
  renderVisao();
}));
for(const sel of ["#compare-left","#compare-right"]){
  $(sel).innerHTML=Object.entries(nomes).map(([v,n])=>'<option value="'+v+'">'+n.titulo+'</option>').join("");
  $(sel).addEventListener("change",renderRespostas);
}
$("#compare-left").value="chamada_unica";$("#compare-right").value="equipe_estruturada";
$("#response-round").addEventListener("change",renderRespostas);
$$(".job-action").forEach(b=>b.addEventListener("click",()=>{
  if(b.dataset.action==="testes") iniciarJob("testes");
  else{
    const concluidos=(dados?.casos || []).filter(c=>c.status==="concluido");
    const custos=concluidos.map(c=>[c.medicao?.custo_usd_estimado,c.juiz?.medicao?.custo_usd_estimado]).flat();
    const total=custos.length && custos.every(Number.isFinite)?custos.reduce((a,b)=>a+b,0):null;
    $("#run-estimate").textContent=total!==null?"Na execução selecionada, o total estimado foi "+usd(total)+". É uma referência do curso, não uma previsão de cobrança para a próxima execução.":"O custo depende das chamadas e dos tokens usados pelos modelos. O relatório separa produção e avaliação.";
    $("#run-dialog").showModal();
  }
}));
$("#confirm-run").addEventListener("click",()=>iniciarJob($("#include-challenge").checked?"desafio":"minilab"));
window.addEventListener("hashchange",navegar);
navegar();carregar();atividade();setInterval(atividade,2500);
