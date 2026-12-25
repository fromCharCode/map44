"""Internationales Congress Center, Saalgeschoss und Büroriegel: verglaste Halle mit geschwungener Elbseite unter dem weit auskragenden Dach,
darüber der 108 m lange Riegel auf Stützen, drei Fluchttreppen zur Straße, geneigte Stützen über der Freitreppe, Solarfeld."""
from kongresslib import *
from kongresslib import _r

INFO = {"file": "kongress_oben.glb", "x": OX, "z": OZ, "y": OY, "yaw": 0.0, "teilhoehe": 30.0, "zelle": 40.0, "boden": -1.0,
        "notes": "Kongresszentrum, Saalgeschoss und Büroriegel: Dachkanten aus dem Oberflächenmodell, Fassadenteilung und Stützen aus eingemessenen Fotos."}
ANSICHTEN = {}
RU0, RU1, RV0, RV1 = 40.65, 148.87, -9.35, 12.70                   # Dach des Riegels
PU0, PU1, PV0, PV1 = 40.90, 148.95, -7.90, 13.00                   # Fußbodenplatte des Riegels
GU0, GU1, GV0, GV1 = 43.33, 147.06, -5.56, 11.00                   # Glas- und Wandfluchten des Riegels
LV = 6.50                                                          # Beginn der Lamellenwand an der Stirn
DU0, DV0 = -2.45, -.50                                             # Dach des Saalgeschosses, Nordwest- und Straßenkante
DS, DO = (176.20, -.50), (172.50, 28.50)                           # Spitzen des Vordachs
REIHE = [143.55 - 10.15 * i for i in range(11)]                    # Stützen der Straßenseite
WUERFEL = [(20.4, 23.8), (28.2, 23.9), (39.2, 23.9), (44.8, 23.8), (14.8, 18.8), (20.3, 18.8), (29.4, 18.9), (35.9, 18.9), (53.9, 21.4), (63.7, 18.8), (24.5, 16.3),
           (40.3, 16.4), (48.5, 16.4), (53.8, 16.3), (59.6, 16.4), (75.4, 16.3), (8.8, 13.9), (33.9, 13.8), (13.6, 11.2), (19.3, 11.2), (89.1, 14.8), (94.3, 14.5),
           (119.7, 14.5), (126.8, 14.5), (9.9, 6.3), (25.7, 6.3)]
# Solarfeld nach dem Luftbild: Reihe (v) -> (u, Zahl der Module nebeneinander)
SOLAR = [(9.30, [(71.4, 1), (78.2, 2), (83.4, 5), (95.4, 4), (104.0, 5), (114.4, 5), (124.7, 2), (129.8, 2), (136.7, 4)]),
         (8.12, [(71.4, 1), (78.2, 2), (83.4, 5), (95.4, 4), (104.0, 5), (114.4, 5), (124.7, 2), (129.8, 2), (136.7, 4)]),
         (6.94, [(71.4, 2), (78.2, 2), (83.4, 5), (93.7, 5), (104.0, 5), (114.4, 5), (124.7, 2), (129.8, 2), (135.0, 5)]),
         (5.77, [(71.4, 2), (78.2, 2), (83.4, 5), (93.7, 5), (104.0, 5), (114.4, 5), (124.7, 2), (129.8, 2), (135.0, 5)]),
         (4.59, [(71.4, 3), (78.2, 2), (88.5, 2), (93.7, 2), (98.8, 2), (104.0, 2), (119.4, 2), (126.4, 4), (135.0, 2), (140.1, 2)]),
         (3.41, [(71.4, 3), (78.2, 2), (88.5, 2), (93.7, 2), (98.8, 2), (104.0, 2), (119.4, 2), (126.4, 4), (135.0, 2), (140.1, 2)]),
         (2.23, [(42.8, 6), (53.8, 6), (71.4, 6), (83.4, 5), (93.7, 2), (98.8, 2), (104.0, 5), (114.4, 5), (124.7, 5), (135.0, 2), (140.1, 2)]),
         (1.05, [(42.8, 6), (53.8, 6), (71.4, 6), (83.4, 5), (93.7, 2), (98.8, 2), (104.0, 5), (114.4, 5), (124.7, 5), (135.0, 2), (140.1, 2)]),
         (-.13, [(42.8, 3), (49.7, 2), (53.8, 6), (71.4, 2), (76.5, 3), (88.5, 2), (93.7, 2), (98.8, 2), (109.1, 2), (119.4, 2), (124.7, 2), (129.8, 2), (135.0, 2), (140.1, 2)]),
         (-1.30, [(42.8, 3), (49.7, 2), (53.8, 6), (71.4, 2), (76.5, 3), (88.5, 2), (93.7, 2), (98.8, 2), (109.1, 2), (119.4, 2), (124.7, 2), (129.8, 2), (135.0, 2), (140.1, 2)]),
         (-2.48, [(42.8, 6), (53.8, 6), (71.4, 2), (78.2, 2), (83.4, 5), (93.7, 5), (104.0, 5), (114.4, 5), (124.7, 5), (135.0, 5)]),
         (-3.66, [(42.8, 6), (53.8, 6), (71.4, 2), (78.2, 2), (83.4, 5), (93.7, 5), (104.0, 5), (114.4, 5), (124.7, 5), (135.0, 5)]),
         (-4.84, [(42.8, 6), (53.8, 6), (71.4, 2), (79.9, 1), (83.4, 5), (95.4, 4), (104.0, 5), (114.4, 5), (126.4, 4), (136.7, 4)]),
         (-6.02, [(42.8, 6), (53.8, 6), (71.4, 2), (79.9, 1), (83.4, 5), (95.4, 4), (104.0, 5), (114.4, 5), (126.4, 4), (136.7, 4)])]
TREPPEN = [93.2, 73.0, 52.8]                                       # obere Enden der Fluchttreppen


def ring(P):
    """Umriss in Modellmetern, Normalen der gezogenen Profile nach außen"""
    R = [H(u, v) for u, v in P]
    return R if flaeche2(R) < 0 else R[::-1]


def dachrand(g, P, yo, hoch, einzug=.30, unten=None):
    """helle Plattenkante mit Tropfkante und Schattenfuge zur Untersicht"""
    R = ring(P)
    g.sweep(WB, R, ([(-einzug, unten)] if unten else []) + [(-einzug, yo - hoch + .02), (-einzug * .5, yo - hoch), (-.02, yo - hoch), (0, yo - hoch + .02), (0, yo - .03), (-.03, yo), (-.45, yo)], closed=True, smooth=False, **KW)


def saaldach(g):
    vs = lambda u: float(np.interp(u, [DU0, DS[0]], [DV0, DV0]))
    # Grundriss: u-Schnitte zwischen Straßenkante und geschwungener Elbkante, hinten die schräge Stirn
    U = teile(DU0, 139.0, 3.4)[:-1] + teile(139.0, 172.5, 1.3)
    ve = lambda u: kante(u) if u < 172.4 else DO[1]
    f = randteile(0, 1, .045, .012) if not lmlib.GROB else [0, 1]
    def flaeche_(y, mat, oben, ein, k):
        Q = [[(*(H(u if u > DU0 else DU0 + ein, vs(u) + ein + (ve(u) - vs(u) - 2 * ein) * q)), y) for q in f] for u in U]
        netzflaeche(g, mat, [[(a, h, b) for a, b, h in z] for z in Q], oben, **k)
        # Zwickel bis zur schrägen Stirn
        n = len(f)
        E = [(DS[0] + (DO[0] - DS[0]) * q - ein, DV0 + ein + (DO[1] - DV0 - 2 * ein) * q) for q in f]
        netzflaeche(g, mat, [[(H(172.5, vs(172.5) + ein + (DO[1] - DV0 - 2 * ein) * q)[0], y, H(172.5, vs(172.5) + ein + (DO[1] - DV0 - 2 * ein) * q)[1]) for q in f[:-1]] + [(H(*E[-1])[0], y, H(*E[-1])[1])],
                             [(H(*e)[0], y, H(*e)[1]) for e in E[:-1]] + [(H(*E[-1])[0], y, H(*E[-1])[1])]], oben, **k)
    flaeche_(YH - .04, 'Dachkies', True, .4, KW)
    flaeche_(YS + .05, SF, False, .28, KW)
    K = [(u, kante(u)) for u in np.arange(DU0, 172.0, 7.5 if lmlib.GROB else 2.5)]
    dachrand(g, [(DU0, DV0), DS, DO] + K[::-1], YH, .66)
    if not lmlib.GROB:
        # Blechaufkantung, einen Meter zurückgesetzt
        g.sweep('Zink', ring([(DU0 + .9, DV0 + .9), (DS[0] - 1.0, DV0 + .9), (DO[0] - .9, DO[1] - 1.3)] + [(u, v - .95) for u, v in K[::-1] if DU0 + 1 < u < 171]),
                [(.02, YH - .06), (.02, YH + .12), (-.10, YH + .12), (-.10, YH - .06)], closed=True, smooth=False, **N0)
        # Fugen der Untersicht unter dem Vordach
        for u in np.arange(149.6 + 2.53, 172.0, 2.53):
            w = Wand([H(u, DV0 + .4), H(u, kante(u) - .4)])
            g.box(w, 0, w.L, YS + .035, YS + .055, -.012, .012, 'Fuge', faces='b', **N0)
        for v in np.arange(DV0 + 5.06, 26, 5.06):
            a = 149.4
            while a < 170 and kante(a) - .5 < v:
                a += .5
            w = Wand([H(a, v), H(np.interp(v, [DV0, DO[1]], [DS[0], DO[0]]) - .4, v)])
            if w.L > 2:
                g.box(w, 0, w.L, YS + .035, YS + .055, -.012, .012, 'Fuge', faces='b', **N0)
        # eingelassene Deckenleuchten und sechs Strahler an der Elbkante
        vor, g.grp = g.grp, 'nah'
        for u in np.arange(152.0, 174, 5.06):
            for v in np.arange(2.0, 27, 5.06):
                if v < kante(min(u, 172)) - 1.2:
                    w = Wand([H(u - .5, v), H(u + .5, v)])
                    g.lathe('Eisen', H(u, v), [(.0, YS + .040), (.13, YS + .035), (.14, YS + .06)], 10, **N0)
        g.grp = vor
        for i in range(6):
            u = 153.6 + 2.15 * i
            x, z = H(u, kante(u) - 1.3)
            g.tube('Eisen', [(x, YS + .05, z), (x, YS - .30, z)], .03, 5, **N0)
            a, b = H(u, kante(u) - 1.3), H(u - .55, kante(u) - 1.65)
            e = np.array([b[0] - a[0], -.24, b[1] - a[1]])
            e = e / np.linalg.norm(e) * .012
            p, q = np.array([a[0], YS - .28, a[1]]), np.array([b[0], YS - .52, b[1]])
            g.tube('Eisen', [tuple(p - e), tuple(p), tuple(q), tuple(q + e)], [.01, .13, .16, .01], 9, **N0)
    for u, v in WUERFEL:
        if lmlib.FLACH:
            break
        w = Wand([H(u - .95, v - .95), H(u + .95, v - .95)])
        schacht(g, w, 0, w.L, YH - .06, YH + .62, -1.9, 0, 'BlechWeiss', **N0)
        if not lmlib.GROB:
            schacht(g, w, -.05, w.L + .05, YH + .62, YH + .74, -1.95, .05, 'Milchglas', **N0)


def halle(g):
    """Glaswände des Saalgeschosses: unten die ansteigende Terrasse, oben Dach oder Riegelplatte"""
    boden = lambda w, s: float(yT(uv_st(*_uv(w, s))[0])) - .02
    def _uv(w, s):
        x, z = w.xz(s)
        x, z = x + OX - OU[0], z + OZ - OU[1]
        return x * math.sin(WA) + z * math.cos(WA), x * math.cos(WA) - z * math.sin(WA)
    # Straßenseite
    w = Wand([H(UA, VS), H(UE, VS)])
    n = round((UE - UA) / MO)
    X = [w.L * i / n for i in range(n + 1)]
    k = min(range(n + 1), key=lambda i: abs(X[i] + UA - PU0))
    for a, b, o in ((0, k, YS + .06), (k, n, YK + .04)):
        glaswand(g, w, X[a:b + 1], lambda s: boden(w, s), o, 0, (11.54,) if a else (12.6,), None, .12, .055, 6, (13.6, 14.8) if not a else (8.06, 9.4, 10.6))
        if a:
            zugleiste(g, 'AluDunkel', w, 92.0, w.L, 0, [(0, 8.02), (.36, 8.03), (.36, 8.10), (0, 8.11)], True, **N0)
    # Stirn zur Freitreppe mit den Türen des Haupteingangs
    w = Wand([H(UE, VS), H(UE, glasv(UE))])
    n = 7
    X = [w.L * i / n for i in range(n + 1)]
    a = PV1 - VS
    glaswand(g, w, X[:6], lambda s: boden(w, s), YK + .04, 0, (8.06, 11.54), None, .12, .06, 6)
    glaswand(g, w, X[5:], lambda s: boden(w, s), YS + .06, 0, (8.06, 11.54), None, .12, .06, 6, (13.6,))
    y = boden(w, 7)
    g.box(w, X[2] - .3, X[4] + 2.0, y, y + 2.85, 0, .34, 'AluDunkel', faces='flrt', **N0)
    for s in (X[2] + 1.0, X[3] + .95, X[4] + .8):
        doppeltuer(g, w, s, y, .33, 2.0, 2.45, 'AluHell')
    # geschwungene Elbseite
    U = np.linspace(UE, UA, 24 if lmlib.GROB else 112)
    w = Wand([H(u, glasv(u)) for u in U], glatt=True, ds=2.6)
    n = round(w.L / 2.55)
    X = [w.L * i / n for i in range(n + 1)]
    if lmlib.GROB:
        X = X[::3] + ([X[-1]] if n % 3 else [])
    # hinter dem mittleren Teil hängen helle Stoffbahnen, an der Freitreppe und am Nordwestende ist der Blick ins Foyer frei
    def art(i, s):
        u = _uv(w, s)[0]
        return 'RolloSand' if 42 < u < 106 and int(u / 2.55) % 7 != 3 else None
    glaswand(g, w, X, lambda s: boden(w, s), YS + .06, 0, (), art, .12, .055, 6)
    if not lmlib.FLACH:
        su = lambda u: float(np.interp(u, U[::-1], w.c[::-1]))
        for a, b, y in ((UE, UA, 12.55), (UE, 98.0, 8.06), (112.0, 60.0, 9.35), (70.0, 22.0, 10.75), (UE, 122.0, 11.0)):
            zugleiste(g, 'AluDunkel', w, su(a) + .02, su(b) - .02, 0, [(0, y - .05), (.34, y - .035), (.34, y + .035), (0, y + .05)], True, **N0)
        for u in (128, 107, 86, 62, 38, 15):
            s = su(u)
            i = int(np.argmin([abs((a_ + b_) / 2 - s) for a_, b_ in zip(X, X[1:])]))
            doppeltuer(g, w, (X[i] + X[i + 1]) / 2, boden(w, X[i]), .02, 1.9, 2.3, RG)
    # Nordwestseite
    w = Wand([H(UA, glasv(UA)), H(UA, VS)])
    n = round(w.L / MO)
    X = [w.L * i / n for i in range(n + 1)]
    glaswand(g, w, X, lambda s: boden(w, s), YS + .06, 0, (12.6,), None, .12, .055, 6, (14.8,))
    # Kollision
    R = [H(UA, VS), H(UE, VS)] + [H(u, glasv(u)) for u in np.linspace(UE, UA, 15)]
    g.kol(R, 4.0, YH)
    g.kol([H(149.5, DV0), H(*DS), H(*DO), H(149.5, kante(149.5))], YS, YH)


def riegel(g):
    """Büroriegel: Platte mit umlaufendem Balkon, Fensterband, Lamellenwand der Technik, weit überstehendes Dach"""
    P = [(PU0, PV0), (PU1, PV0), (PU1, PV1), (PU0, PV1)]
    R = ring(P)
    g.sweep(WB, R, [(-.35, YK + .03), (-.35, YU + .02), (-.18, YU), (-.02, YU), (0, YU + .02), (0, YB - .03), (-.03, YB), (-.4, YB)], closed=True, smooth=False, **KW)
    q = lambda y, a, b, c, d, wu, wv, e: [[(H(u, v)[0], y, H(u, v)[1]) for v in randteile(c + e, d - e, wv)] for u in randteile(a + e, b - e, wu)]
    netzflaeche(g, SF, q(YK + .04, PU0, PU1, PV0, PV1, 1.27, 1.27, .33), False, **KW)
    netzflaeche(g, 'PlattenGrau', q(YB - .01, PU0, PU1, PV0, GV0, 4, 1.2, .3), True, **KW)
    netzflaeche(g, 'PlattenGrau', q(YB - .01, GU1, PU1, GV0, PV1, 1.0, 3, .0), True, **KW)
    netzflaeche(g, 'PlattenGrau', q(YB - .01, UE, GU1, GV1, PV1, 3, 1.0, .0), True, **KW)
    netzflaeche(g, 'PlattenGrau', q(YB - .01, PU0, GU0, PV0, GV1, 1.2, 3, .0), True, **KW)
    if not lmlib.GROB:
        for u in np.arange(PU0 + 2.4, PU1 - .5, MO * 2):
            w = Wand([H(u, PV0 + .4), H(u, PV1 - .4)])
            g.box(w, 0, w.L, YK + .025, YK + .045, -.012, .012, 'Fuge', faces='b', **N0)
        for v in (-5.4, -2.9, -.4):
            w = Wand([H(PU0 + .5, v), H(PU1 - .5, v)])
            g.box(w, 0, w.L, YK + .025, YK + .045, -.012, .012, 'Fuge', faces='b', **N0)
    # Fensterband zur Straße und an der Nordwestseite, Kopf der Wand als dunkler Streifen
    def band(w, X, s0, s1, raum=0):
        for i, (a, b) in enumerate(zip(X, X[1:])):
            dunkel = w.L > 60 and 7.5 < i % 41 < 14.5                    # Feld mit dunklem Glas neben der nordwestlichen Fluchttreppe
            if (i * 5) % 13 == 3 and not dunkel:
                g.rect(w, a, b, YB, 16.62, 0, 'RolloBlau', **N0)
            else:
                scheibe_(g, w, a, b, YB, 16.62, 0, 2 if dunkel else raum)
            scheibe_(g, w, a, b, 16.62, 17.97, 0, raum)
        g.rect(w, s0, s1, 17.97, YV + .1, 0, DP, **KW)
        if lmlib.FLACH:
            return
        for s in X:
            pfosten_(g, w, s, YB, YV + .06, 0, .05, .07, RG)
        for y in (YB + .05, 14.05, 16.62, 17.97, YV - .05):
            riegel_(g, w, s0, s1, y, 0, .06 if y > 15 or y < 13 else .035, .07, RG)
    w = Wand([H(GU0, GV0), H(GU1, GV0)])
    X = [w.L * i / 41 for i in range(42)]
    band(w, X, 0, w.L)
    for i in (19, 21, 27, 33, 36):
        doppeltuer(g, w, (X[i] + X[i + 1]) / 2, YB, .02, 1.0, 2.2, 'AluHell')
    w = Wand([H(GU0, GV1), H(GU0, GV0)])
    band(w, [w.L * i / 7 for i in range(8)], 0, w.L)
    w = Wand([H(GU1, GV0), H(GU1, GV1)])
    a = LV - GV0
    band(w, [a * i / 5 for i in range(6)], 0, a)
    # Lamellenwand der Technik, läuft um die Ecke bis an die Hallenverglasung
    lam = Wand([H(GU1, LV), H(GU1, GV1), H(UE - .1, GV1)])
    g.rect(lam, 0, lam.L, YB, YV + .1, -.10, 'Eisen', **N0)
    m = 5 if lmlib.GROB else 40
    for i in range(m):
        y = YB + .06 + (YV - YB - .1) * i / m
        zugleiste(g, 'LamelleBraun', lam, 0, lam.L, 0, [(-.09, y), (.0, y + .02), (.0, y + (YV - YB) / m * .55), (-.09, y + (YV - YB) / m * .75)], True, **N0)
    # Rückseite über dem Saaldach: Fensterband in heller Metallwand
    w = Wand([H(UE - .1, GV1), H(GU0, GV1)])
    X = [w.L * i / 38 for i in range(39)]
    g.rect(w, 0, w.L, YH - .1, 17.35, 0, 'BlechWeiss', **KW)
    g.rect(w, 0, w.L, 18.75, YV + .1, 0, 'BlechWeiss', **KW)
    for i, (a_, b_) in enumerate(zip(X, X[1:])):
        if i % 6 == 5:
            g.rect(w, a_, b_, 17.35, 18.75, 0, 'BlechWeiss', **KW)
        else:
            scheibe_(g, w, a_, b_, 17.35, 18.75, 0, 0)
    if not lmlib.FLACH:
        for s in X:
            pfosten_(g, w, s, 17.35, 18.75, 0, .06, .05, RG)
        for y in (17.35, 18.75):
            riegel_(g, w, 0, w.L, y, 0, .06, .06, RG)
    # Dach
    D = [(RU0, RV0), (RU1, RV0), (RU1, RV1), (RU0, RV1)]
    dachrand(g, D, YR, .63, unten=YV + .05)
    netzflaeche(g, SF, q(YV + .06, RU0, RU1, RV0, RV1, 3.4, 3.4, .28), False, **KW)
    netzflaeche(g, 'Dachkies', q(YR - .04, RU0, RU1, RV0, RV1, 5, 4.5, .4), True, **KW)
    if not lmlib.GROB:
        g.sweep('Zink', ring([(RU0 + .9, RV0 + .9), (RU1 - .9, RV0 + .9), (RU1 - .9, RV1 - .9), (RU0 + .9, RV1 - .9)]), [(.02, YR - .06), (.02, YR + .10), (-.10, YR + .10), (-.10, YR - .06)], closed=True, smooth=False, **N0)
        for u in np.arange(RU0 + 2.6, RU1 - 1, MO * 2):
            for a_, b_ in ((RV0 + .35, GV0), (GV1, RV1 - .35)):
                w = Wand([H(u, a_), H(u, b_)])
                g.box(w, 0, w.L, YV + .045, YV + .065, -.012, .012, 'Fuge', faces='b', **N0)
        w = Wand([H(RU0 + .4, -7.5), H(RU1 - .4, -7.5)])
        g.box(w, 0, w.L, YV + .045, YV + .065, -.012, .012, 'Fuge', faces='b', **N0)
        vor, g.grp = g.grp, 'nah'
        for i in range(21):
            u = RU0 + 3.9 + 5.06 * i
            g.lathe('Eisen', H(u, -8.1), [(0, YV + .045), (.12, YV + .04), (.13, YV + .07)], 9, **N0)
        for i in range(8):                                         # Blitzableiter an der Straßenkante
            x, z = H(RU0 + 7 + 13.4 * i, RV0 + .7)
            g.tube('Eisen', [(x, YR, z), (x, YR + 1.6, z)], .012, 4, **N0)
        g.grp = vor
    # Geländer des Balkons, an den Fluchttreppen unterbrochen
    e = .16
    lang = Wand([H(PU0 + e, PV0 + e), H(PU1 - e, PV0 + e)])
    off = sorted((u + .55 - PU0 - e, u + 1.95 - PU0 - e) for u in TREPPEN)
    x = 0.0
    for a_, b_ in off:
        gelaender(g, lang, x, a_, YB)
        x = b_
    gelaender(g, lang, x, lang.L, YB)
    for p, q_ in (((PU1 - e, PV0 + e), (PU1 - e, PV1 - e)), ((PU1 - e, PV1 - e), (UE + .1, PV1 - e)), ((PU0 + e, VS - 1.4), (PU0 + e, PV0 + e))):
        w = Wand([H(*p), H(*q_)])
        gelaender(g, w, 0, w.L, YB)
    g.kol([H(PU0, PV0), H(PU1, PV0), H(PU1, PV1), H(PU0, PV1)], YU, YB)
    g.kol([H(GU0, GV0), H(GU1, GV0), H(GU1, GV1), H(GU0, GV1)], YB, YR)


def technik(g):
    """Aufbauten und Solarfeld auf dem Riegel"""
    for u0, u1, v0, v1, h in ((46.8, 65.9, 4.8, 9.2, 2.75), (42.9, 46.5, 5.6, 9.0, 1.9)):
        w = Wand([H(u0, v0), H(u1, v0)])
        schacht(g, w, 0, w.L, YR - .1, YR + h, -(v1 - v0), 0, 'Eisen', **N0)
        n = 4 if lmlib.GROB else 14
        R = ring([(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
        for i in range(n):
            y = YR + .15 + (h - .2) * i / n
            g.sweep('LamelleBraun', R, [(.0, y), (.09, y + .02), (.09, y + (h / n) * .55), (0, y + (h / n) * .75)], closed=True, smooth=False, **N0)
    for v, L in SOLAR:
        for u, n in L:
            b = n * 1.715
            w = Wand([H(u, v - .52), H(u + b, v - .52)])
            if lmlib.GROB:
                g.poly('Solarglas', [(*_p(u, v - .52),), (*_p(u + b, v - .52),), (*_p(u + b, v + .52),), (*_p(u, v + .52),)], n=(0, 1, 0), **N0)
                continue
            schacht(g, w, 0, b, YR + .02, YR + .20, -1.04, 0, 'EisenHell', **N0)
            for i in range(n):
                a = u + 1.715 * i + .04
                P = [(a, v - .47), (a + 1.63, v - .47), (a + 1.63, v + .47), (a, v + .47)]
                g.poly('Solarglas', [(H(*p)[0], YR + .212, H(*p)[1]) for p in P], n=(0, 1, 0), **N0)


def _p(u, v):
    x, z = H(u, v)
    return x, YR + .16, z


def fluchttreppen(g):
    """drei gerade Stahltreppen vom Balkon zum Gehweg, außen eine glatte Blechwange über die ganze Höhe"""
    c, s = math.cos(math.radians(26.6)), math.sin(math.radians(26.6))
    HB = 2.17                                                      # Höhe der Wange quer zur Laufrichtung
    for k, u0 in enumerate(TREPPEN):
        fuss = (-1.52, -1.83, -2.22)[k]
        # Eckpunkte der Wange im Aufriss (u, y): oben und unten rechtwinklig zum Lauf geschnitten
        A = (u0, 14.36)
        L = (A[1] - HB * c - fuss + .06) / s
        D = lambda l, h: (A[0] + l * c - h * s, A[1] - l * s - h * c)
        LI = 2.45                                                  # die innere Wange beginnt erst hinter dem Austritt auf den Balkon
        for v, r, mat, hb in ((-9.70, 1, 'BlechHell', HB), (-9.66, -1, 'BlechHell', HB), (-8.28, 1, 'BlechLoch', HB), (-8.24, -1, 'BlechLoch', HB)):
            m = 1 if lmlib.GROB else 6
            l0 = LI if v > -9 else 0.0
            Q = [[(*H(D(l0 + (L - l0) * i / m, h)[0], v), D(l0 + (L - l0) * i / m, h)[1]) for h in (0, hb)] for i in range(m + 1)]
            V = np.array([[(a, y, b) for a, b, y in z] for z in Q])
            x, z = H(0, 0)
            n = np.array([H(0, -1)[0] - x, 0, H(0, -1)[1] - z]) * r
            g.grid(mat, V, np.broadcast_to(n, V.shape).copy(), np.array([[(l0 + (L - l0) * i / m, h) for h in (0, hb)] for i in range(m + 1)], float), **N0)
        # Kanten der Wangen
        for v0, v1 in ((-9.70, -9.66), (-8.28, -8.24)):
            l0 = LI if v0 > -9 else 0.0
            E = [D(l0, 0), D(L, 0), D(L, HB), D(l0, HB)]
            for (a, y0), (b, y1) in zip(E, E[1:] + E[:1]):
                q = [(H(a, v0)[0], y0, H(a, v0)[1]), (H(b, v0)[0], y1, H(b, v0)[1]), (H(b, v1)[0], y1, H(b, v1)[1]), (H(a, v1)[0], y0, H(a, v1)[1])]
                nn = np.cross(np.array(q[1]) - q[0], np.array(q[3]) - q[0])
                m_ = np.mean(q, 0) - np.array([H(A[0] + L * c / 2, v0)[0], A[1] - L * s / 2 - 1, H(A[0] + L * c / 2, v0)[1]])
                nn = nn / np.linalg.norm(nn)
                g.poly('BlechHell', q, n=nn if nn @ m_ > 0 else -nn, **N0)
        # Stufen aus Gitterrost, Podeste oben und in der Mitte
        n = round((YB - fuss) / .175)
        ua = u0 + 1.95
        ue = ua + (YB - fuss) / math.tan(math.radians(26.6))
        w = Wand([H(ua - 1.6, -9.66), H(ue, -9.66)])
        g.box(w, 0.05, 1.6, YB - .10, YB - .01, -1.38, 0, 'Rost', faces='tblr', **N0)
        g.box(w, .28, 1.6, YB - .10, YB - .01, -1.80, -1.42, 'Rost', faces='tblr', **N0)
        if lmlib.GROB:
            q = [(H(ua, v)[0], YB, H(ua, v)[1]) for v in (-9.6, -8.3)] + [(H(ue, v)[0], fuss, H(ue, v)[1]) for v in (-8.3, -9.6)]
            g.poly('Rost', q, n=(0, 1, 0), **N0)
        else:
            for i in range(1, n):
                y = YB - (YB - fuss) * i / n
                x = 1.6 + (ue - ua) * (i - 1) / (n - 1)
                g.box(w, x, x + .31, y - .045, y, -1.38, 0, 'Rost', faces='flrtb', **N0)
            vor, g.grp = g.grp, 'nah'
            for d in (-.10, -1.28):
                g.tube('Edelstahl', [_r(w, .2 if d > -1 else 1.45, YB + .95, d), _r(w, 1.6, YB + .95, d), _r(w, w.L - .1, fuss + 1.0, d)], .022, 6, **N0)
            g.grp = vor
        # Betonsockel am Fuß und seitliches Gitter
        w = Wand([H(ue - 1.6, -10.0), H(ue + 1.5, -10.0)])
        schacht(g, w, 0, w.L, fuss - .6, fuss + .04, -2.6, 0, 'BetonHell', **KG)
        # Kollision: Lauf als schiefe Ebene, beide Wangen
        a, b = H(ua, -9.68), H(ue, -9.68)
        c_, d_ = H(ue, -8.26), H(ua, -8.26)
        V = [(a[0], YB, a[1]), (b[0], fuss, b[1]), (c_[0], fuss, c_[1]), (d_[0], YB, d_[1])]
        g.col += [V[0], V[1], V[2], V[0], V[2], V[3]]
        o = lambda p, h: (p[0], p[1] + h, p[2])
        for p, q in ((V[0], V[1]), (V[3], V[2])):
            g.col += [o(p, -1.2), o(q, -1.2), o(q, 1.0), o(p, -1.2), o(q, 1.0), o(p, 1.0)]
        a, b, c_, d_ = H(ua - 1.6, -9.68), H(ua, -9.68), H(ua, -7.9), H(ua - 1.6, -7.9)
        V = [(p[0], YB, p[1]) for p in (a, b, c_, d_)]
        g.col += [V[0], V[1], V[2], V[0], V[2], V[3]]


def dachtreppe(g):
    """Stahltreppe an der Nordwestseite des Riegels: vom Balkon auf das Saaldach"""
    v0, v1, u = -4.9, DV0 - .1, 41.55
    w = Wand([H(u, v1), H(u, v0)])                                 # s wächst mit fallendem v, Blick nach Nordwesten
    n = 20
    f = lambda s: YH + (YB - YH) * s / w.L
    for d in (0, -.95):
        for a, b in ((0, w.L),):
            P = [_r(w, a, f(a) + .06, d), _r(w, b, f(b) + .06, d)]
            g.tube('EisenHell', P, .05, 5, **N0)
            g.tube('EisenHell', [_r(w, a, f(a) + 1.0, d), _r(w, b, f(b) + 1.0, d)], .024, 5, **N0)
            if not lmlib.GROB:
                for i in range(6):
                    s = w.L * i / 5
                    g.tube('EisenHell', [_r(w, s, f(s), d), _r(w, s, f(s) + 1.0, d)], .018, 4, **N0)
    if not lmlib.GROB:
        for i in range(n):
            s = w.L * i / n
            g.box(w, s, s + .27, f(s) - .05, f(s) - .01, -.95, 0, 'Rost', faces='flrtb', **N0)


def stuetzen(g):
    for i, u in enumerate(REIHE):
        x, z = H(u, -4.65)
        y = float(np.interp(u, [40, 90, 143], [-3.4, -2.6, -.9])) - .5
        stuetze(g, (x, y, z), (x, YK + .06, z))
        g.kol([(x + .25, z + .25), (x - .25, z + .25), (x - .25, z - .25), (x + .25, z - .25)], y, YK)
    for (a, b), (c, d) in (((147.9, 6.9), (151.2, 4.9)), ((153.4, 16.3), (151.0, 17.5)), ((160.2, 2.9), (169.0, 4.65)), ((160.7, 21.5), (165.9, 21.2))):
        s = uv_st(a, b)[0]
        yf = float(np.interp(s, [SK, 155.35, 156.95, 163.0], [yT(SK), 1.73, 1.73, -1.5])) - .35
        p, q = np.array([H(a, b)[0], yf, H(a, b)[1]]), np.array([H(c, d)[0], YS + .08, H(c, d)[1]])
        stuetze(g, tuple(p - (q - p) * .03), tuple(q), .25)
        x, z = H(a, b)
        g.kol([(x + .3, z + .3), (x - .3, z + .3), (x - .3, z - .3), (x + .3, z - .3)], yf - .5, yf + 3)
    for u, v, y in ((143.55, 2.8, YK), (143.55, 11.5, YK), (145.0, 17.4, YS)):
        x, z = H(u, v)
        yf = float(yT(uv_st(u, v)[0]))
        stuetze(g, (x, yf - .1, z), (x, y + .08, z))
        g.lathe('EisenHell', (x, z), [(.30, yf - .02), (.30, yf + .10), (.24, yf + .12)], 14, **N0)
        g.kol([(x + .25, z + .25), (x - .25, z + .25), (x - .25, z - .25), (x + .25, z - .25)], yf - .2, y)


def bau():
    g = Geo()
    saaldach(g)
    halle(g)
    riegel(g)
    technik(g)
    fluchttreppen(g)
    dachtreppe(g)
    stuetzen(g)
    return g


def strahler():
    return []
