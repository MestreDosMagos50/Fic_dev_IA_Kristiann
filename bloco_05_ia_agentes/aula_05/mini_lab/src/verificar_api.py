"""Testa a configuração usada pelo projeto com uma resposta curta, sem exibir a chave."""
import argparse
import json
import os
from datetime import datetime, timezone
from dotenv import dotenv_values
from config import BASE, MODELO

def verificar(somente_config=False):
    local = BASE / '.env'
    chave_local = (dotenv_values(local).get('OPENAI_API_KEY') or '').strip() if local.is_file() else ''
    chave_ativa = os.getenv('OPENAI_API_KEY','').strip()
    registro = {'verificado_em':datetime.now(timezone.utc).isoformat(),
        'env_local_existe':local.is_file(), 'chave_local_presente':bool(chave_local),
        'chave_configurada':bool(chave_ativa),
        'configuracao_usa_chave_local':bool(chave_local) and chave_ativa == chave_local,
        'modelo':MODELO, 'autenticacao_confirmada':False, 'modelo_confirmado':False}
    if somente_config:
        registro['resultado'] = 'Configuração conferida; nenhuma requisição à API.'
    elif not chave_ativa:
        registro['resultado'] = 'OPENAI_API_KEY ausente ou vazia.'
    else:
        from openai import OpenAI, APIConnectionError, APIStatusError
        with OpenAI(api_key=chave_ativa,timeout=15,max_retries=0) as client:
            try:
                resposta = client.chat.completions.create(model=MODELO,
                    messages=[{'role':'user','content':'Responda apenas OK.'}],
                    max_completion_tokens=32,reasoning_effort='none',temperature=1)
                registro.update(autenticacao_confirmada=True,modelo_confirmado=True,
                    resultado='Chave, conexão e chamada ao modelo funcionando.')
                if resposta.usage:
                    registro['consumo'] = resposta.usage.model_dump()
            except APIConnectionError as exc:
                registro.update(erro_tipo=type(exc).__name__,
                    resultado='Sem resposta da API: verificar conexão neste ambiente. A chave não foi validada.')
            except APIStatusError as exc:
                mensagens={400:'A API recusou os parâmetros; verificar compatibilidade do modelo.',
                           401:'A API recusou a autenticação.',403:'A API recusou a permissão.',
                           404:'Modelo ou recurso não encontrado.',429:'Limite de uso ou cota informado pela API.'}
                registro.update(erro_tipo=type(exc).__name__,status_http=exc.status_code,
                    resultado=mensagens.get(exc.status_code,'A API retornou erro HTTP.'))
    destino = BASE / 'resultados/verificacao_chave_local.json'
    destino.parent.mkdir(parents=True,exist_ok=True)
    destino.write_text(json.dumps(registro,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    return registro

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--somente-config',action='store_true')
    args=parser.parse_args()
    r=verificar(args.somente_config)
    print(json.dumps(r,ensure_ascii=False,indent=2))
    raise SystemExit(0 if r['modelo_confirmado'] or args.somente_config else 1)
