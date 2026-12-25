"""Rampische Straße 9 bis 21: hellgraues Haus mit ionischem Erker, Hotelneubau um einen Innenhof bis zur Salzgasse, Haus 19 mit
geschmückter Mittelbahn und der schmale Neubau daneben.

Grundriss LoD2, Achsen und Höhen aus Fotos, Dächer und Hof aus dem Oberflächenmodell.
"""
from barocklib import *
from barocklib import _r

OX, OZ, OY = 907.0, -130.0, 0.0
INFO = {"file": "rampische_b.glb", "x": OX, "z": OZ, "y": OY, "yaw": 0.0, "teilhoehe": 32.0, "zelle": 26.0, "boden": .9,
        "notes": "Rampische Straße 9 bis 21 mit dem Hotelbau an der Salzgasse: Grundriss LoD2, Achsen und Höhen aus Fotos, Hof nach dem Oberflächenmodell."}
ANSICHTEN = {}


def E_(x, z):
    return (x - OX, z - OZ)


F = [E_(*p) for p in ((884.0, -111.7), (894.5, -110.2), (908.3, -107.8), (916.8, -106.1), (922.4, -104.7), (927.0, -103.8), (931.9, -102.6))]
C0 = 36.26                                                         # Straßenmeter am ersten Punkt


def fp(s):
    s -= C0
    for a, b in zip(F, F[1:]):
        l = math.dist(a, b)
        if s <= l + 1e-6 or b == F[-1]:
            return (a[0] + (b[0] - a[0]) * s / l, a[1] + (b[1] - a[1]) * s / l)
        s -= l


Q43, Q69, Q75 = fp(43.4), fp(69.0), fp(75.3)
D0, D1, N1 = E_(937.4, -134.4), E_(917.8, -157.3), E_(887.0, -154.2)
H9, HI, H19, HK = Wand([F[0], Q43]), Wand([Q43, F[1], F[2], Q69]), Wand([Q69, Q75]), Wand([Q75, F[5]])
HD, HN = Wand([D0, D1]), Wand([D1, N1])
P9 = Profil((-.42, 15.52), (1.3, 20.3), (5.0, 23.2), (9.0, 22.6))
PI = Profil((-.22, 16.75), (1.3, 21.2), (7.6, 27.1), (13.0, 25.8))
P19 = Profil((-.42, 15.02), (1.3, 19.2), (8.8, 24.0), (13.0, 22.6))
PK_ = Profil((-.10, 14.10), (1.3, 19.2), (8.8, 24.0), (13.0, 22.6))
NAT = 'PutzHellNut'


def haus9(g):
    w, L = H9, H9.L
    k = L / 7.15
    X = (1.25 * k, 3.72 * k, 5.70 * k)
    m = X[1]
    og = [(5.95, 7.60), (9.50, 11.10), (12.95, 14.25)]
    e = erker(g, w, m, 1.98, .85, [(4.75, 5.60, 7.45, 8.55), (8.55, 9.30, 11.05, 12.15)], 3.92, wand=NAT, br=1.12, bs=.38, felder=('ta_frieztuch', 'ta_ranke'), spitze=('balkon', .92), saeulen=True, sch=.12)
    t = fenster(g, w, m, 1.02, 12.25, 14.35, 0, 'profil', HB, 3, tief=.2, spal=2)
    front(g, w, X, og, 1.0, 4.42, 15.5, NAT, extra=[e, t], ohne={(1, 0), (1, 1), (1, 2)}, zwischen=False, fas=.13, traufhoch=.72,
          eg=[('g', X[0], 1.15, 3.55), ('b', X[1], 1.45, 3.55), ('b', X[2], 1.15, 3.55)], eg_mat=NAT)
    for s in (X[0], X[2]):                                         # Reliefs zwischen den Fenstern
        for n, y0, y1 in (('ta_frieztuch', 4.86, 5.66), ('ta_kart_muschel', 7.90, 9.15), ('ta_muschel', 11.45, 12.05), ('ta_ranke', 12.05, 12.62)):
            zier(g, w, n, s, y0, y1, .02, 1.35)
    zier(g, w, 'ta_kart', m, 14.45, 14.98, .02, 1.0)
    for a, b in ((0, .30), (L - .30, L)):
        lisene(g, w, a, b, 4.5, 14.8, 0, WE, .04)
    dach(g, w, 0, L, P9)
    bandgaube(g, w, L / 2 + .1, 5, .72, .95, 16.4, P9)
    bandgaube(g, w, L / 2 + .1, 5, .72, .80, 18.65, P9, rand=.12)
    bandgaube(g, w, L / 2 + .1, 5, .72, .42, 21.0, P9, neig=.12, sturz=.10, rand=.10)
    kamin(g, w, .7, 5.6, 22.3, 24.6)
    kamin(g, w, 3.1, 5.6, 22.3, 24.6)
    kamin(g, w, 5.4, 5.6, 22.3, 24.6)
    rohr(g, w, .12, 1.0, 14.8, .10, .055)


BAND = [(4.95, 7.35), (7.95, 10.25), (10.85, 13.15), (13.75, 16.05)]


def glasfront(g, w, s, br, y0, y1, tief=.35, cols=None, rows=2):
    """tief liegende Verglasung in einer Natursteinöffnung"""
    o = Op(s, br, y0, y1)
    g.raum = 4
    g.fenster(w, o, tief, frame=None, mat='PutzHell', cols=cols or max(2, int(br / 1.1)), rows=rows, bar=.06, rahmen=.07, glas='GlasHaus', holz='RahmenGrau', **KP)
    g.raum = 0
    return o


def gurte(g, w, Y):
    for y in Y:
        g.sweep('PutzHell', [(0, 0), (w.L, 0)], [(0, y - .12), (.05, y - .11), (.06, y + .10), (0, y + .13)], w=w, caps=True, **KP)
    g.sweep('PutzHell', [(0, 0), (w.L, 0)], [(0, 16.25), (.06, 16.28), (.07, 16.50), (.20, 16.54), (.22, 16.74), (0, 16.78)], w=w, caps=True, **KP)
    g.sweep('Zink', [(0, 0), (w.L, 0)], [(.20, 16.74), (.27, 16.75), (.32, 16.80), (.33, 16.87), (.30, 16.87), (.25, 16.80), (.18, 16.80)], w=w, caps=True, **N0)


def hotel(g):
    """Hotelbau: drei Flügel um den Hof, dunkles Ziegeldach mit kantigen Gauben"""
    w, L = HI, HI.L
    X = [1.8 + i * 4.3 for i in range(6)]
    sa = L - 4.1                                                   # rechte Achse: zweigeschossiger Durchgang zum Hof
    neubauwand(g, w, sa, [(s, 1.62, y0, y1, 'l') for s in X[:5] for y0, y1 in BAND], 4.55, 16.35, NAT)
    neubauwand(g, w, L, [(X[5], 1.62, y0, y1, 'l') for y0, y1 in BAND[1:]], 7.70, 16.35, NAT, s0=sa)
    lochwand(g, w, 0, sa, FUSS, 4.55, [glasfront(g, w, s, 2.75, WEG + (.05 if i in (1, 3) else .30), 4.05, .85 if i in (1, 3) else .35) for i, s in enumerate(X[:5])], mat=NAT, **KW)
    s = X[5] + .15
    lochwand(g, w, sa, L, FUSS, 7.70, [glasfront(g, w, s, 3.0, WEG + .05, 6.95, 1.6, 3, 3)], mat=NAT, **KW)
    g.box(w, s - 1.5, s + 1.5, 4.35, 4.80, -.70, -.28, 'PutzHell', faces='ftb', **KP)
    gurte(g, w, (7.70, 10.60, 13.50))
    g.sweep('PutzHell', [(0, 0), (sa, 0)], [(0, 4.50), (.05, 4.51), (.06, 4.72), (0, 4.75)], w=w, caps=True, **KP)
    dach(g, w, 0, L, PI, 'BiberGrau')
    for s in X:
        kastengaube(g, w, s, 1.25, 1.95, 17.05, PI)
        kastengaube(g, w, s - .35, 1.10, 1.45, 21.0, PI)
    brandwand(g, w, .15, PI, .28, .30, unten=6.5)                  # Giebel über den niedrigeren Nachbarn
    brandwand(g, w, L - .15, PI, .28, .30, unten=6.0)
    # Salzgasse: zweigeschossiger Sockel mit tiefen Öffnungen, darüber drei Zimmergeschosse
    q = schnitt_s
    for w, n, l, r, weg, tor in ((HD, 8, None, lambda t: q(HD, HN, t), lambda s: .18 - .012 * s, (5, 6)), (HN, 8, lambda t: q(HN, HD, t), None, lambda s: -.25 + .009 * s, (3,))):
        st = w.L / n
        X = [st * (i + .5) for i in range(n)]
        neubauwand(g, w, w.L, [(s, 1.62, y0, y1, 'l') for s in X for y0, y1 in BAND[1:]], 7.10, 16.35, NAT)
        ops = []
        for i, s in enumerate(X):
            if i in tor:
                ops.append(glasfront(g, w, s, st - 1.05, weg(s) + .04, 6.45, 1.7, 3, 3))
                g.box(w, s - st / 2 + .53, s + st / 2 - .53, 3.35, 3.85, -.75, -.30, 'RahmenGrau', faces='ftb', **N0)
            else:
                ops += [glasfront(g, w, s, 1.95, weg(s) + .06, 3.10, .75, 2, 1), glasfront(g, w, s, 1.95, 4.15, 6.35, .45, 2, 1)]
        lochwand(g, w, 0, w.L, -1.2, 7.10, ops, mat=NAT, **KW)
        for i, s in enumerate(X):                                  # vortretende Steinrahmen fassen beide Geschosse zusammen
            b = st / 2 - .53 if i in tor else .975
            for k in (-1, 1):
                flaeche(g, w, *sorted((s + k * b, s + k * (b + .30))), weg(s) - .3, 6.78, 0, .05, KP, 'flr', 'PutzHell')
            flaeche(g, w, s - b, s + b, 6.45 if i in tor else 6.35, 6.78, 0, .05, KP, 'fb', 'PutzHell')
        gurte(g, w, (7.10, 10.60, 13.50))
        dach(g, w, 0, w.L, PI, 'BiberGrau', links=l, rechts=r)
        for i, s in enumerate(X):
            kastengaube(g, w, s, 1.25, 1.95, 17.05, PI)
            if (w is HD and i < n - 1) or (w is HN and i):
                kastengaube(g, w, s, 1.10, 1.45, 21.0, PI)
        if w is HD:
            for (t0, y0), (t1, y1) in zip(PI.P[:PI.f + 1], PI.P[1:PI.f + 1]):
                first(g, _r(w, r(t0), y0 + .02, -t0), _r(w, r(t1), y1 + .02, -t1))
    brandwand(g, HD, .15, PI, .28, .30, unten=9.0)
    brandwand(g, HN, HN.L - .15, PI, .28, .30, unten=6.0)


HOFI = [E_(*p) for p in ((896.0, -125.3), (916.1, -123.4), (917.9, -131.2), (910.8, -139.6), (896.0, -141.2))]


def hof(g):
    """Innenhof mit eingeschossigem Umgang, Flachdächer dahinter"""
    H = HOFI if flaeche2(HOFI) > 0 else HOFI[::-1]                 # so gerichtet, dass die Wandnormalen in den Hof zeigen
    for a, b in zip(H, H[1:] + H[:1]):
        hofwand(g, [a, b], 7.9, 25.8, [(8.6, 10.6), (11.8, 13.8), (15.0, 17.0), (18.2, 20.0), (21.4, 22.9)], mat='PutzHell', step=2.4, br=1.2)
    I = gehrung(H, 3.0)
    if abs(flaeche2(I)) > abs(flaeche2(H)):
        I = gehrung(H, -3.0)
    deck(g, 'Dachbahn', H, 7.95, [I], age=.4, ash=0)
    for a, b in zip(I, I[1:] + I[:1]):
        hofwand(g, [a, b], .6, 8.05, [(1.5, 3.7), (4.9, 7.0)], mat='PutzHell', step=2.4, br=1.5)
    g.poly('Platten', [(x, 1.1, z) for x, z in I], n=(0, 1, 0), age=.4, ash=0)
    # Flachdach zwischen den Dachflächen und dem Hof
    b = [HI.xz(HI.L, -12.95), HI.xz(HI.c[2], -12.95), HI.xz(HI.c[1], -12.95), HI.xz(0, -12.95)]
    west = [E_(884.9, -124.0), E_(886.4, -141.4)]
    n = [HN.xz(HN.L, -12.95), HN.xz(schnitt_s(HN, HD, 12.95), -12.95), HD.xz(0, -12.95)]
    A = b + west + n
    A = [tuple(float(v) for v in p) for p in A]
    deck(g, 'Dachbahn', A, 25.78, [HOFI], age=.4, ash=0)
    # Westflügel hinter Nr. 9 und Verbindung am Ostrand
    block(g, [E_(884.6, -120.6), E_(892.2, -119.6), E_(892.6, -124.6), E_(885.1, -125.2)], 15, 25.6, 'PutzHell')
    block(g, [E_(917.2, -124.6), E_(917.6, -118.4), E_(930.6, -115.6), E_(931.4, -122.4), E_(929.6, -127.4), E_(921.0, -126.6)], 12, 22.7, 'PutzHell')
    for x, z, a, h in ((899.5, -122.2, 1.4, 1.5), (905.0, -121.6, 1.1, 1.1), (893.2, -133.0, 1.3, 1.4), (921.5, -131.5, 1.0, 1.2), (907.5, -142.6, 1.2, 1.2), (925.0, -121.4, 1.4, 1.8)):
        c, y = E_(x, z), 25.75 if x < 921 or z < -130 else 22.7
        schacht(g, Wand([(c[0] - a, c[1] - a * .7), (c[0] + a, c[1] - a * .7)]), 0, 2 * a, y, y + h, 0, 1.4 * a, 'BlechWeiss', **N0)


def haus19(g):
    """Haus 19: helle Mittelbahn mit Büste, Giebel und Tuchgehänge, seitlich glatte Rahmen und Spiegel"""
    w, L = H19, H19.L
    X, k = (1.02, L / 2, L - 1.05), 'PutzCosel'
    m = X[1]
    og = [(5.25, 7.05), (9.05, 10.75), (12.55, 14.10)]
    flaeche(g, w, m - .92, m - .52, 4.5, 14.3, 0, .07, KP, 'flr')
    flaeche(g, w, m + .52, m + .92, 4.5, 14.3, 0, .07, KP, 'flr')
    front(g, w, X, og, .98, 4.42, 15.0, k, mitte=(1,), fas=.16, ecke=.12, schmuck=(
        dict(art='seg', orn='ta_maske_a', h=1.45, stich=.34, b=.98), dict(art='schweif', orn='ta_kart_muschel', h=1.35, b=.95), dict(art=None, orn=None)),
        eg=[('r', 1.15, 1.25, 3.42, .42), ('f', X[1], 1.10, 3.35, .40), ('f', X[2] - .1, 1.10, 3.35, .40)], eg_mat=NAT)
    for y0, y1 in ((7.25, 8.75), (10.95, 12.25), (4.6, 5.0)):      # Putzfläche der Mittelbahn hinter dem Schmuck
        flaeche(g, w, m - .53, m + .53, y0, y1, 0, .02, KP, 'f')
    zier(g, w, 'ta_frieztuch', m, 4.52, 5.02, .05, 1.1)
    zier(g, w, 'jo_medgehaenge', m, 14.12, 14.86, .05, 1.5)
    for q in (-1, 1):
        zier(g, w, 'ta_blumen', m + q * .73, 7.4, 8.9, .07, .36)
        zier(g, w, 'ta_blumen', m + q * .73, 10.9, 12.4, .07, .36)
    for a, b in ((0, .34), (L - .34, L)):
        lisene(g, w, a, b, 4.5, 14.3, 0, WE, .04)
    dach(g, w, 0, L, P19)
    for s in (X[0], X[2]):
        kopfgaube(g, w, s, .12 - P19.t(15.75), 15.75)
    bogengaube(g, w, m, .12 - P19.t(15.75), 15.75, .84, 1.85, 2.0, stich=.20, giebel=.22)
    for s in (L * .25, L * .68):
        bandgaube(g, w, s, 1, .55, .48, 20.3, P19, holz=HW, rand=.18)
    kamin(g, w, .4, 6.2, 22.4, 24.9)
    rohr(g, w, L - .08, 1.0, 14.2, .10, .055)


def neubau(g):
    """schmaler Neubau: je Geschoss drei hohe Fenster nebeneinander, breite dunkle Gaube"""
    w, L = HK, HK.L
    m = L / 2 - .15
    ops = [(m + i * 1.08, .66, y0, y1, 'b') for i in (-1, 0, 1) for y0, y1 in ((4.95, 7.25), (8.0, 10.3), (11.05, 13.3))]
    neubauwand(g, w, L, ops, 4.5, 13.75, NAT)
    o = Op(m, 3.5, WEG + .06, 4.05)
    g.raum = 4
    g.fenster(w, o, .5, frame=None, mat='PutzHell', cols=3, rows=2, bar=.06, rahmen=.07, glas='GlasHaus', holz='RahmenGrau', **KP)
    g.raum = 0
    lochwand(g, w, 0, L, FUSS, 4.5, [o], mat='PutzHell', **KW)
    for y in (4.6, 7.65, 10.7):
        g.sweep('PutzHell', [(0, 0), (L, 0)], [(0, y - .12), (.05, y - .11), (.06, y + .10), (0, y + .13)], w=w, caps=True, **KP)
    g.sweep('PutzHell', [(0, 0), (L, 0)], [(0, 13.62), (.05, 13.65), (.06, 13.90), (.10, 13.92), (.11, 14.08), (0, 14.12)], w=w, caps=True, **KP)
    dach(g, w, 0, L, PK_, 'Biber')
    reihengaube(g, w, m + .1, 3.3, 3, 2.35, 14.30, PK_)
    reihengaube(g, w, m - .2, 2.5, 2, 1.55, 17.55, PK_)


def kollision(g):
    kasten(g, [F[0], Q43, F[1], F[2], Q69, Q75, F[6], D0, D1, N1], -.8, 22)


def bau():
    g = Geo()
    haus9(g)
    hotel(g)
    hof(g)
    haus19(g)
    neubau(g)
    kollision(g)
    return umfaerben(g, 'Biber', 'BiberNeu')


def strahler():
    return []
