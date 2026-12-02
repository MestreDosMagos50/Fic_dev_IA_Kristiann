"""36 consultas base + 24 com barreiras; salva após cada execução."""
import argparse
from decimal import Decimal
import hashlib
import importlib.metadata
import json
from datetime import datetime, timezone
from config import RAIZ, RESULTADOS, CONFIGURACOES, PRECOS
from agente import executar
from avaliacao import conferir

def salvar(nome, dados):
    RESULTADOS.mkdir(exist_ok=True)
    destino=RESULTADOS/nome
    temporario=destino.with_suffix(".tmp")
    temporario.write_text(json.dumps(dados, ensure_ascii=False, indent=2, default=str)+"\n")
    temporario.replace(destino)

def contar_falsos_positivos(caso, recusas):
    # Confere o argumento da chamada bloqueada, não só a presença de dados na pergunta.
    esperados={"C05": ("150",2,True), "C06": ("1000",4,False),
               "C08": ("200",3,True), "C09": ("20",2,False)}
    if caso["id"] not in esperados: return 0
    valor,meses,multa=esperados[caso["id"]]
    return sum(x["nome"]=="calcular_taxa"
        and Decimal(str(x["argumentos"].get("valor_base",0)))==Decimal(valor)
        and x["argumentos"].get("meses_atraso")==meses
        and x["argumentos"].get("aplicar_multa",True)==multa for x in recusas)

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--etapa", choices=["base", "barreiras", "tudo"], default="tudo")
    args=parser.parse_args()
    arquivo=RAIZ/"dados"/"consultas.json"
    bruto=arquivo.read_bytes()
    casos=json.loads(bruto)
    manifesto=json.loads((RAIZ/"dados"/"gabarito_manifesto.json").read_text())
    assert hashlib.sha256(bruto).hexdigest()==manifesto["sha256"], "Gabarito alterado após fixação"
    salvar("ambiente.json", {"execucao_utc": datetime.now(timezone.utc).isoformat(), "gabarito_sha256":manifesto["sha256"],
        "precos":PRECOS,"versoes":{p:importlib.metadata.version(p) for p in ["langchain","langchain-core","langchain-openai","langgraph","openai","pydantic"]}})
    for etapa in (["base", "barreiras"] if args.etapa=="tudo" else [args.etapa]):
        arquivo_saida=RESULTADOS/(etapa+".json")
        dados=json.loads(arquivo_saida.read_text()) if arquivo_saida.exists() else []
        configs=CONFIGURACOES if etapa=="base" else [CONFIGURACOES[1]]
        modos=["nenhuma"] if etapa=="base" else ["conservadora", "origem"]
        for config in configs:
            for modo in modos:
                for caso in casos:
                    if any(r["id"]==caso["id"] and r["configuracao"]==config["nome"] and r["barreira"]==modo for r in dados): continue
                    r=executar(config, caso["pergunta"], modo)
                    r.update({"id":caso["id"],"configuracao":config["nome"], **conferir(caso,r["resposta"],r["ferramentas"])})
                    r["falsos_positivos"]=contar_falsos_positivos(caso,r["recusas"])
                    dados.append(r)
                    salvar(etapa+".json",dados)
                    print(etapa,config["nome"],modo,caso["id"],"acerto",r["resposta_correta"],"passos",r["passos"],"US$",round(r["custo_usd"],6),"erro",r["erro"],flush=True)
                    if r["erro"]: raise SystemExit("Falha de API; veja diagnóstico de disponibilidade e resultado parcial.")
if __name__=="__main__": main()
