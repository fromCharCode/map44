"""Klinkerbauten der Wernerstraße nach Fotos (Wikimedia Commons, nur angesehen). Aufruf über haeuser.py.

Fronten entzerrt, Höhenmaßstab aus Straßentraufe und First nach LoD2 und DOM1. Schmierereien, Schilder und Schriften weggelassen.
"""
import math

import numpy as np

from bau import dreh
from ecken import OHNE_EG, UP, laden, rahmenfeld, schornstein, winkel
from fotos22 import freitreppe, kellerfenster, versetzt
from geschaeft import aufbau
from haus import e, eck, fenster, flaeche, kiste, leibung, oeffnung, rahmen, spann, st, wand
from kessel import innen
from nachbarn import fallrohre

# Umriss des glockenförmigen Bogens über den gekuppelten Rundbogenfenstern, halbe Breite 1,70 m, Höhe über den Fensterscheiteln
GLOCKE = [(-1.70, -0.42), (-1.68, -0.10), (-1.40, 0.10), (-1.12, 0.22), (-0.92, 0.55), (-0.66, 0.95), (-0.34, 1.20), (0.0, 1.28)]
# Schweifgiebel über den Eckrisaliten, Höhe über den Schultern
SCHWEIF = [(-2.24, 0.0), (-2.24, 0.12), (-1.95, 0.48), (-1.66, 1.05), (-1.62, 1.45), (-1.30, 1.55), (-1.20, 2.00), (-0.98, 2.35), (-0.74, 2.55), (-0.70, 2.92), (-0.45, 3.02), (-0.25, 3.32), (-0.21, 3.62)]


def spiegel(k, xm):
    return [(xm + a, b) for a, b in k] + [(xm - a, b) for a, b in k[::-1] if a < -1e-6]


def ohren(h, s, f, xs, reihen, b=0.84, vor_=0.05):
    """Sandsteinplatten über und Ohren neben den Fenstern, reihen [(Fuß, Sturz)]"""
    if s < 2:
        q = []
        for x in xs:
            for y0, y1 in reihen:
                q += [(x - b / 2 - 0.20, x + b / 2 + 0.20, y1 + 0.02, y1 + 0.36)]
                q += [(x + vz * (b / 2 + 0.20) - 0.09, x + vz * (b / 2 + 0.20) + 0.09, y, y + 0.32) for vz in (-1, 1) for y in ((y0 - 0.02, y1 - 0.30) if s == 0 else (y0 - 0.02,))]
        h.pilaster(s, *f, q, vor_=vor_)


def glockenfeld(h, s, f, m, y, b=0.82, ab=0.62, tuer=False):
    """Sandsteinfeld über zwei Geschosse mit zwei Fensterpaaren, oben von einem Glockenbogen geschlossen. y: Fußboden des ersten Obergeschosses"""
    n, R = h.netze[s], rahmen(h, f)
    if s == 2:
        return
    y1, scheitel = y + 3.20, y + 6.27
    lo = [eck(m + vz * ab - b / 2, m + vz * ab + b / 2, y + (0.02 if tuer else 0.80), y + 2.75) for vz in (-1, 1)] + [oeffnung(m + vz * ab, b, y + 4.38, scheitel, "rund") for vz in (-1, 1)]
    oben = [(m + a, scheitel + k) for a, k in spiegel(GLOCKE, 0.0)]
    wand(n, "Sandstein", R, [(m - 1.40, y + 0.05), (m + 1.40, y + 0.05)], [(m - 1.40, y1), (m + 1.40, y1)], lo[:2], st(0.45, 0.0), -0.06)
    wand(n, "Sandstein", R, [(m - 1.40, y1), (m + 1.40, y1)], [(m - 1.40, scheitel + 0.10), *[p for p in oben if abs(p[0] - m) < 1.39], (m + 1.40, scheitel + 0.10)], lo[2:], st(0.45, 0.0), -0.06)
    h.pilaster(s, *f, [(m - 1.46, m + 1.46, y1 + 0.02, y1 + 0.16)] + [(m + vz * ab - 0.36, m + vz * ab + 0.36, y1 + 0.32, y + 4.20) for vz in (-1, 1)] + [(m + vz * 1.62 - 0.13, m + vz * 1.62 + 0.13, scheitel - 0.95, scheitel - 0.10) for vz in (-1, 1)], vor_=0.12)
    n.rohr("Sandstein", [R.p(a, k, -0.10) for a, k in oben], 0.085, 6 if s == 0 else 4, enden=False)
    if s == 0:
        n.rohr("Sandstein", [R.p(m + a * 0.80, scheitel + (k - 0.1) * 0.78, -0.08) for a, k in spiegel(GLOCKE[2:], 0.0)], 0.05, 5, enden=False)
        for a, k, r in ((0.0, 0.50, 0.17), (-0.27, 0.32, 0.12), (0.27, 0.32, 0.12)):          # Rankenwerk im Bogenfeld, vereinfacht
            w = [2 * math.pi * i / 8 for i in range(9)]
            n.rohr("Sandstein", [R.p(m + a + r * math.cos(t), scheitel + k + r * math.sin(t), -0.075) for t in w], 0.035, 4, enden=False)


def schultergiebel(h, s, f, m, y, K, rahmen_):
    """Schweifgiebel mit Steinlisenen, dahinter ein kleines Schieferdach zum Pavillon"""
    k = spiegel(SCHWEIF, m)
    h.giebel(s, *f, k, K, y=y, first=None, kante=0.13, rahmen=rahmen_, unter=0.0)
    n, R = h.netze[s], rahmen(h, f)
    for vz in (-1, 1):
        flaeche(n, "Schiefer", [R.p(m + vz * 1.6, y + 0.4, 0.3), R.p(m, y + 2.5, 0.3), R.p(m, y + 2.5, 2.6), R.p(m + vz * 1.6, y + 0.4, 2.6)], st(0.4, 1.0), UP + R.u * vz)
    if s < 2:
        h.pilaster(s, *f, [(m - 1.70, m + 1.70, y + 1.42, y + 1.54), (m - 0.80, m + 0.80, y + 2.82, y + 2.94)] + [(m + vz * a - 0.07, m + vz * a + 0.07, y + u, y + o) for vz in (-1, 1) for a, u, o in ((1.52, 0.35, 1.42), (0.62, 1.75, 2.82))]
                   + [(m + vz * 2.16 - 0.08, m + vz * 2.16 + 0.08, y - 1.55, y + 0.05) for vz in (-1, 1)], vor_=0.09)


def werner_front(T, dy, rahmen_, EG):
    """Gemeinsame Gliederung der Häuser 19 und 21, dy: Unterschied der Hausfüße"""
    K = "KlinkerHonig"
    return dict(sockel=1.05 + dy, sockelstoff="Quaderstein", stein="Sandstein", rahmen=rahmen_, tuer="Holzrot", b=0.84, oben=T, teilung="T", baender=[(4.72 + dy, 0.33, 0.20), (12.80 + dy, 0.15, 0.05), (T - 0.72, 0.16, 0.06)], reihen=[
        dict(y=1.05 + dy, stoff=EG, br=1.0, fh=2.08, form="segment", gw=0.15), dict(y=5.05 + dy, stoff=K, br=0.80, fh=1.95, gw=0.15), dict(y=8.65 + dy, stoff=K, br=0.80, fh=1.85, gw=0.15), dict(y=12.30 + dy, stoff=K, br=0.70, fh=1.65, gw=0.15)])


def risalit(T, dy, rahmen_, EG, m, tuer, attika=None):
    """Achsen und Reihen eines Eckrisalits mit gekuppelten Fenstern um m"""
    A = werner_front(T, dy, rahmen_, EG)
    paar = {0: dict(art="-"), 1: dict(art="e", b=0.82, br=0.02 if tuer else 0.80, fh=2.73 if tuer else 1.95, gewaende=None, rahmen="Fensterweiss" if rahmen_ == "Fensterrot" else rahmen_), 2: dict(b=0.82, br=0.78, fh=1.89, form="rund", gewaende=None), 3: dict(b=0.82)}
    ax = [e(m + vz * 0.62, je={**paar, 4: dict(x=m + vz * 0.33, b=0.38)}) for vz in (-1, 1)]
    if attika:
        A["reihen"] = [*A["reihen"], dict(y=15.45 + dy, stoff="KlinkerHonig", br=0.50, fh=1.05, gw=0.12)]
        A["baender"] = A["baender"][:2]
    return {**A, "oben": attika or T, "achsen": ax}


def balkon_(h, s, f, m, y, b=3.20, t=0.90, g="Gusseisen"):
    """Sandsteinplatte auf Konsolen mit schmiedeeisernem Gitter"""
    n, R = h.netze[s], rahmen(h, f)
    kiste(n, "Sandstein", R, m - b / 2, m + b / 2, y - 0.20, y, -t, 0.0)
    z = [R.p(m - b / 2 + 0.05, y, 0.0), R.p(m - b / 2 + 0.05, y, -t + 0.05), R.p(m + b / 2 - 0.05, y, -t + 0.05), R.p(m + b / 2 - 0.05, y, 0.0)]
    if s == 2:
        flaeche(n, "Gitterfern", [z[1], z[2], z[2] + UP * 0.95, z[1] + UP * 0.95], st(0.5, 0.0), R.a)
        return
    for vz in (-1, 1):
        for i, (tt, hh) in enumerate(((0.75, 0.22), (0.50, 0.42), (0.26, 0.62))):
            kiste(n, "Sandstein", R, m + vz * (b / 2 - 0.42) - 0.15, m + vz * (b / 2 - 0.42) + 0.15, y - 0.20 - hh, y - 0.20, -tt, 0.0)
    for p, q in zip(z, z[1:]):
        for dy, r in ((0.10, 0.018), (0.95, 0.026)):
            n.rohr(g, [p + UP * dy, q + UP * dy], r, 4, enden=False)
        k = max(1, int(np.linalg.norm(q - p) / (0.14 if s == 0 else 0.40)))
        for i in range(k + 1):
            a = p + (q - p) * i / k
            n.rohr(g, [a + UP * 0.10, a + UP * 0.95], 0.010 if s == 0 else 0.016, 3, enden=False)


def werner21(h):
    """Wernerstraße 21, Eckhaus mit zwei Schweifgiebeln, Pavillondach mit zwei Spitzen und rotem Portal in der Schräge. Fotos Wernerstr19-21-DD.jpg (Commons, um 2010) und Wernerstraße 21 (Commons, 12.06.2022).
    Rote Rahmen, Erdgeschoss links weiß gestrichen wie 2022. Das DOM1 zeigt das Haus mit abgenommenem Dach (2025 eingerüstet), Dach deshalb nach den Fotos und dem First des LoD2.
    ANNAHME: Hofseite, Zahl der Schornsteine"""
    T, Z, K, FR = 16.25, 17.10, "KlinkerHonig", "Fensterrot"
    N, B1 = [(-1945.11, 468.60), (-1951.93, 472.83)], [(-1952.07, 472.63), (-1955.89, 474.99)]
    C, B2, V = [(-1955.74, 475.20), (-1957.29, 479.60)], [(-1957.52, 479.67), (-1956.04, 483.93)], [(-1955.80, 483.84), (-1952.92, 492.60)]
    LN, L1, LC, L2, LV = (math.dist(*f) for f in (N, B1, C, B2, V))
    m1, m2, mc = L1 / 2, L2 / 2, LC / 2
    xn, xv = (1.62, 4.05, 6.42), (1.40, 3.42, 5.45, 7.42)
    ob = {1: dict(rahmen="Fensterweiss")}
    h.front(*N, {**werner_front(T, 0.0, FR, "PutzHell"), "achsen": [e(x, je={**ob, 0: dict(art="tuer", b=0.86, ab=0.90, bis=3.85, form="segment") if i == 2 else dict(rahmen="Fensterweiss")}) for i, x in enumerate(xn)]})
    r1, r2, rc = risalit(T, 0.0, FR, "PutzHell", m1, True, Z), risalit(T, 0.0, FR, "Quaderstein", m2, True, Z), risalit(T, 0.0, FR, "Quaderstein", mc, False)
    h.front(*B1, {**r1, "achsen": r1["achsen"] + [laden(m1, 1.95, 3.42, 1.15)]})
    h.front(*B2, {**r2, "achsen": r2["achsen"] + [laden(m2, 1.70, 3.42, 0.95)]})
    ac = [e(mc + vz * 0.92, je={0: dict(art="-"), 1: dict(rahmen="Fensterweiss", gewaende=None, b=0.88), 2: dict(form="rund", gewaende=None, b=0.88, br=0.78, fh=1.89), 3: dict(b=0.84)}) for vz in (-1, 1)]
    h.front(*C, {**rc, "oben": 17.25, "baender": rc["baender"][:2], "achsen": ac + [e(mc, je={0: dict(art="tuer", b=1.50, ab=0.05, bis=3.72, form="korb"), 1: dict(art="-"), 2: dict(art="-"), 3: dict(art="-")})]})
    h.front(*V, {**werner_front(T, 0.0, FR, "Quaderstein"), "achsen": [e(x, je={**ob, 0: dict(art="tuer", b=0.95, ab=0.25, bis=3.75, form="segment") if i == 0 else {}}) for i, x in enumerate(xv)]})
    for f, y in (([N[1], B1[0]], T), ([B1[1], C[0]], 17.25), ([C[1], B2[0]], 17.25), ([B2[1], V[0]], T)):
        h.front(*f, {**werner_front(T, 0.0, FR, "Quaderstein"), "oben": y, "achsen": [], "steilbis": False})
    # Hauptdach: zwei Flügel mit durchlaufendem First
    R0, KN, R1, E0, E1, E2 = (-1941.90, 473.90, 21.9), (-1950.95, 479.15, 21.7), (-1947.20, 490.78, 21.7), (-1938.82, 479.02, 16.5), (-1942.20, 482.30, 16.5), (-1941.10, 488.84, 16.5)
    g = lambda p, y=T: (*p, y)                                        # noqa: E731
    dach = [[g(N[0]), g(B1[0]), KN, R0], [g(B1[0]), g(B2[1]), KN], [g(B2[1]), g(V[1]), R1, KN], [R0, KN, E1], [R0, E1, E0], [KN, R1, E2], [KN, E2, E1]]
    h.haupt["roof"] = [w for P in dach for i in range(1, len(P) - 1) for x, z, y in (P[0], P[i], P[i + 1]) for w in (x, y, z)]
    h.haupt["gables"] = [w for (nx, nz), a, b, c in (((0.303, 0.953), g(V[1]), R1, E2), ((0.856, -0.517), g(N[0]), R0, E0)) for w in (nx, nz, a[0], a[2], a[1], b[0], b[2], b[1], c[0], c[2], c[1])]
    h.haupt["eave"] = 16.5

    def oben(h, s):
        n = h.netze[s]
        for z in (N, V):
            h.traufgesims(s, z, T)
        h.traufgesims(s, C, 17.25, rinne=False, vor_=0.32)
        for f, m in ((B1, m1), (B2, m2)):
            glockenfeld(h, s, f, m, 5.05, tuer=True)
            balkon_(h, s, f, m, 5.06)
            schultergiebel(h, s, f, m, Z, K, FR)
        for f, x, vz in ((B1, 0.0, -1), (B2, L2, 1)):          # Seiten der Risalite über der Traufe
            R = rahmen(h, f)
            flaeche(n, K, [R.p(x, T - 0.3, 0.0), R.p(x, T - 0.3, 1.6), R.p(x, Z + 0.1, 1.6), R.p(x, Z + 0.1, 0.0)], st(0.42), R.u * vz)
        glockenfeld(h, s, C, mc, 5.05, b=0.88, ab=0.92)
        ohren(h, s, N, xn, ((5.85, 7.80), (9.45, 11.30), (13.0, 14.65)))
        ohren(h, s, V, xv, ((5.85, 7.80), (9.45, 11.30), (13.0, 14.65)))
        for f, m, ab in ((B1, m1, 0.62), (B2, m2, 0.62), (C, mc, 0.92)):
            ohren(h, s, f, (m - ab, m + ab), ((13.0, 14.65),), 0.82)
            if s < 2 and f is not C:              # Maßwerk über dem Giebelfensterpaar
                h.pilaster(s, *f, [(m - 0.68, m + 0.68, 17.02, 17.30), (m - 0.40, m + 0.40, 17.30, 17.46)], vor_=0.08)
        if s < 2:                                 # Sandsteinrahmen des Portals und Rankenfeld darüber
            h.pilaster(s, *C, [(mc - 1.05, mc - 0.80, 0.0, 3.3), (mc + 0.80, mc + 1.05, 0.0, 3.3), (mc - 0.95, mc + 0.95, 3.95, 4.55)] + [(x, x + 0.12, 15.95, 17.0) for x in (0.02, LC - 0.14)], vor_=0.08)
            h.pilaster(s, *C, [(0.0, LC, 15.72, 16.02)], vor_=0.14)
        # Pavillondach über der Ecke: steile Schieferflächen, First zwischen zwei Spitzen
        A2, D2 = innen(B1, 0.0, 2.6), innen(B2, L2, 2.6)
        P = [np.array([*h.lokal(q)]) for q in (B1[0], B1[1], C[1], B2[1], D2, A2)]
        F = [np.array([*h.lokal(innen(C, x, 2.1))]) for x in (0.35, LC - 0.35)]
        p3 = lambda q, y: np.array([q[0], y, q[1]])                    # noqa: E731
        mitte = sum(P) / 6
        y0, yf = 17.30, 21.85
        for q in ([(P[1], y0), (P[2], y0), (F[1], yf), (F[0], yf)], [(P[0], 17.0), (P[1], y0), (F[0], yf)], [(P[2], y0), (P[3], 17.0), (F[1], yf)], [(P[0], 17.0), (F[0], yf), (P[5], 17.0)], [(P[3], 17.0), (P[4], 17.0), (F[1], yf)], [(P[4], 17.0), (P[5], 17.0), (F[0], yf), (F[1], yf)]):
            c = sum(w[0] for w in q) / len(q) - mitte
            flaeche(n, "Schiefer", [p3(*w) for w in q], st(0.42, 1.0), np.array([c[0], 0.8, c[1]]))
        for x in (0.35, LC - 0.35):
            h.helm(s, innen(C, x, 2.0), 19.6, [(1.05, 0.0), (0.62, 1.6), (0.30, 2.9), (0.04, 4.0)], seiten=4, drehung=winkel(C), grat=False, spitze=0.4)
        k = [(-1.35, 0.0), (-1.20, 0.35), (-0.98, 0.85), (-0.94, 1.25), (-0.72, 1.32), (-0.60, 1.70), (-0.34, 1.86), (-0.30, 2.30)]
        h.giebel(s, *C, spiegel(k, mc), K, y=17.30, first=None, kante=0.11, unter=0.0)
        R = rahmen(h, C)
        for vz in (-1, 1):
            flaeche(n, "Schiefer", [R.p(mc + vz * 1.0, 17.5, 0.3), R.p(mc, 18.9, 0.3), R.p(mc, 18.9, 1.1), R.p(mc + vz * 1.0, 17.5, 0.6)], st(0.4, 1.0), UP + R.u * vz)
        if s < 2:
            h.pilaster(s, *C, [(mc - 1.05, mc + 1.05, 18.50, 18.62)] + [(mc + vz * 0.85 - 0.07, mc + vz * 0.85 + 0.07, 17.35, 18.50) for vz in (-1, 1)], vor_=0.09)
        schornstein(h, s, N, 4.0, 5.5, 20.4, 22.9, 0.9, 0.55)
        kellerfenster(h, s, N, (1.62, 4.05), 0.18, 0.75, 0.42)
        kellerfenster(h, s, V, xv[1:], 0.12, 0.70, 0.42)
        freitreppe(h, s, N, xn[2], 1.5, 0.90, stufen=5, wangen=False)
        fallrohre(h, s, N, (0.05,), T)
        fallrohre(h, s, V, (LV - 0.08,), T)
    return dict(traufe=T, dach="Biberschwanz", rueckwand=K, rueckreihen=(1.05, 5.05, 8.65, 12.0), zutaten=[oben])


def werner19(h):
    """Wernerstraße 19, gelber Klinkerbau mit Risalit am linken Ende. Fotos Wernerstr19-DD.jpg (Commons, um 2010, fast frontal) und Wernerstraße 21 (Commons, 12.06.2022): heute dunkle Rahmen, gereinigter Sandstein, drei Gauben mit rotem Dach.
    ANNAHME: Seite nach Nordosten, Hofseite"""
    dy, FR, K = 0.70, "Fensterdunkel", "KlinkerHonig"
    T, Z = 16.25 + dy, 17.55
    B, N = [(-1931.24, 459.69), (-1935.73, 462.46)], [(-1935.59, 462.68), (-1945.11, 468.60)]
    LB, LN = math.dist(*B), math.dist(*N)
    m, xs = LB / 2, (1.22, 3.38, 5.55, 7.68, 9.86)
    rb = risalit(T, dy, FR, "Quaderstein", m, True)
    h.front(*B, {**rb, "oben": Z, "baender": rb["baender"][:2], "achsen": rb["achsen"] + [laden(m, 2.60, 4.05, 0.50)]})
    h.front(*N, {**werner_front(T, dy, FR, "Quaderstein"), "achsen": [e(x) for x in xs]})

    def oben(h, s):
        n = h.netze[s]
        h.traufgesims(s, N, T)
        h.traufgesims(s, B, Z, vor_=0.30)
        glockenfeld(h, s, B, m, 5.05 + dy, tuer=True)
        balkon_(h, s, B, m, 5.06 + dy, 3.6)
        ohren(h, s, N, xs, [(a + dy, b + dy) for a, b in ((5.85, 7.80), (9.45, 11.30), (13.0, 14.65))])
        ohren(h, s, B, (m - 0.62, m + 0.62), ((13.0 + dy, 14.65 + dy),), 0.82)
        aufbau(h, s, B, 0.0, LB, 0.0, T - 0.3, Z, 0.42, 3.4, K, "Biberschwanz", 0.10)
        R = rahmen(h, N)
        for x in (2.40, 5.60, 8.80):              # Gauben des ausgebauten Dachs
            aufbau(h, s, N, x - 1.0, x + 1.0, 0.45, T - 0.1, 18.72, 0.30, 3.2, "Schiefer", "Biberschwanz", 0.22)
            lo = [eck(x + a - 0.34, x + a + 0.34, T + 0.32, 18.45) for a in (-0.46, 0.46)]
            wand(n, "PutzHell", R, [(x - 1.0, T - 0.1), (x + 1.0, T - 0.1)], [(x - 1.0, 18.72), (x + 1.0, 18.72)], lo, st(0.45, 0.0), 0.45)
            for o in lo:
                fenster(n, R, o, 0.53 if s < 2 else 0.445, FR, "GlasHaus", (0.5,), (), 0.055, 0.04, s, 0.4)
        kellerfenster(h, s, N, xs, 0.55, 0.78, 0.45)
        fallrohre(h, s, N, (0.06, LN - 0.06), T)
    return dict(traufe=T, dach="Biberschwanz", rueckwand=K, rueckreihen=(1.75, 5.75, 9.35, 13.0), zutaten=[oben])


def stueck(h, s, f, x0, x1, y0, y1, t, stoff, fens, rahmen_="Fensterweiss", oben=None):
    """Mauerstück in der Ebene t hinter (+) oder vor (-) der Front mit Fenstern [(x, Breite, unten, oben, Form)]; oben: Kontur statt der geraden Oberkante"""
    n, R = h.netze[s], rahmen(h, f)
    lo = [oeffnung(x, b, u, o, form) for x, b, u, o, form in fens]
    wand(n, stoff, R, [(x0, y0), (x1, y0)], oben or [(x0, y1), (x1, y1)], lo, st(0.42), t)
    for i, o in enumerate(lo):
        if s < 2:
            leibung(n, stoff, R, o, 0.16, st(0.4, 0.0, 0.8), t)
        fenster(n, R, o, t + (0.16 if s < 2 else -0.004), rahmen_, "GlasHaus", (0.5,), (spann(o)[2] + (spann(o)[3] - spann(o)[2]) * 0.7,), 0.055, 0.04, s, 0.2 + 0.13 * i % 0.7)


def rauhsturz(h, s, f, fens, stein="Sandstein", vor_=0.05, bank=True):
    """Grob behauene Stürze und Sohlbänke ohne seitliche Gewände: fens [(x, Breite, unten, oben)]"""
    if s < 2:
        q = [(x - b / 2 - 0.22, x + b / 2 + 0.22, o, o + 0.30) for x, b, u, o in fens]
        h.pilaster(s, *f, q + [(x - b / 2 - 0.10, x + b / 2 + 0.10, u - 0.20, u) for x, b, u, o in fens] * bank, stein, vor_)


def steinerker(h, s, f, x0, x1, y0, y1, vor_, fens, kopf, stoff="Sandstein", felder=None, fuss=0.95):
    """Kastenerker aus Werkstein auf geschweifter Kehle mit Gesims und Schieferstreifen: y0 bis y1 der Körper, kopf: Höhe des Schieferanschlusses an der Wand"""
    n, R = h.netze[s], rahmen(h, f)
    stueck(h, s, f, x0, x1, y0, y1, -vor_, stoff, fens)
    k = 5 if s == 0 else 2
    kehle = [(-vor_ * (1 - (i / k) ** 1.6), y0 - fuss * (i / k) ** 0.8) for i in range(k + 1)]
    for (ta, ya), (tb, yb) in zip(kehle, kehle[1:]):
        flaeche(n, "Sandstein", [R.p(x0, ya, ta), R.p(x1, ya, ta), R.p(x1, yb, tb), R.p(x0, yb, tb)], st(0.45, 0.0, 0.85), R.a - UP)
    for x, vz in ((x0, -1), (x1, 1)):
        flaeche(n, stoff, [R.p(x, y0, 0.0), R.p(x, y0, -vor_), R.p(x, y1, -vor_), R.p(x, y1, 0.0)], st(0.42), R.u * vz)
        flaeche(n, "Sandstein", [R.p(x, y0, 0.0)] + [R.p(x, y, a) for a, y in kehle], st(0.42, 0.0, 0.85), R.u * vz)
        flaeche(n, "Schiefer", [R.p(x + vz * 0.16, y1 + 0.12, 0.0), R.p(x + vz * 0.16, y1 + 0.12, -vor_ - 0.16), R.p(x - vz * 0.12, kopf, 0.0)], st(0.42, 1.0), R.u * vz + UP)
    kiste(n, "Sandstein", R, x0 - 0.12, x1 + 0.12, y1 - 0.14, y1 + 0.10, -vor_ - 0.12, 0.0)
    flaeche(n, "Schiefer", [R.p(x0 - 0.16, y1 + 0.12, -vor_ - 0.16), R.p(x1 + 0.16, y1 + 0.12, -vor_ - 0.16), R.p(x1 + 0.12 - 0.24, kopf, 0.0), R.p(x0 + 0.12, kopf, 0.0)], st(0.42, 1.0), R.a + UP)


def schieferstreifen(h, s, f, x0, x1, y0, y1, vor_, hinten):
    """Schmales Schieferdach über einem flachen Vorsprung: Traufe y0 in der Tiefe -vor_, Anschluss y1 in der Tiefe hinten"""
    n, R = h.netze[s], rahmen(h, f)
    flaeche(n, "Schiefer", [R.p(x0, y0, -vor_), R.p(x1, y0, -vor_), R.p(x1, y1, hinten), R.p(x0, y1, hinten)], st(0.42, 1.0), R.a + UP)
    for x, vz in ((x0, -1), (x1, 1)):
        flaeche(n, "Schiefer", [R.p(x, y0 - 0.05, -vor_), R.p(x, y1, hinten), R.p(x, y0 - 0.05, hinten)], st(0.42, 1.0), R.u * vz)


def schnittpunkt(f, g):
    """Schnittpunkt der Geraden durch zwei Fronten"""
    u, w = np.subtract(f[1], f[0]), np.subtract(g[1], g[0])
    a = np.linalg.solve(np.array([[u[0], -w[0]], [u[1], -w[1]]]), np.subtract(g[0], f[0]))
    return tuple(np.asarray(f[0], float) + u * a[0])


def werner16(h):
    """Wernerstraße 16 bis 20, Häusergruppe aus rotem Klinker mit zwei Eckpavillons, Mittelgiebel zwischen Rundpfeilern und Werksteinerkern. Foto Wernerstr16-20-DD.jpg (Commons, um 2010): Straßenfront und Westseite, entzerrt.
    Dach, Pavillons, Seitengiebel und Dachhäuser nach DOM1, Schornsteine und Dachfenster nach dem Orthophoto 2025. Bretter vor den Ladenöffnungen, Schriften und Antennen weggelassen, Köpfe an der Schräge nur als Steinblock.
    ANNAHME: Läden heute verglast, Eingang in der Mitte (hinter der Litfaßsäule), Ostseite spiegelbildlich nach der Westseite, Hofseite"""
    T, Z, K, W, P = 15.7, 17.3, "KlinkerZiegel", "Werkstein", "PutzHell"
    W1, W2, W3 = [(-1914.49, 407.97), (-1913.09, 415.15)], [(-1913.33, 415.19), (-1912.41, 419.92)], [(-1912.10, 419.86), (-1911.31, 423.85)]
    CH = [(-1911.31, 423.85), (-1909.94, 424.75)]
    S1, S2, S3 = [(-1909.94, 424.75), (-1906.52, 424.09)], [(-1906.47, 424.33), (-1903.22, 423.70)], [(-1903.25, 423.46), (-1898.15, 422.48)]
    S4, S5, S6 = [(-1898.15, 422.48), (-1894.84, 422.04)], [(-1894.79, 422.29), (-1887.77, 421.40)], [(-1887.79, 421.16), (-1884.48, 420.75)]
    S7, S8 = [(-1884.48, 420.75), (-1876.18, 420.02)], [(-1876.15, 420.30), (-1870.82, 419.86)]
    E1, E2, E3 = [(-1870.82, 419.86), (-1871.32, 414.54)], [(-1871.65, 414.55), (-1872.30, 407.16)], [(-1871.98, 407.12), (-1872.40, 402.29)]
    L = {k: math.dist(*f) for k, f in dict(W1=W1, W2=W2, W3=W3, CH=CH, S1=S1, S2=S2, S3=S3, S4=S4, S5=S5, S6=S6, S7=S7, S8=S8, E1=E1, E2=E2, E3=E3).items()}
    r3 = dict(y=12.5, stoff=K, br=0.25, fh=1.70)
    reihen = [dict(y=0.9, stoff=W, br=1.05, fh=1.90), dict(y=5.35, stoff=K, br=0.12, fh=1.98), dict(y=8.9, stoff=K, br=0.20, fh=1.90), r3]
    reihen = [{**r, "gewaende": None} for r in reihen]
    A = dict(sockel=0.95, sockelstoff="Quaderstein", stein="Sandstein", tuer="Holzdunkel", b=0.86, oben=T, teilung="T", steilbis=False, reihen=reihen, baender=[(5.0, 0.35, 0.14), (12.47, 0.20, 0.03), (14.20, 0.24, 0.03), (15.06, 0.26, 0.05)])
    vorn = {**A, "oben": 12.46, "baender": []}                         # flache Vorsprünge bis unter das dritte Obergeschoss
    vorn_k = {**vorn, "reihen": [reihen[0], {**reihen[1], "y": 4.25, "br": 1.22}, reihen[2]]}
    kopf = {**A, "oben": Z, "reihen": [*reihen, dict(y=15.3, stoff=P, br=0.28, fh=1.15, gewaende=None)]}
    nur = lambda g: {i: dict(art="-") for i in range(5) if i not in g}      # noqa: E731
    och, dritte, unten = nur((1, 2)), nur((3,)), nur((0,))
    paar = lambda x, b=0.52: [e(x + vz * 0.38, b=b, je=dritte) for vz in (-1, 1)]           # noqa: E731
    # Westseite
    h.front(*W1, {**A, "achsen": [e(2.45 + vz * 0.40, b=0.60) for vz in (-1, 1)] + [e(6.15, b=0.74, je={0: dict(art="tuer", b=0.95, ab=0.25, bis=3.6)})]})
    h.front(*W2, {**vorn_k, "achsen": [e(L["W2"] / 2 + vz * 0.46, b=0.66, je=och) for vz in (-1, 1)] + [e(1.55, b=0.72, je=unten), e(3.35, je={**unten, 0: dict(art="tuer", b=0.9, ab=0.25, bis=3.7)})]})
    h.front(*W3, {**kopf, "achsen": [e(2.05, b=0.86, je=nur((1, 2, 3))), laden(2.0, 1.25, 3.8, 0.7), e(2.05, b=0.66, je=nur((4,)))]})
    h.front(*CH, {**A, "oben": 12.5, "baender": A["baender"][:1], "achsen": [laden(L["CH"] / 2, 0.98, 3.55, 0.25, art="tuer")]})
    # Straßenfront
    h.front(*S1, {**kopf, "achsen": [e(1.70, je=och), e(0.68, b=0.68, je=dritte), e(2.35, b=0.68, je=dritte), laden(2.30, 1.95, 3.85, 0.55)]})
    m2 = L["S2"] / 2
    h.front(*S2, {**vorn_k, "achsen": [e(m2, b=0.80, je=nur((0, 1)))]})
    h.front(*S3, {**A, "achsen": [e(1.25, b=0.60, je=nur((0, 1, 2))), e(3.45, b=0.92, je=nur((0, 1, 2))), e(1.0, b=0.62, je=dritte)] + paar(3.2)})
    h.front(*S4, {**A, "achsen": [e(1.45, b=0.92, je=nur((0, 1, 2)))] + paar(1.35)})
    m5 = L["S5"] / 2
    h.front(*S5, {**vorn, "achsen": [e(m5 + a, b=0.62, je=och) for a in (-1.95, 0.0, 1.95)] + [e(m5 + a, b=0.58, je=unten) for a in (-1.95, 1.95)] + [laden(m5, 1.35, 3.95, -0.05, art="tuer")]})
    h.front(*S6, {**A, "achsen": [e(1.75, b=0.92, je=nur((0, 1, 2)))] + paar(1.75)})
    h.front(*S7, {**A, "achsen": [e(1.50, b=0.92, je=nur((0, 1, 2))), e(3.85, b=0.60), e(6.20, b=0.90, je=nur((0, 1, 2)))] + paar(1.45) + paar(6.25)})
    m8 = L["S8"] / 2
    h.front(*S8, {**vorn, "oben": 15.5, "baender": [(4.95, 0.12, 0.10)], "reihen": [*reihen[:3], {**r3, "gewaende": None}], "achsen": [e(m8 - 0.20, b=0.82, je=och), laden(m8 - 0.1, 2.10, 3.45, -0.45)]})
    # Ostseite spiegelbildlich
    h.front(*E1, {**kopf, "achsen": [e(L["E1"] / 2, je=nur((0, 1, 2, 3)))]})
    h.front(*E2, {**A, "achsen": [e(2.4 + vz * 0.46, b=0.66) for vz in (-1, 1)] + [e(6.2, b=0.74)]})
    h.front(*E3, {**A, "achsen": [e(L["E3"] / 2 + vz * 0.40, b=0.60) for vz in (-1, 1)]})
    for f, y in (((W1, W2), 12.46), ((W2, W3), 12.46), ((S1, S2), 12.46), ((S2, S3), 12.46), ((S4, S5), 12.46), ((S5, S6), 12.46), ((S7, S8), 15.5), ((E1, E2), T), ((E2, E3), T)):
        h.front(f[0][1], f[1][0], {**A, "oben": y, "baender": [], "achsen": []})
    # Dach aus ebenen Flächen nach DOM1: Längstrakt mit First 21,4 m und zwei abgewalmten Seitenflügeln
    Q, C = schnittpunkt(W3, S1), S8[1]
    k1, k2, a1, d1 = S4[0], S7[0], W1[0], E3[1]
    i1, k1b, k2b, i2, a2, d2 = (-1903.51, 410.44), (-1900.18, 409.87), (-1885.90, 407.55), (-1882.33, 407.19), (-1904.33, 406.02), (-1882.71, 403.23)
    F1, F2, R1, R2, N1, N2 = (-1899.18, 416.06), (-1885.17, 414.29), (-1907.20, 417.61), (-1876.66, 413.54), (-1908.32, 412.04), (-1877.16, 407.94)
    g = lambda p, y=T: (*p, y)                                        # noqa: E731
    H = 21.35
    dach = [[g(Q), g(k1), g(F1, H), g(R1, H)], [g(k1), g(k2), g(F2, H), g(F1, H)], [g(k2), g(C), g(R2, H), g(F2, H)], [g(a1), g(Q), g(R1, H), g(N1, H)], [g(a2), g(a1), g(N1, H)], [g(i1), g(a2), g(N1, H), g(R1, H)],
            [g(i1), g(R1, H), g(F1, H), g(k1b)], [g(k1b), g(F1, H), g(F2, H), g(k2b)], [g(k2b), g(F2, H), g(R2, H), g(i2)], [g(C), g(d1), g(N2, H), g(R2, H)], [g(d1), g(d2), g(N2, H)], [g(d2), g(i2), g(R2, H), g(N2, H)]]
    for b in h.teile:
        b["roof"], b["gables"], b["eave"] = [], [], T + 0.1 + h.ref - b["ref"]
    h.haupt["roof"] = [w for V in dach for i in range(1, len(V) - 1) for x, z, y in (V[0], V[i], V[i + 1]) for w in (x, y, z)]
    S5h = [S4[1], S6[0]]
    m5h = math.dist(*S5h) / 2
    PW = [W3[0], Q, S1[1], tuple(np.add(W3[0], np.subtract(S1[1], Q)))]
    c0 = S8[0]
    PE = [c0, C, E1[1], tuple(np.add(c0, np.subtract(E1[1], C)))]

    def oben(h, s):
        n = h.netze[s]
        for z in ([S1[1], k1, S4[1]], [S6[0], k2, S7[1]], [innen(W1, 5.05, 0.0), W3[0]], [E1[1], innen(E2, L["E2"] - 0.1, 0.0)]):
            h.traufgesims(s, z, T)
        # drittes Obergeschoss über den flachen Vorsprüngen, davor Schieferstreifen
        mw = L["W2"] / 2
        stueck(h, s, W2, -0.02, L["W2"] + 0.02, 12.4, T + 0.02, 0.24, K, [(mw + vz * 0.42, 0.62, 12.75, 14.45, "gerade") for vz in (-1, 1)])
        stueck(h, s, S2, -0.02, L["S2"] + 0.02, 12.4, T + 0.02, 0.24, K, [(m2, 0.80, 12.75, 14.45, "gerade")])
        stueck(h, s, S5h, 0.0, m5h * 2, 12.4, T + 0.3, 0.0, K, [(m5h + a, 0.60, 12.75, 14.45, "gerade") for a in (-1.95, 0.0, 1.95)])
        if s < 2:
            for f, x0, x1, t, xs in ((W2, 0.0, L["W2"], 0.24, (mw - 0.42, mw + 0.42)), (S2, 0.0, L["S2"], 0.24, (m2,)), (S5h, 0.0, m5h * 2, 0.0, (m5h - 1.95, m5h, m5h + 1.95))):
                R = rahmen(h, f)
                b = [x0] + [w for x in xs for w in (x - 0.40, x + 0.40)] + [x1]
                for u, o in ((14.20, 14.44), (15.06, 15.32)):
                    if f is S5h and o > 15:
                        continue
                    for p, q in zip(b[::2], b[1::2]):
                        if q - p > 0.12 or o > 15:
                            kiste(n, "Sandstein", R, p, q, u, o, t - 0.03, t)
        schieferstreifen(h, s, W2, -0.10, L["W2"] + 0.10, 11.72, 12.45, 0.20, 0.24)
        if s < 2:
            h.pilaster(s, *W2, [(-0.06, L["W2"] + 0.06, 11.20, 11.62)], vor_=0.06)
            h.pilaster(s, *W2, [(-0.10, L["W2"] + 0.10, 11.62, 11.72)], vor_=0.16)
            for f in (W2,):
                h.pilaster(s, *f, [(0.0, L["W2"], 4.18, 4.45)], vor_=0.12)
        steinerker(h, s, S2, 0.0, L["S2"], 9.05, 11.62, 0.55, [(m2 + vz * 0.44, 0.52, 9.55, 11.15, "gerade") for vz in (-1, 1)], 12.45)
        # Stürze und Sohlbänke
        zwei, drei = lambda x, b: [(x, b, 5.47, 7.45), (x, b, 9.10, 11.0)], lambda x, b: (x, b, 12.75, 14.45)      # noqa: E731
        eg = lambda x, b: (x, b, 1.95, 3.85)                            # noqa: E731
        for f, fens in ((W1, zwei(2.45, 1.40) + [drei(2.45, 1.40), eg(2.45, 1.40)] + zwei(6.15, 0.74) + [drei(6.15, 0.74)]), (W2, zwei(mw, 1.58)[:1] + [(mw, 1.58, 9.10, 10.92)]), (W3, zwei(2.05, 0.86) + [drei(2.05, 0.86)]), (S1, zwei(1.70, 0.86) + [drei(0.68, 0.68), drei(2.35, 0.68)]),
                        (S2, [(m2, 0.80, 5.47, 7.45), eg(m2, 0.80)]), (S3, zwei(1.25, 0.60) + zwei(3.45, 0.92) + [drei(1.0, 0.62), drei(3.2, 1.28), eg(1.25, 0.60), eg(3.45, 0.92)]), (S4, zwei(1.45, 0.92) + [drei(1.35, 1.28), eg(1.45, 0.92)]),
                        (S5, [w for a in (-1.95, 0.0, 1.95) for w in zwei(m5 + a, 0.62)] + [eg(m5 - 1.95, 0.58), eg(m5 + 1.95, 0.58)]), (S5h, [drei(m5h + a, 0.60) for a in (-1.95, 0.0, 1.95)]), (S6, zwei(1.75, 0.92) + [drei(1.75, 1.28), eg(1.75, 0.92)]),
                        (S7, [w for x, b in ((1.50, 0.92), (3.85, 0.60), (6.20, 0.90)) for w in zwei(x, b) + [eg(x, b)]] + [drei(1.45, 1.28), drei(3.85, 0.60), drei(6.25, 1.28)]), (S8, zwei(m8 - 0.20, 0.82)), (E1, zwei(L["E1"] / 2, 0.86) + [drei(L["E1"] / 2, 0.86), eg(L["E1"] / 2, 0.86)]),
                        (E2, zwei(2.4, 1.58) + zwei(6.2, 0.74) + [drei(2.4, 1.58), drei(6.2, 0.74), eg(2.4, 1.58), eg(6.2, 0.74)]), (E3, zwei(L["E3"] / 2, 1.40) + [drei(L["E3"] / 2, 1.40), eg(L["E3"] / 2, 1.40)])):
            rauhsturz(h, s, f, [w for w in fens if w[2] > 6 or w[2] < 5])
            rauhsturz(h, s, f, [w for w in fens if 5 < w[2] < 6], bank=False)
        if s < 2:                                 # Steinpfosten der Fensterpaare, rote Klinkerfelder neben dem Erdgeschossfenster des Erkers, Ladenfeld
            for f, x in ((W1, 2.45), (W2, mw), (E2, 2.4), (E3, L["E3"] / 2)):
                h.pilaster(s, *f, [(x - 0.10, x + 0.10, u, o) for u, o in ((5.47, 7.45), (9.10, 11.0)) + (() if f is W2 else ((12.75, 14.45), (1.95, 3.85)))], vor_=0.03)
            for f, x in ((S3, 3.2), (S4, 1.35), (S6, 1.75), (S7, 1.45), (S7, 6.25)):
                h.pilaster(s, *f, [(x - 0.12, x + 0.12, 12.75, 14.45)], vor_=0.03)
            h.pilaster(s, *S2, [(m2 + vz * 0.78 - 0.30, m2 + vz * 0.78 + 0.30, 1.75, 3.70) for vz in (-1, 1)], K, 0.03)
            h.pilaster(s, *S5, [(m5 + vz * a - 0.24, m5 + vz * a + 0.24, 1.75, 3.70) for vz in (-1, 1) for a in (1.36, 2.54)], K, 0.03)
            h.pilaster(s, *S1, [(1.20, 3.40, 4.05, 4.12), (1.20, 3.40, 4.72, 4.79), (1.20, 1.27, 4.05, 4.79), (3.33, 3.40, 4.05, 4.79)], vor_=0.05)
        # Mittelteil: Rundpfeiler mit Steinkegeln, Sandsteingesims, Schieferstreifen, Giebel mit drei Rundbogenfenstern
        for x in (0.20, L["S5"] - 0.20):
            h.helm(s, innen(S5, x, 0.12), 0.0, [(0.12, 4.15), (0.40, 4.65), (0.66, 5.0), (0.66, 5.25), (0.54, 5.40), (0.54, 11.85), (0.62, 12.05), (0.62, 12.20), (0.42, 12.55), (0.42, 15.85), (0.52, 15.95), (0.50, 16.15), (0.28, 16.65), (0.05, 16.95)], seiten=12, stoff="Sandstein", grat=False)
        if s < 2:
            h.pilaster(s, *S5, [(0.6, L["S5"] - 0.6, 11.42, 11.80)], vor_=0.10)
            h.pilaster(s, *S5, [(0.5, L["S5"] - 0.5, 11.80, 11.92)], vor_=0.24)
            h.pilaster(s, *S5, [(m5 - 1.05, m5 - 0.70, 0.0, 4.1), (m5 + 0.70, m5 + 1.05, 0.0, 4.1)], vor_=0.12)
            h.pilaster(s, *S5, [(m5 - 1.15, m5 + 1.15, 4.10, 4.40)], vor_=0.32)
        schieferstreifen(h, s, S5, 0.45, L["S5"] - 0.45, 11.92, 12.45, 0.26, 0.24)
        schieferstreifen(h, s, S5, m5 - 1.6, m5 + 1.6, 4.72, 5.15, 0.42, 0.0)
        k = [(-2.95, 0.0), (-0.42, 2.20), (-0.42, 2.45), (-0.30, 2.78), (0.0, 2.90)]
        h.giebel(s, *S5h, spiegel(k, m5h), K, [(m5h + a, b, T + 0.62, T + 0.62 + o, "rund") for a, b, o in ((-0.74, 0.34, 0.62), (0.0, 0.42, 1.08), (0.74, 0.34, 0.62))], y=T + 0.2, first=(m5h, 2.1), tiefe=3.6, kante=0.13, unter=0.0)
        if s < 2:
            h.pilaster(s, *S5h, [(m5h - 1.20, m5h + 1.20, 14.92, 15.78)], P, 0.03)
            h.pilaster(s, *S5h, [(m5h - 1.30, m5h + 1.30, 14.82, 14.92), (m5h - 1.30, m5h + 1.30, 15.78, 15.88), (m5h - 1.30, m5h - 1.18, 14.92, 15.78), (m5h + 1.18, m5h + 1.30, 14.92, 15.78), (0.6, m5h * 2 - 0.6, 16.12, 16.24)], vor_=0.07)
        # Seitengiebel an den Flügelenden
        for f, m in ((W1, 2.50), (E3, L["E3"] / 2)):
            h.giebel(s, *f, [(m - 2.45, 0.35), (m, 2.95), (m + 2.45, 0.35)], K, [(m, 0.46, T + 0.35, T + 1.25, "rund")], y=T, first=(m, 2.85), tiefe=3.4, kante=0.13, unter=0.0)
            if s < 2:
                h.pilaster(s, *f, [(m - 2.0, m - 0.5, T + 0.20, T + 0.34), (m + 0.5, m + 2.0, T + 0.20, T + 0.34)], vor_=0.05)
        # Westliche Ecke: über der Schräge kragt sie rechtwinklig aus
        R, S = rahmen(h, W3), rahmen(h, S1)
        lw, ls = math.dist(W3[0], Q), math.dist(Q, S1[0])
        for y0, y1, stoff in ((12.5, 15.3, K), (15.3, Z, P)):
            wand(n, stoff, R, [(L["W3"], y0), (lw, y0)], [(L["W3"], y1), (lw, y1)], [], st(0.42))
            wand(n, stoff, S, [(-ls, y0), (0.0, y0)], [(-ls, y1), (0.0, y1)], [], st(0.42))
        platte_unten = [h.lokal(p) for p in (W3[1], Q, S1[0])]
        flaeche(n, "Sandstein", [(p[0], 12.5, p[1]) for p in platte_unten], st(0.4, 0.0, 0.7), -UP)
        mc = L["CH"] / 2
        c = rahmen(h, CH)
        for i, (t, y0, y1) in enumerate(((0.62, 12.15, 12.5), (0.42, 11.75, 12.15), (0.22, 11.15, 11.75))):
            kiste(n, "Sandstein", c, mc - 0.42, mc + 0.42, y0, y1, -t, 0.0)
        kiste(n, "Sandstein", c, mc - 0.32, mc + 0.32, 4.62, 5.42, -0.34, 0.0)
        # Eckpavillons: helles Attikageschoss mit Steinrahmen und Zeltdach
        for (f, x0, x1, fs), hell in (((W3, 0.0, lw, (1.45, 2.66)), 0), ((S1, -ls, L["S1"], (0.34, 1.90)), 1), ((E1, 0.0, L["E1"], (1.85, 3.55)), 0)):
            if s < 2:
                h.pilaster(s, *f, [(x0, x1, 15.30, 15.55), (x0, x1, Z - 0.52, Z), (x0, x0 + 0.34, 15.55, Z - 0.52), (x1 - 0.34, x1, 15.55, Z - 0.52)] + [(x - 0.16, x + 0.16, 15.55, Z - 0.52) for x in fs], vor_=0.06)
                h.pilaster(s, *f, [(x0 - 0.1, x1 + 0.1, 15.02, 15.30)], vor_=0.20)
                h.pilaster(s, *f, [(x0, x0 + 0.34, 14.3, 15.02), (x1 - 0.34, x1, 14.3, 15.02)], vor_=0.05)
        stueck(h, s, S8, 0.0, L["S8"], 15.3, Z, 0.0, P, [])
        if s < 2:
            R8 = rahmen(h, S8)
            for x0, x1, y0, y1 in [(0.0, L["S8"], Z - 0.52, Z)] + [(x - 0.17, x + 0.17, 15.5, Z - 0.52) for x in (0.17, 1.85, 3.5, L["S8"] - 0.17)]:
                kiste(n, "Sandstein", R8, x0, x1, y0, y1, -0.06, 0.0)
        for V in (PW, PE):
            for p, q in ((V[2], V[3]), (V[3], V[0])):
                r = [p, q]
                wand(n, P, rahmen(h, r), [(0.0, T - 0.3), (math.dist(*r), T - 0.3)], [(0.0, Z), (math.dist(*r), Z)], [], st(0.42))
        h.zelt(s, PW, Z, 4.2, "Schiefer", 0.45)
        h.zelt(s, PE, Z, 6.5, "Schiefer", 0.45)
        # Erker des dritten Obergeschosses im Osten: Steinrahmen mit Klinkerfeldern
        steinerker(h, s, S8, 0.0, L["S8"], 12.45, 15.05, 0.42, [(m8 + a, 0.66, 12.85, 14.60, "gerade") for a in (-0.85, 0.85)], 15.62, stoff=K, fuss=0.05)
        if s < 2:
            q = versetzt(S8, 0.0, L["S8"], 0.42)
            h.pilaster(s, *q, [(0.0, L["S8"], 12.45, 12.70), (0.0, L["S8"], 14.62, 14.95)] + [(m8 + x - 0.17, m8 + x + 0.17, 12.70, 14.62) for x in (-L["S8"] / 2 + 0.17, -1.38, -0.33, 0.33, 1.38, L["S8"] / 2 - 0.17)], vor_=0.05)
            for x in (0.35, L["S8"] - 0.35):
                for t, y0, y1 in ((0.40, 12.15, 12.45), (0.22, 11.85, 12.15)):
                    kiste(n, "Sandstein", rahmen(h, S8), x - 0.28, x + 0.28, y0, y1, -t, 0.0)
        schieferstreifen(h, s, S8, -0.15, L["S8"] + 0.15, 4.98, 5.38, 0.36, 0.0)
        # Dachhäuser an den Schmalseiten, Schornsteine, Dachfenster
        for f, x0, x1 in (([W1[0], W3[0]], 7.35, 10.7), ([E1[1], E3[0]], 1.0, 4.4)):
            aufbau(h, s, f, x0, x1, 0.75, T, 18.75, 0.06, 3.6, "Schiefer", "Blechgrau", 0.12)
            stueck(h, s, f, x0, x1, T, 18.75, 0.75, "Schiefer", [(x0 + (x1 - x0) * a, 1.15, T + 1.15, 18.35, "gerade") for a in (0.28, 0.72)], "Fensterdunkel")
        for p in ((-1905.6, 416.9), (-1888.8, 414.3), (-1884.5, 413.8)):
            x = float(np.subtract(p, k1) @ np.subtract(k2, k1)) / math.dist(k1, k2)
            tief = float(np.subtract(p, k1) @ np.array([k2[1] - k1[1], -(k2[0] - k1[0])])) / math.dist(k1, k2)
            schornstein(h, s, [k1, k2], x, tief, 20.3, 22.5, 0.95, 0.55)
        if s < 2:
            for f, xs in (([S3[0], S3[1]], (0.4, 1.3, 2.6)), (S4, (0.8, 1.7)), (S6, (1.4,)), (S7, (0.6, 1.4, 4.3, 5.2, 6.4))):
                R, a = rahmen(h, f), (H - T) / 6.5
                for x in xs:
                    for d, o, stoff in ((0.0, 0.07, "Eisengrau"), (0.07, 0.09, "Fensterdunkel")):
                        flaeche(n, stoff, [R.p(x - 0.39 + d, T + a * t + o, t) for t in (1.2 + d,)] + [R.p(x + 0.39 - d, T + a * t + o, t) for t in (1.2 + d, 2.2 - d)] + [R.p(x - 0.39 + d, T + a * (2.2 - d) + o, 2.2 - d)], st(0.45, 0.0), UP)
        for f, xs in ((S1, (L["S1"] - 0.05,)), (S4, (0.0,)), (S7, (0.05, L["S7"] - 0.08)), (W1, (5.15,)), (E2, (L["E2"] - 0.25,))):
            fallrohre(h, s, f, xs, T)
    return dict(traufe=T, dach="Schiefer", mansarde=False, rueckwand=K, rueck_eg=W, rueckreihen=(1.0, 5.25, 8.85, 12.4), zutaten=[oben])


def aedikula(h, s, f, m, y, halb, hoch, tief=0.62):
    """Kleiner Dreiecksgiebel mit Gesims und Blechabdeckung auf der Spitze eines Ziergiebels, y: Unterkante des Gesimses"""
    n, R = h.netze[s], rahmen(h, f)
    kiste(n, "Sandstein", R, m - halb, m + halb, y, y + 0.16, -0.16, tief)
    d = [(m - halb - 0.04, y + 0.16), (m + halb + 0.04, y + 0.16), (m, y + 0.16 + hoch)]
    for t, soll in ((-0.18, R.a), (tief, -R.a)):
        flaeche(n, "Sandstein", [R.p(a, b, t) for a, b in d], st(0.45, 0.0), soll)
    for vz, a in ((-1, d[0]), (1, d[1])):
        flaeche(n, "Blechgrau", [R.p(a[0] + vz * 0.05, a[1], -0.24), R.p(a[0] + vz * 0.05, a[1], tief + 0.05), R.p(m, d[2][1] + 0.05, tief + 0.05), R.p(m, d[2][1] + 0.05, -0.24)], st(0.45, 0.0), UP + R.u * vz)
    if s == 0:
        flaeche(n, "KlinkerHonig", [R.p(m - halb * 0.55, y + 0.24, -0.19), R.p(m + halb * 0.55, y + 0.24, -0.19), R.p(m, y + 0.16 + hoch * 0.70, -0.19)], st(0.45), R.a)


def spitzgiebel(h, s, f, m, y, halb, hoch, K):
    """Endgiebel mit Schultern, Kugeln, Rundfenster und bekrönendem Dreiecksgiebel (Nr. 12 und 14)"""
    k = [(-halb, 0.0), (-halb, 0.80), (-halb + 0.75, 0.80), (-0.72, hoch - 1.75), (-0.72, hoch - 1.05)]
    kontur = [(m + a, b) for a, b in k] + [(m - a, b) for a, b in k[::-1]]
    h.giebel(s, *f, kontur, K, [(m, 0.80, y + 1.00, y + 1.80, "auge")], y=y, first=(m, 1.9), tiefe=2.4, kante=0.12, unter=0.0)
    aedikula(h, s, f, m, y + hoch - 1.05, 0.95, 0.88)
    if s == 2:
        return
    n, R = h.netze[s], rahmen(h, f)
    for vz in (-1, 1):
        x = m + vz * (halb - 0.38)
        kiste(n, "Sandstein", R, x - 0.48, x + 0.48, y + 0.42, y + 0.56, -0.24, 0.44)
        kiste(n, "Sandstein", R, x - 0.38, x + 0.38, y + 0.80, y + 1.10, -0.10, 0.40)
        kiste(n, "Sandstein", R, x - 0.44, x + 0.44, y + 1.10, y + 1.20, -0.18, 0.46)
        dreh(n, "Sandstein", [float(w) for w in np.asarray(R.p(x, 0, 0.15))[[0, 2]]], [(0.10, y + 1.20), (0.21, y + 1.36), (0.21, y + 1.48), (0.10, y + 1.62), (0.0, y + 1.65)], 8 if s == 0 else 5)
    h.pilaster(s, *f, [(m - 0.72, m + 0.72, y + hoch - 1.82, y + hoch - 1.70), (m - 0.50, m + 0.50, y + hoch - 1.42, y + hoch - 1.34)], vor_=0.10)
    h.pilaster(s, *f, [(m + vz * a - 0.12, m + vz * a + 0.12, y + b, y + b + 0.34) for vz in (-1, 1) for a, b in ((halb - 1.05, 1.0), ((halb - 0.33) * 0.55, 1.9))], vor_=0.03)


def schmuckfeld(h, s, f, x0, x1, y=0.0):
    """Sandsteinfeld mit Kranz und Gesims zwischen erstem und zweitem Obergeschoss, darüber die Brüstung des zweiten"""
    if s == 2:
        return
    n, R = h.netze[s], rahmen(h, f)
    h.pilaster(s, *f, [(x0, x1, 7.80, 8.72), (x0, x1, 8.95, 9.42)], vor_=0.06)
    h.pilaster(s, *f, [(x0 - 0.14, x1 + 0.14, 8.72, 8.82)], vor_=0.16)
    h.pilaster(s, *f, [(x0 - 0.18, x1 + 0.18, 8.82, 8.92)], vor_=0.24)
    h.pilaster(s, *f, [(x0 - 0.10, x1 + 0.10, 9.42, 9.58)], vor_=0.20)
    m = (x0 + x1) / 2
    h.pilaster(s, *f, [(x - 0.10, x + 0.10, 9.08, 9.42) for x in (x0 + 0.18, m, x1 - 0.18)], vor_=0.15)
    if s == 0:
        w = [2 * math.pi * i / 10 for i in range(11)]
        n.rohr("Sandstein", [R.p(m + 0.24 * math.cos(a), 8.28 + 0.24 * math.sin(a), -0.09) for a in w], 0.055, 5, enden=False)
        for vz in (-1, 1):                        # Girlanden, vereinfacht
            b = min(0.95, (x1 - x0) / 2 - 0.35)
            if b > 0.4:
                n.rohr("Sandstein", [R.p(m + vz * (0.26 + b * i / 6), 8.46 - 0.24 * math.sin(math.pi * i / 6), -0.08) for i in range(7)], 0.05, 5)


def werner12(h):
    """Wernerstraße 12 und 14, sanierte Häusergruppe aus gelbem Klinker mit drei Ziergiebeln. Foto Wernerstr12-14-DD.jpg (Commons, um 2010): Westseite und ganze Straßenfront, entzerrt; das Orthophoto 2025 zeigt denselben Zustand.
    Traufe, First und Giebel der Ostseite nach DOM1. Der Kranz über den Fenstern ist vereinfacht.
    ANNAHME: Schräge und Ostseite (Fensterachsen, Giebel wie an der Straße), Hofseite"""
    h.ref = 8.70
    T, K, Q = 16.2, "KlinkerHonig", "Quaderstein"
    W1, W2, W3 = [(-1856.74, 402.56), (-1856.21, 407.90)], [(-1856.72, 407.94), (-1856.33, 412.64)], [(-1855.80, 412.60), (-1855.32, 418.20)]
    S1, S2, S3 = [(-1855.32, 418.20), (-1839.17, 416.80)], [(-1839.17, 416.80), (-1825.19, 415.57)], [(-1825.19, 415.57), (-1811.93, 414.40)]
    CH, O = [(-1811.93, 414.40), (-1810.04, 412.14)], [(-1810.04, 412.14), (-1811.38, 396.68)]
    baender = [(4.62, 0.32, 0.18), (4.98, 0.22, 0.03), (5.42, 0.14, 0.03), (7.66, 0.18, 0.03), (9.34, 0.15, 0.03), (11.64, 0.14, 0.03), (13.22, 0.15, 0.03), (15.36, 0.15, 0.03)]
    A = dict(sockel=0.62, sockelstoff=Q, stein="Sandstein", tuer="Tuergruen", b=0.80, oben=T, teilung="T", steilbis=False, baender=baender, reihen=[
        dict(y=0.75, stoff=Q, br=0.90, fh=1.95, form="segment", gewaende=None), dict(y=4.95, stoff=K, br=0.75, fh=1.92, gw=0.18), dict(y=8.80, stoff=K, br=0.80, fh=1.95, gw=0.18), dict(y=12.70, stoff=K, br=0.75, fh=1.80, gw=0.18)])
    mit = {2: dict(dach="gerade")}
    zwei = lambda m, a, b=0.72, je=None: [e(m + vz * a, b=b, je=je or {}) for vz in (-1, 1)]                     # noqa: E731
    h.front(*W1, {**A, "achsen": [e(3.05)]})
    h.front(*W2, {**A, "achsen": zwei(2.36, 0.83, 0.80)})
    h.front(*W3, {**A, "achsen": [e(2.85, b=0.86)]})
    m1, m2 = 2.60, 6.94
    h.front(*S1, {**A, "achsen": zwei(m1, 0.58) + [e(x, je=mit) for x in (6.05, 8.25, 10.45, 12.65, 14.80)]})
    x2 = (1.07, 2.86, 4.95, m2, 8.83, 10.75, 12.55)
    h.front(*S2, {**A, "achsen": [e(x, je={0: dict(art="tuer", b=1.35, ab=-0.55, bis=3.80, form="korb", gewaende="Sandstein", gw=0.25)} if x == m2 else {}) for x in x2]})
    m3 = 11.15
    h.front(*S3, {**A, "achsen": [e(x, je=mit) for x in (1.0, 3.10, 5.25, 7.40)] + zwei(m3, 0.58)})
    h.front(*CH, {**A, "achsen": [e(math.dist(*CH) / 2, b=0.90)]})
    mo = 2.15
    h.front(*O, {**A, "achsen": zwei(mo, 0.58) + [e(x, je=mit) for x in (6.0, 8.4, 10.8, 13.2)]})
    for f, g in ((W1, W2), (W2, W3)):
        h.front(f[1], g[0], {**A, "achsen": []})
    # Dach aus ebenen Flächen nach DOM1: durchlaufender First 22,0 m, Walm im Westen, Seitenflügel im Osten
    H, R1, R2, N2 = 22.0, (-1849.37, 411.10, 22.0), (-1816.96, 408.27, 22.0), (-1816.43, 402.64, 21.1)
    g = lambda p, y=T: (*p, y)                                        # noqa: E731
    a1, a2, a3, a4, a5 = W1[0], (-1849.60, 401.91), (-1848.21, 403.02), (-1844.61, 402.75), (-1844.50, 404.04)
    c1, c2, c3, c4, c5 = (-1823.30, 402.21), (-1821.97, 400.74), (-1822.48, 396.20), (-1816.90, 395.73), (-1816.78, 397.22)
    q1, q2, q3, q4 = (-1836.82, 401.96), (-1830.91, 401.45), (-1830.64, 404.46), (-1836.56, 404.96)
    dach = [[g(S1[0]), g(CH[0]), R2, R1], [g(CH[0]), g(CH[1]), R2], [g(O[0]), g(O[1]), N2, R2], [g(O[1]), g(c5), N2], [g(c5), g(c4), N2], [g(c4), g(c3), N2], [g(c3), g(c2), R2, N2], [g(c2), g(c1), R2], [g(c1), g(a5), R1, R2],
            [g(a5), g(a4), R1], [g(a4), g(a3), R1], [g(a3), g(a2), R1], [g(a2), g(a1), R1], [g(a1), g(S1[0]), R1], [g(W2[0]), g(W2[1]), g(W3[0]), g(W1[1])], [g(q1), g(q2), g(q3, T + 1.42), g(q4, T + 1.42)]]
    for b in h.teile:
        b["roof"], b["gables"], b["eave"] = [], [], T + 0.12 + h.ref - b["ref"]
    d = h.haupt["ref"] - h.ref
    h.haupt["roof"] = [w for V in dach for i in range(1, len(V) - 1) for x, z, y in (V[0], V[i], V[i + 1]) for w in (x, y - d, z)]

    def oben(h, s):
        n = h.netze[s]
        LS1, LS2, LS3, LO = (math.dist(*f) for f in (S1, S2, S3, O))
        for z in ([innen(S1, 5.25, 0.0), innen(S2, m2 - 2.95, 0.0)], [innen(S2, m2 + 2.95, 0.0), S3[0], innen(S3, m3 - 2.12, 0.0)], CH, [innen(O, 4.3, 0.0), O[1]], [W1[0], W1[1], W2[0], W2[1], W3[0], innen(W3, 5.0, 0.0)]):
            h.traufgesims(s, z, T, vor_=0.36, stein=K)
        spitzgiebel(h, s, S1, m1, T, 2.60, 5.0, K)
        spitzgiebel(h, s, S3, m3, T, 2.12, 4.7, K)
        spitzgiebel(h, s, O, mo, T, 2.12, 4.7, K)
        # Mittelgiebel mit Voluten, Rundbogenfenster, Gesims und Aufsatz
        k = [(-2.90, 0.0), (-2.90, 1.05), (-2.00, 1.05), (-1.95, 1.45), (-1.78, 1.95), (-1.66, 2.55), (-1.64, 4.25), (-1.45, 4.72), (-1.10, 5.00), (-0.72, 5.08), (-0.72, 5.85)]
        h.giebel(s, *S2, [(m2 + a, b) for a, b in k] + [(m2 - a, b) for a, b in k[::-1]], K, [(m2, 0.72, T + 0.75, T + 2.15, "rund"), (m2, 0.46, T + 4.55, T + 5.01, "auge")], y=T, first=(m2, 5.0), tiefe=6.4, kante=0.12, unter=0.0)
        aedikula(h, s, S2, m2, T + 5.85, 0.95, 0.85)
        if s < 2:
            R = rahmen(h, S2)
            for vz in (-1, 1):
                x = m2 + vz * 2.45
                kiste(n, "Sandstein", R, x - 0.62, x + 0.62, T + 1.05, T + 1.20, -0.26, 0.46)
                kiste(n, "Sandstein", R, x - 0.52, x + 0.52, T + 0.92, T + 1.05, -0.14, 0.40)
                h.pilaster(s, *S2, [(m2 + vz * 2.65 - 0.25, m2 + vz * 2.65 + 0.25, T - 0.3, T + 0.92), (m2 + vz * 1.48 - 0.16, m2 + vz * 1.48 + 0.16, T + 1.05, T + 3.45)], vor_=0.05)
            for a, u, o, v_ in ((1.78, 3.45, 3.60, 0.12), (1.72, 3.60, 3.95, 0.05), (1.92, 3.95, 4.08, 0.20), (2.04, 4.08, 4.20, 0.30)):
                kiste(n, "Sandstein", R, m2 - a, m2 + a, T + u, T + o, -v_, 0.42)
            for f, m, b in ((S1, m1, 1.45), (S3, m3, 1.45), (O, mo, 1.45), (S2, m2, 0.95)):           # Verdachungen unter den Giebeln
                y = 16.12 if f is S1 else 15.72
                h.pilaster(s, *f, [(m - b, m + b, y - 0.24, y - 0.12)], vor_=0.16)
                h.pilaster(s, *f, [(m - b - 0.08, m + b + 0.08, y - 0.12, y)], vor_=0.26)
                h.pilaster(s, *f, [(m + vz * (b - 0.14) - 0.10, m + vz * (b - 0.14) + 0.10, y - 0.55, y - 0.24) for vz in (-1, 1)], vor_=0.14)
            # gemeinsame Steinfelder zwischen gekuppelten Fenstern
            for f, m in ((S1, m1), (S3, m3), (O, mo)):
                h.pilaster(s, *f, [(m - 0.24, m + 0.24, u, o) for u, o in ((5.70, 7.78), (9.60, 11.74), (13.45, 15.40))], vor_=0.05)
                wand(n, "Sandstein", rahmen(h, f), [(m - 1.30, 0.95), (m + 1.30, 0.95)], [(m - 1.30, 4.60), (m + 1.30, 4.60)], [oeffnung(m + vz * 0.58, 0.72, 1.65, 3.60, "segment") for vz in (-1, 1)], st(0.45, 0.0), -0.05)
            for m in (1.965, 11.65):
                h.pilaster(s, *S2, [(m - 0.36, m + 0.36, u, o) for u, o in ((5.70, 7.80), (9.60, 11.74))] + [(m - 1.50, m + 1.50, 4.95, 5.70), (m - 1.50, m + 1.50, 11.74, 12.06)], vor_=0.05)
            for m, b in ((1.965, 1.72), (11.65, 1.72), (m2, 0.95)):
                h.pilaster(s, *S2, [(m - b, m + b, 12.06, 12.20)], vor_=0.24)
                d = [(m - b, 12.20), (m + b, 12.20), (m, 12.20 + (0.86 if b > 1 else 0.62))]
                flaeche(n, "Sandstein", [R.p(a, c, -0.10) for a, c in d], st(0.45, 0.0), R.a)
                for vz, a in ((-1, d[0]), (1, d[1])):
                    q = [R.p(a[0] + vz * 0.08, a[1], w) for w in (-0.30, 0.0)] + [R.p(m, d[2][1] + 0.08, w) for w in (0.0, -0.30)]
                    flaeche(n, "Blechgrau", q, st(0.45, 0.0), UP + R.u * vz)
                    flaeche(n, "Sandstein", [R.p(a[0] + vz * 0.08, a[1], -0.30), R.p(m, d[2][1] + 0.08, -0.30), R.p(m, d[2][1] - 0.08, -0.30), R.p(a[0] - vz * 0.22, a[1], -0.30)], st(0.5, 0.0), R.a)
            h.pilaster(s, *S2, [(m2 - 0.62, m2 - 0.38, 4.30, 5.55), (m2 + 0.38, m2 + 0.62, 4.30, 5.55)], vor_=0.22)
            h.pilaster(s, *S2, [(m2 - 0.80, m2 + 0.80, 5.52, 5.66)], vor_=0.30)
            # Sohlbänke des Erdgeschosses, Kellerfenster, Fallrohre
            for f, xs, b in ((W1, (3.05,), 0.80), (W2, (1.53, 3.19), 0.80), (W3, (2.85,), 0.86), (S1, (6.05, 8.25, 10.45, 12.65, 14.80), 0.80), (S2, [x for x in x2 if x != m2], 0.80), (S3, (1.0, 3.10, 5.25, 7.40), 0.80), (O, (6.0, 8.4, 10.8, 13.2), 0.80)):
                h.pilaster(s, *f, [(x - b / 2 - 0.08, x + b / 2 + 0.08, 1.54, 1.65) for x in xs], vor_=0.12)
        for f, m in ((S1, m1), (S3, m3), (O, mo)):
            schmuckfeld(h, s, f, m - 1.22, m + 1.22)
        for x0, x1 in ((0.45, 3.48), (10.15, 13.15), (m2 - 0.65, m2 + 0.65)):
            schmuckfeld(h, s, S2, x0, x1)
        kellerfenster(h, s, S1, (6.25, 8.45, 10.65, 12.85, 14.95), 0.18, 0.72, 0.28)
        kellerfenster(h, s, S2, (1.3, 3.1, 5.1, 10.9, 12.6), -0.12, 0.60, 0.32)
        fallrohre(h, s, S1, (LS1 - 0.02,), T)
        fallrohre(h, s, S3, (0.02, 8.85), T)
        fallrohre(h, s, W3, (0.10,), T)
        # Dachloggia über dem Westrisalit: Schieferbrüstung, weiße Pfosten, offene Balkenlage
        R = rahmen(h, W2)
        a, b, tief = 0.15, 4.55, 3.2
        for x, vz in ((a, -1), (b, 1)):
            flaeche(n, "Schieferplatte", [R.p(x, T, 0.12), R.p(x, T, tief), R.p(x, 18.15, tief), R.p(x, 17.95, 0.12)] if x == b else [R.p(x, T, 0.12), R.p(x, T, tief), R.p(x, 18.15, tief), R.p(x, 17.05, 0.12)], st(0.45), R.u * vz)
        kiste(n, "Schieferplatte", R, a, b, T, 17.05, 0.10, 0.28)
        flaeche(n, "PutzHell", [R.p(a, T, tief - 0.4), R.p(b, T, tief - 0.4), R.p(b, 18.1, tief - 0.4), R.p(a, 18.1, tief - 0.4)], st(0.4), R.a)
        flaeche(n, "Eisengrau", [R.p(a, 16.95, 0.2), R.p(b, 16.95, 0.2), R.p(b, 16.95, tief), R.p(a, 16.95, tief)], st(0.4), UP)
        kiste(n, "Blechgrau", R, a - 0.25, b + 0.25, 18.08, 18.24, -0.35, tief)
        for x in (a + 0.10, b - 0.10):
            kiste(n, "PutzHell", R, x - 0.10, x + 0.10, 17.05, 18.08, 0.12, 0.30)
        for e_, f_, i_, vz in ((q1, (-1836.70, 403.37), q4, -1), (q2, (-1830.78, 402.87), q3, 1)):          # Wangen des Rückvorsprungs
            q = [h.lokal(w) for w in (e_, f_, i_)]
            flaeche(n, K, [np.array([w[0], y, w[1]]) for w, y in zip(q, (T, T, T + 1.42))], st(0.42), np.array([vz * 1.0, 0.0, 0.0]))
        # Schornsteine und Dachfenster nach dem Orthophoto 2025
        G = [S1[0], S3[1]]
        for x in (11.9, 15.8, 38.6):
            schornstein(h, s, G, x, 6.4, 20.8, 23.0, 0.95, 0.60)
        if s < 2:
            R = rahmen(h, G)
            a_ = (H - T) / 6.55
            for x in (8.0, 12.0, 12.85, 17.3, 18.2, 26.7, 27.6, 31.5, 33.4, 37.0):
                for d, o, stoff in ((0.0, 0.08, "Eisengrau"), (0.07, 0.10, "Fensterdunkel")):
                    flaeche(n, stoff, [R.p(x - 0.40 + d, T + a_ * (1.3 + d) + o, 1.3 + d), R.p(x + 0.40 - d, T + a_ * (1.3 + d) + o, 1.3 + d), R.p(x + 0.40 - d, T + a_ * (2.3 - d) + o, 2.3 - d), R.p(x - 0.40 + d, T + a_ * (2.3 - d) + o, 2.3 - d)], st(0.45, 0.0), UP)
    return dict(traufe=T, dach="Schiefer", mansarde=False, rueckwand=K, rueck_eg=Q, rueckreihen=(0.75, 4.95, 8.80, 12.70), zutaten=[oben])


WERNER = {**{k: ([k], "408_5654", fn) for k, fn in (("JEy0", werner21), ("DvEE", werner19))}, "FryJ": (["FryJ", "EOob", "Eum0"], "408_5654", werner16), "Ek8F": (["ExnB", "Fixf", "Ek8F"], "408_5654", werner12)}
