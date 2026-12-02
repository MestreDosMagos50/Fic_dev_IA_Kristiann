"""Leitura, validação e impressão digital do acervo e do gabarito prévio."""

import hashlib
import json
import re
import unicodedata
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]


def palavras(texto: str) -> set[str]:
    """Compara tokens completos, sem distinguir maiúsculas ou acentos."""
    texto = unicodedata.normalize("NFKD", texto.casefold())
    texto = "".join(c for c in texto if not unicodedata.combining(c))
    return set(re.findall(r"[a-z0-9]+", texto))


def assinatura(valor: object) -> str:
    serializado = json.dumps(valor, ensure_ascii=False, sort_keys=True)
    return hashlib.sha256(serializado.encode("utf-8")).hexdigest()


def carregar_dados(pasta: Path = LAB / "dados") -> tuple[list[dict], list[dict]]:
    acervo = json.loads((pasta / "acervo.json").read_text(encoding="utf-8"))
    consultas = json.loads((pasta / "consultas.json").read_text(encoding="utf-8"))
    validar_dados(acervo, consultas)
    return acervo, consultas


def validar_dados(acervo: list[dict], consultas: list[dict]) -> None:
    if len(acervo) != 12 or len({n["id"] for n in acervo}) != 12:
        raise ValueError("O acervo deve conter exatamente 12 IDs distintos.")
    for norma in acervo:
        for campo in ("id", "tipo", "numero", "ano", "assunto", "texto"):
            if not norma.get(campo):
                raise ValueError(f"Metadado obrigatório ausente: {campo}.")
        if not isinstance(norma["ano"], int) or not isinstance(norma["numero"], str):
            raise ValueError("Ano deve ser inteiro e número deve ser texto.")
        if len(norma["texto"].splitlines()) != 1:
            raise ValueError("Cada trecho deve ocupar um único parágrafo.")
    if len({n["assunto"] for n in acervo}) < 3:
        raise ValueError("São necessários pelo menos três assuntos.")
    semanticas = [q for q in consultas if q["categoria"] == "semantica"]
    numericas = [q for q in consultas if q["categoria"] == "numero"]
    if len(consultas) != 9 or len(semanticas) != 8 or len(numericas) != 1:
        raise ValueError("São necessárias oito consultas semânticas e uma numérica.")
    if len({q["id"] for q in consultas}) != len(consultas):
        raise ValueError("IDs de consultas repetidos.")
    por_id = {n["id"]: n for n in acervo}
    for q in consultas:
        if q["esperado"] not in por_id:
            raise ValueError(f"Gabarito inexistente: {q['id']}.")
        if q["categoria"] == "semantica":
            comuns = palavras(q["texto"]) & palavras(por_id[q["esperado"]]["texto"])
            if comuns:
                raise ValueError(f"{q['id']} repete palavras do trecho: {sorted(comuns)}.")
        else:
            filtro = q["filtro"]
            if set(filtro) != {"tipo", "numero", "ano"}:
                raise ValueError("Citação exata exige tipo, número e ano.")
            encontrados = [n["id"] for n in acervo if all(n[k] == v for k, v in filtro.items())]
            if encontrados != [q["esperado"]]:
                raise ValueError("O filtro da nona consulta não identifica seu gabarito.")
