"""Gera diagramas sem executar os fluxos ou chamar a API."""
import shutil
from pathlib import Path
from datetime import datetime, timezone
from config import BASE
from fluxos import TriagemBasica, TriagemCompleta
from executar import salvar, hash_arquivo

def main():
    destino = BASE / 'diagramas'
    for nome, classe in [('basico',TriagemBasica),('completo',TriagemCompleta)]:
        fluxo = classe(tracing=False)
        html = Path(fluxo.plot(nome + '.html', show=False))
        shutil.copytree(html.parent, destino / nome, dirs_exist_ok=True)
    salvar(destino / 'conferencia.json', {
        'gerado_em':datetime.now(timezone.utc).isoformat(),
        'kickoff_executado_neste_script':False,
        'hash_fluxos':hash_arquivo(BASE / 'src/fluxos.py'),
        'rascunho':'../analise/desenho_previo.mmd',
        'conferencia':'Duas partidas, and_, três ramos, or_ e laço por registrar_ajuste. As duas arestas do laço são verificadas em testes.py.'})
    print('Diagramas:', destino)

if __name__ == '__main__':
    main()
