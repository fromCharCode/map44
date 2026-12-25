"""Neumarkt 1 mit der gerundeten Front und die anschließenden Häuser zur Augustusstraße: Westseite des Quartiers I.

Olivgrüner Bau mit wechselnden Bogen- und Rechteckachsen, beiges Haus mit acht Achsen, heller Neubau und verglaster Passageneingang.
Grundriss LoD2, Hausgrenzen aus dem Luftbild, Achsen aus zurückgerechneten Fotos, Dächer nach dem Oberflächenmodell.
"""
from barocklib import *
from barocklib import _r
from coselpalais import kopfgaube

OX, OZ, OY = 703.0, -168.0, 0.0
INFO = {"file": "neumarkt_c.glb", "x": OX, "z": OZ, "y": OY, "yaw": 0.0, "teilhoehe": 32.0, "zelle": 26.0, "boden": .3,
        "notes": "Neumarkt 1 und Westseite des Quartiers I: Grundriss LoD2, Achsen aus Fotos und Luftbild, Dächer nach dem Oberflächenmodell."}
ANSICHTEN = {}


def E_(x, z):
    return (x - OX, z - OZ)


def runden(P, schritt=.45, breite=2.4):
    """gleichmäßig geteilte Linie, deren Knicke zur Rundung ausgeglichen sind; die Enden bleiben liegen"""
    P = np.array(P, float)
    c = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
    S = np.linspace(0, c[-1], int(c[-1] / schritt) + 1)
    f = lambda s: np.array([np.interp(s, c, P[:, 0]), np.interp(s, c, P[:, 1])])
    Q = []
    for s in S:
        b = min(breite, s, c[-1] - s)
        Q.append(np.mean([f(s + b * u) for u in np.linspace(-1, 1, 9)], axis=0))
    return [tuple(q) for q in Q]


# Außenwände von Norden nach Süden und weiter nach Osten, damit die Normalen auf den Platz zeigen
RUND = [E_(*p) for p in ((701.2, -160.4), (703.2, -156.4), (703.9, -155.3), (705.2, -153.7), (706.8, -152.3), (708.7, -151.1), (710.0, -150.5), (712.9, -149.6), (719.3, -148.9))]
N4, N3, N2, N1 = E_(684.5, -198.6), E_(687.6, -190.5), E_(694.4, -175.2), E_(701.2, -160.4)
H1 = Wand(runden(RUND), glatt=True)
H2, H3, HG = Wand([N2, N1]), Wand([N3, N2]), Wand([N4, N3])
P1 = Profil((-.42, 20.42), (1.25, 23.05), (5.0, 25.2))
P2 = Profil((-.42, 20.92), (1.25, 23.2), (5.0, 25.6))
P3 = Profil((-.30, 20.72), (1.9, 23.35), (3.6, 23.65), (6.2, 25.3), (9.9, 24.3))
BO = lambda w: lambda s: float(np.interp(w.xz(s)[1] + OZ, (-198.6, -193, -175.5, -156, -149.5, -148.9), (-.45, -.40, -.11, .05, .19, .28)))
SCHRAEG = lambda t: .2 * max(t, 0.0)
OL, FELD = 'PutzOliv', 'PutzSand'


def lokal(w, s, b=1.2):
    """gerade Hilfswand an der Stelle s der Rundung, Mitte bei b"""
    p, n = w.at(np.array([float(s)]))
    t = np.array([n[0, 1], -n[0, 0]])
    a, e = p[0] - t * b, p[0] + t * b
    v = Wand([tuple(a), tuple(e)])
    return v if float(v.n[0] @ n[0]) > 0 else Wand([tuple(e), tuple(a)])


def lisenenquader(g, w, a, e, y0, y1, h=.34, d=.05, mat=OL):
    """Lisene aus einzelnen Putzquadern"""
    vor, g.grp = g.grp, 'nah'
    n = max(1, round((y1 - y0) / h))
    for i in range(n):
        y = y0 + (y1 - y0) * i / n
        flaeche(g, w, a, e, y, y + (y1 - y0) / n - .035, 0, d, KP, 'flrtb', mat)
    g.grp = vor
    if lmlib.GROB:
        flaeche(g, w, a, e, y0, y1, 0, d, KP, 'flr', mat)


def faecher(g, w, s, br, y, h, mat=OL, n=5):
    """Fächersturz aus Putzkeilen über einem geraden Fenster"""
    N = vorn_(w, s)
    for i in range(n):
        u0, u1 = -1 + 2 * i / n, -1 + 2 * (i + 1) / n
        k = h + (.10 if i == n // 2 else 0)
        P = [(s + u0 * br / 2 + .012, y), (s + u1 * br / 2 - .012, y), (s + u1 * (br / 2 + .20) - .016, y + k), (s + u0 * (br / 2 + .20) + .016, y + k)]
        d = .075 if i == n // 2 else .05
        g.poly(mat, [_r(w, x, z, d) for x, z in P], n=N, **KP)
        if not lmlib.GROB:
            for (x0, z0), (x1, z1) in zip(P, P[1:] + P[:1]):
                q = np.array([z1 - z0, x0 - x1]) / math.hypot(x1 - x0, z1 - z0)
                T = (N[2], -N[0])
                g.poly(mat, [_r(w, x0, z0, 0), _r(w, x1, z1, 0), _r(w, x1, z1, d), _r(w, x0, z0, d)], n=(T[0] * q[0], q[1], T[1] * q[0]), **KP)


def haus1(g):
    """Neumarkt 1: Bogenachsen in Dreiergruppen, dazwischen Rechteckfenster zwischen Putzquadern"""
    w, L, b = H1, H1.L, BO(H1)
    k = L / 23.1
    pos = lambda m: L - m * k
    XR, XB = [pos(m) for m in (1.62, 10.10, 12.12, 20.48, 22.02)], [pos(m) for m in (3.78, 5.84, 7.92, 14.38, 16.42, 18.46)]
    R = [(5.95, 8.20), (10.15, 12.20), (14.12, 15.78), (17.50, 19.10)]
    B = [(6.10, 8.62), (10.20, 12.60), (14.25, 16.15), (17.68, 19.55)]
    ops = []
    for s in XR:
        for f, (y0, y1) in enumerate(R):
            ops.append(fenster(g, w, s, 1.04, y0, y1, 0, 'glatt', 'RahmenGrau', 3, FELD, .15, spal=4, reihen=(3, 2) if f < 2 else (2, 2)))
            faecher(g, w, s, 1.30, y1 + .17, .46 if f != 2 else .40)
            u = 5.45 if f == 0 else R[f - 1][1] + .78 if f != 2 else 13.62
            if y0 - .20 - u > .15:
                flaeche(g, w, s - .66, s + .66, u, y0 - .20, 0, .014, KP, 'f', FELD)
        for u, o in ((5.42, 12.92), (13.60, 19.75)):
            for q in (-1, 1):
                h = min(.33, .96 * k - .70)
                lisenenquader(g, w, *sorted((s + q * .69, s + q * (.69 + h))), u, o)
    for s in XB:
        for f, (y0, y1) in enumerate(B):
            ops.append(fenster(g, w, s, 1.06, y0, y1 - .30, 0, 'ohne', 'RahmenGrau', 3, FELD, .15, .30, spal=4, reihen=(3, 2) if f < 2 else (2, 2)))
            o = ops[-1]
            S = np.linspace(o.a, o.b, 4 if lmlib.GROB else 9)
            g.sweep(FELD, [(o.a, y0)] + [(float(x), float(o.hi(x))) for x in S] + [(o.b, y0)], [(.15, 0), (.15, .035), (0, .035), (0, 0)], w=w, plane='v', caps=True, smooth=False, **KP)
            flaeche(g, w, o.a - .20, o.b + .20, y0 - .10, y0, 0, .10, KP, 'flrtb', FELD)
            u = 5.45 if f == 0 else B[f - 1][1] + .32 if f != 2 else 13.62
            if y0 - .16 - u > .15:
                flaeche(g, w, s - .68, s + .68, u, y0 - .16, 0, .014, KP, 'f', FELD)
    wandzug(g, w, 0, L, 4.75, 19.9, ops, mat=OL, **KW)
    # Erdgeschoss: Hoteleingang mit dunklen Pfeilern unter den ersten drei Bögen, Glastür daneben, sonst Fenstertüren
    G = [ladenglas(g, w, pos(1.62), 1.32, b(pos(1.62)) + .05, 3.68, .30, 1, 2, 'RahmenGrau', FELD)]
    ein = Op(pos(5.86), 5.70 * k, b(pos(5.86)) - .3, 3.95)
    g.fenster(w, ein, .95, frame=None, mat='TuerDunkel', glas=None, **KP)
    v = Wand([w.xz(ein.a + .02, -.95), w.xz(ein.b - .02, -.95)])
    y = b(ein.c) + .04
    q = [ladenglas(g, v, v.L * f, v.L * .29, y, 3.70, .08, 2, 1, 'TuerDunkel', 'TuerDunkel') for f in (1 / 6, .5, 5 / 6)]
    lochwand(g, v, 0, v.L, y - .4, 4.05, q, mat='TuerDunkel', **N0)
    for f in (1 / 3, 2 / 3):
        s = ein.a + ein.w * f
        g.box(w, s - .33, s + .33, y - .3, 3.95, -.55, -.06, 'Muschelgrau', faces='flr', **KP)
    g.poly('Granit', [_r(w, ein.a, y - .02, .02), _r(w, ein.b, y - .02, .02), _r(w, ein.b, y - .02, -.96), _r(w, ein.a, y - .02, -.96)], n=(0, 1, 0), **N0)
    G.append(ein)
    for m in (10.10, 12.12, 14.38, 16.42, 18.46, 20.48, 22.02):
        s = pos(m)
        br = 1.18 if m < 22 else 1.06
        o = ladenglas(g, w, s, br, b(s) + .05, 3.62, .26, 2, 2, 'SprosseHell', FELD)
        rand = .15 if m not in (20.48, 22.02) else .12
        for q in (-1, 1):
            flaeche(g, w, *sorted((s + q * br / 2, s + q * (br / 2 + rand))), b(s) - .2, 3.62, 0, .035, KP, 'flr', FELD)
        flaeche(g, w, s - br / 2 - rand, s + br / 2 + rand, 3.62, 3.80, 0, .045, KP, 'flrtb', FELD)
        G.append(o)
    wandzug(g, w, 0, L, -.6, 4.75, G, mat=OL, **KW)
    for a, e in ((0, ein.a - .28), (ein.b + .28, L)):              # helles Sockelband unter dem Gurt
        flaeche(g, w, a + .05, e - .05, 4.02, 4.10, 0, .03, KP, 'flrtb', FELD)
    gurt(g, w, 0, L, 5.02, 0, OL, .36, .20)
    gurt(g, w, 0, L, 13.25, 0, OL, .32, .18)
    traufe(g, w, 0, L, 20.42, 0, OL, .62)
    dachrund(g, w, P1)
    g.sweep('Zink', w.teil(0, L, -P1.t(23.05)), [(0, 22.98), (.16, 23.02), (.16, 23.10), (0, 23.14)], caps=True, **N0)
    for i, m in enumerate((1.62, 3.78, 5.84, 7.92, 10.10, 12.12, 14.38, 16.42, 18.46, 20.48, 22.10)):
        v = lokal(w, pos(m))
        kopfgaube(g, v, 1.2, .12 - P1.t(21.1), 21.05)
        kopfgaube(g, v, 1.2, .02 - P1.t(23.30), 23.25)
    for m in (4.8, 9.0):
        v = lokal(w, pos(m))
        kamin(g, v, 1.2, 5.6, 25.1, 26.7)
    for s in (0, L):
        v = lokal(w, s)
        brandwand(g, v, 1.2, P1, mat='Zink', oben='Zink', unten=.6)
    rohr(g, w, .12, .6, 19.8, .10, .055)


def westhaus2(g):
    """beiges Haus: acht Achsen mit hellen Rahmen und Feldern, Putzquader an der Kante zur Rundung"""
    w, L = H2, H2.L
    X = [L - (m - 23.1) * L / 16.3 for m in (24.60 + 2.02 * i for i in range(8))][::-1]
    og = [(6.10, 8.30), (10.25, 12.35), (14.25, 16.10), (17.85, 19.50)]
    b = BO(w)
    front(g, w, X, og, 1.02, 5.05, 20.90, FELD, mat='PutzCreme', fas=.15, ecke=0, feld='PutzCreme', traufhoch=.62, holz='RahmenGrau', weg=b, eg=[('b', s, 1.24, 3.70) for s in X], eg_mat=FELD, eg_holz='RahmenGrau', eg_rahmen='PutzCreme')
    gurt(g, w, 0, L, 13.35, 0, 'PutzCreme', .32, .18)
    for u, o in ((5.2, 12.95), (13.7, 20.15)):
        lisenenquader(g, w, L - .60, L - .04, u, o, mat='PutzCreme')
    for i in range(0, 8, 2):
        flachmarkise(g, w, (X[i] + X[i + 1]) / 2, 3.35, 3.92, .85, .45, 'SchirmHell')
    dach(g, w, 0, L, P2)
    for s in X:
        kopfgaube(g, w, s, .12 - P2.t(21.6), 21.55)
    for s in X:
        kopfgaube(g, w, s, .02 - P2.t(23.45), 23.40)
    kamin(g, w, 5.1, 5.4, 25.4, 27.2)
    brandwand(g, w, 0, P2, mat='Zink', oben='Zink', unten=.6)
    rohr(g, w, .14, .5, 20.2, .10, .055)


def westhaus3(g):
    """heller Neubau: acht schmale Achsen mit bodentiefen Fenstern, darüber acht helle Kastengauben"""
    w, L = H3, H3.L
    X = [L - (m - 39.4) * L / 16.8 for m in (40.62 + 2.07 * i for i in range(8))][::-1]
    W, b = 'PutzHell', BO(w)
    neubauwand(g, w, L, [(s, 1.0, y0, y1, 'b' if f == 0 else 'f') for s in X for f, (y0, y1) in enumerate(((5.55, 8.10), (9.75, 11.95), (13.55, 15.65), (17.15, 19.15)))], 4.70, 20.1, W, 'PutzWeiss', 'RahmenGrau', .13)
    for y in (5.05, 9.05, 12.85, 16.45):
        zugleiste(g, 'PutzWeiss', w, 0, L, 0, [(0, y - .07), (.035, y - .06), (.035, y + .06), (0, y + .07)], **KP)
    G = [ladenglas(g, w, s, 1.46, b(s) + (.05 if i in (2, 5) else .30), 3.95, .32, 2, 1, 'TuerDunkel', 'Muschelgrau') for i, s in enumerate(X)]
    lochwand(g, w, 0, L, -1.2, 4.70, G, mat='Muschelgrau', **KW)
    g.sweep('PutzWeiss', [(0, 0), (L, 0)], [(0, 20.0), (.06, 20.02), (.07, 20.30), (.20, 20.36), (.22, 20.62), (.30, 20.66), (0, 20.72)], w=w, caps=True, **KP)
    g.sweep('Zink', [(0, 0), (L, 0)], [(.28, 20.64), (.36, 20.65), (.42, 20.70), (.43, 20.80), (.39, 20.80), (.34, 20.72), (.26, 20.74)], w=w, caps=True, **N0)
    dach(g, w, 0, L, P3, links=SCHRAEG)
    for s in X:
        kastengaube(g, w, s, 1.10, 1.62, 21.35, P3, mat='BlechWeiss', holz='RahmenGrau', vor=.20, rand=.15)
    for s in [(p + q) / 2 for p, q in zip(X, X[1:])][::2]:
        kastengaube(g, w, s, .95, .85, 23.75, P3, mat='BlechWeiss', holz='RahmenGrau', vor=.05, rand=.12)
    brandwand(g, w, L, P3, mat='Zink', oben='Zink', unten=.6)
    # Nordgiebel über dem Glasbau, folgt der schrägen Grundstücksgrenze
    v = Wand([w.xz(SCHRAEG(12.0), -12.0), w.xz(0, 0)])
    k = v.L / 12.0
    g.poly('PutzHell', [_r(v, v.L, 15.0, 0), _r(v, v.L, 20.72, 0)] + [_r(v, v.L - t * k, y + .12, 0) for t, y in P3.P[1:]] + [_r(v, v.L - 9.9 * k, 20.0, 0), _r(v, 0, 20.0, 0), _r(v, 0, 8.9, 0), _r(v, v.L - 9.0 * k, 8.9, 0), _r(v, v.L - 9.0 * k, 15.0, 0)], n=(v.n[0][0], 0, v.n[0][1]), **KW)
    for (t0, y0), (t1, y1) in zip(P3.P, P3.P[1:]):
        a, b_ = v.L - max(t0, 0) * k, v.L - t1 * k
        for d0, d1, n in ((0, .05, (v.n[0][0], 0, v.n[0][1])), (.05, -.22, (0, 1, 0))):
            g.poly('Zink', [_r(v, a, y0 + (.14 if n[1] else -.02), d0), _r(v, b_, y1 + (.14 if n[1] else -.02), d0), _r(v, b_, y1 + .14, d1), _r(v, a, y0 + .14, d1)], n=n, **N0)
    rohr(g, w, L - .14, .4, 20.0, .10, .055)


def glasbau(g):
    """niedriger Glasbau über dem Passageneingang zwischen Neubau und Töpferstraße"""
    w, L, b = HG, HG.L, BO(HG)
    y = b(L / 2)
    ops = []
    for u, o, n, m in ((y + .04, 4.05, 5, 1), (5.05, 8.35, 7, 1), (8.95, 12.05, 7, 1), (12.65, 15.20, 7, 1)):
        q = Op(L / 2, L - .5, u, o)
        g.raum = 4
        g.fenster(w, q, .16, frame=None, mat='TuerDunkel', cols=n, rows=m, bar=.05, rahmen=.07, glas='GlasHaus', holz='TuerDunkel', **N0)
        g.raum = 0
        ops.append(q)
    lochwand(g, w, 0, L, -1.2, 15.65, ops, mat='TuerDunkel', **KW)
    vor, g.grp = g.grp, 'nah'
    for i in range(int(L / .45)):                                  # senkrechte Blendlamellen vor den Obergeschossen
        s = .35 + i * .45
        g.box(w, s - .02, s + .02, 4.9, 15.4, .02, .20, 'BlechDunkel', faces='flrtb', **N0)
    g.grp = vor
    g.sweep('BlechDunkel', [(0, 0), (L, 0)], [(0, 15.6), (.22, 15.62), (.22, 15.86), (-.3, 15.9)], w=w, caps=True, smooth=False, **N0)
    # zurückgesetztes Obergeschoss
    v = Wand([w.xz(0, -1.6), w.xz(L, -1.6)])
    q = Op(L / 2, L - .3, 15.95, 17.55)
    g.raum = 4
    g.fenster(v, q, .10, frame=None, mat='TuerDunkel', cols=6, rows=1, bar=.05, rahmen=.07, glas='GlasHaus', holz='TuerDunkel', **N0)
    g.raum = 0
    g.panel(v, 0, L, 15.7, 17.75, [q], 0, 'TuerDunkel', **N0)
    g.sweep('BlechDunkel', [(0, -1.6), (L, -1.6)], [(0, 17.7), (.25, 17.72), (.25, 17.92), (-.3, 17.95)], w=w, caps=True, smooth=False, **N0)
    f = lambda s, t: tuple(float(v_) for v_ in w.xz(s, -t))
    u = lambda t: tuple(float(v_) for v_ in H3.xz(SCHRAEG(t), -t))  # Rand am schrägen Giebel des Neubaus
    deck(g, 'Dachbahn', [f(0, .2), f(L, .2), u(1.9), f(0, 1.7)], 15.88, age=.4, ash=0)
    deck(g, 'Dachbahn', [f(0, 1.8), u(1.6), u(9.4), f(0, 9.4)], 17.93, age=.4, ash=0)
    hofwand(g, [u(9.4), f(0, 9.4)], 8.9, 17.95, [(9.8, 12.0), (13.6, 15.8)], step=2.6)


def dachflaechen(g):
    """Flachdächer hinter den Mansarden des Hotels und die Hofseiten"""
    t = 5.0
    f = lambda w, s, d: tuple(float(v) for v in w.xz(s, -d))
    OST = E_(721.05, -162.1)                                       # Grenze zu Neumarkt 2
    NO, NW, KS, KN, HS = E_(723.1, -174.8), E_(705.2, -174.8), E_(705.2, -178.4), f(H2, 0, 7.9), E_(723.6, -178.4)
    ring = [tuple(float(v) for v in p) for p in H1.teil(0, H1.L, -t)] + [OST, NO, NW, KS, KN, f(H2, 0, t), f(H2, H2.L, t)]
    deck(g, 'Dachbahn', ring, 25.2, age=.4, ash=0)
    # das beige Haus liegt etwas höher, Abschluss mit Blechkante
    g.poly('Zink', [_r(H2, 0, 25.62, -t), _r(H2, H2.L, 25.62, -t), _r(H2, H2.L, 25.2, -t - .02), _r(H2, 0, 25.2, -t - .02)], n=(H2.n[0][0] * -1, 0, H2.n[0][1] * -1), **N0)
    hofwand(g, [NO, NW], 22.4, 25.2, [(22.6, 24.7)], step=2.6, br=1.8)
    hofwand(g, [NW, KS], 22.4, 25.2, [], step=9)
    deck(g, 'Dachbahn', [NW, NO, HS, KS], 22.4, age=.4, ash=0)
    hofwand(g, [HS, KS], 8.9, 22.4, [(10.2, 12.3), (13.8, 15.8), (17.4, 19.4)], step=2.5)
    hofwand(g, [KS, KN], 8.9, 25.2, [], step=9)
    g.poly('PutzWeiss', [(OST[0], 19.0, OST[1]), (NO[0], 19.0, NO[1]), (NO[0], 25.2, NO[1]), (OST[0], 25.2, OST[1])], n=(1, 0, .1), **KW)
    # Hofseite des Neubaus
    a, e, c, d = f(H3, H3.L, 9.9), f(H3, SCHRAEG(9.9), 9.9), f(H3, SCHRAEG(12.0), 12.0), f(H3, H3.L, 12.0)
    hofwand(g, [a, e], 20.0, 24.3, [(20.2, 22.6)], step=2.3)
    deck(g, 'Dachbahn', [a, e, c, d], 20.0, age=.4, ash=0)
    hofwand(g, [d, c], 8.9, 20.0, [(10.0, 12.2), (13.4, 15.5), (16.7, 18.8)], step=2.3)
    s = H3.L                                                       # Stirnseite der Terrasse
    g.poly('PutzWeiss', [_r(H3, s, 8.9, -9.8), _r(H3, s, 20.0, -9.8), _r(H3, s, 20.0, -12.0), _r(H3, s, 8.9, -12.0)], n=(H3.t[0][0], 0, H3.t[0][1]), **KW)
    # Technik auf dem Hotel
    for x, z, a, h in ((712.5, -164.5, 2.6, 1.5), (717.8, -169.5, 1.5, 2.4), (706.5, -170.5, 1.7, 1.2)):
        p = E_(x, z)
        block(g, [(p[0] - a, p[1] - a * .7), (p[0] + a, p[1] - a * .7), (p[0] + a, p[1] + a * .7), (p[0] - a, p[1] + a * .7)], 25.18, 25.2 + h, 'BlechWeiss', 'Dachbahn', .06)


def bau():
    g = Geo()
    haus1(g)
    westhaus2(g)
    westhaus3(g)
    glasbau(g)
    dachflaechen(g)
    f = lambda w, s, d: tuple(float(v) for v in w.xz(s, d))
    s0, s1 = H1.L * (1 - 8.7 / 23.1), H1.L * (1 - 3.0 / 23.1)      # Eingangsnische bleibt offen
    R = [N4, N3, N2, N1] + [tuple(p) for p in H1.teil(0, s0)[1:]] + [f(H1, s0 + .02, -.95), f(H1, s1 - .02, -.95)] + [tuple(p) for p in H1.teil(s1, H1.L)] + [E_(721.0, -161.8), E_(723.5, -178.4), E_(705.2, -178.4), f(H3, H3.L, -12.0), f(H3, SCHRAEG(12.0), -12.0), f(HG, 0, -9.4)]
    kasten(g, R, -1.0, 23)
    return umfaerben(g, 'Biber', 'BiberNeu')


def strahler():
    return []
