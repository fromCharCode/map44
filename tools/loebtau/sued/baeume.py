"""Löbtau Süd: Straßen- und Parkbäume, die OpenStreetMap einzeln führt und die in der Karte fehlen, für scripts/loebtau_sued.gd.

  baeume.py <osm.json> <karte/tiles> <dom54.npy> <ausgabeordner>

Die Bäume der Karte stammen aus dem Oberflächenmodell. Junge oder im Winter kahle Bäume sind dort kaum zu sehen und fehlen deshalb. Ergebnis
baeume_408_5654.json: "baeume" im Format der Karte [x, z, Geländehöhe, Höhe, Art (0 Laub, 1 Nadel), Kronenradius].
ANNAHME: Wo das DOM1 am Ort des Baums nichts zeigt, 4,5 m Höhe (Jungbaum). Nadelbaum am Volksbadgarten nach dem Luftbild 2021.
Quellen: © OpenStreetMap-Mitwirkende, ODbL 1.0; © GeoSN, DOM1, dl-de/by-2-0.
"""
import json
import math
import os
import sys

import numpy as np
from shapely.geometry import Point, Polygon
from shapely.strtree import STRtree

BEREICH = (-2420, 330, -1640, 2198)
NADEL = [(-2245.1, 1246.6)]
HOCH = {(-2239.9, 1269.1): 6.5}                # im Bild von 2021 mit langem Schatten, im DOM1 nicht zu sehen
AUS = [(-2419.1, 768.0)]                       # derselbe Baum steht in der Karte 3,5 m daneben


def main():
    osm, tiles, dom, out = sys.argv[1:5]
    c = json.load(open(os.path.join(tiles, "408_5654", "city.json"), encoding="utf-8"))
    a = np.fromfile(os.path.join(tiles, "408_5654", "terrain.f32"), "<f4").reshape(2000, 2000)
    d = np.load(dom, mmap_mode="r")
    haus = [Polygon(b["rings"][0]).buffer(0) for b in c["buildings"] if len(b["rings"][0]) > 2]
    baum = STRtree(haus)
    da = [t[:2] for t in c["trees"]]
    neu = []
    for q in json.load(open(osm, encoding="utf-8"))["punkte"]:
        x, z = q["p"]
        if q["t"].get("natural") != "tree" or not (BEREICH[0] < x < BEREICH[2] and BEREICH[1] < z < BEREICH[3]):
            continue
        if min(math.dist(t, (x, z)) for t in da) < 3.5 or any(math.dist(q2, (x, z)) < 1.0 for q2 in AUS):
            continue
        p = Point(x, z)
        if any(haus[i].distance(p) < 1.0 for i in baum.query(p.buffer(1.0))):
            print("steht im Haus", round(x, 1), round(z, 1))
            continue
        i, j = int(x + 3000), int(z - 200)
        h = 0.0
        for dj in range(-1, 2):
            for di in range(-1, 2):
                w = Point(i + di - 2999.5, j + dj + 200.5)
                frei = all(haus[k].distance(w) > 0.8 for k in baum.query(w.buffer(0.8)))
                fremd = min(math.dist(t, (w.x, w.y)) for t in da) < 3.0      # Krone des Nachbarbaums
                if frei and not fremd and 0 <= i + di < 2000 and 0 <= j + dj < 2000:
                    h = max(h, float(d[j + dj, i + di] - a[j + dj, i + di]))
        fest = [v for k, v in HOCH.items() if math.dist(k, (x, z)) < 1.0]
        h = fest[0] if fest else h if h > 2.5 else 4.5
        nadel = any(math.dist(k, (x, z)) < 1.0 for k in NADEL)
        neu.append([round(x, 2), round(z, 2), round(float(a[j, i]), 2), round(h, 1), int(nadel), round(min(max(h * (0.28 if nadel else 0.33), 1.2), 4.5), 1)])
    json.dump({"baeume": neu}, open(os.path.join(out, "baeume_408_5654.json"), "w", encoding="utf-8"), separators=(",", ":"))
    print(len(neu), "Bäume", neu)


if __name__ == "__main__":
    main()
