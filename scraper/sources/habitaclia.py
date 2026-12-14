"""Habitaclia: comparte inventario con Fotocasa; el JSON va dentro de window.__INITIAL_PROPS__."""
import json
import re

from ..http import get

BASE = "https://www.habitaclia.com"
PAGES = {"alquiler": "alquiler-badajoz", "venta": "viviendas-badajoz"}
MAX_PAGES = 60


def _parse(html):
    m = re.search(r'window\.__INITIAL_PROPS__\s*=\s*JSON\.parse\((".*?")\);?\s*</script>', html, re.S)
    if not m:
        return [], 1
    ctx = json.loads(json.loads(m.group(1)))["initialSearchResultsPage"]["initialSearchContext"]
    res = ctx.get("results", {})
    return res.get("items", []), res.get("pagination", {}).get("totalPages", 1)


def scrape():
    out = []
    for operation, slug in PAGES.items():
        seen = set()
        page = 0
        while page < MAX_PAGES:
            # Habitaclia numera desde 0: la segunda página es "-1.htm".
            html = get(f"{BASE}/{slug}{'' if page == 0 else f'-{page}'}.htm")
            if not html:
                break
            items, total_pages = _parse(html)
            new = [i for i in items if i["id"] not in seen]
            if not new:
                break
            for it in new:
                seen.add(it["id"])
                s, p, t = it.get("summary", {}), it.get("property", {}), it.get("transaction", {})
                loc = s.get("location", {})
                coords = loc.get("coordinates") or {}
                images = (s.get("multimedia") or {}).get("images") or []
                price = (t.get("price") or {})
                out.append({
                    "source": "habitaclia",
                    "id": f"habitaclia:{it['id']}",
                    "group_key": it["id"],
                    "url": BASE + ((it.get("urls") or {}).get("canonical") or it.get("navigationUrl", "")),
                    "operation": operation,
                    "price": None if price.get("hidden") else price.get("amount"),
                    "rooms": p.get("rooms"),
                    "bathrooms": p.get("bathrooms"),
                    "m2": p.get("builtSurface"),
                    "zone": loc.get("district"),
                    "title": s.get("title"),
                    "image": images[0]["url"] if images else None,
                    "lat": coords.get("latitude"),
                    "lon": coords.get("longitude"),
                })
            page += 1
            if page >= total_pages:
                break
    return out
