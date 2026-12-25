"""Geschäftshäuser der Nachwendezeit an der Kesselsdorfer Straße nach Fotos (Wikimedia Commons, nur angesehen). Aufruf über haeuser.py.

Straßenfronten entzerrt, Höhenmaßstab aus der Kamerarückrechnung (1,20) und dem DOM1. Keine Firmennamen, Schriftfelder bleiben leer.
"""
import math

import numpy as np

from haus import UP, Rahmen, e, eck, fenster, flaeche, kiste, rahmen, st, umlauf, wand, zufall
from kessel import dachflaechen, laden
from nachbarn import fallrohre


def seitenlage(f, hinten):
    """Lage der Seitenwände in der Tiefe t: Funktion t -> (x links, x rechts) längs der Front f. hinten: Rückfront von links nach rechts gesehen"""
    u = np.subtract(f[1], f[0]) / math.dist(*f)
    (xr, tr), (xl, tl) = [(np.subtract(c, f[0]) @ u, np.subtract(c, f[0]) @ np.array([u[1], -u[0]])) for c in hinten]
    L = math.dist(*f)
    return lambda t: (xl * t / tl, L + (xr - L) * t / tr)


def giebelwand(h, p, q, profil):
    """Giebel über der Seitenwand p-q (von links nach rechts von außen), profil [(x, Höhe)] ohne die beiden Traufpunkte"""
    L = math.dist(p, q)
    u = np.subtract(q, p) / L
    P = [(np.asarray(p) + u * x, y) for x, y in [(0.0, h.haupt["eave"])] + list(profil) + [(L, h.haupt["eave"])]]
    for a, b in zip(P[1:], P[2:]):
        h.haupt["gables"] += [-u[1], u[0]] + [w for c, y in (P[0], a, b) for w in (c[0], y, c[1])]


def glas(h, s, R, x0, x1, y0, y1, teile=1, waag=(), rahmen_="Ladengrau", raum=0, tief=0.0):
    """Verglasung ohne eigene Mauer, in gleich breite Scheiben geteilt"""
    fenster(h.netze[s], R, eck(x0, x1, y0, y1), tief, rahmen_, "GlasHaus", [i / teile for i in range(1, teile)], waag, 0.055, 0.05, s, zufall(x0, y0, h.ort[0]), raum)


def aufbau(h, s, f, x0, x1, t, y0, y1, steig, tief, stoff, dach, ueber=0.25):
    """Dachhaus quer zur Front: Wangen und Pultdach, t: Rücksprung der Stirn, steig: Dachneigung nach hinten. Die Stirn setzt der Aufrufer"""
    n, R = h.netze[s], rahmen(h, f)
    for x, vz in ((x0, -1), (x1, 1)):
        flaeche(n, stoff, [R.p(x, y0, t), R.p(x, y1, t), R.p(x, y1 + steig * (tief - t), tief), R.p(x, y0, tief)], st(0.45), R.u * vz)
    D = [R.p(x0 - 0.12, y1 + 0.08 - steig * ueber, t - ueber), R.p(x1 + 0.12, y1 + 0.08 - steig * ueber, t - ueber), R.p(x1 + 0.12, y1 + 0.08 + steig * (tief - t), tief), R.p(x0 - 0.12, y1 + 0.08 + steig * (tief - t), tief)]
    flaeche(n, dach, D, st(0.42, 1.0), UP)
    kiste(n, stoff, R, x0 - 0.12, x1 + 0.12, y1 - 0.16 - steig * ueber, y1 + 0.07 - steig * ueber, t - ueber, t + 0.02)


def kesselsdorfer11(h):
    """Kesselsdorfer Straße 11, weiß verputztes Geschäftshaus über zwei mit Schiefer verkleideten Ladengeschossen. Fotos Kesselsdorfer Straße 11 Dresden.jpg (Commons) und Kesselsdorfer Straße 13 (Commons, Juni 2022).
    Dach, Dachhaus und Höhe des Ladenflügels nach DOM1 (LoD2 dort 5,3 m, gemessen 8,6 m). ANNAHME: Hofseite, Ostgiebel ohne Fenster"""
    T, Z, K, Q = 17.0, 19.0, "Putzweiss", "Schieferplatte"
    N, S_ = [(-1995.60, 720.59), (-2016.50, 719.50)], [(-2017.20, 736.17), (-1996.11, 732.05)]
    L, tr, First = math.dist(*N), 5.6, 22.4
    h.haupt["eave"], seite = T, seitenlage(N, S_)
    x0, x1 = seite(tr)
    dachflaechen(h, N, [[(0, 0, T), (L, 0, T), (x1, tr, First), (x0, tr, First)], [(x0, tr, First), (x1, tr, First), (seite(16.68)[1], 16.68, T)], [(x0, tr, First), (seite(16.68)[1], 16.68, T), (seite(11.46)[0], 11.46, T)]])
    giebelwand(h, S_[1], N[0], [(11.47 - tr, First)])
    giebelwand(h, N[1], S_[0], [(tr, First)])
    for b in h.teile:
        if b is not h.haupt:
            b["roof"] = [w + (8.6 - b["eave"]) * (i % 3 == 1) for i, w in enumerate(b["roof"])]
            b["eave"] = 8.6
    xs = (2.25, 4.93, 7.47, 10.08, 12.68, 15.30)
    lad = [(1.85, 2.45), (4.85, 1.95), (7.38, 1.90), (10.05, 1.95), (12.72, 1.95), (15.42, 1.95), (18.50, 2.70)]
    fen = [e(x, je={0: dict(art="-"), 1: dict(br=br, fh=fh)}) for x in xs for br, fh in ((0.15, 2.20), (3.42, 2.15))]
    h.front(*N, dict(sockel=0.12, sockelstoff=Q, stein=K, rahmen="Fensterweiss", tuer="Ladengrau", b=1.02, oben=T, baender=[], teilung="zwei", gewaende=None, reihen=[
        dict(y=0.12, stoff=Q, gewaende=None), dict(y=9.45, stoff=K, br=0.15, fh=2.2, gewaende=None)],
        achsen=fen + [laden(x, b, 8.42, 0.14, rahmen="Ladengrau") for x, b in lad] + [e(18.62, b=1.42, je={0: dict(art="-"), 1: dict(br=0.15, fh=5.42)})]))

    def oben(h, s):
        n, R = h.netze[s], rahmen(h, N)
        if s < 2:
            for x, b in lad:                      # Decke und Schriftfeld zwischen den beiden Ladengeschossen
                kiste(n, "Attika", R, x - b / 2, x + b / 2, 3.85, 4.95, 0.10, 0.22)
                kiste(n, "Ladengrau", R, x - b / 2, x + b / 2, 7.20, 7.30, 0.12, 0.20)
            kiste(n, "Ladengrau", R, 17.15, 19.85, 2.85, 3.85, 0.10, 0.22)
            kiste(n, "Ladengrau", R, 18.95, 19.85, 0.0, 2.85, 0.10, 0.22)
            # Wandfelder zwischen den flach eingetieften Fensterstreifen
            g = [0.0] + [w for x in xs for w in (x - 0.56, x + 0.56)] + [17.86, 19.38, L]
            h.pilaster(s, *N, [(a, b, 9.47, 15.95) for a, b in zip(g[::2], g[1::2])] + [(0.0, L, 15.95, 16.45)], K, 0.09)
            for y in (10.55, 12.75):
                kiste(n, "Fensterweiss", R, 17.91, 19.33, y - 0.06, y + 0.06, 0.02, 0.10)
            for x in xs:                          # Stabgeländer vor den bodentiefen Fenstern
                for y in (9.62, 12.89):
                    for dy in (0.08, 0.92):
                        n.rohr("Eisengrau", [R.p(x - 0.51, y + dy, 0.02), R.p(x + 0.51, y + dy, 0.02)], 0.018, 4, enden=False)
                    for i in range(1, 8 if s == 0 else 1):
                        n.rohr("Eisengrau", [R.p(x - 0.51 + i * 0.1275, y + 0.08, 0.02), R.p(x - 0.51 + i * 0.1275, y + 0.92, 0.02)], 0.009, 3, enden=False)
        h.traufgesims(s, N, T, stein=K, vor_=0.42)
        aufbau(h, s, N, 3.55, 17.40, 0.15, T - 0.3, Z, 0.44, 4.1, K, "Schiefer", 0.45)
        lo = [eck(x - 0.58, x + 0.58, T + 0.05, T + 0.92) for x in (5.30, 7.86, 10.42, 12.98, 15.62)]
        wand(n, K, rahmen(h, N), [(3.55, T - 0.3), (17.40, T - 0.3)], [(3.55, Z), (17.40, Z)], lo, st(0.45, 0.0), 0.15)
        for o in lo:
            fenster(n, R, o, 0.27 if s < 2 else 0.145, "Fensterweiss", "GlasHaus", (0.5,), (), 0.055, 0.04, s, 0.3)
        h.gaube(s, *N, 2.55, T + 0.25, 0.85, 0.72, t=0.35, stein=K, giebel=False, tief=1.6)
        kiste(n, "GlasHaus" if s == 2 else "Attikagrau", R, 18.7, 19.5, 19.60, 20.35, 2.40, 3.30)
        fallrohre(h, s, N, (0.12, L - 0.12), T)
    return dict(traufe=T, dach="Schiefer", rueckwand=K, rueckreihen=(0.3, 9.5, 12.8), neben=[dict(bei=(-1995.85, 726.3), stoff=K, achsen=0), dict(bei=(-2016.85, 727.8), stoff=K, achsen=0)], zutaten=[oben])


def kesselsdorfer13(h):
    """Kesselsdorfer Straße 13, Geschäftshaus mit vorgewölbter Glasfassade und Tonnendach aus Zinkblech. Fotos Kesselsdorfer Straße 13 Dresden.jpg (Commons) und Kesselsdorfer Straße 13 (Commons, Juni 2022).
    Tonne und Dachhäuser nach DOM1. ANNAHME: Hofseite, Westwand ohne Fenster"""
    T, K = 17.0, "Putzweiss"
    N, S_ = [(-2016.50, 719.50), (-2033.74, 718.63)], [(-2034.52, 733.95), (-2017.15, 734.82)]
    L, H = math.dist(*N), 15.34
    vorn = [(0.0, T), (0.14, 18.05), (0.48, 18.90), (1.0, 19.60), (1.75, 20.15), (2.70, 20.48), (3.9, 20.62)]
    tonne = vorn + [(H / 2, 20.72)] + [(H - t, y) for t, y in vorn[::-1]]
    h.haupt["eave"], seite = T, seitenlage(N, S_)
    dachflaechen(h, N, [[(seite(a)[0], a, ya), (seite(a)[1], a, ya), (seite(b)[1], b, yb), (seite(b)[0], b, yb)] for (a, ya), (b, yb) in zip(tonne, tonne[1:])])
    giebelwand(h, S_[1], N[0], [(H - t, y) for t, y in tonne[::-1][1:-1]])
    giebelwand(h, N[1], S_[0], tonne[1:-1])
    h.front(*N, dict(sockel=0.10, sockelstoff="Ladengrau", stein=K, rahmen="Ladengrau", tuer="Ladengrau", b=1.0, oben=T, baender=[], gewaende=None, reihen=[dict(y=0.10, stoff=K, gewaende=None)],
                     achsen=[laden(1.25, 1.50, 3.15, 0.12), laden(3.80, 3.10, 3.15, 0.12), laden(8.75, 5.30, 7.10, 0.12), laden(14.30, 4.90, 3.15, 0.12)]))
    bogen_ = [(0.45, 0.16), (3.20, 0.52), (5.95, 0.76), (8.70, 0.84), (11.45, 0.76), (14.20, 0.52), (16.95, 0.16)]
    haus3 = ((1.85, 4.85), (7.35, 10.45), (13.05, 16.00))

    def oben(h, s):
        n, R = h.netze[s], rahmen(h, N)
        p2 = lambda x, d: R.p(x, 0.0, -d)[[0, 2]]                      # noqa: E731
        zu = lambda B: [(B[0][0], 0.0), *B, (B[-1][0], 0.0)]            # noqa: E731

        def scheiben(B, y0, y1, teile, raum=0):
            for a, b in zip(B, B[1:]):
                u = p2(*b) - p2(*a)
                glas(h, s, Rahmen(p2(*a), u), 0.0, float(np.hypot(*u)), y0, y1, teile, raum=raum)
            for (x, d_), vz in ((B[0], -1), (B[-1], 1)):
                flaeche(n, "Attika", [R.p(x, y0, 0), R.p(x, y1, 0), R.p(x, y1, -d_), R.p(x, y0, -d_)], st(0.45), R.u * vz)

        def band(B, y0, y1, aus=0.10, unten=False, deckel=False):
            Z = zu(B)
            umlauf(n, "Attika", [p2(*q) for q in Z], [(0.0, y0), (aus, y0), (aus, y1), (0.0, y1)], st(0.45, 0.0), offen=True)
            for an, y, w in ((unten, y0, -UP), (deckel, y1, UP)):
                if an:
                    flaeche(n, "Attika" if w is not UP else "Blechgrau", [R.p(x, y, -d_) for x, d_ in Z], st(0.45), w)

        li, re = bogen_[:3], bogen_[4:]
        for B in (li, re):
            scheiben(B, 4.10, 7.15, 2, 1)
            band(B, 3.90, 4.10, unten=True)
        band(bogen_, 7.15, 7.70, unten=True)
        scheiben(bogen_, 7.70, 10.25, 2)
        band(bogen_, 10.25, 10.75)
        scheiben(bogen_, 10.75, 13.55, 2)
        band(bogen_, 13.55, 13.95, deckel=True)
        # Vorbau im vierten Obergeschoss
        V = [(5.75, 0.58), (8.65, 0.76), (11.55, 0.58)]
        scheiben(V, 13.95, 17.30, 2)
        band(V, 17.30, 17.55, 0.14, unten=True)
        flaeche(n, "Blechgrau", [R.p(x, y, t) for x, y, t in ((5.6, 17.56, -0.72), (8.65, 17.56, -0.90), (11.7, 17.56, -0.72), (11.7, 17.75, 0.35), (5.6, 17.75, 0.35))], st(0.42), UP)
        R1 = Rahmen(R.p(0.0, 0.0, -0.04)[[0, 2]], R.u[[0, 2]])
        for x0, x1 in ((1.95, 4.62), (13.12, 15.75)):
            glas(h, s, R1, x0, x1, 14.15, 16.80, 4, (15.0,))
        kiste(n, "Attika", R, 0.0, 5.75, 16.85, T + 0.08, -0.16, 0.05)
        kiste(n, "Attika", R, 11.55, L, 16.85, T + 0.08, -0.16, 0.05)
        for x0, x1 in haus3:                      # Dachhäuser vor der Tonne
            aufbau(h, s, N, x0, x1, 0.02, T, 19.62, 0.28, 3.2, "Attika", "Blechgrau", 0.22)
            wand(n, "Attika", R, [(x0, T), (x1, T)], [(x0, 19.62), (x1, 19.62)], [eck(x0 + 0.20, x1 - 0.20, 17.22, 19.32)], st(0.45, 0.0), 0.02)
            glas(h, s, R, x0 + 0.20, x1 - 0.20, 17.22, 19.32, 4, (17.95,), tief=0.07)
        if s < 2:
            for x in (5.95, 11.45):               # Stützen vor dem zurückgesetzten Mittelteil
                n.rohr("Ladengrau", [R.p(x, 0.0, -0.45), R.p(x, 7.20, -0.45)], 0.16, 12 if s == 0 else 6, enden=False)
            for x0, x1, y0, y1, stoff in ((0.30, 5.50, 3.18, 3.88, "Attika"), (6.10, 11.40, 3.35, 4.20, "Attikagrau"), (11.85, 16.75, 3.18, 3.88, "Attika")):
                kiste(n, stoff, R, x0, x1, y0, y1, -0.12, 0.10)
            kiste(n, "Ladengrau", R, 6.10, 11.40, 5.55, 5.63, 0.02, 0.20)
        if s == 0:                                # Stehfalze der Tonne
            for i in range(28):
                x = 0.2 + i * 0.625
                if not any(a - 0.05 < x < b + 0.05 for a, b in haus3):
                    n.rohr("Blechgrau", [R.p(x, y + 0.01, t) for t, y in vorn], 0.022, 3, enden=False)
        fallrohre(h, s, N, (L - 0.14,), T)
    return dict(traufe=T, dach="Blechgrau", mansardstoff="Blechgrau", rueckwand=K, rueckreihen=(0.3, 3.9, 7.4, 10.7, 13.9), neben=[dict(bei=(-2034.1, 726.3), stoff=K, achsen=0), dict(bei=(-2016.8, 727.2), stoff=K, achsen=0)], zutaten=[oben])


GESCHAEFT = {k: ([k], "408_5654", fn) for k, fn in (("FOn7", kesselsdorfer11), ("BSVj", kesselsdorfer13))}
