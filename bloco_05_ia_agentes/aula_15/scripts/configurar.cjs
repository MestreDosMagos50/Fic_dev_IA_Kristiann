const fs = require('node:fs');
const path = require('node:path');
const {execFileSync} = require('node:child_process');
const {req, get, iniciar} = require('./n8n.cjs');
const pasta = process.env.AULA15_DIR;
async function main() {
  const env = req('dotenv').parse(fs.readFileSync(path.join(pasta, '.env')));
  const ativar = process.argv[2] === '--configurar-ia';
  if (ativar && !env.OPENAI_API_KEY?.trim()) throw Error('Preencha OPENAI_API_KEY no arquivo .env antes de ativar o resumo por IA.');
  const iaConfigurada = fs.existsSync(path.join(pasta,'.instancia','ia-configurada'));
  const pastaImportacao = path.join(process.env.N8N_USER_FOLDER, 'importacao');
  const argumentos = ['scripts/preparar.py', '--destino', pastaImportacao];
  if (ativar || iaConfigurada) argumentos.push('--ia', env.OPENAI_MODEL || 'gpt-4.1-mini');
  execFileSync('python3', argumentos, {cwd:pasta,stdio:'inherit'});
  const {owner, project} = await iniciar();
  const tabelas = get('./dist/modules/data-table/data-table.service', 'DataTableService');
  const {schema, cadastros} = JSON.parse(fs.readFileSync('.arquivos/cadastro.json'));
  for (const [name, fields] of Object.entries(schema)) {
    const [existente] = await tabelas.findDataTablesByNamesInProject(project.id, [name]);
    const tabela = existente || await tabelas.createDataTable(project.id, {
      name, columns: fields.map(([name,type]) => ({name,type}))
    });
    const dados = cadastros[name] || [];
    const {count} = await tabelas.getManyRowsAndCount(tabela.id, project.id, {take:1});
    if (dados.length && !count) await tabelas.insertRows(tabela.id,project.id,dados,'count');
    console.log(name, existente ? 'já existe' : 'criada');
  }
  const credenciais = get('./dist/credentials/credentials.service','CredentialsService');
  const credRepo = get('@n8n/db','CredentialsRepository');
  const apiId = 'aula15ApiKey0001';
  if (!await credRepo.findOneBy({id:apiId})) {
    const chave = await get('@n8n/db','ApiKeyRepository').findOneBy({userId:owner.id,label:'Backup da Aula 15'}) || await get('./dist/services/public-api-key.service','PublicApiKeyService')
      .createPublicApiKeyForUser(owner, {label:'Backup da Aula 15',scopes:['workflow:list','workflow:read'],expiresAt:null});
    await credenciais.createUnmanagedCredential({name:'API local · Aula 15',type:'n8nApi',projectId:project.id,
      data:{baseUrl:'http://127.0.0.1:5685/api/v1',apiKey:chave.apiKey}},owner,{id:apiId});
  }
  if (ativar) {
    const id = 'aula15OpenAI0001';
    const dto = {name:'OpenAI · Aula 15',type:'openAiApi',projectId:project.id,data:{apiKey:env.OPENAI_API_KEY}};
    const existente = await credRepo.findOneBy({id});
    if (!existente) await credenciais.createUnmanagedCredential(dto,owner,{id});
    else {
      const encrypted = await credenciais.createEncryptedData({...dto,id});
      await credenciais.save(existente,encrypted,owner,project.id,dto.data);
    }
  }
  const importer = req('./dist/commands/import/workflow').ImportWorkflowsCommand;
  const repo = get('@n8n/db','WorkflowRepository');
  for (const file of fs.readdirSync(pastaImportacao).sort()) {
    const input = path.join(pastaImportacao,file);
    const workflow = JSON.parse(fs.readFileSync(input));
    const existente = await repo.findOneBy({id:workflow.id});
    if (existente) {
      if (ativar && file.startsWith('workflow01')) {
        const alterar = new Set(['Resumo do mês', 'Montar relatório']);
        const novos = new Map(workflow.nodes.map(n => [n.id,n]));
        const nodes = existente.nodes.map(n => {
          const novo = novos.get(n.id);
          if (!novo || !alterar.has(novo.name)) return n;
          return {...n, type:novo.type, typeVersion:novo.typeVersion, parameters:novo.parameters, credentials:novo.credentials};
        });
        await get('./dist/workflows/workflow.service','WorkflowService').update(
          owner, repo.create({nodes,connections:existente.connections}), existente.id, {forceSave:true});
      }
      continue;
    }
    const command = new importer();
    command.flags = {input, activeState:'false'};
    await command.run();
  }
  if (ativar) fs.writeFileSync('.instancia/ia-configurada','');
}
main().then(()=>process.exit(0)).catch(error=>{console.error(error.message, error.stack?.split('\n')[1]);process.exit(1);});
