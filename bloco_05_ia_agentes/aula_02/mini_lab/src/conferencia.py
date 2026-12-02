"""Conferência da extração contra o gabarito escrito à mão."""
from __future__ import annotations

import json
import re
from difflib import SequenceMatcher
from pathlib import Path

from esquema import CAMPOS


def carregar(caminho: Path) -> list[dict]:
    with open(caminho, encoding="utf-8") as f:
        return [json.loads(linha) for linha in f if linha.strip()]


def _num_doc(v) -> str:
    s = re.sub(r"[^0-9A-Z/]", "", str(v or "").upper())
    m = re.search(r"\d+/\d{4}", s)
    if m:
        a, b = m.group().split("/")
        return f"{int(a)}/{b}"  # 045/2026 == 45/2026
    return s


def _texto(v) -> str:
    s = str(v or "").lower()
    s = re.sub(r"\b(ltda|me|s\.?a|eireli)\b\.?", "", s)
    return re.sub(r"[^\w ]", "", s).strip()


def campo_correto(campo: str, previsto, esperado) -> bool:
    if esperado is None or previsto is None:
        return esperado is None and previsto in (None, "", "null")
    if campo == "numero":
        return _num_doc(previsto) == _num_doc(esperado)
    if campo == "valor":
        try:
            return abs(float(previsto) - float(esperado)) < 0.01
        except (TypeError, ValueError):
            return False
    if campo == "prazo_dias":
        try:
            return int(previsto) == int(esperado)
        except (TypeError, ValueError):
            return False
    if campo == "interessado":
        a, b = _texto(previsto), _texto(esperado)
        return b in a or a in b or SequenceMatcher(None, a, b).ratio() >= 0.6
    return str(previsto).strip().lower() == str(esperado).strip().lower()


def conferir(previsto: dict | None, gabarito: dict) -> dict[str, bool]:
    previsto = previsto or {}
    return {c: campo_correto(c, previsto.get(c), gabarito.get(c)) for c in CAMPOS}
