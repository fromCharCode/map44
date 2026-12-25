"""Zeile an der Wallstraße: Läden in Gold, zwei Eingangsnischen, flache goldene Rahmen vor Loggien, dazu der hohe Teil der Nordfront mit zwei Türmen,
der Ostteil der Südfront und die Terrassen zum Hof"""
from nblib import *

MITTE = p(37.5, 31.7)
INFO = info('nb_ost.glb', MITTE, ao_weite=6.0, teilhoehe=6.0, notes='Wallstraße, Ostzeile des Blocks Marienstraße 5 bis 9')
LAMPEN = []

R6 = range(6)
FENSTER = [(2.55, 4.70, R6, (3,)), (12.6, 14.1, R6, (1,)), (27.0, 29.4, R6, (2,)), (32.9, 33.65, R6, ()), (35.2, 36.7, R6, (4,)), (39.4, 41.4, R6, (4,)), (58.71, 60.92, R6, (2, 5))]
# goldene Rahmen: von, bis, Öffnung von, bis, Reihen, Oberkante, Stütze
RAHMEN = [(6.90, 10.10, 7.60, 9.45, range(2, 6), 16.87, None), (17.00, 25.10, 17.90, 24.25, R6, 22.62, 22.0), (45.30, 53.05, 46.25, 52.40, R6, 22.62, 50.35), (54.70, 57.95, 55.55, 57.55, range(2, 6), 16.87, None)]
NISCHEN = [(17.65, 24.38, 4), (45.85, 51.90, 6)]
LAEDEN = [(2.57, 6.30, (2.57, 4.40, 6.30), (), (.26, 6.60)), (8.60, 11.10, (8.60, 9.85, 11.10), (1,)), (12.25, 13.75, (12.25, 13.75), ()), (25.66, 29.90, (25.66, 26.60, 28.10, 29.70, 29.90), (2,)),
          (31.20, 34.00, (31.20, 32.60, 34.00), ()), (35.20, 37.50, (35.20, 36.0, 36.90, 37.50), ()), (39.40, 43.10, (39.40, 40.20, 41.65, 43.10), (1,)), (52.07, 52.85, (52.07, 52.85), (), (51.97, 53.15)),
          (55.74, 57.81, (55.74, 56.39, 57.81), ()), (58.83, 62.57, (58.83, 59.57, 61.15, 62.57), (1,), (58.53, 63.20))]
BALKON_0 = [(6, 26.0, 31.6, 0), (6, 33.0, 38.4, 0), (6, 45.0, 49.2, 0), (6, 56.2, 61.8, 0)]
BALKON_2 = [(5, 24.0, 30.0, 2), (5, 32.0, 37.6, 2), (5, 51.0, 54.4, 2), (5, 58.0, 62.0, 2)]
BALKON_4 = [(4, 26.0, 31.6, 4), (4, 34.0, 40.0, 4), (4, 44.0, 49.6, 4), (4, 51.0, 56.0, 4)]


def q(s):
    return LA - s


def ostfront(g):
    w = WO
    ops = reihe(g, w, [(q(b), q(a), R, Z) for a, b, R, Z in FENSTER])
    for i, (s0, s1, a, b, R, oben, st) in enumerate(RAHMEN):
        ops += loggia(g, w, q(s1), q(s0), q(b), q(a), R, UO, oben, q(st) if st else None, saat=i + 80)
    putz(g, w, 0, LA, EG, KANTE, ops)
    kappe(g, w, 0, LA, KANTE, yr=DACH)
    X = [0.0] + [q(v) for a, b, _ in NISCHEN[::-1] for v in (b, a)] + [LA]
    for a, b in zip(X[::2], X[1::2]):
        L = [(q(d), q(c), sorted(q(x) for x in P), tuple(len(P) - 2 - t for t in T), (q(R[0][1]), q(R[0][0])) if R else None) for c, d, P, T, *R in LAEDEN if q(d) >= a - .01 and q(c) <= b + .01]
        ladenzone(g, w, a - (.015 if a < .01 else 0), b + (.015 if b > LA - .01 else 0), L, int(a) + 3, LAMPEN)
    for a, b, nr in NISCHEN:
        haustuer(g, w, q(b), q(a), nr, LAMPEN)
    for s in (14.72, 14.95, 24.55, 24.78, 45.45, 45.68, 55.04, 55.19):
        fallrohr(g, w, q(s), -.55, 22.85 if s < 15 else EG, .10)
    if lmlib.GROB:
        return
    for s in (40.30, 41.35):                                                         # Zuluft über dem Laden
        lueftung(g, w, q(s) - .20, q(s) + .20, 4.38, 4.78, 'QRahmen')
    s = q(58.35)                                                                     # Ausleger ohne Marke neben der Ecke
    kasten(g, w, s, s + .16, 2.75, 3.55, .10, .85, 'QStahlD', 'flrtb')
    for v in (Wand([w.xz(s, .12), w.xz(s, .83)]), Wand([w.xz(s + .16, .83), w.xz(s + .16, .12)])):
        g.rect(v, .03, v.L - .03, 2.78, 3.52, .004, 'QKappe', **N0)
        schrift(g, v, v.L / 2, 3.0, .28, 'B', .008, 'QSchildD', dick=.18)


def nordfront(g):
    """östlicher Teil der Nordfront: zwei Türme wie im Westen, darunter Läden"""
    w, f = WN, lambda u: BR - u
    b = f(25.5)
    ops = reihe(g, w, [(4.75, 6.25, R6, (3,)), (f(27.25), f(25.95), (0, 1), ())])
    ops += turm(g, w, 0, 3.80, .75, 3.05, 0, 5, UO, saat=90, tueren=[(1.0, 2.5)])
    ops += turm(g, w, f(36.70), f(27.70), f(36.70) + .6, f(27.70) - .6, 0, 5, UO, saat=91, tueren=[(f(35.9), f(34.4)), (f(30.4), f(28.9))])
    putz(g, w, 0, b, EG, KANTE, ops)
    kappe(g, w, 0, b, KANTE, yr=DACH)
    L = [(.90, 3.60, [.90, 2.25, 3.60], (), ()), (4.90, 7.40, [4.90, 6.30, 7.40], (1,)), (9.10, 12.10, [9.10, 10.1, 11.1, 12.10], ()), (13.40, 16.40, [13.40, 14.9, 16.40], ())]
    ladenzone(g, w, -.015, b, L, 40, LAMPEN)
    for s in (8.0, 17.6):
        fallrohr(g, w, s, -.55, UO)
    if not lmlib.GROB:
        for k in R6:
            kasten(g, w, f(32.2) - .09, f(32.2) + .09, etage(k), etage(k) + STOCK - .22, 0, VOR - .08, 'QWeissputz', 'flr', **ST2)


def suedfront(g):
    w = WS
    ops = reihe(g, w, [(32.5, 34.0, (4, 5), ()), (35.7, 37.3, R6, (3,)), (38.95, 40.55, (0, 1), ()), (39.77, 41.4, (2, 3, 4, 5), (2,)), (42.2, 44.65, (0, 1), (0,)), (43.05, 44.65, (2, 3, 4, 5), ())])
    for a, b, y, yr in ((27.9, 31.0, Y4 + 1.05, Y4), (31.0, 34.1, NIEDER, Y2), (34.1, BR, KANTE, DACH)):
        putz(g, w, a, b, EG, y, ops)
        kappe(g, w, a, b, y, yr=yr)
    L = [(29.3, 32.5, [29.3, 30.9, 32.5], ()), (34.1, 39.75, [34.1, 35.5, 36.9, 38.3, 39.75], (2,)), (41.5, 44.6, [41.5, 43.05, 44.6], (), ())]
    ladenzone(g, w, 27.9, BR + .015, L, 30, LAMPEN)
    if lmlib.GROB:
        return
    kasten(g, w, 36.0, 38.0, 2.92, 3.42, .03, .10, 'QStahlD', 'flrtb')
    schrift(g, w, 37.0, 3.02, .30, 'BANK', .105, 'QSchrift', dick=.17)


def hofseite(g):
    hofzug(g, OST_0, (0, 1), Y2 - .02, KANTE, saat=31, balkone=BALKON_0)
    P2, P4 = KANTE_2[4:], KANTE_4[2:]
    hofzug(g, [KANTE_2[3], KANTE_2[4]], (2,), Y3 - .02, Y2, saat=32)
    hofzug(g, P2, (2, 3), Y4 - .02, Y2, saat=33, balkone=[(4, *x[1:]) for x in BALKON_2])
    hofzug(g, P4, (4, 5), HOF - .2, Y4, saat=34, balkone=BALKON_4)
    for a, b in zip(OST_0, OST_0[1:]):
        w = W(a, b)
        kappe(g, w, 0, w.L, KANTE, yr=DACH)
    for P, y in ((KANTE_2[3:], Y2), (P4, Y4)):
        terrassenrand(g, P[:-1] + [(P[-1][0], LA - 1.0)], y, saat=int(y) + 9)
        v = W((P[-1][0], LA - 1.0), P[-1])
        g.rect(v, 0, v.L, y, y + 1.05, 0, 'QWeissputz', **ST2)
        kappe(g, v, 0, v.L, y + 1.05, yr=y)
    scheiben(g, (34.1, 16.2), (34.1, LA), Y2, 2.5, 7)
    scheiben(g, (31.0, 16.0), (31.0, LA), Y4, 2.5, 7)
    platz(g, 'QTerrasse', [(25.45, 8.45), (28.55, 8.45), (28.55, 11.95), (31.65, 11.95), (31.65, 16.15), (34.15, 16.15), (34.15, LA - .3), (30.97, LA - .3), (30.97, 16.03), (28.57, 16.03), (28.57, 12.23), (25.45, 12.23)], Y2)
    platz(g, 'QTerrasse', [(22.67, 12.15), (28.65, 12.15), (28.65, 15.95), (31.05, 15.95), (31.05, LA - .3), (27.87, LA - .3), (27.87, 19.43), (25.57, 19.43), (25.57, 16.03), (22.67, 16.03)], Y4)


def dach(g):
    platz(g, 'ZKies', [(25.75, .25), (BR - .25, .25), (BR - .25, LA - .25), (34.35, LA - .25), (34.35, 15.95), (31.85, 15.95), (31.85, 11.75), (28.75, 11.75), (28.75, 8.25), (25.75, 8.25)], DACH)
    dachaufbau(g, 40.0, 43.0, 1.45, 1.0, 2.8)
    dachaufbau(g, 42.5, 55.0, 1.15, 1.4, 1.8)
    dachaufbau(g, 32.5, 4.6, .95, 1.4, .8)
    for u, s in ((38.5, 8.5), (39.0, 21.0), (39.4, 31.0), (38.6, 50.5)):
        kuppel(g, u, s)
    for u, s, h in ((42.5, 14.5, .5), (37.2, 26.5, .6), (42.2, 35.0, .45), (37.4, 47.0, .5), (37.0, 58.0, .5), (29.0, 3.5, .6)):
        luefter(g, u, s, h)
    for u, s in ((BR - .45, .45), (BR - .45, 31.0), (BR - .45, LA - .45), (34.55, LA - .45), (25.95, .45)):
        g.tube('ZEdelstahl', [p3(u, s, DACH), p3(u, s, DACH + 1.5)], .012, 5, **N0)


def kollision(g):
    f = lambda u0, u1, a, b, y0, y1: g.kol([p(u0, a), p(u0, b), p(u1, b), p(u1, a)], y0, y1)
    X = [0.0] + [v for a, b, _ in NISCHEN for v in (a, b)] + [LA]
    f(27.9, BR - 1.45, 0, LA, SO, EG)
    f(25.5, 27.9, 0, 12.6, SO, EG)
    for a, b in zip(X[::2], X[1::2]):
        f(BR - 1.5, BR, a, b, SO, EG)
    for u, a, b, y in ((25.5, 0, 8.5, KANTE), (28.5, 8.5, 12.0, KANTE), (31.6, 12.0, 16.2, KANTE), (34.1, 16.2, LA, KANTE), (25.5, 8.5, 12.2, Y2), (28.6, 12.0, 16.0, Y2), (31.0, 16.0, LA, Y2), (22.7, 12.2, 16.0, Y4), (25.6, 16.0, 19.4, Y4), (27.9, 19.4, LA, Y4)):
        f(u, BR, a, b, EG, y)
    f(41.2, BR, -VOR, 0, UO, 22.6)
    f(27.7, 36.7, -VOR, 0, UO, 22.6)


def bau():
    g = Geo()
    LAMPEN.clear()
    ostfront(g)
    nordfront(g)
    suedfront(g)
    hofseite(g)
    dach(g)
    kollision(g)
    return an_ort(g, MITTE)


def strahler():
    return lampen_ort(LAMPEN, MITTE)
