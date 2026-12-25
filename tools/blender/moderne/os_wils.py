"""Wilsdruffer Straße 21 bis 25 mit dem Flügel an der Weißen Gasse: Straßenfront mit zwei Erkern, Mittelfeld und dem gelbgrünen Zwischenbau,
niedriger Arkadenbau über der Weißen Gasse, Hofbauten.

Front nach einem Foto von der Frauenkirche (Höhen auf wenige Zentimeter, Lage in der Länge etwa ±0,3 m), Einzelheiten im Muster der Altmarktseite,
Weiße Gasse und Höfe nach einem Luftbild (etwa 1 m), Dächer nach Laserdaten. Angenommen: Läden, Unterseiten, Südseite des Arkadenbaus, Hofbauten im Einzelnen.
"""
from oslib import *
import os_zeile as Z

MITTE = (690.0, 100.0)
INFO = info('os_wils.glb', MITTE, ao_weite=3.0, teilhoehe=9.0, notes='Höhen genau, Lage der Achsen auf etwa 0,3 m, Weiße Gasse und Höfe grob; Läden und Hofbauten angenommen')
W = Wand([WO, WW])                                                                   # Straßenfront von Osten nach Westen
LW = W.L
S2 = Wand([GK, WO])                                                                  # Weiße Gasse, nördlicher Teil
S1 = Wand([GS, GK])                                                                  # Weiße Gasse, südlicher Teil
SS = Wand([(682.5, 127.2), GS])                                                      # Südende
HW = Wand([HI, (698.5, 98.8)])                                                       # Hofseite der Straßenzeile
HG = [(698.5, 98.8), (695.9, 106.1), (692.6, 115.9), (687.0, 114.0), (682.5, 127.2)]                 # Hofseite an der Gasse
U = .80
D = Dach()
P, PG = 'OPutzOcker', 'OPutzGruen'
M0, M1, MV = 15.2, 28.9, 1.75                                                        # Zwischenbau: Bereich und Vorsprung

PIL = [(4.30, 5.10), (7.90, 9.0), (11.80, 12.90)]
PIL2 = [(29.0, 29.5), (32.35, 33.3), (36.25, 37.0), (40.5, 41.25), (44.25, 45.2), (48.2, 49.15), (52.0, 52.8), (56.8, 57.6), (60.45, 61.4), (64.4, 65.35), (68.35, 69.1), (72.6, 73.35), (76.3, 77.25), (80.1, 80.67)]
A1 = [(6.1, 2), (10.1, 2), (14.0, 1)]
A2 = [(30.9, 1), (34.8, 2), (42.75, 2), (46.7, 2), (50.7, 1), (58.9, 1), (62.9, 2), (66.85, 2), (74.8, 2), (78.7, 1)]
ERKER = [38.75, 70.85]
FELD = (52.8, 56.8)
MA = [(18.3, 2), (22.3, 2), (26.35, 2)]
MP = [(15.9, 16.9), (19.85, 20.75), (23.85, 24.8), (27.9, 28.9)]


def strasse(g):
    w = W
    # ------------------------------------------------ Osten und Hauptteil: die Läden stehen im Osten hinter dem Laubengang
    for s0, s1, A, PL, erk, feld in ((0, M0, A1, PIL, [], None), (M1, LW, A2, PIL2, ERKER, FELD)):
        tief, putz = [], []
        ax = sorted([c for c, n in A] + erk + ([sum(feld) / 2] if feld else []))
        bogen = []
        for i, c in enumerate(ax):
            tief.append(Z.zwischen(g, w, c)) if s0 > 0 or c > 13 else None           # im Osten sitzt hier der Arkadenbau davor
            if c in erk:
                bogen.append((c, 1.10, 3.9))
                bogentor(g, w, c, 1.10, U, 3.9, tief=.6)
                continue
            art = ('mode', 'waren', 'waren', 'mode', 'cafe')[i % 5]
            t = c if i % 4 == 2 else None
            text = {30.9: None, 34.8: 'MODE', 42.75: 'SCHMUCK', 50.7: 'OPTIK', 54.8: 'BLUMEN', 62.9: 'WOHNEN', 66.85: 'SPIELZEUG', 74.8: 'SCHUHE', 10.1: 'TEE'}.get(c)
            tief.append(laden(g, w, c - 1.42, c + 1.42, U, 5.34, art, 110 + i + int(s0), tuer=t, tafel=4.70, text=text))
        Z.sockelwand(g, w, s0, s1, tief, U, bogen)
        for c, n in A:
            putz += Z.reihen(g, w, c, n)
        for i, c in enumerate(erk):
            erker(g, w, c, 1.66, .80, REIHEN[:3], 10.02, 19.55, 1.40, 'haube', 40 + i * 2)
            u, o = REIHEN[3]
            putz.append(erkerloch(c, 1.66, 10.06, 19.5))
            putz.append(fenster(g, w, c, 1.50, u + .25, o, 0, fl=2, sp=2, re=3, rand=.18, oben=.18, unten=.17))
        if feld:
            Z.mittelfeld(g, w, *feld, .45)
            putz.append((feld[0] + .02, feld[1] - .02, G1 + .42, KRANZ_U + .04))
        felder(g, w, s0, s1, G1 + .1, KRANZ_U + .05, rahmen_ops(putz), 0, P)
        PX = ([(0, 1.7)] if s0 == 0 else []) + PL
        Z.lisenen(g, w, PX)
        S = sorted(PX + [(c - .93, c + .93) for c, n in A] + [(c - 1.68, c + 1.68) for c in erk] + ([feld] if feld else []))
        T = [s0] + [q for v in S for q in v] + [s1]
        Z.sockelband(g, w, [(p, q) for p, q in zip(T[::2], T[1::2]) if q - p > .06])
        a, b = feld or (None, None)
        V = verkroepft(w, s0, s1, sorted([q for q in PX if not feld or q[1] < a - .01 or q[0] > b + .01] + ([(PIL2[6][0], PIL2[7][1])] if feld else [])), 0, .08)
        g.sweep(SIMS, V, GURT_G, w=w, caps=True, smooth=False, **EIS)
        g.sweep(SIMS, V, KRANZ_G, w=w, caps=True, smooth=False, **EIS)
        if feld and not lmlib.GROB:                                                  # vorgezogene Gesimsstücke über dem Mittelfeld
            for pr in (GURT_G, KRANZ_G):
                g.sweep(SIMS, [(a, 0), (a, .45), (b, .45), (b, 0)], pr, w=w, smooth=False, **EIS)
        liegend(g, w, s0, s1, DZ, .1, KRANZ_O, 'GKies')
        PO = [(p - .02, q + .02) for p, q in PX]
        if feld:
            m = (a + b) / 2
            balustrade(g, w, s0, m - 1.95, [q for q in PO if q[1] < m - 1.7], KRANZ_O, BRUEST, .22)
            balustrade(g, w, m + 1.95, s1, [q for q in PO if q[0] > m + 1.7], KRANZ_O, BRUEST, .22)
        else:
            balustrade(g, w, s0, s1, PO, KRANZ_O, BRUEST, .22)
        Z.dachgeschoss(g, w, s0 if feld else laengs(W, CA), s1, [(c, 1.25) for c in ax], PX, putz=P, luecken=erk)
    for s in (12.98, 33.4, 48.1, 61.5, 77.35):
        fallrohr(g, w, s, KRANZ_O, TRAUFE - .1, DZ + .30)
    zwischenbau(g)


def zwischenbau(g):
    """gelbgrüner Bauteil: springt gut anderthalb Meter vor, oberstes Geschoss bündig, eigenes Walmdach"""
    w, d = W, MV
    tief, putz, oben = [], [], []
    v = Wand([w.xz(M0, d), w.xz(M1, d)])
    q0 = M0
    for i, (c, n) in enumerate(MA):
        tief.append(laden(g, v, c - q0 - 1.42, c - q0 + 1.42, U, 5.34, ('waren', 'cafe', 'waren')[i], 150 + i, tuer=c - q0 if i == 1 else None, tafel=4.70, text=('BLUMEN', None, 'WEIN')[i]))
        tief.append(Z.zwischen(g, v, c - q0))
        putz += Z.reihen(g, v, c - q0, n)
        oben.append(fenster(g, v, c - q0, 2.10, 24.10, 25.72, 0, n=2, fl=2, sp=1, re=2, rand=.17, oben=.17, unten=.17))
    Z.sockelwand(g, v, 0, v.L, tief, U)
    felder(g, v, 0, v.L, G1 + .1, KRANZ_U + .05, rahmen_ops(putz), 0, PG)
    felder(g, v, 0, v.L, KRANZ_O - .05, TRAUFE + .02, rahmen_ops(oben), 0, PG)
    PL = [(a - q0, min(b - q0, v.L)) for a, b in MP]
    Z.lisenen(g, v, PL)
    for a, b in PL:
        kasten(g, v, a, b, KRANZ_O, TRAUFE - .40, 0, .07, HELL, 'flr', **ST)
    S = sorted(PL + [(c - q0 - .93, c - q0 + .93) for c, n in MA])
    T = [0] + [q for x in S for q in x] + [v.L]
    Z.sockelband(g, v, [(p, q) for p, q in zip(T[::2], T[1::2]) if q - p > .06])
    k0, k1 = Wand([w.xz(M0, 0), w.xz(M0, d)]), Wand([w.xz(M1, d), w.xz(M1, 0)])
    for k in (k0, k1):
        g.rect(k, 0, k.L, -.3, G1 + .1, 0, STEIN, **ST)
        g.rect(k, 0, k.L, G1 + .1, KRANZ_O, 0, PG, **ST)
        g.rect(Wand([k.xz(-1.4) if k is k0 else k.xz(0), k.xz(k.L) if k is k0 else k.xz(k.L + 1.4)]), 0, k.L + 1.4, KRANZ_O, TRAUFE, 0, PG, **ST)
    vv = 0 if lmlib.GROB else .08
    R = [k0.xz(0), v.xz(-vv, vv)] + [v.xz(*t) for t in verkroepft(v, 0, v.L, PL, 0, .08)[1:-1]] + [v.xz(v.L + vv, vv), k1.xz(k1.L)]
    g.sweep(SIMS, R, GURT_G, smooth=False, **EIS)
    g.sweep(SIMS, R, [(max(a, 0) * .8, y) for a, y in KRANZ_G[:-1]] + [(0, KRANZ_O + .06)], smooth=False, **EIS)
    rinne(g, v, -.30, v.L + .30, .45, TRAUFE, PL)
    D_ = Dach(TRAUFE, 33.65, .45, -5.5 - MV)
    m0, m1 = 18.3 - q0, 25.6 - q0
    k = dict(age=.4, ash=0)
    A, B = f3(v, -.35, .45, TRAUFE), f3(v, v.L + .35, .45, TRAUFE)
    b = DW - MV
    C, E = f3(v, v.L + .35, b, TRAUFE), f3(v, -.35, b, TRAUFE)
    P0, P1 = f3(v, m0, D_.df, 33.65), f3(v, m1, D_.df, 33.65)
    for p in ([A, B, P1, P0], [B, C, P1], [E, A, P0], [C, E, P0, P1]):
        g.dach('OZiegelDunkel', p, **k)
    if not lmlib.GROB:
        for p in ([A, P0], [B, P1], [P0, P1], [C, P1], [E, P0]):
            g.tube('OFirst', [tuple(np.array(q) + np.array([0, .03, 0])) for q in p], .12, 6, **N0)
    for c in (20.2, 22.75, 25.2):
        gaube(g, v, c - q0, D_)


TE, DW, DG = DZ + .45, -13.4, -14.6                                                  # Traufen: Dachgeschoss, Hofseite Straße, Hofseite Gasse
CE = kreuz(W, TE, S2, TE)                                                            # Dachecke an der Straßenecke
CA = kreuz(W, DZ, S2, DZ)                                                            # Wandecke des Dachgeschosses
SA, SB, SD = 13.8, 7.0, -21.2                                                        # Südblock: Breite, First, Tiefe


def daecher(g):
    w, z, k = W, 'OZiegelDunkel', dict(age=.4, ash=0)
    df, f = D.df, FIRST
    P3 = lambda p, y: (float(p[0]), y, float(p[1]))
    CR, CH = kreuz(W, df, S2, df), kreuz(W, DW, S2, DG)                              # First- und Kehlpunkt an der Straßenecke
    KE, KF, KH = kreuz(S1, TE, S2, TE), kreuz(S1, df, S2, df), kreuz(S1, DG, S2, DG) # Knick der Gasse: Traufe, First, Hoftraufe
    a = lambda s, d, y: f3(S1, s, d, y)
    r = laengs(w, CR)
    dachhaut(g, w, laengs(w, CE), M0 + 6, D, (), z, o0=r)
    dachhaut(g, w, M1 - 6, LW + 5.8, D, [(c, 1.0, DZ + .015) for c in ERKER], z)
    g.dach(z, [P3(CH, TRAUFE), P3(CR, f), f3(w, LW + 5.8, df, f), f3(w, LW + 5.8, DW, TRAUFE)], **k)
    g.dach(z, [P3(KE, TRAUFE), P3(CE, TRAUFE), P3(CR, f), P3(KF, f)], **k)
    g.dach(z, [P3(KH, TRAUFE), P3(CH, TRAUFE), P3(CR, f), P3(KF, f)], **k)
    g.dach(z, [a(SB, TE, TRAUFE), P3(KE, TRAUFE), P3(KF, f), a(SB, df, f)], **k)
    g.dach(z, [a(SB, DG, TRAUFE), P3(KH, TRAUFE), P3(KF, f), a(SB, df, f)], **k)
    # Südblock mit quer laufendem First, vorn und hinten gewalmt
    v, h, u = .45, SD - .05, f + .10
    A, B, C, E = a(-.05, v, TRAUFE), a(SA + .05, v, TRAUFE), a(SA + .05, h, TRAUFE), a(-.05, h, TRAUFE)
    F0, F1 = a(SB, -7.6, u), a(SB, SD + 7.0, u)
    for p in ([A, B, F0], [B, C, F1, F0], [C, E, F1], [E, A, F0, F1]):
        g.dach(z, p, **k)
    if not lmlib.GROB:
        o = lambda p: tuple(np.array(p) + np.array([0, .03, 0]))
        for p, q in ((f3(w, r, df, f), f3(w, M0 + 5, df, f)), (f3(w, M1 - 5, df, f), f3(w, LW + 5.8, df, f)), (P3(CE, TRAUFE), P3(CR, f)), (P3(CR, f), P3(KF, f)), (P3(KF, f), a(SB, df, f)),
                     (A, F0), (B, F0), (F0, F1), (E, F1), (C, F1)):
            g.tube('OFirst', [o(p), o(q)], .12, 6, **N0)
    for c in ERKER:
        zwerchhaus(g, w, c, D, P, ziegel=z)
    for c in (6.25, 10.25, 31.0, 34.9, 46.9, 51.0, 55.25, 59.3, 63.3, 75.6, 78.9):
        gaube(g, w, c, D, art='giebel', ziegel=z)
    for s in (36.5, 48.8, 64.6, 73.0):
        luefter(g, w, s, D, .8)
    for s in (17.5, 24.0):
        gaube(g, S1, s, D, art='giebel', ziegel=z)
    gaube(g, S1, 6.9, Dach(TRAUFE, u, v, -7.6), art='giebel', ziegel=z)
    for s in (6.5, 13.0):
        gaube(g, S2, s, D, art='giebel', ziegel=z)


def gasse(g):
    """Weiße Gasse: im Süden breite Felder zwischen Steinlisenen, danach Achsen wie an der Straße"""
    # ------------------------------------------------ südlicher Teil, erstes Stück
    w = S1
    a = 13.8
    tief, putz, oben = [], [], []
    for i, c in enumerate((2.3, 6.7, 11.1)):
        tief.append(laden(g, w, c - 1.75, c + 1.75, U, 5.50, ('cafe', 'cafe', 'waren')[i], 170 + i, tuer=c if i == 1 else None, tafel=4.85, text=('BISTRO', None, 'KERAMIK')[i]))
        tief.append(fenster(g, w, c, 3.1, 6.62, 8.86, 0, n=3, fl=1, sp=2, re=3, rand=.15, oben=.16, unten=.14, bank=False))
        for u, o in REIHEN + [(24.15, 25.75)]:
            (oben if u > 24 else putz).append(fenster(g, w, c, 3.1, u, o, 0, n=3, fl=1, sp=2, re=3, rand=.12, oben=.14, unten=.14, bank=True))
        if not lmlib.GROB:
            for (u, o), (u2, o2) in zip(REIHEN[:-1], REIHEN[1:]):
                kasten(g, w, c - 1.50, c + 1.50, o + .28, u2 - .28, 0, .035, 'OPutzRosa', 'flrtb', **ST)
    Z.sockelwand(g, w, 0, a, tief, U)
    felder(g, w, 0, a, G1 + .1, KRANZ_U + .05, rahmen_ops(putz), 0, P)
    felder(g, w, 0, a, KRANZ_O - .05, TRAUFE, rahmen_ops(oben), 0, P)
    PS = [(0, .45), (4.15, 4.85), (8.55, 9.25), (13.0, 13.8)]
    for p, q in PS:
        lisene(g, w, p, q, G2 - .76, KRANZ_U, 0, .16, mat=STEIN, fuss=.78)
        kasten(g, w, p, q, KRANZ_O, TRAUFE - .4, 0, .07, STEIN, 'flr', **ST)
    # ------------------------------------------------ übrige Achsen
    tb, pb = [], []
    B = [(15.7, 1), (20.0, 2), (24.3, 2)]
    for i, (c, n) in enumerate(B):
        tb.append(laden(g, w, c - 1.42, c + 1.42, U, 5.34, ('waren', 'cafe', 'mode')[i], 180 + i, tuer=c if i == 1 else None, tafel=4.70, text=(None, 'CAFE', None)[i]))
        tb.append(Z.zwischen(g, w, c))
        pb += Z.reihen(g, w, c, n)
    Z.sockelwand(g, w, a, w.L, tb, U)
    felder(g, w, a, w.L, G1 + .1, KRANZ_U + .05, rahmen_ops(pb), 0, P)
    PB = [(17.4, 18.2), (21.75, 22.55), (w.L - .8, w.L)]
    Z.lisenen(g, w, PB)
    C = [(2.2, 2), (6.2, 2), (10.2, 2), (14.2, 1), (17.4, 1)]
    PC = [(0, .6), (3.8, 4.6), (7.8, 8.6), (11.95, 12.75), (15.4, 16.2), (S2.L - .55, S2.L)]
    tc, pc = [], []
    for i, (c, n) in enumerate(C):
        if i < 4:
            tc.append(laden(g, S2, c - 1.3, c + 1.3, U, 5.34, ('mode', 'waren', 'cafe', 'waren')[i], 190 + i, tuer=c if i == 2 else None, tafel=4.70, text=('LEDER', None, 'EIS', None)[i]))
            if i < 2:                                                                # danach schließt der Arkadenbau an
                tc.append(Z.zwischen(g, S2, c))
        pc += Z.reihen(g, S2, c, n)
    Z.sockelwand(g, S2, 0, S2.L, tc, U)
    felder(g, S2, 0, S2.L, G1 + .1, KRANZ_U + .05, rahmen_ops(pc), 0, P)
    Z.lisenen(g, S2, PC)
    # ------------------------------------------------ Südende: oben Fenster, unten vom Nachbarhaus verdeckt
    s = SS
    ps = []
    for c in (3.2, 7.4, 11.6, 16.2):
        for u, o in [q for q in REIHEN if q[0] > (13 if c > 15 else 20)]:
            ps.append(fenster(g, s, c, 1.2, u, o, 0, fl=2, sp=1, re=3, rand=.16, kampf=u + (o - u) * .65))
    felder(g, s, 0, s.L, -.3, KRANZ_U + .05, rahmen_ops(ps), 0, P)
    g.rect(s, 0, s.L, KRANZ_O - .05, TRAUFE, 0, P, **ST)
    # ------------------------------------------------ Gesimse rundum
    vv = 0 if lmlib.GROB else .08
    n = S1.n[0] + S2.n[0]
    n = n / (1 + S1.n[0] @ S2.n[0]) * vv
    R = [s.xz(0), S1.xz(-vv, vv)] + [S1.xz(*t) for t in verkroepft(S1, 0, S1.L, PS + PB, 0, .08)[1:-1]] + [(GK[0] + n[0], GK[1] + n[1])] + [S2.xz(*t) for t in verkroepft(S2, 0, S2.L, PC, 0, .08)[1:-1]] + [W.xz(-vv, vv), W.xz(1.7, vv)]
    g.sweep(SIMS, R, GURT_G, smooth=False, **EIS)
    g.sweep(SIMS, R, KRANZ_G, smooth=False, **EIS)
    # ------------------------------------------------ Dachgeschoss mit Balustrade ab der vierten Achse
    liegend(g, S1, a, S1.L + .3, DZ, .1, KRANZ_O, 'GKies')
    liegend(g, S2, -.3, S2.L, DZ, .1, KRANZ_O, 'GKies')
    balustrade(g, S1, a, S1.L, [(a, a + .5)] + PB, KRANZ_O, BRUEST, .22)
    balustrade(g, S2, 0, S2.L, PC, KRANZ_O, BRUEST, .22)
    KW = kreuz(S1, DZ, S2, DZ)
    Z.dachgeschoss(g, S1, a, laengs(S1, KW), [(c, 1.2) for c, n_ in B], PB[:2], putz=P)
    Z.dachgeschoss(g, S2, laengs(S2, KW), laengs(S2, CA), [(c, 1.2) for c, n_ in C[:4]], PC[1:5], putz=P)
    k = Wand([S1.xz(a, 0), S1.xz(a, DZ)])
    k = k if k.n[0] @ S1.t[0] > 0 else Wand([S1.xz(a, DZ), S1.xz(a, 0)])
    g.rect(k, 0, k.L, KRANZ_O, TRAUFE, 0, P, **ST)
    rinne(g, S1, -.2, a, .45, TRAUFE, PS)


def arkadenbau(g):
    """niedriger Bau vor der Front: elf Bögen, darüber dreiteilige Fenster und Dachterrasse; über der Weißen Gasse unten offen"""
    F = Wand([(748.2, 92.0), (703.1, 81.5)])
    Lf, y0, d = F.L, .78, 5.2
    ya, yd = 10.20, 10.42                                                            # Gesims und Terrasse
    B = [(1.95 + 4.12 * i, 1.45, 4.15) for i in range(11)]
    H = [(c - 1.25, c + 1.25, 6.80, 9.20) for c, r, k in B]
    if lmlib.FLACH:
        g.rect(F, 0, Lf, -.3, 5.9, 0, STEIN, **ST)
        for c, r, k in B:
            X_ = c + r * np.array([-1, -.7, 0, .7, 1])
            g.between(F, X_, np.full(5, y0), k + r * np.array([0, .7, 1, .7, 0]), .03, 'ADunkel', **N0)
    else:
        bogenwand(g, F, 0, Lf, -.3, 5.9, B, 0, STEIN)
        for c, r, k in B:
            bogenrand(g, F, c, r, k, -.6, 0, .30, .04, SIMS)
            leibung(g, F, c - r, c + r, -.3, k, -.6, 0, STEIN, 'lr', **ST)
        v = rueck(F, 0, Lf, -.6)
        bogenwand(g, v, 0, Lf, -.3, 5.55, [(Lf - c, r, k) for c, r, k in B][::-1], 0, STEIN)
    ops = [fenster(g, F, c, 2.5, 6.80, 9.20, 0, n=3, fl=1, sp=2, re=3, rand=.16, oben=.18, unten=.16, bank=False, raum=0) for c, r, k in B]
    felder(g, F, 0, Lf, 5.9, ya + .1, rahmen_ops(ops), 0, STEIN)
    if not lmlib.GROB:
        for i in range(12):
            s = min(max(1.95 + 4.12 * (i - .5), .5), Lf - .5)
            kasten(g, F, s - .42, s + .42, 5.95, ya - .02, 0, .06, STEIN, 'flr', **ST)
    # Umriss oben: Westteil vor der Zeile, Mittelteil über der Gasse, Ostteil bis zum Haus gegenüber
    ost, west = 748.0, 703.0
    U_ = [(748.2, 92.0), (703.1, 81.5), (702.3, 85.3), (714.0, 88.5), (713.0, 97.6), (732.1, 102.2), (733.6, 92.8), (747.3, 96.1)]
    g.sweep(SIMS, U_[:3], GURT_K(5.90), **EIS)
    KR = [(0, ya - .06), (.05, ya - .04), (.09, ya + .06), (.26, ya + .13), (.31, ya + .24), (.36, ya + .34), (-.3, ya + .36)]
    g.sweep(SIMS, U_, KR, closed=True, smooth=False, **EIS)
    g.poly('GPlatten', [(x, yd, z) for x, z in U_], n=(0, 1, 0), **ST)
    # Untersicht: Laubengang mit Kreuzgewölben, über der Gasse Balkendecke
    g.poly('APutzHell', [(x, 5.52, z) for x, z in U_[::-1]], n=(0, -1, 0), **ST)
    for i, (c, r, k) in enumerate(B):
        if lmlib.GROB or c < 14.2:
            continue
        t = c + 2.06                                                                 # Unterzüge, über der Gasse bis zur Südseite
        kasten(g, F, t - .20, t + .20, 5.12, 5.55, -13.3 if 16.5 < t < 34.5 else -d + .2, -.55, STEIN, 'lrb', **ST)
        laterne(g, F.xz(c, -2.9), 3.75, .74, 90, kette=5.52)
    # Südseite: vier Bögen über der Gasse
    G_ = Wand([U_[4], U_[5]])
    BG = [(2.45 + 4.9 * i, 1.85, 3.55) for i in range(4)]
    if lmlib.FLACH:
        g.rect(G_, 0, G_.L, -.3, 5.9, 0, STEIN, **ST)
        for c, r, k in BG:
            X_ = c + r * np.array([-1, -.7, 0, .7, 1])
            g.between(G_, X_, np.full(5, y0), k + r * np.array([0, .7, 1, .7, 0]), .03, 'ADunkel', **N0)
    else:
        bogenwand(g, G_, 0, G_.L, -.3, 5.9, BG, 0, STEIN)
        for c, r, k in BG:
            bogenrand(g, G_, c, r, k, -.6, 0, .30, .04, SIMS)
            leibung(g, G_, c - r, c + r, -.3, k, -.6, 0, STEIN, 'lr', **ST)
        v = rueck(G_, 0, G_.L, -.6)
        bogenwand(g, v, 0, v.L, -.3, 5.55, [(v.L - c, r, k) for c, r, k in BG][::-1], 0, STEIN)
    og = [fenster(g, G_, c, 2.5, 6.80, 9.20, 0, n=3, fl=1, sp=2, re=3, rand=.16, oben=.18, unten=.16, bank=False, raum=4) for c, r, k in BG]
    felder(g, G_, 0, G_.L, 5.9, ya + .1, rahmen_ops(og), 0, STEIN)
    for a, b in ((U_[1], U_[2]), (U_[2], U_[3]), (U_[3], U_[4]), (U_[5], U_[6]), (U_[6], U_[7]), (U_[7], U_[0])):
        v = Wand([a, b])
        u = -.3 if (a, b) in ((U_[1], U_[2]), (U_[7], U_[0])) else 5.5
        if u < 0 and not lmlib.GROB:                                                 # Stirnseiten: im Westen offener Bogen
            k = (v.L / 2, min(1.30, v.L / 2 - .5), 4.0)
            bogenwand(g, v, 0, v.L, -.3, 5.9, [k], 0, STEIN)
            leibung(g, v, k[0] - k[1], k[0] + k[1], -.3, k[2], -.5, 0, STEIN, 'lr', **ST)
            bogenrand(g, v, *k, -.5, 0, .22, .04, SIMS)
            g.rect(v, 0, v.L, 5.9, ya + .1, 0, STEIN, **ST)
        else:
            g.rect(v, 0, v.L, u, ya + .1, 0, STEIN, **ST)
    # Terrasse: Balustrade, Schirme, Tische
    PF = [(max(0, s - .45), min(Lf, s + .45)) for s in [1.95 + 4.12 * (i - .5) for i in range(12)]]
    balustrade(g, F, 0, Lf, PF, yd, 11.45, -.12)
    v = Wand([U_[1], U_[2]])
    balustrade(g, v, .1, v.L, [], yd, 11.45, -.12)
    balustrade(g, G_, 0, G_.L, [(0, .4), (4.7, 5.1), (9.6, 10.0), (14.5, 14.9), (G_.L - .4, G_.L)], yd, 11.45, -.12)
    if not lmlib.FLACH:
        r = random.Random(5)
        for x, z in ((722.5, 91.0), (728.0, 92.6), (719.0, 96.0), (724.6, 97.4), (729.6, 98.6), (738.5, 92.6)):
            terrassentisch(g, x, z, yd, r)


def terrassentisch(g, x, z, y, r):
    """Marktschirm mit Tisch und Stühlen auf der Dachterrasse"""
    n = 8
    R, h, t = 1.55, 2.35, r.uniform(0, .7)
    K = [(x + R * math.cos(t + 2 * math.pi * i / n), z + R * math.sin(t + 2 * math.pi * i / n)) for i in range(n)]
    for i in range(n):
        a, b = K[i], K[(i + 1) % n]
        g.dach('GSegelOben', [(a[0], y + h, a[1]), (b[0], y + h, b[1]), (x, y + h + .55, z)], **N0)
        g.poly('GSegelOben', [(a[0], y + h - .01, a[1]), (x, y + h + .54, z), (b[0], y + h - .01, b[1])], n=(0, -1, 0), **N0)
    if lmlib.GROB:
        return
    g.tube('GMetallDunkel', [(x, y, z), (x, y + h + .5, z)], .03, 6, **N0)
    g.lathe('AHolzRot', (x, z), [(.42, y + .70), (.42, y + .74), (0, y + .745)], 12, **N0)
    for i in range(4):
        a = t + math.pi / 2 * i + .3
        cx, cz = x + .78 * math.cos(a), z + .78 * math.sin(a)
        u, v = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
        for p, q in ((-.19, -.19), (.19, -.19), (.19, .19), (-.19, .19)):
            o = np.array([cx, cz]) + u * p + v * q
            g.tube('GMetallDunkel', [(o[0], y, o[1]), (o[0], y + (.86 if p > 0 else .44), o[1])], .011, 4, **N0)
        w = Wand([tuple(np.array([cx, cz]) - v * .21 + u * .21), tuple(np.array([cx, cz]) + v * .21 + u * .21)])
        for d0, d1, u0, u1 in ((-.42, 0, .43, .46), (-.02, .01, .62, .86)):
            block(g, w, 0, w.L, y + u0, y + u1, d0, d1, 'AHolzRot')


def hof(g):
    """Rückseiten zum Hof mit hellen Treppenhausbahnen, dazu die flachen Hofbauten"""
    w = HW
    A = {4.2: 2, 8.3: 2, 12.4: 2, 15.6: 1, 22.6: 1, 26.8: 2, 31.0: 2, 35.2: 1, 43.0: 1, 47.2: 2, 51.4: 2, 55.6: 1, 64.0: 2}
    A = {a: n for a, n in A.items() if a < w.L - 2}
    hoffront(g, w, 0, w.L, A, treppen=(19.1, 39.1, 59.8), D=Dach(TRAUFE, FIRST, 0, -5.8), zwerch='OZiegelDunkel', frei=0)
    for a, b in zip(HG[:-1], HG[1:]):
        v = Wand([b, a])                                                             # Außenseite zum Hof
        n = max(1, int(v.L / 4.1))
        ax = {(i + .5) * v.L / n: 2 if v.L / n > 3.6 else 1 for i in range(n)}
        hoffront(g, v, 0, v.L, ax if v.L > 7 else ({v.L / 2: 1} if v.L > 3 else {}), D=Dach(TRAUFE, FIRST, 0, -7.0), frei=0)
    # flache Hofbauten mit Kiesdach und Oberlichtern
    for Q, y in (([(632.2, 83.4), (670.5, 92.4), (669.0, 98.3), (644.0, 92.5), (640.5, 108.5), (626.4, 105.2)], 4.8), ([(626.2, 105.4), (628.6, 105.9), (624.0, 124.0), (621.6, 123.4)], 4.6)):
        Q = Q if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(Q, Q[1:] + Q[:1])) < 0 else Q[::-1]
        for a, b in zip(Q, Q[1:] + Q[:1]):
            v = Wand([a, b])
            n = int(v.L / 4.2)
            ops = [fenster(g, v, (i + .5) * v.L / n, 2.2, 1.9, 3.5, 0, n=2, fl=1, sp=2, re=2, rand=.10, bank=False, raum=0) for i in range(n)]
            felder(g, v, 0, v.L, -.3, y, rahmen_ops(ops), 0, 'APutzHof')
        g.poly('GKies', [(x, y - .25, z) for x, z in Q], n=(0, 1, 0), **ST)
        g.sweep('GMetallDunkel', Q, [(0, y - .12), (.05, y - .10), (.05, y + .02), (-.30, y + .03), (-.30, y - .3)], closed=True, smooth=False, **N0)
    if not lmlib.FLACH:
        v = Wand([(633.5, 95.6), (640.0, 97.2)])
        for i in range(4):
            block(g, v, -3 + i * 2.6, -1.4 + i * 2.6, 4.55, 4.95, -.8, .8, 'GMetallDunkel')
            liegend(g, v, -2.9 + i * 2.6, -1.5 + i * 2.6, -.7, .7, 4.96, 'GSegelOben')


def bau():
    g = Geo()
    LAMPEN.clear()
    strasse(g)
    gasse(g)
    daecher(g)
    arkadenbau(g)
    hof(g)
    for s in (33.0, 44.7, 57.3, 68.0, 76.8) if not lmlib.GROB else ():
        strahlerkasten(g, W, s, G1 + .47, .24)
    V = Wand([W.xz(M0, MV), W.xz(M1, MV)])
    P1 = [W.xz(M1, 0), W.xz(LW - .9)]                                                # Schwelle entlang aller Schaufenster
    for Q in ([S1.xz(0), GK, W.xz(0), W.xz(M0, 0)], [V.xz(-.0), V.xz(V.L)], P1):
        g.sweep('AGranit', Q, [(.30, U - .7), (.30, U), (0, U)], caps=True, smooth=False, **ST)
    for w, a, b in ((W, 0, M0), (W, M1, LW - .9), (V, 0, V.L), (S1, 0, S1.L), (S2, 0, S2.L)):
        liegend(g, w, a, b, -.7, .02, U - .002, 'AGranit')
        kolrampe(g, w, a, b, .75, U - .10, .30, U)
        kolrampe(g, w, a, b, .30, U, -.5, U)
    # Physik
    aussen = [S1.xz(0), GK, W.xz(0), W.xz(M0), W.xz(M0, MV), W.xz(M1, MV), W.xz(M1), W.xz(LW), HI, (698.5, 98.8), (692.6, 115.9), (687.0, 114.0), (682.5, 127.2)]
    g.kol(aussen, -.6, 26.8)
    U_ = [(748.2, 92.0), (703.1, 81.5), (702.3, 85.3), (714.0, 88.5), (713.0, 97.6), (732.1, 102.2), (733.6, 92.8), (747.3, 96.1)]
    g.kol(U_, 5.5, 10.4)
    g.boden(U_[::-1], 5.5)
    F, G_ = Wand([U_[0], U_[1]]), Wand([U_[4], U_[5]])
    for w, B in ((F, [(1.95 + 4.12 * i, 1.45) for i in range(11)]), (G_, [(2.45 + 4.9 * i, 1.85) for i in range(4)])):
        X = [0] + [q for c, r in B for q in (c - r, c + r)] + [w.L]
        for a, b in zip(X[::2], X[1::2]):
            if b - a > .1:
                g.kol([w.xz(a, 0), w.xz(b, 0), w.xz(b, -.6), w.xz(a, -.6)], -.6, 5.6)
    for Q, y in (([(632.2, 83.4), (670.5, 92.4), (669.0, 98.3), (644.0, 92.5), (640.5, 108.5), (626.4, 105.2)], 4.8), ([(626.2, 105.4), (628.6, 105.9), (624.0, 124.0), (621.6, 123.4)], 4.6)):
        g.kol(Q, -.6, y)
    return an_ort(g, MITTE)


def strahler():
    return lampen_ort(LAMPEN, MITTE)
