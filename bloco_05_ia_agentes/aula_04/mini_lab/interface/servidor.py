"""Painel local do Mini LAB: somente biblioteca padrão, dados existentes e subprocessos fixos."""
import argparse
import json
import os
import re
import secrets
import subprocess
import sys
import threading
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

PASTA = Path(__file__).resolve().parent
RAIZ = PASTA.parent
RESULTADOS = RAIZ / "resultados"
TOKEN = secrets.token_urlsafe(32)
BLOQUEIO = threading.Lock()
JOB = {"status": "ocioso", "tipo": None, "linhas": [], "codigo": None}
PADRAO = re.compile(r"^[0-9]{8}T[0-9]{6}Z$")

def ler_json(caminho):
    try:
        return json.loads(caminho.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None

def pastas_execucoes():
    if not RESULTADOS.exists():
        return []
    return sorted((p for p in RESULTADOS.iterdir() if p.is_dir() and PADRAO.fullmatch(p.name)),
                  key=lambda p: p.name, reverse=True)

def resumo_pasta(pasta):
    casos = [ler_json(p) for p in sorted(pasta.glob("rodada*.json"))]
    return {"id": pasta.name, "concluida": (pasta / "relatorio.md").is_file(),
            "notas_concluidas": sum(bool(c and c.get("status") == "concluido") for c in casos),
            "erros": sum(bool(c and c.get("status") == "erro") for c in casos)}

def obter_dados(identificador=None):
    pastas = pastas_execucoes()
    resumos = [resumo_pasta(p) for p in pastas]
    if identificador:
        if not PADRAO.fullmatch(identificador):
            raise ValueError("Identificador de execução inválido.")
        pasta = next((p for p in pastas if p.name == identificador), None)
        if pasta is None:
            raise ValueError("Execução não encontrada.")
    else:
        pasta = next((p for p, r in zip(pastas, resumos) if r["concluida"]),
                     pastas[0] if pastas else None)
    dados = {"execucoes": resumos, "selecionada": pasta.name if pasta else None,
             "casos": [], "falha": None, "eventos_guardrail": [],
             "dossie": (RAIZ / "dados/dossie_projeto.md").read_text(encoding="utf-8"),
             "rubrica": ler_json(RAIZ / "dados/rubrica.json"),
             "referencia": ler_json(RAIZ / "dados/referencia.json"),
             "manifesto": None, "relatorio_disponivel": False}
    if pasta:
        for caminho in sorted(pasta.glob("*.json")):
            if caminho.name.startswith(("rodada", "delegacao_", "falha_", "desafio_")):
                caso = ler_json(caminho)
                if isinstance(caso, dict):
                    dados["casos"].append(caso)
        dados.update(falha=ler_json(pasta / "verificacao_falha.json"),
                     eventos_guardrail=ler_json(pasta / "eventos_guardrail.json") or [],
                     manifesto=ler_json(pasta / "manifesto.json"),
                     relatorio_disponivel=(pasta / "relatorio.md").is_file())
    return dados

def acompanhar(processo):
    try:
        for linha in processo.stdout:
            with BLOQUEIO:
                # Redação defensiva caso uma dependência inclua uma chave em mensagem de erro.
                linha = re.sub(r"sk-[A-Za-z0-9_-]+", "[chave omitida]", linha.rstrip())
                JOB["linhas"].append(linha)
                JOB["linhas"] = JOB["linhas"][-250:]
        codigo = processo.wait()
        with BLOQUEIO:
            JOB.update(status="concluido" if codigo == 0 else "erro", codigo=codigo,
                       finalizado_utc=datetime.now(timezone.utc).isoformat())
    except Exception as exc:
        with BLOQUEIO:
            JOB.update(status="erro", codigo=-1)
            JOB["linhas"].append("Falha no acompanhamento: " + type(exc).__name__)

def iniciar(tipo):
    opcoes = {"testes": ["src/testes.py"], "minilab": ["src/executar.py"],
              "desafio": ["src/executar.py", "--desafio"]}
    if tipo not in opcoes:
        raise ValueError("Ação desconhecida.")
    with BLOQUEIO:
        if JOB["status"] == "executando":
            raise RuntimeError("Já existe uma execução em andamento neste painel.")
        interpretador = RAIZ / ".venv/bin/python"
        if not interpretador.is_file():
            raise ValueError("O ambiente .venv não foi encontrado. Consulte o README do minilab.")
        ambiente = os.environ.copy()
        ambiente["PYTHONUNBUFFERED"] = "1"
        processo = subprocess.Popen([str(interpretador), "-u", *opcoes[tipo]], cwd=RAIZ,
                                    stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                    text=True, encoding="utf-8", errors="replace", env=ambiente)
        JOB.update(status="executando", tipo=tipo, linhas=[], codigo=None,
                   iniciado_utc=datetime.now(timezone.utc).isoformat(), finalizado_utc=None)
    threading.Thread(target=acompanhar, args=(processo,), daemon=True).start()

class Handler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

    def responder(self, corpo, status=200, tipo="application/json; charset=utf-8",
                  download=None):
        if isinstance(corpo, (dict, list)):
            corpo = json.dumps(corpo, ensure_ascii=False).encode("utf-8")
        elif isinstance(corpo, str):
            corpo = corpo.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(corpo)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy",
                         "default-src 'self'; script-src 'self'; style-src 'self'; "
                         "img-src 'self' data:; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'")
        if download:
            self.send_header("Content-Disposition", 'attachment; filename="' + download + '"')
        self.end_headers()
        self.wfile.write(corpo)

    def host_valido(self):
        return self.headers.get("Host") in {
            f"127.0.0.1:{self.server.server_port}", f"localhost:{self.server.server_port}"}

    def do_GET(self):
        if not self.host_valido():
            return self.responder({"erro": "Endereço não permitido."}, 403)
        url = urlsplit(self.path)
        query = parse_qs(url.query)
        try:
            if url.path in ("/", "/index.html"):
                return self.responder((PASTA / "index.html").read_text().replace("__LAB_TOKEN__", TOKEN),
                                      tipo="text/html; charset=utf-8")
            if url.path in ("/app.js", "/estilo.css"):
                tipo = "text/javascript; charset=utf-8" if url.path.endswith(".js") else "text/css; charset=utf-8"
                return self.responder((PASTA / url.path[1:]).read_bytes(), tipo=tipo)
            if url.path == "/api/dados":
                return self.responder(obter_dados(query.get("execucao", [None])[0]))
            if url.path == "/api/atividade":
                with BLOQUEIO:
                    return self.responder(dict(JOB))
            if url.path == "/api/download":
                identificador = query.get("execucao", [""])[0]
                nome = query.get("arquivo", [""])[0]
                permitidos = {"relatorio.md", "medicoes.csv", "verificacao_falha.json", "manifesto.json"}
                if not PADRAO.fullmatch(identificador) or nome not in permitidos:
                    raise ValueError("Arquivo inválido.")
                caminho = RESULTADOS / identificador / nome
                if not caminho.is_file():
                    return self.responder({"erro": "Arquivo ainda não disponível."}, 404)
                return self.responder(caminho.read_bytes(), tipo="application/octet-stream", download=nome)
            return self.responder({"erro": "Página não encontrada."}, 404)
        except ValueError as exc:
            return self.responder({"erro": str(exc)}, 400)
        except (OSError, TypeError):
            return self.responder({"erro": "Não foi possível ler os arquivos do minilab."}, 500)

    def do_POST(self):
        if not self.host_valido() or self.headers.get("X-Lab-Token") != TOKEN:
            return self.responder({"erro": "Recarregue o painel para executar esta ação."}, 403)
        if self.path != "/api/executar":
            return self.responder({"erro": "Ação não encontrada."}, 404)
        try:
            tamanho = int(self.headers.get("Content-Length", "0"))
            if tamanho < 1 or tamanho > 2048:
                raise ValueError("Requisição inválida.")
            dados = json.loads(self.rfile.read(tamanho))
            if not isinstance(dados, dict):
                raise ValueError("Requisição inválida.")
            iniciar(dados.get("tipo"))
            return self.responder({"ok": True}, 202)
        except (ValueError, TypeError) as exc:
            return self.responder({"erro": str(exc)}, 400)
        except RuntimeError as exc:
            return self.responder({"erro": str(exc)}, 409)
        except OSError:
            return self.responder({"erro": "Não foi possível iniciar o Python do minilab."}, 500)

def main():
    parser = argparse.ArgumentParser(description="Interface local e didática do Mini LAB da aula 04")
    parser.add_argument("--porta", type=int, default=8764)
    args = parser.parse_args()
    try:
        servidor = ThreadingHTTPServer(("127.0.0.1", args.porta), Handler)
    except OSError as exc:
        raise SystemExit(f"Não foi possível abrir a porta {args.porta}. Use --porta 8765. ({exc})")
    print(f"Painel do Mini LAB: http://127.0.0.1:{args.porta}", flush=True)
    print("Abra esse endereço no navegador. Para encerrar, pressione Ctrl+C.", flush=True)
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        print("\nPainel encerrado. Os resultados continuam na pasta resultados.")
    finally:
        servidor.server_close()

if __name__ == "__main__":
    main()
