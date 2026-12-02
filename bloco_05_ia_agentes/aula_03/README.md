# Aula 03 — Um agente LangChain com acesso a ferramentas

Material analisado: `../../material/Aula-03-Agente-LangChain-Ferramentas.docx.pdf`, 15 páginas.
A solução do Mini LAB está em [mini_lab/README.md](mini_lab/README.md).

A aula mostra que declarar ferramentas entrega ao modelo nome, descrição e esquema, sem revelar o corpo da função. O agente construído com `create_agent` alterna decisões e execução, podendo pedir ferramentas em paralelo. O middleware limita chamadas e confere argumentos, enquanto a instrumentação registra decisões observáveis, tokens e custo. A escolha de modelo depende também da cauda de custo, da qualidade e da resistência a falhas.

Nesta solução, o setor escolhido é protocolo e taxas administrativas, com regras fictícias. Os 15 itens são cobertos pelo esquema, gabarito previamente fixado, medições reais, falhas, duas barreiras e análise de produção. O desafio opcional rastreia a origem do principal retornado pelo manual para reduzir o falso positivo da barreira conservadora.
