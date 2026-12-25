"""Neues Palais, Mittelbau von 1826: zum Lustgarten zehn Kolossalsäulen vor sieben Rundbogentüren, Attika mit Sonnenuhr und Uhrturm, zum
Fliederhof sieben Rundbogenfenster über genutetem Erdgeschoss und das lange rote Relieffeld. Dazu die beiden niedrigen Zwischentrakte"""
from np_mass import *
import wp_fluegel as F

INFO = info('np_mitte.glb', 'Mittelbau des Neuen Palais mit Uhrturm, Säulenfront, Freitreppe und den beiden Zwischentrakten', flut=.5, **NEU)
XG, ZG1, ZG0 = 12.95, 1.20, -19.50                               # Flucht des Gebälks: seitlich, vorn, hinten
AUS = .24
RX, RV, RH = XG + AUS + .16, ZG1 + AUS + .16, ZG0 - AUS - .16     # Dachkanten
FV, FH = (RV + 4.60) / 5.55, (-14.25 - RH) / 5.55                 # Einzug nach vorn und hinten je Meter Einzug zur Seite
ATT, ZA = 8.20, 1.02                                             # Attika: halbe Breite, Front
ACHSE = [3.21 * i for i in range(-3, 4)]
HOFACHSE = [3.34 * i for i in range(-3, 4)]
ZACHS = [14.40 + 2.98 * i for i in range(5)]


def kranz(g, w, s, y):
    """Stuckfeld mit Lorbeerkranz, darin ein kleines Relief"""
    g.sweep(PUTZ, [(s - .9, y - .68), (s - .9, y + .68), (s + .9, y + .68), (s + .9, y - .68)], [(.07, 0), (.05, .035), (.0, .035), (-.02, .0)], w=w, plane='v', closed=True, age=.3, ash=0)
    if lmlib.FLACH:
        return
    g.scheibe(w, s, y, [(.42, 0), (.41, .07), (.35, .10), (.29, .07), (.28, 0)], 24, PUTZ, age=.45, ash=0)
    if lmlib.GROB:
        return
    for i in range(20):                                          # Blätter des Kranzes
        a = math.radians(18 * i)
        g.scheibe(w, s + .355 * math.cos(a), y + .355 * math.sin(a), [(.075, .06), (.05, .11), (0, .125)], 6, PUTZ, age=.4, ash=0)
    for a, b, r in ((0, .02, .13), (-.09, -.08, .08), (.10, -.06, .08), (.02, .15, .07)):
        g.scheibe(w, s + a, y + b, [(r, 0), (r * .7, .05), (0, .07)], 10, PUTZ, age=.35, ash=0)


def lustfront(g):
    w = Wand([(-XB, 0), (XB, 0)])
    ops = []
    for x in ACHSE:
        ops.append(bogenfenster(g, w, x + XB, 1.36, SAAL + .03, 7.18, .30, True))
        kranz(g, w, x + XB, 10.08)
    lochwand(g, w, 0, w.L, SAAL - .1, 11.5, ops, mat=PUTZ, age=.3, ash=0)
    # Säulen: acht gleichmäßig, die äußeren an der Ecke gekuppelt, eine weitere halb in der Schmalseite
    for x in [1.605 + 3.21 * i for i in range(4)] + [12.62]:
        for q in (-1, 1):
            F.saeule(g, w, q * x + XB, .74, SAAL, 11.2)
    for q in (-1, 1):
        v = Wand([(XB, 0), (XB, ZWV)] if q > 0 else [(-XB, ZWV), (-XB, 0)])
        F.saeule(g, v, 1.05 if q > 0 else v.L - 1.05, .10, SAAL, 11.2)
        g.rect(v, 0, v.L, 2.4, 11.6, 0, PUTZ, age=.3, ash=0)
    # Gebälk: schmaler Architrav, glatter Fries, Untersicht zur Wand
    A = [(-XG, ZWV), (-XG, ZG1), (XG, ZG1), (XG, ZWV)]
    g.sweep(STEIN, A, [(-.80, 11.2), (0, 11.2), (0, 11.38), (.04, 11.40), (.04, 11.54), (.09, 11.58), (.09, 11.64), (0, 11.68)], age=.45, ash=0)
    g.sweep(PUTZ, A, [(0, 11.66), (0, 12.40)], age=.3, ash=0)
    i, k = XG - .80, ZG1 - .80
    v = Wand([(i, ZWV), (i, k), (-i, k), (-i, ZWV)])
    g.rect(v, 0, v.L, 11.2, 11.5, 0, PUTZ, age=.4, ash=0)
    g.poly(PUTZ, [(-XG, 11.49, 0), (-XG, 11.49, k), (XG, 11.49, k), (XG, 11.49, 0)], n=(0, -1, 0), age=.45, ash=0)


def hoffront(g):
    w = Wand([(XB, ZR), (-XB, ZR)])
    s = lambda x: XB - x
    unten, oben = [], []
    for i, x in enumerate(HOFACHSE):
        m = abs(i - 3) < 2                                       # drei Fenstertüren auf den Balkon
        oben.append(bogenfenster(g, w, s(x), 1.36, 4.42 if m else 5.30, 7.37, .26, rows=4 if m else 3, cols=4, bank=not m))
        if i == 3:
            o = Op(s(x), 1.36, HOF + .14, 3.40)
            g.fenster(w, o, .24, frame=[(.16, 0), (.16, .04), (0, .04)], mat=STEIN, glas=None, age=.35, ash=0)
            if lmlib.FLACH:
                o.flach = True
            g.rect(w, o.a, o.b, o.y0, o.y1, .06 if lmlib.FLACH else -.20, 'PiRahmenHell', **N0)
            if not lmlib.GROB:
                tuerblatt(g, w, o, -.19, 'PiRahmenHell')
            unten.append(o)
        else:
            unten.append(fenster(g, w, s(x), 1.02, 1.76, 3.42, fasche=(STEIN, .12), rows=4, cols=4, holz='PiRahmenHell', dep=.22))
    lochwand(g, w, 0, w.L, .3, 4.10, unten, mat=FUGE, age=.35, ash=0)
    lochwand(g, w, 0, w.L, 4.10, 12.6, oben, mat=PUTZ, age=.3, ash=0)
    P = [(XB, ZWH), (XB, ZR), (-XB, ZR), (-XB, ZWH)]
    for q in (-1, 1):
        v = Wand([(XB, ZWH), (XB, ZR)] if q > 0 else [(-XB, ZR), (-XB, ZWH)])
        g.rect(v, 0, v.L, .3, 4.10, 0, FUGE, age=.35, ash=0)
        g.rect(v, 0, v.L, 4.10, 12.6, 0, PUTZ, age=.3, ash=0)
    g.sweep('PiStein', P, [(.08, .3), (.08, 1.30), (.02, 1.37), (0, 1.37)], age=.55, ash=0)
    g.sweep(STEIN, P, [(0, 4.05), (.05, 4.08), (.05, 4.30), (.09, 4.34), (.09, 4.42), (0, 4.46)], age=.4, ash=0)
    for y in (8.95, 11.72):
        g.sweep(PUTZ, P, [(0, y), (.05, y + .02), (.05, y + .10), (.02, y + .15), (0, y + .15)], age=.3, ash=0)
    # langes Relieffeld in Korallenrot
    a, b = s(10.9), s(-10.9)
    g.sweep(PUTZ, [(a - .14, 9.66), (a - .14, 11.14), (b + .14, 11.14), (b + .14, 9.66)], [(0, 0), (0, .05), (-.10, .05), (-.14, 0)], w=w, plane='v', closed=True, age=.3, ash=0)
    n0 = len(g.ch.get((g.grp, 'PiFriesKoralle'), []))
    g.rect(w, a, b, 9.80, 11.0, .045 if lmlib.FLACH else .012, 'PiFriesKoralle', age=.3, ash=0)
    for t in g.ch[(g.grp, 'PiFriesKoralle')][n0:]:
        t[2][:, 1] -= 9.80
    pillib_uv(g, 'PiFriesKoralle', n0, 'fries_b', 'fries')
    hofbalkon(g, w, s(0))


def pillib_uv(*a):
    import pillib
    pillib._bogen_uv(*a)


def hofbalkon(g, w, m):
    """Balkon vor den drei mittleren Fenstertüren auf zwei Pfeilern, dunkles Eisengitter"""
    a, b, t = m - 4.75, m + 4.75, 1.55
    R = [w.xz(a, 0), w.xz(a, t), w.xz(b, t), w.xz(b, 0)]
    platte(g, R, 4.02, 4.36, .10, mat='PiSandAlt', unter=True)
    g.poly('PiPlatten', [(x, 4.372, z) for x, z in R], n=(0, 1, 0), age=.6, ash=1)
    g.boden(R, 4.372)
    for q in (-1, 1):
        c = m + q * 1.72
        g.box(w, c - .30, c + .30, .4, 1.05, .82, 1.42, 'PiStein', age=.6, ash=0)
        g.box(w, c - .25, c + .25, 1.05, 3.68, .87, 1.37, STEIN, faces='flr', age=.4, ash=0)
        g.rect(Wand([w.xz(c + .25, .87), w.xz(c - .25, .87)]), 0, .5, 1.05, 3.68, 0, STEIN, age=.45, ash=0)
        g.box(w, c - .31, c + .31, 3.68, 3.86, .81, 1.43, STEIN, age=.5, ash=0)
        g.box(w, c - .26, c + .26, 3.86, 4.03, 0, 1.40, STEIN, faces='flrb', age=.5, ash=0)
        konsole_(g, w, m + q * 4.35, 3.25, 4.03, .34, 1.2, STEIN)
        x, z = w.xz(c, 1.12)
        g.kol([(x - .3, z + .3), (x + .3, z + .3), (x + .3, z - .3), (x - .3, z - .3)], .4, 4.0)
    v = Wand([w.xz(a + .07, .02), w.xz(a + .07, t - .07), w.xz(b - .07, t - .07), w.xz(b - .07, .02)])
    gelaender(g, v, 0, v.L, 4.37, h=.98, mat='PiGitterGrau', holm='BlechDunkel')


def attika(g):
    """weißes Halbgeschoss über dem Gebälk mit zwei Fenstern und Sonnenuhr, darüber ein flaches Vordach mit zwei geschweiften Zelten"""
    w = Wand([(-ATT, ZA), (ATT, ZA)])
    s = lambda x: x + ATT
    ops = [fenster(g, w, s(q * 6.38), .86, 13.92, 15.10, 'seg', .12, (PUTZ, .13), rows=3, holz='PiRahmenHell', dep=.18) for q in (-1, 1)]
    lochwand(g, w, 0, w.L, 13.0, 15.7, ops, mat=PUTZ, age=.3, ash=0)
    A = [(-ATT, -2.7), (-ATT, ZA), (ATT, ZA), (ATT, -2.7)]
    for q in (-1, 1):
        v = Wand([(ATT, ZA), (ATT, -2.7)] if q > 0 else [(-ATT, -2.7), (-ATT, ZA)])
        g.rect(v, 0, v.L, 13.0, 15.7, 0, PUTZ, age=.3, ash=0)
    g.sweep(STEIN, A, [(.07, 13.0), (.07, 13.72), (.03, 13.78), (0, 13.78)], age=.5, ash=0)
    if not lmlib.FLACH:
        for x in (-7.82, -4.85, -1.62, 1.62, 4.85, 7.82):
            g.box(w, s(x) - .20, s(x) + .20, 13.78, 15.52, 0, .06, PUTZ, faces='flr', age=.3, ash=0)
        for a, b in ((-4.35, -2.12), (-1.18, 1.18), (2.12, 4.35)):
            g.sweep(PUTZ, [(s(a), 13.98), (s(a), 15.32), (s(b), 15.32), (s(b), 13.98)], [(.06, 0), (.04, .03), (-.02, .03), (-.05, 0)], w=w, plane='v', closed=True, age=.3, ash=0)
        # Sonnenuhr: gemalte Stundenlinien und eiserner Zeiger
        p = np.array([s(-.42), 14.38])
        e = [p + r * np.array([math.cos(t), math.sin(t)]) for r, t in zip((.62, .80, .90, .92, .88, .78), np.radians((8, 22, 36, 50, 64, 78)))]
        for q in e:
            k = (q - p) / np.linalg.norm(q - p)
            i = p + k * .42
            g.tube('BlechDunkel', [(i[0] - ATT, i[1], ZA + .012), (q[0] - ATT, q[1], ZA + .012)], .010, 3, **N0)
        for a, b in zip(e[:-1], e[1:]):
            g.tube('BlechDunkel', [(a[0] - ATT, a[1], ZA + .012), (b[0] - ATT, b[1], ZA + .012)], .012, 3, **N0)
        g.tube('BlechDunkel', [(.62, 14.10, ZA), (-.30, 15.08, ZA + .30), (-.36, 15.10, ZA)], .014, 4, **N0)
    g.sweep(STEIN, A, [(0, 15.42), (.05, 15.46), (.08, 15.58), (.26, 15.74), (.34, 15.80), (.34, 15.92), (0, 15.96)], age=.45, ash=0)
    V = [(ZA + .40, 15.94), (1.15, 16.13), (.65, 16.38), (0, 16.60), (-1.0, 16.80), (-2.0, 17.0), (-2.7, 17.25), (-3.2, 17.58)]
    a = ATT + .40
    haut(g, [(-a, y, z) for z, y in V], [(a, y, z) for z, y in V], 'PiSchiefer', .3)
    Q = [(0, 15.97), (.35, 16.10), (.8, 16.44), (1.25, 16.92), (1.65, 17.48), (2.05, 18.18)]
    for q in (-1, 1):
        c, v = q * 6.30, ZA + .42
        vl, vr = np.array([(c - 2.05 + e, y, v - e) for e, y in Q]), np.array([(c + 2.05 - e, y, v - e) for e, y in Q])
        hl, hr = np.array([(c - 2.05 + e, y, -4.0) for e, y in Q]), np.array([(c + 2.05 - e, y, -4.0) for e, y in Q])
        for A, B in ((vl, vr), (hl, vl), (vr, hr)):
            haut(g, A, B, 'PiSchiefer', .3, m=1)
        kugel(g, c, 18.14, v - 2.05, .08, 'stab', mat='BlechDunkel')


def _fahne(g):
    wetterfahne(g, .22, 1.85, 'hahn', .24)
    g.lathe('Gold', (0, 0), [(.05, 0), (.13, .04), (.17, .14), (.17, .24), (.12, .33), (.05, .38)], 12, **N0)
    for q in ((-.42, .42, 0), (0, 0, .42)):                      # Kreuz der Himmelsrichtungen
        g.tube('Gold', [(-abs(q[0]), .92, -q[2]), (abs(q[0]), .92, q[2])], .012, 4, **N0)


def turm_uhr(g):
    """Uhrturm über der Attika: Rautengitter, Zifferblatt, Schallläden, geschweiftes Dach, vergoldete Fahne"""
    b, zv, zh, y0, y1 = 1.18, .92, -1.40, 15.9, 22.30
    E = [(-b, zv), (b, zv), (b, zh), (-b, zh)]
    for i in range(4):
        w = Wand([E[i], E[(i + 1) % 4]])
        ops = []
        if i != 2:
            o = Op(b, .92, 16.85, 18.45)                         # Fenster mit Rautengitter
            o2 = Op(b, .95, 20.35, 21.85)                        # Schallläden
            for k in (o, o2):
                g.fenster(w, k, .12, frame=[(.09, 0), (.09, .03), (0, .03)], mat=PUTZ, glas=None, age=.35, ash=0)
                if lmlib.FLACH:
                    k.flach = True
                g.rect(w, k.a, k.b, k.y0, k.y1, .04 if lmlib.FLACH else -.11, 'BlechDunkel' if k is o else 'PiZink', **N0)
            if not lmlib.GROB:
                for n in range(-2, 4):                           # Rauten
                    for q in (-1, 1):
                        P = []
                        for t in np.linspace(0, 1, 9):
                            x, y = o.a + t * o.w, o.y0 + (n + (t if q > 0 else 1 - t) * 1.15) * .53
                            if o.y0 <= y <= o.y1:
                                c = w.xz(x, -.07)
                                P.append((c[0], y, c[1]))
                        if len(P) > 1:
                            g.tube(PUTZ, [P[0], P[-1]], .014, 3, **N0)
                for n in range(11):
                    y = o2.y0 + .07 + .13 * n
                    g.sweep('PiZink', [(o2.a, 0), (o2.b, 0)], [(-.02, y), (-.09, y + .12)], w=w, age=.35, ash=0)
            ops = [o, o2]
        lochwand(g, w, 0, w.L, y0, y1, ops, mat=PUTZ, age=.3, ash=0)
        for s in (0, w.L - .20):
            g.box(w, s, s + .20, y0, y1, 0, .045, PUTZ, faces='flr', age=.3, ash=0)
        if i != 2:
            if lmlib.FLACH:
                g.scheibe(w, b, 19.5, [(.78, .05), (0, .051)], 20, 'PiHell', **N0)
            else:
                lmlib.zifferblatt(g, w, b, 19.42, .62, .05, 'PiHell', 'BlechDunkel', None, (1.55, 5.6))
                g.scheibe(w, b, 19.42, [(.78, 0), (.78, .12), (.72, .17), (.61, .17), (.59, .10)], 40, PUTZ, age=.3, ash=0)
    g.sweep('PiStein', E, [(0, 22.05), (.06, 22.10), (.10, 22.28), (.34, 22.48), (.40, 22.54), (.40, 22.68), (.0, 22.72)], closed=True, age=.45, ash=0)
    a, m = b + .43, (zv + zh) / 2
    Q = [(0, 22.70), (.30, 22.82), (.68, 23.04), (1.02, 23.40), (1.25, 23.82), (1.42, 24.30), (1.54, 24.70)]
    zeltdach(g, -a, m - a, a, m + a, [(e, e, y) for e, y in Q], 'PiSchiefer', .35)
    setze(g, teil('np_fahne', _fahne), 0, 24.66, m, 0)
    for q in (-1, 1):                                            # geflügelte Seepferde zu beiden Seiten des Turms
        if not lmlib.FLACH:
            g.fig('pi_seepferd_%s' % ('r' if q > 0 else 'l'), q * 1.62, 16.18, .66, 0.0, 1.0, 'PiHell')


def dach(g):
    zeltdach(g, -RX, RH, RX, RV, [(e, e * FV, y, e * FH) for e, y in D_MITTE], 'PiSchiefer', .3)
    x, zv, zh, y = RX - 5.55, RV - 5.55 * FV, RH + 5.55 * FH, 20.45
    E = [(-x, zv), (x, zv), (x, zh), (-x, zh)]
    g.poly('PiBlech', [(a, y - .01, b) for a, b in E], n=(0, 1, 0), age=.4, ash=0)
    g.sweep('PiBlech', E, [(.02, y - .12), (.09, y - .06), (.09, y + .04), (-.15, y + .06)], closed=True, age=.4, ash=0)
    m = -9.4                                                      # flache Kuppel über dem Saal
    g.lathe('PiBlech', (0, m), [(3.05, y - .05), (3.0, y + .18), (2.5, y + .56), (1.7, y + .88), (.8, y + 1.08), (0, y + 1.13)], 28, age=.4, ash=0)
    if not lmlib.FLACH:                                          # Firstgitter aus feinen Stäben, an den Ecken Spitzen mit Schwung
        for h in (.12, .74):
            g.tube('BlechDunkel', [(a, y + h, b) for a, b in E + E[:1]], .016, 4, **N0)
        P = [(3.5 * math.cos(t), y + 1.05, m + 3.5 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 25)]
        g.tube('BlechDunkel', P, .016, 4, **N0)
        for a, _, b in P[:-1:3]:
            g.tube('BlechDunkel', [(a, y, b), (a, y + 1.05, b)], .014, 3, **N0)
        for a, b in E:
            g.lathe('BlechDunkel', (a, b), [(.09, y - .1), (.08, y + .15), (.03, y + .4), (.02, y + 1.3), (0, y + 2.0)], 6, **N0)
    if not lmlib.GROB:
        for i in range(4):
            v = Wand([E[i], E[(i + 1) % 4]])
            n = int(v.L / .22)
            for k in range(1, n):
                a, b = v.xz(v.L * k / n, 0)
                g.tube('BlechDunkel', [(a, y, b), (a, y + .80, b)], .007, 3, **N0)
    for a in (-6.6, 0, 6.6):
        e = 1.25
        gaube(g, a, hoch(D_MITTE, e) - .10, RH + e * FH, 180, 1.12, 1.45, 2.6, wange='PiSchiefer', dach='PiSchiefer', u=.30)
        e = 4.05
        luke(g, a * .97, hoch(D_MITTE, e) - .02, RH + e * FH, 180)
    R = [(-XG, ZG1), (XG, ZG1), (XG, ZG0), (-XG, ZG0)]
    kranzgesims(g, R, 12.62, AUS, True, .42)


def freitreppe(g):
    """neun Stufen über die ganze Front, seitlich Wangen und zwei Postamente mit Laternen"""
    z0, B, n, a = 2.75, 12.60, 9, .37
    R = [(-B, z0), (B, z0), (B, -.1), (-B, -.1)]
    h = (SAAL - 3.0) / n
    g.poly('PiPlatten', [(x, SAAL, z) for x, z in R], n=(0, 1, 0), age=.5, ash=1)
    g.boden(R, SAAL)
    if lmlib.FLACH:                                              # aus der Ferne genügt eine schräge Fläche
        z = z0 + a * n
        k = math.hypot(z - z0, SAAL - 3.0)
        g.poly('PiSandAlt', [(-B, SAAL, z0), (-B, 2.9, z), (B, 2.9, z), (B, SAAL, z0)], n=(0, (z - z0) / k, (SAAL - 3.0) / k), age=.45, ash=0)
    for i in range(0 if lmlib.FLACH else n):
        y, z = SAAL - h * i, z0 + a * i
        g.sweep('PiSandAlt', [(-B, z), (B, z)], [(0, y - h - .02), (0, y - .05), (.03, y - .03), (.02, y), (0, y)], age=.45, ash=0)
        if i:
            g.poly('PiSandAlt', [(-B, y, z - a), (-B, y, z), (B, y, z), (B, y, z - a)], n=(0, 1, 0), age=.45, ash=0)
    zu = z0 + a * (n - 1)
    K = [(-B, SAAL, z0), (B, SAAL, z0), (B, 3.0, zu + a), (-B, 3.0, zu + a)]
    g.col += [K[0], K[1], K[2], K[0], K[2], K[3]]
    for q in (-1, 1):
        x = q * (B + .28)
        P = [(x - .28, ZWV), (x - .28, zu - .1), (x + .28, zu - .1), (x + .28, ZWV)]
        # Wange: folgt den Stufen, oben eben
        w = Wand([(q * (B + .56), zu + .3), (q * (B + .56), ZWV)] if q > 0 else [(q * (B + .56), ZWV), (q * (B + .56), zu + .3)])
        S = np.array([0, .3, zu + .3 - z0, w.L])
        Y = np.array([3.1, 3.1, SAAL, SAAL]) - .02
        if q < 0:
            S, Y = w.L - S[::-1], Y[::-1]
        balken(g, 'PiSandAlt', w, S, Y, -.56, 0, 2.4 - Y, .06, 'voi', age=.5, ash=0)
        x += q * .12
        v = Wand([(x - 1, zu + .25), (x + 1, zu + .25)])
        g.pfosten(v, 1, .78, 2.6, 1.72, .78, .39, 'PiStein', age=.5)
        laterne(g, x, 4.32, zu + .25)
        g.kol([(x - .4, zu + .65), (x + .4, zu + .65), (x + .4, zu - .15), (x - .4, zu - .15)], 2.6, 6.5)


def zwischen(g):
    """rechter Zwischentrakt: vorn fünf Rundbogenfenster, hinten zwei Geschosse"""
    w = Wand([(XB, ZWV), (XE, ZWV)])
    ops = [bogenfenster(g, w, x - XB, 1.36, SAAL + .12, 7.18, .28) for x in ZACHS]
    lochwand(g, w, 0, w.L, 2.4, 9.9, ops, mat=PUTZ, age=.3, ash=0)
    V = [(XB, ZWV), (XE, ZWV)]
    g.sweep('PiSandAlt', V, [(.09, 2.4), (.09, SAAL - .08), (.03, SAAL + .02), (0, SAAL + .02)], age=.6, ash=0)
    g.sweep(PUTZ, V, [(0, 8.92), (.05, 8.94), (.05, 9.04), (0, 9.08)], age=.3, ash=0)
    kranzgesims(g, V, 9.95, .34)
    v = Wand([(XE, ZWH), (XB, ZWH)])
    b = XE - XI                                                  # die Hofwand des Flügels stößt hier an
    hofwand(g, v, [XE - x for x in ZACHS[::-1]], 9.9, a=b)
    H = [(XI, ZWH), (XB, ZWH)]
    g.sweep(PUTZ, H, [(0, 8.92), (.05, 8.94), (.05, 9.04), (0, 9.08)], age=.3, ash=0)
    kranzgesims(g, [(XI + .1, ZWH), (XB, ZWH)], 9.95, .20)
    # Dach: vorn an den Eckpavillon, hinten in der Kehle an den Flügel
    e, y = np.array(D_NIEDER).T
    vz, hz = -3.35, -17.26
    xl = np.where(y < 12.95, XB - .05, RX - einzug(D_MITTE, y) - .35)
    xr = np.where(y < 12.8, XE + .05, 29.2 + einzug(D_MITTE, y) + .5)
    xk = np.minimum(27.84 + e, xr)
    haut(g, np.stack([xl, y, vz - e], 1), np.stack([xr, y, vz - e], 1), 'PiSchiefer', .3)
    haut(g, np.stack([xk, y, hz + e], 1), np.stack([xl, y, hz + e], 1), 'PiSchiefer', .3)
    a, c = vz - 5.6, hz + 5.6
    m = (a + c) / 2
    K = [(a, 15.08), (m, 15.20), (c, 15.08)]
    haut(g, [(xl[-1], y, z) for z, y in K], [(xr[-1], y, z) for z, y in K], 'PiBlech', .35)
    for x in (15.8, 20.8, 25.8):
        gaube(g, x, hoch(D_NIEDER, 1.4) - .10, vz - 1.4, 0, 1.04, 1.36, 2.8, wange='PiSchiefer', u=.32)
    for x in (15.7, 20.3, 24.9, 28.0):
        gaube(g, x, hoch(D_NIEDER, 1.4) - .10, hz + 1.4, 180, 1.04, 1.36, 2.8, wange='PiSchiefer', dach='PiKupferAlt', u=.32)
    for x, z in ((15.6, a), (15.6, c), (20.7, m), (25.9, a), (25.9, c)):
        turm(g, x, 15.0, z, .82, .55, .85, 'spitz', laterne='PiSand', unten='PiSandGrau')
    rohr_(g, XE - .35, ZWV, 3.2, 10.0, 0, 1.0)
    rohr_(g, XB + .35, ZWH, 1.0, 10.0, 0, -1.0)


def kollision(g):
    g.kol([(-XB, 0), (XB, 0), (XB, ZR), (-XB, ZR)], .2, 13)
    for q in (-1, 1):
        g.kol([(q * XB, ZWV), (q * XE, ZWV), (q * XE, ZWH), (q * XB, ZWH)], .2, 10.3)


def bau():
    g = Geo()
    g.raum = MUSEUM
    lustfront(g)
    hoffront(g)
    attika(g)
    turm_uhr(g)
    dach(g)
    freitreppe(g)
    h = Geo()
    h.raum = MUSEUM
    zwischen(h)
    dazu(g, h)
    spiegeln(g, h)
    kollision(g)
    return entdoppeln(dunkle_spitzen(g))


def strahler():
    return [((x, 4.9, 2.4), 260) for x in (-11, -4.7, 4.7, 11)] + [((x, 1.2, -22.0), 220) for x in (-9, -3, 3, 9)] + [((q * 21, 3.4, -1.5), 200) for q in (-1, 1)]
