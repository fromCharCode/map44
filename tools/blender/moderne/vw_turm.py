"""Wagenturm der Gläsernen Manufaktur: 40 m hoch, 44 Scheiben im Umfang, 14 Ebenen über dem Platz (belegt sind 16 mit 280 Stellplätzen,
zwei liegen unter dem Platz). Aus dem Luftbild gemessen: Reihen alle 2,50 m, Stützen hinter jeder zweiten Scheibe, weißer
Betonschacht auf der Hallenseite, Dachaufbau. Angenommen: Innenleben hinter den Wagen (Aufzugsmast, Träger)."""
from vwlib import *

INFO = info('vw_turm.glb', TURM, ao_weite=3.0, teilhoehe=12.0, notes='Raster, Schacht und Dachaufbau aus dem Luftbild von 2024, Aufzüge angenommen')

EBENE = 2.5
E0, EN = 5.0, 14                           # erster Boden, Zahl der Ebenen
YK = E0 + EBENE * EN                       # 40,0: Unterkante Dachrand
BUCHT = 360.0 / 22
STUETZE0 = 148.32                          # Winkel einer Stütze (Richtung zur Kamera des Luftbilds), im Grundriss 0 = +x, 90 = +z
FUGE0 = STUETZE0 - 4.3
SCHACHT = (STUETZE0 + 3 * BUCHT, STUETZE0 + 7 * BUCHT)       # 197,4 bis 262,9 Grad
WAGEN_AB = 1
RA, RI = 14.15, 8.6                        # Stützenkreis, innerer Trägerkreis


def pol(r, grad):
    a = math.radians(grad)
    return TURM[0] + r * math.cos(a), TURM[1] + r * math.sin(a)


def rundwand(r, a0, a1, n, glatt=False):
    """Wand auf dem Kreis, von außen gesehen von links nach rechts (Winkel fallend), a0 < a1"""
    return Wand(bogen(*TURM, r, a1, a0, n), glatt=glatt, ds=99 if glatt else .55)


def kreisring(g, mat, r0, r1, a0, a1, y, oben=True, n=None, **k):
    n = n or max(1, int(round((a1 - a0) / (BUCHT if lmlib.GROB else BUCHT / 2))))
    A = np.radians(np.linspace(a0, a1, n + 1))
    m = 1 if lmlib.GROB or r1 - r0 < 2.5 else 2
    R = np.linspace(r0, r1, m + 1)
    X = TURM[0] + np.outer(np.cos(A), R)
    Z = TURM[1] + np.outer(np.sin(A), R)
    N = np.zeros(X.shape + (3,))
    N[..., 1] = 1 if oben else -1
    U = np.stack([np.outer(A, np.full(m + 1, r1)), np.tile(R, (n + 1, 1))], -1)
    k = {**N0, **k}
    g.grid(mat, np.stack([X, np.full(X.shape, float(y)), Z], -1), N, U, **k)


def glas(g):
    n = 22 if lmlib.FLACH else 44
    w = rundwand(TR, FUGE0, FUGE0 + 360, n)
    reihen = [E0 + EBENE * k for k in range(EN + 1)]
    if lmlib.FLACH:
        for i in range(n):
            a, b = w.c[i], w.c[i + 1]
            g.rect(w, a, b, DECK, YK + .3, 0, 'VGlasTurm', uvo=(0, -E0), age=0, ash=himmel(w, (a + b) / 2) / 4 + .05)
        return
    for i in range(n):
        a, b = w.c[i], w.c[i + 1]
        ri = himmel(w, (a + b) / 2)
        for y0, y1 in zip(reihen[:-1], reihen[1:]):
            g.scheibe_klar(w, a + .012, b - .012, y0 + .05, y1 - .05, 0, ri)
        if not lmlib.GROB:
            g.box(w, a - .02, a + .02, E0, YK, -.075, .012, 'VRahmenD', faces='flr', **N0)
    if lmlib.GROB:
        for i in range(0, n, 1):
            g.rect(w, w.c[i] - .03, w.c[i] + .03, E0, YK, .012, 'VRahmenD', **N0)
    # weiße Ringe auf jeder Ebene, unten und oben breiter
    P = [w.xz(s) for s in w.c[:-1]]
    for y in reihen[1:-1]:
        g.sweep('VWeiss', P, [(-.16, -.055), (.050, -.055), (.050, .055), (-.16, .055)], closed=True, base=y, smooth=False, **N0)
    g.sweep('VWeiss', P, [(-.30, -.30), (.055, -.30), (.055, .02), (-.30, .02)], closed=True, base=E0, smooth=False, **N0)
    g.sweep('VWeiss', P, [(-.40, -.02), (.085, -.02), (.085, .30), (.02, .42), (-.55, .42)], closed=True, base=YK, smooth=False, **N0)
    # Glasbrüstung mit Handlauf über der Dachkante
    for i in range(n):
        if not lmlib.GROB:
            g.scheibe_klar(w, w.c[i] + .02, w.c[i + 1] - .02, YK + .46, YK + 1.22, -.02, himmel(w, w.c[i] + .5))
            g.box(w, w.c[i] - .014, w.c[i] + .014, YK + .42, YK + 1.30, -.06, .0, 'VStahl', faces='flr', **N0)
    ring_ = [(*pol(TR - .03, FUGE0 + k * 360 / 44), ) for k in range(45)]
    g.tube('VWeiss', [(x, YK + 1.33, z) for x, z in ring_], .045, 6, **N0)


def frei(k):
    """Bucht k (Mitte zwischen Stütze k und k + 1) liegt nicht im Schacht"""
    return not 3 <= k % 22 < 7


def stellplaetze():
    """je Ebene (Bucht, Farbe, Form); im Luftbild sind die Ebenen in der Mitte fast leer"""
    rnd = random.Random(41)
    out = []
    for e in range(EN):
        leer = .10 if e < 7 else (.72 if e in (7, 8, 9) else .22 if e < 12 else .12)
        L = []
        for k in range(22):
            fa, fo, da = rnd.choice(FARBEN), int(rnd.random() < .32), rnd.random()
            if frei(k) and da >= leer:
                L.append((k, fa, fo))
        out.append(L)
    return out


def ebenen(g):
    n = EN + 1
    for e in range(n):
        y = E0 + EBENE * e
        dach = e == EN
        # Böden: je Bucht ein Blech mit Fuge, außen der Umgang hinter dem Glas
        for k in range(22):
            a0, a1 = STUETZE0 + k * BUCHT, STUETZE0 + (k + 1) * BUCHT
            if not frei(k):
                kreisring(g, 'VIBlech', 13.2, 14.75, a0, a1, y, True)
                kreisring(g, 'VIUnten', 13.2, 14.75, a0, a1, y - .10, False)
                continue
            f = .0 if lmlib.GROB else .55
            kreisring(g, 'VIBlech', RI, RA + .1, a0 + f, a1 - f, y, True)
            kreisring(g, 'VIUnten', RI, RA + .1, a0 + f, a1 - f, y - .07, False)
            if not lmlib.FLACH:
                kreisring(g, 'VIBlech', RA + .1, 14.75, a0, a1, y - .02, True)
            if not lmlib.GROB:
                # Fahrspuren als flache Schienen, darunter die Träger der Palette
                m = math.radians((a0 + a1) / 2)
                for q in (-.74, .74):
                    p0 = (TURM[0] + 9.3 * math.cos(m) - q * math.sin(m), TURM[1] + 9.3 * math.sin(m) + q * math.cos(m))
                    p1 = (TURM[0] + 14.05 * math.cos(m) - q * math.sin(m), TURM[1] + 14.05 * math.sin(m) + q * math.cos(m))
                    balken(g, (p0[0], y + .035, p0[1]), (p1[0], y + .035, p1[1]), .30, .035, 'VIHell', unten=False, oben=True)
        if not lmlib.FLACH:
            for k in range(22):
                a = STUETZE0 + k * BUCHT
                if frei(k) or frei(k - 1):
                    p, q = pol(RI, a), pol(RA, a)
                    balken(g, (p[0], y - .02, p[1]), (q[0], y - .02, q[1]), .12, .24, 'VIStahl')
            for r in ((RI,) if lmlib.GROB else (RI, RA)):
                m = 22
                for k in range(m):
                    if frei(k):
                        p, q = pol(r, STUETZE0 + k * BUCHT), pol(r, STUETZE0 + (k + 1) * BUCHT)
                        balken(g, (p[0], y - .02, p[1]), (q[0], y - .02, q[1]), .10, .26, 'VIStahl')
        if dach:
            continue
        for k, fa, fo in stellplaetze()[e]:
            # Die unterste Ebene steht neben dem Fußgänger: Dort setzt moderne.gd die Wagenmodelle des Spiels ein
            if e < WAGEN_AB and not lmlib.GROB:
                continue
            a = STUETZE0 + (k + .5) * BUCHT
            x, z = pol(14.0 - (2.12 if fo == 0 else 2.42) - .1, a)
            wagen(g, x, y + .035, z, math.radians(a), fa, fo)
        # Strahler je Bucht unter der Decke
        if not lmlib.GROB:
            for k in range(22):
                if frei(k):
                    a = STUETZE0 + (k + .5) * BUCHT
                    x, z = pol(13.6, a)
                    flaeche(g, 'VILicht', x - .11, x + .11, z - .11, z + .11, y + EBENE - .11, False, 9)
    for k in range(22):
        a = STUETZE0 + k * BUCHT
        if frei(k) or frei(k - 1):
            for r, h in ((RA, .10), (RI, .09)):
                x, z = pol(r, a)
                stuetze(g, x, z, h, DECK, YK, 'VIHell', 8 if not lmlib.GROB else 4)
    if not lmlib.GROB:
        # Auskreuzungen hinter dem Glas in jeder dritten Bucht
        for k in range(0, 22, 3):
            if frei(k):
                for e in range(EN):
                    y = E0 + EBENE * e
                    p, q = pol(RA + .12, STUETZE0 + k * BUCHT), pol(RA + .12, STUETZE0 + (k + 1) * BUCHT)
                    a, b = (p, q) if e % 2 else (q, p)
                    stange(g, (a[0], y + .05, a[1]), (b[0], y + EBENE - .1, b[1]), .018, 'VIStahl', 4)


def kern(g):
    # Betonschacht auf der Hallenseite
    a0, a1 = SCHACHT
    w = rundwand(13.2, a0 + .6, a1 - .6, 5 if lmlib.GROB else 12, glatt=True)
    g.rect(w, 0, w.L, DECK, YK, 0, 'VIWand', dy=EBENE, **N0)
    for a, um in ((a0 + .6, 1), (a1 - .6, 0)):
        p, q = pol(7.0, a), pol(13.2, a)
        ww = Wand([q, p] if um else [p, q])
        g.rect(ww, 0, ww.L, DECK, YK, 0, 'VIWand', dy=EBENE, **N0)
    wi = Wand(bogen(*TURM, 7.0, a0 + .6, a1 - .6, 4))
    g.rect(wi, 0, wi.L, DECK, YK, 0, 'VIWand', dy=EBENE, **N0)
    if lmlib.FLACH:
        return
    # Aufzugsmast in der Mitte: zwei Bühnen fahren an vier Schienen
    for x, z in ((-1.3, -1.0), (1.3, -1.0), (1.3, 1.0), (-1.3, 1.0)):
        stuetze(g, TURM[0] + x, TURM[1] + z, .11, DECK, YK, 'VIStahl', 6 if not lmlib.GROB else 4)
    for e in range(0, EN + 1):
        y = E0 + EBENE * e
        for a, b in (((-1.3, -1.0), (1.3, -1.0)), ((1.3, -1.0), (1.3, 1.0)), ((1.3, 1.0), (-1.3, 1.0)), ((-1.3, 1.0), (-1.3, -1.0))):
            balken(g, (TURM[0] + a[0], y, TURM[1] + a[1]), (TURM[0] + b[0], y, TURM[1] + b[1]), .08, .14, 'VIStahl')
    for y, a in ((13.1, 31.0), (28.4, 201.0)):
        m = math.radians(a)
        c, s = math.cos(m), math.sin(m)
        P = [(TURM[0] + c * u - s * v, TURM[1] + s * u + c * v) for u, v in ((1.5, -1.25), (6.9, -1.25), (6.9, 1.25), (1.5, 1.25))]
        g.poly('VIBlech', [(x, y, z) for x, z in P], n=(0, 1, 0), **N0)
        g.poly('VIUnten', [(x, y - .22, z) for x, z in P], n=(0, -1, 0), **N0)
        for i in range(4):
            p, q = P[i], P[(i + 1) % 4]
            balken(g, (p[0], y, p[1]), (q[0], y, q[1]), .06, .22, 'VGelb')


def dach(g):
    y = YK + .36
    kreisring(g, 'VDachbahn', 0.0 if lmlib.FLACH else 8.0, TR - .25, 0, 360, y, True, n=22 if lmlib.GROB else 44, age=.4)
    # Fahrschienen der Fassadenbefahranlage
    if not lmlib.GROB:
        for r in (10.9, 12.6):
            g.tube('VStahl', [(*[pol(r, k * 10)[0]], y + .10, pol(r, k * 10)[1]) for k in range(37)], .05, 5, **N0)
    # runder Aufbau, leicht gewölbtes Dach
    ro, yo = 9.15, YK + 3.55
    n = 16 if lmlib.FLACH else 24 if lmlib.GROB else 48
    g.lathe('VBlende', TURM, [(ro, y), (ro, y + 1.7), (ro, yo)], n, age=.2, ash=0)
    g.lathe('VBlende', TURM, [(ro, yo), (ro + .10, yo + .02), (ro + .10, yo + .20), (ro - .05, yo + .24)], n, **N0)
    g.lathe('VDachbahn', TURM, [(ro - .05, yo + .24), (6.0, yo + .38), (3.0, yo + .46), (0.02, yo + .5)], n, age=.35, ash=0)
    w = rundwand(ro, 0, 360, 96, glatt=True)
    if not lmlib.GROB:
        for a, b, y0, y1, m in ((118, 140, y + .9, y + 2.35, 'VLamelle'), (160, 172, y + 1.0, y + 2.2, 'VLamelle'), (176, 188, y + 1.0, y + 2.2, 'VLamelle'), (141.5, 145.5, y + .15, y + 2.25, 'VTuer')):
            s0, s1 = (360 - b) / 360 * w.L, (360 - a) / 360 * w.L
            g.box(w, s0, s1, y0, y1, -.02, .06, m, faces='flrtb', **N0)
    # eckiger Treppen- und Aufzugskopf auf der Hallenseite
    a = math.radians(214)
    c, s = math.cos(a), math.sin(a)
    P = [(TURM[0] + c * u - s * v, TURM[1] + s * u + c * v) for u, v in ((8.0, 3.4), (12.9, 3.4), (12.9, -3.0), (8.0, -3.0))]
    for i in range(4):
        w = Wand([P[(i + 1) % 4], P[i]])
        if w.at(np.array([w.L / 2]))[1][0] @ (np.mean([P[i], P[(i + 1) % 4]], 0) - np.mean(P, 0)) < 0:
            w = Wand([P[i], P[(i + 1) % 4]])
        g.rect(w, 0, w.L, y, yo + .35, 0, 'VBlende', age=.15, ash=0)
        if not lmlib.GROB:
            g.box(w, -.05, w.L + .05, yo + .35, yo + .47, -.2, .05, 'VKante', faces='flrtb', **N0)
    g.poly('VDachbahn', [(x, yo + .35, z) for x, z in P], n=(0, 1, 0), age=.35, ash=0)
    # Ausleger der Befahranlage
    f = pol(11.7, 236)
    k = pol(15.6, 232)
    kopf = pol(10.6, 240)
    stange(g, (f[0], y, f[1]), (f[0], y + 3.5, f[1]), .13, 'VWeiss', 8)
    stange(g, (kopf[0], y + 3.6, kopf[1]), (k[0], y + 3.85, k[1]), .11, 'VWeiss', 8)
    if not lmlib.GROB:
        g.lathe('VWeiss', f, [(.75, y + .1), (.75, y + 1.0), (.3, y + 1.15), (.02, y + 1.16)], 12, **N0)


def bau():
    g = Geo()
    glas(g)
    if not lmlib.FLACH:
        ebenen(g)
    kern(g)
    dach(g)
    P = [pol(TR + .06, k * 15) for k in range(24)]
    g.kol(P[::-1], DECK - .2, YK + .4)
    g.kol([pol(9.2, k * 20) for k in range(18)][::-1], YK + .4, YK + 3.9)
    return an_ort(g, TURM)


def strahler():
    L = []
    for e in range(EN):
        for k in range(22):
            if frei(k) and (k + e) % 2 == 0:
                x, z = pol(12.4, STUETZE0 + (k + .5) * BUCHT)
                L.append(((x, E0 + EBENE * (e + 1) - .35, z), 26.0))
    return lampen_ort(L, TURM)
