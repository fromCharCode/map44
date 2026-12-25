"""Marienstraße 11, 13, 15: Westzeile mit elf Balkontürmen, beide Giebel bis zu den Zwischenbauten, Terrassen zum Hof"""
from malib import *

MITTE = p(5.5, 41.1)
INFO = info('ma_west.glb', MITTE, ao_weite=6.0, teilhoehe=6.0, notes='Marienstraße 11 bis 15, Westzeile')
LAMPEN = []

ALLE = range(7)
FENSTER = [(1.45, 2.95, (0, 1), (0,)), (4.65, 5.40, (0, 1, 4, 5), ()), (7.10, 8.60, (0, 1), ()), (10.35, 11.85, (0, 1), ()),
           (.68, 2.13, (2, 3), (2,)), (3.88, 5.35, (2, 3, 6), (2,)), (7.12, 8.60, (2, 3), (2,)), (11.10, 12.55, (2, 3, 4, 5, 6), (4,)),
           (23.10, 24.60, (0, 1), ()), (27.05, 28.60, ALLE, ()), (34.25, 35.80, ALLE, (2,)), (50.35, 51.90, ALLE, ()), (53.55, 55.10, ALLE, ()),
           (57.50, 59.00, (0, 1), ()), (70.25, 71.75, (0, 1), (0,)), (69.55, 71.05, (2, 3, 4, 5, 6), ()), (73.50, 75.00, (0, 1, 2, 3), (1,)),
           (76.65, 77.45, (0, 1, 4, 5), (0,)), (76.70, 78.20, (2, 3, 6), ()), (79.10, 80.60, (0, 1), ()), (79.95, 81.45, (2, 3), (3,))]
EINGANG = {13.02: (11, 'r'), 36.57: (13, 'r'), 60.90: (15, 'l')}
# von, bis, Öffnung von, bis, oberste und unterste Reihe, Radien der Ecken
TUERME = [(0.0, 2.85, .56, 2.38, 3, 6, (0, 0)), (6.04, 10.09, 6.62, 9.23, 3, 6, (0, 0)), (13.02, 21.16, 13.89, 20.34, 0, 6, (0, 0)), (22.13, 26.30, 22.57, 25.23, 1, 6, (0, 0)),
          (29.55, 33.90, 30.20, 32.50, 0, 6, (0, .95)), (36.57, 44.57, 37.30, 43.73, 0, 6, (.55, 0)), (45.50, 49.70, 45.93, 48.60, 0, 6, (0, 0)), (55.80, 59.30, 56.60, 58.87, 1, 6, (0, 0)),
          (60.90, 69.00, 61.73, 68.18, 0, 6, (0, 0)), (72.00, 76.03, 72.78, 75.55, 3, 6, (0, 0))]
UNTEN = 2.05
AS, BS = .65, .65                                                                    # Turm an der Südwestecke: greift um .65 m vor die Südfront und reicht dort bis u = .65
HOF_0 = [(9.2, LA), (9.2, 52.9), (12.0, 52.9), (12.0, 28.9), (9.2, 28.9), (9.2, 0)]
HOF_2 = [(11.7, LA), (11.7, 57.0), (14.7, 57.0), (14.7, 25.0), (11.7, 25.0), (11.7, 0)]
HOF_4 = [(13.9, LA), (13.9, 61.0), (16.9, 61.0), (16.9, 20.7), (13.9, 20.7), (13.9, 0)]
Y2, Y4 = etage(1) + .16, etage(3) + .14
BALKON_0 = [(.3, 5.2, 0), (25.0, 28.9, 0), (34.0, 41.6, 0), (44.0, 48.6, 0), (53.1, 57.9, 0), (77.0, 81.8, 0)]
BALKON_2 = [(1.0, 5.8, 2), (8.0, 14.0, 2), (17.0, 22.4, 2), (25.0, 28.9, 2), (33.0, 41.6, 2), (43.6, 49.4, 2), (52.0, 56.8, 2), (60.0, 63.8, 2), (67.8, 72.4, 2), (75.0, 81.8, 2)]
BALKON_4 = [(.3, 6.6, 4), (9.9, 17.6, 4), (21.0, 24.0, 4), (25.6, 33.8, 4), (40.0, 45.4, 4), (48.0, 56.8, 4), (63.0, 72.4, 4), (76.0, 81.8, 4)]


def eingang(g, s0, s1, a, nr, seite):
    """Erdgeschoss unter einem breiten Turm: goldene Kiste mit Haustüren, Klingeltafel, Briefkästen und Hausnummer"""
    w, tief = WW, VOR - .62
    m0, m1 = (s0 + .73, s1 - .10) if seite == 'r' else (s0 + .10, s1 - .55)
    # Kiste bis zum Pflaster
    P = [(s0, 0), (s0, VOR), (m0, VOR), (m0, tief), (m1, tief), (m1, VOR), (s1, VOR), (s1, 0)]
    if lmlib.FLACH:
        g.sweep('QGoldTafel', [(s0, 0), (s0, VOR), (s1, VOR), (s1, 0)], [(0, SO), (0, UNTEN)], w=w, smooth=False, **N0)
        return
    for q, r in zip(P, P[1:]):
        v = Wand([w.xz(*q), w.xz(*r)])
        if q[1] == r[1] == tief:
            continue
        uv(g, 'QGold', lambda: g.rect(v, 0, v.L, SO, UNTEN + .01, 0, 'QGold', **N0), v.L / 2 if v.L > 1.2 else 0, 1.0, UNTEN)
    g.poly('QPlatten', [f3(w, *q, -.47) for q in ((m0, tief), (m1, tief), (m1, VOR), (m0, VOR))], n=(0, 1, 0), **ST2)
    # Rückwand: geschlossene Tafeln und zwei Türen
    tb = 1.10
    T = [(m1 - 2 * tb - .32, m1 - tb - .32), (m1 - tb - .10, m1 - .10)] if seite == 'r' else [(m0 + .10, m0 + tb + .10), (m0 + tb + .32, m0 + 2 * tb + .32)]
    x0, x1 = (m0, T[0][0] - .06) if seite == 'r' else (T[1][1] + .06, m1)
    n = max(2, round((x1 - x0) / 1.0))
    tafeln(g, w, list(np.linspace(x0, x1, n + 1)), SO, UNTEN, tief)
    y0, y1 = (T[0][0] - .06, m1) if seite == 'r' else (m0, T[1][1] + .06)
    felder(g, w, y0, y1, SO, UNTEN, [(c, d, -.45, 1.92) for c, d in T], tief, 'QGoldTafel', **N0)
    for c, d in T:
        leibung(g, w, c, d, -.45, 1.92, tief - .10, tief, 'QGoldKante', 'lrtb', **N0)
        g.scheibe_raum(w, c, d, -.45, 1.92, tief - .10, 1)
        if lmlib.GROB:
            continue
        rahmen(g, w, c, d, -.45, 1.92, tief - .10, .075, .06, 'QGoldKante')
        kasten(g, w, d - .16, d - .13, .35, 1.25, tief - .02, tief + .01, 'QStahl', 'flrtb')
    if lmlib.GROB:
        return
    b = Wand([w.xz(x0, tief), w.xz(x1, tief)])
    schrift(g, b, b.L * .72 if seite == 'r' else b.L * .30, .95, .72, str(nr), .012, 'QZahl', dick=.15)
    k = b.L - .55 if seite == 'r' else .55
    kasten(g, b, k - .16, k + .16, .60, 1.45, 0, .02, 'QStahl', 'flrtb')             # Klingeltafel
    for i in range(9):
        for j in (-1, 1):
            kasten(g, b, k + j * .07 - .035, k + j * .07 + .035, .68 + .07 * i, .72 + .07 * i, .02, .028, 'QKappe', 'flrtb')
    q0 = .18 if seite == 'r' else b.L - 1.5
    for i in range(4):                                                               # Briefkästen
        for j in range(6):
            x, y = q0 + .33 * i, .05 + .22 * j
            kasten(g, b, x + .004, x + .326, y + .004, y + .216, 0, .03, 'QGoldKante', 'flrtb')
            g.rect(b, x + .05, x + .28, y + .155, y + .185, .032, 'QFuge', **N0)
    for x in (x0 + (x1 - x0) * .3, (T[0][0] + T[1][1]) / 2):                         # Leuchten in der Untersicht
        g.lathe('QLeuchte', w.xz(x, VOR - .32), [(0, UNTEN - .012), (.085, UNTEN - .010), (.09, UNTEN)], 14, **N0)
        LAMPEN.append((f3(w, x, VOR - .32, UNTEN - .25), 26.0))


def westfront(g):
    w = WW
    ops = reihe(g, w, FENSTER)
    for i, (s0, s1, a, b, ko, ku, r) in enumerate(TUERME):
        T = None
        if s1 - s0 > 7:
            T = [(s0 + .78, s0 + 1.78), (s1 - 1.80, s1 - .80)]
        ops += turm(g, w, s0, s1, a, b, ko, ku, UNTEN, r, saat=i, tueren=T)
        if s0 in EINGANG:
            eingang(g, s0, s1, a, *EINGANG[s0])
    ops += eckturm(g)
    # Erdgeschoss
    unten = [(3.95, 5.40, -.55, 1.95, 2), (8.10, 9.40, -.55, 1.95, 1), (50.50, 52.00, -.55, 1.95, 1)]
    for a, b, u, o, t in unten:
        tuer(g, w, a, b, u, o, teilung=t)
        ops.append((a, b, u, o))
    for a, b in ((11.90, 12.50), (27.50, 28.30), (34.30, 35.00), (69.90, 70.40), (77.60, 78.30)):
        ops.append((a, b, -.32, 1.80))
        fenster(g, w, a, b, -.32, 1.80, bruest=False)
    felder_(g, w, 0, LA, SO, KANTE, ops)
    for a, b in ((2.90, 3.30), (47.38, 47.85)):
        lueftung(g, w, a, b, 1.28, 1.76)
    kappe(g, w, 0, LA, KANTE, yr=DACH)
    for s, y0, y1 in ((25.97, 18.1, 22.85), (26.30, 18.1, 22.85), (55.85, 18.1, 22.85), (56.15, 18.1, 22.85), (33.45, -.55, 2.05), (49.12, -.55, 2.05), (49.32, -.55, 2.05), (55.95, -.55, 2.05), (56.15, -.55, 2.05), (25.9, -.55, 2.05),
                      (9.80, -.55, 2.05), (72.25, -.55, 2.05), (81.80, -.55, 2.05)):
        fallrohr(g, w, s, y0, y1)
    if lmlib.GROB:
        return
    # Ausleger eines Ladens, ohne Marke
    kasten(g, w, 52.42, 52.60, 1.95, 3.05, .10, .75, 'QStahlD', 'flrtb')
    for v, t in ((Wand([w.xz(52.42, .12), w.xz(52.42, .73)]), .004), (Wand([w.xz(52.60, .73), w.xz(52.60, .12)]), .004)):
        g.rect(v, .03, v.L - .03, 1.98, 3.02, t, 'QSchild', **N0)
        schrift(g, v, v.L / 2, 2.35, .30, 'M', t + .004, 'QSchildD', dick=.18)
    # Fahrradbügel und Lichtschächte auf dem Gehweg
    for s in (22.6, 23.8, 25.0, 26.2, 31.0, 32.2, 47.75, 49.0, 52.7, 53.9, 55.15, 56.4, 57.6, 58.8, 71.4, 72.6, 73.8, 75.0, 76.2, 77.4):
        a, b = f3(w, s - .22, .55, 0), f3(w, s + .38, 1.15, 0)
        for x, _, z in (a, b):
            v = Wand([(x - .03 * w.t[0][0], z - .03 * w.t[0][1]), (x + .03 * w.t[0][0], z + .03 * w.t[0][1])])
            kasten(g, v, 0, .06, -.62, .32, -.01, .01, 'QStahlD', 'flr')
        g.tube('QStahlD', [(a[0], .30, a[2]), (b[0], .30, b[2])], .026, 4, **N0)
    for s in (30.6, 47.2, 74.6):
        kasten(g, w, s, s + 1.9, SO, -.40, 0, 1.0, 'QGranit', 'flrt', **ST2)
        kasten(g, w, s + .13, s + 1.77, -.42, -.392, .02, .87, 'QRost', 't', **N0)


def eckturm(g):
    """Turm an der Südwestecke: runde Ecke, greift um die Südfront"""
    s0, s1, r = 79.40, LA + AS, 1.0
    a, b = 79.80, 81.27
    w = WW
    ko, ku = 3, 6
    oben = etage(ko) + 1.17
    ops = [(a, b, *hell(k)) for k in range(ko + 1, ku + 1)]
    n = 5 if lmlib.GROB else 10
    bogen_ = [(s1 - r + r * math.sin(math.radians(90 * i / n)), VOR - r + r * math.cos(math.radians(90 * i / n))) for i in range(n + 1)]
    ende = [(s1, -BS), (LA, -BS)]                                                    # Stirn vor der Südfront
    Z = [(s0, 0), (s0, VOR)] + bogen_ + ende
    k = round((s1 - r - s0) / .98)
    q = lambda P: [Wand([w_xz(*x), w_xz(*y)]) for x, y in zip(P, P[1:])]
    uv(g, 'QGold', lambda: felder(g, w, s0, s1 - r, UNTEN, oben, [] if lmlib.FLACH else ops, VOR, 'QGold', **N0), s0, k * .98 / (s1 - r - s0), UNTEN)
    if lmlib.FLACH:
        for o in ops:
            g.rect(w, *o, VOR + .03, 'QLoch', **N0)
    seite = [Wand([w_xz(s0, 0), w_xz(s0, VOR)]), Wand([w_xz(s1, VOR - r), w_xz(s1, -BS)]), Wand([w_xz(s1, -BS), w_xz(LA, -BS)])]
    for v in seite:
        uv(g, 'QGold', lambda: g.rect(v, 0, v.L, UNTEN, oben, 0, 'QGold', **N0), v.L / 2 - .98, 1.0, UNTEN)
    c = Wand([w_xz(*x) for x in bogen_], glatt=True, ds=.25)
    uv(g, 'QGold', lambda: g.rect(c, 0, c.L, UNTEN, oben, 0, 'QGold', **N0), 0, 2 * .98 / c.L, UNTEN)
    G = Z + [(LA, 0)]
    f = lambda y: [(w_xz(*x)[0], float(y), w_xz(*x)[1]) for x in G]
    g.poly('QGold', f(UNTEN), n=(0, -1, 0), **N0)
    if lmlib.FLACH:
        g.poly('QBeton', f(etage(ko)), n=(0, 1, 0), **ST2)
        return []
    E = [(s0 + .07, 0), (s0 + .07, VOR - .07)] + [(s1 - r + (r - .07) * math.sin(math.radians(90 * i / n)), VOR - r + (r - .07) * math.cos(math.radians(90 * i / n))) for i in range(n + 1)] + [(s1 - .07, -BS + .07), (LA, -BS + .07), (LA, 0)]
    e = lambda y: [(w_xz(*x)[0], float(y), w_xz(*x)[1]) for x in E]
    aus = []
    for k in range(ko, ku + 1):
        y = etage(k)
        g.poly('QBeton', e(y), n=(0, 1, 0), **ST2)
        if k == ko:
            continue
        g.poly('QPutz', e(y + STOCK - .22), n=(0, -1, 0), **ST2)
        aus.append((79.85, 81.35, y + .02, y + 2.15))
        fenster(g, w, 79.85, 81.35, y + .02, y + 2.15, bruest=False)
        if lmlib.GROB:
            continue
        u, o = hell(k)
        leibung(g, w, a, b, u, o, VOR - .075, VOR, 'QGoldKante', 'lrtb', **N0)
        blechkante_(g, Z, o)
        for q_ in (u,) + ((UNTEN + .85,) if k == ku else ()):
            for x0, x1 in ((s0, a), (b, s1 - r)) if q_ == u else ((s0, s1 - r),):
                fuge(g, w, x0, x1, q_, VOR)
            for v in seite[:2]:
                fuge(g, v, 0, v.L, q_, 0)
            g.rect(c, 0, c.L, q_ - .003, q_ + .003, .0015, 'QFuge', **N0)
    if not lmlib.GROB:
        g.sweep('QGoldKante', [w_xz(*x) for x in Z], [(.012, oben - .05), (.012, oben + .012), (-.055, oben + .012), (-.055, oben - .05)], smooth=False, **N0)
    return aus


def blechkante_(g, Z, y):
    g.sweep('QGoldKante', [w_xz(*x) for x in Z], [(0, y), (.028, y), (.028, y + .045), (0, y + .045)], smooth=False, **N0)


def w_xz(s, d):
    """Westwand über ihr Südende hinaus"""
    return p(-d, s)


def giebel(g, w, q, sued):
    """Stirn der Westzeile; q rechnet u in die Lage auf der Wand um"""
    F = [(2.40, 3.90, (0, 1, 2, 3, 6), (2, 3)), (7.85, 8.60, (0, 1, 2), ()), (4.00, 5.50, (4, 5), ()), (9.75, 11.25, (4, 5, 6), ())] if sued else \
        [(2.55, 4.05, (0, 1, 2, 3), (2,)), (5.10, 6.60, (4, 5, 6), ()), (9.75, 11.25, (4, 5, 6), (5,))]
    ops = reihe(g, w, [(min(q(a), q(b)), max(q(a), q(b)), R, Z) for a, b, R, Z in F])
    T, S = ((.72, 2.15), (5.00, 5.75)) if sued else ((1.2, 2.65), (6.2, 6.95))
    a, b = sorted((q(T[0]), q(T[1])))
    tuer(g, w, a, b, -.50, 1.62)
    ops.append((a, b, -.50, 1.62))
    a, b = sorted((q(S[0]), q(S[1])))
    fenster(g, w, a, b, -.10, 1.72, bruest=False)
    ops.append((a, b, -.10, 1.72))
    # Umriss mit zwei Stufen
    for u0, u1, y0, y1 in ((0, 9.2, SO, KANTE), (9.2, 11.7, SO, Y2 + 1.05), (11.7, 13.95, SO, Y4 + 1.05)):
        a, b = sorted((q(u0), q(u1)))
        felder_(g, w, a, b, y0, y1, [(max(c, a), min(d, b), u, o) for c, d, u, o in ops if d > a and c < b])
        kappe(g, w, a, b, y1, yr=(DACH, Y2, Y4)[(0, 9.2, 11.7).index(u0)])
    if sued:
        for s in (.10,):
            fallrohr(g, w, s, 12.3, 22.85)
            fallrohr(g, w, s, -.55, 2.05)
        if not lmlib.GROB:
            for a, b in ((2.4, 4.6), (6.1, 11.3)):                                   # Handlauf am abfallenden Gehweg
                g.tube('QStahl', [f3(w, a, .10, .74 + .02 * a), f3(w, b, .10, .74 + .02 * b)], .022, 8, **N0)
                for i in range(int((b - a) / 1.1) + 1):
                    x = a + .15 + 1.1 * i
                    if x < b:
                        g.tube('QStahl', [f3(w, x, 0, .68 + .02 * x), f3(w, x, .10, .72 + .02 * x)], .010, 5, **N0)


def hofseite(g):
    hofwand(g, HOF_0, (0, 1), Y2 - .02, KANTE, balkone=BALKON_0, saat=2)
    hofwand(g, HOF_2, (2, 3), Y4 - .02, Y2, balkone=BALKON_2, saat=3)
    hofwand(g, HOF_4, (4, 5), HOF - .2, Y4, balkone=BALKON_4, saat=4)
    for P in (HOF_0,):
        for a, b in zip(P, P[1:]):
            kappe(g, W(a, b), 0, W(a, b).L, KANTE, yr=DACH)
    r = .28
    for P, y in ((HOF_2, Y2), (HOF_4, Y4)):                                          # Tröge enden vor den Giebeln
        Q = [(P[0][0], LA - 1.0)] + P[1:-1] + [(P[-1][0], 1.0)]
        terrassenrand(g, Q, y, saat=int(y))
        w = W((P[0][0], LA), (P[0][0], LA - 1.0))
        v = W((P[0][0], 1.0), (P[0][0], 0))
        for x in (w, v):
            g.rect(x, 0, x.L, y, y + 1.05, 0, 'QWeissputz', **ST2)
            kappe(g, x, 0, x.L, y + 1.05, yr=y)
    trennwaende(g, HOF_0, Y2, 2.45)
    trennwaende(g, HOF_2, Y4, 2.15)
    platz(g, 'QTerrasse', [(9.1, 0), (11.75, 0), (11.75, 25), (14.75, 25), (14.75, 57), (11.75, 57), (11.75, LA), (9.1, LA)], Y2)
    platz(g, 'QTerrasse', [(11.6, 0), (13.95, 0), (13.95, 20.7), (16.95, 20.7), (16.95, 61), (13.95, 61), (13.95, LA), (11.6, LA)], Y4)


def dach(g):
    platz(g, 'ZKies', [(.25, .25), (8.95, .25), (8.95, 28.65), (11.75, 28.65), (11.75, 53.15), (8.95, 53.15), (8.95, LA - .25), (.25, LA - .25)], DACH)
    dachaufbau(g, 7.7, 53.2, 1.35, 1.3, .9)
    for u, s in ((5.4, 14.5), (5.6, 37.5), (4.5, 63.5), (5.2, 20.5)):
        kuppel(g, u, s)
    for u, s, h in ((3.2, 11.0, .5), (6.5, 31.0, .6), (3.8, 43.0, .45), (7.5, 58.5, .5), (3.0, 70.0, .5), (6.1, 74.0, .7), (8.0, 45.5, .4)):
        luefter(g, u, s, h)
    for u, s in ((.4, .4), (.4, 26.5), (.4, 55.5), (.4, LA - .4), (8.8, LA - .4), (8.8, .4), (11.5, 41.0)):
        g.tube('ZEdelstahl', [p3(u, s, DACH), p3(u, s, DACH + 1.5)], .012, 5, **N0)


def kollision(g):
    K = [(9.2, 0, 0, 28.9), (12.0, 0, 28.9, 52.9), (9.2, 0, 52.9, LA)]
    for u, _, a, b in K:
        g.kol([p(0, a), p(0, b), p(u, b), p(u, a)], SO, KANTE)
    for P, y in (((9.2, 11.7, 14.7, 25.0, 57.0), Y2), ((11.7, 13.9, 16.9, 20.7, 61.0), Y4)):
        u0, u1, u2, a, b = P
        for x, c, d in ((u1, 0, a), (u2, a, b), (u1, b, LA)):
            g.kol([p(u0, c), p(u0, d), p(x, d), p(x, c)], SO, y)
    for s0, s1, *_ in TUERME:
        if s0 in EINGANG:
            g.kol([p(0, s0), p(-(VOR - .72), s0), p(-(VOR - .72), s1), p(0, s1)], SO, UNTEN)
            m = s0 + .73 if EINGANG[s0][1] == 'r' else s0 + .10
            g.kol([p(0, s0), p(-VOR, s0), p(-VOR, m), p(0, m)], SO, UNTEN)
    for s0, s1, a, b, ko, ku, r in TUERME:
        g.kol([p(0, s0), p(-VOR, s0), p(-VOR, s1), p(0, s1)], UNTEN, 22.6 if ko == 0 else etage(ko))


def bau():
    g = Geo()
    LAMPEN.clear()
    westfront(g)
    giebel(g, WS, lambda u: u, True)
    giebel(g, WN, lambda u: BR - u, False)
    hofseite(g)
    dach(g)
    kollision(g)
    return an_ort(g, MITTE)


def strahler():
    return lampen_ort(LAMPEN, MITTE)
