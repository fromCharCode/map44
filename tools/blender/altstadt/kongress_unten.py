"""Internationales Congress Center, Unterbau: geneigte Terrassenplatte auf Stützen, Freitreppe, Straßen-, Elb- und Lieferseite, Sandsteinmauern,
Oberlichter der Terrasse, Fahnenmasten. Straßenseite im Nordwesten nach zwei Fotos zusammengefasst, Räume dahinter sinngemäß."""
from kongresslib import *
from kongresslib import _r

INFO = {"file": "kongress_unten.glb", "x": OX, "z": OZ, "y": OY, "yaw": 0.0, "teilhoehe": 30.0, "zelle": 40.0, "boden": .06,
        "notes": "Kongresszentrum, Unterbau mit Terrasse und Freitreppe: Neigung und Kanten aus dem Oberflächenmodell, Fassaden aus eingemessenen Fotos."}
ANSICHTEN = {}
Y0 = -2.30                                                         # Unterkante der Wände, zur Straße hin nach Bedarf tiefer
YE = -1.62                                                         # Fußboden an der Elbseite
STU = [(3.4, -2.2), (4.1, -14.6), (3.1, -21.0), (1.6, -26.7), (3.0, -39.5), (3.0, -43.0), (3.6, -54.1), (8.9, -7.4), (8.5, -20.1), (5.9, -33.8)]
LICHT = [(27.6, -9.5), (32.9, -9.5), (42.8, -9.5), (52.8, -9.5), (103.2, -9.8), (133.2, -9.8), (32.5, -14.2), (42.7, -14.2), (48.0, -14.2), (63.2, -14.2), (83.0, -14.3),
         (128.5, -14.5), (143.7, -14.5), (52.9, -19.6), (62.7, -19.6), (77.8, -19.6), (93.4, -19.8), (142.3, -19.9), (113.5, -24.4), (98.1, -29.8), (118.2, -29.8)]
SN, SP, TP = 14.2, 6.7, -41.1                                      # Nordwestseite: Glasflucht, Vorsprung, Lage des Rücksprungs
KE = [56.1 + 2.55 * i for i in range(-16, 39)]                     # Pfostenlagen der Elbseite
TUEREN = [57.4, 52.3, 47.2, 42.1, 37.0, 31.9, 24.25, 67.6, 72.7, 82.9, 88.0, 95.65, 100.75, 105.85, 108.4, 118.6, 123.7, 131.35, 136.45, 146.65, 151.75]
# Freitreppe: zwei Läufe mit Podest
LAUF = [(SK, yT(SK) + .0), (155.35, 1.73), (156.95, 1.73), (163.0, -1.66)]
ytr = lambda s: float(np.interp(s, [p[0] for p in LAUF], [p[1] for p in LAUF]))


def ecken():
    """Ecken der Saalgeschossflucht in (s, t)"""
    return {n: uv_st(*p) for n, p in (('W', (UA, VS)), ('N', (UA, glasv(UA))), ('O', (UE, glasv(UE))), ('S', (UE, VS)))}


def platte(g):
    E = ecken()
    gv = [uv_st(u, glasv(u)) for u in np.linspace(UA, UE, 57)]
    gs, gt = np.array([p[0] for p in gv]), np.array([p[1] for p in gv])
    hs = [uv_st(u, VS) for u in (UA, UE)]
    th = lambda s: float(np.interp(s, [hs[0][0], hs[1][0]], [hs[0][1], hs[1][1]]))
    P = lambda s, t: (T(s, t)[0], float(yT(s)), T(s, t)[1])
    # Elbterrasse, Straßengalerie und Vorplatz an der Treppe schließen an die Glasfluchten an
    S = [S0] + sorted(set([round(float(E['N'][0]), 3)] + [round(float(a), 3) for a in gs[1:-1:(4 if lmlib.GROB else 1)]] + [round(float(E['O'][0]), 3)])) + [148.2, SK]
    tl = lambda s: float(np.interp(s, gs, gt))
    fr = [0, .02, .3, .65, .93, 1.0] if not lmlib.GROB else [0, 1.0]
    netzflaeche(g, 'PlattenTerrasse', [[P(s, TE + (tl(s) - TE) * f) for f in fr] for s in S])
    S = [S0] + teile(E['W'][0], E['S'][0], 4.0) + [148.2, SK]
    netzflaeche(g, 'PlattenTerrasse', [[P(s, TS + (th(s) - TS) * f) for f in (fr if not lmlib.GROB else [0, 1.0])] for s in S])
    f4 = [0, .06, .35, .65, .94, 1.0] if not lmlib.GROB else [0, 1.0]
    netzflaeche(g, 'PlattenTerrasse', [[P(S0 + (a - S0) * q, b) for a, b in ((E['W'][0] + (E['N'][0] - E['W'][0]) * f, E['W'][1] + (E['N'][1] - E['W'][1]) * f) for f in f4)] for q in ((0, .5, .92, 1.0) if not lmlib.GROB else (0, 1.0))])
    netzflaeche(g, 'PlattenTerrasse', [[P(a + (SK - a) * q, b) for a, b in ((E['S'][0] + (E['O'][0] - E['S'][0]) * f, E['S'][1] + (E['O'][1] - E['S'][1]) * f) for f in f4)] for q in ((0, .06, .6, 1.0) if not lmlib.GROB else (0, 1.0))])
    # Plattenkante
    U_ = lambda s, t: (T(s, t)[0], float(yT(s)) - PD, T(s, t)[1])
    for a, b, f in ((T(SK, TE), T(S0, TE), lambda q: yT(SK - q)), (T(S0, TE), T(S0, TS), lambda q: yT(S0)), (T(S0, TS), T(SK, TS), lambda q: yT(S0 + q))):
        w = Wand([a, b])
        X = np.array(teile(0, w.L, 5.06))
        for lo, hi in (((-PD, -PD + .06), (-PD + .06, -.08), (-.08, 0)) if not lmlib.GROB else ((-PD, 0),)):
            g.between(w, X, np.array([f(x) + lo for x in X]), np.array([f(x) + hi for x in X]), 0, WB, **KW)
    # Untersicht der Auskragungen
    netzflaeche(g, SF, [[U_(s, t) for t in randteile(TS, TW, 1.4, .25)] for s in teile(S0, SK, 2.53)], oben=False, **KW)
    netzflaeche(g, SF, [[U_(s, t) for t in randteile(TG, TE, 1.4, .25)] for s in teile(S0, SK, 2.53)], oben=False, **KW)
    netzflaeche(g, SF, [[U_(s, t) for t in teile(TW, TG, 1.2)] for s in randteile(S0, SN, 1.2)], oben=False, **KW)
    # Geländer an den freien Rändern, an der Freitreppe offen
    w = Wand([T(SK - .1, TE - .16), T(S0 + .16, TE - .16)])
    gelaender(g, w, 0, w.L, lambda q: float(yT(SK - .1 - q)))
    w = Wand([T(S0 + .16, TE - .16), T(S0 + .16, TS + .16)])
    gelaender(g, w, 0, w.L, float(yT(S0)))
    w = Wand([T(S0 + .16, TS + .16), T(SK - .1, TS + .16)])
    gelaender(g, w, 0, w.L, lambda q: float(yT(S0 + .16 + q)))
    # begehbare Flächen und Brüstungen
    q = [T(S0, TS), T(SK, TS), T(SK, TE), T(S0, TE)]
    y = [float(yT(S0)), float(yT(SK)), float(yT(SK)), float(yT(S0))]
    V = [(p[0], h, p[1]) for p, h in zip(q, y)]
    g.col += [V[0], V[1], V[2], V[0], V[2], V[3]]
    for i, j in ((3, 2), (0, 3), (0, 1)):
        a, b = V[i], V[j]
        o = lambda p, h: (p[0], p[1] + h, p[2])
        g.col += [o(a, -PD), o(b, -PD), o(b, 1.0), o(a, -PD), o(b, 1.0), o(a, 1.0)]


def treppe(g):
    """Freitreppe über die ganze Breite, Wangen mit Stabgeländer, drei Handlaufpaare"""
    a, b = TS + .30, TE - .30
    X = teile(a, b, 2.1)
    for (s0, y0), (s1, y1), n in ((LAUF[0], LAUF[1], 17), (LAUF[2], LAUF[3], 21)):
        n = max(3, n // 4) if lmlib.GROB else n
        for i in range(n):
            u, v = s0 + (s1 - s0) * i / n, s0 + (s1 - s0) * (i + 1) / n
            o, p = y0 + (y1 - y0) * i / n, y0 + (y1 - y0) * (i + 1) / n
            # der Platz steigt zur Straße hin um einen Meter: Die unteren Stufen laufen dort in das Pflaster
            c = min(b, max(a, -59.0 + (-.49 - p) / .0197))
            if b - c < .6:
                continue
            Z = [c] + [x for x in X if x > c + .5]
            w = Wand([T(u, c), T(u, b)])
            g.between(w, np.array([x - c for x in Z]), np.full(len(Z), p), np.full(len(Z), o), 0, 'StufeGrau', **KP)
            netzflaeche(g, 'StufeGrau', [[(T(s, t)[0], p, T(s, t)[1]) for t in Z] for s in (u, v)], **KP)
    netzflaeche(g, 'StufeGrau', [[(T(s, t)[0], LAUF[1][1], T(s, t)[1]) for t in X] for s in (LAUF[1][0], LAUF[2][0])], **KP)
    # Wangen: Oberkante knapp über den Stufen, darunter frei bis auf den Boden
    for t0, t1, K in ((TS, TS + .30, [(SK - .02, yT(SK)), (155.45, 1.80), (157.05, 1.80), (161.05, -.44)]),
                      (TE - .30, TE, [(SK - .02, yT(SK)), (155.45, 1.80), (157.05, 1.80), (163.0, -1.52)])):
        ks = np.array([p[0] for p in K])
        ko = np.array([float(p[1]) for p in K])
        ku = ko - np.array([PD, 1.02, 1.02, .75])
        ende = float(ks[-1]) - .7
        for t, r in ((t0, 1), (t1, -1)):
            w = Wand([T(ks[0], t), T(ks[-1], t)]) if r > 0 else Wand([T(ks[-1], t), T(ks[0], t)])
            x = ks - ks[0] if r > 0 else (ks[-1] - ks)[::-1]
            f = (lambda z: z) if r > 0 else (lambda z: z[::-1])
            g.between(w, x, f(ku), f(ko), 0, WB, **KW)
        for i in range(3):
            netzflaeche(g, WB, [[(T(ks[i + k], t)[0], ko[i + k], T(ks[i + k], t)[1]) for t in (t0, t1)] for k in (0, 1)], **KW)
            netzflaeche(g, WB, [[(T(ks[i + k], t)[0], ku[i + k], T(ks[i + k], t)[1]) for t in (t0, t1)] for k in (0, 1)], oben=False, **KW)
        t = (t0 + t1) / 2
        w = Wand([T(ks[0], t), T(ende, t)])
        fk = lambda x: float(np.interp(ks[0] + x, ks, ko))
        for i in range(3):
            e = min(float(ks[i + 1]), ende) - float(ks[0])
            gelaender(g, w, float(ks[i] - ks[0]), e, fk(float(ks[i] - ks[0])), y1=fk(e))
    # Untersicht der Läufe über den Durchgängen neben den Wänden
    for t0, t1 in ((TS + .30, TW), (TG, TE - .30)):
        P = [(SK - .02, yT(SK) - PD), (155.45, .95), (157.05, .95), (161.8, -1.75)]
        for (a0, u0), (a1, u1) in zip(P, P[1:]):
            netzflaeche(g, SF, [[(T(s, t)[0], float(y), T(s, t)[1]) for t in (t0, t1)] for s, y in ((a0, u0), (a1, u1))], oben=False, **KP)
    if not lmlib.GROB:
        for t in (-16.9, -31.0, -45.0):
            w = Wand([T(SK, t), T(163.0, t)])
            for s0, s1 in ((SK + .1, 155.4), (156.9, 162.4)):
                p0, p1 = s0 - SK, s1 - SK
                q = [(p0 - .25, ytr(s0) + .02), (p0, ytr(s0) + .92), (p1, ytr(s1) + .92), (p1 + .25, ytr(s1) + .85), (p1 + .25, ytr(s1 + .25) - .05)]
                g.tube('EisenHell', [_r(w, a_, y_, 0) for a_, y_ in q], .024, 6, **N0)
                for k in (.36, .72):
                    x = p0 + (p1 - p0) * k
                    g.tube('EisenHell', [_r(w, x, ytr(SK + x) - .15, 0), _r(w, x, ytr(s0) + (ytr(s1) - ytr(s0)) * k + .92, 0)], .02, 5, **N0)
    # Kollision der Läufe und Wangen
    for (s0, y0), (s1, y1) in zip(LAUF, LAUF[1:]):
        V = [(T(s, t)[0], float(y), T(s, t)[1]) for s, y, t in ((s0, y0, TS), (s1, y1, TS), (s1, y1, TE), (s0, y0, TE))]
        g.col += [V[0], V[1], V[2], V[0], V[2], V[3]]
        for i, j in ((3, 2), (0, 1)):
            p, q = V[i], V[j]
            o = lambda r, h: (r[0], r[1] + h, r[2])
            g.col += [o(p, -.9), o(q, -.9), o(q, 1.0), o(p, -.9), o(q, 1.0), o(p, 1.0)]


def strassenseite(g):
    """dunkle und grünliche Glaspaneele im Raster, dazwischen Bürofenster in drei Geschossen; unter der Freitreppe der Nebeneingang"""
    n = round((SK - SP) / MO)
    m = (SK - SP) / n
    E = 157.4
    w = Wand([T(SP, TW), T(E, TW)])
    X = [m * i for i in range(n + 1)] + [153.0 - SP, 155.4 - SP, E - SP]
    oben = lambda x: float(yT(SP + x)) - PD if x <= SK - SP + 1e-6 else float(np.interp(SP + x, [SK, 155.45, 157.05, 161.8], [yT(SK) - PD, .95, .95, -1.75]))
    REIHEN = [(.75, 2.05), (4.30, 5.62), (7.05, 8.35)]             # Fensterbänder
    QU = [-.02, .75, 2.05, 3.38, 4.30, 5.62, 7.05, 8.35, 9.4]
    for i, (a, b) in enumerate(zip(X, X[1:])):
        s = SP + (a + b) / 2
        o0, o1 = oben(a), oben(b)
        hell = 117.0 < s < 122.2 or s < SP + m and False
        mat = GP if hell else DP
        y = -4.80 if s < 36 else (-3.40 if s < 100 else Y0)
        gr = [y]
        for q, (u, o) in enumerate(REIHEN):
            if hell or o > min(o0, o1) - .25 or s > SK or (q == 0 and 30 < s < 44):
                continue
            if (i * 7 + q * 3) % 11 in ((4,) if q == 0 else (9,)):
                continue                                           # einzelne Felder sind geschlossen
            g.between(w, np.array([a, b]), np.array([gr[-1]] * 2), np.array([u, u]), 0, mat, **KW)
            # Fensterfeld: grünliche Scheibe, darin ein kleiner dunkler Öffnungsflügel
            k = a + (.95 if (i + q) % 2 else 1.35)
            z = [(a, k, 0), (k, k + .82, 1), (k + .82, b, 0)]
            for x0, x1, art in z:
                if art:
                    scheibe_(g, w, x0, x1, u, o, .0, 0)
                elif (i + 2 * q) % 5 == 1:
                    g.rect(w, x0, x1, u, o, 0, 'RolloHell', **N0)
                else:
                    g.rect(w, x0, x1, u, o, 0, 'GlasProfil', **N0) if (i + q) % 3 else scheibe_(g, w, x0, x1, u, o, 0, 0)
            if not lmlib.GROB:
                for x in (k, k + .82):
                    pfosten_(g, w, x, u, o, 0, .07, .05, RG)
            gr.append(o)
        g.between(w, np.array([a, b]), np.array([gr[-1]] * 2), np.array([o0, o1]), 0, mat, **KW)
        if not lmlib.GROB:
            pfosten_(g, w, a, y, o0, 0, .05, .035, RG)
            for y in QU:
                if y < min(o0, o1) - .1:
                    riegel_(g, w, a, b, y, 0, .035, .03, RG)
    # vorgesetzter Kasten mit Vordach neben dem Eingang, Fensterband darin
    a, b = 124.2 - SP, 143.6 - SP
    g.box(w, a, b, Y0, 2.02, 0, .55, DP, faces='flrt', **KW)
    zugleiste(g, 'AluDunkel', w, a - .1, b + .1, .55, [(0, 2.00), (.42, 2.03), (.42, 2.12), (0, 2.16)], True, **N0)
    if not lmlib.GROB:
        k = round((b - a) / MO)
        for i in range(k + 1):
            pfosten_(g, w, a + (b - a) * i / k, Y0, 2.0, .55, .045, .03, RG)
        for y in (-.02, .72):
            riegel_(g, w, a, b, y, .55, .035, .03, RG)
        for i in (1, 2, 4, 6):
            x = a + (b - a) * (i + .5) / k
            scheibe_(g, w, x - .75, x + .75, .74, 1.62, .565, 0)
            for q in (-.75, .75):
                pfosten_(g, w, x + q, .72, 1.64, .55, .05, .05, 'AluHell')
        doppeltuer(g, w, a + (b - a) * 3.5 / k, -.98, .55, 1.0, 2.1)
    for s, u, h in ((120.9, -1.30, False), (148.6, -.86, False), (151.4, -.84, False)):
        doppeltuer(g, w, s - SP, u, .0, 1.0 if s < 140 else 1.9, 2.15, 'AluHell', h)
    # drei Liefertore
    for i in range(3):
        x = 33.2 + 3.7 * i - SP
        g.rect(w, x - 1.6, x + 1.6, -2.9, .62, .05, 'PaneelTor', **N0)
        for q in (-1.6, 0, 1.6):
            pfosten_(g, w, x + q, -2.9, .66, .04, .11, .07, RG)
        for y in (-1.75, -.55, .62):
            riegel_(g, w, x - 1.6, x + 1.6, y, .04, .09, .06, RG)
    # Lamellenfeld der Lüftung unter der Decke an der Nordwestecke
    for i in range(3 if lmlib.GROB else 13):
        y = 7.0 + i * (2.9 / (3 if lmlib.GROB else 13))
        riegel_(g, w, .15, 4.8, y, .02, .10, .10, 'EisenHell')


def lieferseite(g):
    """Nordwesten: rechts der vorgezogene Block mit Paneelen, links die Glaswand des großen Saals 14 m unter der Platte"""
    yo = float(yT(S0)) - PD
    w = Wand([T(SP, TP), T(SP, TW)])
    n = 6
    X = [w.L * i / n for i in range(n + 1)]
    yk = float(yT(SP)) - PD
    for i, (a, b) in enumerate(zip(X, X[1:])):
        g.rect(w, a, b, -4.80, yk, 0, DP if i != 5 else 'PaneelTor', **KW)
        if not lmlib.GROB:
            pfosten_(g, w, a, -4.6, yk, 0, .05, .035, RG)
    if not lmlib.GROB:
        for y in (.9, 2.35, 3.8, 5.25, 6.7):
            riegel_(g, w, 0, w.L, y, 0, .04, .03, RG)
        for a, b in ((X[0] + .05, X[2] - .05),):
            g.rect(w, a, b, 5.27, 6.68, .012, GP, **N0)
            for x in (a + 1.4, a + 3.4):
                scheibe_(g, w, x - .42, x + .42, 5.6, 6.45, .03, 0)
        scheibe_(g, w, X[2] + .1, X[3] - .1, 3.0, 3.75, .02, 0)
    x = X[2] + 1.6
    g.rect(w, x - 1.9, x + 1.9, -1.75, .85, .05, 'AluHell', **N0)
    for i in range(3):
        scheibe_(g, w, x - 1.72 + i * 1.18, x - .64 + i * 1.18, -1.65, .72, .07, 2)
    w = Wand([T(SN, TP), T(SP, TP)])
    g.rect(w, 0, w.L, Y0, yo, 0, DP, **KW)
    # Glaswand
    w = Wand([T(SN, TG), T(SN, TP)])
    n = 15
    X = [w.L * i / n for i in range(n + 1)]
    yk = float(yT(SN)) - PD
    glaswand(g, w, X, -1.72, yk + .02, 0, (), None, .12, .06, 6, (1.4, 4.7, 7.75))
    zugleiste(g, 'AluDunkel', w, 0, w.L, 0, [(0, 1.36), (.30, 1.37), (.30, 1.44), (0, 1.45)], True, **N0)
    g.rect(w, 0, w.L, Y0 - .3, -1.70, .02, 'BetonHell', **KG)
    # Rolltor des großen Saals, 5 m breit, in einem flachen Rahmen, der nach links noch zwei Felder weiterläuft
    g.rect(w, X[9] + .08, X[11] - .08, -1.75, 3.70, .06, 'BlechGrau', **N0)
    for a, b in ((X[7], X[11]),):
        riegel_(g, w, a, b, 3.76, .05, .14, .12, 'AluHell')
        for x in (a, X[9], b):
            pfosten_(g, w, x, -1.75, 3.7, .05, .13, .12, 'AluHell')
    if not lmlib.GROB:
        for i in range(1, 6):
            riegel_(g, w, X[9] + .1, X[11] - .1, -1.75 + .91 * i, .06, .02, .015, RG)
        x = X[11] - .75
        for a in (x - .5, x + .5):
            pfosten_(g, w, a, -1.72, .40, .06, .03, .015, RG)
        riegel_(g, w, x - .5, x + .5, .40, .06, .03, .015, RG)
    # verglaster Windfang mit hellem Rahmen
    a, b = X[12] + .05, X[13] - .05
    schacht(g, w, a, b, -1.75, .98, 0, 1.30, 'GlasTafel', **N0)
    schacht(g, w, a - .06, b + .06, .98, 1.10, 0, 1.38, 'AluHell', **N0)
    doppeltuer(g, w, (a + b) / 2, -1.72, 1.30, b - a, 2.65)


def elbseite(g):
    """Glaswand unter der Terrassenkante: Foyer und großer Saal hinter klarem Glas, die Seminarräume mit hellen Rollos"""
    e = KE[-1]
    w = Wand([T(e, TG), T(KE[0], TG)])
    X = [e - s for s in KE[::-1]]
    ob = lambda x: float(yT(min(SK, e - x))) - PD if e - x <= SK else float(np.interp(e - x, [SK, 155.45], [yT(SK) - PD, .95]))
    tm = {min(range(len(KE) - 1), key=lambda i: abs((KE[i] + KE[i + 1]) / 2 - s)) for s in TUEREN}

    def art(i, x):
        s = e - x
        if 15 < s < 58.2:
            return None if round((s - KE[0]) / 2.55 - .5) % 9 == 4 else 'RolloGruen'
        if 90.5 < s < 111.2:
            return 'RolloGruen' if round(s / 2.55) % 4 != 1 else None
        return None
    glaswand(g, w, X, YE, ob, 0, (1.40, 4.70, 7.75), art, .12, .06, 6, (.66,))
    g.box(w, 0, w.L, Y0 - .25, YE, -.05, .32, 'BetonHell', faces='flrt', **KG)
    for i in tm:
        s = (KE[i] + KE[i + 1]) / 2
        if ob(e - s) - YE > 2.5:
            hell = s < 58 or 66 < s < 74
            # dunkles Feld des hochgezogenen Rollos über der Tür
            if s < 58 and not lmlib.GROB:
                g.rect(w, e - s - 1.2, e - s + 1.2, YE + 2.3, 2.45, .012, 'PaneelTor', **N0)
            doppeltuer(g, w, e - s, YE, .02, 2.2, 2.25, 'AluHell', hell and s < 58)
    # Schmalseite an der Ecke zum Lieferhof
    g.rect(w, w.L - .03, w.L + SN * 0 + KE[0] - SN, YE, ob(w.L), 0, 'GlasProfil', **N0)
    k = w.L + KE[0] - SN
    pfosten_(g, w, k - .05, Y0, ob(w.L), 0, .12, .10, RG)
    # Abschluss unter der Freitreppe
    v = Wand([T(e, TW), T(e, TG)])
    g.rect(v, 0, v.L, Y0, ob(0), 0, DP, **KW)


def oberlichter(g):
    """Lichtschächte des Saals auf der Terrasse: grüne Glaskästen mit Metalldeckel"""
    for s, t in LICHT:
        y = float(yT(s))
        w = Wand([T(s - 1.12, t - 1.0), T(s + 1.12, t - 1.0)])
        a, b, d = 0, w.L, 2.0
        schacht(g, w, a, b, y - .10, y + .86, -d, 0, 'GlasTafel', **N0)
        if lmlib.FLACH:
            continue
        schacht(g, w, a - .06, b + .06, y + .86, y + .97, -d - .06, .06, 'Zink', **N0)
        if lmlib.GROB:
            continue
        schacht(g, w, a - .03, b + .03, y - .1, y + .10, -d - .03, .03, 'Eisen', **N0)
        for x in (a, b):
            for q in (0, -d):
                g.tube('Edelstahl', [_r(w, x, y, q), _r(w, x, y + .87, q)], .045, 5, **N0)


def mauern(g):
    """Sandsteinmauern zwischen Gehweg und Lieferstraße, unterbrochen an den Einfahrten und Treppenfüßen"""
    def mauer(P, d=.50):
        for (u0, v0, y0), (u1, v1, y1) in zip(P, P[1:]):
            n = max(1, round(math.hypot(u1 - u0, v1 - v0) / (12 if lmlib.GROB else 4)))
            for r in (1, -1):
                a, b = (H(u0, v0), H(u1, v1)) if r > 0 else (H(u1, v1), H(u0, v0))
                w = Wand([a, b])
                X = np.linspace(0, w.L, n + 1)
                Y = np.linspace(y0, y1, n + 1) if r > 0 else np.linspace(y1, y0, n + 1)
                g.between(w, X, np.full(n + 1, -4.3), Y - .10, d / 2, 'SteinPlatte', **KG)
                g.between(w, X, Y - .10, Y, d / 2 + .03, 'SteinPlatte', **KP)
                for x, q in ((0, -1), (w.L, 1)):
                    if r > 0:
                        y = Y[0] if q < 0 else Y[-1]
                        c = [w.xz(x, -d / 2), w.xz(x, d / 2)] if q < 0 else [w.xz(x, d / 2), w.xz(x, -d / 2)]
                        v = Wand(c)
                        g.rect(v, 0, v.L, -4.3, float(y), 0, 'SteinPlatte', **KG)
                if r > 0:
                    f = d / 2 + .03
                    netzflaeche(g, 'SteinPlatte', [[(w.xz(x, q)[0], float(y), w.xz(x, q)[1]) for q in (-f, f)] for x, y in zip(X, Y)], **KP)
            a, b = H(u0, v0), H(u1, v1)
            t = Wand([a, b])
            g.kol([t.xz(0, .27), t.xz(t.L, .27), t.xz(t.L, -.27), t.xz(0, -.27)], -4.3, float(max(y0, y1)))
    yo = lambda u: float(np.interp(u, [-10, 11, 36, 48, 80, 100, 126], [-1.95, -1.75, -1.35, -1.20, -.95, -.72, -.40]))
    # Lücken an den drei Treppenfüßen
    R = [(48.1, 79.4), (82.2, 99.6), (102.4, 119.9), (122.7, 126.4)]
    for a, b in R:
        mauer([(a, -7.7, yo(a)), (b, -7.7, yo(b))])
    mauer([(48.1, -7.7, yo(48)), (48.2, -3.9, yo(48))])
    mauer([(10.9, -8.3, yo(11)), (35.8, -8.2, yo(36))])
    mauer([(35.8, -8.2, yo(36)), (36.0, -4.0, yo(36))])
    mauer([(-53.2, -7.5, -3.05), (-10.0, -8.3, yo(-10))])
    mauer([(-10.0, -8.3, yo(-10)), (-10.7, 2.9, yo(-10))])


def masten(g):
    """24 Fahnenmasten ohne Fahnen auf dem Platz an der Devrientstraße, vier Reihen zu sechs"""
    for i in range(4):
        for j in range(6):
            u, v = 132.45 + 3.41 * i, -21.0 - 3.37 * j
            x, z = H(u, v)
            y = float(np.interp(v, [-38, -21], [-1.62, -1.12]))
            g.tube('EisenHell', [(x, y - .4, z), (x, y + 8, z), (x, y + 14.5, z)], [.085, .070, .045], 5 if lmlib.GROB else 8, **N0)
            if not lmlib.GROB:
                g.lathe('Eisen', (x, z), [(0, y + 14.62), (.06, y + 14.60), (.075, y + 14.52), (.05, y + 14.44)][::-1], 8, **N0)
                g.lathe('EisenHell', (x, z), [(.16, y - .02), (.16, y + .03), (.09, y + .05)], 10, **N0)
            g.kol([(x + .1, z + .1), (x - .1, z + .1), (x - .1, z - .1), (x + .1, z - .1)], y - .5, y + 6)


def koerper(g):
    """Kollision des geschlossenen Baukörpers unter der Platte"""
    P = [(SP, TW), (150.0, TW), (150.0, TG), (SN, TG), (SN, TP), (SP, TP)]
    y = {150.0: float(yT(150.0)), SP: float(yT(SP)), SN: float(yT(SN))}
    for (a, b), (c, d) in zip(P, P[1:] + P[:1]):
        A, B = T(a, b), T(c, d)
        g.col += [(A[0], -4, A[1]), (B[0], -4, B[1]), (B[0], y[c] - .1, B[1]), (A[0], -4, A[1]), (B[0], y[c] - .1, B[1]), (A[0], y[a] - .1, A[1])]


def bau():
    g = Geo()
    platte(g)
    treppe(g)
    strassenseite(g)
    lieferseite(g)
    elbseite(g)
    oberlichter(g)
    mauern(g)
    masten(g)
    for s, t in STU:
        x, z = T(s, t)
        yf = -4.42 if t < -50 else -1.84
        stuetze(g, (x, yf - .5, z), (x, float(yT(s)) - PD + .02, z))
        fussringe(g, x, z, yf)
        g.kol([(x + .25, z + .25), (x - .25, z + .25), (x - .25, z - .25), (x + .25, z - .25)], yf - .5, 9)
    koerper(g)
    return g


def strahler():
    return []
