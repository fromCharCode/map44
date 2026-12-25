"""Verwaltungsbau neben dem Landhaus (Landhausstraße 5 mit Seitenflügel zur Wilsdruffer Straße).

Steht in LoD2 teils unter derselben Kennung wie das Landhaus, der Seitenflügel dort fälschlich nur drei Meter hoch. Achsen und
Höhen der Gartenseite aus einem frontalen Foto, Straßen- und Rückseite sinngemäß weitergeführt.
"""
from landhauslib import *
from landhauslib import _r, OX as LX, OZ as LZ
from kanzleihaus import first

INFO = {"file": "landhaus_nachbar.glb", "x": 843.0, "z": 50.0, "y": 0.0, "yaw": 0.0, "teilhoehe": 30.0, "zelle": 24.0, "boden": .4,
        "notes": "Verwaltungsbau am Landhaus: Grundriss LoD2, Gartenseite, Rundturm und Mansarddach nach Foto."}
OX, OZ, OY = 843.0, 50.0, 0.0
PU, SG = 'PutzCreme', 'SteinHell'
NW, NP, NG, NS = dict(age=.22, ash=0), dict(age=.46, ash=0), dict(age=.60, ash=0), dict(age=.72, ash=1.0)
YE, YK = 18.70, 21.75                                              # Traufe, Dachknick
RV = .32                                                           # Vorsprung des Kopfbaus
ST = ((1.17, 3.62), (5.75, 8.45), (10.40, 13.15), (15.20, 17.32))  # Fenster der vier Geschosse
P0, P1, P2, P3, P4 = (-31.2, -17.92), (-45.87, -17.09), (-45.3, -10.37), (-50.03, -9.98), (-49.2, .57)
P5, P6, P7, P8 = (-48.71, .53), (-53.04, 18.88), (-59.27, 17.42), (-62.63, 31.72)
P9, P10, P11, P12, P13 = (-46.92, 35.21), (-43.55, 21.11), (-39.22, 2.98), (-34.92, -.34), (-31.15, -.61)
TM, TR_ = (-37.25, 1.35), 2.78                                     # Rundturm
ANSICHTEN = {
    'n41': ((845.0, 2.2, 88.5), (842, 9.5, 58), 72, (170, 45)), 'n42': ((852, 2.0, 82), (858, 11, 44), 66, (170, 45)), 'n18': ((872.5, 2.0, 98), (846, 10, 55), 60, (170, 45)),
    'turm': ((860, 12, 60), (858.5, 16.5, 42.5), 62, (170, 45)), 'nluft': ((850, 46, 100), (846, 12, 42), 48, (170, 48)), 'nstr': ((868, 2, 8), (858, 9, 22), 74, (60, 45)), 'nwest': ((800, 34, 20), (842, 10, 44), 52, (250, 45)),
}


def E(a, b):
    x, z = E_(a, b)
    return (x + LX - OX, z + LZ - OZ)


def H(a, b, y):
    x, z = E(a, b)
    return (x, y, z)


def fenster(g, w, s, br, yy, kind='rect', verd=False, feld=False, raum=0, reihen=(2, 2), gitter=False):
    y0, y1 = yy
    rise = .20 if kind == 'seg' else None
    o = ku.stock(g, w, s, br, y0, y1, 0, kind, rise, tief=.22, fas=.17, vorn=.035, spal=4, reihen=reihen, quer=y0 + (y1 - y0) * .60, raum=raum, rahmen=.06, holz=HF, mat=SG, kp=NP)
    if verd:
        b, h, aus = br + .72, y1 + .48, .24
        g.sweep(SG, [(s - b / 2, 0), (s + b / 2, 0)], [(0, h), (.05, h + .03), (.09, h + .09), (aus * .85, h + .11), (aus, h + .20), (aus, h + .24), (0, h + .29)], w=w, caps=True, **NG)
    if feld:
        ku_rahmen(g, w, s - br / 2 - .10, s + br / 2 + .10, y0 - 1.42, y0 - .30, 0, .06, .025, PU, NW)
    if gitter:
        gitter_(g, w, o, -.06, .16)
    return o


def fassade(g, w, X, br=1.18, sockel=True, tuer=None):
    """vier Geschosse mit Sandsteingewänden, Gurtgesimsen und Hauptgesims"""
    A = [[], [], [], []]
    for s in X:
        A[0].append(fenster(g, w, s, br, ST[0], 'seg', gitter=True))
        A[1].append(fenster(g, w, s, br, ST[1], reihen=(3, 2)))
        A[2].append(fenster(g, w, s, br, ST[2], verd=True, feld=True, reihen=(3, 2)))
        A[3].append(fenster(g, w, s, br, ST[3]))
    lochwand(g, w, 0, w.L, .92, 4.30, A[0], d=0, mat=PU, **NW)
    lochwand(g, w, 0, w.L, 4.30, 14.90, A[1] + A[2], d=0, mat=PU, **NW)
    lochwand(g, w, 0, w.L, 14.90, 18.05, A[3], d=0, mat=PU, **NW)
    g.rect(w, 0, w.L, FUSS - .2, .90, .07, STR, **NS)
    g.sweep(STR, [(0, 0), (w.L, 0)], [(.07, .899), (0, .97)], w=w, **NS)


GU1 = [(0, 4.18), (.05, 4.20), (.06, 4.32), (.13, 4.38), (.13, 4.52), (0, 4.58)]
GU2 = [(0, 14.74), (.05, 14.76), (.11, 14.83), (.12, 14.94), (0, 15.0)]
HG = [(0, 17.78), (.05, 17.80), (.06, 18.02), (.12, 18.06), (.22, 18.22), (.42, 18.26), (.43, 18.46), (.50, 18.54), (.56, 18.66), (0, 18.72)]
RI = [(.50, 18.66), (.62, 18.66), (.68, 18.72), (.69, 18.81), (.66, 18.81), (.62, 18.75), (.50, 18.75)]


def gesims(g, P):
    Q = [E(*p) for p in P]
    for pr in (GU1, GU2, HG):
        g.sweep(SG, Q, pr, caps=True, **NG)
    g.sweep('RohrBraun', Q, RI, caps=True, **N0)


def fallrohr(g, w, s):
    g.tube('RohrBraun', [_r(w, s, 18.7, .56), _r(w, s, 18.0, .46), _r(w, s, 17.5, .14), _r(w, s, .3, .14)], .06, 7, **N0)


def gaube_n(g, w, s, d=-.42, y0=19.45):
    """Steingaube mit geschweiftem Spitzgiebel"""
    br, h, b = .92, 1.30, .68
    yb = y0 + .16
    o = Op(s, br, yb, yb + h - .10, 'seg', .10)
    g.fenster(w, o, .12, d=d, frame=[(.07, 0), (.07, .03), (0, .02)], mat=SG, cols=2, rows=1, bar=.04, rahmen=.05, glas='GlasHaus', holz=HF, **NP)
    ku.verglast(g, w, o, d - .10, 4, [yb + h * .30], yb + h * .60, .025, HF)
    S = np.linspace(s - b, s + b, 11)
    t = np.minimum(1, np.abs(S - s) / b)
    Hh = yb + h + .10 + .46 * (1 - t) ** 1.25
    ku._stirn(g, w, s, d, o, (S, Hh), y0 - .15, NP, SG)
    for q in (-1, 1):
        x, yo = s + q * b, float(Hh[0])
        g.poly(SG, [_r(w, x, y0 - .15, d), _r(w, x, yo, d), _r(w, x, yo, d - 1.25), _r(w, x, y0 - .15, d - .35)], n=(w.t[0][0] * q, 0, w.t[0][1] * q), **NP)
    ku._haube(g, w, s, d, S, Hh, 1.9, .10, 'Biber', SG, NG)


def versetzt(Q, d):
    """Ring Q (a, b) um d[i] je Seite i nach innen versetzt; Seite i läuft von Q[i] nach Q[i + 1]"""
    Q = [np.array(q, float) for q in Q]
    n = len(Q)
    M = sum(Q) / n
    G_l = []
    for i in range(n):
        t = Q[(i + 1) % n] - Q[i]
        t = t / np.linalg.norm(t)
        m = np.array([-t[1], t[0]])
        m = m if m @ (M - Q[i]) > 0 else -m
        G_l.append((Q[i] + m * d[i], t))
    out = []
    for i in range(n):
        (p, t), (q, u) = G_l[i - 1], G_l[i]
        k = np.linalg.solve(np.array([t, -u]).T, q - p)
        out.append(tuple(p + t * k[0]))
    return out


def mdach(g, Q, offen, F, yf, tiefer=()):
    """Mansarddach über einem Viereck; offen = Seiten ohne Dachfläche (stoßen an Nachbardächer), F = zwei Firstpunkte: F[0] über Seite 3-0, F[1] über Seite 1-2.
    tiefer = offene Seiten vor einem zurückweichenden Mansarddach: die Flächen laufen dort je Höhe so weit weiter, dass kein Keil offen bleibt"""
    e = [0 if i in offen else 1 for i in range(4)]
    R = [([-.54 * k for k in e], 18.74), ([-.05 * k for k in e], 19.05), ([.42 * k for k in e], 19.75), ([1.45 * k for k in e], YK)]
    K = [(versetzt(Q, [-(m + .2) if i in tiefer and m > 0 else v for i, v in enumerate(d)]), y) for (d, y), m in zip(R, (-.54, -.05, .42, 1.45))]
    # Untersicht: Wo die Traufe über einen Rücksprung der Fassade hinwegläuft, sähe man von unten in den Dachraum
    g.poly(SG, [H(*p, 18.735) for p in K[0][0]], n=(0, -1, 0), **NG)
    for (p, y), (q, z) in zip(K, K[1:]):
        for i in range(4):
            if i not in offen:
                patch(g, H(*p[i], y), H(*p[(i + 1) % 4], y), H(*q[i], z), H(*q[(i + 1) % 4], z), m=1 if z < 20 else 2, alt=.36)
        for i in range(4):
            if i not in offen and (i - 1) % 4 not in offen:
                first(g, H(*p[i], y + .02), H(*q[i], z + .02))
    k = K[-1][0]
    for i in range(4):
        if i not in offen:                                         # schmales Gesims am Knick
            a, b = k[i], k[(i + 1) % 4]
            w = Wand([E(*a), E(*b)])
            m = np.array(E(*np.mean(np.array(Q), 0)))
            if (m - np.array(E(*a))) @ w.n[0] > 0:
                a, b = b, a
            g.sweep(SG, [E(*a), E(*b)], [(-.05, YK - .08), (.06, YK - .04), (.08, YK + .08), (.18, YK + .16), (.20, YK + .28), (-.22, YK + .36)], caps=True, **NP)
    o = versetzt(k, [.16 * x for x in e])
    yo = YK + .30
    f = [H(*F[0], yf), H(*F[1], yf)]
    pts = [H(*p, yo) for p in o]
    T = ((0, 1, f[0], f[1]), (1, 2, f[1], f[1]), (2, 3, f[1], f[0]), (3, 0, f[0], f[0]))
    for i, (a, b, u, v) in enumerate(T):
        if i not in offen:
            patch(g, pts[a], pts[b], u, v, m=4, alt=.36)
            fang(g, H(*versetzt(o, [.25 * x for x in e])[a], yo + .2), H(*versetzt(o, [.25 * x for x in e])[b], yo + .2))
    first(g, *[(p[0], p[1] + .02, p[2]) for p in f])
    for i, u in ((0, f[0]), (1, f[1]), (2, f[1]), (3, f[0])):
        if i not in offen and (i - 1) % 4 not in offen:
            first(g, (pts[i][0], pts[i][1] + .02, pts[i][2]), (u[0], u[1] + .02, u[2]))


def waende(g):
    # Seitenflügel zum Garten: acht Achsen
    w = Wand([E(*P10), E(*P11)])
    X = [1.22 + 2.07 * i for i in range(8)]
    fassade(g, w, X)
    fallrohr(g, w, .14)
    fallrohr(g, w, 16.95)
    for i in range(1, 7):
        gaube_n(g, w, 1.22 + 2.07 * i)
    # Kopfbau: fünf Achsen zum Garten, sechs zur Wilsdruffer Straße
    v = np.array(E(*P9)) - np.array(E(*P10))
    v = v / np.linalg.norm(v)
    m = np.array([v[1], -v[0]])                                    # nach außen (Garten)
    if (np.array(E(-30, 28)) - np.array(E(*P10))) @ m < 0:
        m = -m
    k0, k1 = np.array(E(*P10)) + m * RV, np.array(E(*P9)) + m * RV
    o = Wand([tuple(k1), tuple(k0)])
    fassade(g, o, [1.55 + 2.85 * i for i in range(5)], 1.30)
    fallrohr(g, o, .16)
    fallrohr(g, o, o.L - .16)
    for i in range(5):
        gaube_n(g, o, 1.55 + 2.85 * i)
    r = Wand([tuple(k0), E(*P10)])
    g.rect(r, 0, r.L, FUSS, 18.1, 0, PU, **NW)
    c = Wand([E(*P8), tuple(k1)])
    n = 6
    fassade(g, c, [c.L * (i + .5) / n for i in range(n)], 1.24)
    for i in range(1, n - 1):
        gaube_n(g, c, c.L * (i + .5) / n)
    # Rückseiten zum Hof
    for a, b, n in ((P7, P8, 5), (P6, P7, 2), (P5, P6, 7), (P3, P4, 4), (P2, P3, 1), (P1, P2, 2)):
        h = Wand([E(*a), E(*b)])
        fassade(g, h, [h.L * (i + .5) / n for i in range(n)], 1.10)
    h = Wand([E(*P4), E(*P5)])                                     # kurzer Versatz zwischen den beiden Hoffronten
    g.rect(h, 0, h.L, FUSS, 18.1, 0, PU, **NW)
    # Landhausstraße: sechs Achsen
    s = Wand([E(*P0), E(*P1)])
    fassade(g, s, [s.L * (i + .5) / 6 for i in range(6)], 1.22)
    for i in range(6):
        gaube_n(g, s, s.L * (i + .5) / 6)
    fallrohr(g, s, s.L - .15)
    # zwei Achsen zwischen Rundturm und Landhaus
    z = Wand([E(*P12), E(*P13)])
    fassade(g, z, [1.02, 2.90], 1.12)
    gesims(g, [tuple(ab_(k1)), tuple(ab_(k0)), P10, P11])
    gesims(g, [P4, P5, P6, P7, P8, tuple(ab_(k1))])
    gesims(g, [P0, P1, P2, P3, P4])
    gesims(g, [P12, (-31.22, -.605)])


def ab_(p):
    """Weltpunkt des Moduls zurück in Haus-Koordinaten"""
    d = np.array(p) + (OX - LX, OZ - LZ) - O_
    return float(d @ T_), float(d @ G_)


def rundturm(g):
    """runder Treppenturm in der Hofecke mit Kartusche, eingezogenem Rundgeschoss und Kupferhaube"""
    a0 = math.atan2(P11[1] - TM[1], P11[0] - TM[0]) + .06          # Anschluss an die Flucht des Seitenflügels
    a1 = math.atan2(P12[1] - TM[1], P12[0] - TM[0]) - .05
    A = np.linspace(a0, a1, 19)
    w = Wand([E(TM[0] + TR_ * math.cos(a), TM[1] + TR_ * math.sin(a)) for a in A], True, .4)
    v = Wand([w.xz(w.L, 0), E(*P12)])                              # Reststück bis zur Ecke des Verbindungsbaus
    g.rect(v, 0, v.L, FUSS, 18.1, 0, PU, **NW)
    m = w.L / 2
    br, y1 = 1.55, 2.62
    t = Op(m, br, FUSS, y1, 'seg', .28)
    g.fenster(w, t, .35, frame=[(.26, 0), (.26, .06), (.18, .09), (.10, .05), (0, .04)], mat=SG, glas=None, holz=None, **NP)
    ss = t.ss(.3)
    g.between(w, ss, np.full(len(ss), .30), t.hi(ss), -.33, 'TuerDunkel', **N0)
    g.box(w, m - .04, m + .04, .30, t.top - .02, -.33, -.27, 'TuerDunkel', faces='flr', **N0)
    for q in (-1, 1):
        a, b = sorted((m + q * .10, m + q * (br / 2 - .08)))
        for u, v in ((.42, 1.15), (1.28, 2.40)):
            ku_rahmen(g, w, a, b, u, v, -.33, .05, .035, 'TuerDunkel', N0)
    g.box(w, m - 1.1, m + 1.1, FUSS, .30, -.35, .55, 'Granit', faces='ftlr', **N0)
    o1 = fenster(g, w, m, br, (8.55, 11.45), reihen=(3, 2))
    o2 = fenster(g, w, m, br, (12.75, 15.95), reihen=(3, 2))
    lochwand(g, w, 0, w.L, .92, 8.0, [ab(t, .92)], d=0, mat=PU, **NW)
    lochwand(g, w, 0, w.L, 8.0, 18.05, [o1, o2], d=0, mat=PU, **NW)
    for a, b in ((0, t.a - .26), (t.b + .26, w.L)):
        g.rect(w, a, b, FUSS - .2, .92, .07, STR, **NS)
    P = [E(TM[0] + TR_ * math.cos(a), TM[1] + TR_ * math.sin(a)) for a in A]
    for pr in (GU1, HG):
        g.sweep(SG, P, pr, **NG)
    # Kartusche unter geschwungener Verdachung
    X = np.linspace(-1.12, 1.12, 15)
    Y = 16.72 + .98 * np.cos(X / 1.12 * math.pi / 2) ** .8
    Y[0], Y[-1] = 16.72, 16.72
    S = [(m - 1.34, 16.72)] + [(m + float(x), float(y)) for x, y in zip(X, Y)] + [(m + 1.34, 16.72)]
    g.sweep(SG, S, [(0, 0), (0, .26), (-.05, .26), (-.08, .18), (-.14, .16), (-.17, .06), (-.19, 0)], w=w, plane='v', caps=True, **NG)
    g.scheibe(w, m, 16.92, [(.40, .02), (.38, .10), (.30, .13), (.26, .09), (.20, .14), (0, .18)], 16, SG, sq=(1, 1.15), **NP)
    for q in (-1, 1):                                              # Blattwerk und Voluten neben dem Schild
        g.scheibe(w, m + q * .62, 16.74, [(.17, .0), (.17, .09), (.11, .12), (.06, .08), (0, .12)], 11, SG, **NP)
        for dx, dy, l in ((.45, .42, .34), (.78, .02, .40), (.40, -.36, .36), (.95, -.10, .30)):
            x, z = w.xz(m + q * dx, .05)
            tt = np.array(w.xz(m + q * dx + .05, 0)) - np.array(w.xz(m + q * dx - .05, 0))
            tt = tt / np.linalg.norm(tt)
            r = np.array([tt[0] * q * .8, dy + .2, tt[1] * q * .8])
            n = np.array([-tt[1], 0, tt[0]])
            g.leaf((x, 16.90 + dy, z), tuple(n), tuple(r / np.linalg.norm(r)), l, .20, .08, SG, nu=3, nv=4, **NP)
    # Rundgeschoss, etwas eingezogen
    c = E(*TM)
    rr = 2.42
    B = np.linspace(a0 - .5, a1 + .5, 25)
    u = Wand([E(TM[0] + rr * math.cos(a), TM[1] + rr * math.sin(a)) for a in B], True, .4)
    mm = u.L / 2
    ff = [fenster(g, u, mm + q * .56, .92, (19.42, 21.02)) for q in (-1, 1)]
    lochwand(g, u, 0, u.L, 18.6, 21.35, ff, d=0, mat=PU, **NW)
    h = Wand([E(TM[0] + rr * math.cos(a), TM[1] + rr * math.sin(a)) for a in np.linspace(a1 + .5, a0 - .5 - 2 * math.pi, 17)], True, .8)      # Winkel laufen rückwärts, sonst stand die Rückwand verkehrt vor den Fenstern
    g.rect(h, 0, h.L, 18.9, 21.35, 0, PU, **NW)                    # Rückseite über den Dächern
    g.lathe('Biber', c, [(TR_ + .52, 18.74), (TR_ + .10, 18.95), (rr - .02, 19.12)], 30, age=.4, ash=1.0)
    g.lathe(SG, c, [(rr, 21.20), (rr + .06, 21.24), (rr + .10, 21.36), (rr + .24, 21.42), (rr + .27, 21.56), (rr + .10, 21.62)], 36, **NG)
    T = np.linspace(0, math.pi / 2, 12)
    g.lathe('Kupfer', c, [(rr + .30, 21.55), (rr + .30, 21.61), (rr + .10, 21.66), (rr + .08, 21.86)] + [((rr + .06) * math.cos(a) ** .92 if a < 1.55 else 0, 21.90 + 1.95 * math.sin(a)) for a in T], 36, age=.30, ash=0)
    for i in range(18):                                            # Rippen der Haube
        a = 2 * math.pi * i / 18
        g.tube('Kupfer', [(c[0] + (rr + .075) * math.cos(b) ** .92 * math.cos(a), 21.91 + 1.955 * math.sin(b), c[1] + (rr + .075) * math.cos(b) ** .92 * math.sin(a)) for b in np.linspace(0, 1.45, 9)], .028, 5, **N0)
    g.lathe('Kupfer', c, [(.34, 23.78), (.30, 23.92), (.12, 24.0), (.10, 24.16)], 12, **N0)
    g.lathe('Gold', c, [(.07, 24.14), (.10, 24.22), (.22, 24.32), (.27, 24.48), (.22, 24.64), (.08, 24.74), (.05, 24.88), (.09, 24.94), (0, 25.06)], 14, **N0)


def daecher(g):
    # Seitenflügel: Traufen nach Osten und Westen, Enden stoßen an die Nachbardächer
    o0 = np.array(P11) + (np.array(P11) - np.array(P10)) / 18.64 * 7.4
    w0 = np.array(P5) + (np.array(P5) - np.array(P6)) / 18.85 * 9.0
    m0, m1 = (o0 + w0) / 2, (np.array(P10) + np.array(P6)) / 2
    rich = (m1 - m0) / np.linalg.norm(m1 - m0)
    mdach(g, [tuple(o0), P10, P6, tuple(w0)], (1, 3), (tuple(m0), tuple(m1 + rich * 4.6)), 23.95, (1,))
    k1 = np.array(P9) - np.array(P10)
    q = np.array([k1[1], -k1[0]]) / np.linalg.norm(k1) * RV
    q = q if q[0] > 0 else -q
    mdach(g, [tuple(np.array(P10) + q), tuple(np.array(P9) + q), P8, P7], (), ((-52.6, 24.3), (-53.6, 28.5)), 25.27)
    # Block an der Landhausstraße
    mdach(g, [(-27.0, -18.15), P1, (-49.6, .1), (-27.0, -.90)], (3,), ((-27.0, -9.2), (-41.5, -8.9)), 25.6)
    mdach(g, [(-44.0, -10.45), P3, P4, (-43.0, .45)], (3,), ((-41.0, -4.7), (-46.4, -4.8)), 24.4)
    # Dachflächenfenster neben dem Rundturm
    z = Wand([E(*P12), E(*P13)])
    for s in (1.0, 1.75, 2.9):
        for y in (20.35,):
            d0, d1 = -.42 - (y - 19.75) * .515, -.42 - (y + .75 - 19.75) * .515
            g.poly('GlasDach', [_r(z, s - .28, y, d0 + .06), _r(z, s + .28, y, d0 + .06), _r(z, s + .28, y + .75, d1 + .06), _r(z, s - .28, y + .75, d1 + .06)], n=(z.n[0][0] * .89, .46, z.n[0][1] * .89), **N0)
            for a, b in (((s - .31, y - .03), (s + .31, y - .03)), ((s - .31, y + .78), (s + .31, y + .78)), ((s - .31, y - .03), (s - .31, y + .78)), ((s + .31, y - .03), (s + .31, y + .78))):
                f = lambda yy: -.42 - (yy - 19.75) * .515 + .05
                balken_(g, _r(z, a[0], a[1], f(a[1])), _r(z, b[0], b[1], f(b[1])))
    for a, b, y in ((-52.6, 22.0, 25.0), (-47.2, 8.0, 23.6), (-39.0, -9.6, 25.3)):      # Schornsteine
        c = E(a, b)
        ring = lambda e: [(c[0] - e - .25, c[1] - e), (c[0] + e + .25, c[1] - e), (c[0] + e + .25, c[1] + e), (c[0] - e - .25, c[1] + e)]
        R = ring(.32)
        R = R if flaeche2(R) < 0 else R[::-1]
        g.sweep('Ziegel', R, [(0, y - 1.6), (0, y + .95), (.05, y + .97), (.05, y + 1.10), (0, y + 1.12)], closed=True, age=.55, ash=1)
        g.poly('Eisen', [(p[0], y + 1.11, p[1]) for p in R], n=(0, 1, 0), **N0)


def balken_(g, a, b):
    g.tube('EisenHell', [a, b], .035, 4, **N0)


def treppenhaus(g):
    """kleiner runder Anbau an der Südwestecke"""
    Q = [(-61.53, 27.04), (-62.13, 26.97), (-62.68, 27.1), (-63.21, 27.47), (-63.52, 27.93), (-64.37, 31.14), (-64.21, 31.37), (-62.63, 31.72)]
    R = [E(*p) for p in Q]
    M = np.mean(np.array(R), 0)
    w = Wand(R)
    if (M - np.array(R[2])) @ w.n[2] > 0:
        R = R[::-1]
        w = Wand(R)
    g.rect(w, 0, w.L, FUSS - .2, 14.1, 0, PU, **NW)
    g.sweep(SG, R, [(0, 13.8), (.06, 13.85), (.18, 14.05), (.20, 14.2), (0, 14.26)], caps=True, **NG)
    s = H(-62.1, 29.4, 16.6)
    for a, b in zip(R, R[1:] + R[:1]):                             # auch die Seite zum Haus, sonst sieht man ins Dach
        n = np.cross(np.array([b[0] - a[0], 0, b[1] - a[1]]), np.array([s[0] - a[0], s[1] - 14.2, s[2] - a[1]]))
        n = n / max(1e-9, np.linalg.norm(n))
        n = n if n[1] > 0 else -n
        g.poly('Biber', [(a[0], 14.2, a[1]), (b[0], 14.2, b[1]), s], n=tuple(n), age=.4, ash=1)


def kollision(g):
    K = [P0, P1, P2, P3, P4, P5, P6, P7, P8, P9, P10, P11, (-38.2, 3.95), (-36.6, 4.05), (-35.0, 3.0), (-34.55, 1.3), P12, P13]
    g.kol([E(*p) for p in K], -.5, 18.7)
    g.kol([E(*p) for p in (P5, P6, P10, (-38.5, 0))], 18.7, 23.5)
    g.kol([E(*p) for p in ((-58.2, 18.8), (-61.2, 30.6), (-48.2, 33.6), (-45.0, 22.0))], 18.7, 23.0)
    g.kol([E(*p) for p in ((-32, -16.4), (-44.5, -15.6), (-47.8, -1), (-32, -2))], 18.7, 23.5)


TEILE = (waende, rundturm, daecher, treppenhaus, kollision)


def bau():
    g = Geo()
    for f in TEILE:
        f(g)
    return g
