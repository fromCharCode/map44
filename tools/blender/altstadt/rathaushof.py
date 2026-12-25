"""Höfe am Rathausturm nach Hoffotos von 2024 bis 2026: helle Hofseite des Ostflügels mit Glasgeschoss, die beiden Rundanbauten östlich
des Turms, das gläserne Treppenhaus dazwischen und der steinerne Zwischenbau mit Durchfahrt zwischen Turm und Westflügel.

Der Zwischenbau fehlt im LoD2 ganz: Dort klafft zwischen Westflügel und Turm eine vier bis fünf Meter breite Lücke.
"""
import math
import numpy as np
import lmlib
from lmlib import *
from stadtlib import *
from rathauslib import *
from rathauslib import _r
from rathausalt import segmentgiebel_, ohren

WEISS, GL = 'PutzWeiss', 'LamelleTuerkis'
YG = 20.78                                                                               # Oberkante des Hauptgesimses
STOCK = [(2.95, 5.35), (8.35, 10.30), (11.95, 14.50), (16.50, 18.45)]                    # Fenster der Rundanbauten
TURM = (745.9, 280.25)


def hauptgesims(g, w, alt=.6, konsolen=True):
    """steinernes Hauptgesims der hellen Hofseiten mit Fries und Klötzchen"""
    g.sweep('Stone', w.teil(0, w.L), [(0, 19.15), (.05, 19.18), (.07, 19.85), (.13, 19.90), (.16, 20.02), (.44, 20.16), (.48, 20.40), (.60, 20.52), (.62, 20.70), (-.02, YG)], caps=True, age=alt, ash=0)
    if konsolen:
        vor, g.grp = g.grp, 'nah'
        n = max(2, int(w.L / 1.15))
        for i in range(n):
            s = w.L * (i + .5) / n
            g.box(w, s - .11, s + .11, 19.93, 20.15, .1, .40, 'Stone', faces='flrb', age=alt, ash=0)
        g.grp = vor


def gurt(g, w, s0=0.0, s1=None, alt=.6):
    g.sweep('Stone', w.teil(s0, w.L if s1 is None else s1), [(0, 6.50), (.05, 6.53), (.06, 6.86), (.11, 6.92), (.12, 7.02), (0, 7.08)], caps=True, age=alt, ash=0)


def sockel_(g, w, s0, s1, ab=.9):
    if s1 - s0 > .1:
        g.sweep('Stone', w.teil(s0, s1), [(.06, ab), (.06, 2.12), (0, 2.20)], caps=True, age=.62, ash=1.0)


def bogenfenster(g, w, s, alt=.62, raum=0, br=1.66):
    """Erdgeschoss: Bogenfenster in kräftigem Quaderrahmen auf zwei Klötzen"""
    o = rf(g, w, s, br, 2.95, 4.55, ra=0, dep=.30, cols=3, rows=2, holz=WB, alt=alt, bank=0, kind='arch', raum=raum)
    archivolte(g, w, o, ra=.42, vor=.07, alt=alt)
    for q in (-1, 1):
        a, b = sorted((s + q * br / 2, s + q * (br / 2 + .42)))
        g.box(w, a, b, 2.78, 4.55, 0, .07, 'Stone', faces='flrb', age=alt, ash=1.0)
        a, b = sorted((s + q * (br / 2 + .02), s + q * (br / 2 + .46)))
        g.box(w, a, b, 2.28, 2.56, 0, .13, 'Stone', faces='flrb', c=.03, age=alt, ash=0)
    g.box(w, s - br / 2 - .50, s + br / 2 + .50, 2.55, 2.80, 0, .15, 'Stone', faces='flrtb', c=.03, age=alt, ash=0)
    return o


def weisse_achse(g, w, s, alt=.62, raum=0):
    """eine Achse der hellen Hofseite: Bogenfenster, Rechteck, Segmentgiebel, Ohrenrahmen"""
    r = lambda j: 1 if (raum + j * 3) % 7 == 1 else 0
    ops = [bogenfenster(g, w, s, alt, r(0))]
    ops.append(rf(g, w, s, 1.30, 8.45, 10.25, ra=.24, vor=.05, dep=.26, cols=2, rows=2, holz=WB, alt=alt, bank=.14, raum=r(1)))
    ops.append(rf(g, w, s, 1.35, 11.95, 14.45, ra=.10, vor=.05, dep=.28, cols=2, rows=3, holz=WB, alt=alt, bank=.16, raum=r(2)))
    segmentgiebel_(g, w, s, 1.35, 15.0, 0, alt)
    ops.append(ohren(g, w, s, 1.30, 16.55, 18.30, 0, alt, ra=.24, raum=r(3)))
    return ops


def glaszeile(g, w, s0, s1, y0=YG, y1=24.86, ein=.42):
    """Glasgeschoss hinter dem Hauptgesims: durchgehende Verglasung, davor türkisgrüne Schwerter alle 1,12 m, dunkler Dachrand"""
    v = V_(w, s0, s1, -ein)
    m = max(3, int(round(v.L / 1.12)))
    e = v.L / m
    ops = []
    for i in range(0, m, 5):                                                             # in Fünferfeldern: Der Glasshader kennt Räume bis 8 m
        a, b = i * e, min(m, i + 5) * e
        o = Op((a + b) / 2, b - a - .06, y0 + .08, y1 - .36)
        g.raum = 1 if (i // 5) % 3 == 1 else 0
        g.fenster(v, o, .06, frame=None, cols=min(m, i + 5) - i, rows=1, bar=.05, rahmen=.05, glas='GlasHaus', holz=GL, sill=False, **N0)
        ops.append(o)
    lochwand(g, v, 0, v.L, y0 - .06, y1, ops, mat=GL, **N0)
    for i in range(m + 1):
        s = min(max(i * e, .04), v.L - .04)
        g.box(v, s - .035, s + .035, y0 - .02, y1 - .14, 0, .50, GL, faces='flr', **N0)
    g.box(v, 0, v.L, y1 - .15, y1 + .06, -.10, .56, 'BlechDunkel', faces='flrtb', **N0)


def brueste(g, P, y, h=1.02, mat='Eisen'):
    """Stabgeländer entlang eines Linienzugs"""
    W = Wand(P)
    p = lambda s, e: (W.xz(s)[0], y + e, W.xz(s)[1])
    ecken = [float(c) for c in W.c]
    for a, b in zip(ecken, ecken[1:]):
        for e in (.10, h):
            g.tube(mat, [p(a, e), p(b - 1e-4, e)], .022 if e > .5 else .014, 5, **N0)
    n = max(1, int(W.L / 1.5))
    for i in range(n + 1):
        s = min(W.L - 1e-4, W.L * i / n)
        g.tube(mat, [p(s, 0), p(s, h)], .020, 5, **N0)
    vor, g.grp = g.grp, 'nah'
    for s in np.arange(.13, W.L, .13):
        g.tube(mat, [p(s, .10), p(s, h)], .008, 4, **N0)
    g.grp = vor


def rundbau(g, P, dx, br=1.12, ab=.9, alt=.55):
    """halbrunder Anbau: je Geschoss drei Fenster in einem steinernen Band, dazwischen heller Putz"""
    w = Wand(weich([P_(*p) for p in P], 5), glatt=True, ds=.42)
    m, hz = w.L / 2, dx + br / 2 + .40
    y = ab
    for j, (y0, y1) in enumerate(STOCK):
        za, zb = y0 - .34, y1 + .62
        g.rect(w, 0, w.L, y, za, 0, WEISS, age=.14, ash=0)
        for a, b in ((0, m - hz), (m + hz, w.L)):
            g.rect(w, a, b, za, zb, 0, WEISS, age=.14, ash=0)
        ops = [rf(g, w, m + q * dx, br, y0, y1, ra=.09, vor=.03, dep=.26, cols=2, rows=3 if j == 2 else 2, holz=WB, alt=alt, bank=0, raum=1 if (j + q) % 4 == 2 else 0) for q in (-1, 0, 1)]
        lochwand(g, w, m - hz, m + hz, za, zb, ops, mat='Stone', age=alt, ash=0)
        teil = w.teil(m - hz - .06, m + hz + .06)
        g.sweep('Stone', teil, [(0, za - .02), (.13, za + .02), (.15, za + .17), (0, za + .24)], caps=True, age=min(1, alt + .2), ash=0)
        g.sweep('Stone', teil, [(0, zb - .28), (.04, zb - .26), (.05, zb - .12), (.13, zb - .06), (.15, zb + .02), (0, zb + .07)], caps=True, age=min(1, alt + .2), ash=0)
        for q in (-1.5, -.5, .5, 1.5):                                                   # flache Pfeiler zwischen den Fenstern
            s = m + q * dx
            g.box(w, s - .11, s + .11, y0 - .08, y1 + .20, 0, .05, 'Stone', faces='flr', age=alt, ash=0)
            g.box(w, s - .15, s + .15, y1 + .18, y1 + .33, 0, .09, 'Stone', faces='flrtb', age=alt, ash=0)
        y = zb
    g.rect(w, 0, w.L, y, 19.2, 0, WEISS, age=.14, ash=0)
    sockel_(g, w, 0, w.L, ab)
    gurt(g, w)
    hauptgesims(g, w)
    return w


def glaswand(g, w, y0, y1, felder):
    """Vorhangfassade: Scheiben 0,86 m hoch mit waagerechten Fugen, je Geschoss ein eigener Raum"""
    ops = []
    Y = np.linspace(y0, y1, max(1, int(round((y1 - y0) / 4.1))) + 1)
    for j, (a, b) in enumerate(zip(Y, Y[1:])):
        o = Op(w.L / 2, w.L - .16, a + .05, b - .05)
        g.raum = (0, 1, 0, 0, 1, 0)[j % 6]
        g.fenster(w, o, .05, frame=None, cols=felder, rows=1, bar=.035, rahmen=.04, glas='GlasHaus', holz='Zink', sill=False, **N0)
        ops.append(o)
        n = int(round((b - a) / .86))
        for i in range(1, n):
            y = a + (b - a) * i / n
            g.box(w, .08, w.L - .08, y - .015, y + .015, -.05, .0, 'Zink', faces='ftb', **N0)
    lochwand(g, w, 0, w.L, y0, y1, ops, mat='Zink', **N0)


def osthof(g, O):
    """Hofseite des Ostflügels samt Anbauten; O = Wand der Ostfront"""
    w = Wand([O.xz(54.4, -26.7), O.xz(.05, -26.7)])                                      # vom Hof aus: links Norden
    lage = lambda x, z: float((np.array(P_(x, z)) - np.array(w.xz(0, 0))) @ np.array(w.t[0]))
    n0, s0 = lage(765.5, 275.3), lage(755.5, 292.8)                                      # dazwischen stehen die Anbauten
    ops = []
    for i, s in enumerate((2.3, 6.4, 10.6, s0 + 1.62, s0 + 5.65, s0 + 10.1)):
        ops += weisse_achse(g, w, s, raum=i)
    # südlich: Portal mit Bogenblende, enge Fensterreihe eines Treppenhauses
    p, t = s0 + 15.3, w.L - 2.0
    tuer, blende = Op(p, 1.9, .9, 3.45), Op(p, 1.9, 4.0, 5.05, 'arch')
    for o, tief, mat in ((tuer, .80, 'Edelstahl'), (blende, .16, 'TuerGrau')):
        g.fenster(w, o, tief, frame=None, glas=None, mat='Stone', age=.45, ash=0)
        S = o.ss()
        g.between(w, S, np.full(len(S), o.y0), o.hi(S) if o is blende else np.full(len(S), 3.45), -tief, mat, **N0)
        ops.append(o)
    g.box(w, p - .02, p + .02, .9, 3.45, -.80, -.77, 'Eisen', faces='flr', **N0)
    archivolte(g, w, blende, ra=.44, vor=.06, alt=.35)
    for q in (-1, 1):
        a, b = sorted((p + q * .95, p + q * 1.39))
        g.box(w, a, b, .9, 3.50, 0, .10, 'Stone', faces='flr', age=.35, ash=1.0)
        g.box(w, a, b, 3.95, 5.05, 0, .06, 'Stone', faces='flr', age=.35, ash=0)
    g.sweep('Stone', [(p - 1.48, 0), (p - 1.48, .10), (p + 1.48, .10), (p + 1.48, 0)], [(0, 3.48), (.03, 3.50), (.05, 3.72), (.13, 3.80), (.15, 3.92), (0, 3.98)], w=w, age=.45, ash=0)
    for y in (5.0, 7.75, 10.55, 13.35, 16.15):
        ops.append(rf(g, w, t, .80, y, y + .78, ra=.13, vor=.03, dep=.22, cols=1, rows=1, holz=WB, alt=.5, bank=.08, raum=2))
    ops.append(rf(g, w, t, .95, .9, 2.55, ra=.16, vor=.04, dep=.25, cols=1, rows=1, holz='TuerGrau', alt=.5, bank=0, kind='arch', raum=2))
    lochwand(g, w, 0, w.L, .9, 19.3, ops, mat=WEISS, age=.14, ash=0)
    for a, b in ((0, n0), (s0, p - 1.40), (p + 1.40, t - .65), (t + .65, w.L)):
        sockel_(g, w, a, b)
    gurt(g, w, 0, n0)
    gurt(g, w, s0, w.L)
    vor, g.grp = g.grp, 'nah'                                                            # flaches Putzfeld der geschlossenen Fläche
    for a, b, c, d in ((s0 + 12.4, s0 + 18.6, 18.3, 18.33), (s0 + 12.4, s0 + 18.6, 8.2, 8.23), (s0 + 12.4, s0 + 12.43, 8.2, 18.33), (s0 + 18.57, s0 + 18.6, 8.2, 18.33)):
        g.box(w, a, b, c, d, 0, .015, WEISS, faces='flrtb', age=.4, ash=0)
    g.grp = vor
    hauptgesims(g, w)
    glaszeile(g, w, 0, w.L)
    for s in (n0 - .3, s0 + .22, w.L - .4):
        rohr(g, w, s, 1.4, 19.1, .13, .06, 'BlechDunkel')
    for p_, q_ in (((54.4, -19.6), (54.4, -26.7)), ((.05, -26.7), (.05, -19.6))):
        v = Wand([O.xz(*p_), O.xz(*q_)])
        g.rect(v, 0, v.L, 1.0, 24.9, 0, WEISS, age=.3, ash=0)

    # Rundanbauten in Nord- und Südhof, je drei Fenster breit
    sued = [(743.6, 290.4), (744.0, 290.95), (744.7, 292.1), (745.8, 293.0), (747.1, 293.4), (748.5, 293.4), (749.8, 293.0), (750.9, 292.1), (751.6, 290.9)]
    nord = [(758.6, 276.0), (757.9, 274.7), (756.9, 273.8), (755.5, 273.3), (753.8, 273.4), (753.2, 273.75)]
    rundbau(g, sued, 1.95)
    rundbau(g, nord, 1.52, br=.98)
    # zurückliegendes Stück zwischen südlichem Rundbau und Ostflügel
    v = W_((751.6, 290.9), (755.5, 292.8))
    lochwand(g, v, 0, v.L, .9, 19.3, weisse_achse(g, v, v.L / 2, raum=5), mat=WEISS, age=.14, ash=0)
    sockel_(g, v, 0, v.L)
    gurt(g, v)
    hauptgesims(g, v)
    rohr(g, v, .10, 1.4, 19.1, .13, .06, 'BlechDunkel')
    # Glastreppenhaus im Nordhof, oben als Glasgang zwischen Turm und Glasgeschoss weitergeführt
    yo = 25.30
    glaswand(g, W_((765.4, 275.45), (760.7, 272.7)), 1.0, yo, 4)
    glaswand(g, W_((760.7, 272.7), (758.5, 276.15)), 1.0, yo, 3)
    glaswand(g, W_((758.5, 276.15), (756.0, 280.1)), YG - .05, yo, 4)
    glaswand(g, W_((756.4, 281.5), (761.2, 283.2)), YG - .05, yo, 4)
    G = [P_(*q) for q in ((765.6, 275.4), (760.7, 272.7), (756.0, 280.1), (755.6, 281.2), (761.4, 283.3))]
    deck(g, 'Blechdeck', G, yo + .04, age=.4, ash=0)
    g.sweep('BlechDunkel', G[:3], [(0, yo - .10), (.06, yo - .10), (.06, yo + .10), (-.16, yo + .10), (-.16, yo + .02)], caps=True, **N0)
    g.sweep('BlechDunkel', G[3:], [(0, yo - .10), (.06, yo - .10), (.06, yo + .10), (-.16, yo + .10), (-.16, yo + .02)], caps=True, **N0)
    # Kiesdächer mit Geländer; turmseitig 20 cm in den Schaft gezogen
    tm = np.array(P_(*TURM))
    ein = lambda q: tuple(np.array(P_(*q)) + (tm - P_(*q)) / np.linalg.norm(tm - P_(*q)) * .30)
    kies = [P_(*q) for q in sued[1:]] + [P_(755.5, 292.8), P_(756.7, 291.0), P_(761.4, 283.2)] + [ein(q) for q in ((756.4, 281.5), (752.4, 288.6), (744.6, 290.8))]
    deck(g, 'Kies', kies, YG - .06, age=.4, ash=0)
    deck(g, 'Kies', [P_(*q) for q in nord] + [ein((754.2, 273.7)), ein((756.0, 280.1)), P_(756.1, 280.0)], YG - .06, age=.4, ash=0)
    innen = lambda L, e: [tuple(np.array(P_(*q)) + (tm - P_(*q)) / np.linalg.norm(tm - P_(*q)) * e) for q in L]
    brueste(g, innen(sued[1:] + [(755.2, 292.4)], .28), YG - .06)
    brueste(g, innen(nord[:-1], .28), YG - .06)


def osthof_kollision(g, O):
    R = lambda *P: [P_(*p) for p in P]
    g.kol(R((744.0, 290.9), (745.8, 293.0), (748.5, 293.4), (749.8, 293.0), (751.6, 290.9), (755.5, 292.8), (765.5, 275.3), (760.7, 272.7), (756.0, 280.1), (752.4, 288.6)), .5, 20.72)
    g.kol(R((758.6, 276.0), (756.9, 273.8), (753.8, 273.4), (754.2, 273.7), (756.0, 280.1)), .5, 20.72)


# ---------------------------------------------------------------- Zwischenbau westlich des Turms
STEG_N, STEG_S = ((739.85, 272.05), (734.0, 270.98)), ((731.25, 277.85), (735.75, 278.45))
BR, YB = 2.70, 3.45


def steg(g, alt=.62):
    """steinerner Zwischenbau über der Durchfahrt vom Süd- in den Nordhof: drei Geschosse mit dreiteiligen Fenstern, niedrige Attika"""
    N, S_ = W_(*STEG_N), W_(*STEG_S)
    for w in (N, S_):
        m = w.L / 2
        o = Op(m, BR, .8, YB, 'arch')
        laibung(g, w, o, .9, age=alt)
        archivolte(g, w, o, ra=.44, vor=.07, alt=alt)
        ops = [o]
        for j, (y0, y1) in enumerate(((8.35, 10.05), (11.95, 14.45), (16.45, 18.20), (21.25, 22.15))):
            b = 1.02 if w is N else .92
            for q in (-1, 0, 1):
                ops.append(rf(g, w, m + q * b, b - .26, y0, y1, ra=.12, vor=.03, dep=.26, cols=2, rows=1 if j == 3 else 3 if j == 1 else 2, holz=WB, alt=alt, bank=0, raum=1 if j == 1 else 0))
            hb = 1.5 * b + .10
            g.sweep('Stone', w.teil(m - hb, m + hb), [(0, y0 - .32), (.06, y0 - .30), (.16, y0 - .20), (.17, y0 - .10), (0, y0 - .04)], caps=True, age=min(1, alt + .2), ash=0)
            if j < 3:
                g.sweep('Stone', w.teil(m - hb, m + hb), [(0, y1 + .16), (.05, y1 + .18), (.07, y1 + .34), (.18, y1 + .42), (.19, y1 + .50), (0, y1 + .56)], caps=True, age=min(1, alt + .2), ash=0)
        lochwand(g, w, 0, w.L, .8, 22.95, ops, age=alt, ash=1.0)
        gurt(g, w)
        hauptgesims(g, w, konsolen=False)
        g.sweep('Stone', w.teil(0, w.L), [(0, 22.55), (.05, 22.58), (.09, 22.70), (.26, 22.80), (.28, 22.96), (-.05, 23.02)], caps=True, age=min(1, alt + .15), ash=0)
        x, z = w.xz(m, .02)
        g.fig('rh_kartusche', x, YB + BR / 2 + .72, z, w.yaw(m), 1.05, 'Stone')
    # Tonne und Seitenwände der Durchfahrt
    c0, c1 = N.xz(N.L / 2, -.9), S_.xz(S_.L / 2, -.9)
    ax = Wand([c0, c1])
    q_ = lambda c, u: (c[0] + ax.n[0][0] * u, c[1] + ax.n[0][1] * u)
    th = np.linspace(0, math.pi, 13)
    r = BR / 2
    V = np.array([[(q_(c, r * math.cos(t))[0], YB + r * math.sin(t), q_(c, r * math.cos(t))[1]) for c in (c0, c1)] for t in th])
    M = np.array([[(-ax.n[0][0] * math.cos(t), -math.sin(t), -ax.n[0][1] * math.cos(t))] * 2 for t in th])
    g.grid('PutzCreme', V, M, np.stack(np.meshgrid(th * r, [0, ax.L], indexing='ij'), -1), age=.5, ash=0)
    for u in (-r, r):
        P = [q_(c0, u), q_(c1, u)]
        v = Wand(P)
        if (np.array(q_(c0, 0)) - np.array(P[0])) @ np.array(v.n[0]) < 0:
            v = Wand(P[::-1])
        g.rect(v, 0, v.L, .8, YB, 0, 'Stone', age=alt, ash=1.0)
    R = [P_(*STEG_N[0]), P_(*STEG_N[1]), P_(*STEG_S[0]), P_(*STEG_S[1])]
    deck(g, 'Blechdeck', R, 22.98, age=.45, ash=0)
    g.rect(S_, S_.L, S_.L + 1.5, .8, 22.98, 0, 'Stone', age=alt, ash=1.0)                # Anschluss an die Turmwand


def steg_kollision(g):
    N, S_ = W_(*STEG_N), W_(*STEG_S)
    r = BR / 2
    a0, a1, b0, b1 = N.xz(N.L / 2 - r), N.xz(N.L / 2 + r), S_.xz(S_.L / 2 - r), S_.xz(S_.L / 2 + r)
    g.kol([N.xz(0), a0, b1, S_.xz(S_.L)], .5, 22.9)
    g.kol([a1, N.xz(N.L), S_.xz(0), b0], .5, 22.9)
    g.kol([N.xz(0), N.xz(N.L), S_.xz(0), S_.xz(S_.L)], YB + r, 22.9)


def tor_(g, w, s, br=3.0):
    """Durchfahrt mit dunklem Tor in der Tiefe"""
    o = Op(s, br, .9, 3.3, 'arch')
    laibung(g, w, o, 1.6, age=.5)
    archivolte(g, w, o, ra=.40, vor=.05, alt=.5)
    S_ = o.ss()
    g.between(w, S_, np.full(len(S_), .9), o.hi(S_), -1.6, 'TuerDunkel', **N0)
    return o
