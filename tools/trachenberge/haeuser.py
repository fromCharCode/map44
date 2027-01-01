"""Eigene Modelle für einzelne Häuser in Trachenberge -> godot/assets/models/trachenberge/haus_<Name>.glb und modelle.json

  haeuser.py <karte/tiles> [Name ...]

Grundriss: LoD2, Höhen: DOM1 (GeoSN, dl-de/by-2-0). Was belegt ist und was angenommen, steht im Skript des jeweiligen Hauses. Fotos und Luftbilder wurden nur angesehen, keine Bilddaten übernommen.
"""
import json
import math
import os
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import grundlage  # noqa: E402,F401  setzt die Suchpfade
import lod2_parts as lp  # noqa: E402
import numpy as np  # noqa: E402
from haus import Haus  # noqa: E402
from lib import schreibe  # noqa: E402
from neubau import karte  # noqa: E402
from shapely.geometry import Polygon  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import betriebshof  # noqa: E402
import doebelner76  # noqa: E402
import hubertus34  # noqa: E402
import rehefelder23  # noqa: E402
import rehefelder30  # noqa: E402
import stjosef  # noqa: E402

ZIEL = os.path.normpath(os.path.join(HIER, "..", "..", "godot", "assets", "models", "trachenberge"))
HAEUSER = {"Rehefelder23": (rehefelder23.GIDS, rehefelder23.KACHEL, rehefelder23.rehefelder23), "Rehefelder30": (rehefelder30.GIDS, rehefelder30.KACHEL, rehefelder30.rehefelder30),
           "Betriebshof": (["BYGk"], betriebshof.KACHEL, betriebshof.betriebshof), "Hubertusstrasse34": (hubertus34.GIDS, hubertus34.KACHEL, hubertus34.hubertus34),
           "Doebelner76": (doebelner76.GIDS, doebelner76.KACHEL, doebelner76.doebelner76)}
TUERME = {"StJosef": ("410_5658", "F3DY", stjosef.bauen)}          # ergänzt die Karte, ersetzt nichts: Kachel, Ende der Kennung des Hauses mit dem Hausfuß


def main():
    tiles, nur = sys.argv[1], sys.argv[2:]
    m = lp.Map(tiles)
    alle = {}
    os.makedirs(ZIEL, exist_ok=True)
    pfad = os.path.join(ZIEL, "modelle.json")
    verzeichnis = json.load(open(pfad)) if os.path.exists(pfad) else {}
    for name, (gids, kachel, fn) in HAEUSER.items():
        if nur and name not in nur:
            continue
        if kachel not in alle:
            alle[kachel] = karte(tiles, kachel)
        gids = sorted({b["gid"] for b in alle[kachel] if any(b["gid"].endswith(g) for g in gids)})
        teile = [b for b in alle[kachel] if b["gid"] in gids]
        h = Haus(teile, lambda x, z: m.ground(x, z), {})
        bb = h.umriss.buffer(4).bounds
        h.a = {"nachbarn": unary_union([Polygon(b["rings"][0]).buffer(0) for b in alle[kachel] if b["gid"] not in gids and b["eave"] > 7.0 and lp.cut(b["_bb"], bb)])}
        h.a.update(fn(h))
        h.traufe = h.a.get("traufe", h.traufe)
        netze = h.bauen()
        grundlage.fassade(netze, h.a.get("fassade", {}))
        ort = [float(h.ort[0]), round(h.ref, 3), float(h.ort[1])]
        print("   ", name, "Traufe %.2f" % h.traufe, "Fronten", [(np.round(p, 1).tolist(), np.round(q, 1).tolist(), round(math.dist(p, q), 1)) for p, q, _ in h.fronten])
        schreibe(os.path.join(ZIEL, f"haus_{name}.glb"), netze, {"ort": ort, "gids": gids, "kachel": kachel})
        verzeichnis.setdefault(kachel, [])[:] = [q for q in verzeichnis.get(kachel, []) if q["datei"] != f"haus_{name}"] + [{"datei": f"haus_{name}", "ort": ort, "weg": gids}]
    for name, (kachel, gid, fn) in TUERME.items():
        if nur and name not in nur:
            continue
        ref = next(b["ref"] for b in karte(tiles, kachel) if b["gid"].endswith(gid))
        netze, koerper, o = fn(ref, lambda x, z: m.ground(x, z))
        ort = [float(o[0]), round(ref, 3), float(o[1])]
        schreibe(os.path.join(ZIEL, f"haus_{name}.glb"), {"haus_nah": netze[0], "haus_mittel": netze[1], "haus_fern": netze[2], "haus_kollision": koerper}, {"ort": ort, "gids": [], "kachel": kachel})
        verzeichnis.setdefault(kachel, [])[:] = [q for q in verzeichnis.get(kachel, []) if q["datei"] != f"haus_{name}"] + [{"datei": f"haus_{name}", "ort": ort, "weg": []}]
    with open(pfad, "w") as f:
        json.dump({k: sorted(l, key=lambda q: q["datei"]) for k, l in sorted(verzeichnis.items())}, f, indent=1)


if __name__ == "__main__":
    main()
