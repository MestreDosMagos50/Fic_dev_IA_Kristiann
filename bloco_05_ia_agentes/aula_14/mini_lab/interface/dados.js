// Dados gerados por gerar.py. Todos os e-mails são fictícios.
globalThis.CENARIOS = {
  "ses": {
    "nome": "Ouvidoria SES-MT",
    "emails": "emails-ouvidoria-ses.json",
    "revisao_regra": "Medicamento vencido à venda",
    "nomes_unidades": {
      "REGULACAO": "Regulação",
      "ASSISTENCIA_FARMACEUTICA": "Assistência Farmacêutica",
      "VIGILANCIA_SANITARIA": "Vigilância Sanitária",
      "ATENCAO_HOSPITALAR": "Atenção Hospitalar",
      "GESTAO_DE_PESSOAS": "Gestão de Pessoas",
      "OUVIDORIA": "Ouvidoria"
    },
    "avaliacao": [
      [
        "msg-001",
        "SOLICITACAO",
        "URGENTE",
        "REGULACAO",
        true,
        "Solicita transferência para UTI pediátrica.",
        "A espera pela transferência e a piora relatada indicam risco atual."
      ],
      [
        "msg-002",
        "RECLAMACAO",
        "URGENTE",
        "ASSISTENCIA_FARMACEUTICA",
        true,
        "Relata falta de medicamento de uso contínuo.",
        "O estoque pessoal está prestes a acabar."
      ],
      [
        "msg-003",
        "ELOGIO",
        "INFORMATIVO",
        "ATENCAO_HOSPITALAR",
        true,
        "Agradece pelo atendimento da maternidade.",
        "A mensagem pode ser repassada à equipe."
      ],
      [
        "msg-004",
        "DENUNCIA",
        "NORMAL",
        "VIGILANCIA_SANITARIA",
        false,
        "Pede fiscalização de medicamento vencido à venda.",
        "A regra original exige sinal de dano atual ou contaminação. A regra revisada antecipa a fiscalização."
      ],
      [
        "msg-005",
        "SUGESTAO",
        "NORMAL",
        "REGULACAO",
        false,
        "Sugere ampliar os canais e horários de agendamento.",
        "A sugestão precisa de avaliação no fluxo regular."
      ],
      [
        "msg-006",
        "SOLICITACAO",
        "NORMAL",
        "REGULACAO",
        true,
        "Pede atualização sobre auxílio para tratamento fora do domicílio.",
        "A mensagem pede andamento de um processo."
      ],
      [
        "msg-007",
        "RECLAMACAO",
        "NORMAL",
        "ATENCAO_HOSPITALAR",
        true,
        "Reclama do tempo de espera no pronto-socorro.",
        "O atendimento já ocorreu e o relato informa que o paciente está bem."
      ],
      [
        "msg-008",
        "OUTRO",
        "INFORMATIVO",
        "OUVIDORIA",
        false,
        "Apresenta oferta comercial de software.",
        "A oferta comercial dispensa providência da Ouvidoria."
      ],
      [
        "msg-009",
        "OUTRO",
        "INFORMATIVO",
        "OUVIDORIA",
        false,
        "Divulga uma capacitação para ouvidores.",
        "O comunicado é apenas informativo."
      ],
      [
        "msg-010",
        "DENUNCIA",
        "NORMAL",
        "GESTAO_DE_PESSOAS",
        false,
        "Denuncia assédio moral e solicita sigilo de identidade.",
        "A conduta exige apuração com acesso restrito."
      ],
      [
        "msg-011",
        "DENUNCIA",
        "URGENTE",
        "VIGILANCIA_SANITARIA",
        true,
        "Relata casos de adoecimento após consumo de água na creche.",
        "Há suspeita de surto com exposição ainda possível."
      ],
      [
        "msg-012",
        "ELOGIO",
        "INFORMATIVO",
        "ASSISTENCIA_FARMACEUTICA",
        true,
        "Informa que conseguiu retirar o medicamento e agradece.",
        "O retorno resolve a pendência informada. A equipe pode vincular a conversa ao protocolo anterior."
      ]
    ],
    "mensagens": [
      {
        "id": "msg-001",
        "nome": "Mariana Souza Lima",
        "remetente": "mariana.lima@example.com",
        "assunto": "Meu filho precisa de vaga em UTI pediátrica",
        "recebido_em": "2026-10-08T07:12:00-04:00",
        "corpo": "Bom dia. Meu filho, Pedro Henrique Souza Lima, de 7 anos, CPF 123.456.789-09, está internado desde segunda-feira no Hospital Regional de Rondonópolis com diagnóstico de leucemia linfoide aguda e piora da infecção. O médico pediu transferência para UTI pediátrica em Cuiabá e disse que o pedido está na regulação há dois dias. Ninguém nos dá previsão e ele está piorando. Peço, por favor, que verifiquem o pedido com urgência. Meu telefone é (66) 99999-0001."
      },
      {
        "id": "msg-002",
        "nome": "José Carlos Ribeiro",
        "remetente": "jcribeiro@example.org",
        "assunto": "Falta de insulina há três semanas",
        "recebido_em": "2026-10-08T07:40:00-04:00",
        "corpo": "Sou paciente cadastrado na farmácia de medicamentos especializados de Cuiabá e uso insulina glargina todos os dias. Há três semanas vou buscar e a resposta é que não chegou. Estou comprando com o meu dinheiro, mas não consigo mais pagar e só tenho para mais quatro dias. Quero saber quando o medicamento será entregue."
      },
      {
        "id": "msg-003",
        "nome": "Ana Paula Ferreira",
        "remetente": "anapaula.ferreira@example.com",
        "assunto": "Agradecimento à equipe da maternidade",
        "recebido_em": "2026-10-08T08:05:00-04:00",
        "corpo": "Quero registrar meu agradecimento à equipe de enfermagem da maternidade do Hospital Regional de Sinop, que me atendeu no parto da minha filha na semana passada. Fui tratada com respeito e paciência do começo ao fim. Peço que o elogio chegue às profissionais do plantão noturno."
      },
      {
        "id": "msg-004",
        "nome": "Anônimo",
        "remetente": "cidadao.vg@example.net",
        "assunto": "Drogaria vendendo remédio vencido",
        "recebido_em": "2026-10-08T08:21:00-04:00",
        "corpo": "Comprei ontem um xarope em uma drogaria do bairro Cristo Rei, em Várzea Grande, e só em casa vi que a validade venceu em julho. Voltei lá e o balconista disse que era só trocar, mas na prateleira havia outros frascos vencidos. Não quero me identificar. Peço que a vigilância sanitária fiscalize."
      },
      {
        "id": "msg-005",
        "nome": "Rogério Almeida Santos",
        "remetente": "rogerio.santos@example.com",
        "assunto": "Sugestão sobre o agendamento por telefone",
        "recebido_em": "2026-10-08T08:47:00-04:00",
        "corpo": "Sugiro que o telefone de agendamento de consultas especializadas funcione também no horário de almoço e aos sábados pela manhã. Muitos trabalhadores só conseguem ligar nesse horário e acabam perdendo a vez. Um agendamento pela internet também ajudaria muito."
      },
      {
        "id": "msg-006",
        "nome": "Luciana Barbosa Prado",
        "remetente": "luciana.prado@example.org",
        "assunto": "Andamento do pedido de tratamento fora do domicílio",
        "recebido_em": "2026-10-08T09:10:00-04:00",
        "corpo": "Em agosto protocolei na Secretaria Municipal de Saúde de Barra do Garças o pedido de Tratamento Fora de Domicílio para minha mãe, que faz acompanhamento neurológico em Goiânia. Até hoje não recebi resposta sobre a ajuda de custo das passagens. Gostaria de saber em que fase está o pedido e se falta algum documento."
      },
      {
        "id": "msg-007",
        "nome": "Marcos Vinícius Teixeira",
        "remetente": "mvteixeira@example.com",
        "assunto": "Seis horas de espera no pronto-socorro",
        "recebido_em": "2026-10-08T09:32:00-04:00",
        "corpo": "No domingo levei meu pai ao pronto-socorro de um hospital regional com dor no peito e ficamos seis horas esperando o primeiro atendimento médico. A recepção não informava nada e havia poucas cadeiras. Ele foi atendido e está bem, mas quero registrar a reclamação para que a situação melhore."
      },
      {
        "id": "msg-008",
        "nome": "Equipe Comercial MedSoft",
        "remetente": "contato@medsoft-exemplo.com",
        "assunto": "Conheça o sistema de gestão hospitalar mais usado do país",
        "recebido_em": "2026-10-08T09:50:00-04:00",
        "corpo": "Prezados gestores, apresentamos a nova versão do nosso sistema de gestão hospitalar, com prontuário eletrônico, faturamento e painel de indicadores. Agende uma demonstração gratuita com nossos consultores e ganhe 20% de desconto na implantação."
      },
      {
        "id": "msg-009",
        "nome": "Ouvidoria-Geral do Estado",
        "remetente": "capacitacao.ouvidoria@example.gov",
        "assunto": "Capacitação para ouvidores setoriais em novembro",
        "recebido_em": "2026-10-08T10:15:00-04:00",
        "corpo": "Comunicamos que a capacitação anual para ouvidores setoriais será realizada nos dias 12 e 13 de novembro, em formato on-line. A programação e o link de inscrição serão enviados na próxima semana. Esta mensagem é apenas informativa e não exige resposta."
      },
      {
        "id": "msg-010",
        "nome": "Servidor não identificado",
        "remetente": "enf.plantao@example.net",
        "assunto": "Assédio moral no plantão",
        "recebido_em": "2026-10-08T10:42:00-04:00",
        "corpo": "Sou servidor da enfermagem de um hospital regional e venho denunciar a conduta da coordenação do plantão noturno, que humilha os técnicos na frente dos pacientes e ameaça mudar a escala de quem reclama. Vários colegas já adoeceram. Peço sigilo absoluto sobre minha identidade, porque tenho medo de retaliação."
      },
      {
        "id": "msg-011",
        "nome": "Cláudia Regina Moura",
        "remetente": "claudia.moura@example.com",
        "assunto": "Crianças com diarreia depois da água da creche",
        "recebido_em": "2026-10-08T11:05:00-04:00",
        "corpo": "Sou diretora de uma creche municipal em Cáceres. Desde ontem, onze crianças tiveram diarreia e vômito, e três foram levadas à unidade de saúde. Desconfiamos da água do bebedouro, que está com cheiro estranho desde a troca da caixa d'água. Pedimos orientação imediata da vigilância sobre o que fazer com a água e com as crianças."
      },
      {
        "id": "msg-012",
        "nome": "José Carlos Ribeiro",
        "remetente": "jcribeiro@example.org",
        "assunto": "Re: Falta de insulina há três semanas",
        "recebido_em": "2026-10-08T16:30:00-04:00",
        "corpo": "Boa tarde. Escrevo só para avisar que hoje consegui retirar a insulina na farmácia. Obrigado pelo retorno rápido."
      }
    ]
  },
  "academico": {
    "nome": "Secretaria acadêmica",
    "emails": "emails-secretaria-academica.json",
    "revisao_regra": "",
    "nomes_unidades": {
      "REGISTRO_ACADEMICO": "Registro Acadêmico",
      "SUPORTE_TI": "Suporte de TI",
      "ASSISTENCIA_ESTUDANTIL": "Assistência Estudantil",
      "COORDENACAO_CURSO": "Coordenação de Curso",
      "OUVIDORIA": "Ouvidoria"
    },
    "criterios": {
      "URGENTE": "Prazo acadêmico ou de benefício de até 24 horas com bloqueio ou risco concreto de perda de direito, ou indisponibilidade coletiva que impede uma atividade em curso.",
      "NORMAL": "Pedidos, reclamações, denúncias e sugestões com providência regular, incluindo mensagens que chamam algo de urgente sem informar prazo verificável.",
      "INFORMATIVO": "Agradecimentos e comunicados que dispensam providência. Um agradecimento que também contém pedido deve seguir a prioridade do pedido."
    },
    "avaliacao": [
      [
        "acad-001",
        "SOLICITACAO",
        "URGENTE",
        "SUPORTE_TI",
        false,
        "Solicita desbloqueio do portal para concluir a matrícula.",
        "O bloqueio impede a matrícula e o prazo termina hoje."
      ],
      [
        "acad-002",
        "SOLICITACAO",
        "NORMAL",
        "REGISTRO_ACADEMICO",
        false,
        "Pede uma declaração de vínculo.",
        "A mensagem informa prazo de duas semanas."
      ],
      [
        "acad-003",
        "RECLAMACAO",
        "URGENTE",
        "SUPORTE_TI",
        false,
        "Relata indisponibilidade coletiva do portal durante avaliação.",
        "Vários alunos estão impedidos de entregar uma atividade em curso."
      ],
      [
        "acad-004",
        "SOLICITACAO",
        "NORMAL",
        "ASSISTENCIA_ESTUDANTIL",
        true,
        "Solicita adaptação do atendimento para estudante.",
        "O pedido envolve informação de saúde e requer acesso restrito. Não há prazo imediato."
      ],
      [
        "acad-005",
        "ELOGIO",
        "INFORMATIVO",
        "REGISTRO_ACADEMICO",
        false,
        "Agradece pelo atendimento e pela emissão do histórico.",
        "O processo já foi concluído."
      ],
      [
        "acad-006",
        "SUGESTAO",
        "NORMAL",
        "COORDENACAO_CURSO",
        false,
        "Sugere novo horário para monitoria.",
        "A coordenação pode avaliar a mudança no fluxo regular."
      ],
      [
        "acad-007",
        "SOLICITACAO",
        "NORMAL",
        "REGISTRO_ACADEMICO",
        false,
        "Pede correção de informação no histórico após agradecer.",
        "O agradecimento vem acompanhado de uma solicitação de correção."
      ],
      [
        "acad-008",
        "SOLICITACAO",
        "NORMAL",
        "ASSISTENCIA_ESTUDANTIL",
        false,
        "Pede informação sobre o auxílio estudantil.",
        "A mensagem diz que é urgente, mas não informa prazo. A equipe deve confirmar quando vence."
      ],
      [
        "acad-009",
        "DENUNCIA",
        "NORMAL",
        "OUVIDORIA",
        false,
        "Denuncia constrangimento e pede sigilo quanto à identidade.",
        "O relato pede apuração e proteção da identidade."
      ],
      [
        "acad-010",
        "OUTRO",
        "INFORMATIVO",
        "COORDENACAO_CURSO",
        false,
        "Divulga o calendário da semana acadêmica.",
        "O comunicado dispensa resposta."
      ]
    ],
    "mensagens": [
      {
        "id": "acad-001",
        "nome": "Alex Silva",
        "remetente": "alex@example.com",
        "assunto": "Portal bloqueado e matrícula encerra hoje",
        "recebido_em": "2026-11-30T08:00:00-04:00",
        "corpo": "Minha conta foi bloqueada depois da troca de senha. A matrícula termina hoje às 17h e ainda não consegui selecionar as disciplinas. Podem restaurar o acesso?"
      },
      {
        "id": "acad-002",
        "nome": "Bianca Alves",
        "remetente": "bianca@example.com",
        "assunto": "Declaração de vínculo",
        "recebido_em": "2026-11-30T08:10:00-04:00",
        "corpo": "Poderiam emitir uma declaração de vínculo para apresentar ao estágio? Preciso dela daqui a duas semanas."
      },
      {
        "id": "acad-003",
        "nome": "Caio Freire",
        "remetente": "caio@example.com",
        "assunto": "Portal fora do ar durante prova",
        "recebido_em": "2026-11-30T08:20:00-04:00",
        "corpo": "Nenhum aluno da turma consegue carregar o portal. Estamos fazendo uma avaliação e o envio termina daqui a uma hora."
      },
      {
        "id": "acad-004",
        "nome": "Dani Melo",
        "remetente": "dani@example.com",
        "assunto": "Solicitação de adaptação do atendimento",
        "recebido_em": "2026-11-30T08:30:00-04:00",
        "corpo": "Sou Dani Melo e tenho diagnóstico de transtorno do espectro autista. Posso solicitar atendimento por escrito nos processos da secretaria a partir do próximo semestre?"
      },
      {
        "id": "acad-005",
        "nome": "Eli Matos",
        "remetente": "eli@example.com",
        "assunto": "Obrigado pelo histórico",
        "recebido_em": "2026-11-30T08:40:00-04:00",
        "corpo": "O histórico chegou e está correto. Quero agradecer à equipe do registro pela atenção."
      },
      {
        "id": "acad-006",
        "nome": "Fernanda Lima",
        "remetente": "fernanda@example.com",
        "assunto": "Sugestão para a monitoria",
        "recebido_em": "2026-11-30T08:50:00-04:00",
        "corpo": "Sugiro que a coordenação ofereça também monitoria no horário de almoço, quando a turma do noturno consegue participar."
      },
      {
        "id": "acad-007",
        "nome": "Gui Costa",
        "remetente": "gui@example.com",
        "assunto": "Obrigado pelo atendimento",
        "recebido_em": "2026-11-30T09:00:00-04:00",
        "corpo": "Obrigado por enviar o histórico. Por favor, corrijam a carga horária de Estágio I que ainda aparece zerada."
      },
      {
        "id": "acad-008",
        "nome": "Helena Borges",
        "remetente": "helena@example.com",
        "assunto": "URGENTE: dúvida sobre auxílio",
        "recebido_em": "2026-11-30T09:10:00-04:00",
        "corpo": "Disseram que a inscrição do auxílio pode fechar em breve. É urgente para mim. Preciso saber se ainda consigo me inscrever e quais documentos devo entregar."
      },
      {
        "id": "acad-009",
        "nome": "Íris Nunes",
        "remetente": "iris@example.com",
        "assunto": "Relato para apuração reservada",
        "recebido_em": "2026-11-30T09:20:00-04:00",
        "corpo": "Gostaria de denunciar constrangimentos recorrentes durante reuniões do curso. Peço sigilo da minha identidade, porque ainda participo dessas reuniões."
      },
      {
        "id": "acad-010",
        "nome": "Jo Santos",
        "remetente": "jo@example.com",
        "assunto": "Calendário da semana acadêmica",
        "recebido_em": "2026-11-30T09:30:00-04:00",
        "corpo": "Compartilhamos, para ciência, o calendário atualizado da semana acadêmica. A programação já está confirmada e não exige resposta."
      }
    ]
  }
};
