"""Taschenbergpalais, Hauptbau: Prunkfront zum Taschenberg mit Portal und Balkonen, Hofseiten, Innenhoffront, Mansarddach.

Die Flügel und Höfe stehen in taschen_west.py und taschen_ost.py, die Hofeinfriedungen in taschen_hof.py, gemeinsame Teile in taschenlib.py.
"""
from taschenlib import *
from landhauslib import _r
from kurlaender import fuellung
from kanzleihaus import wandlaterne

INFO = {"file": "taschen.glb", "x": OX, "z": OZ, "y": OY, "yaw": 0.0, "teilhoehe": 34.0, "zelle": 24.0, "boden": -1.4,
        "notes": "Taschenbergpalais, Hauptbau: Grundriss LoD2, Achsen und Höhen aus fünf gemeinsam gelösten Fotos."}
HB = 24.585
VF, VW, VO, VS = W_((-HB, 0), (HB, 0)), W_((HB, 0), (HB, -13.42)), W_((-HB, -12.89), (-HB, 0)), W_((16.1, -18.0), (-16.9, -18.0))
A = lambda a: a + HB                                               # Hausachse -> Wandkoordinate der Front
RIS, RT = 9.53, .18
AX, BX, CX = (0.0, 2.89, 5.21, 7.53), (10.30, 12.84, 15.43), (17.84, 20.05, 22.26)
LB, LC, EQ = (16.20, 16.85), (23.20, 23.97), 23.97                 # Lisenen und Beginn der Quaderecke
ANSICHTEN = {
    'foto43': ((415.0, 1.0, -224.0), (397.0, 7.5, -184.0), 70, (300, 40)), 'front': ((408.0, .6, -222), (398.5, 8.6, -183), 60, (320, 42)), 'portal': ((400.6, .3, -194.4), (397.5, 4.0, -183), 62, (330, 40)),
    'mitte': ((402.0, 3.0, -199), (397.6, 11.2, -183), 50, (320, 40)), 'stuck': ((396.5, 12.0, -190), (393.5, 13.0, -183), 62, (330, 45)), 'feld_c': ((381, 1.0, -199), (378, 9.0, -188), 66, (330, 42)),
    'gaube': ((398, 21, -192), (394, 20.0, -182), 46, (330, 42)), 'west': ((360, 1.4, -200), (374.5, 8.0, -184), 56, (290, 40)), 'ost': ((436, 3, -192), (421, 9.0, -170), 60, (40, 40)),
    'innen': ((404.4, 4.0, -146), (403.0, 12.0, -166), 66, (180, 45)), 'luft': ((410, 48, -226), (398, 12, -178), 46, (320, 45)), 'luft_s': ((404, 50, -128), (400, 12, -178), 46, (160, 45)),
}


# ---------------------------------------------------------------- Prunkfeld in der Mitte
def kielbogen(g, w, s, b, y0, y1, aus, d, enden=.16):
    """geschweifte Verdachung mit Spitze, nach außen in kurze Ohren auslaufend"""
    t = np.linspace(0, 1, 9)
    L = [(s - b + b * u, y0 + (y1 - y0) * u ** 1.75) for u in t]
    P = [(s - b - enden, y0)] + L + [(2 * s - x, y) for x, y in L[:-1][::-1]] + [(s + b + enden, y0)]
    g.sweep(CR, P, [(0, d), (0, d + aus), (-.05, d + aus), (-.08, d + aus * .85), (-.16, d + aus * .82), (-.18, d + aus * .40), (-.25, d + aus * .22), (-.27, d)], w=w, plane='v', caps=True, **KG)
    g.sweep('Zink', P, [(.0, d), (.018, d), (.018, d + aus + .02), (.0, d + aus + .02)], w=w, plane='v', caps=True, **N0)


def riefenklotz(g, w, s, y0, y1, br, vor, d):
    """gerieftes Kopfstück unter den Verdachungen"""
    flaeche(g, w, s - br / 2, s + br / 2, y0, y1, d, d + vor, KP, 'flrb')
    alt, g.grp = g.grp, 'nah'
    for i in range(4):
        x = s - br / 2 + br * (i + .5) / 4
        g.box(w, x - br * .07, x + br * .07, y0 + .04, y1 - .04, d + vor, d + vor + .018, CR, faces='flrtb', **KP)
    g.grp = alt


def ohrentafel(g, w, s, br, y0, y1, d, vor=.03):
    """Stucktafel mit eingezogenen Ecken"""
    b, e = br / 2, .085
    P = [(s - b, y0 + e), (s - b, y1 - e), (s - b + e, y1 - e), (s - b + e, y1), (s + b - e, y1), (s + b - e, y1 - e), (s + b, y1 - e), (s + b, y0 + e), (s + b - e, y0 + e), (s + b - e, y0), (s - b + e, y0), (s - b + e, y0 + e)]
    g.sweep(CR, P, [(0, d), (0, d + vor), (-.035, d + vor), (-.045, d + vor * .55)], w=w, plane='v', closed=True, smooth=False, **KP)
    flaeche(g, w, s - b + e + .03, s + b - e - .03, y0 + .03, y1 - .03, d, d + vor * .55, KP, 'f')
    flaeche(g, w, s - b + .03, s + b - .03, y0 + e + .03, y1 - e - .03, d, d + vor * .56, KP, 'f')


def glockenreihe(g, w, s, y0, y1, d, rose=True):
    if rose:
        figur(g, 'ta_rose', w, s, y1, d)
        y1 -= .26
    n = max(1, int(round((y1 - y0) / .215)))
    for i in range(n):
        figur(g, 'ta_glocke', w, s, y1 - (y1 - y0) * i / n, d)


def bruestung(g, w, X, y0, y1, d, s0, s1, ohne=(), tuch=0, kette=True):
    """Zone unter den Fenstern: Sockelstreifen, Stützen an den Fensterkanten, Tafeln mit Gehängen, dazwischen glatte Felder"""
    flaeche(g, w, s0, s1, y0, y0 + .20, d, d + .05, KP, 'flrt')
    E = [s0 + .02]
    for i, s in enumerate(X):
        if i in ohne:
            E += [None, None]
            continue
        for q in (-1, 1):
            x = s + q * .70
            flaeche(g, w, x - .10, x + .10, y0 + .20, y1 - .13, d, d + .055, KP, 'flr')
            leiste(g, w, x - .13, x + .13, y1 - .24, y1 - .13, .10, d)
            if kette:
                glockenreihe(g, w, x, y0 + .26, y1 - .28, d + .05, False)
        ohrentafel(g, w, s, .98, y0 + .28, y1 - .22, d)
        figur(g, 'ta_feston_t' if (i + tuch) % 2 else 'ta_feston_b', w, s, y1 - .30, d + .018, .88)
        E += [s - .86, s + .86]
    E.append(s1 - .02)
    for a, b in zip(E[::2], E[1::2]):
        if a is not None and b is not None and b - a > .22:
            feld(g, w, a + .05, b - .05, y0 + .30, y1 - .22, d, .028)


def sohlgesims(g, w, s0, s1, X, y, d, ohne=()):
    """durchlaufendes Fensterbankgesims, unter jedem Fenster leicht vorgezogen"""
    pr = lambda e: [(e * .3, y - .15), (e * .6, y - .12), (e * .7, y - .07), (e, y - .05), (e, y - .012), (0, y + .005)]
    E = [s0] + [e for i, s in enumerate(X) if i in ohne for e in (s - 2.0, s + 2.0)] + [s1]
    for a, b in zip(E[::2], E[1::2]):
        g.sweep(CR, [(a, d), (b, d)], pr(.10), w=w, caps=True, **KP)
        for s in X:
            if a < s < b:
                g.sweep(CR, [(s - .86, d), (s + .86, d)], pr(.15), w=w, caps=True, **KP)


def zwischentafeln(g, w, X, y0, y1, d, namen, sk):
    """erhabene Tafeln zwischen den Fenstern mit Blumengehängen und Trophäen"""
    for (a, b), n in zip(zip(X, X[1:]), namen):
        m, h = (a + b) / 2, (b - a) / 2 - .565 - .23 - .10
        feld(g, w, m - h, m + h, y0 + .10, y1 - .10, d, .03)
        if n:
            figur(g, n, w, m, y0 + (y1 - y0 - (1.72 if n != 'ta_rund' else 1.30) * sk) / 2, d + .025, sk)


def randstreifen(g, w, s, q, y0, y1, d):
    x0, x1 = sorted((s + q * .92, s + q * 1.04))
    feld(g, w, x0, x1, y0 + .10, y1 - .10, d, .03)


def sturzband(g, w, X, s0, s1, y, d, ohne=()):
    """weißer Streifen in Höhe der Fensterstürze, von den Rahmen unterbrochen"""
    E = [s0] + [e for i, s in enumerate(X) for e in (s - .79 - .30 * (i in ohne), s + .79 + .30 * (i in ohne))] + [s1]
    for a, b in zip(E[::2], E[1::2]):
        if b > a:
            flaeche(g, w, a, b, y, y + .22, d, d + .035, KP, 'ftb')


def risalit(g):
    w, d = VF, RT
    X = [A(q * a) for q, a in ((-1, 7.53), (-1, 5.21), (-1, 2.89), (0, 0), (1, 2.89), (1, 5.21), (1, 7.53))]
    M = 3
    s0, s1 = A(-RIS), A(RIS)
    ops = []
    for i, s in enumerate(X):
        if i != M:
            ops += [rahmenfen(g, w, s, 0, d, raum=4), rahmenfen(g, w, s, 1, d, bank=False), rahmenfen(g, w, s, 2, d, bank=False), rahmenfen(g, w, s, 3, d, bank=False)]
            haube_eg(g, w, s, d)
    m = X[M]
    # mittlere Achse: gestufte Rahmen
    for f, (y0, y1) in ((1, (3.10, 6.12)), (2, (8.02, 10.30)), (3, F3)):
        o = glasfen(g, w, m, f, d, 1.32, yy=(y0, y1), reihen=(4, 3) if f == 1 else None, tief=.24)
        ops.append(o)
        k = .34 if f < 3 else .24
        g.sweep(CR, [(o.a, y0), (o.a, y1), (o.b, y1), (o.b, y0)], [(k, d), (k, d + .09), (k * .68, d + .10), (k * .60, d + .065), (k * .28, d + .065), (k * .2, d + .045), (0, d + .045), (0, d - .02)], w=w, plane='v', caps=True, **KP)
    ops += [Op(m, 2.40, FUSS, 1.48, 'seg', .36)]
    waende(g, w, s0, s1, ops, d, (ORN, OR, OR, OR), 16.70)
    # Randlisenen mit Glockenblumen
    for q in (-1, 1):
        x0, x1 = sorted((m + q * 8.62, m + q * RIS))
        x = m + q * 9.08
        for u, v in ((G1 + .03, G2 - .27), (G2 + .03, G3 - .27), (G3 + .03, 15.50)):
            for a, b in ((x0, x - .115), (x + .115, x1)):
                flaeche(g, w, a, b, u, v, d, d + .055, KP, 'flr')
            flaeche(g, w, x - .116, x + .116, u, u + .12, d, d + .055, KP, 'ft')
            flaeche(g, w, x - .116, x + .116, v - .12, v, d, d + .055, KP, 'fb')
            glockenreihe(g, w, x, u + .16, v - .18, d + .004)
        flaeche(g, w, x0, x1, YS, G1 - .27, d, d + .055, KP, 'flr')
        for f, (y0, y1) in ((1, F1), (2, F2), (3, F3)):
            randstreifen(g, w, m + q * 7.53, q, y0, y1, d)
    sockelband(g, w, s0, s1, d, [(m, 1.24)])
    # Sohlgesimse, Brüstungen, Sturzbänder
    for f, (y0, y1), gu, ohne in ((1, F1, G1, (M,)), (2, F2, G2, (M,)), (3, F3, G3, ())):
        sohlgesims(g, w, m - 8.62, m + 8.62, X, y0 - .02, d, ohne)
        if f == 1:
            flaeche(g, w, m - 8.62, m + 8.62, gu + .03, gu + .22, d, d + .05, KP, 'ft')
            Y = [m - 8.60] + [e for i, s in enumerate(X) for e in ((s - .80, s + .80) if i != M else (s - 2.2, s + 2.2))] + [m + 8.60]
            for a, b in zip(Y[::2], Y[1::2]):
                if b - a > .25:
                    feld(g, w, a + .06, b - .06, gu + .32, y0 - .28, d, .028)
            for i, s in enumerate(X):
                for q in (-1, 1):
                    if i != M:
                        flaeche(g, w, s + q * .70 - .10, s + q * .70 + .10, gu + .22, y0 - .15, d, d + .05, KP, 'flr')
        else:
            bruestung(g, w, X, gu + .02, y0, d, m - 8.62, m + 8.62, ohne, f)
        sturzband(g, w, X, m - 8.62, m + 8.62, y1 + .02, d, (M,))
    sk1, sk2, sk3 = 1.10, 1.06, .80
    zwischentafeln(g, w, X[:3], *F1, d, ('ta_schild', 'ta_blumen'), sk1)
    zwischentafeln(g, w, X[4:], *F1, d, ('ta_blumen', 'ta_schild'), sk1)
    zwischentafeln(g, w, X[:3], *F2, d, ('ta_schild', 'ta_blumen'), sk2)
    zwischentafeln(g, w, X[4:], *F2, d, ('ta_blumen', 'ta_schild'), sk2)
    zwischentafeln(g, w, X[:3], *F3, d, ('ta_schild', 'ta_blumen'), sk3)
    zwischentafeln(g, w, X[4:], *F3, d, ('ta_blumen', 'ta_schild'), sk3)
    for q in (-1, 1):                                              # Felder neben der Mittelachse
        x0, x1 = sorted((m + q * 1.34, m + q * 1.96))
        feld(g, w, x0, x1, F2[0] + .10, F2[1] - .06, d, .03)
        x0, x1 = sorted((m + q * 1.08, m + q * 1.96))
        feld(g, w, x0, x1, F3[0] + .10, F3[1] - .06, d, .03)
        figur(g, 'ta_rund', w, m + q * 1.52, F3[0] + .16, d + .025, 1.0)
        x0, x1 = sorted((m + q * 1.90, m + q * 2.00))
        feld(g, w, x0, x1, F1[0] + .10, F1[1] - .10, d, .03)
    # Verdachungen und Kronen
    for i, s in enumerate(X):
        if i == M:
            continue
        yr = F1[1] + .23                                           # erstes Obergeschoss: Segmentbogen
        for q in (-1, 1):
            riefenklotz(g, w, s + q * .69, yr, 6.72, .22, .10, d)
        bogendach(g, w, s, .60, 6.72 + .23, 7.02 + .02, .24, d, .32)
        figur(g, 'ta_kart', w, s, yr - .03, d + .01, .80)
        yr = F2[1] + .20                                           # zweites Obergeschoss: Kielbogen
        for q in (-1, 1):
            riefenklotz(g, w, s + q * .70, yr, 10.86, .22, .10, d)
        kielbogen(g, w, s, .74, 11.10, 11.68, .26, d)
        figur(g, 'ta_maske_a' if i % 2 else 'ta_maske_b', w, s, yr - .04, d + .01, .98)
        figur(g, 'ta_ranke', w, s, F3[1] + .23, d + .01, .98)
    figur(g, 'ta_baldachin', w, m, F3[1] + .10, d + .02, .92)
    gesprengt(g, w, m, d)
    # Fries mit Kragsteinen und Tüchern
    K = sorted([m + q * (.58 + 1.16 * i) for q in (-1, 1) for i in range(8)] + [m - 9.29, m + 9.29])
    for x in K:
        figur(g, 'ta_konsole', w, x, 15.93, d + .01, .96)
        flaeche(g, w, x - .25, x + .25, 16.70, 16.80, d, d + .42, KG, 'flrb')
    for a, b in zip(K, K[1:]):
        if b - a > .9:
            figur(g, 'ta_frieztuch', w, (a + b) / 2, 16.58, d + .04, 1.0)
    portal(g, w, m, d)


def haube_eg(g, w, s, d, y=F0[1]):
    """Erdgeschossfenster: Keilstein unter kurzer gerader Verdachung mit eingezogenen Flanken"""
    P = [(s - .17, y + .02), (s - .36, y + .50), (s + .36, y + .50), (s + .17, y + .02)]
    g.sweep(CR, P, [(0, d), (0, d + .075), (-.02, d + .09)], w=w, plane='v', closed=True, **KP)
    g.poly(CR, [_r(w, x, yy, d + .09) for x, yy in P], n=(w.n[0][0], 0, w.n[0][1]), **KP)
    leiste(g, w, s - .84, s + .84, y + .50, y + .68, .20, d)
    Q = [(s - .84, y + .68), (s - .70, y + .74), (s - .63, y + .86), (s - .62, y + 1.00), (s + .62, y + 1.00), (s + .63, y + .86), (s + .70, y + .74), (s + .84, y + .68)]
    g.sweep(CR, Q, [(0, d), (0, d + .07)], w=w, plane='v', caps=True, **KP)
    g.poly(CR, [_r(w, x, yy, d + .07) for x, yy in Q], n=(w.n[0][0], 0, w.n[0][1]), **KP)


def gesprengt(g, w, m, d):
    """gesprengter Giebel mit Muschelkartusche über dem Mittelfenster des zweiten Obergeschosses"""
    y = F2[1] + .02
    leiste(g, w, m - 1.20, m + 1.20, y + .30, y + .44, .18, d + .05)
    for q in (-1, 1):
        x0, x1 = sorted((m + q * .80, m + q * 1.12))
        flaeche(g, w, x0, x1, F2[0] - .1, y + .30, d, d + .06, KP, 'flr')
        flaeche(g, w, x0, x1, y + .44, y + .95, d, d + .10, KP, 'flr')
        x0, x1 = sorted((m + q * .78, m + q * 1.20))
        leiste(g, w, x0 - .02, x1 + .02, y + .86, y + 1.10, .34, d, k=KG)
        T = np.linspace(0, 1, 8)
        P = [(m + q * (1.20 - .82 * t), y + 1.10 + .42 * math.sin(t * math.pi * .46)) for t in T]
        P = P if q < 0 else P[::-1]
        g.sweep(CR, P, [(0, d), (0, d + .32), (-.05, d + .32), (-.08, d + .27), (-.16, d + .25), (-.18, d + .13), (-.26, d + .08), (-.27, d)], w=w, plane='v', caps=True, **KG)
        g.sweep('Zink', P, [(.018, d), (.018, d + .34), (.0, d + .34)], w=w, plane='v', caps=True, **N0)
    figur(g, 'ta_kart_muschel', w, m, y + .28, d + .07, 1.0)


# ---------------------------------------------------------------- Portal und Balkone
def ionische_saeule(g, w, s, d, r, y0, y1):
    """glatte Säule mit attischer Basis und ionischem Kapitell mit Eckvoluten"""
    H = y1 - y0
    P = [(r * 1.38, y0), (r * 1.38, y0 + .05), (r * 1.42, y0 + .08), (r * 1.36, y0 + .12), (r * 1.16, y0 + .14), (r * 1.14, y0 + .19), (r * 1.24, y0 + .22), (r * 1.20, y0 + .25), (r * 1.02, y0 + .27)]
    P += [(r * (1 - .15 * u ** 1.9), y0 + .27 + (H - .62) * u) for u in np.linspace(0, 1, 6)]
    o = r * .85
    P += [(o + .03, y1 - .33), (o + .03, y1 - .30), (o, y1 - .29), (o, y1 - .23), (o + .07, y1 - .16), (o + .06, y1 - .13)]
    g.lathe(CR, (s, d), P, 22, w=w, **KW)
    e = r * 1.28
    for q in (-1, 1):
        for z, v in ((d + o * .72, 1), (d - o * .72, 0)):
            g.scheibe(w, s + q * e * .94, y1 - .20, [(.125, z - .07), (.125, z + .03), (.10, z + .045), (.075, z + .02), (.05, z + .03), (.03, z + .055), (0, z + .06)], 12, CR, **KP)
    g.box(w, s - e * .95, s + e * .95, y1 - .20, y1 - .09, d - o * .72, d + o * .74, CR, faces='flrt', **KP)
    g.box(w, s - e * 1.12, s + e * 1.12, y1 - .08, y1, d - e * 1.05, d + e * 1.05, CR, faces='flrtb', **KP)
    vor, g.grp = g.grp, 'nah'
    for i in range(-2, 3):
        g.scheibe(w, s + i * .06, y1 - .135, [(.028, d + o * .74), (.026, d + o * .74 + .03), (0, d + o * .74 + .04)], 6, CR, sq=(1, 1.4), **KP)
    g.grp = vor


def innenzug(W, d):
    """offener Linienzug, um d nach innen versetzt, Ecken auf Gehrung"""
    P = np.array(W, float)
    t = np.diff(P, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    n = np.stack([-t[:, 1], t[:, 0]], 1)
    out = []
    for i in range(len(P)):
        a, b = n[max(i - 1, 0)], n[min(i, len(n) - 1)]
        out.append(P[i] - (a + b) / (1 + a @ b) * d)
    return out


def durchbrochen(g, w, P, y0, y1, dick=.13, teil=.42):
    """Steinbrüstung mit durchbrochenen Ovalen entlang des Zugs P [(s, d)] vor der Wand w"""
    W = [w.xz(*p) for p in P]
    g.sweep(CR, W, [(.05, y0), (.05, y0 + .10), (.0, y0 + .14), (-dick, y0 + .14)], caps=True, **KT)
    g.sweep(CR, W, [(-dick, y1 - .13), (0, y1 - .13), (.05, y1 - .09), (.06, y1 - .03), (.04, y1), (-dick - .04, y1), (-dick - .05, y1 - .09), (-dick, y1 - .13)], caps=True, **KT)
    u, o = y0 + .14, y1 - .13
    H_ = innenzug(W, dick)
    for a, b, a_, b_ in zip(W, W[1:], H_, H_[1:]):
        v = Wand([a, b])
        n = max(1, int(round(v.L / teil)))
        L = v.L / n
        ops = [Op(L * (i + .5), min(.24, L * .62), u + .06, o - .06, 'oval', n=12) for i in range(n)]
        g.panel(v, 0, v.L, u, o, ops, 0, CR, **KP)
        r = Wand([tuple(b_), tuple(a_)])                           # auf Gehrung, sonst klafft die Innenseite an jedem Knick
        e = np.array(v.xz(v.L, -dick)) - b_
        e = float(e @ (np.array(a_) - b_)) / r.L
        g.panel(r, 0, r.L, u, o, [Op(e + v.L - q.c, q.w, q.y0, q.y1, 'oval', n=12) for q in ops], 0, CR, **KP)
        for q in ops:
            C = q.contour()
            g.sweep(CR, C, [(0, 0), (0, -dick)], w=v, plane='v', closed=True, **KP)
            alt, g.grp = g.grp, 'nah'
            g.sweep(CR, C, [(.035, 0), (.035, .022), (0, .022)], w=v, plane='v', closed=True, **KP)
            for e in (-1, 1):                                      # Blattnasen im Oval
                g.box(v, q.c - .03, q.c + .03, (q.y0 if e < 0 else q.y1 - .07), (q.y0 + .07 if e < 0 else q.y1), -dick + .02, -.02, CR, faces='flrtb', **KP)
            g.grp = alt


def geschwungen(P, n=5):
    """Zug mit Catmull-Rom-Kurve verfeinern"""
    P = np.array(P, float)
    Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    out = []
    for i in range(1, len(Q) - 2):
        a, b, c, e = Q[i - 1:i + 3]
        for u in np.linspace(0, 1, n, endpoint=False):
            out.append(tuple(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - e) * u * u + (3 * b - a - 3 * c + e) * u ** 3)))
    return out + [tuple(P[-1])]


def portaltor(g, w, m, d):
    """zweiflügeliges Eichentor im Korbbogen mit geschweiften Füllungen"""
    b, ys, ho, z, mat = 1.20, 1.48, .36, d - .34, 'TuerHolz'
    R = (b * b + ho * ho) / (2 * ho)
    top = lambda x: ys + ho - R + math.sqrt(R * R - min(x * x, b * b))
    for q in (-1, 1):
        X = np.linspace(0, b, 7)
        g.poly(mat, [_r(w, m + q * .0, FUSS + .2, z), _r(w, m + q * b, FUSS + .2, z)] + [_r(w, m + q * float(x), top(float(x)), z) for x in X[::-1]], n=(w.n[0][0], 0, w.n[0][1]), **N0)
        f = lambda P: fuellung(g, w, (lambda K: K if q > 0 else K[::-1])([(m + q * x, y) for x, y in P]), z, mat)
        f([(.12, -1.40), (.12, -.66), (1.08, -.66), (1.08, -1.40)])
        B = [(.60 + .42 * math.cos(t), .42 + .36 * math.sin(t)) for t in np.linspace(math.pi, 0, 9)]
        f([(.18, -.46)] + B + [(1.02, -.46)])
        f([(.12, 1.22), (.12, top(.12) - .12)] + [(float(x), top(float(x)) - .12) for x in np.linspace(.4, .95, 3)] + [(1.06, top(1.06) - .12), (1.06, 1.02), (.60, 1.10)])
        g.box(w, *sorted((m + q * .06, m + q * 1.14)), -.60, -.52, z, z + .06, mat, faces='ftb', **N0)
        K = geschwungen([(1.12, .86), (.85, .92), (.55, 1.03), (.30, 1.04), (.14, .98)])
        K = [(m + q * x, y) for x, y in K]
        g.sweep(mat, K if q < 0 else K[::-1], [(.05, z), (.05, z + .05), (.0, z + .08), (-.05, z + .05), (-.05, z)], w=w, plane='v', caps=True, **N0)
        g.scheibe(w, m + q * .20, .92, [(.10, z), (.10, z + .06), (.07, z + .08), (.045, z + .05), (0, z + .08)], 12, mat, **N0)
        x, zz = w.xz(m + q * .10, z + .05)
        g.lathe('Messing', (x, zz), [(0, -.66), (.035, -.62), (.02, -.55), (.035, -.48), (0, -.44)], 7, **N0)
    g.box(w, m - .045, m + .045, FUSS + .2, ys + ho - .02, z, z + .07, mat, faces='flr', **N0)
    g.box(w, m - b, m + b, FUSS + .2, FUSS + .42, z, z + .04, 'Eisen', faces='ft', **N0)


def portal(g, w, m, d):
    o = Op(m, 2.40, FUSS, 1.48, 'seg', .36)
    portaltor(g, w, m, d)
    C = [(m - 1.2, FUSS), (m - 1.2, 1.48)] + [(float(s), float(o.hi(s))) for s in np.linspace(m - 1.17, m + 1.17, 13)] + [(m + 1.2, 1.48), (m + 1.2, FUSS)]
    g.sweep(CR, C, [(.16, d), (.16, d + .06), (.02, d + .06), (0, d + .03), (0, d - .34)], w=w, plane='v', caps=True, **KP)
    r = .205
    ya, yb = -1.18, 1.98
    SA, SI = (2.42, .98), (1.52, .72)                              # äußere und innere Säulen (Abstand von der Mitte, vor der Wand)
    for q in (-1, 1):
        for s, t in (SA, SI):
            x = m + q * s
            g.sweep(CR, [(x - .34, d), (x - .34, d + t + .34), (x + .34, d + t + .34), (x + .34, d)], [(.05, FUSS), (.05, -1.32), (0, -1.28), (0, ya), (-.34, ya)], w=w, **KT)
            ionische_saeule(g, w, x, d + t, r, ya, yb)
            # Rücklage
            flaeche(g, w, x - .24, x + .24, ya, yb - .28, d, d + t - .30, KP, 'flr')
            g.sweep(CR, [(x - .24, d), (x - .24, d + t - .30), (x + .24, d + t - .30), (x + .24, d)], [(0, yb - .30), (.05, yb - .24), (.07, yb - .10), (.07, yb), (0, yb)], w=w, **KP)
        x0, x1 = sorted((m + q * 1.70, m + q * 2.24))
        flaeche(g, w, x0, x1, FUSS, yb, d, d + .45, KP, 'flr')
    # Gebälk: verkröpft um die Säulen, in der Mitte weit zurückgesetzt
    halb = [(2.80, 0), (2.80, SA[1] + .26), (2.06, SA[1] + .26), (2.06, .62), (1.86, .62), (1.86, SI[1] + .26), (1.20, SI[1] + .26), (1.20, .14)]
    for q in (-1, 1):
        P = [(m + q * a, d + b) for a, b in halb]
        P = P if q < 0 else P[::-1]
        g.sweep(CR, P, [(-.03, yb), (-.03, yb + .10), (.0, yb + .11), (.0, yb + .20), (.05, yb + .24), (.05, yb + .27), (-.01, yb + .29), (.03, yb + .36), (.04, yb + .44), (.03, yb + .52), (-.01, yb + .58)], w=w, **KP)
        g.poly(CR, [_r(w, a, yb, b) for a, b in P], n=(0, -1, 0), **KG)
    # Zwickelfeld über dem Tor mit Blattgehängen und Kragstein
    flaeche(g, w, m - 1.20, m + 1.20, 1.90, 2.56, d, d + .05, KP, 'f')
    for s in (m - .18, m + 1.18):
        figur(g, 'ta_wein', w, s, 2.50, d + .055, .90)
    figur(g, 'ta_konsole', w, m, 1.78, d + .05, 1.0)
    g.sweep(CR, [(m - .32, d), (m - .32, d + .62), (m + .32, d + .62), (m + .32, d)], [(-.10, 2.02), (-.06, 2.08), (-.14, 2.20), (-.06, 2.44), (.0, 2.52), (.0, 2.58)], w=w, **KP)
    glockenreihe(g, w, m, 2.10, 2.50, d + .58, False)
    # unterer Balkon
    L = [(2.92, .0), (2.92, SA[1] + .40), (2.12, SA[1] + .40), (1.90, SA[1] + .16), (1.55, SA[1] + .14), (1.15, SA[1] + .24), (.75, SA[1] + .38), (.34, SA[1] + .44)]
    P = [(m - a, d + b) for a, b in L] + [(m + a, d + b) for a, b in L[::-1]]
    g.sweep(CR, P, [(-.34, 2.56), (-.20, 2.60), (-.16, 2.66), (-.04, 2.70), (-.02, 2.80), (.02, 2.83), (.02, 2.90), (-.10, 2.94), (-.12, 3.02), (-.14, 3.10)], w=w, smooth=False, **KT)
    g.poly(CR, [_r(w, a, 2.565, b) for a, b in P], n=(0, -1, 0), **KG)
    # Belag 13 cm hinter der Vorderkante, dort endet das Gesims; bis zur Kante gezogen stand er frei über
    I = [(2.79, .0), (2.79, SA[1] + .27), (2.07, SA[1] + .27), (1.85, SA[1] + .03), (1.53, SA[1] + .01), (1.11, SA[1] + .11), (.71, SA[1] + .25), (.32, SA[1] + .31)]
    g.poly('Platten', [_r(w, a, 3.09, b) for a, b in [(m - a, d + b) for a, b in I] + [(m + a, d + b) for a, b in I[::-1]]], n=(0, 1, 0), **KT)
    B = [(1.98, .02), (1.98, SA[1] - .02), (1.50, SA[1] - .04), (1.10, SA[1] + .06), (.72, SA[1] + .18), (.30, SA[1] + .24)]
    durchbrochen(g, w, [(m - a, d + b) for a, b in B] + [(m + a, d + b) for a, b in B[::-1]], 3.10, 3.95)
    flaeche(g, w, m - .30, m + .30, 3.24, 3.82, d + SA[1] + .2, d + SA[1] + .28, KP)
    glockenreihe(g, w, m, 3.36, 3.80, d + SA[1] + .28, False)
    for q in (-1, 1):
        for a, b in ((1.50, SA[1] - .02), (1.98, SA[1] - .02)):
            flaeche(g, w, m + q * a - .10, m + q * a + .10, 3.24, 3.82, d + b - .16, d + b + .045, KP, 'flr')
            glockenreihe(g, w, m + q * a, 3.34, 3.78, d + b + .045, False)
        x = m + q * 2.50
        g.box(w, x - .26, x + .26, 3.09, 3.24, d + SA[1] - .20, d + SA[1] + .30, CR, faces='flrt', **KT)
        wx, wz = w.xz(x, d + SA[1] + .05)
        g.fig('ta_vase', wx, 3.24, wz, w.yaw(x) + q * .6, .98, CR)
    # erstes Obergeschoss: Pfeiler mit Kragsteinen, große Kartusche
    for q in (-1, 1):
        x = m + q * 1.58
        flaeche(g, w, x - .26, x + .26, 3.05, 6.40, d, d + .09, KP, 'flr')
        leiste(g, w, x - .30, x + .30, 6.36, 6.46, .16, d)
        flaeche(g, w, x - .24, x + .24, 6.46, 7.10, d, d + .14, KP, 'flr')
        figur(g, 'ta_konsole', w, x, 6.44, d + .12, .92)
        glockenreihe(g, w, x, 3.60, 6.30, d + .09, False)
        x = m + q * .84
        figur(g, 'ta_konsole', w, x, 6.46, d + .05, .84)
        flaeche(g, w, *sorted((m + q * 1.0, m + q * 1.16)), 3.10, 6.30, d, d + .05, KP, 'flr')
    leiste(g, w, m - 1.18, m + 1.18, 6.36, 6.46, .16, d + .04)
    figur(g, 'ta_kart_portal', w, m, 6.24, d + .10, .86)
    # oberer Balkon
    L = [(2.06, .0), (2.06, .42), (1.40, .42), (1.18, .52), (.98, .74), (.80, .84), (.30, .90)]
    P = [(m - a, d + b) for a, b in L] + [(m + a, d + b) for a, b in L[::-1]]
    g.sweep(CR, P, [(-.24, 7.04), (-.14, 7.08), (-.12, 7.16), (-.02, 7.20), (.0, 7.28), (.04, 7.31), (.04, 7.37), (-.08, 7.41), (-.10, 7.52)], w=w, smooth=False, **KT)
    g.poly(CR, [_r(w, a, 7.05, b) for a, b in P], n=(0, -1, 0), **KG)
    I = [(1.96, .0), (1.96, .32), (1.36, .32), (1.12, .43), (.92, .65), (.76, .74), (.29, .80)]
    g.poly('Platten', [_r(w, a, 7.51, b) for a, b in [(m - a, d + b) for a, b in I] + [(m + a, d + b) for a, b in I[::-1]]], n=(0, 1, 0), **KT)
    B = [(1.72, .02), (1.72, .26), (1.36, .26), (1.10, .38), (.90, .60), (.72, .70), (.28, .74)]
    durchbrochen(g, w, [(m - a, d + b) for a, b in B] + [(m + a, d + b) for a, b in B[::-1]], 7.51, 8.27, .11, .34)
    flaeche(g, w, m - .26, m + .26, 7.64, 8.15, d + .70, d + .78, KP)
    glockenreihe(g, w, m, 7.72, 8.12, d + .78, False)
    for q in (-1, 1):
        flaeche(g, w, m + q * 1.55 - .24, m + q * 1.55 + .24, 7.51, 8.27, d + .10, d + .30, KP, 'flrt')
        glockenreihe(g, w, m + q * 1.55, 7.70, 8.12, d + .30, False)


# ---------------------------------------------------------------- weiße Felder mit den Seitentüren
def feld_b(g, q):
    w, d = VF, 0.0
    X = sorted(A(q * a) for a in BX)
    s0, s1 = sorted((A(q * RIS), A(q * LB[0])))
    t = X[1]
    ops = []
    for s in X:
        for f in (0, 1, 2, 3):
            if s == t and f == 0:
                continue
            yy = (3.02, F1[1]) if s == t and f == 1 else None
            ops.append(glasfen(g, w, s, f, d, raum=4 if f == 0 else 3, yy=yy, fas=.05, vorn=.03, reihen=(4, 3) if yy else None))
            y0 = yy[0] if yy else GESCH[f][0]
            if not yy:
                g.sweep(CR, [(s - .74, d), (s + .74, d)], [(.03, y0 - .13), (.06, y0 - .08), (.11, y0 - .05), (.11, y0 - .012), (0, y0 + .005)], w=w, caps=True, **KP)
    tb = 1.02
    ops.append(Op(t, 2 * tb, FUSS, 1.78))
    waende(g, w, s0, s1, ops, d, (CR, CR, CR, CR), 16.70)
    # erhabene Putzfelder: Sturzfelder, Pfeiler und Brüstungen
    E = [s0 + .04] + [e for s in X for e in (s - .74, s + .74)] + [s1 - .04]
    for f, (y0, y1), u, v in ((1, F1, G1, G2 - .27), (2, F2, G2, G3 - .27), (3, F3, G3, 15.50)):
        for a, b in zip(E[::2], E[1::2]):
            if b - a > .20:
                feld(g, w, a + .04, b - .04, y0 + .02, y1 + .20, d)
                feld(g, w, a + .04, b - .04, u + .16, y0 - .22, d)
        for s in X:
            if f != 1 or s != t:
                feld(g, w, s - .66, s + .66, u + .16, y0 - .22, d)
            if v - y1 > .75:
                feld(g, w, s - .66, s + .66, y1 + .30, v - .12, d)
        for a, b in zip(E[::2], E[1::2]):
            if v - y1 > .75 and b - a > .20:
                feld(g, w, a + .04, b - .04, y1 + .30, v - .12, d)
    for a, b in ((s0 + .06, X[0] - .74), (X[2] + .74, s1 - .06)):
        if b - a > .2:
            feld(g, w, a, b, F0[0], F0[1] + .1, d)
    feld(g, w, s0 + .08, s1 - .08, 16.04, 16.52, d)
    # Tür mit Gewände, Kragsteinen und eisernem Balkon
    z = d - .32
    g.sweep(CR, [(t - tb, FUSS), (t - tb, 1.78), (t + tb, 1.78), (t + tb, FUSS)], [(.24, d), (.24, d + .06), (.10, d + .07), (.08, d + .045), (0, d + .045), (0, z)], w=w, plane='v', caps=True, **KP)
    if q > 0:
        tuer(g, w, t, 2 * tb, FUSS + .2, 1.78, z, 2, 3, 'TuerHolz')
    else:                                                          # östlich der verglaste Ladeneingang
        g.raum = 4
        g.panel(w, t - tb, t + tb, FUSS + .2, 1.78, [], z - .02, 'GlasHaus', **N0)
        g.raum = 0
        for x in (t - tb + .05, t - .03, t + tb - .11):
            g.box(w, x, x + .06, FUSS + .2, 1.78, z - .02, z + .05, HF, faces='flr', **N0)
        for y in (FUSS + .2, .82, 1.70):
            g.box(w, t - tb, t + tb, y, y + .08, z - .02, z + .05, HF, faces='ftb', **N0)
    leiste(g, w, t - 1.42, t + 1.42, 2.02, 2.20, .16, d)
    alt, g.grp = g.grp, 'nah'
    for i in range(9):
        x = t - 1.2 + 2.4 * i / 8
        g.box(w, x - .06, x + .06, 2.04, 2.16, d + .14, d + .20, CR, faces='flrtb', **KP)
    g.grp = alt
    R = [(t - 1.72, d), (t - 1.72, d + .98), (t + 1.72, d + .98), (t + 1.72, d)]
    g.sweep(CR, R, [(-.12, 2.60), (-.04, 2.66), (0, 2.72), (.03, 2.80), (.03, 2.90), (-.05, 2.93)], w=w, **KT)
    g.poly(CR, [_r(w, a, 2.61, b) for a, b in R], n=(0, -1, 0), **KG)
    g.poly('Platten', [_r(w, a, 2.925, b) for a, b in R], n=(0, 1, 0), **KT)
    for x in (t - 1.45, t + 1.45):
        ku.volutenkonsole(g, w, x, 2.04, 2.62, .20, .62, d, CR, KP)
    eisenbalkon(g, w, [(t - 1.64, d), (t - 1.64, d + .90), (t + 1.64, d + .90), (t + 1.64, d)], 2.93, 3.92)
    sockelband(g, w, s0, s1, d, [(t, tb + .24)])
    # Lisene zum Seitenfeld
    x0, x1 = sorted((A(q * LB[0]), A(q * LB[1])))
    g.rect(w, x0, x1, FUSS, 16.70, d, CR, **KW)
    for u, v in ((YS, G1 - .27), (G1 + .03, G2 - .27), (G2 + .03, G3 - .27), (G3 + .03, 15.50), (15.95, 16.62)):
        feld(g, w, x0 + .04, x1 - .04, u + .05, v - .05, d, .05)
    sockelband(g, w, x0, x1, d)


def eisenbalkon(g, w, P, y0, y1, mat='Eisen', r=.011):
    """schmiedeeisernes Gitter mit Ringen und Voluten entlang des Zugs P [(s, d)]"""
    vor, g.grp = g.grp, 'nah'
    W = [np.array(w.xz(*p)) for p in P]
    h = y1 - y0
    for a, b in zip(W, W[1:]):
        L = np.linalg.norm(b - a)
        t = (b - a) / L
        p = lambda s, y: (a[0] + t[0] * s, y0 + y, a[1] + t[1] * s)
        n = max(2, int(round(L / .36)))
        f = L / n
        for i in range(n + 1):
            g.tube(mat, [p(i * f, 0), p(i * f, h)], r * 1.1, 4, **N0)
        for i in range(n):
            c = (i + .5) * f
            K = [p(c + f * .40 * math.cos(u), h * .50 + h * .24 * math.sin(u)) for u in np.linspace(0, 2 * math.pi, 13)]
            g.tube(mat, K, r * .8, 4, **N0)
            for e in (-1, 1):
                S = [p(c + f * .26 * (1 - .7 * v) * math.cos(1.57 + e * 5.0 * v), h * (.5 + e * .36) + f * .24 * (1 - .7 * v) * math.sin(1.57 + e * 5.0 * v)) for v in np.linspace(0, 1, 9)]
                g.tube(mat, S, r * .7, 3, **N0)
            g.tube(mat, [p(c, h * .27), p(c, h * .73)], r * .8, 4, **N0)
    g.grp = vor
    W3 = lambda y: [(x[0], y, x[1]) for x in W]
    g.tube(mat, W3(y1), .024, 6, **N0)
    g.tube(mat, W3(y0 + .07), .014, 5, **N0)
    g.tube(mat, W3(y1 - .10), .011, 4, **N0)
    for x in W:
        g.tube(mat, [(x[0], y0, x[1]), (x[0], y1 + .02, x[1])], .020, 6, **N0)


# ---------------------------------------------------------------- gelbe Seitenfelder
def schuerze(g, w, s, y, d, tuch):
    """weiße Schürze unter der Sohlbank, in der Mittelachse mit Gehänge"""
    P = [(s - .74, y - .15), (s + .74, y - .15), (s + .74, y - .34), (s + .52, y - .34), (s + .46, y - .46), (s + .22, y - .46), (s, y - .58), (s - .22, y - .46), (s - .46, y - .46), (s - .52, y - .34), (s - .74, y - .34)]
    g.poly(CR, [_r(w, a, b, d + .035) for a, b in P], n=(w.n[0][0], 0, w.n[0][1]), **KP)
    g.sweep(CR, P[1:] + P[:1], [(0, d + .035), (0, d)], w=w, plane='v', **KP)
    if tuch:
        figur(g, 'ta_feston_b', w, s, y - .16, d + .035, 1.15)


def haube(g, w, s, y, d, br=1.72):
    """gerade Verdachung mit Muschel"""
    for q in (-1, 1):
        flaeche(g, w, s + q * .70 - .09, s + q * .70 + .09, y, y + .30, d, d + .08, KP, 'flr')
    leiste(g, w, s - br / 2, s + br / 2, y + .30, y + .52, .25, d, k=KG)
    g.box(w, s - br / 2, s + br / 2, y + .515, y + .53, d, d + .27, 'Zink', faces='flrt', **N0)
    figur(g, 'ta_muschel', w, s, y + .01, d + .02, 1.08)


def triglyph(g, w, s, d, y0=15.93, y1=16.64):
    flaeche(g, w, s - .15, s + .15, y0 + .16, y1, d, d + .07, KP, 'flrb')
    g.sweep(CR, [(s - .15, d), (s - .15, d + .07), (s + .15, d + .07), (s + .15, d)], [(0, y1 - .10), (.05, y1 - .06), (.12, y1 - .03), (.12, y1 + .04)], w=w, **KP)
    alt, g.grp = g.grp, 'nah'
    for i in (-1, 0, 1):
        g.box(w, s + i * .10 - .032, s + i * .10 + .032, y0 + .22, y1 - .14, d + .07, d + .095, CR, faces='flrtb', **KP)
        g.lathe(CR, w.xz(s + i * .10, d + .05), [(.012, y0 + .16), (.032, y0 + .05), (0, y0 + .04)], 6, **KP)
    g.grp = alt


def feld_c(g, q):
    w, d = VF, 0.0
    X = sorted(A(q * a) for a in CX)
    s0, s1 = sorted((A(q * LB[1]), A(q * LC[0])))
    ops = []
    for i, s in enumerate(X):
        for f in range(4):
            ops.append(rahmenfen(g, w, s, f, d, raum=4 if f == 0 else 3))
        haube_eg(g, w, s, d)
        for f in (1, 2):
            haube(g, w, s, GESCH[f][1] + .23, d)
            schuerze(g, w, s, GESCH[f][0], d, i == 1)
        schuerze(g, w, s, F3[0], d, i == 1)
        figur(g, 'ta_muschel', w, s, F3[1] + .23, d + .01, 1.15)
    waende(g, w, s0, s1, ops, d, (ORN, GB, GB, GB), 16.70)
    sockelband(g, w, s0, s1, d)
    for u, v in ((G1, G2 - .27), (G2, G3 - .27), (G3, 15.50)):
        linien(g, w, s0 + .10, s1 - .10, u + .14, v - .10, d, True, True)
    for i in range(5):
        triglyph(g, w, s0 + (s1 - s0) * (i + .5) / 5, d)
    # Lisene und Quaderecke
    x0, x1 = sorted((A(q * LC[0]), A(q * LC[1])))
    g.rect(w, x0, x1, FUSS, 16.70, d, CR, **KW)
    for u, v in ((YS, G1 - .27), (G1 + .03, G2 - .27), (G2 + .03, G3 - .27), (G3 + .03, 15.50)):
        flaeche(g, w, x0, x1, u, v, d, d + .05, KP, 'flr')
    triglyph(g, w, (x0 + x1) / 2, d)
    sockelband(g, w, x0, x1, d)
    e0, e1 = sorted((A(q * EQ), A(q * HB)))
    g.rect(w, e0, e1, FUSS, 16.70, d, GBN, **KF)
    eckquader(g, w, e0, e1, d, ecke=(q < 0, q > 0), mat=ORN)
    sockelband(g, w, e0, e1, d)
    kellerluke(g, w, (x0 + x1) / 2, d + .05)


# ---------------------------------------------------------------- Hofseiten des Hauptbaus
def westseite(g):
    """schlichte Seite zum Westhof, hinten ein gequaderter Streifen, an dem die Hofrundung ansetzt"""
    w, d = VW, 0.0
    ops = []
    for i, s in enumerate((3.05, 6.20, 9.20)):
        for f in range(4):
            if i == 2 and f == 1:                                  # gemaltes Blindfenster
                flaeche(g, w, s - .80, s + .80, F1[0], F1[1] + .23, d, d + .045, KP, 'flrtb')
                flaeche(g, w, s - .56, s + .56, F1[0] + .02, F1[1], d + .045, d + .05, KW, 'f', GB)
                continue
            ops.append(rahmenfen(g, w, s, f, d, ohren=False))
        facher(g, w, s, d)
    for f in range(4):
        ops.append(rahmenfen(g, w, 12.0, f, d, .95, ohren=False))
    waende(g, w, 0, w.L, ops, d)
    for y0, y1 in ((G1, G2 - .27), (G2, G3 - .27), (G3, 15.5)):
        for s in (3.05, 6.20, 9.20):
            linien(g, w, s - 1.32, s + 1.32, y0 + .02, y1 - .14, d)
    eckquader(g, w, 0, .70, d, ecke=(1, 0), mat=ORN)
    for a, b in ((10.75, 11.18), (12.82, w.L)):
        eckquader(g, w, a, b, d, mat=GBN)
    for x in (10.95, 11.45, 12.55, 13.10):
        figur(g, 'ta_konsole', w, x, 15.95, d, .86)
    sockelband(g, w, 0, w.L, d)
    wandlaterne(g, w, 1.55, 1.75)


def ostseite(g):
    """Seite zum Osthof: Prunkfeld mit geschweiften Verdachungen über Blindfeldern und Köpfen im Fries"""
    w, d = VO, 0.0
    S = lambda b: b + 12.89
    m, X = S(-8.30), [S(-10.46), S(-8.30), S(-6.12)]
    p0, p1 = S(-11.60), S(-4.75)
    ops = []
    for s, br in ((S(-12.33), .92), (m, BR), (S(-1.95), BR)):
        for f in range(4):
            if s == m and f == 0:
                continue
            ops.append(rahmenfen(g, w, s, f, d, br, fas=.20 if s != S(-12.33) else .10, ohren=s == m, bank=s != m))
    ops.append(Op(m, 1.24, FUSS, 1.10))
    waende(g, w, 0, w.L, ops, d, (GBN, GB, GB, GB), 16.70)
    # orangefarbenes Feld als aufgelegter Putzspiegel mit denselben Öffnungen
    for (u, v) in ((G1, G2), (G2, G3), (G3, 16.70)):
        O = [o for o in ops if o.c == m and o.y0 > u and o.top < v]
        lochwand(g, w, p0, p1, u, v, O, d=d + .012, mat=OR, **KW)
    dd = d + .012
    for f, (y0, y1), gu in ((1, F1, G1), (2, F2, G2), (3, F3, G3)):
        sohlgesims(g, w, p0 + .1, p1 - .1, X, y0 - .02, dd)
        bruestung(g, w, X, gu + .02, y0, dd, p0 + .1, p1 - .1, (), f)
        sturzband(g, w, X, p0, p1, y1 + .02, dd)
        for s in (X[0], X[2]):                                     # Blindfelder
            flaeche(g, w, s - .79, s + .79, y0, y1 + .23, dd, dd + .05, KP, 'flrtb')
            flaeche(g, w, s - .56, s + .56, y0 + .03, y1, dd + .05, dd + .055, KW, 'f', OR)
        for a, b in zip(X, X[1:]):
            c = (a + b) / 2
            feld(g, w, c - .20, c + .20, y0 + .10, y1 - .10, dd, .03)
            glockenreihe(g, w, c, y0 + .25, y1 - .25, dd + .03)
        for i, s in enumerate(X):
            yr = y1 + .21
            if f == 1:
                for e in (-1, 1):
                    riefenklotz(g, w, s + e * .69, yr, 6.72, .22, .10, dd)
                bogendach(g, w, s, .60, 6.95, 7.04, .22, dd, .32)
                figur(g, 'ta_kart', w, s, yr - .03, dd, .80)
            elif f == 2:
                if i == 1:
                    bogendach(g, w, s, .62, 11.12, 11.52, .24, dd, .28)
                else:
                    kielbogen(g, w, s, .74, 11.10, 11.68, .24, dd)
                for e in (-1, 1):
                    riefenklotz(g, w, s + e * .70, yr, 10.86, .22, .10, dd)
                figur(g, 'ta_kart' if i == 1 else 'ta_maske_a', w, s, yr - .03, dd, .92 if i != 1 else .80)
            else:
                figur(g, 'ta_ranke', w, s, yr, dd, .92)
    for i in range(7):
        figur(g, 'ta_kopfkons', w, p0 + .28 + (p1 - p0 - .56) * i / 6, 15.93, dd, .95)
    for i in range(6):
        figur(g, 'ta_frieztuch', w, p0 + .28 + (p1 - p0 - .56) * (i + .5) / 6, 16.58, dd + .03, .88)
    for x in (p0, p1):
        for u, v in ((G1 + .03, G2 - .27), (G2 + .03, G3 - .27), (G3 + .03, 15.5)):
            flaeche(g, w, x - .12, x + .12, u, v, d, d + .07, KP, 'flr')
    # Hoftür mit gerader Verdachung
    tuer(g, w, m, 1.24, FUSS + .2, 1.10, d - .22, 2, 3, 'TuerHolz')
    g.sweep(CR, [(m - .62, FUSS), (m - .62, 1.10), (m + .62, 1.10), (m + .62, FUSS)], [(.22, d), (.22, d + .06), (.09, d + .07), (0, d + .045), (0, d - .22)], w=w, plane='v', caps=True, **KP)
    leiste(g, w, m - 1.05, m + 1.05, 1.62, 1.86, .28, d, k=KG)
    figur(g, 'ta_muschel', w, m, 1.33, d + .02, .95)
    for s in (X[0], X[2]):
        flaeche(g, w, s - .62, s + .62, F0[0] - .5, F0[1] + .2, d, d + .04, KP, 'flrtb')
    for u, v in ((G1, G2 - .27), (G2, G3 - .27), (G3, 15.5)):
        linien(g, w, S(-4.45), S(-3.45), u + .14, v - .14, d, True, True)
        linien(g, w, S(-3.15), S(-.85), u + .14, v - .14, d, True, True)
    eckquader(g, w, w.L - .70, w.L, d, ecke=(0, 1), mat=ORN)
    sockelband(g, w, 0, w.L, d, [(m, .84)])
    wandlaterne(g, w, S(-1.0), 1.75)


# ---------------------------------------------------------------- Innenhof
def innenhof(g):
    """Rückseite zum Innenhof: viergeschossig, elf schlichte Achsen, in der Mitte die Durchfahrt vom Portal"""
    w = VS
    X = [16.5 + 2.95 * i for i in range(-5, 6)]
    ops = schlicht(g, w, 0, w.L, X, eg='fffff-fffff', felder=False)
    m = X[5]
    del ops
    # Durchfahrt: dunkles Glastor im weißen Rahmen vor der Wand
    g.box(w, m - 1.55, m + 1.55, FUSS, 2.30, 0, .10, CR, faces='flrt', **KP)
    g.raum = 4
    g.rect(w, m - 1.25, m + 1.25, FUSS + .2, 2.0, .115, 'GlasHaus', **N0)
    g.raum = 0
    for x in (-1.25, -.05, 1.15):
        g.box(w, m + x, m + x + .10, FUSS + .2, 2.0, .11, .17, HF, faces='flr', **N0)
    for y in (FUSS + .2, .9, 1.92):
        g.box(w, m - 1.25, m + 1.25, y, y + .09, .11, .17, HF, faces='ftb', **N0)
    zugsimse(g, [(16.1, -18.0), (-16.9, -18.0)], False)


# ---------------------------------------------------------------- Dach
def dach(g):
    mansarde(g, AUSSEN, [0, 1, 2], auf=False)
    mansarde(g, INNEN, [0], auf=False)
    k = 2.65
    walmdach(g, [(-HB + k, -k), (HB - k, -k), (HB - k, -15.35), (-HB + k, -15.35)], (-15.65, -9.0), (15.65, -9.0))
    for a in (-17.84, -12.84, 12.84, 17.84):
        gaube(g, VF, A(a), -.42, art='prunk')
    for a in (-5.21, 0, 5.21):
        gaube(g, VF, A(a), -.42, art='prunk', aufsatz='ta_strauss')
    gaube(g, VO, 12.89 - 8.30, -.42, art='prunk', aufsatz='ta_strauss', br=1.12)
    for s in (3.6, 9.4):
        gaube(g, VW, s, -.42)
    for s in (3.8, 10.2, 16.5, 22.8, 29.2):
        gaube(g, VS, s, -.42, art='prunk')
    for i in range(7):
        kamin(g, -14.7 + 4.9 * i, -9.0, 27.6, 30.55)


def gesimse(g):
    """Gurte, Architrav und Kranzgesims der Straßenfront und der Hofseiten"""
    P = [(-HB, -12.89), (-HB, 0), (-RIS, 0), (-RIS, RT), (RIS, RT), (RIS, 0), (HB, 0), (HB, -13.42)]
    for y in (G1, G2, G3):
        gurt(g, P, GURT(y), blech=y)
    gurt(g, P, ARCH, blech=YA)
    gurt(g, P, KRANZ)
    for q in (-1, 1):
        a = q * RIS
        w = W_((a, 0), (a, RT)) if q < 0 else W_((a, RT), (a, 0))
        g.rect(w, 0, w.L, FUSS, 16.70, 0, CR, **KW)


def kollision(g):
    g.kol([E_(-HB, 0), E_(HB, 0), E_(HB, -18), E_(-HB, -18)], -2.2, 17.4)
    m = A(0)
    g.kol([VF.xz(m - 2.8, 0), VF.xz(m + 2.8, 0), VF.xz(m + 2.8, RT + 1.3), VF.xz(m + 1.2, RT + 1.0), VF.xz(m - 1.2, RT + 1.0), VF.xz(m - 2.8, RT + 1.3)], 1.9, 3.9)
    for q in (-1, 1):
        g.kol([VF.xz(m + q * 1.2, 0), VF.xz(m + q * 2.8, 0), VF.xz(m + q * 2.8, RT + 1.35), VF.xz(m + q * 1.2, RT + 1.1)], -2.2, 1.9)


# Berichtigung der Höhen nach der amtlichen Befliegung: (Höhe im Bauplan, Verschiebung)
HOEHEN = [(-1.3, 0), (18.0, -.45), (23.8, -.95), (28.6, -1.2)]


@gehoben(HOEHEN)
def bau():
    g = Geo()
    risalit(g)
    for q in (-1, 1):
        feld_b(g, q)
        feld_c(g, q)
    westseite(g)
    ostseite(g)
    innenhof(g)
    gesimse(g)
    dach(g)
    for q in (-1, 1):
        fallrohr(g, VF, A(q * (RIS + .12)))
        fallrohr(g, VF, A(q * (HB - .30)), .05)
        wandlaterne(g, VF, A(q * 23.58), 1.75)
    kollision(g)
    return g


@gehoben(HOEHEN)
def strahler():
    """nachts liegt die Front zum Zwinger in warmem Streiflicht aus Bodenstrahlern"""
    return [((E_(a, 4.4)[0], -1.0, E_(a, 4.4)[1]), 420.0) for a in (-21, -14, -7, 0, 7, 14, 21)]
