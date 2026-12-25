"""An der Frauenkirche 19 a und 20: mittlerer Teil des Quartiers III am Neumarkt.

Gelbes Haus mit sieben Achsen und drei Gaubenreihen, gläserne Fuge, weißer Neubau mit roten Fensterrahmen. Die Front knickt zweimal,
Dächer und Gesimse laufen auf Gehrung um. Grundriss LoD2, Achsen und Höhen aus entzerrten Fotos, Dachprofile aus dem Oberflächenmodell.
"""
from barocklib import *
from barocklib import _r

OX, OZ, OY = 795.0, -94.0, 0.0
INFO = {"file": "quartier3_b.glb", "x": OX, "z": OZ, "y": OY, "yaw": 0.0, "teilhoehe": 32.0, "zelle": 26.0, "boden": .55,
        "notes": "An der Frauenkirche 19 a und 20: Grundriss LoD2, Achsen und Höhen aus entzerrten Fotos, Dächer nach dem Oberflächenmodell."}
ANSICHTEN = {}


def E_(x, z):
    return (x - OX, z - OZ)


def auf_(a, b, s):
    l = math.dist(a, b)
    return (a[0] + (b[0] - a[0]) * s / l, a[1] + (b[1] - a[1]) * s / l)


A3, K1, K2, K3, K4 = E_(810.67, -107.54), E_(800.69, -103.82), E_(793.47, -99.49), E_(784.65, -93.16), E_(768.97, -79.64)
KG_, KW_ = auf_(K1, K2, 4.25), auf_(K3, K4, 7.17)
K3 = auf_(K2, K3, 10.05)                                           # Knick auf dem Pfeiler zwischen fünfter und sechster Achse
HG, HF, HW_ = Wand([A3, K1, KG_]), Wand([KG_, K2]), Wand([K2, K3, KW_])
PG = Profil((-.42, 16.37), (1.1, 18.7), (5.2, 23.1), (15.2, 22.4))
PW = Profil((-.15, 21.05), (1.5, 24.0), (3.1, 26.0), (6.5, 25.5), (9.5, 24.3))
BODEN = lambda w: lambda s: float(np.interp(w.xz(s)[0] + OX, (784, 800, 811), (.54, .60, .55)))


def gelb(g):
    """gelbes Haus: zwei Achsen, drei geschmückte Achsen, hinter dem Knick wieder zwei"""
    w, L = HG, HG.L
    X = [s - 32.6 for s in (34.0, 35.92, 38.18, 40.05, 41.95, 44.45, 46.35)]
    og = [(5.60, 7.75), (9.65, 11.50), (13.30, 14.85)]
    front(g, w, X, og, .92, 4.68, 16.35, 'PutzLand', mitte=(2, 3, 4), fas=.13, ecke=0, feld='PutzCreme', traufhoch=.66, weg=BODEN(w), schmuck=(
        dict(art=('seg', 'giebel', 'seg'), orn=('ta_kart_muschel', 'ta_kart', 'ta_kart_muschel'), h=1.12, b=.86),
        dict(art=('giebel', 'seg', 'giebel'), orn=('ta_kart', 'ta_kart_muschel', 'ta_kart'), h=1.12, b=.86), dict(orn='ta_ranke', h=.8)),
          eg=[('b', 2.55, 2.95, 3.62), ('g', 5.62, 1.0, 3.35), ('r', 7.30, 1.22, 3.45, .30), ('g', 9.55, .95, 3.35), ('b', 12.72, 2.75, 3.62)], eg_mat='PutzLand', eg_holz='RahmenGrau', holz='SprosseHell')
    zier(g, w, 'ta_kart_portal', 7.30, 3.62, 4.30, .06, 1.3)
    for q in (-1, 1):
        flaeche(g, w, *sorted((7.30 + q * .82, 7.30 + q * 1.02)), 1.0, 3.75, 0, .09, KP, 'flrt')
    # helle Lisenen gliedern die Front in Bahnen
    for s in (.13, X[1] + 1.03, X[4] + 1.12, L - .13):
        lisene(g, w, s - .13, s + .13, 4.7, 15.7)
    dachzug(g, w, PG)
    for s in X:
        kopfgaube(g, w, s, .12 - PG.t(16.95), 16.95)
    for s in (1.5, 4.3, 6.05, 7.75, 11.75):
        kopfgaube(g, w, s, .10 - PG.t(19.35), 19.4)
    for s in (2.0, 3.4, 4.8, 7.3):
        kopfgaube(g, w, s, .08 - PG.t(21.1), 21.15, klein=True)
    for s in (2.0, 4.4):
        kamin(g, w, s, 6.4, 22.5, 24.9)
    brandwand(g, w, L, PG, unten=.6)
    rohr(g, w, .30, 1.0, 15.7, .10, .055)
    rohr(g, w, L - .30, 1.0, 15.7, .10, .055)


def fuge(g):
    """gläserne Fuge: fünf verglaste Geschosse, zurückgesetztes Obergeschoss hinter einem Geländer, schräges Glasdach"""
    w, L = HF, HF.L
    y0 = BODEN(w)(2) + .05
    b = L - .5
    ST = [(y0, 4.0), (4.35, 7.6), (7.95, 11.2), (11.55, 14.7)]
    ops = []
    for i, (u, o) in enumerate(ST):
        q = Op(L / 2, b, u, o)
        g.raum = 4
        g.fenster(w, q, .22, frame=None, mat='RahmenGrau', cols=4, rows=2 if i else 1, bar=.055, rahmen=.07, glas='GlasHaus', holz='RahmenGrau', **N0)
        g.raum = 0
        ops.append(q)
        if i:                                                      # mattgrünes Seitenfeld
            flaeche(g, w, .28, 1.02, u + .05, o - .05, -.18, -.13, N0, 'fr', 'LamelleTuerkis')
    lochwand(g, w, 0, L, -.5, 15.2, ops, mat='RahmenGrau', **N0)
    for y in (4.18, 7.78, 11.38):
        flaeche(g, w, .1, L - .1, y - .12, y + .12, 0, .06, N0, 'ftb', 'BlechDunkel')
    g.poly('Dachbahn', [_r(w, 0, 15.15, 0), _r(w, L, 15.15, 0), _r(w, L, 15.15, -1.3), _r(w, 0, 15.15, -1.3)], n=(0, 1, 0), age=.3, ash=0)
    for k in range(5):
        g.tube('Edelstahl', [_r(w, .08, 15.35 + k * .22, -.06), _r(w, L - .08, 15.35 + k * .22, -.06)], .014, 4, **N0)
    for i in range(4):
        x = .1 + (L - .2) * i / 3
        g.box(w, x - .02, x + .02, 15.15, 16.27, -.09, -.03, 'Edelstahl', faces='flrt', **N0)
    r = Wand([w.xz(0, -1.25), w.xz(L, -1.25)])
    q = Op(r.L / 2, r.L - .3, 15.2, 18.55)
    g.raum = 4
    g.fenster(r, q, .12, frame=None, mat='RahmenGrau', cols=4, rows=2, bar=.05, rahmen=.07, glas='GlasHaus', holz='RahmenGrau', **N0)
    g.raum = 0
    lochwand(g, r, 0, r.L, 15.1, 18.9, [q], mat='RahmenGrau', **N0)
    # Glasdach von der Traufe bis an die hintere Dachkante
    a, e = (1.05, 18.85), (5.6, 23.4)
    P = lambda s, f, h=0.0: _r(w, s, a[1] + (e[1] - a[1]) * f + h, -(a[0] + (e[0] - a[0]) * f))
    n = (w.n[0][0] * .707, .707, w.n[0][1] * .707)
    g.poly('GlasGruen', [P(0, 0), P(L, 0), P(L, 1), P(0, 1)], n=n, **N0)
    for i in range(5):
        x = .04 + (L - .08) * i / 4
        g.tube('Edelstahl', [P(x, 0, .05), P(x, 1, .05)], .035, 5, **N0)
    for f in (.02, .25, .5, .75, .99):
        g.tube('Edelstahl', [P(0, f, .04), P(L, f, .04)], .025, 4, **N0)
    for q, x in ((-1, 0), (1, L)):
        g.poly('RahmenGrau', [_r(w, x, 15.1, -1.2), P(x, 0), P(x, 1), _r(w, x, 15.1, -5.6)], n=(w.t[0][0] * q, 0, w.t[0][1] * q), **N0)
    g.poly('Dachbahn', [P(0, 1), P(L, 1), _r(w, L, 24.3, -9.5), _r(w, 0, 24.3, -9.5)], n=(0, 1, 0), age=.3, ash=0)


def weiss(g):
    """weißer Neubau: rote Rahmen und Brüstungen, dazwischen Felder aus waagerechten Lamellen, Balkon über der Ladenzone"""
    w, L = HW_, HW_.L
    X = [s - 51.67 for s in (53.30, 55.17, 57.04, 58.92, 60.79, 62.66, 64.54, 66.41, 68.28)]
    W, R = 'PutzWeiss', 'FensterRot'
    ops = []
    for f, (yb, y0, y1) in enumerate(((None, 5.35, 8.35), (9.60, 10.35, 12.80), (13.90, 14.65, 16.95), (17.88, 18.62, 20.50))):
        for s in X:
            u = y0 if yb is None else yb
            o = Op(s, .98, u, y1)
            g.raum = 3
            v = Op(s, .98, y0, y1)
            g.fenster(w, v, .20, frame=None, mat=R, cols=2 if yb is None else 1, rows=1, bar=.05, rahmen=.075, glas='GlasHaus', holz=R, **N0)
            g.raum = 0
            if yb is not None:                                     # rote Brüstungstafel
                flaeche(g, w, s - .49, s + .49, u, y0, -.05, .03, N0, 'ft', R)
                flaeche(g, w, s - .49, s + .49, y0 - .05, y0, .03, .07, N0, 'flrtb', R)
            for q in (-1, 1):                                      # schlanker vortretender Rahmen
                flaeche(g, w, *sorted((s + q * .49, s + q * .555)), u - .05, y1 + .06, 0, .055, N0, 'flrtb', R)
            flaeche(g, w, s - .49, s + .49, y1, y1 + .06, 0, .055, N0, 'ftb', R)
            ops.append(o)
    wandzug(g, w, 0, L, 4.75, 20.75, ops, mat=W, **KW)
    vor, g.grp = g.grp, 'nah'
    E = [0.0] + [v for s in X for v in (s - .56, s + .56)] + [L]
    for y0, y1 in ((9.65, 12.8), (13.95, 16.95), (17.9, 20.5)):    # Lamellen
        n = int((y1 - y0) / .16)
        for a, e in [q for u, v in zip(E[::2], E[1::2]) for q in knicke(w, u, v)]:
            for i in range(n):
                y = y0 + (y1 - y0) * (i + .5) / n
                g.poly(W, [_r(w, a + .05, y - .055, .004), _r(w, e - .05, y - .055, .004), _r(w, e - .05, y + .035, .034), _r(w, a + .05, y + .035, .034)], n=(w.n[0][0], -.3, w.n[0][1]), **KP)
                g.poly(W, [_r(w, a + .05, y + .035, .034), _r(w, e - .05, y + .035, .034), _r(w, e - .05, y + .037, .002), _r(w, a + .05, y + .037, .002)], n=(0, 1, 0), **KP)
    g.grp = vor
    for y in (9.35, 13.55, 17.5):                                  # Schattenfugen zwischen den Geschossen
        bandzug(g, w, .02, L - .02, y - .025, y + .025, 0, .012, 'RahmenGrau', N0)
    # Balkon mit Stabgeländer
    a, e = .85, L - .30
    bandzug(g, w, a, e, 4.98, 5.14, 0, 1.12, W)
    bandzug(g, w, a - .05, e + .05, 4.94, 5.18, 1.12, 1.17, 'RahmenGrau')
    bandzug(g, w, a, e, 6.20, 6.25, 1.06, 1.12, 'RahmenGrau', N0)
    bandzug(g, w, a, e, 5.26, 5.30, 1.075, 1.105, 'RahmenGrau', N0)
    vor, g.grp = g.grp, 'nah'
    n = int((e - a) / .13)
    for i in range(n + 1):
        x = a + (e - a) * i / n
        g.box(w, x - .008, x + .008, 5.14, 6.20, 1.08, 1.10, 'RahmenGrau', faces='flr', **N0)
    for x in (a, e):
        for k in range(8):
            g.box(w, x - .008, x + .008, 5.14, 6.20, .06 + k * .135, .076 + k * .135, 'RahmenGrau', faces='flr', **N0)
    g.grp = vor
    for x in (a, e):
        g.box(w, x - .02, x + .02, 6.18, 6.24, 0, 1.1, 'RahmenGrau', faces='flrtb', **N0)
    # Ladenzone: weiße Pfeiler, dunkle Stahlrahmen, Vordachblende
    b = BODEN(w)
    G = [ladenglas(g, w, s, 1.46, b(s) + (.05 if i in (1, 4, 7) else .30), 3.82, .30, 2, 1 if i in (1, 4, 7) else 2, R, W) for i, s in enumerate(X)]
    wandzug(g, w, 0, L, -.6, 4.75, G, mat=W, **KW)
    bandzug(g, w, .35, L - .2, 3.92, 4.52, 0, .16, 'BlechDunkel', N0)
    zugleiste(g, W, w, 0, L, 0, [(0, 20.62), (.06, 20.64), (.07, 20.90), (.16, 20.93), (.17, 21.05), (0, 21.08)], **KP)
    zugleiste(g, 'Zink', w, 0, L, 0, [(.16, 21.02), (.25, 21.03), (.30, 21.08), (.31, 21.17), (.27, 21.17), (.22, 21.09), (.14, 21.10)], **N0)
    dachzug(g, w, PW, 'BiberGrau')
    for s in X:
        kastengaube(g, w, s, .84, 1.95, 21.70, PW, mat=R, holz=R, vor=.16, rand=.13)
        kastengaube(g, w, s, .84, 1.55, 24.10, PW, mat=R, holz=R, vor=.12, rand=.13)
    for s in (.12, L - .12):
        brandwand(g, w, s, PW, .16, .24, mat='Zink', oben='Zink', unten=1.2 if s < 1 else 3.0)
    for s, q in ((0, -1), (L, 1)):                                 # Giebelseiten über den niedrigeren Nachbarn
        T = w.t[0] if q < 0 else w.t[-1]
        g.poly(W, [_r(w, s, 14, 0), _r(w, s, 20.9, 0), _r(w, s, 20.9, -9.4), _r(w, s, 14, -9.4)], n=(T[0] * q, 0, T[1] * q), **KW)


def bau():
    g = Geo()
    gelb(g)
    fuge(g)
    weiss(g)
    n = lambda w, s, t: w.xz(s, -t)
    kasten(g, [A3, K1, KG_, n(HG, HG.L, 14), n(HG, 0, 15)], -.5, 20)
    kasten(g, [KG_, K2, K3, KW_, n(HW_, HW_.L, 9.5), n(HF, 0, 9.5)], -.5, 23)
    return umfaerben(g, 'Biber', 'BiberNeu')


def strahler():
    return []
