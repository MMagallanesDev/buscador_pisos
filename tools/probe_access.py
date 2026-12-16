import base64, gzip, time, requests
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36",
     "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8", "Accept-Language": "es-ES,es;q=0.9"}
URLS = {
 "solvia": "https://www.solvia.es/es/comprar/viviendas/badajoz/badajoz",
 "solvia_alq": "https://www.solvia.es/es/alquilar/viviendas/badajoz/badajoz",
 "aliseda": "https://www.alisedainmobiliaria.com/comprar-viviendas/extremadura/badajoz/badajoz",
 "aliseda_alq": "https://www.alisedainmobiliaria.com/alquilar-viviendas/extremadura/badajoz/badajoz",
 "altamira": "https://www.altamirainmuebles.com/venta-viviendas/badajoz-provincia/badajoz",
 "servihabitat": "https://www.servihabitat.com/es",
 "enalquiler": "https://www.enalquiler.com/",
 "haya": "https://www.haya.es/",
}
for name, u in URLS.items():
    time.sleep(2)
    try:
        r = requests.get(u, headers=H, timeout=40)
        print(f"@@@ {name} {r.status_code} {r.url}")
        b = base64.b64encode(gzip.compress(r.content, 9)).decode()
        for i in range(0, len(b), 20000):
            print(f"@@B {name} {b[i:i+20000]}")
    except Exception as e:
        print(f"@@@ {name} ERR {e!r}"[:300])
