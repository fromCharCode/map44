"""Auszug aller Gebäudeteile aus den Kacheln (nur lesen) für denkmale.py und tabelle.py.

    python auszug.py <Ordner tiles> <Zwischenordner>

Schreibt teile.pkl: je Teil die Felder aus FELD, dazu den Grundriss (WKB), und die Straßennamen mit ihren Achsen.
"""
import gc
import json
import pickle
import sys
import time
from pathlib import Path

import numpy as np
import shapely

FELD = ["kachel", "id", "gid", "style", "era", "yr", "dk", "wall", "osm", "levels", "eave", "ref", "base", "stacked", "elev", "kind", "name", "hn", "pw", "first", "x", "z"]
WEGE = {"primary", "secondary", "tertiary", "residential", "living_street", "unclassified", "pedestrian", "service", "trunk", "footway", "path", "track"}


def main():
    tiles, out = Path(sys.argv[1]), Path(sys.argv[2])
    gc.disable()
    teile, ringe, strassen = [], [], {}
    for d in sorted(tiles.iterdir()):
        f = d / "city.json"
        if not f.exists():
            continue
        c = json.loads(f.read_bytes())
        for b in c["buildings"]:
            rf = b.get("roof") or []
            top = max(rf[1::3]) if rf else float(b["eave"])
            r = b["rings"][0] if b.get("rings") else []
            teile.append([d.name, b["id"], b.get("gid") or b["id"], int(b.get("style", 0)), int(b.get("era", 0)), int(b.get("yr") or 0), b.get("dk"), b.get("wall", ""), bool(b.get("wall_osm")),
                          int(b.get("levels") or 1), float(b["eave"]), float(b["ref"]), float(b["base"]), bool(b.get("stacked")), bool(b.get("elev")), b.get("kind", ""), b.get("name", ""), str(b.get("hn") or ""),
                          len(b.get("pw") or []), float(top), float(b["pos"][0]), float(b["pos"][1])])
            ringe.append(r if len(r) > 2 else [[0, 0], [0, 1e-3], [1e-3, 0]])
        for r in c["roads"]:
            if r.get("name") and len(r["pts"]) > 1 and r["cls"] in WEGE:
                strassen.setdefault(r["name"], []).append(np.asarray([p[:2] for p in r["pts"]], np.float32))
    punkte = np.array([p for r in ringe for p in r], float)
    zu = np.repeat(np.arange(len(ringe)), [len(r) for r in ringe])
    flaechen = shapely.polygons(shapely.linearrings(punkte, indices=zu))
    schlecht = ~shapely.is_valid(flaechen)
    flaechen[schlecht] = shapely.make_valid(flaechen[schlecht])
    ringe = shapely.to_wkb(flaechen)
    pickle.dump({"feld": FELD, "teile": teile, "ringe": ringe, "strassen": strassen}, open(out / "teile.pkl", "wb"), 4)
    print(len(teile), "Teile,", len({t[2] for t in teile}), "Häuser,", len(strassen), "Straßennamen", round(time.process_time(), 1), "s")


if __name__ == "__main__":
    main()
