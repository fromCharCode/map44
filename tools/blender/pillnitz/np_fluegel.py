"""Neues Palais, die beiden Seitenflügel um den Fliederhof: niedriger Trakt, erhöhter Mittelteil mit drei Giebelverdachungen, Kopfteil mit
Venezianischem Fenster an der Stirn. Schieferdächer, Gauben und Türmchen mit grünem Kupfer. Die Außenseiten sind nicht belegt und
folgen der Hofseite ohne Türen"""
from np_mass import *

INFO = info('np_fluegel.glb', 'Seitenflügel des Neuen Palais am Fliederhof', flut=.3, zelle=22.0, **NEU)
HI, HA = 27.8, 42.0                                               # Hof- und Außenwand des erhöhten Teils
ZA0, ZA1, ZE = -35.6, -58.4, -78.15                               # Grenzen des erhöhten Teils, Stirn
ZN = -16.7
MH = (ZA0 + ZA1) / 2
MW = (XI + XA) / 2
KA, KH = .36, .40                                                 # Dachüberstand niedrig und hoch


def wand(g, aussen, z0, z1, x, achsen, trauf, **k):
    """Wand eines Trakts zwischen z0 > z1; achsen als Lauflänge ab z0"""
    L = z0 - z1
    w = Wand([(x, z0), (x, z1)] if aussen else [(x, z1), (x, z0)])
    S = [s if aussen else L - s for s in achsen]
    extra = [s if aussen else L - s for s in k.get('extra', ())]
    hofwand(g, w, S, trauf, extra=extra, giebel=k.get('giebel', ()), ober=k.get('ober'), durch=k.get('durch'))
    P = [(0, 0), (w.L, 0)]
    g.sweep(PUTZ, P, [(0, 8.92), (.05, 8.94), (.05, 9.04), (0, 9.08)], w=w, age=.3, ash=0)
    if k.get('ober'):
        g.sweep(PUTZ, P, [(0, 11.52), (.04, 11.54), (.04, 11.64), (0, 11.68)], w=w, age=.3, ash=0)
    return w


def venezianisch(g, w, s):
    """dreiteiliges Fenster der Stirnseite: Bogen in der Mitte, zwei schmale Rechtecke mit eigenem Gebälk"""
    m = bogenfenster(g, w, s, 1.25, 5.10, 7.55, .24, rows=4)
    ops = [m] + [fenster(g, w, s + q * 1.38, .78, 5.10, 7.10, fasche=(STEIN, .12), cols=2, rows=4, holz='PiRahmenHell') for q in (-1, 1)]
    for q in (-1, 1):
        a, b = sorted((s + q * .80, s + q * 1.98))
        g.sweep(STEIN, [(a, 0), (b, 0)], [(0, 7.24), (.05, 7.26), (.06, 7.40), (.16, 7.46), (.16, 7.55), (0, 7.60)], w=w, caps=True, age=.45, ash=0)
        for x in (s + q * .90, s + q * 1.88):
            g.box(w, x - .09, x + .09, 5.10, 7.26, 0, .08, STEIN, faces='flr', age=.4, ash=0)
    return ops


def waende(g, seite):
    a = [1.95 + 3.0 * i for i in range(6)]
    wand(g, False, ZWH, ZA0, XI, [s - .2 for s in a], 9.95)
    wand(g, True, ZN, ZA0, XA, a, 9.95)
    L = ZA0 - ZA1
    b = [L / 2 + 3.05 * i for i in range(-3, 4)]
    for aussen, x in ((False, HI), (True, HA)):
        wand(g, aussen, ZA0, ZA1, x, b, 12.75, ober=(9.55, 10.75), giebel=(2, 3, 4), durch=3)
    c = [4.40 + 3.29 * i for i in range(5)]
    wand(g, False, ZA1, ZE, XI, c, 9.95, extra=(1.30,))
    wand(g, True, ZA1, ZE, XA, c, 9.95)
    # Stirnen des erhöhten Teils über und neben den niedrigen Trakten
    for z, vorn in ((ZA0, True), (ZA1, False)):
        for p, q in ((HI, XI), (XA, HA)):
            v = Wand([(p, z), (q, z)] if vorn else [(q, z), (p, z)])
            g.rect(v, 0, v.L, .3, 9.9, 0, PUTZ, age=.35, ash=0)
        v = Wand([(HI, z), (HA, z)] if vorn else [(HA, z), (HI, z)])
        g.rect(v, 0, v.L, 9.9, 12.75, 0, PUTZ, age=.3, ash=0)
    # Stirnseite
    w = Wand([(XA, ZE), (XI, ZE)])
    m = w.L / 2
    unten = [fenster(g, w, m + q * 3.55, .98, 1.72, 3.30, fasche=(STEIN, .12), cols=4, rows=4, holz='PiRahmenHell', dep=.2) for q in (-1, 0, 1)]
    lochwand(g, w, 0, w.L, .3, 4.05, unten, mat=FUGE, age=.35, ash=0)
    lochwand(g, w, 0, w.L, 4.05, 9.95, venezianisch(g, w, m), mat=PUTZ, age=.3, ash=0)
    P = [(0, 0), (w.L, 0)]
    g.sweep('PiStein', P, [(.07, .3), (.07, 1.28), (.02, 1.34), (0, 1.34)], w=w, age=.55, ash=0)
    g.box(w, 0, w.L, 4.05, 4.98, 0, .035, STEIN, faces='ftb', age=.4, ash=0)
    g.sweep(STEIN, P, [(.035, 4.90), (.09, 4.95), (.09, 5.02), (0, 5.06)], w=w, age=.45, ash=0)
    g.sweep(PUTZ, P, [(0, 8.92), (.05, 8.94), (.05, 9.04), (0, 9.08)], w=w, age=.3, ash=0)
    # Durchgang durch den erhöhten Teil
    for q in (-1, 1):
        z = MH + q * 1.0
        v = Wand([(HI + .2, z), (HA - .2, z)] if q < 0 else [(HA - .2, z), (HI + .2, z)])
        g.rect(v, 0, v.L, .3, 3.32, 0, PUTZ, age=.5, ash=0)
    g.poly(PUTZ, [(x, 3.30, z) for x, z in ((HI, MH - 1), (HA, MH - 1), (HA, MH + 1), (HI, MH + 1))], n=(0, -1, 0), age=.5, ash=0)


def daecher(g, seite):
    e, y = np.array(D_NIEDER).T
    xi, xa = XI - KA, XA + KA
    # vorn an Zwischentrakt (Kehle) und Eckpavillon, hinten an den erhöhten Teil
    ueber = -17.05 + 1.04 * einzug(D_ECK, y) + .5
    zi = np.where(y < 12.8, np.minimum(-17.26 + e, -16.55), ueber)
    za = np.where(y < 12.8, -16.55, ueber)
    zh = np.where(y < 13.0, ZA0 - .05, ZA0 + KH - einzug(D_HOCH, y) - .5)
    zv = np.where(y < 13.0, ZA1 + .05, ZA1 - KH + einzug(D_HOCH, y) + .5)
    ze = ZE - KA + e
    A = lambda x, z: np.stack([x, y, z], 1)
    haut(g, A(xi + e, zh), A(xi + e, zi), 'PiSchiefer', .3)
    haut(g, A(xa - e, za), A(xa - e, zh), 'PiSchiefer', .3)
    haut(g, A(xi + e, ze), A(xi + e, zv), 'PiSchiefer', .3)
    haut(g, A(xa - e, zv), A(xa - e, ze), 'PiSchiefer', .3)
    haut(g, A(xa - e, ze), A(xi + e, ze), 'PiSchiefer', .3)
    if not lmlib.FLACH:
        for x in (xi + e, xa - e):
            g.tube('PiSchiefer', [(a, b + .015, c) for a, b, c in zip(x, y, ze)], .055, 5, age=.45, ash=0)
    a, b = xi + 5.6, xa - 5.6
    K = [(a, 15.08), (MW, 15.20), (b, 15.08)]
    for z0, z1 in ((zi[-1], zh[-1]), (zv[-1], ze[-1])):
        haut(g, [(x, h, z0) for x, h in K], [(x, h, z1) for x, h in K], 'PiBlech', .35)
    v = Wand([(b, ze[-1]), (a, ze[-1])])
    g.between(v, np.array([0, v.L / 2, v.L]), np.full(3, 15.0), np.array([15.08, 15.20, 15.08]), 0, 'PiBlech', age=.4, ash=0)
    # Traufen: Hofseite, Außenseite mit Stirn
    kranzgesims(g, [(XI, ZA0 - .05), (XI, ZWH + .1)], 9.95, .20)
    kranzgesims(g, [(XA, ZN + .1), (XA, ZA0 - .05)], 9.95, .20)
    kranzgesims(g, [(XA, ZA1 + .05), (XA, ZE), (XI, ZE), (XI, ZA1 + .05)], 9.95, .20)
    # erhöhter Teil
    kranzgesims(g, [(HI, ZA0), (HA, ZA0), (HA, ZA1), (HI, ZA1)], 12.77, .24, True)
    x0, x1, z0, z1 = HI - KH, HA + KH, ZA1 - KH, ZA0 + KH
    zeltdach(g, x0, z0, x1, z1, [(p, p, h) for p, h in D_HOCH], 'PiSchiefer', .3)
    f = D_HOCH[-1][0]
    m = (x0 + x1) / 2
    K = [(x0 + f, 18.09), (m, 18.22), (x1 - f, 18.09)]
    haut(g, [(x, h, z1 - f) for x, h in K], [(x, h, z0 + f) for x, h in K], 'PiBlech', .35)
    for z, v in ((z1 - f, Wand([(x0 + f, z1 - f), (x1 - f, z1 - f)])), (z0 + f, Wand([(x1 - f, z0 + f), (x0 + f, z0 + f)]))):
        g.between(v, np.array([0, v.L / 2, v.L]), np.full(3, 18.0), np.array([18.09, 18.22, 18.09]), 0, 'PiBlech', age=.4, ash=0)
    K = dict(wange='PiSchiefer', dach='PiKupfer', u=.32)
    u = 1.4
    h = hoch(D_NIEDER, u) - .10
    for z in (-21.4, -25.6, -29.75, -33.6, -60.4, -64.3, -68.3, -72.4):
        gaube(g, xi + u, h, z, -90, 1.04, 1.36, 2.8, **K)
        gaube(g, xa - u, h, z, 90, 1.04, 1.36, 2.8, **K)
    gaube(g, MW, h, ZE - KA + u, 180, 1.5, 1.5, 2.8, **K)
    h = hoch(D_HOCH, u) - .10
    for z in (-42.0, -47.0, -52.0):
        gaube(g, x0 + u, h, z, -90, 1.04, 1.36, 2.8, **K)
        if seite > 0 or z != -47.0:
            gaube(g, x1 - u, h, z, 90, 1.04, 1.36, 2.8, **K)
    T = dict(laterne='PiSand', unten='PiSandGrau', dach='PiKupfer')
    for z in (-22.5, -27.5, -32.8, -61.2, -67.2, -72.0):
        for x in (a, b):
            turm(g, x, 15.0, z, .82, .55, .85, 'spitz', **T)
    for z in (-41.8, -47.0, -52.0):
        for x in (x0 + f, x1 - f):
            if z != -47.0 or x < m:
                turm(g, x, 18.0, z, .82, .55, .85, 'spitz', **T)
    if seite < 0:
        dachreiter(g, 38.2, -47.0)
    for z, x, n in ((ZA0 + .3, XI, -1), (ZA1 - .3, XI, -1), (ZE + .3, XI, -1), (ZA0 + .3, XA, 1), (ZA1 - .3, XA, 1), (ZE + .3, XA, 1)):
        rohr_(g, x, z, .8, 10.0, n, 0)


def dachreiter(g, x, z):
    """Laterne mit Kupferhaube auf der Außenseite des Südflügels, nur dort (DOM1: 20,7)"""
    b, y0, y1 = 1.25, 14.6, 19.3
    E = [(x - b, z + b), (x + b, z + b), (x + b, z - b), (x - b, z - b)]
    for i in range(4):
        w = Wand([E[i], E[(i + 1) % 4]])
        o = fenster(g, w, b, 1.15, 17.0, 18.2, 'arch', fasche=(PUTZ, .14), cols=3, rows=2, holz='PiRahmenHell', dep=.15)
        lochwand(g, w, 0, w.L, y0, y1, [o], mat='PiHell', age=.35, ash=0)
    g.sweep('PiKupfer', E, [(0, y1 - .1), (.10, y1 - .02), (.24, y1 + .06), (.24, y1 + .14)], closed=True, age=.4, ash=0)
    a = b + .24
    zeltdach(g, x - a, z - a, x + a, z + a, [(0, 0, y1 + .13), (.35, .35, y1 + .30), (.70, .70, y1 + .62), (1.0, 1.0, y1 + 1.05), (1.22, 1.22, y1 + 1.55)], 'PiKupfer', .4)
    g.lathe('PiKupfer', (x, z), [(.30, y1 + 1.4), (.34, y1 + 1.6), (.22, y1 + 1.85), (.05, y1 + 2.0), (.04, y1 + 2.5)], 10, age=.4, ash=0)


def kollision(g):
    g.kol([(XI, ZWH), (XA, ZWH), (XA, ZA0), (XI, ZA0)], .1, 10.3)
    g.kol([(XI, ZA1), (XA, ZA1), (XA, ZE), (XI, ZE)], .1, 10.3)
    for a, b in ((ZA0, MH + 1.0), (MH - 1.0, ZA1)):
        g.kol([(HI, a), (HA, a), (HA, b), (HI, b)], .1, 13.1)
    g.kol([(HI, MH + 1), (HA, MH + 1), (HA, MH - 1), (HI, MH - 1)], 3.3, 13.1)


def bau():
    g = Geo()
    g.raum = MUSEUM
    for seite in (1, -1):
        h = Geo()
        h.raum = MUSEUM
        waende(h, seite)
        daecher(h, seite)
        kollision(h)
        (dazu if seite > 0 else spiegeln)(g, h)
    return entdoppeln(dunkle_spitzen(g))


def strahler():
    return [((q * 26.0, 1.2, z), 200) for q in (-1, 1) for z in (-24, -41, -53, -70)]
