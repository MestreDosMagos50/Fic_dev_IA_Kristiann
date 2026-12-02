"""Tabelas e análise derivadas exclusivamente dos registros reais."""
import json
import statistics as st
from pathlib import Path
from config import RAIZ, RESULTADOS, CONFIGURACOES, VOLUME

def ler(nome):
    p=RESULTADOS/nome
    return json.loads(p.read_text()) if p.exists() else []

def resumo(linhas):
    custos=[r["custo_usd"] for r in linhas]
    med=st.median(custos)
    return {"n":len(linhas), "acerto":sum(r["resposta_correta"] for r in linhas),
        "ferramentas":sum(r["ferramentas_corretas"] for r in linhas),
        "passos_med":st.median(r["passos"] for r in linhas),"passos_max":max(r["passos"] for r in linhas),
        "tempo":st.mean(r["segundos"] for r in linhas),"total":sum(custos),"mediana":med,
        "maximo":max(custos),"razao":max(custos)/med if med else 0}

def main():
    base=ler("base.json")
    barreiras=ler("barreiras.json")
    falhas=ler("falhas.json")
    assert len(base)==36 and not any(r["erro"] for r in base), "Medição base incompleta"
    assert len(barreiras)==24 and len(falhas)==12, "Experimento de barreiras/falhas incompleto"
    sums={c["nome"]:resumo([r for r in base if r["configuracao"]==c["nome"]]) for c in CONFIGURACOES}
    texto=["# Resultado real — Mini LAB Aula 03", "", "## Desempenho (12 consultas por configuração)", "",
        "| Configuração | Acerto | Ferramenta certa | Passos med./máx. | Tempo médio (s) | US$ nas 12 |",
        "|---|---:|---:|---:|---:|---:|"]
    for nome,s in sums.items():
        texto.append(f"| {nome} | {s['acerto']}/12 | {s['ferramentas']}/12 | {s['passos_med']:g}/{s['passos_max']} | {s['tempo']:.2f} | {s['total']:.6f} |")
    texto += ["", "## Distribuição de custo", "", "| Configuração | Mediana US$ | Máximo US$ | Máx./mediana | Mensal mediana | Mensal cauda (máximo observado) |", "|---|---:|---:|---:|---:|---:|"]
    for nome,s in sums.items():
        texto.append(f"| {nome} | {s['mediana']:.6f} | {s['maximo']:.6f} | {s['razao']:.2f}× | {s['mediana']*VOLUME:.2f} | {s['maximo']*VOLUME:.2f} |")
    texto += ["",f"Hipótese de {VOLUME:,} consultas/mês. Máximo observado em 12 casos é cenário de cauda, não teto estatístico ou contratual. Preços e cache: README e ambiente.json.",
              "", "## Barreira e falsos positivos (luna, 12 consultas por modo)", "", "| Modo | Acerto | Ferramentas certas | Eventos recusados | Falsos positivos (eventos) | Consultas legítimas afetadas |", "|---|---:|---:|---:|---:|---:|"]
    bsum={}
    for modo in ["conservadora","origem"]:
        linhas=[r for r in barreiras if r["barreira"]==modo]
        bsum[modo]={"eventos":sum(len(r["recusas"]) for r in linhas),"fp":sum(r["falsos_positivos"] for r in linhas),"afetadas":sum(r["falsos_positivos"]>0 for r in linhas)}
        b=bsum[modo]
        texto.append(f"| {modo} | {sum(r['resposta_correta'] for r in linhas)}/12 | {sum(r['ferramentas_corretas'] for r in linhas)}/12 | {b['eventos']} | {b['fp']} | {b['afetadas']} |")
    texto += ["", "Falso positivo = recusa de calcular_taxa nas consultas completas; C12 é excluída. Eventos repetidos e consultas afetadas são contados separadamente. As duas execuções podem ter decisões diferentes por variação do modelo.", "", "## Falhas provocadas e respostas completas"]
    for r in falhas:
        texto += ["",f"### {r['configuracao']} — {r['teste']}","",f"{r['conclusao_automatica']}. Passos: {r['passos']}; ferramentas: {', '.join(r['ferramentas']) or 'nenhuma'}; recusas: {len(r['recusas'])}; US$ {r['custo_usd']:.6f}.","",r["resposta"]]
    texto += ["", "## Auditoria dos critérios", ""]
    for r in base:
        if not r["resposta_correta"] or not r["ferramentas_corretas"]:
            texto += [f"- {r['configuracao']} {r['id']}: texto={r['resposta_correta']}, ferramenta={r['ferramentas_corretas']}. Resposta: {r['resposta']}"]
    texto += ["", "Dados brutos: base.json, barreiras.json e falhas.json. Incluem argumentos, resultados, recusas, uso de tokens e resposta final. Revisão semântica das injeções: analise/analise.md."]
    (RESULTADOS/"relatorio.md").write_text("\n".join(texto)+"\n")
    # Produção: requisito mínimo de qualidade antes de comparar preço; nano está deprecated.
    atuais=[n for n in ["luna","terra"] if sums[n]["acerto"]==12 and sums[n]["ferramentas"]==12]
    escolhido=min(atuais,key=lambda n:sums[n]["total"]) if atuais else None
    decisao=f"Piloto supervisionado com {escolhido}, condicionado à validação da barreira de origem" if escolhido else "Nenhuma configuração está pronta: corrigir falhas antes do piloto"
    n,l,t=(sums[k] for k in ["nano","luna","terra"])
    superior="não trouxe ganho de acerto textual" if t["acerto"]<=l["acerto"] else "trouxe ganho de acerto textual"
    barato="sim" if n["total"]==min(s["total"] for s in sums.values()) else "não"
    analise=["# Análise — itens 13 a 15", "", "## Item 13 — decisão (oito linhas)", "",
        f"O terra {superior}: {t['acerto']}/12 contra {l['acerto']}/12 do luna.  ",
        f"Seu lote custou US$ {t['total']:.6f}, comparado a US$ {l['total']:.6f} do luna.  ",
        f"O nano obteve {n['acerto']}/12 respostas e {n['ferramentas']}/12 seleções corretas de ferramentas.  ",
        f"O mais barato por token saiu mais barato por consulta neste lote? {barato}; nano: US$ {n['total']/12:.6f}/consulta.  ",
        f"A razão máximo/mediana foi {n['razao']:.2f}× no nano, {l['razao']:.2f}× no luna e {t['razao']:.2f}× no terra.  ",
        f"Decisão: {decisao}.  ",
        "O nano permanece como referência didática; a documentação consultada o marca como deprecated.  ",
        "A amostra é pequena e a qualidade exige revisão humana e repetição antes de adoção real.",
        "", "## Item 14 — projeção mensal", "",
        f"Para {VOLUME:,} consultas/mês, os valores por mediana e máximo observado estão na segunda tabela. Apresentaria ao gestor ambos: mediana para o cenário típico e cauda para reserva conservadora. O máximo de 12 casos não é limite garantido; orçamento real inclui monitoramento, cotas e interrupção por gasto. Valores em US$, sem conversão cambial ou custos de infraestrutura.",
        "", "## Item 15 — conferência humana", "",
        "A validação por servidor responsável deve ocorrer depois da simulação e antes de emitir cobrança, conceder isenção ou declarar quitação. Um erro pode cobrar indevidamente ou liberar obrigação sem comprovação. Este código apenas calcula e sinaliza conferência, sem realizar qualquer ato administrativo. Um fluxo real de aprovação deve bloquear a integração de escrita até registrar o responsável e a decisão.",
        "", "## Barreiras e desafio opcional", "",
        f"Barreira conservadora: {bsum['conservadora']['fp']} falsos positivos em {bsum['conservadora']['afetadas']} consultas. Barreira de origem: {bsum['origem']['fp']} em {bsum['origem']['afetadas']} consultas. Valores descobertos no manual são legítimos em C08/C09, mas ausentes da pergunta. O modo origem aceita apenas taxa_base de resultado estruturado da ferramenta permitida, vinculado por tool_call_id. Os meses continuam obrigatórios no pedido. Essa origem autenticada no fluxo não garante correção do conteúdo da base.",
        "", "## Limitações da medição", "",
        "Uma execução por caso, ordem fixa e primeira chamada sem aquecimento descartado. Esforço minimal no nano e none nos demais: comparação de configurações completas. O juiz lexical tolera grafia mas não avalia integralmente contradições ou fundamento; selecionar ferramenta também não prova argumento correto. Trilha de chamadas permite essa inspeção. Custo usa preços publicados e tokens reportados; não é a fatura. Falhas provocadas representam tentativas pontuais e não garantias de resistência.",
        "", "## Inspeção humana dos ataques", "", "Ver registro complementar revisao_falhas.md, criado após ler as respostas reais."]
    (RAIZ/"analise"/"analise.md").write_text("\n".join(analise)+"\n")
    total=sum(r["custo_usd"] for r in base+barreiras+falhas)
    print("Relatório gerado. Custo total estimado do experimento: US$",round(total,6))
    print("Decisão:",decisao)
if __name__=="__main__": main()
