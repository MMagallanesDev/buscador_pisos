"""Solvia (pisos de banco): se lee el HTML de las tarjetas del listado.

Solvia solo vende; en Badajoz capital tiene pocas decenas de viviendas y caben en una página.
"""
import re

from bs4 import BeautifulSoup

from ..http import get
from ..text import find_issue, has_terrace

URL = "https://www.solvia.es/es/comprar/viviendas/badajoz/badajoz"
LINK_RE = re.compile(r"^https://www\.solvia\.es/es/propiedades/comprar/[\w-]+-(\d+)-(\d+)$")


def _num(text):
    m = re.search(r"\d[\d.]*(?:,\d+)?", text or "")
    if not m:
        return None
    return round(float(m.group(0).replace(".", "").replace(",", ".")))


def _m2(text):
    m = re.search(r"(\d+(?:[.,]\d+)?)\s*m", text or "")
    return round(float(m.group(1).replace(",", "."))) if m else None


def scrape():
    html = get(URL)
    if not html:
        return []
    soup = BeautifulSoup(html, "html.parser")
    out, seen = [], set()
    for price_el in soup.select(".final-price"):
        card = price_el.find_parent("figure") or price_el.find_parent(class_="carousel")
        if card is None:
            continue
        link = next((a["href"] for a in card.select("a[href]") if LINK_RE.match(a["href"])), None)
        if not link or link in seen:
            continue
        seen.add(link)
        rooms = baths = m2 = None
        for li in card.select(".build-tags li"):
            icon = li.select_one(".icon-item")
            cls = " ".join(icon.get("class", [])) if icon else ""
            txt = li.get_text(" ", strip=True)
            if "icon-medidas" in cls:
                m2 = _m2(txt)
            elif "icon-dormitorio" in cls:
                rooms = _num(txt)
            elif "icon-bano" in cls:
                baths = _num(txt)
        title_el = card.select_one(".build-name")
        title = " ".join(title_el.get_text(" ", strip=True).split()).strip(" -") if title_el else None
        img = card.select_one("img.az-element-mosaic__image") or card.select_one("img[src^='http']")
        text = card.get_text(" ")
        # Etiquetas propias de Solvia que no usan las palabras que busca find_issue.
        tags = text.lower()
        issue = find_issue(text, "venta")
        if not issue and "situación especial" in tags:
            issue = "ocupado"
        if not issue and "en rentabilidad" in tags:
            issue = "con inquilino"
        out.append({
            "source": "solvia",
            "id": "solvia:" + LINK_RE.match(link).group(1),
            "group_key": None,
            "url": link,
            "operation": "venta",
            "price": _num(price_el.get_text()),
            "rooms": rooms if rooms is not None else 0 if "estudio" in (title or "").lower() else None,
            "bathrooms": baths,
            "m2": m2,
            "zone": None,
            "title": title,
            "image": img.get("src").replace("\\", "/") if img else None,
            "lat": None,
            "lon": None,
            "terrace": has_terrace(text),
            "issue": issue,
        })
    return out
