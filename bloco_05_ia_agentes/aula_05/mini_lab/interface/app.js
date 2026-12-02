"use strict";
(() => {
  const M=window.LabModelo, $=s=>document.querySelector(s), $$=s=>[...document.querySelectorAll(s)], esc=M.escapar;
  const st={dados:window.LAB_INICIAL || {casos:[],pedidos:[],exemplos:[],execucoes:[]},online:false,token:"",tela:"inicio",caso:"M4",registro:null,etapa:0,ocupado:false,ultimaAcao:null,toastTimer:null,armazenamento:true};
  let previas=[];
  try {const salvos=JSON.parse(localStorage.getItem("aula05-previas") || "[]");previas=Array.isArray(salvos)?salvos.filter(r=>r?.previa&&r.estado):[];} catch {st.armazenamento=false;}
  const listaPedidos=()=>[...(st.online?(st.dados.pedidos || []):[]),...previas];
  const casoAtual=()=>st.dados.casos.find(c=>c.id===st.caso);
  const cenario=id=>M.cenarios[id] || {titulo:"Pedido de exemplo",resumo:"Acompanhe o pedido e confira a resposta."};
  const origem=r=>r.estado.motor==="openai"?"Resposta preparada com ajuda de IA":r.previa?"Resposta de exemplo · demonstração neste navegador":"Resposta de exemplo · demonstração no computador";

  function toast(texto){$("#toast").textContent=texto;$("#toast").hidden=false;clearTimeout(st.toastTimer);st.toastTimer=setTimeout(()=>$("#toast").hidden=true,6500);}
  function salvarPrevia(r){previas=[r,...previas.filter(p=>p.estado.id!==r.estado.id)];try{localStorage.setItem("aula05-previas",JSON.stringify(previas));}catch{st.armazenamento=false;}}
  function limparErro(){$("#mensagem-erro").hidden=true;$("#erro-orientacao").hidden=true;}
  function mostrarErro(texto){$("#erro-explicacao").textContent=texto;$("#mensagem-erro").hidden=false;}
  function nomeErro(linhas){const texto=linhas.join(" ");if(/Authentication|401/i.test(texto))return "A IA não aceitou a chave configurada. Você pode continuar pelo exemplo gratuito ou conferir a chave do projeto.";if(/RateLimit|429|quota/i.test(texto))return "A conta da IA informou um limite de uso ou de créditos. O exemplo gratuito continua disponível.";if(/Connection|connect|DNS|resolution/i.test(texto))return "Não conseguimos falar com a IA. Confira a conexão com a internet ou continue pelo exemplo gratuito.";return "O atendimento não pôde ser concluído. Você pode tentar novamente ou voltar ao exemplo gratuito. Seus pedidos anteriores continuam guardados.";}
  function mostrar(nome,atualizarEndereco=true){
    const aliases={fluxo:"inicio",desafio:"aula",delegacoes:"aula",exemplos:"aula"};nome=aliases[nome] || nome;
    if(!["inicio","escolher","acompanhar","resposta","historico","aula"].includes(nome))nome="inicio";
    if(nome==="resposta"&&!st.registro)nome="historico";
    if(nome==="acompanhar"&&!st.ocupado&&!st.registro)nome="escolher";
    st.tela=nome;$$('[data-screen]').forEach(el=>el.hidden=el.dataset.screen!==nome);
    const etapa=({escolher:1,acompanhar:2,resposta:3})[nome] || 0;
    $("#progresso").hidden=!etapa;
    $$('[data-progresso]').forEach(el=>{const n=Number(el.dataset.progresso);el.classList.toggle("atual",n===etapa);el.classList.toggle("feito",n<etapa);if(n===etapa)el.setAttribute("aria-current","step");else el.removeAttribute("aria-current");});
    $$('[data-nav]').forEach(el=>{const ativo=el.dataset.nav===(etapa?"inicio":nome);el.classList.toggle("ativo",ativo);if(ativo)el.setAttribute("aria-current","page");else el.removeAttribute("aria-current");});
    if(nome==="historico")renderHistorico();
    if(nome==="acompanhar"){$("#espera").hidden=!st.ocupado;$("#explicacao-atendimento").hidden=st.ocupado || !st.registro;if(!st.ocupado&&st.registro)renderEtapa();}
    if(nome==="resposta")renderResposta();
    if(atualizarEndereco&&location.hash!=="#"+nome)location.hash=nome;
    $("#conteudo").focus?.({preventScroll:true});
    window.scrollTo?.({top:0,behavior:"instant"});
  }
  function escolher(id){st.caso=id;const caso=casoAtual();$("#resumo-pedido").textContent=cenario(id).resumo;$("#pedido-completo").textContent=caso?.texto || "Este exemplo não está disponível nos dados do projeto.";$$('[data-caso]').forEach(b=>{const ativo=b.dataset.caso===id;b.classList.toggle("escolhido",ativo);b.setAttribute("aria-pressed",String(ativo));const indicador=b.querySelector?.(".escolha-indicador");if(indicador)indicador.textContent=ativo?"Selecionado ✓":"Escolher este exemplo";});}
  function preparar(){if(st.ocupado)return toast("Aguarde o atendimento em andamento terminar.");limparErro();$("#usar-ia").checked=false;$("#opcoes-ia").open=false;escolher("M4");atualizarModo();mostrar("escolher");}
  function atualizarModo(){
    const real=$("#usar-ia").checked;
    $("#usar-ia").disabled=!st.online || st.ocupado;
    $("#modo-atual").textContent=real?"Atendimento com IA real":"Demonstração gratuita";
    $("#iniciar-atendimento").textContent=real?"Iniciar atendimento com IA →":"Iniciar este exemplo →";
    $("#nota-inicio").textContent=real?"Usa a IA configurada no projeto e pode consumir créditos.":"Demonstração gratuita. Nenhuma chamada à IA.";
    const verificada=st.dados.api_verificada?.modelo_confirmado;
    $("#nota-ia").textContent=!st.online?"Para usar a IA real, abra o painel pelo endereço http://127.0.0.1:8765. A demonstração gratuita funciona aqui mesmo.":verificada?"A conexão com a IA foi confirmada no último teste. Esta opção pode consumir créditos da sua conta.":"A IA usa a chave já configurada no projeto. Esta opção pode consumir créditos da sua conta.";
  }
  function bloquear(valor){st.ocupado=valor;["#iniciar-atendimento","#aprovar","#mostrar-ajuste","#enviar-ajuste","#comparar-modelo","#comparar-gerentes"].forEach(s=>$(s).disabled=valor);atualizarModo();}

  function renderEtapa(){
    if(!st.registro)return;
    const passos=M.roteiro(st.registro);st.etapa=Math.max(0,Math.min(st.etapa,passos.length-1));const atual=passos[st.etapa];
    $("#lista-etapas").innerHTML=passos.map((p,i)=>`<li><button type="button" data-etapa="${i}" class="${i===st.etapa?"atual":i<st.etapa?"feito":""}" ${i===st.etapa?'aria-current="step"':""}><span>${i<st.etapa?"✓":i+1}</span>${esc(p.titulo)}</button></li>`).join("");
    $("#etapa-contagem").textContent=`EXPLICAÇÃO ${st.etapa+1} DE ${passos.length}`;
    $("#etapa-icone").textContent=atual.icone;$("#etapa-titulo").textContent=atual.titulo;$("#etapa-texto").textContent=atual.texto;$("#etapa-exemplo").textContent=atual.exemplo;
    $("#etapa-anterior").disabled=st.etapa===0;$("#etapa-proxima").textContent=st.etapa===passos.length-1?"Ler a resposta →":"Próxima explicação →";
  }
  function textoParecer(p){return (p.feedback || "Aprovado sem observações adicionais.").replace(/^(ajustar|aprovada):\s*/i,"");}
  function renderResposta(){
    const r=st.registro;if(!r)return;const e=r.estado,pendente=r.pendente,restrito=e.ramo==="restrita";
    $("#resposta-titulo").textContent=pendente?"Agora é a sua vez de conferir.":restrito?"Você concluiu este atendimento.":"A resposta está preparada.";
    $("#resposta-instrucao").textContent=pendente?"O documento tem uma restrição de acesso. Por isso, o atendimento parou para você ler e aprovar a resposta.":restrito?"Sua aprovação ficou registrada. Você pode consultar a resposta e as alterações sempre que precisar.":"Este tipo de pedido não exige a etapa de aprovação do exercício. A equipe responsável ainda precisa preparar a cópia do documento.";
    $("#resposta-versao").textContent=`RESPOSTA PREPARADA · VERSÃO ${(e.revisoes || 0)+1}`;
    $("#resposta-assunto").textContent=cenario(e.caso_id).titulo;$("#resposta-status").textContent=M.status(e.status);$("#resposta-texto").textContent=e.resposta;
    $("#origem-resposta").textContent=origem(r);$("#pedido-numero").textContent=`Número de acompanhamento: ${e.protocolo}`;
    $("#decisao").hidden=!pendente;$("#form-ajuste").hidden=true;$("#erro-orientacao").hidden=true;
    $("#aviso-revisao").hidden=!pendente || !e.revisoes;
    $("#aviso-revisao").textContent=e.motor==="openai"?"A equipe preparou uma nova versão com sua orientação. Leia novamente antes de aprovar.":"Criamos uma nova versão de exemplo com sua orientação. Confira o complemento ao final do texto.";
    $("#sucesso").hidden=pendente;$("#sucesso-titulo").textContent=restrito?"Resposta aprovada por você":"O pedido seguiu pelo caminho adequado";
    $("#sucesso-texto").textContent=restrito?"Sua decisão e o histórico foram guardados. Nenhuma mensagem foi enviada.":e.ramo==="tarja"?"A resposta explica que os dados de outras pessoas precisam ser protegidos.":"A resposta encaminha o pedido de uma cópia pública do documento.";
    $("#o-que-aprendeu").hidden=pendente;
    $("#aprendizado-titulo").textContent=restrito?"O pedido escolheu o caminho. Você tomou a decisão final.":"Pedidos diferentes precisam de cuidados diferentes.";
    $("#aprendizado-texto").textContent=restrito?"O sistema organizou o trabalho e preparou uma resposta. Como havia uma restrição, uma pessoa precisou conferir. Pedir uma alteração fez o atendimento voltar à preparação da resposta.":e.ramo==="tarja"?"O sistema identificou que havia dados pessoais e encaminhou a resposta para proteção desses dados. Ele não seguiu o mesmo caminho de um documento totalmente público.":"Como o pedido tratava de uma versão pública, ele pôde seguir por um caminho mais simples. O atendimento não precisou parar para a aprovação deste exercício.";
    const pareceres=e.pareceres || [];
    $("#alteracoes-titulo").textContent=pareceres.length?`Ver o histórico deste atendimento (${pareceres.length} ${pareceres.length===1?"decisão":"decisões"})`:"Ver o histórico deste atendimento";
    $("#historico-alteracoes").innerHTML=pareceres.length?pareceres.map((p,i)=>`<article class="parecer"><strong>${i+1}. ${p.outcome==="aprovada"?"Você aprovou a resposta":"Você pediu uma alteração"}</strong><p>${esc(textoParecer(p))}</p><small>${esc(p.timestamp)}</small></article>`).join(""):'<p>Ainda não há decisões suas registradas neste pedido.</p>';
    $("#registro-local").textContent=r.previa?(st.armazenamento?"Esta demonstração está guardada apenas neste navegador.":"O navegador não permitiu guardar a demonstração. O resultado está disponível enquanto esta página permanecer aberta."):r.sqlite_conferido?"O estado deste atendimento foi lido e conferido no banco SQLite do projeto.":"Consulte o registro para conferir como os dados foram guardados.";
    $("#registro-consumo").textContent=`Chamadas HTTP registradas neste atendimento: ${r.chamadas_http || 0}.`;
    $("#registro-tecnico").textContent=JSON.stringify(r,null,2);
  }
  function renderHistorico(){
    const pedidos=listaPedidos();
    $("#historico-lista").innerHTML=pedidos.length?pedidos.map(r=>`<article class="atendimento"><div><span class="selo">${esc(M.status(r.estado.status))}</span><h2>${esc(cenario(r.estado.caso_id).titulo)}</h2><p>${esc(origem(r))} · ${esc(r.estado.protocolo)}</p></div><button type="button" class="botao secundario" data-abrir="${esc(r.estado.id)}">${r.pendente?"Continuar a revisão →":"Ler a resposta →"}</button></article>`).join(""):'<div class="vazio"><h2>Seu primeiro atendimento ainda vai começar.</h2><p>Clique abaixo. Já deixamos um exemplo preparado para você.</p></div>';
  }
  function renderAula(){
    const regra=st.dados.desafio_regra;$("#regra-acertos").textContent=regra?`${regra.acertos_regra} de ${regra.casos.length}`:"Ainda não medido";$("#regra-chamadas").textContent=regra?regra.chamadas_regra:"—";
    const c=st.dados.desafio_modelo;
    $("#comparacao-resultado").innerHTML=c?`<p class="ajuda">${c.comparacao_concluida?"A comparação foi concluída com os mesmos pedidos.":"A comparação não foi concluída. Consulte o diagnóstico da ação antes de interpretar os resultados."}</p><div class="comparacao-rodada"><table><thead><tr><th>Pedido</th><th>Com regras</th><th>Com IA</th><th>Consultas economizadas</th></tr></thead><tbody>${c.casos.map(x=>`<tr><td>${esc(cenario(x.id).titulo)}</td><td>${esc(M.nomes[x.regra.categoria])}</td><td>${esc(x.modelo?.categoria?M.nomes[x.modelo.categoria]:"Não medido")}</td><td>${x.economia_medida==null?"Ainda não medido":esc(x.economia_medida)}</td></tr>`).join("")}</tbody></table></div>`:"<p class=\"ajuda\">A comparação com IA ainda não foi executada.</p>";
    const hierarquias=(st.dados.execucoes || []).flatMap(x=>x.hierarquias || []);
    $("#coordenadores-resultado").innerHTML=["automatico","definido"].map(tipo=>{const real=hierarquias.find(x=>x.tipo===tipo);if(!real)return `<p class="ajuda">${tipo==="automatico"?"Coordenador criado pelo programa":"Coordenador com instruções específicas"}: ainda sem execução concluída.</p>`;return `<h3>${tipo==="automatico"?"Coordenador criado pelo programa":"Coordenador com instruções específicas"}</h3><p class="ajuda">${esc(real.medicao?.chamadas_http ?? "—")} chamadas HTTP registradas.</p><div class="comparacao-rodada"><table><thead><tr><th>Pedido</th><th>Especialistas consultados</th></tr></thead><tbody>${st.dados.casos.map(c=>{const nomes=[...new Set((real.eventos || []).filter(e=>e.tarefa===c.id&&!e.falha).map(e=>e.colega).filter(Boolean))];return `<tr><td>${esc(cenario(c.id).titulo)} <small>(${esc(c.id)})</small></td><td>${nomes.map(esc).join("<br>") || "Nenhum registrado"}</td></tr>`;}).join("")}</tbody></table></div>`;}).join("");
    $("#exemplos-lista").innerHTML=(st.dados.exemplos || []).map((e,i)=>`<details class="codigo-original"><summary>${i+1}. ${esc(e.titulo)} <small>· ${esc(e.arquivo)}</small></summary><p>${esc(e.explicacao)}</p><pre><code>${esc(e.codigo)}</code></pre></details>`).join("");
  }
  async function json(url,opcoes={}){const resposta=await fetch(url,{...opcoes,signal:AbortSignal.timeout(8000)});const dados=await resposta.json();if(!resposta.ok)throw new Error(dados.erro || "Não foi possível concluir esta ação.");return dados;}
  async function atualizar(){if(st.online){st.dados=await json("/api/dados");if(st.registro&&!st.registro.previa)st.registro=st.dados.pedidos.find(p=>p.estado.id===st.registro.estado.id)||st.registro;}atualizarModo();renderAula();renderHistorico();if(st.tela==="resposta")renderResposta();}
  async function concluirJob(job){
    bloquear(false);$("#atividade-status").textContent=job.status==="erro"?"A ação não foi concluída.":"A ação foi concluída.";
    if(job.status!=="concluido"){
      if(st.ultimaAcao?.acao==="novo")mostrar("escolher");
      if(st.ultimaAcao?.acao==="parecer")mostrar("resposta");
      mostrarErro(nomeErro(job.linhas || []));return;
    }
    await atualizar();
    if(["novo","parecer"].includes(st.ultimaAcao?.acao)){
      const registro=st.dados.pedidos.find(p=>p.estado.id===job.resultado?.id);
      if(!registro)throw new Error("O atendimento terminou, mas o resultado ainda não apareceu. Atualize os atendimentos para consultá-lo.");
      st.registro=registro;st.etapa=0;
      if(st.ultimaAcao.acao==="novo")mostrar("acompanhar");else mostrar("resposta");
    } else toast("A comparação foi atualizada. Veja os resultados abaixo do botão.");
  }
  async function acompanhar(){
    try{const job=await json("/api/atividade");$("#diagnostico").hidden=false;$("#atividade-log").textContent=(job.linhas || []).join("\n");$("#atividade-status").textContent=job.status==="executando"?"A ação continua em andamento.":"A ação terminou.";if(job.status==="executando"){setTimeout(acompanhar,1000);return;}await concluirJob(job);}catch(e){bloquear(false);mostrarErro("O painel perdeu a conexão durante o atendimento. Use “Atualizar os atendimentos” para verificar se ele terminou antes de tentar novamente.");}
  }
  async function enviar(dados){
    if(!st.online)throw new Error("Para usar a IA de verdade, abra o painel pelo endereço http://127.0.0.1:8765. O exemplo gratuito funciona aqui mesmo.");
    if(st.ocupado)throw new Error("Aguarde o atendimento em andamento terminar.");
    st.ultimaAcao=dados;limparErro();bloquear(true);
    if(["novo","parecer"].includes(dados.acao)){$("#espera-texto").textContent=dados.acao==="parecer"?dados.decisao==="aprovada"?"Estamos registrando a sua aprovação.":"Estamos preparando outra versão com a sua orientação.":"Assim que terminar, vamos explicar cada etapa para você.";mostrar("acompanhar");}
    try{await json("/api/acao",{method:"POST",headers:{"Content-Type":"application/json","X-Lab-Token":st.token},body:JSON.stringify(dados)});acompanhar();}
    catch(e){bloquear(false);if(dados.acao==="novo")mostrar("escolher");if(dados.acao==="parecer")mostrar("resposta");throw e;}
  }
  const tentar=fn=>async evento=>{try{await fn(evento);}catch(e){mostrarErro(e.message);}};
  async function iniciarAtendimento(){
    const c=casoAtual();if(!c)throw new Error("Não encontramos o exemplo selecionado. Atualize a página.");limparErro();
    if(!st.online){if($("#usar-ia").checked)throw new Error("A IA real está disponível no painel do computador. Você pode continuar com o exemplo gratuito.");const registro=M.simular(c.id,c.texto,c.documento);salvarPrevia(registro);st.registro=registro;st.etapa=0;mostrar("acompanhar");return;}
    const real=$("#usar-ia").checked;
    await enviar({acao:"novo",motor:real?"openai":"didatico",classificacao:real?$("#estrategia").value:"regra",caso_id:c.id,texto:c.texto,documento:c.documento});
  }
  async function decidir(decisao,parecer){
    if(!st.registro?.pendente)throw new Error("Este pedido já foi concluído. Você pode consultar o histórico ou iniciar outro exemplo.");limparErro();
    if(st.registro.previa){const registro=M.revisarPrevia(st.registro,decisao,parecer);salvarPrevia(registro);st.registro=registro;$("#orientacao").value="";mostrar("resposta");return;}
    await enviar({acao:"parecer",id:st.registro.estado.id,decisao,parecer});$("#orientacao").value="";
  }

  ["#comecar","#novo-exemplo","#outro-exemplo","#praticar"].forEach(s=>$(s).addEventListener("click",preparar));
  $$('[data-caso]').forEach(b=>b.addEventListener("click",()=>escolher(b.dataset.caso)));
  $("#usar-ia").addEventListener("change",atualizarModo);
  $("#iniciar-atendimento").addEventListener("click",tentar(iniciarAtendimento));
  $("#etapa-anterior").addEventListener("click",()=>{st.etapa--;renderEtapa();});
  $("#etapa-proxima").addEventListener("click",()=>{if(!st.registro)return;const passos=M.roteiro(st.registro);if(st.etapa===passos.length-1)mostrar("resposta");else{st.etapa++;renderEtapa();}});
  $("#lista-etapas").addEventListener("click",e=>{const b=e.target.closest('[data-etapa]');if(b){st.etapa=Number(b.dataset.etapa);renderEtapa();}});
  $("#aprovar").addEventListener("click",tentar(()=>decidir("aprovada","Aprovo a resposta apresentada neste exercício.")));
  $("#mostrar-ajuste").addEventListener("click",()=>{$("#form-ajuste").hidden=false;$("#orientacao").focus?.();});
  $("#cancelar-ajuste").addEventListener("click",()=>{$("#form-ajuste").hidden=true;$("#erro-orientacao").hidden=true;});
  $("#form-ajuste").addEventListener("submit",tentar(async e=>{e.preventDefault();const texto=$("#orientacao").value.trim();if(!texto){$("#erro-orientacao").hidden=false;$("#erro-orientacao").textContent="Escreva o que gostaria de mudar. Por exemplo: explique quando o acesso pode ser reavaliado.";$("#orientacao").focus?.();return;}await decidir("ajustar",texto);}));
  $("#historico-lista").addEventListener("click",e=>{const b=e.target.closest('[data-abrir]');if(!b)return;st.registro=listaPedidos().find(p=>p.estado.id===b.dataset.abrir);if(st.registro){limparErro();mostrar("resposta");}});
  $("#comparar-modelo").addEventListener("click",tentar(()=>enviar({acao:"desafio",com_modelo:true})));
  $("#comparar-gerentes").addEventListener("click",tentar(()=>enviar({acao:"gerentes"})));
  $("#tentar-novamente").addEventListener("click",tentar(()=>st.ultimaAcao?enviar(st.ultimaAcao):iniciarAtendimento()));
  $("#usar-exemplo").addEventListener("click",preparar);
  $("#atualizar").addEventListener("click",tentar(async()=>{await atualizar();toast(st.online?"Seus atendimentos foram atualizados.":"Os exemplos guardados neste navegador estão disponíveis em Meus atendimentos.");}));
  $("#exportar").addEventListener("click",()=>{if(!st.registro)return;const url=URL.createObjectURL(new Blob([JSON.stringify(st.registro,null,2)],{type:"application/json"}));const a=document.createElement("a");a.href=url;a.download=st.registro.estado.protocolo+".json";document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),1000);});
  window.addEventListener("hashchange",()=>mostrar(location.hash.slice(1),false));
  async function iniciar(){escolher("M4");renderAula();atualizarModo();mostrar(location.hash.slice(1) || "inicio",false);if(!["http:","https:"].includes(location.protocol))return;try{const sessao=await json("/api/sessao");st.token=sessao.token;st.online=true;await atualizar();}catch{st.online=false;atualizarModo();}}
  iniciar();
})();
