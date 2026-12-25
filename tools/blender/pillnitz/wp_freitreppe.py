"""Freitreppe des Wasserpalais zur Elbe: Terrasse, geschwungene Stufen, Flankenmauern mit Umgang, Sphinxpfeiler und Austritt am Wasser.

Stufenlinien und Mauerkronen aus dem DOM1 (Raster 1 m, Höhen auf 0,1 m), Profile und Stufenzahl aus Fotos.
Enden der Flankenmauern bei x 30,2 und z 4,5: Luftbild des GeoSN, Karte und Elbfoto stimmen auf 0,6 m überein."""
from pillib import *

INFO = info('wp_freitreppe.glb', 'Freitreppe des Wasserpalais mit Terrasse, Flankenmauern und zwei Sphingen', flut=.3, zelle=30.0)
YT, YA = -.10, -.30                                              # Terrasse am Haus und an der ersten Stufe
UNTEN = -6.6
# Stufenkanten in der Mittelachse als (z, y der Trittfläche dahinter): 13 Steigungen bis zum Absatz, 10 bis zur Ufermauer, am Foto
# gezählt. Steigung und Auftritt gemeinsam an Foto und DOM1 angepasst (Abweichung höchstens 6 cm)
OBEN, MITTE = 13, 10
H1, A1, H2, A2 = .161, .374, .183, .381
Z0_, ZA = 7.78, 12.99
KANTEN = [(Z0_ + A1 * i, YA - H1 * i) for i in range(OBEN + 1)] + [(ZA + A2 * i, YA - H1 * OBEN - H2 * i) for i in range(1, MITTE + 1)]
KANTEN[OBEN] = (ZA, YA - H1 * OBEN)
# Mauerkrone, rechte Seite vom Pfeiler zur Terrasse
KRONE = [(10.6, 17.35), (11.9, 16.98), (14, 16.1), (16, 15.15), (18, 14.25), (20, 13.2), (22, 11.95), (24, 10.5), (26, 8.9), (28, 7.25), (29.3, 5.95), (30.2, 4.5)]
UMGANG = 1.42                                                    # Innenkante des Umgangs hinter der Brüstung
PX0, PX1, PZ0, PZ1 = 8.30, 11.30, 16.30, 18.75
OST = .28                                                        # Pfeiler und Austritt stehen laut DOM1 leicht östlich der Schlossachse


def schwung(x):
    """seitlich schwingen die Stufen zur Elbe vor"""
    return .089 * np.maximum(np.abs(x) - 9.0, 0) ** 2


def _innen():
    w = Wand(KRONE, True)
    return np.array([w.xz(s, -UMGANG + .25) for s in np.linspace(0, w.L, 60)])


def ende(z0):
    """x, an dem eine Stufenkante in der Flankenmauer verschwindet"""
    P = _innen()
    xs = np.linspace(PX0 + OST + .3, 24, 800)
    zw = np.interp(xs, P[:, 0], P[:, 1], left=PZ0 + 1.0)
    d = z0 + schwung(xs) - zw
    i = np.argmax(d > 0)
    return float(xs[i]) if d[0] < 0 else PX0 + OST + .3


def kante(i, n):
    z, y = KANTEN[i]
    X = ende(z)
    u = np.linspace(-1, 1, n)
    x = X * u
    return np.stack([x, z + schwung(x)], 1), y


def stufen(g):
    n = 25 if not lmlib.GROB else 13 if not lmlib.FLACH else 9
    if lmlib.FLACH:
        # aus der Ferne eine getreppte Schräge aus wenigen Bahnen
        I = [0, 4, 8, OBEN - 1, OBEN, OBEN + 4, OBEN + 7, len(KANTEN) - 1]
        for a, b in zip(I[:-1], I[1:]):
            P, ya = kante(a, n)
            Q, yb = kante(b, n)
            V_ = np.stack([np.c_[P[:, 0], np.full(n, ya), P[:, 1]], np.c_[Q[:, 0], np.full(n, yb), Q[:, 1]]], 1)
            m = np.array([0, .88, .47])
            g.grid('PiStufen', V_, np.broadcast_to(m / np.linalg.norm(m), V_.shape), V_[..., [0, 2]], age=.7, ash=0)
    else:
        for i in range(len(KANTEN) - 1):
            P, y = kante(i, n)
            y1 = KANTEN[i + 1][1]
            Q, _ = kante(i + 1, n)
            alt = .50 + .16 * (abs(math.sin(i * 12.9)) > .6) + (.16 if y1 < -3.6 else 0)
            g.sweep('PiStufen', [tuple(p) for p in P], [(-.02, y1 - .01), (-.02, y - .075), (.015, y - .062), (.03, y - .03), (.015, y), (0, y)] if not lmlib.GROB else [(0, y1), (0, y)], age=alt + .2, ash=0)
            L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]) + 3.7 * (i * 37 % 11)
            V_ = np.stack([np.c_[P[:, 0], np.full(n, y1), P[:, 1] - .06], np.c_[Q[:, 0], np.full(n, y1), Q[:, 1]]], 1)
            U = np.stack([np.stack([L, np.full(n, .12)], 1), np.stack([L, np.full(n, .60)], 1)], 1)
            if i == OBEN - 1:
                U[:, 1, 1] = 1.0
            g.grid('PiStufen', V_, np.broadcast_to(np.array([0., 1, 0]), V_.shape), U, age=alt, ash=1)
    # Ufermauer unter der letzten Stufe: verwitterte Quader bis unter den Wasserspiegel
    P, y = kante(len(KANTEN) - 1, n)
    g.sweep('PiMauer', [tuple(p) for p in P], [(.22, UNTEN), (.05, y - .22), (.05, y - .02), (0, y)], age=.8, ash=1)
    # Physik: Schräge durch die Mitte der Tritte
    m = 13
    for i in range(len(KANTEN) - 1):
        P, y = kante(i, m)
        Q, y1 = kante(i + 1, m)
        for a, b, c, d in zip(P[:-1], P[1:], Q[1:], Q[:-1]):
            e = [(a[0], y, a[1]), (b[0], y, b[1]), (c[0], y1, c[1]), (d[0], y1, d[1])]
            g.col += [e[0], e[1], e[2], e[0], e[2], e[3]]


def terrasse(g):
    """große Sandsteinplatten vom Haus bis zur ersten Stufe und zum Umgang der Mauern"""
    P = _innen()
    X = ende(Z0_)
    k = kante(0, 25 if not lmlib.GROB else 13 if not lmlib.FLACH else 9)[0][:, 0]      # gleiche Teilung wie die erste Stufe, sonst klaffen Ritzen
    r = np.linspace(X, float(P[-1, 0]), 12 if not lmlib.GROB else 6)[1:]
    xs = np.r_[-r[::-1], k, r]
    zw = np.interp(np.abs(xs), P[:, 0], P[:, 1])
    zr = np.where(np.abs(xs) <= X + 1e-6, Z0_ + schwung(xs) + .0, zw)
    m = 6 if not lmlib.GROB else 3
    f = np.linspace(0, 1, m)
    z = -4.3 + (zr[:, None] + 4.3) * f[None]
    y = YT + (YA - YT) * np.clip((z + 3.6) / (Z0_ + 3.6), 0, 1)
    V_ = np.stack([np.broadcast_to(xs[:, None], z.shape), y, z], -1)
    g.grid('PiPlatten', V_, np.broadcast_to(np.array([0, 1., 0]), V_.shape), np.stack([z + 40, V_[..., 0] + 60], -1), age=.62, ash=1)
    for i in range(len(xs) - 1):
        for j in range(m - 1):
            a, b, c, d = V_[i, j], V_[i + 1, j], V_[i + 1, j + 1], V_[i, j + 1]
            g.col += [tuple(a), tuple(b), tuple(c), tuple(a), tuple(c), tuple(d)]


def mauer(g):
    """rechte Flankenmauer: geböschte Außenseite, Gesims, mannshohe Brüstung mit Deckplatten, tiefer liegender Umgang bis zum Pfeiler.
    Höhen am Elbfoto abgemessen und mit dem DOM1 geprüft (Krone dort 0,6 bis 0,9)"""
    w = Wand(KRONE, True, 1.0)
    n = 34 if not lmlib.GROB else 14
    B = [w.xz(s) for s in np.linspace(0, w.L, n)]
    aussen = [(.62, UNTEN), (.34, -.56)]
    g.sweep('PiMauer', B, aussen, age=.62, ash=1)
    aussen = [(.33, -.57), (.36, -.50), (.43, -.46), (.45, -.36), (.41, -.30), (.34, -.24), (.34, -.12), (.30, -.02), (.24, .06), (.235, .57), (.30, .60), (.34, .64), (.345, .86), (.31, .90), (-.28, .90), (-.32, .86), (-.32, .64), (-.28, .60), (-.24, .57), (-.24, -.24)]
    g.sweep('PiMauerDunkel', B, aussen, age=.62, ash=0)
    if not lmlib.GROB:                                       # Quaderlage der Brüstung mit sichtbaren Stoßfugen
        g.sweep('PiMauerDunkel', B, [(.25, .065), (.245, .565)], age=.55, ash=1)
    # Umgang endet dort, wo er in die Terrasse übergeht; seine Innenseite steht als Wand über den Stufen
    s1 = float(np.interp(20.5, w.p[:, 0], w.c))
    C = [w.xz(s) for s in np.linspace(0, s1, 14 if not lmlib.GROB else 7)]
    g.sweep('PiMauer', C, [(-.24, -.24), (-UMGANG - .03, -.255), (-UMGANG - .07, -.29), (-UMGANG - .07, -.42), (-UMGANG, -.47)], age=.6, ash=0)
    g.sweep('PiMauer', C, [(-UMGANG, -.46), (-UMGANG, UNTEN)], age=.6, ash=1)
    D = [w.xz(s, -.26) for s in np.linspace(s1 * .9, w.L, 16)]
    I = [w.xz(s, -UMGANG) for s in np.linspace(s1 * .9, w.L, 16)]
    g.poly('PiPlatten', [(x, -.262, z) for x, z in D + I[::-1]], n=(0, 1, 0), age=.62, ash=1)
    # Endstück mit Kopf am Weg
    x, z = w.xz(w.L)
    a = w.at(np.array([w.L]))
    t, q = np.array([a[1][0][1], -a[1][0][0]]), a[1][0]
    p = np.array([x, z])
    R = [tuple(p + t * i + q * j) for i, j in ((-.42, .50), (.42, .50), (.42, -.46), (-.42, -.46))]
    g.sweep('PiMauer', R, [(.10, -1.6), (.10, -.50), (.04, -.40), (0, -.30), (0, .60), (.07, .64), (.07, .92), (0, .98)], closed=True, age=.75, ash=0)
    g.poly('PiMauer', [(i, .98, j) for i, j in R], n=(0, 1, 0), age=.9, ash=0)
    # Hindernis und Umgang
    S = np.linspace(0, w.L, 14)
    g.kol([w.xz(s, .36) for s in S] + [w.xz(s, -.30) for s in S[::-1]], UNTEN, .90)
    S = np.linspace(0, w.L, 14)
    g.boden([w.xz(s, -.26) for s in S] + [w.xz(s, -UMGANG) for s in S[::-1]], -.255)
    S = np.linspace(0, s1, 8)
    for a, b in zip(S[:-1], S[1:]):
        u, v = w.xz(a, -UMGANG), w.xz(b, -UMGANG)
        T = [(u[0], UNTEN, u[1]), (v[0], UNTEN, v[1]), (v[0], -.255, v[1]), (u[0], -.255, u[1])]
        g.col += [T[0], T[2], T[1], T[0], T[3], T[2]]


def pfeiler(g):
    R = [(PX0, PZ1), (PX1, PZ1), (PX1, PZ0), (PX0, PZ0)]
    g.sweep('PiMauer', R, [(.06, UNTEN), (0, -.59)], closed=True, age=.5, ash=1)
    g.sweep('PiMauerDunkel', R, [(0, -.60), (.05, -.52), (.12, -.47), (.14, -.36), (.10, -.30), (.03, -.22), (.03, -.10), (-.02, 0), (-.07, .06), (-.075, .60), (0, .63), (.04, .67), (.045, .92), (0, .96), (-.22, .97), (-.22, 1.24), (-.30, 1.27)], closed=True, age=.60, ash=0)
    if not lmlib.GROB:
        g.sweep('PiMauerDunkel', R, [(-.06, .065), (-.065, .595)], closed=True, age=.55, ash=1)
    a = .30
    g.poly('PiMauerDunkel', [(PX0 + a, 1.27, PZ1 - a), (PX1 - a, 1.27, PZ1 - a), (PX1 - a, 1.27, PZ0 + a), (PX0 + a, 1.27, PZ0 + a)], n=(0, 1, 0), age=.7, ash=0)
    g.kol(R, UNTEN, .96)
    g.kol([(8.8, 18.05), (10.9, 18.05), (10.9, 16.95), (8.8, 16.95)], .96, 2.6)


def tafel(g, q):
    """Tafel für die Schifffahrt an der Pfeilerfront: Anlegen verboten"""
    if lmlib.FLACH:
        return
    w = Wand([(PX0, PZ1), (PX1, PZ1)] if q > 0 else [(-PX1, PZ1), (-PX0, PZ1)])
    s, y = .72 if q > 0 else w.L - .72, -2.80
    g.box(w, s - .17, s + .17, y - .25, y + .25, .04, .07, 'PiRahmenHell', faces='flrtb', **N0)
    if lmlib.GROB:
        return
    for a, b, c, d in ((-.17, .17, .22, .25), (-.17, .17, -.25, -.22), (-.17, -.14, -.22, .22), (.14, .17, -.22, .22), (.02, .08, -.15, .13)):
        g.rect(w, s + a, s + b, y + c, y + d, .073, 'Eisen', **N0)
    x, z = w.p[0][0] + s, PZ1 + .076
    g.poly('Eisen', [(x - .14, y + .22, z), (x - .10, y + .22, z), (x + .14, y - .22, z), (x + .10, y - .22, z)], n=(0, 0, 1), **N0)


def austritt(g):
    """vieleckiger Austritt in der Mitte: fünf Ebenen mit breiten Auftritten, Umriss aus dem Elbfoto zurückgerechnet, Lage und Höhen
    am DOM1 geprüft. Die unterste liegt 11 cm über dem Wasserspiegel des Spiels"""
    E = ((1.90, 1.60, 18.30, 18.75), (2.50, 1.80, 18.55, 19.35), (3.10, 2.05, 18.80, 19.95), (3.70, 2.30, 19.10, 20.55), (4.30, 2.50, 19.50, 21.15))
    for i, (a, v, zs, zv) in enumerate(E):                       # halbe Breite, halbe Vorderkante, z der Ecke, z der Vorderkante
        y, u = -4.27 - .2025 * i, i == len(E) - 1
        R = [(.22 + x, z) for x, z in ((-a, 15.6), (-a, zs), (-v, zv), (v, zv), (a, zs), (a, 15.6))]
        if lmlib.FLACH and i % 2:
            continue
        if u:                                                    # Unterbau springt an der Wasserlinie vor
            g.sweep('PiMauer', R, [(.30, UNTEN), (.24, y - .36), (.02, y - .34), (0, y - .10)], age=.75, ash=1)
        g.sweep('PiStufen', R, [(-.02, y - (.30 if not u else .12)), (-.02, y - .07), (.015, y - .058), (.03, y - .03), (.015, y), (0, y)] if not lmlib.GROB else [(0, y - (.3 if not lmlib.FLACH else .5)), (0, y)], age=.72, ash=0)
        g.poly('PiStufen', [(x, y, z) for x, z in R], n=(0, 1, 0), age=.60 + .03 * i, ash=1)
        g.boden(R, y)


def pegel(g, w, s, y0, y1):
    """Pegellatte: weiße Tafel mit schwarzen Zehnteln"""
    if lmlib.GROB:
        return
    g.box(w, s - .11, s + .11, y0, y1, 0, .03, 'PiRahmenHell', faces='flrt', **N0)
    n = int((y1 - y0) / .20)
    for i in range(n):
        y = y0 + .20 * i
        g.rect(w, s - .09, s + (.0 if i % 5 else .08), y + .03, y + .13, .034, 'Eisen', **N0)


def bau():
    g = Geo()
    g.raum = MUSEUM
    stufen(g)
    terrasse(g)
    h = Geo()
    mauer(h)
    dazu(g, h)
    spiegeln(g, h)
    # Pfeiler und Austritt, gemeinsam leicht nach Osten gerückt
    f, h = Geo(), Geo()
    pfeiler(h)
    dazu(f, h)
    spiegeln(f, h)
    austritt(f)
    tafel(f, 1)
    tafel(f, -1)
    pegel(f, Wand([(PX0 - .01, PZ0), (PX0 - .01, PZ1)]), 1.75, -5.6, -1.95)
    dazu(g, versetzen(f, OST))
    # zweite Pegellatte an der Mauer über den Stufen
    a = Wand([(x, z) for x, z in _innen()[2:12]], True)
    pegel(g, Wand([a.xz(2.6, -.26), a.xz(2.0, -.26)]), .3, -2.6, -.55)
    g.fig('pi_sphinx_r', OST - 9.8, 1.47, 17.5, -math.pi / 2, 1.12, 'PiMauerDunkel')
    g.fig('pi_sphinx_l', OST + 9.8, 1.47, 17.5, math.pi / 2, 1.12, 'PiMauerDunkel')
    return entdoppeln(g)


def strahler():
    return [((q * x, -.1, 6.0), 160) for q in (-1, 1) for x in (6, 16)]
