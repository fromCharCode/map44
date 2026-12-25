"""Löwenhof: Ostflügel an der Gasse zum Johanneum, Loggienfront zum Garten, Einfriedung und Nebenbau an der Schössergasse.

Gartenfront nach einer Schrägaufnahme (Tafeln, Brüstungsbänder, Geländer), Ostfront aus einer Aufnahme durch das Gittertor, Dachebenen aus dem
Oberflächenmodell. Die Südhälfte der Gartenfront ist auf keinem Foto ganz zu sehen und im selben Muster fortgesetzt.
"""
from lolib import *
from lolib import _r

OX, OZ, OY = 603.0, -173.0, 0.0
INFO = {"file": "loewen_b.glb", "x": OX, "z": OZ, "y": OY, "yaw": 0.0, "teilhoehe": 34.0, "zelle": 26.0, "boden": .06,
        "notes": "Löwenhof Ostflügel und Gartenseite: Umriss LoD2, Gartenfront nach Schrägfoto, Dach nach dem Oberflächenmodell, Südteil sinngemäß."}
ANSICHTEN = {}
E_ = ortsnetz(OX, OZ)
QO = Wand([E_(F), E_(LN)])
V0, V1, V2, V3 = (Wand([E_(a), E_(b)]) for a, b in ((L1, L2), (L2, L3), (L3, L4), (L4, L5)))
VS = Wand([E_(L5), E_(L6)])
BAND, ROT, ORA, CRE, RG = 'PutzTaube', 'TuerRot', 'TuerHolz', 'PutzCreme', 'RahmenGrau'
OS, M = 'PutzCreme', 'BiberBraun'
BAENDER = ((3.0, 3.75), (6.0, 6.8), (8.95, 9.85), (12.1, 13.1))
FELD = ((3.75, 6.0), (6.8, 8.95), (9.85, 12.1))
TL = 2.0                                                           # Tiefe der Loggien
p3 = lambda p, dy=0.0: (p[0] - OX, p[2] + dy, p[1] - OZ)


# ---------------------------------------------------------------- Gartenfront
def loggia(g, w, a, e, u, o, li=True, re=True):
    """offene Loggia: Rückwand mit halb geschlossenen Markisen und Fenstertüren, seitlich dunkle Holzwände"""
    b = Wand([innen(w, a, TL), innen(w, e, TL)])
    v = vorn_(w, (a + e) / 2)
    n = max(1, round(b.L / 1.55))
    f = b.L / n
    ops = []
    for i in range(n):
        q = Op(f * (i + .5), f - .16, u + .06, o - .12)
        ops.append(q)
        zu = (.35, .62, .15, 1.0, .5)[(i * 2 + int(a * 3 + u)) % 5]
        ym = q.y1 - (q.y1 - q.y0) * zu
        g.fenster(b, q, .07, frame=None, mat=RG, glas=None, sill=False, **N0)
        g.rect(b, q.a, q.b, ym, q.y1, -.06, CRE, **KT)
        if zu < 1:
            g.raum = 3
            g.fenster(b, Op(q.c, q.b - q.a, q.y0, ym), .07, frame=None, mat=RG, cols=1, rows=1, bar=.05, rahmen=.06, glas='GlasHaus', holz=RG, sill=False, **N0)
            g.raum = 0
    g.panel(b, 0, b.L, u, o, ops, 0, RG, **N0)
    for ja, s, q in ((li, a, 1), (re, e, -1)):
        if ja:
            c = Wand([innen(w, s, 0), innen(w, s, TL)] if q > 0 else [innen(w, s, TL), innen(w, s, 0)])
            c = c if float(np.array(c.n[0]) @ np.array(w.t[0])) * q > 0 else Wand([c.xz(c.L, 0), c.xz(0, 0)])
            g.rect(c, 0, c.L, u, o, 0, ROT if q < 0 else WS, **KT)
    ring = [w.xz(a, 0), w.xz(e, 0), w.xz(e, -TL), w.xz(a, -TL)]
    g.poly('Platten', [(x, u + .004, z) for x, z in ring], n=(0, 1, 0), **KT)
    g.poly(WS, [(x, o - .004, z) for x, z in ring], n=(0, -1, 0), **KW)
    gelaender(g, w, a, e, u)


def tafel(g, w, a, e, u, o, art):
    """geschlossene Tafel (Farbe), Fenster 'W' oder Fenster mit halb geschlossenem Sonnenschutz 'H'"""
    d = -.10
    if art in 'WH':
        ym = o - (o - u) * .38 if art == 'H' else o
        if art == 'H':
            g.rect(w, a, e, ym, o, d, CRE, **KT)
        g.raum = 3
        k = 2 if e - a > 1.4 else 1
        for i in range(k):
            f = (e - a) / k
            g.fenster(w, Op(a + f * (i + .5), f, u, ym), .10, d=d, frame=None, mat=RG, cols=1, rows=1, bar=.05, rahmen=.055, glas='GlasHaus', holz=RG, sill=False, **N0)
            g.box(w, a + f * i + .05, a + f * (i + 1) - .05, u + .92, u + .98, d - .10, d - .03, RG, faces='ftb', **N0)
        g.raum = 0
        return
    c = .018
    g.rect(w, a, e, u, o, d - .03, RG, **N0)
    flaeche(g, w, a + c, e - c, u + c, o - c, d - .03, d, KT if art == CRE else KP, 'flrtb', art)


TAFELN = {                                                         # je Geschoss: Kanten und Füllungen, None = Loggia
    'V1': (((4.57, 6.0, ROT), (6.0, 8.0, 'H'), (8.0, 9.01, ROT), (9.01, 9.92, 'W'), (9.92, 11.0, ORA)),
           ((4.57, 5.49, ORA), (5.49, 6.28, CRE), (6.28, 7.27, ROT), (7.27, 8.15, CRE), (8.15, 8.74, ORA)),
           ((4.57, 5.10, ROT), (5.10, 7.09, CRE), (7.09, 7.71, ROT), (7.71, 8.94, ORA), (8.94, 9.81, 'W'), (9.81, 10.86, ROT), (10.86, 11.74, CRE), (11.74, 12.53, ORA))),
    'V3': (((0.0, 1.0, ORA), (1.0, 2.6, 'W'), (2.6, 3.5, ROT), (3.5, 4.5, CRE), (4.5, 5.4, ORA)),
           ((1.2, 2.1, ROT), (2.1, 3.0, CRE), (3.0, 4.6, 'H'), (4.6, 5.5, ORA), (5.5, 6.4, ROT), (6.4, 7.3, CRE)),
           ((0.0, .9, ROT), (.9, 1.9, CRE), (1.9, 2.8, ORA), (2.8, 4.4, 'W'), (4.4, 5.3, ROT), (5.3, 6.1, ORA)))}


def garten(g):
    P = [E_(p) for p in (L1, L2, L3, L4, L5)]
    z = Wand(P)
    for y0, y1 in BAENDER:
        zugleiste(g, BAND, z, 0, z.L, 0, [(-.30, y0 + .02), (0, y0), (0, y1), (-.30, y1 + .004)], True, **KG)
        zugleiste(g, 'Zink', z, 0, z.L, 0, [(-.12, y1 + .006), (.015, y1 + .006), (.015, y1 - .04), (0, y1 - .045)][::-1], True, **N0)
    for k, (u, o) in enumerate(FELD):
        for w, n in ((V1, 'V1'), (V3, 'V3')):
            T = TAFELN[n][k]
            for a, e, art in T:
                tafel(g, w, a, e, u, o, art)
            if T[0][0] > .3:
                loggia(g, w, 0, T[0][0], u, o, li=n == 'V1')
            if T[-1][1] < w.L - .3:
                loggia(g, w, T[-1][1], w.L, u, o, li=True, re=n == 'V3')
        loggia(g, V2, 0, V2.L, u, o, li=False, re=False)
        gelaender(g, V0, .02, V0.L, u)
        # Zwickel hinter der einspringenden Ecke
        for p in (L3, L4):
            q = V1 if p is L3 else V3
            s = V1.L if p is L3 else 0
            x, y = innen(q, s, TL), innen(V2, 0 if p is L3 else V2.L, TL)
            c = Wand([x, y] if p is L3 else [y, x])
            offen_l = TAFELN['V1'][k][-1][1] < V1.L - .3 if p is L3 else TAFELN['V3'][k][0][0] > .3
            if not offen_l:                                        # Loggia endet an der geschlossenen Front daneben
                c = Wand([innen(V2, 0, 0), innen(V2, 0, TL)]) if p is L3 else Wand([innen(V2, V2.L, TL), innen(V2, V2.L, 0)])
                f = np.array(c.n[0]) @ np.array(V2.t[0])
                if (f < 0) == (p is L3):
                    c = Wand([c.xz(c.L, 0), c.xz(0, 0)])
                g.rect(c, 0, c.L, u, o, 0, ROT, **KT)
                continue
            r = [E_(p), x, y]
            r = r if flaeche2(r) < 0 else r[::-1]
            if c.L > .05 and float(np.array(c.n[0]) @ (np.array(E_(p)) - np.array(c.xz(c.L / 2, 0)))) < 0:
                c = Wand([c.xz(c.L, 0), c.xz(0, 0)])
            g.rect(c, 0, c.L, u, o, 0, CRE, **KT)
            g.poly('Platten', [(a, u + .004, b) for a, b in r], n=(0, 1, 0), **KT)
            g.poly(WS, [(a, o - .004, b) for a, b in r], n=(0, -1, 0), **KW)
    # Erdgeschoss, .5 m zurückgesetzt
    i1, i2, i3 = treff(V1, .5, V2, .5), treff(V2, .5, V3, .5), innen(V3, V3.L, .5)
    for w, X in ((Wand([innen(V1, 0, .5), i1]), ((.25, 4.6, 'G'), (4.6, 5.7, ORA), (5.7, 7.6, 'G'), (7.6, 8.5, ORA), (8.5, 10.6, 'G'), (10.6, 11.4, ROT), (11.4, 12.4, 'G'))),
                 (Wand([i1, i2]), ((.2, 1.1, ROT), (1.1, 2.3, 'T'), (2.3, 3.4, ORA), (3.4, 6.9, 'G'))),
                 (Wand([i2, i3]), ((.4, 3.6, 'G'), (3.6, 4.5, ORA), (4.5, 7.4, 'G'), (7.4, 8.3, ROT), (8.3, 11.4, 'G')))):
        ops = []
        for a, e, art in X:
            q = Op((a + e) / 2, e - a, -.5 if art == 'T' else .06, 2.80)
            ops.append(q)
            if art in 'GT':
                g.raum = 3
                g.fenster(w, q, .12, frame=None, mat=RG, cols=max(1, round((e - a) / 1.05)), rows=1, bar=.06, rahmen=.07, glas='GlasHaus', holz=RG, sill=False, **N0)
                g.raum = 0
            else:
                g.rect(w, a, e, q.y0, q.y1, -.03, art, **KP)
        g.panel(w, 0, w.L, -.9, 3.02, ops, 0, RG, **N0)
    ring = [E_(L2), E_(L3), E_(L4), E_(L5), i3, i2, i1, innen(V1, 0, .5)]
    g.poly(WS, [(x, 3.0, zz) for x, zz in ring], n=(0, -1, 0), **KW)
    g.rect(V0, 0, V0.L, -.9, 13.1, -.001, WS, **KW)
    # Vordach am Hauseingang in der Innenecke
    g.box(V2, .4, 5.4, 2.86, 3.06, .0, 1.7, 'BetonHell', faces='flrtb', **KG)
    # Südwand neben Sporergasse 9
    hofwand(g, [E_(L5), E_(L6)], -.7, 13.1, FELD, WS, 2.2, 1.0)


def penthaus(g):
    """Terrassengeschoss: weiße Dachkante, dahinter Glas- und Holzfelder, schräge Stützen, Stabgeländer an der Brüstung"""
    deck(g, 'Platten', [E_(p) for p in (L2, L3, L4, L5, L6, (609, -163), (606.5, -183), (604, -186), (592.3, -187.5), L1)], 13.12, age=.3, ash=0)
    for w, a, e in ((V0, .02, V0.L), (V1, 0, V1.L), (V2, 0, V2.L), (V3, 0, V3.L)):
        gelaender(g, w, a, e, 13.1, hoch=1.10)
    K = [K0, K1, K2, K3]
    W = [Wand([E_(a[:2]), E_(b[:2])]) for a, b in zip(K, K[1:])]
    h, t = .46, .95
    I = [innen(W[0], 0, t), treff(W[0], t, W[1], t), treff(W[1], t, W[2], t), innen(W[2], W[2].L, t)]
    for i, (w, a, b) in enumerate(zip(W, K, K[1:])):
        n = vorn_(w, w.L / 2)
        ya, yb = a[2], b[2]
        g.poly(WS, [_r(w, 0, ya - h, 0), _r(w, w.L, yb - h, 0), _r(w, w.L, yb + .05, 0), _r(w, 0, ya + .05, 0)], n=n, **KW)
        g.poly(WS, [_r(w, 0, ya - h, 0), _r(w, w.L, yb - h, 0), (I[i + 1][0], yb - h, I[i + 1][1]), (I[i][0], ya - h, I[i][1])], n=(0, -1, 0), **KW)
        c = Wand([I[i], I[i + 1]])
        yt = min(ya, yb) - h - .06
        k = max(3, round(c.L / 1.25))
        f, ops = c.L / k, []
        for j in range(k):
            q = Op(f * (j + .5), f - .10, 13.18, yt)
            ops.append(q)
            if j % 4 == 3:
                g.rect(c, q.a, q.b, q.y0, q.y1, -.04, ROT if (i + j) % 2 else ORA, **KP)
                continue
            g.raum = 3
            g.fenster(c, q, .08, frame=None, mat=RG, cols=1, rows=1, bar=.05, rahmen=.05, glas='GlasHaus', holz=RG, sill=False, **N0)
            g.raum = 0
        g.panel(c, 0, c.L, 13.1, yt + .06, ops, 0, RG, **N0)
        g.poly(CRE, [_r(c, 0, yt + .06, 0), _r(c, c.L, yt + .06, 0), _r(c, c.L, yb - h, 0), _r(c, 0, ya - h, 0)], n=n, **KT)
        for u in (.3, .72):                                        # schräge Stahlstützen unter der Dachkante
            s = w.L * u
            g.tube(RG, [_r(w, s, 13.1, -.75), _r(w, s + .75, ya + (yb - ya) * (s + .75) / w.L - h, -.10)], .055, 6, **N0)
    a, b = _r(W[0], 0, 0, 0), _r(W[0], 0, 0, -t)                    # Stirn der Dachkante am Ziegeldach
    n = (-W[0].t[0][0], 0, -W[0].t[0][1])
    g.poly(WS, [(a[0], K0[2] - h, a[2]), (a[0], K0[2] + .05, a[2]), (b[0], K0[2] + .05, b[2]), (b[0], K0[2] - h, b[2])], n=n, **KW)
    # flache Hofdächer
    kw = dict(age=.3, ash=0)
    k1 = p3(K1, .05)
    poly(g, 'ZinkDach', [p3(FS), p3(K0, .05), k1], **kw)
    poly(g, 'ZinkDach', [p3(FS), k1, p3(R0)], **kw)
    poly(g, 'ZinkDach', [p3(R0), k1, p3(K2, .05)], **kw)
    poly(g, 'ZinkDach', [p3(R0), p3(K2, .05), p3(RS)], **kw)
    poly(g, 'ZinkDach', [p3(RS), p3(K2, .05), p3(K3, .05), p3((L6[0], L6[1], 17.4), .0)], **kw)
    # Südgiebel über dem Dach von Sporergasse 9
    w = Wand([E_(L6), E_(F)])
    s, n = lauf(HH, RS), vorn_(w, 1)
    g.poly(WS, [_r(w, 0, 11.5, 0), _r(w, s + 2, 11.5, 0), _r(w, s, RS[2], 0), _r(w, 0, 17.4, 0)], n=n, **KW)
    w = Wand([E_(K3[:2]), E_(L6)])
    g.poly(WS, [_r(w, 0, 13.1, 0), _r(w, w.L, 13.1, 0), _r(w, w.L, 17.4, 0), _r(w, 0, K3[2] + .05, 0)], n=vorn_(w, .5), **KW)


# ---------------------------------------------------------------- Ostfront an der Gasse
def ostfront(g):
    w = QO
    X = (2.2, 4.55, 8.5, 10.7, 12.9, 15.1, 17.5, 19.9, 23.8, 27.0, 29.5)
    R = ((2.85, 4.80), (6.05, 8.10), (9.25, 11.10))
    G_ = ((2.2, 5.7), (8.5, 21.05), (23.8, 30.65))
    b = 1.15
    ops = []
    for u, o in R:
        for a in X:
            q = Op(a + b / 2, b, u, o)
            ops.append(q)
            g.raum = 3
            g.fenster(w, q, .22, d=-.05, frame=None, mat='PutzGreige', cols=1, rows=1, bar=.05, rahmen=.06, glas='GlasHaus', holz='FensterBraun', sill=False, **KP)
            g.raum = 0
            g.box(w, q.a - .03, q.b + .03, u - .05, u, -.20, .05, 'Zink', faces='flrt', **N0)
    # Fensterbänder: bräunliche Felder 5 cm hinter der Putzfläche, darüber und darunter helle Bänder
    felder = [Op((a + e) / 2, e - a, u - .02, o + .02) for u, o in R for a, e in G_]
    lochwand(g, w, 0, w.L, 2.62, 12.4, felder, mat=OS, **KW)
    for f in felder:
        g.fenster(w, f, .05, frame=None, mat=OS, glas=None, sill=False, **KW)
        g.panel(w, f.a, f.b, f.y0, f.y1, [q for q in ops if f.a - .01 <= q.a and q.b <= f.b + .01 and f.y0 <= q.y0 + .01 and q.y1 <= f.y1 + .01], -.05, 'PutzTaube', **KW)
    # Erdgeschoss: Türen, geschlossene Rollläden, schmale Glasfelder
    eg = []
    for s, br, y0, y1, art in ((3.3, 1.0, .25, 2.30, 'TuerDunkel'), (6.6, .95, .22, 2.25, RG), (9.6, .9, .22, 2.30, 'PutzKur'), (12.4, 1.05, .2, 2.35, 'G'),
                               (16.0, .9, .2, 2.30, 'PutzKur'), (19.4, 1.05, .2, 2.35, 'G'), (24.6, .9, .15, 2.30, 'PutzKur'), (28.2, 1.05, .12, 2.35, 'G')):
        q = Op(s, br, y0 - .7, y1)
        eg.append(q)
        g.raum = 3 if art == 'G' else 0
        g.fenster(w, q, .20, frame=None, mat=OS, cols=1, rows=1, bar=.05, rahmen=.08, glas='GlasHaus' if art == 'G' else None, holz=RG, sill=False, **KP)
        g.raum = 0
        if art != 'G':
            g.rect(w, q.a, q.b, q.y0, q.y1, -.17, art, **KP)
    lochwand(g, w, 0, w.L, -.7, 2.62, eg, mat=OS, **KW)
    zugleiste(g, WS, w, 0, w.L, 0, [(0, 2.44), (.02, 2.45), (.02, 2.62), (0, 2.63)], True, **KP)
    zugleiste(g, 'SteinHell', w, 0, w.L, 0, [(.03, -.7), (.03, .42), (0, .45)], True, **KG)
    zugleiste(g, RA, w, 0, w.L + .40, 0, [(0, 12.06), (.05, 12.08), (.06, 12.22), (.11, 12.26), (.13, 12.36), (.26, 12.46), (.40, 12.54), (.43, 12.66), (.43, 12.74), (0, 12.78)], True, **KG)
    zugleiste(g, 'Zink', w, 0, w.L + .45, 0, [(.40, 12.74), (.50, 12.72), (.56, 12.78), (.57, 12.87), (.54, 12.87), (.49, 12.79), (.40, 12.80)], True, **N0)
    for s in (.25, 22.3, 31.9):
        rohr(g, w, s, .1, 12.4, .09, .055)
    poly(g, M, [_r(w, 0, YL, .5), p3(GF), p3(R0), p3(RS)], age=.1, ash=0)
    first(g, p3(R0, .02), p3(RS, .02), M)
    pr = PE
    for s in (3.7, 6.0, 9.1, 11.4, 14.4, 17.5, 19.7, 23.8, 26.2):  # weiße Kastengauben mit flachem Blechdeckel
        kastengaube(g, w, s, 1.10, 1.45, 13.75, pr, WS, RG, .15, .16)
        c, yt, t1 = .75, 15.40, pr.t(15.40) + .05
        g.poly('Zink', [_r(w, s - c, yt, -pr.t(13.75) + .20), _r(w, s + c, yt, -pr.t(13.75) + .20), _r(w, s + c, yt + .04, -t1), _r(w, s - c, yt + .04, -t1)], n=(0, 1, 0), **N0)


# ---------------------------------------------------------------- Einfriedung und Nebenbau an der Schössergasse
def pfeiler(g, w, a, e, y0, y1, t=.45):
    """Betonpfeiler mit schrägem Kopf, darin eine flache Leuchte zur Straße"""
    v = .32
    P = [(a, 0), (e, 0), (e, -t), (a, -t)]
    H = (y1 - v, y1, y1, y1 - v)
    C = 'BetonHell'
    q = [_r(w, s, 0, d) for s, d in P]
    up = lambda i, y: (q[i][0], y, q[i][2])
    for i, n in enumerate(((0, 1), (1, 0), (0, -1), (-1, 0))):
        j = (i + 1) % 4
        nn = (w.t[0][0] * n[0] + w.n[0][0] * n[1], 0, w.t[0][1] * n[0] + w.n[0][1] * n[1])
        g.poly(C, [up(i, y0), up(j, y0), up(j, H[j]), up(i, H[i])], n=nn, **KG)
    poly(g, C, [up(i, H[i]) for i in range(4)], age=.4, ash=0)
    k = (y1 - H[0]) / (e - a)
    c = lambda s, d: _r(w, s, H[0] + (s - a) * k + .008, d)
    poly(g, 'TuerDunkel', [c(a + .08, -.08), c(e - .10, -.08), c(e - .10, -t + .08), c(a + .08, -t + .08)], **N0)
    poly(g, 'Milchglas', [_r(w, s, H[0] + (s - a) * k + .014, d) for s, d in ((a + .13, -.13), (e - .15, -.13), (e - .15, -t + .13), (a + .13, -t + .13))], **N0)


def mauer(g, w, a, e, yb, yt):
    g.box(w, a, e, yb - .5, yt, -.34, -.06, 'BetonHell', faces='flrkt', **KG)
    g.box(w, a, e, yb - .5, yb + .46, -.36, 0, 'BetonHell', faces='flrkt', **KG)


def halme(g, w, a, e, y0, y1, seed):
    """Gitterfeld aus unregelmäßig geneigten Flachstäben, wie Schilfhalme"""
    rnd = np.random.default_rng(seed)
    n = 4 if lmlib.GROB else max(5, int((e - a) / .085))
    for i in range(n):
        s = a + (e - a) * (i + .5) / n
        k, h = rnd.uniform(-.07, .07), rnd.uniform(-.22, .06)
        g.tube('TuerDunkel', [_r(w, s, y0, -.18), _r(w, s + k, (y0 + y1) / 2, -.18), _r(w, s - k * .4, y1 + h, -.18)], .013, 4, **N0)


def torblatt(g, w, a, e, y0, y1, schlitze):
    """dunkles Blechtor, beidseitig sichtbar; schlitze = Ausschnitte in Halmform"""
    rnd = np.random.default_rng(7)
    ops = []
    n = 0 if lmlib.GROB or not schlitze else int((e - a - .5) / .19)
    for i in range(n):
        s = a + .3 + .19 * i
        ops.append(Op(s, .05, y0 + rnd.uniform(.18, .55), y1 - rnd.uniform(.12, .5)))
    v = Wand([w.xz(w.L, 0), w.xz(0, 0)])
    for x, f, d in ((w, lambda s: s, -.14), (v, lambda s: w.L - s, .20)):
        A_ = sorted((f(a), f(e)))
        g.panel(x, A_[0], A_[1], y0, y1, [Op(f(o.c), o.b - o.a, o.y0, o.y1) for o in ops], d, 'TuerDunkel', **N0)
    g.box(w, a, e, y0, y1, -.20, -.14, 'TuerDunkel', faces='lrtb', **N0)


def einfriedung(g):
    w = Wand([E_(LS), E_(G0)])                                     # Flucht der Schössergasse von Nord nach Süd
    B = lambda s: -.62 + .012 * s                                  # Gehweg steigt nach Süden leicht an
    yt = 1.34
    mauer(g, w, .02, 3.38, B(1), yt)
    mauer(g, w, 3.38, 3.93, B(3.6), .14)
    g.box(w, 3.30, 3.42, B(3), yt, -.36, -.04, 'BetonHell', faces='flrkt', **KG)
    halme(g, w, 3.44, 3.92, .14, 1.42, 3)
    pfeiler(g, w, 3.93, 4.33, B(4) - .5, 1.88)
    torblatt(g, w, 4.34, 5.28, B(5) + .06, 1.40, False)
    g.scheibe(w, 5.02, .78, [(.15, -.14), (.15, -.12), (.10, -.105), (0, -.10)], 14, 'BlechDunkel', sq=(.75, 1.4), **N0)
    pfeiler(g, w, 5.29, 5.69, B(5.5) - .5, 1.90)
    mauer(g, w, 5.69, 6.62, B(6), .16)
    halme(g, w, 5.74, 6.58, .16, 1.46, 5)
    mauer(g, w, 6.62, 7.76, B(7), 1.38)
    pfeiler(g, w, 7.76, 8.26, B(8) - .5, 1.95)
    torblatt(g, w, 8.28, 14.2, B(11) + .07, 1.42, True)
    pfeiler(g, w, 14.22, 14.70, B(14.5) - .5, 1.97)
    mauer(g, w, 14.70, 17.55, B(16), 1.42)
    # Nebenbau für Fahrräder und Abfall, flaches Gründach
    a, e, t, y1 = 17.55, w.L - .06, 5.6, 2.06
    R = [w.xz(a, -.05), w.xz(e, -.05), w.xz(e, -t), w.xz(a, -t)]
    for i in range(4):
        c = Wand([R[i], R[(i + 1) % 4]])
        if i in (0, 2):
            n = int(c.L / .14)
            g.rect(c, 0, c.L, -1.0, y1 - .16, -.06, 'TuerDunkel', **N0)
            for j in range(0 if lmlib.GROB else n):                # senkrechte Holzlattung
                s = c.L * (j + .5) / n
                g.box(c, s - .045, s + .045, B(20) + .12, y1 - .2, -.06, -.02, 'HolzLaerche', faces='flr', **KT)
            if lmlib.GROB:
                g.rect(c, 0, c.L, B(20) + .12, y1 - .2, -.02, 'HolzLaerche', **KT)
            g.rect(c, 0, c.L, -1.0, B(20) + .13, 0, 'BetonHell', **KG)
        else:
            g.rect(c, 0, c.L, -1.0, y1 - .16, 0, 'BetonHell', **KG)
    R = R if flaeche2(R) < 0 else R[::-1]
    g.sweep('BetonHell', R, [(-.10, y1 - .17), (.07, y1 - .17), (.07, y1), (-.12, y1)], closed=True, **KG)
    deck(g, 'Dachbahn', R, y1 - .05, age=.5, ash=0)
    kasten(g, R, -.6, y1)
    for a, e, h in ((0, 4.33, yt), (5.29, 8.26, 1.4), (14.22, 17.55, 1.42), (8.28, 14.2, 1.42), (4.34, 5.28, 1.4)):
        kasten(g, [w.xz(a, 0), w.xz(e, 0), w.xz(e, -.36), w.xz(a, -.36)], -.7, h)


def bau():
    g = Geo()
    garten(g)
    penthaus(g)
    ostfront(g)
    einfriedung(g)
    kasten(g, [E_(p) for p in (L1, L2, L3, L4, L5, L6, F, LN, (596, -190.5))], -.9, 12.8)
    return g


def strahler():
    return []
