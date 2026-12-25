"""Neue Synagoge, Baukörper: 42 gegeneinander gedrehte Schichten aus Formsteinen, Portal mit Davidstern, vier Fenster im Westen.

Grundlagen und Maße in synlib.py. Nach Fotos: Portal 2,46 x 5,40 m mittig in der Südseite, Tür in Steinfarbe daneben, Fenster in der
zweiten Schicht über dem Hof, Lüftung und Tür im Norden. Oberkante, Dachfläche und gewölbtes Oberlicht nach Laserdaten und Luftbild des
Landes (Brüstung 22,7 bis 22,8, Dach 21,1, Scheitel des Oberlichts 22,8). Angenommen: Windfang hinter dem Glas, Bauart des Oberlichts.
"""
from synlib import *

INFO = dict(file='synagoge.glb', **L_SYN.info, ao_weite=3.0, teilhoehe=9.0, notes='Drehung der Schichten nach Stadtmodell und Fotos, Höhen nach Laserdaten, Windfang angenommen')

DACH = 19.35
OBERLICHT = (-1.95, 6.65, .10, 3.65, 1.68)     # von, bis (Ost), Mitte (Süd), halbe Breite, Stich
PORTAL = (19, 23, 0, 8)                    # halbe Steine von, bis, Schicht von, bis
FEHL = {                                   # Öffnungen je Seite: (von, bis, unterste, oberste Schicht, Art)
    SUED: [(*PORTAL, 'portal'), (38, 40, 0, 3, 'tuer')],
    WEST: [(a, a + 2, 1, 1, 'fenster') for a in (9, 15, 21, 27)],
    NORD: [(34, 36, -2, -2, 'luft'), (30, 32, -5, -2, 'tuer')],
    OST: [],
}


def dunkel(seite):
    """Zuschlag zum Alter: Nordseite unten feucht und grün, überall Spritzwasser am Boden"""
    def f(s, j):
        if seite == NORD:
            return .34 * max(0, min(1, (1 - j) / 5))
        if seite == WEST:
            return .10 * max(0, min(1, (1 - j) / 5))
        return .05 if j <= 0 else 0
    return f


def koerper(g):
    for j in range(UNTEN, OBEN + 1):
        W = waende(j)
        for i, w in enumerate(W):
            n = NS if i % 2 == 0 else NW_
            ops = [(a, b) for a, b, u, o, _ in FEHL[i] if u <= j <= o]
            # an den Ecken wechseln ganzer und halber Stein ab: Süd- und Nordseite beginnen oben mit ganzem Stein
            schicht(g, w, j, n, (j % 2 == 0) == (i % 2 == 0), ops, saat=i, dunkel=dunkel(i))
            for a, b, u, o, art in FEHL[i]:
                if u <= j <= o and art == 'tuer':
                    # die Tür folgt der Drehung: je Schicht eine eigene Platte
                    d = -.012
                    g.rect(w, a * HALB + .006, b * HALB - .006, j * H + .003, (j + 1) * H - .003, d, 'STuer', **N0)
                    g.rect(w, a * HALB, b * HALB, j * H, (j + 1) * H, d - .012, 'MFuge', **N0)
                elif u <= j <= o and art == 'luft':
                    g.rect(w, a * HALB, b * HALB, j * H, (j + 1) * H, -.16, 'MFuge', **N0)
                    if not lmlib.GROB:
                        leibung(g, w, a * HALB, b * HALB, j * H, (j + 1) * H, -.16, 0, 'SBlock', 'lrtb', age=.6, ash=0)
                        for q in range(5):
                            y = j * H + .055 + q * .118
                            g.sweep('SLamelle', [(a * HALB + .01, -.09), (b * HALB - .01, -.09)], [(-.045, y + .062), (.055, y - .008), (.055, y), (-.045, y + .070)], w=w, smooth=False, **N0)
                elif u <= j <= o and art == 'fenster':
                    fenster_klein(g, w, a, j, 2)
        # Ober- und Untersicht der Schichten: Jede kragt an vier Kantenhälften wenige Zentimeter über die nächste
        for i, w in enumerate(W):
            for y, t, a in ((j * H + .002, 'b', .55), ((j + 1) * H - .002, 't', .75)):
                offen = i == SUED and PORTAL[2] <= (j - (t == 'b')) and (j + (t == 't')) <= PORTAL[3]     # nicht quer durch das Portal
                for s0, s1 in (((0, PORTAL[0] * HALB), (PORTAL[1] * HALB, w.L)) if offen else ((0, w.L),)):
                    m = 1 if lmlib.FLACH else max(1, int((s1 - s0) / (13 if lmlib.GROB else 2.5)))
                    S, D = np.meshgrid(np.linspace(s0, s1, m + 1), [-.13, -.004], indexing='ij')
                    N = np.zeros(S.shape + (3,))
                    N[..., 1] = 1 if t == 't' else -1
                    V, N = w.map(S, np.full(S.shape, y), D, N)
                    g.grid('SBlock', V, N, np.stack([S, D], -1), age=a, ash=0)


def dach(g):
    E = ecken(OBEN)
    top = (OBEN + 1) * H
    b = .42

    def innen(t):
        return [(x * (1 - 2 * t / LX), z * (1 - 2 * t / LZ)) for x, z in E]
    # Abdeckblech auf der Brüstung, innen Dachbahn bis unter das Blech
    R = E
    g.sweep('SBlech', R, [(0, top - .035), (.018, top - .035), (.018, top + .012), (-b - .02, top + .045), (-b - .02, top - .04)], closed=True, smooth=False, **N0)
    I = innen(b)
    for p, q in zip(I, I[1:] + I[:1]):
        g.rect(Wand([q, p]), 0, math.hypot(q[0] - p[0], q[1] - p[1]), DACH, top, 0, 'MBitumen', age=.4, ash=0)
    patch(g, 'SKies', I[0], I[1], I[2], I[3], DACH, 8, 8, rand=.02, age=.4, ash=0)
    # Oberlicht über dem Betsaal: flache Glastonne, Scheitel in Ost-West-Richtung, Sprossen alle 61 cm
    x0, x1, zm, r, st = OBERLICHT
    y0 = DACH + .16
    n = 4 if lmlib.FLACH else 8 if lmlib.GROB else 16
    P = [(zm + r * t, y0 + (st - .16) * (1 - t * t)) for t in np.linspace(1, -1, n + 1)]       # von Süden über den Scheitel nach Norden
    quader(g, 'SBlech', x0 - .12, x1 + .12, zm - r - .12, zm + r + .12, DACH, y0, weite=9.0)
    Z, Y = (np.array(q) for q in zip(*P))
    X, Zz = np.meshgrid([x0, x1], Z, indexing='ij')
    Yy = np.broadcast_to(Y, X.shape)
    Nn = np.stack([np.zeros_like(X), np.ones_like(X), np.broadcast_to(2 * (st - .16) * (Z - zm) / r ** 2, X.shape)], -1)
    Nn /= np.linalg.norm(Nn, axis=-1, keepdims=True)
    g.grid('SOberlicht', np.stack([X, Yy, Zz], -1), Nn, np.stack([X, Zz], -1), **N0)
    for s, x in ((-1, x0), (1, x1)):
        g.poly('SBlech', [(x, y, z) for z, y in P], n=(s, 0, 0), **N0)
    if lmlib.GROB:
        return
    m = 14
    for i in range(m + 1):
        x = x0 + (x1 - x0) * i / m
        b_ = .05 if i in (0, m) else .022
        for (za, ya), (zb, yb) in zip(P[:-1], P[1:]):
            k = .035
            g.poly('SBlech', [(x - b_, ya + k, za), (x + b_, ya + k, za), (x + b_, yb + k, zb), (x - b_, yb + k, zb)], n=(0, za - zb, yb - ya), **N0)
            for s in (-1, 1):
                g.poly('SBlech', [(x + s * b_, ya, za), (x + s * b_, ya + k, za), (x + s * b_, yb + k, zb), (x + s * b_, yb, zb)], n=(s, 0, 0), **N0)
    for px, pz in ((-9.0, -6.9), (9.1, -6.7), (-8.9, 5.6), (9.3, 6.0)):       # weiße Lüfterhauben, im Luftbild als helle Punkte
        g.lathe('SLuefter', (px, pz), [(.30, DACH), (.30, DACH + .20), (.52, DACH + .22), (.50, DACH + .34), (.0, DACH + .42)], 20, **N0)


def portal(g):
    """tiefe Leibung, dunkler Rahmen, unten zwei Glasflügel, darüber eine Scheibe mit dem Stern der alten Synagoge"""
    w = waende(4)[0]
    a, b, y0, y1 = PORTAL[0] * HALB, PORTAL[1] * HALB, 0.0, (PORTAL[3] + 1) * H
    m, T = (a + b) / 2, -.55
    if lmlib.GROB:
        g.rect(w, a, b, y0, y1, -.05 if lmlib.FLACH else T, 'MGlasDunkel', **N0)
        if not lmlib.FLACH:
            leibung(g, w, a, b, y0, y1, T, -.02, 'SBlock', 'lrtb', age=.45, ash=0)
        return
    for j in range(PORTAL[2], PORTAL[3] + 1):               # Leibung schichtweise, damit sie der Drehung folgt
        wj = waende(j)[0]
        leibung(g, wj, a, b, j * H + .002, (j + 1) * H - .002, T - .05, -.001, 'SBlock', 'lr', age=.36 + .06 * (j % 2), ash=0)
    leibung(g, waende(PORTAL[3] + 1)[0], a, b, y0, y1, T - .05, -.001, 'SBlock', 't', age=.5, ash=0)
    g.box(w, a, b, -.10, .015, T - .1, .05, 'SBlock', faces='ft', age=.45, ash=0)
    r, tr = .075, 2.62
    for p, q, u, v, f in ((a, a + r, y0, y1, 'fr'), (b - r, b, y0, y1, 'fl'), (a + r, b - r, y1 - r, y1, 'fb'), (a + r, b - r, tr, tr + r, 'ftb')):
        g.box(w, p, q, u, v, T - .10, T + .05, 'SPortal', faces=f, **N0)
    g.scheibe_klar(w, a + r, b - r, tr + r, y1 - r, T - .02, SUED)
    for p, q, griff in ((a + r + .004, m - .003, -1), (m + .003, b - r - .004, 1)):
        e = .055
        for c, d, u, v, f in ((p, p + e, .02, tr - .006, 'flr'), (q - e, q, .02, tr - .006, 'flr'), (p + e, q - e, .02, .12, 'ftb'), (p + e, q - e, tr - .06, tr - .006, 'ftb')):
            g.box(w, c, d, u, v, T - .06, T + .012, 'SPortal', faces=f, **N0)
        g.scheibe_klar(w, p + e, q - e, .12, tr - .06, T - .02, SUED)
        s = (q - .10) if griff < 0 else (p + .10)
        x, z = w.xz(s, T + .075)
        g.tube('MStahl', [(x, .85, z), (x, 1.75, z)], .014, 8, **N0)
        for y in (.95, 1.65):
            u_ = w.xz(s, T + .01)
            g.tube('MStahl', [(u_[0], y, u_[1]), (x, y, z)], .009, 6, **N0)
    stern(g, w, m, 3.95, .52, T + .045)
    # Windfang: Holz an Wänden und Decke, innere Tür zum Betsaal
    x0, z0 = w.xz(m, T - .10)
    ax, n = w.t[0], w.n[0]
    br, ti, ho = 3.4, 3.2, 5.7

    def p(u, t):
        return (x0 + ax[0] * u - n[0] * t, z0 + ax[1] * u - n[1] * t)
    A, B, C, D = p(-br / 2, 0), p(br / 2, 0), p(br / 2, ti), p(-br / 2, ti)
    for u, v in ((C, B), (D, C), (A, D)):
        g.rect(Wand([v, u]), 0, math.hypot(u[0] - v[0], u[1] - v[1]), 0, ho, 0, 'IHolz', dy=1.4, **N0)
    patch(g, 'IStein', A, B, C, D, .012, 4, 4, **N0)
    patch(g, 'IDecke', A, B, C, D, ho, 3, 3, oben=False, **N0)
    wi = Wand([D, C])
    for q in (-1, 1):
        g.box(wi, br / 2 + min(0, q * 1.06), br / 2 + max(0, q * 1.06), .02, 4.6, 0, .05, 'SHolztuer', faces='flrt', **N0)
        g.box(wi, br / 2 + q * .12 - .02, br / 2 + q * .12 + .02, .95, 1.45, .05, .11, 'MMessing', faces='flrtb', **N0)
    for u in (-.9, .9):
        x, z = p(u, 1.5)
        rundstuetze(g, x, z, .11, ho - .30, ho - .01, 'ILicht', 12)


def bau():
    g = Geo()
    koerper(g)
    dach(g)
    portal(g)
    if not lmlib.GROB:
        g.grp = 'nah'
        inschrift(g, waende(9)[0], LX / 2, 9 * H + .17, .21, 4.4, .014)
        g.grp = 'main'
    for j0, j1 in ((UNTEN, -1), (0, 7), (8, 16), (17, 25), (26, OBEN)):
        g.kol(ecken((j0 + j1) // 2), j0 * H, (j1 + 1) * H)
    return g


def strahler():
    w = waende(4)[0]
    L = []
    for u in (-.9, .9):
        x, z = w.xz(LX / 2 + u, -2.15)
        L.append(((x, 5.2, z), 260.0))
    x, z = w.xz(LX / 2, -.30)                               # Leuchte in der Leibung des Portals
    L.append(((x, 5.25, z), 160.0))
    # Flutlichtmast am Hasenberg (synagoge_hof.py) vor der Westseite
    x, z = L_SYN.ort(1146.4, -234.1)
    for u in (-.5, .5):
        L.append(((x, 7.6, z + u), 1500.0))
    return L
