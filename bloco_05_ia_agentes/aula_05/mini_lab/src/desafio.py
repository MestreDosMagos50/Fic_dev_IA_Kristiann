"""Mede a regra sem API; compara a mesma classificação com o modelo quando solicitado."""
import argparse
import json
import time
from datetime import datetime, timezone
from config import BASE, MODELO
from fluxos import Documento, Pedido, classificar_regra, classificar_modelo
from medicao import CHAMADAS, instrumentar, resumo
from executar import salvar, hash_arquivo

def medir(com_modelo=False):
    fonte = BASE / 'dados/manifestacoes.json'
    casos = [c for c in json.loads(fonte.read_text()) if 'documento' in c]
    instrumentar()
    linhas = []
    for caso in casos:
        inicio_http = len(CHAMADAS)
        inicio = time.perf_counter()
        rotulo = classificar_regra(Documento(**caso['documento']))
        regra = {'categoria':rotulo, 'correto':rotulo == caso['classe_esperada'],
                 'segundos':time.perf_counter() - inicio, **resumo(inicio_http)}
        linha = {'id':caso['id'], 'esperado':caso['classe_esperada'], 'regra':regra,
                 'modelo':None, 'economia_medida':None}
        if com_modelo:
            inicio_http = len(CHAMADAS)
            inicio = time.perf_counter()
            try:
                resposta = classificar_modelo(Pedido(texto=caso['texto'], documento=caso['documento']))
                linha['modelo'] = {'categoria':resposta.categoria, 'motivo':resposta.motivo,
                    'correto':resposta.categoria == caso['classe_esperada'],
                    'segundos':time.perf_counter()-inicio, **resumo(inicio_http)}
                linha['economia_medida'] = linha['modelo']['chamadas_http'] - regra['chamadas_http']
            except Exception as exc:
                linha['modelo'] = {'erro_tipo':type(exc).__name__,
                    'status':'não concluído; verificar conexão e modelo', **resumo(inicio_http)}
                # Mesmo bloqueio de conexão para todos os casos: não insiste.
                linhas.append(linha)
                for restante in casos[len(linhas):]:
                    r = classificar_regra(Documento(**restante['documento']))
                    linhas.append({'id':restante['id'],'esperado':restante['classe_esperada'],
                        'regra':{'categoria':r,'correto':r==restante['classe_esperada'],
                                 'chamadas_http':0,'sucessos_http':0,'segundos':None,
                                 'tokens_entrada':0,'tokens_saida':0,'requisicoes':[]},
                        'modelo':None,'economia_medida':None})
                break
        linhas.append(linha)
    registro = {'gerado_em':datetime.now(timezone.utc).isoformat(), 'modelo':MODELO,
        'hash_dados':hash_arquivo(fonte), 'escopo':'somente a classificação; sem geração de resposta ou parecer',
        'casos':linhas, 'chamadas_regra':sum(c['regra']['chamadas_http'] for c in linhas),
        'acertos_regra':sum(c['regra']['correto'] for c in linhas),
        'comparacao_concluida':all(c.get('modelo') and c['modelo'].get('correto') is not None for c in linhas),
        'economia_esperada_por_pedido':1,
        'limite':'A economia de uma chamada é uma estimativa até haver comparação concluída. Metadados precisam ser conferidos.'}
    destino = BASE / 'resultados/desafio'
    salvar(destino / ('comparacao_modelo.json' if com_modelo else 'regra.json'), registro)
    return registro

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--com-modelo', action='store_true')
    args = parser.parse_args()
    r = medir(args.com_modelo)
    print(json.dumps({k:v for k,v in r.items() if k != 'casos'}, ensure_ascii=False, indent=2))
