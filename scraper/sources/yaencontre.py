"""yaencontre: bloquea las peticiones automáticas, así que se leen sus correos de alertas.

FROM_EMAIL hace que main.py conserve los pisos de ejecuciones anteriores: cada correo solo
se lee una vez.

Cada correo trae una tabla por inmueble con título, precio, habitaciones, baños y m².
"""
import re
from datetime import timezone

from bs4 import BeautifulSoup

from ..mailbox import alerts, mark_used
from ..text import find_issue

FROM_EMAIL = True

LINK_RE = re.compile(r"https://www\.yaencontre\.com/(venta|alquiler)/[\w-]+/inmueble-[\d-]+")


def _num(rx, text):
    m = re.search(rx, text)
    return int(m.group(1).replace(".", "")) if m else None


def _zone(title):
    # "Piso en venta en calle Bravo Murillo, Casco Antiguo - Centro en Badajoz"
    m = re.search(r"en (?:venta|alquiler) en (.+?) en Badajoz\s*$", title or "")
    if not m:
        return None
    return m.group(1).split(",")[-1].strip()


def parse(html):
    soup = BeautifulSoup(html, "html.parser")
    out = {}
    for a in soup.find_all("a", href=True):
        m = LINK_RE.match(a["href"])
        if not m or m.group(0) in out:
            continue
        url = m.group(0)
        # La celda más pequeña que contiene el precio del anuncio.
        cell = a
        while cell is not None and "€" not in cell.get_text():
            cell = cell.parent
        if cell is None:
            continue
        links = {LINK_RE.match(x["href"]).group(0) for x in cell.find_all("a", href=True) if LINK_RE.match(x["href"])}
        if len(links) > 1:
            continue  # se ha subido demasiado y la celda abarca varios anuncios
        text = " ".join(cell.get_text(" ", strip=True).split())
        title = next((x.get_text(" ", strip=True) for x in cell.find_all("a", href=True)
                      if LINK_RE.match(x["href"]) and " en " in x.get_text()), None)
        img = cell.find("img", src=re.compile(r"media\.yaencontre\.com"))
        rooms = _num(r"(\d+)\s*hab", text)
        if rooms is None and title and title.lower().startswith("estudio"):
            rooms = 0
        operation = "venta" if m.group(1) == "venta" else "alquiler"
        out[url] = {
            "source": "yaencontre",
            "id": "yaencontre:" + url.rsplit("-", 1)[-1],
            "group_key": None,
            "url": url,
            "operation": operation,
            "price": _num(r"([\d.]+)\s*€", text),
            "rooms": rooms,
            "bathrooms": _num(r"(\d+)\s*baño", text),
            "m2": _num(r"(\d+)\s*m²", text),
            "zone": _zone(title),
            "title": title,
            "image": img["src"] if img else None,
            "lat": None,
            "lon": None,
            "terrace": False,
            "issue": find_issue(title, operation),
        }
    return list(out.values())


def scrape():
    items = {}
    mails = alerts("yaencontre.com")
    for mail in mails:
        for it in parse(mail["html"]):
            it["last_seen"] = mail["date"].astimezone(timezone.utc).isoformat(timespec="seconds")
            items[it["id"]] = it  # el correo más reciente manda (precio actualizado)
    mark_used(mails)
    return list(items.values())
