"""Elbepark Dresden: Einkaufszentrum mit Parkdeck, blaues Einrichtungshaus, Möbelhaus, Stadthaus und Parkplatz.

python elbepark.py <zielordner> [teil ...]
Maße: LoD2 und DOM1 (GeoSN), Orthophoto der Stadt Dresden, Ansichten nach freien Fotos (Commons, Panoramax). Firmennamen und Zeichen fehlen, Schilder sind leer.
x = a quer zum Parkplatz nach Osten, z = b nach Süden, y = Spielhöhe; der Boden liegt zwischen -2 und -4. Nord-, Ost- und Hofseiten ohne Foto sind schlicht gehalten.
"""
import json
import math
import sys

import numpy as np

from teile import (UP, Wand, bauen, kugel, laden, versetzt, waende, zufall)

UNTEN, DECK = -6.2, 8.0
# Stellplatzreihen auf dem Parkdeck [x0, x1, z0, z1], je Platz 2,5 m: Wagen quer zur Reihe entlang x und entlang z
DECKLAENGS = ((0.0, 5.0, 24.0, 224.0), (11.5, 16.5, 24.0, 224.0), (16.6, 21.6, 24.0, 224.0), (28.0, 33.0, 70.0, 166.0), (166.0, 171.0, 34.0, 214.0), (171.1, 176.1, 34.0, 214.0), (184.0, 189.0, 34.0, 214.0), (189.1, 194.1, 34.0, 214.0), (203.0, 208.0, 34.0, 214.0))
DECKQUER = ((56.0, 150.0, 4.0, 9.0), (56.0, 150.0, 16.0, 21.0), (56.0, 150.0, 21.1, 26.1), (56.0, 150.0, 198.0, 203.0), (56.0, 150.0, 216.0, 221.0), (56.0, 150.0, 221.1, 226.1), (66.0, 150.0, 240.0, 245.0))


def deckautos():
    """Wagen auf dem Parkdeck: [x, z, Gier, Kennzahl, Höhe]. Nahe am Aufgang und auf den roten Gehwegen bleibt es frei, ebenso über dem
    Oberlicht der Ladenstraße: Es sitzt dicht unter dem Deck, von innen sähe man sonst die Wagenböden"""
    A = []
    for r, (x0, x1, z0, z1) in enumerate(DECKLAENGS + DECKQUER):
        laengs = r < len(DECKLAENGS)
        for k in range(int(((z1 - z0) if laengs else (x1 - x0)) / 2.5)):
            m = 2.5 * (k + 0.5)
            x, z = ((x0 + x1) / 2, z0 + m) if laengs else (x0 + m, (z0 + z1) / 2)
            if zufall(r, k, 91) > (0.34 if laengs else 0.46) or (abs(x - 22.0) < 11.5 and abs(z - 124.0) < 5.5) or (x > 180.0 and z < 44.0) or (laengs and 20.0 < x < 155.0 and (30.5 < z < 35.5 or 208.5 < z < 213.5)) or any(a - 1.2 < x < e + 1.2 for a, e in ((50.0, 52.0), (102.0, 104.0))):
                continue
            g = (math.pi / 2 if laengs else 0.0) + (math.pi if zufall(r, k, 92) < 0.5 else 0.0) + 0.03 * (zufall(r, k, 93) - 0.5)
            A.append([round(x + 0.2 * (zufall(r, k, 94) - 0.5), 2), round(z + 0.2 * (zufall(r, k, 95) - 0.5), 2), round(g, 3), int(1 + 997 * zufall(r, k, 96) + 17 * k + 29 * r), DECK])
    return A


def gruendach(st, P, y, col=(1, 0, 0.5, 0), rand=0.7):
    """Extensivdach mit Kiesstreifen entlang der Attika, wie er als Brandschutz und zur Entwässerung üblich ist"""
    st.flaeche("Extensivdach", P, y, col)
    if st.s == 2:
        return
    gegen = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(P, P[1:] + P[:1]))
    Q = versetzt(P, [-rand] * len(P))
    if abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(Q, Q[1:] + Q[:1]))) > abs(gegen):      # Umlauf andersherum: dann lag der Streifen außen
        Q = versetzt(P, [rand] * len(P))
    for i in range(len(P)):
        j = (i + 1) % len(P)
        if math.dist(P[i], P[j]) > 0.1:
            st.flaeche("Kies", [tuple(P[i]), tuple(P[j]), tuple(Q[j]), tuple(Q[i])], y + 0.04, col)


def quer(st, mat, a, b, c, d, col=(1, 1, 0.5, 0), uv=None):
    st.eck(mat, [a, b, c, d], col, uv)


def wandzug(st, mat, P, y0, y1, zu=False, col=(1, 1, 0.5, 0), lauf=True):
    """Geschlossene Wände entlang eines Zugs, die Plattenteilung läuft um die Ecken weiter"""
    u = 0.0
    for i in range(len(P) if zu else len(P) - 1):
        a, b = P[i], P[(i + 1) % len(P)]
        l = math.dist(a, b)
        if l > 1e-3:
            w = Wand(st, a, b)
            w.recht(mat, 0, l, y0, y1, 0, col, [(u, y0), (u + l, y0), (u + l, y1), (u, y1)])
        u += l if lauf else 0


def bruestung(st, mat, P, y, zu=True, dick=0.25):
    """Innenseite und Abdeckung einer Brüstung, deren Außenseite die Fassade bildet"""
    if st.s == 2:
        return
    for i in range(len(P) if zu else len(P) - 1):
        a, b = P[i], P[(i + 1) % len(P)]
        l = math.dist(a, b)
        if l < 0.05:
            continue
        w = Wand(st, a, b)
        w.lage(mat, 0, l, y, -dick, 0.04, True)
        Wand(st, b, a).recht(mat, 0, l, y - 0.95, y, dick, (0.8, 0, 0.5, 0))


def gelaender(st, mat, a, b, hoch=1.0, je=1.5, quer_=(0.5, 1.0)):
    l = math.dist(a, b)
    n = max(1, int(round(l / je)))
    p = lambda t, y: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t + y, a[2] + (b[2] - a[2]) * t)          # noqa: E731
    for k in range(n + 1):
        st.stab(mat, p(k / n, 0), p(k / n, hoch), 0.022, 4)
    for q in quer_:
        st.stab(mat, p(0, hoch * q), p(1, hoch * q), 0.022, 4)


# ---------------------------------------------------------------- Einkaufszentrum

PORTAL = (113.5, 134.5)
TOR = (118.2, 129.8)


def bogen(b):
    m, h = (PORTAL[0] + PORTAL[1]) / 2, (PORTAL[1] - PORTAL[0]) / 2
    return -9.4 + 2.8 * (1 - ((b - m) / h) ** 2)


def front(st):
    """Westseite zum Parkplatz: Kragdächer vor beigen Wänden, dazwischen das blaue Portal mit dem Gitterwürfel"""
    boden = -3.9
    for b0, b1, k0, k1 in ((15.1, PORTAL[0] + 1.0, 22.0, 108.0), (PORTAL[1] - 1.0, 229.1, 140.0, 226.0)):
        w = Wand(st, (-1.5, b0), (-1.5, b1))
        w.recht("Elbeige", 0, w.L, boden, 8.9)
        w.recht("Betonhell", 0, w.L, boden, -1.9, 0.05, (0.8, 0, 0.5, 0))
        bruestung(st, "Elbeige", [(-1.5, b0), (-1.5, b1)], 8.9, False)
        u0, u1 = k0 - b0, k1 - b0
        # Kragdach: steigt nach außen, Untersicht warm, Oberseite hell
        yi, ya, t0, t1 = 11.25, 12.15, -1.0, 8.0
        a, b = w.p(u0, yi, t0), w.p(u1, yi, t0)
        c, d = w.p(u1, ya, t1), w.p(u0, ya, t1)
        quer(st, "Kragdach", a, b, c, d, (0.75, 1, 0.5, 0.25), [(u0, 0), (u1, 0), (u1, 9), (u0, 9)])
        q = [(x[0], x[1] + 0.28, x[2]) for x in (a, b, c, d)]
        quer(st, "Weissblech", q[3], q[2], q[1], q[0], (1, 0, 0.5, 0))
        for e, f, g, h in ((d, c, q[2], q[3]), (c, b, q[1], q[2]), (a, d, q[3], q[0]), (b, a, q[0], q[1])):
            quer(st, "Stahl", e, f, g, h, (1, 0, 0.5, 0))
        n = int(round((u1 - u0) / 8.6))
        for k in range(n + 1):
            u = u0 + 0.35 + (u1 - u0 - 0.7) * k / n
            st.stab("Stahl", w.p(u, boden, 6.0), w.p(u, 11.9, 6.0), 0.16 if st.s < 2 else 0.2, 8 if st.s == 0 else 4)
            if st.s == 2:
                continue
            st.stab("Stahl", w.p(u, 8.5, -0.6), w.p(u, 11.3, -0.6), 0.10, 6)
            quer(st, "Stahl", w.p(u - 0.09, 11.0, t0), w.p(u + 0.09, 11.0, t0), w.p(u + 0.09, 11.8, 7.2), w.p(u - 0.09, 11.8, 7.2), (0.7, 0, 0.5, 0.1))
            for s, r in ((-0.09, 1), (0.09, -1)):
                st.eck("Stahl", [w.p(u + s, 11.0, t0), w.p(u + s, 11.8, 7.2), w.p(u + s, 12.05, 7.2), w.p(u + s, 11.25, t0)][::r], (0.7, 0, 0.5, 0.1))
            if st.s == 0:
                st.stab("Stahl", w.p(u, 8.2, 6.0), w.p(u, 11.1, 0.2), 0.05, 5)
        # Stoffbahnen an der Wand, ohne Aufdruck
        farben = ("Schildgrau", "Violett", "Schildgrau", "Rotblech", "Schildgrau", "Blauportal")
        for k in range(n):
            u = u0 + (u1 - u0) * (k + 0.5) / n
            m = farben[(k * 5 + int(b0)) % 6]
            if k % 3 != 1:
                w.leiste(m, u - 2.1, u + 2.1, 0.9, 7.4, 0.12 if st.s < 2 else 0.0, 0.2, "lrou", (1, 0, 0.5, 0))
                if st.s == 0:
                    for y in (0.85, 7.4):
                        w.leiste("Stahl", u - 2.2, u + 2.2, y, y + 0.06, 0.0, 0.24, "lrou")
            else:
                w.leiste("Schildgrau", u - 3.0, u + 3.0, 5.6, 6.7, 0.0, 0.22, "lrou", (1, 0, 0.5, 0.4))
        # Fluchtsteg mit Geländer und Treppe
        if st.s < 2:
            w.leiste("Stahl", u0 + 4, u1 - 4, 0.15, 0.27, 0.0, 1.35, "lrou")
            for k in range(int((u1 - u0 - 8) / 6) + 1):
                u = u0 + 4.2 + 6 * k
                w.leiste("Stahl", u - 0.06, u + 0.06, boden, 0.15, 1.1, 1.22, "lr")
            if st.s == 0:
                gelaender(st, "Stahl", tuple(w.p(u0 + 4, 0.27, 1.32)), tuple(w.p(u1 - 4, 0.27, 1.32)), 1.05, 2.0)
            for u in (u0 + 14, u0 + 46, u1 - 12):
                w.recht("Graublech", u, u + 1.1, 0.27, 2.45, 0.03, (0.9, 0, 0.5, 0))
            s0 = w.p(u1 - 4, 0.2, 0.7)
            s1 = w.p(u1 + 0.5, -2.5, 0.7)
            for s in (-0.55, 0.55):
                st.stab("Stahl", s0 + w.n * s, s1 + w.n * s, 0.06, 4)
            for k in range(14):
                t = (k + 0.5) / 14
                m = s0 + (s1 - s0) * t
                st.quad("Stahl", [m - w.n * 0.55 - w.u * 0.14, m + w.n * 0.55 - w.u * 0.14, m + w.n * 0.55 + w.u * 0.14, m - w.n * 0.55 + w.u * 0.14][::-1], UP)
    # Portal: hohl gebogene Wand aus blauen Tafeln
    n = (24, 12, 6)[st.s]
    hoch, tor = 12.6, 9.9
    B = sorted({PORTAL[0] + (PORTAL[1] - PORTAL[0]) * k / n for k in range(n + 1)} | set(TOR))
    for b0, b1 in zip(B[:-1], B[1:]):
        if b1 - b0 < 1e-3:
            continue
        a, e = (bogen(b0), b0), (bogen(b1), b1)
        drin = TOR[0] - 1e-6 <= b0 and b1 <= TOR[1] + 1e-6
        y0 = tor if drin else boden
        w = Wand(st, a, e)
        uv = lambda y0, y1: [(b0 - PORTAL[0], y0), (b1 - PORTAL[0], y0), (b1 - PORTAL[0], y1), (b0 - PORTAL[0], y1)]          # noqa: B023, E731
        w.recht("Blauportal", 0, w.L, y0, hoch, 0, (1, 1, 0.5, 0), uv(y0, hoch))
        r = Wand(st, (e[0] + 0.6, e[1]), (a[0] + 0.6, a[1]))
        r.recht("Graublech", 0, r.L, 8.0 if drin else boden, hoch, 0, (0.7, 0, 0.5, 0))
        st.eck("Graublech", [(a[0], hoch, a[1]), (e[0], hoch, e[1]), (e[0] + 0.6, hoch, e[1]), (a[0] + 0.6, hoch, a[1])], (1, 0, 0.5, 0))
        if drin and st.s < 2:
            st.eck("Blauportal", [(a[0], tor, a[1]), (a[0] + 1.2, tor, a[1]), (e[0] + 1.2, tor, e[1]), (e[0], tor, e[1])], (0.6, 0, 0.5, 0))
        if st.s == 0 and not drin:                       # helle Knöpfe an den Kreuzungen der Tafeln
            pass
    for b, s in ((PORTAL[0], False), (PORTAL[1], True)):
        w = Wand(st, (bogen(b), b), (bogen(b) + 0.6, b)) if s else Wand(st, (bogen(b) + 0.6, b), (bogen(b), b))
        w.recht("Blauportal", 0, 0.6, boden, hoch, 0, (0.9, 0, 0.5, 0))
    if st.s == 0:
        for i in range(21):
            for j in range(16):
                b, y = PORTAL[0] + 1.05 * i, -3.15 + 1.05 * j
                if y > hoch or y < boden or b > PORTAL[1] - 0.05 or b < PORTAL[0] + 0.05 or (TOR[0] - 0.1 < b < TOR[1] + 0.1 and y < tor + 0.1):
                    continue
                w = Wand(st, (bogen(b - 0.1), b - 0.1), (bogen(b + 0.1), b + 0.1))
                w.recht("Weissblech", w.L / 2 - 0.055, w.L / 2 + 0.055, y - 0.055, y + 0.055, 0.015, (1, 0, 0.5, 0))
    # Glasfront im Portal, unten die offene Windfangtür
    w = Wand(st, (-5.6, TOR[0]), (-5.6, TOR[1]))
    L = w.L
    for u, r in ((0, True), (L, False)):
        if st.s < 2:
            w.seite("Blauportal", u, boden, tor, 0.0, 1.9, r, (0.6, 0, 0.5, 0.2))
    oben = [1.2, 2.4, 3.6, 5.9, 7.1, 8.3, tor]
    w.glasfeld(0, L, oben, 1.45, 0.0, 2, "Blauglas", 8, 3, 0.08, 0.12, riegel=oben[1:-1])
    if st.s < 2:
        for k in range(6):
            w.leiste("Rahmen", -0.0, L, 3.55 + k * 0.42, 3.70 + k * 0.42, 0.25, 0.60, "ou")
    w.leiste("Rahmen", 0, L, 0.75, 1.2, 0.0, 0.5, "ou", (0.7, 0, 0.5, 0.2))
    if st.s == 2:                                        # aus der Ferne ist die Halle dahinter nicht gebaut
        w.recht("Dunkel", 0, L, boden, 0.75)
    elif st.s == 1:
        w.glasfeld(0, L, [boden, 0.75], 1.45, 0.0, 2, "Bueroglas", 4, 33)
    # Würfel aus Stahlgitter mit leeren Tafeln
    a0, a1, b0, b1, y0, y1 = -4.2, 4.2, 119.0, 129.0, 15.0, 26.0
    for a in (a0, 0.0, a1):
        for b in (b0, (b0 + b1) / 2, b1):
            st.stab("Stahl", (a, 8.0, b), (a, y0, b), 0.11, 6 if st.s == 0 else 4)
    if st.s < 2:
        for a in (a0, 0.0, a1):
            st.stab("Stahl", (a, 8.5, b0), (a, y0, (b0 + b1) / 2), 0.06, 4)
            st.stab("Stahl", (a, y0, (b0 + b1) / 2), (a, 8.5, b1), 0.06, 4)
    E = [(a0, b1), (a1, b1), (a1, b0), (a0, b0)]
    for i in range(4):
        p, q = E[i], E[(i + 1) % 4]
        w = Wand(st, p, q)
        n = int(round(w.L / (1.0 if st.s == 0 else 2.0)))
        if st.s < 2:
            for k in range(n + 1):
                u = w.L * k / n
                st.stab("Weissblech", w.p(u, y0 - 0.6, 0.0), w.p(u, y1 + (0.5 if k % 2 == 0 else 0.0), 0.0), 0.055 if k % n else 0.10, 4)
            for k in range(6):
                y = y0 + (y1 - y0) * k / 5
                st.stab("Weissblech", w.p(0, y, 0), w.p(w.L, y, 0), 0.06, 4)
        w.leiste("Schildblau", 0.9, w.L - 0.9, y0 + 3.0, y1 - 1.6, -0.1, 0.22, "lrou", (1, 0, 0.5, 0.75))
        r = Wand(st, q, p)
        r.recht("Graublech", 0.9, w.L - 0.9, y0 + 3.0, y1 - 1.6, -0.1, (0.6, 0, 0.5, 0))


# Außenwand im Uhrzeigersinn der Seiten Süd, Ost, Nord. Die Lücke zwischen SUEDOST und NORD ist die Ausfahrt des Rampenturms (rampe.py)
SUEDOST = [(-1.5, 229.1), (28.1, 229.1), (28.1, 256.5), (64.4, 256.5), (64.4, 249.8), (153.7, 249.8), (153.7, 219.4), (158.0, 219.4), (158.0, 233.6), (159.2, 238.8), (163.9, 244.2), (170.6, 246.2),
           (201.9, 246.2), (209.0, 243.2), (213.0, 237.1), (213.5, 219.4), (214.5, 219.4), (214.5, 181.3), (219.2, 181.3), (219.2, 31.5), (214.6, 31.5)]
NORD = [(206.0, 31.5), (170.0, 31.5), (170.0, -0.9), (14.4, -0.9), (0.6, 12.1), (-1.5, 15.1)]
AUSSEN = SUEDOST + NORD
RAMPEN = [(158.0, 219.4), (158.0, 233.6), (159.2, 238.8), (163.9, 244.2), (170.6, 246.2), (201.9, 246.2), (209.0, 243.2), (213.0, 237.1), (213.5, 219.4)]


def linse(st, x, z, grad):
    """Linsenförmiger Aufbau über den Rolltreppen: Grundriss aus zwei Bögen, Dach halb Blech, halb weiß"""
    n = (12, 6, 4)[st.s]
    w0 = math.radians(grad)
    c, s = math.cos(w0), math.sin(w0)
    p = lambda u, v: (x + u * c - v * s, z + u * s + v * c)          # noqa: E731
    lang, breit = 12.5, 5.6
    U = [-lang + 2 * lang * k / n for k in range(n + 1)]
    v = lambda u: breit * (1 - (u / lang) ** 2)          # noqa: E731
    first = lambda u: 11.4 + 3.6 * (1 - (u / lang) ** 2)          # noqa: E731
    for a, b in zip(U[:-1], U[1:]):
        for sgn, mat in ((1, "Weissblech"), (-1, "Graublech")):
            p0, p1 = p(a, sgn * v(a)), p(b, sgn * v(b))
            f0, f1 = p(a, 0), p(b, 0)
            e = [(p0[0], 11.2, p0[1]), (p1[0], 11.2, p1[1]), (f1[0], first(b), f1[1]), (f0[0], first(a), f0[1])]
            e = e if sgn > 0 else e[::-1]
            if v(a) < 1e-6:
                e = [q for i, q in enumerate(e) if i != (1 if sgn < 0 else 2)] if False else e
            st.eck(mat, e, (1, 0, 0.5, 0))
            w = Wand(st, p0, p1) if sgn > 0 else Wand(st, p1, p0)
            w.scheibe("Blauglas", 0, w.L, 8.2, 11.2, 0.0, w.L / 2, 2.0, 2, zufall(int(x), int(a * 10), sgn + 2))


def einfahrt(st, A, E, u, unten, breite=6.2, hoch=3.0):
    """Einfahrt zur Garage im Haus: hochgezogenes Rolltor, dahinter dunkel, Rammschutz und Höhenbegrenzung. Innen wird nicht gebaut"""
    w = Wand(st, A, E)
    u0, u1, o = u - breite / 2, u + breite / 2, unten + hoch
    w.recht("Dunkel", u0, u1, unten - 1.0, o, 0.03, (0.35, 0, 0.5, 0))
    if st.s == 2:
        return
    w.leiste("Graublech", u0, u1, o - 0.55, o, 0.03, 0.10, "u", (0.7, 1, 0.5, 0))
    w.leiste("Betonhell", u0 - 0.35, u0, unten - 1.0, o + 0.3, 0.0, 0.22, "lrou")
    w.leiste("Betonhell", u1, u1 + 0.35, unten - 1.0, o + 0.3, 0.0, 0.22, "lrou")
    w.leiste("Betonhell", u0 - 0.35, u1 + 0.35, o, o + 0.3, 0.0, 0.24, "lrou")
    for k in (u0 + 0.5, u1 - 0.5):
        st.stab("Stahl", w.p(k, o - 0.5, 1.2), w.p(k, o + 0.2, 0.2), 0.015, 3)
    st.stab("Gelbblech", w.p(u0 + 0.3, o - 0.55, 1.2), w.p(u1 - 0.3, o - 0.55, 1.2), 0.06, 6)


def mall(st):
    """Übrige Wände, Parkdeck mit Stellplätzen, Gründächer, Oberlichter und Rampen"""
    for P in (SUEDOST, NORD):
        wandzug(st, "Elbeige", P, UNTEN + 2.0, 8.9)
        bruestung(st, "Elbeige", P, 8.9, False)
    wandzug(st, "Elbeige", [SUEDOST[-1], NORD[0]], UNTEN + 2.0, DECK)
    st.flaeche("Parkdeck", AUSSEN, DECK, (1, 1, 0.5, 0))
    if st.s < 2:                                        # Rolltore der Anlieferung im Süden und Osten, Türen im Norden
        for A, E, tore in (((64.4, 249.8), (153.7, 249.8), (8, 16, 24, 46, 54)), ((219.2, 181.3), (219.2, 30.9), (12, 20, 60, 68, 110, 118))):
            w = Wand(st, A, E)
            for u in tore:
                w.leiste("Graublech", u, u + 4.0, -2.9, 1.3, 0.0, 0.05, "lrou", (0.85, 1, 0.5, 0))
                w.leiste("Betonhell", u - 0.3, u + 4.3, 1.3, 1.6, 0.0, 1.2, "lrou")
    einfahrt(st, (28.1, 229.1), (28.1, 256.5), 14.9, -2.59)
    einfahrt(st, (213.0, 237.1), (213.5, 219.4), 12.4, -3.03)
    # Rampen im Südosten: gemeinsames Gründach, zwei Trommeln, dazwischen ein offener Kern. Innen nicht gebaut
    wandzug(st, "Elbeige", RAMPEN, 8.9, 11.6)
    wandzug(st, "Elbeige", [RAMPEN[-1], RAMPEN[0]], DECK, 11.6)
    bruestung(st, "Weissblech", RAMPEN, 11.6)
    gruendach(st, RAMPEN, 11.2)
    for x, z, r, y1, dach in ((170.4, 234.2, 6.8, 15.0, "Kies"), (202.0, 235.0, 6.0, 12.5, "Kies"), (184.5, 234.5, 5.6, 11.7, "Dunkel")):
        n = (24, 14, 8)[st.s]
        P = [(x + r * math.cos(-k * 2 * math.pi / n), z + r * math.sin(-k * 2 * math.pi / n)) for k in range(n)]
        waende(st, P, 11.2, y1, "Weissblech" if dach == "Dunkel" else "Betonhell")
        st.flaeche(dach, P, y1, (0.5 if dach == "Dunkel" else 0.9, 0, 0.5, 0))
    for u in (4.5, 50.0):
        einfahrt(st, RAMPEN[-1], RAMPEN[0], u, DECK, hoch=2.6)
    # eingeschossiger Aufbau der Mall mit Gründach, Ladenstraßen und Lichthof
    G = [(34.0, 167.0), (147.0, 167.0), (147.0, 145.0), (154.0, 145.0), (154.0, 41.0), (34.0, 41.0)]
    wandzug(st, "Weissblech", G, DECK, 9.5, True)
    gruendach(st, G, 9.35)
    for x0, x1 in ((34.0, 46.0), (109.0, 122.0)):
        for z in (81.0, 93.0, 106.0, 124.0, 143.0, 151.0, 160.0):
            x = (x0 + x1) / 2
            n = (14, 10, 6)[st.s]
            P = [(x + 2.3 * math.cos(-k * 2 * math.pi / n), z + 2.3 * math.sin(-k * 2 * math.pi / n)) for k in range(n)]
            waende(st, P, 9.35, 9.9, "Stahl")
            if st.s < 2:
                kugel(st, "Milchglas", (x, 9.85, z), (2.1, 0.75, 2.1), n, 4, (1, 0, 0.5, 0.8))
            else:
                st.flaeche("Milchglas", P, 9.95, (1, 0, 0.5, 0.8))
    if st.s < 2:                                       # Wege und Technik auf dem Gründach
        for x0, x1, z0, z1 in ((47.0, 47.6, 42.0, 166.0), (108.0, 108.6, 42.0, 166.0), (34.5, 153.5, 100.0, 100.6), (34.5, 146.0, 139.5, 140.1)):
            st.kasten("Kies", x0, x1, 9.3, 9.42, z0, z1)
        for i, (x, z, a, b, h) in enumerate(((58, 80, 4, 12, 1.8), (70, 62, 6, 5, 2.2), (86, 72, 5, 9, 1.9), (96, 54, 9, 4, 2.0), (60, 152, 4, 4, 2.0), (76, 156, 8, 5, 2.2), (95, 150, 5, 9, 1.8), (134, 88, 9, 5, 2.4), (138, 112, 5, 12, 2.0), (132, 150, 6, 5, 1.8))):
            st.kasten("Graublech", x - a / 2, x + a / 2, 9.3, 9.3 + h, z - b / 2, z + b / 2)
    # ovales Dach über dem Mittelplatz mit gläsernem Ring
    n = (36, 20, 12)[st.s]
    ell = lambda r, s_, y: [(77.5 + r * math.cos(-k * 2 * math.pi / n), y, 124.5 + s_ * math.sin(-k * 2 * math.pi / n)) for k in range(n)]          # noqa: E731
    A, B, C = ell(29.5, 11.5, 9.3), ell(29.5, 11.5, 11.9), ell(26.5, 8.8, 13.0)
    for k in range(n):
        j = (k + 1) % n
        st.eck("Weissblech", [A[k], A[j], B[j], B[k]], (1, 1, 0.5, 0))
        st.eck("Blauglas", [B[k], B[j], C[j], C[k]], (1, 2 / 16, zufall(k, 3), 0.3), [(0, -2.0), (4, -2.0), (4, 0), (0, 0)])
        if st.s == 0:
            st.stab("Weissblech", B[k], C[k], 0.07, 4)
    st.flaeche("Kies", [(q[0], q[2]) for q in C], 13.0, (1, 0, 0.5, 0))
    for x, z, g in ((44.0, 54.0, -45), (44.0, 188.0, 45), (111.0, 55.0, 45), (111.0, 188.0, -45), (149.0, 125.0, 90)):
        linse(st, x, z, g)
    for x, z in ((70.0, 190.0), (85.0, 190.0)):
        kugel(st, "Milchglas", (x, DECK, z), (3.4, 1.9, 3.4), (16, 10, 6)[st.s], 6 if st.s == 0 else 4, (1, 0, 0.5, 0.8))
    if st.s == 2:
        return
    # Stellplätze auf dem Deck: weiße Striche, rote Gehwege, Lichtmaste
    y = DECK + 0.02
    m = lambda x0, x1, z0, z1, mat="Markierung": st.quad(mat, [(x0, y, z1), (x1, y, z1), (x1, y, z0), (x0, y, z0)], UP, [(x0, z1), (x1, z1), (x1, z0), (x0, z0)])          # noqa: E731
    for x0, x1, z0, z1 in ((20.0, 155.0, 32.0, 34.0), (20.0, 155.0, 210.0, 212.0), (50.0, 52.0, 2.0, 32.0), (102.0, 104.0, 2.0, 32.0), (50.0, 52.0, 212.0, 246.0), (102.0, 104.0, 212.0, 246.0)):
        m(x0, x1, z0, z1, "Pflasterrot")
    for x0, x1, z0, z1 in DECKLAENGS:
        for k in range(int((z1 - z0) / 2.5) + 1):
            m(x0, x1, z0 + 2.5 * k - 0.06, z0 + 2.5 * k + 0.06)
    for x0, x1, z0, z1 in DECKQUER:
        for k in range(int((x1 - x0) / 2.5) + 1):
            m(x0 + 2.5 * k - 0.06, x0 + 2.5 * k + 0.06, z0, z1)
    for x, z, w in decklampen():
        leuchte(st, x, DECK, z, 7.0, w)
    for x, z, dx, dz in [(x, z, 0, s) for x, s in ((8.2, 1), (24.8, -1), (180.0, 1), (198.5, -1)) for z in range(56, 206, 36)] + [(x, z, s, 0) for z, s in ((12.5, 1), (207.0, -1), (231.0, 1)) for x in (68, 92, 116, 140)]:
        o = lambda l, q: (x + dx * l - dz * q, y, z + dz * l + dx * q)          # noqa: E731, B023
        for F in ([(-1.6, -0.08), (0.5, -0.08), (0.5, 0.08), (-1.6, 0.08)], [(0.4, -0.32), (1.5, 0.0), (0.4, 0.32)]):
            E = [o(*q) for q in F]
            st.flaeche("Markierung", [(e[0], e[2]) for e in E], y)


def leuchte(st, x, y, z, h, grad, schild=False):
    """Mast mit zwei flachen Leuchten"""
    st.stab("Stahl", (x, y - 0.8, z), (x, y + h, z), 0.075, 6 if st.s == 0 else 4)
    c, s = math.cos(math.radians(grad)), math.sin(math.radians(grad))
    for k in (-1, 1):
        a = (x + 0.15 * k * c, y + h - 0.12, z + 0.15 * k * s)
        b = (x + 0.95 * k * c, y + h + 0.06, z + 0.95 * k * s)
        st.stab("Rahmen", a, b, 0.07, 4)
        q = [(b[0] + (u * c - v * s) * 0.42, b[1] - 0.06, b[2] + (u * s + v * c) * 0.42) for u, v in ((-1, 0.4), (1, 0.4), (1, -0.4), (-1, -0.4))]
        st.eck("Leuchte", q[::-1], (1, 0, 0.5, 1))
        st.eck("Rahmen", [(p[0], p[1] + 0.09, p[2]) for p in q], (1, 0, 0.5, 0))


# ---------------------------------------------------------------- blaues Einrichtungshaus

def nordhaus(st):
    """Blaues Trapezblech, gelbes Kragdach mit Lamellen an den Enden, Glasfront mit rundem Erker. Daneben zwei Parkebenen"""
    P = [(-67.1, -25.6), (113.6, -25.6), (113.7, -116.3), (-67.1, -116.4)]
    top = 9.9
    glas = (27.0, 118.0)                       # Lage der Glasfront entlang der Südwand
    for i in range(4):
        w = Wand(st, P[i], P[(i + 1) % 4])
        s = -0.7 if i == 0 else -1.6
        if i == 0:
            w.flaeche("Blaublech", s, top, [(glas[0], glas[1], s, 7.4)])
            w.recht("Graublech", 0, glas[0], UNTEN + 2, s, 0.0, (0.9, 1, 0.5, 0))
            w.recht("Graublech", glas[1], w.L, UNTEN + 2, s, 0.0, (0.9, 1, 0.5, 0))
        else:
            w.recht("Blaublech", 0, w.L, s, top)
            w.recht("Graublech", 0, w.L, UNTEN, s, 0.0, (0.9, 1, 0.5, 0))
        if st.s < 2:
            w.leiste("Blaublech", 0, w.L, top, top + 0.12, -0.3, 0.06, "lrou", (1, 0, 0.5, 0))
            w.leiste("Stahl", 0, w.L, s - 0.05, s + 0.05, 0.0, 0.05, "ou")
    bruestung(st, "Graublech", P, top)
    gruendach(st, P, top - 0.45)
    if st.s < 2:
        for i in range(14):
            for j in range(6):
                x, z = -58.0 + i * 12.6, -108.0 + j * 14.5
                if (i * 7 + j * 3) % 11 == 0:
                    st.kasten("Graublech", x - 2.0, x + 2.0, top - 0.5, top + 1.3, z - 1.4, z + 1.4)
                else:
                    st.kasten("Milchglas", x - 0.9, x + 0.9, top - 0.5, top + 0.1, z - 0.9, z + 0.9, (1, 0, 0.5, 0.6))
    # Glasfront, Türen, farbige Felder, runder Erker mit Lamellen
    w = Wand(st, P[0], P[1])
    eg = -1.95
    e0, e1 = 44.3, 60.4
    for a, b in ((glas[0], e0), (e1, glas[1])):
        w.glasfeld(a, b, [eg, 1.0, 1.9, 4.6, 7.4], 1.9, -0.25, 1, "Bueroglas", 3, int(a), arten=[1, 0, 0, 0], riegel=[1.9])
        w.recht("Betonhell", a, b, UNTEN + 2, eg, -0.1)
        if st.s < 2:
            w.lage("Blaublech", a, b, 7.4, -0.25, 0, False, (0.6, 0, 0.5, 0))
    felder = (("Gelbblech", 62.0, 65.8, 1.9, 4.6), ("Rotblech", 75.2, 77.1, 1.9, 7.4), ("Weissblech", 84.7, 88.5, 1.9, 4.6), ("Gelbblech", 96.1, 98.0, 1.9, 7.4), ("Blaublech", 103.7, 107.5, 1.9, 4.6), ("Gelbblech", 33.0, 36.5, 1.9, 2.9))
    for m, a, b, y0, y1 in felder:
        w.leiste(m, a, b, y0, y1, -0.25, -0.05 if st.s < 2 else 0.1, "lrou", (1, 0, 0.5, 0.1))
    for t in (66.0, 71.5, 100.0):
        if st.s < 2:
            w.leiste("Gelbblech", t - 2.0, t + 2.0, 0.95, 1.55, -0.25, 1.2, "lrou", (1, 0, 0.5, 0.15))
            for q in (-1.9, -0.95, 0.0, 0.95, 1.9):
                w.leiste("Stahl", t + q - 0.035, t + q + 0.035, eg, 0.95, -0.25, -0.1, "lr")
    n = (18, 10, 6)[st.s]
    m = (e0 + e1) / 2
    r, tief = (e1 - e0) / 2, 3.4
    Q = [(P[0][0] + m - r * math.cos(math.pi * k / n), -25.6 + tief * math.sin(math.pi * k / n)) for k in range(n + 1)]
    for a, b in zip(Q[:-1], Q[1:]):
        v = Wand(st, a, b)
        v.scheibe("Bueroglas", 0, v.L, eg, 1.0, 0.0, v.L / 2, 2.5, 1, zufall(4, int(a[0] * 10)))
        v.scheibe("Bueroglas", 0, v.L, 1.0, 9.4, 0.0, v.L / 2, 2.5, 2, zufall(5, 1))
        if st.s < 2:
            for k in range(9 if st.s == 0 else 5):
                y = 1.2 + k * (0.92 if st.s == 0 else 1.84)
                v.leiste("Gelbblech", 0, v.L, y, y + 0.22, 0.05, 0.55, "ou", (1, 0, 0.5, 0.2))
        else:
            v.recht("Gelbblech", 0, v.L, 3.0, 7.0, 0.1)
    st.flaeche("Gelbblech", Q, 9.4, (0.9, 0, 0.5, 0))
    # Kragdach
    x0, x1, z0, z1 = -50.0, 54.0, -26.6, -12.8
    yi, ya = 9.95, 11.35
    a, b, c, d = (x0, ya, z1), (x1, ya, z1), (x1, yi, z0), (x0, yi, z0)
    quer(st, "Gelbblech", d, c, b, a, (0.8, 1, 0.5, 0.30), [(x0, 0), (x1, 0), (x1, 14), (x0, 14)])
    o = [(p[0], p[1] + 0.35, p[2]) for p in (a, b, c, d)]
    quer(st, "Weissblech", *o, (1, 0, 0.5, 0))
    quer(st, "Gelbblech", a, b, o[1], o[0], (1, 0, 0.5, 0))
    quer(st, "Gelbblech", b, c, o[2], o[1], (1, 0, 0.5, 0))
    quer(st, "Gelbblech", d, a, o[0], o[3], (1, 0, 0.5, 0))
    for s, x in ((-1, x0), (1, x1)):                     # offene Lamellen an beiden Enden
        k = 9 if st.s == 0 else (5 if st.s == 1 else 2)
        for j in range(k):
            t = (j + 0.5) / k
            z, y = z0 + (z1 - z0) * t, yi + (ya - yi) * t + 0.17
            st.kasten("Gelbblech", min(x, x + s * 7.5), max(x, x + s * 7.5), y - 0.15, y + 0.15, z - 0.09, z + 0.09, (1, 0, 0.5, 0.1), True)
        if st.s < 2:
            quer(st, "Gelbblech", *[(x + s * 7.5 + e, y, z) for e, y, z in ((0.1, yi, z0), (0.1, yi + 0.35, z0), (0.1, ya + 0.35, z1), (0.1, ya, z1))][::1 if s > 0 else -1])
            quer(st, "Gelbblech", *[(x + s * 7.5 + e, y, z) for e, y, z in ((-0.1, yi, z0), (-0.1, yi + 0.35, z0), (-0.1, ya + 0.35, z1), (-0.1, ya, z1))][::-1 if s > 0 else 1])
    for k in range(14):
        x = x0 + 0.5 + (x1 - x0 - 1.0) * k / 13
        st.stab("Stahl", (x, UNTEN + 2, -14.6), (x, 11.1, -14.6), 0.13, 8 if st.s == 0 else 4)
        if st.s == 0:
            quer(st, "Gelbblech", (x - 0.1, yi - 0.25, z0), (x + 0.1, yi - 0.25, z0), (x + 0.1, ya - 0.2, z1 + 0.4), (x - 0.1, ya - 0.2, z1 + 0.4), (0.6, 0, 0.5, 0.2))
            for s, q in ((-0.1, 1), (0.1, -1)):
                st.eck("Gelbblech", [(x + s, yi - 0.25, z0), (x + s, ya - 0.2, z1 + 0.4), (x + s, ya, z1 + 0.4), (x + s, yi, z0)][::q], (0.7, 0, 0.5, 0.2))
    if st.s < 2:
        st.stab("Stahl", (x0, 8.6, -14.6), (x1, 8.6, -14.6), 0.07, 5)
        for k in range(9):                              # Fahnenmaste ohne Fahnen, Poller vor dem Eingang
            x = -38.0 + 8.0 * k
            st.stab("Weissblech", (x, -2.8, -8.6), (x, 7.6, -8.6), 0.06, 6)
        for k in range(26):
            x = -46.0 + 3.7 * k
            st.stab("Stahl", (x, -2.9, -10.6), (x, -1.1, -10.6), 0.05, 6)
    # Parkebenen im Osten: Platten auf Stützen, darunter dunkel
    for x0, x1, y in ((113.7, 161.1, 1.0), (161.1, 209.5, -2.0)):
        z0, z1 = (-116.1, -19.7) if x0 < 120 else (-134.0, -19.7)
        R = [(x0, z1), (x1, z1), (x1, z0), (x0, z0)]
        st.flaeche("Parkdeck", R, y, (1, 1, 0.5, 0))
        for i in range(4):
            v = Wand(st, R[i], R[(i + 1) % 4])
            if x0 > 120 and i == 1:                       # offen zur Zufahrt von der Straße
                v.recht("Betonhell", 0, v.L, y - 0.45, y)
                for u0, u1 in ((0, 29.6), (37.0, v.L)):
                    v.recht("Betonhell", u0, u1, y, y + 0.9)
            else:
                v.recht("Betonhell", 0, v.L, y - 0.45, y + 0.9)
            v.recht("Dunkel", 0, v.L, UNTEN, y - 0.45, -0.6, (0.4, 0, 0.5, 0))
            if st.s < 2:
                v.lage("Betonhell", 0, v.L, y - 0.45, -0.6, 0, False, (0.5, 0, 0.5, 0))
                for k in range(int(v.L / 7.6) + 1):
                    u = min(0.3 + 7.6 * k, v.L - 0.3)
                    v.leiste("Betonhell", u - 0.25, u + 0.25, UNTEN, y - 0.45, -0.55, -0.05, "lr")
        if x0 < 120:
            bruestung(st, "Betonhell", R, y + 0.9)
        if st.s < 2:
            for c in range(3):
                x = x0 + 8.0 + c * 16.0
                for k in range(34):
                    z = z1 - 6.0 - 2.5 * k
                    st.quad("Markierung", [(x - 5.0, y + 0.02, z + 0.06), (x + 5.0, y + 0.02, z + 0.06), (x + 5.0, y + 0.02, z - 0.06), (x - 5.0, y + 0.02, z - 0.06)], UP)
                for z in (-40.0, -66.0, -92.0):
                    leuchte(st, x, y, z, 6.5, 0)
    for (a, b) in (((209.5, -19.7), (209.5, -49.3)), ((209.5, -56.7), (209.5, -134.0)), ((209.5, -134.0), (161.1, -134.0)), ((161.1, -19.7), (209.5, -19.7))):      # Brüstung mit Innenseite
        v = Wand(st, b, a)
        v.recht("Betonhell", 0, v.L, -2.0, -1.1, 0.25)
        v.lage("Betonhell", 0, v.L, -1.1, 0.0, 0.25, True)
    zufahrt = [(209.5, -2.0), (227.0, -2.56)]              # Brücke von der Straße, Höhe aus dem DOM
    (x0, y0), (x1, y1) = zufahrt
    st.eck("Parkdeck", [(x0, y0, -49.3), (x1, y1, -49.3), (x1, y1, -56.7), (x0, y0, -56.7)], (1, 0, 0.5, 0))
    for z, k in ((-49.3, 1), (-56.7, -1)):
        q = [(x0, UNTEN, z), (x1, UNTEN, z), (x1, y1, z), (x0, y0, z)]
        st.quad("Betonhell", q if k > 0 else q[::-1], (0, 0, k), [(x0, 0), (x1, 0), (x1, 4), (x0, 4)], (0.8, 0, 0.5, 0))
        for h in (0.5, 1.0):
            st.stab("Stahl", (x0, y0 + h, z), (x1 - 2.0, y1 + h, z), 0.03, 5 if st.s == 0 else 3)
        if st.s == 0:
            for i in range(9):
                t = i / 8 * 15.5 / 17.5
                st.stab("Stahl", (x0 + 17.5 * t, y0 - 0.56 * t, z), (x0 + 17.5 * t, y0 - 0.56 * t + 1.0, z), 0.03, 5)
    st.kasten("Elbeige", 113.4, 129.4, UNTEN, 5.0, -25.7, -13.7)
    w = Wand(st, (113.4, -13.7), (129.4, -13.7))
    w.glasfeld(2.0, 14.0, [-2.4, 0.9, 4.2], 1.7, 0.06, 2, "Bueroglas", 2, 5)
    w.leiste("Stahl", 1.0, 15.0, 4.2, 4.45, 0.0, 2.0, "lrou")


# ---------------------------------------------------------------- Möbelhaus

def dachrand(st, P, y, kanten, vor=1.5):
    """Auskragendes Stahlgitter am Dachrand: Ober- und Untergurt mit Streben"""
    for i in kanten:
        a, b = P[i], P[(i + 1) % len(P)]
        w = Wand(st, a, b)
        if st.s == 2:
            w.leiste("Stahl", 0, w.L, y + 0.2, y + 0.55, 0.0, vor * 0.6, "ou")
            continue
        for d, h, r in ((vor, 0.55, 0.05), (0.25, 1.15, 0.05), (0.1, 0.1, 0.05)):
            st.stab("Stahl", w.p(0, y + h, d), w.p(w.L, y + h, d), r, 4)
        n = int(round(w.L / (1.8 if st.s == 0 else 5.4)))
        for k in range(n):
            u, v = w.L * k / n, w.L * (k + 1) / n
            st.stab("Stahl", w.p(u, y + 0.1, 0.1), w.p(u, y + 0.55, vor), 0.03, 3)
            st.stab("Stahl", w.p(u, y + 1.15, 0.25), w.p(u, y + 0.55, vor), 0.03, 3)
            if st.s == 0:
                st.stab("Stahl", w.p(u, y + 0.55, vor), w.p(v, y + 1.15, 0.25), 0.025, 3)


def suedhaus(st):
    """Weiße Platten über Klinkersockel, rotes Feld, blaue Spiegelglasfront zum Platz, gläserner Giebel am Eingang"""
    O = 13.0
    P = [(-95.4, 333.5), (6.6, 333.5), (14.8, 326.0), (33.9, 326.0), (33.9, 333.5), (215.3, 333.5), (215.3, 257.0), (-88.5, 257.0), (-95.4, 262.8)]
    sockel = -0.4
    # Westseite: Klinker mit Schlitzen der Garage, weiße Platten, rotes Feld im Süden
    w = Wand(st, P[8], P[0])
    w.recht("Klinker", 0, w.L, UNTEN, sockel)
    w.recht("Weissblech", 0, w.L - 20.5, sockel, O)
    w.recht("Rotblech", w.L - 20.5, w.L, sockel, O)
    if st.s < 2:
        for k in range(4):
            u = 12.0 + 11.0 * k
            w.leiste("Dunkel", u, u + 7.5, -3.2, -2.0, 0.0, 0.03, "", (0.4, 0, 0.5, 0))
            w.leiste("Betonhell", u - 0.1, u + 7.6, -2.0, -1.8, 0.0, 0.12, "lrou")
        w.leiste("Schildgrau", w.L - 18.0, w.L - 3.0, 7.0, 10.0, 0.0, 0.18, "lrou", (1, 0, 0.5, 0.5))       # leeres Schild
    # runder Klinkerturm an der Nordwestecke
    n = (16, 10, 6)[st.s]
    T = [(-92.0 + 4.3 * math.cos(-k * 2 * math.pi / n), 260.5 + 4.3 * math.sin(-k * 2 * math.pi / n)) for k in range(n)]
    wandzug(st, "Klinker", T, UNTEN, O + 1.4, True)
    st.flaeche("Kies", T, O + 1.3)
    # Nordseite zur Gasse: wie im Westen, roter Eingang
    w = Wand(st, P[6], P[7])
    w.recht("Klinker", 0, w.L, UNTEN, sockel)
    w.recht("Weissblech", 0, w.L, sockel, O)
    v = Wand(st, (-21.6, 253.9), (-59.0, 253.9))
    for a, e in ((0.0, 9.4), (28.0, v.L)):
        v.recht("Rotblech", a, e, -3.4, 4.6)
    v.recht("Rotblech", 9.4, 28.0, 1.6, 4.6)
    laden(v, 9.4, 28.0, -2.75, 1.6, 1.86, -0.4, nr=7, tuer=[14.0, 19.0, 23.6], mat="Rotblech")
    v.leiste("Schildgrau", 12.0, 25.4, 2.2, 3.9, 0.0, 0.15, "lrou", (1, 0, 0.5, 0.5))
    for a, b in (((-21.6, 257.0), (-21.6, 253.9)), ((-59.0, 253.9), (-59.0, 257.0))):
        Wand(st, a, b).recht("Rotblech", 0, 3.1, -3.4, 4.6)
    st.flaeche("Kies", [(-59.0, 257.0), (-21.6, 257.0), (-21.6, 253.9), (-59.0, 253.9)], 4.6)
    einfahrt(st, P[6], P[7], 215.3 + 4.0, -2.84)
    einfahrt(st, P[8], P[0], 321.0 - 262.8, -6.1)
    # Ostseite schlicht
    w = Wand(st, P[5], P[6])
    w.recht("Klinker", 0, w.L, UNTEN, sockel)
    w.recht("Weissblech", 0, w.L, sockel, O)
    # Südseite West: oben weiß, darunter getöntes Glas, zum Eingang hin ganz verglast und gerundet
    w = Wand(st, P[0], P[1])
    w.recht("Klinker", 0, 62.0, UNTEN, -0.4)
    w.recht("Weissblech", 0, 62.0, -0.4, O)
    w.recht("Weissblech", 62.0, 84.0, 7.4, O)
    w.recht("Klinker", 62.0, w.L, UNTEN, -2.85)
    w.glasfeld(62.0, 84.0, [-2.85, 0.6, 1.3, 4.3, 7.4], 1.83, 0.0, 0, "Blauglas", 4, 1, arten=[1, 0, 0, 0], riegel=[1.3], hell=0.8)
    w.glasfeld(84.0, w.L, [-2.85, 0.6, 4.0, 7.4, 10.6, O], 1.8, 0.0, 2, "Blauglas", 4, 2, arten=[1, 2, 2, 2, 2])
    st.stab("Stahl", w.p(w.L - 1.0, UNTEN + 2, 2.2), w.p(w.L - 1.0, O + 0.2, 2.2), 0.28, 12 if st.s == 0 else 6)
    st.eck("Weissblech", [(6.6 - 12.0, O + 0.05, 333.5), (6.6, O + 0.05, 336.4), (11.5, O + 0.05, 333.6), (14.8, O + 0.05, 326.0), (6.6, O + 0.05, 333.5)][::-1], (0.6, 0, 0.5, 0))
    n = (6, 4, 2)[st.s]                                   # gerundete Glasecke
    C = [(6.6 + 8.2 * math.sin(math.pi / 2 * k / n), 326.0 + 7.5 * math.cos(math.pi / 2 * k / n)) for k in range(n + 1)]
    for i, (a, b) in enumerate(zip(C[:-1], C[1:])):
        v = Wand(st, a, b)
        v.glasfeld(0, v.L, [-2.85, 0.6, 4.0, 7.4, 10.6, O], 2.2, 0.0, 2, "Blauglas", 3, 10 + i, arten=[1, 2, 2, 2, 2])
        v.recht("Klinker", 0, v.L, UNTEN, -2.85)
    # Glasgiebel über dem Haupteingang
    w = Wand(st, P[2], P[3])
    L = w.L
    w.recht("Betonhell", 0, L, UNTEN, -2.85)
    w.glasfeld(0, L, [-2.85, 0.6, 4.0, 7.4, 10.6, 13.6], 1.91, 0.0, 2, "Blauglas", 5, 20, arten=[2, 2, 2, 2, 2])
    st.eck("Blauglas", [w.p(0, 13.6), w.p(L, 13.6), w.p(L / 2, 17.4)], (0.6, 2 / 16, 0.3, 1.0), [(-9, -4), (9, -4), (0, 0)])
    w.leiste("Rotblech", L / 2 - 3.2, L / 2 + 3.2, 1.0, 11.5, 0.05, 0.30, "lrou", (1, 0, 0.5, 0.15))           # Werbebahn ohne Aufdruck
    for s in (-1, 1):
        q = [w.p(L / 2, 17.7, 2.6), w.p(L / 2 + s * (L / 2 + 0.9), 13.5, 2.6), w.p(L / 2 + s * (L / 2 + 0.9), 13.5, -6.0), w.p(L / 2, 17.7, -6.0)]
        q = q if s < 0 else q[::-1]
        st.eck("Blauglas", q, (0.6, 2 / 16, 0.5, 0.8), [(0, -9), (9, -9), (9, 0), (0, 0)])
        st.eck("Graublech", q[::-1], (0.6, 0, 0.5, 0))
        if st.s < 2:
            st.stab("Weissblech", w.p(L / 2, 17.75, 2.6), w.p(L / 2 + s * (L / 2 + 0.9), 13.55, 2.6), 0.14, 5)
            for d in (-1.0, 0.8):
                st.stab("Weissblech", w.p(L / 2, 17.72, d), w.p(L / 2 + s * (L / 2 + 0.9), 13.52, d), 0.08, 4)
    if st.s < 2:
        for t in (5.0, 9.55, 14.1):
            w.leiste("Rahmen", t - 1.5, t + 1.5, -0.45, -0.25, 0.0, 0.35, "ou")
            for q in (-1.5, -0.75, 0.0, 0.75, 1.5):
                w.leiste("Stahl", t + q - 0.03, t + q + 0.03, -2.85, -0.45, 0.0, 0.12, "lr")
    Wand(st, P[3], P[4]).recht("Klinker", 0, 7.5, UNTEN, 1.6)
    v = Wand(st, P[3], P[4])
    v.glasfeld(0, 7.5, [1.6, 4.9, 8.2, O], 1.9, 0.0, 0, "Blauglas", 4, 60)
    # Südseite Ost: Klinkerportal, darüber drei Geschosse Spiegelglas
    w = Wand(st, P[4], P[5])
    w.flaeche("Klinker", UNTEN, 1.6, [(1.4, 15.4, -2.85, 0.6)])
    laden(w, 1.4, 15.4, -2.85, 0.6, 1.75, -3.6, nr=30, tuer=[4.9, 8.4, 11.9], mat="Klinker")
    w.leiste("Schildgrau", 2.0, 14.8, 0.75, 1.5, 0.0, 0.2, "lrou", (1, 0, 0.5, 0.5))
    w.recht("Klinker", 15.4 + 0.0, 15.4, 1.6, 1.7)
    w.glasfeld(0, 60.0, [1.6, 4.9, 5.7, 8.2, 11.3, O], 1.9, 0.0, 0, "Blauglas", 4, 70, riegel=[5.7])
    w.recht("Klinker", 60.0, w.L, 1.6, 4.0)
    w.recht("Weissblech", 60.0, w.L, 4.0, O)
    if st.s < 2:
        for k in range(9):
            u = 64.0 + 13.0 * k
            w.leiste("Graublech", u, u + 4.2, -3.0, 1.1, 0.0, 0.05, "lrou", (0.85, 1, 0.5, 0))
            w.leiste("Betonhell", u - 0.3, u + 4.5, 1.1, 1.4, 0.0, 1.0, "lrou")
    # Dach
    gruendach(st, P, O - 0.05)
    dachrand(st, P, O, (0, 4, 8, 6))
    for x0, x1, z0, z1, h in ((-35.0, -18.0, 287.0, 305.0, 19.0), (60.0, 77.0, 287.0, 305.0, 19.0), (120.0, 131.0, 288.0, 300.0, 16.5)):
        st.kasten("Weissblech", x0, x1, O - 0.1, h, z0, z1)
    R = [(24.0, 301.5), (33.5, 292.0), (24.0, 282.5), (14.5, 292.0)]
    for i in range(4):
        a, b = R[i], R[(i + 1) % 4]
        Wand(st, a, b).recht("Stahl", 0, math.dist(a, b), O - 0.1, 13.6)
        st.eck("Blauglas", [(a[0], 13.6, a[1]), (b[0], 13.6, b[1]), (24.0, 15.9, 292.0)], (1, 2 / 16, 0.3 + 0.1 * i, 0.6), [(-5, -5), (5, -5), (0, 0)])
    if st.s < 2:
        for i in range(8):                              # Solarfelder im Osten
            x = 138.0 + 9.0 * i
            for z0, z1 in ((264.0, 290.0), (298.0, 326.0)):
                st.eck("Solar", [(x, O + 0.15, z1), (x + 7.4, O + 0.95, z1), (x + 7.4, O + 0.95, z0), (x, O + 0.15, z0)], (1, 1, 0.5, 0))
        for i in range(12):
            st.kasten("Graublech", -80.0 + i * 16.0, -77.6 + i * 16.0, O - 0.1, O + 1.1, 270.0 + (i % 3) * 18.0, 272.4 + (i % 3) * 18.0)


# ---------------------------------------------------------------- Stadthaus an der Lommatzscher Straße

def stadthaus(st):
    """Kinoblock aus Kalksteinplatten, lange verglaste Front mit flachem Dach auf Rundstützen, blaue Wandscheibe und Schilderturm"""
    eg = -2.75
    K = [(44.1, 380.4), (46.6, 354.6), (88.0, 358.6), (88.2, 354.9), (111.4, 357.1), (111.0, 361.0), (149.9, 364.8), (147.4, 391.0), (43.0, 389.5)]
    # Blöcke der Säle
    for Q, y in (([(43.3, 389.5), (86.6, 393.3), (89.9, 358.6), (46.6, 354.6)], 14.6), ([(86.6, 393.3), (108.3, 395.2), (111.4, 357.1), (88.2, 354.9)], 16.4), ([(108.3, 395.2), (146.9, 399.0), (149.9, 364.8), (111.0, 361.0)], 14.6)):
        wandzug(st, "Kalkstein", Q, UNTEN + 2, y, True)
        gruendach(st, Q, y - 0.35)
        bruestung(st, "Kalkstein", Q, y)
    w = Wand(st, (46.6, 354.6), (43.3, 389.5))           # zum Platz: kleine quadratische Fenster, Plakatrahmen, Läden
    for k in range(7):
        u = 3.2 + 4.7 * k
        w.leiste("Rahmen", u, u + 0.95, 12.1, 13.05, 0.0, 0.03, "lrou", (0.5, 0, 0.5, 0))
    for k, m in enumerate(("Schildblau", "Schildgrau", "Schildblau")):
        u = 5.2 + 9.6 * k
        w.leiste(m, u, u + 7.6, 3.4, 10.4, 0.0, 0.25, "lrou", (1, 0, 0.5, 0.35))
        if st.s == 0:
            for a, b, c, d in ((u - 0.15, u + 7.75, 3.25, 3.4), (u - 0.15, u + 7.75, 10.4, 10.55), (u - 0.15, u, 3.4, 10.4), (u + 7.6, u + 7.75, 3.4, 10.4)):
                w.leiste("Rahmen", a, b, c, d, 0.0, 0.32, "lrou")
    w.glasfeld(1.5, 33.5, [eg, 0.3, 1.2], 1.78, 0.05, 1, "Bueroglas", 3, 1, riegel=[0.3])
    w.leiste("Stahl", 1.0, 34.0, 1.2, 1.42, 0.0, 1.6, "lrou")
    v = Wand(st, (149.9, 364.8), (46.6, 354.6))
    # Glasfront in Wellen: Messpunkte aus dem LoD2
    G = [(40.0, 423.4), (48.8, 425.4), (57.4, 426.4), (68.3, 426.3), (77.0, 425.4), (83.5, 424.9), (92.1, 425.2), (97.1, 425.8), (103.9, 426.5), (111.0, 427.5), (117.2, 429.4), (125.6, 432.6), (134.3, 433.3), (141.0, 432.4)]
    ys = [eg, 0.9, 1.7, 5.0, 5.8, 9.0, 11.2]
    for i, (a, b) in enumerate(zip(G[:-1], G[1:])):
        w = Wand(st, a, b)
        w.recht("Betonhell", 0, w.L, UNTEN + 2, eg)
        w.glasfeld(0, w.L, ys, 1.75, 0.0, 1, "Bueroglas", 3, 10 + i, arten=[1, 1, 0, 0], riegel=[1.7, 5.8], hell=0.9)
        if st.s < 2:
            for y in (1.3, 5.4):
                w.leiste("Graublech", 0, w.L, y - 0.38, y + 0.38, 0.0, 0.06, "ou", (1, 0, 0.5, 0))
        if st.s == 0 and i % 2 == 0:
            for y in (2.3, 2.55, 2.8):
                w.leiste("Stahl", 0, w.L, y, y + 0.05, 0.12, 0.17, "ou")
    for a, b, k in (((43.3, 389.5), (40.0, 423.4), 3), ((141.0, 432.4), (146.9, 399.0), 4)):
        w = Wand(st, a, b)
        w.recht("Betonhell", 0, w.L, UNTEN + 2, eg)
        w.glasfeld(0, w.L, ys, 1.8, 0.0, 1, "Bueroglas", 3, 40 * k, arten=[1, 1, 0, 0], riegel=[1.7, 5.8])
    # Dach: flache graue Platte, vorn gerade Kante auf hohen Rundstützen
    D = [(38.4, 428.2), (96.0, 433.0), (142.6, 437.0), (147.6, 398.0), (43.2, 388.8)]
    y = 11.4
    st.flaeche("Graublech", D, y, (0.7, 0, 0.5, 0.35), oben=False)
    gruendach(st, D, y + 0.75)
    for i in (0, 1, 2, 4):
        a, b = D[i], D[(i + 1) % 5]
        w = Wand(st, a, b)
        w.recht("Weissblech", 0, w.L, y, y + 0.8, 0, (1, 0, 0.5, 0))
    for k in range(13):
        t = (k + 0.5) / 13
        x = 40.0 + 101.0 * t
        z = 428.3 + (x - 38.4) * 8.8 / 104.2 - 1.0
        if 95.5 < x < 105.5:
            continue
        st.stab("Stahl", (x, UNTEN + 2, z), (x, y, z), 0.24, (12, 7, 4)[st.s], (0.9, 0, 0.5, 0))
    # Schilderturm: Stahlfachwerk mit leeren Tafeln
    x0, x1, z0, z1, h = 96.7, 103.6, 430.6, 437.4, 21.0
    for x in (x0, x1):
        for z in (z0, z1):
            st.stab("Rahmen", (x, UNTEN + 2, z), (x, h, z), 0.17, 6 if st.s == 0 else 4)
    if st.s < 2:
        for k in range(9):
            yy = 0.5 + k * 2.55
            for p, q in (((x0, z0), (x1, z0)), ((x1, z0), (x1, z1)), ((x1, z1), (x0, z1)), ((x0, z1), (x0, z0))):
                st.stab("Rahmen", (p[0], yy, p[1]), (q[0], yy, q[1]), 0.07, 4)
                if yy < 11.0 and st.s == 0:
                    st.stab("Rahmen", (p[0], yy, p[1]), (q[0], yy + 2.55, q[1]), 0.045, 4)
    E = [(x0, z1), (x1, z1), (x1, z0), (x0, z0)]
    for i in range(4):
        w = Wand(st, E[i], E[(i + 1) % 4])
        w.leiste("Schildgrau" if i % 2 else "Schildblau", 0.1, w.L - 0.1, 13.4, h - 0.1, 0.0, 0.25, "lrou", (1, 0, 0.5, 0.6))
    w = Wand(st, (97.1, 425.8), (103.9, 426.5))
    # Blaue Wandscheibe quer durch das Haus, westlich mit großem Ausschnitt frei vor dem Platz
    a, b = (14.0, 403.2), (150.5, 432.3)
    w = Wand(st, a, b)
    r = Wand(st, b, a)
    L = w.L
    auf, zu = 5.0, 17.5                                    # Ausschnitt
    top = lambda u: 17.0 - 3.0 * u / L          # noqa: E731
    teile = [(0.0, auf, UNTEN + 2), (auf, zu, 5.2), (zu, 27.0, UNTEN + 2), (27.0, L - 8.0, 10.9), (L - 8.0, L, UNTEN + 2)]
    for u0, u1, y0 in teile:
        for v, s in ((w, 1), (r, -1)):
            p = [(u0, y0), (u1, y0), (u1, top(u1)), (u0, top(u0))]
            q = [v.p(k if s > 0 else L - k, h_, 0.3) for k, h_ in p]
            st.quad("Violett", q if s > 0 else q[::-1], v.n, p if s > 0 else p[::-1], (1, 1, 0.5, 0))
        st.eck("Violett", [w.p(u0, top(u0), 0.3), w.p(u1, top(u1), 0.3), w.p(u1, top(u1), -0.3), w.p(u0, top(u0), -0.3)], (1, 0, 0.5, 0))
        if y0 > 0:
            w.lage("Violett", u0, u1, y0, -0.3, 0.3, False, (0.6, 0, 0.5, 0))
    for u, q in ((0.0, False), (auf, True), (zu, False), (L, True)):
        w.seite("Violett", u, UNTEN + 2, 5.2 if 0 < u < L else top(u), -0.3, 0.3, q, (0.8, 0, 0.5, 0))
    if st.s < 2:
        for x, z, a_, b_, h_ in ((60.0, 405.0, 9.0, 5.0, 2.2), (100.0, 406.0, 12.0, 4.0, 2.0), (126.0, 400.5, 7.0, 3.0, 1.8), (80.0, 412.0, 5.0, 3.0, 2.4)):
            st.kasten("Graublech", x - a_ / 2, x + a_ / 2, 12.0, 12.1 + h_, z - b_ / 2, z + b_ / 2)


# ---------------------------------------------------------------- Parkplatz

GASSEN = (8.0, 25.6, 43.9, 61.6, 79.0, 96.1, 114.1, 131.6, 149.4, 166.1, 183.1, 201.0, 217.9)
WEST, OST, WEG = -89.5, -19.0, (-42.0, -39.2)


MASTE = (-84.2, -54.1, -37.9, -24.6)                          # Lage aus der Karte


def decklampen():
    """Maste auf dem Parkdeck: [(x, z, Richtung)]"""
    return [(x, z, 0) for x, Z in ((16.5, range(30, 226, 24)), (171.0, range(40, 214, 26)), (189.0, range(40, 214, 26))) for z in Z] + [(x, z, 90) for z in (21.0, 221.0) for x in range(64, 150, 20)]


def reihen():
    """Doppelreihen zwischen den Fahrgassen: [(Anfang, Mitte, Ende)] in b"""
    R = [(-0.6, -0.6, 4.7)]
    for a, b in zip(GASSEN[:-1], GASSEN[1:]):
        R.append((a + 3.25, (a + b) / 2, b - 3.25))
    R.append((GASSEN[-1] + 3.25, 226.6, 226.6))
    return R


def ost(i):
    """Östliches Ende einer Reihe. An den beiden nördlichen schwenkt die Fahrgasse der Karte nach innen, sie enden deshalb früher"""
    return (-25.5, -24.5)[i] if i < 2 else OST


def grund(a, b):
    """Gelände am Parkplatz, aus dem DGM gemittelt"""
    t = min(max(b / 200.0, 0.0), 1.0)
    w = min(max((-17.0 - a) / 74.0, 0.0), 1.0)
    return -2.05 - 1.0 * t - 0.75 * w * (1 - 0.35 * t)


def hecke(st, A, E, breit, hoch, seed):
    """Geschnittene Hecke mit unruhiger Oberfläche und runden Schultern, folgt dem Gelände"""
    L = math.dist(A, E)
    d = ((E[0] - A[0]) / L, (E[1] - A[1]) / L)
    q = (-d[1], d[0])
    if st.s:
        n = max(1, int(L / 12.0))
        for k in range(n):
            a, e = L * k / n, L * (k + 1) / n
            g = grund(A[0] + d[0] * (a + e) / 2, A[1] + d[1] * (a + e) / 2)
            P = [(A[0] + d[0] * t + q[0] * s * breit * 0.95, A[1] + d[1] * t + q[1] * s * breit * 0.95) for t, s in ((a, 1), (e, 1), (e, -1), (a, -1))]
            waende(st, P, g - 0.4, g + hoch, "Hecke")
            st.flaeche("Hecke", P, g + hoch, (0.9, 0, 0.5, 0))
        return
    form = ((-1.0, -0.15, 0.62), (-1.04, 0.62, 0.9), (-0.66, 1.0, 1.0), (0.66, 1.0, 1.0), (1.04, 0.62, 0.9), (1.0, -0.15, 0.62))      # quer, hoch, Verdeckung
    n = max(1, int(round(L / 0.45)))
    R = []
    for k in range(n + 1):
        t = L * k / n
        x, z = A[0] + d[0] * t, A[1] + d[1] * t
        g = grund(x, z)
        R.append([(x + q[0] * (f * breit + 0.24 * (zufall(seed, k, j) - 0.5)), g + h * hoch + (0.22 * (zufall(seed, k, j + 9) - 0.5) + 0.10 * math.sin(t * 0.9 + seed) if h > 0 else -0.1), z + q[1] * (f * breit + 0.24 * (zufall(seed, k, j) - 0.5))) for j, (f, h, c) in enumerate(form)])
    N = [(-q[0], 0.1, -q[1]), (-0.9 * q[0], 0.45, -0.9 * q[1]), (-0.35 * q[0], 0.94, -0.35 * q[1]), (0.35 * q[0], 0.94, 0.35 * q[1]), (0.9 * q[0], 0.45, 0.9 * q[1]), (q[0], 0.1, q[1])]
    s = 0.0
    for j in range(5):
        b = math.dist(R[0][j], R[0][j + 1])
        for k in range(n):
            P = [R[k][j], R[k + 1][j], R[k + 1][j + 1], R[k][j + 1]]
            m = [tuple(np.asarray(v) + 0.5 * (np.array([zufall(seed, kk, j, 1), zufall(seed, kk, j, 2), zufall(seed, kk, j, 3)]) - 0.5)) for v, kk in ((N[j], k), (N[j], k + 1), (N[j + 1], k + 1), (N[j + 1], k))]
            m = [tuple(np.asarray(v) / np.linalg.norm(v)) for v in m]
            u0, u1 = L * k / n, L * (k + 1) / n
            T = [(u0, s), (u1, s), (u1, s + b), (u0, s + b)]
            C = [(form[i][2] * (0.8 + 0.2 * zufall(seed, kk, i, 5)), 0, 0.5, 0) for i, kk in ((j, k), (j, k + 1), (j + 1, k + 1), (j + 1, k))]
            g_ = np.cross(np.subtract(P[1], P[0]), np.subtract(P[2], P[0]))
            if g_ @ np.asarray(N[j], float) < 0:
                P, m, T, C = P[::-1], m[::-1], T[::-1], C[::-1]
            st.quad("Hecke", P, m, T, C)
        s += b
    for R_, r in ((R[0], -1), (R[-1], 1)):                 # Stirnseiten
        for i in ((0, 1, 4, 5), (1, 2, 3, 4)):
            st.quad("Hecke", [R_[j] for j in (i if r < 0 else i[::-1])], (d[0] * r, 0, d[1] * r), None, (0.7, 0, 0.5, 0))


def parkplatz(st):
    """Hecken, Baumscheiben, Lichtmaste mit leeren Reihenschildern, Boxen für Einkaufswagen, Poller, Häuschen"""
    for i, (b0, m, b1) in enumerate(reihen()):
        doppelt = b0 < m < b1
        z = m if doppelt else (b0 - 0.5 if i == 0 else b1 + 0.5)
        for a0, a1 in ((WEST, WEG[0] - 0.4), (WEG[1] + 0.4, ost(i))):
            hecke(st, (a0, z), (a1, z), 0.42, 0.68, 2 * i + int(a0 > -60))
        for x in (WEST - 1.3, ost(i) + 1.3):                # bepflanzte Köpfe der Reihen
            g = grund(x, z)
            r0, r1 = (b0 + 0.3, b1 - 0.3)
            hecke(st, (x, r0), (x, r1), 0.95, 0.55, 60 + 2 * i + int(x > -60))
            if st.s < 2:
                for s in (-1.15, 1.15):
                    st.kasten("Betonhell", x + s - 0.06, x + s + 0.06, g - 0.4, g + 0.12, r0 - 0.2, r1 + 0.2)
        if st.s < 2 and doppelt:
            for j, x in enumerate(MASTE):
                g = grund(x, z)
                leuchte(st, x, g, z, 8.2, 90)
                if j == 3:                                 # Reihenschild, zwei Felder
                    for s in (-0.55, 0.55):
                        st.kasten("Weissblech", x - 0.05, x + 0.05, g + 4.7, g + 5.7, z + s - 0.45, z + s + 0.45, (1, 0, 0.5, 0), True)
    # Boxen für Einkaufswagen: Bügel, flaches Dach, Wagenreihen
    for x, z in ((-36.5, 47.0 + 5.9), (-36.5, 99.3 + 5.7), (-36.5, 152.6 + 5.1), (-45.0, 186.4 + 5.7)):
        g = grund(x, z)
        if st.s == 2:
            st.kasten("Graublech", x - 1.2, x + 1.2, g + 2.2, g + 2.35, z - 4.6, z + 4.6)
            continue
        st.kasten("Milchglas", x - 1.25, x + 1.25, g + 2.25, g + 2.33, z - 4.6, z + 4.6, (1, 0, 0.5, 0), True)
        for s in (-1.15, 1.15):
            for t in (-4.4, -1.5, 1.5, 4.4):
                st.stab("Stahl", (x + s, g - 0.4, z + t), (x + s, g + 2.25, z + t), 0.03, 5)
            for h in (0.35, 0.95):
                st.stab("Stahl", (x + s, g + h, z - 4.4), (x + s, g + h, z + 4.4), 0.025, 5)
        for s in (-0.55, 0.55):
            n = 12 if st.s == 0 else 1
            for k in range(n):
                wagen(st, x + s, g, z - 3.6 + 0.30 * k + 0.35 * zufall(int(z), k // 20), lang=3.6 if st.s else 0)
    # Häuschen vor dem Eingang
    g = grund(-22.0, 110.0)
    st.kasten("Weissblech", -25.0, -19.5, g - 0.5, g + 3.0, 107.4, 112.2)
    st.kasten("Graublech", -25.5, -19.0, g + 3.0, g + 3.25, 106.9, 112.7, boden=True)
    v = Wand(st, (-19.5, 112.2), (-19.5, 107.4))
    v.glasfeld(0.4, 4.4, [g + 0.3, g + 2.6], 1.3, 0.04, 1, "Bueroglas", 3, 9)
    if st.s < 2:
        for k in range(18):                                # Poller vor dem Portal
            b = 113.0 + 1.3 * k
            if 119.0 < b < 125.5:
                continue
            g = grund(-10.9, b)
            st.stab("Stahl", (-10.9, g - 0.3, b), (-10.9, g + 1.0, b), 0.05, 7)
        for b in (116.2, 131.4):
            g = grund(-9.8, b)
            st.kasten("Stahl", -10.15, -9.65, g - 0.2, g + 0.95, b - 0.25, b + 0.25)


def wagen(st, x, g, z, lang=0.0):
    """Einkaufswagen in der Reihe: Korb, Gestell, Schiebegriff. lang: zusammengefasster Block der mittleren Stufe"""
    if lang:
        st.kasten("Stahl", x - 0.26, x + 0.26, g + 0.45, g + 1.0, z, z + lang)
        return
    st.stab("Stahl", (x - 0.27, g + 1.0, z), (x + 0.27, g + 1.0, z), 0.018, 4)
    for s in (-0.25, 0.25):
        st.stab("Stahl", (x + s, g + 0.12, z + 0.05), (x + s * 0.8, g + 1.0, z), 0.012, 3)
        st.stab("Stahl", (x + s, g + 0.95, z), (x + s * 0.8, g + 0.88, z + 0.8), 0.010, 3)
        st.stab("Stahl", (x + s, g + 0.12, z + 0.05), (x + s * 0.7, g + 0.12, z + 0.75), 0.012, 3)
        st.stab("Stahl", (x + s * 0.9, g + 0.50, z + 0.08), (x + s * 0.75, g + 0.55, z + 0.78), 0.010, 3)
    st.eck("Gitterkorb", [(x - 0.24, g + 0.5, z + 0.08), (x + 0.24, g + 0.5, z + 0.08), (x + 0.25, g + 0.95, z + 0.02), (x - 0.25, g + 0.95, z + 0.02)][::-1], (1, 1, 0.5, 0))


def belag():
    """Belag und Markierung des Parkplatzes sowie geparkte Autos, je Kachel eine Datei (Grenze bei z = -3800)"""
    c, s = math.cos(0.17488), math.sin(0.17488)
    welt_z = lambda a, b: -3980.0 - s * a + c * b          # noqa: E731
    F = {5658: [], 5660: []}
    A = {5658: [], 5660: []}

    def rein(m, a0, b0, a1, b1, h, fugen, weit):
        F[5660 if welt_z((a0 + a1) / 2, (b0 + b1) / 2) < -3800 else 5658].append([m, round(a0, 2), round(b0, 2), round(a1, 2), round(b1, 2), h, fugen, weit])

    for i, (b0, m, b1) in enumerate(reihen()):
        halb = [(b0, m - 0.45, 1), (m + 0.45, b1, -1)] if b0 < m < b1 else [(b0, b1, -1 if i == 0 else 1)]
        for h0, h1, blick in halb:
            for a0, a1 in ((WEST, WEG[0] - 0.4), (WEG[1] + 0.4, ost(i))):
                n = int((a1 - a0) / 2.5)
                br = (a1 - a0) / n
                for k in range(0, n, 4):
                    rein("Pflaster", a0 + k * br, h0, a0 + min(k + 4, n) * br, h1, 0.03, 1, 650)
                for k in range(n + 1):
                    rein("Markierung", a0 + k * br - 0.05, h0, a0 + k * br + 0.05, h1, 0.045, 0, 170)
                for k in range(n):
                    z = zufall(i, k, int(h0 * 10), 7)
                    voll = 0.86 if a0 > -40 else 0.72
                    if z > voll or any(abs(a0 + (k + 0.5) * br - x) < 2.6 and h0 - 1 < q < h1 + 1 for x, q in ((-36.5, 52.9), (-36.5, 105.0), (-36.5, 157.7), (-45.0, 192.1))) or (a0 + k * br > -27.0 and 102.0 < (h0 + h1) / 2 < 113.0):
                        continue
                    x = a0 + (k + 0.5) * br + 0.16 * (zufall(i, k, 1) - 0.5)
                    t = (h0 + h1) / 2 + 0.3 * (zufall(i, k, 2) - 0.5)
                    gier = (0.0 if zufall(i, k, 4) < 0.7 else math.pi) + (0.0 if blick > 0 else math.pi) + 0.03 * (zufall(i, k, 5) - 0.5)
                    A[5660 if welt_z(x, t) < -3800 else 5658].append([round(x, 2), round(t, 2), round(gier, 3), int(1 + 997 * zufall(i, k, 6) + 13 * k + 31 * i)])
    for q in deckautos():
        A[5660 if welt_z(q[0], q[1]) < -3800 else 5658].append(q)
    # Gehweg quer durch die Reihen, Zebrastreifen über die Gassen und zum Eingang
    R = reihen()
    for b0, _, b1 in R:
        rein("Plattenweg", WEG[0], b0, WEG[1], b1, 0.035, 1, 420)
    for g in GASSEN:
        for k in range(5):
            b = g - 2.6 + 1.15 * k
            rein("Markierung", WEG[0], b, WEG[1], b + 0.55, 0.04, 0, 260)
    for k in range(5):
        rein("Markierung", -17.1 + 1.15 * k, 119.0, -16.55 + 1.15 * k, 123.4, 0.04, 0, 260)
    for b0, b1 in ((16.0, 113.0), (113.0, 135.0), (135.0, 228.0)):
        x = -11.2
        b = b0
        while b < b1 - 0.1:
            e = min(b + 20.0, b1)
            rein("Plattenweg", x, b, -1.6, e, 0.035, 1, 420)
            b = e
    for a in range(-50, 54, 20):                              # Gehweg vor dem blauen Haus
        rein("Plattenweg", a, -25.5, a + 20, -11.2, 0.035, 1, 420)
    for a in range(-60, 14, 18):                              # Platz zwischen Möbelhaus und Stadthaus
        rein("Kleinpflaster", a, 352.0, a + 18, 384.0, 0.035, 1, 420)
        rein("Plattenweg", a, 334.0, a + 18, 352.0, 0.035, 1, 420)
    for b in range(334, 424, 18):
        rein("Plattenweg", 14.0, b, 43.0 if b > 352 else 46.0, b + 18, 0.035, 1, 420)
    # Leuchten für die Straßenbeleuchtung des Spiels: [x, z, Höhe über Gelände, Höhe des Bodens oder null für Gelände]
    L = {k: [] for k in F}
    # Nur jeder zweite Mast zählt mit, auf beiden Seiten abwechselnd: Die Reihen stehen so dicht, dass sich sonst vier Lichter überlagern.
    # Das Licht sitzt knapp unter einer der beiden Leuchten, in der Mastachse würfe der eigene Mast einen breiten Keil aus Schatten
    for i, (b0, m, b1) in enumerate(q for q in reihen() if q[0] < q[1] < q[2]):
        for j, x in enumerate(MASTE):
            if (i + j) % 2 == 0:
                t = m + (0.95 if j % 4 < 2 else -0.95)
                L[5660 if welt_z(x, t) < -3800.0 else 5658].append([x, round(t, 2), 8.05, None])
    for x, z, w in decklampen()[::2]:                          # auch hier nur jeder zweite, sonst brannte der helle Beton aus
        q = 0.95 if x < 100 else -0.95                         # zur Mitte des Decks
        L[5660].append([x + (q if w == 0 else 0.0), z + (0.0 if w == 0 else 0.95 if z < 100 else -0.95), DECK + 6.85, DECK])
    return {k: {"flaechen": F[k], "autos": A[k], "licht": L[k]} for k in F}


# ---------------------------------------------------------------- Kollision

def k_front(k):
    u = -6.2
    for b0, b1 in ((15.1, PORTAL[0]), (PORTAL[1], 229.1)):
        waende(k, [(-1.5, b0), (-1.5, b1)], u, 8.9, zu=False)
    B = [PORTAL[0] + (PORTAL[1] - PORTAL[0]) * i / 8 for i in range(9)]
    for b0, b1 in zip(B[:-1], B[1:]):
        if b1 <= TOR[0] + 0.5 or b0 >= TOR[1] - 0.5:
            waende(k, [(bogen(b0), b0), (bogen(b1), b1), (bogen(b1) + 0.6, b1), (bogen(b0) + 0.6, b0)], u, 12.6)
    waende(k, [(-5.6, TOR[0]), (-5.6, TOR[1])], 0.75, 12.6, zu=False)
    for s, e in ((-9.0, 1), (-9.0, -1)):
        b = TOR[0] if e > 0 else TOR[1]
        waende(k, [(-9.0, b), (-1.5, b)] if e < 0 else [(-1.5, b), (-9.0, b)], u, 9.9, zu=False)
    for b0, k0, k1 in ((15.1, 22.0, 108.0), (133.5, 140.0, 226.0)):
        n = int(round((k1 - k0) / 8.6))
        for i in range(n + 1):
            b = k0 + 0.35 + (k1 - k0 - 0.7) * i / n
            k.kasten("K", -7.65, -7.35, u, 11.8, b - 0.15, b + 0.15)
        k.eck("K", [(-0.5, 11.4, k0), (-0.5, 11.4, k1), (-9.5, 12.3, k1), (-9.5, 12.3, k0)])


def k_mall(k):
    for P in (SUEDOST, NORD):
        waende(k, P, UNTEN, 8.9, zu=False)
    waende(k, [SUEDOST[-1], NORD[0]], UNTEN, DECK, zu=False)
    waende(k, RAMPEN, DECK, 11.6)
    k.flaeche("K", RAMPEN, 11.2)
    k.flaeche("K", AUSSEN, DECK)
    waende(k, [(34.0, 167.0), (154.0, 167.0), (154.0, 41.0), (34.0, 41.0)], DECK, 9.4)
    k.flaeche("K", [(34.0, 167.0), (154.0, 167.0), (154.0, 41.0), (34.0, 41.0)], 9.4)


def k_nordhaus(k):
    k.kasten("K", -67.1, 113.6, UNTEN, 9.6, -116.3, -25.6)
    k.kasten("K", -20.0, -10.0, UNTEN, 9.4, -25.6, -22.6)
    k.kasten("K", 113.6, 161.1, UNTEN, 1.0, -116.1, -19.7)
    k.kasten("K", 161.1, 209.5, UNTEN, -2.0, -134.0, -19.7)
    k.kasten("K", 113.4, 129.4, UNTEN, 5.0, -25.7, -13.7)
    for x0, x1, z0, z1, y in ((113.6, 161.1, -19.95, -19.7, 1.0), (113.6, 161.1, -116.1, -115.85, 1.0), (113.6, 113.85, -116.1, -19.7, 1.0), (160.85, 161.1, -116.1, -19.7, 1.0),
                              (161.1, 209.5, -19.95, -19.7, -2.0), (161.1, 209.5, -134.0, -133.75, -2.0), (209.25, 209.5, -49.3, -19.7, -2.0), (209.25, 209.5, -134.0, -56.7, -2.0)):
        k.kasten("K", x0, x1, y - 0.5, y + 0.9, z0, z1)
    k.eck("K", [(209.5, -2.0, -49.3), (227.0, -2.56, -49.3), (227.0, -2.56, -56.7), (209.5, -2.0, -56.7)])
    for z in (-49.3, -56.7):
        k.eck("K", [(209.5, UNTEN, z), (225.0, UNTEN, z), (225.0, -1.5, z), (209.5, -1.0, z)])
    for i in range(14):
        x = -49.5 + 103.0 * i / 13
        k.kasten("K", x - 0.13, x + 0.13, UNTEN, 10.9, -14.73, -14.47)
    k.eck("K", [(-50.0, 10.3, -26.6), (-50.0, 11.7, -12.8), (54.0, 11.7, -12.8), (54.0, 10.3, -26.6)])


def k_suedhaus(k):
    P = [(-95.4, 333.5), (6.6, 333.5), (14.8, 326.0), (33.9, 326.0), (33.9, 333.5), (35.3, 333.5), (35.3, 329.9), (49.3, 329.9), (49.3, 333.5), (215.3, 333.5), (215.3, 257.0), (-88.5, 257.0), (-95.4, 262.8)]
    waende(k, P, UNTEN, 13.0)
    k.flaeche("K", P, 13.0)
    k.kasten("K", -59.0, -21.6, UNTEN, 4.6, 253.9, 257.0)


def k_stadthaus(k):
    P = [(40.0, 423.4), (57.4, 426.4), (83.5, 424.9), (111.0, 427.5), (125.6, 432.6), (141.0, 432.4), (146.9, 399.0), (149.9, 364.8), (111.0, 361.0), (111.4, 357.1), (88.2, 354.9), (88.0, 358.6), (46.6, 354.6)]
    waende(k, P, UNTEN + 2, 12.0)
    k.flaeche("K", P, 12.1)
    w = Wand(k, (14.0, 403.2), (150.5, 432.3))
    for u0, u1, y0 in ((0.0, 5.0, -4.2), (5.0, 17.5, 5.2), (17.5, 27.0, -4.2)):
        waende(k, [(q[0], q[2]) for q in (w.p(u0, 0, 0.3), w.p(u1, 0, 0.3), w.p(u1, 0, -0.3), w.p(u0, 0, -0.3))], y0, 16.5)
    for x in (96.7, 103.6):
        for z in (430.6, 437.4):
            k.kasten("K", x - 0.2, x + 0.2, UNTEN + 2, 20.0, z - 0.2, z + 0.2)
    for i in range(13):
        x = 40.0 + 101.0 * (i + 0.5) / 13
        z = 428.3 + (x - 38.4) * 8.8 / 104.2 - 1.0
        if not 95.5 < x < 105.5:
            k.kasten("K", x - 0.2, x + 0.2, UNTEN + 2, 11.4, z - 0.2, z + 0.2)


def k_parkplatz(k):
    for i, (b0, m, b1) in enumerate(reihen()):
        doppelt = b0 < m < b1
        z = m if doppelt else (b0 - 0.5 if i == 0 else b1 + 0.5)
        for a0, a1 in ((WEST, WEG[0] - 0.4), (WEG[1] + 0.4, ost(i))):
            g = grund((a0 + a1) / 2, z)
            k.kasten("K", a0, a1, g - 0.9, g + 0.65, z - 0.42, z + 0.42)
        for x in (WEST - 1.3, ost(i) + 1.3):
            g = grund(x, z)
            k.kasten("K", x - 1.1, x + 1.1, g - 0.5, g + 0.5, b0 + 0.2, b1 - 0.2)
    k.kasten("K", -25.0, -19.5, -4.0, 0.5, 107.4, 112.2)
    for x, z in ((-36.5, 52.9), (-36.5, 105.0), (-36.5, 157.7), (-45.0, 192.1)):
        k.kasten("K", x - 1.15, x + 1.15, -4.2, -0.9, z - 4.4, z + 4.4)


if __name__ == "__main__":
    bauen(sys.argv[1], {"elbe_front": front, "elbe_mall": mall, "elbe_nordhaus": nordhaus, "elbe_suedhaus": suedhaus, "elbe_stadthaus": stadthaus, "elbe_parkplatz": parkplatz},
          {"elbe_front": k_front, "elbe_mall": k_mall, "elbe_nordhaus": k_nordhaus, "elbe_suedhaus": k_suedhaus, "elbe_stadthaus": k_stadthaus, "elbe_parkplatz": k_parkplatz}, sys.argv[2:])
    for n, d in belag().items():
        json.dump(d, open("%s/boden_elbe_%d.json" % (sys.argv[1], n), "w"), separators=(",", ":"))
        print("Belag", n, len(d["flaechen"]), "Autos", len(d["autos"]))
