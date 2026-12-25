"""Palais im Großen Garten, Südwestflügel; der Nordostflügel ist dasselbe Modell, um die Mitte des Baus gedreht.

Langseite mit drei Bogenfenstern, offener Bogenhalle und Dreiecksgiebel, Stirnseiten mit Türen und Volutengauben, Walmdach mit Knick und Zapfen.
"""
from pgglib import *
from pgglib import _r

OX, OZ, OY = 2252.24, 1453.35, 0.0                                 # U 0, V 17.85
INFO = {"file": "pgg_fluegel.glb", "x": OX, "z": OZ, "y": OY, "yaw": 0.0, "teilhoehe": 34.0, "zelle": 34.0, "boden": .06,
        "notes": "Palais im Großen Garten, Flügel: Umriss LoD2, Fassaden aus eingemessenen Fotos, Dach aus Foto und Oberflächenmodell."}
H = netz(OX, OZ)
V0, V1, V2, UA, UM = 12.55, 22.65, 23.25, 17.0, 7.30               # Hofseite, Langseite, Mittelvorsprung, Stirnseite, halbe Breite des Vorsprungs
KN, YK, YF, VF, UF = 3.0, 20.20, 22.0, 17.60, 12.15                # Dachknick: Einzug und Höhe; First: Höhe, Lage, halbe Länge
ANSICHTEN = {}
AUSSEN = [(-UA, V1), (-UM, V1), (-UM, V2), (UM, V2), (UM, V1), (UA, V1), (UA, V0), (-UA, V0)]


def langseite(g):
    w = Wand([H(-UA, V1), H(UA, V1)])
    kopf(g, w, 0.0, 'seite', 0, breite=9.70)
    kopf(g, w, 2 * UA - 9.70, 'seite', 1, breite=9.70)
    m = Wand([H(-UM, V1), H(-UM, V2), H(UM, V2), H(UM, V1)])
    f = Wand([H(-UM, V2), H(UM, V2)])
    X, D = (UM - 3.75, UM, UM + 3.75), DO
    # offene Bogenhalle
    g.st = SU
    ops, frei = [], []
    for i, c in enumerate(X):
        o = Op(c, 2.70, FU, 4.32, 'arch')
        ops.append(o)
        g.fenster(f, o, .78, frame=[(.02, 0), (0, -.02)], glas=None, sill=False, **KP)
        n = Op(c, 2.02, FU, 4.32, 'arch')
        g.panel(f, o.a, o.b, FU, 5.72, [n], d=-.74, **KG)
        g.fenster(f, n, .30, d=-.74, frame=[(.12, 0), (.12, .04), (0, .03)], glas=None, sill=False, **KP)
        g.raum = 2
        for q in (-1, 1):
            g.fenster(f, Op(c + q * .505, 1.01, 1.02, 4.20), .24, d=-.74, frame=None, glas='GlasHaus', cols=2, rows=6, bar=.03, rahmen=.085, holz=RA, sill=False, **N0)
        g.raum = 0
        g.box(f, n.a, n.b, 4.18, 4.36, -1.0, -.90, RA, faces='ftb', **N0)
        gitterbogen(g, f, Op(c, 2.02, 4.36, 4.36, 'arch', .98), -.96)
        g.rect(f, n.a, n.b, 4.3, 5.4, -1.02, 'GlasMatt', **N0)
        g.box(f, o.a, o.b, FU, .98, -1.05, .10, faces='ft', **KP)
        for q in (-1, 1):                                          # Kämpfergesims der Pfeiler
            a, b = sorted((c + q * 1.35, c + q * (1.875 if i != 1 or True else 2)))
            g.sweep('Stone', [(a, 0), (b, 0)], [(.05, 4.12), (.09, 4.16), (.13, 4.24), (.13, 4.32), (.05, 4.36)], w=f, caps=True, **KG)
        frei.append((c, lambda y: 1.36 if y < 4.32 else 1.42 + (y - 4.32) * .22))
        faecher(g, f, c, 4.32, 1.38, GU, .05, n=7, von=8, aussen=1.42)
    lochwand(g, f, 0, 2 * UM, FU, GU + .05, ops, **KW)
    bossen(g, f, 0, 2 * UM, frei)
    sockelzug(g, f, 0, 2 * UM, [(o.a, o.b) for o in ops])
    for a, b in ((0, .6), (.6 + 2 * UM, 1.2 + 2 * UM)):
        for y0, y1, d in ((FU, GU + .05, 0), (GO - .01, AR + .02, D), (AT - .02, 16.68, DA_)):
            g.st = SU if d == 0 else SO_
            g.rect(m, a, b, y0, y1, d, 'Stone', **KW)
        g.st = SU
        bossen(g, m, a, b)
        sockelzug(g, m, a, b)
    g.st = SO_
    # Festsaal: drei große Bogenfenster
    ops = []
    for c in X:
        o = fenster(g, f, c, 2.60, GO + .06, 11.15, D, 'arch', cols=4, rows=6, tief=.62, frame=[(.24, 0), (.24, .06), (.17, .09), (.13, .04), (.04, .05), (0, .02)])
        ops.append(o)
        docken(g, f, o.a, o.b, GO + .06, 8.40, D - .14, 9)
        figur(g, 'lh_muschel', f, c, 12.60, D + .03, .62)
        for q in (-1, 1):
            zwickelranke(g, f, c, q, 11.15, 1.62, 12.86, D)
            a, b = sorted((c + q * 1.32, c + q * 1.62))
            g.sweep('Stone', [(a, D), (b, D)], [(0, 11.02), (.05, 11.05), (.08, 11.14), (.08, 11.20), (0, 11.24)], w=f, caps=True, **KG)
    lochwand(g, f, 0, 2 * UM, GO - .01, AR + .02, ops, d=D, **KW)
    for q in (-1, 1):
        pilasterpaar(g, f, *sorted((UM + q * 5.72, UM + q * 7.05)), .42)
        c = UM + q * 1.875
        g.pilaster(f, c, .36, D + .05, BZ, AR, hb=.18, hc=.30, cap=False, **KP)
        ionkapitell(g, f, c, .36, D, D + .05, KA, AR)
        g.box(f, c - .22, c + .22, GO, BZ, D, D + .09, faces='flrt', c=.012, **KP)
    # Attika mit Büste, darüber der Dreiecksgiebel
    attika(g, f, 0, 2 * UM, UM, 3.75, 0, 'pg_bueste_b', .95, 1.36, (7.05, 6.60, 6.10, 5.65))
    for q in (-1, 1):
        for x, b in ((2.40, .42), (1.70, .34)):
            g.box(f, UM + q * x - b / 2, UM + q * x + b / 2, AT, 16.64, DA_ - .02, DA_ + .06, faces='flrt', c=.012, **KP)
        figur(g, 'pg_schnur_k', f, UM + q * 1.70, 16.36, DA_ + .06, .86)
    giebel(g, f)
    return w


def zwickelranke(g, w, c, q, yk, r, yo, d):
    """Rankenrelief in den Bogenzwickeln (nur nah)"""
    if lmlib.GROB:
        return
    v, g.grp = g.grp, 'nah'
    t = np.linspace(0, 1, 13)
    for a0, l, h in ((.62, .52, .30), (.95, .50, .20)):
        P = [(c + q * (r * math.cos(a0) + .10 + l * u * .55 + h * .4 * math.sin(u * 5)), yk + r * math.sin(a0) + .05 + l * u * .9 * (1 - .35 * u)) for u in t]
        P = [(s, min(y, yo - .06)) for s, y in P]
        g.tube('Stone', [_r(w, s, y, d + .02) for s, y in P], [.045 * (1 - .6 * u) for u in t], 5, **KG)
        for i in range(2, 13, 2):
            g.scheibe(w, P[i][0] + q * .05 * (-1) ** (i // 2), P[i][1] + .04 * (-1) ** (i // 2), [(.085, d), (.06, d + .05), (0, d + .06)], 6, sq=(1.3, .7), **KG)
    g.grp = v


def gitterbogen(g, w, o, d):
    """geschmiedetes Rankengitter im Türbogen"""
    if lmlib.GROB:
        return
    v, g.grp = g.grp, 'nah'
    r = o.w / 2
    for q in (-1, 1):
        for cx, cy, R, a0, dr in ((.30, .30, .26, 0, 9.4), (.68, .24, .20, 1.2, -8.6), (.42, .66, .20, 3.0, 8.2), (.12, .68, .15, .5, -7.5), (.82, .52, .10, 2.0, 6.5)):
            t = np.linspace(0, 1, 18)
            Q = [(o.c + q * r * (cx + R * (1 - .8 * u) * math.cos(a0 + dr * u)), o.y0 + r * (cy + R * (1 - .8 * u) * math.sin(a0 + dr * u))) for u in t]
            Q = [(s, y) for s, y in Q if y < o.y0 + math.sqrt(max(0, r * r - (s - o.c) ** 2)) * .98 and y > o.y0]
            if len(Q) > 3:
                g.tube('Eisen', [_r(w, s, y, d) for s, y in Q], .014, 4, **N0)
    for a in np.linspace(0, math.pi, 9)[1:-1]:
        g.tube('Eisen', [_r(w, o.c, o.y0 + .03, d), _r(w, o.c - r * .97 * math.cos(a), o.y0 + r * .97 * math.sin(a), d)], .010, 4, **N0)
    g.grp = v


def giebel(g, w):
    """Dreiecksgiebel mit Relief, Statue auf der Spitze und Fruchtvasen an den Enden"""
    b, y, h = 7.0, AO + .02, 2.62
    c = UM
    g.box(w, c - b, c + b, y - .02, y + .18, -.6, .30, faces='ft', **KG)
    V, N = w.map(np.array([c - b, c + b, c]), np.array([y + .1, y + .1, y + h]), np.full(3, .02), np.repeat([[0, 0, 1.0]], 3, 0))
    g.add('Stone', V, N, np.array([[0, 0], [2 * b, 0], [b, h]]), [(0, 1, 2)], **KG)
    figur(g, 'pg_dreieck', w, c, y + .16, .03, 1.14, 'SteinRuss')
    g.sweep('Stone', [(c - b - .30, y + .10), (c, y + h + .06), (c + b + .30, y + .10)], [(.30, -.45), (.30, .46), (.24, .46), (.20, .38), (.12, .34), (.10, .16), (.02, .12), (0, .02), (0, -.45)], w=w, plane='v', caps=True, fest=True, **KD)
    t = 3.2
    for q in (-1, 1):
        g.dach(DA, [_r(w, c + q * (b + .32), y + .42, .30), _r(w, c, y + h + .40, .30), _r(w, c, y + h + .40, -t - 1.6), _r(w, c + q * (b + .32), y + .42, -t * .2)], age=.45, ash=1.0)
    e = y + h + .30
    g.box(w, c - .30, c + .30, e - .25, e + .30, -.30, .34, c=.02, **KD)
    figur(g, 'ab_a', w, c, e + .30, .02, 2.05, 'SteinRuss')
    for q in (-1, 1):
        g.box(w, c + q * 6.72 - .32, c + q * 6.72 + .32, y + .1, y + .66, -.36, .30, c=.02, **KD)
        figur(g, 'pg_vase', w, c + q * 6.72, y + .66, -.02, .98, 'SteinRuss')


def dach(g):
    a = .46                                                        # Traufe vor der Wand
    R = lambda e, u=UA, v0=V0, v1=V1: [(-u + e, v1 - e), (u - e, v1 - e), (u - e, v0 + e), (-u + e, v0 + e), (-u + e, v1 - e)]
    A, K = R(-a), R(KN - a)
    F = [(-UF, VF), (UF, VF), (UF, VF), (-UF, VF), (-UF, VF)]
    dachband(g, H, A, K, TR, YK)
    dachband(g, H, K, F, YK, YF)
    gratleiste(g, H, *[(u, v, YK + .02) for u, v in K])
    for p, k, f in zip(A[:4], K[:4], F[:4]):
        gratleiste(g, H, (*p, TR + .02), (*k, YK + .02), (*f, YF + .02))
    gratleiste(g, H, (-UF, VF, YF + .03), (UF, VF, YF + .03), r=.075)
    # Dach über dem Mittelvorsprung der Langseite
    dachband(g, H, [(-UM - .1, V2 + a), (UM + .1, V2 + a)], [(-UM - .1, V1 - 1.0), (UM + .1, V1 - 1.0)], TR, TR + 1.5)
    for q in (-1, 1):
        x, z = H(q * UF, VF)
        g.lathe('BlechDunkel', (x, z), [(.42, YF - .30), (.40, YF + .10), (.24, YF + .22)], 8 if lmlib.GROB else 14, **N0)
        g.fig('pg_zapfen', x, YF + .10, z, 0, .98, 'SteinRuss')
        # Volutengauben über den Stirnseiten
        s = Wand([H(UA - .75, V1), H(UA - .75, V0)] if q > 0 else [H(-UA + .75, V0), H(-UA + .75, V1)])
        giebelgaube(g, s, s.L / 2, TR + .25, 2.9)
        f = Wand([H(-UM, V1 - .85), H(UM, V1 - .85)])
        kleine_gaube(g, f, UM + q * 4.9, 18.35, 2.0)


def bau():
    g = Geo()
    langseite(g)
    for w, i in ((Wand([H(UA, V1), H(UA, V0)]), 1), (Wand([H(-UA, V0), H(-UA, V1)]), 2)):
        kopf(g, w, 0.0, 'stirn', i)
    hof = Wand([H(UA, V0), H(-UA, V0)])
    kopf(g, hof, 0.0, 'hof', 2, breite=UA - 7.0)
    kopf(g, hof, UA + 7.0, 'hof', 0, breite=UA - 7.0)
    simse(g, Wand([H(-7.0, V0), H(-UA, V0), H(-UA, V1), H(-UM, V1), H(-UM, V2), H(UM, V2), H(UM, V1), H(UA, V1), H(UA, V0), H(7.0, V0)]))
    dach(g)
    P = [H(*p) for p in AUSSEN]
    g.kol(P if flaeche2(P) < 0 else P[::-1], FU, TR)
    kern(g)
    return g


def kern(g):
    """Dachkörper für die Kollision"""
    a = [H(-UF, VF - .4), H(UF, VF - .4), H(UF, VF + .4), H(-UF, VF + .4)]
    g.kol(a if flaeche2(a) < 0 else a[::-1], TR - .1, YF)


def strahler():
    return []
