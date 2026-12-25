"""Teile für Wohnhäuser nach 1990: Staffelgeschoss, Stabgeländer, Balkone mit Brüstungsplatten"""
import math

import numpy as np

from bau import leibung, wand
from haus import R0, UP, flaeche, kiste, oeffnung, rahmen, scheibe, spann, st, v


def parallel(P, d):
    """Vieleck mit gleicher Eckenzahl, jede Kante um d (Zahl oder je Kante) nach innen versetzt. P läuft von außen gesehen von links nach rechts"""
    d = d if hasattr(d, "__len__") else [d] * len(P)
    k = []
    for (p, q), t in zip(zip(P, P[1:] + P[:1]), d):
        u = np.subtract(q, p) / math.dist(p, q)
        k.append((np.asarray(p) + np.array([u[1], -u[0]]) * t, u))
    aus = []
    for i in range(len(P)):
        (p, u), (q, w) = k[i - 1], k[i]
        a = np.linalg.solve(np.array([u, -w]).T, q - p)
        aus.append(tuple(p + u * a[0]))
    return aus


def geschoss(h, s, f, y0, y1, stoff, loecher=(), fenster="Fensterweiss", bank=None, tief=0.12):
    """Wand eines zurückgesetzten Geschosses. loecher: [(Öffnung, Teilung oder Funktion(haus, s, R, Öffnung))]"""
    n, R, L = h.netze[s], rahmen(h, f), math.dist(*f)
    lo = [o for o, _ in loecher]
    wand(n, stoff, R, [(0.0, y0), (L, y0)], [(0.0, y1), (L, y1)], lo, st(0.42))
    for i, (o, teilung) in enumerate(loecher):
        if callable(teilung):
            teilung(h, s, R, o)
            continue
        if s < 2:
            leibung(n, stoff, R, o, tief, st(0.4, 0.0, 0.8))
            x0, x1, u, _ = spann(o)
            if bank and u > y0 + 0.05:
                kiste(n, bank, R, x0 - 0.04, x1 + 0.04, u - 0.05, u, -0.05, 0.0)
        scheibe(n, R, o, s, fenster, (i, L, y0), teilung, tief=tief if s < 2 else -0.004)


def boden(h, s, P, y, stoff):
    flaeche(h.netze[s], stoff, [v(h.lokal(p)[0], y, h.lokal(p)[1]) for p in P], st(0.45, 0.0), UP)


def gelaender(h, s, P, y, hoch=0.95, unten=0.10, g="Gittergrau", abstand=0.12, zu=False):
    """Stabgeländer über dem Linienzug P (Spielkoordinaten); zu: Linienzug schließen"""
    n = h.netze[s]
    Q = [v(h.lokal(p)[0], y, h.lokal(p)[1]) for p in (list(P) + [P[0]] if zu else P)]
    for p, q in zip(Q, Q[1:]):
        L = float(np.linalg.norm(q - p))
        if s == 2:
            u = (q - p) / L
            flaeche(n, "Gitterfern", [p + UP * unten, q + UP * unten, q + UP * hoch, p + UP * hoch], st(0.5, 0.0), v(-u[2], 0, u[0]))
            continue
        for dy, r in ((unten, 0.014), (hoch, 0.024)):
            n.rohr(g, [p + UP * dy, q + UP * dy], r, 4, enden=False)
        k = max(1, round(L / (1.5 if s == 0 else 3.0)))
        for i in range(k + 1):
            n.rohr(g, [p + (q - p) * i / k, p + (q - p) * i / k + UP * hoch], 0.022, 4, enden=False)
        m = max(1, round(L / (abstand if s == 0 else 0.42)))
        for i in range(1, m):
            a = p + (q - p) * i / m
            n.rohr(g, [a + UP * unten, a + UP * hoch], 0.007 if s == 0 else 0.013, 3, enden=False)


def plattenbalkon(h, s, f, x0, x1, y, t, felder=(3, 1), platte="Putzcreme", stahl="Eisengrau", seil=0.0):
    """Stahlbalkon mit Brüstungsplatten. y: Boden, felder: Platten vorn und an jeder Seite, seil: Höhe der Aufhängung an der Wand über dem Boden"""
    n, R = h.netze[s], rahmen(h, f)
    kiste(n, stahl, R, x0, x1, y - 0.17, y, -t, 0.0)
    P = [R.p(x0 + 0.03, y, 0.0), R.p(x0 + 0.03, y, -t + 0.03), R.p(x1 - 0.03, y, -t + 0.03), R.p(x1 - 0.03, y, 0.0)]
    if s == 2:
        for p, q, a in ((P[0], P[1], -R.u), (P[1], P[2], R.a), (P[2], P[3], R.u)):
            flaeche(n, platte, [p + UP * 0.05, q + UP * 0.05, q + UP * 0.82, p + UP * 0.82], st(0.5, 0.0), a)
        return
    for p, q, k in ((P[0], P[1], felder[1]), (P[1], P[2], felder[0]), (P[2], P[3], felder[1])):
        L = float(np.linalg.norm(q - p))
        u, a = (q - p) / L, None
        a = np.cross(UP, u)
        n.rohr(stahl, [p + UP * 0.92, q + UP * 0.92], 0.022, 5, enden=False)
        for i in range(k + 1):
            c = p + (q - p) * i / k
            n.quader(stahl, c + UP * 0.40, (0.05, 1.04, 0.05), u)
        for i in range(k):
            c = p + (q - p) * (i + 0.5) / k
            n.quader(platte, c + UP * 0.44, (L / k - 0.12, 0.76, 0.03), u)
        del a
    if seil and s == 0:
        for x in (x0 + 0.03, x1 - 0.03):
            n.rohr(stahl, [R.p(x, y + 0.92, -t + 0.03), R.p(x, y + seil, -0.03)], 0.008, 3, enden=False)


def fugen(h, s, f, hoehen, offen, stoff="Sockelstein"):
    """Waagerechte Putznuten zwischen den Öffnungen. offen: [(x0, x1, y0, y1)]"""
    if s:
        return
    L = math.dist(*f)
    for y in hoehen:
        x = 0.0
        for a, c in sorted((a, c) for a, c, u, o in offen if u < y < o) + [(L, L)]:
            if a - x > 0.05:
                h.feld(s, *f, ([(x, y - 0.012), (a, y - 0.012)], [(x, y + 0.012), (a, y + 0.012)]), stoff, 0.004)
            x = max(x, c)


# ---------------------------------------------------------------- Dächer
def dreiecke(P):
    """Vielecke [(x, y, z)] als Dreiecksliste im Kartenformat"""
    return [float(w) for Q in P for i in range(1, len(Q) - 1) for p in (Q[0], Q[i], Q[i + 1]) for w in p]


def dreifach(P, i):
    """Punkt mit gleichem Abstand zu den drei Kanten i-1, i, i+1 und dieser Abstand: Dort endet der Walm über der schmalen Kante i"""
    A, b = [], []
    for k in (i - 1, i, i + 1):
        p, q = np.asarray(P[k % len(P)], float), np.asarray(P[(k + 1) % len(P)], float)
        u = (q - p) / np.linalg.norm(q - p)
        m = np.array([u[1], -u[0]])
        A.append([m[0], m[1], -1.0])
        b.append(m @ p)
    x = np.linalg.solve(np.array(A), np.array(b))
    return (float(x[0]), float(x[1])), float(x[2])


def deckeldach(h, P, frei, schmal, wand, steig, deckel, ueber=0.35):
    """Schrägen mit flachem Deckel über dem Vieleck P (von außen links nach rechts). frei: Kanten mit Schräge, schmal: Kanten, deren Walm vor dem Deckel endet,
    wand: Dachhöhe über der Wandflucht, deckel: Höhe des Deckels. Setzt das Dach des Hauses und liefert den Umriss des Deckels"""
    n = len(P)
    d = (deckel - wand) / steig
    a = parallel(P, [-ueber if i in frei else 0.0 for i in range(n)])
    rest = [i for i in range(n) if i not in schmal]
    kern = [(P[i], P[(i + 1) % n]) for i in rest]
    ecken = []
    for (p, q), (r, t) in zip([kern[-1]] + kern[:-1], kern):
        A = np.array([np.subtract(q, p), np.subtract(r, t)], float).T
        ecken.append(tuple(np.asarray(p, float) + np.subtract(q, p) * np.linalg.solve(A, np.subtract(r, p))[0]))
    innen = parallel(ecken, [d if i in frei else 0.0 for i in rest])
    y = lambda t: wand + steig * t                                                     # noqa: E731
    voll, Q = lambda p, t: (p[0], y(t), p[1]), []                                              # noqa: E731
    for k, i in enumerate(rest):
        if i not in frei:
            continue
        i0, i1 = innen[k], innen[(k + 1) % len(rest)]
        F = [voll(a[i], -ueber), voll(a[(i + 1) % n], -ueber)]
        if (i + 1) % n in schmal:
            s, t = dreifach(P, (i + 1) % n)
            F.append(voll(s, t))
        F += [voll(i1, d), voll(i0, d)]
        if (i - 1) % n in schmal:
            s, t = dreifach(P, (i - 1) % n)
            F.append(voll(s, t))
        Q.append(F)
    for i in schmal:
        s, t = dreifach(P, i)
        Q.append([voll(a[i], -ueber), voll(a[(i + 1) % n], -ueber), voll(s, t)])
    h.haupt["roof"] = dreiecke(Q) + ebenes(innen, y(d))
    h.haupt["gables"], h.haupt["eave"] = [], wand - 0.35
    return innen


def ebenes(P, y):
    """Waagerechtes Vieleck, auch mit einspringenden Ecken, als Dreiecksliste"""
    from fotos22 import flach
    return flach([tuple(p) for p in P], y)


def zwerchgiebel(h, s, f, m, w, unten, traufe, first, tief, stoff, dach, loecher=(), rahmen_="Fensterweiss", ort="Fensterweiss", steig=1.0, am_dach=14.9, ueber=0.28):
    """Zwerchhaus mit Satteldach über der Front f: Mitte m, halbe Breite w. loecher: [(Öffnung, Teilung)], am_dach: Höhe des Hauptdachs über der Wandflucht"""
    n, R = h.netze[s], rahmen(h, f)
    wand(n, stoff, R, [(m - w, unten), (m + w, unten)], [(m - w, traufe), (m, first), (m + w, traufe)], [o for o, _ in loecher], st(0.42))
    for i, (o, t) in enumerate(loecher):
        if callable(t):
            t(h, s, R, o)
            continue
        if s < 2:
            leibung(n, stoff, R, o, 0.12, st(0.4, 0.0, 0.8))
        scheibe(n, R, o, s, rahmen_, (i, m, unten), t, tief=0.12 if s < 2 else -0.004)
    a = (first - traufe) / w
    for vz in (-1, 1):
        aus, x1, y1 = R.u * vz, m + vz * (w + ueber), traufe - a * ueber
        t1 = max(0.02, (traufe - am_dach) / steig)
        flaeche(n, stoff, [R.p(m + vz * w, am_dach - 0.3, 0.0), R.p(m + vz * w, traufe, 0.0), R.p(m + vz * w, traufe, t1), R.p(m + vz * w, am_dach - 0.3, 0.02)], st(0.4), aus)
        flaeche(n, dach, [R.p(x1, y1 + 0.08, -ueber), R.p(m, first + 0.08, -ueber), R.p(m, first + 0.08, tief), R.p(x1, y1 + 0.08, tief)], st(0.4, 1.0), UP)
        if s < 2:
            flaeche(n, ort, [R.p(x1, y1 - 0.12, -ueber), R.p(m, first - 0.12, -ueber), R.p(m, first + 0.08, -ueber), R.p(x1, y1 + 0.08, -ueber)], st(0.45, 0.0), R.a)
            flaeche(n, ort, [R.p(x1, y1 - 0.12, -ueber), R.p(m, first - 0.12, -ueber), R.p(m, first - 0.12, 0.02), R.p(x1, y1 - 0.12, 0.02)], st(0.35, 0.0), -UP)
            flaeche(n, ort, [R.p(x1, y1 - 0.12, -ueber), R.p(x1, y1 + 0.08, -ueber), R.p(x1, y1 + 0.08, tief), R.p(x1, y1 - 0.12, tief)], st(0.4, 0.0), aus)
            flaeche(n, ort, [R.p(x1, y1 - 0.12, -ueber), R.p(m + vz * w, y1 - 0.12, -ueber), R.p(m + vz * w, y1 - 0.12, t1), R.p(x1, y1 - 0.12, t1)], st(0.35, 0.0), -UP)


def stabbalkon(h, s, f, x0, x1, y, t, g="Gittergrau", platte="Putzgrau", hoch=0.98):
    """Balkonplatte mit Stabgeländer"""
    kiste(h.netze[s], platte, rahmen(h, f), x0, x1, y - 0.18, y, -t, 0.0)
    u = np.subtract(f[1], f[0]) / math.dist(*f)
    p = lambda x, d: tuple(np.asarray(f[0]) + u * x + np.array([-u[1], u[0]]) * d)             # noqa: E731
    gelaender(h, s, [p(x0 + 0.05, 0.0), p(x0 + 0.05, t - 0.05), p(x1 - 0.05, t - 0.05), p(x1 - 0.05, 0.0)], y, hoch=hoch, g=g)


def dachterrasse(h, s, f, x0, x1, t0, t1, boden_, am_dach, steig, dach, wand_="Putzweiss", ueber=0.35, tuer=1.8):
    """Dacheinschnitt hinter der Front f von t0 bis t1 Metern Tiefe, davor bleibt ein Streifen Dach. Der Aufrufer spart das Dach mit dachloch=[(f, x0, x1, t1)] aus"""
    n, R, y = h.netze[s], rahmen(h, f), lambda t: am_dach + steig * t
    flaeche(n, dach, [R.p(x0, y(-ueber), -ueber), R.p(x1, y(-ueber), -ueber), R.p(x1, y(t0), t0), R.p(x0, y(t0), t0)], st(0.4, 1.0), UP)
    flaeche(n, "Dachbahn", [R.p(x0, boden_, t0), R.p(x1, boden_, t0), R.p(x1, boden_, t1), R.p(x0, boden_, t1)], st(0.35), UP)
    flaeche(n, wand_, [R.p(x0, boden_, t0), R.p(x1, boden_, t0), R.p(x1, y(t0), t0), R.p(x0, y(t0), t0)], st(0.35), -R.a)
    for x, vz in ((x0, 1), (x1, -1)):
        flaeche(n, wand_, [R.p(x, boden_, t0), R.p(x, boden_, t1), R.p(x, y(t1), t1), R.p(x, y(t0), t0)], st(0.35), R.u * vz)
    hinten = R0(R, t1)
    o = oeffnung((x0 + x1) / 2, tuer, boden_ + 0.05, min(boden_ + 2.15, y(t1) - 0.15))
    wand(n, wand_, hinten, [(x0, boden_), (x1, boden_)], [(x0, y(t1)), (x1, y(t1))], [o], st(0.35))
    scheibe(n, hinten, o, s, "Fensterweiss", (x0, t0, x1), "zwei", tief=0.04 if s < 2 else -0.004)
    if s < 2:
        u = np.subtract(f[1], f[0]) / math.dist(*f)
        p = lambda x: tuple(np.asarray(f[0]) + u * x + np.array([u[1], -u[0]]) * (t0 - 0.05))        # noqa: E731
        gelaender(h, s, [p(x0), p(x1)], y(t0), hoch=0.75)


def bogengiebel(h, s, f, x0, x1, unten, kaempfer, scheitel, stoff, loecher=(), am_dach=14.0, steig=0.8, ueber=0.22, blech="Blechgrau", rahmen_="Fensterweiss"):
    """Segmentgiebel über der Front f mit gewölbtem Blechdach, das in die Dachschräge läuft"""
    n, R, k = h.netze[s], rahmen(h, f), (16, 10, 5)[s]
    m, w, stich = (x0 + x1) / 2, (x1 - x0) / 2, scheitel - kaempfer
    r = (w * w + stich * stich) / (2 * stich)
    kurve = lambda b, d: [(m + b * (2 * i / k - 1), scheitel - r + math.sqrt(r * r - (w * (2 * i / k - 1)) ** 2) + d) for i in range(k + 1)]              # noqa: E731
    wand(n, stoff, R, [(x0, unten), (x1, unten)], kurve(w, 0.0), [o for o, _ in loecher], st(0.42))
    for i, (o, t) in enumerate(loecher):
        if s < 2:
            leibung(n, stoff, R, o, 0.12, st(0.4, 0.0, 0.8))
        scheibe(n, R, o, s, rahmen_, (i, m, unten), t, tief=0.12 if s < 2 else -0.004)
    K = kurve(w + 0.12, 0.10)
    innen_ = lambda y: max(0.05, (y - am_dach) / steig + 0.1)                                          # noqa: E731
    for (xa, ya), (xb, yb) in zip(K, K[1:]):
        lot = UP + R.u * ((xa + xb) / 2 - m) / r
        flaeche(n, blech, [R.p(xa, ya, -ueber), R.p(xb, yb, -ueber), R.p(xb, yb, innen_(yb)), R.p(xa, ya, innen_(ya))], st(0.45, 0.0), lot)
        if s < 2:
            flaeche(n, "Fensterweiss", [R.p(xa, ya - 0.26, -ueber), R.p(xb, yb - 0.26, -ueber), R.p(xb, yb, -ueber), R.p(xa, ya, -ueber)], st(0.45, 0.0), R.a)
            flaeche(n, "Fensterweiss", [R.p(xa, ya - 0.26, -ueber), R.p(xb, yb - 0.26, -ueber), R.p(xb, yb - 0.26, 0.0), R.p(xa, ya - 0.26, 0.0)], st(0.35, 0.0), -UP)
    for (x, y), vz in ((K[0], -1), (K[-1], 1)):       # Wange zwischen Bogenfuß und Dach
        flaeche(n, stoff, [R.p(m + vz * w, am_dach - 0.3, 0.0), R.p(m + vz * w, y, 0.0), R.p(m + vz * w, y, innen_(y))], st(0.4), R.u * vz)
