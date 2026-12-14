"""Recoge los anuncios de todas las fuentes y escribe docs/data/pisos.json."""
import json
import pathlib
from datetime import datetime, timezone

from .dedupe import assign_groups
from .sources import fotocasa, habitaclia, pisoscom

OUT = pathlib.Path(__file__).resolve().parent.parent / "docs" / "data" / "pisos.json"
SOURCES = {"fotocasa": fotocasa, "habitaclia": habitaclia, "pisos.com": pisoscom}


def main():
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    previous = {}
    if OUT.exists():
        previous = {it["id"]: it for it in json.loads(OUT.read_text()).get("items", [])}

    items, status = [], {}
    for name, module in SOURCES.items():
        print(f"== {name}")
        try:
            found = module.scrape()
        except Exception as e:  # noqa: BLE001 - una fuente rota no debe parar las demás
            print(f"  ! error: {e!r}")
            found = []
        if found:
            status[name] = {"ok": True, "count": len(found), "updated": now}
        else:
            # Si una fuente falla, se conservan sus anuncios de la última ejecución buena.
            found = [it for it in previous.values() if it["source"] == name]
            prev_status = {}
            if OUT.exists():
                prev_status = json.loads(OUT.read_text()).get("sources", {}).get(name, {})
            status[name] = {"ok": False, "count": len(found), "updated": prev_status.get("updated")}
        print(f"  {len(found)} anuncios")
        items.extend(found)

    for it in items:
        prev = previous.get(it["id"])
        it["first_seen"] = prev["first_seen"] if prev and prev.get("first_seen") else now
        it.pop("group", None)

    assign_groups(items)
    groups = len({it["group"] for it in items})
    print(f"Total: {len(items)} anuncios, {groups} pisos distintos")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({"updated": now, "sources": status, "items": items},
                              ensure_ascii=False, separators=(",", ":")))


if __name__ == "__main__":
    main()
