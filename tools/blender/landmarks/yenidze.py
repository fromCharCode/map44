"""Yenidze, Tabakfabrik von Martin Hammitzsch 1909 in Moscheeform. Grundriss, Trauf- und Kuppelhöhen nach LoD2, Achsen nach Fotos.

Helle Kunststeinwände mit roten Bändern, grüne Ziegelmansarde mit Zinnenkranz, Glaskuppel mit Schriftring, Schornstein als Minarett.
Höhen über Pflaster (Weißeritzstraße -2,5). x läuft entlang der Straße, die Kuppel steht über dem Ursprung.
"""
import math
import random

import lmlib
import numpy as np
from lmlib import *

INFO = {"file": "yenidze.glb", "x": -226.2, "z": -965.2, "yaw": 55.7, "zelle": 40.0,
        "notes": "Yenidze: Grundriss und Höhen nach LoD2, Fassaden nach Fotos; Kuppel mit eigener Zeichnung (bilder.py)."}
ST, RO, FL = 'YeStein', 'YeRot', 'YeFliese'
K = dict(ash=0)
Z = random.Random(1909)

# Umriss: hinten nach +x, rechts nach -z, vorn nach -x, links zurück
RING = [(-56.7, 13.6), (-36.8, 17.6), (-35.5, 11.4), (-33.6, 10.1), (20.4, 10.0), (20.3, -10.0), (-47.8, -10.0), (-52.6, -5.8)]
# Geschosse: Name, unten, oben (lichte Fensterhöhe), Streifen von .. bis
HOCH = [(.1, 1.2, -1.5, 1.9), (2.9, 5.9, 1.9, 6.7), (7.4, 9.9, 6.7, 10.6), (11.3, 13.8, 10.6, 14.6), (15.4, 17.9, 14.6, 18.7), (19.4, 21.9, 18.7, 22.6), (23.3, 26.0, 22.6, 28.4)]
TIEF = [(.1, 1.2, -1.5, 1.9), (2.9, 5.9, 1.9, 6.7), (7.6, 10.7, 6.7, 11.2), (11.7, 14.7, 11.2, 15.3), (15.9, 18.8, 15.3, 19.6), (20.3, 22.5, 19.6, 23.5)]


GESCHOSS = [0]                 # wird in feld gesetzt: 0 Keller, 1 Erdgeschoss


def fenst(g, w, c, b, y0, y1, bogen, d=0.0, sp=2):
    """Fenster mit weißem Rahmen; Bögen tragen ein rotes Band, im Erdgeschoss liegt ein scheitrechter Bogen aus roten und hellen Keilen darüber,
    die rechteckigen Fenster der Obergeschosse sind schlicht. Breite Fenster haben oben eine enger geteilte Reihe"""
    lit = 'GlassLit' if Z.random() < .13 else 'Glass'
    ob = not bogen and b > 1.5 and GESCHOSS[0] > 0 and not lmlib.FLACH
    if bogen:
        r = b * .62
        o = Op(c, b, y0, y1 - r, 'kiel', r, n=8 if b < 1.3 else 12)
    else:
        o = Op(c, b, y0, y1)
    g.fenster(w, o, .32, d=d, frame=[(.10, 0), (.08, .05), (0, .05)], mat=ST, glas=lit, cols=sp, rows=1 if ob else 3, bar=.05, rahmen=.09, holz='FrameWhite', age=.3, ash=0)
    if ob:
        yk, zz = y0 + (y1 - y0) * .72, d - .30
        g.box(w, o.a, o.b, yk - .06, yk + .06, zz, zz + .05, 'FrameWhite', faces='ftb', age=0, ash=0)
        for i in range(1, 2 * sp):
            if i % 2:
                x = o.a + b * i / (2 * sp)
                g.box(w, x - .02, x + .02, yk + .06, y1 - .08, zz, zz + .035, 'FrameWhite', faces='flr', age=0, ash=0)
    if bogen:
        s = o.ss()
        pth = [(o.a, o.y1 - .35)] + [(float(a), float(h)) for a, h in zip(s, o.hi(s))] + [(o.b, o.y1 - .35)]
        g.sweep(RO, pth, [(.34, 0), (.34, .075), (.10, .075), (.10, 0)], w=w, plane='v', caps=True, base=d, age=.35, ash=0)
    elif GESCHOSS[0] == 1:
        n = 7 if b > 1.5 else 5
        q = np.linspace(-b / 2 - .24, b / 2 + .24, n + 1)
        for i in range(0, n, 2):
            P = [(c + q[i] * .92, y1 + .07), (c + q[i + 1] * .92, y1 + .07), (c + q[i + 1], 6.50), (c + q[i], 6.50)]
            V, N = w.map(np.array([p[0] for p in P]), np.array([p[1] for p in P]), np.full(4, d + .012), np.repeat([[0, 0, 1.0]], 4, 0))
            g.poly(RO, V, n=N[0], age=.3, ash=0)
    elif GESCHOSS[0] == 0:
        g.sweep(RO, [(o.a - .06, y1 + .10), (o.b + .06, y1 + .10)], [(.26, 0), (.26, .05), (0, .05), (0, 0)], w=w, plane='v', caps=True, base=d, age=.35, ash=0)
    g.box(w, c - b / 2 - .10, c + b / 2 + .10, y0 - .16, y0, d, d + .10, mat=ST, c=.02, age=.4, ash=0)
    return o


def gruppe(g, w, m, n, b, luft, y0, y1, bogen, d=0.0, sp=2):
    """n Fenster nebeneinander, dazwischen Säulchen"""
    R = []
    for i in range(n):
        R.append(fenst(g, w, m + (i - (n - 1) / 2) * (b + luft), b, y0, y1, bogen, d, sp))
    if n > 1 and bogen and luft < .5:
        for i in range(n - 1):
            s = m + (i - (n - 2) / 2) * (b + luft)
            g.column((s, d + .02), .10, y0, y1 - b * .62 + .05, w=w, mat=ST, hb=.12, hc=.22, segs=8, cap=False, age=.3, ash=0)
    return R


def feld(g, w, s0, s1, art, G, ob=None, d=0.0, streif=0.0, von=0):
    """Fassadenabschnitt über alle Geschosse. art: dreier3 (Kuppelbau), breit<n>, gross3, paar, drei, einer; streif = Breite der gebänderten Ränder, von = erstes gebautes Geschoss"""
    m, b = (s0 + s1) / 2, s1 - s0
    n = len(G)
    for i, (y0, y1, u, o) in enumerate(G):
        if i < von:
            continue
        GESCHOSS[0] = i
        ops = []
        kel, erd, letzt = i == 0, i == 1, i == n - 1
        if art == 'dreier3':
            for k in (-1, 0, 1):
                c = m + k * b / 3.05
                if kel:
                    ops += [fenst(g, w, c, 1.9, y0, y1, False, d, 4)]
                elif erd:
                    ops += gruppe(g, w, c, 2, 1.75, .35, y0, y1, False, d, 3)
                else:
                    ops += gruppe(g, w, c, 3, 1.18, .30, y0, y1, i > 2, d)
        elif art.startswith('breit'):
            k = int(art[5:])
            for j in range(k):
                c = m + (j - (k - 1) / 2) * b / k
                if letzt:
                    ops += gruppe(g, w, c, 2, 1.0, .28, y0, y1, True, d)
                else:
                    ops += [fenst(g, w, c, 2.0, y0, y1, False, d, 3)]
        elif art == 'gross3':
            for j in (-1, 0, 1):
                c = m + j * b / 3.15
                if letzt:
                    ops += gruppe(g, w, c, 2, .92, .30, y0, y1, True, d)
                elif kel:
                    ops += [fenst(g, w, c, 1.4, y0, y1, False, d, 3)]
                elif erd:
                    ops += [fenst(g, w, c, 1.7, y0, y1, False, d, 3)]
                else:
                    ops += [fenst(g, w, c, 1.85, y0, y1, True, d, 3)]
        else:
            k = {'einer': 1, 'paar': 2, 'drei': 3}[art]
            if kel:
                ops += [fenst(g, w, m, min(1.8, b * .5), y0, y1, False, d, 3)]
            else:
                ops += gruppe(g, w, m, k, .95 if k < 3 else .82, .26, y0, y1, i > 2, d)
        # Sockelgeschoss durchgehend gebändert, darüber glatte Flächen mit gebänderten Rändern
        q = min(o.a for o in ops) - .25 - s0
        str_ = streif if 0 < streif < q else 0
        g.panel(w, s0 + str_, s1 - str_, u, o, ops, d, ST, age=.34 if i > 1 else .42, ash=1.0 if i < 2 else 0.0)
        if str_:
            for a, e in ((s0, s0 + str_), (s1 - str_, s1)):
                g.rect(w, a, e, u, o, d, ST, age=.34, ash=1.0)
    ye = G[-1][3]
    if ob:
        g.rect(w, s0, s1, ye, ob, d, ST, age=.35, ash=0)


def zinnen(g, pts, y, closed=False, d=0.0, step=.92, h=1.0):
    """Zinnenkranz: Brüstungsband mit gelochten Palmetten"""
    g.sweep(ST, pts, [(d, y), (d + .10, y + .03), (d + .10, y + .42), (d + .14, y + .46), (d + .14, y + .54), (d - .16, y + .54), (d - .16, y - .3)], closed=closed, caps=not closed, age=.42, **K)
    P = list(pts) + ([pts[0]] if closed else [])
    for a, b in zip(P[:-1], P[1:]):
        w = Wand([a, b])
        n = max(1, int(round(w.L / step)))
        for i in range(n):
            s = (i + .5) * w.L / n
            r = w.L / n * .43
            pr = [(s - r * .55, y + .54), (s - r, y + .54 + h * .30), (s - r * .62, y + .54 + h * .52), (s, y + .54 + h), (s + r * .62, y + .54 + h * .52), (s + r, y + .54 + h * .30), (s + r * .55, y + .54)]
            for dd, nn in ((d + .07, 1.0), (d - .07, -1.0)):
                V, N = w.map(np.array([p[0] for p in pr]), np.array([p[1] for p in pr]), np.full(7, dd), np.repeat([[0, 0, nn]], 7, 0))
                g.poly(ST, V, n=N[0], age=.40, ash=0)
            g.sweep(ST, pr, [(0, d - .07), (0, d + .07)], w=w, plane='v', smooth=False, age=.42, ash=0)


def gesims(g, pts, y, aus=.42, closed=False):
    """Kranzgesims auf kleinen Konsolbögen"""
    g.sweep(ST, pts, [(.02, y - .95), (.07, y - .9), (.07, y - .72), (.10, y - .30), (aus * .72, y - .24), (aus * .78, y - .10), (aus, y - .06), (aus, y), (-.4, y + .02)], closed=closed, caps=not closed, age=.42, **K)
    P = list(pts) + ([pts[0]] if closed else [])
    for a, b in zip(P[:-1], P[1:]):
        w = Wand([a, b])
        n = max(1, int(w.L / .62))
        for i in range(n):
            s = (i + .5) * w.L / n
            g.box(w, s - .12, s + .12, y - .74, y - .24, .05, aus * .70, mat=ST, faces='flrb', age=.40, ash=0)


def achtturm(g, c, a, y0, y1, mat=ST, ash=1.0, dreh=True, age=.34, **k):
    P = achteck(a, None, c)
    g.sweep(mat, P, [(0, y) for y in np.arange(y0, y1, 2.2)] + [(0, y1)], closed=True, uvy=True, age=age, ash=ash, **k)
    return P


def galerie(g, c, a, y, aus=.55, h=1.05):
    """Muqarnas-Kranz mit Brüstung auf achteckigem Schaft"""
    P = achteck(a, None, c)
    g.sweep(ST, P, [(.02, y - 1.7), (.10, y - 1.55), (.12, y - 1.2), (aus * .45, y - .95), (aus * .50, y - .62), (aus * .85, y - .35), (aus, y - .28), (aus, y), (aus - .10, y + .04), (aus - .10, y + h - .12), (aus, y + h - .08), (aus, y + h),
                    (aus - .28, y + h), (aus - .28, y + .02), (-a * .6, y + .02)], closed=True, age=.42, **K)
    for i, w in enumerate(seiten(achteck(a + aus * .5, None, c))):
        n = max(2, int(w.L / .42))
        for j in range(n):
            s = (j + .5) * w.L / n
            g.box(w, s - .10, s + .10, y - .98, y - .30, -.05, aus * .32, mat=ST, faces='flrb', age=.4, ash=0)
        wo = Wand([w.xz(0, aus * .42), w.xz(w.L, aus * .42)])
        g.scheibe(wo, wo.L / 2, y + h * .5, [(.24, .0), (.24, .06), (.15, .06), (.13, -.02), (0, -.02)], 8, mat=ST, age=.45, ash=0)


def spitze(g, c, y, a=.62, h=11.0):
    """Fiale: schlanker Schaft, kleiner Kranz, Kupferhelm, Goldknauf"""
    ys = y + h * .42
    P = achteck(a, None, c)
    g.sweep(ST, P, [(.18, y), (.18, y + .25), (0, y + .5), (-.03, ys - .8), (.10, ys - .55), (.22, ys - .2), (.24, ys), (.06, ys + .1), (-.06, ys + .15)], closed=True, age=.36, **K)
    g.sweep(ST, P, [(-.06, ys + .1), (-.12, ys + h * .16), (-a * .62, y + h * .84)], closed=True, age=.34, **K)
    for i, w in enumerate(seiten(achteck(a - .02, None, c))):
        if i % 2 == 0:
            g.box(w, w.L / 2 - .11, w.L / 2 + .11, y + 1.2, ys - 1.4, 0, .012, mat='Glass', faces='f', age=0, ash=0)
    g.lathe('CopperGreen', c, [(a * .40, y + h * .83), (a * .30, y + h * .88), (.05, y + h * .97)], 8, age=.2, **K)
    g.lathe('Gold', c, [(0, y + h * .955), (.13, y + h * .97), (.15, y + h * .985), (.10, y + h), (0, y + h * 1.012)], 8, age=0, **K)


def portal(g, w, s, br=4.4, hoch=8.0, boden=0.0):
    """Portal im Fliesenrahmen: Rundfenster im rot-weißen Hufeisenbogen, darunter die Tür"""
    d = .42
    a, b = s - br / 2, s + br / 2
    wo = Wand([w.xz(a, d), w.xz(b, d)])
    m = br / 2
    tuer = Op(m, 2.0, boden + .1, boden + 3.1)
    ros = Op(m, 2.0, boden + 4.35, boden + 4.9, 'arch')
    g.panel(wo, 0, br, -1.5, boden + 3.9, [tuer], 0, FL, age=.2, ash=0)
    g.panel(wo, 0, br, boden + 3.9, hoch, [ros], 0, FL, age=.2, ash=0)
    for q in ([w.xz(a, 0), w.xz(a, d)], [w.xz(b, d), w.xz(b, 0)]):
        g.sweep(ST, q, [(0, -1.5), (0, hoch)], age=.4, ash=0)
    g.sweep(ST, [(tuer.a, tuer.y0), (tuer.a, tuer.y1), (tuer.b, tuer.y1), (tuer.b, tuer.y0)], [(.42, 0), (.42, .10), (.16, .12), (0, .02), (0, -.30)], w=wo, plane='v', age=.4, ash=0)
    g.rect(wo, tuer.a, tuer.b, tuer.y0, tuer.y1, -.30, 'Wood', age=.5, ash=0)
    for q in (-.5, .5):
        for y in (.35, 1.75):
            g.box(wo, m + q - .34, m + q + .34, boden + y, boden + y + 1.1, -.30, -.25, mat='Wood', c=.03, age=.5, ash=0)
    g.fenster(wo, ros, .3, mat=ST, glas='GlassLit', cols=4, rows=3, bar=.05, holz='Frame', age=.35, ash=0)
    for i in range(13):
        a0, a1 = math.pi * i / 13, math.pi * (i + 1) / 13
        P = lambda q, r: (m - r * math.cos(q), ros.y1 + r * math.sin(q))
        g.sweep(RO if i % 2 else ST, [P(a0, 1.02), P(a0, 1.62), P((a0 + a1) / 2, 1.62), P(a1, 1.62), P(a1, 1.02)], [(0, 0), (0, .10), (-.02, .12), (-.18, .12)], w=wo, plane='v', closed=True, age=.3, ash=0)
    g.sweep(ST, [(0, 0), (br, 0)], [(0, hoch - .5), (.10, hoch - .45), (.10, hoch - .25), (.24, hoch - .1), (.24, hoch), (-.35, hoch + .06)], w=wo, caps=True, age=.45, ash=0)
    for i in range(3):
        g.box(w, s - 1.5 - .3 * (2 - i), s + 1.5 + .3 * (2 - i), -1.5, boden - .38 + .16 * (i + 1), d - .1, d + .35 * (3 - i), mat=ST, faces='flrt', age=.6, ash=0)


# Felder in yenidze_portal.png (bilder.py), Bildpunkte von 1024
BILD = dict(kachel=(0, 0, 256, 256), glas=(264, 0, 744, 480), leibung=(752, 0, 888, 520), zwickel=(0, 264, 256, 520), band=(896, 0, 992, 712), sturz=(0, 532, 730, 632))
KB, KH = .573, .56             # Reliefkachel


def bildflaeche(g, w, P, teil, uv, d=.012):
    """Vieleck auf der Wand mit einem Feld des Portalbilds; uv 0..1 im Feld, v nach unten"""
    x0, y0, x1, y1 = BILD[teil]
    V, N = w.map(np.array([p[0] for p in P]), np.array([p[1] for p in P]), np.full(len(P), d), np.repeat([[0, 0, 1.0]], len(P), 0))
    g.poly('YePortal', V, uv=[((x0 + 1 + (x1 - x0 - 2) * u) / 1024, (y0 + 1 + (y1 - y0 - 2) * v) / 1024) for u, v in uv], n=N[0], age=0, ash=0)


def bildfeld(g, w, s0, s1, y0, y1, teil, d=.012):
    bildflaeche(g, w, [(s0, y0), (s1, y0), (s1, y1), (s0, y1)], teil, [(0, 1), (1, 1), (1, 0), (0, 0)], d)


def zapfen(g, w, s0, s1, y0, y1, tief):
    """Zapfensturz: drei zurückspringende Reihen aus Blattknospen in der Leibung"""
    h = (y1 - y0) / 3
    n = max(3, int(round((s1 - s0) / .165)))
    for r in range(3):
        d = -.03 - .09 * r
        g.box(w, s0, s1, y1 - h * (r + 1), y1 - h * r, -tief, d, mat=ST, faces='fb', age=.5, ash=0)
        for i in range(n + r % 2):
            s = s0 + (i + (.0 if r % 2 else .5)) * (s1 - s0) / n
            if s0 + .03 < s < s1 - .03:
                g.scheibe(w, s, y1 - h * (r + .5), [(.066, d), (.054, d + .045), (0, d + .07)], 6, mat=ST, sq=(1, h / .145), age=.5, ash=0)


def tuerblatt(g, w, a, b, y0, y1, d, glas=True):
    """zweiflügelige Tür aus dunklem Holz mit je drei Feldern"""
    g.rect(w, a, b, y0, y1, d, 'Wood', age=.5, ash=0)
    m = (a + b) / 2
    g.box(w, m - .05, m + .05, y0, y1, d, d + .05, mat='Wood', faces='flr', age=.5, ash=0)
    h = (y1 - y0) / 3.25
    for sg in (-1, 1):
        c = m + sg * (b - a) / 4
        r = (b - a) / 4 - .20
        for i in range(3):
            y = y0 + .30 + h * i
            g.box(w, c - r, c + r, y, y + h - .22, d, d + .045, mat='Wood', c=.03, age=.45, ash=0)
            if glas:
                g.rect(w, c - r + .08, c + r - .08, y + .08, y + h - .30, d + .048, 'Glass', age=0, ash=0)


def prunkportal(g, w, s):
    """Seitenportal der Straßenfront nach Fotos: Rahmen aus 8 x 11 Reliefkacheln, Rundfenster im rot-weißen Hufeisenring, Mosaikband, Zapfensturz.
    Der Vorbau steht 95 cm vor der Wand und 40 cm vor dem Mittelrisalit"""
    d, hb, hoch = .95, 2.36, 8.08
    wo = Wand([w.xz(s - hb, d), w.xz(s + hb, d)])
    m, yc, r0, r1, bank = hb, 5.80, 1.10, 1.65, 5.24
    tuer = Op(m, 2.29, 0, 4.45)
    ros = Hufeisen(m, 2 * r0, yc - r0, yc + r0, bank)
    k = dict(age=.32, ash=0)
    g.panel(wo, 0, 2 * hb, -1.5, 5.0, [tuer], 0, ST, **k)
    g.panel(wo, 0, 2 * hb, 5.0, hoch + .02, [ros], 0, ST, **k)
    for q in ([w.xz(s - hb, 0), w.xz(s - hb, d)], [w.xz(s + hb, d), w.xz(s + hb, 0)]):
        g.sweep(ST, q, [(0, -1.5), (0, hoch)], **k)
    g.sweep(ST, [w.xz(s - hb, 0), w.xz(s - hb, d), w.xz(s + hb, d), w.xz(s + hb, 0)], [(0, hoch - .02), (.11, hoch + .03), (.11, hoch + .22), (-.3, hoch + .25)], age=.55, ash=0)
    g.poly(ST, [w.xz(s - hb, 0)[:1] + (hoch + .25,) + w.xz(s - hb, 0)[1:], w.xz(s + hb, 0)[:1] + (hoch + .25,) + w.xz(s + hb, 0)[1:],
                w.xz(s + hb, d)[:1] + (hoch + .25,) + w.xz(s + hb, d)[1:], w.xz(s - hb, d)[:1] + (hoch + .25,) + w.xz(s - hb, d)[1:]], n=(0, 1, 0), age=.6, ash=0)
    # Granitsockel und Stufen in der Leibung
    for a, b in ((-.05, tuer.a), (tuer.b, 2 * hb + .05)):
        g.box(wo, a, b, -1.5, 1.28, -.9, .05, mat='Granit', c=.02, faces='flrt', age=.5, ash=0)
    g.box(wo, tuer.a, tuer.b, -1.5, .15, -.88, -.10, mat='Granit', faces='ft', age=.6, ash=0)
    g.box(wo, tuer.a, tuer.b, .15, .30, -.88, -.45, mat='Granit', faces='ft', age=.6, ash=0)
    g.sweep(ST, [(tuer.a, 1.2), (tuer.a, 4.45), (tuer.b, 4.45), (tuer.b, 1.2)], [(0, 0), (0, -.88)], w=wo, plane='v', age=.4, ash=0)
    for p, n in ((tuer.a, 1), (tuer.b, -1)):          # Mosaikbild in jeder Leibung
        q = Wand([wo.xz(p, -.22), wo.xz(p, -.74)] if n > 0 else [wo.xz(p, -.74), wo.xz(p, -.22)])
        q = q if (q.xz(0, 1)[0] - q.xz(0)[0]) * (wo.xz(m)[0] - wo.xz(p)[0]) + (q.xz(0, 1)[1] - q.xz(0)[1]) * (wo.xz(m)[1] - wo.xz(p)[1]) > 0 else Wand([q.xz(q.L), q.xz(0)])
        bildfeld(g, q, 0, q.L, 1.88, 3.78, 'leibung')
    zapfen(g, wo, tuer.a, tuer.b, 3.86, 4.45, .88)
    tuerblatt(g, wo, tuer.a, tuer.b, .30, 3.86, -.86)
    # Mosaikband um die Tür
    for sg in (-1, 1):
        a, b = sorted((m + sg * 1.32, m + sg * 1.68))
        bildfeld(g, wo, a, b, 1.88, 4.53, 'band')
    bildfeld(g, wo, m - 1.68, m + 1.68, 4.53, 4.99, 'sturz')
    # Reliefkacheln: elf Reihen seitlich, sechs weitere oben
    for i in range(11):
        for x in (0, 7):
            bildfeld(g, wo, m + (x - 4) * KB, m + (x - 3) * KB, 1.88 + KH * i, 1.88 + KH * (i + 1), 'kachel')
    for x in range(1, 7):
        bildfeld(g, wo, m + (x - 4) * KB, m + (x - 3) * KB, 1.88 + KH * 10, 1.88 + KH * 11, 'kachel')
    # Zwickelmosaike über dem Ring
    yt, xl, rz = 1.88 + KH * 10 - .05, 1.66, 1.76
    t0, t1 = math.asin((yt - yc) / rz), math.acos(xl / rz)
    for sg in (-1, 1):
        P = [(xl, yt - yc)] + [(rz * math.cos(t), rz * math.sin(t)) for t in np.linspace(t0, t1, 7)]
        Q = [(m + sg * x, yc + y) for x, y in P]
        uv = [((xl - x) / 1.1, (yt - yc - y) / 1.1) for x, y in P]
        bildflaeche(g, wo, Q if sg < 0 else Q[::-1], 'zwickel', uv if sg < 0 else uv[::-1])
    # Hufeisenring aus 15 Keilsteinen, die Farbe läuft durch die Leibung
    th = np.radians(np.linspace(-29, 209, 16))
    V3 = lambda x, y, z: (wo.xz(m + x, z)[0], yc + y, wo.xz(m + x, z)[1])
    un = math.asin((bank - yc) / r0)
    for i in range(15):
        mt = ST if i % 2 else RO
        ts = np.linspace(th[i], th[i + 1], 3)
        P = [(m + r1 * math.cos(t), yc + r1 * math.sin(t)) for t in ts] + [(m + r0 * math.cos(t), yc + r0 * math.sin(t)) for t in ts[::-1]]
        V, N = wo.map(np.array([p[0] for p in P]), np.array([p[1] for p in P]), np.full(6, .014), np.repeat([[0, 0, 1.0]], 6, 0))
        g.poly(mt, V, n=N[0], age=.28, ash=0)
        ts = [un if i == 0 else ts[0], ts[1], math.pi - un if i == 14 else ts[2]]
        for a, b in zip(ts[:-1], ts[1:]):
            q = (a + b) / 2
            e = wo.xz(m - math.cos(q)), wo.xz(m)
            g.poly(mt, [V3(r0 * math.cos(a), r0 * math.sin(a), .014), V3(r0 * math.cos(b), r0 * math.sin(b), .014), V3(r0 * math.cos(b), r0 * math.sin(b), -.32), V3(r0 * math.cos(a), r0 * math.sin(a), -.32)],
                   n=(e[0][0] - e[1][0], -math.sin(q), e[0][1] - e[1][1]), age=.4, ash=0)
    # farbiges Rundfenster und Sohlbank
    ts = np.linspace(un, math.pi - un, 25)
    P = [(r0 * math.cos(t), r0 * math.sin(t)) for t in ts]
    bildflaeche(g, wo, [(m + x, yc + y) for x, y in P], 'glas', [(.5 + .5 * x / r0, .5 - .5 * y / r0) for x, y in P], -.31)
    g.box(wo, m - 1.08, m + 1.08, 5.02, 5.25, -.33, .14, mat=ST, faces='flrtb', age=.6, ash=0)


class Hufeisen(Op):
    """Kreisöffnung, unten durch die Sohlbank abgeschnitten"""

    def __init__(self, c, w, y0, y1, bank):
        super().__init__(c, w, y0, y1, 'oval', n=24)
        self.bank = bank

    def lo(self, s):
        return np.maximum(super().lo(s), self.bank)


def haupteingang(g, w):
    """breite Tür zwischen zwei Gitterfenstern unter Zapfenstürzen, scheitrechter Bogen und Kachelfries; liegt zwischen den beiden Portalen"""
    c = w.L / 2
    k = dict(age=.36, ash=0)
    tuer = Op(c, 2.65, 0, 4.80)
    fe = [Op(c + sg * 2.48, 1.30, 1.26, 4.80) for sg in (-1, 1)]
    g.panel(w, 0, w.L, -1.5, 6.72, [fe[0], tuer, fe[1]], 0, ST, **k)
    for o, tief in ((fe[0], .42), (tuer, .75), (fe[1], .42)):
        g.sweep(ST, [(o.a, o.y0), (o.a, o.y1), (o.b, o.y1), (o.b, o.y0)], [(0, 0), (0, -tief)], w=w, plane='v', age=.4, ash=0)
        zapfen(g, w, o.a, o.b, 4.17, 4.80, tief)
    tuerblatt(g, w, tuer.a, tuer.b, .12, 4.17, -.72, glas=False)
    g.box(w, tuer.a, tuer.b, -1.5, .12, -.75, -.04, mat='Granit', faces='ft', age=.6, ash=0)
    for o in fe:
        g.rect(w, o.a, o.b, o.y0, 4.17, -.40, ST, **k)
        g.box(w, o.a, o.b, 1.16, 1.27, -.42, .06, mat=ST, faces='ft', age=.55, ash=0)
        a, b = o.c - .39, o.c + .39
        g.rect(w, a, b, 1.31, 3.94, -.385, 'Glass', age=0, ash=0)
        for x in np.linspace(a, b, 5):
            g.box(w, x - .014, x + .014, 1.31, 3.94, -.37, -.33, 'Frame', faces='flr', age=0, ash=0)
        for i, y in enumerate(np.linspace(1.31, 3.94, 13)):
            g.box(w, a, b, y - .013, y + .013, -.37, -.335, 'Frame', faces='ft', age=0, ash=0)
    for sg in (-1, 1):
        g.column((c + sg * 1.58, .05), .095, 1.32, 4.12, w=w, mat=ST, hb=.30, hc=.42, segs=8, age=.35, ash=0)
        g.column((c + sg * (2.48 - .55), -.22), .075, 1.27, 4.12, w=w, mat=ST, hb=.24, hc=.40, segs=8, age=.4, ash=0)
        a, b = sorted((c + sg * 1.325, c + sg * 3.6))
        g.box(w, a, b, -1.5, 1.17, -.3, .05, mat='Granit', c=.02, faces='flrt', age=.5, ash=0)
        g.box(w, c + sg * 2.5 - .3, c + sg * 2.5 + .3, .38, .74, .03, .058, 'Frame', faces='f', age=0, ash=0)
    # scheitrechter Bogen: siebzehn Keile, die roten liegen auf der hellen Wand
    x = np.linspace(-3.43, 3.43, 18)
    for i in range(0, 17, 2):
        P = [(c + x[i] * .955, 4.93), (c + x[i + 1] * .955, 4.93), (c + x[i + 1], 5.70), (c + x[i], 5.70)]
        V, N = w.map(np.array([p[0] for p in P]), np.array([p[1] for p in P]), np.full(4, .012), np.repeat([[0, 0, 1.0]], 4, 0))
        g.poly(RO, V, n=N[0], age=.3, ash=0)
    for i in range(12):
        bildfeld(g, w, c + (i - 6) * KB, c + (i - 5) * KB, 5.82, 5.82 + KH, 'kachel')


def mansarde(g, w, s0, s1, y=23.9, tief=2.0, h=2.6, gauben=()):
    """grüne Ziegelschräge zwischen Traufzinnen und oberer Brüstung"""
    p = lambda s, d, yy: (w.xz(s, d)[0], yy, w.xz(s, d)[1])
    n = max(1, int((s1 - s0) / 3))
    for i in range(n):
        a, b = s0 + (s1 - s0) * i / n, s0 + (s1 - s0) * (i + 1) / n
        V = [p(a, -.15, y), p(b, -.15, y), p(b, -tief * .72, y + h * .80), p(a, -tief * .72, y + h * .80)]
        g.poly('YeZiegel', V, uv=[(a, 0), (b, 0), (b, 2.5), (a, 2.5)], age=.4, ash=1.0)
        V = [p(a, -tief * .72, y + h * .80), p(b, -tief * .72, y + h * .80), p(b, -tief, y + h), p(a, -tief, y + h)]
        g.poly('YeZiegel', V, uv=[(a, 2.5), (b, 2.5), (b, 3.2), (a, 3.2)], age=.4, ash=1.0)
    for s in (s0, s1):      # Wangen
        V = [p(s, -.15, y), p(s, -tief, y), p(s, -tief, y + h), p(s, -tief * .72, y + h * .80)]
        g.poly(ST, V if s == s1 else V[::-1], age=.4, ash=0)
    for s in gauben:
        wo = Wand([w.xz(s - .85, -.35), w.xz(s + .85, -.35)])
        o = Op(.85, 1.0, y + .75, y + 1.55, 'arch', n=8)
        g.fenster(wo, o, .2, mat=ST, cols=2, rows=2, bar=.05, holz='FrameWhite', age=.35, ash=0)
        q = np.linspace(0, math.pi, 13)
        pth = [(.85 - .85 * math.cos(t), y + 1.55 + .80 * math.sin(t)) for t in q]
        ss = np.array([a[0] for a in pth])
        s_ = o.ss()
        # Stirn der Gaube: Ring zwischen Öffnung und Bogenrand
        for i in range(12):
            t0, t1 = q[i], q[i + 1]
            V = [(.85 - r * math.cos(t), y + 1.55 + r * f * math.sin(t)) for r, t, f in ((.5, t0, 1), (.85, t0, .94), (.85, t1, .94), (.5, t1, 1))]
            P3, N3 = wo.map(np.array([v[0] for v in V]), np.array([v[1] for v in V]), np.zeros(4), np.repeat([[0, 0, 1.0]], 4, 0))
            g.poly(ST, P3, n=N3[0], age=.35, ash=0)
        for a, b in ((0, .35), (1.35, 1.7)):
            g.rect(wo, a, b, y, y + 1.55, 0, ST, age=.35, ash=0)
        g.rect(wo, .35, 1.35, y, y + .75, 0, ST, age=.35, ash=0)
        g.sweep(ST, [(0, y)] + pth + [(1.7, y)], [(.10, -1.5), (.10, .10), (0, .12), (-.10, .10), (-.10, 0)], w=wo, plane='v', age=.42, ash=0)
    g.sweep(ST, [w.xz(s0, -tief), w.xz(s1, -tief)], [(0, y + h - .2), (.10, y + h), (.16, y + h + .1), (.16, y + h + .22), (-.4, y + h + .24)], caps=True, age=.42, **K)


def kuppel(g):
    # weißer Unterbau: vom Quadrat mit gebrochenen Ecken zum Kreis
    n = 48
    an = np.radians(np.linspace(90, -270, n + 1))
    hoehe = [29.0, 31.0, 33.0, 35.0, 36.6]
    R = []
    for y in hoehe:
        f = (y - 29.0) / 7.6
        c, s = np.cos(an), np.sin(an)
        q = 8.75 / np.maximum(np.maximum(np.abs(c), np.abs(s)), (np.abs(c) + np.abs(s)) / 1.72)
        r = q * (1 - f) + 8.62 * f - .5 * math.sin(f * math.pi) * (q > 9.4)
        R.append(np.stack([r * c, np.full(n + 1, y), r * s], 1))
    V = np.stack(R, 1)
    gu, gv = np.gradient(V, axis=0), np.gradient(V, axis=1)
    N = np.cross(gu, gv)
    N /= np.linalg.norm(N, axis=2, keepdims=True)
    if (N[..., 0] * V[..., 0] + N[..., 2] * V[..., 2]).mean() < 0:
        N = -N
    UV = np.stack([np.repeat(np.linspace(0, 55, n + 1)[:, None], 5, 1), V[..., 1]], -1)
    g.grid(ST, V, N, UV, age=.22, ash=0)
    # Dreiergruppen in den vier Hauptrichtungen, Strebekeile mit Rundfenstern in den Diagonalen
    for i in range(4):
        a = i * math.pi / 2
        T = lambda x, z: (x * math.cos(a) + z * math.sin(a), -x * math.sin(a) + z * math.cos(a))
        w = Wand([T(-3.1, 8.95), T(3.1, 8.95)])
        ops = gruppe(g, w, 3.1, 3, 1.0, .32, 30.5, 33.2, True)
        g.panel(w, 0, 6.2, 29.0, 34.1, ops, 0, ST, age=.25, ash=0)
        for u, v in (((-3.1, 6.5), (-3.1, 8.95)), ((3.1, 8.95), (3.1, 6.5))):
            g.sweep(ST, [T(*u), T(*v)], [(0, 29.0), (0, 34.1)], age=.25, ash=0)
        p = lambda x, z, y: (T(x, z)[0], y, T(x, z)[1])
        g.poly(ST, [p(-3.1, 8.95, 34.1), p(3.1, 8.95, 34.1), p(3.1, 7.6, 35.3), p(-3.1, 7.6, 35.3)], age=.35, ash=0)
        for e in (-1, 1):                                  # Zwickel zwischen Seitenwand und Dachschräge
            g.poly(ST, [p(e * 3.1, 8.95, 34.1), p(e * 3.1, 7.6, 35.3), p(e * 3.1, 6.5, 35.3), p(e * 3.1, 6.5, 34.1)], n=(T(e, 0)[0], 0, T(e, 0)[1]), age=.3, ash=0)
        a2 = a + math.pi / 4
        T2 = lambda x, z: (x * math.cos(a2) + z * math.sin(a2), -x * math.sin(a2) + z * math.cos(a2))
        q = lambda x, z, y: (T2(x, z)[0], y, T2(x, z)[1])
        for s in (-1, 1):
            V = [q(s * 1.9, 8.2, 29.2), q(s * 1.9, 10.47, 29.0), q(s * 1.9, 10.47, 32.6), q(s * 1.9, 8.2, 36.0)]
            g.poly(ST, V if s < 0 else V[::-1], n=(T2(s, 0)[0], 0, T2(s, 0)[1]), age=.25, ash=0)
        g.poly(ST, [q(-1.9, 10.47, 32.6), q(1.9, 10.47, 32.6), q(1.9, 8.2, 36.0), q(-1.9, 8.2, 36.0)], age=.3, ash=0)
        w2 = Wand([T2(-1.9, 10.45), T2(1.9, 10.45)])
        rr = [Op(1.9 + x, .85, y - .425, y + .425, 'oval', n=12) for x, y in ((-.75, 30.6), (.75, 30.6))]
        for o in rr:
            g.fenster(w2, o, .25, mat=ST, frame=[(.12, 0), (.12, .06), (0, .06)], cols=2, rows=2, bar=.04, holz='FrameWhite', age=.3, ash=0)
        g.panel(w2, 0, 3.8, 29.0, 32.6, rr, 0, ST, age=.25, ash=0)
    # Fensterring
    w = Wand(bogen(0, 0, 8.6, 90, -270, 56), glatt=True)
    ops = []
    for i in range(28):
        s = (i + .5) * w.L / 28
        o = Op(s, 1.02, 37.35, 38.55, 'arch', n=8)
        g.fenster(w, o, .3, mat=ST, frame=[(.14, 0), (.14, .06), (.02, .06), (0, 0)], glas='GlassLit', cols=2, rows=2, bar=.05, holz='FrameWhite', age=.25, ash=0)
        ops.append(o)
    g.panel(w, 0, w.L, 36.5, 39.5, ops, 0, ST, age=.22, ash=0)
    kr = bogen(0, 0, 8.6, 90, -270, 56)[:-1]
    g.sweep(ST, kr, [(0, 36.3), (.22, 36.45), (.26, 36.7), (.10, 36.85), (0, 36.9)], closed=True, age=.35, **K)
    g.sweep(ST, kr, [(0, 39.3), (.12, 39.4), (.24, 39.5), (.24, 39.65), (.0, 39.7)], closed=True, age=.35, **K)
    # Glashaut mit Schriftring: UV fünfmal um den Umfang, v von unten nach oben
    pr = weich([(8.66, 39.65), (8.80, 41.1), (8.92, 42.6), (8.88, 44.2), (8.52, 45.9), (7.80, 47.6), (6.70, 49.2), (5.30, 50.6), (3.75, 51.8), (2.25, 52.9), (1.10, 53.9), (.55, 54.8)], 2)
    pr = np.array(pr)
    m = 80
    th = np.radians(np.linspace(90, -270, m + 1))
    l = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(pr, axis=0).T))])
    t = np.gradient(pr, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    c, s = np.cos(th)[:, None], np.sin(th)[:, None]
    V = np.stack([pr[:, 0] * c, np.broadcast_to(pr[:, 1], (m + 1, len(pr))), pr[:, 0] * s], -1)
    N = np.stack([t[:, 1] * c, np.broadcast_to(-t[:, 0], (m + 1, len(pr))), t[:, 1] * s], -1)
    UV = np.stack([np.repeat(np.linspace(0, 5, m + 1)[:, None], len(pr), 1), np.repeat((1 - l / l[-1])[None], m + 1, 0)], -1)
    g.grid('YeKuppel', V, N, UV, age=0, ash=0)
    # Stege: 40 Meridiane und zwei Ringe
    for i in range(40):
        a = math.radians(9 * i)
        k = pr[4 if i % 2 else 0:-4 if i % 2 else None:1]
        g.tube('Frame', [((r + .02) * math.cos(a), y, (r + .02) * math.sin(a)) for r, y in k], .045, 4, age=0, ash=0)
    for r, y in ((8.80, 41.95), (8.93, 43.6)):
        g.sweep('Frame', [(math.cos(q) * 1.0, math.sin(q) * 1.0) for q in np.radians(np.linspace(90, -270, 65))[:-1]], [(r - 1.0, y - .06), (r - .93, y - .05), (r - .93, y + .05), (r - 1.0, y + .06)], closed=True, age=0, **K)
    g.lathe('Gold', (0, 0), [(.62, 54.6), (.75, 54.8), (.66, 55.0), (.42, 55.2), (.40, 55.6), (.62, 55.9), (.70, 56.2), (.50, 56.5), (.44, 56.8), (.60, 57.1), (.62, 57.3), (.2, 57.35)], 16, age=0, **K)
    for i in range(6):
        a = i * math.pi / 3
        g.tube('Gold', [(.5 * math.cos(a), 56.9, .5 * math.sin(a)), (.62 * math.cos(a), 57.4, .62 * math.sin(a)), (.56 * math.cos(a), 57.75, .56 * math.sin(a))], [.10, .08, .02], 5, age=0, ash=0)


def minarett(g, c=(-10.7, 12.5)):
    achtturm(g, c, 2.62, -1.5, 6.7)
    g.sweep(ST, achteck(2.62, None, c), [(0, 6.5), (.18, 6.65), (.18, 6.9), (-.1, 7.05), (-.2, 7.1)], closed=True, age=.42, **K)
    achtturm(g, c, 2.45, 7.0, 30.0)
    galerie(g, c, 2.45, 30.8, .75, 1.15)
    achtturm(g, c, 1.85, 30.8, 42.0)
    galerie(g, c, 1.85, 42.3, .62, 1.05)
    achtturm(g, c, 1.42, 42.3, 50.4)
    # Eisengalerie
    g.lathe(ST, c, [(1.35, 49.6), (1.45, 49.8), (1.75, 50.2), (1.8, 50.45), (1.2, 50.5)], 16, age=.4, **K)
    for i in range(16):
        a = math.radians(22.5 * i)
        g.tube('Frame', [(c[0] + 1.72 * math.cos(a), 50.45, c[1] + 1.72 * math.sin(a)), (c[0] + 1.72 * math.cos(a), 51.5, c[1] + 1.72 * math.sin(a))], .035, 4, age=0, ash=0)
    for y in (50.8, 51.5):
        g.tube('Frame', [(c[0] + 1.72 * math.cos(q), y, c[1] + 1.72 * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 17)], .04, 4, age=0, ash=0)
    g.lathe(ST, c, [(1.15, 50.4), (1.12, 53.0), (1.10, 55.9), (1.25, 56.0), (1.35, 56.3), (1.40, 56.7), (1.1, 56.9), (0, 56.95)], 20, age=.25, **K)
    # blauer Gitterhelm
    pr = weich([(1.05, 56.9), (1.42, 57.6), (1.60, 58.4), (1.45, 59.3), (.95, 60.1), (.40, 60.8), (.12, 61.3)], 2)
    for i in range(16):
        a = math.radians(22.5 * i)
        g.tube('YeBlau', [(c[0] + r * math.cos(a), y, c[1] + r * math.sin(a)) for r, y in pr], .040, 4, age=0, ash=0)
        g.tube('YeBlau', [(c[0] + r * math.cos(a + (y - 57) * .45), y, c[1] + r * math.sin(a + (y - 57) * .45)) for r, y in pr], .028, 4, age=0, ash=0)
    for r, y in ((1.05, 56.9), (1.52, 57.9), (1.58, 58.7), (1.05, 59.95)):
        g.tube('YeBlau', [(c[0] + r * math.cos(q), y, c[1] + r * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 17)], .045, 4, age=0, ash=0)
    g.lathe('Gold', c, [(.05, 61.2), (.22, 61.4), (.10, 61.6), (.05, 61.8)], 10, age=0, **K)
    g.tube('Gold', [(c[0] + .36 * math.sin(q), 62.2 - .36 * math.cos(q), c[1]) for q in np.linspace(.5, 5.78, 11)], .06, 5, age=0, ash=0)


def eckkuppel(g, c=(-48.0, -5.4)):
    """kleine Kuppel über der abgeschrägten Ecke, Tambour mit Sternlöchern"""
    P = achteck(2.75, None, c)
    g.sweep(ST, P, [(0, 26.0), (0, 27.6), (-.15, 28.2), (-.55, 29.4), (-.55, 29.9), (-.35, 30.0), (-.35, 30.15), (-.6, 30.2)], closed=True, age=.28, **K)
    for i, w in enumerate(seiten(P)):
        for s, y in ((w.L / 2 - .42, 27.0), (w.L / 2 + .42, 27.0)):
            g.scheibe(w, s, y, [(.30, 0), (.30, .05), (.20, .05), (.18, -.0), (0, .01)], 8, mat=ST, age=.45, ash=0)
            g.scheibe(w, s, y, [(.18, .012), (0, .014)], 8, 'Glass', age=0, ash=0)
        wo = Wand([w.xz(0, -.36), w.xz(w.L, -.36)])
        g.scheibe(wo, w.L / 2, 28.7, [(.30, .02), (.30, .12), (.20, .12), (.18, .03), (0, .03)], 8, mat=ST, age=.45, ash=0)
    g.poly(ST, [(x, 30.19, z) for x, z in achteck(2.3, None, c)], n=(0, 1, 0), age=.3, ash=0)
    pr = weich([(2.05, 30.15), (2.15, 30.7), (2.10, 31.3), (1.82, 32.0), (1.30, 32.6), (.70, 33.05), (.16, 33.4)], 2)
    g.lathe('YeKuppelDunkel', c, pr, 24, age=0, **K)
    for i in range(16):
        a = math.radians(22.5 * i)
        g.tube('Frame', [(c[0] + (r + .01) * math.cos(a), y, c[1] + (r + .01) * math.sin(a)) for r, y in pr], .035, 4, age=0, ash=0)
    g.lathe('Gold', c, [(.12, 33.35), (.20, 33.6), (.08, 33.85), (.12, 34.1), (.04, 34.6), (0, 34.9)], 8, age=0, **K)


def bau():
    Z.seed(1909)
    g = Geo()
    g.age = .35
    W = lambda a, b: Wand([a, b])
    # ----- Straßenseite: s = 20.3 - x
    v = W((20.3, -10.0), (-47.8, -10.0))
    X = lambda x: 20.3 - x
    F = lambda x0, x1, art, G=TIEF, **k: feld(g, v, X(x0), X(x1), art, G, **k)
    F(20.3, 16.9, 'paar', streif=.5)
    F(16.9, 10.0, 'breit2')
    F(8.2, -8.2, 'dreier3', HOCH, ob=28.8)
    F(-10.0, -18.9, 'breit3')
    # über den beiden Portalen sitzen im ersten Obergeschoss nur kurze Fenster
    GP = [t if i != 2 else (8.72, 9.90, 6.7, 11.2) for i, t in enumerate(TIEF)]
    F(-18.9, -22.6, 'drei', GP, von=2)
    vr = W((-22.6, -10.55), (-31.1, -10.55))
    G4 = TIEF[:5] + [(20.6, 23.2, 19.6, 26.0)]
    feld(g, vr, 0, 8.5, 'gross3', G4, ob=26.6, streif=.62, von=2)
    for s, t in (((-22.6, -9.9), (-22.6, -10.55)), ((-31.1, -10.55), (-31.1, -9.9))):
        g.sweep(ST, [s, t], [(0, -1.5), (0, 6.7), (0, 26.6)], uvy=True, age=.35, ash=1.0)
    F(-31.1, -35.0, 'drei', GP, streif=.4, von=2)
    F(-35.0, -43.4, 'breit3', streif=.35)
    F(-43.4, -47.8, 'paar', streif=.9)
    # ----- abgeschrägte Ecke und Seite zur Könneritzstraße
    e = W((-47.8, -10.0), (-52.6, -5.8))
    GE = TIEF[:5] + [(20.6, 23.2, 19.6, 26.0)]
    feld(g, e, 0, e.L / 2, 'paar', GE, ob=26.6, streif=.35)
    feld(g, e, e.L / 2, e.L, 'paar', GE, ob=26.6, streif=.35)
    li = W((-52.6, -5.8), (-56.7, 13.6))
    feld(g, li, 0, 3.6, 'drei', TIEF, streif=.35)
    feld(g, li, 3.6, 16.2, 'breit4', TIEF)
    feld(g, li, 16.2, li.L, 'drei', TIEF, streif=.35)
    # ----- Rückseite
    r1 = W((-56.7, 13.6), (-36.8, 17.6))
    feld(g, r1, 0, 4.2, 'paar', TIEF, streif=.5)
    feld(g, r1, 4.2, r1.L - 4.2, 'gross3', TIEF, streif=.5)
    feld(g, r1, r1.L - 4.2, r1.L, 'paar', TIEF, streif=.5)
    r2 = W((-36.8, 17.6), (-35.5, 11.4))
    feld(g, r2, 0, r2.L, 'drei', TIEF, streif=.5)
    r3 = W((-35.5, 11.4), (-33.6, 10.1))
    feld(g, r3, 0, r3.L, 'einer', TIEF)
    r4 = W((-33.6, 10.1), (20.4, 10.0))
    Q = lambda x: x + 33.6
    feld(g, r4, 0, Q(-24.6), 'breit3', TIEF, streif=.35)
    feld(g, r4, Q(-24.6), Q(-20.8), 'drei', TIEF, streif=.35)
    feld(g, r4, Q(-20.8), Q(-13.1), 'breit2', TIEF)
    feld(g, r4, Q(-8.2), Q(8.2), 'dreier3', HOCH, ob=28.8)
    feld(g, r4, Q(10.0), Q(16.4), 'breit2', TIEF)
    feld(g, r4, Q(16.4), Q(20.4), 'paar', TIEF, streif=.8)
    # Wand hinter den Halbtürmen und dem Schornsteinminarett, sonst sieht man daneben durch einen Spalt ins leere Haus
    for w, a, b in ((v, X(10.05), X(8.15)), (v, X(-8.15), X(-10.05)), (r4, Q(-13.15), Q(-8.15)), (r4, Q(8.15), Q(10.05))):
        g.rect(w, a, b, -1.5, 23.9, -.01, ST, age=.36, ash=1.0)
    for w, a, b in ((v, X(9.1), X(8.15)), (v, X(-8.15), X(-9.1)), (r4, Q(-9.1), Q(-8.15)), (r4, Q(8.15), Q(9.1))):
        g.rect(w, a, b, 23.9, 28.8, -.01, ST, age=.36, ash=0)
    # ----- Stirnseite nach Nordosten, zwei Halbtürme
    t = W((20.4, 10.0), (20.3, -10.0))
    GT = TIEF[:5] + [(20.6, 23.2, 19.6, 26.0)]
    for a, b, art in ((0, 5.6, 'einer'), (7.4, 12.6, 'drei'), (14.4, 20.0, 'einer')):
        feld(g, t, a, b, art, GT, ob=26.6, streif=.9)
    for s in (6.5, 13.5):
        c = t.xz(s, .25)
        achtturm(g, c, 1.0, -1.5, 25.6)
        galerie(g, c, 1.0, 26.9, .42, .9)
        spitze(g, c, 26.9, .62, 11.5)
    # ----- Halbtürme des Kuppelbaus
    for x, z in ((9.1, -10.1), (-9.1, -10.1), (9.1, 10.2)):
        achtturm(g, (x, z), 1.05, -1.5, 28.0)
        galerie(g, (x, z), 1.05, 29.2, .45, .95)
        spitze(g, (x, z), 29.2, .66, 12.6)
    for c in (li.xz(li.L - .3, -.2), r1.xz(r1.L * .56, .2)):
        achtturm(g, c, .95, -1.5, 25.2)
        galerie(g, c, .95, 26.4, .42, .9)
        spitze(g, c, 26.4, .6, 10.5)
    minarett(g)
    # ----- Gurtgesims über dem Erdgeschoss, Kranzgesimse, Zinnen
    gurt = [(.02, 6.45), (.10, 6.5), (.14, 6.62), (.14, 6.76), (.02, 6.84)]
    g.sweep(ST, RING, gurt, closed=True, age=.45, **K)
    g.sweep(ST, [(-22.6, -10.0), (-22.6, -10.55), (-31.1, -10.55), (-31.1, -10.0)], gurt, age=.45, **K)
    g.sweep(ST, RING, [(.16, -1.5), (.16, .0), (.10, .06), (0, .08)], closed=True, age=.75, **K)
    for q in ([(20.3, -10.0), (10.1, -10.0)], [(-10.1, -10.0), (-22.6, -10.0)], [(-31.1, -10.0), (-47.6, -10.0)], [(-52.6, -5.8), (-56.7, 13.6), (-36.8, 17.6), (-35.5, 11.4), (-33.6, 10.1), (-13.2, 10.07)], [(10.1, 10.02), (20.4, 10.0)]):
        gesims(g, q, 23.9)
        zinnen(g, q, 23.9, d=.22, h=.85)
    for q in ([(8.1, -10.0), (-8.1, -10.0)], [(-8.1, 10.07), (8.1, 10.03)]):
        gesims(g, q, 28.8, .5)
        zinnen(g, q, 28.8, d=.3)
    for q in ([(-22.6, -8.2), (-22.6, -10.55), (-31.1, -10.55), (-31.1, -8.2)], [(-45.9, -10.0), (-47.8, -10.0), (-52.6, -5.8), (-53.1, -3.6)], [(18.5, 10.0), (20.4, 10.0), (20.3, -10.0), (18.5, -10.0)]):
        gesims(g, q, 26.6, .42)
        zinnen(g, q, 26.6, d=.2, h=.85)
    # ----- Mansarden und obere Brüstung
    verteilt = lambda a, b, n: [a + (b - a) * (i + .5) / n for i in range(n)]
    for w, a, b, n in ((v, X(18.4), X(10.0), 2), (v, X(-10.0), X(-22.6), 3), (v, X(-31.1), X(-45.8), 4), (li, 2.4, li.L - 1.8, 5), (r1, 1.2, r1.L - 1.2, 4), (r2, .6, r2.L - .3, 1), (r4, 1.2, Q(-13.2), 4), (r4, Q(10.0), Q(18.5), 2)):
        mansarde(g, w, a, b, gauben=verteilt(a, b, n))
    dach = [(-54.4, 11.9), (-38.3, 15.2), (-37.1, 9.6), (-34.2, 8.1), (18.4, 8.0), (18.3, -8.0), (-46.0, -8.0), (-50.6, -4.6)]
    zinnen(g, dach, 26.55, closed=True, d=.0, h=.8)
    # Rückwand und Boden hinter den Mansarden, an den Gebäudeecken klaffen die Ziegelschrägen auseinander
    for a, b in zip(dach, dach[1:] + dach[:1]):
        w = W(a, b)
        g.rect(w, 0, w.L, 23.8, 26.5, 0, ST, age=.4, ash=0)
    # nur beiderseits des Kuppelbaus, dort reichen die obersten Fenster unter diese Höhe
    for q in ([RING[0], RING[1], RING[2], RING[3], (-9.1, 10.05), (-9.1, -10.0), RING[6], RING[7]], [(9.1, 10.02), RING[4], RING[5], (9.1, -10.0)]):
        g.poly('RoofMetal', [(x, 23.85, z) for x, z in q], n=(0, 1, 0), age=.4, ash=0)
    # Flanken der überhöhten Eckbauten zwischen Kranzgesims und Zinnen
    for w, a, b in ((v, 0, X(18.4)), (r4, Q(18.4), r4.L), (v, X(-45.9), v.L), (li, 0, 2.2)):
        g.rect(w, a, b, 23.4, 26.6, 0, ST, age=.36, ash=0)
    for w in (W((18.4, -7.9), (18.4, -10.0)), W((18.4, 10.0), (18.4, 7.9)), W((-45.9, -10.0), (-45.9, -7.9)), W(li.xz(2.2, -2.2), li.xz(2.2))):
        # von der Straße und vom Dach aus zu sehen, deshalb eine rundum geschlossene Scheibe
        g.box(w, 0, w.L, 23.8, 26.6, -.12, 0, ST, faces='flrt', age=.36, ash=0)
        u = W(w.xz(w.L, -.12), w.xz(0, -.12))
        g.rect(u, 0, u.L, 23.8, 26.6, 0, ST, age=.36, ash=0)
    g.poly('RoofMetal', [(x, 26.5, z) for x, z in dach], n=(0, 1, 0), age=.4, ash=0)
    for q in ([(18.4, -10.0), (18.4, 10.0), (20.4, 10.0), (20.3, -10.0)], [(-22.6, -8.0), (-22.6, -10.5), (-31.1, -10.5), (-31.1, -8.0)], [(-46.0, -8.0), (-46.0, -10.0), (-47.8, -10.0), (-52.6, -5.8), li.xz(0), li.xz(2.25), li.xz(2.25, -2.3)]):
        g.poly('RoofMetal', [(x, 26.55, z) for x, z in q], n=(0, 1, 0), age=.4, ash=0)
    # Flanken des Kuppelbaus über dem Langbau
    for w in (W((9.1, 10.0), (9.1, -10.0)), W((-9.1, -10.0), (-9.1, 10.0))):
        g.rect(w, 0, 20, 23.5, 28.8, 0, ST, age=.35, ash=0)
        q = [w.xz(1.0), w.xz(19.0)]
        gesims(g, q, 28.8, .4)
        zinnen(g, q, 28.8, d=.2)
    g.poly('RoofMetal', [(-9, 28.85, 10), (9, 28.85, 10), (9, 28.85, -10), (-9, 28.85, -10)], n=(0, 1, 0), age=.4, ash=0)
    kuppel(g)
    eckkuppel(g)
    # ----- Eingänge
    prunkportal(g, v, X(-21.06))
    prunkportal(g, v, X(-32.64))
    haupteingang(g, vr)
    portal(g, r4, Q(14.6), 4.6, 8.2, .5)
    portal(g, r4, Q(-17.0), 4.4, 7.8, .5)
    # ----- Kollision
    g.kol([(-56.7, 13.6), (-36.8, 17.6), (-33.6, 10.1), (20.4, 10.0), (20.3, -10.0), (-47.8, -10.0), (-52.6, -5.8)], -2, 26.5)
    g.kol(achteck(9.0), 26, 50)
    g.kol(achteck(2.6, None, (-10.7, 12.5)), -2, 57)
    return g


def strahler():
    L = strahlerring(RING, abstand=9.0, weite=7.0, watt=5200.0)
    for i in range(12):
        a = math.radians(30 * i)
        L.append(((10.6 * math.cos(a), 30.0, 10.6 * math.sin(a)), 420.0))
    for y, r in ((31.6, 2.9), (43.2, 2.3)):
        for i in range(4):
            a = math.radians(90 * i + 45)
            L.append(((-10.7 + r * math.cos(a), y, 12.5 + r * math.sin(a)), 230.0))
    return L
