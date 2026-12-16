import json, requests
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36",
     "Accept": "application/json, text/plain, */*", "Accept-Language": "es-ES,es;q=0.9",
     "Origin": "https://es.wallapop.com", "Referer": "https://es.wallapop.com/", "X-DeviceOS": "0"}
LAT, LON = 38.8794, -6.9707
urls = [
 f"https://api.wallapop.com/api/v3/search?source=search_box&category_id=200&latitude={LAT}&longitude={LON}&distance=10000&operation=rent&type=flat",
 f"https://api.wallapop.com/api/v3/search?category_ids=200&latitude={LAT}&longitude={LON}&distance=10000",
 f"https://api.wallapop.com/api/v3/search/section?category_id=200&latitude={LAT}&longitude={LON}&distance=10000&source=side_bar_filters",
 f"https://api.wallapop.com/api/v3/real_estate/search?latitude={LAT}&longitude={LON}&distance=10000&operation=rent&type=flat",
 f"https://api.wallapop.com/api/v3/general/search?category_ids=200&latitude={LAT}&longitude={LON}&distance=10000",
 "https://es.wallapop.com/inmobiliaria?latitude=38.8794&longitude=-6.9707&distance=10000",
]
for u in urls:
    try:
        r = requests.get(u, headers=H, timeout=30)
        print("\n=====", r.status_code, u)
        t = r.text
        print(t[:3000])
        try:
            j = r.json()
            def walk(o, p="", d=0):
                if d > 5: return
                if isinstance(o, dict):
                    for k, v in o.items(): print(p + "." + k, type(v).__name__, (len(v) if isinstance(v, (list, dict)) else ""))if d<3 else None; walk(v, p + "." + k, d + 1)
                elif isinstance(o, list) and o: walk(o[0], p + "[0]", d + 1)
            walk(j)
        except Exception: pass
    except Exception as e:
        print("ERR", u, e)
