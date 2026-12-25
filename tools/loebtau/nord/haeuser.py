"""Eigene Modelle für belegte Häuser an der Burgkstraße -> godot/assets/models/loebtau/nord/haus_<kennung>.glb

  haeuser.py <karte/tiles> [Kennung ...]

Baukörper und Dach: LoD2 des GeoSN. Straßenfronten: nach frei lizenzierten Fotos bei Wikimedia Commons (nur angesehen), je Haus genannt.
Rückseiten, Rückwandton und alles, was das Foto nicht zeigt, sind ANNAHMEN und im Text so bezeichnet.
"""
import json
import math
import os
import sys

import numpy as np

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
sys.path.insert(0, os.path.dirname(os.path.dirname(HIER)))
from shapely.geometry import Point, Polygon  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import lod2_parts as lp  # noqa: E402
from fotos22 import FLACHBAUTEN, FOTOS22, freitreppe, kellerfenster  # noqa: E402
from haus import UP, Haus, Rahmen, adikula, auf, aufsatz, d, e, flaeche, kiste, oeffnung, prisma, rahmen, st, verdachung, verteile  # noqa: E402
from lib import schreibe  # noqa: E402
from kessel import KESSEL  # noqa: E402
from kita import KITA  # noqa: E402
from doppelhaus import DOPPELHAUS  # noqa: E402
from ecken import ECKEN  # noqa: E402
from geschaeft import GESCHAEFT  # noqa: E402
from gohliser import gohliser21 as GOHLISER_21, gohliser22 as GOHLISER_22, gohliser24 as GOHLISER_24  # noqa: E402
from gohliser16 import GOHLISER16  # noqa: E402
from gohliser18 import GOHLISER18  # noqa: E402
from gohliser23 import GOHLISER23  # noqa: E402
from platz import PLATZ, conertplatz1, grumbacher37  # noqa: E402
from braunsdorfer import BRAUNSDORFER  # noqa: E402
from zeile import ZEILE  # noqa: E402
from suedhaeuser import SUED  # noqa: E402
from grumbacher35 import G35  # noqa: E402
from lerchenberg25 import L25  # noqa: E402
from lerchenberg23 import L23  # noqa: E402
from gohliser20 import G20  # noqa: E402
from gohliser26 import G26  # noqa: E402
from gohliser19 import G19  # noqa: E402
from hermsdorfer4 import H4  # noqa: E402
from burgk6 import B6  # noqa: E402
from kessel33 import K33  # noqa: E402
from kessel57 import K57  # noqa: E402
from kessel59 import K59  # noqa: E402
from kessel60 import K60  # noqa: E402
from kessel72 import K72  # noqa: E402
from burgk4 import B4  # noqa: E402
from burgk8 import B8  # noqa: E402
from werner38 import W38  # noqa: E402
from burgk1 import BURGK1  # noqa: E402
from burgk13 import BURGK13  # noqa: E402
from burgk15 import BURGK15  # noqa: E402
from burgkstrasse import BURGKSTRASSE, pennricher1 as BURGK_ECKE  # noqa: E402
from renner import RENNER  # noqa: E402
from werner import WERNER  # noqa: E402
from nachbarn import NACHBARN, dachknoten  # noqa: E402
from neubau import karte  # noqa: E402
from neuhaus import NEUBAUTEN, Neubau  # noqa: E402

ZIEL = os.path.join(HIER, "..", "..", "..", "godot", "assets", "models", "loebtau", "nord")
HAEUSER = {}


def haus(*gids, kachel="408_5654", ort=None, hn=None):
    """gids: Kennungen der Karte. Mit ort=(x, z) ist gids[0] nur der Name des Modells, die Kennung ergibt sich aus der Lage"""
    def nimm(fn):
        HAEUSER[gids[0]] = (["DESNATPU1000" + g for g in gids] if ort is None else (*ort, hn), kachel, fn)
        return fn
    return nimm


def kennung(teile, ort):
    """Haus, dessen Grundriss am nächsten an ort liegt (mindestens 90 m² und 6 m Traufe)"""
    n = [(Polygon(b["rings"][0]).buffer(0), b) for b in teile if b["eave"] > 6.0 and lp.cut(b["_bb"], (ort[0] - 25, ort[1] - 25, ort[0] + 25, ort[1] + 25))]
    hn = ort[2] if len(ort) > 2 else None         # erst die Hausnummer, dann der Abstand
    n = sorted(((round(P.distance(Point(ort[:2])), 1), -P.area, b["gid"], b.get("hn"), b["ref"], b["eave"]) for P, b in n if P.area > 90.0), key=lambda q: (hn is not None and q[3] != hn, *q[:2]))
    print("   Lage", ort, "->", [(q[0], round(-q[1]), q[2][-6:], q[3], round(q[4], 2), round(q[5], 2)) for q in n[:3]])
    if hn is not None and n[0][3] != hn:
        print("   Hausnummer", hn, "nicht gefunden, ausgelassen")
        return None
    return n[0][2]


@haus("JDPa")
def altloebtau22(h):
    """Altlöbtau 22 (1910), Ecke Burgkstraße. Foto Altlöbtau22-DD.jpg (2013)"""
    T = 15.27
    G = "PutzGruen"
    A = dict(sockel=1.65, stein="Sandstein", rahmen="Fensterweiss", tuer="Holzrot", b=1.0, baender=[(4.55, 0.16, 0.05), (11.55, 0.14, 0.04)], reihen=[
        dict(y=0.9, stoff=G, br=0.95, fh=2.05, gewaende=None), dict(y=4.2, stoff=G, br=0.6, fh=2.05, gw=0.07), dict(y=7.8, stoff=G, br=0.6, fh=2.05, gw=0.07), dict(y=11.1, stoff=G, br=0.65, fh=2.0, gw=0.07)], oben=T)
    W = [(-2288.4, 368.4), (-2285.0, 384.75)]
    EW = [(-2284.7, 384.8), (-2283.8, 389.1)]
    ES = [(-2283.8, 389.1), (-2278.3, 387.5)]
    S = [(-2278.2, 388.0), (-2272.1, 386.2)]
    S2 = [(-2272.2, 385.8), (-2269.0, 384.9)]
    LW = math.dist(*W)
    h.front(*W, {**A, "achsen": [e(0.8), d(2.6, b=0.78, je={0: dict(art="tuer", doppel=False, b=1.3, bis=3.5)}), e(5.1, je={0: dict(form="rund", b=0.75, fh=1.6)}), e(7.1), e(8.9), e(10.7), d(12.9, b=0.8), e(15.3)]})
    h.front(*EW, {**A, "achsen": [e(2.2, je={0: dict(art="laden", b=2.1, ab=0.75, bis=3.6)})]})
    blk = dict(art="balkon", bb=2.1, bt=0.8)
    h.front(*ES, {**A, "achsen": [e(3.35, b=1.05, je={0: dict(art="laden", x=3.85, b=2.2, ab=0.75, bis=3.6), 1: dict(gitter="Gittergrau", **blk), 2: blk, 3: blk}),
                                  e(1.95, je={0: dict(art="tuer", b=0.95, bis=3.35, tuer="Fensterweiss"), 1: dict(art="-"), 2: dict(art="-"), 3: dict(art="-")})]})
    h.front(*S, {**A, "achsen": [e(1.55, je={0: dict(art="tuer", x=1.75, b=1.25, bis=3.5)}), e(4.7, je={1: dict(art="-"), 2: dict(art="-"), 3: dict(x=4.2)})], "felder": [(0.0, math.dist(*S), {0: "Quaderstein"})]})
    h.front(*S2, {**A, "achsen": [e(1.6, je={3: dict(doppel=True, b=0.72)})], "felder": [(0.0, math.dist(*S2), {0: "Quaderstein"})]})

    def oben(h, s):
        LS = math.dist(*S)
        h.traufgesims(s, W, T)
        h.traufgesims(s, [EW[0], EW[1], ES[1]], T)
        h.traufgesims(s, S, T)
        h.traufgesims(s, S2, T)
        h.erker(s, *S, 4.7, 2.3, 4.55, 10.55, [(4.95, 6.85), (8.35, 10.05)], G)
        h.giebel(s, *S, [(0.0, 0.0), (LS / 2, 2.35), (LS, 0.0)], G, [(LS / 2, 0.7, T + 0.75, T + 1.45, "korb")], first=(LS / 2, 2.25), tiefe=5.0, kante=0.2)
        h.giebel(s, *W, [(11.0, 0.0), (13.8, 2.35), (LW, 0.0)], G, [(13.8, 0.7, T + 0.75, T + 1.45, "korb")], first=(13.8, 2.25), tiefe=5.0, kante=0.2)
        b = [(2.6 + 1.9 * math.cos(math.pi - i * math.pi / 10), 0.25 + 1.55 * math.sin(i * math.pi / 10)) for i in range(11)]
        h.giebel(s, *W, b, G, [(2.6, 0.6, T + 0.55, T + 1.15, "rund")], first=(2.6, 1.6), tiefe=3.5, kante=0.2)
    return dict(traufe=T, dach="Biberschwanz", mansardstoff="Biberschwanz", rueckwand="PutzGruen", rueckreihen=(0.9, 4.2, 7.8, 11.0), zutaten=[oben])


@haus("Gohliser22", ort=(-2402.0, 375.0), hn="22")
def gohliser22(h):
    """Gohliser Straße 22, siehe gohliser.py"""
    return GOHLISER_22(h)


@haus("Gohliser21", ort=(-2438.0, 381.0), hn="21")
def gohliser21(h):
    """Gohliser Straße 21, siehe gohliser.py"""
    return GOHLISER_21(h)


@haus("Pennricher1", kachel="408_5656", ort=(-2374.0, 141.0), hn="1")
def pennricher1(h):
    """Pennricher Straße 1, siehe burgkstrasse.py"""
    return BURGK_ECKE(h)


@haus("Gohliser24", ort=(-2413.0, 333.0), hn="24")
def gohliser24(h):
    """Gohliser Straße 24, siehe gohliser.py"""
    return GOHLISER_24(h)


# Rudolf-Renner-Straße 33 bis 39 am westlichen Ende der Grumbacher Straße: vier Geschosse, Erdgeschoss Sandstein mit Rundbogenfenstern
def felder_unter(h, s, f, x, reihen, b=1.55, y=(0.12, 0.62)):
    """Steinerne Brüstungsfelder unter den Doppelfenstern der Eckrisalite"""
    for r in reihen:
        h.pilaster(s, *f, [(x - b, x + b, r + y[0], r + y[1]), (x - b - 0.08, x + b + 0.08, r + y[1], r + y[1] + 0.10), (x - b - 0.08, x + b + 0.08, r + y[0] - 0.10, r + y[0])] if s < 2 else [(x - b, x + b, r, r + y[1])], vor_=0.10)


def renner_rot(T):
    K = "KlinkerDunkel"
    return dict(sockel=1.15, stein="Sandstein", rahmen="Fensterdunkel", tuer="Holzrot", b=0.95, oben=T, baender=[(4.35, 0.34, 0.12), (8.05, 0.14, 0.03), (11.6, 0.14, 0.03)], reihen=[
        dict(y=1.2, stoff="Quaderstein", br=0.75, fh=2.15, form="rund", gewaende=None), dict(y=4.75, stoff=K, br=0.75, fh=2.05, dach="segment"),
        dict(y=8.3, stoff=K, br=0.72, fh=2.0, dach="gerade"), dict(y=11.85, stoff=K, br=0.7, fh=1.9, form="segment")])


RISALIT = {0: dict(art="laden", b=2.1, ab=1.35, bis=4.0, form="gerade"), 1: dict(dach="gerade"), 2: dict(dach="gerade"), 3: dict(form="gerade")}


def eckbalkone(L, geschosse, tuer=None, **k):
    """Achse der abgeschrägten Ecke mit Balkonen vor den Obergeschossen"""
    return e(L / 2, b=1.15, je={0: tuer or dict(b=1.3, fh=2.4), **{g: dict(art="balkon", bb=L - 0.1, bt=0.85, dach=None, form="segment", **k) for g in geschosse}})


@haus("B4QI", "CEKY")
def renner3739(h):
    """Rudolf-Renner-Straße 37/39 (39: 1895), Ecke Grumbacher Straße. Foto Rudolf-Renner-Straße 37 39 DD.jpg (um 2012) von Südwesten; Nordseite nach der Südseite angenommen"""
    T = h.traufe
    A = renner_rot(T)
    W, SW, NW = [(-2620.0, 360.3), (-2613.4, 388.8)], [(-2613.4, 388.8), (-2611.4, 390.0)], [(-2618.7, 358.1), (-2620.0, 360.3)]
    S, N = [(-2611.4, 390.0), (-2595.4, 386.2)], [(-2600.5, 354.0), (-2618.7, 358.1)]
    LW, LS, LN = math.dist(*W), math.dist(*S), math.dist(*N)
    tor = {0: dict(art="tuer", b=1.35, ab=0.45, bis=4.0, form="rund")}
    h.front(*W, {**A, "achsen": [d(1.85, b=0.8, je=RISALIT), e(4.7), e(6.9), e(9.1), e(11.3, je=tor), e(14.6, b=1.05, je={1: dict(dach="gerade")}), e(17.1), e(19.2), e(21.4, je=tor), e(23.6), d(LW - 1.9, b=0.8, je=RISALIT)]})
    h.front(*SW, {**A, "achsen": [eckbalkone(math.dist(*SW), (1, 2, 3))]})
    h.front(*NW, {**A, "achsen": [eckbalkone(math.dist(*NW), (1, 2, 3))]})
    h.front(*S, {**A, "achsen": [d(1.85, b=0.8, je=RISALIT)] + [e(x) for x in (5.1, 7.8, 10.7, 13.7)]})
    h.front(*N, {**A, "achsen": [e(x) for x in verteile(0.4, LN - 3.6, 5)] + [d(LN - 1.85, b=0.8, je=RISALIT)]})

    def oben(h, s):
        h.traufgesims(s, [N[0], N[1], W[0], W[1], S[0], S[1]], T)
        for f, x in ((W, 1.85), (W, LW - 1.9), (S, 1.85), (N, LN - 1.85)):
            felder_unter(h, s, f, x, (4.72, 8.27, 11.82))
        h.pilaster(s, *W, [(13.95, 15.25, 4.75, 5.35), (13.95, 15.25, 11.0, 12.4)], vor_=0.04)
    return dict(traufe=T, dach="Schiefer", rueckwand="KlinkerDunkel", rueck_eg="PutzHell", rueckreihen=(1.2, 4.75, 8.3, 11.85), zutaten=[oben])


def schweifgiebel(h, s, f, x, T, K, b=3.0, hoch=2.95, stein="Sandstein", fenster=None, rahmen_="Fensterdunkel", knauf=True):
    """Volutengiebel mit rundem Abschluss über einem Risalit, Mitte x"""
    m, r = b / 2, b / 2 * 0.66
    k = [(-m, 0.0), (-m + 0.03, 0.35), (-m * 0.82, 0.85), (-m * 0.72, 1.45), (-r, hoch - r * 0.85)]
    bg = [(r * math.cos(math.pi - i * math.pi / 8), hoch - r * 0.85 + r * 0.85 * math.sin(i * math.pi / 8)) for i in range(1, 8)]
    kontur = [(x + a, c) for a, c in k + bg + [(-a, c) for a, c in k[::-1]]]
    h.giebel(s, *f, kontur, K, [fenster] if isinstance(fenster, tuple) else fenster or [], stein=stein, first=(x, hoch - 0.7), tiefe=3.5, rahmen=rahmen_, kante=0.2,
             kappe=((x - m * 0.8, 0.95, "kugel"), (x + m * 0.8, 0.95, "kugel")) if knauf else ())


@haus("Ez0K")
def renner35(h):
    """Rudolf-Renner-Straße 35. Straßenbild von 2017 (KartaView) von Süden, Höhe der Haube nach dem DOM1; letzte Achsen der Südseite angenommen"""
    T = h.traufe
    A = renner_rot(T)
    W, E, S = [(-2627.4, 328.7), (-2624.5, 341.4)], [(-2624.5, 341.4), (-2622.5, 342.6)], [(-2622.5, 342.6), (-2604.6, 338.4)]
    LW, LE, LS = (math.dist(*x) for x in (W, E, S))
    h.front(*W, {**A, "achsen": [e(1.2), e(3.5, b=1.0, je={0: dict(art="laden", b=1.9, ab=1.2, bis=4.0, form="gerade")}), e(5.8), e(8.0), d(LW - 1.9, b=0.8, je=RISALIT)]})
    h.front(*E, {**A, "achsen": [eckbalkone(LE, (1, 2, 3), dict(art="tuer", b=1.25, ab=0.55, bis=4.0, form="rund"))]})
    x = verteile(3.6, LS - 0.4, 6)
    h.front(*S, {**A, "achsen": [d(1.9, b=0.8, je=RISALIT)] + [e(x_, je={0: dict(art="tuer", b=1.4, ab=0.5, bis=3.95, form="rund")} if i == 1 else {}) for i, x_ in enumerate(x)]})

    def oben(h, s):
        h.traufgesims(s, [W[0], W[1], S[0], S[1]], T)
        for f, xm in ((W, LW - 1.9), (S, 1.9)):
            felder_unter(h, s, f, xm, (4.72, 8.27, 11.82))
            schweifgiebel(h, s, f, xm, T, "Sandstein", 3.5, 3.1, fenster=[(xm - 0.42, 0.66, T + 0.45, T + 2.0), (xm + 0.42, 0.66, T + 0.45, T + 2.0)])
        m = (-2622.0, 339.7)
        w = math.degrees(math.atan2(-(E[1][1] - E[0][1]), E[1][0] - E[0][0]))
        h.helm(s, m, T + 0.2, [(1.95, 0.0), (2.02, 0.7), (1.95, 1.4), (1.62, 2.05), (1.05, 2.5), (0.66, 2.75), (0.55, 3.1)], 8, w)
        h.laterne(s, m, T + 3.25, 0.40, 1.3, w, "Schiefergrat")
        h.helm(s, m, T + 4.5, [(0.72, 0.0), (0.74, 0.12), (0.52, 0.45), (0.30, 0.8), (0.12, 1.25), (0.04, 1.9)], 8, w, "Schiefergrat", False, 1.3)
    return dict(traufe=T, dach="Schiefer", rueckwand="KlinkerDunkel", rueck_eg="PutzHell", rueckreihen=(1.2, 4.75, 8.3, 11.85), zutaten=[oben])


@haus("JfkS")
def renner33(h):
    """Rudolf-Renner-Straße 33. Straßenbild von 2017 (KartaView) von Süden, Höhe der Haube nach dem DOM1; Nordseite angenommen"""
    T = h.traufe
    A = {**renner_rot(T), "rahmen": "Fenstergruen", "tuer": "Tuergruen"}
    W, E, N = [(-2631.2, 313.0), (-2627.4, 328.7)], [(-2630.0, 311.2), (-2631.2, 313.0)], [(-2613.9, 307.4), (-2630.0, 311.2)]
    LW, LE, LN = (math.dist(*x) for x in (W, E, N))
    x = verteile(3.5, LW - 2.9, 4)
    h.front(*W, {**A, "achsen": [d(1.9, b=0.78, je=RISALIT)] + [e(x_, je={0: dict(art="tuer", b=1.35, ab=0.5, bis=3.95, form="rund")} if i == 2 else {}) for i, x_ in enumerate(x)] + [e(LW - 1.5, b=1.05, je={1: dict(dach="gerade")})]})
    h.front(*E, {**A, "achsen": [eckbalkone(LE, (2,), gitter="Gusseisen")]})
    h.front(*N, {**A, "achsen": [e(x_) for x_ in verteile(0.4, LN - 3.6, 5)] + [d(LN - 1.9, b=0.78, je=RISALIT)]})

    def oben(h, s):
        h.traufgesims(s, [N[0], N[1], W[0], W[1]], T)
        for f, xm in ((W, 1.9), (N, LN - 1.9)):
            felder_unter(h, s, f, xm, (4.72, 8.27, 11.82))
            schweifgiebel(h, s, f, xm, T, "Sandstein", 3.3, 2.9, fenster=(xm, 0.8, T + 0.45, T + 1.95), rahmen_="Fenstergruen", knauf=False)
        schweifgiebel(h, s, W, LW - 1.5, T, "KlinkerDunkel", 2.5, 2.5, knauf=False)
        felder_unter(h, s, W, LW - 1.5, (8.27, 11.82), 0.75)
        w = math.degrees(math.atan2(-(E[1][1] - E[0][1]), E[1][0] - E[0][0]))
        h.helm(s, (-2628.4, 313.6), T + 0.2, [(1.75, 0.0), (1.70, 0.7), (1.40, 1.5), (1.02, 2.5), (0.66, 3.6), (0.34, 4.8), (0.06, 6.0)], 8, w, spitze=0.9)
    return dict(traufe=T, dach="Schiefer", rueckwand="KlinkerDunkel", rueck_eg="PutzHell", rueckreihen=(1.2, 4.75, 8.3, 11.85), zutaten=[oben])


# Rudolf-Renner-Straße 34 und 36: gelber Klinker, Sandstein, Risalite mit Steinbalkonen und Schweifgiebeln
def renner_gelb(T):
    K = "KlinkerHonig"
    return dict(sockel=1.2, stein="Sandstein", rahmen="Fensterrot", tuer="Fensterrot", b=0.95, oben=T, baender=[(4.4, 0.36, 0.13), (5.45, 0.10, 0.02), (8.0, 0.24, 0.08), (9.0, 0.10, 0.02), (11.0, 0.10, 0.02), (12.45, 0.10, 0.02), (14.92, 0.66, 0.03)], reihen=[
        dict(y=1.25, stoff="Quaderstein", br=0.8, fh=2.1, form="rund", gewaende=None), dict(y=4.8, stoff=K, br=0.75, fh=2.05),
        dict(y=8.3, stoff=K, br=0.75, fh=2.0, dach="gerade"), dict(y=11.85, stoff=K, br=0.75, fh=1.85)])


BALKONE = {0: dict(b=0.85, b2=0.48, fh=2.3, form="segment"), **{g: dict(art="balkon", bb=3.1, bt=0.95, brust="baluster", dach=None) for g in (1, 2)}}


def drilling(f):
    """Dreiteiliges Fenster in der Mitte eines Risalits, davor in zwei Geschossen Balkone"""
    return [e(math.dist(*f) / 2, drilling=True, b=0.80, b2=0.42, je=BALKONE)]


def risalitkopf(h, s, f, T, rund=False):
    """Schweifgiebel über dem Risalit, darin ein Bogenfenster (Nr. 34) oder ein Rundfenster über einer Steinplatte (Nr. 36)"""
    L = math.dist(*f)
    m = L / 2
    h.traufgesims(s, f, T)
    schweifgiebel(h, s, f, m, T, "KlinkerHonig", L - 0.5, 3.2, fenster=(m, 0.62, T + 1.60, T + 2.22, "auge") if rund else (m, 0.72, T + 0.55, T + 1.95, "rund"), rahmen_="Fensterrot", knauf=False)
    if rund:
        h.pilaster(s, *f, [(m - 0.36, m + 0.36, T + 0.25, T + 1.50)], "Sandstein", 0.03)
    h.pilaster(s, *f, [(m + a, m + b, 11.25, 12.42) for a, b in ((-0.99, -0.60), (-0.40, 0.40), (0.60, 0.99))], "Werkstein", 0.05)                    # Reliefplatten, das Motiv ist nicht nachgebildet


def eckfeld(h, s, K, T):
    """Steinerne Mittelbahn der schrägen Ecke: Brüstungen, Reliefplatte, breites Gesims, darüber die Kartusche in einem Rundbogen, der das Traufgesims durchbricht"""
    L = math.dist(*K)
    m = L / 2
    h.pilaster(s, *K, [(m - 0.97, m + 0.97, 4.80, 5.43), (m - 0.97, m + 0.97, 8.30, 8.93), (0.0, L, 7.66, 7.98)], "Sandstein", 0.05)
    h.pilaster(s, *K, [(m + vz * 0.88 - 0.09, m + vz * 0.88 + 0.09, y0, y1) for vz in (-1, 1) for y0, y1 in ((5.43, 7.66), (8.93, 14.9))], "Sandstein", 0.05)
    h.pilaster(s, *K, [(m - 0.79, m + 0.79, 11.10, 12.45), (m - 0.79, m + 0.79, 14.62, T)], "Werkstein", 0.07)
    bg = [(m - 0.95, 0.0), (m - 0.95, 0.70)] + [(m + 0.95 * math.cos(math.pi - i * math.pi / 8), 0.70 + 0.95 * math.sin(i * math.pi / 8)) for i in range(1, 8)] + [(m + 0.95, 0.70), (m + 0.95, 0.0)]
    h.giebel(s, *K, bg, "Werkstein", y=T - 0.95, t=-0.60, dicke=0.95, kante=0.16)
    h.pilaster(s, *K, [(m - 1.0, m + 1.0, T - 1.10, T - 0.94)], "Sandstein", 0.64)


@haus("GU5g")
def renner34(h):
    """Rudolf-Renner-Straße 34. Foto R.-Renner-Str34-DD.jpg (2013) von Nordosten"""
    T = h.traufe
    A = renner_gelb(T)
    E1, ER, E2 = [(-2639.9, 378.4), (-2640.8, 374.2)], [(-2640.4, 374.2), (-2641.5, 369.6)], [(-2641.8, 369.7), (-2642.7, 365.8)]
    K, N2, NR, N1 = [(-2642.7, 365.8), (-2644.6, 364.0)], [(-2644.9, 364.3), (-2648.2, 365.1)], [(-2648.3, 364.6), (-2652.7, 365.7)], [(-2652.6, 366.1), (-2662.5, 368.5)]
    LK, LN = math.dist(*K), math.dist(*N1)
    h.front(*E1, {**A, "achsen": [e(1.15), e(3.1)]})
    h.front(*ER, {**A, "achsen": drilling(ER)})
    h.front(*E2, {**A, "achsen": [e(1.95)]})
    h.front(*K, {**A, "achsen": [e(LK / 2, b=1.55, je={0: dict(b=1.6, fh=2.5), 1: dict(teilung="laden"), 2: dict(dach=None), 3: dict(fh=1.75)})]})
    h.front(*N2, {**A, "achsen": [e(1.6)]})
    h.front(*NR, {**A, "achsen": drilling(NR)})
    h.front(*N1, {**A, "achsen": [e(x, je={0: dict(art="tuer", b=1.15, ab=0.6, bis=4.0, form="rund")} if i == 0 else {}) for i, x in enumerate(verteile(0.2, LN - 0.3, 5))]})

    def oben(h, s):
        for f in (E1, [E2[0], E2[1], K[1], N2[0], N2[1]], N1):
            h.traufgesims(s, f, T)
        risalitkopf(h, s, ER, T)
        risalitkopf(h, s, NR, T)
        eckfeld(h, s, K, T)
        w = math.degrees(math.atan2(-(K[1][1] - K[0][1]), K[1][0] - K[0][0]))
        u = np.subtract(K[1], K[0]) / LK
        m = (np.asarray(K[0]) + np.asarray(K[1])) / 2 + np.array([u[1], -u[0]]) * 1.25      # nach innen
        h.helm(s, m, T - 0.1, [(1.2, 0.0), (1.2, 2.2)], 4, w, "KlinkerHonig", False)
        h.helm(s, m, T + 2.05, [(1.22, 0.0), (1.42, 0.10), (1.42, 0.22)], 4, w, "Sandstein", False)
        h.helm(s, m, T + 2.25, [(1.72, 0.0), (1.38, 0.45), (1.32, 0.95), (1.18, 1.35), (0.82, 1.95), (0.46, 2.55), (0.22, 3.2), (0.10, 3.9), (0.03, 4.6)], 8, w, spitze=0.6)
        for x in (2.6, 4.4):
            h.gaube(s, *N1, x, T + 0.55, 0.8, 1.35, stein="Schiefergrat", stoff="Schiefergrat", rahmen="Fensterweiss")
    return dict(traufe=T, dach="Schiefer", rueckwand="Putz", neben=[dict(bei=(-2657.8, 377.2), stoff="KlinkerHonig", achsen=0)], rueckreihen=(1.25, 4.8, 8.3, 11.85), zutaten=[oben])


@haus("CY8u")
def renner36(h):
    """Rudolf-Renner-Straße 36 (1900), Ecke Grumbacher Straße. Foto 17.6.2.40-040292 von 2022: Südfront, Ecke und Ostfront, ohne Aufschriften. Rückseite ANNAHME"""
    T = h.traufe
    A = renner_gelb(T)
    E1, ER, E2 = [(-2638.0, 386.1), (-2639.9, 378.4)], [(-2636.6, 390.1), (-2637.6, 386.0)], [(-2636.1, 393.8), (-2637.0, 390.2)]
    K, S2, SR, S1 = [(-2637.2, 396.5), (-2636.1, 393.8)], [(-2640.8, 397.1), (-2637.6, 396.3)], [(-2645.1, 398.6), (-2640.7, 397.6)], [(-2654.2, 400.3), (-2645.2, 398.2)]
    LK = math.dist(*K)
    xs = verteile(0.3, math.dist(*S1) - 0.2, 4)
    laden = lambda b: {0: dict(art="laden", b=b, ab=0.62, bis=3.95, form="gerade")}                       # noqa: E731
    h.front(*S1, {**A, "achsen": [e(x) for x in xs]})
    h.front(*SR, {**A, "achsen": drilling(SR)})
    h.front(*S2, {**A, "achsen": [e(1.65, je=laden(2.2))]})
    h.front(*K, {**A, "achsen": [e(LK / 2, b=1.50, je={0: dict(art="tuer", b=1.25, ab=0.55, bis=3.95, form="rund"), 1: dict(teilung="laden"), 2: dict(dach=None), 3: dict(fh=1.75)})]})
    h.front(*E2, {**A, "achsen": [e(1.85, je=laden(1.5))]})
    h.front(*ER, {**A, "achsen": drilling(ER)})
    h.front(*E1, {**A, "achsen": [e(1.4, je={0: dict(art="tuer", b=1.15, ab=0.5, bis=3.95, form="rund")}), e(3.9), e(6.4)]})

    def oben(h, s):
        for f in (E1, [S2[0], S2[1], K[0], K[1], E2[1]], S1):
            h.traufgesims(s, f, T)
        risalitkopf(h, s, ER, T, True)
        risalitkopf(h, s, SR, T, True)
        eckfeld(h, s, K, T)
        n, R, m = h.netze[s], rahmen(h, K), LK / 2          # Dachhaus über der Ecke: gelber Klinker, verputztes Giebeldreieck
        a, b, c = m - 1.35, m + 1.35, 3.4
        kiste(n, "KlinkerHonig", R, a, b, T - 0.3, T + 1.02, 0.04, c)
        dreieck = [(a, T + 1.02), (b, T + 1.02), (m, T + 2.62)]
        prisma(n, "PutzHell", R, dreieck, 0.04, c, boden=False)
        for vz, x in ((-1, a), (1, b)):
            flaeche(n, "Schiefer", [R.p(x + vz * 0.14, T + 0.88, -0.10), R.p(x + vz * 0.14, T + 0.88, c), R.p(m, T + 2.72, c), R.p(m, T + 2.72, -0.10)], st(0.42, 1.0), UP + R.u * vz)
            if s < 2:
                flaeche(n, "Rinne", [R.p(x + vz * 0.14, T + 0.78, -0.10), R.p(x + vz * 0.14, T + 0.88, -0.10), R.p(m, T + 2.72, -0.10), R.p(m, T + 2.62, -0.10)], st(0.42, 0.0), R.a)
        flaeche(n, "PutzHell", [R.p(x, y, c) for x, y in dreieck], st(0.42, 0.0), -R.a)
        freitreppe(h, s, K, m, 1.5, 0.5, 3, wangen=False)
        kellerfenster(h, s, S1, xs, 0.35)
        kellerfenster(h, s, SR, (1.45, 3.05), 0.35)
        if s < 2:
            for f, x in ((S1, 0.12), (S2, 0.10), (E2, math.dist(*E2) - 0.10)):
                r = rahmen(h, f)
                n.rohr("Rinne", [r.p(x, T - 0.4, -0.10), r.p(x, 0.0, -0.10)], 0.055, 6 if s == 0 else 4, enden=False)
    return dict(traufe=T, dach="Schiefer", steigung=0.8, rueckwand="Putz", rueckreihen=(1.25, 4.8, 8.3, 11.85), zutaten=[oben])


# Kesselsdorfer Straße 34 bis 38 und Gohliser Straße 1: geschlossene Zeile mit Türmen an beiden Enden, Erdgeschoss Läden. Fotos 17.6.2.40-040091 und -040092 vom Februar 2022 (Commons), beide
# ohne Aufschriften, dazu Straßenbilder von 2017 (KartaView). Geschosshöhen am Foto von Nr. 38 gemessen (Traufe 14,31 m), Turmhöhen nach dem DOM1
KH = 14.31


def kessels(K, T, rahmen_="Fensterweiss"):
    k = T / KH
    return dict(sockel=0.4, sockelstoff="Sockelstein", stein="Sandstein", rahmen=rahmen_, tuer="Holzrot", b=0.90, oben=T, baender=[(3.22 * k, 0.60, 0.05), (3.82 * k, 0.16, 0.16), (4.56 * k, 0.12, 0.04), (11.42 * k, 0.14, 0.06)], reihen=[
        dict(y=0.45, stoff="Quaderstein", br=0.75, fh=1.8, gewaende=None), dict(y=3.98 * k, stoff=K, br=0.74, fh=1.75, dach="gerade"),
        dict(y=7.35 * k, stoff=K, br=0.82, fh=1.78, dach="gerade"), dict(y=11.55 * k, stoff=K, br=0.08, fh=1.60, form="segment")])


LADEN = dict(art="laden", b=1.5, ab=0.38, bis=3.08)


def klinkerreihe(x0, x1, n, dreieck=(), segment=(), eg=None):
    """Achsen eines Klinkerfelds: Verdachungen im 1. Obergeschoss gerade oder als Dreieck, im 2. gerade oder geschweift"""
    aus = []
    for i, x in enumerate(verteile(x0, x1, n)):
        je = {0: (eg or {}).get(i, LADEN)}
        if i in dreieck:
            je[1] = dict(dach="dreieck")
        if i in segment:
            je[2] = dict(dach="segment")
        aus.append(e(x, je=je))
    return aus


def sandsteinfries(h, s, f, xs, x0, x1, T, halb=0.45):
    """Oberstes Geschoss: Sandstein um die Fenster bis unter das Traufgesims, dazwischen bleiben Klinkerfelder stehen"""
    if s == 2:
        return
    k = T / KH
    for x in xs:
        a, b = max(x0, x - halb - 0.34), min(x1, x + halb + 0.34)
        h.pilaster(s, *f, [(a, x - halb - 0.15, 11.6 * k, T - 0.62), (x + halb + 0.15, b, 11.6 * k, T - 0.62), (a, b, T - 0.84, T - 0.60), (x - 0.13, x + 0.13, T - 1.12, T - 0.70)], "Werkstein", 0.03)


def steinrisalit(h, s, f, x, x0, x1, T):
    """Gemeinsamer Abschluss der schmalen Steinrisalite: Rundbogen über dem obersten Fenster, geschweifter Aufsatz und Dachhäuschen mit Doppelfenster"""
    n, R = h.netze[s], rahmen(h, f)
    m = (x0 + x1) / 2
    k = [(x0 + 0.05, 0.0), (x0 + 0.05, 0.12), (x0 + 0.35, 0.18), (x0 + 0.55, 0.45), (x0 + 0.75, 0.55), (x1 - 0.75, 0.55), (x1 - 0.55, 0.45), (x1 - 0.35, 0.18), (x1 - 0.05, 0.12), (x1 - 0.05, 0.0)]
    prisma(n, "Werkstein", R, [(a, T + b) for a, b in k], -0.44, 0.45)
    if s < 2:
        kiste(n, "Sandstein", R, x0 + 0.70, x1 - 0.70, T + 0.52, T + 0.64, -0.52, 0.45)
        bogen_ = [(m + r * math.cos(w), T - 1.75 + r * math.sin(w)) for r in (1.12,) for w in [math.pi - i * math.pi / 10 for i in range(11)]]
        for a, b in zip(bogen_, bogen_[1:]):
            h.feld(s, *f, ([(a[0], a[1] - 0.03), (b[0], b[1] - 0.03)], [(a[0], a[1] + 0.05), (b[0], b[1] + 0.05)]), "Sandstein", 0.05)
    h.gaube(s, *f, x, T + 0.72, 1.45, 1.12, t=0.10, stein="Sandstein", stoff="Schiefergrat", giebel=False, doppel=True, rahmen=h.a.get("gaubenrahmen", "Fensterweiss"), tief=2.4)


def turmrisalit(h, s, f, xm, T, halb, hoch, K, y=None):
    """Rundgiebel über dem Turmrisalit mit steinerner Bogenleiste"""
    bg = [(xm - halb, 0.0), (xm - halb, 0.35)] + [(xm + halb * 0.94 * math.cos(math.pi - i * math.pi / 12), 0.4 + (hoch - 0.4) * math.sin(i * math.pi / 12)) for i in range(1, 12)] + [(xm + halb, 0.35), (xm + halb, 0.0)]
    h.giebel(s, *f, bg, K, y=y, t=-0.10, kante=0.26)


def innenpunkt(f, x, tief):
    """Punkt tief Meter hinter der Front f bei x Metern"""
    u = np.subtract(f[1], f[0]) / math.dist(*f)
    return tuple(np.asarray(f[0]) + u * x + np.array([u[1], -u[0]]) * tief)


def richtung(f):
    return math.degrees(math.atan2(-(f[1][1] - f[0][1]), f[1][0] - f[0][0]))


def glockenstube(h, s, ort, y, halb, hoch, f, stoff="Schiefergrat"):
    """Offenes Türmchen mit drei schmalen Öffnungen je Seite, ausgerichtet nach der Front f"""
    n, c = h.netze[s], h.lokal(ort)
    u = np.subtract(f[1], f[0]) / math.dist(*f)
    q = np.array([-u[1], u[0]])
    pfosten = {(a, b) for a in (-1, 1) for b in ((-1, -0.36, 0.36, 1) if s < 2 else (-1, 1))}
    for a, b in pfosten | {(b, a) for a, b in pfosten}:
        p = c + u * a * (halb - 0.09) + q * b * (halb - 0.09)
        n.quader(stoff, (p[0], y + hoch / 2, p[1]), (0.18, hoch, 0.18), (u[0], 0, u[1]))
    for yy, d_ in ((y + hoch - 0.10, 0.20), (y + 0.09, 0.18)):
        n.quader(stoff, (c[0], yy, c[1]), (2 * halb, d_, 2 * halb), (u[0], 0, u[1]))


def markise(h, s, f, x0, x1, y, tief, fall, streifen=26, farben=("PutzHell", "Holzrot")):
    """Ausgestellte Markise mit Streifen und kurzem Behang"""
    n, R = h.netze[s], rahmen(h, f)
    k = streifen if s == 0 else 1
    for i in range(k):
        a, b = x0 + (x1 - x0) * i / k, x0 + (x1 - x0) * (i + 1) / k
        mat = farben[i % 2]
        flaeche(n, mat, [R.p(a, y, 0.0), R.p(b, y, 0.0), R.p(b, y - fall, -tief), R.p(a, y - fall, -tief)], st(0.5, 0.0), UP)
        flaeche(n, mat, [R.p(a, y - fall, -tief), R.p(b, y - fall, -tief), R.p(b, y - fall - 0.28, -tief), R.p(a, y - fall - 0.28, -tief)], st(0.5, 0.0), R.a)
    flaeche(n, farben[0], [R.p(x0, y - 0.03, 0.0), R.p(x1, y - 0.03, 0.0), R.p(x1, y - fall - 0.03, -tief), R.p(x0, y - fall - 0.03, -tief)], st(0.5, 0.0, 0.7), -UP)


@haus("DRoD")
def gohliser1(h):
    """Gohliser Straße 1, Ecke Kesselsdorfer Straße. Foto 17.6.2.40-040091 (2022), Straßenbild von 2017 von Südosten; Achsen an der Gohliser Straße hinter dem Turm angenommen"""
    T = h.traufe
    K = "KlinkerHonig"
    A = kessels(K, T)
    k = T / KH
    S, E, O = [(-2353.9, 725.8), (-2339.0, 715.8)], [(-2339.0, 715.8), (-2337.9, 712.7)], [(-2337.9, 712.7), (-2342.6, 697.7)]
    LS, LE, LO = (math.dist(*x) for x in (S, E, O))
    ris = {0: dict(LADEN, b=2.2), 1: dict(dach="dreieck")}
    xs = verteile(3.75, LS - 3.3, 5)
    eg = {**{i: dict(b=0.85) for i in range(3)}, 3: dict(art="-"), 4: dict(art="-")}
    h.front(*S, {**A, "achsen": [e(1.85, b=1.0, je=ris)] + klinkerreihe(3.75, LS - 3.3, 5, (2,), (1, 2, 3), eg) + [e((xs[3] + xs[4]) / 2, je={0: dict(LADEN, b=2.75), **{g: dict(art="-") for g in (1, 2, 3)}}), e(LS - 1.7, je={0: dict(LADEN, b=2.0), 1: dict(dach="dreieck")})],
                 "felder": [(0.0, 3.7, {"wand": "Werkstein"}), (3.7, LS, {})], "lisenen": [(LS - 3.3, LS - 2.95, 4.0 * k, T)]})
    blk = dict(art="balkon", bb=LE - 0.5, bt=0.95, b=0.95, gitter="Gusseisen", form="gerade")
    h.front(*E, {**A, "achsen": [e(LE / 2, b=0.95, je={0: dict(art="tuer", b=1.05, ab=0.35, bis=3.05), 1: blk, 2: dict(blk, dach="dreieck"), 3: dict(form="gerade", dach="dreieck", fh=1.5)})],
                 "lisenen": [(0.0, 0.4, 4.0 * k, T), (LE - 0.4, LE, 4.0 * k, T)]})
    xo = verteile(3.4, LO - 0.4, 5)
    h.front(*O, {**A, "achsen": [e(1.55, je={0: LADEN, 1: dict(dach="dreieck")})] + klinkerreihe(3.4, LO - 0.4, 5, (1, 3), (0, 2, 4), {0: dict(b=0.9), 1: dict(b=0.9), 2: dict(art="tuer", b=1.3, ab=0.3, bis=3.05), 3: dict(b=0.9), 4: dict(b=0.9)}),
                 "lisenen": [(3.0, 3.35, 4.0 * k, T)]})

    def oben(h, s):
        n = h.netze[s]
        h.traufgesims(s, [S[0], S[1], O[0], O[1]], T)
        sandsteinfries(h, s, S, xs, 3.75, LS - 3.35, T)
        sandsteinfries(h, s, O, xo, 3.4, LO, T)
        steinrisalit(h, s, S, 1.85, 0.0, 3.7, T)
        if s < 2:                                 # weißer Schriftstreifen über den Läden, leer
            h.pilaster(s, *S, [(0.1, LS - 0.05, 3.28 * k, 3.78 * k)], "PutzHell", 0.065)
        g = h.turm(s, S, E, O, 3.2, 3.2, 2.35, K, first=0.45, dach="Schiefer", ueber=0.3, fenster=[(0.72, 0.42, 1.55, "segment"), None, (0.72, 0.42, 1.55, "segment")])
        for f, x0, x1 in ((S, LS - 3.2, LS), (O, 0.0, 3.2)):                 # Steinrahmen des Turmgeschosses um die Klinkerfelder
            h.pilaster(s, *f, [(x0, x0 + 0.42, T + 0.1, T + 2.35), (x1 - 0.42, x1, T + 0.1, T + 2.35), (x0, x1, T + 1.85, T + 2.35)], "Werkstein", 0.03)
        h.traufgesims(s, [g[4], g[0], g[1], g[2], g[3], g[4]], T + 2.4, vor_=0.28, rinne=False)
        w, m = richtung(E), innenpunkt(E, LE / 2, LE / 2 + 0.3)
        h.helm(s, m, T + 2.3, [(LE / 2 - 0.04, 0.0), (LE / 2 - 0.04, 1.15)], 4, w, "Werkstein", False)
        h.giebel(s, *E, [(0.05, 3.4), (LE - 0.05, 3.4)], "Werkstein", [(LE / 2 - 0.46, 0.72, T + 0.45, T + 1.6), (LE / 2 + 0.46, 0.72, T + 0.45, T + 1.6)], t=-0.2, kante=0.12)
        if s < 2:                                 # Bogenfeld mit rundem Relief, das Motiv ist nicht nachgebildet
            halb = lambda r, y0, hoch: [(LE / 2 - r * math.cos(i * math.pi / 10), y0 + hoch * math.sin(i * math.pi / 10)) for i in range(11)]      # noqa: E731
            h.feld(s, *E, ([(LE / 2 - 1.05, T + 1.85), (LE / 2 + 1.05, T + 1.85)], halb(1.05, T + 1.85, 1.15)), "Sockelstein", 0.225)
            h.feld(s, *E, (halb(0.42, T + 2.35, -0.42), halb(0.42, T + 2.35, 0.42)), "Sandstein", 0.26)
        h.helm(s, m, T + 3.4, [(LE / 2, 0.0), (LE / 2 + 0.28, 0.12), (LE / 2 + 0.28, 0.26)], 4, w, "Sandstein", False)
        h.helm(s, m, T + 3.62, [(1.95, 0.0), (1.62, 0.30), (1.60, 0.55), (1.94, 1.0), (2.0, 1.35), (1.74, 1.85), (1.12, 2.40), (0.68, 3.0), (0.38, 3.75), (0.18, 4.55), (0.05, 5.4)], 8, w, spitze=1.0)
        if s < 2:
            for x in (6.6, 13.2):                 # Schornsteine hinter dem First
                p = h.lokal(innenpunkt(S, x, 4.9))
                n.quader("KlinkerDunkel", (p[0], T + 3.7, p[1]), (0.75, 1.6, 0.5), (0.83, 0, -0.56))
    return dict(traufe=T, dach="Schiefer", gaubenrahmen="Fensterdunkel", rueckreihen=(0.5, 4.0, 7.4, 10.9), zutaten=[oben])


@haus("CWsh")
def kesselsdorfer34(h):
    """Kesselsdorfer Straße 34. Foto 17.6.2.40-040091 (2022), Straßenbild von 2017 von Südosten"""
    T = h.traufe
    A = kessels("KlinkerZiegel", T, "Fensterdunkel")
    S = [(-2362.2, 731.4), (-2354.2, 725.9)]
    L = math.dist(*S)
    h.front(*S, {**A, "achsen": klinkerreihe(0.1, L - 0.1, 5, (2,), (1, 2, 3), {2: dict(art="tuer", b=1.35, ab=0.2, bis=3.05)})})

    def oben(h, s):
        h.traufgesims(s, S, T)
        sandsteinfries(h, s, S, verteile(0.1, L - 0.1, 5), 0.0, L, T)
        if s < 2:
            h.pilaster(s, *S, [(0.05, L - 0.05, 3.28 * T / KH, 3.78 * T / KH)], "PutzHell", 0.065)
    return dict(traufe=T, dach="Schiefer", rueckreihen=(0.5, 4.0, 7.4, 10.9), zutaten=[oben])


@haus("G53r")
def kesselsdorfer36(h):
    """Kesselsdorfer Straße 36. Foto 17.6.2.40-040092 (2022, westlicher Risalit mit Tür), Straßenbilder von 2017 und 2022; der Turm mit der offenen Laterne steht über dem östlichen Risalit"""
    T = h.traufe
    A = kessels("KlinkerZiegel", T)
    k = T / KH
    W, R = [(-2380.9, 735.9), (-2368.3, 734.0)], [(-2368.2, 734.1), (-2362.3, 731.6)]
    LW, LR = math.dist(*W), math.dist(*R)
    m = LR / 2
    xs = verteile(3.95, LW - 0.1, 4)
    h.front(*W, {**A, "achsen": [e(1.95, b=1.12, je={0: dict(art="tuer", b=2.0, ab=0.15, bis=2.9), 1: dict(dach="dreieck")})] + klinkerreihe(3.95, LW - 0.1, 4, (1, 2), (1, 2), {i: dict(LADEN, b=1.6) for i in range(4)}),
                 "felder": [(0.0, 3.8, {"wand": "Werkstein"}), (3.8, LW, {})]})
    h.front(*R, {**kessels("Werkstein", T, "Fensterdunkel"), "oben": T + 1.1, "achsen": [e(m, b=1.0, b2=0.74, drilling=True, luft=0.25, je={0: dict(LADEN, b=3.9), 3: dict(form="rund", fh=2.1)})],
                 "lisenen": [(0.0, 0.55, 4.0 * k, T + 1.1), (LR - 0.55, LR, 4.0 * k, T + 1.1)]})

    def oben(h, s):
        h.traufgesims(s, W, T)
        sandsteinfries(h, s, W, xs, 3.95, LW, T)
        steinrisalit(h, s, W, 1.95, 0.05, 3.85, T)
        felder_unter(h, s, R, m, (4.0 * k, 7.4 * k), 1.7)
        turmrisalit(h, s, R, m, T, LR / 2 - 0.12, 1.75, "Werkstein", T + 1.1)
        for x in (0.0, LR - 0.35):                # Seiten des Risalits über der Traufe
            kiste(h.netze[s], "Werkstein", rahmen(h, R), x, x + 0.35, T - 0.3, T + 1.12, 0.02, 1.0)
        w, c = richtung(R), innenpunkt(R, m, 3.3)
        h.helm(s, c, T - 0.3, [(2.85, 0.0), (2.85, 1.9)], 4, w, "KlinkerZiegel", False)
        h.helm(s, c, T + 1.6, [(2.85, 0.0), (3.1, 0.12), (3.1, 0.25)], 4, w, "Sandstein", False)
        h.helm(s, c, T + 1.85, [(3.12, 0.0), (2.55, 0.7), (1.95, 1.7), (1.35, 3.1)], 4, w)
        h.laterne(s, c, T + 4.9, 1.12, 1.35, w, "Schiefergrat")
        h.helm(s, c, T + 6.2, [(1.55, 0.0), (1.5, 0.12), (1.05, 0.75), (0.5, 1.65), (0.08, 2.35)], 4, w, spitze=1.1)
    return dict(traufe=T, dach="Schiefer", rueckreihen=(0.5, 4.0, 7.4, 10.9), zutaten=[oben])


@haus("GJLs")
def kesselsdorfer38(h):
    """Kesselsdorfer Straße 38 (1904). Foto 17.6.2.40-040092 (2022): ganze Straßenfront mit Turm, ohne Aufschriften; Maskenkopf und Relief nur als glatte Steine. Straßenbilder von 2017; Westseite nach der Straßenseite angenommen"""
    T = h.traufe
    K, O = "KlinkerHonig", 17.0                      # O: Hauptgesims des Turms
    A = kessels(K, T)
    W, TS, S = [(-2393.7, 727.8), (-2392.3, 737.8)], [(-2392.3, 737.8), (-2387.1, 737.0)], [(-2387.1, 736.8), (-2380.9, 735.9)]
    LW, LT, LS = (math.dist(*x) for x in (W, TS, S))
    m = LT / 2
    blk = dict(art="balkon", bb=3.55, bt=0.95, gitter="Gittergrau", form="gerade", dach=None)
    leer = lambda *g: {i: dict(art="-") for i in g}                                                      # noqa: E731
    h.front(*W, {**A, "achsen": [e(x, je={0: dict(b=0.95)}) for x in verteile(0.4, LW - 4.6, 2)] + [e(LW - 2.6, je={0: LADEN})], "lisenen": [(LW - 5.0, LW - 4.65, 4.0, T)]})
    front = {0: "Ladengrau", "sockel": "Ladengrau"}
    h.front(*TS, {**A, "oben": O, "reihen": [*A["reihen"], dict(y=14.35, stoff=K, br=0.25, fh=1.85, form="segment")], "felder": [(0.0, LT, front)],
                  "achsen": [e(m, b=0.66, b2=0.53, luft=0.28, drilling=True, je={0: dict(art="-"), 1: blk, 2: blk, 3: dict(form="rund")})], "lisenen": [(0.0, 0.5, 4.0, O), (LT - 0.5, LT, 4.0, O)]})
    h.front(*S, {**A, "felder": [(0.0, LS, front)], "achsen": [d(1.31, b=0.78, je={0: dict(LADEN, b=2.4, ab=0.15), 1: dict(dach="segment")}), e(4.38, je={0: dict(LADEN, b=2.6)})]})

    def oben(h, s):
        n = h.netze[s]
        h.traufgesims(s, S, T)
        h.traufgesims(s, W, T)
        sandsteinfries(h, s, S, [1.31], 0.1, LS, T, 0.89)
        sandsteinfries(h, s, S, [4.38], 0.1, LS, T)
        w, c = richtung(TS), innenpunkt(TS, m, 2.72)
        h.helm(s, innenpunkt(TS, m, 2.98), T - 0.3, [(2.60, 0.0), (2.60, O - T + 0.3)], 4, w, K, False)          # hinter den Fenstern des Turmgeschosses
        h.pilaster(s, *TS, [(m - 1.20, m + 1.20, 13.55, 14.45)], "Werkstein", 0.05)                      # Platte mit Jahreszahl, glatt
        h.pilaster(s, *TS, [(m - 1.28, m - 1.12, 11.6, 16.5), (m + 1.12, m + 1.28, 11.6, 16.5), (0.0, LT, 16.55, O)], "Werkstein", 0.03)
        for x in (0.25, LT - 0.25):               # Kämpfergesimse der Eckpfeiler
            h.pilaster(s, *TS, [(x - 0.42, x + 0.42, 14.02, 14.16), (x - 0.52, x + 0.52, 14.16, 14.32)], "Sandstein", 0.28)
        if s < 2:
            verdachung(n, rahmen(h, TS), "dreieck", m - 1.30, m + 1.30, 10.02, "Sandstein", s)
        bg = [(0.0, 0.0), (0.0, 0.10), (0.62, 0.14)] + [(m + (m - 0.62) * math.cos(math.pi - i * math.pi / 10), 0.14 + 0.72 * math.sin(i * math.pi / 10)) for i in range(1, 10)] + [(LT - 0.62, 0.14), (LT, 0.10), (LT, 0.0)]
        h.giebel(s, *TS, bg, "Werkstein", y=O, t=-0.10, kante=0.24, dicke=0.5)
        if s < 2:
            h.pilaster(s, *TS, [(m - 0.24, m + 0.24, 16.35, 17.75)], "Sandstein", 0.26)                  # Schlussstein, im Original ein Kopf
        h.helm(s, c, O - 0.05, [(2.60, 0.0), (2.85, 0.10), (2.85, 0.20)], 4, w, "Sandstein", False)
        h.helm(s, c, O + 0.14, [(2.85, 0.0), (2.18, 0.70), (1.72, 1.55), (1.42, 2.65), (1.24, 4.15)], 4, w)
        h.helm(s, c, O + 4.25, [(1.30, 0.0), (1.30, 0.22)], 4, w, "Schiefergrat", False)
        glockenstube(h, s, c, O + 4.45, 1.0, 1.20, TS)
        h.helm(s, c, O + 5.62, [(1.32, 0.0), (1.28, 0.12), (1.0, 0.36), (0.96, 0.75), (0.84, 1.10), (0.20, 1.24)], 4, w)
        for vz in (-0.5, 0.5):                    # zwei Knäufe auf dem First, hintereinander
            h.helm(s, innenpunkt(TS, m, 2.72 + vz), O + 6.75, [(0.14, 0.0), (0.05, 0.35), (0.11, 0.52), (0.04, 0.75), (0.015, 1.35)], 4, w, "Schiefergrat", False)
        h.gaube(s, *S, 1.31, T + 0.42, 1.55, 1.0, t=0.35, stein="Sandstein", stoff="Schiefergrat", giebel=False, doppel=True)
        h.gaube(s, *S, 4.25, T + 0.42, 0.68, 1.0, t=0.35, stein="Sandstein", stoff="Schiefergrat", giebel=False)
        markise(h, s, S, 0.05, LS - 0.05, 3.55, 1.25, 0.85)
    return dict(traufe=T, dach="Schiefer", rueckwand="Putz", rueckreihen=(0.5, 4.0, 7.4, 10.9), zutaten=[oben])


haus("Grumbacher37", ort=(-2600.0, 417.0), hn="37")(grumbacher37)
haus("Conertplatz1", ort=(-2596.0, 434.0), hn="1")(conertplatz1)
HAEUSER.update({k: ([g], "408_5654", fn) for k, (g, fn) in NEUBAUTEN.items()})
HAEUSER.update({k: ([q if q.startswith("DESNAT") else "DESNATPU1000" + q for q in g], k_, fn) for k, (g, k_, fn) in {**FOTOS22, **NACHBARN, **KESSEL, **ECKEN, **GESCHAEFT, **WERNER, **PLATZ, **RENNER, **BRAUNSDORFER, **BURGKSTRASSE, **BURGK15, **BURGK13, **BURGK1, **ZEILE, **SUED, **G35, **L25, **L23, **G20, **G26, **G19, **H4, **B6, **K33, **K57, **K59, **K60, **K72, **W38, **B4, **B8, **GOHLISER16, **GOHLISER18, **GOHLISER23, **KITA, **DOPPELHAUS}.items()})


def manifest():
    """MANIFEST.json: Herkunft je Datei, Dreiecke und Werkstoffe aus den fertigen Modellen gelesen"""
    osm = "OpenStreetMap: ODbL 1.0. GeoSN: Datenlizenz Deutschland Namensnennung 2.0"
    liste = [{"file": ", ".join(sorted(f for f in os.listdir(ZIEL) if f.startswith("haeuser_") and f.endswith(".json"))), "inhalt": "Neubauten, abgerissene Häuser und entfallene Bäume je Kachel", "script": "tools/loebtau/nord/neubau.py",
              "quellen": "Grundrisse und Geschosszahlen: OpenStreetMap. Höhen und Staffelgeschosse: GeoSN, Oberflächenmodell DOM1. " + osm, "annahme": "Wandfarbe und Fensterform der Neubauten"},
             {"file": "aussehen.json, modelle.json", "inhalt": "Vorgaben für den Fassadenbau je Haus und Verzeichnis der eigenen Modelle", "script": "tools/loebtau/nord/haeuser.py", "quellen": "nach frei lizenzierten Fotos und Orthophotos der Landeshauptstadt Dresden beschrieben, keine Bilder enthalten", "annahme": "Rückseiten; Merkmale, die auf den Fotos nicht zu sehen sind, bleiben weg"}]
    for kurz, (_, _, fn) in sorted(HAEUSER.items()):
        pfad = os.path.join(ZIEL, f"haus_{kurz}.glb")
        if not os.path.exists(pfad):
            continue
        with open(pfad, "rb") as f:
            kopf = f.read(20)
            g = json.loads(f.read(int.from_bytes(kopf[12:16], "little")))
        liste.append({"file": f"haus_{kurz}.glb", "bau": " ".join(fn.__doc__.split()),
                      "tris": {m["name"].split("_")[-1]: sum(g["accessors"][q["indices"]]["count"] for q in m["primitives"]) // 3 for m in g["meshes"]},
                      "materials": sorted(m["name"] for m in g["materials"]), "script": "tools/loebtau/nord/haeuser.py",
                      "quellen": "Umriss und Ansichten nach Orthophotos der Landeshauptstadt Dresden 2021 und 2025/26 nachgebaut, Lage OpenStreetMap (ODbL 1.0), Höhen DOM1: © GeoSN, dl-de/by-2-0; keine Bilder enthalten" if kurz in NEUBAUTEN else
                      "Grundriss und Dach LoD2, Höhen DOM1: © GeoSN, dl-de/by-2-0; Ansichten nach den hier oder im Skript des Hauses genannten Belegen nachgebaut (Fotos bei Wikimedia Commons, Straßenbilder bei KartaView, Orthophotos der Landeshauptstadt Dresden), keine Bilder enthalten",
                      "annahme": "Fenster außerhalb der Südfront, Hauseingänge, Tiefe der Loggien" if kurz in NEUBAUTEN else "Fenster der Rückseiten und Hofwände, deren Stoff nur wo im Orthophoto 2021 oder 2025/26 sichtbar"})
    with open(os.path.join(ZIEL, "MANIFEST.json"), "w") as f:
        json.dump(liste, f, indent=1, ensure_ascii=False)


def main():
    tiles, nur = sys.argv[1], sys.argv[2:]
    m = lp.Map(tiles)
    boden = lambda x, z: m.ground(x, z)                                                     # noqa: E731
    alle = {}
    os.makedirs(ZIEL, exist_ok=True)
    pfad = os.path.join(ZIEL, "modelle.json")
    verzeichnis = json.load(open(pfad)) if os.path.exists(pfad) else {}
    for kurz, (gids, kachel, fn) in HAEUSER.items():
        if nur and kurz not in nur:
            continue
        if kachel not in alle:
            alle[kachel] = karte(tiles, kachel)
        if isinstance(gids, tuple):
            gids = [kennung(alle[kachel], gids)]
        teile = [b for b in alle[kachel] if b["gid"] in gids]
        if kurz in NEUBAUTEN:                     # steht nicht in der Karte: Teile aus dem Nachtrag von neubau.py
            teile = [b for b in json.load(open(os.path.join(ZIEL, f"haeuser_{kachel}.json"), encoding="utf-8"))["teile"] if b["gid"] in gids]
        h = (Neubau if kurz in NEUBAUTEN or kurz in FLACHBAUTEN else Haus)(teile, boden, {})
        bb = h.umriss.buffer(4).bounds
        h.a = {"nachbarn": unary_union([Polygon(b["rings"][0]).buffer(0) for b in alle[kachel] if b["gid"] not in gids and b["eave"] > 7.0 and lp.cut(b["_bb"], bb)])}
        h.a.update(fn(h))
        h.traufe = h.a.get("traufe", h.traufe)
        netze = h.bauen()
        ort = [float(h.ort[0]), round(h.ref, 3), float(h.ort[1])]
        print("   ", kurz, "Traufe %.2f" % h.traufe, "Fronten", [(tuple(np.round(p, 1).tolist()), tuple(np.round(q, 1).tolist()), round(math.dist(p, q), 1)) for p, q, _ in h.fronten])
        schreibe(os.path.join(ZIEL, f"haus_{kurz}.glb"), netze, {"ort": ort, "gids": gids, "kachel": kachel})
        verzeichnis.setdefault(kachel, [])[:] = [e_ for e_ in verzeichnis.get(kachel, []) if e_["datei"] != f"haus_{kurz}"] + [{"datei": f"haus_{kurz}", "ort": ort, "weg": gids}]
    looks = {}                                    # Aussehen der übrigen belegten Häuser
    for adresse, q in json.load(open(os.path.join(HIER, "aussehen.json"))).items():
        if adresse == "_":
            continue
        k = q.get("kachel", "408_5654")
        if k not in alle:
            alle[k] = karte(tiles, k)
        print("  ", adresse)
        g = q.get("gid") or kennung(alle[k], (*q["ort"], adresse.split()[-1]))
        if g:
            looks[g] = q["look"]
    with open(os.path.join(ZIEL, "aussehen.json"), "w") as f:
        json.dump(looks, f, indent=1)
    with open(os.path.join(ZIEL, "modelle.json"), "w") as f:
        json.dump({k: sorted(l, key=lambda e_: e_["datei"]) for k, l in sorted(verzeichnis.items())}, f, indent=1)
    manifest()


if __name__ == "__main__":
    main()
