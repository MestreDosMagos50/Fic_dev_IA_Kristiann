(function (raiz) {
  "use strict";
  const nomes = {publica:"Pública",tarja:"Com tarja",restrita:"Restrita"};
  const cenarios = {
    M4:{titulo:"Relatório que precisa de autorização",resumo:"Uma pessoa quer uma cópia de um relatório que tem uma restrição de acesso registrada. Antes de concluir a resposta, alguém precisa conferir e aprovar.",tipo:"restrita"},
    M2:{titulo:"Contrato que pode ser consultado",resumo:"Uma pessoa quer consultar um contrato público: o serviço contratado, o valor e a empresa responsável.",tipo:"publica"},
    M3:{titulo:"Processo com dados de outras pessoas",resumo:"Uma pessoa quer uma cópia de um processo. Alguns anexos contêm dados bancários de outras pessoas e precisam ser protegidos.",tipo:"tarja"}
  };
  function roteiro(registro) {
    const e=registro.estado, real=e.motor==='openai';
    const passos=[
      {titulo:"O pedido foi recebido",icone:"✉",texto:"O atendimento guardou a solicitação e criou um número para acompanhá-la.",exemplo:"Assim podemos encontrar este mesmo pedido depois, sem começar tudo de novo."},
      {titulo:"Conferimos as informações",icone:"✓",texto:"Verificamos se havia informação suficiente para continuar. Também usamos os fatos já conferidos sobre o documento.",exemplo:"Neste exercício, essas informações já vieram preenchidas. Você não precisou configurar nada."},
      {titulo:"Escolhemos o tipo de atendimento",icone:"↗",texto:({publica:"O documento pode ser consultado. Por isso, o pedido segue para uma resposta sobre a cópia pública.",tarja:"O documento contém dados de outras pessoas. A resposta precisa explicar que esses dados devem ser escondidos na cópia.",restrita:"Há uma restrição de acesso registrada. A resposta precisa de mais cuidado e deve ser conferida por uma pessoa."})[e.ramo],exemplo:e.modo_classificacao==='modelo'?"Aqui a IA analisou o pedido para escolher o caminho.":"Como os fatos sobre o documento já eram conhecidos, o programa pôde escolher sem perguntar à IA."},
      {titulo:"Preparamos uma resposta",icone:"▤",texto:real&&e.ramo==='restrita'?"Um assistente analisou as condições de acesso. Depois, outro preparou a resposta usando essa análise.":real?"O sistema preparou uma resposta para o caminho escolhido. Neste caso, usamos um texto pronto.":"Usamos uma resposta pronta de demonstração para você entender o atendimento. Nenhuma IA foi consultada.",exemplo:"O próximo passo é ler o texto da resposta."}
    ];
    if(e.ramo==='restrita')passos.push({titulo:registro.pendente?"Precisamos da sua decisão":"A decisão ficou registrada",icone:"◎",texto:registro.pendente?"O atendimento parou para você conferir a resposta. Você pode aprovar ou pedir uma alteração. Ele só conclui essa etapa depois da aprovação.":"A resposta já foi aprovada neste exercício. Você pode ler o texto e consultar o histórico das alterações.",exemplo:registro.pendente?"Na próxima tela, você vai ver os dois botões. Não há uma escolha escondida.":"Os pareceres e a versão final permanecem no registro do pedido."});
    return passos;
  }
  const etapas = {
    registrar:["Registrar o protocolo","Uma partida cria a identificação do pedido. Ela não precisa consultar um modelo.","@start()"],
    conferir:["Conferir antes de continuar","Outra partida verifica os requisitos em código. A classificação aguarda as duas partidas.","and_(registrar, conferir)"],
    classificar:["Escolher um único caminho","O roteador devolve um dos três rótulos. A regra decide pelos metadados; o modelo interpreta esses mesmos fatos.","@router(and_(...))"],
    publica:["Preparar a entrega pública","O pedido segue para uma minuta de encaminhamento. A versão do acervo ainda precisa ser conferida.","@listen('publica')"],
    tarja:["Preparar a cópia com tarja","O caminho sinaliza a necessidade de proteger dados pessoais. Este laboratório não edita o PDF.","@listen('tarja')"],
    restrita:["Conferir a restrição","A decisão formal informada leva ao caminho que exige análise e revisão. Metadados insuficientes também chegam aqui.","@listen('restrita')"],
    equipe:["Uma equipe ocupa uma etapa","No modo OpenAI, a Crew analisa a conformidade e depois redige. No modo didático, um texto em código permite explorar o percurso sem API.","Crew(process=Process.sequential)"],
    revisao:["A decisão é sua","Aprovar permite arquivar a minuta. Pedir ajuste volta à redação, mantendo o histórico. O padrão conservador é ajustar.","@human_feedback(emit=['aprovada','ajustar'])"],
    arquivar:["Guardar o que aconteceu","or_ reúne os caminhos e persist salva o estado. O painel lê o SQLite para confirmar a gravação.","@persist() · @listen(or_(...))"]
  };
  function classificar(d) {
    if (d.restricao_formal) return "restrita";
    if (d.contem_dados_pessoais) return "tarja";
    if (d.publicavel) return "publica";
    return "restrita";
  }
  function escapar(v) { return String(v ?? "").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c])); }
  function caminho(ramo,arquivado=true) {
    const r=["registrar","conferir","classificar",ramo];
    if (ramo==="restrita") r.push("equipe","revisao");
    if (arquivado) r.push("arquivar");
    return r;
  }
  function status(nome) {
    return ({novo:"Novo",minuta_preparada:"Resposta preparada",aguardando_assinatura:"Precisa da sua aprovação",aprovada_localmente:"Resposta aprovada",aprovada_em_simulacao:"Aprovação simulada"})[nome] || nome;
  }
  function simular(caso,texto,documento) {
    const ramo=classificar(documento);
    const id=raiz.crypto?.randomUUID?.() || `previa-${Date.now()}`;
    const protocolo="PREVIA-"+id.slice(0,8);
    const respostas={publica:"Olá! Seu pedido de cópia do contrato pode seguir para atendimento. A equipe responsável vai conferir a versão pública do documento antes de preparar a cópia.",tarja:"Olá! Podemos preparar uma cópia do processo, mas alguns anexos contêm dados pessoais de outras pessoas. Esses dados precisam ser escondidos antes de disponibilizar a cópia.",restrita:"Olá! Seu pedido envolve um documento com uma restrição de acesso registrada. A pessoa responsável precisa conferir essa restrição antes de decidir sobre a entrega. O acesso poderá ser reavaliado. A pessoa responsável poderá orientar como pedir uma nova análise."};
    return {previa:true,pendente:ramo==="restrita",chamadas_http:0,sqlite_conferido:false,
      criado_em:new Date().toISOString(),estado:{id,protocolo,caso_id:caso,texto,documento,motor:"previa",
        ramo,classificacao:ramo,modo_classificacao:"regra",resposta:respostas[ramo],
        status:ramo==="restrita"?"aguardando_assinatura":"minuta_preparada",revisoes:0,pareceres:[],
        trilha:["registrar","conferir","classificar:"+ramo,ramo==="restrita"?"redigir_restricao":ramo,...(ramo==="restrita"?[]:["arquivar"])],arquivamentos:ramo==="restrita"?0:1}};
  }
  function revisarPrevia(registro,decisao,parecer) {
    const r=JSON.parse(JSON.stringify(registro)),e=r.estado;
    if (!r.previa || !r.pendente) throw new Error("O pedido não tem revisão pendente na prévia.");
    if (!["aprovada","ajustar"].includes(decisao)) throw new Error("Decisão inválida.");
    if (decisao==="ajustar" && !parecer.trim()) throw new Error("Descreva o ajuste desejado.");
    e.pareceres.push({outcome:decisao,feedback:parecer || "Aprovo a minuta nesta prévia.",timestamp:new Date().toISOString(),origem:"prévia no navegador",output:e.resposta});
    if (decisao==="ajustar") {e.revisoes++;e.resposta+="\n\nComplemento solicitado nesta demonstração: "+parecer;e.trilha.push("registrar_ajuste","redigir_restricao");}
    else {e.status="aprovada_localmente";e.arquivamentos=1;e.trilha.push("confirmar_aprovacao","arquivar");r.pendente=false;}
    return r;
  }
  const api={nomes,cenarios,roteiro,etapas,classificar,escapar,caminho,status,simular,revisarPrevia};
  raiz.LabModelo=api;
  if (typeof module!=="undefined" && module.exports) module.exports=api;
})(typeof window!=="undefined"?window:globalThis);
