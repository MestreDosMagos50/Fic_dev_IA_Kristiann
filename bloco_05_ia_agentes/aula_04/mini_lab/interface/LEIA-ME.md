# Painel do Mini LAB — Aula 04

Interface local para explorar os resultados, entender o experimento e iniciar ações.
Funciona com o ambiente já instalado e não precisa de novas dependências.

## Abrir

No terminal:

```bash
cd /home/ficdevia-16-tarde/projetos/Fic_dev_IA_Kristiann/bloco_05_ia_agentes/aula_04/mini_lab
.venv/bin/python interface/servidor.py
```

Abra **http://127.0.0.1:8764** no navegador. Mantenha o terminal aberto.
Para encerrar o painel, volte ao terminal e pressione Ctrl+C.
Se a porta estiver ocupada, use `--porta 8765` e abra o endereço mostrado.

Também é possível iniciar com `./abrir_painel.sh`, estando na pasta mini_lab.

## Caminho sugerido para quem está começando

1. Abra **Como funciona** e leia o dossiê e o pequeno dicionário.
2. Em **Visão geral**, escolha uma execução. O painel abre por padrão a concluída mais recente.
   Selecione média, rodada 1 ou rodada 2 e alterne tokens, custo ou tempo.
3. Abra **Comparar respostas** e escolha duas configurações. Leia a nota final,
   a justificativa do juiz e as etapas intermediárias.
4. Em **O teste do erro**, acompanhe os valores adulterados, as decisões do guardrail
   e o teste de delegação.
5. Em **Executar minilab**, rode os testes locais. Eles não chamam a OpenAI.
6. Para uma nova medição, escolha se deseja incluir o desafio opcional e clique
   em **Preparar nova execução**. A interface informa o uso de créditos antes de iniciar.
   Acompanhe os textos de progresso e, se necessário, expanda as mensagens técnicas.

## Como os dados são tratados

- As pastas existentes em resultados/ são lidas diretamente; nada é reescrito para exibir.
- Execuções parciais aparecem identificadas e os valores ausentes ficam vazios.
- A comparação principal usa apenas os casos concluídos das duas rodadas.
- A média considera as rodadas disponíveis e informa quantas foram usadas.
- O custo total reúne produção e juiz dos casos concluídos da pasta selecionada.
  O custo da tabela principal inclui somente a produção.
- As tarifas são estimativas do curso. Não são uma fatura nem previsão garantida.
- O acompanhamento explica os marcos registrados pelo programa. Não apresenta
  supostos pensamentos internos do modelo nem inventa o estado de uma chamada.
- Uma nova execução cria outra pasta. Os testes locais não usam a chave.
- Apenas uma ação por vez pode ser iniciada por este servidor.
- A chave continua no .env da aula 02 e não é enviada ao navegador.
- O servidor atende somente em 127.0.0.1; não há publicação externa.

## Arquivos

- servidor.py: servidor e leitura dos dados, usando a biblioteca padrão.
- index.html: conteúdo e estrutura acessível.
- estilo.css: apresentação responsiva.
- app.js: gráficos, filtros, comparações e acompanhamento.
