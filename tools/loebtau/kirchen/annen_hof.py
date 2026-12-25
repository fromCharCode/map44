"""Neuer Annenfriedhof, Einfriedung und Freiraum: Eingangsmauer mit Schriftzug, Tore, Pfeilermauer im Osten, Vorhof mit Werkstücken des
zerstörten Kuppelbaus, Beete vor den Arkaden, drei Hochkreuze.

Lagen aus dem Luftbild 20 cm, Höhen aus DOM1 und Schattenlängen (Kopfbau als Eichmaß: 1,11 m Schatten je Meter Höhe).
Belegt: Eingangsmauer samt Schriftzug (Foto), Pfeilermauer im Osten zwischen z 965 und 1035, Mauer an der Nordwestecke, Tor an der
Kesselsdorfer Straße, die Kreuze. Westgrenze: Die Ostwände der Nachbarhäuser stehen auf der Grenze, in den Lücken steht eine helle Mauer (Luftbilder
2009 bis 2021), Krone 1,7 m über dem höheren Nachbarhof (DOM1, frei messbar bei z 880, 928, 1030 und 1113 bis 1124), südlich von z 1275 nur
eine niedrige Stützkante.
Annahme: Fortsetzung der Pfeilermauer nach Norden und Süden entlang der Ostgrenze, Westmauer auch unter den Baumkronen, Form der Bruchstücke im
Einzelnen. Weggelassen: Kriegerdenkmale (kein brauchbares Bild).
"""
from umfeld import *

BO = 16.5
O = Ort(-2440.0, 1000.0, BO)
INFO = {"file": "annen_hof.glb", "x": O.x, "z": O.z, "y": BO, "yaw": 0.0, "teilhoehe": 40.0, "zelle": 60.0, "boden": None, "glied": .10,
        "notes": "Neuer Annenfriedhof: Eingangsmauer mit Schriftzug, Tore, Pfeilermauer, Werkstücke im Vorhof, Hochkreuze"}

OSTMAUER = [(-2326.3, 803.1), (-2325.4, 821.2), (-2323.39, 835.09), (-2312.84, 951.76), (-2308.26, 1011.77), (-2304.01, 1064.6), (-2296.5, 1158.2)]
# Westgrenze, Lücken zwischen den Nachbarhäusern: von Hausecke zu Hausecke
WEST = [[(-2614.0, 842.0), (-2613.4, 849.0)], [(-2611.9, 865.0), (-2610.3, 883.0)], [(-2608.7, 899.2), (-2608.2, 906.3)], [(-2606.4, 926.5), (-2605.7, 933.8)],
        [(-2604.2, 950.9), (-2603.7, 959.9)], [(-2602.4, 977.0), (-2601.6, 981.2)], [(-2599.3, 1007.2), (-2598.8, 1011.6)], [(-2597.4, 1028.6), (-2597.1, 1033.4)],
        [(-2594.8, 1059.8), (-2592.0, 1091.2)], [(-2590.4, 1109.3), (-2587.8, 1140.7)], [(-2585.8, 1163.0), (-2585.6, 1167.8)], [(-2583.5, 1190.0), (-2580.5, 1225.8)],
        [(-2578.9, 1244.0), (-2577.3, 1265.0)]]
WESTKANTE = [(-2576.6, 1275.0), (-2573.4, 1311.0)]
NORDWEST = [(-2614.0, 842.0), (-2585.3, 838.0), (-2587.5, 819.5), (-2589.6, 800.6)]


class Hofseite(Ort):
    """Höhe des Nachbarhofs westlich der Grenze; der Mauerfuß reicht bis auf den tieferen Friedhof hinunter"""

    def h(self, q):
        return gelaende(q[0] - 1.6, q[1]) - self.y

    def tief(self, a, b, n=5):
        return min(gelaende(a[0] + (b[0] - a[0]) * i / n + 1.6, a[1] + (b[1] - a[1]) * i / n) for i in range(n + 1)) - self.y


OW = Hofseite(O.x, O.z, BO)


def eingang(g):
    west = [(-2459.8, 806.2), (-2443.7, 804.6)]
    ost = [(-2434.3, 803.7), (-2425.3, 801.9)]
    ost2 = [(-2424.1, 801.7), (-2418.4, 802.9)]
    for P in (west, ost, ost2):
        mauer(g, O, P, 1.95, .46, 'MauerEingang', 'KappeAnnen', ueber=.03, stark=.07, treppen=False)
    # Schriftzug auf der Nordseite, gleich neben dem Tor
    w = Wand([O.p(west[1]), O.p(west[0])])
    if w.n[0][1] > 0:
        w = Wand([O.p(west[0]), O.p(west[1])])
    schrift(g, w, 'ANNENFRIEDHOF', .55, O.h(west[1]) + 1.42, .24, d=.232)
    g.rect(w, .10, .32, O.h(west[1]) + 1.62, O.h(west[1]) + 1.86, .236, 'BlattBlau', **W)      # Hausnummernschild ohne Ziffer
    # Torpfosten und offene Stahlflügel
    for q, r in ((west[1], 78), (ost[0], 98)):
        p = (q[0] + (.18 if r == 78 else -.18), q[1])
        x, z = O.p(p)
        g.tube('EisenGrau', [(x, O.h(p) - .3, z), (x, O.h(p) + 2.05, z)], .055, 8, ash=0, age=.4)
        fluegel(g, O, p, r, 2.3, 1.85, mat='EisenGrau', teil=.13)
    p = (-2425.2, 801.85)
    fluegel(g, O, p, 12, 1.0, 1.75, mat='EisenGrau')
    for q in ((-2440.8, 804.2), (-2438.9, 804.1), (-2437.0, 804.0)):       # drei niedrige Steinpfeiler in der Einfahrt
        pfeiler(g, O, q, .36, .85, mat='QuaderAnnen', kappe=None, dreh=5)


def vorhof(g):
    """Werkstücke des Kuppelbaus im gerahmten Splittfeld"""
    R = np.random.RandomState(1945)
    P = [(-2441.3, 811.3), (-2433.9, 810.7), (-2433.3, 819.3), (-2440.8, 819.9)]
    beet(g, O, P, .09, .14, 'KanteStein', 'SplittHell')
    y = O.h((-2437.4, 815.4)) + .03
    S = [(-2440.2, 812.3, 1.1, .42, .55), (-2438.6, 812.0, .8, .5, .5), (-2436.9, 811.9, 1.2, .36, .6), (-2435.2, 812.2, .7, .45, .55), (-2439.4, 813.8, .9, .38, .7),
         (-2435.4, 813.9, 1.3, .4, .5), (-2440.0, 815.6, .7, .55, .5), (-2434.7, 815.9, .8, .34, .6)]
    for x, z, l, h, b in S:
        quader(g, O.p((x, z)), O.h((x, z)) + .02, (l, h, b), R.uniform(-35, 35) + (90 if R.rand() < .3 else 0), R.uniform(-5, 5), 'SandAnnen', R, F)
    for i, (x, z, l) in enumerate(((-2437.4, 816.9, 2.6), (-2437.2, 818.0, 3.1), (-2437.7, 815.6, 1.7))):      # Säulenschäfte, liegend
        c = np.array(O.p((x, z)))
        a = math.radians(4 + i * 5)
        t = np.array([math.cos(a), math.sin(a)]) * l / 2
        r = .24 - .02 * i
        g.tube('SandAnnen', [(c[0] - t[0], y + r * .94, c[1] - t[1]), (c[0] + t[0], y + r * .94, c[1] + t[1])], r, 16, ash=0, age=.5)
        for e in (-1, 1):
            w = Wand([tuple(c + t * e + np.array([-t[1], t[0]]) / np.linalg.norm(t) * r * e), tuple(c + t * e - np.array([-t[1], t[0]]) / np.linalg.norm(t) * r * e)])
            if np.dot(w.n[0], t * e) < 0:
                w = Wand([tuple(w.p[1]), tuple(w.p[0])])
            g.scheibe(w, w.L / 2, y + r * .94, [(r, 0), (0, 0)], 16, 'SandAnnen', ash=0, age=.35)
    for x, z in ((-2436.2, 813.1), (-2438.9, 814.9)):        # Kapitelle, abgestellt
        c = O.p((x, z))
        g.lathe('SandAnnen', c, [(.22, y), (.23, y + .10), (.30, y + .28), (.36, y + .34)], 14, **W)
        for w in seiten(quadrat(c[0], c[1], .37, .37)):
            g.rect(w, 0, w.L, y + .34, y + .46, 0, 'SandAnnen', **W)
        g.poly('SandAnnen', [(p[0], y + .46, p[1]) for p in quadrat(c[0], c[1], .37, .37)], n=(0, 1, 0), **W)
    # schmale Beete vor den Stufen der Arkaden
    for P in ([(-2418.1, 811.9), (-2416.6, 811.8), (-2416.1, 819.9), (-2417.7, 820.0)], [(-2460.6, 815.7), (-2459.2, 815.6), (-2458.7, 822.0), (-2460.2, 822.1)]):
        beet(g, O, P, .10, .10, 'KanteStein', 'MulchDunkel')


def tore(g):
    # Tor an der Kesselsdorfer Straße: zwei Pfeiler, zwei Flügel mit Sockelblech
    for q in ((-2585.2, 798.3), (-2580.2, 797.8)):
        pfeiler(g, O, q, .55, 2.55, mat='MauerAnnen', dreh=5)
    fluegel(g, O, (-2584.9, 798.27), -5.7, 2.2, 1.9, blech=.55, zier=True)
    fluegel(g, O, (-2580.5, 797.83), 174.3, 2.2, 1.9, blech=.55, zier=True)
    mauer(g, O, [(-2586.2, 799.6), (-2586.2, 794.4)], 1.35, .34, 'MauerAnnen')
    for q, r, b, h in (((-2528.9, 792.2), -6, 1.9, 1.6), ((-2525.4, 791.9), 174, 1.6, 1.6), ((-2573.6, 1305.7), 5, 1.9, 1.5), ((-2601.9, 864.4), 85, 1.6, 1.5), ((-2328.3, 1229.4), 38, 1.1, 1.0)):
        x, z = O.p(q)
        g.tube('EisenDunkel', [(x, O.h(q) - .3, z), (x, O.h(q) + h + .12, z)], .05, 6, ash=0, age=.4)
        fluegel(g, O, q, r, b, h)


def einfriedung(g):
    mauer(g, O, OSTMAUER, 1.72, .26, 'MauerOst', 'KappeHell', schritt=3.55)
    L = 0
    for a, b in teilen(OSTMAUER, 3.55):
        d = math.degrees(math.atan2(-(b[1] - a[1]), b[0] - a[0]))
        pfeiler(g, O, a, .40, 1.84, .40, 'MauerOst', 'KappeHell', dreh=d, spitz=.05, fest=False)
    pfeiler(g, O, OSTMAUER[-1], .40, 1.84, .40, 'MauerOst', 'KappeHell', spitz=.05)
    mauer(g, O, NORDWEST, 1.50, .36, 'MauerAnnen', 'KappeHell', schritt=3.0)
    for P in WEST:
        mauer(g, OW, P, 1.60, .30, 'MauerAnnen', 'KappeHell', schritt=3.0)
    mauer(g, OW, WESTKANTE, .25, .30, 'MauerAnnen', 'KappeHell', schritt=3.0)


def kreuze(g):
    # Feld der Bombenopfer vom 17. April 1945: hohes Holzkreuz, Querbalken 5,7 m
    q = (-2399.6, 1237.6)
    x, z = O.p(q)
    y = O.h(q)
    kreuz_frei(g, x, y, z, 10.0, 5.7, 8.6, .30, .20, 'BalkenKreuz', richt=-5, doppelt=True)
    # Kreuz am nordwestlichen Hauptweg, hell gestrichenes Metall
    q = (-2576.7, 861.4)
    x, z = O.p(q)
    kreuz_frei(g, x, O.h(q), z, 7.2, 3.2, 6.85, .14, .14, 'KappeHell', richt=-3)
    pfeiler(g, O, q, .7, .35, mat='QuaderAnnen', kappe=None)
    # Kreuz im Heckenrund
    q = (-2556.6, 1067.6)
    x, z = O.p(q)
    kreuz_frei(g, x, O.h(q), z, 2.7, 1.6, 1.95, .16, .14, 'BalkenKreuz', richt=-4)


def bau():
    g = Geo()
    eingang(g)
    vorhof(g)
    tore(g)
    einfriedung(g)
    kreuze(g)
    return g


def umriss():
    g = Geo()
    for P, h, d, m in (([(-2459.8, 806.2), (-2443.7, 804.6)], 1.95, .46, 'MauerEingang'), ([(-2434.3, 803.7), (-2418.4, 802.4)], 1.95, .46, 'MauerEingang'), (NORDWEST, 1.6, .36, 'MauerAnnen')):
        mauer(g, O, P, h, d, m, None, schritt=20.0)
    mauer(g, O, OSTMAUER, 1.8, .26, 'MauerOst', None, schritt=24.0)
    for P in WEST:
        if P[1][1] - P[0][1] > 8:
            mauer(g, OW, P, 1.7, .30, 'MauerAnnen', None, schritt=24.0)
    for q, h, a, ha, b, m, r in (((-2399.6, 1237.6), 10.0, 5.7, 8.6, .34, 'BalkenKreuz', -5), ((-2576.7, 861.4), 7.2, 3.2, 6.85, .16, 'KappeHell', -3)):
        x, z = O.p(q)
        kreuz_frei(g, x, O.h(q), z, h, a, ha, b, .3, m, richt=r)
    return g
