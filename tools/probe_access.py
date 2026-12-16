import re, time, requests
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36",
     "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8", "Accept-Language": "es-ES,es;q=0.9"}
URLS = {
 "idealista": "https://www.idealista.com/alquiler-viviendas/badajoz-badajoz/",
 "milanuncios": "https://www.milanuncios.com/alquiler-de-pisos-en-badajoz-badajoz/",
 "yaencontre": "https://www.yaencontre.com/alquiler/pisos/badajoz",
 "tucasa": "https://www.tucasa.com/alquiler/viviendas/badajoz/badajoz-capital/",
 "enalquiler": "https://www.enalquiler.com/alquiler_piso_badajoz.html",
 "altamira": "https://www.altamirainmuebles.com/venta-pisos/badajoz-provincia/badajoz",
 "solvia": "https://www.solvia.es/es/comprar/viviendas/badajoz/badajoz",
 "haya": "https://www.haya.es/comprar/viviendas/badajoz/badajoz/",
 "aliseda": "https://www.alisedainmobiliaria.com/comprar-viviendas/badajoz/badajoz",
 "servihabitat": "https://www.servihabitat.com/es/venta/viviendas/badajoz/badajoz",
 "bbva_vivienda": "https://www.bbvavivienda.com/",
 "casaktua": "https://www.casaktua.com/viviendas/badajoz/badajoz/",
}
for name, u in URLS.items():
    time.sleep(2)
    try:
        r = requests.get(u, headers=H, timeout=30)
        t = r.text
        title = re.search(r"<title[^>]*>(.*?)</title>", t, re.S | re.I)
        flags = [w for w in ("captcha", "datadome", "cloudflare", "access denied", "request blocked", "geo.captcha", "__NEXT_DATA__", "application/ld+json", "badajoz") if w.lower() in t.lower()]
        print(f"{name:14} {r.status_code} {len(t):>8}B final={r.url[:90]} title={(title.group(1).strip()[:80] if title else '-')!r} flags={flags}")
    except Exception as e:
        print(f"{name:14} ERR {e!r}"[:300])
