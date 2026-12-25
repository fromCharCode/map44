"""Langer Gang im Stallhof (1586 bis 1588): Bogengang auf toskanischen Säulen, darüber die Galerie mit Sgraffito, außen die Wand
des Fürstenzugs.

Grundriss LoD2. Die LoD2-Traufe (16,5 m) liegt rund drei Meter zu hoch: Jochbreite 5,6025 m (18 Joche auf der Baulänge), die
Anschlusshöhen am Johanneum und das Bild des Fürstenzugs ergeben übereinstimmend 13,4 m. Der Fürstenzug selbst ist ein Bild aus
landmarks.gd, er hängt mit der Oberkante 12,8 m in 9 cm Abstand vor der Wand A_; hier entstehen davor die Fenstergewände.

s läuft je Seite von links nach rechts, von außen gesehen; d nach außen; y Meter über der Spielnull.
"""
import math
import numpy as np
import lmlib
from lmlib import *
from stadtlib import *
from sgraffito import FELD, N as BILDER

OX, OZ = 614.0, -247.0
INFO = {"file": "langer_gang.glb", "x": OX, "z": OZ, "yaw": 0.0, "teilhoehe": 30.0, "zelle": 24.0, "boden": -.15,
        "notes": "Langer Gang mit Bogengang, Sgraffito und Gewänden am Fürstenzug: Grundriss LoD2, Höhen aus Fotos vermessen."}
E_ = lambda x, z: (x - OX, z - OZ)
W0, W1, R1, R0 = E_(570.22, -272.33), E_(653.90, -216.05), E_(657.98, -220.14), E_(573.52, -277.23)
NQ, HO = E_(653.1, -215.3), E_(657.0, -203.1)         # Westseite des Johanneumsflügels, davor steht der Endbogen
B_, A_ = Wand([W0, W1]), Wand([R1, R0])
JO = 5.6025                                            # Jochbreite, Säule 0 steht unter der Sonnenuhr
SK = [56.02 + JO * k for k in range(-10, 9)]
KIES, BOD, ABA, KAE, GU = -.25, -.12, 4.30, 4.43, 7.44  # Kies, Gangboden, Abakus, Bogenkämpfer, Unterkante Gurtgesims
RA = 2.375                                             # Halbmesser der Arkadenbögen
F0, F1, FE, TR = 7.80, 8.66, 8.87, 12.775              # Fries, Fensterbank, Fuß der Galerie, Unterkante Traufgesims
DI, DR = -.62, -4.87                                   # Innenseite der Arkade, Rückwand des Gangs
TRAUF, TRAUFH, FIRST, AUS = 13.38, 14.05, 17.2, .50     # Traufe an der Augustusstraße und am Stallhof, First: Befliegung
WS, DK, SH = 'PutzWeiss', 'Sgraffito', 'SteinHell'
KW = dict(age=.22, ash=0)
ST = dict(age=.22, ash=0)                              # helles Gewände der Hofseite
SD = dict(age=.82, ash=0)                              # geschwärzter Sandstein der Straßenseite
FZ = 12.8                                              # Oberkante des Fürstenzugbildes
# Fensterpaare der Straßenseite: Mitte und Giebelbreite aus dem Bild abgelesen (es ist nicht ganz gleichmäßig zusammengesetzt)
SF = [(5.42, 3.62), (11.11, 3.60), (16.97, 3.63), (22.77, 3.71), (28.66, 3.67), (34.50, 3.62), (40.25, 3.52), (45.84, 3.45), (51.14, 3.36), (56.38, 3.45),
      (61.69, 3.35), (66.97, 3.40), (72.25, 3.28), (77.43, 3.32), (82.65, 3.22), (87.65, 3.14), (92.87, 3.09), (98.26, 3.05)]
ECHT = (1, 9, 17)                                      # verglast, darüber die großen Zwerchhäuser; die übrigen sind gemalte Blindfenster
SAEULEN = ((27.8, 8.25), (28.3, 13.5))                 # Ringstechsäulen (s, d): aus zwei gemeinsam gelösten Aufnahmen, geeicht an Arkade und Terrassenmauer
ANSICHTEN = {
    'hof': ((615, 1.6, -228), (606, 6.5, -247), 74, (215, 42)), 'joch': ((607.5, 1.6, -236.5), (612, 6.8, -245), 70, (215, 42)),
    'schraeg': ((579, 1.6, -251), (640, 6, -227), 62, (215, 42)), 'innen': ((578, 1.7, -269.6), (640, 3.4, -227.8), 70, (215, 30)),
    'ende': ((638, 1.7, -221), (656, 4.6, -215), 74, (240, 45)), 'strasse': ((668, 1.6, -231), (640, 7, -237), 74, (30, 40)),
    'fenster': ((641, 7.5, -245), (636.5, 10.5, -236), 66, (30, 40)), 'giebel': ((655, 9, -243), (646, 14.5, -230), 58, (30, 40)),
    'luft': ((600, 42, -205), (614, 8, -247), 60, (215, 45)), 'saeule': ((582.5, 1.7, -238), (586.6, 3.2, -247), 58, (215, 42)),
    'west': ((590, 1.7, -262), (571, 5, -275), 72, (215, 42)),
}


# ---------- Bilder aus dem Bilderbogen
def uv_(name, u, v):
    """u, v 0..1 im Feld, v nach oben"""
    x, y, b, h = FELD[name][:4]
    return np.stack([(x + .5 + np.asarray(u) * (b - 1)) / BILDER, (y + h - .5 - np.asarray(v) * (h - 1)) / BILDER], -1)


def bild(g, w, name, s0, s1, y0, y1, d, **k):
    S, Y = np.meshgrid([s0, s1], [y0, y1], indexing='ij')
    N = np.zeros(S.shape + (3,))
    N[..., 2] = 1
    V, N = w.map(S, Y, np.full(S.shape, d), N)
    g.grid(DK, V, N, uv_(name, (S - s0) / (s1 - s0), (Y - y0) / (y1 - y0)), age=.3, ash=0, **k)


class dunkel:
    """glatter Anthrazitputz: Alles, was darin mit dem Werkstoff Sgraffito entsteht, liest den leeren Streifen des Bilderbogens"""

    def __init__(self, g, s0):
        self.g, self.s0, self.roh = g, s0, g.add

    def __enter__(self):
        def add(mat, V, N, UV, F, **k):
            if mat == DK:
                U = np.asarray(UV, float).reshape(-1, 2)
                UV = np.stack([.015 + .44 * np.clip((U[:, 0] - self.s0) / JO, 0, 1), .996 - .045 * np.clip(U[:, 1] / 13, 0, 1)], 1)
            self.roh(mat, V, N, UV, F, **k)
        self.g.add = add

    def __exit__(self, *a):
        self.g.add = self.roh


def oval_(g, w, name, s, y, a, b, d, bauch=0.0, ringe=3, segs=28, m=1.0):
    """gewölbtes Oval mit Bild (Wappenschild, Zifferblatt)"""
    if lmlib.GROB:
        ringe, segs = 1, 8 if lmlib.FLACH else 12
    r, t = np.meshgrid(np.linspace(0, 1, ringe + 1), np.linspace(0, 2 * math.pi, segs + 1), indexing='ij')
    X, Y = r * np.cos(t), r * np.sin(t)
    N = np.stack([X * 2 * bauch / a, Y * 2 * bauch / b, np.ones_like(X)], -1)
    N = N / np.linalg.norm(N, axis=-1, keepdims=True)
    V, N = w.map(s + a * X, y + b * Y, d + bauch * (1 - r ** 2), N)
    g.grid(DK, V, N, uv_(name, .5 + .5 * m * X, .5 + .5 * m * Y), age=.2, ash=0)


# ---------- Bauteile
def saeule(g, w, s, d, **k):
    k = k or KW
    g.box(w, s - .50, s + .50, KIES - .3, BOD + .02, d - .50, d + .50, 'Stone', faces='flrtb', c=.02, age=.45, ash=0)
    g.lathe(WS, (s, d), [(.44, BOD + .02), (.475, BOD + .06), (.475, BOD + .12), (.44, BOD + .17), (.395, BOD + .19), (.385, BOD + .235), (.36, BOD + .30)], 22, w=w, **k)
    g.lathe(WS, (s, d), [(.36, BOD + .30), (.362, 1.2), (.352, 2.3), (.325, 3.72)], 22, w=w, **k)
    g.lathe(WS, (s, d), [(.325, 3.72), (.365, 3.74), (.365, 3.80), (.322, 3.83), (.322, 3.97), (.36, 3.99), (.37, 4.03), (.43, 4.10), (.45, 4.15)], 22, w=w, **k)
    g.box(w, s - .49, s + .49, 4.15, 4.25, d - .49, d + .49, WS, **k)
    g.box(w, s - .515, s + .515, 4.25, ABA, d - .515, d + .515, WS, **k)


def giebel_(g, w, c, b, y0, y1, d, k, mat='Stone', aus=.17, h=.13, blech=False):
    """Dreiecksgiebel: waagerechtes Gesims und zwei ansteigende, b halbe Breite"""
    g.sweep(mat, [(c - b + aus, d), (c + b - aus, d)], [(0, y0), (.05, y0), (.06, y0 + .04), (aus - .03, y0 + .07), (aus, y0 + .09), (aus, y0 + h), (0, y0 + h + .02)], w=w, caps=True, **k)
    for q in (-1, 1):
        P = [(c + q * b, y0 + h * .55), (c, y1)]
        g.sweep(mat, P if q < 0 else P[::-1], [(0, d + aus + .02), (-.045, d + aus + .015), (-.07, d + aus - .03), (-.10, d + .07), (-.13, d + .06), (-.13, d)], w=w, plane='v', caps=True, **k)
    # Abdeckung der Schrägen
    for q in (-1, 1):
        a, e = (c + q * b, y0 + h * .55), (c, y1)
        n = np.array([q * (e[1] - a[1]), abs(e[0] - a[0])]); n = n / np.hypot(*n)
        S, Y = np.array([[a[0]] * 2, [e[0]] * 2]), np.array([[a[1]] * 2, [e[1]] * 2])
        D = np.array([[d - .02, d + aus + .02]] * 2)
        V, N = w.map(S, Y, D, np.broadcast_to([n[0], n[1], 0.0], (2, 2, 3)))
        g.grid('Zink' if blech else mat, V, N, np.stack([S, D], -1), **k)


def bleinetz(g, w, o, d):
    """Butzenscheiben: Bleiruten als feines Netz, nur aus der Nähe"""
    alt, g.grp = g.grp, 'nah'
    for i in range(1, 8):
        x = o.a + .07 + (o.w - .14) * i / 8
        g.box(w, x - .004, x + .004, o.y0 + .07, o.y1 - .07, d, d + .008, 'Eisen', faces='f', **N0)
    n = int(round((o.y1 - o.y0) / .125))
    for j in range(1, n):
        y = o.y0 + (o.y1 - o.y0) * j / n
        g.box(w, o.a + .07, o.b - .07, y - .004, y + .004, d, d + .008, 'Eisen', faces='f', **N0)
    g.grp = alt


def fensterpaar(g, c):
    """Hofseite: zwei Fenster in profiliertem Gewände unter einem Dreiecksgiebel mit gemalter Füllung"""
    w, ops = B_, []
    for q in (-.72, .72):
        o = Op(c + q, .97, 9.03, 10.98)
        g.fenster(w, o, .20, frame=[(.21, 0), (.21, .075), (.15, .085), (.12, .05), (.05, .045), (.02, .03), (0, .03)], cols=2, rows=1, bar=.045, rahmen=.07, glas='GlasHaus', holz='FensterRot', **ST)
        g.box(w, o.a, o.b, 10.22, 10.29, -.18, -.10, 'FensterRot', faces='ftb', **N0)
        g.box(w, o.a, o.b, 9.55, 9.58, -.18, -.135, 'FensterRot', faces='ftb', **N0)
        bleinetz(g, w, o, -.178)
        ops.append(o)
    g.rect(w, c - .025, c + .025, 9.03, 11.19, .075, SH, **ST)
    g.box(w, c - 1.47, c + 1.47, 8.89, 9.03, 0, .15, SH, faces='flrt', **ST)
    g.box(w, c - 1.42, c + 1.42, 11.19, 11.36, 0, .06, SH, faces='flrt', **ST)
    giebel_(g, w, c, 1.57, 11.36, 12.12, .02, ST, SH, blech=True)
    x = 1.34
    V, N = w.map(np.array([c - x, c + x, c]), np.array([11.48, 11.48, 11.98]), np.full(3, .035), np.tile([0, 0, 1.0], (3, 1)))
    g.add(DK, V, N, uv_('giebel', np.array([0, 1, .5]), np.array([0, 0, 1.0])), [(0, 1, 2)], age=.2, ash=0)
    return ops


def zwickel(g, w, c, r, b, oben, d):
    """weißes Feld zwischen Bogen, Wandvorlage und Gurt; b = halbe Weite bis zur Vorlage"""
    x0 = math.sqrt(max(0.0, r * r - (oben - KAE) ** 2)) if oben - KAE < r else 0.0
    x = np.linspace(max(x0, .42), b, 12)
    for q in (-1, 1):
        lo = KAE + np.sqrt(np.maximum(0, r * r - x * x))
        s = c + q * x
        i = np.argsort(s)
        g.between(w, s[i], lo[i], np.full(12, oben), d, WS, **KW)


def bogenfront(g, w, c, r, b, d=0.0):
    """Arkadenbogen mit profilierter Archivolte, dunklem Ring und Zwickelfeldern; Leibung bis zur Innenseite"""
    o = Op(c, 2 * r, ABA, KAE, 'arch', n=26)
    with dunkel(g, c - b):
        g.panel(w, c - b, c + b, ABA, GU, [o], d, DK, age=.3, ash=0)
    g.sweep(WS, o.contour(), [(.31, d), (.31, d + .045), (.25, d + .055), (.23, d + .035), (.10, d + .03), (.08, d + .015), (0, d + .012), (0, d + DI)], w=w, plane='v', **KW)
    zwickel(g, w, c, r + .31 + .17, b - .41, GU - .13, d + .006)
    return o


def vorlage(g, w, s, k, d=0.0):
    """Wandvorlage über der Säule: Jagdtrophäe, darüber das Wappen in dunkler Kartusche"""
    g.box(w, s - .31, s + .31, ABA, GU, d, d + .12, WS, faces='flr', **KW)
    x, z = w.xz(s, d + .11)
    if k % 2:
        g.fig('sh_steinbock', x, 4.48, z, w.yaw(s), 1.0, 'Patina')
    else:
        g.fig('jo_hirsch', x, 4.46, z, w.yaw(s), 1.08, 'Patina')
    g.fig('sh_kartusche', x, 6.27, z, w.yaw(s), 1.10, 'Patina')
    oval_(g, w, 'wappen_%d' % (k * 5 % 8), s, 6.27 + .55, .285, .372, d + .222, .06, m=.98)


GURT = [(0, GU), (.05, GU), (.06, GU + .07), (.10, GU + .10), (.10, GU + .17), (.17, GU + .25), (.22, GU + .28), (.22, F0 - .01), (0, F0 + .03)]
BANK = [(0, F1), (.06, F1), (.07, F1 + .08), (.12, F1 + .11), (.13, FE - .01), (0, FE + .02)]
TRAUFE = [(0, TR), (.05, TR), (.06, TR + .08), (.12, TR + .13), (.14, TR + .22), (.33, TR + .27), (.36, TR + .29), (.36, TR + .42), (.43, TR + .51), (.46, TRAUF - .02), (0, TRAUF)]


def hofseite(g):
    w = B_
    for i in range(18):
        c = (SK[i] + SK[i + 1]) / 2
        a, e = max(0.0, SK[i]), min(w.L, SK[i + 1])
        r, b = RA, JO / 2
        bogenfront(g, w, c, r, b)
        # Fries mit Ranken zwischen den Konsolen
        with dunkel(g, SK[i]):
            for u, v in ((a, c - 2.35), (c + 2.35, e)):
                g.rect(w, u, v, F0, F1, 0, DK, age=.3, ash=0)
            g.rect(w, c - 2.35, c + 2.35, F0, F0 + .03, 0, DK, age=.3, ash=0)
            g.rect(w, c - 2.35, c + 2.35, F1 - .027, F1, 0, DK, age=.3, ash=0)
        bild(g, w, 'fries_a' if i % 2 else 'fries_b', c - 2.35, c + 2.35, F0 + .03, F1 - .027, 0)
        ops = fensterpaar(g, c)
        with dunkel(g, SK[i]):
            g.panel(w, a, e, FE, 11.345, ops, 0, DK, age=.3, ash=0)
        bild(g, w, 'rollwerk', a, e, 11.345, 12.595, 0)
        bild(g, w, 'kette', a, e, 12.595, TR, .015)
    for k, s in enumerate(SK):
        s = min(max(s, .32), w.L - .02)
        if k < 18:
            saeule(g, w, s, DI / 2)
            vorlage(g, w, s, k)
        # Konsole über der Säule: geschweifte Front, die Galerie scheint auf ihr zu ruhen
        g.sweep(SH, [(s - .30, 0), (s - .30, .10), (s + .30, .10), (s + .30, 0)],
                [(0, F0 + .02), (.10, F0 + .02), (.125, F0 + .10), (.10, F0 + .22), (.045, F0 + .34), (.03, F0 + .48), (.055, F0 + .62), (.10, F0 + .72), (.12, F0 + .80), (.11, F1), (0, F1)], w=w, **ST)
        for y, r, d in ((F0 + .12, .062, .19), (F1 - .13, .070, .185)):          # Rollen mit Schnecken an den Enden
            g.tube(SH, [_raum(w, s - .325, y, d), _raum(w, s + .325, y, d)], r, 10, **ST)
            for q in (-1, 1):
                e = Wand([w.xz(s + q * .327, d + .1 * q), w.xz(s + q * .327, d - .1 * q)])
                g.scheibe(e, .1, y, [(r, 0), (r * .6, .012), (r * .5, .0), (r * .25, .014), (0, .016)], 10, mat=SH, **ST)
        for y, h in ((F0 + .43, .10), (F0 + .43, -.10)):                           # Blattwerk in der Kehle
            for q in (-1, 0, 1):
                n = np.array([w.n[0][0], 0, w.n[0][1]])
                t_ = np.array([w.t[0][0], 0, w.t[0][1]])
                up = np.array([0, math.copysign(1.0, h), 0]) * .92 + t_ * q * .38
                g.leaf(np.array(_raum(w, s, y, .135)), n, up / np.linalg.norm(up), .20, .13, .03, mat=SH, nu=2, nv=3, **ST)
    vor = [(s, .74, .12) for s in SK[1:-1]]
    g.sweep(SH, kropf(w, vor), GURT, **ST)
    g.sweep('Kupfer', kropf(w, vor), [(.225, F0 - .02), (.235, F0 - .005), (0, F0 + .035)], age=.3, ash=0)
    g.sweep(SH, kropf(w, [(s, .70, .10) for s in SK[1:-1]]), BANK, **ST)
    g.sweep(SH, [(0, 0), (w.L, 0)], TRAUFE, w=w, **ST)
    # Sonnenuhr über der Säule 0
    s = SK[10]
    oval_(g, w, 'uhr', s, 10.37, 1.06, 1.325, .045, ringe=1, segs=48, m=.985)
    g.scheibe(w, s, 10.37, [(1.13, 0), (1.13, .09), (1.11, .11), (1.06, .10), (1.045, .045)], 48, sq=(1.0, 1.2525), **ST)
    g.tube('Eisen', [(*w.map(np.array([s]), np.array([11.13]), np.array([.05]))[0],), (*w.map(np.array([s + .02]), np.array([10.05]), np.array([.62]))[0],)], .011, 5, **N0)


def gewoelbe(g, w, c, a, d0, d1, k, voll=(1, 1, 1, 1)):
    """Kreuzgrat über einem Feld: zwei Tonnen gleicher Scheitelhöhe, jede nur dort, wo sie die höhere ist"""
    m, b, R = (d0 + d1) / 2, abs(d0 - d1) / 2, 2.52
    fein = (3, 3) if lmlib.FLACH else (4, 5) if lmlib.GROB else (7, 9)
    T, U = np.meshgrid(np.linspace(0, math.pi / 2, fein[0]), np.linspace(-1, 1, fein[1]), indexing='ij')
    ph = T * U
    for q in (-1, 1):
        for quer in (0, 1):
            x, o = (a * np.sin(ph), q * b * np.sin(T)) if not quer else (q * a * np.sin(T), b * np.sin(ph))
            y = KAE + R * np.cos(ph)
            N = np.stack([-np.sin(ph) / (b if quer else a), -np.cos(ph) / R], -1)
            N = N / np.linalg.norm(N, axis=-1, keepdims=True)
            N3 = np.stack([N[..., 0] * (1 - quer), N[..., 1], N[..., 0] * quer], -1)
            V, N3 = w.map(c + x, y, m + o, N3)
            g.grid(WS, V, N3, np.stack([c + x, m + o], -1), **k)


def gang(g):
    """Bogengang innen: Kreuzgratgewölbe, Rückwand mit Bogenblenden, Plattenboden"""
    w = B_
    k = dict(age=.24, ash=0)
    C = Wand([w.xz(w.L, DI), w.xz(0, DI)])                # Innenseite der Arkade
    R = Wand([w.xz(0, DR), w.xz(w.L, DR)])                # Rückwand
    hv = lambda x: KAE + 2.52 * np.sqrt(np.maximum(0, 1 - (x / (JO / 2)) ** 2))
    for i in range(18):
        c = (SK[i] + SK[i + 1]) / 2
        gewoelbe(g, w, c, JO / 2, DI, DR, k)
        # Schildwand über dem Arkadenbogen
        x = RA * np.sin(np.linspace(-math.pi / 2, math.pi / 2, 21))
        g.between(C, w.L - c + x, KAE + np.sqrt(np.maximum(0, RA ** 2 - x ** 2)), hv(x), 0, WS, **k)
        for u in (-1, 1):
            x = np.linspace(RA, JO / 2, 6)
            g.between(C, np.sort(w.L - c + u * x), np.full(6, ABA), hv(x)[::1 if u > 0 else -1], 0, WS, **k)
        # Rückwand: das letzte Joch hat statt der Blende eine kleine Tür mit Fenster darüber
        x = JO / 2 * np.sin(np.linspace(-math.pi / 2, math.pi / 2, 21))
        if i == 17:
            ops = [Op(c - .5, .95, BOD, 1.55, 'arch'), Op(c - .5, .70, 3.0, 3.95)]
            tuer(g, R, c - .5, .95, BOD, 1.62, -.22, 1, 3, 'TuerDunkel')
            g.rect(R, c - 1.0, c, 1.60, 2.10, -.21, 'TuerDunkel', **N0)
            g.fenster(R, ops[0], .22, frame=[(.15, 0), (.15, .04), (0, .04)], glas=None, holz=None, mat=SH, **ST)
            g.fenster(R, ops[1], .22, frame=[(.12, 0), (.12, .04), (0, .04)], cols=2, rows=2, bar=.03, rahmen=.05, glas='GlasHaus', holz='FensterRot', mat=SH, **ST)
            lochwand(g, R, c - JO / 2, c + JO / 2, BOD, KAE, ops, mat=WS, **k)
            g.between(R, c + x, np.full(21, KAE), hv(x), 0, WS, **k)
            continue
        o = Op(c, 3.12, 1.18, 3.52, 'arch', n=22)
        for u in (-1, 1):
            q = np.linspace(o.w / 2, JO / 2, 8)
            g.between(R, np.sort(c + u * q), np.full(8, BOD), hv(q)[::1 if u > 0 else -1], 0, WS, **k)
        q = o.ss()
        g.between(R, q, o.hi(q), hv(q - c), 0, WS, **k)
        g.rect(R, o.a, o.b, BOD, o.y0, 0, WS, **k)
        blende(g, R, o)
        g.box(R, SK[i], SK[i + 1], 1.10, 1.18, 0, .035, WS, faces='ftb', **k)
        if i % 2 == 0 and i:
            g.box(R, SK[i] - .07, SK[i] + .07, 2.05, 2.42, 0, .12, 'Eisen', **N0)
    # Stirnwand am Georgenbau mit Bogentür und Fenster
    e = Wand([w.xz(.02, DI), w.xz(.02, DR)])
    t, f = Op(2.1, 1.15, BOD, 1.75, 'arch'), Op(2.1, 1.0, 3.55, 5.0)
    tuer(g, e, 2.1, 1.15, BOD, 1.85, -.20, 1, 3, 'TuerHolz')
    g.fenster(e, t, .20, glas=None, holz=None, mat=WS, **k)
    g.fenster(e, f, .20, cols=2, rows=2, bar=.04, rahmen=.06, glas='GlasHaus', holz='FensterRot', mat=WS, **k)
    g.rect(e, 1.5, 2.7, 1.80, 2.40, -.195, 'TuerHolz', **N0)
    lochwand(g, e, 0, e.L, BOD - .2, 6.98, [t, f], mat=WS, **k)
    # Stirnwand zur Nische am Johanneum: Rückseite der dortigen Wand, gleiche Öffnung
    j = Wand([E_(658.0, -220.2), NQ])
    u = j.L - 2.62
    g.panel(j, .7, j.L - 1.12, BOD - .2, 6.98, [Op(u, 1.60, BOD - .2, 3.4, 'arch', n=16)], .02, WS, **k)
    g.poly('Gehweg', [(p[0], BOD, p[1]) for p in (w.xz(0, .30), w.xz(w.L, .30), w.xz(w.L + .9, DR), w.xz(0, DR))], n=(0, 1, 0), age=.75, ash=1.0)
    g.box(w, 0, w.L - .3, KIES - .35, BOD, .30, .62, 'Granit', faces='ftlr', age=.6, ash=0)


def blende(g, w, o):
    """vermauerter Bogen: Gewände, Kämpferholm und Mittelpfosten aus Stein, dahinter graubraune Füllungen"""
    k = dict(age=.34, ash=0)
    t = .34
    n = o.contour()
    g.sweep(WS, n, [(0, 0), (0, -t)], w=w, plane='v', age=.24, ash=0)
    g.box(w, o.a, o.b, o.y0 - .02, o.y0 + .04, -t, .05, 'Stone', faces='ftb', **k)
    q = o.ss()
    g.between(w, q, np.full(len(q), o.y0), o.hi(q), -t, 'Putz', age=.93, ash=0)
    g.sweep('Stone', n, [(0, -t + .10), (-.05, -t + .11), (-.13, -t + .06), (-.17, -t + .05), (-.17, -t)], w=w, plane='v', **k)
    g.box(w, o.a + .1, o.b - .1, 3.24, 3.44, -t, -t + .10, 'Stone', faces='ftb', **k)
    g.box(w, o.c - .09, o.c + .09, 3.44, o.top - .1, -t, -t + .09, 'Stone', faces='flr', **k)
    g.box(w, o.a + .1, o.b - .1, o.y0 + .04, o.y0 + .18, -t, -t + .06, 'Stone', faces='ft', **k)


def endbogen(g):
    """breiter Bogen vor der Westseite des Johanneums, hinter ihm liegt die Durchfahrt zum Jüdenhof"""
    H = Wand([NQ, HO])
    v = .35
    # Schnitt der Bogenflucht mit der Hofseite: dort steht der gemeinsame Eckpfeiler
    p, t = np.array(H.xz(0, v)), H.t[0]
    a, q = np.array(W0), B_.t[0]
    u = np.linalg.solve(np.array([[t[0], -q[0]], [t[1], -q[1]]]), a - p)
    w = Wand([tuple(p + t * u[0]), H.xz(6.32, v)])
    s0, s1 = .02, w.L - .45
    c, r = (s0 + s1) / 2, (s1 - s0) / 2 - .43
    b = (s1 - s0) / 2
    bogenfront(g, w, c, r, b)
    saeule(g, w, s1, DI / 2)
    saeule(g, w, s0 - .28, DI / 2)
    vorlage(g, w, s1, 19)
    vorlage(g, w, .12, 18)
    with dunkel(g, c - b):
        g.rect(w, 0, w.L, F0, F1, 0, DK, age=.3, ash=0)
        g.rect(w, s1, w.L, ABA, GU, 0, DK, age=.3, ash=0)
    e = Wand([w.xz(w.L, 0), w.xz(w.L, -v - .01)])          # freie Seite
    with dunkel(g, 0):
        g.rect(e, 0, e.L, ABA, FE, 0, DK, age=.3, ash=0)
    C = Wand([w.xz(w.L, DI), w.xz(0, DI)])                # Rückseite des Bogens
    x = np.linspace(-b, b, 41)
    lo = np.where(np.abs(x) < r, KAE + np.sqrt(np.maximum(0, r * r - x * x)), ABA)
    g.between(C, np.sort(w.L - c - x), lo[::-1], np.full(41, 6.56), 0, WS, **KW)
    g.rect(C, 0, .46, ABA, 6.56, 0, WS, **KW)
    pf = [(0, 0), (s1 - .37, 0), (s1 - .37, .12), (s1 + .37, .12), (s1 + .37, 0), (w.L, 0), (w.L, -v)]
    g.sweep(SH, pf, GURT, w=w, **ST)
    g.sweep('Kupfer', pf, [(.225, F0 - .02), (.235, F0 - .005), (0, F0 + .035)], w=w, age=.3, ash=0)
    g.sweep(SH, [(0, 0), (w.L, 0), (w.L, -v)], BANK, w=w, **ST)
    g.sweep('Zink', [(0, 0), (w.L, 0)], [(.14, FE - .01), (.15, FE + .01), (-v, FE + .10)], w=w, **N0)
    return w


# ---------- Straßenseite
def quader_(g, w, s0, s1, y0, y1, d, alt):
    """Sockelquader mit Randschlag und erhabenem Spiegel"""
    f = .011
    g.box(w, s0 + f, s1 - f, y0 + f, y1 - f, 0, d, 'Stone', faces='flrtb', c=.012, age=alt, ash=0)
    if s1 - s0 > .7:
        i = .085
        g.sweep('Stone', [(s0 + i, y0 + i), (s0 + i, y1 - i), (s1 - i, y1 - i), (s1 - i, y0 + i)], [(0, d), (-.022, d + .022)], w=w, plane='v', closed=True, age=alt + .06, ash=0)
        g.rect(w, s0 + i + .022, s1 - i - .022, y0 + i + .022, y1 - i - .022, d + .022, 'Stone', age=alt, ash=0)


def sockel(g):
    w = A_
    z = np.random.default_rng(9)
    s = 0.0
    while s < w.L - .1:                                  # Schwarzer Fuß aus langen Blöcken
        e = min(w.L, s + z.uniform(1.5, 2.6))
        if w.L - e < .8:
            e = w.L
        g.box(w, s + .006, e - .006, -1.5, -.22 + z.uniform(-.015, .015), 0, .20, 'Stone', c=.02, age=z.uniform(.86, .98), ash=0)
        s = e
    y = -.22
    for j, h in enumerate((.62, .60, .60, .58)):
        s = 0.0 if j % 2 == 0 else -.6
        while s < w.L - .05:
            e = s + (z.uniform(1.6, 2.5) if z.random() < .72 else z.uniform(.75, 1.05))
            if w.L - e < .7:
                e = w.L
            quader_(g, w, max(0, s), e, y, y + h, .075, float(np.clip(z.normal(.42 + .05 * (j == 0), .12), .12, .75)))
            s = e
        y += h
    g.rect(w, 0, w.L, -.3, 2.3, .02, 'Stone', age=.9, ash=0)
    g.sweep('Stone', [(0, 0), (w.L, 0)], [(0, 2.16), (.10, 2.16), (.11, 2.22), (.17, 2.28), (.22, 2.31), (.23, 2.40), (.12, 2.50), (0, 2.51)], w=w, age=.86, ash=0)


def strassenfenster(g, i, c, br):
    w = A_
    f = br / 3.6                                         # das Bild ist waagerecht ungleich gestreckt
    b, m = 1.60 * f, .235 * f
    y0, y1 = FZ - 3.65, FZ - 1.84
    P = [(.17 * f, .085), (.17 * f, .20), (.12 * f, .215), (.095 * f, .175), (.03 * f, .165), (0, .15), (0, .10)]
    for q in (-1, 1):
        o = Op(c + q * (m + .565 * f), 1.13 * f, y0, y1)
        g.sweep('Patina', o.contour(), P, w=w, plane='v', age=.12, ash=0)
        if i in ECHT:
            g.fenster(w, o, .055, d=.16, cols=2, rows=1, bar=.05, rahmen=.07, glas='GlasHaus', holz='Rahmen', mat='Patina', age=.2, ash=0)
            g.box(w, o.a, o.b, 10.12, 10.19, .13, .185, 'Rahmen', faces='ftb', **N0)
            bleinetz(g, w, o, .127)
        else:
            g.rect(w, o.a, o.b, y0, y1, .105, 'Putz', age=.30, ash=0)
            for t in (.13, .17):                          # gemalte Rahmenlinien des Blindfensters
                g.sweep('Eisen', [(o.a + t, y0 + t), (o.a + t, y1 - t), (o.b - t, y1 - t), (o.b - t, y0 + t)], [(0, .108), (-.012, .108)], w=w, plane='v', closed=True, **N0)
    g.box(w, c - m + .17 * f, c + m - .17 * f, y0, y1 + .17, .08, .20, 'Patina', faces='f', age=.12, ash=0)
    g.box(w, c - b - .06, c + b + .06, y0 - .17, y0, .08, .33, 'Patina', age=.25, ash=0)
    g.box(w, c - b + .02, c + b - .02, y1 + .165, FZ - 1.30, .08, .21, 'Patina', faces='flrt', age=.15, ash=0)
    giebel_(g, w, c, br / 2 - .02, FZ - 1.33, FZ - .36, .12, dict(age=.18, ash=0), 'Patina', aus=.30, h=.14)
    x = br / 2 - .30
    g.poly('Patina', [(*w.map(np.array([s_]), np.array([y_]), np.array([.17]))[0],) for s_, y_ in ((c - x, FZ - 1.2), (c + x, FZ - 1.2), (c, FZ - .48))], n=(w.n[0][0], 0, w.n[0][1]), age=.1, ash=0)


def strasse(g):
    w = A_
    sockel(g)
    g.rect(w, 0, w.L, 2.5, TR, 0, 'Putz', age=.75, ash=0)
    # Das Bild zeigt am linken Rand noch ein Stück Johanneum: dort sitzt die dunkle Lisene mit dem Fallrohr
    g.box(w, 0, 1.27, 2.5, FZ, 0, .125, 'Putz', faces='flr', age=1.0, ash=0)
    rohr(g, w, .80, -.75, 12.9, .22, .062, 'Zink')
    rohr(g, w, w.L - .10, -.75, 12.9, .20, .062, 'Kupfer')
    for i, (c, b) in enumerate(SF):
        strassenfenster(g, i, c, b)
    g.sweep('Stone', [(0, 0), (w.L, 0)], [(0, FZ - .02), (.10, FZ - .02)] + [(max(.10, a), y + .03) for a, y in TRAUFE[1:-1]] + [(0, TRAUF)], w=w, **SD)
    for i in ECHT:
        zwerchhaus(g, SF[i][0] + (.15 if i == 17 else 0))


def _raum(w, s, y, d):
    return tuple(float(q) for q in w.map(np.array([s], float), np.array([y], float), np.array([d], float))[0])


def zwerchhaus(g, c):
    """Renaissancegiebel über dem verglasten Fenster: Sockel, Fenstergeschoss zwischen Voluten mit Obelisken, Dreiecksgiebel"""
    w, d = A_, .40
    k = dict(age=.40, ash=0)
    tief = lambda y: AUS - (y - TRAUF) / NEIG
    y0, y1, y2 = TRAUF - .02, 13.86, 15.42
    g.box(w, c - 2.28, c + 2.28, y0, y1 - .10, d - .55, d, 'Stone', faces='flr', **k)
    g.sweep('Stone', [(c - 2.28, d - .55), (c - 2.28, d), (c + 2.28, d), (c + 2.28, d - .55)], [(0, y1 - .10), (.05, y1 - .08), (.09, y1 - .03), (.09, y1), (-.5, y1 + .01)], w=w, age=.66, ash=0)
    ops = []
    for q in (-.47, .47):
        o = Op(c + q, .66, 14.06, 15.22)
        g.fenster(w, o, .16, d=d, frame=[(.12, 0), (.12, .05), (.03, .05), (0, .02)], cols=2, rows=1, bar=.04, rahmen=.055, glas='GlasHaus', holz='FensterRot', **k)
        g.box(w, o.a, o.b, 14.78, 14.83, d - .14, d - .07, 'FensterRot', faces='ftb', **N0)
        bleinetz(g, w, o, d - .138)
        ops.append(o)
    g.panel(w, c - 1.34, c + 1.34, y1, y2, ops, d, 'Stone', **k)
    for q in (-1, 1):
        g.box(w, c + q * 1.18 - .15, c + q * 1.18 + .15, y1, y2, d, d + .06, 'Stone', faces='flr', **k)
        g.poly('Stone', [_raum(w, c + q * 1.34, y, e) for y, e in ((y1 - .4, d), (16.2, d), (16.2, tief(16.2)), (y1 - .4, tief(y1 - .4)))], n=(w.t[0][0] * q, 0, w.t[0][1] * q), **k)
    ge = lambda y, a: [(0, y), (.05, y), (.06, y + .05), (a - .03, y + .10), (a, y + .12), (a, y + .19), (0, y + .21)]
    U = [(c - 1.34, d - .6), (c - 1.34, d), (c + 1.34, d), (c + 1.34, d - .6)]
    g.sweep('Stone', U, ge(y2, .13), w=w, age=.62, ash=0)
    g.rect(w, c - 1.34, c + 1.34, y2 + .19, 16.16, d, 'Stone', **k)
    giebel_(g, w, c, 1.66, 16.10, 17.10, d, dict(age=.60, ash=0), aus=.20, h=.16)
    g.poly('Stone', [_raum(w, c - 1.4, 16.2, d), _raum(w, c + 1.4, 16.2, d), _raum(w, c, 17.0, d)], n=(w.n[0][0], 0, w.n[0][1]), **k)
    for q in (-1, 1):
        # Volute: unten eingerollt, nach oben an das Fenstergeschoss geschmiegt
        t = np.linspace(0, 1, 9)
        aussen = [(2.20, y1)] + [(1.86 + .36 * math.cos(a), y1 + .40 + .36 * math.sin(a)) for a in np.linspace(-.7, 1.9, 8)] + [(1.72 - .36 * u ** .7, y1 + .78 + .74 * u ** 1.5) for u in t]
        P = [(c + q * x, y) for x, y in aussen] + [(c + q * 1.33, y1)]
        f = .27
        g.poly('Stone', [_raum(w, *p, d - .02) for p in P], n=(w.n[0][0], 0, w.n[0][1]), **k)
        g.poly('Stone', [_raum(w, *p, d - .02 - f) for p in P], n=(-w.n[0][0], 0, -w.n[0][1]), **k)
        g.sweep('Stone', P[:-1] if q < 0 else P[:-1][::-1], [(0, d + .03), (0, d - .03 - f)], w=w, plane='v', age=.60, ash=0)
        g.sweep('Stone', P[:-1] if q < 0 else P[:-1][::-1], [(0, d + .03), (-.06, d + .03), (-.06, d - .02)], w=w, plane='v', age=.45, ash=0)
        a = np.linspace(0, 3.4 * math.pi, 26)
        r = .27 * (1 - a / a[-1] * .80)
        g.tube('Stone', [_raum(w, c + q * (1.86 + v * math.cos(u + .6)), y1 + .40 + v * math.sin(u + .6), d + .005) for u, v in zip(a, r)], .032, 5, **k)
        # Obelisk auf der Volute
        x, z = w.xz(c + q * 1.86, d - .15)
        g.lathe('Stone', (x, z), [(.13, y1 + .72), (.13, y1 + .84), (.085, y1 + .88), (.055, y1 + .93), (.085, y1 + .99), (.085, y1 + 1.02), (.012, y1 + 1.62)], 8, a0=22.5, a1=382.5, age=.72, ash=0)
    # Satteldach dahinter bis in die Hauptdachfläche
    fy, fd = 16.62, -2.86
    for q in (-1, 1):
        a, b = (c + q * 1.55, 16.02), (c, 16.98)
        P = [_raum(w, a[0], a[1], d - .05), _raum(w, b[0], b[1], d - .05), _raum(w, b[0], b[1], fd - .1), _raum(w, a[0], a[1], tief(a[1]))]
        g.dach('Biber', P, age=.35, ash=1.0)
        untersicht(g, w, c + q * 1.34, c + q * 1.55, 16.01, d - .05, tief(16.0))
        g.poly('Stone', [_raum(w, c + q * 1.33, 15.9, d - .05), _raum(w, c + q * 1.55, 15.99, d - .05), _raum(w, c + q * 1.33, 16.16, d - .05)], n=(w.n[0][0], 0, w.n[0][1]), **k)
    g.tube('Biber', [_raum(w, c, 17.0, d - .05), _raum(w, c, 17.0, fd - .1)], .09, 6, age=.5, ash=0)


def untersicht(g, w, s0, s1, y, d0, d1):
    """Unterseite eines seitlichen Dachüberstands: von der Straße blickt man sonst auf die Rückseite der Ziegelfläche"""
    g.poly('Biber', [_raum(w, s, y, d) for s, d in ((s0, d0), (s1, d0), (s1, d1), (s0, d1))], n=(0, -1, 0), age=.6, ash=0)


NEIG = (FIRST - TRAUF) / (AUS + 2.835)
NEIGH = (FIRST - TRAUFH) / (AUS + 2.835)
seite_ = lambda w: (TRAUFH, NEIGH) if w is B_ else (TRAUF, NEIG)      # Traufhöhe und Dachneigung einer Seite


def gaube(g, w, s):
    """kleine Dachgaube mit steinerner Front und Dreiecksgiebel"""
    d = -.62
    tr, ne = seite_(w)
    y0 = tr + (AUS - d) * ne - .05
    y1, b, hoch = y0 + .92, .50, .40
    k = dict(age=.38, ash=0)
    o = Op(s, .56, y0 + .20, y1 - .12)
    g.fenster(w, o, .10, d=d, frame=[(.07, 0), (.07, .03), (0, .03)], cols=2, rows=1, bar=.035, rahmen=.045, glas='GlasHaus', holz='FensterRot', **k)
    g.panel(w, s - b, s + b, y0 - .15, y1, [o], d, 'Stone', **k)
    giebel_(g, w, s, b + .13, y1, y1 + hoch + .10, d, dict(age=.5, ash=0), aus=.10, h=.08)
    g.poly('Stone', [_raum(w, s - b, y1, d), _raum(w, s + b, y1, d), _raum(w, s, y1 + hoch, d)], n=(w.n[0][0], 0, w.n[0][1]), **k)
    tief = lambda y: AUS - (y - tr) / ne
    for q in (-1, 1):
        g.poly('Biber', [_raum(w, s + q * b, y0 - .1, d), _raum(w, s + q * b, y1, d), _raum(w, s + q * b, y1, tief(y1))], n=(w.t[0][0] * q, 0, w.t[0][1] * q), age=.4, ash=1.0)
        untersicht(g, w, s + q * b, s + q * (b + .13), y1 + .01, d + .10, tief(y1))
        g.dach('Biber', [_raum(w, s + q * (b + .13), y1 + .02, d + .10), _raum(w, s, y1 + hoch + .12, d + .10), _raum(w, s, y1 + hoch + .12, tief(y1 + hoch + .12)), _raum(w, s + q * (b + .13), y1 + .02, tief(y1 + .02))], age=.36, ash=1.0)
    g.tube('Biber', [_raum(w, s, y1 + hoch + .13, d + .10), _raum(w, s, y1 + hoch + .13, tief(y1 + hoch + .1))], .055, 6, age=.5, ash=0)


def dach(g):
    f0, f1 = [(np.array(a) + np.array(b)) / 2 for a, b in ((W0, R0), (W1, R1))]
    # je Seite ein Netz aus Feldern: Die gebackene Verdeckung braucht Stützpunkte
    for w, a, b in ((B_, f0, f1), (A_, f1, f0)):
        tr, ne = seite_(w)
        n = 40
        t = np.linspace(0, 1, n + 1)
        u = np.linspace(0, 1, 5)
        e0, e1 = np.array(w.xz(0, AUS)), np.array(w.xz(w.L, AUS))
        E = e0 + (e1 - e0) * t[:, None]
        F = a + (b - a) * t[:, None]
        P = E[:, None] * (1 - u[None, :, None]) + F[:, None] * u[None, :, None]
        Y = tr + (FIRST - tr) * u
        V = np.stack([P[..., 0], np.broadcast_to(Y, P.shape[:2]), P[..., 1]], -1)
        nn = np.array([w.n[0][0] * ne, 1.0, w.n[0][1] * ne])
        nn = nn / np.linalg.norm(nn)
        L = math.hypot(AUS + 2.835, FIRST - tr)
        UV = np.stack(np.meshgrid(t * w.L, u * L, indexing='ij'), -1)
        g.grid('Biber', V, np.broadcast_to(nn, V.shape), UV, age=.34, ash=1.0)
        # Traufkante: Ziegelstärke und Unterseite
        g.sweep('Biber', [(0, AUS), (w.L, AUS)], [(-.12, tr - .05), (.0, tr - .05), (.0, tr)], w=w, age=.55, ash=0)
        # Schneefang
        alt, g.grp = g.grp, 'nah'
        d = AUS - .62
        y = tr + .62 * ne
        for h in (.06, .14, .22):
            g.box(w, .4, w.L - .4, y + h, y + h + .014, d - .007, d + .007, 'RostEisen', faces='ft', **N0)
        for i in range(int(w.L / .85)):
            s = .5 + .85 * i
            g.box(w, s - .012, s + .012, y - .03, y + .24, d - .012, d + .012, 'RostEisen', faces='flr', **N0)
        g.grp = alt
    # Firstziegel, einzeln angedeutet
    n = 2 if lmlib.GROB else 250
    F = f0 + (f1 - f0) * np.linspace(0, 1, n + 1)[:, None]
    R = np.where(np.arange(n + 1) % 2 == 0, .125, .105)
    g.tube('Biber', [(p[0], FIRST - .02, p[1]) for p in F], list(R), 6, age=.45, ash=0)
    for a, b, f in ((W0, R0, f0), (W1, R1, f1)):         # Dreiecke an den Brandwänden
        g.poly('Putz', [(a[0], TRAUFH, a[1]), (a[0], TRAUFH + AUS * NEIGH, a[1]), (f[0], FIRST, f[1]), (b[0], TRAUF + AUS * NEIG, b[1]), (b[0], TRAUF, b[1])], n=tuple(np.array([A_.t[0][0], 0, A_.t[0][1]]) * (-1 if a is W1 else 1)), age=.5, ash=0)
        # Stirnwand der Galerie: der Bogengang darunter bleibt offen (Durchgänge am Georgenbau)
        q = Wand([b, a]) if a is W0 else Wand([a, b])
        g.between(q, np.array([0, q.L]), np.full(2, F0), np.array([TRAUF, TRAUFH] if a is W0 else [TRAUFH, TRAUF]), -.02, 'Putz', age=.5, ash=0)
    for i in range(9):
        s = 56.02 + JO * (.5 + 1.95 * (i - 5))
        if 1.5 < s < B_.L - 2.5:
            gaube(g, B_, s)
    for j in (3, 5, 7, 11, 13, 15):                    # je drei zwischen den Zwerchhäusern, nach dem Luftbild
        gaube(g, A_, SF[j][0])


def vierkant(g, mat, x, z, dr, prof, **k):
    """quadratischer Körper mit scharfen Kanten: prof [(halbe Seite, y)] von unten nach oben, dr Drehung in Grad"""
    a = math.radians(dr)
    u, v = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
    r0 = prof[0][0]
    P = [np.array([x, z]) + (p * u + q * v) * r0 for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    if flaeche2(P) > 0:
        P = P[::-1]
    g.sweep(mat, [tuple(p) for p in P], [(r - r0, y) for r, y in prof], closed=True, **k)


def ringstechsaeule(g, s, d):
    """Bronzesäule von 1601 für das Ringelstechen: Postament, Kandelaberschaft, Kapitell und Obelisk"""
    w, m = B_, 'Bronze'
    x, z = w.xz(s, d)
    k = dict(age=.75, ash=0)
    Y = lambda y: KIES + .02 + y
    sq = lambda pr: [(r, Y(y)) for r, y in pr]
    dr = math.degrees(math.atan2(w.t[0][1], w.t[0][0]))
    vierkant(g, 'Granit', x, z, dr, sq([(.44, -.3), (.44, .06), (.0, .06)]), age=.6, ash=0)
    vierkant(g, m, x, z, dr, sq([(.36, .06), (.36, .16), (.33, .20), (.30, .27), (.275, .30), (.275, .92), (.30, .96), (.335, 1.01), (.345, 1.08), (.26, 1.12), (0, 1.13)]), **k)
    for q in range(4):                                   # eingetiefte Felder am Postament als aufgelegter Rahmen
        a = math.radians(dr + 90 * q)
        o, t = np.array([math.cos(a), math.sin(a)]), np.array([math.sin(a), -math.cos(a)])
        f = Wand([tuple(np.array([x, z]) + o * .275 + t * .25), tuple(np.array([x, z]) + o * .275 - t * .25)])
        if f.n[0] @ o < 0:
            f = Wand([tuple(f.p[1]), tuple(f.p[0])])
        g.sweep(m, [(.05, Y(.36)), (.05, Y(.86)), (.45, Y(.86)), (.45, Y(.36))], [(0, 0), (-.012, .018), (-.035, .018), (-.045, 0)], w=f, plane='v', closed=True, **k)
        g.scheibe(f, .25, Y(.61), [(.10, 0), (.095, .02), (.075, .035), (.05, .03), (.04, .05), (0, .06)], 12, mat=m, **k)
    g.lathe(m, (x, z), [(r, Y(y)) for r, y in ((.20, 1.12), (.23, 1.17), (.23, 1.22), (.17, 1.27), (.15, 1.36), (.185, 1.48), (.205, 1.62), (.175, 1.80), (.135, 1.92), (.17, 1.97), (.17, 2.03), (.135, 2.08), (.128, 2.30),
                                               (.120, 2.72), (.15, 2.76), (.205, 2.84), (.205, 2.92), (.15, 2.98), (.118, 3.04), (.112, 3.42), (.105, 3.72), (.135, 3.76), (.135, 3.81), (.11, 3.85))], 14, **k)
    alt, g.grp = g.grp, 'nah'
    for q in range(6):                                   # Akanthus am Schaft, Köpfe am Ring
        a = math.radians(60 * q)
        o = np.array([math.cos(a), 0, math.sin(a)])
        for y, h, r, b, cu in ((1.98, .30, .13, .13, .05), (3.02, .26, .115, .11, .04), (1.36, .34, .17, .16, .04)):
            g.leaf(np.array([x, Y(y), z]) + o * r, o, np.array([0, 1.0, 0]), h, b, cu, mat=m, nu=3, nv=4, **k)
        g.lathe(m, (x + o[0] * .215, z + o[2] * .215), [(0, Y(2.80)), (.045, Y(2.83)), (.052, Y(2.88)), (.04, Y(2.94)), (0, Y(2.96))], 7, **k)
    g.grp = alt
    for q in range(8):
        a = math.radians(45 * q + dr)
        o = np.array([math.cos(a), 0, math.sin(a)])
        g.leaf(np.array([x, Y(3.84), z]) + o * .10, o, np.array([0, 1.0, 0]), .36, .17, .12, mat=m, nu=3, nv=5, **k)
    g.lathe(m, (x, z), [(.11, Y(3.84)), (.12, Y(4.10)), (.19, Y(4.22))], 12, **k)
    vierkant(g, m, x, z, dr, sq([(.20, 4.20), (.27, 4.23), (.28, 4.30), (.33, 4.35), (.34, 4.41), (.20, 4.45), (.165, 4.47), (.165, 4.56), (.19, 4.58), (.19, 4.62), (.125, 4.66), (.115, 4.74)]), **k)
    vierkant(g, m, x, z, dr, sq([(.125, 4.74), (.016, 6.36), (.0, 6.42)]), **k)
    g.kol([(x + .36 * math.cos(a), z + .36 * math.sin(a)) for a in np.radians([45, 135, 225, 315])], -.8, 6.2)


def kollision(g):
    w = B_
    q = lambda s, d: w.xz(s, d)
    g.kol([R0, R1, q(w.L + .9, DR), q(0, DR)], -1.6, TRAUF)
    g.kol([W0, W1, q(w.L + .9, DR), q(0, DR)], 4.9, TRAUF)
    for s in SK[:-1]:
        s = max(s, .32)
        g.kol([q(s - .40, 0), q(s + .40, 0), q(s + .40, DI), q(s - .40, DI)], -.8, 5.0)
    f0, f1 = [(np.array(a) + np.array(b)) / 2 for a, b in ((W0, R0), (W1, R1))]
    for a, b in ((B_.xz(0, 0), B_.xz(B_.L, 0)), (R0, R1)):
        y = TRAUFH if a == B_.xz(0, 0) else TRAUF
        P = [(a[0], y, a[1]), (b[0], y, b[1]), (f1[0], FIRST, f1[1]), (f0[0], FIRST, f0[1])]
        g.col += [P[0], P[1], P[2], P[0], P[2], P[3]]


def bau():
    g = Geo()
    hofseite(g)
    gang(g)
    w = endbogen(g)
    # Die Hofseite ist vom Kies bis zur Traufe um zwei Drittel Meter höher als aus den Fotos gerechnet; die Straßenseite stimmt.
    heben(g, [(BOD, 0), (TRAUF, TRAUFH - TRAUF)])
    strasse(g)
    dach(g)
    for s, d in SAEULEN:
        ringstechsaeule(g, s, d)
    kollision(g)
    g.kol([w.xz(w.L - .85, 0), w.xz(w.L - .05, 0), w.xz(w.L - .05, DI), w.xz(w.L - .85, DI)], -.8, 5.0)
    return g
