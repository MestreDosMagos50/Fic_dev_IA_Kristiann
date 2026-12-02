# Como usar a nova interface

Abra [a interface](index.html) ou acesse **http://127.0.0.1:8765** se o painel já estiver ligado.

Se a versão antiga ainda aparecer, pressione **Ctrl+F5**.

## Comece por aqui

1. Clique em **Começar o exemplo guiado**.
2. Mantenha o exemplo recomendado e clique em **Iniciar este exemplo**.
3. Leia cada explicação e use **Próxima explicação**. No final, clique em **Ler a resposta**.
4. Leia a resposta. Você pode **aprovar** ou **pedir uma alteração**.

Não é necessário preencher campos, escolher modelos ou entender termos de programação para fazer esse primeiro percurso. A demonstração é gratuita e não faz chamadas à IA.

Se pedir uma alteração, escreva o que gostaria de mudar e clique em **Pedir uma nova versão**. A nova resposta aparece na mesma tela, com a versão atualizada. Depois você pode aprovar.

O menu **Meus atendimentos** permite encontrar os pedidos anteriores e continuar uma revisão pendente.

## Quero usar a IA de verdade

Na tela de escolha do pedido, abra **Quero experimentar com a IA de verdade** e marque **Usar a IA real neste atendimento**. Depois inicie o atendimento normalmente. A opção usa a chave já configurada e pode consumir créditos.

Essa opção exige o painel Python. Para iniciá-lo no terminal:

```bash
cd /home/ficdevia-16-tarde/projetos/Fic_dev_IA_Kristiann/bloco_05_ia_agentes/aula_05/mini_lab
bash abrir_painel.sh
```

Abra **http://127.0.0.1:8765**. Para encerrar, use Ctrl+C no terminal.

## Quero entender a matéria da aula

Abra **Entender a aula**. Os três modos de organizar o trabalho são explicados com exemplos do dia a dia. As comparações, os termos técnicos e os códigos do professor ficam em partes opcionais que você pode abrir quando quiser.

## Onde ficam os resultados?

- Abrindo o HTML diretamente: a demonstração fica guardada no navegador.
- Usando o painel Python: o atendimento é executado pelo Flow e gravado no SQLite.
- Escolhendo IA real: o caminho usa a OpenAI conforme a opção escolhida.

No modo de demonstração, a resposta é um texto pronto e a revisão registra seu complemento. No modo com IA, a equipe prepara uma nova redação com a sua orientação. Em todos os casos, este é um exercício: nenhuma resposta é enviada para terceiros.

## Verificações para manutenção

```bash
../../aula_04/mini_lab/.venv/bin/python interface/testes_painel.py
node interface/testes.js
node interface/testes_app.js
```

Os testes da interface percorrem os três exemplos, a explicação guiada, o pedido de alteração, a aprovação, a retomada do histórico e as falhas de conexão. A comunicação HTTP e o DOM são dublados nesses testes; eles não substituem uma inspeção visual no navegador, que está bloqueada pelo sandbox deste ambiente.
