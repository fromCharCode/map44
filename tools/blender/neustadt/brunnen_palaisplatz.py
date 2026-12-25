"""Rundbrunnen auf dem Palaisplatz: flaches Granitbecken mit Fontänengruppe vor dem Japanischen Palais.

Belegt: Mitte, Beckenrand (Halbmesser 10,95 m) und Plattenkranz (12,65 m) aus dem Luftbild; Rand als Wulst über glatter Wand, Höhe der Fontänen aus Fotos
von 2007, 2011 und 2022 am Beckenmaß abgegriffen (Mittelstrahl 6,8 m, Kranz 2,4 m, äußere Bögen 1,9 m). Angenommen: 14 Strahlen im Kranz, 18 Bögen.
"""
from brunnenlib import *

X, Y, Z = 623.0, .14, -1084.2
INFO = info('brunnen_palaisplatz.glb', X, Z, Y, 'Rundbrunnen auf dem Palaisplatz. Lage und Durchmesser aus dem Luftbild, Höhen aus Fotos.')
SPIEGEL = .52
ANSICHTEN = ansichten(X, Y, Z)


def rand(g):
    g.lathe(GR, (0, 0), [(12.65, -.40), (12.65, .13), (12.63, .15), (10.70, .15)], 96, **k(.30, 1))
    g.lathe(GR, (0, 0), [(10.78, .10), (10.78, .33), (10.80, .345), (10.86, .355), (10.93, .40), (10.95, .47), (10.93, .55), (10.86, .61), (10.76, .635), (10.55, .635),
                         (10.46, .61), (10.42, .56), (10.42, .10)], 96, **k(.36, 1))


def fontaenen(g):
    m, grob = (17, False) if not lmlib.GROB else (7, True)
    g.poly('Becken', [(x, SPIEGEL, z) for x, z in kreis(10.44, 64 if not grob else 24)], n=(0, 1, 0), **N0)
    # Mittelstrahl: unten geschlossen, oben in Tropfen aufgelöst; der Mantel ist der dünne Regen, der rundum zurückfällt
    g.lathe('Strahl', (0, 0), [(.045, SPIEGEL), (.06, 2.0), (.09, 3.6), (.13, 5.0), (.17, 6.0), (.15, 6.5), (.09, 6.85), (.02, 7.05)], 10 if not grob else 6, **N0)
    mantel(g, [(.06, 6.90), (.22, 6.60), (.33, 5.9), (.40, 4.6), (.44, 2.8), (.46, SPIEGEL)], 16 if not grob else 8, 2.6)
    for i in range(14):
        a = 2 * math.pi * i / 14
        h = 2.40 + .22 * math.sin(i * 2.1)
        T = np.linspace(0, 1, m)
        g.tube('Strahl', [(1.25 * math.sin(a) + .03 * math.sin(5 * t + i), SPIEGEL + (h - SPIEGEL) * t, -1.25 * math.cos(a)) for t in T], list(((.024 if grob else .018) + .085 * T ** 1.2) * np.clip((1.04 - T) / .16, .15, 1)), 6 if not grob else 4, **N0)
    for i in range(18):
        a = 2 * math.pi * (i + .5) / 18
        h, r1 = 1.55 + .12 * math.sin(i * 2.4), 3.30 + .30 * math.sin(i * 1.7)
        T = np.linspace(0, 1, m)
        R = 1.55 + (r1 - 1.55) * T
        g.tube('Strahl', [(r * math.sin(a), SPIEGEL + 4 * h * t * (1 - t), -r * math.cos(a)) for r, t in zip(R, T)], list((.022 if grob else .014) + .095 * T ** 1.2), 6 if not grob else 4, **N0)
    if not grob:                                               # Düsenstock knapp über dem Wasser
        for q, n in ((1.25, 14), (1.55, 18)):
            for x, z in kreis(q, n):
                g.lathe('Eisen', (x, z), [(.045, SPIEGEL - .1), (.045, SPIEGEL + .05), (.03, SPIEGEL + .07)], 6, **N0)


def kollision(g):
    a, i = kreis(10.95, 40), kreis(10.42, 40)
    g.band(a, -.4, a, .635)
    g.band(i, .05, i, .635)
    g.band(a, .635, i, .635)
    s = kreis(12.65, 40)
    g.band(s, -.4, s, .15)
    g.band(s, .15, a, .15)
    g.boden(kreis(10.45, 40), .05)


def strahler():
    return [((x, SPIEGEL - .05, z), 260.0) for x, z in kreis(2.1, 8)]


def bau():
    g = Geo()
    rand(g)
    fontaenen(g)
    kollision(g)
    return g
