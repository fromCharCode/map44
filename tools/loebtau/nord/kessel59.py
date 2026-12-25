"""Kesselsdorfer Straße 59 und 61: spiegelgleiche Zeile aus gelbem Klinker mit Schiefermansarde und gemeinsamem Mittelteil mit vollem viertem Geschoss.

Belege: zwei Fotos bei Wikimedia Commons (nur angesehen), gemeinsam eingemessen über Grundriss, Gelände und Dachkanten aus DOM1 (1,0 und 1,8 px Restfehler bei 1.280 px Breite); Orthophotos 2009 bis 2025 und DOM1
für Dach, Schornsteine, Gauben, Ostgiebel und Hofseite. Keine Ladennamen.
"""
import math

import numpy as np

from fotos22 import kellerfenster
from haus import UP, bogen, e, flaeche, kiste, leibung, oeffnung, rahmen, scheibe, spann, st
from kessel import schornstein
from kessel33 import Plan, absatz, dach, kranz, laden, umriss, wange
from kessel57 import ring
from nachbarn import fallrohre
from platz import dachfenster

W, K, S_, P_ = "Sandstein", "Klinkergelb", "Schiefer", "PutzHell"


def bogenladen(x, b, y0, yk, stich, tuer=None, schwelle=None, rahmen_="Fensterweiss", feld="PutzHell", stoff=K, tief=0.24, brust=None):
    """Ladenöffnung unter flachem Bogen: Fenster ab y0, wahlweise Tür (Anfang, Ende) ab schwelle, Bogenfeld geschlossen. Liefert den Eintrag für je"""
    x0, x1 = x - b / 2, x + b / 2

    def bau(h, s, R, o):
        n, t = h.netze[s], tief if s < 2 else -0.003
        if s < 2:
            leibung(n, stoff, R, o, tief, st(0.38, 0.0, 0.78), 0.0, True)
        key = (round(x, 1), round(yk, 1), h.ort[0])
        teile = [(x0, x1)]
        if tuer:
            scheibe(n, R, oeffnung(sum(tuer) / 2, tuer[1] - tuer[0], schwelle, yk), s, rahmen_, key + (1,), "hoch", tief=t)
            teile = [(p, q) for p, q in ((x0, tuer[0]), (tuer[1], x1)) if q - p > 0.1]
            for p, q in teile:
                kiste(n, brust or stoff, R, p, q, schwelle - 0.1, y0, 0.0 if s < 2 else 0.004, tief + 0.02)
        for p, q in teile:
            scheibe(n, R, oeffnung((p + q) / 2, q - p, y0, yk), s, rahmen_, key + (2,), "einfach" if q - p < 1.6 else "drei", tief=t)
        k = (12, 6, 3)[s]                         # Bogenfeld über dem Kämpfer
        P = [(x + b / 2 * math.cos(math.pi * i / k), yk + stich * math.sin(math.pi * i / k)) for i in range(k + 1)]
        flaeche(n, feld, [R.p(p, q, t - (0.12 if s < 2 else 0.0)) for p, q in P], st(0.42, 0.0), R.a)
        if s < 2:
            kiste(n, rahmen_, R, x0, x1, yk - 0.05, yk + 0.05, tief - 0.14, tief)
    return dict(art="loch", o=bogen(x, b, yk, schwelle if tuer else y0, stich), bau=bau)


def paar(x, halb=0.74, b=0.80, je=None):
    """Zwei Fenster dicht nebeneinander, jedes mit eigenem Steinrahmen"""
    return [e(x - halb, b=b, je=dict(je or {})), e(x + halb, b=b, je=dict(je or {}))]


def lunetten(h, s, f, x, y, halb=0.74):
    """Über einem Fensterpaar: je Fenster ein halbrundes Steinfeld unter einem Klinkerbogen, dazwischen ein rundes Relief auf einer Konsole. y: Oberkante des Steinsturzes"""
    n, R, k = h.netze[s], rahmen(h, f), (12, 6, 4)[s]
    for vz in (-1, 1):
        m = x + vz * halb
        flaeche(n, "Sockelstein", [R.p(m + 0.45 * math.cos(math.pi * i / k), y + 0.45 * math.sin(math.pi * i / k), -0.015) for i in range(k + 1)], st(0.40, 0.0), R.a)
        ring(h, s, f, m, 0.44, 0.61, y, 0.44, 0.61, K, 0.05)
    if s == 2:
        return
    c = y + 0.53
    ring(h, s, f, x, 0.30, 0.46, c, 0.30, 0.46, K, 0.05)
    P = lambda r, i: (x + r * math.cos(math.pi * i / k), c + r * math.sin(math.pi * i / k))                             # noqa: E731
    flaeche(n, "Sockelstein", [R.p(*P(0.27, i), -0.05) for i in range(2 * k)], st(0.42, 0.0), R.a)
    kiste(n, "Sockelstein", R, x - 0.11, x + 0.11, y, c - 0.24, -0.09, 0.0)
    if s == 0:
        n.rohr("Sockelstein", [R.p(*P(0.26, i), -0.04) for i in range(2 * k + 1)], 0.04, 5, enden=False)
        n.quader("Sockelstein", R.p(x, c - 0.01, -0.08), (0.19, 0.24, 0.12), R.u)


def schlitze(h, s, f, x0, x1, y0, y1, teil=0.21):
    """Brüstungsfeld aus senkrechten Klinkerstegen"""
    if s == 0:
        k = max(1, round((x1 - x0) / teil))
        w = (x1 - x0) / k
        h.pilaster(s, *f, [(x0 + w * (i + 0.22), x0 + w * (i + 0.78), y0, y1) for i in range(k)], K, 0.045)


def kessel59(h):
    """Kesselsdorfer Straße 59 und 61: gelber Klinker mit Fensterpaaren in Steinrahmen, Läden unter flachen Bögen, Eckvorlagen mit breiter Giebelgaube, Schiefermansarde, in der Mitte volles viertes Geschoss unter eigenem Dreiecksdach.
    Belegt: Straßenfront, geschlossene Westwand, Dachform mit Rücksprung im Südwesten, Schornsteine, Gauben, dunkel gestrichenes Erdgeschoss von Nr. 59, Achslage und Klinker des Ostgiebels, heller Putz der Hofseite.
    ANNAHME: Ladenfenster im Ostgiebel, Fensterachsen der Hofseite und der Hofvorlagen, Muster der Reliefs, Eckvorlage von Nr. 59 über dem Erdgeschoss spiegelbildlich zu Nr. 61"""
    T, F, HM, Hh = 11.70, "Fensterweiss", 14.25, 13.95
    H = Plan((-3055.30, 854.08), (-3019.05, 854.10))
    L, xw, yw, D, dv, du = H.L, 2.80, 6.45, 14.50, 0.25, 0.38
    vx, ux, c = 5.07, 31.25, 17.80
    a0, a1, vm, vh = c - 7.05, c + 7.05, 0.06, 1.10
    g0, g1, k0, k1 = 10.40, 14.30, 22.70, 26.50   # Hofvorlagen
    P = [H(*w) for w in ((xw, 0), (g0, 0), (g0, -vh), (g1, -vh), (g1, 0), (k0, 0), (k0, -vh), (k1, -vh), (k1, 0), (L, 0), (L, D + du), (ux, D + du), (ux, D), (a1, D), (a1, D + vm), (a0, D + vm), (a0, D), (vx, D), (vx, D + dv), (0, D + dv), (0, yw), (xw, yw))]
    umriss(h, P)
    S1, G1, S2, G2, S3, O = [P[0], P[1]], [P[2], P[3]], [P[4], P[5]], [P[6], P[7]], [P[8], P[9]], [P[9], P[10]]
    U, M1, MM, M2, V, WE, SW, W2 = [P[10], P[11]], [P[12], P[13]], [P[14], P[15]], [P[16], P[17]], [P[18], P[19]], [P[19], P[20]], [P[20], P[21]], [P[21], P[0]]
    kn, m = 13.85, 0.73
    hf = kn + m * D / 2
    kk = (kn - T) / (2.7 - m)                     # Tiefe des Dachknicks hinter der Traufe
    PM, PG, PK = H(c, D / 2), H((g0 + g1) / 2, 1.25), H((k0 + k1) / 2, 1.25)
    hg = kn + m * 1.25
    # Risalitdreiecke zuerst, die Hauptflächen danach mit dem Rücksprung im Südwesten
    dach(h, (P[0], P[9], P[10], P[19]), (PM, PM), kn, hf, [(MM, vm, HM, PM, hf), (G1, vh, Hh, PG, hg), (G2, vh, Hh, PK, hg)])
    drei = h.haupt["roof"][-9 * 9:]
    y = lambda *w: [(H(a, b), kn + m * t) for a, b, t in w]                                                            # noqa: E731
    r2, bx, bh = D / 2, (D - yw) / 2, xw + (D - yw) / 2
    flaechen = [
        y((0, D, 0), (bh, D, 0), (bh, D - bx, bx), (bx, D - bx, bx)),
        y((bh, D, 0), (L, D, 0), (L - r2, r2, r2), (xw + r2, r2, r2), (bh, D - bx, bx)),
        y((0, yw, 0), (xw, yw, 0), (bh, D - bx, bx), (bx, D - bx, bx)),
        y((0, D, 0), (0, yw, 0), (bx, D - bx, bx)),
        y((xw, yw, 0), (xw, 0, 0), (xw + r2, r2, r2), (bh, D - bx, bx)),
        y((xw, 0, 0), (L, 0, 0), (L - r2, r2, r2), (xw + r2, r2, r2)),
        y((L, 0, 0), (L, D, 0), (L - r2, r2, r2))]
    for x0, x1, v_ in ((0.0, vx, dv), (ux, L, du)):                                                                    # Walme der Eckvorlagen
        w = (x1 - x0) / 2
        flaechen += [y((x0, D + v_, 0), (x1, D + v_, 0), (x0 + w, D + v_ - w, w))]
        for p, q in ((x0, 1), (x1, -1)):
            flaechen += [y((p, D + v_, 0), (p, D, 0), (p + q * w, D - w, w), (p + q * w, D + v_ - w, w))]
    h.haupt["roof"] = drei + [float(w) for Q in flaechen for i in range(1, len(Q) - 1) for (x, z), o in (Q[0], Q[i], Q[i + 1]) for w in (x, o, z)]
    reihen = [dict(y=0.95, stoff=K, br=1.37, fh=1.67, gw=0.16), dict(y=4.70, stoff=K, br=1.10, fh=1.68, gw=0.17), dict(y=8.10, stoff=K, br=0.95, fh=1.66, gw=0.17)]
    A = dict(sockel=0.80, sockelstoff="Sockelstein", stein=W, rahmen=F, tuer="Fensterrot", teilung="T", b=0.80, oben=T, baender=[(1.94, 0.20, 0.10), (4.70, 0.26, 0.12)], reihen=reihen)
    rot = {**A, "sockelstoff": P_, "reihen": [dict(reihen[0], stoff="KlinkerDunkel", gewaende=None, leibung="KlinkerDunkel"), *reihen[1:]]}
    B = {**A, "oben": HM - 0.05, "steilbis": False}
    vier = dict(y=T, stoff=K, br=0.58, fh=1.24, gw=0.15, fenster=dict(b=0.72, teilung="hoch"))
    og = {0: dict(art="-")}
    innen, aussen = (2.27, 5.28), (8.35, 11.35)
    # Vorlage und Zwischenstück von Nr. 59, Läden unter flachen Bögen
    LU, L1, LM, L2 = L - ux, ux - a1, a1 - a0, a0 - vx
    mu, mv = LU / 2 - 0.05, vx / 2 + 0.02
    dunkel = "KlinkerDunkel"
    h.front(*O, {**rot, "steilbis": (-1.2, D + du + 1.2), "felder": [(0.0, D + du, {"sockel": P_})], "achsen": [e(8.1), *paar(4.9), e(13.1, je={0: laden(11.7, 14.4, 1.20, 3.70, rahmen_=F, stoff=dunkel, brust=dunkel), 1: dict(art="-"), 2: dict(art="-")})]})
    h.front(*U, {**rot, "steilbis": (-1.2, LU), "achsen": [*paar(mu, je=og), e(3.05, je={0: laden(1.80, 4.35, 1.24, 3.73, rahmen_=F, stoff=dunkel, brust=dunkel, teilung="drei"), 1: dict(art="-"), 2: dict(art="-")})]})
    o59 = [ux - (c + w) for w in aussen]                                                                               # Lage auf M1 von Osten aus
    zu = lambda x, **k: e(x, je={0: bogenladen(x, 2.10, 1.24, 3.72, 0.42, **k), 1: dict(art="-"), 2: dict(art="-"), 3: dict(art="-")})                 # noqa: E731
    dk = dict(stoff=dunkel, brust=P_)
    h.front(*M1, {**rot, "steilbis": (0.0, L1), "achsen": [*paar(o59[1], je=og), *paar(o59[0], je=og), zu(ux - (c + 11.2), **dk), zu(ux - (c + 8.4), tuer=(ux - (c + 8.4) + 0.02, ux - (c + 8.4) + 0.88), schwelle=0.72, **dk)]})
    mm = [a1 - (c + w) for w in (innen[1], innen[0], -innen[0], -innen[1])]
    k61 = dict(rahmen_="Fensterrot", stoff=K, brust="Sockelstein")
    h.front(*MM, {**B, "reihen": [*reihen, vier], "felder": [(0.0, a1 - c - 0.04, {0: dunkel, "sockel": P_}), (a1 - c - 0.04, LM, {})], "achsen": [w for x in mm for w in paar(x, 0.72, 0.74, je=og)] + [
        zu(a1 - (c + 5.4), feld="Putzcreme", **dk), zu(a1 - (c + 2.5), tuer=(a1 - (c + 2.5) - 1.05, a1 - (c + 2.5) - 0.17), schwelle=0.72, feld="Putzcreme", **dk),
        zu(a1 - (c - 2.5), tuer=(a1 - (c - 2.5) + 0.12, a1 - (c - 2.5) + 1.02), schwelle=0.72, **k61), zu(a1 - (c - 5.4), **k61)]})
    o61 = [a0 - (c - w) for w in aussen]
    h.front(*M2, {**A, "steilbis": (0.0, L2), "achsen": [*paar(o61[0], je=og), *paar(o61[1], je=og), zu(a0 - (c - 8.4), tuer=(a0 - (c - 8.4) + 0.02, a0 - (c - 8.4) + 0.90), schwelle=0.72, **k61), zu(a0 - (c - 11.2), **k61)]})
    h.front(*V, {**A, "steilbis": (0.0, vx + 1.2), "achsen": paar(mv)})
    h.front(*WE, {**A, "steilbis": (-1.2, D + dv - yw), "achsen": []})
    H0 = {**A, "sockelstoff": P_, "baender": [], "reihen": [dict(r, stoff=P_, gewaende=None, leibung=P_) for r in reihen], "b": 1.0}
    h.front(*SW, {**H0, "steilbis": (-1.2, xw + kk), "achsen": [e(1.4, b=0.9)]})
    h.front(*W2, {**H0, "steilbis": (-kk, yw + 1.2), "achsen": [e(1.7), e(4.6)]})
    h.front(*S1, {**H0, "steilbis": (-1.2, g0 - xw), "achsen": [e(1.5), e(3.8), e(6.2)]})
    treppe = [e((g1 - g0) / 2, b=1.5, teilung="drei", je={0: dict(art="tuer", b=1.15, ab=0.55, bis=2.95)})]
    HB = {**H0, "oben": Hh - 0.05, "steilbis": False}
    h.front(*G1, {**HB, "reihen": [*H0["reihen"], dict(y=T, stoff=P_, br=0.45, fh=1.10, gewaende=None, leibung=P_)], "achsen": treppe})
    h.front(*S2, {**H0, "steilbis": (0.0, k0 - g1), "achsen": [e(1.7), e(5.1), e(7.2)]})
    h.front(*G2, {**HB, "reihen": [*H0["reihen"], dict(y=T, stoff=P_, br=0.45, fh=1.10, gewaende=None, leibung=P_)], "achsen": treppe})
    h.front(*S3, {**H0, "steilbis": (0.0, L - k1 + 1.2), "achsen": [e(2.0), e(4.5), e(7.6)]})

    def oben(h, s):
        n = h.netze[s]
        h.traufgesims(s, [P[-1], *P[:-1], P[-1]], T, W, vor_=0.40, hoch=0.34)
        for f, vor, Hk, stoff in ((MM, vm, HM, K), (G1, vh, Hh, P_), (G2, vh, Hh, P_)):
            kranz(h, s, f, Hk - 0.03, 0.36, 0.26, tief=vor + 0.2)
            wange(h, s, f, stoff, T, Hk, vor, (hf - HM) / (D / 2) if f is MM else (hg - Hh) / 2.35, kn, m)
        absatz(h, s, MM, vm, HM, PM, hf, kn)
        absatz(h, s, G1, vh, Hh, PG, hg, kn)
        absatz(h, s, G2, vh, Hh, PK, hg, kn)
        # Klinkerschmuck: Bögen mit Reliefs, Stege unter den Fenstern, Lisenen, Zahnfries unter der Traufe
        lage = [(M1, o59), (MM, mm), (M2, o61)]
        for f, xs in lage:
            for x in xs:
                lunetten(h, s, f, x, 7.66)
        for f, xs in (*lage, (V, (mv,)), (U, (mu,))):
            for x in xs:
                if s < 2:
                    h.pilaster(s, *f, [(x - 1.29, x + 1.29, 5.68, 5.80), (x - 1.29, x + 1.29, 8.93, 9.05)], "Sockelstein", 0.09)
                    h.pilaster(s, *f, [(x - 1.29, x + 1.29, 7.48, 7.66), (x - 1.29, x + 1.29, 10.71, 10.89)], W, 0.045)      # gemeinsamer Steinsturz
                    if f not in (V, U):
                        h.pilaster(s, *f, [(x + vz * a - 0.07, x + vz * a + 0.07, 5.48, 5.68) for vz in (-1, 1) for a in (0.26, 1.20)], W, 0.09)
                if f in (V, U):
                    schlitze(h, s, f, x - 1.24, x + 1.24, 5.14, 5.62)
                else:
                    schlitze(h, s, f, x - 1.24, x + 1.24, 8.68, 8.90, 0.16)
                schlitze(h, s, f, x - 1.24, x + 1.24, 10.94, 11.04, 0.14)
                if f is MM:
                    h.pilaster(s, *f, [(x - 1.24, x + 1.24, 12.16, 12.28)], W, 0.08)
        for f, xx in ((M1, (0.0, L1)), (MM, (0.0, LM)), (M2, (0.0, L2)), (V, (0.0, vx)), (U, (0.0, LU))):
            a, b = xx
            if s < 2:
                h.pilaster(s, *f, [(a + 0.02, b - 0.02, T - 0.52, T - 0.42)], K, 0.05)
            schlitze(h, s, f, a + 0.05, b - 0.05, T - 0.42, T - 0.30, 0.26)
            if s < 2 and f in (V, U):
                h.pilaster(s, *f, [(a + 0.02, a + 0.62, 4.98, T - 0.52), (b - 0.62, b - 0.02, 4.98, T - 0.52)], K, 0.06)
        if s < 2:                                 # zugemauerter Ladenbogen in der Vorlage von Nr. 61, Tropfkante an der Westwand
            ring(h, s, V, mv, 1.42, 1.62, 4.05, 0.30, 0.50, "Klinkerocker", 0.03)
            h.pilaster(s, *WE, [(0.5, 6.2, 9.28, 9.36)], "Blechgrau", 0.08)
        for f, x, vz, v_ in ((V, 0.0, -1, dv), (U, LU, 1, du)):                                                       # Kehlbleche zwischen Eckvorlage und Zwischenstück
            R, yk = rahmen(h, f), T + 2.7 * kk
            flaeche(n, "Blechgrau", [R.p(x, T, 0.0), R.p(x, T, v_ + 0.02), R.p(x, yk, v_ + kk + 0.02), R.p(x, yk + 0.02, kk)], st(0.5, 0.0), R.u * vz)
            if s < 2:
                n.rohr("Blechgrau", [R.p(x, T + 0.05, -0.02), R.p(x, yk + 0.02, kk - 0.02)], 0.07, 5, enden=False)
        # Gauben: Fensterpaare im Schiefer, breite Giebelgauben auf den Vorlagen
        g = dict(stoff=S_, stein=S_, rahmen=F, teilung="hoch")
        for f, xs in ((M1, o59), (M2, o61)):
            for x in xs:
                h.gaube(s, *f, min(max(x, 1.05), math.dist(*f) - 1.05), T + 0.50, 1.40, 1.18, t=0.06, tief=1.7, giebel=False, doppel=True, kopf=0.10, **g)
        for f, x in ((V, mv), (U, mu)):
            h.gaube(s, *f, x, T + 0.52, 1.55, 1.30, t=0.06, tief=2.4, giebel=True, kopf=0.12, stoff=S_, stein=S_, rahmen=F, teilung="drei")
        for f, xs in ((O, (4.9, 8.1)), (S2, (1.8, 5.1)), (S3, (3.2, 7.0))):
            for x in xs:
                h.gaube(s, *f, x, T + 0.50, 1.40, 1.18, t=0.06, tief=1.7, giebel=False, doppel=True, kopf=0.10, **g)
        for x0, x1, p, q in ((xw, xw + r2, 0.0, r2), (L, L - r2, 0.0, r2), (L, L - r2, D, r2), (0.0, bx, D, D - bx), (bh, xw + r2, D - bx, r2), (0.0, bx, yw, D - bx), (bx, bh, D - bx, D - bx), (xw + r2, L - r2, r2, r2)):       # helle Gratbleche
            if s < 2:
                R, A_, B_ = rahmen(h, [P[0], P[9]]), (x0, p), (x1, q)
                t = lambda w: min(abs(w[1]) if w[1] <= r2 else D - w[1], r2)                                           # noqa: E731
                ya, yb = (kn + m * (t(A_) if A_[1] != yw else 0.0), kn + m * (t(B_)))
                p_, q_ = R.p(A_[0] - xw, ya + 0.05, A_[1]), R.p(B_[0] - xw, yb + 0.05, B_[1])
                f_ = 0.0 if ya > kn + 0.1 else 1.12 / math.dist(A_, B_) * (math.sqrt(2) if x0 != x1 and p != q else 1.0)
                n.rohr("Blechgrau", [p_ + (q_ - p_) * f_, q_], 0.07, 5, enden=False)
        dachfenster(h, s, [P[0], P[9]], kn, m, [(21.6 - xw, 3.2), (28.9 - xw, 2.6), (31.4 - xw, 2.4)], b=0.7, hoch=0.9)
        for x, t, o, b in ((11.8, 8.4, 20.2, 0.6), (15.4, 8.4, 20.3, 0.75), (16.5, 6.2, 20.3, 0.6), (9.4, 4.5, 19.4, 0.65), (21.3, 8.4, 20.3, 0.7), (22.6, 8.4, 20.3, 0.55), (23.4, 6.0, 20.3, 0.65), (27.7, 8.4, 20.3, 0.6), (32.6, 9.3, 19.0, 1.1), (30.9, 4.7, 19.2, 0.7)):
            schornstein(h, s, [P[0], P[9]], x - xw, t, 15.0, o, b, 0.62, "KlinkerZiegel")
        for f, xs in ((M1, (1.9, 5.0)), (MM, (2.0, 5.2, 13.0)), (M2, (4.0,)), (V, (1.4, 3.6))):
            kellerfenster(h, s, f, xs, 0.62, 0.55, 0.22)
        for f, xs in ((M1, (0.12,)), (M2, (L2 - 0.12,)), (WE, (7.9,)), (S1, (0.3,)), (S2, (k0 - g1 - 0.2,)), (S3, (L - k1 - 0.2,))):
            fallrohre(h, s, f, xs, T)
    return dict(traufe=T, dach="Schieferplatte", mansardstoff=S_, dachloch=[(MM, 0.0, LM, 0.0), (G1, 0.0, g1 - g0, 0.0), (G2, 0.0, k1 - k0, 0.0)], rueckreihen=(0.95, 4.70, 8.10), zutaten=[oben])


K59 = {"I61r": (["I61r", "EeJ9"], "406_5654", kessel59)}
