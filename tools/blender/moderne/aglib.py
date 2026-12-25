"""Altmarkt-Galerie (Südteil 2002, Nordteil 2011): Maße und gemeinsame Bauglieder für alle Teile.

Grundriss aus dem Stadtmodell, Höhen aus den Laserdaten des Landes (Raster 1 m, Stand 2024), Fassaden aus entzerrten Fotos:
Die Südwand von Block C und die Ostwand von Block B wurden auf ihre Ebene zurückgerechnet, der Rest folgt derselben Ordnung.
Steinplatten 1,25 x 0,625 m im halben Verband, 32 Schichten vom Pflaster (0,65) bis zur Oberkante (20,65).

Alle Teile rechnen in Spielkoordinaten, an_ort() schiebt ein fertiges Teil in seine eigene Mitte. y = Spielhöhe.
Front beschreibt eine Wand von außen gesehen von links (s = 0) nach rechts. Ihre Glieder tragen Öffnungen ein, fertig() schneidet
sie zuletzt aus der Steinwand.
"""
import math
import random
import numpy as np
import lmlib
import pflanzen
import modlib
from modlib import *
from synlib import Lage, leibung
from vwlib import himmel, balken, stange, lampen_ort
from vwlib import an_ort as _an_ort
from akademielib import schrift, ABC

# Werkstoffe mit Quader- oder Ziegelmuster aus landmark_stone: Dort schaltet COLOR.g die Fugen
MIT_FUGEN = {'GSandstein', 'GZiegel', 'ASandstein', 'AGiebelfeld', 'AGranit', 'AZiegel', 'WSandstein', 'WPlatten', 'AZiegelAlt', 'OSandstein', 'OSandsteinGrau', 'OQuader', 'OZiegel', 'OZiegelDunkel'}


def an_ort(g, mitte):
    for (_, mat), L in g.ch.items():
        if mat in MIT_FUGEN:
            for t in L:
                t[3][:, 1] = 1.0
    return _an_ort(g, mitte)


# Buchstaben, die im Alphabet der Altstadt fehlen
def _punkte(c):
    b, z = ABC[c]
    m = b / 2
    return (b, z + [[(m - .16, 1.17), (m - .10, 1.17)], [(m + .10, 1.17), (m + .16, 1.17)]])


ABC.setdefault('m', (.80, [[(0, 0), (0, .66)], [(0, .46), (.10, .62), (.22, .66), (.34, .60), (.40, .44), (.40, 0)], [(.40, .46), (.50, .62), (.62, .66), (.74, .60), (.80, .44), (.80, 0)]]))
ABC.setdefault('k', (.46, [[(0, 0), (0, 1.02)], [(.42, .66), (0, .28)], [(.14, .40), (.46, 0)]]))
for _c, _d in (('Ä', 'A'), ('Ö', 'O'), ('Ü', 'U')):
    ABC.setdefault(_c, _punkte(_d))

BODEN, TOP = .65, 20.65
SCHICHT = .625
LOGGIA_U, LOGGIA_O = 15.66, 20.05
LADEN_O = 8.72                     # Oberkante der Schaufensteröffnungen
TIEF = .46                         # Glas hinter der Steinflucht
GRUEN = 16.0                       # begrünte Höfe
STREIFEN_O = 18.60
WORTE = ['MODE', 'BÜCHER', 'SCHUHE', 'SPORT', 'TECHNIK', 'OPTIK', 'SCHMUCK', 'KAFFEE', 'WÄSCHE', 'SPIELE', 'PARFÜM', 'TASCHEN']


def info(datei, mitte, **k):
    return dict(file=datei, x=float(mitte[0]), y=0.0, z=float(mitte[1]), yaw=0.0, mitte=mitte, **k)


# ---------------------------------------------------------------- Hilfen
def schnitt(g, w, s0, s1, y0, y1, ops, d=0.0, mat='GStein', **k):
    """Wandfläche mit beliebig verteilten rechteckigen Öffnungen (s0, s1, y0, y1)"""
    k = {**dict(age=.3, ash=0), **k}
    ops = [(max(a, s0), min(b, s1), max(u, y0), min(v, y1)) for a, b, u, v in ops]
    ops = [o for o in ops if o[1] - o[0] > 1e-3 and o[3] - o[2] > 1e-3]
    Y = sorted({y0, y1} | {o[2] for o in ops} | {o[3] for o in ops})
    baender = []
    for u, v in zip(Y[:-1], Y[1:]):
        if v - u < 1e-4:
            continue
        x, frei = s0, []
        for a, b in sorted((o[0], o[1]) for o in ops if o[2] < v - 1e-5 and o[3] > u + 1e-5):
            if a > x + 1e-4:
                frei.append((x, a))
            x = max(x, b)
        if x < s1 - 1e-4:
            frei.append((x, s1))
        if baender and baender[-1][2] == frei:
            baender[-1][1] = v
        else:
            baender.append([u, v, frei])
    for u, v, frei in baender:
        for a, b in frei:
            g.rect(w, a, b, u, v, d, mat, **k)


def kasten(g, w, s0, s1, y0, y1, d0, d1, mat, faces='flrtb', **k):
    g.box(w, s0, s1, y0, y1, d0, d1, mat, faces=faces, **{**N0, **k})


def raumkasten(g, w, s0, s1, y0, y1, d0, d1, wand='GIWand', boden='GIBoden', decke='GIDecke', licht=True, offen=(False, False)):
    """Raum hinter Glas: Rückwand bei d1 (negativ), Seiten, Boden, Decke, Blick nach innen. offen: Seiten ohne Wand, wenn dort das Glas der anderen Front steht"""
    g.rect(w, s0, s1, y0, y1, d1, wand, **N0)
    for s, f, o in ((s0, 'r', offen[0]), (s1, 'l', offen[1])):
        a, b = (s - 1, s) if f == 'r' else (s, s + 1)
        if not o:
            wangen(g, w, a, b, y0, y1, d1, d0, wand, f, **N0)
    wangen(g, w, s0, s1, y0 - 1, y0, d1, d0, boden, 't', **N0)
    wangen(g, w, s0, s1, y1, y1 + 1, d1, d0, decke, 'b', **N0)
    if licht and not lmlib.GROB:
        n = max(1, int(round((s1 - s0) / 1.6)))
        for i in range(n):
            s = s0 + (s1 - s0) * (i + .5) / n
            for q in (.28, .68):
                d = d0 + (d1 - d0) * q
                wangen(g, w, s - .10, s + .10, y1 - .012, y1 + 1, d - .10, d + .10, 'GILicht', 'b', **N0)


def puppe(g, w, s, d, y, mat='GPuppe', kleid='GKleid', h=1.80):
    """Schaufensterpuppe aus Drehkörpern: Beine, Rock oder Mantel, Schultern, Kopf"""
    x, z = w.xz(s, d)
    f = h / 1.8
    q = random.Random(int(s * 97) + int(y * 31))
    lang = q.random() < .5
    g.lathe(mat, (x, z), [(r * f, y + v * f) for r, v in ((.20, 0), (.20, .02), (.03, .03), (.03, .10))], 10, **N0)
    for u in (-.07, .07):
        x1, z1 = w.xz(s + u * f, d)
        g.tube(mat, [(x1, y + .03 * f, z1), (x1, y + .85 * f, z1)], .05 * f, 6, **N0)
    P = ((.23, .45), (.19, .90), (.135, 1.08), (.19, 1.32), (.20, 1.42), (.07, 1.50)) if lang else ((.17, .80), (.165, .95), (.14, 1.08), (.19, 1.32), (.20, 1.42), (.07, 1.50))
    g.lathe(kleid, (x, z), [(r * f, y + v * f) for r, v in P], 10, **N0)
    g.lathe(mat, (x, z), [(r * f, y + v * f) for r, v in ((.05, 1.49), (.055, 1.56), (.095, 1.64), (.10, 1.71), (.07, 1.79), (0, 1.81))], 10, **N0)


def regalwand(g, w, s0, s1, y, d, art, z):
    """Wandregale mit Ware vor der Rückwand bei d (negativ); art: buch oder waren"""
    vor, g.grp = g.grp, 'nah'
    n = max(1, int((s1 - s0) / 1.1))
    for i in range(n):
        a = s0 + (s1 - s0) * i / n
        e = a + (s1 - s0) / n - .06
        kasten(g, w, a, e, y, y + 2.4, d + .02, d + .40, 'GIRegal', 'lrt')
        for k in range(5):
            h0 = y + .22 + .45 * k
            kasten(g, w, a, e, h0 - .03, h0, d + .02, d + .42, 'GIRegal', 'ft')
            x = a + .04
            while x < e - .1:
                v = z.uniform(.05, .10) if art == 'buch' else z.uniform(.14, .32)
                h = z.uniform(.24, .34) if art == 'buch' else z.uniform(.10, .30)
                if z.random() < .88:
                    kasten(g, w, x, min(e, x + v - .008), h0, h0 + h, d + .08, d + .36, z.choice(['GKleid', 'GKleidR', 'GKleidB', 'GKleidH', 'GISockel']), 'ft')
                x += v
    g.grp = vor


def warentische(g, w, s0, s1, y, d, z):
    """halbhohe Tische mit gestapelter Ware in der Mitte des Raums"""
    vor, g.grp = g.grp, 'nah'
    x = s0 + z.uniform(.4, .9)
    while x + 1.3 < s1 - .3:
        kasten(g, w, x, x + 1.3, y + .80, y + .85, d - .35, d + .35, 'GIRegal', 'flrtb')
        for q in (x + .05, x + 1.21):
            kasten(g, w, q, q + .04, y, y + .80, d - .30, d + .30, 'GIRegal', 'flr')
        for i in range(4):
            c = x + .19 + .31 * i
            kasten(g, w, c - .12, c + .12, y + .85, y + .85 + z.uniform(.06, .26), d - .05, d + .25, z.choice(['GKleid', 'GKleidR', 'GKleidB', 'GKleidH', 'GISockel']), 'flrt')
        x += 1.3 + z.uniform(.9, 1.8)
    g.grp = vor


def rohr(g, w, s0, s1, y, d, r=.024, mat='GChrom', segs=6):
    a, b = w.xz(s0, d), w.xz(s1, d)
    g.tube(mat, [(a[0], y, a[1]), (b[0], y, b[1])], r, segs, **N0)


def schienen(g, w, s0, s1, y, d=.14, mat='GChrom'):
    """Trägerschienen der Leuchtschriften: drei Rohre auf Konsolen"""
    if lmlib.FLACH:
        return
    if lmlib.GROB:
        g.rect(w, s0, s1, y - .28, y + .28, d, 'GSchiene', **N0)
        return
    for q in (-.26, 0, .26):
        rohr(g, w, s0, s1, y + q, d, .020, mat, 5)
    for s in ((s0 + (s1 - s0) * .14), (s1 - (s1 - s0) * .14)):
        kasten(g, w, s - .02, s + .02, y - .30, y + .30, 0, d + .025, mat)


def schild(g, w, s0, s1, y, text, mat='GSchriftWeiss', h=.52, d=.14):
    """Schienen mit einem neutralen Schriftzug, keine Marken"""
    schienen(g, w, s0, s1, y, d)
    if text and not lmlib.GROB:
        b = sum(ABC[c][0] + .24 for c in text) - .24
        h = min(h, (s1 - s0) * .8 / b)
        for q, m in ((.03, 'GSchriftRand'), (.055, mat)):
            schrift(g, w, (s0 + s1) / 2, y - h * .42, h, text, d + q, m, dick=.20 if m == mat else .25)


def galerie_schrift(g, w, s, y, h, d, mat='GSchriftRot', zeilen=('Altmarkt', 'Galerie')):
    """roter Schriftzug über den Eingängen, y = Grundlinie der unteren Zeile"""
    if lmlib.FLACH:
        return
    for i, t in enumerate(reversed(zeilen)):
        yy = y + i * h * 1.42
        if lmlib.GROB:
            b = h * .62 * len(t)
            g.rect(w, s - b / 2, s + b / 2, yy, yy + h * .8, d, mat, **N0)
            continue
        for q, m, k in ((0, 'GSchriftRand', .19), (.09, mat, .15)):
            schrift(g, w, s, yy, h, t, d + q, m, dick=k, spat=.20)


def strahlerarm(g, w, s, y, lang=1.9):
    """Rohrarm mit drei kleinen Strahlern vor der Steinwand"""
    if lmlib.GROB:
        return
    a, b = w.xz(s, 0), w.xz(s, lang)
    g.tube('GMetall', [(a[0], y, a[1]), (b[0], y, b[1])], .045, 8, **N0)
    kasten(g, w, s - .11, s + .11, y - .16, y + .16, 0, .05, 'GMetall')
    for q in (.42, .98, 1.54):
        x, z = w.xz(s, q)
        g.lathe('GMetall', (x, z), [(.0, y - .30), (.085, y - .30), (.085, y - .07), (.0, y - .05)], 10, **N0)
        g.lathe('GStrahler', (x, z), [(.075, y - .302), (.0, y - .302)], 10, **N0)


# ---------------------------------------------------------------- Front
class Front:
    def __init__(self, g, a, b, boden=BODEN, top=TOP, fuss=None, mat='GStein', sockel='GSockel', kappe=True, zimmer=0):
        self.g, self.w, self.boden, self.top = g, Wand([a, b]), boden, top
        self.fuss = boden - 1.3 if fuss is None else fuss
        self.mat, self.sockel, self.kappe = mat, sockel, kappe
        self.ops, self.L, self.lampen, self.zimmer = [], self.w.L, [], zimmer
        self.ri = himmel(self.w)

    def lampe(self, s, y, d, watt):
        x, z = self.w.xz(s, d)
        self.lampen.append(((x, y, z), watt))

    def fertig(self, s0=0.0, s1=None, u=None, **k):
        g, w = self.g, self.w
        s1 = self.L if s1 is None else s1
        sy = self.boden + .52
        u = self.fuss if u is None else u
        if u < sy:
            schnitt(g, w, s0, s1, u, sy, self.ops, 0, self.sockel, **{'age': .5, **k})
        schnitt(g, w, s0, s1, max(u, sy), self.top, self.ops, 0, self.mat, **k)
        if self.kappe:
            t = self.top
            g.sweep('GKappe', [(s0, 0), (s1, 0)], [(0, t - .05), (.035, t - .05), (.035, t + .03), (-.55, t + .06), (-.55, t - .04)], w=w, smooth=False, **N0)
        return self

    def rahmen(self, s0, s1, y0, y1, tief=TIEF, faces='lrt', mat='GMetall'):
        """Öffnung eintragen und mit Blech auskleiden"""
        self.ops.append((s0, s1, y0, y1))
        leibung(self.g, self.w, s0, s1, y0, y1, -tief, 0, mat, faces, **N0)
        if 'b' not in faces and not lmlib.GROB:                                      # Schwelle bis unter die Scheibe, sonst klafft vor dem Laden ein Spalt im Boden
            wangen(self.g, self.w, s0, s1, y0 - 1, y0, -tief - .1, 0, 'GGranit' if y0 < self.boden + .1 else mat, 't', **N0)

    def scheibe(self, s0, s1, y0, y1, d=-TIEF, raum=None):
        if raum is None and not lmlib.GROB:
            self.g.scheibe_klar(self.w, s0, s1, y0, y1, d, self.ri)
        else:
            self.g.scheibe_raum(self.w, s0, s1, y0, y1, d, raum or 0)

    def leiste(self, s0, s1, y0, y1, d=-TIEF, vor=.05, mat='GProfil', faces='flrtb'):
        kasten(self.g, self.w, s0, s1, y0, y1, d - .06, d + vor, mat, faces)

    # ------------------------------------------------ Glasstreifen mit Treppenhaus
    def streifen(self, s0, s1, schmal='l', oben=STREIFEN_O, treppe=True, segel=True, tuer=False):
        """raumhohe Verglasung neben der Hausecke: schmales und breites Feld, Riegelpaare je Halbgeschoss, dahinter die Treppe"""
        g, w, u = self.g, self.w, self.boden
        self.rahmen(s0, s1, u, oben)
        d = -TIEF
        m = s0 + .78 if schmal == 'l' else s1 - .78
        if lmlib.GROB:
            g.rect(w, s0, s1, u, oben, d, 'GGlasF', uvo=(-s0, -u), age=0, ash=self.ri / 4 + .05)
            if not lmlib.FLACH:
                g.rect(w, m - .05, m + .05, u, oben, d + .03, 'GProfil', **N0)
                for y in np.arange(u + 2.3, oben, 2.45):
                    g.rect(w, s0, s1, y, y + .30, d + .02, 'GProfil', **N0)
            if segel:
                self.segel(s0 - .35, s1 + .35)
            return
        self.leiste(m - .035, m + .035, u, oben, faces='flr')
        for s in (s0 + .03, s1 - .03):
            self.leiste(s - .03, s + .03, u, oben, faces='flr')
        Y = [u + .28] + [u + 2.30 + 2.45 * i for i in range(7)]
        Y = [y for y in Y if y < oben - .5] + [oben]
        self.leiste(s0, s1, u, u + .06, faces='ft')
        self.leiste(s0, s1, u + .24, u + .30, faces='ftb')
        self.scheibe(s0 + .06, s1 - .06, u + .06, u + .24)
        a0, a1, b0, b1 = (s0 + .06, m - .035, m + .035, s1 - .06) if schmal == 'l' else (m + .035, s1 - .06, s0 + .06, m - .035)
        for i, (p, q) in enumerate(zip(Y[:-1], Y[1:])):
            p0 = p + (.03 if i == 0 else .30)
            if i:
                self.leiste(s0, s1, p - .03, p + .03, faces='ftb')
                self.leiste(s0, s1, p + .27, p + .33, faces='ftb')
                self.scheibe(s0 + .06, s1 - .06, p + .03, p + .27)
            h = (p0 + q) / 2 + .1
            self.scheibe(b0, b1, p0 + .03, q - .03)
            if q - p0 > 1.6 and i:
                self.leiste(a0, a1, h - .03, h + .03, faces='ftb')
                self.scheibe(a0, a1, p0 + .03, h - .03)
                self.scheibe(a0, a1, h + .03, q - .03)
            else:
                self.scheibe(a0, a1, p0 + .03, q - .03)
        if treppe:
            self.treppenhaus(s0 - .55, s1 + .55, u, oben + .4)
        if segel:
            self.segel(s0 - .35, s1 + .35)

    def treppenhaus(self, s0, s1, u, o):
        g, w = self.g, self.w
        t0, t1 = -TIEF - .10, -TIEF - 3.1
        raumkasten(g, w, s0, s1, u, o, t0, t1, 'GIWand', 'GIBoden', 'GIDecke', licht=False)
        a, b, h = s0 + 1.0, s1 - 1.0, 2.45
        n = int((o - u - 1.2) / h)
        for i in range(n):
            y = u + h * i
            vorn = i % 2 == 0
            d = (t0 - .75) if vorn else (t1 + .75)
            p, q = (a, b) if vorn else (b, a)
            P, Q = w.xz(p, d), w.xz(q, d)
            balken(g, (P[0], y + .10, P[1]), (Q[0], y + h + .10, Q[1]), 1.20, .24, 'GITreppe', True, True)
            for e in (-.58, .58):                              # Glasbrüstung und Handlauf
                P, Q = w.xz(p, d + e), w.xz(q, d + e)
                g.tube('GChrom', [(P[0], y + 1.05, P[1]), (Q[0], y + h + 1.05, Q[1])], .022, 5, **N0)
                g.tube('GChrom', [(P[0], y + .28, P[1]), (Q[0], y + h + .28, Q[1])], .014, 4, **N0)
                for k in range(6):
                    f = (k + .5) / 6
                    x, z = P[0] + (Q[0] - P[0]) * f, P[1] + (Q[1] - P[1]) * f
                    g.tube('GChrom', [(x, y + h * f + .12, z), (x, y + h * f + 1.05, z)], .012, 4, **N0)
            c0, c1 = (b, s1) if vorn else (s0, a)              # Podest am oberen Ende
            wangen(g, w, c0, c1, y + h - .14, y + h + .10, t1, t0, 'GITreppe', 'tb', **N0)
            g.rect(w, c0, c1, y + h - .14, y + h + .10, t0, 'GITreppe', **N0)
            if i % 2:
                s = (s0 + s1) / 2
                wangen(g, w, s - .5, s + .5, y + h - .30, y + h + 5, t1 + .02, t1 + .10, 'GILicht', 'b', **N0)
                self.lampe(s, y + 1.9, (t0 + t1) / 2, 95.0)

    # ------------------------------------------------ gebogene Blechsegel
    def segel(self, s0, s1, vor=2.05, lichter=3, P=None):
        """Vordach aus gebogenem Blech: hinten 17,95, die Vorderkante steigt auf 19,0"""
        g, w = self.g, self.w
        P = P or [(-2.25, 17.93), (-1.5, 17.96), (-.75, 18.08), (0, 18.27), (.7, 18.50), (1.4, 18.76), (vor, 19.02)]
        yl = float(np.interp(.35, [q[0] for q in P], [q[1] for q in P]))
        if lmlib.GROB:
            P = P[::2] + ([] if len(P) % 2 else [P[-1]])
        if lmlib.FLACH:
            P = P[:1] + P[-2:]
        D, Y = np.array(P).T
        m = 1 if lmlib.GROB else max(1, int(math.ceil((s1 - s0) / 2.0)))
        Ss = np.linspace(s0, s1, m + 1)
        S, Dd = np.meshgrid(Ss, D, indexing='ij')
        Yy = np.broadcast_to(Y, S.shape)
        dy = np.gradient(Y, D)
        N = np.zeros(S.shape + (3,))
        N[..., 1], N[..., 2] = -1, np.broadcast_to(dy, S.shape)
        N /= np.linalg.norm(N, axis=-1, keepdims=True)
        lauf = np.concatenate([[0], np.cumsum(np.hypot(np.diff(D), np.diff(Y)))])
        uv = np.stack([S, np.broadcast_to(lauf, S.shape)], -1)
        V, Nw = w.map(S, Yy, Dd, N)
        g.grid('GSegel', V, Nw, uv, **N0)
        V, Nw = w.map(S, Yy + .13, Dd, -N)
        g.grid('GSegelOben', V, Nw, uv, **N0)
        # Stirn vorn und seitlich
        v = w.map(np.array([[s0, s0], [s1, s1]]), np.array([[Y[-1], Y[-1] + .13]] * 2), np.full((2, 2), D[-1]), np.tile([0, 0, 1.0], (2, 2, 1)))
        g.grid('GSegel', v[0], v[1], np.zeros((2, 2, 2)), **N0)
        for s, f in ((s0, -1.0), (s1, 1.0)):
            T = np.stack([np.full((2, len(D)), s), np.stack([Y, Y + .13]), np.stack([D, D])], -1)
            V, Nw = w.map(T[..., 0], T[..., 1], T[..., 2], np.tile([f, 0, 0], (2, len(D), 1)))
            g.grid('GSegel', V, Nw, np.zeros((2, len(D), 2)), **N0)
        if lmlib.GROB:
            return
        for i in range(lichter):                               # bündige Leuchten
            s = s0 + (s1 - s0) * (i + .5) / lichter
            kasten(g, w, s - .14, s + .14, yl - .045, yl + .05, .26, .44, 'GStrahler', 'flrb')

    # ------------------------------------------------ Loggia
    def loggia(self, s0, s1, n, segel=True, tief=2.6):
        g, w = self.g, self.w
        u, o = LOGGIA_U, LOGGIA_O
        self.ops.append((s0, s1, u, self.top + 1))
        g.rect(w, s0, s1, u, u + .28, .012, 'GMetall', **N0)                         # Randträger
        wangen(g, w, s0, s1, u, u + .28, -tief, .012, 'GDeck', 't', **N0)
        g.rect(w, s0, s1, o, self.top - .05, 0, 'GMetall', dy=9, **N0)               # Blende über den Segeln
        wangen(g, w, s0, s1, o, o + 1, -tief, 0, 'GSoffit', 'b', **N0)
        for s, f in ((s0, 'r'), (s1, 'l')):
            a, b = (s - 1, s) if f == 'r' else (s, s + 1)
            wangen(g, w, a, b, u, self.top, -tief, 0, 'GMetall', f, **N0)
        yb = u + .28
        if lmlib.GROB:
            g.rect(w, s0, s1, yb, o, -tief, 'GLamelleF', **N0)
        else:
            m = max(1, int(round((s1 - s0) / 1.32)))
            S = np.linspace(s0, s1, m + 1)
            for i, (a, b) in enumerate(zip(S[:-1], S[1:])):
                offen = (i * 7 + int(s1)) % 5 == 2
                if offen:
                    g.scheibe_raum(w, a + .03, b - .03, yb + .10, 18.4, -tief, 0)
                else:                                                                 # Jalousien hinter dem Glas
                    g.rect(w, a + .03, b - .03, yb + .10, 18.4, -tief, 'GLamelle', **N0)
            for s in S:
                kasten(g, w, s - .035, s + .035, yb, o, -tief - .02, -tief + .06, 'GProfil', 'flr')
            kasten(g, w, s0, s1, yb, yb + .10, -tief - .02, -tief + .06, 'GProfil', 'ft')
            g.rect(w, s0, s1, 18.4, o, -tief + .01, 'GMetall', **N0)
        br = (s1 - s0) / n
        for i in range(n):
            if segel:
                self.segel(s0 + br * i + .16, s0 + br * (i + 1) - .16, lichter=max(2, int(br / 2.4)))
            if i and not lmlib.FLACH:                                                  # Stützen hinter der Flucht
                x, z = w.xz(s0 + br * i, -.42)
                g.lathe('GMetall', (x, z), [(.17, y) for y in (yb, 17.0, o)], 8 if lmlib.GROB else 18, **N0)
        # Geländer: Pfosten, drei Stäbe, Handlauf
        if lmlib.FLACH:
            return
        if lmlib.GROB:
            g.rect(w, s0, s1, 16.92, 17.0, -.10, 'GChrom', **N0)
            return
        k = max(1, int(round((s1 - s0) / 1.47)))
        for i in range(k + 1):
            s = min(max(s0 + (s1 - s0) * i / k, s0 + .04), s1 - .04)
            kasten(g, w, s - .025, s + .025, yb, 16.95, -.15, -.09, 'GChrom')
        rohr(g, w, s0, s1, 17.0, -.12, .028)
        vor, g.grp = g.grp, 'nah'
        for y in (16.22, 16.42, 16.62, 16.80):
            rohr(g, w, s0, s1, y, -.12, .011, segs=4)
        g.grp = vor

    # ------------------------------------------------ Läden
    def laden(self, s0, s1, oben=LADEN_O, tuer=None, kaesten=0, text=None, farbe='GSchriftWeiss', unten=None, saat=0, puppen=True, plakat=True):
        """Schaufenster über zwei Geschosse: unten klares Glas, blaugraue Brüstung mit Schienen und Schrift, oben wieder Glas.
        tuer: Lage der Türmitte; kaesten: Zahl der gläsernen Schaukästen vor dem Obergeschoss"""
        g, w, b0 = self.g, self.w, self.boden if unten is None else unten
        r = random.Random(int(s0 * 13) + saat)
        self.rahmen(s0, s1, b0, oben)
        d, y1, y2 = -TIEF, 4.17, 5.83
        if lmlib.GROB:
            g.scheibe_raum(w, s0 + .05, s1 - .05, b0 + .1, y1, d, 4)
            g.rect(w, s0, s1, y1, y2, d + .01, 'GBruest', **N0)
            g.scheibe_raum(w, s0 + .05, s1 - .05, y2, oben - .05, d, 4)
            if kaesten and not lmlib.FLACH:
                g.rect(w, s0, s1, 5.62, LADEN_O - .02, 1.16, 'GGlasF', uvo=(-s0, -5.6), age=0, ash=self.ri / 4 + .05)
            if text:
                schienen(g, w, s0, s1, 5.05, .10)
            return
        n = max(1, int(round((s1 - s0) / 3.3)))
        teil = [s0 + (s1 - s0) * i / n for i in range(n + 1)]
        # Doppelpfosten in den Achsen
        for i, s in enumerate(teil):
            if 0 < i < n:
                for q in (-.21, .21):
                    self.leiste(s + q - .03, s + q + .03, b0, oben, faces='flr')
            else:
                a = s0 + .03 if i == 0 else s1 - .03
                self.leiste(a - .03, a + .03, b0, oben, faces='flr')
        F = []
        for i, (a, b) in enumerate(zip(teil[:-1], teil[1:])):
            F.append((a + (.06 if i == 0 else .24), b - (.06 if i == n - 1 else .24)))
            if i:
                F.append((a - .18, a + .18))
        self.leiste(s0, s1, b0, b0 + .22, faces='ft', mat='GMetall')
        for y in (y1, y2):
            self.leiste(s0, s1, y - .035, y + .035, faces='ftb')
        self.leiste(s0, s1, oben - .06, oben, faces='fb')
        for a, b in F:
            g.rect(w, a, b, y1 + .035, y2 - .035, d, 'GBruest', **N0)
            self.scheibe(a, b, y2 + .035, oben - .06)
            if tuer is not None and a <= tuer <= b and b - a > 1.4:
                self.tuer(tuer, b0, a, b, y1 - .035)
            else:
                self.scheibe(a, b, b0 + .22, y1 - .035)
        # Räume dahinter: Laden im Erdgeschoss, Verkaufsraum darüber
        wand = r.choice(['GIWand', 'GIWandB', 'GIWandR', 'GIWand', 'GIWandG'])
        raumkasten(g, w, s0, s1, b0 + .02, y1 + .02, d - .08, d - 4.6, wand, 'GIBoden')
        raumkasten(g, w, s0, s1, y2 - .05, oben + .02, d - .08, d - 4.0, 'GIWand', 'GIBoden')
        m = max(1, int((s1 - s0) / 3.4))
        for i in range(m):
            s = s0 + (s1 - s0) * (i + .5) / m
            self.lampe(s, y1 - .55, d - 1.7, 190.0)
            if i % 2 == 0:
                self.lampe(s, oben - .6, d - 1.6, 110.0)
        ware = random.Random(int(s0 * 31) + saat)                                    # eigener Zufall, die Einteilung oben bleibt
        art_ = 'buch' if text == 'BÜCHER' else 'waren'
        regalwand(g, w, s0 + .15, s1 - .15, b0 + .02, d - 4.58, art_, ware)
        regalwand(g, w, s0 + .15, s1 - .15, y2 - .05, d - 3.98, art_, ware)
        warentische(g, w, s0, s1, b0 + .02, d - 2.7, ware)
        warentische(g, w, s0, s1, y2 - .05, d - 1.9, ware)
        felder_ = []                                                                 # Auslagen, neben der Tür auf den verbleibenden Breiten
        for a, b in F:
            if tuer is not None and a <= tuer <= b:
                felder_ += [(a, tuer - 1.05), (tuer + 1.05, b)]
            else:
                felder_.append((a, b))
        for a, b in felder_:
            if b - a < 1.0:
                continue
            kasten(g, w, a + .15, b - .15, b0 + .02, b0 + .34, d - 1.25, d - .30, 'GISockel', 'flrt')
            art = r.random()
            if puppen and art < .62:
                k = max(1, int((b - a) / 1.1))
                for i in range(k):
                    puppe(g, w, a + (b - a) * (i + .5) / k + r.uniform(-.15, .15), d - .75 - r.uniform(0, .2), b0 + .34, kleid=r.choice(['GKleid', 'GKleidR', 'GKleidH', 'GKleidB']))
            else:
                for i in range(3):
                    c = a + .3 + (b - a - .6) * (i + .5) / 3
                    h = r.uniform(.35, .9)
                    kasten(g, w, c - .22, c + .22, b0 + .34, b0 + .34 + h, d - .95, d - .55, r.choice(['GISockel', 'GIRegal', 'GKleidH']), 'flrt')
                    kasten(g, w, c - .12, c + .12, b0 + .34 + h, b0 + .62 + h, d - .85, d - .65, r.choice(['GKleid', 'GKleidR', 'GKleidB']), 'flrt')
            if plakat and r.random() < .5:                                            # Bildfläche im oberen Feld, ohne Motiv
                e = min(1.1, (b - a) * .35)
                c = r.uniform(a + e + .1, b - e - .1)
                g.rect(w, c - e, c + e, y2 + .12, oben - .25, d - .25, r.choice(['GPlakat', 'GPlakatB', 'GPlakatR']), **N0)
        if text is not None:
            schild(g, w, s0 + .02, s1 - .02, 5.03, text, farbe, d=.02)
        if kaesten:
            br = (s1 - s0 + .20) / kaesten
            for i in range(kaesten):
                self.schaukasten(s0 + .10 + br * i, s0 + br * (i + 1) - .30, r)

    def schaukasten(self, s0, s1, r, y0=5.64, y1=8.72, vor=1.18):
        """gläserner Kasten vor dem Obergeschoss, Scheiben in dunklem Rahmen"""
        g, w = self.g, self.w
        e = .035
        for s in (s0, s1):
            for q in (.04, vor):
                kasten(g, w, s - e, s + e, y0, y1, q - e, q + e, 'GRahmenS', 'flr')
            for y in (y0, y1):
                kasten(g, w, s - e, s + e, y - e, y + e, .04, vor, 'GRahmenS', 'lrtb')
        for y in (y0, y1):
            for q in (.04, vor):
                kasten(g, w, s0, s1, y - e, y + e, q - e, q + e, 'GRahmenS', 'ftb')
        g.scheibe_klar(w, s0 + e, s1 - e, y0 + e, y1 - e, vor, self.ri)
        for s, f in ((s0, -1), (s1, 1)):
            a, b = w.xz(s, .04), w.xz(s, vor)
            v = Wand([a, b] if f < 0 else [b, a])
            v = v if (v.n[0] @ w.t[0]) * f > 0 else Wand([v.xz(v.L), v.xz(0)])
            g.scheibe_klar(v, e, v.L - e, y0 + e, y1 - e, 0, himmel(v))
        wangen(g, w, s0, s1, y0 - .02, y0 + .02, .04, vor, 'GRahmenS', 'tb', **N0)
        wangen(g, w, s0, s1, y1 - .015, y1 + .015, .04, vor, 'GGlasDach', 'tb', **N0)
        for s in (s0 + .22, s1 - .22):                                              # Zugstangen und Halter
            p, q = w.xz(s, .55), w.xz(s, .55)
            g.tube('GChrom', [(p[0], y0, p[1]), (q[0], y1, q[1])], .016, 5, **N0)
        if r.random() < .75:
            kasten(g, w, s0 + .35, s1 - .35, y0 + .30, y1 - .35, .28, .33, r.choice(['GPlakat', 'GPlakatB', 'GPlakatR', 'GPlakat']), 'flrt')
        kasten(g, w, s0 + .1, s1 - .1, y1 - .12, y1 - .07, .52, .62, 'GStrahler', 'flrb')

    def tuer(self, s, u, a, b, o, br=1.9, h=2.45, d=-TIEF):
        """zweiflügelige Glastür im Feld a..b mit Oberlicht"""
        g, w = self.g, self.w
        p, q = max(a, s - br / 2), min(b, s + br / 2)
        if p - a > .12:
            self.scheibe(a, p - .05, u + .22, o)
        if b - q > .12:
            self.scheibe(q + .05, b, u + .22, o)
        for x in (p, q):
            self.leiste(x - .05, x + .05, u, o, faces='flr')
        self.leiste(p, q, u + h, u + h + .08, faces='ftb')
        self.scheibe(p + .05, q - .05, u + h + .08, o)
        m = (p + q) / 2
        for x0, x1 in ((p + .05, m - .01), (m + .01, q - .05)):
            for r in ((x0, x0 + .06, u + .02, u + h), (x1 - .06, x1, u + .02, u + h), (x0, x1, u + .02, u + .14), (x0, x1, u + h - .08, u + h)):
                self.leiste(*r, vor=.02)
            self.scheibe(x0 + .06, x1 - .06, u + .14, u + h - .08)
        for x in (m - .12, m + .12):
            P = w.xz(x, d + .08)
            g.tube('GChrom', [(P[0], u + .75, P[1]), (P[0], u + 1.55, P[1])], .016, 6, **N0)
        wangen(g, w, p, q, u - 1, u + .015, d - .3, d + .3, 'GMetall', 't', **N0)

    # ------------------------------------------------ Hauseingang mit Glasdach
    def eingang(self, s0, s1, oben=LADEN_O, dach=True):
        g, w, u = self.g, self.w, self.boden
        self.rahmen(s0, s1, u, oben)
        d = -TIEF
        if lmlib.GROB:
            g.scheibe_raum(w, s0, s1, u, oben, d, 2)
            if dach and not lmlib.FLACH:
                wangen(g, w, s0 - .4, s1 + .4, 4.45, 4.5, 0, 1.75, 'GGlasDach', 'tb', **N0)
            return
        a, b, m = s0 + .06, s1 - .06, s0 + (s1 - s0) * .62
        for s in (a, m, b):
            self.leiste(s - .035, s + .035, u, oben, faces='flr')
        for y in (3.15, 4.30, 5.55):
            self.leiste(s0, s1, y - .04, y + .04, faces='ftb')
        self.leiste(s0, s1, oben - .06, oben, faces='fb')
        for p, q in ((a + .035, m - .035), (m + .035, b - .035)):
            self.scheibe(p, q, u + .10, 3.11)
            self.scheibe(p, q, 3.19, 4.26)
            g.rect(w, p, q, 4.34, 5.51, d, 'GBruest', **N0)
            self.scheibe(p, q, 5.59, oben - .06)
            self.leiste(p, q, u, u + .10, faces='ft')
        P = w.xz(m - .14, d + .08)
        g.tube('GChrom', [(P[0], u + .75, P[1]), (P[0], u + 1.55, P[1])], .016, 6, **N0)
        raumkasten(g, w, s0, s1, u + .02, 4.3, d - .08, d - 4.5, 'GIWand', 'GIBoden')
        raumkasten(g, w, s0, s1, 5.5, oben + .02, d - .08, d - 3.0, 'GIWand', 'GIBoden')
        self.lampe((s0 + s1) / 2, 3.6, d - 1.5, 120.0)
        kasten(g, w, s1 + .28, s1 + 1.35, 1.95, 2.60, 0, .04, 'GTafel')              # Tafel mit Klingeln
        if dach:
            self.glasdach(s0 - .35, s1 + .35, 4.46, 1.80)

    def glasdach(self, s0, s1, y, vor):
        """Glasscheibe an zwei Zugstangen, dreieckige Halter"""
        g, w = self.g, self.w
        wangen(g, w, s0, s1, y - .012, y + .012, .02, vor, 'GGlasDach', 'tb', **N0)
        g.rect(w, s0, s1, y - .012, y + .012, vor, 'GGlasDach', **N0)
        kasten(g, w, s0, s1, y - .05, y + .05, 0, .05, 'GChrom')
        rohr(g, w, s0 + .1, s1 - .1, y - .05, vor * .72, .022)
        for s in (s0 + .45, s1 - .45):
            a, b = w.xz(s, .03), w.xz(s, vor * .72)
            g.tube('GChrom', [(a[0], y + 1.25, a[1]), (b[0], y + .03, b[1])], .016, 5, **N0)
            kasten(g, w, s - .06, s + .06, y + 1.12, y + 1.36, 0, .05, 'GChrom')
            kasten(g, w, s - .02, s + .02, y - .10, y - .012, .05, vor * .8, 'GChrom')

    # ------------------------------------------------ Fenster
    def fenster(self, s0, s1, y0, y1, raum=4, teile=2, tief=.10, rahmen=.09, mat='GRahmenD'):
        """bündiges Fenster mit dunklem Kastenrahmen; der Raum dahinter kommt aus dem Glasshader"""
        g, w = self.g, self.w
        self.rahmen(s0, s1, y0, y1, tief, 'lrtb', mat)
        g.rect(w, s0, s1, y0, y1, -tief, mat, **N0)
        n = teile
        for i in range(n):
            a, b = s0 + (s1 - s0) * i / n, s0 + (s1 - s0) * (i + 1) / n
            g.scheibe_raum(w, a + (rahmen if i == 0 else .03), b - (rahmen if i == n - 1 else .03), y0 + rahmen, y1 - rahmen, -tief + .012, raum)
        if not lmlib.GROB:
            for a, b, u, v in ((s0, s1, y1 - .05, y1), (s0, s1, y0, y0 + .05), (s0, s0 + .05, y0 + .05, y1 - .05), (s1 - .05, s1, y0 + .05, y1 - .05)):
                kasten(g, w, a, b, u, v, -.02, .03, mat)

    def tafeln(self, s0, s1, Y, texte=(), farben=('GSchriftWeiss',)):
        for i, y in enumerate(Y):
            schild(self.g, self.w, s0, s1, y, texte[i % len(texte)] if texte else '', farben[i % len(farben)])


def ordnung(f, bays, br=4.9, text=0, streifen=(True, True), kaesten=True, eingaenge=(True, True), tafel=None, laeden=True, segel=True):
    """Regelfassade der Längsseiten: Ecke 1,0, Treppenstreifen 3,7, Eingang, Läden zwischen Steinpfeilern, oben die Loggia.
    text: Anfang in WORTE; tafel: Seite ('l' oder 'r') mit den Schriftschienen neben der Loggia"""
    L = f.L
    if streifen[0]:
        f.streifen(1.0, 4.7, 'l')
    if streifen[1]:
        f.streifen(L - 4.7, L - 1.0, 'r')
    a, b = (L - bays * br) / 2, (L + bays * br) / 2
    if bays:
        f.loggia(a, b, bays, segel)
    if eingaenge[0]:
        f.eingang(6.65, 9.1)
    if eingaenge[1]:
        f.eingang(L - 9.1, L - 6.65)
    if laeden:
        u, v = 10.45, L - 10.45
        n = max(1, int(round((v - u + 1.25) / 8.9)))
        t = (v - u - 1.25 * (n - 1)) / n
        for i in range(n):
            s = u + i * (t + 1.25)
            f.laden(s, s + t, tuer=s + t * (.30 if i % 2 else .72), kaesten=int(round((t + .2) / 2.95)) if kaesten else 0,
                    text=WORTE[(text + i) % len(WORTE)], farbe=['GSchriftWeiss', 'GSchriftRot', 'GSchriftOrange'][(text + i) % 3], saat=i)
    if tafel:
        s0, s1 = (6.0, a - 1.2) if tafel == 'l' else (b + 1.2, L - 6.0)
        f.tafeln(s0, s1, [10.9, 12.2, 13.5, 14.8, 16.1, 17.4], [WORTE[(text + 3 + i) % len(WORTE)] for i in range(5)] + [''],
                 ['GSchriftRot', 'GSchriftWeiss', 'GSchriftOrange'])
    if not lmlib.GROB:
        for s in (5.35, L - 5.35):
            strahlerarm(g=f.g, w=f.w, s=s, y=10.6)
    return f


# ---------------------------------------------------------------- Dächer
def versatz(P, d):
    """Vieleck um d nach innen schieben; Reihenfolge der Ecken wie bei Wand (von außen gesehen von links nach rechts)"""
    P = np.array(P, float)
    n = len(P)
    ds = d if hasattr(d, '__len__') else [d] * n
    G = []
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]
        t = (b - a) / np.linalg.norm(b - a)
        m = np.array([-t[1], t[0]])                          # nach außen
        G.append((a - m * ds[i], t))
    out = []
    for i in range(n):
        (a, t), (b, u) = G[i - 1], G[i]
        M = np.array([t, -u]).T
        k = np.linalg.solve(M, b - a)
        out.append(tuple(a + t * k[0]))
    return out


def schraege(g, mat, P, **k):
    """geneigtes Viereck: P[0], P[1] Traufe, P[2], P[3] oben; UV in Metern entlang der Traufe und der Fallrichtung"""
    k = {**dict(age=.35, ash=0), **k}
    P = [np.array(q, float) for q in P]
    a, b = P[0], P[1]
    L = np.linalg.norm(b - a)
    t = (b - a) / L
    q = P[3] - a
    q = q - t * (q @ t)
    q /= np.linalg.norm(q)
    nn = np.cross(t, q)
    nn = nn if nn[1] > 0 else -nn
    if np.linalg.norm(P[2] - P[3]) < .01:
        g.poly(mat, P[:3], n=nn, uv=np.array([[(v - a) @ t, (v - a) @ q] for v in P[:3]]), **k)
        return
    m = 1 if lmlib.FLACH else max(1, int(L / (12.0 if lmlib.GROB else 4.0)))
    S = np.linspace(0, 1, m + 1)[:, None]
    V = np.stack([P[0] * (1 - S) + P[1] * S, P[3] * (1 - S) + P[2] * S], 1)
    uv = np.stack([(V - a) @ t, (V - a) @ q], -1)
    g.grid(mat, V, np.broadcast_to(nn, V.shape), uv, **k)


def ringflaeche(g, mat, A, B, ya, yb, **k):
    """Ring geneigter Flächen zwischen zwei Vielecken"""
    n = len(A)
    for i in range(n):
        j = (i + 1) % n
        schraege(g, mat, [(A[i][0], ya, A[i][1]), (A[j][0], ya, A[j][1]), (B[j][0], yb, B[j][1]), (B[i][0], yb, B[i][1])], **k)


def dachkranz(g, P, zuschlag=(0, 0, 0, 0), hof=GRUEN, first=23.10, gruen='GGruendach', innen='GPutz'):
    """Dach der Südblöcke: Rinne 1,6 m, Ziegelflächen mit First in der Mitte, Innenrand, Hofwand und begrünter Hof"""
    z = np.array(zuschlag, float)
    A0, A1, A2, A3, A4, A5 = (versatz(P, list(z + d)) for d in (.03, 1.70, 7.35, 12.55, 13.0, 14.35))
    ringflaeche(g, 'GRinne', A0, A1, TOP - .13, TOP - .13)
    ringflaeche(g, 'GZiegel', A1, A2, 20.52, first)
    ringflaeche(g, 'GZiegel', A3, A2, 20.52, first)
    ringflaeche(g, 'GRinne', A3, A5, 20.52, 20.52)
    n = len(P)
    if not lmlib.GROB:
        for i in range(n):                                                          # Firste und Grate
            j = (i + 1) % n
            g.tube('GFirst', [(A2[i][0], first + .02, A2[i][1]), (A2[j][0], first + .02, A2[j][1])], .11, 6, **N0)
            for B in (A1, A3):
                g.tube('GFirst', [(B[i][0], 20.54, B[i][1]), (A2[i][0], first + .02, A2[i][1])], .10, 6, **N0)
        # Schneefang vor der Rinne
        for i in range(n):
            j = (i + 1) % n
            a, b = (np.array(A1[i]) * .955 + np.array(A2[i]) * .045), (np.array(A1[j]) * .955 + np.array(A2[j]) * .045)
            g.tube('GMetall', [(a[0], 20.82, a[1]), (b[0], 20.82, b[1])], .02, 4, **N0)
    I = A5
    for i in range(n):
        w = Wand([I[(i + 1) % n], I[i]])
        g.rect(w, 0, w.L, hof - .1, 20.60, 0, innen, age=.45, ash=0)
        g.sweep('GKappe', [(0, 0), (w.L, 0)], [(0, 20.55), (.04, 20.55), (.04, 20.66), (-.42, 20.66), (-.42, 20.5)], w=w, smooth=False, **N0)
    g.poly(gruen, [(x, hof, z_) for x, z_ in I], n=(0, 1, 0), age=.4, ash=0)
    return I


def kuppel(g, c, hof=GRUEN, oben=18.90, r=8.2):
    """rundes Oberlicht der Ladenstraße: weiße Trommel, Kranz kleiner Scheiben, flache Glasscheibe mit dunkler Linse"""
    m = 16 if lmlib.FLACH else 26 if lmlib.GROB else 52
    g.lathe('GPutz', c, [(r, hof - .05), (r, oben - .30)], m, age=.35, ash=0)
    g.lathe('GKappe', c, [(r, oben - .30), (r + .12, oben - .28), (r + .12, oben), (r - .75, oben + .03)], m, **N0)
    g.lathe('GGlasKuppel', c, [(r - .75, oben + .03), (r * .62, oben + .10), (2.75, oben + .16)], m, **N0)
    g.lathe('MGlasDunkel', c, [(2.75, oben + .165), (0, oben + .30)], m, **N0)
    if lmlib.GROB:
        return
    for i in range(26):                                                              # Kranz und Sprossen
        a = 2 * math.pi * i / 26
        co, si = math.cos(a), math.sin(a)
        P = [(c[0] + q * co, y, c[1] + q * si) for q, y in ((r - .78, oben + .07), (r * .62, oben + .14), (2.75, oben + .20))]
        g.tube('GKappe', P, .035, 4, **N0)
        b0, b1 = a + .05, a + .19
        for rr0, rr1 in ((r - .68, r - .10),):
            g.poly('MGlasDunkel', [(c[0] + q * math.cos(b), oben + (.085 if q == rr1 else .11), c[1] + q * math.sin(b)) for q, b in ((rr0, b0), (rr1, b0), (rr1, b1), (rr0, b1))], n=(0, 1, 0), **N0)
    for rr, y in ((2.75, .19), (r - .78, .06)):
        g.tube('GKappe', [(c[0] + rr * math.cos(q), oben + y, c[1] + rr * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 53)], .05, 4, **N0)


# ---------------------------------------------------------------- Ladenstraßen
def saegedach(g, a0, a1, b0, b1, n, unten=16.35, oben=19.25, lichter=True):
    """Glasdach einer Ladenstraße. a0..a1 linke Traufe, b0..b1 rechte (Grundriss, in Laufrichtung), n Zähne quer zur Straße.
    Je Zahn eine steile weiße Fläche und eine flache Glasfläche auf einem Fachwerkträger"""
    a0, a1, b0, b1 = (np.array(q, float) for q in (a0, a1, b0, b1))
    P = lambda f, q: (a0 + (a1 - a0) * f) * (1 - q) + (b0 + (b1 - b0) * f) * q
    r3 = lambda p, y: np.array([p[0], y, p[1]])
    lauf = (a1 - a0) / np.linalg.norm(a1 - a0)
    for i in range(n):
        f0, f1 = i / n, (i + 1) / n
        fk = f0 + (f1 - f0) * .30                                                   # Kante oben
        A, B, C, D, E, F = P(f0, 0), P(f0, 1), P(fk, 0), P(fk, 1), P(f1, 0), P(f1, 1)
        for (p, q, yp), (s, t, ys), mat in (((A, B, unten), (C, D, oben), 'GSaegeWeiss'), ((C, D, oben), (E, F, unten), 'GDachglas')):
            V = np.stack([r3(p, yp), r3(q, yp), r3(t, ys), r3(s, ys)])
            nn = np.cross(V[1] - V[0], V[3] - V[0])
            nn /= np.linalg.norm(nn)
            nn = nn if nn[1] > 0 else -nn
            if mat == 'GSaegeWeiss' or lmlib.GROB:
                g.poly(mat if not lmlib.GROB or mat == 'GSaegeWeiss' else 'GDachglasF', list(V), n=nn, **N0)
                if mat == 'GSaegeWeiss' and not lmlib.GROB:
                    g.poly('GSaegeWeiss', [tuple(v - nn * .06) for v in V], n=-nn, **N0)
                continue
            br = np.linalg.norm(q - p)
            m = 4
            for k in range(m):                                                       # Scheiben von Rinne zu Rinne
                g.grp, vor = 'glas', g.grp
                W = [V[0] * (1 - (k + e) / m) + V[1] * (k + e) / m for e in (.015, .985)] + [V[3] * (1 - (k + e) / m) + V[2] * (k + e) / m for e in (.985, .015)]
                g.poly('GDachglas', W, n=nn, uv=np.array([[0, 0], [br / m, 0], [br / m, 2.9], [0, 2.9]]), age=.24, ash=.3)
                g.grp = vor
        if lmlib.GROB:
            continue
        for q in np.linspace(0, 1, 5):                                               # Sprossen
            g.tube('GTraeger', [r3(P(fk, q), oben), r3(P(f1, q), unten)], .035, 4, **N0)
        for f, y, r in ((fk, oben + .02, .07), (f0, unten - .02, .09), (f0, unten - .95, .06), (f0 + .5 / n, (oben + unten) / 2, .035)):
            g.tube('GTraeger', [r3(P(f, 0), y), r3(P(f, 1), y)], r, 6, **N0)
        for k in range(6):                                                           # Streben des Trägers
            q0, q1 = k / 6, (k + 1) / 6
            y0, y1 = (unten - .02, unten - .95) if k % 2 == 0 else (unten - .95, unten - .02)
            g.tube('GTraeger', [r3(P(f0, q0), y0), r3(P(f0, q1), y1)], .03, 4, **N0)
        if lichter:
            for q in (.22, .78):
                p = P(f0, q)
                g.lathe('GTraeger', (p[0], p[1]), [(.0, unten - 1.32), (.09, unten - 1.32), (.09, unten - 1.05), (.0, unten - 1.0)], 8, **N0)
                g.lathe('GStrahler', (p[0], p[1]), [(.08, unten - 1.322), (.0, unten - 1.322)], 8, **N0)
    for e in (0, 1):                                                                 # Randträger auf Konsolen, darunter der Wartungssteg
        p, q = P(0, e), P(1, e)
        s = 1 if e == 0 else -1
        quer = np.array([-lauf[1], lauf[0]])
        quer = quer if quer @ (P(0, 1) - P(0, 0)) > 0 else -quer
        balken(g, r3(p + quer * s * .10, unten + .12), r3(q + quer * s * .10, unten + .12), .20, .42, 'GTraeger')
        if lmlib.GROB:
            continue
        balken(g, r3(p + quer * s * 1.55, unten - .20), r3(q + quer * s * 1.55, unten - .20), .10, .22, 'GTraeger')
        for i in range(n + 1):
            a = P(i / n, e)
            balken(g, r3(a, unten - .25), r3(a + quer * s * 1.6, unten - .25), .12, .24, 'GTraeger')


def giebel(g, a, b, unten=BODEN, oben=19.30, mitte=7.2, seite_o=15.2, vor=0.0, schriftzug=True, lampen=None):
    """gläserne Stirn einer Ladenstraße, von außen gesehen von a (links) nach b: hoher Glaskasten zwischen zwei Stahlstützen, seitlich
    Lamellen, unten fünf Türen"""
    w = Wand([a, b])
    L, ri = w.L, himmel(w)
    s0, s1 = (L - mitte) / 2, (L + mitte) / 2
    if lmlib.GROB:
        g.rect(w, s0, s1, unten, oben, vor, 'GGlasF', uvo=(-s0, -unten), age=0, ash=ri / 4 + .05)
        g.rect(w, 0, s0, unten, seite_o, 0, 'GGlasF', age=0, ash=ri / 4 + .05)
        g.rect(w, s1, L, unten, seite_o, 0, 'GGlasF', uvo=(-s1, 0), age=0, ash=ri / 4 + .05)
        for s in (s0, s1):
            g.box(w, s - .15, s + .15, unten, oben + .2, vor - .2, vor + .15, 'GMetallH', faces='flr', **N0)
        g.box(w, s0, s1, oben - .1, oben + .2, vor - .2, vor + .15, 'GMetallH', faces='ftb', **N0)
        if schriftzug:
            galerie_schrift(g, w, L / 2, 5.55, 1.0, vor + .35)
        return
    for s in (s0, s1):                                                                # Stahlrahmen
        kasten(g, w, s - .16, s + .16, unten - .5, oben + .25, vor - .30, vor + .16, 'GMetallH', 'flr')
        wangen(g, w, s - .16, s + .16, unten, oben, vor - .30, vor - .30, 'GMetallH', 'lr', **N0)
    kasten(g, w, s0 - .16, s1 + .16, oben, oben + .28, vor - .30, vor + .16, 'GMetallH')
    n = 4
    S = np.linspace(s0 + .16, s1 - .16, n + 1)
    Y = [3.05, 5.55, 8.05, 10.45, 12.85, 15.2, 17.4, oben]
    for s in S[1:-1]:
        kasten(g, w, s - .035, s + .035, 3.05, oben, vor - .12, vor + .03, 'GProfil', 'flr')
    for y in Y[:-1]:
        kasten(g, w, S[0], S[-1], y - .05, y + .05, vor - .12, vor + .05, 'GProfil', 'ftb')
    for u, v in zip(Y[:-1], Y[1:]):
        for p, q in zip(S[:-1], S[1:]):
            g.scheibe_klar(w, p + .035, q - .035, u + .05, v - .05, vor, ri)
    # Türen
    m = 5
    T = np.linspace(S[0], S[-1], m + 1)
    for i, (p, q) in enumerate(zip(T[:-1], T[1:])):
        for r in ((p, p + .07, unten, 3.0), (q - .07, q, unten, 3.0), (p, q, unten + .01, unten + .13), (p, q, 2.90, 3.0)):
            kasten(g, w, *r, vor - .05, vor + .03, 'GMetallH')
        g.scheibe_klar(w, p + .07, q - .07, unten + .13, 2.90, vor, ri)
        x, z = w.xz(q - .16 if i % 2 == 0 else p + .16, vor + .09)
        g.tube('GChrom', [(x, unten + .75, z), (x, unten + 1.6, z)], .016, 6, **N0)
    # Seiten: unten und oben Glas, dazwischen waagerechte Lamellen
    for p, q in ((0.0, s0 - .16), (s1 + .16, L)):
        if q - p < .3:
            continue
        for y in (2.95, 9.3, seite_o):
            kasten(g, w, p, q, y - .05, y + .05, -.10, .04, 'GProfil', 'ftb')
        for s in (p + .04, q - .04):
            kasten(g, w, s - .04, s + .04, unten, seite_o, -.10, .04, 'GProfil', 'flr')
        g.scheibe_klar(w, p + .08, q - .08, unten + .05, 2.90, 0, ri)
        g.scheibe_klar(w, p + .08, q - .08, 9.35, seite_o - .05, 0, ri)
        k = 26
        for i in range(k):
            y = 3.05 + 6.2 * (i + .5) / k
            kasten(g, w, p + .08, q - .08, y - .012, y + .012, -.07, .06, 'GProfil', 'ftb')
        kasten(g, w, p, q, seite_o, seite_o + .22, -.25, .10, 'GMetallH')
    if vor > .2:                                                                       # vorstehender Glaskasten: Seiten und Deckel
        for s, k in ((s0, 0), (s1, 1)):
            p, q = w.xz(s, 0), w.xz(s, vor)
            v = Wand([p, q] if k == 0 else [q, p])
            if (v.n[0] @ w.t[0]) * (1 if k else -1) < 0:
                v = Wand([v.xz(v.L), v.xz(0)])
            for u, o in zip(Y[:-1], Y[1:]):
                g.scheibe_klar(v, .05, v.L - .05, u + .05, o - .05, 0, himmel(v))
                kasten(g, v, 0, v.L, u - .05, u + .05, -.06, .04, 'GProfil', 'ftb')
            g.scheibe_klar(v, .05, v.L - .05, unten + .05, 3.0, 0, himmel(v))
            kasten(g, w, s - .10, s + .10, unten, oben, -.10, .05, 'GMetallH', 'flr')
        wangen(g, w, s0 - .16, s1 + .16, oben + .02, oben + .28, 0, vor, 'GMetallH', 'tb', **N0)
        for q in np.linspace(.12, .88, 6):
            x, z = w.xz(s0 + (s1 - s0) * q, vor - .45)
            g.lathe('GStrahler', (x, z), [(.09, oben - .03), (.0, oben - .03)], 10, **N0)
    if schriftzug:
        for y in (5.35, 5.60, 6.75, 7.0):
            rohr(g, w, s0 + .8, s1 - .8, y, vor + .16, .018, segs=5)
        galerie_schrift(g, w, L / 2, 5.45, 1.05, vor + .22)
    if lampen is not None:
        for q in (.25, .75):
            x, z = w.xz(s0 + (s1 - s0) * q, vor - 1.2)
            lampen.append(((x, 17.6, z), 260.0))


def ladenstrasse(g, A, B, n, west, ost, boden=.675, bruecke=(.40, .62), lampen=None, traufe=16.35, first=18.95):
    """gedeckte Straße zwischen der Linie A (Norden, Westende zuerst) und B (Süden). west, ost: Giebel als (a, b, vor)"""
    A, B = np.array(A, float), np.array(B, float)
    saegedach(g, A[0], A[1], B[0], B[1], n, traufe, first)
    P = lambda f, q: (A[0] + (A[1] - A[0]) * f) * (1 - q) + (B[0] + (B[1] - B[0]) * f) * q
    for a, b, vor in (west, ost):
        giebel(g, a, b, vor=vor, lampen=lampen)
    m = 1 if lmlib.FLACH else 4 if lmlib.GROB else 26                               # Granitboden
    q = 1 if lmlib.GROB else 4
    X = np.array([[P(i / m, j / q) for j in range(q + 1)] for i in range(m + 1)])
    V = np.stack([X[..., 0], np.full(X.shape[:2], boden), X[..., 1]], -1)
    g.grid('GGranit', V, np.broadcast_to([0, 1.0, 0], V.shape), X, age=.1, ash=0)
    if bruecke:
        f0, f1 = bruecke
        L = np.linalg.norm(A[1] - A[0])
        Q = [P(f0, 0), P(f1, 0), P(f1, 1), P(f0, 1)]
        for y, mat, ny in ((5.90, 'GGranit', 1), (5.30, 'GSoffitW', -1)):
            k = 1 if lmlib.GROB else 5
            X = np.array([[P(f0 + (f1 - f0) * i / k, j / k) for j in range(k + 1)] for i in range(k + 1)])
            V = np.stack([X[..., 0], np.full(X.shape[:2], y), X[..., 1]], -1)
            g.grid(mat, V, np.broadcast_to([0, float(ny), 0], V.shape), X, **N0)
        for a, b in ((Q[3], Q[0]), (Q[1], Q[2])):
            w = Wand([a, b])
            mi = P((f0 + f1) / 2, .5)
            if w.n[0] @ (np.array(w.xz(w.L / 2)) - mi) < 0:
                w = Wand([b, a])
            g.rect(w, 0, w.L, 5.30, 5.90, 0, 'GSoffitW', **N0)
            if lmlib.GROB:
                continue
            kasten(g, w, 0, w.L, 5.52, 5.90, 0, .05, 'GMetallH', 'ftb')
            k = max(2, int(w.L / 1.5))
            for i in range(k):
                a_, b_ = w.L * i / k, w.L * (i + 1) / k
                g.scheibe_klar(w, a_ + .02, b_ - .02, 5.92, 6.95, -.04, himmel(w))
                kasten(g, w, a_ - .015, a_ + .015, 5.9, 7.0, -.08, -.02, 'GChrom', 'flr')
            rohr(g, w, 0, w.L, 7.0, -.05, .024)
            for i in range(4):                                                       # Pflanzkübel mit Laubkugeln
                s = w.L * (i + .5) / 4
                x, z = w.xz(s, -1.0)
                g.lathe('GKuebel', (x, z), [(.26, 5.9), (.34, 6.45), (.30, 6.47), (.0, 6.44)], 12, **N0)
                g.tube('GStamm', [(x, 6.4, z), (x + .04, 7.5, z)], .03, 5, **N0)
                pflanzen.setze('strauch_b', x, 7.10, z, 1.15, .55, 90 * i + 13)
        if not lmlib.GROB:
            for i in range(4):
                for j in range(4):
                    p = P(f0 + (f1 - f0) * (i + .5) / 4, (j + .5) / 4)
                    leuchte(g, p[0], p[1], 5.30, .14, False, 'GILicht')
        if lampen is not None:
            for q_ in (.3, .7):
                p = P((f0 + f1) / 2, q_)
                lampen.append(((p[0], 4.7, p[1]), 200.0))
    if lampen is not None:
        for i in range(1, n, 2):
            for q_ in (.25, .75):
                p = P(i / n, q_)
                lampen.append(((p[0], traufe - 1.6, p[1]), 260.0))


def strassenwand(g, a, b, text=0, laeden=(2.2, None, 7.4), oben=(10.75, 13.80), boden=.675, lampen=None, top=TOP, loch=None):
    """Seitenwand einer Ladenstraße: Läden zwischen Steinpfeilern, darüber bündige Fenster"""
    f = Front(g, a, b, boden=boden, top=top)
    u, v, br = laeden[0], (laeden[1] or f.L - laeden[0]), laeden[2]
    n = max(1, int(round((v - u + 1.25) / (br + 1.25))))
    t = (v - u - 1.25 * (n - 1)) / n
    for i in range(n):
        s = u + i * (t + 1.25)
        f.laden(s, s + t, tuer=s + t * (.72 if i % 2 else .28), text=WORTE[(text + i) % len(WORTE)], saat=text + i,
                farbe=['GSchriftWeiss', 'GSchriftRot', 'GSchriftWeiss', 'GSchriftOrange'][(text + i) % 4])
        if oben and i % 2 == 0 and i + 1 < n:
            c = s + t + .62
            f.fenster(c - 2.9, c + 2.9, oben[0], oben[1], 0, 3)
    f.fertig()
    if lampen is not None:
        lampen += f.lampen
    return f


def einbau(g, L, mitte):
    """Teil in seine Mitte schieben und Lampen merken"""
    return an_ort(g, mitte), lampen_ort(L, mitte)


# ---------------------------------------------------------------- Nordteil an der Wilsdruffer Straße
# Segelprofil (d, y) nach einer Kameralösung aus dem Foto vom 18.10.2012: Wandanschluss 22,05 m, Vorderkante 1,75 m vor der Wand auf 22,5 m
P_NORD = [(-2.3, 21.95), (-1.5, 21.96), (-.8, 21.98), (-.1, 22.05), (.6, 22.16), (1.25, 22.32), (1.80, 22.50)]
P_ECKE = [(.02, 22.09), (.45, 22.17), (.9, 22.28), (1.35, 22.42), (1.70, 22.55)]


class Riss:
    """Grundriss im Rahmen einer Straßenflucht: s entlang der Wand von links nach rechts, d ins Haus hinein"""

    def __init__(self, a, b):
        self.w = Wand([a, b])
        self.L = self.w.L

    def p(self, s, d):
        return tuple(float(q) for q in self.w.xz(s, -d))

    def front(self, g, a, b, **k):
        return Front(g, self.p(*a), self.p(*b), **k)

    def wand(self, a, b):
        return Wand([self.p(*a), self.p(*b)])

    def decke(self, g, mat, P, y, oben=True, **k):
        g.poly(mat, [(q[0], y, q[1]) for q in (self.p(*r) for r in P)], n=(0, 1 if oben else -1, 0), **{**dict(age=.35, ash=0), **k})

    def dach(self, g, s0, s1, d0, d1, traufe, first, rand=2.0, innen=2.6, walm=(True, True), mat='GZiegel'):
        """Walmdach über einem Rechteck; umlaufend flache Rinne, First in der Mitte der längeren Seite"""
        q3 = lambda s, d, y: (self.p(s, d)[0], y, self.p(s, d)[1])
        for a, b, c, d in ((s0, s1, d0, d0 + rand), (s0, s1, d1 - innen, d1), (s0, s0 + rand, d0 + rand, d1 - innen), (s1 - rand, s1, d0 + rand, d1 - innen)):
            self.decke(g, 'GRinne', [(a, c), (b, c), (b, d), (a, d)], traufe - .02)
        a, b, c, d = s0 + rand, s1 - rand, d0 + rand, d1 - innen
        if b - a >= d - c:
            h, m = (d - c) / 2, (c + d) / 2
            A, B = (a + h if walm[0] else a, m), (b - h if walm[1] else b, m)
            F = [[(a, c), (b, c), B, A], [(b, d), (a, d), A, B], [(a, d), (a, c), A, A], [(b, c), (b, d), B, B]]
        else:
            h, m = (b - a) / 2, (a + b) / 2
            A, B = (m, c + h if walm[0] else c), (m, d - h if walm[1] else d)
            F = [[(a, d), (a, c), A, B], [(b, c), (b, d), B, A], [(a, c), (b, c), A, A], [(b, d), (a, d), B, B]]
        for (p, q, r, t) in F:
            schraege(g, mat, [q3(*p, traufe), q3(*q, traufe), q3(*r, first), q3(*t, first)])
        if not lmlib.GROB:
            g.tube('GFirst', [q3(*A, first + .02), q3(*B, first + .02)], .11, 6, **N0)
            quer = b - a >= d - c
            for e, r, da in (((a, c), A, walm[0]), ((b, d), B, walm[1]), ((b, c), B if quer else A, walm[1 if quer else 0]), ((a, d), A if quer else B, walm[0 if quer else 1])):
                if da:
                    g.tube('GFirst', [q3(*e, traufe + .02), q3(*r, first + .02)], .10, 6, **N0)


def fenster_n(f, s0, s1, y0, y1, raum=3, tief=.17, laib='GProfil', fluegel=True, saat=0):
    """Fenster des Nordteils: bündiger grauer Metallrahmen, ein schmaler Drehflügel mit Kämpfer, Rest feste Scheiben"""
    g, w = f.g, f.w
    f.ops.append((s0, s1, y0, y1))
    d = -tief
    if lmlib.GROB:
        g.scheibe_raum(w, s0, s1, y0, y1, d, raum)
        return
    leibung(g, w, s0, s1, y0, y1, d, 0, laib, 'lrtb', **N0)
    b, r = s1 - s0, .06
    T = [s0, s1]
    links = (int(s0 * 7) + saat) % 2 == 0
    e = min(.78, b)
    if b > 1.0:
        m = s0 + e if links else s1 - e
        T = [s0, m, s1]
        if b > 3.0:
            T = sorted(set(T + [(m + (s1 if links else s0)) / 2]))
    for i, (a, c) in enumerate(zip(T[:-1], T[1:])):
        teil = fluegel and (b <= 1.0 or (i == 0) == links and (i == 0 or i == len(T) - 2)) and c - a < 1.0
        hoch = y1 - y0 > 2.9                                                        # hohe Fenster: zusätzlich ein Oberlicht über dem Drehflügel
        Y = [y0] + [y0 + (y1 - y0) * q for q in ((.33, .77) if hoch else (.42,))] + [y1] if teil else [y0, y1]
        for u, v in zip(Y[:-1], Y[1:]):
            g.scheibe_raum(w, a + r / 2, c - r / 2, u + r / 2, v - r / 2, d, raum)
        if teil:
            for y in Y[1:-1]:
                kasten(g, w, a, c, y - .035, y + .035, d - .03, d + .05, 'GProfil', 'ftb')
    for s in T:
        x = min(max(s, s0 + r / 2), s1 - r / 2)
        kasten(g, w, x - r / 2, x + r / 2, y0, y1, d - .03, d + .06, 'GProfil', 'flr')
    for y in (y0 + r / 2, y1 - r / 2):
        kasten(g, w, s0, s1, y - r / 2, y + r / 2, d - .03, d + .06, 'GProfil', 'ftb')
    kasten(g, w, s0 - .02, s1 + .02, y0 - .05, y0 + .01, d, .05, 'GProfil', 'flrtb')


def gelaender_n(g, w, s0, s1, y, d=-.10, h=1.0, r=1.35):
    if lmlib.FLACH:
        return
    if lmlib.GROB:
        g.rect(w, s0, s1, y + h - .06, y + h, d, 'GChrom', **N0)
        return
    k = max(1, int(round((s1 - s0) / r)))
    for i in range(k + 1):
        s = min(max(s0 + (s1 - s0) * i / k, s0 + .04), s1 - .04)
        kasten(g, w, s - .02, s + .02, y, y + h, d - .02, d + .02, 'GChrom', 'flr')
    rohr(g, w, s0, s1, y + h, d, .022)
    for q in (.30, .55, .78):
        rohr(g, w, s0, s1, y + h * q, d, .009, segs=4)


def loggia_n(f, S, u=19.95):
    """Dachloggia mit gebogenen Segeln; S: Achsen der Stützen"""
    g, w, s0, s1, tief = f.g, f.w, S[0], S[-1], 2.4
    f.ops.append((s0, s1, u, f.top + 1))
    yb = u + .16
    g.rect(w, s0, s1, u, yb, .012, 'GMetall', **N0)
    wangen(g, w, s0, s1, u, yb, -tief, .012, 'GDeck', 't', **N0)
    for s, k in ((s0, 'r'), (s1, 'l')):
        a, b = (s - 1, s) if k == 'r' else (s, s + 1)
        wangen(g, w, a, b, u, f.top, -tief, 0, 'GStein', k, age=.3, ash=0)
    g.rect(w, s0, s1, 21.45, 22.0, -tief + .04, 'GMetallH', **N0)
    wangen(g, w, s0, s1, 22.0, f.top, -tief, -.02, 'GMetallH', 'b', **N0)
    g.rect(w, s0, s1, 22.0, f.top, -.02, 'GPutzWeiss', **N0)
    if lmlib.GROB:
        g.rect(w, s0, s1, yb, 21.45, -tief, 'GLamelleF', **N0)
    else:
        r = random.Random(int(s0))
        for a, b in zip(S[:-1], S[1:]):
            n = max(2, int(round((b - a) / 1.02)))
            T = np.linspace(a, b, n + 1)
            for p, q in zip(T[:-1], T[1:]):
                if r.random() < .55:
                    g.scheibe_raum(w, p + .04, q - .04, yb + .06, 21.40, -tief, 3)
                else:
                    g.rect(w, p + .04, q - .04, yb + .06, 21.40, -tief, 'GLamelle', **N0)
                kasten(g, w, p - .035, p + .035, yb, 21.45, -tief - .03, -tief + .06, 'GProfil', 'flr')
        for y in (yb + .03, 21.42):
            kasten(g, w, s0, s1, y - .03, y + .03, -tief - .03, -tief + .06, 'GProfil', 'ftb')
    for i, (a, b) in enumerate(zip(S[:-1], S[1:])):
        f.segel(a + .22, b - .22, lichter=2 if b - a < 5.5 else 3, P=P_NORD)
        if i and not lmlib.FLACH:
            g.lathe('GPutzWeiss', w.xz(a, -.42), [(.15, yb), (.15, 22.0)], 8 if lmlib.GROB else 16, **N0)
    if not lmlib.GROB:
        kasten(g, w, s0, s1, 21.80, 21.95, -.55, -.35, 'GMetallH')
    gelaender_n(g, w, s0, s1, yb)


def schreibfeld(g, w, s0, s1, Y, texte, farben):
    for i, y in enumerate(Y):
        schild(g, w, s0, s1, y, texte[i % len(texte)], farben[i % len(farben)], h=.62)


def glasfeld(g, w, S, Y, d, bruest=(), raum=0, offen=None, mat='GProfil', r=.032):
    """Pfosten-Riegel-Fläche auf der Tiefe d: S und Y Achsen, bruest = Nummern der Reihen mit blauer Platte, offen = Nummern mit klarem Glas"""
    if lmlib.GROB:
        for i, (a, b) in enumerate(zip(Y[:-1], Y[1:])):
            if i in bruest:
                g.rect(w, S[0], S[-1], a, b, d, 'GBruest', **N0)
            else:
                g.scheibe_raum(w, S[0], S[-1], a, b, d, raum)
        return
    ri = himmel(w)
    for j, (u, v) in enumerate(zip(Y[:-1], Y[1:])):
        for a, b in zip(S[:-1], S[1:]):
            q = (a + r, b - r, u + r, v - r)
            if j in bruest:
                g.rect(w, *q, d, 'GBruest', **N0)
            elif offen and j in offen:
                g.scheibe_klar(w, *q, d, ri)
            else:
                g.scheibe_raum(w, *q, d, raum)
    for s in S:
        x = min(max(s, S[0] + r), S[-1] - r)
        kasten(g, w, x - r, x + r, Y[0], Y[-1], d - .06, d + .05, mat, 'flr')
    for y in Y:
        x = min(max(y, Y[0] + r), Y[-1] - r)
        kasten(g, w, S[0], S[-1], x - r, x + r, d - .06, d + .04, mat, 'ftb')


def dachband(f, s0, s1, stuetzen, u=19.95, o=22.0, tief=2.3):
    """offene Dachloggia ohne Segel: runde Stützen, dunkle Verglasung mit Jalousien, Stabgeländer"""
    g, w = f.g, f.w
    f.ops.append((s0, s1, u, o))
    wangen(g, w, s0, s1, o, o + 1, -tief, 0, 'GSoffit', 'b', **N0)
    wangen(g, w, s0, s1, u - 1, u + .06, -tief, .02, 'GDeck', 't', **N0)
    g.rect(w, s0, s1, u - .10, u + .06, .02, 'GMetall', **N0)
    for s, k in ((s0, 'r'), (s1, 'l')):
        a, b = (s - 1, s) if k == 'r' else (s, s + 1)
        wangen(g, w, a, b, u, o, -tief, 0, 'GStein', k, age=.3, ash=0)
    if lmlib.GROB:
        g.rect(w, s0, s1, u, o, -tief, 'GLamelleF', **N0)
    else:
        r = random.Random(int(s0) + 3)
        n = max(2, int(round((s1 - s0) / 1.3)))
        T = np.linspace(s0, s1, n + 1)
        for p, q in zip(T[:-1], T[1:]):
            if r.random() < .6:
                g.scheibe_raum(w, p + .04, q - .04, u + .12, o - .06, -tief, 3)
            else:
                g.rect(w, p + .04, q - .04, u + .12, o - .06, -tief, 'GLamelle', **N0)
            kasten(g, w, p - .04, p + .04, u + .06, o, -tief - .03, -tief + .06, 'GProfil', 'flr')
    if not lmlib.FLACH:
        for s in stuetzen:
            g.lathe('GPutzWeiss', w.xz(s, -.30), [(.17, u), (.17, o)], 8 if lmlib.GROB else 18, **N0)
    gelaender_n(g, w, s0, s1, u + .06, h=.95)
