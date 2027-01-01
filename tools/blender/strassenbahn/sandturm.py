"""Gelber Sandturm am Gleisvorfeld des Betriebshofs Trachenberge, nach Fotos von 2026. Maße aus dem Vergleich mit dem Bus daneben geschätzt."""
from hallenlib import *

INFO = {'file': 'sandturm.glb', 'teilhoehe': 99.0, 'zelle': 50.0, 'boden': -.2, 'ao_weite': 3.0, 'notes': 'Sandturm'}


def bau():
    g = Geo()
    g.lathe('BhGelb', (0, 0), [(.35, 3.0), (1.35, 4.3), (1.35, 9.6), (1.30, 9.7), (0, 9.95)], 28 if not lmlib.GROB else 10, **N0)
    for a in range(4):
        x, z = 1.15 * math.cos(math.pi * (a + .5) / 2), 1.15 * math.sin(math.pi * (a + .5) / 2)
        klotz(g, 'BhGelb', x - .10, x + .10, -.2, 4.6, z - .10, z + .10)
    klotz(g, 'BhGelb', -1.05, 1.05, 0, 2.3, -.75, .75)
    if not lmlib.GROB:
        for y in (1.0, 2.9):
            for s in (-1, 1):
                stab(g, 'BhGelb', (-.8, y, s * .8), (.8, y + 1.2, s * .8), .08, .08)
        for s in (-.22, .22):
            stange(g, 'TmBlech', [(1.50, .3, s), (1.50, 10.9, s)], .025)
        for y in np.arange(.5, 10.9, .3):
            stange(g, 'TmBlech', [(1.50, y, -.22), (1.50, y, .22)], .014, 5)
        for y in (10.3, 10.9):
            g.tube('TmBlech', [(1.30 * math.cos(t), y, 1.30 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 25)], .02, 5, **N0)
        for t in np.linspace(0, 2 * math.pi, 9)[:-1]:
            stange(g, 'TmBlech', [(1.30 * math.cos(t), 9.65, 1.30 * math.sin(t)), (1.30 * math.cos(t), 10.9, 1.30 * math.sin(t))], .018, 5)
        g.tube('TmBlech', [(0, 3.1, 0), (-.9, 2.7, 0), (-1.7, 2.7, 0), (-1.9, 2.2, 0)], .09, 8, **N0)
    g.kol([(-1.3, -1.3), (1.3, -1.3), (1.3, 1.3), (-1.3, 1.3)], -.2, 9)
    return g


def strahler():
    return []
