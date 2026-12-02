"""Atualiza os dados da prévia HTML sem iniciar servidor nem expor credenciais."""
import json
from pathlib import Path
from servidor import snapshot

def main():
    dados = json.dumps(snapshot(),ensure_ascii=False).replace('\u2028','\\u2028').replace('\u2029','\\u2029')
    destino = Path(__file__).resolve().parent/'dados.js'
    destino.write_text('window.LAB_INICIAL = '+dados+';\n',encoding='utf-8')
    print('Prévia atualizada:', destino.parent/'index.html')

if __name__=='__main__':
    main()
