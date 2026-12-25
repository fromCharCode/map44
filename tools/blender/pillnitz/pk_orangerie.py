"""Orangerie im Schlosspark: zwei Bogenhallen mit je neun Achsen, dazwischen ein Mittelbau mit abgeschrägten Ecken und Mansarddach.
Rahmen: Mitte der vorderen Hallenflucht, +z blickt zum Park (Südwest). Maße aus zwei gemeinsam gelösten Fotos (Rest 2 Bildpunkte), geeicht
am Umriss und am DOM1 (Terrasse 7,6, Balustrade 15,8, First 22,05). Angenommen: Rückseite, rechte Giebelseite als Spiegelbild der linken"""
from pillib import *
from np_mass import bogenfenster

INFO = info('pk_orangerie.glb', 'Orangerie im Schlosspark Pillnitz', x=9768.75, z=4516.65, yaw=-44.62, boden=6.6, flut=.3)
XE, XM, XS, ZF, ZR = 47.7, 12.2, 8.3, 4.45, -14.3                 # Giebel, Ansatz des Mittelbaus, Schräge, Vorderfront, Rückwand
ZQ, ZB = -5.5, -9.95                                             # hintere Schräge des Mittelbaus
TB, GI, SOCK = 7.62, 6.55, 8.95                                  # Terrasse, Gelände am Giebel, Sockeloberkante
A0, DP, BW, KA = 3.2, 3.61, 2.16, 11.83                          # erste Achse ab Mittelbau, Achsabstand, lichte Breite, Kämpfer
PUTZ, STEIN, WERK = 'PiCreme', 'PiSandGrau', 'PiQuader'


def achsen(W):
    """Lage der neun Bogenachsen und der Pfeilermitten auf der Hallenwand (von links nach rechts), rechte Halle"""
    c = [A0 + DP * i for i in range(9)]
    return c, [q + DP / 2 for q in c[:-1]]


def archivolte(g, w, s, br, ka, y0, band=.28):
    """Bogenprofil auf Kämpferplatten, die Gewände laufen bis zum Boden"""
    h = br / 2
    g.sweep(STEIN, [(s - h * math.cos(t), ka + h * math.sin(t)) for t in np.linspace(0, math.pi, 7 if lmlib.GROB else 17)], [(band, 0), (band, .05), (band * .72, .07), (band * .66, .045), (.02, .035), (0, .0)], w=w, plane='v', age=.4, ash=0)
    if lmlib.FLACH:
        return
    for q in (-1, 1):
        a, b = sorted((s + q * (h + .01), s + q * (h + band)))
        g.box(w, a, b, y0, ka - .18, 0, .04, STEIN, faces='flr', age=.4, ash=0)
        g.box(w, a - .04, b + .04, ka - .18, ka, 0, .09, STEIN, age=.45, ash=0)


def gebaelk(g, P, yo=14.97, closed=False, mat=STEIN):
    """Architrav, Fries und Kranzgesims der Hallen; P im Grundriss"""
    g.sweep(mat, P, [(0, 13.42), (.03, 13.46), (.03, 13.62), (.05, 13.64), (.05, 13.80), (.09, 13.84), (.09, 13.92), (.02, 13.95), (.02, 14.36), (.08, 14.42), (.12, 14.52), (.27, 14.60), (.31, 14.70), (.31, 14.80), (.35, 14.88), (.35, yo - .04), (.0, yo + .02), (-.30, yo + .03)], age=.55, ash=0, closed=closed)


def docken(g, w, a, b, y0, h, dep, step, mat=STEIN):
    """Balustrade mit einfachen Docken: über 200 Stück, deshalb nur sechs Seiten und sieben Ringe"""
    if lmlib.GROB:
        g.balustrade(w, a, b, y0, h, dep, 0, step, mat, .085, age=.6)
        return
    m = dict(age=.6, ash=0)
    r = Wand([w.xz(w.L), w.xz(0)])
    for u, v, br in ((0, .13, .13), (h - .15, h, .19)):
        g.box(w, a, b, y0 + u, y0 + v, -br, br, mat, faces='ftb', **m)
        g.rect(r, w.L - b, w.L - a, y0 + u, y0 + v, br, mat, **m)
    n = max(1, int(round((b - a) / step)))
    H = h - .28
    for i in range(n):
        x, z = w.xz(a + (b - a) * (i + .5) / n, 0)
        g.lathe(mat, (x, z), [(k * .10, y0 + .13 + q * H) for k, q in ((.85, 0), (.85, .09), (.50, .14), (1.0, .34), (.80, .50), (.42, .74), (.80, .90), (.80, 1))], 6, **m)


def fensterbogen(g, w, s, br, y0, ka, quer):
    """Rundbogenfenster mit Fächer, kräftigem Mittelpfosten und Querholz"""
    o = bogenfenster(g, w, s, br, y0, ka, .26, cols=4, rows=5)
    if not lmlib.GROB:
        g.box(w, s - .05, s + .05, y0, ka, -.26, -.17, 'PiRahmenHell', faces='flr', **N0)
        g.box(w, s - br / 2, s + br / 2, quer - .05, quer + .05, -.26, -.16, 'PiRahmenHell', faces='ftb', **N0)
        g.box(w, s - br / 2, s + br / 2, ka - .06, ka + .06, -.26, -.15, 'PiRahmenHell', faces='ftb', **N0)
    return o


def halle(g):
    """rechte Halle; die linke entsteht durch Spiegeln"""
    w = Wand([(XM, 0), (XE, 0)])
    C, P = achsen(w)
    ops = [fensterbogen(g, w, s, BW, TB + .16, KA, 9.85) for s in C]
    lochwand(g, w, 0, w.L, 6.4, 14.4, ops, mat=PUTZ, age=.3, ash=0)
    for s in C:
        archivolte(g, w, s, BW, KA, TB + .1)
    # vorstehende Lisenen und das Band darüber lassen die Bogenfelder zurücktreten
    grenzen = [(0, C[0] - 1.36)] + [(p - .46, p + .46) for p in P] + [(C[-1] + 1.36, w.L)]
    for a, b in grenzen:
        g.box(w, a, b, SOCK, 13.42, 0, .07, PUTZ, faces='flr', age=.3, ash=0)
        g.sweep('PiStein', [(a - .02, 0), (a - .02, .13), (b + .02, .13), (b + .02, 0)], [(0, 6.4), (0, SOCK - .08), (-.04, SOCK), (-.13, SOCK)], w=w, smooth=False, age=.6, ash=.3)
    g.sweep(PUTZ, [(0, 0), (w.L, 0)], [(0, 13.40), (.07, 13.40), (.07, 13.43)], w=w, age=.3, ash=0)
    if not lmlib.GROB:
        s = C[-1] + 1.36 + .55
        g.sweep(PUTZ, [(s, 9.3), (s, 13.15), (s + .62, 13.15), (s + .62, 9.3)], [(.05, .07), (.03, .09), (0, .09), (-.02, .07)], w=w, plane='v', closed=True, age=.3, ash=0)
        for p in P:                                              # Luftlöcher im Fries
            g.scheibe(w, p, 14.14, [(.13, .02), (.12, .05), (.085, .05), (.08, .025)], 10, STEIN, age=.5, ash=0)
            g.scheibe(w, p, 14.14, [(.08, .026), (0, .027)], 10, 'BlechDunkel', **N0)
    giebel(g)
    # Gebälk um Vorder- und Giebelseite
    v = .07
    gebaelk(g, [(XM, v), (XE + v, v), (XE + v, -3.98), (XE + v + .12, -3.98), (XE + v + .12, -10.32), (XE + v, -10.32), (XE + v, ZR), (XE - 1, ZR)])
    # Balustrade
    k = Wand([(XM, -.08), (XE, -.08)])
    ST = [0.28] + P
    for s in ST:
        g.pfosten(k, s, .56, 15.0, .82, .42, 0, STEIN, age=.6)
    for a, b in zip(ST, ST[1:] + [w.L - 2.0]):
        docken(g, k, a + .30, b - .30 if b in P else b, 15.0, .82, .30, .32)
    attika = lambda W, a, b: g.box(W, a, b, 15.0, 15.86, -.21, .21, STEIN, age=.6, ash=0)
    attika(k, w.L - 2.0, w.L + .15)
    u = Wand([(XE - .08, .13), (XE - .08, ZR)])
    attika(u, 0.42, 4.9)
    docken(g, u, 4.9, 9.4, 15.0, .82, .30, .32)
    attika(u, 9.4, u.L)
    # flach geneigtes Blechdach, Rückwand
    D = [(XM - 3, 14.78, -.3), (XE - .3, 14.78, -.3), (XE - .3, 13.66, ZR - .1), (XM - 3, 13.66, ZR - .1)]
    g.poly('PiBlech', D, uv=[(p[0], p[2]) for p in D], n=(0, .997, -.08), age=.35, ash=0)
    r = Wand([(XE, ZR), (0, ZR)])
    ops = [fenster(g, r, XE - x, 1.1, 10.6, 12.2, 'seg', fasche=(STEIN, .16), cols=2, rows=2, holz='PiRahmenHell') for x in (6.0, 13.2, 20.4, 27.6, 34.8, 42.0)]
    lochwand(g, r, 0, r.L, 6.4, 13.40, ops, mat=PUTZ, age=.45, ash=0)
    g.sweep('PiStein', [(0, 0), (r.L, 0)], [(.08, 6.4), (.08, 8.7), (0, 8.78)], w=r, age=.6, ash=.3)
    g.sweep(STEIN, [(0, 0), (r.L, 0)], [(0, 13.2), (.12, 13.34), (.24, 13.5), (.24, 13.62), (-.1, 13.67)], w=r, age=.55, ash=0)
    treppe(g)


def giebel(g):
    w = Wand([(XE, 0), (XE, ZR)])
    c = 7.15
    o = Op(c, 3.0, GI, 11.72, 'arch')
    g.fenster(w, o, .34, frame=[(.02, 0), (.02, .02), (0, .02)], mat=STEIN, glas='GlasHaus', holz='PiRahmenHell', cols=4, rows=6, bar=.05, rahmen=.10, sill=False, age=.4, ash=0)
    archivolte(g, w, c, 3.0, 11.72, GI, .34)
    g.box(w, c - 1.5, c + 1.5, GI, 7.75, -.34, -.24, 'PiRahmenHell', faces='ft', **N0)
    if not lmlib.GROB:
        for a, b, y0, y1 in ((c - .06, c + .06, GI, 11.7), (c - 1.5, c + 1.5, 10.35, 10.50), (c - 1.5, c + 1.5, 11.64, 11.78)):
            g.box(w, a, b, y0, y1, -.34, -.20, 'PiRahmenHell', faces='flrtb', **N0)
    lochwand(g, w, 0, w.L, 6.3, 14.4, [o], mat=PUTZ, age=.3, ash=0)
    # Mittelfeld mit Pilastern, Eckpilaster
    for a, b, d in ((c - 3.12, c - 1.98, .19), (c + 1.98, c + 3.12, .19), (0, .70, .07), (w.L - .70, w.L, .07)):
        g.box(w, a, b, SOCK, 13.42, 0, d, PUTZ, faces='flr', age=.3, ash=0)
        if d > .1 and not lmlib.GROB:
            g.sweep(PUTZ, [(a + .22, 9.3), (a + .22, 13.15), (b - .22, 13.15), (b - .22, 9.3)], [(.05, d), (.03, d + .02), (0, d + .02), (-.02, d)], w=w, plane='v', closed=True, age=.3, ash=0)
    for a, b, d in ((-.13, c - 3.12, .13), (c - 3.14, c - 1.52, .27), (c + 1.52, c + 3.14, .27), (c + 3.12, w.L + .1, .13)):
        g.sweep('PiStein', [(a, 0), (a, d), (b, d), (b, 0)], [(.10, 6.3), (.10, 7.80), (0, 7.88), (0, SOCK - .08), (-.04, SOCK), (-d, SOCK)], w=w, smooth=False, age=.6, ash=.3)
    for m in (2.37, w.L - 2.37):
        if lmlib.FLACH:
            continue
        g.scheibe(w, m, 12.78, [(.52, 0), (.52, .05), (.44, .06), (.40, .02), (0, .02)], 20, PUTZ, age=.3, ash=0)
        g.box(w, m - 1.27, m + 1.27, 11.74, 11.93, 0, .10, STEIN, age=.45, ash=0)
        g.sweep(PUTZ, [(m - 1.2, 9.2), (m - 1.2, 11.35), (m + 1.2, 11.35), (m + 1.2, 9.2)], [(.05, 0), (.03, .025), (0, .025), (-.02, 0)], w=w, plane='v', closed=True, age=.3, ash=0)


def treppe(g):
    """Treppe vom Vorplatz auf die Terrasse, außen eine Balustrade auf der Stützmauer, innen eine schräge Wange"""
    x0, x1, z0, z1 = 44.0, 46.45, 4.35, 6.70
    n = 7
    h, a = (TB - 6.62) / n, (z1 - z0) / (n - 1)
    w = Wand([(x0, 0), (x1, 0)])
    g.poly('PiPlatten', [(x0, TB, .05), (x0, TB, z0), (x1, TB, z0), (x1, TB, .05)], n=(0, 1, 0), age=.6, ash=1)
    for i in range(n if lmlib.FLACH else 0, n):
        g.box(w, 0, w.L, 6.3, TB - h * i, z0 - .3 + a * (i - 1) if i else z0 - .4, z0 + a * i, 'PiPlatten', faces='ft', age=.6, ash=0)
    if lmlib.FLACH:
        g.poly('PiPlatten', [(x0, TB, z0), (x0, 6.6, z1 + .1), (x1, 6.6, z1 + .1), (x1, TB, z0)], n=(0, .92, .39), age=.6, ash=0)
    # Stützmauer mit Feldern
    M = Wand([(x1 + .45, z1 - .1), (x1 + .45, .10)])
    S = lambda z: M.L - (z - .10)
    y = lambda z: TB if z < z0 else TB - (z - z0) * (TB - 6.62) / (z1 - z0)
    s = np.array([0, S(z0), M.L])
    Y = np.array([y(z1 - .1), TB, TB])
    g.between(M, s, np.full(3, 6.2), Y + .06, 0, 'PiStein', age=.7, ash=.4)
    I = Wand([(x1, .10), (x1, z1 - .1)])
    g.between(I, M.L - s[::-1], np.array([6.9, 6.9, 6.2]), Y[::-1] + .06, 0, 'PiStein', age=.6, ash=0)
    if not lmlib.GROB:
        for i in range(4):
            p = S(3.95) + i * .98
            g.sweep('PiStein', [(p, 6.85), (p, 7.42), (p + .80, 7.42), (p + .80, 6.85)], [(.06, 0), (.03, .03), (0, .03), (-.02, .01)], w=M, plane='v', closed=True, age=.7, ash=0)
    B = Wand([(x1 + .22, .10), (x1 + .22, z0)])
    docken(g, B, 0, B.L - .2, TB + .05, .98, .34, .34, 'PiStein')
    g.pfosten(B, B.L, .46, TB + .05, 1.0, .46, 0, 'PiStein', age=.65)
    # geneigter Lauf: Handlauf, Fußband und Docken folgen der Treppe
    zz = np.linspace(z0 + .22, z1 - .25, 7)
    m = dict(age=.65, ash=0)
    for u, v, br in ((.05, .20, .15), (.86, 1.02, .20)):
        A = np.array([(x1 + .22 - br, y(z) + v, z) for z in zz[[0, -1]]])
        C = np.array([(x1 + .22 + br, y(z) + v, z) for z in zz[[0, -1]]])
        k = [0, v - u, 0]
        for P, Q, nn in ((A, C, (0, .92, .39)), (C, C - k, (1, 0, 0)), (A - k, A, (-1, 0, 0)), (C - k, A - k, (0, -.92, -.39))):
            g.poly('PiStein', [tuple(P[0]), tuple(P[1]), tuple(Q[1]), tuple(Q[0])], n=nn, **m)
    if not lmlib.GROB:
        for z in zz[:-1] + .13:
            g.baluster(x1 + .22, z, y(z) + .16, .74, .10, 7, 'PiStein', **m)
    e = Wand([(x1 - .6, z1 + .12), (x1 + 1.04, z1 + .12)])
    g.pfosten(e, .82, .74, 6.25, 1.66, .74, 0, 'PiStein', age=.6)
    K = [(x0 - .28, TB + .06, z0), (x0, TB + .06, z0), (x0, 6.66, z1 + .3), (x0 - .28, 6.66, z1 + .3)]
    g.poly('PiStein', K, n=(0, .92, .39), **m)
    g.poly('PiStein', [K[1], (x0, 6.2, z0), (x0, 6.2, z1 + .3), K[2]], n=(1, 0, 0), **m)
    g.poly('PiStein', [K[0], (x0 - .28, 6.2, z0), (x0 - .28, 6.2, z1 + .3), K[3]], n=(-1, 0, 0), **m)
    g.col += [(x0, TB, .1), (x0, TB, z0), (x1, TB, z0), (x0, TB, .1), (x1, TB, z0), (x1, TB, .1), (x0, TB, z0), (x0, 6.6, z1 + .2), (x1, 6.6, z1 + .2), (x0, TB, z0), (x1, 6.6, z1 + .2), (x1, TB, z0)]
    g.kol([(x1, .1), (x1, z1 + .5), (x1 + .45, z1 + .5), (x1 + .45, .1)], 6.0, 8.6)


def _ohr(g):
    """Dachgaube mit ovalem Fenster in Zinkrahmen; Front bei z = 0, Fuß bei y = 0"""
    Z = 'PiZinkGrau'
    w = Wand([(-1, 0), (1, 0)])
    m = dict(age=.25, ash=0)
    b = .46
    P = [(1 - b, 0), (1 - b, 1.62)] + [(1 - b * math.cos(t), 1.62 + .34 * math.sin(t)) for t in np.linspace(0, math.pi, 4 if lmlib.GROB else 9)[1:-1]] + [(1 + b, 1.62), (1 + b, 0)]
    S, Y = np.array(P).T
    V, N = w.map(S, Y, S * 0, np.tile([0, 0, 1.0], (len(S), 1)))
    g.poly(Z, [tuple(v) for v in V], n=(0, 0, 1), **m)
    for p, q in zip(P[:-1], P[1:]):                                   # Leibung nach hinten ins Dach
        a, c = np.array([p[0] - 1, p[1], 0]), np.array([q[0] - 1, q[1], 0])
        t = c - a
        n = np.array([-t[1], t[0], 0]) / np.linalg.norm(t)
        g.poly(Z, [tuple(a), tuple(c), (c[0], c[1], -1.9), (a[0], a[1], -1.9)], n=tuple(n), **m)
    g.scheibe(w, 1, 1.14, [(.45, 0), (.45, .07), (.38, .09), (.33, .05), (.32, .01)], 18, Z, sq=(1.0, 1.55), **m)
    g.scheibe(w, 1, 1.14, [(.33, .008), (0, .010)], 18, 'BlechDunkel', sq=(1.0, 1.55), **N0)
    if lmlib.GROB:
        return
    for q in ((.985, 1.015, .64, 1.64), (.70, 1.30, 1.12, 1.15), (.74, 1.26, .86, .885), (.74, 1.26, 1.40, 1.425)):
        g.box(w, *q, .012, .035, 'PiRahmenHell', faces='flrtb', **N0)
    for q in (-1, 1):
        g.scheibe(w, 1 + q * .50, 1.50, [(.11, 0), (.11, .10), (.05, .12), (0, .13)], 9, Z, **m)
        g.box(w, 1 + q * .52 - .07, 1 + q * .52 + .07, .10, 1.42, 0, .06, Z, **m)
    g.box(w, .42, 1.58, -.04, .10, 0, .12, Z, **m)
    g.sweep(Z, [(1 - .50 * math.cos(t), 1.64 + .42 * math.sin(t)) for t in np.linspace(.25, math.pi - .25, 9)], [(.05, 0), (.05, .14), (0, .16), (-.04, .10), (-.04, 0)], w=w, plane='v', **m)
    g.lathe(Z, (0, .04), [(.05, 2.02), (.05, 2.10), (.03, 2.14), (.09, 2.22), (.10, 2.30), (.06, 2.38), (0, 2.41)], 9, **m)


def mittelbau(g):
    R = [(-XM, 0), (-XS, ZF), (XS, ZF), (XM, 0), (XM, ZQ), (XS, ZB), (-XS, ZB), (-XM, ZQ)]
    wf = Wand([R[1], R[2]])
    c = wf.L / 2
    ops = [fensterbogen(g, wf, c + q * 4.95, 2.08, 8.55, 11.78, 9.85) for q in (-1, 1)]
    o = Op(c, 2.2, TB + .02, 11.78, 'arch')                          # Tür in der Mitte
    g.fenster(wf, o, .30, frame=[(.02, 0), (.02, .02), (0, .02)], mat=STEIN, glas='GlasHaus', holz='PiRahmenHell', cols=4, rows=5, bar=.045, rahmen=.08, sill=False, age=.35, ash=0)
    g.box(wf, c - 1.1, c + 1.1, TB, 8.5, -.30, -.22, 'PiRahmenHell', faces='ft', **N0)
    if not lmlib.GROB:
        g.box(wf, c - .06, c + .06, TB, 11.78, -.30, -.19, 'PiRahmenHell', faces='flr', **N0)
        g.box(wf, c - 1.1, c + 1.1, 11.70, 11.84, -.30, -.17, 'PiRahmenHell', faces='ftb', **N0)
        for u, b_, h_ in ((0, .34, .46), (-.24, .16, .30), (.24, .16, .30)):   # Schlussstein mit Muschelwerk
            g.scheibe(wf, c + u, 13.02 - abs(u) * .4, [(b_, .04), (b_ * .7, .15), (0, .22)], 10, STEIN, sq=(1, h_ / b_), age=.6, ash=0)
    lochwand(g, wf, 0, wf.L, 6.6, 13.5, ops + [o], mat=WERK, age=.4, ash=.8)
    waende = [(wf, [(c - 4.95, 8.55), (c, TB), (c + 4.95, 8.55)])]
    for P in ([R[2], R[3]], [R[0], R[1]]):
        w = Wand(P)
        o = fensterbogen(g, w, w.L / 2, 2.08, 8.55, 11.78, 9.85)
        lochwand(g, w, 0, w.L, 6.6, 13.5, [o], mat=WERK, age=.4, ash=.8)
        waende.append((w, [(w.L / 2, 8.55)]))
    for w, L in waende:
        for s, y in L:
            archivolte(g, w, s, 2.2 if y < 8 else 2.08, 11.78, y)
        gr = [0] + [q for s, _ in L for q in (s - 1.42, s + 1.42)] + [w.L]
        for a, b in zip(gr[::2], gr[1::2]):
            if b - a > .1:
                g.box(w, a, b, 8.9, 13.40, 0, .07, WERK, faces='flr', age=.4, ash=.8)
        tueren = [s for s, y in L if y < 8]
        k = [0] + [q for s in tueren for q in (s - 1.40, s + 1.40)] + [w.L]
        for a, b in zip(k[::2], k[1::2]):
            g.sweep('PiStein', [(a, 0), (b, 0)], [(.16, 6.6), (.16, 8.20), (.12, 8.26), (.12, 8.42), (.05, 8.50), (0, 8.50)], w=w, age=.55, ash=.4)
        g.sweep(WERK, [(0, 0), (w.L, 0)], [(0, 13.38), (.07, 13.38), (.07, 13.43)], w=w, age=.4, ash=0)
    v = .07
    d = np.array([.64, .77]) * v
    vorn = [(-XM - d[0], -.4), (-XM - d[0], d[1] * .2), (-XS - .03, ZF + v), (XS + .03, ZF + v), (XM + d[0], d[1] * .2), (XM + d[0], -.4)]
    gebaelk(g, vorn, 14.88)
    # Attika und Mansarddach
    y = lambda z: 14.78 + (z + .3) * 1.12 / (ZR * -1 - .2)
    D = [(-XM + 3, y(-7), -7), (XM - 3, y(-7), -7), (XM - 3, 13.66, ZR - .1), (3 - XM, 13.66, ZR - .1)]
    g.poly('PiBlech', D, uv=[(p[0], p[2]) for p in D], n=(0, .997, -.08), age=.35, ash=0)
    g.sweep(STEIN, R, [(.02, 13.6), (.02, 15.62), (.10, 15.70), (.10, 15.86), (.16, 15.90), (.16, 15.97), (0, 16.0)], closed=True, age=.5, ash=0)
    E = lambda e: [np.array(p) for p in einwaerts(R, e)]
    prof = [(-.10, 15.98), (.10, 16.14), (.42, 16.62), (.80, 17.32), (1.22, 18.18), (1.60, 18.92), (1.86, 19.36)]
    if lmlib.GROB:
        prof = prof[::2] if lmlib.FLACH else [prof[i] for i in (0, 2, 4, 6)]
    Q = [E(e) for e, _ in prof]
    for i in range(8):
        j = (i + 1) % 8
        A = [(Q[k][i][0], y, Q[k][i][1]) for k, (_, y) in enumerate(prof)]
        B = [(Q[k][j][0], y, Q[k][j][1]) for k, (_, y) in enumerate(prof)]
        haut(g, A, B, 'PiSchiefer', .3, u0=17.0 * i)
        if not lmlib.GROB:
            g.tube('PiSchiefer', [(x, y + .01, z) for x, y, z in A], .05, 5, age=.4, ash=0)
    K = [tuple(p) for p in E(1.90)]
    g.sweep('PiTuerBraun', K, [(0, 19.24), (.12, 19.30), (.20, 19.42), (.30, 19.50), (.30, 19.58), (0, 19.66)], closed=True, age=.3, ash=0)
    K = [tuple(p) for p in E(1.66)]
    f = [(-4.2, ZF - 7.2), (4.2, ZF - 7.2)]
    y0, y1 = 19.62, 22.08
    hoch_ = lambda p: (p[0], y0, p[1])
    F0, F1 = (f[0][0], y1, f[0][1]), (f[1][0], y1, f[1][1])
    for P in ((K[1], K[2], F1, F0), (K[2], K[3], F1), (K[3], K[4], F1), (K[4], K[5], F1), (K[5], K[6], F0, F1), (K[6], K[7], F0), (K[7], K[0], F0), (K[0], K[1], F0)):
        L = [hoch_(p) if len(p) == 2 else p for p in P]
        n = np.cross(np.subtract(L[1], L[0]), np.subtract(L[2], L[0]))
        n = n / np.linalg.norm(n)
        n = n if n[1] > 0 else -n
        q = np.subtract(L[1], L[0]) / np.linalg.norm(np.subtract(L[1], L[0]))
        r = np.cross(n, q)
        g.poly('PiSchiefer', L, uv=[(float(np.dot(p, q)), float(np.dot(p, r))) for p in L], n=tuple(n), age=.25, ash=0)
    for x, _ in f:
        g.tube('BlechDunkel', [(x, y1 - .05, f[0][1]), (x, y1 + 1.5, f[0][1])], .02, 5, **N0)
    # Gauben auf den unteren Dachflächen
    e, y = .30, 16.42
    lagen = [(x, ZF - e, 0) for x in (-4.95, 0, 4.95)] + [(x, ZB + e, 180) for x in (-4.95, 0, 4.95)] + [(q * (XM - e), ZQ / 2, q * 90) for q in (-1, 1)]
    for q in (-1, 1):
        n = np.array([4.45, 3.9]) / math.hypot(4.45, 3.9)
        m = np.array([(XM + XS) / 2, ZF / 2]) - n * e
        lagen.append((q * m[0], m[1], q * math.degrees(math.atan2(n[0], n[1]))))
        m = np.array([(XM + XS) / 2, (ZQ + ZB) / 2]) - n * [e, -e]
        lagen.append((q * m[0], m[1], q * (180 - math.degrees(math.atan2(n[0], n[1])))))
    for x, z, a in lagen:
        setze(g, teil('ohr', _ohr), x, y, z, a)
    # freistehender Schornstein hinter dem Mittelbau (DOM1 21,1; Lage aus dem Schnitt zweier Fotostrahlen bestätigt)
    Q = [(1.8, -15.7), (3.0, -15.7), (3.0, -16.9), (1.8, -16.9)]
    g.sweep('PiZiegel', Q, [(.12, 7.2), (.12, 9.0), (0, 9.2), (0, 21.0), (.08, 21.05), (.08, 21.5), (-.25, 21.5)], closed=True, smooth=False, age=.4, ash=0)
    g.kol(Q[::-1], 7, 21)
    g.kol(R, 6, 19)


def einwaerts(R, e):
    """Umriss (im Uhrzeigersinn von oben) um e nach innen versetzt"""
    n = len(R)
    aus = []
    P = np.array(R, float)
    for i in range(n):
        a, b, c = P[i - 1], P[i], P[(i + 1) % n]
        t0, t1 = (b - a) / np.linalg.norm(b - a), (c - b) / np.linalg.norm(c - b)
        n0, n1 = np.array([t0[1], -t0[0]]), np.array([t1[1], -t1[0]])
        m = (n0 + n1) / (1 + n0 @ n1)
        aus.append(tuple(b + m * e))
    return aus


def bau():
    g = Geo()
    g.raum = MUSEUM
    h = Geo()
    h.raum = MUSEUM
    halle(h)
    dazu(g, h)
    spiegeln(g, h)
    mittelbau(g)
    for q in (-1, 1):
        P = [(q * XM, 0), (q * XE, 0), (q * XE, ZR), (q * XM, ZR)]
        g.kol(P if q < 0 else P[::-1], 6, 15.8)
    return entdoppeln(g)


def strahler():
    return [((x, 7.75, 1.6), 120) for x in (-40, -32.7, -25.5, -18.3, 18.3, 25.5, 32.7, 40)] + [((x, 7.75, 6.2), 140) for x in (-7.5, -2.5, 2.5, 7.5)]
