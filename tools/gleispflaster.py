"""Kante des gepflasterten Gleisbereichs der Straßenbahn als Abstandsrampe je Kachel.

Die Gleismaske der Kartendaten (splat0, Alpha) ist gerastert und weichgezeichnet, die Kante zwischen Großpflaster und Asphalt
schwankt darin um 10 bis 20 cm. Hier wird der Abstand zur Gleisachse genau gerechnet und als lineare Rampe abgelegt
(Mitte 1,0, Kante 1,5 m neben der Achse 0,5, ab 3 m 0). Eine Rampe übersteht die Abtastung im Shader ohne Wellen.
Zwischen zwei Gleisen bis 4,8 m Achsabstand liegt durchgehend Pflaster. Brücken und Eisenbahngleise bleiben, wie sie sind.

assets/strasse/gleis/<kachel>.json: "s" Läufe [Startpixel, Länge] als int32, "v" Werte als uint8, beides zlib und Base64,
"ns" und "nv" sind die Größen in Byte. Raster 2000 x 2000, 1 m je Pixel.
Wo die Schienen in durchgehendem Asphalt liegen (ASPHALT, aus dem Luftbild der Stadt), stehen dieselben Angaben unter "as", "av",
"nas" und "nav": Dort wird aus der Gleismaske Fahrbahn.

Aufruf: python3 gleispflaster.py <Ordner tiles> <Zielordner> [Kachel ...], braucht numpy.
"""
import base64
import json
import os
import sys
import zlib

import numpy as np

HALB, RAMPE, WEIT = 1.5, 3.0, 3.2
N = 2000
# Rechtecke [x0, z0, x1, z1] in Metern der Karte, in denen alle Straßenbahngleise im Asphalt liegen. Nur eintragen, was im Luftbild
# geprüft ist. Löbtau (Luftbild März 2026, 16 Stellen): Kesselsdorfer, Löbtauer, Freiberger, Rudolf-Renner- und Tharandter Straße
# Blasewitz und Striesen (Luftbild März 2026, 17 Stellen): Blasewitzer Straße ab der Augsburger, Königsheimplatz, Loschwitzer Straße,
# Schillerplatz, Tolkewitzer, Ludwig-Hartmann- und Schandauer Straße
ASPHALT = [[-3040, 140, -1000, 2200], [3500, -420, 6200, 1350]]


def strecken(tiles, t):
    """Gleisabschnitte der Kachel und ihrer Nachbarn: [x0, z0, x1, z1, Straßenbahn, Brücke]"""
    e, n = map(int, t.split("_"))
    ox, oz = e * 1000 - 411000.0, -(n * 1000 - 5656200.0) - 2000.0
    out = []
    for de in (-2, 0, 2):
        for dn in (-2, 0, 2):
            f = os.path.join(tiles, "%d_%d" % (e + de, n + dn), "city.json")
            if not os.path.exists(f):
                continue
            for r in GLEISE.setdefault(f, None) or lade(f):
                for a, b in zip(r["pts"], r["pts"][1:]):
                    if max(a[0], b[0]) > ox - 6 and min(a[0], b[0]) < ox + N + 6 and max(a[1], b[1]) > oz - 6 and min(a[1], b[1]) < oz + N + 6:
                        out.append((a[0] - ox, a[1] - oz, b[0] - ox, b[1] - oz, r["kind"] == "tram", bool(r.get("bridge"))))
    return out


GLEISE = {}


def lade(f):
    with open(f) as h:
        GLEISE[f] = [{k: r.get(k) for k in ("kind", "bridge", "pts")} for r in json.load(h).get("rails", [])]
    return GLEISE[f]


def fenster(s, weit):
    """Pixel um einen Abschnitt und der Vektor vom Pixel zum nächsten Punkt darauf"""
    x0, z0, x1, z1 = s[:4]
    a, b = max(int(min(x0, x1) - weit), 0), min(int(max(x0, x1) + weit) + 1, N)
    c, d = max(int(min(z0, z1) - weit), 0), min(int(max(z0, z1) + weit) + 1, N)
    if a >= b or c >= d:
        return None
    zz, xx = np.mgrid[c:d, a:b] + 0.5
    ux, uz = x1 - x0, z1 - z0
    q = ux * ux + uz * uz
    f = np.clip(((xx - x0) * ux + (zz - z0) * uz) / q, 0, 1) if q > 0 else np.zeros_like(xx)
    vx, vz = x0 + ux * f - xx, z0 + uz * f - zz
    return (slice(c, d), slice(a, b)), vx, vz, np.hypot(vx, vz)


def kachel(tiles, t):
    st = strecken(tiles, t)
    if not any(s[4] and not s[5] for s in st):
        return None
    d1, vx1, vz1 = np.full((N, N), 99.0, "f4"), np.zeros((N, N), "f4"), np.zeros((N, N), "f4")
    sperre = np.zeros((N, N), bool)
    for s in st:
        w = fenster(s, WEIT if s[4] and not s[5] else 5.0)
        if w is None:
            continue
        sl, vx, vz, d = w
        if s[4] and not s[5]:
            m = d < d1[sl]
            d1[sl][m], vx1[sl][m], vz1[sl][m] = d[m], vx[m], vz[m]
        else:
            sperre[sl] |= d < (WEIT if s[4] else 5.0)
    d2 = np.full((N, N), 99.0, "f4")
    for s in st:
        if not s[4] or s[5]:
            continue
        w = fenster(s, 4.8)
        if w is None:
            continue
        sl, vx, vz, d = w
        gegen = vx * vx1[sl] + vz * vz1[sl] < -0.7 * d * d1[sl]
        d2[sl] = np.where(gegen & (d < d2[sl]), d, d2[sl])
    tief = HALB - d1
    tief = np.where((d1 < WEIT) & (d1 + d2 < 4.8), np.maximum(tief, 0.9), tief)
    wert = (np.clip(0.5 + tief / RAMPE, 0, 1) * 255 + 0.5).astype("u1").ravel()
    gilt = ((d1 < WEIT) & ~sperre).ravel()
    if not gilt.any():
        return None
    e, n = map(int, t.split("_"))
    ox, oz = e * 1000 - 411000.0, -(n * 1000 - 5656200.0) - 2000.0
    glatt = np.zeros((N, N), bool)
    for x0, z0, x1, z1 in ASPHALT:
        a, b, c, d = (int(min(max(v, 0), N)) for v in (x0 - ox, x1 - ox, z0 - oz, z1 - oz))
        glatt[c:d, a:b] = True
    glatt = glatt.ravel()
    r = laeufe(wert, gilt & ~glatt, "")
    if (gilt & glatt).any():
        r.update(laeufe(wert, gilt & glatt, "a"))
    return r


def laeufe(wert, gilt, vor):
    """Läufe und Werte der gültigen Pixel, gepackt; vor steht am Anfang der Schlüssel"""
    i = np.nonzero(gilt)[0]
    if len(i) == 0:
        i = np.zeros(0, int)
    grenze = np.nonzero((np.diff(i) != 1) | (i[1:] % N == 0))[0] + 1
    start = np.r_[0, grenze]
    laenge = np.diff(np.r_[start, len(i)])
    if len(i) == 0:
        start, laenge = start[:0], laenge[:0]
    s = np.c_[i[start], laenge].astype("<i4").tobytes()
    v = wert[i].tobytes()
    b = lambda q: base64.b64encode(zlib.compress(q, 9)).decode()
    return {"n%ss" % vor: len(s), "n%sv" % vor: len(v), "%ss" % vor: b(s), "%sv" % vor: b(v)}


def main(tiles, ziel, *nur):
    os.makedirs(ziel, exist_ok=True)
    n = px = gr = 0
    for t in nur or sorted(os.listdir(tiles)):
        if not os.path.exists(os.path.join(tiles, t, "city.json")):
            continue
        r = kachel(tiles, t)
        if r:
            p = os.path.join(ziel, t + ".json")
            with open(p, "w") as f:
                json.dump(r, f)
            n, px, gr = n + 1, px + r["nv"] + r.get("nav", 0), gr + os.path.getsize(p)
    print("Kacheln %d, Pixel %d, %.1f MB" % (n, px, gr / 1e6))


if __name__ == "__main__":
    main(*sys.argv[1:])
