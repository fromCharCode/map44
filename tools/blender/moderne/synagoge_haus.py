"""Gemeindehaus der Neuen Synagoge: drei Mauern aus Formsteinen mit kleinen Fenstern, zum Hof eine Glasfront im Betonrahmen.

Fensterlagen aus drei entzerrten Fotos (Süden, Westen, Osten), Teilung der Glasfront aus einem Foto vom Hof. x zeigt entlang der
Hofseite nach Osten, z nach Süden, y = 0 ist der Hof. Dach nach Laserdaten und
Luftbild: begrünter Winkel im Norden und Westen (14,0), dahinter ein Dachhof auf Höhe des zweiten Obergeschosses (10,2) mit fünf
begehbaren Glasfeldern. Angenommen: Räume hinter dem Glas, Fenster zum Dachhof.
"""
from synlib import *
from stadtlib import lochwand

INFO = dict(file='synagoge_haus.glb', **L_HAUS.info, ao_weite=3.0, teilhoehe=9.0, notes='Fenster und Glasfront nach Fotos, Dach nach Luftbild und Laserdaten, Räume angenommen')

N = 21                                     # Schichten über dem Hof
TOP = N * H
TIEF = -5                                  # Gründung unter der Straße
# (Anfang in halben Steinen von links, Schicht von oben)
FENSTER = {
    SUED: [(7, 5), (17, 5), (27, 3), (35, 5), (5, 9), (14, 12), (19, 11), (23, 13), (30, 12), (37, 11), (34, 14), (17, 15), (26, 16), (37, 17), (4, 18), (19, 19)],
    WEST: [(17, 3), (37, 3), (12, 4), (24, 4), (7, 5), (33, 5), (19, 7), (25, 9), (29, 9), (12, 10), (34, 10), (20, 12), (7, 15), (16, 16), (9, 17), (27, 17), (33, 17), (20, 18), (5, 19)],
    OST: [(4, 3), (10, 5), (17, 4), (24, 5), (34, 5), (29, 10), (16, 11), (5, 12), (22, 13), (13, 14), (18, 15), (9, 16), (25, 16)],
}
OFFEN = {(SUED, 7, 5): 16.0, (WEST, 34, 10): 11.0}
TUER_OST = (22, 24, 0, 4)                  # Stahltür zur Straßenbahn: halbe Steine, unterste und oberste Schicht
# Hofseite
RS, RO = .56, .52                          # Rahmen seitlich und oben
GLAS_O = 11.56
SOFFIT = TOP - RO
ZG = -HZ / 2 + GT
S0, S1 = RS, HX - RS
_px = lambda q: S0 + (q - 5) * (S1 - S0) / 1532.0       # Teilung aus dem entzerrten Foto (60 Punkte je Meter)
REIHEN = [
    # Unterkante, Oberkante, Pfosten, geschlossene Felder aus Streckmetall
    (.02, 2.88, [115, 224, 329, 384, 540, 646, 748, 805, 957, 1105, 1158, 1259, 1351, 1444], [(224, 329), (646, 748), (1259, 1351)]),
    (2.88, 4.83, [115, 224, 329, 384, 540, 646, 748, 805, 957, 1105, 1158, 1259, 1351, 1444], [(224, 329), (646, 748), (1259, 1351)]),
    (4.83, 8.55, [113, 173, 326, 482, 540, 646, 704, 855, 914, 1060, 1208, 1262, 1355, 1408], [(113, 173), (482, 540), (855, 914), (1208, 1262), (1355, 1408)]),
    (8.55, GLAS_O, [60, 218, 279, 433, 589, 648, 752, 804, 957, 1015, 1162, 1305, 1358, 1495], [(218, 279), (589, 648), (957, 1015), (1305, 1358)]),
]
TUEREN = [(224, 329), (1259, 1351)]
BODEN = [0.0, 4.80, 8.50]                  # Fußböden
DECKE = [4.35, 8.08, 11.50]
TIEFE = 6.6                                # Räume hinter dem Glas
STUETZEN = [3.62, 8.75, 13.74, 18.60, 23.20]
HOF_X, HOF_Z, HOF_Y = -5.55, -4.15, 8.46    # Nordwestecke und Boden des Dachhofs
GLASFELDER = [(-2.0, 1.6, 2.7, 3.3), (3.25, -.6, 2.4, 3.2), (3.25, 4.3, 2.4, 3.1), (8.4, 1.8, 3.1, 3.6), (8.4, 6.2, 2.9, 2.7)]


def mauern(g):
    W = seiten(HX / 2, HZ / 2)
    for i in (SUED, WEST, OST):
        w, n = W[i], 42 if i == SUED else 43
        for j in range(TIEF, N):
            k = N - j                                       # Schicht von oben, ab 1
            ops = [(a, a + 2) for a, c in FENSTER[i] if c == k]
            if i == OST and TUER_OST[2] <= j <= TUER_OST[3]:
                ops.append(TUER_OST[:2])
            schicht(g, w, j, n, (k % 2 == 1) == (i == OST), ops, saat=10 + i, dunkel=lambda s, j: .12 if j <= 0 else .04 if j == 1 else 0,
                    randl=True, randr=True)
        for a, c in FENSTER[i]:
            fenster_klein(g, w, a, N - c, (0, 0, 3, 2)[(a * 7 + c) % 4], OFFEN.get((i, a, c), 0))
    a, b, u, o = TUER_OST
    for j in range(u, o + 1):
        g.rect(W[OST], a * HALB + .006, b * HALB - .006, j * H + (.003 if j in (0, 3) else 0), (j + 1) * H - (.003 if j == 2 else 0), -.012, 'STuer', **N0)
    g.rect(W[OST], a * HALB, b * HALB, u * H, (o + 1) * H, -.024, 'MFuge', **N0)


def rahmen_nord(g):
    """Sichtbeton: Stirn, Laibungen und die zum Glas fallende Untersicht"""
    w = seiten(HX / 2, HZ / 2)[NORD]
    b = dict(age=.30, ash=0)
    zz = 4.0
    if lmlib.FLACH:
        zz = 13.0
    g.rect(w, 0, RS, TIEF * H, TOP, 0, 'SBeton', dy=zz, **b)
    g.rect(w, HX - RS, HX, TIEF * H, TOP, 0, 'SBeton', dy=zz, **b)
    m = 1 if lmlib.FLACH else 8
    for i in range(m):
        p, q = RS + (S1 - S0) * i / m, RS + (S1 - S0) * (i + 1) / m
        g.rect(w, p, q, SOFFIT, TOP, 0, 'SBeton', **b)
    for s, f in ((RS, 'l'), (HX - RS, 'r')):
        S = np.full((2, 7), s)
        D, Y = np.meshgrid([-GT - .1, 0.0], np.linspace(-.02, SOFFIT, 7), indexing='ij')
        Nn = np.zeros(S.shape + (3,))
        Nn[..., 0] = 1 if f == 'l' else -1
        V, Nn = w.map(S, Y, D, Nn)
        g.grid('SBeton', V, Nn, np.stack([D, Y], -1), **b)
    k = 2 if lmlib.GROB else 14
    S, D = np.meshgrid(np.linspace(S0, S1, k + 1), [-GT - .02, 0.0], indexing='ij')
    Y = np.where(D < -.5, GLAS_O + .02, SOFFIT)
    Nn = np.zeros(S.shape + (3,))
    st = (SOFFIT - GLAS_O - .02) / GT
    Nn[..., 1], Nn[..., 2] = -1, st
    Nn /= math.sqrt(1 + st * st)
    V, Nn = w.map(S, Y, D, Nn)
    g.grid('SBeton', V, Nn, np.stack([S, D], -1), **b)


def streckmetall(g, w, s0, s1, y0, y1, d, tuer=False):
    """geschlossenes Feld: Rahmen aus Kantblech mit eingelegtem Streckmetall, dahinter Lüftung"""
    if lmlib.GROB:
        g.rect(w, s0, s1, y0, y1, .02, 'SMetall', **N0)
        return
    e = .035
    g.rect(w, s0 + e, s1 - e, y0 + e, y1 - e, d + .012, 'SMetall', dy=1.2, age=0, ash=1)
    for p, q, u, v, f in ((s0, s0 + e, y0, y1, 'flr'), (s1 - e, s1, y0, y1, 'flr'), (s0 + e, s1 - e, y0, y0 + e, 'ftb'), (s0 + e, s1 - e, y1 - e, y1, 'ftb')):
        g.box(w, p, q, u, v, d - .03, d + .026, 'SRahmen', faces=f, **N0)
    if not tuer:                                    # Bänder an einer Seite
        for y in (y0 + .30, (y0 + y1) / 2, y1 - .30):
            g.box(w, s0 - .012, s0 + .012, y - .06, y + .06, d, d + .040, 'MFuge', faces='flrtb', **N0)


def glasfront(g):
    w = Wand([(HX / 2, ZG), (-HX / 2, ZG)])
    br = .052
    for r, (y0, y1, P, M) in enumerate(REIHEN):
        K = [S0] + [_px(p) for p in P] + [S1]
        zu = [(_px(a), _px(b)) for a, b in M]
        for a, b in zip(K[:-1], K[1:]):
            p, q, u, v = a + br / 2, b - br / 2, y0 + (.03 if r else .05), y1 - .03
            fest = any(abs(a - c) < .01 and abs(b - d) < .01 for c, d in zu)
            if fest:
                streckmetall(g, w, p, q, u, v, 0.0, r == 0 and any(abs(a - _px(c)) < .01 for c, _ in TUEREN))
            elif lmlib.GROB:
                g.scheibe_raum(w, p, q, u, v, .0, (4, 4, 0, 0)[r])
            else:
                g.scheibe_klar(w, p, q, u, v, .0, NORD)
        if lmlib.GROB:
            g.rect(w, S0, S1, y0 - .02, y1, -.012, 'SRahmen', **N0)
            continue
        for s in K[1:-1]:
            g.box(w, s - br / 2, s + br / 2, y0, y1, -.09, .034, 'SRahmen', faces='flr', c=.004, **N0)
        for s, q in ((S0, 1), (S1, -1)):
            g.box(w, min(s, s + q * .03), max(s, s + q * .03), y0, y1, -.09, .030, 'SRahmen', faces='flr', **N0)
    if lmlib.GROB:
        return
    for y in [y for _, y, _, _ in REIHEN]:
        t = .035 if y < GLAS_O - .1 else .03
        g.box(w, S0, S1, y - t, y + (t if y < GLAS_O - .1 else .02), -.09, .042, 'SRahmen', faces='ftb', **N0)
    g.box(w, S0, S1, 0, .05, -.09, .030, 'SRahmen', faces='ft', **N0)
    # Türen im Streckmetall: Griffstange, Schwelle, Spalt in der Mitte der Doppeltür
    for k, (a, b) in enumerate(TUEREN):
        p, q = _px(a) + .03, _px(b) - .03
        m = (p + q) / 2
        g.box(w, m - .006, m + .006, .05, 2.84, 0, .027, 'MFuge', faces='flr', **N0)
        for u in (m - .09, m + .09):
            x, z = w.xz(u, .085)
            g.tube('MStahl', [(x, .82, z), (x, 1.42, z)], .013, 8, **N0)
            for y in (.90, 1.34):
                x1, z1 = w.xz(u, .02)
                g.tube('MStahl', [(x1, y, z1), (x, y, z)], .008, 6, **N0)
        g.box(w, p, q, .0, .02, 0, .30, 'MStahl', faces='flrt', **N0)


def raeume(g):
    """drei Geschosse hinter dem Glas: unten Café und Halle, darüber Büros mit Regalen an der Rückwand"""
    if lmlib.GROB:
        return
    x0, x1, z0, z1 = -HX / 2 + .30, HX / 2 - .30, ZG + .10, ZG + TIEFE
    teiler = [[-3.2], [-6.9, .75, 6.2], [-8.2, -1.1, 7.0]]
    for i, (yb, yd) in enumerate(zip(BODEN, DECKE)):
        flaeche(g, 'IStein' if i == 0 else 'IParkett', x0, x1, z0 + (.0 if i == 0 else .28), z1, yb + .012, True, 1.6)
        flaeche(g, 'IDecke', x0, x1, z0 + .28, z1, yd, False, 1.6)
        for w in (Wand([(x0, z0), (x0, z1)]), Wand([(x1, z1), (x1, z0)])):
            w = Wand([w.xz(w.L), w.xz(0)])                   # Innenseite
            g.rect(w, 0, w.L, yb, yd, 0, 'IWand', dy=1.6, **N0)
        w = Wand([(x0, z1), (x1, z1)])
        w = Wand([(x1, z1), (x0, z1)])
        for k in range(12):
            a, b = w.L * k / 12, w.L * (k + 1) / 12
            regal = i > 0 and k % 5 in (1, 2, 4)
            g.rect(w, a, b, yb, yd, 0, 'IWand', dy=1.6, **N0)
            if regal:
                g.box(w, a + .1, b - .1, yb, yb + 2.2, .02, .36, 'IRegal', faces='flrt', **N0)
        for x in teiler[i]:
            for q in (-1, 1):
                v = Wand([(x + q * .06, z1), (x + q * .06, z0 + .75)] if q > 0 else [(x + q * .06, z0 + .75), (x + q * .06, z1)])
                g.rect(v, 0, v.L, yb, yd, 0, 'IWand', dy=1.6, **N0)
            g.box(Wand([(x + .06, z0 + .75), (x - .06, z0 + .75)]), 0, .12, yb, yd, -.01, 0, 'IWand', faces='f', **N0)
        for s in STUETZEN:
            rundstuetze(g, HX / 2 - s, z0 + 1.15, .16, yb, yd, 'IWand', 18)
        # Stirn der Decke über dem Glasspalt
        if i < 2:
            q = Wand([(x1, z0 + .28), (x0, z0 + .28)])
            g.rect(q, 0, q.L, yd, BODEN[i + 1] + .012, 0, 'IWand', **N0)
        for k in range(8):                                  # Lichtlinien
            x = x0 + 1.7 + k * 3.0
            flaeche(g, 'MRaster', x - .06, x + .06, z0 + 1.6, z1 - 1.4, yd - .012, False, 9)
    # Café: Theke und Tische links des Eingangs (vom Hof gesehen), darüber Kugelleuchten
    w = Wand([(9.6, z1 - 1.5), (4.6, z1 - 1.5)])
    g.box(w, 0, w.L, 0, 1.08, -.65, 0, 'IHolz', faces='flrt', **N0)
    g.box(w, -.04, w.L + .04, 1.08, 1.13, -.70, .06, 'IStein', faces='flrtb', **N0)
    for x, z in ((11.0, .9), (9.1, 1.4), (7.2, .8), (5.3, 1.5), (3.4, .9), (1.5, 1.4), (.0, .9), (10.2, 3.2), (3.0, 3.1), (.6, 3.3)):
        z = z0 + z + .5
        g.lathe('IHolz', (x, z), [(.0, .74), (.36, .74), (.36, .71), (.03, .71), (.03, .04), (.22, .03), (.22, .012)], 16, **N0)
        for k in range(3):
            a = 2.1 * k + x * 1.7
            cx, cz = x + .62 * math.cos(a), z + .62 * math.sin(a)
            t = (math.cos(a), math.sin(a))
            v = Wand([(cx - t[1] * .2, cz + t[0] * .2), (cx + t[1] * .2, cz - t[0] * .2)])
            g.box(v, 0, .40, .43, .46, -.20, .20, 'IHolz', faces='flrtb', **N0)
            g.box(v, .02, .38, .60, .84, -.21 if v.n[0] @ np.array(t) < 0 else .185, -.185 if v.n[0] @ np.array(t) < 0 else .21, 'IHolz', faces='flrtb', **N0)
            for u in (.02, .38):
                for d in (-.18, .18):
                    p = v.xz(u, d)
                    g.tube('MStahl', [(p[0], .012, p[1]), (p[0], .44 if d * (v.n[0] @ np.array(t)) < 0 else .84, p[1])], .010, 4, **N0)
        g.tube('MFuge', [(x, 2.35, z), (x, DECKE[0], z)], .004, 4, **N0)
        g.lathe('ILicht', (x, z), [(.0, 2.08), (.10, 2.13), (.13, 2.22), (.10, 2.31), (.0, 2.36)], 12, **N0)
    for x, z, b_ in ((-9.8, 2.6, 1.6), (-5.4, 2.4, 1.6), (-1.9, 2.8, 1.4), (3.6, 2.5, 1.6), (9.2, 2.4, 1.6)):     # Arbeitstische
        for yb in BODEN[1:]:
            q = Wand([(x + b_ / 2, z0 + z), (x - b_ / 2, z0 + z)])
            g.box(q, 0, b_, yb + .70, yb + .74, -.8, 0, 'IRegal', faces='flrtb', **N0)
            for u in (.04, b_ - .04):
                g.box(q, u - .02, u + .02, yb + .012, yb + .70, -.76, -.04, 'IRegal', faces='flr', **N0)
            g.box(q, b_ * .3, b_ * .3 + .55, yb + .86, yb + 1.20, -.42, -.38, 'MFuge', faces='flrtb', **N0)


def dach(g):
    top, y, b = TOP, TOP - .36, .36
    R = ring(HX / 2, HZ / 2)
    g.sweep('SBlech', R, [(0, top - .035), (.018, top - .035), (.018, top + .012), (-b - .02, top + .045), (-b - .02, top - .04)], closed=True, smooth=False, **N0)
    x, z = HX / 2 - b, HZ / 2 - b
    a, c = HOF_X, HOF_Z                                     # Ecke des Dachhofs
    m = .30                                                 # Brüstung zwischen Grün und Hof
    # Brüstung innen: am Grün niedrig, im Dachhof bis auf seinen Boden
    for P, u in (([(-x, z), (a - m, z)], y), ([(a, z), (x, z), (x, c)], HOF_Y), ([(x, c - m), (x, -z), (-x, -z), (-x, z)], y)):
        for p, q in zip(P[:-1], P[1:]):
            w = Wand([q, p])
            g.rect(w, 0, w.L, u, top, 0, 'MBitumen' if u == y else 'SBeton', dy=2.2, age=.4, ash=0)
    k = dict(age=.4, ash=0)
    n = 1 if lmlib.FLACH else 6
    patch(g, 'SGruendach', (-x, c - m), (x, c - m), (x, -z), (-x, -z), y, 2 * n, n, rand=.02, **k)
    patch(g, 'SGruendach', (-x, z), (a - m, z), (a - m, c - m), (-x, c - m), y, n, 2 * n, rand=.02, **k)
    # Mauer um den Dachhof: zum Grün Blech, zum Hof Putz und Fenster
    for P, s in (([(x, c - m), (a - m, c - m), (a - m, z)], 1), ([(a, z), (a, c), (x, c)], 0)):
        for p, q in zip(P[:-1], P[1:]):
            w = Wand([p, q])
            if s:
                g.rect(w, 0, w.L, y, top, 0, 'SBlech', **N0)
            else:
                ops = [] if lmlib.FLACH else [(f, f + 1.35, HOF_Y + (.05 if i % 3 == 1 else .85), HOF_Y + 2.45) for i, f in enumerate(np.arange(1.2, w.L - 1.8, 2.46))]
                lochwand(g, w, 0, w.L, HOF_Y, top, [Op((s0 + s1) / 2, s1 - s0, y0, y1) for s0, s1, y0, y1 in ops], mat='SBeton', age=.3, ash=0)
                for s0, s1, y0, y1 in ops:
                    leibung(g, w, s0, s1, y0, y1, -.215, 0, 'SBeton', age=.3, ash=0)
                    g.scheibe_raum(w, s0 + .06, s1 - .06, y0 + .06, y1 - .06, -.20, 0)
                    g.rect(w, s0, s1, y0, y1, -.215, 'SRahmen', **N0)
    g.sweep('SBlech', [(x, c - m), (a - m, c - m), (a - m, z)], [(.02, top - .03), (.02, top + .03), (-m - .02, top + .03), (-m - .02, top - .03)], smooth=False, **N0)
    flaeche(g, 'SPlatten', a, x, c, z, HOF_Y, True, 3.0)
    for u, v, p, q in GLASFELDER:
        quader(g, 'SBlech', u - p / 2 - .08, u + p / 2 + .08, v - q / 2 - .08, v + q / 2 + .08, HOF_Y, HOF_Y + .05, weite=9.0)
        if lmlib.GROB:
            flaeche(g, 'MGlasDunkel', u - p / 2, u + p / 2, v - q / 2, v + q / 2, HOF_Y + .058, True, 9.0)
            continue
        for i in range(3):
            for j in range(4):
                flaeche(g, 'MGlasDunkel', u - p / 2 + p * i / 3 + .025, u - p / 2 + p * (i + 1) / 3 - .025, v - q / 2 + q * j / 4 + .025, v - q / 2 + q * (j + 1) / 4 - .025, HOF_Y + .058, True, 9.0)
    if lmlib.FLACH:
        return
    # Kiesfeld mit verglaster Luke, daneben die Reihe der Lüftungsgeräte an der Mauer
    flaeche(g, 'SKies', -x + .3, a - m - .1, -5.7, .7, y + .02, True, 3.0)
    quader(g, 'SPutzWeiss', -11.4, -8.4, -3.1, -.2, y, y + .42)
    flaeche(g, 'MGlasDunkel', -10.9, -8.9, -2.6, -.7, y + .43, True, 9.0)
    for v, t, h in ((-4.9, 1.1, .75), (-3.5, 1.2, 1.15), (-1.9, 1.5, 1.0), (.2, 1.3, .85), (2.2, 1.6, 1.25), (4.2, 1.3, .95)):
        x0, x1 = a - m - 1.25, a - m - .25
        quader(g, 'SBlech', x0, x1, v - t / 2, v + t / 2, y + .12, y + h, weite=9.0)
        if not lmlib.GROB:
            g.lathe('MFuge', ((x0 + x1) / 2, v), [(.36, y + h + .012), (.0, y + h + .012)], 20, **N0)
            for i in range(5):                              # Ansauglamellen zur Dachfläche
                w = Wand([(x0, v - t / 2 + .1), (x0, v + t / 2 - .1)])
                yy = y + .24 + (h - .36) * i / 5
                g.rect(w, 0, w.L, yy, yy + .05, .004, 'MFuge', **N0)
    for px, pz in ((-9.6, 6.0), (4.0, -8.6), (9.5, -7.4)):
        rundstuetze(g, px, pz, .12, y, y + .6, 'SBlech', 12)


def bau():
    g = Geo()
    mauern(g)
    rahmen_nord(g)
    glasfront(g)
    raeume(g)
    dach(g)
    x, z, r = HX / 2, HZ / 2, RS
    g.kol([(-x, z), (x, z), (x, -z), (x - r, -z), (x - r, ZG), (-x + r, ZG), (-x + r, -z), (-x, -z)], TIEF * H, SOFFIT)
    g.kol(ring(x, z), SOFFIT, TOP)
    return g


def strahler():
    L = []
    for yd in DECKE:
        for k in range(8):
            x = -HX / 2 + 2.0 + k * 3.0
            L.append(((x, yd - .35, ZG + 1.7 + (k % 2) * 2.6), 330.0))
    return L
