"""Korrekturtabelle für die Dachhöhen bereits gebauter Karten.

  python3 tools/lod2_heights.py <ordner_mit_lod2_zips> <kartendaten/tiles> [--ohne datei ...] [kachel ...]

Bis Datenstand v20 stehen Häuser um die Differenz zwischen mittlerem Gelände und LoD2-Unterkante zu hoch (Begründung in
build_city.py bei "zrel"). Neu gebaute Karten brauchen die Tabelle nicht. Für vorhandene vergleicht dieses Skript die
Bezugshöhe jedes Teils mit den amtlichen LoD2-Kacheln (GeoSN, offene Daten) und schreibt die Abweichung in
godot/assets/models/facade/lod2_heights/<kachel>.json: {Teil ohne "DESNAT": Zentimeter zu hoch}. BuildingFix._heights()
zieht sie ab; fehlt die Datei, bleibt die Kachel wie sie ist.

Aufgenommen wird ein Haus, sobald eines seiner Teile mehr als MIN_ERR abweicht, dann aber mit allen Teilen: Sonst entstünden
neue Stufen innerhalb des Hauses. --ohne nennt Dateien (Skripte, Listen), deren Kennungen ausgelassen werden, weil dort eigene
Modelle stehen; "Kennung" gilt für das ganze Haus, "Kennung_5" für ein Teil.
Die Kacheln werden nacheinander gelesen, der Speicherbedarf bleibt unter 200 MB.
"""
import json
import os
import re
import statistics
import sys
import xml.etree.ElementTree as ET
import zipfile

B = "{http://www.opengis.net/citygml/building/1.0}"
G = "{http://www.opengis.net/gml}"
BASE_HEIGHT = 112.77
MIN_ERR, MAX_ERR = 0.6, 8.0          # ab hier fällt es auf bzw. liegt ein Datenfehler vor
PART_ERR = 0.15                      # übrige Teile eines aufgenommenen Hauses
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "godot", "assets", "models", "facade", "lod2_heights")


def _z(unit, tag):
    res = []
    for s in unit:
        if s.tag == B + "boundedBy":
            for q in s:
                if q.tag == B + tag:
                    for p in q.iter(G + "posList"):
                        res += [float(v) for v in (p.text or "").split()[2:-3:3]]
    return res


def bottoms(path):
    """Teil -> Unterkante über NHN, Zählung der Teile wie in lod2.read_tile."""
    res = {}
    with zipfile.ZipFile(path) as z:
        name = next(n for n in z.namelist() if n.endswith(".gml"))
        with z.open(name) as f:
            for _, el in ET.iterparse(f, events=("end",)):
                if el.tag != B + "Building":
                    continue
                gid = el.get(G + "id") or ""
                units = [(gid, el)] + [(f"{gid}_{i}", p.find(B + "BuildingPart")) for i, p in enumerate(el.findall(B + "consistsOfBuildingPart"))]
                for uid, u in units:
                    if u is None:
                        continue
                    ground = _z(u, "GroundSurface")
                    rest = [] if ground else (_z(u, "WallSurface") or _z(u, "RoofSurface"))
                    if ground or rest:
                        res[uid] = statistics.median(ground) if ground else min(rest)
                el.clear()
    return res


def table(key, low, tiles, skip, whole=()):
    """Tabelle einer Kachel schreiben. low: Teil -> Unterkante über NHN, whole: Häuser, die schon ab PART_ERR aufgenommen werden."""
    houses, seen = {}, 0
    for b in json.load(open(os.path.join(tiles, key, "city.json"), encoding="utf-8"))["buildings"]:
        if b["id"] not in low or b["id"] in skip or b["gid"] in skip:
            continue
        seen += 1
        err = b["ref"] - (low[b["id"]] - BASE_HEIGHT)
        if PART_ERR <= abs(err) <= MAX_ERR:
            houses.setdefault(b["gid"], {})[b["id"]] = err
    rec = {k.removeprefix("DESNAT"): round(v * 100) for g, h in houses.items() if g in whole or max(map(abs, h.values())) >= MIN_ERR for k, v in h.items()}
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, key + ".json"), "w") as f:
        json.dump(rec, f, separators=(",", ":"), sort_keys=True)
    over = sum(abs(v) >= MIN_ERR for h in houses.values() for v in h.values())
    print(f"{key}: {seen} Teile verglichen, {over} über {MIN_ERR} m, {len(rec)} in der Tabelle, größte Abweichung {max(map(abs, rec.values()), default=0) / 100:.1f} m", flush=True)


def main():
    zips, tiles, args = sys.argv[1], sys.argv[2], sys.argv[3:]
    skip = set()
    while "--ohne" in args:
        i = args.index("--ohne")
        skip |= set(re.findall(r"DESNAT\w+", open(args[i + 1], encoding="utf-8").read()))
        del args[i:i + 2]
    for key in args or sorted(os.listdir(tiles)):
        e, n = key.split("_")
        zp, cp = os.path.join(zips, f"lod2_33{e}_{n}_2_sn_citygml.zip"), os.path.join(tiles, key, "city.json")
        if not (os.path.exists(zp) and os.path.exists(cp)):
            continue
        table(key, bottoms(zp), tiles, skip)


if __name__ == "__main__":
    main()
