"""Wernerstraße 38, Ecke Burgkstraße: verputztes Mietshaus der neunziger Jahre mit steilem Ziegeldach.

Belege: Straßenbilder von 2017 (KartaView, Nordostseite frontal, Wernerstraße schräg), DOM1, Orthophotos 2012 bis 2025. Kamera des Frontalbilds an Hausecken, Traufe und Dachkante angepasst (2,5 px).
"""
import math

import numpy as np

from bau import leibung, umlauf, wand
from haus import UP, e, flaeche, oeffnung, rahmen, scheibe, st
from nachbarn import fallrohre
from suedhaeuser import Mansarde
from zeile import innen

OG, EG = "Putzcreme", "Putzgelb"


def blechgaube(h, s, f, m, fenster, y0, y1, steil, b=0.95, stoff="Blechgrau"):
    """Flache Blechgaube im steilen Dach: Front dicht hinter der Traufkante, Fenster mit weißen Rahmen, oben bis unter die Dachkante. fenster: Achsen, steil: Dachneigung"""
    n, R, t = h.netze[s], rahmen(h, f), 0.10
    x0, x1 = min(fenster) - b / 2 - 0.20, max(fenster) + b / 2 + 0.20
    lo = [oeffnung(x, b, y0 + 0.18, y1 - 0.22) for x in fenster]
    wand(n, stoff, R, [(x0, y0), (x1, y0)], [(x0, y1), (x1, y1)], lo, st(0.45, 0.0), t)
    for x, vz in ((x0, -1), (x1, 1)):
        flaeche(n, stoff, [R.p(x, y0, t), R.p(x, y1, t), R.p(x, y1, steil + 0.05), R.p(x, y0, t + 0.05)], st(0.45, 0.0), R.u * vz)
    flaeche(n, stoff, [R.p(x0, y0, t), R.p(x1, y0, t), R.p(x1, y0 - 0.12, t + 0.30), R.p(x0, y0 - 0.12, t + 0.30)], st(0.3), -UP)
    flaeche(n, stoff, [R.p(x0, y1, t), R.p(x1, y1, t), R.p(x1, y1 + 0.02, steil + 0.1), R.p(x0, y1 + 0.02, steil + 0.1)], st(0.5, 0.0), UP)
    for i, o in enumerate(lo):
        if s < 2:
            leibung(n, "Fensterweiss", R, o, t + 0.09, st(0.4, 0.0, 0.8))
        scheibe(n, R, o, s, "Fensterweiss", (i, round(m, 1), h.ort[0]), "T", tief=t + 0.09 if s < 2 else t - 0.004)


def werner38(h):
    """Wernerstraße 38, Ecke Burgkstraße: verputztes Mietshaus mit Läden im gelblichen Erdgeschoss, drei hellen Obergeschossen, steilem rotem Ziegeldach mit Blechgauben und schräger Ecke bis unter das obere Dach.
    Belegt: Nordostseite vollständig, Dach, alle Gauben, Doppelfenster an der Wernerstraße und Nordwestseite, Ladenfront im östlichen Teil, siehe werner38.py.
    ANNAHME: Fenster der Burgkstraßenseite unter den Gauben, Erdgeschoss dort und an den Nordwestseiten, Ladentür in der Ecke, Lage der Haustür auf 0,5 m"""
    E, N, S1, S2, W, K1, K2 = (-2198.58, 618.34), (-2207.53, 605.29), (-2212.09, 627.51), (-2215.62, 626.9), (-2225.47, 612.45), (-2217.5, 607.0), (-2215.12, 610.48)
    NO, NW2, KE, NW1, SW, SU, SO = [E, N], [N, K2], [K2, K1], [K1, W], [W, S2], [S2, S1], [S1, E]
    T, KN, STEIG, TI, Z = 11.30, 14.52, 0.385, 0.55, "Biberschwanz"
    h.haupt["rings"] = [[E, N, K2, K1, W, S2, S1][::-1]]
    m = Mansarde(h, [E, N, K2, K1, W, S2, S1], [TI] * 5 + [0.0, TI], T, KN, STEIG, [[2, 3, 4, 6], [6, 0, 1, 4]])
    yg = (3.10, 5.85, 8.60)
    A = dict(sockel=0.35, sockelstoff="Sockelstein", rahmen="Fensterweiss", tuer="Holzrot", teilung="unten", b=0.95, oben=T, steilbis=False, baender=[], achsen=[],
             reihen=[dict(y=0.35, stoff=EG, br=0.65, fh=1.55, gewaende=None)] + [dict(y=y, stoff=OG, br=0.90, fh=1.62, gewaende=None) for y in yg])
    nur_og = {0: dict(art="-")}
    bahn = {0: dict(art="-"), **{g: dict(br=0.33, fh=2.15) for g in (1, 2, 3)}}
    paar = lambda x, w=0.70, **k: [e(x - w, **k), e(x + w, **k)]                               # noqa: E731
    aNO, bNO = (1.62, 13.90), (5.98, 9.67)
    aSO, aSW, aN1, aN2 = (5.0, 8.85, 13.85), ((3.4, 0), (6.0, 0), (9.5, 1), (13.7, 1)), (2.65, 6.95), (1.55, 6.90)
    h.front(*SO, {**A, "achsen": [a for x in aSO for a in paar(x, 0.73, b=1.08, je=nur_og)] + [
        e(3.1, je={**{g: dict(art="-") for g in (1, 2, 3)}, 0: dict(art="laden", b=0.85, ab=0.55, bis=2.30, rahmen="Holzrot")}), *[e(x, je={**{g: dict(art="-") for g in (1, 2, 3)}, 0: dict(art="laden", b=b, ab=0.50, bis=2.30, rahmen="Holzrot")}) for x, b in ((7.55, 1.90), (10.75, 2.60), (14.05, 2.35))],
        e(5.05, je={**{g: dict(art="-") for g in (1, 2, 3)}, 0: dict(art="tuer", b=1.35, ab=0.12, bis=2.35, tuerglas=True)})]})
    h.front(*NO, {**A, "achsen": [e(x, je=nur_og) for x in aNO] + [a for x in bNO for a in paar(x, 0.61, je=bahn)]})
    h.front(*NW2, {**A, "achsen": [a for x in aN2 for a in paar(x, 0.62)]})
    h.front(*KE, {**A, "achsen": []})
    h.front(*NW1, {**A, "achsen": [a for x in aN1 for a in paar(x, 0.62)]})
    h.front(*SW, {**A, "achsen": [a for x, d in aSW for a in (paar(x, 0.73, b=1.08) if d else [e(x, b=1.08)])]})
    LU = math.dist(*SU)
    h.front(*SU, {**A, "achsen": paar(LU / 2, 0.62, b=1.08, je=nur_og) + [e(LU / 2, je={**{g: dict(art="-") for g in (1, 2, 3)}, 0: dict(art="laden", b=2.2, ab=0.20, bis=2.35, rahmen="Holzrot", teilung="drei")})]})

    def oben(h, s):
        n = h.netze[s]
        m.zeichnen(h, s, Z, {5: (0.0, 0.0)})
        steil = (KN - T) / TI
        # schräge Ecke mit viertem Obergeschoss bis unter das obere Dach
        k = np.linspace(0.0, LU, 21)
        y = [max(KN, m.walm.hoehe(innen(SU, x, 0.02))) for x in k]
        P = [(k[0], y[0])] + [(k[i], y[i]) for i in range(1, 20) if abs(y[i - 1] - 2 * y[i] + y[i + 1]) > 1e-3] + [(k[-1], y[-1])]
        R, lo = rahmen(h, SU), [oeffnung(LU / 2 + vz * 0.62, 1.08, 12.30, 13.92) for vz in (-1, 1)]
        wand(n, OG, R, [(0.0, T), (LU, T)], P, lo, st(0.42))
        for i, o in enumerate(lo):
            if s < 2:
                leibung(n, OG, R, o, 0.12, st(0.4, 0.0, 0.8))
            scheibe(n, R, o, s, "Fensterweiss", (i, 4, h.ort[0]), "unten", tief=0.12 if s < 2 else -0.004)
        # Wangen neben dem steilen Dach
        for f, x in ((SW, math.dist(*SW)), (SO, 0.0)):
            r = rahmen(h, f)
            flaeche(n, OG, [r.p(x, T, 0.0), r.p(x, KN, 0.0), r.p(x, KN, TI + 0.05)], st(0.45), r.u if f is SO else -r.u)
        # Traufen: unten auf der Wand, oben als Blechkante über dem steilen Dach
        g = dict(stein="Blechgrau", ende=0.05)
        h.traufgesims(s, [S1, E, N, K2, K1, W, S2], T - 0.02, vor_=0.20, hoch=0.16, **g)
        i_ = [tuple(p) for p in m.innen]
        h.traufgesims(s, [i_[6], i_[0], i_[1], i_[2], i_[3], i_[4], i_[5]], KN - 0.13, vor_=0.30, hoch=0.24, **g)
        umlauf(n, Z, [h.lokal(p) for p in i_[6:] + i_[:6]], [(0.33, KN - 0.045), (-0.09, KN + 0.055)], st(0.42, 1.0), offen=True)
        for f, xs in ((NO, [(x, [x]) for x in aNO] + [(x, [x - 0.61, x + 0.61]) for x in bNO]), (SO, [(x, [x - 0.62, x + 0.62]) for x in aSO]), (NW2, [(x, [x - 0.62, x + 0.62]) for x in aN2]), (NW1, [(x, [x - 0.62, x + 0.62]) for x in aN1]),
                      (SW, [(x, [x - 0.62, x + 0.62] if d else [x]) for x, d in aSW])):
            for x, fen in xs:
                blechgaube(h, s, f, x, fen, 12.28, 14.16, (14.16 - T) / steil)
        # gelbliche Bahnen hinter den Doppelfenstern
        for x in bNO:
            h.pilaster(s, *NO, [(x - 1.29, x + 1.29, yo, yu) for yo, yu in ((3.10, 3.41), (5.60, 6.16), (8.35, 8.91), (11.08, 11.14))] + [(a, b, 3.41, 11.08) for a, b in ((x - 1.29, x - 1.11), (x - 0.11, x + 0.11), (x + 1.11, x + 1.29))], EG, 0.012)
        c = lambda x, z: h.lokal((x, z))                                                       # noqa: E731
        for x, z, b, l, y1 in ((-2215.1, 617.8, 0.95, 0.60, 17.9), (-2214.6, 616.9, 0.55, 0.55, 17.6)):
            q = c(x, z)
            n.quader("Blechgrau", np.array([q[0], (15.5 + y1) / 2, q[1]]), (b, y1 - 15.5, l), np.array([0.835, 0.0, 0.55]))
        if s < 2:
            for f in (NO, SO, SW, NW1, NW2, SU):                                               # Bankgesims und Fugen des Erdgeschosses
                L = math.dist(*f)
                h.pilaster(s, *f, [(0.0, L, 2.98, 3.05)], EG, 0.03)
            for f, xs in ((NO, (0.12,)), (SO, (0.14,)), (SW, (0.14,)), (NW2, (0.14,))):
                fallrohre(h, s, f, xs, T)
    return dict(traufe=T, dach=Z, mansarde=False, rueckwand=OG, rueckreihen=yg, zutaten=[oben])


W38 = {"FGHJ": (["FGHJ"], "408_5654", werner38)}
