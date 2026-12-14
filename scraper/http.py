"""Cliente HTTP compartido con pausas entre peticiones."""
import random
import time

import requests

HEADERS = {
    "User-Agent": ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                   "(KHTML, like Gecko) Chrome/131.0 Safari/537.36"),
    "Accept-Language": "es-ES,es;q=0.9",
}

_session = requests.Session()
_session.headers.update(HEADERS)


def get(url: str) -> str | None:
    """Descarga una página. Devuelve None si la respuesta no es 200."""
    time.sleep(random.uniform(1.5, 3.0))
    try:
        r = _session.get(url, timeout=30)
    except requests.RequestException as e:
        print(f"  ! {url}: {e}")
        return None
    if r.status_code != 200:
        print(f"  ! {url}: HTTP {r.status_code}")
        return None
    return r.text
