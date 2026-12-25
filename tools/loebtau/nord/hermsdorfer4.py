"""Hermsdorfer Straße 4 und 6: spiegelbildliches Doppelhaus der Zwischenkriegszeit hinter der Burgkstraße, je drei Geschosse unter einem gemeinsamen steilen Ziegeldach.

Kein freies Straßenfoto. Belegt nach Orthophotos 2009 bis 2025 (entzerrt, etwa 0,4 m genau), LoD2 und DOM1: Umriss, Dachform und Höhen, weißer Putz, Fensterachsen der Süd- und Nordseite, versetzte Treppenhausfenster über dem
Eingang auf der Nordseite, alle Gauben, das gemeinsame Blechdach der breiten Südgaube, Schornsteine mit Laufsteg. ANNAHME: Fenster der Giebelseiten, Fensterteilung, Haustür, Sockel, Fenster in der breiten Gaube.
"""
import math

from bau import eck, wand
from fotos22 import kellerfenster
from haus import R0, UP, e, flaeche, kiste, rahmen, scheibe, st
from kessel import schornstein
from nachbarn import fallrohre

T, K, Z = 11.20, "Putzweiss", "Biberschwanz"
STEIG = 4.21 / 6.12                               # Neigung des oberen Dachs nach dem LoD2, an der Wand gedacht 12,90 m hoch


def rundgaube(h, s, f, x, b, doppel):
    """Gaube mit flachem Bogen und Ziegeldach"""
    n, R, t, w, o = h.netze[s], rahmen(h, f), 0.22, b / 2 + 0.2, T + 0.80 + 1.05 + 0.12
    h.gaube(s, *f, x, T + 0.80, b, 1.05, t=t, tief=2.0, stoff=Z, stein=K, giebel=False, doppel=doppel, kopf=0.12, teilung="hoch")
    k, stich = (8, 5, 3)[s], 0.17 * w + 0.12
    P = [(x + (w + 0.12) * math.cos(math.pi - math.pi * i / k), o - 0.03 + stich * math.sin(math.pi * i / k)) for i in range(k + 1)]
    n.vieleck(K, [R.p(a, y, t - 0.01) for a, y in P], st(0.45, 0.0), None, R.a)
    for (a, y), (c, z) in zip(P, P[1:]):
        flaeche(n, Z, [R.p(a, y + 0.03, t - 0.16), R.p(c, z + 0.03, t - 0.16), R.p(c, z + 0.03, t + 2.6), R.p(a, y + 0.03, t + 2.6)], st(0.42, 1.0), UP)
        if s < 2:
            n.vieleck("Eisengrau", [R.p(a, y - 0.05, t - 0.16), R.p(c, z - 0.05, t - 0.16), R.p(c, z + 0.03, t - 0.16), R.p(a, y + 0.03, t - 0.16)], st(0.45, 0.0), None, R.a)


def breitgaube(h, s, f, x0, x1, xs, zu):
    """Breite Schleppgaube mit Blechdach; zu: Seite (0 links, 1 rechts), die am Nachbarhaus weiterläuft"""
    n, R, t, y1, tief = h.netze[s], rahmen(h, f), 0.30, 13.22, 2.45
    lo = [eck(a, a + 0.62, T + 1.14, T + 1.90) for x in xs for a in (x - 0.66, x + 0.04)]
    wand(n, K, R, [(x0, T + 0.6), (x1, T + 0.6)], [(x0, y1), (x1, y1)], lo, st(0.45, 0.0), t)
    for i, o in enumerate(lo):
        scheibe(n, R0(R, t), o, s, "Fensterweiss", (i, x0, h.ort[0]), "hoch", tief=0.10 if s < 2 else -0.003)
    y2 = 12.90 + STEIG * tief + 0.03
    a, b = (x0 - (0.0 if zu == 0 else 0.15)), (x1 + (0.0 if zu == 1 else 0.15))
    flaeche(n, "Blechgrau", [R.p(a, y1 + 0.05, t - 0.22), R.p(b, y1 + 0.05, t - 0.22), R.p(b, y2, tief), R.p(a, y2, tief)], st(0.45, 1.0), UP)
    if s < 2:
        kiste(n, "Blechgrau", R, a, b, y1 - 0.08, y1 + 0.04, t - 0.22, t)
    x, vz = (x1, 1) if zu == 0 else (x0, -1)
    flaeche(n, "Blechgrau", [R.p(x, T + 0.6, t), R.p(x, y1 + 0.05, t), R.p(x, y2, tief), R.p(x, 13.45, 0.85)], st(0.45, 1.0), R.u * vz)


def _haus(h, S, N, G, xs, xn, tor, gs, gn, xg, gg, breit, zu, kamin, rohr):
    """S, N, G: Süd-, Nord- und Giebelfront; xs, xn, xg Fensterachsen; tor Treppenhausachse; gs, gn, gg Gauben; breit: Strecke und Fenster der breiten Gaube; kamin: Lage auf der Südfront"""
    A = dict(sockel=0.95, sockelstoff="Putzgrau", stein=K, rahmen="Fensterweiss", tuer="Holzbraun", teilung="T", b=1.34, oben=T,
             reihen=[dict(y=y, stoff=K, br=0.92, fh=fh, gw=0.0, gewaende=None) for y, fh in ((0.95, 1.62), (4.35, 1.62), (7.65, 1.60))])
    treppe = {0: dict(art="tuer", b=1.15, ab=0.30, bis=2.75), 1: dict(b=1.10, br=-0.45, fh=1.55), 2: dict(b=1.10, br=-0.45, fh=1.55)}
    fronten = [(S, dict(A, achsen=[e(x) for x in xs])), (N, dict(A, achsen=[e(x) for x in xn] + [e(tor, je=treppe)])), (G, dict(A, achsen=[e(x, b=1.10) for x in xg]))]
    for f, a in ([fronten[0], fronten[2], fronten[1]] if zu == 0 else [fronten[1], fronten[2], fronten[0]]):
        h.front(*f, a)
    zug = [S[0], S[1], N[0], N[1]] if zu == 0 else [N[0], N[1], S[0], S[1]]

    def oben(h, s):
        h.traufgesims(s, zug, T, K, vor_=0.38, hoch=0.26)
        for f, xx in ((S, xs), (N, xn), (G, xg)):
            kellerfenster(h, s, f, xx, 0.30, 0.80, 0.42)
            if s < 2:                             # schmale Fensterbänke
                h.pilaster(s, *f, [(x - 0.74, x + 0.74, y + 0.84, y + 0.92) for x in xx for y in (0.95, 4.35, 7.65)], "Putzgrau", 0.07)
        for f, liste in ((S, gs), (N, gn), (G, gg)):
            for x, b in liste:
                rundgaube(h, s, f, x, b, b > 1.2)
        breitgaube(h, s, S, *breit, zu)
        schornstein(h, s, S, kamin, 8.0, 15.2, 19.3, b=0.62, t=0.95, stoff="PutzHell")
        R, L = rahmen(h, S), math.dist(*S)
        if s < 2:
            kiste(h.netze[s], "Gittergrau", R, *((0.0, kamin) if zu == 0 else (kamin, L)), 16.72, 16.78, 6.75, 7.10)          # Laufsteg der Schornsteine
        fallrohre(h, s, N, (rohr,), T)
        fallrohre(h, s, S, (0.10, L - 0.10) if zu == 0 else (0.10,), T)            # an der gemeinsamen Hauswand nur ein Rohr
    return dict(traufe=T, dach=Z, mansardstoff=Z, rueckwand=K, rueckreihen=(0.95, 4.35, 7.65), zutaten=[oben])


def hermsdorfer4(h):
    """Hermsdorfer Straße 4: östliche Hälfte des Doppelhauses, weißer Putz, drei Geschosse, steiles Ziegeldach. Nach Orthophotos 2009 bis 2025, LoD2 und DOM1.
    ANNAHME: Fenster der Ostseite, Fensterteilung, Haustür, Sockel, Fenster in der breiten Südgaube"""
    sw, se, ne, nw = (-2343.66, 434.01), (-2328.31, 430.36), (-2331.16, 418.45), (-2346.50, 422.11)
    return _haus(h, [sw, se], [ne, nw], [se, ne], xs=(1.6, 5.2, 8.9, 12.6), xn=(2.1, 4.8, 11.4, 14.2), tor=8.0, gs=((8.75, 1.35), (12.35, 1.35)), gn=((3.8, 2.0), (8.1, 0.9), (13.0, 2.0)),
                 xg=(3.4, 8.2), gg=((3.4, 1.35), (8.2, 1.35)), breit=(0.0, 7.45, (1.7, 5.2)), zu=0, kamin=2.3, rohr=6.3)


def hermsdorfer6(h):
    """Hermsdorfer Straße 6: westliche Hälfte des Doppelhauses, weißer Putz, drei Geschosse, steiles Ziegeldach. Nach Orthophotos 2009 bis 2025, LoD2 und DOM1.
    ANNAHME: Fenster der Westseite, Fensterteilung, Haustür, Sockel, Fenster in der breiten Südgaube"""
    sw, se, ne, nw = (-2358.53, 437.56), (-2343.66, 434.01), (-2346.50, 422.11), (-2361.36, 425.65)
    return _haus(h, [sw, se], [ne, nw], [nw, sw], xs=(2.5, 6.0, 9.6, 13.3), xn=(1.4, 4.4, 10.8, 13.7), tor=7.7, gs=((2.3, 1.35), (5.9, 1.35)), gn=((3.1, 2.0), (7.8, 0.9), (12.5, 2.0)),
                 xg=(4.1, 8.8), gg=((4.1, 1.35), (8.8, 1.35)), breit=(7.1, 15.28, (9.7, 13.3)), zu=1, kamin=11.3, rohr=9.3)


H4 = {"FBkj": (["FBkj"], "408_5654", hermsdorfer4), "GCA0": (["GCA0"], "408_5654", hermsdorfer6)}
