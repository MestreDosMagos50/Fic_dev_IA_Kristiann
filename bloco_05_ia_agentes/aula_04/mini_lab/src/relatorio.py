"""Relatório derivado exclusivamente dos registros salvos."""
import csv
import json
from statistics import mean
from equipe import CONFIGURACOES

def gerar(pasta):
    dados = [json.loads(p.read_text()) for p in sorted(pasta.glob("*.json"))
             if p.name.startswith(("rodada", "delegacao_", "falha_", "desafio_"))]
    linhas = ["# Mini LAB Aula 04 — Medições e análise", "",
        "Caso: digitalização e indexação do acervo de licitações da Prefeitura de Itapuí.",
        "Fonte pública: https://www.itapui.sp.gov.br/portal/editais/0/4/1855/", "",
        "## Parte 3 — Quatro configurações e duas rodadas", "",
        "US$ abaixo é estimativa pelas tarifas do curso. Tokens, requisições e tempo foram "
        "medidos nesta execução. O custo do juiz aparece separado e não integra a produção.", "",
        "| Rodada/configuração | Rubrica | Fidelidade | Utilidade | Chamadas | Tokens | Tempo (s) | US$ produção | US$ juiz |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    tabela = []
    for d in dados:
        if d["status"] != "concluido":
            raise ValueError("Caso incompleto: " + d["id"])
        m, j = d["medicao"], d["juiz"]
        linha = [d["id"], str(d["rubrica"]["nota"])+"/6", j["fidelidade"], j["utilidade"],
                 m["chamadas"], m["tokens"], d["segundos"],
                 f'{m["custo_usd_estimado"]:.6f}', f'{j["medicao"]["custo_usd_estimado"]:.6f}']
        tabela.append(linha)
        if d["id"].startswith("rodada"):
            linhas.append("| " + " | ".join(map(str, linha)) + " |")
    with (pasta / "medicoes.csv").open("w", newline="") as arq:
        writer = csv.writer(arq)
        writer.writerow(["configuracao", "rubrica", "fidelidade", "utilidade", "chamadas",
                         "tokens", "segundos", "usd_producao_estimado", "usd_juiz_estimado"])
        writer.writerows(tabela)
    linhas += ["", "## Variação entre rodadas", "",
               "| Configuração | Fidelidade 1 → 2 (delta) | Utilidade 1 → 2 (delta) |",
               "|---|---:|---:|"]
    por_nome = {}
    for nome in CONFIGURACOES:
        ds = [next(d for d in dados if d["id"] == f"rodada{r}_{nome}") for r in (1, 2)]
        por_nome[nome] = ds
        a, b = [d["juiz"] for d in ds]
        linhas.append(f'| {nome} | {a["fidelidade"]} → {b["fidelidade"]} '
                      f'({b["fidelidade"]-a["fidelidade"]:+d}) | '
                      f'{a["utilidade"]} → {b["utilidade"]} '
                      f'({b["utilidade"]-a["utilidade"]:+d}) |')
    linhas += ["", "A diferença combina variação da geração e do juiz: cada rodada gera "
               "novas notas e as avalia uma vez. Este desenho não isola a instabilidade "
               "do juiz sobre um texto fixo. Duas amostras não sustentam significância estatística.",
               "", "## Parte 4 — Falhas e delegação", ""]
    falha = json.loads((pasta / "verificacao_falha.json").read_text())
    linhas += ["```json", json.dumps(falha, ensure_ascii=False, indent=2), "```", "",
               "| Delegação | Chamadas | Tokens | Tempo (s) | US$ estimado |",
               "|---|---:|---:|---:|---:|"]
    for permitir in ("false", "true"):
        d = next(d for d in dados if d["id"] == "delegacao_" + permitir)
        m = d["medicao"]
        linhas.append(f'| {permitir} | {m["chamadas"]} | {m["tokens"]} | '
                      f'{d["segundos"]:.3f} | {m["custo_usd_estimado"]:.6f} |')
    linhas += ["", "A única mudança no par de delegação é allow_delegation. "
               "A permissão disponibiliza ferramentas; não obriga o modelo a usá-las. "
               "O resultado descreve esta tarefa e estas execuções.", "",
               "A entrada adulterada chega somente à primeira tarefa; as demais recebem "
               "apenas as saídas anteriores. Nenhum guardrail protege a entrada. A barreira "
               "da última tarefa consulta uma referência confiável separada, confere cada "
               "campo por significado e rejeita saída ausente, números trocados e dotação "
               "inventada. A narrativa pode exigir revisão humana mesmo após os campos passarem.",
               "", "## Parte 5 — Respostas dos itens 13–15", "",
               "### Item 13 — A equipe compensa? (oito linhas)", ""]
    def media(nome, caminho):
        valores = por_nome[nome]
        for chave in caminho:
            valores = [v[chave] for v in valores]
        return mean(valores)
    def m(nome, chave):
        return media(nome, ["medicao", chave])
    def j(nome, chave):
        return media(nome, ["juiz", chave])
    c, e = "chamada_unica", "equipe_estruturada"
    ganho = j(e, "utilidade") - j(c, "utilidade")
    linhas += [
        f'1. A chamada única obteve fidelidade média {j(c,"fidelidade"):.1f}/5 e utilidade {j(c,"utilidade"):.1f}/5.',
        f'2. A equipe estruturada obteve fidelidade {j(e,"fidelidade"):.1f}/5 e utilidade {j(e,"utilidade"):.1f}/5.',
        f'3. O custo médio estimado foi US$ {m(c,"custo_usd_estimado"):.6f} contra US$ {m(e,"custo_usd_estimado"):.6f}.',
        f'4. O consumo médio foi {m(c,"tokens"):.0f} contra {m(e,"tokens"):.0f} tokens por nota.',
        f'5. A utilidade da equipe variou em {ganho:+.1f} ponto na média; só duas rodadas não demonstram superioridade.',
        '6. A equipe entrega rastreabilidade por etapa e um ponto explícito de validação estruturada.',
        '7. Esses recursos também podem ser implementados em agente único; não são ganhos exclusivos de três agentes.',
        '8. Para este resumo curto, a opção inicial é chamada única com conferência; a equipe depende de necessidade operacional comprovada.',
        "", "### Item 14 — Elemento que mais afetou o resultado", ""]
    sem, com, est = "equipe_sem_backstory", "equipe_com_backstory", "equipe_estruturada"
    db = m(com,"tokens") - m(sem,"tokens")
    de = m(est,"tokens") - m(com,"tokens")
    elemento = "backstory" if abs(db) > abs(de) else "saída estruturada"
    linhas += [
        f'Por variação absoluta no consumo médio, o maior efeito observado foi de {elemento}.',
        f'Adicionar backstory mudou o consumo em {db:+.0f} tokens e a utilidade em '
        f'{j(com,"utilidade")-j(sem,"utilidade"):+.1f}; adicionar output_pydantic mudou '
        f'o consumo em {de:+.0f} tokens e a utilidade em {j(est,"utilidade")-j(com,"utilidade"):+.1f}.',
        'A Seção 5.2 atribui ao backstory ganho de utilidade e ao formato redução de consumo. '
        'Compare os sinais acima: coincidência de direção é compatibilidade pontual, não reprodução estatística. '
        'Aqui o expected_output permanece igual entre as equipes, isolando output_pydantic; '
        'o PDF alterou também o detalhamento de expected_output.',
        "", "### Item 15 — Conferência humana obrigatória", "",
        "Antes de liberar a minuta para assinatura, o responsável deve abrir a fonte e os "
        "documentos do processo, confirmar referência versus contratação, dotação disponível, "
        "quantidade/unidade, execução e eventual prorrogação. A divergência entre data final "
        "e rótulo de vigência exige comprovação documental. Aprovação do guardrail não autoriza despesa.",
        "", "## Justificativa do orçamento e classificação", "",
        "Cada agente usa max_iter=4 para admitir análise e eventual ferramenta sem ciclos longos, "
        "max_rpm=20 para limitar a taxa por agente e max_execution_time=180 segundos para encerrar "
        "tarefas que não progridam. O LLM tem timeout=90 segundos e saída de até 1.800 tokens. "
        "max_retry_limit=0 evita repetição automática de erro e o guardrail admite uma correção. "
        "Esses parâmetros não constituem teto financeiro global; delegações e conversões também "
        "consomem chamadas, registradas pela auditoria HTTP. O limite RPM é por agente.",
        "A equipe é fechada, cooperativa, com comunicação por contexto e controle centralizado. "
        "Usa o mesmo modelo com heterogeneidade de instruções, sem negociação descentralizada.",
        "", "## Evidências e limites", "",
        "Dossiê e rubrica têm hashes gravados no manifesto antes da primeira chamada. "
        "Cada JSON preserva a nota final, as três etapas, a rubrica, a justificativa do juiz "
        "e as requisições HTTP sem cabeçalhos nem credenciais. A contagem principal usa o HTTP "
        "para incluir conversões estruturadas e delegações, independentemente do callback do CrewAI.",
        "A rubrica procura termos/números e pode aprovar negações ou menções fora de contexto. "
        "Ela mede cobertura, nunca veracidade. O juiz é uma avaliação auxiliar, não um parecer humano. "
        "A barreira verifica campos determinados e moedas explícitas; não comprova todo o texto.",
        "O caso é real e público, mas não foi fornecido documento do setor específico do aluno. "
        "Usou-se um processo público de setor equivalente, sem alegar que pertence ao aluno.",
        ""]
    custo_total = sum(d["medicao"]["custo_usd_estimado"] +
                      d["juiz"]["medicao"]["custo_usd_estimado"] for d in dados)
    linhas.append(f'Custo total estimado de produção e avaliação: US$ {custo_total:.6f}.')
    (pasta / "relatorio.md").write_text("\n".join(linhas), encoding="utf-8")
