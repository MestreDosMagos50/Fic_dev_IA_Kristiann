"use strict";
// Executa o app.js real em um DOM mínimo. Os testes online dublam o HTTP;
// eles não afirmam validar o navegador ou a API da OpenAI.
const test=require("node:test"),assert=require("node:assert/strict"),fs=require("node:fs"),vm=require("node:vm"),path=require("node:path");
const M=require("./modelo.js");
class Elemento {
  constructor(tag="div",attrs="") {
    this.tag=tag;this.hidden=/\bhidden\b/.test(attrs);this.disabled=false;this.checked=false;this.open=false;this.textContent="";this.value="";this.options=[];this.dataset={};this.eventos={};this.atributos={};this.classes=new Set();this.indicador={textContent:""};
    this.classList={toggle:(nome,ativo)=>ativo?this.classes.add(nome):this.classes.delete(nome)};
    for(const m of attrs.matchAll(/data-([\w-]+)="([^"]*)"/g))this.dataset[m[1]]=m[2];
  }
  set innerHTML(v){this._html=v;if(this.tag==="select"){this.options=[...v.matchAll(/<option value="([^"]*)"/g)].map(x=>({value:x[1]}));this.value=this.options[0]?.value || "";}}
  get innerHTML(){return this._html || "";}
  addEventListener(n,f){this.eventos[n]=f;}setAttribute(n,v){this.atributos[n]=v;}removeAttribute(n){delete this.atributos[n];}
  querySelector(s){if(s===".escolha-indicador")return this.indicador;return null;}
  focus(){this.focado=true;}
}
function carregar(opcoes={}) {
  const html=fs.readFileSync(path.join(__dirname,"index.html"),"utf8"),ids={},arrays={"[data-screen]":[],"[data-nav]":[],"[data-caso]":[],"[data-progresso]":[]};
  for(const m of html.matchAll(/<([a-z0-9]+)\b([^>]*)>/g)) {
    const e=new Elemento(m[1],m[2]),id=m[2].match(/\bid="([^"]+)"/);
    if(id){assert.ok(!ids[id[1]],"ID não duplicado: "+id[1]);ids[id[1]]=e;}
    for(const seletor of Object.keys(arrays))if(m[2].includes(seletor.slice(1,-1)+"="))arrays[seletor].push(e);
  }
  ids.estrategia.value="modelo";
  const armazenamento=new Map(),eventos={},chamadas=[];
  const document={querySelector:s=>{assert.ok(ids[s.slice(1)],"Seletor existe: "+s);return ids[s.slice(1)];},querySelectorAll:s=>arrays[s] || [],createElement:()=>new Elemento(),body:{append(){}}};
  const contexto={document,location:{protocol:opcoes.servidor?"http:":"file:",hash:"#inicio"},localStorage:{getItem:k=>armazenamento.get(k)||null,setItem:(k,v)=>armazenamento.set(k,v)},setTimeout:()=>0,clearTimeout(){},Blob,URL,AbortSignal};
  contexto.window={LabModelo:M,addEventListener:(n,f)=>eventos[n]=f,scrollTo(){}};
  vm.createContext(contexto);vm.runInContext(fs.readFileSync(path.join(__dirname,"dados.js"),"utf8"),contexto);
  contexto.window.LAB_INICIAL.pedidos=[];
  let registro=null,acao=null;
  contexto.fetch=async(url,op={})=>{
    chamadas.push({url,op});
    let dados={};
    if(url==="/api/sessao")dados={token:"token-de-teste"};
    else if(url==="/api/dados")dados={...contexto.window.LAB_INICIAL,pedidos:registro?[registro]:[],api_verificada:{modelo_confirmado:true}};
    else if(url==="/api/acao"){
      acao=JSON.parse(op.body);
      if(acao.acao==="novo") {
        registro=M.simular(acao.caso_id,acao.texto,acao.documento);registro.previa=false;registro.sqlite_conferido=true;registro.estado.motor=acao.motor;registro.estado.modo_classificacao=acao.classificacao;
      }
      dados={ok:true};
    }
    else if(url==="/api/atividade")dados=opcoes.falha?{status:"erro",linhas:["APIConnectionError"],resultado:null}:{status:"concluido",linhas:[],resultado:{id:registro?.estado.id}};
    else throw new Error("URL inesperada: "+url);
    return {ok:true,json:async()=>dados};
  };
  vm.runInContext(fs.readFileSync(path.join(__dirname,"app.js"),"utf8"),contexto);
  return {ids,arrays,html,contexto,armazenamento,eventos,chamadas};
}
const clicar=async(a,id)=>{assert.ok(a.ids[id].eventos.click,"Clique existe: "+id);await a.ids[id].eventos.click();};
const tela=(a,nome)=>a.arrays["[data-screen]"].find(e=>e.dataset.screen===nome);
const estabilizar=()=>new Promise(resolve=>setImmediate(resolve));
async function irAResposta(a){await clicar(a,"comecar");await clicar(a,"iniciar-atendimento");for(let i=0;i<5;i++)await clicar(a,"etapa-proxima");}

test("a primeira tela tem uma ação principal, explica o exercício e não pede configuração",()=>{
  const a=carregar();const inicio=a.html.match(/<section data-screen="inicio">([\s\S]*?)<\/section>/)[1];
  assert.match(inicio,/Começar o exemplo guiado/);assert.match(inicio,/Os pedidos são fictícios/);
  assert.doesNotMatch(inicio,/<select|<input|<textarea|@router|SQLite|API|manager_llm/);
  assert.equal((inicio.match(/<button/g)||[]).length,1);
  assert.equal(tela(a,"inicio").hidden,false);assert.equal(a.ids.progresso.hidden,true);
});

test("começar deixa o exemplo completo selecionado sem exigir que a pessoa preencha campos",async()=>{
  const a=carregar();await clicar(a,"comecar");
  assert.equal(tela(a,"escolher").hidden,false);
  const selecionado=a.arrays["[data-caso]"].find(e=>e.dataset.caso==="M4");
  assert.equal(selecionado.atributos["aria-pressed"],"true");assert.match(a.ids["resumo-pedido"].textContent,/aprovar/);
  assert.equal(a.ids["usar-ia"].checked,false);assert.equal(a.ids["opcoes-ia"].open,false);
});

test("o caminho guiado explica uma etapa por vez e leva até a resposta",async()=>{
  const a=carregar();await clicar(a,"comecar");await clicar(a,"iniciar-atendimento");
  assert.equal(tela(a,"acompanhar").hidden,false);assert.equal(a.ids.espera.hidden,true);
  assert.equal(a.ids["etapa-titulo"].textContent,"O pedido foi recebido");assert.match(a.ids["etapa-texto"].textContent,/número/);
  await clicar(a,"etapa-proxima");assert.equal(a.ids["etapa-titulo"].textContent,"Conferimos as informações");
  await clicar(a,"etapa-anterior");assert.equal(a.ids["etapa-titulo"].textContent,"O pedido foi recebido");
  for(let i=0;i<4;i++)await clicar(a,"etapa-proxima");
  assert.equal(a.ids["etapa-proxima"].textContent,"Ler a resposta →");
  await clicar(a,"etapa-proxima");assert.equal(tela(a,"resposta").hidden,false);
  assert.equal(a.ids.decisao.hidden,false);assert.match(a.ids["resposta-instrucao"].textContent,/ler e aprovar/);
});

test("um ajuste vazio recebe orientação na própria tela e não altera o pedido",async()=>{
  const a=carregar();await irAResposta(a);await clicar(a,"mostrar-ajuste");
  assert.equal(a.ids["form-ajuste"].hidden,false);
  await a.ids["form-ajuste"].eventos.submit({preventDefault(){}});
  assert.equal(a.ids["erro-orientacao"].hidden,false);assert.match(a.ids["erro-orientacao"].textContent,/Escreva o que gostaria/);
  const registros=JSON.parse(a.armazenamento.get("aula05-previas"));assert.equal(registros[0].estado.pareceres.length,0);
});

test("a pessoa consegue pedir uma nova versão e aprovar usando os botões visíveis",async()=>{
  const a=carregar();await irAResposta(a);await clicar(a,"mostrar-ajuste");a.ids.orientacao.value="Explique quando haverá reavaliação.";
  await a.ids["form-ajuste"].eventos.submit({preventDefault(){}});
  assert.match(a.ids["resposta-texto"].textContent,/reavaliação/);assert.equal(a.ids["aviso-revisao"].hidden,false);
  assert.match(a.ids["resposta-versao"].textContent,/VERSÃO 2/);
  await clicar(a,"aprovar");assert.equal(a.ids.decisao.hidden,true);assert.equal(a.ids.sucesso.hidden,false);
  assert.equal(a.ids["resposta-status"].textContent,"Resposta aprovada");assert.match(a.ids["alteracoes-titulo"].textContent,/2 decisões/);
  const registros=JSON.parse(a.armazenamento.get("aula05-previas"));assert.equal(registros[0].estado.pareceres.length,2);assert.equal(registros[0].sqlite_conferido,false);
});

test("os outros dois exemplos mostram a resposta sem pedir uma aprovação que não existe",async()=>{
  for(const id of ["M2","M3"]){
    const a=carregar();await clicar(a,"comecar");a.arrays["[data-caso]"].find(e=>e.dataset.caso===id).eventos.click();
    await clicar(a,"iniciar-atendimento");for(let i=0;i<4;i++)await clicar(a,"etapa-proxima");
    assert.equal(tela(a,"resposta").hidden,false);assert.equal(a.ids.decisao.hidden,true);
    assert.match(a.ids["resposta-instrucao"].textContent,/não exige a etapa de aprovação/);
    assert.doesNotMatch(a.ids["aprendizado-titulo"].textContent,/tomou a decisão final/);
  }
});

test("Meus atendimentos permite retomar uma resposta pendente sem criar outro pedido",async()=>{
  const a=carregar();await irAResposta(a);
  a.contexto.location.hash="#historico";a.eventos.hashchange();assert.match(a.ids["historico-lista"].innerHTML,/Continuar a revisão/);
  const id=JSON.parse(a.armazenamento.get("aula05-previas"))[0].estado.id;
  const alvo={dataset:{abrir:id},closest(){return this;}};
  a.ids["historico-lista"].eventos.click({target:alvo});assert.equal(tela(a,"resposta").hidden,false);assert.equal(a.ids.decisao.hidden,false);
  assert.equal(JSON.parse(a.armazenamento.get("aula05-previas")).length,1);
});

test("o painel conectado usa a demonstração gratuita por padrão e mantém os dados no computador",async()=>{
  const a=carregar({servidor:true});await estabilizar();await clicar(a,"comecar");await clicar(a,"iniciar-atendimento");await estabilizar();
  const post=a.chamadas.find(c=>c.url==="/api/acao");assert.ok(post);const corpo=JSON.parse(post.op.body);
  assert.equal(corpo.motor,"didatico");assert.equal(corpo.classificacao,"regra");assert.equal(corpo.caso_id,"M4");
  for(let i=0;i<5;i++)await clicar(a,"etapa-proxima");
  assert.match(a.ids["registro-local"].textContent,/lido e conferido/);assert.equal(a.ids.decisao.hidden,false);
});

test("a IA real só é solicitada depois da escolha explícita da pessoa",async()=>{
  const a=carregar({servidor:true});await estabilizar();await clicar(a,"comecar");a.ids["usar-ia"].checked=true;a.ids["usar-ia"].eventos.change();
  assert.match(a.ids["nota-inicio"].textContent,/consumir créditos/);
  await clicar(a,"iniciar-atendimento");await estabilizar();
  const corpo=JSON.parse(a.chamadas.find(c=>c.url==="/api/acao").op.body);assert.equal(corpo.motor,"openai");assert.equal(corpo.classificacao,"modelo");
});

test("falha da IA recebe explicação compreensível e preserva o pedido selecionado",async()=>{
  const a=carregar({servidor:true,falha:true});await estabilizar();await clicar(a,"comecar");a.ids["usar-ia"].checked=true;
  await clicar(a,"iniciar-atendimento");await estabilizar();
  assert.equal(tela(a,"escolher").hidden,false);assert.equal(a.ids["mensagem-erro"].hidden,false);
  assert.match(a.ids["erro-explicacao"].textContent,/Não conseguimos falar com a IA/);assert.doesNotMatch(a.ids["erro-explicacao"].textContent,/APIConnectionError/);
});

test("a área opcional conserva os exemplos e a comparação do desafio",()=>{
  const a=carregar();assert.match(a.ids["exemplos-lista"].innerHTML,/exemplo06.py/);
  assert.match(a.ids["comparacao-resultado"].innerHTML,/ainda não foi executada|não foi concluída|foi concluída/);
  assert.equal(a.ids["regra-acertos"].textContent,"3 de 3");
});
