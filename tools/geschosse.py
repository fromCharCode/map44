"""Häuser, deren Geschosse in OpenStreetMap gezählt sind, obwohl die Zahl der Schätzung aus der Traufhöhe gleicht.

  geschosse.py <haeuser.jsonl> <karte/tiles> <facade-ordner>

build_city.py übernimmt building:levels und schätzt sonst Traufhöhe durch 3,2. Weicht die Zahl von der Schätzung ab, ist sie gezählt, das
erkennt BuildingFix selbst. Gleichen sich beide, hält das Spiel sie bei hohen Altbaugeschossen für unglaubhaft und baut ein Geschoss zu wenig.
Diese Häuser nennt facade/geschosse.json (Hauskennung ohne "DESNAT"), es zählt jeweils das größte Teil. haeuser.jsonl wie bei osm_neubau.py.
Quelle: © OpenStreetMap-Mitwirkende (ODbL 1.0).
"""
import json
import os
import re
import sys

from shapely import STRtree
from shapely.geometry import Polygon

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dom_blocks as db  # noqa: E402
import dom_heights as dh  # noqa: E402
import lod2_parts as lp  # noqa: E402


def main():
    src, tiles, facade = sys.argv[1:4]
    osm = {}
    for line in open(src, encoding="utf-8"):
        if '"building:levels"' not in line:
            continue
        h = json.loads(line)
        m = re.match(r"\s*(\d+)", h["t"]["building:levels"])
        if m and int(m[1]) >= 3 and h["r"] and len(h["r"][0]) > 3:
            key = lp.tile_of(h["r"][0][0][0] + lp.ORIGIN_E, lp.ORIGIN_N - h["r"][0][0][1])
            osm.setdefault(key, []).append((int(m[1]), Polygon(h["r"][0]).buffer(0)))
    out = set()
    for key in sorted(k for k in os.listdir(tiles) if re.fullmatch(r"\d+_\d+", k) and k in osm):
        big = {}
        for b in dh.load(f"{tiles}/{key}/city.json").get("buildings", []):
            f = db.footprint(b)
            if f.area > big.get(b["gid"], (0.0,))[0]:
                big[b["gid"]] = (f.area, b, f)
        big = [(b, f) for _, b, f in big.values() if b.get("levels", 0) >= 3 and b["style"] in (0, 1, 3, 6) and b["levels"] == max(1, round(b["eave"] / 3.2))]
        parts, foot = [b for b, _ in big], [f for _, f in big]
        tree = STRtree(foot)
        for levels, p in osm[key]:
            for i in tree.query(p, predicate="intersects"):
                if parts[i]["levels"] == levels and foot[i].intersection(p).area > 0.6 * foot[i].area:
                    out.add(parts[i]["gid"].removeprefix("DESNAT"))
    with open(f"{facade}/geschosse.json.neu", "w", encoding="utf-8") as f:
        json.dump({"quelle": "© OpenStreetMap-Mitwirkende, ODbL 1.0", "haeuser": sorted(out)}, f, ensure_ascii=False, separators=(",", ":"))
    os.replace(f"{facade}/geschosse.json.neu", f"{facade}/geschosse.json")
    print(len(out), "Häuser")


if __name__ == "__main__":
    main()
