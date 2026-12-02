// Vetorização lexical reproduzível com hashing de termos; independe de serviço externo.
function termos(texto) {
  return (texto.normalize('NFD').replace(/\p{M}/gu,'').toLowerCase().match(/[a-z0-9]+/g)||[])
    .filter(t=>t.length>2 && !/^(para|que|como|uma|dos|das|com|por|pelo|pela|qual|tem|curso|carta|servicos)$/.test(t))
    .map(t=>t.length>5?t.slice(0,5):t);
}
function vetor(texto) {
  const v=Array(1024).fill(0);
  for (const t of termos(texto)) {
    let h=0;
    for (const c of t) h=(Math.imul(h,31)+c.charCodeAt(0))>>>0;
    v[h%v.length]++;
  }
  const norma=Math.hypot(...v)||1;
  return v.map(x=>x/norma);
}
class VetoresLocais {
  description={displayName:'Vetores lexicais locais',name:'vetoresLocais',group:['transform'],version:1,
    defaults:{name:'Vetores lexicais locais'},description:'Vetorização lexical para demonstração sem chave',
    inputs:[],outputs:['ai_embedding'],outputNames:['Embeddings'],properties:[]};
  async supplyData() { return {response:{embedQuery:async t=>vetor(t),embedDocuments:async docs=>docs.map(vetor)}}; }
}
module.exports={VetoresLocais,termos};
