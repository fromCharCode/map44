"""Schloss Pillnitz: gemeinsame Maße, geschweifte Dächer, Hohlkehlen mit Malerei, Gauben, Türmchen, Läden und Eisengeländer.

Rahmen des Wasserpalais: Ursprung in der Mitte der Elbfront des Podests, x = elbaufwärts, z = zur Elbe, y = Höhe im Spiel.
Grundriss aus LoD2 (DESNATPU1000CDes), Dachhöhen aus dem DOM1, Achsen und Geschosse aus Frontalfotos mit am Grundriss geeichtem
Maßstab (0,1 m quer, 0,2 bis 0,3 m in der Höhe).
"""
import math
import os
import sys
import numpy as np

HIER = os.path.dirname(os.path.abspath(__file__))
for _p in ('../altstadt', '../landmarks'):
    _q = os.path.normpath(os.path.join(HIER, _p))
    if _q not in sys.path:
        sys.path.append(_q)
import lmlib
import stadtlib
from stadtlib import *
import malerei

OX, OZ, YAW = 9674.52, 4842.66, -41.6834
GID = 'DESNATPU1000CDes'
MUSEUM = 5
# Höhen des Hauptbaus
PO = 3.85                               # Podest und Balkon über dem Elbgeschoss
BU, BO = 8.38, 8.62                     # Balkonplatte vor dem Obergeschoss
TR = 12.55                              # Traufe des Mittelbaus
XM, XZ, XP = 13.06, 17.48, 30.33        # Kanten: Mittelbau, Zwischenbau, Eckpavillon
ZV, ZZ, ZH = -3.60, -4.10, -15.63       # Fluchten zur Elbe (Mittelbau und Pavillons, Zwischenbau) und Gartenfront des Mittelbaus
ZG = -13.0                              # Gartenfront der Pavillons
GR, GRN = 'PiGrau', 'PiGrauNut'


def info(datei, notiz, **k):
    return dict({"file": datei, "x": OX, "z": OZ, "y": 0.0, "yaw": YAW, "teilhoehe": 60.0, "zelle": 24.0, "boden": -.2, "notes": notiz}, **k)


# Bergpalais: gleicher Bau, gegenüber und umgedreht. Lage durch Einpassen der Dachform ins DOM1, Abweichung im Mittel 0,18 m
BERG = dict(x=9792.50, z=4711.20, yaw=-224.61, boden=3.1)


def ansicht(kam, ziel, fov=60, sonne=(200, 35)):
    """Kamera der Kontrollbilder: Standort und Ziel in Hauskoordinaten, zurück in Weltkoordinaten"""
    a, b = math.cos(math.radians(YAW)), math.sin(math.radians(YAW))
    w = lambda p: (OX + a * p[0] + b * p[2], p[1], OZ - b * p[0] + a * p[2])
    return (w(kam), w(ziel), fov, sonne)


def spiegel(P):
    """Linienzug an der Mittelachse spiegeln, Laufrichtung bleibt außen links"""
    return [(-x, z) for x, z in P][::-1]


# ---------------------------------------------------------------- Einzelteile an andere Stellen setzen
def setze(g, teil, x, y, z, grad=0.0):
    """fertiges Teilmodell gedreht einsetzen; 0 Grad blickt zur Elbe (+z), 90 Grad nach +x"""
    c, s = math.cos(math.radians(grad)), math.sin(math.radians(grad))
    R = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    for (gr, mat), L in teil.ch.items():
        ziel = g.ch.setdefault((gr, mat), [])
        for V, N, U, C, F in L:
            U = U.copy()
            if mat == 'GlasHaus':                          # jede Scheibe bekommt ihren eigenen Raum
                U[:, 0] += 64.0 * (int(abs(math.sin(x * 12.99 + z * 78.23 + y * 3.7)) * 9999) % 128 - np.floor(U[:, 0].mean() / 64 + .5))
            ziel.append((V @ R.T + np.array([x, y, z]), N @ R.T, U, C.copy(), F))


_vorrat = {}


def teil(name, bau, *a):
    """Teilmodell einmal je Genauigkeitsstufe bauen"""
    k = (name, a, lmlib.GROB, lmlib.FLACH)
    if k not in _vorrat:
        t = Geo()
        t.raum = MUSEUM
        bau(t, *a)
        _vorrat[k] = t
    return _vorrat[k]


# ---------------------------------------------------------------- Dächer
def haut(g, A, B, mat, alt=.3, m=None, u0=0.0, oben=True):
    """Dachfläche zwischen zwei Randlinien gleicher Punktzahl (Traufe zuerst). v läuft in der Falllinie, die Normalen folgen dem Schwung"""
    A, B = np.array(A, float), np.array(B, float)
    if lmlib.GROB and len(A) > 5:
        i = np.unique(np.r_[0, np.arange(0, len(A), 3 if lmlib.FLACH else 2), len(A) - 1])
        A, B = A[i], B[i]
    q = B - A
    b = np.linalg.norm(q, axis=1)
    ri = q[np.argmax(b)] / b.max()
    m = m or (1 if lmlib.GROB else max(1, int(math.ceil(b.max() / 3.2))))
    f = np.linspace(0, 1, m + 1)[:, None, None]
    V = A[None] * (1 - f) + B[None] * f
    M = (A + B) / 2
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(M, axis=0), axis=1))])
    t = np.gradient(V, L, axis=1)
    n = np.cross(t, np.broadcast_to(ri, t.shape))
    n /= np.maximum(1e-9, np.linalg.norm(n, axis=-1, keepdims=True))
    n = np.where((n[..., 1:2] < 0) == oben, -n, n)
    U = np.stack([V @ ri + u0, np.broadcast_to(L[None], V.shape[:2])], -1)
    g.grid(mat, V, n, U, age=alt, ash=0)


def zeltdach(g, x0, z0, x1, z1, prof, mat, alt=.3, seiten='vhlr', grat=True, matz=None):
    """vierseitiges Dach mit geschweiften Flächen. prof = [(Einzug x, Einzug z, Höhe[, Einzug z zum Garten])] ab Traufe; v = Elbe, h = Garten, l und r = Seiten"""
    P = np.array(prof, float)
    ex, ez, y = P.T[:3]
    eh = P.T[-1] if P.shape[1] > 3 else ez
    e = {'vl': np.stack([x0 + ex, y, z1 - ez], 1), 'vr': np.stack([x1 - ex, y, z1 - ez], 1), 'hl': np.stack([x0 + ex, y, z0 + eh], 1), 'hr': np.stack([x1 - ex, y, z0 + eh], 1)}
    for s, a, b in (('v', 'vl', 'vr'), ('h', 'hr', 'hl'), ('l', 'hl', 'vl'), ('r', 'vr', 'hr')):
        if s in seiten:
            haut(g, e[a], e[b], (matz or {}).get(s, mat), alt, u0=37.0 * 'vhlr'.index(s))
    if grat and not lmlib.FLACH:
        for k, s in (('vl', 'vl'), ('vr', 'vr'), ('hl', 'hl'), ('hr', 'hr')):
            if s[0] in seiten and s[1] in seiten:
                g.tube(mat, [(q[0], q[1] + .015, q[2]) for q in e[k][::2 if lmlib.GROB else 1]], .055, 5, age=alt + .15, ash=0)
    return e


def linie(g, mat, P, r=.06, alt=.4, segs=6):
    g.tube(mat, P, r, segs, age=alt, ash=0)


# ---------------------------------------------------------------- Malerei
def _bogen_uv(g, mat, n0, name, art):
    """UV der zuletzt angelegten Flächen von Metern auf den Bilderbogen umrechnen"""
    u0, v0, u1, v1 = malerei.uv(name)
    for t in g.ch.get((g.grp, mat), [])[n0:]:
        U = t[2]
        if art == 'fries':
            U[:, 0] = U[:, 0] / malerei.FRIES_M
            U[:, 1] = v1 - U[:, 1] / max(1e-6, U[:, 1].max()) * (v1 - v0)
        else:
            a, b = U.min(0), U.max(0)
            U[:, 0] = u0 + (U[:, 0] - a[0]) / max(1e-6, b[0] - a[0]) * (u1 - u0)
            U[:, 1] = v1 - (U[:, 1] - a[1]) / max(1e-6, b[1] - a[1]) * (v1 - v0)


def bild(g, w, s0, s1, y0, y1, d, mat, name):
    n0 = len(g.ch.get((g.grp, mat), []))
    lmlib.Geo.rect(g, w, s0, s1, y0, y1, d, mat, age=.3, ash=0)
    _bogen_uv(g, mat, n0, name, 'bild')


def bildfeld(g, w, s0, s1, y0, y1, name, mat='PiBildHell', rand='PiRot', d=.015, br=.055):
    """gemaltes Wandfeld mit Rahmen der Breite br"""
    if not lmlib.GROB or br > .1:
        q = [(s0, y0), (s0, y1), (s1, y1), (s1, y0)]
        g.sweep(rand, q, [(br, 0), (br, d + .012), (0, d + .012), (0, d)], w=w, plane='v', closed=True, age=.3, ash=0)
    bild(g, w, s0, s1, y0, y1, d + (.03 if lmlib.FLACH else 0), mat, name)


def feld(g, w, s0, s1, y0, y1, mat, rand=GR, br=.05, d=.012):
    """einfarbiges Putzfeld mit heller Linie"""
    if not lmlib.GROB:
        g.sweep(rand, [(s0, y0), (s0, y1), (s1, y1), (s1, y0)], [(br, 0), (br, d + .006), (0, d + .006)], w=w, plane='v', closed=True, age=.3, ash=0)
    g.rect(w, s0, s1, y0, y1, d + (.03 if lmlib.FLACH else 0), mat, age=.3, ash=0)


def kehle(aus, y0, y1, n=9):
    """Profil der Hohlkehle: steigt aus der Wand auf und schwingt nach außen"""
    a = [i / (n - 1) * math.pi / 2 for i in range(n)]
    return [(aus * (1 - math.cos(t)), y0 + (y1 - y0) * math.sin(t)) for t in a]


def hohlkehle(g, path, y0, y1, aus, mat='PiFriesRot', streifen='fries_a', leiste_=True, closed=False, versatz=0.0):
    n0 = len(g.ch.get((g.grp, mat), []))
    g.sweep(mat, path, kehle(aus, y0, y1), closed=closed, uvk=0.0, age=.35, ash=0)
    L = g.ch.get((g.grp, mat), [])[n0:]
    for t in L:
        t[2][:, 0] += versatz
        t[2][:, 1] -= t[2][:, 1].min()
    _bogen_uv(g, mat, n0, streifen, 'fries')
    if leiste_ and not lmlib.FLACH and not closed:
        eckband(g, path, y0, y1, aus)
    if leiste_:
        g.sweep(GR, path, [(0, y0 - .16), (.05, y0 - .15), (.05, y0 - .03), (.02, y0), (0, y0 + .005)], closed=closed, age=.35, ash=0)


def eckband(g, path, y0, y1, aus, br=.17):
    """hellgraue Bänder begleiten an ausspringenden Ecken den Schwung der Kehle"""
    K = np.array(kehle(aus, y0, y1, 9 if not lmlib.GROB else 5))
    for a, e, c in zip(path[:-2], path[1:-1], path[2:]):
        a, e, c = (np.array(q, float) for q in (a, e, c))
        t0, t1 = (e - a) / np.linalg.norm(e - a), (c - e) / np.linalg.norm(c - e)
        n0, n1 = np.array([-t0[1], t0[0]]), np.array([-t1[1], t1[0]])
        if t0 @ n1 > -.5 or min(np.linalg.norm(e - a), np.linalg.norm(c - e)) < .8:      # nur ausspringende Ecken mit Platz
            continue
        gehr = (n0 + n1) / (1 + n0 @ n1)
        for t, n in ((-t0, n0), (t1, n1)):
            P = np.array([[*(e + gehr * d), y] for d, y in K])
            u = np.gradient(K, axis=0)
            m = np.stack([n[0] * u[:, 1], -u[:, 0], n[1] * u[:, 1]], 1)
            m /= np.linalg.norm(m, axis=1, keepdims=True)
            A = P[:, [0, 2, 1]] + m * .012
            B = A + np.array([t[0], 0, t[1]]) * br
            s = np.linspace(0, y1 - y0, len(K))
            g.grid(GR, np.stack([A, B], 1), np.stack([m, m], 1), np.stack([np.stack([s * 0, s], 1), np.stack([s * 0 + br, s], 1)], 1), age=.3, ash=0)


def nuten(g, w, s0, s1, y0, y1, d=.0, ops=(), rand=.22, h=.42, br=.028, mat='PiNut'):
    """aufgemalte helle Lagerfugen; Öffnungen samt Fasche bleiben frei"""
    if lmlib.GROB:
        return
    for i in range(1, int((y1 - y0) / h) + 1):
        y = y0 + h * i
        if y > y1 - .08:
            break
        frei = [(s0, s1)]
        for o in ops:
            if o.y0 - .12 < y < float(np.max(o.hi(np.array([o.c])))) + rand:
                b = o.w / 2 + rand if y < o.y1 else math.sqrt(max(0, 1 - ((y - o.y1) / (float(np.max(o.hi(np.array([o.c])))) + rand - o.y1)) ** 2)) * (o.w / 2 + rand)
                frei = [q for a, c in frei for q in ((a, min(c, o.c - b)), (max(a, o.c + b), c)) if q[1] - q[0] > .02]
        for a, c in frei:
            g.rect(w, a, c, y - br / 2, y + br / 2, d + .004, mat, age=.3, ash=0)


def traufe(g, path, y, aus, rinne=True, closed=False, haken=True):
    """Holzkasten, Blech und Rinne auf eisernen Haken über der Hohlkehle"""
    g.sweep(GR, path, [(aus - .03, y - .01), (aus + .05, y), (aus + .05, y + .12), (aus + .10, y + .14)], closed=closed, age=.45, ash=0)
    g.sweep('PiBlech', path, [(aus + .10, y + .14), (aus + .16, y + .15), (aus + .16, y + .22), (aus - .10, y + .30)], closed=closed, age=.4, ash=0)
    if not rinne or lmlib.FLACH:
        return
    r, c, h = .09, aus + .25, y + .20
    g.sweep('PiZink', path, [(c - r, h), (c - r * .7, h - r * .7), (c, h - r), (c + r * .7, h - r * .7), (c + r, h), (c + r - .012, h), (c + r * .6, h - r * .6), (c, h - r + .012), (c - r * .6, h - r * .6)], closed=closed, age=.4, ash=0)
    if haken and not lmlib.GROB:
        vor, g.grp = g.grp, 'nah'
        w = Wand(path)
        n = int(w.L / .95)
        for i in range(n):
            s = (i + .5) * w.L / n
            if min(abs(s - k) for k in w.c) < aus * .8 and len(w.c) > 2:
                continue
            for d0, y0, d1, y1 in ((aus + .02, y + .02, aus + .20, y + .055), (aus + .20, y + .055, aus + .36, y + .20)):
                a, b = w.xz(s, d0), w.xz(s, d1)
                g.tube('Eisen', [(a[0], y0, a[1]), (b[0], y1, b[1])], .013, 3, **N0)
        g.grp = vor


# ---------------------------------------------------------------- Gold
def kugel(g, x, y, z, r=.17, art='stern', grad=0.0, mat='Gold'):
    """vergoldete Kugel auf Sockel, darauf Stern, Hahn oder Fahne"""
    if lmlib.FLACH:
        return
    p = min(.20, 1.34 * r)
    g.lathe('PiBlech', (x, z), [(r * 1.1, y - .25), (r * .9, y + p * .1), (r * .35, y + p * .5), (r * .3, y + p)], 8, age=.4, ash=0)
    k = y + p + r
    g.lathe(mat, (x, z), [(r * math.sin(t * math.pi / 8), k - r * math.cos(t * math.pi / 8)) for t in range(9)], 10, **N0)
    g.lathe(mat, (x, z), [(r * .34, k + r * .9), (r * .34, k + r * 1.2), (r * .15, k + r * 1.4), (r * .42, k + r * 1.8), (r * .15, k + r * 2.2), (.012, k + r * 4.2)], 6, **N0)
    if lmlib.GROB:
        return
    c, s = math.cos(math.radians(grad)), math.sin(math.radians(grad))
    o = k + r * 3.9
    if art == 'stern':
        P = []
        for i in range(16):
            a, q = i * math.pi / 8, (.62 if i % 2 else 1.25) * r
            P.append((q * math.cos(a), q * math.sin(a)))
    elif art == 'hahn':
        P = [(-1.6, 1.4), (-1.1, .7), (-.5, .35), (-.2, -.1), (.2, -.1), (.55, .4), (.75, 1.0), (1.15, .95), (.85, 1.3), (.55, 1.4), (.3, .85), (-.2, .75), (-.7, 1.2), (-1.0, 1.75)]
        P = [(a * r, b * r) for a, b in P]
    elif art == 'stab':
        return
    else:
        P = [(a * r, b * r) for a, b in [(0, -.4), (0, .8), (-1.0, .9), (-1.9, .55), (-2.7, .75), (-2.3, .2), (-2.8, -.25), (-1.9, -.1), (-1.0, -.4)]]
    for q in (1, -1):
        g.poly(mat, [(x + c * a + s * .006 * q, o + b, z - s * a + c * .006 * q) for a, b in P], n=(s * q, 0, c * q), **N0)


def wetterfahne(g, y, hoch, art, r):
    """dunkler Knauf auf dem Türmchendach, darüber Stange mit vergoldetem Hahn oder Fahne"""
    if lmlib.FLACH:
        return
    g.lathe('PiBlech', (0, 0), [(.06, y), (.13, y + .10), (.14, y + .20), (.07, y + .32), (.05, y + .42), (.09, y + .50), (.03, y + .60), (.014, y + hoch)], 8, age=.4, ash=0)
    if lmlib.GROB > .2:
        return
    P = [(-1.6, 1.4), (-1.1, .7), (-.5, .35), (-.2, -.1), (.2, -.1), (.55, .4), (.75, 1.0), (1.15, .95), (.85, 1.3), (.55, 1.4), (.3, .85), (-.2, .75), (-.7, 1.2), (-1.0, 1.75)]
    if art == 'fahne':
        P = [(0, -.4), (0, 2.2), (-.5, 1.9), (-1.0, 1.5), (-1.9, 1.75), (-1.5, .9), (-2.0, .25), (-1.1, .4), (-.5, .1)]
    for q in (1, -1):
        g.poly('Gold', [(a * r, y + hoch - .1 + b * r, .008 * q) for a, b in P], n=(0, 0, q), **N0)


# ---------------------------------------------------------------- Gauben und Türmchen
def _gaube(g, br, h, tief, art, wand, dach, wange, u):
    """Dachgaube, Front bei z = 0, Unterkante y = 0. art 'zelt' geschweiftes Dächlein, 'rund' Segmentgaube"""
    b = br / 2
    w = Wand([(-b, 0), (b, 0)])
    f = br - .32
    o = Op(b, f, .16, h - .36, 'seg', .15)
    g.panel(w, 0, br, -.5, h, [o], 0, wand, age=.3, ash=0)
    g.fenster(w, o, .10, d=0, frame=[(.05, 0), (.05, .03), (0, .03)], mat=wand, glas='GlasHaus', holz='PiRahmen', cols=2, rows=3, bar=.035, rahmen=.05, age=.3, ash=0)
    for x in (-b, b):
        v = Wand([(x, -tief), (x, 0)]) if x < 0 else Wand([(x, 0), (x, -tief)])
        g.rect(v, 0, v.L, -.5, h, 0, wange, age=.3, ash=0)
    if art == 'rund':
        R = [(b + .10) * math.cos(t * math.pi / 8) for t in range(9)]
        Y = [h - .12 + .34 * math.sin(t * math.pi / 8) for t in range(9)]
        A = np.array([(R[t], Y[t], .12) for t in range(9)])
        B = np.array([(R[t], Y[t], -tief) for t in range(9)])
        t = np.linspace(0, math.pi, 9)
        N = np.stack([np.cos(t), np.sin(t) * 1.6, np.zeros(9)], 1)
        N /= np.linalg.norm(N, axis=1, keepdims=True)
        g.grid(dach, np.stack([A, B], 1), np.stack([N, N], 1), np.stack([np.stack([t, t], 1), np.stack([t * 0, t * 0 + tief], 1)], -1), age=.35, ash=0)
        s = np.linspace(0, br, 9)
        g.between(w, s, np.full(9, h - .02), h - .12 + .34 * np.sqrt(np.maximum(0, 1 - ((s - b) / (b + .10)) ** 2)), 0, wand, age=.3, ash=0)
        return
    # geknicktes Dächlein: Traufe schwingt aus, First läuft waagerecht ins Hauptdach
    f = b + u
    P = [(0, 0, h - .03), (.16 * f, .16 * f, h + .02), (.35 * f, .35 * f, h + .14), (.57 * f, .57 * f, h + .34), (.79 * f, .79 * f, h + .60), (f, f, h + .86)]
    x0, x1, z1 = -b - u, b + u, u
    ex = np.array([p[0] for p in P])
    y = np.array([p[2] for p in P])
    vl, vr = np.stack([x0 + ex, y, z1 - ex], 1), np.stack([x1 - ex, y, z1 - ex], 1)
    hl, hr = np.stack([x0 + ex, y, ex * 0 - tief], 1), np.stack([x1 - ex, y, ex * 0 - tief], 1)
    haut(g, vl, vr, dach, .35)
    haut(g, hl, vl, dach, .35, m=1)
    haut(g, vr, hr, dach, .35, m=1)
    # Untersicht und Stirn der Traufe
    g.sweep(wand, [(-b, -tief), (-b, 0), (b, 0), (b, -tief)], [(0, h - .16), (.08, h - .13), (.20, h - .07), (u, h - .05), (u, h - .025)], age=.35, ash=0)
    kugel(g, 0, h + .84, -b, .10, 'stab', mat='KupferGruen' if dach == 'PiKupfer' else 'Gold')


def gaube(g, x, y, z, grad, br=1.35, h=1.75, tief=2.6, art='zelt', wand='PiHell', dach='PiSchiefer', wange='PiHell', u=.36):
    setze(g, teil('gaube', _gaube, br, h, tief, art, wand, dach, wange, u), x, y, z, grad)


def _turm(g, br, hs, hl, art, unten, laterne, dach, gold):
    """Kaminkopf als Laterne: Sockel, vier Bögen, geschweiftes Dach"""
    b = br / 2
    k = b - .07
    wand = laterne if laterne == 'PiMauer' else unten         # Flügelbauten: Laterne ganz aus Sandstein
    ecken = lambda q: [(-q, q), (q, q), (q, -q), (-q, -q)]
    seiten = lambda q: [Wand([ecken(q)[i], ecken(q)[(i + 1) % 4]]) for i in range(4)]
    for w in seiten(b):
        g.rect(w, 0, w.L, -1.6, hs, 0, unten, age=.35, ash=0)
    g.sweep(unten, ecken(b), [(0, hs - .10), (.05, hs - .06), (.05, hs), (-.07, hs + .05)], closed=True, age=.45, ash=0)
    if lmlib.FLACH:
        for w in seiten(k):
            g.rect(w, 0, w.L, hs, hs + hl, 0, wand, age=.5, ash=0)
            g.rect(w, k * .55, k * 1.45, hs + .2, hs + hl - .2, .02, 'TuerDunkel', age=.8, ash=0)
    else:
        for w in seiten(k):
            o = Op(k, k * .92, hs + .26, hs + hl - .18 - k * .46, 'arch', n=6)
            g.panel(w, 0, w.L, hs, hs + hl, [o], 0, wand, age=.3, ash=0)
            g.sweep(laterne, o.contour(), [(0, 0), (0, -.17)], w=w, plane='v', age=.6, ash=0)
            for s in (0, w.L - .13):
                g.box(w, s, s + .13, hs + .04, hs + hl - .06, 0, .03, unten, faces='flr', age=.3, ash=0)
        deck(g, laterne, ecken(k - .02), hs + .15, age=.7, ash=0)
    y = hs + hl
    g.sweep(unten, ecken(k), [(0, y - .12), (.05, y - .08), (.16, y), (.16, y + .05)], closed=True, age=.45, ash=0)
    a = k + .22
    if art == 'spitz':
        f = min(1.0, a / .62)
        q = [(0, y + .04), (.16 * f, y + .11 * f), (a * .48, y + .30 * f), (a * .72, y + .55 * f), (a - .045, y + .92 * f)]
        zeltdach(g, -a, -a, a, a, [(e, e, h) for e, h in q], dach, .4, grat=False)
        g.lathe(dach, (0, 0), [(.05, y + .92 * f - .02), (.07, y + .92 * f + .08), (.03, y + .92 * f + .14)], 6, age=.4, ash=0)
        if gold == 'hoch':
            wetterfahne(g, y + .92 * f, 1.10, 'fahne', .19)
            return
        kugel(g, 0, y + .92 * f + .06, 0, .105 * f, gold if f > .9 else 'stab', mat='BlechDunkel' if dach == 'BlechDunkel' else 'Gold')
    elif art == 'haube':
        q = [(0, y + .04), (.16, y + .10), (a * .50, y + .24), (a * .56, y + .40)]
        zeltdach(g, -a, -a, a, a, [(e, e, h) for e, h in q], dach, .4, grat=False)
        c = a * .62
        g.lathe(dach, (0, 0), [(a * .42, y + .34), (c * .98, y + .46), (c * 1.06, y + .62), (c * .96, y + .80), (c * .62, y + .96), (c * .26, y + 1.06), (c * .20, y + 1.18)], 14, age=.45, ash=0)
        wetterfahne(g, y + 1.16, 1.45, 'hahn', .40)
    else:                                                    # mittlerer Kaminkopf der Pavillons: dunkler Aufsatz mit Fahne
        q = [(0, y + .04), (.14, y + .10), (a * .45, y + .26)]
        zeltdach(g, -a, -a, a, a, [(e, e, h) for e, h in q], dach, .4, grat=False)
        c = a * .45
        for w in seiten(c):
            g.rect(w, 0, w.L, y + .2, y + 1.12, 0, 'BlechDunkel', age=.4, ash=0)
        g.sweep('KupferGruen', ecken(c), [(0, y + 1.05), (.05, y + 1.09), (.05, y + 1.15)], closed=True, age=.4, ash=0)
        zeltdach(g, -c - .05, -c - .05, c + .05, c + .05, [(0, 0, y + 1.15), (.04, .04, y + 1.27), (c * .5, c * .5, y + 1.40), (c + .02, c + .02, y + 1.52)], dach, .4, grat=False)
        kugel(g, 0, y + 1.50, 0, .07, gold)
        g.tube('Gold', [(0, y + 1.75, 0), (0, y + 2.75, 0)], .012, 4, **N0)


def turm(g, x, y, z, br=.98, hs=1.05, hl=1.15, art='spitz', unten='PiHell', laterne='PiOckerHell', dach='PiSchiefer', gold='stern', grad=0.0):
    setze(g, teil('turm', _turm, br, hs, hl, art, unten, laterne, dach, gold), x, y, z, grad)


# ---------------------------------------------------------------- Läden und Fenster
def _blatt(g, w, s, hi, y0, d, mat, dicke=.045):
    """Ladenblatt mit freier Oberkante (Bogenfenster): Vorderseite und Kanten"""
    s = np.asarray(s, float)
    g.between(w, s, np.full_like(s, y0), hi, d + (.07 if lmlib.FLACH else 0), mat, age=.25, ash=1.0)
    if lmlib.GROB:
        return
    P = [(s[0], y0)] + list(zip(s, hi)) + [(s[-1], y0)]
    g.sweep(mat, P, [(0, d - dicke), (0, d)], w=w, plane='v', closed=True, age=.25, ash=0)


def laeden(g, w, o, d, zu, aussen, innen, fasche=.2, steil=False, blatt=9.0, seiten=(-1, 1)):
    """Klappläden: geschlossen im Gewände oder offen flach an der Wand"""
    t = np.linspace(o.a, o.c, 7 if o.rise > .3 else 3) if o.kind != 'rect' else np.array([o.a, o.c])
    for q in (-1, 1):
        s = t if q < 0 else (2 * o.c - t)[::-1]
        hi = o.hi(s) - .02
        if not zu and q not in seiten:
            continue
        if zu:
            e = .012
            _blatt(g, w, np.clip(s, o.a + e, o.b - e) + (-e if q < 0 else e) * 0, hi, o.y0 + .02, d + (.01 if lmlib.FLACH else -.05), aussen)
        elif steil:
            # aufgestellt: innen hell, außen dunkel, das bemalte Wandfeld daneben bleibt sichtbar
            k = o.a - fasche * .6 if q < 0 else o.b + fasche * .6
            p, r = w.xz(k, d + .05), w.xz(k + q * .10, d + .05 + o.w / 2)
            v, u = Wand([p, r]), Wand([r, p])
            hh = o.hi(t) - .02
            if q < 0:
                v, u = u, v
            for x, mat in ((v, aussen if q > 0 else aussen), (u, innen)):
                e = np.linspace(0, x.L, len(t))
                g.between(x, e, np.full_like(e, o.y0 + .02), hh if (x is v) == (q > 0) else hh[::-1], .015, mat, age=.25, ash=1.0 if mat == aussen else 0)
        else:
            k = (o.a - fasche - .02) if q < 0 else (o.b + fasche + .02)
            f = min(1.0, blatt / (o.w / 2))
            s2 = (k - (s - o.a) * f)[::-1] if q < 0 else (k + (o.b - s) * f)[::-1]
            _blatt(g, w, s2, hi[::-1], o.y0 + .02, d + .075, innen)
    if zu and not lmlib.FLACH:                                   # dunkle Rückwand, sonst scheint durch die Fugen der Läden der Himmel
        e = o.ss(w.ds)
        g.between(w, e, o.lo(e), o.hi(e), d - .095, 'BlechDunkel', **N0)
    if zu and not lmlib.GROB:
        g.box(w, o.c - .03, o.c + .03, o.y0 + .02, float(o.hi(o.c)) - .02, d - .05, d - .025, aussen, faces='flr', age=.3, ash=0)
        if aussen == 'PiTuer':                                   # glatte Läden: Rahmenhölzer um je drei Füllungen
            m = dict(faces='flrtb', age=.3, ash=0)
            top = float(o.hi(o.a + .06)) - .03
            for x0, x1 in ((o.a + .015, o.c - .035), (o.c + .035, o.b - .015)):
                for s in (x0, x1 - .085):
                    g.box(w, s, s + .085, o.y0 + .02, top, d - .05, d - .030, aussen, **m)
                for y in (o.y0 + .02, o.y0 + .30 * (top - o.y0), o.y0 + .66 * (top - o.y0), top - .10):
                    g.box(w, x0 + .085, x1 - .085, y, y + .10, d - .05, d - .031, aussen, **m)


def fenster(g, w, s, br, y0, y1, kind='rect', rise=None, fasche=(GR, .17), dep=.24, cols=2, rows=3, laden=None, aussen='PiLadenBlau', innen='PiLadenOcker', d=0.0, bank=True, holz='PiRahmen', kaempfer=None, alt=.3, blatt=9.0, auf=None, seiten=(-1, 1)):
    """Fenster des Palais mit gemalter oder steinerner Fasche. laden: None, 'zu', 'offen' (flach an der Wand), 'steil' (aufgestellt). Gibt die Öffnung für die Wandfläche zurück"""
    o = Op(s, br, y0, y1, kind, rise)
    mat, b = fasche
    zu = laden == 'zu'
    if zu and lmlib.FLACH:
        o.flach = True
        a = Op(s, br + 2 * b, y0, o.y1 + (0 if kind == 'arch' else b), kind)
        t = a.ss(w.ds)
        g.between(w, t, a.lo(t), a.hi(t), d + .04, mat, age=alt, ash=0)
    else:
        g.fenster(w, o, .10 if zu else dep, d=d, frame=[(b, 0), (b, .035), (0, .035)], mat=mat, glas=None if zu else 'GlasHaus', holz=None if zu else holz, cols=cols, rows=rows, bar=.04, rahmen=.07, age=alt, ash=0)
    if laden:
        laeden(g, w, o, d, zu, aussen, innen, b if auf is None else auf, laden == 'steil', blatt, seiten)
    if kaempfer and not zu and not lmlib.GROB:
        h = o.half(kaempfer)
        g.box(w, s - h, s + h, kaempfer - .05, kaempfer + .05, d - dep + .02, d - dep + .10, holz, faces='ftb', **N0)
    if bank and not lmlib.GROB:
        g.box(w, o.a - b - .04, o.b + b + .04, y0 - .10, y0, d, d + .11, mat, age=alt + .2, ash=0)
    return o


def quaderkante(g, path, y0, y1, br=.52, vor=.035, mat=GRN):
    """gemalte Eckquader um eine Gebäudeecke: path = drei Grundrisspunkte, die Ecke in der Mitte"""
    a, e, c = [np.array(p, float) for p in path]
    p0, p1 = e + (a - e) / np.linalg.norm(a - e) * min(br, np.linalg.norm(a - e)), e + (c - e) / np.linalg.norm(c - e) * min(br, np.linalg.norm(c - e))
    g.sweep(mat, [tuple(p0), tuple(e), tuple(p1)], [(0, y0), (vor, y0), (vor, y1), (0, y1)], smooth=False, uvy=True, age=.3, ash=1.0)


def rohr_(g, x, z, y0, y1, nx, nz, r=.055):
    """Fallrohr mit Bogen aus der Rinne an die Wand"""
    if lmlib.FLACH:
        return
    P = [(x + nx * 1.22, y1, z + nz * 1.22), (x + nx * 1.18, y1 - .25, z + nz * 1.18), (x + nx * .25, y1 - 1.05, z + nz * .25), (x + nx * .10, y1 - 1.45, z + nz * .10)]
    g.tube('PiBlech', P + [(x + nx * .10, y, z + nz * .10) for y in np.linspace(y1 - 2, y0, 4)], r, 7, age=.4, ash=0)


# ---------------------------------------------------------------- Eisengeländer
def gelaender(g, w, s0, s1, y, d=0.0, h=1.05, mat='PiGitter', holm='PiEisen', sperre_=True):
    """Ziergeländer: Muster als Fläche mit Durchbrüchen, Holme und Pfosten als Körper. y = Fußhöhe oder Funktion der Lauflänge"""
    f = y if callable(y) else (lambda s: y)
    knick = [float(c) for c in w.c if s0 + 1e-3 < c < s1 - 1e-3]
    n = max(1, int(math.ceil((s1 - s0) / (1.6 if callable(y) or w.glatt else 6.0))))
    S = np.unique(np.round(np.concatenate([np.linspace(s0, s1, n + 1), knick]), 4))
    Y = np.array([f(s) for s in S])
    # Lauflänge auf ganze Felder strecken, damit an beiden Enden ein Stab steht
    k = max(1, round((s1 - s0) / (malerei.GITTER_M / 4))) * (malerei.GITTER_M / 4) / (s1 - s0)
    SS, H = np.repeat(S[:, None], 2, 1), np.tile([0.0, h], (len(S), 1))
    N = np.zeros(SS.shape + (3,))
    N[..., 2] = 1
    vor, g.grp = g.grp, 'glas'                              # diese Gruppe wirft beim Backen keinen Schatten: das Muster ist durchbrochen
    for q in ((0,) if lmlib.GROB else (-.007, .007)):
        V, M = w.map(SS, Y[:, None] + H, np.full(SS.shape, d + q), N)
        g.grid(mat, V, M, np.stack([(SS - s0) * k / malerei.GITTER_M, 1 - H / h], -1), **N0)
    g.grp = vor
    for a, b, br in ((h - .02, h + .025, .030), (.06, .085, .014)) if not lmlib.FLACH else ((h - .05, h + .05, .03),):
        P = [w.xz(s, d) for s in S]
        q = [(p[0], v, p[1]) for p, v in zip(P, Y)]
        L = [w.xz(s, d + br) for s in S]
        R = [w.xz(s, d - br) for s in S]
        vl, vr = np.array([(p[0], v + b, p[1]) for p, v in zip(L, Y)]), np.array([(p[0], v + b, p[1]) for p, v in zip(R, Y)])
        ul, ur = vl - [0, b - a, 0], vr - [0, b - a, 0]
        t = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(np.array(q), axis=0), axis=1))])
        n3 = w.map(S, Y, Y * 0 + d, np.tile([0, 0, 1.0], (len(S), 1)))[1]
        for A, B, nn in ((vl, vr, np.tile([0, 1.0, 0], (len(S), 1))), (ul, vl, n3), (vr, ur, -n3)):
            g.grid(holm, np.stack([A, B], 1), np.stack([nn, nn], 1), np.stack([np.stack([t, t], 1), np.zeros((len(S), 2)) + [0, .05]], -1), **N0)
    if not lmlib.GROB:
        m = max(1, int(round((s1 - s0) / 2.2)))
        for i in range(m + 1):
            s = s0 + (s1 - s0) * i / m
            x, z = w.xz(s, d)
            g.tube(holm, [(x, f(s) - .04, z), (x, f(s) + h, z)], .016, 5, **N0)
    if sperre_:
        for a, b, u, v in zip(S[:-1], S[1:], Y[:-1], Y[1:]):
            p, q = w.xz(a, d), w.xz(b, d)
            K = [(p[0], u, p[1]), (q[0], v, q[1]), (q[0], v + h, q[1]), (p[0], u + h, p[1])]
            g.col += [K[0], K[1], K[2], K[0], K[2], K[3], K[0], K[2], K[1], K[0], K[3], K[2]]


def platte(g, ring, y0, y1, vor=.10, mat='PiStein', unter=False):
    """auskragende Platte mit profilierter Kante; ring geschlossen, zur Elbe hin von links nach rechts. unter = Unterseite schließen"""
    if unter:
        g.poly(mat, [(x, y0, z) for x, z in ring], n=(0, -1, 0), age=.6, ash=0)
    g.sweep(mat, ring, [(-.25, y0), (0, y0), (vor * .4, y0 + (y1 - y0) * .3), (vor * .6, y0 + (y1 - y0) * .55), (vor, y0 + (y1 - y0) * .7), (vor, y1), (vor - .02, y1 + .012), (0, y1 + .012)], closed=True, age=.6, ash=0)


def konsole_(g, w, s, y0, y1, br, aus, mat='PiStein'):
    """Volutenkonsole unter den Balkonen"""
    h = y1 - y0
    P = [(0, y0), (aus * .16, y0 + h * .03), (aus * .26, y0 + h * .16), (aus * .24, y0 + h * .30), (aus * .36, y0 + h * .46), (aus * .62, y0 + h * .56), (aus * .92, y0 + h * .62), (aus, y0 + h * .76), (aus * .96, y0 + h * .92), (aus * .90, y1), (0, y1)]
    if lmlib.GROB:
        P = [P[0], P[4], P[7], P[-1]]
    g.sweep(mat, [(s - br / 2, 0), (s + br / 2, 0)], P, w=w, caps=True, age=.55, ash=0)


def balken(g, mat, w, S, Y, d0, d1, h0, h1, seiten='voih', **k):
    """Balken entlang einer Wand mit schräger Oberkante: Y = Höhe an den Stellen S, d0 < d1 Tiefe, h0 < h1 Lage zur Linie"""
    S, Y = np.asarray(S, float), np.asarray(Y, float)
    k.setdefault('ash', 0)
    n = len(S)
    p = lambda d, h: w.map(S, Y + (h if np.ndim(h) == 0 else np.asarray(h)), np.full(n, float(d)), np.tile([0, 0, 1.0], (n, 1)))
    vo, nv = p(d1, h1)
    vu, _ = p(d1, h0)
    ho, _ = p(d0, h1)
    hu, _ = p(d0, h0)
    t = np.gradient(vo, axis=0)
    no = np.cross(t, nv)
    no /= np.linalg.norm(no, axis=1, keepdims=True)
    no = np.where(no[:, 1:2] < 0, -no, no)
    for f, A, B, N in (('v', vu, vo, nv), ('o', vo, ho, no), ('i', ho, hu, -nv), ('u', hu, vu, -no)):
        if f in seiten:
            q = np.linalg.norm(A - B, axis=1)
            v = np.stack([A[:, 1], B[:, 1]], 1) if f in 'vi' else np.stack([q * 0, q], 1)
            g.grid(mat, np.stack([A, B], 1), np.stack([N, N], 1), np.stack([np.stack([S, S], 1), v], -1), **k)


def spiegeln(g, h):
    """rechte Hälfte an der Mittelachse gespiegelt dazusetzen"""
    M = np.array([-1.0, 1, 1])
    for k, L in h.ch.items():
        ziel = g.ch.setdefault(k, [])
        for V, N, U, C, F in L:
            U = U.copy()
            if k[1] == 'GlasHaus':
                kn = np.floor(U[:, 0].mean() / 64 + .5)
                U[:, 0] += 64.0 * ((kn + 37) % 128 - kn)
            ziel.append((V * M, N * M, U, C.copy(), F))
            g.ch.setdefault(k, ziel)
    for i in range(0, len(h.col), 3):
        a, b, c = h.col[i:i + 3]
        g.col += [(-a[0], a[1], a[2]), (-c[0], c[1], c[2]), (-b[0], b[1], b[2])]
    for i, (nm, p, yaw, s) in enumerate(h.inst):
        g.fig(nm, -p[0], p[1], p[2], -yaw, s, h.figmat.get(i))


def umfaerben(g, tausch, wo):
    """Werkstoffe ganzer Teilflächen tauschen: {alt: neu}, entschieden an Eckpunkten und mittlerer Normale des Teils"""
    for (gr, mat) in [k for k in g.ch if k[1] in tausch]:
        L = g.ch[(gr, mat)]
        ja = [bool(len(t[4])) and wo(t[0], t[1][t[4]].mean((0, 1))) for t in L]
        g.ch.setdefault((gr, tausch[mat]), []).extend(t for t, j in zip(L, ja) if j)
        g.ch[(gr, mat)] = [t for t, j in zip(L, ja) if not j]
    return leere_weg(g)


def leere_weg(g):
    """Einträge ohne Flächen entfernen, das Zusammenfassen vor der Ausgabe verträgt keine leeren Listen"""
    for k in [k for k, L in g.ch.items() if not L]:
        del g.ch[k]
    return g


def parkkupfer(g):
    """Die Parkseite des Bergpalais ist mit Kupfer gedeckt, Seiten und Gartenseite mit Schiefer. Am Mittelbau ist das untere Dach fast schwarz"""
    first = -8.25
    flaeche = lambda V, n: np.ptp(V[:, 0]) > 4 and n[2] > .25 and abs(n[0]) < .2 and V[:, 2].max() > first + 2
    klein = lambda V, n: np.ptp(V[:, 0]) < 4 and V[:, 1].max() < 16.8 and V[:, 2].min() > first + .5 and V[:, 1].min() > 13
    umfaerben(g, {'PiSchiefer': 'PiKupferDunkel'}, lambda V, n: flaeche(V, n) and abs(V[:, 0].mean()) < 5 and V[:, 1].mean() < 16.5)
    return umfaerben(g, {'PiSchiefer': 'PiKupferAlt'}, lambda V, n: flaeche(V, n) or klein(V, n))


def kappen(g, y):
    """Alles unter der Höhe y weglassen, durchgehende Wände enden dort: Das Bergpalais hat kein Elbgeschoss"""
    for k, L in g.ch.items():
        neu = []
        for V, N, U, C, F in L:
            m = V[F][..., 1].max(1) > y + .01
            if m.any():
                V = V.copy()
                V[:, 1] = np.maximum(V[:, 1], y)
                neu.append((V, N, U, C, F[m]))
        g.ch[k] = neu
    return leere_weg(g)


def versetzen(g, dx):
    """Teilmodell entlang der Hausachse verschieben"""
    d = np.array([dx, 0.0, 0.0])
    for k, L in g.ch.items():
        g.ch[k] = [(V + d, N, U, C, F) for V, N, U, C, F in L]
    g.col = [(p[0] + dx, p[1], p[2]) for p in g.col]
    return g


def entdoppeln(g):
    """deckungsgleiche Dreiecke gleicher Blickrichtung entfernen (Kapitellringe, Pfosten an Geländerknicken)"""
    for k, L in g.ch.items():
        P = [V[F] for V, N, U, C, F in L]
        if not P:
            continue
        T = np.round(np.concatenate(P), 4)
        n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
        n = np.sign(np.round(n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12), 2))
        q = np.sort(np.unique(T.reshape(-1, 3), axis=0, return_inverse=True)[1].reshape(-1, 3), axis=1)
        erst = np.zeros(len(T), bool)
        erst[np.unique(np.c_[q, n], axis=0, return_index=True)[1]] = True
        neu, i = [], 0
        for V, N, U, C, F in L:
            m = erst[i:i + len(F)]
            i += len(F)
            if m.any():
                neu.append((V, N, U, C, F if m.all() else F[m]))
        g.ch[k] = neu
    return g


def dazu(g, h):
    """Teilmodell unverändert übernehmen"""
    for k, L in h.ch.items():
        g.ch.setdefault(k, []).extend(L)
    g.col += h.col
    for i, (nm, p, yaw, s) in enumerate(h.inst):
        g.fig(nm, *p, yaw, s, h.figmat.get(i))


def _laterne(g):
    """gusseiserne Laterne, Fuß bei y = 0"""
    m = dict(age=0, ash=0)
    g.lathe('Eisen', (0, 0), [(.13, 0), (.13, .06), (.09, .12), (.10, .30), (.055, .42), (.045, 1.0), (.06, 1.04), (.04, 1.10), (.036, 1.95), (.07, 2.0), (.05, 2.06)], 8, **m)
    if lmlib.FLACH:
        return
    a = [i * math.pi / 3 for i in range(7)]
    for r0, y0, r1, y1, mat in ((.10, 2.08, .19, 2.55, 'Milchglas'), (.23, 2.55, .10, 2.72, 'Eisen'), (.10, 2.72, .03, 2.86, 'Eisen')):
        for i in range(6):
            q = [(r * math.cos(t), y, r * math.sin(t)) for r, y, t in ((r0, y0, a[i]), (r1, y1, a[i]), (r1, y1, a[i + 1]), (r0, y0, a[i + 1]))]
            c = math.pi / 6 + a[i]
            n = np.array([math.cos(c), (r0 - r1) / (y1 - y0), math.sin(c)])
            g.poly(mat, q, n=n / np.linalg.norm(n), **m)
            if mat == 'Milchglas' and not lmlib.GROB:
                g.tube('Eisen', [q[0], q[1]], .010, 3, **m)
    g.lathe('Eisen', (0, 0), [(.05, 2.06), (.115, 2.08), (.0, 2.082)], 6, **m)


def laterne(g, x, y, z):
    setze(g, teil('laterne', _laterne), x, y, z)


def wandteil(g, P, y0, y1, ops=(), mat='PiStein', **k):
    """Wand entlang eines Linienzugs mit Öffnungen in mehreren Geschossen, gibt die Wand zurück"""
    w = Wand(P)
    lochwand(g, w, 0, w.L, y0, y1, list(ops), mat=mat, **k)
    return w


def tuerblatt(g, w, o, d, mat='PiTuer', kaempfer=None):
    """zweiflügelige Tür mit Füllungen unter einem Oberlicht"""
    y1 = kaempfer or o.y1
    g.rect(w, o.a, o.b, o.y0, y1, d, mat, **N0)
    if lmlib.GROB:
        return
    b = o.w / 2
    for i in range(2):
        for u, v in ((.12, .42), (.48, .92)):
            H = y1 - o.y0
            q = [(o.a + b * i + .10, o.y0 + H * u), (o.a + b * i + .10, o.y0 + H * v), (o.a + b * (i + 1) - .10, o.y0 + H * v), (o.a + b * (i + 1) - .10, o.y0 + H * u)]
            g.sweep(mat, q, [(0, d), (0, d + .03), (-.04, d + .03), (-.06, d + .005)], w=w, plane='v', closed=True, **N0)
    g.box(w, o.c - .035, o.c + .035, o.y0, y1, d, d + .05, mat, faces='flr', **N0)
