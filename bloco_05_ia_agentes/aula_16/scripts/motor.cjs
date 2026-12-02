// Transporte por stdin para a bateria local. A execução e sua persistência são do n8n.
const {req,get,iniciar} = require('./n8n.cjs');
const fs=require('node:fs'), path=require('node:path'), readline=require('node:readline');
const ferramentas=['informacoes_institucionais','consultar_carta_de_servicos','abrir_atendimento_humano'];
async function main() {
  const linhas=readline.createInterface({input:process.stdin});
  const {owner,project}=await iniciar();
  const modulo=get('./dist/modules/data-table/data-table.module','DataTableModule');
  await modulo.init();
  get('@n8n/backend-common','ModuleRegistry').context.set('data-table',await modulo.context());
  get('n8n-core','InstanceSettings').markAsLeader();
  await get('./dist/active-workflow-manager','ActiveWorkflowManager').init();
  const repo=get('@n8n/db','WorkflowRepository');
  const runner=get('./dist/workflow-runner','WorkflowRunner');
  const ativos=get('./dist/active-executions','ActiveExecutions');
  const tabelas=get('./dist/modules/data-table/data-table.service','DataTableService');
  async function executar(w,node,payload) {
    const {runExecutionData}=req('./dist/webhooks/webhook-helpers').prepareExecutionData('webhook',node,{workflowData:[[{json:payload}]]});
    const inicio=performance.now();
    const id=await runner.run({workflowData:w,executionData:runExecutionData,executionMode:'webhook',userId:owner.id,projectId:project.id});
    const fim=await ativos.getPostExecutePromise(id);
    const resultado=fim?.data.resultData;
    if (!resultado || resultado.error) throw Error('Execução '+id+': '+(resultado?.error?.message||'sem saída')+' ('+resultado?.lastNodeExecuted+')');
    return {id,ms:Math.round(performance.now()-inicio),runs:resultado.runData,output:resultado.runData[resultado.lastNodeExecuted].at(-1).data.main[0].map(i=>i.json)};
  }
  async function fluxo(prefix,numero) {
    const id='aula16'+prefix+'Fluxo0'+numero;
    const w=await repo.findOneByOrFail({id});
    const publicada=await get('@n8n/db','WorkflowHistoryRepository').findOneByOrFail({versionId:w.activeVersionId});
    return {...w,nodes:publicada.nodes,connections:publicada.connections};
  }
  async function webhook(w,node,payload) {
    const inicio=performance.now();
    const path=node.webhookId+'/chat';
    const requisicao={method:'POST',params:{path},url:'/webhook/'+path,headers:{'content-type':'application/json'},
      contentType:'application/json',rawBody:Buffer.from(JSON.stringify(payload)),readRawBody:async()=>{},query:{}};
    const resposta={locals:{},setHeader(){},getHeader(){},status(code){this.statusCode=code;return this;},
      send(body){this.body=body;return this;},end(){return this;},json(body){return this.send(body);}};
    let id;
    const eventos=get('./dist/events/event.service','EventService');
    const observar=e=>{if(e.workflowId===w.id && e.source==='webhook') id=e.executionId;};
    eventos.on('workflow-executed',observar);
    try {
      const r=await get('./dist/webhooks/live-webhooks','LiveWebhooks').executeWebhook(requisicao,resposta);
      if(!id || !r.body?.output) throw Error('Chat Trigger sem resposta: '+JSON.stringify(r)+' '+JSON.stringify(resposta.body));
      const e=await get('@n8n/db','ExecutionRepository').findSingleExecution(id,{includeData:true,unflattenData:true});
      return {id,ms:Math.round(performance.now()-inicio),output:[r.body],runs:e.data.resultData.runData};
    } finally {eventos.off('workflow-executed',observar);}
  }
  async function chat(c,prefix) {
    const w=await fluxo(prefix,4);
    if (c.descricaoInicial) w.nodes.find(n=>n.name==='abrir_atendimento_humano').parameters.description='Registra encaminhamentos a pedido do participante.';
    const rodar=c.descricaoInicial ? executar : webhook;
    const r=await rodar(w,w.nodes.find(n=>n.webhookId),{action:'sendMessage',sessionId:c.sessao,chatInput:c.mensagem});
    const modelo=w.nodes.find(n=>n.type.endsWith('lmChatOpenAi')||n.type.endsWith('modeloLocal'));
    const calls=r.runs[modelo.name]||[];
    const usos=calls.map(v=>v.data?.ai_languageModel?.[0]?.[0]?.json).map(v=>v?.tokenUsage||v?.tokenUsageEstimate);
    return {execucao:r.id,segundos:r.ms/1000,resposta:r.output[0].output,ferramentas:ferramentas.filter(f=>r.runs[f]?.length),
      chamadas_modelo:calls.length,provedor:modelo.name,tokens:modelo.type.endsWith('modeloLocal')?0:usos.every(u=>u?.totalTokens!==undefined)?usos.reduce((s,u)=>s+u.totalTokens,0):null};
  }
  async function comando(c) {
    const prefix=c.grupo==='exemplos'?'ex':'ql';
    if (c.acao==='conversar') return chat(c,prefix);
    if (c.acao==='ingerir') {
      const w=await fluxo(prefix,1);
      const leitor=w.nodes.find(n=>n.parameters.fileSelector);
      if(c.baseInicial) leitor.parameters.fileSelector=path.resolve('.ensaio', path.basename(c.baseInicial), 'servico-*.md');
      const r=await executar(w,w.nodes[0],{});
      const key=w.nodes.find(n=>n.parameters.memoryKey).parameters.memoryKey.value;
      const instancia=req('@n8n/ai-utilities').MemoryVectorStoreManager.instance;
      const vetores=(await instancia.getVectorStore(key)).memoryVectors;
      const pasta=path.dirname(leitor.parameters.fileSelector);
      return {execucao:r.id,segundos:r.ms/1000,trechos:vetores.length,fontes:vetores.map(v=>({arquivo:v.metadata.arquivo,
        confere:fs.readFileSync(path.join(pasta,v.metadata.arquivo),'utf8').includes(v.content.trim()),inicio:v.content.slice(0,85)}))};
    }
    const nome=(prefix==='ex'?'clara':'qualifica')+(c.acao==='plantao'?'_informacoes':'_escalonamentos');
    const [table]=await tabelas.findDataTablesByNamesInProject(project.id,[nome]);
    if(c.acao==='protocolos') {
      const filtro={type:'and',filters:[{columnName:'sessao',condition:'eq',value:c.sessao}]};
      const {data}=await tabelas.getManyRowsAndCount(table.id,project.id,{filter:filtro,take:100});
      return data.filter(x=>x.sessao===c.sessao);
    }
    if(c.acao==='plantao') {
      const w=await fluxo(prefix,4);
      const {data}=await tabelas.getManyRowsAndCount(table.id,project.id,{take:100});
      const row=data.find(x=>x.tema==='horario');
      const filtro={type:'and',filters:[{columnName:'id',condition:'eq',value:row.id}]};
      const editar=conteudo=>tabelas.updateRows(table.id,project.id,{filter:filtro,data:{conteudo}},false);
      const pergunta={mensagem:'Qual é o horário do plantão?'};
      const antes=await chat({...pergunta,sessao:c.sessao+'-a'},prefix);
      try {
        await editar('O plantão de teste atende das 9h às 15h.');
        const depois=await chat({...pergunta,sessao:c.sessao+'-b'},prefix);
        return {antes,depois,versaoAntes:w.activeVersionId,versaoDepois:(await fluxo(prefix,4)).activeVersionId};
      } finally {await editar(row.conteudo);}
    }
    throw Error('Comando desconhecido');
  }
  console.log('AULA16_PRONTO');
  for await(const linha of linhas) {
    try {console.log('AULA16_JSON '+JSON.stringify({data:await comando(JSON.parse(linha))}));}
    catch(e) {console.log('AULA16_JSON '+JSON.stringify({erro:e.message}));}
  }
}
main().then(()=>process.exit(0)).catch(e=>{console.error(e.stack);process.exit(1)});
