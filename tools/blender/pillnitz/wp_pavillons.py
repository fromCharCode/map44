"""Wasserpalais, die beiden Eckpavillons: ockergelb mit grauen Eckquadern, fünf Achsen, Zeltdach mit drei Kaminköpfen, Balkon zur Elbe, Galerie zum Garten"""
from pillib import *
from wp_mitte import PAV

INFO = info('wp_pavillons.glb', 'Eckpavillons des Wasserpalais mit Balkon zur Elbe und Galerie zum Lustgarten', flut=.4)
MI = (XZ + XP) / 2
AX = [MI - XZ + 2.25 * i for i in (-2, -1, 0, 1, 2)]           # Achsen auf den Langseiten
TP = 12.18                                                      # Traufe
F = (GR, .17)


def elbseite(g, ost):
    w = Wand([(XZ, ZV), (XP, ZV)])
    if not ost:
        # der westliche Pavillon wird gespiegelt: erste Achse hier ist dort die Achse am Zwischenbau
        lad_o, lad_h = ('zu', 'zu', 'offen', 'offen', 'offen'), ('offen',) * 5
    else:
        lad_o, lad_h = ('offen',) * 5, ('zu',) * 5
    ops = []
    for i, s in enumerate(AX):
        ops.append(fenster(g, w, s, 1.08, 9.42, 10.78, fasche=F, laden=lad_o[i], rows=3, blatt=.52, auf=.03))
        if i == 2:
            ops.append(fenster(g, w, s, 1.22, PO + .05, 6.88, fasche=F, laden=lad_h[i], rows=4, bank=False, blatt=.50, auf=.03))
        else:
            ops.append(fenster(g, w, s, 1.18, 4.68, 6.80, fasche=F, laden=lad_h[i], rows=3, blatt=.50, auf=.03))
        feld(g, w, s - .59, s + .59, 7.32, 8.80, 'PiRotFeld')
        # Elbgeschoss: vergitterte Fenster, eine Tür
        if i == (3 if not ost else 1):
            o = Op(s, 1.15, -.12, 2.35)
            g.fenster(w, o, .22, frame=[(.12, 0), (.12, .03), (0, .03)], mat=GR, glas=None, age=.35, ash=0)
            tuerblatt(g, w, o, -.20, 'PiTuerBraun')
            o.flach = False
            ops.append(o)
        else:
            o = fenster(g, w, s, 1.05, 1.62, 2.55, fasche=(GR, .12), rows=2, bank=False, laden='offen', innen='PiLadenBlau', blatt=.50, auf=.10, seiten=(-1, 1) if i in (0, 4) else (1,))
            gitter_(g, w, o, -.06)
            if not lmlib.GROB and i > 1:
                g.box(w, s - .22, s + .22, 3.12, 3.24, 0, .01, 'TuerDunkel', faces='f', **N0)
            ops.append(o)
    lochwand(g, w, 0, w.L, -.6, 11.2, ops, mat='PiOcker', age=.3, ash=0)
    if not lmlib.GROB:
        # hellgraue Rahmenlinien im Elbgeschoss
        for a, b in ((.75, 3.05), (3.35, 5.35), (5.6, 7.3), (7.5, 9.5), (9.8, 12.1)):
            for y0, y1 in ((.42, .47), (2.98, 3.03)):
                if not any(o.y0 < y1 and o.a < b and o.b > a and o.y0 < .5 for o in ops if y0 < 1):
                    g.box(w, a, b, y0, y1, 0, .012, GR, faces='ftb', **N0)
            for s in (a, b - .05):
                g.box(w, s, s + .05, .42, 3.03, 0, .012, GR, faces='flr', **N0)
    g.sweep('PiStein', [(XZ, ZV), (XP, ZV), (XP, -6.0)], [(.06, -.6), (.06, .22), (.02, .28), (0, .28)], age=.6, ash=0)
    # Balkon auf Volutenkonsolen, läuft um die Ecke bis zum Verbindungsbau
    a, x = 1.12, XP + 1.05
    R = [(18.06, ZV + a), (x, ZV + a), (x, -4.93), (XP - .1, -4.93), (XP - .1, ZV - .1), (18.06, ZV - .1)]
    platte(g, R, 3.56, PO, .10, unter=True)
    g.poly('PiPlatten', [(p, PO + .012, z) for p, z in R], n=(0, 1, 0), age=.65, ash=1)
    g.boden(R, PO + .012)
    for s in [.95] + [(AX[i] + AX[i + 1]) / 2 for i in range(4)] + [w.L - .28]:
        konsole_(g, w, s, 2.72, 3.56, .26, .95)
    v = Wand([(18.1, ZV + a - .08), (x - .08, ZV + a - .08), (x - .08, -4.93)])
    gelaender(g, v, 0, v.L, PO)


def seiten(g, ost):
    # kurze Rücksprünge zum Zwischenbau
    for P in ([(XZ, ZZ), (XZ, ZV)], [(XZ, ZG), (XZ, -12.33)]):
        v = Wand(P)
        g.rect(v, 0, v.L, 2.6, 11.2, 0, 'PiOcker', age=.35, ash=0)
    # Außenseite: gemalte Blindfenster, unten verdeckt sie der Verbindungsbau
    w = Wand([(XP, ZV), (XP, ZG)])
    ops = [fenster(g, w, 1.42, 1.25, 4.68, 6.85, fasche=F, laden='zu', rows=3)]
    o = fenster(g, w, 1.42, .95, 1.35, 2.30, fasche=(GR, .12), rows=2, bank=False)
    gitter_(g, w, o, -.06)
    ops.append(o)
    lochwand(g, w, 0, w.L, -.6, 11.2, ops, mat='PiOcker', age=.3, ash=0)
    for s in (1.85, 4.70, 7.55):
        q = [(s - .62, 9.42), (s - .62, 10.92), (s + .62, 10.92), (s + .62, 9.42)]
        g.sweep(GR, q, [(.17, 0), (.17, .035), (0, .035), (0, -.05)], w=w, plane='v', closed=True, age=.3, ash=0) if not lmlib.FLACH else feld(g, w, s - .75, s + .75, 9.3, 11.0, GR)
        g.rect(w, s - .62, s + .62, 9.42, 10.92, .06 if lmlib.FLACH else .004, 'PiOcker', age=.4, ash=0)


def gartenseite(g, ost, berg=False):
    """fünf Achsen mit Galerie. Am Bergpalais stehen die Läden offen und sind cremefarben"""
    L = dict(laden='offen', innen='PiLadenCreme', blatt=.38, auf=.07) if berg else dict(aussen='PiTuer')
    w = Wand([(XP, ZG), (XZ, ZG)])
    tuer_ = 1 if ost else 2                                      # von Osten her gezählt, West wird gespiegelt
    ops = []
    for i, s in enumerate(AX):
        if i == 2:
            ops.append(fenster(g, w, s, 1.12, BO + .05, 10.80, fasche=F, rows=3, bank=False))
        else:
            ops.append(fenster(g, w, s, 1.12, 9.35, 10.80, fasche=F, rows=2))
        if i == tuer_:
            ops.append(fenster(g, w, s, 1.38, PO + .05, 7.0, fasche=F, bank=False, **dict(dict(laden='zu'), **L)))
        else:
            ops.append(fenster(g, w, s, 1.30, 4.70, 7.0, fasche=F, rows=4, **dict(dict(laden='zu' if i != 4 else None), **L)))
    lochwand(g, w, 0, w.L, 2.4, 11.2, ops, mat='PiOcker', age=.3, ash=0)
    g.sweep('PiStein', [(XP, ZG), (XZ, ZG)], [(.08, PO - .1), (.08, PO + .30), (.02, PO + .36), (0, PO + .36)], age=.5, ash=0)
    # Galerie vor dem Obergeschoss, darunter die zweite bemalte Kehle
    hohlkehle(g, [(XP, ZG), (XZ, ZG), (XZ, -12.33)], 7.72, BU, 1.04, 'PiFriesOcker', 'fries_b', versatz=4.0)
    # am Zwischenbau setzt die Kehle höher an, darunter bleibt Platz für die Bogentür
    hohlkehle(g, [(XZ, -12.33), (XM, -12.33)], 8.02, BU, .72, 'PiFriesOcker', 'fries_b', versatz=11.0)
    R = [(XM, -12.3), (XP + .02, -12.3), (XP + .02, ZG - 1.04), (XZ - 1.04, ZG - 1.04), (XZ - 1.04, -13.37), (XM, -13.37)]
    platte(g, R, BU, BO, .10)
    g.poly('PiPlatten', [(x, BO + .012, z) for x, z in R], n=(0, 1, 0), age=.6, ash=1)
    g.boden(R, BO + .012)
    v = Wand([(XP, ZG - .98), (XZ - .98, ZG - .98), (XZ - .98, -13.31), (XM + .02, -13.31)])
    gelaender(g, v, 0, v.L, BO)
    # Podest vor dem Erdgeschoss mit Stufen an der Tür
    x0, x1, zv = 16.9, 31.0, -15.95
    c = XP - AX[tuer_]
    P = [(x1, ZG), (x1, zv), (x0, zv)]
    v = Wand(P)
    g.rect(v, 0, v.L, 2.4, PO - .13, 0, 'PiStein', age=.5, ash=1)
    R = [(x0, -12.3), (x1, -12.3), (x1, zv), (x0, zv)]
    platte(g, R, PO - .16, PO, .08)
    g.poly('PiPlatten', [(x, PO + .012, z) for x, z in R], n=(0, 1, 0), age=.5, ash=1)
    g.boden(R, PO + .012)
    b = 1.55
    for i in range(1, 5):
        y, a = PO - .17 * i, .34 * i
        g.sweep('PiStein', [(c + b, zv), (c + b, zv - a), (c - b, zv - a), (c - b, zv)], [(0, y - .2), (0, y - .05), (.03, y - .03), (.02, y), (0, y)], age=.5, ash=0)
        g.poly('PiStein', [(c - b, y, zv - a), (c + b, y, zv - a), (c + b, y, zv - a + .34), (c - b, y, zv - a + .34)], n=(0, 1, 0), age=.5, ash=0)
    K = [(c - b, PO, zv), (c + b, PO, zv), (c + b, PO - .85, zv - 1.7), (c - b, PO - .85, zv - 1.7)]
    g.col += [K[0], K[2], K[1], K[0], K[3], K[2], K[0], K[1], K[2], K[0], K[2], K[3]]
    for A, B in (((x1 - .08, zv + .08), (c + b, zv + .08)), ((c - b, zv + .08), (x0 + .02, zv + .08))):
        v = Wand([A, B])
        gelaender(g, v, 0, v.L, PO)


def dach(g, ost, tuerme=(-1, 0, 1)):
    P = [(XZ, ZZ), (XZ, ZV), (XP, ZV), (XP, ZG), (XZ, ZG), (XZ, -12.33)]
    hohlkehle(g, P, 11.18, TP, 1.10, 'PiFriesOcker', 'fries_b', versatz=6.5 if ost else 12.0)
    traufe(g, P, TP, 1.10)
    for q in ([(XZ, ZZ), (XZ, ZV), (XP, ZV)], [(XZ, ZV), (XP, ZV), (XP, ZG)], [(XP, ZV), (XP, ZG), (XZ, ZG)], [(XP, ZG), (XZ, ZG), (XZ, -12.33)]):
        quaderkante(g, q, 3.9 if q[1][1] == ZG else -.3, 11.05)
    a = 1.26
    x0, x1, z0, z1 = XZ - a, XP + a, ZG - a, ZV + a
    m = (z0 + z1) / 2
    # Querprofil steiler als das Längsprofil: Höhen aus dem DOM1, First und oberer Anlauf aus dem Elbfoto
    QUER = (0, .73, 1.73, 2.73, 3.73, 4.35, 5.0, 5.54, (z1 - z0) / 2)
    zeltdach(g, x0, z0, x1, z1, [(e, q, y) for (e, y), q in zip(PAV, QUER)], 'PiSchiefer', .3)
    linie(g, 'PiBlech', [(x0 + 5.5, 18.42, m), (x1 - 5.5, 18.42, m)], .07)
    for i in tuerme:
        turm(g, MI + 1.72 * i, 17.38, m, .90 if i else .96, 1.07, 1.23, 'spitz' if i else 'kamin', gold='stern' if i else 'fahne')
        if not lmlib.GROB:                                   # Blechanschluss am Fuß
            for q in (-1, 1):
                u = Wand([(MI + 1.72 * i - .46, m + q * .49), (MI + 1.72 * i + .46, m + q * .49)][::q])
                g.rect(u, 0, u.L, 17.1, 17.62, 0, 'BlechDunkel', age=.4, ash=0)
    for i in (-1, 1):
        gaube(g, MI + 2.15 * i, 13.55, z1 - 2.05, 0, 1.07, 1.33, 2.2, wange='PiOckerHell', u=.13)
        gaube(g, MI + 2.15 * i, 13.55, z0 + 2.05, 180, 1.07, 1.33, 2.2, wange='PiOckerHell', u=.13)
    for x, z in ((x0 + .6, z1 - .7), (x1 - .6, z1 - .7), (x1 - .6, z0 + .7), (x0 + .6, z0 + .7)):
        kugel(g, x, 12.72, z, .10, 'stab')
    rohr_(g, XP - .25, ZG, PO, 12.3, 0, -1.0)


def pavillon(ost):
    g = Geo()
    g.raum = MUSEUM
    elbseite(g, ost)
    seiten(g, ost)
    gartenseite(g, ost)
    dach(g, ost)
    g.kol([(XZ, ZV), (XP, ZV), (XP, ZG), (XZ, ZG)], -.6, 12.4)
    return g


def bau():
    g = Geo()
    dazu(g, pavillon(True))
    spiegeln(g, pavillon(False))
    return entdoppeln(g)


def strahler():
    return [((q * x, 1.2, 1.5), 240) for q in (-1, 1) for x in (21, 27)] + [((q * x, 3.6, -19.5), 240) for q in (-1, 1) for x in (21, 27)]
