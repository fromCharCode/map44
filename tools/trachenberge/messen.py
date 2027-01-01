"""Traufe, Mansardknick und Dachfarbe der Wohnhäuser in Trachenberge aus dem DOM1 -> tools/trachenberge/messwerte.json

  messen.py <Kartenordner tiles> <Ordner mit DOM1-Kacheln dom1_33*.tif je Unterordner> <OSM-Auszug, out tags geom>

Das LoD2 setzt die Traufe vieler Mansardhäuser an die Oberkante der Schräge und lässt bei einigen das Dach ganz weg (Rehefelder Straße 23). Hier wird
je Haus an allen freien Wänden das Höhenprofil quer zur Wand gelesen: E = Traufe, K = Knick, t = Rücksprung des Knicks.
Zuordnung: Umriss und Hausnummer aus OpenStreetMap, größte Überdeckung mit einem Umriss des LoD2.
Quellen: DOM1 und LoD2 © GeoSN, Datenlizenz Deutschland Namensnennung 2.0. Hausnummern © OpenStreetMap-Mitwirkende, ODbL 1.0.
"""
import collections
import glob
import json
import math
import os
import sys

import numpy as np
from PIL import Image
from shapely.geometry import Point, Polygon
from shapely.strtree import STRtree

HIER = os.path.dirname(os.path.abspath(__file__))
KACHELN = ("408_5658", "408_5660", "410_5658", "410_5660")
Image.MAX_IMAGE_PIXELS = None


def utm(lat, lon):
    a, f, k0 = 6378137.0, 1 / 298.257222101, 0.9996
    n = f / (2 - f)
    A = a / (1 + n) * (1 + n * n / 4 + n ** 4 / 64)
    al = [n / 2 - 2 * n * n / 3 + 5 * n ** 3 / 16, 13 * n * n / 48 - 3 * n ** 3 / 5, 61 * n ** 3 / 240]
    p, l = math.radians(lat), math.radians(lon - 15.0)
    s = 2 * math.sqrt(n) / (1 + n)
    t = math.sinh(math.atanh(math.sin(p)) - s * math.atanh(s * math.sin(p)))
    x, y = math.atan2(t, math.cos(l)), math.atanh(math.sin(l) / math.sqrt(1 + t * t))
    return (500000 + k0 * A * (y + sum(al[j] * math.cos(2 * (j + 1) * x) * math.sinh(2 * (j + 1) * y) for j in range(3))) - 411000.0,
            5656200.0 - k0 * A * (x + sum(al[j] * math.sin(2 * (j + 1) * x) * math.cosh(2 * (j + 1) * y) for j in range(3))))


class Dom:
    def __init__(self, ordner):
        self.k = {}
        for k in KACHELN:
            f = glob.glob(os.path.join(ordner, k, "*.tif"))
            if f:
                self.k[k] = np.array(Image.open(f[0]), dtype=np.float32) - 112.77

    def h(self, x, z):
        e, n = math.floor((x + 411000) / 2000) * 2, math.floor((5656200 - z) / 2000) * 2
        d = self.k.get(f"{e}_{n}")
        if d is None:
            return None
        u, v = x - (e * 1000 - 411000) - 0.5, z - (5656200 - (n + 2) * 1000) - 0.5
        i, j = min(max(round(u), 0), 1999), min(max(round(v), 0), 1999)
        return float(d[j, i])


def profil(dom, p, q, innen, ref):
    """Höhen über ref quer zur Wand p-q: je Abstand das untere Drittel, damit Gauben nicht mitzählen"""
    L = math.dist(p, q)
    aus = collections.defaultdict(list)
    for m in np.arange(1.2, L - 1.1, 0.7):
        x, z = p[0] + (q[0] - p[0]) * m / L, p[1] + (q[1] - p[1]) * m / L
        for t in np.arange(0.25, 6.01, 0.25):
            w = dom.h(x + innen[0] * t, z + innen[1] * t)
            if w is not None:
                aus[t].append(w - ref)
    return {t: float(np.percentile(v, 35)) for t, v in aus.items() if len(v) > 2}


def knick(pr):
    """Zwei Geraden: E bei t=0, steil bis (t1, K), dann flacher. Kleinste Summe der Beträge"""
    ts = np.array([t for t in sorted(pr) if t >= 0.75])
    hs = np.array([pr[t] for t in ts])
    if len(ts) < 10:
        return None
    best = None
    for t1 in np.arange(0.5, 3.6, 0.25):
        for K in np.arange(hs.min() - 0.5, hs.max() + 0.6, 0.25):
            fern = ts > t1 + 0.4
            if fern.sum() < 4:
                continue
            s2 = max(float(np.median((hs[fern] - K) / (ts[fern] - t1))), 0.0)
            for s1 in (1.0, 1.4, 1.8, 2.3, 2.8, 3.5):
                if s1 < s2:
                    continue
                g = np.where(ts < t1, K - (t1 - ts) * s1, K + (ts - t1) * s2)
                f = float(np.abs(g - hs).mean()) + 0.01 * s1
                if best is None or f < best[0]:
                    best = (f, t1, K, s1, s2)
    f, t1, K, s1, s2 = best
    return dict(E=round(K - t1 * s1, 2), K=round(K, 2), t=round(t1, 2), s2=round(s2, 2), fehler=round(f, 2))


def main():
    tiles, domordner, osm = sys.argv[1:4]
    dom = Dom(domordner)
    teile = []
    for k in KACHELN:
        with open(os.path.join(tiles, k, "city.json"), encoding="utf-8") as f:
            for b in json.load(f)["buildings"]:
                if not b.get("stacked") and not b.get("elev") and len(b["rings"][0]) > 2:
                    b["_k"] = k
                    teile.append(b)
    fl = [Polygon(b["rings"][0]).buffer(0) for b in teile]
    baum = STRtree(fl)
    aus = {}
    with open(osm, encoding="utf-8") as f:
        E = json.load(f)["elements"]
    for w in E:
        if "addr:street" not in w.get("tags", {}):
            continue
        g = w.get("geometry") or next((m["geometry"] for m in w.get("members", []) if m.get("role") == "outer" and "geometry" in m), [])
        if len(g) < 4:
            continue
        P = Polygon([utm(q["lat"], q["lon"]) for q in g]).buffer(0)
        t = w["tags"]
        adr = t["addr:street"] + " " + t.get("addr:housenumber", "")
        for i in baum.query(P):
            b, a = teile[i], fl[i]
            if a.area < 30 or a.intersection(P).area < 0.5 * a.area:
                continue
            r = [tuple(q) for q in b["rings"][0]]
            sg = 1 if Polygon(r).exterior.is_ccw else -1
            waende = []
            for p, q in zip(r, r[1:] + r[:1]):
                L = math.dist(p, q)
                if L < 3.6:
                    continue
                n = (-(q[1] - p[1]) / L * sg, (q[0] - p[0]) / L * sg)
                m = Point((p[0] + q[0]) / 2 - n[0] * 0.5, (p[1] + q[1]) / 2 - n[1] * 0.5)
                if any(j != i and fl[j].distance(m) < 0.3 and teile[j]["eave"] > 4 for j in baum.query(m.buffer(1))):
                    continue
                k = knick(profil(dom, p, q, n, b["ref"]))
                if k:
                    waende.append(dict(k, az=round(math.degrees(math.atan2(-n[0], n[1]))) % 360, L=round(L, 1)))
            aus[b["id"]] = dict(adr=adr, gid=b["gid"], kachel=b["_k"], pos=b["pos"], flaeche=round(a.area), eave=b["eave"], ref=b["ref"], first=round(max(b["roof"][1::3]) if b.get("roof") else b["eave"], 2),
                                art=b["kind"], stil=b["style"], era=b["era"], wand=b["wall"], dachfarbe=b["roof_col"], osm={x: t[x] for x in t if x.startswith(("building", "roof", "start"))}, waende=waende)
    with open(os.path.join(HIER, "messwerte.json"), "w", encoding="utf-8") as f:
        json.dump(aus, f, ensure_ascii=False, separators=(",", ":"))
    print("Häuser", len({a["gid"] for a in aus.values()}), "Teile", len(aus), collections.Counter(a["adr"].rsplit(" ", 1)[0] for a in aus.values()))


if __name__ == "__main__":
    main()
