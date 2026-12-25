"""Himmelfahrtskirche Dresden-Leuben, Altleuben (Karl Emil Scherz, 1899 bis 1901): kreuzförmiger Bau aus braunem bis schwarzem Elbsandstein in romanisch-gotischen Übergangsformen,
Westturm mit Steingiebeln, Uhren, schlankem Achteckhelm und vier Eckspitzen, Rosenfenster über Fensterreihen in allen Giebeln, Chorarm mit Umgang und zwei Flügelbauten.

Rahmen: x nach Osten (Chor), z nach Süden, y über 3,69. Kirchenachse z = -0,25, Turmmitte (-16,42, -0,25).
Grundriss aus LoD2 (DESNATPU1000DqZI) und DOM1, Höhen und Gliederung aus acht gemeinsam gelösten Fotokameras (±0,1 bis 0,3 m).
Nicht belegt: Dreifenstergruppe über dem Westgesims (nur ihr Fuß ist sichtbar), Westgaube des Turms (nur im Umriss), Aufsatz des Ostgiebels (auf dem Bild verhüllt), Südwand des südlichen und
alle Einzelheiten des nördlichen Flügels (gespiegelt). Christusrelief und Bauplastik am Westportal sind Stellvertreter in Haltung und Größe.
"""
import kirchenlib
from kirchenlib import *
from blasewitz import fuge, block, prisma, krabbe
from briesnitz import weiter
from fernlib import Fern, FERN_GLAS
from martin import waende
from garnison import W_, acht, vieleck, sims, scheibchen, saeule, bogenstab, E_
from striesen import treppe
from herzjesu import Klee as KleeSpitz, spitz, tafel, licht, ring, nische, schlitz, kappe, kappenmitte, rohr, knauf, tuerblatt

INFO = {"file": "leuben.glb", "x": 6627.584, "z": 4492.975, "y": 3.69, "yaw": -29.342, "teilhoehe": 28.0, "zelle": 80.0, "boden": -.1, "glied": .10,
        "notes": "Himmelfahrtskirche Leuben: Westturm mit Steingiebeln, Uhren, Achteckhelm und Eckspitzen, Rosenfenster, Querhaus, Chorarm mit Umgang und Flügelbauten"}
S, T, KU, EI, GL, ZI = 'SandMartin', 'SchieferHerzJesu', 'Gruenspan', 'Eisen', 'GlasBlasewitz', 'ZinkPlauen'
TH = 'TuerLeuben'                                            # helle Holztüren der Treppenhäuser
NAMEN = {S: 'SandLeuben', 'SandCotta': 'SandLeuben', 'ZiegelPetri': 'SandLeuben', 'RinneHerzJesu': ZI}
UK, PH, GS = -1.2, .92, 2.95                                 # Unterkante, Sockel, Sockelgesims
A, SAND, HELL, DU, NN = dict(ash=1.0, age=.50), dict(ash=0.0, age=.40), dict(ash=0.0, age=.12), dict(ash=0.0, age=.92), dict(ash=0, age=0)
AT, SO, QU = dict(ash=1.0, age=.56), dict(ash=1.0, age=.34), dict(ash=1.0, age=.10)     # Turm, Sockelzone, helle Eckquader
TK, TD, KH = dict(ash=1.0, age=.34), dict(ash=0, age=.45), dict(ash=0, age=.12)         # Schieferdach, Schieferplatten, grünes Kupfer
ZA = -.25                                                    # Kirchenachse
TX, HX, HZ = -16.42, 3.45, 3.85                              # Turm: Mitte, halbe Breiten in x und z
C = (TX, ZA)
TY, TG, TN = 29.2, 35.14, 1.693                              # Traufe des Helms, Spitze und Neigung der Steingiebel
NB, XW, YT, YF, NG = 8.43, -13.0, 11.81, 22.67, 1.237        # Schiff: halbe Breite, Westwand, Traufe, First, Neigung
JO, SP = (-9.66, -3.64), (-12.6, -6.65)                      # Joche und Strebepfeiler
QX, QH, QV, QF, QG = 5.45, 6.65, 13.2, 21.72, 1.41           # Querhaus: Achse, halbe Breite, Giebelwand, First, Neigung
OX, OW, OH = 15.5, 14.70, 7.70                               # Ostjoch: Giebelfront, Rückseite, halbe Breite
NO = 1.35                                                    # Dachneigung des Ostjochs
CX, CB, CF = 19.4, 5.32, 19.3                                # Chorarm: Front, halbe Breite, First
GX = 20.82                                                   # Front von Umgang und Flügeln
NX0, NX1, NV = 12.1, 14.80, 12.96                            # Nebentreppenhäuser
TV = (4.18, 4.74)                                            # Trenngiebel zwischen Umgang und Flügeln
FV = 12.7                                                    # Außenwand der Flügel
BV, BX = 7.45, (-19.80, -16.0)                               # Anbauten am Turm: Front, Westwand und Knick
TT, TR_ = (-14.50, 5.62), 1.36                               # Treppentürmchen (Abstand von der Achse), Innenhalbmesser


# ---------------------------------------------------------------- Helfer
class Klee(KleeSpitz):
    """Kleeblattbogen mit rundem Mittelpass"""

    def hi(self, s):
        x = np.minimum(np.abs(np.asarray(s, float) - self.c) / (self.w / 2), 1)
        a = .40 * np.sqrt(np.maximum(0, 1 - ((x - .55) / .45) ** 2))
        b = .30 + .70 * np.sqrt(np.maximum(0, 1 - (x / .60) ** 2))
        return self.y1 + self.rise * np.where(x < .55, b, np.where(x < .60, .40, a))


def laengs(q, v, x0, x1):
    """Längswand im Abstand v von der Achse, q = 1 nach Süden; Umrechnung x -> Laufmaß"""
    z = ZA + q * v
    if q > 0:
        return W_((x0, z), (x1, z)), lambda x: x - x0
    return W_((x1, z), (x0, z)), lambda x: x1 - x


def quer(o, x, v0, v1):
    """Querwand bei x, o = 1 nach Osten, v0 < v1 Abstände von der Achse (Süden positiv); Umrechnung v -> Laufmaß"""
    if o > 0:
        return W_((x, ZA + v1), (x, ZA + v0)), lambda v: v1 - v
    return W_((x, ZA + v0), (x, ZA + v1)), lambda v: v - v0


def aussen(q, *P):
    """Weg (x, v) um einen Anbau, für beide Seiten in der Laufrichtung der Wände"""
    P = [(x, ZA + q * v) for x, v in P]
    return P if q > 0 else P[::-1]


def streif(g, P, y0, y1, d=.07, k=DU):
    """Gesims der Weitstufe: ein glatter dunkler Streifen je Wandstück, knapp vor der Wand"""
    for a, b in zip(P, P[1:]):
        v = W_(a, b)
        g.rect(v, 0, v.L, y0, y1, d, S, **k)


def pfosten(g, w, s0, s1, y0, y1, d0, d1, mat, **k):
    """rundum geschlossener schlanker Körper der Weitstufe (box und sweep lassen ihn dort entfallen)"""
    q = [w.xz(s0, d1), w.xz(s1, d1), w.xz(s1, d0), w.xz(s0, d0)]
    for a, b in zip(q, q[1:] + q[:1]):
        v = W_(a, b)
        g.rect(v, 0, v.L, y0, y1, 0, mat, **k)
    g.dach(mat, [(a, y1, b) for a, b in q], **k)


def bandsims(g, w, F, aus=.18, h=.32, k=DU):
    """Gesims längs eines gestuften Linienzugs F = [(s, y)] in der Wandebene"""
    if lmlib.FLACH:
        for (a, y), (b, z) in zip(F, F[1:]):
            if abs(y - z) < .01 and b - a > 1.5:
                g.rect(w, a, b, y - h * .45, y + h * .6, .07, S, **k)
        return
    g.sweep(S, F, [(h * .6, 0), (h * .28, aus), (0, aus), (-h * .22, aus * .55), (-h * .45, 0)], w=w, plane='v', caps=True, **k)


def sockelsims(g, *P, closed=False):
    if lmlib.FLACH:
        streif(g, P, GS - .33, GS + .10)
        return
    g.sweep(S, list(P), [(0, GS - .33), (.08, GS - .27), (.17, GS - .16), (.17, GS - .05), (0, GS + .16)], closed=closed, caps=not closed, **DU)


def fuss(g, *P):
    if not lmlib.FLACH:
        g.sweep(S, list(P), [(.13, UK), (.13, PH - .12), (0, PH)], caps=True, **dict(SO, age=.62))


def traufe(g, w, s0, s1, y, aus=.36, teil=.52, k=DU, weg=None):
    """Traufgesims auf Kragsteinen mit Zinkrinne, Oberkante y; weg = Linienzug um eine Ecke statt der Wand w"""
    P = weg or [w.xz(s0), w.xz(s1)]
    g.sweep(S, P, [(0, y - .42), (aus * .55, y - .36), (aus * .80, y - .24), (aus * .80, y - .10)], caps=True, **k)
    g.sweep(ZI, P, [(aus * .80, y - .12), (aus + .06, y - .10), (aus + .08, y + .05), (aus * .6, y + .06)], caps=True, **NN)
    if not lmlib.GROB:                                       # Stirnseiten
        for a, b in ((P[0], P[1]), (P[-1], P[-2])):
            u = np.subtract(b, a) / math.dist(a, b) * .05
            a = tuple(a - u * .25)                           # nicht flächengleich mit dem Gesimsende
            v = W_(a, tuple(a + u)) if b is P[1] else W_(tuple(a + u), a)
            block(g, v, 0, v.L, y - .42, y + .055, -.02, aus + .075, S, **k)
    if lmlib.GROB or not teil:
        return
    gr, g.grp = g.grp, 'nah'
    n = max(1, int(round((s1 - s0) / teil)))
    for i in range(n):
        s = s0 + (s1 - s0) * (i + .5) / n
        g.box(w, s - .10, s + .10, y - .66, y - .33, 0, .20, S, faces='flrb', **SAND)
    g.grp = gr


def rahmen(g, w, o, b=.26, k=HELL, unten=True):
    """bündige helle Umrahmung einer Öffnung"""
    if not lmlib.GROB:
        V = o.contour(w.ds)
        g.sweep(S, V if unten else [p for p in V if p[1] >= o.y1 - 1e-6], [(b, 0), (b, .015), (0, .015), (0, 0)], w=w, plane='v', caps=True, **k)


def boden(g, w, o, tief, d=0.0, fall=.12, k=DU):
    """schräge Sohle einer Öffnung"""
    if not lmlib.FLACH:
        g.dach(S, [punkt(w, o.a, o.y0, d), punkt(w, o.b, o.y0, d), punkt(w, o.b, o.y0 + fall, d - tief), punkt(w, o.a, o.y0 + fall, d - tief)], **k)


def spitzlicht(g, w, c, b, y0, ys, top, tief=.30, d=0.0, glas=GL, rand=.24, k=SAND):
    """kleines Spitzbogenfenster mit heller Umrahmung"""
    o = licht(g, w, spitz(c, b, y0, ys, top, 8), tief, d, glas, k)
    if not lmlib.FLACH:
        rahmen(g, w, o, rand)
        boden(g, w, o, tief - .02, d)
    return o


def paar(g, w, c, a, b, y0, ys, top, tief=.28, n=2, hoch=0.0, glas=GL, rand=.20):
    """n schmale Kleeblattfenster im Abstand a, das mittlere von dreien um hoch überhöht, Säulchen dazwischen"""
    O = []
    for i in range(n):
        h = hoch if n == 3 and i == 1 else 0
        o = licht(g, w, Klee(c + (i - (n - 1) / 2) * a, b, y0, ys + h, top + h), tief, 0, glas, HELL)
        if not lmlib.FLACH:
            boden(g, w, o, tief - .02)
        O.append(o)
    if not lmlib.GROB:
        gr, g.grp = g.grp, 'nah'
        for o in O:
            V = [p for p in o.contour() if p[1] >= o.y1 - 1e-6]
            g.sweep(S, V, [(min(rand, (a - b) / 2 - .004), 0), (min(rand, (a - b) / 2 - .004), .02), (0, .02), (0, 0)], w=w, plane='v', caps=True, **HELL)
        for i in range(n - 1):
            saeule(g, w.xz((O[i].b + O[i + 1].a) / 2, .0), y0, ys, min(.09, (a - b) * .42), HELL, 6)
        g.grp = gr
    return O


def passkurve(R, n, dreh=0.0, je=8, rand=.05):
    """Umriss eines n-Passes im Kreis R als Winkel und Halbmesser"""
    s = math.sin(math.pi / n)
    c = (R - rand) / (1 + s * 1.04)
    q = c * s * 1.04
    aus = []
    for i in range(n):
        for j in range(je):
            f = (j / je - .5) * 2 * math.pi / n
            aus.append((2 * math.pi * i / n + f + math.radians(90 + dreh), c * math.cos(f) + math.sqrt(max(0, q * q - (c * math.sin(f)) ** 2))))
    return aus


def passring(g, w, m, y, R, n, d, tief=.12, dreh=0.0, k=SAND, je=8):
    """Steinplatte im Kreis R mit ausgeschnittenem n-Pass: Vorderfläche und innere Laibung"""
    K = passkurve(R, n, dreh, je if not lmlib.GROB else 4)
    p = lambda a, r, e: punkt(w, m + r * math.cos(a), y + r * math.sin(a), e)
    for (a, r), (b, q) in zip(K, K[1:] + K[:1]):
        b = b if b > a else b + 2 * math.pi
        fuge(g, S, [p(a, r, d), p(a, R + .02, d), p(b, R + .02, d), p(b, q, d)], (w.n[0][0], 0, w.n[0][1]), **k)
        if not lmlib.GROB:
            t = (a + b) / 2
            fuge(g, S, [p(a, r, d), p(b, q, d), p(b, q, d - tief), p(a, r, d - tief)], (-w.t[0][0] * math.cos(t), -math.sin(t), -w.t[0][1] * math.cos(t)), **k)


def rosenfenster(g, w, m, y, R, art, d=0.0, tief=.30, ring_=.12, k=SAND, segs=28):
    """Fensterrose: Ring, Maßwerk nach art (n = n-Pass, 'kreise' = acht Kreise um einen Mittelkreis), Glas. Liefert die Öffnung"""
    o = Op(m, 2 * R, y - R, y + R, 'oval', n=segs)
    if lmlib.FLACH:
        g.scheibe(w, m, y, [(R + ring_, d + .04), (R, d + .05)], 14, S, **HELL)
        g.scheibe(w, m, y, [(R, d + .06), (0, d + .061)], 12, GL, **NN)
        o.flach = True
        return o
    g.sweep(S, o.contour(), [(ring_, 0), (ring_, .05), (ring_ * .4, .07), (0, .02), (0, -tief)], w=w, plane='v', closed=True, base=d, **HELL)
    t = d - tief + .02
    if art == 'kreise':
        c, q, q0 = (R - .14) / 1.3827, (R - .14) / 1.3827 * .3827 * .92, (R - .14) / 1.3827 * .56
        O = [Op(m + c * math.cos(a), 2 * q, y + c * math.sin(a) - q, y + c * math.sin(a) + q, 'oval', n=12) for a in np.arange(8) * math.pi / 4] + [Op(m, 2 * q0, y - q0, y + q0, 'oval', n=16)]
        e = t + .14
        if lmlib.GROB:
            for u in O:
                g.scheibe(w, u.c, (u.y0 + u.y1) / 2, [(u.w / 2, e + .01), (0, e + .011)], 8, GL, **NN)
            g.scheibe(w, m, y, [(R + .02, e), (0, e + .001)], 16, S, **k)
            return o
        giebelwand(g, w, [(m - R - .03, y + R + .03), (m + R + .03, y + R + .03)], y - R - .03, O, e, S, **k)
        for u in O:
            g.sweep(S, u.contour(), [(.05, e), (.03, e + .05), (0, e + .03), (0, t)], w=w, plane='v', closed=True, **k)
    else:
        passring(g, w, m, y, R, art, t + .13, .13, k=k)
        if not lmlib.GROB:
            gr, g.grp = g.grp, 'nah'                         # Bleirippen: Mittelkreis und Blattbögen
            for r in ((.36, .64) if art > 3 else ()):
                reif(g, w, m, y, R * r, t + .03, .022, EI, 18, seg=4, **NN)
            for a in np.arange(art if art > 3 else 0) * 2 * math.pi / art + math.pi / 2 + math.pi / max(art, 1):
                g.tube(EI, [punkt(w, m + r * math.cos(a), y + r * math.sin(a), t + .03) for r in (R * .36, R * .80)], .022, 4, **NN)
            g.grp = gr
    scheibchen(g, w, o, t)
    return o


def rosengruppe(g, w, m, H, h, ys, top, rose_, reihe_, y0, ysims, bank0, t=.36, quader=True):
    """große Bogenblende mit Rose, Gesims und Fensterreihe. H äußere, h lichte halbe Breite, ys Kämpfer, top äußerer Scheitel, rose_ (y, R, art),
    reihe_ (Anzahl, Abstand, Breite, Scheitel), y0 Fensterbank, bank0 Fuß der Schräge in der Wandflucht. Liefert die Öffnung für die Wand"""
    yr, R, art = rose_
    n, teil, b, yo = reihe_
    u = H - h
    o = spitz(m, 2 * h, bank0, ys, top - u * 1.04, 18)
    X = [m + (i - (n - 1) / 2) * teil for i in range(n)]
    v = W_(w.xz(0, -t), w.xz(w.L, -t))
    if lmlib.FLACH:
        rosenfenster(g, w, m, yr, R, art, ring_=min(.4, h - R))
        for c in X:
            g.rect(w, c - b / 2, c + b / 2, y0, yo, .05, GL, **NN)
        o.flach = True
        return o
    V = o.contour(w.ds)
    B = [p for p in V if p[1] >= ys - 1e-6]
    if lmlib.GROB:
        g.sweep(S, B, [(u, .03), (0, .03)], w=w, plane='v', **HELL)
        g.sweep(S, V, [(0, 0), (-.18, -t)], w=w, plane='v', **HELL)
    else:
        g.sweep(S, B, [(u, 0), (u, .10), (u - .09, .11), (u - .13, .02), (.12, .02), (.10, .06), (.03, .06), (0, 0)], w=w, plane='v', caps=True, **HELL)
        g.sweep(S, V, [(0, 0), (0, -.10), (-.09, -.10), (-.09, -.20), (-.18, -.24), (-.18, -t)], w=w, plane='v', **HELL)
    r = rosenfenster(g, v, m, yr, R, art)
    F = []
    for c in X:
        q = Klee(c, b, y0, yo - b * .62, yo)
        F.append(licht(g, v, q, .24, 0, GL, HELL))
        boden(g, v, q, .22, fall=.05)
    giebelwand(g, v, [(o.a - .01, o.top + .01), (o.b + .01, o.top + .01)], y0 - .02, [r] + F, 0, S, **dict(ash=1.0, age=.26))
    sims(g, [v.xz(o.a + .17), v.xz(o.b - .17)], ysims - .16, ysims + .14, .20)
    g.dach(S, [punkt(w, o.a, bank0 - .06, .02), punkt(w, o.b, bank0 - .06, .02), punkt(w, o.b, y0, -t), punkt(w, o.a, y0, -t)], **dict(ash=1.0, age=.80))
    if not lmlib.GROB:
        gr, g.grp = g.grp, 'nah'
        for q in (-1, 1):
            if quader:                                       # helle Quader neben der Laibung, abwechselnd lang und kurz
                N = max(2, int((ys - bank0) / .42))
                for i in range(N):
                    e = .40 if i % 2 else .22
                    ya, yb = bank0 + (ys - bank0) * i / N, bank0 + (ys - bank0) * (i + 1) / N
                    g.rect(w, *sorted((m + q * h, m + q * (h + e))), ya, yb, .012, S, **HELL)
            saeule(g, w.xz(m + q * (h - .02), -.05), y0, ys, .075, HELL, 6)
            saeule(g, w.xz(m + q * (h - .11), -.17), y0, ys, .06, HELL, 6)
            block(g, w, *sorted((m + q * (h - .02), m + q * (H + .06))), ys - .16, ys + .02, 0, .15, S, **DU)
        for a, c in zip(X[:-1], X[1:]):
            saeule(g, v.xz((a + c) / 2, .02), y0, yo - b * .55, min(.07, (teil - b) * .36), HELL, 6)
        g.grp = gr
    return o


def kopfstreb(g, w, s, b, stufen, b1, p1, yt, yg, rosette=True, y0=UK, k=A, aus=.12):
    """Strebepfeiler: stufen [(Vorsprung, Fuß der Schräge, Ende der Schräge)] von unten nach oben, darüber der Schaft b1 x p1 mit Giebelkopf (Traufe yt, First yg)"""
    ya = y0
    for i, (p, ys, ye) in enumerate(stufen):
        q, bq = (stufen[i + 1][0], b) if i + 1 < len(stufen) else (p1, b1)
        g.sweep(S, [(s - b / 2, 0), (s - b / 2, p), (s + b / 2, p), (s + b / 2, 0)], [(0, ya), (0, ys)], w=w, **k)
        prisma(g, w, s, b / 2 + .05, p + .06, ys, b / 2 + .05, p + .06, ys + .10, S, **DU)
        fuge(g, S, [punkt(w, s + x * (b / 2 + .05), ys, d) for x, d in ((-1, 0), (1, 0), (1, p + .06), (-1, p + .06))], (0, -1, 0), **DU)
        prisma(g, w, s, b / 2 + .05, p + .06, ys + .10, bq / 2, q, ye, S, **dict(ash=1.0, age=.92))
        ya = ye
    h, d1 = b1 / 2 + aus, p1 + .10
    e, m = kappenmitte(b1 / 2, h, yt, yg, .12), kappenmitte(0, h, yt, yg, .12)
    g.sweep(S, [(s - b1 / 2, 0), (s - b1 / 2, p1), (s + b1 / 2, p1), (s + b1 / 2, 0)], [(0, ya), (0, e)], w=w, **k)
    fuge(g, S, [punkt(w, s - b1 / 2, e, p1), punkt(w, s + b1 / 2, e, p1), punkt(w, s, m, p1)], (w.n[0][0], 0, w.n[0][1]), **dict(k, ash=0))
    kappe(g, w.xz(s, -.02), w.xz(s, d1), h, yt, yg, .12, S, DU)
    if rosette and not lmlib.GROB:
        g.scheibe(w, s, yt + (yg - yt) * .12, [(.21, p1 + .015), (.18, p1 + .06), (0, p1 + .05)], 10, S, **DU)


def eckpfeiler(g, w, s, b=.94, p=(1.30, 1.08, .76), b1=.82, p1=.46, yt=10.35, yg=11.25, rosette=True, fuss_=.12):
    """Strebepfeiler von Schiff und Querhaus: breiter Fuß mit umlaufendem Gesims, lange steile Schräge, Schaft mit Giebelkopf. p = Vorsprung von Fuß, Schräge unten und oben"""
    B = b / 2 + fuss_
    U = lambda e, q: [(s - e, 0), (s - e, q), (s + e, q), (s + e, 0)]
    if lmlib.FLACH:
        kopfstreb(g, w, s, b, [(p[1], 6.15, 6.5), (p[2], 7.85, 8.65)], b1, p1, yt, yg, rosette)
        return
    g.sweep(S, U(B, p[0]), [(0, UK), (0, 2.66)], w=w, **A)
    g.sweep(S, U(B, p[0]), [(.13, UK), (.13, PH - .12), (0, PH)], w=w, **dict(SO, age=.62))
    g.sweep(S, U(B, p[0]), [(0, GS - .33), (.07, GS - .27), (.15, GS - .16), (.15, GS - .05)], w=w, **DU)
    prisma(g, w, s, B + .15, p[0] + .15, GS - .05, b / 2, p[1], 3.36, S, **DU)
    prisma(g, w, s, b / 2, p[1], 3.36, b / 2, p[2], 6.15, S, **dict(ash=1.0, age=.90))
    kopfstreb(g, w, s, b, [(p[2], 7.85, 8.65)], b1, p1, yt, yg, rosette, y0=6.15)


def aufsatz(g, w, m, b, y0, y1, dick=.55, haube=False):
    """Giebelaufsatz bündig über der Giebelspitze: Pfeiler, Schultern, schmalerer Kopf mit Satteldachkappe, First längs der Wand;
    haube = der Kopf ist mit hellem Blech verkleidet"""
    h, c, d = y1 - y0, b * .39, -dick / 2
    ya, yb, yt = y0 + h * .60, y0 + h * .68, y0 + h * (.86 if haube else .82)
    kopf, kk = (ZI, NN) if haube else (S, DU)
    f = pfosten if lmlib.FLACH else block
    f(g, w, m - b / 2, m + b / 2, y0, ya, -dick, .045, S, **A)
    if lmlib.GROB:
        f(g, w, m - c, m + c, ya, y1 - .15, -dick + .06, -.04, kopf, **kk)
        return
    block(g, w, m - b / 2 - .05, m + b / 2 + .05, ya - .02, ya + .10, -dick - .05, .07, S, **DU)
    block(g, w, m - b / 2 + .03, m + b / 2 - .03, ya + .10, yb, -dick - .01, .03, S, **DU)
    block(g, w, m - c, m + c, yb, yt, -dick + .05, -.03, kopf, **kk)
    e = dick / 2 + .06
    for q in (-1, 1):                                        # Giebeldreiecke an den Schmalseiten
        s = m + q * c
        fuge(g, S, [punkt(w, s, yt - .01, d - e + .08), punkt(w, s, yt - .01, d + e - .08), punkt(w, s, kappenmitte(0, e, yt, y1, .08), d)], (w.t[0][0] * q, 0, w.t[0][1] * q), **DU)
    kappe(g, w.xz(m - c - .07, d), w.xz(m + c + .07, d), e, yt, y1, .08, KU if haube else S, KH if haube else DU)
    g.scheibe(w, m, ya - .30, [(.19, .02), (.15, .10), (.09, .08), (0, .10)], 10, S, **DU)


def giebelrand(g, w, F, dick, mat=S, k=None, vor=.12):
    """Abdeckung eines Giebels der Mauerdicke dick"""
    g.sweep(mat, F, [(.03, -dick - .05), (.14, -dick - .05), (.14, vor), (-.02, vor), (-.06, 0)], w=w, plane='v', caps=True, **(k or DU))


def giebelkante(g, w, F, dick, mat=S):
    """bündige Giebelkante ohne vorstehende Abdeckung: Mauerkrone (S) oder Schieferortgang (T)"""
    g.sweep(mat, F, [(.02, -dick - .03), (.07, -dick - .03), (.07, .035), (-.01, .035), (-.03, 0)], w=w, plane='v', caps=True, **(A if mat == S else TD))


def giebelruecken(g, w, m, half, yt, st, dick, tiefe=1.2):
    """Rückseite eines Giebels über dem Dach"""
    if lmlib.FLACH:
        return
    n = -w.n[0]
    for q in (-1, 1):
        fuge(g, S, [punkt(w, s, y, -dick) for s, y in ((m, yt), (m + q * half, yt - st * half), (m + q * half, yt - st * half - tiefe), (m, yt - tiefe))], (n[0], 0, n[1]), **A)


def eckstein(g, w, s, b, y0, y1, yg, aus=.24, hinten=.6):
    """Kragstein an der Giebelecke mit Satteldachkappe"""
    if lmlib.GROB:
        block(g, w, s - b / 2, s + b / 2, y0, y1 + .1, -hinten, aus, S, **DU)
        return
    block(g, w, s - b / 2, s + b / 2, y0, y1, -hinten, aus, S, **A)
    prisma(g, w, s, b / 2 - .06, .02, y0 - .30, b / 2, aus, y0, S, **DU)
    h = b / 2 + .07
    for d, n in ((aus, 1), (-hinten, -1)):
        fuge(g, S, [punkt(w, s - b / 2, y1 - .01, d), punkt(w, s + b / 2, y1 - .01, d), punkt(w, s, kappenmitte(0, h, y1, yg, .09), d)], (w.n[0][0] * n, 0, w.n[0][1] * n), **DU)
    kappe(g, w.xz(s, -hinten - .04), w.xz(s, aus + .07), h, y1 + .004, yg, .09, S, DU)


def steinkreuz(g, w, m, y0, y1, arm, d=0.0):
    """Steinkreuz mit Blattenden und Scheibe in der Mitte auf gestuftem Sockel"""
    h = y1 - y0
    ya, t = y1 - arm * .98, .10 * h ** .5
    c = w.xz(m, d)
    if lmlib.FLACH:
        pfosten(g, w, m - t, m + t, y0, y1, d - t, d + t, S, **DU)
        pfosten(g, w, m - arm, m + arm, ya - t, ya + t, d - t, d + t, S, **DU)
        return
    g.lathe(S, c, [(t * 2.6, y0 - .15), (t * 2.4, y0 + h * .10), (t * 1.5, y0 + h * .16), (t * 1.2, y0 + h * .30)], 6, **DU)
    block(g, w, m - t, m + t, y0 + h * .2, y1 - .03, d - t, d + t, S, **DU)
    block(g, w, m - arm + .03, m + arm - .03, ya - t, ya + t, d - t * .97, d + t * .97, S, **DU)
    if lmlib.GROB:
        return
    gr, g.grp = g.grp, 'nah'
    for x, y in ((-arm + t, ya), (arm - t, ya), (0, y1 - t)):
        block(g, w, m + x - t * (1.0 if x else 1.9), m + x + t * (1.0 if x else 1.9), y - t * (1.9 if x else 1.0), y + t * (1.9 if x else 1.0), d - t * 1.15, d + t * 1.15, S, **DU)
    v = W_(w.xz(w.L, d), w.xz(0, d))
    for e, s in ((w, m), (v, w.L - m)):
        b = d if e is w else 0
        g.scheibe(e, s, ya, [(arm * .46, b), (arm * .46, b + t * 1.25), (arm * .30, b + t * 1.35), (arm * .28, b + t * 1.1), (0, b + t * 1.1)], 12, S, **DU)
    g.grp = gr


def nebentuer(g, w, m, b, y0, y1, d):
    """einflügelige helle Holztür der Treppenhäuser mit zwei großen Rankenbändern"""
    k = dict(ash=0, age=.35)
    g.rect(w, m - b / 2 - .02, m + b / 2 + .02, y0 - .02, y1 + .02, d, TH, **k)
    if lmlib.GROB:
        return
    gr, g.grp = g.grp, 'nah'
    a, h = m - b / 2, y1 - y0
    for s in (.2, .4, .6, .8):                               # Fugen der senkrechten Bretter
        g.rect(w, a + b * s - .006, a + b * s + .006, y0, y1, d + .004, 'TuerDunkel', **NN)
    for f in (.20, .77):
        g.box(w, a, a + b * .72, y0 + h * f - .03, y0 + h * f + .03, d, d + .025, ZI, faces='ftb', **NN)
        for v in (-1, 1):
            bogenstab(g, w, a + b * .34, y0 + h * f + v * .15, .15, d + .012, .022, 7, *((-90, 150) if v > 0 else (-150, 90)), mat=ZI)
    g.scheibe(w, m + b * .38, y0 + h * .45, [(.045, d + .02), (.03, d + .07), (0, d + .07)], 6, EI, **NN)
    g.grp = gr


def kleetuer(g, w, m, b, y0, ys, top, tief=.34, neben=True):
    """Kleeblattportal mit Sturz, Rosette im Bogenfeld und heller Umrahmung"""
    o = Klee(m, b, y0, ys + .12, top)
    if lmlib.FLACH:
        g.rect(w, o.a, o.b, y0, ys, .05, TH if neben else 'TuerBraun', ash=0, age=.4)
        o.flach = True
        return o
    g.sweep(S, o.contour(), [(0, 0), (-.05, -.08), (0, -.10), (0, -tief)] if not lmlib.GROB else [(0, 0), (0, -tief)], w=w, plane='v', **HELL)
    rahmen(g, w, o, .24)
    s = o.ss()
    g.between(w, s, np.full_like(s, ys), o.hi(s), -.16, S, **HELL)
    g.box(w, o.a, o.b, ys - .02, ys + .14, -.17, -.10, S, faces='ftb', **HELL)
    if not lmlib.GROB:
        g.scheibe(w, m, ys + (top - ys) * .48, [(b * .24, -.15), (b * .20, -.10), (0, -.11)], 10, S, **SAND)
    (nebentuer if neben else tuerblatt)(g, w, m, b, y0, ys, -tief + .06)
    g.dach('StufenSand', [punkt(w, o.a, y0, .02), punkt(w, o.b, y0, .02), punkt(w, o.b, y0 + .01, -tief), punkt(w, o.a, y0 + .01, -tief)], ash=0, age=.5)
    return o


# ---------------------------------------------------------------- Turm
def turm(g):
    dg = .50                                                 # Dicke der Steingiebel
    for q in (-1, 1):
        w, s = laengs(q, HZ, TX - HX, TX + HX)
        m = HX
        O = schall(g, w, m, q)
        O += paar(g, w, m, .67, .42, 30.05, 31.22, 31.62, tief=.26, glas='GlasMilch')
        F = [(0, TG - TN * HX), (m, TG), (w.L, TG - TN * HX)]
        giebelwand(g, w, F, 6.5, O, 0, S, **AT)
        giebelrand(g, w, [(.02, F[0][1] + .02), (m, TG + .02), (w.L - .02, F[0][1] + .02)], dg)
        giebelruecken(g, w, m, HX, TG, TN, dg, .5)
        if not lmlib.GROB:
            g.lathe(S, w.xz(m, -.2), [(.17, TG - .1), (.12, TG + .25), (.15, TG + .38), (0, TG + .52)], 6, **DU)
        uhr(g, w, m, 22.11, 1.15, S, zeiger=EI, zeit=(9.5, 6.0), ziffern='roemisch', age=.12)
        bandsims(g, w, turmlinie(w, m), .20, .34)
    for o in (-1, 1):
        w, s = quer(o, TX + o * HX, -HZ, HZ)
        m = HZ
        O = schall(g, w, m, 0)
        if o < 0:
            O += westwand(g, w, m)
        g.panel(w, 0, w.L, UK if o < 0 else 9.0, TY - .02, O, 0, S, **AT)
        bandsims(g, w, turmlinie(w, m), .20, .34)
        g.sweep(S, [w.xz(.5), w.xz(w.L - .5)], [(0, TY - .55), (.05, TY - .45), (.09, TY - .30), (.09, TY - .12), (.02, TY - .10)], caps=True, **SAND)
        g.sweep(ZI, [w.xz(.45), w.xz(w.L - .45)], [(.02, TY - .16), (.17, TY - .14), (.19, TY + .02), (-.10, TY + .03)], caps=True, **NN)
        for a in (.33, w.L - .33):
            eckstein(g, w, a, .66, 28.45, 29.55, 30.12)
        if not lmlib.GROB:                                   # Wasserspeier
            for a, y in ((.55, 26.8), (w.L - .55, 26.8)):
                g.tube(S, [punkt(w, a, y - .16, -.05), punkt(w, a, y, .25), punkt(w, a, y + .06, .62)], [.17, .14, .09], 6, **DU)
                g.tube(S, [punkt(w, a, y + .06, .60), punkt(w, a, y + .03, .74)], [.11, .05], 6, **DU)
        gaube(g, w, m, o)
    helmspitze(g)


def turmlinie(w, m):
    """Gesims unter den Schallöffnungen: an den Ecken 23,7, in der Mitte 24,45"""
    a = 2.02
    return [(-.12, 23.68), (m - a, 23.68), (m - a, 24.42), (m + a, 24.42), (m + a, 23.68), (w.L + .12, 23.68)]


def schall(g, w, m, q):
    """zwei Schallöffnungen mit Mittelsäule unter gekehlten Bögen"""
    O = []
    for c in (m - 1.075, m + 1.075):
        o = spitz(c, 1.90, 24.46, 26.60, 27.93, 12)          # äußere Bogenstufe
        i = spitz(c, 1.24, 24.60, 26.60, 27.62, 12)
        if lmlib.FLACH:
            s = i.ss()
            g.between(w, s, i.lo(s), i.hi(s), .05, 'TuerDunkel', **NN)
            o.flach = True
            O.append(o)
            continue
        V = o.contour(w.ds)
        g.sweep(S, V, [(0, 0), (-.10, -.06), (-.14, -.22)], w=w, plane='v', **HELL)
        B = [p for p in V if p[1] >= 26.6 - 1e-6]
        g.sweep(S, B, [(.10, 0), (.10, .07), (0, .07), (0, 0)], w=w, plane='v', caps=True, **SAND)
        v = W_(w.xz(0, -.22), w.xz(w.L, -.22))
        s = o.ss(w.ds)
        giebelwand(g, v, [(o.a, o.top), (o.b, o.top)], 24.45, [i], 0, S, **HELL)
        g.sweep(S, i.contour(w.ds), [(0, 0), (0, -.34)], w=v, plane='v', **SAND)
        t = -.22 - .30
        u = spitz(c, 1.24, 26.60, 26.60, 27.62, 12)
        s = u.ss()
        g.between(w, s, np.full_like(s, 26.62), u.hi(s), t, 'LadenBraun', ash=0, age=.9)
        g.rect(w, i.a - .02, i.b + .02, 24.5, 26.64, t - .12, 'TuerDunkel', **NN)
        if not lmlib.GROB:
            gr, g.grp = g.grp, 'nah'
            for j in range(8):
                y = 24.66 + j * .245
                g.dach('LadenBraun', [punkt(w, i.a, y, t + .16), punkt(w, i.b, y, t + .16), punkt(w, i.b, y + .22, t - .08), punkt(w, i.a, y + .22, t - .08)], age=.35, ash=0)
            for a, b, ya, yb in ((.055, .055, 26.72, 27.28), (.17, .17, 26.95, 27.09)):
                g.rect(w, c - a, c + b, ya, yb, t + .012 + (.004 if a > .1 else 0), 'GranitHell', **NN)
            g.grp = gr
            g.dach(S, [punkt(w, o.a, 24.46, .02), punkt(w, o.b, 24.46, .02), punkt(w, o.b, 24.62, -.54), punkt(w, o.a, 24.62, -.54)], **DU)
        O.append(o)
    # Mittelpfeiler: die Bögen berühren sich, davor die Säule
    a, b = O[0].b, O[1].a
    if not lmlib.GROB:
        g.lathe(S, w.xz(m, -.08), [(.27, 24.46), (.27, 24.62), (.20, 24.76), (.17, 24.80)], 10, **SAND)
        g.lathe(S, w.xz(m, -.08), [(.17, 24.80), (.17, 26.02), (.20, 26.08), (.18, 26.12), (.30, 26.42)], 10, **SAND)
        block(g, w, m - .33, m + .33, 26.40, 26.60, -.40, .24, S, **SAND)
    return O


def gaube(g, w, m, o):
    """verschieferte Gaube bündig über der Ost- und Westwand: Dreilicht, Krüppelwalm und Knauf stehen in dachkoerper()"""
    c = m - o * .10
    d = -.06
    F = [(c - 1.45, TY + .75), (c - 1.45, 31.90), (c - .77, 33.50), (c + .77, 33.50), (c + 1.45, 31.90), (c + 1.45, TY + .75)]
    P = [(c - 1.45, 31.90), (c - .77, 33.50), (c + .77, 33.50), (c + 1.45, 31.90)]
    L = [Op(c + x, .36, 30.55, 32.30 + h) for x, h in ((-.50, 0), (0, .62), (.50, 0))]
    giebelwand(g, w, P, TY - .02, L if not lmlib.GROB else (), d, T, **TK)
    for l in L:
        if lmlib.GROB:
            g.rect(w, l.a, l.b, l.y0, l.y1, d + .03, 'TuerDunkel', **NN)
            continue
        g.sweep(KU, [(l.a, l.y0), (l.a, l.y1), (l.b, l.y1), (l.b, l.y0)], [(.05, d), (.05, d + .04), (0, d + .04), (0, d - .16)], w=w, plane='v', closed=True, **dict(KH, age=.45))
        scheibchen(g, w, l, d - .15, 'TuerDunkel')
        g.rect(w, l.a, l.b, l.y0, l.y0 + .34, d - .10, 'GranitHell', **NN)
    v = w
    for q in (-1, 1):                                        # Wangen bis in die Helmfläche
        s = c + q * 1.45
        a = (3.31 - .0906 * (31.9 - 30)) - HX - .10
        fuge(g, T, [punkt(v, s, TY - .02, d), punkt(v, s, 31.92, d), punkt(v, s, 31.92, a - .3), punkt(v, s, TY - .02, -.60)], (v.t[0][0] * q, 0, v.t[0][1] * q), **TD)
    if not lmlib.GROB:
        g.sweep(KU, P, [(.09, d - .10), (.09, d + .08), (0, d + .08), (-.02, d)], w=w, plane='v', caps=True, **dict(KH, age=.35))
        e = w.xz(c, d - .04)
        g.lathe(KU, e, [(.07, 33.45), (.04, 33.7), (.035, 34.6)], 6, **KH)
        kugel(g, e, 34.72, .13, segs=8)


def helmspitze(g):
    """Kupferspitze mit Kugel, Kreuz und goldenem Schwan"""
    r = .36
    n = 8 if not lmlib.GROB else 5
    fernprofil(g, KU, C, [(r * 1.10, 62.45), (r * 1.18, 62.62), (r * .86, 62.90), (.20, 64.7), (.13, 66.3), (.22, 66.42), (.22, 66.52), (.10, 66.60)], n, **KH)
    kugel(g, C, 66.88, .40, segs=14)
    k = dict(ash=0, age=.1)
    if lmlib.GROB:
        fernprofil(g, EI, C, [(.05, 67.1), (.04, 70.6)], 3, **NN)
        w = W_((TX - 1, ZA), (TX + 1, ZA))
        block(g, w, .45, 1.55, 70.55, 71.35, -.05, .05, 'Gold', **k)
        return
    gr, g.grp = g.grp, 'nah'
    g.tube(EI, [(TX, 67.2, ZA), (TX, 70.7, ZA)], [.055, .035], 6, **NN)
    g.tube('Gold', [(TX - .42, 69.0, ZA), (TX + .42, 69.0, ZA)], .035, 5, **k)
    g.tube('Gold', [(TX, 68.5, ZA), (TX, 69.45, ZA)], .05, 5, **k)
    # Schwan: Leib, Hals, Schwanz
    g.tube('Gold', [(TX - .62, 71.15, ZA), (TX - .38, 70.95, ZA), (TX, 70.80, ZA), (TX + .30, 70.92, ZA), (TX + .42, 71.18, ZA)], [.04, .17, .24, .19, .08], 8, **k)
    g.tube('Gold', [(TX + .34, 71.0, ZA), (TX + .50, 71.25, ZA), (TX + .38, 71.52, ZA), (TX + .44, 71.76, ZA), (TX + .66, 71.70, ZA)], [.11, .075, .06, .08, .02], 7, **k)
    g.grp = gr
    e = 1.996
    for x in (-e, e):
        for z in (-e, e):
            c = (TX + x, ZA + z)
            g.lathe(KU, c, [(.10, 43.85), (.05, 44.3), (.035, 45.25)], 6, **KH)
            kugel(g, c, 45.4, .15, segs=8)


def westwand(g, w, m):
    """Rose, Gesims und Dreifenstergruppe der Turmfront; das Portal steht davor"""
    y, R = 7.88, 1.02
    if lmlib.FLACH:
        o = rosenfenster(g, w, m, y, 1.0, 3, ring_=.28)
        O = [o]
    else:
        o = Op(m, 2.36, y - 1.18, y + 1.18, 'oval', n=28)
        rahmen_ = o.contour()
        g.sweep(S, rahmen_, [(.13, 0), (.13, .03), (0, .03), (-.18, -.46)], w=w, plane='v', closed=True, **HELL)
        v = W_(w.xz(0, -.46), w.xz(w.L, -.46))
        passring(g, v, m, y, R, 3, 0, .16, k=HELL, je=10)
        g.rect(w, m - R, m + R, y - R, y + R, -.60, GL, **NN)
        O = [o]
    if not lmlib.FLACH:
        P = [w.xz(0, -1.6), w.xz(0), w.xz(w.L), w.xz(w.L, -1.6)]
        g.sweep(S, P, [(0, 9.84), (.10, 9.91), (.21, 9.98), (.21, 10.11), (.09, 10.24), (0, 10.58)], caps=True, **DU)
    for s in (m - 3.31, m + 3.31):                           # stehen auf dem vortretenden Erdgeschoss
        kopfstreb(g, w, s, 1.08, [(.92, 7.42, 8.05)], .86, .50, 8.85, 9.93, k=AT, y0=2.9)
    if lmlib.FLACH:
        for x in (-.92, 0, .92):
            g.rect(w, m + x - .13, m + x + .13, 10.75, 12.2, .05, GL, **NN)
    else:
        n = Op(m, 2.5, 10.64, 12.45)
        g.sweep(S, [(n.a, n.y0), (n.a, n.y1), (n.b, n.y1), (n.b, n.y0)], [(0, 0), (0, -.34)], w=w, plane='v', closed=True, **SAND)
        F = [Op(m + x, .27, 10.72, 12.2) for x in (-.92, 0, .92)]
        g.panel(w, n.a, n.b, n.y0, n.y1, F, -.34, S, **A)
        for f in F:
            g.sweep(S, [(f.a, f.y0), (f.a, f.y1), (f.b, f.y1), (f.b, f.y0)], [(0, -.34), (0, -.52)], w=w, plane='v', closed=True, **SAND)
            scheibchen(g, w, f, -.50)
        for x in (-.46, .46):
            if not lmlib.GROB:
                g.lathe(S, w.xz(m + x, -.14), [(.24, 10.62), (.24, 10.74), (.15, 10.86), (.14, 12.0), (.22, 12.3), (.22, 12.46)], 8, **SAND)
        O.append(n)
    westportal(g)
    return O


def westportal(g):
    """Vorbau mit gestuftem Spitzbogenportal, Giebel, Relief und Kreuz"""
    XP, HP, YP, NP = -20.84, 2.64, 3.02, 1.333
    HB = HZ + .10                                            # halbe Breite des Erdgeschosses
    w, _ = quer(-1, XP, -HB, HB)
    m = HB
    L = XP - (TX - HX)                                       # negative Tiefe bis zur Turmwand
    y0, ys = .43, 2.37
    F = [(m - HP, YP), (m, YP + NP * HP), (m + HP, YP)]
    o = spitz(m, 3.88, y0, ys, 4.57, 18)
    if lmlib.FLACH:
        s = o.ss()
        g.between(w, s, o.lo(s), o.hi(s), .04, S, **HELL)
        g.rect(w, m - .75, m + .75, y0, 2.1, .08, 'TuerBraun', ash=0, age=.5)
        o.flach = True
    else:
        V = o.contour()
        g.sweep(S, V, [(0, 0), (-.03, .06), (-.10, .06), (-.14, -.01), (-.27, -.04), (-.31, -.12), (-.39, -.18), (-.42, -.18), (-.42, -.34)] if not lmlib.GROB else [(0, 0), (-.42, -.34)], w=w, plane='v', **dict(ash=0, age=.62))
        g.sweep(S, V, [(-.42, -.34), (-.48, -.40), (-.70, -.44), (-.70, -.52), (-.78, -.56), (-.88, -.56), (-.92, -.68), (-1.04, -.72), (-1.16, -.86)] if not lmlib.GROB else [(-.42, -.34), (-1.16, -.86)], w=w, plane='v', **HELL)
        d = -.86
        i = spitz(m, 1.66, 2.12, 2.30, 3.36, 14)
        s = i.ss()
        g.between(w, s, i.lo(s), i.hi(s), d + .01, S, **HELL)
        tuerblatt(g, w, m, 1.58, y0, 2.14, d - .06)
        g.box(w, m - .84, m + .84, 2.10, 2.24, d - .08, d + .08, S, faces='ftb', **HELL)
        g.scheibe(w, m, 2.74, [(.36, d + .01), (.36, d + .06), (.29, d + .06), (.28, d + .025)], 14, S, **HELL)
        g.scheibe(w, m, 2.74, [(.28, d + .024), (0, d + .0245)], 12, GL, **NN)
        if not lmlib.GROB:
            gr, g.grp = g.grp, 'nah'
            for q in (-1, 1):
                g.scheibe(w, m + q * .42, 2.46, [(.13, d + .02), (.11, d + .06), (.04, d + .04), (0, d + .07)], 10, S, **HELL)
                bogenstab(g, w, m + q * .36, 2.52, .27, d + .03, .03, 7, *((-40, 130) if q > 0 else (50, 220)))
            bogenstab(g, w, m, 2.80, .47, d + .03, .03, 8, 30, 150)
            B = [p for p in V if p[1] >= ys - 1e-6]          # Laubfries im mittleren Bogen
            K = [((p[0] - m) * (1 - .59 / 1.94) + m, ys + (p[1] - ys) * (1 - .59 / 2.2)) for p in B]
            l = np.concatenate([[0], np.cumsum([math.dist(a, b) for a, b in zip(K[:-1], K[1:])])])
            for j, t in enumerate(np.arange(.08, l[-1], .17)):
                x, y = (float(np.interp(t, l, [p[a] for p in K])) for a in (0, 1))
                g.scheibe(w, x, y, [(.10, -.45), (.05, -.37), (0, -.39)], 6, S, **HELL)
            g.grp = gr
        for q in (-1, 1):
            for e, dd, r, k in ((.21, -.10, .105, DU), (.60, -.40, .10, HELL), (.95, -.62, .095, HELL)):
                c, x = w.xz(m + q * (1.94 - e), dd), m + q * (1.94 - e)
                if lmlib.GROB:
                    g.lathe(S, c, [(r, .5), (r, 2.0)], 5, **HELL)
                    continue
                g.lathe(S, c, [(r * 1.6, .96), (r * 1.6, 1.02), (r * 1.2, 1.08), (r * 1.4, 1.13), (r, 1.18)], 8, **k)
                g.lathe(S, c, [(r, 1.18), (r, 2.0)], 10, **HELL)
                g.lathe(S, c, [(r, 2.0), (r * 1.3, 2.05), (r * 1.15, 2.10), (r * 1.75, 2.26)], 8, **k)
                block(g, w, x - r * 1.9, x + r * 1.9, 2.26, 2.39, dd - r * 1.9, dd + r * 1.9, S, **k)
                block(g, w, x - r * 1.9, x + r * 1.9, y0 - .1, .97, dd - r * 1.9, dd + r * 1.9, S, **dict(k, age=.45))
    # Erdgeschoss in voller Breite, darüber der Giebel des Vorbaus
    giebelwand(g, w, [(0, GS), (m - HP, GS)] + F[:1] + F[1:2] + F[2:] + [(m + HP, GS), (w.L, GS)], UK, [o], 0, S, **AT)
    for q in (-1, 1):
        v, _ = laengs(q, HB, XP, TX - HX)
        g.rect(v, 0, v.L, UK, GS, 0, S, **AT)
        c = sorted((ZA + q * (HP - .4), ZA + q * (HB + .02)))
        g.dach(S if not lmlib.GROB else T, [(XP - .02, GS + .10, c[0]), (XP - .02, GS + .10, c[1]), (TX - HX, GS + .75, c[1]), (TX - HX, GS + .75, c[0])], **DU)
        fuge(g, S, [(XP - .02, GS + .10, ZA + q * HB), (TX - HX, GS + .75, ZA + q * HB), (TX - HX, GS - .1, ZA + q * HB), (XP - .02, GS - .1, ZA + q * HB)], (0, 0, q), **DU)
        if not lmlib.FLACH:
            u = [(XP, ZA + q * (HP - .02)), (XP, ZA + q * HB), (TX - HX, ZA + q * HB)]
            sockelsims(g, *(u if q < 0 else u[::-1])[::-1])
            u[0] = (XP, ZA + q * 2.0)
            fuss(g, *(u if q < 0 else u[::-1])[::-1])
    if not lmlib.FLACH:
        for q in (-1, 1):
            g.dach(T, [(XP + .02, YP + .06 - .02, ZA + q * HP), (TX - HX, YP + .06 - .02, ZA + q * HP), (TX - HX, YP + NP * HP - .02, ZA), (XP + .02, YP + NP * HP - .02, ZA)], **TD)
            # Zinkanschluss zwischen Vorbau und Strebepfeiler
            a, b = 1.95, 2.79
            g.dach(ZI, [(XP + .10, 3.22, ZA + q * a), (XP + .10, 3.22, ZA + q * b), (TX - HX, 4.02, ZA + q * b), (TX - HX, 4.02, ZA + q * a)], **NN)
            fuge(g, S, [(XP + .10, 3.22, ZA + q * a), (XP + .10, 3.22, ZA + q * b), (XP + .10, 2.9, ZA + q * b), (XP + .10, 2.9, ZA + q * a)], (-1, 0, 0), **DU)
    else:
        for q in (-1, 1):
            g.dach(T, [(XP, YP, ZA + q * HP), (TX - HX, YP, ZA + q * HP), (TX - HX, YP + NP * HP, ZA), (XP, YP + NP * HP, ZA)], **TD)
    if not lmlib.FLACH:
        E_l = [(m - HP - .14, YP - .10), (m, YP + NP * HP + .10), (m + HP + .14, YP - .10)]
        g.sweep(S, E_l, [(.02, -.16), (.05, -.16), (.05, .20), (-.04, .20), (-.14, .10), (-.17, 0)], w=w, plane='v', caps=True, **DU)
        g.sweep(ZI, E_l, [(.055, -.18), (.075, -.18), (.075, .22), (.03, .22)], w=w, plane='v', caps=True, **NN)
    # Relief im Giebeldreieck, Sockel und Kreuz
    if not lmlib.FLACH:
        fuge(g, S, [punkt(w, m - 1.10, 4.64, .02), punkt(w, m + 1.10, 4.64, .02), punkt(w, m, 6.10, .02)], (w.n[0][0], 0, w.n[0][1]), **dict(ash=0, age=1.0))
    if not lmlib.GROB:
        gr, g.grp = g.grp, 'nah'
        k = dict(ash=0, age=.95)
        c = w.xz(m, .02)
        g.lathe(S, c, [(.42, 4.64), (.41, 4.80), (.34, 4.99), (.31, 5.18), (.22, 5.37), (.23, 5.60), (.16, 5.73), (.07, 5.78)], 10, **k)
        kugel(g, w.xz(m, .06), 5.87, .12, S, 8, **k)
        for q in (-1, 1):
            g.tube(S, [punkt(w, m + q * .20, 5.64, .04), punkt(w, m + q * .34, 5.37, .14), punkt(w, m + q * .22, 5.21, .30)], [.09, .08, .06], 6, **k)
            g.tube(S, [punkt(w, m + q * .14, 5.16, .24), punkt(w, m + q * .19, 5.10, .42), punkt(w, m + q * .19, 4.70, .40)], [.12, .13, .10], 6, **k)
            kugel(g, w.xz(m + q * .64, .03), 4.98, .10, S, 6, **k)
            g.lathe(S, w.xz(m + q * .66, .0), [(.24, 4.65), (.20, 4.84), (.08, 4.92)], 6, **k)
        for q in (-1, 1):                                    # Laternen an den Strebepfeilern
            c = punkt(w, m + q * 3.52, 0, .42)
            p = lambda y: (c[0], y, c[2])
            g.tube(EI, [(c[0] + .45, 2.55, c[2]), (c[0] + .1, 2.62, c[2]), p(2.86)], .025, 5, **NN)
            fernprofil(g, 'GlasMilch', (c[0], c[2]), [(.01, 2.885), (.09, 2.88), (.15, 3.26)], 6, **NN)
            fernprofil(g, EI, (c[0], c[2]), [(.19, 3.26), (.06, 3.44), (.03, 3.56)], 6, **NN)
        g.grp = gr
    y = YP + NP * HP
    if lmlib.FLACH:
        steinkreuz(g, w, m, y - .3, 7.80, .40, d=-.16)
        return
    block(g, w, m - .60, m + .60, 6.00, 6.24, -.45, .20, S, **DU)
    block(g, w, m - .46, m + .46, 6.24, 6.42, -.40, .14, S, **DU)
    prisma(g, w, m, .30, .10, 6.42, .13, -.04, 6.82, S, **DU)
    fuge(g, S, [punkt(w, m - .30, 6.42, -.05), punkt(w, m + .30, 6.42, -.05), punkt(w, m + .13, 6.82, -.17), punkt(w, m - .13, 6.82, -.17)], (-w.n[0][0], .1, -w.n[0][1]), **DU)
    steinkreuz(g, w, m, 6.60, 7.80, .40, d=-.10)
    if not lmlib.GROB:                                       # drei breite Stufen und Handläufe
        for i, (b, a, h) in enumerate(((1.70, .55, y0), (1.98, .92, .29), (2.34, 1.30, .145))):
            g.box(w, m - b, m + b, UK, h, -.9 if i == 0 else 0, a, 'StufenSand', faces='flrt', ash=0, age=.45)
        gr, g.grp = g.grp, 'nah'
        for q in (-1, 1):
            g.tube(EI, [punkt(w, m + q * 1.62, 1.02, .04), punkt(w, m + q * 1.66, .98, .12), punkt(w, m + q * 2.30, .72, .72)], .02, 5, **NN)
        g.grp = gr
    else:
        g.box(w, m - 2.1, m + 2.1, UK, .29, -.9, 1.0, 'StufenSand', faces='flrt', ash=0, age=.45)


# ---------------------------------------------------------------- Anbauten am Turm mit den Treppentürmchen
def turmanbauten(g):
    for q in (-1, 1):
        w, s = laengs(q, BV, BX[0], XW + .02)
        O = [kleetuer(g, w, s(-14.50), 1.0, .02, 2.05, 2.78)]
        O += paar(g, w, s(-14.52), .66, .44, 5.0, 5.72, 6.08, tief=.28)
        O.append(schlitz(g, w, s(-16.25), .34, 1.0, 2.12, glas=GL))
        b, _ = laengs(q, BV, BX[1], XW + .02)
        s2 = _
        g.panel(w, 0, w.L, UK, 7.0, O, 0, S, **A)
        P = [spitzlicht(g, b, s2(-14.50), .34, 7.70, 9.72, 10.02, rand=.18)]
        g.panel(b, 0, b.L, 7.0, 11.62, P, 0, S, **A)
        # Westwand unter dem Pultdach und Westwand des hohen Teils
        v, t = quer(-1, BX[0], *sorted((q * HZ, q * BV)))
        F = [(0, 7.0), (v.L, 10.85)] if t(q * BV) < .1 else [(0, 10.85), (v.L, 7.0)]
        giebelwand(g, v, F, UK, (), 0, S, **A)
        giebelrand(g, v, [(a, y + .14) for a, y in F], .30, vor=.08)
        v, t = quer(-1, BX[1], *sorted((q * HZ, q * BV)))
        g.rect(v, 0, v.L, 6.6, 11.62, 0, S, **A)
        h_ = laengs(q, HZ, TX - HX, BX[0] + .3)[0]            # Turmwand im schmalen Rücksprung vor dem Anbau
        g.rect(h_, 0, h_.L, UK, 6.6, 0, S, **AT)
        # Sockelgesims, über der Tür hochgeführt
        a, e = s(-14.50) - .86, s(-14.50) + .86
        bandsims(g, w, [(-.14, GS - .1), (a, GS - .1), (a, 3.36), (e, 3.36), (e, GS - .1), (w.L, GS - .1)], .17, .36)
        x = [(BX[0], ZA + q * (HZ + .02)), (BX[0], ZA + q * BV)]
        sockelsims(g, *(x if q > 0 else x[::-1]))
        c0, c1 = sorted((s(-14.50) - .72, s(-14.50) + .72))
        for a, e, P in ((0, c0, [w.xz(0), w.xz(c0)]), (c1, w.L, [w.xz(c1), w.xz(w.L)])):
            fuss(g, *([x[0]] if q > 0 and a == 0 else []), *P, *([x[0]] if q < 0 and e == w.L else []))
        traufe(g, laengs(q, BV, BX[0], BX[1])[0], 0, BX[1] - BX[0], 7.12, .26, teil=0, k=SAND)
        if not lmlib.GROB:
            rohr(g, w, s(-18.5), .2, 7.0, .10)
            treppe(g, w, s(-14.50), 1.5, .02, 1, t=.35, d=0, h=.12)
        # Abdeckung des hohen Teils
        P = [(BX[1], ZA + q * HZ), (BX[1], ZA + q * BV), (XW + .02, ZA + q * BV)]
        P = P if q > 0 else P[::-1]
        streif(g, P, 11.42, 11.86) if lmlib.FLACH else g.sweep(S, P, [(0, 11.42), (.10, 11.50), (.18, 11.60), (.18, 11.70), (0, 11.86)], caps=True, **DU)
        turmchen(g, q)


def turmchen(g, q):
    c = (TT[0], ZA + q * TT[1])
    P = acht(c, TR_)
    # Übergang vom Rechteck ins Achteck: Steinschrägen
    x0, x1, v0, v1 = BX[1], XW + .02, HZ, BV
    R = []
    for p in P:
        dx, dz = p[0] - c[0], (p[1] - c[1]) * q
        if abs(dx) > abs(dz):
            R.append((x0 if dx < 0 else x1, ZA + q * (v1 if dz > 0 else v0)))
        else:
            R.append((x0 + .05 if dx < 0 else x1 - .05, ZA + q * (v1 if dz > 0 else v0)))
    dach_ring(g, S, [(R, 11.80), (P, 12.50)], **dict(ash=1.0, age=.85))
    for i in range(8):
        w = W_(P[i], P[(i + 1) % 8])
        O = []
        if w.n[0][1] * q > .5:
            O = [spitzlicht(g, w, w.L / 2, .30, 13.05, 14.18, 14.45, tief=.24, rand=.14)]
        g.panel(w, 0, w.L, 12.3, 15.22, O, 0, S, **A)
    g.sweep(S, P, [(0, 14.78), (.08, 14.86), (.16, 15.02), (.16, 15.14)], closed=True, **DU)
    # Anschluss an die Turmwand
    for o in (-1, 1):
        v, t = quer(o, c[0] + o * .92, *sorted((q * HZ, q * (TT[1] - 1.0))))
        g.rect(v, 0, v.L, 11.6, 15.2, 0, S, **A)
    R = acht(c, TR_ + .34)
    dach_ring(g, T, [(R, 15.14), (acht(c, .13), 18.98)], **TK)
    g.poly(T, [(x, 15.14, z) for x, z in R], n=(0, -1, 0), **TD)
    knauf(g, c, 18.92, 20.0, .20)


# ---------------------------------------------------------------- Schiff und Querhaus
def schiff(g):
    for q in (-1, 1):
        x1 = QX - QH
        w, s = laengs(q, NB, XW, x1 + .02)
        O = []
        for x in JO:
            O.append(rosengruppe(g, w, s(x), 2.35, 1.92, 8.0, 10.92, (8.05, 1.55, 6), (4, .82, .60, 6.02), 4.05, 6.30, 3.24))
            O.append(spitzlicht(g, w, s(x), .76, .78, 1.72, 2.16))
        g.panel(w, 0, w.L, UK, 11.80, O, 0, S, **A)
        traufe(g, w, 0, w.L, YT + .08)
        sockelsims(g, w.xz(0), w.xz(w.L))
        fuss(g, w.xz(0), w.xz(w.L))
        for x in SP:
            eckpfeiler(g, w, s(x + (.05 if x < -10 else 0)), .86, (1.24, 1.04, .74), .72, .52, 10.70, 11.42, rosette=False, fuss_=.11)
            if not lmlib.GROB:
                gr, g.grp = g.grp, 'nah'                     # Wasserspeier unter dem Pfeilerkopf
                a = s(x + (.05 if x < -10 else 0))
                g.tube(S, [punkt(w, a, 10.25, .5), punkt(w, a, 10.42, .78), punkt(w, a, 10.44, 1.12)], [.15, .13, .07], 6, **DU)
                g.grp = gr
        if not lmlib.GROB:
            rohr(g, w, s(x1 - .25), .2, 11.5, .10)
        # Westgiebel des Schiffs neben dem Turm
        v, t = quer(-1, XW, *sorted((q * HZ, q * NB)))
        F = sorted((t(q * a), YF - NG * a + .30) for a in (HZ, NB))
        giebelwand(g, v, F, UK, (), 0, S, **A)
        giebelrand(g, v, F, .45, k=DU)
        n = (1, 0, 0)
        if not lmlib.FLACH:
            fuge(g, S, [(XW + .45, YF - NG * a + e, ZA + q * a) for a, e in ((HZ, .30), (NB, .30), (NB, -.4), (HZ, -.4))], n, **A)
        z, _ = laengs(q, NB, XW, XW + .5)
        eckstein(g, z, .25, .62, 12.05, 12.90, 13.45, .30, .5)


def querhaus(g):
    for q in (-1, 1):
        w, s = laengs(q, QV, QX - QH, QX + QH)
        m = QH
        ya, dg = QF - QG * QH + .14, .55
        O = [rosengruppe(g, w, m, 3.50, 3.04, 9.05, 13.46, (9.27, 2.62, 'kreise'), (7, .815, .62, 6.0), 4.05, 6.32, 3.24, t=.42)]
        O += [spitzlicht(g, w, s(x), .76, .78, 1.72, 2.14) for x in (2.70, 8.70)]
        O += paar(g, w, s(5.52), .74, .40, 16.0, 17.34, 17.80, n=3, hoch=.72, tief=.30, rand=.16)
        F = [(0, ya), (m, QF + .14), (w.L, ya)]
        giebelwand(g, w, F, UK, O, 0, S, **A)
        giebelkante(g, w, F, dg)
        giebelruecken(g, w, m, QH, QF + .14, QG, dg, .8)
        aufsatz(g, w, s(5.56), 1.18, 20.9, 23.42)
        a = 3.05
        bandsims(g, w, [(-.05, 12.06), (m - a, 12.06), (m - a, 13.86), (m + a, 13.86), (m + a, 12.06), (w.L + .05, 12.06)], .20, .36)
        for e in (.34, w.L - .34):
            eckstein(g, w, e, .74, 11.92, 12.40, 12.80, .25, .62)
        sockelsims(g, w.xz(0), w.xz(w.L))
        fuss(g, w.xz(0), w.xz(w.L))
        for x in (QX - QH + .48, QX + QH - .48):
            eckpfeiler(g, w, s(x))
        # Seitenwände
        for o in (-1, 1):
            innen = NB if o < 0 else OH
            v, t = quer(o, QX + o * QH, *sorted((q * innen, q * QV)))
            g.rect(v, 0, v.L, UK if o < 0 else 6.5, 11.90, 0, S, **A)
            if o > 0:
                g.rect(v, *sorted((t(q * NV), t(q * QV))), UK, 6.5, 0, S, **A)
            traufe(g, v, *sorted((t(q * (innen - .1)), t(q * (QV - .02)))), 11.92)
            if o < 0:
                eckpfeiler(g, v, t(q * (QV - .48)))
            else:                                            # im Osten steckt der Fuß im Nebentreppenhaus
                kopfstreb(g, v, t(q * 12.47), .94, [(.76, 7.85, 8.65)], .82, .46, 10.35, 11.25, y0=6.15)
            if o < 0:
                P = [v.xz(0), v.xz(v.L)]
                sockelsims(g, *P)
                fuss(g, *P)


def ostgiebel(g):
    """Schildgiebel zwischen Schiff und Chorarm mit Aufsatz, Seitenwände des Ostjochs"""
    w, s = quer(1, OX, -OH, OH)
    m = OH
    yo, dg = YF + .03, OX - OW
    F = [(0, yo - NO * OH), (m, yo), (w.L, yo - NO * OH)]
    giebelwand(g, w, F, 3.6, (), 0, S, **A)
    giebelkante(g, w, F, dg, T)
    giebelruecken(g, w, m, OH, yo, NO, dg, .9)
    aufsatz(g, w, m, 1.72, 21.7, 25.75, .66, haube=True)
    for a in (.38, w.L - .38):
        eckstein(g, w, a, .82, 11.72, 12.55, 13.35, .25, dg)
    for q in (-1, 1):
        v, t = laengs(q, OH, QX + QH - .02, OX)
        g.rect(v, 0, v.L, 3.5, 11.90, 0, S, **A)
        traufe(g, v, *sorted((t(QX + QH + .3), t(OX - .02))), YT + .08)


# ---------------------------------------------------------------- Chorarm, Umgang, Flügel, Nebentreppenhäuser
def chorarm(g):
    w, s = quer(1, CX, -CB, CB)
    m = CB
    ya, dg = CF - QG * CB + .03, .55
    O = [rosengruppe(g, w, m, 3.40, 2.62, 8.45, 12.88, (8.95, 1.96, 8), (5, .88, .68, 6.44), 4.80, 6.72, 4.52, t=.42)]
    O += paar(g, w, m, .56, .36, 14.5, 15.80, 16.20, tief=.30, rand=.10)
    F = [(0, ya), (m, CF + .03), (w.L, ya)]
    giebelwand(g, w, F, 3.4, O, 0, S, **A)
    giebelkante(g, w, F, dg, T)
    giebelruecken(g, w, m, CB, CF + .03, QG, dg, .8)
    a = 2.70
    bandsims(g, w, [(-.05, 11.46), (m - a, 11.46), (m - a, 13.05), (m + a, 13.05), (m + a, 11.46), (w.L + .05, 11.46)], .20, .36)
    for e in (.32, w.L - .32):
        eckstein(g, w, e, .70, 11.52, 12.15, 12.70, .25, .62)
    if lmlib.GROB:
        steinkreuz(g, w, m, 19.4, 22.6, .92, d=-.24)
    else:
        block(g, w, m - .50, m + .50, 19.1, 19.72, -.62, .16, S, **DU)
        block(g, w, m - .34, m + .34, 19.72, 20.18, -.52, .06, S, **DU)
        steinkreuz(g, w, m, 20.1, 22.62, .95, d=-.23)
    for q in (-1, 1):
        v, t = laengs(q, CB, OX - .02, CX)
        o = Op(t(17.7), 1.56, 8.25 - .78, 8.25 + .78, 'oval', n=20)
        if lmlib.FLACH:
            o = rosenfenster(g, v, t(17.7), 8.25, .62, 3, ring_=.22)
        else:
            g.sweep(S, o.contour(), [(.16, 0), (.16, .03), (0, .03), (-.10, -.22)], w=v, plane='v', closed=True, **HELL)
            u = W_(v.xz(0, -.22), v.xz(v.L, -.22))
            passring(g, u, t(17.7), 8.25, .70, 3, 0, .10, k=HELL, je=8)
            g.rect(v, t(17.7) - .7, t(17.7) + .7, 7.55, 8.95, -.31, GL, **NN)
        g.panel(v, 0, v.L, 3.4, 11.22, [o], 0, S, **A)
        traufe(g, v, *sorted((t(OX), t(CX - .02))), 11.32)
        if not lmlib.GROB:
            rohr(g, v, t(16.0), 5.4, 11.0, .10)


def umgang(g):
    w, s = quer(1, GX, -TV[0] - .1, TV[0] + .1)
    m = TV[0] + .1
    O = [kleetuer(g, w, m, .96, .70, 2.45, 2.98, neben=False)]
    O += [schlitz(g, w, m + x, .30, 1.20, 2.43, tief=.16, glas=GL) for x in (-1.46, 1.46)]
    g.panel(w, 0, w.L, UK, 3.46, O, 0, S, **A)
    traufe(g, w, 0, w.L, 3.60, .26, teil=0, k=SAND)
    fuss(g, w.xz(0), w.xz(m - .75))
    fuss(g, w.xz(m + .75), w.xz(w.L))
    # Podest und Stufen nach Norden (auf der Ostwand nach rechts)
    if lmlib.FLACH:
        g.box(w, m - .7, m + 1.6, UK, .5, 0, 1.15, 'StufenSand', faces='flrt', ash=0, age=.4)
    else:
        g.box(w, m - .72, m + .70, UK, .70, 0, 1.20, 'StufenSand', faces='flrt', ash=0, age=.4)
        for i in range(4):
            g.box(w, m + .70 + i * .30, m + 1.0 + i * .30, UK, .56 - i * .14, 0, 1.20, 'StufenSand', faces='frt', ash=0, age=.4)
        if not lmlib.GROB:
            gr, g.grp = g.grp, 'nah'
            P = lambda a, y, d: punkt(w, m + a, y, d)
            for d in (1.16, .06):
                H = [P(-.68, 1.62, d), P(.70, 1.62, d), P(1.90, 1.0, d)] if d > 1 else [P(.72, 1.62, d), P(1.90, 1.0, d)]
                g.tube(ZI, H, .025, 5, **NN)
                for a, y in (((-.68, .70), (0, .70), (.70, .70), (1.30, .30), (1.88, .0)) if d > 1 else ((.74, .70), (1.88, .0))):
                    g.tube(ZI, [P(a, y, d), P(a, y + (.92 if a < 1 else 1.0), d)], .02, 4, **NN)
            g.tube(ZI, [P(-.68, 1.62, 1.16), P(-.68, 1.62, .06)], .025, 5, **NN)
            g.grp = gr
    v, t_ = quer(1, CX, -8.0, 8.0)
    for q in (-1, 1):                                        # Trenngiebel zu den Flügeln, gestufte Abdeckung und Kopf auf Kragstein
        x1 = GX + .12
        for f, v0 in ((-q, TV[0]), (q, TV[1])):
            u, t = laengs(f, v0 if f == q else -v0, CX, x1)
            giebelwand(g, u, sorted((t(x), y) for x, y in ((CX, 5.42), (x1, 4.20))), 3.2, (), 0, S, **A)
            g.rect(u, *sorted((t(GX - .02), t(x1))), UK, 3.3, 0, S, **A)
        tafel(g, v, *sorted((t_(q * (TV[0] - .08)), t_(q * (TV[1] + .08)))), 4.10, x1 - CX + .10, 5.42, 0, .12, S, DU)
        w, t = quer(1, x1, *sorted((q * TV[0], q * TV[1])))
        g.rect(w, 0, w.L, UK, 4.20, 0, S, **A)
        if not lmlib.GROB:
            c = w.L / 2
            block(g, w, c - .33, c + .33, 3.45, 4.22, -.05, .22, S, **DU)
            prisma(g, w, c, .20, .02, 3.12, .33, .22, 3.45, S, **DU)
            kappe(g, w.xz(c, -.2), w.xz(c, .28), .40, 4.20, 4.56, .09, S, DU)
            fuge(g, S, [punkt(w, c - .33, 4.20, .22), punkt(w, c + .33, 4.20, .22), punkt(w, c, kappenmitte(0, .40, 4.20, 4.56, .09), .22)], (1, 0, 0), **DU)


def masswerkfenster(g, w, c, b, y0, top):
    """Rundbogenfenster der Flügel: Kreis über zwei Kleeblattbahnen"""
    r = b / 2
    ys = top - r
    o = Op(c, b, y0, ys, 'arch', n=12)
    if lmlib.FLACH:
        s = o.ss()
        g.between(w, s, o.lo(s), o.hi(s), .05, GL, **NN)
        o.flach = True
        return o
    tief = .28
    g.sweep(S, o.contour(w.ds), [(.24, 0), (.24, .02), (0, .02), (-.05, -.10), (-.05, -tief)] if not lmlib.GROB else [(0, 0), (0, -tief)], w=w, plane='v', caps=True, **HELL)
    q = b * .40
    K = [Klee(c + e * b * .235, b * .36, y0 + .02, y0 + (ys - y0) * .62, y0 + (ys - y0) * .92) for e in (-1, 1)] + [Op(c, 2 * r * .56, ys + r * .30 - r * .56, ys + r * .30 + r * .56, 'oval', n=14)]
    giebelwand(g, w, [(o.a, o.top), (o.b, o.top)], y0, K, -tief + .10, S, **HELL)
    for k in K:
        g.sweep(S, k.contour(), [(0, -tief + .10), (0, -tief)], w=w, plane='v', closed=k.kind == 'oval', **HELL)
    scheibchen(g, w, o, -tief + .005)
    boden(g, w, o, tief, fall=.02)
    return o


def fluegel(g):
    for q in (-1, 1):
        w, s = quer(1, GX, *sorted((q * TV[1], q * FV)))
        O = [masswerkfenster(g, w, s(q * v), 1.30, 1.18, 3.57) for v in (6.72, 9.70)]
        g.panel(w, 0, w.L, UK, 4.12, O, 0, S, **A)
        v, t = laengs(q, FV, NX1 - .02, GX)
        g.rect(v, 0, v.L, UK, 4.12, 0, S, **A)
        traufe(g, None, 0, 0, 4.30, .28, teil=0, k=SAND, weg=aussen(q, (NX1, FV), (GX, FV), (GX, TV[1])))
        P = aussen(q, (NX1, FV), (GX, FV), (GX, TV[1]))
        fuss(g, *P)
        for v_ in (8.07, 10.24):
            knauf(g, (18.14, ZA + q * v_), 6.27, 7.05, .17)
        if not lmlib.GROB:
            rohr(g, w, s(q * 4.98), .2, 4.0, .10)
        # Nebentreppenhaus
        w, s = laengs(q, NV, NX0, NX1)
        O = [kleetuer(g, w, s(13.02), 1.02, .02, 2.10, 2.78)] + paar(g, w, s(13.06), .66, .44, 4.82, 5.68, 6.06, tief=.28)
        g.panel(w, 0, w.L, UK, 6.95, O, 0, S, **A)
        v, t = quer(1, NX1, *sorted((q * OH, q * NV)))
        g.rect(v, 0, v.L, 3.6, 6.95, 0, S, **A)
        g.rect(v, *sorted((t(q * FV), t(q * NV))), UK, 3.7, 0, S, **A)
        traufe(g, None, 0, 0, 7.10, .24, teil=0, k=SAND, weg=aussen(q, (NX0, NV), (NX1, NV), (NX1, OH)))
        m = s(13.02)
        fuss(g, w.xz(0), w.xz(m - .70))
        fuss(g, w.xz(m + .70), w.xz(w.L))
        if not lmlib.GROB:
            g.rect(w, m - .22, m + .22, 3.02, 3.42, .014, S, **HELL)
        if not lmlib.GROB:
            treppe(g, w, m, 1.4, .02, 1, t=.35, d=0, h=.12)
            rohr(g, w, s(14.70), .2, 6.9, .10)


# ---------------------------------------------------------------- Dächer
def dachkoerper(fern=False):
    r = lambda x0, x1, v0, v1: [(x0, ZA + v1), (x1, ZA + v1), (x1, ZA + v0), (x0, ZA + v0)]
    N = lambda m, v, y: E_((9, ZA + v), (-9, ZA + v), m, y)    # Traufe im Norden bei v
    Sd = lambda m, v, y: E_((-9, ZA + v), (9, ZA + v), m, y)
    X = lambda o, m, x, y: E_((x, 9 * o), (x, -9 * o), m, y)   # Traufe im Osten (o = 1) oder Westen
    u = NB + .36
    K = [(r(XW + .03, QX + .01, -u, u), [N(NG, -u, YT), Sd(NG, u, YT)])]
    e = OH + .36
    K.append((r(QX, OW + .3, -e, e), [N(NO, -e, YF - NO * e), Sd(NO, e, YF - NO * e)]))
    e = QH + .36
    K.append((r(QX - e, QX + e, -QV + .5, QV - .5), [X(1, QG, QX + e, QF - QG * e), X(-1, QG, QX - e, QF - QG * e)]))
    e = CB + .36
    K.append((r(OX - .3, CX - .5, -e, e), [N(QG, -e, CF - QG * e), Sd(QG, e, CF - QG * e)]))
    for q in (-1, 1):
        V = lambda a, b: tuple(sorted((q * a, q * b)))
        au = lambda m, v, y: Sd(m, v, y) if q > 0 else N(m, -v, y)        # Traufe außen
        inn = lambda m, v, y: N(m, v, y) if q > 0 else Sd(m, -v, y)       # Traufe innen
        K.append((r(BX[0] + .04, BX[1] + .02, *V(HZ - .02, BV + .30)), [au(1.045, BV + .30, 6.98)]))
        K.append((r(NX0 - .02, NX1 + .26, *V(OH - .02, NV + .26)), [au(.72, NV + .26, 7.02), X(1, .62, NX1 + .26, 7.02)]))
        x1 = GX + .28
        K.append((r(NX1 - .02, x1, *V(TV[1] - .04, FV + .28)), [X(1, 2.13 / (x1 - 18.14), x1, 4.22), X(-1, 2.13 / (x1 - 18.14), 2 * 18.14 - x1, 4.22), au(2.13 / (FV + .28 - 10.24), FV + .28, 4.22), inn(2.13 / (8.07 - TV[1]), TV[1], 4.22)]))
        # Satteldach hinter dem Steingiebel des Turms
        K.append((r(TX - HX + .09, TX + HX - .09, *V(1.9, HZ - .30)), [X(1, TN, TX + HX, TG - .04 - TN * HX), X(-1, TN, TX - HX, TG - .04 - TN * HX)]))
        # Gaube
        x = TX + q * (HX - .06)
        c = .10
        K.append((r(*sorted((TX + q * 2.2, x)), c - 1.46, c + 1.46), [N(2.35, c - 1.45, 31.88), Sd(2.35, c + 1.45, 31.88), X(q, 3.4, x, 33.50)]))
    K.append((r(CX - .02, GX + .27, -TV[0] - .04, TV[0] + .04), [X(1, .55, GX + .27, 3.56)]))
    # Helm: Achteck mit Neigung 11 : 1, Eckspitzen mit gemeinsamer Außenfläche
    a, k, ks = 3.40, .0906, .1126
    y = lambda h: 30 + (3.31 - h) / k
    H = [E_(p, q, 1 / k, y(3.38)) for p, q in zip(acht(C, 3.38), acht(C, 3.38)[1:] + acht(C, 3.38)[:1])]
    Q = quadrat(*C, 3.38)
    K.append((Q, H + ([(0, 0, 62.6)])))
    c = 3.31 - k * 14.5
    for sx in (-1, 1):
        for sz in (-1, 1):
            G = [(TX + sx * a_, ZA + sz * b_) for a_, b_ in ((.2, .2), (.2, 3.38), (3.38, 3.38), (3.38, .2))]
            G = G if sx * sz > 0 else G[::-1]
            cx, cz = TX + sx * c, ZA + sz * c
            pl = lambda nx, nz, kk: (-nx / kk, -nz / kk, 44.5 + (nx * cx + nz * cz) / kk)      # y = 44,5 - (n (p - c)) / kk
            K.append((G, [pl(sx, 0, k), pl(0, sz, k), pl(-sx, 0, ks), pl(0, -sz, ks)]))
    return K


def dachluke(g, c, y, n, m=NG):
    """dreieckige Dachgaube mit dunklem Dreipass: Fußmitte c = (x, z) der Front in Höhe y auf der Dachfläche, n Gefällerichtung, m Neigung"""
    b, h = .58, .80
    e = (-n[1], n[0])
    P = lambda s, yy, t: (c[0] + e[0] * s - n[0] * t, yy, c[1] + e[1] * s - n[1] * t)
    F = [P(-b, y, 0), P(b, y, 0), P(0, y + h, .06)]
    fuge(g, T, F, (n[0], 0, n[1]), **TD)
    if not lmlib.GROB:
        gr, g.grp = g.grp, 'nah'
        M = P(0, y + .27, -.03)
        fuge(g, 'TuerDunkel', [tuple(a * .55 + o * .45 + (n[0], 0, n[1])[i] * .02 for i, (a, o) in enumerate(zip(f, M))) for f in F], (n[0], 0, n[1]), **NN)
        for a in (0, 1):
            g.tube(ZI, [tuple(f[i] + (n[0], 0, n[1])[i] * .02 for i in range(3)) for f in (F[a], F[2])], .045, 4, **NN)
        g.grp = gr
    z = P(0, y + h, h / m)
    for s in (0, 1):
        g.dach(T, [F[s], F[2], z], **TD)


def zwickel(g, a, b, n, y, m, u=.36):
    """Dachüberstand neben der Giebelmauer: Wandlinie a (Dachende) bis b (Giebelfront), n nach außen, y Dachhöhe über der Wandlinie"""
    P = lambda p, s: (p[0] + n[0] * s, y - m * s, p[1] + n[1] * s)
    g.dach(T, [P(a, -.06), P(b, -.06), P(b, u), P(a, u)], **TD)
    e = np.subtract(b, a) / math.dist(a, b)
    fuge(g, T, [P(b, -.02), P(b, u), (b[0], y - m * u - .1, b[1])], (e[0], 0, e[1]), **TD)


def daecher(g):
    K = [(T, G, E) for G, E in dachkoerper()]
    dachwerk(g, K, grat={}, schnitt=not lmlib.FLACH, **TK)
    for q in (-1, 1):
        for x, y, yf, m in ((-8.40, 15.48, YF, NG), (-2.92, 15.48, YF, NG), (17.95, 14.4, CF, QG), (13.2, 14.95, YF, NO)):
            dachluke(g, (x, ZA + q * ((yf - y) / m + .02)), y, (0, q), m)
        for o in (-1, 1):
            dachluke(g, (QX + o * ((QF - 14.75) / QG + .02), ZA + q * 8.4), 14.75, (o, 0), QG)
        zwickel(g, (CX - .55, ZA + q * CB), (CX - .02, ZA + q * CB), (0, q), CF - QG * CB, QG)
        zwickel(g, (OW + .25, ZA + q * OH), (OX - .02, ZA + q * OH), (0, q), YF - NO * OH, NO)
        for o in (-1, 1):
            zwickel(g, (QX + o * QH, ZA + q * (QV - .55)), (QX + o * QH, ZA + q * (QV - .02)), (o, 0), QF - QG * QH, QG)
        g.dach(ZI, [(QX - .14, YF + .02, ZA), (QX + .14, YF + .02, ZA), (QX + .14, QF, ZA + q * (YF - QF) / NG), (QX - .14, QF, ZA + q * (YF - QF) / NG)], **NN)
        for o, n in ((-1, NG), (1, NO)):                     # helle Blechkehlen zwischen Schiff- und Querhausdach
            k = [(QX + o * (QF - y) / QG, y + .035, ZA + q * (YF - y) / n) for y in (11.95, QF - .05)]
            g.dach(ZI, k + [(a + o * .19, b, c) for a, b, c in k[::-1]], **NN)
            g.dach(ZI, k + [(a, b, c + q * .19) for a, b, c in k[::-1]], **NN)
    if lmlib.GROB:
        return
    gr, g.grp = g.grp, 'nah'
    for a, b, y in (((XW + .5, ZA), (OW, ZA), YF), ((OX, ZA), (CX - .5, ZA), CF)):
        g.tube(ZI, [(a[0], y + .02, a[1]), (b[0], y + .02, b[1])], .07, 5, **NN)
    for q in (-1, 1):
        g.tube(ZI, [(QX, QF + .02, ZA + q * .5), (QX, QF + .02, ZA + q * (QV - .5))], .07, 5, **NN)
    g.grp = gr


def kollision(g):
    r = lambda x0, v0, x1, v1: [(x0, ZA + v0), (x0, ZA + v1), (x1, ZA + v1), (x1, ZA + v0)]
    g.kol(r(TX - HX, -HZ, TX + HX, HZ), UK, 34.0)
    g.kol(r(TX - 1.9, -1.9, TX + 1.9, 1.9), 34.0, 45.0)
    g.kol(r(-20.84, -3.95, TX - HX, 3.95), UK, 3.2)
    g.kol(r(-20.84, -1.8, TX - HX, 1.8), 3.2, 4.8)
    g.kol(r(-22.1, -2.5, -20.8, 2.5), UK, .29)
    g.kol(r(XW, -NB, OX, NB), UK, 13.0)
    g.kol(r(XW, -4.5, OX, 4.5), 13.0, 17.5)
    g.kol(r(QX - QH, -QV, QX + QH, QV), UK, 13.0)
    g.kol(r(QX - 3.2, -QV, QX + 3.2, QV), 13.0, 18.0)
    g.kol(r(OX, -CB, CX, CB), UK, 12.5)
    g.kol(r(OX, -FV, GX, FV), UK, 4.2)
    g.kol(r(GX, -1.95, GX + 1.2, .72), UK, .45)
    for q in (-1, 1):
        f = lambda x0, a, x1, b, y: g.kol(r(x0, *sorted((q * a, q * b))[:1], x1, *sorted((q * a, q * b))[1:]), UK, y)
        f(BX[0], HZ, BX[1], BV, 8.0)
        f(BX[1], HZ, XW, BV, 15.5)
        f(NX0, NB, NX1, NV, 7.4)
        for x in SP:
            f(x - .42, NB, x + .42, NB + 1.02, 8.2)
        for x in (QX - QH + .48, QX + QH - .48):
            f(x - .47, QV, x + .47, QV + 1.05, 6.0)


def steinfarbe(Q, N):
    """Wetterseite, Turmspitze und oberste Giebel dunkler, Süd- und Ostseite brauner; große Wolken"""
    x, y, z = Q[:, 0], Q[:, 1], Q[:, 2]
    turm_ = (abs(x - TX) < 5) & (abs(z - ZA) < 5)
    return .16 * np.clip(-N[:, 0], 0, 1) + .05 * np.clip(-N[:, 2], 0, 1) - .06 * np.clip(N[:, 2], 0, 1) + .08 * np.sin(x * .7 + y * .5) * np.sin(z * .6 - y * .45) + .10 * np.clip((y - 9) / 4, 0, 1) * np.clip((14 - y) / 3, 0, 1) + .06 * np.clip((y - 26) / 5, 0, 1) * turm_


def umbenennen(g):
    for k in list(g.ch):
        n = (k[0], NAMEN.get(k[1], k[1]))
        if n != k:
            g.ch.setdefault(n, []).extend(g.ch.pop(k))


TEILE = [turm, turmanbauten, schiff, querhaus, ostgiebel, chorarm, umgang, fluegel, daecher]


def bau():
    raster, lmlib.RASTER = lmlib.RASTER, max(lmlib.RASTER, 7.0)
    g = Geo()
    for f in TEILE:
        f(g)
    farbbild(g, S, steinfarbe)
    ohne_entartete(g)
    if not lmlib.GROB:
        kollision(g)
    umbenennen(g)
    lmlib.RASTER = raster
    return g


def umriss():
    """fernste Stufe: geschlossene Körper mit unter 1500 Dreiecken"""
    g = Geo()
    f = Fern(g)
    W, D, L_, R_ = dict(ash=0, age=.50), dict(ash=0, age=.88), dict(ash=0, age=.18), dict(ash=0, age=.36)
    spitz_ = lambda w, s, y0, y1, b, d=.06, mat=GL, k=FERN_GLAS: f.feld(w, [(s - b / 2, y0), (s + b / 2, y0), (s + b / 2, y1 - b * .7), (s, y1), (s - b / 2, y1 - b * .7)], d, mat, **k)
    rg = dict(mat=S, k=W, rk=D, t=.05)
    reihe = lambda w, m, n, t, b, y0, y1: [f.feld(w, [(c - b / 2, y0), (c + b / 2, y0), (c + b / 2, y1), (c - b / 2, y1)], .09, GL, **FERN_GLAS) for c in (m + (i - (n - 1) / 2) * t for i in range(n))]

    def rosen(w, m, H, y0, top, yr, R, n, t, b, ya, yo):
        spitz_(w, m, y0, top, 2 * H, .05, S, L_)
        f.scheibe(w, m, yr, R, GL, 10, .10)
        reihe(w, m, n, t, b, ya, yo)
    # Turm
    P = [(TX - HX, ZA + HZ), (TX + HX, ZA + HZ), (TX + HX, ZA - HZ), (TX - HX, ZA - HZ)]
    f.zug(P, UK, TY, S, True, **W)
    f.kranz(P, 23.9, .20, .45, S, True, **D)
    f.kranz(P, 10.4, .20, .6, S, True, **D)
    for i, w in enumerate(seiten(P)):
        m = w.L / 2
        ns = i in (0, 2)
        if ns:
            f.giebel(w, m, [(HX, TG - TN * HX), (0, TG)], TY - .1, dick=.5, **rg)
            f.scheibe(w, m, 22.11, 1.38, S, 10, .10, **L_)
            f.scheibe(w, m, 22.11, 1.15, 'Zifferblatt', 10, .16, ash=0, age=0)
            spitz_(w, m, 30.05, 31.7, 1.1, .05, 'GlasMilch')
            for e in (-1, 1):
                f.feld(w, [(m + e * HX - .33, 28.4), (m + e * HX + .33, 28.4), (m + e * HX + .33, 29.9), (m + e * HX - .33, 29.9)], .04, S, **D)
        else:
            F = [(m - 1.45, TY), (m + 1.45, TY), (m + 1.45, 31.9), (m + .77, 33.5), (m - .77, 33.5), (m - 1.45, 31.9)]
            f.feld(w, F, -.05, T, **R_)
            f.feld(w, [(m - .7, 30.6), (m + .7, 30.6), (m + .7, 32.3), (m, 33.0), (m - .7, 32.3)], .0, 'TuerDunkel', **FERN_GLAS)
        for q in (-1.075, 1.075):
            spitz_(w, m + q, 24.5, 27.9, 1.9, .05, S, L_)
            spitz_(w, m + q, 24.6, 27.6, 1.24, .10, 'LadenBraun', dict(ash=0, age=.8))
    fernprofil(g, KU, C, [(.40, 62.5), (.13, 66.4)], 4, **KH)
    fernprofil(g, 'Gold', C, [(0, 66.4), (.42, 66.88), (0, 67.35)], 5, ash=0, age=.1)
    f.stab(C, 67.1, 70.7, .06, EI, **NN)
    for w in (W_((TX - 1, ZA), (TX + 1, ZA)), W_((TX + 1, ZA), (TX - 1, ZA))):
        f.feld(w, [(.45, 70.6), (1.45, 70.6), (1.5, 71.6), (1.0, 71.0), (.4, 71.2)] if w.n[0][1] > 0 else [(.55, 70.6), (1.55, 70.6), (1.6, 71.2), (1.0, 71.0), (.5, 71.6)], 0, 'Gold', ash=0, age=.1)
    for x in (-1.996, 1.996):
        for z in (-1.996, 1.996):
            f.stab((TX + x, ZA + z), 44.0, 45.5, .10, KU, **KH)
    # Westfront
    w, _ = quer(-1, TX - HX, -HZ, HZ)
    m = HZ
    f.scheibe(w, m, 7.88, 1.30, S, 10, .05, **L_)
    f.scheibe(w, m, 7.88, .92, GL, 8, .09)
    reihe(w, m, 3, .92, .3, 10.7, 12.2)
    g.box(w, m - 3.95, m + 3.95, UK, 3.15, 0, .97, S, faces='flrt', **W)
    for s in (m - 3.31, m + 3.31):
        g.box(w, s - .54, s + .54, 3.1, 7.7, 0, .92, S, faces='flrt', **W)
        g.box(w, s - .43, s + .43, 7.7, 9.6, 0, .50, S, faces='flrt', **D)
    w, _ = quer(-1, -20.84, -2.7, 2.7)
    f.giebel(w, 2.7, [(2.7, 3.0), (0, 6.6)], UK, dick=.9, **rg)
    spitz_(w, 2.7, .3, 4.6, 3.9, .05, S, L_)
    f.feld(w, [(1.95, .4), (3.45, .4), (3.45, 2.1), (1.95, 2.1)], .10, 'TuerBraun', ash=0, age=.5)
    f.spitze(w.xz(2.7, -.15), 6.4, 7.8, .16)
    g.box(w, 1.9, 3.5, UK, .4, 0, 1.0, 'StufenSand', faces='flrt', ash=0, age=.4)
    # Anbauten, Türmchen, Schiff, Querhaus, Flügel
    for q in (-1, 1):
        P = aussen(q, (BX[0], HZ), (BX[0], BV), (XW, BV))
        f.zug(P, UK, 7.0, S, **W)
        v, t = quer(-1, BX[0], *sorted((q * HZ, q * BV)))
        a, b = t(q * BV), t(q * HZ)
        f.feld(v, [(a, 7.0), (b, 7.0), (b, 10.8)] if b > a else [(b, 7.0), (a, 7.0), (b, 10.8)], 0, S, **W)
        P = aussen(q, (BX[1], HZ), (BX[1], BV), (XW, BV))
        f.zug(P, 6.9, 11.8, S, **W)
        c = (TT[0], ZA + q * TT[1])
        f.zug(acht(c, TR_), 11.7, 15.2, S, True, **W)
        g.dach(S, [(x, 11.8, ZA + q * v_) for x, v_ in ((BX[1], HZ), (BX[1], BV), (XW, BV), (XW, HZ))], **D)
        f.helm(acht(c, TR_ + .34), 15.15, c, 19.0, 0, T, **R_)
        f.stab(c, 18.8, 20.0, .14, KU, **KH)
        w, s = laengs(q, BV, BX[0], XW)
        spitz_(w, s(-14.5), .02, 2.8, 1.0, .05, TH, dict(ash=0, age=.5))
        spitz_(w, s(-14.5), 7.7, 10.0, .34)
        reihe(w, s(-14.52), 2, .66, .44, 5.0, 6.0)
        # Schiff
        w, s = laengs(q, NB, XW, QX - QH)
        f.feld(w, [(0, UK), (w.L, UK), (w.L, 11.8), (0, 11.8)], 0, S, **W)
        f.kranz([w.xz(0), w.xz(w.L)], YT + .1, .36, .5, S, **D)
        f.kranz([w.xz(0), w.xz(w.L)], 3.05, .17, .4, S, **D)
        for x in JO:
            rosen(w, s(x), 2.35, 3.3, 10.92, 8.05, 1.55, 4, .82, .60, 4.05, 6.0)
            spitz_(w, s(x), .78, 2.16, .8)
        for x in SP:
            g.box(w, s(x) - .42, s(x) + .42, UK, 8.2, 0, 1.0, S, faces='flrt', **W)
            g.box(w, s(x) - .36, s(x) + .36, 8.2, 11.1, 0, .56, S, faces='flrt', **D)
        v, t = quer(-1, XW, *sorted((q * HZ, q * NB)))
        F = sorted((t(q * a), YF - NG * a + .35) for a in (HZ, NB))
        f.feld(v, [(0, UK), (v.L, UK), (v.L, F[1][1]), (0, F[0][1])], 0, S, **W)
        # Querhaus
        w, s = laengs(q, QV, QX - QH, QX + QH)
        f.giebel(w, QH, [(QH, QF - QG * QH + .28), (.68, QF + .28 - QG * .68), (.60, 23.0), (0, 23.42)], UK, dick=.55, **rg)
        rosen(w, QH, 3.5, 3.3, 13.4, 9.27, 2.62, 7, .815, .62, 4.05, 6.0)
        a = 3.05
        for x, y, b in ((QH - a - 1.75, 12.1, 1.75), (QH + a + 1.75, 12.1, 1.75), (QH, 13.9, a)):
            f.feld(w, [(x - b, y - .2), (x + b, y - .2), (x + b, y + .2), (x - b, y + .2)], .08, S, **D)
        reihe(w, s(5.52), 3, .74, .42, 16.0, 18.1)
        for x in (2.7, 8.7):
            spitz_(w, s(x), .78, 2.16, .8)
        for x in (QX - QH + .48, QX + QH - .48):
            for ya, yb, p in ((UK, 3.2, 1.42), (3.2, 6.1, 1.05), (6.1, 8.3, .76), (8.3, 10.9, .46)):
                g.box(w, s(x) - .47, s(x) + .47, ya, yb, 0, p, S, faces='flrt', **W)
        for o in (-1, 1):
            v, t = quer(o, QX + o * QH, *sorted((q * (NB if o < 0 else OH), q * QV)))
            f.feld(v, [(0, UK), (v.L, UK), (v.L, 12.2), (0, 12.2)], 0, S, **W)
        f.zug(aussen(q, (QX + QH, OH), (OX, OH)), 6.0, 11.9, S, **W)
        # Chorarm
        v, t = laengs(q, CB, OX, CX)
        f.feld(v, [(0, 3.4), (v.L, 3.4), (v.L, 11.4), (0, 11.4)], 0, S, **W)
        f.scheibe(v, t(17.7), 8.25, .94, S, 8, .05, **L_)
        f.scheibe(v, t(17.7), 8.25, .62, GL, 7, .09)
        # Flügel und Nebentreppenhaus
        P = aussen(q, (NX1, FV), (GX, FV), (GX, TV[1]))
        f.zug(P, UK, 4.2, S, **W)
        w, s = quer(1, GX, *sorted((q * TV[1], q * FV)))
        for v_ in (6.72, 9.70):
            spitz_(w, s(q * v_), 1.18, 3.57, 1.30)
        P = aussen(q, (NX0, NV), (NX1, NV), (NX1, OH))
        f.zug(P, UK, 7.0, S, **W)
        w, s = laengs(q, NV, NX0, NX1)
        spitz_(w, s(13.02), .02, 2.76, .95, .05, TH, dict(ash=0, age=.5))
        reihe(w, s(13.06), 2, .66, .44, 4.8, 5.9)
        for v_ in (8.07, 10.24):
            f.stab((18.14, ZA + q * v_), 6.2, 7.05, .12, KU, **KH)
        g.dach(S, [(x, y, ZA + q * v_) for x, y, v_ in ((CX, 5.5, TV[0] - .06), (GX + .2, 4.2, TV[0] - .06), (GX + .2, 4.2, TV[1] + .06), (CX, 5.5, TV[1] + .06))], **D)
    # Ostgiebel, Chorgiebel, Umgang
    w, s = quer(1, OX, -OH, OH)
    f.giebel(w, OH, [(OH, YF + .3 - NO * OH), (.8, YF + .3 - NO * .8), (.65, 25.0), (0, 25.6)], 3.6, dick=.85, **rg)
    w, s = quer(1, CX, -CB, CB)
    f.giebel(w, CB, [(CB, CF + .28 - QG * CB), (0, CF + .28)], 3.4, dick=.55, **rg)
    rosen(w, CB, 3.4, 4.55, 12.88, 8.95, 1.96, 5, .88, .68, 4.8, 6.3)
    reihe(w, CB, 2, .56, .36, 14.5, 16.1)
    a = 2.95
    for x, y, b in ((CB - a - 1.22, 11.5, 1.22), (CB + a + 1.22, 11.5, 1.22), (CB, 13.1, a)):
        f.feld(w, [(x - b, y - .2), (x + b, y - .2), (x + b, y + .2), (x - b, y + .2)], .08, S, **D)
    steinkreuz(g, w, CB, 19.6, 22.6, .92, d=-.24)
    w, s = quer(1, GX, -4.9, 4.9)
    f.feld(w, [(0, UK), (w.L, UK), (w.L, 3.55), (0, 3.55)], 0, S, **W)
    spitz_(w, 4.9, .7, 2.98, .96, .05, 'TuerBraun', dict(ash=0, age=.5))
    g.box(w, 4.2, 6.3, UK, .5, 0, 1.1, 'StufenSand', faces='flrt', ash=0, age=.4)
    dachwerk(g, [(T, G, E) for G, E in dachkoerper()], grat={}, schnitt=False, **R_)
    farbbild(g, S, steinfarbe)
    ohne_entartete(g)
    umbenennen(g)
    f.ende()
    return g
