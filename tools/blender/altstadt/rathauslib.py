"""Gemeinsame Bauglieder des Neuen Rathauses: Lage, Fensterarten, Gesimse, Dächer, Gauben, Schornsteine, Hofwände.

Grundriss aus LoD2 (Weltkoordinaten x, z), y in Metern über der Spielnull. Achsen und Höhen aus sechs gelösten Fotos:
Ostfront 12 Achsen zu 4,50 m, Südfront 17 Achsen zu 4,40 m, Kreuzstraße 3,92 m.
"""
import math
import numpy as np
import lmlib
from lmlib import *
from stadtlib import *
from kurlaender import _r, flaeche
from landhauslib import fang
from kanzleihaus import first

OX, OZ, OY = 740.0, 270.0, 0.0
# Berichtigung der Höhen nach der amtlichen Befliegung: (Höhe im Bauplan, Verschiebung). Mit diesen Firsten geht die Kameralösung ohne
# senkrechte Streckung auf.
HOEHEN = [(1.4, 0), (6.4, .35), (14.7, .75), (23.7, 1.25), (31.2, 1.75), (38.0, 1.55)]
KW, KH, KM = dict(age=.12, ash=0), dict(age=.22, ash=0), dict(age=.42, ash=0)      # frischer, heller, gebrauchter Stein ohne Fugen
WB, WM, WH = 'SprosseWeiss', 'Rahmen', 'SprosseHell'


def P_(x, z):
    return (x - OX, z - OZ)


def W_(*P):
    """Wand durch Weltpunkte, von außen gesehen links nach rechts"""
    return Wand([P_(*p) for p in P])


def V_(w, von=None, bis=None, d=0.0):
    """gerades Teilstück einer Wand, um d nach außen versetzt"""
    return Wand([w.xz(0 if von is None else von, d), w.xz(w.L if bis is None else bis, d)])


# ---------------------------------------------------------------- Fenster
def rf(g, w, s, br, y0, y1, ra=.20, vor=.06, dep=.32, cols=2, rows=2, holz=WB, alt=.3, bank=.14, raum=0, d=0.0, kind='rect', spr=0, mat='Stone', bar=.055, kaempfer=True):
    """Fenster mit vortretendem, gestuftem Steinrahmen; spr = zusätzliche feine Sprossen je Flügel. Gibt die Öffnung zurück"""
    g.raum = raum
    o = Op(s, br, y0, y1, kind)
    fr = [(ra, 0), (ra, vor), (ra - .05, vor + .015), (ra * .45, vor + .015), (ra * .40, vor * .5), (.02, vor * .5), (0, vor * .2)] if ra else None
    g.fenster(w, o, dep, d=d, frame=fr, mat=mat, cols=cols, rows=1, bar=bar, rahmen=.07, glas='GlasHaus', holz=holz, age=alt, ash=0)
    z = d - dep + .02
    if rows > 1 and holz:
        for j in range(1, rows):
            y = y0 + (o.top - y0) * j / rows
            h = o.half(y)
            t = .05 if j * 2 == rows or not kaempfer else .032
            g.box(w, s - h, s + h, y - t, y + t, z, z + (.075 if t > .04 else .05), holz, faces='ftb', **N0)
    if spr and holz:
        vor_, g.grp = g.grp, 'nah'
        n = cols * spr
        for i in range(1, n):
            if i % spr:
                x = o.a + br * i / n
                g.box(w, x - .012, x + .012, y0, float(o.hi(x)), z, z + .022, holz, faces='flr', **N0)
        m = rows * spr
        for j in range(1, m):
            if j % spr:
                y = y0 + (o.top - y0) * j / m
                h = o.half(y)
                g.box(w, s - h, s + h, y - .012, y + .012, z, z + .022, holz, faces='ftb', **N0)
        g.grp = vor_
    if bank:
        a = max(ra, .10) + .07
        g.box(w, o.a - a, o.b + a, y0 - bank, y0, d, d + vor + .09, mat, age=min(1, alt + .22), ash=0)
    return o


def archivolte(g, w, o, ra=.42, vor=.07, alt=.35, mat='Stone', d=0.0, n=22):
    """Bogenrahmen über dem Kämpfer"""
    r = o.w / 2
    P = [(o.c - r * math.cos(t), o.y1 + r * math.sin(t)) for t in np.linspace(0, math.pi, n + 1)]
    g.sweep(mat, P, [(ra, 0), (ra, vor), (ra - .04, vor + .012), (ra - .10, vor + .012), (ra - .115, vor * .55), (ra - .20, vor * .55), (ra - .215, vor * .2), (0, vor * .2), (0, 0)], w=w, plane='v', base=d, age=alt, ash=0)


def pfeilerband(g, w, a, b, tief, prof, mat='Stone', links=True, rechts=True, **k):
    """Profil um die Stirn eines Pfeilers von a bis b und beidseits in die Laibung"""
    P = ([(a, -tief)] if links else []) + [(a, 0), (b, 0)] + ([(b, -tief)] if rechts else [])
    g.sweep(mat, P, prof, w=w, caps=not (links and rechts), **k)


# ---------------------------------------------------------------- Dächer
def kante(a, b, s):
    """Punkt auf der Strecke a-b (Raumpunkte)"""
    return tuple(np.array(a) + (np.array(b) - np.array(a)) * s)


def haut(g, *P, mat='Biber', alt=.30, m=5, n=None):
    """Dachfläche aus drei oder vier Raumpunkten a0 a1 (Traufe) b1 b0 (First), unterteilt für die gebackene Verdeckung"""
    P = [np.array(p, float) for p in P]
    a0, a1, b1, b0 = P if len(P) == 4 else (P[0], P[1], P[2], P[2])
    L, H = np.linalg.norm(a1 - a0), max(np.linalg.norm(b0 - a0), np.linalg.norm(b1 - a1), np.linalg.norm((b0 + b1 - a0 - a1) / 2))
    n = n or max(1, int(math.ceil(L / 3.2)))
    u, v = np.linspace(0, 1, n + 1)[:, None, None], np.linspace(0, 1, m + 1)[None, :, None]
    V = (a0 * (1 - u) + a1 * u) * (1 - v) + (b0 * (1 - u) + b1 * u) * v
    nn = np.cross(a1 - a0, (b0 + b1 - a0 - a1) / 2)
    nn = nn / np.linalg.norm(nn)
    nn = nn if nn[1] > 0 else -nn
    t = (a1 - a0) / L
    f = np.cross(nn, t)
    f = f if f[1] > 0 else -f
    UV = np.stack([(V - a0) @ t, (V - a0) @ f], -1)
    g.grid(mat, V, np.broadcast_to(nn, V.shape), UV, age=alt, ash=1.0)


def rinne(g, P, y, r=.085, mat='BlechDunkel'):
    """vorgehängte Rinne: P Punkte im Grundriss"""
    g.sweep(mat, P, [(-.02, y - .12), (.06, y - .13), (.13, y - .09), (.155, y), (.135, y), (.11, y - .07), (.05, y - .10), (-.02, y - .02)], caps=True, **N0)


def gaube(g, w, s, d, y0, br, h, neig, ye, art='flach', wange='GaubenHolz', holz=WB, cols=2, rows=2, raum=0, dach='Biber', rand=.16, vor=.22, stirn='Stone', alt=.5, spr=0):
    """Gaube vor einer Dachfläche: d = Abstand der Stirn vor der Wand, y0 = Fensterbank; das Dach steigt mit neig von der Höhe ye bei d = 0
    art: flach (leicht geneigtes Dach mit Überstand) oder rund (Bogenfenster mit gewölbtem Dach)"""
    b = br / 2 + rand
    g.raum = raum
    yd = lambda y: -(y - ye) / neig                                       # Abstand der Dachfläche in Höhe y
    if art == 'rund':
        o = Op(s, br, y0, y0 + h - br / 2, 'arch', n=8)
        th = np.linspace(0, math.pi, 11)
        S = s - b * np.cos(th)
        Y = o.y1 + (br / 2 + rand) * np.sin(th)
        S, Y = np.concatenate([[s - b], S, [s + b]]), np.concatenate([[y0 - .30], Y, [y0 - .30]])
    else:
        o = Op(s, br, y0, y0 + h)
        yo = y0 + h + rand + .04
        S, Y = np.array([s - b, s - b, s + b, s + b]), np.array([y0 - .30, yo, yo, y0 - .30])
    g.fenster(w, o, .12, d=d, frame=None, mat=stirn, cols=cols, rows=rows, bar=.05, rahmen=.055, glas='GlasHaus', holz=holz, age=alt, ash=0)
    if spr:
        z = d - .10
        vor_, g.grp = g.grp, 'nah'
        for i in range(1, cols * spr):
            if i % spr:
                x = o.a + br * i / (cols * spr)
                g.box(w, x - .012, x + .012, y0, y0 + h, z, z + .02, holz, faces='flr', **N0)
        g.grp = vor_
    # Stirn als Fläche zwischen Umriss und Öffnung
    if art == 'rund':
        x = np.unique(np.concatenate([o.ss(), S]))
        hi = lambda q: o.y1 + np.sqrt(np.maximum(0, b * b - (q - s) ** 2))
        for a, e in ((s - b, o.a), (o.b, s + b)):
            q = np.linspace(a, e, 4)
            g.between(w, q, np.full(4, y0 - .30), hi(q), d, stirn, age=alt, ash=0)
        q = o.ss()
        g.between(w, q, o.hi(q), hi(q), d, stirn, age=alt, ash=0)
        g.rect(w, o.a, o.b, y0 - .30, y0, d, stirn, age=alt, ash=0)
    else:
        g.panel(w, s - b, s + b, y0 - .30, Y[1], [o], d, stirn, age=alt, ash=0)
    g.box(w, s - b + .04, s + b - .04, y0 - .07, y0, d, d + .08, stirn, age=min(1, alt + .2), ash=0)
    # Wangen bis in die Dachfläche
    yw = float(o.y1) if art == 'rund' else float(Y[1])
    for q in (-1, 1):
        x_ = s + q * b
        g.poly(wange, [_r(w, x_, y0 - .30, d), _r(w, x_, yw, d), _r(w, x_, yw, min(d - .02, yd(yw) - .10)), _r(w, x_, y0 - .30, min(d - .02, yd(y0 - .30) - .10))], n=(w.t[0][0] * q, 0, w.t[0][1] * q), age=alt, ash=0)
    if art == 'rund':
        th = np.linspace(0, math.pi, 11)
        r = b + .05
        G = []
        for t in th:
            y = o.y1 + r * math.sin(t)
            G.append([_r(w, s - r * math.cos(t), y, d + .10), _r(w, s - r * math.cos(t), y, yd(y) - .08)])
        G = np.array(G)
        N = np.array([[(-w.t[0][0] * math.cos(t), math.sin(t), -w.t[0][1] * math.cos(t))] * 2 for t in th])
        g.grid(dach, G, N, np.stack(np.meshgrid(th * r, [0, 1.6], indexing='ij'), -1), age=.35, ash=1.0 if dach == 'Biber' else 0)
        g.sweep('BlechDunkel', [(s - r * math.cos(t), o.y1 + r * math.sin(t)) for t in th], [(.0, .10), (-.09, .10)], w=w, plane='v', base=d, **N0)
    else:
        y = float(Y[1])
        f = .14                                                           # flache Neigung des Gaubendachs
        e = b + vor * .55
        t = ((y + .10) - ye) / neig + d                                   # waagerechte Länge bis zur Dachfläche
        L = max(.2, t / (1 - f / neig))
        A, B = _r(w, s - e, y + .10, d + vor), _r(w, s + e, y + .10, d + vor)
        C, D = _r(w, s + e, y + .10 + f * (L + vor), d - L), _r(w, s - e, y + .10 + f * (L + vor), d - L)
        g.dach(dach if dach != 'Biber' else 'Biber', [A, B, C, D], age=.4, ash=1.0 if dach == 'Biber' else 0)
        g.box(w, s - e, s + e, y - .01, y + .10, d - .02, d + vor, wange, faces='flrb', age=alt, ash=0)
        for q in (-1, 1):                                                 # Ortgang schließt das Dach seitlich
            x_ = s + q * e
            g.poly(wange, [_r(w, x_, y - .01, d - .02), _r(w, x_, y + .10, d - .02), _r(w, x_, y + .10 + f * (L + .02), d - L), _r(w, x_, y - .01, yd(y) - .05)], n=(w.t[0][0] * q, 0, w.t[0][1] * q), age=alt, ash=0)


def kamin(g, x, z, y0, y1, la=.6, lb=.45, dreh=0.0, mat='Klinker'):
    c, s = math.cos(math.radians(dreh)), math.sin(math.radians(dreh))
    x, z = P_(x, z)
    P = [(x + a * la * c - b * lb * s, z + a * la * s + b * lb * c) for a, b in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
    g.sweep('Zink', P, [(.05, y0), (.05, y0 + .5), (0, y0 + .56)], closed=True, **N0)
    g.sweep(mat, P, [(0, y0), (0, y1 - .30), (.07, y1 - .26), (.07, y1 - .10), (0, y1 - .08), (0, y1)], closed=True, age=.5, ash=1.0)
    g.poly('Zink', [(a, y1, b) for a, b in P], n=(0, 1, 0), **N0)


def blitz(g, p, h=1.6):
    """Fangstange auf dem First"""
    vor, g.grp = g.grp, 'nah'
    g.tube('EisenHell', [p, (p[0], p[1] + h, p[2])], .012, 4, **N0)
    g.grp = vor


# ---------------------------------------------------------------- schlichte Hofwand
def hofwand(g, w, reihen, X, y0, y1, mat='Stone', alt=.45, ash=1.0, holz=WM, s0=0.0, s1=None, frei=(), ops=(), raum=0, kette=None, br=1.35, sockel=True):
    """Hofseite: reihen = [(y0, y1, Art)] mit Art r (Rechteck) oder b (Bogen); X Achsen; frei = Felder (Reihe, Achse) ohne Fenster"""
    s1 = w.L if s1 is None else s1
    Q = list(ops)
    for j, q in enumerate(reihen):
        a, b, art = q[:3]
        bb = q[3] if len(q) > 3 else br
        for i, s in enumerate(X):
            if (j, i) in frei:
                continue
            if art == 'b':
                Q.append(rf(g, w, s, bb, a, b - bb / 2, ra=.17, vor=.04, dep=.24, cols=2, rows=3, holz=holz, alt=min(1, alt + .05), bank=.12, raum=raum, kind='arch', mat='Stone'))
            else:
                Q.append(rf(g, w, s, bb, a, b, ra=.17, vor=.04, dep=.24, cols=2, rows=2, holz=holz, alt=min(1, alt + .05), bank=.12, raum=raum, mat='Stone'))
    lochwand(g, w, s0, s1, y0, y1, Q, mat=mat, age=alt, ash=ash)
    if sockel:
        g.sweep('Stone', w.teil(s0, s1), [(.06, y0), (.06, y0 + .85), (0, y0 + .92)], caps=True, age=min(1, alt + .25), ash=1.0)
    return Q


def durchfahrt(g, w, s, br, y0, ys, tief, alt=.5, mat='Stone', dunkel=None, d=0.0):
    """Tordurchfahrt mit Tonnengewölbe; Rückgabe: Öffnung"""
    o = Op(s, br, y0, ys, 'arch')
    g.fenster(w, o, tief, d=d, frame=None, glas=None, mat=mat, age=alt, ash=1.0)
    return o


# ---------------------------------------------------------------- Bauglieder der Fronten von 1952/62
def zug(g, w, P, y0, y1, mat='Stone', **k):
    """senkrecht stehendes Profil: P = [(s, d)] im Grundriss von links nach rechts"""
    s = 0.0
    for a, b in zip(P[:-1], P[1:]):                                      # je Kante eine eigene Wand, sonst verläuft das Licht um die Ecke
        v = Wand([w.xz(*a), w.xz(*b)])
        g.rect(v, 0, v.L, y0, y1, 0, mat, uvo=(s, 0), **k)
        s += v.L


def lagen(g, w, s0, s1, y0, y1, d, **k):
    """Quaderfläche mit Fugen im Raster des Steinwerkstoffs"""
    g.rect(w, s0, s1, y0, y1, d, 'Stone', **k)


def kreuzgewoelbe(g, w, s, bw, d0, d1, yk, hoch, mat='PutzCreme', n=12, alt=.35):
    """Kreuzgewölbe über einem Joch: Untersicht als Höchstwert zweier Halbellipsen"""
    U = np.linspace(-1, 1, n + 1)
    V = np.linspace(-1, 1, n + 1)
    a, b = bw / 2, abs(d1 - d0) / 2
    f = lambda u, v: np.maximum(np.sqrt(np.clip(1 - u * u, 0, 1)), np.sqrt(np.clip(1 - v * v, 0, 1)))
    UU, VV = np.meshgrid(U, V, indexing='ij')
    Y = yk + hoch * f(UU, VV)
    P = np.array([[_r(w, s + a * u, y, (d0 + d1) / 2 + b * v) for u, v, y in zip(*r)] for r in zip(UU, VV, Y)])
    e = 1e-3
    gu, gv = (f(UU + e, VV) - f(UU - e, VV)) / (2 * e) * hoch / a, (f(UU, VV + e) - f(UU, VV - e)) / (2 * e) * hoch / b
    gu, gv = np.clip(gu, -4, 4), np.clip(gv, -4, 4)
    t, nn = w.t[0], w.n[0]
    N = np.stack([gu * t[0] + gv * nn[0], -np.ones_like(gu), gu * t[1] + gv * nn[1]], -1)
    N /= np.linalg.norm(N, axis=-1, keepdims=True)
    g.grid(mat, P, N, np.stack([UU * a, VV * b], -1), age=alt, ash=0)


def erker(g, w, s, br, bi, y0, y1, yf0, yf1, d0, d1, mat='SteinHell', cols=2, rows=1, dep=.30, alt=.30, haube_=.13, holz=WB, raum=0, blech=True):
    """kastenförmig vortretender Fensterrahmen aus hellem Stein: außen br, Öffnung bi, von der Fläche d0 bis d1 vortretend, oben Deckplatte mit Blech"""
    g.raum = raum
    o = Op(s, bi, yf0, yf1)
    r = min((br - bi) / 2 - .05, .20)
    g.fenster(w, o, dep, d=d1, frame=[(r, 0), (r, -.018), (r * .62, -.018), (r * .58, -.045), (r * .28, -.045), (r * .24, -.075), (0, -.075)], mat=mat, cols=cols, rows=rows, bar=.07, rahmen=.075, glas='GlasHaus', holz=holz, age=alt, ash=0)
    g.panel(w, s - br / 2, s + br / 2, y0, y1, [Op(s, bi + 2 * r, yf0 if yf0 > y0 else y0, yf1 + r)] if not lmlib.FLACH else [], d=d1, mat=mat, age=alt, ash=0)
    wangen(g, w, s - br / 2, s + br / 2, y0, y1, d0, d1, mat, 'lrb', age=alt, ash=0)
    a = haube_
    P = [(s - br / 2, d0), (s - br / 2, d1), (s + br / 2, d1), (s + br / 2, d0)]
    g.sweep(mat, P, [(0, y1), (.02, y1), (.035, y1 + .035), (a * .75, y1 + .07), (a, y1 + .085), (a, y1 + .135)], w=w, age=min(1, alt + .15), ash=0)
    b = br / 2 + a + .015
    k = 'KupferGruen' if blech else mat
    g.box(w, s - b, s + b, y1 + .135, y1 + .155, d0, d1 + a + .015, k, faces='flr', age=.3, ash=0)
    g.dach(k, [_r(w, s - b, y1 + .155, d1 + a + .015), _r(w, s + b, y1 + .155, d1 + a + .015), _r(w, s + b, y1 + .21, d0), _r(w, s - b, y1 + .21, d0)], age=.3, ash=0)
    return o


def spirale(u, v, r, q=1, p=1, n=10, wd=1.55):
    """Mittellinie einer Schnecke, die am Rand (u + q r) beginnt und sich nach innen rollt"""
    return [(u + q * r * (1 - .62 * i / n) * math.cos(wd * 2 * math.pi * i / n), v + p * r * (1 - .62 * i / n) * math.sin(wd * 2 * math.pi * i / n)) for i in range(n + 1)]


def flachband(g, w, P, br, d, mat='Gold', dick=.012, ruecken=True):
    """Flacheisen, von vorn gesehen als Linie der Breite br: P = [(s, y)]"""
    P = np.array(P, float)
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9
    Q = np.stack([-T[:, 1], T[:, 0]], 1) * br / 2
    n = len(P)
    for z, nz in ((d + dick, 1), (d, -1)) if ruecken else ((d + dick, 1),):
        S = np.stack([P[:, 0] + Q[:, 0], P[:, 0] - Q[:, 0]], 1)
        Y = np.stack([P[:, 1] + Q[:, 1], P[:, 1] - Q[:, 1]], 1)
        N = np.zeros(S.shape + (3,))
        N[..., 2] = nz
        V, N = w.map(S, Y, np.full(S.shape, z), N)
        g.grid(mat, V, N, np.stack([S, Y], -1), **N0)


def spiralfeld(g, w, s0, s1, y0, y1, d, drin=None, raster=.20, br=.017, mat='Gold'):
    """Gitterfeld aus gegenständigen Schneckenpaaren zwischen dünnen Stäben; für die Ferne ein weitmaschiges Gitter gleicher Farbmenge"""
    drin = drin or (lambda s, y: True)
    vor, g.grp = g.grp, 'nah'
    m, n = max(1, int(round((s1 - s0) / raster))), max(1, int(round((y1 - y0) / raster)))
    a, b = (s1 - s0) / m, (y1 - y0) / n
    r = min(a, b) * .245
    for i in range(m):
        for j in range(n):
            u, v = s0 + a * (i + .5), y0 + b * (j + .5)
            if not drin(u, v):
                continue
            for q, p in ((-1, 1), (1, -1)):
                flachband(g, w, spirale(u + q * a * .245, v + p * b * .235, r, -q, p, 8), br, d, mat)
            flachband(g, w, [(u - a * .245 + r, v + b * .235), (u, v), (u + a * .245 - r, v - b * .235)], br, d, mat, ruecken=False)
    g.grp = 'fern'
    k = max(1, int(round((s1 - s0) / .30)))
    for i in range(k):
        x = s0 + (s1 - s0) * (i + .5) / k
        ys = [y for y in np.linspace(y0, y1, 13) if drin(x, y)]
        if len(ys) > 1:
            g.rect(w, x - .055, x + .055, ys[0], ys[-1], d, mat, **N0)
    k = max(1, int(round((y1 - y0) / .36)))
    for j in range(k):
        y = y0 + (y1 - y0) * (j + .5) / k
        xs = [x for x in np.linspace(s0, s1, 13) if drin(x, y)]
        if len(xs) > 1:
            g.rect(w, xs[0], xs[-1], y - .045, y + .045, d + .01, mat, **N0)
    g.grp = vor


def platte(g, w, P, d, mat='Gold', dick=.02):
    """ausgesägte Blechfigur: P = [(s, y)]"""
    f = sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in range(len(P)))
    P = P if f > 0 else P[::-1]
    n = (float(w.n[0][0]), 0, float(w.n[0][1]))
    g.poly(mat, [_r(w, s, y, d + dick) for s, y in P], n=n, **N0)
    g.poly(mat, [_r(w, s, y, d) for s, y in P[::-1]], n=(-n[0], 0, -n[2]), **N0)


def ringe(g, w, s, y, r0, r1, d, mat='Gold', segs=18, dick=.02):
    g.scheibe(w, s, y, [(r1, d), (r1, d + dick), (r0, d + dick), (r0, d)], segs, mat, **N0)


def voll(g, w, s, y, r, d, mat='Gold', segs=18, dick=.02):
    g.scheibe(w, s, y, [(r, d), (r, d + dick), (0, d + dick)], segs, mat, **N0)


def kandelaber(g, x, z, y0, h=3.4, kugeln=3, mat='Eisen'):
    """gusseiserner Kandelaber mit Kugelleuchten"""
    g.lathe(mat, (x, z), [(.24, y0), (.24, y0 + .10), (.17, y0 + .16), (.15, y0 + .55), (.19, y0 + .62), (.09, y0 + .72), (.065, y0 + 1.6), (.095, y0 + 1.66), (.055, y0 + 1.74), (.045, y0 + h - .5), (.09, y0 + h - .42), (.04, y0 + h - .3)], 10, **N0)
    for i in range(kugeln):
        a = 2 * math.pi * i / kugeln + .4
        c, s = math.cos(a), math.sin(a)
        r = .42 if kugeln > 1 else 0
        if r:
            g.tube(mat, [(x + c * r * t, y0 + h - .40 + .16 * math.sin(math.pi * t) * (1 if t < 1 else 0) + .10 * t, z + s * r * t) for t in np.linspace(0, 1, 6)], .022, 5, **N0)
        q = y0 + h - .30
        g.lathe('Milchglas', (x + c * r, z + s * r), [(.05, q), (.13, q + .06), (.17, q + .17), (.13, q + .28), (0, q + .345)], 12, **N0)


def stufen(g, w, s0, s1, d, y1, n, tritt=.36, steig=.15, seiten_='lr', mat='SteinHell', alt=.55):
    """gerade Freitreppe vor der Wand: oberste Kante bei d in Höhe y1"""
    for i in range(n):
        y = y1 - steig * (i + 1)
        a = d + tritt * i
        g.box(w, s0, s1, y, y + steig - .035, a - .02, a, mat, faces='f', age=alt, ash=0)
        g.sweep(mat, [(s0, a), (s1, a)], [(0, y + steig - .035), (.02, y + steig - .03), (.025, y + steig - .008), (.015, y + steig)], w=w, caps=True, age=alt, ash=0)
        wangen(g, w, s0, s1, y + steig - .001, y + steig, a - tritt, a + .015, mat, 't', age=alt, ash=0)
        for f in seiten_:
            wangen(g, w, s0, s1, y - .6, y + steig, a - tritt, a + .0, mat, f, age=alt, ash=0)


def laibung(g, w, o, tief, d=0.0, mat='Stone', **k):
    """tiefe Bogenlaibung mit waagerechten Schichten an den Pfeilern und radialen Steinen im Bogen"""
    k.setdefault('ash', 1.0)
    if lmlib.FLACH:
        g.fenster(w, o, tief, d=d, frame=None, glas=None, mat=mat, **k)
        return
    for s, q in ((o.a, 1), (o.b, -1)):
        P = [w.xz(s, d), w.xz(s, d - tief)] if q > 0 else [w.xz(s, d - tief), w.xz(s, d)]
        v = Wand(P)
        g.rect(v, 0, v.L, o.y0, o.y1, 0, mat, **k)
    t, r = w.t[0], o.w / 2
    # Bogen nach der Form der Öffnung: Ein Halbkreis über einem Stichbogen ließ zwischen Tür und Laibung einen Spalt ins Haus offen
    X = o.c - r * np.cos(np.linspace(0, math.pi, max(9, int(r * 12)))) if o.kind == 'arch' else np.array(o.ss(), float)
    Y = np.array([float(o.hi(min(max(x, o.a + 1e-6), o.b - 1e-6))) for x in X])
    if o.kind == 'arch':
        Y = o.y1 + o.rise * np.sqrt(np.maximum(0, 1 - ((X - o.c) / r) ** 2))
    dx, dy = np.gradient(X), np.gradient(Y)
    le = np.hypot(dx, dy)
    V = np.array([[_r(w, float(x), float(y), e) for e in (d, d - tief)] for x, y in zip(X, Y)])
    N = np.array([[(t[0] * b, -a, t[1] * b)] * 2 for a, b in zip(dx / le, dy / le)])
    bl = np.concatenate([[0], np.cumsum(np.hypot(np.diff(X), np.diff(Y)))])
    g.grid(mat, V, N, np.stack(np.meshgrid(o.y1 + bl, [0, tief], indexing='ij')[::-1], -1), **k)


def walmdach(g, w, a0, a1, b0, b1, yt, r0, r1, rb, yf, mat='Biber', alt=.30, teile='flrh', kanten='flrh', m=7):
    """Walmdach im Raster der Wand w: Traufe a0..a1, b0 (hinten) .. b1 (vorn), First r0..r1 bei rb"""
    T = [_r(w, a0, yt, b1), _r(w, a1, yt, b1), _r(w, a1, yt, b0), _r(w, a0, yt, b0)]
    F0, F1 = _r(w, r0, yf, rb), _r(w, r1, yf, rb)
    for k, P in (('f', (T[0], T[1], F1, F0)), ('r', (T[1], T[2], F1)), ('h', (T[2], T[3], F0, F1)), ('l', (T[3], T[0], F0))):
        if k in teile:
            haut(g, *P, mat=mat, alt=alt, m=m)
    if r1 - r0 > .3:
        first(g, F0, F1)
    for k, a, b in (('l', T[0], F0), ('l', T[3], F0), ('r', T[1], F1), ('r', T[2], F1)):
        if k in kanten:
            first(g, a, b)


def dreierfenster(g, w, s, y0, y1, teil=None, mat='Stone', br=3.0, dep=.38, raum=0, gel=True, alt=.62):
    """gekuppeltes Fenster der Südfront: breite Mitte, seitlich Schlitze, Steinpfosten; teil = Höhe des steinernen Riegels"""
    g.raum = raum
    ops = []
    stock = [(y0, y1)] if teil is None else [(y0, teil - .16), (teil + .16, y1)]
    for u, o in stock:
        for c, b, cols, rows in ((s - 1.30, .40, 1, 3), (s, 1.48, 2, 3), (s + 1.30, .40, 1, 3)):
            q = Op(c, b, u, o)
            g.fenster(w, q, dep, frame=None, mat=mat, cols=cols, rows=1, bar=.05, rahmen=.055, glas='GlasHaus', holz=WB, age=alt, ash=0)
            z = -dep + .02
            for j in (1, 2):
                y = u + (o - u) * j / 3
                g.box(w, c - b / 2, c + b / 2, y - .022, y + .022, z, z + .04, WB, faces='ftb', **N0)
            ops.append(q)
            if gel and b > 1:
                g.tube('Eisen', [_r(w, c - b / 2, u + .92, -.10), _r(w, c + b / 2, u + .92, -.10)], .016, 5, **N0)
                g.tube('Eisen', [_r(w, c - b / 2, u + .10, -.10), _r(w, c + b / 2, u + .10, -.10)], .011, 4, **N0)
                vor, g.grp = g.grp, 'nah'
                for i in range(1, 12):
                    x = c - b / 2 + b * i / 12
                    g.tube('Eisen', [_r(w, x, u + .10, -.10), _r(w, x, u + .92, -.10)], .0075, 4, **N0)
                g.grp = vor
    b = br / 2
    g.sweep(mat, [(s - b, y0 - .10), (s - b, y1), (s + b, y1), (s + b, y0 - .10)], [(.24, 0), (.24, .05), (.17, .07), (.10, .07), (.09, .02), (.02, .02), (0, 0)], w=w, plane='v', caps=True, age=alt, ash=0)
    g.box(w, s - b - .28, s + b + .28, y0 - .22, y0 - .06, 0, .13, mat, age=min(1, alt + .15), ash=0)
    return ops


def fahnenmast(g, x, z, y0, h=13.0, sockel=True, tuch=None):
    """heller Fahnenmast mit vergoldeter Spitze, auf Wunsch auf wulstigem Sandsteinsockel"""
    if sockel:
        g.lathe('Stone', (x, z), [(.82, y0 - .3), (.82, y0 + .22), (.74, y0 + .28), (.74, y0 + .40), (.86, y0 + .55), (.90, y0 + .80), (.80, y0 + 1.05), (.62, y0 + 1.15), (.66, y0 + 1.25), (.52, y0 + 1.42), (.40, y0 + 1.50), (.30, y0 + 1.56), (0, y0 + 1.60)], 20, age=.92, ash=0)
        for i in range(8):                                                # Blattlappen am Wulst
            a = 2 * math.pi * i / 8
            c, s = math.cos(a), math.sin(a)
            g.tube('Stone', [(x + c * .74, y0 + .42, z + s * .74), (x + c * .97, y0 + .66, z + s * .97), (x + c * .93, y0 + .95, z + s * .93), (x + c * .70, y0 + 1.16, z + s * .70)], [.10, .15, .13, .05], 7, age=.95, ash=0)
    g.tube('MastWeiss', [(x, y0 + (1.5 if sockel else 0), z), (x, y0 + 4, z), (x, y0 + h, z)], [.085, .078, .045], 10, **N0)
    g.lathe('Gold', (x, z), [(.03, y0 + h), (.10, y0 + h + .10), (.11, y0 + h + .22), (.05, y0 + h + .42), (0, y0 + h + .55)], 10, **N0)
