"""Moritzhaus zwischen Frauenstraße und Galeriestraße: Eckhaus mit hellen Rahmenfeldern und Ziergittern, Osthaus mit Fensterbändern, niedriger Südostteil mit Dachterrasse.

Grundriss LoD2, Achsen und Höhen aus einer entzerrten Eckaufnahme, Dächer nach dem Oberflächenmodell, Hof- und Ostseiten ergänzt.
"""
from vilib import *
from vilib import _r

OX, OZ, OY = 655.0, -25.0, 0.0
INFO = {"file": "moritz.glb", "x": OX, "z": OZ, "y": OY, "yaw": 0.0, "teilhoehe": 34.0, "zelle": 26.0, "boden": .06,
        "notes": "Moritzhaus: Grundriss LoD2, Gliederung aus entzerrter Eckaufnahme, Dächer nach dem Oberflächenmodell; Ost- und Südostseite sinngemäß."}
ANSICHTEN = {}
E_ = ortsnetz(OX, OZ)
PO, PN, PC, PW, PS, PE = (678.1, -38.8), (654.3, -37.5), (636.9, -36.2), (632.9, -18.4), (650.2, -14.3), (665.4, -12.2)
PQ, PR_, PT = (668.6, -26.2), (677.0, -25.8), (674.1, -10.5)
GR, HE, OH, CR, ZI, FH = 'PutzTaube', 'PutzHell', 'PutzGreige', 'PutzCreme', 'Zink', 'RahmenGrau'
WN, WW_, WS_ = Wand([E_(PN), E_(PC)]), Wand([E_(PC), E_(PW)]), Wand([E_(PW), E_(PS)])
WN2, WS2 = Wand([E_(PO), E_(PN)]), Wand([E_(PS), E_(PE)])
WO = Wand([E_(PE), E_(PQ)])
PA = Profil((-.22, 16.72), (4.20, 23.30))
PB = Profil((-.22, 16.72), (2.50, 23.50))
OG = ((5.25, 8.20), (9.10, 11.90), (12.80, 15.55))
FELD = ((4.88, 8.30), (8.70, 12.05), (12.45, 15.85))
OG2 = ((5.75, 7.65), (9.50, 11.30), (13.20, 15.0))


def vier(g, mat, w, a, b, n=None):
    """Trichterfläche zwischen zwei Kanten; a, b = ((s, y, d), (s, y, d))"""
    P = [np.array(_r(w, *p)) for p in (a[0], a[1], b[1], b[0])]
    N = np.cross(P[1] - P[0], P[3] - P[0])
    m = sum(P) / 4
    ziel = np.array(_r(w, *n))                                     # Punkt in der Mitte der Öffnung
    if N @ (ziel - m) < 0:
        N = -N
    g.poly(mat, [tuple(p) for p in P], n=tuple(N / np.linalg.norm(N)), **KP)


def trichter(g, w, aussen, innen_, tief, mat):
    """schräg zulaufende Laibung von der Öffnung (a, e, u, o) in der Wand zur kleineren in der Tiefe"""
    a, e, u, o = aussen
    p, q, v, z = innen_
    n = ((p + q) / 2, (v + z) / 2, -tief / 2)
    for x, y in ((((a, u, 0), (a, o, 0)), ((p, v, -tief), (p, z, -tief))), (((e, u, 0), (e, o, 0)), ((q, v, -tief), (q, z, -tief))),
                 (((a, u, 0), (e, u, 0)), ((p, v, -tief), (q, v, -tief))), (((a, o, 0), (e, o, 0)), ((p, z, -tief), (q, z, -tief)))):
        vier(g, mat, w, x, y, n)


def band(g, w, a, e, u, o, b, mat, d=.03, seiten='lrtb'):
    """flacher Putzrahmen um eine Öffnung"""
    for k, r in (('l', (a - b, a, u, o)), ('r', (e, e + b, u, o)), ('b', (a - b, e + b, u - b, u)), ('t', (a - b, e + b, o, o + b))):
        if k in seiten:
            flaeche(g, w, *r, 0, d, KP, 'flrtb', mat)


def gross(g, w, a, e, y0, y1):
    """zweiflügeliges bodentiefes Fenster mit Glasbrüstung"""
    o = Op((a + e) / 2, e - a, y0, y1)
    g.raum = 3
    g.fenster(w, o, .24, frame=None, mat=GR, cols=2, rows=1, bar=.07, rahmen=.075, glas='GlasHaus', holz=FH, sill=False, **KP)
    g.raum = 0
    g.rect(w, a + .03, e - .03, y0 + .08, y0 + .98, -.08, 'GlasBrust', **N0)
    g.box(w, a, e, y0 + .98, y0 + 1.03, -.11, -.05, FH, faces='ftb', **N0)
    return o


def rahmenfenster(g, w, a, e, u, o):
    """helles Putzfeld mit trichterförmiger Laibung, dunkles Fenster und Ziergitter in der Tiefe"""
    b, m, t = .20, (a + e) / 2, .44
    y0, y1 = u + .40, o - .24
    trichter(g, w, (a + b, e - b, u + b, o - b), (m - .55, m + .55, y0, y1), t, HE)
    g.raum = 3
    g.fenster(w, Op(m, 1.10, y0, y1), t + .05, d=0, frame=None, mat=HE, cols=2, rows=1, bar=.07, rahmen=.075, glas='GlasHaus', holz=FH, sill=False, **KP)
    g.raum = 0
    band(g, w, a + b, e - b, u + b, o - b, b, HE)
    gussgitter(g, w, m - .54, m + .54, y0 + .02, 1.0, -t + .07, teil=.36)
    return Op(m, e - a - 2 * b, u + b, o - b)


def laden(g, w, a, e, y0, tief=.30, tuer=False, mat=GR, y1=3.55, rahm=HE):
    """raumhohes Schaufenster in hellem Rahmen"""
    n = max(1, round((e - a) / 1.25))
    o = Op((a + e) / 2, e - a, -.4, y1)
    g.fenster(w, o, tief + .03, frame=None, mat=mat, glas=None, sill=False, **KP)
    g.raum = 4
    for i in range(n):
        x = a + (e - a) * (i + .5) / n
        g.fenster(w, Op(x, (e - a) / n, y0 + .02, 2.80), tief, frame=None, mat=FH, cols=1, rows=1, bar=.05, rahmen=.055, glas='GlasHaus', holz=FH, sill=False, **N0)
        g.fenster(w, Op(x, (e - a) / n, 2.86, y1), tief, frame=None, mat=FH, cols=1, rows=1, bar=.05, rahmen=.055, glas='GlasHaus', holz=FH, sill=False, **N0)
    g.raum = 0
    g.box(w, a, e, 2.78, 2.88, -tief - .02, -tief + .06, FH, faces='ftb', **N0)
    g.box(w, a, e, -.5, y0, -tief - .04, .02, 'SteinHell', faces='ft', **N0)
    if rahm:
        band(g, w, a, e, y0, y1, .14, rahm, .025, 'lrt')
    return o


def trichterportal(g, w, a, e, p, q, y0):
    """breites Portal mit schrägen Seitenwänden, Glasfront 1,1 m hinter der Flucht"""
    t = 1.10
    trichter(g, w, (a, e, y0 - .02, 3.62), (p, q, y0, 3.12), t, HE)
    band(g, w, a, e, y0, 3.62, .14, HE, .025, 'lrt')
    v = Wand([w.xz(p, -t), w.xz(q, -t)])
    g.raum = 4
    n = max(2, round((q - p) / 1.2))
    for i in range(n):
        g.fenster(v, Op((q - p) * (i + .5) / n, (q - p) / n, y0 + .02, 2.45), .05, frame=None, mat=FH, cols=1, rows=1, bar=.05, rahmen=.06, glas='GlasHaus', holz=FH, sill=False, **N0)
        g.fenster(v, Op((q - p) * (i + .5) / n, (q - p) / n, 2.52, 3.12), .05, frame=None, mat=FH, cols=1, rows=1, bar=.05, rahmen=.06, glas='GlasHaus', holz=FH, sill=False, **N0)
    g.raum = 0
    g.box(v, 0, q - p, 2.42, 2.55, -.09, .05, FH, faces='ftb', **N0)
    g.box(v, 0, q - p, y0 - .05, y0 + .06, -.09, .03, FH, faces='ft', **N0)
    return Op((a + e) / 2, e - a, y0 - .02, 3.62)


def eckfront(g, w, q, y0, durchgang=False):
    """eine Front des Eckhauses; q = 1: Straßenecke links, -1: rechts"""
    k = w.L / 18.24
    X = lambda a, e: (a * k, e * k) if q > 0 else (w.L - e * k, w.L - a * k)
    ops = []
    for (u, o), (fu, fo) in zip(OG, FELD):
        for a, e in ((1.20, 2.50), (3.20, 4.45), (14.20, 15.40), (16.0, 17.20)):
            ops.append(gross(g, w, *X(a, e), u, o))
        for a, e in ((1.10, 4.55), (14.10, 17.30)):                # Schattenfugen über und unter dem Fensterpaar
            a, e = X(a, e)
            for y, h in ((u - .16, .12), (o + .10, .07)):
                flaeche(g, w, a, e, y, y + h, 0, .05, KP, 'flrtb', GR)
        for a, e in ((5.65, 8.05), (8.30, 10.70), (10.95, 13.35)):
            ops.append(rahmenfenster(g, w, *X(a, e), fu, fo))
    lochwand(g, w, 0, w.L, 4.45, 16.30, ops, mat=GR, **KW)
    a, e = X(5.85, 12.70)
    p, r = X(7.35, 11.20)
    lad = [laden(g, w, *X(1.07, 4.73), y0, tuer=True), trichterportal(g, w, a, e, p, r, y0)]
    a, e = X(13.95, 17.35)
    if durchgang:                                                  # dunkle Durchfahrt zum Hof
        o = Op((a + e) / 2, e - a, y0, 3.55)
        g.fenster(w, o, 3.4, frame=None, mat=GR, glas=None, sill=False, **KP)
        g.rect(w, a, e, y0, 3.55, -3.35, 'BlechDunkel', **N0)
        band(g, w, a, e, y0, 3.55, .14, HE, .025, 'lrt')
        lad.append(o)
    else:
        lad.append(laden(g, w, a, e, y0))
    lochwand(g, w, 0, w.L, -.8, 4.47, lad, mat=GR, **KW)
    sockel(g, w, 0, w.L, lad, y=.95, aus=.03, rand=.14)


def blechkasten(g, w, s0, s1, y0, y1, d, pr, tief=.16, teile=2, pfosten=(), glas=True):
    """Gaube aus Stehfalzblech mit kräftigem Rahmen; tief > 1 ergibt eine Dachloggia"""
    r = .17
    o = Op((s0 + s1) / 2, s1 - s0 - 2 * r, y0 + r * .6, y1 - r)
    g.raum = 3
    g.fenster(w, o, tief, d=d, frame=None, mat=ZI if tief < 1 else 'BlechDunkel', cols=teile, rows=1, bar=.07, rahmen=.06, glas='GlasHaus', holz=FH, sill=False, **N0)
    g.raum = 0
    g.panel(w, s0, s1, y0, y1, [o], d, ZI, **N0)
    tu, to = max(pr.t(y0), 0) + .3, pr.t(y1) + .1
    for q, x in ((-1, s0), (1, s1)):
        g.poly(ZI, [_r(w, x, y0, d), _r(w, x, y1, d), _r(w, x, y1, -to), _r(w, x, y0, -tu)], n=(w.t[0][0] * q, 0, w.t[0][1] * q), **N0)
        if not lmlib.GROB:                                         # Stehfalze der Wange
            for k in (.33, .66):
                t = -d + (to + d) * k
                yb = max(y0, pr.y(max(t, pr.T[0])))
                if yb < y1:
                    g.tube(ZI, [_r(w, x + q * .012, yb, -t), _r(w, x + q * .012, y1, -t)], .014, 4, **N0)
    g.poly(ZI, [_r(w, s0, y1, d), _r(w, s1, y1, d), _r(w, s1, y1 + .03, -to), _r(w, s0, y1 + .03, -to)], n=(0, 1, 0), **N0)
    g.poly(ZI, [_r(w, s0, y0, d), _r(w, s1, y0, d), _r(w, s1, y0, -tu), _r(w, s0, y0, -tu)], n=(0, -1, 0), **N0)
    for x in pfosten:
        g.box(w, s0 + (s1 - s0) * x - .03, s0 + (s1 - s0) * x + .03, y0 + r * .6, y1 - r, d - .10, d - .03, ZI, faces='flr', **N0)
    if tief > 1:
        g.rect(w, o.a, o.b, y0 + r * .6, y0 + 1.0, d - .06, 'GlasBrust', **N0)


def dach_eck(g):
    """Mansarddach des Eckhauses mit Kastengauben und Dachloggien"""
    zug = Wand([E_(PN), E_(PC), E_(PW), E_(PS)])
    zugleiste(g, HE, zug, 0, zug.L, 0, [(0, 16.22), (.05, 16.24), (.06, 16.50), (.10, 16.54), (.12, 16.66), (0, 16.68)], True, **KG)
    zugleiste(g, ZI, zug, 0, zug.L, 0, [(.13, 16.58), (.22, 16.62), (.25, 16.72), (.22, 16.78), (0, 16.74)], True, **N0)
    # Dachflächen: hinter den Loggien erst über deren Decke beginnen
    ueber = Profil((PA.t(19.40), 19.40), PA.P[-1])
    dach(g, WN, 0, WN.L, PA, 'BiberNeu', rechts=lambda t: schnitt_s(WN, WW_, t))
    for w, li, re in ((WW_, WN, WS_), (WS_, WW_, None)):
        k = w.L / 18.24
        dach(g, w, 0, 5.62 * k, PA, 'BiberNeu', links=lambda t, w=w, v=li: schnitt_s(w, v, t))
        dach(g, w, 5.62 * k, 11.70 * k, ueber, 'BiberNeu')
        dach(g, w, 11.70 * k, w.L, PA, 'BiberNeu', rechts=(lambda t, w=w, v=re: schnitt_s(w, v, t)) if re else None)
    for w, v in ((WN, WW_), (WW_, WS_)):
        first(g, _r(w, schnitt_s(w, v, -.22), 16.78, .22), _r(w, schnitt_s(w, v, 4.2), 23.34, -4.2), 'BiberNeu')
    for w, q in ((WN, -1), (WW_, 1), (WS_, 1)):
        k = w.L / 18.24
        X = lambda a, e: (a * k, e * k) if q > 0 else (w.L - e * k, w.L - a * k)
        if w is WN:
            for m in (2.0, 4.4, 6.8, 9.3, 11.7, 13.85):
                blechkasten(g, w, m - .88, m + .88, 17.42, 19.38, .02, PA)
            for m in (2.9, 5.25, 7.6, 9.9, 12.0):
                blechkasten(g, w, m - .92, m + .92, 20.42, 22.30, -1.62, PA)
        else:
            for a, e in ((2.60, 4.35), (13.0, 14.75)):
                blechkasten(g, w, *X(a, e), 17.42, 19.38, .02, PA)
            blechkasten(g, w, *X(5.57, 11.75), 17.10, 19.45, .02, PA, 2.0, 4, (1 / 3, 2 / 3))
            for m in (3.9, 7.1, 9.7, 13.2):
                a, e = X(m - .92, m + .92)
                blechkasten(g, w, a, e, 20.42, 22.30, -1.62, PA)


def osthaus(g):
    """Nord- und Südfront mit Fensterbändern in hellem Rahmen, steiles Ziegeldach"""
    for w, gruppen, lad, y0 in ((WN2, ((14.6, 4), (5.2, 4), (.9, 2)), ((1.2, 4.2), (5.4, 8.6), (9.8, 13.4), (14.8, 18.2), (19.4, 22.8)), .36), (WS2, ((1.0, 4), (9.6, 2)), ((1.0, 4.0), (5.2, 8.6), (9.8, 13.6)), .36)):
        ops = []
        for y, z in OG2:
            for a, n in gruppen:
                P = 2.05
                for i in range(n):
                    o = Op(a + P * (i + .5), 1.22, y, z)
                    g.raum = 3
                    g.fenster(w, o, .20, frame=None, mat=OH, cols=1, rows=1, bar=.05, rahmen=.07, glas='GlasHaus', holz=FH, sill=False, **KP)
                    g.raum = 0
                    ops.append(o)
                band(g, w, a + .12, a + P * n - .12, y - .02, z + .10, .13, HE, .04)
        lochwand(g, w, 0, w.L, 4.45, 16.30, ops, mat=OH, **KW)
        L = [laden(g, w, a, e, y0, mat=OH, y1=3.45, rahm=None) for a, e in lad]
        lochwand(g, w, 0, w.L, -.8, 4.47, L, mat=OH, **KW)
        sockel(g, w, 0, w.L, L, y=.95, aus=.03, rand=0)
        zugleiste(g, OH, w, 0, w.L, 0, [(0, 16.22), (.05, 16.24), (.06, 16.50), (.12, 16.56), (.12, 16.66), (0, 16.68)], True, **KG)
        zugleiste(g, ZI, w, 0, w.L, 0, [(.13, 16.58), (.22, 16.62), (.25, 16.72), (.22, 16.78), (0, 16.74)], True, **N0)
    s0 = 6.6                                                       # östlich davon Rücksprünge mit Terrassen
    dach(g, WN2, s0, WN2.L, PB, 'BiberNeu')
    for m in (8.3, 10.7, 13.1, 15.5, 17.9, 20.3, 22.6):
        blechkasten(g, WN2, m - .88, m + .88, 17.42, 19.38, .06, PB)
    for m in (15.9, 18.6, 21.0):
        blechkasten(g, WN2, m - .92, m + .92, 20.10, 22.20, -.62, PB)
    dach(g, WS2, 0, WS2.L - 3.9, PB, 'BiberNeu')
    for m in (1.7, 4.1, 6.5, 8.9):
        blechkasten(g, WS2, m - .88, m + .88, 17.42, 19.38, .06, PB)
    for m in (2.9, 5.3, 7.7):
        blechkasten(g, WS2, m - .92, m + .92, 20.10, 22.20, -.62, PB)
    # freistehende Giebelflächen gegen das flachere Dach des Eckhauses
    for w, s, q in ((WN2, WN2.L, 1), (WS2, 0, -1)):
        seitenwand(g, w, s, PB, CR, q, 16.4)
        g.poly(CR, [_r(w, s, y, -t) for t, y in ((2.5, 16.4), (2.5, 23.5), (4.4, 23.5), (4.4, 16.4))], n=(w.t[0][0] * q, 0, w.t[0][1] * q), **KW)


def gestuft(g):
    """Rücksprünge am Ostende, Flachdächer und niedriger Südostteil"""
    n = lambda s, t: innen(WN2, s, t)
    o = Wand([E_(PR_), E_(PO)])
    # Ostseite des Nordtrakts
    ops = []
    for y, z in OG2:
        for i in range(5):
            q = Op(1.6 + 2.45 * i, 1.22, y, z)
            g.raum = 3
            g.fenster(o, q, .20, frame=None, mat=OH, cols=1, rows=1, bar=.05, rahmen=.07, glas='GlasHaus', holz=FH, sill=False, **KP)
            g.raum = 0
            ops.append(q)
    lad = [laden(g, o, a, e, .40, mat=OH, y1=3.45, rahm=None) for a, e in ((1.0, 4.0), (5.2, 8.2), (9.4, 12.2))]
    lochwand(g, o, 0, o.L, -.8, 16.9, ops + lad, mat=OH, **KW)
    sockel(g, o, 0, o.L, lad, y=.95, aus=.03, rand=0)
    zugleiste(g, ZI, o, 0, o.L, 0, [(.05, 16.80), (.06, 16.92), (-.25, 16.94), (-.25, 16.45)], True, **N0)
    a, b = n(0, 0), n(s_ := 6.6, 0)
    deck(g, 'Dachbahn', [n(0, 0), n(s_, 0), E_((671.2, -26.1)), E_(PR_)], 16.45, age=.4, ash=0)
    g.rect(Wand([n(0, 0), n(s_, 0)]), 0, s_, 16.2, 16.92, 0, OH, **KW)
    # zweites Geschoss auf der Terrasse, darüber drittes bis zum Flachdach
    for t0, x0, y0, y1, reihe in ((1.6, 2.0, 16.4, 20.35, (16.6, 19.0)), (2.8, 4.4, 20.2, 23.45, (20.4, 22.5))):
        P = [E_((671.2, -26.1)), innen(o, .65, x0), None, n(s_ + .1, t0)]
        P[2] = treff(o, x0, WN2, t0)
        for i in range(3):
            v = Wand([P[i], P[i + 1]])
            m = max(1, int(v.L / 2.6))
            fo = []
            for k in range(m):
                q = Op(v.L * (k + .5) / m, 1.5, *reihe)
                g.raum = 3
                g.fenster(v, q, .16, frame=None, mat=CR, cols=2, rows=1, bar=.06, rahmen=.07, glas='GlasHaus', holz=FH, sill=False, **KP)
                g.raum = 0
                fo.append(q)
            lochwand(g, v, 0, v.L, y0, y1, fo, mat=CR, **KW)
        zugleiste(g, ZI, Wand(P), 0, Wand(P).L, 0, [(.05, y1 - .12), (.06, y1 + .02), (-.25, y1 + .04), (-.25, y1 - .3)], True, **N0)
        deck(g, 'Dachbahn', [P[0], P[1], P[2], P[3]], y1 - .22, age=.4, ash=0)
    # großes Flachdach
    r = [innen(WN2, s_, 2.45), innen(WN2, WN2.L, 2.45), innen(WN, 0, 4.15), treff(WN, 4.15, WW_, 4.15), treff(WW_, 4.15, WS_, 4.15), innen(WS_, WS_.L, 4.15), innen(WS2, 0, 2.45), innen(WS2, WS2.L - 3.9, 2.45),
         treff(WS2, 2.45, WO, 3.9), innen(WO, WO.L, 3.9), E_((671.2, -26.1))]
    deck(g, 'Dachbahn', r, 23.24, age=.4, ash=0)
    for P in (r[2:6], r[6:8], r[0:2]):
        g.sweep(ZI, P, [(.10, 23.20), (.11, 23.36), (-.14, 23.38), (-.14, 23.22)], caps=True, **N0)
    # Ostseite des Südtrakts: gestufte Terrassen
    for x, y0, y1, reihe in ((0, -.8, 16.6, ((9.6, 11.4), (13.2, 15.0))), (1.7, 16.4, 20.1, ((16.6, 18.8),)), (3.9, 19.8, 23.5, ((20.2, 22.3),))):
        a0 = innen(WO, 0, x) if x == 0 else treff(WS2, 2.45, WO, x)
        v = Wand([a0, innen(WO, WO.L, x)])
        fo = []
        for u, z in reihe:
            for k in range(5):
                q = Op(v.L * (k + .5) / 5, 1.6, u, z)
                g.raum = 3
                g.fenster(v, q, .16, frame=None, mat=OH, cols=2, rows=1, bar=.06, rahmen=.07, glas='GlasHaus', holz=FH, sill=False, **KP)
                g.raum = 0
                fo.append(q)
        lochwand(g, v, 0, v.L, y0, y1, fo, mat=OH if x == 0 else CR, **KW)
        zugleiste(g, ZI, v, 0, v.L, 0, [(.05, y1 - .12), (.06, y1 + .02), (-.25, y1 + .04), (-.25, y1 - .3)], True, **N0)
        if x < 3:
            z = {0: 1.7, 1.7: 3.9}[x]
            deck(g, 'Dachbahn', [a0, innen(WO, WO.L, x), innen(WO, WO.L, z), treff(WS2, 2.45, WO, z) if x else innen(WO, 0, z)], y1 - .2, age=.4, ash=0)
    seitenwand(g, WS2, WS2.L - 3.9, PB, CR, 1, 16.2)              # Abschluss des Ziegeldachs nach Osten
    s1 = WS2.L - 3.9
    e = Wand([innen(WS2, s1, 0), innen(WS2, WS2.L, 0)])
    g.rect(e, 0, e.L, 16.2, 16.62, 0, OH, **KW)
    zugleiste(g, ZI, e, 0, e.L, 0, [(.05, 16.50), (.06, 16.64), (-.25, 16.66), (-.25, 16.4)], True, **N0)
    h = Wand([innen(WS2, s1, 2.45), treff(WS2, 2.45, WO, 1.7)])
    g.rect(h, 0, h.L, 16.2, 20.1, 0, CR, **KW)
    deck(g, 'Dachbahn', [innen(WS2, s1, 0), innen(WS2, WS2.L, 0), innen(WO, 0, 1.7), treff(WS2, 2.45, WO, 1.7), innen(WS2, s1, 2.45)], 16.42, age=.4, ash=0)
    # Südseite des Nordtrakts über dem niedrigen Teil
    for P, y0, y1, reihen in (((E_(PQ), E_(PR_)), 8.6, 16.9, ((9.6, 11.4), (13.2, 15.0))), ((innen(WO, WO.L, 3.9), E_((671.2, -26.1))), 16.2, 23.5, ((16.7, 18.8), (20.3, 22.4)))):
        v = Wand(list(P))
        fo = []
        for u, z in reihen:
            for k in range(3):
                q = Op(v.L * (k + .5) / 3, 1.6, u, z)
                g.raum = 3
                g.fenster(v, q, .16, frame=None, mat=CR, cols=2, rows=1, bar=.06, rahmen=.07, glas='GlasHaus', holz=FH, sill=False, **KP)
                g.raum = 0
                fo.append(q)
        lochwand(g, v, 0, v.L, y0, y1, fo, mat=OH if y0 < 9 else CR, **KW)
        zugleiste(g, ZI, v, 0, v.L, 0, [(.05, y1 - .12), (.06, y1 + .02), (-.25, y1 + .04), (-.25, y1 - .3)], True, **N0)
    # niedriger Südostteil mit begehbarem Dach
    q = [E_(PE), E_(PT), E_(PR_)]
    for i in range(2):
        v = Wand([q[i], q[i + 1]])
        m = max(2, int(v.L / 2.9))
        fo = [laden(g, v, v.L * (k + .14) / m, v.L * (k + .86) / m, .40, mat=OH, y1=3.45, rahm=None) for k in range(m)]
        for k in range(m):
            z = Op(v.L * (k + .5) / m, 1.9, 5.20, 7.60)
            g.raum = 3
            g.fenster(v, z, .20, frame=None, mat=OH, cols=2, rows=1, bar=.06, rahmen=.07, glas='GlasHaus', holz=FH, sill=False, **KP)
            g.raum = 0
            band(g, v, z.a, z.b, 5.20, 7.60, .13, HE, .03)
            fo.append(z)
        lochwand(g, v, 0, v.L, -.8, 9.05, fo, mat=OH, **KW)
        sockel(g, v, 0, v.L, [p for p in fo if p.y0 < 1], y=.95, aus=.03, rand=0)
        zugleiste(g, ZI, v, 0, v.L, 0, [(.05, 8.95), (.06, 9.08), (-.3, 9.10), (-.3, 8.7)], True, **N0)
        g.rect(v, .1, v.L - .1, 9.08, 9.95, -.12, 'GlasBrust', **N0)
        g.box(v, .1, v.L - .1, 9.93, 9.98, -.15, -.09, FH, faces='ftb', **N0)
    deck(g, 'HolzLaerche', [E_(PE), E_(PT), E_(PR_), E_(PQ)], 8.80, age=.3, ash=0)
    kasten(g, [E_(PE), E_(PT), E_(PR_), E_(PQ)], -.4, 8.8)


def bau():
    g = Geo()
    eckfront(g, WN, -1, .34)
    eckfront(g, WW_, 1, .38)
    eckfront(g, WS_, 1, .38, True)
    zug = Wand([E_(PO), E_(PN), E_(PC), E_(PW), E_(PS), E_(PE)])
    zugleiste(g, HE, zug, 0, zug.L, 0, [(0, 4.34), (.07, 4.36), (.07, 4.52), (0, 4.58)], True, **KG)
    dach_eck(g)
    osthaus(g)
    gestuft(g)
    for w, s in ((WW_, .14), (WN, .16), (WS_, WS_.L - .16), (WN2, 14.0)):
        rohr(g, w, s, .5, 16.1, .09, .05)
    kasten(g, [E_(p) for p in (PO, PN, PC, PW, PS, PE, PQ, PR_)], -.4, 20.0)
    if not lmlib.FLACH:                                            # Fangstangen
        for x, z in ((641.5, -32.0), (638.5, -20.5), (650, -19.5), (653, -33), (662, -20)):
            a, b = E_((x, z))
            g.tube('EisenHell', [(a, 23.2, b), (a, 26.4, b)], .022, 4, **N0)
    return g


def strahler():
    return []
