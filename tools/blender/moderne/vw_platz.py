"""Vorplatz der Gläsernen Manufaktur: Steindeck über dem Untergeschoss im Wasserbecken, Geländer, Sitzwürfel, Café und drei Brücken.

Gemessen im Luftbild: Kanten des Decks, Würfel, Pflanzkübel, Tische, Schirme, Brückenbreiten und die Teilung der Wand am Wasser.
Nach Fotos geschätzt: Höhen der Brüstungsplatten, Leitbalken der Zufahrt, Stützen der Brücken."""
from vwlib import *
from akademielib import schrift

MITTE = (-108.0, 104.0)
INFO = info('vw_platz.glb', MITTE, ao_weite=2.5, teilhoehe=12.0, notes='Deck, Würfel, Café und Brücken nach dem Luftbild, Untergeschoss nach drei Uferfotos')

X0, X1, Z0, Z1 = -139.7, -60.45, 60.5, 139.7
WX, WZ = X0 + 1.05, Z1 - 1.05              # Wand am Wasser, um den Überstand zurückgesetzt
STIRN = 3.74                               # Unterkante der Steinplatten am Rand
GX, GZ = X0 + .55, Z1 - .55                # Geländerachse
# Brücken: Achse (x, z, y) vom Land zum Platz, Breite, Öffnung im Geländer als Längenmaß der Deckkante
ZUFAHRT = dict(p=[(-171.0, 129.45, 2.86), (-164.0, 128.4, 3.28), (-156.0, 127.1, 3.86), (-148.0, 125.8, 4.34), (-143.0, 125.0, 4.58), (-139.7, 124.45, 4.70)], b=6.0, von=121.4, bis=127.4)
STEG_W = dict(p=[(-170.2, 69.9, 2.92), (-163.0, 72.7, 3.40), (-155.0, 75.7, 3.95), (-147.0, 78.7, 4.42), (-142.6, 80.4, 4.62), (-139.7, 81.85, 4.70)], b=4.0, von=79.7, bis=84.0)
STEG_S = dict(p=[(-89.4, 167.0, 3.32), (-93.0, 161.4, 3.72), (-97.5, 154.3, 4.18), (-102.0, 147.3, 4.52), (-104.6, 143.2, 4.64), (-106.8, 139.7, 4.70)], b=3.2, von=-109.0, bis=-104.9)
WUERFEL_W = [86.1, 89.1, 92.2, 95.2, 98.3, 101.3, 104.2, 110.3, 113.4, 116.5, 119.4, 129.4, 132.6, 135.6]
WUERFEL_S = [-138.2, -135.2, -132.2, -129.1, -125.9, -122.9, -119.8, -116.7, -113.6, -110.6, -101.5, -98.4, -95.3, -92.2]
KUEBEL = [(-136.9, 79.0), (-124.9, 78.2), (-118.9, 78.9), (-105.6, 112.3), (-101.1, 113.9), (-136.3, 134.0), (-127.4, 137.2), (-137.0, 107.2)]
TISCHE = [(-135.7, 71.0), (-135.6, 74.2), (-130.5, 71.1), (-127.8, 66.2), (-130.2, 77.4), (-128.0, 73.9), (-127.4, 70.2), (-123.4, 78.6), (-135.4, 77.6), (-133.0, 66.4), (-130.0, 63.9), (-133.4, 69.0), (-125.6, 71.0), (-130.8, 74.4), (-137.0, 67.6), (-122.6, 74.4)]
SCHIRME = [(-133.0, 72.4), (-128.9, 68.6), (-133.0, 78.6), (-126.0, 76.4)]
POLLER = [(-138.6, 120.4), (-117.5, 115.4), (-111.3, 113.3), (-138.6, 128.5)]


def platte(g):
    lmw = 6.0 if lmlib.GROB else 2.2
    flaeche(g, 'VDeck', X0 + .02, X1, Z0, Z1 - .02, DECK, True, lmw)
    west, sued = Wand([(X0, Z0), (X0, Z1)]), Wand([(X0, Z1), (X1, Z1)])
    for w in (west, sued):
        g.rect(w, 0, w.L, STIRN, DECK, 0, 'VFaszie', **N0)
    # Unterseite des Überstands
    flaeche(g, 'VUnter', X0, WX, Z0, Z1, STIRN, False, 9)
    flaeche(g, 'VUnter', WX, X1, WZ, Z1, STIRN, False, 9)
    # Wand am Wasser: heller Sockel, darüber Glas, Milchglas und geschlossene Tafeln
    ww, ws = Wand([(WX, Z0), (WX, WZ)]), Wand([(WX, WZ), (X1, WZ)])
    for w in (ww, ws):
        g.rect(w, 0, w.L, .25, 1.40, 0, 'VPlinthe', age=.75, ash=0)
        g.rect(w, 0, w.L, 1.40, 1.80, .035, 'VPlinthe', age=.15, ash=0)
        wangen(g, w, 0, w.L, 1.40, 1.80, 0, .035, 'VPlinthe', 'tb', **N0)
    G, M, T = 'glas', 'matt', 'tafel'
    fw = [(0, 25.2, T), (25.2, 33.4, M), (33.4, 43.0, G), (43.0, 55.2, T), (55.2, 57.6, G), (57.6, 60.4, M), (60.4, 69.2, T), (69.2, 74.4, G), (74.4, 76.4, M), (76.4, ww.L, G)]
    fs = [(0, 2.0, M), (2.0, 18.6, G), (18.6, 20.8, M), (20.8, 25.4, G), (25.4, 27.4, M), (27.4, 29.8, G), (29.8, 38.4, T), (38.4, 57.6, G), (57.6, 59.6, M), (59.6, ws.L, G)]
    y0, y1 = 1.80, STIRN
    for w, F in ((ww, fw), (ws, fs)):
        ri = himmel(w)
        for a, b, art in F:
            n = max(1, int(round((b - a) / (2.4 if art != T else 2.0))))
            if lmlib.GROB:
                g.rect(w, a, b, y0, y1, 0, {G: 'VGlasPlatz', M: 'VMatt', T: 'VTafel'}[art], uvo=(-a, -y0), age=0, ash=ri / 4 + .05)
                continue
            if art == T:
                g.rect(w, a, b, y0, y1, -.012, 'MFuge', **N0)      # Grund der offenen Fugen
            for i in range(n):
                s0, s1 = a + (b - a) * i / n, a + (b - a) * (i + 1) / n
                if art == T:
                    g.rect(w, s0 + .008, s1 - .008, y0, y1, 0, 'VTafel', **N0)
                elif art == M:
                    g.rect(w, s0 + .03, s1 - .03, y0 + .03, y1, -.05, 'VMatt', **N0)
                else:
                    g.scheibe_raum(w, s0 + .03, s1 - .03, y0 + .03, y1 - .02, -.05, (i * 5 + int(a)) % 11)
                if art != T:
                    g.box(w, s0 - .03, s0 + .03, y0, y1, -.08, .012, 'VRahmenD', faces='flr', **N0)
            g.rect(w, a, b, y0, y0 + .035, -.02, 'VRahmenD', **N0)


# ---------------------------------------------------------------- Brücken
def _linie(p, schritt):
    """glatte Achse durch die Stützpunkte (Catmull-Rom), dazu Quervektoren"""
    P = np.array([(x, y, z) for x, z, y in p])
    Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    A = []
    for i in range(1, len(Q) - 2):
        n = max(1, int(round(np.linalg.norm(Q[i + 1] - Q[i]) / schritt)))
        for t in np.arange(n) / n:
            a, b, c, d = Q[i - 1:i + 3]
            A.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    A = np.array(A + [P[-1]])
    r = np.gradient(A, axis=0)
    q = np.stack([-r[:, 2], r[:, 0]], 1)
    return A, q / np.linalg.norm(q, axis=1)[:, None]


def bruecke(g, B, balken_=False, abstand=6.5):
    A, q = _linie(B['p'], 4.0 if lmlib.GROB else 1.0)
    h = B['b'] / 2
    lauf = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(A, axis=0), axis=1))])
    pkt = lambda i, u, y: (A[i, 0] + q[i, 0] * u, A[i, 1] + y, A[i, 2] + q[i, 1] * u)
    def bahn(mat, uy0, uy1, n_, teile=1, **k):
        """Streifen längs der Achse zwischen zwei Querlagen (u, y)"""
        P = np.array([[pkt(i, uy0[0] + (uy1[0] - uy0[0]) * t, uy0[1] + (uy1[1] - uy0[1]) * t) for t in np.linspace(0, 1, teile + 1)] for i in range(len(A))])
        N = np.array([[(q[i, 0] * n_[0], n_[1], q[i, 1] * n_[0])] * (teile + 1) for i in range(len(A))])
        br = math.hypot(uy1[0] - uy0[0], uy1[1] - uy0[1])
        U = np.array([[(lauf[i], br * t) for t in np.linspace(0, 1, teile + 1)] for i in range(len(A))])
        g.grid(mat, P, N, U, **{**N0, **k})
    bahn('VBelag', (-h + .35, 0), (h - .35, 0), (0, 1.0), 1 if lmlib.GROB else 4)
    for s in (-1, 1):
        # Randstein mit eigener Oberfläche, Stirn, zurückspringende Unterseite
        bahn('VBeton', (s * (h - .35), .015), (s * h, .015), (0, 1.0))
        bahn('VBeton', (s * h, .015), (s * h, -.36), (s, 0), age=.5)
        bahn('VBeton', (s * h, -.36), (s * (h - .5), -.46), (s * .2, -.98), age=.7)
    bahn('VBeton', (h - .5, -.46), (-h + .5, -.46), (0, -1.0), age=.7)
    # Stützenpaare im Wasser
    L = lauf[-1]
    for k in range(1, int(L / abstand) + 1):
        s = L - k * abstand + .8
        i = int(np.argmin(abs(lauf - s)))
        if A[i, 1] < 3.2:
            continue
        for u in (-h * .55, h * .55):
            p = pkt(i, u, 0)
            stuetze(g, p[0], p[2], .13, .3, A[i, 1] - .45, 'VStahl', 5 if lmlib.GROB else 12)
    # Geländer als Wand entlang der Kante
    for s in (-1, 1):
        K = [pkt(i, s * (h - .18), 0) for i in range(len(A))]
        i0 = int(np.argmin(abs(lauf - (2.6 if balken_ else 1.6))))
        K = K[i0:]
        w = Wand([(p[0], p[2]) for p in K])
        hoehe = lambda x, w=w, K=K: float(np.interp(x, w.c, [p[1] for p in K]))
        stabgelaender(g, w, 0, w.L, 0, 0.0, 1.02, 5, 1.55, 'VGel', hoehe)
        if balken_ and not lmlib.FLACH:                        # Leitbalken aus Aluminium neben der Fahrbahn
            for a, b in ((1.4, w.L * .47), (w.L * .53, w.L - .4)):
                S = rasten(a, b, 1.5)
                wi = Wand([(pkt(i, s * (h - .62), 0)[0], pkt(i, s * (h - .62), 0)[2]) for i in range(i0, len(A))])
                f = wi.L / w.L
                for c, d in zip(S[:-1], S[1:]):
                    (xa, za), (xb, zb) = wi.xz(c * f), wi.xz(d * f)
                    balken(g, (xa, hoehe(c) + .45, za), (xb, hoehe(d) + .45, zb), .24, .10, 'VAlu', oben=True)
                for c in S if not lmlib.GROB else []:
                    x, z = wi.xz(c * f)
                    kasten_(g, x, z, .09, .20, hoehe(c), hoehe(c) + .36, 'VAlu', math.degrees(math.atan2(q[0, 1], q[0, 0])))
    # Physik: Fahrbahn und Brüstungen
    for i in range(len(A) - 1):
        a, b, c, d = pkt(i, -h, 0), pkt(i, h, 0), pkt(i + 1, h, 0), pkt(i + 1, -h, 0)
        g.col.extend([a, b, c, a, c, d])
        if lauf[i] > 1.5:
            for u in (-h + .18, h - .18):
                e, f = pkt(i, u, 0), pkt(i + 1, u, 0)
                e2, f2 = (e[0], e[1] + 1.0, e[2]), (f[0], f[1] + 1.0, f[2])
                g.col.extend([e, f, f2, e, f2, e2])


def kasten_(g, x, z, lx, lz, y0, y1, mat, grad=0.0, kappe=None):
    a = math.radians(grad)
    e, f = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
    P = [np.array([x, z]) + e * u * lx / 2 + f * v * lz / 2 for u, v in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
    for i in range(4):
        w = Wand([P[i], P[(i + 1) % 4]])
        g.rect(w, 0, w.L, y0, y1, 0, mat, **N0)
    g.poly(kappe or mat, [(p[0], y1, p[1]) for p in P], n=(0, 1, 0), **N0)


# ---------------------------------------------------------------- Ausstattung
def gelaender(g):
    for a, b in ((Z0, STEG_W['von']), (STEG_W['bis'], ZUFAHRT['von']), (ZUFAHRT['bis'], GZ)):
        w = Wand([(GX, a), (GX, b)])
        stabgelaender(g, w, 0, w.L, DECK)
    for a, b in ((GX, STEG_S['von']), (STEG_S['bis'], X1)):
        w = Wand([(a, GZ), (b, GZ)])
        stabgelaender(g, w, 0, w.L, DECK)
    for (xa, za), (xb, zb) in (((GX, Z0), (GX, STEG_W['von'])), ((GX, STEG_W['bis']), (GX, ZUFAHRT['von'])), ((GX, ZUFAHRT['bis']), (GX, GZ)), ((GX, GZ), (STEG_S['von'], GZ)), ((STEG_S['bis'], GZ), (X1, GZ))):
        q = [(xa, DECK - .2, za), (xb, DECK - .2, zb), (xb, DECK + 1.05, zb), (xa, DECK + 1.05, za)]
        g.col.extend([q[0], q[1], q[2], q[0], q[2], q[3]])


def wuerfel(g, x, z):
    """dunkler Sitzwürfel mit Schattenfuge am Boden"""
    if not lmlib.GROB:
        kasten_(g, x, z, .82, .82, DECK, DECK + .07, 'VUnter')
    kasten_(g, x, z, .98, .98, DECK + (.0 if lmlib.GROB else .07), DECK + .47, 'VWuerfel')
    r = .49
    g.kol([(x - r, z - r), (x + r, z - r), (x + r, z + r), (x - r, z + r)][::-1], DECK - .1, DECK + .47)


def kuebel(g, x, z, k):
    """Kegelförmige Eibe im sich nach unten verjüngenden Kübel"""
    y = DECK
    a, b = .17, .25
    for i in range(4):
        q = [(-1, 1), (1, 1), (1, -1), (-1, -1)]
        (u0, v0), (u1, v1) = q[i], q[(i + 1) % 4]
        n = np.array([(v0 + v1) / 2 * 0 + (u0 + u1) / 2, -.1, (v0 + v1) / 2])
        g.poly('VKuebel', [(x + u0 * a, y, z + v0 * a), (x + u1 * a, y, z + v1 * a), (x + u1 * b, y + .78, z + v1 * b), (x + u0 * b, y + .78, z + v0 * b)], n=tuple(n / np.linalg.norm(n)), **N0)
    g.poly('VKuebel', [(x + u * b, y + .74, z + v * b) for u, v in ((-1, 1), (1, 1), (1, -1), (-1, -1))], n=(0, 1, 0), **N0)
    r = random.Random(k)
    if lmlib.GROB:
        g.lathe('VBaum', (x, z), [(.26, y + .74), (.27, y + 1.1), (.13, y + 1.6), (.01, y + 1.9)], 7, **N0)
        return
    # dichte Krone aus versetzten Blattbüscheln über einem dunklen Kern
    g.lathe('VBaum', (x, z), [(.20, y + .74), (.225, y + 1.0), (.17, y + 1.35), (.09, y + 1.65), (.01, y + 1.82)], 10, age=.9, ash=0)
    for i in range(230):
        t = r.random() ** .8
        yy = y + .78 + 1.08 * t
        ra = np.interp(t, [0, .25, .6, .85, 1.0], [.22, .27, .19, .10, .02])
        w = r.uniform(0, 2 * math.pi)
        n = np.array([math.cos(w), .45, math.sin(w)])
        n /= np.linalg.norm(n)
        c = np.array([x + ra * math.cos(w), yy, z + ra * math.sin(w)])
        e = np.array([-math.sin(w), r.uniform(-.3, .3), math.cos(w)])
        f = np.cross(n, e) * r.choice((-1, 1)) + n * r.uniform(-.2, .5)
        m = r.uniform(.035, .06)
        g.add('VBaum', [c - e * m, c + e * m, c + f * m * 2.1], np.tile(n, (3, 1)), [(0, 0), (1, 0), (.5, 1)], [(0, 1, 2)], age=r.uniform(0, .6), ash=r.random())


def tisch(g, x, z, k):
    r = random.Random(100 + k)
    a = math.radians(r.uniform(-8, 8) + (45 if k % 3 == 1 else 0))
    c, s = math.cos(a), math.sin(a)
    y = DECK
    kasten_(g, x, z, .82, .82, y + .71, y + .745, 'VMoebel', math.degrees(a))
    if lmlib.GROB:
        for u, v in ((.8, 0), (-.8, 0), (0, .8), (0, -.8)):
            kasten_(g, x + u * c - v * s, z + u * s + v * c, .48, .48, y + .40, y + .46, 'VMoebel', math.degrees(a))
        return
    stange(g, (x, y + .02, z), (x, y + .71, z), .03, 'VStahl', 8)
    kasten_(g, x, z, .46, .46, y, y + .025, 'VStahl', math.degrees(a))
    for i in range(4):
        w = a + i * math.pi / 2 + r.uniform(-.25, .25)
        d = r.uniform(.72, .92)
        freischwinger(g, x + d * math.cos(w), z + d * math.sin(w), y, w, r.random() < .3)


def freischwinger(g, x, z, y, w, kissen=False):
    """Stuhl aus gebogenem Rohr mit Sitz und Lehne aus Holzlatten, manche mit weißem Kissen"""
    e, f = np.array([math.cos(w), math.sin(w)]), np.array([-math.sin(w), math.cos(w)])
    o = lambda u, v, h: (x + e[0] * u + f[0] * v, y + h, z + e[1] * u + f[1] * v)
    for v in (-.25, .25):
        g.tube('VStahl', [o(.24, v, .86), o(.21, v, .47), o(-.20, v, .44), o(-.24, v, .40), o(-.24, v, .03), o(-.20, v, .013), o(.26, v, .013)], .012, 5, **N0)
        g.tube('VStahl', [o(.23, v, .67), o(-.16, v, .66), o(-.22, v, .60), o(-.235, v, .42)], .011, 4, **N0)
    stange(g, o(.26, -.25, .013), o(.26, .25, .013), .012, 'VStahl', 4)
    def latte(u0, h0, u1, h1, n):
        P = [o(u0, -.245, h0), o(u0, .245, h0), o(u1, .245, h1), o(u1, -.245, h1)]
        g.poly('VMoebel', P, n=n, **N0)
        g.poly('VMoebel', P[::-1], n=tuple(-np.array(n)), **N0)
    for i in range(4):
        latte(-.21 + .105 * i, .455, -.12 + .105 * i, .46, (0, 1.0, 0))
        latte(.215, .55 + .082 * i, .222, .615 + .082 * i, (-e[0], .05, -e[1]))
    if kissen:
        kasten_(g, x, z, .38, .40, y + .46, y + .495, 'VSchirm', math.degrees(w))


def schirm(g, x, z):
    """geschlossener Sonnenschirm: Mast, gefaltetes Tuch, Stahlfuß"""
    y = DECK
    kasten_(g, x, z, .8, .8, y, y + .09, 'VStahl')
    if lmlib.GROB:
        g.lathe('VSchirm', (x, z), [(.05, y + .1), (.14, y + 1.0), (.10, y + 2.3), (.02, y + 2.9)], 6, **N0)
        return
    stange(g, (x, y + .09, z), (x, y + 2.95, z), .028, 'VStahl', 8)
    n = 16
    H = [(1.02, .15), (1.35, .165), (1.75, .135), (2.2, .10), (2.65, .06), (2.88, .03)]
    P, N, U = np.zeros((n + 1, len(H), 3)), np.zeros((n + 1, len(H), 3)), np.zeros((n + 1, len(H), 2))
    for i in range(n + 1):
        t = 2 * math.pi * i / n
        for j, (h, r) in enumerate(H):
            q = r * (1.0 if i % 2 else .62)
            P[i, j] = (x + q * math.cos(t), y + h, z + q * math.sin(t))
            N[i, j] = (math.cos(t), .1, math.sin(t))
            U[i, j] = (i / 4, h)
    g.grid('VSchirm', P, N, U, **N0)


def poller(g, x, z):
    kasten_(g, x, z, .16, .16, DECK, DECK + .95, 'VLichtsaeule')


def bau():
    g = Geo()
    platte(g)
    bruecke(g, ZUFAHRT, True)
    bruecke(g, STEG_W)
    bruecke(g, STEG_S)
    gelaender(g)
    for z in WUERFEL_W:
        wuerfel(g, X0 + 2.35, z + .25)
    for x in WUERFEL_S:
        wuerfel(g, x, Z1 - 2.35)
    if not lmlib.FLACH:
        for k, (x, z) in enumerate(KUEBEL):
            kuebel(g, x, z, k)
        for k, (x, z) in enumerate(TISCHE):
            tisch(g, x, z, k)
        for x, z in SCHIRME:
            schirm(g, x, z)
        for x, z in POLLER:
            poller(g, x, z)
        # Stele mit Hausname an der Zufahrt
        kasten_(g, -168.6, 125.2, .16, .95, 2.7, 4.75, 'VKuebel', 8)
    # Physik des Decks und der Wand am Wasser
    g.boden([(X0, Z0), (X0, Z1), (X1, Z1), (X1, Z0)], DECK)
    for a, b in (((X0, Z0), (X0, Z1)), ((X0, Z1), (X1, Z1)), ((X1, Z1), (X1, 129.9))):
        q = [(a[0], .2, a[1]), (b[0], .2, b[1]), (b[0], DECK, b[1]), (a[0], DECK, a[1])]
        g.col.extend([q[0], q[1], q[2], q[0], q[2], q[3]])
    for x, z in SCHIRME:
        g.kol([(x - .15, z - .15), (x + .15, z - .15), (x + .15, z + .15), (x - .15, z + .15)][::-1], DECK - .1, DECK + 2.6)
    return an_ort(g, MITTE)


def strahler():
    """Lichtsäulen, flache Strahler an den Würfeln, Streulicht der Büros auf dem Überstand"""
    L = [((x, DECK + .7, z), 60.0) for x, z in POLLER]
    for x, z in SCHIRME + [(-130.4, 65.0)]:
        L.append(((x + .5, DECK + 2.4, z), 30.0))
    for B in (ZUFAHRT, STEG_W, STEG_S):
        for x, z, y in B['p'][1:-1:2]:
            L.append(((x, y + .4, z), 25.0))
    return lampen_ort(L, MITTE)
