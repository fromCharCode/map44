"""Offene Abstellhalle des Betriebshofs Trachenberge, 145 x 63 m, 16 durchgehende Gleise.

Umriss und Gleislage nach der Karte, Höhe nach dem Oberflächenmodell DOM1 (Dachkante rund 6,5 m), Ansicht nach Fotos von 2019 und 2026:
Betonstützen, schmale Blende aus hellem Trapezblech, dunkle Untersicht auf Unterzügen, Oberlichtbänder, begrüntes Dach mit Solarmodulen.
Angenommen: Stützenraster, Zahl und Lage der Oberlichter, Gleisnummern. Ursprung Südwestecke, u entlang der Gleise, v quer.
"""
from hallenlib import *

INFO = {'file': 'halle_abstell.glb', 'teilhoehe': 99.0, 'zelle': 50.0, 'boden': -.3, 'ao_weite': 7.0, 'notes': 'Abstellhalle des Betriebshofs'}
L, B = 145.3, 62.9
YU, YO = 4.95, 6.45
GLEISE = [3.1, 6.8, 10.5, 14.2, 17.8, 21.4, 25.1, 28.7, 34.1, 37.5, 41.3, 44.9, 48.6, 52.3, 55.9, 60.0]
REIHEN = [.55, 16.0, 31.4, 46.8, 62.35]
JOCH = 14.45
BAND = [(20.0, 23.2), (48.9, 52.1), (77.8, 81.0), (106.7, 109.9), (128.0, 131.2)]


def bau():
    g = Geo()
    # Blende rundum, oben leicht nach innen geknickt
    for a, b in (((0, 0), (L, 0)), ((L, 0), (L, B)), ((L, B), (0, B)), ((0, B), (0, 0))):
        w = wand(*a, *b)
        m = np.array([(a[0] + b[0]) / 2 - L / 2, (a[1] + b[1]) / 2 - B / 2])
        n = np.array(w.n[0])
        if n[0] * m[1] - n[1] * m[0] < 0:                               # Ansichtsseite nach außen
            w = wand(*b, *a)
        g.rect(w, 0, w.L, YU, YU + .62, .10, 'BhTrapez', **N0)
        V, N = w.map(np.array([[0, w.L], [0, w.L]], float), np.array([[YU + .62] * 2, [YO] * 2]), np.array([[.10] * 2, [-.12] * 2]), np.broadcast_to(np.array([0, .15, .99]), (2, 2, 3)))
        g.grid('BhTrapez', V, N, np.array([[[0, 0], [w.L, 0]], [[0, .9], [w.L, .9]]]), **N0)
        g.box(w, 0, w.L, YO - .03, YO + .05, -.34, -.08, 'TmBlech', faces='ftb', **N0)
        g.box(w, 0, w.L, YU - .04, YU, -.30, .10, 'TmBlech', faces='fb', **N0)
    U0 = sorted({0.0, L} | {q for b in BAND for q in b})
    for a, b in zip(U0, U0[1:]):
        licht = (a, b) in BAND
        for v0, v1 in ((0, 6), (6, 30), (30, 33), (33, 57), (57, B)) if licht else ((0, B),):
            if licht and v0 in (6, 33):
                vor, g.grp = g.grp, 'glas'
                g.poly('TmOberlicht' if not lmlib.GROB else 'BhGruendach', [(v0, YO + .25, -a), (v1, YO + .25, -a), (v1, YO + .25, -b), (v0, YO + .25, -b)], n=(0, 1, 0), **N0)
                g.grp = vor
                if not lmlib.GROB:
                    for q, n in (((v0, v0), (1, 0, 0)), ((v1, v1), (-1, 0, 0))):
                        g.poly('BhWeiss', [(q[0], 5.9, -a), (q[0], 5.9, -b), (q[0], YO + .25, -b), (q[0], YO + .25, -a)], n=n, **N0)
                        g.poly('TmBlech', [(q[0], YO, -a), (q[0], YO, -b), (q[0], YO + .25, -b), (q[0], YO + .25, -a)], n=tuple(-k for k in n), **N0)
                    for u, n in ((a, (0, 0, -1)), (b, (0, 0, 1))):
                        g.poly('BhWeiss', [(v0, 5.9, -u), (v1, 5.9, -u), (v1, YO + .25, -u), (v0, YO + .25, -u)], n=n, **N0)
                        g.poly('TmBlech', [(v0, YO, -u), (v1, YO, -u), (v1, YO + .25, -u), (v0, YO + .25, -u)], n=tuple(-k for k in n), **N0)
                    for v in np.arange(v0 + 2, v1, 2.0):
                        stab(g, 'TmBlech', (v, YO + .24, -a), (v, YO + .24, -b), .06, .08)
                continue
            flaeche(g, 'BhGruendach', v0, v1, -b, -a, YO - .05, weite=12)
            if not lmlib.GROB:
                flaeche(g, 'BhUnter', v0, v1, -b, -a, 5.9, oben=False, weite=4)
    if lmlib.GROB:
        flaeche(g, 'BhUnter', 0, B, -L, 0, 5.2, oben=False)
    # Solarmodule in Reihen zwischen den Oberlichtern
    for a, b in ((4, 18), (26, 46), (55, 75), (84, 104), (113, 125)):
        for u in np.arange(a, b, 2.9):
            for v0, v1 in ((4, 29), (34, 59)):
                g.poly('BhSolar', [(v0, YO + .10, -u), (v1, YO + .10, -u), (v1, YO + .42, -u - 1.6), (v0, YO + .42, -u - 1.6)], n=(0, .98, .19), **N0)
                if not lmlib.GROB:
                    g.poly('TmBlech', [(v0, YO, -u - 1.62), (v1, YO, -u - 1.62), (v1, YO + .42, -u - 1.62), (v0, YO + .42, -u - 1.62)], n=(0, 0, -1), **N0)
    # Stützen und Unterzüge
    for i in range(11):
        u = .4 + i * JOCH if i < 10 else L - .4
        for v in REIHEN:
            kasten(g, 'BhBeton', u - .24, u + .24, v - .24, v + .24, -.3, 5.2)
            g.kol([P(u - .25, v - .25), P(u + .25, v - .25), P(u + .25, v + .25), P(u - .25, v + .25)], -.3, 5)
            if not lmlib.GROB:
                kasten(g, 'TmGelb', u - .25, u + .25, v - .25, v + .25, -.1, 1.1)
                for s in (.15, .55, .95):
                    kasten(g, 'TmSchwarz', u - .255, u + .255, v - .255, v + .255, s, s + .18)
        if not lmlib.GROB:
            stab(g, 'BhBeton', (.3, 5.28, -u), (B - .3, 5.28, -u), .36, .72)
    if not lmlib.GROB:
        for v in np.arange(2.2, B, 7.7):                                # Nebenträger, Kabelrinnen, Fahrdrahtschienen
            stab(g, 'BhUnter', (v, 5.76, -.3), (v, 5.76, -L + .3), .18, .26)
        for v in (8.6, 23.2, 39.4, 54.1):
            kasten(g, 'TmBlech', 1, L - 1, v - .12, v + .12, 4.80, 4.84)
            for u in np.arange(6, L - 4, 7.2):
                kasten(g, 'TmBlech', u - .30, u + .30, v - .13, v + .13, 4.66, 4.80)
                kasten(g, 'TmRoehre', u - .27, u + .27, v - .10, v + .10, 4.64, 4.66)
        for v in GLEISE:
            stab(g, 'TmSchwarz', (v, 4.72, -.2), (v, 4.72, -L + .2), .03, .04)
            for u, d in ((-.14, -.03), (L + .14, .03)):                  # Schilder für die Gleisnummern an der Blende
                kasten(g, 'BhWeiss', *sorted((u, u + d)), v - .24, v + .24, 5.06, 5.50)
    # Nordseite: geschlossene Wandfelder zwischen den Stützen, halbhoch
    for i in (2, 3, 6, 7):
        u = .4 + i * JOCH
        kasten(g, 'BhBeton', u + .24, u + JOCH - .24, .42, .62, -.3, 3.4)
        g.kol([P(u, .4), P(u + JOCH, .4), P(u + JOCH, .64), P(u, .64)], -.3, 3.4)
    return g


def strahler():
    return [((v, 4.5, -float(u)), 90.0) for v in (8.6, 23.2, 39.4, 54.1) for u in np.arange(8, L, 14.4)]
