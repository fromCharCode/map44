"""Altmarkt-Galerie, Nordteil West am Postplatz (2011): Kopfbau mit zwei Türmen, Nordflügel, Ostflügel mit rotem Würfel, Ladenhof mit
schräg geschnittenem Oberlicht, Eingang Scheffelgasse und Zwischenbau zum Nordteil Ost. Quellen in aglib.py.

Nordfront und Westfront sind aus Fotos entzerrt (Fensterlagen s < 34 aus einem Schrägfoto geschätzt), Dächer und Oberlicht nach
Laserdaten, Scheffelgasse nach zwei Fotos. Angenommen: Verglasung des Zwischenbaus, Hofseiten, alle Innenräume, Südseite des Kopfbaus.
"""
from aglib import *

MITTE = (296.0, 14.0)
INFO = info('ag_nw.glb', MITTE, ao_weite=3.5, teilhoehe=9.0, notes='Nord- und Westfront nach entzerrten Fotos, Dächer nach Laserdaten, Zwischenbau und Hofseiten angenommen')
Q = Riss((342.47, 2.06), (257.3, -18.35))
LAMPEN = []
L, T, O, B = 87.58, 33.64, 23.40, -.22

FENSTER4 = [(3.6, 4.5), (6.2, 7.2), (8.9, 10.0), (11.9, 12.8), (13.9, 14.9), (16.3, 18.1), (18.7, 19.6), (20.4, 21.5), (21.7, 22.7), (22.9, 23.9), (24.9, 25.9), (27.0, 27.8),
            (28.0, 28.8), (30.4, 31.6), (33.2, 34.1), (34.9, 35.7), (36.3, 37.1), (38.5, 39.9), (40.7, 43.1), (44.2, 46.6), (53.6, 55.1), (59.7, 60.5), (60.7, 61.5), (62.0, 62.7),
            (63.0, 63.8), (65.1, 66.5), (68.0, 69.4), (70.0, 71.4), (71.8, 73.2)]
FENSTER3 = [(12.9, 14.0), (15.4, 16.3), (18.1, 19.0), (21.3, 22.1), (22.3, 23.1), (23.3, 24.1), (24.3, 25.0), (27.4, 28.5), (30.3, 31.4), (32.7, 33.8), (36.4, 37.0), (38.3, 39.1), (39.4, 40.1),
            (40.3, 41.2), (41.4, 42.2), (48.5, 50.0), (60.0, 61.4), (63.3, 64.7), (65.2, 66.6), (67.0, 68.4), (70.2, 71.6), (72.0, 73.4)]
LAEDEN = [(3.5, 9.4), (10.7, 14.8), (16.0, 20.2), (21.4, 25.4), (26.6, 30.0), (31.0, 34.9), (36.2, 40.7), (42.0, 46.3), (47.6, 51.9), (53.0, 57.6), (59.0, 62.7), (64.0, 68.6), (70.0, 74.2)]


def ecke(g, f1, f2, y0, y1, band, sued=False):
    """Eckfenster eines Turms: offene Loggia hinter dem Eckpfeiler, daneben bündige Glasflächen.
    f1 liegt auf der langen Seite (Nord oder Süd), f2 auf der Westfront; a und b sind die Abstände von der Ecke"""
    C, zb = (L, T if sued else 0.0), (-1.0 if sued else 1.0)
    P = lambda a, b: (C[0] - a, C[1] + zb * b)
    s1 = (lambda a: a) if sued else (lambda a: f1.L - a)                             # Ort auf der langen Front
    s2 = (lambda b: f2.L - b) if sued else (lambda b: b)
    au, bu = (1.38, 4.10) if sued else (1.38, 4.58), (1.09, 3.44) if sued else (1.25, 3.70)
    ende1, ende2 = (4.10 if sued else 11.48), (5.59 if sued else 5.80)
    d = .16
    for f, s, u, v in ((f1, s1, au[0], ende1), (f2, s2, bu[0], ende2)):
        a, b = sorted((s(u), s(v)))
        f.ops.append((a, b, y0, y1))
        kasten(g, f.w, a, b, y0 - .02, y0 + .34, -d, .02, 'GMetall', 'ftb')           # breite Sohlbank
        leibung(g, f.w, a, b, y0, y1, -d, 0, 'GProfil', 'lrt', **N0)
    Y = [y0 + .34, 17.10, 18.58, 19.05, 19.60, y1] if band else [y0 + .34, y0 + 1.35, y1]
    blau = (2, 3) if band else ()
    # bündige Glasfläche der Westfront
    a, b = sorted((s2(bu[1]), s2(ende2)))
    glasfeld(g, f2.w, [a, b], [Y[0], *Y[2:]] if band else [Y[0], Y[-1]], -d, tuple(q - 1 for q in blau), 0)
    if not sued:                                                                     # Nordseite: Glasfläche mit drei Feldern, zurückgesetzter Balkon
        glasfeld(g, f1.w, [s1(9.08), s1(7.10), s1(5.70), s1(4.58)], Y, -d, blau, 0)
        a, b = s1(11.48), s1(9.08)
        for u, v in (((y0 + .34, 18.58), (19.60, y1)) if band else ((y0 + .34, y1),)):
            glasfeld(g, f1.w, [a, a + .8, b], [u, v - .55, v], -1.6, (), 0)
            wangen(g, f1.w, a, b, u - 1, u, -1.6, -.02, 'GDeck', 't', **N0)
            wangen(g, f1.w, a, b, v, v + 1, -1.6, -.02, 'GSoffit', 'b', **N0)
            wangen(g, f1.w, a - 1, a, u, v, -1.6, -d, 'GStein', 'r', age=.3, ash=0)
            wangen(g, f1.w, b, b + 1, u, v, -1.6, -d, 'GMetallH', 'l', **N0)
            gelaender_n(g, f1.w, a, b, u, d=-.10, h=1.0)
        if band:
            kasten(g, f1.w, a, b, 18.58, 19.60, -.25, -.04, 'GBruest', 'ftb')
    # Loggia: Boden, Decke, innere Glaswände, Innenseiten des Pfeilers
    F = [P(au[0], .02), P(au[1], .02), P(au[1], bu[1]), P(.02, bu[1]), P(.02, bu[0]), P(au[0], bu[0])]
    Q.decke(g, 'GDeck', F, y0 + .34)
    Q.decke(g, 'GSoffit', F, y1, oben=False)
    paare = [(P(au[1], 0), P(au[1], bu[1])), (P(au[1], bu[1]), P(0, bu[1])), (P(0, bu[0]), P(au[0], bu[0])), (P(au[0], bu[0]), P(au[0], 0))]
    if sued:
        paare = [(b, a) for a, b in paare]
    for i, (a, b) in enumerate(paare):
        v = Q.wand(a, b)
        if i < 2:
            glasfeld(g, v, [0, v.L * .5, v.L], Y, 0, blau, 0)
        else:
            g.rect(v, 0, v.L, y0 + .3, y1, 0, 'GStein', age=.3, ash=0)
    for f, s, e in ((f1, s1, au), (f2, s2, bu)):
        a, b = sorted((s(e[0]), s(e[1])))
        if not lmlib.GROB:
            glasfeld(g, f.w, [a, b], [y0 + .40, y0 + 1.42], -.09, (), 0, offen=(0,), mat='GChrom', r=.018)
        kasten(g, f.w, a if s(1) > s(0) else a - .0, b, y1 - .06, y1, -d, .02, 'GProfil', 'fb')


def kopfbau(g):
    """Westfront am Postplatz: zwei Steintürme, dazwischen die verglaste Fuge mit dem Haupteingang"""
    f1 = Q.front(g, (L, 0), (L, 12.6), boden=-.38, top=O, fuss=-1.8, sockel='GStein')
    f2 = Q.front(g, (L, 21.0), (L, T), boden=-.38, top=O, fuss=-1.8, sockel='GStein')
    fs = Q.front(g, (L, T), (82.95, T), boden=-.38, top=O, fuss=-1.8, sockel='GStein')
    f1.laden(7.2, 11.7, oben=8.55, tuer=8.4, text='FRISCHE', farbe='GSchriftRot', saat=201)
    f2.laden(1.4, 5.9, oben=8.70, tuer=2.6, text='MODE', farbe='GSchriftWeiss', saat=202)
    f2.laden(7.1, 11.6, oben=8.70, tuer=10.4, text='TEE', farbe='GSchriftOrange', saat=203)
    galerie_schrift(g, f1.w, 9.2, 19.45, .92, .20)
    schreibfeld(g, f2.w, 1.2, 5.6, [21.0, 19.75, 18.55, 17.3, 16.1], ['TECHNIK', 'HOTEL', 'SCHUHE', 'OPTIK', 'SPORT'], ['GSchriftOrange', 'GSchriftBlau', 'GSchriftWeiss', 'GSchriftRot', 'GSchriftOrange'])
    # Fuge
    tief = 2.70
    v1, v2 = Q.front(g, (L, 12.6), (L - tief, 12.6), boden=-.38, top=O, fuss=-1.8, sockel='GStein'), Q.front(g, (L - tief, 21.0), (L, 21.0), boden=-.38, top=O, fuss=-1.8, sockel='GStein')
    for v in (v1, v2):
        for y0, y1 in ((15.5, 22.0), (10.8, 14.3)):
            fenster_n(v, .9, 1.8, y0, y1, 0)
        v.fertig()
    m = Q.front(g, (L - tief, 12.6), (L - tief, 21.0), boden=-.30, top=O, fuss=-1.8, sockel='GStein')
    u = m.boden
    m.ops.append((.05, 8.35, u, 23.28))
    S = [.05, 1.10, 1.95, 4.20, 6.45, 7.30, 8.35]
    glasfeld(g, m.w, S, [8.75, 10.05, 11.70, 14.75, 15.50, 17.05, 18.70, 19.70, 20.90, 22.40, 23.28], -.10, (3, 6, 9), 1)
    glasfeld(g, m.w, S, [u, 3.05, 5.0, 6.2, 8.65], -.10, (), 4, offen=(0, 1, 2, 3), mat='GMetallH')
    kasten(g, m.w, .05, 8.35, 8.55, 8.80, -.3, .05, 'GMetall', 'ftb')
    if not lmlib.GROB:
        raumkasten(g, m.w, .05, 8.35, u + .02, 8.6, -.2, -14.0, 'GIWand', 'GIBoden')
        for i in range(3):
            for s in (1.8, 4.2, 6.6):
                m.lampe(s, 7.4, -2.5 - 4 * i, 260.0)
        for a, b in ((1.98, 4.17), (4.23, 6.42)):                                    # Doppeltüren
            for x in (a, (a + b) / 2, b):
                kasten(g, m.w, x - .05, x + .05, u, 2.5, -.12, -.03, 'GMetallH', 'flr')
            kasten(g, m.w, a, b, 2.42, 2.52, -.12, -.03, 'GMetallH', 'ftb')
            for x in (-.13, .13):
                p = m.w.xz((a + b) / 2 + x, .02)
                g.tube('GChrom', [(p[0], u + .7, p[1]), (p[0], u + 1.7, p[1])], .017, 6, **N0)
    galerie_schrift(g, m.w, 4.2, 5.35, .62, .06, zeilen=('Altmarkt Galerie',))
    m.fertig()
    # gläsernes Vordach zwischen den Türmen
    w = Wand([Q.p(L, 12.2), Q.p(L, 21.0)])
    wangen(g, w, 0, 8.8, 8.89, 8.92, -tief, 1.05, 'GGlasDach', 'tb', **N0)
    kasten(g, w, 0, 8.8, 8.80, 8.94, 1.05, 1.13, 'GMetall')
    if not lmlib.FLACH:
        for i in range(5):
            s = .3 + 8.2 * i / 4
            kasten(g, w, s - .04, s + .04, 8.68, 8.88, -tief, 1.05, 'GMetall', 'flrb')
        for s in (2.3, 4.4, 6.5):
            leuchte(g, *w.xz(s, -.8), 8.66, .10, False, 'GILicht') if not lmlib.GROB else None
    return f1, f2, fs


def arkade(g, f, fw):
    """offene Ecke im Erdgeschoss: Steinpfeiler, dahinter Laden und Café"""
    u, o, q = -.44, 8.45, 6.3
    s0 = L - 12.3
    for a, b in ((75.5, 80.2), (81.5, 86.3)):
        f.ops.append((a, b, u - .6, o))
    fw.ops.append((1.5, 5.85, u - .6, o))
    Q.decke(g, 'GSoffitW', [(s0, 0), (L, 0), (L, q), (s0, q)], o, oben=False)
    Q.decke(g, 'GPlatten', [(s0, 0), (L, 0), (L, q), (s0, q)], u + .01)
    N = dict(age=.3, ash=0)
    e = 1.3
    # Innenseiten und Laibungen der Pfeiler
    for a, b in (((80.2, 0), (80.2, e)), ((80.2, e), (81.5, e)), ((81.5, e), (81.5, 0)), ((86.3, 0), (86.3, 1.5)), ((86.3, 1.5), (L, 1.5)), ((s0 + .22, .6), (s0 + .22, 0)), ((L, 5.85), (L - .6, 5.85))):
        v = Q.wand(b, a)
        g.rect(v, 0, v.L, u - .6, o, 0, 'GStein', **N)
    i1 = Q.front(g, (s0, q), (L, q), boden=u, top=o, sockel='GStein', kappe=False)
    i1.laden(.4, 6.6, oben=7.9, tuer=5.4, text='CAFÉ' if 'É' in ABC else 'KAFFEE', farbe='GSchriftWeiss', saat=210)
    i1.fertig(u=u - .6)
    i2 = Q.front(g, (s0, 0), (s0, q), boden=u, top=o, sockel='GStein', kappe=False)
    tuerfeld_n(i2, 2.4, 4.6, 3.6)
    i2.fertig(u=u - .6)
    if not lmlib.GROB:
        for s in (77.8, 83.9):
            for d in (1.9, 4.4):
                leuchte(g, *Q.p(s, d), o, .13, False, 'GILicht')
                p = Q.p(s, d)
                LAMPEN.append(((p[0], o - .5, p[1]), 150.0))
    LAMPEN.extend(i1.lampen + i2.lampen)


def tuerfeld_n(f, s0, s1, o):
    g, w, u = f.g, f.w, f.boden
    f.rahmen(s0, s1, u, o)
    if lmlib.GROB:
        g.scheibe_raum(w, s0, s1, u, o, -TIEF, 2)
        return
    for s in (s0 + .04, s1 - .04):
        f.leiste(s - .04, s + .04, u, o, faces='flr')
    f.leiste(s0, s1, o - .07, o, faces='fb')
    f.tuer((s0 + s1) / 2, u, s0 + .08, s1 - .08, o - .07, br=s1 - s0 - .16, h=2.5)
    raumkasten(g, w, s0, s1, u + .02, o, -TIEF - .1, -3.6)
    f.lampe((s0 + s1) / 2, o - .7, -1.8, 80.0)


def nordfront(g):
    f = Q.front(g, (0, 0), (L, 0), boden=B, top=O, fuss=-1.8, sockel='GStein')
    for a, b in FENSTER4:
        fenster_n(f, a, b, 15.2, 18.05, 0)
    for a, b in FENSTER3:
        fenster_n(f, a, b, 10.7, 13.85, 0)
    # großes Fenster links mit Sprossenraster
    f.ops.append((6.2, 9.7, 10.5, 14.4))
    leibung(g, f.w, 6.2, 9.7, 10.5, 14.4, -.17, 0, 'GProfil', 'lrtb', **N0)
    glasfeld(g, f.w, [6.2, 7.37, 8.53, 9.7], [10.5, 11.45, 13.4, 14.4], -.17, (), 1)
    texte = ['BÜCHER', 'MODE', 'SCHUHE', 'OPTIK', 'KAFFEE', 'SCHMUCK', 'MODE', 'SPORT', 'TASCHEN', 'WÄSCHE', 'UHREN', 'MODE', 'TECHNIK']
    for i, (a, b) in enumerate(LAEDEN):
        t = [c if c in ABC else 'A' for c in texte[i]]
        f.laden(a, b, oben=8.35, tuer=a + (b - a) * (.28 if i % 2 else .74), text=''.join(t), farbe=('GSchriftWeiss', 'GSchriftRot', 'GSchriftWeiss', 'GSchriftOrange')[i % 4], saat=130 + i)
    dachband(f, 6.0, 43.05, [9.2, 14.6, 20.0, 25.5, 30.9, 36.3, 41.8])
    dachband(f, 59.1, 69.4, [64.3])
    f.ops.append((43.05, 59.1, 19.95, 22.0))
    leibung(g, f.w, 43.05, 59.1, 19.95, 22.0, -.12, 0, 'GMetallH', 'lrtb', **N0)
    glasfeld(g, f.w, list(np.linspace(43.05, 59.1, 15)), [19.95, 22.0], -.12, (), 1, mat='GMetallH')
    schreibfeld(g, f.w, 1.4, 5.8, [13.6, 12.1, 10.6], ['MODE', 'TECHNIK', 'SPORT'], ['GSchriftWeiss', 'GSchriftOrange', 'GSchriftWeiss'])
    return f


def zwischenbau(g):
    """zurückgesetzte Fuge zum Nordteil Ost: Glasfläche über einem Durchgang (Teilung angenommen)"""
    r = Q.front(g, (0, 2.74), (0, 0), boden=B + .2, top=O, fuss=-1.4, sockel='GStein')
    tuerfeld_n(r, .7, 1.9, 2.9)
    r.fertig()
    f = Q.front(g, (-7.24, 2.74), (0, 2.74), boden=B + .3, top=23.05, fuss=-1.4)
    f.ops.append((.25, 6.99, f.boden, 22.4))
    S = list(np.linspace(.25, 6.99, 6))
    glasfeld(g, f.w, S, [f.boden, 2.95, 4.20, 5.60, 8.6, 9.6, 13.7, 14.7, 18.0, 19.0, 22.4], -.15, (2, 4, 6, 8), 0)
    leibung(g, f.w, .25, 6.99, f.boden, 22.4, -.15, 0, 'GMetall', 'lrt', **N0)
    f.fertig()
    h = Q.front(g, (0, 14.0), (-7.24, 14.0), top=23.05, mat='GPutzHell')
    for y in (12.0, 15.6, 19.2):
        fenster_n(h, 1.6, 3.1, y, y + 2.2, 0)
        fenster_n(h, 4.1, 5.6, y, y + 2.2, 0, saat=1)
    h.fertig(u=10.8)
    Q.decke(g, 'GRinne', [(-7.24, 2.8), (0, 2.8), (0, 14.0), (-7.24, 14.0)], 23.03)
    LAMPEN.extend(r.lampen)


def scheffelgasse(g):
    """Südseite: Steinsockel, weißer Putz mit offenem Rahmen, roter Würfel, gläserner Galerieeingang"""
    f = Q.front(g, (57.57, 50.59), (0, 50.59), boden=-.1, top=6.0, fuss=-1.8, sockel='GStein', kappe=False)
    p = lambda s: 57.57 - s
    w = f.w
    for a, b, n in ((p(28.9), p(19.9), 6), (p(40.0), p(30.5), 5)):
        f.rahmen(a, b, f.boden, 3.9, .30)
        glasfeld(g, w, list(np.linspace(a, b, n + 1)), [f.boden + .15, 3.9], -.30, (), 4, offen=(0,))
        kasten(g, w, a, b, f.boden - .1, f.boden + .15, -.34, -.24, 'GMetall', 'ft')
        if not lmlib.GROB:
            raumkasten(g, w, a, b, f.boden + .15, 3.85, -.4, -5.0, 'GIWandG', 'GIBoden')
            for i in range(3):
                f.lampe(a + (b - a) * (i + .5) / 3, 3.2, -2.0, 150.0)
                puppe(g, w, a + (b - a) * (i + .4) / 3, -1.2, f.boden + .15, kleid=('GKleidB', 'GKleid', 'GKleidR')[i])
    f.rahmen(p(51.6), p(50.4), f.boden, 2.6, .20)
    g.rect(w, p(51.6), p(50.4), f.boden, 2.6, -.20, 'GTorGrau', **N0)
    f.boden = .45                                                                   # das Gelände steigt nach Osten um einen Meter
    for a, b in ((7.2, 9.4), (10.5, 12.7)):
        tuerfeld_n(f, p(b), p(a), 3.75)
    f.boden = -.1
    f.fertig()
    g.sweep('GKappe', [(0, 0), (w.L, 0)], [(0, 5.98), (.05, 5.98), (.05, 6.06), (0, 6.10)], w=w, smooth=False, **N0)
    LAMPEN.extend(f.lampen)
    # Putzwand mit offenem Rahmen, Öffnungen alle 4,9 m
    h = Q.front(g, (57.57, 50.59), (14.6, 50.59), top=15.30, mat='GPutzWeiss', kappe=False)
    for a, b, n in ((p(28.5), p(19.5), 6), (p(39.5), p(29.7), 6)):
        h.ops.append((a, b, 6.12, 8.65))
        leibung(g, w, a, b, 6.12, 8.65, -.17, 0, 'GProfil', 'lrtb', **N0)
        glasfeld(g, w, list(np.linspace(a, b, n + 1)), [6.12, 7.25, 8.65], -.17, (), 0)
    tief = .95
    for i in range(7):
        a, b = 9.07 + 4.9 * i, 9.07 + 4.9 * i + 4.2
        b = min(b, h.L - .02)
        h.ops.append((a, b, 10.6, 14.1))
        leibung(g, w, a, b, 10.6, 14.1, -tief, 0, 'GPutzWeiss', 'lrtb', **N0)
        if not lmlib.FLACH:                                                          # Rückseite des Rahmens
            v = Wand([w.xz(b, -tief), w.xz(a, -tief)])
    h.fertig(u=6.0)
    v = Q.wand((14.6, 50.59 - tief), (57.57, 50.59 - tief))
    schnitt(g, v, 0, v.L, 10.8, 15.30, [(v.L - o1, v.L - o0, y0, y1) for o0, o1, y0, y1 in h.ops if y0 > 10], 0, 'GPutzWeiss')
    kasten(g, w, 0, h.L, 15.28, 15.36, -tief - .05, .05, 'GKappe', 'flrtb')
    # roter Würfel, Südende des Ostflügels
    r = Q.front(g, (14.6, 50.59), (0, 50.59), top=20.05, mat='GPutzRot')
    schreibfeld(g, r.w, 9.0, 13.3, [12.7, 11.3, 9.9], ['HOTEL', 'KINO', 'SPORT'], ['GSchriftWeiss', 'GSchriftWeiss', 'GSchriftWeiss'])
    r.fertig(u=6.0)
    if not lmlib.GROB:
        for s in (4.3, 10.6):                                                        # Dehnfugen im Putz
            g.rect(r.w, s - .012, s + .012, 6.1, 19.9, .004, 'GTorGrau', **N0)
    for a, b in (((14.6, 47.0), (14.6, 50.59)), ):
        r = Q.front(g, a, b, top=20.05, mat='GPutzRot')
        r.fertig(u=10.8)
    Q.decke(g, 'GRinne', [(13.3, 47.0), (14.6, 47.0), (14.6, 50.59), (13.3, 50.59)], 20.02)
    r = Q.front(g, (13.4, 47.0), (14.6, 47.0), top=20.05, mat='GPutzRot')
    r.fertig(u=10.8)
    e = Q.front(g, (0, 50.59), (0, 47.81), boden=0.0, top=6.0, fuss=-1.4, sockel='GStein', kappe=False)
    e.fertig()
    g.sweep('GKappe', [(0, 0), (e.L, 0)], [(0, 5.98), (.05, 5.98), (.05, 6.06), (0, 6.10)], w=e.w, smooth=False, **N0)
    e = Q.front(g, (0, 50.59), (0, 47.81), top=20.05, mat='GPutzRot')
    e.fertig(u=6.0)
    # Galerieeingang
    m = Q.wand((0, 47.81), (-7.24, 47.81))
    S = [0, .95, 2.35, 4.90, 6.30, m.L]
    glasfeld(g, m, S, [.45, 3.15, 5.55, 6.45, 9.2, 12.0, 13.6, 15.25], 0, (2,), 1, offen=(0, 1), mat='GMetallDunkel', r=.045)
    g.rect(m, 0, m.L, -1.2, .45, .02, 'GSockel', **N0)
    kasten(g, m, 0, m.L, 15.20, 15.40, -.3, .12, 'GMetallDunkel')
    galerie_schrift(g, m, m.L / 2, 7.35, 1.05, .16)
    if not lmlib.GROB:
        raumkasten(g, m, 0, m.L, .47, 5.5, -.15, -12.0, 'GIWand', 'GIBoden')
        for d in (-2.5, -6.0, -9.5):
            for s in (1.8, 5.4):
                x = m.xz(s, d)
                LAMPEN.append(((x[0], 4.6, x[1]), 220.0))
        kasten(g, m, 2.35, 4.90, 2.62, 2.72, -.03, .06, 'GMetallH', 'ftb')           # Doppeltür
        for x in (2.40, 3.625, 4.85):
            kasten(g, m, x - .05, x + .05, .45, 2.70, -.03, .07, 'GMetallH', 'flr')
        for x in (3.49, 3.76):
            q = m.xz(x, .12)
            g.tube('GChrom', [(q[0], 1.15, q[1]), (q[0], 2.10, q[1])], .017, 6, **N0)
    q3 = lambda s, d, y: (Q.p(s, d)[0], y, Q.p(s, d)[1])
    n = 1 if lmlib.GROB else 6
    glas = 'GDachglasF'
    for i in range(n):                                                               # Glasdach hinter dem Eingang, fällt nach Norden
        s0, s1 = -7.24 + 7.24 * i / n, -7.24 + 7.24 * (i + 1) / n
        schraege(g, glas, [q3(s0 + .03, 42.4, 11.1), q3(s1 - .03, 42.4, 11.1), q3(s1 - .03, 47.7, 15.25), q3(s0 + .03, 47.7, 15.25)])
        if n > 1:
            g.tube('GMetallH', [q3(s0, 42.4, 11.16), q3(s0, 47.7, 15.31)], .05, 5, **N0)
    for (d0, y0), (d1, y1) in (((25.0, 12.4), (29.0, 13.7)), ((33.0, 12.4), (29.0, 13.7))):   # Glassattel über der Ladenstraße
        schraege(g, glas, [q3(-7.2, d0, y0), q3(-.05, d0, y0), q3(-.05, d1, y1), q3(-7.2, d1, y1)])
    for a, b in (((-.05, 33.0), (-7.2, 33.0)), ((-7.2, 25.0), (-.05, 25.0))):
        v = Q.wand(a, b)
        g.rect(v, 0, v.L, 10.8, 12.42, 0, 'GMetallH', **N0)


def oberlicht(g, c=(41.0, 28.3), r=9.0):
    """Zylinder mit schräger Glasscheibe über dem Ladenhof: Unterkante im Norden 13,3, im Süden 16,4 (Laserdaten)"""
    n = 20 if lmlib.FLACH else 32 if lmlib.GROB else 64
    y = lambda d: 14.85 + (d - c[1]) * .175
    A = np.linspace(0, 2 * math.pi, n + 1)
    P = lambda a, q, dy: (lambda s, d: (Q.p(s, d)[0], y(d) + dy, Q.p(s, d)[1]))(c[0] + q * math.cos(a), c[1] + q * math.sin(a))
    k = np.array(Q.p(*c))
    for a, b in zip(A[:-1], A[1:]):
        p, q = P(a, r, 0), P(b, r, 0)
        m = np.array([(p[0] + q[0]) / 2 - k[0], 0, (p[2] + q[2]) / 2 - k[1]])
        m /= np.linalg.norm(m)
        l = r * (b - a)
        g.poly('GPutzWeiss', [(p[0], 10.85, p[2]), (q[0], 10.85, q[2]), q, p], n=tuple(m), uv=np.array([[a * r, 0], [a * r + l, 0], [a * r + l, q[1] - 10.85], [a * r, p[1] - 10.85]]), age=.3, ash=0)
        for (q0, y0), (q1, y1) in (((r, -.35), (r + .16, -.35)), ((r + .16, -.35), (r + .16, .10)), ((r + .16, .10), (r - .35, .12))):
            V = [P(a, q0, y0), P(b, q0, y0), P(b, q1, y1), P(a, q1, y1)]
            nn = (0, -1, 0) if y0 == y1 else tuple(m) if q0 == q1 else (0, 1, 0)
            g.poly('GKappe', V, n=nn, **N0)
    up = np.cross(np.array(P(0, 1, 0)) - np.array(P(math.pi, 1, 0)), np.array(P(math.pi / 2, 1, 0)) - np.array(P(-math.pi / 2, 1, 0)))
    up = up / np.linalg.norm(up) * (1 if up[1] > 0 else -1)
    for a, b in zip(A[:-1], A[1:]):
        g.poly('GGlasKuppel', [P(0, 0, .06), P(a, r - .3, .06), P(b, r - .3, .06)], n=tuple(up), **N0)
    if lmlib.GROB:
        return
    for i in range(-4, 5):                                                           # Sprossenraster parallel und quer zum Gefälle
        x = i * 1.9
        h = math.sqrt((r - .3) ** 2 - x * x)
        for F in (lambda t: (c[0] + x, c[1] + t), lambda t: (c[0] + t, c[1] + x)):
            V = [(lambda s, d: (Q.p(s, d)[0], y(d) + .09, Q.p(s, d)[1]))(*F(t)) for t in (-h, h)]
            g.tube('GMetallH', V, .055, 5, **N0)


def hofwand(g, a, b, u, o, Y, br=1.5, weite=3.4, mat='GPutzHell', raum=0):
    f = Q.front(g, a, b, top=o, mat=mat)
    n = int((f.L - 1.6) / weite)
    if not lmlib.FLACH:
        for y0, y1 in Y:
            for i in range(n):
                s = f.L / 2 + (i - (n - 1) / 2) * weite
                fenster_n(f, s - br / 2, s + br / 2, y0, y1, raum, saat=i)
    f.fertig(u=u)


def bau():
    g = Geo()
    LAMPEN.clear()
    f1, f2, fs = kopfbau(g)
    fn = nordfront(g)
    ecke(g, fn, f1, 15.75, 22.35, True)
    ecke(g, fn, f1, 11.05, 14.60, False)
    ecke(g, fs, f2, 15.75, 22.40, True, sued=True)
    ecke(g, fs, f2, 11.05, 14.60, False, sued=True)
    arkade(g, fn, f1)
    for f in (f1, f2, fs, fn):
        f.fertig()
        LAMPEN.extend(f.lampen)
    zwischenbau(g)
    scheffelgasse(g)
    # Steinmauer südlich des Kopfbaus und Anbau
    f = Q.front(g, (82.95, T), (82.96, 42.01), boden=-.38, top=15.70, fuss=-1.8, sockel='GStein')
    f.rahmen(4.86, 7.06, f.boden, 3.70, .30)
    g.rect(f.w, 4.86, 7.06, f.boden, 3.70, -.30, 'GTorGrau', **N0)
    f.fertig()
    for a, b, u, o in (((82.96, 42.01), (73.0, 37.15), -1.6, 15.70), ((73.0, 37.15), (73.0, T), -1.6, 15.70), ((73.0, T), (65.82, 33.66), -1.6, 11.35), ((65.82, 33.66), (57.57, 50.59), -1.6, 11.35)):
        f = Q.front(g, a, b, top=o, mat='GPutzWeiss')
        f.fertig(u=u)
    Q.decke(g, 'GRinne', [(73.0, T), (82.95, T), (82.96, 42.0), (73.0, 37.15)], 15.62)
    # Hofseiten
    hofwand(g, (72.5, 16.2), (13.4, 16.2), 10.8, O, ((12.0, 14.2), (15.6, 17.8), (19.2, 21.4)))
    hofwand(g, (72.5, T), (72.5, 16.2), 10.8, O, ((12.0, 14.2), (15.6, 17.8), (19.2, 21.4)))
    hofwand(g, (82.95, T), (72.5, T), 10.8, O, ((16.6, 18.8), (19.8, 21.8)))
    hofwand(g, (13.4, 16.2), (13.4, 47.0), 10.8, 20.05, ((12.4, 14.4), (16.2, 18.4)))
    hofwand(g, (0, 47.81), (0, 14.0), 10.8, 20.05, ((12.4, 14.4), (16.2, 18.4)))
    f = Q.front(g, (13.4, 16.2), (0, 16.2), top=O, mat='GPutzHell')
    f.fertig(u=19.9)
    f = Q.front(g, (0, 16.2), (0, 2.74), top=O, mat='GPutzHell')
    f.fertig(u=22.9)
    Q.decke(g, 'GGruendach', [(13.4, 16.2), (72.5, 16.2), (72.5, 33.6), (65.8, 33.6), (57.55, 49.7), (13.4, 49.7)], 10.92)
    Q.decke(g, 'GDeck', [(-7.24, 14.0), (0, 14.0), (0, 47.8), (-7.24, 47.8)], 10.90)
    for K in ([(72.4, .1), (L - 2.8, .1), (L - 2.8, T - .1), (72.4, T - .1)], [(L - 2.8, .1), (L - .1, .1), (L - .1, 12.5), (L - 2.8, 12.5)], [(L - 2.8, 21.1), (L - .1, 21.1), (L - .1, T - .1), (L - 2.8, T - .1)]):
        Q.decke(g, 'GKies', K, O - .06)
    Q.dach(g, 0, 72.6, 0, 16.2, O, 26.25, 2.0, 2.9)
    Q.dach(g, 0, 13.4, 14.0, 50.59, 20.05, 22.75, 1.0, 1.5, (False, True))
    oberlicht(g)
    if not lmlib.GROB:
        for s, d, b, t, y in ((20.2, 20.0, 2.4, 5.0, 13.1), (20.0, 35.5, 1.4, 2.0, 13.6), (52.8, 19.0, 3.0, 2.2, 11.5), (65.5, 20.5, 4.0, 4.4, 13.9), (64.5, 24.0, 5.0, 2.0, 12.4), (76.5, 12.0, 4.0, 5.5, 24.0), (79.0, 25.0, 5.5, 4.0, 24.1)):
            v = Q.wand((s - b / 2, d - t / 2), (s + b / 2, d - t / 2))                # Lüftungsgeräte nach den Laserdaten
            u = 10.9 if y < 20 else O - .06
            g.box(v, 0, b, u, y, -t, 0, 'GMetallH', faces='flrtb', **N0)
            v = Q.wand((s + b / 2, d + t / 2), (s - b / 2, d + t / 2))
            g.rect(v, 0, b, u, y, 0, 'GMetallH', **N0)
    # Kollision: Umriss mit Arkade und Eingangsfuge
    s0 = L - 12.3
    P = [(-7.24, 2.74), (0, 2.74), (0, 0), (s0, 0), (s0, 6.3), (L, 6.3), (L, 12.6), (L - 2.7, 12.6), (L - 2.7, 21.0), (L, 21.0), (L, T), (82.95, T), (82.96, 42.01), (65.82, 33.66), (57.57, 50.59), (0, 50.59), (0, 47.81), (-7.24, 47.81)]
    g.kol([Q.p(*q) for q in P], -1.6, 10.9)
    for a, b, c, d in ((80.2, 81.5, 0, 1.3), (86.3, L, 0, 1.5)):
        g.kol([Q.p(*q) for q in ((a, c), (b, c), (b, d), (a, d))], -1.6, 8.5)
    g.kol([Q.p(*q) for q in ((0, 0), (L, 0), (L, T), (72.5, T), (72.5, 16.2), (0, 16.2))], 10.9, 23.4)
    return an_ort(g, MITTE)


def strahler():
    return lampen_ort(LAMPEN, MITTE)
