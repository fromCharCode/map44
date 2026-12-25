"""Bauglieder des Heizkraftwerks: Paneelwände, Lamellenfelder, Bürofenster, Attiken, Schornsteine, Stahlgerüste.

Koordinaten der Bauskripte sind Spielkoordinaten (x, z) und Höhen über BASE_HEIGHT; punkt() rechnet auf den Nullpunkt des Modells um.
UV v ist damit überall die wahre Höhe, daraus legen die Shader Paneelreihen und Farbbänder.
Werkstoffe mit K am Anfang legt scripts/loebtau_kraftwerk.gd an.
"""
import math
import numpy as np
import lmlib
import modlib
from modlib import *

ORT = [0.0, 0.0]


def punkt(p):
    return (p[0] - ORT[0], p[1] - ORT[1])


def wand(*P, glatt=False):
    """Wand aus Spielkoordinaten, von außen gesehen von links nach rechts"""
    return Wand(weich([punkt(p) for p in P], 6) if glatt else [punkt(p) for p in P], glatt=glatt, ds=1.6)


def feld(g, w, s0, s1, y0, y1, mat, d=0.0, ops=(), **k):
    # Ein leicht zurückgesetzter Sockel läuft ein Stück hinter die Wand darüber, sonst sieht man von unten durch die Fuge ins Hohle
    if -.1 < d < 0 and mat.startswith('KSockel'):
        y1 += -d * 3.5
    g.panel(w, s0, s1, y0, y1, ops, d, mat, **{**N0, **k})


def loch(s0, s1, y0, y1, tief=True):
    """Öffnung von s0 bis s1; tief=False: in der Weitstufe liegt der Einsatz als Feld auf der Wand"""
    o = Op((s0 + s1) / 2, s1 - s0, y0, y1)
    o.flach = not tief
    return o


def laibung(g, w, s0, s1, y0, y1, t, mat, seiten='lrtb', d=0.0):
    """Leibung einer Öffnung, Tiefe t nach innen"""
    if lmlib.GROB and t < lmlib.GROB:
        return
    for f, s, r in (('l', s0, 1.0), ('r', s1, -1.0)):
        if f in seiten:
            V, N = w.map(np.full((2, 2), s), np.array([[y0, y0], [y1, y1]]), np.array([[d - t, d]] * 2), np.tile([r, 0, 0], (2, 2, 1)))
            g.grid(mat, V, N, np.array([[[0, y0], [t, y0]], [[0, y1], [t, y1]]]), **N0)
    m = max(1, int(math.ceil((s1 - s0) / min(w.ds, lmlib.RASTER))))
    S = np.linspace(s0, s1, m + 1)
    for f, y, ny in (('t', y1, -1.0), ('b', y0, 1.0)):
        if f in seiten:
            V, N = w.map(np.stack([S, S], 1), np.full((m + 1, 2), y), np.tile([d - t, d], (m + 1, 1)), np.tile([0, ny, 0], (m + 1, 2, 1)))
            g.grid(mat, V, N, np.stack([np.stack([S, S], 1), np.tile([y, y + t], (m + 1, 1))], -1), **N0)


def lamellen(g, w, s0, s1, y0, y1, mat='KLamelleS', t=.16, rahmen='KBlech', d=0.0):
    """Lüftungsfeld: zurückgesetzte Fläche, die Lamellen rechnet der Shader"""
    laibung(g, w, s0, s1, y0, y1, t, rahmen, d=d)
    g.rect(w, s0, s1, y0, y1, d - (t if not lmlib.FLACH else -.02), mat, **N0)


def fenster(g, w, s0, s1, y0, y1, t=.14, raum=0, rahmen='KRahmen', fluegel=2, kopf=.55, d=0.0):
    """Bürofenster: oben feste Scheibe über die ganze Breite, unten schmale Flügel. kopf = Anteil der oberen Scheibe"""
    e = d - t if not lmlib.FLACH else d + .02
    laibung(g, w, s0, s1, y0, y1, t, rahmen, d=d)
    g.scheibe_raum(w, s0, s1, y0, y1, e, raum)
    if lmlib.FLACH:
        return
    b, m = .07, y1 - (y1 - y0) * kopf
    if lmlib.GROB:
        g.rect(w, s0, s1, m - b, m + b, e + .02, rahmen, **N0)
        return
    for a, c, u, o in ((s0, s0 + b, y0, y1), (s1 - b, s1, y0, y1)):
        g.box(w, a, c, u, o, e, e + .06, rahmen, faces='flr', **N0)
    for u, o in ((y0, y0 + b), (m - b / 2, m + b / 2), (y1 - b, y1)):
        g.box(w, s0 + b, s1 - b, u, o, e, e + .06, rahmen, faces='ftb', **N0)
    for i in range(1, fluegel):
        s = s0 + (s1 - s0) * i / fluegel
        g.box(w, s - b * .7, s + b * .7, y0 + b, m - b / 2, e, e + .055, rahmen, faces='flr', **N0)


def tor(g, w, s0, s1, y0, y1, mat='KTor', t=.22, d=0.0):
    """Rolltor oder Stahltür mit Rahmen"""
    laibung(g, w, s0, s1, y0, y1, t, 'KBlech', 'lrt', d=d)
    g.rect(w, s0, s1, y0, y1, d - (t if not lmlib.FLACH else -.02), mat, **N0)


def attika(g, ring_, y1, dach_y, breite=.45, mat='KBlech', innen='KBlechG', zu=True):
    """Mauerkrone mit Blechkappe und Rückseite bis aufs Dach"""
    P = [punkt(p) for p in ring_] if not isinstance(ring_, np.ndarray) else ring_
    if lmlib.FLACH:
        g.sweep(mat, P, [(0, y1), (-breite, y1), (-breite, dach_y)], closed=zu, smooth=False, **N0)
        return
    g.sweep(mat, P, [(.025, y1 - .10), (.025, y1), (-breite - .02, y1), (-breite - .02, y1 - .08)], closed=zu, smooth=False, **N0)
    g.sweep(innen, P, [(-breite, y1 - .06), (-breite, dach_y)], closed=zu, smooth=False, **N0)


def kasten(g, mitte, achse, laenge, breite, y0, y1, mat, dach=None, deckel=True):
    """freistehender Quader: achse = Richtung der Länge im Grundriss (Spielkoordinaten)"""
    a = np.array(achse, float)
    a /= np.hypot(*a)
    q = np.array([-a[1], a[0]])
    m = np.array(punkt(mitte))
    E = [m - a * laenge / 2 + q * breite / 2, m + a * laenge / 2 + q * breite / 2, m + a * laenge / 2 - q * breite / 2, m - a * laenge / 2 - q * breite / 2]
    for i in range(4):
        w = Wand([tuple(E[i]), tuple(E[(i + 1) % 4])])
        g.rect(w, 0, w.L, y0, y1, 0, mat, **N0)
    if deckel:
        g.poly(dach or mat, [(p[0], y1, p[1]) for p in E], n=(0, 1, 0), **N0)
    return [tuple(p) for p in E]


def keil(g, mitte, achse, laenge, breite, y0, ya, yb, mat='KPaneelH', dach='KDach'):
    """Aufbau mit Pultdach: ya am Anfang der Achse, yb am Ende"""
    E = kasten(g, mitte, achse, laenge, breite, y0, min(ya, yb), mat, deckel=False)
    y = [ya, yb, yb, ya]
    P = [(p[0], h, p[1]) for p, h in zip(E, y)]
    u = min(ya, yb)
    for i in range(4):
        (a, b), (h0, h1) = (P[i], P[(i + 1) % 4]), (y[i], y[(i + 1) % 4])
        if max(h0, h1) > u + 1e-3:
            w = Wand([(a[0], a[2]), (b[0], b[2])])
            g.between(w, np.array([0, w.L]), np.array([u, u]), np.array([h0, h1]), 0, mat, **N0)
    n = np.cross(np.subtract(P[1], P[0]), np.subtract(P[3], P[0]))
    n = n / np.linalg.norm(n) * (1 if n[1] > 0 else -1)
    g.poly(dach, P, n=tuple(n), **N0)


def tonne(g, mitte, achse, laenge, breite, y0, ys, y1):
    """Lichtband mit Tonnengewölbe auf dem Dach: Zarge bis ys, Scheitel bei y1"""
    kasten(g, mitte, achse, laenge, breite, y0, ys, 'KBlech', deckel=False)
    a = np.array(achse, float)
    a /= np.hypot(*a)
    q = np.array([-a[1], a[0]])
    m = np.array(punkt(mitte))
    n = 4 if lmlib.FLACH else 6 if lmlib.GROB else 14
    T = np.linspace(0, math.pi, n + 1)
    h, st = breite / 2, y1 - ys
    felder = max(1, int(round(laenge / 2.9)))
    L = np.linspace(-laenge / 2, laenge / 2, 2 if lmlib.GROB else felder + 1)
    V = np.array([[(m + a * l + q * h * math.cos(t)) for t in T] for l in L])
    Y = np.tile(ys + st * np.sin(T), (len(L), 1))
    N = np.array([[(q[0] * math.cos(t) * st, math.sin(t) * h, q[1] * math.cos(t) * st) for t in T] for l in L])
    N /= np.linalg.norm(N, axis=-1, keepdims=True)
    P = np.stack([V[..., 0], Y, V[..., 1]], -1)
    g.grid('KTonne', P, N, np.stack([np.repeat(L[:, None], n + 1, 1), np.tile(T * h, (len(L), 1))], -1), **N0)
    for i, l in enumerate((L[0], L[-1])):
        r = -1.0 if i == 0 else 1.0
        g.poly('KTonne', [tuple(p) for p in P[0 if i == 0 else -1]], n=(a[0] * r, 0, a[1] * r), **N0)
    if lmlib.GROB:
        return
    for l in L:                                      # Sprossen über den Scheitel
        B = [m + a * l + q * h * math.cos(t) for t in T]
        g.tube('KStahl', [(b[0], ys + st * math.sin(t) + .02, b[1]) for b, t in zip(B, T)], .035, 5, **N0)


def quader(g, w, s0, s1, y0, y1, d0, d1, mat, faces='flrtb'):
    """freistehender Balken im Wandraum. lmlib.box lässt die Rückseite offen, weil dort sonst die Wand steht"""
    g.box(w, s0, s1, y0, y1, d0, d1, mat, faces=faces, **N0)
    if not (lmlib.GROB and d1 - d0 < lmlib.GROB):
        q = Wand([w.xz(s1, d0), w.xz(s0, d0)])
        g.rect(q, 0, q.L, y0, y1, 0, mat, **N0)


def fangstange(g, p, y0, y1):
    """Blitzschutz: dünne Stange, nur in der Nähe"""
    if lmlib.GROB:
        return
    x, z = punkt(p)
    vor, g.grp = g.grp, 'nah'
    g.tube('KStahl', [(x, y0, z), (x, (y0 + y1) / 2, z), (x, y1, z)], [.030, .022, .010], 5, **N0)
    g.grp = vor


def reling(g, w, s0, s1, y, d, h=1.05, pf=1.5, mat='KStahl', holme=(1.05, .55)):
    """Stahlrohrgeländer auf einer Mauerkrone"""
    if lmlib.GROB:
        return
    n = max(1, int(round((s1 - s0) / pf)))
    S = [s0 + (s1 - s0) * i / n for i in range(n + 1)]
    for s in S:
        x, z = w.xz(s, d)
        g.tube(mat, [(x, y, z), (x, y + h, z)], .024, 5, **N0)
    for u in holme:
        g.tube(mat, [(*w.xz(s, d)[:1], y + u, w.xz(s, d)[1]) for s in S], .021, 5, **N0)


def leiter(g, w, s, y0, y1, d=.0, korb=True):
    """Steigleiter vor einer Wand mit Rückenschutz ab 2,3 m über dem Antritt"""
    if lmlib.GROB:
        return
    for q in (-.23, .23):
        x, z = w.xz(s + q, d + .18)
        stab(g, (x, y0, z), (x, y1, z), .028, 'KStahl', 5)
        for y in np.arange(y0 + 1.0, y1 - .5, 2.4):
            a, b = w.xz(s + q, d)
            stab(g, (a, y, b), (x, y, z), .02, 'KStahl', 4)
    vor, g.grp = g.grp, 'nah'
    for y in np.arange(y0 + .3, y1 - 1.0, .3):
        (a, b), (e, f) = w.xz(s - .23, d + .18), w.xz(s + .23, d + .18)
        stab(g, (a, y, b), (e, y, f), .013, 'KStahl', 4)
    g.grp = vor
    if korb and y1 - y0 > 3.2:
        T = np.linspace(0, math.pi, 7)
        for y in np.arange(y0 + 2.4, y1, .9):
            g.tube('KStahl', [(w.xz(s + .36 * math.cos(t), d + .18 + .72 * math.sin(t))[0], y, w.xz(s + .36 * math.cos(t), d + .18 + .72 * math.sin(t))[1]) for t in T], .018, 4, **N0)
        for t in T[1:-1:2]:
            x, z = w.xz(s + .36 * math.cos(t), d + .18 + .72 * math.sin(t))
            stab(g, (x, y0 + 2.4, z), (x, y1, z), .014, 'KStahl', 4)


def podest(g, w, s0, s1, y, t=1.1):
    """Zwischenpodest einer Leiter mit Geländer"""
    if lmlib.GROB:
        return
    g.box(w, s0, s1, y - .10, y, .02, t, 'KRost', **N0)
    E = [w.xz(s0, .05), w.xz(s0, t), w.xz(s1, t), w.xz(s1, .05)]
    for x, z in E + [w.xz((s0 + s1) / 2, t)]:
        stab(g, (x, y, z), (x, y + 1.1, z), .024, 'KStahl', 4)
    for h in (.55, 1.1):
        g.tube('KStahl', [(x, y + h, z) for x, z in E], .021, 4, **N0)


def ringrohr(g, mat, c, r, y, dicke, n=36):
    if lmlib.GROB:
        return
    P = [(c[0] + r * math.cos(t), y, c[1] + r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, n + 1)]
    g.tube(mat, P, dicke, 5, **N0)


def stab(g, a, b, r, mat='KStahl', segs=6):
    """Rohr oder Profil zwischen zwei Punkten (Modellkoordinaten); unter der Gliedgröße der Fernstufe entfällt es"""
    g.tube(mat, [a, b], r, segs, **N0)
