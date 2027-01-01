"""Rehefelder Straße 30, Eckhaus von 1897 gegenüber von Nr. 23.

Belegt: Grundriss und Dach LoD2, Ansicht beider Straßenseiten nach dem freien Foto „Dresden, Rehefelder Straße 30“ (Reihe 17.6.2.40-020380, 2022, Wikimedia Commons): honiggelber Klinker mit
  roten Bändern, Erdgeschoss aus Sandsteinquadern, um ein Geschoss höherer Eckbau mit zwei Balkonen und Ziergiebel, grüne Fenster und Türen, Gauben mit spitzen Ziegelhelmen, rotes Dach.
ANNAHME: Hofseite, Zahl der Gauben zur Querstraße, Schmuck vereinfacht. Jahreszahl, Schilder und Schmierereien fehlen mit Absicht.
"""
import math

from grundlage import innenpunkt, richtung, ziegelbaender
from bau import st
from fotos22 import kellerfenster
from haus import auf, d, e, oeffnung, rahmen
from nachbarn import fallrohre

GIDS = ["BBTi"]
KACHEL = "410_5658"


def rehefelder30(h):
    """Rehefelder Straße 30: Eckhaus aus gelbem Klinker mit erhöhtem Eckbau, siehe rehefelder30.py"""
    T, K, STEIN, GRUEN, B = h.traufe, "KlinkerHonig", "Sandstein", "Fenstergruen", 4.0
    NW, C1, C2, SO = (-663.64, -3201.33), (-665.98, -3180.36), (-663.68, -3178.37), (-645.63, -3183.71)
    W, EC, S = [NW, C1], [C1, C2], [C2, SO]
    LW, LE, LS = (math.dist(*f) for f in (W, EC, S))
    yg = (0.85, 4.65, 8.50)
    reihen = [dict(y=yg[0], stoff="Quaderstein", br=0.95, fh=2.15, gw=0.12), dict(y=yg[1], stoff=K, br=0.90, fh=1.95, dach="gerade"), dict(y=yg[2], stoff=K, br=0.85, fh=1.85)]
    A = dict(sockel=0.85, sockelstoff="Sockelstein", stein=STEIN, rahmen=GRUEN, tuer="Tuergruen", teilung="T", b=0.98, oben=T, baender=[(4.12, 0.34, 0.12), (T - 0.95, 0.12, 0.05)], reihen=reihen, steilbis=False)
    aW = [1.15 + 2.12 * i for i in range(8)]
    aS = [B + 1.15 + 2.08 * i for i in range(7)]
    spitz = {1: dict(dach="dreieck")}
    eck_ = {0: dict(art="e", doppel=False, b=1.45, br=0.55, fh=2.50), **spitz}
    tuer = {0: dict(art="tuer", b=1.15, ab=0.14, bis=3.75, tuerglas=False)}
    h.front(*W, {**A, "achsen": [e(x, je={**(tuer if i == 4 else {}), **(spitz if i in (3, 4) else {})}) for i, x in enumerate(aW)] + [e(LW - B / 2, drilling=False, doppel=True, b=0.72, je=eck_)]})
    balkon = dict(art="balkon", b=1.30, bb=2.35, bt=1.0, gitter="Gusseisen", dach="gerade")
    h.front(*EC, {**A, "achsen": [e(LE / 2, b=1.30, je={0: dict(art="tuer", b=1.50, ab=0.20, bis=3.55, tuerglas=True), 1: {**balkon, "dach": None}, 2: balkon})]})
    h.front(*S, {**A, "achsen": [e(B / 2, doppel=True, b=0.72, je=eck_)] + [e(x, je=spitz if i == 3 else {}) for i, x in enumerate(aS)]})
    HOCH = 2.65

    def oben(h, s):
        n = h.netze[s]
        W1, S2 = [NW, auf(W, LW - B)], [auf(S, B), SO]
        for f in (W1, S2):
            h.traufgesims(s, f, T, STEIN, 0.42, ende=0.25, hoch=0.60)
            h.pilaster(s, *f, [(0.05, math.dist(*f) - 0.05, T - 0.83, T - 0.60)], "Putzweiss", 0.02)
        fenster = [(1.45, 0.62, 2.10, "gerade", "kreuz"), (1.35, 0.55, 2.10, "gerade", "T"), (1.45, 0.62, 2.10, "gerade", "kreuz")]
        h.turm(s, W, EC, S, B, B, HOCH, K, dach="Ziegeldach", first=2.75, ueber=0.42, fenster=fenster, stein=STEIN, rahmen=GRUEN)
        # Ziergiebel über der Ecke
        y, m = T + HOCH, LE / 2
        k = [(m - 1.50, 0.0), (m - 1.42, 0.45), (m - 1.12, 0.80), (m - 0.86, 1.05), (m - 0.82, 2.15), (m - 0.98, 2.20), (m - 0.98, 2.35), (m - 0.80, 2.40), (m - 0.80, 2.85), (m - 0.96, 2.90), (m, 3.55)]
        k = k + [(2 * m - x, z) for x, z in k[-2::-1]]
        h.giebel(s, *EC, k, STEIN, [{**oeffnung(m, 0.66, y + 0.42, y + 1.62, "rund"), "art": "einfach"}], y=y, t=-0.05, dicke=0.42, kante=0.12, rahmen=GRUEN, kappe=[(m, 3.55, "kugel")])
        # Gauben mit spitzen Helmen
        for f, xs in ((W, (2.21, 6.45, 10.69, 14.93)), (S, (B + 2.0, B + 4.9, B + 7.8, B + 10.7, B + 13.2))):
            for x in xs:
                h.gaube(s, *f, x, T + 0.40, 1.50, 1.30, t=0.32, stein=STEIN, stoff="Ziegeldach", giebel=False, doppel=True, rahmen=GRUEN, tief=2.4)
                c, u, w = innenpunkt(f, x, 1.25), T + 0.40 + 1.30 + 0.20, richtung(f)
                h.helm(s, c, u, [(0.70, -0.04), (1.18, 0.0), (0.78, 0.38), (0.42, 1.05), (0.10, 2.05)], 4, w, "Ziegeldach", s == 0)
                if s < 2:
                    h.helm(s, c, u + 2.0, [(0.12, 0.0), (0.05, 0.28), (0.13, 0.40), (0.10, 0.52), (0.02, 0.60)], 6 if s == 0 else 4, w, "Blechgrau", False)
        # rote Klinkerbänder zwischen den Fenstern
        rand = 0.17 + 0.12
        def luecken(xs, breit):
            return [(x - breit, x + breit, y0 + br - 0.2, y0 + br + fh + 0.45) for x in xs for y0, br, fh in ((yg[1], 0.90, 1.95), (yg[2], 0.85, 1.85))]
        hoehen = [5.05, 6.15, 7.05, 8.65, 9.75, 10.65]
        ziegelbaender(h, s, W, hoehen, luecken(aW, 0.49 + rand) + luecken([LW - B / 2], 0.83 + rand))
        ziegelbaender(h, s, S, hoehen, luecken(aS, 0.49 + rand) + luecken([B / 2], 0.83 + rand))
        ziegelbaender(h, s, EC, hoehen, [(LE / 2 - 1.3, LE / 2 + 1.3, 0.0, T)])
        if s < 2:
            kellerfenster(h, s, W, [x for i, x in enumerate(aW) if i != 4] + [LW - B / 2], 0.28, 0.60, 0.34)
            kellerfenster(h, s, S, aS + [B / 2], 0.28, 0.60, 0.34)
            fallrohre(h, s, W, (0.12, LW - B), T)
            fallrohre(h, s, S, (B, LS - 0.12), T)
    return dict(traufe=T, dach="Ziegeldach", mansarde=False, rueckwand="Putz", rueckreihen=yg, zutaten=[oben])
