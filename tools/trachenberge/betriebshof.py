"""Straßenbahnhof Trachenberge, Verwaltungsbau Trachenberger Straße 40 (Kennung endet auf BYGk).

Belegt: Grundriss LoD2, Höhen DOM1, Ansicht von Nordwesten nach dem freien Foto „Dresden, Trachenberger Straße 40, Dresdner Verkehrsbetriebe“ (Reihe 17.6.2.40, 2022, Wikimedia Commons):
  hellbrauner Klinker mit Fensterbändern, dunkle Klinkerfront zur Straße mit zweigeschossigem Fenster, gläsernes Treppenhaus mit geschwungener Oberkante und schräg stehender Blechscheibe,
  zurückgesetztes Dachgeschoss unter einem auskragenden Dach auf dünnen Stützen. Klinker und vier Geschosse auch bei OpenStreetMap.
ANNAHME: Süd- und Ostseite wie die Nordseite, Teilung der Fensterbänder. Der Schriftzug über dem Eingang fehlt mit Absicht.
"""
import math

import numpy as np
import shapely
from shapely.geometry import Polygon

import grundlage  # noqa: F401
from bau import st, wand
from haus import R0, UP, e, eck, flaeche, kiste, rahmen, scheibe
from modern import parallel
from zeile import innen

KACHEL = "410_5660"


def betriebshof(h):
    """Verwaltungsbau des Straßenbahnhofs Trachenberge, siehe betriebshof.py"""
    A, B, C, D, E, F = (77.2, -4076.3), (62.3, -4082.6), (59.1, -4075.3), (27.7, -4088.7), (33.0, -4101.1), (36.9, -4099.5)
    G, H, I, J, K, L = (38.2, -4102.8), (49.9, -4097.8), (51.6, -4101.9), (113.9, -4075.4), (105.5, -4055.6), (74.1, -4069.0)
    T, DA, HELL, DUNKEL, RAHMEN = 14.7, 17.40, "KlinkerSand", "KlinkerSchwarz", "Attikagrau"
    ring = [A, L, K, J, I, H, G, F, E, D, C, B]                     # von außen gesehen von links nach rechts
    h.haupt["rings"] = [ring[::-1]]
    eben = lambda P, y: [w for g in shapely.constrained_delaunay_triangles(Polygon(P)).geoms for p in list(g.exterior.coords)[:3] for w in (p[0], y, p[1])]      # noqa: E731
    h.haupt["roof"], h.haupt["gables"], h.haupt["eave"] = eben(ring, T - 0.35), [], T
    yg = (0.35, 4.15, 7.80, 11.35)
    reihen = lambda stoff: [dict(y=y, stoff=stoff, br=0.95, fh=1.75, gewaende=None) for y in yg]           # noqa: E731
    basis = lambda stoff: dict(sockel=0.35, sockelstoff="Beton", rahmen=RAHMEN, tuer="Ladengrau", teilung="laden", b=4.30, oben=T, reihen=reihen(stoff), steilbis=False, stein=RAHMEN)      # noqa: E731
    band = lambda f, x0=0.0: [e(x) for x in np.arange(x0 + 3.2, math.dist(*f) - 2.4, 5.6)]                 # noqa: E731
    for f in ([J, I], [L, K], [D, C], [K, J], [B, A]):
        h.front(*f, {**basis(HELL), "achsen": band(f, 1.2 if f[0] == J else 0.0)})
    h.front(I, H, {**basis(HELL), "achsen": []})
    h.front(F, E, {**basis(HELL), "achsen": []})
    for f in ([H, G], [G, F]):                    # dunkler Grund hinter dem gläsernen Treppenhaus
        h.front(*f, {**basis("Ladengrau"), "achsen": [], "sockelstoff": "Ladengrau"})
    nur = lambda *g: {i: dict(art="-") for i in range(4) if i not in g}                                     # noqa: E731
    gross = {**nur(1), 1: dict(b=3.4, br=0.55, fh=5.70, teilung="drei")}
    h.front(E, D, {**basis(DUNKEL), "teilung": "einfach", "achsen": [e(3.1, je=gross), e(6.7, je={**nur(1), 1: dict(b=1.5, br=0.55, fh=5.70, teilung="kreuz")}), e(10.6, b=1.4, je=nur(0, 1, 2))]
                      + [e(x, b=1.25, je={**nur(3), 3: dict(br=0.55, fh=2.10)}) for x in (1.7, 4.2, 6.7, 9.2, 11.7)] + [e(4.9, je={**nur(0), 0: dict(art="tuer", b=3.4, ab=0.12, bis=3.35, tuerglas=True)})]})
    LG = math.dist(H, G)
    kurve = lambda x: 17.5 + 3.9 * (max(x, 0.0) / LG) ** 1.8                                               # noqa: E731  Oberkante des Treppenhauses, zur Blechscheibe hin steigend

    def glaswand(h, s, f, x0, x1, y0, oben, teil=1.45, hoch=2.05):
        n, R = h.netze[s], R0(rahmen(h, f), -0.14)
        k = max(1, round((x1 - x0) / teil))
        b = (x1 - x0) / k
        for i in range(k):
            a, m = x0 + i * b, x0 + (i + 0.5) * b
            top = oben(m) - 0.12
            z = max(1, round((top - y0) / hoch)) if s < 2 else max(1, round((top - y0) / 6.0))
            for j in range(z):
                o = eck(a + 0.03, a + b - 0.03, y0 + (top - y0) * j / z + 0.03, y0 + (top - y0) * (j + 1) / z - 0.03)
                scheibe(n, R, o, max(s, 1), RAHMEN, (i, j, h.ort[0]), "einfach", 0, 0.02 if s < 2 else -0.01)
            if s < 2:
                kiste(n, RAHMEN, R, a - 0.035, a + 0.035, y0, top, -0.07, 0.05)
        wand(n, RAHMEN, R, [(x0, y0 - 0.9), (x1, y0 - 0.9)], [(x0, y0), (x1, y0)], (), st(0.4, 0.0))

    def oben(h, s):
        n = h.netze[s]
        # Treppenhaus
        P = [G, F]
        glaswand(h, s, [H, G], 0.0, LG - 1.7, 0.45, kurve)
        glaswand(h, s, P, 0.25, math.dist(*P), 0.45, lambda x: 19.6)
        R, tief, teile = rahmen(h, [H, G]), 7.0, 10 if s == 0 else 5
        xs = [LG * i / teile for i in range(teile + 1)]
        for x, w in zip(xs, xs[1:]):
            flaeche(n, "Blechgrau", [R.p(x, kurve(x), -0.25), R.p(w, kurve(w), -0.25), R.p(w, kurve(w) - 0.5, tief), R.p(x, kurve(x) - 0.5, tief)], st(0.4, 0.0), UP)
            flaeche(n, "Blechgrau", [R.p(x, kurve(x) - 0.30, -0.25), R.p(w, kurve(w) - 0.30, -0.25), R.p(w, kurve(w), -0.25), R.p(x, kurve(x), -0.25)], st(0.4, 0.0), R.a)
        flaeche(n, "Attikagrau", [R.p(x, y, tief) for x, y in [(0.0, T - 0.4), (LG, T - 0.4)] + [(x, kurve(x) - 0.5) for x in xs[::-1]]], st(0.45, 0.0), -R.a)
        flaeche(n, "Attikagrau", [R.p(0.0, T - 0.4, 0.0), R.p(0.0, kurve(0.0), 0.0), R.p(0.0, kurve(0.0) - 0.5, tief), R.p(0.0, T - 0.4, tief)], st(0.45, 0.0), -R.u)
        flaeche(n, "GlasHaus", [R.p(LG, T - 0.4, 0.0), R.p(LG, kurve(LG) - 0.1, 0.0), R.p(LG, kurve(LG) - 0.5, tief), R.p(LG, T - 0.4, tief)], (1, 0, 0.4, 0.2), R.u)
        # schräg stehende Blechscheibe an der Ecke
        fuss, kopf = (LG - 1.7, LG - 0.1), (LG - 2.0, LG + 0.35)
        vorn = [R.p(fuss[0], -0.5, -0.35), R.p(fuss[1], -0.5, -0.35), R.p(kopf[1], kurve(LG) + 0.35, -1.35), R.p(kopf[0], kurve(kopf[0]) + 0.35, -1.35)]
        hint = [p - R.a * 0.9 for p in vorn]
        flaeche(n, "Attikagrau", vorn, st(0.42, 0.0), R.a)
        flaeche(n, "Attikagrau", hint[::-1], st(0.42, 0.0), -R.a)
        for i, a in ((0, -R.u), (1, R.u), (2, UP)):
            i, j = {0: (3, 0), 1: (1, 2), 2: (2, 3)}[i]
            flaeche(n, "Attikagrau", [vorn[i], vorn[j], hint[j], hint[i]], st(0.42, 0.0), a)
        # zurückgesetztes Dachgeschoss und auskragendes Dach
        dach = [A, L, K, J, I, H, tuple(innen([H, G], LG * 0.55, 6.5)), tuple(innen([F, E], 0.6, 2.6)), F, E, D, C, B]
        kern = parallel([A, L, K, J, I, H, G, E, D, C, B], [0.3, 2.6, 2.6, 2.4, 2.6, 2.6, 7.2, 2.8, 2.6, 2.6, 0.3])
        for p, q in zip(kern, kern[1:] + kern[:1]):
            f, L_ = [tuple(p), tuple(q)], math.dist(p, q)
            Rk = rahmen(h, f)
            k = int(L_ / 2.9)
            lo = [eck(L_ * (i + 0.5) / k - 0.95, L_ * (i + 0.5) / k + 0.95, T + 0.25, DA - 0.45) for i in range(k)] if L_ > 5 else []
            wand(n, "Attikagrau", Rk, [(0.0, T - 0.4), (L_, T - 0.4)], [(0.0, DA), (L_, DA)], lo, st(0.4, 0.0))
            for i, o in enumerate(lo):
                scheibe(n, Rk, o, max(s, 1), RAHMEN, (i, 9, h.ort[1]), "zwei", 0, -0.01)
        for g in shapely.constrained_delaunay_triangles(Polygon(dach)).geoms:
            t = [h.lokal(p) for p in list(g.exterior.coords)[:3]]
            flaeche(n, "Blechgrau", [np.array([p[0], DA + 0.28, p[1]]) for p in t], st(0.4, 0.0), UP)
            flaeche(n, "Diele", [np.array([p[0], DA, p[1]]) for p in t], st(0.4, 0.0, 0.7), -UP)
        for p, q in zip(dach, dach[1:] + dach[:1]):
            Rd, L_ = rahmen(h, [p, q]), math.dist(p, q)
            kiste(n, "Blechgrau", Rd, -0.12, L_ + 0.12, DA, DA + 0.28, -0.25, 0.02)
        for f in ([L, K], [K, J], [J, I], [E, D], [D, C]):
            Rd, L_ = rahmen(h, f), math.dist(*f)
            if s < 2:
                k = max(2, round(L_ / 4.5))
                for i in range(k + 1):
                    x = 0.4 + (L_ - 0.8) * i / k
                    n.rohr(RAHMEN, [Rd.p(x, T - 0.1, 0.35), Rd.p(x, DA, 0.35)], 0.055, 6 if s == 0 else 4, enden=False)
                for y in (T + 0.45, T + 0.72, T + 0.98):
                    kiste(n, RAHMEN, Rd, 0.05, L_ - 0.05, y - 0.02, y + 0.02, 0.10, 0.14)
        # Technikaufbau und Oberlichtband entlang der Mitte
        M = [tuple(innen([J, I], 9.0, 7.0)), tuple(innen([J, I], 52.0, 7.0)), tuple(innen([J, I], 52.0, 11.0)), tuple(innen([J, I], 9.0, 11.0))]
        for p, q in zip(M, M[1:] + M[:1]):
            wand(n, "Attikagrau", rahmen(h, [p, q]), [(0.0, DA), (math.dist(p, q), DA)], [(0.0, 20.9), (math.dist(p, q), 20.9)], (), st(0.4, 0.0))
        flaeche(n, "Dachbahn", [np.array([h.lokal(p)[0], 20.9, h.lokal(p)[1]]) for p in M], st(0.4, 0.0), UP)
    return dict(traufe=T, dach="Dachbahn", flachstoff="Dachbahn", mansarde=False, rueckwand=HELL, rueckreihen=yg, zutaten=[oben])
