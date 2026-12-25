"""Großer Gasbehälter von Hans Erlwein in Dresden-Reick (1908), heutiger Zustand: oben offen, das Dach fehlt seit 1998.

Mitte, Halbmesser, Krone, Türme, Innenboden und Böschung aus DOM1 und LoD2, Höhen und Achsen aus einem eingemessenen Foto (Restfehler 2 Bildpunkte).
72 Grad je Feld: ein Treppenturm und fünf Fensterachsen im Abstand von 11 Grad. Nullpunkt: Mitte des Behälters, Höhen absolut.
"""
import os

import numpy as np

from rund import AUSSEN, ZIEL, Netz, Rahmen, achsen, biege, drehe, feld, flach, innen, leiste, st, teile, v
from bau import UP, dreh, eck, leibung
from lib import kasten_profil, schreibe

R0 = 33.0                                 # Vorderkante der Lisenen
GRAD = np.radians(1.0) * R0               # Bogenlänge je Grad
W0 = np.radians(54.42)                    # Turm mit der Messuhr, Südosten
ACHSEN = [14.0, 25.0, 36.0, 47.0, 58.0]
FENSTER = [(33.06, 35.68), (27.81, 30.41), (22.67, 25.29), (17.66, 20.16)]
TURMFENSTER = [47.70, 42.82, 38.03, 33.09, 27.92, 22.93, 18.01]          # Oberkanten
WAND = 0.42                               # Innenseite hinter der Lisenenflucht
FRONT, BASIS = 38.16, 38.35               # Turmfront oben und am breiteren Fuß
STUETZEN = [(3900.5, 2805.0, 12.4), (3896.5, 2804.5, 12.5), (3901.5, 2810.0, 12.5), (3897.5, 2814.5, 12.4), (3899.5, 2815.5, 12.5), (3896.5, 2817.5, 12.4), (3894.5, 2823.5, 12.4),
            (3893.5, 2827.0, 11.8), (3892.5, 2829.5, 11.6), (3940.5, 2805.5, 13.1), (3937.5, 2802.5, 12.0), (3949.5, 2818.5, 11.6)]
MITTE = (3919.80, 2823.00)
GRUBE = [(-16.3, -17.5), (-0.8, -13.0), (-1.1, 1.0), (-8.3, 9.0), (-23.6, 3.5)]          # 0,8 m hoch, das Gelände senkt loschwitz.gd ab
KANTE = [(9.2, -31.05), (6.2, -20.0), (3.2, -12.0), (2.2, 2.0), (-1.3, 10.0), (-1.8, 32.33)]          # Ostrand des Innenbodens auf 8,5 m
ZIFFERN = {"0": [[(.5, 1), (.15, .75), (.15, .25), (.5, 0), (.85, .25), (.85, .75), (.5, 1)]], "1": [[(.25, .75), (.55, 1), (.55, 0)]],
           "2": [[(.15, .78), (.35, 1), (.70, 1), (.85, .75), (.15, 0), (.88, 0)]], "3": [[(.15, 1), (.82, 1), (.48, .60), (.85, .35), (.65, 0), (.15, .08)]],
           "4": [[(.70, 0), (.70, 1), (.12, .30), (.92, .30)]], "5": [[(.82, 1), (.22, 1), (.18, .55), (.65, .60), (.85, .32), (.62, 0), (.15, .06)]],
           "6": [[(.75, 1), (.30, .60), (.15, .25), (.50, 0), (.85, .25), (.55, .52), (.18, .32)]], "7": [[(.12, 1), (.88, 1), (.40, 0)]],
           "8": [[(.5, .54), (.2, .77), (.5, 1), (.8, .77), (.5, .54), (.15, .27), (.5, 0), (.85, .27), (.5, .54)]]}


def rau(x, y):
    """Vorsatzbeton: nach unten hin dunkler und fleckiger"""
    return st(float(np.interp(y, [4, 20, 40, 52], [0.75, 0.60, 0.40, 0.25])), 0.0)


def glatt(x, y):
    return st(float(np.interp(y, [4, 9, 16, 39, 47], [0.75, 0.50, 0.40, 0.30, 0.45])), 0.0)


def oeffnungen(tor):
    """Alle Löcher eines Feldes: große Fenster, Lichtband, kleine Fenster, Tor"""
    gross = [eck(a * GRAD - 1.125, a * GRAD + 1.125, u, o) for a in ACHSEN for u, o in FENSTER]
    band = [eck((36 + k * 11 / 3) * GRAD - 0.355, (36 + k * 11 / 3) * GRAD + 0.355, 41.51, 44.81) for k in range(-7, 8)]
    klein = [eck((36 + (k + .5) * 5.5) * GRAD - 0.73, (36 + (k + .5) * 5.5) * GRAD + 0.73, 11.22, 12.90) for k in range(-5, 5) if not (tor and k in (-3, -2))]
    t = [eck(25 * GRAD - 2.375, 25 * GRAD + 2.375, 3.0, 12.95)] if tor else []
    return gross, band, klein, t


def rahmen_rot(n, o, t):
    """Verbliebener Stahlrahmen in der Leibung"""
    (x0, y1), (x1, _), y0 = o["oben"][0], o["oben"][-1], o["yb"]
    for x, y, b, h in ((x0 + .035, (y0 + y1) / 2, .07, y1 - y0), (x1 - .035, (y0 + y1) / 2, .07, y1 - y0), ((x0 + x1) / 2, y1 - .035, x1 - x0 - .14, .07), ((x0 + x1) / 2, y0 + .035, x1 - x0 - .14, .07)):
        n.quader("Rotbraun", v(x, y, -t), (b, h, 0.06), farbe=(0.9, 0, 0.5, 1))


def mantel(stufe, tor):
    n = Netz()
    gross, band, klein, torloch = oeffnungen(tor)
    ecken = [e * GRAD for a in ACHSEN for e in (a - 4, a + 4)]
    schritt = [1.6, 2.9, 6.0][stufe]
    a0, a1 = 6.0 * GRAD, 66.0 * GRAD
    xs = teile(a0, a1, schritt, ecken)
    # Unterbau mit den kleinen Fenstern, 15 cm vor der Lisenenflucht
    feld(n, "BetonErl", AUSSEN, xs, 3.0, 14.9, klein + torloch, glatt, t=-0.15)
    stuecke = [xs] if not tor else [[x for x in xs if x < torloch[0]["oben"][0][0]] + [torloch[0]["oben"][0][0]], [torloch[0]["oben"][-1][0]] + [x for x in xs if x > torloch[0]["oben"][-1][0]]]
    if stufe < 2:
        for s in stuecke:
            leiste(n, "BetonErl", s, [(0.13, 7.35), (0.24, 7.42), (0.24, 7.60), (0.13, 7.72)], st(0.7, 0.0), True)
    leiste(n, "BetonErl", xs, [(0.15, 14.9), (0.0, 15.05)], st(0.6, 0.0))
    # Hauptzone: glatte Bänder unten und oben, raue Lisenen, dazwischen vertiefte Felder
    feld(n, "BetonErl", AUSSEN, xs, 15.05, 16.5, (), glatt)
    feld(n, "BetonErl", AUSSEN, xs, 36.95, 38.75, (), glatt)
    for l, r in zip([a0] + ecken[1::2], ecken[0::2] + [a1]):
        feld(n, "BetonErlRau", AUSSEN, [x for x in xs if l - 1e-4 <= x <= r + 1e-4], 16.5, 36.95, (), rau)
    for i, a in enumerate(ACHSEN):
        l, r = ecken[2 * i], ecken[2 * i + 1]
        o = eck(l, r, 16.5, 36.95)
        o["oben"] = [(x, 36.95) for x in xs if l - 1e-4 <= x <= r + 1e-4]
        if stufe < 2:
            leibung(n, "BetonErl", AUSSEN, o, 0.12, st(0.5, 0.0, 0.8))
        feld(n, "BetonErl", AUSSEN, [x for x, _ in o["oben"]], 16.5, 36.95, gross[4 * i:4 * i + 4], glatt, t=0.12 if stufe < 2 else 0.0)
    # Lichtband
    xb = teile(a0, a1, schritt)
    if stufe == 0:
        nischen = [eck(o["oben"][0][0] - 0.28, o["oben"][-1][0] + 0.28, 41.15, 45.25) for o in band]
        feld(n, "BetonErl", AUSSEN, xb, 38.75, 46.0, nischen, glatt, t=-0.12)
        for o, f in zip(band, nischen):
            leibung(n, "BetonErl", AUSSEN, f, 0.08, st(0.5, 0.0, 0.8), t=-0.12)
            feld(n, "BetonErl", AUSSEN, [f["oben"][0][0], f["oben"][-1][0]], 41.15, 45.25, [o], glatt, t=-0.04)
    else:
        feld(n, "BetonErl", AUSSEN, xb, 38.75, 46.0, band, glatt, t=-0.12)
    # Leibungen und Reste der Stahlrahmen
    if stufe < 2:
        for l, t in ((gross, 0.12), (band, -0.04 if stufe == 0 else -0.12), (klein, -0.15), (torloch, -0.15)):
            for o in l:
                leibung(n, "BetonErl", AUSSEN, o, WAND - t, st(0.55, 0.0, 0.75), t=t)
                if stufe == 0 and l is not torloch:
                    rahmen_rot(n, o, WAND - 0.06)
    # Innenseite über das ganze Feld samt der Wand hinter dem Turm
    I = innen(WAND)
    spiegel = [eck(-o["oben"][-1][0], -o["oben"][0][0], o["yb"], o["oben"][0][1]) for o in gross + band + klein + torloch]
    feld(n, "BetonErlRau", I, [-x for x in teile(0.0, 72 * GRAD, schritt)[::-1]], 3.0, 45.6, spiegel, lambda x, y: st(0.65, 0.0, 0.85))
    if stufe < 2:
        for w in (8.0, 19.5, 30.5, 41.5, 52.5, 64.0):
            n.quader("BetonErlRau", v(w * GRAD, 24.6, -WAND - 0.16), (1.0, 41.8, 0.36), farbe=st(0.6, 0.0, 0.85), ohne=("+z", "+y", "-y"))
    if tor:
        x = 25 * GRAD
        for s in (-1, 1):
            n.quader("Wellblech", v(x + s * 1.18, 5.65, 0.0), (2.32, 3.75, 0.10), farbe=st(0.45, 0.0))
        for y in (7.60, 9.30, 11.0, 12.7):
            n.quader("Rotbraun", v(x, y, -0.25), (4.75, 0.24, 0.16), farbe=(0.8, 0, 0.5, 1))
    return n


def ziffern(n, text, x, y, h, z):
    b = h * 0.62
    for i, c in enumerate(text):
        x0 = x + (i - len(text) / 2) * b * 1.25 + b * 0.125
        for zug in ZIFFERN[c]:
            for (xa, ya), (xb, yb) in zip(zug[:-1], zug[1:]):
                n.stab("Schwarz", v(x0 + xa * b, y + (ya - .5) * h, z), v(x0 + xb * b, y + (yb - .5) * h, z), kasten_profil(h * 0.13, 0.02), (0, 0, 1), enden=False, farbe=(1, 0, 0.5, 1))


def messuhr(n, stufe):
    """Anzeige des Füllstands: 0 oben, 80 links, rechts herum"""
    y, z = 12.82, BASIS
    seg = [48, 24, 12][stufe]
    a = np.arange(seg) * 2 * np.pi / seg
    kreis = lambda r, t: [v(np.cos(w) * r, y + np.sin(w) * r, z + t) for w in a]          # noqa: E731
    n.vieleck("PutzHell", kreis(2.12, 0.10), st(0.55, 0.0), None, v(0, 0, 1))
    ring = [kreis(2.27, 0.0), kreis(2.27, 0.20), kreis(2.10, 0.20), kreis(2.10, 0.10)]
    for A, B in list(zip(ring[:-1], ring[1:]))[:1 if stufe == 2 else 3]:
        for i in range(seg):
            j = (i + 1) % seg
            n.vieleck("Rahmengelb", [A[i], A[j], B[j], B[i]], (1, 0, 0.5, 1))
    if stufe == 2:
        return
    w = np.radians(90 - 40)
    d = v(np.cos(w), np.sin(w), 0)
    m = v(0, y, z + 0.17)
    n.stab("Schwarz", m - d * 0.80, m + d * 1.80, kasten_profil(0.09, 0.03), (0, 0, 1), farbe=(1, 0, 0.5, 1))
    for r, b in ((1.45, 0.24), (-0.70, 0.30)):
        q = np.cross(v(0, 0, 1), d)
        n.vieleck("Schwarz", [m + d * (r - .25) + v(0, 0, .02), m + d * r - q * b / 2 + v(0, 0, .02), m + d * (r + .25) + v(0, 0, .02), m + d * r + q * b / 2 + v(0, 0, .02)], (1, 0, 0.5, 1))
    if stufe == 1:
        return
    for k in range(0, 81):
        w = np.radians(90 - 5 - 3.23 * k)
        d = v(np.cos(w), np.sin(w), 0)
        l = 0.24 if k % 5 == 0 else 0.13
        n.stab("Schwarz", v(0, y, z + 0.105) + d * (2.05 - l), v(0, y, z + 0.105) + d * 2.05, kasten_profil(0.05 if k % 5 == 0 else 0.028, 0.012), (0, 0, 1), enden=False, farbe=(1, 0, 0.5, 1))
        if k % 5 == 0:
            ziffern(n, str(k), d[0] * 1.60, y + d[1] * 1.60, 0.27, z + 0.11)


def turm(stufe, uhr, mast):
    """Treppenturm, eben gebaut: x quer, z Abstand von der Behältermitte"""
    n = Netz()
    b, h, hinten = 3.85, 4.05, 32.3
    vorn = Rahmen(v(0, 0, FRONT), v(1, 0, 0))
    loecher = [eck(-0.675, 0.675, y - 1.55, y) for y in TURMFENSTER]
    if stufe == 2:
        feld(n, "BetonErlRau", vorn, [-b, b], 15.36, 52.2, (), rau)
        for o in loecher[1:]:
            n.vieleck("Dunkel", [vorn.p(x, y, -0.03) for x, y in ((-.675, o["yb"]), (.675, o["yb"]), (.675, o["oben"][0][1]), (-.675, o["oben"][0][1]))], (1, 0, 0.5, 1))
    else:
        ys = [15.36, 44.25, 52.2]
        for s in (-1, 1):
            feld(n, "BetonErl", vorn, sorted((s * b, s * 3.40)), ys[0], ys[1], (), glatt)
        feld(n, "BetonErlRau", vorn, [-3.40, 3.40], ys[0], ys[1], loecher[1:], rau)
        feld(n, "BetonErl", vorn, [-b, b], ys[1], ys[2], loecher[:1], glatt)
        for i, o in enumerate(loecher):
            t = 0.14 if i == 0 else 0.38          # das oberste Fenster ist zugesetzt
            leibung(n, "BetonErl", vorn, o, t, st(0.5, 0.0, 0.75))
            n.vieleck("BetonErl" if i == 0 else "Dunkel", [vorn.p(x, y, t) for x, y in ((-.675, o["yb"]), (.675, o["yb"]), (.675, o["oben"][0][1]), (-.675, o["oben"][0][1]))], st(0.3, 0.0))
    for o, u in ((v(b, 0, FRONT), v(0, 0, -1)), (v(-b, 0, hinten), v(0, 0, 1))):
        feld(n, "BetonErlRau", Rahmen(o, u), [0, FRONT - hinten], 15.2, 52.2, (), rau)
    # Rückseite über der Krone mit der roten Tür zum Umgang
    zurueck = Rahmen(v(b, 0, hinten), v(-1, 0, 0))
    tuer = [eck(5.4, 6.4, 47.35, 49.25)] if stufe < 2 else []
    feld(n, "BetonErlRau", zurueck, [0, 2 * b], 45.4, 52.2, tuer, rau)
    for o in tuer:
        leibung(n, "BetonErl", zurueck, o, 0.12, st(0.5, 0.0, 0.8))
        n.vieleck("Rotholz", [zurueck.p(x, y, 0.12) for x, y in ((5.4, 47.35), (6.4, 47.35), (6.4, 49.25), (5.4, 49.25))], (1, 0, 0.5, 1))
    # Zeltdach
    e = [v(-b - .06, 52.2, FRONT + .06), v(b + .06, 52.2, FRONT + .06), v(b + .06, 52.2, hinten - .06), v(-b - .06, 52.2, hinten - .06)]
    s = v(0, 52.8, (FRONT + hinten) / 2)
    for i in range(4):
        p, q = e[i], e[(i + 1) % 4]
        n.vieleck("Dachbahn", [p, q, s], st(0.5, 0.0))
        if stufe < 2:
            n.vieleck("BetonErl", [p - UP * .22, q - UP * .22, q, p], st(0.6, 0.0))
    if stufe < 2:
        n.vieleck("BetonErl", [e[i] - UP * .22 for i in (3, 2, 1, 0)], st(0.6, 0.0))
    # breiterer Fuß mit Tür
    fuss = Rahmen(v(0, 0, BASIS), v(1, 0, 0))
    tuer = [eck(-0.83, 0.83, 5.98, 8.33)]
    feld(n, "BetonErl", fuss, [-h, h], 3.0, 15.2, tuer, glatt)
    if stufe < 2:
        leibung(n, "BetonErl", fuss, tuer[0], 0.30, st(0.6, 0.0, 0.75))
    n.vieleck("Eisengrau", [fuss.p(x, y, 0.30 if stufe < 2 else 0.0) for x, y in ((-.83, 5.98), (.83, 5.98), (.83, 8.33), (-.83, 8.33))], (1, 0, 0.5, 1))
    for o, u in ((v(h, 0, BASIS), v(0, 0, -1)), (v(-h, 0, hinten), v(0, 0, 1))):
        feld(n, "BetonErl", Rahmen(o, u), [0, BASIS - hinten], 3.0, 15.2, (), glatt)
    for p, q, r, t in ((v(-h, 15.2, BASIS), v(h, 15.2, BASIS), v(b, 15.38, FRONT), v(-b, 15.38, FRONT)), (v(h, 15.2, BASIS), v(h, 15.2, hinten), v(b, 15.38, hinten), v(b, 15.38, FRONT)),
                       (v(-h, 15.2, hinten), v(-h, 15.2, BASIS), v(-b, 15.38, FRONT), v(-b, 15.38, hinten))):
        n.vieleck("BetonErl", [p, q, r, t], st(0.6, 0.0))
    # Freitreppe mit Wangen: Austritt 0,9 m, dann elf Stufen
    z0 = BASIS + 0.9
    if stufe == 0:
        n.quader("Beton", v(0, 4.47, BASIS + 0.45), (1.8, 2.94, 0.9), farbe=st(0.6, 0.0), ohne=("-y", "-z"))
        for i in range(11):
            y = 5.94 - 0.175 * (i + 1)
            n.quader("Beton", v(0, (y + 3.2) / 2, z0 + 0.29 * (i + .5)), (1.8, y - 3.2, 0.29), farbe=st(0.6, 0.0), ohne=("-y", "-z", "+x", "-x"))
    else:
        n.vieleck("Beton", [v(-.9, 5.94, z0), v(.9, 5.94, z0), v(.9, 5.94, BASIS), v(-.9, 5.94, BASIS)], st(0.6, 0.0))
        n.vieleck("Beton", [v(-.9, 3.9, z0 + 3.38), v(.9, 3.9, z0 + 3.38), v(.9, 5.94, z0), v(-.9, 5.94, z0)], st(0.6, 0.0))
    if stufe < 2:
        for s in (-1, 1):
            w = [(BASIS, 3.2), (z0 + 3.5, 3.2), (z0 + 3.5, 4.35), (z0, 6.45), (BASIS, 6.45)]
            for x, vz in ((s * 1.02 + 0.12, 1), (s * 1.02 - 0.12, -1)):
                q = [v(x, y, z) for z, y in w]
                n.vieleck("Beton", q[::-1] if vz > 0 else q, st(0.6, 0.0), None, v(vz, 0, 0))
            for (za, ya), (zb, yb) in zip(w[1:-1], w[2:]):
                n.vieleck("Beton", [v(s * 1.02 - .12, ya, za), v(s * 1.02 + .12, ya, za), v(s * 1.02 + .12, yb, zb), v(s * 1.02 - .12, yb, zb)], st(0.6, 0.0))
    if uhr:
        messuhr(n, stufe)
    if mast and stufe < 2:
        n.rohr("Eisen", [v(0, 52.7, 35.2), v(0, 56.1, 35.2)], 0.045, 5)
    return n


def ringe(n, stufe):
    """Umlaufende Gesimse, Krone und die Laufgänge innen"""
    seg = [144, 72, 36][stufe]
    m, k = (0.0, 0.0), st(0.55, 0.0)
    r = lambda l: [(R0 + a, y) for a, y in l]          # noqa: E731
    if stufe < 2:
        dreh(n, "BetonErl", m, r([(-0.05, 38.45), (0.30, 38.72), (0.30, 38.92), (0.08, 39.05)]), seg, k)
        dreh(n, "BetonErl", m, r([(0.06, 39.92), (0.24, 40.02), (0.24, 40.12), (0.06, 40.28)]), seg, k)
        dreh(n, "BetonErl", m, r([(0.06, 45.80), (0.30, 46.00), (0.30, 46.35), (0.55, 46.80), (0.55, 47.30)]), seg, k)
    else:
        dreh(n, "BetonErl", m, r([(0.0, 38.60), (0.28, 38.80), (0.10, 39.05)]), seg, k)
        dreh(n, "BetonErl", m, r([(0.08, 45.90), (0.55, 46.75), (0.55, 47.30)]), seg, k)
    dreh(n, "BetonErlRau", m, [(33.55, 47.30), (32.40, 47.30), (32.40, 45.85), (31.30, 45.85), (31.30, 45.45), (32.70, 45.45)], seg, st(0.75, 0.0))
    for y in (36.40, 26.70, 17.25):
        dreh(n, "BetonErlRau", m, [(32.70, y), (31.35, y), (31.35, y - 0.25), (32.70, y - 0.25)], seg, st(0.75, 0.0, 0.9))
    if stufe == 2:
        return
    ring = lambda rr, y, s: [v(rr * np.cos(w), y, rr * np.sin(w)) for w in np.linspace(0, 2 * np.pi, s + 1)]          # noqa: E731
    for rr, y, hs in ((33.42, 47.30, (1.0, 0.5)), (31.42, 36.40, (0.95, 0.5)), (31.42, 26.70, (0.95, 0.5)), (31.42, 17.25, (0.95, 0.5))):
        if stufe == 1 and y < 47:
            continue
        for h in hs[:2 - stufe]:
            n.rohr("Eisen", ring(rr, y + h, seg), 0.022 if stufe == 0 else 0.03, 4 if stufe == 0 else 3, enden=False)
        for w in np.arange(0, 360, 5.0 if stufe == 0 else 15.0):
            c, s = np.cos(np.radians(w)), np.sin(np.radians(w))
            n.rohr("Eisen", [v(rr * c, y, rr * s), v(rr * c, y + hs[0], rr * s)], 0.022, 4 if stufe == 0 else 3, enden=False)


def boden(n, stufe):
    """Innenboden auf 8,5 m mit der tiefen Grube, dazu die stehen gebliebenen Rohrstützen"""
    ri = 32.7
    wk = [np.arctan2(z, x) for x, z in KANTE]
    bogen = lambda a, b, m: [(ri * np.cos(w), ri * np.sin(w)) for w in np.linspace(a, b, m)]          # noqa: E731
    wn, ws = np.arctan2(-17.5, -16.3), np.arctan2(9.0, -8.3)
    # Ostteil: Kante, Bogen im Süden bis zur Grube, an der Grube entlang, Bogen im Norden
    ost = KANTE + bogen(wk[-1], ws, 6) + [GRUBE[3], GRUBE[2], GRUBE[1], GRUBE[0]] + bogen(wn, wk[0], 8)
    west = [GRUBE[0], GRUBE[4], GRUBE[3]] + bogen(ws, wn + 2 * np.pi, 16)
    for p in (ost, west):
        flach(n, "Bahnsteig", p, 8.5, st(0.7, 0.0))
    for l, y in ((KANTE, 3.0), (GRUBE[::-1] + GRUBE[-1:], 0.0)):
        for (xa, za), (xb, zb) in zip(l[:-1], l[1:]):
            q = [v(xa, y, za), v(xa, 8.5, za), v(xb, 8.5, zb), v(xb, y, zb)]
            nn = np.cross(q[1] - q[0], q[3] - q[0])
            n.vieleck("Beton", q, st(0.65, 0.0), None, nn / np.linalg.norm(nn))
    if stufe < 2:
        for x, z, h in STUETZEN:
            dreh(n, "Beton", (x - MITTE[0], z - MITTE[1]), [(0.36, 3.4), (0.36, h), (0.0, h)], 10 if stufe == 0 else 6, st(0.5, 0.0))


def stufe_(s):
    n = Netz()
    for k in range(5):
        w = W0 - np.radians(72 * k)
        n.fuege(biege(mantel(s, k == 0), R0, w))
        drehe(n, turm(s, k == 0, k == 3), w)
    ringe(n, s)
    boden(n, s)
    return n


def kollision():
    n = Netz()
    m, f = (0.0, 0.0), (1, 0, 0.5, 1)
    dreh(n, "Kollision", m, [(33.15, 3.0), (33.15, 46.0), (33.55, 46.8), (33.55, 47.3), (32.4, 47.3), (32.4, 45.85), (31.3, 45.85), (31.3, 45.45), (32.58, 45.45), (32.58, 3.0)], 72, f)
    for y in (36.40, 26.70, 17.25):
        dreh(n, "Kollision", m, [(32.6, y), (31.35, y), (31.35, y - .25), (32.6, y - .25)], 72, f)
    for k in range(5):
        t = Netz()
        t.quader("Kollision", v(0, 27.6, 35.25), (7.9, 49.2, 6.0), farbe=f, ohne=("-y",))
        t.vieleck("Kollision", [v(-.9, 5.94, BASIS + .9), v(.9, 5.94, BASIS + .9), v(.9, 5.94, BASIS - .2), v(-.9, 5.94, BASIS - .2)], f)
        t.vieleck("Kollision", [v(-.9, 3.9, BASIS + 4.28), v(.9, 3.9, BASIS + 4.28), v(.9, 5.94, BASIS + .9), v(-.9, 5.94, BASIS + .9)], f)
        for s in (-1, 1):
            t.quader("Kollision", v(s * 1.02, 4.4, BASIS + 2.0), (0.24, 2.4, 4.4), farbe=f, ohne=("-y",))
        drehe(n, t, W0 - np.radians(72 * k))
    b = Netz()
    boden(b, 0)
    for l in b.teile.values():
        for P, N, U, C in l:
            n._rein("Kollision", P, N, U, C)
    return n


if __name__ == "__main__":
    schreibe(os.path.join(ZIEL, "gasometer.glb"), {"gasometer_nah": stufe_(0), "gasometer_mittel": stufe_(1), "gasometer_fern": stufe_(2), "gasometer_kollision": kollision()})
