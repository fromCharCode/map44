"""Betonriegel des UFA-Kristallpalasts: acht Säle in einem auskragenden Sichtbetonkörper, darunter das zurückgesetzte Foyer (Coop Himmelb(l)au, 1998).

Belegt: acht Säle auf fünf Geschossen in einem Riegel aus Sichtbeton. Gemessen: alle Kanten der Auskragung, Arbeitsfugen, Kronen, Foyer mit
Balkon, Keilbalken, Stützen und Türen aus zwei bis vier angepassten Fotos, Dachhöhen und Dachaufbauten aus dem amtlichen Oberflächenmodell.
Angenommen: Räume hinter dem Glas, Türen und Leuchten hinter dem Gitter, Einzelheiten der Dachgeräte.
"""
from uflib import *

MITTE = (18.0, -9.3)
INFO = info('uf_beton.glb', MITTE, ao_weite=5.0, teilhoehe=9.0, notes='Kanten und Fugen aus angepassten Fotos, Dach aus DOM1, Räume angenommen')
Y0 = 1.80
KW = lambda x: 27.45
KO = lambda x: float(np.interp(x, [p[0] for p in KRONE], [p[1] for p in KRONE]))
SUE, NOR, WES, OES, AUF, AB = (0, 0, 1), (0, 0, -1), (-1, 0, 0), (1, 0, 0), (0, 1, 0), (0, -1, 0)
W1, W2 = (-18.88, 27.45, 0.0), (-9.08, 27.45, BAR_N)
U1, U2 = (-13.56, 12.96, 0.0), (-2.50, 9.10, BAR_N)          # Kante der Auskragung
SOF = lambda z: 12.96 + z * (12.96 - 9.10) / -BAR_N
HALLE_TOR = (3.2, 21.0, 4.30)                                # Durchgang vom Foyer in den Kristall


def waende(g):
    # Westwand der Auskragung, um etwa 20 Grad nach vorn geneigt
    e = beton(g, [W1, W2, U2, U1], (-1, -.3, -.4), KW)
    # Südwand
    o = [(p[0], p[1], 0) for p in reversed(KRONE)]
    beton(g, [U1, (0, 12.96, 0), (0, 6.85, 0), (STUFE_X, 6.85, 0), (STUFE_X, 27.45, 0), W1], SUE, KW)
    beton(g, [(23.4, TIEF, 0), (STUFE_X, TIEF, 0), (STUFE_X, 6.85, 0), (23.4, 6.85, 0)], SUE)
    beton(g, [(STUFE_X, TIEF, 0), (NO_X, TIEF, 0), (NO_X, 12.3, 0), (NO_XO, 12.3, 0)] + o, SUE, KO)
    beton(g, [(21.6, 1.7, 0), (23.4, 1.7, 0), (23.4, 6.85, 0), (21.6, 6.85, 0)], SUE)
    # Nordwand, größtenteils Rückwand der Glashalle
    n = [(p[0], p[1], BAR_N) for p in KRONE]
    x0, x1, y1 = HALLE_TOR
    beton(g, [W2, U2, (0, 9.10, BAR_N), (0, 4.45, BAR_N), (x0, 4.45, BAR_N), (x0, y1, BAR_N), (x1, y1, BAR_N), (STUFE_X, y1, BAR_N), (STUFE_X, 27.45, BAR_N)], NOR, KW)
    beton(g, [(x1, 1.7, BAR_N), (STUFE_X, 1.7, BAR_N), (STUFE_X, y1, BAR_N), (x1, y1, BAR_N)], NOR)
    beton(g, [(STUFE_X, TIEF, BAR_N), (STUFE_X, 21.75, BAR_N)] + n[1:] + [(NO_XO, 12.3, BAR_N), (NO_X, 12.3, BAR_N), (NO_X, TIEF, BAR_N)], NOR, KO)
    # Ostseite: unten 2,75 m zurückgesetzt
    beton(g, [(NO_X, TIEF, 0), (NO_X, TIEF, BAR_N), (NO_X, 12.3, BAR_N), (NO_X, 12.3, 0)], OES)
    beton(g, [(NO_XO, 12.3, 0), (NO_XO, 12.3, BAR_N), (NO_XO, 25.27, BAR_N), (NO_XO, 25.27, 0)], OES, KO)
    beton(g, [(NO_X, 12.3, 0), (NO_XO, 12.3, 0), (NO_XO, 12.3, BAR_N), (NO_X, 12.3, BAR_N)], AB)
    beton(g, [(STUFE_X, 21.2, 0), (STUFE_X, 21.2, BAR_N), (STUFE_X, 27.45, BAR_N), (STUFE_X, 27.45, 0)], OES, KW)
    # Untersicht der Auskragung und Wand des Kastens darunter
    beton(g, [U1, U2, (0, 9.10, BAR_N), (0, 12.96, 0)], AB)
    beton(g, [(0, 4.45, BAR_N), (0, 4.45, 0), (0, 12.96, 0), (0, 9.10, BAR_N)], WES)
    if lmlib.GROB:
        return
    # Arbeitsfugen, in Fugenhöhe rund um den Riegel; knapp darüber die zweite Schalungskante
    for y, b in ((26.93, .035), (22.54, .04), (22.84, .014), (17.18, .04), (17.46, .014), (13.28, .04)):
        a = [e.uv(q) for q in (W1, W2, U2, U1)]
        gi = Gitter(e, ((1, 0), (0, e.uv(e.bei(y=y, z=-9.0))[1]), (0, 5.0)), ((0, 1), (0, 0), (9.0, 0)))
        q = gi.linie(0, a, 0)
        if q:
            e.stab(g, 'UFuge', q[0], q[1], b, 0, .004, 'f')
        x = float(np.interp(y, [U1[1], W1[1]], [U1[0], W1[0]]))
        w = Wand([(x, 0), (STUFE_X if y > 21 else NO_XO, 0)])
        g.rect(w, 0, w.L, y - b / 2, y + b / 2, .004, 'UFuge', **N0)
        x = float(np.interp(y, [U2[1], W2[1]], [U2[0], W2[0]]))
        w = Wand([(STUFE_X if y > 21 else NO_XO, BAR_N), (x, BAR_N)])
        g.rect(w, 0, w.L, y - b / 2, y + b / 2, .004, 'UFuge', **N0)
        if 12.4 < y < 25:
            w = Wand([(NO_XO, 0), (NO_XO, BAR_N)])
            g.rect(w, 0, w.L, y - b / 2, y + b / 2, .004, 'UFuge', **N0)
    w = Wand([(0, BAR_N), (0, 0)])
    for y in (6.95, 6.60, 8.72):
        g.rect(w, 0, w.L, y - .012, y + .012, .004, 'UFuge', **N0)


def daecher(g):
    a, h, t = .32, 26.85, 0
    I = [(W1[0] + .45, -a), (W2[0] + .45, BAR_N + a), (STUFE_X - a, BAR_N + a), (STUFE_X - a, -a)]
    A = [W1[::2], W2[::2], (STUFE_X, BAR_N), (STUFE_X, 0)]
    vieleck(g, 'UDachbahn', [(x, h, z) for x, z in I], AUF, 4.0)
    for i in range(4):
        p, q, r, s = A[i], A[(i + 1) % 4], I[(i + 1) % 4], I[i]
        vieleck(g, 'UKrone', [(p[0], 27.45, p[1]), (q[0], 27.45, q[1]), (r[0], 27.45, r[1]), (s[0], 27.45, s[1])], AUF, 4.0)
        m = np.array([(I[0][0] + I[2][0]) / 2 - (r[0] + s[0]) / 2, 0, (I[0][1] + I[2][1]) / 2 - (r[1] + s[1]) / 2])
        vieleck(g, 'UBetonG', [(s[0], h, s[1]), (r[0], h, r[1]), (r[0], 27.45, r[1]), (s[0], 27.45, s[1])], m, 4.0)
    if not lmlib.GROB:                                       # helle Folie auf der Osthälfte
        vieleck(g, 'UFolie', [(-3.2, h + .012, -a - .4), (-3.2, h + .012, BAR_N + a + .4), (24.2, h + .012, BAR_N + a + .4), (24.2, h + .012, -a - .4)], AUF, 4.0)
    # flacheres, leicht gekrümmtes Dach im Nordosten
    for (xa, ya), (xb, yb) in zip(KRONE[:-1], KRONE[1:]):
        ob = xb - a if xb > 54 else xb
        d = .35
        vieleck(g, 'UDachbahn', [(xa, ya - d, -a), (ob, yb - d, -a), (ob, yb - d, BAR_N + a), (xa, ya - d, BAR_N + a)], AUF, 5.0)
        for z0, z1, s in ((0, -a, 1), (BAR_N, BAR_N + a, -1)):
            vieleck(g, 'UKrone', [(xa, ya, z0), (xb, yb, z0), (ob, yb, z1), (xa, ya, z1)], AUF, 5.0)
            vieleck(g, 'UBetonG', [(xa, ya - d, z1), (ob, yb - d, z1), (ob, yb, z1), (xa, ya, z1)], (0, 0, -s), 5.0)
    vieleck(g, 'UKrone', [(NO_XO, 25.27, 0), (NO_XO, 25.27, BAR_N), (NO_XO - a, 25.27, BAR_N), (NO_XO - a, 25.27, 0)], AUF, 5.0)
    vieleck(g, 'UBetonG', [(NO_XO - a, 24.9, 0), (NO_XO - a, 24.9, BAR_N), (NO_XO - a, 25.27, BAR_N), (NO_XO - a, 25.27, 0)], WES, 5.0)
    # Lüftung: drei Kästen im Westen, zwei Reihen Lüfter auf weißen Geräten, Schüsseln
    for x0, x1, z0, z1, y in ((-10.0, -6.2, -14.8, -13.0, 28.75), (-13.6, -11.2, -6.0, -.9, 28.65), (-6.0, -4.1, -6.0, -2.2, 29.55)):
        geraet(g, x0, x1, z0, z1, h, y)
    for i in range(6):
        x = 7.4 + 2.62 * i
        geraet(g, x, x + 2.45, -14.6, -11.4, h + .35, 28.45, fuss=h)
        for z in (-13.8, -12.2):
            g.lathe('UGeraet', (x + 1.22, z), [(.62, 28.45), (.62, 28.72), (.55, 28.72), (.55, 28.50)], 6 if lmlib.GROB else 20, **N0)
            deckel(g, 'USchatten', [(x + 1.22 + .56 * math.cos(6.2832 * k / 16), z + .56 * math.sin(6.2832 * k / 16)) for k in range(16)], 28.52)
    if lmlib.GROB:
        return
    for x, z, r in ((1.5, -3.2, .55), (3.6, -4.0, .42)):       # Empfangsschüsseln auf Masten
        g.tube('UStahl', [(x, h, z), (x, h + 1.3, z)], .035, 6, **N0)
        n = v3((-.25, .52, .82))
        n /= np.linalg.norm(n)
        a = np.cross((0, 1, 0), n)
        a /= np.linalg.norm(a)
        b = np.cross(n, a)
        c = v3((x, h + 1.45, z)) + n * .18
        R = [[c + n * (.16 * (q / r) ** 2 * r - .1) + (a * math.cos(t) + b * math.sin(t)) * q for t in np.linspace(0, 6.2832, 17)] for q in (0.001, r * .5, r)]
        for i in range(2):
            for j in range(16):
                q = [R[i][j], R[i + 1][j], R[i + 1][j + 1], R[i][j + 1]]
                for s in (1, -1):
                    vieleck(g, 'UGeraet', [p - n * .006 * (s < 0) for p in q], n * s, None)
        g.tube('UStahl', [c + a * 0 - b * r * .9, c + n * r * .9], .012, 4, **N0)
    w = Wand([(STUFE_X, -1.0), (STUFE_X, BAR_N + 1)])           # Lüftungsgitter und Tür in der Stufe zwischen den Dächern
    g.box(w, 2.0, 3.1, 21.45, 23.55, 0, .05, 'UTuer', faces='flrt', **N0)
    g.box(w, 6.0, 11.5, 23.0, 25.6, 0, .05, 'ULueftung', faces='flrtb', **N0)


def geraet(g, x0, x1, z0, z1, y0, y1, fuss=None):
    quader(g, 'UGeraet', x0, x1, z0, z1, y0, y1, True, weite=99)
    if lmlib.GROB:
        return
    w = Wand([(x0, z1), (x1, z1)])
    g.box(w, .25, w.L - .25, y0 + .3, y1 - .25, 0, .03, 'ULueftung', faces='flrtb', **N0)
    if fuss is not None:
        for x in (x0 + .2, x1 - .2):
            for z in (z0 + .2, z1 - .2):
                quader(g, 'UStahl', x - .05, x + .05, z - .05, z + .05, fuss, y0, False, weite=99)


def foyer(g):
    """Erdgeschoss unter dem Riegel: Glaswand, Eingang, Balkon mit Keilbalken, schräge Stützen"""
    gx, gz = 2.6, -1.4
    tx0, tx1 = 13.9, 21.6
    # Decke: außen Beton, innen heller Putz
    beton(g, [(0, 4.45, BAR_N), (gx, 4.45, BAR_N), (gx, 4.45, gz), (0, 4.45, gz)], AB)
    F = [(gx, BAR_N), (gx, gz), (tx0, gz), (tx0, -.12), (tx1, -.12), (tx1, BAR_N)]
    platte(g, 'UBoden', F, 1.5, Y0)
    w = Wand([(gx, BAR_N + .05), (gx, gz)])
    v = Wand([(gx, gz), (tx0, gz)])
    t = Wand([(tx0, -.12), (tx1, -.12)])
    sl = Wand([(tx0, gz), (tx0, -.12)])
    if lmlib.GROB:
        g.rect(w, 0, w.L, 1.72, 4.45, 0, 'UGlasN', uvo=(0, -1.72), ash=himmel(w) / 4 + .05)
        g.rect(v, 0, v.L, 1.72, 6.0, 0, 'UGlasN', uvo=(0, -1.72), ash=himmel(v) / 4 + .05)
        g.rect(t, 0, t.L, 1.72, 6.0, 0, 'UGlasN', uvo=(0, -1.72), ash=himmel(t) / 4 + .05)
    else:
        platte(g, 'UIDecke', F, 4.42, 4.44, 'UIDecke', None, oben=False)
        band(g, w, 0, w.L, 1.72, 4.42, 1.65, [])
        n = band(g, v, 0, v.L, 1.72, 6.0, 1.61, [4.10])
        band(g, sl, 0, sl.L, 1.72, 6.0, 1.28, [4.10])
        # Windfang: Türflügel vorn, Glasdecke, darüber die Bühne für das Plakatband
        tuer(g, t, .30, t.L - .30, Y0, 4.0, 6)
        g.box(t, 0, t.L, 4.02, 4.22, -.10, .22, 'URahmenHell', faces='flrtb', **N0)
        band(g, t, 0, t.L, 4.22, 6.0, t.L / 6, [])
        iw = Wand([(tx0, -2.6), (tx1, -2.6)])
        tuer(g, iw, .30, iw.L - .30, Y0, 4.0, 6)
        g.box(iw, 0, iw.L, 4.02, 4.42, -.06, .06, 'URahmenHell', faces='flrb', **N0)
        plakate_innen(g, w)
    # innen: Rückwände, Theke, Durchgang zur Glashalle
    x0, x1, y1 = HALLE_TOR
    iw = lambda a, b, y0, y1, m: g.rect(Wand([a, b]), 0, math.dist(a, b), y0, y1, 0, m, dy=2.4, **N0)
    iw((tx1, -.12), (tx1, BAR_N), 1.7, 4.44, 'UIWand')
    if not lmlib.GROB:
        quader(g, 'UBetonI', 10.4, 13.2, -13.4, -8.0, Y0, 4.44, False, weite=2.4)
        for x in (6.0, 17.2):
            for z in (-6.2, -12.4):
                stuetze(g, x, z, .22, Y0, 4.44, 'UBetonI', 14)
        k = Wand([(tx1 - .02, -5.0), (tx1 - .02, -13.0)])
        g.box(k, .4, 7.6, Y0, Y0 + 1.12, 0, .72, 'UTheke', faces='flrt', **N0)
        g.box(k, .3, 7.7, Y0 + 1.12, Y0 + 1.16, 0, .80, 'UKante', faces='flrtb', **N0)
        for i in range(5):
            g.box(k, .5 + 1.45 * i, 1.78 + 1.45 * i, 3.15, 3.90, .02, .10, 'USchirm', faces='flrtb', **N0)
        for x in (8.0, 15.4, 19.4):
            for z in (-3.6, -6.4, -9.2, -12.0, -14.8):
                deckel(g, 'UILicht', eck(x - .55, x + .55, z - .07, z + .07), 4.425, oben=False)
        for i, (x, z) in enumerate(((5.0, -9.6), (8.4, -10.8), (15.8, -9.0), (18.4, -14.2))):      # Aufsteller
            q = Wand([(x, z), (x + .75, z + .25)])
            g.box(q, 0, q.L, Y0 + .05, Y0 + 1.95, -.04, .04, 'UKante', faces='lrt', **N0)
            plakat(g, q, .02, q.L - .02, Y0 + .08, Y0 + 1.92, .042, 60 + i)
            plakat(g, Wand([q.xz(q.L, 0), q.xz(0, 0)]), .02, q.L - .02, Y0 + .08, Y0 + 1.92, .042, 70 + i)
    # Vordach aus Beton zwischen Riegel und Gitter: Platte mit zwei Unterzügen und Einbauleuchten
    beton(g, [(0, 6.85, 0), (23.4, 6.85, 0), (23.4, 6.85, 2.55), (0, 6.85, 2.55)], AB)
    beton(g, [(0, 7.05, 0), (23.4, 7.05, 0), (23.4, 7.05, 2.55), (0, 7.05, 2.55)], AUF)
    g.rect(Wand([(0, 2.55), (23.4, 2.55)]), 0, 23.4, 6.85, 7.05, 0, 'UBeton', **N0)
    beton(g, [(4.4, 6.0, gz), (tx1, 6.0, gz), (tx1, 6.0, 0), (4.4, 6.0, 0)], AB)
    beton(g, [(13.0, 6.0, 0), (tx1, 6.0, 0), (tx1, 6.85, 0), (13.0, 6.85, 0)], SUE)
    # Keilbalken: vom Balkon schräg hinauf zum Eingang
    K = [(4.4, 6.85), (4.4, 4.33), (6.6, 4.33), (13.0, 6.0), (13.0, 6.85)]
    beton(g, [(x, y, 1.45) for x, y in K], SUE)
    for (xa, ya), (xb, yb) in ((K[1], K[2]), (K[2], K[3])):
        beton(g, [(xa, ya, 1.45), (xb, yb, 1.45), (xb, yb, gz), (xa, ya, gz)], AB)
    beton(g, [(4.4, 4.33, 1.45), (4.4, 6.85, 1.45), (4.4, 6.85, -.6), (4.4, 4.33, -.6)], WES)
    beton(g, [(13.0, 6.0, 1.45), (13.0, 6.85, 1.45), (13.0, 6.85, 0), (13.0, 6.0, 0)], OES)
    if not lmlib.GROB:
        for a, b in (((13.4, 2.45), (22.6, .15)), ((5.0, 2.5), (13.0, 1.5))):
            q = Wand([a, b])
            g.box(q, 0, q.L, 6.55, 6.85, -.14, .14, 'UBeton', faces='flrb', **N0)
            g.rect(Wand([b, a]), 0, q.L, 6.55, 6.85, .14, 'UBeton', **N0)
        for x, z in ((9.5, 2.1), (12.6, 2.1), (15.6, 1.4), (15.6, 2.2), (18.4, 1.7), (20.8, 1.2), (21.4, 2.2)):
            g.lathe('UKante', (x, z), [(.10, 6.82), (.13, 6.82), (.13, 6.835), (.10, 6.84)], 12, **N0)
            deckel(g, 'ULampe', [(x + .1 * math.cos(6.2832 * k / 12), z + .1 * math.sin(6.2832 * k / 12)) for k in range(12)], 6.828, oben=False)
    # Plakatband über den Türen: zwei Hälften, leicht gegeneinander geknickt
    from uf_kristall import kasten_reihe
    for a, b, nr in (((12.8, .95), (16.9, 1.15), 51), ((17.0, 1.15), (21.1, .90), 83)):
        q = Wand([a, b])
        kasten_reihe(g, q, 0, q.L, 5.18, 6.02, 6, nr)
        if not lmlib.GROB:
            for s in (.5, q.L - .5):
                x, z = q.xz(s, -.2)
                g.tube('UStahl', [(x, 5.95, z), (x, 6.6, -.05)], .03, 6, **N0)
                g.tube('UStahl', [(x, 5.25, z), (x, 4.15, -.05)], .03, 6, **N0)
    balkon(g)
    # schräge Stützen unter dem Balkon und an der Glaswand
    for a, b, r in (((1.08, 4.45, -4.85), (.55, 1.7, -5.55), .24), ((1.08, 4.45, -4.85), (1.25, 1.7, -3.65), .24), ((1.0, 4.45, -9.6), (.35, 1.7, -8.4), .22), ((.9, 4.45, -16.2), (.25, 1.7, -15.3), .22)):
        if lmlib.GROB > .1:
            break
        g.tube('USaeule', [a, b], r, 6 if lmlib.GROB else 18, **N0)
    # Wand rechts vom Eingang: Rohrleitungen und Kabelbahnen
    if not lmlib.GROB:
        q = Wand([(tx1, 0), (23.4, 0)])
        for y in (2.55, 3.75, 4.9, 6.1):
            g.box(q, 0, q.L, y, y + .07, 0, .06, 'UStahl', faces='ftb', **N0)
        g.box(q, .55, 1.45, Y0, 3.85, 0, .03, 'UTuer', faces='flrt', **N0)


def band(g, w, s0, s1, y0, y1, feld, riegel):
    """Glaswand mit schmalen Stahlpfosten"""
    n = max(1, int(round((s1 - s0) / feld)))
    ri, R = himmel(w), [y0] + riegel + [y1]
    for i in range(n):
        a, b = s0 + (s1 - s0) * i / n, s0 + (s1 - s0) * (i + 1) / n
        for u, v in zip(R[:-1], R[1:]):
            g.scheibe_klar(w, a, b, u, v, 0, ri, 'UGlas')
    for i in range(n + 1):
        s = s0 + (s1 - s0) * i / n
        g.box(w, s - .025, s + .025, y0, y1, -.10, .02, 'UStahl', faces='flr', **N0)
        g.rect(Wand([w.xz(s + .025, -.10), w.xz(s - .025, -.10)]), 0, .05, y0, y1, 0, 'UStahl', **N0)
    for y in R:
        g.box(w, s0, s1, y - .025, y + .025, -.08, .02, 'UStahl', faces='ftb', **N0)
    return n


def tuer(g, w, s0, s1, y0, y1, n):
    from uf_kristall import tuerfront
    tuerfront(g, w, s0, s1, y0, y1, y1, n)


def plakat(*a, **k):
    from uf_kristall import plakat as p
    p(*a, **k)


def plakate_innen(g, w):
    """gerahmte Plakate gleich hinter der Glaswand"""
    from uf_kristall import plakat
    s, i = 1.2, 0
    while s < w.L - .9:
        g.sweep('URahmenHell', [(s, 2.42), (s, 3.50), (s + .76, 3.50), (s + .76, 2.42)], [(0, -.22), (0, -.17), (.04, -.17), (.04, -.22)], w=w, plane='v', closed=True, smooth=False, **N0)
        plakat(g, w, s, s + .76, 2.42, 3.50, -.21, 40 + i)
        g.rect(Wand([w.xz(s + .80, -.23), w.xz(s - .04, -.23)]), 0, .84, 2.38, 3.54, 0, 'UKante', **N0)
        s, i = s + (1.05 if i % 4 != 3 else 1.9), i + 1


def balkon(g):
    """spitz zulaufender Balkon an der Ecke des Kastens: Betonplatte, Blechbrüstung, Glaskasten dahinter"""
    P = [(0, -8.2), (-1.0, -5.3), (.10, 1.42), (4.67, 1.42), (4.67, 0), (0, 0)]
    platte(g, 'UBeton', P, 4.42, 4.66, 'UBeton', 'UBeton')
    for a, b in (((-1.0, -5.3), (.10, 1.42)), ((0, -8.2), (-1.0, -5.3)), ((.10, 1.42), (.62, 1.45))):
        q = np.array([b[1] - a[1], 0, -(b[0] - a[0])], float)
        q = q if q[0] < 0 or q[2] > .4 else -q
        ya = 4.75 if a == (0, -8.2) else 6.04
        blech(g, 'UBlech', [(a[0], 4.62, a[1]), (b[0], 4.62, b[1]), (b[0], 6.04, b[1]), (a[0], ya, a[1])], q, .05)
    w = Wand([(.62, 1.45), (4.4, 1.45)])
    s = Wand([(.35, -2.6), (.62, 1.45)])
    if lmlib.GROB:
        for q in (w, s):
            g.rect(q, 0, q.L, 4.66, 6.85, -.05, 'UGlasN', uvo=(0, -4.66), ash=himmel(q) / 4 + .05)
        return
    for q, n in ((w, 4), (s, 4)):
        ri = himmel(q)
        for i in range(n):
            a, b = q.L * i / n, q.L * (i + 1) / n
            g.scheibe_klar(q, a + .05, b - .05, 4.90, 6.70, -.06, ri, 'UGlas')
            g.sweep('URahmenHell', [(a + .02, 4.82), (a + .02, 6.78), (b - .02, 6.78), (b - .02, 4.82)], [(0, -.10), (0, 0), (-.07, 0), (-.07, -.10)], w=q, plane='v', closed=True, smooth=False, **N0)
        g.box(q, 0, q.L, 4.66, 4.84, -.10, .03, 'UBeton', faces='flrt', **N0)
        g.box(q, 0, q.L, 6.76, 6.86, -.10, .02, 'URahmenHell', faces='flrb', **N0)
    for x, z in ((.62, 1.45), (4.4, 1.45)):
        quader(g, 'URahmenHell', x - .06, x + .06, z - .10, z + .02, 4.66, 6.85, False, weite=99)
    # Büro hinter dem Glas
    platte(g, 'UBoden', [(.35, -2.6), (.62, 1.40), (4.35, 1.40), (4.35, 0), (.35, 0)], 4.66, 4.70)
    g.rect(Wand([(.4, .02), (4.4, .02)]), 0, 4.0, 4.7, 6.85, 0, 'UIWand', **N0)
    g.rect(Wand([(4.36, 1.4), (4.36, 0)]), 0, 1.4, 4.7, 6.85, 0, 'UIWand', **N0)
    deckel(g, 'UILicht', eck(1.4, 3.4, .55, .75), 6.84, oben=False)


def ostgalerie(g):
    """Umgang im obersten Foyer der Nordostecke: Platte um die Ecke, darauf ein verglaster Erker"""
    P = [(48.4, 0), (48.4, 3.45), (57.6, 3.45), (57.6, -15.3), (55.7, -15.3), (55.7, -7.5), (NO_XO, -7.5), (NO_XO, 0)]
    platte(g, 'UBeton', P, 11.42, 11.80, 'UBeton', 'UBeton')
    A = [(48.6, 2.5), (56.8, 2.5), (56.8, -4.2)]
    for a, b in zip(A[:-1], A[1:]):
        w = Wand([a, b])
        if lmlib.GROB:
            g.rect(w, 0, w.L, 11.8, 15.6, 0, 'UGlasN', uvo=(0, -11.8), ash=himmel(w) / 4 + .05)
            continue
        n = int(round(w.L / 1.65))
        for i in range(n):
            g.scheibe_klar(w, w.L * i / n + .03, w.L * (i + 1) / n - .03, 12.85, 15.5, 0, himmel(w), 'UGlas')
        g.box(w, 0, w.L, 11.8, 12.85, -.08, .02, 'UBlech', faces='ft', **N0)
        for i in range(n + 1):
            s = w.L * i / n
            g.box(w, s - .035, s + .035, 12.85, 15.6, -.12, .03, 'UStahl', faces='flr', **N0)
    platte(g, 'UBeton', [(48.6, 0), (48.6, 2.7), (57.0, 2.7), (57.0, -4.4), (NO_XO, -4.4), (NO_XO, 0)], 15.60, 15.85, 'UIDecke', 'UBeton')
    if not lmlib.GROB:
        for x in (50.2, 52.4, 54.6):
            deckel(g, 'UILicht', eck(x - .5, x + .5, 1.2, 1.34), 15.58, oben=False)
        for z in (-3.0, -.8):
            deckel(g, 'UILicht', eck(55.7, 55.84, z - .5, z + .5), 15.58, oben=False)
        for x in (49.4, 52.0):
            g.box(Wand([(x, 0), (x + 1.0, 0)]), 0, 1.0, 11.8, 14.0, 0, .04, 'UTuer', faces='flrt', **N0)


def bau():
    g = Geo()
    waende(g)
    daecher(g)
    foyer(g)
    ostgalerie(g)
    q = lambda *P: [g.col.extend([tuple(P[0]), tuple(P[i]), tuple(P[i + 1])]) for i in range(1, len(P) - 1)]
    q(W1, W2, U2, U1)
    q(U1, U2, (0, 9.10, BAR_N), (0, 12.96, 0))
    g.kol([(0, 0), (0, BAR_N), (STUFE_X, BAR_N), (STUFE_X, 0)], 6.0, 27.45)
    q(W1, U1, (0, 12.96, 0), (0, 27.45, 0))
    q(W2, U2, (0, 9.1, BAR_N), (0, 27.45, BAR_N))
    q(W1, W2, (STUFE_X, 27.45, BAR_N), (STUFE_X, 27.45, 0))
    g.kol([(0, 0), (0, BAR_N), (2.6, BAR_N), (2.6, 0)], 4.42, 6.0)
    g.kol([(2.6, -1.4), (2.6, BAR_N), (STUFE_X, BAR_N), (STUFE_X, 0), (13.9, 0), (13.9, -1.4)], TIEF, 6.0)
    g.kol([(STUFE_X, 0), (STUFE_X, BAR_N), (NO_X, BAR_N), (NO_X, 0)], TIEF, 23.0)
    g.kol([(NO_X, 0), (NO_X, BAR_N), (NO_XO, BAR_N), (NO_XO, 0)], 12.3, 25.0)
    return fertig(g, MITTE)


def strahler():
    L = [((x, 4.2, z), 55) for x in (6.5, 15.4, 19.4) for z in (-3.6, -8.0, -12.6, -16.5)]
    L += [((x, 6.6, z), 26) for x, z in ((9.5, 2.0), (12.6, 2.0), (15.6, 1.8), (18.4, 1.6), (21.2, 1.6))]
    L += [((2.4, 6.6, .75), 30), ((50.6, 15.3, 1.2), 45), ((54.6, 15.3, 1.2), 45), ((55.8, 15.3, -2.4), 45)]
    # Licht der Glashalle auf der Rückwand
    L += [((x, y, z), 170) for x, y, z in ((9, 11.0, -21.0), (15, 11.0, -21.0), (12, 16.0, -22.6), (18, 20.0, -23.5), (7, 16.2, -21.0), (26, 14.0, -23.0), (30, 8.0, -23.0), (10, 22.5, -23.5), (20, 25.0, -23.5))]
    L += [((x, 5.6, -21.4), 90) for x in (3, 8, 13, 18, 24, 30)]
    return lampen(L, MITTE)
