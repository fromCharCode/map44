"""Reisezug des Regionalverkehrs, wie er seit den Neunzigern in Dresden hält: Doppelstockwagen, Steuerwagen und Ellok in Rot.

Maße nach den Datenblättern der Gattungen (Wagen 26,80 m über Puffer, 2,78 m breit, 4,63 m hoch; Lok 18,90 m, 2,98 m breit). Keine
Firmenzeichen. Die Fenster sitzen bündig in der Wand, deshalb liegen sie als dünne Scheiben davor statt in Öffnungen.
"""
import math

import numpy as np
import lmlib
from bahnlib import *

KX = 13.10                      # halbe Kastenlänge
KY, KZ = [.36, .72, 2.95, 3.95], [1.30, 1.392, 1.392, 1.225]
DACH = [(1.225, 3.95), (1.13, 4.16), (.94, 4.36), (.66, 4.51), (.34, 4.60), (0, 4.63)]


def breite(y):
    return np.interp(y, KY, KZ)


def bruestung(x):
    return 0.0


def scheibe(h, w, s0, s1, y0, y1, d=.010):
    """bündiges Fenster mit dunklem Rand"""
    if not lmlib.GROB:
        h.rect(w, s0 - .05, s1 + .05, y0 - .05, y1 + .05, d - .005, 'ZugGummi', **N0)
    h.rect(w, s0, s1, y0, y1, d, 'ZugFenster', dy=.5, **N0)
    if lmlib.GROB or s1 - s0 < 1.2:
        return
    # Hinter der Scheibe: Sitzlehnen und das Leuchtenband an der Decke, sonst stünde der Zug leer und dunkel da
    for a in (.10, .92):
        h.rect(w, s0 + a, s0 + a + .52, y0, y0 + .27, d + .002, 'ZugSitz', **N0)
    h.rect(w, s0 + .04, s1 - .04, y1 - .15, y1 - .10, d + .002, 'ZugInnen', **N0)


def drehgestell(g, x, r=.46, a=1.25):
    for q in (-1, 1):
        achse(g, x + a * q, r, z=.80, mat='ZugRad', reif='ZugRad', segs=24)
    for q in (-1, 1):
        klotz(g, 'ZugDreh', x - a - .55, x + a + .55, .46, .66, *sorted((q * .93, q * 1.07)))
        klotz(g, 'ZugDreh', x - .42, x + .42, .34, .60, *sorted((q * .93, q * 1.12)))
        for p in (-a, a):
            klotz(g, 'ZugDreh', x + p - .17, x + p + .17, .30, .62, *sorted((q * .94, q * 1.15)))
            if not lmlib.GROB:
                dreh = Wand([(x + p - 1, q * 1.15), (x + p + 1, q * 1.15)]) if q > 0 else Wand([(x + p + 1, q * 1.15), (x + p - 1, q * 1.15)])
                g.scheibe(dreh, 1.0, r, [(.11, 0), (.10, .03), (0, .035)], 12, 'ZugDreh', **N0)
        if not lmlib.GROB:
            for p in (-.26, .26):
                g.lathe('ZugDreh', (x + p, q * 1.02), [(.10, .58), (.10, .86)], 10, **N0)
    klotz(g, 'ZugDreh', x - .35, x + .35, .42, .80, -.95, .95)


def tuer(h, w, s, br=1.86, y0=.50, y1=2.44):
    """zweiflügelige Schwenkschiebetür, hell abgesetzt"""
    h.rect(w, s - br / 2 - .05, s + br / 2 + .05, y0, y1 + .05, .006, 'ZugGummi', **N0)
    for a, b in ((-br / 2, -.012), (.012, br / 2)):
        h.rect(w, s + a, s + b, y0 + .02, y1, .014, 'ZugTuer', dy=.7, **N0)
        m = (a + b) / 2
        h.rect(w, s + m - .27, s + m + .27, 1.02, 2.24, .020, 'ZugFenster', **N0)
    if not lmlib.GROB:
        h.rect(w, s - .10, s - .04, 1.30, 1.42, .022, 'ZugGelb', **N0)


def wagen(steuer=False):
    """Doppelstockwagen; beim Steuerwagen liegt der Führerstand bei +x"""
    g, h = Geo(), Geo()
    kopf = 11.35 if steuer else KX
    for q in (1, -1):
        w = seite(-KX, KX, 1.392, q)
        S = (lambda x: x + KX) if q > 0 else (lambda x: KX - x)
        a, b = sorted((S(-KX), S(kopf)))
        for y0, y1, m in ((.36, .72, 'ZugGrau'), (.72, 1.7, 'ZugRot'), (1.7, 2.62, 'ZugRot'), (2.62, 2.95, 'ZugRot'), (2.95, 3.95, 'ZugRot')):
            n = 12 if not lmlib.GROB else 1
            felder = [(a + (b - a) * i / n, a + (b - a) * (i + 1) / n) for i in range(n)]
            if m == 'ZugGrau':                        # über den Drehgestellen endet die Schürze höher
                felder = [tuple(sorted((S(p), S(q_)))) for p, q_ in ((-KX, -12.0), (-7.95, -2.6), (-2.6, 2.6), (2.6, 7.95)) + (() if steuer else ((12.0, KX),))]
            for p, q_ in felder:
                h.rect(w, p, q_, y0, y1, 0, m, **N0)
        for x in [-4.95, -2.97, -.99, .99, 2.97, 4.95]:
            s = S(x)
            scheibe(h, w, s - .78, s + .78, 1.10, 1.92)
        for i in range(-4, 5):
            s = S(i * 1.98)
            scheibe(h, w, s - .78, s + .78, 3.00, 3.74)
        for x in (-11.5, -9.75) + (() if steuer else (9.75, 11.5)):
            s = S(x)
            scheibe(h, w, s - .66, s + .66, 1.72, 2.50)
        for x in (-7.15, 7.15):
            tuer(h, w, S(x))
        if steuer:
            s = S(10.6)
            scheibe(h, w, s - .40, s + .40, 1.95, 2.65)
        # Zielanzeige neben der Tür
        s = S(-5.95 if q > 0 else 5.95)
        h.rect(w, s - .10, s + .10, 2.05, 2.35, .010, 'ZugFenster', **N0)
    verformt(g, h, breite)
    haut(g, 'ZugDach', DACH + [(-z, y) for z, y in DACH[-2::-1]], -KX, kopf, 2.2)
    for x in (-9.5, -4, 4, 9.0):
        klotz(g, 'ZugDach', x - .9, x + .9, 4.55, 4.70, -.55, .55)
    # Boden zwischen den Drehgestellen, dort liegt der untere Gang tief zwischen den Rädern
    klotz(g, 'ZugDreh', -8.0, 8.0, .24, .38, -1.27, 1.27)
    haut(g, 'ZugDreh', [(1.36, .73), (-1.36, .73)], -KX, kopf)
    for x in (-10.0, 10.0):
        drehgestell(g, x)
    for q in (-1, 1) if not steuer else (-1,):
        stirn = [(1.30, .36), (1.392, .72), (1.392, 2.95), (1.225, 3.95)] + DACH[1:]
        P = stirn + [(-z, y) for z, y in stirn[-2::-1]]
        g.poly('ZugRot', [(KX * q, y, z) for z, y in P], n=(q, 0, 0), **N0)
        for z0, z1, y0, y1 in ((-.62, -.46, 1.0, 3.2), (.46, .62, 1.0, 3.2), (-.62, .62, 3.05, 3.22)):
            klotz(g, 'ZugGummi', *sorted((KX * q, (KX + .28) * q)), y0, y1, z0, z1)
        klotz(g, 'ZugGummi', *sorted((KX * q, (KX + .02) * q)), 1.0, 3.1, -.5, .5)
        puffer(g, (KX - .28) * q, q=q, mat='ZugDreh', stirn='ZugRad')
    if steuer:
        nase(g, kopf, [(.36, 13.18, 1.24), (.95, 13.36, 1.30), (1.70, 13.30, 1.33), (2.05, 13.18, 1.33), (3.10, 12.62, 1.28), (3.55, 12.28, 1.20), (4.05, 11.85, .98), (4.40, 11.52, .62), (4.63, 11.35, .02)],
             lambda y: (float(breite(y)) if y <= 3.95 else float(np.interp(y, [p[1] for p in DACH], [p[0] for p in DACH]))), 2.02, 3.14, 'ZugRot')
        puffer(g, 12.95, q=1, mat='ZugDreh', stirn='ZugRad')
        kupplung(g, 13.3, 1, mat='ZugDreh')
    return g


def nase(g, x0, P, f, ys, yo, mat, streifen=None, q=1):
    """Führerstandskopf aus Höhenlinien [(y, x vorn, halbe Breite vorn)]; zwischen ys und yo liegt die Frontscheibe. f: Breite bei x0"""
    def zug(y, xv, zv):
        # Grundriss einer Höhenlinie: von der Seitenwand über die gerundete Ecke zur Front
        z0 = f(y)
        r = min(.42, max(.05, (xv - x0) * .55), zv * .8 + .02)
        L = [(x0, z0), (xv - r, zv + (z0 - zv) * .25)]
        for t in (30, 60):
            a = math.radians(t)
            L.append((xv - r + r * math.sin(a) * .98, zv - r * (1 - math.cos(a))))
        L.append((xv, max(0.0, zv - r)))
        L.append((xv + .05 * min(1.0, zv), 0.0))
        return L
    Z = [zug(*p) for p in P]
    for i in range(len(P) - 1):
        A, B = Z[i], Z[i + 1]
        ya, yb = P[i][0], P[i + 1][0]
        front = ys <= (ya + yb) / 2 <= yo
        for j in range(len(A) - 1):
            m = 'ZugFenster' if front and j >= 2 else mat
            for sg in (1, -1):
                p = [(q * A[j][0], ya, sg * A[j][1]), (q * A[j + 1][0], ya, sg * A[j + 1][1]), (q * B[j + 1][0], yb, sg * B[j + 1][1]), (q * B[j][0], yb, sg * B[j][1])]
                n = np.cross(np.subtract(p[1], p[0]), np.subtract(p[3], p[0])) + np.cross(np.subtract(p[2], p[1]), np.subtract(p[2], p[3])) * -1
                n = n / (np.linalg.norm(n) + 1e-9)
                mitte = np.mean(p, 0) - np.array([q * (x0 - 1), 2.0, 0])
                if n @ mitte < 0:
                    n = -n
                V = np.array(p)
                g.add(m, V, np.repeat(n[None], 4, 0), V[:, [2, 1]], [[0, 1, 2], [0, 2, 3]], **N0)
    y, xv, zv = P[1]
    if lmlib.GROB:
        return
    # Lampen, Schürze, Scheibenwischer
    for sg in (1, -1):
        w = Wand([(q * (xv - .02), sg * .80 + q), (q * (xv - .02), sg * .80 - q)])
        g.scheibe(w, 1.0, 1.56, [(.115, 0), (.115, .05), (.095, .055)], 14, 'ZugGummi', **N0)
        g.scheibe(w, 1.0, 1.56, [(.095, .052), (0, .060)], 14, 'ZugLicht', **N0)
        g.tube('ZugGummi', [(q * (xv - .02), ys + .06, sg * .12), (q * (xv - .30), ys + .62, sg * .42)], .012, 4, **N0)
    klotz(g, 'ZugDreh', *sorted((q * (xv - .55), q * (xv - .05))), .16, .40, -1.18, 1.18)


def lok():
    """vierachsige Drehstromlok mit zwei Führerständen"""
    g, h = Geo(), Geo()
    X, B = 7.55, 1.49
    f = lambda y: np.interp(y, [.90, 1.10, 2.75, 3.62], [1.45, 1.49, 1.49, 1.30])
    for q in (1, -1):
        w = seite(-X, X, 1.49, q)
        for y0, y1, m in ((.90, 1.10, 'ZugGrau'), (1.10, 2.10, 'ZugRot'), (2.10, 2.75, 'ZugRot'), (2.75, 3.62, 'ZugRot')):
            for i in range(6):
                h.rect(w, i * X / 3, (i + 1) * X / 3, y0, y1, 0, m, **N0)
        for i in range(5):                                      # Lüftergitter in der Dachschräge
            s = 2.35 + i * 2.25
            h.rect(w, s, s + 1.95, 2.86, 3.42, .012, 'ZugGitter', **N0)
            if not lmlib.GROB:
                for j in range(6):
                    h.box(w, s + .02, s + 1.93, 2.90 + j * .085, 2.93 + j * .085, .012, .035, 'ZugDach', faces='tb', **N0)
        for x in (-6.55, 6.55):
            s = x + X
            h.rect(w, s - .36, s + .36, 1.12, 2.80, .010, 'ZugGummi', **N0)
            h.rect(w, s - .33, s + .33, 1.14, 2.77, .016, 'ZugRot', dy=.8, **N0)
            h.rect(w, s - .24, s + .24, 2.02, 2.62, .022, 'ZugFenster', **N0)
            if not lmlib.GROB:
                for d in (-.44, .44):
                    x1 = s + d
                    P, N_ = w.map(np.array([x1, x1]), np.array([1.0, 2.6]), np.array([.07, .07])), None
                    h.tube('ZugRad', [tuple(P[0]), tuple(P[1])], .014, 5, **N0)
                for j in range(3):
                    h.box(w, s - .22, s + .22, .42 + j * .24, .45 + j * .24, -.10, .06, 'ZugDreh', **N0)
    verformt(g, h, f)
    D = [(1.30, 3.62), (1.12, 3.78), (.80, 3.88), (.40, 3.93), (0, 3.94)]
    haut(g, 'ZugDach', D + [(-z, y) for z, y in D[-2::-1]], -X, X)
    fb = lambda y: float(f(y)) if y <= 3.62 else float(np.interp(y, [p[1] for p in D], [p[0] for p in D]))
    for q in (1, -1):
        nase(g, X, [(.90, 8.92, 1.30), (1.45, 9.00, 1.36), (1.95, 8.95, 1.38), (2.12, 8.86, 1.38), (3.05, 8.36, 1.30), (3.35, 8.16, 1.20), (3.70, 7.86, .96), (3.94, 7.56, .30)], fb, 2.05, 3.10, 'ZugRot', q=q)
        puffer(g, 8.75 * q, q=q, mat='ZugDreh', stirn='ZugRad')
        kupplung(g, 8.95 * q, q, mat='ZugDreh')
        drehgestell(g, 5.2 * q, r=.625, a=1.30)
        klotz(g, 'ZugDreh', *sorted((8.2 * q, 8.75 * q)), .38, .92, -1.05, 1.05)
        # Einholmstromabnehmer, gesenkt
        for z in (-.55, .55):
            klotz(g, 'ZugRad', 4.2 * q - .7, 4.2 * q + .7, 4.12, 4.17, z - .03, z + .03)
            for x in (-.6, .6):
                g.lathe('ZugGummi', (4.2 * q + x, z), [(.07, 3.88), (.05, 4.0), (.07, 4.05), (.04, 4.14)], 8, **N0)
        g.tube('ZugRad', [(4.9 * q, 4.20, 0), (3.2 * q, 4.32, 0), (4.7 * q, 4.42, 0)], .035, 6, **N0)
        for x in (4.62, 4.80):
            g.tube('ZugRad', [(x * q, 4.36, -.80), (x * q, 4.45, -.60), (x * q, 4.45, .60), (x * q, 4.36, .80)], .022, 5, **N0)
    haut(g, 'ZugDreh', [(1.44, .91), (-1.44, .91)], -8.5, 8.5)
    klotz(g, 'ZugDreh', -2.6, 2.6, .36, .92, -1.30, 1.30)
    klotz(g, 'ZugDach', -2.4, 2.4, 3.90, 4.08, -.75, .75)
    for x in (-1.4, 0, 1.4):
        g.lathe('ZugGitter', (x, 0), [(.48, 4.08), (.48, 4.13), (.42, 4.14), (0, 4.10)], 20, **N0)
    return g
