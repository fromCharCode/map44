"""Altmarkt-Galerie, Nordteil Ost an der Wilsdruffer Straße (2011) bis zur Terrasse vor Block A. Quellen in aglib.py.

Die Straßenfront ist aus drei Fotos vom 18.10.2012 entzerrt (Raster 1 m): Putzstück mit Sandsteinsockel s 0 bis 30, Steinstück mit
Haupteingang s 30 bis 106,7. Dächer nach Laserdaten. Angenommen: Hofseiten, Südseite über der Terrasse, Ostseite am Herbert-Wehner-Platz
(rote Putzflächen über Steinsockel sind auf dem Foto von 2022 nur im Anschnitt zu sehen).
"""
import pflanzen
from aglib import *

MITTE = (398.0, 42.0)
INFO = info('ag_no.glb', MITTE, ao_weite=3.5, teilhoehe=9.0, notes='Straßenfront nach entzerrten Fotos, Dächer nach Laserdaten, Hofseiten angenommen')
R = Riss((453.27, 28.61), (349.51, 3.74))
LAMPEN = []
O = 23.40

FENSTER4 = [(2.3, 3.5), (4.8, 6.1), (7.2, 8.5), (9.4, 10.6), (11.8, 13.1), (14.7, 16.7), (17.2, 18.6), (20.9, 22.3), (22.6, 23.4), (24.2, 24.9), (25.4, 27.4), (28.0, 28.8)]
FENSTER3 = [(1.1, 2.4), (2.8, 3.5), (5.4, 6.7), (7.1, 7.8), (8.0, 8.7), (9.8, 11.1), (12.1, 13.4), (14.4, 15.7), (16.0, 17.4), (17.6, 18.3), (18.6, 19.2), (20.4, 21.7), (22.1, 22.8), (24.9, 25.5), (26.0, 28.1)]
ATTIKA = [(1.4, 2.7), (4.3, 5.6), (6.8, 8.1), (8.6, 9.9), (11.6, 12.9), (13.8, 15.1), (16.4, 18.4), (19.0, 19.7), (20.0, 20.6), (21.9, 22.6), (23.1, 23.7), (24.4, 25.7), (26.9, 27.6)]
ACHSEN = [43.5, 48.4, 53.3, 59.6, 65.9, 70.8, 75.7, 80.6, 85.5, 90.4, 95.3]


def haupteingang(f, s0, s1, oben=8.30, tief=3.1):
    """zurückgesetzter Eingang mit schrägen Steinwangen, darüber ein fünfteiliger Glaskasten"""
    g, w, u = f.g, f.w, f.boden
    f.ops.append((s0, s1, u - .4, oben))
    a, b = s0 + .62, s1 - .62
    for p, q in ((w.xz(s0, 0), w.xz(a, -tief)), (w.xz(b, -tief), w.xz(s1, 0))):
        v = Wand([p, q])
        g.rect(v, 0, v.L, u - .4, oben, 0, 'GStein', age=.35, ash=0)
    r3 = lambda s, d, y: (w.xz(s, d)[0], y, w.xz(s, d)[1])
    g.poly('GSoffitW', [r3(s0, 0, oben), r3(s1, 0, oben), r3(b, -tief, oben), r3(a, -tief, oben)], n=(0, -1, 0), **N0)
    g.poly('GGranit', [r3(s0, 0, u + .01), r3(s1, 0, u + .01), r3(b, -tief, u + .01), r3(a, -tief, u + .01)], n=(0, 1, 0), **N0)
    d, ri = -tief, f.ri
    if lmlib.GROB:
        g.scheibe_raum(w, a, b, u, oben, d, 4)
    else:
        S = [a, a + 1.05, a + 2.0, a + 4.25, a + 6.5, a + 7.35, a + 8.30, b]
        Y = [u + 2.95, u + 4.95, u + 5.95, oben]
        for s in S:
            kasten(g, w, s - .04, s + .04, u, oben, d - .08, d + .06, 'GMetallH', 'flr')
        for y in Y:
            kasten(g, w, a, b, y - .04, y + .04, d - .08, d + .06, 'GMetallH', 'ftb')
        for i, (p, q) in enumerate(zip(S[:-1], S[1:])):
            for v0, v1 in zip(Y[:-1], Y[1:]):
                g.scheibe_klar(w, p + .04, q - .04, v0 + .04, v1 - .04, d, ri)
            if i in (2, 3, 6):                                                      # Doppeltüren
                m = (p + q) / 2
                for x0, x1 in ((p + .04, m), (m, q - .04)):
                    for r in ((x0, x0 + .06, u, Y[0]), (x1 - .06, x1, u, Y[0]), (x0, x1, u + .01, u + .13), (x0, x1, Y[0] - .14, Y[0] - .04)):
                        kasten(g, w, *r, d - .04, d + .03, 'GMetallH')
                    g.scheibe_klar(w, x0 + .06, x1 - .06, u + .13, Y[0] - .14, d, ri)
                for x in (m - .13, m + .13):
                    P = w.xz(x, d + .09)
                    g.tube('GChrom', [(P[0], u + .7, P[1]), (P[0], u + 1.7, P[1])], .017, 6, **N0)
            else:
                g.scheibe_klar(w, p + .04, q - .04, u + .06, Y[0] - .04, d, ri)
        raumkasten(g, w, a, b, u + .02, u + 5.2, d - .1, d - 12.0, 'GIWand', 'GIBoden')
        raumkasten(g, w, a, b, u + 5.4, oben, d - .1, d - 6.0, 'GIWand', 'GIBoden')
        for s in (a + 2.2, (a + b) / 2, b - 2.2):
            f.lampe(s, u + 4.2, d - 3.0, 320.0)
            f.lampe(s, oben - .5, -1.4, 90.0)
            leuchte(g, *w.xz(s, -1.4), oben, .14, False, 'GILicht')
    n = 5
    br = (s1 - s0) / n
    q = random.Random(5)
    if lmlib.GROB:
        g.box(w, s0, s1, oben, 11.55, 0, 1.2, 'GGlasF', faces='flrtb', **N0)
    else:
        g.rect(w, s0, s1, oben, 11.55, .02, 'GIWandB', **N0)
        for i in range(n):
            f.schaukasten(s0 + br * i + .035, s0 + br * (i + 1) - .035, q, oben + .04, 11.51, 1.2)
        for i in range(n):
            f.lampe(s0 + br * (i + .5), 10.9, .7, 60.0)


def putzstueck(g):
    """östliches Stück: Sandsteinsockel mit fünf Läden, Putz mit unregelmäßigen Fenstern, zurückgesetztes Dachgeschoss"""
    f = R.front(g, (0, 0), (29.95, 0), boden=.44, top=9.0, mat='GSandstein', sockel='GSandstein', kappe=False)
    for i, a in enumerate((.1, 4.9, 9.8, 14.6, 19.6, 24.5)):
        b = a + 3.7
        f.laden(a, b, oben=8.10, tuer=a + .75, text=('OPTIK', 'KAFFEE', 'SCHMUCK', 'MODE', 'SCHUHE', 'TASCHEN')[i], farbe=('GSchriftWeiss', 'GSchriftWeiss', 'GSchriftRot')[i % 3], saat=110 + i)
    f.fertig()
    LAMPEN.extend(f.lampen)
    w = f.w
    g.sweep('GSandstein', [(0, 0), (29.95, 0)], [(0, 9.0), (.05, 9.0), (.05, 9.28), (.10, 9.34), (.10, 9.56), (.17, 9.64), (.17, 9.80), (0, 9.90)], w=w, smooth=False, age=.4, ash=0)
    f = R.front(g, (0, 0), (29.95, 0), top=19.80, mat='GPutzLila', kappe=False)
    for a, b in FENSTER4:
        fenster_n(f, a, b, 15.45, 18.0, 0)
    for a, b in FENSTER3:
        fenster_n(f, a, b, 10.5, 13.6, 0)
    f.fertig(u=9.90)
    g.sweep('GMetall', [(0, 0), (29.95, 0)], [(0, 19.78), (.05, 19.78), (.05, 19.98), (-.22, 19.98), (-.22, 19.80)], w=w, smooth=False, **N0)
    gelaender_n(g, w, .1, 28.4, 19.98, -.10, .95)
    R.decke(g, 'GDeck', [(0, .1), (30, .1), (30, 1.45), (0, 1.45)], 19.82)
    f = R.front(g, (0, 1.4), (28.6, 1.4), top=22.65, mat='GPutzLila')
    for a, b in ATTIKA:
        fenster_n(f, a, b, 20.05, 22.15, 0)
    f.fertig(u=19.75)
    f = R.front(g, (28.6, 14.0), (28.6, 0), top=O, mat='GStein')                       # Steinflanke des großen Hauses
    f.fertig(u=19.75)


def steinstueck(g):
    f = R.front(g, (0, 0), (R.L, 0), boden=.20, top=O, sockel='GStein')
    f.streifen(31.05, 34.40, 'r', oben=18.05, segel=False)
    f.streifen(102.30, 105.65, 'l', oben=18.05, segel=False)
    for a, b in ((31.05, 34.40), (102.30, 105.65)):
        fenster_n(f, a, b, 19.95, 22.05, 0, tief=TIEF, laib='GMetall')
        f.segel(a - .1, b + .1, P=P_ECKE, lichter=2)
    tuerfeld(f, 37.4, 39.8, 4.9)
    tuerfeld(f, 97.3, 99.6, 4.9)
    for i, (a, b, t) in enumerate(((44.5, 52.8, 46.0), (66.9, 75.6, 73.6), (76.9, 85.5, 78.4), (86.8, 94.8, 92.6))):
        f.laden(a, b, oben=7.95, tuer=t, text=('BÜCHER', 'MODE', 'SPORT', 'SCHUHE')[i], farbe=('GSchriftWeiss', 'GSchriftRot', 'GSchriftWeiss', 'GSchriftOrange')[i], saat=120 + i)
    haupteingang(f, 53.85, 65.55)
    fenster_n(f, 40.6, 42.9, 15.45, 18.0, 3)
    for a, b in zip(ACHSEN[:-1], ACHSEN[1:]):
        e = .45 if b - a < 5.5 else .35
        fenster_n(f, a + e, b - e, 15.45, 18.05, 3)
    fenster_n(f, 97.0, 99.3, 15.45, 18.0, 3)
    loggia_n(f, ACHSEN)
    schreibfeld(g, f.w, 35.9, 40.3, [13.35, 12.05, 10.8], ['MODE', 'SPORT', 'TECHNIK'], ['GSchriftWeiss', 'GSchriftOrange', 'GSchriftWeiss'])
    if not lmlib.FLACH:
        for y in (12.85, 13.15):
            rohr(g, f.w, 54.6, 64.8, y, .14, .02, segs=5) if not lmlib.GROB else None
        galerie_schrift(g, f.w, 59.7, 12.6, 1.35, .20, zeilen=('Altmarkt-Galerie',))
    f.fertig(29.95)
    LAMPEN.extend(f.lampen)


def tuerfeld(f, s0, s1, o):
    """zweiflügelige Tür mit Oberlicht in der Steinwand"""
    g, w, u = f.g, f.w, f.boden
    f.rahmen(s0, s1, u, o)
    if lmlib.GROB:
        g.scheibe_raum(w, s0, s1, u, o, -TIEF, 2)
        return
    for s in (s0 + .04, s1 - .04):
        f.leiste(s - .04, s + .04, u, o, faces='flr')
    f.leiste(s0, s1, o - .07, o, faces='fb')
    f.tuer((s0 + s1) / 2, u, s0 + .08, s1 - .08, o - .07, br=s1 - s0 - .16, h=2.5)
    raumkasten(g, w, s0, s1, u + .02, o, -TIEF - .1, -4.0)
    f.lampe((s0 + s1) / 2, 3.4, -2.0, 90.0)


def hofwand(g, a, b, u, o, Y, br=1.5, weite=3.4, mat='GPutzHell', raum=0, kappe=True):
    """verputzte Hofseite mit gleichmäßigen Fenstern"""
    f = R.front(g, a, b, top=o, mat=mat, kappe=kappe)
    n = int((f.L - 1.6) / weite)
    if not lmlib.FLACH:
        for y0, y1 in Y:
            for i in range(n):
                s = f.L / 2 + (i - (n - 1) / 2) * weite
                fenster_n(f, s - br / 2, s + br / 2, y0, y1, raum, saat=i)
    f.fertig(u=u)
    return f


def rotwand(g, a, b, u, o, stein, tor=None):
    """rote Putzfläche über einem Steinsockel mit Blechabdeckung"""
    f = R.front(g, a, b, boden=.4, top=stein, fuss=u, kappe=False)
    if tor:
        for s0, s1, h, m in tor:
            f.rahmen(s0, s1, .4, h, .25)
            g.rect(f.w, s0, s1, .4, h, -.25, m, **N0)
    f.fertig()
    w = f.w
    g.sweep('GKappe', [(0, 0), (w.L, 0)], [(0, stein - .02), (.05, stein - .02), (.05, stein + .06), (0, stein + .10)], w=w, smooth=False, **N0)
    f = R.front(g, a, b, top=o, mat='GPutzRot')
    f.fertig(u=stein)
    return f


def bau():
    g = Geo()
    LAMPEN.clear()
    putzstueck(g)
    steinstueck(g)
    # Platzseite: Flachbau mit roter Wand, Ostflügel, Terrasse
    rotwand(g, (5.03, 39.36), (5.03, 22.33), -.6, 11.3, 4.65)
    f = rotwand(g, (29.06, 39.37), (5.03, 39.36), -.6, 11.3, 4.65, tor=((14.6, 18.2, 3.5, 'GTorGrau'), (20.0, 21.2, 2.75, 'GTorGrau')))
    f = R.front(g, (5.03, 22.33), (-.72, 22.33), boden=.4, top=O, mat='GPutzLila', sockel='GSandstein')
    for y0, y1 in ((7.0, 9.0), (10.5, 13.0), (15.45, 18.0)):
        fenster_n(f, 1.2, 2.6, y0, y1, 0)
        fenster_n(f, 3.4, 4.7, y0, y1, 0)
    f.fertig()
    f = R.front(g, (5.03, 16.2), (5.03, 22.33), top=O, mat='GPutzHell')
    f.fertig(u=10.8)
    rotwand(g, (29.07, 50.58), (29.07, 39.37), -.6, 20.05, 4.65)
    rotwand(g, (31.28, 50.59), (29.07, 50.58), -.6, 20.05, 4.65)
    rotwand(g, (31.27, 61.10), (31.27, 50.59), -.6, 15.9, 4.65)
    # Scheffelgasse: rote Wände rechts des Galerieeingangs über höherem Steinsockel
    rotwand(g, (R.L, 47.82), (R.L, 50.59), -.6, 20.05, 8.6)
    rotwand(g, (R.L, 50.59), (101.17, 50.58), -.6, 20.05, 8.6)
    rotwand(g, (101.17, 50.58), (101.17, 61.1), -.6, 15.9, 8.6)
    hofwand(g, (29.07, 39.37), (29.07, 16.2), 10.8, 20.05, ((12.4, 14.4), (16.2, 18.4)))
    hofwand(g, (29.06, 16.2), (5.03, 16.2), 10.8, O, ((12.0, 14.2), (15.6, 17.8), (19.2, 21.4)))
    # Dachhof und Terrasse, 15,8 m
    hofwand(g, (93.4, 16.2), (43.4, 16.2), 15.7, O, ((16.3, 18.5), (19.8, 21.9)))
    hofwand(g, (43.4, 16.2), (43.4, 36.0), 15.7, 20.05, ((16.5, 18.7),))
    hofwand(g, (93.4, 36.0), (93.4, 16.2), 15.7, 20.05, ((16.5, 18.7),))
    hofwand(g, (43.4, 36.0), (93.4, 36.0), 15.7, 20.05, ((16.5, 18.7),))
    hofwand(g, (101.17, 50.6), (31.28, 50.6), 15.7, 20.05, ((16.4, 18.9),), br=2.4, weite=3.6)
    hofwand(g, (R.L, 14.2), (R.L, 47.8), 10.7, 20.05, ((12.4, 14.4), (16.2, 18.4)))
    for a, b, u in (((43.4, 16.2), (29.06, 16.2), 19.9), ((R.L, 16.2), (93.4, 16.2), 19.9)):
        f = R.front(g, a, b, top=O, mat='GPutzHell')
        f.fertig(u=u)
    f = R.front(g, (R.L, 0), (R.L, 16.2), boden=.05, top=O)                          # Westgiebel neben dem Zwischenbau
    f.fertig()
    R.decke(g, 'GGruendach', [(43.4, 16.2), (93.4, 16.2), (93.4, 36.0), (43.4, 36.0)], 15.85)
    R.decke(g, 'GPlatten', [(31.2, 50.5), (101.2, 50.5), (101.2, 62.5), (31.2, 62.5)], 15.78)
    R.decke(g, 'GGruendach', [(5.0, 16.1), (29.1, 16.1), (29.1, 39.3), (5.0, 39.3)], 10.90)
    R.decke(g, 'GRinne', [(-.7, 16.0), (5.0, 16.0), (5.0, 22.3), (-.7, 22.3)], O - .05)
    # Dächer
    q3 = lambda s, d, y: (R.p(s, d)[0], y, R.p(s, d)[1])                             # Oststück: Traufe vorn auf dem Dachgeschoss, hinten höher
    A, B = q3(6.5, 7.6, 25.75), q3(22.0, 7.6, 25.75)
    E = [q3(.5, 1.42, 22.68), q3(28.5, 1.42, 22.68), q3(28.5, 13.8, 23.38), q3(.5, 13.8, 23.38)]
    for p in ((E[0], E[1], B, A), (E[2], E[3], A, B), (E[3], E[0], A, A), (E[1], E[2], B, B)):
        schraege(g, 'GZiegel', p)
    if not lmlib.GROB:
        for p, q in ((A, B), (E[0], A), (E[3], A), (E[1], B), (E[2], B)):
            g.tube('GFirst', [(p[0], p[1] + .02, p[2]), (q[0], q[1] + .02, q[2])], .10, 6, **N0)
    R.decke(g, 'GRinne', [(0, 13.8), (28.6, 13.8), (28.6, 16.2), (0, 16.2)], 23.37)
    R.decke(g, 'GRinne', [(28.55, .1), (31.0, .1), (31.0, 16.1), (28.55, 16.1)], O - .04)
    R.dach(g, 30.9, R.L, 0, 16.2, O, 26.25, 2.0, 2.9)
    R.dach(g, 29.1, 43.4, 14.0, 50.6, 20.05, 22.75, 1.5, 1.5, (False, True))
    R.dach(g, 93.4, R.L, 14.0, 50.6, 20.05, 22.75, 1.0, 1.5, (False, True))
    R.dach(g, 34.45, 101.85, 36.0, 50.6, 20.05, 22.75, 1.8, 1.5, (False, False))     # Hüften und Kehlen liegen in einer Ebene mit den Flügeln
    if not lmlib.GROB:                                                               # Pflanzbeete und Lüfter im Dachhof
        r = random.Random(3)
        for i in range(9):
            s = 66.5 + 3.0 * i
            c = R.p(s, 18.6 + r.uniform(-.3, .3))
            g.lathe('GKuebel', c, [(.75, 15.85), (.85, 16.45), (.78, 16.45), (0, 16.42)], 14, **N0)
            pflanzen.setze('strauch_a', c[0], 16.38, c[1], r.uniform(1.4, 1.9), r.uniform(.8, 1.0))
        for s, d in ((52, 24), (60, 30), (72, 27), (84, 31), (12, 28), (20, 33)):
            y = 15.85 if s > 40 else 10.9
            c = R.p(s, d)
            g.lathe('GKappe', c, [(.6, y), (.6, y + .9), (0, y + 1.1)], 16, **N0)
    # Kollision: Umriss mit der offenen Eingangsnische
    P = [(0, 0), (53.85, 0), (54.47, 3.1), (64.93, 3.1), (65.55, 0), (R.L, 0), (R.L, 50.6), (101.17, 50.6), (101.17, 61.1), (31.27, 61.1), (31.27, 50.6), (29.07, 50.6), (29.07, 39.36), (5.03, 39.36), (5.03, 22.33), (0, 22.33)]
    g.kol([R.p(*q) for q in P], -1.0, 15.8)
    g.kol([R.p(*q) for q in ((0, 0), (R.L, 0), (R.L, 16.2), (0, 16.2))], 15.8, 23.4)
    return an_ort(g, MITTE)


def strahler():
    return lampen_ort(LAMPEN, MITTE)
