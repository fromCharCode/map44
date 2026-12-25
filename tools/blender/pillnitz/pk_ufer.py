"""Zwei schmale Steintreppen in der Elbböschung westlich der Freitreppe: gerade Läufe vom Elbweg ans Wasser mit Absatz und flachen Randsteinen.
Rahmen wie das Wasserpalais, um (-52,3 / 13) versetzt. Lage aus Karte (östliche Treppe) und Luftbild des GeoSN, Profil aus dem DOM1
(Abweichung bis 0,25 m), Breite aus dem Luftbild (2,8 und 1,3 m mit Randsteinen), Stufenzahl der östlichen am Elbfoto gezählt.
Angenommen: Bauart und Stufenzahl der westlichen Treppe (kein Foto), Breite der Randsteine"""
from pillib import *

X0, Z0 = -52.3, 13.0                                             # Ursprung im Rahmen des Wasserpalais
INFO = info('pk_ufer.glb', 'Zwei Steintreppen in der Elbböschung westlich der Freitreppe Pillnitz', x=9626.82, z=4817.59, yaw=-41.6834, boden=-3.0, flut=.3)


def lauf(g, xm, breite, rand, zo, zu, k1, y1, k2):
    """k1, k2 = (z der ersten Kante, Zahl der Stufen, Auftritt, Steigung) für beide Läufe, y1 = Höhe am oberen Ende"""
    x0, x1 = xm - breite / 2 - X0, xm + breite / 2 - X0
    (za, na, aa, ha), (zb, nb, ab, hb) = k1, k2
    ym = y1 - ha * na                                            # Absatz
    ende = ym - hb * nb
    K = [(za + aa * i - Z0, y1 - ha * i) for i in range(na)] + [(zb + ab * i - Z0, ym - hb * i) for i in range(nb)]
    zo, zu = zo - Z0, zu - Z0
    F = [(zo, y1), K[0], K[na - 1], (K[na - 1][0] + aa, ym), K[na], (K[-1][0] + ab, ende), (zu, ende)]       # Linie der Vorderkanten
    if lmlib.FLACH:
        V_ = np.array([[(x0 - rand, y, z), (x1 + rand, y, z)] for z, y in F])
        g.grid('PiStufen', V_, np.broadcast_to(np.array([0, .93, .36]), V_.shape), V_[..., [0, 2]], age=.75, ash=0)
        return
    g.poly('PiStufen', [(x0, y1, K[0][0]), (x1, y1, K[0][0]), (x1, y1, zo), (x0, y1, zo)], n=(0, 1, 0), age=.8, ash=1)
    for i, (z, y) in enumerate(K):
        zn, yn = K[i + 1] if i + 1 < len(K) else (zu, ende)
        alt = .62 + .16 * (abs(math.sin(i * 7.3 + 1 + xm)) > .55)
        g.sweep('PiStufen', [(x0, z), (x1, z)], [(-.02, yn - .02), (-.02, y - .06), (.012, y - .05), (.022, y - .025), (.01, y), (0, y)] if not lmlib.GROB else [(0, yn), (0, y)], age=alt, ash=0)
        v = 3.1 * i
        g.poly('PiStufen', [(x0, yn, zn), (x1, yn, zn), (x1, yn, z - .06), (x0, yn, z - .06)], uv=[(x0, v + zn - z), (x1, v + zn - z), (x1, v), (x0, v)], n=(0, 1, 0), age=min(1, alt + .15), ash=1)
    if not lmlib.GROB:                                           # Fuge zwischen den beiden Platten des Absatzes
        z = (K[na - 1][0] + K[na][0]) / 2
        g.poly('PiMauerDunkel', [(x0, ym + .006, z + .018), (x1, ym + .006, z + .018), (x1, ym + .006, z - .018), (x0, ym + .006, z - .018)], n=(0, 1, 0), age=1, ash=0)
    for x in (x0 - rand / 2, x1 + rand / 2):
        balken(g, 'PiStufen', Wand([(x, zo), (x, zu)]), [z - zo for z, _ in F], [y + .05 for _, y in F], -rand / 2 - .005, rand / 2 + .005, -.75, 0, 'voi', age=.8, ash=1)
    for (a, ya), (b, yb) in zip(F[:-1], F[1:]):                  # Hindernisform: Schräge durch die Mitte der Tritte
        q = [(x0 - rand, ya - .05, a), (x1 + rand, ya - .05, a), (x1 + rand, yb - .05, b), (x0 - rand, yb - .05, b)]
        g.col += [q[0], q[1], q[2], q[0], q[2], q[3]]


def bau():
    g = Geo()
    lauf(g, -41.0, 2.2, .27, 6.7, 20.9, (7.20, 23, .383, .1465), -.25, (17.45, 8, .39, .157))
    lauf(g, -63.3, 1.0, .15, 4.6, 21.6, (5.20, 23, .450, .1587), .10, (18.00, 8, .39, .157))
    return g


def strahler():
    return []
