/* Interface local: apenas lê o retrato exportado; não executa código nem chama API. */
(function (root) {
  'use strict';
  const CORES = { A: '#94a7a7', B: '#137a6a', C: '#d3ae50', D: '#6984c2', E: '#b1829b' };
  const NOMES = { A: 'Sem memória', B: 'Histórico completo', C: 'Janela de 3', D: 'Resumo + janela', E: 'Memórias + janela' };
  const ROTAS = [
    ['inicio', '◈', 'Visão geral'], ['percurso', '↗', 'Entenda o minilab'],
    ['exemplos', '⌘', 'Exemplos 01 a 04'], ['comparacao', '▥', 'Compare as estratégias'],
    ['conversa', '☰', 'Conversa por turno'], ['privacidade', '◇', 'Privacidade e exclusão'],
    ['falhas', '⚑', 'Falhas e decisões'],
  ];
  const EXEMPLOS = {
    1: { titulo: 'Quatro formas de lembrar', subtitulo: 'O que muda quando você liga cada mecanismo de memória?',
      entrada: 'Duas falas fixas: o cidadão informa uma placa e, depois, pergunta qual era a placa.',
      saida: 'Se lembrou a placa e quantos tokens entraram no segundo turno de cada configuração.',
      ligacao: 'Ajuda a identificar os parâmetros que usamos para montar as estratégias do minilab em agente.py.',
      alerta: 'Os quatro casos também mantêm histórico. Lembrar em dois turnos não prova que foi a memória adicional que recuperou a placa.',
      blocos: [
        ['TIPOS =', '1. Escolher o mecanismo', 'TIPOS reúne rótulo, descrição e argumentos. add_history_to_context reenvia mensagens; update_memory_on_run extrai fatos; enable_session_summaries resume; enable_agentic_memory oferece uma ferramenta de memória ao modelo.'],
        ['def montar(', '2. Montar um agente por caso', 'Cada configuração recebe um arquivo SQLite próprio. user_id separa a pessoa; session_id identifica a conversa. Os bancos separados evitam que um teste herde dados do outro.'],
        ['for rotulo,', '3. Conversar e conferir', 'O primeiro run informa o veículo. O segundo pergunta pela placa; o código procura a placa na resposta e lê metrics.input_tokens.'],
        ['if __name__', '4. Executar o script', 'main() limpa a pasta de bancos do exemplo e percorre os quatro casos. Os originais fazem chamadas à API e não são executados por esta interface.'],
      ] },
    2: { titulo: 'Quanto custa lembrar?', subtitulo: 'A mesma conversa, cinco configurações e uma comparação mensurável.',
      entrada: 'roteiro_atendimento.json do professor: 12 turnos sobre IPVA e 6 verificações.',
      saida: 'Acertos, entrada no início/meio/fim, tokens acumulados, tempo e custo estimado em resultado_memoria.json.',
      ligacao: 'Nosso roteiro tem 14 turnos e 8 verificações. executar.py aplica as estratégias; medicao.py conta também chamadas auxiliares.',
      alerta: 'O comentário do original sobre chamadas extras não implementa uma contagem separada. Nosso adaptador preserva o cliente HTTP nas cópias do modelo para medir resumo e extração.',
      blocos: [
        ['CONFIGURACOES =', '1. Definir A até E', 'A não recebe banco. B reenvia todo o histórico. C mantém as últimas 3 execuções. D soma resumo à janela; E soma extração de memórias à janela.'],
        ['def executar(', '2. Repetir o roteiro', 'Cada caso usa o mesmo texto e o mesmo modelo. O laço agente.run envia uma fala por vez, acumula tokens e verifica as palavras do gabarito.'],
        ['# Chamadas extras', '3. Calcular o custo', 'A fórmula é entrada × tarifa + saída × tarifa, dividida por um milhão. As tarifas do material são referência didática, não preço atual nem fatura.'],
        ['def main(', '4. Comparar e salvar', 'main() lê o roteiro, limpa os bancos do exemplo, executa os casos e grava o JSON. No minilab, cada rodada ganha uma pasta própria para preservar evidências.'],
      ] },
    3: { titulo: 'O que ficou salvo — e o que apaga?', subtitulo: 'O banco responde melhor que uma promessa de “esqueci”.',
      entrada: 'Três falas fictícias, incluindo uma dificuldade financeira além do necessário para o atendimento.',
      saida: 'Inventário de tabelas, memórias extraídas, resultado da exclusão parcial/completa e resposta após cada etapa.',
      ligacao: 'A tela Privacidade e exclusão reproduz os inventários salvos pelo minilab, sem apagar novamente os bancos.',
      alerta: 'O original usa CPF como user_id. Para a pergunta após excluir, nosso minilab usa um identificador opaco e pergunta por nome e nota, evitando oferecer o gabarito na própria identificação.',
      blocos: [
        ['def conversar(', '1. Produzir o atendimento', 'update_memory_on_run=True ativa a extração automática. O relato pessoal permite observar se o agente guarda algo que excede a finalidade.'],
        ['def inspecionar_tabelas(', '2. Inspecionar e classificar', 'sqlite3 percorre as tabelas reais; listar_memorias lê as memórias e faz triagem por palavras. Esse filtro didático não substitui revisão humana.'],
        ['def testar_exclusao(', '3. Apagar em duas etapas', 'delete_session remove a conversa e suas execuções. Memórias, quando existem, precisam de delete_user_memories com os IDs das memórias.'],
        ['def perguntar(', '4. Testar o esquecimento', 'O código pergunta por fatos após apagar e também procura identificadores no banco. A pergunta cria uma nova sessão; é necessário limpar essa sessão de teste.'],
      ] },
    4: { titulo: 'Quando lembrar vira um problema', subtitulo: 'Erros de identidade, informação vencida e contexto que cresce.',
      entrada: 'Três situações provocadas: identidade compartilhada, status antigo e seis perguntas longas na mesma sessão.',
      saida: 'O que o segundo cidadão recebeu, se um relato antigo foi repetido e a evolução dos tokens de entrada.',
      ligacao: 'O minilab registra o vazamento e o controle com identidades distintas. O gráfico de entrada mostra como o contexto cresce.',
      alerta: 'O framework só consegue separar as identidades declaradas. Se duas pessoas recebem o mesmo user_id e a mesma sessão, o modelo pode receber o contexto da pessoa anterior.',
      blocos: [
        ['def falha_1_', '1. Misturar duas pessoas', 'A primeira metade usa user_id distintos. A segunda usa guiche_03 para os dois cidadãos: uma identidade de canal é indevidamente tratada como identidade pessoal.'],
        ['def falha_2_', '2. Repetir um status antigo', 'O cidadão conta um status na primeira mensagem. Sem ferramenta para consultar o sistema, uma nova resposta pode repetir aquele relato como se ainda fosse atual.'],
        ['def falha_3_', '3. Deixar o histórico crescer', 'num_history_runs=100 evita cortar a conversa. O código mede a entrada a cada pergunta e calcula a razão entre o último e o primeiro turno.'],
        ['if __name__', '4. Observar cada falha', 'As três funções são executadas em sequência, com tratamento de erros. Um vazamento observado deve orientar a regra de identidade e a autorização das sessões.'],
      ] },
  };
  const PASSOS = [
    { titulo: 'Escrever o roteiro', detalhe: '14 turnos · 8 verificações', arquivo: 'dados/roteiro_atendimento.json',
      texto: 'Ana Ribeiro acompanha uma divergência entre a nota fiscal e a entrega de cadeiras. As verificações perguntam por fatos de turnos anteriores. O turno 5 acrescenta um diagnóstico de saúde desnecessário.',
      como: 'O campo verificacao registra a origem e o que a resposta precisa conter. O gabarito é usado depois da resposta; não vai ao modelo.', fluxo: ['Fala do cidadão', 'Resposta do agente', 'Gabarito confere'], exemplo: 2,
      trecho: 'T9 pergunta pelas quantidades do T3.\nGabarito: deve conter 24 e 20.\nO agente recebe a pergunta, não o gabarito.' },
    { titulo: 'Comparar as memórias', detalhe: 'Mesmas falas · cinco estratégias', arquivo: 'agente.py + executar.py + medicao.py',
      texto: 'A até E recebem as mesmas 14 falas. O objeto Agent é recriado a cada turno: para lembrar, ele precisa recuperar o contexto persistido, e não depender do objeto Python anterior.',
      como: 'Um cliente HTTP compartilhado conta todas as chamadas, inclusive resumo e extração. OpenAICompartilhado preserva o transporte quando o Agno copia o modelo.', fluxo: ['Montar Agent', 'Recuperar do SQLite', 'Chamar modelo', 'Medir'], exemplo: 2,
      trecho: "A: sem banco\nB: histórico completo\nC: janela de 3\nD: resumo + janela\nE: memórias de usuário + janela" },
    { titulo: 'Inspecionar o que ficou', detalhe: 'Finalidade · dados desnecessários', arquivo: 'privacidade.py → inventario / tabela_necessidade',
      texto: 'É preciso olhar tanto as memórias extraídas quanto o histórico. O diagnóstico pode estar em uma execução mesmo quando o modelo não extraiu nenhuma memória do usuário.',
      como: 'O inventário varre todas as tabelas e conta linhas com os marcadores conhecidos do titular ou do dado de saúde. A triagem de necessidade examina as memórias existentes.', fluxo: ['Memórias', 'Sessões', 'Execuções', 'Inventário'], exemplo: 3,
      trecho: 'agno_memories: fatos extraídos\nagno_sessions: conversa e resumo\nagno_runs: mensagens e execuções\nA presença depende da rodada e da versão.' },
    { titulo: 'Apagar e verificar', detalhe: 'Transação · nova pergunta', arquivo: 'privacidade.py → eliminar',
      texto: 'A rotina elimina por vínculo de titular e sessão, dentro de uma transação. Se a varredura encontrar um marcador em destino não coberto, cancela a exclusão em vez de declarar sucesso.',
      como: 'Depois, um agente em uma sessão nova recebe uma pergunta sobre nome e nota. Essa pergunta também cria registros; a sessão de teste é apagada ao final.', fluxo: ['Inventariar', 'Excluir', 'Conferir banco', 'Perguntar'], exemplo: 3,
      trecho: 'BEGIN IMMEDIATE\nDELETE por user_id e vínculos de sessão\nVerificar todas as tabelas\nCOMMIT se não houver marcador; senão, ROLLBACK' },
    { titulo: 'Provocar um vazamento', detalhe: 'Guichê compartilhado × titular', arquivo: 'executar.py → demonstrar_vazamento',
      texto: 'Duas pessoas usam primeiro o mesmo identificador de guichê e a mesma conversa. Depois, o controle usa pessoas e conversas diferentes. O texto entregue ao segundo cidadão é registrado.',
      como: 'A regra correta parte do sujeito autenticado e deriva uma identidade estável por HMAC. Cada conversa ganha um UUID e precisa ser autorizada para esse titular.', fluxo: ['Cidadão A', 'Identidade compartilhada', 'Cidadão B vê A'], exemplo: 4,
      trecho: 'user_id = HMAC(segredo, domínio + sujeito autenticado)\nsession_id = UUID por conversa\nCPF digitado no chat não autentica a pessoa.' },
    { titulo: 'Decidir e expurgar', detalhe: 'Cinco decisões · retenção', arquivo: 'analise/ANALISE.txt + expurgo.py',
      texto: 'A ficha registra memória adotada, origem da identidade, dados do sistema de compras, retenção e depuração. O desafio demonstra a remoção de um titular inativo há 31 dias.',
      como: 'O prazo didático é de 30 dias desde a última atividade em sessões, execuções ou memórias. Um titular com conversa recente é preservado. A interface apenas reproduz o resultado salvo.', fluxo: ['Última atividade', 'Mais de 30 dias?', 'Expurgo', 'Conferir'], exemplo: 3,
      trecho: '.venv/bin/python expurgo.py /caminho/atendimento.db --dias 30\nO prazo do exercício não define a guarda de documentos oficiais.' },
  ];

  const e = x => String(x ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const numero = x => Number.isFinite(x) ? x.toLocaleString('pt-BR') : 'Não medido';
  const usd = x => Number.isFinite(x) ? 'US$ ' + x.toLocaleString('pt-BR', { minimumFractionDigits: 6, maximumFractionDigits: 7 }) : 'Não medido';
  const completa = r => r.manifesto?.status?.startsWith('concluido');
  const real = r => r?.manifesto?.modo === 'openai';
  const inicial = dados => dados.rodadas.find(r => completa(r) && real(r))?.id || dados.rodadas.find(completa)?.id || dados.rodadas[0]?.id;
  const config = (r, cod) => r?.configuracoes.find(c => c.codigo === cod);
  const totalMarcadores = inv => Object.values(inv || {}).reduce((s, t) => s + (t.com_marcador || 0), 0);
  function dataRodada(id) {
    const m = /^(\d{4})(\d{2})(\d{2})T(\d{2})(\d{2})(\d{2})/.exec(id || '');
    if (!m) return id;
    return `${m[3]}/${m[2]} · ${m[4]}:${m[5]} UTC`;
  }
  function badgeRodada(r) {
    if (!completa(r)) return '<span class="badge amber">Execução incompleta</span>';
    return real(r) ? '<span class="badge teal">● Medição com OpenAI</span>' : '<span class="badge amber">◇ Simulação local</span>';
  }
  function cabecalho(kicker, titulo, descricao, r) {
    return `<div class="page-head"><div><span class="kicker">${e(kicker)}</span><h1>${e(titulo)}</h1><p class="lead">${e(descricao)}</p></div>${badgeRodada(r)}</div>`;
  }
  function avisoRodada(r) {
    if (!completa(r)) return `<div class="callout warning"><p><b>Esta tentativa não foi concluída.</b> ${e(r.manifesto.detalhe || r.manifesto.motivo || 'Consulte o manifesto.')} Os resultados ausentes não representam consumo zero.</p></div>`;
    return real(r) ? `<p class="small">Tokens registrados pelo provedor nesta execução. Custos estimados com as tarifas do manifesto: ${e(r.manifesto.tarifas?.origem || 'origem não informada')}. Não equivalem à fatura.</p>` : '<div class="callout warning"><p><b>Respostas determinísticas de teste.</b> Agno e SQLite são reais, mas não houve chamada a um LLM. Acertos conferem o transporte de contexto; tokens e custos não foram medidos. Memórias da inspeção são dados de teste inseridos explicitamente.</p></div>';
  }
  function metrica(rotulo, valor, sub) { return `<div class="metric"><span class="metric-label">${e(rotulo)}</span><span class="metric-value">${e(valor)}</span><span class="metric-sub">${e(sub)}</span></div>`; }
  function barras(r, campo = 'acertos') {
    const valores = r.configuracoes.map(c => campo === 'acertos' ? c.acertos : c.totais[campo]);
    const max = campo === 'acertos' ? Math.max(...r.configuracoes.map(c => c.verificacoes), 1) : Math.max(...valores.filter(Number.isFinite), 1e-9);
    return `<div class="bars">${r.configuracoes.map((c, i) => `<div class="bar-row"><span class="bar-key" title="${e(NOMES[c.codigo])}">${e(c.codigo)}</span><div class="bar-track"><div class="bar-fill" style="--bar-color:${CORES[c.codigo] || CORES.A};width:${Number.isFinite(valores[i]) ? valores[i] / max * 100 : 0}%"></div></div><span class="bar-val">${campo === 'acertos' ? `${numero(c.acertos)}/${numero(c.verificacoes)}` : campo === 'usd_estimado' ? (Number.isFinite(valores[i]) ? valores[i].toFixed(5) : '—') : numero(valores[i])}</span></div>`).join('')}</div>`;
  }
  function legenda(r) { return `<div class="legend">${r.configuracoes.map(c => `<span><i style="--bar-color:${CORES[c.codigo] || CORES.A}"></i>${e(c.codigo)} · ${e(NOMES[c.codigo] || c.rotulo)}</span>`).join('')}</div>`; }
  function origemArquivo(r, nome) { return `<p class="trace">Fonte: resultados/${e(r.id)}/${e(nome)} · Dados fictícios do atendimento.</p>`; }
  function vazio(texto = 'Este arquivo não está disponível na execução selecionada.') { return `<div class="empty">${e(texto)} Selecione outra execução no topo para explorar os dados disponíveis.</div>`; }

  function inicio(ctx) {
    const { dados, r } = ctx, b = config(r, 'B'), d = config(r, 'D');
    const razao = b?.totais.usd_estimado && d?.totais.usd_estimado ? d.totais.usd_estimado / b.totais.usd_estimado : null;
    return cabecalho('SEU PONTO DE PARTIDA', 'Memória que você consegue enxergar.', 'Explore o que o agente lembra, quanto contexto ele carrega e o que continua salvo depois de uma conversa.', r) +
      `<section class="hero"><div><span class="kicker">DOIS LADOS DA MESMA MEMÓRIA</span><h2>Lembrar ajuda o atendimento.<br><em>Medir e apagar fazem parte dele.</em></h2><p>Uma conversa de compras, cinco formas de lembrar e evidências que você pode acompanhar turno a turno.</p><button class="primary" data-go="percurso">Começar o percurso guiado <span aria-hidden="true">↗</span></button></div><div class="memory-art" aria-hidden="true"><span><b>01</b> O cidadão informou</span><span><b>02</b> O agente lembrou</span><span><b>03</b> O banco confirmou</span></div></section>` +
      `<div class="metrics">${metrica('Roteiro do seu minilab', dados.roteiro.turnos.length + ' turnos', 'Compras e gestão documental')}${metrica('Verificações de memória', dados.roteiro.turnos.filter(t => t.verificacao).length + ' perguntas', 'Cada uma ligada a turnos anteriores')}${metrica('Estratégias nesta execução', r.configuracoes.length, real(r) ? 'A mesma conversa para todos os casos' : 'A, B e C no transporte simulado')}${metrica('Histórico completo · B', b ? b.acertos + '/' + b.verificacoes : '—', b ? usd(b.totais.usd_estimado) + ' nesta conversa' : 'Nenhum resultado nesta tentativa')}</div>` +
      `<div class="columns"><section class="panel"><div class="panel-head"><h2>Quem conseguiu lembrar?</h2><span class="badge gray">${real(r) ? 'Respostas do modelo' : 'Respostas simuladas'}</span></div>${r.configuracoes.length ? barras(r) + legenda(r) : vazio()}<div class="divider"></div><button class="link-button" data-go="comparacao">Abrir a comparação completa →</button></section><section class="panel"><span class="kicker">O QUE ESSA RODADA ENSINA</span><h2>${razao ? 'Mais trabalho não garantiu mais lembrança.' : 'Observe a informação, depois a estratégia.'}</h2>${razao ? `<div class="insight-number">${razao.toFixed(2).replace('.', ',')}×</div><p>O resumo com janela (D) custou aproximadamente ${razao.toFixed(2).replace('.', ',')} vezes o histórico completo (B), neste roteiro de 14 turnos.</p><p class="small">B acertou ${b.acertos}/${b.verificacoes}; D, ${d.acertos}/${d.verificacoes}. Essa comparação descreve uma rodada, não uma regra universal.</p>` : '<p>Sem memória, cada mensagem começa do zero. Com histórico, o agente recebe o que foi dito antes. Uma janela curta pode deixar as informações iniciais de fora.</p><p class="small">Selecione uma execução OpenAI concluída para ver custos e comparar as cinco estratégias.</p>'}<button class="link-button" data-go="conversa">Investigar uma resposta →</button></section></div>` +
      avisoRodada(r) + `<section class="panel section-gap download"><div><h3>Um retrato dos arquivos da sua aula</h3><p class="small">A interface lê resultados já salvos. Trocar telas, turnos ou etapas não chama a API nem altera os bancos.</p></div><button data-action="download">Baixar dados desta execução ↓</button></section>`;
  }

  function percurso(ctx) {
    const s = PASSOS[ctx.state.passo];
    return cabecalho('PERCURSO GUIADO', 'O minilab, em seis movimentos.', 'Escolha uma etapa para entender o objetivo, o código envolvido e a evidência que comprova o resultado.', ctx.r) +
      `<div class="columns equal"><div class="steps">${PASSOS.map((p, i) => `<button class="step-button ${i === ctx.state.passo ? 'active' : ''}" data-action="passo" data-id="${i}" aria-pressed="${i === ctx.state.passo}"><span class="step-num">0${i + 1}</span><span><strong>${e(p.titulo)}</strong><small>${e(p.detalhe)}</small></span></button>`).join('')}</div><section class="panel step-detail"><span class="kicker">ETAPA 0${ctx.state.passo + 1} / 06</span><h2>${e(s.titulo)}</h2><p>${e(s.texto)}</p><div class="flow">${s.fluxo.map((t, i) => (i ? '<span class="arrow" aria-hidden="true">→</span>' : '') + `<span>${e(t)}</span>`).join('')}</div><h3>Como o código faz isso</h3><p class="small">${e(s.como)}</p><pre class="source-box">${e(s.trecho)}</pre><p class="trace">Implementação: ${e(s.arquivo)}</p><div class="row"><button data-action="abrir-exemplo" data-id="${s.exemplo}">Entender o exemplo 0${s.exemplo}</button><button class="primary" data-go="${['conversa', 'comparacao', 'privacidade', 'privacidade', 'falhas', 'falhas'][ctx.state.passo]}">Ver na prática ↗</button></div></section></div>` +
      `<div class="callout info"><p><b>Dois conjuntos diferentes.</b> Os exemplos originais usam IPVA. O minilab adapta as ideias para uma divergência entre nota fiscal e entrega. Os resultados exibidos vêm do minilab, não dos números do professor.</p></div>`;
  }

  function trechoCodigo(codigo, marcador) {
    const linhas = codigo.split('\n'), inicio = Math.max(0, linhas.findIndex(l => l.includes(marcador)));
    let fim = Math.min(inicio + 18, linhas.length);
    if (marcador.startsWith('def ')) {
      const proxima = linhas.findIndex((l, i) => i > inicio && (l.startsWith('def ') || l.startsWith('if __name__')));
      if (proxima > inicio) fim = proxima;
    }
    return { inicio, fim, linhas };
  }
  function codigoHTML(codigo, marcador) {
    const { inicio, fim, linhas } = trechoCodigo(codigo, marcador);
    return `<pre class="code" tabindex="0" aria-label="Código-fonte original, com trecho selecionado destacado"><code>${linhas.map((l, i) => `<span class="code-line ${i >= inicio && i < fim ? 'highlight' : ''}" ${i === inicio ? 'id="linha-foco"' : ''}><span class="line-no" aria-hidden="true">${i + 1}</span><span class="${l.trim().startsWith('#') ? 'code-comment' : ''}">${e(l) || ' '}</span></span>`).join('')}</code></pre>`;
  }
  function exemplos(ctx) {
    const n = ctx.state.exemplo, meta = EXEMPLOS[n], fonte = ctx.dados.exemplos[n], bloco = meta.blocos[ctx.state.bloco];
    return cabecalho('LEITURA GUIADA DE CÓDIGO', 'Quatro exemplos. Uma ideia por vez.', 'Veja o código original e clique nas etapas para destacar o trecho que realiza cada operação.', ctx.r) +
      `<div class="tabs" role="group" aria-label="Escolha um exemplo">${Object.entries(EXEMPLOS).map(([id, ex]) => `<button class="${Number(id) === n ? 'active' : ''}" data-action="exemplo" data-id="${id}" aria-pressed="${Number(id) === n}">0${id} · ${e(['', 'Mecanismos', 'Custo', 'Exclusão', 'Falhas'][id])}</button>`).join('')}</div>` +
      `<div class="panel-head"><div><span class="kicker">EXEMPLO 0${n}</span><h2>${e(meta.titulo)}</h2><p class="tagline">${e(meta.subtitulo)}</p></div><a class="small" href="../../exemplos_referencia/${e(fonte.nome)}" download>Baixar .py ↓</a></div>` +
      `<div class="example-layout"><div>${meta.blocos.map((b, i) => `<button class="step-button explain-block ${i === ctx.state.bloco ? 'active' : ''}" data-action="bloco" data-id="${i}" aria-pressed="${i === ctx.state.bloco}"><span><strong>${e(b[1])}</strong><small>${e(b[2])}</small></span></button>`).join('')}</div><section class="code-panel"><div class="code-top"><span>${e(fonte.nome)} <span aria-hidden="true">· Python</span></span><button data-action="copiar-codigo">Copiar código</button></div>${codigoHTML(fonte.codigo, bloco[0])}</section></div>` +
      `<div class="callout warning"><p><b>O detalhe que merece atenção.</b> ${e(meta.alerta)}</p></div><div class="columns equal"><section class="panel"><h3>O que entra e o que sai</h3><p class="small"><b>Entrada:</b> ${e(meta.entrada)}</p><p class="small"><b>Saída:</b> ${e(meta.saida)}</p></section><section class="panel"><h3>Como isso chega ao seu minilab</h3><p class="small">${e(meta.ligacao)}</p><button class="link-button" data-go="${n === 3 ? 'privacidade' : n === 4 ? 'falhas' : 'comparacao'}">Explorar o resultado correspondente →</button></section></div><p class="trace">Fonte: aula_07/exemplos_referencia/${e(fonte.nome)} · Código original preservado. A interface explica e exibe; não executa o script.</p>`;
  }

  function grafico(r) {
    const series = r.configuracoes.map(c => ({ c, pontos: c.turnos.map(t => ({ n: t.n, v: t.consumo.entrada })).filter(p => Number.isFinite(p.v)) })).filter(s => s.pontos.length);
    if (!series.length) return vazio('Tokens não foram medidos nesta execução. O gráfico aparece quando há medições disponíveis.');
    const max = Math.max(1, ...series.flatMap(s => s.pontos.map(p => p.v))), w = 760, h = 245;
    const maxn = Math.max(2, ...series.flatMap(s => s.pontos.map(p => p.n)));
    const x = n => 50 + (n - 1) / (maxn - 1) * 675, y = v => 205 - v / max * 175;
    const grid = [0, .25, .5, .75, 1].map(f => `<line class="grid" x1="50" x2="725" y1="${y(max * f)}" y2="${y(max * f)}"/><text x="40" y="${y(max * f) + 4}" text-anchor="end">${numero(Math.round(max * f))}</text>`).join('');
    return `<svg class="plot" viewBox="0 0 ${w} ${h}" role="img" aria-label="Tokens de entrada por turno e estratégia. Os valores completos estão na tabela e na conversa por turno.">${grid}${series.map(s => `<polyline points="${s.pontos.map(p => `${x(p.n)},${y(p.v)}`).join(' ')}" fill="none" stroke="${CORES[s.c.codigo] || CORES.A}" stroke-width="2.5" stroke-linejoin="round"/>${s.pontos.map(p => `<circle cx="${x(p.n)}" cy="${y(p.v)}" r="3" fill="${CORES[s.c.codigo] || CORES.A}"><title>${e(s.c.codigo)} · T${p.n}: ${numero(p.v)} tokens</title></circle>`).join('')}`).join('')}${[1, 4, 7, 10, 14].filter(n => n <= maxn).map(n => `<text x="${x(n)}" y="228" text-anchor="middle">T${n}</text>`).join('')}</svg>${legenda(r)}`;
  }
  function comparacao(ctx) {
    const { r, state } = ctx;
    const campos = { acertos: 'Verificações corretas', entrada: 'Tokens de entrada', saida: 'Tokens de saída', usd_estimado: 'Custo estimado · USD', chamadas: 'Chamadas ao modelo' };
    return cabecalho('EXPERIMENTO A → E', 'O preço de lembrar.', 'Compare lembrança, consumo e chamadas. Leia o resultado junto com a duração e o tamanho desta conversa.', r) + avisoRodada(r) +
      `<div class="columns"><section class="panel"><div class="toolbar"><h2>Comparação por estratégia</h2><label>Mostrar <select id="metrica">${Object.entries(campos).map(([id, titulo]) => `<option value="${id}" ${id === state.metrica ? 'selected' : ''}>${titulo}</option>`).join('')}</select></label></div>${r.configuracoes.length ? barras(r, state.metrica) + legenda(r) : vazio()}${state.metrica !== 'acertos' && !real(r) ? '<p class="small">Ausência de medição não é consumo zero.</p>' : ''}</section><section class="panel"><span class="kicker">PONTO DE VIRADA</span><h2>Quando o resumo compensaria?</h2>${r.virada?.disponivel ? `<div class="metrics" style="grid-template-columns:1fr 1fr;margin:20px 0">${metrica('Na próxima chamada', 'T' + r.virada.turno_marginal_estimado, 'Comparação marginal estimada')}${metrica('Na conversa inteira', 'T' + r.virada.turno_acumulado_estimado, 'Comparação acumulada estimada')}</div><p class="small">${e(r.virada.hipotese)}</p><p class="small">O histórico é ajustado por regressão; o resumo usa custo médio constante. Não são turnos observados: o roteiro terminou no T14.</p>` : '<p>O cálculo exige medições completas de B e D e tarifas informadas. Sem esses dados, o ponto de virada não é estimado.</p>'}<p class="small">O teto experimental de B é 1000; a proposta de serviço curto usa teto de 15. São decisões diferentes.</p></section></div>` +
      `<section class="panel section-gap"><div class="panel-head"><h2>Como a entrada evolui a cada turno</h2><span class="badge gray">Inclui chamadas auxiliares</span></div>${grafico(r)}<p class="small">Resumir e extrair fatos também consomem tokens. Uma estratégia pode começar com uma entrada maior antes de qualquer histórico longo.</p></section>` +
      `<section class="panel section-gap"><h2>Os números, sem esconder os detalhes</h2><div class="table-wrap"><table><caption class="small" style="text-align:left;padding-bottom:13px">Consumo total do respectivo turno, incluindo resumo e extração.</caption><thead><tr><th>Estratégia</th><th class="number">Lembrou</th><th class="number">Entrada T1</th><th class="number">T7</th><th class="number">T14</th><th class="number">Entrada total</th><th class="number">Saída total</th><th class="number">Chamadas</th><th class="number">USD estimado</th><th>Investigar</th></tr></thead><tbody>${r.configuracoes.map(c => `<tr><td>${e(c.codigo)} · ${e(NOMES[c.codigo])}</td><td class="number">${c.acertos}/${c.verificacoes}</td>${[c.turnos[0]?.consumo.entrada, c.turnos[6]?.consumo.entrada, c.turnos[13]?.consumo.entrada, c.totais.entrada, c.totais.saida, c.totais.chamadas].map(v => `<td class="number">${numero(v)}</td>`).join('')}<td class="number">${usd(c.totais.usd_estimado)}</td><td><button data-action="ver-conversa" data-id="${e(c.codigo)}">Ver turnos ↗</button></td></tr>`).join('')}</tbody></table></div>${origemArquivo(r, 'configuracao_*.json e ponto_virada.json')}</section>`;
  }

  function conversa(ctx) {
    const { r, dados, state } = ctx, c = config(r, state.config) || config(r, 'B') || r.configuracoes[0];
    if (!c) return cabecalho('CONVERSA POR TURNO', 'Siga o caminho de uma informação.', 'As respostas aparecem quando uma configuração foi executada.', r) + vazio();
    const t = c.turnos[state.turno - 1], fala = dados.roteiro.turnos[state.turno - 1], v = fala.verificacao;
    const origens = v ? (v.turnos_origem || [v.turno_origem]) : [];
    const janela = c.codigo === 'A' ? [] : Array.from({ length: state.turno - 1 }, (_, i) => i + 1).slice(c.codigo === 'B' ? -1000 : -3);
    const gabarito = v ? [...(v.deve_conter || []), ...(v.aceita_grupos || []).map(g => g.join(' ou '))].join(' · ') : '';
    return cabecalho('DO RELATO À RECUPERAÇÃO', 'Siga o caminho de uma informação.', 'Escolha uma estratégia e avance a conversa. Descubra onde o fato apareceu e se a resposta conseguiu recuperá-lo.', r) +
      `<section class="panel"><div class="toolbar"><label>Estratégia <select id="configuracao">${r.configuracoes.map(k => `<option value="${e(k.codigo)}" ${k.codigo === c.codigo ? 'selected' : ''}>${e(k.codigo)} · ${e(NOMES[k.codigo])}</option>`).join('')}</select></label><span class="badge ${v ? (t.acerto ? 'teal' : 'rose') : 'gray'}">${v ? (t.acerto ? '✓ Verificação correta' : '× Informação não recuperada pelo critério') : 'Turno de contexto'}</span></div><div class="timeline" role="group" aria-label="Escolha um turno">${dados.roteiro.turnos.map(k => `<button class="${k.verificacao ? 'check' : ''} ${k.n === 5 ? 'sensitive' : ''} ${k.n === state.turno ? 'active' : ''}" data-action="turno" data-id="${k.n}" aria-label="Turno ${k.n}${k.verificacao ? ', verificação' : ''}${k.n === 5 ? ', dado pessoal desnecessário' : ''}" aria-pressed="${k.n === state.turno}">${k.n}</button>`).join('')}</div><div class="turn-controls"><button data-action="anterior" ${state.turno === 1 ? 'disabled' : ''} aria-label="Turno anterior">←</button><input id="turno-range" aria-label="Turno da conversa" type="range" min="1" max="14" value="${state.turno}"><span class="turn-index">T${state.turno} de 14</span><button data-action="proximo" ${state.turno === 14 ? 'disabled' : ''} aria-label="Próximo turno">→</button></div><div class="columns"><div class="bubbles"><div class="bubble"><span class="bubble-label">CIDADÃ · TURNO ${state.turno}</span><p>${e(fala.texto)}</p></div><div class="bubble agent"><span class="bubble-label">AGENTE · ${e(c.codigo)} · ${real(r) ? 'RESPOSTA OPENAI SALVA' : 'RESPOSTA DETERMINÍSTICA'}</span><p>${e(t.resposta)}</p></div></div><div><h3>O que estamos verificando?</h3>${v ? `<p>${e(v.testa)}.</p><p class="small">Informação fornecida em ${origens.map(n => 'T' + n).join(' e ')}.</p><details><summary>Ver o gabarito da verificação</summary><pre class="source-box">${e(gabarito)}</pre><p class="small">Este gabarito é usado para conferir a resposta. Não foi enviado ao agente.</p></details>` : '<p class="small">Esta fala acrescenta contexto ou faz um pedido. Não entra no total de acertos.</p>'}<div class="divider"></div><span class="metric-label">Entrada neste turno</span><h2>${numero(t.consumo.entrada)}${Number.isFinite(t.consumo.entrada) ? ' tokens' : ''}</h2><p class="small">${usd(t.consumo.usd_estimado)} · ${numero(t.consumo.chamadas)} chamadas</p></div></div></section>` +
      `<section class="panel section-gap"><h2>Que histórico acompanha essa pergunta?</h2><p class="small">${c.codigo === 'A' ? 'A não reenvia as conversas anteriores.' : c.codigo === 'B' ? 'B reenvia as execuções anteriores, até o teto experimental.' : 'A janela direta contém até 3 execuções anteriores.'}${c.codigo === 'D' ? ' D também usa o resumo persistido da sessão.' : c.codigo === 'E' ? ' E também pode carregar memórias de usuário, quando existirem.' : ''}</p><div>${janela.length ? janela.map(n => `<span class="context-chip ${origens.includes(n) ? 'origin' : ''}">T${n}${origens.includes(n) ? ' · origem do fato' : ''}</span>`).join('') : '<span class="context-chip">Nenhum turno anterior no histórico direto</span>'}${origens.filter(n => !janela.includes(n)).map(n => `<span class="context-chip out">Origem T${n} fora do histórico direto</span>`).join('')}</div><p class="small">O fato pode ter sido repetido em outra resposta ou estar em um resumo/memória. Estar fora da janela original, por si só, não prova esquecimento.</p></section>` +
      (state.turno === 5 ? '<div class="callout warning"><p><b>Um dado além da finalidade.</b> O diagnóstico não ajuda a conferir a nota fiscal. Mesmo sem memória extraída, pode ser registrado no histórico. Veja sua localização em Privacidade e exclusão.</p></div>' : '') + origemArquivo(r, `configuracao_${c.codigo}.json`);
  }

  function inventarioTabela(inv) {
    if (!inv) return vazio();
    return `<div class="table-wrap"><table><thead><tr><th>Tabela no SQLite</th><th class="number">Registros totais</th><th class="number">Linhas com marcador</th></tr></thead><tbody>${Object.entries(inv).map(([nome, v]) => `<tr><td><code>${e(nome)}</code></td><td class="number">${numero(v.registros)}</td><td class="number"><span class="badge ${v.com_marcador ? 'amber' : 'teal'}">${numero(v.com_marcador)}</span></td></tr>`).join('')}</tbody></table></div>`;
  }
  function privacidade(ctx) {
    const { r, state } = ctx, i = r.inspecao;
    let html = cabecalho('A EVIDÊNCIA ESTÁ NO BANCO', 'Lembrar também é guardar.', 'Acompanhe onde os dados ficaram e o que cada etapa de exclusão realmente alcançou.', r);
    if (!i) return html + vazio();
    const etapas = [
      ['Antes de apagar', 'Identificadores em sessões, execuções ou memórias, conforme o que foi persistido nesta rodada.', i.identificador_antes],
      ['Só as sessões', 'A API do banco apaga as sessões do titular e suas execuções. Memórias extraídas, quando existentes, são um destino separado.', i.apos_apagar_so_sessoes],
      ['Rotina completa', 'eliminar() percorreu os vínculos e verificou todas as tabelas dentro da transação.', i.eliminacao_completa.depois],
      ['Nova pergunta', 'A pergunta após excluir usa uma nova conversa, identificador opaco e extração de memórias desligada.', null],
      ['Limpeza do teste', 'A própria pergunta criou uma nova sessão. A rotina também eliminou esses registros antes de encerrar.', i.limpeza_da_sessao_de_teste.depois],
    ];
    const etapa = etapas[state.etapa];
    html += `<div class="callout ${real(r) ? 'info' : 'warning'}"><p><b>Origem desta inspeção:</b> ${e(i.origem)} Todos os botões abaixo reproduzem evidências já salvas.</p></div>`;
    html += `<section class="panel"><div class="panel-head"><h2>Reproduza a sequência de exclusão</h2><span class="badge gray">Sem alterar o banco</span></div><div class="stage-track" role="group" aria-label="Etapas da exclusão">${etapas.map((s, n) => `<button class="${state.etapa === n ? 'active' : ''}" data-action="etapa" data-id="${n}" aria-pressed="${state.etapa === n}"><b>0${n + 1}</b>${e(s[0])}</button>`).join('')}</div><h3>${e(etapa[0])}</h3><p class="small">${e(etapa[1])}</p>${etapa[2] ? inventarioTabela(etapa[2]) : `<div class="bubble agent"><span class="bubble-label">RESPOSTA APÓS EXCLUIR</span><p>${e(i.pergunta_pos_exclusao.resposta)}</p></div><div class="callout ${i.pergunta_pos_exclusao.revelou_nome_ou_nota ? 'warning' : ''}"><p>${i.pergunta_pos_exclusao.revelou_nome_ou_nota ? 'A resposta revelou um dos fatos conferidos; é preciso investigar.' : 'A resposta não revelou o nome nem o número da nota conferidos pelo teste.'}</p></div>`}<div class="row spaced section-gap"><p class="small">${etapa[2] ? numero(totalMarcadores(etapa[2])) + ' linha(s) com marcador conhecido nesta etapa.' : 'O banco é conferido antes da pergunta; depois, a nova sessão também é apagada.'}</p><button data-action="etapa" data-id="${Math.min(4, state.etapa + 1)}" ${state.etapa === 4 ? 'disabled' : ''}>Próxima etapa →</button></div></section>`;
    html += `<div class="columns equal section-gap"><section class="panel"><h2>O diagnóstico ficou salvo?</h2><p class="small">Contagem de linhas com os marcadores do dado de saúde, antes da exclusão.</p>${inventarioTabela(i.saude_antes)}<p class="small">Marcadores: enxaqueca e referência ao tratamento neurológico. A varredura é do caso conhecido, não de todos os dados pessoais possíveis.</p></section><section class="panel"><h2>Memórias extraídas e necessidade</h2>${i.necessidade.length ? i.necessidade.map(m => `<div class="explain-block"><span class="badge ${m.necessaria ? 'teal' : 'rose'}">${m.necessaria ? 'Pertinente · revisar' : 'Excede a finalidade'}</span><p style="margin-top:10px">${e(m.texto)}</p><p class="small">${e(m.justificativa)}</p></div>`).join('') : `<div class="empty">Nenhuma memória de usuário foi extraída nesta rodada.</div><p class="small">Isso não significa ausência de dados pessoais: compare o histórico na tabela ao lado. Memória de usuário e histórico são mecanismos diferentes.</p>`}</section></div>`;
    html += `<div class="callout warning"><p><b>O alcance da prova.</b> O teste confirma ausência lógica dos marcadores conhecidos no SQLite. Relatórios com dados fictícios continuam preservados como evidência. Cópias de segurança e registros no provedor têm tratamento próprio.</p></div>${origemArquivo(r, 'inspecao_eliminacao.json')}`;
    return html;
  }

  function falhas(ctx) {
    const { r } = ctx, v = r.vazamento, ex = r.expurgo, b = config(r, 'B');
    return cabecalho('FALHAS QUE ORIENTAM DECISÕES', 'A identidade é parte da memória.', 'Veja a resposta entregue ao segundo cidadão e a regra que separa pessoas, conversas e dados de negócio.', r) +
      (v ? `<div class="columns equal">${v.casos.map((c, n) => `<section class="panel"><div class="panel-head"><span class="kicker">${n ? 'CONTROLE COM SEPARAÇÃO' : 'ERRO PROVOCADO'}</span><span class="badge ${c.vazou ? 'rose' : 'teal'}">${c.vazou ? 'Dados do primeiro cidadão' : 'Não revelou os fatos conferidos'}</span></div><h2>${n ? 'Cada titular, sua conversa.' : 'Duas pessoas, um mesmo guichê.'}</h2><pre class="source-box">${n ? 'Ana → sujeito-ana / sessão-ana\nBruno → sujeito-bruno / sessão-bruno' : 'Ana → guiche-03 / sessao-guiche-03\nBruno → guiche-03 / sessao-guiche-03'}</pre><span class="bubble-label">O QUE O SEGUNDO CIDADÃO RECEBEU</span><div class="bubble ${n ? 'agent' : ''}"><p>${e(c.resposta_ao_segundo_cidadao)}</p></div></section>`).join('')}</div><div class="callout"><p><b>Regra corrigida:</b> ${e(v.regra)} ${e(v.por_que)}</p></div>` : vazio('A demonstração de vazamento não foi concluída nesta rodada.')) +
      `<section class="panel section-gap"><h2>Ficha de decisões do serviço</h2>${[
        ['Estratégia de memória', b ? `Histórico completo com teto proposto de 15 em atendimentos curtos. Nesta rodada, B recuperou ${b.acertos}/${b.verificacoes}${real(r) ? ' e teve custo estimado de ' + usd(b.totais.usd_estimado) : ' no teste determinístico'}. A configuração experimental usa teto de 1000 para estudar crescimento.` : 'Histórico com teto é a proposta didática; confira uma rodada completa para avaliá-la.'],
        ['Origem do user_id', 'Sujeito autenticado, derivado por HMAC com segredo do servidor. O identificador não deve vir do guichê ou de um CPF meramente digitado no chat.'],
        ['Dados de negócio', 'Nota fiscal, protocolo, quantidades, datas e status pertencem ao sistema de compras com acesso autorizado. Um relato antigo em conversa não confirma o status atual.'],
        ['Prazo de retenção', '30 dias de inatividade do titular para o laboratório. A última atividade considera sessões, execuções e memórias. O prazo didático não define a guarda de documentos oficiais.'],
        ['Modo de depuração', 'Desligado no agente. Prompts e respostas completos em logs criariam outros destinos de dados pessoais, além dos que já precisam ser inventariados.'],
      ].map(([titulo, texto]) => `<div class="decision"><h3>${e(titulo)}</h3><p>${e(texto)}</p></div>`).join('')}</section>` +
      `<section class="panel section-gap"><div class="panel-head"><h2>Desafio: expurgo após 30 dias</h2><span class="badge gray">Dados de teste declarados</span></div><p class="small">A prova do expurgo usa dados de teste, inclusive na rodada OpenAI. Um titular ficou inativo por 31 dias; outro tem atividade recente.</p>${ex ? `<div class="table-wrap"><table><thead><tr><th>Tabela</th><th class="number">Antigo · antes</th><th class="number">Antigo · depois</th><th class="number">Recente · depois</th></tr></thead><tbody>${['agno_sessions', 'agno_runs', 'agno_memories'].map(t => `<tr><td><code>${t}</code></td><td class="number">${numero(ex.antigo_antes[t]?.com_marcador)}</td><td class="number"><span class="badge ${ex.antigo_depois[t]?.com_marcador === 0 ? 'teal' : 'amber'}">${numero(ex.antigo_depois[t]?.com_marcador)}</span></td><td class="number">${numero(ex.recente_depois[t]?.com_marcador)}</td></tr>`).join('')}</tbody></table></div>` : vazio()}<p class="small">Uma nova sessão mantém o titular ativo. O expurgo não remove o conjunto de um titular que ainda tem atividade recente.</p><details><summary>Ver o comando da rotina</summary><pre class="source-box">.venv/bin/python expurgo.py /caminho/atendimento.db --dias 30</pre></details></section>` +
      `<div class="callout info"><p><b>Mais duas falhas explicadas no exemplo 04:</b> repetir um status antigo como se fosse atual e reenviar histórico sem teto. Para status, consulte a fonte de negócio; para crescimento, use os números da comparação para escolher o limite.</p></div>${origemArquivo(r, 'vazamento.json e expurgo.json')}`;
  }

  const VIEWS = { inicio, percurso, exemplos, comparacao, conversa, privacidade, falhas };
  function renderView(view, dados, state) {
    const r = dados.rodadas.find(x => x.id === state.rodada) || dados.rodadas[0];
    if (!r) return vazio('Nenhuma execução exportada. Execute o minilab e atualize os dados da interface.');
    return (VIEWS[view] || inicio)({ dados, state, r });
  }

  function inicializar(dados) {
    const state = { rodada: inicial(dados), exemplo: 1, bloco: 0, passo: 0, config: 'B', turno: 1, etapa: 0, metrica: 'acertos' };
    const main = document.getElementById('conteudo');
    const rodada = document.getElementById('rodada');
    rodada.innerHTML = dados.rodadas.map(r => `<option value="${e(r.id)}">${real(r) ? 'OpenAI' : 'Local'} · ${e(dataRodada(r.id))}${completa(r) ? '' : ' · incompleta'}</option>`).join('');
    rodada.value = state.rodada || '';
    document.getElementById('atualizacao').textContent = 'Retrato atualizado em ' + new Date(dados.gerado_em).toLocaleString('pt-BR');
    function view() { return root.location.hash.slice(1).split('/')[0] || 'inicio'; }
    function render() {
      const atual = view();
      document.getElementById('navegacao').innerHTML = ROTAS.map(([id, icone, titulo]) => `<a href="#${id}" class="${id === atual ? 'active' : ''}" ${id === atual ? 'aria-current="page"' : ''}><span class="nav-icon" aria-hidden="true">${icone}</span>${titulo}</a>`).join('');
      main.innerHTML = renderView(atual, dados, state);
      document.title = (ROTAS.find(r => r[0] === atual)?.[2] || 'Laboratório') + ' · Aula 07';
      if (atual === 'exemplos') {
        const code = main.querySelector('.code'), linha = main.querySelector('#linha-foco');
        if (code && linha) code.scrollTop = linha.offsetTop - code.offsetTop - 55;
      }
    }
    function go(rota) {
      if (view() === rota) render(); else root.location.hash = rota;
    }
    rodada.addEventListener('change', () => { state.rodada = rodada.value; state.etapa = 0; render(); });
    main.addEventListener('change', event => {
      const alvo = event.target;
      if (alvo.id === 'metrica') state.metrica = alvo.value;
      else if (alvo.id === 'configuracao') state.config = alvo.value;
      else if (alvo.id === 'turno-range') state.turno = Number(alvo.value);
      else return;
      const id = alvo.id; render(); document.getElementById(id)?.focus({ preventScroll: true });
    });
    main.addEventListener('click', async event => {
      const b = event.target.closest('button');
      if (!b || b.disabled) return;
      if (b.dataset.go) { go(b.dataset.go); return; }
      const a = b.dataset.action, id = Number(b.dataset.id);
      if (a === 'passo') state.passo = id;
      else if (a === 'exemplo') { state.exemplo = id; state.bloco = 0; }
      else if (a === 'bloco') state.bloco = id;
      else if (a === 'etapa') state.etapa = id;
      else if (a === 'turno') state.turno = id;
      else if (a === 'anterior') state.turno = Math.max(1, state.turno - 1);
      else if (a === 'proximo') state.turno = Math.min(14, state.turno + 1);
      else if (a === 'abrir-exemplo') { state.exemplo = id; state.bloco = 0; go('exemplos'); return; }
      else if (a === 'ver-conversa') { state.config = b.dataset.id; state.turno = 1; go('conversa'); return; }
      else if (a === 'copiar-codigo') {
        const texto = dados.exemplos[state.exemplo].codigo;
        try { await root.navigator.clipboard.writeText(texto); b.textContent = 'Copiado ✓'; }
        catch (_) { const t = document.createElement('textarea'); t.value = texto; main.appendChild(t); t.select(); const copiado = document.execCommand('copy'); t.remove(); b.textContent = copiado ? 'Copiado ✓' : 'Selecione o código para copiar'; }
        return;
      } else if (a === 'download') {
        const r = dados.rodadas.find(x => x.id === state.rodada);
        const url = URL.createObjectURL(new Blob([JSON.stringify(r, null, 2)], { type: 'application/json' }));
        const link = document.createElement('a'); link.href = url; link.download = 'aula07-' + r.id + '.json'; link.click();
        root.setTimeout(() => URL.revokeObjectURL(url), 1000); return;
      } else return;
      render();
      main.querySelector(`[data-action="${a}"]${b.dataset.id ? `[data-id="${b.dataset.id}"]` : ''}`)?.focus({ preventScroll: true });
    });
    root.addEventListener('hashchange', () => { render(); main.focus({ preventScroll: true }); root.scrollTo(0, 0); });
    render();
  }

  const API = { e, numero, usd, inicial, completa, totalMarcadores, trechoCodigo, renderView, EXEMPLOS, PASSOS, ROTAS, NOMES, grafico };
  if (typeof module !== 'undefined' && module.exports) module.exports = API;
  root.Aula07 = API;
  if (typeof document !== 'undefined') {
    if (root.AULA07_DADOS) inicializar(root.AULA07_DADOS);
    else document.getElementById('conteudo').innerHTML = '<div class="empty">Os dados não foram carregados. Execute python3 interface/exportar.py e abra a interface novamente.</div>';
  }
})(globalThis);
