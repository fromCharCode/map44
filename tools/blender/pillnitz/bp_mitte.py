"""Bergpalais, Mittelbau mit Zwischenbauten: Grundriss, Dach und Gartenseite wie am Wasserpalais, zum Park schlichte Felder statt
Malerei, geschlossene Läden, flaches Podest mit Ziergeländer. Hauskoordinaten wie dort, +z blickt hier zum Park, -z zum Lustgarten"""
from pillib import *
import wp_mitte as M

INFO = info('bp_mitte.glb', 'Mittelbau des Bergpalais mit Zwischenbauten, Portikus zum Lustgarten und Podest zum Park', flut=.5, **BERG)
YB = 3.1                                                         # Gelände am Haus
PODEST = 33.2                                                    # halbe Länge des Podests zum Park, reicht nach DOM1 knapp über die Eckpavillons hinaus
MP = (XZ + XP) / 2
ZP = -.15


def rahmenfeld(g, w, a, b, y0, y1, br=.13):
    """cremefarbenes Putzfeld mit gemaltem rotem Rahmen"""
    q = [(a, y0), (a, y1), (b, y1), (b, y0)]
    g.sweep('PiRot', q, [(br, 0), (br, .012), (0, .012), (0, 0)], w=w, plane='v', closed=True, age=.3, ash=0)


def parkfront(g):
    w = Wand([(-XM, ZV), (XM, ZV)])
    s = lambda x: x + XM
    ops = []
    aussen, mitte = ('PiFasche', .13), ('PiFasche', .20)
    for x in (-11.05, -8.4, -3.7, 0, 3.7, 8.4, 11.05):
        m = abs(x) < 5
        ops.append(fenster(g, w, s(x), 1.56 if x == 0 else 1.32 if m else 1.22, PO + .06, 7.18 if m else 7.34, 'seg' if m else 'rect', .24 if m else None, mitte if m else aussen, laden='zu', rows=4, bank=False))
        if abs(x) > 11:
            ops.append(fenster(g, w, s(x), 1.15, BO + .02, 10.82, fasche=aussen, laden='zu', rows=3, bank=False))
        else:
            r = x == 0
            ops.append(fenster(g, w, s(x), 1.75 if r else 1.35 if m else 1.25, 9.35, 10.72 if r else 10.82, 'seg' if r else 'rect', .28 if r else None, mitte if m else aussen, rows=2, cols=3 if r else 2))
    lochwand(g, w, 0, w.L, PO - .2, 11.4, ops, mat='PiCreme', age=.3, ash=0)
    for x, b in ((12.72, .62), (9.73, .56), (7.05, .60)):
        for q in (-1, 1):
            for y0, y1 in ((PO, 7.45), (BO, 11.18)):
                g.box(w, s(q * x) - b / 2, s(q * x) + b / 2, y0, y1, 0, .03, 'PiOrangeNut', faces='flr', age=.3, ash=0)
                nuten(g, w, s(q * x) - b / 2, s(q * x) + b / 2, y0, y1, .03)
    if not lmlib.FLACH:
        for a, b in ((-6.28, -4.95), (-2.72, -1.32), (1.32, 2.72), (4.95, 6.28)):
            rahmenfeld(g, w, s(a), s(b), PO + .75, 7.3)
            rahmenfeld(g, w, s(a), s(b), 9.3, 10.85)
    M.balkon(g)


def parkpodest(g):
    """flaches Podest vor Mittelbau und Pavillons, in der Mitte vier breite Stufen zwischen zwei Laternen, schmale vor den Türen der Pavillons"""
    R = [(-PODEST, ZP), (PODEST, ZP), (PODEST, ZV), (XZ, ZV), (XZ, ZZ), (XM, ZZ), (XM, ZV), (-XM, ZV), (-XM, ZZ), (-XZ, ZZ), (-XZ, ZV), (-PODEST, ZV)]
    w = Wand([(-PODEST, ZV), (-PODEST, ZP), (PODEST, ZP), (PODEST, ZV)])
    g.rect(w, 0, w.L, YB - .5, PO - .13, 0, 'PiMauerDunkel', age=.5, ash=1)
    platte(g, R, PO - .16, PO, .08, mat='PiMauerDunkel')
    g.poly('PiPlatten', [(x, PO + .012, z) for x, z in R], n=(0, 1, 0), age=.55, ash=1)
    g.boden(R, PO + .012)
    B = 5.25
    for c, b in ((0, B), (-MP, 1.9), (MP, 1.9)):
        for i in range(1, 5):
            y, a = PO - .17 * i, .36 * i
            g.sweep('PiMauerDunkel', [(c - b, ZP), (c - b, ZP + a), (c + b, ZP + a), (c + b, ZP)], [(0, y - .20), (0, y - .05), (.03, y - .03), (.02, y), (0, y)], age=.45, ash=0)
            g.poly('PiMauerDunkel', [(c - b, y, ZP + a - .36), (c - b, y, ZP + a), (c + b, y, ZP + a), (c + b, y, ZP + a - .36)], n=(0, 1, 0), age=.45, ash=0)
        K = [(c - b, PO, ZP), (c + b, PO, ZP), (c + b, PO - .85, ZP + 1.8), (c - b, PO - .85, ZP + 1.8)]
        g.col += [K[0], K[1], K[2], K[0], K[2], K[3]]
    z = ZP - .08
    for q in (-1, 1):
        x = q * (B + .42)
        v = Wand([(x - 1, ZP - .22), (x + 1, ZP - .22)])
        g.pfosten(v, 1, .62, PO - .3, 1.45, .62, 0, 'PiMauerDunkel', age=.55)
        laterne(g, x, PO + 1.15, ZP - .22)
        for P in ([(q * (B + .75), z), (q * (MP - 1.9), z)], [(q * (MP + 1.9), z), (q * (PODEST - .08), z), (q * (PODEST - .08), ZV + .1)]):
            v = Wand(P if q > 0 else P[::-1])
            gelaender(g, v, 0, v.L, PO)


def esse(g, x, y, z, br, h):
    """schlichter Kaminkopf mit Blechdeckel"""
    b = br / 2
    E = [(x - b, z + b), (x + b, z + b), (x + b, z - b), (x - b, z - b)]
    g.sweep('PiHell', E, [(0, y - 1.4), (0, y + h - .12), (.05, y + h - .08), (.05, y + h)], closed=True, age=.4, ash=0)
    D = [(x - b - .14, z + b + .14), (x + b + .14, z + b + .14), (x + b + .14, z - b - .14), (x - b - .14, z - b - .14)]
    platte(g, D, y + h + .10, y + h + .17, .02, mat='BlechDunkel', unter=True)


def bau():
    g = Geo()
    g.raum = MUSEUM
    parkfront(g)
    M.portikus(g, 'PiOcker', True)
    M.gebaelk_garten(g)
    M.dach(g)
    parkpodest(g)
    M.gartenpodest(g)
    h = Geo()
    h.raum = MUSEUM
    M.gartenfront(h, True)
    dazu(g, h)
    spiegeln(g, h)
    for ost in (True, False):
        h = Geo()
        h.raum = MUSEUM
        M.zwischen(h, ost, 'zu', True)
        (dazu if ost else spiegeln)(g, h)
    for q in (-1, 1):                                            # Kamine auf dem First am Pavillondach, nur an diesem Bau
        esse(g, q * 17.8, 16.2, -8.22, .72, 1.25 if q > 0 else .55)
    parkkupfer(g)
    g.kol([(-XM, ZV), (XM, ZV), (XM, ZH), (-XM, ZH)], YB - .5, 12.6)
    for q in (-1, 1):
        g.kol([(q * XM, ZZ), (q * XZ, ZZ), (q * XZ, -12.33), (q * XM, -12.33)], YB - .5, 12.4)
    return kappen(entdoppeln(g), YB - .6)


def strahler():
    return [((x, 4.4, 1.0), 220) for x in (-10, -3.3, 3.3, 10)] + [((x, 4.3, -21.5), 260) for x in (-9.5, -3, 3, 9.5)]
