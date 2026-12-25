"""Neumarkt 6 und 7 mit dem anschließenden Hotelneubau, Hof und Flachdächer des Quartiers III.

Grundriss LoD2, Achsen und Höhen aus entzerrten Fotos, Dachprofile und Hof aus dem Oberflächenmodell. Die Hofseiten sind schlicht ausgeführt,
von ihnen gibt es keine Fotos.
"""
from barocklib import *
from barocklib import _r

OX, OZ, OY = 800.0, -66.0, 0.0
INFO = {"file": "quartier3_d.glb", "x": OX, "z": OZ, "y": OY, "yaw": 0.0, "teilhoehe": 32.0, "zelle": 26.0, "boden": .1,
        "notes": "Neumarkt 6 und 7, Hotelneubau und Hof: Grundriss LoD2, Achsen und Höhen aus entzerrten Fotos, Hof nach dem Oberflächenmodell."}
ANSICHTEN = {}


def E_(x, z):
    return (x - OX, z - OZ)


def auf_(a, b, s):
    l = math.dist(a, b)
    return (a[0] + (b[0] - a[0]) * s / l, a[1] + (b[1] - a[1]) * s / l)


A3, K1, K2, K3, K4 = E_(810.67, -107.54), E_(800.69, -103.82), E_(793.47, -99.49), E_(784.65, -93.16), E_(768.97, -79.64)
W1, W2, W3 = E_(791.82, -59.43), E_(798.31, -53.73), E_(808.11, -44.16)
WC = auf_(K4, W1, 21.2)
H6, H7, HA = Wand([WC, auf_(K4, W1, 30.4)]), Wand([auf_(K4, W1, 30.4), W2]), Wand([W2, W3])
BO = lambda w: lambda s: float(np.interp(w.xz(s)[1] + OZ, (-70.0, -60.0, -53.7, -44.2), (.37, .20, .16, .09)))
P6 = Profil((-.10, 18.07), (1.2, 21.2), (7.6, 25.5), (9.5, 24.3))
P7 = Profil((-.42, 20.17), (1.1, 22.3), (6.4, 27.5), (13.0, 27.4), (13.05, 24.3))
PA = Profil((-.10, 15.37), (1.2, 19.8), (7.6, 25.7), (9.5, 24.3))


def haus6(g):
    """Neumarkt 6: hellgrauer Neubau mit fünf weiß gefassten Fensterachsen über einem Rippenband"""
    w, L = H6, H6.L
    X = [s - 21.2 for s in (22.40, 24.00, 25.60, 27.20, 28.80)]
    W, b = 'PutzHell', BO(w)
    neubauwand(g, w, L, [(s, .88, y0, y1, 'b' if y0 < 5 else 'f') for s in X for y0, y1 in ((4.45, 7.15), (8.70, 10.70), (12.00, 13.90), (15.10, 17.00))], 4.32, 17.6, W, 'PutzWeiss', 'SprosseHell', .13)
    vor, g.grp = g.grp, 'nah'
    for i in range(5):
        flaeche(g, w, 0, L, 3.62 + i * .14, 3.70 + i * .14, 0, .05, N0, 'ftb', 'BetonHell')
    g.grp = vor
    G = [ladenglas(g, w, s, 1.22, b(s) + (.05 if i in (1, 3) else .32), 3.52, .28, 1, 2) for i, s in enumerate(X)]
    lochwand(g, w, 0, L, -.8, 4.32, G, mat=W, **KW)
    g.sweep('PutzWeiss', [(0, 0), (L, 0)], [(0, 17.50), (.05, 17.52), (.06, 17.84), (.16, 17.88), (.17, 18.05), (0, 18.10)], w=w, caps=True, **KP)
    g.sweep('Zink', [(0, 0), (L, 0)], [(.16, 18.02), (.24, 18.03), (.29, 18.08), (.30, 18.17), (.26, 18.17), (.22, 18.09), (.14, 18.10)], w=w, caps=True, **N0)
    dach(g, w, 0, L, P6, 'BiberBlau')
    for s in X:
        kastengaube(g, w, s, .98, 1.55, 18.60, P6, mat='BlechWeiss', holz='SprosseHell', rand=.13)
    for s in [(p + q) / 2 for p, q in zip(X, X[1:])]:
        kastengaube(g, w, s, .72, .62, 21.35, P6, mat='BlechWeiss', holz='SprosseHell', rand=.10)
    brandwand(g, w, L, P6, mat='Zink', oben='Zink', unten=.6)


def haus7(g):
    """Neumarkt 7: gelb mit Kartuschen an den drei mittleren Achsen, Bogenportal und Fallarmmarkisen"""
    w, L = H7, H7.L
    k = L / 8.75
    X = [s * k for s in (.98, 2.62, 4.32, 5.98, 7.58)]
    og = [(5.62, 7.80), (9.62, 11.70), (13.22, 15.22), (16.95, 18.40)]
    front(g, w, X, og, .92, 4.78, 20.15, 'PutzLand', mitte=(1, 2, 3), fas=.14, ecke=0, feld='PutzCreme', traufhoch=.70, weg=BO(w), schmuck=(
        dict(art=('schweif', 'seg', 'schweif'), orn='ta_kart_muschel', h=1.18, b=.80), dict(art=('seg', 'giebel', 'seg'), orn='ta_kart', h=1.15, b=.80), dict(orn='ta_kart', h=.75, bank=False), dict(orn=None, bank=False)),
          eg=[('b', X[0], 1.28, 3.35), ('b', X[1], 1.28, 3.35), ('b', X[2], 1.28, 3.35), ('r', 6.55 * k, 1.45, 3.62, .62)], eg_mat='PutzLand', eg_holz='RahmenGrau', holz='SprosseHell')
    for s in X[:3]:
        flachmarkise(g, w, s, 1.42, 3.62)
    zugleiste(g, WE, w, 0, L, 0, [(0, 15.98), (.04, 16.00), (.05, 16.14), (.16, 16.20), (.17, 16.30), (0, 16.36)], **KG)
    for a, b in ((0, .24), (L - .24, L)):
        lisene(g, w, a, b, 4.8, 19.4)
    dach(g, w, 0, L, P7)
    for s in X:
        spitzgaube(g, w, s, .10 - P7.t(20.6), 20.6, .76, 1.45, mat=WE, holz='SprosseHell')
    for s in (1.5, 4.1, 6.4):
        spitzgaube(g, w, s, .08 - P7.t(22.75), 22.8, .78, 1.45, mat=WE, holz='SprosseHell')
    for s in (.9, 2.8, 5.3, 7.7):
        kamin(g, w, s, 6.9, 27.2, 29.0)
    for s, u in ((0, 3.2), (L, 5.5)):
        brandwand(g, w, s, P7, unten=u)
    rohr(g, w, .36, .8, 19.4, .10, .055)


def hotel(g):
    """Hotelneubau: fünf breite Achsen, steiles Ziegeldach mit großen Kastengauben"""
    w, L = HA, HA.L
    X = [s - 39.2 for s in (40.75, 43.10, 45.55, 48.05, 50.70)]
    W, b = 'PutzHell', BO(w)
    neubauwand(g, w, L, [(s, 1.52, y0, y1, 'b') for s in X for y0, y1 in ((4.60, 7.10), (8.10, 10.65), (11.70, 14.25))], 4.30, 14.95, W, None, 'RahmenGrau')
    G = [ladenglas(g, w, s, 1.72, b(s) + (.05 if i in (1, 4) else .30), 3.85, .40, 2, 2) for i, s in enumerate(X)]
    lochwand(g, w, 0, L, -.8, 4.30, G, mat=W, **KW)
    for y in (4.30, 7.60, 11.18):
        zugleiste(g, 'BetonHell', w, 0, L, 0, [(0, y - .12), (.05, y - .11), (.06, y + .10), (0, y + .13)], **KP)
    g.sweep('BetonHell', [(0, 0), (L, 0)], [(0, 14.85), (.05, 14.87), (.06, 15.14), (.16, 15.18), (.17, 15.35), (0, 15.40)], w=w, caps=True, **KP)
    g.sweep('Zink', [(0, 0), (L, 0)], [(.16, 15.32), (.24, 15.33), (.29, 15.38), (.30, 15.47), (.26, 15.47), (.22, 15.39), (.14, 15.40)], w=w, caps=True, **N0)
    dach(g, w, 0, L, PA)
    for s in X:
        kastengaube(g, w, s, 1.45, 2.35, 15.90, PA, mat='Zink')
        kastengaube(g, w, s, 1.20, 1.75, 19.95, PA, mat='Zink')
    brandwand(g, w, L, PA, mat='Zink', oben='Zink', unten=1.0)


# Hof: Ring gegen den Uhrzeigersinn über Norden, Osten (Grenze zum Quartier Hoym), Süden, Westen
HOF = [E_(*p) for p in ((805.2, -89.6), (821.5, -89.0), (829.05, -83.92), (821.20, -72.27), (826.6, -69.3), (821.08, -60.21), (817.8, -62.8), (809.5, -72.6), (804.2, -76.8), (797.2, -82.2), (798.0, -85.4))]


def hof(g):
    """Flachdächer hinter den Dachfirsten und der eingeschossig überbaute Hof"""
    V = [Wand(p) for p in ([A3, K1], [K1, K2], [K2, K3], [K3, K4], [K4, W1], [W1, W2], [W2, W3])]
    t = 9.45
    e = lambda a, b: a.xz(schnitt_s(a, b, t), -t)
    s0 = V[1].xz(4.25, -t)
    ring = [s0, e(V[1], V[2]), e(V[2], V[3]), e(V[3], V[4]), e(V[4], V[5]), e(V[5], V[6]), V[6].xz(V[6].L, -t), E_(815.88, -53.05)] + HOF[5:]
    ring = [tuple(float(v) for v in p) for p in ring]
    deck(g, 'Dachbahn', ring, 24.28, age=.4, ash=0)
    # niedrigeres Flachdach hinter dem gelben Haus
    a = V[0].xz(1.0, -15.1)
    R2 = [s0, tuple(float(v) for v in V[1].xz(4.25, 0)), K1, A3, tuple(float(v) for v in V[0].xz(0, -15.4)), HOF[0], HOF[-1]]
    deck(g, 'Dachbahn', [tuple(float(v) for v in p) for p in R2], 15.0, age=.4, ash=0)
    deck(g, 'Dachbahn', [tuple(float(v) for v in p) for p in (s0, V[1].xz(4.25, -13.5), V[0].xz(0, -13.5), V[0].xz(0, -18.3), HOF[0], HOF[-1])], 22.35, age=.4, ash=0)
    H = HOF if flaeche2(HOF) > 0 else HOF[::-1]                    # Wandnormalen zeigen in den Hof
    n = len(H)
    for i in range(n):
        p, q = H[i], H[(i + 1) % n]
        m = ((p[0] + q[0]) / 2 + OX, (p[1] + q[1]) / 2 + OZ)
        ost = m[0] > 821 and m[1] > -86
        y = 14.0 if ost else 22.3 if m[1] < -87 else 24.3
        R = [(5.6, 7.6), (9.0, 11.0)] + ([] if ost else [(12.4, 14.4), (15.8, 17.8), (19.2, 21.0)])
        hofwand(g, [p, q], 4.2, y, R, mat='PutzWeiss', step=2.7, br=1.05)
    deck(g, 'Kies', [tuple(float(v) for v in p) for p in HOF], 4.45, age=.3, ash=0)
    # Oberlicht über der Passage
    c = [E_(*p) for p in ((809.5, -86.8), (819.0, -86.4), (819.4, -78.2), (813.0, -76.8))]
    c = c if flaeche2(c) < 0 else c[::-1]
    g.sweep('RahmenGrau', c, [(0, 4.4), (0, 5.5), (-.12, 5.56)], closed=True, **N0)
    g.poly('GlasGruen', [(x, 5.56, z) for x, z in gehrung(c, -.1)], n=(0, 1, 0), **N0)
    # Aufbauten der Haustechnik
    for x, z, a, h in ((803.5, -72.0, 1.6, 1.6), (798.0, -66.5, 1.2, 1.3), (806.5, -63.0, 1.5, 1.7), (813.0, -56.5, 1.3, 1.3), (792.5, -80.0, 1.3, 1.5)):
        p = E_(x, z)
        schacht(g, Wand([(p[0] - a, p[1] - a * .7), (p[0] + a, p[1] - a * .7)]), 0, 2 * a, 24.25, 24.3 + h, 0, 1.4 * a, 'BlechWeiss', **N0)
    kasten(g, [WC, W1, W2, W3, E_(815.88, -53.05)] + HOF[5:9] + [V[4].xz(21.2, -9.5)], -.8, 23)


def bau():
    g = Geo()
    haus6(g)
    haus7(g)
    hotel(g)
    hof(g)
    return umfaerben(g, 'Biber', 'BiberNeu')


def strahler():
    return []
