"""
Gerador Automatizado de Ofícios a partir de Planilha
Conforme diretrizes definidas no AGENTS.md (Aula 03, Seção 7)
"""

import csv
import os
import re

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
CSV_PATH = os.path.join(SCRIPT_DIR, "processos_ficticios.csv")
OUTPUT_DIR = os.path.join(SCRIPT_DIR, "oficios_gerados")

def formatar_data_extenso(data_str):
    # Exemplo simples para data 'DD/MM/AAAA'
    meses = {
        "01": "janeiro", "02": "fevereiro", "03": "março", "04": "abril",
        "05": "maio", "06": "junho", "07": "julho", "08": "agosto",
        "09": "setembro", "10": "outubro", "11": "novembro", "12": "dezembro"
    }
    dia, mes, ano = data_str.split("/")
    return f"{int(dia)} de {meses.get(mes, mes)} de {ano}"

def gerar_oficios():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    if not os.path.exists(CSV_PATH):
        raise FileNotFoundError(f"Arquivo CSV não encontrado em: {CSV_PATH}")

    total_gerados = 0

    with open(CSV_PATH, mode="r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            proc = row["processo"].strip()
            proc_slug = proc.replace("/", "-")
            cidadao = row["cidadao"].strip()
            data_prot = row["data_protocolo"].strip()
            data_extenso = formatar_data_extenso(data_prot)
            objeto = row["objeto"].strip()
            setor = row["setor_analise"].strip()
            prazo = row["prazo_dias_uteis"].strip()
            ano = row["ano"].strip()

            num_oficio = f"OF-ADMIN-{proc_slug}"
            nome_arquivo = f"{num_oficio}.txt"
            caminho_arquivo = os.path.join(OUTPUT_DIR, nome_arquivo)

            # Conteúdo estritamente em 3 parágrafos de corpo, sem colchetes e com limites
            conteudo = (
                f"SECRETARIA DE ADMINISTRAÇÃO\n"
                f"OFÍCIO Nº {num_oficio}\n\n"
                f"{data_extenso}\n\n"
                f"Ao Senhor(a)\n"
                f"{cidadao}\n\n"
                f"Assunto: Resposta ao requerimento protocolado sob o processo nº {proc}\n\n"
                f"Senhor(a) {cidadao},\n\n"
                f"Acusamos o recebimento de sua manifestação, protocolada formalmente em {data_extenso} sob o número {proc}, "
                f"por meio da qual é solicitada {objeto}.\n\n"
                f"Informamos que o procedimento administrativo foi devidamente autuado e encaminhado à {setor}, "
                f"órgão responsável pela instrução dos autos e análise dos aspectos técnicos e regulamentares cabíveis.\n\n"
                f"Por oportuno, comunicamos que a previsão para conclusão dos trabalhos no âmbito setorial é de {prazo} dias úteis, "
                f"momento após o qual este órgão entrará em contato para fornecer o posicionamento e os documentos solicitados.\n\n"
                f"Atenciosamente,\n\n"
                f"Redação Oficial\n"
                f"Secretaria de Administração\n"
            )

            # Validação contra colchetes
            if re.search(r"\[.*?\]", conteudo):
                raise ValueError(f"Erro: foram detectadas lacunas entre colchetes no ofício {nome_arquivo}")

            with open(caminho_arquivo, "w", encoding="utf-8") as out:
                out.write(conteudo)

            total_gerados += 1
            palavras = len(conteudo.split())
            print(f"Gerado: {nome_arquivo} ({palavras} palavras) para {cidadao}")

    print(f"\nSucesso: {total_gerados} ofícios gerados com êxito na pasta '{OUTPUT_DIR}'.")

if __name__ == "__main__":
    gerar_oficios()
