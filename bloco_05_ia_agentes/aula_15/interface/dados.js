window.AULA15 = {
  "fechamentos": {
    "inicial": {
      "mes": "2026-09",
      "dias_uteis": 21,
      "conferencia": {
        "lidos": 505,
        "validos": 502,
        "descartados": 3
      },
      "resumo": "Em 2026-09, a conferência de 21 dias úteis contabilizou 505 registros, dos quais 502 válidos e 3 descartados. Aguardamos a planilha de: Unidade Regional de Barra do Garças. Há inconsistências em: Unidade Regional de Sinop, Unidade Regional de Cáceres. A regra de três ou mais faltas injustificadas sinalizou 5 servidores à chefia.",
      "unidades": [
        {
          "unidade": "Unidade Regional de Cuiabá",
          "situacao": "recebida",
          "arquivos": "frequencia_cuiaba_2026-09.csv",
          "registros_lidos": 126,
          "registros_validos": 126,
          "registros_descartados": 0,
          "servidores": 6,
          "faltas_injustificadas": 12,
          "servidores_sinalizados": 3
        },
        {
          "unidade": "Unidade Regional de Rondonópolis",
          "situacao": "recebida",
          "arquivos": "frequencia_rondonopolis_2026-09.csv",
          "registros_lidos": 126,
          "registros_validos": 126,
          "registros_descartados": 0,
          "servidores": 6,
          "faltas_injustificadas": 7,
          "servidores_sinalizados": 1
        },
        {
          "unidade": "Unidade Regional de Sinop",
          "situacao": "recebida com inconsistências",
          "arquivos": "FREQ_SINOP_SET2026.xlsx",
          "registros_lidos": 127,
          "registros_validos": 126,
          "registros_descartados": 1,
          "servidores": 6,
          "faltas_injustificadas": 6,
          "servidores_sinalizados": 0
        },
        {
          "unidade": "Unidade Regional de Cáceres",
          "situacao": "recebida com inconsistências",
          "arquivos": "frequencia_caceres_2026-09.csv",
          "registros_lidos": 126,
          "registros_validos": 124,
          "registros_descartados": 2,
          "servidores": 6,
          "faltas_injustificadas": 9,
          "servidores_sinalizados": 1
        },
        {
          "unidade": "Unidade Regional de Barra do Garças",
          "situacao": "planilha não enviada",
          "arquivos": "",
          "registros_lidos": 0,
          "registros_validos": 0,
          "registros_descartados": 0,
          "servidores": 0,
          "faltas_injustificadas": 0,
          "servidores_sinalizados": 0
        }
      ],
      "sinalizados": [
        {
          "unidade": "Unidade Regional de Cuiabá",
          "matricula": "201107",
          "nome": "Quésia Duarte Henriques",
          "faltas": 3
        },
        {
          "unidade": "Unidade Regional de Cuiabá",
          "matricula": "201114",
          "nome": "Tiago Xavier Rezende",
          "faltas": 4
        },
        {
          "unidade": "Unidade Regional de Cuiabá",
          "matricula": "201121",
          "nome": "Sílvia Xavier Teixeira",
          "faltas": 3
        },
        {
          "unidade": "Unidade Regional de Rondonópolis",
          "matricula": "305228",
          "nome": "Yara Rezende Esteves",
          "faltas": 6
        },
        {
          "unidade": "Unidade Regional de Cáceres",
          "matricula": "520407",
          "nome": "Tiago Duarte Duarte",
          "faltas": 4
        }
      ],
      "pendencias": [
        {
          "unidade": "Unidade Regional de Barra do Garças",
          "arquivo": "",
          "linha": 0,
          "situacao": "aberta",
          "motivo": "planilha não enviada"
        },
        {
          "unidade": "Unidade Regional de Cáceres",
          "arquivo": "frequencia_caceres_2026-09.csv",
          "linha": 14,
          "situacao": "aberta",
          "motivo": "matrícula vazia"
        },
        {
          "unidade": "Unidade Regional de Cáceres",
          "arquivo": "frequencia_caceres_2026-09.csv",
          "linha": 42,
          "situacao": "aberta",
          "motivo": "data fora do mês de referência"
        },
        {
          "unidade": "Unidade Regional de Sinop",
          "arquivo": "FREQ_SINOP_SET2026.xlsx",
          "linha": 128,
          "situacao": "aberta",
          "motivo": "linha duplicada para servidor e data"
        }
      ],
      "lembretes": [
        {
          "para": "ur.barradogarcas@exemplo.org",
          "assunto": "Pendências na frequência: Unidade Regional de Barra do Garças",
          "corpo": "Prezado(a) responsável pela Unidade Regional de Barra do Garças,\n\nConstam em aberto as seguintes pendências na frequência enviada à Coordenadoria de Gestão de Pessoas (total: 1):\n\n- 2026-09: planilha não enviada\n\nSolicita-se a regularização até a próxima sexta-feira. Esta mensagem foi gerada automaticamente pela rotina de frequência; dúvidas devem ser encaminhadas à coordenadoria."
        },
        {
          "para": "ur.caceres@exemplo.org",
          "assunto": "Pendências na frequência: Unidade Regional de Cáceres",
          "corpo": "Prezado(a) responsável pela Unidade Regional de Cáceres,\n\nConstam em aberto as seguintes pendências na frequência enviada à Coordenadoria de Gestão de Pessoas (total: 2):\n\n- 2026-09: matrícula vazia (arquivo frequencia_caceres_2026-09.csv, linha 14)\n- 2026-09: data fora do mês de referência (arquivo frequencia_caceres_2026-09.csv, linha 42)\n\nSolicita-se a regularização até a próxima sexta-feira. Esta mensagem foi gerada automaticamente pela rotina de frequência; dúvidas devem ser encaminhadas à coordenadoria."
        },
        {
          "para": "ur.sinop@exemplo.org",
          "assunto": "Pendências na frequência: Unidade Regional de Sinop",
          "corpo": "Prezado(a) responsável pela Unidade Regional de Sinop,\n\nConstam em aberto as seguintes pendências na frequência enviada à Coordenadoria de Gestão de Pessoas (total: 1):\n\n- 2026-09: linha duplicada para servidor e data (arquivo FREQ_SINOP_SET2026.xlsx, linha 128)\n\nSolicita-se a regularização até a próxima sexta-feira. Esta mensagem foi gerada automaticamente pela rotina de frequência; dúvidas devem ser encaminhadas à coordenadoria."
        }
      ],
      "execucao_lembrete": "2"
    },
    "final": {
      "mes": "2026-09",
      "dias_uteis": 21,
      "conferencia": {
        "lidos": 631,
        "validos": 628,
        "descartados": 3
      },
      "resumo": "Em 2026-09, a conferência de 21 dias úteis contabilizou 631 registros, dos quais 628 válidos e 3 descartados. Todas as unidades enviaram a planilha. Há inconsistências em: Unidade Regional de Sinop, Unidade Regional de Cáceres. A regra de três ou mais faltas injustificadas sinalizou 7 servidores à chefia.",
      "unidades": [
        {
          "unidade": "Unidade Regional de Cuiabá",
          "situacao": "recebida",
          "arquivos": "frequencia_cuiaba_2026-09.csv",
          "registros_lidos": 126,
          "registros_validos": 126,
          "registros_descartados": 0,
          "servidores": 6,
          "faltas_injustificadas": 12,
          "servidores_sinalizados": 3
        },
        {
          "unidade": "Unidade Regional de Rondonópolis",
          "situacao": "recebida",
          "arquivos": "frequencia_rondonopolis_2026-09.csv",
          "registros_lidos": 126,
          "registros_validos": 126,
          "registros_descartados": 0,
          "servidores": 6,
          "faltas_injustificadas": 7,
          "servidores_sinalizados": 1
        },
        {
          "unidade": "Unidade Regional de Sinop",
          "situacao": "recebida com inconsistências",
          "arquivos": "FREQ_SINOP_SET2026.xlsx",
          "registros_lidos": 127,
          "registros_validos": 126,
          "registros_descartados": 1,
          "servidores": 6,
          "faltas_injustificadas": 6,
          "servidores_sinalizados": 0
        },
        {
          "unidade": "Unidade Regional de Cáceres",
          "situacao": "recebida com inconsistências",
          "arquivos": "frequencia_caceres_2026-09.csv",
          "registros_lidos": 126,
          "registros_validos": 124,
          "registros_descartados": 2,
          "servidores": 6,
          "faltas_injustificadas": 9,
          "servidores_sinalizados": 1
        },
        {
          "unidade": "Unidade Regional de Barra do Garças",
          "situacao": "recebida",
          "arquivos": "frequencia_barra_do_garcas_2026-09.csv",
          "registros_lidos": 126,
          "registros_validos": 126,
          "registros_descartados": 0,
          "servidores": 6,
          "faltas_injustificadas": 12,
          "servidores_sinalizados": 2
        }
      ],
      "sinalizados": [
        {
          "unidade": "Unidade Regional de Cuiabá",
          "matricula": "201107",
          "nome": "Quésia Duarte Henriques",
          "faltas": 3
        },
        {
          "unidade": "Unidade Regional de Cuiabá",
          "matricula": "201114",
          "nome": "Tiago Xavier Rezende",
          "faltas": 4
        },
        {
          "unidade": "Unidade Regional de Cuiabá",
          "matricula": "201121",
          "nome": "Sílvia Xavier Teixeira",
          "faltas": 3
        },
        {
          "unidade": "Unidade Regional de Rondonópolis",
          "matricula": "305228",
          "nome": "Yara Rezende Esteves",
          "faltas": 6
        },
        {
          "unidade": "Unidade Regional de Cáceres",
          "matricula": "520407",
          "nome": "Tiago Duarte Duarte",
          "faltas": 4
        },
        {
          "unidade": "Unidade Regional de Barra do Garças",
          "matricula": "630121",
          "nome": "Henrique Teixeira Pacheco",
          "faltas": 4
        },
        {
          "unidade": "Unidade Regional de Barra do Garças",
          "matricula": "630135",
          "nome": "Otávio Ferraz Henriques",
          "faltas": 3
        }
      ],
      "pendencias": [
        {
          "unidade": "Unidade Regional de Barra do Garças",
          "arquivo": "",
          "linha": 0,
          "situacao": "resolvida",
          "motivo": "planilha não enviada"
        },
        {
          "unidade": "Unidade Regional de Cáceres",
          "arquivo": "frequencia_caceres_2026-09.csv",
          "linha": 14,
          "situacao": "aberta",
          "motivo": "matrícula vazia"
        },
        {
          "unidade": "Unidade Regional de Cáceres",
          "arquivo": "frequencia_caceres_2026-09.csv",
          "linha": 42,
          "situacao": "aberta",
          "motivo": "data fora do mês de referência"
        },
        {
          "unidade": "Unidade Regional de Sinop",
          "arquivo": "FREQ_SINOP_SET2026.xlsx",
          "linha": 128,
          "situacao": "aberta",
          "motivo": "linha duplicada para servidor e data"
        }
      ],
      "lembretes": [
        {
          "para": "ur.caceres@exemplo.org",
          "assunto": "Pendências na frequência: Unidade Regional de Cáceres",
          "corpo": "Prezado(a) responsável pela Unidade Regional de Cáceres,\n\nConstam em aberto as seguintes pendências na frequência enviada à Coordenadoria de Gestão de Pessoas (total: 2):\n\n- 2026-09: matrícula vazia (arquivo frequencia_caceres_2026-09.csv, linha 14)\n- 2026-09: data fora do mês de referência (arquivo frequencia_caceres_2026-09.csv, linha 42)\n\nSolicita-se a regularização até a próxima sexta-feira. Esta mensagem foi gerada automaticamente pela rotina de frequência; dúvidas devem ser encaminhadas à coordenadoria."
        },
        {
          "para": "ur.sinop@exemplo.org",
          "assunto": "Pendências na frequência: Unidade Regional de Sinop",
          "corpo": "Prezado(a) responsável pela Unidade Regional de Sinop,\n\nConstam em aberto as seguintes pendências na frequência enviada à Coordenadoria de Gestão de Pessoas (total: 1):\n\n- 2026-09: linha duplicada para servidor e data (arquivo FREQ_SINOP_SET2026.xlsx, linha 128)\n\nSolicita-se a regularização até a próxima sexta-feira. Esta mensagem foi gerada automaticamente pela rotina de frequência; dúvidas devem ser encaminhadas à coordenadoria."
        }
      ],
      "execucao_lembrete": "8"
    }
  },
  "rodadas": [
    {
      "rodada": 1,
      "execucao": "1",
      "operacao": "insert",
      "historico": 24,
      "pendencias": 4,
      "resolvidas": 0,
      "identificadores_preservados": null,
      "duracao_ms": 919,
      "tokens": 0,
      "arquivos_lidos": 4,
      "unidades_sem_arquivo": 1,
      "itens_juntar": 505,
      "lidos": 505,
      "validos": 502,
      "descartados": 3
    },
    {
      "rodada": 2,
      "execucao": "3",
      "operacao": "insert",
      "historico": 48,
      "pendencias": 4,
      "resolvidas": 0,
      "identificadores_preservados": null,
      "duracao_ms": 496,
      "tokens": 0,
      "arquivos_lidos": 4,
      "unidades_sem_arquivo": 1,
      "itens_juntar": 505,
      "lidos": 505,
      "validos": 502,
      "descartados": 3
    },
    {
      "rodada": 3,
      "execucao": "4",
      "operacao": "upsert",
      "historico": 24,
      "pendencias": 4,
      "resolvidas": 0,
      "identificadores_preservados": null,
      "duracao_ms": 767,
      "tokens": 0,
      "arquivos_lidos": 4,
      "unidades_sem_arquivo": 1,
      "itens_juntar": 505,
      "lidos": 505,
      "validos": 502,
      "descartados": 3
    },
    {
      "rodada": 4,
      "execucao": "5",
      "operacao": "upsert",
      "historico": 24,
      "pendencias": 4,
      "resolvidas": 0,
      "identificadores_preservados": true,
      "duracao_ms": 667,
      "tokens": 0,
      "arquivos_lidos": 4,
      "unidades_sem_arquivo": 1,
      "itens_juntar": 505,
      "lidos": 505,
      "validos": 502,
      "descartados": 3
    },
    {
      "rodada": 5,
      "execucao": "6",
      "operacao": "upsert",
      "historico": 30,
      "pendencias": 4,
      "resolvidas": 0,
      "identificadores_preservados": true,
      "duracao_ms": 780,
      "tokens": 0,
      "arquivos_lidos": 5,
      "unidades_sem_arquivo": 0,
      "itens_juntar": 631,
      "lidos": 631,
      "validos": 628,
      "descartados": 3
    },
    {
      "rodada": 6,
      "execucao": "7",
      "operacao": "upsert",
      "historico": 30,
      "pendencias": 4,
      "resolvidas": 1,
      "identificadores_preservados": true,
      "duracao_ms": 790,
      "tokens": 0,
      "arquivos_lidos": 5,
      "unidades_sem_arquivo": 0,
      "itens_juntar": 631,
      "lidos": 631,
      "validos": 628,
      "descartados": 3
    }
  ],
  "agenda": {
    "cron_teste": "29 14 * * *",
    "previsto": "2026-12-01T18:29:00.000Z",
    "fuso": "America/Cuiaba",
    "backups": [
      {
        "filtro": null,
        "quantidade": 3,
        "execucao": "9",
        "ids": [
          "aula15Backup0003",
          "aula15Mensal0001",
          "aula15Semanal002"
        ],
        "duracao_ms": 83
      },
      {
        "filtro": false,
        "quantidade": 2,
        "execucao": "10",
        "ids": [
          "aula15Backup0003",
          "aula15Mensal0001"
        ],
        "duracao_ms": 25
      }
    ],
    "execucao_agendada": "11",
    "inicio": "2026-12-01T18:29:00.027Z",
    "fim": "2026-12-01T18:29:00.089Z",
    "publicado_ao_final": false,
    "regra_restaurada": {
      "interval": [
        {
          "field": "weeks",
          "weeksInterval": 1,
          "triggerAtDay": [
            1
          ],
          "triggerAtHour": 8,
          "triggerAtMinute": 0
        }
      ]
    },
    "backup_apos_restaurar": {
      "filtro": null,
      "quantidade": 3,
      "execucao": "12",
      "ids": [
        "aula15Backup0003",
        "aula15Mensal0001",
        "aula15Semanal002"
      ],
      "duracao_ms": 62
    },
    "lembretes_agendados": 2
  }
};
