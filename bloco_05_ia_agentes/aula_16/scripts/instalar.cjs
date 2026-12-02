const fs = require('node:fs');
const path = require('node:path');
const {req, get, iniciar} = require('./n8n.cjs');
const {parse} = req('csv-parse/sync');
const material = '../../material/aula16-20261202T181501Z-1-001/aula16/exemplos';
const env = req('dotenv').parse(fs.readFileSync('.env'));
const chave = env.OPENAI_API_KEY?.trim();
const modelo = env.OPENAI_MODEL?.trim() || 'gpt-4.1-mini';
const credId = 'aula16OpenAI0016';

function configurarNos(w) {
  const renomes = new Map();
  for (const n of w.nodes) {
    const p = n.parameters;
    if (p.fileSelector) p.fileSelector = path.resolve(p.fileSelector);
    if (!n.credentials?.openAiApi) continue;
    if (chave) {
      n.credentials.openAiApi = {id:credId, name:'OpenAI · Aula 16'};
      if (p.model?.__rl) Object.assign(p.model, {value:modelo, cachedResultName:modelo});
    } else {
      const chat = n.type.endsWith('lmChatOpenAi');
      const nome = chat ? 'Modelo local por regras' : 'Vetores lexicais locais';
      renomes.set(n.name,nome);
      Object.assign(n, {type: chat ? 'CUSTOM.modeloLocal' : 'CUSTOM.vetoresLocais', typeVersion:1, name:nome, parameters:{}});
      delete n.credentials;
    }
  }
  for (const [nome, saidas] of Object.entries(w.connections)) {
    if (renomes.has(nome)) {
      delete w.connections[nome];
      w.connections[renomes.get(nome)] = saidas;
    }
  }
}

async function preparar() {
  const {owner,project} = await iniciar();
  const tabelas = get('./dist/modules/data-table/data-table.service','DataTableService');
  for (const [prefix,dir] of [['clara',material],['qualifica','.']]) {
    const dados = parse(fs.readFileSync(path.join(dir,'informacoes-institucionais.csv')), {columns:true,skip_empty_lines:true});
    const campos = ['protocolo','nome','contato','assunto','descricao','prioridade','situacao','sessao'];
    if (prefix==='qualifica') campos.push('equipe');
    for (const [nome,cols] of [['_informacoes',['tema','conteudo']],['_escalonamentos',campos]]) {
      const name = prefix+nome;
      const [anterior] = await tabelas.findDataTablesByNamesInProject(project.id,[name]);
      if (anterior) continue;
      const t = await tabelas.createDataTable(project.id,{name,columns:cols.map(name=>({name,type:'string'}))});
      if (nome==='_informacoes') await tabelas.insertRows(t.id,project.id,dados,'count');
    }
  }
  if (chave) {
    const serv = get('./dist/credentials/credentials.service','CredentialsService');
    const dto = {name:'OpenAI · Aula 16',type:'openAiApi',projectId:project.id,data:{apiKey:chave}};
    const cred = await get('@n8n/db','CredentialsRepository').findOneBy({id:credId});
    if (!cred) await serv.createUnmanagedCredential(dto,owner,{id:credId});
    else await serv.save(cred,await serv.createEncryptedData({...dto,id:credId}),owner,project.id,dto.data);
  }
  const repo = get('@n8n/db','WorkflowRepository');
  const svc = get('./dist/workflows/workflow.service','WorkflowService');
  for (const group of ['exemplos','minilab']) {
    const dir = path.join('workflows',group);
    for (const file of fs.readdirSync(dir).sort()) {
      const w = JSON.parse(fs.readFileSync(path.join(dir,file)));
      configurarNos(w);
      const existente = await repo.findOneBy({id:w.id});
      let mudou = !existente;
      if (!existente) {
        const input = path.resolve('.instancia/importar.json');
        fs.writeFileSync(input,JSON.stringify(w));
        const cmd = new (req('./dist/commands/import/workflow').ImportWorkflowsCommand)();
        cmd.flags = {input,activeState:'false'};
        await cmd.run();
      } else {
        // Ao trocar de provedor, preserve os nós e as ligações editados no canvas.
        const referencias = new Map(w.nodes.map(n=>[n.id,n]));
        const nomes = new Map();
        for (const n of existente.nodes) {
          const novo = referencias.get(n.id);
          if (!novo) continue;
          if (novo.name==='Lia' && n.name==='CLARA' && n.type===novo.type) {
            nomes.set(n.name,novo.name); n.name=novo.name; mudou=true;
          }
          if (novo.parameters.fileSelector && n.parameters.fileSelector !== novo.parameters.fileSelector) {
            n.parameters.fileSelector=novo.parameters.fileSelector; mudou=true;
          }
          if (!/lmChatOpenAi|embeddingsOpenAi|modeloLocal|vetoresLocais/.test(novo.type)) continue;
          if (n.type===novo.type && (!chave || !novo.parameters.model?.__rl || n.parameters.model?.value===modelo)) continue;
          nomes.set(n.name,novo.name);
          Object.assign(n,novo);
          if (!novo.credentials) delete n.credentials;
          mudou=true;
        }
        if (mudou) {
          const conns={};
          for (const [name,outputs] of Object.entries(existente.connections)) {
            for (const paths of Object.values(outputs)) for (const targets of paths) for (const link of targets || []) link.node=nomes.get(link.node)||link.node;
            conns[nomes.get(name)||name]=outputs;
          }
          await svc.update(owner,repo.create({nodes:existente.nodes,connections:conns}),w.id,{forceSave:true});
        }
      }
      if (mudou && !file.startsWith('workflow05')) await repo.publishVersion(w.id);
    }
  }
  console.log('Instância preparada. Provedor:',chave?'OpenAI':'local por regras');
}
preparar().then(()=>process.exit(0)).catch(e=>{console.error(e.stack);process.exit(1)});
