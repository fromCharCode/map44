"""Gläserne Manufaktur am Straßburger Platz (Henn, 2001): Maße, Lage und gemeinsame Bauglieder für Turm, Flügel, Halle und Platz.

Alle Teile rechnen in denselben Koordinaten: Ursprung an der Ostecke, x entlang der Nordostfront (nach Westen negativ), z entlang der
Südostfront, y = Spielhöhe. an_ort() schiebt ein fertiges Teil in seine eigene Mitte, weil Sichtweiten je Modell gelten.

Grundriss aus dem Stadtmodell. Höhen und Fassadenraster aus einem Luftbild von 2024, dessen Kamera an den Grundriss angepasst wurde;
der Höhenmaßstab hängt an der Traufe des Stadtmodells (27,99) und trifft die belegten 40 m des Turms.
"""
import math
import random
import numpy as np
import lmlib
import modlib
from modlib import *
from synlib import Lage, leibung

ECKE = (1873.51, 664.07)
GRAD = 33.0908
LAGE = Lage(*ECKE, GRAD)

WASSER = 1.32                      # Spiegel des Beckens
DECK = 4.70                        # Belag des Platzes
R_OBEN, R_REIHE = 27.99, 2.665     # Riegel: Oberkante, Höhe einer Glasreihe
B_OBEN, B_REIHE = 24.16, 2.757     # innere Flügel
TIEFE = 12.0                       # Breite des Riegels
TURM, TR = (-82.93, 118.94), 15.07
DACH = 25.70                       # Kante des Hallendachs
REIHEN_R = [R_OBEN - R_REIHE * k for k in range(10, -1, -1)]          # 1,34 bis 27,99
REIHEN_B = [B_OBEN - B_REIHE * k for k in range(8, -1, -1)]           # 2,10 bis 24,16
BODEN_B = [REIHEN_B[1], REIHEN_B[3], REIHEN_B[5]]                     # Fußböden der Flügel: 4,86 10,38 15,89


def info(datei, mitte, **k):
    x, z = LAGE.welt(*mitte)
    return dict(file=datei, x=round(x, 3), y=0.0, z=round(z, 3), yaw=-GRAD, mitte=mitte, **k)


def an_ort(g, mitte):
    o = np.array([mitte[0], 0, mitte[1]])
    for L in g.ch.values():
        for i, (V, N, U, C, F) in enumerate(L):
            L[i] = (V - o, N, U, C, F)
    g.col = [(x - o[0], y, z - o[2]) for x, y, z in g.col]
    g.inst = [(n, (p[0] - o[0], p[1], p[2] - o[2]), a, s) for n, p, a, s in g.inst]
    return g


def lampen_ort(L, mitte):
    return [((x - mitte[0], y, z - mitte[1]), w) for (x, y, z), w in L]


def himmel(w, s=None):
    """Himmelsrichtung einer Wand in Modellachsen, wählt im Glasshader das Gegenüber"""
    _, n = w.at(np.array([w.L / 2 if s is None else s], float))
    x, z = n[0]
    return (SUED if z > 0 else NORD) if abs(z) >= abs(x) else (OST if x > 0 else WEST)


# ---------------------------------------------------------------- Fassaden
def glasfront(g, w, s0, s1, reihen, tm=2.0, mat='GlasKlar', fern='VGlasBlock', rahmen='VRahmen', lb=.045, lt=.07, qb=.10, qt=.12, steg=0.0,
              d=0.0, rand=True, offen=()):
    """Scheibenfront: schmale Lote, kräftige Querriegel auf den Reihenlinien. steg: Gitterrost des Zwischenraums hinter dem Glas.
    offen: (Feld, Reihe) ausgestellter Scheiben"""
    n = max(1, int(round((s1 - s0) / tm)))
    ri = himmel(w, (s0 + s1) / 2)
    if lmlib.GROB:
        g.rect(w, s0, s1, reihen[0], reihen[-1], d, fern, uvo=(-s0, -reihen[0]), age=0, ash=ri / 4 + .05)
        return
    S = [s0 + (s1 - s0) * i / n for i in range(n + 1)]
    for j, (a, b) in enumerate(zip(reihen[:-1], reihen[1:])):
        for i in range(n):
            if (i, j) in offen:
                continue
            g.scheibe_klar(w, S[i] + lb * .3, S[i + 1] - lb * .3, a + qb * .45, b - qb * .45, d, ri, mat)
    for i, s in enumerate(S):
        if not rand and i in (0, n):
            continue
        g.box(w, max(s0, s - lb / 2), min(s1, s + lb / 2), reihen[0], reihen[-1], d - lt, d + .010, rahmen, faces='flr', **N0)
    for y in reihen:
        g.box(w, s0, s1, max(reihen[0], y - qb / 2), min(reihen[-1], y + qb / 2), d - qt, d + .028, rahmen, faces='ftb', **N0)
    if steg:
        for y in reihen[1:-1]:
            wangen(g, w, s0, s1, y - .05, y, d - qt - steg, d - qt, 'VRost', 'tb', **N0)
            g.rect(w, s0, s1, y - .05, y, d - qt - steg, 'VRost', **N0)


def rasten(a, b, weite):
    n = max(1, int(round(abs(b - a) / weite)))
    return [a + (b - a) * i / n for i in range(n + 1)]


def boden(g, x0, x1, z0, z1, y, dick=.35, mat='VIBoden', unter='VIDecke', rand='VRahmen', weite=3.0):
    """Geschossdecke mit Unterseite und Stirnen"""
    flaeche(g, mat, x0, x1, z0, z1, y, True, weite)
    flaeche(g, unter, x0, x1, z0, z1, y - dick, False, weite)
    if lmlib.GROB:
        return
    for w in (Wand([(x0, z1), (x1, z1)]), Wand([(x0, z0), (x0, z1)]), Wand([(x1, z0), (x0, z0)]), Wand([(x1, z1), (x1, z0)])):
        g.rect(w, 0, w.L, y - dick, y, 0, rand, **N0)


def balken(g, a, b, br, h, mat='VIStahl', unten=True, oben=False):
    """waagerechter oder geneigter Träger mit Rechteckquerschnitt von a nach b (Raumpunkte auf der Oberkante)"""
    a, b = np.array(a, float), np.array(b, float)
    L = math.hypot(b[0] - a[0], b[2] - a[2])
    if lmlib.GROB and max(br, h) < lmlib.GROB * 2.5:
        return
    if L < .05:
        return
    w = Wand([(a[0], a[2]), (b[0], b[2])])
    S = np.array([[0, 0], [L, L]], float)
    Y = np.array([[a[1] - h, a[1]], [b[1] - h, b[1]]])
    uv = np.stack([S, Y], -1)
    for q in (-1.0, 1.0):
        V, N = w.map(S, Y, np.full((2, 2), q * br / 2), np.tile([0, 0, q], (2, 2, 1)))
        g.grid(mat, V, N, uv, **N0)
    for an, y, n in ((unten, 0, -1.0), (oben, 1, 1.0)):
        if an:
            V, N = w.map(S, np.stack([Y[:, y], Y[:, y]], 1), np.tile([-br / 2, br / 2], (2, 1)), np.tile([0, n, 0], (2, 2, 1)))
            g.grid(mat, V, N, uv, **N0)


def stuetze(g, x, z, r, y0, y1, mat='VWeiss', segs=14):
    n = max(1, int((y1 - y0) / 3.0))
    g.lathe(mat, (x, z), [(r, y) for y in np.linspace(y0, y1, n + 1)], segs, **N0)


def stange(g, a, b, r, mat='VStahl', segs=5):
    g.tube(mat, [a, b], r, segs, **N0)


def leuchtband(g, x0, x1, z, y, br=.16, laengs='x', mat='VILicht'):
    """Lichtleiste unter der Decke"""
    if laengs == 'x':
        flaeche(g, mat, x0, x1, z - br / 2, z + br / 2, y, False, 99)
    else:
        flaeche(g, mat, z - br / 2, z + br / 2, x0, x1, y, False, 99)


def stabgelaender(g, w, s0, s1, y0, d=0.0, h=1.05, reihen=5, pf=1.6, mat='VGel', hoehen=None):
    """Brüstung des Platzes und der Brücken: Pfosten aus Flachstahl, waagerechte Stäbe, runder Handlauf.
    hoehen(s): Höhe des Belags, sonst y0"""
    f = hoehen or (lambda s: y0)
    n = max(1, int(round((s1 - s0) / pf)))
    S = [s0 + (s1 - s0) * i / n for i in range(n + 1)]
    def ort(s, y, q=0.0):
        x, z = w.xz(s, d + q)
        return (x, y, z)
    if lmlib.FLACH:
        return
    if lmlib.GROB:
        for a, b in zip(S[::4], S[4::4] + ([S[-1]] if (len(S) - 1) % 4 else [])):
            balken(g, ort(a, f(a) + h), ort(b, f(b) + h), .06, .5, mat, unten=False)
        return
    g.tube(mat, [ort(s, f(s) + h) for s in S], .024, 6, **N0)
    for s in S:
        g.box(w, s - .008, s + .008, f(s) - .10, f(s) + h - .02, d - .035, d + .035, mat, faces='flr', **N0)
        wangen(g, w, s - .008, s + .008, f(s) - .10, f(s) + h - .02, d - .035, d + .035, mat, 'lr', **N0)
    vor, g.grp = g.grp, 'nah'
    for k in range(reihen):
        y = .14 + (h - .26) * k / (reihen - 1)
        g.tube(mat, [ort(s, f(s) + y, -.045) for s in S], .010, 4, **N0)
    g.grp = vor


# ---------------------------------------------------------------- Neuwagen
# Querschnitte von vorn nach hinten: Länge, halbe Breite, Unterkante, Gürtellinie, halbe Dachbreite, Höhe am Rand, Höhe in der Mitte.
# Neutrale Formen: ein kompakter Wagen mit Steilheck und eine Limousine
_KOMPAKT = [(-2.12, .66, .26, .60, .60, .60, .62), (-2.00, .82, .20, .70, .66, .72, .74), (-1.40, .90, .18, .84, .74, .88, .92), (-.98, .90, .18, .93, .72, .98, 1.01),
            (-.10, .90, .18, .96, .57, 1.46, 1.50), (.80, .90, .18, .98, .57, 1.48, 1.53), (1.55, .89, .20, 1.00, .56, 1.38, 1.42), (2.00, .82, .24, .98, .64, 1.00, 1.03), (2.12, .72, .30, .82, .62, .84, .85)]
_LIMOUSINE = [(-2.42, .68, .26, .58, .60, .60, .62), (-2.28, .84, .20, .68, .68, .70, .73), (-1.45, .92, .18, .82, .76, .86, .90), (-.95, .92, .18, .90, .74, .94, .97),
              (-.10, .92, .18, .93, .56, 1.38, 1.42), (.85, .92, .18, .95, .55, 1.39, 1.43), (1.62, .91, .20, .98, .66, 1.02, 1.04), (2.28, .86, .22, .96, .68, .98, 1.00), (2.42, .74, .30, .80, .62, .82, .84)]
FORMEN = (_KOMPAKT, _LIMOUSINE)
_FERTIG = {}
# Teile des Wagens im Kanal G (moderne_wagen.gdshader)
LACK, SCHEIBE, REIFEN, SCHEINWERFER, RUECKLICHT, FELGE = 0.0, .2, .4, .6, .8, 1.0


def _karosse(form, grob):
    """-> Liste (V, N, F, Teil) in Wagenkoordinaten: x nach hinten, z quer, Räder auf y = 0"""
    Q = FORMEN[form]
    if grob:
        Q = [Q[i] for i in (0, 3, 4, 6, 8)]
    P = []
    for x, b, u, gue, bd, hr, hm in Q:
        halb = [(b * .94, u), (b, (u + gue) / 2), (b * .97, gue), (bd, hr), (0, hm)]
        P.append([(x, y, z) for z, y in halb] + [(x, y, -z) for z, y in halb[-2::-1]])
    P = np.array(P, float)
    n, m = P.shape[:2]
    fl = {}
    for i in range(n - 1):
        for j in range(m - 1):
            oben = j in (2, 5)                                 # zwischen Gürtel und Dach
            dach = j in (3, 4)
            steil = abs(P[i, 4, 1] - P[i + 1, 4, 1]) > (.42 if grob else .28)     # Front- und Heckscheibe
            hoch = min(P[i, 3, 1], P[i + 1, 3, 1]) - P[i, 2, 1] > .2
            t = SCHEIBE if (oben and (hoch or steil)) or (dach and steil) else LACK
            fl.setdefault(t, []).append([(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)])
    T = []
    # weiche Normalen über die ganze Haut, damit die Bleche nicht facettiert spiegeln
    Nn = np.zeros_like(P)
    for L in fl.values():
        for q in L:
            a, b, c, d = (P[k] for k in q)
            nr = np.cross(c - a, d - b)
            for k in q:
                Nn[k] += nr
    Nn /= np.linalg.norm(Nn, axis=-1, keepdims=True) + 1e-9
    mitte = np.array([0, .7, 0])
    for t, L in fl.items():
        V, N, F = [], [], []
        for q in L:
            o = len(V)
            V += [P[k] for k in q]
            N += [Nn[k] if (Nn[k] @ (P[k] - mitte)) > 0 else -Nn[k] for k in q]
            F += [(o, o + 1, o + 2), (o, o + 2, o + 3)]
        T.append((np.array(V), np.array(N), np.array(F), t))
    for i, nx in ((0, -1.0), (n - 1, 1.0)):                    # Bug und Heck
        V = P[i]
        c = V.mean(0)
        T.append((np.vstack([V, c]), np.tile([nx, 0, 0], (m + 1, 1)), np.array([(k, (k + 1) % m, m) for k in range(m)]), LACK))
    if grob:
        return T
    x0, x1 = Q[0][0], Q[-1][0]

    def feld(x, z0, z1, y0, y1, t, nx, tief=0.0):
        s = -1 if nx < 0 else 1                                # tief: das äußere Ende liegt weiter zurück
        for q in ((1, -1) if z0 > 0 else (1,)):
            a, b = x + s * .012, x + s * (.012 - tief)
            V = np.array([(a, y0, q * z0), (b, y0, q * z1), (b, y1, q * z1), (a, y1, q * z0)], float)
            T.append((V, np.tile([nx, .15, 0], (4, 1)), np.array([(0, 1, 2), (0, 2, 3)]), t))
    feld(x0, .30, .62, .48, .59, SCHEINWERFER, -1.0, .0)
    feld(x0, -.50, .50, .29, .42, REIFEN, -1.0)
    feld(x1, .34, .68, .66, .79, RUECKLICHT, 1.0, .0)
    feld(x1, -.26, .26, .52, .63, FELGE, 1.0)
    a = np.linspace(0, 2 * math.pi, 11)[:-1]
    for x in (x0 + .80, x1 - .82):
        for q in (-1, 1):
            z = q * .905
            for r, t, dz in ((.325, REIFEN, .012), (.215, FELGE, .020)):
                V = np.array([(x + r * math.cos(k), .325 + r * math.sin(k), z + q * dz) for k in a] + [(x, .325, z + q * (dz - .015))])
                T.append((V, np.tile([0, 0, float(q)], (11, 1)), np.array([(k, (k + 1) % 10, 10) for k in range(10)]), t))
            k0 = np.linspace(-math.pi, 0, 6)                   # Lauffläche unten
            V = np.array([(x + .325 * math.cos(k), .325 + .325 * math.sin(k), z + q * dz) for k in k0 for dz in (.012, -.2)])
            N = np.array([(math.cos(k), math.sin(k), 0) for k in k0 for _ in (0, 1)])
            T.append((V, N, np.array([t for k in range(5) for t in ((2 * k, 2 * k + 2, 2 * k + 3), (2 * k, 2 * k + 3, 2 * k + 1))]), REIFEN))
    return T


# Farben 0 weiß, 1 silber, 2 grau, 3 anthrazit, 4 schwarz, 5 blau, 6 türkisblau, 7 rot; Anteile nach dem Luftbild
FARBEN = [0] * 6 + [1] * 5 + [2] * 7 + [3] * 6 + [4] * 6 + [5] * 2 + [6] + [7]


def wagen(g, x, y, z, blick, farbe, form=0):
    """Neuwagen, Bug in Richtung blick (Bogenmaß im Grundriss, 0 = +x, pi/2 = +z)"""
    k = (form, bool(lmlib.GROB))
    if k not in _FERTIG:
        _FERTIG[k] = _karosse(*k)
    c, s = -math.cos(blick), -math.sin(blick)                  # Wagenachse x zeigt nach hinten
    R = np.array([[c, 0, s], [0, 1.0, 0], [-s, 0, c]])         # Zeilen: Bilder der Wagenachsen
    for V, N, F, t in _FERTIG[k]:
        g.add('VWagen', V @ R + [x, y, z], N @ R, V[:, [0, 1]], F, age=farbe / 8 + .06, ash=t)
