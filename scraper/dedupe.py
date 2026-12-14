"""Agrupa anuncios que son el mismo piso publicado en varias plataformas."""
import math
from collections import defaultdict


def _dist_m(a, b):
    if None in (a["lat"], a["lon"], b["lat"], b["lon"]):
        return None
    dlat = math.radians(b["lat"] - a["lat"])
    dlon = math.radians(b["lon"] - a["lon"]) * math.cos(math.radians(a["lat"]))
    return 6371000 * math.hypot(dlat, dlon)


def _close(x, y, tol):
    return x and y and abs(x - y) <= tol * max(x, y)


def _same(a, b):
    if a["source"] == b["source"]:
        return False
    if not _close(a["price"], b["price"], 0.03):
        return False
    if a["m2"] and b["m2"] and not _close(a["m2"], b["m2"], 0.08):
        return False
    d = _dist_m(a, b)
    if d is not None:
        return d < 400
    za, zb = (a["zone"] or "").lower(), (b["zone"] or "").lower()
    return bool(za and zb and (za in zb or zb in za)) and bool(a["m2"] and b["m2"])


def assign_groups(items):
    parent = list(range(len(items)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    def union(i, j):
        parent[find(i)] = find(j)

    by_key = {}
    for i, it in enumerate(items):
        k = it.get("group_key")
        if k:
            if k in by_key:
                union(i, by_key[k])
            else:
                by_key[k] = i

    buckets = defaultdict(list)
    for i, it in enumerate(items):
        if it["price"] and it["rooms"] is not None:
            buckets[(it["operation"], it["rooms"])].append(i)
    for idx in buckets.values():
        idx.sort(key=lambda i: items[i]["price"])
        for n, i in enumerate(idx):
            for j in idx[n + 1:]:
                if items[j]["price"] > items[i]["price"] * 1.031:
                    break
                if _same(items[i], items[j]):
                    union(i, j)

    roots = {}
    for i, it in enumerate(items):
        r = find(i)
        roots.setdefault(r, it["id"])
        it["group"] = roots[r]
    return items
