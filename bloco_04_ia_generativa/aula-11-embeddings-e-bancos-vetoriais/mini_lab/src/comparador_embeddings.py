"""Mini LAB da Aula 11: indexação, avaliação e comparação reproduzível."""

import argparse
import importlib.metadata
import json
import os
import platform
import sys
from datetime import datetime, timezone
from pathlib import Path
from time import perf_counter

from dados import LAB, assinatura, carregar_dados
from embeddings import EmbeddingsLocal, EmbeddingsOpenAI, MODELO_LOCAL, MODELO_OPENAI
from metricas import calcular_metricas, posicao_correta
from relatorios import gerar_relatorios


def salvar_json(caminho: Path, dados: object) -> None:
    caminho.parent.mkdir(parents=True, exist_ok=True)
    temporario = caminho.with_suffix(".tmp")
    temporario.write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temporario.replace(caminho)


def ambiente() -> dict:
    versoes = {}
    for pacote in ("openai", "chromadb", "sentence-transformers", "torch", "numpy"):
        try:
            versoes[pacote] = importlib.metadata.version(pacote)
        except importlib.metadata.PackageNotFoundError:
            versoes[pacote] = None
    return {"python": sys.version.split()[0], "sistema": platform.platform(),
            "cpu": platform.machine(), "cpus_logicas": os.cpu_count(), "pacotes": versoes}


def avaliar_consulta(colecao, provedor, consulta: dict) -> dict:
    from banco_vetorial import buscar

    inicio = perf_counter()
    vetor = provedor.gerar([consulta["texto"]], consulta=True)[0]
    ranking = buscar(colecao, vetor)
    return {
        "id": consulta["id"], "texto": consulta["texto"], "esperado": consulta["esperado"],
        "posicao": posicao_correta([n["id"] for n in ranking], consulta["esperado"]),
        "tempo_s": perf_counter() - inicio, "ranking": ranking,
    }


def executar_modelo(chave: str, acervo: list[dict], consultas: list[dict],
                    offline: bool, pasta_banco: Path) -> dict:
    from banco_vetorial import abrir_colecao, buscar_por_numero, indexar

    inicio = perf_counter()
    provedor = EmbeddingsLocal(offline=offline) if chave == "local" else EmbeddingsOpenAI()
    colecao = abrir_colecao(pasta_banco, acervo, provedor.nome, provedor.dimensoes)
    preparacao = perf_counter() - inicio
    inicio = perf_counter()
    vetores = provedor.gerar([n["texto"] for n in acervo])
    geracao = perf_counter() - inicio
    inicio = perf_counter()
    indexar(colecao, acervo, vetores)
    indexacao = perf_counter() - inicio
    # Verifica persistência abrindo novamente a coleção já gravada.
    reaberta = abrir_colecao(pasta_banco, acervo, provedor.nome, provedor.dimensoes)
    if reaberta.count() != 12:
        raise RuntimeError("O banco reaberto não contém os 12 trechos.")
    linhas = [avaliar_consulta(reaberta, provedor, q) for q in consultas if q["categoria"] == "semantica"]
    tokens_semanticos = provedor.tokens
    consulta_numero = next(q for q in consultas if q["categoria"] == "numero")
    numerica = avaliar_consulta(reaberta, provedor, consulta_numero)
    inicio = perf_counter()
    numerica["ids_filtro"] = buscar_por_numero(reaberta, consulta_numero["filtro"])
    numerica["tempo_filtro_s"] = perf_counter() - inicio
    busca = sum(q["tempo_s"] for q in linhas)
    return {
        "status": "concluido", "modelo": provedor.nome, "dimensoes": provedor.dimensoes,
        "medido_em_utc": datetime.now(timezone.utc).isoformat(),
        "colecao": colecao.name, "ambiente": ambiente(),
        "tempos_s": {"preparacao": preparacao, "embeddings_acervo": geracao,
                     "indexacao": indexacao, "consultas_semanticas": busca,
                     "total_semantico": geracao + indexacao + busca},
        "tokens_api_semanticos": tokens_semanticos, "tokens_api_com_q09": provedor.tokens,
        "metricas": calcular_metricas([q["posicao"] for q in linhas]),
        "consultas": linhas, "consulta_numero": numerica,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--modelo", choices=("ambos", "local", "openai"), default="ambos")
    parser.add_argument("--offline", action="store_true", help="E5 usa somente pesos já em cache.")
    parser.add_argument("--validar", action="store_true", help="Valida acervo e gabarito sem dependências ou rede.")
    parser.add_argument("--env-file", type=Path, default=LAB / ".env")
    parser.add_argument("--resultados", type=Path, default=LAB / "resultados")
    parser.add_argument("--banco", type=Path, default=LAB / "chroma_db")
    args = parser.parse_args()
    acervo, consultas = carregar_dados()
    fingerprint = assinatura({"acervo": acervo, "consultas": consultas})
    print(f"Validação OK: 12 trechos, 4 assuntos, 8 paráfrases sem palavras repetidas e Q09. SHA256: {fingerprint}")
    if args.validar:
        return 0
    from dotenv import load_dotenv

    # Somente o arquivo explícito e as variáveis já exportadas; não busca chaves em outras aulas.
    load_dotenv(args.env_file)
    args.resultados.mkdir(parents=True, exist_ok=True)
    manifesto = {"dados_sha256": fingerprint, "definido_antes_da_execucao": True,
                 "gravado_em_utc": datetime.now(timezone.utc).isoformat(),
                 "gabarito": [{"id": q["id"], "esperado": q["esperado"]} for q in consultas]}
    salvar_json(args.resultados / "gabarito_previo.json", manifesto)
    nomes = {"openai": MODELO_OPENAI, "local": MODELO_LOCAL}
    resultados = {}
    for chave, nome in nomes.items():
        caminho = args.resultados / f"avaliacao_{chave}.json"
        anterior = json.loads(caminho.read_text(encoding="utf-8")) if caminho.exists() else {}
        resultados[chave] = anterior if anterior.get("dados_sha256") == fingerprint else {
            "modelo": nome, "status": "pendente", "motivo": "Não executado", "dados_sha256": fingerprint,
        }
    erro = False
    for chave in nomes:
        if args.modelo not in ("ambos", chave):
            continue
        key = os.getenv("OPENAI_API_KEY", "").strip()
        if chave == "openai" and (not key or key.lower().startswith(("sua", "your", "sk-xxxx"))):
            resultado = {"modelo": nomes[chave], "status": "pendente", "motivo": "Sem OPENAI_API_KEY válida"}
            erro = True
        else:
            print(f"Executando {nomes[chave]}...", flush=True)
            try:
                resultado = executar_modelo(chave, acervo, consultas, args.offline, args.banco)
            except Exception as exc:
                # Não imprime a mensagem de provedores: pode conter dados da requisição.
                resultado = {"modelo": nomes[chave], "status": "erro",
                             "motivo": f"Falha na execução ({type(exc).__name__})"}
                erro = True
        resultado["dados_sha256"] = fingerprint
        resultados[chave] = resultado
        salvar_json(args.resultados / f"avaliacao_{chave}.json", resultado)
        print(f"{chave}: {resultado.get('motivo', resultado.get('metricas'))}", flush=True)
    salvar_json(args.resultados / "resumo.json", resultados)
    gerar_relatorios(resultados, args.resultados)
    print(f"Relatórios salvos em {args.resultados}")
    return 1 if erro else 0


if __name__ == "__main__":
    raise SystemExit(main())
