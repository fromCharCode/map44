"""Kraftwerk Mitte: Klinkermauer an der Könneritzstraße.

Lage aus OpenStreetMap, Höhen, Einfahrt, Stahltür und Schichtmuster aus einem Foto vom 25. Juli 2026, der Abschnitt vor dem Stromwerk mit
Holztor und Pforte aus einem Foto vom März 2008. Angenommen: Dicke der Mauer, heutiger Zustand vor dem Stromwerk.
Bemalung, Schilder und Tafeln fehlen mit Absicht. Das Muster rechnet der Wandshader (art 11), v zählt von der Mauerkrone abwärts.
"""
import kwlib
from kwlib import *

MITTE = (-595.0, -322.0)
INFO = dict(file='mauer.glb', x=MITTE[0], y=0.0, z=MITTE[1], yaw=0, boden=-1.3, ao_weite=2.0, zelle=60.0, teilhoehe=400.0, notes='Kraftwerk Mitte, Klinkermauer an der Könneritzstraße')
SUED, EINFAHRT, NORD, KNICK, ECKE = (-621.71, -268.55), (-601.47, -310.79), (-593.84, -327.11), (-570.85, -368.65), (-565.35, -377.95)
D = .19                                                                    # halbe Mauerdicke
TIEF = 2.75                                                                # Unterkante unter der Krone, reicht in den Boden


def zug(g, a, b, teile, y0, y1):
    """Mauerzug von a nach b (von der Straße gesehen von links nach rechts), die Krone steigt gleichmäßig von y0 auf y1.
    teile: (Art, von, bis) in Metern. Gebaut wird mit waagerechter Krone in Höhe 0 und danach geschert, so laufen die Schichten mit"""
    w = wand(a, b)
    m = Geo()
    for art, s0, s1 in teile:
        s1 = min(s1, w.L)
        if art in ('KMauerA', 'KMauerN'):
            quader(m, w, s0, s1, -TIEF, 0, -D, D, art)
            if not lmlib.GROB:
                m.kol([w.xz(s0, D), w.xz(s1, D), w.xz(s1, -D), w.xz(s0, -D)], -TIEF, 0)
        elif art == 'KTorW':                                               # zweiflügelige Stahltür in der Mauer
            quader(m, w, s0 + .04, s1 - .04, -2.05, -.10, -.03, .03, art)
            if not lmlib.GROB:
                k = (s0 + s1) / 2
                m.box(w, k - .012, k + .012, -2.05, -.10, .03, .036, 'KDunkel', faces='flr', **N0)
                m.kol([w.xz(s0, .05), w.xz(s1, .05), w.xz(s1, -.05), w.xz(s0, -.05)], -TIEF, 0)
        else:                                                              # Brettertor mit Pfosten und Riegeln
            n = max(1, int(round((s1 - s0) / 3.4)))
            for i in range(n):
                u, o = s0 + (s1 - s0) * i / n + .05, s0 + (s1 - s0) * (i + 1) / n - .05
                if lmlib.GROB:
                    quader(m, w, u, o, -1.95, -.18, -.03, .03, 'KDunkel')
                    continue
                k = int((o - u) / .16)
                for j in range(k):
                    a_ = u + (o - u) * j / k
                    quader(m, w, a_, a_ + (o - u) / k - .025, -1.95, -.18, -.01, .02, 'KDunkel')
                for y in (-1.7, -.55):
                    quader(m, w, u, o, y, y + .10, -.06, -.01, 'KDunkel')
            if not lmlib.GROB:
                m.kol([w.xz(s0, .05), w.xz(s1, .05), w.xz(s1, -.05), w.xz(s0, -.05)], -TIEF, 0)
    p, q = np.array(w.xz(0, 0)), np.array(w.xz(w.L, 0))
    t = (q - p) / w.L

    def scheren(V):
        V = np.array(V, float)
        V[..., 1] += y0 + (y1 - y0) * ((V[..., [0, 2]] - p) @ t) / w.L
        return V
    for k, L in m.ch.items():
        g.ch.setdefault(k, []).extend((scheren(V), N, U, C, F) for V, N, U, C, F in L)
    g.col.extend(scheren(V) for V in m.col)


def bau():
    kwlib.ORT[:] = MITTE
    g = Geo()
    L = float(np.hypot(EINFAHRT[0] - SUED[0], EINFAHRT[1] - SUED[1]))
    # südlich der Einfahrt der alte Teil, sein Ende an der Einfahrt ist erneuert
    zug(g, EINFAHRT, SUED, [('KMauerN', .66, 1.5), ('KMauerA', 1.5, 7.3), ('KTorW', 7.3, 8.85), ('KMauerA', 8.85, L)], .86, 1.10)
    zug(g, NORD, EINFAHRT, [('KMauerN', 5.67, 11.56)], .95, .95)
    # vor dem Stromwerk nach dem Foto von 2008: Mauerstück, Holztor über den Knick, Mauerstück, Pforte, langer Zug bis zur Einfahrt
    zug(g, ECKE, KNICK, [('KMauerA', .3, 7.9), ('Tor', 7.9, 99.0)], .60, .60)
    zug(g, KNICK, NORD, [('Tor', 0.0, 3.8), ('KMauerA', 3.8, 8.8), ('Tor', 8.8, 9.7), ('KMauerA', 9.7, 99.0)], .60, .72)
    return g
