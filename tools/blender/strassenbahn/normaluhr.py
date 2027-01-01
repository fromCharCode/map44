"""Normaluhr mit Werbekasten am Trachenberger Platz, nach Fotos. Maße aus dem Vergleich mit dem Lichtmast daneben geschätzt, Zeiger setzt das Spiel."""
from hallenlib import *

INFO = {'file': 'normaluhr.glb', 'teilhoehe': 99.0, 'zelle': 50.0, 'boden': -.2, 'ao_weite': 1.5, 'notes': 'Normaluhr'}


def bau():
    g = Geo()
    g.lathe('BhBlau', (0, 0), [(.16, -.2), (.16, .04), (.075, .08), (.075, 2.35)], 14 if not lmlib.GROB else 6, **N0)
    klotz(g, 'BhBlau', -.62, .62, 2.35, 3.45, -.16, .16)                    # Werbekasten, ohne Aufschrift
    klotz(g, 'BhBlau', -.06, .06, 3.45, 3.62, -.06, .06)
    klotz(g, 'BhBlau', -.52, .52, 3.60, 4.64, -.13, .13)
    for s in (1, -1):
        klotz(g, 'TwWeiss', -.53, .53, 2.44, 3.36, *sorted((s * .16, s * .168)))
        klotz(g, 'TmUhr', -.46, .46, 3.66, 4.58, *sorted((s * .13, s * .138)))
        if lmlib.GROB:
            continue
        for i in range(12):                                                # Stundenstriche
            a = i * math.pi / 6
            l = .10 if i % 3 == 0 else .07
            p = lambda r: (math.sin(a) * r, 4.12 + math.cos(a) * r, s * .140)
            stab(g, 'TmSchwarz', p(.42), p(.42 - l), .006, .028 if i % 3 == 0 else .016)
    g.kol([(-.12, -.12), (.12, -.12), (.12, .12), (-.12, .12)], -.2, 2.4)
    return g


def strahler():
    return []
