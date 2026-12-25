"""Belegte Bauzeit statt der ausgelosten: aus OpenStreetMap und vom Nachbarn, denn Häuser unter demselben Dach stammen aus derselben Zeit.

  nachbarjahr.py <karte/tiles> <facade-ordner> [haeuser.jsonl]

facade_eras.py kennt das Baujahr nur bei Kulturdenkmalen. Allen anderen Häusern zieht es ein Jahr aus der Verteilung des Zensus. Steht nur eine
Hälfte eines Doppelhauses in der Denkmalliste, wird die andere so zum Neubau von 1991 mit bodentiefen Fenstern. Grenzt ein Haus mit
Steildach an ein Denkmal von 1872 bis 1918 und stimmen Traufe und First überein, übernimmt es dessen Epoche. In einer Zeile gilt das auch
für den übernächsten Nachbarn. Putz und Farbe bleiben: Dass der Nachbar Klinker zeigt, belegt nichts für dieses Haus.
haeuser.jsonl (siehe osm_neubau.py) nennt für einige hundert Häuser ein Baujahr (start_date), das geht dem Nachbarn vor.
Ergebnis: facade/baujahr.json mit Kennung (ohne "DESNAT") und Epoche.
"""
import json
import os
import re
import sys

from shapely import STRtree
from shapely.geometry import Polygon
from shapely.ops import unary_union

EAVE, RIDGE = 0.8, 0.9          # größter Unterschied von Traufe und First in m
WALL = 4.0                      # so lang muss die gemeinsame Wand sein
ENDS = ((1770, 1), (1845, 2), (1872, 3), (1898, 4), (1919, 7), (1934, 8), (1946, 9), (1963, 10), (1991, 11), (2100, 12))      # wie facade_eras.py


def dated(path):
    """Grundrisse mit Baujahr aus OpenStreetMap"""
    out = []
    for line in open(path, encoding="utf-8"):
        h = json.loads(line)
        y = re.match(r"\D*(1[5-9]\d\d|20[0-2]\d)", h["t"].get("start_date", ""))
        if y and h["r"] and len(h["r"][0]) > 3:
            out.append((Polygon(h["r"][0]).buffer(0), int(y[1])))
    return out


def main():
    tiles, facade = sys.argv[1:3]
    res, count = {}, {}
    known = dated(sys.argv[3]) if len(sys.argv) > 3 else []
    kt, told = STRtree([p for p, _ in known]), 0
    for key in sorted(k for k in os.listdir(tiles) if re.fullmatch(r"\d+_\d+", k)):
        path = f"{tiles}/{key}/city.json"
        if not os.path.exists(path):
            continue
        extra = f"{facade}/lod2_parts/{key}.json"
        parts = json.load(open(path))["buildings"] + (json.load(open(extra))["teile"] if os.path.exists(extra) else [])
        houses = {}
        for b in parts:
            if not b.get("stacked") and not b.get("elev") and len(b["rings"][0]) > 2:
                houses.setdefault(b.get("gid", b["id"]), []).append(b)
        lst = []
        for gid, bs in houses.items():
            shapes = [Polygon(b["rings"][0]).buffer(0) for b in bs]
            i = max(range(len(bs)), key=lambda q: shapes[q].area * bs[q]["eave"])
            m, roof = bs[i], bs[i].get("roof") or []
            if not m.get("dk") and m["style"] in (0, 3, 4):
                y = next((known[q][1] for q in kt.query(shapes[i]) if known[q][0].intersection(shapes[i]).area > 0.6 * shapes[i].area), None)
                era = next((e for end, e in ENDS if y and y < end), 0)
                if era and era != m.get("era"):
                    res[gid] = era
                    told += 1
            if m["eave"] < 8 or shapes[i].area < 70 or not roof or isinstance(roof[0], list):
                continue
            top = max(roof[1::3])
            dk = m.get("dk")
            if top - m["eave"] < 2.5 or gid in res:
                continue
            lst.append({"gid": gid, "p": unary_union(shapes), "e": m["eave"] + m["ref"], "t": top + m["ref"], "era": m.get("era", 0),
                        "sure": bool(dk) and 1872 <= dk[0] <= 1918 and m.get("era") in (4, 5, 6, 7), "free": not dk and m["style"] in (0, 3) and m.get("era", 0) >= 8 and m.get("kind") in ("apartments", "residential", "yes", "house", "terrace", "commercial")})
        if not lst:
            continue
        tree = STRtree([h["p"] for h in lst])
        for _ in range(3):
            fresh = {}
            for n, h in enumerate(lst):
                if not h["free"]:
                    continue
                for q in tree.query(h["p"].buffer(0.4)):
                    o = lst[q]
                    if q != n and o["sure"] and abs(o["e"] - h["e"]) <= EAVE and abs(o["t"] - h["t"]) <= RIDGE and h["p"].buffer(0.4).intersection(o["p"].exterior if o["p"].geom_type == "Polygon" else o["p"].boundary).length >= WALL:
                        fresh[n] = {6: 5 if o["era"] == 6 else 0}.get(o["era"], o["era"])
                        break
            for n, era in fresh.items():
                lst[n].update(sure=True, free=False, era=era)
                res[lst[n]["gid"]] = era
                count[era] = count.get(era, 0) + 1
            if not fresh:
                break
    with open(f"{facade}/baujahr.json.neu", "w", encoding="utf-8") as f:
        json.dump({"epoche": {g.removeprefix("DESNAT"): e for g, e in sorted(res.items())}}, f, separators=(",", ":"))
    os.replace(f"{facade}/baujahr.json.neu", f"{facade}/baujahr.json")
    print(len(res), "Häuser, davon", told, "mit Baujahr aus OpenStreetMap, die übrigen je Epoche:", count)
    print("Prüffall:", {g: e for g, e in res.items() if g[-4:] in ("DW7F", "HEdE", "HbZm")})


main()
