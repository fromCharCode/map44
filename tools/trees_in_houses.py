#!/usr/bin/env python3
"""Bäume, die in Häusern, Vordächern oder Durchfahrten stehen, aus der Karte nehmen oder vor die Wand rücken.

Die Bäume stammen aus dem Laserscan. Wo die Karte ein Haus nicht oder nur als Klotz von 3 m kannte, galt seine Dachkante als Krone,
und Obstbäume der Gärten landeten in Lauben. Geprüft werden alle Häuser: die der Karte ohne die ersetzten, die ergänzten
(lod2_parts) und die aus dem Oberflächenmodell (dom_blocks). Ausgabe je Kachel: trees_out/<kachel>.json mit
  {"weg": [x, z, …], "neu": [x, z, x neu, z neu, …]}      Angaben in Dezimetern, FacadeParts._fell wendet sie beim Laden an.

Aufruf (shapely nötig): python trees_in_houses.py <Kartenordner tiles> <facade-Ordner> [--nur kachel …]
Erst nach lod2_parts.py und dom_blocks.py ausführen und nach jeder Änderung an ihnen wiederholen.
"""
import collections
import json
import math
import os
import sys

from shapely import STRtree
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import nearest_points

WALL, NEW = 0.25, 1.0  # näher steht der Stamm in der Wand; ergänzte und ersetzte Häuser sind neu im Bild, dort ragten Äste durch die Dachkante
SHIFT, GAP = 3.0, 1.1  # so weit darf ein Baum rücken, so weit steht er danach vor der Wand


def load(path):
    return json.load(open(path, encoding="utf-8")) if os.path.exists(path) else {}


def dm(v):
    return math.floor(v * 10.0 + 0.5)


def poly(rings):
    p = Polygon(rings[0], rings[1:])
    return p if p.is_valid else p.buffer(0)


def tiles_of(p):
    a, b, c, d = p.bounds
    return {f"{int((x + 411000) // 2000) * 2}_{int((5656200 - z) // 2000) * 2}" for x in (a, c) for z in (b, d)}


def top(b):
    return b["ref"] + max([b["eave"]] + (b.get("roof") or [])[1::3])


def corridor(w):
    return LineString([q[:2] for q in w["pts"]]).buffer(w["w"] / 2 + 0.3, cap_style="flat")


def entry(b):
    """Fläche, Kennung, Unterkante, Oberkante. Unterkante nur bei Teilen auf Stützen (Vordächer)."""
    return poly(b["rings"]), b["id"], b["base"] if b.get("elev") else -1e9, top(b)


def collect(facade):
    """Neue Häuser aller Kacheln, einsortiert in jede Kachel, die sie berühren"""
    out = collections.defaultdict(lambda: collections.defaultdict(list))
    for d, art in (("lod2_parts", "Haus ergänzt"), ("dom_blocks", "Haus ersetzt")):
        path = os.path.join(facade, d)
        for f in sorted(os.listdir(path)) if os.path.isdir(path) else []:
            j = load(os.path.join(path, f))
            for b in j.get("teile", []):
                if b.get("elev") or not b.get("stacked"):
                    e = entry(b)
                    for k in tiles_of(e[0]):
                        out[k]["Vordach neu" if b.get("elev") else art].append(e)
            for w in j.get("durchfahrten", []):
                p = corridor(w)
                for k in tiles_of(p):
                    out[k]["Durchfahrt neu"].append((p, str(w["b"]), -1e9, 1e9))
    return out


def standing(c, gone):
    """Bodenständige Häuser und Vordächer einer Kachel ohne die ersetzten"""
    return [b for b in c["buildings"] if b["id"] not in gone and b["rings"] and len(b["rings"][0]) > 2 and (b.get("elev") or not b.get("stacked"))]


def border(tiles, facade):
    """Häuser der Karte, die in eine Nachbarkachel ragen: Die Bäume unter ihnen stehen in deren Liste"""
    out = collections.defaultdict(list)
    for key in sorted(os.listdir(tiles)):
        c = load(os.path.join(tiles, key, "city.json"))
        if not c:
            continue
        gone = set(load(f"{facade}/dom_blocks/{key}.json").get("weg", []))
        for b in standing(c, gone):
            x, z = [q[0] for q in b["rings"][0]], [q[1] for q in b["rings"][0]]
            ks = {f"{int((u + 411000) // 2000) * 2}_{int((5656200 - v) // 2000) * 2}" for u in (min(x), max(x)) for v in (min(z), max(z))}
            if ks != {key}:
                e = entry(b)
                for k in ks - {key}:
                    out[k].append(e)
    return out


def main():
    tiles, facade = sys.argv[1:3]
    only = sys.argv[4:] if "--nur" in sys.argv else sorted(os.listdir(tiles))
    new, tot, seen = collect(facade), collections.Counter(), collections.defaultdict(list)
    near = border(tiles, facade)
    out = os.path.join(facade, "trees_out")
    os.makedirs(out, exist_ok=True)
    for key in only:
        c = load(os.path.join(tiles, key, "city.json"))
        if not c.get("trees"):
            continue
        gone = set(load(f"{facade}/dom_blocks/{key}.json").get("weg", []))
        old = [entry(b) for b in standing(c, gone)] + near[key]
        sets = dict(new[key])
        sets["Haus der Karte"] = [e for e in old if e[2] < -1e8]
        sets["Vordach der Karte"] = [e for e in old if e[2] > -1e8]
        sets["Durchfahrt der Karte"] = [(corridor(w), str(w["b"]), -1e9, 1e9) for w in c.get("passages", []) if len(w["pts"]) > 1]
        pts, bad = [Point(t[0], t[1]) for t in c["trees"]], {}
        tot["Bäume"] += len(pts)
        for art, lst in sets.items():
            if not lst:
                continue
            for i, j in zip(*STRtree([e[0] for e in lst]).query(pts, "dwithin", (WALL if art == "Haus der Karte" else NEW) if art.startswith("Haus") else 0.0)):
                t, e = c["trees"][i], lst[j]
                # Unter einem Vordach darf ein Baum stehen, solange er es nicht durchstößt. Auf einer Tiefgarage auch.
                if e[3] < t[2] + 1.5 or e[2] > -1e8 and (t[2] + t[3] < e[2] + 0.3 or t[2] > e[2] - 1.0):
                    continue
                bad.setdefault(int(i), []).append((art, e))
        solid = [e[0] for a, lst in sets.items() if not a.startswith("Durchfahrt") for e in lst]
        tree = STRtree(solid) if solid else None
        ways = [(LineString([q[:2] for q in r["pts"]]), r["width"]) for r in c["roads"] if len(r["pts"]) > 1 and not r.get("bridge")]
        road = STRtree([w[0] for w in ways]) if ways else None
        res = {"weg": [], "neu": []}
        for i, why in bad.items():
            t, art = c["trees"][i], why[0][0]
            tot[art] += 1
            seen[art].append((why[0][1][1], key, t[0], t[1], t[3]))
            # Eine Krone hoch über dem Dach gehört zu einem Baum neben dem Haus: Der Laserscan legt den Stamm unter ihre Spitze
            spot = None
            if all(a.startswith("Haus") for a, _ in why) and t[2] + t[3] > max(e[3] for _, e in why) + 2.0:
                p, h = pts[i], why[0][1][0]
                q = nearest_points(h.boundary, p)[0]
                n = math.dist((q.x, q.y), (p.x, p.y))
                if n < SHIFT:
                    s = 1.0 if h.contains(p) else -1.0
                    d = ((q.x - p.x) / n * s, (q.y - p.y) / n * s) if n > 0.02 else None
                    if d:
                        r = Point(q.x + d[0] * GAP, q.y + d[1] * GAP)
                        if not len(tree.query(r, "dwithin", GAP - 0.1)) and not (road and any(ways[j][0].distance(r) < ways[j][1] / 2 + 0.5 for j in road.query(r, "dwithin", 20.0))):
                            spot = r
            if spot:
                res["neu"] += [dm(t[0]), dm(t[1]), dm(spot.x), dm(spot.y)]
                tot["davon vor die Wand gerückt"] += 1
            else:
                res["weg"] += [dm(t[0]), dm(t[1])]
        path = os.path.join(out, key + ".json")
        if bad:
            json.dump(res, open(path, "w"), separators=(",", ":"))
        elif os.path.exists(path):
            os.remove(path)
    for a in ["Bäume"] + sorted(k for k in tot if k != "Bäume"):
        print(f"{a:32s}{tot[a]:8d}")
    for art, lst in sorted(seen.items()):
        print(f"\n{art}: {len(lst)} Bäume in {len({w[0] for w in lst})} Bauten")
        for g, n in collections.Counter(w[0] for w in lst).most_common(10):
            e = next(w for w in lst if w[0] == g)
            print(f"  {n:4d}  {g}  {e[1]}  bei {e[2]:.0f}/{e[3]:.0f}, Höhe {e[4]}")


if __name__ == "__main__":
    main()
