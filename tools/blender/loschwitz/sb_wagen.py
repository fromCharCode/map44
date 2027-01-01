"""Wagen der Schwebebahn (Neubau 1991): sechs gestufte Fenstergruppen, außen liegende Hängearme, zwei Laufwerke.

Aufruf: python sb_wagen.py [ausgabeordner]. Eigene Achsen des Wagens: x quer, y oben, -z bergwärts; Nullpunkt auf Schienenoberkante
zwischen den Laufwerken. Der Kasten ist für die Neigung NEIG gebaut (Boden schräg, Stirnwände lotrecht), das Spiel kippt ihn nur um den
Unterschied zur Strecke. "links" hängt an der linken Fahrbahn (bergwärts gesehen), Arme links, Türen rechts zum Bahnsteig; "rechts" ist gespiegelt.
"""
import os
import sys

import numpy as np

from lib import Netz, eins, h_profil, kasten_profil, schreibe, v

ZIEL = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "../../../godot/assets/models/loschwitz")
NEIG = 0.33
LANG, BREIT, HOCH = 10.2, 1.02, 2.62       # Länge im Grundriss, halbe Breite, Kastenhöhe
DACH = -1.98                               # Dachkante in Wagenmitte unter Schienenoberkante
GRUPPEN = [1.78, 1.68, 1.68, 1.68, 1.68, 1.70]
LAUF = 2.35


def dach(u):
    return DACH + NEIG * u


def boden(u):
    return dach(u) - HOCH


def P(x, y, u):
    return v(x, y, -u)


def fl(n, mat, pts, nach, farbe=(1, 0, 0.5, 1), uv=None):
    """Fläche, deren Vorderseite in Richtung nach zeigt"""
    p = [P(*q) for q in pts]
    m = np.zeros(3)
    for i in range(1, len(p) - 1):
        m += np.cross(p[i] - p[0], p[i + 1] - p[0])
    if m @ P(*nach) < 0:
        p = p[::-1]
        uv = uv[::-1] if uv is not None else None
    n.vieleck(mat, p, farbe, uv)


def kasten(n, mat, x0, x1, y0, y1, u0, u1, ohne=()):
    n.quader(mat, P((x0 + x1) / 2, (y0 + y1) / 2, (u0 + u1) / 2), (abs(x1 - x0), abs(y1 - y0), abs(u1 - u0)), ohne=ohne)


TIEF = 0.045                               # Innenverkleidung hinter der Außenhaut


def scheibe(n, x, nach, u0, u1, y0, y1, stufe, eben, mat="Creme", innen="Holz"):
    """Fenster in einer Wandebene. eben(a, y, t) gibt den Punkt mit Wandlage a und Tiefe t nach innen, innen: Werkstoff der Verkleidung"""
    r = 0.075
    if stufe == 2:
        return
    if stufe == 1:
        fl(n, "GlasFern", [eben(u0, y0, -0.004), eben(u1, y0, -0.004), eben(u1, y1, -0.004), eben(u0, y1, -0.004)], nach)
        return
    ecken = [(u0 + r, y0 + r, 180), (u1 - r, y0 + r, 270), (u1 - r, y1 - r, 0), (u0 + r, y1 - r, 90)]
    ring = lambda d: [(cx + (r - d) * np.cos(np.radians(a0 + w)), cy + (r - d) * np.sin(np.radians(a0 + w))) for cx, cy, a0 in ecken for w in (0, 30, 60, 90)]          # noqa: E731
    A, B = ring(-0.004), ring(0.030)
    ecke = [(u0, y0), (u1, y0), (u1, y1), (u0, y1)]
    for k in range(4):
        # Wandzwickel in den gerundeten Ecken, danach Gummirahmen und Scheibe
        a = A[k * 4:k * 4 + 4]
        for i in range(3):
            fl(n, mat, [eben(*ecke[k], 0), eben(*a[i], 0), eben(*a[i + 1], 0)], nach)
            if stufe == 0:
                fl(n, innen, [eben(*ecke[k], TIEF), eben(*a[i], TIEF), eben(*a[i + 1], TIEF)], [-c for c in nach])
    m = len(A)
    if stufe == 0:          # Gummirahmen von innen, für mitfahrende Gäste
        for i in range(m):
            j = (i + 1) % m
            fl(n, "Gummi", [eben(*A[i], TIEF + 0.004), eben(*A[j], TIEF + 0.004), eben(*B[j], TIEF + 0.004), eben(*B[i], TIEF + 0.004)], [-c for c in nach])
    for i in range(m):
        j = (i + 1) % m
        fl(n, "Gummi", [eben(*A[i], -0.006), eben(*A[j], -0.006), eben(*B[j], -0.006), eben(*B[i], -0.006)], nach)
        fl(n, "Gummi", [eben(*B[i], -0.006), eben(*B[j], -0.006), eben(*B[j], 0.03), eben(*B[i], 0.03)], np.array(nach) * 0.001 + np.array(eben((u0 + u1) / 2, (y0 + y1) / 2, 0)) - np.array(eben(*B[i], 0)))
    q = [eben(*b, 0.022) for b in B]
    fl(n, "Glas", q, nach)


def seite(n, s, aussen, stufe):
    """Längswand auf der Seite s. aussen: ohne Türen, je Gruppe drei Fenster"""
    x = s * BREIT
    nach = (s, 0, 0)
    eben = lambda u, y, t=0: (x - s * t, y, u)          # noqa: E731
    u = -LANG / 2
    for g, w in enumerate(GRUPPEN):
        u0, u1 = u, u + w
        u = u1
        oben = dach(u0) - 0.26
        unten = oben - 1.22
        if g == 0:
            fen = [(0.16, 0.66), (0.82, 1.28), (1.40, 1.70)]
            tuer = (0.74, 1.36)
        elif g == 5:
            fen = [(0.10, 0.44), (0.56, 1.02), (1.10, 1.56)]
            tuer = (0.48, 1.10)
        else:
            fen = [(0.12, 0.52), (0.64, 1.10), (1.18, 1.56)]
            tuer = (0.56, 1.18)
        if aussen:
            fen = [(0.12, 0.54), (0.64, 1.06), (1.16, 1.58)] if g not in (0,) else [(0.16, 0.62), (0.72, 1.18), (1.28, 1.70)]
        if stufe == 2:
            fl(n, "Creme", [eben(u0, boden(u0)), eben(u1, boden(u1)), eben(u1, dach(u1)), eben(u0, dach(u0))], nach)
            fl(n, "GlasFern", [eben(u0 + 0.12, unten, -0.01), eben(u1 - 0.1, unten, -0.01), eben(u1 - 0.1, oben, -0.01), eben(u0 + 0.12, oben, -0.01)], nach)
            continue
        k = u0
        for a, b in fen + [(w, w)]:
            a, b = u0 + a, u0 + b
            fl(n, "Creme", [eben(k, boden(k)), eben(a, boden(a)), eben(a, dach(a)), eben(k, dach(k))], nach)
            if stufe == 0:          # Fensterpfosten von innen, darüber und darunter verkleidet innen()
                fl(n, "Holz", [eben(k, unten - 0.05, TIEF), eben(a, unten - 0.05, TIEF), eben(a, oben + 0.05, TIEF), eben(k, oben + 0.05, TIEF)], (-s, 0, 0))
            if b > a:
                fl(n, "Creme", [eben(a, boden(a)), eben(b, boden(b)), eben(b, unten), eben(a, unten)], nach)
                fl(n, "Creme", [eben(a, oben), eben(b, oben), eben(b, dach(b)), eben(a, dach(a))], nach)
                scheibe(n, x, nach, a, b, unten, oben, stufe, eben)
                if stufe == 0:
                    for y0, y1 in ((unten - 0.05, unten), (oben, oben + 0.05)):
                        fl(n, "Holz", [eben(a, y0, TIEF), eben(b, y0, TIEF), eben(b, y1, TIEF), eben(a, y1, TIEF)], (-s, 0, 0))
            k = b
        if not aussen and stufe == 0:
            a, b = u0 + tuer[0], u0 + tuer[1]
            yb, yo = boden(u1) + 0.02, oben + 0.10
            for q in (a, b):
                kasten(n, "Fuge", x - s * 0.002, x + s * 0.003, yb, yo, q - 0.006, q + 0.006)
            kasten(n, "Fuge", x - s * 0.002, x + s * 0.003, yo - 0.006, yo + 0.006, a, b)
            kasten(n, "Creme", x, x + s * 0.035, yo + 0.03, yo + 0.055, a - 0.1, b + 0.1)            # Regenleiste
            kasten(n, "Zink", x, x + s * 0.03, yb - 0.03, yb, a, b)
            kasten(n, "Zink", x + s * 0.012, x + s * 0.045, unten - 0.24, unten - 0.21, a + 0.05, a + 0.18)
    for y0, y1, t in ((-0.005, 0.085, 0.018), (HOCH - 0.10, HOCH + 0.005, 0.022)):
        a, b = -LANG / 2, LANG / 2
        q = x + s * t
        fl(n, "Rotbraun", [(q, dach(a) - y1, a), (q, dach(b) - y1, b), (q, dach(b) - y0, b), (q, dach(a) - y0, a)], nach)
        if stufe == 0:
            fl(n, "Rotbraun", [(x, dach(a) - y1, a), (x, dach(b) - y1, b), (q, dach(b) - y1, b), (q, dach(a) - y1, a)], (0, -1, 0))
            fl(n, "Rotbraun", [(x, dach(a) - y0, a), (x, dach(b) - y0, b), (q, dach(b) - y0, b), (q, dach(a) - y0, a)], (0, 1, 0))



def stirn(n, e, stufe):
    """Stirnwand am Ende e (-1 talwärts, 1 bergwärts): leicht gewölbt aus drei Feldern mit vier Fenstern"""
    u = e * LANG / 2
    yo, yb = dach(u), boden(u)
    A = [(-BREIT, 0.0), (-0.54, 0.09), (0.54, 0.09), (BREIT, 0.0)]
    fo, fu = yo - 0.24, yo - 1.60
    felder = [(A[0], A[1], [(0.05, 0.94)]), (A[1], A[2], [(0.03, 0.49), (0.51, 0.97)]), (A[2], A[3], [(0.06, 0.95)])]
    for (xa, ta), (xb, tb), fen in felder:
        d = np.hypot(xb - xa, tb - ta)

        nach = (-(tb - ta) / d, 0, e * (xb - xa) / d)
        ein = lambda f, y, t=0, xa=xa, xb=xb, ta=ta, tb=tb, nach=nach, d=d: (xa + (xb - xa) * f / d - nach[0] * t, y, u + e * (ta + (tb - ta) * f / d) - nach[2] * t)          # noqa: E731
        if stufe == 2:
            fl(n, "Creme", [ein(0, yb), ein(d, yb), ein(d, yo), ein(0, yo)], nach)
            fl(n, "GlasFern", [ein(0.04, fu, -0.01), ein(d - 0.04, fu, -0.01), ein(d - 0.04, fo, -0.01), ein(0.04, fo, -0.01)], nach)
        else:
            k = 0
            for a, b in [(p * d, q * d) for p, q in fen] + [(d, d)]:
                fl(n, "Creme", [ein(k, yb), ein(a, yb), ein(a, yo), ein(k, yo)], nach)
                if stufe == 0:
                    for x0, x1, y0, y1 in ((k, a, yb, yo), (a, b, yb, fu), (a, b, fo, yo)):
                        if x1 > x0:
                            fl(n, "Holz", [ein(x0, y0, TIEF), ein(x1, y0, TIEF), ein(x1, y1, TIEF), ein(x0, y1, TIEF)], [-c for c in nach])
                if b > a:
                    fl(n, "Creme", [ein(a, yb), ein(b, yb), ein(b, fu), ein(a, fu)], nach)
                    fl(n, "Creme", [ein(a, fo), ein(b, fo), ein(b, yo), ein(a, yo)], nach)
                    scheibe(n, 0, nach, a, b, fu, fo, stufe, ein)
                k = b
        for y0, y1 in ((yo - 0.085, yo + 0.005), (fu - 0.12, fu - 0.05), (yb - 0.005, yb + 0.10)):
            if stufe < 2 or y0 > fo:
                fl(n, "Rotbraun", [ein(0, y0, -0.02), ein(d, y0, -0.02), ein(d, y1, -0.02), ein(0, y1, -0.02)], nach)
    if stufe < 2:
        # Goldene Schwingen mit angedeutetem Schild
        q = u + e * 0.115
        ym = fu - 0.36
        for s in (-1, 1):
            for i in range(3):
                y, l = ym + 0.09 - i * 0.055, 0.60 - i * 0.12
                fl(n, "Gold", [(s * 0.10, y - 0.012 - 0.02, q), (s * 0.10, y + 0.012 - 0.02, q), (s * l, y + 0.050, q - e * max(0, (l - 0.54)) * 0.2), (s * l * 0.90, y + 0.022, q)], (0, 0, e))
        fl(n, "Schwarz", [(-0.088, ym - 0.10, q + e * 0.004), (0, ym - 0.142, q + e * 0.004), (0.088, ym - 0.10, q + e * 0.004), (0.088, ym + 0.115, q + e * 0.004), (-0.088, ym + 0.115, q + e * 0.004)], (0, 0, e))
        for a, b in ((-0.078, -0.006), (0.020, 0.036), (0.054, 0.070)):
            fl(n, "Gelb", [(a * -e, ym - 0.10, q + e * 0.008), (b * -e, ym - 0.115, q + e * 0.008), (b * -e, ym + 0.105, q + e * 0.008), (a * -e, ym + 0.105, q + e * 0.008)], (0, 0, e))
        fl(n, "Schwarz", [(-0.055 * -e, ym - 0.075, q + e * 0.011), (-0.026 * -e, ym - 0.085, q + e * 0.011), (-0.020 * -e, ym + 0.03, q + e * 0.011), (-0.036 * -e, ym + 0.085, q + e * 0.011), (-0.060 * -e, ym + 0.02, q + e * 0.011)], (0, 0, e))
        # Scheinwerfer unter der Dachkante
        c = P(0, yo - 0.02, u + e * 0.16)
        n.rohr("Zink", [c, c + P(0, 0, e * 0.08)], 0.085, 12, enden=False)
        r = [(0.078 * np.cos(a), yo - 0.02 + 0.078 * np.sin(a), u + e * 0.235) for a in np.arange(12) * np.pi / 6]
        fl(n, "Lampe", r, (0, 0, e))


def dachaufbau(n, s, stufe):
    """Dachblech, Geländer, Laufstege und beide Laufwerke. s: Seite der Hängearme"""
    a, b = -LANG / 2 - 0.12, LANG / 2 + 0.12
    w = BREIT + 0.07
    q = lambda x, h, u: (x, dach(u) + h, u)          # noqa: E731
    prof = [(-w, 0.0), (-0.72, 0.075), (0.72, 0.075), (w, 0.0)]
    for (x0, h0), (x1, h1) in zip(prof[:-1], prof[1:]):
        fl(n, "Grau", [q(x0, h0, a), q(x1, h1, a), q(x1, h1, b), q(x0, h0, b)], (0, 1, 0))
    for e, u in ((-1, a), (1, b)):
        fl(n, "Rotbraun", [q(x, h, u) for x, h in prof] + [q(w, -0.05, u), q(-w, -0.05, u)], (0, 0, e))
    for z in (-1, 1):
        fl(n, "Rotbraun", [q(z * w, -0.05, a), q(z * w, -0.05, b), q(z * w, 0, b), q(z * w, 0, a)], (z, 0, 0))
        fl(n, "Rotbraun", [q(z * w, -0.05, a), q(z * w, -0.05, b), q(z * BREIT, -0.05, b), q(z * BREIT, -0.05, a)], (0, -1, 0))
    fl(n, "Unterboden", [(-BREIT, boden(-LANG / 2), -LANG / 2), (BREIT, boden(-LANG / 2), -LANG / 2), (BREIT, boden(LANG / 2), LANG / 2), (-BREIT, boden(LANG / 2), LANG / 2)], (0, -1, 0))
    if stufe < 2:
        for x in (-0.36, 0.36):
            n.stab("Grau", P(*q(x, 0.17, a + 0.7)), P(*q(x, 0.17, b - 0.7)), kasten_profil(0.12, 0.20))
        for u0, u1 in ((-4.6, -3.5), (-1.2, 1.2), (3.5, 4.6)):
            n.stab("Laufsteg", P(*q(0.02 * s, 0.30, u0)), P(*q(0.02 * s, 0.30, u1)), kasten_profil(0.50, 0.04))
    if stufe == 0:
        st = np.arange(-4.7, 4.71, 1.175)
        for x in (-0.97, 0.97):
            if np.sign(x) == s:
                feld = [st[st < -3.4], st[(st > -1.3) & (st < 1.3)], st[st > 3.4]]
            else:
                feld = [st]
            for r in feld:
                for h in (0.30, 0.55):
                    n.rohr("Zink", [P(*q(x, h, r[0])), P(*q(x, h, r[-1]))], 0.016, 5)
                for u in r:
                    n.rohr("Zink", [P(*q(x, 0.02, u)), P(*q(x, 0.55, u))], 0.015, 5, enden=False)
        for e in (-1, 1):
            for h in (0.30, 0.55):
                n.rohr("Zink", [P(*q(-0.97, h, e * 4.7)), P(*q(0.97, h, e * 4.7))], 0.016, 5)
    for lu in (-LAUF, LAUF):
        y = NEIG * lu
        L = lambda x, h, k: (x, y + h + NEIG * k, lu + k)          # noqa: E731
        if stufe == 2:
            for (x0, x1, h0, h1, k0, k1) in ((-0.60, 0.60, 0.20, 0.78, -0.75, 0.75), (s * 0.58, s * 0.74, -1.95, 0.25, -0.50, 0.50)):
                block(n, "Grau", L, x0, x1, h0, h1, k0, k1)
            continue
        # Gehäuse über dem Laufrad mit gewölbtem Deckel, an der Armseite etwas breiter
        xa, xi = s * 0.72, -s * 0.52
        block(n, "Grau", L, xi, xa, 0.24, 0.66, -0.76, 0.76)
        bog = [(xi - s * 0.04, 0.66), (xi * 0.55, 0.755), (0.02 * s, 0.785), (xa * 0.55, 0.755), (xa + s * 0.04, 0.66)]
        for (x0, h0), (x1, h1) in zip(bog[:-1], bog[1:]):
            fl(n, "Grau", [L(x0, h0, -0.80), L(x1, h1, -0.80), L(x1, h1, 0.80), L(x0, h0, 0.80)], (0, 1, 0))
        for e in (-1, 1):
            fl(n, "Grau", [L(x, h, e * 0.80) for x, h in bog] + [L(xa + s * 0.04, 0.60, e * 0.80), L(xi - s * 0.04, 0.60, e * 0.80)], (0, 0, e))
        for z in (xi - s * 0.04, xa + s * 0.04):
            fl(n, "Grau", [L(z, 0.60, -0.8), L(z, 0.60, 0.8), L(z, 0.66, 0.8), L(z, 0.66, -0.8)], (z, 0, 0))
        # Hängearme: geschwungene Bleche außen am Träger vorbei bis zum Dachrahmen
        for k in (-0.52, 0.52):
            kn = 1 if k > 0 else -1
            linie = [(0.62, 0.40, k * 1.05), (0.65, 0.05, k), (0.66, -0.35, k * 0.92), (0.66, -1.20, k * 0.92), (0.62, -1.55, k * 1.10), (0.58, -1.86, k * 1.30)]
            for (x0, h0, k0), (x1, h1, k1) in zip(linie[:-1], linie[1:]):
                n.stab("Grau", P(*L(s * x0, h0, k0)), P(*L(s * x1, h1, k1)), kasten_profil(0.24 if stufe == 0 else 0.22, 0.10), (s, 0, 0), enden=False)
            if stufe == 0:
                n.stab("Grau", P(*L(s * 0.66, -0.30, k * 0.9)), P(*L(s * 0.66, -1.35, -k * 0.55)), kasten_profil(0.07, 0.05), (s, 0, 0))
                n.rohr("Zink", [P(*L(s * 0.72, 0.44, k * 0.8)), P(*L(s * 0.80, 0.44, k * 0.8))], 0.11, 10)
        block(n, "Grau", L, s * 0.30, s * 0.66, -1.95, -1.52, -0.95, 0.95)
        block(n, "Grau", L, -s * 0.50, s * 0.30, -1.95, -1.70, -0.70, 0.70)
        if stufe == 0:
            c = P(*L(0, 0.38, 0))
            n.rohr("Rad", [c - v(0.06, 0, 0), c + v(0.06, 0, 0)], 0.38, 20)
    if stufe < 2:
        # Zugstangen zwischen beiden Laufwerken
        for h in (0.30, -1.35):
            n.stab("Grau", P(s * 0.66, h - NEIG * LAUF + 0.2, -LAUF + 0.6), P(s * 0.66, h + NEIG * LAUF - 0.2, LAUF - 0.6), kasten_profil(0.07, 0.09))


def block(n, mat, L, x0, x1, h0, h1, k0, k1):
    """Quader im Gefälle des Wagens"""
    x0, x1 = min(x0, x1), max(x0, x1)
    fl(n, mat, [L(x0, h1, k0), L(x1, h1, k0), L(x1, h1, k1), L(x0, h1, k1)], (0, 1, 0))
    fl(n, mat, [L(x0, h0, k0), L(x1, h0, k0), L(x1, h0, k1), L(x0, h0, k1)], (0, -1, 0))
    for x, r in ((x0, -1), (x1, 1)):
        fl(n, mat, [L(x, h0, k0), L(x, h0, k1), L(x, h1, k1), L(x, h1, k0)], (r, 0, 0))
    for k, r in ((k0, -1), (k1, 1)):
        fl(n, mat, [L(x0, h0, k), L(x1, h0, k), L(x1, h1, k), L(x0, h1, k)], (0, 0, r))


def innen(n):
    """Abteile: Stufenboden, Querbänke mit Lehne, Trennwände aus Holz, Innenseiten der Wände"""
    b = BREIT - 0.045
    u = -LANG / 2
    for g, w in enumerate(GRUPPEN):
        u0, u1 = u, u + w
        u = u1
        yf = boden(u1) + 0.05          # die Stufe liegt am bergseitigen Ende knapp über dem schrägen Unterboden
        yo = dach(u0) - 0.26
        fl(n, "Bodenbelag", [(-b, yf, u0), (b, yf, u0), (b, yf, u1), (-b, yf, u1)], (0, 1, 0))
        fl(n, "Holz", [(-b, yf, u1), (b, yf, u1), (b, yf + w * NEIG, u1), (-b, yf + w * NEIG, u1)], (0, 0, -1))
        fl(n, "Decke", [(-b, dach(u0) - 0.06, u0), (b, dach(u0) - 0.06, u0), (b, dach(u1) - 0.06, u1), (-b, dach(u1) - 0.06, u1)], (0, -1, 0))
        for s in (-1, 1):
            fl(n, "Holz", [(s * b, yf, u0), (s * b, yf, u1), (s * b, yo - 1.25, u1), (s * b, yo - 1.25, u0)], (-s, 0, 0))
            fl(n, "Holz", [(s * b, yo + 0.02, u0), (s * b, yo + 0.02, u1), (s * b, dach(u1) - 0.06, u1), (s * b, dach(u0) - 0.06, u0)], (-s, 0, 0))
        ys = yf + 0.44
        for r, k in ((1, u1 - 0.05), (-1, u0 + 0.05)):
            # Bank mit Lehne an der Trennwand; an den Stirnseiten bleibt der Einstieg frei
            if (g == 0 and r == 1) or (g == 5 and r == -1) or 0 < g < 5:
                kasten(n, "Polster", -b, b * 0.98, ys - 0.10, ys, min(k, k - r * 0.42), max(k, k - r * 0.42))
                kasten(n, "Polster", -b, b * 0.98, ys, ys + 0.42, min(k, k - r * 0.07), max(k, k - r * 0.07))
                kasten(n, "Holz", -b, b, yf, ys - 0.10, min(k, k - r * 0.34), max(k, k - r * 0.34))


def wagen(s, stufe):
    n = Netz()
    seite(n, s, True, stufe)
    seite(n, -s, False, stufe)
    for e in (-1, 1):
        stirn(n, e, stufe)
    dachaufbau(n, s, stufe)
    if stufe == 0:
        innen(n)
    return n


ZIFFER = {1: [[(0.0, 0.10), (0.03, 0.13)], [(0.03, 0.13), (0.03, -0.02)]],
          2: [[(0.0, 0.10), (0.02, 0.13)], [(0.02, 0.13), (0.06, 0.13)], [(0.06, 0.13), (0.075, 0.10)], [(0.075, 0.10), (0.0, -0.02)], [(0.0, -0.02), (0.08, -0.02)]]}


def nummer(n, s, z):
    """Wagennummer auf der Türseite neben dem unteren Einstieg"""
    x = -s * (BREIT + 0.004)
    u = -LANG / 2 + 0.30
    y = boden(u) + 0.62
    for a, b in ZIFFER[z]:
        # von außen gelesen läuft die Schrift nach rechts: auf der rechten Wagenseite talwärts
        r = -1 if s > 0 else 1
        pa, pb = P(x, y + a[1], u + r * a[0]), P(x, y + b[1], u + r * b[0])
        n.stab("Schwarz", pa, pb, kasten_profil(0.013, 0.004), (-s, 0, 0))


def main():
    k = {}
    for s, nm, z in ((-1, "links", 2), (1, "rechts", 1)):
        for stufe, st in enumerate(("nah", "mittel", "fern")):
            m = wagen(s, stufe)
            if stufe == 0:
                nummer(m, s, z)
            k["%s_%s" % (nm, st)] = m
    schreibe(os.path.join(ZIEL, "sb_wagen.glb"), k)


if __name__ == "__main__":
    main()
