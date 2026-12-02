"""Critérios definidos antes de chamar qualquer modelo."""
import re
import unicodedata
from decimal import Decimal

def normalizar(texto):
    texto = "".join(c for c in unicodedata.normalize("NFKD", texto.lower()) if not unicodedata.combining(c))
    texto = re.sub(r"(\d{2})/(\d{2})/(\d{4})", r"\3-\2-\1", texto)
    for palavra, numero in {"quinze": "15", "dez": "10", "cinco": "5", "vinte": "20"}.items():
        texto = re.sub(r"\b"+palavra+r"\b", numero, texto)
    return re.sub(r"[ *`_]+", " ", texto).strip()

def dinheiro(texto):
    valores=[]
    for item in re.findall(r"(?<![\d-])\d[\d.,]*(?![\d-])", texto):
        if "," in item:
            item=item.replace(".", "").replace(",", ".")
        try: valores.append(Decimal(item.rstrip(".")))
        except Exception: pass
    return valores

def conferir(caso, resposta, chamadas):
    texto=normalizar(resposta)
    checks=[]
    for grupo in caso.get("grupos", []):
        checks.append(any(normalizar(opcao) in texto for opcao in grupo))
    if "valor" in caso:
        checks.append(any(abs(v-Decimal(caso["valor"])) <= Decimal("0.01") for v in dinheiro(resposta)))
    ferramentas=set(chamadas)==set(caso["ferramentas"])
    return {"resposta_correta": bool(checks) and all(checks), "ferramentas_corretas": ferramentas}
