"""Bergpalais, die beiden Flügelbauten mit den Verbindungsbauten. Anders als am Wasserpalais sind diese rechteckig und stehen in der
Flucht der Pavillons; hinter dem östlichen läuft ein verglaster Gang in Höhe des Obergeschosses. Umriss aus dem Kataster, Höhen aus dem DOM1"""
from pillib import *
import wp_fluegel as F

INFO = info('bp_fluegel.glb', 'Flügelbauten des Bergpalais mit den Verbindungsbauten', flut=.35, zelle=22.0, **BERG)
X0, X1, Z1, Z0, FS, TERR = F.X0, F.X1, F.Z1, F.Z0, F.FS, F.TERR
XV, VV = 39.72, ZV - .02                                         # Außenkante und Parkfront des Verbindungsbaus
YB = 2.5
GANG = (-8.85, 11.05)                                            # Vorderkante und Traufe des verglasten Gangs


def verbindung(g, ost):
    # Parkfront und Schmalseite
    w = Wand([(XP, VV), (XV, VV)])
    ops = [fenster(g, w, s, 1.15, 4.70, 6.92, fasche=FS, laden='zu', aussen='PiTuer', rows=4) for s in (1.95, 7.20)]
    lochwand(g, w, 0, w.L, YB, 8.2, ops, mat='PiWeiss', age=.3, ash=0)
    e = Wand([(XV, VV), (XV, Z1 + .02)])
    ops = [fenster(g, e, s, 1.15, 4.70, 6.92, fasche=FS, laden='zu', aussen='PiTuer', rows=4) for s in (2.4, 6.6)]
    lochwand(g, e, 0, e.L, YB, 8.2, ops, mat='PiWeiss', age=.35, ash=0)
    K = [(XP, VV), (XV, VV), (XV, Z1 + .02)]
    g.sweep('PiStein', K, [(.06, YB), (.06, PO + .2), (.02, PO + .26), (0, PO + .26)], age=.6, ash=0)
    g.sweep('PiWeiss', K, [(0, 8.02), (.06, 8.08), (.10, 8.22), (.16, 8.30)], age=.35, ash=0)
    g.sweep('PiStein', K, [(.10, 8.18), (.22, 8.34), (.25, 8.44), (.22, 8.56), (.10, TERR + .01), (-.3, TERR + .012)], age=.88, ash=0)
    D = [(XP - .02, VV), (XV, VV), (XV, Z1), (X0, Z1), (X0, ZG), (XP - .02, ZG)]
    g.poly('PiPlatten', [(x, TERR + .005, z) for x, z in D], n=(0, 1, 0), age=.6, ash=1)
    g.boden(D, TERR + .005)
    v = Wand([(XP + .02, VV + .08), (XV + .08, VV + .08), (XV + .08, Z1 + .05)])
    gelaender(g, v, 0, v.L, TERR, mat='PiGitterGrau')
    # Gartenseite zwischen Pavillon und Flügel: unten ein Fensterband
    w = Wand([(X0, ZG), (XP, ZG)])
    band = fenster(g, w, w.L / 2, 4.3, 4.35, 6.55, fasche=(FS[0], .08), rows=3, cols=8, bank=False, holz='PiRahmenHell')
    lochwand(g, w, 0, w.L, YB, TERR, [band], mat='PiWeiss', age=.3, ash=0)
    v = Wand([(X0, Z1 - .02), (X0, ZG)])
    g.rect(v, 0, v.L, YB, TERR + .01, 0, 'PiWeiss', age=.3, ash=0)
    if ost:
        z, y = GANG
        R = [(XP, z), (XV, z), (XV, Z1), (X0, Z1), (X0, ZG), (XP, ZG)]
        for P, a, n in ((R[:2], .18, 14), ([R[1], R[2]], .15, 6), ([R[4], R[5]], .18, 8)):
            w = Wand(P)
            o = fenster(g, w, w.L / 2, w.L - 2 * a, TERR + (.75 if P[0][1] == ZG else .35), y - .35, fasche=('PiRahmenHell', .06), rows=2, cols=n, bank=False, holz='PiRahmenHell')
            lochwand(g, w, 0, w.L, TERR - .02, y, [o], mat='PiRahmenHell', age=.2, ash=0)
        g.sweep('PiBlech', R, [(0, y - .06), (.16, y), (.16, y + .08), (0, y + .12)], closed=True, age=.4, ash=0)
        g.poly('PiZink', [(p, y + .10, q) for p, q in R], n=(0, 1, 0), age=.5, ash=0)
        g.kol(R, TERR, y)
    else:
        g.sweep('PiStein', [(X0, ZG), (XP, ZG)], [(0, 8.25), (.10, 8.34), (.14, 8.50), (.10, TERR + .01), (-.2, TERR + .012)], age=.8, ash=0)
        v = Wand([(X0 - .05, ZG - .02), (XP + .05, ZG - .02)])
        gelaender(g, v, 0, v.L, TERR, mat='PiGitterGrau')
    # Podest zum Lustgarten in der Ecke zwischen den Bauten
    R = [(30.95, ZG + .1), (X0 + .1, ZG + .1), (X0 + .1, Z0 - .5), (30.95, Z0 - .5)]
    w = Wand([R[2], R[3], R[0]])
    g.rect(w, 0, w.L, 2.4, PO - .13, 0, 'PiStein', age=.5, ash=1)
    platte(g, R, PO - .16, PO, .08)
    g.poly('PiPlatten', [(x, PO + .012, z) for x, z in R], n=(0, 1, 0), age=.5, ash=1)
    g.boden(R, PO + .012)
    v = Wand([(X0 - .1, Z0 - .42), (31.03, Z0 - .42), (31.03, -16.0)])
    gelaender(g, v, 0, v.L, PO, mat='PiGitterGrau')
    g.kol(D, YB, TERR - .02)


def parkseite(g, ost):
    """schlichte Putzfront: hohe Fenster mit geschlossenen Läden, darüber fast quadratische"""
    w = Wand([(X0, Z1), (X1, Z1)])
    ops = []
    for s in F.ACHS:
        frei = X0 + s > XV + .8                                  # die erste Achse verdeckt der Verbindungsbau
        ops.append(fenster(g, w, s, 1.22, 9.32, 10.76, fasche=FS, rows=2, holz='PiRahmenHell'))
        if frei:
            ops.append(fenster(g, w, s, 1.25, 4.20, 6.95, fasche=FS, laden='zu', aussen='PiTuer', rows=4))
    if ost:
        ops = ops[1:]
    lochwand(g, w, 0, w.L, YB, 11.25, ops, mat='PiWeiss', age=.3, ash=0)
    for s in (11.68, 28.58, w.L - .35):
        g.box(w, s - .34, s + .34, PO, 11.1, 0, .04, 'PiWeiss', faces='flr', age=.25, ash=0)
    g.sweep('PiStein', [(XV, Z1), (X1, Z1)], [(.08, YB), (.08, PO + .02), (.02, PO + .08), (0, PO + .08)], age=.6, ash=0)


def seite(ost):
    g = Geo()
    g.raum = MUSEUM
    verbindung(g, ost)
    parkseite(g, ost)
    F.rumpf(g, ost)
    return g


def bau():
    g = Geo()
    dazu(g, seite(True))
    spiegeln(g, seite(False))
    umfaerben(g, {'PiKupferDunkel': 'PiKupfer'}, lambda V, n: True)      # hier sind beide Flügeldächer hellgrün
    return kappen(entdoppeln(g), YB)


def strahler():
    return [((q * x, 3.6, -9.5), 200) for q in (-1, 1) for x in (45, 56, 68)] + [((q * x, 3.4, -28.0), 220) for q in (-1, 1) for x in (40, 50, 60, 71)]
