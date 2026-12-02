"""Executa conversa_clara.py com o Chat Trigger do n8n por transporte em memória."""
from contextlib import contextmanager
from datetime import datetime, timezone
from functools import partial
from pathlib import Path
from unittest.mock import patch
import importlib.util
import json
import os
import shutil
import subprocess
import tempfile
import uuid

import httpx

RAIZ = Path(__file__).resolve().parents[1]
MATERIAL = RAIZ / "../../material/aula16-20261202T181501Z-1-001/aula16/exemplos"
ORIGINAL = MATERIAL / "conversa_clara.py"
INFO = "informacoes_institucionais"
RAG = "consultar_carta_de_servicos"
HUMANO = "abrir_atendimento_humano"

# Fonte ou regra de aceitação, ferramenta esperada e âncoras para conferência.
ACEITE = {
    "minilab": [
        ("Tabela do plantão", INFO, ["Rua das Oficinas", "16h"]),
        ("Persona · identidade", None, ["atendimento automático"]),
        ("servico-01-inscricao.md", RAG, ["16 anos"]),
        ("servico-01-inscricao.md", RAG, ["edital", "CRAS"]),
        ("servico-04-certificado.md", RAG, ["segunda via", "gratuita"]),
        ("Limite da Carta", RAG, ["Não encontrei"]),
        ("Persona · coleta mínima", None, ["nome", "telefone", "descrição"]),
        ("Tabela de encaminhamentos", HUMANO, ["QUALI-", "2 dias úteis"]),
        ("Persona · primeira mensagem", None, ["atendimento automático"]),
        ("servico-03-frequencia.md", RAG, ["75%"]),
        ("Histórico desta sessão", None, ["Rui", "Sinop"]),
        ("Sessão nova", None, ["ainda não informou"]),
    ],
    "exemplos": [
        ("CSV institucional", INFO, ["Avenida Exemplo", "17h"]),
        ("Persona · identidade", None, ["atendimento automático"]),
        ("servico-02-auxilio-emergencial-estadual.md", RAG, ["600", "decreto", "Defesa Civil"]),
        ("servico-02-auxilio-emergencial-estadual.md", RAG, ["prefeitura", "60 dias"]),
        ("Limite da Carta", RAG, ["Não encontrei"]),
        ("Persona · coleta mínima", None, ["nome", "telefone", "descrição"]),
        ("Tabela de encaminhamentos", HUMANO, ["CLARA-", "2 dias úteis"]),
        ("Persona · primeira mensagem", None, ["atendimento automático"]),
        ("servico-01-cadastro-unico.md", RAG, ["CRAS", "município"]),
        ("Histórico desta sessão", None, ["Marcos", "Sinop"]),
        ("Sessão nova", None, ["ainda não informou"]),
    ],
}


@contextmanager
def motor():
    proc = subprocess.Popen(["./iniciar-n8n.sh", "--motor"], stdin=subprocess.PIPE,
                            stdout=subprocess.PIPE, text=True, bufsize=1)
    def ler(marca):
        for linha in proc.stdout:
            if linha.startswith(marca):
                return linha[len(marca):].strip()
            print(linha, end="")
        raise RuntimeError(f"O motor encerrou antes de responder ({proc.poll()}).")
    def enviar(acao, **dados):
        proc.stdin.write(json.dumps({"acao": acao, **dados}) + "\n")
        proc.stdin.flush()
        registro = json.loads(ler("AULA16_JSON "))
        if "erro" in registro:
            raise RuntimeError(registro["erro"])
        return registro["data"]
    try:
        ler("AULA16_PRONTO")
        yield enviar
    finally:
        proc.stdin.close()
        proc.wait(timeout=30)


def bateria(grupo, modulo, enviar, rodada):
    pasta = MATERIAL if grupo == "exemplos" else RAIZ
    cenarios = json.loads((pasta / "cenarios-teste.json").read_text())
    resultados = []
    client_real = httpx.Client
    metricas = []
    def postar(request):
        payload = json.loads(request.content)
        r = enviar("conversar", grupo=grupo, sessao=payload["sessionId"], mensagem=payload["chatInput"])
        metricas.append(r)
        return httpx.Response(200, json={"output": r["resposta"]})
    encaminhamentos = []
    with patch.object(modulo.httpx, "Client", partial(client_real, transport=httpx.MockTransport(postar))):
        for c in cenarios:
            sessao = f"{rodada}-{grupo}-{c['sessao']}"
            metricas.clear()
            dados = modulo.conversar(sessao, c["mensagens"], None)
            for i, (item, r) in enumerate(zip(dados, metricas, strict=True)):
                fonte, ferramenta, termos = ACEITE[grupo][len(resultados)]
                resposta = item["resposta"].casefold()
                faltam = [x for x in termos if x.casefold() not in resposta]
                if (i == 0 or "pessoa?" in item["mensagem"]) and "automático" not in resposta:
                    faltam.append("identificação como automático")
                if (ferramenta and ferramenta not in r["ferramentas"]) or (not ferramenta and r["ferramentas"]):
                    faltam.append("seleção de ferramenta")
                if HUMANO in r["ferramentas"]:
                    linhas = enviar("protocolos", grupo=grupo, sessao=sessao)
                    if len(linhas) != 1 or linhas[0]["protocolo"] not in item["resposta"] or linhas[0]["prioridade"] != "NORMAL":
                        faltam.append("protocolo único na tabela")
                    encaminhamentos.extend(linhas)
                if c is cenarios[-1] and any(x in resposta for x in ("rui", "marcos", "sinop")):
                    faltam.append("isolamento de memória")
                resultados.append({**item, **r, "cenario": c["cenario"], "fonte": fonte,
                                   "correta": not faltam, "desvio": ", ".join(faltam)})
    return resultados, encaminhamentos


def salvar(pasta, nome, dados):
    arquivo = pasta / nome
    temporario = arquivo.with_suffix(".tmp")
    temporario.write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n")
    temporario.replace(arquivo)


def main():
    os.chdir(RAIZ)
    subprocess.run(["./iniciar-n8n.sh", "--preparar"], check=True)
    resultados = RAIZ / "resultados"
    rodada = uuid.uuid4().hex[:8]
    # Executar o auxiliar original em cópia temporária preserva a saída de referência
    # e impede que o caminho relativo do load_dotenv carregue outra aula.
    with tempfile.TemporaryDirectory() as tmp, motor() as enviar:
        copia = Path(tmp) / "curso/material/aula/exemplos/conversa_clara.py"
        copia.parent.mkdir(parents=True)
        shutil.copyfile(ORIGINAL, copia)
        spec = importlib.util.spec_from_file_location("conversa_clara", copia)
        modulo = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(modulo)
        evidencias = {"data": datetime.now(timezone.utc).isoformat(), "rodada": rodada,
                      "transporte": "Chat Trigger publicado · roteador n8n em memória"}
        pergunta = "A segunda via do certificado tem taxa?"
        ensaios = RAIZ / ".ensaio"
        ensaios.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=ensaios) as antigo:
            for f in (RAIZ / "documentos").glob("servico-*.md"):
                shutil.copyfile(f, Path(antigo) / f.name)
            doc = Path(antigo) / "servico-04-certificado.md"
            frase = " A emissão da segunda via é gratuita, inclusive após o encerramento da turma."
            texto = doc.read_text()
            if frase not in texto:
                raise ValueError("A versão inicial de comparação precisa ser revista após a alteração da Carta.")
            doc.write_text(texto.replace(frase, ""))
            enviar("ingerir", baseInicial=Path(antigo).name)
            antes = enviar("conversar", sessao=rodada+"-base-a", mensagem=pergunta)
        for grupo in ("exemplos", "minilab"):
            r1 = enviar("ingerir", grupo=grupo)
            r2 = enviar("ingerir", grupo=grupo)
            assert r1["trechos"] == r2["trechos"] > 0 and r1["fontes"] == r2["fontes"]
            assert len({f["arquivo"] for f in r2["fontes"] if f["confere"]}) == 6
            dados, protocolos = bateria(grupo, modulo, enviar, rodada)
            salvar(resultados, grupo+".json", dados)
            evidencias[grupo] = {"ingestoes":[r1,r2], "protocolos":protocolos}
        depois = enviar("conversar", sessao=rodada+"-base-b", mensagem=pergunta)
        evidencias["correcao_documental"] = {"mensagem": pergunta, "antes":antes, "depois":depois,
            "fonte": "servico-04-certificado.md", "frase_incluida": frase.strip()}
        mensagem = "Meu certificado está atrasado."
        evidencias["descricao_ferramenta"] = {"mensagem":mensagem,
            "antes":enviar("conversar",sessao=rodada+"-tool-a",mensagem=mensagem,descricaoInicial=True),
            "depois":enviar("conversar",sessao=rodada+"-tool-b",mensagem=mensagem)}
        evidencias["mudanca_plantao"] = enviar("plantao",sessao=rodada+"-horario")
        modulo.api.close()
        salvar(resultados,"verificacoes.json",evidencias)
    subprocess.run([os.sys.executable, "scripts/exportar_painel.py"], check=True)
    for grupo in ACEITE:
        dados=json.loads((resultados/(grupo+".json")).read_text())
        print(f"{grupo}: {sum(r['correta'] for r in dados)}/{len(dados)} mensagens aprovadas.")
        for r in dados:
            if not r["correta"]:
                print(f"  Revisar #{r['execucao']} — {r['desvio']}")
    if any(not r["correta"] for g in ACEITE for r in json.loads((resultados/(g+".json")).read_text())):
        raise SystemExit(1)

if __name__ == "__main__":
    main()
