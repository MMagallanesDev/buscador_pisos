"""Fotocasa: los anuncios vienen en un JSON incrustado en la página."""
import json
import re

from ..http import get
from ..text import find_issue, has_terrace

BASE = "https://www.fotocasa.es"
PATHS = {"alquiler": "/es/alquiler/viviendas/badajoz-capital/todas-las-zonas/l",
         "venta": "/es/comprar/viviendas/badajoz-capital/todas-las-zonas/l"}
MAX_PAGES = 60


def _features(e):
    return {f["key"]: f["value"] for f in e.get("features", [])}


def _parse(html):
    m = re.search(r'<script type="application/json" id="__initial_props__">(.*?)</script>', html, re.S)
    if not m:
        return [], 0
    result = json.loads(m.group(1))["initialSearch"]["result"]
    return result.get("realEstates", []), result.get("counters", {}).get("realEstates", 0)


def scrape():
    out = []
    for operation, path in PATHS.items():
        page = 1
        while page <= MAX_PAGES:
            html = get(BASE + path + ("" if page == 1 else f"/{page}"))
            if not html:
                break
            items, total = _parse(html)
            if not items:
                break
            for e in items:
                f = _features(e)
                coords = e.get("coordinates") or {}
                images = [m["src"] for m in e.get("multimedia", []) if m.get("type") == "image"]
                out.append({
                    "source": "fotocasa",
                    "id": f"fotocasa:{e['id']}",
                    "group_key": e.get("realEstateAdId"),
                    "url": BASE + (e.get("detail") or {}).get("es-ES", ""),
                    "operation": operation,
                    "price": e.get("rawPrice") or None,
                    "rooms": f.get("rooms"),
                    "bathrooms": f.get("bathrooms"),
                    "m2": f.get("surface"),
                    "zone": (e.get("address") or {}).get("district") or e.get("location"),
                    "title": (e.get("description") or "").split("\n")[0][:140],
                    "image": images[0] if images else None,
                    "lat": coords.get("latitude"),
                    "lon": coords.get("longitude"),
                    "terrace": "terrace" in f or has_terrace(e.get("description")),
                    "issue": find_issue(e.get("description"), operation),
                })
            if page * 30 >= total:
                break
            page += 1
    return out
