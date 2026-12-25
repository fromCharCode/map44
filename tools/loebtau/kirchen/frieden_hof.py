"""Friedenskirche Löbtau, Vorplatz zur Tharandter und Wernerstraße: Freitreppe, Pflanzkübel, Laternen, Schaukasten.

Lagen aus Luftbild und vier Fotos, Höhen aus dem Gelände. Annahme: genaue Stufenzahl (acht) und Zahl der Absperrpfosten.
"""
from umfeld import *

O = Ort(-2116.0, 552.0, 14.5)
INFO = {"file": "frieden_hof.glb", "x": O.x, "z": O.z, "y": O.y, "yaw": 0.0, "teilhoehe": 40.0, "zelle": 60.0, "boden": None, "glied": .10,
        "notes": "Friedenskirche Löbtau: Freitreppe, Pflanzkübel, Laternen und Schaukasten am Vorplatz"}
KUEBEL = [(-2123.2, 564.8), (-2119.4, 562.1), (-2114.9, 559.0), (-2110.0, 555.6), (-2106.0, 552.8)]


def bau():
    g = Geo()
    # Freitreppe in der Achsrichtung der Kirche (16,7°), flache Stufen
    a, b = (-2127.6, 551.3), (-2121.7, 549.55)
    y0, y1 = O.h((-2124.5, 551.0)) + .10, 16.02 - O.y
    stufen(g, O, a, b, 6.0, y0, y1, 8)
    n = np.array([-.287, -.958])
    mauer(g, O, [(-2130.4, 542.6), (-2128.0, 550.9)], .30, .32, 'StufenGranit', None, schritt=1.4)
    r = [tuple(np.array(b) + [.15, -.05]), tuple(np.array(b) + n * 6.6 + [.15, -.05])]
    gelaender(g, O, r, 1.0, (.55, 1.0), 2.2, y=[y0 + .1, y1])
    mauer(g, O, [(-2131.8, 527.0), (-2130.2, 534.6)], .45, .30, 'StufenGranit', None, schritt=2.6)
    for q in KUEBEL:
        kuebel(g, O, q, 1.95, .95, .58, -35)
    for q in ((-2121.3, 563.4), (-2117.1, 560.5), (-2112.5, 557.3), (-2108.0, 554.2)):        # Stahlpfosten zwischen den Kübeln
        x, z = O.p(q)
        g.tube('EisenGrau', [(x, O.h(q) - .2, z), (x, O.h(q) + 1.0, z)], .035, 8, ash=0, age=.4)
        g.lathe('EisenGrau', (x, z), [(.05, O.h(q) + .98), (.05, O.h(q) + 1.04), (0, O.h(q) + 1.08)], 8, ash=0, age=.4)
    laterne(g, O, (-2127.6, 556.4))
    laterne(g, O, (-2104.4, 544.2))
    schaukasten(g, O, (-2107.4, 547.6), 1.05, 1.0, 107, fuss=.95)
    q = (-2119.8, 549.3)                                     # Papierkorb
    x, z = O.p(q)
    g.lathe('EisenDunkel', (x, z), [(.17, O.h(q) + .22), (.20, O.h(q) + .75), (.21, O.h(q) + .78), (.18, O.h(q) + .78), (.16, O.h(q) + .40), (0, O.h(q) + .40)], 12, ash=0, age=.4)
    g.tube('EisenDunkel', [(x, O.h(q) - .2, z), (x, O.h(q) + .3, z)], .03, 6, ash=0, age=.4)
    return g


def umriss():
    g = Geo()
    stufen(g, O, (-2127.6, 551.3), (-2121.7, 549.55), 6.6, O.h((-2124.5, 551.0)), 15.96 - O.y, 2)
    for q in KUEBEL:
        kuebel(g, O, q, 1.95, .95, .58, -35)
    return g
