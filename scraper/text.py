"""Utilidades de texto para detectar características en las descripciones."""
import re

_TERRACE = re.compile(r"\bterrazas?\b", re.I)
_NO_TERRACE = re.compile(r"\b(sin|no tiene|no dispone de)\s+terraza", re.I)

# Incidencias que hacen que un piso no interese: se descartan en la ingesta.
_ISSUES = {
    "ocupado": re.compile(
        r"(?<![\wáéíóúñ])(?:okupad[oa]s?|ocupad[oa]s?|okupas?)\b"
        r"|\bposibles? ocupaci[oó]n|\bocupaci[oó]n ilegal|\bsin justo t[ií]tulo|\bocupantes? sin t[ií]tulo", re.I),
    "sin posesión": re.compile(
        r"\b(?:sin|no)\s+posesi[oó]n\b|\bno visitable\b|\bsin acceso al interior\b"
        r"|\bno se puede visitar\b|\bsin posibilidad de visita", re.I),
    "proindiviso": re.compile(
        r"\bpro[\s-]?indivis[oa]\b|\bindivis[oa]\b"
        r"|\b\d{1,2}(?:[.,]\d+)?\s?% (?:de|del) (?:la )?(?:propiedad|pleno dominio|inmueble|vivienda)\b", re.I),
    "nuda propiedad": re.compile(r"\bnuda[\s-]propiedad\b|\busufruct", re.I),
    "subasta o deuda": re.compile(
        r"\bsubastas?\b|\bcesi[oó]n de remate\b|\bNPL\b|\bcr[eé]dito hipotecario\b"
        r"|\bejecuci[oó]n hipotecaria\b", re.I),
    "con inquilino": re.compile(
        r"\b(?:actualmente|inmueble|vivienda|piso|apartamento|se vende|venta)\s+alquilad[oa]\b"
        r"|\bcon inquilinos?\b|\binquilinos? actual(?:es)?\b|\brenta antigua\b|\brentabilidad garantizada\b", re.I),
}
_FALSE = re.compile(r"\b(?:des|no )ocupad[oa]s?\b|\blibre de ocupantes\b", re.I)


def has_terrace(text):
    text = text or ""
    return bool(_TERRACE.search(text)) and not _NO_TERRACE.search(text)


def find_issue(text, operation):
    """Devuelve el motivo de descarte del anuncio o None si está limpio."""
    # Solo afecta a ventas: en alquiler "ocupado" o "alquilado" suele referirse al inquilino actual.
    if operation != "venta":
        return None
    text = _FALSE.sub(" ", text or "")
    for name, rx in _ISSUES.items():
        if rx.search(text):
            return name
    return None
