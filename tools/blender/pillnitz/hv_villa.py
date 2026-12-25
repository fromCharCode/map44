"""Königliche Villa in Hosterwitz (Sommersitz des Prinzen Georg, um 1836, später aufgestockt): dreigeschossiger Putzbau mit Fugenschnitt an den Seitenfeldern,
türkisfarbenen Klappläden und verglastem Altan über der Quadermauer an der Dresdner Straße.
Rahmen: +z blickt zur Straße. Grundriss aus dem Stadtmodell, Höhen aus DOM1 und zwei Fotos, Achsen der Straßenseite aus der Fluchtung der Fotos.
Angenommen: Rückseite, hinterer Teil der Langseiten jenseits der dritten Achse"""
from pillib import *

INFO = info('hv_villa.glb', 'Königliche Villa Hosterwitz', x=9604.4, z=4060.1, yaw=-45.0, boden=23.2, flut=.35)
X0, X1, Z0, Z1 = -8.35, 8.25, -13.65, 13.65
YG, YS, Y1, Y2, YT = 21.2, 23.12, 26.80, 31.72, 34.72            # Wandfuß, Sockel, Gurt über Erd- und erstem Obergeschoss, Traufe
PUTZ, STEIN, LADEN = 'PiWeiss', 'PiSandGrau', 'PiLadenTuerkis'
M = dict(age=.4, ash=0)


def f_(g, w, s, br, y0, y1, laden='offen', rows=3, seiten=(-1, 1), hut=False, tuer=False):
    if hut:
        g.sweep(STEIN, [(s - br / 2 - .32, 0), (s + br / 2 + .32, 0)], [(0, y1 + .42), (.05, y1 + .44), (.18, y1 + .60), (.20, y1 + .68), (0, y1 + .74)], w=w, caps=True, **M)
    return fenster(g, w, s, br, y0, y1, fasche=(STEIN, .13), dep=.18, cols=2, rows=rows, holz='PiRahmenHell', laden=laden, aussen=LADEN, innen=LADEN, seiten=seiten, bank=not tuer)


def achse(g, w, s, hut=False, seiten=(-1, 1), zu=False, tuer=False):
    return [f_(g, w, s, 1.04, 23.62, 25.72, 'zu' if zu else 'offen', 4, seiten), f_(g, w, s, 1.06, 26.92 if tuer else 27.62, 29.74, 'offen', 5 if tuer else 4, seiten, hut, tuer), f_(g, w, s, 1.0, 30.98 if tuer else 31.92, 33.38, 'offen', 4 if tuer else 2, seiten, False, tuer)]


def wand(g, a, b, ops, felder):
    w = Wand([a, b])
    ops = ops(w)
    lochwand(g, w, 0, w.L, YG, YT - .3, ops, mat=PUTZ, age=.3, ash=0)
    g.sweep('PiStein', [(0, 0), (w.L, 0)], [(.07, YG), (.07, YS - .06), (0, YS)], w=w, age=.6, ash=.2)
    for s0, s1 in felder:                                        # Seitenfelder mit Fugenschnitt
        for y0, y1 in ((YS + .1, Y1 - .25), (Y1 + .1, Y2 - .12), (Y2 + .1, YT - .75)):
            nuten(g, w, s0, s1, y0, y1, ops=ops, rand=.16, h=.42, br=.03, mat='PiSandGrau')
        if not lmlib.GROB:
            for s in (s0, s1):
                if .2 < s < w.L - .2:
                    g.rect(w, s - .015, s + .015, YS, YT - .7, .004, 'PiSandGrau', **M)
    return w


def balkon(g, w, s, y, b=1.35, t=1.25):
    P = [w.xz(s - b, 0), w.xz(s - b, t), w.xz(s + b, t), w.xz(s + b, 0)]
    g.sweep('PiZinkGrau', P, [(0, y - .16), (0, y)], smooth=False, **N0)
    for yy, n in ((y, 1), (y - .16, -1)):
        g.poly('PiZinkGrau', [(x, yy, z) for x, z in P], n=(0, n, 0), **N0)
    if not lmlib.FLACH:
        for h in (.12, 1.02):
            g.tube('PiZink', [(x, y + h, z) for x, z in P], .022, 4, **N0)
    if not lmlib.GROB:
        g.grp, vor = 'nah', g.grp
        v = Wand(P)
        for i in range(int(v.L / .125) + 1):
            x, z = v.xz(min(v.L, i * .125), -.0)
            g.tube('PiZink', [(x, y, z), (x, y + 1.0, z)], .008, 3, **N0)
        g.grp = vor


def altan(g):
    """verglaster Vorbau: Eckpfeiler und zwei Säulen aus Sandstein auf der Mauerbrüstung, darüber die Terrasse mit Stabgeländer"""
    a, b, z = -3.75, 4.05, 17.0
    P = [(a, Z1), (a, z), (b, z), (b, Z1)]
    for y0, y1, v in ((YG, 23.15, .14), (23.15, 23.95, .06)):
        g.sweep(STEIN, P, [(v, y0), (v, y1 - .06), (v - .06, y1), (-.45, y1)], smooth=False, age=.55, ash=0)
    f = Wand([(a, z), (b, z)])
    n = 3
    S = [.26 + (f.L - .52) * i / n for i in range(n + 1)]
    for i, s in enumerate(S):
        x, zz = f.xz(s, -.26)
        if i in (0, n):
            for q in ((x, zz), (x, Z1 + .16)):
                E = [(q[0] - .25, q[1] + .25), (q[0] + .25, q[1] + .25), (q[0] + .25, q[1] - .25), (q[0] - .25, q[1] - .25)] if q[1] == zz else [(q[0] - .22, Z1 + .3), (q[0] + .22, Z1 + .3), (q[0] + .22, Z1), (q[0] - .22, Z1)]
                g.sweep(STEIN, E, [(.05, 23.95), (.05, 24.08), (0, 24.12), (0, 26.02), (.05, 26.06), (.08, 26.18), (.08, 26.26)], closed=True, smooth=False, **M)
        else:
            g.lathe(STEIN, (x, zz), [(.27, 23.95), (.27, 24.05), (.21, 24.12), (.21, 24.8), (.175, 25.98), (.20, 26.02), (.20, 26.06), (.28, 26.18), (.28, 26.26)], 8 if lmlib.GROB else 14, **M)
    g.sweep(STEIN, P, [(-.5, 26.24), (0, 26.24), (0, 26.46), (.05, 26.48), (.05, 26.54), (.22, 26.66), (.26, 26.72), (.26, 26.82), (0, 26.86)], age=.45, ash=0)
    g.poly(PUTZ, [(x, 26.3, zz) for x, zz in P], n=(0, -1, 0), **M)
    g.poly('PiPlatten', [(x, 26.87, zz) for x, zz in P], n=(0, 1, 0), **M)
    # Verglasung hinter den Säulen
    I = Wand([(a + .42, Z1), (a + .42, z - .55), (b - .42, z - .55), (b - .42, Z1)])
    g.grp, vor = 'glas', g.grp
    g.rect(I, 0, I.L, 23.95, 26.28, 0, 'PiGlasFern' if lmlib.FLACH else 'PiGlasKlar', **N0)
    g.grp = vor
    if not lmlib.FLACH:
        c = [0.0, z - .55 - Z1, z - .55 - Z1 + b - a - .84, I.L]
        for u, v, m in ((c[0], c[1], 3), (c[1], c[2], 6), (c[2], c[3], 3)):
            for i in range(m + (1 if v == I.L or v == c[2] else 0)):
                s = u + (v - u) * i / m
                x, zz = I.xz(min(I.L, s))
                g.tube('PiRahmenHell', [(x, 23.95, zz), (x, 26.28, zz)], .04, 4, **N0)
        for y in (23.98, 25.92, 26.25):
            g.tube('PiRahmenHell', [(x, y, zz) for x, zz in ((a + .42, Z1), (a + .42, z - .55), (b - .42, z - .55), (b - .42, Z1))], .035, 4, **N0)
    g.poly('PiPlatten', [(a, 23.6, Z1), (a, 23.6, z - .4), (b, 23.6, z - .4), (b, 23.6, Z1)], n=(0, 1, 0), **M)
    # Terrassenbrüstung
    for x, zz in ((a + .28, z - .28), (b - .28, z - .28), (a + .28, Z1 + .30), (b - .28, Z1 + .30)):
        E = [(x - .28, zz + .28), (x + .28, zz + .28), (x + .28, zz - .28), (x - .28, zz - .28)]
        g.sweep(STEIN, E, [(0, 26.84), (0, 27.78), (.05, 27.82), (.05, 27.92), (-.05, 27.95)], closed=True, smooth=False, **M)
        g.poly(STEIN, [(p, 27.95, q) for p, q in E], n=(0, 1, 0), **M)
    v = Wand([(a + .28, Z1 + .5), (a + .28, z - .28), (b - .28, z - .28), (b - .28, Z1 + .5)])
    gelaender(g, v, .1, v.L - .1, 26.87, h=.92, mat='PiGitterGrau', holm='BlechDunkel')
    g.kol([(a, z), (b, z), (b, Z1), (a, Z1)], YG, 26.87)


def strassenmauer(g):
    """Quadermauer an der Straße, oben Lagen aus Quadern, mit Deckplatte und Torpfeiler"""
    z = 16.75
    for x0, x1 in ((-10.4, -3.75), (4.05, 15.6)):
        P = [(x0, z + .22), (x1, z + .22), (x1, z - .22), (x0, z - .22)]
        g.sweep('PiMauer', P, [(.02, 20.4), (0, 23.62)], closed=True, smooth=False, uvy=True, age=.45, ash=.3)
        g.sweep('PiStein', P, [(-.02, 23.60), (.06, 23.62), (.06, 23.74), (-.05, 23.80)], closed=True, smooth=False, age=.7, ash=0)
        g.poly('PiStein', [(x, 23.80, q) for x, q in P], n=(0, 1, 0), age=.7, ash=0)
        g.kol(P, 20.4, 23.8)
    x = -10.75
    E = [(x - .35, z + .35), (x + .35, z + .35), (x + .35, z - .35), (x - .35, z - .35)]
    g.sweep(STEIN, E, [(0, 20.4), (0, 24.05), (.08, 24.12), (.10, 24.30), (.10, 24.42), (-.1, 24.50)], closed=True, smooth=False, age=.5, ash=0)
    g.poly(STEIN, [(p, 24.50, q) for p, q in E], n=(0, 1, 0), **M)


def dach(g):
    R = [(X0, Z1), (X1, Z1), (X1, Z0), (X0, Z0)]
    g.sweep(PUTZ, R, [(0, YT - .78), (.05, YT - .76), (.05, YT - .62), (0, YT - .60)], closed=True, **M)
    g.sweep(STEIN, R, [(0, YT - .46), (.06, YT - .44), (.10, YT - .32), (.28, YT - .26), (.30, YT - .12), (.42, YT - .04), (.46, YT + .04), (.46, YT + .10)], closed=True, age=.35, ash=0)
    if not lmlib.GROB:
        for i in range(2):                                       # Zahnschnitt an Straßen- und Rückseite
            w = Wand([R[2 * i], R[2 * i + 1]])
            for j in range(int(w.L / .30)):
                s = .15 + j * .30
                g.box(w, s - .07, s + .07, YT - .42, YT - .30, 0, .17, STEIN, faces='flrb', **M)
    for y, m in ((Y1, .16), (Y2, .09)):
        g.sweep(STEIN, R, [(0, y - m), (m * .5, y - m + .02), (m, y - .02), (m, y + .03), (0, y + .08)], closed=True, **M)
    g.sweep('BlechDunkel', R, [(.46, YT + .08), (.52, YT + .09), (.52, YT + .16), (.40, YT + .17)], closed=True, **N0)
    zeltdach(g, X0, Z0, X1, Z1, [(-.50, -.50, YT + .14), (1.2, 1.2, 35.24), (2.9, 2.9, 35.62)], 'PiSchiefer')
    P = [(X0 + 2.9, Z1 - 2.9), (X1 - 2.9, Z1 - 2.9), (X1 - 2.9, Z0 + 2.9), (X0 + 2.9, Z0 + 2.9)]
    g.poly('PiZinkGrau', [(x, 35.62, z) for x, z in P], n=(0, 1, 0), **N0)
    Q = [(-3.0, 9.4), (5.0, 9.4), (5.0, 5.2), (-3.0, 5.2)]       # Aufbau über dem Treppenhaus nach DOM1
    g.sweep('PiZinkGrau', Q, [(0, 35.6), (0, 36.62), (.10, 36.64), (.10, 36.76), (-.2, 36.78)], closed=True, smooth=False, **N0)
    g.poly('PiZinkGrau', [(x, 36.77, z) for x, z in Q], n=(0, 1, 0), **N0)


def bau():
    g = Geo()
    c = (X1 - X0) / 2
    def vorn(w):
        o = achse(g, w, 2.45, True) + achse(g, w, w.L - 2.45, True)
        for i in (-1, 0, 1):
            s = c + 2.25 * i
            o += [fenster(g, w, s, 1.06, 23.62, 25.72, fasche=(STEIN, .13), dep=.18, rows=4, holz='PiRahmenHell'), f_(g, w, s, 1.06, 26.90, 29.74, None if i == 0 else 'offen', 5, (i,), True, True), f_(g, w, s, 1.0, 31.92, 33.38, 'offen', 2)]
        return o
    wand(g, (X0, Z1), (X1, Z1), vorn, ((.05, 4.4), (2 * c - 4.4, 2 * c - .05)))
    wand(g, (X1, Z0), (X0, Z0), lambda w: [o for s in (2.45, c - 2.25, c, c + 2.25, w.L - 2.45) for o in achse(g, w, s)], ((.05, 1.2), (2 * c - 1.2, 2 * c - .05)))
    S = (2.95, 6.05, 9.1, 14.6, 18.0, 21.3, 24.6)
    for q in (-1, 1):
        l = lambda s: s if q > 0 else Z1 - Z0 - s
        a, b = ((X1, Z1), (X1, Z0)) if q > 0 else ((X0, Z0), (X0, Z1))
        felder = [tuple(sorted((l(u), l(v)))) for u, v in ((.05, 1.2), (10.1, 11.3), (26.1, 27.25))]
        w = wand(g, a, b, lambda w: [o for i, s in enumerate(S) for o in achse(g, w, l(s), tuer=i in (3, 6))], felder)
        for s in (14.6, 24.6):
            for y in (26.88, 30.94):
                balkon(g, w, l(s), y)
        if not lmlib.FLACH:
            x, z = w.xz(l(.35), .10)
            g.tube('PiZinkGrau', [(x + .30 * q, YT + .02, z), (x, YT - .8, z), (x, 23.0, z)], .055, 6, **N0)
    dach(g)
    altan(g)
    strassenmauer(g)
    g.kol([(X0, Z1), (X1, Z1), (X1, Z0), (X0, Z0)], YG, YT)
    return entdoppeln(g)


def strahler():
    return []
