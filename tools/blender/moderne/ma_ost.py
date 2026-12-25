"""Wallstraße 10, 12, 14: Ostzeile mit sechs Balkontürmen, Ladengeschoss in Gold, die beiden Zwischenbauten mit den Garagen und der Gartenhof"""
from malib import *

MITTE = p(34.0, 41.1)
INFO = info('ma_ost.glb', MITTE, ao_weite=6.0, teilhoehe=6.0, notes='Wallstraße 10 bis 14, Ostzeile, Zwischenbauten und Hof')
LAMPEN = []

R5 = range(6)
UNTEN = 4.10
# von, bis (von Norden), oberste und unterste Reihe, Unterkante; die beiden Ecktürme beginnen zwei Geschosse höher
TUERME = [(0.0, 3.9, 1, 3, UNTEN + 2 * STOCK), (8.5, 12.7, 1, 5, UNTEN), (26.2, 32.8, 1, 5, UNTEN), (50.1, 55.9, 1, 5, UNTEN), (70.3, 74.0, 1, 5, UNTEN), (78.9, LA, 1, 3, UNTEN + 2 * STOCK)]
FENSTER = [(1.2, 2.7, (0, 1, 4, 5), (4,)), (5.45, 6.95, R5, (2,)), (9.85, 11.35, (0, 1), ()), (14.2, 15.7, R5, (0,)), (17.6, 18.35, R5, ()), (20.4, 21.9, R5, (3, 5)), (23.7, 25.2, R5, ()),
           (26.9, 28.4, (0, 1), ()), (30.6, 32.1, (0, 1), (0,)), (34.4, 35.9, R5, (1,)), (37.9, 39.4, R5, ()), (41.2, 41.95, R5, (2,)), (44.2, 45.7, R5, (4,)), (47.3, 48.8, R5, ()),
           (50.7, 52.2, (0, 1), ()), (53.8, 55.3, (0, 1), ()), (57.4, 58.9, R5, (0, 3)), (60.6, 62.1, R5, ()), (64.4, 65.15, R5, ()), (67.4, 68.9, R5, (2,)), (71.4, 72.9, (0, 1), ()),
           (75.45, 76.95, (0, 1, 2, 3), (1,)), (75.45, 76.2, (4, 5), ()), (78.0, 79.5, (4, 5), (4,)), (79.8, 81.3, (0, 1), ())]
EINGANG = [(14.1, 20.6, 10), (37.5, 43.9, 12), (61.4, 68.1, 14)]
# Schaufenster im Erdgeschoss: von, bis, Zahl der Felder, Nummern der Türen
LAEDEN = [(.95, 3.3, 2, ()), (4.3, 8.4, 3, ()), (9.4, 13.2, 3, (1,)), (21.6, 25.4, 3, ()), (26.6, 31.2, 3, ()), (32.3, 36.4, 3, (0,)), (45.0, 48.9, 3, ()), (50.0, 53.9, 3, (2,)), (55.0, 58.2, 2, ()), (59.2, 60.5, 1, ()),
          (73.1, 74.6, 1, (0,)), (75.6, 76.35, 1, ())]
HOF_0 = [(33.2, 0), (33.2, 18.4), (36.0, 18.4), (36.0, 63.9), (33.2, 63.9), (33.2, LA)]
HOF_2 = [(30.3, 0), (30.3, 21.5), (33.2, 21.5), (33.2, 60.0), (30.3, 60.0), (30.3, LA)]
HOF_4 = [(27.6, 0), (27.6, 26.5), (30.3, 26.5), (30.3, 55.7), (27.6, 55.7), (27.6, LA)]
Y2, Y4 = etage(1) + .16, etage(3) + .14
BALKON_0 = [(.3, 9.9, 0), (15.9, 17.6, 0), (25.0, 33.0, 0), (47.9, 57.2, 0), (71.2, 81.8, 0)]
BALKON_2 = [(.4, 2.9, 2), (5.0, 10.6, 2), (16.8, 21.3, 2), (25.4, 33.9, 2), (41.0, 45.0, 2), (48.2, 56.9, 2), (60.4, 65.0, 2), (71.8, 76.2, 2), (78.9, 81.8, 2)]
BALKON_4 = [(2.6, 10.0, 4), (16.9, 24.0, 4), (28.0, 33.8, 4), (42.0, 45.2, 4), (48.0, 55.2, 4), (60.0, 64.9, 4), (71.0, 81.8, 4)]
LINK = 6.40


def q(s):
    return LA - s


def haustuer(g, s0, s1, nr):
    """zurückgesetzter Hauseingang unter goldenem Sturz"""
    w, a, b, o, t = WO, q(s1), q(s0), 3.30, -1.50
    if lmlib.FLACH:
        g.rect(w, a, b, SO, EG, 0, 'QGoldTafel', **N0)
        g.rect(w, a, b, -.6, o, .03, 'QLoch', **N0)
        return
    tafeln(g, w, list(np.linspace(a, b, 6)), o, EG, .015)
    leibung(g, w, a, b, SO, o, t, .015, 'QGoldTafel', 'lrt', **N0)
    g.poly('QPlatten', [f3(w, s, d, -.34) for s, d in ((a, t), (b, t), (b, .3), (a, .3))], n=(0, 1, 0), **ST2)
    T = [(a + 1.9, a + 3.0), (a + 3.2, a + 4.3)]
    tafeln(g, w, [a, a + .95, T[0][0] - .08], SO, o, t, quer=2.3)
    tafeln(g, w, [T[1][1] + .08, (T[1][1] + b) / 2, b], SO, o, t, quer=2.3)
    felder(g, w, T[0][0] - .08, T[1][1] + .08, SO, o, [(c, d, -.33, 2.25) for c, d in T], t, 'QGoldTafel', **N0)
    for c, d in T:
        leibung(g, w, c, d, -.33, 2.25, t - .10, t, 'QGoldKante', 'lrtb', **N0)
        g.scheibe_raum(w, c, d, -.33, 2.25, t - .10, 1)
        if not lmlib.GROB:
            rahmen(g, w, c, d, -.33, 2.25, t - .10, .075, .06, 'QGoldKante')
            kasten(g, w, d - .16, d - .13, .40, 1.30, t - .02, t + .01, 'QStahl', 'flrtb')
    if lmlib.GROB:
        return
    v = Wand([w.xz(0, t), w.xz(w.L, t)])
    schrift(g, v, (T[1][1] + b) / 2 + .1, 1.35, .62, str(nr), .012, 'QZahl', dick=.15)
    kasten(g, v, a + 1.45, a + 1.75, .60, 1.45, 0, .02, 'QStahl', 'flrtb')
    for i in range(9):
        for j in (-1, 1):
            kasten(g, v, a + 1.60 + j * .07 - .035, a + 1.60 + j * .07 + .035, .68 + .07 * i, .72 + .07 * i, .02, .028, 'QKappe', 'flrtb')
    for i in range(4):
        for j in range(6):
            x, y = T[1][1] + .4 + .33 * i, -.10 + .22 * j
            kasten(g, v, x + .004, x + .326, y + .004, y + .216, 0, .03, 'QGoldKante', 'flrtb')
            g.rect(v, x + .05, x + .28, y + .155, y + .185, .032, 'QFuge', **N0)
    for x in (a + 1.2, (a + b) / 2, b - 1.2):
        g.lathe('QLeuchte', w.xz(x, t / 2), [(0, o - .012), (.085, o - .010), (.09, o)], 14, **N0)
        LAMPEN.append((f3(w, x, t / 2, o - .3), 24.0))


def ladenzone(g, w, a, b, L, saat, fuss=-.28, oben=EG):
    """Goldsockel zwischen a und b mit den Schaufenstern L [(von, bis, Pfostenlagen, Türen)]"""
    L = sorted(L)
    a, b = a - (.015 if a < .01 else 0), b + (.015 if b > w.L - .01 else 0)          # an den Hausecken stoßen die Bleche zusammen
    x = a
    for i, (c, d, X, T) in enumerate(L + [(b, b, None, None)]):
        if c - x > .02:
            n = max(1, round((c - x) / 1.15))
            tafeln(g, w, list(np.linspace(x, c, n + 1)), SO, oben, .015)
        if X is None:
            break
        g.rect(w, c, d, SO, fuss, .015, 'QGoldTafel', **N0)
        laden(g, w, c, d, X, fuss, oben - .02, tueren=T, saat=saat + i, art='waren' if i % 3 else 'cafe', lampen=LAMPEN)
        x = d
    g.rect(w, a, b, oben - .02, oben, .015, 'QGoldTafel', **N0)
    if not lmlib.GROB:
        wangen(g, w, a, b, oben - .1, oben, 0, .015, 'QGoldKante', 't', **N0)
        g.rect(w, a, b, oben, oben + .012, .002, 'QFuge', **N0)


def ostfront(g):
    w = WO
    ops = reihe(g, w, [(q(b), q(a), R, Z) for a, b, R, Z in FENSTER])
    for i, (s0, s1, ko, ku, u) in enumerate(TUERME):
        a, b = q(s1), q(s0)
        T = [(a + .70, a + 2.15), (b - 2.15, b - .70)] if b - a > 5 else None
        ops += turm(g, w, a, b, a + .72, b - .72, ko, ku, u, saat=40 + i, tueren=T)
    felder_(g, w, 0, LA, EG, KANTE, ops)
    kappe(g, w, 0, LA, KANTE, yr=DACH)
    X = [0.0] + [q(v) for s0, s1, _ in EINGANG[::-1] for v in (s1, s0)] + [LA]
    for a, b in zip(X[::2], X[1::2]):
        L = []
        for c, d, n, T in LAEDEN:
            if q(d) >= a - .01 and q(c) <= b + .01:
                L.append((q(d), q(c), list(np.linspace(q(d), q(c), n + 1)), T))
        ladenzone(g, w, a, b, L, int(a) + 5)
    for s0, s1, nr in EINGANG:
        haustuer(g, s0, s1, nr)
    for s in (68.5, 44.3, 21.0):
        fallrohr(g, w, q(s), -.55, 4.0, .10)
    fallrohr(g, w, .12, -.55, 10.6, .10)
    for s in (24.9 + 1.0, 49.6, 7.6):
        fallrohr(g, w, q(s), EG + .1, 22.85)
    if lmlib.GROB:
        return
    # Ausleger ohne Marke neben der Ladentür, Lichtschächte im Gehweg
    s = q(74.85)
    kasten(g, w, s, s + .16, 2.55, 3.65, .10, .85, 'QStahlD', 'flrtb')
    for v in (Wand([w.xz(s, .12), w.xz(s, .83)]), Wand([w.xz(s + .16, .83), w.xz(s + .16, .12)])):
        g.rect(v, .03, v.L - .03, 2.58, 3.62, .004, 'QSchild', **N0)
        schrift(g, v, v.L / 2, 2.95, .32, 'M', .008, 'QSchildD', dick=.18)
    for a, b in ((.7, 5.5), (LA - 8.0, LA - 4.6), (LA - 36.0, LA - 32.8)):
        g.poly('QRost', [f3(w, x, d, -.345) for x, d in ((a, .02), (b, .02), (b, .75), (a, .75))], n=(0, 1, 0), **N0)


def giebel(g, w, u, sued):
    """Stirn der Ostzeile und Zwischenbau; u rechnet die Hauskoordinate in die Lage auf der Wand um"""
    m = lambda L: [(min(u(a), u(b)), max(u(a), u(b)), *r) for a, b, *r in L]
    F = [(31.3, 32.8, (2, 3, 4, 5), (3,)), (36.4, 37.15, (0, 1, 2, 3), ()), (39.0, 40.5, (4, 5), (5,)), (41.9, 43.4, (0, 1, 2, 3), (2,)), (42.9, 43.65, (4, 5), ())]
    if not sued:
        F = [(31.3, 32.8, (2, 3, 4, 5), (4,)), (38.4, 39.9, (4, 5), ()), (40.9, 42.4, (0, 1, 2, 3), (0,))]
    ops = reihe(g, w, m(F))
    for u0, u1, y1, yr in ((33.2, BR, KANTE, DACH), (30.3, 33.2, Y2 + 1.05, Y2), (28.1, 30.3, Y4 + 1.05, Y4)):
        a, b = sorted((u(u0), u(u1)))
        felder_(g, w, a, b, EG, y1, [(max(c, a), min(d, b), x, o) for c, d, x, o in ops if d > a and c < b])
        kappe(g, w, a, b, y1, yr=yr)
    # Zwischenbau bis zur Stufe
    a, b = sorted((u(27.6), u(28.1)))
    tore = [(13.95, 19.9), (21.7, 28.1)] if sued else []
    if sued:
        T = [(*sorted((u(c), u(d))), SO, 4.12) for c, d in tore]
        felder(g, w, a, b, SO, Y4 + 1.05, T, 0, 'QPutz', **ST2)
        kappe(g, w, a, b, Y4 + 1.05, yr=Y4)
        c, d = sorted((u(13.95), u(27.6)))
        felder(g, w, c, d, SO, LINK, T + [(*sorted((u(19.9), u(21.7))), SO, EG)], 0, 'QPutz', **ST2)
        for i, (x0, x1) in enumerate(tore):
            tor(g, w, *sorted((u(x0), u(x1))), SO, 4.12, wange=(('QPutz', 'QGoldTafel'), ('QGoldTafel', 'QGoldTafel'))[i], lampen=LAMPEN)
        tafeln(g, w, [u(19.9), u(21.7)], SO, EG, .015, quer=2.3)
    else:
        felder(g, w, a, b, SO, Y4 + 1.05, [], 0, 'QPutz', **ST2)
        kappe(g, w, a, b, Y4 + 1.05, yr=Y4)
        c, d = sorted((u(13.95), u(27.6)))
        G = m([(15.0, 18.6, 1.2, 3.4), (22.4, 26.0, 1.2, 3.4)])
        t = m([(19.8, 21.2, -.45, 2.0)])[0]
        felder_(g, w, c, d, SO, LINK, G + [t])
        for x0, x1, y0, y1 in G:                                                     # Zuluft der Garage
            if lmlib.GROB:
                g.rect(w, x0, x1, y0, y1, .01, 'QStahlD', **N0)
                continue
            leibung(g, w, x0, x1, y0, y1, -.14, 0, 'QPutz', 'lrtb', **ST2)
            v = Wand([w.xz(0, -.12), w.xz(w.L, -.12)])
            lueftung(g, v, x0, x1, y0, y1, 'QStahlD')
        tuer(g, w, *t, teilung=2)
    kappe(g, w, c, d, LINK, yr=HOF)
    # Ladenzone unter dem Giebel
    if sued:
        L = [(31.6, 33.1, [31.6, 33.1], (0,)), (34.0, 38.1, [34.0, 35.0, 36.55, 38.1], ()), (39.0, 40.6, [39.0, 40.6], ()), (42.0, 43.9, [42.0, 43.9], ())]
    else:
        L = [(30.6, 34.6, [30.6, 32.6, 34.6], ()), (36.0, 40.0, [36.0, 37.35, 38.7, 40.0], (1,)), (41.6, 43.9, [41.6, 43.9], ())]
    Q = []
    for x0, x1, X, T in L:
        x0, x1 = sorted((u(x0), u(x1)))
        Q.append((x0, x1, sorted(u(x) for x in X), T))
    ladenzone(g, w, *sorted((u(28.1), u(BR))), Q, 70 if sued else 90)
    if not sued:
        fallrohr(g, w, u(35.3), -.55, 22.85)
        return
    if not lmlib.FLACH:
        for x in (41.15, 41.42):
            fallrohr(g, w, u(x), -.55, 22.85, .10, .055)
    if lmlib.GROB:
        return
    lueftung(g, Wand([w.xz(0, .017), w.xz(w.L, .017)]), u(29.75), u(30.6), -.25, 2.26, 'QGoldKante')
    # Schriftzug ohne Marke am Rahmen des großen Fensters
    kasten(g, w, 34.05, 38.05, 2.42, 2.98, .06, .16, 'QStahlD', 'flrtb')
    schrift(g, w, 36.05, 2.52, .34, 'MARKT', .165, 'QSchrift', dick=.17)
    kasten(g, w, 35.12 + 3.1, 35.12 + 3.5, .05, .50, .015, .03, 'QStahl', 'flrtb')


def hofseite(g):
    hofwand(g, HOF_0, (0, 1), Y2 - .02, KANTE, balkone=BALKON_0, saat=11)
    hofwand(g, HOF_2, (2, 3), Y4 - .02, Y2, balkone=BALKON_2, saat=12)
    hofwand(g, HOF_4, (4, 5), HOF - .2, Y4, balkone=BALKON_4, saat=13)
    for a, b in zip(HOF_0, HOF_0[1:]):
        kappe(g, W(a, b), 0, W(a, b).L, KANTE, yr=DACH)
    for P, y in ((HOF_2, Y2), (HOF_4, Y4)):
        terrassenrand(g, [(P[0][0], 1.0)] + P[1:-1] + [(P[-1][0], LA - 1.0)], y, saat=int(y) + 50)
        for x in (W((P[0][0], 0), (P[0][0], 1.0)), W((P[0][0], LA - 1.0), (P[0][0], LA))):
            g.rect(x, 0, x.L, y, y + 1.05, 0, 'QWeissputz', **ST2)
            kappe(g, x, 0, x.L, y + 1.05, yr=y)
    trennwaende(g, HOF_0, Y2, 2.45)
    trennwaende(g, HOF_2, Y4, 2.15)
    platz(g, 'QTerrasse', [(33.3, 0), (30.25, 0), (30.25, 21.5), (33.15, 21.5), (33.15, 60), (30.25, 60), (30.25, LA), (33.3, LA), (36.1, LA - .3), (36.1, .3)], Y2)
    platz(g, 'QTerrasse', [(30.4, 0), (27.55, 0), (27.55, 26.5), (30.25, 26.5), (30.25, 55.7), (27.55, 55.7), (27.55, LA), (30.4, LA), (33.3, LA - .3), (33.3, .3)], Y4)


def dach(g):
    platz(g, 'ZKies', [(33.45, .25), (BR - .25, .25), (BR - .25, LA - .25), (33.45, LA - .25), (33.45, 63.65), (36.25, 63.65), (36.25, 18.65), (33.45, 18.65)], DACH)
    for s0, s1, h in ((2.6, 10.6, 1.2), (69.2, 78.8, 1.35)):                         # Reihen von Lüftungshauben
        n = int((s1 - s0) / 1.25)
        for i in range(n):
            s = s0 + (s1 - s0) * (i + .5) / n
            dachaufbau(g, 39.0, s, h * (1 if i % 3 else 1.25), .45, .42)
    for u, s in ((39.5, 15.2), (41.0, 34.0), (40.5, 47.0), (39.2, 60.5)):
        kuppel(g, u, s)
    for u, s, h in ((42.5, 21.0, .5), (38.4, 27.5, .6), (42.0, 40.0, .45), (38.6, 53.0, .5), (42.8, 58.0, .5), (42.0, 66.0, .6)):
        luefter(g, u, s, h)
    for u, s in ((BR - .4, .4), (BR - .4, 27.0), (BR - .4, 55.0), (BR - .4, LA - .4), (33.7, LA - .4), (33.7, .4), (36.5, 41.0)):
        g.tube('ZEdelstahl', [p3(u, s, DACH), p3(u, s, DACH + 1.5)], .012, 5, **N0)


def luft(x, z):
    """Lage aus dem Luftbild (Bildpunkte des Ausschnitts) in Hauskoordinaten; der Hof liegt 5,8 m über der Straße und ist im Bild versetzt"""
    d = np.array([185 + x / 14 - .08, 112 + z / 14 + 1.06]) - O_
    return float(d @ EU), float(d @ ES)


def hof(g):
    z = random.Random(5)
    platz(g, 'QRasen', [(13.8, .2), (27.7, .2), (27.7, 26.5), (30.4, 26.5), (30.4, 55.7), (27.7, 55.7), (27.7, LA - .2), (13.8, LA - .2), (13.8, 61), (16.8, 61), (16.8, 20.7), (13.8, 20.7)], HOF)
    sand = [luft(*x) for x in ((362, 335), (372, 315), (392, 308), (440, 332), (455, 358), (462, 470), (450, 490), (430, 500), (408, 492), (396, 468))]
    platz(g, 'QSand', sand, HOF + .03)
    beete = [((372, 247), 2.0), ((425, 312), 1.9), ((515, 580), 2.0), ((483, 680), 1.9), ((540, 810), 2.4), ((567, 908), 2.0), ((535, 1040), 2.0)]
    for x, r, m, h in [(luft(*c), r, 'QErde', .42) for c, r in beete] + [(luft(435, 473), 1.7, 'QGummi', .05)]:
        c = p(*x)
        if lmlib.FLACH:
            g.lathe(m, c, [(r, HOF), (r, HOF + h), (0, HOF + h)], 10, **N0)
            continue
        g.lathe('QStahlD' if h > .1 else 'QKappe', c, [(r, HOF - .05), (r, HOF + h), (r - .06, HOF + h), (r - .06, HOF + h - .10)], 28, **N0)
        g.lathe(m, c, [(r - .05, HOF + h - .08 if h > .1 else HOF + h), (0, HOF + h - (.04 if h > .1 else -.02))], 28, **N0)
        if h > .1:
            for _ in range(7):
                a, k = z.uniform(0, 6.28), r * .62 * math.sqrt(z.random())
                bueschel(g, x[0] + k * math.cos(a), x[1] + k * math.sin(a), HOF + h - .05, .55, z.uniform(.4, .8), 60, z)
    for u, s, h in ((22.7, 76.2, 4.2), (20.4, 63.4, 3.9), (21.7, 38.1, 4.6), (23.5, 53.8, 5.8), (23.3, 11.8, 4.0), (20.7, 5.1, 3.0), (21.3, 68.7, 3.2), (23.6, 38.6, 3.0)):
        baum(g, u, s, HOF, h, h * .36, z)
    # Mietergärten: Platten vor den Wohnungen, dahinter Hecken
    for P, vor in ((((13.9, LA), (13.9, 61.0)), 2.3), (((16.9, 61.0), (16.9, 20.7)), 2.3), (((13.9, 20.7), (13.9, 0)), 2.3), (((27.6, 0), (27.6, 26.5)), 2.3), (((30.3, 26.5), (30.3, 55.7)), 2.3), (((27.6, 55.7), (27.6, LA)), 2.3)):
        w = W(*P)
        g.poly('QTerrasse', [f3(w, s, d, HOF + .04) for s, d in ((.3, 0), (w.L - .3, 0), (w.L - .3, vor), (.3, vor))], n=(0, 1, 0), **ST2)
        if lmlib.FLACH:
            continue
        x = .4
        while x < w.L - 1.0:
            l = min(z.uniform(2.2, 4.6), w.L - .4 - x)
            h = z.uniform(.8, 1.15)
            if lmlib.GROB:
                kasten(g, w, x, x + l, HOF, HOF + h, vor + .15, vor + .65, 'GLaub', 'flrt', **N0)
            else:
                pflanzen.hecke(w, x, x + l, vor + .40, HOF - .03, h)
            x += l + z.uniform(.5, 1.6)


def kollision(g):
    # Untergeschoss der Ostzeile mit den drei Eingangsnischen
    X = [0.0] + [v for s0, s1, _ in EINGANG for v in (s0, s1)] + [LA]
    g.kol([p(28.1, 0), p(BR - 1.5, 0), p(BR - 1.5, LA), p(28.1, LA)], SO, EG)
    for a, b in zip(X[::2], X[1::2]):
        g.kol([p(BR - 1.6, a), p(BR, a), p(BR, b), p(BR - 1.6, b)], SO, EG)
    g.kol([p(13.8, 0), p(28.1, 0), p(28.1, LA - 1.15), p(13.8, LA - 1.15)], SO, HOF)
    g.kol([p(19.9, LA - 1.2), p(21.7, LA - 1.2), p(21.7, LA), p(19.9, LA)], SO, EG)
    g.kol([p(13.8, LA - 1.2), p(28.1, LA - 1.2), p(28.1, LA), p(13.8, LA)], 4.12, LINK)
    g.kol([p(13.8, 0), p(28.1, 0), p(28.1, .3), p(13.8, .3)], HOF, LINK)
    for (u0, u1, a, b), o in (((33.2, 36.0, 18.4, 63.9), KANTE), ((30.3, 33.2, 21.5, 60.0), Y2), ((27.6, 30.3, 26.5, 55.7), Y4)):
        for u, c, d in ((u0, 0, a), (u1, a, b), (u0, b, LA)):
            g.kol([p(u, c), p(BR, c), p(BR, d), p(u, d)], EG, o)
    for s0, s1, ko, ku, u in TUERME:
        g.kol([p(BR, s0), p(BR + VOR, s0), p(BR + VOR, s1), p(BR, s1)], u, etage(ko))


def bau():
    g = Geo()
    LAMPEN.clear()
    ostfront(g)
    giebel(g, WS, lambda u: u, True)
    giebel(g, WN, lambda u: BR - u, False)
    hofseite(g)
    dach(g)
    hof(g)
    kollision(g)
    return an_ort(g, MITTE)


def strahler():
    return lampen_ort(LAMPEN, MITTE)
