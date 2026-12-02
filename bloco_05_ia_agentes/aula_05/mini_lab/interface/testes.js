"use strict";
const test=require("node:test"),assert=require("node:assert/strict");
const M=require("./modelo.js");
test("regra usa prioridade, com revisão para metadados insuficientes",()=>{
  assert.equal(M.classificar({publicavel:true}),"publica");
  assert.equal(M.classificar({publicavel:true,contem_dados_pessoais:true}),"tarja");
  assert.equal(M.classificar({publicavel:true,contem_dados_pessoais:true,restricao_formal:true}),"restrita");
  assert.equal(M.classificar({}),"restrita");
});
test("conteúdo do relato é escapado na interface",()=>{
  assert.equal(M.escapar('<img src=x onerror="alert(1)">'),"&lt;img src=x onerror=&quot;alert(1)&quot;&gt;");
});
test("prévia restritiva mantém pendência, incorpora ajuste e aprova só depois",()=>{
  let r=M.simular("M4","Um relato fictício longo para teste da revisão humana.",{restricao_formal:true});
  assert.equal(r.sqlite_conferido,false);assert.equal(r.pendente,true);assert.equal(r.estado.arquivamentos,0);
  assert.throws(()=>M.revisarPrevia(r,"ajustar",""));
  r=M.revisarPrevia(r,"ajustar","Explicite que haverá reavaliação.");
  assert.equal(r.estado.revisoes,1);assert.match(r.estado.resposta,/reavaliação/);assert.equal(r.pendente,true);
  r=M.revisarPrevia(r,"aprovada","Aprovo a minuta didática.");
  assert.equal(r.pendente,false);assert.equal(r.estado.arquivamentos,1);
  assert.deepEqual(r.estado.pareceres.map(p=>p.outcome),["ajustar","aprovada"]);
  assert.throws(()=>M.revisarPrevia(r,"aprovada","novamente"));
});
test("caminho não mostra arquivamento enquanto a revisão está pendente",()=>{
  assert.deepEqual(M.caminho("restrita",false),["registrar","conferir","classificar","restrita","equipe","revisao"]);
  assert.ok(M.caminho("publica").includes("arquivar"));
});
test("prévia salva não é modificada quando um parecer cria nova versão",()=>{
  const original=M.simular("M4","Um relato fictício longo para teste da revisão humana.",{restricao_formal:true});
  const novo=M.revisarPrevia(original,"ajustar","Uma nova orientação.");
  assert.equal(original.estado.pareceres.length,0);assert.equal(novo.estado.pareceres.length,1);
});
