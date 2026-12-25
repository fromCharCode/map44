# Betriebsbauten der Bahn und der Industrie, die in den Daten wie Wohnhäuser aussehen: Sie bekommen keine Balkone, Loggien und Klappläden.
# betrieb.py <flaechen.jsonl> <kachelordner> <fassadenordner>
# flaechen.jsonl: je Zeile eine Fläche aus dem OSM-Auszug mit "t" (landuse railway oder industrial) und "r" (Umrisse in Spielkoordinaten).
# Schreibt betrieb.json mit den Kennungen des Landesmodells ohne "DESNAT". Ein Haus zählt, wenn es überwiegend auf einer solchen Fläche oder
# zwischen Gleisen steht und die Karte es nicht ausdrücklich als Wohnhaus führt.
import json, math, os, sys

from shapely import STRtree
from shapely.geometry import LineString, Point, Polygon

HOME = ("apartments", "residential", "house", "detached", "terrace", "semidetached_house", "dormitory", "hotel", "church", "chapel", "allotment_house", "bungalow")
SHARE = 0.6           # so viel der Grundfläche muss auf der Fläche liegen
NEAR = 14.0           # Gleis so nah am Haus
GAP = math.radians(215)      # größter gleisfreier Winkel um das Haus: Gleise auf beiden Seiten


def shape(rings):
    p = Polygon(rings[0], [r for r in rings[1:] if len(r) > 2])
    return p if p.is_valid else p.buffer(0)


def between(p, tracks, tree):
    c, w = p.centroid, []
    if not any(p.distance(tracks[i]) < NEAR for i in tree.query(p.buffer(NEAR))):
        return False
    for i in tree.query(c.buffer(60)):
        q = tracks[i].interpolate(tracks[i].project(c))
        w.append(math.atan2(q.y - c.y, q.x - c.x))
    w.sort()
    return len(w) > 1 and max((w[(k + 1) % len(w)] - w[k]) % (2 * math.pi) for k in range(len(w))) < GAP


def main():
    src, tiles, facade = sys.argv[1:4]
    land = []
    for line in open(src, encoding="utf-8"):
        h = json.loads(line)
        land += [shape([r]) for r in h["r"] if len(r) > 3]
    lt = STRtree(land)
    found, why, styles = {}, {}, {}
    for key in sorted(os.listdir(tiles)):
        path = f"{tiles}/{key}/city.json"
        if not os.path.exists(path):
            continue
        city = json.load(open(path))
        extra = f"{facade}/lod2_parts/{key}.json"
        parts = city["buildings"] + (json.load(open(extra))["teile"] if os.path.exists(extra) else [])
        tracks = [LineString([(a[0], a[1]), (b[0], b[1])]) for r in city["rails"] if r.get("kind") == "rail" for a, b in zip(r["pts"], r["pts"][1:]) if a[:2] != b[:2]]
        tt = STRtree(tracks) if tracks else None
        houses = {}
        for b in parts:
            if not b.get("stacked") and len(b["rings"][0]) > 2:
                houses.setdefault(b.get("gid", b["id"]), []).append(b)
        for gid, bs in houses.items():
            m = max(bs, key=lambda b: shape(b["rings"]).area)
            if m["style"] not in (0, 2, 3, 6) or m.get("kind") in HOME or m.get("dk") is not None or m["eave"] < 3.0:
                continue
            ps = [shape(b["rings"]) for b in bs]
            a = sum(p.area for p in ps)
            on = sum(p.intersection(land[i]).area for p in ps for i in lt.query(p, predicate="intersects"))
            r = "Fläche" if on >= SHARE * a else ("Gleise" if tt is not None and between(shape(m["rings"]), tracks, tt) else "")
            if r:
                found[gid] = m
                why[r] = why.get(r, 0) + 1
                styles[(m["style"], m["kind"])] = styles.get((m["style"], m["kind"]), 0) + 1
    out = {"quelle": "© OpenStreetMap-Mitwirkende, ODbL 1.0", "haeuser": sorted(g.removeprefix("DESNAT") for g in found)}
    with open(f"{facade}/betrieb.json.neu", "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, separators=(",", ":"))
    os.replace(f"{facade}/betrieb.json.neu", f"{facade}/betrieb.json")
    print(len(land), "Flächen,", len(found), "Häuser:", why, sorted(styles.items(), key=lambda q: -q[1])[:12])
    print("dabei:", {g: g in {k[-4:] for k in found} for g in ("HqbW", "IWkO", "HksP", "00lS")})


main()
