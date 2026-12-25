"""Villa Marie am Blauen Wunder: gelbes Landhaus mit Fachwerkgeschoss, Aussichtsturm, Wintergarten und Pergola zur Elbwiese.

Aufruf: python pl_marie.py. Grundriss aus LoD2, Dach- und Turmhöhen aus DOM1, Fassaden nach Fotos von 2022. u läuft von der Platzseite zur Elbe.
"""
import os

import numpy as np

from bau import UP, dreh, gelaender, schrift, st, umlauf
from haus import Ort, ZIEL, balken, dachflaeche, f, fassade, schreibe, sprossenwand, walmdach
from lib import Netz, kasten_profil

NULL = (5490.0, -160.0)
O = Ort((5474.3, -195.9), (5485.1, -201.9), NULL)
P, H = "PutzVilla", "Braunholz"
YU, SO, GU, FW, TR = -2.2, 0.0, 3.35, 6.30, 8.95          # Fundament, Sockel, Gurt, Fachwerk ab, Mauerkrone
TE, PD = 0.18, 3.22          # Terrasse und Pergolatraufe, beide aus DOM1 und DGM1
UMRISS = [(-1.8, -2.7), (0.0, -2.7), (0.0, 0.0), (3.2, 0.0), (3.2, 4.4), (9.6, 4.4), (9.6, -2.2), (12.35, -2.2), (12.35, -11.2), (6.3, -11.2), (6.3, -8.9), (-1.8, -8.9)]


def fen(x, yb, w=0.95, h=1.95, **k):
    return f(x, yb, w, h, gewaende="Werkstein", rahmen=H, senk=(0.5,), quer=0.70, **k)


def bogenloggia(n, R, x, w, yb, stufe):
    """Breiter Holzbogen vor der dunklen Loggia, unten Brüstung"""
    if stufe == 2:
        n.vieleck("Dunkel", [R.p(a, b, -0.03) for a, b in ((x - w / 2, yb), (x + w / 2, yb), (x + w / 2, yb + 2.1), (x - w / 2, yb + 2.1))], st(0.4, 0.0), None, R.a)
        return
    n.vieleck("GlasHaus", [R.p(a, b, -0.02) for a, b in ((x - w / 2, yb), (x + w / 2, yb), (x + w / 2, yb + 2.2), (x - w / 2, yb + 2.2))], (1, 0, 0.45, 1), None, R.a)
    n.quader(H, R.p(x, yb + 0.42, -0.06), (w, 0.85, 0.06), R.u, UP, st(0.4, 0.0), ohne=("-z",))
    a = np.linspace(np.pi, 0, 9 if stufe == 0 else 5)
    n.zug(H, [R.p(x + (w / 2 - 0.05) * np.cos(t), yb + 1.25 + 0.95 * np.sin(t), -0.08) for t in a], kasten_profil(0.14, 0.10), R.a, enden=False)
    for i in range(5):
        t = x - w / 2 + w * i / 4
        n.stab(H, R.p(t, yb + 0.85, -0.05), R.p(t, yb + 1.3 + (0.85 * np.sqrt(max(0, 1 - ((t - x) / (w / 2)) ** 2)) if 0 < i < 4 else 0.9), -0.05), kasten_profil(0.09, 0.07), R.a, enden=False)


def fachwerk(n, R, L, y0, y1, stufe, frei=()):
    """Dunkle Balken auf gelbem Putz mit den gebogenen Kreuzstreben der Villa. frei: [x0, x1] ohne Holz"""
    if stufe == 2:
        balken(n, R, (0, y0 + 0.1), (L, y0 + 0.1), 0.22)
        return
    for y in (y0 + 0.10, y1 - 0.12):
        balken(n, R, (0, y), (L, y), 0.20)
    m = max(2, int(round(L / 0.95)))
    xs = [0.08 + (L - 0.16) * i / m for i in range(m + 1)]
    for x in xs:
        if not any(a < x < b for a, b in frei):
            balken(n, R, (x, y0), (x, y1), 0.15)
    if stufe == 0:
        for a, b in zip(xs[:-1], xs[1:]):
            if any(a < d and b > c for c, d in frei):
                continue
            for s in (0, 1):
                l = [(a + (b - a) * (t if s == 0 else 1 - t), y0 + 0.2 + (y1 - y0 - 0.4) * (0.5 + 0.5 * np.sin((t - 0.5) * np.pi))) for t in np.linspace(0, 1, 5)]
                n.zug(H, [R.p(x, y, -0.02) for x, y in l], kasten_profil(0.11, 0.05), R.a, enden=False)


def villa(n, stufe):
    k = len(UMRISS)
    for i in range(k):
        a, b = UMRISS[i], UMRISS[(i + 1) % k]
        R, L = O.wand(a, b)
        eg, og, dg, frei = [], [], [], []
        if L > 2.5:
            m = 3 if i == 4 else 2 if i == 7 else 1 if L < 5 else int(L // 2.3)
            xs = [L * (j + 0.5) / m for j in range(m)]
            if i == 7:
                xs = [2.0, 3.9]
            eg, og = [fen(x, 0.85, h=2.0) for x in xs], [fen(x, 4.0) for x in xs]
            if i == 7:
                eg = [f(x, TE, 1.05, 2.7, "tuer", rahmen=H, quer=0.78) for x in xs]
            if i in (4, 7):
                bogen_x = 1.55 if i == 4 else 3.0
                frei = [(bogen_x - 1.25, bogen_x + 1.25)]
                xs = [x for x in xs if abs(x - bogen_x) > 1.9]
            dg = [fen(x, 6.95, 0.80, 1.45) for x in xs]
            frei += [(x - 0.45, x + 0.45) for x in xs]
        fassade(n, P, R, [(0, SO), (L, SO)], [(0, TR), (L, TR)], eg + og + dg, stufe, st(0.28, 0.0), i)
        n.quader("Bruchstein", R.p(L / 2, (YU + SO) / 2, -0.02), (L + 0.1, SO - YU, 0.16), R.u, UP, st(0.5), ohne=("-y",))
        if stufe < 2:
            n.quader("Werkstein", R.p(L / 2, SO, -0.03), (L + 0.12, 0.10, 0.16), R.u, UP, st(0.5, 0.0))
            n.quader(P, R.p(L / 2, GU, -0.02), (L + 0.04, 0.16, 0.08), R.u, UP, st(0.2, 0.0), ohne=("-z",))
        fachwerk(n, R, L, FW, TR, stufe, frei)
        if i in (4, 7):
            bogenloggia(n, R, 1.55 if i == 4 else 3.0, 2.3, FW + 0.25, stufe)
        if i == 7 and stufe < 2:
            schrift(n, "Schwarz", R, "VILLA", 1.7, 2.75, 3.50, 3.76, dick=0.035, vor=0.015)
            schrift(n, "Schwarz", R, "MARIE", 2.95, 4.05, 3.50, 3.76, dick=0.035, vor=0.015)
    # Dächer: Hauptkörper mit Walm, flache Anschlüsse zur Platzseite, Giebel zur Elbe
    walmdach(n, O, 2.6, 9.6, -8.9, 4.4, 10.95, 0.43, 0.95, stufe=stufe, dick=0.14)
    walmdach(n, O, -1.8, 6.0, -8.9, -0.0, 10.35, 0.28, 0.95, stufe=stufe, dick=0.14)
    walmdach(n, O, 6.3, 12.35, -11.2, -6.0, 10.0, 0.30, 0.80, stufe=stufe, dick=0.14)
    m, h, y = -5.7, 4.55, lambda w: 10.2 - 0.30 * abs(w + 5.7)          # noqa: E731
    for s in (-1, 1):
        dachflaeche(n, "Schiefer", [O.p(6.5, m, y(m)), O.p(13.5, m, y(m)), O.p(13.5, m + s * h, y(m + s * h)), O.p(6.5, m + s * h, y(m + s * h))], dick=0.14)
    R, L = O.wand((12.35, -2.2), (12.35, -11.2))
    fassade(n, P, R, [(0, TR), (3.5, TR), (7.4, TR)], [(0, TR + 0.02), (3.5, 10.05), (7.4, TR + 0.02)], [], stufe, st(0.28, 0.0))
    if stufe < 2:
        # Hängewerk und Sparrenköpfe am Elbgiebel
        for s in (-1, 1):
            n.stab(H, O.p(13.4, m, y(m) - 0.25), O.p(13.4, m + s * h, y(m + s * h) - 0.25), kasten_profil(0.12, 0.18), UP)
        n.stab(H, O.p(13.4, m, y(m) - 1.05), O.p(13.4, m, y(m) + 0.45), kasten_profil(0.12, 0.12), UP)
        n.stab(H, O.p(13.4, m - 2.4, y(m) - 0.95), O.p(13.4, m + 2.4, y(m) - 0.95), kasten_profil(0.11, 0.12), UP)
    if stufe == 0:
        for u, w0, w1 in ((None, 4.4, 5.25),):
            for x in np.arange(3.0, 9.8, 0.75):
                n.stab(H, O.p(x, w0 - 0.1, 8.86), O.p(x, w1, 8.62), kasten_profil(0.10, 0.12), UP)
        for w in np.arange(-10.8, 4.6, 0.75):
            if w > -2.0:
                n.stab(H, O.p(9.5, w, 8.86), O.p(10.45, w, 8.62), kasten_profil(0.10, 0.12), UP)
    # Aussichtsturm
    a, b, c, d = 0.35, 3.85, -3.75, -0.25
    umlauf(n, P, O.ring(a, b, c, d), [(0.0, 8.6), (0.0, 10.95)], st(0.25, 0.0))
    for R, L in O.waende(a, b, c, d):
        fassade(n, P, R, [(0, 10.95), (L, 10.95)], [(0, 13.15), (L, 13.15)], [f(x, 11.25, 0.52, 1.45, gewaende=None, rahmen=H, senk=(0.5,), quer=0.6, tiefe=0.12, glas="GlasHaus") for x in (0.62, 1.37, 2.13, 2.88)], stufe, st(0.25, 0.0), 3)
        if stufe < 2:
            for x in (0.0, 0.25, 1.0, 1.75, 2.5, 3.25, 3.5):
                balken(n, R, (min(max(x, 0.06), L - 0.06), 11.05), (min(max(x, 0.06), L - 0.06), 13.1), 0.12)
            for yy in (11.05, 12.9):
                balken(n, R, (0, yy), (L, yy), 0.14)
    walmdach(n, O, a, b, c, d, 14.15, 0.42, 0.85, stufe=stufe, dick=0.12)
    n.rohr("Zink", [O.p(2.1, -2.0, 14.1), O.p(2.1, -2.0, 17.2)], 0.03, 5)
    # Wintergarten im Winkel zwischen Vorbau und Hauptkörper, darüber offener Balkon
    u0, u1, w1 = 9.6, 12.0, 0.9
    for R, L in (O.wand((u0, w1), (u1, w1)), O.wand((u1, w1), (u1, -2.2))):
        sprossenwand(n, R, 0.0, L, GU + 0.05, 5.95, 4, stufe, H, 0.75, 5.25)
        if stufe < 2:
            gelaender(n, H, [R.p(0.05, 6.12, 0.05), R.p(L - 0.05, 6.12, 0.05)], 0.95, 1.2, 0.0, stufe, (1.0, 0.5))
            n.quader(H, R.p(L / 2, 6.52, 0.06), (L, 0.7, 0.03), R.u, UP, st(0.4, 0.0))
    for yy, dd in ((GU - 0.05, 0.22), (6.02, 0.22)):
        n.quader(H, (O.p(u0, w1, yy) + O.p(u1, -2.2, yy)) / 2, (u1 - u0 + 0.1, dd, w1 + 2.3), O.p(1, 0, 0) - O.p(0, 0, 0), UP, st(0.4, 0.0))
    for u, w in ((u1 - 0.15, w1 - 0.15), (u0 + 0.15, w1 - 0.15)):
        n.stab(H, O.p(u, w, SO - 0.2), O.p(u, w, GU), kasten_profil(0.18, 0.18), O.p(1, 0, 0) - O.p(0, 0, 0), enden=False)
    # Schornsteine
    for u, w in ((7.5, -7.4), (6.2, 2.6)):
        n.quader("Ziegel", O.p(u, w, 10.9), (0.6, 1.9, 0.5), O.p(1, 0, 0) - O.p(0, 0, 0), UP, st(0.6), ohne=("-y",))


def terrasse(n, stufe):
    e, q = O.p(1, 0, 0) - O.p(0, 0, 0), O.p(0, 1, 0) - O.p(0, 0, 0)
    # Terrasse auf der Mauer zur Elbwiese
    n.quader("Granit", O.p(13.9, -3.4, TE - 0.06), (3.6, 0.12, 15.6), e, UP, st(0.45, 1.0), ohne=("-y",))
    n.quader("Granit", O.p(10.9, 2.0, TE - 0.06), (2.6, 0.12, 4.8), e, UP, st(0.45, 1.0), ohne=("-y",))
    for a, b, y in ((-14.0, 5.2, TE - 0.12), (5.2, 16.0, -0.55)):
        n.quader("Bruchstein", O.p(15.75, (a + b) / 2, (y - 4.5) / 2), (0.5, y + 4.5, b - a), e, UP, st(0.5), ohne=("-y",))
        n.quader("Werkstein", O.p(15.75, (a + b) / 2, y + 0.06), (0.64, 0.14, b - a + 0.1), e, UP, st(0.55, 0.0))
    # Pergola: Steinpfosten, Holzbrüstung, flaches Pultdach
    ws = np.linspace(-11.0, 4.2, 6)
    for w in ws:
        n.quader("Werkstein", O.p(15.45, w, (TE + PD) / 2 - 0.1), (0.30, PD - TE, 0.30), e, UP, st(0.25, 0.0), ohne=("-y",))
    if stufe < 2:
        for a, b in zip(ws[:-1], ws[1:]):
            n.quader(H, O.p(15.45, (a + b) / 2, TE + 0.46), (0.06, 0.70, b - a - 0.3), e, UP, st(0.4, 0.0))
            n.stab(H, O.p(15.45, a, TE + 0.90), O.p(15.45, b, TE + 0.90), kasten_profil(0.12, 0.08), UP)
        for w in np.linspace(-11.2, 4.4, 12 if stufe == 0 else 6):
            n.stab(H, O.p(12.3 if w < -2.2 else 12.05 if w < 0.9 else 9.6, w, PD + 0.12), O.p(16.0, w, PD - 0.06), kasten_profil(0.09, 0.12), UP)
    for u0, a, b in ((12.35, -11.4, -2.2), (12.0, -2.2, 0.9), (9.6, 0.9, 4.6)):
        y0 = PD + (16.0 - u0) * 0.05
        dachflaeche(n, "Wellblech", [O.p(u0, a, y0), O.p(16.05, a, PD), O.p(16.05, b, PD), O.p(u0, b, y0)], dick=0.05)
    n.zug("Werkstein", [O.p(15.45, w, PD - 0.16) for w in (-11.2, 4.4)], kasten_profil(0.2, 0.16), farbe=st(0.3, 0.0))


def main():
    k = {}
    for stufe, nm in enumerate(("nah", "mittel", "fern")):
        n = Netz()
        villa(n, stufe)
        terrasse(n, stufe)
        k["marie_" + nm] = n
    n = Netz()
    villa(n, 2)
    terrasse(n, 2)
    k["marie_kollision"] = n
    schreibe(os.path.join(ZIEL, "pl_marie.glb"), k)


if __name__ == "__main__":
    main()
