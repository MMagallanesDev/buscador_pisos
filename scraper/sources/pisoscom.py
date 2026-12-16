"""pisos.com: se lee el HTML de las tarjetas del listado."""
import json
import re

from bs4 import BeautifulSoup

from ..http import get
from ..text import find_issue, has_terrace

BASE = "https://www.pisos.com"
PATHS = {"alquiler": "/alquiler/pisos-badajoz_capital/", "venta": "/venta/pisos-badajoz_capital/"}
MAX_PAGES = 60


def _num(text):
    m = re.search(r"\d[\d.]*", text or "")
    return int(m.group(0).replace(".", "")) if m else None


def _coords(soup):
    out = {}
    for s in soup.find_all("script", type="application/ld+json"):
        try:
            j = json.loads(s.string or "")
        except ValueError:
            continue
        if isinstance(j, dict) and j.get("@id") and j.get("geo"):
            g = j["geo"]
            try:
                out[j["@id"]] = (float(str(g["latitude"]).replace(",", ".")),
                                 float(str(g["longitude"]).replace(",", ".")))
            except (KeyError, ValueError):
                pass
    return out


def scrape():
    out = []
    for operation, path in PATHS.items():
        seen = set()
        for page in range(1, MAX_PAGES + 1):
            html = get(BASE + path + ("" if page == 1 else f"{page}/"))
            if not html:
                break
            soup = BeautifulSoup(html, "html.parser")
            coords = _coords(soup)
            cards = [c for c in soup.select("div.ad-preview[id]") if c["id"] not in seen]
            if not cards:
                break
            for c in cards:
                if c["id"] in seen:
                    continue  # la misma tarjeta puede salir dos veces en la página
                seen.add(c["id"])
                chars = [p.get_text(" ", strip=True) for p in c.select(".ad-preview__char")]
                rooms = next((_num(x) for x in chars if "hab" in x), None)
                baths = next((_num(x) for x in chars if "baño" in x), None)
                m2 = next((_num(x) for x in chars if "m²" in x), None)
                price_el = c.select_one(".ad-preview__price")
                title_el = c.select_one(".ad-preview__title")
                zone_el = c.select_one(".ad-preview__subtitle")
                img = c.select_one("img")
                lat, lon = coords.get(c["id"], (None, None))
                zone = zone_el.get_text(strip=True) if zone_el else None
                if zone:
                    zone = re.sub(r"\s*\(Badajoz Capital\)\s*$", "", zone)
                out.append({
                    "source": "pisos.com",
                    "id": f"pisos.com:{c['id']}",
                    "group_key": None,
                    "url": BASE + c.get("data-lnk-href", ""),
                    "operation": operation,
                    "price": _num(price_el.get_text()) if price_el else None,
                    "rooms": rooms,
                    "bathrooms": baths,
                    "m2": m2,
                    "zone": zone,
                    "title": title_el.get_text(strip=True) if title_el else None,
                    "image": (img.get("src") or img.get("data-src")) if img else None,
                    "lat": lat,
                    "lon": lon,
                    "terrace": has_terrace(c.get_text(" ")),
                    "issue": find_issue(c.get_text(" "), operation),
                })
    return out
