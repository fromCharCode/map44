"""Vorland zwischen Käthe-Kollwitz-Ufer und Elbe: Aussichtsbrüstung, Gartenmauer nördlich der Villa Marie, Bänke und Poller am Elberadweg, dazu Laternen und Säulenbäume.

    python vorland.py <karte/tiles>

Schreibt nach godot/assets/models/blasewitz/uferweg: die Modelle, modelle.json (wie bei den Häusern) und stuecke.json {Kachel: {baenke: [[x, z, Winkel]],
laternen: [[x, z]], laternen_weg: [x von, x bis], saeulen: [[x, z, Höhe, Kronenhalbmesser]], mauer_weg: [x, z]}}, gelesen von scripts/blasewitz_ufer.gd.

Quellen: Lage nach dem städtischen Luftbild vom März 2026 (WMS der Landeshauptstadt Dresden, Fees none) und OpenStreetMap, Gelände DGM1, Ansichten nach den unten genannten Fotos.
"""
import base64
import io
import json
import os
import sys

import numpy as np
from PIL import Image

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HIER, ".."))
from villa import UP, Rahmen, beidseits, schreibe, st, v  # noqa: E402
from lib import Netz, kasten_profil  # noqa: E402

GODOT = os.path.join(HIER, "..", "..", "..", "godot")
ZIEL = os.path.join(GODOT, "assets", "models", "blasewitz", "uferweg")
KACHEL = {"414_5656": (3000, -1800), "416_5656": (5000, -1800)}
BETON, WEG, MAUER, PFLASTER = "Altstein#a8967c", "Altstein#97908a", "Quader#988a73", "Pflaster#8f8981"
LATTE, SITZ, LEHNE, EISEN = "Glatt#40372a", "Glatt#5a5048", "Glatt#3c372f", "Gusseisen"
FOTOS = {
    "bruestung": ["Käthe-Kollwitz-Ufer, Dresden (1459).jpg (Kalispera Dell, CC BY 3.0)"],
    "gartenmauer": ["Villa Marie (Dresden) (2137).jpg (Kalispera Dell, CC BY 3.0)", "Hinweisschild in Dresden-Blasewitz (2109).jpg (Kalispera Dell, CC BY 3.0)"],
    "poller": ["Elberadweg in Dresden-Blasewitz (2097).jpg (Kalispera Dell, CC BY 3.0)"],
    "bank": ["Parkbank am Elberadweg in Dresden-Blasewitz (2103).jpg (Kalispera Dell, CC BY 3.0)", "Parkbank am Elberadweg in Dresden-Blasewitz (2105).jpg (Kalispera Dell, CC BY 3.0)"],
    "stuecke.json": ["Dresden, Käthe-Kollwitz-Ufer, Elbwiesen, 17.6.2.40-090784.jpg (Albrecht Voß, CC BY-SA 4.0)"],
}


class Gelaende:
    def __init__(self, tiles):
        self.k = {}
        for k, o in KACHEL.items():
            a = np.fromfile(os.path.join(tiles, k, "terrain.f32"), "<f4")
            self.k[k] = (o, a.reshape(2000, 2000))

    def __call__(self, x, z):
        (tx, tz), a = self.k["416_5656" if x >= 5000 else "414_5656"]
        p, q = min(max(x - tx - 0.5, 0), 1998.99), min(max(z - tz - 0.5, 0), 1998.99)
        i, j = int(p), int(q)
        f, g = p - i, q - j
        return float((a[j, i] * (1 - f) + a[j, i + 1] * f) * (1 - g) + (a[j + 1, i] * (1 - f) + a[j + 1, i + 1] * f) * g)


def wegmaske(k):
    """Anteil Weg je Rasterpunkt (0 bis 255), dieselbe Datei liest terrain.gd"""
    with open(os.path.join(GODOT, "assets", "strasse", "wege", k + ".json")) as f:
        return np.array(Image.open(io.BytesIO(base64.b64decode(json.load(f)["webp"]))).convert("RGBA"))[..., 1].astype(float)


def netze(name):
    return {f"{name}_{s}": Netz() for s in ("nah", "mittel", "fern", "kollision")}


def rahmen(p, q, ort):
    """Wandebene von p nach q, von außen gesehen links nach rechts, in Modellkoordinaten"""
    a, b = v(p[0] - ort[0], 0, p[1] - ort[1]), v(q[0] - ort[0], 0, q[1] - ort[1])
    return Rahmen(a, b - a), float(np.linalg.norm(b - a))


# ------------------------------------------------------------------------------------------------ Aussichtsbrüstung
BR = [(4395.15, -935.85), (4396.25, -940.05), (4412.70, -935.25), (4411.65, -931.05)]      # Achse, im Luftbild auf 0,2 m
DICK, HOCH, DECK = 0.36, 1.20, 0.12
FELD = (0.29, 0.98)                         # Höhe der vertieften Felder über dem Boden


def felder(L, muster, rand):
    """[(x0, x1, Art)]: P Feld mit aufliegender Platte, S fünf schmale Nischen. Alles auf die Länge L gestreckt"""
    breit = {"P": 0.96, "S": 2.06}
    k = (L - 2 * rand) / sum(breit[m] for m in muster)
    x, aus = rand, []
    for m in muster:
        b = breit[m] * k
        if m == "P":
            aus.append((x + 0.12 * k, x + b - 0.12 * k, "P"))
        else:
            aus += [(x + (0.09 + 0.40 * i) * k, x + (0.09 + 0.40 * i + 0.21) * k, "S") for i in range(5)]
        x += b
    return aus


def seite(n, R, L, y0, y1, boden, loch, s):
    """Eine Ansicht der Brüstung: Fläche mit eingelassenen Feldern"""
    f = st(0.45, 0.0)
    if s == 2:
        n.vieleck(BETON, [R.p(0, y0), R.p(L, y0), R.p(L, y1), R.p(0, y1)], f, None, R.a)
        return
    a, b = boden + FELD[0], boden + FELD[1]
    xs = [0.0] + [x for q in loch for x in q[:2]] + [L]
    n.vieleck(BETON, [R.p(0, y0), R.p(L, y0), R.p(L, a), R.p(0, a)], f, None, R.a)
    n.vieleck(BETON, [R.p(0, b), R.p(L, b), R.p(L, y1), R.p(0, y1)], f, None, R.a)
    for x0, x1 in zip(xs[::2], xs[1::2]):
        n.vieleck(BETON, [R.p(x0, a), R.p(x1, a), R.p(x1, b), R.p(x0, b)], f, None, R.a)
    for x0, x1, art in loch:
        t = 0.045 if art == "P" else 0.11
        g = st(0.75, 0.0, 0.8 if art == "P" else 0.55)
        n.vieleck(BETON, [R.p(x0, a, t), R.p(x1, a, t), R.p(x1, b, t), R.p(x0, b, t)], g, None, R.a)
        for q, w in (([(x0, a, 0), (x1, a, 0), (x1, a, t), (x0, a, t)], UP), ([(x0, b, t), (x1, b, t), (x1, b, 0), (x0, b, 0)], -UP),
                     ([(x0, a, 0), (x0, a, t), (x0, b, t), (x0, b, 0)], R.u), ([(x1, a, t), (x1, a, 0), (x1, b, 0), (x1, b, t)], -R.u)):
            n.vieleck(BETON, [R.p(*p) for p in q], g, None, w)
        if art == "P" and s == 0:
            m = 0.115
            n.quader(BETON, R.p((x0 + x1) / 2, (a + b) / 2, t - 0.0175), (x1 - x0 - 2 * m, b - a - 2 * m, 0.035), R.u, farbe=st(0.6, 0.0), ohne=("-z",))


def bruestung(H):
    """Winkelförmige Brüstung aus Kunststein am Rand der Elbwiese, Lothringer Weg. ANNAHME: Westhälfte der langen Wand spiegelgleich zur Osthälfte, Wasserseite wie die Landseite"""
    ort = (4404.4, 0.0, -937.0)
    o2 = (ort[0], ort[2])
    N = netze("bruestung")
    P = [np.array(p) for p in BR]
    boden = float(np.mean([H(*p) for p in BR]))
    y0, y1 = boden - 0.45, boden + HOCH - DECK
    lang = ["P", "P", "P", "S", "P", "S", "P", "S", "P", "S", "P", "P", "P"]
    for s, st_ in enumerate(("nah", "mittel", "fern")):
        n = N["bruestung_" + st_]
        for i, muster in enumerate((["P"] * 4, lang, ["P"] * 4)):
            p, q = P[i], P[i + 1]
            u = (q - p) / np.linalg.norm(q - p)
            w = np.array([u[1], -u[0]])                                 # links der Laufrichtung: Wasserseite
            d, k = w * DICK / 2, u * DICK / 2
            a0, a1 = (p - k, q + k) if i == 1 else (p, q)
            # Wasserseite von Ost nach West gesehen, Landseite von West nach Ost
            R, L = rahmen(a1 + d, a0 + d, o2)
            seite(n, R, L, y0, y1, boden, felder(L, muster[::-1], 0.26), s)
            b0, b1 = (p + k, q - k) if i == 1 else (p, q)
            R, L = rahmen(b0 - d, b1 - d, o2)
            seite(n, R, L, y0, y1, boden, felder(L, muster, 0.20), s)
            if i != 1:                                                  # Kopfseite am freien Ende
                e, g = (p, -1) if i == 0 else (q, 1)
                R, L = rahmen(e + d * -g * -1, e - d * -g * -1, o2) if g > 0 else rahmen(e - d, e + d, o2)
                n.vieleck(BETON, [R.p(0, y0), R.p(L, y0), R.p(L, y1), R.p(0, y1)], st(0.45, 0.0), None, None, True)
            # Deckplatte mit gebrochener Kante, steht 7 cm über
            R, L = rahmen(p, q, o2)
            e0, e1 = (-DICK / 2 - 0.07, L + DICK / 2 + 0.07) if i == 1 else ((-0.07, L - DICK / 2 - 0.07) if i == 0 else (DICK / 2 + 0.07, L + 0.07))
            h = DICK / 2 + 0.07
            profil = [(-h, 0), (h, 0), (h, DECK - 0.025), (h - 0.025, DECK), (-h + 0.025, DECK), (-h, DECK - 0.025)] if s == 0 else [(-h, 0), (h, 0), (h, DECK), (-h, DECK)]
            n.stab(BETON, R.p(e0, y1), R.p(e1, y1), profil, farbe=st(0.6, 0.0))
            if s < 2:                                                   # Sockelstreifen
                R, L = rahmen(p, q, o2)
                beidseits(n, BETON, R, *((-DICK / 2 - 0.03, L + DICK / 2 + 0.03) if i == 1 else (0.0, L)), y0, boden + 0.15, DICK / 2 + 0.03, st(0.7, 0.0))
        # befestigter Streifen an der Landseite, folgt dem Gelände
        R, L = rahmen(P[1], P[2], o2)
        streifen(n, R, H, ort, 0.2, L - 0.2, -DICK / 2 - 1.25, -DICK / 2, (1.0, 3.0, 17.0)[s])
        R, L = rahmen(P[0], P[1], o2)
        streifen(n, R, H, ort, 0.0, L - 0.2, -DICK / 2 - 1.05, -DICK / 2, (1.0, 2.1, 5.0)[s])
    for i in range(3):
        R, L = rahmen(P[i], P[i + 1], o2)
        beidseits(N["bruestung_kollision"], "Stein", R, -DICK / 2, L + DICK / 2, y0, boden + HOCH, DICK / 2)
    return ort, N


def streifen(n, R, H, ort, x0, x1, t0, t1, schritt, stoff=WEG, hub=0.03):
    """Flacher Belag über dem Gelände, Rand 12 cm tief"""
    k = max(1, round((x1 - x0) / schritt))
    xs = [x0 + (x1 - x0) * i / k for i in range(k + 1)]
    h = lambda x, t: max(H(*(R.p(x, 0, t + d)[[0, 2]] + (ort[0], ort[2]))) for d in (-0.2, 0.0, 0.2)) + hub          # noqa: E731
    P = [[R.p(x, h(x, t), t) for t in (t0, t1)] for x in xs]
    f = st(0.6, 0.0)
    for (a, b), (c, d) in zip(P, P[1:]):
        for q in ([a, b, c], [c, b, d]):
            m = np.cross(q[1] - q[0], q[2] - q[0])
            n.vieleck(stoff, q if m[1] > 0 else q[::-1], f)
        n.vieleck(stoff, [a - UP * 0.12, c - UP * 0.12, c, a], f, None, None, True)
    for a, b in (P[0], P[-1]):
        n.vieleck(stoff, [a - UP * 0.12, b - UP * 0.12, b, a], f, None, None, True)


# ------------------------------------------------------------------------------------------------ Gartenmauer nördlich der Villa Marie
MZ = [(5480.95, -216.10), (5480.10, -218.35), (5477.00, -224.65), (5470.95, -235.55), (5467.85, -242.65), (5464.05, -251.35), (5459.30, -246.20), (5454.50, -241.05)]
KRONE = [-0.35, -0.35, -0.85, -0.85, -0.90, -0.95, -0.45]      # je Stück, in Metern der Karte


def gartenmauer(H):
    """Sandsteinmauer der Gärten zwischen Villa Marie und Zufahrt am Elberadweg, oben dunkler Lattenzaun, am Südende ein Pfeiler. Das Stück an der Zufahrt folgt im Luftbild der Gartengrenze. ANNAHME: Es sieht aus wie die Wegseite"""
    ort = (5475.5, 0.0, -232.0)
    o2 = (ort[0], ort[2])
    N = netze("gartenmauer")
    D = 0.25
    for s, st_ in enumerate(("nah", "mittel", "fern")):
        n = N["gartenmauer_" + st_]
        for i, (p, q) in enumerate(zip(MZ, MZ[1:])):
            R, L = rahmen(p, q, o2)
            top = KRONE[i]
            fuss = min(H(*(np.array(p) * (1 - f) + np.array(q) * f)) for f in (0, 0.5, 1)) - 1.0
            beidseits(n, MAUER, R, -0.05, L + D * 0.9, fuss, top - 0.10, D, st(0.5, 1.0))
            beidseits(n, MAUER, R, -0.05, L + D * 0.9, top - 0.10, top, D + 0.03, st(0.6, 0.0))
            if s == 2:
                beidseits(n, LATTE, R, 0.0, L, top + 0.08, top + 1.25, 0.02)
                continue
            for y in (0.30, 0.98):                                      # Riegel an der Gartenseite
                n.quader(LATTE, R.p(L / 2, top + y, 0.05), (L, 0.09, 0.05), R.u)
            if s == 1:
                beidseits(n, LATTE, R, 0.0, L, top + 0.08, top + 1.22, 0.015)
            else:
                m = max(1, int(L / 0.125))
                for k in range(m):
                    x = L * (k + 0.5) / m
                    n.quader(LATTE, R.p(x, top + 0.66 + 0.02 * (k % 3 == 0), 0.0), (0.095, 1.18, 0.024), R.u, ohne=("-y",))
            for x in np.linspace(0.2, L - 0.1, max(2, round(L / 2.4) + 1)):
                n.quader(LATTE, R.p(x, top + 0.58, 0.12), (0.09, 1.16, 0.09), R.u, ohne=("-y",))
        # Pfeiler am Anfang
        R, L = rahmen(MZ[0], MZ[1], o2)
        y = KRONE[0] + 0.45
        beidseits(n, MAUER, R, -0.55, 0.25, H(*MZ[0]) - 1.4, y - 0.14, 0.40, st(0.45, 1.0))
        beidseits(n, MAUER, R, -0.61, 0.31, y - 0.14, y, 0.46, st(0.6, 0.0))
    for i, (p, q) in enumerate(zip(MZ, MZ[1:])):
        R, L = rahmen(p, q, o2)
        beidseits(N["gartenmauer_kollision"], "Stein", R, 0, L, KRONE[i] - 2.6, KRONE[i] + 1.2, D)
    return ort, N


# ------------------------------------------------------------------------------------------------ Poller und Verbotsschild
PO_ = [(5457.9, -265.7), (5455.6, -268.5), (5453.3, -271.3)]
SCHILD_ = (5451.2, -273.9)


def am_rand(p, a, frei=0.25):
    """Punkt in Richtung a (weg vom Weg) aus der Wegfläche hinausschieben"""
    (tx, tz), g = KACHEL["416_5656"], wegmaske("416_5656")
    for s in np.arange(-1.5, 4.0, 0.1):
        x, z = p[0] + a[0] * s - tx - 0.5, p[1] + a[1] * s - tz - 0.5
        i, j = int(x), int(z)
        f, h = x - i, z - j
        if (g[j, i] * (1 - f) + g[j, i + 1] * f) * (1 - h) + (g[j + 1, i] * (1 - f) + g[j + 1, i + 1] * f) * h < 110 and s > -1.4:
            return round(p[0] + a[0] * (s + frei), 2), round(p[1] + a[1] * (s + frei), 2)
    return p


def poller(H):
    """Drei Poller und Verbotsschild am Rand des Elberadwegs, wo er die Zufahrt verlässt. ANNAHME: Ort auf rund 2 m aus dem Standort des Fotos"""
    ort = (5455.0, 0.0, -269.5)
    PO, SCHILD = [am_rand(p, (0.77, -0.63)) for p in PO_], am_rand(SCHILD_, (0.77, -0.63))
    print("Poller", PO, SCHILD)
    N = netze("poller")
    for s, st_ in enumerate(("nah", "mittel", "fern")):
        n = N["poller_" + st_]
        for x, z in PO:
            c = v(x - ort[0], H(x, z), z - ort[2])
            if s == 0:
                n.rohr(EISEN, [c - UP * 0.2, c + UP * 0.93], 0.045, 10, enden=False)
                for h, r in ((0.02, 0.075), (0.70, 0.058), (0.80, 0.058), (0.90, 0.050)):
                    n.rohr(EISEN, [c + UP * h, c + UP * (h + 0.05)], r, 10)
            else:
                n.quader(EISEN, c + UP * 0.45, (0.09, 0.98, 0.09))
        x, z = SCHILD
        c = v(x - ort[0], H(x, z), z - ort[2])
        n.rohr("Rinne", [c - UP * 0.2, c + UP * 2.45], 0.03, (8, 5, 3)[s], enden=False)
        # Scheibe quer zum Weg, Vorderseite zur Zufahrt
        a = np.array([0.63, 0.0, 0.776])
        u = np.cross(UP, a)
        m = c + UP * 2.15 + a * 0.045
        k = (20, 12, 6)[s]
        kreis = lambda r, t: [m + a * t + (u * np.cos(w) + UP * np.sin(w)) * r for w in np.linspace(0, 2 * np.pi, k, endpoint=False)]          # noqa: E731
        n.vieleck("Reklamerot", kreis(0.30, 0.0), n=a)
        n.vieleck("Reklameweiss", kreis(0.225, 0.004), n=a)
        n.vieleck("Eisengrau", kreis(0.30, -0.01)[::-1], n=-a)
        if s == 0:
            n.quader("Schildschwarz", m + a * 0.007 - UP * 0.035, (0.20, 0.055, 0.004), u)
            n.quader("Schildschwarz", m + a * 0.007 + UP * 0.02, (0.11, 0.055, 0.004), u)
    for x, z in PO + [SCHILD]:
        N["poller_kollision"].quader("Stein", v(x - ort[0], H(x, z) + 0.45, z - ort[2]), (0.1, 1.0, 0.1))
    return ort, N


# ------------------------------------------------------------------------------------------------ Bank am Elberadweg
def bank():
    """Bank mit drei Sitz- und zwei Lehnenbohlen auf einem Fleck Granitpflaster, der bis an den Wegrand reicht. Nullpunkt am Wegrand, -z zeigt zum Weg"""
    N = netze("bank")
    for s, st_ in enumerate(("nah", "mittel", "fern")):
        n = N["bank_" + st_]
        n.quader(PFLASTER, v(0, -0.12, 0.72), (2.25, 0.32, 1.44), farbe=st(0.6, 1.0), ohne=("-y",))
        if s == 2:
            n.quader(SITZ, v(0, 0.47, 1.05), (1.9, 0.05, 0.44))
            n.quader(LEHNE, v(0, 0.76, 1.33), (1.9, 0.30, 0.05))
            continue
        for i in range(3):
            n.quader(SITZ, v(0, 0.47 + 0.008 * (2 - i), 0.88 + 0.16 * i), (1.90, 0.045, 0.135))
        neig = np.array([0.0, 0.97, 0.24])
        for y, z, b in ((0.66, 1.315, 0.13), (0.845, 1.36, 0.16)):
            n.quader(LEHNE, v(0, y, z), (1.90, b, 0.04), uy=neig)
        for x in (-0.66, 0.66):
            n.quader(EISEN, v(x, 0.22, 0.95), (0.07, 0.46, 0.07), ohne=("-y",))
            n.quader(EISEN, v(x, 0.22, 1.24), (0.07, 0.46, 0.07), ohne=("-y",))
            n.quader(EISEN, v(x, 0.425, 1.05), (0.07, 0.05, 0.46))
            n.stab(EISEN, v(x, 0.40, 1.27), v(x, 0.92, 1.405), kasten_profil(0.06, 0.05), (1, 0, 0))
    k = N["bank_kollision"]
    k.quader("Stein", v(0, 0.24, 1.05), (1.9, 0.50, 0.46))
    k.quader("Stein", v(0, 0.72, 1.34), (1.9, 0.44, 0.08))
    return N


def bankorte(tiles, H):
    """Bänke der Karte am Elberadweg, an den Wegrand gerückt und zum Weg gedreht"""
    aus = {}
    for k, (tx, tz) in KACHEL.items():
        g = wegmaske(k)
        with open(os.path.join(tiles, k, "city.json")) as f:
            props = json.load(f)["props"]
        for p in props:
            x, z = p[0], p[1]
            if p[3] != "bench" or not (4300 < x < 5400 and z < -380 and (x > 5040 or z < -980) and z > -1190):
                continue
            X, Z = int(x - tx), int(z - tz)
            ys, xs = np.nonzero(g[Z - 9:Z + 10, X - 9:X + 10] > 127)
            w = np.c_[xs - 9 + 0.5 + X + tx - x, ys - 9 + 0.5 + Z + tz - z]
            r = np.hypot(*w.T)
            if not len(w) or r.min() > 2.5:
                continue
            nah = w[r.argmin()]                                             # nächster Punkt des Wegs, nur seine Umgebung zählt: Daneben laufen oft Trampelpfade
            w = w[np.hypot(*(w - nah).T) < 3.0]
            lang = np.linalg.eigh(np.cov((w - w.mean(0)).T))[1][:, 1]
            quer = np.array([-lang[1], lang[0]])
            quer = quer if w[np.hypot(*w.T).argsort()[:6]].mean(0) @ quer > 0 else -quer      # von der Bank zum Weg
            q = np.sort(w[np.abs(w @ lang) < 1.6] @ quer)
            q = q[q > -0.6]
            rand = float(q[:2].mean()) - 0.5
            c = np.array([x, z]) + quer * rand
            aus.setdefault(k, []).append([round(float(c[0]), 2), round(float(c[1]), 2), round(float(np.arctan2(-quer[0], -quer[1])), 3), x, z])
    return aus


# ------------------------------------------------------------------------------------------------ Laternen und Bäume
# Maste an der Südseite des Käthe-Kollwitz-Ufers, Meter entlang der Achse ab x 4060. Im Luftbild an Kopf und Schatten abgelesen, unter Baumkronen (+) gleichmäßig ergänzt
MASTE = [17, 54, 91, 137, 190, 230, 270, 309, 348.5, 386, 430, 473.5, 522, 569, 605, 652, 699, 743, 786.6, 830.5, 877, 921, 969.7]
QUER = 5.6
# Schmale Säulenbäume am Wiesenrand: Orte und Kronenbreite aus dem Luftbild, Höhen aus der Schattenlänge gegen die Laternenmaste. Die ersten beiden fehlen in der Karte
SAEULEN = [[4910.4, -713.1, 14.0, 1.5], [4926.3, -701.5, 12.0, 1.3], [4410.5, -922.1, 17.0, 2.3], [4390.8, -927.8, 16.0, 2.2]]


def laternen(tiles):
    with open(os.path.join(tiles, "414_5656", "city.json")) as f:
        wege = [r["pts"] for r in json.load(f)["roads"] if r.get("name") == "Käthe-Kollwitz-Ufer" and len(r["pts"]) > 10 and r["pts"][-1][0] > 4900]
    P = np.array([q[:2] for q in wege[0]], float)
    P = P[P[:, 0] > 4060]
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    ort = lambda l: np.array([np.interp(l, s, P[:, i]) for i in (0, 1)])          # noqa: E731
    aus = []
    for l in MASTE:
        d = ort(l + 1) - ort(l - 1)
        d /= np.hypot(*d)
        aus.append([round(float(w), 2) for w in ort(l) + np.array([-d[1], d[0]]) * QUER])
    return aus


def main():
    tiles = sys.argv[1]
    H = Gelaende(tiles)
    os.makedirs(ZIEL, exist_ok=True)
    verz, man = {}, []
    for name, fn, kachel in (("bruestung", bruestung, "414_5656"), ("gartenmauer", gartenmauer, "416_5656"), ("poller", poller, "416_5656"), ("bank", None, None)):
        ort, N = fn(H) if fn else ((0, 0, 0), bank())
        if fn:                                                              # Höhen im Modell zählen ab dem Gelände am Nullpunkt
            ort = (ort[0], round(H(ort[0], ort[2]), 3), ort[2])
            for n in N.values():
                for l in n.teile.values():
                    for q in l:
                        q[0][:, 1] -= ort[1]
        schreibe(os.path.join(ZIEL, name + ".glb"), N, {"ort": list(ort)})
        if kachel:
            verz.setdefault(kachel, []).append({"datei": name, "ort": list(ort), "weg": []})
        man.append({"file": name + ".glb", "bau": " ".join((fn or bank).__doc__.split()), "tris": {k.split("_")[-1]: n.dreiecke() for k, n in N.items()},
                    "materials": sorted({m for n in N.values() for m in n.teile}), "script": "tools/blasewitz/ufer/vorland.py", "fotos": FOTOS[name],
                    "quellen": "Gelände DGM1: © GeoSN, dl-de/by-2-0. Lage nach dem Luftbild der Landeshauptstadt Dresden und © OpenStreetMap-Mitwirkende (ODbL). Nach den genannten Fotos nachgebaut, keine Bilder enthalten"})
    baenke = bankorte(tiles, H)
    st_ = {k: {"baenke": baenke.get(k, [])} for k in KACHEL}
    st_["414_5656"].update(laternen=laternen(tiles), laternen_weg=[4075.0, 5000.0], saeulen=SAEULEN, mauer_weg=[4395.55, -935.91])
    man.append({"file": "stuecke.json", "inhalt": "Orte der Bänke am Elberadweg, Laternen und Säulenbäume am Käthe-Kollwitz-Ufer", "script": "tools/blasewitz/ufer/vorland.py", "fotos": FOTOS["stuecke.json"],
                "quellen": "Luftbild der Landeshauptstadt Dresden vom März 2026, © OpenStreetMap-Mitwirkende (ODbL)"})
    for nm, d in (("modelle.json", verz), ("stuecke.json", st_), ("MANIFEST.json", man)):
        with open(os.path.join(ZIEL, nm), "w") as f:
            json.dump(d, f, indent=1, ensure_ascii=False)
    print({k: len(w["baenke"]) for k, w in st_.items()}, len(st_["414_5656"]["laternen"]), "Laternen")


if __name__ == "__main__":
    main()
