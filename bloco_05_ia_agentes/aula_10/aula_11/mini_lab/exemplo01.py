"""Teste real do transporte stdio com o SDK 1.x instalado, sem modelo ou chave."""
import asyncio
import hashlib
import json
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

PASTA = Path(__file__).resolve().parent


async def main():
    dados = PASTA / "dados/protocolos.json"
    antes = hashlib.sha256(dados.read_bytes()).hexdigest()
    servidor = StdioServerParameters(command=sys.executable, args=[str(PASTA / "servidor_protocolo.py")])
    async with stdio_client(servidor) as (entrada, saida):
        async with ClientSession(entrada, saida) as cliente:
            await cliente.initialize()
            nomes = {f.name for f in (await cliente.list_tools()).tools}
            assert nomes == {"consultar_protocolo", "listar_pendencias"}, nomes
            print("tools/list:", ", ".join(sorted(nomes)))
            casos = [
                ("consultar_protocolo", {"numero": "PROT-2026-0381"}, False),
                ("listar_pendencias", {"setor": "", "dias": 5}, False),
                ("consultar_protocolo", {"numero": "PROT-2026-9999"}, True),
                ("consultar_protocolo", {"numero": "inválido"}, True),
                ("listar_pendencias", {"dias": -1}, True),
                ("listar_pendencias", {"dias": 366}, True),
                ("listar_pendencias", {"setor": "Setor inexistente"}, False),
            ]
            for nome, argumentos, erro in casos:
                retorno = await cliente.call_tool(nome, argumentos)
                assert bool(retorno.isError) == erro, retorno
                texto = "\n".join(c.text for c in retorno.content if c.type == "text")
                assert texto
                print(f"\n{nome} {json.dumps(argumentos, ensure_ascii=False)} -> isError={retorno.isError}")
                print(texto)
    assert hashlib.sha256(dados.read_bytes()).hexdigest() == antes
    print("\nOK: 7 chamadas reais por stdio; erros verificados; base preservada.")


if __name__ == "__main__":
    asyncio.run(main())
