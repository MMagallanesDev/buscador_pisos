"""Utilidades de texto para detectar características en las descripciones."""
import re

_TERRACE = re.compile(r"\bterrazas?\b", re.I)
_NO_TERRACE = re.compile(r"\b(sin|no tiene|no dispone de)\s+terraza", re.I)


def has_terrace(text):
    text = text or ""
    return bool(_TERRACE.search(text)) and not _NO_TERRACE.search(text)
