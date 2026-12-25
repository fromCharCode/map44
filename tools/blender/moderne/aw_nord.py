"""Westseite des Altmarkts, nördliches Haus: vom Anschluss an Altmarkt 25 über den Knick bis zur Fuge südlich des zweiten Portaljochs."""
from awlib import *

MITTE = (462.0, 97.0)
INFO = info('aw_nord.glb', MITTE, ao_weite=3.0, teilhoehe=9.0, notes='Bogenfront, Terrasse und Wohngeschosse nach drei ausgerichteten Fotos, Höhen nach Laserdaten; Läden, Reliefs und Hofseite angenommen')
S0 = 62.30                                                                           # Fuge zum mittleren Haus
Z = Zug(S0, LB + LA)
P1 = (WA, -.95, 4.90, .90, TP)                                                       # Portaljoch am Knick
P2 = (WB, 81.70, 87.00, .88, TP)
C1, C2 = 2.00, 84.35
A1 = [64.80, 68.50, 72.22, 75.94, 79.65]
A2 = [89.15, 92.87, 96.59, 100.31, 104.03, 107.75, 111.47, 115.19, 118.90]
A3 = [6.75, 10.47, 14.19, 17.91, 21.63]
REIHEN = [(WB, 63.20, 81.70, A1), (WB, 87.00, LB - .95, A2), (WA, 4.90, LA, A3)]
# Läden: Art, Schriftzug, Tür
LAEDEN = [
    [('mode', None, 0), ('mode', 'MODE', 0), ('mode', None, 1), ('waren', 'SCHUHE', 0), ('waren', None, 1)],
    [('buch', 'BÜCHER', 0), ('buch', None, 1), ('buch', 'BÜCHER', 0), ('waren', None, 0), ('waren', 'OPTIK', 1), ('waren', None, 0), ('mode', 'SPORT', 0), ('mode', None, 1), ('mode', 'SPORT', 0)],
    [('waren', 'TECHNIK', 0), ('waren', None, 1), ('cafe', None, 0), ('cafe', 'KAFFEE', 1), ('cafe', None, 0)],
]


def mitten(A):
    return [(a + b) / 2 for a, b in zip(A[:-1], A[1:])]


def bau():
    g = Geo()
    LAMPEN.clear()
    # ---- Bogenfront und Gang
    for (w, a, b, A), L in zip(REIHEN, LAEDEN):
        M = mitten(A)
        bogenreihe(g, w, a, b, A)
        fensterpaare(g, w, a, b, A)
        for s in M:
            lisene(g, w, s)
        terrassengitter(g, w, a, b, M)
        ladenfront(g, w, a, b if b > 120.9 or b < 100 else LB - .42, A, L)               # am Knick bis an die Wand des Portaljochs
        terrassengruen(g, w, a, b, M, len(A))
        gangdecke(g, w, a, b, M + [a + .2, b - .2], A)
    kasten(g, WB, S0, 63.20, -.6, GU + .02, 0, .14, 'ASandstein', 'flr', **ST)       # breiter Pfeiler an der Hausfuge
    kasten(g, WB, S0, 63.20, GU + .17, GO + .02, 0, .14, 'ASandstein', 'flr', **ST)
    felder(g, WB, S0, 63.20, 5.5, TERR, [], 0, 'ASandstein')
    v = Wand([WB.xz(63.20, TW), WB.xz(S0, TW)])
    g.rect(v, 0, v.L, -.6, DECKE, 0, 'ASandstein', **ST)
    kasten(g, WB, S0, 63.22, TERR - .02, 11.55, -.44, .16, 'ASimsDunkel', 'flrt', **ST)
    querwand(g, WB, S0 + .25)
    querwand(g, WA, LA - .25)
    portaljoch(g, P1[0], P1[1], P1[2], C1, saat=3, knick=.12)
    portaljoch(g, P2[0], P2[1], P2[2], C2, pw=.88, saat=4)
    if lmlib.FLACH:
        for w, a, b in ((WB, P2[1], P2[2]), (WA, P1[1], P1[2])):
            g.rect(w, a, b, U, 5.1, TG, 'ADunkel', **N0)
    else:
        for w, a, b, c in ((WB, P2[1], P2[2], C2), (WA, naht(TW)[1], P1[2], C1)):
            gangdecke(g, w, a, b, [], [c])
    F = frontpfad(Z, [P2, P1])
    g.sweep('ASims', F, GURT_W, **EIS)
    g.sweep('ASims', F, TERR_W, **EIS)
    g.sweep('ALeiste', F, [(.33, GO + .34), (.36, GO + .34), (.36, GO + .39), (-.02, GO + .42)], **N0)
    gangboden(g, Z, S0, Z.s1)
    flaechenpolygon(g, Z, S0, Z.s1, TW, TG, DECKE, 'APutzHell', oben=False)
    flaechenpolygon(g, Z, S0, Z.s1, .02, TD, TERR + .005, 'GPlatten')
    for w, a, b in ((WB, P2[1], P2[2]), (WA, P1[1], P1[2])):
        g.poly('GPlatten', [f3(w, a, TP, TERR + .006), f3(w, b, TP, TERR + .006), f3(w, b, 0, TERR + .006), f3(w, a, 0, TERR + .006)], n=(0, 1, 0), **ST)
    schirm(g, WB, 95.6, offen=False)
    schirm(g, WB, 115.9)
    schirm(g, WB, 72.6)
    # ---- Wohngeschosse
    kb, ka = naht(TD)
    hb = 1.75
    putzwand(g, WB, S0, C2 - hb, A1, zier=(75.94,))
    putzwand(g, WB, C2 + hb, kb, A2, zier=(89.15, 100.31, 118.90))
    putzwand(g, WA, ka, C1 - hb, [])
    putzwand(g, WA, C1 + hb, LA, A3, zier=(14.19,))
    erkerturm(g, WB, C2, saat=11)
    erkerturm(g, WA, C1, saat=21)
    D = [(S0, TD)]
    for c in (C2, LB + C1):
        D += [(c - hb, TD), (c - hb, TD + 1.0), (c + hb, TD + 1.0), (c + hb, TD)]
    D.append((Z.s1, TD))
    # der nördliche Erker liegt schon hinter dem Knick, der Punkt davor auf der südlichen Flucht
    K = Z.pfad(D[:5]) + [tuple(WB.xz(kb, TD))] + [tuple(WA.xz(s - LB, d)) for s, d in D[5:]]
    g.sweep('ASims', K, HAUPT, **EIS)
    g.sweep('ALeiste', K, [(.41, 23.84), (.44, 23.84), (.44, 23.90), (.05, 23.93)], **N0)
    for w, a, b, A in ((WB, S0, C2 - hb, A1), (WB, C2 + hb, kb, A2), (WA, C1 + hb, LA, A3)):
        attikabruestung(g, w, a, b, sorted(mitten(A) + [a + .34, b - .34]))
    attikabruestung(g, WA, ka, C1 - hb, [])
    flaechenpolygon(g, Z, S0, Z.s1, TD + .1, TA, 23.885, 'GKies')
    kb2, ka2 = naht(TA)
    attika(g, WB, S0, kb2, A1 + [C2] + A2, einzeln=(C2, 104.03))
    attika(g, WA, ka2, LA, [C1] + A3, einzeln=(C1,))
    # ---- Dach
    dachflaeche(g, Z, S0, Z.s1)
    for s in (64.6, 74.0, 94.6, 103.9, 113.35):
        gaube(g, WB, s)
    gaube(g, WA, 12.3)
    for w, s in ((WB, 66.4), (WB, 77.8), (WB, 90.7), (WB, 102.2), (WB, 113.3), (WA, 10.5)):
        if not lmlib.FLACH:
            gaube(g, w, s, True)
    steingaube(g, WB, C2)
    steingaube(g, WA, C1)
    for w, s in ((WB, 70.0), (WB, 81.0), (WB, 98.0), (WB, 110.0), (WA, 6.0), (WA, 17.0)):
        luefter(g, w, s)
    # ---- Rück- und Stirnseiten
    rueckseite(g, Z, S0, Z.s1, A1 + [C2] + A2 + [LB + q for q in [C1] + A3], [(S0, 84.5, 5.5), (84.5, 98.4, 11.4), (98.4, 113.0, 5.5), (113.0, LB + .2, 10.3), (LB + 1.3, LB + LA, 5.5)])
    stirnwand(g, WA, LA, True)
    stirnwand(g, WB, S0, False)
    S = [q for A in (A1, A2) for q in mitten(A)] + [LB + q for q in mitten(A3)] + [S0 + .45, 63.35, LB + LA - .26]
    kollision(g, Z, S0, Z.s1, S, [(*P2, C2, 1.42), (*P1, C1, 1.42)], [(WB, C2, hb, 1.0), (WA, C1, hb, 1.0)])
    return an_ort(g, MITTE)


def strahler():
    return lampen_ort(LAMPEN, MITTE)
