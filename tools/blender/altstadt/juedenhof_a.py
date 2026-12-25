"""Dinglingerhaus am Jüdenhof: Barockhaus mit geschwungener Mitte, Balkon vor dem Zwerchhaus und Mansarddach.

Grundriss LoD2, Achsen und Höhen aus einer Frontalaufnahme, Nordseite aus einer Eckaufnahme, Dach nach dem Oberflächenmodell. Hofseite ohne Foto.
"""
from jhlib import *
from jhlib import _r
from johanneum import volutenkonsole

OX, OZ, OY = 614.0, -125.0, 0.0
INFO = {"file": "juedenhof_a.glb", "x": OX, "z": OZ, "y": OY, "yaw": 0.0, "teilhoehe": 34.0, "zelle": 26.0, "boden": .06,
        "notes": "Dinglingerhaus am Jüdenhof: Grundriss LoD2, Fassade aus Frontalaufnahme, Dach nach dem Oberflächenmodell, Hofseite sinngemäß."}
ANSICHTEN = {}
E_ = ortsnetz(OX, OZ)
F0, FN = Wand([E_(B), E_(C)]), Wand([E_(C), E_(N10)])
L = F0.L
KN = [(0, 0), (3.42, 0), (3.74, .04), (5.0, .36), (5.12, .50)]      # Grundriss der Front: gerade Seiten, nach vorn schwingende Zwischenachsen, Mittelteil
KN += [(L - s, d) for s, d in KN[::-1]]
V = [tuple(float(v) for v in F0.xz(s, d)) for s, d in KN]
T = [Wand([a, b]) for a, b in zip(V, V[1:])]
ZUG = Wand(V + [E_(N10)])
GE, HO = 'PutzCosel', 'FensterBraun'
HH = ((4.78, 7.05), (8.60, 10.87), (12.40, 13.60))
M = L / 2
GES = [(0, 14.48), (.05, 14.50), (.06, 14.62), (.10, 14.66), (.18, 14.80), (.32, 14.98), (.35, 15.05), (.43, 15.09), (.45, 15.23), (.50, 15.32), (0, 15.36)]
PU, PB = Profil((-.48, 15.34), (.25, 16.05), (1.55, 19.25)), Profil((.02, 15.40), (.25, 16.05), (1.55, 19.25))
PO = Profil((1.25, 19.62), (4.90, 22.95))


def gerade(g, w, s, b, y, aus=.20):
    """gerade Verdachung mit gekehltem Gesims, y = Oberkante"""
    g.sweep(WE, [(s - b, 0), (s + b, 0)], [(0, y - .20), (.04, y - .19), (.07, y - .11), (aus * .8, y - .07), (aus, y - .02), (aus, y), (0, y + .03)], w=w, caps=True, **KG)


def pfeiler(g, w, s, b=.62):
    """Pilaster mit Volutenkapitell, Gehänge und gerolltem Kämpferstück; darüber kröpft sich das Hauptgesims vor"""
    P = lambda v, z=0.0: [(s - b / 2 - z, 0), (s - b / 2 - z, v), (s + b / 2 + z, v), (s + b / 2 + z, 0)]
    g.sweep(WE, P(.09, .06), [(0, 3.95), (0, 4.62), (.03, 4.64), (.04, 4.74), (-.04, 4.80)], w=w, caps=False, **KP)
    g.sweep(WE, P(.055), [(.05, 4.79), (.05, 4.90), (.03, 4.94), (.035, 5.0), (0, 5.05), (0, 13.92)], w=w, caps=False, **KP)
    zier(g, w, 'ta_feston_t', s, 12.96, 13.88, .055, b * 1.6, WE)
    zier(g, w, 'jo_gehaenge', s, 12.05, 13.0, .055, b * .8, WE)
    vor, g.grp = g.grp, 'nah'
    for q in (-1, 1):
        g.scheibe(w, s + q * (b / 2 + .02), 13.74, [(.11, .02), (.11, .12), (.075, .14), (.045, .11), (0, .15)], 12, WE, **KP)
    g.grp = vor
    g.sweep(WE, P(.055), [(.02, 13.88), (.09, 13.94), (.10, 14.04), (.0, 14.08), (0, 14.50)], w=w, caps=False, **KP)
    volutenkonsole(g, w, s, 14.10, 14.50, b * .72, .17, .05, WE, KP)
    g.sweep(WE, P(.13, .02), GES, w=w, caps=False, **KG)


def feld(g, w, s, yg, yf):
    """Zone zwischen zwei Fenstern der Seitenachsen: Rankenfeld, Gesims yg, Brüstungsfeld mit Konsolen, Sohlbank yf"""
    zier(g, w, 'ta_ranke', s, yg - .88, yg - .20, .0, 1.40, WE)
    gerade(g, w, s, .86, yg)
    flaeche(g, w, s - .70, s + .70, yg + .02, yf - .10, 0, .035, KP, 'flr', WE)
    flaeche(g, w, s - .46, s + .46, yg + .10, yf - .17, .035, .06, KP, 'flrtb', WE)
    for q in (-1, 1):
        volutenkonsole(g, w, s + q * .60, yg + .04, yf - .10, .14, .12, .03, WE, KP)
    gerade(g, w, s, .80, yf, .15)


def gitterfeld(g, w, a, e, y0, y1, d, n, dick=.05, mat=WE):
    """Brüstung mit länglichen Durchbrüchen"""
    ops = [Op(a + (e - a) * (i + .5) / n, min(.24, (e - a) / n * .62), y0 + .12, y1 - .10, 'oval') for i in range(n)]
    lochwand(g, w, a, e, y0, y1, ops, d=d, mat=mat, **KP)
    for o in ops:
        g.fenster(w, o, dick, d=d, frame=None, mat=mat, glas=None, sill=False, **KP)


def front(g):
    seiten = ((T[0], 1.86), (T[8], T[8].L - 1.86))
    ops = {i: [] for i in range(9)}
    for i, (w, s) in zip((0, 8), seiten):
        for u, o in HH:
            ops[i].append(fenster(g, w, s, 1.20, u, o, 0, 'glatt', HO, 3, WE, .15, spal=4, reihen=(3, 2) if o - u > 2 else (2, 1), quer=.57, tief=.18))
        feld(g, w, s, 8.05, 8.60)
        feld(g, w, s, 11.85, 12.40)
        gesimszug(g, w, zug([], 'kiel', s, .92, 13.86, .34), .10, .30, 0, WE)
        flaeche(g, w, 0, w.L, 3.97, 4.66, 0, .03, KP, 'flrt', WE)
        festons(g, w, s - .62, s + .62, 4.52, .30, .03, WE, 1.24)
        zugleiste(g, WE, w, 0, w.L, 0, [(.03, 4.62), (.06, 4.64), (.09, 4.70), (.09, 4.76), (0, 4.79)], True, **KP)
        for x in (.50, 2.98) if i == 0 else (w.L - 2.98, w.L - .50):
            pfeiler(g, w, x)
    for i in (2, 6):
        w, s = T[i], T[i].L / 2
        for u, o in HH:
            ops[i].append(fenster(g, w, s, 1.02, u, o, 0, 'ohne', HO, 3, GE, spal=4, reihen=(3, 2) if o - u > 2 else (2, 1), quer=.57, tief=.16))
        for u, o in ((7.35, 8.36), (11.15, 12.20)):
            spiegel(g, w, s, 1.06, u, o, 0, WE, .10)
    w = T[4]
    s = w.L / 2
    for (u, o), b in zip(((4.80, 7.22), (8.70, 10.95), (12.52, 13.84)), (.24, 0, .20)):
        ops[4].append(fenster(g, w, s, 1.20, u, o, 0, 'glatt', HO, 3, WE, .13, b, spal=4, reihen=(3, 2) if o - u > 2 else (2, 1), quer=.57, tief=.18))
    verdachung(g, w, s, 1.20, 7.24, 'seg', 'ta_kart_muschel', 1.30, 1.06, .26, 0, WE)
    gerade(g, w, s, .82, 8.70, .15)
    verdachung(g, w, s, 1.20, 10.97, 'giebel', 'ta_kart', 1.22, 1.06, .26, 0, WE)
    zier(g, w, 'ta_maske_a', s, 11.62, 12.02, .16, .34, WE)
    gerade(g, w, s, .82, 12.52, .15)
    gesimszug(g, w, zug([], 'seg', s, .78, 13.86, .20), .10, .30, 0, WE)
    zier(g, w, 'ta_kart', s, 14.02, 14.80, .06, 1.1, WE)
    flaeche(g, w, 0, w.L, 3.97, 4.20, 0, .03, KP, 'flrt', WE)
    gitterfeld(g, w, .82, w.L - .82, 4.16, 4.70, .06, 5)
    g.rect(w, .80, w.L - .80, 4.10, 4.72, .012, WE, **KW)
    zugleiste(g, WE, w, 0, w.L, 0, [(.06, 4.68), (.09, 4.70), (.11, 4.74), (.11, 4.80), (0, 4.82)], True, **KP)
    for x in (.45, w.L - .45):
        pfeiler(g, w, x)
    for i, w in enumerate(T):
        lochwand(g, w, 0, w.L, 3.9, 14.6, ops[i], mat=GE, **KW)
    # Erdgeschoss aus Sandstein
    ST = 'SteinHell'
    eg = {0: [bogenfeld(g, T[0], 1.93, 1.67, .16, 2.55, .33, 0, ST, HO, ym=2.22)], 8: [bogenfeld(g, T[8], T[8].L - 1.93, 1.67, .16, 2.55, .33, 0, ST, HO, ym=2.22)],
          4: [bogenfeld(g, T[4], s, 1.84, .16, 2.66, .36, 0, ST, HO, True, ym=2.30)]}
    for i in (2, 6):
        w = T[i]
        o = Op(w.L / 2, 1.08, .48, 2.64)
        g.raum = 4
        g.fenster(w, o, .28, frame=None, mat=ST, cols=1, rows=2, bar=.05, rahmen=.06, glas='GlasHaus', holz=HO, sill=False, **KP)
        g.raum = 0
        eg[i] = [o]
    for i, w in enumerate(T):
        lochwand(g, w, 0, w.L, -.8, 3.95, eg.get(i, []), mat=ST, **KW)
        for o in eg.get(i, []):
            if o.kind != 'rect':
                x, y = o.c, o.y1 + o.rise
                P = [(-.10, y - .02), (.10, y - .02), (.16, y + .42), (-.16, y + .42)]
                g.poly(ST, [_r(w, x + a, b, .07) for a, b in P], n=vorn_(w, x), **KP)
                for a, b, q in ((P[0], P[3], -1), (P[2], P[1], 1)):
                    g.poly(ST, [_r(w, x + a[0], a[1], 0), _r(w, x + a[0], a[1], .07), _r(w, x + b[0], b[1], .07), _r(w, x + b[0], b[1], 0)], n=(w.t[0][0] * q, 0, w.t[0][1] * q), **KP)
        sockel(g, w, 0, w.L, eg.get(i, []), y=.46, aus=.05, rand=0)


def nordseite(g):
    w, X = FN, (2.20, 4.55, 6.90, 9.0)
    ops = [fenster(g, w, s, 1.08, u, o, 0, 'glatt', HO, 3, WE, .16, spal=4, reihen=(3, 2) if o - u > 2 else (2, 1), quer=.57, tief=.17) for s in X for u, o in HH]
    lochwand(g, w, 0, w.L, 3.9, 14.6, ops, mat=GE, **KW)
    for a, e in ((0, .82), (w.L - .34, w.L)):
        flaeche(g, w, a, e, 3.97, 14.52, 0, .05, KP, 'flr', WE)
    eg = [bogenfeld(g, w, 2.10, 1.24, .08, 2.60, .28, 0, 'SteinHell', HO, ym=2.20), bogenfeld(g, w, 8.95, 1.06, .02, 2.60, .26, 0, 'SteinHell', HO, ym=2.20)]
    for s in (4.45, 6.75):
        o = Op(s, .88, .62, 2.62)
        g.raum = 4
        g.fenster(w, o, .26, frame=None, mat='SteinHell', cols=1, rows=2, bar=.05, rahmen=.06, glas='GlasHaus', holz=HO, sill=False, **KP)
        g.raum = 0
        eg.append(o)
    lochwand(g, w, 0, w.L, -.9, 3.95, eg, mat='SteinHell', **KW)
    sockel(g, w, 0, w.L, eg, y=.42, aus=.05, rand=0)
    rohr(g, w, w.L - .10, .3, 14.6, .09, .05)


def balkon_(g):
    """Balustrade auf dem Hauptgesims, vor dem Zwerchhaus nach vorn geschwungen"""
    P = [(3.16, -.10), (3.16, .40), (3.76, .40), (5.02, .72), (5.26, .92)]
    P += [(L - s, d) for s, d in P[::-1]]
    Q = [tuple(float(v) for v in F0.xz(s, d)) for s, d in P]
    W = Wand(Q)
    yu, yo = 15.34, 16.02
    for i, (a, b) in enumerate(zip(Q, Q[1:])):
        w = Wand([a, b])
        n = {3: 3, 2: 3, 4: 5, 6: 3}.get(i, 0)
        n = 3 if i in (2, 6) else 5 if i == 4 else 0
        r = {2: .20, 6: .20, 4: .55}.get(i, 0)
        if n and not lmlib.FLACH:
            for x, y in ((0, r), (w.L - r, w.L)):
                flaeche(g, w, x, y, yu, yo, 0, 0, KP, 'f', WE)
            gitterfeld(g, w, r, w.L - r, yu, yo, 0, n, .15)
            v = Wand([w.xz(w.L, -.15), w.xz(0, -.15)])
            lochwand(g, v, 0, v.L, yu, yo, [Op(v.L - (r + (w.L - 2 * r) * (k + .5) / n), min(.24, (w.L - 2 * r) / n * .62), yu + .12, yo - .10, 'oval') for k in range(n)], mat=WE, **KP)
        else:
            g.rect(w, 0, w.L, yu, yo, 0, WE, **KP)
            v = Wand([w.xz(w.L, -.15), w.xz(0, -.15)])
            g.rect(v, 0, v.L, yu, yo, 0, WE, **KP)
    zugleiste(g, WE, W, 0, W.L, 0, [(-.19, yo), (.03, yo), (.055, yo + .03), (.055, yo + .09), (.03, yo + .12), (-.19, yo + .12), (-.19, yo)], True, **KP)
    zugleiste(g, WE, W, 0, W.L, 0, [(.05, yu - .02), (.05, yu + .07), (0, yu + .10)], True, **KP)
    poly(g, 'Zink', [(x, 15.40, z) for x, z in Q], age=.3, ash=0)
    for s in (3.46, L - 3.46):                                     # Pfosten mit Vase
        g.box(F0, s - .30, s + .30, yu, yo + .14, .16, .44, WE, faces='flrtb', **KP)
        zier(g, F0, 'ta_vase', s, yo + .13, yo + .82, .30, .5, WE)
    if not lmlib.FLACH:                                            # niedriges Gitter auf dem Mittelteil
        for a, b in zip(Q[3:6], Q[4:7]):
            w = Wand([a, b])
            for y in (yo + .16, yo + .36):
                g.tube('Eisen', [_r(w, 0, y, -.07), _r(w, w.L, y, -.07)], .012, 4, **N0)
            n = max(1, round(w.L / .22))
            for k in range(n):
                x0, x1 = w.L * k / n, w.L * (k + 1) / n
                g.tube('Eisen', [_r(w, x0, yo + .16, -.07), _r(w, x1, yo + .36, -.07)], .008, 3, **N0)
                g.tube('Eisen', [_r(w, x1, yo + .16, -.07), _r(w, x0, yo + .36, -.07)], .008, 3, **N0)


def zwerchhaus(g):
    d, a, e = .06, M - 1.72, M + 1.72
    o = Op(M, 1.15, 15.52, 17.30, 'seg', .20)
    S = np.linspace(a, e, 7 if lmlib.GROB else 17)
    H = 18.02 + .74 * (1 - ((S - M) / 1.72) ** 2)
    g.raum = 3
    g.fenster(F0, o, .16, d=d, frame=[(.17, 0), (.17, .05), (.02, .05), (0, .03)], mat=WE, cols=2, rows=4, bar=.035, rahmen=.055, glas='GlasHaus', holz=HO, sill=False, **KP)
    g.raum = 0
    ku._stirn(g, F0, M, d, o, (S, H), 15.30, KP, GE)
    ku._haube(g, F0, M, d, S, H, 2.7, .22, 'Zink', WE)
    gesimszug(g, F0, zug([], 'kiel', M, .80, 17.62, .30), .13, .30, d, WE)
    zier(g, F0, 'ta_kart_muschel', M, 17.80, 18.60, d, 1.5, WE)
    for q in (-1, 1):
        s = M + q * 1.24
        flaeche(g, F0, s - .23, s + .23, 15.36, 17.72, d, d + .05, KP, 'flr', WE)
        zier(g, F0, 'ta_feston_t', s, 17.28, 17.62, d + .05, .46, WE)
        zier(g, F0, 'jo_gehaenge', s, 16.72, 17.26, d + .05, .30, WE)
        g.sweep(WE, [(s - .27, d), (s - .27, d + .07), (s + .27, d + .07), (s + .27, d)], [(0, 17.64), (.04, 17.68), (.04, 17.74), (-.06, 17.76)], w=F0, caps=False, **KG)
        u, v = (a, M - .86) if q < 0 else (M + .86, e)
        g.sweep(WE, [(u, d), (v, d)], [(0, 17.76), (.05, 17.78), (.07, 17.88), (.18, 17.94), (.22, 18.02), (.22, 18.08), (0, 18.12)], w=F0, caps=True, **KG)
        x = a if q < 0 else e
        g.poly(GE, [_r(F0, x, y, z) for y, z in ((15.30, d), (18.10, d), (18.10, d - 2.6), (15.30, d - 2.6))], n=(F0.t[0][0] * q, 0, F0.t[0][1] * q), **KW)


def dach_(g):
    s1, s2 = 3.16, L - 3.16
    # die Fluchten der Nachbarhäuser stehen nicht genau parallel: das Dach läuft keilförmig bis an die Brandwand
    dach(g, F0, 0, s1, PU, 'Biber', links=lambda t: -.05 * max(t, 0))
    dach(g, F0, s1, s2, PB, 'Biber')
    dach(g, F0, s2, L, PU, 'Biber', rechts=lambda t: schnitt_s(F0, FN, t))
    dach(g, FN, 0, FN.L, PU, 'Biber', links=lambda t: schnitt_s(FN, F0, t))
    for (t, y), (u, v) in zip(PU.P, PU.P[1:]):
        p, q = treff(F0, t, FN, t), treff(F0, u, FN, u)
        first(g, (p[0], y + .02, p[1]), (q[0], v + .02, q[1]))
    for x, q in ((s1, -1), (s2, 1)):                               # Stufe zwischen Traufdach und Balkon
        g.poly('Zink', [_r(F0, x, y, -t) for t, y in ((-.48, 15.30), (-.48, 15.34), (.25, 16.05), (.02, 15.40), (.02, 15.30))], n=(-F0.t[0][0] * q, 0, -F0.t[0][1] * q), **N0)
    for a, e in ((0, s1), (s2, ZUG.L)):
        zugleiste(g, 'Zink', ZUG if a else F0, a if not a else ZUG.L - FN.L - (L - s2), e, 0, [(.47, 15.31), (.55, 15.30), (.61, 15.36), (.62, 15.44), (.59, 15.44), (.54, 15.36), (.46, 15.38)], True, **N0)
    k = Wand([innen(F0, 0, 1.55), treff(F0, 1.55, FN, 1.55), innen(FN, FN.L, 1.55)])
    zugleiste(g, WE, k, 0, k.L, 0, [(-.10, 19.10), (.03, 19.12), (.04, 19.30), (.12, 19.38), (.24, 19.44), (.26, 19.56), (-.30, 19.62)], True, **KG)
    zugleiste(g, 'Zink', k, 0, k.L, 0, [(.24, 19.54), (.32, 19.54), (.37, 19.60), (.38, 19.67), (.35, 19.67), (.30, 19.60), (.22, 19.62)], True, **N0)
    dach(g, F0, 0, L, PO, 'Biber', links=lambda t: -.05 * t, rechts=lambda t: schnitt_s(F0, FN, t))
    dach(g, FN, 0, FN.L, PO, 'Biber', links=lambda t: schnitt_s(FN, F0, t))
    p, q = treff(F0, 1.25, FN, 1.25), treff(F0, 4.9, FN, 4.9)
    first(g, (p[0], 19.66, p[1]), (q[0], 22.98, q[1]))
    # Rückseite: Flachdach hinter dem Ostfirst, Rückfläche des Nordflügels
    P = [innen(F0, -.3, 4.9), innen(F0, L - 4.9, 4.9), innen(F0, L - 4.9, 8.75), innen(F0, -.5, 8.75)]
    deck(g, 'Dachbahn', P, 21.95, age=.4, ash=0)
    g.rect(Wand([P[1], P[0]]), 0, math.dist(P[0], P[1]), 21.9, 22.95, 0, 'Zink', **N0)
    dach(g, FN, 4.9, FN.L, Profil((4.9, 22.95), (10.6, 16.1)), 'Biber')
    hofwand(g, [P[3], innen(F0, 7.6, 8.75)], 12.8, 21.95, ((13.6, 15.2), (16.6, 18.2), (19.4, 21.0)), GE, 2.5, 1.0)
    for i, s in enumerate((M - 5.27, M - 2.67, M + 2.67, M + 5.27)):
        d = -.12 if i in (0, 3) else -.10
        bogengaube(g, F0, s, d, 16.08, .92, 1.38, 1.6, .20, .15, WE, HO, 'Zink', False, .30)
        x, z = F0.xz(s, d + .02)
        g.lathe(WE, (float(x), float(z)), [(.0, 17.80), (.07, 17.82), (.05, 17.92), (.10, 18.0), (.115, 18.09), (.09, 18.20), (.04, 18.28), (0, 18.30)], 8, **KP)
    for s in (2.6, 5.4, 8.0):                                      # Gauben der Nordseite
        bogengaube(g, FN, s, -.12, 16.08, .92, 1.38, 1.6, .20, .15, WE, HO, 'Zink', False, .30)
    for s in (M - 1.68, M, M + 1.68):
        ku.ochsenauge(g, F0, s, 1.55, 19.82, HO)
    for s, t, y in ((M - 1.85, 4.9, 24.9), (M + 2.1, 4.9, 24.9), (.95, 4.9, 24.5)):
        kamin(g, F0, s, t, 21.9, y, .52, .42, WE)


def bau():
    g = Geo()
    front(g)
    nordseite(g)
    zugleiste(g, WE, ZUG, 0, ZUG.L, 0, GES, True, **KG)
    zugleiste(g, 'SteinHell', ZUG, 0, ZUG.L, 0, [(0, 3.60), (.05, 3.62), (.06, 3.72), (.15, 3.80), (.18, 3.90), (.22, 3.94), (.22, 3.99), (0, 4.03)], True, **KG)
    balkon_(g)
    zwerchhaus(g)
    dach_(g)
    kasten(g, V + [E_(N10), innen(FN, FN.L, 9.0), innen(F0, 0, 9.0)], -.4, 15.4)
    kasten(g, [innen(F0, 0, 1.0), treff(F0, 1.0, FN, 1.0), innen(FN, FN.L, 1.0), innen(FN, FN.L, 8.0), innen(F0, 0, 8.7)], 15.4, 21.0)
    ganz_umfaerben(g, WE, 'PutzGewand')
    return g


def strahler():
    return []
