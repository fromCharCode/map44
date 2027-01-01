"""Gartensparten an der Hans-Sachs-Straße und Maxim-Gorki-Straße: vermessene Lauben, wirkliche Wege, Parzellen, Hecken und Obstbäume.

  garten.py <dom1.npy> <kachelordner 410_5660> <osm.json> <lauben.json> <ausgabe.json> [plan.png]

Bisher legte tools/allotments.py ein Raster über die OSM-Fläche, dessen Zäune quer über die wirklichen Gartenwege liefen. Hier geht alles von
den Wegen aus OpenStreetMap aus. Belegt sind: Umrisse und Wege (OSM), Lage, Größe, Höhe und Dachfarbe der Lauben (lauben.py), Hecken an den
Wegen und zwischen den Gärten (DOM1, 0,6 bis 2 m hohe Streifen), Bäume (DOM1) und Schwimmbecken (Farbe im Luftbild).
Angenommen sind: Grenzen ohne Hecke, Wandfarben, Beete, Pforten, Regentonnen und Sitzplätze. Die Parzellen sind 8 bis 17 m breit, eine Grenze
läuft nie durch eine Laube.

Ausgabe (gelesen von scripts/gorki.gd, gezeichnet von scripts/allotments.gd):
  flaechen [[x, z, x, z, …]]     innerhalb davon ersetzt die Datei city["allotments"] und die Bäume mit dem Kennzeichen "allot"
  weg      [Kennung]             Kleinbauten der Karte, die hier als Laube stehen
  huts     [x, z, y, Drehung, Breite, Tiefe, Wandhöhe, Wandfarbe, Dachfarbe, Dachform, Dachton, quer, Dachanstieg]
  lanes [[[x, z, halbe Breite, Belag], …]]   nur Wege, die der Karte fehlen
  hedges, beds, glass wie tools/allotments.py; gates [x, z, Richtung, Bogen, Art, Höhe]; beds mit Einfassung als 7. Wert; glass auch mit Breite und Länge; dinge [Art, x, z, Drehung, Maß a, Maß b, Ton]; trees wie city["trees"]
"""
import json
import math
import random
import sys

import numpy as np
from PIL import Image, ImageDraw

from lauben import ANLAGEN, BASIS, PPM, X0, Z0, innen, lin, luftbild

HAUS_BLEIBT = 130.0                   # m², größere Bauten sind Vereinsheime und bleiben Häuser der Karte
WEGE_AUS = {929162912, 937015869, 937019371, 256115672, 132702908, 132702906, 132702907, 256116808, 256116809, 256116810}      # Gehwege der Umgebung
BREITE = {"service": 1.9, "track": 1.6, "footway": 1.0, "path": 0.9}                      # halbe Breite in m
F = 2                                 # Raster der Belegung, Felder je Meter


# Von Hand am Luftbild 2026 abgelesen, nur in der Hauptanlage „Es geht weiter“ (ABGELESEN). Die Erkennung im Bild fand fast nur Autos und Schatten
ABGELESEN = (-220, -4700, 40, -4480)
TRAMPOLIN = [(-70.5, -4657.0, 1.7), (-66.7, -4676.8, 1.8), (-16.3, -4644.7, 1.8), (-90.7, -4597.5, 1.9), (-212.1, -4598.6, 1.4), (-52.4, -4486.9, 1.7), (-22.2, -4503.5, 1.7),
             (-42.0, -4524.5, 2.0), (31.5, -4488.2, 1.5), (-2.5, -4489.0, 1.4)]
BECKEN = [(-105.6, -4604.2, 1.8, "3f7a3c"), (-98.0, -4518.2, 1.3, "3a6f7c"), (-81.6, -4540.5, 1.6, "4c8a78"), (-88.7, -4525.7, 1.7, "3d7050"), (-94.5, -4501.5, 1.6, "4f7a5c"),
          (-15.3, -4550.0, 1.5, "2f62a8"), (7.0, -4585.5, 2.3, "2b5596"), (-25.0, -4578.5, 1.3, "5b8fb5")]
FEUERSTELLE = [(-84.0, -4616.2, 1.1), (-55.4, -4647.5, 0.8), (-174.0, -4552.5, 0.8)]
# Gewächshäuser: helle Rippen auf dunklem Grund. [x, z, Breite, Länge]
GEWAECHSHAUS = [(-39.0, -4609.5, 2.4, 3.4), (-36.5, -4593.2, 2.0, 3.6), (-53.6, -4653.0, 3.0, 3.4), (-36.5, -4647.0, 2.4, 3.2), (-162.5, -4523.7, 3.2, 4.4), (-146.6, -4530.5, 3.2, 4.8),
                (-138.3, -4541.5, 2.4, 4.4), (-73.0, -4562.7, 2.4, 3.0), (-51.8, -4507.0, 2.4, 3.4), (-64.5, -4575.5, 2.4, 3.8), (-20.5, -4572.5, 2.0, 2.5), (-13.5, -4532.8, 2.0, 2.5),
                (-30.5, -4482.6, 2.0, 3.0), (-34.8, -4576.5, 2.4, 3.0), (-155.3, -4639.0, 2.0, 4.0), (-33.0, -4678.0, 3.2, 4.8)]
# Hier liegen keine Parzellen: die Festwiese nördlich des Vereinsheims und verwildertes Land im Norden
FESTWIESE = [(-62.1, -4549.3), (-46.4, -4545.0), (-47.1, -4530.0), (-55.0, -4528.5), (-67.5, -4531.8)]
BRACHE = [(-139, -4702), (-116, -4702), (-116, -4684), (-122, -4660), (-127, -4649), (-121, -4644), (-152, -4628), (-153, -4636), (-149, -4648), (-138, -4660), (-137, -4680)]


def srgb(c):
    c = np.clip(np.asarray(c, float), 0, 1)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)


def rect(x, z, w, b, l, puffer=0.0):
    c, s = math.cos(w), math.sin(w)
    b, l = b / 2 + puffer, l / 2 + puffer
    return [(x + u * c - v * s, z + u * s + v * c) for u, v in ((-b, -l), (b, -l), (b, l), (-b, l))]


class Lage:
    """Belegung des Gebiets in halben Metern"""

    def __init__(self, x0, z0, x1, z1):
        self.x0, self.z0 = x0, z0
        self.im = Image.new("L", ((x1 - x0) * F, (z1 - z0) * F), 0)
        self.d = ImageDraw.Draw(self.im)

    def p(self, q):
        return ((q[0] - self.x0) * F, (q[1] - self.z0) * F)

    def flaeche(self, pts, wert=1):
        self.d.polygon([self.p(q) for q in pts], fill=wert)

    def linie(self, a, b, breite, wert=1):
        self.d.line([self.p(a), self.p(b)], fill=wert, width=max(1, round(breite * F)))

    def feld(self):
        return np.asarray(self.im)

    def frei(self, pts):
        xs = [self.p(q) for q in pts]
        a, b = max(0, int(min(q[0] for q in xs))), int(max(q[0] for q in xs)) + 1
        c, d = max(0, int(min(q[1] for q in xs))), int(max(q[1] for q in xs)) + 1
        t = Image.new("L", (b - a + 1, d - c + 1), 0)
        ImageDraw.Draw(t).polygon([(q[0] - a, q[1] - c) for q in xs], fill=1)
        f = np.asarray(self.im.crop((a, c, b + 1, d + 1)))
        return not (f[np.asarray(t) > 0] > 0).any()


def lauben_frei(lauben, x, z, r):
    return all(math.hypot(x - q["x"], z - q["z"]) > r + 0.4 * min(q["b"], q["l"]) for q in lauben)


def steckt(x, z, q, b, l, w, puffer=0.0):
    """Liegt der Punkt in dem gedrehten Rechteck um q?"""
    c, s = math.cos(w), math.sin(w)
    dx, dz = x - q[0], z - q[1]
    return abs(dx * c + dz * s) < b / 2 + puffer and abs(-dx * s + dz * c) < l / 2 + puffer


def naechster(p, a, b):
    dx, dz = b[0] - a[0], b[1] - a[1]
    t = max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dz) / max(dx * dx + dz * dz, 1e-9)))
    q = (a[0] + t * dx, a[1] + t * dz)
    return math.dist(p, q), q


def main():
    dom, kachel, osmf, laubenf, aus = sys.argv[1:6]
    ter = np.fromfile(kachel + "/terrain.f32", "<f4").reshape(2000, 2000)
    nd = np.load(dom) - BASIS - ter
    city = json.load(open(kachel + "/city.json"))
    osm = [e for e in json.load(open(osmf)) if "pts" in e]
    rnd = random.Random(410)

    def h(x, z):
        return float(nd[min(max(int(z - Z0), 0), 1999), min(max(int(x - X0), 0), 1999)])

    def boden(x, z):
        return round(float(ter[min(max(int(z - Z0), 0), 1999), min(max(int(x - X0), 0), 1999)]), 2)

    poly = {e["id"]: [tuple(p) for p in e["pts"][:-1]] for e in osm if e["id"] in ANLAGEN}
    alle = [q for p in poly.values() for q in p]
    x0, x1 = math.floor(min(q[0] for q in alle)) - 6, math.ceil(max(q[0] for q in alle)) + 6
    z0, z1 = math.floor(min(q[1] for q in alle)) - 6, math.ceil(max(q[1] for q in alle)) + 6

    garten = Lage(x0, z0, x1, z1)                       # Gartenland
    for p in poly.values():
        garten.flaeche(p)
    g = garten.feld() > 0

    def drin(x, z):
        i, j = int((x - x0) * F), int((z - z0) * F)
        return 0 <= j < g.shape[0] and 0 <= i < g.shape[1] and bool(g[j, i])

    # --- Wege
    voll = Lage(x0, z0, x1, z1)                          # alles, worauf kein Beet liegen darf
    wegraster = Lage(x0, z0, x1, z1)
    wege = []
    for e in osm:
        art = e.get("tags", {}).get("highway")
        if art is None:
            continue
        b = BREITE.get(art, 4.0)
        if e["id"] == 25337387:
            b = 1.6                                      # Zufahrt zum Vereinsheim
        pts = [tuple(q) for q in e["pts"]]
        for a, c in zip(pts, pts[1:]):
            wegraster.linie(a, c, 2 * b + 0.3)
            voll.linie(a, c, 2 * b + 1.0)
        if art in BREITE and e["id"] not in WEGE_AUS and e["id"] not in (25119080,):
            n = max(2, int(sum(math.dist(a, c) for a, c in zip(pts, pts[1:]))))
            wege.append((e["id"], b, pts, n))
    for e in city["roads"]:
        for a, c in zip(e["pts"], e["pts"][1:]):
            wegraster.linie(a[:2], c[:2], float(e["width"]) + 0.4)
            voll.linie(a[:2], c[:2], float(e["width"]) + 1.0)
    wr = wegraster.feld() > 0
    # Belag der Gartenwege: Wo OpenStreetMap keinen nennt, malt die Bodenkarte Kleinpflaster. Im Luftbild 2026 ist die Zufahrt zum Vereinsheim bis
    # zum Vorplatz asphaltiert und danach heller Kies, die Wege zwischen den Parzellen sind dunkle Erde. [x, z, halbe Breite, Belag] je Punkt
    ohne = {e["id"] for e in osm if "highway" in e["tags"] and "surface" not in e["tags"]}
    lanes = []
    for wid, b, pts, _n in wege:
        if wid not in ohne or not any(drin(*q) for q in pts):
            continue
        teile = [(pts, "erde")] if wid != 25337387 else [(pts[:3], "asphalt"), (pts[2:], "kies")]
        for p, belag in teile:
            # nur innerhalb der Anlage: Davor liegen Gehweg und Fahrbahn mit ihrem eigenen Belag
            zug = []
            for a, c in zip(p, p[1:]):
                L = max(1, round(math.dist(a, c)))
                for k in range(L + 1):
                    q = (a[0] + (c[0] - a[0]) * k / L, a[1] + (c[1] - a[1]) * k / L)
                    if drin(*q):
                        if len(zug) > 1 and 0 < k and zug[-1][4] == (a, c) and zug[-2][4] == (a, c):
                            zug.pop()                    # Zwischenpunkte auf gerader Strecke braucht die Zeichnung nicht
                        zug.append([round(q[0], 2), round(q[1], 2), round(b + 0.25, 2), belag, (a, c)])
                    elif zug:
                        lanes.append(zug)
                        zug = []
            lanes.append(zug)
    lanes = [[q[:4] for q in z] for z in lanes if len(z) > 1 and math.dist(z[0][:2], z[-1][:2]) > 1.5]

    # --- Häuser und Lauben
    weg = []
    lod = []
    haus = Lage(x0, z0, x1, z1)
    for b in city["buildings"]:
        r = b["rings"][0]
        fl = abs(sum(a[0] * c[1] - c[0] * a[1] for a, c in zip(r, r[1:] + r[:1]))) / 2
        m = b["pos"]
        if drin(*m) and fl < HAUS_BLEIBT and float(b["eave"]) < 3.3 and b["gid"][-6:] not in ("00HnxU", "00Fws9", "00INzL"):
            weg.append(b["id"])
            if fl > 5:
                lod.append((r, fl))
        else:
            haus.flaeche([tuple(q) for q in r])
            voll.flaeche([tuple(q) for q in r])
    hr = haus.feld() > 0
    lauben = []

    def nah(x, z, r):
        return any(math.hypot(x - q["x"], z - q["z"]) < r + 0.35 * min(q["b"], q["l"]) for q in lauben)

    for q in sorted(json.load(open(laubenf)), key=lambda q: -q["f"] * q["b"] * q["l"]):
        i, j = int((q["x"] - x0) * F), int((q["z"] - z0) * F)
        if hr[j, i] or wr[j, i] or nah(q["x"], q["z"], 0.35 * min(q["b"], q["l"])):
            continue
        teile = [q]
        if q["b"] * q["l"] > 44:                       # zwei Lauben Wand an Wand, im Raster ein Bereich
            lang = "b" if q["b"] > q["l"] else "l"
            c, s = math.cos(q["w"]), math.sin(q["w"])
            teile = []
            for v in (-0.25, 0.25):
                t = dict(q)
                t[lang] = round(q[lang] / 2 - 0.2, 1)
                du, dv = (v * q["b"], 0) if lang == "b" else (0, v * q["l"])
                t["x"], t["z"] = q["x"] + du * c - dv * s, q["z"] + du * s + dv * c
                teile.append(t)
        for t in teile:
            if t["b"] > 2.0 and t["l"] > 1.7:
                lauben.append(t)
    gemessen = len(lauben)
    # Grundrisse aus LoD2 und OSM, wo das DOM1 keine ebene Fläche zeigt (Bäume darüber)
    osmh = [([tuple(p) for p in e["pts"][:-1]], 0) for e in osm if e.get("tags", {}).get("building") in ("allotment_house", "shed", "hut", "bungalow", "yes")]
    for r, _ in lod + osmh:
        fl = abs(sum(a[0] * c[1] - c[0] * a[1] for a, c in zip(r, r[1:] + r[:1]))) / 2
        cx, cz = sum(p[0] for p in r) / len(r), sum(p[1] for p in r) / len(r)
        if not drin(cx, cz) or fl > 70 or fl < 5 or nah(cx, cz, 1.6) or hr[int((cz - z0) * F), int((cx - x0) * F)]:
            continue
        k = max(range(len(r)), key=lambda i: math.dist(r[i], r[(i + 1) % len(r)]))
        w = math.atan2(r[(k + 1) % len(r)][1] - r[k][1], r[(k + 1) % len(r)][0] - r[k][0])
        us = [(p[0] - cx) * math.cos(w) + (p[1] - cz) * math.sin(w) for p in r]
        vs = [-(p[0] - cx) * math.sin(w) + (p[1] - cz) * math.cos(w) for p in r]
        hh = min(max(h(cx, cz), 2.2), 2.9)
        lauben.append({"x": cx, "z": cz, "w": w, "b": round(max(us) - min(us), 1), "l": round(max(vs) - min(vs), 1), "h": [hh - 0.2, hh, hh + 0.4], "form": rnd.choice([0, 1, 2]),
                       "first": 1, "steig": 0.0, "ton": None})
    # Gewächshäuser hält das DOM für kleine Lauben, im Luftbild sind sie an den Rippen zu erkennen
    vor = len(lauben)
    lauben = [q for q in lauben if q["b"] * q["l"] > 20 or not any(math.hypot(q["x"] - x, q["z"] - z) < 2.0 for x, z, _b, _l in GEWAECHSHAUS)]
    print("Gewächshäuser statt Lauben", vor - len(lauben))
    linien = [(b, a, c) for _i, b, pts, _n in wege for a, c in zip(pts, pts[1:])] + \
             [(float(e["width"]) / 2, a[:2], c[:2]) for e in city["roads"] for a, c in zip(e["pts"], e["pts"][1:])]
    huts = []
    for q in lauben:
        d, b, p = min(((lambda r: (r[0] - b, b, r[1]))(naechster((q["x"], q["z"]), a, c)) for b, a, c in linien), key=lambda t: t[0])
        ziel = math.atan2(p[1] - q["z"], p[0] - q["x"])
        best = max(range(4), key=lambda k: math.cos(q["w"] + k * math.pi / 2 - math.pi / 2 - ziel))
        rot = q["w"] + best * math.pi / 2                # Vorderseite −uz zum Weg
        br, ti = (q["b"], q["l"]) if best % 2 == 0 else (q["l"], q["b"])
        quer = 0
        if q["form"] == 0:
            laengs_v = q["first"] == 1                   # First längs der Messachse v
            quer = int(laengs_v != (best % 2 == 0))
        elif q["form"] == 1:
            hoch = q["w"] + q["steig"]
            quer = int(math.cos(hoch - (rot - math.pi / 2)) < -0.3)
        wh = min(max(q["h"][0] - 0.15 if q["form"] < 2 else q["h"][1] - 0.2, 1.9), 2.75)
        steig = min(max(q["h"][2] - q["h"][0], 0.35), 1.5)
        ton = ""
        if q["ton"]:
            c = lin(q["ton"]) * 0.62
            m = float(c.mean())
            c = np.clip(m + (c - m) * 1.25, 0.03, 0.42)
            ton = "".join("%02x" % int(round(v * 255)) for v in srgb(c))
        huts.append([round(q["x"], 2), round(q["z"], 2), boden(q["x"], q["z"]), round(rot, 4), round(br, 1), round(ti, 1), round(wh, 2), rnd.choice([0, 1, 1, 2, 2, 3, 4, 4, 5, 6, 7]),
                     rnd.randrange(5), q["form"], ton, quer, round(steig, 2)])
        voll.flaeche(rect(q["x"], q["z"], q["w"], q["b"], q["l"], 0.5))
    laubenr = Lage(x0, z0, x1, z1)
    for q in lauben:
        laubenr.flaeche(rect(q["x"], q["z"], q["w"], q["b"], q["l"], 0.2))
    lr = laubenr.feld() > 0

    # --- Schwimmbecken: kräftiges Blau oder Türkis im Luftbild, 3 bis 25 m²
    dinge, hedges, gates, beds, glass, trees = [], [], [], [], [], []
    from lauben import bereiche

    def abgelesen(x, z):
        return ABGELESEN[0] < x < ABGELESEN[2] and ABGELESEN[1] < z < ABGELESEN[3]

    quer_zum_weg = 0.35                                 # Richtung der Parzellen in der Hauptanlage
    for x, z, ra, ton in BECKEN:
        dinge.append(["becken", x, z, 0, ra, 0.9, ton])
        voll.flaeche(rect(x, z, 0, 2 * ra, 2 * ra, 0.3))
    for art, liste in (("trampolin", TRAMPOLIN), ("feuer", FEUERSTELLE)):
        for x, z, ra in liste:
            dinge.append([art, x, z, 0, ra, 0.8, ""])
            voll.flaeche(rect(x, z, 0, 2 * ra, 2 * ra, 0.3))
    for x, z, b, l in GEWAECHSHAUS:
        if lauben_frei(lauben, x, z, 1.4):
            glass.append([x, z, quer_zum_weg, b, l])
            voll.flaeche(rect(x, z, quer_zum_weg, b, l, 0.3))
    voll.flaeche(FESTWIESE)
    offen = Lage(x0, z0, x1, z1)
    offen.flaeche(FESTWIESE)
    offen.flaeche(BRACHE)
    oft = offen.feld() > 0

    for p in poly.values():
        a0, b0 = math.floor(min(q[0] for q in p)) - 2, math.floor(min(q[1] for q in p)) - 2
        a1, b1 = math.ceil(max(q[0] for q in p)) + 2, math.ceil(max(q[1] for q in p)) + 2
        bild = luftbild(aus.rsplit("/", 1)[0] if len(sys.argv) < 8 else sys.argv[7], a0, b0, a1, b1)
        k = bild[:bild.shape[0] // PPM * PPM, :bild.shape[1] // PPM * PPM].reshape(bild.shape[0] // PPM, PPM, bild.shape[1] // PPM, PPM, 3).mean((1, 3))
        gut = (np.maximum(k[..., 2], k[..., 1]) - k[..., 0] > 38)
        nr, n = bereiche(np.zeros(gut.shape), gut, 1.0)
        for i in range(1, n + 1):
            zz, xx = np.nonzero(nr == i)
            cx, cz = xx.mean() + 0.5 + a0, zz.mean() + 0.5 + b0
            r = math.sqrt(len(xx) / math.pi)
            if len(xx) < 4 or len(xx) > 26 or not drin(cx, cz) or max(np.ptp(xx), np.ptp(zz)) > 2.9 * r + 1 or h(cx, cz) > 1.7:
                continue
            c = lin(k[nr == i].mean(0)) * 0.7
            if not voll.frei(rect(cx, cz, 0, 1.4 * r, 1.4 * r)):
                continue
            dinge.append(["becken", round(cx, 1), round(cz, 1), 0, round(r, 1), 0.9, "".join("%02x" % int(v * 255) for v in srgb(np.clip(c, 0.02, 0.5)))])
            voll.flaeche(rect(cx, cz, 0, 2 * r, 2 * r, 0.3))

    # --- Bäume: Gipfel im DOM1, die nicht auf einer Laube liegen und noch nicht in der Karte stehen
    baeume = [(t[0], t[1]) for t in city["trees"] if not (len(t) > 7 and t[7] == "allot") and x0 < t[0] < x1 and z0 < t[1] < z1]
    for t in baeume:
        voll.flaeche(rect(t[0], t[1], 0, 1.2, 1.2))
    a_dom = a = nd[z0 - Z0:z1 - Z0, x0 - X0:x1 - X0]
    gipfel = (a > 2.7) & (a < 7.5)
    for dz in (-1, 0, 1):
        for dx in (-1, 0, 1):
            if dx or dz:
                gipfel &= a >= np.roll(np.roll(a, dz, 0), dx, 1)
    ste = sorted(((float(a[j, i]), i + x0 + 0.5, j + z0 + 0.5) for j, i in zip(*np.nonzero(gipfel))), reverse=True)
    for hh, x, z in ste:
        if not drin(x, z) or lr[int((z - z0) * F), int((x - x0) * F)] or wr[int((z - z0) * F), int((x - x0) * F)] or hr[int((z - z0) * F), int((x - x0) * F)]:
            continue
        if min((math.hypot(x - t[0], z - t[1]) for t in baeume), default=99) < 3.6 or not voll.frei(rect(x, z, 0, 0.8, 0.8)):
            continue
        baeume.append((x, z))
        hh = max(hh + 0.4, 2.6)
        trees.append([x, z, boden(x, z), round(hh, 1), 0, round(min(hh * 0.85, 5.0), 1), rnd.choice(["tree_small", "tree_small_b"]), "allot"])
        voll.flaeche(rect(x, z, 0, 1.0, 1.0))

    # --- Parzellen: von beiden Seiten jedes Wegs bis zur Mitte zum nächsten Weg oder bis zur Grenze
    belegt = Lage(x0, z0, x1, z1)
    parz = []

    def hecke(pts, breit=1.0):
        """Mittlere Höhe und Anteil der Stellen über 0,6 m auf einer Linie, je Stelle das Höchste quer dazu"""
        w = []
        for a_, c_ in zip(pts, pts[1:]):
            L = math.dist(a_, c_)
            if L < 0.2:
                continue
            nx, nz = -(c_[1] - a_[1]) / L, (c_[0] - a_[0]) / L
            for k in range(max(1, int(L))):
                t = (k + 0.5) / max(1, int(L))
                px, pz = a_[0] + (c_[0] - a_[0]) * t, a_[1] + (c_[1] - a_[1]) * t
                w.append(max(h(px + nx * o, pz + nz * o) for o in (-breit, 0.0, breit)))
        if not w:
            return 0.0, 0.0
        v = [q for q in w if 0.6 < q < 2.3]
        return (float(np.median(v)) if v else 0.0), len(v) / len(w)

    def zaun(a_, c_, art, hoch):
        if math.dist(a_, c_) > 0.5:
            hedges.append([round(a_[0], 2), round(a_[1], 2), round(c_[0], 2), round(c_[1], 2), round(hoch, 2), art])

    for wid, hb, pts, n in sorted(wege, key=lambda w: -w[3]):
        lauf = []                                        # [Ort, Richtung] je halbem Meter
        for a_, c_ in zip(pts, pts[1:]):
            L = math.dist(a_, c_)
            for k in range(max(1, int(L * 2))):
                t = k / max(1, int(L * 2))
                lauf.append((a_[0] + (c_[0] - a_[0]) * t, a_[1] + (c_[1] - a_[1]) * t, (c_[0] - a_[0]) / max(L, 1e-6), (c_[1] - a_[1]) / max(L, 1e-6)))
        rand0 = hb + 0.45
        for seite in (-1, 1):
            tief, halb = [], []
            br = belegt.feld()                         # Gärten anderer Wege und der Gegenseite
            for x, z, tx, tz in lauf:
                nx, nz = -tz * seite, tx * seite
                d, art = rand0, 0
                while d < 34:
                    px, pz = x + nx * d, z + nz * d
                    if not drin(px, pz):
                        art = 1
                        break
                    if d > rand0 + 1.0 and wr[int((pz - z0) * F), int((px - x0) * F)]:
                        art = 2
                        break
                    if hr[int((pz - z0) * F), int((px - x0) * F)] or oft[int((pz - z0) * F), int((px - x0) * F)] or br[int((pz - z0) * F), int((px - x0) * F)]:
                        art = 1
                        break
                    d += 0.5
                tief.append((d + rand0) / 2 if art == 2 else d - 0.5)
                halb.append(art == 2)
            # zusammenhängende Läufe mit genug Tiefe, Knicke trennen
            i = 0
            while i < len(lauf):
                if tief[i] - rand0 < 5.0:
                    i += 1
                    continue
                j = i
                while j + 1 < len(lauf) and tief[j + 1] - rand0 >= 5.0 and lauf[j + 1][2] * lauf[i][2] + lauf[j + 1][3] * lauf[i][3] > 0.94:
                    j += 1
                N = j - i + 1
                if N * 0.5 >= 6.0:
                    kost = []
                    for k in range(i, j + 1):
                        x, z, tx, tz = lauf[k]
                        nx, nz = -tz * seite, tx * seite
                        T = min(tief[k], tief[min(k + 1, j)])
                        stoss = any(lr[int((z + nz * d - z0) * F), int((x + nx * d - x0) * F)] for d in np.arange(rand0, T, 0.5) if drin(x + nx * d, z + nz * d))
                        hm, ant = hecke([(x + nx * rand0, z + nz * rand0), (x + nx * T, z + nz * T)], 0.6)
                        kost.append((6.0 if stoss else 0.0) - 2.2 * ant)
                    kost[0] = kost[-1] = 0.0
                    # günstigste Teilung
                    best = [1e9] * N
                    vor = [0] * N
                    best[0] = 0.0
                    for k in range(1, N):
                        for m in range(max(0, k - 36), k):
                            L = (k - m) * 0.5
                            c_ = best[m] + ((L - 11.5) / 3.0) ** 2 + kost[k] + (0 if L >= 8 else 8.0)
                            if c_ < best[k]:
                                best[k], vor[k] = c_, m
                    kk = [N - 1]
                    while kk[-1] > 0 and len(kk) < 99:
                        kk.append(vor[kk[-1]])
                    kk = kk[::-1]
                    for m, k in zip(kk, kk[1:]):
                        parz.append((wid, seite, rand0, [lauf[i + q] for q in range(m, k + 1)], [tief[i + q] for q in range(m, k + 1)], halb[i + (m + k) // 2], m == 0))
                i = j + 1
            for q in [q for q in parz if q[0] == wid and q[1] == seite]:
                L_, T_ = q[3], q[4]
                r = [(x - tz * seite * rand0, z + tx * seite * rand0) for x, z, tx, tz in L_] + [(x - tz * seite * t, z + tx * seite * t) for (x, z, tx, tz), t in zip(L_[::-1], T_[::-1])]
                belegt.flaeche(r)

    zahl = 0
    drinnen = []
    for wid, seite, rand0, L_, T_, halb, erste in parz:
        def ort(k, d):
            x, z, tx, tz = L_[k]
            return (x - tz * seite * d, z + tx * seite * d)
        n = len(L_) - 1
        zahl += 1
        mitte = ort(n // 2, (rand0 + T_[n // 2]) / 2)
        r = random.Random(int(mitte[0] * 10) * 7919 + int(mitte[1] * 10))
        # Wegseite mit Pforte, möglichst gegenüber der Laube
        ziel = n // 2
        eig = [q for q in huts if min(math.dist((q[0], q[1]), ort(k, d)) for k in range(0, n + 1, 2) for d in np.arange(rand0, max(T_[k], rand0 + 1), 2.0)) < 1.6]
        if eig:
            eig.sort(key=lambda q: -q[4] * q[5])
            ziel = min(range(n + 1), key=lambda k: math.dist(ort(k, rand0), (eig[0][0], eig[0][1])))
        ziel = min(max(ziel, 3), n - 3) if n >= 6 else n // 2
        hm, ant = hecke([ort(0, rand0 + 0.3), ort(n // 2, rand0 + 0.3), ort(n, rand0 + 0.3)], 0.8)
        if ant > 0.45:
            art, hoch = 0, min(max(hm, 0.7), 1.9)
        else:
            art, hoch = (1, 0.95) if r.random() < 0.45 else (2, 1.0)
        zaun(ort(0, rand0), ort(ziel - 1 if ziel > 0 else 0, rand0), art, hoch)
        zaun(ort(min(ziel + 1, n), rand0), ort(n, rand0), art, hoch)
        x, z, tx, tz = L_[ziel]
        gp = ort(ziel, rand0)
        gates.append([round(gp[0], 2), round(gp[1], 2), round(math.atan2(tz, tx), 4), int(art == 0 and r.random() < 0.18), art, round(hoch, 2)])
        # Trennung zum nächsten Garten und hintere Grenze
        for k in ([0] if erste else []) + [n]:
            a_, m_, c_ = ort(k, rand0), ort(k, (rand0 + T_[k]) / 2), ort(k, T_[k])
            for p_, q_ in ((a_, m_), (m_, c_)):
                hm, ant = hecke([p_, q_], 0.7)
                if ant > 0.5:
                    zaun(p_, q_, 0, min(max(hm, 0.7), 1.8))
                elif r.random() < 0.6:
                    zaun(p_, q_, 2, 0.8)
        if halb and seite > 0:
            hm, ant = hecke([ort(0, T_[0]), ort(n // 2, T_[n // 2]), ort(n, T_[n])], 0.8)
            if ant > 0.5:
                zaun(ort(0, T_[0]), ort(n, T_[n]), 0, min(max(hm, 0.8), 1.8))
            elif r.random() < 0.5:
                zaun(ort(0, T_[0]), ort(n, T_[n]), 2, 1.0)
        drinnen.append((ort, n, rand0, T_, L_, seite, eig, gp, r))

    # --- Sträucher: kleine Gipfel im DOM1 abseits von Hecken, Lauben und Bäumen. Beete weichen ihnen aus
    heckenr = Lage(x0, z0, x1, z1)
    for q in hedges:
        heckenr.linie(q[:2], q[2:4], 1.6)
    hk = heckenr.feld() > 0
    buesche = []
    strauch = (a_dom > 1.1) & (a_dom <= 2.7)
    for dz in (-1, 0, 1):
        for dx in (-1, 0, 1):
            if dx or dz:
                strauch &= a_dom >= np.roll(np.roll(a_dom, dz, 0), dx, 1)
    for hh, x, z in sorted(((float(a_dom[j, i]), i + x0 + 0.5, j + z0 + 0.5) for j, i in zip(*np.nonzero(strauch))), reverse=True):
        i, j = int((x - x0) * F), int((z - z0) * F)
        if not drin(x, z) or hk[j, i] or lr[j, i] or wr[j, i] or hr[j, i] or not voll.frei(rect(x, z, 0, 1.2, 1.2)) or min((math.hypot(x - t[0], z - t[1]) for t in baeume), default=99) < 2.4 \
                or any(abs(x - t[0]) < 2.2 and abs(z - t[1]) < 2.2 for t in buesche):
            continue
        buesche.append((x, z))
        dinge.append(["busch", x, z, 0, round(min(max(hh * 0.9, 1.1), 2.2), 1), round(hh + 0.15, 1), ""])
        voll.flaeche(rect(x, z, 0, 1.3, 1.3))

    for ort, n, rand0, T_, L_, seite, eig, gp, r in drinnen:
        r2 = random.Random(int(gp[0] * 10) * 104729 + int(gp[1] * 10))
        # Plattenweg von der Pforte zur Laube
        if eig:
            q = eig[0]
            vorn = (q[0] + math.sin(q[3]) * (q[5] / 2 + 0.5), q[1] - math.cos(q[3]) * (q[5] / 2 + 0.5))
            if math.dist(gp, vorn) < 26 and lr[int(((gp[1] + vorn[1]) / 2 - z0) * F), int(((gp[0] + vorn[0]) / 2 - x0) * F)] == 0:
                dinge.append(["platten", round(gp[0], 2), round(gp[1], 2), 0, round(vorn[0], 2), round(vorn[1], 2), ""])
                voll.linie(gp, vorn, 1.0)
                L = min(math.dist(gp, vorn) - 2.0, 7.5)
                if L > 2.0 and r2.random() < 0.55:       # Blumenrabatte am Plattenweg
                    u = ((vorn[0] - gp[0]) / math.dist(gp, vorn), (vorn[1] - gp[1]) / math.dist(gp, vorn))
                    s = r2.choice((-0.85, 0.85))
                    c = (gp[0] + u[0] * (1.2 + L / 2) - u[1] * s, gp[1] + u[1] * (1.2 + L / 2) + u[0] * s)
                    w = math.atan2(u[1], u[0])
                    if lr[int((c[1] - z0) * F), int((c[0] - x0) * F)] == 0:
                        beds.append([round(c[0], 2), round(c[1], 2), round(w, 4), 0.6, round(L, 1), 1, int(r2.random() < 0.5)])
                        voll.flaeche(rect(c[0], c[1], w, L, 0.6, 0.2))
            if r.random() < 0.85:                        # Sitzplatz vor der Laube, im Luftbild liegen dort fast überall Platten
                c = (q[0] + math.sin(q[3]) * (q[5] / 2 + 1.3), q[1] - math.cos(q[3]) * (q[5] / 2 + 1.3))
                s = rect(c[0], c[1], q[3], q[4] * 0.9, 2.2)
                if voll.frei(rect(c[0], c[1], q[3], q[4] * 0.6, 1.0)) or r.random() < 0.6:
                    dinge.append(["sitz", round(c[0], 2), round(c[1], 2), q[3], round(q[4] * 0.9, 1), 2.2, ""])
                    voll.flaeche(s)
            s = -1 if r.random() < 0.5 else 1
            c = (q[0] + math.cos(q[3]) * s * (q[4] / 2 + 0.42), q[1] + math.sin(q[3]) * s * (q[4] / 2 + 0.42))
            if r.random() < 0.75 and drin(*c):
                dinge.append(["tonne", round(c[0], 2), round(c[1], 2), 0, 0.29, 0.9, r.choice(["1d4a34", "17233c", "2b2b2b", "1d4a34"])])
            # Kübel neben der Tür, Brennholz an der anderen Seitenwand
            v = (math.sin(q[3]), -math.cos(q[3]))
            u = (math.cos(q[3]), math.sin(q[3]))
            if r2.random() < 0.6:
                for t in ((-1, 1) if r2.random() < 0.5 else (r2.choice((-1, 1)),)):
                    c = (q[0] + v[0] * (q[5] / 2 + 0.35) + u[0] * t * (q[4] / 2 - 0.3), q[1] + v[1] * (q[5] / 2 + 0.35) + u[1] * t * (q[4] / 2 - 0.3))
                    dinge.append(["kuebel", round(c[0], 2), round(c[1], 2), 0, 0.19, 0.34, r2.choice(["8a4f36", "8a4f36", "6a6a66", "3c4650"])])
            c = (q[0] - u[0] * s * (q[4] / 2 + 0.3), q[1] - u[1] * s * (q[4] / 2 + 0.3))
            if r2.random() < 0.3 and drin(*c) and wr[int((c[1] - z0) * F), int((c[0] - x0) * F)] == 0:
                dinge.append(["holz", round(c[0], 2), round(c[1], 2), round(q[3] + math.pi / 2, 3), round(min(q[5] * 0.6, 2.0), 1), round(r2.uniform(0.8, 1.3), 1), ""])
        quer_w = math.atan2(L_[0][3], L_[0][2])          # Richtung des Wegs

        def stelle(b, l, w, von=2.5, versuche=10):
            """Freier Platz in der Parzelle, oder None"""
            for _ in range(versuche):
                k = r2.randrange(1, max(n, 2))
                if T_[min(k, n)] - 1.5 <= rand0 + von:
                    continue
                c = ort(min(k, n), r2.uniform(rand0 + von, T_[min(k, n)] - 1.5))
                if drin(*c) and voll.frei(rect(c[0], c[1], w, b, l, 0.25)):
                    voll.flaeche(rect(c[0], c[1], w, b, l, 0.35))
                    return round(c[0], 2), round(c[1], 2)
            return None

        # Beete: Reihen vom Weg her, dazwischen Rasen. Jeder Garten hat seine Art: Breite, Einfassung, Richtung
        tw = r.uniform(0.35, 0.75)
        vorher = len(beds)
        bb, einfassung, laengs = r2.choice((0.9, 1.2, 1.2, 1.5)), int(r2.random() < 0.4), r2.random() < 0.25
        for k0 in np.arange(1.6, n * 0.5 - 1.2, r.uniform(1.75, 2.3)):
            k = min(int(k0 * 2), n)
            if r.random() > tw + 0.2:
                continue
            l = r.uniform(3.2, 7.0)
            d = rand0 + 1.0 + l / 2 + r.uniform(0, 0.8)
            while d + l / 2 < T_[k] - 0.6:
                c = ort(k, d)
                _x, _z, tx, tz = L_[k]
                w = math.atan2(tx * seite, -tz * seite) + (math.pi / 2 if laengs else 0)      # Längsrichtung vom Weg weg
                if voll.frei(rect(c[0], c[1], w, l, bb, 0.1)):
                    # 0 Gemüse, 1 Blumen, 2 Erdbeeren und Kräuter, 3 unter Vlies, 4 frisch geharkt
                    beds.append([round(c[0], 2), round(c[1], 2), round(w, 4), bb, round(l, 1), r2.choices((0, 1, 2, 3, 4), (46, 22, 14, 4, 14))[0], einfassung])
                    voll.flaeche(rect(c[0], c[1], w, l, bb, 0.2))
                    if r.random() < 0.45:
                        break
                d += l + 0.8
        # Wo die Reihen an Bäumen und Sträuchern scheitern, einzelne Beete in die Lücken: Das Luftbild zeigt fast in jedem Garten welche
        for _ in range(max(0, 4 - (len(beds) - vorher))):
            l, w = r2.uniform(2.4, 5.0), quer_w + r2.choice((0, math.pi / 2, math.pi / 2))
            c = stelle(l, bb, w, 1.5, 14)
            if c:
                beds.append([c[0], c[1], round(w, 4), bb, round(l, 1), r2.choices((0, 1, 2, 4), (50, 20, 16, 14))[0], einfassung])
        for art, wkeit, b, l, mal in (("hochbeet", 0.35, 1.1, 2.1, 2), ("schaukel", 0.13, 2.2, 1.6, 1), ("stangen", 0.28, 1.0, 2.6, 1)):
            for _ in range(mal if r2.random() < 0.4 else 1):
                if r2.random() < wkeit:
                    w = quer_w + r2.choice((0, math.pi / 2)) if art != "schaukel" else quer_w + r2.choice((0, math.pi))
                    c = stelle(b, l, w)
                    if c:
                        dinge.append([art, c[0], c[1], round(w, 3), b, l, ""])
        # Beerensträucher in einer Reihe an der Seitengrenze
        if r2.random() < 0.55 and n > 8:
            k = r2.choice((3, n - 3))
            d = rand0 + r2.uniform(2.0, 5.0)
            for _ in range(r2.randint(3, 7)):
                if d > T_[k] - 1.0:
                    break
                c = ort(k, d)
                if drin(*c) and voll.frei(rect(c[0], c[1], 0, 0.9, 0.9)):
                    dinge.append(["busch", round(c[0], 2), round(c[1], 2), 0, round(r2.uniform(0.9, 1.3), 1), round(r2.uniform(0.9, 1.4), 1), ""])
                    voll.flaeche(rect(c[0], c[1], 0, 1.0, 1.0))
                d += 1.35
        if r.random() < (0.07 if abgelesen(*gp) else 0.2):       # Gewächshaus, in der Hauptanlage zusätzlich zu den abgelesenen
            for _ in range(8):
                c = ort(r.randrange(1, n), r.uniform(rand0 + 3, max(T_[n // 2] - 2, rand0 + 3.1)))
                w = math.atan2(L_[0][3], L_[0][2])
                if voll.frei(rect(c[0], c[1], w, 2.2, 3.2, 0.2)):
                    glass.append([round(c[0], 2), round(c[1], 2), round(w, 4)])
                    voll.flaeche(rect(c[0], c[1], w, 2.2, 3.2, 0.3))
                    break
        if r.random() < 0.6:                             # Komposter hinten
            for _ in range(6):
                k = r.choice([2, n - 2]) if n > 5 else n // 2
                c = ort(k, T_[k] - r.uniform(1.0, 2.0))
                if voll.frei(rect(c[0], c[1], 0, 1.2, 1.2)):
                    dinge.append(["kompost", round(c[0], 2), round(c[1], 2), round(math.atan2(L_[0][3], L_[0][2]), 3), 1.1, 0.85, ""])
                    voll.flaeche(rect(c[0], c[1], 0, 1.3, 1.3))
                    break

    # --- Eingänge: Wo ein Gartenweg vom Gehweg einer benannten Straße in die Anlage führt, stehen Tor und Tafel (Muster: Foto der Mariengärten)
    namen = {e["id"]: e["tags"].get("name", "").replace("KG - ", "").replace(" e. V.", "").replace(" Dresden-Nord e. V", "").strip() for e in osm if e["id"] in poly}
    benannt = [(a[:2], c[:2]) for e in city["roads"] if e.get("name") and float(e["width"]) > 4.5 for a, c in zip(e["pts"], e["pts"][1:])]
    tore = []
    for wid, b, pts, _n in wege:
        for a, c in list(zip(pts, pts[1:])) + list(zip(pts[1:], pts)):
            L = max(2, int(math.dist(a, c) * 2))
            for k in range(L):
                p, q = ((a[0] + (c[0] - a[0]) * t, a[1] + (c[1] - a[1]) * t) for t in (k / L, (k + 1) / L))
                if drin(*p) or not drin(*q) or min(naechster(p, *s)[0] for s in benannt) > (70 if wid == 166991473 else 24) or any(math.dist(q, t[1:3]) < 12 for t in tore):
                    continue
                inne = [i for i, r in poly.items() if bool(innen(r, np.array(q[0]), np.array(q[1])))]
                if inne:
                    name = namen[inne[0]]
                    if len(name) > 2:
                        tore.append(["tor", round(q[0], 2), round(q[1], 2), round(math.atan2(c[1] - a[1], c[0] - a[0]), 3), round(max(b, 0.9), 2), 0, name])
    # Mariengärten: Aufnahmeort und Blick des Fotos auf Wikimedia Commons, der Weg „Am Kulturheim“ beginnt hinter dem Tor
    tore.append(["tor", 264.4, -4188.0, round(math.atan2(8, -5), 3), 1.3, 0, "Mariengärten"])
    dinge += tore
    print("Eingänge", [t[1:3] + t[6:] for t in tore])

    # --- Außengrenzen der Anlagen, soweit dort kein Gartenweg läuft
    for p in poly.values():
        for a_, c_ in zip(p, p[1:] + p[:1]):
            L = math.dist(a_, c_)
            nst = max(1, round(L / 7.0))
            for k in range(nst):
                q0 = (a_[0] + (c_[0] - a_[0]) * k / nst, a_[1] + (c_[1] - a_[1]) * k / nst)
                q1 = (a_[0] + (c_[0] - a_[0]) * (k + 1) / nst, a_[1] + (c_[1] - a_[1]) * (k + 1) / nst)
                m = ((q0[0] + q1[0]) / 2, (q0[1] + q1[1]) / 2)
                quer = any(wr[int((q0[1] + (q1[1] - q0[1]) * t - z0) * F), int((q0[0] + (q1[0] - q0[0]) * t - x0) * F)] for t in (0.05, 0.25, 0.5, 0.75, 0.95))
                dop = any(min(naechster(m, e[0:2], e[2:4])[0], 9) < 0.9 for e in hedges)
                if quer or dop or hr[int((m[1] - z0) * F), int((m[0] - x0) * F)]:
                    continue
                hm, ant = hecke([q0, q1], 1.0)
                if ant > 0.4:
                    zaun(q0, q1, 0, min(max(hm, 0.8), 2.0))
                else:
                    zaun(q0, q1, 2, 1.3)

    # --- Schlussprüfung: Das Raster ist einen halben Meter grob, nichts darf in Lauben, Hecken oder Beeten der Nachbarn stecken
    def in_laube(x, z, puffer=0.0):
        return any(steckt(x, z, h, h[4], h[5], h[3], puffer) for h in huts)

    def an_hecke(x, z, r):
        return any(naechster((x, z), h[0:2], h[2:4])[0] < r for h in hedges)

    glass[:] = [g for g in glass if not in_laube(g[0], g[1], 0.6)]
    beds[:] = [b for b in beds if not in_laube(b[0], b[1], 0.3) and not an_hecke(b[0], b[1], 0.3 + b[3] / 2 if b[3] < 0.8 else 0.6)]
    abstand = {"schaukel": 0.9, "hochbeet": 0.7, "stangen": 0.6}
    vor = len(dinge)
    dinge[:] = [d for d in dinge if d[0] in ("tor", "becken", "trampolin", "feuer") or not (in_laube(d[1], d[2]) or (d[0] in abstand and an_hecke(d[1], d[2], abstand[d[0]]))
                or (d[0] in ("busch", "sitz", "schaukel", "hochbeet") and any(steckt(d[1], d[2], b, b[4], b[3], b[2]) for b in beds)))]
    print("Schlussprüfung entfernt", vor - len(dinge), "Dinge")

    erg = {"kachel": "410_5660", "quelle": "© GeoSN DOM1, Landeshauptstadt Dresden Orthophoto (dl-de/by-2-0), © OpenStreetMap-Mitwirkende (ODbL)",
           "flaechen": [[round(v, 1) for q in p for v in q] for p in poly.values()], "weg": weg, "huts": huts, "hedges": hedges, "gates": gates, "beds": beds, "glass": glass, "lanes": lanes, "dinge": dinge, "trees": trees}
    json.dump(erg, open(aus, "w"), separators=(",", ":"), ensure_ascii=False)
    print({k: len(v) for k, v in erg.items() if isinstance(v, list)}, "Parzellen", zahl, "gemessene Lauben", gemessen, "Hecken m", round(sum(math.dist(e[:2], e[2:4]) for e in hedges if e[5] == 0)),
          "Zaun m", round(sum(math.dist(e[:2], e[2:4]) for e in hedges if e[5] > 0)), {a: sum(d[0] == a for d in dinge) for a in sorted({d[0] for d in dinge})})
    if len(sys.argv) > 6:
        s = 4
        im = Image.new("RGB", ((x1 - x0) * s, (z1 - z0) * s), (70, 90, 55))
        d = ImageDraw.Draw(im)
        P = lambda q: ((q[0] - x0) * s, (q[1] - z0) * s)
        im.paste((150, 140, 120), mask=Image.fromarray((wr * 255).astype("u1")).resize(im.size))
        for q in beds:
            d.polygon([P(v) for v in rect(q[0], q[1], q[2], q[4], q[3])], fill=(95, 65, 45))
        for q in hedges:
            d.line([P(q[:2]), P(q[2:4])], fill=[(40, 220, 60), (255, 170, 50), (200, 200, 210)][q[5]], width=[4, 2, 1][q[5]])
        for q in huts:
            d.polygon([P(v) for v in rect(q[0], q[1], q[3], q[4], q[5])], fill="#" + (q[10] or "884444"), outline=(255, 60, 60))
        for q in trees:
            d.ellipse([P((q[0] - q[5] / 2, q[1] - q[5] / 2)), P((q[0] + q[5] / 2, q[1] + q[5] / 2))], outline=(150, 230, 90))
        for q in gates:
            d.ellipse([P((q[0] - 0.6, q[1] - 0.6)), P((q[0] + 0.6, q[1] + 0.6))], fill=(255, 255, 0))
        for q in dinge:
            if q[0] == "platten":
                d.line([P(q[1:3]), P(q[4:6])], fill=(210, 200, 190), width=2)
            elif q[0] == "becken":
                d.ellipse([P((q[1] - q[4], q[2] - q[4])), P((q[1] + q[4], q[2] + q[4]))], fill="#" + q[6])
            else:
                d.rectangle([P((q[1] - 0.5, q[2] - 0.5)), P((q[1] + 0.5, q[2] + 0.5))], fill={"sitz": (200, 180, 170), "tonne": (0, 120, 80), "kompost": (60, 40, 20), "tor": (255, 255, 255), "busch": (30, 200, 30)}.get(q[0], (240, 60, 240)))
        im.save(sys.argv[6])


if __name__ == "__main__":
    main()
