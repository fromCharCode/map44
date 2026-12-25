#!/usr/bin/env python3
"""Mansarddächer in Löbtau Süd, die die Karte als glatte Wand führt.

  python3 mansarden.py <Kartenordner tiles> <lod2_heights-Ordner> <osm.json> <DOM1-Paket 408_5654>

Das LoD2 setzt die Traufe der Löbtauer Würfelhäuser an die Oberkante der Mansarde. Als Mansarde gilt ein Haus, wenn drei Angaben zusammenpassen:
 1. OpenStreetMap führt ein Mansarddach (roof:shape mansard, quadruple_saltbox oder gambrel) und die Zahl der Vollgeschosse,
 2. auf ein Vollgeschoss kämen sonst mehr als 3,95 m,
 3. das Oberflächenmodell liegt 0,3 m hinter der Außenwand höchstens 0,1 m über der Traufe des LoD2. An 14 Häusern mit Foto geeicht: mit Mansarde
    im Mittel 0,7 m darunter, ohne Mansarde 0,3 m darüber.
Höhe der Schräge: Traufe minus Sockel (0,9 m) minus 3,25 m je Vollgeschoss, 2,4 bis 3,4 m. ANNAHME: Rücksprung 0,9 m, Gauben an jeder zweiten Achse.
Schreibt mansarden.json: Teilkennung -> [Vollgeschosse, Höhe der Schräge]. aussehen.py übernimmt die Werte, Fotos gehen vor.
"""
import json
import math
import os
import sys
import zlib

import numpy as np
from shapely.geometry import Point, Polygon
from shapely.strtree import STRtree

FORM = ("mansard", "quadruple_saltbox", "gambrel")
FREMD = ("D6iE", "HhAJ", "I1tz", "CALR", "CFX8", "G4oi", "HF8j")     # gehören zu loebtau_nord.gd


def hoehen(pfad):
    with open(pfad, "rb") as f:
        z = np.frombuffer(zlib.decompress(f.read()), "<i2").reshape(2000, 2000)
    return np.cumsum(z.astype(np.int64), axis=1) * 0.1 - 112.77


def main():
    tiles, heights, osm, dom = sys.argv[1:5]
    gitter = hoehen(dom)

    def h(x, z):
        u, v = x + 3000 - 0.5, z - 200 - 0.5
        i, j = math.floor(u), math.floor(v)
        a, b = u - i, v - j
        if not (0 <= i < 1999 and 0 <= j < 1999):
            return None
        return gitter[j, i] * (1 - a) * (1 - b) + gitter[j, i + 1] * a * (1 - b) + gitter[j + 1, i] * (1 - a) * b + gitter[j + 1, i + 1] * a * b

    with open(os.path.join(tiles, "408_5654", "city.json"), encoding="utf-8") as f:
        teile = [b for b in json.load(f)["buildings"] if not b["stacked"] and not b["elev"] and -2420 < b["pos"][0] < -1640 and b["eave"] > 9]
    with open(os.path.join(heights, "408_5654.json"), encoding="utf-8") as f:
        err = json.load(f)
    with open(osm, encoding="utf-8") as f:
        wege = [(Polygon(w["p"]).buffer(0), w["t"]) for w in json.load(f)["wege"] if len(w["p"]) > 3 and "building" in w["t"]]
    baum = STRtree([w for w, _ in wege])
    flaeche = [Polygon(b["rings"][0]).buffer(0) for b in teile]
    haeuser = STRtree(flaeche)
    aus = {}
    for b, a in zip(teile, flaeche):
        if a.area < 70 or b["gid"][-4:] in FREMD or b["style"] in (4, 5):
            continue
        k = max(baum.query(a), key=lambda i: wege[i][0].intersection(a).area, default=None)
        if k is None or wege[k][0].intersection(a).area < 0.4 * a.area:
            continue
        t = wege[k][1]
        if t.get("roof:shape") not in FORM or not str(t.get("building:levels", "")).isdigit():
            continue
        voll = int(t["building:levels"])
        traufe = b["eave"] - err.get(b["id"].replace("DESNAT", "", 1), 0) * 0.01
        if voll < 2 or traufe / voll <= 3.95 or traufe / voll > 5.1:
            continue
        ring = b["rings"][0]
        s = 1 if Polygon(ring).exterior.is_ccw else -1
        dif = []
        for p, q in zip(ring, ring[1:] + ring[:1]):
            lang = math.dist(p, q)
            if lang < 4:
                continue
            nx, nz = -(q[1] - p[1]) / lang * s, (q[0] - p[0]) / lang * s
            for m in range(2, int(lang) - 1):
                x, z = p[0] + (q[0] - p[0]) * m / lang, p[1] + (q[1] - p[1]) * m / lang
                aussen = Point(x - nx, z - nz)
                if any(flaeche[i] is not a and flaeche[i].distance(aussen) < 0.3 for i in haeuser.query(aussen.buffer(1))):
                    continue                                             # Brandwand
                w = h(x + nx * 0.3, z + nz * 0.3)
                if w is not None:
                    dif.append(w - b["ref"] - traufe)
        if len(dif) > 5 and float(np.median(dif)) <= 0.1:
            aus[b["id"]] = [voll, round(min(max(traufe - 0.9 - 3.25 * voll, 2.4), 3.4), 1)]
    ziel = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mansarden.json")
    with open(ziel, "w", encoding="utf-8") as f:
        json.dump(aus, f, separators=(",", ":"))
        f.write("\n")
    print("Mansarden:", len(aus), "davon Schräge", {r: sum(v[1] == r for v in aus.values()) for r in sorted({v[1] for v in aus.values()})})


main()
