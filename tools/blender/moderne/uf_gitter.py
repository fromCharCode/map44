"""Straßenseite des UFA-Kristallpalasts: vorgehängte Gitterroste in zwei Schichten, Fluchttreppen, Plakate, Freitreppe, Rampen (Coop Himmelb(l)au, 1998).

Gemessen: Umrisse beider Gitterschichten, Feldteilung 2,383 x 1,265 m, Konsolen am Westende, Fluchttreppe, Plakatflächen und Schriftzug aus
zwei bis vier angepassten Fotos, Stufen und Rampen aus Luftbild und Gelände. Angenommen: Verlauf der Treppen hinter dem Gitter, der
verdeckte obere Rand der zweiten Schicht, Befestigungen in der Fläche. Plakate und Schriftzug sind neutral.
"""
from uflib import *
from uf_kristall import plakat, gittertor

MITTE = (19.0, 1.0)
INFO = info('uf_gitter.glb', MITTE, ao_weite=3.5, teilhoehe=8.0, notes='Umrisse und Raster aus angepassten Fotos, Treppen hinter dem Gitter angenommen')
ZV, ZH = 3.70, 2.60                                          # vordere und hintere Gitterschicht
VORN = [(-20.87, 27.82), (-19.13, 22.40), (-17.0, 22.40), (-5.52, 16.07), (-1.91, 14.45), (6.23, 14.45), (10.96, 12.23), (15.4, 12.23), (30.27, 4.60), (36.09, 4.77),
        (46.0, 4.77), (46.0, 11.27), (57.83, 11.27), (57.83, 25.22), (25.2, 21.15), (25.2, 27.55)]
ZACKEN = VORN[1:11]                                          # freie Unterkante mit dem kräftigen dunklen Profil
HINTEN = [(-19.4, 24.14), (-15.12, 13.05), (-.10, 13.05), (-.10, 7.0), (23.4, 6.90), (23.4, 1.78), (40.2, 1.78), (40.2, 6.4), (30.0, 6.4), (15.6, 13.9), (11.0, 13.9), (6.3, 16.1), (-1.8, 16.1), (-5.2, 17.7), (-16.8, 24.14)]
FELD, HOCH = 2.383, 1.265
OST = [(3.62, 11.40), (-15.45, 11.40), (-15.45, 25.2), (3.62, 25.2)]                       # Ostende (z, y) bei x = 57,85
TERR, FUSS = 1.78, 1.12
S0 = 30.0


def linien(P, art, werte):
    """Stücke waagerechter (art 1) oder senkrechter (art 0) Geraden innerhalb eines Vielecks"""
    out = []
    for w in werte:
        T = []
        for i in range(len(P)):
            p, q = P[i], P[(i + 1) % len(P)]
            if (p[art] < w) != (q[art] < w):
                f = (w - p[art]) / (q[art] - p[art])
                T.append(p[1 - art] + (q[1 - art] - p[1 - art]) * f)
        T.sort()
        out += [(w, a, b) for a, b in zip(T[::2], T[1::2]) if b - a > .15]
    return out


def innen(P, x, y):
    d = False
    for i in range(len(P)):
        (a, b), (c, e) = P[i], P[(i + 1) % len(P)]
        if (b < y) != (e < y) and x < a + (c - a) * (y - b) / (e - b):
            d = not d
    return d


def vorhang(g, w, P, s0, x_post, y_joch=11.27):
    """Gitterroste einer Schicht samt Stoßleisten und Unterkonstruktion; P in (Wandlänge, Höhe)"""
    vor, g.grp = g.grp, 'glas'
    e = senkrecht(g, w, 'UGitter', P, 0, 4.0, uvo=(-s0, 0))
    g.grp = vor
    if lmlib.GROB > .1:
        return e
    S = [x_post + FELD * i for i in range(-60, 60)]
    Y = [y_joch + HOCH * i for i in range(-9, 16)]
    a, b = min(p[0] for p in P), max(p[0] for p in P)
    for s, u, v in linien(P, 0, [s for s in S if a + .05 < s < b - .05]):
        g.box(w, s - .028, s + .028, u, v, .0, .018, 'UStoss', faces='f', **N0)
        if not lmlib.GROB:
            g.box(w, s - .04, s + .04, u, v, -.16, -.045, 'UStahlD', faces='flr', **N0)
            g.rect(Wand([w.xz(s + .04, -.16), w.xz(s - .04, -.16)]), 0, .08, u, v, 0, 'UStahlD', **N0)
    if lmlib.GROB:
        return e
    for y, u, v in linien(P, 1, Y):
        g.box(w, u, v, y - .018, y + .018, .0, .010, 'UFuge', faces='f', **N0)
        g.box(w, u, v, y - .03, y + .03, -.10, -.045, 'UStahlD', faces='ftb', **N0)
    return e


def rand(g, w, P, kraeftig=()):
    """umlaufender Randwinkel, an der Zackenkante ein breites dunkles Profil"""
    e = senkrecht(g, w, 'UStahl', [])
    for i in range(len(P)):
        p, q = P[i], P[(i + 1) % len(P)]
        if i in kraeftig:
            e.stab(g, 'UZacke', p, q, .13, -.26, .05, 'flrbe')
        else:
            e.stab(g, 'UStahl', p, q, .09, -.12, .03, 'flrb')
    return e


def gitterwand_(g):
    wv, wh = Wand([(-S0, ZV), (70, ZV)]), Wand([(-S0, ZH), (70, ZH)])
    V, H = [(x + S0, y) for x, y in VORN], [(x + S0, y) for x, y in HINTEN]
    vorhang(g, wh, H, S0, 57.8 + S0)
    vorhang(g, wv, V, S0, 57.8 + S0)
    rand(g, wv, V, range(1, 10))
    rand(g, wh, H)
    wo = Wand([(57.85, 10), (57.85, -30)])
    O = [(10 - z, y) for z, y in OST]
    vorhang(g, wo, O, 5.692, 10 - 3.70)                     # Tafelraster des Shaders beginnt auch hier an einem Pfosten
    rand(g, wo, O)
    x, z = 57.83, ZV
    g.box(Wand([(x - .09, z + .05), (x + .06, z + .05)]), 0, .15, 11.27, 25.25, -.14, 0, 'UStahl', faces='flr', **N0)
    quader(g, 'UStahl', 23.33, 23.47, 2.63, 2.77, 1.7, 6.95, False, weite=99)       # Eckpfosten am Foyer
    if lmlib.GROB:
        return
    for i in range(6):                                           # weiße Kugelleuchten am vorletzten Pfosten
        q = (57.8 - FELD, 13.2 + 1.95 * i)
        g.tube('UStahl', [(q[0], q[1], ZV), (q[0], q[1], ZV + .28)], .02, 5, **N0)
        g.lathe('UGeraet', (q[0], ZV + .30), [(.001, q[1] + .13), (.09, q[1] + .09), (.13, q[1]), (.09, q[1] - .09), (.001, q[1] - .13)][::-1], 10, **N0)
    # Konsolen: waagerechte Rohre von der Betonwand zu beiden Schichten, am Westende sichtbar mit Schrägstreben
    for y in (8.9, 13.6, 19.1, 23.4, 25.7):
        for i in range(-1, 17):
            x = 57.8 - FELD * 2 * i
            wand = x > 25.3 or y > 6.9
            if x > 52 and y < 12.3 or x < -13.4 - (y - 13) * .37 or not wand:
                continue
            for P, z in ((VORN, ZV), (HINTEN, ZH)):
                if innen(P, x, y) and y < (KRONE_X(x) if x > STUFE_X else 27.3):
                    g.tube('UStahl', [(x, y, 0), (x, y, z - .06)], .05, 7, **N0)
                    g.box(Wand([(x - .13, 0), (x + .13, 0)]), 0, .26, y - .13, y + .13, 0, .025, 'UStahlD', faces='flrtb', **N0)
                    break
    def arm(a, ziele, r=.075):
        g.box(Wand([(a[0] - .17, 0), (a[0] + .17, 0)]), 0, .34, a[1] - .20, a[1] + .20, 0, .04, 'UStahlD', faces='flrtb', **N0)
        for b in ziele:
            g.tube('UStahl', [(a[0], a[1], .02), b], r, 9, **N0)
    arm((-17.31, 25.70), [(-20.2, 27.50, ZV - .08)])
    balken(g, (-17.31, 25.80, .0), (-19.6, 25.80, ZV - .1), .16, .20, 'UStahl', True, True)
    arm((-17.12, 27.10), [(-20.3, 26.9, ZV - .08)], .022)
    arm((-17.40, 23.43), [(-19.3, 23.7, ZH - .05)], .06)
    arm((-14.94, 19.09), [(-17.2, 19.2, ZH - .05), (-17.8, 20.9, ZH - .05)], .06)
    arm((-12.48, 13.54), [(-14.7, 13.6, ZH - .05), (-15.0, 14.6, ZH - .05)], .055)
    arm((-10.10, 13.53), [(-11.2, 13.3, ZH - .05)], .05)
    arm((-5.05, 13.58), [(-5.6, 13.3, ZH - .05)], .05)
    arm((-.68, 10.11), [(-.10, 10.1, ZH - .05)], .05)


def KRONE_X(x):
    return float(np.interp(x, [p[0] for p in KRONE], [p[1] for p in KRONE])) - .3


def plakate(g):
    """Großplakate auf Rahmen vor dem Gitter, an Seilmasten; darüber und darunter Strahler an Auslegern"""
    wv, wh = Wand([(-S0, ZV), (70, ZV)]), Wand([(-S0, ZH), (70, ZH)])
    for nr, (w, x0, x1, y0, y1) in enumerate(((wv, -2.42, 2.10, 18.0, 24.75), (wv, 2.42, 6.90, 17.9, 24.85), (wv, 7.18, 11.70, 18.0, 24.9), (wv, 11.95, 16.45, 18.0, 24.9), (wv, 9.1, 20.9, 12.45, 17.45), (wh, 3.2, 15.7, 8.05, 12.45), (wv, 31.8, 38.4, 7.75, 14.0))):
        g.box(w, x0 + S0, x1 + S0, y0, y1, .05, .13, 'UStahlD', faces='lrtb', **N0)
        plakat(g, w, x0 + S0, x1 + S0, y0, y1, .14, 100 + nr * 7)
        if lmlib.GROB:
            continue
        for s in (x0, x1):                                       # Drähte und Endschlösser
            for y in (y0 + .1, y1 - .1):
                a = w.xz(s + S0, .02)
                g.tube('UStahl', [(a[0], y, a[1]), (a[0], y, a[1] + .1)], .02, 4, **N0)
    if lmlib.GROB > .1:
        return
    for i in range(5):                                           # Masten zwischen den Plakaten, oben die Ausleger
        x = -2.60 + 4.78 * i
        g.tube('UStoss', [(x, 17.6, ZV + .20), (x, 28.35, ZV + .20)], .035, 6, **N0)
        if not lmlib.GROB:
            for y in (18.2, 21.6, 25.6, 27.4):
                g.tube('UStoss', [(x, y, ZV), (x, y, ZV + .20)], .02, 5, **N0)
            strahler_arm(g, x + 2.3, 27.75, ZV, 1.15, 1.45)
    if lmlib.GROB:
        return
    for x in (27.5, 32.3, 37.0, 41.8, 46.6, 51.4, 56.0):
        strahler_arm(g, x, float(np.interp(x, [25.2, 57.83], [21.15, 25.22])), ZV, .9, 1.5)
    for x, y in ((-1.2, 17.75), (1.0, 17.75), (3.6, 17.7), (5.8, 17.7), (8.4, 17.75), (10.6, 17.75), (13.2, 17.75), (15.4, 17.75)):
        strahler_arm(g, x, y, ZV, -.12, .85)
    for x in (4.4, 7.0, 9.6, 12.2, 14.8):
        strahler_arm(g, x, 7.75, ZH, -.12, .8)


def strahler_arm(g, x, y, z, hoch, weit):
    """Ausleger mit flachem Strahler, der auf die Wand zurückblickt"""
    g.tube('UStoss', [(x, y - .3 if hoch > 0 else y, z), (x, y + hoch, z + .12), (x, y + hoch + .10, z + weit)], .022, 5, **N0)
    a, b = y + hoch + .10, z + weit
    r = -1 if hoch > 0 else 1
    q = [(x - .20, a + .05, b + .10), (x + .20, a + .05, b + .10), (x + .20, a - .10 * r, b - .22), (x - .20, a - .10 * r, b - .22)]
    n = (0, r * 1.0, -.6)
    vieleck(g, 'ULampe', q, n, None)
    vieleck(g, 'UStahlD', [tuple(v3(p) - v3(n) * .06) for p in q], (0, -r, .6), None)


def schriftzug(g):
    """zwei Zeilen erhabener Buchstaben auf einer Schiene, am Ostende noch einmal kleiner"""
    if lmlib.GROB > .1:
        return
    wv = Wand([(-S0, ZV), (70, ZV)])
    schrift(g, wv, -11.35 + S0, 23.14, 0.96, 'KRISTALLPALAST', .16, mat='UBuchstabe', dick=.23, spat=.22)
    schrift(g, wv, -8.7 + S0, 21.75, 0.88, 'DRESDEN', .16, mat='UBuchstabeG', dick=.20, spat=.22)
    g.box(wv, -16.4 + S0, -6.2 + S0, 22.84, 22.96, .06, .14, 'UBuchstabe', faces='flrtb', **N0)
    wo = Wand([(57.85, 10), (57.85, -30)])
    schrift(g, wo, 10 + 5.2, 21.95, 0.96, 'KRISTALLPALAST', .16, mat='UBuchstabe', dick=.23, spat=.22)
    schrift(g, wo, 10 + 7.6, 20.75, 0.88, 'DRESDEN', .16, mat='UBuchstabeG', dick=.20, spat=.22)
    if not lmlib.GROB:
        for x in (-16.0, -13.6, -11.2, -8.8, -6.5):
            g.tube('UStahlD', [(x, 22.9, ZV), (x, 22.9, ZV + .1)], .03, 5, **N0)


    for m in ('UBuchstabe', 'UBuchstabeG'):                      # der Schriftzug ist quer über die Straße zu lesen und bleibt länger stehen
        if ('nah', m) in g.ch:
            g.ch.setdefault((g.grp, m), []).extend(g.ch.pop(('nah', m)))


def fluchttreppe(g):
    """Treppe am Westende: Lauf mit hohen Blechbrüstungen entlang der Kastenwand, Podest um die Ecke, zwei Zugstangen zur Auskragung"""
    xa, xi = -2.90, -1.35
    A = [(-11.4, TERR), (-6.47, 4.64), (-1.30, 7.05), (1.45, 7.05), (1.45, 8.43), (-1.55, 8.43), (-2.70, 8.20), (-8.0, 6.46), (-13.2, 5.0), (-13.15, 3.05)]
    w = Wand([(xa, -20.0), (xa, 5.0)])
    # gefaltetes Blech: einzelne Tafeln, abwechselnd leicht gekippt
    tafeln = [[A[9], A[0], (-9.6, 2.82), (-10.4, 5.79), A[8]], [(-9.6, 2.82), A[1], A[7], (-10.4, 5.79)], [A[1], (-3.9, 5.84), (-4.9, 7.48), A[7]], [(-3.9, 5.84), A[2], A[5], A[6], (-4.9, 7.48)], [A[2], A[3], A[4], A[5]]]
    for i, T in enumerate(tafeln):
        k = .05 * (1 if i % 2 else -1)
        m = np.mean(T, 0)
        Q = [(xa + k * ((y - m[1]) * .35), y, z) for z, y in T]
        blech(g, 'UBlech', Q, WE, .05)
    # Stirnseite nach Süden und Anschluss an das Gitter
    blech(g, 'UBlech', [(xa, 6.80, 1.45), (-.40, 6.90, 1.50), (-.40, 8.44, 1.50), (xa, 8.43, 1.45)], SU, .05)
    blech(g, 'UBlech', [(-.40, 6.90, 1.50), (-.10, 6.90, ZH), (-.10, 8.44, ZH), (-.40, 8.44, 1.50)], WE, .05)
    treppe_blech(g, (( xa + xi) / 2, -11.4), ((xa + xi) / 2, -1.45), xi - xa - .06, TERR, 7.10, seiten=(False, True), unten='UBeton')
    platte(g, 'UStufe', [(xa + .03, -1.45), (xa + .03, 1.42), (-.42, 1.47), (-.12, ZH), (1.2, ZH), (1.2, 0), (0, 0), (0, -1.45)], 6.84, 7.10, 'UBeton', 'UBeton')
    blech(g, 'UBlech', [(xi, 6.9, -1.45), (0, 6.9, -1.45), (0, 8.35, -1.45), (xi, 8.35, -1.45)], (0, 0, -1), .05)
    if lmlib.GROB:
        return
    for a, b in (((-7.36, 11.44, -7.27), (-2.95, 6.98, -6.97)), ((-1.79, 12.80, -.74), (-2.92, 8.17, -2.68))):
        g.tube('UStahlD', [a, b], .022, 6, **N0)
        g.lathe('UStahlD', (a[0], a[2]), [(.13, a[1] - .05), (.13, a[1] + .06)], 10, **N0)
    gt = Wand([(xi, -11.8), (xa, -11.8)])
    gittertor(g, gt, .05, 1.5, TERR, 3.9, 1)


def treppen(g):
    """Fluchttreppen zwischen Betonwand und Gitter: Zickzack im Westen, lange Läufe im Osten"""
    b = 1.15
    za, zi = .68, 1.86                                          # Laufmitten außen und innen
    T = lambda x0, x1, z, y0, y1, **k: treppe_blech(g, (x0, z), (x1, z), b, y0, y1, blech_='UBlechB', stufe='UStufeB', unten='UBeton', **k)
    P = lambda x0, x1, y, z1=2.44: podest(g, x0, x1, y, z1)
    # Westteil: Balkon mit der hellen Blechbrüstung, abwärts bis zum Podest der Treppe am Kasten
    P(-16.84, -14.3, 22.75)
    if lmlib.GROB < .1:
        blech(g, 'UBlech', [(-16.84, 22.45, .02), (-16.84, 22.45, 2.44), (-16.84, 23.85, 2.44), (-16.84, 23.85, .02)], WE, .05)
        T(-4.6, -14.3, zi, 17.60, 22.75)
        P(-4.6, -1.4, 17.60)
        T(-11.2, -4.6, za, 13.20, 17.60)
        P(-12.3, -11.2, 13.20)
        g.box(Wand([(-11.2, zi - b / 2 + 1.13), (-1.0, zi - b / 2 + 1.13)]), 0, 10.2, 12.92, 13.20, -1.13, 0, 'UBeton', faces='flrtb', **N0)
        T(8.6, -1.0, zi, 7.10, 13.20)
        # Ostteil: von der Straße (Fuß bei x = 51) in drei Läufen bis zum obersten Foyer
        T(50.9, 42.6, za + .5, TERR, 6.05, bug=2.5)
        P(40.9, 42.6, 6.05)
        T(40.9, 32.2, za, 6.05, 11.05)
        P(30.4, 32.2, 11.05)
        T(30.4, 20.6, za, 11.05, 16.85)
        P(18.6, 20.6, 16.85)
    if lmlib.GROB:
        return
    w = Wand([(-20, 0), (60, 0)])
    for x, y in ((-15.4, 22.75), (-3.0, 17.6), (-2.2, 13.2), (3.0, 7.1), (41.7, 6.05), (31.2, 11.05), (19.5, 16.85)):       # Saaltüren auf jedem Podest
        g.box(w, x + 20 - .55, x + 20 + .55, y, y + 2.15, 0, .05, 'UTuer', faces='flrt', **N0)
        g.box(w, x + 20 - .16, x + 20 + .16, y + 2.30, y + 2.46, 0, .09, 'UNotlicht', faces='flrtb', **N0)
    gt = Wand([(50.95, 2.0), (52.0, 2.0)])
    gittertor(g, gt, 0, 1.05, TERR, 4.3, 1)
    q = Wand([(52.0, 2.0), (52.0, 0)])
    gittertor(g, q, .05, 1.95, TERR, 4.3, 1)


def podest(g, x0, x1, y, z1=2.44):
    platte(g, 'UStufeB', eck(x0, x1, 0, z1), y - .26, y, 'UBeton', 'UBeton')
    if lmlib.GROB:
        return
    blech(g, 'UBlechB', [(x0, y - .3, z1), (x1, y - .3, z1), (x1, y + 1.1, z1), (x0, y + 1.1, z1)], SU, .05)


def osttreppe(g):
    """Fluchttreppe an der Ostwand unter dem auskragenden Saal"""
    if lmlib.GROB > .1:
        return
    treppe_blech(g, (52.88, -3.4), (52.88, -14.2), 1.6, TERR, 7.40, unten='UBeton', blech_='UBlechB', stufe='UStufeB', seiten=(True, False), bug=2.5)
    platte(g, 'UStufeB', eck(52.0, 55.65, -16.4, -14.2), 7.12, 7.40, 'UBeton', 'UBeton')
    blech(g, 'UBlechB', [(52.0, 7.05, -16.4), (55.65, 7.05, -16.4), (55.65, 8.5, -16.4), (52.0, 8.5, -16.4)], (0, 0, -1), .05)
    blech(g, 'UBlechB', [(55.65, 7.05, -16.4), (55.65, 7.05, -14.2), (55.65, 8.5, -14.2), (55.65, 8.5, -16.4)], OE, .05)
    treppe_blech(g, (54.76, -14.2), (54.76, -7.5), 1.66, 7.40, 11.80, unten='UBeton', blech_='UBlechB', stufe='UStufeB')
    if lmlib.GROB:
        return
    gittertor(g, Wand([(52.1, -2.9), (53.7, -2.9)]), 0, 1.6, TERR, 4.2, 1)


SU, WE, OE = (0, 0, 1), (-1, 0, 0), (1, 0, 0)
W_MAUER = [(-8.6, -8.4), (-7.0, -5.5), (-4.0, -1.6), (-2.2, 2.2)]                          # Terrassenmauer neben der Westrampe
RAMPE = lambda z: 1.20 + (1.0 - z) / 16 * .58                                             # Höhe der Westrampe
WESTRAMPE = [(-18.6, 1.2), (-2.3, 2.1), (-4.0, -1.6), (-7.0, -5.5), (-8.6, -8.4), (-8.6, -14.0), (-9.6, -15.1)]
TERRASSE = [(-8.6, -8.4)] + W_MAUER[1:] + [(0, 2.2), (0, 6.2), (22.5, 6.2), (22.5, 7.9), (33.6, 7.9), (33.6, 5.9), (54.5, 5.9), (54.5, -.5), (58.0, -.5), (58.0, -19.0), (0, -19.0), (-8.6, -14.0)]


def terrasse(g):
    platte(g, 'UTerrasse', TERRASSE, FUSS, TERR, weite=3.0)
    # fünf Stufen um die Westecke
    n, h, t = 5, (TERR - FUSS) / 5, .50
    for i in range(n - 1):
        y, a, b = TERR - h * (i + 1), t * i, t * (i + 1)
        L = [(-b, 2.2), (-b, 6.2 + b), (22.5, 6.2 + b), (22.5, 6.2 + a), (-a, 6.2 + a), (-a, 2.2)]
        deckel(g, 'UStein', L, y)
    if not lmlib.FLACH:
        for i in range(n):
            y, a = TERR - h * i, t * i
            for w in (Wand([(-a, 2.2), (-a, 6.2 + a)]), Wand([(-a, 6.2 + a), (22.5, 6.2 + a)])):
                g.rect(w, 0, w.L, y - h - (.3 if i == n - 1 else 0), y, 0, 'UStein', dy=2, **N0)
    # Mauern: am Ostende der Stufen, zur Straße, an der Ostrampe und am Sockel der Nordostseite
    def mauer(a, b, oben, dick=.28, unten=TIEF, ob2=None, mat='UBetonG'):
        w = Wand([a, b])
        A = [w.xz(0, 0), w.xz(w.L, 0), w.xz(w.L, -dick), w.xz(0, -dick)]
        o2 = oben if ob2 is None else ob2
        koerper(g, mat, A, unten, A, [oben, o2, o2, oben], weite=3.0)
    for a, b in zip(W_MAUER[:-1], W_MAUER[1:]):
        mauer(a, b, 1.98)
    mauer((-8.6, -14.0), (-8.6, -8.4), 1.82)
    mauer((-2.2, 2.2), (-2.05, 2.2), 1.98, .3)
    mauer((22.22, 8.35), (22.5, 8.35), 1.90, 2.1)
    mauer((22.5, 7.9), (45.2, 7.9), 1.95)
    mauer((33.6, 5.9), (54.3, 5.9), 1.86)
    mauer((58.0, -.45), (58.0, -19.0), 1.92)
    mauer((54.3, 5.9), (58.0, 5.9), 1.90, .3, TIEF, .86)
    # Ostrampe
    vieleck(g, 'UTerrasse', [(33.6, 1.78, 5.9), (33.6, 1.78, 7.62), (45.3, 1.03, 7.62), (45.3, 1.03, 5.9)], (0, 1, 0), 3.0)
    # acht Stufen nach Nordosten
    n, h, t = 8, (1.78 - .70) / 8, 3.5 / 8
    for i in range(n):
        y, x = 1.78 - h * i, 54.5 + t * i
        w = Wand([(x, 5.6), (x, -.5)])
        g.rect(w, 0, w.L, y - h - (.3 if i == n - 1 else 0), y, 0, 'UStein', dy=2, **N0)
        if i:
            deckel(g, 'UStein', eck(x - t, x, -.5, 5.6), y)
    # Westrampe zwischen der schrägen Mauer und der Terrasse
    e = Ebene([(-18.6, RAMPE(1.2), 1.2), (-2.3, RAMPE(2.1), 2.1), (-9.6, RAMPE(-15.1), -15.1)], (0, 1, 0))
    e.flaeche(g, 'UTerrasse', [e.uv((x, RAMPE(z), z)) for x, z in WESTRAMPE], 0, 3.0)
    for a, b in (((58.0, -19.0), (0, -19.0)), ((0, -19.0), (-8.6, -14.0))):                 # Kanten zum Vorplatz
        w = Wand([a, b])
        g.rect(w, 0, w.L, TIEF, TERR, 0, 'UBetonG', dy=3, **N0)
    mauer((-9.7, -15.2), (-18.81, 1.09), 2.55, .3, TIEF, 1.95)
    if lmlib.GROB:
        return
    for q, o, z in ((W_MAUER, 1.98, 0), ([(22.8, 7.78), (45.0, 7.78)], 1.95, 0), ([(57.86, -.7), (57.86, -18.8)], 1.92, 0), ([(33.9, 5.78), (54.2, 5.78)], 1.86, 0)):
        for a, b in zip(q[:-1], q[1:]):
            gelaender(g, a, b, o)
    for z in (-.30, 5.38):                                        # Handläufe an den Stufen nach Nordosten
        g.tube('UStahlD', [(54.2, 2.68, z), (54.6, 2.68, z), (58.0, 1.62, z), (58.4, 1.62, z)], .024, 7, **N0)
        for x, y in ((54.6, 1.78), (56.3, 1.25), (58.0, .70)):
            g.tube('UStahlD', [(x, y - .1, z), (x, y + .90, z)], .024, 6, **N0)
    # Fahrradbügel vor dem Eingang
    for i in range(9):
        x = 10.6 + .5 * i
        bg = [(x, TERR, 3.2), (x, TERR + .62, 3.2), (x, TERR + .80, 3.36), (x, TERR + .80, 3.74), (x, TERR + .62, 3.9), (x, TERR, 3.9)]
        g.tube('UStahl', bg, .024, 7, **N0)
    for z in (3.25, 3.85):
        g.tube('UStahl', [(10.5, TERR + .05, z), (14.75, TERR + .05, z)], .024, 6, **N0)


def gelaender(g, a, b, y):
    """Stahlgeländer: Flachstahlpfosten und vier Rohre"""
    w = Wand([a, b])
    n = max(1, int(round(w.L / 1.9)))
    for i in range(n + 1):
        s = min(max(.05, w.L * i / n), w.L - .05)
        x, z = w.xz(s, -.14)
        q = Wand([(x - w.t[0][0] * .03, z - w.t[0][1] * .03), (x + w.t[0][0] * .03, z + w.t[0][1] * .03)])
        g.box(q, 0, .06, y, y + 1.0, -.03, .03, 'UStahlD', faces='flrt', **N0)
        g.rect(Wand([q.xz(.06, -.03), q.xz(0, -.03)]), 0, .06, y, y + 1.0, 0, 'UStahlD', **N0)
    for i, h in enumerate((.22, .46, .70, 1.0)):
        p, r = w.xz(0, -.14), w.xz(w.L, -.14)
        g.tube('UStahlD', [(p[0], y + h, p[1]), (r[0], y + h, r[1])], .030 if i == 3 else .017, 7, **N0)


def bau():
    g = Geo()
    gitterwand_(g)
    plakate(g)
    schriftzug(g)
    fluchttreppe(g)
    treppen(g)
    osttreppe(g)
    terrasse(g)
    q = lambda *P: [g.col.extend([tuple(P[0]), tuple(P[i]), tuple(P[i + 1])]) for i in range(1, len(P) - 1)]
    for P, z in ((VORN, ZV), (HINTEN, ZH)):
        for T in konvexe(P):
            q(*[(x, y, z) for x, y in T])
    q(*[(57.85, y, z) for z, y in OST])
    # begehbar: Terrasse, Stufen als Schrägen, Rampen
    g.boden(TERRASSE, TERR)
    q((0, TERR, 2.2), (-2.4, FUSS, 2.2), (-2.4, FUSS, 8.6), (0, TERR, 6.2))
    q((0, TERR, 6.2), (-2.4, FUSS, 8.6), (22.5, FUSS, 8.6), (22.5, TERR, 6.2))
    q((33.6, 1.78, 5.9), (33.6, 1.78, 7.62), (45.3, 1.03, 7.62), (45.3, 1.03, 5.9))
    q((54.5, 1.78, 5.6), (58.3, .62, 5.6), (58.3, .62, -.5), (54.5, 1.78, -.5))
    for T in konvexe(WESTRAMPE):
        q(*[(x, RAMPE(z), z) for x, z in T])
    for a, b, o in [(a, b, 3.0) for a, b in zip(W_MAUER[:-1], W_MAUER[1:])] + [((22.5, 7.8), (45.2, 7.8), 2.95), ((33.6, 5.8), (54.3, 5.8), 2.86), ((57.9, -.45), (57.9, -19.0), 2.92), ((-9.6, -15.2), (-18.7, 1.09), 2.3), ((-2.9, -13.2), (-2.9, 1.45), 5.0)]:
        w = Wand([a, b])
        g.kol([w.xz(0, .06), w.xz(w.L, .06), w.xz(w.L, -.06), w.xz(0, -.06)], TIEF, o)
    return fertig(g, MITTE)


def strahler():
    L = [((x, y, 2.2), 45) for x, y in ((-15.6, 25.0), (-9.5, 22.4), (-3.0, 20.0), (-6.5, 15.6), (3.4, 12.6), (6.8, 9.4), (41.8, 8.4), (36.5, 10.6), (31.3, 13.6), (25.5, 16.2), (19.6, 19.4), (46.5, 6.2))]
    L += [((53.6, 6.0, -5.0), 40), ((53.6, 10.4, -13.6), 40), ((54.9, 11.6, -10.5), 35), ((-1.2, 10.5, .8), 40), ((-2.0, 6.0, -6.5), 30)]
    # Strahler an den Auslegern vor den Plakaten
    L += [((x, y, 5.1), 85) for x, y in ((-.3, 28.8), (4.5, 28.8), (9.3, 28.8), (14.0, 28.8))]
    L += [((x, 17.75, 4.6), 30) for x in (-1.2, 1.0, 3.6, 5.8, 8.4, 10.6, 13.2, 15.4)] + [((x, 7.75, 3.5), 30) for x in (4.4, 7.0, 9.6, 12.2, 14.8)]
    L += [((x, 5.9, 4.6), 34) for x in (6.0, 12.0, 18.0)]
    return lampen(L, MITTE)
