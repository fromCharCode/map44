"""Werkhalle des Betriebshofs Trachenberge: zwei flache Giebelschiffe, weiß verputzt, verglaste Falttore über den Gleisen.

Umriss und Gleise nach der Karte, Höhe nach dem Oberflächenmodell DOM1 (rund 7,3 m), Westseite nach Fotos von 2026. Die Ostseite und die
Längsseiten zeigt kein Foto, dort schlicht gehalten. Ursprung Südwestecke, u entlang der Gleise, v quer. Nicht begehbar.
"""
from hallenlib import *

INFO = {'file': 'halle_werk.glb', 'teilhoehe': 99.0, 'zelle': 50.0, 'boden': -.3, 'ao_weite': 5.0, 'notes': 'Werkhalle des Betriebshofs'}
SCHIFF = [(0.0, 24.5, 114.9, 12.2), (24.5, 42.8, 126.8, 33.6)]           # v0, v1, Länge, First
TRAUFE, FIRST = 6.45, 7.45
WEST = [[4.3, 9.8, 14.5, 21.4], [30.5, 35.8]]
OST = [[4.3, 14.5, 21.5], []]


def tor(g, w, s, br=4.2, h=4.75):
    o = Oef(w, s - br / 2, s + br / 2, 0, h, r=0)
    o.durchgang = True
    if lmlib.GROB:
        g.rect(w, o.a, o.b, 0, h, -.05, 'BhBlau', **N0)
        return o
    for q, n in ((o.a, 1.0), (o.b, -1.0)):
        V, N = w.map(np.full((2, 2), q), np.array([[0, 0], [h, h]]), np.array([[0, -.3], [0, -.3]]), np.broadcast_to(np.array([n, 0, 0]), (2, 2, 3)))
        g.grid('BhWeiss', V, N, np.zeros((2, 2, 2)), **N0)
    g.box(w, o.a, o.b, h - .02, h, -.3, 0, 'BhWeiss', faces='b', **N0)
    g.rect(w, o.a, o.b, 0, h, -.20, 'TmFensterdunkel', **N0)
    n = 4
    for i in range(n + 1):
        x = o.a + br * i / n
        g.box(w, max(o.a, x - .07), min(o.b, x + .07), 0, h, -.20, -.12, 'BhBlau', faces='flr', **N0)
    for y0, y1 in ((0, .75), (1.62, 1.72), (2.60, 2.70), (3.58, 3.68), (h - .12, h)):
        g.box(w, o.a, o.b, y0, y1, -.20, -.13, 'BhBlau', faces='ftb', **N0)
    for i in range(n):
        x = o.a + br * (i + .5) / n
        g.box(w, x - .02, x + .02, .75, h, -.20, -.15, 'BhBlau', faces='flr', **N0)
    for s in (o.a - .12, o.b + .12):                                       # Anfahrschutz
        x, z = w.xz(s, .25)
        g.lathe('TmGelb', (x, z), [(.09, -.1), (.09, .95), (0, 1.0)], 10, **N0)
    return o


def bau():
    g = Geo()
    for i, (v0, v1, l, f) in enumerate(SCHIFF):
        for w, q, tore in ((wand(0, v0, 0, v1), 1, [v - v0 for v in WEST[i]]), (wand(l, v1, l, v0), -1, [v1 - v for v in OST[i]])):
            ops = [tor(g, w, s) for s in tore]
            zweischalig(g, w, 0, w.L, .45, TRAUFE, ops, 'BhWeiss')
            zweischalig(g, w, 0, w.L, -.3, .45, ops, 'TmSockel')
            u = 0 if q > 0 else l
            g.poly('BhWeiss', [(v0, TRAUFE, -u), (v1, TRAUFE, -u), (v1, TRAUFE + .25, -u), (f, FIRST + .15, -u), (v0, TRAUFE + .25, -u)], n=(0, 0, q), **N0)
            for (a, b), (c, d) in (((v0, TRAUFE + .27), (f, FIRST + .17)), ((f, FIRST + .17), (v1, TRAUFE + .27))):
                stab(g, 'TmBlech', (a, b, -u + q * .04), (c, d, -u + q * .04), .22, .07)
        for a, b in ((v0, f), (v1, f)):
            schraege(g, 'TmPappe', (0, a, TRAUFE), (1, 0), l, (0, b - a, FIRST - TRAUFE), laenge_(b - a, FIRST - TRAUFE), [(u, u + 2.4, 3.0, 5.4) for u in np.arange(8, l - 5, 12.0)], None)
    def seite(w, fen=True):
        ops = []
        if fen:
            for s in np.arange(3.5, w.L - 3, 6.0):
                ops.append(industriefenster(g, w, s, s + 3.6, 2.2, 4.6, 4, 2, tief=.12, mat='BhWeiss', innen=None, glas='TmFensterdunkel', rahmen='BhBlau', fluegel=False))
        zweischalig(g, w, 0, w.L, .45, TRAUFE + .05, ops, 'BhWeiss')
        zweischalig(g, w, 0, w.L, -.3, .45, [], 'TmSockel')
        g.box(w, 0, w.L, TRAUFE - .05, TRAUFE + .09, 0, .12, 'TmBlech', faces='ftb', **N0)
        for s in np.arange(6, w.L, 24.0):
            if not lmlib.GROB:
                x, z = w.xz(s, .09)
                g.lathe('TmBlech', (x, z), [(.05, 0), (.05, TRAUFE)], 8, **N0)
    seite(wand(114.9, 0, 0, 0))
    seite(wand(0, 42.8, 126.8, 42.8))
    seite(wand(126.8, 24.5, 114.9, 24.5), False)
    for i, (v0, v1, l, f) in enumerate(SCHIFF):
        g.kol([P(0, v0), P(l, v0), P(l, v1), P(0, v1)], -.3, TRAUFE)
    return g


def laenge_(a, b):
    return math.hypot(a, b)


def strahler():
    return []
