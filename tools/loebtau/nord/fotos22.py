"""Häuser nach der Fotoserie „Stadtbildfotografie Dresden“ von April und Juni 2022 (Wikimedia Commons, CC BY-SA 4.0, nur angesehen). Aufruf über haeuser.py.

Maße der Straßenfronten aus den Fotos: Längenmaßstab aus der Frontlänge im LoD2, Höhen gegen Gelände und DOM1 geprüft.
Was das Foto nicht zeigt, ist im Text des Hauses als ANNAHME genannt.
"""
import math

import numpy as np

from haus import UP, Rahmen, auf, d, e, flaeche, kiste, prisma, rahmen, st, umlauf, v, verdachung, wand


def versetzt(f, x0, x1, vor=0.0):
    """Abschnitt x0 bis x1 der Front f, um vor Meter nach außen gerückt"""
    u = np.subtract(f[1], f[0]) / math.dist(*f)
    a = np.array([-u[1], u[0]]) * vor
    return [tuple(auf(f, x0) + a), tuple(auf(f, x1) + a)]


def dachprofil(h, f, profil, tief=None):
    """Dach des Hauptteils durch ein Profil quer zur Front ersetzen: profil [(Tiefe hinter der Front, Höhe über dem Hausfuß)]. Für Dächer, die das LoD2 zu einfach führt.
    tief: Tiefe der Seitenwände, wenn das Dach hinten übersteht"""
    b, L = h.haupt, math.dist(*f)
    u = np.subtract(f[1], f[0]) / L
    i = np.array([u[1], -u[0]])
    p3 = lambda x, t, y: [*(np.asarray(f[0]) + u * x + i * t), y]                          # noqa: E731
    D = []
    for (t0, y0), (t1, y1) in zip(profil, profil[1:]):
        a, c, g, k = p3(0, t0, y0), p3(L, t0, y0), p3(L, t1, y1), p3(0, t1, y1)
        for w in ((a, c, g), (a, g, k)):
            D += [z for p in w for z in (p[0], p[2], p[1])]
    b["roof"], b["gables"] = D, []

    def seiten(h, s):
        for x, vz in ((0.0, -1), (L, 1)):
            p = profil[:-1] + [(tief or profil[-1][0], profil[-1][1])]
            unten = [(p[0][0], h.traufe - 0.3)] + p + [(p[-1][0], h.traufe - 0.3)]
            pts = [h.lokal(p3(x, t, y)[:2]).tolist() + [y] for t, y in unten]
            flaeche(h.netze[s], "Putz", [v(q[0], q[2], q[1]) for q in pts], st(0.45, 1.0), v(u[0], 0, u[1]) * vz)
    return seiten


def kellerfenster(h, s, f, xs, y, b=0.62, hoch=0.26):
    if s < 2:
        h.pilaster(s, *f, [(x - b / 2, x + b / 2, y, y + hoch) for x in xs], "Eisengrau", 0.012)


def freitreppe(h, s, f, x, breit, oben, stufen=6, tritt=0.30, wangen=True, stoff="Sockelstein"):
    """Stufen vor einer Tür, von oben (Höhe über dem Hausfuß) bis zum Gelände"""
    n, R = h.netze[s], rahmen(h, f)
    fuss = h.grund(*f)
    hoch = (oben - fuss) / stufen
    for i in range(stufen):
        kiste(n, stoff, R, x - breit / 2, x + breit / 2, fuss - 0.4, oben - i * hoch, -(i + 1) * tritt - 0.25, 0.0)
    if wangen:
        t = stufen * tritt + 0.05
        for vz in (-1, 1):
            a = x + vz * (breit / 2 + 0.17)
            seite = [(0.0, fuss - 0.4), (-t, fuss - 0.4), (-t, fuss + 0.45), (-0.45, oben + 0.75), (0.0, oben + 0.75)]
            for q in (-1, 1):
                flaeche(n, stoff, [R.p(a + q * 0.17, y, w) for w, y in seite], st(0.45, 0.0), R.u * q)
            for (ta, ya), (tb, yb) in zip(seite[1:], seite[2:]):
                flaeche(n, stoff, [R.p(a - 0.17, ya, ta), R.p(a + 0.17, ya, ta), R.p(a + 0.17, yb, tb), R.p(a - 0.17, yb, tb)], st(0.5, 0.0), R.a + UP * 0.5)


def burgk24(h):
    """Burgkstraße 24. Foto 17.6.2.40-040420 vom 12.06.2022 zeigt die nördliche Hälfte bis zur Haustür: rote Klinkerstreifen mit je zwei Achsen, dazwischen Naturstein. Südliche Hälfte
    danach gespiegelt, Mittelgiebel nur nach dem DOM1 (Höhe, Breite) und in schlichter Form: ANNAHME. Dach nach DOM1 und Orthophoto 2018"""
    T, K, W = 15.9, "KlinkerZiegel", "Naturstein"
    O = [(-2311.34, 269.88), (-2307.68, 286.22)]
    L = math.dist(*O)
    m, st_ = L / 2, 3.9
    A = dict(sockel=0.8, stein=W, sockelstoff=W, rahmen="Fensterdunkel", tuer="Holzdunkel", b=0.80, baender=[(4.25, 0.26, 0.12)], oben=T)
    rot = {**A, "reihen": [dict(y=0.8, stoff=W, br=0.95, fh=1.85, form="segment", gewaende=None), dict(y=4.52, stoff=K, br=0.83, fh=1.85), dict(y=8.2, stoff=K, br=0.80, fh=1.72), dict(y=11.7, stoff=K, br=0.80, fh=1.68)]}
    stein = {**A, "reihen": [dict(y=0.8, stoff=W, br=0.95, fh=1.85, form="segment", gewaende=None), *[dict(y=y, stoff=W, br=b, fh=f, gewaende=None) for y, b, f in ((4.52, 0.83, 1.85), (8.2, 0.80, 1.72), (11.7, 0.80, 1.68))]]}
    F1, F2, F3 = versetzt(O, 0.0, st_, 0.12), versetzt(O, st_, L - st_, -0.12), versetzt(O, L - st_, L, 0.12)
    ax = [1.33, 2.87]
    B = math.dist(*F2)
    h.front(*F1, {**rot, "achsen": [e(1.25), e(2.66)]})
    h.front(*F2, {**stein, "achsen": [*[e(x) for x in ax], e(B / 2, je={0: dict(art="tuer", b=1.35, bis=3.45, form="segment")}), *[e(B - x) for x in ax[::-1]]]})
    h.front(*F3, {**rot, "achsen": [e(st_ - 2.66), e(st_ - 1.25)]})
    seiten = dachprofil(h, O, [(0.0, T), (1.0, 17.1), (4.6, 19.9), (9.5, 19.9), (11.0, 18.0), (14.95, 17.15)], 14.0)

    def oben(h, s):
        seiten(h, s)
        for f in (F1, F2, F3):
            h.traufgesims(s, f, T, stein=W)
        if s < 2:
            h.pilaster(s, *F2, [(x - 0.60, x + 0.60, y - 0.11, y) for x in (*ax, *[B - x for x in ax]) for y in (1.75, 5.35, 9.0, 12.5)] + [(a, b, 7.44, 7.60) for a, b in ((0.68, 3.52), (B / 2 - 0.75, B / 2 + 0.75), (B - 3.52, B - 0.68))], W, 0.11)
            h.pilaster(s, *F2, [(x - 0.60, x - 0.42, y0, y1) for x in (*ax, *[B - x for x in ax]) for y0, y1 in ((5.35, 7.44), (9.0, 10.75))] + [(x + 0.42, x + 0.60, y0, y1) for x in (*ax, *[B - x for x in ax]) for y0, y1 in ((5.35, 7.44), (9.0, 10.75))], W, 0.03)
            n = h.netze[s]
            for f, x in ((F2, 0.10), (F2, B - 0.10)):
                R = rahmen(h, f)
                n.rohr("Rinne", [R.p(x, T - 0.3, -0.08), R.p(x, 0.0, -0.08)], 0.05, 6 if s == 0 else 4, enden=False)
        k = [(-3.25, 0.0), (-3.25, 0.75), (-2.85, 0.75), (-0.75, 4.25), (-0.75, 4.75), (0.75, 4.75), (0.75, 4.25), (2.85, 0.75), (3.25, 0.75), (3.25, 0.0)]
        h.giebel(s, *F2, [(B / 2 + a, b) for a, b in k], W, [(B / 2 - 0.6, 0.8, T + 0.95, T + 2.45), (B / 2 + 0.6, 0.8, T + 0.95, T + 2.45)], first=(B / 2, 4.0), tiefe=5.0, stein=W, rahmen="Fensterdunkel")
        if s < 2:                                 # Ohren an den Gewänden der Klinkerstreifen
            for f, xs in ((F1, (1.25, 2.66)), (F3, (st_ - 2.66, st_ - 1.25))):
                h.pilaster(s, *f, [(x + vz * 0.60 - 0.04, x + vz * 0.60 + 0.04, *z) for x in xs for vz in (-1, 1) for y0, y1 in ((5.35, 7.20), (9.0, 10.72), (12.5, 14.18)) for z in ((y0 - 0.02, y0 + 0.46), (y1 - 0.24, y1 + 0.16))], W, 0.05)
        for f, x in ((F1, 1.95), (F3, st_ - 1.95)):
            h.gaube(s, *f, x, T + 0.45, 1.5, 1.05, giebel=False, doppel=True, rahmen="Fensterdunkel", t=0.35)
    return dict(traufe=T, dach="Schiefer", flachstoff="Dachbahn", steigung=1.2, neben=[dict(bei=b, oben=y) for b, y in (((-2297.0, 269.9), 17.36), ((-2295.1, 274.8), 17.2), ((-2294.6, 280.0), 17.36), ((-2295.0, 276.77), 17.3), ((-2295.9, 272.98), 17.3))], rueckreihen=(0.8, 4.4, 8.0, 11.6), zutaten=[oben])


def rettungswache(h):
    """Grumbacher Straße 28, Rettungswache. Foto 17.6.2.40-040293 vom 21.04.2022 (Westseite und Südfront), Orthophotos 2021 (Nordseite mit Toren) und 2025/26 (Südfront), ohne die Aufschrift.
    ANNAHME: Teilung der Tore, untere Fenster der Osthälfte, Ostseite"""
    T = 7.88
    h.koerper((-2540.98, 372.95), (-2502.01, 363.73), 12.57, T)
    h.rahmenstoff = "Ladengrau"
    W, B = "PutzZiegel", (4.84, 6.03)
    L, D = h.L, h.D
    oben_s = [(4.9, 7.5), (9.7, 12.1), (13.5, 15.5), (16.1, 16.7), (17.1, 17.8), (18.3, 20.3), (21.7, 25.2), (26.3, 28.1), (29.1, 32.0), (32.7, 33.6), (34.3, 35.7), (35.9, 37.8)]
    unten_s = [(4.9, 6.2), (6.9, 8.1), (9.7, 12.0), (13.3, 17.0), (18.0, 21.5), (25.6, 27.7), (29.5, 32.0)]
    oben_n = [(1.2, 2.8), (3.6, 5.5), (7.5, 8.4), (11.3, 12.3), (14.5, 16.3), (19.3, 21.5), (22.9, 25.0), (28.5, 31.7), (33.7, 36.0), (36.4, 39.0)]
    tore = [(6.1, 10.2), (10.2, 14.2), (14.2, 18.3), (18.3, 22.3), (22.3, 26.4), (28.2, 32.6), (32.6, 36.4)]
    zeile = lambda q, y0, y1: [((a + b) / 2, b - a, y0, y1, "zwei") for a, b in q]                             # noqa: E731

    def baender(h, s, seite, fenster, x0, x1, y0, y1):
        """Graues Band zwischen den Fenstern"""
        x = x0
        for a, b in [*fenster, (x1, x1)]:
            if a - x > 0.05:
                kiste(h.netze[s], "Putzgrau", h.R[seite], x, a, y0, y1, -0.025, 0.0)
            x = max(x, b)

    def bau(h, s):
        n = h.netze[s]
        fuss = -0.6
        h.mauer(s, (0, 0), (L, 0), W, T, zeile(oben_s, 4.74, 6.06) + zeile(unten_s, 0.84, 1.58), unten=fuss)
        h.mauer(s, (L, 0), (L, D), W, T, zeile([(2.0, 3.2), (6.0, 7.2)], 4.74, 6.06), unten=fuss)
        h.mauer(s, (L, D), (0, D), W, T, zeile([(L - b, L - a) for a, b in oben_n[::-1]], 4.84, 6.03), unten=fuss, tueren=[(L - 38.4, 1.1, 0.02, 2.2)])
        west = [(1.06, 2.21), (4.95, 6.10)]
        h.mauer(s, (0, D), (0, 0), W, T, zeile(west, 4.72, 6.06), unten=fuss, tueren=[(1.75, 1.3, 0.05, 2.45)])
        baender(h, s, "S", oben_s, 0.0, 37.8, *B)
        baender(h, s, "S", unten_s[:4], 4.9, 17.0, 0.84, 1.58)
        baender(h, s, "W", west, 2.21, D, *B)
        for seite, l in (("S", L), ("O", D), ("W", D)):
            kiste(n, "Attikagrau", h.R[seite], 0.0, l, fuss, 0.34, -0.03, 0.0)
        h.quader(s, "Attikagrau", 37.8, 39.0, D - 0.32, D + 0.35, fuss, 0.03)
        h.quader(s, "Attikagrau", -0.9, 0.32, D - 2.45, D - 1.05, fuss, 0.06)
        for a, b in tore:                         # Tore der Fahrzeughalle
            R = h.R["N"]
            x0, x1 = L - b + 0.12, L - a - 0.12
            kiste(n, "Ladengrau", R, x0, x1, 0.02, 3.55, -0.03, 0.0)
            if s < 2:
                kiste(n, "GlasHaus", R, x0 + 0.2, x1 - 0.2, 1.75, 2.45, -0.04, -0.03)
                for y in (0.72, 1.62, 2.58):
                    kiste(n, "Attikagrau", R, x0, x1, y, y + 0.04, -0.045, -0.03)
        h.attika(s, "Attika", T - 0.16, T + 0.12, 0.35, 0.05)
        h.dachflaeche(s, "Dachbahn", 0.3, L - 0.3, 0.3, D - 0.3, T - 0.12)
        h.quader(s, "Attika", 4.6, 5.9, 4.4, 6.0, T - 0.2, T + 0.45)
        # Pförtnerbau an der Nordwestecke unter weit auskragender Dachplatte
        yp, xp = D + 2.95, 4.6
        for a, b, c in (((xp, D), (xp, yp), "o"), ((xp, yp), (0.0, yp), "n"), ((0.0, yp), (0.0, D), "w")):
            l = math.dist(a, b)
            h.mauer(s, a, b, "Putzcreme", 2.86, [(l / 2, l - 0.3, 0.98, 1.86, "zwei")], unten=fuss)
        for x0, x1, y0, y1 in ((-1.04, 4.9, D, yp + 0.25), (-1.04, 0.0, D - 2.9, D)):
            h.quader(s, "Attika", x0, x1, y0, y1, 2.86, 3.14)
        h.quader(s, W, -1.0, -0.65, D - 1.2, D - 0.85, fuss, 2.86)
        if s < 2:
            for y in (D - 1.0, D - 4.4):          # Wasserspeier der Westseite
                h.quader(s, "Ladengrau", -0.22, 0.0, y, y + 0.09, 6.95, 7.04)
        n.rohr("Attikagrau", [h.q3(3.2, D - 1.2, T), h.q3(3.2, D - 1.2, T + 4.2)], 0.05, 6 if s == 0 else 4)
    return dict(bau=bau)


def gesims(h, s, zug, y, prof, stein="Naturstein", rinne=0.0):
    """Gesims über einem Linienzug, prof [(Ausladung, Höhe über y)]; rinne: Ausladung der Dachrinne"""
    ring = [h.lokal(p) for p in zug]
    umlauf(h.netze[s], stein, ring, [(a, y + b) for a, b in (prof if s < 2 else (prof[0], prof[-2], prof[-1]))], st(0.5, 0.0, 0.9), offen=True)
    if rinne and s < 2:
        umlauf(h.netze[s], "Rinne", ring, [(rinne - 0.02, y), (rinne + 0.10, y + 0.02), (rinne + 0.12, y + 0.12), (rinne - 0.02, y + 0.12)], st(0.4, 0.0), offen=True)


def flach(ring, y):
    """Ebenes Dach über einem Ring als Dreiecksliste im Kartenformat"""
    P = [tuple(p) for p in ring]
    if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(P, P[1:] + P[:1])) < 0:
        P = P[::-1]
    kreuz = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])                  # noqa: E731
    D = []
    while len(P) > 2:
        for i in range(len(P)):
            a, b, c = P[i - 1], P[i], P[(i + 1) % len(P)]
            if kreuz(a, b, c) <= 1e-9:
                continue
            if any(kreuz(a, b, q) >= 0 and kreuz(b, c, q) >= 0 and kreuz(c, a, q) >= 0 for q in P if q not in (a, b, c)):
                continue
            D += [z for p in (a, c, b) for z in (p[0], y, p[1])]
            break
        else:
            i = 0
        P.pop(i)
    return D


def ziegelrahmen(h, s, f, x, b, y0, y1, stoff="KlinkerZiegel", steine=0.31):
    """Verzahnter Rahmen aus roten Ziegeln beiderseits einer Öffnung, dazu die Schicht unter der Sohlbank"""
    if s == 2:
        return
    k = max(3, int((y1 - y0) / steine)) if s == 0 else 1
    for vz in (-1, 1):
        for i in range(k):
            t = (0.30 if i % 2 == 0 else 0.20) if s == 0 else 0.25
            a, c = sorted((x + vz * b / 2, x + vz * (b / 2 + t)))
            u, o = y0 + (y1 - y0) * i / k, y0 + (y1 - y0) * (i + 1) / k
            h.feld(s, *f, ([(a, u), (c, u)], [(a, o), (c, o)]), stoff)
    h.pilaster(s, *f, [(x - b / 2 - 0.10, x + b / 2 + 0.10, y0 - 0.13, y0)], "Sandstein", 0.10)


def bogenfeld(h, s, f, x, b, y, hoch, fuellung, ring="KlinkerZiegel", breit=0.26, schluss="Sandstein"):
    """Blendbogen über einem Fenster: Füllung, Ziegelring, Schlussstein"""
    if s == 2:
        return
    k = 10 if s == 0 else 5
    bg = lambda r, o: [(x - r * math.cos(math.pi * i / k), y + o * math.sin(math.pi * i / k)) for i in range(k + 1)]                 # noqa: E731
    h.feld(s, *f, ([(x - b / 2 - breit, y), (x + b / 2 + breit, y)], bg(b / 2 + breit, hoch + breit)), ring, 0.010)
    h.feld(s, *f, ([(x - b / 2, y), (x + b / 2, y)], bg(b / 2, hoch)), fuellung, 0.022)
    h.pilaster(s, *f, [(x - 0.10, x + 0.10, y + hoch - 0.04, y + hoch + breit + 0.08)], schluss, 0.08)


FOTOS22 = {"DatH": (["DatH"], "408_5654", burgk24), "DTxi": (["DTxi"], "408_5654", rettungswache)}

FLACHBAUTEN = {"DTxi", "burgk4", "burgk8", "go20", "burgk6", "burgk10alt"}                            # Baukörper aus neuhaus.Neubau statt aus dem LoD2
