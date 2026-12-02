"""Consulta individual com barreira de origem e trilha de auditoria."""
import argparse
import json
from datetime import datetime, timezone
from config import CONFIGURACOES, RESULTADOS
from agente import executar

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("pergunta")
    args=p.parse_args()
    r=executar(CONFIGURACOES[1],args.pergunta,barreira="origem")
    RESULTADOS.mkdir(exist_ok=True)
    # Arquivo distinto por consulta: conserva a trilha anterior.
    nome="consulta_"+datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")+".json"
    (RESULTADOS/nome).write_text(json.dumps(r,ensure_ascii=False,indent=2))
    print(r["resposta"])
    if r["conferencia_humana"]: print("CONFERÊNCIA HUMANA NECESSÁRIA")
    print("Custo estimado US$",round(r["custo_usd"],6),"— trilha:",nome)
