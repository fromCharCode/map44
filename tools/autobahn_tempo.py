"""Tempolimits der Autobahnen und ihrer Rampen als kleine Tabelle für das Spiel (godot/assets/autobahn_tempo.json).

  python3 tools/autobahn_tempo.py <Ordner mit den Kacheln> [osm.json]

In den Kacheldaten steht „speed“ 100, wenn OpenStreetMap keine Zahl nennt. Das trifft unbegrenzte Abschnitte („none“) genauso wie
Strecken mit Wechselverkehrszeichen („signals“, A 4 zwischen Dreieck Dresden-West und Dresden-Nord). Beides unterscheidet erst diese
Tabelle: OSM-Nummer des Wegs -> km/h, 0 = unbegrenzt, -1 = Wechselverkehrszeichen. Rampen ohne Angabe fehlen, dort bestimmt die Kurve
das Tempo. Wege, die es in OpenStreetMap nicht mehr gibt, übernehmen den Wert des angrenzenden Wegs.

Dazu kommen je Weg „links“ (der zusätzliche Fahrstreifen liegt links, aus placement und turn:lanes) und „dtv“, die Kfz je Tag im ganzen
Querschnitt nach Abschnitten (siehe SECTIONS).

Quelle: © OpenStreetMap-Mitwirkende, ODbL. Ohne osm.json fragt das Skript die Overpass-Schnittstelle nach den Merkmalen der Wege.
"""
import json
import os
import sys
import urllib.parse
import urllib.request

URL = "https://overpass-api.de/api/interpreter"
QUERY = '[out:json][timeout:120];way["highway"~"^(motorway|motorway_link|trunk|trunk_link)$"](50.90,13.52,51.22,13.94);out tags;'
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "godot", "assets", "autobahn_tempo.json")
CLS = ("motorway", "motorway_link")
# Kfz/24 h je Querschnitt. Belegt ist nur die A 4 bei Dresden-Nord (103 293, Zählstelle 2019, sechs Streifen). Die übrigen Werte sind
# Größenordnungen ohne Zählbeleg: A 17 und A 13 nach der Vorgabe des Auftrags, A 4 westlich und östlich der Dreiecke geschätzt.
SECTIONS = {"A 17": 45000, "A 13": 50000, "A 4 West": 85000, "A 4": 103300, "A 4 Ost": 60000}


def tags(path):
    if path:
        data = open(path, encoding="utf-8").read()
    else:
        req = urllib.request.Request(URL, data=urllib.parse.urlencode({"data": QUERY}).encode(), headers={"User-Agent": "osm-tag-lookup/1.0"})
        data = urllib.request.urlopen(req, timeout=150).read().decode("utf-8")
    return {e["id"]: e["tags"] for e in json.loads(data)["elements"]}


def edges(root):
    """Autobahnkanten aller Kacheln: (Weg, Klasse, Tempo in den Daten, Knoten a, Knoten b)"""
    for tile in sorted(os.listdir(root)):
        p = os.path.join(root, tile, "city.json")
        if not os.path.exists(p):
            continue
        g = json.load(open(p, encoding="utf-8")).get("graph")
        if not g:
            continue
        pos = {n["id"]: (round(n["pos"][0] * 2), round(n["pos"][2] * 2)) for n in g["nodes"]}
        for e in g["edges"]:
            if e["cls"] in CLS:
                yield int(e["wid"]), e["cls"], e["speed"], pos[e["a"]], pos[e["b"]]


def section(ref, x):
    """Abschnitt nach Straßennummer, bei der A 4 nach der Lage zu den Dreiecken Dresden-West (x = -8700) und Dresden-Nord (x = 1500)"""
    if "A 17" in ref or "A 13" in ref:
        return SECTIONS["A 17" if "A 17" in ref else "A 13"]
    return SECTIONS["A 4 West" if x < -8700 else ("A 4 Ost" if x > 1700 else "A 4")]


def extra_left(t):
    turn = str(t.get("turn:lanes", ""))
    if turn.startswith("merge_to_right"):
        return True
    return t.get("lanes") == "3" and t.get("placement") == "right_of:2" and "merge_to_left" not in turn and "slight_right" not in turn


def value(t, cls):
    v = str(t.get("maxspeed", "")).strip().lower()
    if v.isdigit():
        return int(v)
    if v == "signals":
        return -1
    if v == "none" or cls == "motorway":
        return 0
    return None


def main():
    root = sys.argv[1]
    T = tags(sys.argv[2] if len(sys.argv) > 2 else "")
    E = list(edges(root))
    res, gone, at = {}, {}, {}
    for w, cls, sp, a, b in E:
        for n in (a, b):
            at.setdefault(n, set()).add((w, cls))
        if w in T:
            v = value(T[w], cls)
            if v is not None:
                res[w] = v
        elif isinstance(sp, float):
            res[w] = int(sp)                                 # in den Daten beschildert, der Weg heißt heute anders
        elif cls == "motorway":
            gone.setdefault(w, set()).update((a, b))
    for _ in range(12):
        for w in [w for w in gone if w not in res]:
            near = [res[o] for n in gone[w] for o, c in at[n] if c == "motorway" and o in res]
            if near:
                res[w] = max(set(near), key=near.count)
    left = [w for w in gone if w not in res]
    side = sorted({w for w, cls, *_ in E if cls == "motorway" and extra_left(T.get(w, {}))})
    refs, dtv = {}, {}
    for w, cls, sp, a, b in E:
        if cls == "motorway" and "ref" in T.get(w, {}):
            refs[w] = T[w]["ref"]
    for _ in range(12):                                      # Wege ohne Nummer: vom Nachbarn
        for w, cls, sp, a, b in E:
            if cls == "motorway" and w not in refs:
                near = [refs[o] for n in (a, b) for o, c in at[n] if o in refs]
                if near:
                    refs[w] = near[0]
    for w, cls, sp, a, b in E:
        if cls == "motorway":
            dtv.setdefault(w, section(refs.get(w, "A 4"), a[0] * 0.5))
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump({"quelle": "OpenStreetMap-Mitwirkende, ODbL", "limit": {str(k): res[k] for k in sorted(res)}, "links": side,
                   "dtv": {str(k): dtv[k] for k in sorted(dtv)}}, f, separators=(",", ":"), ensure_ascii=False)
        f.write("\n")
    print("%d Wege, davon unbegrenzt %d, Wechselzeichen %d, vom Nachbarn übernommen %d, ohne Wert %s, Streifen links %d"
          % (len(res), sum(v == 0 for v in res.values()), sum(v < 0 for v in res.values()), len(gone) - len(left), left, len(side)))


if __name__ == "__main__":
    main()
