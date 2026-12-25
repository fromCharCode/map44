"""Landhaus (Stadtmuseum), Teil 2: Gartenseite mit den gelben Flügeln, Eckpavillons und dem gerundeten Mitteltrakt."""
from landhauslib import *
from landhauslib import _r
import landhaus as LH
from landhaus import fluegelzier, nutung, portaltuer, schrift, volutenkonsole, first, wandlaterne

INFO = {"file": "landhaus_garten.glb", "x": OX, "z": OZ, "y": OY, "yaw": 0.0, "teilhoehe": 36.0, "zelle": 24.0, "boden": .3,
        "notes": "Landhaus, Gartenseite: Mitteltrakt mit Portal, Rundungen, Attika und Mansarddach; Maße aus fünf gemeinsam gelösten Fotos."}
AP, AF, AR, AM = 15.78, 14.95, 11.87, 8.87                         # Pavillonflanke, Abschrägung, Rücksprung, Ansatz der Rundung
BP, BE, BR0, BF = 5.38, 6.15, 7.05, 10.62                          # zugehörige Tiefen zum Garten, BF = Front des Mitteltrakts
RR = 3.0
LI, MV = .08, .10                                                  # Vorsprung der Lisenen, der drei mittleren Achsen
AX = (0.0, 3.61, 6.69)
FB, CB = 1.10, .88                                                 # halbe Breite der Putzfelder und des hellen Fenstergrunds
W1, W2 = (9.74, 13.13), (14.38, 17.19)
WE, WM = (1.54, 3.85), (4.99, 7.86)
YA, YB = 19.50, 22.35                                              # Attikaoberkante, Dachknick
FF = Wand([E_(-AM, BF), E_(AM, BF)])
ANSICHTEN = {
    'foto45': ((857.0, 1.9, 92.0), (884, 9.0, 66), 62, (215, 42)), 'garten': ((872.5, 2.0, 88.5), (884.5, 10.5, 66), 74, (200, 45)), 'rundung': ((868.5, 1.9, 74.5), (877.5, 14, 66.5), 72, (230, 45)),
    'portal': ((877.5, 1.9, 79.5), (883.4, 5.0, 68), 66, (215, 45)), 'attika': ((874, 21, 86), (883, 20.8, 67.5), 46, (215, 45)), 'gluft': ((850, 48, 104), (889, 14, 60), 48, (215, 48)),
    'gluft2': ((925, 46, 104), (889, 14, 60), 48, (170, 48)), 'pavillon': ((863, 2, 64), (870.5, 12, 55), 74, (250, 45)), 'gitter': ((877.5, 13.5, 75), (879.8, 14.9, 69.2), 50, (215, 40)),
}


def wand(P, q, glatt=False):
    """Wand aus Haus-Koordinaten der Westseite; q = 1 spiegelt sie auf die Ostseite und dreht die Laufrichtung um"""
    P = P if q < 0 else [(-a, b) for a, b in P[::-1]]
    return Wand([E_(*p) for p in P], glatt, .42)


def bogen(q=-1, r=RR, n=15):
    return [(q * (AM + r * math.cos(t)), BR0 + r * math.sin(t)) for t in np.linspace(0, math.pi / 2, n)]


# ---------------------------------------------------------------- gelbe Flügel
def gartenfluegel(g, q):
    w = wand([(AW if q < 0 else -AO, 0), (-AP, 0)], q)
    X = [w.L - (x - AP) if q < 0 else x - AP for x in GX]
    eg, me, o1, o2 = [], [], [], []
    for i, s in enumerate(X):
        o = fen_l(g, w, s, EG, 0, 'seg', BR, .20, raum=0)
        gitter_(g, w, o, -.04, .16)
        eg.append(o)
        me.append(fen_l(g, w, s, ME, 0, 'seg', BR, .20, raum=0))
        o1.append(fen_l(g, w, s, OG1, 0, raum=5))
        o2.append(fen_l(g, w, s, OG2, 0, raum=0))
        fluegelzier(g, w, s, i == 2)
    lochwand(g, w, 0, w.L, FUSS, 8.60, eg + me, d=0, mat=CR, **KW)
    lochwand(g, w, 0, w.L, 8.90, 18.10, o1 + o2, d=0, mat=GE, **KW)
    nutung(g, w, X, 0, w.L, (0, 0))
    for i in (1, 2, 3):
        gaube_l(g, w, X[i], -.62, knauf=i == 2)
    for a in (17.0, 23.1):
        rundgaube(g, w, w.L - (a - AP) if q < 0 else a - AP, -2.95, 24.30)


# ---------------------------------------------------------------- Eckpavillons
def pavillon(g, q):
    F, S, V, R = (wand(P, q) for P in ([(-AP, 0), (-AP, BP)], [(-AP, BP), (-AF, BE)], [(-AF, BE), (-AR, BE)], [(-AR, BE), (-AR, BR0)]))
    for w, s in ((F, 2.86 if q < 0 else F.L - 2.86), (V, 1.54)):
        eg = fen_l(g, w, s, EG, 0, 'seg', 1.25, .20, raum=0)
        gitter_(g, w, eg, -.04, .16)
        me = fen_l(g, w, s, ME, 0, 'seg', 1.25, .20, raum=0)
        o1, o2 = fen_l(g, w, s, OG1, 0, br=1.25, raum=5), fen_l(g, w, s, OG2, 0, br=1.25, raum=5)
        lochwand(g, w, 0, w.L, FUSS, 8.60, [eg, me], d=0, mat=CR, **KW)
        lochwand(g, w, 0, w.L, 8.90, 18.10, [o1, o2], d=0, mat=GE, **KW)
        nutung(g, w, [s], 0, w.L, (0, 0))
        fluegelzier(g, w, s, True)
    g.rect(S, 0, S.L, FUSS, 18.10, 0, CR, **KW)
    nutung(g, S, [], 0, S.L, (0, 0))
    g.rect(R, 0, R.L, FUSS, 8.60, 0, CR, **KW)
    g.rect(R, 0, R.L, 8.60, 18.10, 0, GE, **KW)
    # helle Ecklisenen neben der Abschrägung
    for w, e in ((F, F.L if q < 0 else 0), (V, 0 if q < 0 else V.L)):
        a, b = sorted((e, e + (.20 if e == 0 else -.20)))
        flaeche(g, w, a, b, 8.98, 18.10, 0, .035, KW, 'flr', CR)
    # Fallrohre in den Winkeln: Flügel gegen Pavillon, Pavillon gegen Rundung
    for w, s in ((F, .16 if q < 0 else F.L - .16), (R, R.L - .30 if q < 0 else .30)):
        x = [_r(w, s, 18.85, .58), _r(w, s, 18.05, .50), _r(w, s, 17.4, .16), _r(w, s, 9.2, .16), _r(w, s, 8.72, .36), _r(w, s, 8.2, .16), _r(w, s, .4, .16)]
        g.tube('RohrBraun', x, .062, 7, **N0)


# ---------------------------------------------------------------- Mitteltrakt
def rankengitter(g, w, s, br, y0, h, d):
    """vergoldetes Brüstungsgitter: Leier in der Mitte, daneben gegenläufige C-Schwünge mit eingerollten Enden"""
    vor, g.grp = g.grp, 'nah'
    b = br / 2 + .03
    p = lambda x, y: _r(w, s + x, y0 + y, d)
    t = lambda P, r=.012, n=5: g.tube('Gold', [p(*c) for c in P], r, n, **N0)
    for y, r in ((.02, .016), (h, .018)):
        t([(-b, y), (b, y)], r)
    for q in (-1, 1):
        t([(q * b, 0), (q * b, h)], .015)
    A = np.linspace(0, 2 * math.pi, 15)
    t([(.085 * math.sin(a) * (1 + .25 * math.cos(a)), h * .60 - .17 * math.cos(a)) for a in A], .012)      # Leier
    t([(.05 * math.cos(a), .10 + .05 * math.sin(a)) for a in A[::2]], .010, 4)
    t([(0, .15), (0, h * .38)], .011)
    def rolle(cx, cy, r, a0, dr, weit=7.6, n=17):
        W = np.linspace(0, weit, n)
        return [(cx + r * (1 - .112 * a) * math.cos(a0 + dr * a), cy + r * (1 - .112 * a) * math.sin(a0 + dr * a)) for a in W]
    f = b / .70
    for q in (-1, 1):
        for cx, cy, r, a0, dr in ((.235, h * .74, .125, math.pi, -1), (.245, h * .30, .135, math.pi * .9, 1), (.505, h * .66, .125, .2, 1), (.50, h * .25, .12, -.1, -1), (.61, h * .88, .055, math.pi, 1), (.60, .10, .05, math.pi * .5, 1)):
            t([(q * x * f, y) for x, y in rolle(cx, cy, r, a0, dr)], .012)
        t([(q * .12 * f, h * .50), (q * .24 * f, h * .52), (q * .37 * f, h * .47), (q * .50 * f, h * .47), (q * .64 * f, h * .55)], .011)
        for x, y, u, v in ((.36, .50, .5, .8), (.13, .86, -.3, 1), (.38, .12, .7, -.6)):      # Blätter
            c = p(q * x * f, h * y)
            dr = np.array([w.t[0][0] * q * u, v, w.t[0][1] * q * u])
            g.leaf(c, (w.n[0][0], 0, w.n[0][1]), dr / np.linalg.norm(dr), .11, .05, .03, 'Gold', nu=2, nv=3, **N0)
    c = p(0, h * .92)
    for v, l in ((-1, .20), (1, .07)):
        g.leaf(c, (w.n[0][0], 0, w.n[0][1]), (0, v, 0), l, .07, .03, 'Gold', nu=2, nv=3, **N0)
    g.grp = vor


def achse(g, w, s, d, mitte=False, br=1.35, portal=False, fb=FB):
    """eine Fensterachse des Mitteltrakts: gelbe Randstreifen, heller Grund mit Bogenfenstern, darunter Halbgeschoss und Erdgeschoss"""
    a, b, u, v = s - fb, s + fb, s - CB, s + CB
    e = d + .03
    o1 = bogenfen(g, w, s, br, *W1, e, fas=.17, reihen=4)
    o2 = bogenfen(g, w, s, br, *W2, e, fas=.17, reihen=3)
    lochwand(g, w, u, v, 9.60, 17.52, [o1, o2], d=e, mat=CR, **KW)
    for x0, x1 in ((a, u), (v, b)):
        g.rect(w, x0, x1, 9.60, 17.52, d, GE, **KW)
    wangen(g, w, u, v, 9.60, 17.52, d, e, CR, faces='lr', **KW)
    g.rect(w, a, b, 8.90, 9.60, e, CR, **KW)                       # Brüstung mit gelbem Spiegel
    flaeche(g, w, s - .74, s + .74, 9.08, 9.42, e, e + .008, KW, 'f', GE)
    ku_rahmen(g, w, s - .78, s + .78, 9.04, 9.46, e, .05, .02)
    verdachung(g, w, s, 2.20, 13.84, 14.08, .20, e)                # Sohlbank des Bogenfensters im zweiten Stock
    keil(g, w, s, 13.10, 13.86, .33, .22, e, .10)
    flaeche(g, w, s - .74, s + .74, 13.60, 13.68, e, e + .03, KP, 'flrtb', CR)
    keil(g, w, s, 17.16, 17.52, .28, .21, e, .09)
    for q in (-1, 1):                                              # Kämpferohren am Bogenansatz
        for yk in (W1[1] - br / 2, W2[1] - br / 2):
            flaeche(g, w, *sorted((s + q * (br / 2 + .17), s + q * (br / 2 + .20))), yk - .20, yk - .02, e, e + .055, KP, 'flrtb', CR)
    rankengitter(g, w, s, br, W2[0] + .02, .92, e + .05)
    if mitte:
        for o in (o1, o2):
            x, z = w.xz(s, e + .02)
            g.fig('lh_bogen', x, o.top - br / 2, z, w.yaw(s), 1.0, CR)
    if portal:
        return
    eg = fen_l(g, w, s, WE, e, 'seg', 1.42, .20, fas=.14, raum=0)
    gitter_(g, w, eg, e - .03, .16)
    me = fen_l(g, w, s, WM, e, 'seg', br, .20, fas=.15, raum=0, reihen=(3, 2))
    lochwand(g, w, u, v, 1.30, 8.60, [eg, me], d=e, mat=CR, **KW)
    for x0, x1 in ((a, u), (v, b)):
        g.rect(w, x0, x1, 1.30, 8.60, d, GE, **KW)
    wangen(g, w, u, v, 1.30, 8.60, d, e, CR, faces='lr', **KW)
    keil(g, w, s, 7.86, 8.32, .30, .22, e, .09)
    for q in (-1, 1):                                              # Keilsteine des scheitrechten Sturzes
        P = [(s + q * .20, 8.02), (s + q * .27, 8.44), (s + q * .60, 8.44), (s + q * .50, 7.98)]
        g.sweep(CR, P if q < 0 else P[::-1], [(0, e), (0, e + .03), (-.02, e + .035)], w=w, plane='v', closed=True, smooth=False, **KP)
        g.poly(CR, [_r(w, x, y, e + .03) for x, y in P], n=(w.n[0][0], 0, w.n[0][1]), **KP)
    flaeche(g, w, s - .80, s + .80, 4.72, 4.88, e, e + .07, KG, 'flrtb', CR)
    keil(g, w, s, 3.84, 4.14, .28, .22, e, .07)


def lisene(g, w, a, b, d, ecke=(0, 0), wa=(1, 1)):
    """glatte Lisene über beide Obergeschosse, darunter Putzquader; wa = Seitenflächen links und rechts zu den Feldern"""
    if b - a < .02:
        return
    d1 = d + LI
    g.rect(w, a, b, 8.90, 18.12, d1, CR, **KW)
    f = ('l' if wa[0] else '') + ('r' if wa[1] else '')
    if f:
        wangen(g, w, a, b, 8.90, 17.52, d - .02, d1, CR, faces=f, **KW)
    flaeche(g, w, a, b, 8.98, 9.62, d1, d1 + .03, KW, 'flrt', CR)  # Fuß der Lisene
    quader(g, w, a, b, 1.30, 8.60, 15, d - .02, LI + .02, (0, 0))


def mittelfront(g):
    w = FF
    A = [q * a + AM for a in AX for q in ((-1, 1) if a else (1,))]
    E = sorted(e for s in A for e in (s - FB, s + FB) if abs(s - AM) > 1) + [AM - 1.50, AM + 1.50]
    E = [0] + sorted(E) + [w.L]
    for a, b in zip(E[::2], E[1::2]):
        m = abs((a + b) / 2 - AM) < 2.6
        lisene(g, w, a, b, MV if m else 0, wa=(a > .01, b < w.L - .01))
        if m:                                                      # Kante des vortretenden Mittelfelds
            wangen(g, w, a, b, FUSS, 18.12, -.02, MV + LI, CR, faces='l' if a < AM - 2 else 'r', **KW)
    for s in A:
        m = abs(s - AM) < 1
        achse(g, w, s, MV if m else 0, mitte=m, br=1.43 if m else 1.35, portal=m, fb=1.50 if m else FB)
    for a, b, d in ((0, AM - 1.5 - 1.01, 0), (AM - 2.51, AM + 2.51, MV), (AM + 2.51, w.L, 0)):
        g.rect(w, a, b, 17.50, 18.12, d + LI, CR, **KW)            # Streifen über den Feldern
        g.poly(CR, [w.xz(x, y)[:1] + (17.52,) + w.xz(x, y)[1:] for x, y in ((a, d), (b, d), (b, d + LI), (a, d + LI))], n=(0, -1, 0), **KP)
        if d == 0:
            sockel(g, w, a, b, LI)


def sockel(g, w, a, b, d):
    """Putzsockel mit Wasserschlag"""
    g.rect(w, a, b, FUSS, 1.24, d + .05, CR, **KT)
    g.sweep(CR, [(a, d), (b, d)], [(.05, 1.239), (.0, 1.31), (-.12, 1.33)], w=w, **KT)


def rundung(g, q):
    w = wand(bogen(-1), q, True)
    m = w.L / 2
    lisene(g, w, 0, m - FB, 0, wa=(0, 1))
    lisene(g, w, m + FB, w.L, 0, wa=(1, 0))
    achse(g, w, m, 0)
    g.rect(w, 0, w.L, 17.50, 18.12, LI, CR, **KW)
    sockel(g, w, 0, w.L, LI)
    k = wand([(-AM, BR0 + RR), (-AM, BF)], q)                      # Kante zur Front
    g.rect(k, 0, k.L + LI if q < 0 else k.L, FUSS, 18.12, 0, CR, **KW)
    if q > 0:
        g.rect(k, -LI, 0, FUSS, 18.12, 0, CR, **KW)
    # Stirn der Lisene am Rücksprung zum Pavillon
    wangen(g, w, 0, w.L, FUSS, 18.12, -.02, LI, CR, faces='l' if q < 0 else 'r', **KW)


def portal(g):
    w, d0, S = FF, MV + .03, AM
    br, ys, r = 2.70, 4.92, 1.35
    t = Op(S, br, FUSS, ys, 'arch', n=22)
    g.fenster(w, t, .50, d=d0, frame=[(.40, 0), (.40, .07), (.34, .09), (.28, .055), (.03, .055), (0, .04)], mat=CR, glas=None, holz=None, **KP)
    lochwand(g, w, S - 1.62, S + 1.62, FUSS, 8.95, [ab(t, FUSS)], d=d0, mat=CR, **KW)
    portaltuer(g, w, S, br, .36, ys, d0 - .44, 'TuerDunkel')
    g.box(w, S - 1.55, S + 1.55, FUSS, .37, d0 - .5, d0 + .30, 'Granit', faces='flrt', **N0)
    for q in (-1, 1):
        flaeche(g, w, *sorted((S + q * r, S + q * (r + .42))), 4.62, 4.80, d0, d0 + .13, KG, 'flrtb', CR)      # Kämpfer
        for y0, y1, x in ((5.65, 6.35, 1.70), (6.42, 7.10, 1.36)):  # gewinkelte Quaderfugen neben dem Bogen
            alt, g.grp = g.grp, 'nah'
            P = [(S + q * 1.62, y1), (S + q * (x - .28), y1), (S + q * (x - .55), y1 - .42)]
            for (xa, ya), (xb, yb) in zip(P, P[1:]):
                v = np.array([yb - ya, -(xb - xa)]) / math.hypot(xb - xa, yb - ya) * .011
                g.poly('PutzDunkel', [_r(w, X + e * v[0], Y + e * v[1], d0 + .004) for X, Y, e in ((xa, ya, -1), (xb, yb, -1), (xb, yb, 1), (xa, ya, 1))], n=(w.n[0][0], 0, w.n[0][1]), age=.62, ash=0)
            g.grp = alt
        s, a = S + q * 2.20, .62
        P = [(s - a, 0), (s - a, .55 + a), (s + a, .55 + a), (s + a, 0)]
        g.sweep(CR, P, [(.04, FUSS), (.04, .98), (0, 1.02), (0, 1.75)], w=w, **KT)
        g.poly(CR, [w.xz(x, y)[:1] + (1.75,) + w.xz(x, y)[1:] for x, y in P], n=(0, 1, 0), **KT)
        toskana(g, w, s, .55, .37, 1.75, 7.43)
        flaeche(g, w, s - .37, s + .37, 1.75, 7.43, MV, MV + .12, KW, 'flr', CR)
    # Gebälk mit Inschrift und weitem Gesims
    a, D = 2.20 + .36, .93
    P = [(S - a, 0), (S - a, D), (S + a, D), (S + a, 0)]
    g.sweep(CR, P, [(0, 7.43), (0, 7.80), (.05, 7.82), (.06, 7.88), (0, 7.92), (0, 8.42), (.05, 8.44), (.10, 8.54), (.16, 8.58), (.40, 8.61), (.41, 8.76), (.45, 8.79), (.50, 8.86), (.58, 8.93), (.60, 9.00), (-.3, 9.05)], w=w, **KG)
    g.poly(CR, [w.xz(*p)[:1] + (7.43,) + w.xz(*p)[1:] for p in P], n=(0, -1, 0), age=.36, ash=0)
    g.poly('Blechdeck', [w.xz(*p)[:1] + (9.052,) + w.xz(*p)[1:] for p in P], n=(0, 1, 0), **N0)
    g.sweep('RohrBraun', [(S - a - .61, 0), (S - a - .61, D + .61), (S + a + .61, D + .61), (S + a + .61, 0)], [(0, 9.0), (.02, 9.0), (.02, 9.035), (-.62, 9.065)], w=w, **N0)
    schrift(g, w, S, 8.03, .30, 'STADTMUSEUM', D + .012, 'Gold', .15, .30)
    # Volutenstein im Bogenscheitel
    keil(g, w, S, 6.20, 7.42, .92, .62, d0, .16)
    volutenkonsole(g, w, S, 6.16, 7.42, .62, .56, d0, CR, KG)
    for q in (-1, 1):                                              # Flammenvasen
        s = S + q * 2.20
        P = [(s - .33, .22), (s - .33, .88), (s + .33, .88), (s + .33, .22)]
        g.sweep(CR, P, [(.03, 9.04), (.03, 9.22), (0, 9.25), (0, 9.70), (.03, 9.73), (.03, 9.80)], w=w, **KP)
        g.poly(CR, [_r(w, x, 9.80, y) for x, y in ((s - .36, .22), (s - .36, .91), (s + .36, .91), (s + .36, .22))], n=(0, 1, 0), **KP)
        x, z = w.xz(s, .55)
        g.fig('lh_vase_p', x, 9.80, z, w.yaw(s), 1.0, CR)


# ---------------------------------------------------------------- Gesimse, Attika
def umriss(d=0.0, anfang=0.0):
    """Umriss der Gartenseite zwischen den Flügeln (Haus-Koordinaten); d = Vorsprung vor den Putzfeldern des Mitteltrakts"""
    P = [(-AP, anfang), (-AP, BP), (-AF, BE), (-AR, BE), (-AR, BR0 - d)]
    P += [(-AM - (RR + d) * math.cos(t), BR0 + (RR + d) * math.sin(t)) for t in np.linspace(.04, math.pi / 2, 14)]
    P += [(-AM, BF + d), (-2.51, BF + d), (-2.51, BF + d + MV)]
    return P + [(-a, b) for a, b in P[::-1]]


def gesimse(g):
    P = [E_(*p) for p in umriss(LI)]
    g.sweep(CR, P, KRANZ, **KG)
    L, R = P[:len(P) // 2 - 1], P[len(P) // 2 + 1:]
    for q in (L + [E_(-2.51, BF + LI)], [E_(2.51, BF + LI)] + R):
        g.sweep(CR, q, GURT, **KG)
        g.sweep('RohrBraun', q, [(.0, 8.985), (.26, 8.925), (.27, 8.94), (0, 9.01)], **N0)
    # Blechabdeckung mit Rinne, darüber die Attika
    g.sweep('RohrBraun', P, [(.50, 18.83), (.57, 18.83), (.60, 18.90), (.56, 18.95), (.0, 19.02), (-.05, 19.02)], **N0)
    Q = [E_(*p) for p in umriss(LI, -.95)]
    g.sweep(CR, Q, [(-.02, 18.98), (-.02, 19.34), (.03, 19.37), (.05, 19.44), (.04, 19.49), (-.36, YA), (-.36, 19.2)], **KP)
    vor, g.grp = g.grp, 'nah'                                      # Stehfalze der Abdeckung
    w = FF
    for i in range(int(w.L / .62)):
        s = .3 + i * .62
        d = LI + (MV if abs(s - AM) < 2.51 else 0)
        g.tube('RohrBraun', [_r(w, s, 19.02, d), _r(w, s, 18.965, d + .55)], .012, 4, **N0)
    g.grp = vor


def kartusche(g):
    """Rundfenster über der Mittelachse: C-Voluten, Hals mit Schlussstein, Segmenthaube und kleine Vase"""
    w, s, d, y0 = FF, AM, LI + MV + .02, YA - .02
    rx, ry = .47, .60
    ym = y0 + 1.07
    o = Op(s, 2 * rx, ym - ry, ym + ry, 'oval', n=22)
    g.raum = 2
    g.fenster(w, o, .16, d=d, frame=[(.20, 0), (.20, .05), (.15, .075), (.12, .05), (.03, .05), (0, .03)], mat=CR, cols=2, rows=2, bar=.04, rahmen=.045, glas='GlasHaus', holz=HF, **KP)
    g.raum = 0
    U = [(1.06, 0), (1.04, .10), (.86, .16), (.78, .26), (.84, .44), (1.00, .66), (1.10, .95), (1.12, 1.25), (1.08, 1.55), (1.00, 1.78), (.90, 1.86), (.80, 1.80), (.80, 1.66), (.74, 1.62), (.62, 1.76), (.54, 1.95), (.50, 2.32)]
    U = [(x, y0 + y) for x, y in U]
    n = (w.n[0][0], 0, w.n[0][1])
    # Stirn: zwischen Öffnung und Umriss, das Horn der Volute als eigener Streifen
    k = [p for i, p in enumerate(U) if i <= 8 or i >= 13]
    k = sorted(k, key=lambda p: p[1])
    xa = lambda y: float(np.interp(y, [p[1] for p in k], [p[0] for p in k]))
    Y = sorted(set([p[1] for p in k] + [ym - ry, ym - ry * .8, ym + ry * .8, ym + ry]))
    for u, v in zip(Y, Y[1:]):
        for q in (-1, 1):
            iu, iv = (o.half(u) if ym - ry < u < ym + ry else 0), (o.half(v) if ym - ry < v < ym + ry else 0)
            g.poly(CR, [_r(w, s + x, y, d) for x, y in ((q * iu, u), (q * xa(u), u), (q * xa(v), v), (q * iv, v))], n=n, **KP)
    for q in (-1, 1):
        H = U[8:14]
        g.poly(CR, [_r(w, s + q * x, y, d) for x, y in H], n=n, **KP)
        # dicker Volutenstab am Rand
        P = [(s + q * x, y) for x, y in U[2:11]]
        g.tube(CR, [_r(w, x, y, d + .02) for x, y in P], list(np.linspace(.05, .085, len(P))), 7, **KP)
        g.scheibe(w, s + q * .92, y0 + 1.76, [(.13, d - .05), (.13, d + .07), (.09, d + .10), (.05, d + .07), (0, d + .10)], 12, CR, **KP)
        g.scheibe(w, s + q * .86, y0 + .24, [(.11, d - .05), (.11, d + .06), (.07, d + .09), (0, d + .09)], 11, CR, **KP)
        for (x0, u), (x1, v) in zip(U, U[1:]):                     # Dicke des Schilds
            nn = np.array([(v - u), -(x1 - x0)])
            nn = nn / max(1e-6, np.linalg.norm(nn))
            g.poly(CR, [_r(w, s + q * x0, u, d), _r(w, s + q * x1, v, d), _r(w, s + q * x1, v, d - .42), _r(w, s + q * x0, u, d - .42)], n=(w.t[0][0] * q * nn[0], nn[1], w.t[0][1] * q * nn[0]), **KP)
    keil(g, w, s, ym + ry + .10, y0 + 2.24, .40, .24, d, .12)
    bogendach(g, w, s, .66, y0 + 2.42, y0 + 2.60, .30, d, .0)
    flaeche(g, w, s - .56, s + .56, y0 + 2.20, y0 + 2.36, d - .3, d + .10, KG, 'flrtb', CR)
    y = y0 + 2.60
    g.lathe(CR, w.xz(s, d + .02), [(.17, y - .04), (.17, y + .06), (.08, y + .12), (.07, y + .20), (.17, y + .34), (.20, y + .52), (.17, y + .58), (.21, y + .62), (.19, y + .67), (.09, y + .72), (.07, y + .80), (.09, y + .86), (0, y + .96)], 12, **KP)
    # Dach der Gaube hinter dem Schild
    A = np.linspace(math.pi, 0, 11)
    X, H = .74 * np.cos(A), ym + .1 + .86 * np.sin(A)
    n = len(A)
    V, N = np.empty((n, 2, 3)), np.empty((n, 2, 3))
    for i, a in enumerate(A):
        nn = np.array([w.t[0][0], 0, w.t[0][1]]) * math.cos(a) + np.array([0, math.sin(a), 0])
        for j, e in enumerate((d - .02, d - 1.7)):
            V[i, j], N[i, j] = _r(w, s + X[i], H[i], e), nn
    g.grid('RohrBraun', V, N, np.stack([np.repeat((A * .8)[:, None], 2, 1), np.repeat([[0, 1.7]], n, 0)], -1), **N0)


def attika(g):
    w = FF
    for a in AX[1:]:
        for q in (-1, 1):
            ovalgaube(g, w, AM + q * a, LI + .02, YA - .02, 1.7)
    for q in (-1, 1):
        r = wand(bogen(-1), q, True)
        m = E_(q * (AM + (RR + LI) * math.cos(math.pi / 4)), BR0 + (RR + LI) * math.sin(math.pi / 4))
        c = np.array(E_(q * AM, BR0))
        n = (np.array(m) - c) / np.linalg.norm(np.array(m) - c)
        tt = np.array([n[1], -n[0]])                               # Tangente so, dass die Normale nach außen zeigt
        G = Wand([tuple(np.array(m) - 1.3 * tt), tuple(np.array(m) + 1.3 * tt)])
        ovalgaube(g, G, 1.3, -.10, YA - .02, 1.9)
        g.box(G, .22, 2.38, 19.36, YA + .0, -.62, -.06, CR, faces='flrt', **KP)      # gerades Podest auf der gerundeten Attika
        # Vasen: Figurenvase neben der Mitte, schlichte Vase am Pavillon
        x, z = w.xz(AM + q * 2.02, LI + MV - .20)
        g.fig('lh_vase_a', x, YA - .02, z, w.yaw(AM), 1.0, CR)
        x, z = E_(q * (AP - .98), BP - .02)
        g.lathe(CR, (x, z), [(.34, 19.46), (.34, 19.60), (.22, 19.64), (.13, 19.76), (.12, 19.86), (.30, 20.08), (.38, 20.38), (.36, 20.60), (.28, 20.68), (.34, 20.76), (.36, 20.84), (.16, 20.94), (.11, 21.04), (.15, 21.14), (.13, 21.24), (0, 21.36)], 16, **KP)
    kartusche(g)


# ---------------------------------------------------------------- Dach
def ringe():
    """Dachknick und Traufe des Mitteltrakts als gleich lange Punktfolgen (rechte Hälfte, von der Mitte aus)"""
    A = np.linspace(math.pi / 2, 0, 9)
    U = [(0, 10.34), (4.3, 10.34), (8.50, 10.34)] + [(AM + 2.72 * math.cos(t), BR0 + 2.72 * math.sin(t)) for t in A] + [(11.59, 5.86), (13.2, 5.86), (14.80, 5.86), (15.44, 5.22), (15.44, 2.4), (15.44, -.7)]
    O = [(0, 9.35), (3.9, 9.35), (7.62, 9.35)] + [(7.90 + 2.2 * math.cos(t), 7.15 + 2.2 * math.sin(t)) for t in A] + [(10.1, 6.2), (10.1, 5.2), (10.1, 4.1), (10.1, 3.7), (10.1, .7), (10.1, -2.5)]
    return U, O


def flaechen(g, P, Q, mat='Biber', alt=.34, m=2):
    """Dachstreifen zwischen zwei Raumkurven gleicher Punktzahl, weiche Normalen entlang der Rundung"""
    P, Q = np.array(P, float), np.array(Q, float)
    n = len(P)
    v = np.linspace(0, 1, m + 1)[None, :, None]
    V = P[:, None] * (1 - v) + Q[:, None] * v
    seg = []
    for i in range(n - 1):
        c = np.cross(P[i + 1] - P[i] + Q[i + 1] - Q[i], (Q[i] + Q[i + 1] - P[i] - P[i + 1]) / 2)
        c = c / max(1e-9, np.linalg.norm(c))
        seg.append(c if c[1] > 0 else -c)
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff((P + Q) / 2, axis=0), axis=1))])
    H = float(np.linalg.norm((Q - P).mean(0)))
    a = 0
    while a < n - 1:                                               # an Kanten (über 25 Grad) trennen
        b = a + 1
        while b < n - 1 and seg[b] @ seg[b - 1] > .93:
            b += 1
        N = np.array([(seg[max(a, i - 1)] + seg[min(b - 1, i)]) for i in range(a, b + 1)])
        N = N / np.linalg.norm(N, axis=1)[:, None]
        UV = np.stack([np.repeat(L[a:b + 1, None], m + 1, 1), np.repeat(np.linspace(0, H, m + 1)[None], b - a + 1, 0)], -1)
        g.grid(mat, V[a:b + 1], np.repeat(N[:, None], m + 1, 1), UV, age=alt, ash=1.0 if mat == 'Biber' else 0)
        a = b


def dach(g):
    U, O = ringe()
    stufen = [(0, 19.46), (.16, 19.92), (.46, 20.70), (1.0, YB + .12)]      # Blechstreifen, geschweifter Fuß, gerade Fläche
    for q in (-1, 1):
        R = []
        for t, y in stufen:
            R.append([h_(q * (u[0] + (o[0] - u[0]) * t), u[1] + (o[1] - u[1]) * t, y) for u, o in zip(U, O)])
        flaechen(g, R[0], R[1], 'Blechdeck', 0, 1)
        flaechen(g, R[1], R[2])
        flaechen(g, R[2], R[3])
        up = lambda p, e=.02: (p[0], p[1] + e, p[2])
        for a, b in zip(R[1:], R[2:]):                             # Grat über dem Pavillon
            first(g, up(a[14]), up(b[14]))
    # Gesims am Knick, seitlich bis in die Mansarde der Flügel
    e = .14
    ring = [(-(a - e if a > 9 else a), b - (e if b > 7.2 else 0)) for a, b in O[::-1] if not -2 < b < 6.5]
    ring = [p for p in ring if p[0] < -.01]
    ring = ring + [(-a, b) for a, b in ring[::-1]]
    knickgesims(g, ring, y=22.42, caps=True, innen=.50)             # Deckfläche bis unter das zurückgesetzte Zeltdach
    # Zeltdach über dem Knick
    yr, ya = 22.98, 32.75
    S = (0, -5.1, ya)
    A = np.linspace(math.pi / 2, 0, 7)
    C = [(7.90 + 1.95 * math.cos(t), 7.0 + 1.95 * math.sin(t)) for t in A]
    V_, F_ = (9.96, -2.3, 23.62), (3.5, -9.2, 29.8)
    p = lambda a, b, y: np.array(h_(a, b, y))
    s = p(*S)
    patch(g, p(-C[0][0], C[0][1], yr), p(C[0][0], C[0][1], yr), s, s, m=6)
    for q in (-1, 1):
        for a, b in zip(C, C[1:]):
            patch(g, p(q * a[0], a[1], yr), p(q * b[0], b[1], yr), s, s, n=1, m=5)
        c = p(q * C[-1][0], C[-1][1], yr)
        v, f = p(q * V_[0], *V_[1:]), p(q * F_[0], *F_[1:])
        patch(g, c, v, s, s, n=4, m=5)
        # Das Dach steigt seitlich über das Knickgesims an: Blechstreifen bis zu dessen Oberkante
        g.poly('Zink', [(c[0], c[1] - .12, c[2]), (v[0], c[1] - .12, v[2]), tuple(v), tuple(c)], n=(T_[0] * q, 0, T_[1] * q), **N0)
        patch(g, v, f, s, s, n=3, m=4)
        m = C[3]
        first(g, p(q * m[0], m[1], yr + .05), s + (0, .02, 0))
        first(g, f + (0, .02, 0), s + (0, .02, 0))
        g.tube('Zink', [v + (0, .02, 0), f + (0, .02, 0)], .06, 5, **N0)
    patch(g, p(-3.5, -9.2, 29.8), p(3.5, -9.2, 29.8), s, s, m=2)
    g.lathe('Zink', (s[0], s[2]), [(.16, ya - .1), (.16, ya + .12), (.05, ya + .2), (.05, ya + .34), (0, ya + .36)], 8, **N0)
    # Gauben im Zeltdach: drei nach vorn, je eine über den Rundungen
    for a in (-3.6, 0, 3.6):
        rundgaube(g, FF, AM + a, 7.55 - BF, 24.02, 1.9)
    for q in (-1, 1):
        n = np.array([q * math.cos(.62), math.sin(.62)])
        c = np.array([q * 8.62, 7.05])
        t = np.array([n[1], -n[0]])
        P = [c - t, c + t]
        G = Wand([E_(*P[0]), E_(*P[1])])
        if (G.n[0] @ (np.array(E_(*(c + n))) - np.array(E_(*c)))) < 0:
            G = Wand([E_(*P[1]), E_(*P[0])])
        rundgaube(g, G, 1.0, 0, 24.02, 2.6)
    yq = yr + .20
    Z = [(-a, b) for a, b in [(C[-1][0], -1.6)] + C[::-1]] + [(a, b) for a, b in C + [(C[-1][0], -1.6)]]
    for a, b in zip(Z, Z[1:]):
        fang(g, h_(a[0] * .985, a[1] - .12, yq), h_(b[0] * .985, b[1] - .12, yq))


def kollision(g):
    for q in ([(-AP, -1), (-AP, BP), (-AF, BE), (AF, BE), (AP, BP), (AP, -1)], [(-AR, BE - 1), (-AR, BR0), (-10.99, 9.17), (-AM, BR0 + RR), (-AM, BF + .18), (AM, BF + .18), (AM, BR0 + RR), (10.99, 9.17), (AR, BR0), (AR, BE - 1)]):
        g.kol([E_(*p) for p in q[::-1]], -.5, 19.5)
    for q in (-1, 1):
        s = AM + q * 2.2
        g.kol([FF.xz(s - .64, 0), FF.xz(s - .64, 1.2), FF.xz(s + .64, 1.2), FF.xz(s + .64, 0)], -.5, 7.4)
    g.kol([FF.xz(AM - 3.1, 0), FF.xz(AM - 3.1, 1.5), FF.xz(AM + 3.1, 1.5), FF.xz(AM + 3.1, 0)], 7.4, 9.05)
    g.kol([E_(*p) for p in ((9.9, -2), (9.9, 9), (-9.9, 9), (-9.9, -2))][::-1], 19.5, 25.0)


TEILE = (lambda g: gartenfluegel(g, -1), lambda g: gartenfluegel(g, 1), lambda g: pavillon(g, -1), lambda g: pavillon(g, 1), mittelfront,
         lambda g: rundung(g, -1), lambda g: rundung(g, 1), portal, gesimse, attika, dach, kollision)


def bau():
    g = Geo()
    for f in TEILE:
        f(g)
    return g
