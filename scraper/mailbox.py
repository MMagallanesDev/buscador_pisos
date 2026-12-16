"""Lee los correos de alertas de los portales que no se pueden consultar directamente.

El buzón se configura con los secrets EMAIL_USER y EMAIL_PASSWORD (contraseña de aplicación
de Gmail). En cada ejecución se leen los correos de la bandeja de entrada; los que una fuente ha
usado se mueven a la etiqueta "Procesados" para no volver a leerlos. Eso se hace en un paso
aparte del workflow (`python -m scraper.mailbox FICHERO`), después de subir pisos.json al
repositorio, para no perder pisos si algo falla antes. Los correos de remitentes que todavía no se leen se quedan en la bandeja de entrada.
Los pisos ya cargados se conservan aunque se borre el correo (ver main.merge_email_source).
"""
import email
import imaplib
import os
from datetime import datetime, timezone
from email.header import decode_header, make_header
from email.utils import parsedate_to_datetime

HOST = os.environ.get("EMAIL_IMAP_HOST", "imap.gmail.com")
PROCESSED = "Procesados"

_cache = None
_used = set()  # UIDs de los correos que alguna fuente ha leído en esta ejecución


def _connect():
    user, password = os.environ.get("EMAIL_USER"), os.environ.get("EMAIL_PASSWORD")
    if not user or not password:
        raise RuntimeError("faltan los secrets EMAIL_USER y EMAIL_PASSWORD")
    conn = imaplib.IMAP4_SSL(HOST)
    conn.login(user, password)
    return conn


def _messages():
    """Descarga una sola vez por ejecución los correos de la bandeja de entrada."""
    global _cache
    if _cache is not None:
        return _cache
    out = []
    conn = _connect()
    try:
        conn.select("INBOX", readonly=True)
        _, data = conn.uid("SEARCH", None, "ALL")
        for uid in data[0].split():
            _, parts = conn.uid("FETCH", uid, "(BODY.PEEK[])")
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
                "uid": uid.decode(),
                "from": str(make_header(decode_header(msg.get("From", "")))),
                "subject": str(make_header(decode_header(msg.get("Subject", "")))),
                "date": date or datetime.now(timezone.utc),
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
    """Correos HTML de ese dominio que siguen en la bandeja, del más antiguo al más reciente."""
    found = [m for m in _messages() if sender_domain in m["from"].lower() and m["html"]]
    found.sort(key=lambda m: m["date"])
    print(f"  {len(found)} correos nuevos de {sender_domain}")
    return found


def mark_used(mails):
    """Lo llama cada fuente cuando ha leído sus correos sin errores."""
    _used.update(m["uid"] for m in mails)


def save_used(path):
    """Apunta los correos usados para que el paso siguiente del workflow los archive."""
    with open(path, "w") as f:
        f.write("\n".join(sorted(_used, key=int)))
    print(f"{len(_used)} correos pendientes de mover a {PROCESSED}")


def archive(uids):
    """Mueve a la etiqueta "Procesados" los correos indicados."""
    if not uids:
        return
    conn = _connect()
    try:
        conn.create(PROCESSED)  # falla sin más si ya existe
        conn.select("INBOX")
        typ, resp = conn.uid("MOVE", ",".join(uids), PROCESSED)
        if typ != "OK":
            raise RuntimeError(f"MOVE devolvió {typ}: {resp}")
        print(f"Movidos {len(uids)} correos a {PROCESSED}")
    finally:
        try:
            conn.logout()
        except Exception:  # noqa: BLE001
            pass


if __name__ == "__main__":
    import sys

    with open(sys.argv[1]) as f:
        archive([u for u in f.read().split() if u])
