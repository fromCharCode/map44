"""An der Frauenkirche 16 bis 19: Nordfront des Quartiers III am Neumarkt, östlicher Teil.

Schmales gelbes Haus mit Erker (Nr. 16), breites graues Haus mit Korbbogenportal (Nr. 17), Neubau aus hellem Stein mit blauem Ziegeldach (Nr. 18)
und orangefarbenes Haus mit Gurtgesimsen (Nr. 19). Grundriss LoD2, Achsen und Höhen aus entzerrten Fotos, Dachprofile aus dem Oberflächenmodell.
"""
from barocklib import *
from barocklib import _r

OX, OZ, OY = 827.0, -99.0, 0.0
INFO = {"file": "quartier3_a.glb", "x": OX, "z": OZ, "y": OY, "yaw": 0.0, "teilhoehe": 32.0, "zelle": 26.0, "boden": .6,
        "notes": "An der Frauenkirche 16 bis 19: Grundriss LoD2, Achsen und Höhen aus entzerrten Fotos, Dächer nach dem Oberflächenmodell."}
ANSICHTEN = {}


def E_(x, z):
    return (x - OX, z - OZ)


def auf_(a, b, s):
    l = math.dist(a, b)
    return (a[0] + (b[0] - a[0]) * s / l, a[1] + (b[1] - a[1]) * s / l)


A0, A1, A2, A3 = E_(843.25, -106.49), E_(837.55, -106.71), E_(827.05, -107.00), E_(810.67, -107.54)
B89 = auf_(A2, A3, 8.0)
H16, H17, H18, H19 = Wand([A0, A1]), Wand([A1, A2]), Wand([A2, B89]), Wand([B89, A3])
P16 = Profil((-.42, 19.35), (.9, 20.55), (5.4, 25.0), (8.0, 22.3))
P17 = Profil((-.42, 21.27), (1.0, 23.7), (4.9, 26.4), (9.8, 22.4))
P18 = Profil((-.12, 19.07), (1.0, 22.0), (6.8, 26.8), (15.6, 24.0))
P19 = Profil((-.42, 19.47), (1.0, 22.1), (6.8, 26.8), (15.6, 24.0))
boden = lambda w: lambda s: .56 + (w.xz(s)[0] + OX - 810.7) * .0095
NS = 'SteinPlatte'


def haus16(g):
    """Nr. 16: Erker über vier Geschosse auf geschweifter Konsole, darüber Balkon und Rundgiebel"""
    w, L = H16, H16.L
    k = L / 5.9
    X = (1.18 * k, 2.98 * k, 4.78 * k)
    m, W = X[1], 'PutzCosel'
    og = [(5.95, 7.95), (9.70, 11.40), (13.40, 14.95), (16.90, 18.30)]
    e = erker(g, w, m, 1.86, .80, [(4.62, 5.95, 8.00, 8.95), (8.95, 9.95, 11.85, 12.75), (12.75, 13.75, 15.55, 16.50)], 3.72, br=1.02, bs=.36,
              felder=('ta_ranke', 'ta_ranke', 'ta_ranke'), spitze=('balkon', .92), saeulen=True, sch=.14)
    t = fenster(g, w, m, .98, 16.55, 18.35, 0, 'profil', HB, 3, tief=.2, spal=2)
    front(g, w, X, og, .95, 4.88, 19.35, W, mitte=(0, 2), extra=[e, t], ohne={(1, f) for f in range(4)}, zwischen=False, fas=.15, traufhoch=.62, schmuck=(
        dict(art='seg', orn='ta_kart', h=.98, b=.84), dict(art='schweif', orn='ta_kart_muschel', h=1.12, b=.84), dict(orn='ta_muschel'), dict(orn=None)),
          eg=[('r', X[0] - .02, 1.02, 3.35, 0), ('f', X[2] - .20, 1.42, 3.38)], eg_mat=W, weg=boden(w))
    for s, o in ((X[0], 'ta_kart'), (X[2], 'ta_kart')):
        zier(g, w, o, s, 15.10, 15.52, .02, .9)
    # Gurtgesims über dem dritten Obergeschoss, seitlich des Erkers
    for a, b in ((0, m - .95), (m + .95, L)):
        g.sweep(WE, [(a, 0), (b, 0)], [(0, 15.50), (.04, 15.52), (.05, 15.72), (.17, 15.80), (.19, 15.94), (0, 16.00)], w=w, caps=True, **KG)
    for q in (-1, 1):                                              # Vorlagen neben der Balkontür tragen den Rundgiebel
        flaeche(g, w, *sorted((m + q * .56, m + q * .92)), 16.5, 18.75, 0, .10, KP, 'flr')
        figur(g, 'ta_konsole', w, m + q * .74, 18.32, .10, .62)
    verdachung(g, w, m, 1.45, 18.45, 'seg', 'ta_kart_portal', 1.62, 1.02, .34, .06, stich=.62)
    dach(g, w, 0, L, P16)
    for s in X:
        bogengaube(g, w, s, .10 - P16.t(20.0), 20.0, .72, 1.42, 2.0, fr=.19, hr=.18, stich=.12, giebel=.26, reihen=2)
    for s in ((X[0] + m) / 2, (X[2] + m) / 2):                     # runde Dachluken zwischen den Gauben
        t0 = P16.t(22.45)
        g.scheibe(w, s, 22.65, [(.40, -t0 - .9), (.40, -t0 + .06), (.27, -t0 + .10), (.24, -t0 + .02)], 16, WE, **KP)
        g.scheibe(w, s, 22.65, [(.25, -t0 + .03), (0, -t0 + .03)], 16, 'GlasHaus', **N0)
    kamin(g, w, 1.9, 5.7, 24.3, 26.3)
    kamin(g, w, 5.0, 5.7, 24.3, 26.3)
    brandwand(g, w, .0, P16, unten=1.2)
    brandwand(g, w, L, P16, unten=1.2)
    rohr(g, w, .10, 1.0, 18.6, .10, .055)


def haus17(g):
    """Nr. 17: flacher Mittelstreifen mit bekrönten Fenstern, Korbbogenportal, zwei Gaubenreihen"""
    w, L = H17, H17.L
    k = L / 10.55
    X = [x * k for x in (1.25, 2.92, 5.28, 7.72, 9.40)]
    m, W = X[2], 'PutzGreige'
    og = [(6.65, 8.75), (10.85, 13.00), (14.80, 16.65), (18.60, 20.00)]
    r = (m - 1.72, m + 1.72)
    xp = 8.32 * k                                                  # Portalachse
    # Portal im Korbbogen, vorab gebaut: die Erdgeschosswand spart es aus
    p = Op(xp, 1.62, boden(w)(xp) - .25, 3.30, 'seg', .58)
    front(g, w, X, og, .98, 5.02, 21.25, W, mitte=(2,), ris=r, schmuck=(
        dict(art='seg', orn='ta_kart_muschel', h=1.28, b=.86), dict(art='giebel', orn='ta_kart', h=1.42, b=.92), dict(orn='ta_kart'), dict(orn='ta_kart')), traufhoch=.62, fas=.19, ecke=0, feld='PutzGraugruen')
    traufe(g, w, m - 2.45, m + 2.45, 21.27, .13, WE, .62, rinne=False)
    for a, b, d in ((0, r[0], 0), (r[0], xp - 1.42, .06)):         # helles Schriftband über dem Erdgeschoss
        flaeche(g, w, a, b, 5.02, 5.72, d, d + .035, KP, 'flrt', WE)
    erdgeschoss(g, w, xp - 1.42, [('f', X[0], 1.02, 3.78), ('f', X[1], 1.02, 3.78), ('f', X[2] - .02, 1.02, 3.78)], 5.02, W, weg=boden(w))
    lochwand(g, w, xp - 1.42, L, -.6, 4.82, [p], mat=W, **KW)
    g.fenster(w, p, .42, frame=[(.34, 0), (.34, .07), (.24, .12), (.10, .08), (0, .03)], mat='SteinOcker', glas=None, **KP)
    tuer(g, w, xp, 1.58, boden(w)(xp) + .04, 3.0, -.42, 2, 3, 'TuerHolz')
    S_ = p.ss(w.ds)
    g.raum = 2
    g.between(w, S_, np.full(len(S_), 3.0), p.hi(S_), -.38, 'GlasHaus', age=0, ash=0)
    g.raum = 0
    g.box(w, xp - .81, xp + .81, 2.94, 3.06, -.42, -.30, 'TuerHolz', faces='ftb', **N0)
    for q in (-1, 1):
        flaeche(g, w, *sorted((xp + q * 1.16, xp + q * 1.40)), -.6, 4.05, 0, .16, KP, 'flr', 'SteinOcker')
        figur(g, 'ta_konsole', w, xp + q * 1.28, 4.02, .16, .8, mat='SteinOcker')
    zier(g, w, 'ta_ranke', xp - .42, 4.18, 4.78, .06, .80, 'SteinOcker')
    zier(g, w, 'ta_ranke', xp + .42, 4.18, 4.78, .06, .80, 'SteinOcker')
    P = zug([(xp - 1.55, 4.78)], 'seg', xp, 1.20, 4.78, .44) + [(xp + 1.55, 4.78)]
    gesimszug(g, w, P, .34, .72, .06)
    # Gurt unter dem Mezzanin, über dem Mittelstreifen vorgezogen
    for a, b, d in ((0, r[0], 0), (r[0], r[1], .06), (r[1], L, 0)):
        g.sweep(WE, [(a, d), (b, d)], [(0, 17.42), (.04, 17.44), (.05, 17.60), (.16, 17.66), (.18, 17.78), (0, 17.84)], w=w, caps=True, **KG)
    for q in r:
        lisene(g, w, q - .02, q + .02, 5.0, 20.5, .0, W, .062)
    dach(g, w, 0, L, P17)
    for s in X:
        kopfgaube(g, w, s, .10 - P17.t(21.75), 21.75)
    for i in (-1, 0, 1):
        kopfgaube(g, w, m + i * 2.95 * k, .10 - P17.t(23.9), 23.95, klein=False)
    for s in (3.95, 6.55, 9.15):
        kamin(g, w, s * k, 5.3, 25.4, 28.0)
    brandwand(g, w, 0, P17, mat='Zink', oben='Zink', unten=3.0)
    brandwand(g, w, L, P17, mat='Zink', oben='Zink', unten=3.2)
    rohr(g, w, L - .10, 1.0, 20.4, .10, .055)


def haus18(g):
    """Nr. 18: Neubau mit drei raumhohen Fensterbahnen in hellem Plattenstein"""
    w, L = H18, H18.L
    k = L / 7.95
    X = [x * k for x in (1.60, 3.97, 6.30)]
    og = [(4.95, 8.25), (8.80, 11.70), (12.15, 15.00), (15.45, 18.25)]
    ops = []
    for f, (y0, y1) in enumerate(og):
        for s in X:
            o = Op(s, 1.46, y0, y1)
            g.raum = 3
            g.fenster(w, o, .26, frame=None, mat=NS, cols=1, rows=1, bar=.05, rahmen=.07, glas='GlasHaus', holz='RahmenGrau', **KP)
            g.box(w, o.a + .44, o.a + .54, y0, y1, -.26, -.15, 'RahmenGrau', faces='flr', **N0)
            g.raum = 0
            if f:
                gelaender(g, w, s, 1.46, y0, 1.05)
            ops.append(o)
    lochwand(g, w, 0, L, 4.45, 18.55, ops, mat=NS, **KW)
    for y in (4.55, 8.52, 11.92, 15.22):                           # durchlaufende Betonbänder über den Fenstern
        for a, b in [(o - .73, o + .73) for o in X]:
            flaeche(g, w, a - .06, b + .06, y - .13, y + .13, 0, .035, KP, 'flrtb', 'BetonHell')
    eg = [glas(g, w, X[0], 1.72, boden(w)(X[0]) + .30, 4.05, .28, 2, 2), glas(g, w, X[1], 1.62, boden(w)(X[1]) + .05, 4.05, .45, 2, 2, 'TuerBlau'), glas(g, w, X[2], 1.72, boden(w)(X[2]) + .30, 4.05, .28, 2, 2)]
    lochwand(g, w, 0, L, -.5, 4.45, eg, mat=NS, **KW)
    g.sweep('BetonHell', [(0, 0), (L, 0)], [(0, 18.45), (.05, 18.47), (.06, 18.85), (.12, 18.88), (.13, 19.05), (0, 19.10)], w=w, caps=True, **KP)
    g.sweep('Zink', [(0, 0), (L, 0)], [(.12, 19.02), (.20, 19.03), (.25, 19.08), (.26, 19.16), (.22, 19.16), (.18, 19.09), (.10, 19.10)], w=w, caps=True, **N0)
    dach(g, w, 0, L, P18, 'BiberBlau')
    for s in X:
        kastengaube(g, w, s, 1.36, 2.05, 19.75, P18, mat='Zink')
        kastengaube(g, w, s + .08, 1.30, 1.65, 22.35, P18, mat='Zink')
    for s in (X[0] + 1.5, X[1] + 1.2):
        kastengaube(g, w, s, .72, .62, 24.6, P18, mat='Zink')
    brandwand(g, w, L, P18, .10, .18, mat='BlechDunkel', oben='BlechDunkel', unten=.4)


def glas(g, w, s, br, y0, y1, tief, cols=2, rows=2, holz='RahmenGrau', mat=NS):
    o = Op(s, br, y0, y1)
    g.raum = 4
    g.fenster(w, o, tief, frame=None, mat=mat, cols=cols, rows=rows, bar=.06, rahmen=.08, glas='GlasHaus', holz=holz, **KP)
    g.raum = 0
    return o


def haus19(g):
    """Nr. 19: fünf Achsen, gerade Verdachungen auf durchlaufenden Gesimsen, drei Reihen spitzer Gauben"""
    w, L = H19, H19.L
    k = L / 8.2
    X = [x * k for x in (.98, 2.45, 3.98, 5.45, 6.95)]
    W = 'PutzOrange'
    og = [(6.20, 8.20), (10.35, 12.05), (13.65, 15.10), (17.00, 18.40)]
    b = boden(w)
    ops = []
    for f, (y0, y1) in enumerate(og):
        for s in X:
            ops.append(fenster(g, w, s, .80, y0, y1, 0, 'glatt', 'RahmenGrau', 3, 'PutzCreme', .14, spal=2, reihen=(2, 1)))
            if f < 3:                                              # gerade Verdachung
                g.sweep('PutzCreme', [(s - .62, 0), (s + .62, 0)], [(0, y1 + .30), (.03, y1 + .32), (.05, y1 + .40), (.14, y1 + .46), (.15, y1 + .54), (0, y1 + .58)], w=w, caps=True, **KG)
            flaeche(g, w, s - .56, s + .56, y0 - .26, y0 - .13, 0, .10, KP, 'flrtb', 'PutzCreme')
    lochwand(g, w, 0, L, 4.80, 18.8, ops, mat=W, **KW)
    for y in (9.05, 12.75, 16.05):
        g.sweep(W, [(0, 0), (L, 0)], [(0, y - .20), (.03, y - .18), (.05, y - .06), (.12, y), (.13, y + .08), (0, y + .12)], w=w, caps=True, **KG)
    eg = [glas(g, w, X[0] - .02, 1.05, b(X[0]) + .05, 3.75, .4, 1, 2, mat='PutzCreme'), glas(g, w, X[2], 2.45, b(X[2]) + .42, 3.75, .3, 3, 2, mat='PutzCreme'), glas(g, w, X[4] - .08, 1.35, b(X[4]) + .05, 3.75, .5, 2, 2, mat='PutzCreme')]
    lochwand(g, w, 0, L, -.5, 4.80, eg, mat=W, **KW)
    for i in range(5):                                             # Fugen des Sockelgeschosses
        y = 1.35 + i * .62
        E = [0] + [q for o in eg for q in (o.a, o.b)] + [L]
        for a, e in zip(E[::2], E[1::2]):
            if e - a > .1:
                flaeche(g, w, a, e, y, y + .56, 0, .022, KP, 'ftb', W)
    gurt(g, w, 0, L, 4.98, 0, 'PutzCreme', .30, .16)
    traufe(g, w, 0, L, 19.45, 0, 'PutzCreme', .60)
    dach(g, w, 0, L, P19)
    for i, s in enumerate(X):
        spitzgaube(g, w, s, .10 - P19.t(20.05), 20.05, .78, 1.62)
        if i < 4:
            spitzgaube(g, w, s + .5 * 1.49 * k, .10 - P19.t(22.3), 22.35)
    for i in (0, 1, 2):
        spitzgaube(g, w, X[1] - .4 + i * 1.8 * k, .08 - P19.t(24.4), 24.45, .60, .95)
    kamin(g, w, 4.4, 7.2, 26.0, 28.0)
    brandwand(g, w, L, P19, mat='Zink', oben='Zink', unten=3.6)
    rohr(g, w, .08, .8, 18.7, .10, .055)


def rueck(g):
    """Rückseiten zum Hof: verputzte Wände bis unter die Dächer, seitliche Anschlüsse an den östlichen Nachbarn"""
    for w, pr, t, y in ((H16, P16, 8.0, 22.3), (H17, P17, 9.8, 22.4)):
        block(g, [w.xz(0, -t), w.xz(w.L, -t), w.xz(w.L, -t - (12.0 if w is H16 else 2.2)), w.xz(0, -t - (12.0 if w is H16 else 2.2))], 6, y - .3, 'PutzWeiss')
    P = [H18.xz(0, -15.4), H19.xz(H19.L, -15.4)]
    hofwand(g, P[::-1], 3.8, 24.05, [(5.2, 7.2), (9.0, 11.0), (12.4, 14.3), (15.8, 17.6), (19.2, 21.0)], mat='PutzWeiss', step=2.7)
    for a, b, y0, y1 in ((H19.xz(H19.L, 0), H19.xz(H19.L, -15.5), 15.5, 19.5),):
        w = Wand([a, b])
        w = w if w.n[0] @ np.array(H19.t[0]) > 0 else Wand([b, a])
        g.rect(w, 0, w.L, 3.8, 22.2, 0, 'PutzWeiss', **KW)
    w = Wand([H18.xz(0, -15.5), H18.xz(0, -9.0)])
    w = w if w.n[0] @ np.array(H18.t[0]) < 0 else Wand([H18.xz(0, -9.0), H18.xz(0, -15.5)])
    g.rect(w, 0, w.L, 3.8, 24.0, 0, 'PutzWeiss', **KW)


def bau():
    g = Geo()
    haus16(g)
    haus17(g)
    haus18(g)
    haus19(g)
    rueck(g)
    kasten(g, [A0, A1, A2, A3, H19.xz(H19.L, -15.5), H18.xz(0, -15.5), H17.xz(0, -11.8), E_(841.5, -98.4)], -.5, 22)
    return umfaerben(g, 'Biber', 'BiberNeu')


def strahler():
    return []
