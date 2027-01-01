"""Wagen der Standseilbahn: gelbe Brüstung, weißes Fensterband, schwarze Zierlinien, sechs Abteile mit Türen auf beiden Seiten.

Aufruf: python ss_wagen.py. Achsen des Wagens: x quer, y oben, -z bergwärts; Nullpunkt auf Schienenoberkante in Wagenmitte. Der Kasten ist
für die Neigung NEIG gebaut: Längslinien parallel zum Gleis, Pfosten lotrecht. Das Spiel kippt ihn um den Unterschied zur Strecke.
"""
import os

import numpy as np

from lib import Netz, eins, kasten_profil, schreibe, v
from sb_wagen import P, ZIFFER, fl, scheibe

ZIEL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../godot/assets/models/loschwitz")
NEIG = 0.18
LANG, BREIT = 10.4, 1.10
H0, H1, H2, H3, H4 = 0.42, 0.52, 1.36, 1.44, 2.92          # Unterkante, schwarze Leiste, Gelb bis, Gürtellinie bis, Dachkante
FU, FO = 1.53, 2.63                                        # Fenster unten, oben
ENDE = 0.58                                                # Eckfeld vor dem ersten Abteil
ABTEIL = (LANG - 2 * ENDE) / 6
LAUF, RAD, SPUR = 2.90, 0.33, 0.53


def q(x, h, u):
    """Punkt im gescherten Kasten: h über der Schiene unter dieser Stelle"""
    return (x, h + NEIG * u, u)


def feld(n, eben, nach, a, b, fenster, stufe, ganz=False):
    """Wandstück von a bis b mit seinen Farbstreifen und höchstens einem Fenster (u0, u1). ganz: auch Brüstung und Sturz innen verkleiden"""
    r = lambda mat, x0, x1, h0, h1, t=0.0: fl(n, mat, [eben(x0, h0, t), eben(x1, h0, t), eben(x1, h1, t), eben(x0, h1, t)], nach)          # noqa: E731
    r("Schwarz", a, b, H0, H1)
    r("WagenGelb", a, b, H1, H2)
    r("Schwarz", a, b, H2, H3)
    r("Schwarz", a, b, H4 - 0.21, H4 - 0.12)
    r("WagenWeiss", a, b, H4 - 0.12, H4)
    if fenster is None:
        r("WagenWeiss", a, b, H3, H4 - 0.21)
        return
    x0, x1 = fenster
    r("WagenWeiss", a, b, H3, FU)
    r("WagenWeiss", a, b, FO, H4 - 0.21)
    r("WagenWeiss", a, x0, FU, FO)
    r("WagenWeiss", x1, b, FU, FO)
    if stufe == 0:          # von innen helles Holz. Längs der Seiten verkleidet innen() Brüstung und Sturz, hier fehlen nur die Fensterpfosten
        for p0, p1, h0, h1 in [(a, x0, FU - 0.06, FO + 0.06), (x1, b, FU - 0.06, FO + 0.06), (x0, x1, FO, FO + 0.06), (x0, x1, FU - 0.06, FU)] + ([(a, b, H1, FU), (a, b, FO, H4)] if ganz else []):
            fl(n, "HolzHell", [eben(p0, h0, 0.05), eben(p1, h0, 0.05), eben(p1, h1, 0.05), eben(p0, h1, 0.05)], [-c for c in nach])
    if stufe == 2:
        r("GlasFern", x0, x1, FU, FO)
    else:
        scheibe(n, 0, nach, x0, x1, FU, FO, stufe, eben, "WagenWeiss", "HolzHell")


def seite(n, s, stufe):
    x = s * BREIT
    nach = (s, 0, 0)
    eben = lambda u, h, t=0: (x - s * t, h + NEIG * u, u)          # noqa: E731
    e = LANG / 2
    if stufe == 2:
        feld(n, eben, nach, -e, e, (-e + 0.1, e - 0.1), 2)
        return
    feld(n, eben, nach, -e, -e + ENDE, (-e + 0.10, -e + ENDE - 0.07), stufe)
    feld(n, eben, nach, e - ENDE, e, (e - ENDE + 0.07, e - 0.10), stufe)
    for g in range(6):
        u = -e + ENDE + g * ABTEIL
        # festes Fenster, danach zweiflüglige Tür zwischen schwarzen Pfosten
        for a, b, x0, x1 in ((0, 0.50, 0.08, 0.42), (0.50, 1.02, 0.60, 0.98), (1.02, ABTEIL, 1.06, 1.44)):
            feld(n, eben, nach, u + a, u + b, (u + x0, u + x1), stufe)
        for a in (0.50, ABTEIL - 0.025):
            c = [P(*eben(u + a, h, -0.012)) for h in (H0 + 0.02, H4 - 0.22)]
            n.stab("Schwarz", c[0], c[1], kasten_profil(0.055, 0.045), (s, 0, 0), enden=False)
        if stufe == 0:
            fl(n, "Gummi", [eben(u + 1.012, H1, -0.004), eben(u + 1.028, H1, -0.004), eben(u + 1.028, H4 - 0.22, -0.004), eben(u + 1.012, H4 - 0.22, -0.004)], nach)
            c = P(*eben(u + 1.10, H2 + 0.04, -0.004))
            n.rohr("Tuer", [c, c + v(s * 0.02, 0, 0)], 0.045, 10)          # grüner Türtaster
    if stufe == 0:
        for u in (-e + 0.08, -e + ENDE + 0.02, e - 0.08):
            c = [P(*eben(u, h, -0.075)) for h in (H1 + 0.05, H2 + 0.12)]
            n.rohr("WagenGelb", c, 0.018, 6)
            for h in c:
                n.quader("Schwarz", h - v(s * 0.035, 0.02, 0), (0.09, 0.04, 0.05))


def stirn(n, e, z, stufe):
    """Stirnwand am Ende e (-1 talwärts, 1 bergwärts): drei Felder, das mittlere mit großer Scheibe"""
    u = e * LANG / 2
    A = [(-BREIT, 0.0), (-0.64, 0.17), (0.64, 0.17), (BREIT, 0.0)]
    for i, ((xa, ta), (xb, tb)) in enumerate(zip(A[:-1], A[1:])):
        d = float(np.hypot(xb - xa, tb - ta))
        nach = (-(tb - ta) / d, 0, e * (xb - xa) / d)
        eben = lambda f, h, t=0, xa=xa, ta=ta, tb=tb, xb=xb, nach=nach, d=d: (xa + (xb - xa) * f / d - nach[0] * t, h + NEIG * u, u + e * (ta + (tb - ta) * f / d) - nach[2] * t)          # noqa: E731
        feld(n, eben, nach, 0, d, (0.05, d - 0.05), stufe, True)
        fl(n, "Schwarz", [eben(0, 0.16), eben(d, 0.16), eben(d, H0), eben(0, H0)], nach)          # Schürze
    if stufe == 2:
        return
    w = u + e * 0.176
    y = NEIG * u
    # Schwingen mit vereinfachtem Schild, Wagennummer, Scheinwerfer, Rücklichter
    for s in (-1, 1):
        for i in range(3):
            h, l = 1.13 - i * 0.05, 0.52 - i * 0.12
            fl(n, "Zink", [(s * 0.09, y + h - 0.030, w), (s * 0.09, y + h - 0.004, w), (s * l, y + h + 0.034, w), (s * l * 0.9, y + h + 0.010, w)], (0, 0, e))
        c = P(s * 0.80, y + 0.30, u + e * 0.125)
        n.rohr("Ruecklicht", [c, c + P(0, 0, e * 0.03)], 0.055, 10)
    fl(n, "Schwarz", [(-0.07, y + 1.01, w + e * 0.003), (0, y + 0.965, w + e * 0.003), (0.07, y + 1.01, w + e * 0.003), (0.07, y + 1.17, w + e * 0.003), (-0.07, y + 1.17, w + e * 0.003)], (0, 0, e))
    fl(n, "Gold", [(-0.05, y + 1.02, w + e * 0.006), (0, y + 0.99, w + e * 0.006), (0.05, y + 1.02, w + e * 0.006), (0.05, y + 1.15, w + e * 0.006), (-0.05, y + 1.15, w + e * 0.006)], (0, 0, e))
    c = P(0, y + 0.74, u + e * 0.165)
    n.rohr("Zink", [c, c + P(0, 0, e * 0.05)], 0.12, 16 if stufe == 0 else 8, enden=False)
    r = [(0.112 * np.cos(a), y + 0.74 + 0.112 * np.sin(a), u + e * 0.205) for a in np.arange(12) * np.pi / 6]
    fl(n, "Lampe", r, (0, 0, e))
    if stufe == 0:
        for a, b in ZIFFER[z]:
            pa, pb = [P(-e * (0.44 + 1.1 * p[0]) * -1, y + 0.86 + 1.1 * p[1], w + e * 0.002) for p in (a, b)]
            if e > 0:
                pa, pb = [P(-(0.44 + 1.1 * p[0]), y + 0.86 + 1.1 * p[1], w + e * 0.002) for p in (a, b)]
            else:
                pa, pb = [P(0.44 + 1.1 * p[0], y + 0.86 + 1.1 * p[1], w + e * 0.002) for p in (a, b)]
            n.stab("Schwarz", pa, pb, kasten_profil(0.022, 0.004), (0, 0, -e))
        n.stab("Schwarz", P(0.30, y + 1.50, u + e * 0.19), P(-0.12, y + 1.95, u + e * 0.19), kasten_profil(0.02, 0.02), (0, 0, 1))          # Scheibenwischer
        n.quader("Eisengrau", P(0, y + 0.24, u + e * 0.20), (0.34, 0.12, 0.10))


def dach(n, stufe):
    a, b = -LANG / 2, LANG / 2
    prof = [(-BREIT - 0.03, H4 - 0.02), (-BREIT + 0.05, H4 + 0.10), (-0.72, H4 + 0.21), (0.0, H4 + 0.25), (0.72, H4 + 0.21), (BREIT - 0.05, H4 + 0.10), (BREIT + 0.03, H4 - 0.02)]
    vor = [0.03, 0.10, 0.17, 0.20, 0.17, 0.10, 0.03]
    # drei Querschnitte an jedem Ende, damit die Dachkante rund abfällt
    reihe = [(a, 1.0, -0.02, 1.0), (a, 0.6, 0.0, 0.4), (a + 0.45, 0.0, 0.0, 0.0), (b - 0.45, 0.0, 0.0, 0.0), (b, 0.6, 0.0, 0.4), (b, 1.0, -0.02, 1.0)]
    if stufe == 2:
        reihe = [reihe[0], reihe[2], reihe[3], reihe[5]]
    L = []
    for u, k, _, senk in reihe:
        e = -1 if u < 0 else 1
        L.append([q(x, H4 - 0.02 + (h - H4 + 0.02) * (1 - 0.75 * senk), 0)[:2] + (u + e * w * k * 1.1,) for (x, h), w in zip(prof, vor)])
    L = [[(x, h + NEIG * u, u) for x, h, u in r] for r in L]
    for r0, r1 in zip(L[:-1], L[1:]):
        for i in range(len(prof) - 1):
            fl(n, "WagenDach", [r0[i], r0[i + 1], r1[i + 1], r1[i]], (prof[i][0] + prof[i + 1][0], 1.0, 0))
    for r, e in ((L[0], -1), (L[-1], 1)):
        for i in range(len(prof) - 1):
            (x0, y0, u0), (x1, y1, u1) = r[i], r[i + 1]
            g = NEIG * e * LANG / 2 + H4 - 0.12
            fl(n, "WagenDach", [(x0, g, u0), (x1, g, u1), (x1, y1, u1), (x0, y0, u0)], (0, 0, e))
    for s in (-1, 1):
        fl(n, "WagenDach", [q(s * (BREIT + 0.03), H4 - 0.02, a), q(s * (BREIT + 0.03), H4 - 0.02, b), q(s * BREIT, H4 - 0.06, b), q(s * BREIT, H4 - 0.06, a)], (s, -0.8, 0))
    if stufe < 2:
        for u0, u1 in ((-4.2, -3.4), (3.0, 4.2)):          # Lüfter und Geräte
            for x0, x1, h in ((-0.42, 0.42, 0.11),):
                g = [q(x, H4 + 0.20, u) for x, u in ((x0, u0), (x1, u0), (x1, u1), (x0, u1))]
                o = [(x, y + h, u) for x, y, u in g]
                fl(n, "Eisengrau", o, (0, 1, 0))
                for i in range(4):
                    j = (i + 1) % 4
                    m = np.array(g[i]) + np.array(g[j]) - np.array(g[0]) - np.array(g[2])
                    fl(n, "Eisengrau", [g[i], g[j], o[j], o[i]], tuple(m))


def fahrwerk(n, s, stufe):
    a, b = -LANG / 2, LANG / 2
    fl(n, "Unterboden", [q(-BREIT, H0, a), q(BREIT, H0, a), q(BREIT, H0, b), q(-BREIT, H0, b)], (0, -1, 0))
    if stufe == 2:
        for x in (-0.6, 0.6):
            fl(n, "Unterboden", [q(x, 0.05, a + 0.8), q(x, 0.05, b - 0.8), q(x, H0, b - 0.8), q(x, H0, a + 0.8)], (np.sign(x), 0, 0))
        return
    n.stab("Unterboden", P(*q(0, 0.34, a + 0.5)), P(*q(0, 0.34, b - 0.5)), kasten_profil(0.7, 0.16))
    for l in (-LAUF, LAUF):
        for d in (-0.62, 0.62):
            y = RAD + NEIG * (l + d)
            for x in (-SPUR, SPUR):
                aussen = np.sign(x) == s
                c = P(x, y, l + d)
                n.rohr("Rad", [c - v(0.045 if aussen else 0.13, 0, 0), c + v(0.045 if aussen else 0.13, 0, 0)], RAD, 18 if stufe == 0 else 10)
                if aussen and stufe == 0:          # Doppelspurkranz nur auf der Außenseite der Ausweiche, innen breite Walzen
                    for k in (-0.055, 0.055):
                        n.rohr("Rad", [c + v(k - 0.008, 0, 0), c + v(k + 0.008, 0, 0)], RAD + 0.025, 18)
            n.rohr("Eisen", [P(-SPUR, y, l + d), P(SPUR, y, l + d)], 0.05, 6, enden=False)
        for x in (-0.78, 0.78):
            n.stab("Unterboden", P(*q(x, 0.33, l - 0.95)), P(*q(x, 0.33, l + 0.95)), kasten_profil(0.08, 0.18))


def innen(n):
    b = BREIT - 0.05
    e = LANG / 2
    grenzen = [-e + 0.05] + [-e + ENDE + g * ABTEIL for g in range(1, 6)] + [e - 0.05]
    for g, (u0, u1) in enumerate(zip(grenzen[:-1], grenzen[1:])):
        yf = H1 + NEIG * u1 + 0.02          # waagerechter Boden je Abteil, die Stufe liegt am bergseitigen Ende
        fl(n, "Bodenbelag", [(-b, yf, u0), (b, yf, u0), (b, yf, u1), (-b, yf, u1)], (0, 1, 0))
        fl(n, "Decke", [q(-b, H4 - 0.05, u0), q(b, H4 - 0.05, u0), q(b, H4 - 0.05, u1), q(-b, H4 - 0.05, u1)], (0, -1, 0))
        for s in (-1, 1):
            fl(n, "HolzHell", [q(s * b, H1, u0), q(s * b, H1, u1), q(s * b, FU - 0.03, u1), q(s * b, FU - 0.03, u0)], (-s, 0, 0))
            fl(n, "HolzHell", [q(s * b, FO + 0.03, u0), q(s * b, FO + 0.03, u1), q(s * b, H4 - 0.05, u1), q(s * b, H4 - 0.05, u0)], (-s, 0, 0))
        if g < 5:
            fl(n, "HolzHell", [(-b, yf, u1), (b, yf, u1), (b, yf + 0.30, u1), (-b, yf + 0.30, u1)], (0, 0, -1))
            y = yf + ABTEIL * NEIG
            # Bänke Rücken an Rücken, dazwischen die hölzerne Lehne
            n.quader("HolzHell", P(0, y + 0.52, u1), (2 * b - 0.12, 1.04, 0.05))
            for r in (-1, 1):
                n.quader("PolsterRot", P(0, y + 0.66, u1 + r * 0.06), (2 * b - 0.22, 0.42, 0.07))
                n.quader("PolsterRot", P(0, y + 0.41, u1 + r * 0.27), (2 * b - 0.16, 0.11, 0.42))
                n.quader("HolzHell", P(0, y + 0.30, u1 + r * 0.27), (2 * b - 0.20, 0.12, 0.36))
    for r in (-1, 1):
        u = r * (e - 1.15)          # Glaswand zum Führerstand: nur Brüstung und Holme
        y = H1 + NEIG * (u + 0.2)
        n.quader("HolzHell", P(0, y + 0.55, u), (2 * b - 0.7, 1.05, 0.04))
        for x in (-0.68, 0.68):
            n.rohr("Gold", [P(x, y, u), P(x, NEIG * u + H4 - 0.06, u)], 0.017, 6, enden=False)


def wagen(s, z, stufe):
    n = Netz()
    for k in (-1, 1):
        seite(n, k, stufe)
        stirn(n, k, z, stufe)
    dach(n, stufe)
    fahrwerk(n, s, stufe)
    if stufe == 0:
        innen(n)
    return n


def main():
    k = {}
    for s, nm, z in ((-1, "links", 1), (1, "rechts", 2)):
        for stufe, t in enumerate(("nah", "mittel", "fern")):
            k["%s_%s" % (nm, t)] = wagen(s, z, stufe)
    schreibe(os.path.join(ZIEL, "ss_wagen.glb"), k)


if __name__ == "__main__":
    main()
