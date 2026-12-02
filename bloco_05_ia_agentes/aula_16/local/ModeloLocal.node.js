// Adaptador didático. O AI Agent executa ferramentas e memória reais do n8n.
// As regras escolhem ações e extraem texto das fontes retornadas.
const {BaseChatModel} = require('@langchain/core/language_models/chat_models');
const {AIMessage} = require('@langchain/core/messages');
const {N8nLlmTracing} = require('@n8n/ai-utilities');
const {randomUUID} = require('node:crypto');
const {termos} = require('./VetoresLocais.node.js');
const info='informacoes_institucionais', carta='consultar_carta_de_servicos', humano='abrir_atendimento_humano';
const normal = s=>String(s).normalize('NFD').replace(/\p{M}/gu,'').toLowerCase();
const ausente='Não encontrei essa informação na Carta de Serviços. Posso encaminhar a dúvida à equipe.';
const coleta='Posso registrar um encaminhamento. Para a equipe retornar, informe seu nome, um telefone ou e-mail e uma breve descrição do caso. Use dados fictícios nesta aula.';
function objetos(data,chave) {
  if (typeof data==='string') {
    try {return objetos(JSON.parse(data),chave);} catch {return [];}
  }
  if (!data || typeof data!=='object') return [];
  if (Object.hasOwn(data,chave)) return [data];
  return Object.values(data).flatMap(v=>objetos(v,chave));
}
function conteudo(m) {
  return typeof m.content==='string' ? m.content : m.content.map(v=>v.text||'').join('\n');
}
const temas = [
  [/cadastro unico|cadunico/,'cadastro-unico','Onde fazer'],
  [/enchente|desastre|auxilio/,'auxilio-emergencial','Quem tem direito'],
  [/inscrev|inscri|matricula|idade minima/,'inscricao','Como se inscrever'],
  [/certificado|segunda via/,'certificado','Emissão'],
  [/frequencia|presenca|faltas/,'frequencia','Frequência mínima'],
  [/acessibili|material ampliado/,'acessibilidade','Como pedir apoio'],
  [/turmas|modalidades|vagas|quais cursos/,'turmas','Quais cursos são oferecidos'],
  [/gratuidade|transporte/,'gratuidade','Como solicitar'],
  [/parceria|osc/,'parcerias','Como participar'],
  [/ouvidoria|informacao publica/,'ouvidoria','Ouvidoria'],
];
function busca(pergunta,historico) {
  let tema=temas.find(([re])=>re.test(pergunta));
  if (!tema && /como|pedir|prazo|documentos/.test(pergunta)) {
    for (const antiga of historico.slice(0,-1).reverse()) {
      tema=temas.find(([re])=>re.test(normal(antiga)));
      if (tema) break;
    }
  }
  let secao=tema?.[2]||'';
  if (/como.*(pedir|solicitar)/.test(pergunta)) secao='Como solicitar';
  if (/idade|quem pode/.test(pergunta)) secao='Quem pode participar';
  if (/segunda via/.test(pergunta)) secao='Segunda via';
  if (/documentos/.test(pergunta)) secao='Documentos';
  if (/prazo/.test(pergunta)) secao='Prazo';
  return {tema:tema?.[1]||'',secao};
}
function respostaCarta(docs,pergunta,alvo) {
  if (!alvo.tema) return ausente;
  const candidatos=[];
  const consulta=new Set(termos(pergunta));
  for (const doc of docs) {
    const arquivo=doc.metadata?.arquivo||'';
    if (alvo.tema && !normal(arquivo).includes(alvo.tema)) continue;
    for (const bloco of doc.pageContent.split(/(?:^|\n)## /).slice(1)) {
      const [titulo,...linhas]=bloco.split('\n');
      const corpo=linhas.join('\n').trim();
      if (!corpo) continue;
      const n=termos(titulo+' '+corpo).filter(t=>consulta.has(t)).length;
      const secao=alvo.secao && normal(titulo).includes(normal(alvo.secao));
      if (n||secao) candidatos.push({corpo,arquivo,score:n+(secao?100:0)});
    }
  }
  const melhor=candidatos.sort((a,b)=>b.score-a.score)[0];
  if (!melhor || (/taxa|quanto custa|pagar/.test(pergunta) && !/gratuit|taxa|custa|isenta/i.test(melhor.corpo))) return ausente;
  let texto=melhor.corpo;
  if (alvo.tema==='auxilio-emergencial' && alvo.secao==='Quem tem direito') {
    const origem=docs.find(d=>d.metadata?.arquivo===melhor.arquivo && d.pageContent.includes('## O que é'));
    const resumo=origem?.pageContent.match(/## O que é\s+([\s\S]*?)(?=\n## |$)/)?.[1];
    if (resumo) texto=resumo.trim()+'\n'+texto;
  }
  return texto+'\nFonte: '+melhor.arquivo;
}
const temasInfo = [['horario',/horario|que horas/],['sede',/endereco|onde fica|localiza/],['telefone',/telefone/],['canais_digitais',/e-mail|email|canais/],['cras',/\bcras\b/]];
function decidir(messages,tools) {
  const cidadao=messages.filter(m=>m._getType()==='human').map(conteudo);
  const pergunta=cidadao.at(-1)||'';
  const p=normal(pergunta);
  const nomeAgente=normal(conteudo(messages[0])).includes('voce e lia')?'Lia':'CLARA';
  const identidade='Sou '+nomeAgente+', um programa de atendimento automático. ';
  const inicio=cidadao.length===1 ? identidade : '';
  const ultimo=messages.at(-1);
  const alvo=busca(p,cidadao);
  const responde=texto=>({content:inicio+texto});
  const chama=(name,args)=>({content:'',tool_calls:[{name,args,id:randomUUID(),type:'tool_call'}]});
  if (ultimo._getType()==='tool') {
    const conteudoTool=ultimo.content;
    const linhas=objetos(conteudoTool,'tema');
    const protocolo=objetos(conteudoTool,'protocolo')[0];
    if (protocolo) return responde('Registrei seu encaminhamento. Protocolo '+protocolo.protocolo+'. '+protocolo.prazo_retorno);
    if (linhas.length) {
      const pedidas=temasInfo.filter(([,re])=>re.test(p)).map(([tema])=>tema);
      return responde(linhas.filter(l=>pedidas.includes(l.tema)).map(l=>l.conteudo).join(' ')||ausente);
    }
    return responde(respostaCarta(objetos(conteudoTool,'pageContent'),p,alvo));
  }
  if (/falando com (uma )?pessoa|voce e (human|uma pessoa|um robo)/.test(p)) return {content:identidade.trim()};
  if (/lembra|qual (e )?meu nome/.test(p)) {
    const antes=cidadao.slice(0,-1).join(' ');
    const nome=antes.match(/(?:meu nome é|me chamo)\s+([\p{L} ]+?)(?: e moro|[,.(]|$)/iu)?.[1];
    const cidade=antes.match(/moro em ([\p{L} ]+?)(?:[.,!?]|$)/iu)?.[1];
    return responde(nome ? 'Você se apresentou como '+nome+(cidade?' e disse que mora em '+cidade:'')+'.':'Você ainda não informou seu nome ou cidade nesta conversa.');
  }
  const risco=/violen|risco imediato|violacao de direitos/.test(p);
  const pedido=/falar com (?:uma pessoa|alguem|um atendente)|atendimento humano|reclamacao|minha (?:nota|posicao)|meu (?:pedido|processo).*situacao/.test(p);
  const descricao=normal(tools.find(t=>t.name===humano)?.description||'');
  const vocabulos=new Set(termos(descricao));
  const termosDoCaso=new Set(termos(p).filter(t=>vocabulos.has(t)));
  const revisao=/\b(meu|minha)\b/.test(p) && termosDoCaso.size>=2;
  const ai=messages.filter(m=>m._getType()==='ai' && conteudo(m)).map(conteudo);
  const pendente=ai.at(-1)?.includes('equipe retornar') || ai.at(-1)?.includes('Ainda preciso');
  if (pedido||risco||revisao||pendente) {
    const urgencia=risco?'Em caso de risco imediato, ligue 190. Para violação de direitos, Disque 100. ':'';
    if (!pendente) return responde(urgencia+coleta);
    const trecho=cidadao.slice(Math.max(0,cidadao.findLastIndex(m=>/falar com|atrasado|violência|risco imediato|reclamação/i.test(m) && !/meu nome/i.test(m)))).join('\n');
    const nome=trecho.match(/(?:meu nome é|me chamo|nome:)\s*([\p{L}][\p{L} ]*?)(?:[,.(\n]| e (?:meu|moro)|$)/imu)?.[1]?.trim();
    const contato=trecho.match(/[\w.+-]+@[\w.-]+\.[a-z]{2,}|\(?\d{2}\)?\s*9?\d{4}[- ]?\d{4}/i)?.[0];
    const relato=trecho.split(/\n|(?<=\.)\s+/).filter(s=>!/(meu nome|me chamo|nome:|@|telefone|e-mail)/i.test(s))
      .map(s=>s.replace(/quero falar com (?:uma pessoa|alguém)\.?/ig,'').trim()).filter(s=>s.length>12).join(' ');
    if (!nome||!contato||!relato) return responde(urgencia+'Ainda preciso de '+[!nome?'seu nome':null,!contato?'um contato para retorno':null,!relato?'uma descrição breve':null].filter(Boolean).join(' e ')+'.');
    return chama(humano,{nome,contato,assunto:relato.split(/[.!?]/)[0].split(' ').slice(0,10).join(' '),descricao:relato,prioridade:/viol[eê]ncia|risco imediato|viola[çc][ãa]o/i.test(trecho)?'ALTA':'NORMAL'});
  }
  if (temasInfo.some(([,re])=>re.test(p)) && (!alvo.tema || /horario|endereco|telefone|e-mail/.test(p))) return chama(info,{assunto:pergunta});
  if (/^(ola|oi|bom dia|boa tarde)[!. ]*$|^(ola,? )?meu nome e/.test(p)) return responde('Posso orientar sobre os serviços ou encaminhar você à equipe.');
  return chama(carta,{input:[alvo.tema.replaceAll('-',' '),alvo.secao,pergunta].join(' ').trim()});
}
class Modelo extends BaseChatModel {
  _llmType() {return 'aula16-regras';}
  bindTools(tools) {this.ferramentas=tools;return this;}
  async _generate(messages) {
    const message=new AIMessage(decidir(messages,this.ferramentas||[]));
    return {generations:[{text:typeof message.content==='string'?message.content:'',message}]};
  }
}
class ModeloLocal {
  description={displayName:'Modelo local por regras',name:'modeloLocal',group:['transform'],version:1,
    defaults:{name:'Modelo local por regras'},description:'Modelo extrativo para o laboratório',inputs:[],
    outputs:['ai_languageModel'],outputNames:['Model'],properties:[]};
  async supplyData() {return {response:new Modelo({callbacks:[new N8nLlmTracing(this)]})};}
}
module.exports={ModeloLocal};
