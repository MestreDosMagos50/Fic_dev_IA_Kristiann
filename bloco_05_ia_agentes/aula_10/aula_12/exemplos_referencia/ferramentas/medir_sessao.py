# ============================================================
# Aula 12 – Agentes e Subagentes no OpenCode
# Módulo: Agentes Autônomos | Curso: Formação em IA – UNEMAT/RISC
# Exemplo 02: Consumo de tokens de uma sessão e dos subagentes
# Seção 7.1 – Medição pela sessão exportada
# Requisitos: nenhum (biblioteca padrão do Python 3.10 ou superior)
# ============================================================
"""Resume o consumo de uma sessão do OpenCode e das sessões filhas.

Lê a sessão exportada com `opencode export ID`, localiza cada chamada à
ferramenta `task` e exporta também a sessão filha que ela criou. Para cada
sessão, imprime o agente, o modelo, os tokens de entrada, de cache e de saída,
o tamanho do contexto na última chamada ao modelo, que é a medida de quanto
a janela daquela sessão estava ocupada ao terminar, e o custo estimado.

O OpenCode registra custo zero para modelos cujo preço não conhece, e por isso
o custo é calculado aqui com a tabela PRECOS, em dólares por milhão de tokens,
copiada de https://developers.openai.com/api/docs/pricing (contexto curto).
Confira a página antes de usar: os preços mudam.

Uso: python3 ferramentas/medir_sessao.py ID_DA_SESSAO
"""
import json
import subprocess
import sys
import tempfile

# modelo: (entrada, entrada em cache, saída), em US$ por milhão de tokens
PRECOS = {
    "gpt-5.6-luna": (0.20, 0.02, 1.20),
    "gpt-5.6-terra": (2.00, 0.20, 12.00),
    "gpt-5.6-sol": (4.00, 0.40, 20.00),
}


def exportar(sessao: str) -> dict:
    # A saída vai para um arquivo, e não para um pipe: por um pipe, o
    # `opencode export` corta sessões longas em 64 KB.
    with tempfile.TemporaryFile(mode="w+", encoding="utf-8") as arq:
        subprocess.run(["opencode", "export", sessao], stdout=arq,
                       stderr=subprocess.DEVNULL, check=True)
        arq.seek(0)
        saida = arq.read()
    return json.loads(saida[saida.index("{"):])


def resumir(dados: dict) -> dict:
    entrada = cache = saida = 0
    contexto = 0
    modelo = "-"
    filhas = []
    for msg in dados["messages"]:
        info = msg["info"]
        tok = info.get("tokens")
        if info.get("role") == "assistant" and tok:
            entrada += tok["input"]
            cache += tok["cache"]["read"]
            saida += tok["output"] + tok.get("reasoning", 0)
            contexto = tok["input"] + tok["cache"]["read"] + tok["output"]
            modelo = info.get("modelID", modelo)
        for parte in msg["parts"]:
            if parte.get("type") == "tool" and parte.get("tool") == "task":
                filha = (parte["state"].get("metadata") or {}).get("sessionId")
                if filha:
                    filhas.append(filha)
    p_ent, p_cache, p_sai = PRECOS.get(modelo, (0, 0, 0))
    custo = (entrada * p_ent + cache * p_cache + saida * p_sai) / 1_000_000
    return {"agente": dados["info"].get("agent") or "-", "modelo": modelo,
            "entrada": entrada, "cache": cache, "saida": saida,
            "contexto": contexto, "custo": custo, "filhas": filhas}


def main() -> None:
    raiz = resumir(exportar(sys.argv[1]))
    linhas = [("principal", raiz)] + [(f"  {i}", resumir(exportar(f)))
                                      for i, f in enumerate(raiz["filhas"], 1)]
    print(f"{'sessão':<10} {'agente':<18} {'modelo':<14} {'entrada':>8} "
          f"{'cache':>8} {'saída':>7} {'contexto':>9} {'US$':>8}")
    total = {"entrada": 0, "cache": 0, "saida": 0, "custo": 0.0}
    for rotulo, r in linhas:
        print(f"{rotulo:<10} {r['agente']:<18} {r['modelo']:<14} {r['entrada']:>8} "
              f"{r['cache']:>8} {r['saida']:>7} {r['contexto']:>9} {r['custo']:>8.4f}")
        for k in total:
            total[k] += r[k]
    print(f"{'total':<10} {'':<18} {'':<14} {total['entrada']:>8} "
          f"{total['cache']:>8} {total['saida']:>7} {'':>9} {total['custo']:>8.4f}")


if __name__ == "__main__":
    main()
