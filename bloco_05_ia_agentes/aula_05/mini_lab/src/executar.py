"""Experimento reproduzível, com checkpoints por configuração e registros reais."""
import argparse
import csv
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import platform
import shutil
from datetime import datetime, timezone
from config import BASE, MODELO
from medicao import CHAMADAS, instrumentar, resumo
from equipe import hierarquia, PERFIS
from fluxos import TriagemBasica, TriagemCompleta
from crewai.flow.async_feedback import HumanFeedbackPending
from crewai.flow.persistence import SQLiteFlowPersistence

def salvar(path, objeto):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporario = path.with_suffix(path.suffix + '.tmp')
    temporario.write_text(json.dumps(objeto, ensure_ascii=False, indent=2), encoding='utf-8')
    temporario.replace(path)

def ler(path):
    return json.loads(path.read_text(encoding='utf-8'))

def hash_arquivo(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def delegacoes(resultado, caso_id):
    eventos = [x for x in resultado['eventos'] if x['tarefa'] == caso_id]
    return eventos, sorted({x['colega'] for x in eventos if x['colega'] and not x['falha']})

def relatorio(destino, casos):
    linhas = ['# Resultado do Mini LAB — Aula 05', '',
        'Casos fictícios; revisão roteirizada identificada como simulação. Nenhuma resposta foi enviada.', '',
        '## Processo hierárquico', '',
        '| Gerente | Caso | Área esperada | Especialistas consultados com sucesso |',
        '|---|---|---|---|']
    if not any(destino.glob('hierarquia_*.json')):
        linhas.insert(4, 'As duas configurações hierárquicas ainda não têm execução concluída. Consulte falha.json quando presente.\n')
    multiplos = {}
    contagens = {}
    for tipo in ('automatico', 'definido'):
        path = destino / f'hierarquia_{tipo}.json'
        if not path.exists():
            continue
        r = ler(path)
        multiplos[tipo] = 0
        contagens[tipo] = r['medicao']['chamadas_http']
        for c in casos:
            eventos, colegas = delegacoes(r, c['id'])
            multiplos[tipo] += len(colegas) > 1
            linhas.append(f"| {tipo} | {c['id']} | {c['area_esperada']} | {', '.join(colegas) or 'Nenhuma registrada'} |")
        linhas += ['', f"{tipo}: {contagens[tipo]} chamadas HTTP; token_usage do CrewAI: {r['token_usage']}", '']
    if multiplos:
        linhas += [f"Manifestações com mais de um especialista: {multiplos} (de seis em cada configuração).", '']
    linhas += ['## Flows e desafio opcional', '',
               '| Configuração | Caso | Esperado | Ramo | Chamadas HTTP | Status | Pareceres |',
               '|---|---|---|---|---:|---|---:|']
    tabela = []
    for path in sorted(destino.glob('flow_*.json')):
        r = ler(path)
        if 'estado' not in r:
            continue
        e = r['estado']
        tabela.append({'configuracao':r['configuracao'], 'caso':e['caso_id'],
                       'esperado':r['esperado'], 'ramo':e['ramo'],
                       'chamadas_http':r['medicao']['chamadas_http'], 'status':e['status'],
                       'pareceres':len(e['pareceres'])})
        x = tabela[-1]
        linhas.append('| ' + ' | '.join(str(v) for v in x.values()) + ' |')
    if tabela:
        with (destino / 'medicoes.csv').open('w', newline='', encoding='utf-8') as arq:
            writer = csv.DictWriter(arq, fieldnames=list(tabela[0]))
            writer.writeheader()
            writer.writerows(tabela)
    pares = {}
    for c in casos:
        modelo = destino / f"flow_completo_modelo_{c['id']}.json"
        regra = destino / f"flow_completo_regra_{c['id']}.json"
        if modelo.exists() and regra.exists():
            a, b = ler(modelo), ler(regra)
            pares[c['id']] = a['medicao']['chamadas_http'] - b['medicao']['chamadas_http']
    diferenca = (f'Diferença observada de chamadas (modelo menos regra): {pares}.'
                 if pares else 'Diferença de chamadas ainda não medida: faltam pares de execuções concluídas.')
    linhas += ['', diferenca, '',
        'Os ramos pública e tarja usam textos determinísticos; o classificador consome uma chamada. '
        'A equipe de restrição é executada em cada redação/revisão, e a classificação de cada parecer '
        'também pode consumir chamada. O total HTTP inclui conversões e retentativas, sem pressupor '
        'igualdade com successful_requests do CrewAI.', '',
        '## Análise solicitada — oito linhas', '',
        '1. Na triagem das seis manifestações, não se conhecia o especialista antes da leitura; por isso usamos hierarquia.',
        '2. O gerente automático recebe apenas o modelo, e o definido recebe a regra de distribuição na história.',
        '3. Nas solicitações documentais não se conhecia o desfecho; o Flow escolhe pública, tarja ou restrita.',
        '4. A classificação espera o protocolo e a conferência em código por and_; or_ reúne os caminhos alternativos.',
        '5. Dentro da restrição a ordem já é conhecida: análise de conformidade e redação, em equipe sequencial.',
        '6. A regra de metadados elimina uma chamada de classificação por pedido; a diferença total deve ser conferida em execuções concluídas.',
        '7. A conferência humana é obrigatória antes da confirmação de uma resposta restritiva, pois a autoridade decide e assina.',
        '8. human_feedback permite ajustar e aprovar como etapas distintas; human_input serviria para corrigir apenas a tarefa.', '',
        '## Conferência do banco e limites', '',
        'Cada flow completo inclui estado_lido_sqlite e verificacao_banco. O histórico é copiado '
        'explicitamente para o estado Pydantic, pois human_feedback_history é atributo do runtime. '
        'Uma nova instância é criada por pedido, e o diagrama é gerado antes das chamadas.', '',
        'Uma rodada em seis casos não prova superioridade de gerente ou modelo. A regra só vale '
        'com metadados previamente conferidos; produzir esses metadados pode exigir trabalho humano. '
        'A simulação testa a integração, sem representar aprovação humana real. '
        'Para o cumprimento literal do item 1, inserir manifestações reais anonimizadas.']
    (destino / 'relatorio.md').write_text('\n'.join(linhas) + '\n', encoding='utf-8')

def executar_flow(destino, caso, classe, configuracao, banco, simular):
    path = destino / f"flow_{configuracao}_{caso['id']}.json"
    if path.exists():
        return
    fluxo = classe(persistence=banco, tracing=False) if classe is TriagemCompleta else classe(tracing=False)
    inicio = len(CHAMADAS)
    inputs = {'caso_id':caso['id'], 'texto':caso['texto'], 'documento':caso['documento'],
              'modo_classificacao':'regra' if configuracao.endswith('regra') else 'modelo',
              'modo_revisao':'simulada' if simular else 'pendente'}
    resultado = fluxo.kickoff(inputs=inputs)
    estado = fluxo.state.model_dump(mode='json')
    registro = {'configuracao':configuracao, 'esperado':caso['classe_esperada'],
                'estado':estado, 'medicao':resumo(inicio),
                'pendente': isinstance(resultado, HumanFeedbackPending)}
    if classe is TriagemCompleta:
        gravado = banco.load_state(fluxo.state.id)
        registro['estado_lido_sqlite'] = gravado
        registro['verificacao_banco'] = {
            'estado_identico':gravado == estado,
            'historico_completo':gravado['pareceres'] == estado['pareceres'],
            'aprovacao_simulada':estado['status'] == 'aprovada_em_simulacao'}
        if gravado != estado:
            raise AssertionError('Estado lido do SQLite diverge do estado final.')
    salvar(path, registro)
    print(f"{configuracao} {caso['id']}: {estado['status']} — {registro['medicao']['chamadas_http']} chamadas", flush=True)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--etapa', choices=['todos','hierarquia','fluxos'], default='todos')
    parser.add_argument('--retomar', type=Path)
    parser.add_argument('--simular-revisao', action='store_true',
                        help='Roteiro de ajuste e aprovação FICTÍCIOS para testar a integração.')
    args = parser.parse_args()
    if not os.getenv('OPENAI_API_KEY'):
        parser.error('OPENAI_API_KEY ausente no ambiente e no .env da aula 02.')
    destino = args.retomar.resolve() if args.retomar else BASE / 'resultados' / datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    destino.mkdir(parents=True, exist_ok=True)
    (BASE / 'resultados/ULTIMA_TENTATIVA.txt').write_text(destino.name + '\n', encoding='utf-8')
    dados = BASE / 'dados/manifestacoes.json'
    casos = ler(dados)
    manifesto = {'modelo':MODELO, 'hash_dados':hash_arquivo(dados),
                 'simular_revisao':args.simular_revisao,
                 'python':platform.python_version(),
                 'versoes':{p:importlib.metadata.version(p) for p in ['crewai','openai','pydantic','python-dotenv']},
                 'hash_fontes':{str(p.relative_to(BASE)):hash_arquivo(p) for p in sorted((BASE/'src').glob('*.py'))}}
    if (destino / 'manifesto.json').exists():
        antigo = ler(destino / 'manifesto.json')
        for campo in ['modelo','hash_dados','simular_revisao']:
            if antigo[campo] != manifesto[campo]:
                parser.error(f'Retomada incompatível: {campo} mudou.')
    else:
        salvar(destino / 'manifesto.json', manifesto)
        shutil.copy2(dados, destino / 'manifestacoes_antes_da_execucao.json')
    instrumentar()
    banco = SQLiteFlowPersistence(str(destino / 'flow_states.db'))
    print('Resultados: ' + str(destino), flush=True)
    # plot ocorre antes de qualquer kickoff e sua pasta inteira é preservada.
    diagramas = destino / 'diagramas'
    if not (diagramas / 'conferencia.json').exists():
        diagramas.mkdir(exist_ok=True)
        for nome, cls in [('basico',TriagemBasica), ('completo',TriagemCompleta)]:
            fluxo = cls(persistence=banco, tracing=False)
            html = Path(fluxo.plot(nome + '.html', show=False))
            shutil.copytree(html.parent, diagramas / nome, dirs_exist_ok=True)
        salvar(diagramas / 'conferencia.json', {
            'gerado_antes_de_kickoff':True,
            'basico':'registrar → classificar → três ramos exclusivos → arquivar por or_',
            'completo':'registrar + conferir → and_ → classificar → pública/tarja/restrita; restrita → equipe → parecer → ajustar/aprovada → or_ → arquivar',
            'rascunho_previo':'../../../analise/desenho_previo.mmd'})
    try:
        if args.etapa in ['todos','hierarquia']:
            for tipo in ['automatico','definido']:
                path = destino / f'hierarquia_{tipo}.json'
                if path.exists():
                    continue
                inicio = len(CHAMADAS)
                resultado = hierarquia(casos, tipo)
                resultado['medicao'] = resumo(inicio)
                salvar(path, resultado)
                print(f"Gerente {tipo}: {resultado['medicao']['chamadas_http']} chamadas", flush=True)
        if args.etapa in ['todos','fluxos']:
            for configuracao, cls in [('basico_modelo',TriagemBasica),
                                      ('completo_modelo',TriagemCompleta),
                                      ('completo_regra',TriagemCompleta)]:
                for caso in [c for c in casos if 'documento' in c]:
                    executar_flow(destino, caso, cls, configuracao, banco, args.simular_revisao)
    except Exception as exc:
        # Sem texto livre da exceção para não persistir detalhes de credenciais.
        salvar(destino / 'falha.json', {'tipo':type(exc).__name__, 'medicao':resumo(),
                                      'auditoria':getattr(exc, 'auditoria', None)})
        raise
    finally:
        relatorio(destino, casos)
    (BASE / 'resultados/ULTIMA_EXECUCAO.txt').write_text(destino.name + '\n', encoding='utf-8')
    print('Relatório: ' + str(destino / 'relatorio.md'), flush=True)

if __name__ == '__main__':
    main()
