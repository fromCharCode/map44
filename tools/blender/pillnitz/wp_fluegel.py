"""Wasserpalais, gebogene Verbindungsbauten und die beiden Flügelbauten von 1788 bis 1791: grauweiß, Kupferdächer, Kolossalsäulen zum Garten"""
from pillib import *

INFO = info('wp_fluegel.glb', 'Flügelbauten des Wasserpalais mit den gebogenen Verbindungsbauten', flut=.35, zelle=22.0)
X0, X1, Z1, Z0 = 35.70, 75.95, -13.10, -24.13                   # Umriss des Gebälks
TR_ = 12.20
TERR = 8.60                                                      # Dachterrasse der Verbindungsbauten
WG, WS = Z0 + .74, X1 - .74                                      # Wandfluchten hinter den Säulen
ACHS = (3.35, 6.40, 9.45, 13.90, 17.0, 20.12, 23.25, 26.35, 30.80, 33.85, 36.90)
SAEULEN = (.42, 1.32, 4.90, 7.95, 11.22, 12.12, 15.45, 18.55, 21.68, 24.80, 28.13, 29.03, 32.30, 35.35, 38.93, 39.83)
BOGEN = (0, 1, 2, 8, 9, 10)                                      # Achsen mit Rundbogentüren in den Eckteilen
FS = ('PiSandGrau', .15)
KURVE = [(XP, -6.0)] + bogen(34.0, -11.4, 5.4, 90, 0, 14) + [(39.4, -13.15)]


def verbindung(g):
    w = Wand(KURVE, True, .75)
    ops = []
    for i, s in enumerate((1.55, 5.05, 8.55, 11.95)):
        if i == 1:
            ops.append(fenster(g, w, s, 1.25, PO + .05, 7.0, fasche=FS, laden='offen', innen='PiLadenBlau', rows=5, bank=False, holz='PiRahmenHell'))
        else:
            ops.append(fenster(g, w, s, 1.25, 4.62, 7.0, fasche=FS, laden='offen' if i < 3 else 'zu', innen='PiLadenBlau', rows=4, holz='PiRahmenHell'))
        if i == 2:
            o = Op(s, 1.35, .0, 2.35)
            g.fenster(w, o, .22, frame=[(.14, 0), (.14, .03), (0, .03)], mat=FS[0], glas=None, age=.35, ash=0)
            g.rect(w, o.a, o.b, o.y0, o.y1, -.2, 'PiRahmenHell', **N0)
            o.flach = False
        else:
            o = fenster(g, w, s, 1.15, 1.30, 2.30, fasche=(FS[0], .13), rows=3, cols=3, bank=False, holz='PiRahmenHell')
        ops.append(o)
    lochwand(g, w, 0, w.L, -.6, 8.2, ops, mat='PiWeiss', age=.3, ash=0)
    if not lmlib.GROB:
        for s in (.35, 3.3, 6.8, 10.25, 13.4):                    # flache Wandvorlagen zwischen den Achsen
            g.box(w, s - .32, s + .32, PO, 8.1, 0, .035, 'PiWeiss', faces='flr', age=.25, ash=0)
        for s in (1.55, 5.05, 8.55, 11.95):
            g.sweep('PiWeiss', [(s - .7, 7.42), (s - .7, 7.95), (s + .7, 7.95), (s + .7, 7.42)], [(.05, 0), (.03, .03), (0, 0)], w=w, plane='v', closed=True, age=.3, ash=0)
    g.sweep('PiStein', [(s, 0) for s in np.linspace(0, w.L, 20)], [(.06, -.6), (.06, .40), (.02, .45), (0, .45)], w=w, age=.55, ash=0)
    # Dachterrasse mit dunkler Bleikante
    D = KURVE + [(X0 - .02, Z1), (X0 - .02, ZG), (XP - .02, ZG)]
    g.sweep('PiWeiss', KURVE, [(0, 8.02), (.06, 8.08), (.10, 8.22), (.16, 8.30)], age=.35, ash=0)
    g.sweep('PiStein', KURVE, [(.10, 8.30), (.22, 8.34), (.25, 8.44), (.22, 8.56), (.10, TERR + .01), (-.3, TERR + .012)], age=.88, ash=0)
    g.poly('PiPlatten', [(x, TERR + .005, z) for x, z in D], n=(0, 1, 0), age=.6, ash=1)
    g.boden(D, TERR + .005)
    v = Wand([w.xz(s, .10) for s in np.linspace(.12, w.L - .15, 22)], True, .8)
    gelaender(g, v, 0, v.L, TERR, mat='PiGitterGrau')
    # Gartenseite
    w = Wand([(X0, ZG), (XP, ZG)])
    ops = [fenster(g, w, s, 1.2, 4.75, 7.0, fasche=FS, laden='zu', rows=4) for s in (1.45, 3.9)]
    lochwand(g, w, 0, w.L, 2.4, 8.3, ops, mat='PiWeiss', age=.3, ash=0)
    g.sweep('PiStein', [(X0, ZG), (XP, ZG)], [(0, 8.25), (.10, 8.34), (.14, 8.50), (.10, TERR + .01), (-.2, TERR + .012)], age=.8, ash=0)
    v = Wand([(X0, Z1 - .02), (X0, ZG)])                          # der Flügel liegt 10 cm hinter der Wand des Verbindungsbaus
    g.rect(v, 0, v.L, 2.4, TERR + .01, 0, 'PiWeiss', age=.3, ash=0)
    v = Wand([(X0 - .05, ZG - .02), (XP + .05, ZG - .02)])
    gelaender(g, v, 0, v.L, TERR, mat='PiGitterGrau')
    R = [(30.95, ZG + .1), (X0 + .1, ZG + .1), (X0 + .1, Z0 - .5), (30.95, Z0 - .5)]
    w = Wand([R[2], R[3], R[0]])
    g.rect(w, 0, w.L, 2.4, PO - .13, 0, 'PiStein', age=.5, ash=1)
    platte(g, R, PO - .16, PO, .08)
    g.poly('PiPlatten', [(x, PO + .012, z) for x, z in R], n=(0, 1, 0), age=.5, ash=1)
    g.boden(R, PO + .012)
    v = Wand([(31.03, Z0 - .42), (31.03, -16.0)])
    gelaender(g, v, 0, v.L, PO, mat='PiGitterGrau')
    g.kol(D, -.6, TERR - .02)


def balkon(g):
    """umlaufender Balkon am Verbindungsbau und vor der Elbseite des Flügels"""
    a = 1.08
    w = Wand(KURVE, True, .75)
    A = [(x, z) for x, z in (w.xz(s, a) for s in np.linspace(0, w.L, 20)) if z > Z1 + a + .15]
    A[0] = (XP - .02, A[0][1])
    A += [(39.4 + a, Z1 + a), (X1 + .02, Z1 + a)]
    I = [w.xz(s, -.1) for s in np.linspace(0, w.L, 14)]
    R = A + [(X1 + .02, Z1 - .1), (39.35, Z1 - .1)] + I[::-1]
    platte(g, R, 3.56, PO, .09, unter=True)
    g.poly('PiPlatten', [(x, PO + .012, z) for x, z in R], n=(0, 1, 0), age=.65, ash=1)
    g.boden(R, PO + .012)
    for s in (.5, 2.9, 3.6, 6.4, 7.2, 10.0, 10.8, 13.0):
        konsole_(g, w, s, 2.65, 3.56, .30, .95)
    f = Wand([(39.4, Z1), (X1, Z1)])
    n = 17
    for i in range(n):
        konsole_(g, f, 1.6 + (f.L - 2.0) * i / (n - 1), 2.75, 3.56, .28, .92)
    v = Wand([(x, z - (.07 if abs(z - (Z1 + a)) < .01 else 0)) for x, z in A], False)
    P = [w.xz(s, a - .07) for s in np.linspace(0.02, w.L, 24)]
    P = [p for p in P if p[1] > Z1 + a + .1] + [(39.4 + a - .07, Z1 + a - .07)]
    v = Wand(P, True, .8)
    gelaender(g, v, 0, v.L, PO, mat='PiGitterGrau')
    v = Wand([(39.4 + a - .07, Z1 + a - .07), (X1 - .05, Z1 + a - .07), (X1 - .05, Z1)])
    gelaender(g, v, 0, v.L, PO, mat='PiGitterGrau')


def bogenprofil(g, w, s, br, oben):
    """feiner Putzstab über dem Bogen"""
    r = br / 2 + .42
    g.sweep('PiWeiss', [(s - r, oben - br / 2 - .1)] + [(s - r * math.cos(a), oben - br / 2 + r * math.sin(a)) for a in np.linspace(0, math.pi, 11)] + [(s + r, oben - br / 2 - .1)],
            [(.05, 0), (.03, .035), (0, 0)], w=w, plane='v', age=.3, ash=0)


def tuerfeld(g, w, s, br, oben, d=0.0, glas=False):
    """Rundbogentür in breiter Fasche: zum Garten hell gerahmte Fenstertüren, an der Stirnseite geschlossene blaugraue Läden"""
    if glas:
        o = fenster(g, w, s, br, PO + .02, oben - br / 2, 'arch', fasche=(FS[0], .20), rows=6, cols=4, bank=False, holz='PiRahmenHell')
        if not lmlib.GROB:
            bogenprofil(g, w, s, br, oben)
        return o
    o = Op(s, br, PO + .02, oben - br / 2, 'arch')
    g.fenster(w, o, .20, d=d, frame=[(.20, 0), (.20, .05), (.06, .05), (0, .02)], mat=FS[0], glas=None, age=.35, ash=0)
    if lmlib.FLACH:
        o.flach = True
    t = o.ss()
    g.between(w, t, np.full_like(t, o.y0), o.hi(t), d - .16 if not lmlib.FLACH else d + .06, 'PiTuer', **N0)
    if not lmlib.GROB:
        for q in (-br / 4, 0, br / 4):
            g.box(w, s + q - (.035 if q == 0 else .012), s + q + (.035 if q == 0 else .012), o.y0, float(o.hi(s + q)) - .02, d - .16, d - (.12 if q == 0 else .15), 'PiTuer', faces='flr', **N0)
        bogenprofil(g, w, s, br, oben)
    return o


def saeule(g, w, s, d, y0=PO, y1=10.95):
    g.box(w, s - .47, s + .47, y0 - .02, y0 + .15, d - .47, d + .47, 'PiSand', age=.55, ash=0)
    g.column((s, d), .39, y0 + .15, y1, w=w, mat='PiSand', hb=.34, hc=.92, segs=14, cap=False, trommel=2.1, age=.45, ash=1.0)
    vor = g.grp
    g.capital(w, s, y1 - .92, .92, .66, d, 'PiSand', full=False, rund=True, age=.86)
    if not lmlib.GROB:
        g.grp = 'nah'
        for ang in (-72, -36, 0, 36, 72):                          # ein Blattkranz genügt aus Augenhöhe, sieben Meter darunter
            a = math.radians(ang)
            pos, n = w.at(np.array([s + math.sin(a) * .33], float))
            t = np.array([n[0][1], -n[0][0]])
            o = pos[0] + n[0] * (d + math.cos(a) * .33)
            out = t * math.sin(a) + n[0] * math.cos(a)
            g.leaf((o[0], y1 - .84, o[1]), (out[0], 0, out[1]), (0, 1, 0), .52, .28, .16, 'PiSand', nu=3, nv=5, age=.84, ash=0)
        g.grp = vor


def fluegel(g, ost):
    elbseite(g, ost)
    rumpf(g, ost)


def elbseite(g, ost):
    w = Wand([(X0, Z1), (X1, Z1)])
    ops = []
    for i, s in enumerate(ACHS):
        if i == 0:
            ops.append(fenster(g, w, s - .25, 1.15, TERR + .05, 10.80, fasche=FS, rows=4, bank=False, holz='PiRahmenHell'))
            continue
        ops.append(fenster(g, w, s, 1.22, 9.32, 10.76, fasche=FS, laden='zu' if i in ((6, 9) if ost else (1, 10)) else 'offen', innen='PiLadenBlau', rows=2, blatt=.60, auf=.08, holz='PiRahmenHell'))
        if i in BOGEN:
            ops.append(fenster(g, w, s, 1.30, PO + .05, 6.62, 'arch', fasche=FS, laden='zu', rows=5, bank=False))
        else:
            ops.append(fenster(g, w, s, 1.25, 4.20, 6.95, fasche=FS, laden='zu', rows=4, holz='PiRahmenHell'))
        # Sockelgeschoss unter dem Balkon
        if i in (4, 8):
            o = Op(s, 1.2, .15, 2.45)
            g.fenster(w, o, .22, frame=[(.14, 0), (.14, .03), (0, .03)], mat=FS[0], glas=None, age=.4, ash=0)
            g.rect(w, o.a, o.b, o.y0, o.y1, -.2, 'PiRahmenHell', **N0)
            o.flach = False
        else:
            o = fenster(g, w, s, 1.05, 1.35, 2.25, fasche=(FS[0], .12), rows=3, cols=3, bank=False, holz='PiRahmenHell')
        ops.append(o)
    lochwand(g, w, 0, w.L, -.4, 11.25, ops, mat='PiWeiss', age=.3, ash=0)
    if not lmlib.GROB:
        for i, s in enumerate(ACHS):
            if i and i not in BOGEN:
                g.sweep('PiWeiss', [(s - .62, 7.45), (s - .62, 8.75), (s + .62, 8.75), (s + .62, 7.45)], [(.05, 0), (.03, .03), (0, 0)], w=w, plane='v', closed=True, age=.3, ash=0)
            elif i:
                g.sweep('PiWeiss', [(s - 1.0, 6.2)] + [(s - 1.0 * math.cos(a), 6.62 + 1.0 * math.sin(a)) for a in np.linspace(0, math.pi, 11)] + [(s + 1.0, 6.2)], [(.05, 0), (.03, .03), (0, 0)], w=w, plane='v', age=.3, ash=0)
    for s in (11.68, 28.58, w.L - .35, 4.0):
        if s > 5:
            g.box(w, s - .34, s + .34, PO, 11.1, 0, .04, 'PiWeiss', faces='flr', age=.25, ash=0)


def rumpf(g, ost):
    """alles außer der Elbseite: Gartenseite mit Säulen, Stirnseite, Gebälk und Dach"""
    # Schmalseite am Verbindungsbau
    v = Wand([(X0, Z0), (X0, Z1)])
    g.rect(v, 0, v.L, 2.4, 11.25, 0, 'PiWeiss', age=.35, ash=0)
    # Gartenseite: Wand hinter Kolossalsäulen
    b = Wand([(X1, WG), (X0, WG)])
    gb = Wand([(X1, Z0), (X0, Z0)])
    ops = []
    for s in ACHS:
        t = b.L - s
        ops.append(tuerfeld(g, b, t, 1.42, 7.35, glas=True))
        ops.append(fenster(g, b, t, 1.32, 9.20, 10.62, fasche=FS, rows=2, cols=2, holz='PiRahmenHell'))
    lochwand(g, b, 0, b.L, PO - .1, 11.0, ops, mat='PiWeiss', age=.35, ash=0)
    for s in SAEULEN:
        saeule(g, gb, gb.L - s, -.40)
    # Stirnseite
    e = Wand([(WS, Z1), (WS, Z0)])
    ge = Wand([(X1, Z1), (X1, Z0)])
    ops = []
    for s in (2.76, 5.52, 8.28):
        ops.append(tuerfeld(g, e, s, 1.42, 7.35))
        ops.append(fenster(g, e, s, 1.32, 9.20, 10.62, fasche=FS, rows=2, cols=2, holz='PiRahmenHell'))
    lochwand(g, e, 0, e.L, PO - .1, 11.0, ops, mat='PiWeiss', age=.35, ash=0)
    v = Wand([(X1 - .02, Z1), (WS, Z1 - .001)][::-1])
    for s in (.45, 1.36, 4.14, 6.90, 9.72):
        saeule(g, ge, s, -.40)
    # Sockel mit Stufe, Gebälk, glatte Hohlkehle
    S = [(X1 + 1.35, Z1 - .02), (X1 + 1.35, Z0 - .5), (X0 - .02, Z0 - .5)]
    v = Wand(S)
    g.rect(v, 0, v.L, 1.4, PO - .13, 0, 'PiStein', age=.6, ash=1)
    R = [(X0, Z0 + .8), (X1 - .8, Z0 + .8), (X1 - .8, Z1), (X1 + 1.35, Z1), (X1 + 1.35, Z0 - .5), (X0, Z0 - .5)]
    platte(g, R, PO - .16, PO, .07)
    g.poly('PiPlatten', [(x, PO + .012, z) for x, z in R], n=(0, 1, 0), age=.6, ash=1)
    g.boden(R, PO + .012)
    v = Wand([(X1 - .8, Z1), (X1 + 1.35, Z1)])
    g.rect(v, 0, v.L, -.4, PO - .1, 0, 'PiStein', age=.6, ash=1)
    U = [(X0, Z1), (X1, Z1), (X1, Z0), (X0, Z0)]
    g.sweep('PiSand', [(X1, Z1 - .01), (X1, Z0), (X0, Z0)], [(-.74, 10.95), (0, 10.95), (0, 11.12), (.03, 11.14), (.03, 11.26), (0, 11.30)], age=.45, ash=0)
    g.sweep('PiSand', [(X0, Z1), (X1, Z1)], [(0, 11.08), (.03, 11.10), (.03, 11.26), (0, 11.30)], age=.45, ash=0)
    g.sweep('PiWeiss', U, kehle(1.12, 11.25, TR_), closed=True, age=.35, ash=0)
    traufe(g, U, TR_, 1.12, closed=True)
    # Dächer
    a = 1.29
    x0, x1, z0, z1 = X0 - a, X1 + a, Z0 - a, Z1 + a
    m, h = (z0 + z1) / 2, (z1 - z0) / 2
    pz = np.array([(0, 12.36), (1.2, 12.72), (2.2, 13.2), (3.2, 13.82), (4.2, 14.48), (5.2, 15.18), (6.1, 15.88), (h, 16.35)])
    xa, xb = x0 + 9.5, x1 - 9.5
    for A, B, q in ((xa, xb, 1), (xb, xa, -1)):
        zz = m + q * (h - pz[:, 0])
        haut(g, np.stack([pz[:, 0] * 0 + A, pz[:, 1], zz], 1), np.stack([pz[:, 0] * 0 + B, pz[:, 1], zz], 1), 'PiKupfer', .35)
    linie(g, 'PiKupfer', [(xa, 16.36, m), (xb, 16.36, m)], .09)
    px = [(0, 12.37), (.6, 12.86), (1.1, 13.32), (1.6, 13.85), (2.1, 14.4), (2.6, 14.96), (3.1, 15.52), (3.6, 16.12), (4.1, 16.78), (4.65, 17.5)]
    k = h / 4.65
    for i, (u, v) in enumerate(((x0, x0 + 13.9), (x1 - 13.9, x1))):
        zeltdach(g, u, z0, v, z1, [(e_, e_ * k, y) for e_, y in px], 'PiKupfer', .32, matz={'r': 'PiKupferDunkel'} if i and ost else None)
        linie(g, 'PiKupfer', [(u + 4.65, 17.52, m), (v - 4.65, 17.52, m)], .09)
        for x in (u + 5.4, v - 5.4):
            turm(g, x, 17.40, m, .88, .78, 1.02, 'spitz', 'PiWeiss', 'PiMauer', 'BlechDunkel', 'stab')
        gaube(g, (u + v) / 2, 13.15, z1 - 1.55, 0, 1.15, 1.32, 2.8, 'zelt', 'PiWeiss', 'PiKupfer', 'PiWeiss')
        gaube(g, (u + v) / 2, 13.15, z0 + 1.55, 180, 1.15, 1.32, 2.8, 'zelt', 'PiWeiss', 'PiKupfer', 'PiWeiss')
    for s in (15.7, 24.5):
        turm(g, X0 + s, 16.22, m, .82, .62, .92, 'spitz', 'PiWeiss', 'PiMauer', 'BlechDunkel', 'stab')
        gaube(g, X0 + s, 12.95, z1 - 1.6, 0, 1.12, 1.28, 2.6, 'rund' if ost else 'zelt', 'PiWeiss', 'PiKupfer', 'PiWeiss')
        gaube(g, X0 + s, 12.95, z0 + 1.6, 180, 1.12, 1.28, 2.6, 'rund', 'PiWeiss', 'PiKupfer', 'PiWeiss')
    for s in (12.0, 28.2):
        rohr_(g, X0 + s, Z1, PO, 12.3, 0, 1.0)
        rohr_(g, X0 + s, Z0, PO, 12.3, 0, -1.0)
    g.kol([(X0, Z1), (WS, Z1), (WS, WG), (X0, WG)], -.4, 12.3)
    for s in SAEULEN:
        x = X0 + s
        g.kol([(x - .36, Z0 + .74), (x + .36, Z0 + .74), (x + .36, Z0 + .04), (x - .36, Z0 + .04)], PO, 11)


def seite(ost):
    g = Geo()
    g.raum = MUSEUM
    verbindung(g)
    balkon(g)
    fluegel(g, ost)
    return g


def bau():
    g = Geo()
    dazu(g, seite(True))
    spiegeln(g, seite(False))
    return entdoppeln(g)


def strahler():
    return [((q * x, 1.2, -9.5), 200) for q in (-1, 1) for x in (45, 56, 68)] + [((q * x, 3.4, -28.0), 220) for q in (-1, 1) for x in (40, 50, 60, 71)]
