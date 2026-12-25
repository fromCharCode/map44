#!/usr/bin/env python3
"""Häuser in Löbtau Süd, deren Wand die Karte ohne Fenster über das Hauptgesims hinauszieht.

  python3 traufen.py <Kartenordner tiles> <lod2_heights-Ordner> <DOM1-Paket 408_5654>

Das LoD2 führt die Traufe solcher Häuser bis zu 3 m unter dem Anschluss des Dachs und schließt die Lücke mit einem senkrechten Füllstreifen, den das Spiel
als blinde Wand über dem Gesims zeichnet. Aufgenommen wird ein Haus, wenn der Streifen an mindestens 60 Prozent der freien Außenwände 0,55 bis 3,2 m hoch ist
und das Oberflächenmodell 0,5 m hinter der Wand mindestens 70 Prozent dieser Höhe erreicht, das Dach dort also wirklich so hoch beginnt.
Schreibt traufen.json: Teilkennung -> Höhe des Streifens in m. aussehen.py reicht die Werte weiter, scripts/loebtau_sued.gd hebt die Traufe.
Quelle: © GeoSN, LoD2 und DOM1 (30.11.2024), Datenlizenz Deutschland Namensnennung 2.0.
"""
import json
import math
import os
import sys
import zlib

import numpy as np
from shapely.geometry import Point, Polygon


def main():
    tiles, heights, dom = sys.argv[1:4]
    with open(dom, "rb") as f:
        z = np.cumsum(np.frombuffer(zlib.decompress(f.read()), "<i2").reshape(2000, 2000).astype(np.int64), axis=1) * 0.1 - 112.77

    def h(x, q):
        return float(z[min(max(int(math.floor(q - 200)), 0), 1999), min(max(int(math.floor(x + 3000)), 0), 1999)])

    with open(os.path.join(tiles, "408_5654", "city.json"), encoding="utf-8") as f:
        teile = json.load(f)["buildings"]
    with open(os.path.join(heights, "408_5654.json"), encoding="utf-8") as f:
        err = json.load(f)
    aus = {}
    for b in teile:
        if b["stacked"] or b["elev"] or not b.get("roof") or not b.get("gables") or b["eave"] < 6 or not (-2420 < b["pos"][0] < -1640 and b["pos"][1] > 560):
            continue
        ring = np.array(b["rings"][0])
        g = Polygon(ring).buffer(0)
        if g.area < 90:
            continue
        e = err.get(b["id"].replace("DESNAT", "", 1), 0) * 0.01
        traufe = b["ref"] + b["eave"] - (0.0 if b["eave"] - e < 2.2 else e)       # vermessene Höhe über Null
        dreieck = np.array(b["gables"]).reshape(-1, 11)[:, 2:].reshape(-1, 3, 3)
        mitte = dreieck.mean(1)
        frei = belegt = 0.0
        streifen, rand = [], []
        for a, c in zip(ring, np.roll(ring, -1, 0)):
            lang = float(np.hypot(*(c - a)))
            if lang < 2.5:
                continue
            t = (c - a) / lang
            n = np.array([-t[1], t[0]])
            if not g.contains(Point(*((a + c) / 2 + n * 0.3))):
                n = -n
            orte = [a + t * s for s in np.arange(1.0, lang - 0.9, 1.0)]
            offen = [p for p in orte if h(*(p - n * 1.6)) < traufe - 3.0]
            if len(offen) < 0.5 * len(orte):
                continue                                                         # Nachbarhaus schließt an
            frei += lang
            rel = mitte[:, [0, 2]] - a
            an = (np.abs(rel @ n) < 0.12) & (rel @ t > -0.1) & (rel @ t < lang + 0.1)
            hoch = float(dreieck[an][:, :, 1].max() - b["eave"]) if an.any() else 0.0
            if 0.55 <= hoch <= 3.2:
                belegt += lang
                streifen.append((hoch, lang))
            rand.append(float(np.median([h(*(p + n * 0.5)) for p in offen])) - traufe)
        if frei < 10 or belegt < 0.6 * frei:
            continue
        streifen.sort()
        summe = np.cumsum([w for _, w in streifen])
        m = streifen[int(np.searchsorted(summe, summe[-1] / 2))][0]                # nach Wandlänge gewichteter Median
        if float(np.median(rand)) >= 0.7 * m:
            aus[b["id"]] = round(m, 2)
    ziel = os.path.join(os.path.dirname(os.path.abspath(__file__)), "traufen.json")
    with open(ziel, "w", encoding="utf-8") as f:
        json.dump(aus, f, separators=(",", ":"))
        f.write("\n")
    print("Traufen gehoben:", len(aus), "Streifen im Mittel", round(float(np.mean(list(aus.values()))), 2), "höchstens", max(aus.values()))
    for b in teile:
        if b["id"] in aus:
            print("  ", b["id"], b["hn"], [round(v) for v in b["pos"]], "Traufe", b["eave"], "Streifen", aus[b["id"]])


main()
