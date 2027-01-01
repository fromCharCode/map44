"""Sportbauten im Ostragehege: Heinz-Steyer-Stadion (Umbau bis 2024) und die Trainingshalle daneben.

    python sport.py

Jeder Teil hat sein eigenes gerades Raster, Ort und Drehung stehen in scripts/messe.gd. Umrisse und Höhen des Stadions: DOM1 (© GeoSN, dl-de/by-2-0):
Kranz außen 11,8 m im Norden bis 15,7 m im Süden, innen 16,6 m, Dach der Nordtribüne 5,7 m, Dach der Haupttribüne 17 m vorn und 15,3 m hinten.
Gliederung, Sitzfarben, Pfeiler und Fachwerk nach freien Fotos bei Wikimedia Commons (Heinz-Steyer-Stadion, 13.02. bis 13.07.2024).
ANNAHME ohne freies Foto: Rückfassade der Haupttribüne zur Straße, Fassaden der Trainingshalle, Reihen der Ostkurve.
Die einzelnen Sitze stehen nicht im Netz: sitze.json nennt die Reihen, das Spiel setzt sie als ein MultiMesh je Tribüne.
"""
import json
import os

import numpy as np
from kasten import UP, ZIEL, Haus, flachdach, glaswand, kasten_profil, seite, st, tafelwand, tor, v, zwischen

H = Haus()
EINS = (1, 0, 0.3, 1)
SITZE = {}                             # Teil -> [Farbsatz, Reihen [x0, y, z0, x1, z1, Zahl]]


# ---------------------------------------------------------------- Stadion, Raster 28,6 Grad, Ursprung (-230, -1200)
M = (-12.0, 36.0)                      # Mitte des Spielfelds
G = 84.39 / 2                          # halbe Länge der Geraden einer 400-m-Bahn
NULL = -3.62                           # Höhe der Laufbahn
VORFELD = 93.5                         # Vorderkante der Haupttribüne

# Außenkante des Kranzes samt Oberkante, von der Nordtribüne über Westen hinter der Haupttribüne herum (DOM1, Höhen geglättet)
AUSSEN = [(-61, -23.5, 12.5), (-69.4, -23.3, 12.3), (-80.6, -20.6, 12.0), (-91.7, -15, 11.9), (-102.8, -7.8, 12.2), (-111.1, -1.7, 12.8), (-115.4, 4.4, 13.1),
          (-119.4, 13.3, 13.4), (-122.2, 22.2, 13.5), (-123.7, 33.3, 13.7), (-123.7, 41.1, 13.9), (-122.8, 50, 14.2), (-120, 61.7, 14.7), (-116.1, 72.2, 15.1),
          (-111.7, 82.2, 15.4), (-106.1, 92.8, 15.6), (-98.3, 103.3, 15.7), (-90.6, 112.2, 15.7), (-81.7, 119.4, 15.7), (-69.4, 123.9, 15.7), (-58.3, 126.3, 15.7),
          (-40, 129.4, 15.7), (-19.4, 131.1, 15.7), (0.6, 130.6, 15.7), (19.4, 128.9, 15.7), (40, 125.6, 15.7), (58.3, 120, 15.7), (63.9, 115, 15.7),
          (70.6, 106.7, 15.6), (76.1, 96.7, 15.5), (80.6, 87.8, 15.3), (85, 75.6, 14.9), (88.9, 63.3, 14.8), (91.1, 52.2, 14.6), (91.9, 41.1, 14.5),
          (91.7, 32.2, 14.3), (90.8, 23.3, 14.0), (88.3, 14.4, 13.3), (85, 6.7, 12.7), (80.6, -1.1, 12.1), (73.9, -8.9, 11.8), (65, -15, 11.8), (52.8, -18.9, 12.0),
          (40, -21.5, 12.5)]
INNEN_W = [(-61, -17.2), (-86, -12), (-97, -6.7), (-102, -1.1), (-108, 7.8), (-113.9, 15.6), (-117, 25.6), (-118.9, 34.4), (-117.8, 44.4), (-115, 55.6), (-110, 66.7),
           (-103.9, 74.4), (-95, 81), (-86, 85), (-74, 90.5)]
INNEN_O = [(47.5, 92), (57, 87.8), (64, 83.3), (70.6, 77.8), (77, 70), (81.7, 61), (85, 51), (86.7, 40), (86, 31), (85, 22), (80.6, 11), (73.9, 2.2), (67, -4.4),
           (58, -10), (51.7, -12.2), (40, -14.2)]
BAND = 3.4                             # Höhe der Blechverkleidung, aus dem Verhältnis zum Pfeiler im Foto vom 13.07.2024


def schief(s, t):
    """Die Nordtribüne steht gut ein Grad gegen das Raster verdreht"""
    return t + 0.0198 * (s + 10.0)


def teilen(p, n):
    """n + 1 Punkte in gleichem Abstand auf einem Linienzug, Ecken leicht gerundet"""
    p = np.asarray(p, float)
    for _ in range(2):                 # Ecken abschneiden
        q = np.empty((2 * len(p), p.shape[1]))
        q[0], q[-1] = p[0], p[-1]
        q[1:-1:2], q[2:-1:2] = p[:-1] * 0.75 + p[1:] * 0.25, p[:-1] * 0.25 + p[1:] * 0.75
        p = q
    w = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p[:, :2], axis=0), axis=1))]
    return np.stack([np.interp(np.linspace(0, w[-1], n + 1), w, p[:, k]) for k in range(p.shape[1])], -1)


def bahn(r, m=16):
    """Umriss im Abstand r von der Längsachse: zwei Geraden, zwei Halbkreise, von oben gegen den Uhrzeigersinn"""
    p = [(M[0] + G + r * np.cos(w), M[1] - r * np.sin(w)) for w in np.linspace(-np.pi / 2, np.pi / 2, m + 1)]
    return p + [(M[0] - G + r * np.cos(w), M[1] - r * np.sin(w)) for w in np.linspace(np.pi / 2, 3 * np.pi / 2, m + 1)]


def ring(n, mat, innen, aussen, y, farbe=EINS):
    k = len(innen)
    for i in range(k):
        j = (i + 1) % k
        q = [v(innen[i][0], y, innen[i][1]), v(aussen[i][0], y, aussen[i][1]), v(aussen[j][0], y, aussen[j][1]), v(innen[j][0], y, innen[j][1])]
        n.vieleck(mat, q, farbe, None, UP)


def auf_vorfeld(a, b):
    """Vor der Haupttribüne reicht der rote Belag bis an die Stützmauer, Bande und Rand entfallen dort"""
    return min(a[1], b[1]) > 78.0 and max(a[0], b[0]) < 46.0 and min(a[0], b[0]) > -71.0


def spielfeld(n, stufe):
    y = NULL
    m = 16 if stufe == 0 else 8
    ring(n, "MesseBahn", bahn(36.5, m), bahn(46.3, m), y)
    p, q = bahn(46.3, m), bahn(48.6, m)
    for i in range(len(p)):
        j = (i + 1) % len(p)
        if auf_vorfeld(q[i], q[j]):
            n.vieleck("MesseBahn2", [v(p[i][0], y - 0.005, p[i][1]), v(q[i][0], y - 0.005, VORFELD), v(q[j][0], y - 0.005, VORFELD), v(p[j][0], y - 0.005, p[j][1])], EINS, None, UP)
            continue
        n.vieleck("MesseBeton", [v(p[i][0], y - 0.005, p[i][1]), v(q[i][0], y - 0.005, q[i][1]), v(q[j][0], y - 0.005, q[j][1]), v(p[j][0], y - 0.005, p[j][1])], EINS, None, UP)
        if max(q[i][1], q[j][1]) < -11.5:                   # dort steht die Mauer der Nordtribüne
            continue
        R, L = zwischen(q[j], q[i])
        n.quader("MesseBeton", ((q[i][0] + q[j][0]) / 2, y + 0.45, (q[i][1] + q[j][1]) / 2), (L + 0.03, 1.0, 0.18), R.u, UP, st(0.35, 0.0), ohne=("-y", "+x", "-x"))
    # Segmente hinter den Toren: Hoch- und Weitsprung, Kugelstoß
    for sg in (-1, 1):
        w = np.linspace(-np.pi / 2, np.pi / 2, m + 1)
        p = [(M[0] + sg * 54.9, M[1] + 36.3)] + [(M[0] + sg * (G + 36.4 * np.cos(a)), M[1] - 36.4 * np.sin(a)) for a in w if G + 36.4 * np.cos(a) > 54.9] + [(M[0] + sg * 54.9, M[1] - 36.3)]
        p[0], p[-1] = (p[0][0], M[1] + 34.2), (p[-1][0], M[1] - 34.2)
        q = [v(a, y - 0.004, b) for a, b in p]
        n.vieleck("MesseBahn2", q if sg > 0 else q[::-1], EINS, None, UP)
    if stufe == 0:
        for i in range(9):
            r = 36.5 + 1.22 * i
            ring(n, "MesseRand", bahn(r, 20), bahn(r + 0.05, 20), y + 0.008)
        for s in (M[0] + G, M[0] - G):          # Ziellinie und Startlinie der Zielgeraden
            q = [v(s, y + 0.008, M[1] + 36.5), v(s + 0.05, y + 0.008, M[1] + 36.5), v(s + 0.05, y + 0.008, M[1] + 46.3), v(s, y + 0.008, M[1] + 46.3)]
            n.vieleck("MesseRand", q[::-1], EINS, None, UP)


# ---------------------------------------------------------------- Ränge
def rang(n, teil, stufe, farbsatz, k, linie, y0, dy, gaenge, sitz=0.42):
    """Betonstufen mit Sitzen. linie(i): Punkte (s, t) der Stufenkante i, mit Blick aufs Feld von rechts nach links. gaenge: Abschnitte mit Treppe"""
    L = [linie(i) for i in range(k + 1)]
    if stufe == 1:
        u = 0.0
        for j in range(len(L[0]) - 1):
            a, b, c, d = L[0][j], L[0][j + 1], L[k][j + 1], L[k][j]
            l, h = np.hypot(b[0] - a[0], b[1] - a[1]), np.hypot(d[0] - a[0], d[1] - a[1])
            n.vieleck("MesseBeton" if j in gaenge else farbsatz, [v(a[0], y0, a[1]), v(d[0], y0 + k * dy, d[1]), v(c[0], y0 + k * dy, c[1]), v(b[0], y0, b[1])], EINS,
                      [(u, 0), (u, h), (u + l, h), (u + l, 0)])
            u += l
        return
    reihen = SITZE.setdefault(teil, [farbsatz, []])[1]
    for i in range(k):
        y = y0 + dy * (i + 1)
        for j in range(len(L[0]) - 1):
            a, b, c, d = L[i][j], L[i][j + 1], L[i + 1][j + 1], L[i + 1][j]
            n.vieleck("MesseBeton", [v(b[0], y - dy, b[1]), v(a[0], y - dy, a[1]), v(a[0], y, a[1]), v(b[0], y, b[1])], st(0.3, 0.0))
            n.vieleck("MesseBeton", [v(a[0], y, a[1]), v(d[0], y, d[1]), v(c[0], y, c[1]), v(b[0], y, b[1])], st(0.3, 0.0), None, UP)
            m = lambda p, q, f: (p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f)      # noqa: E731
            if j in gaenge:                                  # halbe Stufe der Treppe
                e, f = m(a, d, -0.48), m(b, c, -0.48)
                n.vieleck("MesseBeton", [v(f[0], y - dy, f[1]), v(e[0], y - dy, e[1]), v(e[0], y - dy / 2, e[1]), v(f[0], y - dy / 2, f[1])], st(0.3, 0.0))
                n.vieleck("MesseBeton", [v(e[0], y - dy / 2, e[1]), v(a[0], y - dy / 2, a[1]), v(b[0], y - dy / 2, b[1]), v(f[0], y - dy / 2, f[1])], st(0.3, 0.0), None, UP)
                continue
            e, f = m(a, d, 0.62), m(b, c, 0.62)
            z = int(np.hypot(f[0] - e[0], f[1] - e[1]) / 0.5 + 0.02)
            if z > 0:
                reihen.append([round(float(x), 3) for x in (e[0], y, e[1], f[0], f[1])] + [z])


def gerade(s0, s1, felder, gang=1.3):
    """Abschnitte einer geraden Tribüne: Punkte längs und die Nummern der Treppen. felder: Zahl der Blöcke"""
    b = (abs(s1 - s0) - gang * (felder - 1)) / felder * np.sign(s1 - s0)
    p = [s0]
    for i in range(felder):
        p.append(p[-1] + b)
        if i < felder - 1:
            p.append(p[-1] + gang * np.sign(s1 - s0))
    return p, set(range(1, len(p) - 1, 2))


def gelaender(n, punkte, y, hoch=1.05, feld=2.0):
    """Handlauf mit Pfosten"""
    for a, b in zip(punkte[:-1], punkte[1:]):
        for h in (hoch, hoch * 0.52):
            n.stab("MesseStahl", v(a[0], y + h, a[1]), v(b[0], y + h, b[1]), kasten_profil(0.045, 0.045), UP, enden=False)
        k = max(1, int(round(np.hypot(b[0] - a[0], b[1] - a[1]) / feld)))
        for i in range(k):
            s, t = a[0] + (b[0] - a[0]) * i / k, a[1] + (b[1] - a[1]) * i / k
            n.stab("MesseStahl", v(s, y, t), v(s, y + hoch, t), kasten_profil(0.045, 0.045), (1, 0, 0), enden=False)


def kurve(r, y, w, o=-1):
    """Punkt im Abstand r von der Mitte der West- (o = -1) oder Ostkurve (o = 1)"""
    return v(M[0] + o * G + r * np.cos(w), y, M[1] - r * np.sin(w))


def bogen(w0, w1, bloecke, stufe, gang=1.35):
    """Winkel einer Kurve mit Treppen zwischen den Blöcken"""
    b = (w1 - w0 - gang * (bloecke - 1)) / bloecke
    p, g, w, k = [w0], set(), w0, 3 if stufe == 0 else 1
    for i in range(bloecke):
        p += list(w + b * np.arange(1, k + 1) / k)
        w += b
        if i < bloecke - 1:
            g.add(len(p) - 1)
            w += gang
            p.append(w)
    return np.radians(p), g


WEST = (50.4, 62.4, 12, -3.55, 0.535)        # Radien, Reihen, Höhe unten, Stufe: Erdwall im DOM1 von -3,6 m auf 2,7 m
OST = (50.4, 54.9, 5, -3.3, 0.42)


def westkurve(n, stufe):
    """Sitzstufen auf dem Erdwall, oben ein breiter Umgang aus Beton"""
    r0, r1, k, y0, dy = WEST
    w, g = bogen(111.0, 236.0, 9, stufe)
    rang(n, "westkurve", stufe, "MesseSitzG", k, lambda i: [tuple(kurve(r0 + (r1 - r0) * i / k, 0, a)[[0, 2]]) for a in w], y0, dy, g)
    y1 = y0 + k * dy
    for a, b in zip(w[:-1], w[1:]):
        n.vieleck("MesseBeton", [kurve(r1, y1, a), kurve(65.0, y1, a), kurve(65.0, y1, b), kurve(r1, y1, b)], st(0.3, 0.0), None, UP)
        n.vieleck("MesseBeton", [kurve(65.0, y1 - 0.9, a), kurve(65.0, y1 - 0.9, b), kurve(65.0, y1, b), kurve(65.0, y1, a)], st(0.3, 0.0))
    if stufe == 0:
        gelaender(n, [tuple(kurve(64.8, 0, a)[[0, 2]]) for a in w], y1)
    for a in (w[0], w[-1]):                   # Stirnseiten
        n.vieleck("MesseBeton", [kurve(r0, y0 - 0.6, a), kurve(65.0, y0 - 0.6, a), kurve(65.0, y1, a), kurve(r1, y1, a), kurve(r0, y0 + 0.3, a)], st(0.3, 0.0), None, None, True)


OSTTEILE = ((-57.0, -12.0, 3), (5.5, 60.0, 4))   # dazwischen das Tor zur Straße


def ostkurve(n, stufe):
    """Fünf niedrige Reihen auf der Böschung, in der Mitte durch die Einfahrt getrennt"""
    r0, r1, k, y0, dy = OST
    for a0, a1, z in OSTTEILE:
        w, g = bogen(a0, a1, z, stufe)
        rang(n, "ostkurve", stufe, "MesseSitzG", k, lambda i: [tuple(kurve(r0 + (r1 - r0) * i / k, 0, a, 1)[[0, 2]]) for a in w], y0, dy, g)
        y1 = y0 + k * dy
        for a, b in zip(w[:-1], w[1:]):
            n.vieleck("MesseBeton", [kurve(r1, y1, a, 1), kurve(r1 + 1.6, y1, a, 1), kurve(r1 + 1.6, y1, b, 1), kurve(r1, y1, b, 1)], st(0.3, 0.0), None, UP)
            n.vieleck("MesseBeton", [kurve(r1 + 1.6, y1 - 1.2, a, 1), kurve(r1 + 1.6, y1 - 1.2, b, 1), kurve(r1 + 1.6, y1, b, 1), kurve(r1 + 1.6, y1, a, 1)], st(0.3, 0.0))
        for a in (w[0], w[-1]):
            n.vieleck("MesseBeton", [kurve(r0, y0 - 0.6, a, 1), kurve(r1 + 1.6, y0 - 0.6, a, 1), kurve(r1 + 1.6, y1, a, 1), kurve(r1, y1, a, 1), kurve(r0, y0 + 0.3, a, 1)], st(0.3, 0.0), None, None, True)


# ---------------------------------------------------------------- Kranz
def pfeiler(n, mitte, aussen, y0, y1, unten, oben, dick):
    """Betonpfeiler, nach oben schmaler. aussen: waagerechte Richtung, unten und oben: Tiefe in dieser Richtung"""
    q = np.array([-aussen[1], aussen[0]])
    e = lambda f, a, b, y: v(*(np.array(mitte) + np.array(aussen) * f * a / 2 + q * b / 2)[:1], y, (np.array(mitte) + np.array(aussen) * f * a / 2 + q * b / 2)[1])      # noqa: E731
    d = dick * 0.8
    u, o = [e(1, unten, dick, y0), e(-1, unten, dick, y0), e(-1, unten, -dick, y0), e(1, unten, -dick, y0)], [e(1, oben, d, y1), e(-1, oben, d, y1), e(-1, oben, -d, y1), e(1, oben, -d, y1)]
    m = sum(u) / 4
    for i in range(4):
        j = (i + 1) % 4
        p = [u[i], u[j], o[j], o[i]]
        if np.dot(np.cross(p[1] - p[0], p[2] - p[0]), (p[0] + p[1]) / 2 - m) < 0:
            p = p[::-1]
        n.vieleck("MesseBeton", p, st(0.35, 0.0))
    n.vieleck("MesseBeton", o if np.cross(o[1] - o[0], o[2] - o[0])[1] > 0 else o[::-1], st(0.35, 0.0))


def kranz(n, stufe):
    """Umlaufendes Blechband auf Betonpfeilern, davor nach innen der Ring mit dem Flutlicht an schrägen Armen. Über der Nordtribüne wird daraus ein
    frei gespannter Fachwerkträger zwischen zwei Betonportalen, hinter der Haupttribüne ist das Band die Dachkante"""
    f = 1 if stufe == 0 else 2
    west = [i for i, p in enumerate(AUSSEN) if p[:2] == (-81.7, 119.4)][0]
    ost = [i for i, p in enumerate(AUSSEN) if p[:2] == (58.3, 120)][0]
    W, S, O = teilen(AUSSEN[:west + 1], 24 // f), teilen(AUSSEN[west:ost + 1], 20 // f), teilen(AUSSEN[ost:], 24 // f)
    NO = teilen([AUSSEN[-1], (0, schief(0, -23.0), 12.7), (-30, schief(-30, -23.0), 12.7), AUSSEN[0]], 16 // f)
    IW, IO = teilen(INNEN_W, 24 // f), teilen(INNEN_O, 24 // f)
    IN = teilen([INNEN_O[-1], (-10, -15.6), INNEN_W[0]], 16 // f)
    d = [(np.cos(a), np.sin(a)) for a in np.arange(6) * np.pi / 3]
    rohr = lambda a, b, r: n.stab("MesseStahl", a, b, [(r * x, r * y) for x, y in d] if stufe == 0 else kasten_profil(1.8 * r, 1.8 * r), enden=False)      # noqa: E731
    for A, I, art in ((W, IW, "arm"), (S, None, "dach"), (O, IO, "arm"), (NO, IN, "traeger")):
        k = len(A) - 1
        for i in range(k):
            a, b = A[i], A[i + 1]
            R, L = zwischen(b[:2], a[:2])                     # AUSSEN läuft gegen den Uhrzeigersinn, von außen gesehen also von rechts nach links
            p = [v(b[0], b[2] - BAND, b[1]), v(a[0], a[2] - BAND, a[1]), v(a[0], a[2], a[1]), v(b[0], b[2], b[1])]
            if np.dot(np.cross(p[1] - p[0], p[2] - p[0]), v(a[0] + 15.9, 0, a[1] - 54.0)) < 0:
                p = p[::-1]
            u = [(x[0] * R.u[0] + x[2] * R.u[2], x[1]) for x in p]
            n.vieleck("MesseKranz", p, EINS, u, None, True)
            for y, r in ((0.05, 0.16), (-BAND - 0.05, 0.20)):
                rohr(v(a[0], a[2] + y, a[1]), v(b[0], b[2] + y, b[1]), r)
            if I is None:
                continue
            c, e = v(I[i][0], 16.5, I[i][1]), v(I[i + 1][0], 16.5, I[i + 1][1])
            rohr(c, e, 0.20)
            mitte = (c + e) / 2
            oben, unten = v(a[0], a[2] - 0.2, a[1]), v(a[0], a[2] - BAND, a[1])
            if art == "arm":
                if i > 0:
                    n.stab("MesseStahl", v(a[0], a[2] - 1.4, a[1]), c, kasten_profil(0.24, 0.42), enden=False)
                    if stufe == 0:
                        n.stab("MesseStahl", unten, c * 0.62 + oben * 0.38 - UP * 0.5, kasten_profil(0.12, 0.12), enden=False)
            else:
                # Raumfachwerk: unterer Innengurt, Pfosten und Streben im Wechsel
                g = v(I[i][0], 11.6, I[i][1] - 1.6), v(I[i + 1][0], 11.6, I[i + 1][1] - 1.6)
                rohr(g[0], g[1], 0.17)
                for x, y in ((g[0], c), (oben, c), (unten, g[0]), (g[0], e) if i % 2 == 0 else (c, g[1])) + (((unten, c), (oben, e)) if stufe == 0 else ()):
                    rohr(x, y, 0.11)
            # Flutlicht in Vierergruppen am Innenring
            if i % (2 if stufe == 0 else 1) == 0:
                z = v(M[0], 0, M[1]) - mitte * v(1, 0, 1)
                z = z / np.linalg.norm(z)
                q = np.cross(UP, z)
                for x in (-1.5, -0.5, 0.5, 1.5) if stufe == 0 else (0.0,):
                    m, b_ = mitte + q * x * 0.72 - UP * 0.48 + z * 0.15, 0.52 if stufe == 0 else 2.6
                    n.quader("MesseDunkel", m, (b_, 0.36, 0.22), q, UP + z * 0.55, EINS, ohne=("-z",))
                    h = UP + z * 0.55
                    h = h / np.linalg.norm(h)
                    w = np.cross(q, h)
                    w = w if np.dot(w, z) > 0 else -w
                    n.vieleck("MesseLicht", [m + q * sx * b_ * 0.44 + h * sy + w * 0.13 for sx, sy in ((-1, -0.15), (1, -0.15), (1, 0.15), (-1, 0.15))], EINS, None, w, True)
    for A in (W, O):                                          # Pfeiler unter dem Band
        for s, t, y in teilen(A, 11)[1:-1]:
            r = np.array([s + 15.9, (t - 54.0) * 1.3])
            r /= np.linalg.norm(r)
            pfeiler(n, (s, t), r, -4.6, y - BAND - 0.55, 2.0, 1.25, 0.95)
            n.stab("MesseStahl", v(s, y - BAND - 0.6, t), v(s, y - BAND, t), kasten_profil(0.5, 0.5), (1, 0, 0), enden=False)
    for s in (-63.4, 42.8):                                   # Portale beiderseits der Nordtribüne
        y = 12.5 - BAND - 0.15
        for t in (-22.9, -17.3):
            pfeiler(n, (s, schief(s, t)), np.array([0.0, 1.0]), -5.0, y, 3.0, 2.3, 1.35)
        for h, yy in ((1.1, y - 0.55), (0.5, 3.6)):
            n.quader("MesseBeton", (s, yy, schief(s, -20.1)), (1.05, h, 4.0), farbe=st(0.35, 0.0), ohne=("+z", "-z"))
        for t in (-23.2, -16.6):
            n.stab("MesseStahl", v(s, y, schief(s, t)), v(s, 12.3 if t < -20 else 11.6, schief(s, t)), kasten_profil(0.34, 0.34), (1, 0, 0), enden=False)


# ---------------------------------------------------------------- Nordtribüne
NORD = (-60.0, 39.2, -14.2, -24.2, 12, -2.35, 0.385)      # s von, s bis, t vorn, t hinten, Reihen, Höhe unten, Stufe


def nordtribuene(n, stufe):
    """Tribüne der 2000er Jahre: dünnes flaches Dach auf 5,7 m, blaue Sitze, an der Straße ein auskragendes Obergeschoss auf Betonstützen"""
    s0, s1, t0, t1, k, y0, dy = NORD
    P = lambda s, y, t: v(s, y, schief(s, t))      # noqa: E731
    p, g = gerade(s1, s0, 7)
    rang(n, "nordtribuene", stufe, "MesseSitzB", k, lambda i: [(s, schief(s, t0 + (t1 - t0) * i / k)) for s in p], y0, dy, g)
    y1 = y0 + k * dy
    wand = lambda a, b, ya, yb, mat: tafelwand(n, stufe, zwischen((a[0], schief(*a)), (b[0], schief(*b)))[0], 0, zwischen((a[0], schief(*a)), (b[0], schief(*b)))[1], ya, yb, mat)      # noqa: E731
    wand((s0, t0 + 0.12), (s1, t0 + 0.12), -5.0, y0 + 0.55, "MesseBeton")
    n.vieleck("MesseBeton", [P(s0, y0 + 0.55, t0 - 0.1), P(s0, y0 + 0.55, t0 + 0.12), P(s1, y0 + 0.55, t0 + 0.12), P(s1, y0 + 0.55, t0 - 0.1)], st(0.3, 0.0), None, UP)
    # Betonwangen der Treppen: sie schneiden bis zur Bahn durch die vorderen Reihen
    for j in g:
        for s in (p[j], p[j + 1]):
            n.stab("MesseBeton", P(s, y0 + 0.25, t0 + 0.1), P(s, y0 + 5 * dy + 0.25, t0 + (t1 - t0) * 5 / k), kasten_profil(0.18, 1.1), UP, farbe=st(0.3, 0.0))
    # dunkle Rückwand mit Fensterband unter dem Dach
    wand((s0, t1), (s1, t1), y1 - 0.3, 5.5, "MessePlatte")
    R, L = zwischen((s0, schief(s0, t1)), (s1, schief(s1, t1)))
    glaswand(n, stufe, R, 3.0, L - 3.0, y1 + 1.0, y1 + 2.6, 2.2, (), tief=-0.04, raum=0)
    for s in (s0, s1):                          # Seitenwände
        q = [P(s, -5.0, t0), P(s, -5.0, t1 - 1.0), P(s, 5.5, t1 - 1.0), P(s, 5.5, t1 + 1.2), P(s, y1 + 0.5, t1 + 1.2), P(s, y0 + 0.5, t0)]
        n.vieleck("MesseBeton", q, st(0.3, 0.0), None, None, True)
    # Straßenseite: unten zurückgesetzt und dunkel, oben hell auskragend
    wand((s1, t1 - 0.4), (s0, t1 - 0.4), -5.0, 2.5, "MessePlatte")
    wand((s1, -26.0), (s0, -26.0), 2.3, 4.7, "MesseAlu")
    wand((s1, -25.6), (s0, -25.6), 4.7, 5.5, "MesseDunkel")
    n.vieleck("MesseUntersicht", [P(s0, 2.3, -26.0), P(s1, 2.3, -26.0), P(s1, 2.3, t1 - 0.4), P(s0, 2.3, t1 - 0.4)], EINS, None, -UP)
    for s in (s0, s1):
        n.vieleck("MesseAlu", [P(s, 2.3, -26.0), P(s, 2.3, t1 - 0.4), P(s, 5.5, t1 - 0.4), P(s, 5.5, -25.6), P(s, 4.7, -26.0)], EINS, None, None, True)
    R, L = zwischen((s1, schief(s1, t1 - 0.4)), (s0, schief(s0, t1 - 0.4)))
    for i, x in enumerate(np.arange(3.5, L - 2, 6.2)):
        n.quader("MesseBeton", R.p(x + 2.9, -1.35, -1.3), (0.4, 7.3, 0.4), R.u, UP, st(0.3, 0.0), ohne=("-y", "+y"))
        if i % 3 != 1:
            tor(n, 1, R, float(x), float(x) + (1.1 if i % 2 else 2.2), -3.3, -0.95, "MesseTor", 2)
        else:
            glaswand(n, stufe, R, float(x) - 0.6, float(x) + 2.0, -2.3, -0.6, 1.3, (), tief=-0.04, raum=0)
    if stufe == 0:
        for x in np.arange(1.5, L, 4.1):
            n.stab("MesseDunkel", R.p(x, 2.2, -1.75), R.p(x + 0.9, 5.5, -2.0), kasten_profil(0.14, 0.14), R.a, enden=False)
    # Dachplatte, darauf die Abspannung
    a, b, c, e = (-60.9, -26.3), (40.2, -26.3), (40.2, -11.6), (-60.9, -11.6)
    yh, yv = 5.5, 5.72
    n.vieleck("MesseDach", [P(a[0], yh + 0.26, a[1]), P(e[0], yv + 0.26, e[1]), P(c[0], yv + 0.26, c[1]), P(b[0], yh + 0.26, b[1])], st(0.3, 0.0))
    n.vieleck("MesseBlech", [P(a[0], yh, a[1]), P(b[0], yh, b[1]), P(c[0], yv, c[1]), P(e[0], yv, e[1])], EINS)
    for q, w in ((a, b), (b, c), (c, e), (e, a)):
        hq, hw = (yh if x[1] < -20 else yv for x in (q, w))
        n.vieleck("MesseKante", [P(q[0], hq + 0.28, q[1]), P(w[0], hw + 0.28, w[1]), P(w[0], hw - 0.06, w[1]), P(q[0], hq - 0.06, q[1])], EINS, None, None, True)
    for s in np.linspace(s0 + 3, s1 - 3, 15 if stufe == 0 else 8):
        s = float(s)
        n.stab("MesseDunkel", P(s, 5.6, -19.0), P(s, 7.6, -19.0), kasten_profil(0.26, 0.26), (1, 0, 0), enden=False)
        if stufe == 0:
            for t, y in ((-12.6, 5.95), (-25.6, 5.75)):
                n.stab("MesseDunkel", P(s, 7.5, -19.0), P(s, y, t), kasten_profil(0.09, 0.09), (1, 0, 0), enden=False)
            n.stab("MesseBlech", P(s, 5.45, -26.0), P(s, 5.62, -11.9), kasten_profil(0.16, 0.30), enden=False)
            n.stab("MesseDunkel", P(s, y1, t1 + 0.35), P(s, 5.5, t1 + 0.35), kasten_profil(0.18, 0.18), (1, 0, 0), enden=False)


# ---------------------------------------------------------------- Haupttribüne
HAUPT = (-66.0, 41.5, VORFELD + 0.2, 106.5, 16, -2.05, 0.43)
VORN = [(-72.8, 90.0), (-64.4, 92.2), (-40.0, 93.3), (-20.0, 94.1), (0.6, 94.4), (19.4, 94.7), (36.0, 94.4), (46.7, 92.2)]
HINTEN = [(-81.7, 119.4), (-69.4, 123.9), (-58.3, 126.3), (-40, 129.4), (-19.4, 131.1), (0.6, 130.6), (19.4, 128.9), (40, 125.6), (57.6, 120.2)]


def dachhoehe(t):
    return float(np.interp(t, (90.0, 108.0, 131.0), (17.15, 15.45, 15.1)))


def haupttribuene(n, stufe):
    """Sechzehn Reihen in Grün, Weiß und Beige, dahinter offener Umgang, weiße Brüstung und dunkles Fensterband unter der Dachscheibe"""
    s0, s1, t0, t1, k, y0, dy = HAUPT
    p, g = gerade(s0, s1, 7)
    rang(n, "haupttribuene", stufe, "MesseSitzG", k, lambda i: [(s, t0 + (t1 - t0) * i / k) for s in p], y0, dy, g)
    y1 = y0 + k * dy                            # 4,83: Umgang hinter der letzten Reihe
    tw = 109.2                                  # Wand des Umgangs
    R, L = seite("N", s0, VORFELD, s1, tw)
    tafelwand(n, stufe, R, 0, L, -5.0, y0 + 0.55, "MesseBeton")
    n.vieleck("MesseBeton", [v(s0, y0 + 0.55, VORFELD), v(s0, y0 + 0.55, t0 + 0.05), v(s1, y0 + 0.55, t0 + 0.05), v(s1, y0 + 0.55, VORFELD)], st(0.3, 0.0), None, UP)
    for s in (s0, s1):                          # schräge Wangen, darunter dunkle Flanke
        q = [v(s, -5, VORFELD), v(s, -5, tw), v(s, y1, tw), v(s, y1, t1), v(s, y0, t0)]
        n.vieleck("MessePlatte", q, EINS, None, None, True)
        n.stab("MesseBeton", v(s, y0 + 0.35, VORFELD), v(s, y1 + 0.35, t1), kasten_profil(0.34, 0.9), UP, farbe=st(0.3, 0.0))
    n.vieleck("MesseBeton", [v(s0, y1, t1), v(s0, y1, tw), v(s1, y1, tw), v(s1, y1, t1)], st(0.3, 0.0), None, UP)
    # Umgang: dunkle Wand mit Türen und Fenstern, Stützen im Achsmaß der Dachbinder
    e0, e1 = -73.0, 48.5                        # das Obergeschoss ist breiter als die Ränge
    achsen = np.linspace(s0 + 0.3, s1 - 0.3, 14)
    R, L = zwischen((e1, tw), (e0, tw))
    tafelwand(n, stufe, R, 0, L, -5.0, 8.0, "MessePlatte")
    for i, s in enumerate(achsen[:-1]):
        x = e1 - s - 6.4
        glaswand(n, stufe, R, x, x + (4.4 if i % 3 else 2.2), y1 + (0.05 if i % 2 else 0.9), y1 + 2.5, 1.1, (), tief=-0.04, raum=0)
    for s in achsen:
        n.quader("MesseHell", (float(s), (y1 + 7.9) / 2, 107.0), (0.55, 7.9 - y1, 0.45), farbe=EINS, ohne=("-y", "+y"))
    R, L = zwischen((e1, 106.7), (e0, 106.7))
    yo = dachhoehe(106.7) - 0.45
    tafelwand(n, stufe, R, 0, L, 7.8, 10.3, "MesseGlatt")
    tafelwand(n, stufe, R, 0, L, 10.3, 12.0, "MessePlatte", 0.10)
    tafelwand(n, stufe, R, 0, L, 12.0, yo, "MesseGlatt")
    n.vieleck("MesseGlatt", [R.p(0, 10.3, 0), R.p(L, 10.3, 0), R.p(L, 10.3, 0.12), R.p(0, 10.3, 0.12)], EINS, None, UP)
    n.vieleck("MesseGlatt", [v(e0, 7.8, 106.7), v(e1, 7.8, 106.7), v(e1, 7.8, tw), v(e0, 7.8, tw)], EINS, None, -UP)
    for i, x in enumerate(np.arange(1.4, L - 4.4, 5.6)):
        glaswand(n, stufe, R, float(x), float(x) + (4.2 if i % 3 else 2.8), 10.45, 11.9, 1.05, (), tief=0.05, raum=0)
    if stufe == 0:
        gelaender(n, [(s1, t1 + 0.1), (s0, t1 + 0.1)], y1)
        for a in ([(27.0, 106.2), (-50.0, 106.2)],):          # Balkon vor den Logen
            gelaender(n, a, 9.3, 1.1, 1.2)
            n.quader("MesseGlatt", ((a[0][0] + a[1][0]) / 2, 9.2, 106.4), (77.0, 0.16, 0.7), farbe=EINS, ohne=("+z",))
    # Baukörper dahinter bis knapp unter die Dachkante. ANNAHME: Gliederung in drei Geschosse mit Lamellen
    m = np.array([-12.0, 104.0])
    q = [np.array(a) + (m - np.array(a)) / np.linalg.norm(m - np.array(a)) * 3.4 for a in HINTEN]
    q = [np.array((e0, 106.7)), np.array((e0 - 2.5, 113.0))] + q[1:-1] + [np.array((e1 + 2.5, 113.0)), np.array((e1, 106.7))]
    for i, (a, b) in enumerate(zip(q[:-1], q[1:])):
        R, L = zwischen(a, b)
        tafelwand(n, stufe, R, 0, L, -5.0, dachhoehe((a[1] + b[1]) / 2) - 0.3, "MesseGlatt" if i in (0, len(q) - 2) else "MesseKranz")
        if i in (0, len(q) - 2) or L < 4:
            continue
        for ya, yb in ((0.9, 3.9), (5.2, 7.8), (8.9, 11.3)):
            glaswand(n, stufe, R, 0.5, L - 0.5, ya, yb, 1.5 if stufe == 0 else 3.0, (), tief=-0.04, raum=0)
        if stufe == 0:
            for x in np.arange(0.4, L, 1.2):      # senkrechte Lamellen vor den Obergeschossen
                n.stab("MesseStahl", R.p(float(x), 4.6, -0.55), R.p(float(x), 12.1, -0.55), kasten_profil(0.06, 0.26), R.a, enden=False)
            for y in (4.5, 8.3, 12.1):
                n.stab("MesseKante", R.p(0, y, -0.3), R.p(L, y, -0.3), kasten_profil(0.7, 0.16), UP, enden=False)
    # Dachscheibe aus Streifen: vorn 17 m, über der Brüstung ein Knick, nach hinten fast eben
    z = 28 if stufe == 0 else 9
    V, B = teilen(VORN, z), teilen(HINTEN, z)
    K = [V[i] + (B[i] - V[i]) * (108.0 - V[i][1]) / (B[i][1] - V[i][1]) for i in range(z + 1)]
    D = lambda a, tiefer=0.0: v(a[0], dachhoehe(a[1]) - tiefer, a[1])      # noqa: E731
    for i in range(z):
        j = i + 1
        for a, b in ((V, K), (K, B)):
            n.vieleck("MesseDach", [D(a[i]), D(b[i]), D(b[j]), D(a[j])], st(0.3, 0.0))
            n.vieleck("MesseBlech", [D(a[j], 0.34), D(b[j], 0.34), D(b[i], 0.34), D(a[i], 0.34)], EINS, None, None)
        n.vieleck("MesseKante", [D(V[j], 0.5), D(V[i], 0.5), D(V[i], -0.1), D(V[j], -0.1)], EINS, None, None, True)
        n.stab("MesseKante", D(V[i], 0.55), D(V[j], 0.55), kasten_profil(0.3, 0.3), enden=False)
    for i in (0, z):
        for a, b in ((V, K), (K, B)):
            n.vieleck("MesseKante", [D(a[i], 0.5), D(b[i], 0.5), D(b[i], -0.1), D(a[i], -0.1)], EINS, None, None, True)
    for s in achsen if stufe == 0 else achsen[::3]:           # Binder unter dem Dach
        s = float(s)
        f = float(np.interp(s, [x[0] for x in VORN], [x[1] for x in VORN]))
        n.stab("MesseKante", v(s, dachhoehe(106.7) - 0.85, 106.7), v(s, dachhoehe(f) - 0.62, f + 0.5), kasten_profil(0.26, 0.85), enden=False)
        if stufe == 0:
            n.quader("MesseHell", (s, dachhoehe(f) - 1.25, f + 0.9), (0.7, 0.9, 0.7), farbe=EINS)            # Lautsprecher
            for x in (2.6, 5.2):
                n.quader("MesseStahl", (s + x, dachhoehe(f) - 0.85, f + 0.7), (1.0, 0.18, 0.5), farbe=EINS)   # Leuchten
    for t in (98.0, 103.6, 109.2, 114.8):       # Solarfelder auf dem Dach
        for a in (-62.0, -36.0, -10.0, 16.0):
            b = a + 23.0
            n.vieleck("MesseSolar", [v(a, dachhoehe(t) + 0.45, t), v(a, dachhoehe(t + 4.6) + 0.35, t + 4.6), v(b, dachhoehe(t + 4.6) + 0.35, t + 4.6), v(b, dachhoehe(t) + 0.45, t)], EINS)


# ---------------------------------------------------------------- Trainingshalle
def dsc(n, stufe):
    """Leichtathletik-Trainingshalle: flacher Bogen, Lichtband unter der Traufe, östlich zwei niedrige Anbauten"""
    s0, t0, s1, t1 = -28.7, -59.4, 28.2, 60.2
    form = [(-28.7, 9.7), (-22.0, 12.0), (-15.0, 13.3), (-7.0, 13.9), (0.0, 13.7), (8.0, 12.6), (16.0, 10.9), (24.0, 9.4), (28.2, 9.2)]
    N = [np.array([-(b[1] - a[1]), b[0] - a[0]]) for a, b in zip(form[:-1], form[1:])]
    N = [x / np.linalg.norm(x) for x in N]
    E = [N[0]] + [(a + b) / np.linalg.norm(a + b) for a, b in zip(N[:-1], N[1:])] + [N[-1]]
    for i in range(len(form) - 1):
        (a, ya), (b, yb) = form[i], form[i + 1]
        na, nb = v(E[i][0], E[i][1], 0), v(E[i + 1][0], E[i + 1][1], 0)
        n.vieleck("MesseGrau", [v(a, ya, t1), v(b, yb, t1), v(b, yb, t0), v(a, ya, t0)], st(0.3, 0.0), [(t1, a), (t1, b), (t0, b), (t0, a)], np.array([na, nb, nb, na]))
    for r in "NS":
        R, L = seite(r, s0, t0, s1, t1)
        p = [(s - s0, y) if r == "S" else (s1 - s, y) for s, y in form]
        p = p if r == "S" else p[::-1]
        q = [(0, -1.0), (L, -1.0)] + p[::-1]
        n.vieleck("MesseHell", [R.p(x, y) for x, y in q], (1, 0, 0.3, 1), q, R.a)
        glaswand(n, stufe, R, 8.0, L - 8.0, 0.4, 4.4, 2.0, (2.4,), tief=-0.04)
    for r in "WO":
        R, L = seite(r, s0, t0, s1, t1)
        y = 9.7 if r == "W" else 9.2
        tafelwand(n, stufe, R, 0, L, -1.0, y, "MesseHell")
        glaswand(n, stufe, R, 2.0, L - 2.0, 5.6, 8.4, 2.4, (), tief=-0.04)
        n.stab("MesseRinne", R.p(0, y, -0.1), R.p(L, y, -0.1), kasten_profil(0.24, 0.24), enden=False)
    for q, y in (((28.2, -59.4, 39.3, 2.5), 9.3), ((39.3, -59.4, 59.4, -11.0), 9.7)):
        flachdach(n, stufe, *q, y, "MesseDach", 0.15)
        for r in "NOS":
            R, L = seite(r, *q)
            tafelwand(n, stufe, R, 0, L, -1.0, y, "MesseAlu")
            for ya in (0.5, 4.9):
                glaswand(n, stufe, R, 1.2, L - 1.2, ya + 0.6, ya + 2.6, 1.6, (), tief=-0.04, raum=0)


TEILE = (("spielfeld", spielfeld), ("westkurve", westkurve), ("ostkurve", ostkurve), ("kranz", kranz), ("nordtribuene", nordtribuene), ("haupttribuene", haupttribuene), ("dsc", dsc))
for name, fn in TEILE:
    H.bauen(name, fn)


# ---------------------------------------------------------------- Kollision: begehbare Bahn, Ränge als Schrägen, Gebäude als Körper
def schraege(teil, unten, oben, y0, y1):
    k = H.netz(teil, 2)
    for a, b, c, d in zip(unten[:-1], unten[1:], oben[1:], oben[:-1]):
        k.vieleck("Kollision", [v(a[0], y0, a[1]), v(d[0], y1, d[1]), v(c[0], y1, c[1]), v(b[0], y0, b[1])])


def mauer(teil, a, b, y0, y1):
    H.netz(teil, 2).vieleck("Kollision", [v(a[0], y0, a[1]), v(b[0], y0, b[1]), v(b[0], y1, b[1]), v(a[0], y1, a[1])])


ring(H.netz("spielfeld", 2), "Kollision", bahn(36.5, 8), bahn(48.6, 8), NULL)
H.netz("spielfeld", 2).vieleck("Kollision", [v(-70, NULL, 78), v(-70, NULL, VORFELD), v(45, NULL, VORFELD), v(45, NULL, 78)])
for o, (r0, r1, k_, y0_, dy_), rand, bereiche in ((-1, WEST, 65.0, ((111.0, 236.0),)), (1, OST, 56.5, [x[:2] for x in OSTTEILE])):
    for w0, w1 in bereiche:
        w_ = np.radians(np.linspace(w0, w1, 2 + int((w1 - w0) / 10)))
        l = [[tuple(kurve(r, 0, a, o)[[0, 2]]) for a in w_] for r in (r0, r1, rand)]
        teil = "westkurve" if o < 0 else "ostkurve"
        schraege(teil, l[0], l[1], y0_ + dy_ / 2, y0_ + k_ * dy_)
        schraege(teil, l[1], l[2], y0_ + k_ * dy_, y0_ + k_ * dy_)
s0, s1, t0, t1, k_, y0_, dy_ = NORD
e_ = lambda s, t: (s, schief(s, t))      # noqa: E731
schraege("nordtribuene", [e_(s1, t0), e_(s0, t0)], [e_(s1, t1), e_(s0, t1)], y0_ + dy_ / 2, y0_ + k_ * dy_)
mauer("nordtribuene", e_(s0, t0 + 0.1), e_(s1, t0 + 0.1), -5.0, y0_ + 0.55)
mauer("nordtribuene", e_(s0, t1), e_(s1, t1), -5.0, 5.6)
mauer("nordtribuene", e_(s0, t1 - 0.4), e_(s1, t1 - 0.4), -5.0, 5.6)
for s in (s0, s1):
    mauer("nordtribuene", e_(s, t0), e_(s, t1 - 0.4), -5.0, y0_ + 0.5)
H.netz("nordtribuene", 2).vieleck("Kollision", [v(-60.9, 5.7, -27.3), v(-60.9, 5.9, -12.6), v(40.2, 5.9, -10.6), v(40.2, 5.7, -25.3)])
s0, s1, t0, t1, k_, y0_, dy_ = HAUPT
y1_ = y0_ + k_ * dy_
schraege("haupttribuene", [(s0, t0), (s1, t0)], [(s0, t1), (s1, t1)], y0_ + dy_ / 2, y1_)
schraege("haupttribuene", [(s0, t1), (s1, t1)], [(s0, 109.2), (s1, 109.2)], y1_, y1_)
mauer("haupttribuene", (s0, VORFELD), (s1, VORFELD), -5.0, y0_ + 0.55)
for s in (s0, s1):
    H.netz("haupttribuene", 2).vieleck("Kollision", [v(s, -5, VORFELD), v(s, -5, 109.2), v(s, y1_ + 1.0, 109.2), v(s, y1_ + 1.0, t1), v(s, y0_ + 0.8, VORFELD)])
H.klotz("haupttribuene", -73.0, 109.2, 48.5, 117.0, 15.0, -5.0)
H.klotz("haupttribuene", -62.0, 117.0, 44.0, 122.0, 15.0, -5.0)
H.klotz("haupttribuene", -44.0, 122.0, 27.0, 126.5, 15.0, -5.0)
west_, ost_ = [i for i, p in enumerate(AUSSEN) if p[:2] in ((-81.7, 119.4), (58.3, 120))]
for A in (AUSSEN[:west_ + 1], AUSSEN[ost_:]):
    for s, t, y in teilen(teilen(A, 24), 11)[1:-1]:
        H.klotz("kranz", s - 0.75, t - 0.75, s + 0.75, t + 0.75, 9.0, -5.0)
for s in (-63.4, 42.8):
    for t in (-22.9, -17.3):
        H.klotz("kranz", s - 0.7, schief(s, t) - 1.4, s + 0.7, schief(s, t) + 1.4, 9.0, -5.0)
H.klotz("dsc", -28.7, -59.4, 28.2, 60.2, 11.0, -1.5)
H.klotz("dsc", 28.2, -59.4, 39.3, 2.5, 9.3, -1.5)
H.klotz("dsc", 39.3, -59.4, 59.4, -11.0, 9.7, -1.5)
H.schreiben("messe_sport.glb")
with open(os.path.join(ZIEL, "sitze.json"), "w") as d_:
    json.dump(SITZE, d_, separators=(",", ":"))
print("Sitze", {k: sum(r[5] for r in l[1]) for k, l in SITZE.items()}, "Reihen", sum(len(l[1]) for l in SITZE.values()))
