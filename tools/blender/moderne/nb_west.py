"""Marienstraße 7 und 9: Westzeile mit sechs Balkontürmen, runder Turm an der Nordwestecke, beide niedrigen Enden, Terrassen zum Hof"""
from nblib import *

MITTE = p(6.5, 31.7)
INFO = info('nb_west.glb', MITTE, ao_weite=6.0, teilhoehe=6.0, notes='Marienstraße 7 und 9, Westzeile')
LAMPEN = []

# (von, bis, Reihen, Reihen mit Behang)
FENSTER = [(4.73, 7.03, (0, 1, 4, 5, 6), (0, 5)), (4.73, 6.23, (2, 3), ()), (8.72, 11.0, (0, 1), (0,)), (8.72, 10.2, (2, 3), ()), (12.65, 14.2, (0, 1), (0, 1)),
           (11.88, 14.15, (2, 3, 6), (3,)), (11.93, 13.37, (4, 5), ()), (23.65, 25.13, range(7), (4,)), (26.87, 29.2, (0, 1), ()), (26.87, 28.4, (2, 3), ()),
           (30.87, 33.2, (0, 1), (1,)), (30.87, 32.4, (2, 3), ()), (35.7, 37.2, (0, 1), ()), (34.9, 37.2, (2, 3, 4, 5, 6), (3, 6)), (46.7, 48.25, (0, 1), (0,)),
           (47.2, 48.65, (2, 3, 4, 5, 6), (5,)), (49.9, 52.2, (0, 1), ()), (49.9, 51.4, (2, 3), ()), (54.55, 56.95, (0, 1, 2, 3), (1,)), (60.2, 62.5, (2, 3, 4, 5, 6), (2, 4))]
# von, bis, Öffnung von, bis, oberste Reihe (> 0: offene Terrasse), Balkontüren, Trennwand, Stütze
TUERME = [(7.96, 11.39, 8.80, 11.10, 3, [(9.3, 10.8)], None, None), (15.03, 22.95, 15.44, 22.30, 0, [(16.0, 17.5), (20.4, 21.9)], None, None),
          (26.26, 34.27, 26.86, 33.16, 3, [(27.0, 28.5), (30.9, 32.4)], 30.1, 28.85), (37.86, 45.70, 38.66, 45.31, 0, [(39.1, 40.6), (43.2, 44.7)], None, None),
          (49.30, 58.50, 49.88, 57.30, 3, [(50.2, 51.7), (54.8, 56.3)], 53.88, 55.67)]
AS, BS, RE = .12, .80, .85                                                           # Eckturm: Überstand vor der Nordfront, Länge dort, Halbmesser
BALKON_0 = [(0, 48.2, 53.4, 0), (0, 54.0, 57.9, 0), (0, 24.0, 29.4, 0), (0, 30.2, 36.0, 0), (0, 5.2, 11.0, 0)]
BALKON_2 = [(0, 57.2, 62.0, 2), (0, 48.0, 54.0, 2), (0, 31.0, 36.0, 2), (0, 25.0, 30.2, 2)]
BALKON_4 = [(0, 14.0, 19.6, 4), (0, 27.6, 33.0, 4), (0, 44.0, 50.0, 4)]


def w_xz(s, d):
    """Westwand über ihr Nordende hinaus"""
    return p(-d, s)


def treppe(g, w, S):
    """Treppenlauf und Podest hinter der Verglasung des Eingangs; S rechnet die Lage vom Pfeiler aus um"""
    n = 11
    for i in range(n):
        x0, x1 = an(S, 5.75 - .26 * i, 5.75 - .26 * (i + 1))
        y = -.30 + .172 * (i + 1)
        kasten(g, w, x0, x1, y - .172, y, -2.35, -1.15, 'QGranit', 'flrt', **ST2)
    a, b = (5.75, -.28), (5.75 - .26 * n, -.28 + .172 * n)
    for d in (-1.12, -2.37):                                                         # Wangen und Handlauf
        for z0, m in ((-.10, 'QWeissputz'), (.92, 'QStahl')):
            q = [f3(w, S(a[0]), d, a[1] + z0), f3(w, S(b[0]), d, b[1] + z0)]
            g.tube(m, q, .11 if m == 'QWeissputz' else .022, 6, **N0)
        for i in range(0, n, 2):
            x, y = S(a[0] - .26 * i - .13), a[1] + .172 * i
            g.tube('QStahl', [f3(w, x, d, y), f3(w, x, d, y + 1.0)], .010, 5, **N0)


def eingang(g, s, rechts, pf, tuer_, glas, nr):
    """Hauseingang unter einem breiten Turm: goldener Pfeiler in voller Tiefe des Turms bis zum Pflaster, innen daran die Briefkästen, dahinter
    die Goldtür und das verglaste Treppenhaus. s = Außenkante des Pfeilers, rechts: Er steht am rechten Ende; pf = Breite"""
    w = WW
    S = (lambda t: s - t) if rechts else (lambda t: s + t)
    aus = []
    a, b = an(S, 0, pf)
    g.rect(w, a, b, SO, UNTEN + .01, VOR, 'QGold', **N0)
    if lmlib.FLACH:
        for x0, x1 in (((a, 0), (a, VOR)), ((b, VOR), (b, 0))):
            v = Wand([w.xz(*x0), w.xz(*x1)])
            g.rect(v, 0, v.L, SO, UNTEN, 0, 'QGold', **N0)
        x0, x1 = an(S, *glas)
        g.scheibe_raum(w, x0, x1, -.45, 1.95, .03, 1)
        return []
    for x0, x1 in (((a, 0), (a, VOR)), ((b, VOR), (b, 0))):
        v = Wand([w.xz(*x0), w.xz(*x1)])
        uv(g, 'QGold', lambda: g.rect(v, 0, v.L, SO, UNTEN + .01, 0, 'QGold', **N0), 0, .98 / v.L * 2, UNTEN)
    if not lmlib.GROB:
        v = Wand([w.xz(a, 0), w.xz(a, VOR)]) if rechts else Wand([w.xz(b, VOR), w.xz(b, 0)])
        for i in range(3):                                                           # Briefkästen an der Innenseite des Pfeilers
            for j in range(9):
                x, y = v.L / 2 - .54 + .36 * i, -.02 + .185 * j
                kasten(g, v, x + .004, x + .356, y + .004, y + .181, 0, .028, 'QGoldKante', 'flrtb')
                g.rect(v, x + .05, x + .31, y + .125, y + .150, .030, 'QFuge', **N0)
    g.poly('QPlatten', [f3(w, x, d, -.47) for x, d in ((an(S, pf, 7.8)[0], 0), (an(S, pf, 7.8)[1], 0), (an(S, pf, 7.8)[1], VOR), (an(S, pf, 7.8)[0], VOR))], n=(0, 1, 0), **ST2)
    # Goldwand zwischen Pfeiler, Tür und Glas
    x0, x1 = an(S, pf - .02, tuer_[0])
    tafeln(g, w, [x0, (x0 + x1) / 2, x1], SO, UNTEN, .015)
    x0, x1 = an(S, tuer_[1], glas[0])
    g.rect(w, x0, x1, SO, UNTEN, .015, 'QGoldTafel', **N0)
    aus += [(*an(S, pf, glas[0]), SO, UNTEN), (*an(S, *glas), -.45, 1.95)]
    c, d = an(S, *tuer_)
    felder(g, w, c, d, SO, UNTEN, [(c + .05, d - .05, -.45, 1.92)], .015, 'QGoldTafel', **N0)
    leibung(g, w, c + .05, d - .05, -.45, 1.92, -.12, .015, 'QGoldKante', 'lrtb', **N0)
    g.rect(w, c + .05, d - .05, -.45, 1.92, -.12, 'QGoldTafel', **N0)
    if not lmlib.GROB:
        rahmen(g, w, c + .05, d - .05, -.45, 1.92, -.12, .07, .05, 'QGoldKante')
        x = (d - .20) if rechts else (c + .17)
        kasten(g, w, x, x + .03, .30, 1.25, -.04, -.01, 'QStahl', 'flrtb')
        m = sum(an(S, pf, tuer_[0])) / 2
        schrift(g, w, m, .95, .46, str(nr), .027, 'QZahl', dick=.15)
        kasten(g, w, m - .11, m + .11, .20, .78, .015, .035, 'QStahl', 'flrtb')      # Klingeltafel
        for i in range(7):
            for q in (-1, 1):
                kasten(g, w, m + q * .05 - .035, m + q * .05 + .035, .24 + .07 * i, .28 + .07 * i, .035, .042, 'QKappe', 'flrtb')
    # verglastes Treppenhaus
    x0, x1 = an(S, *glas)
    leibung(g, w, x0, x1, -.45, 1.95, -.14, 0, 'QGoldKante', 'lrtb', **N0)
    if lmlib.GROB:
        g.scheibe_raum(w, x0, x1, -.45, 1.95, -.14, 1)
        return aus
    X = np.linspace(x0, x1, 4 if x1 - x0 > 3 else 3)
    ri = himmel(w)
    for q in X:
        q = min(max(q, x0 + .03), x1 - .03)
        kasten(g, w, q - .03, q + .03, -.45, 1.95, -.20, -.08, 'QGoldKante', 'flr')
    for y in (-.42, 1.92):
        kasten(g, w, x0, x1, y - .03, y + .03, -.20, -.085, 'QGoldKante', 'ftb')
    for q0, q1 in zip(X, X[1:]):
        g.scheibe_klar(w, q0 + .03, q1 - .03, -.39, 1.89, -.14, ri)
    a, b, t, u, o = x0 - .25, x1 + .25, -3.0, -.40, 2.02
    B = Wand([w.xz(a, t), w.xz(b, t)])
    g.rect(B, 0, B.L, u, o, 0, 'QWeissputz', **ST2)
    for q0, q1 in (((a, -.22), (a, t)), ((b, t), (b, -.22))):
        v = Wand([w.xz(*q0), w.xz(*q1)])
        g.rect(v, 0, v.L, u, o, 0, 'QWeissputz', **ST2)
    for y, n in ((u, 1), (o, -1)):
        g.poly('QPlatten' if n > 0 else 'QWeissputz', [f3(w, x, d, y) for x, d in ((a, t), (b, t), (b, -.16), (a, -.16))], n=(0, n, 0), **ST2)
    if glas[1] > 6:
        treppe(g, w, S)
    for x in (x0 + .8, x1 - .8):
        g.lathe('QLeuchte', w.xz(x, -.9), [(0, o - .05), (.14, o - .045), (.15, o)], 14, **N0)
        LAMPEN.append((f3(w, x, -.9, o - .35), 22.0))
    x = S(tuer_[1] + .3)
    g.lathe('QLeuchte', w.xz(x, VOR / 2), [(0, UNTEN - .012), (.085, UNTEN - .010), (.09, UNTEN)], 14, **N0)
    LAMPEN.append((f3(w, x, VOR / 2, UNTEN - .3), 26.0))
    return aus


def eckturm(g):
    """Turm an der Nordwestecke mit runder Ecke, oben geschlossen, greift auf die Nordfront über"""
    s0, s1, r, a, b = -AS, 4.50, RE, .90, 3.98
    w, oben, R = WW, 16.81, range(2, 7)
    n = 3 if lmlib.FLACH else 5 if lmlib.GROB else 10
    B = [(s0 + r - r * math.cos(math.radians(90 * i / n)), VOR - r + r * math.sin(math.radians(90 * i / n))) for i in range(n + 1)]
    Z = [(0, -BS), (s0, -BS)] + B + [(s1, VOR), (s1, 0)]
    ops = [(a, b, *hell(k)) for k in R]
    l = s1 - s0 - r
    k_ = round(l / .98)
    uv(g, 'QGold', lambda: felder(g, w, s0 + r, s1, UNTEN, oben, [] if lmlib.FLACH else ops, VOR, 'QGold', **N0), s0 + r, k_ * .98 / l, UNTEN)
    seite = [Wand([w_xz(*x), w_xz(*y)]) for x, y in ((Z[0], Z[1]), (Z[1], Z[2]), (Z[-2], Z[-1]))]
    for v in seite:
        uv(g, 'QGold', lambda: g.rect(v, 0, v.L, UNTEN, oben, 0, 'QGold', **N0), v.L / 2 - .98, 1.0, UNTEN)
    c = Wand([w_xz(*x) for x in B], glatt=True, ds=.25)
    uv(g, 'QGold', lambda: g.rect(c, 0, c.L, UNTEN, oben, 0, 'QGold', **N0), 0, 2 * .98 / c.L, UNTEN)
    f = lambda y: [(w_xz(*x)[0], float(y), w_xz(*x)[1]) for x in Z + [(0, 0)]]
    g.poly('QGold', f(UNTEN), n=(0, -1, 0), **N0)
    g.poly('QBlech', f(oben), n=(0, 1, 0), **ST2)
    if lmlib.FLACH:
        for o in ops:
            g.rect(w, *o, VOR + .03, 'QLoch', **N0)
        return []
    if not lmlib.GROB:
        g.sweep('QGoldKante', [w_xz(*x) for x in Z], [(0, oben - .06), (.03, oben - .06), (.03, oben + .02), (-.05, oben + .02)], smooth=False, **N0)
    E = [(.02, 0), (.02, VOR - r)] + [(s0 + r - (r - .07) * math.cos(math.radians(90 * i / n)), VOR - r + (r - .07) * math.sin(math.radians(90 * i / n))) for i in range(1, n + 1)] + [(s1 - .07, VOR - .07), (s1 - .07, 0)]
    e = lambda y: [(w_xz(*x)[0], float(y), w_xz(*x)[1]) for x in E]
    aus = []
    for k in R:
        y, (u, o) = etage(k), hell(k)
        g.poly('QBeton', e(y), n=(0, 1, 0), **ST2)
        g.poly('QPutz', e(y + STOCK - .22), n=(0, -1, 0), **ST2)
        aus.append((1.5, 3.0, y + .02, y + 2.15))
        fenster(g, w, 1.5, 3.0, y + .02, y + 2.15, bruest=False)
        if lmlib.GROB:
            continue
        leibung(g, w, a, b, u, o, VOR - .075, VOR, 'QGoldKante', 'lrtb', **N0)
        g.sweep('QGoldKante', [w_xz(*x) for x in Z], [(0, o), (.028, o), (.028, o + .045), (0, o + .045)], smooth=False, **N0)
        for q in (u,) + ((UNTEN + .85,) if k == 6 else ()):
            for x0, x1 in ((s0 + r, a), (b, s1)) if q == u else ((s0 + r, s1),):
                fuge(g, w, x0, x1, q, VOR)
            for v in seite:
                fuge(g, v, 0, v.L, q, 0)
            g.rect(c, 0, c.L, q - .003, q + .003, .0015, 'QFuge', **N0)
        g.lathe('QLeuchte' if k == 4 else 'QLampe', w.xz(3.4, .5), [(0, y + STOCK - .31), (.11, y + STOCK - .30), (.13, y + STOCK - .22)], 12, **N0)
    return aus


def westfront(g):
    w = WW
    ops = reihe(g, w, FENSTER)
    for i, (s0, s1, a, b, ko, T, wand, st) in enumerate(TUERME):
        ops += turm(g, w, s0, s1, a, b, ko, 6, UNTEN, saat=i + 60, tueren=T)
        if lmlib.FLACH:
            continue
        for x, m in ((wand, .09), (st, .06)):
            if x is None:
                continue
            for k in range(ko, 7):
                y = etage(k)
                h = 1.95 if k == ko else STOCK - .22
                if k == ko and x == st:
                    continue
                if lmlib.GROB and x == st:
                    continue
                kasten(g, w, x - m, x + m, y, y + h, 0 if x == wand else VOR - .22, VOR - .08, 'QWeissputz', 'flrt' if k == ko else 'flr', **ST2)
    ops += eckturm(g)
    ops += eingang(g, 22.95, True, .65, (1.65, 2.55), (2.65, 6.35), 7)
    ops += eingang(g, 37.86, False, .80, (1.55, 2.62), (3.15, 5.95), 9)
    for a, b, t in ((4.70, 6.15, 2), (11.80, 13.35, 2), (15.45, 16.55, 1), (24.05, 25.10, 1), (55.05, 56.90, 2), (60.50, 61.60, 1)):
        tuer(g, w, a, b, -.55, 1.85, teilung=t)
        ops.append((a, b, -.55, 1.85))
    for a, b in ((2.35, 3.10), (8.65, 9.35), (46.50, 47.30), (51.70, 52.20)):
        fenster(g, w, a, b, -.32, 1.80, bruest=False)
        ops.append((a, b, -.32, 1.80))
    for a, b, y in ((0, S0, NIEDER), (S0, S1, KANTE), (S1, LA, NIEDER)):
        putz(g, w, a, b, SO, y, ops)
        kappe(g, w, a, b, y, yr=DACH if y == KANTE else Y2)
    lueftung(g, w, 59.20, 59.55, 1.35, 1.80)
    # Fallrohre: ein Paar in einem dunklen Schlitz durch alle Geschosse, ein Paar am niedrigen Südende, die übrigen unter den Türmen
    if not lmlib.FLACH:
        g.rect(w, 7.38, 7.80, -.55, 22.9, .004, 'QFuge', **N0)
    for s, y0, y1 in ((7.49, -.55, 22.85), (7.69, -.55, 22.85), (58.62, -.55, 17.2), (58.80, -.55, 17.2), (30.20, -.55, UNTEN), (45.20, -.55, UNTEN), (45.40, -.55, UNTEN), (45.60, -.55, UNTEN), (10.95, -.55, UNTEN)):
        fallrohr(g, w, s, y0, y1)
    if lmlib.GROB:
        return
    for s in (26.9, 28.1, 31.3, 32.5, 50.1, 51.3, 53.0, 54.2):                       # Fahrradbügel unter den Türmen
        a, b = f3(w, s - .22, .45, 0), f3(w, s + .30, 1.05, 0)
        for x, _, z in (a, b):
            v = Wand([(x - .03 * w.t[0][0], z - .03 * w.t[0][1]), (x + .03 * w.t[0][0], z + .03 * w.t[0][1])])
            kasten(g, v, 0, .06, -.62, .32, -.01, .01, 'QStahlD', 'flr')
        g.tube('QStahlD', [(a[0], .30, a[2]), (b[0], .30, b[2])], .026, 4, **N0)
    for s in (18.6, 42.0):
        kasten(g, w, s, s + 1.9, SO, -.40, VOR + .05, VOR + 1.0, 'QGranit', 'flrt', **ST2)
        kasten(g, w, s + .13, s + 1.77, -.42, -.392, VOR + .07, VOR + .90, 'QRost', 't', **N0)


def nordende(g):
    """Nordfront bis u = 9,3 und der zurückgesetzte Giebel darüber"""
    w, q = WN, lambda u: BR - u
    F = [(1.60, 3.92, (2, 3, 4, 5, 6), (3, 4, 6)), (5.60, 7.10, (2, 3), (3,)), (6.30, 7.85, (4, 5), (4,)), (5.50, 7.30, (6,), (6,))]
    ops = reihe(g, w, [(*an(q, a, b), R, Z) for a, b, R, Z in F])
    a, b = an(q, 0, 9.30)
    putz(g, w, a, b, SO, NIEDER, ops)
    kappe(g, w, a, b, NIEDER, yr=Y2)
    for u in (.35, .55):
        fallrohr(g, w, q(u), -.55, UNTEN)
    v = W((9.30, S0), (0, S0))
    ops = reihe(g, v, [(1.30, 3.75, (0, 1), (0,))])
    felder_(g, v, 0, 9.30, Y2, KANTE, ops)
    kappe(g, v, 0, 9.30, KANTE, yr=DACH)
    platz(g, 'QTerrasse', [(.3, .3), (9.30, .3), (9.30, S0), (.3, S0)], Y2)


def suedende(g):
    """Südfront bis zur zweiten Stufe und der zurückgesetzte Giebel darüber"""
    w = WS
    ops = reihe(g, w, [(8.33, 9.93, (2, 3), (3,)), (5.13, 6.73, (4, 5, 6), (5,)), (10.0, 11.6, (4, 5, 6), ()), (12.5, 14.05, (6,), ())])
    for a, b, y, yr in ((0, 12.30, NIEDER, Y2), (12.30, 15.40, Y4 + 1.05, Y4)):
        putz(g, w, a, b, SO, y, ops)
        kappe(g, w, a, b, y, yr=yr)
    v = W((0, S1), (9.30, S1))
    ops = reihe(g, v, [(1.64, 3.83, (0, 1), ()), (4.75, 7.05, (0, 1), (0,))])
    felder_(g, v, 0, 9.30, Y2, KANTE, ops)
    kappe(g, v, 0, 9.30, KANTE, yr=DACH)
    platz(g, 'QTerrasse', [(.3, S1), (9.30, S1), (9.30, LA - .3), (.3, LA - .3)], Y2)
    for s in (.12,):
        fallrohr(g, w, s, -.55, 17.2)


def hofseite(g):
    hofzug(g, WEST_0, (0, 1), Y2 - .02, KANTE, saat=21, balkone=BALKON_0)
    hofzug(g, KANTE_2[:2], (2, 3), Y4 - .02, Y2, saat=22, balkone=BALKON_2)
    hofzug(g, KANTE_2[1:3], (2,), Y3 - .02, Y2, saat=23)
    hofzug(g, KANTE_4[:2], (4, 5), HOF - .2, Y4, saat=24, balkone=BALKON_4)
    w = W(*WEST_0)
    kappe(g, w, 0, w.L, KANTE, yr=DACH)
    for u, s0, y in ((12.30, 8.7, Y2), (15.40, 12.6, Y4)):                           # Tröge enden vor der Südfront, dort schließt die Brüstung
        terrassenrand(g, [(u, LA - 1.0), (u, s0)], y, saat=int(y) + 7)
        v = W((u, LA), (u, LA - 1.0))
        g.rect(v, 0, v.L, y, y + 1.05, 0, 'QWeissputz', **ST2)
        kappe(g, v, 0, v.L, y + 1.05, yr=y)
    scheiben(g, *WEST_0, Y2, 2.5, 8)
    scheiben(g, (12.30, LA), (12.30, 12.9), Y4, 2.6, 8)
    platz(g, 'QTerrasse', [(9.25, .3), (12.33, .3), (12.33, LA - .3), (9.25, LA - .3)], Y2)
    platz(g, 'QTerrasse', [(12.25, 12.55), (15.43, 12.55), (15.43, LA - .3), (12.25, LA - .3)], Y4)


def dach(g):
    platz(g, 'ZKies', [(.25, S0 + .25), (9.05, S0 + .25), (9.05, S1 - .25), (.25, S1 - .25)], DACH)
    for s in (17.0, 43.0):
        dachaufbau(g, 7.4, s, .85, 1.4, 1.1)
    for u, s in ((4.6, 12.5), (5.0, 24.0), (4.4, 34.5), (5.2, 51.0)):
        kuppel(g, u, s)
    for u, s, h in ((3.0, 8.0, .5), (6.6, 21.5, .6), (3.2, 29.0, .45), (6.8, 37.5, .5), (3.1, 47.5, .5), (6.4, 55.0, .6)):
        luefter(g, u, s, h)
    for u, s in ((.45, S0 + .45), (.45, 31.0), (.45, S1 - .45), (8.85, S0 + .45), (8.85, S1 - .45)):
        g.tube('ZEdelstahl', [p3(u, s, DACH), p3(u, s, DACH + 1.5)], .012, 5, **N0)


def kollision(g):
    f = lambda u0, u1, a, b, y0, y1: g.kol([p(u0, a), p(u0, b), p(u1, b), p(u1, a)], y0, y1)
    f(0, 9.30, S0, S1, SO, KANTE)
    f(0, 9.30, 0, S0, SO, Y2)
    f(0, 9.30, S1, LA, SO, Y2)
    f(9.30, 12.30, 0, LA, SO, Y2)
    f(12.30, 15.40, 0, LA, SO, Y4)
    for s0, s1, _, _, ko, *_ in TUERME:
        f(-VOR, 0, s0, s1, UNTEN, 22.6 if ko == 0 else etage(ko))
    f(-VOR, 0, 0, 4.5, UNTEN, 16.8)
    f(-VOR, 0, 22.30, 22.95, SO, UNTEN)
    f(-VOR, 0, 37.86, 38.66, SO, UNTEN)


def bau():
    g = Geo()
    LAMPEN.clear()
    westfront(g)
    nordende(g)
    suedende(g)
    hofseite(g)
    dach(g)
    kollision(g)
    return an_ort(g, MITTE)


def strahler():
    return lampen_ort(LAMPEN, MITTE)
