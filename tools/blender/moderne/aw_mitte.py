"""Westseite des Altmarkts, mittleres und südliches Haus: von der Fuge am breiten Pfeiler über das Hauptportal bis zum Café Prag.

Hauptportal, Mittelerker, Segmentgiebel und Dachtürmchen liegen auf einer Achse (s = 52,85). Maße aus den ausgerichteten Fotos, Türmchen
nach einem Teleobjektivfoto. Angenommen: Durchgang zur Webergasse in Länge und Wandaufteilung, Läden, Hofseite.
"""
from awlib import *

MITTE = (454.0, 168.0)
INFO = info('aw_mitte.glb', MITTE, ao_weite=3.0, teilhoehe=9.0, notes='Hauptportal, Mittelerker, Giebel und Türmchen nach ausgerichteten Fotos und Laserdaten; Durchgang, Läden und Hofseite angenommen')
S1 = 62.30
Z = Zug(0.0, S1)
CP, CE = 52.85, 52.70                                                                # Portalachse, Erkerachse
P0, P1 = 48.00, 57.70                                                                # Portalwand
DV, DS, DB = .30, 1.10, 1.60                                                         # Portalwand, Säulenachse, Vorderkante des Gebälks
RP, KP = 2.45, 5.75                                                                  # Bogenradius und Kämpfer des Hauptportals
DG = 8.55                                                                            # Decke des Durchgangs
WG = 2.95                                                                            # halbe Breite des Durchgangs
P3 = (WB, 19.20, 24.55, .90, TP)
C3 = 21.88
A1 = [2.40, 6.10, 9.80, 13.50, 17.20]
A2 = [26.66, 30.42, 34.18, 37.94, 41.70]
REIHEN = [(0.0, 19.20, A1), (24.55, 43.20, A2), (44.70, P0, [46.40]), (P1, 61.40, [59.80])]
LAEDEN = [
    [('cafe', None, 0), ('cafe', 'CAFÉ' if 'É' in ABC else 'KAFFEE', 1), ('cafe', None, 0), ('waren', 'SCHMUCK', 0), ('waren', None, 1)],
    [('cafe', 'EIS', 1), ('cafe', None, 0), ('waren', 'PARFÜM', 1), ('waren', None, 0), ('mode', 'WÄSCHE', 0)],
    [('mode', None, 1)],
    [('waren', 'TASCHEN', 0)],
]


def mitten(A):
    return [(a + b) / 2 for a, b in zip(A[:-1], A[1:])]


def hauptportal(g):
    w = WB
    # Portalwand mit dem großen Bogen
    if lmlib.FLACH:
        g.rect(w, P0, CP - RP, -.4, 8.82, DV, 'ASandstein', **ST)
        g.rect(w, CP + RP, P1, -.4, 8.82, DV, 'ASandstein', **ST)
        X = CP + RP * np.array([-1, -.7, 0, .7, 1])
        g.between(w, X, KP + RP * np.sqrt(np.maximum(0, 1 - ((X - CP) / RP) ** 2)), np.full(5, 8.82), DV, 'ASandstein', **ST)
        g.rect(w, CP - RP, CP + RP, U, 8.2, -.6, 'ADunkel', **N0)
    else:
        bogenwand(g, w, P0, P1, -.6, 8.82, [(CP, RP, KP)], DV)
        bogenrand(g, w, CP, RP, KP, TW, DV, .54, .07, 'ASims')
        pfeilerseiten(g, w, CP, RP, -.6, KP, TW, DV, 'ASandstein', .22, .08)
        v = Wand([w.xz(P1, TW), w.xz(P0, TW)])
        bogenwand(g, v, 0, v.L, -.6, DG, [(P1 - CP, RP, KP)], 0)
    g.rect(w, P0, P1, 8.82, GO + .1, DV, 'ASandstein', **ST)
    wangen(g, w, P0, P1, -.6, GO + .1, 0, DV, 'ASandstein', 'lr', **ST)
    # freistehende Säulen: unten glatt, oben ein kannelierter Trommelteil
    for s in (49.40, 56.50):
        c = w.xz(s, DS)
        if lmlib.GROB:
            g.lathe('ASandstein', c, [(.56, U - .3), (.50, 8.5)], 5 if lmlib.FLACH else 10, **ST)
        else:
            g.lathe('ASandstein', c, [(.60, U + .22), (.60, U + .30), (.565, U + .36), (.555, 2.6), (.545, 5.0), (.53, 6.78), (.47, 6.80)], 32, **ST)
            n = 18                                                                    # Kanneluren als gewellter Mantel
            a = np.linspace(0, 2 * math.pi, n * 6 + 1)
            r = .490 - .036 * np.maximum(0, np.cos(a * n)) ** .6
            Y = np.array([6.78, 7.6, 8.34])
            V = np.stack([np.stack([c[0] + r * np.cos(a), np.full_like(a, y), c[1] + r * np.sin(a)], -1) for y in Y], 1)
            dr = np.gradient(r, a)
            N = np.stack([r * np.cos(a) + dr * np.sin(a), 0 * a, r * np.sin(a) - dr * np.cos(a)], -1)
            N = np.repeat((N / np.linalg.norm(N, axis=-1, keepdims=True))[:, None], 3, 1)
            uv = np.stack(np.meshgrid(a * .48, Y, indexing='ij'), -1)
            g.grid('ASims', V[::-1], N[::-1], uv[::-1], **ST)
            g.lathe('ASims', c, [(.45, 8.32), (.50, 8.33), (.50, 8.38), (.54, 8.42), (.60, 8.44)], 32, **ST)
        rueck = Wand([w.xz(s + 1, DS), w.xz(s - 1, DS)])
        for q, m in ((w, s), (rueck, 1.0)):
            d0 = DS if q is w else 0
            for h, u, o, mat in ((.72, 8.42, 8.52, 'ASims'), (.62, 8.52, 8.82, 'ASandstein')) + (() if lmlib.GROB else ((.68, -.6, U + .22, 'AGranit'),)):
                kasten(g, q, m - h, m + h, u, o, d0, d0 + min(h, DB - DS + .06 if q is w else h), mat, 'flrtb', **ST)
        # Wandvorlage hinter der Säule
        kasten(g, w, s - .56, s + .56, -.6, 8.82, DV, DV + .10, 'ASandstein', 'flr', **ST)
    # Gebälk mit Untersicht
    a, b = 48.72, 57.18
    P = [(a, 0), (a, DB), (b, DB), (b, 0)]
    g.sweep('ASandstein', P, [(0, 8.80), (0, 9.04), (.05, 9.06), (.07, 9.12), (.02, 9.15), (.02, GO + .02)], w=w, smooth=False, **ST)
    g.poly('ASims', [f3(w, a, 0, 8.80), f3(w, b, 0, 8.80), f3(w, b, DB, 8.80), f3(w, a, DB, 8.80)], n=(0, -1, 0), **ST)
    if not lmlib.GROB:                                                               # Kassetten der Untersicht
        for i in range(5):
            m = 50.45 + (55.45 - 50.45) * i / 4
            kasten(g, w, m - .47, m + .47, 8.74, 8.80, DV + .22, DB - .20, 'ASims', 'flrb', **ST)
    # Balkon mit gefelderter Brüstung
    y0, y1, a, b = TERR - .02, 11.66, 47.86, 58.04
    D1 = DB + .10
    for w2, L in ((w, (a, b)), (Wand([w.xz(a, -.30), w.xz(a, D1)]), None), (Wand([w.xz(b, D1), w.xz(b, -.30)]), None)):
        s0, s1 = L if L else (0, w2.L)
        d = D1 if L else 0
        n = max(1, int(round((s1 - s0) / 1.02)))
        t = (s1 - s0) / n
        F = [(s0 + t * i + .13, s0 + t * (i + 1) - .13, y0 + .30, y1 - .20) for i in range(n)]
        felder(g, w2, s0, s1, y0, y1, [] if lmlib.GROB else F, d, 'ASimsDunkel')
        if not lmlib.GROB:
            for f in F:
                leibung(g, w2, *f, d - .06, d, 'ASimsDunkel', 'lrtb', **ST)
                g.rect(w2, *f, d - .06, 'ASimsDunkel', **ST)
                kasten(g, w2, f[0] + .10, f[1] - .10, f[2] + .10, f[3] - .10, d - .06, d - .02, 'ASimsDunkel', 'flrtb', **ST)
        v = Wand([w2.xz(s1, d - .28), w2.xz(s0, d - .28)])
        g.rect(v, 0, v.L, y0, y1, 0, 'ASimsDunkel', **ST)
    P = [(a, -.30), (a, D1), (b, D1), (b, -.30)]
    g.sweep('ASimsDunkel', P, [(0, y1 - .02), (.04, y1), (.10, y1 + .05), (.10, y1 + .15), (-.05, y1 + .18), (-.33, y1 + .18), (-.33, y1 - .02)], w=w, **EIS)
    for q in (a, b):
        kasten(g, w, q - .02 if q == a else q - .60, q + .60 if q == a else q + .02, y0, y1 + .02, -.58, -.02, 'ASimsDunkel', 'flrt', **ST)
    g.poly('GPlatten', [f3(w, a, 0, TERR + .006), f3(w, b, 0, TERR + .006), f3(w, b, D1, TERR + .006), f3(w, a, D1, TERR + .006)], n=(0, 1, 0), **ST)
    g.poly('ASims', [f3(w, a, 0, TERR - .02), f3(w, b, 0, TERR - .02), f3(w, b, D1, TERR - .02), f3(w, a, D1, TERR - .02)], n=(0, -1, 0), **ST)
    # Schriftzug auf Tragrohren im Bogen, dahinter die Laterne
    if not lmlib.GROB:
        kasten(g, w, CP - RP, CP + RP, KP - .24, KP - .14, -.50, -.42, 'GRahmenS', 'ftb')
        for s in (CP - .82, CP + .82):                                               # Sprossen des Oberlichts
            kasten(g, w, s - .02, s + .02, KP - .2, KP + 2.30, -.48, -.44, 'GRahmenS', 'flr')
        for y in (6.12, 6.34, 7.00, 7.22):
            h = min(RP, math.sqrt(max(.1, RP * RP - max(0, y - KP) ** 2)))
            rohr(g, w, CP - h + .02, CP + h - .02, y, -.28, .022)
    galerie_schrift(g, w, CP, 5.98, .62, -.22)
    c = w.xz(CP, -2.6)
    if not lmlib.GROB:
        g.tube('AEisen', [(c[0], 5.25, c[1]), (c[0], DG, c[1])], .012, 5, **N0)
        g.lathe('AEisen', c, [(.05, 4.28), (.20, 4.34), (.20, 4.38)], 6, **N0)
        g.lathe('GILicht', c, [(.17, 4.38), (.21, 5.02)], 6, **N0)
        g.lathe('AEisen', c, [(.24, 5.02), (.24, 5.06), (.08, 5.22), (.03, 5.28), (0, 5.30)], 6, **N0)
        for i in range(6):
            q = 2 * math.pi * i / 6
            g.tube('AEisen', [(c[0] + .175 * math.cos(q), 4.38, c[1] + .175 * math.sin(q)), (c[0] + .215 * math.cos(q), 5.02, c[1] + .215 * math.sin(q))], .010, 4, **N0)
    LAMPEN.append(((c[0], 4.0, c[1]), 220.0))


def durchgang(g):
    """Durchgang zur Webergasse: Kassettendecke, Schaufenster an den Seiten, hinten ein Bogen im Putz der Hofseite"""
    w = WB
    if lmlib.FLACH:
        return
    a, b, m = CP - WG, CP + WG, 'ASandstein'
    f = lambda s, d, y: f3(w, s, d, y)
    g.poly('GPlatten', [f(a, TW, U), f(b, TW, U), f(b, DR, U), f(a, DR, U)], n=(0, 1, 0), **ST)
    g.poly('APutzHell', [f(a, TW, DG), f(b, TW, DG), f(b, DR + .55, DG), f(a, DR + .55, DG)], n=(0, -1, 0), **ST)
    for s, q in ((a, 1), (b, -1)):
        v = Wand([w.xz(s, DR + .5), w.xz(s, TW)] if q > 0 else [w.xz(s, TW), w.xz(s, DR + .5)])
        x = (lambda d: d - DR - .5) if q > 0 else (lambda d: TW - d)
        gang = sorted((x(TG + .45), x(TW - .45)))                                    # Öffnung zum Bogengang
        F = [sorted((x(-6.0 - 3.6 * i), x(-8.7 - 3.6 * i))) for i in range(3)]
        ops = [(*gang, U, 4.75)] + [(*k, U + .45, 4.35) for k in F]
        felder(g, v, 0, v.L, -.6, DG, ops, 0, m)
        leibung(g, v, *gang, U, 4.75, -.45, 0, m, 'lrt', **ST)
        for i, k in enumerate(F):
            if lmlib.GROB:
                g.scheibe_raum(v, *k, U + .45, 4.35, .02, 4)
                continue
            leibung(g, v, *k, U + .45, 4.35, -.22, 0, 'ASims', 'lrtb', **ST)
            glasfeld(g, v, [k[0], (k[0] + k[1]) / 2, k[1]], [U + .45, 3.4, 4.35], -.18, (), 4, mat='GRahmenS')
        if not lmlib.GROB:
            for p, k in zip([0] + [k[1] for k in sorted([gang] + F)], [k[0] for k in sorted([gang] + F)] + [v.L]):
                if k - p > .1:
                    kasten(g, v, p, k, -.6, U + .82, 0, .05, 'AGranit', 'flrt', **ST)
            g.sweep('ASims', [(0, 0), (v.L, 0)], [(0, 5.0), (.05, 5.02), (.09, 5.10), (.09, 5.18), (0, 5.24)], w=v, **ST)
            g.sweep('APutzHell', [(0, 0), (v.L, 0)], [(0, DG - .45), (.06, DG - .42), (.12, DG - .30), (.12, DG)], w=v, **ST)
    if not lmlib.GROB:                                                               # Balkenrost und runde Leuchten
        for s in (a + (b - a) * i / 5 for i in range(1, 5)):
            kasten(g, w, s - .13, s + .13, DG - .30, DG, DR + .55, TW, 'APutzHell', 'lrb', **ST)
        n = 12
        for i in range(1, n):
            d = TW + (DR + .55 - TW) * i / n
            kasten(g, w, a, b, DG - .28, DG, d - .12, d + .12, 'APutzHell', 'fb', **ST)
            v = Wand([w.xz(b, d - .12), w.xz(a, d - .12)])
            g.rect(v, 0, v.L, DG - .28, DG, 0, 'APutzHell', **ST)
        for i in (1, 4, 7, 10):
            for s in (CP - 1.18, CP + 1.18):
                p = w.xz(s, TW + (DR + .55 - TW) * (i + .5) / n)
                g.lathe('ASimsDunkel', p, [(.10, DG - .55), (.10, DG - .38), (.24, DG - .33), (.24, DG - .30)], 14, **N0)
                g.lathe('GILicht', p, [(0, DG - .56), (.098, DG - .555)], 14, **N0)
                LAMPEN.append(((p[0], DG - 1.0, p[1]), 120.0))
    # Bogen zur Webergasse
    k0, k1 = S1 - (CP + 4.4), S1 - (CP - 4.4)
    v = Wand([w.xz(S1, DR), w.xz(0, DR)])
    c = S1 - CP
    bogenwand(g, v, k0, k1, -.6, 11.0, [(c, RP, KP)], 0, 'APutzGelb')
    bogenrand(g, v, c, RP, KP, -.55, 0, .62, .10, 'ASims')
    leibung(g, v, c - RP, c + RP, -.6, KP, -.55, 0, 'ASims', 'lr', **ST)
    r = Wand([w.xz(CP - 3.4, DR + .55), w.xz(CP + 3.4, DR + .55)])
    bogenwand(g, r, 0, 6.8, -.6, DG, [(3.4, RP, KP)], 0, 'ASandstein')
    for q in (-1, 1):
        s0, s1 = sorted((c + q * RP, c + q * (RP + .85)))
        kasten(g, v, s0, s1, -.6, KP - .24, 0, .14, 'ASims', 'flr', **ST)
        kasten(g, v, s0 - .08, s1 + .08, KP - .24, KP, 0, .24, 'ASims', 'flrtb', **ST)
        if not lmlib.GROB:
            for i in range(8):
                kasten(g, v, s0 + .07 + i * .092, s0 + .13 + i * .092, 1.5, KP - .55, .14, .165, 'ASims', 'flrtb', **ST)
    if lmlib.GROB:
        return
    vor, g.grp = g.grp, 'nah'
    for i in range(11):                                                              # Fächerblätter auf dem Bogen
        if i == 5:
            continue
        t = math.pi * (i + .5) / 11
        o = np.array([c + (RP + .16) * math.cos(t), KP + (RP + .16) * math.sin(t)])
        e, h = np.array([math.cos(t), math.sin(t)]), np.array([-math.sin(t), math.cos(t)])
        for j in range(-3, 4):
            u = e * math.cos(j * .34) + h * math.sin(j * .34)
            L = .36 - .035 * abs(j)
            P = [o + h * j * .025, o + h * j * .05 + u * L * .5, o + h * j * .06 + u * L]
            g.tube('ARelief', [f3(v, q[0], .10, q[1]) for q in P], [.014, .034, .010], 6, **ST)
        for q in (-1, 1):
            P = [o + h * q * .30 + h * .055 * math.cos(x) + e * (.02 + .055 * math.sin(x)) for x in np.linspace(0, 5.4, 10)]
            g.tube('ARelief', [f3(v, y[0], .11, y[1]) for y in P], .016, 5, **ST)
    g.grp = vor
    y0, y1 = KP + RP - .22, KP + RP + 1.10                                           # Schlussstein mit Figur
    X = [(c - .42, y0), (c + .42, y0), (c + .55, y1), (c - .55, y1)]
    g.poly('ASims', [f3(v, q[0], .30, q[1]) for q in X], n=(v.n[0][0], 0, v.n[0][1]), **ST)
    for p, q in ((X[0], X[3]), (X[2], X[1])):
        g.poly('ASims', [f3(v, p[0], -.3, p[1]), f3(v, p[0], .30, p[1]), f3(v, q[0], .30, q[1]), f3(v, q[0], -.3, q[1])], n=tuple(np.array([v.t[0][0], 0, v.t[0][1]]) * (-1 if p is X[0] else 1)), **ST)
    g.poly('ASims', [f3(v, X[0][0], -.5, y0), f3(v, X[1][0], -.5, y0), f3(v, X[1][0], .30, y0), f3(v, X[0][0], .30, y0)], n=(0, -1, 0), **ST)
    g.sweep('ASimsDunkel', [(c - .62, 0), (c + .62, 0)], [(0, y1), (.40, y1 + .02), (.40, y1 + .10), (0, y1 + .16)], w=v, caps=True, **ST)
    F = rellib.Feld(.80, 1.10)
    F.figur(-.06, .04, 1.00, 1, 'haar', 'korb')
    vor, g.grp = g.grp, 'nah'
    F.netz(g, v, c, y0 + .12, .30, zelle=.018)
    g.grp = vor


def giebelaufsatz(g):
    """Segmentgiebel im Dachgeschoss über dem Mittelerker"""
    w, c, d = WB, CE, TA + .64
    hb, y0, yk, stich = 3.62, 23.88, 27.86, 1.72
    H = [(c + q - .52, c + q + .52, 24.55, 26.45) for q in (-1.62, 1.62)]
    felder(g, w, c - hb, c + hb, y0, yk, [] if lmlib.FLACH else H, d, 'APutzGelb')
    for h in H:
        t = steinrahmen(g, w, h[0] - .16, h[1] + .16, 24.42, 26.62, [h], d, vor=.05, tief=.18, kante=False)
        fluegel(g, w, *h, t, 2, (), 3)
    for a, b in ((-hb, -hb + .72), (-.36, .36), (hb - .72, hb)):
        kasten(g, w, c + a, c + b, y0, yk, d, d + .07, 'ASandstein', 'flr', **ST)
    for q in (-1, 1):
        n = np.array(w.t[0]) * q
        s = c + q * hb
        g.poly('ASandstein', [f3(w, s, TA, y0), f3(w, s, d, y0), f3(w, s, d, yk), f3(w, s, dachtiefe(yk), yk), f3(w, s, DT, TRAUFE - .1), f3(w, s, TA, TRAUFE - .1)], n=(n[0], 0, n[1]), **ST)
    P = [(c - hb, dachtiefe(yk)), (c - hb, d + .07), (c + hb, d + .07), (c + hb, dachtiefe(yk))]
    g.sweep('ASims', P, [(0, yk - .24), (.05, yk - .22), (.08, yk - .10), (.26, yk - .02), (.30, yk + .08), (.44, yk + .14), (.44, yk + .22), (-.05, yk + .28)], w=w, **EIS)
    # Bogenfeld
    b, yb = hb + .42, yk + .24
    r = (b * b + stich * stich) / (2 * stich)
    a0 = math.asin(b / r)
    A = np.linspace(-a0, a0, 7 if lmlib.FLACH else 11 if lmlib.GROB else 33)
    ym = yb + stich - r
    X, Y = c + r * np.sin(A), ym + r * np.cos(A)
    g.between(w, X, np.full(len(X), yb - .02), Y, d, 'APutzGelb', **ST)
    pr = [(.04, -4.4), (.04, .50), (-.03, .56), (-.10, .56), (-.14, .46), (-.26, .40), (-.30, .32), (-.42, .26), (-.44, 0)]
    g.sweep('ASims', list(zip(X, Y)), [(p, d + q) for p, q in pr[1:]], w=w, plane='v', caps=True, **EIS)
    g.sweep('ABlei', list(zip(X, Y)), [(.05, dachtiefe(yb + stich) - .3), (.05, d + .52)], w=w, plane='v', **N0)
    for q in (-1, 1):                                                                # Blechstreifen über den Gesimsenden
        s = sorted((c + q * hb, c + q * b))
        g.poly('ABlei', [f3(w, s[0], d, yb + .01), f3(w, s[1], d, yb + .01), f3(w, s[1], dachtiefe(yb), yb + .01), f3(w, s[0], dachtiefe(yb), yb + .01)], n=(0, 1, 0), **N0)


def tuermchen(g):
    """kupferverkleidetes Dachtürmchen: geneigter Sockel mit Schallschlitzen, vier Eckpfeiler mit Gitter, geschweiftes Dach, Kugel und Zier"""
    w, m, d = WB, CP, -11.50
    Q = lambda r: [w.xz(m - r, d + r), w.xz(m + r, d + r), w.xz(m + r, d - r), w.xz(m - r, d - r)]
    k, kd = 'AKupfer', 'AKupferDunkel'
    S = lambda mat, pr, r=0.0, **o: g.sweep(mat, Q(1.0), [(q - 1.0, y) for q, y in pr], closed=True, **{**N0, **o})
    B = [(1.86, 30.2), (1.62, 31.6), (1.52, 32.6), (1.44, 34.25)]                    # leicht geschweifter Sockel
    ab = lambda y: float(np.interp(y, [q[1] for q in B], [q[0] for q in B]))
    S(k, B, smooth=False)
    if not lmlib.GROB:
        for i in range(4):
            W = lambda r: Wand([Q(r)[i], Q(r)[(i + 1) % 4]])
            v = W(1.452)
            for j in range(8):                                                       # Schallschlitze unter dem Gesims
                s = v.L / 2 + (j - 3.5) * .30
                kasten(g, v, s - .09, s + .09, 33.62, 34.12, -.05, .012, kd, 'f')
                for q in (-1, 1):
                    kasten(g, v, *sorted((s + q * .09, s + q * .13)), 33.60, 34.14, -.05, .05, k, 'flrtb')
            z = random.Random(i)
            for j in range(1, 6):                                                    # Stehfalze, dazwischen versetzte Querfalze
                g.tube(k, [(*(lambda p: (p[0], y, p[1]))(W(ab(y) + .004).xz(2 * (ab(y) + .004) * j / 6, 0)),) for y in (30.2, 31.6, 32.6, 33.55)], .014, 4, **N0)
            for j in range(6):
                y = z.uniform(31.4, 33.2)
                u = W(ab(y))
                kasten(g, u, u.L * j / 6, u.L * (j + 1) / 6, y - .010, y + .010, -.02, .018, k, 'ftb')
    S(kd, [(1.44, 34.20), (1.52, 34.26), (1.56, 34.34), (1.78, 34.50), (1.81, 34.56), (1.81, 34.62), (1.1, 34.72)])
    g.poly(kd, [(q[0], 34.71, q[1]) for q in Q(1.15)], n=(0, 1, 0), **N0)
    E, h = 1.20, .20
    for x, z in ((-E, -E), (E, -E), (E, E), (-E, E)):
        R = [w.xz(m + x + a, d + z + b) for a, b in ((-h, h), (h, h), (h, -h), (-h, -h))]
        T = lambda mat, pr: g.sweep(mat, R, pr, closed=True, **N0)
        if lmlib.GROB:
            for i in range(4):                                                       # als Flächen, das Profil fiele in der Weitstufe weg
                v = Wand([R[i], R[(i + 1) % 4]])
                g.rect(v, 0, v.L, 34.6, 38.6, 0, k, **N0)
            continue
        T(k, [(.04, 34.6), (.04, 35.50), (.07, 35.53), (.07, 35.60), (0, 35.64), (0, 38.02), (.04, 38.05), (.04, 38.12), (0, 38.16), (0, 38.34), (.05, 38.40), (.05, 38.52)])
        for i in range(4):                                                           # aufgelegte Lisene auf jeder Pfeilerseite
            v = Wand([R[i], R[(i + 1) % 4]])
            kasten(g, v, .11, 2 * h - .11, 35.66, 38.02, 0, .025, k, 'flr')
    if not lmlib.FLACH:                                                              # Sturzbalken mit flachem Bogen, Gitter
        for i in range(4):
            c0, c1 = Q(E)[i], Q(E)[(i + 1) % 4]
            for p, q in ((c0, c1), (c1, c0)):
                v = Wand([p, q])
                X = np.linspace(h, v.L - h, 3 if lmlib.GROB else 9)
                g.between(v, X, 38.10 + .26 * (1 - ((X - v.L / 2) / (v.L / 2 - h)) ** 2), np.full(len(X), 38.6), .14, k, **N0)
            if lmlib.GROB:
                continue
            v = Wand([c0, c1])
            for y in (34.95, 35.62):
                kasten(g, v, h, v.L - h, y - .014, y + .014, -.014, .014, 'AEisen', 'ftb')
            for j in range(1, 14):
                p = v.xz(h + (v.L - 2 * h) * j / 14, 0)
                g.tube('AEisen', [(p[0], 34.72, p[1]), (p[0], 35.62, p[1])], .008, 4, **N0)
            g.tube('AEisen', [f3(v, v.L / 2 + .24 * math.cos(t), .01, 35.28 + .24 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 15)], .012, 4, **N0)
    g.poly(kd, [(q[0], 38.55, q[1]) for q in Q(1.45)], n=(0, -1, 0), **N0)
    S(kd, [(1.40, 38.50), (1.44, 38.56), (1.70, 38.70), (1.75, 38.76), (1.75, 38.82), (1.02, 39.02), (.48, 39.30)])
    S(k, [(.50, 39.26), (.50, 39.34), (.42, 39.40), (.36, 39.78), (.38, 39.82), (.12, 39.98), (.05, 40.30), (0.0, 40.34)])
    p = w.xz(m, d)
    g.lathe('AGold', p, [(.05, 40.30), (.12, 40.34), (.06, 40.42), (.18, 40.52), (.25, 40.66), (.25, 40.78), (.18, 40.92), (.08, 41.00), (.10, 41.05), (.04, 41.10)], 8 if lmlib.GROB else 18, **N0)
    if lmlib.FLACH:
        g.lathe('AGold', p, [(.10, 41.0), (.02, 42.6)], 4, **N0)
        return
    g.lathe('AGold', p, [(.035, 41.08), (.030, 41.70), (.07, 41.76), (.03, 41.82), (.022, 42.10), (.10, 42.16), (.02, 42.22), (.05, 42.44), (.08, 42.50), (0, 42.68)], 6 if lmlib.GROB else 12, **N0)
    if not lmlib.GROB:
        for i in range(4):                                                           # aufgebogene Arme wie ein Dreizack
            a = math.pi * i / 2 + math.atan2(w.t[0][1], w.t[0][0])
            P = [(p[0] + math.cos(a) * u, 41.12 + v, p[1] + math.sin(a) * u) for u, v in lmlib.weich([(.02, .0), (.14, .06), (.21, .22), (.20, .46), (.27, .62)], 3)]
            g.tube('AGold', P, [.022] * (len(P) - 1) + [.006], 6, **N0)
    LAMPEN.append((tuple(f3(w, CP + 3.4, d + 3.6, 32.6)), 900.0))                    # Anstrahlung auf dem Dach
    LAMPEN.append((tuple(f3(w, CP, d, 37.6)), 160.0))


def bau():
    g = Geo()
    LAMPEN.clear()
    for (a, b, A), L in zip(REIHEN, LAEDEN):
        M = mitten(A)
        bogenreihe(g, WB, a, b, A)
        fensterpaare(g, WB, a, b, A)
        for s in M:
            lisene(g, WB, s)
        terrassengitter(g, WB, a, b, M)
        ladenfront(g, WB, a if a != P1 else CP + WG + .1, b if b != P0 else CP - WG - .1, A, L)
        gangdecke(g, WB, a, b, M + [a + .2, b - .2], A)
        terrassengruen(g, WB, a, b, M, int(a) + 3)
    for a, b in ((43.20, 44.70), (61.40, S1)):                                       # breite Pfeiler an den Hausfugen
        kasten(g, WB, a, b, -.6, GU + .02, 0, .14, 'ASandstein', 'flr', **ST)
        kasten(g, WB, a, b, GU + .17, GO + .02, 0, .14, 'ASandstein', 'flr', **ST)
        felder(g, WB, a, b, 5.5, TERR, [], 0, 'ASandstein')
        felder(g, WB, a, b, -.6, DECKE, [], TG, 'ASandstein')
        v = Wand([WB.xz(b, TW), WB.xz(a, TW)])
        g.rect(v, 0, v.L, -.6, DECKE, 0, 'ASandstein', **ST)
        kasten(g, WB, a - .02, b + .02, TERR - .02, 11.55, -.44, .16, 'ASimsDunkel', 'flrt', **ST)
    querwand(g, WB, 43.95)
    querwand(g, WB, .25)
    portaljoch(g, *P3[:3], C3, saat=6)
    if lmlib.FLACH:
        g.rect(WB, P3[1], P3[2], U, 5.1, TG, 'ADunkel', **N0)
    else:
        gangdecke(g, WB, P3[1], P3[2], [], [C3])
    hauptportal(g)
    durchgang(g)
    for z in (Zug(0.0, P0), Zug(P1, S1)):
        g.sweep('ASims', frontpfad(z, [P3] if z.s0 == 0 else []), GURT_W, **EIS)
    F = frontpfad(Z, [P3])
    F = F[:-1] + [tuple(WB.xz(s, d)) for s, d in ((P0, 0), (P0, DV), (48.72, DV), (48.72, DB), (57.18, DB), (57.18, DV), (P1, DV), (P1, 0))] + F[-1:]
    g.sweep('ASims', F, TERR_W, **EIS)
    g.sweep('ALeiste', F, [(.33, GO + .34), (.36, GO + .34), (.36, GO + .39), (-.02, GO + .42)], **N0)
    gangboden(g, Z, 0, S1)
    g.poly('GPlatten', [f3(WB, P0, DV, U - .001), f3(WB, P1, DV, U - .001), f3(WB, P1, 0, U - .001), f3(WB, P0, 0, U - .001)], n=(0, 1, 0), **ST)
    g.rect(WB, CP - RP, CP + RP, -.5, U, DV - .001, 'GPlatten', **ST)
    for a, b in ((0, CP - WG), (CP + WG, S1)):
        flaechenpolygon(g, Z, a, b, TW, TG, DECKE, 'APutzHell', oben=False)
    flaechenpolygon(g, Z, 0, S1, .02, TD, TERR + .005, 'GPlatten')
    g.poly('GPlatten', [f3(WB, P3[1], TP, TERR + .006), f3(WB, P3[2], TP, TERR + .006), f3(WB, P3[2], 0, TERR + .006), f3(WB, P3[1], 0, TERR + .006)], n=(0, 1, 0), **ST)
    schirm(g, WB, 11.6)
    schirm(g, WB, 32.3, offen=False)
    schirm(g, WB, 39.8)
    # ---- Wohngeschosse
    hb, HB, VE = 1.75, 3.70, 1.20
    X = [(0.0, C3 - hb, A1, (9.80,)), (C3 + hb, CE - HB, A2 + [46.40], (34.18,)), (CE + HB, S1, [59.80], ())]
    for a, b, A, z in X:
        putzwand(g, WB, a, b, A, doppel=(46.40, 59.80), zier=z)
        attikabruestung(g, WB, a, b, sorted([q for q in mitten(A) if a + 1 < q < b - 1] + [a + .34, b - .34]))
    erkerturm(g, WB, C3, saat=31)
    erkerturm(g, WB, CE, HB, VE, (-1.62, 1.62), saat=41)
    D = [(0, TD)]
    for c, h, v in ((C3, hb, 1.0), (CE, HB, VE)):
        D += [(c - h, TD), (c - h, TD + v), (c + h, TD + v), (c + h, TD)]
    K = [tuple(WB.xz(*q)) for q in D + [(S1, TD)]]
    g.sweep('ASims', K, HAUPT, **EIS)
    g.sweep('ALeiste', K, [(.41, 23.84), (.44, 23.84), (.44, 23.90), (.05, 23.93)], **N0)
    flaechenpolygon(g, Z, 0, S1, TD + .1, TA, 23.885, 'GKies')
    for c, h, v in ((C3, hb, 1.0), (CE, HB, VE)):
        g.poly('GKies', [f3(WB, c - h, TD + v, 23.886), f3(WB, c + h, TD + v, 23.886), f3(WB, c + h, TD, 23.886), f3(WB, c - h, TD, 23.886)], n=(0, 1, 0), **ST)
    attika(g, WB, 0, CE - 3.62, A1 + [C3] + A2 + [46.40], einzeln=(C3,))
    attika(g, WB, CE + 3.62, S1, [59.80])
    giebelaufsatz(g)
    # ---- Dach
    dachflaeche(g, Z, 0, S1)
    tuermchen(g)
    for s in (4.3, 12.6, 31.2, 41.0):
        gaube(g, WB, s)
    if not lmlib.FLACH:
        for s in (6.4, 17.8, 30.7, 42.2):
            gaube(g, WB, s, True)
    steingaube(g, WB, C3)
    for s in (9.0, 26.0, 38.0, 60.5):
        luefter(g, WB, s)
    # ---- Rück- und Stirnseiten
    rueckseite(g, Z, 0, S1, A1 + [C3] + A2 + [46.4, 53.0, 59.8], [(0.0, 20.0, 10.3), (20.0, 44.0, 5.5), (60.0, S1, 5.5)], tor=None if lmlib.FLACH else (CP - 4.4, CP + 4.4, 11.0))
    stirnwand(g, WB, 0, False)
    stirnwand(g, WB, S1, True)
    # ---- Kollision
    S = [q for A in (A1, A2) for q in mitten(A)] + [.30, 24.80, 43.5, 44.4, 61.7]
    for a, b in ((0, CP - WG), (CP + WG, S1)):
        z = Zug(a, b)
        kollision(g, z, a, b, [s for s in S if a < s < b], [(*P3, C3, 1.42)] if a == 0 else [], [(WB, C3, hb, 1.0)] if a == 0 else [])
    k = lambda s0, s1, d0, d1, y0, y1: g.kol([WB.xz(s0, d1), WB.xz(s1, d1), WB.xz(s1, d0), WB.xz(s0, d0)], y0, y1)
    k(CP - WG, CP + WG, DR, 0, DG, TRAUFE)
    k(P0, P1, 0, DB, 8.2, 11.7)
    for q in (-1, 1):
        k(*sorted((CP + q * RP, CP + q * 4.85)), TW, DV, -.6, 8.6)
        k(*sorted((CP + q * RP, CP + q * 3.4)), DR, DR + .55, -.6, 8.6)
    for s in (49.40, 56.50):
        k(s - .42, s + .42, DS - .42, DS + .42, -.6, 8.6)
    k(CE - HB, CE + HB, TD, TD + VE, TERR, 25.0)
    return an_ort(g, MITTE)


def strahler():
    return lampen_ort(LAMPEN, MITTE)
