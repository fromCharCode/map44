"""Rampische Straße 1 bis 7 mit den Eckhäusern An der Frauenkirche 13 und 14: Westteil des Blocks zwischen Rampischer Straße und Salzgasse.

Eckhaus mit Erker auf der abgeschrägten Ecke, graues und lachsfarbenes Haus, Hotel mit dreigeschossigem Erker (Nr. 7), an der Frauenkirche
das graublaue Haus mit vier Achsen und das große hellgrüne Eckhaus, zur Salzgasse zwei Neubauten. Grundriss LoD2, Achsen und Höhen aus
entzerrten Frontalfotos, Dachprofile aus dem Oberflächenmodell.
"""
from barocklib import *
from barocklib import _r

OX, OZ, OY = 868.0, -132.0, 0.0
INFO = {"file": "rampische_a.glb", "x": OX, "z": OZ, "y": OY, "yaw": 0.0, "teilhoehe": 30.0, "zelle": 24.0, "boden": .9,
        "notes": "Rampische Straße 1 bis 7, An der Frauenkirche 13 und 14: Grundriss LoD2, Achsen und Höhen aus entzerrten Fotos."}
ANSICHTEN = {}


def E_(x, z):
    return (x - OX, z - OZ)


def auf_(a, b, s):
    """Punkt s Meter hinter a auf der Strecke a–b"""
    l = math.dist(a, b)
    return (a[0] + (b[0] - a[0]) * s / l, a[1] + (b[1] - a[1]) * s / l)


K0, K1, K2 = E_(848.6, -119.5), E_(857.0, -117.3), E_(884.0, -111.7)
S0, S1, S2 = E_(847.5, -121.2), E_(850.6, -137.9), E_(851.3, -151.1)
N1 = E_(887.0, -154.2)
B35, B57 = auf_(K1, K2, 9.5), auf_(K1, K2, 16.5)
W14 = auf_(S1, S0, 8.5)
NA, NB = auf_(N1, S2, 7.6), auf_(N1, S2, 15.2)
H1, H3, H5, H7 = Wand([K0, K1]), Wand([K1, B35]), Wand([B35, B57]), Wand([B57, K2])
H1W, H14, H13 = Wand([W14, S0]), Wand([S1, W14]), Wand([S2, S1])
HE = Wand([S0, K0])                                                # abgeschrägte Ecke
H13N, HS, HV = Wand([NB, S2]), Wand([NA, NB]), Wand([N1, NA])      # Salzgasse: Eckhaus, Hotelrückseite, hellblaues Haus
P1 = Profil((-.42, 15.22), (1.3, 20.4), (2.2, 21.05), (5.0, 23.0), (8.5, 21.2))
P7 = Profil((-.42, 18.17), (.9, 22.4), (5.2, 26.1), (11.0, 22.2))
P14 = Profil((-.42, 18.35), (1.3, 22.7), (5.4, 24.7), (9.8, 22.4))
P13 = Profil((-.42, 19.87), (1.3, 24.3), (5.0, 26.7), (8.6, 25.3))
PV = Profil((-.30, 18.92), (1.3, 23.9), (5.0, 25.8), (8.6, 24.6))
OG1 = [(5.25, 7.0), (8.75, 10.55), (12.3, 13.6)]


def eckhaus(g):
    """Nr. 1: zwei gleiche Fronten mit fünf Achsen, dazwischen der Erker"""
    for w, X in ((H1, (.95, 2.62, 4.25, 5.88, 7.55)), (H1W, (.95, 2.62, 4.25, 5.88, 7.55))):
        L = w.L
        X = [x * L / 8.5 for x in X]
        m = (1, 2, 3)
        front(g, w, X, OG1, .95, 4.45, 15.2, 'PutzCosel', mitte=m, ris=(X[1] - .82, X[3] + .82), feld='PutzCosel', zwischen=False,
              schmuck=({'h': 0}, {'h': 0}, {'h': 0}), fas=.16,
              eg=[('f', X[0], .95, 3.55), ('b', X[1], .92, 3.55), ('g', X[2], .92, 3.55), ('b', X[3], .92, 3.55), ('f', X[4], .95, 3.55)])
        # Gesimszüge, die an den Seiten glatt und über den drei Mittelachsen gebogen laufen
        for y, h, art, orn, u in ((7.86, .34, 'seg', ('ta_kart', 'co_bluetenkart', 'ta_kart'), 7.13), (11.55, .46, 'kiel', ('ta_maske_a', 'ta_maske_b', 'ta_maske_a'), 10.72)):
            P = [(0, y)]
            for i in m:
                P = zug(P, art, X[i], .76, y, h)
            gesimszug(g, w, P + [(L, y)], .17, .72, .06)
            for i, o in zip(m, orn):
                zier(g, w, o, X[i], u, y + h - .20, .08, 1.35)
        for i in m:
            zier(g, w, 'ta_muschel', X[i], 13.80, 14.12, .08, .55)
        lisene(g, w, 0, .22, 4.5, 14.5)
        lisene(g, w, L - .22, L, 4.5, 14.5)


def ecke(g):
    """Erker und Haustür auf der abgeschrägten Ecke"""
    w, L = HE, HE.L
    m = L / 2
    o = erker(g, w, m, 1.86, .92, [(4.62, 5.35, 7.25, 8.45), (8.45, 9.05, 10.95, 12.05)], 3.95, saeulen=True, br=1.12, bs=.46, felder=('ta_ranke', 'ta_ranke'), spitze=('balkon', .92), sch=.18, gesims=.62)
    e = erkerwand(w, m, 1.86, .92, .18)
    for y in (7.36, 11.02):
        zier(g, e, 'ta_kart', (e.c[1] + e.c[2]) / 2, y, y + .62, .06, 1.1)
    t = fenster(g, w, m, .92, 12.15, 14.0, 0, 'profil', HB, 3, spal=2, tief=.2)
    zier(g, w, 'ta_kart_portal', m, 14.05, 14.80, .02, 1.1)
    lochwand(g, w, 0, L, 4.2, 14.5, [o, t], mat=WE, **KW)
    # Haustür im Bogen, seitlich zwei große Konsolen
    q = Op(m, 1.05, WEG - .25, 2.95, 'arch')
    g.fenster(w, q, .34, frame=[(.16, 0), (.16, .06), (.05, .06), (0, .03)], mat=WE, glas=None, **KP)
    tuer(g, w, m, 1.02, WEG + .04, 2.95, -.34, 2, 3, 'TuerHolz')
    S_ = q.ss(w.ds)
    g.raum = 2
    g.between(w, S_, np.full(len(S_), 2.95), q.hi(S_), -.30, 'GlasHaus', age=0, ash=0)
    g.raum = 0
    lochwand(g, w, 0, L, FUSS, 4.25, [q], mat=WE, **KW)
    for x in (.17, L - .17):
        flaeche(g, w, x - .15, x + .15, FUSS, 1.5, 0, .10, KT, 'flrt', 'SteinHell')
        flaeche(g, w, x - .13, x + .13, 1.5, 3.45, 0, .07, KP, 'flr')
        k = 1.25
        figur(g, 'ta_konsole', w, x, 3.02, .05, k)
    g.sweep(WE, [(0, 0), (L, 0)], [(0, 4.05), (.05, 4.07), (.08, 4.2), (.15, 4.28), (.17, 4.40), (0, 4.46)], w=w, caps=True, **KG)
    traufe(g, w, 0, L, 15.2)
    # Zwerchhaus in der Mansarde
    bogengaube(g, w, m, .26, 15.58, .84, 2.35, 3.2, .30, .30, stich=.30, giebel=.28, dachmat='Biber', reihen=4)


def dachecke(g):
    """Dächer des Eckhauses: beide Fronten treffen sich über der Abschrägung"""
    tc = None
    for t in np.arange(.5, 6, .01):
        if schnitt_s(HE, H1, t) <= schnitt_s(HE, H1W, t):
            tc = float(t)
            break
    pr = Profil(*sorted(P1.P[:2] + [(tc, P1.y(tc))] + [P1.P[3]]), P1.P[4])
    li = lambda t: schnitt_s(H1, HE, t) if t <= tc else schnitt_s(H1, H1W, t)
    re = lambda t: schnitt_s(H1W, HE, t) if t <= tc else schnitt_s(H1W, H1, t)
    dach(g, H1, 0, H1.L, pr, links=li)
    dach(g, H1W, 0, H1W.L, pr, rechts=re)
    dach(g, HE, 0, HE.L, Profil(*[(t, y) for t, y in pr.P if t <= tc + 1e-6]), links=lambda t: schnitt_s(HE, H1W, t), rechts=lambda t: schnitt_s(HE, H1, t))
    for (t0, y0), (t1, y1) in zip(pr.P[:pr.f + 1], pr.P[1:pr.f + 1]):  # Gratziegel
        first(g, _r(H1, li(t0), y0 + .02, -t0), _r(H1, li(t1), y1 + .02, -t1))
        if t0 < tc - .01:
            first(g, _r(H1W, re(t0), y0 + .02, -t0), _r(H1W, re(t1), y1 + .02, -t1))
    for w, m in ((H1, 4.35), (H1W, 4.15)):
        bandgaube(g, w, m, 4, .68, .92, 16.15, P1)
        bandgaube(g, w, m, 4, .68, .78, 18.45, P1, rand=.12)
        bandgaube(g, w, m + .1, 3, .52, .42, 20.75, P1, neig=.12, sturz=.10, rand=.10)
    kamin(g, H1, 7.7, 5.4, 21.8, 24.1)
    kamin(g, H1W, 1.0, 5.4, 21.8, 24.1)


def haus3(g):
    w, L = H3, H3.L
    X, k = (1.5, 3.6, 5.45, 7.5), 'PutzTaube'
    front(g, w, X, [(5.2, 7.0), (8.75, 10.6), (12.35, 13.65)], .98, 4.42, 15.2, k, holz=HW, mitte=(1, 2), ris=(2.62, 6.42), schmuck=(
        dict(art='seg', orn='lh_muschel', h=1.12), dict(art='giebel', orn=('co_quer_l', 'co_quer_r'), h=1.12), dict(orn=None)), eg=[('g', X[0], 1.02, 3.72, .16), ('f', X[1], 1.02, 3.72, .16), ('f', X[2], 1.02, 3.72, .16), ('f', X[3], 1.02, 3.72, .16)])
    flaeche(g, w, 2.62, 6.42, 4.5, 4.62, .06, .075, KP, 'f')
    for s in X[1:3]:
        zier(g, w, 'ta_ranke', s, 13.80, 14.45, .08, 1.35)
    for a, b in ((0, .62), (L - .62, L)):
        lisene(g, w, a, b, 4.5, 14.5, orn='ta_blumen', oh=1.5)
    dach(g, w, 0, L, P1)
    bandgaube(g, w, L / 2, 4, .78, .92, 16.15, P1, holz=HW)
    bandgaube(g, w, L / 2, 4, .78, .78, 18.45, P1, holz=HW, rand=.12)
    for x in (2.7, 4.75, 6.8):
        bandgaube(g, w, x, 2, .42, .50, 21.0, P1, holz=HW, neig=.14, sturz=.10, rand=.08, teil=.06)
    kamin(g, w, .55, 5.4, 21.8, 24.3)
    brandwand(g, w, 0, P1)


def haus5(g):
    w, L = H5, H5.L
    X, k = (1.05, 3.45, 5.85), 'PutzLachs'
    m = X[1]
    e = erker(g, w, m, 1.95, .78, [(4.75, 5.40, 7.15, 8.30), (8.30, 8.95, 10.75, 11.75)], 3.92, holz=HW, br=1.12, bs=.34, felder=('ta_ranke', 'co_bluetenkart'), spitze=('balkon', .92), saeulen=True)
    og = [(5.2, 7.0), (8.75, 10.6), (12.35, 13.65)]
    t = fenster(g, w, m, 1.02, 11.85, 13.8, 0, 'profil', HW, 3, tief=.2, spal=2)
    front(g, w, X, og, .98, 4.42, 15.4, k, holz=HW, mitte=(1,), extra=[e, t], ohne={(1, 0), (1, 1), (1, 2)}, ecke=.12, eg=[('g', X[0], 1.25, 3.75, .32), ('b', X[1], 1.35, 3.75, .32), ('g', X[2], 1.25, 3.75, .32)], eg_mat=k)
    flaeche(g, w, m - .98, m - .50, 11.76, 14.6, 0, .03, KP, 'flr')
    flaeche(g, w, m + .50, m + .98, 11.76, 14.6, 0, .03, KP, 'flr')
    zier(g, w, 'co_bluetenkart', m, 13.95, 14.65, .03, 1.2)
    for a, b in ((0, .30), (L - .45, L)):
        lisene(g, w, a, b, 4.5, 14.7, orn='ta_schild' if b - a > .4 else None, oh=1.3)
    pr = Profil((-.42, 15.42), *P1.P[1:])
    dach(g, w, 0, L, pr)
    bandgaube(g, w, m, 3, .95, .95, 16.3, pr, holz=HW, mat='PutzLachs', teil=.55)
    bandgaube(g, w, m, 5, .62, .78, 18.45, pr, holz=HW, rand=.12)
    bandgaube(g, w, m + .2, 3, .62, .42, 20.85, pr, holz=HW, neig=.12, sturz=.10, rand=.10)
    kamin(g, w, .5, 5.4, 21.8, 24.3)
    brandwand(g, w, 0, pr)


def haus7(g):
    """hellgrünes Hotel: Erker über drei Geschosse auf muschelförmiger Konsole, Mezzanin, Eckvorlagen mit Bandelwerk"""
    w, L = H7, H7.L
    m, st = L / 2, 1.94
    X, k = [m + i * st for i in (-2, -1, 0, 1, 2)], 'PutzGruen'
    e = erker(g, w, m, 2.05, .95, [(4.95, 5.75, 7.85, 8.70), (8.70, 9.45, 11.45, 12.35), (12.35, 13.05, 14.35, 15.35)], 3.98, br=1.32, bs=.44, felder=('ta_ranke', 'ta_ranke', 'ta_ranke'), rippen=11, spitze=('balkon', .75), saeulen=True, sch=.12)
    og = [(5.75, 7.70), (9.45, 11.35), (13.05, 14.38), (16.15, 17.25)]
    t = fenster(g, w, m, 1.0, 15.45, 17.3, 0, 'profil', HB, 3, tief=.2, spal=2)
    front(g, w, X, og, 1.02, 4.95, 18.15, k, mitte=(0, 1, 2, 3, 4), extra=[e, t], ohne={(2, f) for f in range(4)}, zahn=True, schmuck=(
        dict(orn='ta_kart_muschel', h=1.12), dict(orn='co_bluetenkart', h=.92), dict(orn=None), dict(bank=False)), fas=.17, traufhoch=.72,
        eg=[('f', X[0], 1.18, 3.85, .34), ('g', X[1], 1.42, 3.85, .36), ('g', X[2], 1.55, 3.85, .36), ('f', X[3], 1.42, 3.85, .36), ('f', X[4], 1.18, 3.85, .34)], eg_mat=k, eg_rahmen=k)
    g.sweep(WE, [(0, 0), (L, 0)], [(0, 14.95), (.04, 14.97), (.06, 15.12), (.18, 15.20), (.20, 15.32), (0, 15.38)], w=w, caps=True, **KG)
    for i, s in enumerate(X):
        if i != 2:
            for y, q in ((7.80, 1.28), (11.45, 1.28)):             # Rankenvoluten seitlich der Bekrönung
                zier(g, w, 'ta_ranke', s, y + .12, y + .62, .02, q)
            zier(g, w, 'ta_kart', s, 14.42, 14.94, .02, 1.2)
            schlussstein(g, w, s, 17.24, 17.62, .46, .30, .10, .25, WE, .05)
    vor, g.grp = g.grp, 'nah'
    n = int(L / .26)
    for i in range(n):                                             # Zahnschnitt unter dem Gurtgesims
        x = L * (i + .5) / n
        if abs(x - m) > 1.15:
            flaeche(g, w, x - .07, x + .07, 4.66, 4.78, .05, .15, KG, 'flrb')
    g.grp = vor
    for a, b in ((.0, .72), (L - .72, L)):
        lisene(g, w, a, b, 5.0, 14.9, 0, WE, .05)
        flaeche(g, w, a + .10, b - .10, 5.35, 14.0, .05, .065, KP, 'flrtb', k)
        for y0, y1, o in ((5.5, 6.9, 'ta_schild'), (7.3, 8.9, 'ta_blumen'), (9.4, 10.8, 'ta_schild'), (11.2, 12.8, 'ta_blumen')):
            zier(g, w, o, (a + b) / 2, y0, y1, .065, .46)
        zier(g, w, 'ta_kart', (a + b) / 2, 14.05, 14.85, .05, .74)
        lisene(g, w, a, b, 15.4, 17.5, 0, WE, .05, orn='ta_kart_portal', oh=.9)
    dach(g, w, 0, L, P7)
    for i, s in enumerate(X):
        kopfgaube(g, w, s, .12 - P7.t(18.8), 18.8)
    for i in (-1.5, -.5, .5, 1.5):
        kopfgaube(g, w, m + i * st, -P7.t(23.1) + .02, 23.2, klein=True)
    for s, b in ((0, 1), (L, -1)):                                 # weiße Giebel über den niedrigeren Nachbarn
        brandwand(g, w, s + b * .14, P7, .35, .30, unten=5.2)
    kamin(g, w, .5, 5.6, 25.0, 27.4)


def haus14(g):
    """graublaues Haus: vier Achsen, die beiden mittleren geschmückt, darüber ein glattes Vollgeschoss"""
    w, L = H14, H14.L
    X, k = (1.45, 3.38, 5.18, 7.10), 'PutzBlaugrau'
    front(g, w, X, [(5.5, 7.3), (9.3, 11.2), (12.9, 14.65), (16.45, 17.75)], 1.0, 4.42, 18.35, k, holz=HW, mitte=(1, 2), ris=None, schmuck=(
        dict(art='seg', orn='ta_kart', h=1.22), dict(art='giebel', orn='ta_kart_muschel', h=1.22), dict(orn=None)), traufhoch=.55,
        eg=[('b', X[0], 1.15, 3.6), ('g', X[1], 1.15, 3.6), ('b', X[2], 1.15, 3.6), ('b', X[3], 1.15, 3.6)])
    g.sweep(WE, [(0, 0), (L, 0)], [(0, 15.42), (.04, 15.44), (.05, 15.62), (.17, 15.70), (.19, 15.84), (0, 15.90)], w=w, caps=True, **KG)
    for s in X[1:3]:
        zier(g, w, 'ta_muschel', s, 14.84, 15.36, .02, 1.3)
    for a, b in ((0, .42), (L - .42, L)):
        lisene(g, w, a, b, 4.5, 15.4, orn='ta_schild', oh=1.4)
    dach(g, w, 0, L, P14)
    bandgaube(g, w, L / 2, 5, .82, 1.0, 19.35, P14, holz=HW)
    bandgaube(g, w, L / 2, 5, .82, .85, 21.6, P14, holz=HW, rand=.12, dachmat='Zink')
    bandgaube(g, w, L / 2 - .4, 4, .58, .42, 23.2, P14, holz=HW, neig=.10, sturz=.08, rand=.10)
    brandwand(g, w, L, P14, unten=3.6)
    kamin(g, w, L / 2 + .8, 5.6, 23.5, 26.0)


def haus13(g):
    """großes hellgrünes Eckhaus: glatte Rahmen, helle Putzspiegel, Sandsteinbögen im Erdgeschoss"""
    k = 'PutzSalbei'
    og = [(5.4, 7.75), (9.55, 11.70), (13.35, 15.45), (16.95, 18.5)]
    for w, n in ((H13, 6), (H13N, 9)):
        L = w.L
        st = (L - 1.0) / n
        X = [.5 + st * (i + .5) for i in range(n)]
        front(g, w, X, og, 1.16, 4.72, 19.85, k, feld='PutzKur', fas=.17, ecke=0, traufhoch=.62, bogen={3: .14},
              eg=[('b' if i % 3 != 1 else 'g', s, 1.22, 3.95, .20) for i, s in enumerate(X)], eg_rahmen='SteinOcker', sockel='SteinOcker', eg_mat=k, weg=(lambda s: .65 + .02 * s) if w is H13 else (lambda s: .28 + .018 * s))
    q = schnitt_s
    dach(g, H13, 0, H13.L, P13, links=lambda t: q(H13, H13N, t))
    dach(g, H13N, 0, H13N.L, P13, rechts=lambda t: q(H13N, H13, t))
    for (t0, y0), (t1, y1) in zip(P13.P[:P13.f + 1], P13.P[1:P13.f + 1]):
        first(g, _r(H13, q(H13, H13N, t0), y0 + .02, -t0), _r(H13, q(H13, H13N, t1), y1 + .02, -t1))
    for w, n, ab in ((H13, 6, 0), (H13N, 9, 0)):
        st = (w.L - 1.0) / n
        for i in range(n):
            s = .5 + st * (i + .5)
            kopfgaube(g, w, s, .12 - P13.t(20.6), 20.6)
        for i in range(n - 1):
            s = .5 + st * (i + 1)
            if (w is H13 and s > 2.6) or (w is H13N and s < w.L - 2.6):
                kopfgaube(g, w, s, -P13.t(22.9) + .10, 23.0, klein=False)
    brandwand(g, H13, H13.L, P13, unten=3.2)
    brandwand(g, H13N, 0, P13, unten=2.0)
    for w, s in ((H13, 6.0), (H13, 11.5), (H13N, 6.0), (H13N, 13.0)):
        kamin(g, w, s, 5.3, 25.6, 28.0)


def salzgasse(g):
    """zwei Neubauten: hellblaues Haus mit schmalen und breiten Fenstern, graue Rückseite des Hotels"""
    G = [(5.0, 7.2), (8.55, 10.75), (12.1, 14.3), (15.65, 17.75)]
    w, L = HV, HV.L
    ops = []
    for y0, y1 in G:
        for s, br in ((1.15, .62), (2.75, 1.25), (4.45, .62), (6.25, .95)):
            f = br > 1.1
            ops.append(fenster(g, w, s, br, y0 - (.45 if f else 0), y1, 0, 'glatt', 'RahmenGrau', 3, 'PutzWeiss', .07, spal=2, reihen=(1, 1), quer=.72, vorn=.02))
            if f:
                gelaender(g, w, s, br, y0 - .45, .95)
    lochwand(g, w, 0, L, 4.3, 18.4, ops, mat='PutzHimmel', **KW)
    erdgeschoss(g, w, L, [('b', 1.7, 1.9, 3.75), ('g', 4.2, 1.1, 3.75), ('b', 6.1, 1.5, 3.75)], 4.5, 'PutzHimmel', rahmen=None, holz='RahmenGrau', weg=lambda s: .015 * s)
    traufe(g, w, 0, L, 18.9, mat='PutzWeiss', hoch=.45, aus=.30)
    dach(g, w, 0, L, PV, 'Schiefer')
    for i in range(3):
        kastengaube(g, w, 1.5 + i * 2.3, 1.15, 1.75, 19.9, PV)
    w, L = HS, HS.L
    ops = []
    for y0, y1 in G:
        for s, br in ((1.35, 1.0), (3.75, 1.35), (6.15, 1.0)):
            f = br > 1.1
            ops.append(fenster(g, w, s, br, y0 - (.45 if f else 0), y1, 0, 'ohne', 'RahmenGrau', 3, 'PutzHell', .07, spal=2, reihen=(1, 1), quer=.72))
            if f:
                gelaender(g, w, s, br, y0 - .45, .95)
    lochwand(g, w, 0, L, 4.3, 18.4, ops, mat='PutzTaube', **KW)
    erdgeschoss(g, w, L, [('b', 1.5, 1.5, 3.55), ('b', 5.4, 3.0, 3.75)], 4.5, 'PutzTaube', rahmen=None, holz='RahmenGrau', weg=lambda s: .12 + .018 * s)
    traufe(g, w, 0, L, 18.9, mat='PutzHell', hoch=.45, aus=.30)
    dach(g, w, 0, L, PV, 'Schiefer')
    for i in range(3):
        kastengaube(g, w, 1.35 + i * 2.4, 1.15, 1.75, 19.9, PV)


HOF = [E_(861.3, -139.2), E_(866.3, -139.7), E_(867.0, -130.0), E_(862.0, -129.3)]


def innen(g):
    """Dachlandschaft im Blockinneren: Flachdach, Rückwände der Dächer, kleiner Hof mit Terrasse"""
    R = [K0, K1, K2, N1, S2, S1, S0]
    R = R if flaeche2(R) < 0 else R[::-1]
    A = gehrung(R, -6.6)
    A = [A[i] for i in range(len(A)) if R[i] not in (K0, S0)] + [tuple(np.mean([A[i] for i in range(len(A)) if R[i] in (K0, S0)], 0))]
    c = np.mean(A, 0)
    A.sort(key=lambda p: math.atan2(p[1] - c[1], p[0] - c[0]))
    ost = lambda p: auf_(K2, N1, (np.array(p) - K2) @ (np.array(N1) - K2) / math.dist(K2, N1))
    A = [ost(p) if p[0] > 6 else p for p in A]                     # bis an die Grenze zum Hotelbau
    deck(g, 'Dachbahn', A, 21.35, [HOF], age=.4, ash=0)
    # Aufbauten: Lüftung, Oberlichter und das kleine Ziegeldach östlich des Hofs
    for (x, z), (a, b, h), m in (((873.5, -141.0), (2.2, 1.3, 1.5), 'BlechWeiss'), ((879.5, -141.6), (1.4, 1.3, 1.2), 'BlechWeiss'), ((871.0, -125.5), (1.2, .8, .9), 'BlechWeiss'), ((880.5, -128.0), (1.6, 1.1, 1.1), 'Zink')):
        c = E_(x, z)
        schacht(g, Wand([(c[0] - a, c[1] - b), (c[0] + a, c[1] - b)]), 0, 2 * a, 21.3, 21.35 + h, 0, 2 * b, m, **N0)
    for i in range(4):
        c = E_(872.0 + i * 3.2, -134.6)
        schacht(g, Wand([(c[0] - .6, c[1]), (c[0] + .6, c[1])]), 0, 1.2, 21.3, 21.62, 0, 1.7, 'Zink', **N0)
        g.poly('GlasDach', [(c[0] + u, 21.64, c[1] + v) for u, v in ((-.5, .1), (.5, .1), (.5, 1.6), (-.5, 1.6))], n=(0, 1, 0), **N0)
    for i in range(4):
        q = [HOF[(i + 1) % 4], HOF[i]]
        if flaeche2(HOF) < 0:
            q = q[::-1]
        hofwand(g, q[::-1], 5.8, 21.4, [(6.2, 8.1), (9.6, 11.4), (13.0, 14.8), (16.4, 18.1)])
    g.poly('Platten', [(x, 5.8, z) for x, z in HOF], n=(0, 1, 0), age=.5, ash=0)
    for w, pr, a, b in ((H13, P13, 8.6, H13.L), (H13N, P13, 0, H13N.L - 8.6), (HS, PV, 0, HS.L), (HV, PV, 0, HV.L)):
        t, y = pr.P[-1]
        r = Wand([w.xz(b, -t), w.xz(a, -t)])
        n = max(1, int(r.L / 2.6))
        ops = []
        for i in range(n):
            o = Op(r.L * (i + .5) / n, 1.1, 22.0, y - .5)
            g.fenster(r, o, .12, frame=None, mat='PutzWeiss', cols=2, rows=1, bar=.05, rahmen=.05, glas='GlasHaus', holz=HW, **KP)
            ops.append(o)
        g.panel(r, 0, r.L, 21.2, y + .03, ops, 0, 'PutzWeiss', **KW)


def rohre(g):
    for w, s, y in ((H1, H1.L - .05, 14.4), (H3, H3.L - .06, 14.4), (H1W, .06, 14.4), (H14, .06, 17.6)):
        rohr(g, w, s, 1.0, y, .13, .055)


def kollision(g):
    kasten(g, [K0, K1, K2, N1, S2, S1, S0], 0, 20)


def bau():
    g = Geo()
    eckhaus(g)
    ecke(g)
    dachecke(g)
    haus3(g)
    haus5(g)
    haus7(g)
    haus14(g)
    haus13(g)
    salzgasse(g)
    innen(g)
    rohre(g)
    kollision(g)
    return umfaerben(g, 'Biber', 'BiberNeu')


def strahler():
    return []
