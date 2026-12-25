"""Neues Palais, die beiden Eckpavillons mit Kolossalsäulen und vier Türmchen auf dem Dach, dazu die Viertelkreisgalerien mit
Dachterrasse, die an die Flügelbauten von Wasserpalais und Bergpalais anschließen. Die Grundrisse der Galerien weichen im Kataster
voneinander ab, deshalb hat jede Seite ihren eigenen Linienzug"""
from np_mass import *
import wp_fluegel as F

INFO = info('np_ecken.glb', 'Eckpavillons des Neuen Palais mit den Viertelkreisgalerien', flut=.4, **NEU)
X0, X1, Z1, Z0 = 29.6, 41.9, -3.45, -16.6                         # Wände
GX0, GX1, GZ1, GZ0 = 29.55, 42.75, -2.25, -16.65                  # Flucht des Gebälks
RAND = .40
MX, MZ = (GX0 + GX1) / 2, (GZ0 + GZ1) / 2
FZ = 1.04
TERR = 8.62                                                       # Dachterrasse der Galerien nach DOM1 8,65 bis 8,75
# Linienzüge nach dem Kataster, rechts und (gespiegelt notiert) links: Lustgartenseite, Rückseite, Durchgang
KURVEN = {
    1: ([(38.0, -3.5), (38.1, .5), (38.9, 3.6), (39.8, 5.5), (41.1, 7.4), (42.1, 8.4), (43.2, 9.3), (44.9, 10.3), (47.1, 11.3), (50.0, 12.1), (53.1, 12.4), (62.5, 12.1)],
        [(62.5, 8.5), (52.9, 8.8), (50.0, 8.4), (46.6, 7.4), (45.4, 6.5), (43.4, 4.4), (42.2, 2.3), (41.6, .7), (41.3, -1.5), (41.3, -3.5)], 55.1),
    -1: ([(37.9, -3.5), (37.9, -.6), (38.4, 2.5), (38.9, 4.1), (40.1, 7.0), (41.3, 8.9), (42.6, 10.7), (44.6, 12.6), (46.9, 14.2), (48.2, 14.9), (50.6, 16.0), (52.1, 16.4), (54.0, 16.7), (55.9, 16.8), (63.2, 16.0)],
         [(63.2, 12.3), (55.2, 13.1), (53.4, 12.9), (50.6, 12.0), (47.8, 10.4), (45.5, 8.5), (43.8, 6.2), (42.5, 3.7), (41.7, .9), (41.4, -1.5), (41.4, -3.5)], 52.7)}
AUSSEN = (-6.0, -9.55, -13.1)                                     # Fensterachsen der Außenseite, angenommen


def pavillon(g):
    w = Wand([(X0, Z1), (X1, Z1)])
    ops = [bogenfenster(g, w, x - X0, 1.36, SAAL + .12, 7.18, .28) for x in (32.65, 35.75)]
    ops += [fenster(g, w, x - X0, 1.34, 9.42, 10.78, fasche=(STEIN, .16), rows=3, cols=4, holz='PiRahmenHell') for x in (32.65, 35.75, 38.85)]
    lochwand(g, w, 0, w.L, SAAL - .1, 11.5, ops, mat=PUTZ, age=.3, ash=0)
    v = Wand([(X1, Z1), (X1, Z0)])
    ops = []
    for z in AUSSEN:
        ops.append(bogenfenster(g, v, Z1 - z, 1.36, SAAL + .12, 7.18, .28))
        ops.append(fenster(g, v, Z1 - z, 1.34, 9.42, 10.78, fasche=(STEIN, .16), rows=3, cols=4, holz='PiRahmenHell'))
    lochwand(g, v, 0, v.L, SAAL - .1, 11.5, ops, mat=PUTZ, age=.3, ash=0)
    u = Wand([(X0, ZWV - .1), (X0, Z1)])
    g.rect(u, 0, u.L, 2.4, 11.5, 0, PUTZ, age=.3, ash=0)
    u = Wand([(X0, Z0), (X0, ZWV - .1)])
    g.rect(u, 0, u.L, 9.8, 12.6, 0, PUTZ, age=.3, ash=0)
    u = Wand([(X1, Z0), (X0, Z0)])
    g.rect(u, 0, u.L, 9.8, 12.6, 0, PUTZ, age=.3, ash=0)
    g.rect(u, 0, .8, .3, 9.8, 0, PUTZ, age=.3, ash=0)
    # Säulen, an den Ecken gekuppelt; über der Galerie sieht man nur die obere Hälfte
    for x in (30.05, 31.10, 34.25, 37.25, 40.40, 41.45):
        F.saeule(g, w, x - X0, .74, SAAL, 11.2)
    for z in (-4.0, -7.78, -11.32, -15.0, -16.05):
        F.saeule(g, v, Z1 - z, .43, SAAL, 11.2)
    # Sockel unter den Säulen mit Kellerfenstern
    a, b, y = GZ1 + .12, GX1 + .12, SAAL
    S = Wand([(X0 - .1, ZWV), (X0 - .1, a), (38.05, a)])
    n = S.L - (38.05 - X0 + .1)
    keller = [fen(g, S, n + x - X0 + .1, .80, 3.40, 3.85, dep=.3, frame=None, cols=2, rows=1, bank=False, holz='PiRahmenHell') for x in (32.65, 35.75)]
    g.panel(S, 0, S.L, 2.4, y - .12, keller, 0, 'PiSandAlt', age=.45, ash=1)
    g.sweep('PiSandAlt', [(X0 - .1, ZWV), (X0 - .1, a), (38.05, a)], [(0, y - .14), (.05, y - .12), (.05, y - .03), (.03, y), (-1.4, y)], age=.5, ash=0)
    S = Wand([(41.4, a), (b, a), (b, GZ0), (X1 - .1, GZ0)])
    g.rect(S, 0, S.L, .3, y - .12, 0, 'PiSandAlt', age=.45, ash=1)
    g.sweep('PiSandAlt', [(41.4, a), (b, a), (b, GZ0), (X1 - .1, GZ0)], [(0, y - .14), (.05, y - .12), (.05, y - .03), (.03, y), (-1.2, y)], age=.55, ash=0)
    # Gebälk
    A = [(GX0, ZWV), (GX0, GZ1), (GX1, GZ1), (GX1, GZ0), (X1 - .1, GZ0)]
    g.sweep(STEIN, A, [(-.80, 11.2), (0, 11.2), (0, 11.38), (.04, 11.40), (.04, 11.54), (.09, 11.58), (.09, 11.64), (0, 11.68)], age=.45, ash=0)
    g.sweep(PUTZ, A, [(0, 11.66), (0, 12.40)], age=.3, ash=0)
    k = GZ1 - .80
    g.rect(Wand([(GX1 - .8, k), (X0, k)]), 0, GX1 - .8 - X0, 11.2, 11.5, 0, PUTZ, age=.4, ash=0)
    g.poly(PUTZ, [(X0, 11.49, Z1), (X0, 11.49, k), (GX1 - .8, 11.49, k), (GX1 - .8, 11.49, Z1)], n=(0, -1, 0), age=.45, ash=0)
    # Dach
    R = [(GX0, GZ1), (GX1, GZ1), (GX1, GZ0), (GX0, GZ0)]
    kranzgesims(g, R, 12.62, .24, True, .30)
    x0, x1, z0, z1 = GX0 - RAND, GX1 + RAND, GZ0 - RAND, GZ1 + RAND
    zeltdach(g, x0, z0, x1, z1, [(e, e * FZ, h) for e, h in D_ECK], 'PiSchiefer', .3)
    e = D_ECK[-1][0]
    g.poly('PiBlech', [(x0 + e, 19.14, z1 - e * FZ), (x1 - e, 19.14, z1 - e * FZ), (x1 - e, 19.14, z0 + e * FZ), (x0 + e, 19.14, z0 + e * FZ)], n=(0, 1, 0), age=.4, ash=0)
    for p in (-1, 1):
        for q in (-1, 1):
            turm(g, MX + p * 1.80, 18.95, MZ + q * 2.0, .86, .62, .92, 'spitz', laterne='PiSand', unten='PiSandGrau')
    gaube(g, MX, hoch(D_ECK, 1.45) - .10, z1 - 1.45 * FZ, 0, 1.24, 1.68, 2.8, wange='PiSchiefer', u=.30)
    gaube(g, x1 - 1.45, hoch(D_ECK, 1.45) - .10, MZ, 90, 1.24, 1.68, 2.8, wange='PiSchiefer', u=.30)
    for x, z in ((x0 + .3, z1 - .3), (x1 - .3, z1 - .3), (x1 - .3, z0 + .3)):
        kugel(g, x, 13.02, z, .08, 'stab', mat='BlechDunkel')
    g.kol([(X0, Z1), (X1, Z1), (X1, Z0), (X0, Z0)], .2, 13)
    g.kol([(X0 - .1, a), (38.05, a), (38.05, Z1), (X0 - .1, Z1)], 2.2, 11.4)
    g.kol([(X1, a), (b, a), (b, GZ0), (X1, GZ0)], .2, 11.4)


def eisengitter(g, w, s0, s1, y):
    """schlichtes Terrassengitter aus senkrechten Stäben"""
    n = max(2, int((s1 - s0) / .8))
    S = np.linspace(s0, s1, n + 1)
    P = [w.xz(s, 0) for s in S]
    for h, r in ((.08, .014), (.94, .022)):
        g.tube('PiEisen', [(x, y + h, z) for x, z in P], r, 4, **N0)
    if not lmlib.GROB:
        for s in np.arange(s0 + .13, s1 - .05, .155):
            x, z = w.xz(s, 0)
            g.tube('PiEisen', [(x, y + .08, z), (x, y + .94, z)], .008, 3, **N0)


def galerie(g, seite):
    I, A, xp = KURVEN[seite]
    w, h = Wand(I, True, .8), Wand(A, True, .8)
    lot = lambda W, p: min(np.arange(0, W.L, .05), key=lambda s: math.hypot(W.xz(s, 0)[0] - p[0], W.xz(s, 0)[1] - p[1]))
    sp = min(np.arange(0, w.L, .05), key=lambda s: abs(w.xz(s, 0)[0] - xp))
    sh = lot(h, w.xz(sp, -3.8))
    PB, BEIGE = 3.72, 'PiBeige'
    mitten = {}
    for W, s0, vorn in ((w, sp, True), (h, sh, False)):
        k0 = -int((s0 - 1.3) / PB)
        S = [s0 + PB * k for k in range(k0, 12) if s0 + PB * k < W.L - 1.3]
        if vorn:
            S = [s for s in S if s > 1.2]
        ops = []
        for i, s in enumerate(S):
            if abs(s - s0) < .1:                                 # offener Durchgang
                o = Op(s, 2.0, 2.4, 6.55, 'arch')
                g.fenster(W, o, .30, frame=[(.24, 0), (.24, .06), (.06, .06), (0, .03)], mat=STEIN, glas=None, sill=False, age=.4, ash=0)
                o.flach = False
            else:
                tuer = vorn and i == 2
                o = bogenfenster(g, W, s, 1.40, SAAL - .25 if tuer else SAAL + .30, 7.05, .26, tuer=tuer, bank=not tuer)
                if vorn and tuer:
                    treppchen(g, W, s)
            ops.append(o)
        lochwand(g, W, 0, W.L, 2.2, 8.1, ops, mat=BEIGE, age=.35, ash=0)
        if not lmlib.GROB:                                       # Putzrahmen um jede Achse, über dem Bogen ein Profil
            for s in S:
                m = dict(w=W, plane='v', age=.35, ash=0)
                q = [(s - 1.52, 3.66), (s - 1.52, 7.76), (s, 7.76), (s + 1.52, 7.76), (s + 1.52, 3.66)]
                g.sweep(BEIGE, q, [(.05, 0), (.03, .025), (-.01, .025), (-.04, 0)], **m)
                r = 1.16
                y = 7.05 if abs(s - s0) > .1 else 6.55
                g.sweep(BEIGE, [(s - r * math.cos(a), min(7.70, y + r * math.sin(a))) for a in np.linspace(.35, math.pi - .35, 11)], [(.04, 0), (.02, .03), (-.01, .03), (-.04, 0)], **m)
        L = [(s, 0) for s in np.linspace(0, W.L, int(W.L / 1.1))]
        for a, b in ((0, s0 - 1.24), (s0 + 1.24, W.L)):
            g.rect(W, a, b, 2.2, 3.42, .09, 'PiStein', age=.6, ash=0)
            if not lmlib.GROB:
                g.sweep('PiStein', [(s, 0) for s in np.linspace(a, b, max(2, int((b - a) / .5)))], [(.09, 3.40), (.09, 3.42), (.02, 3.48), (0, 3.48)], w=W, caps=True, age=.6, ash=0)
        g.sweep(STEIN, L, [(0, 8.02), (.04, 8.05), (.06, 8.20), (.17, 8.32), (.20, 8.38), (.20, 8.50), (.06, TERR), (-.4, TERR + .005)], w=W, age=.75, ash=0)
        P = [m for m in [(a + b) / 2 for a, b in zip(S[:-1], S[1:])]]
        enden = [.65] + P + [W.L - .65]
        for m in enden:
            g.pfosten(Wand([W.xz(m - 1, .02), W.xz(m + 1, .02)]) if 1 < m < W.L - 1 else W, 1 if 1 < m < W.L - 1 else m, 1.20, TERR - .02, .96, .46, 0, 'PiSandAlt', age=.45)
        d = Wand([W.xz(s, -.18) for s in np.linspace(0, W.L, 40)], True, .8)
        for a, b in zip(enden[:-1], enden[1:]):
            eisengitter(g, d, (a + .60) * d.L / W.L, (b - .60) * d.L / W.L, TERR)
        mitten[vorn] = s0
    D = [w.xz(s, 0) for s in np.linspace(0, w.L, 30)] + [h.xz(s, 0) for s in np.linspace(0, h.L, 30)]
    g.poly('PiPlatten', [(x, TERR + .004, z) for x, z in D], n=(0, 1, 0), age=.6, ash=1)
    g.boden(D, TERR + .004)
    # Durchgang: Seitenwände und Decke
    vl, vr, hl, hr = w.xz(sp - 1.0, -.25), w.xz(sp + 1.0, -.25), h.xz(sh + 1.0, -.25), h.xz(sh - 1.0, -.25)
    for a, b in ((vl, hl), (hr, vr)):
        q = Wand([a, b])
        g.rect(q, 0, q.L, 2.2, 7.7, 0, PUTZ, age=.5, ash=0)
    g.poly(PUTZ, [(x, 7.62, z) for x, z in (vl, vr, hr, hl)], n=(0, -1, 0), age=.5, ash=0)
    # Hindernisse beiderseits des Durchgangs, darüber die Terrasse
    n = lambda W, a, b: [W.xz(s, 0) for s in np.linspace(a, b, max(2, int((b - a) / 1.6)))]
    g.kol(n(w, 0, sp - 1.0) + n(h, sh + 1.0, h.L), 2.0, TERR - .02)
    g.kol(n(w, sp + 1.0, w.L) + n(h, 0, sh - 1.0), 2.0, TERR - .02)


def treppchen(g, w, s):
    """kleine Freitreppe vor der Galerietür, seitlich ein schlichtes Eisengeländer"""
    n, a = 6, .32
    y0 = SAAL - .27
    h = (y0 - 3.0) / n
    p = Wand([w.xz(s - 3, 0), w.xz(s + 3, 0)])
    m, tief = 3.0 * p.L / 6, 1.1
    d0 = float(np.dot(np.array(w.xz(s, 0)) - np.array(p.xz(m, 0)), np.array(p.xz(m, 1)) - np.array(p.xz(m, 0))))
    b = 1.25
    for i in range(n):
        d1 = d0 + tief + a * i
        y = y0 - h * i
        g.box(p, m - b, m + b, 2.6 if i == n - 1 else y - h - .02, y, d0 - .1, d1, 'PiSandAlt', faces='flrt', age=.5, ash=0)
    Q = [p.xz(m - b, d0), p.xz(m - b, d0 + tief), p.xz(m + b, d0 + tief), p.xz(m + b, d0)]
    g.boden(Q, y0)
    e = d0 + tief + a * n
    K = [(*p.xz(m - b, d0 + tief), y0), (*p.xz(m + b, d0 + tief), y0), (*p.xz(m + b, e), 3.0), (*p.xz(m - b, e), 3.0)]
    K = [(x, y, z) for x, z, y in K]
    g.col += [K[0], K[1], K[2], K[0], K[2], K[3], K[0], K[2], K[1], K[0], K[3], K[2]]
    for q in (-1, 1):
        k = m + q * (b - .08)
        P = [(d0 + .08, y0), (d0 + tief, y0), (e - a, y0 - h * (n - 1))]
        for i, (d, y) in enumerate(P):
            x, z = p.xz(k, d)
            g.tube('BlechDunkel', [(x, y, z), (x, y + .95, z)], .018, 5, **N0)
        for u in (.5, .95):
            g.tube('BlechDunkel', [(p.xz(k, d)[0], y + u, p.xz(k, d)[1]) for d, y in P], .018, 5, **N0)


def bau():
    g = Geo()
    g.raum = MUSEUM
    for seite in (1, -1):
        h = Geo()
        h.raum = MUSEUM
        pavillon(h)
        galerie(h, seite)
        (dazu if seite > 0 else spiegeln)(g, h)
    return entdoppeln(dunkle_spitzen(g))


def strahler():
    return [((q * x, 3.4, 0.2), 240) for q in (-1, 1) for x in (32, 36)] + [((q * x, 3.3, z), 160) for q in (-1, 1) for x, z in ((38.0, 8.5), (45.0, 15.0))]
