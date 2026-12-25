"""Rampische Straße 23 bis 33 mit der Ostseite und dem östlichen Teil der Salzgasse.

Doppelhaus 23/25, das graue Haus 27 mit dreigeschossigem Erker, die Häuser 29 und 31 mit geschmückter Mitte, das Eckhaus 33 mit Zwerchhaus und
Mansardwalm; an der Salzgasse Loggienhaus, orangefarbenes Haus und zwei helle Neubauten. Grundriss LoD2, Achsen und Höhen aus entzerrten
Fotos, Hausgrenzen und Dächer aus dem Oberflächenmodell.
"""
from barocklib import *
from barocklib import _r

OX, OZ, OY = 948.0, -112.0, 0.0
INFO = {"file": "rampische_c.glb", "x": OX, "z": OZ, "y": OY, "yaw": 0.0, "teilhoehe": 30.0, "zelle": 24.0, "boden": .9,
        "notes": "Rampische Straße 23 bis 33 und Salzgasse Ost: Grundriss LoD2, Achsen und Höhen aus entzerrten Fotos, Hausgrenzen aus dem Oberflächenmodell."}
ANSICHTEN = {}


def E_(x, z):
    return (x - OX, z - OZ)


F = [E_(*p) for p in ((927.0, -103.8), (931.9, -102.6), (941.6, -99.6), (948.2, -97.7), (965.1, -92.9))]
C0 = 79.97                                                         # Straßenmeter am ersten Punkt
G = [E_(*p) for p in ((967.7, -100.1), (954.2, -115.8), (948.4, -122.1), (943.5, -127.4), (937.4, -134.4))]


def auf(Z, s):
    """Punkt nach s Metern auf dem Linienzug Z"""
    for a, b in zip(Z, Z[1:]):
        l = math.dist(a, b)
        if s <= l + 1e-6 or b == Z[-1]:
            return (a[0] + (b[0] - a[0]) * s / l, a[1] + (b[1] - a[1]) * s / l)
        s -= l


Q = [auf(F, s - C0) for s in (79.97, 85.15, 90.6, 95.4, 102.4, 109.0)] + [F[-1]]
H23, H25, H27, H29, H31, H33 = [Wand([a, b]) for a, b in zip(Q, Q[1:])]
R = [G[0]] + [auf(G, s) for s in (11.9, 19.6, 28.3, 35.5)] + [G[-1]]
S33, SL, SO, SW, SV = [Wand([a, b]) for a, b in zip(R, R[1:])]
HO = Wand([F[-1], G[0]])                                           # Ostseite des Eckhauses
P23 = Profil((-.42, 14.72), (1.3, 19.9), (5.6, 22.9), (10.4, 19.6))
P29 = Profil((-.42, 15.02), (1.3, 19.9), (5.6, 22.9), (10.4, 19.6))
P31 = Profil((-.42, 15.22), (1.3, 19.9), (5.6, 22.9), (10.4, 19.6))
P33 = Profil((-.42, 15.32), (1.3, 20.9), (5.4, 24.9), (9.6, 21.3))
PS = Profil((-.42, 15.32), (1.3, 19.6), (3.9, 21.5), (7.5, 19.0))
PW_ = Profil((-.30, 15.60), (1.3, 20.3), (5.0, 23.5), (9.0, 23.1))
GW = lambda s: .92 - .018 * s                                      # Gehweg an der Salzgasse, s ab der Ostecke


def gauben(g, w, m, n, br, pr, mat, holz=HB, y=(.95, 3.0, 5.7), n3=None):
    """drei übereinanderliegende Schleppgauben"""
    yt = pr.P[0][1]
    bandgaube(g, w, m, n, br, .95, yt + y[0], pr, mat, holz)
    bandgaube(g, w, m, n, br, .78, yt + y[1], pr, mat, holz, rand=.12)
    bandgaube(g, w, m, n3 or n, br * .85, .42, yt + y[2], pr, mat, holz, neig=.12, sturz=.10, rand=.10)


def doppelhaus(g):
    """Nr. 23 und 25: gleiche Fronten mit hohem Gebälk, Kapitelle auf den Eckvorlagen"""
    og = [(5.20, 6.92), (8.55, 10.30), (11.85, 13.05)]
    for w, X, n in ((H23, (1.12, 2.58, 4.05), 0), (H25, (1.12, 2.72, 4.22), 1)):
        L = w.L
        m = X[1]
        front(g, w, X, og, .95, 4.42, 14.7, 'PutzOrange', mitte=(1,), feld='PutzLand', fas=.14, ecke=.12, traufhoch=1.25, schmuck=(
            dict(art='seg', orn='ta_maske_a' if n else 'ta_kart', h=1.18, b=.80), dict(art='giebel', orn='ta_kart_muschel', h=1.18, b=.80), dict(orn=None)),
            eg=[('f', X[0], 1.05, 3.50), ('h', X[1], 1.08, 3.50), ('f', X[2], 1.05, 3.50)], eg_rahmen='PutzLand')
        for a, b in ((0, .46), (L - .46, L)):
            lisene(g, w, a, b, 4.5, 13.42, 0, 'PutzLand', .05, kapitell=True)
        zier(g, w, 'ta_feston_t', m, 13.10, 13.44, .03, .9)
        dach(g, w, 0, L, P23)
        gauben(g, w, L / 2, 3, .88, P23, 'PutzLand')
    kamin(g, H23, .7, 5.9, 21.6, 24.6, mat='PutzLand')
    kamin(g, H23, 3.2, 5.9, 21.6, 24.4, mat='PutzLand')
    kamin(g, H25, .5, 5.9, 21.6, 24.5, mat='PutzLand')
    brandwand(g, H23, .12, P23, .25, .24)
    rohr(g, H25, H25.L - .08, 1.0, 13.4, .10, .055)


def haus27(g):
    w, L = H27, H27.L
    X, k = (.72, L / 2 + .02, L - .72), 'PutzFlieder'
    m = X[1]
    e = erker(g, w, m, 1.92, .80, [(4.70, 5.40, 7.05, 8.25), (8.25, 8.90, 10.50, 11.70), (11.70, 12.35, 13.62, 14.35)], 3.85, br=1.12, bs=.34, art='kiel2', felder=('ta_ranke', 'ta_kart', 'ta_ranke'),
              gesims=.62, aus=.26, spitze=('dach', .45))
    og = [(5.40, 7.05), (8.90, 10.50), (12.35, 13.65)]
    front(g, w, X, og, .82, 4.42, 14.9, k, extra=[e], ohne={(1, 0), (1, 1), (1, 2)}, fas=.13, ecke=.10, traufhoch=.70,
          eg=[('h', X[0] + .1, 1.0, 3.45), ('b', m, 1.45, 3.45), ('f', X[2], .92, 3.45)], eg_mat=k)
    pr = Profil((-.42, 14.92), *P23.P[1:])
    dach(g, w, 0, L, pr)
    gauben(g, w, m, 4, .72, pr, WE)
    rohr(g, w, .10, 1.0, 14.2, .10, .055)


def zweimitte(g, w, X, k, holz, pr, yT, feld, tuer, orn, eck, orn3):
    """Nr. 29 und 31: vier Achsen, die beiden mittleren unter Segment- und Dreiecksgiebeln, oben Rocaillen"""
    L = w.L
    og = [(5.25, 6.95), (8.90, 10.60), (12.30, 13.70)]
    front(g, w, X, og, .95, 4.42, yT, k, holz=holz, mitte=(1, 2), feld=feld, ris=(X[1] - .82, X[2] + .82), ecke=.13, traufhoch=.78, schmuck=(
        dict(art='seg', orn=orn, h=1.15, b=.80), dict(art='giebel', orn=orn[::-1], h=1.15, b=.80), dict(orn=None)),
        eg=[('f', s, 1.02, 3.50) if i != tuer else ('r', s, 1.20, 3.62, .22) for i, s in enumerate(X)])
    for s in X[1:3]:
        zier(g, w, orn3, s, 13.86, 14.30, .08, 1.1)
        for y0, y1 in ((7.25, 8.3), (10.9, 11.9)):                 # hängende Voluten neben den Bekrönungen
            for q in (-1, 1):
                zier(g, w, 'ta_konsole', s + q * .66, y0, y1 - .35, .06, .22)
    for a, b in ((0, .36), (L - .36, L)):
        lisene(g, w, a, b, 4.5, yT - .80, 0, feld if feld != WE else WE, .045, orn=eck, oh=1.1)
    zier(g, w, 'ta_schild', X[tuer], 3.70, 4.08, .10, .7)
    dach(g, w, 0, L, pr)
    gauben(g, w, L / 2, 4, .85, pr, feld, holz)


def haus29(g):
    zweimitte(g, H29, (1.20, 2.85, 4.50, 6.10), 'PutzLachs', HW, P29, 15.0, WE, 3, ('lh_muschel', 'ta_kart'), 'ta_blumen', 'ta_muschel')
    rohr(g, H29, H29.L - .08, 1.0, 14.2, .10, .055, 'PutzLachs')
    kamin(g, H29, .6, 5.8, 21.6, 24.4)


def haus31(g):
    zweimitte(g, H31, (.95, 2.58, 4.12, 5.70), 'PutzTasch', HB, P31, 15.2, 'PutzCreme', 3, ('ta_kart', 'co_bluetenkart'), 'ta_schild', 'ta_frieztuch')
    rohr(g, H31, .10, 1.0, 14.4, .10, .055)
    kamin(g, H31, .5, 5.8, 21.6, 24.6)


OG33 = [(5.30, 7.00), (8.90, 10.60), (12.55, 13.90)]


def haus33(g):
    """Eckhaus: fünf Achsen mit Zwerchhaus zur Rampischen Straße, drei nach Osten, fünf zur Salzgasse, umlaufendes Mansarddach"""
    k, f = 'PutzTasch', 'PutzCreme'
    w, L = H33, H33.L
    kx = L / 10.72
    X = [s * kx for s in (1.20, 3.10, 5.02, 6.92, 8.92)]
    m = X[2]
    front(g, w, X, OG33, 1.0, 4.42, 15.3, k, mitte=(1, 2, 3), feld=f, ris=(X[1] - .88, X[3] + .88), ecke=.13, schmuck=(
        dict(art='seg', orn=('ta_maske_a', 'ta_kart', 'ta_maske_b'), h=1.20, b=.80), dict(art='giebel', orn=('co_quer_l', 'co_quer_m', 'co_quer_r'), h=1.20, b=.80), dict(orn=None)),
        eg=[('f', X[0], 1.05, 3.50), ('f', X[1], 1.05, 3.50), ('r', m, 1.32, 3.62, .30), ('f', X[3], 1.05, 3.50), ('f', X[4], 1.05, 3.50)])
    for s in X[1:4]:
        zier(g, w, 'ta_muschel', s, 14.02, 14.42, .08, 1.0)
    for q in (-1, 1):                                              # Portal zwischen Pilastern
        x = m + q * 1.05
        flaeche(g, w, x - .16, x + .16, FUSS, 3.95, .045, .16, KP, 'flr')
        flaeche(g, w, x - .20, x + .20, 3.78, 3.95, .045, .21, KG, 'flrb')
    for a, b in ((0, .40), (L - .40, L)):
        lisene(g, w, a, b, 4.5, 14.5, 0, f, .045, orn='ta_blumen', oh=1.2)
    # Zwerchhaus mit drei Fenstern
    a, b, y0, y1 = X[1] - 1.15, X[3] + 1.15, 15.32, 18.35
    ops = [fenster(g, w, s, 1.0, 15.95, 17.40, .28, 'glatt', HB, 3, f, .13, .16) for s in X[1:4]]
    lochwand(g, w, a, b, y0 - .3, y1 - .3, ops, d=.28, mat=k, **KW)
    wangen(g, w, a, b, y0 - .3, y1 + .1, -2.6, .28, k, 'lr', **KW)
    g.sweep(WE, [(a, -2.4), (a, .28), (b, .28), (b, -2.4)], [(0, y1 - .45), (.05, y1 - .43), (.07, y1 - .25), (.20, y1 - .14), (.24, y1), (0, y1 + .03)], w=w, caps=True, **KG)
    g.poly('Zink', [_r(w, a - .22, y1 + .02, .50), _r(w, b + .22, y1 + .02, .50), _r(w, b + .22, y1 + .42, -2.6), _r(w, a - .22, y1 + .42, -2.6)], n=(0, 1, .1), **N0)
    # Ostseite
    w, L = HO, HO.L
    E = [1.25, L / 2, L - 1.25]
    front(g, w, E, OG33, .98, 4.42, 15.3, k, mitte=(1,), feld=f, ecke=.13, schmuck=(
        dict(art='seg', orn='ta_maske_a', h=1.35, b=.88), dict(art='schweif', orn='ta_kart_muschel', h=1.35, b=.88), dict(orn=None)),
        eg=[('f', E[0], 1.05, 3.50), ('g', E[1], 1.12, 3.50), ('f', E[2], 1.05, 3.50)])
    zier(g, w, 'jo_medgehaenge', E[1], 14.02, 14.60, .03, 1.5)
    for q in (-1, 1):
        zier(g, w, 'ta_blumen', E[1] + q * .82, 7.2, 8.6, .02, .34)
        zier(g, w, 'ta_blumen', E[1] + q * .82, 10.8, 12.2, .02, .34)
    # Salzgasse
    w, L = S33, S33.L
    Z = [.98, 3.42, 5.42, 7.42, 9.90]
    front(g, w, Z, OG33, .95, 4.42, 15.3, k, feld=f, ecke=.13, weg=GW,
          eg=[('f', Z[0], 1.02, 3.45), ('f', Z[1], 1.02, 3.45), ('f', Z[2], 1.02, 3.45), ('f', Z[3], 1.02, 3.45), ('h', Z[4], 1.12, 3.20)])
    rohr(g, w, .12, GW(0), 14.4, .10, .055)
    rohr(g, w, L - .10, GW(L), 14.4, .10, .055)
    # Dach: Grate an den beiden Ostecken, dahinter laufen die Firste von Front und Salzgasse auseinander
    q = schnitt_s
    tc = next(float(t) for t in np.arange(.8, 6, .01) if q(HO, H33, t) >= q(HO, S33, t))
    pr = Profil(*sorted(set(P33.P[:3] + [(tc, P33.y(tc))])), P33.P[3])
    ro = lambda t: q(H33, HO, t) if t <= tc else q(H33, S33, t)
    ls = lambda t: q(S33, HO, t) if t <= tc else q(S33, H33, t)
    dach(g, H33, 0, H33.L, pr, rechts=ro)
    dach(g, S33, 0, S33.L, pr, links=ls)
    dach(g, HO, 0, HO.L, Profil(*[p for p in pr.P if p[0] <= tc + 1e-6]), links=lambda t: q(HO, H33, t), rechts=lambda t: q(HO, S33, t))
    for (t0, y0), (t1, y1) in zip(pr.P[:pr.f + 1], pr.P[1:pr.f + 1]):
        first(g, _r(H33, ro(t0), y0 + .02, -t0), _r(H33, ro(t1), y1 + .02, -t1))
        if t0 < tc - .01:
            first(g, _r(S33, ls(t0), y0 + .02, -t0), _r(S33, ls(t1), y1 + .02, -t1))
    ga = lambda w, s, y, kl=False: kopfgaube(g, w, s, .12 - pr.t(y), y, klein=kl)
    for s in Z[1:4]:
        ga(S33, s, 16.05)
        ga(S33, s, 18.85, True)
    for s in (3.6, 5.6):
        ga(S33, s, 21.6, True)
    for s in (X[0], X[4] - .2):
        ga(H33, s, 16.05)
    for s in X[1:4]:
        ga(H33, s, 19.0, True)
    for s in (X[1] + .3, X[2] + .6):
        ga(H33, s, 21.6, True)
    ga(HO, HO.L * .31, 16.05)
    ga(HO, HO.L * .69, 16.05)
    ga(HO, HO.L / 2, 18.95, True)
    brandwand(g, H33, .12, P33, .25, .26, unten=3.0)
    brandwand(g, S33, S33.L - .12, P33, .25, .26, unten=2.0)
    kamin(g, H33, L * .42, 5.2, 23.6, 26.4, mat=f)
    kamin(g, H33, 1.1, 5.6, 23.6, 26.4, mat=f)


def salzost(g):
    """Loggienhaus, orangefarbenes Haus und zwei helle Neubauten"""
    w, L = SL, SL.L
    B = [(4.85, 7.15), (8.10, 10.45), (11.40, 13.80)]
    neubauwand(g, w, L, [(2.15, 2.75, y0, y1, 'b') for y0, y1 in B] + [(5.75, 2.75, y0 - .05, y1 + .05, 'o') for y0, y1 in B], 4.35, 14.6, 'PutzFlieder')
    y = GW(11.9 + L / 2)
    O = []
    for s, br in ((2.15, 2.9), (5.75, 2.9)):
        o = Op(s, br, y + .10, 3.75)
        g.raum = 4
        g.fenster(w, o, .35, frame=None, mat='PutzFlieder', cols=2, rows=2, bar=.06, rahmen=.07, glas='GlasHaus', holz='RahmenGrau', **KP)
        g.raum = 0
        O.append(o)
    lochwand(g, w, 0, L, -.8, 4.35, O, mat='PutzFlieder', **KW)
    for y in (4.40, 7.62, 10.92, 14.35):
        g.sweep('PutzHell', [(0, 0), (L, 0)], [(0, y - .10), (.05, y - .09), (.05, y + .09), (0, y + .11)], w=w, caps=True, **KP)
    pl = Profil((-.12, 14.60), (1.3, 19.6), (3.4, 21.3), (8.5, 21.2))
    dach(g, w, 0, L, pl, 'BiberGrau')
    reihengaube(g, w, L / 2, L - .5, 3, 2.35, 14.95, pl)
    reihengaube(g, w, L * .42, L * .62, 2, 1.85, 18.15, pl)
    # orangefarbenes Haus
    w, L, k = SO, SO.L, 'PutzLachs'
    X = [1.35, 3.38, 5.40, 7.42]
    weg = lambda s: GW(19.6 + s)
    front(g, w, X, [(5.10, 6.80), (8.35, 10.10), (11.65, 13.35)], 1.0, 4.30, 15.3, k, holz=HW, feld=WE, ecke=0, traufhoch=.62, weg=weg,
          eg=[('h', X[0], 1.10, 3.05), ('f', X[1], 1.35, 3.35), ('f', X[2], 1.35, 3.35), ('f', X[3], 1.35, 3.35)], eg_mat=k)
    dach(g, w, 0, L, PS)
    for s in X:
        kopfgaube(g, w, s, .12 - PS.t(15.95), 15.95)
        kopfgaube(g, w, s, .10 - PS.t(18.35), 18.35, klein=True)
    brandwand(g, w, .13, Profil(PS.P[0], PS.P[1], PS.P[2], (7.5, 20.6)), .30, .26, unten=2.5)
    brandwand(g, w, L - .13, Profil(PW_.P[0], PW_.P[1], PW_.P[2], (9.0, 22.6)), .30, .26, unten=3.0)
    rohr(g, w, .16, weg(0), 14.5, .10, .055)
    # helle Neubauten
    for w, n, k, s0 in ((SW, 4, 'PutzWeiss', 28.3), (SV, 6, 'PutzHell', 35.5)):
        L = w.L
        st = (L - .5) / n
        X = [.25 + st * (i + .5) for i in range(n)]
        neubauwand(g, w, L, [(s, .98, y0, y1, 'b') for s in X for y0, y1 in ((4.80, 7.10), (7.95, 10.25), (11.10, 13.35))] + [(s, .98, 14.05, 15.15, 'f') for s in X], 4.2, 15.3, k)
        O = []
        for i in range(n // 2):
            s = .25 + 2 * st * (i + .5)
            o = Op(s, 2 * st - .75, GW(s0 + s) + (.05 if i == 0 else .32), 3.70)
            g.raum = 4
            g.fenster(w, o, .40, frame=None, mat=k, cols=3, rows=2, bar=.06, rahmen=.07, glas='GlasHaus', holz='RahmenGrau', **KP)
            g.raum = 0
            O.append(o)
        lochwand(g, w, 0, L, -.9, 4.2, O, mat=k, **KW)
        for y in (4.25, 10.70):
            g.sweep('PutzHell', [(0, 0), (L, 0)], [(0, y - .10), (.06, y - .09), (.06, y + .09), (0, y + .11)], w=w, caps=True, **KP)
        traufe(g, w, 0, L, 15.6, 0, 'PutzHell', .35, .28)
        dach(g, w, 0, L, PW_, 'Biber')
        for i in range(2 if n == 4 else 3):
            reihengaube(g, w, L * (i + .5) / (2 if n == 4 else 3), 2.3, 3, 1.95, 16.0, PW_)
    brandwand(g, SV, .13, PW_, .25, .26)


def innen(g):
    """Flachdächer und kleine Höfe zwischen den Häuserzeilen"""
    H = [E_(*p) for p in ((945.6, -113.4), (948.6, -112.6), (951.0, -117.2), (946.6, -121.6), (941.2, -120.0))]
    P = [H23.xz(0, -10.2), H27.xz(0, -10.2), H31.xz(0, -10.2), H33.xz(0, -9.4), S33.xz(S33.L, -9.4), SL.xz(SL.L, -8.3), SO.xz(SO.L / 2, -7.3), SW.xz(0, -7.3), SW.xz(SW.L, -8.8), SV.xz(SV.L, -8.8), E_(931.0, -121.0)]
    P = [tuple(float(v) for v in p) for p in P]
    deck(g, 'Dachbahn', P, 18.9, [H], age=.4, ash=0)
    K = H if flaeche2(H) > 0 else H[::-1]
    for a, b in zip(K, K[1:] + K[:1]):
        hofwand(g, [a, b], .7, 18.95, [(1.6, 3.4), (5.2, 6.9), (8.7, 10.4), (12.2, 13.8), (15.6, 17.1)], step=2.8)
    g.poly('Platten', [(x, 1.0, z) for x, z in H], n=(0, 1, 0), age=.5, ash=0)
    block(g, [E_(932.2, -115.4), E_(944.0, -111.4), E_(943.4, -119.2), E_(934.0, -121.4)], 17, 22.4, 'PutzHell')
    # Rückwände, wo das Dach höher endet als das Flachdach
    for w, y in ((SL, 21.2), (SW, 23.1), (SV, 23.1), (S33, 21.3), (H33, 21.3), (SO, 19.0)):
        t = {21.2: 8.5, 23.1: 9.0, 21.3: 9.6, 19.0: 7.5}[y]
        a = schnitt_s(S33, H33, t) if w is S33 else 0              # hinter dem Eckhaus treffen sich beide Rückwände in der Kehle
        b = schnitt_s(H33, S33, t) if w is H33 else w.L
        r = Wand([w.xz(b, -t), w.xz(a, -t)])
        g.panel(r, 0, r.L, 18.6, y + .04, [], 0, 'PutzHell', **KW)


def kollision(g):
    kasten(g, F + G + [E_(931.0, -121.0)], -.8, 21)


def bau():
    g = Geo()
    doppelhaus(g)
    haus27(g)
    haus29(g)
    haus31(g)
    haus33(g)
    salzost(g)
    innen(g)
    kollision(g)
    return umfaerben(g, 'Biber', 'BiberNeu')


def strahler():
    return []
