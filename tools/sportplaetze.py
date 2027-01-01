"""Angaben zu den Fußball- und Hartplätzen der Stadt für scripts/sport_feld.gd: Belag, Farbe, freie Ränder, Flutlichtmasten.
Aufruf: python tools/sportplaetze.py <osm.json> <Luftbildordner> <Kachelordner> godot/assets/sport/plaetze.json

  osm.json       Overpass-Abzug der Stadt (out geom tags): leisure=pitch, man_made=mast|tower mit tower:type=lighting, © OpenStreetMap-Mitwirkende (ODbL)
  Luftbildordner <Nummer>.jpg je Feld, ins Feld gedreht, 3 Bildpunkte je Meter, 6 m Rand (DOP 20 cm, GeoSN, dl-de/by-2-0). Die Bilder dienen nur
                 der Bestimmung von Belag und Farbton und kommen nicht ins Spiel
  Kachelordner   .../data/tiles mit city.json (Felder, Straßen, Häuser)
Nummer = laufende Nummer aller Felder über die sortierten Kacheln.
"""
import colorsys
import glob
import json
import math
import os
import sys

import numpy as np
from PIL import Image

BELAG = {"grass": 0, "ground": 0, "dirt": 3, "artificial_turf": 1, "clay": 2, "fine_gravel": 3, "gravel": 3, "compacted": 3, "pebblestone": 3, "tartan": 4, "rubber": 4, "plastic": 4, "acrylic": 4,
         "asphalt": 5, "concrete": 5, "paving_stones": 5, "paved": 5, "sand": 6}
# Nach Augenschein im Luftbild berichtigt, nur Felder ohne Belag in der Karte (Nummer wie oben). -1: dort liegt kein Platz, sondern ein Haus,
# eine Baustelle oder eine Bahn
# Heinz-Steyer-Stadion: Rasen bis an die Laufbahn und den roten Belag der Stirnseiten, beides baut messe.gd
AUSLAUF = {(-257.7, -1174.0): [1.5, 1.5, 4.1, 4.1]}
ABGELESEN = {1: [27, 37, 153, 405, 464, 636, 724, 778, 808, 834],
             4: [140, 148, 149, 237, 260, 368, 390, 432, 457, 478, 620, 686, 745, 818],
             3: [55, 81, 113, 123, 131, 150, 177, 232, 364, 498, 506, 571, 590, 611, 646, 675, 762, 831, 832],
             6: [104, 490, 587, 802],
             0: [34, 351, 352, 377, 589, 803, 836],
             5: [792],
             -1: [144, 178, 313, 314, 315, 407, 514, 583, 585, 595, 618, 623, 741, 776]}
# Masten der Eisschnelllaufbahn fehlen in der Karte, Fußpunkte aus dem Luftbild
EISBAHN_MASTEN = [(-434.6, -1341.0), (-391.4, -1317.4), (-402.6, -1266.4), (-423.0, -1232.0), (-460.4, -1195.6), (-503.4, -1220.0), (-491.4, -1271.0), (-472.0, -1302.0)]
STADIEN_ANDERE = [(1228.9, 1086.6), (-257.7, -1174.0)]          # Rudolf-Harbig-Stadion und Heinz-Steyer-Stadion haben eigene Modelle


def utm(lat, lon):
    a, f, k0 = 6378137.0, 1 / 298.257223563, 0.9996
    e2 = f * (2 - f)
    ep, p, l = e2 / (1 - e2), math.radians(lat), math.radians(lon - 15)
    n, t, c, q = a / math.sqrt(1 - e2 * math.sin(p) ** 2), math.tan(p) ** 2, ep * math.cos(p) ** 2, l * math.cos(p)
    m = a * ((1 - e2 / 4 - 3 * e2 ** 2 / 64 - 5 * e2 ** 3 / 256) * p - (3 * e2 / 8 + 3 * e2 ** 2 / 32 + 45 * e2 ** 3 / 1024) * math.sin(2 * p)
             + (15 * e2 ** 2 / 256 + 45 * e2 ** 3 / 1024) * math.sin(4 * p) - (35 * e2 ** 3 / 3072) * math.sin(6 * p))
    return 500000 + k0 * n * (q + (1 - t + c) * q ** 3 / 6) - 411000, 5656200 - k0 * (m + n * math.tan(p) * (q * q / 2 + (5 - t + 9 * c + 4 * c * c) * q ** 4 / 24))


def merkmale(datei):
    """Median der Farbe im Feld und Feinzeichnung (Linien, Halme)"""
    im = np.asarray(Image.open(datei).convert("RGB")).astype(float) / 255
    h, w = im.shape[:2]
    r = 24
    k = im[r:h - r, r:w - r] if min(h, w) > 2 * r + 12 else im[h // 2 - 4:h // 2 + 4, w // 2 - 4:w // 2 + 4]
    g = k.mean(2)
    return np.median(k.reshape(-1, 3), 0), np.abs(g - (np.roll(g, 1, 0) + np.roll(g, -1, 0) + np.roll(g, 1, 1) + np.roll(g, -1, 1)) / 4)[1:-1, 1:-1].mean()


def aus_luftbild(rgb, fein, lang):
    """Belag nach Farbton. Grenzen an 103 Rasen- und 62 Kunstrasenplätzen mit bekanntem Belag abgelesen"""
    h, s, v = colorsys.rgb_to_hsv(*rgb)
    h *= 360
    if (h < 22 or h > 340) and s > 0.28:
        return 4
    if 60 < h < 175 and s > 0.12:
        return 1 if (v >= 0.50 and s >= 0.28) or (v >= 0.46 and fein >= 0.015) else 0
    if 180 <= h <= 235 and s > 0.28 and v > 0.34:
        return 4
    if 20 <= h <= 60 and s > 0.16:
        return 2 if lang > 40 else 3
    return 0 if lang > 60 else 5


def farbe(rgb, belag):
    """Farbton der Aufnahme auf den Maßstab des Spiels gebracht: Luftbilder sind aufgehellt und blass"""
    lin = np.clip(np.asarray(rgb), 0, 1) ** 2.2 * 0.5
    m = lin.mean()
    lin = np.clip(m + (lin - m) * (1.35 if belag == 4 else 1.0), 0.02, 0.36)
    if belag == 5:
        lin = np.clip(lin, 0.06, 0.26)
    return "%02x%02x%02x" % tuple(int(round(255 * x ** (1 / 2.2))) for x in lin)


def frei(p, hindernisse, felder, bahnen):
    """Freier Rand in Metern an den Seiten +längs, -längs, +quer, -quer bis zur nächsten Straße, Hauswand oder dem nächsten Platz"""
    _, x, z, w, l, b = p
    c, s = math.cos(w), math.sin(w)
    nah = [h for h in hindernisse if abs(h[0] - x) < l / 2 + 25 and abs(h[1] - z) < l / 2 + 25]
    andere = [f for f in felder if f is not p and math.hypot(f[1] - x, f[2] - z) < (l + f[4]) / 2 + 12 and math.hypot(f[1] - x, f[2] - z) > 3]
    aus = []
    for n, halb, quer in (((1, 0), l / 2, b / 2), ((-1, 0), l / 2, b / 2), ((0, 1), b / 2, l / 2), ((0, -1), b / 2, l / 2)):
        d = 8.0
        for hx, hz, r in nah:
            u, v = (hx - x) * c + (hz - z) * s, -(hx - x) * s + (hz - z) * c
            a, q = u * n[0] + v * n[1], abs(u * n[1]) + abs(v * n[0])
            if q < quer + 2 + r and a > halb - 2:
                d = min(d, max(a - halb - r, 0.0))
        for f in andere:
            cf, sf = math.cos(f[3]), math.sin(f[3])
            for k in np.linspace(-quer, quer, 9):
                for t in np.arange(0.5, d, 0.5):
                    u, v = n[0] * (halb + t) + (k if n[0] == 0 else 0), n[1] * (halb + t) + (k if n[1] == 0 else 0)
                    X, Z = x + u * c - v * s - f[1], z + u * s + v * c - f[2]
                    if abs(X * cf + Z * sf) < f[4] / 2 and abs(-X * sf + Z * cf) < f[5] / 2:
                        d = min(d, t / 2)          # der Zwischenraum gehört beiden
                        break
        for t in bahnen:
            if math.hypot(t[0] - x, t[1] - z) < 20 and t[4] < 200:
                d = min(d, max(((t[3] if n[0] else t[4]) - 2 * halb) / 2 - 8.5, 0.0))
        aus.append(round(d, 1))
    return aus


def hindernisse(city):
    aus = []
    for r in city["roads"]:
        q = r["pts"]
        for a, b in zip(q, q[1:]):
            k = max(1, int(math.dist(a[:2], b[:2]) / 2.5))
            aus += [(a[0] + (b[0] - a[0]) * i / k, a[1] + (b[1] - a[1]) * i / k, float(r.get("width") or 3) / 2 + 0.3) for i in range(k + 1)]
    for h in city["buildings"]:
        q = h["rings"][0]
        for a, b in zip(q, q[1:] + q[:1]):
            k = max(1, int(math.dist(a, b) / 2.0))
            aus += [(a[0] + (b[0] - a[0]) * i / k, a[1] + (b[1] - a[1]) * i / k, 0.4) for i in range(k)]
    return aus


def main(osm, bilder, kacheln, ziel):
    felder_osm, licht = [], []
    for e in json.load(open(osm))["elements"]:
        t, g = e["tags"], e.get("geometry")
        if t.get("leisure") == "pitch" and g:
            q = [utm(p["lat"], p["lon"]) for p in g]
            x, z = [a for a, _ in q], [b for _, b in q]
            felder_osm.append(((min(x) + max(x)) / 2, (min(z) + max(z)) / 2, t))
        elif t.get("tower:type") == "lighting" and "lat" in e:
            licht.append(utm(e["lat"], e["lon"]))
    aus, gross, nr, statistik = [], [], -1, {}
    for d in sorted(glob.glob(kacheln + "/*/city.json")):
        city = json.load(open(d))
        sport = city.get("sports") or {}
        felder = sport.get("pitches", [])
        hin = None
        for p in felder:
            nr += 1
            art, x, z, _, l, b = p
            if art in (0, 3, 4) and l > 20:
                gross.append((x, z, l))
            if art not in (0, 3, 4):
                continue
            o = min(felder_osm, key=lambda q: (q[0] - x) ** 2 + (q[1] - z) ** 2)
            t = o[2] if math.hypot(o[0] - x, o[1] - z) < 6 else {}
            bild = "%s/%d.jpg" % (bilder, nr)
            rgb, fein = merkmale(bild) if os.path.exists(bild) else (np.array([0.5, 0.5, 0.5]), 0)
            belag = BELAG.get(t.get("surface", "").split(";")[0])
            quelle = "Karte"
            if belag is None:
                belag, quelle = aus_luftbild(rgb, fein, l), "Luftbild"
                belag = next((k for k, v in ABGELESEN.items() if nr in v), belag)
            statistik[(art, belag, quelle)] = statistik.get((art, belag, quelle), 0) + 1
            hin = hindernisse(city) if hin is None else hin
            rand = frei(p, hin, felder, sport.get("tracks", []))
            if any(math.hypot(x - a, z - c) < 20 for a, c in STADIEN_ANDERE):
                rand = [0.0] * 4
            rand = next((v for (a, c), v in AUSLAUF.items() if math.hypot(x - a, z - c) < 5), rand)
            aus.append([round(x, 1), round(z, 1), belag, farbe(rgb, belag), rand, int(t.get("lit") == "yes")])
    masten = []
    for x, z in licht:
        if any(math.hypot(x - a, z - c) < 130 for a, c in STADIEN_ANDERE) or not gross:
            continue
        f = min(gross, key=lambda q: math.hypot(q[0] - x, q[1] - z) - q[2] / 2)
        if math.hypot(f[0] - x, f[1] - z) < f[2] / 2 + 40:
            masten.append([round(x, 1), round(z, 1), 16 if f[2] > 85 else 12, round(f[0], 1), round(f[1], 1)])
    masten += [[x, z, 16, -447.1, -1266.6] for x, z in EISBAHN_MASTEN]
    os.makedirs(os.path.dirname(ziel), exist_ok=True)
    json.dump({"quelle": "OpenStreetMap (ODbL), Luftbild GeoSN (dl-de/by-2-0)", "plaetze": aus, "masten": masten}, open(ziel, "w"), separators=(",", ":"), ensure_ascii=False)
    print(len(aus), "Plätze,", len(masten), "Masten")
    for k, v in sorted(statistik.items()):
        print(k, v)


if __name__ == "__main__":
    main(*sys.argv[1:5])
