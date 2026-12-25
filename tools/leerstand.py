# Häuser, die laut OpenStreetMap Ruine, leerstehend oder im Bau sind: Sie haben im Spiel nachts keine leuchtenden Fenster.
# leerstand.py <haeuser.jsonl> <kachelordner> <fassadenordner>
# haeuser.jsonl: je Zeile ein Gebäude aus dem OSM-Auszug mit "i" (Kennung), "t" (Merkmale) und "r" (Umrisse in Spielkoordinaten).
# Schreibt leerstand.json mit den Kennungen des Landesmodells ohne "DESNAT"; die Zuordnung läuft über die überdeckte Grundfläche.
import json, os, sys

from shapely import STRtree
from shapely.geometry import Polygon

STATES = ("ruins", "abandoned", "disused", "construction")
SHARE = 0.6           # so viel der Grundfläche muss im markierten Umriss liegen: ein leerer Anbau verdunkelt nicht das ganze Haus


def state(t):
    """Zustand laut Karte oder None"""
    for s in STATES:
        if t.get("building") == s or t.get(s + ":building", "no") != "no" or t.get(s) == "yes" and ("building" in t or s != "construction"):
            return s
    if t.get("historic") == "ruins" and "building" in t:
        return "ruins"
    # Ein teilweise bewohntes Haus im schlechten Zustand bleibt hell, nur "ruinous" zählt
    return "ruins" if t.get("building:condition") in ("ruinous", "ruins", "collapsed") else None


def shape(rings):
    p = Polygon(rings[0], [r for r in rings[1:] if len(r) > 2])
    return p if p.is_valid else p.buffer(0)


def main():
    src, tiles, facade = sys.argv[1:4]
    marks = []
    for line in open(src, encoding="utf-8"):
        h = json.loads(line)
        s = state(h["t"])
        if s:
            marks += [(shape([r]), s, h) for r in h["r"] if len(r) > 3]
    tree = STRtree([m[0] for m in marks])
    total, hit = {}, {}
    for key in sorted(os.listdir(tiles)):
        path = f"{tiles}/{key}/city.json"
        if not os.path.exists(path):
            continue
        parts = json.load(open(path))["buildings"]
        extra = f"{facade}/lod2_parts/{key}.json"
        if os.path.exists(extra):
            parts = parts + json.load(open(extra))["teile"]
        for b in parts:
            if b.get("stacked") or len(b["rings"][0]) < 3:
                continue
            gid, p = b.get("gid", b["id"]), shape(b["rings"])
            total[gid] = total.get(gid, 0.0) + p.area
            for i in tree.query(p, predicate="intersects"):
                a = p.intersection(marks[i][0]).area
                if a > 1.0:
                    e = hit.setdefault(gid, {"m2": 0.0, "k": key, "pos": b["pos"], "i": int(i), "beste": 0.0})
                    e["m2"] += a
                    if a > e["beste"]:
                        e["beste"], e["i"] = a, int(i)
    found = {g: e for g, e in hit.items() if e["m2"] >= SHARE * total[g]}
    out = {"quelle": "© OpenStreetMap-Mitwirkende, ODbL 1.0", "haeuser": sorted(g.removeprefix("DESNAT") for g in found)}
    with open(f"{facade}/leerstand.json.neu", "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, separators=(",", ":"))
    os.replace(f"{facade}/leerstand.json.neu", f"{facade}/leerstand.json")
    count = {}
    for e in found.values():
        s = marks[e["i"]][1]
        count[s] = count.get(s, 0) + 1
    print(len(marks), "Umrisse in der Karte,", len(found), "Häuser zugeordnet:", count)
    for g, e in sorted(found.items(), key=lambda q: -total[q[0]])[:30]:
        t = marks[e["i"]][2]["t"]
        print(f"  {g} {e['k']} ({e['pos'][0]:.0f}/{e['pos'][1]:.0f}) {total[g]:.0f} m² {marks[e['i']][1]} {t.get('name', '')} {t.get('addr:street', '')} {t.get('addr:housenumber', '')}")


main()
