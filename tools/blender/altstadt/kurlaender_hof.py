"""Kurländer Palais, Südflügel, Brandwand und Höfe: genutetes Erdgeschoss, sechs Stichbogengauben, Säulenloggia im großen Hof.

Koordinaten u, v und Bauglieder wie in kurlaender.py. Die Hofseiten nach Süden und Osten und die schräge Außenwand des Ostflügels
sind ohne Foto nach den sichtbaren Seiten gegliedert.
"""
import math
import numpy as np
from lmlib import *
from stadtlib import *
from akademielib import schrift
from kanzleihaus import patch, first
from coselpalais import docken
from kurlaender import (OX, OZ, OY, E_, h_, _r, PK, SPR, KW, KP, KG, KT, FUSS, SO, W1, E1, TRAUF, GURT, KRANZ, ARCH, HN, stock, verglast, ab, nuten, flaeche, feldrahmen, saal_bogen, saalwand,
                        fluegelwand, tuer_n, schornstein, segmentgaube, sockel)

INFO = {"file": "kurlaender_hof.glb", "x": OX, "z": OZ, "y": OY, "yaw": 0.0, "teilhoehe": 30.0, "zelle": 24.0, "boden": .9,
        "notes": "Kurländer Palais, Südflügel und Höfe: Grundriss LoD2, Achsen und Höhen aus entzerrten Fotos."}
A0, A1, S1, D1 = E_(26.28, -4.58), E_(46.22, -4.08), E_(45.16, 24.28), E_(29.55, 28.28)
SN, SW, SG, OS, OT = Wand([W1, A0]), Wand([A0, A1]), Wand([A1, S1]), Wand([S1, D1]), Wand([D1, E1])
CN = Wand([E_(26.7, 4.36), E_(26.7, 23.96)])                       # Hofwände, vom Hof aus gesehen von links nach rechts
CO, CS, CW = Wand([E_(26.7, 23.96), E_(43.0, 21.8)]), Wand([E_(43.0, 21.8), E_(44.6, 20.1), E_(44.4, 7.05)]), Wand([E_(44.4, 7.05), E_(26.7, 4.36)])
KH = [E_(.3, 12.6), E_(.3, 19.75), E_(9.1, 19.75), E_(9.1, 12.6)]                                    # kleiner Hof
ACH = [1.78 + 2.733 * k for k in range(7)]
BODEN = 1.42                                                       # Pflaster beider Höfe, knapp über dem Gelände
SH, KS = 'SteinHell', dict(age=.20, ash=0)
ANSICHTEN = {
    'west': ((990, 2.6, -62), (1012, 9.4, -62), 64, (260, 40)), 'foto30': ((988, 3, -98), (1022, 9.2, -70), 62, (250, 40)), 'sued': ((985, 3.2, -28), (1018, 9, -52), 50, (225, 38)),
    'eck': ((1010, 2.6, -80), (1018, 5.6, -69), 70, (255, 45)), 'hof': ((1031, 2.8, -53), (1037, 8.2, -64), 82, (190, 52)), 'hof_w': ((1040, 3, -58), (1020, 9, -58), 82, (90, 52)), 'gauben': ((1000, 14, -66), (1014, 17, -62), 60, (255, 40)),
    'luft': ((984, 46, -46), (1026, 10, -62), 50, (230, 42)), 'luft_o': ((1080, 44, -30), (1030, 10, -62), 46, (150, 42)), 'ost': ((1070, 5, -32), (1042, 9, -50), 60, (120, 40)),
}
EG, OG1, OG2 = (2.75, 5.42, 1.18, 'seg', .24, 4.10), (7.70, 10.39, 1.10, 'rect', None, 9.05), (12.35, 14.0, 1.10, 'seg', .20, 13.30)
HE, HO1, HO2 = (2.65, 4.75, 1.10, 'rect', None, 3.95), (7.70, 10.40, 1.10, 'rect', None, 9.30), (12.50, 14.10, 1.10, 'rect', None, 13.35)
GURT_S = [(0, 5.92), (.04, 5.94), (.05, 6.10), (.05, 6.36), (.10, 6.40), (.14, 6.48), (.15, 6.55), (0, 6.60)]
TRAUF_S = [(0, 14.45)] + [(e * 1.08, y + .15) for e, y in TRAUF]       # erster Punkt schließt an die Wand an, die bei 14,46 endet
UNTERDACH = [(.35, 15.10), (.35, 15.345)]                         # schließt zwischen Gesims und Dachkante

VW = lambda u: -4.58 + (u - 26.28) * .0251                         # Traufe West und Hof des Südflügels
VE = lambda u: 4.36 + (u - 26.7) * .152
F2 = ((-.40, .30, 1.9, 4.6), (15.32, 15.62, 17.0, 19.8))
f2 = lambda d: float(np.interp(d, *F2))
VR = 4.6
KN = 17.4


def suedfluegel(g):
    t = tuer_n(g, SN, 2.48, 1.32, 1.24, 4.05, 5.53, 0, 'seg', .26)
    fluegelwand(g, SN, (2.48,), EG, (7.86, 10.52, 1.10, 'rect', None, 9.2), OG2, ecke=(0, 1), tueren=[(2.48, t)], feld=1.0, nn=(1.62, 5.56, 10), so=1.54)
    fluegelwand(g, SW, ACH, EG, OG1, OG2, ecke=(1, 1), feld=1.0, nn=(1.62, 5.56, 10), so=1.54)
    schrift(g, SN, .85, 3.35, .30, '5', .06, 'Eisen', .15)
    for y in (3.05, 2.80, 2.55):
        g.box(SN, 1.02, 1.40, y, y + .17, .042, .058, 'TafelBlau', faces='flrtb', **N0)
    g.box(SW, .45, .87, 2.55, 3.40, .042, .065, 'TafelBlau', faces='flrtb', **N0)
    rohr(g, SN, .16, 1.0, 14.6, .11, .055, 'Zink')
    for p in (GURT_S, TRAUF_S, UNTERDACH):
        g.sweep(PK, [W1, A0, A1, SG.xz(1.9, 0)], p, caps=True, **KG)
    g.sweep('RohrBraun', [W1, A0, A1], [(e, y + .15) for e, y in ((.38, 14.98), (.49, 14.98), (.56, 15.04), (.57, 15.14), (.54, 15.14), (.51, 15.07), (.36, 15.05))], caps=True, **N0)


def brandwand(g):
    """fensterlose Südwand: vorn knickt die Fassade zwei Meter weit herum, oben folgt der Rand dem Dach"""
    w, L = SG, SG.L
    P = [(0, 15.36), (.3, 15.62), (1.9, 17.05), (4.6, 19.85), (10.27, 17.45), (11.45, 15.82), (11.6, 15.62), (16.0, 15.62), (16.02, 15.72), (22.2, 15.72), (22.22, 15.62), (L, 15.62)]
    S = np.array([p[0] for p in P])
    Y = np.array([p[1] for p in P])
    S2 = np.unique(np.round(np.concatenate([S, np.arange(0, L, 2.4)]), 4))
    H = np.interp(S2, S, Y)
    for u, v in ((FUSS, 6.4), (6.4, 14.5)):
        g.panel(w, 0, L, u, v, [], 0, PK, **KW)
    g.between(w, S2, np.full(len(S2), 14.5), H, 0, PK, **KW)
    r = Wand([w.xz(L, -.36), w.xz(0, -.36)])                       # Rückseite über den Dächern
    g.between(r, L - S2[::-1], np.minimum(H[::-1] - .02, 14.9), H[::-1], 0, PK, **KW)
    q = [(float(a), float(b)) for a, b in zip(S, Y)]
    g.sweep('Zink', q, [(.05, -.40), (.05, .06), (-.03, .06), (-.03, 0)], w=w, plane='v', caps=True, **N0)
    # Fassadenstreifen: Sockel, Nuten, Tafel
    flaeche(g, w, -.06, 1.9, FUSS, 1.54, 0, .06, KT, 'flrt')
    nuten(g, w, 0, 1.9, 1.62, 5.56, 10, 0, (1, 0))
    flaeche(g, w, -.028, .34, 6.60, 14.55, 0, .028, KW, 'flr')
    flaeche(g, w, 1.56, 1.9, 6.60, 14.55, 0, .028, KW, 'flr')
    for y0, y1 in ((7.6, 10.5), (11.0, 11.95), (12.3, 14.1)):
        feldrahmen(g, w, .50, 1.42, y0, y1, 0)
    # flache Putzfelder der Brandwand
    for a, b in ((2.3, 11.0), (11.7, 17.3), (17.9, L - .5)):
        for y0, y1 in ((1.2, 7.7), (7.95, 14.3)):
            feldrahmen(g, w, a, b, y0, y1, 0, .05, .018)


def ostfluegel(g):
    """schräge Außenwand des schmalen Ostflügels und flaches Dach dahinter"""
    A = [1.9 + (OS.L - 3.6) * k / 4 for k in range(5)]
    fluegelwand(g, OS, A, (3.49, 5.28, 1.10, 'rect', None, 4.62), HO1, HO2, ecke=(1, 0))
    fluegelwand(g, OT, (1.75,), (3.49, 5.28, 1.10, 'rect', None, 4.62), HO1, HO2)
    Q = [S1, D1, E1]
    for p in (GURT, TRAUF):
        g.sweep(PK, Q, p, caps=True, **KG)
    g.sweep('RohrBraun', Q, [(.36, 14.98), (.46, 14.98), (.53, 15.04), (.54, 15.14), (.51, 15.14), (.48, 15.07), (.34, 15.05)], caps=True, **N0)
    rohr(g, OS, .35, 1.6, 14.35, .12, .055, 'Zink')
    R = [E_(26.2, 28.55), E_(29.6, 28.6), E_(45.0, 24.6), E_(45.9, 6.4), E_(44.3, 6.4), E_(44.5, 20.0), E_(43.0, 21.7), E_(26.2, 23.9)]
    M = [E_(26.2, 26.2), E_(29.2, 26.15), E_(43.8, 23.0), E_(45.1, 6.4)]      # First, zum schmalen Ende hin niedriger
    H = (16.75, 16.75, 16.65, 15.75)
    t = lambda q, y: (q[0], y, q[1])
    aus, inn = [R[0], R[1], R[2], R[3]], [R[7], R[6], R[5], R[4]]
    for K in (aus, inn):
        for i in range(3):
            g.dach('Biber', [t(K[i], 15.10), t(K[i + 1], 15.10), t(M[i + 1], H[i + 1]), t(M[i], H[i])], age=.36, ash=1.0)
    g.poly(PK, [t(R[3], 15.05), t(R[4], 15.05), t(M[3], H[3])], n=(0, 0, -1), **KP)
    g.tube('Biber', [t(q, y + .03) for q, y in zip(M, H)], .09, 5, age=.45, ash=0)
    g.poly(PK, [(x, 15.03, z) for x, z in R], n=(0, -1, 0), **KP)


# ---------------------------------------------------------------- großer Hof
def loggia(g):
    """fünf Bögen auf gekuppelten toskanischen Säulen, darüber die Terrasse mit durchbrochener Brüstung"""
    t = 2.95
    w = Wand([CN.xz(0, t), CN.xz(CN.L, t)])
    L, f = w.L, w.L / 5
    C = [f * (i + .5) for i in range(5)]
    yk, dk = 4.42, .52
    B = [Op(c, f - 1.30, yk, yk + .03, 'arch', n=16) for c in C]
    for o in B:
        o.rise = 1.22
        o.top = o.y1 + o.rise
        g.fenster(w, o, dk, d=0, frame=[(.22, 0), (.22, .05), (.17, .07), (.12, .035), (.02, .035), (0, .01)], mat=SH, glas=None, holz=None, sill=False, **KS)
    g.panel(w, 0, L, yk, 6.12, B, 0, SH, **KS)
    r = Wand([w.xz(L, -dk), w.xz(0, -dk)])
    q = [Op(L - o.c, o.w, o.y0, o.y1, 'arch', n=16) for o in B[::-1]]
    for o in q:
        o.rise, o.top = 1.22, o.y1 + 1.22
    g.panel(r, 0, L, yk, 6.12, q, 0, PK, **KP)
    for i in range(6):
        for e in ((-.34, .34) if 0 < i < 5 else (.34,) if i == 0 else (-.34,)):
            s = f * i + e
            g.box(w, s - .27, s + .27, 1.4, 2.06, -dk / 2 - .27, -dk / 2 + .27, SH, faces='flr', **KT)
            g.rect(Wand([w.xz(s + .27, -dk / 2 - .27), w.xz(s - .27, -dk / 2 - .27)]), 0, .54, 1.4, 2.06, 0, SH, **KT)
            dorisch(g, w, s, -dk / 2, .195, 2.06, yk - .16, alt=.22, segs=16)
        a, b = max(0, f * i - .66), min(L, f * i + .66)
        g.box(w, a, b, yk - .17, yk, -dk - .04, .05, SH, faces='flrb', **KS)
        g.rect(Wand([w.xz(b, -dk - .04), w.xz(a, -dk - .04)]), 0, b - a, yk - .17, yk, 0, SH, **KS)
    # Gebälk, Decke, Terrassenplatte, Brüstung
    g.sweep(SH, [(0, 0), (L, 0)], [(0, 6.05), (.05, 6.09), (.07, 6.20), (.16, 6.26), (.20, 6.36), (.21, 6.46), (0, 6.50)], w=w, **KS)
    R = [w.xz(0, -dk), w.xz(L, -dk), CN.xz(L, 0), CN.xz(0, 0)]
    g.poly(PK, [(x, 6.10, z) for x, z in R], n=(0, -1, 0), age=.35, ash=0)
    g.poly('Platten', [(x, 6.52, z) for x, z in [w.xz(0, .1), w.xz(L, .1), CN.xz(L, 0), CN.xz(0, 0)]], n=(0, 1, 0), age=.35, ash=1)
    for i in range(6):
        c = min(max(f * i, .36), L - .36)
        P = [w.xz(c - .36, -.34), w.xz(c + .36, -.34), w.xz(c + .36, .02), w.xz(c - .36, .02)]
        P = P if flaeche2(P) < 0 else P[::-1]
        g.sweep(SH, P, [(.04, 6.50), (.04, 6.62), (0, 6.65), (0, 7.36), (.05, 7.40), (.06, 7.48), (-.1, 7.51)], closed=True, **KS)
        if i:
            b = min(max(f * (i - 1), .36), L - .36)
            docken(g, w, b + .36, c - .36, 6.50, -.04, .95, .16, True, SH, KS)
    # Boden der Loggia eine Stufe über dem Hof
    g.box(w, 0, L, .6, 1.50, -t, .30, 'Granit', faces='ft', **N0)


def hof_gross(g):
    f = CN.L / 5
    C = [f * (i + .5) for i in range(5)]
    oben = [saal_bogen(g, CN, s, 0, None, False, False, 7.0) for s in C]
    unten = []
    for s in C:
        g.raum = 4
        o = Op(s, 1.50, 1.52, 3.55, 'arch', n=16)
        g.fenster(CN, o, .22, frame=[(.14, 0), (.14, .05), (.02, .05), (0, .02)], mat=PK, cols=2, rows=1, bar=.06, rahmen=.07, glas='GlasHaus', holz=SPR, **KP)
        g.raum = 0
        verglast(g, CN, o, -.20, 4, [2.30, 2.92], 3.52)
        g.box(CN, o.a, o.b, 1.52, 1.98, -.20, -.15, SPR, faces='ft', **N0)
        unten.append(o)
    g.panel(CN, 0, CN.L, FUSS, 6.59, unten, 0, PK, **KW)
    saalwand(g, CN, [(s, 1.12) for s in C], oben, 0, CN.L, 0)
    for p in (ARCH, KRANZ):
        g.sweep(PK, [CN.xz(0, 0), CN.xz(CN.L, 0)], p, **KG)
    g.sweep('RohrBraun', [CN.xz(0, 0), CN.xz(CN.L, 0)], [(.52, 14.97), (.62, 14.97), (.69, 15.03), (.70, 15.13), (.67, 15.13), (.64, 15.06), (.50, 15.04)], **N0)
    loggia(g)
    for w, A in ((CW, [1.9 + (CW.L - 6.6) * k / 3 for k in range(4)]), (CO, [4.6 + (CO.L - 6.4) * k / 3 for k in range(4)])):
        A = sorted(A)
        fluegelwand(g, w, A, HE, HO1, HO2)
        for s in A:                                                # Blendbogen um die Erdgeschossfenster
            b = Op(s, 2.10, 1.44, 4.75, 'arch', n=14)
            g.sweep(PK, b.contour(), [(.10, .0), (.10, .07), (0, .07), (0, 0)], w=w, plane='v', **KP)
    g.panel(CS, 0, CS.L, FUSS, 15.0, [], 0, PK, **KW)
    for a, b in ((.4, 1.9), (2.9, 8.6), (9.4, CS.L - .5)):
        for y0, y1 in ((1.6, 5.9), (7.0, 14.0)):
            feldrahmen(g, CS, a, b, y0, y1, 0)
    Q = [CO.xz(0, 0), CO.xz(CO.L, 0), CS.xz(CS.s[1] if hasattr(CS, 's') else math.dist(CS.p[0], CS.p[1]), 0), CS.xz(CS.L, 0), CW.xz(CW.L, 0)]
    for p in (GURT, TRAUF):
        g.sweep(PK, Q, p, **KG)
    P = [E_(26.6, 4.3), E_(26.6, 24.0), E_(43.0, 21.9), E_(44.7, 20.1), E_(44.5, 7.0)]
    g.poly('Pflaster', [(x, BODEN, z) for x, z in P], n=(0, 1, 0), age=.35, ash=1)


def hof_klein(g):
    R = KH if flaeche2(KH) > 0 else KH[::-1]                       # von innen gesehen: Umlauf entgegen den Außenwänden
    for i in range(4):
        w = Wand([R[i], R[(i + 1) % 4]])
        fluegelwand(g, w, (w.L / 2 - 1.9, w.L / 2 + 1.9), HE, HO1, HO2, feld=1.0)
    for p in (GURT, TRAUF):
        g.sweep(PK, R, p, closed=True, **KG)
    g.poly('Pflaster', [(x, BODEN, z) for x, z in R], n=(0, 1, 0), age=.5, ash=1)


# ---------------------------------------------------------------- Dach
def ost_v(y, u):
    """Lage der hofseitigen Dachfläche in der Höhe y: oben flacher, unter dem Knick steil"""
    return float(np.interp(y, [15.32, 15.75, KN, 19.8], [VE(u) + .40, VE(u), VE(u) - 1.1, VW(u) + VR]))


def dach(g):
    un, us = 26.28, 45.95
    S = [-.40, .30, 1.9, 2.286, 4.6]
    ue = lambda d: un + d
    for c, d in zip(S, S[1:]):
        P = [h_(u, VW(u) + e, f2(e)) for e in (c, d) for u in (ue(e), us + (.0 if e > 0 else 0))]
        patch(g, *P, m=2)
        P = [h_(ue(e), v, f2(e)) for e in (c, d) for v in (VW(ue(e)) + e, ost_v(f2(e), ue(e)))]
        patch(g, *P, m=2)
    k0, k1 = ue(2.286), ue(-.25)
    uo, um = us - .19, us - .08                                    # die Brandwand steht schräg, das Dach darf nicht über sie hinausragen
    patch(g, h_(k0, VE(k0) - 1.1, KN), h_(uo, VE(us) - 1.1, KN), h_(ue(VR), VW(ue(VR)) + VR, 19.8), h_(um, VW(us) + VR, 19.8))
    patch(g, h_(k1, VE(k1) + .40, 15.32), h_(uo, VE(us) + .40, 15.32), h_(k0, VE(k0) - 1.1, KN), h_(uo, VE(us) - 1.1, KN), m=2)
    r = lambda d, v=None: h_(ue(d), VW(ue(d)) + d if v is None else v, f2(d) + .02)
    for a, b in zip(S, S[1:]):
        first(g, r(a), r(b))
        first(g, r(a, ost_v(f2(a), ue(a))), r(b, ost_v(f2(b), ue(b))))
    first(g, h_(ue(VR), VW(ue(VR)) + VR, 19.82), h_(us, VW(us) + VR, 19.82))
    g.sweep('RohrBraun', [E_(us, VE(us)), E_(27.0, VE(27.0))], [(.34, 15.22), (.46, 15.22), (.53, 15.28), (.54, 15.38), (.51, 15.38), (.48, 15.31), (.32, 15.29)], caps=True, **N0)
    for p in (TRAUF_S, UNTERDACH):
        g.sweep(PK, [E_(us, VE(us)), E_(27.0, VE(27.0))], p, caps=True, **KG)
    for s in ACH[1:]:
        segmentgaube(g, SW, s, .02, 15.58, prof=F2)
    for s in (4.8, 10.8, 16.6):
        u = un + s
        schornstein(g, u, VW(u) + VR, 19.8 - .7, 19.8 + 1.6)
    f = CN.L / 5
    for i in range(5):
        segmentgaube(g, CN, f * (i + .5), .02, 15.42)


def kollision(g):
    g.kol([W1, A0, A1, E_(44.4, 7.05), E_(26.7, 4.36)], -.5, 17.0)
    g.kol([E_(44.4, 7.05), A1, S1, E_(43.0, 21.8), E_(44.6, 20.1)], -.5, 15.2)
    g.kol([E_(43.0, 21.8), S1, D1, E1, E_(26.7, 23.96)], -.5, 15.2)


def bau():
    g = Geo()
    suedfluegel(g)
    brandwand(g)
    ostfluegel(g)
    hof_gross(g)
    hof_klein(g)
    dach(g)
    kollision(g)
    return g
