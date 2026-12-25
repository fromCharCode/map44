"""Neumarkt 2 und 3: Südfront des Quartiers I neben der Frauenkirche, mit der Seite von Nr. 3 an der Frauenkirche.

Nr. 2 rosafarben mit sieben Achsen und Passagenportal, Nr. 3 hell mit Pilastern und wechselnden Verdachungen an beiden Straßenseiten.
Grundriss LoD2, Achsen und Höhen aus entzerrten Fotos, Dachprofile aus dem Oberflächenmodell.
"""
from barocklib import *
from barocklib import _r

OX, OZ, OY = 735.0, -150.0, 0.0
INFO = {"file": "neumarkt_a.glb", "x": OX, "z": OZ, "y": OY, "yaw": 0.0, "teilhoehe": 32.0, "zelle": 26.0, "boden": .45,
        "notes": "Neumarkt 2 und 3: Grundriss LoD2, Achsen und Höhen aus entzerrten Fotos, Dächer nach dem Oberflächenmodell."}
ANSICHTEN = {}


def E_(x, z):
    return (x - OX, z - OZ)


S0, S1, S2, O16, O47 = E_(719.3, -148.9), E_(733.7, -147.0), E_(745.2, -145.5), E_(750.9, -160.4), E_(762.4, -189.3)
OE = tuple(S2[i] + (O16[i] - S2[i]) * 10.2 / math.dist(S2, O16) for i in (0, 1))
H2, HS, HO = Wand([S0, S1]), Wand([S1, S2]), Wand([S2, OE])
ECK = Wand([S1, S2, OE])
P2 = Profil((-.42, 20.47), (1.25, 23.1), (6.6, 27.9), (13.0, 19.8))
P3 = Profil((-.42, 20.47), (1.05, 23.2), (5.2, 25.9), (8.6, 24.2))
BO = lambda w: lambda s: float(np.interp(w.xz(s)[0] + OX, (719, 734, 745.5, 750), (.28, .43, .53, .61)))


def haus2(g):
    """Nr. 2: Fensterbahnen mit gerahmten Putzfeldern, dazwischen kräftiger getönte Streifen"""
    w, L = H2, H2.L
    X = [1.13, 3.12, 5.28, 7.33, 9.36, 11.48, 13.40]
    og = [(6.40, 8.68), (10.40, 12.36), (14.08, 16.08), (17.65, 19.28)]
    W, m, r = 'PutzRosa', X[3], (4.18, 10.45)
    front(g, w, X, og, 1.06, 5.42, 20.45, W, mitte=(2, 3, 4), ris=r, fas=.17, traufhoch=.62, zwischen=False, holz='RahmenGruen', weg=BO(w), schmuck=(
        dict(art=('gerade', 'seg', 'gerade'), h=.86, b=.92, bank=False), dict(art=('gerade', 'giebel', 'gerade'), h=.86, b=.92, bank=False),
        dict(orn=(None, 'ta_kart_muschel', None), h=.72, bank=False), dict(orn=(None, 'ta_kart_muschel', None), h=.72, bank=False)),
          eg=[('b', 1.13, 1.28, 4.10), ('b', 2.98, 1.28, 4.10), ('b', 4.78, 1.28, 4.10), ('x', m, 2.05, 4.28, .42), ('b', 9.92, 1.28, 4.10), ('b', 11.75, 1.28, 4.10), ('b', 13.50, 1.28, 4.10)], eg_mat=W, eg_holz='RahmenGrau', eg_rahmen=None)
    traufe(g, w, r[0] - .15, r[1] + .15, 20.47, .12, WE, .62, rinne=False)
    for i, s in enumerate(X):
        d = .06 if i in (2, 3, 4) else 0
        for (a, b), (c, e) in zip([(0, 5.42)] + og, og):
            u, o = (5.50, c - .20) if a == 0 else (b + (.98 if i in (2, 3, 4) and c < 16 else .24), c - .22)
            rahmenfeld(g, w, s, 1.40, u, o, d, 'PutzRosaHell')
    for i, (p, q) in enumerate(zip(X, X[1:])):                     # getönte Streifen zwischen den Bahnen
        a, e = p + .80, q - .80
        for u, v, d in ((a, min(e, r[0] - .03), 0), (max(a, r[0] + .03), min(e, r[1] - .03), .06), (max(a, r[1] + .03), e, 0)):
            if v - u > .15:
                for y0, y1 in ((5.60, 16.35), (17.20, 19.60)):
                    flaeche(g, w, u, v, y0, y1, d, d + .012, KP, 'f', 'PutzRosaDunkel')
    for a, b, d in ((0, r[0], 0), (r[0], r[1], .06), (r[1], L, 0)):
        g.sweep(WE, [(a, d), (b, d)], [(0, 16.62), (.04, 16.64), (.05, 16.76), (.15, 16.82), (.16, 16.94), (0, 17.00)], w=w, caps=True, **KG)
    # Passagenportal mit Putzrahmen und gläsernen Türen
    b = BO(w)(m)
    g.sweep(WE, [(m - 1.02, .3), (m - 1.02, 3.86)] + [(m + 1.02 * x, 3.86 + .42 * (1 - x * x)) for x in np.linspace(-1, 1, 11)[1:-1]] + [(m + 1.02, 3.86), (m + 1.02, .3)], [(.38, 0), (.38, .10), (.26, .14), (.08, .10), (0, .06), (0, -.30)], w=w, plane='v', caps=True, **KP)
    v = Wand([w.xz(m - 1.3, -.55), w.xz(m + 1.3, -.55)])
    o = ladenglas(g, v, 1.3, 1.95, b + .05, 4.35, .06, 4, 2, 'TuerDunkel', W)
    lochwand(g, v, 0, 2.6, b - .3, 4.8, [o], mat='TuerDunkel', **N0)
    for s in (9.92, 11.75, 13.50):
        flachmarkise(g, w, s, 1.36, 4.14, .95, .62, 'SchirmGrau')
    dach(g, w, 0, L, P2)
    for s in X:
        kopfgaube(g, w, s, .12 - P2.t(21.15), 21.1)
    for s in (2.12, 4.15, 6.15, 8.15, 10.15, 12.10):
        kopfgaube(g, w, s, .10 - P2.t(23.75), 23.75)
    for s in (3.1, 5.0, 8.75, 10.7):
        kopfgaube(g, w, s, .08 - P2.t(25.4), 25.4, klein=True)
    for s in (3.0, 6.55, 10.05):
        kamin(g, w, s, 6.6, 27.4, 29.6)
    brandwand(g, w, 0, P2, mat='Zink', oben='Zink', unten=.6)
    brandwand(g, w, L, P2, mat='Zink', oben='Zink', unten=.6)
    rohr(g, w, .12, .8, 19.8, .10, .055)
    rohr(g, w, L - .14, .8, 19.8, .10, .055)


def haus3(g):
    """Nr. 3: beide Straßenseiten mit Pilastern in drei Geschossen, dazwischen Fenster unter geraden, dreieckigen und gebogenen Verdachungen"""
    W, F = 'PutzEis', WE
    og = [(6.05, 8.12), (9.92, 11.92), (13.85, 15.88), (17.85, 19.48)]
    A = {'S': (HS, (1.55, 3.68, 5.80, 7.92, 10.02), (('gerade', 'giebel', 'seg', 'giebel', 'gerade'), ('gerade', 'gerade', 'giebel', 'gerade', 'gerade'), ('gerade', 'giebel', 'seg', 'giebel', 'gerade'))),
         'O': (HO, (1.70, 3.92, 6.12, 8.42), (('gerade', 'seg', 'seg', 'gerade'), ('gerade', 'giebel', 'giebel', 'gerade'), ('gerade', 'seg', 'seg', 'gerade')))}
    for n, (w, X, art) in A.items():
        L = w.L
        E = (dict(eg=[('b', X[0], 1.18, 3.92), ('b', X[1], 1.18, 3.92), ('x', X[2], 1.15, 4.32, .28), ('b', X[3], 1.18, 3.92), ('b', X[4], 1.18, 3.92)]) if n == 'S' else
             dict(eg=[('b', X[0], 1.30, 3.80), ('b', X[1], 1.30, 3.80), ('b', X[2], 1.30, 3.80), ('g', X[3] + .1, 1.30, 3.80)]))
        ops = front(g, w, X, og, 1.06, 5.30, 20.45, W, mitte=tuple(range(len(X))), zwischen=False, traufhoch=.62, holz='RahmenGruen', weg=BO(w), trauf=False, fas=.16, schmuck=(
            dict(art=art[0], h=.92, b=.86, bank=False), dict(art=art[1], h=.92, b=.86, bank=False), dict(art=art[2], h=.92, b=.86, bank=False), dict(orn=None, bank=False)), eg_mat=W, eg_holz='TuerDunkel', eg_rahmen=F, **E)
        b = BO(w)
        O = [Op(q[1], q[2] + .36, .3, q[3] + .18) for q in E['eg']]
        putzquader(g, w, O, .02, L - .02, 1.15, 4.75, .52, W)
        if n == 'S':                                               # Ladentür unter dem Stichbogen
            v = Wand([w.xz(X[2] - .8, -.40), w.xz(X[2] + .8, -.40)])
            o = ladenglas(g, v, .8, 1.10, b(X[2]) + .05, 4.35, .05, 2, 2, 'TuerDunkel', W)
            lochwand(g, v, 0, 1.6, b(X[2]) - .3, 4.7, [o], mat='TuerDunkel', **N0)
        K = [(p + q) / 2 for p, q in zip(X, X[1:])]
        for f, (y0, y1) in enumerate(((5.42, 9.02), (9.42, 13.10), (13.62, 17.10))):
            for s, br in [(.34, .62)] + [(q, .44) for q in K] + [(L - .34, .62)]:
                lisene(g, w, s - br / 2, s + br / 2, y0 + .42, y1, 0, F, .06, kapitell=True)
                flaeche(g, w, s - br / 2 - .05, s + br / 2 + .05, y0, y0 + .42, 0, .10, KP, 'flrt', F)
            for s in X:                                            # Brüstungsfelder unter den Fenstern
                rahmenfeld(g, w, s, 1.36, y0 + .06, og[f][0] - .20, 0, W, F, .09)
        for s in K + [.34, L - .34]:                               # flache Felder im obersten Geschoss
            rahmenfeld(g, w, s, .50, 17.72, 19.55, 0, W, F, .08)
    for y, h, a in ((9.32, .34, .20), (13.48, .42, .24), (17.50, .42, .24)):
        gurt(g, ECK, 0, ECK.L, y, 0, F, h, a)
    gurt(g, ECK, 0, ECK.L, 5.36, 0, F, .30, .18)
    traufe(g, ECK, 0, ECK.L, 20.45, 0, F, .66)
    dachzug(g, ECK, P3)
    for w, X, Y in ((HS, (1.55, 3.68, 5.80, 7.92, 9.95), (1.15, 3.25, 5.25, 7.25)), (HO, (1.75, 3.92, 6.12, 8.42), (4.05, 6.20, 8.30))):
        for s in X:
            spitzgaube(g, w, s, .10 - P3.t(21.15), 21.15, .92, 1.62, mat=F, holz='RahmenGruen')
        for s in Y:
            spitzgaube(g, w, s, .08 - P3.t(23.75), 23.75, .84, 1.50, mat=F, holz='RahmenGruen')
    for s, t in ((2.0, 5.6), (3.9, 5.6)):
        kamin(g, HS, s, t, 25.0, 27.4)
    kamin(g, HO, 6.4, 5.6, 25.0, 27.2)
    brandwand(g, HO, HO.L, P3, mat='Zink', oben='Zink', unten=1.0)
    rohr(g, HO, HO.L - .12, .9, 19.8, .10, .055)


def bau():
    g = Geo()
    haus2(g)
    haus3(g)
    kasten(g, [S0, S1, S2, OE, HO.xz(HO.L, -8.6), HS.xz(0, -13), H2.xz(0, -13)], -.4, 23)
    return umfaerben(g, 'Biber', 'BiberNeu')


def strahler():
    return []
