"""Kesselsdorfer Straße 57: Eckhaus aus gelbem Klinker mit abgeschrägter Ecke, Ladentür, Balkon und vollem viertem Geschoss über der Ecke.

Belege: ein Foto bei Wikimedia Commons (nur angesehen), eingemessen über Grundriss, Gelände und die Dachkante aus DOM1 (1,8 px Restfehler bei 1.280 px Breite); Orthophotos 2009 bis 2025 und DOM1 für Dach und
abgewandte Seiten. Keine Ladennamen. Die Reliefs in den Feldern sind nur angedeutet.
"""
import math

import numpy as np
from shapely.geometry import Polygon

from fotos22 import bogenfeld, kellerfenster
from gohliser18 import schmiedebalkon
from haus import R0, UP, bogen, e, flaeche, kiste, leibung, oeffnung, prisma, rahmen, scheibe, spann, st
from kessel import schornstein
from kessel33 import kranz, laden, tief_fenster, verdach, wange
from nachbarn import fallrohre
from platz import konsole

W, K = "Sandstein", "Klinkergelb"


def relief(h, s, f, x, b, y0, y1):
    """Steinfeld mit angedeutetem Rankenwerk zwischen zwei Fenstern"""
    h.pilaster(s, *f, [(x - b / 2, x + b / 2, y0, y1)], "Sockelstein", 0.03)
    if s == 0:
        n, R = h.netze[s], rahmen(h, f)
        m, c = (y0 + y1) / 2, (y1 - y0) / 2
        for vz in (-1, 1):
            for u, v_, r in ((0.25, 0.50, 0.17), (0.25, -0.45, 0.17), (0.27, 0.02, 0.12)):
                n.rohr("Sockelstein", [R.p(x + vz * (u + r * math.cos(q) * (1 - q / 9)), m + v_ * c + r * math.sin(q) * (1 - q / 9), -0.045) for q in np.linspace(0.0, 5.2, 8)], 0.030, 4, enden=False)
        n.quader("Sockelstein", R.p(x, m, -0.05), (0.16, 0.26, 0.09), R.u)


def ohren(h, s, f, x, b, y0, y1, gw=0.17):
    """Vorsprünge am Steinrahmen oben, unten und in der Mitte"""
    if s < 2:
        h.pilaster(s, *f, [(a, c, u, u + 0.20) for vz in (-1, 1) for a, c in [sorted((x + vz * (b / 2 + gw - 0.02), x + vz * (b / 2 + gw + 0.09)))] for u in (y0, (y0 + y1) / 2 - 0.1, y1 - 0.05)], W, 0.05)


def ring(h, s, f, x, r0, r1, y, h0, h1, stoff=K, vor_=0.07):
    """Bogen aus Klinker oder Stein über einer Öffnung: Halbachsen r0/h0 innen, r1/h1 außen, y Kämpferhöhe"""
    if s == 2:
        return
    n, R, k = h.netze[s], rahmen(h, f), 12 if s == 0 else 6
    P = lambda r, o, i: (x - r * math.cos(math.pi * i / k), y + o * math.sin(math.pi * i / k))                          # noqa: E731
    for i in range(k):
        prisma(n, stoff, R, [P(r0, h0, i), P(r0, h0, i + 1), P(r1, h1, i + 1), P(r1, h1, i)], -vor_, 0.0)


def ladenbogen(h, s, f, x, b, unten, kaempfer, hoch, tuer=False):
    """Zutaten einer Bogenöffnung im Turm: Klinkerbogen, hoher Schlussstein, Kämpfersteine, steinerne Pfosten"""
    ring(h, s, f, x, b / 2 + 0.02, b / 2 + 0.42, kaempfer, hoch + 0.02, hoch + 0.42)
    h.pilaster(s, *f, [(a, c, kaempfer - 0.18, kaempfer + 0.06) for vz in (-1, 1) for a, c in [sorted((x + vz * b / 2, x + vz * (b / 2 + 0.46)))]], W, 0.10)
    h.pilaster(s, *f, [(a, c, unten, kaempfer - 0.18) for vz in (-1, 1) for a, c in [sorted((x + vz * b / 2, x + vz * (b / 2 + 0.24)))]], W, 0.06)
    if s < 2:
        n, R = h.netze[s], rahmen(h, f)
        y0, y1 = kaempfer + hoch - 0.04, kaempfer + hoch + 0.78
        prisma(n, W, R, [(x - 0.20, y0), (x + 0.20, y0), (x + 0.30, y1 - 0.08), (x + 0.22, y1), (x - 0.22, y1), (x - 0.30, y1 - 0.08)], -0.16, 0.0)


def zwilling(h, s, f, x, y0, y1):
    """Steinplatte über einem Doppelfenster mit flachem gemeinsamem Bogen und Klinkerbogen darüber; y1: Scheitel der Fenster"""
    if s == 2:
        return
    ring(h, s, f, x, 0.96, 1.10, y1 + 0.02, 0.30, 0.44, K, 0.05)
    n, R, k = h.netze[s], rahmen(h, f), 8 if s == 0 else 4
    b = [(x + 0.96 * math.cos(math.pi * i / k), y1 + 0.02 + 0.30 * math.sin(math.pi * i / k)) for i in range(k + 1)]
    prisma(n, W, R, b, -0.04, 0.0)


def kessel57(h):
    """Kesselsdorfer Straße 57: Eckhaus aus gelbem Klinker mit Sandstein, Schiefermansarde und vollem viertem Geschoss über der abgeschrägten Ecke.
    Belegt: Ostfront mit zwei Doppelachsen, Ecke mit Ladentür, Balkon und je einer Achse an drei Seiten, Nordfront mit vier Achsen, Laden und Hauseingang, Gesimse, Gauben, Schornsteine, Dachform.
    ANNAHME: Fenster der Hofseiten, deren Mansarden als senkrechte Schieferflächen geführt sind; Muster der Reliefs und des Balkongitters"""
    T, F, H = 11.56, "Fensterrot", 14.02
    A, C, D, E, G, Fw, NW = (-2990.32, 852.05), (-2991.27, 840.98), (-2993.45, 838.96), (-2997.20, 839.13), (-2997.20, 839.47), (-3008.12, 839.67), (-3008.05, 843.28)
    s1, s2, s3 = (-2995.43, 852.83), (-2995.36, 853.30), (-3001.36, 854.18)
    u = np.subtract(C, A) / math.dist(A, C)
    aus = np.array([-u[1], u[0]])                 # Ostseite: nach außen
    b0 = tuple(map(float, np.array(A) + u * 7.56))
    b1, C = (tuple(map(float, np.array(p) + aus * 0.13)) for p in (b0, C))
    ring_ = [(-3008.53, 848.01), (-3008.62, 843.29), NW, Fw, G, E, D, C, b1, b0, A, s1, s2, s3, (-3001.46, 853.54), (-3003.41, 853.83), (-3003.93, 850.32), (-3007.99, 850.21), (-3008.03, 848.0)]
    h.teile[:] = [h.haupt]
    h.haupt["rings"] = [ring_]
    h.umriss = Polygon(ring_)
    S1, S2, O, TO, TK, TN, N, W1, W2 = [s1, A], [s3, s2], [A, b0], [b1, C], [C, D], [D, E], [G, Fw], [Fw, NW], [(-3008.62, 843.29), (-3008.53, 848.01)]
    LO, LK, LN, L = math.dist(*TO), math.dist(*TK), math.dist(*TN), math.dist(*N)
    mo, mk, mn = LO / 2 - 0.02, LK / 2, 1.88
    reihen = [dict(y=1.00, stoff=K, br=0.78, fh=1.76, gw=0.16, form="korb"), dict(y=4.40, stoff=K, br=0.86, fh=1.82, gw=0.17), dict(y=7.80, stoff=K, br=0.80, fh=1.80, gw=0.16, form="korb")]
    B = dict(sockel=1.00, sockelstoff="Quaderstein", stein=W, rahmen=F, tuer="Holzrot", teilung="T", b=0.86, oben=T, baender=[(1.62, 0.16, 0.09)], reihen=reihen)
    gerade = dict(form="gerade")
    # Turm: gerade Fenster, im vierten Geschoss schlicht
    V = dict(B, oben=H, baender=[(4.18, 0.20, 0.14)], b=0.88, reihen=[dict(y=1.03, stoff=K, br=0.8, fh=1.8, gw=0.16), dict(y=4.40, stoff=K, br=0.92, fh=1.80, gw=0.17), dict(y=7.80, stoff=K, br=0.90, fh=1.78, gw=0.17), dict(y=11.56, stoff=K, br=0.59, fh=1.50, gw=0.17, fenster=dict(teilung="einfach"))])

    def bogenladen(x, b, unten):
        return dict(art="loch", o=bogen(x, b, *((2.36, unten, 0.80) if b > 1.2 else (2.72, unten, 0.52))), bau=tief_fenster(0.32, "Ladengrau", "kreuz" if b > 1.2 else "hoch"))
    h.front(*S2, {**B, "oben": H, "steilbis": False, "reihen": [*[dict(r, form="gerade") for r in reihen], dict(y=11.3, stoff=K, br=0.75, fh=1.35, gw=0.16)], "baender": [], "achsen": [e(1.6), e(4.3)]})
    h.front(*S1, {**B, "baender": [], "steilbis": (0.0, 6.5), "achsen": []})
    h.front(*O, {**B, "steilbis": (-1.2, 7.56), "achsen": [e(x, doppel=True, b=0.70) for x in (2.36, 5.56)]})
    h.front(*TO, {**V, "steilbis": False, "achsen": [e(mo, je={0: bogenladen(mo, 1.62, 0.56)})]})
    h.front(*TK, {**V, "steilbis": False, "achsen": [e(mk, je={0: bogenladen(mk, 1.02, 0.42), 1: dict(o=oeffnung(mk, 0.88, 4.46, 7.12))})]})
    h.front(*TN, {**V, "steilbis": False, "achsen": [e(mn, je={0: bogenladen(mn, 1.62, 0.56)})]})
    h.front(*N, {**B, "steilbis": (0.0, L + 1.2), "achsen": [e(2.30), e(4.58), e(6.86, je={0: laden(6.28, 7.52, 1.02, 3.46, stoff=W, rahmen_="Ladengrau")}), e(9.06, je={0: laden(8.54, 9.50, 1.20, 3.50, (8.54, 9.50), 0.24, "Holzdunkel", stoff=W)})]})
    h.front(*W1, {**B, "baender": [], "steilbis": (-1.2, 3.61), "reihen": [dict(r, form="gerade") for r in reihen], "achsen": [e(1.8)]})
    h.front(*W2, {**B, "oben": H, "steilbis": False, "baender": [], "reihen": [*[dict(r, form="gerade") for r in reihen], dict(y=11.3, stoff=K, br=0.75, fh=1.35, gw=0.16)], "achsen": [e(1.3), e(3.4)]})

    def oben(h, s):
        for zug in ([s1, A, b0], [G, Fw, NW]):
            h.traufgesims(s, zug, T, W, vor_=0.40, hoch=0.34)
        kranz_ = [b0, b1, C, D, E, G]
        h.traufgesims(s, kranz_, 11.72, W, vor_=0.42, rinne=False, hoch=0.52, ende=0.16)
        h.traufgesims(s, kranz_, H + 0.08, W, vor_=0.40, hoch=0.34, ende=0.10)
        h.traufgesims(s, [s3, s2], H + 0.08, W, vor_=0.25, hoch=0.22, ende=0.10)
        h.traufgesims(s, W2, H + 0.08, W, vor_=0.25, hoch=0.22, ende=0.10)
        wange(h, s, TO, K, T, H + 0.05, 0.13, 0.5, 14.15, 0.45, seiten=(0,))
        wange(h, s, TN, K, T, H + 0.05, 0.34, 0.5, 14.15, 0.45, seiten=(1,))
        wange(h, s, S2, K, T, H + 0.05, 0.47, 0.5, 14.15, 0.45, seiten=(1,))
        wange(h, s, W2, K, T, H + 0.05, 0.55, 0.5, 14.15, 0.45, seiten=(0,))
        # Klinkerlisenen zwischen den Achsen, Zahnfries, Band in Höhe der oberen Fensterköpfe
        for f, xs, gu in ((O, [(0.0, 1.16), (3.56, 4.36), (6.76, 7.56)], [(1.16, 3.56), (4.36, 6.76)]), (N, [(0.0, 1.52), (3.08, 3.80), (5.36, 6.08), (7.64, 8.28), (9.84, L)], [(1.52, 3.08), (3.80, 5.36), (6.08, 7.64), (8.28, 9.84)])):
            if s < 2:
                h.pilaster(s, *f, [(a, b, y0, y1) for a, b in xs for y0, y1 in ((3.70, T - 0.3),)], K, 0.06)
                h.pilaster(s, *f, [(a, b, 10.33, 10.45) for a, b in xs], W, 0.09)
                h.pilaster(s, *f, [(a, b, 4.42, 4.50) for a, b in gu], K, 0.05)
            if s == 0:
                h.pilaster(s, *f, [(a + 0.04 + 0.16 * i, a + 0.12 + 0.16 * i, 4.34, 4.42) for a, b in gu for i in range(int((b - a - 0.05) / 0.16))], "KlinkerDunkel", 0.05)
        for x in (2.36, 5.56):
            zwilling(h, s, O, x, 1.78, 3.60)
            zwilling(h, s, O, x, 8.60, 10.46)
            bogenfeld(h, s, O, x, 1.72, 7.30, 0.80, "Sockelstein", K, 0.25)
            if s == 0:
                n, R = h.netze[s], rahmen(h, O)
                for q in np.linspace(0.35, math.pi - 0.35, 7):
                    n.rohr("Sockelstein", [R.p(x + a * 0.78 * math.cos(q + w), 7.34 + a * 0.70 * math.sin(q + w), -0.035) for a, w in ((0.20, 0.0), (0.55, 0.14), (0.95, -0.08))], 0.04, 4, enden=False)
            h.pilaster(s, *O, [(x - 1.02, x + 1.02, 5.14, 5.26), (x - 1.00, x + 1.00, 8.46, 8.58)], W, 0.10)
        for x in (2.30, 4.58, 6.86, 9.06):
            bogenfeld(h, s, N, x, 0.92, 7.30, 0.62, "Sockelstein", K, 0.20)
            ring(h, s, N, x, 0.62, 0.76, 10.34, 0.26, 0.40, K, 0.06)
            h.pilaster(s, *N, [(x - 0.60, x + 0.60, 5.14, 5.26), (x - 0.58, x + 0.58, 8.46, 8.58)], W, 0.10)
            if x < 6:
                ring(h, s, N, x, 0.62, 0.76, 3.48, 0.26, 0.40, K, 0.05)
        # Turm: Verdachungen, Reliefs, Brüstungsfelder, Bögen im Erdgeschoss
        for f, x in ((TO, mo), (TK, mk), (TN, mn)):
            verdach(h, s, f, (x,), 10.83, 0.93, fries=0.20)
            h.pilaster(s, *f, [(x - 0.70, x + 0.70, 8.53, 8.66), (x - 0.68, x + 0.68, 11.98, 12.12), (x - 0.62, x + 0.62, 7.29, 7.36)], W, 0.09)
            h.pilaster(s, *f, [(x + vz * 0.53 - 0.09, x + vz * 0.53 + 0.09, 7.36, 8.53) for vz in (-1, 1)], W, 0.05)
            relief(h, s, f, x, 0.88, 7.38, 8.51)
            ohren(h, s, f, x, 0.88, 5.32 if f is not TK else 4.6, 7.12)
            ohren(h, s, f, x, 0.88, 8.70, 10.48)
            if f is not TK:
                h.pilaster(s, *f, [(x - 0.72, x + 0.72, 5.19, 5.32)], W, 0.11)
                h.pilaster(s, *f, [(x - 0.66, x + 0.66, 4.42, 5.19)], W, 0.04)
                h.pilaster(s, *f, [(x - 0.50, x + 0.50, 4.56, 5.06)], "Werkstein", 0.055)
        ladenbogen(h, s, TO, mo, 1.62, 0.56, 2.36, 0.80)
        ladenbogen(h, s, TK, mk, 1.02, 0.42, 2.72, 0.52)
        ladenbogen(h, s, TN, mn, 1.62, 0.56, 2.36, 0.80)
        if s < 2:
            for f, xx in ((TO, (0.35, LO - 0.35)), (TK, ()), (TN, (0.35, LN - 0.35))):
                h.pilaster(s, *f, [(x - 0.07, x + 0.07, 4.02, 4.18) for x in xx], W, 0.12)
                h.pilaster(s, *f, [(x - 0.28, x + 0.28, 4.38, 4.62) for x in xx], W, 0.10)
            n, R = h.netze[s], rahmen(h, TK)
            for x in (mk - 0.88, mk + 0.88):
                konsole(n, R, x, 4.22, 0.62, s, b=0.32, hoch=0.68)
            fuss = h.grund(*TK)
            for i in range(4):                    # Stufen vor der Ladentür
                kiste(n, "Sockelstein", R, mk - 0.62 - 0.12 * i, mk + 0.62 + 0.12 * i, fuss - 0.4, 0.42 - i * (0.42 - fuss) / 4, -0.30 * i - 0.32, 0.30 if i == 0 else 0.0)
        schmiedebalkon(h, s, TK, mk, 4.38, b=LK - 0.10, t=0.80)
        g = dict(tief=2.0, stoff="Schiefer", stein=W, giebel=False, rahmen=F, gesims=True)
        for x in (2.25, 5.50):
            h.gaube(s, *O, x, 12.14, 1.72, 1.50, doppel=True, kopf=0.22, t=0.10, teilung="einfach", **g)
        for x in (2.36, 4.60, 6.86, 9.10):
            h.gaube(s, *N, x, 12.24, 0.74, 1.50, kopf=0.22, t=0.10, teilung="hoch", **g)
        kellerfenster(h, s, TO, (mo,), -0.25, 0.75, 0.42)
        kellerfenster(h, s, TN, (mn,), -0.15, 0.75, 0.42)
        kellerfenster(h, s, N, (2.3, 4.6, 6.7), 0.02, 0.62, 0.55)
        kellerfenster(h, s, O, (2.4, 5.6), -0.20, 0.70, 0.45)
        schornstein(h, s, O, 4.95, 5.3, 15.5, 18.1, 0.95, 0.65, "Klinkerrot")
        schornstein(h, s, N, 5.2, 6.2, 16.0, 18.3, 0.95, 0.65, "Klinkerrot")
        fallrohre(h, s, O, (7.48,), T)
        fallrohre(h, s, N, (0.10,), T)
    return dict(traufe=T, dach="Schieferplatte", mansardstoff="Schiefer", rueckwand=K, rueckreihen=(1.0, 4.40, 7.80), zutaten=[oben])


K57 = {"CQ6K": (["CQ6K"], "408_5654", kessel57)}
