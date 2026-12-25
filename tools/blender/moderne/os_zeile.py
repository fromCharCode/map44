"""Altmarkt 5 und 6: lange Zeile an der Ostseite mit zwei Erkern und Mittelfeld, dazu der Ecktrakt zur Kreuzkirche mit Segmentgiebel und Walmdach.

Front über eine ausgerichtete Kamera ausgemessen (Achsen, Wandvorlagen, Geschosse, Erker, Dachhäuser), Einzelheiten nach Nahaufnahmen, Dächer nach
Laserdaten, Hofseite nach einem Luftbild. Angenommen: Ladenräume, Südseite des Ecktrakts, untere Geschosse im Hof und Form der Hofeckbauten.
"""
from oslib import *

MITTE = (612.0, 120.0)
INFO = info('os_zeile.glb', MITTE, ao_weite=3.0, teilhoehe=9.0, notes='Front über ausgerichtete Kamera, Dach nach Laserdaten, Hof nach Luftbild; Läden, Südseite und Höfe unten angenommen')
W = Wand([ZN, ZS])                                                                   # Zeile von Norden nach Süden
E = Wand([EN, ES])                                                                   # Ecktrakt zum Platz
X = Wand([ES, EO])                                                                   # Ecktrakt nach Süden
O = Wand([EO, (617.0, 145.4)])                                                       # Ecktrakt nach Osten
H = Wand([(617.0, 145.4), (628.7, 96.9)])                                            # Hof
LW, LE, LX = W.L, E.L, X.L
U, UE = .95, 1.05                                                                    # Boden der Läden
P = 'OPutzRosa'
D = Dach()
DH = Dach(TRAUFE, FIRST, 0, -6.2)                                            # Hofseite

PIL = [(0, .55), (3.02, 4.15), (6.35, 7.30), (10.75, 11.70), (14.17, 15.29), (18.10, 19.21), (21.72, 22.42), (26.40, 27.10), (29.86, 30.82), (33.75, 34.76), (37.35, 38.30), (41.80, 42.75), (45.45, 46.44)]
ACHSEN = [(12.9, 2), (16.75, 2), (20.58, 1), (28.33, 1), (32.24, 2), (36.11, 2), (44.0, 2), (47.95, 2)]
ERKER = [9.03, 40.05]
FELD = (22.42, 26.40)
HAUS = [9.03, 24.4, 40.05]                                                           # gemauerte Dachhäuser


def erstes(g, w, c, d=0.0, br=1.40):
    """Fenster des ersten Obergeschosses: Rahmen bis auf den Hauptgurt, Brüstungsfeld, geschweifte Verdachung"""
    u, o = REIHEN[0]
    q = fenster(g, w, c, br, u, o, d, fl=2, sp=2, re=3, rand=.22, oben=.22, unten=u - G1 - .46, bank=False)
    if not lmlib.GROB:
        kasten(g, w, c - br / 2 - .10, c + br / 2 + .10, u - .12, u, d, d + .13, SIMS, 'flrtb', **ST)
        kasten(g, w, c - br / 2 + .12, c + br / 2 - .12, G1 + .56, u - .22, d + .05, d + .08, SIMS, 'flrtb', **ST)
    welle(g, w, c, br + .82, o + .58, d, .28, .24, unten=o + .20)
    return q


def reihen(g, w, c, n, d=0.0, erst=True, ab=1):
    """Fensterreihen einer Achse, liefert die Wandausschnitte; n = 2: Doppelfenster mit Steinpfosten"""
    ops = [erstes(g, w, c, d)] if erst else []
    for u, o in REIHEN[ab:]:
        ops.append(fenster(g, w, c, 2.25 if n == 2 else 1.10, u, o, d, n=n, fl=2, sp=1, re=3, rand=.17, oben=.17, unten=.17, kampf=u + (o - u) * .65, gitter_=False))
    return ops


def dachgeschoss(g, w, s0, s1, A, PL, d=DZ, putz=P, luecken=(), traufe=True):
    ops = [fenster(g, w, c, br, 24.70, 25.88, d, n=1, fl=2, sp=2, re=2, rand=.15, oben=.16, unten=.10, bank=False, tief=.16) for c, br in A]
    felder(g, w, s0, s1, KRANZ_O - .05, TRAUFE, rahmen_ops(ops), d, putz)
    for a, b in PL:
        a, b = max(a, s0), min(b, s1)
        if b - a > .2:
            kasten(g, w, a, b, KRANZ_O, TRAUFE - .40, d, d + .07, HELL, 'flr', **ST)
    if traufe:
        X_ = [s0] + [q for c in luecken for q in (c - 1.0, c + 1.0)] + [s1]
        for a, b in zip(X_[::2], X_[1::2]):
            rinne(g, w, a, b, d + .45, TRAUFE, PL)


def sockelwand(g, w, s0, s1, tief, U_, bogen=()):
    """die beiden Steingeschosse: Läden und Tore unten, Zwischengeschoss oben, Gurt dazwischen, Granit an den Pfeilern"""
    if lmlib.FLACH:
        felder(g, w, s0, s1, -.3, G1 + .1, [], 0, STEIN)
        return
    t = rahmen_ops(tief)
    unten, oben = [q for q in t if q[2] < 5.9], [q for q in t if q[2] > 5.9]
    T = [s0]
    for c, r, k in bogen:
        T += [c - r - .4, c + r + .4]
    T.append(s1)
    for i, (a, b) in enumerate(zip(T[:-1], T[1:])):
        if i % 2:
            bogenwand(g, w, a, b, -.3, 5.9, [bogen[i // 2]], 0, STEIN)
        else:
            felder(g, w, a, b, -.3, 5.9, [q for q in unten if a < q[0] < b], 0, STEIN)
    felder(g, w, s0, s1, 5.9, G1 + .1, oben, 0, STEIN)
    g.sweep(SIMS, [(s0, 0), (s1, 0)], GURT_K(5.98), w=w, **EIS)
    S = [s0] + [q for v in sorted([(q[0], q[1]) for q in unten if q[2] < 1.2] + [(c - r, c + r) for c, r, k in bogen]) for q in v] + [s1]
    for a, b in zip(S[::2], S[1::2]):
        if b - a > .05:
            kasten(g, w, a, b, -.3, U_ + .48, 0, .05, 'AGranit', 'flrt', **ST)


def zwischen(g, w, c, br=1.42):
    q = fenster(g, w, c, br, 6.62, 8.86, 0, fl=2, sp=2, re=4, rand=.15, oben=.16, unten=.14, vor=.03, tief=.30, bank=False)
    return q


def lisenen(g, w, PL):
    for p, q in PL:
        lisene(g, w, p, q, G2 - .76, KRANZ_U, 0, .08, fuss=.78)


def sockelband(g, w, S):
    """Steinband über dem Hauptgurt zwischen den Wandvorlagen"""
    for a, b in S:
        kasten(g, w, a, b, G1 + .44, G2 + .02, 0, .035, SIMS, 'flrt', **ST)


def zeile(g):
    w = W
    tief, putz = [], []
    for c in (1.83, 5.37):                                                           # Fenster der Gaststätte links
        tief.append(fenster(g, w, c, 1.55, U + 1.15, 4.35, 0, fl=2, sp=2, re=4, rand=.18, oben=.24, unten=.18, raum=4))
    L_ = [(11.50, 14.20, 'mode', None, 'MODE'), (15.40, 18.10, 'waren', None, None), (19.20, 21.90, 'mode', None, 'SCHUHE'), (23.05, 25.64, 'waren', 24.34, 'BÜCHER'), (26.95, 29.60, 'waren', None, None),
          (30.90, 33.55, 'mode', None, 'WOHNEN'), (34.84, 37.40, 'waren', 36.1, 'UHREN'), (42.30, 44.95, 'waren', None, None), (45.75, 48.75, 'waren', 47.25, 'REISEN')]
    for i, (a, b, art, t, text) in enumerate(L_):
        tief.append(laden(g, w, a, b, U, 5.38, art, 60 + i, tuer=t, tafel=4.72, text=text))
    B = [(9.28, 1.06, 3.60), (40.0, 1.145, 4.74)]
    for c, r, k in B:
        bogentor(g, w, c, r, U, k, tief=.60)
    for c in [1.83, 5.37, 9.03, 24.4, 40.05] + [q[0] for q in ACHSEN]:
        tief.append(zwischen(g, w, c))
    sockelwand(g, w, 0, LW, tief, U, B)
    for c in (1.83, 5.37):                                                           # hohe Bogenfenster, darüber glatte Steinfelder
        putz.append(bogenfenster(g, w, c, 1.72, 10.52, 13.90, .40, 0, rand=.20, oben=.24, spalten=4, brust=.88, vor=.05, tief=.20))
        if not lmlib.GROB:
            kasten(g, w, c - .86, c + .86, 14.98, 16.42, 0, .045, SIMS, 'flrtb', **ST)
            kasten(g, w, c - .62, c + .62, 15.20, 16.22, .045, .065, SIMS, 'flrtb', **ST)
        for u, q in REIHEN[2:]:
            putz.append(fenster(g, w, c, 1.53, u, q, 0, fl=2, sp=2, re=3, rand=.18, oben=.18, unten=.17, gitter_=True))
    for c, n in ACHSEN:
        putz += reihen(g, w, c, n)
    for i, c in enumerate(ERKER):
        erker(g, w, c, 1.66, .80, REIHEN[:3], 10.02, 19.90, 1.40, 'balkon', 10 + i * 2)
        putz.append(bogenfenster(g, w, c, 1.40, 20.05, 21.95, .30, 0, rand=.20, oben=.22, spalten=4, brust=0, vor=.05, tief=.18))
        putz.append(erkerloch(c, 1.66, 10.06, 19.85))
    a, b = FELD
    m, vor = (a + b) / 2, .45
    mittelfeld(g, w, a, b, vor)
    putz.append((a + .02, b - .02, G1 + .42, KRANZ_U + .04))
    felder(g, w, 0, LW, G1 + .1, KRANZ_U + .05, rahmen_ops(putz), 0, P)
    lisenen(g, w, PIL)
    fr = [(c - .93, c + .93) for c, n in ACHSEN]                                     # Fensterrahmen unterbrechen das Steinband
    S = sorted([(p, q) for p, q in PIL] + fr + [(c - 1.68, c + 1.68) for c in ERKER] + [(a, b)] + [(c - 1.06, c + 1.06) for c in (1.83, 5.37)])
    T = [0] + [q for v in S for q in v] + [LW]
    sockelband(g, w, [(p, q) for p, q in zip(T[::2], T[1::2]) if q - p > .06])
    if not lmlib.GROB:
        for c in (1.83, 5.37):                                                       # unter den Bogenfenstern läuft das Band niedriger durch
            kasten(g, w, c - 1.06, c + 1.06, G1 + .44, 10.49, 0, .035, SIMS, 'f', **ST)
        for p, q, v in [(p, q, .08) for p, q in PIL] + [(a, b, vor)]:                # Untersicht, wo der Gurt mit der Vorlage vorspringt
            liegend(g, w, p, q, 0, v, G1, SIMS, False)
    V = verkroepft(w, 0, LW, sorted(PIL + [(a, b)]), 0, .08)
    if not lmlib.GROB:                                                               # am Mittelfeld springen die Gesimse weiter vor
        V = [(s, vor if (abs(s - a) < 1e-6 or abs(s - b) < 1e-6) and e > .01 else e) for s, e in V]
        V = [q for i, q in enumerate(V) if i == 0 or abs(q[0] - V[i - 1][0]) + abs(q[1] - V[i - 1][1]) > 1e-6]
    g.sweep(SIMS, V, GURT_G, w=w, caps=True, smooth=False, **EIS)
    g.sweep(SIMS, V, KRANZ_G, w=w, caps=True, smooth=False, **EIS)
    liegend(g, w, 0, LW, DZ, .1, KRANZ_O, 'GKies')
    PO = [(p - .02, q + .02) for p, q in PIL] + [(LW - .3, LW)]
    balustrade(g, w, 0, m - 1.95, [(p, q) for p, q in PO if q < m - 1.7], KRANZ_O, BRUEST, .22)
    balustrade(g, w, m + 1.95, LW, [(p, q) for p, q in PO if p > m + 1.7], KRANZ_O, BRUEST, .22)
    if not lmlib.GROB:
        balustrade(g, w, m - 1.95, m + 1.95, [(m - 1.95, m - 1.7), (m + 1.7, m + 1.95)], KRANZ_O, BRUEST, -.05)
    PD = [(.0, .55), (3.02, 4.15), (7.0, 7.95), (10.1, 11.05), (14.17, 15.29), (18.10, 19.21), (22.0, 22.95), (25.85, 26.8), (29.86, 30.82), (33.75, 34.76), (38.0, 38.95), (41.1, 42.05), (45.45, 46.44)]
    dachgeschoss(g, w, 0, LW, [(c, 1.25) for c in [1.83, 5.37] + HAUS + [q[0] for q in ACHSEN]], PD, luecken=HAUS)
    fallrohr(g, w, .75, .9, 23.3, .17)
    for s in (15.42, 27.0, 46.6):
        fallrohr(g, w, s, KRANZ_O, TRAUFE - .1, DZ + .30)


def mittelfeld(g, w, a, b, vor):
    """steinernes Feld in der Mitte: dreiteilige Fenster, Relieffelder darunter, Gurte, Segmentgiebel auf dem Kranzgesims"""
    m = (a + b) / 2
    H3 = [(m - 1.10, m + 1.10, u, q) for u, q in REIHEN]
    felder(g, w, a, b, G1 + .4, KRANZ_U + .1, [] if lmlib.FLACH else H3, vor, STEIN)
    wangen(g, w, a, b, G1 + .4, KRANZ_U + .1, 0, vor, STEIN, 'lr', **ST)
    for i, h in enumerate(H3):
        if lmlib.FLACH:
            g.scheibe_raum(w, *h, vor + .03, 3)
            continue
        z = vor + .02 if lmlib.GROB else vor - .24
        if not lmlib.GROB:
            leibung(g, w, *h, vor - .26, vor, SIMS, 'lrtb', **ST)
            for q in (-1, 1):
                kasten(g, w, *sorted((m + q * .62, m + q * .84)), h[2], h[3], z, vor - .03, SIMS, 'flr', **ST)
            kasten(g, w, h[0] - .06, h[1] + .06, h[2] - .10, h[2], vor, vor + .07, SIMS, 'flrtb', **ST)
        sprossen(g, w, m - .62, m + .62, h[2], h[3], z, 2, 2, 3, 3)
        for q in (-1, 1):
            sprossen(g, w, *sorted((m + q * .84, m + q * 1.10)), h[2], h[3], z, 1, 1, 3, 3)
        rankenfeld(g, w, m - 1.10, m + 1.10, h[2] - .64, h[2] - .12, vor, 30 + i)
    for u, o in REIHEN[1:]:
        y = u - 1.02
        g.sweep(SIMS, [(a, 0), (a, vor), (b, vor), (b, 0)], [(0, y - .06), (.04, y - .04), (.07, y + .06), (.17, y + .12), (.22, y + .22), (.24, y + .30), (0, y + .36)], w=w, smooth=False, **EIS)
    # Segmentgiebel über dem Kranzgesims
    st, h = .55, 1.95
    XX = np.linspace(-h, h, 5 if lmlib.GROB else 13)
    r = (h * h + st * st) / (2 * st)
    Y = KRANZ_O + .10 + st - r + np.sqrt(np.maximum(0, r * r - XX * XX))
    g.between(w, m + XX, np.full(len(XX), KRANZ_O - .02), Y, vor - .02, SIMS, **ST)
    g.between(rueck(w, m - h, m + h, vor - .45), h + XX, np.full(len(XX), KRANZ_O - .02), Y, 0, SIMS, **ST)
    if not lmlib.GROB:
        g.sweep(SIMS, [(m + x, y) for x, y in zip(XX, Y)], [(.14, vor - .5), (.14, vor + .40), (.09, vor + .44), (.02, vor + .40), (-.04, vor + .22), (-.10, vor + .16), (-.14, vor + .04), (-.14, vor - .02)], w=w, plane='v', caps=True, **EIS)
    else:
        g.between(w, m + XX, Y - .10, Y + .14, vor + .30, SIMS, **ST)


def ecktrakt(g):
    """Ecktrakt: seitliche Putzachsen, steinernes Mittelfeld mit 16 schmalen Fenstern, Segmentgiebel vor dem Walmdach"""
    w = E
    ops, tief = [], []
    tief.append(laden(g, w, 1.44, 4.15, UE, 5.30, 'waren', 81, tuer=2.8, tafel=4.55))
    for i, (a, b) in enumerate(((5.35, 7.35), (7.95, 9.95), (10.55, 12.55), (13.25, 15.35))):
        tief.append(laden(g, w, a, b, UE, 5.30, 'cafe', 82 + i, tuer=8.95 if i == 1 else None, tafel=4.70 if i in (0, 2) else None, text='RESTAURANT' if i == 1 else None))
    for a, b in ((5.87, 6.72), (7.46, 10.0), (10.73, 11.57)):                        # niedrige Öffnungen des Zwischengeschosses, rahmenlos verglast
        q = (a, b, 7.40, 8.76)
        tief.append(q)
        if lmlib.FLACH:
            g.scheibe_raum(w, *q, .03, 0)
            continue
        if not lmlib.GROB:
            leibung(g, w, *q, -.32, 0, STEIN, 'lrtb', **ST)
            for s in np.linspace(a, b, 3 if b - a > 1 else 2):
                kasten(g, w, s - .03, s + .03, 7.40, 8.76, -.32, -.24, 'GRahmenS', 'flr')
            for y in (7.43, 8.73):
                kasten(g, w, a, b, y - .03, y + .03, -.32, -.24, 'GRahmenS', 'ftb')
        g.scheibe_raum(w, *q, .02 if lmlib.GROB else -.30, 0)
    if not lmlib.GROB:
        for a, b in ((1.75, 4.15), (13.55, 15.65)):                                  # blinde Felder
            kasten(g, w, a, b, 7.10, 8.95, 0, .035, SIMS, 'flrtb', **ST)
    sockelwand(g, w, 0, LE, tief, UE)
    for c in (2.97, 14.72):
        ops.append(fenster(g, w, c, 1.40, 10.04, 12.62, 0, fl=2, sp=2, re=4, rand=.20, oben=.24, unten=.10, bank=False, kampf=11.98))
        if not lmlib.GROB:
            brustgitter(g, w, c - .70, c + .70, 10.10, 10.96, .03)
            g.sweep(SIMS, [(c - 1.12, 0), (c + 1.12, 0)], [(0, 12.92), (.06, 12.94), (.10, 13.04), (.26, 13.10), (.30, 13.22), (0, 13.32)], w=w, caps=True, **EIS)
            kasten(g, w, c - .80, c + .80, 13.30, 13.80, 0, .05, SIMS, 'flrtb', **ST)
        ops += reihen(g, w, c, 1, erst=False)
        welle(g, w, c, 1.52, REIHEN[1][1] + .56, 0, .22, .20, unten=REIHEN[1][1] + .16)
    a, b, vor = 4.82, 13.10, .22
    C4 = (6.42, 8.04, 9.65, 11.30)
    F4 = [(c - .47, c + .47, u, q) for c in C4 for u, q in REIHEN]
    # Randstreifen mit Fugen, glattes Feld dazwischen
    felder(g, w, a, a + 1.05, G1 + .4, KRANZ_U + .1, [], vor, 'OQuader')
    felder(g, w, b - 1.05, b, G1 + .4, KRANZ_U + .1, [], vor, 'OQuader')
    felder(g, w, a + 1.05, b - 1.05, G1 + .4, KRANZ_U + .1, [] if lmlib.FLACH else F4, vor, STEIN)
    wangen(g, w, a, b, G1 + .4, KRANZ_U + .1, 0, vor, STEIN, 'lr', **ST)
    for h in F4:
        if lmlib.FLACH:
            g.scheibe_raum(w, *h, vor + .03, 3)
            continue
        c = (h[0] + h[1]) / 2
        z = vor + .02 if lmlib.GROB else vor - .20
        sprossen(g, w, *h, z, 2, 1, 3, 3, kampf=h[2] + (h[3] - h[2]) * .65)
        if h[3] < 21:
            rankenfeld(g, w, c - .56, c + .56, h[3] + .30, h[3] + 1.02, vor, int(h[0] * 5 + h[2] * 3))
        if lmlib.GROB:
            continue
        leibung(g, w, *h, vor - .21, vor, SIMS, 'lrtb', **ST)
        kasten(g, w, h[0] - .09, h[1] + .09, h[3], h[3] + .09, vor, vor + .035, SIMS, 'flrtb', **ST)
        for p, q in ((h[0] - .09, h[0]), (h[1], h[1] + .09)):
            kasten(g, w, p, q, h[2], h[3], vor, vor + .035, SIMS, 'flr', **ST)
        kasten(g, w, h[0] - .13, h[1] + .13, h[2] - .10, h[2], vor, vor + .10, SIMS, 'flrtb', **ST)
        if h[2] < 11:                                                                # geriefelte Brüstungen über dem Hauptgurt
            for i in range(9):
                s = c - .50 + 1.0 * (i + .5) / 9
                kasten(g, w, s - .035, s + .035, 9.98, 10.50, vor, vor + .035, SIMS, 'flrt', **ST)
    ops.append((a + .02, b - .02, G1 + .42, KRANZ_U + .04))
    felder(g, w, 0, LE, G1 + .1, KRANZ_U + .05, rahmen_ops(ops), 0, P)
    PL = [(0, 1.15), (LE - .62, LE)]
    lisenen(g, w, PL + [(a - .36, a), (b, b + .36)])
    sockelband(g, w, [(1.15, 1.96), (3.98, a - .36), (b + .36, 13.71), (15.73, LE - .62)])
    if not lmlib.GROB:
        for p, q, v in [(p, q, .08) for p, q in PL] + [(a - .1, b + .1, vor + .06)]:
            liegend(g, w, p, q, 0, v, G1, SIMS, False)
    v = Wand([ZS, EN])                                                               # Stirnseite des Vorsprungs zur Zeile
    if v.L > .2:
        g.rect(v, 0, v.L, -.3, KRANZ_O, 0, STEIN, **ST)
    # Südseite: im Muster der Zeile angenommen
    AX = [(3.0, 1), (7.0, 2), (11.1, 2), (15.1, 1)]
    PX = [(0, .62), (4.55, 5.35), (8.65, 9.45), (12.7, 13.5), (LX - .8, LX)]
    ts, os_ = [], []
    for i, (c, n) in enumerate(AX):
        if i < 3:
            ts.append(laden(g, X, c - 1.3, c + 1.3, UE, 5.30, 'cafe', 90 + i, tuer=c if i == 1 else None, tafel=4.70))
        else:
            ts.append(fenster(g, X, c, 1.46, 2.2, 4.5, 0, fl=2, sp=2, re=4, rand=.17, oben=.18, unten=.14, bank=False, raum=4))
        ts.append(zwischen(g, X, c))
        os_ += reihen(g, X, c, n)
    sockelwand(g, X, 0, LX, ts, UE)
    felder(g, X, 0, LX, G1 + .1, KRANZ_U + .05, rahmen_ops(os_), 0, P)
    lisenen(g, X, PX)
    T = [q for v_ in sorted(PX + [(c - .93, c + .93) for c, n in AX]) for q in v_]
    sockelband(g, X, [(p, q) for p, q in zip(T[1::2], T[2::2]) if q - p > .06])
    q = Wand([O.xz(0), O.xz(O.L)])                                                   # Ostseite über dem niedrigen Nachbarhaus
    oo = [t for c in (3.2, 7.4) for t in reihen(g, q, c, 1, erst=False, ab=2)]
    felder(g, q, 0, q.L, -.3, KRANZ_U + .05, rahmen_ops(oo), 0, 'OPutzOcker')
    ZW = lambda wand, S: [wand.xz(*t) for t in S]                                    # Gesimse um den ganzen Trakt
    vv = 0 if lmlib.GROB else .08
    R = [v.xz(0)] + [E.xz(-vv, vv)] + ZW(E, verkroepft(E, 0, LE, [(0, 1.15), (a - .1, b + .1), (LE - .62, LE)], 0, .08)[1:-1]) + [X.xz(-vv, vv)] + ZW(X, verkroepft(X, 0, LX, PX, 0, .08)[1:-1]) + [q.xz(-vv, vv), q.xz(q.L)]
    vb = R if lmlib.GROB else [tuple(np.array(p_) + (E.n[0] * (vor - .02) if a - .2 < E.t[0] @ (np.array(p_) - np.array(E.xz(0))) < b + .2 and E.n[0] @ (np.array(p_) - np.array(E.xz(0))) > .05 else 0)) for p_ in R]
    g.sweep(SIMS, vb, GURT_G, smooth=False, **EIS)
    g.sweep(SIMS, vb, KRANZ_G, smooth=False, **EIS)
    for w_, l in ((E, LE), (X, LX)):
        liegend(g, w_, 0, l, DZ - .1, .1, KRANZ_O, 'GKies')
    giebelfeld(g)
    balustrade(g, E, 0, LE, [(0, .9), (4.3, 5.1), (8.55, 9.35), (12.8, 13.6), (LE - .9, LE)], KRANZ_O, BRUEST, .22)
    balustrade(g, X, 0, LX, PX, KRANZ_O, BRUEST, .22)
    balustrade(g, q, 0, q.L, [(0, .6), (q.L - .5, q.L)], KRANZ_O, BRUEST, .10)
    dachgeschoss(g, X, -DZ, LX + DZ * .3, [(3.4, 1.25), (7.0, 1.25), (11.1, 1.25), (15.1, 1.25)], [(-DZ, 2.3), (4.55, 5.35), (8.65, 9.45), (12.7, 13.5)])
    dachgeschoss(g, q, 0, q.L, [(3.2, 1.1), (7.4, 1.1)], [], d=DZ * .3, putz='OPutzOcker')


GC, GB, GY, GS_ = 9.05, 4.30, 26.80, 2.05                                            # Segmentgiebel: Mitte, halbe Breite, Fuß, Stich


def giebelfeld(g):
    """Dachgeschoss des Ecktrakts mit Segmentgiebel zwischen den Traufenstücken"""
    w, d, c, hb, y0, st = E, DZ, GC, GB, GY, GS_
    v = d + .06
    ops = [fenster(g, w, s, 1.2, 24.70, 25.88, d, fl=2, sp=2, re=2, rand=.15, oben=.16, unten=.10, bank=False, tief=.16) for s in (3.35, 14.15)]
    mitte = []
    n = (w.n[0][0], 0, w.n[0][1])
    for s in (7.67, 10.1):
        mitte.append(fenster(g, w, s, 1.2, 24.70, 25.88, v, fl=2, sp=2, re=2, rand=.17, oben=.18, unten=.10, bank=False, tief=.16))
        if not lmlib.GROB:                                                           # gesprengte Dreiecksgiebel
            g.sweep(SIMS, [(s - .98, v), (s + .98, v)], [(0, 26.10), (.05, 26.12), (.20, 26.20), (.24, 26.30), (0, 26.34)], w=w, caps=True, **ST)
            g.poly(SIMS, [f3(w, a, v + .05, b) for a, b in [(s - .90, 26.32), (s + .90, 26.32), (s + .26, 26.66), (s - .26, 26.66)]], n=n, **ST)
            for q in (-1, 1):
                K = [(s + q * 1.0, 26.32), (s + q * .24, 26.80)]
                g.sweep(SIMS, K if q < 0 else K[::-1], [(.10, v - .02), (.10, v + .27), (.03, v + .27), (-.04, v + .12), (-.04, v - .02)], w=w, plane='v', caps=True, smooth=False, **ST)
    XX = np.linspace(-hb, hb, 7 if lmlib.GROB else 25)
    r = (hb * hb + st * st) / (2 * st)
    Y = y0 + st - r + np.sqrt(np.maximum(0, r * r - XX * XX))
    felder(g, w, 0, c - hb, KRANZ_O - .05, TRAUFE, rahmen_ops(ops[:1]), d, P)
    felder(g, w, c + hb, LE + DZ, KRANZ_O - .05, TRAUFE, rahmen_ops(ops[1:]), d, P)
    felder(g, w, c - hb, c + hb, KRANZ_O - .05, y0, rahmen_ops(mitte), v, P)
    wangen(g, w, c - hb, c + hb, KRANZ_O, y0, d, v, P, 'lr', **ST)
    g.between(w, c + XX, np.full(len(XX), y0 - .001), Y, v, P, **ST)
    PL = [(0, 1.9), (c - hb - .75, c - hb + .02), (c + hb - .02, c + hb + .55), (LE - 1.95, LE + DZ)]
    for a, b in PL:
        kasten(g, w, a, b, KRANZ_O, TRAUFE - .40, d, d + .07, HELL, 'flr', **ST)
    rinne(g, w, 0, c - hb + .05, d + .45, TRAUFE, PL)
    rinne(g, w, c + hb - .05, LE + DZ + .45, d + .45, TRAUFE, PL)
    s = Wand([W.xz(LW, DZ), E.xz(0, DZ)])                                            # Rücksprung zur Zeile
    if s.L > .05:
        g.rect(s, 0, s.L, KRANZ_O, TRAUFE + .6, 0, P, **ST)
    if lmlib.GROB:
        g.between(w, c + XX, Y - .10, Y + .24, d + .40, SIMS, **ST)
        g.sweep('ABlei', [(c + a, b + .24) for a, b in zip(XX, Y)], [(0, d - 3.0), (0, d + .40)], w=w, plane='v', **N0)
        return
    g.sweep(SIMS, [(c + a, b) for a, b in zip(XX, Y)], [(.28, d - .6), (.28, d + .50), (.20, d + .56), (.10, d + .54), (.04, d + .36), (-.06, d + .28), (-.12, d + .16), (-.12, v)], w=w, plane='v', caps=True, **EIS)
    # Dach hinter dem Giebel: flache Tonne bis in die Walmfläche
    g.sweep('OZiegel', [(c + a * 1.02, b + .27) for a, b in zip(XX, Y)], [(0, -4.7), (0, d - .5)], w=w, plane='v', age=.4, ash=0)


def daecher(g):
    w, z = W, 'OZiegel'
    df, dh = D.df, -13.80                                                      # First, Traufe zum Hof
    a0, a1 = -.6, LW + 5.4
    k = dict(age=.4, ash=0)
    K = [(c, 1.0, DZ + .04) for c in HAUS]
    # Der First liegt etwas über der Hofseite des Kopfdachs und läuft als Sattel bis in dessen erhöhten Mittelteil; die Traufe zum Hof endet am Kopfbau
    n0, dn = -11.5, -11.75
    yn = TRAUFE + (FIRST - TRAUFE) * (dn - dh) / (df - dh)
    dachhaut(g, w, a0, a1, D, K, z, o0=n0)
    g.dach(z, [f3(w, a1, dh, TRAUFE), f3(w, a0, dh, TRAUFE), f3(w, -2.0, dn, yn), f3(w, n0, dn, yn), f3(w, n0, df, FIRST), f3(w, a1, df, FIRST)], **k)
    if not lmlib.GROB:
        g.tube('OFirst', [f3(w, n0, df, FIRST + .03), f3(w, a1, df, FIRST + .03)], .12, 6, **N0)
    for c in HAUS:
        zwerchhaus(g, w, c, D, P)
    for c in (3.6, 15.4, 18.1, 31.0, 33.65, 46.6):
        gaube(g, w, c, D)
    for s in (13.0, 24.0, 36.0, 47.0):
        luefter(g, w, s, D, .9)
    e, y = E, 34.0                                                                   # Walmdach des Ecktrakts
    dt = DZ + .45
    q0, q1, b = 0.0, LE + DZ + .45, -LX - .02
    m0, m1, dm = 6.4, 10.9, -8.9
    DE = Dach(TRAUFE, y, dt, dm)
    Q = [f3(e, q0, dt, TRAUFE), f3(e, q1, dt, TRAUFE), f3(e, q1, b, TRAUFE), f3(e, q0, b, TRAUFE)]
    R, S_ = f3(e, m0, dm, y), f3(e, m1, dm, y)
    dachhaut(g, e, q0, q1, DE, [(GC, GB, DZ + .06)], z, m0, m1)
    for p in ([Q[2], Q[3], R, S_], [Q[1], Q[2], S_], [Q[3], Q[0], R]):
        g.dach(z, p, **k)
    if not lmlib.GROB:
        for p in ([Q[0], R], [Q[1], S_], [Q[2], S_], [R, S_], [Q[3], R]):
            g.tube('OFirst', [tuple(np.array(v) + np.array([0, .03, 0])) for v in p], .12, 6, **N0)
        luefter(g, E, 8.6, DE, .7)
    DX = Dach(TRAUFE, y, DZ + .45, -8.6)
    for c in (6.2, 11.4):
        gaube(g, X, c, DX)


def hof(g):
    """Hofseite: helle Treppenhausbahnen, im Norden ein vorspringender Eckbau mit begrüntem Dach"""
    w = H
    A = {4.0: 1, 8.0: 2, 19.5: 2, 23.5: 1, 27.5: 1, 31.5: 2, 43.5: 2, 47.5: 2}
    hoffront(g, w, 0, w.L - .1, A, treppen=(14.2, 37.7), D=DH, zwerch='OZiegel', frei=0)
    v = Wand([w.xz(w.L - 8.0, 3.1), w.xz(w.L - .2, 3.1)])                            # Eckbau zur Wilsdruffer Straße
    y = 17.6
    ops = [fenster(g, v, s, 1.2, u, o, 0, fl=2, sp=1, re=3, rand=.14, bank=True) for s in (2.0, 5.6) for u, o in ((6.6, 8.6), (13.2, 15.2))]
    felder(g, v, 0, v.L, -.3, y, rahmen_ops(ops), 0, 'OPutzOcker')
    for q in (Wand([w.xz(w.L - 8.0, 0), w.xz(w.L - 8.0, 3.1)]), Wand([w.xz(w.L - .2, 3.1), w.xz(w.L - .2, 0)])):
        g.rect(q, 0, q.L, -.3, y, 0, 'OPutzOcker', **ST)
    liegend(g, w, w.L - 8.0, w.L - .2, 0, 3.1, y - .35, 'GLaub')
    g.sweep(SIMS, [w.xz(w.L - 8.0, 0), w.xz(w.L - 8.0, 3.1), w.xz(w.L - .2, 3.1), w.xz(w.L - .2, 0)], [(0, y - .16), (.10, y - .12), (.12, y), (-.28, y + .02), (-.28, y - .35)], **EIS)


def bau():
    g = Geo()
    LAMPEN.clear()
    zeile(g)
    ecktrakt(g)
    daecher(g)
    hof(g)
    for s in (3.6, 14.7, 27.0, 34.3, 46.0) if not lmlib.GROB else ():
        strahlerkasten(g, W, s, G1 + .47, .24)
    # Schwellen und Platten vor den Läden
    g.sweep('AGranit', [W.xz(0), W.xz(LW)], [(.45, U - .7), (.45, U), (0, U)], caps=True, smooth=False, **ST)
    g.sweep('AGranit', [E.xz(0), E.xz(LE), X.xz(13.4)], [(.45, UE - .7), (.45, UE), (0, UE)], caps=True, smooth=False, **ST)
    for w, l, u in ((W, LW, U), (E, LE, UE), (X, 13.4, UE)):
        liegend(g, w, 0, l, -.7, .02, u - .002, 'AGranit')
        kolrampe(g, w, 0, l, .9, u - .12, .45, u)
        kolrampe(g, w, 0, l, .45, u, -.5, u)
    g.kol([W.xz(0), W.xz(LW), E.xz(0), E.xz(LE), X.xz(LX), O.xz(O.L), H.xz(H.L)], -.6, 26.8)
    g.kol([H.xz(H.L - 8.0), H.xz(H.L - .2), H.xz(H.L - .2, 3.1), H.xz(H.L - 8.0, 3.1)], -.6, 17.3)
    return an_ort(g, MITTE)


def strahler():
    return lampen_ort(LAMPEN, MITTE)
