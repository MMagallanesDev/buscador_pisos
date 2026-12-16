"""Temporal: muestra los correos de alertas que hay en el buzón y una ficha de Solvia."""
import email, imaplib, os, re, base64, gzip
from email.header import decode_header, make_header
import requests

H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36",
     "Accept-Language": "es-ES,es;q=0.9"}
r = requests.get("https://www.solvia.es/es/propiedades/comprar/casa-badajoz-3-dormitorios-215058-260882", headers=H, timeout=40)
print("@@@ solvia_ficha", r.status_code)
b = base64.b64encode(gzip.compress(r.content, 9)).decode()
for i in range(0, len(b), 20000):
    print(f"@@B solvia_ficha {b[i:i+20000]}")

user, pw = os.environ.get("EMAIL_USER"), os.environ.get("EMAIL_PASSWORD")
print("secrets presentes:", bool(user), bool(pw))
M = imaplib.IMAP4_SSL("imap.gmail.com")
M.login(user, pw)
M.select("INBOX", readonly=True)
typ, data = M.search(None, "ALL")
ids = data[0].split()
print("correos en INBOX:", len(ids))
for n, i in enumerate(ids[-40:]):
    typ, d = M.fetch(i, "(BODY.PEEK[])")
    msg = email.message_from_bytes(d[0][1])
    frm = str(make_header(decode_header(msg.get("From", ""))))
    subj = str(make_header(decode_header(msg.get("Subject", ""))))
    print(f"\n### {msg.get('Date')} | {frm} | {subj}")
    if not re.search(r"idealista|milanuncios|yaencontre", frm, re.I):
        continue
    html = None
    for part in msg.walk():
        if part.get_content_type() == "text/html":
            html = part.get_payload(decode=True)
    if html:
        b = base64.b64encode(gzip.compress(html, 9)).decode()
        for k in range(0, len(b), 20000):
            print(f"@@B mail{n} {b[k:k+20000]}")
M.logout()
