"""Rubrica por cobertura; fidelidade exclusivamente pelo juiz."""
import json
import unicodedata
from config import RAIZ

def normalizar(texto):
    return "".join(c for c in unicodedata.normalize("NFKD", texto.lower())
                   if not unicodedata.combining(c))

def avaliar(texto):
    texto = normalizar(texto)
    regras = json.loads((RAIZ / "dados/rubrica.json").read_text())
    itens = {r["id"]: all(any(normalizar(t) in texto for t in grupo)
                         for grupo in r["grupos"]) for r in regras}
    return {"nota": sum(itens.values()), "total": 6, "criterios": itens}
