"""Straßenbahnmuseum Dresden, Trachenberger Straße 38: alte Wagenhalle und Zentralwerkstatt.

Grundriss nach der Karte, Dachformen und Höhen nach dem Oberflächenmodell DOM1, Ansichten und Innenraum nach Fotos. Ursprung an der
Südwestecke auf dem Hallenboden, u nach Nordnordost, v nach Ostsüdost (im Modell x = v, z = -u). Begehbar sind die Wagenhalle im Süden
und die Ausstellung im Norden. Annahme: Lage der Trennwand zwischen beiden und Länge der Gruben.
"""
from hallenlib import *

INFO = {'file': 'halle_museum.glb', 'teilhoehe': 99.0, 'zelle': 34.0, 'boden': -.16, 'ao_weite': 5.0, 'notes': 'Hallen des Straßenbahnmuseums mit Innenraum'}
B1, FW, TW, TFW = 14.25, 7.5, 6.0, 8.45                 # Westhalle: Breite, First, Traufe, Firsthöhe
B2, FO, TFO, TO = 33.3, 23.8, 9.60, 6.12                # Osthalle
NORD, SUED, TOR = 99.9, -.9, 2.9
TR = 60.5                                               # Trennwand zur Ausstellung
OST = 36.4                                              # Nordende der östlichen Wagenhalle
GL = {1: 6.1, 2: 9.5, 3: 12.8, 4: 22.9, 5: 27.1}        # Gleisachsen
GRUBEN = {1: (8.5, 54.0), 2: (8.5, 50.0), 3: (8.5, 54.0), 4: (8.5, 33.5), 5: (8.5, 33.5)}
DECKEL = {1: [(27.6, 29.0)], 2: [(33.2, 34.6)], 3: [(37.2, 38.6)], 4: [], 5: []}
BOGEN = {1: [(-.8, 6.2), (3, 6.2), (9, 6.1)], 2: [(-.8, 9.0), (1.6, 9.35), (3.3, 9.5), (9, 9.5)], 3: [(-.7, 11.8), (1.4, 12.35), (4.0, 12.72), (6.7, 12.8), (9, 12.8)],
         4: [(-.7, 20.9), (1.4, 21.85), (4.0, 22.6), (6.6, 22.9), (9, 22.9)], 5: [(-.7, 25.9), (1.4, 26.5), (3.7, 26.95), (6.2, 27.1), (9, 27.1)]}
JOCH = 5.5


def laenge(a, b):
    return math.hypot(a, b)


def daecher(g):
    L = NORD - SUED + .5
    u0 = SUED - .25
    D, B = 'TmZiegeldach', 'TmBretter'
    sw, so, sn = laenge(FW + .3, TFW - TW + .1), laenge(FO - B1, TFO - 6.1), laenge(B2 - FO + .3, TFO - TO + .1)
    # Oberlichter der Wagenhalle: auf beiden Seiten des Firsts
    lw = [(u - u0, u - u0 + 2.4, 4.6, 6.3) for u in np.arange(6.5, 97, 2 * JOCH)]
    lo = [(u - u0, u - u0 + 2.4, 4.0, 5.6) for u in np.arange(6.5 + JOCH, 97, 2 * JOCH)]
    schraege(g, D, (u0, -.3, TW - .1), (1, 0), L, (0, FW + .3, TFW - TW + .1), sw, lw, B)
    schraege(g, D, (u0, B1, TW + .05), (1, 0), L, (0, FW - B1, TFW - TW - .05), laenge(B1 - FW, TFW - TW - .05), lo, B)
    L2 = OST - u0
    l2 = [(u - u0, u - u0 + 2.4, 5.2, 7.2) for u in (6.5, 12.0, 17.5, 23.0, 28.5)]
    schraege(g, D, (u0, B1, 6.1), (1, 0), L2, (0, FO - B1, TFO - 6.1), so, l2, B)
    schraege(g, D, (u0, B2 + .3, TO - .1), (1, 0), L2, (0, FO - B2 - .3, TFO - TO + .1), sn, l2, B)
    for v, y in ((FW, TFW), (FO, TFO)):
        stab(g, 'TmZiegeldach', P(u0, v)[:1] + (y + .02,) + P(u0, v)[1:], P(u0 + (L if v == FW else L2), v)[:1] + (y + .02,) + P(u0 + (L if v == FW else L2), v)[1:], .30, .10)
    # Rinne und Ortgang
    for v, y, l in ((-.36, TW - .10, L), (B1, TW - .0, L), (B2 + .36, TO - .10, L2)):
        kasten(g, 'TmBlech', u0, u0 + l, v - .08, v + .08, y - .10, y + .02)
    # Anbau an der Ostseite
    schraege(g, 'TmPappe', (12.8, 37.4, 4.05), (1, 0), 20.3, (0, 33.3 - 37.4, .55), laenge(4.1, .55))
    # nicht begehbare Teile: Mittelbau mit flachem Dach, Nordosthalle, Querhallen, Flachbauten
    def platte(Q, y, rand=.25):
        g.poly('TmPappe', [(v, y, -u) for u, v in Q], n=(0, 1, 0), **N0)
    platte([(36.4, 13.9), (36.4, 39.6), (44.2, 39.6), (44.2, 13.9)], 10.85)
    platte([(33.0, 39.6), (33.0, 45.1), (46.4, 45.1), (46.4, 39.6)], 6.45)
    platte([(52.3, 49.9), (52.3, 59.0), (59.2, 59.0), (59.2, 49.9)], 6.35)
    platte([(94.1, 67.5), (94.2, 84.8), (80.1, 76.9), (80.0, 72.4), (71.2, 72.4), (71.2, 67.5)], 6.0)
    for a, b, f in ((44.2, 80.5, 10.6), (80.5, NORD + .25, 9.8)):
        w, o = (7.5, 8.4) if b < 90 else (6.3, 6.9)
        schraege(g, D, (a, B1, w), (1, 0), b - a, (0, 23.5 - B1, f - w), laenge(23.5 - B1, f - w))
        schraege(g, D, (a, 32.9, o), (1, 0), b - a, (0, 23.5 - 32.9, f - o), laenge(9.4, f - o))
    # Wandstreifen zwischen den verschieden hohen Dächern
    for a, b, h in ((44.2, 80.5, 7.5), (80.5, NORD, 6.3)):
        g.poly('TmPutz', [(B1, 5.9, -a), (B1, 5.9, -b), (B1, h, -b), (B1, h, -a)], n=(-1, 0, 0), **N0)
    for n in (-1, 1):
        g.poly('TmPutz', [(B1, 6.0, -80.5), (32.9, 6.0, -80.5), (32.9, 8.4, -80.5), (23.5, 10.6, -80.5), (B1, 7.5, -80.5)], n=(0, 0, n), **N0)
    zweischalig(g, wand(80.5, 32.7, 94.2, 32.7), 0, 13.7, 6.0, 6.95, [], 'TmPutz')
    zweischalig(g, wand(58.8, 32.7, 80.5, 32.7), 0, 21.7, 6.6, 8.4, [], 'TmPutz')
    for a, b, f in ((58.8, 80.6, 10.4), (80.6, 94.2, 9.65)):
        m = (a + b) / 2
        for e, r in ((a - .2, 1), (b + (.2 if b > 90 else 0), -1)):
            schraege(g, D, (e, 30.0, 6.95), (0, 1), 37.7, ((m - e), 0, f - 6.95), laenge(m - e, f - 6.95))


def suedfront(g):
    """zwei Giebel auf Bruchsteinpfeilern, die Tore liegen drei Meter dahinter"""
    w = wand(SUED, 0, SUED, 33.6)
    yu = 4.55
    for a, b, f, yf, ya, yb in ((.0, B1, FW, TFW, TW, TW + .05), (B1, 33.6, FO, TFO, 6.1, TO)):
        for z, n, m in ((0.0, 1, 'TmPutz'), (.32, -1, 'TmPutz')):
            g.poly(m, [(a, yu, -SUED - z), (b, yu, -SUED - z), (b, yb - .12, -SUED - z), (f, yf - .12, -SUED - z), (a, ya - .12, -SUED - z)], n=(0, 0, n), **N0)
        for (p, q), (r, s) in (((a - (.3 if a < 1 else 0), ya - .08), (f, yf)), ((f, yf), (b + (.3 if b > 30 else 0), yb - .08))):      # Ortgang
            stab(g, 'TmOrtgang', (p, q - .05, -SUED + .16), (r, s - .05, -SUED + .16), .10, .26)
    kasten(g, 'TmPutz', SUED, SUED + .32, 0, 33.6, yu - .001, yu)
    flaeche(g, 'TmPutz', 0, 33.6, -SUED - .32, -SUED, yu, oben=False)
    # Untersicht des Vordachs und Unterzüge
    flaeche(g, 'TmBretter', .3, 33.3, -TOR, -SUED - .32, 5.2, oben=False)
    for v in np.arange(2.2, 33, 2.9):
        stab(g, 'TmHolz', (v, 5.02, .7), (v, 5.02, -TOR), .20, .30)
    for a, b in ((.0, 1.5), (13.4, 15.2), (32.1, 33.6)):
        for h0, h1, x in ((0, .5, .06), (.5, yu, 0)):
            kasten(g, 'TmBruch', SUED - .05 - x, TOR, a - x, b + x, h0, h1)
        g.kol([(a, .95), (b, .95), (b, -TOR), (a, -TOR)], -.3, yu)
    # Torwand mit Falttoren
    t = wand(TOR, 1.5, TOR, 32.1)
    ab = []
    for a, b, frei in ((1.65, 13.25, [(7.75, 11.15)]), (18.1, 30.7, [(18.1, 20.95)])):
        o = Oef(t, a - 1.5, b - 1.5, 0, 4.35, r=0)
        o.durchgang = True
        ab.append(o)
        n = int(round((b - a) / .97))
        br = (b - a) / n
        stab(g, 'TmTor', (a, 4.40, -TOR + .12), (b, 4.40, -TOR + .12), .14, .22)            # Laufschiene
        stab(g, 'TmTor', (a, .012, -TOR - .05), (b, .012, -TOR - .05), .10, .02)
        k0 = []
        for i in range(n):
            x = a + br * (i + .5)
            if any(p < x < q for p, q in frei):
                k0.append(i)
                continue
            torblatt(g, (a + br * i + .012, -TOR - .05), (a + br * (i + 1) - .012, -TOR - .05))
        if k0:
            # geöffnete Blätter stehen paarweise gefaltet an den Seiten der Durchfahrt
            l, r = a + br * k0[0], a + br * (k0[-1] + 1)
            for j, x in enumerate((l + .05, l + .13, r - .13, r - .05)):
                torblatt(g, (x, -TOR - .10), (x, -TOR - .10 + br), dick=.05)
            for p, q in ((a, l), (r, b)):
                g.kol([(p, -TOR + .05), (q, -TOR + .05), (q, -TOR - .12), (p, -TOR - .12)], 0, 4.3)
            for x in (l + .09, r - .09):
                g.kol([(x - .08, -TOR - .1), (x + .08, -TOR - .1), (x + .08, -TOR + .9), (x - .08, -TOR + .9)], 0, 4.3)
    zweischalig(g, t, 0, t.L, 0, 5.3, ab, 'TmPutz', 'TmWand', .30)
    for a, b in ((13.25, 18.1), (30.7, 32.4)):
        g.kol([(a, -TOR), (b, -TOR), (b, -TOR - .3), (a, -TOR - .3)], 0, 5)
    for a, b, f, yf, ya, yb in ((.3, B1, FW, TFW, TW, TW), (B1, 33.2, FO, TFO, 6.1, TO)):    # Giebelfeld innen über den Toren
        g.poly('TmWand', [(a, 5.2, -TOR - .30), (b, 5.2, -TOR - .30), (b, yb - .2, -TOR - .30), (f, yf - .2, -TOR - .30), (a, ya - .2, -TOR - .30)], n=(0, 0, -1), **N0)
    # Schildtafel, Uhr
    kasten(g, 'TmGelb', SUED - .07, SUED - .02, 3.1, 11.3, 5.0, 6.35)
    if not lmlib.GROB:
        g.scheibe(wand(SUED, 0, SUED, 33.6), FO, 7.1, [(.42, 0), (.42, .07), (.37, .09), (.37, .06)], 28, 'TmOrtgang', **N0)
        g.scheibe(wand(SUED, 0, SUED, 33.6), FO, 7.1, [(.37, .06), (0, .06)], 28, 'TmUhr', **N0)


def torblatt(g, a, b, dick=.06, hoch=4.3):
    """Blatt eines Falttors mit Sprossenfenster im oberen Drittel"""
    w = Wand([a, b])
    if lmlib.GROB:
        g.rect(w, 0, w.L, 0, hoch, 0, 'TmTor', **N0)
        return
    y0, y1 = 1.75, 3.25
    o = Oef(w, .15, w.L - .15, y0, y1, r=0)
    g.panel(w, 0, w.L, .03, hoch, [o], mat='TmTor', **N0)
    t = Geo()
    t.panel(w, 0, w.L, .03, hoch, [o], d=-dick, mat='TmTor', **N0)
    kehr(g, t)
    fenster(g, w, o, 'TmTor', tief=.03, br=.012, innen='TmTor', glas='TmGlas', dick=dick)
    m = w.L / 2
    g.box(w, m - .012, m + .012, y0, y1, -.045, -.015, 'TmTor', faces='flr', **N0)
    for j in range(1, 4):
        y = y0 + (y1 - y0) * j / 4
        g.box(w, .15, w.L - .15, y - .012, y + .012, -.045, -.015, 'TmTor', faces='ftb', **N0)
    for y in (.12, 1.55, 3.45, 4.12):
        g.box(w, .02, w.L - .02, y - .05, y + .05, 0, .02, 'TmTor', faces='ftb', **N0)
    for s in (0, w.L):
        V, N = w.map(np.full((2, 2), float(s)), np.array([[.03, .03], [hoch, hoch]]), np.array([[0, -dick], [0, -dick]]), np.broadcast_to(np.array([-1.0 if s == 0 else 1.0, 0, 0]), (2, 2, 3)))
        g.grid('TmTor', V, N, np.zeros((2, 2, 2)), **N0)


def strassenfront(g):
    w = wand(NORD, 0, SUED, 0)
    S = lambda u: NORD - u
    ops = []
    n = 18
    j = (NORD - 3.0) / n
    for i in range(n):
        u = 3.0 + i * j
        for c in (u + .35 + .25 * (j - .35) + .10, u + .35 + .75 * (j - .35) - .10):
            s = S(c)
            ops.append(industriefenster(g, w, s - .84, s + .84, 1.55, 4.30, 4, 5, rise=.34, tief=.16, innen='TmWand'))
    zweischalig(g, w, 0, w.L, 1.35, 5.20, ops, 'TmPutz', 'TmWand')
    zweischalig(g, w, 0, w.L, -.5, 1.35, [], 'TmSockel', 'TmWand')
    zweischalig(g, w, 0, w.L, 5.20, TW, [], 'TmPutz', 'TmWand')
    for o in ops:
        bogenring(g, w, o, .30, .035, 'TmZiegel')
        if not lmlib.GROB:
            for a, b in ((o.a - .24, o.a), (o.b, o.b + .24)):
                g.box(w, a, b, 3.72, 3.97, 0, .03, 'TmZiegel', faces='flrtb', **N0)
    for i in range(n + 1):                                              # Pfeiler
        s = S(3.0 + i * j)
        a, b = max(0, s - .35), min(w.L, s + .35)
        if i == 0:
            a, b = s - .35, w.L
        g.box(w, a, b, -.5, 1.30, 0, .14, 'TmZiegel', faces='flr', **N0)
        g.box(w, a, b, 1.50, 3.70, 0, .12, 'TmZiegel', faces='flr', **N0)
        g.box(w, a, b, 3.90, 5.20, 0, .12, 'TmZiegel', faces='flr', **N0)
        for y0, y1 in ((1.30, 1.50), (3.70, 3.90)):
            g.box(w, a - .02, b + .02, y0, y1, 0, .16, 'TmSand', faces='flrtb', **N0)
    g.box(w, 0, w.L, 1.35, 1.48, 0, .05, 'TmZiegel', faces='ftb', **N0)
    for y0, y1, d in ((5.20, 5.34, .07), (5.34, 5.62, .03), (5.62, 5.76, .10), (5.76, 5.94, .16)):
        g.box(w, 0, w.L, y0, y1, 0, d, 'TmZiegel', faces='ftb', **N0)
    if not lmlib.GROB:
        for s in np.arange(.3, w.L, .36):
            g.box(w, s, s + .16, 5.40, 5.62, .03, .09, 'TmZiegel', faces='flrb', **N0)
        for i in range(0, n + 1, 3):                                    # Fallrohre
            x, z = w.xz(S(3.0 + i * j) - .48, .10)
            g.lathe('TmBlech', (x, z), [(.05, 0), (.05, 5.9)], 8, **N0)
    g.kol([(0, .9), (.4, .9), (.4, -NORD), (0, -NORD)], -.5, 6)


def nordfront(g):
    """verputzter Giebel mit vier Bogenfenstern, Eckpfeiler mit Haube; rechts davon die Klinkerhalle mit den großen Stahlfenstern"""
    w = wand(NORD, B1, NORD, 0)                                        # s = B1 - v
    ops = [industriefenster(g, w, B1 - v - .80, B1 - v + .80, 1.15, 4.55, 4, 6, rise=.55, tief=.16) for v in (2.95, 5.85, 8.75)]
    ops.append(industriefenster(g, w, B1 - 12.25 - .50, B1 - 12.25 + .50, 2.95, 4.25, 2, 2, rise=.30, tief=.10, fluegel=False))
    t = durchgang(g, w, B1 - 12.25 - .62, B1 - 12.25 + .62, 0, 2.35)
    ops.append(t)
    zweischalig(g, w, 0, w.L, .30, 5.3, ops, 'TmPutz', 'TmWand')
    zweischalig(g, w, 0, w.L, -.3, .30, [t], 'TmSockel', 'TmWand')
    f = B1 - FW
    for z, n, m, h in ((0, -1, 'TmPutz', .35), (.4, 1, 'TmWand', -.15)):
        g.poly(m, [(B1, 5.3, -NORD + z), (0, 5.3, -NORD + z), (0, TW + h, -NORD + z), (FW, TFW + h, -NORD + z), (B1, TW + h, -NORD + z)], n=(0, 0, n), **N0)
    for (p, q), (r, s) in (((0, TW + .35), (FW, TFW + .35)), ((FW, TFW + .35), (B1, TW + .35))):
        stab(g, 'TmOrtgang', (p, q, -NORD + .18), (r, s, -NORD + .18), .46, .12)
        g.poly('TmPutz', [(p, q, -NORD + .36), (r, s, -NORD + .36), (r, s - .5, -NORD + .36), (p, q - .5, -NORD + .36)], n=(0, 0, 1), **N0)
    kasten(g, 'TmPutz', NORD - .5, NORD + .04, FW - .45, FW + .45, TFW - .1, TFW + .75)
    kasten(g, 'TmOrtgang', NORD - .58, NORD + .12, FW - .53, FW + .53, TFW + .75, TFW + .87)
    if not lmlib.GROB:
        g.scheibe(w, f, 6.95, [(.62, 0), (.62, .05), (.40, .05), (.40, -.10)], 28, 'TmZiegel', **N0)
        g.scheibe(w, f, 6.95, [(.40, -.10), (0, -.10)], 28, 'TmPutz', **N0)
        for a in range(4):
            x, y = .51 * math.cos(a * math.pi / 2), .51 * math.sin(a * math.pi / 2)
            g.box(w, f + x - .12, f + x + .12, 6.95 + y - .12, 6.95 + y + .12, 0, .07, 'TmSand', faces='flrtb', **N0)
        g.lathe('TmBlech', P(NORD + .10, 1.35), [(.05, 0), (.05, 5.6)], 8, **N0)
    # Eckpfeiler mit steinerner Haube
    a = 1.15
    e = lambda y0, y1, x, m: kasten(g, m, NORD - a + .0, NORD + .18 + x, -.18 - x, a - .1, y0, y1)
    for y0, y1, x, m in ((-.5, 1.30, .04, 'TmZiegel'), (1.30, 1.52, .09, 'TmSand'), (1.52, 2.65, 0, 'TmZiegel'), (2.65, 2.85, .05, 'TmSand'), (2.85, 4.25, 0, 'TmZiegel'), (4.25, 4.45, .05, 'TmSand'), (4.45, 5.45, 0, 'TmZiegel'),
                         (5.45, 5.60, .07, 'TmZiegel'), (5.60, 5.75, .14, 'TmZiegel'), (5.75, 5.95, .24, 'TmSand')):
        e(y0, y1, x, m)
    kasten(g, 'TmPutz', NORD - .98, NORD + .04, -.04, .94, 5.95, 7.05)
    kasten(g, 'TmOrtgang', NORD - 1.06, NORD + .12, -.12, 1.02, 7.05, 7.20)
    if not lmlib.GROB:
        for q in range(6):                                              # Haube: gestaffelte Viertelbögen
            t0, t1 = math.radians(90 * q / 6), math.radians(90 * (q + 1) / 6)
            r0 = .52 * math.cos(t0)
            kasten(g, 'TmOrtgang', NORD - .47 - r0, NORD - .47 + r0, .45 - r0, .45 + r0, 7.20 + .60 * math.sin(t0), 7.20 + .60 * math.sin(t1))
    g.kol([(-.2, -NORD - .2), (1.05, -NORD - .2), (1.05, -NORD + 1.1), (-.2, -NORD + 1.1)], -.5, 7)
    for x0, x1 in ((0, 12.25 - .62), (12.25 + .62, B1)):
        g.kol([(x0, -NORD), (x1, -NORD), (x1, -NORD + .4), (x0, -NORD + .4)], -.3, 5)
    # Klinkerhalle daneben
    k = wand(NORD - .05, 32.5, NORD - .05, B1)
    op = [industriefenster(g, k, a, a + 3.9, 1.35, 4.9, 8, 6, tief=.14, mat='TmZiegel', innen=None, glas='TmFensterdunkel', fluegel=False) for a in (1.0, 5.3, 9.6, 13.9)]
    zweischalig(g, k, 0, k.L, -.3, 5.55, op, 'TmZiegel')
    g.poly('TmPutz', [(32.5, 5.55, -NORD + .05), (B1, 5.55, -NORD + .05), (B1, 6.5, -NORD + .05), (23.5, 10.05, -NORD + .05), (32.5, 7.1, -NORD + .05)], n=(0, 0, -1), **N0)
    for (p, q), (r, s) in (((32.7, 7.1), (23.5, 10.1)), ((23.5, 10.1), (B1, 6.5))):
        stab(g, 'TmOrtgang', (p, q, -NORD + .1), (r, s, -NORD + .1), .40, .12)
    for v in (B1 + .25, 32.3):
        kasten(g, 'TmZiegel', NORD - .6, NORD + .12, v - .35, v + .35, -.3, 7.3)
        kasten(g, 'TmSand', NORD - .68, NORD + .2, v - .42, v + .42, 7.3, 7.5)
    g.box(k, 0, k.L, 5.40, 5.62, 0, .10, 'TmZiegel', faces='ftb', **N0)
    kasten(g, 'TmPutz', NORD - .5, NORD, 23.1, 23.9, 9.8, 10.8)
    g.kol([(B1, -NORD), (32.5, -NORD), (32.5, -NORD + 1), (B1, -NORD + 1)], -.3, 6)


def hofseite(g):
    """Wände zum Betriebshof. Fenster nach der Art der fotografierten Nordseite, Zahl und Teilung geschätzt"""
    def reihe(w, y0, y1, h, mat='TmPutz', fen=None, tore=(), kol=True, rise=0.0):
        ops = []
        for a, b in tore:
            o = Oef(w, a, b, 0, 4.4, r=0)
            ops.append(o)
            if lmlib.GROB:
                g.rect(w, a, b, 0, 4.4, .02, 'TmTor', **N0)
            else:
                n = max(2, int(round((b - a) / 1.0)))
                for i in range(n):
                    p, q = w.xz(a + (b - a) * i / n + .01, -.25), w.xz(a + (b - a) * (i + 1) / n - .01, -.25)
                    torblatt(g, p, q)
                for s, r in ((a, 1.0), (b, -1.0)):
                    V, N = w.map(np.full((2, 2), s), np.array([[0, 0], [4.4, 4.4]]), np.array([[0, -.3], [0, -.3]]), np.broadcast_to(np.array([r, 0, 0]), (2, 2, 3)))
                    g.grid(mat, V, N, np.zeros((2, 2, 2)), **N0)
                g.box(w, a, b, 4.38, 4.5, -.3, .02, 'TmTor', faces='fb', **N0)
        if fen:
            br, ab, fy0, fy1, c, r = fen
            n = int((w.L - .8) / ab)
            x0 = (w.L - n * ab) / 2
            for i in range(n):
                m = x0 + ab * (i + .5)
                if any(a - br / 2 - .2 < m < b + br / 2 + .2 for a, b in tore):
                    continue
                o = industriefenster(g, w, m - br / 2, m + br / 2, fy0, fy1, c, r, rise=rise, tief=.14, mat=mat, innen=None, glas='TmFensterdunkel', fluegel=False)
                ops.append(o)
                if rise:
                    bogenring(g, w, o, .26, .03, 'TmZiegel')
        zweischalig(g, w, 0, w.L, .4, h, ops, mat)
        zweischalig(g, w, 0, w.L, -.35, .4, [o for o in ops if o.y0 < .4], 'TmSockel')
        if kol:
            p, q = np.array(w.xz(0)), np.array(w.xz(w.L))
            n = np.array(w.n[0]) * .3
            g.kol([tuple(p), tuple(q), tuple(q - n), tuple(p - n)], -.3, h)
    O = lambda u0, u1, v: wand(u0, v, u1, v)
    S_ = lambda u, v0, v1: wand(u, v0, u, v1)
    N_ = lambda u, v0, v1: wand(u, v1, u, v0)
    bo = (1.5, 3.1, 1.5, 4.2, 4, 5)
    reihe(O(SUED + 3.8, 12.8, B2), 0, 0, 6.1, fen=bo, rise=.3)
    reihe(O(12.8, 33.0, 37.2), 0, 0, 4.1, fen=(1.9, 3.4, 1.3, 2.9, 4, 3))
    reihe(S_(12.8, B2, 37.2), 0, 0, 4.1, kol=True)
    reihe(O(33.0, 36.4, B2), 0, 0, 6.1)
    zweischalig(g, O(12.8, 36.4, B2), 0, 23.6, 4.0, 6.1, [], 'TmPutz')
    reihe(S_(36.4, B1, 39.6), 0, 0, 10.85)
    reihe(O(33.0, 46.4, 45.1), 0, 0, 6.45, fen=(1.9, 3.2, 1.3, 4.6, 4, 5))
    reihe(S_(33.0, 37.2, 45.1), 0, 0, 6.45, fen=(1.5, 2.6, 1.3, 4.6, 3, 5))
    reihe(N_(46.4, 33.0, 45.1), 0, 0, 6.45, fen=(1.5, 2.9, 1.3, 4.6, 3, 5))
    zweischalig(g, O(36.4, 44.2, 39.6), 0, 7.8, 6.3, 10.85, [], 'TmPutz')
    zweischalig(g, N_(44.2, B1, 39.6), 0, 25.3, 6.3, 10.85, [], 'TmPutz')
    zweischalig(g, wand(44.2, 13.95, 36.4, 13.95), 0, 7.8, 6.0, 10.85, [], 'TmPutz')
    for w in (S_(36.4, 13.9, 39.6), O(36.4, 44.2, 39.6), N_(44.2, 13.9, 39.6)):
        g.box(w, 0, w.L, 10.72, 10.98, -.1, .10, 'TmBlech', faces='flrtb', **N0)
    reihe(wand(46.4, 39.6, 44.2, 39.6), 0, 0, 6.45)
    reihe(O(44.2, 58.8, 32.7), 0, 0, 8.4, fen=(2.4, 3.6, 1.3, 5.2, 5, 6))
    # Querhallen: Hofseite mit Toren der Werkstattgleise, Giebel nach Osten
    reihe(S_(58.8, 32.7, 49.9), 0, 0, 6.9, mat='TmZiegel', fen=(2.3, 3.5, 1.3, 4.7, 5, 6), tore=[(13.9, 17.0)])
    reihe(S_(58.8, 59.0, 63.5), 0, 0, 6.9, mat='TmZiegel', tore=[(.7, 3.9)])
    reihe(S_(52.3, 49.9, 59.0), 0, 0, 6.35, mat='TmPutz', tore=[(.8, 4.0), (5.0, 8.2)])
    reihe(O(52.3, 58.8, 59.0), 0, 0, 6.35, mat='TmPutz')
    reihe(wand(58.8, 49.9, 52.3, 49.9), 0, 0, 6.35, mat='TmPutz')
    reihe(O(58.8, 62.7, 63.5), 0, 0, 6.9, mat='TmZiegel')
    reihe(S_(63.0, 63.5, 67.6), 0, 0, 7.5, mat='TmZiegel')
    reihe(O(63.0, 71.2, 67.6), 0, 0, 7.0, mat='TmZiegel', fen=(2.3, 3.4, 1.3, 4.7, 5, 6))
    for a, b, f in ((58.8, 80.6, 10.4), (80.6, 94.2, 9.65)):
        m = (a + b) / 2
        g.poly('TmPutz', [(67.6, 5.9, -a), (67.6, 5.9, -b), (67.6, 6.9, -b), (67.6, f - .1, -m), (67.6, 6.9, -a)], n=(1, 0, 0), **N0)
        for (p, q), (r, s) in (((a - .2, 6.95), (m, f + .05)), ((m, f + .05), (b + .1, 6.95))):
            stab(g, 'TmOrtgang', (67.7, q, -p), (67.7, s, -r), .30, .14)
    reihe(S_(71.2, 67.6, 72.4), 0, 0, 6.0)
    reihe(O(71.2, 80.0, 72.4), 0, 0, 6.0, fen=(1.9, 2.9, 1.3, 3.6, 4, 4))
    reihe(S_(80.0, 72.4, 76.9), 0, 0, 6.0)
    reihe(wand(80.1, 76.9, 94.2, 84.8), 0, 0, 6.0, fen=(1.9, 3.2, 1.3, 3.6, 4, 4))
    reihe(N_(94.2, 32.6, 84.8), 0, 0, 6.0, mat='TmZiegel', fen=(2.3, 3.6, 1.3, 4.7, 5, 6))
    zweischalig(g, N_(94.2, 32.6, 67.6), 0, 35.0, 6.0, 6.95, [], 'TmZiegel')
    reihe(O(94.2, NORD, 32.5), 0, 0, 6.9, mat='TmZiegel')


def tragwerk(g):
    """Binder aus Holz, graublau gestrichen, auf Stahlstützen zwischen den beiden Hallen"""
    if lmlib.GROB:
        return
    m = 'TmHolz'
    for i in range(18):
        u = 3.3 + .3 + JOCH * i
        if u > NORD - 1:
            break
        z = -u
        y = 4.75
        b = lambda v0, y0, v1, y1, br=.16, h=.22: stab(g, m, (v0, y0, z), (v1, y1, z), br, h)
        b(.4, y, B1, y, .18, .26)
        b(.4, TW - .30, FW, TFW - .36)
        b(FW, TFW - .36, B1, TW - .28)
        b(FW, y, FW, TFW - .30, .16, .16)
        b(FW, y + .15, 4.2, TW + .72, .12, .16)
        b(FW, y + .15, 10.8, TW + .74, .12, .16)
        b(2.6, y, 4.2, TW + .72, .10, .14)
        b(12.4, y, 10.8, TW + .74, .10, .14)
        if u < OST - 1:
            b(B1, y + .35, B2 - .1, y + .35, .18, .28)
            b(B1, 5.75, FO, TFO - .36)
            b(FO, TFO - .36, B2 - .1, TO - .32)
            b(FO, y + .35, FO, TFO - .3, .16, .16)
            for s in (-1, 1):
                b(FO, y + .5, FO + s * 4.6, TFO - .36 - 1.72, .12, .16)
                b(FO + s * 7.0, y + .35, FO + s * 4.6, TFO - .36 - 1.72, .10, .14)
            stuetze(g, u, B1, 5.95)
    for v, y in ((1.9, TW + .22), (4.0, TW + .95), (6.0, TFW - .68), (9.0, TFW - .68), (11.0, TW + .86), (12.9, TW + .18)):
        stab(g, m, (v, y, -3.2), (v, y, -NORD + .4), .12, .18)
    for v, y in ((16.5, 6.55), (19.0, 7.45), (21.6, 8.40), (26.0, 8.40), (28.6, 7.45), (31.2, 6.50)):
        stab(g, m, (v, y, -3.2), (v, y, -OST + .1), .12, .18)
    stab(g, 'TmHolz', (B1, 5.95, -3.2), (B1, 5.95, -OST), .22, .30)


def innenwaende(g):
    if lmlib.GROB:
        return
    # Wand zwischen Museum und Mittelbau, dahinter die Ausstellung
    w = wand(NORD - .3, B1 - .25, OST, B1 - .25)                       # Blick von Westen
    g.rect(w, 0, w.L, 0, 6.0, 0, 'TmWand', **N0)
    g.kol([(B1 - .25, -OST), (B1 + .2, -OST), (B1 + .2, -NORD), (B1 - .25, -NORD)], 0, 5.8)
    q = wand(OST, B1 - .2, OST, B2)
    g.rect(q, 0, q.L, 0, 5.9, 0, 'TmWand', **N0)
    g.poly('TmWand', [(B1 - .2, 5.9, -OST), (B2, 5.9, -OST), (FO, TFO - .15, -OST)], n=(0, 0, 1), **N0)
    g.kol([(B1 - .2, -OST), (B2, -OST), (B2, -OST - .3), (B1 - .2, -OST - .3)], 0, 5.8)
    o = wand(3.2, B2 - .30, OST, B2 - .30)                             # Ostwand, Blick von innen: Ansichtsseite nach Westen
    t = Geo()
    t.rect(o, 0, o.L, 0, 6.1, 0, 'TmWand', **N0)
    kehr(g, t)
    g.kol([(B2 - .3, -3), (B2, -3), (B2, -OST), (B2 - .3, -OST)], 0, 5.8)
    # Glaswand zur Ausstellung
    k = wand(TR, .4, TR, B1 - .25)
    d = durchgang(g, k, 1.2, 3.0, 0, 2.5, .12, 'TmHolz')
    ops = [d]
    for a in (3.5, 6.1, 8.7, 11.2):
        f = Oef(k, a, a + 2.2, 1.05, 3.7, r=0)
        fenster(g, k, f, 'TmHolz', tief=.04, br=.02, innen='TmHolz', glas='TmGlas', dick=.12)
        for i in range(1, 4):
            g.box(k, a + 2.2 * i / 4 - .015, a + 2.2 * i / 4 + .015, 1.05, 3.7, -.07, -.01, 'TmHolz', faces='flr', **N0)
        for j_ in range(1, 4):
            g.box(k, a, a + 2.2, 1.05 + 2.65 * j_ / 4 - .015, 1.05 + 2.65 * j_ / 4 + .015, -.07, -.01, 'TmHolz', faces='ftb', **N0)
        ops.append(f)
    zweischalig(g, k, 0, k.L, 0, 4.6, ops, 'TmWand', 'TmWand', .12)
    g.box(k, 0, k.L, 4.6, 4.7, -.14, .02, 'TmHolz', faces='ftb', **N0)
    for a, b in ((.4, 1.6), (3.4, B1 - .2)):
        g.kol([(a, -TR), (b, -TR), (b, -TR - .12), (a, -TR - .12)], 0, 4.5)
    # Pfeiler der Straßenwand innen, Heizungsrohre, Kabelrinnen
    for i in range(19):
        u = 3.0 + i * (NORD - 3.0) / 18
        kasten(g, 'TmWand', u - .3, u + .3, .38, .52, 0, 5.6)
    for y, r in ((.30, .045), (.48, .045), (4.45, .06)):
        g.tube('TmWand', [(.62, y, -3.6), (.62, y, -NORD + .8)], r, 8, **N0)
    for v in (4.4, 7.8, 11.1, 25.0):
        kasten(g, 'TmBlech', 4, TR - .5 if v < 14 else OST - .5, v - .05, v + .05, 4.98, 5.02)


def boeden(g):
    """Boden der Wagenhalle hell beschichtet mit Gruben, die Ausstellung rot gefliest"""
    def feld(mat, u0, u1, v0, v1, y=0.0):
        if u1 - u0 > .01 and v1 - v0 > .01:
            flaeche(g, mat, v0, v1, -u1, -u0, y, weite=2.75)
    V = [.4, B1]
    G = [1, 2, 3]
    def halle(u0, u1, v0, v1, gleise):
        x = v0
        for k in gleise:
            c = GL[k]
            a, b = GRUBEN[k]
            feld('TmBoden', u0, u1, x, c - .60)
            feld('TmBoden', u0, a, c - .60, c + .60)
            feld('TmBoden', b, u1, c - .60, c + .60)
            x = c + .60
        feld('TmBoden', u0, u1, x, v1)
    halle(TOR + .0, OST, .4, 17.9, [1, 2, 3])
    halle(OST, TR, .4, B1, [1, 2, 3])
    halle(TOR + .0, OST, 17.9, B2 - .3, [4, 5])
    feld('TmFliese', TR, NORD - .0, .4, B1 - .25)
    feld('TmPflaster', SUED - .3, TOR, .0, 33.6, -.012)
    for k, c in GL.items():
        a, b = GRUBEN[k]
        e = TR - 2.2 if k < 4 else OST - 1.5
        schiene(g, BOGEN[k] + [(e, c)])
        if lmlib.GROB:
            continue
        for s in (-1, 1):                                               # Grube: Wände, Boden, Lampen, Treppe
            g.poly('TmGrube', [(c + s * .60, 0, -a), (c + s * .60, 0, -b), (c + s * .60, -1.35, -b), (c + s * .60, -1.35, -a)], n=(-s, 0, 0), **N0)
            for u in np.arange(a + 1.5, b - 1, 4.0):
                kasten(g, 'TmRoehre', u, u + 1.1, c + s * .60, c + s * .56, -.42, -.34)
        flaeche(g, 'TmGrube', c - .60, c + .60, -b, -a, -1.35, weite=3)
        for u, n in ((a, -1), (b, 1)):
            g.poly('TmGrube', [(c - .6, 0, -u), (c + .6, 0, -u), (c + .6, -1.35, -u), (c - .6, -1.35, -u)], n=(0, 0, n), **N0)
        for i in range(6):
            kasten(g, 'TmGrube', b - .27 * (i + 1), b, c - .58, c + .58, -1.35 + .22 * (5 - i), -1.35 + .22 * (6 - i))
        schraegstreifen(g, a - .2, b + .2, c + .80, .15)
        schraegstreifen(g, a - .2, b + .2, c - .95, .15)
        for u0, u1 in DECKEL[k] + [(a - .05, a + 1.1)]:                  # gelbe Abdeckbohlen an den Querwegen
            kasten(g, 'TmGelb', u0, u1, c - .67, c + .67, -.03, .012)
        for s in (-1, 1):                                               # Prellklotz am Gleisende
            klotz(g, 'TmGelb', c + s * .75 - .16, c + s * .75 + .16, 0, .34, -e - .1, -e + .16)
    g.boden([P(SUED - .3, .0), P(SUED - .3, 33.6), P(TOR, 33.6), P(TOR, 0)], 0)
    g.boden([P(TOR, .3), P(TOR, B2), P(OST, B2), P(OST, .3)], 0)
    g.boden([P(OST, .3), P(OST, B1), P(NORD + .05, B1), P(NORD + .05, .3)], 0)


def leuchten(g):
    if lmlib.GROB:
        return
    for v, a, b in ((4.3, 5, TR - 1), (11.15, 5, TR - 1), (20.0, 5, OST - 1), (25.0, 5, OST - 1), (29.8, 5, OST - 1)):
        y = 4.55 if v < 14 else 4.9
        for u in np.arange(a, b - 2, 2.75):
            kasten(g, 'TmBlech', u, u + 1.6, v - .05, v + .05, y, y + .05)
            kasten(g, 'TmRoehre', u + .03, u + 1.57, v - .035, v + .035, y - .05, y)
    for u in np.arange(TR + 3, NORD - 2, 4.6):                          # Glockenlampen der Ausstellung
        for v in (4.0, 10.4):
            x, z = P(u, v)
            stange(g, 'TmSchwarz', [(x, 4.65, z), (x, 3.85, z)], .010, 5)
            g.lathe('TmLampenschirm', (x, z), [(.24, 3.58), (.20, 3.68), (.07, 3.78), (.05, 3.88), (0, 3.90)], 18, **N0)
            g.lathe('TmRoehre', (x, z), [(0, 3.57), (.07, 3.60), (.08, 3.66), (.05, 3.72)], 12, **N0)


def ausstellung(g):
    """Schaustücke nach Fotos: Stromabnehmer auf Sockeln, Fahrschalter, Radsatz, Gleiswagen, Vitrinen, Schilder, Signal, Fahnen"""
    if lmlib.GROB:
        return
    def sperre(u0, u1, v0, v1, h=1.1):
        g.kol([P(u0, v0), P(u1, v0), P(u1, v1), P(u0, v1)], 0, h)
    def karte(u, v, y, gier):
        h = Geo()
        prisma(h, 'TmGelb', [(-.10, 0), (.0, .17), (.006, .17), (.0, 0)], -.14, .14)
        for i in range(4):
            klotz(h, 'TmSchwarz', -.075 + i * .02, -.073 + i * .02, .058 + i * .034, .066 + i * .034, -.10, .10 - .03 * (i % 2))
        versetzt(g, h, (v, y, -u), gier)
    # Stromabnehmer, der hintere aufgestellt
    for u, hub in ((70.0, .9), (73.6, 1.25)):
        h = Geo()
        klotz(h, 'TmSand', -.25, .25, 0, 1.05, -.25, .25)
        klotz(h, 'TmHolz', -1.1, 1.1, 1.05, 1.13, -.6, .6)
        stromabnehmer(h, 0, 1.13, hub, 'TwEisen' if hub < 1 else 'TwRotT')
        versetzt(g, h, (11.6, 0, -u), 90)
        sperre(u - .6, u + .6, 11.35, 11.85, 1.0)
        karte(u - .62, 11.6, 1.13, -90)
    # Fahrschalter in einer Reihe
    for i, (m, a) in enumerate((('TwHolzRot', 'alt'), ('TwDunkelgrau', 'alt'), ('TwGruengrau', 'neu'), ('TwDunkelgrau', 'neu'), ('TwHolzRot', 'alt'))):
        h = Geo()
        klotz(h, 'TwHolzDunkel', -.35, .35, 0, .12, -.35, .35)
        fahrschalter(h, 0, 0, .12, 1, m, a)
        versetzt(g, h, (1.5, 0, -(66 + i * 1.5)), 0)
        sperre(66 + i * 1.5 - .3, 66 + i * 1.5 + .3, 1.2, 1.8)
        karte(66 + i * 1.5 + .32, 1.95, .12, 90)
    # Gleis mit flachem Gleiswagen, darauf Werkzeug und Karten
    h = Geo()
    for s in (-1, 1):
        klotz(h, 'TmSchiene', -4.0, 4.0, 0, .05, s * .725, s * .725 + s * .06)
    achsen = (1.7, .30)
    for q in (-1, 1):
        for s in (1, -1):
            rad(h, q * .85, .80, .30, s, mat='TwSchwarz', reif='TwStahl', breit=.10, nabe=.08, segs=20)
        h.tube('TwSchwarz', [(q * .85, .35, -.7), (q * .85, .35, .7)], .05, 8, **N0)
    klotz(h, 'TmOliv', -2.3, 2.3, .58, .72, -.95, .95)
    klotz(h, 'TmOliv', -2.1, 2.1, .40, .58, -.62, -.52)
    klotz(h, 'TmOliv', -2.1, 2.1, .40, .58, .52, .62)
    klotz(h, 'TwHolzGrau', -2.25, 2.25, .72, .76, -.90, .90)
    for x, z, l in ((-1.5, .2, .8), (-.3, -.3, 1.1), (.9, .25, .7), (1.7, -.2, .5)):
        h.tube('TwStahl', [(x - l / 2, .80, z), (x + l / 2, .80, z + .12)], .03, 6, **N0)
        klotz(h, 'TwSchwarz', x - .12, x + .12, .76, .90, z + .2, z + .36)
    for x in (-1.7, -.4, .8, 1.9):
        k = Geo()
        prisma(k, 'TmGelb', [(-.10, 0), (.0, .17), (.006, .17), (.0, 0)], -.14, .14)
        versetzt(h, k, (x, .77, .72), -90)
    versetzt(g, h, (6.6, 0, -71.5), 90)
    sperre(69.1, 73.9, 5.6, 7.6)
    # Radsatz mit Motor
    h = Geo()
    for s in (1, -1):
        rad(h, 0, .80, .41, s, mat='TwRahmen', reif='TwStahl', breit=.11, nabe=.11, segs=32)
    h.tube('TwStahl', [(0, .41, -.95), (0, .41, .95)], .055, 12, **N0)
    bahnlib.dreh_x(h, 'TwRahmen', [(.25, 0), (.25, .24), (.95, .24), (.95, 0)], .41, 0, 18)
    versetzt(g, h, (6.6, .03, -79.5), 0)
    for s in (-1, 1):
        kasten(g, 'TwHolzDunkel', 79.5 + s * .76 - .07, 79.5 + s * .76 + .07, 5.9, 7.7, 0, .03)
    sperre(78.6, 80.4, 6.1, 7.7, .9)
    karte(80.45, 6.6, 0, 90)
    # Vitrinen
    for u, v in ((83.5, 1.35), (86.1, 1.35), (88.7, 1.35), (91.3, 1.35), (84.0, 12.9), (86.8, 12.9), (89.6, 12.9)):
        kasten(g, 'TwHolzDunkel', u - 1.05, u + 1.05, v - .38, v + .38, 0, .82)
        for a in (-1.03, 1.03):
            for b in (-.36, .36):
                kasten(g, 'TwChromMatt', u + a - .012, u + a + .012, v + b - .012, v + b + .012, .82, 1.72)
        kasten(g, 'TwChromMatt', u - 1.05, u + 1.05, v - .38, v + .38, 1.72, 1.75)
        vor, g.grp = g.grp, 'glas'
        for w in (Wand([P(u - 1.03, v - .37), P(u + 1.03, v - .37)][::-1]), Wand([P(u - 1.03, v + .37), P(u + 1.03, v + .37)])):
            g.rect(w, 0, w.L, .82, 1.72, 0, 'TmGlas', **N0)
        g.grp = vor
        kasten(g, 'TwWeiss', u - 1.0, u + 1.0, v - .34, v + .34, .82, .84)
        for i in range(6):
            x = u - .85 + i * .34
            m = ('TwMessing', 'TwHolzRot', 'TwIsolator', 'TwSchwarz', 'TwGruengrau', 'TwStahl')[(i * 5 + int(u)) % 6]
            X, Z = P(x, v + .08 * (-1) ** i)
            r = .05 + .02 * (i % 3)
            g.lathe(m, (X, Z), [(r, .84), (r * .7, .90 + .03 * (i % 2)), (r, .97), (r * .4, 1.02 + .05 * (i % 3)), (0, 1.03 + .05 * (i % 3))], 12, **N0)
        sperre(u - 1.1, u + 1.1, v - .42, v + .42, 1.7)
    # alte Haltestellenschilder, Lichtsignal
    for u, v, m, art in ((76.4, 12.9, 'TmGelb', 'H'), (78.0, 12.9, 'TwWeiss', 'H'), (79.6, 12.9, 'TmGruen', 'S'), (64.0, 12.6, 'TwSchwarz', 'L')):
        x, z = P(u, v)
        g.lathe('TmSchwarz', (x, z), [(.22, 0), (.22, .05), (.035, .07), (.035, 2.6), (0, 2.62)], 12, **N0)
        if art == 'L':
            klotz(g, 'TwSchwarz', x - .14, x + .14, 1.9, 2.75, z - .15, z + .15)
            w = Wand([(x - .145, z - .15), (x - .145, z + .15)])
            for i, c in enumerate(('TwRotlicht', 'TwOrange', 'TmGruen')):
                g.scheibe(w, .15, 2.60 - i * .27, [(.095, 0), (.09, .05), (0, .03)], 14, c, **N0)
        else:
            klotz(g, m, x - .02, x + .02, 2.0, 2.65, z - .30, z + .30)
            klotz(g, 'TmSchwarz', x - .024, x + .024, 1.97, 2.0, z - .31, z + .31)
        sperre(u - .2, u + .2, v - .2, v + .2, 2)
    # Fahnenketten unter den Bindern
    for u in (67.0, 76.0, 85.0):
        L = [(v, 4.35 - .35 * math.sin((v - 1) / 12 * math.pi), -u) for v in np.linspace(1, 13, 13)]
        g.tube('TwWeiss', L, .006, 4, **N0)
        for i, (a, b) in enumerate(zip(L, L[1:])):
            p = [(a[0] + (b[0] - a[0]) * .2, a[1] - .01, -u), (a[0] + (b[0] - a[0]) * .8, b[1] - .01, -u), ((a[0] + b[0]) / 2, a[1] - .42, -u)]
            for n in (1, -1):
                g.poly(('TmGelb', 'TwRotT', 'TmGruen', 'TwWeiss', 'TmBlau')[i % 5], p, n=(0, 0, n), **N0)
    # Stellwände für die Bildtafeln, deren Inhalt das Spiel setzt
    for u, v, q in TAFELN:
        kasten(g, 'TwWeiss', u - 1.25, u + 1.25, v - .02, v + .02, .55, 2.25)
        for a in (-1.2, 1.2):
            kasten(g, 'TwChromMatt', u + a - .03, u + a + .03, v - .035, v + .035, 0, 2.3)
            kasten(g, 'TwChromMatt', u + a - .03, u + a + .03, v - .3, v + .3, 0, .03)
        sperre(u - 1.3, u + 1.3, v - .08, v + .08, 2.2)
    for u, v in ((82.0, 9.6), (94.5, 6.0), (94.5, 8.6)):                       # Holzbänke
        h = Geo()
        holzbank(h, 0, -.85, .85, 0, 1, 'TwHolzDunkel')
        versetzt(g, h, (v, 0, -u), 90)
        sperre(u - .1, u + .45, v - .85, v + .85, .8)
    # Kasse neben dem Eingang
    kasten(g, 'TwHolzDunkel', 95.6, 96.2, 9.2, 10.9, 0, 1.05)
    kasten(g, 'TwHolz', 95.5, 96.3, 9.1, 11.0, 1.05, 1.09)
    sperre(95.5, 96.3, 9.1, 11.0)


# Aufstellung der Wagen: u und v der Wagenmitte, Front nach Süden. Welcher Wagen wo steht, ist angenommen und wechselt auch in Wirklichkeit
WAGENPLATZ = {'tw_309': (14.0, 6.1, True), 'bw_87': (22.5, 6.1, True), 'tw_1587': (35.3, 6.1, True), 'bw_1413': (47.1, 6.1, True),
              'tw_1820': (16.4, 9.5, True), 'bw_1219': (28.0, 9.5, True), 'tw_1644': (40.0, 9.5, True), 'bw_1135': (50.8, 9.5, True),
              'tw_1716': (17.26, 12.8, False), 'bw_1314': (30.9, 12.8, False), 'tw_937': (43.0, 12.8, False), 'bw_307': (52.5, 12.8, False),
              'tw_1734': (12.05, 22.9, True), 'bw_2015': (27.0, 22.9, True), 'tw_2000': (27.3, 27.1, False), 'bw_272': (12.4, 27.1, False)}
# Pulttafeln an den Wagen: u, v, Blickrichtung (s, w, o), schmal in den engen Gassen
PULTE = {'tw_309': (14.0, 4.5, 'w', 0), 'bw_87': (22.5, 4.5, 'w', 0), 'tw_1587': (33.0, 4.5, 'w', 0), 'bw_1413': (47.1, 4.5, 'w', 0),
         'tw_1820': (9.0, 7.7, 's', 0), 'bw_1219': (23.2, 8.12, 's', 1), 'tw_1644': (34.5, 8.12, 's', 1), 'bw_1135': (45.5, 8.12, 's', 1),
         'tw_1716': (17.3, 15.0, 'o', 0), 'bw_1314': (28.4, 15.0, 'o', 0), 'tw_937': (38.5, 11.45, 's', 1), 'bw_307': (47.6, 11.45, 's', 1),
         'tw_1734': (12.0, 21.2, 'w', 0), 'bw_2015': (27.0, 21.2, 'w', 0), 'tw_2000': (26.0, 28.9, 'o', 0), 'bw_272': (12.4, 28.9, 'o', 0)}


def pulte(g):
    if lmlib.GROB:
        return
    for u, v, blick, schmal in PULTE.values():
        h = Geo()
        b, t = (.23, .33) if schmal else (.54, .36)
        c, s = math.cos(math.radians(58)), math.sin(math.radians(58))      # Platte 58 Grad gegen die Waagerechte
        q = lambda a, d: (1.06 + a * s + d * c, -a * c + d * s)             # Höhe und Tiefe eines Punkts der Platte
        for m, r, d0, d1 in (('TmSchwarz', .025, -.03, 0), ('TwWeiss', 0, 0, .006)):
            (y0, z0), (y1, z1), (y2, z2), (y3, z3) = q(-t - r, d0), q(t + r, d0), q(t + r, d1), q(-t - r, d1)
            e = b + r
            for A, n in (([(-e, y3, z3), (e, y3, z3), (e, y2, z2), (-e, y2, z2)], (0, c, s)), ([(-e, y0, z0), (e, y0, z0), (e, y1, z1), (-e, y1, z1)], (0, -c, -s)),
                         ([(-e, y1, z1), (e, y1, z1), (e, y2, z2), (-e, y2, z2)], (0, s, -c)), ([(-e, y0, z0), (e, y0, z0), (e, y3, z3), (-e, y3, z3)], (0, -s, c)),
                         ([(e, y0, z0), (e, y1, z1), (e, y2, z2), (e, y3, z3)], (1, 0, 0)), ([(-e, y0, z0), (-e, y1, z1), (-e, y2, z2), (-e, y3, z3)], (-1, 0, 0))):
                h.poly(m, A, n=n, **N0)
        for x in ((0,) if schmal else (-.38, .38)):
            klotz(h, 'TmSchwarz', x - .025, x + .025, 0, 1.03, -.06, -.02)
            klotz(h, 'TmSchwarz', x - .05, x + .05, 0, .02, -.22, .18)
        x, z = P(u, v)
        versetzt(g, h, (x, 0, z), {'s': 0, 'o': 90, 'w': -90}[blick])
        b, t = (b, .15) if blick == 's' else (.15, b)
        g.kol([(x - b, z - t), (x + b, z - t), (x + b, z + t), (x - b, z + t)], 0, 1.3)


TAFELN = [(64.5, 9.9, 1), (76.8, 3.6, 1), (88.0, 7.0, 1)]


def halleneinrichtung(g):
    """Absperrketten, Werkbank und Regale an der Nordwand der Osthalle, Masten, Hinweisschilder"""
    if lmlib.GROB:
        return
    def pfosten(u, v):
        x, z = P(u, v)
        g.lathe('TmSchwarz', (x, z), [(.17, 0), (.17, .05), (.05, .09), (0, .09)], 12, **N0)
        for i in range(5):
            g.lathe('TmGelb' if i % 2 == 0 else 'TmSchwarz', (x, z), [(.022, .09 + .17 * i), (.022, .26 + .17 * i), (0, .261 + .17 * i)], 8, **N0)
        return (x, .90, z)
    def kette(a, b):
        A, B = np.array(pfosten(*a)), np.array(pfosten(*b))
        n = max(4, int(np.linalg.norm(A - B) / .28))
        Q = [A + (B - A) * i / n - np.array([0, .30 * math.sin(math.pi * i / n), 0]) for i in range(n + 1)]
        for i, (p, q) in enumerate(zip(Q, Q[1:])):
            g.tube('TwRotT' if i % 2 else 'TwWeiss', [p, q], .010, 5, **N0)
    for k in (1, 2, 3):
        kette((6.3, GL[k] - .85), (6.3, GL[k] + .85))
    for i in range(3):                                                   # Werkbank
        u, v = 35.9, 16.2 + i * 2.1
        kasten(g, 'TwHolzGrau', u - .65, u + .2, v - 1.0, v + 1.0, .84, .90)
        kasten(g, 'TwGruengrau', u - .55, u + .15, v - .95, v - .4, 0, .84)
        kasten(g, 'TwGruengrau', u - .55, u + .15, v + .4, v + .95, 0, .84)
        kasten(g, 'TwStahl', u - .5, u - .3, v - .2, v + .0, .90, 1.10)
        for a, m in ((-.7, 'TwRotT'), (-.3, 'TwDunkelgrau'), (.3, 'TmBlau'), (.6, 'TwStahl')):
            kasten(g, m, u - .1, u + .1, v + a, v + a + .18, .90, 1.02 + .1 * abs(a))
        kasten(g, 'TwHolz', u + .36, u + .40, v - 1.0, v + 1.0, 1.15, 2.05)
    g.kol([P(35.2, 15.2), P(35.2, 21.5), P(36.3, 21.5), P(36.3, 15.2)], 0, 1.0)
    for i in range(3):                                                   # Regale
        v0 = 28.6 + 1.5 * i
        for y in (.1, .65, 1.2, 1.75):
            kasten(g, 'TmBlech', 35.6, 36.1, v0, v0 + 1.4, y, y + .03)
            for j in range(4):
                kasten(g, ('TwSchwarz', 'TwGruengrau', 'TwHolzRot', 'TwStahl', 'TwDunkelgrau')[(i * 3 + j * 2 + int(y * 7)) % 5], 35.68, 36.02, v0 + .08 + j * .33, v0 + .34 + j * .33, y + .03, y + .20 + .05 * ((i + j) % 3))
        for a in (0, 1.38):
            for b in (35.6, 36.07):
                kasten(g, 'TmBlech', b, b + .03, v0 + a, v0 + a + .03, 0, 2.0)
    g.kol([P(35.5, 28.5), P(35.5, 33), P(36.2, 33), P(36.2, 28.5)], 0, 2.0)


def einfahrt(g):
    """Schiebetor an der Trachenberger Straße, aufgeschoben, und die alte Haltestellensäule neben dem Eingang"""
    y0 = -.16
    for u in (-11.6, -19.2):
        kasten(g, 'TmStahl', u - .09, u + .09, 1.22, 1.40, y0 - .3, 2.05)
        g.kol([P(u - .1, 1.2), P(u + .1, 1.2), P(u + .1, 1.42), P(u - .1, 1.42)], y0, 2)
    if lmlib.GROB:
        return
    w = wand(-4.0, 1.55, -11.4, 1.55)                                   # Torblatt steht hinter dem Zaun vor der Halle
    for y in (.06, .95, 1.80):
        g.box(w, 0, w.L, y - .035, y + .035, 0, .06, 'TmStahl', faces='fbtlr', **N0)
    for i in range(int(w.L / .14) + 1):
        g.box(w, .14 * i, .14 * i + .025, .06, 1.80, .015, .045, 'TmStahl', faces='fblr', **N0)
    for s in (0, w.L / 2, w.L - .06):
        g.box(w, s, s + .06, .0, 1.84, -.005, .065, 'TmStahl', faces='fblr', **N0)
    g.kol([P(-4.0, 1.5), P(-11.4, 1.5), P(-11.4, 1.62), P(-4.0, 1.62)], y0, 1.8)
    g.box(w, 1.6, 4.4, .55, 1.45, .066, .078, 'TmGelb', faces='fblrt', **N0)
    x, z = P(-2.6, 3.4)                                                 # Säule
    g.lathe('TmGruen', (x, z), [(.34, y0), (.34, .22), (.28, .28), (.28, 2.35), (.34, 2.40), (.34, 2.50), (.30, 2.58), (.20, 2.72), (.06, 2.80), (.06, 2.92), (0, 2.96)], 20, **N0)
    for a in (0, math.pi / 2, math.pi, math.pi * 1.5):
        c, s = math.cos(a), math.sin(a)
        q = Wand([(x + .285 * c + .17 * s, z + .285 * s - .17 * c), (x + .285 * c - .17 * s, z + .285 * s + .17 * c)][::-1])
        g.rect(q, 0, q.L, 1.0, 1.95, .008, 'TwWeiss', **N0)
    g.kol([(x - .3, z - .3), (x + .3, z - .3), (x + .3, z + .3), (x - .3, z + .3)], y0, 2.5)


def bau():
    g = Geo()
    einfahrt(g)
    daecher(g)
    suedfront(g)
    strassenfront(g)
    nordfront(g)
    hofseite(g)
    tragwerk(g)
    innenwaende(g)
    boeden(g)
    leuchten(g)
    ausstellung(g)
    halleneinrichtung(g)
    pulte(g)
    return g


def strahler():
    L = [((v, 4.6, -float(u)), 95.0) for v in (4.3, 11.15) for u in np.arange(6, TR, 5.5)]
    L += [((v, 5.0, -float(u)), 110.0) for v in (20.0, 29.0) for u in np.arange(6, OST, 5.5)]
    L += [((v, 3.7, -float(u)), 75.0) for v in (4.0, 10.4) for u in np.arange(TR + 3, NORD - 2, 4.6)]
    L += [((v, 4.4, 0.2), 70.0) for v in (6.0, 12.0, 22.0, 28.0)]
    return L
