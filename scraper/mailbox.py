"""Lee los correos de alertas de los portales que no se pueden consultar directamente.

El buzón se configura con los secrets EMAIL_USER y EMAIL_PASSWORD (contraseña de aplicación
de Gmail). Solo se lee: los correos no se marcan como leídos ni se borran.
"""
import email
import imaplib
import os
from datetime import datetime, timedelta, timezone
from email.header import decode_header, make_header
from email.utils import parsedate_to_datetime

HOST = os.environ.get("EMAIL_IMAP_HOST", "imap.gmail.com")
DAYS = 60  # los anuncios de alertas más antiguas se dan por caducados

_cache = None


def _messages():
    """Descarga una sola vez por ejecución los correos de los últimos DAYS días."""
    global _cache
    if _cache is not None:
        return _cache
    user, password = os.environ.get("EMAIL_USER"), os.environ.get("EMAIL_PASSWORD")
    if not user or not password:
        raise RuntimeError("faltan los secrets EMAIL_USER y EMAIL_PASSWORD")
    since = (datetime.now(timezone.utc) - timedelta(days=DAYS)).strftime("%d-%b-%Y")
    out = []
    conn = imaplib.IMAP4_SSL(HOST)
    try:
        conn.login(user, password)
        conn.select("INBOX", readonly=True)
        _, data = conn.search(None, "SINCE", since)
        for num in data[0].split():
            _, parts = conn.fetch(num, "(BODY.PEEK[])")
            msg = email.message_from_bytes(parts[0][1])
            html = None
            for part in msg.walk():
                if part.get_content_type() == "text/html":
                    payload = part.get_payload(decode=True) or b""
                    html = payload.decode(part.get_content_charset() or "utf-8", errors="replace")
            try:
                date = parsedate_to_datetime(msg.get("Date"))
            except (TypeError, ValueError):
                date = None
            out.append({
                "from": str(make_header(decode_header(msg.get("From", "")))),
                "subject": str(make_header(decode_header(msg.get("Subject", "")))),
                "date": date,
                "html": html,
            })
    finally:
        try:
            conn.logout()
        except Exception:  # noqa: BLE001
            pass
    _cache = out
    return out


def alerts(sender_domain):
    """Correos HTML recibidos de ese dominio, del más antiguo al más reciente."""
    found = [m for m in _messages() if sender_domain in m["from"].lower() and m["html"]]
    found.sort(key=lambda m: m["date"] or datetime.min.replace(tzinfo=timezone.utc))
    print(f"  {len(found)} correos de {sender_domain}")
    return found
