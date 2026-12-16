"""Recoge los anuncios de todas las fuentes y escribe docs/data/pisos.json."""
import json
import os
import pathlib
import re
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone

from . import mailbox
from .dedupe import assign_groups, same as is_same
from .text import find_issue
from .zones import normalize_zone
from .sources import fotocasa, habitaclia, pisoscom, solvia, yaencontre

OUT = pathlib.Path(__file__).resolve().parent.parent / "docs" / "data" / "pisos.json"
ROOM_RE = re.compile(r"habitaci[oó]n (en|individual|doble)|alquil\w* habitaci|compa[nñ]er[oa]s?|compartid|estudiantes?", re.I)
SOURCES = {"fotocasa": fotocasa, "habitaclia": habitaclia, "pisos.com": pisoscom, "solvia": solvia,
           "yaencontre": yaencontre}


def discard_issues(items):
    """Quita los pisos con incidencias (ocupados, proindiviso, subastas...).

    También caen las copias directas del anuncio en otros portales (mismo identificador o
    misma operación, habitaciones, precio, superficie y ubicación), aunque su texto no lo diga.
    No se descarta el grupo entero porque la agrupación es transitiva y a veces une pisos
    parecidos de una misma promoción.
    """
    by_group = defaultdict(list)
    for it in items:
        by_group[it["group"]].append(it)
    reason = {}
    for it in items:
        if not it.get("issue"):
            continue
        reason[it["id"]] = it["issue"]
        for other in by_group[it["group"]]:
            same_key = it.get("group_key") and other.get("group_key") == it["group_key"]
            if other["id"] not in reason and (same_key or (other["rooms"] == it["rooms"] and is_same(it, other))):
                reason[other["id"]] = it["issue"]
    kept = [it for it in items if it["id"] not in reason]
    reasons = Counter(reason.values())
    print(f"Descartados {len(reason)} anuncios por incidencias: "
          + ", ".join(f"{k} {v}" for k, v in reasons.most_common()))
    for it in kept:
        it.pop("issue", None)
    assign_groups(kept)  # se recalculan los grupos sin los anuncios descartados
    return kept


EMAIL_MAX_AGE = timedelta(days=60)


def merge_email_source(name, found, previous, now):
    """Fuentes de alertas por email: cada correo se lee una sola vez, así que se suman los pisos
    nuevos a los que ya había. Un piso caduca si lleva EMAIL_MAX_AGE sin salir en ninguna alerta."""
    merged = {it["id"]: dict(it) for it in previous.values() if it["source"] == name}
    for it in merged.values():
        it.setdefault("last_seen", it.get("first_seen") or now)
    for it in found:
        old = merged.get(it["id"])
        if old and old["last_seen"] > it["last_seen"]:
            continue  # ya teníamos una alerta más reciente
        merged[it["id"]] = it
    limit = (datetime.fromisoformat(now) - EMAIL_MAX_AGE).isoformat(timespec="seconds")
    kept = [it for it in merged.values() if it["last_seen"] >= limit]
    if len(kept) < len(merged):
        print(f"  caducan {len(merged) - len(kept)} anuncios sin alertas en {EMAIL_MAX_AGE.days} días")
    print(f"  {len(found)} anuncios en correos nuevos")
    return kept


def main():
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    previous, first_run = {}, now
    if OUT.exists():
        old = json.loads(OUT.read_text())
        previous = {it["id"]: it for it in old.get("items", [])}
        first_run = old.get("first_run") or old.get("updated") or now

    items, status = [], {}
    for name, module in SOURCES.items():
        print(f"== {name}")
        ok = True
        try:
            found = module.scrape()
            if getattr(module, "FROM_EMAIL", False):
                found = merge_email_source(name, found, previous, now)
        except Exception as e:  # noqa: BLE001 - una fuente rota no debe parar las demás
            print(f"  ! error: {e!r}")
            found, ok = [], False
        if found or (ok and getattr(module, "FROM_EMAIL", False)):
            status[name] = {"ok": True, "count": len(found), "updated": now}
        else:
            # Si una fuente falla, se conservan sus anuncios de la última ejecución buena.
            found = [it for it in previous.values() if it["source"] == name]
            prev_status = {}
            if OUT.exists():
                prev_status = json.loads(OUT.read_text()).get("sources", {}).get(name, {})
            status[name] = {"ok": False, "count": len(found), "updated": prev_status.get("updated")}
        print(f"  {len(found)} anuncios, {sum(1 for x in found if x.get('terrace'))} con terraza")
        items.extend(found)

    for it in items:
        prev = previous.get(it["id"])
        it["first_seen"] = prev["first_seen"] if prev and prev.get("first_seen") else now
        it.pop("group", None)
        it["zone"] = normalize_zone(it.get("zone"))
        # Marca anuncios que parecen habitaciones sueltas o pisos compartidos.
        it["room_only"] = it["operation"] == "alquiler" and bool(
            (it["price"] and it["price"] < 350) or ROOM_RE.search(it.get("title") or ""))

        # Los anuncios conservados de ejecuciones anteriores no traen descripción: se revisa el título.
        if "issue" not in it:
            it["issue"] = find_issue(it.get("title"), it["operation"])

    assign_groups(items)
    items = discard_issues(items)
    groups = len({it["group"] for it in items})
    print(f"Total: {len(items)} anuncios, {groups} pisos distintos")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({"updated": now, "first_run": first_run, "sources": status, "items": items},
                              ensure_ascii=False, separators=(",", ":")))

    # El workflow mueve estos correos a "Procesados" después de subir pisos.json.
    if os.environ.get("PROCESSED_MAILS_FILE"):
        mailbox.save_used(os.environ["PROCESSED_MAILS_FILE"])


if __name__ == "__main__":
    main()
