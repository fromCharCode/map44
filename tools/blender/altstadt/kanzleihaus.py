"""Kanzleihaus im Stallhof (Haus der Kathedrale) mit Terrasse, Treppentürmen und Lichthof.

Grundriss LoD2 (eine Kennung für den ganzen Bau). Höhen und Achsen aus entzerrten Fotos aller Seiten, geeicht an der Arkade des
Langen Gangs. Die LoD2-Traufe (16,4 m) ist gegenüber den Fotos 2,5 m zu hoch, First und Türme stimmen.

Aufbau: Ost- und Westblock mit Firsten quer zur Kanzleigasse, dazwischen der Südflügel; an den Ecken je zwei Giebel über Eck.
s läuft je Seite von links nach rechts, von außen gesehen; d nach außen; y Meter über der Spielnull.
"""
import math
import numpy as np
import lmlib
from lmlib import *
from stadtlib import *
from akademielib import schrift
from sgraffito import FELD, N as BILDER

OX, OZ, OY = 570.0, -235.0, .30            # Laserscan-First, Straßen und Hof liegen übereinstimmend 0,3 m über dem Bezugsmaß der Fotos
INFO = {"file": "kanzleihaus.glb", "x": OX, "z": OZ, "y": OY, "yaw": 0.0, "teilhoehe": 30.0, "zelle": 24.0, "boden": -.6,
        "notes": "Kanzleihaus mit Stallhofterrasse: Grundriss LoD2, Höhen und Achsen aus entzerrten Fotos."}
E_ = lambda x, z: (x - OX, z - OZ)
A, C, K1, K3, K4 = E_(534.5, -237.0), E_(582.0, -216.1), E_(590.8, -235.0), E_(577.8, -243.9), E_(573.1, -232.7)
NW, HN, HW = E_(542.3, -254.7), E_(559.6, -255.8), E_(553.2, -241.4)
S_, O_, N_ = Wand([A, C]), Wand([C, K1]), Wand([K1, K3])          # Kanzleigasse, Stallhof, Terrasse
W_, H_, F_ = Wand([NW, A]), Wand([K3, K4]), Wand([K4, HW])        # Schloßstraße, Hofseite des Ostblocks, Hofseite des Südflügels
G_ = Wand([E_(554.7, -245.1), HN])                                # Hofgiebel des Westblocks
TC, TW = E_(593.6, -234.8), E_(556.3, -260.6)
T_ = Wand([TC, TW])                                               # Terrassenmauer
Q_ = Wand([O_.xz(17.0, 2.60), TC])                                # ihre Stirnseite
L_ = Wand([HN, E_(577.4, -243.1)])                                # Terrasse zum Lichthof
FUSS = -1.9
E0, KU, KO, FI, FS, FZ = 14.0, 17.55, 18.95, 23.5, 23.3, 23.1     # Traufe, Giebelkranz, obere Traufe, Firste
TB = 9.08                                                         # Terrassenbelag
WS, SH, DK, GR = 'PutzWeiss', 'SteinHell', 'PutzDunkel', 'PutzGrau'
KW, ST, SW, KD = dict(age=.24, ash=0), dict(age=.30, ash=0), dict(age=.20, ash=0), dict(age=.35, ash=0)
TH = .42                                                          # Stärke der Giebelscheiben
ANSICHTEN = {
    'plan': ((565, 95, -232), (565, 0, -236), 42, (120, 50)),
    'stallhof': ((630, 1.6, -224), (591, 8.5, -234), 62, (150, 42)), 'terrasse': ((571, 1.6, -268.5), (583, 7, -244), 78, (120, 45)),
    'giebel_n': ((588, 10, -262), (584, 18, -240), 60, (60, 40)), 'giebel_o': ((612, 14, -214), (588, 18, -222), 48, (150, 40)),
    'turm': ((603, 1.6, -226), (590, 6.5, -231.5), 66, (150, 42)), 'gasse': ((566, 30, -178), (558, 9, -226), 62, (200, 42)),
    'gasse_nah': ((556, 1.6, -221.5), (545, 7, -231), 80, (200, 42)), 'schloss': ((522, 1.6, -254), (537, 9, -247), 84, (250, 40)),
    'portal': ((529.5, .6, -254), (540, 1.8, -250.5), 60, (250, 40)), 'hof': ((573, 13, -262), (566, 13, -236), 74, (60, 45)),
    'kopf_o': ((598, 17, -217), (585, 19.5, -220), 56, (150, 40)), 'dachhof': ((566, 24, -262), (569, 19, -233), 60, (60, 45)),
    'luft': ((600, 62, -292), (567, 10, -236), 48, (120, 45)), 'mauer': ((588, 1.6, -249), (584, 5, -241), 76, (60, 42)),
}


# ---------- Fenster
def paar(g, w, a, b, y0, y1, n=2, d=0.0, mat='Stone', dep=.20, teil=3, holz='Rahmen', oben=.24, k=ST):
    """Gewände a bis b aus Sandstein mit n Lichtern, umlaufendem Profil und Sohlbank. Gibt die Öffnung für die Wandfläche zurück"""
    jb, mi = .26, .34
    lb = (b - a - 2 * jb - (n - 1) * mi) / n
    e, ops = d + .035, []
    for i in range(n):
        c = a + jb + lb / 2 + i * (lb + mi)
        o = Op(c, lb, y0 + .11, y1 - oben)
        g.fenster(w, o, dep, d=e, frame=[(.05, 0), (0, -.05)], mat=mat, cols=2, rows=1, bar=.040, rahmen=.065, holz=holz, **k)
        zz = e - dep + .02
        if teil == 3:                                              # Kämpfer unter dem Oberlicht, eine Sprosse je Flügel darunter
            h = o.y1 - o.y0
            g.box(w, o.a, o.b, o.y0 + h * .66, o.y0 + h * .66 + .085, zz, zz + .075, holz, faces='ftb', **N0)
            g.box(w, o.a, o.b, o.y0 + h * .35, o.y0 + h * .35 + .028, zz, zz + .04, holz, faces='ftb', **N0)
        elif teil == 2:
            g.box(w, o.a, o.b, (o.y0 + o.y1) / 2 - .015, (o.y0 + o.y1) / 2 + .015, zz, zz + .04, holz, faces='ftb', **N0)
        ops.append(Op(c, lb + .10, o.y0, o.y1 + .05))
    g.panel(w, a, b, y0 + .11, y1, ops, e, mat, **k)
    cn = [(a, y0), (a, y1), (b, y1), (b, y0)]
    g.sweep(mat, cn, [(0, d), (0, d + .075), (-.045, d + .085), (-.075, d + .055), (-.10, e)], w=w, plane='v', caps=True, **k)
    g.box(w, a - .05, b + .05, y0, y0 + .11, d, d + .13, mat, faces='flrtb', age=k['age'] + .2, ash=0)
    return Op((a + b) / 2, b - a, y0, y1)


def netz(g, w, o, d, step=.17, neig=1.55, mat='Eisen'):
    """Rautengitter vor einer Öffnung, auf deren Umriss beschnitten"""
    alt, g.grp = g.grp, 'nah'
    V, F = [], []
    b, h = o.w / 2, o.top - o.y0
    for q in (-1, 1):
        n = int((o.w * neig + h) / (step * neig)) + 1
        for i in range(1, n):
            s = np.linspace(o.a, o.b, 41)
            y = o.top + ((s - o.a if q > 0 else o.b - s) - i * step) * neig
            ok = (y > o.y0 + .02) & (y < o.hi(s) - .02)
            if ok.sum() < 2:
                continue
            j = np.nonzero(ok)[0]
            p0, p1 = (s[j[0]], y[j[0]]), (s[j[-1]], y[j[-1]])
            l = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
            nx, ny = -(p1[1] - p0[1]) / l * .006, (p1[0] - p0[0]) / l * .006
            c = len(V)
            V += [(p0[0] - nx, p0[1] - ny), (p1[0] - nx, p1[1] - ny), (p1[0] + nx, p1[1] + ny), (p0[0] + nx, p0[1] + ny)]
            F += [(c, c + 1, c + 2), (c, c + 2, c + 3)]
    P = np.array(V)
    X, N = w.map(P[:, 0], P[:, 1], np.full(len(P), d), np.tile([0, 0, 1.0], (len(P), 1)))
    g.add(mat, X, N, P, F, **N0)
    g.grp = alt


def bogenfenster(g, w, c, br, y0, ka, rand, dep=.34, mat='Stone', holz='Rahmen', tuer_=False, k=ST):
    """glatt gerahmter Rundbogen der Schloßstraße: Schaufenster oder Ladentür"""
    o = Op(c, br, y0, ka, 'arch')
    g.fenster(w, o, dep, frame=[(rand, 0), (rand, .05), (.05, .06), (0, .01)], mat=mat, cols=2 if tuer_ else 1, rows=1, bar=.07, rahmen=.09, holz=holz, **k)
    z = -dep + .02
    for y in ((ka - .1,) if not tuer_ else (ka - .15, y0 + .55)):
        g.box(w, o.a, o.b, y - .04, y + .04, z, z + .07, holz, faces='ftb', **N0)
    if not tuer_:
        g.box(w, o.a - rand, o.b + rand, y0 - .14, y0, 0, .10, mat, age=k['age'] + .2, ash=0)
    q = Op(c, br + 2 * rand - .02, y0, ka, 'arch')
    q.rise = q.w / 2
    q.top = ka + q.rise
    return q


# ---------- Gesimse und Giebel
def ge(y, a, h):
    """Kranzprofil: Kehle, Platte, Abdeckung bis zur Wand zurück"""
    return [(0, y), (.05, y), (.06, y + .22 * h), (.40 * a, y + .34 * h), (.72 * a, y + .56 * h), (.76 * a, y + .62 * h), (a - .02, y + .64 * h), (a, y + .68 * h), (a, y + .92 * h), (a - .03, y + h), (-.10, y + h + .02)]


def _r(w, s, y, d):
    x, z = w.xz(s, d)
    return (x, y, z)


def volute(g, w, c, q, x0, y0, x1, y1, r0, r1, d=0.0, k=ST):
    """Anlauf eines Giebelgeschosses: unten eine Rolle bei x0, geschwungen hinauf zur Rolle am Giebelkörper bei x1 (Abstände von der Achse)"""
    th = np.linspace(0, math.pi / 2, 9)
    xb, yb, xt, yt = x0 - r0 * 1.1, y0 + 1.75 * r0, x1 + .06, y1 - r1 * 1.2
    kurve = [(xt + (xb - xt) * (1 - math.sin(a)), yb + (yt - yb) * (1 - math.cos(a))) for a in th]
    P = [(x0 - r0 * .4, y0)] + [(x0 - r0 * .55, y0 + 1.7 * r0)] + kurve + [(x1 + .02, y1)]
    R = [(c + q * x, y) for x, y in P]
    for e, nn in ((d - .06, 1), (d - TH + .06, -1)):
        g.poly(WS, [_r(w, s, y, e) for s, y in R + [(c + q * x1, y0)]], n=(w.n[0][0] * nn, 0, w.n[0][1] * nn), **KW)
    L = R[1:] if q > 0 else R[1:][::-1]                            # Laufrichtung so, dass die Profilnormale nach oben zeigt
    L = L[::-1]
    g.sweep('Stone', L, [(-.14, d - .06), (-.12, d + .02), (0, d + .03), (0, d - TH)], w=w, plane='v', smooth=False, age=k['age'] + .15, ash=0)
    for x, y, r in ((x0 - r0 * .9, y0 + r0, r0), (x1 + r1 * .75, y1 - r1 * .4, r1)):
        g.scheibe(w, c + q * x, y, [(r, d - TH - .02), (r, d + .06), (r * .86, d + .10), (r * .74, d + .06), (r * .52, d + .07), (r * .42, d + .11), (0, d + .14)], 16, **k)


def obelisk(g, w, s, y, h, k=ST):
    x, z = w.xz(s, -TH / 2)
    a = math.degrees(math.atan2(w.t[0][1], w.t[0][0])) + 45
    g.lathe('Stone', (x, z), [(.17, y - .3), (.17, y + .16), (.21, y + .18), (.21, y + .23), (.05, y + .25)], 4, a0=a, a1=a + 360, **k)
    g.lathe('Zink', (x, z), [(.15, y + .24), (.05, y + .38), (.035, y + .42), (.085, y + .47), (.085, y + .50), (0, y + h)], 4, a0=a, a1=a + 360, **N0)


def rundfenster(g, w, s, y, r, d):
    o = Op(s, 2 * r, y - r, y + r, 'oval')
    g.fenster(w, o, .20, d=d, frame=[(.09, 0), (.09, .04), (.03, .05), (0, .01)], cols=1, rows=1, rahmen=.045, holz='Rahmen', **ST)
    return o


def kopf(g, w, c, hb, hc, xw):
    """oberer Giebelteil ab 18,85 m, an allen Giebeln gleich: Fenstergeschoss zwischen Voluten, Rundfenster, Dreiecksgiebel, Spitze"""
    n = (w.n[0][0], 0, w.n[0][1])
    u = lambda h: [(c - h, -TH), (c - h, 0), (c + h, 0), (c + h, -TH)]
    ops = [paar(g, w, c + q * xw - .60, c + q * xw + .60, 18.86, 20.38, 1, teil=2) for q in (-1, 1)]
    g.panel(w, c - hb, c + hb, 18.80, 20.50, ops, 0, WS, **KW)
    wangen(g, w, c - hb, c + hb, 18.80, 21.10, -TH, 0, WS, **KW)
    g.sweep('Stone', u(hb), ge(20.46, .16, .24), w=w, age=.45, ash=0)
    g.rect(w, c - hb, c + hb, 20.68, 21.10, 0, WS, **KW)
    g.sweep('Stone', u(hb), ge(21.02, .28, .28), w=w, age=.50, ash=0)
    ops = [rundfenster(g, w, c + q * .58, 21.86, .25, 0) for q in (-1, 1)]
    g.panel(w, c - hc, c + hc, 21.28, 22.40, ops, 0, WS, **KW)
    wangen(g, w, c - hc, c + hc, 21.28, 22.90, -TH, 0, WS, **KW)
    g.sweep('Stone', u(hc), ge(22.33, .12, .17), w=w, age=.45, ash=0)
    g.rect(w, c - hc, c + hc, 22.48, 22.86, 0, WS, **KW)
    g.sweep('Stone', u(hc), ge(22.80, .24, .22), w=w, age=.50, ash=0)
    # Dreiecksgiebel
    b, y0, y1 = hc + .24, 23.0, 24.12
    P = [(c - b, y0), (c, y1), (c + b, y0)]
    g.sweep('Stone', P, [(-.20, .02), (-.17, .10), (-.05, .20), (0, .22), (0, -TH - .06), (-.20, -TH - .06)], w=w, plane='v', caps=True, age=.45, ash=0)
    g.poly(WS, [_r(w, s, y, .02) for s, y in P], n=n, **KW)
    for ring in ([(c - hb, 18.8), (c - hb, 21.2), (c - hc, 21.2), (c - hc, 23.0), (c + hc, 23.0), (c + hc, 21.2), (c + hb, 21.2), (c + hb, 18.8)], P):
        g.poly(WS, [_r(w, s, y, -TH) for s, y in ring], n=(-n[0], 0, -n[2]), age=.4, ash=0)
    for q in (-1, 1):
        volute(g, w, c, q, hb + 1.22, 18.88, hb, 20.42, .21, .16)
        volute(g, w, c, q, hc + 1.00, 21.31, hc, 22.26, .13, .12)
    obelisk(g, w, c, y1 + .02, .98)


def block(g, pfad, front, a, b, ops):
    """über die Traufe hochgezogener Bauteil: pfad läuft außen herum, front trägt zwischen a und b die Fenster ops"""
    for p, q in zip(pfad[:-1], pfad[1:]):
        w = Wand([p, q])
        if not any(np.hypot(*(np.array(p) - f.xz(x0, 0))) < .02 and np.hypot(*(np.array(q) - f.xz(x1, 0))) < .02 for f, x0, x1, _ in zip(*front)):
            g.rect(w, 0, w.L, E0 - 1.6, KU + .1, 0, WS, **KW)
    for f, x0, x1, o in zip(*front):
        lochwand(g, f, x0, x1, 13.0, KU + .1, o, mat=WS, **KW)
    g.sweep('Stone', pfad, ge(KU, .34, .42), age=.45, ash=0)
    for p, q in zip(pfad[:-1], pfad[1:]):
        w = Wand([p, q])
        g.rect(w, 0, w.L, KU + .38, 18.66, 0, WS, **KW)
    g.sweep('Stone', pfad, ge(18.58, .22, .27), age=.45, ash=0)


# ---------- Dächer
def patch(g, a0, a1, b0, b1, n=None, m=4, alt=.34):
    """Dachfläche zwischen Traufe a0-a1 und First b0-b1 (Raumpunkte), unterteilt für die gebackene Verdeckung"""
    a0, a1, b0, b1 = [np.array(p, float) for p in (a0, a1, b0, b1)]
    L, H = np.linalg.norm(a1 - a0), np.linalg.norm((b0 + b1 - a0 - a1) / 2)
    n = n or max(1, int(math.ceil(L / (14 if lmlib.FLACH else 5 if lmlib.GROB else 2.4))))
    m = 1 if lmlib.FLACH else min(m, 2) if lmlib.GROB else m
    u, v = np.linspace(0, 1, n + 1)[:, None, None], np.linspace(0, 1, m + 1)[None, :, None]
    V = (a0 * (1 - u) + a1 * u) * (1 - v) + (b0 * (1 - u) + b1 * u) * v
    nn = np.cross(a1 - a0, b0 - a0)
    nn = nn / np.linalg.norm(nn) * (1 if nn[1] > 0 else -1)
    UV = np.stack(np.meshgrid(np.linspace(0, L, n + 1), np.linspace(0, H, m + 1), indexing='ij'), -1)
    g.grid('Biber', V, np.broadcast_to(nn, V.shape), UV, age=alt, ash=1.0)


def auf(w, s, P, Q):
    """Punkt der Geraden PQ mit der Wandkoordinate s"""
    P, Q, t = np.array(P), np.array(Q), w.t[0]
    a, b = (P - w.p[0]) @ t, (Q - w.p[0]) @ t
    r = P + (Q - P) * (s - a) / (b - a)
    return (float(r[0]), float(r[1]))


def hang(g, w, s0, s1, P, Q, yf, e=.35, ye=E0, rinne=True, f0=None, f1=None):
    """Dachfläche über der Traufe s0-s1 bis zur Firstlinie PQ; f0, f1 = Firstpunkte an schräg stehenden Giebeln"""
    h = lambda p, y: (p[0], y, p[1])
    patch(g, h(w.xz(s0, e), ye), h(w.xz(s1, e), ye), h(f0 or auf(w, s0, P, Q), yf), h(f1 or auf(w, s1, P, Q), yf))
    if rinne:
        traufe(g, w, s0, s1, e, ye)


def traufe(g, w, s0, s1, e=.35, ye=E0):
    g.sweep('Biber', [(s0, e), (s1, e)], [(-.36, ye - .05), (0, ye - .05), (0, ye)], w=w, age=.55, ash=0)
    g.tube('Zink', [_r(w, s0 + .03, ye - .05, e + .07), _r(w, (s0 + s1) / 2, ye - .06, e + .07), _r(w, s1 - .03, ye - .05, e + .07)], .075, 8, **N0)


def schneefang(g, w, s0, s1, neig, e=.35, ye=E0):
    alt, g.grp = g.grp, 'nah'
    d, y = e - .55, ye + .55 * neig
    for h in (.07, .16, .25):
        g.box(w, s0 + .1, s1 - .1, y + h, y + h + .016, d - .008, d + .008, 'RostEisen', faces='ft', **N0)
    for i in range(int((s1 - s0) / .9)):
        s = s0 + .4 + .9 * i
        g.box(w, s - .012, s + .012, y - .03, y + .28, d - .012, d + .012, 'RostEisen', faces='flr', **N0)
    g.grp = alt


def prisma(g, w, c, hl, hr, d0, d1, ye=KO, yf=FZ, rand=(1, 1), df=None):
    """Giebeldach quer zur Wand w: First bei c, von d0 (vorn) bis d1; reicht in das Hauptdach hinein. df = kürzerer First, die rechte Fläche entfällt dann"""
    patch(g, _r(w, c - hl, ye, d0), _r(w, c - hl, ye, d1), _r(w, c, yf, d0), _r(w, c, yf, df or d1))
    if df is None:
        patch(g, _r(w, c + hr, ye, d0), _r(w, c + hr, ye, d1), _r(w, c, yf, d0), _r(w, c, yf, d1))
    first(g, _r(w, c, yf, d0), _r(w, c, yf, df or d1))
    # Stirnwand hinter den Voluten: ohne sie sieht man zwischen Rolle und Dachkante unter die Ziegel
    g.poly(WS, [_r(w, c - hl, ye - .35, d0 - .01), _r(w, c - hl, ye - .01, d0 - .01), _r(w, c, yf - .01, d0 - .01), _r(w, c + hr, ye - .01, d0 - .01), _r(w, c + hr, ye - .35, d0 - .01)], n=(w.n[0][0], 0, w.n[0][1]), **KW)
    for q, h, r in ((-1, hl, rand[0]), (1, hr, rand[1])):
        if r:                                                      # Rinne an der freien oberen Traufe
            g.tube('Zink', [_r(w, c + q * (h + .07), ye - .02, d0 + .25), _r(w, c + q * (h + .07), ye - .03, d0 - r)], .07, 8, **N0)


def first(g, a, b):
    a, b = np.array(a, float), np.array(b, float)
    if lmlib.FLACH:                                               # die Dachflächen treffen sich ohnehin
        return
    n = 1 if lmlib.GROB else max(4, int(np.linalg.norm(b - a) / .36))
    P = a + (b - a) * np.linspace(0, 1, n + 1)[:, None]
    g.tube('Biber', [(p[0], p[1] + .01, p[2]) for p in P], list(np.where(np.arange(n + 1) % 2 == 0, .125, .105)), 6, age=.45, ash=0)


def gaube(g, w, s, neig, yb, e=.35, ye=E0):
    """Schleppgaube: Holzfront, Bretterwangen, flacher geneigtes Ziegeldach. yb = Fensterbank, neig = Neigung des Hauptdachs"""
    y0, y1, b = yb - .22, yb + 1.18, .60
    d = e - (y0 - ye) / neig
    o = Op(s, .84, yb, yb + 1.0)
    g.fenster(w, o, .07, d=d, frame=[(.05, 0), (.05, .02), (0, .02)], mat='FensterRot', cols=2, rows=1, bar=.035, rahmen=.05, holz='Rahmen', **N0)
    g.box(w, o.a, o.b, yb + .49, yb + .52, d - .05, d - .02, 'Rahmen', faces='ftb', **N0)
    g.panel(w, s - b, s + b, y0 - .1, y1, [o], d, 'FensterRot', **N0)
    g.box(w, s - b, s + b, y0 - .06, y0 + .10, d, d + .10, 'Zink', faces='flrt', **N0)
    f = .42
    tief = lambda y: e - (y - ye) / neig
    t = (y1 - y0) / (neig - f)
    hoch = y1 + f * t
    for q in (-1, 1):
        g.poly('FensterRot', [_r(w, s + q * b, y0 - .1, d), _r(w, s + q * b, y1, d), _r(w, s + q * b, hoch, d - t), _r(w, s + q * b, y0 - .1, tief(y0 - .1))][:3], n=(w.t[0][0] * q, 0, w.t[0][1] * q), **N0)
    v = .30
    P = [(s - b - .16, y1 - f * v, d + v), (s + b + .16, y1 - f * v, d + v), (s + b + .16, hoch + .02, d - t), (s - b - .16, hoch + .02, d - t)]
    g.dach('Biber', [_r(w, a, y + .06, c) for a, y, c in P], age=.36, ash=1.0)
    g.poly('FensterRot', [_r(w, a, y, c) for a, y, c in P], n=(0, -1, 0), **N0)              # Untersicht über die ganze Fläche, auch am seitlichen Überstand
    g.box(w, s - b - .16, s + b + .16, y1 - f * v - .01, y1 - f * v + .06, d + v - .02, d + v, 'Biber', faces='flr', age=.5, ash=0)
    for q in (-1, 1):
        g.poly('Biber', [_r(w, s + q * (b + .16), y, c) for y, c in ((y1 - f * v, d + v), (y1 - f * v + .06, d + v), (hoch + .08, d - t), (hoch + .0, d - t))], n=(w.t[0][0] * q, 0, w.t[0][1] * q), age=.5, ash=0)


def kamin(g, w, s, d, y0, y1):
    for b, t, u, o in ((.42, .30, y0, y1 - .55), (.50, .38, y1 - .55, y1 - .43)):       # freistehend: auch die Rückseite
        g.sweep(WS, [(s - b, d - t), (s - b, d + t), (s + b, d + t), (s + b, d - t)], [(0, u), (0, o)], w=w, closed=True, age=.35 if b < .45 else .45, ash=0)
    for y, n in ((y1 - .43, 1), (y1 - .55, -1)):
        g.poly(WS, [_r(w, s + x * .50, y, d + z * .38) for x, z in ((-1, -1), (-1, 1), (1, 1), (1, -1))], n=(0, n, 0), age=.5, ash=0)
    th = np.linspace(0, math.pi, 9)
    P = [(s - .44 * math.cos(a), y1 - .43 + .40 * math.sin(a)) for a in th]
    g.sweep('Zink', P, [(0, d - .34), (0, d + .34), (-.06, d + .34), (-.06, d - .34)][::-1], w=w, plane='v', **N0)
    for e, n in ((d + .28, 1), (d - .28, -1)):
        g.poly('Eisen', [_r(w, x, y, e) for x, y in P], n=(w.n[0][0] * n, 0, w.n[0][1] * n), **N0)


# ---------- Außenseiten
FENSTER_S = dict(
    eg=[(1.25, 3.95, 2), (4.68, 7.45, 2), (8.55, 11.35, 2), (14.45, 15.80, 1), (16.50, 17.85, 1), (23.40, 24.80, 1), (27.35, 28.75, 1), (32.00, 33.35, 1), (40.20, 41.60, 1), (44.05, 46.80, 2), (47.75, 50.40, 2)],
    og=[(1.25, 3.97, 2), (4.65, 7.45, 2), (8.50, 11.40, 2), (14.85, 16.30, 1), (18.40, 21.40, 2), (22.40, 25.30, 2), (26.05, 28.90, 2), (29.85, 32.90, 2), (33.70, 36.70, 2), (38.18, 39.62, 1), (41.25, 42.70, 1), (44.00, 46.82, 2), (47.62, 50.45, 2)],
    dg=[[(1.25, 4.00, 2), (4.66, 7.42, 2), (8.55, 9.90, 1)], [(22.50, 25.25, 2), (26.05, 28.80, 2)], [(41.30, 42.68, 1), (44.00, 46.80, 2), (47.60, 50.40, 2)]])
FENSTER_W = [(1.00, 2.33, 1), (3.62, 6.40, 2), (7.58, 10.38, 2), (11.70, 14.45, 2), (15.22, 17.98, 2)]
OG1, OG2, DG = (4.95, 7.05), (9.92, 12.02), (14.85, 16.72)
BL_S = [(0, 10.70, 7.10), (21.40, 29.90, 25.65), (40.50, S_.L, 44.72)]       # hochgezogene Teile: von, bis, Giebelachse
GH = G_.L - 5.85                                                  # Achse des Hofgiebels
BW, BO, GO, GW = 10.35, 8.90, 4.45, 14.65                                   # Grenzen und Achsen an Schloßstraße und Stallhof
NS = (FS - E0) / 6.18                                                       # Dachneigung des Südflügels
NO = (FI - E0) / 8.20


def gasse(g):
    """Südseite zur Kanzleigasse"""
    w, ops = S_, []
    g.raum = 4
    ops += [paar(g, w, a, b, .02, 2.05, n) for a, b, n in FENSTER_S['eg']]
    g.raum = 0
    for y in (OG1, OG2):
        ops += [paar(g, w, a, b, *y, n) for a, b, n in FENSTER_S['og']]
    # Nebentür mit Oberlicht
    o = Op(20.50, 1.10, FUSS, 1.72)
    g.fenster(w, o, .24, frame=[(.27, 0), (.27, .06), (.05, .07), (0, .02)], glas=None, holz=None, **ST)
    tuer(g, w, 20.50, 1.10, -.97, 1.18, -.20, 1, 3, 'TuerDunkel')
    g.rect(w, 19.95, 21.05, 1.18, 1.72, -.21, 'GlasHaus', **N0)
    g.box(w, 19.95, 21.05, 1.14, 1.22, -.21, -.12, 'Rahmen', faces='ftb', **N0)
    ops.append(Op(20.50, 1.62, FUSS, 1.98))
    # Portal
    g.raum = 1
    o = Op(36.40, 1.86, -1.05, 1.02, 'arch')
    g.fenster(w, o, .34, frame=[(.30, 0), (.30, .07), (.22, .09), (.06, .05), (0, .01)], cols=2, rows=1, bar=.08, rahmen=.10, holz='TuerDunkel', **ST)
    for y in (.98, -.55):
        g.box(w, o.a, o.b, y - .05, y + .05, -.32, -.24, 'TuerDunkel', faces='ftb', **N0)
    q = Op(36.40, 2.44, FUSS, 1.02, 'arch')
    ops.append(q)
    g.box(w, 35.18, 35.49, FUSS, -1.05, 0, .06, 'Stone', faces='flr', **ST)
    g.box(w, 37.31, 37.62, FUSS, -1.05, 0, .06, 'Stone', faces='flr', **ST)
    g.box(w, 35.49, 37.31, FUSS, -1.04, -.4, .0, 'Stone', faces='ft', **ST)
    lochwand(g, w, 0, w.L, FUSS, 13.0, ops, mat=WS, **KW)
    g.box(w, 34.05, 34.55, -.3, .3, 0, .04, 'Messing', **N0)
    for s in (7.75, 26.10, 42.90):
        wandlaterne(g, w, s, 2.35)
    for s in (.75, 12.02, 39.85, 50.85):
        rohr(g, w, s, -1.2, E0 - .35 if 11 < s < 41 else KU - .15, .13, .06)
    traufseite(g, w, BL_S[0][1], BL_S[1][0])
    traufseite(g, w, BL_S[1][1], BL_S[2][0])


def traufseite(g, w, a, b):
    g.rect(w, a, b, 13.0, 13.50, 0, WS, **KW)
    g.sweep('Stone', [(a, 0), (b, 0)], ge(13.44, .30, .42), w=w, caps=True, age=.45, ash=0)


def wandlaterne(g, w, s, y):
    """schmiedeeiserner Arm mit sechseckiger Laterne"""
    x, z = w.xz(s, .55)
    g.box(w, s - .05, s + .05, y - .75, y - .15, 0, .05, 'Eisen', **N0)
    g.tube('Eisen', [_r(w, s, y - .60, .03), _r(w, s, y - .66, .30), _r(w, s, y - .50, .50), _r(w, s, y - .32, .55)], .018, 6, **N0)
    g.tube('Eisen', [_r(w, s, y - .22, .03), _r(w, s, y - .36, .30), _r(w, s, y - .36, .53)], .014, 5, **N0)
    g.lathe('Eisen', (x, z), [(.02, y - .34), (.09, y - .30), (.11, y - .26)], 6, **N0)
    g.lathe('Milchglas', (x, z), [(.10, y - .26), (.165, y + .10)], 6, **N0)
    for i in range(6):
        a = math.radians(60 * i)
        g.tube('Eisen', [(x + .102 * math.cos(a), y - .26, z + .102 * math.sin(a)), (x + .168 * math.cos(a), y + .10, z + .168 * math.sin(a))], .009, 4, **N0)
    g.lathe('Eisen', (x, z), [(.19, y + .10), (.19, y + .12), (.10, y + .22), (.09, y + .27), (.03, y + .30), (.03, y + .34), (0, y + .40)], 6, **N0)


def schlossstrasse(g):
    w, ops = W_, []
    for y in (OG1, OG2):
        ops += [paar(g, w, a, b, *y, n) for a, b, n in FENSTER_W]
    g.raum = 4
    ops += [bogenfenster(g, w, 8.95, 2.40, -.52, 1.42, .33), bogenfenster(g, w, 13.02, 1.98, -.86, 1.62, .34, tuer_=True), bogenfenster(g, w, 16.68, 2.22, -.52, 1.50, .33)]
    g.raum = 0
    # Tor der Durchfahrt in rechteckigem Quaderrahmen, darüber die Tafel
    o = Op(2.68, 2.66, FUSS, 1.26, 'arch')
    g.fenster(w, o, 1.1, frame=[(.02, .10), (0, .08)], glas=None, holz=None, **ST)
    g.panel(w, .92, 4.44, FUSS, 2.92, [Op(2.68, 2.70, FUSS, 1.26, 'arch')], .10, 'Stone', **ST)
    wangen(g, w, .92, 4.44, FUSS, 2.92, 0, .10, 'Stone', faces='lrt', **ST)
    g.sweep('Stone', Op(2.68, 2.92, 1.10, 1.26, 'arch').contour(), [(.16, .10), (.16, .15), (0, .15), (0, .10)], w=w, plane='v', caps=True, **ST)
    for q in (-1, 1):
        g.box(w, 2.68 + q * 1.54 - .22, 2.68 + q * 1.54 + .22, .98, 1.12, .10, .19, 'Stone', **ST)
        g.box(w, 2.68 + q * 1.54 - .20, 2.68 + q * 1.54 + .20, FUSS, -.75, .10, .15, 'Stone', age=.55, ash=0)
    schlussstein(g, w, 2.68, 2.50, 3.00, .42, .28, .12, .35, 'Stone', .10)
    g.sweep('Stone', [(.92, .06), (4.44, .06)], ge(2.86, .12, .12), w=w, caps=True, **ST)
    g.box(w, .98, 4.40, 2.97, 3.76, 0, .10, 'Stone', **ST)
    g.sweep('Stone', [(1.10, 3.09), (1.10, 3.64), (4.28, 3.64), (4.28, 3.09)], [(.05, .10), (.05, .14), (0, .14), (0, .10)], w=w, plane='v', closed=True, **ST)
    g.sweep('Stone', [(.94, .02), (4.44, .02)], ge(3.74, .14, .13), w=w, caps=True, **ST)
    schrift(g, w, 2.69, 3.26, .205, 'HAUS DER KATHEDRALE', .102, 'Eisen')
    g.rect(w, 1.35, 4.01, FUSS, 2.62, -1.08, 'Eisen', **N0)
    for q in (-1, 1):                                              # geöffnete Torflügel
        P, R = w.xz(2.68 + q * 1.30, -.98), w.xz(2.68 + q * 1.16, .02)
        t = Wand([P, R] if q < 0 else [R, P])
        g.panel(t, 0, t.L, -.86, 2.0, [], .02, 'TuerHolz', **N0)
        g.rect(Wand([t.xz(t.L), t.xz(0)]), 0, t.L, -.86, 2.0, .02, 'TuerHolz', **N0)              # Rückseite: der Flügel steht frei in der Einfahrt
        for y in (-.76, .16, 1.08):
            g.box(t, .08, t.L - .08, y, y + .80, .02, .045, 'TuerHolz', **N0)
    ops.append(Op(2.68, 3.40, FUSS, 2.90))
    g.box(w, 5.55, 6.25, .02, 1.12, 0, .09, 'Eisen', **N0)
    g.rect(w, 5.60, 6.20, .07, 1.07, .095, 'TafelBlau', **N0)
    lochwand(g, w, 0, w.L, FUSS, 13.0, ops, mat=WS, **KW)
    traufseite(g, w, 0, BW)
    rohr(g, w, .18, -1.2, E0 - .35, .13, .06)
    g.sweep('Stone', W_.teil(0, w.L), [(0, FUSS), (.05, FUSS), (.05, -.62), (0, -.59)], age=.6, ash=0)
    g.sweep('Stone', S_.teil(0, 35.1), [(0, FUSS), (.05, FUSS), (.05, -.62), (0, -.59)], age=.6, ash=0)
    g.sweep('Stone', S_.teil(37.7, S_.L), [(0, FUSS), (.05, FUSS), (.05, -.62), (0, -.59)], age=.6, ash=0)


def gitterfeld(g, w, a, b, y0, y1):
    """großes Fenster hinter schwarzem Rautengitter mit goldenen Zierstücken"""
    o = Op((a + b) / 2, b - a, y0, y1)
    g.fenster(w, o, .22, cols=3, rows=2, bar=.05, rahmen=.07, holz='Eisen', mat=WS, **KW)
    r = [(a - .02, y0 - .02), (a - .02, y1 + .02), (b + .02, y1 + .02), (b + .02, y0 - .02)]
    g.sweep('Eisen', r, [(0, 0), (0, .06), (-.05, .06), (-.05, 0)], w=w, plane='v', closed=True, **N0)
    netz(g, w, o, .045, .155, 1.0, 'EisenHell')
    gold = 'Messing'
    alt, g.grp = g.grp, 'nah'
    for i in range(3):
        for j in range(3):
            s, y = a + (b - a) * (i + .5) / 3 + (.12 if j == 1 and i != 1 else 0) * (i - 1), y0 + (y1 - y0) * (j + .5) / 3
            if (i + j) % 2 == 0:
                for t in range(4):
                    q = t * math.pi / 2 + .4
                    g.scheibe(w, s + .075 * math.cos(q), y + .075 * math.sin(q), [(.055, .05), (.04, .075), (0, .06)], 6, gold, **N0)
                g.scheibe(w, s, y, [(.05, .05), (.035, .09), (0, .10)], 8, gold, **N0)
            else:
                for q in (-1, 1):
                    P = [_r(w, s + q * (.02 + .10 * math.sin(u)), y - .18 + .11 * u, .06) for u in np.linspace(0, 3.1, 8)]
                    g.tube(gold, P, .013, 5, **N0)
                g.scheibe(w, s, y + .17, [(.035, .05), (.025, .08), (0, .09)], 6, gold, **N0)
    g.grp = alt
    return Op((a + b) / 2, b - a, y0, y1)


def stallhofseite(g):
    w, ops = O_, []
    ops += [paar(g, w, a, b, *OG2, 2) for a, b in ((1.65, 4.70), (6.30, 9.32), (10.98, 14.00))]
    g.raum = 1
    ops += [gitterfeld(g, w, a, b, 5.02, 7.12) for a, b in ((1.50, 4.65), (6.08, 9.32), (10.85, 14.02))]
    g.raum = 2
    for a, b, y0, y1, n in ((3.05, 4.70, 1.75, 3.02, 1), (7.78, 10.95, 1.12, 2.82, 2), (12.75, 14.45, .82, 2.62, 1)):       # Stahlfenster an der Rampe
        o = Op((a + b) / 2, b - a, y0, y1)
        g.fenster(w, o, .20, d=.05, frame=[(.0, -.05), (.0, 0)], mat='Eisen', cols=2 * n, rows=1, bar=.08, rahmen=.10, holz='Eisen', **N0)
        gitter_(g, w, o, -.06, .11)
        g.sweep('Eisen', [(a, y0), (a, y1), (b, y1), (b, y0)], [(.05, 0), (.05, .05), (0, .05)], w=w, plane='v', closed=True, **N0)
        ops.append(o)
    g.raum = 0
    lochwand(g, w, 0, w.L, FUSS, 13.0, ops, mat=WS, **KW)
    traufseite(g, w, BO, w.L)
    rohr(g, w, 14.35, 11.9, E0 - .35, .13, .06)


def nordgiebel(g):
    w, m = N_, N_.L / 2 + .06
    ops = [paar(g, w, m + q * 4.74 - 1.45, m + q * 4.74 + 1.45, 9.95, 12.05, 2) for q in (-1, 0, 1)]
    lochwand(g, w, 0, w.L, TB - .3, 13.6, ops, mat=WS, **KW)
    g.sweep('Stone', [O_.xz(BO, 0), K1, K3, H_.xz(H_.L, 0)], ge(13.44, .34, .46), age=.45, ash=0)
    g.rect(w, 0, w.L, 13.84, 14.70, 0, WS, **KW)
    wangen(g, w, 0, w.L, 13.84, 14.70, -TH, 0, WS, **KW)
    g.sweep('Stone', [(0, -TH), (0, 0), (w.L, 0), (w.L, -TH)], ge(14.62, .24, .26), w=w, age=.45, ash=0)
    hb = 5.28
    ops = [paar(g, w, m + q * 2.36 - 1.40, m + q * 2.36 + 1.40, 14.95, 16.75, 2) for q in (-1, 1)]
    g.panel(w, m - hb, m + hb, 14.85, KU + .1, ops, 0, WS, **KW)
    wangen(g, w, m - hb, m + hb, 14.85, 18.70, -TH, 0, WS, **KW)
    U = [(m - hb, -TH), (m - hb, 0), (m + hb, 0), (m + hb, -TH)]
    g.sweep('Stone', U, ge(KU, .34, .42), w=w, age=.45, ash=0)
    g.rect(w, m - hb, m + hb, KU + .38, 18.66, 0, WS, **KW)
    g.sweep('Stone', U, ge(18.58, .22, .27), w=w, age=.45, ash=0)
    for q in (-1, 1):
        volute(g, w, m, q, 7.45, 14.90, hb, 17.05, .27, .30)
    n = w.n[0]
    g.poly(WS, [_r(w, s, y, -TH) for s, y in ((0, 13.9), (0, 14.85), (m - hb, 14.85), (m - hb, 18.8), (m + hb, 18.8), (m + hb, 14.85), (w.L, 14.85), (w.L, 13.9))], n=(-n[0], 0, -n[1]), age=.4, ash=0)
    kopf(g, w, m, 3.42, 1.66, 1.45)


def hofseiten(g):
    """Fronten zum Lichthof"""
    ops = [paar(g, H_, 2.6, 5.5, *y, 2) for y in (OG1, OG2)] + [paar(g, H_, 7.0, 8.4, *y, 1) for y in (OG1, OG2)]
    lochwand(g, H_, 0, H_.L, FUSS, 13.6, ops, mat=WS, **KW)
    ops = [paar(g, F_, a, b, *y, 2) for y in (OG1, OG2) for a, b in ((5.55, 8.40), (9.75, 12.65), (13.95, 16.80))]
    lochwand(g, F_, 0, F_.L, FUSS, 13.0, ops, mat=WS, **KW)
    traufseite(g, F_, 0, 6.95)
    traufseite(g, F_, 15.45, F_.L)
    block(g, [F_.xz(6.95, -3.4), F_.xz(6.95, 0), F_.xz(15.45, 0), F_.xz(15.45, -3.4)], ([F_], [6.95], [15.45], [[paar(g, F_, 11.2 + q * 1.77 - 1.38, 11.2 + q * 1.77 + 1.38, *DG, 2) for q in (-1, 1)]]), 0, 0, 0)
    kopf(g, F_, 11.2, 2.78, 1.44, 1.0)
    e = Wand([F_.xz(F_.L), G_.xz(0)])                              # Hausecke hinter dem Treppenturm
    g.rect(e, 0, e.L, FUSS, 13.6, 0, WS, **KW)
    # Hofgiebel des Westblocks mit der Schmalseite über der Terrasse
    ops = [paar(g, G_, a, b, *y, 2) for y in (OG1, OG2) for a, b in ((3.4, 6.2), (7.5, 10.3))]
    lochwand(g, G_, 0, G_.L, FUSS, 13.0, ops, mat=WS, **KW)
    r = Wand([HN, TW])
    lochwand(g, r, 0, r.L, TB - .3, 13.0, [paar(g, r, 2.3, 3.4, 10.3, 11.7, 1, teil=2)], mat=WS, **KW)
    block(g, [G_.xz(0, -3.6), G_.xz(0, 0), HN, TW], ([G_, r], [0, 0], [G_.L, r.L], [[paar(g, G_, GH + q * 1.95 - 1.38, GH + q * 1.95 + 1.38, *DG, 2) for q in (-1, 1)], [paar(g, r, 2.3, 3.4, 15.0, 16.4, 1, teil=2)]]), 0, 0, 0)
    kopf(g, G_, GH, 3.3, 1.60, 1.35)
    rohr(g, H_, 8.75, -.9, E0 - .35, .13, .06)
    rohr(g, F_, 5.25, -.9, E0 - .35, .13, .06)


def bloecke(g):
    dg = lambda w, L: [paar(g, w, a, b, *DG, n) for a, b, n in L]
    a, b, c = FENSTER_S['dg']
    block(g, [W_.xz(BW, -4.4), W_.xz(BW, 0), A, S_.xz(10.7, 0), S_.xz(10.7, -3.6)], ([W_, S_], [BW, 0], [W_.L, 10.7], [dg(W_, [(11.65, 14.25, 2), (15.12, 17.72, 2)]), dg(S_, a)]), 0, 0, 0)
    block(g, [S_.xz(21.4, -3.6), S_.xz(21.4, 0), S_.xz(29.9, 0), S_.xz(29.9, -3.6)], ([S_], [21.4], [29.9], [dg(S_, b)]), 0, 0, 0)
    block(g, [S_.xz(40.5, -3.6), S_.xz(40.5, 0), C, O_.xz(BO, 0), O_.xz(BO, -4.6)], ([S_, O_], [40.5, 0], [S_.L, BO], [dg(S_, c), dg(O_, [(1.70, 4.62, 2), (6.40, 7.82, 1)])]), 0, 0, 0)
    for _, _, x in BL_S:
        kopf(g, S_, x, 2.78, 1.44, 1.0)
    kopf(g, W_, GW, 2.95, 1.44, 1.0)
    kopf(g, O_, GO, 2.95, 1.44, 1.0)


# ---------- Dachlandschaft
def dach(g):
    h = lambda p, y: (p[0], y, p[1])
    m = N_.xz(N_.L / 2, -.25)
    RO = (m, S_.xz(44.72, 0))                                     # Firstlinien im Grundriss
    RW = (W_.xz(0, -7.65), W_.xz(GW, -7.65))
    RS = (S_.xz(7.1, -5.83), S_.xz(44.72, -5.83))
    # Ostblock
    hang(g, O_, BO, O_.L - .2, *RO, FI, f1=m)
    g.dach('Biber', [_r(O_, BO, KO, .35 - (KO - E0) / NO), h(auf(O_, BO, *RO), FI), h(auf(O_, 3.9, *RO), FI)], age=.34, ash=1.0)
    hang(g, H_, .25, H_.L + 5.8, *RO, FI, rinne=False, f0=m)
    traufe(g, H_, .3, 9.0)
    P = [_r(O_, O_.L - .2, E0 - .7, .30), _r(O_, O_.L - .2, E0, .30), h(m, FI - .02), _r(H_, .25, E0, .30), _r(H_, .25, E0 - .7, .30)]
    g.poly(WS, P, n=(N_.n[0][0], 0, N_.n[0][1]), **KW)              # Stirnwand hinter den Voluten des Nordgiebels
    first(g, h(m, FI), h(auf(O_, 4.4, *RO), FI))
    # Südflügel
    for a, b in ((10.7, 21.4), (29.9, 40.5)):
        hang(g, S_, a, b, *RS, FS)
        schneefang(g, S_, a, b, NS)
    t = -2.9
    for a, b in ((7.1, 10.7), (21.4, 29.9), (40.5, 44.9)):
        patch(g, _r(S_, a, E0 + (.35 - t) * NS, t), _r(S_, b, E0 + (.35 - t) * NS, t), _r(S_, a, FS, -5.83), _r(S_, b, FS, -5.83), m=2)
    f = [(F_, -6.5, 6.95, 0), (F_, 6.95, 15.45, 1), (F_, 15.45, F_.L + 7.5, 0)]
    for w, a, b, mitte in f:
        if mitte:
            patch(g, _r(w, a, E0 + (.35 - t) * NS, t), _r(w, b, E0 + (.35 - t) * NS, t), h(auf(w, a, *RS), FS), h(auf(w, b, *RS), FS), m=2)
        else:
            hang(g, w, a, b, *RS, FS, rinne=False)
    traufe(g, F_, 4.6, 6.95)
    traufe(g, F_, 15.45, F_.L - 3.0)
    first(g, h(RS[0], FS), h(RS[1], FS))
    # Westblock
    hang(g, W_, 0, BW, *RW, FI)
    schneefang(g, W_, 0, BW, NO)
    g.dach('Biber', [_r(W_, BW, KO, .35 - (KO - E0) / NO), h(auf(W_, BW, *RW), FI), h(auf(W_, GW, *RW), FI)], age=.34, ash=1.0)
    i = -15.65
    k = 3.9                                                        # nördlich davon steht der hochgezogene Hofgiebel vor der Traufe
    patch(g, _r(W_, 13.4, E0, i), _r(W_, k, E0, i), h(auf(W_, 13.4, *RW), FI), h(auf(W_, k, *RW), FI))
    patch(g, _r(W_, k, E0 + 3.4 * (FI - E0) / 8, i + 3.4), _r(W_, 0, E0 + 3.4 * (FI - E0) / 8, i + 3.4), h(auf(W_, k, *RW), FI), h(auf(W_, 0, *RW), FI), m=2)
    first(g, h(RW[0], FI), h(RW[1], FI))
    schneefang(g, O_, BO, O_.L - .4, NO)
    # Brandwände zum Schloss: Der Nachbarflügel steht als Rechteck in der Hausecke. Beide Wände folgen der eigenen Dachlinie von unten.
    k = W_.xz(.02, -10.45)
    for q, x, y in ((Wand([k, W_.xz(.02, 0)]), [0, 1.14, 2.8, 10.45], [21.50, 21.50, FI - .02, E0 + .04 + .3 * NO]),
                    (Wand([TW, k]), [0, 8.74, 11.06], [KO - .02, FZ - .02, 21.50])):
        g.between(q, np.array(x), np.full(len(x), FUSS), np.array(y), 0, WS, **KW)
    n = Wand([k, W_.xz(.02, 0)]).n[0]                              # Dachüberstand vor der Straßenflucht: beidseitig geschlossener Zwickel statt einer Wand bis zum Boden
    for e in (1, -1):
        g.poly(WS, [_r(W_, .02, E0 - .7, 0), _r(W_, .02, E0 + .04 + .3 * NO, 0), _r(W_, .02, E0 + .04, .3), _r(W_, .02, E0 - .1, .3)], n=(n[0] * e, 0, n[1] * e), **KW)
    # Giebeldächer
    prisma(g, S_, 7.10, 6.9, 3.72, -.3, -5.9, rand=(0, 2.3))
    prisma(g, S_, 25.65, 4.37, 4.37, -.3, -5.9, rand=(2.3, 2.3))
    prisma(g, S_, 44.72, 4.34, 6.9, -.3, -5.9, rand=(2.3, 0))
    prisma(g, W_, GW, 4.42, 4.72, -.3, -7.7, rand=(3.2, 7))
    prisma(g, O_, GO, 4.52, 4.57, -.3, -7.4, rand=(7, 3.2))
    prisma(g, F_, 11.2, 4.37, 4.37, -.3, -5.9, rand=(2.3, 2.3))
    prisma(g, G_, GH, 6.0, 5.95, -.3, -7.8, rand=(2.6, 0), df=-4.88)
    g.dach('Biber', [(TW[0], KO, TW[1]), (HN[0], KO, HN[1]), _r(G_, GH, FZ, -.3), _r(G_, GH, FZ, -4.88)], age=.34, ash=1.0)
    # Gauben: Lage aus den Fotos, je Seite zwei Reihen
    for s in (12.65, 16.15, 19.60, 31.55, 35.35, 39.10):
        gaube(g, S_, s, NS, 14.95)
    for s in (14.90, 18.25, 33.42, 36.92):
        gaube(g, S_, s, NS, 18.75)
    for s in (11.25, 14.60, 17.90):
        gaube(g, O_, s, NO, 14.75)
    for s in (13.00, 16.30):
        gaube(g, O_, s, NO, 18.75)
    for y in (15.0, 18.9):
        for s in (3.9, 7.1):
            gaube(g, H_, s, NO, y)
    for s in (2.75, 5.95, 8.60):
        gaube(g, W_, s, NO, 14.95)
    for s, d, y in ((19.30, -6.3, 24.55), (23.30, -6.4, 24.50), (29.30, -6.3, 24.55), (39.70, -6.2, 24.55)):
        kamin(g, S_, s, d, 22.0, y)
    kamin(g, W_, 5.2, -7.0, 22.0, 24.6)


# ---------- Türme
def kreis(c, r, n=40, a0=0.0):
    """Zylindermantel als Wand, von außen gesehen von links nach rechts"""
    return Wand([(c[0] + r * math.cos(a0 - 2 * math.pi * i / n), c[1] + r * math.sin(a0 - 2 * math.pi * i / n)) for i in range(n + 1)], True, 2 * math.pi * r / n * 1.02)


def treppenturm(g, c, a0, fenster_, y0, vane):
    """weißer runder Treppenturm mit geschweifter Zinkhaube; a0 = Nahtstelle hinten, fenster_ = [(Winkel ab Naht, Bank, schräg)]"""
    r = 3.08
    w = kreis(c, r, 48, math.radians(a0))
    ops = []
    g.raum = 2
    for gr, y, q in fenster_:
        s = r * math.radians(gr)
        if q:
            schraegfenster(g, w, s, y, .86, 1.45, .30, WS, 'Stone', KW, ST)
            ops.append(Op(s, .86 + .48, y - .30, y + 1.45 + .30))
        else:
            ops.append(paar(g, w, s - .62, s + .62, y, y + 1.32, 1, teil=2))
    g.raum = 0
    lochwand(g, w, 0, w.L, y0, 20.92, ops, mat=WS, **KW)
    g.lathe('Stone', c, [(r, 20.88), (r + .06, 20.90), (r + .08, 21.02), (r + .20, 21.12), (r + .30, 21.18), (r + .32, 21.34), (r, 21.38)], 48, age=.42, ash=0)
    P = [(r + .38, 21.36), (r + .39, 21.42), (r + .10, 21.58), (r - .28, 21.88), (r - .50, 22.28), (r - .66, 22.75), (r - .98, 23.28), (r - 1.45, 23.78), (r - 2.05, 24.18), (r - 2.62, 24.42), (.16, 24.55)]
    g.lathe('ZinkDach', c, P, 48, age=.25, ash=1.0)
    for i in range(24):                                            # Stehfalze
        a = math.radians(15 * i)
        g.tube('Zink', [(c[0] + (q + .012) * math.cos(a), y, c[1] + (q + .012) * math.sin(a)) for q, y in P[1:-1]], .018, 4, **N0)
    g.lathe('Zink', c, [(.17, 24.53), (.13, 24.70), (.05, 25.50), (.045, 25.65), (.15, 25.77), (.17, 25.86), (.12, 25.96), (.02, 26.00), (.02, 27.35), (0, 27.40)], 12, **N0)
    if vane:                                                       # Wetterfahne, die Jahreszahl ist in der Größe nicht lesbar
        x, z = c
        t = Wand([(x + .1, z), (x + 1.0, z + .15)])
        for e in (1, -1):
            g.poly('Zink', [_r(t, s, y, .006 * e) for s, y in ((0, 26.60), (.62, 26.60), (.86, 26.52), (.74, 26.78), (.86, 27.04), (.62, 26.96), (0, 26.96))], n=(t.n[0][0] * e, 0, t.n[0][1] * e), **N0)
    # kleine Dachluke zur Hofseite
    b = math.radians(a0 + 180)
    u = np.array([math.cos(b), math.sin(b)])
    l = Wand([tuple(np.array(c) + u * 2.62 - np.array([u[1], -u[0]]) * .42), tuple(np.array(c) + u * 2.62 + np.array([u[1], -u[0]]) * .42)])
    o = Op(.42, .46, 22.30, 22.95)
    g.fenster(l, o, .06, cols=2, rows=2, bar=.03, rahmen=.04, holz='Rahmen', mat='Zink', **N0)
    g.panel(l, 0, .84, 21.95, 23.10, [o], 0, 'Zink', **N0)
    wangen(g, l, 0, .84, 21.95, 23.10, -1.2, 0, 'Zink', **N0)
    for q in (0, 1):
        g.dach('Zink', [_r(l, -.12 + q * 1.08, 23.06, .14), _r(l, .42, 23.38, .14), _r(l, .42, 23.38, -1.3), _r(l, -.12 + q * 1.08, 23.06, -1.3)], **N0)
    g.poly('Zink', [_r(l, 0, 23.10, .01), _r(l, .84, 23.10, .01), _r(l, .42, 23.36, .01)], n=(l.n[0][0], 0, l.n[0][1]), **N0)


def schraegfenster(g, w, s, y, br, ho, steig, wand, stein, kw, ks):
    """Fenster, dessen Gewände der Treppensteigung folgt: Parallelogramm in rechteckigem Wandausschnitt"""
    b = br / 2
    kante = lambda q: steig * q / b                                # Höhenversatz an der Stelle q ab der Mitte
    P = lambda e: [(s - b - e, y - e + kante(-b - e)), (s - b - e, y + ho + e + kante(-b - e)), (s + b + e, y + ho + e + kante(b + e)), (s + b + e, y - e + kante(b + e))]
    a, c = P(0), P(.20)
    g.sweep(stein, a, [(.20, 0), (.20, .07), (.14, .08), (.03, .04), (0, .03), (0, -.22)], w=w, plane='v', closed=True, **ks)
    xy = np.array([(p[0], p[1]) for p in a])
    V, N = w.map(xy[:, 0], xy[:, 1], np.full(4, -.20), np.tile([0, 0, 1.0], (4, 1)))
    g.add('GlasHaus', V, N, np.stack([xy[:, 0] - s + 64 * 7, xy[:, 1] - y + 64 * 2], 1), [(0, 2, 1), (0, 3, 2)], age=ho / 12, ash=br / 8)
    g.sweep('Rahmen', a, [(0, -.16), (-.06, -.16), (-.06, -.20)], w=w, plane='v', closed=True, **N0)
    g.box(w, s - .022, s + .022, y + .02, y + ho - .02, -.20, -.165, 'Rahmen', faces='flr', **N0)
    o = [(s - b - .24, y - .30), (s - b - .24, y + ho + .30), (s + b + .24, y + ho + .30), (s + b + .24, y - .30)]
    # Wandrest zwischen rechteckigem Ausschnitt und schrägem Gewände
    for p, q, u, v in zip(o, o[1:] + o[:1], c, c[1:] + c[:1]):
        X = np.array([p, q, v, u])
        V, N = w.map(X[:, 0], X[:, 1], np.zeros(4), np.tile([0, 0, 1.0], (4, 1)))
        g.add(wand, V, N, X, [(0, 1, 2), (0, 2, 3)], **kw)


def eckturm(g):
    """dunkler Rundturm an der Terrassenecke mit grüner Kupferhaube"""
    c, r = O_.xz(16.40, .73), 1.95
    a0 = math.degrees(math.atan2(-O_.n[0][1], -O_.n[0][0]))        # Naht in der Hauswand
    w = kreis(c, r, 36, math.radians(a0))
    # Winkel ab Naht, von links nach rechts: 117 schaut nach Süden, 180 zum Stallhof, 245 zur Terrasse
    ops = []
    g.raum = 2
    for gr, y in ((117, 6.75), (117, 10.05)):
        s = r * math.radians(gr)
        schraegfenster(g, w, s, y, .72, 1.10, .30, DK, SH, KD, SW)
        ops.append(Op(s, .72 + .48, y - .30, y + 1.40))
    unten = []
    for gr, br, y0, y1, rand in ((88, .62, 1.05, 3.02, .13), (88, .62, 3.30, 3.62, .13), (196, .26, .86, 1.42, .04)):       # Turmtür an der Rampe, Oberlicht, Luke
        s = r * math.radians(gr)
        o = Op(s, br, y0, y1)
        g.fenster(w, o, .24, frame=[(rand, 0), (rand, .06), (.02, .06), (0, .03)], mat=SH, glas=None, holz=None, **SW)
        V = Wand([w.xz(s - br / 2, -.2), w.xz(s + br / 2, -.2)])
        if y1 - y0 > 1.5:
            tuer(g, V, V.L / 2, V.L, y0, y1, 0, 1, 3, 'TuerDunkel')
        else:
            g.rect(V, 0, V.L, y0, y1, 0, 'Eisen', **N0)
            gitter_(g, V, Op(V.L / 2, V.L, y0, y1), .08, .10)
        unten.append(o)
    g.rect(w, r * math.radians(88) - .44, r * math.radians(88) + .44, 3.14, 3.18, .06, SH, **SW)
    s = r * math.radians(245)
    o = Op(s, .78, TB, 11.10)
    g.fenster(w, o, .20, frame=[(.14, 0), (.14, .05), (0, .02)], mat=SH, glas=None, holz=None, **SW)
    V = [w.xz(s - .39, -.16), w.xz(s + .39, -.16)]
    tuer(g, Wand(V), .39, .76, TB, 11.08, 0, 1, 3, 'TuerHolz')
    ops.append(Op(s, .78, TB, 11.10))
    g.raum = 0
    k = r * math.radians(88)
    lochwand(g, w, 0, w.L, 4.2, 11.95, ops, mat=DK, **KD)
    lochwand(g, w, 0, w.L, 1.75, 4.2, [Op(k, .62, 1.75, 3.02), unten[1]], mat=DK, **KD)
    lochwand(g, w, 0, w.L, FUSS, 1.75, [Op(k, .62, 1.05, 1.75), unten[2]], mat=GR, age=.45, ash=0)
    g.lathe(SH, c, [(r, 11.80), (r + .05, 11.82), (r + .06, 11.92), (r + .12, 11.94), (r + .13, 12.03), (r + .24, 12.12), (r + .26, 12.26), (r, 12.30)], 40, age=.35, ash=0)
    alt, g.grp = g.grp, 'nah'
    n = int(w.L / .15)
    for i in range(n):                                             # Eierstab
        g.scheibe(w, w.L * (i + .5) / n, 11.985, [(.058, .10), (.045, .16), (0, .175)], 6, SH, sq=(.9, 1.0), **SW)
    g.grp = alt
    P = [(r + .30, 12.28), (r + .31, 12.33), (r + .06, 12.44), (r - .16, 12.64), (r - .30, 12.92), (r - .52, 13.20), (r - .92, 13.44), (r - 1.45, 13.60), (.10, 13.68)]
    g.lathe('Kupfer', c, P, 40, age=.18, ash=1.0)
    for i in range(16):
        a = math.radians(22.5 * i)
        g.tube('Kupfer', [(c[0] + (q + .01) * math.cos(a), y, c[1] + (q + .01) * math.sin(a)) for q, y in P[1:-1]], .020, 4, age=.7, ash=0)
    g.lathe('Kupfer', c, [(.11, 13.66), (.05, 13.80), (.03, 14.02)], 10, age=.4, ash=0)
    g.lathe('Messing', c, [(.03, 14.0), (.10, 14.06), (.125, 14.15), (.10, 14.24), (.02, 14.29), (.015, 14.55), (0, 14.6)], 12, **N0)


# ---------- Terrasse
JT, T0 = 4.32, 4.35                                               # Achsmaß der zehn Fenster, erste Achse


def uv_(name, u, v):
    x, y, b, h = FELD[name][:4]
    return np.stack([(x + .5 + np.asarray(u) * (b - 1)) / BILDER, (y + h - .5 - np.asarray(v) * (h - 1)) / BILDER], -1)


def diamant(g, w, s0, s1, y0, y1, loecher):
    """gemalte Diamantquader: Kacheln aus dem Bilderbogen, an Türen und Luken ausgespart"""
    n = int(round((s1 - s0) / 1.96))
    b, h = (s1 - s0) / n, .98
    xs = sorted({round(s0 + b * i, 4) for i in range(n + 1)} | {x for l in loecher for x in l[:2]})
    ys = sorted({round(y1 - h * j, 4) for j in range(int((y1 - y0) / h) + 2) if y1 - h * j > y0} | {y0} | {y for l in loecher for y in l[2:] if y0 < y < y1})
    V, U, F = [], [], []
    for a, c in zip(xs[:-1], xs[1:]):
        for e, f in zip(ys[:-1], ys[1:]):
            m, k = (a + c) / 2, (e + f) / 2
            if any(l[0] < m < l[1] and l[2] < k < l[3] for l in loecher):
                continue
            i, j = math.floor((m - s0) / b), math.floor((y1 - k) / h)
            q = len(V)
            for s, y in ((a, e), (c, e), (c, f), (a, f)):
                V.append((s, y))
                U.append(((s - s0) / b - i, 1 - ((y1 - y) / h - j)))
            F += [(q, q + 1, q + 2), (q, q + 2, q + 3)]
    V, U = np.array(V), np.clip(np.array(U), 0, 1)
    X, N = w.map(V[:, 0], V[:, 1], np.full(len(V), .012), np.tile([0, 0, 1.0], (len(V), 1)))
    g.add('Sgraffito', X, N, uv_('diamant', U[:, 0], U[:, 1]), F, age=.3, ash=0)


def terrassenfenster(g, w, s):
    o = Op(s, 1.16, 7.06, 8.02)
    g.fenster(w, o, .38, frame=[(.27, 0), (.27, .07), (.20, .09), (.17, .05), (.03, .05), (0, .02)], mat=SH, cols=2, rows=2, bar=.04, rahmen=.07, **SW)
    return Op(s, 1.16, 7.06, 8.02)


def grossbogen(g, w, c):
    """vermauerter Bogen der alten Rüstkammer: Quaderrahmen, eisernes Kreuz, Rautengitter vor dem Glas"""
    o = Op(c, 3.40, 3.18, 4.02, 'arch', n=22)
    g.fenster(w, o, .36, cols=2, rows=1, bar=.075, rahmen=.09, mat=SH, holz='Rahmen', **SW)
    g.box(w, o.a, o.b, 4.02, 4.13, -.34, -.24, 'Rahmen', faces='ftb', **N0)
    netz(g, w, o, -.27, .19, 1.7)
    n = 15
    for i in range(n):
        a0, a1 = math.pi * i / n + .009, math.pi * (i + 1) / n - .009
        ra = 1.70 + (.60 if i % 2 == 0 else .47)
        P = [(c - q * math.cos(a), 4.02 + q * math.sin(a)) for q, a in ((1.70, a0), (ra, a0), (ra, a1), (1.70, a1))]
        g.sweep(SH, P, [(0, 0), (0, .035), (-.02, .05)], w=w, plane='v', closed=True, **SW)
        g.poly(SH, [_r(w, *p, .05) for p in P], n=(w.n[0][0], 0, w.n[0][1]), age=.16 + .10 * (i * 7 % 5) / 5, ash=0)
    for q in (-1, 1):
        for y0, y1 in ((3.18, 3.60), (3.615, 4.01)):
            a = c + q * 1.70
            b = c + q * (JT / 2 - .006)
            g.box(w, min(a, b), max(a, b), y0, y1, 0, .05, SH, c=.015, **SW)
    return o


def gelaender(g, w, s0, s1, y=TB + .02, d=.0):
    """Stabgeländer der Terrasse mit Streben nach innen"""
    n = max(1, int(round((s1 - s0) / 1.95)))
    for i in range(n + 1):
        s = min(max(s0 + (s1 - s0) * i / n, s0 + .025), s1 - .025)
        g.box(w, s - .022, s + .022, y - .05, y + 1.02, d - .022, d + .022, 'Eisen', faces='flrb', **N0)
        g.box(w, s - .012, s + .012, y - .05, y + 1.0, d - .024, d - .022, 'Eisen', **N0)
        g.tube('Eisen', [_r(w, s, y + .62, d - .02), _r(w, s, y - .02, d - .42)], .014, 5, **N0)
    for y0, y1, b in ((y + 1.0, y + 1.045, .026), (y + .86, y + .885, .012), (y + .10, y + .13, .014)):
        g.box(w, s0, s1, y0, y1, d - b, d + b, 'Eisen', faces='flrtb', **N0)
        g.rect(Wand([w.xz(s1, d - b), w.xz(s0, d - b)]), 0, s1 - s0, y0, y1, 0, 'Eisen', **N0)
    alt, g.grp = g.grp, 'nah'
    m = int((s1 - s0) / .125)
    for i in range(1, m):
        s = s0 + (s1 - s0) * i / m
        g.box(w, s - .007, s + .007, y + .11, y + .87, d - .007, d + .007, 'Eisen', faces='flr', **N0)
        g.rect(Wand([w.xz(s + .007, d - .007), w.xz(s - .007, d - .007)]), 0, .014, y + .11, y + .87, 0, 'Eisen', **N0)
    g.grp = alt


def terrasse(g):
    w = T_
    achsen = [T0 + JT * i for i in range(10)]
    g.raum = 5
    ops = [terrassenfenster(g, w, s) for s in achsen] + [grossbogen(g, w, s) for s in achsen[:4]]
    lochwand(g, w, 0, w.L, 3.05, 8.5, ops, mat=DK, **KD)
    # Tür und Luken im gemalten Sockel
    tm = T0 + 2 * JT
    loch = [(tm - .66, tm + .66, FUSS, 2.14)] + [(s - .17, s + .17, 1.55, 1.87) for s in (9.1, 17.8, 24.4)]
    diamant(g, w, .0, w.L, -.48, 2.96, loch)
    o = Op(tm, .84, FUSS, 1.94)
    g.fenster(w, o, .30, frame=[(.24, -.02), (.24, .06), (.04, .07), (0, .03)], mat=SH, glas=None, holz=None, age=.5, ash=0)
    tuer(g, w, tm, .84, -.42, 1.94, -.24, 1, 3, 'TuerHolz')
    g.box(w, o.a - .24, o.b + .24, FUSS, -.40, -.3, .10, 'Granit', faces='flrt', **N0)
    for s in (9.1, 17.8, 24.4):
        o = Op(s, .30, 1.57, 1.85)
        g.fenster(w, o, .25, d=.012, glas=None, holz=None, frame=[(.03, 0), (0, 0)], mat=SH, **SW)
        g.rect(w, o.a, o.b, o.y0, o.y1, -.23, 'Eisen', **N0)
    for a, b in ((0, tm - .66), (tm + .66, w.L)):
        g.box(w, a, b, FUSS, -.47, 0, .045, 'Granit', faces='flrt', **N0)
    stirn(g)
    # umlaufende Gliederung: Leiste über dem Sockel, Fensterbankgesims, Kranz mit Eierstab
    U = [Q_.xz(0, 0), TC, TW]
    g.sweep(SH, [Q_.xz(4.05, 0), TC, TW], [(0, 2.94), (.035, 2.95), (.05, 3.02), (.05, 3.15), (.02, 3.18), (0, 3.18)], **SW)
    g.sweep(SH, U, [(0, 6.72), (.05, 6.73), (.06, 6.80), (.10, 6.84), (.11, 6.92), (.03, 6.96), (0, 6.96)], **SW)
    g.sweep(SH, U, [(0, 8.42), (.05, 8.43), (.06, 8.60), (.17, 8.63), (.20, 8.72), (.34, 8.80), (.36, 9.02), (.33, 9.08), (-.25, 9.10)], caps=True, age=.36, ash=0)
    alt, g.grp = g.grp, 'nah'
    for f in (Q_, T_):
        n = int(f.L / .16)
        for i in range(n):
            s = f.L * (i + .5) / n
            g.scheibe(f, s, 8.555, [(.062, .05), (.048, .115), (0, .135)], 6, SH, sq=(.9, 1.0), **SW)
    g.grp = alt
    # Belag, Innenkante zum Lichthof und Geländer
    ring = [Q_.xz(0, 0), TC, TW, HN, L_.xz(L_.L, 0), K3, K1, O_.xz(16.6, 0)]
    g.poly('Platten', [(x, TB, z) for x, z in ring], n=(0, 1, 0), age=.5, ash=1.0)
    g.raum = 0
    ops = [paar(g, L_, s - 1.4, s + 1.4, *OG1, 2) for s in (4.2, 9.4, 14.6)]
    lochwand(g, L_, 0, L_.L, FUSS, TB - .1, ops, mat=WS, age=.4, ash=0)
    g.sweep(SH, [(0, 0), (L_.L, 0)], [(0, TB - .16), (.06, TB - .15), (.08, TB + .01), (-.2, TB + .02)], w=L_, age=.45, ash=0)
    gelaender(g, L_, .1, L_.L - .1, d=-.10)
    a = Wand([Q_.xz(0, -.0), TC])
    gelaender(g, a, .35, a.L + .19, d=.19)
    gelaender(g, T_, -.19, T_.L - .1, d=.19)


def stirn(g):
    """Schmalseite der Terrasse neben dem Rundturm: Tür im Bogengewände, Gitterfenster, darüber ein Terrassenfenster"""
    w = Q_
    v = lambda s: s - 17.0                                         # Achsen in der Zählung der Hauswand gemessen
    t = 20.86 - 17.0
    f = terrassenfenster(g, w, v(20.25))
    lochwand(g, w, 0, w.L, 3.05, 8.5, [f], mat=DK, **KD)
    k = Op(v(18.22), .82, 1.52, 2.66)
    g.fenster(w, k, .30, frame=[(.26, 0), (.26, .06), (.03, .05), (0, .02)], mat=SH, cols=2, rows=2, bar=.035, rahmen=.05, **SW)
    gitter_(g, w, k, -.08, .15)
    o = Op(t, .92, FUSS, 1.98, 'arch', n=14)
    o.rise = .02                                                   # Türsturz gerade, das Gewände darüber halbrund geschlossen
    o.top = 2.0
    g.fenster(w, Op(t, .92, FUSS, 2.0), .34, glas=None, holz=None, mat=SH, **SW)
    g.panel(w, t - .80, t + .80, FUSS, 2.42, [Op(t, .92, FUSS, 2.0)], .06, SH, **SW)
    b = Op(t, 1.60, 2.42, 2.42, 'arch')
    s = b.ss()
    g.between(w, s, np.full_like(s, 2.42), b.hi(s), .06, SH, **SW)
    g.sweep(SH, [(t - .80, FUSS)] + [(float(x), float(y)) for x, y in zip(s, b.hi(s))] + [(t + .80, FUSS)], [(0, 0), (0, .10), (-.09, .11), (-.12, .06)], w=w, plane='v', **SW)
    g.sweep(SH, [(float(t + (x - t) * .62), float(2.42 + (y - 2.42) * .62)) for x, y in zip(s, b.hi(s))], [(0, .06), (0, .085), (-.05, .085), (-.05, .06)], w=w, plane='v', **SW)
    tuer(g, w, t, .92, -.42, 1.70, -.28, 1, 3, 'TuerHolz')
    g.rect(w, t - .46, t + .46, 1.70, 2.0, -.30, 'GlasHaus', **N0)
    g.box(w, t - .46, t + .46, 1.67, 1.74, -.30, -.2, 'TuerHolz', faces='ftb', **N0)
    g.box(w, t - .80, t + .80, FUSS, -.40, -.3, .14, 'Granit', faces='flrt', **N0)
    lochwand(g, w, 0, t - .80, FUSS, 3.05, [Op(v(18.22), .82, 1.52, 2.66)], mat=GR, age=.40, ash=0)
    g.rect(w, t - .80, t + .80, 2.42, 3.05, 0, GR, **KD)
    g.rect(w, t + .80, w.L, FUSS, 3.05, 0, SH, **SW)
    g.sweep(SH, [(v(17.35), 0), (t - .78, 0)], [(0, 2.90), (.05, 2.92), (.07, 3.02), (.02, 3.06), (0, 3.06)], w=w, caps=True, **SW)


def lichthof(g):
    ring = [HN, L_.xz(L_.L, 0), K4, HW, G_.xz(0, 0)]
    g.poly('Pflaster', [(x, -.80, z) for x, z in ring], n=(0, 1, 0), age=.5, ash=1.0)


def kollision(g):
    g.kol([A, C, K1, K3, K4, HW, G_.xz(0, 0), HN, TW, W_.xz(0, 0)], FUSS, E0)
    g.kol([Q_.xz(0, 0), TC, TW, HN, L_.xz(L_.L, 0), K3, K1, O_.xz(16.6, 0)], FUSS, TB)
    x, z = O_.xz(16.40, .73)
    g.kol([(x + 1.95 * math.cos(a), z + 1.95 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 9)[:-1]], FUSS, 12.3)
    for q in (Q_, T_):                                             # Geländer
        a, b = q.xz(0, .19), q.xz(q.L, .19)
        P = [(a[0], TB, a[1]), (b[0], TB, b[1]), (b[0], TB + 1.0, b[1]), (a[0], TB + 1.0, a[1])]
        g.col += [P[0], P[1], P[2], P[0], P[2], P[3], P[0], P[2], P[1], P[0], P[3], P[2]]
    m = tuple((np.array(K1) + np.array(K3)) / 2)
    h = lambda p, y: (p[0], y, p[1])
    for a, b, c, d, f in ((K1, C, S_.xz(44.72, 0), m, FI), (S_.xz(44.72, 0), K4, K3, m, FI), (A, C, S_.xz(44.72, -5.83), S_.xz(7.1, -5.83), FS), (HW, K4, S_.xz(44.72, -5.83), S_.xz(7.1, -5.83), FS), (NW, A, W_.xz(GW, -7.65), W_.xz(0, -7.65), FI)):
        P = [h(a, E0), h(b, E0), h(c, f), h(d, f)] if (a, b) != (S_.xz(44.72, 0), K4) else [h(K4, E0), h(K3, E0), h(m, FI), h(S_.xz(44.72, 0), FI)]
        g.col += [P[0], P[1], P[2], P[0], P[2], P[3]]


# Berichtigung der Höhen nach der amtlichen Befliegung: (Höhe im Bauplan, Verschiebung)
HOEHEN = [(.8, 0), (22.5, -.30)]


@gehoben(HOEHEN, oy=OY)
def bau():
    g = Geo()
    gasse(g)
    schlossstrasse(g)
    stallhofseite(g)
    bloecke(g)
    nordgiebel(g)
    hofseiten(g)
    dach(g)
    t1, t2 = E_(571.3, -233.4), E_(554.3, -241.0)
    # Die Naht liegt im Südwesten in den Dächern, die Fenster sitzen zur Terrasse und zum Lichthof hin
    treppenturm(g, t1, 70, [(112, 19.35, 0), (180, 19.35, 0), (146, 13.2, 1), (146, 9.2, 1), (146, 4.9, 1)], -1.0, True)
    treppenturm(g, t2, 70, [(180, 19.35, 0), (248, 19.35, 0), (214, 13.2, 1), (214, 9.2, 1)], -1.0, False)
    eckturm(g)
    terrasse(g)
    lichthof(g)
    kollision(g)
    return g
