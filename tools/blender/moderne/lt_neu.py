"""Elbflügel des Sächsischen Landtags mit Vordach, Restaurant auf dem Dach, Freitreppe und Rampen (Peter Kulka, 1991 bis 1994).

Belegt: Stahlskelett mit durchsichtiger Glashülle, Restaurant im obersten Geschoss mit Dachterrasse. Gemessen aus Fotos: Raster 2,42 m,
Glasreihen, Vordach mit Trägern und Stützen, Treppe, Rampen, Sichtbetonscheibe; aus Luftbild und Höhenmodell: Dachaufbauten, Schirme,
Podest und Becken, alle Dachhöhen. Angenommen: Räume, Hofseite im Einzelnen, Möbel.
"""
import pflanzen
from ltlib import *
from modlib import treppe

MITTE = (80.0, -32.0)
INFO = info('lt_neu.glb', MITTE, ao_weite=3.0, teilhoehe=8.0, notes='Raster und Höhen aus angepassten Fotos, Innenräume und Hofseite angenommen')
X0, XW, X1 = 71.2, 74.78, 87.55
Z0, Z1 = -71.4, 1.3
M = (Z1 - Z0) / 30
UK, OK = 4.37, 9.62
REIHEN = [4.43, 5.13, 6.14, 7.16, 8.19, 9.21]
XG, ZG = 85.75, -3.9                                        # Glas des Erdgeschosses
DECK = 9.55                                                 # Dachterrasse
TR = .16


def kasten(g):
    """schwebender Glaskasten des Obergeschosses"""
    sued, west, nord, ost = waende_um(XW, X1, Z0, Z1)
    offen = [(i, 3) for i in range(4, 30, 3)]
    front(g, sued, 0, sued.L, REIHEN, 5)
    front(g, ost, 0, ost.L, REIHEN, 30, offen=offen)
    front(g, nord, 0, nord.L, REIHEN, 5)
    U = [(XW, Z0), (XW, Z1), (X1, Z1), (X1, Z0)]
    zug(g, 'LStahl', U, [(-.12, UK), (.03, UK), (.03, REIHEN[0] + .03), (-.12, REIHEN[0] + .03)])
    zug(g, 'LStahl', U, [(-.12, REIHEN[-1]), (.03, REIHEN[-1]), (.03, OK - .16), (.10, OK - .14)])
    zug(g, 'LAlu', U, [(.10, OK - .14), (.12, OK - .12), (.12, OK), (.08, OK + .03), (-.55, OK + .03), (-.55, DECK)])
    flaeche(g, 'LAlu', X1 - 1.45, X1 - .50, Z0, Z1 - .5, OK + .032, True, 2.42)
    q = Wand([(X1 - 1.45, Z0), (X1 - 1.45, Z1 - .5)])
    g.rect(q, 0, q.L, DECK, OK + .032, 0, 'LAlu', **N0)
    # weiße Untersicht mit Deckenleuchten, zugleich Decke des Erdgeschosses
    flaeche(g, 'LUntersicht', XW, X1, Z0, Z1, UK, False, 2.45)
    for i in range(30):
        z = Z1 - M * (i + .5)
        for x in ((86.75,) if i > 1 else (76.6, 79.0, 81.5, 84.0, 86.75)):
            strahlerrund(g, x, z, UK)
    # Innen: Boden, Decke, Rückwand, Trennwände der Sitzungsräume
    b, d = 4.80, 8.88
    flaeche(g, 'LIBoden', XW + .1, X1 - .12, Z0 + .1, Z1 - .12, b, True, 2.45)
    flaeche(g, 'LIDecke', XW + .1, X1 - .12, Z0 + .1, Z1 - .12, d, False, 2.45)
    w = Wand([(XW + .12, Z0), (XW + .12, Z1)])
    ww = Wand([(XW + .12, Z1), (XW + .12, Z0)])
    g.rect(ww, 0, ww.L, b, d, 0, 'LIWand', dy=2.0, **N0)
    for q in (sued, ost, nord):                               # Brüstungsstreifen hinter der untersten Reihe
        g.rect(q, .1, q.L - .1, b - .3, b, -.14, 'LStahl', **N0)
    if lmlib.GROB:
        return
    for i in (6, 12, 18, 24):
        z = Z1 - M * i
        for w, q in ((Wand([(XW, z + .06), (X1 - .35, z + .06)]), 1), (Wand([(X1 - .35, z - .06), (XW, z - .06)]), -1)):
            g.rect(w, 0, w.L, b, d, 0, 'LIWand', **N0)
        balken(g, (X1 - .35, d, z - .06), (X1 - .35, d, z + .06), .02, d - b, 'LIWand')
    for k in range(5):
        z0, z1 = Z1 - M * 6 * (k + 1), Z1 - M * 6 * k
        zm = (z0 + z1) / 2
        for x in (78.4, 81.4, 84.4):
            modlib.flaeche(g, 'LILicht', x - .10, x + .10, z0 + 1.2, z1 - 1.2, d - .03, False, 99)
        tafel_(g, 79.0, 84.0, zm - 3.6, zm + 3.6, b)
    for i in range(1, 30, 3):                                 # Stützen hinter der Fassade
        stuetze(g, X1 - 1.1, Z1 - M * i, .13, b, d, 'LStahl', 10)


def strahlerrund(g, x, z, y, r=.13, mat='LLampe'):
    if lmlib.GROB:
        return
    vor, g.grp = g.grp, 'nah'
    for q, m, t in ((r, 'LEdelstahl', .006), (r * .72, mat, .010)):
        g.poly(m, [(x + q * math.cos(a), y - t, z + q * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 13)[:-1]], n=(0, -1, 0), **N0)
    g.grp = vor


def tafel_(g, x0, x1, z0, z1, y):
    """Sitzungstisch als Ring mit Stühlen"""
    vor, g.grp = g.grp, 'nah'
    t = .75
    for a, b, c, d in ((x0, x1, z0, z0 + t), (x0, x1, z1 - t, z1), (x0, x0 + t, z0 + t, z1 - t), (x1 - t, x1, z0 + t, z1 - t)):
        quader(g, 'LIHolz', a, b, c, d, y + .70, y + .74, True, True, weite=99)
    for q in range(int((z1 - z0) / .9)):
        z = z0 + .55 + .9 * q
        for x, r in ((x0 - .45, -1), (x1 + .45, 1)):
            stuhl(g, x, z, y, r)
    g.grp = vor


def stuhl(g, x, z, y, r, mat='LSitz'):
    """Freischwinger: Sitz, Lehne, Kufen; r = Seite der Lehne in x"""
    quader(g, mat, x - .22, x + .22, z - .22, z + .22, y + .43, y + .47, True, True, weite=99)
    quader(g, mat, x + r * .20 - .02, x + r * .20 + .02, z - .22, z + .22, y + .50, y + .86, True, False, weite=99)
    for q in (-.21, .21):
        g.tube('LEdelstahl', [(x + r * .22, y + .84, z + q), (x + r * .22, y + .45, z + q), (x - r * .22, y + .45, z + q), (x - r * .22, y + .02, z + q), (x + r * .22, y + .02, z + q)], .011, 4, **N0)


def erdgeschoss(g):
    """zurückgesetzte Eingangshalle mit Glasfront hinter Rundstützen"""
    R = [.02, 2.58, 3.72, UK]
    s = Wand([(76.7, ZG), (XG, ZG)])
    o = Wand([(XG, ZG), (XG, Z0)])
    front(g, s, 0, s.L, R, 5, lb=.07, qb=.07, lt=.10, fern='LGlasE')
    n = 27
    front(g, o, 0, o.L, R, n, lb=.06, qb=.07, lt=.10, fern='LGlasE', offen=[(i, 1) for i in range(3, n, 4)])
    w = Wand([(76.7, -11.9), (76.7, ZG)])
    front(g, w, 0, w.L, R, 3, lb=.07, qb=.07, lt=.10, fern='LGlasE')
    for a, b in ((77.95 - 76.7, 80.5 - 76.7), (81.82 - 76.7, 84.35 - 76.7)):
        glastuer(g, s, a, b, .02, 2.58, .02)
    glastuer(g, w, 4.6, 5.7, .02, 2.58, .02, 1)
    g.box(s, -.06, .06, 0, UK, -.12, .06, 'LStahl', faces='flr', **N0)
    g.box(s, s.L - .07, s.L + .06, 0, UK, -.12, .07, 'LStahl', faces='flr', **N0)
    flaeche(g, 'LIStein', XW, XG, Z0, -11.9, .01, True, 2.45)
    flaeche(g, 'LIStein', 76.7, XG, -11.9, ZG, .01, True, 2.45)
    ww = Wand([(XW + .2, -11.9), (XW + .2, Z0)])
    g.rect(ww, 0, ww.L, 0, UK, 0, 'LIWand', dy=2.1, **N0)
    q = Wand([(XW, -11.9), (76.7, -11.9)])
    g.rect(q, 0, q.L, 0, UK, 0, 'LStahl', **N0)
    if lmlib.GROB:
        return
    # Empfang, Garderobe, innere Stützen
    quader(g, 'LIHolz', 78.6, 79.4, -21.0, -15.5, 0, 1.05, weite=2.0)
    quader(g, 'LIWand', 78.5, 79.5, -21.1, -15.4, 1.05, 1.10, True, True, weite=99)
    quader(g, 'LIRot', 76.2, 80.6, -36.2, -35.8, 0, UK, False, weite=2.0)
    quader(g, 'LIRot', 76.2, 80.6, -54.4, -54.0, 0, UK, False, weite=2.0)
    for i in range(1, 30, 3):
        z = Z1 - M * (i + 1.5)
        if z < -5:
            stuetze(g, 84.6, z, .15, 0, UK, 'LStahl', 12)
    for z in (-26, -30, -43, -47, -61, -65):                  # Sitzgruppen am Fenster
        for q in (-.7, .7):
            stuhl(g, 83.2 + q, z, 0, 1 if q > 0 else -1)
        g.lathe('LIHolz', (83.2, z), [(.02, .02), (.02, .72), (.34, .72), (.34, .75), (0, .75)], 14, **N0)
    for i in range(27):
        for x in (78.4, 81.6, 84.6):
            z = -5.2 - 2.42 * i
            if z > Z0 and (z < -12 or x > 78):
                strahlerrund(g, x, z, UK, .11)


def stuetzen(g):
    for i in range(10):
        z = Z1 - M * (1 + 3 * i)
        stuetze(g, 86.72, z, TR, 0, UK, 'LStahl', 16)
        g.kol(eck(86.56, 86.88, z - TR, z + TR), 0, UK)
    stuetze(g, 76.7, Z1 - M, TR, 0, UK, 'LStahl', 16)


def vordach(g):
    """dünne Stahlplatte über Längs- und Querträgern, vorn auf zwei schlanken Rundstützen"""
    x0, x1, z1, y = 74.80, 87.62, 11.62, OK
    U = [(x0, Z1 - .05), (x0, z1), (x1, z1), (x1, Z1 - .05)]
    flaeche(g, 'LUnterD', x0, x1, Z1, z1, y - .14, False, 2.0)
    # helle Blechränder, dazwischen die Dachbahn und vorn ein dunkles Feld aus Gitterrosten
    flaeche(g, 'LDachbahn', x0 + .62, x1 - 1.05, Z1 - .55, 7.70, y - .02, True, 4.0)
    for a, b, c, d in ((x0 + .5, x0 + .62, Z1 - .55, z1 - .5), (x1 - 1.05, x1 - .5, Z1 - .55, z1 - .5), (x0 + .62, x1 - 1.05, 7.70, 8.18), (x0 + .62, x1 - 1.05, 11.05, z1 - .5)):
        flaeche(g, 'LAlu', a, b, c, d, y - .015, True, 2.4)
    flaeche(g, 'LRostgitter' if not lmlib.GROB else 'LUnterD', x0 + .62, x1 - 1.05, 8.18, 11.05, y - .05, True, 1.0)
    g.sweep('LStahl', U, [(0, y - .14), (.02, y - .12), (.02, y - .05)], smooth=False, **N0)
    g.sweep('LAlu', U, [(.02, y - .05), (.03, y - .03), (.03, y), (0, y + .03), (-.55, y + .03), (-.55, y - .02)], smooth=False, **N0)
    ZQ = (1.83, 4.45, 7.04, 9.62)
    for x in (75.90, 86.46):
        traeger(g, (x, y - .60, Z1 + .02), (x, y - .60, 9.93), .34, .26)
    for z in ZQ:
        traeger(g, (75.15, y - .36, z), (87.25, y - .36, z), .24, .16)
    for i in range(10 if not lmlib.FLACH else 0):               # Rippen, zum Rand hin verjüngt
        x = 75.42 + 1.287 * i
        balken(g, (x, y - .14, Z1 + .05), (x, y - .14, ZQ[3]), .05, .20, 'LStahl')
        if not lmlib.GROB:
            c, d = ZQ[3], z1 - .27
            for q in (-.025, .025):
                g.poly('LStahl', [(x + q, y - .34, c), (x + q, y - .14, c), (x + q, y - .14, d), (x + q, y - .20, d)], n=(1.0 if q > 0 else -1.0, 0, 0), **N0)
            g.poly('LStahl', [(x - .025, y - .34, c), (x + .025, y - .34, c), (x + .025, y - .20, d), (x - .025, y - .20, d)], n=(0, -1, .1), **N0)
            g.poly('LStahl', [(x - .025, y - .20, d), (x + .025, y - .20, d), (x + .025, y - .14, d), (x - .025, y - .14, d)], n=(0, 0, 1.0), **N0)
    for x in (75.95, 86.30):
        stuetze(g, x, 5.5, .155, PO, y - .94, 'LStahl', 18)
        g.kol(eck(x - .16, x + .16, 5.34, 5.66), PO - .1, y)
    if lmlib.GROB:
        return
    vor, g.grp = g.grp, 'nah'
    for z in LAMPEN_Z:
        for x in LAMPEN_X:
            quader(g, 'LAlu', x - .14, x + .14, z - .14, z + .14, y - .30, y - .14, False, True, weite=99)
            flaeche(g, 'LLampe', x - .11, x + .11, z - .11, z + .11, y - .305, False, 99)
    g.grp = vor


LAMPEN_X, LAMPEN_Z = (77.35, 81.18, 84.96), (3.9, 6.4, 8.95)


# ---------------------------------------------------------------- Restaurant und Dach
def dach(g):
    """Dachterrasse mit Restaurant: Glasfront zur Elbe unter flachem Dach, westlich davon Technik, Aufzugskopf und weiße Kästen"""
    zd = -.6
    flaeche(g, 'LDachbahn', XW, X1 - 1.4, zd, Z1 - .5, DECK + .005, True, 4.0)
    flaeche(g, 'LPlatten', X0, X1 - 1.4, Z0 + .3, -8.2, DECK, True, 6.0)
    flaeche(g, 'LPlatten', XW, X1 - 1.4, -8.2, zd, DECK, True, 6.0)
    if not lmlib.FLACH:
        reling(g, [(76.0, zd - .1), (X1 - 1.52, zd - .1), (X1 - 1.52, -68.6)], DECK)
    x0, x1, za, zb, od = X0, 80.55, -54.7, -8.1, 13.20
    xs = 73.5                                               # ab hier vor dem gläsernen Treppenhaus
    R = [DECK + .04, DECK + 2.40, od]
    front(g, Wand([(xs, zb), (x1, zb)]), 0, x1 - xs, R, 3, raum=4)
    o = Wand([(x1, zb), (x1, za)])
    front(g, o, 0, o.L, R, 20, raum=4)
    front(g, Wand([(x1, za), (x0, za)]), 0, x1 - x0, R, 5, raum=4)
    w = Wand([(x0, -38.85), (x0, -22.2)])
    front(g, w, 0, w.L, R, 7, raum=0)
    for i in (2, 6, 10, 14, 18):
        glastuer(g, o, o.L * i / 20 + .1, o.L * i / 20 + 1.25, DECK + .04, DECK + 2.3, .02, 1)
    a, b = za - .8, zb + .8
    U = [(x0 - .05, a), (x0 - .05, -19.8), (74.1, -19.8), (74.1, -11.35), (70.45, -11.35), (70.45, -8.2), (xs, -8.2), (xs, b), (x1 + .85, b), (x1 + .85, a)]
    zug(g, 'LAlu', U, [(-.45, od), (0, od), (.03, od + .03), (.03, od + .27), (0, od + .30), (-.35, od + .30), (-.35, od + .24)])
    deckel(g, 'LUntersicht', U, od + .004, False)
    deckel(g, 'LDachbahn', U, od + .25)
    for p, q, c, d in ((x0 - .05, x1 + .85, a, -19.8), (74.1, x1 + .85, -19.8, -11.35), (70.45, x1 + .85, -11.35, -8.2), (xs, x1 + .85, -8.2, b)):
        g.kol(eck(p, q, c, d), od, od + .30)
    # Aufzugskopf an der Betonscheibe und weiß verkleideter Aufgang auf der Hofseite
    y = od + .25
    for p, q, c, d, h, u in ((70.47, 74.1, -19.75, -11.4, 16.45, 12.0), (68.6, 74.05, -53.9, -38.8, 14.4, TIEF)):
        for k, w in enumerate(waende_um(p, q, c, d)):
            v = u if q < 74.08 and k != 3 or k == 1 else y
            g.rect(w, 0, w.L, v, h, 0, 'LTafel', dy=2.0, **N0)
        deckel(g, 'LDachbahn', eck(p, q, c, d), h - .06)
        zug(g, 'LAlu', eck(p, q, c, d), [(0, h - .10), (.03, h - .10), (.03, h + .04), (-.25, h + .04), (-.25, h - .06)])
    if not lmlib.FLACH:                                     # Lüftungsrohre und Kanal
        n = 14 if not lmlib.GROB else 7
        g.tube('LZink', [(74.55, y + .42, z) for z in np.linspace(-46.0, -31.0, 8)], .36, n, **N0)
        quader(g, 'LZink', 75.0, 75.5, -54.0, -22.0, y + .02, y + .34, weite=3.0)
    if not lmlib.GROB:
        for z in (-44.5, -40, -36, -32.5):
            for q in (-.3, .3):
                g.tube('LStahl', [(74.55 + q, y, z), (74.55 + q, y + .42, z)], .025, 5, **N0)
        for x, z in ((76.6, -49.0), (76.6, -47.2), (77.2, -48.0)):
            g.lathe('LZink', (x, z), [(.24, y), (.24, y + .7), (.36, y + .75), (.36, y + .95), (.05, y + 1.1), (0, y + 1.1)], 14, **N0)
        for x, z in ((70.3, -43.2), (70.3, -40.2)):
            g.lathe('LZink', (x, z), [(.20, 14.3), (.20, 14.95), (.30, 15.0), (.30, 15.15), (0, 15.2)], 12, **N0)
        w = Wand([(xs, b + .02), (x1 + .85, b + .02)])
        schrift(g, w, 4.4, od + .34, .44, 'RESTAURANT', 0, mat='LEdelstahl', dick=.15)
        for t in np.linspace(2.1, 6.7, 8):
            x, z = w.xz(t, -.03)
            g.tube('LEdelstahl', [(x, od + .25, z), (x, od + .8, z)], .010, 4, **N0)
    moebel(g)


def moebel(g):
    """Sonnenschirme, vorn geöffnet, entlang der Fassade geschlossen, dazu Tische und Stühle"""
    for x, z in ((78.5, -2.85), (82.35, -2.85), (82.5, -6.6), (82.7, -10.35), (82.7, -14.1), (82.7, -17.85)):
        schirm(g, x, z, True)
    for i in range(9):
        schirm(g, 82.3, -21.6 - 3.72 * i, False)
    for x, z in ((78.5, -57.4), (82.1, -57.4), (74.9, -63.0), (79.0, -60.6), (81.4, -61.5)):
        schirm(g, x, z, False)
    if lmlib.GROB:
        return
    vor, g.grp = g.grp, 'nah'
    for i in range(24):
        z = -5.6 - 2.45 * i
        x = 84.6
        g.lathe('LTisch', (x, z), [(.22, DECK), (.22, DECK + .02), (.025, DECK + .03), (.025, DECK + .72), (.38, DECK + .72), (.38, DECK + .75), (0, DECK + .75)], 12, **N0)
        for q in (-1, 1):
            stuhl(g, x + q * .66, z, DECK, q, 'LSitzHell')
    for z in (-23.8, -31.3, -38.8, -46.4, -53.9):               # Pflanzkübel
        quader(g, 'LKuebel', 81.7, 82.2, z - .5, z + .5, DECK, DECK + .55, weite=99)
        for q in (-.24, .24):
            pflanzen.setze('strauch_b', 81.95, DECK + .48, z + q, .85, .34, 40 * z + 90 * q)
    g.grp = vor


def schirm(g, x, z, offen):
    y = DECK
    if offen:
        h, r = 2.75, 1.8
        P = [(x - r, z - r), (x - r, z + r), (x + r, z + r), (x + r, z - r)]
        for i in range(4):
            a, b = P[i], P[(i + 1) % 4]
            T = [(a[0], y + h - .55, a[1]), (b[0], y + h - .55, b[1]), (x, y + h, z)]
            g.dach('LSchirm', T, **N0)
            n = np.cross(np.subtract(T[1], T[0]), np.subtract(T[2], T[0]))
            n = n / np.linalg.norm(n)
            g.poly('LSchirm', [tuple(np.array(p) - [0, .012, 0]) for p in T], n=-n if n[1] > 0 else n, **N0)
            if not lmlib.GROB:
                w = Wand([a, b])
                for q in (0, -.008):
                    g.rect(w, 0, w.L, y + h - .74, y + h - .55, q, 'LSchirm', **N0)
        stuetze(g, x, z, .03, y, y + h, 'LEdelstahl', 8)
    else:
        n = 10 if not lmlib.GROB else 5
        g.lathe('LSchirm', (x, z), [(.05, y + .95), (.17, y + 1.05), (.20, y + 1.5), (.13, y + 2.5), (.03, y + 2.85), (0, y + 2.87)], n, **N0)
        if not lmlib.FLACH:
            stuetze(g, x, z, .028, y, y + 1.0, 'LEdelstahl', 8)
    if not lmlib.GROB:
        quader(g, 'LBetonHell', x - .35, x + .35, z - .35, z + .35, y, y + .07, weite=99)


# ---------------------------------------------------------------- Betonscheibe, gläserne Treppe, Hofseite
def scheibe(g):
    x0, x1, z0, z1, y1 = 70.05, 70.42, -21.2, -2.65, 18.85
    s, w, n, o = waende_um(x0, x1, z0, z1)
    for q in (s, w, n, o):
        g.rect(q, 0, q.L, TIEF, y1, 0, 'LBeton', dy=2.4, age=.35, ash=0)
        if not lmlib.GROB:
            for y in (2.9, 6.05, 9.2, 12.35, 15.5):             # Arbeitsfugen
                g.rect(q, 0, q.L, y - .012, y + .012, .002, 'LFuge', **N0)
            if q.L > 2:
                for t in (6.35, 12.7):
                    g.rect(q, t - .01, t + .01, TIEF, y1, .002, 'LFuge', **N0)
    deckel(g, 'LBeton', eck(x0, x1, z0, z1), y1, age=.8, ash=.3)
    g.kol(eck(x0, x1, z0, z1), TIEF, y1)


def glastreppe(g):
    """Treppenhaus zwischen Betonscheibe und Glaskasten: rote Stahlrahmen, durchsichtige Scheiben"""
    x0, x1, z0, zr, z1, y1 = 70.47, 73.45, -11.4, -8.15, -4.9, 15.02
    R = [.02, 1.50, 3.10, 4.72, 6.35, 8.00, 9.65, 11.28, 12.95, 14.10, y1]
    s = Wand([(x0, z1), (x1, z1)])
    o = Wand([(x1, z1), (x1, zr)])
    n = Wand([(x1, zr), (x0, zr)])
    k = dict(mat='LGlasHell', rahmen='LRot', lb=.05, qb=.035)
    front(g, s, 0, s.L, R, 1, **k)
    front(g, o, 0, o.L, R, 2, **k)
    front(g, n, 0, n.L, [13.45, 14.10, y1], 2, **k)
    deckel(g, 'LDachglas', eck(x0 - .05, x1 + .08, zr, z1 + .08), y1 + .10)
    zug(g, 'LStahl', eck(x0 - .02, x1 + .06, zr, z1 + .06), [(-.2, y1), (0, y1), (0, y1 + .12), (-.2, y1 + .12)])
    b = Wand([(x0, z0 + .05), (x1, z0 + .05)])
    g.rect(b, 0, b.L, 0, 13.4, 0, 'LIWand', dy=2.0, **N0)
    for x in (x0 + .09, x1 - .06):                              # kräftige Eckpfosten
        quader(g, 'LRot', x - .08, x + .08, z1 - .10, z1 + .05, 0, y1, False, weite=2)
    if lmlib.GROB:
        return
    for t in (1.26,):                                           # stumpfer Stoß der rahmenlosen Scheiben
        g.rect(s, t - .007, t + .007, .05, y1 - .05, .012, 'LFuge', **N0)
        for y in R[1:-1]:
            g.box(s, t - .035, t + .035, y - .10, y + .10, .01, .17, 'LEdelstahl', faces='flrtb', **N0)
    for y in R[1:-1]:                                           # rote Rohrriegel vor der Scheibe
        g.tube('LRot', [(x0 + .02, y, z1 + .14), (x1 + .14, y, z1 + .14), (x1 + .14, y, zr + .3)], .035, 6, **N0)
        for x, z in ((x0 + .2, z1), (x1 - .2, z1)):
            g.tube('LRot', [(x, y, z + .14), (x, y, z)], .02, 5, **N0)
    for y in (0.0, 4.8, 9.6):
        flaeche(g, 'LIStein', x0, x1, z0 + .1, z0 + 1.9, y + .01, True, 2.0)
        flaeche(g, 'LIDecke', x0, x1, z0 + .1, z0 + 1.9, y - .22, False, 2.0) if y else None
        if y < 9:
            m = y + 2.4
            treppe(g, (72.7, z0 + 1.9), (72.7, z1 - 1.3), 1.3, y, m, .22, 'LIStein', 'LIWand')
            flaeche(g, 'LIStein', x0 + .1, x1 - .1, z1 - 1.3, z1 - .15, m + .01, True, 2.0)
            flaeche(g, 'LIDecke', x0 + .1, x1 - .1, z1 - 1.3, z1 - .15, m - .2, False, 2.0)
            treppe(g, (71.2, z1 - 1.3), (71.2, z0 + 1.9), 1.3, m, y + 4.8, .22, 'LIStein', 'LIWand')


def hofseite(g):
    """zweigeschossige Glasfront zum grünen Hof über einem Betonsockel, mit weißer Tafelwand und gläsernem Aufgang"""
    R = [.10, 1.7, 3.1, 4.32, 4.62, 6.17, 7.70, 9.22]
    for a, b, n in (((71.2, -38.85), (71.2, -21.2), 7), ((71.1, -69.0), (71.1, -61.3), 3), ((71.1, -57.6), (71.1, -53.8), 2)):
        w = Wand([a, b])
        # Laufrichtung: von außen (Westen) gesehen von links nach rechts
        front(g, w, 0, w.L, R[:4], n, raum=0)
        front(g, w, 0, w.L, R[4:], n, raum=0, offen=[(i, 1) for i in range(1, n, 3)])
        g.rect(w, 0, w.L, TIEF, .10, .02, 'LBeton', age=.45, ash=0)
        g.box(w, 0, w.L, 4.32, 4.62, -.05, .06, 'LAlu', faces='ftb', **N0)
        g.box(w, 0, w.L, 9.22, OK + .02, -.3, .08, 'LAlu', faces='ftb', **N0)
    # Aufgang im Hof: Glas zum Hof, sonst weiße Tafeln
    x0, x1, z0, z1, h = 64.7, 73.9, -61.4, -57.55, 14.4
    s, w, n, o = waende_um(x0, x1, z0, z1)
    T = [-1.9, .4, 2.6, 4.9, 7.2, 9.5, 11.8, h - .25]
    front(g, w, 0, w.L, T, 2, raum=2)
    front(g, n, n.L - 1.6, n.L, T, 1, raum=2)
    front(g, s, 0, 1.6, T, 1, raum=2)
    for q, a, b in ((s, 1.6, s.L), (n, 0, n.L - 1.6)):
        g.rect(q, a, b, TIEF, h, .02, 'LTafel', dy=2.0, **N0)
    g.rect(o, 0, o.L, DECK, h, 0, 'LTafel', dy=2.0, **N0)
    for q in (w, n, s):
        g.rect(q, 0, q.L, TIEF, T[0], .02, 'LBeton', age=.45, ash=0)
    zug(g, 'LAlu', eck(x0, x1, z0, z1), [(-.1, h - .25), (.05, h - .25), (.05, h), (-.25, h), (-.25, h - .06)])
    deckel(g, 'LDachbahn', eck(x0, x1, z0, z1), h - .06)
    g.kol(eck(68.6, 74.05, -53.9, -38.8), TIEF, 14.4)
    g.kol(eck(x0, x1, z0, z1), TIEF, h)


# ---------------------------------------------------------------- Terrasse, Treppe, Rampen, Podest
XT, ZR = 90.6, -14.3                                      # Ostkante der Terrasse, oberes Ende der Rampe
PO = -1.40                                                # Podest
BODEN = -1.96
WP, OP, ZP = 70.82, 88.62, 3.95                            # Terrasse vor der Halle: West-, Ost- und Südkante


def terrasse(g):
    # Belag: Granitdielen quer zum Haus
    flaeche(g, 'LPlatten', WP, OP, ZG, ZP, 0, True, 3.0)
    flaeche(g, 'LPlatten', 70.45, 76.7, -4.9, ZG, 0, True, 3.0)
    flaeche(g, 'LPlatten', XG, OP, ZR, ZG, 0, True, 3.0)
    flaeche(g, 'LPlatten', XG, XT, Z0, ZR, 0, True, 3.0)
    s = Wand([(WP, ZP), (OP, ZP)])
    g.rect(s, 0, s.L, -2.6, -.16, 0, 'LBeton', dy=1.2, age=.25, ash=0)
    g.box(s, -.02, s.L + .02, -.16, 0, -.4, .05, 'LAlu', faces='flrt', **N0)
    w = Wand([(WP, -4.9), (WP, ZP)])
    g.rect(w, 0, w.L, -2.6, 0, 0, 'LBeton', age=.3, ash=0)
    o = Wand([(OP, ZP), (OP, ZR)])
    g.rect(o, 0, o.L, -2.6, 0, 0, 'LBeton', age=.35, ash=0)
    schrift(g, s, 2.32, -.66, .30, NAME, .05, mat='LEdelstahl', dick=.20, spat=.17) if not lmlib.GROB else None
    q = Wand([(XT, ZR), (XT, Z0)])
    gitterwand(g, q, 0, q.L, -2.6, 0)
    q = Wand([(OP, ZR), (XT, ZR)])
    g.rect(q, 0, q.L, -2.6, 0, 0, 'LBeton', **N0)
    # Treppe: acht Granitstufen, offen aufgelagert auf Wangen
    x0, x1, z0, n = 79.98, 85.2, ZP, 8
    t, ST = .40, -PO / 8
    if lmlib.GROB:
        for i in range(n - 1):
            quader(g, 'LGranitP', x0, x1, z0 + t * i, z0 + t * (i + 1), PO - .1, -ST * (i + 1), weite=9)
    else:
        for i in range(n - 1):
            a = z0 + t * i
            quader(g, 'LGranitP', x0 + .02, x1 - .02, a - .02, a + t + .02, -ST * (i + 1) - .10, -ST * (i + 1), True, True, weite=1.6)
            for x in (81.72, 83.46):                              # Stöße zwischen den Platten
                g.poly('LFuge', [(x - .004, -ST * (i + 1) + .001, a - .02), (x - .004, -ST * (i + 1) + .001, a + t + .02), (x + .004, -ST * (i + 1) + .001, a + t + .02), (x + .004, -ST * (i + 1) + .001, a - .02)], n=(0, 1, 0), **N0)
        L = t * (n - 1)
        for x, r in ((x0 - .06, -1), (x1 + .06, 1)):              # Stahlwangen
            for q in (-.05, .05):
                g.poly('LBetonHell', [(x + q, -.12, z0), (x + q, -.12 - ST * (n - 1) - .03, z0 + L + .1), (x + q, PO, z0 + L + .1), (x + q, PO, z0 + L - 1.0), (x + q, -.75, z0)], n=(1.0 if q > 0 else -1.0, 0, 0), **N0)
            g.poly('LBetonHell', [(x - .05, -.12, z0), (x + .05, -.12, z0), (x + .05, -.12 - ST * (n - 1) - .03, z0 + L + .1), (x - .05, -.12 - ST * (n - 1) - .03, z0 + L + .1)], n=(0, .97, .22), **N0)
        for x in (x0 + .05, x1 - .05):
            f = lambda px, pz: -ST - ST * (n - 1) * min(1, max(0, (pz - z0) / L))
            reling(g, [(x, z0), (x, z0 + L)], hoehen=f, h=.98)
    treppe_kol(g, x0, x1, z0, n - 1, t)
    reling(g, [(WP + .05, -2.6), (WP + .05, ZP - .05), (x0 - .05, ZP - .05)])
    reling(g, [(x1 + .05, ZP - .05), (OP - .05, ZP - .05), (OP - .05, 1.0)])
    reling(g, [(OP - .05, 1.0), (OP - .05, ZR + 1.2)])
    reling(g, [(XT - .05, ZR), (XT - .05, Z0 + .9)])
    # Rampe vom Podest auf die Terrasse, sechs Prozent
    ra, rb, z1 = OP + .05, 90.5, 5.5
    f = lambda px, pz: PO * min(1, max(0, (pz - ZR) / (z1 - ZR)))
    rampe(g, ra, rb, ZR, z1, 0, PO)
    reling(g, [(rb - .05, ZR), (rb - .05, z1)], hoehen=f)
    # Podest über dem Wasserbecken, vorn vier Stufen zum Platz
    V, H = 14.7, (PO - BODEN) / 4
    P = [(74.05, ZP), (74.05, V), (92.65, V), (92.65, 5.0), (94.5, 5.0), (94.5, 3.6), (90.5, 3.6), (90.5, 5.5), (OP, 5.5), (OP, ZP)]
    deckel(g, 'LPlatten', P, PO)
    for a, b in zip(P[1:], P[2:] + P[:1]):
        w = Wand([a, b])
        if w.L > .5 and not (a[1] == ZP and b[1] == ZP):
            g.box(w, 0, w.L, PO - .32, PO, -.3, .03, 'LBetonHell', faces='flrb', **N0)
    w = Wand([(74.05, ZP), (74.05, V)])
    g.box(w, 0, w.L, PO - .32, PO, -.3, .03, 'LBetonHell', faces='fb', **N0)
    deckel(g, 'LUnterD', P, PO - .30, False)
    for i in range(3):                                       # breite Stufen zum Platz
        a, b, y = V + .83 * i, V + .83 * (i + 1), PO - H * (i + 1)
        quader(g, 'LGranitP', 75.0, 87.6, a - .02, b, BODEN - .4 if lmlib.GROB else y - .10, y, True, True, weite=2.5)
    quader(g, 'LBeton', 75.1, 87.5, V - .2, V + 2.1, BODEN - .5, PO - H * 3 - .1, False, weite=9)
    if not lmlib.GROB:
        f = lambda px, pz: PO - (PO - BODEN) * min(1, max(0, (pz - V) / 2.5))
        reling(g, [(80.0, V), (80.0, V + 2.45)], hoehen=f, h=.95)
        reling(g, [(87.55, V), (87.55, V + 2.45)], hoehen=f, h=.95)
        leitrohr(g, [(87.6, V - .05), (92.6, V - .05), (92.6, 5.1)], PO)
        leitrohr(g, [(74.1, V - .3), (74.1, ZP + .2)], PO)
    # äußere Rampe vom Platz zum Podest
    rampe(g, 92.85, 94.5, 5.0, 18.6, PO, BODEN)
    f = lambda px, pz: PO + (BODEN - PO) * min(1, max(0, (pz - 5.0) / 13.6))
    for x in (92.9, 94.45):
        reling(g, [(x, 5.0), (x, 18.5)], hoehen=f)
    reling(g, [(94.45, 5.0), (94.45, 3.65), (90.5, 3.65)], PO)
    if not lmlib.FLACH:                                      # Tafel mit Öffnungszeiten, ohne Inschrift
        quader(g, 'LEdelstahl', 76.1, 76.54, 4.55, 4.67, PO, PO + 2.05, weite=2)
    becken(g)
    a, b = (75.0, PO, V), (87.6, PO, V)
    c, d = (87.6, BODEN, V + 2.6), (75.0, BODEN, V + 2.6)
    g.col += [a, d, c, a, c, b]
    for P_, y0, y1 in ((eck(WP, OP, ZG - 1, ZP), -2.6, 0), (eck(70.45, XG, -11.9, -4.9), -2.6, 0), (eck(XG, OP, ZR, ZG), -2.6, 0), (eck(XG - 15, XT, Z0, ZR), -2.6, 0), (P, -2.6, PO)):
        g.kol(P_, y0, y1)


def leitrohr(g, pts, y, h=.95):
    """einfaches Geländer nur aus Handlauf und Pfosten"""
    for a, b in zip(pts[:-1], pts[1:]):
        w = Wand([a, b])
        n = max(1, int(round(w.L / 2.4)))
        g.tube('LEdelstahl', [(a[0], y + h, a[1]), (b[0], y + h, b[1])], .021, 6, **N0)
        for i in range(n + 1):
            x, z = w.xz(w.L * i / n)
            g.tube('LEdelstahl', [(x, y - .25, z), (x, y + h, z)], .017, 5, **N0)


def treppe_kol(g, x0, x1, z0, n, t):
    """schiefe Ebene statt Stufen, damit Fußgänger nicht hängen bleiben"""
    a, b = (x0, 0.0, z0), (x1, 0.0, z0)
    c, d = (x1, PO, z0 + t * n + .3), (x0, PO, z0 + t * n + .3)
    g.col += [a, d, c, a, c, b]


def rampe(g, x0, x1, z0, z1, y0, y1, dick=.22):
    """gerader Lauf in z mit Untersicht und Wangen"""
    flaeche(g, 'LBetonHell', x0, x1, z0, z1, y0, True, 2.0, y1=y1)
    flaeche(g, 'LUnterD', x0, x1, z0, z1, y0 - dick, False, 4.0, y1=y1 - dick)
    for x, r in ((x0, -1.0), (x1, 1.0)):
        P = [(x, y0 - dick, z0), (x, y0, z0), (x, y1, z1), (x, y1 - dick, z1)]
        g.poly('LBetonHell', P, n=(r, 0, 0), **N0)
    a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z1), (x0, y1, z1)
    g.col += [a, d, c, a, c, b]


def becken(g):
    """flaches Wasserbecken rings um das Podest, Randstreifen aus Beton"""
    y = -2.14
    for P in (eck(70.95, 74.10, ZP, 15.6), eck(74.0, OP, ZP, 15.0), eck(87.5, 95.9, 3.3, 15.6)):
        deckel(g, 'LWasser', P, y)
    B = BODEN + .05
    for a, b, c, d in ((70.7, 71.0, ZP, 15.9), (71.0, 75.0, 15.55, 15.9), (87.6, 92.85, 15.55, 15.9), (94.5, 96.15, 15.55, 15.9), (95.8, 96.15, 3.2, 15.55), (90.5, 96.15, 2.9, 3.25)):
        quader(g, 'LBetonHell', a, b, c, d, -2.6, B, weite=4)


def bau():
    g = Geo()
    kasten(g)
    erdgeschoss(g)
    stuetzen(g)
    vordach(g)
    dach(g)
    scheibe(g)
    glastreppe(g)
    hofseite(g)
    terrasse(g)
    g.kol(eck(XW, X1, Z0, Z1), UK, OK)
    g.kol(eck(X0, XG, Z0, -11.9), TIEF, OK)
    g.kol(eck(76.7, XG, -11.9, ZG), TIEF, OK)
    g.kol(eck(X0, 80.55, -54.4, -22.2), OK, 13.4)
    g.kol(eck(73.5, 80.55, -22.2, -8.1), OK, 13.4)
    g.kol(eck(70.47, 73.45, -11.4, -4.9), 0, 15.1)
    return an_ort(g, MITTE)


def strahler():
    L = []
    for k in range(5):                                           # Sitzungsräume
        z = Z1 - M * 6 * (k + .5)
        for q in (-4.5, 0, 4.5):
            L += [((79.5, 8.1, z + q), 75), ((84.0, 8.1, z + q), 75)]
    for i in range(12):                                          # Halle im Erdgeschoss
        z = -7.0 - 5.4 * i
        L += [((81.5, 3.6, z), 70)]
    for i in range(12):                                          # Umgang unter dem Kasten
        L += [((86.9, 3.7, Z1 - M * (2.5 * i + 1)), 14)]
    for x in (77, 81.5, 86):
        L += [((x, 3.6, -1.4), 30)]
    for z in LAMPEN_Z:                                           # Vordach
        for x in LAMPEN_X:
            L += [((x, 8.8, z), 45)]
    for y in (3.2, 7.6, 12.0):
        L += [((71.95, y, -7.0), 60)]
    return lampen_ort(L, MITTE)
