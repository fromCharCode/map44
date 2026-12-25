"""Eckhäuser an der Rudolf-Renner-Straße nach Fotos (Wikimedia Commons, nur angesehen). Aufruf über haeuser.py.

Maße: Achsen und Höhen aus den entzerrten Fotos, Hauslängen aus dem Kataster, Traufen und Hauben gegen DOM1 geprüft. Schriften, Firmennamen und Markisen bleiben weg.
"""
import math

import numpy as np

from ecken import eckbau, winkel
from haus import UP, d, e, flaeche, kiste, prisma, rahmen, st
from fotos22 import kellerfenster, versetzt
from kessel import OHNE_EG, bogenkranz, innen, laden, schornstein
from nachbarn import fallrohre
from platz import konsole

WEG = {g: dict(art="-") for g in range(5)}


def zierbogen(h, s, f, xs, y, hoch, b=1.10, breit=0.24, ohr=0.30, schluss=0.24, stein="Sandstein", feld="Sockelstein", strahlen=7, konsolen=False):
    """Halbrundes Schmuckfeld über einem Fenster: Muschel, breiter Bogen mit waagerechten Enden, Schlussstein. y: Kämpferhöhe"""
    n, R, k = h.netze[s], rahmen(h, f), (10, 5, 3)[s]
    a, a2 = b / 2, b / 2 + breit
    bg = lambda x, r, o, t: [R.p(x - r * math.cos(math.pi * i / k), y + o * math.sin(math.pi * i / k), t) for i in range(k + 1)]        # noqa: E731
    for x in xs:
        flaeche(n, feld, bg(x, a, hoch, -0.02)[::-1], st(0.36, 0.0, 0.85), R.a)
        I, A = bg(x, a, hoch, -0.13), bg(x, a2, hoch + breit, -0.13)
        for i in range(k):
            flaeche(n, stein, [I[i], I[i + 1], A[i + 1], A[i]], st(0.50, 0.0), R.a)
        if s == 2:
            continue
        A0, I0 = bg(x, a2, hoch + breit, 0.0), bg(x, a, hoch, -0.02)
        for i in range(k):
            m = R.u * (-math.cos(math.pi * (i + 0.5) / k)) + UP * math.sin(math.pi * (i + 0.5) / k)
            flaeche(n, stein, [A[i], A[i + 1], A0[i + 1], A0[i]], st(0.55, 0.0), m)
            flaeche(n, stein, [I[i], I[i + 1], I0[i + 1], I0[i]], st(0.38, 0.0), -m)
        for vz in (-1, 1):
            z = sorted((x + vz * a, x + vz * (a2 + ohr)))
            kiste(n, stein, R, *z, y - 0.20, y + 0.04, -0.15, 0.0)
            if konsolen:
                prisma(n, stein, R, [(x + vz * (a2 + 0.05) + c, y - 0.20 - q) for c, q in ((-0.07, 0.42), (0.07, 0.42), (0.11, 0.0), (-0.11, 0.0))], -0.13, 0.0)
        o = hoch + breit + schluss
        prisma(n, stein, R, [(x - 0.09, y + hoch * 0.72), (x + 0.09, y + hoch * 0.72), (x + 0.16, y + o), (x - 0.16, y + o)], -0.20, 0.0)
        if s == 0 and strahlen:
            for w in np.linspace(0.30, math.pi - 0.30, strahlen):
                n.rohr(stein, [R.p(x + 0.10 * math.cos(w), y + 0.06 + 0.10 * math.sin(w), -0.03), R.p(x + a * 0.90 * math.cos(w), y + hoch * 0.88 * math.sin(w) + 0.02, -0.03)], 0.030, 3, enden=False)


def bossen(h, s, f, bereiche, ys, hoch=0.27, vor_=0.07, stein="Sandstein"):
    """Einzelne Bossenquader in der Klinkerfläche"""
    h.pilaster(s, *f, [(x0, x1, y, y + hoch) for x0, x1 in bereiche for y in ys], stein, vor_)


def klosterhaube(h, s, ort, y, profil, drehung, stoff="Schiefer", grat="Schiefergrat", fase=0.17):
    """Vierseitige Haube mit abgefasten, blechbekleideten Graten. profil [(halbe Breite, Höhe über y)], fase: Anteil der halben Breite"""
    n, c, w = h.netze[s], h.lokal(ort), math.radians(drehung)
    ux, uz = np.array([math.cos(w), -math.sin(w)]), np.array([math.sin(w), math.cos(w)])
    if s == 2:
        profil = profil[::2] + ([profil[-1]] if len(profil) % 2 == 0 else [])
    ringe = []
    for b, z in profil:
        g = b * (1 - fase)
        P = [(-g, b), (g, b), (b, g), (b, -g), (g, -b), (-g, -b), (-b, -g), (-b, g)]
        ringe.append([np.array([c[0] + p * ux[0] + q * uz[0], y + z, c[1] + p * ux[1] + q * uz[1]]) for p, q in P])
    for A, B in zip(ringe[:-1], ringe[1:]):
        for i in range(8):
            j = (i + 1) % 8
            m = (A[i] + A[j]) / 2 - np.array([c[0], A[i][1], c[1]])
            flaeche(n, grat if i % 2 else stoff, [A[i], A[j], B[j], B[i]], st(0.42, 1.0), m + UP * 0.2)
    flaeche(n, grat, ringe[-1], st(0.42, 0.0), UP)


def renner55(h):
    """Rudolf-Renner-Straße 55, Ecke Kesselsdorfer Straße: Klinkerhaus mit Sandstein, vorspringender Schräge mit zwei Loggien, Attika, Haube und Laterne. Fotos Rudolf-Renner-Straße 55 DD.jpg (um 2012, Westfront und Schräge)
    und Dresden, Rudolf-Renner-Straße 55 (Februar 2022, Schräge und Südfront). Kesselsdorfer Straße: Achsen aus schräger Sicht zurückgerechnet. ANNAHME: Ost- und Hofseite, Teilung der Läden am Ostende"""
    T, Z, K, P_ = 12.6, 15.5, "KlinkerOrange", "PutzHell"
    W, C, Q = [(-2532.03, 740.72), (-2529.16, 752.51)], [(-2529.01, 757.25), (-2525.96, 759.28)], [(-2521.46, 757.71), (-2509.13, 755.54)]
    W2, Q2, Q3 = [(-2529.54, 752.60), (-2528.57, 756.60)], [(-2525.51, 758.64), (-2521.42, 757.93)], [(-2509.09, 755.79), (-2504.40, 754.97)]
    LW, LC, LQ, L2, LQ2, L3 = (math.dist(*f) for f in (W, C, Q, W2, Q2, Q3))
    band = [(4.58, 0.30, 0.20), (5.36, 0.15, 0.06)]
    A = dict(sockel=0.86, sockelstoff=P_, stein="Sandstein", rahmen="Fensterrot", tuer="Holzrot", b=0.98, oben=T, baender=band, teilung="T", reihen=[
        dict(y=0.86, stoff=P_, br=1.00, fh=1.92, form="segment", gw=0.14), dict(y=4.90, stoff=K, br=0.62, fh=1.92, gw=0.17), dict(y=8.75, stoff=K, br=0.56, fh=1.70, gw=0.17)])
    B = {**A, "oben": Z, "reihen": [*A["reihen"], dict(y=T, stoff=K, br=0.36, fh=1.10, b=0.80, gw=0.16)]}
    kopf = {3: dict(b=0.80)}
    xw, xq, x3 = (1.88, 4.21, 6.54, 8.87, 11.20), tuple(0.75 + 2.12 * i for i in range(6)), (1.43, 3.15)
    m, mw, mq = LC / 2, 2.12, 2.05
    h.front(*W, {**A, "felder": [(0.0, 7.50, {0: K, "sockel": "Quaderstein"}), (7.50, LW, {})], "achsen": [e(x, je=OHNE_EG if x > 7.5 else {}) for x in xw] + [laden(10.03, 3.10, 3.32, 0.38)]})
    h.front(*W2, {**B, "steilbis": False, "achsen": [e(mw, je={**OHNE_EG, **kopf}), laden(2.15, 2.86, 3.35, 0.38)]})
    h.front(W2[1], C[0], {**B, "steilbis": False, "achsen": []})
    li = lambda b: dict(art="loggia", bb=1.90, b=0.66, bis=b, bogen="korb", platte=0)                     # noqa: E731
    h.front(*C, {**B, "steilbis": False, "achsen": [e(m, je={0: dict(art="laden", b=1.60, ab=0.06, bis=3.35, form="gerade"), 1: li(3.02), 2: li(3.10), **kopf})]})
    h.front(C[1], Q2[0], {**B, "steilbis": False, "achsen": []})
    h.front(*Q2, {**B, "steilbis": False, "achsen": [e(mq, je={**OHNE_EG, **kopf}), laden(2.05, 2.80, 3.35, 0.38)]})
    h.front(*Q, {**A, "achsen": [e(x, je=OHNE_EG) for x in xq] + [laden(3.05, 4.80, 3.30, 0.40), laden(7.75, 1.90, 3.25, 0.40), laden(9.55, 1.15, 3.25, 0.06), laden(11.20, 1.55, 3.25, 0.40)]})
    h.front(*Q3, {**A, "achsen": [e(x, je=OHNE_EG) for x in x3] + [laden(L3 / 2, 2.70, 3.30, 0.40)]})

    def oben(h, s):
        n, R = h.netze[s], rahmen(h, C)
        h.traufgesims(s, W, T)
        h.traufgesims(s, [Q[0], Q[1], Q3[0], Q3[1]], T)
        eckbau(h, s, W2, C, Q2, T, Z, K, zug=[W2[0], W2[1], C[0], C[1], Q2[0], Q2[1]], tief=2.2)
        # Schmuckfelder über den Fenstern beider Obergeschosse
        for f, xs in ((W, xw), (W2, (mw,)), (Q2, (mq,)), (Q, xq), (Q3, x3)):
            zierbogen(h, s, f, xs, 7.72, 0.62)
            zierbogen(h, s, f, xs, 11.22, 0.40)
        for f, xs in ((W, xw), (W2, (mw,)), (Q2, (mq,)), (Q, xq), (Q3, x3)):
            if s < 2:
                h.pilaster(s, *f, [(x - 0.62, x + 0.62, 4.90, 5.34) for x in xs], "Sockelstein", 0.03)
        for f, xs in ((W, xw[:2]), (W2, (mw,)), (Q2, (mq,)), (Q, xq[2:4])):
            if s < 2:
                h.pilaster(s, *f, [(x - 0.60, x + 0.60, 8.82, 9.18) for x in xs], "Sockelstein", 0.06)
        # Fenster des Turmgeschosses mit Rundbogen auf Konsolen
        for f, x in ((W2, mw), (C, m), (Q2, mq)):
            zierbogen(h, s, f, (x,), 14.42, 0.42, b=0.92, breit=0.17, ohr=0.12, schluss=0.0, strahlen=0, konsolen=True, feld="Sandstein")
            if s < 2:
                for vz in (-1, 1):
                    prisma(n, "Sandstein", rahmen(h, f), sorted([(x + vz * 0.55, 12.72), (x + vz * 0.86, 12.72), (x + vz * 0.62, 13.05), (x + vz * 0.55, 13.45)], key=lambda q: (q[1], q[0] * (1 if q[1] < 12.8 else -1))), -0.09, 0.0)
        # Bossenquader an den Kanten
        ys = (5.60, 6.72, 7.86, 9.18, 10.32, 11.42)
        bossen(h, s, W2, ((0.0, 0.50), (L2 - 0.48, L2)), ys)
        bossen(h, s, Q2, ((0.0, 0.48), (LQ2 - 0.50, LQ2)), ys)
        bossen(h, s, C, ((-0.07, 0.52), (LC - 0.52, LC + 0.07)), ys)
        for f in ((W2[1], C[0]), (C[1], Q2[0])):
            bossen(h, s, f, ((0.0, math.dist(*f)),), ys + (13.35, 14.10))
        bossen(h, s, W2, ((0.0, 0.45),), (13.55,))
        bossen(h, s, Q2, ((LQ2 - 0.45, LQ2),), (13.55,))
        bossen(h, s, W2, ((L2 - 0.60, L2),), (13.35, 14.10))
        bossen(h, s, Q2, ((0.0, 0.60),), (13.35, 14.10))
        bossen(h, s, C, ((-0.07, 0.42), (LC - 0.42, LC + 0.07)), (13.35,))
        # Kragsteine mit Köpfen unter dem Kranzgesims, die Köpfe als schlichte Bossen
        for f, xs in ((W2, (0.30, L2 - 0.30)), (C, (0.22, LC - 0.22)), (Q2, (0.30, LQ2 - 0.30))):
            for x in xs:
                konsole(n, rahmen(h, f), x, Z - 0.42, 0.24, s, b=0.36, hoch=0.72)
                if s == 0:
                    prisma(n, "Sandstein", rahmen(h, f), [(x + 0.13 * math.cos(a), Z - 0.70 + 0.19 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 9)[:-1]], -0.30, -0.10)
        # Balkone vor den Loggien
        for y in (4.90, 8.80):
            kiste(n, "Sandstein", R, m - 1.62, m + 1.62, y - 0.22, y, -0.92, 0.0)
            ecken_ = [R.p(m - 1.55, y, 0.0), R.p(m - 1.55, y, -0.86), R.p(m + 1.55, y, -0.86), R.p(m + 1.55, y, 0.0)]
            if s == 2:
                flaeche(n, "Gitterfern", [ecken_[1], ecken_[2], ecken_[2] + UP * 0.95, ecken_[1] + UP * 0.95], st(0.5, 0.0), R.a)
                continue
            kiste(n, "Sandstein", R, m - 1.68, m + 1.68, y - 0.12, y - 0.02, -0.98, 0.0)
            for x in (m - 1.24, m + 1.24):
                konsole(n, R, x, y - 0.22, 0.74, s, b=0.36, hoch=0.95 if y < 6 else 1.05, stoff=P_ if y < 6 else "Sandstein")
            for p, q in zip(ecken_, ecken_[1:]):
                for dy, r in ((0.08, 0.015), (0.72, 0.012), (0.82, 0.015), (0.95, 0.022)):
                    n.rohr("Gittergrau", [p + UP * dy, q + UP * dy], r, 4, enden=False)
                l = float(np.linalg.norm(q - p))
                k, u = max(1, round(l / (0.13 if s == 0 else 0.35))), (q - p) / l
                for i in range(k + 1):
                    a = p + (q - p) * i / k
                    n.rohr("Gittergrau", [a + UP * 0.08, a + UP * 0.72], 0.009 if s == 0 else 0.016, 3, enden=False)
                if s == 0 and l > 2:              # Rankenfelder in der Mitte und an den Seiten
                    for c in (0.55, l / 2, l - 0.55):
                        for vz in (-1, 1):
                            n.rohr("Gittergrau", [p + u * (c + vz * (0.04 + 0.16 * math.sin(math.pi * j / 6))) + UP * (0.12 + 0.56 * j / 6) - R.a * -0.02 for j in range(7)], 0.013, 3, enden=False)
        # Giebel der Schräge, Attika, Haube, Laterne
        h.giebel(s, *C, [(0.0, 0.0), (0.0, 0.10), (m, 0.98), (LC, 0.10), (LC, 0.0)], K, y=Z, first=(m, 0.90), tiefe=1.0, kante=0.20, unter=0.0)
        ort, w = innen(C, m, 1.98), winkel(C)
        h.helm(s, ort, Z + 0.05, [(1.92, 0.0), (1.92, 0.92), (2.04, 1.00), (2.04, 1.14)], seiten=4, drehung=w, stoff="Sandstein", grat=False)
        klosterhaube(h, s, ort, Z + 1.18, [(1.94, 0.0), (1.90, 0.10), (1.86, 0.45), (1.75, 0.92), (1.55, 1.42), (1.27, 1.90), (0.92, 2.32), (0.62, 2.62), (0.56, 2.80)], w)
        h.gaube(s, innen(C, 0.0, 0.10), innen(C, LC, 0.10), m, Z + 1.52, 0.50, 0.86, t=0.0, tief=1.3, stoff="Blechgrau", stein="Blechgrau", rahmen="Fensterrot")
        y = Z + 3.98
        h.helm(s, ort, y, [(0.74, 0.0), (0.62, 0.14), (0.54, 0.38)], drehung=w, stoff="Blechgrau", grat=False)
        bogenkranz(h, s, ort, y + 0.38, 0.48, 0.92, w, "Blechgrau")
        h.helm(s, ort, y + 1.30, [(0.50, 0.0), (0.78, 0.10), (0.78, 0.20), (0.56, 0.44), (0.52, 0.72), (0.38, 1.02), (0.16, 1.20), (0.05, 1.30)], drehung=w, stoff="Blechgrau", grat=False, spitze=1.05)
        # Mansardgauben, am Ostende mit Giebel
        for x in xw:
            h.gaube(s, *W, x, T + 0.32, 0.66, 1.16, t=0.12, giebel=False, rahmen="Fensterrot", tief=1.6)
        h.gaube(s, *Q, xq[0], T + 0.32, 0.66, 1.16, t=0.12, giebel=False, rahmen="Fensterrot", tief=1.6)
        for x in (3.90, 7.10, 10.05):
            h.gaube(s, *Q, x, T + 0.32, 1.46, 1.16, t=0.12, giebel=False, rahmen="Fensterrot", doppel=True, tief=1.6)
        h.gaube(s, *Q3, L3 / 2, T + 0.30, 1.72, 1.24, t=0.05, rahmen="Fensterrot", doppel=True, tief=1.8)
        kellerfenster(h, s, W, xw[:3], 0.18, 0.72, 0.36)
        for f, x in ((W2, -0.06), (Q, 0.10), (Q3, 0.06)):
            fallrohre(h, s, f, (x,), T)
    return dict(traufe=T, dach="Schiefer", rueckwand=K, rueckreihen=(1.0, 4.9, 8.6), zutaten=[oben])


RENNER = {"DNyL": (["DNyL"], "408_5654", renner55)}
