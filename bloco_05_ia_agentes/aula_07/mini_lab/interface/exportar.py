"""Gera o retrato local dos resultados para abrir a interface sem servidor."""
import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
ARQUIVOS = {
    'inspecao': 'inspecao_eliminacao.json', 'vazamento': 'vazamento.json',
    'expurgo': 'expurgo.json', 'virada': 'ponto_virada.json',
}


def ler_json(caminho):
    if not caminho.is_file():
        return None
    return json.loads(caminho.read_text(encoding='utf-8'))


def coletar(base=BASE):
    rodadas = []
    for pasta in sorted((base / 'resultados').iterdir(), reverse=True):
        if not pasta.is_dir() or not (pasta / 'manifesto.json').is_file():
            continue
        rodada = {'id': pasta.name, 'manifesto': ler_json(pasta / 'manifesto.json'),
                  'configuracoes': [], 'avisos': []}
        for codigo in 'ABCDE':
            caminho = pasta / f'configuracao_{codigo}.json'
            if caminho.is_file():
                rodada['configuracoes'].append(ler_json(caminho))
        for chave, nome in ARQUIVOS.items():
            rodada[chave] = ler_json(pasta / nome)
        rodadas.append(rodada)
    exemplos = {}
    for n in range(1, 5):
        nome = f'exemplo{n:02}.py'
        exemplos[str(n)] = {'nome': nome, 'codigo': (base.parent / 'exemplos_referencia' / nome).read_text(encoding='utf-8')}
    # Lista explícita: nunca lê .env, credenciais ou bancos de dados.
    implementacao = {nome: (base / nome).read_text(encoding='utf-8')
                     for nome in ('agente.py', 'medicao.py', 'privacidade.py', 'executar.py', 'simulador.py')}
    return {'gerado_em': datetime.now(timezone.utc).isoformat(),
            'roteiro': ler_json(base / 'dados/roteiro_atendimento.json'),
            'rodadas': rodadas, 'exemplos': exemplos, 'implementacao': implementacao}


def exportar(base=BASE, destino=None):
    destino = destino or base / 'interface/dados.js'
    payload = json.dumps(coletar(base), ensure_ascii=False, separators=(',', ':'))
    payload = payload.replace('<', '\\u003c').replace('\u2028', '\\u2028').replace('\u2029', '\\u2029')
    destino.write_text('window.AULA07_DADOS = ' + payload + ';\n', encoding='utf-8')
    return destino


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--destino', type=Path)
    args = parser.parse_args()
    caminho = exportar(destino=args.destino)
    print(f'Resultados atualizados: {caminho}')
