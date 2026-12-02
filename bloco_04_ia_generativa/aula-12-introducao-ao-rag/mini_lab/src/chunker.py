"""Módulo de fatiamento (chunking) de documentos administrativos.

Implementa estratégias de divisão de texto com base no Exemplo 02 da Aula 12:
- Fixo (400 caracteres sem sobreposição)
- Fixo com sobreposição (400 caracteres com sobreposição de 80)
- Por cláusula/parágrafo (unidade redacional normativa)
- Por cláusula com título de seção e identificação do edital (estratégia consciente da estrutura)
"""

import re
from typing import List, Dict

CABECALHO = re.compile(r"^(\d{1,2})\.\s+([A-ZÀ-ÚÇ][A-ZÀ-ÚÇ\s\-,/]+)$")
CLAUSULA = re.compile(r"^(\d{1,2}\.\d{1,2})\.\s")
APOIO = {
    "de", "da", "do", "das", "dos", "a", "à", "o", "e", "em", "no", "na",
    "para", "por", "com", "ao", "aos"
}


def rotulo_do_documento(texto: str) -> str:
    """Extrai do próprio documento uma identificação curta.

    Combina o número do edital (no preâmbulo) com o objeto (na cláusula 1.1).
    """
    numero = re.search(r"EDITAL DE PREGÃO ELETRÔNICO N\. ?([\d/]+)", texto)
    objeto = re.search(r"^1\.1\..*?a (?:aquisição|contratação) de (.+?),", texto, re.MULTILINE | re.DOTALL)
    numero_str = f"Edital de Pregão {numero.group(1)}" if numero else "Documento"
    if not objeto:
        return numero_str
    resumo = objeto.group(1).strip()
    if len(resumo) > 60:
        resumo = resumo[:60].rsplit(" ", 1)[0]
        while resumo.split() and resumo.split()[-1].lower() in APOIO:
            resumo = resumo.rsplit(" ", 1)[0]
    return f"{numero_str} — {resumo}"


def _curto(rotulo: str) -> str:
    """Versão curta do rótulo, usada nos metadados de origem."""
    return rotulo.split(" — ")[0] if rotulo else "documento"


class Chunker:
    """Estratégias de divisão de documentos administrativos."""

    @staticmethod
    def por_tamanho_fixo(texto: str, rotulo: str = "", tamanho: int = 400, sobreposicao: int = 0) -> List[Dict[str, str]]:
        """Corta o texto cegamente a cada N caracteres."""
        passo = max(1, tamanho - sobreposicao)
        chunks = []
        for inicio in range(0, len(texto), passo):
            trecho = texto[inicio:inicio + tamanho].strip()
            if trecho:
                chunks.append({
                    "texto": trecho,
                    "origem": f"{_curto(rotulo)}, offset {inicio}",
                    "documento": _curto(rotulo)
                })
        return chunks

    @staticmethod
    def por_paragrafos(texto: str, rotulo: str = "") -> List[Dict[str, str]]:
        """Uma cláusula/parágrafo por chunk, respeitando a unidade redacional."""
        chunks = []
        for bloco in texto.split("\n\n"):
            bloco = bloco.strip()
            if not bloco:
                continue
            m = CLAUSULA.match(bloco)
            chunks.append({
                "texto": bloco,
                "origem": f"{_curto(rotulo)}, cláusula {m.group(1)}" if m else f"{_curto(rotulo)}, preâmbulo",
                "documento": _curto(rotulo)
            })
        return chunks

    @staticmethod
    def por_clausula_com_titulo(texto: str, rotulo: str = "") -> List[Dict[str, str]]:
        """Uma cláusula por chunk, prefixada pelo documento e título da seção."""
        chunks, titulo = [], "Preâmbulo"
        for bloco in texto.split("\n\n"):
            bloco = bloco.strip()
            if not bloco:
                continue
            if CABECALHO.match(bloco) and "\n" not in bloco:
                titulo = bloco
                continue
            c = CLAUSULA.match(bloco)
            chunks.append({
                "texto": f"[{rotulo} | {titulo}]\n{bloco}",
                "origem": f"{_curto(rotulo)}, cláusula {c.group(1)}" if c else f"{_curto(rotulo)}, {titulo}",
                "documento": _curto(rotulo)
            })
        return chunks


ESTRATEGIAS = {
    "fixo_400": lambda t, r="": Chunker.por_tamanho_fixo(t, r, 400, 0),
    "paragrafos": Chunker.por_paragrafos,
    "clausula_com_titulo": Chunker.por_clausula_com_titulo,
}


def clausulas_inteiras(texto: str, chunks: List[Dict[str, str]]) -> float:
    """Percentual de cláusulas que sobrevivem íntegras em algum chunk."""
    originais = [b.strip() for b in texto.split("\n\n") if CLAUSULA.match(b.strip())]
    if not originais:
        return 100.0
    corpos = [c["texto"] for c in chunks]
    intactas = sum(1 for cl in originais if any(cl in c for c in corpos))
    return 100.0 * intactas / len(originais)
