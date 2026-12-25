"""Kunstakademie, Südseite an der Straße An der Frauenkirche: Westbau mit Triumphbogenfront, Aula mit Giebelwand und halbrundem
Eingangsbau unter der Zinkkuppel, Zwischenbauten, Hofflügel und der Vorgarten mit Gittern und Torpfeilern.

Grundriss nach LoD2 im Achsensystem der Südfront (s nach Osten, d nach außen, gemeinsame Flucht mit dem Lipsiusbau); Höhen und
Achsen aus einer Aufnahme von der Frauenkirche und einem Straßenbild mit bestimmtem Kameraort.
"""
import math
import numpy as np
import lmlib
from lmlib import *
from stadtlib import *
from terrassenlib import *
from akademielib import *
import lipsiusbau as LB
from lipsiusbau import Q, OX, OZ, PLATZ, YB, YS, YG, YK, YA, KK, RV, SOCKELGESIMS
import akademie_nord as AN

INFO = {"file": "akademie_sued.glb", "x": OX, "z": OZ, "yaw": 0.0, "teilhoehe": 15.0, "zelle": 26.0, "boden": -.45,
        "notes": "Kunstakademie Südseite: Westbau, Aula mit Eingangsrotunde, Hofflügel, Vorgarten; Grundriss LoD2."}
HOF = -.35
WM, WH, WT = -53.5, 7.2, -18.9                          # Westbau: Mitte (Stadtmodell und Befliegung), halbe Breite, Tiefe
SR, DR, RW = -23.6, -13.4, 10.35                        # Rotunde: Mitte, Wandhalbmesser
GL_, GR_ = -38.1, -9.1                                  # Giebelwand der Aula
YA0, YA1 = 11.38, 13.50                                 # Gebälk der Rotunde
YN = 10.75                                              # Unterkante Gesims der niedrigen Trakte
_q = lambda s, d, y: (Q(s, d)[0] + OX, y, Q(s, d)[1] + OZ)
ANSICHTEN = {
    'strasse': (_q(-40, 38, 1.6), _q(-26, -8, 9.5), 60, (205, 42)), 'rotunde': (_q(-27, 13, 1.6), _q(-23.6, -6, 9.0), 78, (205, 42)),
    'westbau': (_q(-52, 27, 1.6), _q(-55, 0, 11.5), 66, (205, 42)), 'luft': ((785.3, 79.7, -136.3), (823.5, 49.7, -186.7), 32.2, (235, 38)),
    'foto': ((799.2, 3.7, -168.7), (854.8, 13.2, -210.2), 32.4, (235, 38)), 'hof': ((858, 26, -262), (846, 4, -238), 80, (20, 50)),
    'fuge': (_q(-42, 4, 2.6), _q(-43, -15.4, 6.0), 62, (205, 42)),
    'tor': (_q(-26, 9, 1.6), _q(-23.6, -4, 4.0), 70, (205, 42)), 'garten': (_q(-14, 8, 1.7), _q(-4, -14, 6.0), 72, (205, 42)),
    'hofost': ((858, 14, -255), (888, 8, -256), 66, (250, 45)), 'westseite': (_q(-86, -14, 8), _q(-60, -22, 10), 60, (250, 40)),
}
k_ = lambda alt: dict(age=alt, ash=0)


def pol(gr, r):
    """Punkt der Rotunde: Winkel von der Eingangsachse aus, nach Osten positiv"""
    a = math.radians(gr)
    return Q(SR + r * math.sin(a), DR + r * math.cos(a))


def zug(r, g0, g1, n=24):
    return [pol(g0 + (g1 - g0) * i / n, r) for i in range(n + 1)]


# ---------------------------------------------------------------- Westbau
def westbau(g):
    sl, sr = WM - WH, WM + WH
    ws = Wand([Q(sl, 0), Q(sr, 0)])
    LB.front(g, ws, WH, ('DEM VATERLAND', 'ZU ZIER UND EHR'), hb=WH)
    we = Wand([Q(sr, 0), Q(sr, WT)])
    LB.nebenwand(g, we)
    LB.erdgeschoss(g, we, -RV, we.L, [], RV)
    g.sweep('Stone', [Q(sr + RV, RV), Q(sr + RV, WT)], SOCKELGESIMS[:-1] + [(-RV - .2, YB + .02)], caps=True, age=.93, ash=0)
    # Westseite: verputzte Brandwand mit drei Vorlagen
    ww = Wand([Q(sl, WT), Q(sl, 0)])
    g.panel(ww, 0, ww.L, PLATZ - .8, YG, [], mat='Putz', age=.45, ash=0)
    g.panel(ww, 0, ww.L, YK, 22.95, [], d=-.28, mat='Putz', age=.40, ash=0)
    for s in (2.2, 8.6, 15.0):
        g.box(ww, s - .8, s + .8, PLATZ - .6, 16.1, 0, .55, 'Putz', faces='flr', age=.42, ash=0)
        g.dach('ZinkDach', [(*(lambda p: (p[0], y, p[1]))(ww.xz(a, d)),) for a, d, y in ((s - .86, .62, 16.05), (s + .86, .62, 16.05), (s + .86, 0, 16.5), (s - .86, 0, 16.5))])
        g.box(ww, s - .8, s + .8, YK, 21.2, -.28, .2, 'Putz', faces='flrt', age=.42, ash=0)
    g.sweep('Stone', ww.teil(0, ww.L), [(.12, PLATZ - .6), (.12, .6), (0, .7)], age=.85, ash=0)
    rohr(g, ww, 5.4, PLATZ, YG, .16, .07)
    # rückwärtiger Teil mit Apsis
    BL, BR, BD, RA = -58.2, -50.5, -29.8, 3.85
    aps = [Q((BL + BR) / 2 + RA * math.cos(a), BD - RA * math.sin(a)) for a in np.linspace(0, math.pi, 17)]
    for P in ([Q(sr, WT), Q(BR, WT)], [Q(BR, WT), Q(BR, BD)], [Q(BL, BD), Q(BL, WT)], [Q(BL, WT), Q(sl, WT)]):
        w = Wand(P)
        g.panel(w, 0, w.L, HOF - .6, YG, [], mat='Ziegel', age=.45, ash=1.0)
    w = Wand(aps, True, .5)
    g.raum = 5
    ops = [fen(g, w, w.L * (i + .5) / 3, 1.7, 8.2, 13.4, 'arch', .45, frame=AN.RO, cols=3, rows=5, alt=.45, holz='FensterRot') for i in range(3)]
    g.panel(w, 0, w.L, HOF - .6, YG, ops, mat='Ziegel', age=.45, ash=1.0)
    # Treppentürmchen an der Hofseite
    c = Q(-49.3, -27.9)
    g.lathe('Ziegel', c, [(2.15, HOF - .5), (2.15, YK + 3.6)], 10, age=.45, ash=1.0)
    g.lathe('Stone', c, [(2.15, YK + 3.4), (2.3, YK + 3.5), (2.42, YK + 3.8), (2.42, YK + 4.0), (2.1, YK + 4.1)], 10, **k_(.5))
    g.lathe('ZinkDach', c, [(2.4, YK + 4.0), (1.5, YK + 4.7), (0, YK + 5.2)], 10, **k_(.4))
    # Hauptgesims und Attikagesims rundum
    MS = (WH - 4.83, WH + 4.83)
    um = kropf(ws, [(s, 2.86, 1.50) for s in MS], 0, ws.L) + [Q(sr, WT), Q(BR, WT)] + aps + [Q(BL, WT), Q(sl, WT)]
    kranz(g, um, YG, alt=.55, k=KK, closed=True)
    gebaelkkopf(g, ws, [(s, 2.86, 1.50) for s in MS], YG, KK)
    # Der Bossensockel der Schauseite tritt vor die Brandwand: Seitenfläche und Rückseite dieses Vorsprungs
    LB.erdgeschoss(g, ww, ww.L - .3, ww.L + RV, [], RV)
    wr = Wand([ws.xz(0, -.3), ws.xz(-RV, -.3)])
    g.panel(wr, 0, RV, PLATZ - .8, YB, [], mat='Bossen', age=.85, ash=1.0)
    g.sweep('Stone', [ww.xz(ww.L - .3, RV), ww.xz(ww.L + RV, RV)], SOCKELGESIMS[:-1] + [(-RV - .2, YB + .02)], caps=True, age=.93, ash=0)
    F = .28
    at = kropf(ws, [(s, 2.62, .72 + F) for s in MS], F, ws.L - F, -F) + [Q(sr - F, WT + F), Q(BR - F, WT + F)] + [Q((BL + BR) / 2 + (RA - F) * math.cos(a), BD - (RA - F) * math.sin(a)) for a in np.linspace(0, math.pi, 17)] + [Q(BL + F, WT + F), Q(sl + F, WT + F)]
    LB.attikagesims(g, at)
    # Attikawand auf dem eingerückten Umriss: Einzelwände ließen an den einspringenden Ecken einen Spalt
    hi = at[-(2 + 17 + 2):]
    for p, q in zip(hi, hi[1:]):
        w = Wand([p, q])
        g.panel(w, 0, w.L, YK, 22.95, [], mat='Ziegel', age=.45, ash=1.0)
    g.sweep('Stone', we.teil(F, we.L - F), [(-F + .34, YK + .04), (-F + .34, YK + .59), (-F + .22, YK + .70), (-F + .20, YK + 1.14), (-F + .08, YK + 1.26), (-F, YK + 1.34), (-F, 22.95)], caps=True, age=.36, ash=.5)
    eckstueck(g, ws, ws.L - F, we, F, LB.ATTIKAFUSS, -F, age=.42, ash=.5)
    for s in (2.4, 3.8):
        LB.konsole_attika(g, we, s, -F)
        LB.palmette(g, we, s, -.10, YA)
    # Glasdach: Walm über dem Saal, Sattel über dem hinteren Teil
    deck(g, 'ZinkDach', at, YA - .01, **k_(.4))
    # Pultdach: höchster Punkt an der westlichen Brandwand, nach Süden abgewalmt, über Saal und Rückteil verglast (Befliegung, Luftbild)
    h = lambda p, y: (p[0], y, p[1])
    YP = 26.45
    F0, F1 = Q(sl + .45, -7.5), Q(sl + .45, WT)
    G0, G1 = Q(BL + .45, WT), Q(BL + .45, BD)
    g.dach('ZinkDach', [h(Q(sl + .45, -1), YA), h(Q(sr - 1, -1), YA), h(F0, YP)], **k_(.4))
    g.dach('ZinkDach', [h(Q(sr - 1, -1), YA), h(Q(sr - 1, WT + .5), YA), h(F1, YP), h(F0, YP)], **k_(.4))
    g.poly('Putz', [h(Q(sr - 1, WT + .5), YA), h(F1, YP), h(Q(sl + .45, WT), YA)], n=tuple(np.array(h(Q(0, -1), 0)) - np.array(h(Q(0, 0), 0))), **k_(.42))
    g.dach('ZinkDach', [h(Q(BR - .9, WT), YA), h(Q(BR - .9, BD), YA), h(G1, YP), h(G0, YP)], **k_(.4))
    for A, B, C_, D_, n in ((Q(sr - 1, -7.5), Q(sr - 1, WT + .5), F1, F0, 9), (Q(BR - .9, WT - .3), Q(BR - .9, BD), G1, G0, 8)):
        X = []
        for u, v in ((.03, .12), (.97, .12), (.97, .92), (.03, .92)):
            a, b = (np.array(A) * (1 - u) + np.array(B) * u), (np.array(D_) * (1 - u) + np.array(C_) * u)
            X.append(h(a * (1 - v) + b * v, YA + (YP - YA) * v + .10))
        g.dach('GlasDach', X, **N0)
        for i in range(n + 1):
            p, q = [np.array(X[j]) * (1 - i / n) + np.array(X[k]) * i / n for j, k in ((0, 1), (3, 2))]
            g.tube('ZinkDach', [p, q], .035, 4, **k_(.3))
        g.tube('ZinkDach', X + X[:1], .06, 4, **k_(.4))
    a0 = [Q((BL + BR) / 2 + (RA - .9) * math.cos(a), BD - (RA - .9) * math.sin(a)) for a in np.linspace(0, math.pi, 13)]
    for p, q in zip(a0, a0[1:]):
        g.dach('ZinkDach', [h(p, YA), h(q, YA), h(Q(BL + .93, BD), YP)], **k_(.4))
    n_ = np.array(Q(0, -1)) - np.array(Q(0, 0))
    g.poly('ZinkDach', [h(G1, YA), h(G1, YP), h(Q(BL + .93, BD), YP), h(a0[-1], YA)], n=(n_[0], 0, n_[1]), **k_(.4))
    # Brandwand über der Attika
    for P in ([Q(sl + .30, WT), Q(sl + .30, -7.5), Q(sl + .30, -1)], [Q(BL + .30, BD), Q(BL + .30, WT)]):
        for (p, q), (u, v) in zip(zip(P, P[1:]), ((YP, YP), (YP, YA))):
            w = Wand([p, q])
            g.between(w, np.array([0, w.L]), np.array([YA - .1, YA - .1]), np.array([u + .12, v + .12]), 0, 'Putz', **k_(.45))
            g.tube('ZinkDach', [h(p, u + .12), h(q, v + .12)], .10, 4, **k_(.4))
    g.kol([Q(sl, 0), Q(sr, 0), Q(sr, WT), Q(BR, WT)] + aps[::4] + [Q(BL, WT), Q(sl, WT)], PLATZ - 1, YK)
    g.kol([ws.xz(-RV, 0), ws.xz(-RV, 1.6), ws.xz(ws.L + RV, 1.6), ws.xz(ws.L + RV, 0)], PLATZ - 1, YS)


# ---------------------------------------------------------------- Aula: Giebelwand
def giebelwand(g):
    w = Wand([Q(GL_, DR), Q(GR_, DR)])
    L, c = w.L, w.L / 2
    PF = ((2.05, 4.1), (L - 2.05, 4.1))                 # Eckpfeiler: Mitte, Breite
    V = .55
    YT, AP = 17.72, 23.75                               # Traufe, Scheitel des Schräggesimses
    # Wandfläche: unten nur seitlich der Rotunde sichtbar
    g.panel(w, 4.1, L - 4.1, PLATZ - .8, 15.8, [], age=.42, ash=.8)
    neig = (AP - YT) / (c + .9)
    # über den Pfeilern reicht sie bis an die Kanten, sonst blickt man zwischen Kopfgesims und Schräggesims auf die Rückwand
    X = [(4.1, 15.8), (L - 4.1, 15.8), (L - 4.1, 17.2), (L, 17.2), (L, YT + neig * .2), (c, AP - .4), (0, YT + neig * .2), (0, 17.2), (4.1, 17.2)]
    A, N = w.map(np.array([p[0] for p in X]), np.array([p[1] for p in X]), np.zeros(9), np.repeat([[0, 0, 1.0]], 9, 0))
    g.add('Stone', A, N, np.array(X), [(0, 1, 2), (0, 2, 8), (7, 3, 4), (7, 4, 6), (6, 4, 5)], age=.36, ash=.8)
    for s, b in PF:
        a, e = s - b / 2, s + b / 2
        rustika(g, w, s, b, 6.0, 10.7, V, .05, age=.84)
        rustika(g, w, s, b, 11.3, 15.8, V, .05, age=.86)
        g.sweep('Stone', kropf(w, [(s, b, V)], a - .03, e + .03), [(.14, PLATZ - .6), (.14, .95), (.02, 1.05), (.02, YB - .5), (.10, YB - .42), (.22, YB - .2), (.22, YB - .05), (0, YB + .02), (0, 6.02)], caps=True, age=.9, ash=0)
        g.sweep('Stone', kropf(w, [(s, b, V)], a - .03, e + .03), [(-.3, 10.62), (0, 10.62), (.06, 10.72), (.06, 10.90), (.02, 10.94), (.02, 11.05), (.12, 11.15), (.14, 11.28), (0, 11.34)], caps=True, age=.62, ash=0)
    # Seitenflächen der Wandscheibe
    for p, q in ((Q(GR_, DR), Q(GR_, DR - 2.2)), (Q(GL_, DR - 2.2), Q(GL_, DR))):
        v = Wand([p, q])
        g.panel(v, 0, v.L, PLATZ - .8, YT + neig * .2, [], mat='Bossen', age=.84, ash=1.0)
    # Gebälk: seitliche Kopfstücke um die Pfeiler, waagrecht nur über den Pfeilern
    prof = [(a * .95, 15.8 + b) for a, b in KRANZ]
    LI = [Q(GL_, DR - 2.2)] + kropf(w, [(2.05, 4.1, V)], 0, 5.6)
    RE = kropf(w, [(L - 2.05, 4.1, V)], L - 5.6, L) + [Q(GR_, DR - 2.2)]
    for K in (LI, RE):
        g.sweep('Stone', K, prof, caps=True, age=.52, ash=0)
        modillons(g, K, 15.8 + 1.24, 15.8 + 1.50, .12, .46, .55, .24, .52)
    # Schräggesims mit Zahnschnitt
    r = [(-.95, YT - .02), (c, AP + .25), (L + .95, YT - .02)]
    g.sweep('Stone', r, [(-.80, 0), (-.80, .06), (-.55, .10), (-.50, .24), (-.40, .28), (-.36, .74), (-.24, .80), (-.05, .96), (.02, .94), (.02, -2.6), (-.8, -2.6), (-.8, 0)], w=w, plane='v', caps=True, age=.48, ash=0)
    vor, g.grp = g.grp, 'nah'
    for q in (-1, 1):
        for i in range(27):
            t = .03 + .94 * i / 27
            s, y = c + q * (c + .5) * (1 - t), YT + (AP - YT) * t - .10
            g.box(w, s - .13, s + .13, y - .34, y - .04, .20, .62, faces='flrb', **k_(.55))
    g.grp = vor
    # Rückseite und schmales Satteldach
    b = Wand([Q(GR_, DR - 2.2), Q(GL_, DR - 2.2)])
    X = [(0, 11.5), (L, 11.5), (L, YT), (c, AP), (0, YT)]
    A, N = b.map(np.array([p[0] for p in X]), np.array([p[1] for p in X]), np.zeros(5), np.repeat([[0, 0, 1.0]], 5, 0))
    g.add('Ziegel', A, N, np.array(X), [(0, 1, 2), (0, 2, 4), (4, 2, 3)], age=.45, ash=1.0)
    # Akroter: Postament mit Voluten, darauf die große Vase
    x, z = w.xz(c, -.9)
    k = k_(.35)
    schacht(g, w, c - 1.35, c + 1.35, AP - .5, AP + .62, -1.9, .35, **k)
    g.sweep('Stone', [w.xz(c - 1.35, -1.9), w.xz(c - 1.35, .35), w.xz(c + 1.35, .35), w.xz(c + 1.35, -1.9)], [(0, AP + .4), (.14, AP + .5), (.16, AP + .66), (-.7, AP + .7)], closed=True, **k)
    schacht(g, w, c - .72, c + .72, AP + .66, AP + 1.75, -1.55, 0, **k)
    for q in (-1, 1):
        g.scheibe(w, c + q * .82, AP + 1.32, [(.30, -1.3), (.30, .02), (.20, .10), (.10, .04), (0, .12)], 12, **k_(.7))
    schacht(g, w, c - .82, c + .82, AP + 1.72, AP + 1.90, -1.65, .1, **k)
    wangen(g, w, c - .82, c + .82, AP + 1.72, AP + 1.90, -1.65, .1, faces='b', **k)
    V0 = AP + 1.88
    g.lathe('Stone', (x, z), [(.62, V0), (.62, V0 + .12), (.34, V0 + .22), (.26, V0 + .40), (.34, V0 + .52), (.40, V0 + .56), (.62, V0 + .80), (.78, V0 + 1.08), (.80, V0 + 1.30), (.70, V0 + 1.62), (.48, V0 + 1.86), (.40, V0 + 1.94),
                              (.44, V0 + 2.0), (.30, V0 + 2.10), (.16, V0 + 2.36), (.10, V0 + 2.66), (.03, V0 + 2.86), (0, V0 + 2.88)], 20, **k)
    vor, g.grp = g.grp, 'nah'
    for i in range(12):
        a = math.tau * i / 12
        g.tube('Stone', [(x + rr * math.cos(a), V0 + y, z + rr * math.sin(a)) for rr, y in ((.42, .56), (.66, .80), (.82, 1.08), (.84, 1.30))], [.03, .06, .07, .03], 5, **k)
    g.grp = vor
    # Fallrohre neben den Pfeilern
    for s in (4.35, L - 4.35):
        rohr(g, w, s, PLATZ, 15.6, .18, .08)
    g.kol([Q(GL_, DR + V), Q(GR_, DR + V), Q(GR_, DR - 2.2), Q(GL_, DR - 2.2)], PLATZ - 1, YT)
    return w


# ---------------------------------------------------------------- Eingangsrotunde
def rotundenachse(g, w, s, eingang=False):
    """eine Achse: Rundbogen im Sockelgeschoss, darüber hohes Fenster mit rotem Zwischenfeld zwischen gestelzten Pilastern"""
    k = k_(.28)
    e = -.42
    fo = Op(s, 1.92, 6.45, YA0 - .02)
    # Laibung und Fensterfüllung
    g.fenster(w, fo, .45, frame=None, cols=1, rows=1, bar=.001, rahmen=.10, glas='FensterRot', holz='FensterRot', sill=False, **k)
    g.raum = 1
    g.rect(w, s - .84, s + .84, 9.50, 11.20, e + .02, 'GlasHaus', **N0)
    for x in (-.40, 0, .40):
        g.box(w, s + x - .025, s + x + .025, 9.5, 11.2, e, e + .07, 'FensterRot', faces='flr', **N0)
    for y in (10.05, 10.62):
        g.box(w, s - .84, s + .84, y - .025, y + .025, e, e + .07, 'FensterRot', faces='ftb', **N0)
    g.tube('FensterRot', [(*(lambda p: (p[0], y, p[1]))(w.xz(s + x, e + .05)),) for x, y in ((-.40, 9.5), (.40, 11.2))], .02, 4, **N0)
    g.tube('FensterRot', [(*(lambda p: (p[0], y, p[1]))(w.xz(s + x, e + .05)),) for x, y in ((.40, 9.5), (-.40, 11.2))], .02, 4, **N0)
    for y0, y1, t in ((9.32, 9.50, .16), (8.62, 8.74, .10), (7.62, 7.78, .14)):
        g.box(w, s - .96, s + .96, y0, y1, e, e + t, 'FensterRot', c=.02, **N0)
    g.sweep('FensterRot', [(s - .72, 7.78), (s - .36, 8.10), (s, 8.20), (s + .36, 8.10), (s + .72, 7.78)], [(-.10, e), (-.10, e + .14), (0, e + .16), (0, e)], w=w, plane='v', caps=True, **N0)
    for x in (-.56, 0, .56):
        g.rect(w, s + x - .17, s + x + .17, 6.62, 7.50, e + .03, 'GlasHaus', **N0)
    for x in (-.30, .30):
        g.box(w, s + x - .07, s + x + .07, 6.5, 7.6, e, e + .10, 'FensterRot', c=.02, **N0)
    # Brüstungsfeld
    g.box(w, s - .92, s + .92, 5.62, 6.30, 0, .06, c=.02, **k_(.38))
    # Pilasterstreifen mit Festons, außen glatte Felder
    for q in (-1, 1):
        x = s + q * 1.32
        g.box(w, x - .30, x + .30, 6.50, YA0, 0, .13, faces='flr', c=.02, **k)
        g.box(w, x - .36, x + .36, YB + .02, 6.42, 0, .22, faces='flrt', c=.03, **k_(.80))
        g.box(w, x - .34, x + .34, 6.42, 6.62, 0, .18, c=.02, **k_(.6))
        X = w.xz(x, .15)
        g.fig('maske', X[0], 10.95, X[1], w.yaw(x), .42)
        vor, g.grp = g.grp, 'nah'
        for j in range(6):
            y = 10.82 - .20 * j
            g.leaf((X[0], y, X[1]), np.array([math.sin(0), 0, 0]) + (lambda n: np.array([n[0], 0, n[1]]))(w.at(np.array([x]))[1][0]), np.array([0, -1.0, 0]), .30, .30 - .03 * j, .08, 'Stone', nu=2, nv=3, lobes=False, **k_(.55))
        g.grp = vor
        f0, f1 = sorted((s + q * 1.66, s + q * 2.30))
        g.box(w, f0, f1, 6.62, YA0 - .12, 0, .05, faces='flrtb', c=.02, **k)
        g.box(w, f0 - .03, f1 + .03, YB + .02, 6.42, 0, .16, faces='flrt', c=.03, **k_(.78))
    # Sockelgeschoss: Rundbogen mit Fächer aus Keilsteinen, Schlussstein bis ans Gurtgesims
    bo = Op(s, 2.9 if eingang else 2.7, PLATZ + .12 if eingang else .95, 2.72, 'arch')
    g.raum = 0
    if eingang:
        g.fenster(w, bo, .8, frame=None, cols=4, rows=1, bar=.06, rahmen=.12, glas='GlasHaus', holz='TuerHolz', sill=False, age=.7, ash=0)
        tuer(g, w, s, 2.6, PLATZ + .12, 2.62, -.70, 2, 3, 'TuerHolz')
        g.box(w, s - 1.45, s + 1.45, 2.58, 2.80, -.74, -.54, 'TuerHolz', **N0)
    else:
        g.fenster(w, bo, .55, frame=None, cols=5, rows=4, bar=.045, rahmen=.09, glas='GlasHaus', holz='FensterRot', age=.75, ash=0)
    r = bo.w / 2
    n = 9
    for j in range(n):
        a0, a1 = math.pi * j / n, math.pi * (j + 1) / n
        ym = YB - .52
        f = lambda a, h: (s - h * math.cos(a), 2.72 + h * math.sin(a))
        top = lambda a: min((ym - 2.72) / max(.05, math.sin(a)), (2.25 if j % 2 else 2.0) / max(.05, abs(math.cos(a))), r + 1.35)
        ra = lambda a: top(a)
        q = [f(a0 + .01, r), f(a0 + .01, ra(a0 + .02)), f(a1 - .01, ra(a1 - .02)), f(a1 - .01, r)]
        LB.brocken(g, w, q, -.02, .10 + (.14 if j == n // 2 else .03 * (j % 2)), 900 + 10 * int(s * 3) + j, alt=.66, n=2, rau=.0)
    return fo, bo


def rotunde(g):
    k = k_(.35)
    # drei Wandstücke: Westbogen, gerade Eingangsachse, Ostbogen
    G0 = 18.0
    w1, w3 = Wand(zug(RW, -90, -G0, 40), True, .45), Wand(zug(RW, G0, 90, 40), True, .45)
    w2 = Wand([pol(-G0, RW), pol(G0, RW)])
    s_ = lambda gr: (gr + 90) / 72 * w1.L if gr <= -G0 else (gr - G0) / 72 * w3.L
    for w, mitten, ein in ((w1, (-72, -36), False), (w2, (None,), True), (w3, (36, 72), False)):
        fo, bo = [], []
        for gr in mitten:
            a, b = rotundenachse(g, w, w.L / 2 if ein else s_(gr), ein)
            fo.append(a)
            bo.append(b)
        g.panel(w, 0, w.L, YB, YA0 + .1, fo, age=.30, ash=.4)
        g.panel(w, 0, w.L, .9, YB, bo if not ein else [Op(o.c, o.w, .9, o.y1, 'arch') for o in bo], mat='Bossen', age=.72, ash=1.0)
        g.panel(w, 0, w.L, PLATZ - .8, .9, [Op(o.c, o.w, PLATZ - .8, .9) for o in bo] if ein else [], d=.02, age=.92, ash=.8)
    # Pfeiler: große dunkle Quader vom Boden bis ans Gebälk
    pf = [(w1, 1.0, 1.7), (w1, s_(-54), 1.36), (w1, w1.L - .68, 1.36), (w3, .68, 1.36), (w3, s_(54), 1.36), (w3, w3.L - 1.0, 1.7)]
    V = .72
    for w, s, b in pf:
        v = V if b < 1.5 else .45
        g.sweep('Stone', kropf(w, [(s, b + .30, v + .15)], s - b / 2 - .16, s + b / 2 + .16), [(0, PLATZ - .8), (0, .75), (-.05, .85), (-.13, .95), (-.15, 1.0)], caps=True, **k_(.95))
        rustika(g, w, s, b, .95, 10.85, v, .02, mat='Stone', h=1.24, age=.90)
        g.sweep('Stone', kropf(w, [(s, b, v)], s - b / 2 - .03, s + b / 2 + .03), [(0, 10.84), (.05, 10.88), (.05, 10.98), (.01, 11.02), (.01, 11.12), (.10, 11.24), (.12, YA0), (-.2, YA0 + .01)], caps=True, **k_(.6))
    # Gurtgesims über dem Sockelgeschoss zwischen den Pfeilern
    for w, a, b in ((w1, 1.85, s_(-54) - .68), (w1, s_(-54) + .68, w1.L - 1.36), (w3, 1.36, s_(54) - .68), (w3, s_(54) + .68, w3.L - 1.85)):
        g.sweep('Stone', w.teil(a, b), [(0, YB - .5), (.05, YB - .46), (.05, YB - .34), (.14, YB - .28), (.24, YB - .16), (.24, YB - .04), (0, YB + .03)], **k_(.85))
    g.sweep('Stone', w2.teil(0, w2.L), [(0, YB - .5), (.05, YB - .46), (.05, YB - .34), (.14, YB - .28), (.24, YB - .16), (.24, YB - .04), (0, YB + .03)], **k_(.85))
    # Gebälk, über den Pfeilern verkröpft, über dem Eingang als gerade Front
    K = (YA1 - YA0) / 1.9
    l1 = kropf(w1, [(1.0, 1.7, .45), (s_(-54), 1.36, V)], 0, w1.L - 1.36)
    l3 = kropf(w3, [(s_(54), 1.36, V), (w3.L - 1.0, 1.7, .45)], 1.36, w3.L)
    vorn = [w2.xz(-.95, .15), w2.xz(-.95, .98), w2.xz(w2.L + .95, .98), w2.xz(w2.L + .95, .15)]
    U = l1 + vorn + l3
    kranz(g, U, YA0, alt=.40, k=K)
    for w, p in ((w2, .98),):
        schrift(g, w, w.L / 2, YA0 + .72, .46, 'KUNSTAKADEMIE', p + .03 * K + .02, 'Stone', dick=.17, alt=.75)
        g.box(w, -.95, w.L + .95, YA0, YA0 + .02, .0, .98, faces='b', **k_(.6))
        for x in (-.32, w.L + .32):                     # Kämpferstücke über den Pfeilern
            g.box(w, x - .62, x + .62, YA0 - .02, YA0 + .05, .2, .97, faces='flrb', **k_(.6))
    # Segmentgiebel mit vergoldetem Wappen, Akanthus und zwei Sitzfiguren
    c, d = w2.L / 2, .98
    HW, ST = w2.L / 2 + 1.75, 2.05
    R = (HW ** 2 + ST ** 2) / (2 * ST)
    y0 = YA1 + .04
    hy = lambda x: y0 + ST - R + math.sqrt(R * R - x * x)
    bo = [(c + x, hy(x)) for x in np.linspace(-HW, HW, 25)]
    F = [(c - HW, y0)] + [(x, y - .3) for x, y in bo[2:-2]] + [(c + HW, y0)]
    A, N = w2.map(np.array([p[0] for p in F]), np.array([p[1] for p in F]), np.full(len(F), d - .05), np.repeat([[0, 0, 1.0]], len(F), 0))
    g.add('Stone', A, N, np.array(F), [(0, i, i + 1) for i in range(1, len(F) - 1)], **k_(.70))
    g.sweep('Stone', bo, [(-.44, d - .1), (-.44, d + .10), (-.32, d + .14), (-.30, d + .60), (-.18, d + .66), (0, d + .82), (.03, d + .80), (.03, -1.2)], w=w2, plane='v', caps=True, **k_(.52))
    vor, g.grp = g.grp, 'nah'
    for i in range(17):
        x = -HW * .92 + HW * 1.84 * i / 16
        g.box(w2, c + x - .13, c + x + .13, hy(x) - .62, hy(x) - .40, d, d + .52, faces='flrb', **k_(.55))
    g.grp = vor
    X = w2.xz(c, d + .22)
    g.fig('landeswappen', X[0], y0 + .10, X[1], w2.yaw(c), 1.75, 'Gold')
    for q in (-1, 1):
        akanthus_(g, w2, [(c + q * .62, y0 + .35), (c + q * 1.3, y0 + .75), (c + q * 2.1, y0 + .38), (c + q * 2.9, y0 + .30)], .20, .10, .55, d + .02, 'Stone', .75, 14)
        x = c + q * 1.95
        X = w2.xz(x, d + .25)
        g.fig('sitz_l' if q < 0 else 'sitz_r', X[0], hy(1.95) - .50, X[1], w2.yaw(c) - q * .60, 3.0, 'Patina')
    g.box(w2, c - .45, c + .45, y0 + ST - .1, y0 + ST + .35, d - .8, d + .3, c=.05, **k_(.85))
    # Dach hinter dem Segmentgiebel läuft in die Kuppel
    H_ = [(*(lambda p: (p[0], y, p[1]))(w2.xz(s, .1)),) for s, y in bo]
    H2 = [(*(lambda p: (p[0], y + .0, p[1]))(w2.xz(s, -3.2)),) for s, y in bo]
    for i in range(len(bo) - 1):
        g.dach('ZinkDach', [H_[i], H_[i + 1], H2[i + 1], H2[i]])
    # Zinkkuppel mit aufgesetzten Rippen
    m = pol(0, 0)
    pr = [(11.3, YA1 - .02), (11.0, YA1 + .22), (10.75, YA1 + .30), (10.72, YA1 + .48), (10.45, YA1 + .56), (10.42, 14.35), (10.25, 14.95), (9.75, 15.65), (8.95, 16.28), (7.85, 16.78), (6.55, 17.12), (5.35, 17.28), (5.05, 17.30), (5.02, 17.62), (4.72, 17.68)]
    mond = lambda prof, segs, mat, **kk: bogenlathe(g, m, prof, -92, 92, segs, mat, **kk)
    mond([(10.6, YA1 - .03)] + pr, 60, 'ZinkDach', **k_(.38))
    KU = [(r, y) for r, y in pr[5:12]]
    for gr in (-54, -18, 18, 54):
        for e in (-1.1, 1.1):
            L = [(*(lambda p: (p[0], y + .05, p[1]))(pol(gr + e * 10.4 / r * .9, r)),) for r, y in weich(KU, 2)]
            g.tube('ZinkDach', L, .055, 5, **k_(.3))
        vor, g.grp = g.grp, 'nah'
        W = weich(KU, 2)
        for r, y in W[1:-1:1]:
            p = pol(gr, r - .02)
            g.lathe('ZinkDach', p, [(.13, y + .02), (.13, y + .10), (.06, y + .14), (0, y + .15)], 7, **k_(.6))
        g.grp = vor
        X = pol(gr, 10.95)
        g.fig('maske', X[0], YA1 + .62, X[1], yaw_nach(gr), .85, 'Patina')
    # Laterne: Fensterband zwischen Löwenpfeilern, Gesims, Palmettenkranz, Kegeldach
    mond([(4.62, 17.6), (4.62, 17.88), (4.36, 17.92)], 48, 'ZinkDach', **k_(.4))
    mond([(4.22, 17.9), (4.22, 19.12)], 48, 'GlasHaus', **N0)
    for y in (17.95, 19.05):
        mond([(4.27, y - .05), (4.30, y - .05), (4.30, y + .05), (4.27, y + .05)], 48, 'FensterRot', **N0)
    for i in range(9):
        gr = -90 + 22.5 * i
        b = 3.2
        for e in (0,):
            p0, p1 = pol(gr - b, 4.24), pol(gr + b, 4.24)
            v = Wand([p0, p1])
            g.box(v, 0, v.L, 17.88, 19.14, -.05, .26, 'ZinkDach', faces='flrt', c=.02, **k_(.45))
        X = pol(gr, 4.55)
        g.fig('loewe', X[0], 18.72, X[1], yaw_nach(gr), .62, 'Zink')
        for e in (-7.2, 7.2):
            if -90 < gr + e < 90:
                q0, q1 = pol(gr + e, 4.27), pol(gr + e, 4.27)
                g.tube('FensterRot', [(q0[0], 17.9, q0[1]), (q1[0], 19.1, q1[1])], .035, 4, **N0)
        X = pol(gr, 4.86)
        g.fig('maske', X[0], 19.98, X[1], yaw_nach(gr), .55, 'Zink')
    mond([(4.36, 19.08), (4.42, 19.12), (4.42, 19.24), (4.75, 19.32), (4.98, 19.42), (5.02, 19.60), (4.92, 19.66), (4.62, 19.70), (4.62, 20.02), (4.70, 20.06), (4.70, 20.16), (4.45, 20.22), (.85, 21.72), (.85, 21.86), (.70, 21.95), (.62, 22.18), (0, 22.30)], 48, 'ZinkDach', **k_(.35))
    # Eingangsstufe
    for i in range(2):
        g.box(w2, c - 1.75 - .3 * i, c + 1.75 + .3 * i, PLATZ - .3, PLATZ + .13 - .10 * i, -.4, .55 + .32 * i, faces='flrt', **k_(.6))
    g.kol(zug(RW, -90, -G0, 6) + zug(RW, G0, 90, 6), PLATZ - 1, 16.0)
    for w, s, b in pf:
        g.kol([w.xz(s - b / 2, -.2), w.xz(s - b / 2, V), w.xz(s + b / 2, V), w.xz(s + b / 2, -.2)], PLATZ - 1, YA0)


def yaw_nach(gr):
    """Drehung einer Figur, die an der Rotunde nach außen blickt"""
    a, b = pol(gr, 1.0), pol(gr, 2.0)
    n = (b[0] - a[0], b[1] - a[1])
    return math.atan2(-n[0], -n[1])


def bogenlathe(g, m, prof, g0, g1, segs, mat, **k):
    """Drehfläche über einem Winkelbereich der Rotunde, Außenseite sichtbar"""
    pr = np.array(prof, float)
    ln = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(pr, axis=0).T))])
    segs = max(3, segs // (4 if lmlib.FLACH else 2)) if lmlib.GROB else segs
    a = np.radians(np.linspace(g0, g1, segs + 1))
    c = np.array(pol(0, 0))
    ex, ez = np.array(pol(90, 1)) - c, np.array(pol(0, 1)) - c
    D = np.sin(a)[:, None] * ex + np.cos(a)[:, None] * ez
    # je Profilstück eine eigene Fläche, damit Kanten scharf bleiben, flache Übergänge werden gemittelt
    tn = np.diff(pr, axis=0)
    nn = np.stack([tn[:, 1], -tn[:, 0]], 1) / np.maximum(1e-9, np.hypot(*tn.T))[:, None]
    for j in range(len(pr) - 1):
        na = nn[j] if j == 0 or nn[j] @ nn[j - 1] < .86 else (nn[j] + nn[j - 1]) / np.linalg.norm(nn[j] + nn[j - 1])
        nb = nn[j] if j == len(nn) - 1 or nn[j] @ nn[j + 1] < .86 else (nn[j] + nn[j + 1]) / np.linalg.norm(nn[j] + nn[j + 1])
        V = np.stack([np.stack([c[0] + D[:, 0] * r, np.full(len(a), y), c[1] + D[:, 1] * r], 1) for r, y in (pr[j], pr[j + 1])], 1)
        N = np.stack([np.stack([D[:, 0] * n[0], np.full(len(a), n[1]), D[:, 1] * n[0]], 1) for n in (na, nb)], 1)
        U = np.stack([np.stack([a * 9.0, np.full(len(a), l)], 1) for l in (ln[j], ln[j + 1])], 1)
        g.grid(mat, V, N, U, **k)


# ---------------------------------------------------------------- Zwischenbauten zur Straße
def zwischenbauten(g):
    # West: geschlossene Bossenwand mit Attika
    w = Wand([Q(WM + WH, -15.4), Q(GL_, -15.4)])
    LB.bossen(g, w, 0, w.L, YB, 12.0, [], 0, .80)
    LB.erdgeschoss(g, w, 0, w.L, [], .25, HOF, .84)
    g.sweep('Stone', w.teil(0, w.L), SOCKELGESIMS[:-1] + [(-.1, YB + .02)], **k_(.9))
    kranz(g, w.teil(0, w.L), 12.0, alt=.5, mod=True, k=.68)
    g.sweep('Stone', w.teil(0, w.L), [(.10, 13.28), (.10, 13.5), (0, 13.56), (0, 14.05), (.10, 14.12), (.12, 14.28), (-.4, 14.32), (-.42, 14.28), (-.42, 12.0)], **k_(.45))
    # Ost: heller Bau mit einem Fenster, Balustrade, unten Bogen in den Hof
    w = Wand([Q(GR_, -15.2), Q(-.37, -15.2)])
    c = 4.0
    g.raum = 0
    f = fen(g, w, c, 1.3, 6.45, 9.0, 'rect', .40, frame=[(.22, 0), (.22, .10), (.14, .14), (.05, .10), (0, .05)], cols=2, rows=3, bank=True, alt=.35, holz='FensterRot')
    g.panel(w, 0, w.L, YB, 11.0, [f], age=.30, ash=.7)
    for q in (-1, 1):
        konsole(g, w, c + q * .92, 8.75, 9.5, .20, .26, **k_(.4))
    g.box(w, c - 1.1, c + 1.1, 9.42, 9.56, 0, .28, c=.02, **k_(.4))
    haube(g, w, c, 9.56, 2.3, 'drei', .62, .15, .34, age=.45, ash=0)
    t = Op(c, 2.5, HOF, 3.55, 'seg', .45)
    g.fenster(w, t, .7, frame=None, cols=2, rows=1, bar=.08, rahmen=.12, glas='Kuebel', holz='FensterRot', sill=False, age=.8, ash=0)
    LB.bossen(g, w, 0, w.L, HOF - .6, YB - .4, [t], 0, .74)
    for i in range(5):
        a0, a1 = -1 + .4 * i, -1 + .4 * (i + 1)
        LB.brocken(g, w, [(c + a0 * .95, 3.98 - .25 * a0 * a0), (c + a0 * 1.45, YB - .5), (c + a1 * 1.45, YB - .5), (c + a1 * .95, 3.98 - .25 * a1 * a1)], -.02, .08 + (.10 if i == 2 else 0), 40 + i, alt=.5, n=2, rau=0)
    g.sweep('Stone', w.teil(0, w.L), SOCKELGESIMS[:-1] + [(-.1, YB + .02)], **k_(.8))
    g.sweep('Stone', w.teil(0, w.L), [(0, 10.95), (.05, 11.0), (.05, 11.2), (.20, 11.32), (.34, 11.42), (.38, 11.62), (.38, 11.74), (-.5, 11.80)], **k_(.55))
    g.balustrade(w, 1.0, w.L - .5, 11.78, 1.15, .34, 0, .36, r=.115, age=.4)
    for s in (.7, w.L - .3):
        g.pfosten(w, s, .55, 11.78, 1.25, .46, 0, age=.45)
    g.kol([Q(WM + WH, -15.4), Q(GL_, -15.4), Q(GL_, -20), Q(WM + WH, -20)], HOF - 1, 14)
    g.kol([Q(GR_, -15.2), Q(-.37, -15.2), Q(-.37, -20), Q(GR_, -20)], HOF - 1, 12)


# ---------------------------------------------------------------- Hofseiten und niedrige Dächer
RING = [(-51.5, -40.5), (-50.8, -38.1), (-49.9, -37.0), (-47.6, -34.8), (-45.6, -33.6), (-42.6, -33.1), (-3.4, -33.3), (-3.1, -34.9), (-2.3, -37.0), (-0.1, -39.0), (2.5, -39.9), (4.8, -39.8), (4.6, -63.1)]
KT = [(0, 0), (.05, .02), (.05, .28), (.10, .32), (.02, .36), (.02, .62), (.08, .68), (.12, .74), (.36, .80), (.38, .92), (.48, 1.02), (.50, 1.10), (-.3, 1.16)]


def hofwand(g, P, n, alt=.45, gross=True):
    """Ziegelwand mit Bogenfenstern und Sandsteinbändern"""
    w = Wand([Q(*p) for p in P], len(P) > 2, .6)
    ops = []
    g.raum = 1
    for i in range(n):
        s = w.L * (i + .5) / n
        if gross:
            ops.append(fen(g, w, s, 1.6, 6.3, 8.6, 'arch', .42, frame=AN.RO, cols=3, rows=4, alt=.45, holz='FensterRot'))
        ops.append(fen(g, w, s, 1.3, 1.2, 3.3, 'seg', .42, frame=AN.RO, cols=2, rows=3, alt=.55, rise=.22, holz='FensterRot'))
    lochwand(g, w, 0, w.L, HOF - .6, YN, ops, mat='Ziegel', age=alt, ash=1.0)
    for y in (5.3, 8.2):
        x = 0
        for o in sorted((o for o in ops if o.y0 < y < o.y1 + .3), key=lambda o: o.c):
            g.box(w, x, o.a - .30, y, y + .24, 0, .05, faces='ftb', **k_(.5))
            x = o.b + .30
        g.box(w, x, w.L, y, y + .24, 0, .05, faces='ftb', **k_(.5))
    g.sweep('Stone', w.teil(0, w.L), [(.10, HOF - .5), (.10, .55), (0, .62)], **k_(.85))
    return w


def hofseiten(g):
    # Wandfolge im Umlaufsinn: der Hof liegt innen, die Wände blicken in den Hof
    west = [(-52.1, -62.6)] + RING[:1]
    for P, n in ((west, 4), (RING[0:6], 2), (RING[5:7], 7), (RING[6:12], 2), (RING[11:13], 4)):
        q = Wand([Q(*p) for p in P])
        _, nn = q.at(np.array([q.L / 2]))
        m = np.array(q.xz(q.L / 2, 0)) + nn[0] * 2
        innen = np.array(Q(-25, -48))
        if (innen - m) @ nn[0] < 0:
            P = P[::-1]
        hofwand(g, P, n)
    U = [Q(-52.1, -62.6)] + [Q(*p) for p in RING]
    v = Wand(U)
    _, nn = v.at(np.array([.5]))
    if (np.array(Q(-25, -48)) - np.array(U[0])) @ nn[0] < 0:
        U = U[::-1]
    g.sweep('Stone', U, [(a, YN + b) for a, b in KT], caps=True, **k_(.5))
    # Westwände zur Zufahrt
    for P in ([(-55.6, -33.4), (-55.8, -39.3)], [(-62.7, -39.3), (-67.0, -39.2)], [(-67.0, -39.2), (-68.2, -62.0)]):
        q = Wand([Q(*p) for p in P])
        _, nn = q.at(np.array([q.L / 2]))
        # Die Wände sind Kanten des Trakts: Innenseite dort, wo die Mitte des Trakts liegt
        if nn[0] @ (np.array(Q(-58, -50)) - np.array(Q(*np.mean(P, 0)))) > 0:
            P = P[::-1]
        w = Wand([Q(*p) for p in P])
        g.panel(w, 0, w.L, HOF - 3.0, YN, [], mat='Putz', age=.45, ash=0)
        g.sweep('Stone', w.teil(0, w.L), [(a, YN + b) for a, b in KT], **k_(.5))
    # höherer Trakt hinter der Apsis
    B = [Q(-55.7, -33.6), Q(-55.8, -41.0), Q(-62.8, -40.8), Q(-62.3, -31.6), Q(-57.7, -31.7)]
    B = B if flaeche2(B) < 0 else B[::-1]
    for i in range(5):
        w = Wand([B[i], B[(i + 1) % 5]])
        g.panel(w, 0, w.L, HOF - .8, 14.9, [], mat='Putz', age=.42, ash=0)
    g.sweep('Stone', B, [(0, 14.5), (.12, 14.6), (.16, 14.86), (-.5, 14.95)], closed=True, **k_(.5))
    deck(g, 'ZinkDach', B, 14.9, **k_(.4))
    # Flachdächer der niedrigen Trakte
    D = [(-52.1, -62.6)] + RING + [(6.8, -62.5), (19.8, -62.6), (19.9, -37.0), (15.9, -37.8), (10.6, -37.0), (5.8, -34.5), (2.3, -30.4), (0.3, -25.4), (0.0, -21.7), (0.0, -15.3), (-47.7, -15.5), (-47.7, -19.0), (-50.6, -18.9), (-50.5, -30.2), (-51.7, -32.6), (-55.6, -33.4), (-56.0, -41.2), (-62.8, -40.8), (-62.7, -39.3), (-67.0, -39.2), (-68.2, -62.0), (-55.2, -62.1)]
    deck(g, 'ZinkDach', [Q(*p) for p in D], YN + 1.12, **k_(.4))
    # Oberlichtaufbauten hinter der Giebelwand
    for a, b in ((-36.7, -29.8), (-17.6, -10.6)):
        kasten_dach(g, a - 1.1, b + 1.0, -27.6, -22.9, 15.7, 16.6)
        kasten_dach(g, a, b, -24.0, -16.0, 17.6, 19.6)
    # Oberlicht des Saals zwischen den Aufbauten und niedrige Aufsätze über den Zwischenbauten
    kasten_dach(g, -28.5, -18.8, -28.0, -15.9, 13.3, 14.1, True)
    for a, b in ((-46.6, -43.2), (-5.4, -1.6)):
        kasten_dach(g, a, b, -28.6, -24.6, 14.2, 15.9)
    kasten_dach(g, 10.0, 17.8, -57.2, -43.2, 13.2, 15.6, True)
    # Ostwand zum kleinen Hof am Lipsiusbau
    w = Wand([Q(19.85, -37.3), Q(19.8, -62.6)])
    _, nn = w.at(np.array([1.0]))
    if nn[0] @ (np.array(Q(30, -50)) - np.array(Q(19.8, -50))) < 0:
        w = Wand([Q(19.8, -62.6), Q(19.85, -37.3)])
    g.panel(w, 0, w.L, HOF - .8, YN, [], mat='Ziegel', age=.45, ash=1.0)
    g.sweep('Stone', w.teil(0, w.L), [(a, YN + b) for a, b in KT], **k_(.5))
    # Verbindungsbau: zwei Segmentgiebel mit dunklen Figuren zum Hof
    w = Wand([Q(4.6, -63.1), Q(4.8, -39.8)])
    _, nn = w.at(np.array([1.0]))
    if nn[0] @ (np.array(Q(-20, -50)) - np.array(Q(4.7, -50))) < 0:
        w = Wand([Q(4.8, -39.8), Q(4.6, -63.1)])
    for s in (w.L * .27, w.L * .73):
        HW, ST, y0 = 2.6, 1.25, YN + 1.1
        R = (HW ** 2 + ST ** 2) / (2 * ST)
        bo = [(s + x, y0 + ST - R + math.sqrt(R * R - x * x)) for x in np.linspace(-HW, HW, 15)]
        F = [(s - HW, y0 - .1)] + [(x, y - .1) for x, y in bo[1:-1]] + [(s + HW, y0 - .1)]
        A, N = w.map(np.array([p[0] for p in F]), np.array([p[1] for p in F]), np.full(len(F), .1), np.repeat([[0, 0, 1.0]], len(F), 0))
        g.add('Ziegel', A, N, np.array(F), [(0, i, i + 1) for i in range(1, len(F) - 1)], age=.4, ash=1.0)
        g.sweep('Stone', bo, [(-.24, .05), (-.24, .2), (-.12, .3), (0, .42), (.03, .40), (.03, -.6)], w=w, plane='v', caps=True, **k_(.5))
        A, N = w.map(np.array([p[0] for p in F]), np.array([p[1] + .1 for p in F]), np.full(len(F), -.58), np.repeat([[0, 0, -1.0]], len(F), 0))
        g.add('Ziegel', A, N, np.array(F), [(0, i + 1, i) for i in range(1, len(F) - 1)], age=.4, ash=1.0)          # Rückseite, vom Dach und von der Kuppel zu sehen
        X = w.xz(s, -.15)
        g.box(w, s - .45, s + .45, y0 + ST - .15, y0 + ST + .2, -.5, .3, **k_(.7))
        g.fig('fluegelknabe_a' if s < w.L / 2 else 'fluegelknabe_b', X[0], y0 + ST + .18, X[1], w.yaw(s), 1.75, 'Patina')
    # rundes Türmchen im Hofwinkel mit Zinkhaube
    c = Q(2.2, -35.2)
    g.lathe('Stone', c, [(2.55, YN + 1.0), (2.55, 13.4), (2.7, 13.5), (2.85, 13.7), (2.85, 13.86), (2.5, 13.95)], 28, **k_(.5))
    g.lathe('ZinkDach', c, [(2.75, 13.86), (2.6, 14.3), (2.25, 15.1), (1.6, 16.0), (.85, 16.7), (.42, 17.05), (.34, 17.3), (.40, 17.45), (.12, 17.7), (.05, 18.4), (0, 18.45)], 28, **k_(.4))


def kasten_dach(g, a, b, d0, d1, y0, y1, glas=False):
    """Aufbau auf dem Flachdach: Zinkwände, flaches Satteldach mit Glasfeldern"""
    R = [Q(a, d1), Q(b, d1), Q(b, d0), Q(a, d0)]
    R = R if flaeche2(R) < 0 else R[::-1]
    for i in range(4):
        w = Wand([R[i], R[(i + 1) % 4]])
        g.panel(w, 0, w.L, YN + 1.0, y0, [], mat='ZinkDach', **k_(.45))
    h = lambda p, y: (p[0], y, p[1])
    m = (a + b) / 2
    o = .25
    for x in (a - o, b + o):
        X = [h(Q(x, d0 - o), y0), h(Q(x, d1 + o), y0), h(Q(m, d1 + o), y1), h(Q(m, d0 - o), y1)]
        g.dach('GlasDach' if glas else 'ZinkDach', X)
        g.poly('ZinkDach', [(p[0], p[1] - .02, p[2]) for p in X], n=(0, -1, 0), **k_(.5))           # Untersicht des Überstands
        if glas:
            for i in range(12):
                p, q = [np.array(X[j]) * (1 - i / 11) + np.array(X[k]) * i / 11 for j, k in ((0, 1), (3, 2))]
                g.tube('ZinkDach', [p + [0, .04, 0], q + [0, .04, 0]], .035, 4, **k_(.3))
    for d in (d0, d1):
        p, q, r = h(Q(a, d), y0), h(Q(b, d), y0), h(Q(m, d), y1)
        n = (np.array(Q(0, 1)) - np.array(Q(0, 0))) * (1 if d == max(d0, d1) else -1)
        g.poly('ZinkDach', [p, q, r], n=(n[0], 0, n[1]), **k_(.45))


# ---------------------------------------------------------------- Vorgarten: Gitter, Torpfeiler, Hecken, Fahrradbügel
ZAUN_W = [(WM + WH + RV + .1, 0.0), (-31.6, 2.9)]
ZAUN_O = [(-17.6, 2.7), (-1.3, .9)]
PFEILER = [(-31.0, 3.0), (-28.6, 3.15), (-20.6, 3.0), (-18.2, 2.75)]


def torpfeiler(g, p):
    c = Q(*p)
    R = [Q(p[0] - .48, p[1] - .48), Q(p[0] + .48, p[1] - .48), Q(p[0] + .48, p[1] + .48), Q(p[0] - .48, p[1] + .48)]
    R = R if flaeche2(R) < 0 else R[::-1]
    g.sweep('Stone', R, [(.10, PLATZ - .5), (.10, .25), (.02, .34), (0, .38), (0, 2.45), (.05, 2.5), (.05, 2.62), (.16, 2.72), (.18, 2.92), (.12, 3.0), (-.48, 3.14)], closed=True, **k_(.86))
    g.kol(R, PLATZ - 1, 3.0)
    vor, g.grp = g.grp, 'nah'
    for i in range(4):
        w = Wand([R[i], R[(i + 1) % 4]])
        g.sweep('Stone', [(.18, .62), (.18, 2.20), (w.L - .18, 2.20), (w.L - .18, .62)], [(.05, 0), (.05, .04), (0, .05), (0, 0)], w=w, plane='v', closed=True, **k_(.9))
    g.grp = vor


def gitterfeld(g, a, b, y0, h, tor=False):
    """schmiedeeisernes Gitter zwischen zwei Punkten: Rahmen, Stäbe mit Lanzenspitzen, Ringband"""
    w = Wand([Q(*a), Q(*b)])
    L = w.L
    for y, t in ((y0 + .10, .03), (y0 + h * .36, .022), (y0 + h - .42, .03), (y0 + h - .62, .02)):
        g.box(w, 0, L, y - t, y + t, -t, t, 'Eisen', faces='ftb', **N0)
    n = int(L / .15)
    vor, g.grp = g.grp, 'nah' if not tor else 'main'
    for i in range(n + 1):
        s = L * i / n
        x, z = w.xz(s, 0)
        hh = h if i % 2 == 0 else h * .36 + .12
        g.tube('Eisen', [(x, y0 + .02, z), (x, y0 + hh - .10, z), (x, y0 + hh, z)], [.013, .013, .002], 4, **N0)
        if i % 2 == 0 and i < n:
            p = w.xz(s + .15 * L / n / .15, 0)
            g.tube('Eisen', [(p[0] + .055 * math.cos(t) * (w.xz(1, 0)[0] - w.xz(0, 0)[0]), y0 + h - .52 + .055 * math.sin(t), p[1] + .055 * math.cos(t) * (w.xz(1, 0)[1] - w.xz(0, 0)[1])) for t in np.linspace(0, math.tau, 9)], .008, 4, **N0)
    g.grp = vor
    m = max(1, int(round(L / 2.6)))
    for i in range(m + 1):
        x, z = w.xz(L * i / m, 0)
        g.tube('Eisen', [(x, y0 - .1, z), (x, y0 + h + .05, z)], .032, 6, **N0)
        g.lathe('Eisen', (x, z), [(.045, y0 + h + .03), (.06, y0 + h + .09), (.02, y0 + h + .16), (0, y0 + h + .22)], 6, **N0)


def hecke(g, a, b, y0, y1, br, rng):
    """berankter Zaun: dunkler Kern, darüber dichtes Blattwerk mit unruhiger Oberkante"""
    w = Wand([Q(*a), Q(*b)])
    v = Wand([Q(*b), Q(*a)])
    n = max(2, int(w.L / 1.1))
    ho = [y1 + rng.uniform(-.28, .22) for _ in range(n + 1)]
    for i in range(n):
        s0, s1 = w.L * i / n, w.L * (i + 1) / n
        o = min(ho[i], ho[i + 1]) - .10
        g.box(w, s0, s1, PLATZ - .1, o, -br + .06, -.06, 'Laub', faces='flrt', **N0)
        g.box(v, w.L - s1, w.L - s0, PLATZ - .1, o, .06, br - .06, 'Laub', faces='f', **N0)
        for u, d in ((w, -.05), (v, br - .05)):
            e0, e1 = (s0, s1) if u is w else (w.L - s1, w.L - s0)
            for _ in range(int((e1 - e0) * (ho[i] - y0) * 26)):
                s, y = rng.uniform(e0 - .05, e1 + .05), rng.uniform(y0, max(ho[i], ho[i + 1]) + .06)
                blatt(g, u, s, y, d + rng.uniform(-.06, .16), rng)
        for _ in range(int((s1 - s0) * br * 40)):
            blatt(g, w, rng.uniform(s0, s1), o + rng.uniform(0, .22), rng.uniform(-br, 0), rng, True)


def blatt(g, w, s, y, d, rng, oben=False):
    """einzelnes Blattbüschel als geneigtes Viereck, in den Fernstufen genügt der Heckenkörper"""
    if lmlib.GROB:
        return
    r = rng.uniform(.07, .13)
    a, nk = rng.uniform(0, math.tau), rng.uniform(-.5, .5)
    x, z = w.xz(s, d)
    _, n = w.at(np.array([s]))
    n = np.array([n[0, 0], 0, n[0, 1]])
    n = n * (.4 if oben else 1) + np.array([rng.uniform(-.5, .5), rng.uniform(.2, .9) + (1 if oben else 0), rng.uniform(-.5, .5)])
    n /= np.linalg.norm(n)
    t = np.cross(n, [math.cos(a), nk, math.sin(a)])
    t /= np.linalg.norm(t)
    b = np.cross(n, t)
    c = np.array([x, y, z])
    V = np.array([c - t * r, c - b * r * .75, c + t * r, c + b * r * .75])
    g.add('Laub', V, np.repeat(n[None], 4, 0), np.array([[0, 0], [1, 0], [1, 1], [0, 1.0]]), [(0, 1, 2), (0, 2, 3)], age=float(rng.uniform(0, .7)), ash=0)


def vorgarten(g):
    rng = np.random.default_rng(77)
    for p in PFEILER:
        torpfeiler(g, p)
    for Z in (ZAUN_W, ZAUN_O):
        w = Wand([Q(*Z[0]), Q(*Z[1])])
        g.box(w, 0, w.L, PLATZ - .5, .32, -.20, .20, faces='flrb', **k_(.84))
        g.sweep('Stone', [w.xz(0, .20), w.xz(w.L, .20)], [(0, .28), (.04, .32), (.04, .40), (-.20, .46), (-.44, .40), (-.44, .32), (-.40, .28)], caps=True, **k_(.8))
        gitterfeld(g, Z[0], Z[1], .46, 1.75)
        g.kol([w.xz(0, .2), w.xz(w.L, .2), w.xz(w.L, -.2), w.xz(0, -.2)], PLATZ - 1, 2.2)
    for a, b in ((PFEILER[0], PFEILER[1]), (PFEILER[2], PFEILER[3])):
        gitterfeld(g, (a[0] + .5, a[1]), (b[0] - .5, b[1]), PLATZ + .08, 2.5, True)
    # Einfahrt: zwei geöffnete Torflügel
    for p, q in (((PFEILER[1][0] + .52, PFEILER[1][1] - .2), (PFEILER[1][0] + .9, PFEILER[1][1] - 3.6)), ((PFEILER[2][0] - .52, PFEILER[2][1] - .2), (PFEILER[2][0] - .9, PFEILER[2][1] - 3.6))):
        gitterfeld(g, p, q, PLATZ + .08, 2.5, True)
    hecke(g, (ZAUN_W[0][0] + .4, -.35), (-32.0, 2.4), .3, 2.0, .55, rng)
    hecke(g, (-17.2, 2.1), (-1.8, .4), .3, 2.0, .55, rng)
    # Rasenflächen beidseits der Rotunde, Kanten aus Granit
    y = PLATZ + .06
    for R in ([(-46.6, -.9), (-32.4, 1.7), (-33.4, -1.6), (-35.3, -4.6), (-36.9, -8.0), (-38.6, -11.0), (-41.4, -13.0), (-46.6, -13.4)], [(-14.8, 1.4), (-1.6, -.4), (-1.6, -11.8), (-2.6, -13.2), (-4.4, -13.4), (-6.0, -12.4), (-7.2, -10.0), (-8.6, -7.2), (-10.8, -4.6), (-13.4, -2.0)]):
        P_ = [Q(*p) for p in R]
        P_ = P_ if flaeche2(P_) < 0 else P_[::-1]
        g.poly('Rasen', [(x, y, z) for x, z in P_], n=(0, 1, 0), **k_(.3))
        g.sweep('Granit', P_, [(.10, PLATZ - .3), (.10, y + .02), (.08, y + .05), (0, y + .05), (0, y - .1)], closed=True, **k_(.5))
    # Fahrradbügel am westlichen Rasen
    w = Wand([Q(-35.0, 1.0), Q(-37.0, -9.5)])
    for i in range(12):
        s = .8 + i * .85
        a, b = w.xz(s, -1.1), w.xz(s, -.35)
        g.tube('Zink', [(a[0], PLATZ, a[1]), (a[0], PLATZ + .72, a[1]), (a[0] + (b[0] - a[0]) * .15, PLATZ + .80, a[1] + (b[1] - a[1]) * .15), (a[0] + (b[0] - a[0]) * .85, PLATZ + .80, a[1] + (b[1] - a[1]) * .85), (b[0], PLATZ + .72, b[1]), (b[0], PLATZ, b[1])], .024, 5, **N0)


def bau():
    g = Geo()
    # Höhen je Bauteil nach der amtlichen Befliegung: Der Westbau wächst wie der Lipsiusbau, die Giebelwand der Aula um einen Meter, am
    # Eingangsrund stimmt die Traufe und nur die Kuppelfläche liegt etwas höher.
    westbau(g)
    heben(g, LB.HOEHEN)
    m = marke(g)
    giebelwand(g)
    heben(g, [(4.75, 0), (18.5, 1.0), (23.0, 1.0)], ab=m)
    m = marke(g)
    rotunde(g)
    heben(g, [(15.5, 0), (17.3, .45), (22.0, .7)], ab=m)
    zwischenbauten(g)
    hofseiten(g)
    vorgarten(g)
    return g


def strahler():
    L = []
    for s in (WM - 5.5, WM, WM + 5.5):
        x, z = Q(s, 7.0)
        L.append(((x, .3, z), 800.0))
    for gr in (-60, -30, 0, 30, 60):
        x, z = pol(gr, 15.5)
        L.append(((x, .3, z), 600.0))
    return L
