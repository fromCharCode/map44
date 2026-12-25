"""Theaterneubau im Kraftwerk Mitte: langer Riegel aus Cortenstahl mit Fensterbändern und Lochblech, darüber zwei Türme aus braunem Ziegel
und der weiße verglaste Kasten.

Maße: Umriss und Höhen aus LoD2 und Laserscan, Westseite und Ostseite aus entzerrten Fotos vom 25. Juli 2026, Südseite aus einem flach
aufgenommenen Foto desselben Tages (Ladebucht im Westen deshalb nur auf etwa einen Meter genau).
Angenommen: Dachaufbauten nach dem Scan ohne Kenntnis ihrer Verkleidung, die Rückseiten der Türme wie ihre Westseiten.
Die Dachschriften und Banner fehlen mit Absicht.

a läuft vom Nordende nach Süden, b von der Westfront nach Osten.
"""
import kwlib
from kwlib import *

MITTE = (-530.0, -205.0)
INFO = dict(file='theater.glb', x=MITTE[0], y=0.0, z=MITTE[1], yaw=0, boden=-1.1, ao_weite=8.0, zelle=60.0, teilhoehe=400.0, notes='Kraftwerk Mitte, Theaterneubau')
kwlib.ORT[:] = MITTE

_l = math.hypot(.320, .947)
A_ = (.320 / _l, .947 / _l)
B_ = (A_[1], -A_[0])
NULL = (-583.59, -228.2)
LA, LB = 85.13, 92.7
ERDE, OBEN, DACH = -1.6, 11.5, 11.0
C, L = 'KCorten', 'KCortenL'


def T(a, b):
    return (NULL[0] + A_[0] * a + B_[0] * b, NULL[1] + A_[1] * a + B_[1] * b)


def W(*P):
    return wand(*(T(*p) for p in P))


def P3(a, y, b):
    x, z = punkt(T(a, b))
    return (x, y, z)


def flaeche(g, mat, a0, a1, b0, b1, y, oben=True):
    g.poly(mat, [P3(a0, y, b0), P3(a1, y, b0), P3(a1, y, b1), P3(a0, y, b1)], n=(0, 1 if oben else -1, 0), **N0)


def tafel(g, w, s0, s1, y0, y1, baender=(), loch=()):
    """Wandstück aus Cortenstahl. baender = verglaste Öffnungen, loch = Felder aus Lochblech in derselben Ebene (s0, s1, y0, y1)"""
    O = []
    for a, b, u, o in baender:
        k = Op((a + b) / 2, b - a, u, o)
        g.fenster(w, k, .30, mat='KRostF', glas='GlasHaus', cols=max(1, round((b - a) / 1.33)), rows=1, bar=.075, rahmen=.09, holz='KRahmenT', sill=False, **N0)
        O.append(k)
    for a, b, u, o in loch:
        O.append(Op((a + b) / 2, b - a, u, o))
        g.rect(w, a, b, u, o, 0, L, **N0)
    g.panel(w, s0, s1, y0, y1, O, 0, C, **N0)


def riegel(g):
    w = W((0, 0), (LA, 0))
    tafel(g, w, 0, 5.0, ERDE, 7.9, loch=[(.05, 4.95, .5, 4.3)])
    tafel(g, w, 5.0, LA, ERDE, OBEN,
          [(9.1, 35.0, 7.6, 10.75), (45.3, 60.6, 7.6, 10.75), (73.9, 80.6, 7.6, 10.75), (50.5, 62.9, 1.0, 4.4)],
          [(6.3, 9.1, 7.35, 10.85), (35.0, 40.0, 7.35, 10.85), (60.6, 65.0, 7.35, 10.85), (70.5, 73.9, 7.35, 10.85), (80.6, 84.0, 7.35, 10.85),
           (6.3, 24.3, 4.35, 7.3), (38.0, 40.0, 4.45, 7.3), (45.3, 65.0, 4.45, 7.3), (70.5, 84.0, 4.35, 7.3), (20.3, 24.0, .5, 4.3), (38.5, 40.0, .5, 4.3), (45.3, 50.5, .5, 4.3)])
    # Nordende: die Blende fällt vor der Terrasse schräg ab
    g.between(w, np.array([0, 5.0]), np.full(2, 7.9), np.array([9.05, 11.35]), 0, C, **N0)
    r = W((5.0, .35), (0, .35))
    g.between(r, np.array([0, 5.0]), np.full(2, 7.5), np.array([11.35, 9.05]), 0, C, **N0)
    g.poly(C, [P3(0, 9.05, 0), P3(5, 11.35, 0), P3(5, 11.35, .35), P3(0, 9.05, .35)], n=(-.4, .9, 0), **N0)
    o = W((LA, LB), (0, LB))
    tafel(g, o, 0, LA - 5, ERDE, OBEN, [(11.0, 37.6, 7.6, 10.75), (57.5, 73.5, 7.6, 10.75), (18.0, 43.3, .8, 4.25)],
          [(50.0, 54.5, .5, 10.85), (54.5, 57.5, 4.35, 10.85), (73.5, 78.0, 4.35, 10.85), (57.5, 73.5, 4.35, 7.3), (76.0, 80.0, .5, 4.3)])
    tafel(g, o, LA - 5, LA, ERDE, 7.9, loch=[(LA - 4.9, LA - 1.4, .5, 4.3)])
    g.between(o, np.array([LA - 5, LA]), np.full(2, 7.9), np.array([11.35, 8.6]), 0, C, **N0)
    r = W((0, LB - .35), (5.0, LB - .35))
    g.between(r, np.array([0, 5.0]), np.full(2, 7.5), np.array([8.6, 11.35]), 0, C, **N0)
    g.poly(C, [P3(0, 8.6, LB), P3(5, 11.35, LB), P3(5, 11.35, LB - .35), P3(0, 8.6, LB - .35)], n=(-.4, .9, 0), **N0)
    # Süden: Ladebucht, langes Fensterband mit Eingang, darüber durchgehend Lochblech
    s = W((LA, 0), (LA, LB))
    bucht = Op(19.5, 27.0, ERDE, 6.9)
    tuer = Op(63.85, 5.1, ERDE, 4.1)
    O = [bucht, tuer]
    for a, b, u in ((43.0, 61.0, 1.6), (66.7, 78.5, 1.6)):
        k = Op((a + b) / 2, b - a, u, 4.1)
        g.fenster(s, k, .45, mat='KRostF', glas='GlasHaus', cols=round((b - a) / 1.33), rows=1, bar=.075, rahmen=.09, holz='KRahmenT', sill=False, **N0)
        O.append(k)
    for a, b in ((.2, 33.0), (33.0, 63.0), (63.0, LB - .3)):
        u = 7.35 if b < 34 else 4.35
        O.append(Op((a + b) / 2, b - a, u, 10.85))
        g.rect(s, a, b, u, 10.85, 0, L, **N0)
    O.append(Op(85.5, 12.0, .5, 4.3))
    g.rect(s, 79.5, 91.5, .5, 4.3, 0, L, **N0)
    g.panel(s, 0, LB, ERDE, OBEN, O, 0, C, **N0)
    g.fenster(s, bucht, 5.0, mat=C, glas='KStahlD', holz=None, **N0)
    for i in range(4):                                                                   # Rolltore in der Ladebucht
        c = 9.2 + 6.8 * i
        g.box(s, c - 2.0, c + 2.0, -.1, 4.1, -5.0, -4.9, 'KLamelleG', faces='flrt', **N0)
    g.box(s, 6.2, 32.8, ERDE, -.1, -5.0, -3.6, 'KBetonG', faces='ft', **N0)
    g.fenster(s, tuer, 1.2, mat='KPutzW', glas='GlasHaus', cols=4, rows=2, bar=.06, rahmen=.1, holz='KStahlF', sill=False, **N0)
    # Rampe vor dem Eingang mit Brüstung
    g.box(s, 52.0, 68.5, ERDE, .35, 0, 1.7, 'KBetonG', **N0)
    k0, k1 = s.xz(68.5, 0), s.xz(68.5, 1.7)
    e0, e1 = s.xz(86.0, 0), s.xz(86.0, 1.7)
    g.poly('KBetonG', [(k0[0], .35, k0[1]), (k1[0], .35, k1[1]), (e1[0], -.85, e1[1]), (e0[0], -.85, e0[1])], n=(0, 1, 0), **N0)
    v = Wand([s.xz(52.0, 1.7), s.xz(86.0, 1.7)])
    K, H_ = np.array([0, 16.5, 34.0]), np.array([.40, .40, -.80])
    g.between(v, K, np.full(3, ERDE), H_, .06, 'KBetonG', **N0)
    if not lmlib.FLACH:                                                                  # Geländer: Holme auf Pfosten
        for h in (.35, .65, .95):
            for c0, c1 in zip((0, 1), (1, 2)):
                a, b = v.xz(K[c0], .0), v.xz(K[c1], .0)
                stab(g, (a[0], H_[c0] + h, a[1]), (b[0], H_[c1] + h, b[1]), .025 if h < .9 else .035, 'KStahlF', 4)
        for i in range(24):
            c = 34.0 * i / 23
            a, h = v.xz(c, 0), float(np.interp(c, K, H_))
            stab(g, (a[0], h, a[1]), (a[0], h + .95, a[1]), .025, 'KStahlF', 4)
    n = W((0, LB), (0, 0))
    g.rect(n, 0, LB, ERDE, 7.9, 0, C, **N0)
    # Rückwände und Böden der beiden Dachterrassen
    for b0, b1 in ((0, 24.0), (88.0, LB)):
        g.rect(W((5.0, b1), (5.0, b0)), 0, b1 - b0, 7.5, OBEN, 0, C, **N0)
        flaeche(g, 'KDachF', 0, 5.0, b0, b1, 7.5)
        g.rect(W((.3, b0), (.3, b1)), 0, b1 - b0, 7.5, 7.9, 0, C, **N0)
        flaeche(g, C, 0, .3, b0, b1, 7.9)
    g.rect(W((5.0, 24.0), (0, 24.0)), 0, 5.0, 7.5, OBEN, 0, C, **N0)
    g.rect(W((0, 88.0), (5.0, 88.0)), 0, 5.0, 7.5, OBEN, 0, C, **N0)
    g.rect(n, LB - 88.0, LB - 24.0, 7.9, OBEN, 0, C, **N0)
    ring_ = [T(*p) for p in ((5, 0), (LA, 0), (LA, LB), (5, LB), (5, 88), (0, 88), (0, 24), (5, 24))]
    attika(g, ring_, OBEN, DACH, .4, 'KRostF', 'KBlechG')
    flaeche(g, 'KDachF', 5, LA, 0, LB, DACH)
    flaeche(g, 'KDachF', 0, 5, 24, 88, DACH)
    if not lmlib.GROB:                                                                   # Leuchten unter der Dachkante
        for k, S_ in ((w, (7.2, 8.6, 41.2, 61.8, 68.4, 81.8)), (o, (43.0, 49.0, 56.2, 75.4)), (s, (12.0, 37.0, 55.5, 71.0, 86.5))):
            for c in S_:
                g.box(k, c - .28, c + .28, 11.05, 11.17, 0, .28, 'KStahlF', **N0)


def block(g, a0, a1, b0, b1, y0, y1, dach, mat, kappe='KBlechG', dachmat='KDachF'):
    for k in (W((a0, b0), (a1, b0)), W((a1, b0), (a1, b1)), W((a1, b1), (a0, b1)), W((a0, b1), (a0, b0))):
        g.rect(k, 0, k.L, y0, y1, 0, mat, **N0)
    attika(g, [T(*p) for p in ((a0, b0), (a1, b0), (a1, b1), (a0, b1))], y1, dach, .35, kappe, 'KBlechG')
    flaeche(g, dachmat, a0, a1, b0, b1, dach)


def kasten_weiss(g):
    """verglaster Vorbau des Foyers: weißer Rahmen, Glasrippen, dahinter eine helle Wand mit vier hohen Fenstern"""
    a0, a1, b0, bt, b1, u, o = 38.0, 74.25, 2.5, 4.5, 37.0, 14.8, 26.9
    block(g, a0, a1, bt, b1, DACH, 25.4, 25.0, 'KProfilW', 'KRahmenW')
    v = W((a0 + .3, b0 + .5), (a1 - .75, b0 + .5))
    g.rect(v, 0, v.L, DACH, u, 0, 'KProfilW', **N0)
    for k in (W((a0 + .3, bt), (a0 + .3, b0 + .5)), W((a1 - .75, b0 + .5), (a1 - .75, bt))):
        g.rect(k, 0, k.L, DACH, u, 0, 'KProfilW', **N0)
    w = W((a0, b0), (a1, b0))
    M = 'KRahmenW'
    n = W((a0, bt), (a0, b0)), W((a1, b0), (a1, bt))
    for k in n:
        g.rect(k, 0, k.L, u, o, 0, 'KProfilW', **N0)
    g.rect(W((a1, bt), (a0, bt)), 0, a1 - a0, 25.0, o, 0, 'KProfilW', **N0)
    flaeche(g, M, a0, a1, b0, bt, o)
    flaeche(g, M, a0, a1, b0, bt, u, False)
    for s0, s1, y0, y1 in ((0, w.L, u, u + .35), (0, w.L, o - .35, o), (0, .35, u + .35, o - .35), (w.L - .35, w.L, u + .35, o - .35)):
        g.rect(w, s0, s1, y0, y1, 0, M, **N0)
    # Innenseiten der Schaufläche
    flaeche(g, 'KDachF', a0 + .1, a1 - .1, b0, bt, u + .35)
    flaeche(g, M, a0 + .1, a1 - .1, b0, bt, o - .35, False)
    for k in (W((a0 + .35, b0), (a0 + .35, bt)), W((a1 - .35, bt), (a1 - .35, b0))):
        g.rect(k, 0, k.L, u + .35, o - .35, 0, M, **N0)
    h = W((a0, bt - .02), (a1, bt - .02))
    O = []
    for c in (4.25, 9.25, 14.15, 19.1):
        k = Op(c, 2.15, 15.3, 21.7)
        g.fenster(h, k, .2, mat=M, glas='GlasHaus', cols=1, rows=2, bar=.06, rahmen=.08, holz='KRahmenT', sill=False, **N0)
        O.append(k)
    g.panel(h, .35, h.L - .35, u + .35, o - .35, O, 0, 'KPutzW', **N0)
    if lmlib.FLACH:
        return
    m = 14
    for i in range(1, m):
        c = w.L * i / m
        g.box(w, c - .04, c + .04, u + .35, o - .35, -.55, 0, M, faces='flr', **N0)
    for y in (19.75, 20.7):
        g.box(w, .35, w.L - .35, y - .05, y + .05, -.75, -.62, 'KStahlP', faces='ftb', **N0)


def bau():
    kwlib.ORT[:] = MITTE
    g = Geo()
    riegel(g)
    block(g, 3.0, 54.0, 29.5, 81.0, DACH, 16.5, 16.2, 'KBlechG')
    block(g, 5.25, 25.5, 10.0, 29.5, DACH, 27.0, 26.0, 'KTurmB', 'KBlechG')
    block(g, 29.75, 53.5, 54.25, 77.0, DACH, 31.9, 29.8, 'KTurmB', 'KBlechG')
    kasten_weiss(g)
    for a0, a1, b0, b1, y in ((40.5, 50.5, 42.3, 46.8, 19.0), (60.0, 66.5, 45.0, 52.0, 13.4), (40.0, 51.0, 81.5, 85.2, 13.6), (30.5, 34.5, 4.0, 8.5, 13.2)):
        block(g, a0, a1, b0, b1, DACH, y, y - .05, 'KLamelleG', 'KBlechG')
    for R_, y0, y1 in (([(0, 0), (LA, 0), (LA, LB), (0, LB)], ERDE, 7.6), ([(5, 0), (LA, 0), (LA, LB), (5, LB)], 7.6, 11.1), ([(3, 29.5), (54, 29.5), (54, 81), (3, 81)], 11.1, 16.4),
                       ([(5.25, 10), (25.5, 10), (25.5, 29.5), (5.25, 29.5)], 11.1, 26.5), ([(29.75, 54.25), (53.5, 54.25), (53.5, 77), (29.75, 77)], 11.1, 31.5),
                       ([(38, 2.5), (74.25, 2.5), (74.25, 37), (38, 37)], 11.1, 26.0)):
        g.kol([punkt(T(*p)) for p in R_], y0, y1)
    return g
