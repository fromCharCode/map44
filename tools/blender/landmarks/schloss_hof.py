"""Residenzschloss, Großer Schlosshof: Sgraffitowände mit umlaufendem Titel des Kurfürsten Moritz, vier Treppentürme, Hofgiebel,
Loggia (Altan) vor dem Hausmannsturm, Südportal, Wandbrunnen, dazu das Dach des Südflügels.

Bildprogramm frei gezeichnet (schloss_bilder.py), Gliederung und Achsen nach Fotos von 2012 bis 2025. Geschosshöhen aus zwei
eingemessenen Fotos vom April 2025, Traufen und Firste aus der Befliegung.
"""
import math

import lmlib
import numpy as np

from schloss_teile import *

INFO = {"file": "schloss_hof.glb", **LAGE, "teilhoehe": 16.0, "zelle": 34.0,
        "notes": "Residenzschloss: Großer Schlosshof mit Sgraffito, Treppentürmen, Loggia."}
HS = 'HofStein'
RH = [(.24, 0), (.24, .04), (.18, .07), (.06, .06), (.04, .03), (0, .02)]
TH = TRAUFE_HOF
FLACH_S = 27.9                                              # Südflügel: ab hier liegt hinter der Hofschräge ein flaches Dach
STEIL_W, STEIL_O, STEIL_S = (FIRST - TH) / 11.05, (FIRST_O - TH) / 8.05, (FLACH_S - TH) / 5.1


def hofwand(g, w, achsen, zeile=None, s_schrift=0.0, x=0.0, eg=None, tuer=(), start=0, portal=(), loch=()):
    """Wand des Schlosshofs mit ganzer Bildfolge; achsen: (s, Typ); eg: eigene Achsen im Erdgeschoss; portal: freigehaltene Bereiche (s0, s1, y1);
    loch: Aussparungen (s, Breite, y0, y1) hinter vorgesetzten Portalen"""
    L = w.L
    aus = lambda y0, y1: [Op(s, b, max(a, y0), min(e, y1)) for s, b, a, e in loch if a < y1 - .02 and e > y0 + .02]
    K = dict(age=.12, ash=0.0)
    frei = lambda s, y: not any(a < s < b and y < h for a, b, h in portal)
    # Erdgeschoss mit Diamantquadern
    ops = []
    for a in eg or achsen:
        if not frei(a[0], 2):
            continue
        ops += fensterpaar(g, w, a[0], a[1], 1.25, 1.5, 4.0, .75)
    for o in ops:
        g.fenster(w, o, .35, frame=RH, cols=2, rows=3, bar=.04, holz='FrameBraun', mat=HS, **K)
        for i in range(1, 6):
            g.box(w, o.a + o.w * i / 6 - .012, o.a + o.w * i / 6 + .012, o.y0, o.y1, -.06, -.035, 'Gruen', faces='flr', age=0, ash=0)
        for i in range(1, 9):
            y = o.y0 + (o.y1 - o.y0) * i / 9
            g.box(w, o.a, o.b, y - .012, y + .012, -.065, -.04, 'Gruen', faces='ftb', age=0, ash=0)
    T = []
    for s, b, art in tuer:
        o = Op(s, b, -1.0, 2.0 if art == 'arch' else 2.7, art)
        g.fenster(w, o, .5, frame=[(.30, 0), (.30, .06), (.22, .10), (.05, .08), (0, .03)], glas=None, mat=HS, **K)
        q = o.ss()
        g.between(w, q, o.lo(q), o.hi(q), -.45, 'Wood', age=0, ash=0)
        g.scheibe(w, s, o.top + .12, [(.16, .06), (.16, .16), (.08, .18), (0, .14)], 9, HS, **K)
        T.append(Op(s, b, .5, o.y1, art))
    putz_sg(g, w, 0, L, -1.4, .55, [Op(t.c, t.w, -1.4, .55) for t in T] + aus(-1.4, .55), .03)
    # elf Lagen zu 46 cm: das Band der Textur hat acht, darüber folgen noch einmal die ersten drei
    tapete(g, w, 0, L, .55, 4.23, ops + [Op(t.c, t.w, .55, t.y1, t.kind) for t in T] + aus(.55, 4.23), 'quader', x)
    tapete(g, w, 0, L, 4.23, 5.61, aus(4.23, 5.61), 'quader', x, y_ab=0.0)
    zug(g, w, 0, L, [(0, 5.58), (.05, 5.61), (.05, 5.71), (0, 5.74)], HS, **K)
    sgraf(g, w, 0, L, 5.72, 6.90, 'kassetten', x, L * .95 / 1.18, d=.005)
    zug(g, w, 0, L, [(0, 6.86), (.06, 6.90), (.10, 7.00), (.10, 7.08), (0, 7.14)], HS, **K)
    # Obergeschosse: helle Wand, Fensterpaare, dazwischen Bildfelder
    for k, (y0, y1, ya, yb, band) in enumerate(((7.08, 11.05, 7.75, 10.60, 'og1'), (12.55, 17.2, 13.25, 16.80, 'og2'))):
        ops, gr = [], []
        for a in achsen:
            if not frei(a[0], ya + .5):
                gr.append((a[0] - 2.6, a[0] + 2.6))
                continue
            oo = fensterpaar(g, w, a[0], a[1], (1.25, 1.34)[k], ya, yb, (.65, .56)[k])
            for o in oo:
                g.fenster(w, o, .30, frame=RH, cols=2, rows=4, bar=.04, rahmen=.075, holz='FrameGruen', mat=HS, **K)
                for q in (o.a - .13, o.b + .13):
                    g.scheibe(w, q, (ya + yb) / 2, [(.075, .05), (.075, .09), (0, .11)], 9, HS, **K)
                g.scheibe(w, o.c, yb + .12, [(.075, .05), (.075, .09), (0, .11)], 9, HS, **K)
            ops += oo
            gr.append((oo[0].a - .28, oo[-1].b + .28))
        putz_sg(g, w, 0, L, y0, y1, ops + aus(y0, y1))
        gr.sort()
        kanten = [.12] + [v for p in gr for v in p] + [L - .12]
        for i in range(0, len(kanten), 2):
            a, b = kanten[i], kanten[i + 1]
            if b - a > .75:
                m = (a + b) / 2
                nr = (start + i // 2 + k * 3) % 8
                # Die Bildfelder reichen vom Sohlbank- bis zum Sturzgesims; die Zeichnung wächst in Breite und Höhe gleich
                h = (3.05, 3.80)[k]
                f = h / 2.9
                ym = (ya + yb) / 2
                n = 1 if b - a < 3.0 * f else int((b - a) / (1.9 * f))
                for j in range(n):
                    c = a + (b - a) * (j + .5) / n
                    q = min((b - a) / n - .12, 2.0 * f)
                    sgraf(g, w, c - q / 2, c + q / 2, ym - h / 2, ym + h / 2, band, ((nr + j) % 8) * 2.0 + (2.0 - q / f) / 2, q / f, d=.012)
    sgraf(g, w, 0, L, 11.05, 12.45, 'triton', x * 1.3 + 3, L * 1.3 / 1.40, d=.005)
    zug(g, w, 0, L, [(0, 12.42), (.05, 12.46), (.10, 12.54), (.10, 12.62), (0, 12.66)], HS, **K)
    zahnschnitt(g, w, 0, L, 12.78, .20, .20, .035, .0, .42, HS, age=.12)
    zug(g, w, 0, L, [(0, 10.95), (.05, 10.99), (.05, 11.07), (0, 11.10)], HS, **K)
    # Inschrift und Traufgesims
    putz_sg(g, w, 0, L, 17.15, 18.05, (), .004, True)
    if zeile is not None:
        schrift(g, w, s_schrift, 17.18, zeile, d=.02, h=.92)
    zug(g, w, 0, L, [(0, 17.08), (.05, 17.11), (.05, 17.18), (0, 17.21)], HS, **K)
    zug(g, w, 0, L, [(p, y + 3.9) for p, y in ((0, 13.95), (.06, 14.0), (.06, 14.12), (.14, 14.2), (.42, 14.3), (.42, 14.44), (.52, 14.56), (.54, 14.68), (-.2, 14.76))], HS, **K)
    zahnschnitt(g, w, 0, L, 18.0, .12, .13, .12, .05, .30, HS, age=.12)


def giebelbild(titel=None):
    """Sgraffito eines Hofgiebels, Stufe für Stufe"""
    def male(g, w, i, a, e, y0, y1, ops, d):
        K = dict(age=.12, ash=0.0)
        b, m = e - a, (a + e) / 2
        if i == 'drei':
            sgraf(g, w, m - b * .27, m + b * .27, y0 + .10, y0 + .52, 'ranke', 2.0, d=d + .012)
            sgraf(g, w, m - .42, m + .42, y0 + .55, y0 + .55 + b * .16, 'hoch', 8.6 + .1, 1.0, d=d + .012)
            return
        putz_sg(g, w, a, e, y0, y1, ops, d, i == 2)
        xs = sorted({round(o.c, 2) for o in ops})
        br = .34
        for q in (a + br / 2, e - br / 2):
            g.box(w, q - br / 2, q + br / 2, y0, y1, d, d + .07, HS, faces='flr', **K)
            sgraf(g, w, q - br / 2 + .04, q + br / 2 - .04, y0 + .15, y1 - .15, 'hoch', (int(abs(q) * 3) % 6) * .7 + .04, .62, d=d + .078)
        if i == 0:
            sgraf(g, w, a + br, e - br, y1 - .78, y1 - .02, 'ranke', a % 9, d=d + .012)
            if titel is not None:
                bt = min(b - 1.0, SCHRIFT[titel][1])
                s0 = m - bt / 2
                t = SCHRIFT[titel][1] + .5
                bild(g, w, s0, s0 + bt, y0 + .02, y0 + .50, 'SchlossSchrift', 0, t * SCHRIFT_PXM / 4096, (titel * SCHRIFT_H * SCHRIFT_PXM + 14) / 1024, ((titel + 1) * SCHRIFT_H * SCHRIFT_PXM - 14) / 1024, d + .02)
        yf0, yf1 = y0 + (.55 if titel is not None and i == 0 else .14), y1 - (.84 if i == 0 else .14)
        kan = [a + br + .05] + [v for x in xs for v in (x - .85, x + .85)] + [e - br - .05]
        j = 0
        for p, q in zip(kan[::2], kan[1::2]):
            f = q - p
            if f < .5:
                continue
            h = yf1 - yf0
            q2 = min(f, h * .69 if i == 0 else 1.4 * h / 2.9 + .6)
            c = (p + q) / 2
            if i == 0:
                sgraf(g, w, c - q2 / 2, c + q2 / 2, yf0, yf1, 'og2', ((j * 3 + int(a)) % 8) * 2.0 + .02, 1.96, d=d + .012)
            elif i == 1:
                art = 7.0 if abs(c - m) < 1 else 4.2 + 1.4 * (j % 2)
                q2 = min(f, h * 1.4 / 2.9)
                sgraf(g, w, c - q2 / 2, c + q2 / 2, yf0, yf1, 'hoch', art + .01, 1.38, d=d + .012)
            else:
                sgraf(g, w, c - f / 2, c + f / 2, y1 - .62, y1 - .05, 'ranke', 1.0, d=d + .012)
            j += 1
        if i == 2:
            sgraf(g, w, a + br + .1, e - br - .1, y0 + .05, y0 + .55, 'ranke', 5.0, d=d + .012)
    return male


def hofgiebel(g, w, s, b, titel=None, fenster=3, figur=None, h=(4.1, 3.7, 3.2)):
    """dreistufiger Hofgiebel in Weiß und Grau"""
    e = b / 2
    f0 = {3: [(-e * .60, 1.15, 1.0, 2.9), (-e * .60 + 1.45, 1.15, 1.0, 2.9), (-.72, 1.15, 1.0, 2.9), (.72, 1.15, 1.0, 2.9), (e * .60 - 1.45, 1.15, 1.0, 2.9), (e * .60, 1.15, 1.0, 2.9)],
          2: [(-e * .52, 1.05, 1.0, 2.9), (-e * .52 + 1.35, 1.05, 1.0, 2.9), (e * .52 - 1.35, 1.05, 1.0, 2.9), (e * .52, 1.05, 1.0, 2.9)],
          1: [(-.66, 1.05, 1.0, 2.9), (.66, 1.05, 1.0, 2.9)]}[fenster]
    q = b * .30
    f1 = [(-q * .72, .72, .9, 2.2, 'arch'), (-q * .72 + .95, .72, .9, 2.2, 'arch'), (q * .72 - .95, .72, .9, 2.2, 'arch'), (q * .72, .72, .9, 2.2, 'arch')] if b > 11 else [(-.5, .7, .9, 2.2, 'arch'), (.5, .7, .9, 2.2, 'arch')]
    giebel(g, w, s, TH, [(b, h[0], f0), (b * .60, h[1], f1), (b * .32, h[2], [(-.8, .8, 1.0, 1.8, 'oval'), (.8, .8, 1.0, 1.8, 'oval')] if b > 11 else [])],
           mat=HS, sg=giebelbild(titel), holz='FrameGruen', age=.12, dach=(8.0 if w.n[0][0] < -.5 else 9) if b > 11 else 6, dachfuss=3.1 if b > 11 else 0.0, spitze=(figur or 'heil_g', 2.1, 'Gold') if b > 11 else 'obelisk', schulter='kugel' if b < 11 else 'obelisk', drei=(1.2, .3))


def suedgiebel(g, w, s):
    """kleiner Giebel der Hofsüdseite: Rankenband, Fensterpaar zwischen dem kurfürstlichen und dem sächsischen Wappen, darüber
    ein schmales Geschoss mit zwei Bogenfenstern und ein Aufsatz mit Dreiecksgiebel (Foto vom April 2025)"""
    K = dict(age=.12, ash=0.0)
    W, zeigen = 8.7, []

    def male(g, w, i, a, e, y0, y1, ops, d):
        m = (a + e) / 2
        if i == 'drei':
            sgraf(g, w, m - .5, m + .5, y0 + .06, y0 + .26, 'ranke', 2.0, 4.0, d=d + .012)
            return
        putz_sg(g, w, a, e, y0, y1, ops, d)
        if i == 0:
            sgraf(g, w, a + .55, e - .55, y0 + .08, y0 + .78, 'ranke', a % 7, (e - a - 1.1) * .8 / .70, d=d + .012)
            sgraf(g, w, a + .55, e - .55, y1 - 1.0, y1 - .12, 'ranke', a % 5 + 2, (e - a - 1.1) * .8 / .88, d=d + .012)
            for q in (a + .26, a + .26 + .50 - .02, e - .26, e - .26 - .50 + .02)[::2]:
                g.box(w, q - .24, q + .24, y0, y1, d, d + .07, HS, faces='flr', **K)
                sgraf(g, w, q - .18, q + .18, y0 + .9, y1 - 1.1, 'hoch', (int(q * 3) % 6) * .7 + .04, .36 * 2.9 / (y1 - y0 - 2.0), d=d + .078)
            for sg, art in ((-1, 'kur'), (1, 'sachsen')):
                wappen(g, w, m + sg * 2.65, (y0 + .9 + y1 - 1.1) / 2, d + .02, art)
        elif i == 1:
            for q in (a + .35, e - .35):
                sgraf(g, w, q - .22, q + .22, y0 + .15, y1 - 1.0, 'hoch', 1.42, .44 * 2.9 / (y1 - y0 - 1.15), d=d + .012)
            sgraf(g, w, a + .5, e - .5, y1 - .78, y1 - .18, 'ranke', 3.0, (e - a - 1.0) * .8 / .60, d=d + .012)
        else:
            sgraf(g, w, a + .12, e - .12, y0 + .15, y1 - .15, 'hoch', 7.0, 1.4, d=d + .012)

    giebel(g, w, s, TH + .06, [(W, 4.5, [(-.88, 1.16, 1.10, 3.15), (.88, 1.16, 1.10, 3.15)]), (4.0, 2.9, [(-.52, .72, .25, 1.35, 'arch'), (.52, .72, .25, 1.35, 'arch')]), (1.75, 1.45, [])],
           mat=HS, sg=male, holz='FrameGruen', age=.12, dach=6, spitze='kugel', schulter='kugel', drei=(.5, .2), band=(.85,), steig=.62)


def wappen(g, w, s, y, d, art):
    """ovaler Schild in weißer Rollwerkkartusche: gekreuzte Kurschwerter oder Balken mit Rautenkranz"""
    K = dict(age=0, ash=0)
    relief(g, w, s - .62, s + .62, y - .95, y + .95, 'kart', 0, d=d + .02, mat='ReliefHell', age=.12)
    P = lambda a, b, t: raum(w, s + a, y + b, d + t)
    e = lambda a0, a1, t, mat: g.poly(mat, [P(.40 * math.cos(a), .56 * math.sin(a), t) for a in np.linspace(a0, a1, 13)], n=(w.n[0][0], 0, w.n[0][1]), **K)
    if art == 'kur':
        e(0, math.pi, .10, 'Eisen')
        e(math.pi, 2 * math.pi, .10, 'FrameWhite')
        for sg in (-1, 1):
            g.tube('Biber', [P(-.22 * sg, -.30, .12), P(.22 * sg, .34, .12)], .035, 4, **K)
    else:
        e(0, 2 * math.pi - 1e-3, .10, 'Gold')
        for k in range(4):
            b = -.42 + k * .24
            a = .40 * math.sqrt(max(0, 1 - ((abs(b) + .06) / .56) ** 2))
            g.box(w, s - a, s + a, y + b - .06, y + b + .06, d + .10, d + .115, 'Eisen', faces='f', **K)
        g.tube('Gruen', [P(-.30, .34, .13), P(-.05, .10, .14), P(.26, -.36, .13)], .06, 4, **K)


def treppenturm(g, c, reich=None, tuer=None, r=3.12):
    """Treppenturm: achteckiger Schaft mit steigenden Fenstern, Umgang mit vergoldetem Gitter, runder Aufsatz, glatte Haube, Laterne"""
    P = ring8(c, r)
    K = dict(age=.12, ash=0.0)
    ww = [Wand([P[i], P[(i + 1) % 8]]) for i in range(8)]
    L = ww[0].L
    for i, w in enumerate(ww):
        m = L / 2
        ops = []
        st = (i * .52) % 1.6
        if tuer == i:
            t = Op(m, 1.35, -1.0, 2.05, 'arch')
            g.fenster(w, t, .35, frame=[(.30, 0), (.30, .06), (.20, .12), (.05, .08), (0, .03)], glas=None, mat=HS, **K)
            q = t.ss()
            g.between(w, q, t.lo(q), t.hi(q), -.3, 'Eisen', age=0, ash=0)
            eo = [Op(m, 1.35, .5, 2.05, 'arch')]
        else:
            o = Op(m, .95, 2.1, 3.05, 'oval')
            g.fenster(w, o, .25, frame=[(.22, 0), (.22, .05), (.14, .10), (.04, .06), (0, .02)], cols=2, rows=2, bar=.04, rahmen=.05, holz='FrameBraun', mat=HS, **K)
            eo = [o]
        putz_sg(g, w, 0, L, -1.4, .5, [Op(m, 1.35, -1.4, .5)] if tuer == i else (), .05)
        tapete(g, w, 0, L, .5, 4.18, eo, 'quader', i * L)
        tapete(g, w, 0, L, 4.18, 5.70, (), 'quader', i * L, y_ab=0.0)
        for k, y in enumerate((6.7, 10.9, 14.7)):
            o = Op(m, .92, y + st, y + st + 1.75)
            g.fenster(w, o, .3, frame=RH, cols=2, rows=3, bar=.04, rahmen=.06, holz='FrameGruen', mat=HS, **K)
            haube(g, w, m, o.y1 + .30, 1.55, 'drei', .30, .12, .20, mat=HS, **K)
            sgraf(g, w, m - .62, m + .62, o.y1 + .72, min(o.y1 + 1.55, 18.0), 'hoch', 13.35, 2.3, d=.012) if o.y1 + 1.5 < 18 else None
            ops.append(o)
        putz_sg(g, w, 0, L, 5.68, 18.4, ops, 0, reich is None)
    # Eckpilaster
    for i in range(8):
        w = ww[i]
        for s in (0, L):
            a, b = (s, s + .30) if s == 0 else (s - .30, s)
            for y0, y1 in ((.5, 5.6), (6.05, 10.2), (10.5, 14.0), (14.3, 18.1)):
                g.rect(w, a, b, y0, y1, .06, HS, **K)
                for q, sg in ((a, -1), (b, 1)):
                    if (sg > 0) == (s == 0):
                        flanken(g, w, a, b, y0, y1, 0, .06, HS, **K)
                relief(g, w, a + .02, b - .02, y0 + .15, y1 - .15, 'hoch', (i + int(y0)) % 6, d=.066, mat='ReliefHell', age=.12)
    for y in (5.65, 10.2, 14.0):
        g.sweep(HS, P, [(0, y), (.08, y + .04), (.14, y + .14), (.14, y + .22), (0, y + .30)], closed=True, **K)
    # Umgang
    g.sweep(HS, P, [(p, y + 2.1) for p, y in ((0, 15.9), (.08, 15.95), (.08, 16.12), (.20, 16.22), (.52, 16.34), (.52, 16.5), (.60, 16.62), (.60, 16.7), (-.6, 16.74))], closed=True, **K)
    gelaender(g, ring8(c, r + .48), 18.82)
    # runder Aufsatz
    ro = 2.85
    w = Wand(kreis(c, ro, 32), glatt=True)
    ops = []
    for i in range(8):
        s = w.L * (i + .5) / 8
        o = Op(s, .85, 21.2, 22.9) if i % 2 == 0 else Op(s, .72, 19.75, 20.47, 'oval')
        g.fenster(w, o, .25, frame=RH if i % 2 == 0 else [(.18, 0), (.18, .05), (.05, .08), (0, .02)], cols=2, rows=3 if i % 2 == 0 else 1, bar=.04, rahmen=.05, holz='FrameGruen', mat=HS, **K)
        ops.append(o)
        if i % 2 == 0:
            sgraf(g, w, s - .62, s + .62, 23.12, 23.98, 'hoch', 13.35, 2.3, d=.012)
        else:
            sgraf(g, w, s - .34, s + .34, 20.9, 23.9, 'hoch', (i // 2) * .7 + .02, .66, d=.012)
    putz_sg(g, w, 0, w.L, 18.8, 24.15, ops, 0, True)
    sgraf(g, w, 0, w.L, 24.2, 24.95, 'ranke', 0, 19.2, d=.0)
    ri = kreis(c, ro, 32)[:-1]
    for y in (19.35, 24.12):
        g.sweep(HS, ri, [(0, y - .06), (.07, y), (.07, y + .08), (0, y + .12)], closed=True, **K)
    g.sweep(HS, ri, [(0, 24.85), (.08, 24.9), (.10, 25.05), (.30, 25.15), (.44, 25.28), (.50, 25.45), (.50, 25.55), (-.1, 25.65)], closed=True, **K)
    # glatte Haube, vier Gauben, Laterne
    hb = [(ro + .42, 25.57), (ro + .30, 25.75), (ro + .12, 26.05)] + [((ro + .10) * math.cos(a) ** .82, 26.15 + 3.0 * math.sin(a)) for a in np.linspace(.02, 1.28, 11)] + [(.62, 29.35)]
    g.lathe('CopperDark', c, hb, 32, age=.5, ash=0)
    for i in range(4):
        a = math.radians(45 + 90 * i)
        q = Wand([(c[0] + (ro - .1) * math.cos(a) + .42 * math.sin(a), c[1] + (ro - .1) * math.sin(a) - .42 * math.cos(a)), (c[0] + (ro - .1) * math.cos(a) - .42 * math.sin(a), c[1] + (ro - .1) * math.sin(a) + .42 * math.cos(a))])
        if q.n[0] @ np.array([math.cos(a), math.sin(a)]) < 0:
            q = Wand(q.p[::-1])
        o = Op(.42, .5, 26.4, 27.1)
        g.fenster(q, o, .06, cols=1, rows=1, holz='FrameBraun', mat='CopperDark', age=.5)
        g.panel(q, 0, .84, 25.95, 27.35, [o], 0, 'CopperDark', age=.5, ash=0)
        flanken(g, q, 0, .84, 25.95, 27.35, -1.3, 0, 'CopperDark', age=.5)
        for sg in (0, 1):
            g.dach('CopperDark', [raum(q, .42, 27.65, .1), raum(q, .42, 27.65, -1.6), raum(q, -.1 if sg == 0 else .94, 27.3, -1.6), raum(q, -.1 if sg == 0 else .94, 27.3, .1)], age=.5, ash=0)
        g.poly('CopperDark', [raum(q, 0, 27.35, 0), raum(q, .84, 27.35, 0), raum(q, .42, 27.63, 0)], n=(q.n[0][0], 0, q.n[0][1]), age=.5, ash=0)
    # runde Laterne unter einer hohen, eingezogenen Kegelhaube (Blick vom Hausmannsturm)
    D = dict(age=.55, ash=0.0)
    w = Wand(kreis(c, .95, 20), glatt=True)
    ops = [Op(w.L * (i + .5) / 4, .62, 30.35, 31.0, 'arch', n=8) for i in range(4)]
    for o in ops:
        g.fenster(w, o, .1, frame=[(.05, 0), (.05, .03), (0, .02)], glas=None, sill=False, mat='CopperDark', **D)
    g.panel(w, 0, w.L, 29.2, 32.3, ops, 0, 'CopperDark', **D)
    rl = kreis(c, .95, 20)[:-1]
    for y, a in ((29.62, .07), (30.12, .05), (31.42, .09), (31.86, .07)):
        g.sweep('CopperDark', rl, [(0, y - .05), (a, y), (a, y + .07), (0, y + .12)], closed=True, **D)
    g.lathe('CopperDark', c, [(.90, 32.05), (1.24, 32.18), (1.24, 32.27), (1.10, 32.42), (.88, 32.75), (.68, 33.3), (.52, 34.0), (.38, 35.0), (.26, 36.0), (.16, 36.9), (.07, 37.5)], 20, **D)
    g.lathe('Gold', c, [(.21 * math.sin(a), 37.66 - .21 * math.cos(a)) for a in np.linspace(0, math.pi, 8)], 10, age=0, ash=0)
    g.tube('Gold', [(c[0], 37.8, c[1]), (c[0], 38.4, c[1])], .02, 5, age=0, ash=0)
    if reich is not None:
        # Portal mit rundem Altan und vergoldetem Gitter
        w = ww[reich]
        m = L / 2
        ring = [(m - 2.0, .05), (m - 2.0, .5)] + [(m + 2.0 * math.sin(a), .5 + 1.3 * math.cos(a)) for a in np.linspace(-1.5, 1.5, 13)] + [(m + 2.0, .5), (m + 2.0, .05)]
        for q in (-1.55, 1.55):
            g.column((m + q, .95), .22, -.2, 4.3, w=w, mat=HS, hc=.5, full=False, age=.12)
            g.box(w, m + q - .34, m + q + .34, -1.4, .15, .4, 1.4, HS, faces='flrt', **K)
        g.sweep(HS, ring, [(-1.2, 4.3), (0, 4.3), (.05, 4.5), (.05, 4.85), (.20, 5.0), (.26, 5.2), (-1.6, 5.24)], w=w, **K)
        relief(g, Wand([w.xz(*p) for p in ring[2:15]]), 0, 4.6, 4.42, 4.9, 'ranke', 0, d=.07, mat='ReliefHell', age=.12)
        gelaender(g, [w.xz(*p) for p in ring], 5.24, offen=True)
        relief(g, w, m - .8, m + .8, 5.9, 7.5, 'kart', 0, d=.05, mat='ReliefHell', age=.12)
    g.kol(ring8(c, r + .1), -2, 25.5)


def gelaender(g, P, y, h=1.0, offen=False):
    """grün gestrichenes Gitter mit vergoldeten Blättern"""
    K = dict(age=0, ash=0)
    ww = [Wand([P[i], P[(i + 1) % len(P)]]) for i in range(len(P) - (1 if offen else 0))]
    for w in ww:
        for a in (.06, h * .55, h - .04):
            g.box(w, 0, w.L, y + a, y + a + .035, -.018, .018, 'Gruen', faces='ftb', **K)
        n = max(1, int(w.L / .30))
        g0 = g.grp
        g.grp = 'nah'
        for i in range(n):
            s = (i + .5) * w.L / n
            g.box(w, s - .011, s + .011, y, y + h, -.011, .011, 'Gruen', faces='flr', **K)
            if i % 2 == 0:
                g.scheibe(w, s, y + h * .76, [(.075, .0), (.05, .03), (0, .035)], 6, 'Gold', **K)
        g.grp = g0


LOGGIA = (-14.4, 5.65, -38.5, -35.2)                        # u von, bis, Rückwand, Front


def loggia(g):
    """Altan am Fuß des Hausmannsturms: drei Bogengeschosse, darüber ein Umgang mit Pultdach, Säulen aus grauem Marmor.
    Er greift unter den Turm und springt nur gut einen Meter vor die Hofwände (Befliegung und Foto vom April 2025)"""
    u0, u1, v0, v1 = LOGGIA
    K = dict(age=.10, ash=0.0)
    w = Wand([(u0, v1), (u1, v1)])
    L = w.L
    n = 5
    p = L / n
    rueck = Wand([(u0, v0), (u1, v0)])
    links, rechts = Wand([(u0, v0), (u0, v1)]), Wand([(u1, v1), (u1, v0)])
    boden = [-.0, 5.2, 10.2, 15.8]
    kaempfer = [3.9, 8.6, 13.95]
    dik = .64
    for k in range(3):
        y0 = boden[k]
        ks = kaempfer[k]
        yo = boden[k + 1]
        for q, m in ((w, n),):
            pp = q.L / m
            ops = [Op((i + .5) * pp, pp - .84, y0, ks, 'arch', n=16) for i in range(m)]
            for o in ops:
                o.rise = min(o.w / 2 * .84, yo - ks - .45)
                o.top = ks + o.rise
            # Laibung und Profil erst ab dem Kämpfer, darunter stehen die Säulen frei
            for o in _ab(ops, ks):
                g.sweep(HS, o.contour(), [(.20, 0), (.20, .05), (.12, .07), (.04, .04), (0, .02), (0, -dik)], w=q, plane='v', **K)
            wi = Wand([q.xz(q.L, -dik), q.xz(0, -dik)])
            # nur oberhalb der Kämpfer steht Wand, darunter die Säulen
            for t, oo in ((q, ops), (wi, [Op(q.L - o.c, o.w, o.y0, o.y1, 'arch', n=16) for o in ops])):
                for o, o1 in zip(oo, ops):
                    o.rise, o.top = o1.rise, o1.top
                g.panel(t, 0, t.L, ks, yo - .30, _ab(oo, ks), 0, HS, **K)
        # Die Schmalseiten sind geschlossen: außen anderthalb Meter Pfeiler, innen die Wange unter dem Turm
        for q, nach in ((links, 1), (rechts, -1)):
            a, b = (0, q.L - .72) if nach > 0 else (.72, q.L)      # vorn steht die Ecksäule frei
            putz_sg(g, q, a, b, -1.4 if k == 0 else y0, ks)
            putz_sg(g, q, 0, q.L, ks, yo - .30)
            stirn = Wand([(u0, v1 - .72), (u0 + .5, v1 - .72)] if nach > 0 else [(u1 - .5, v1 - .72), (u1, v1 - .72)])
            g.rect(stirn, 0, .5, -1.4 if k == 0 else y0, yo - .30, 0, HS, **K)
            x_ = q.p[0][0] + nach * .5
            innen = Wand([(x_, v1 - .72), (x_, v0)] if nach > 0 else [(x_, v0), (x_, v1 - .72)])
            (tapete(g, innen, 0, innen.L, .5, 4.18, (), 'quader', 3.0) if k == 0 else relief(g, innen, .4, innen.L - .5, y0 + 1.2, yo - 1.2, 'hoch', k, d=.03, mat='ReliefHell', age=.12))
            putz_sg(g, innen, 0, innen.L, 4.18 if k == 0 else y0, yo - .30)
            if k == 0:
                putz_sg(g, innen, 0, innen.L, -1.4, .5)
        # Säulen mit vergoldeten Kapitellen
        for i in range(n + 1):
            s = min(max(i * p, .42), L - .42)
            saeule(g, w, s, -dik / 2, y0 + (1.0 if k else .75), ks, (.36, .35, .31)[k])
            if k:
                g.box(w, s - .50, s + .50, y0, y0 + 1.0, -dik / 2 - .50, -dik / 2 + .50, HS, faces='flrt', **K)
            else:
                g.box(w, s - .52, s + .52, -1.4, .75, -dik / 2 - .52, -dik / 2 + .52, HS, faces='flrt', **K)
        # Gebälk mit Brüstung des nächsten Geschosses
        ring = [(u0, v0), (u0, v1), (u1, v1), (u1, v0)]
        g.sweep(HS, ring, [(0, yo - .36), (.06, yo - .32), (.06, yo - .18), (.16, yo - .10), (.22, yo + .02), (.22, yo + .06), (-.6, yo + .06)], **K)
        g.poly(HS, [(u0, yo - .30, v0), (u1, yo - .30, v0), (u1, yo - .30, v1 - .1), (u0, yo - .30, v1 - .1)], n=(0, -1, 0), **K)
        g.poly(HS, [(u0, yo + .05, v0), (u1, yo + .05, v0), (u1, yo + .05, v1), (u0, yo + .05, v1)], n=(0, 1, 0), **K)
        for q, m in ((w, n),):
            pp = q.L / m
            for i in range(m):
                a, b = i * pp + .44, (i + 1) * pp - .44
                if k == 0:
                    relief(g, q, i * pp + .05, (i + 1) * pp - .05, yo + .10, yo + 1.02, 'putten', i * 1.9 + .4, d=.03, mat='ReliefHell', age=.12)
                    g.box(q, i * pp, (i + 1) * pp, yo + .05, yo + 1.12, -.40, .0, HS, faces='ft', **K)
                    r = Wand([q.xz((i + 1) * pp, -.4), q.xz(i * pp, -.4)])
                    g.rect(r, 0, pp, yo + .05, yo + 1.12, 0, HS, **K)
                else:
                    g.balustrade(q, a, b, yo + .05, 1.0, .30, -.25, .33, HS, .09, age=.10)
        # Rückwand: Mitte bemalt, außen Türen und Kratzputz
        if k == 0:
            t = Op(L / 2, 3.0, .5, 3.1, 'arch')
            nt = [Op(p / 2, 1.25, .5, 1.95, 'arch'), Op(L - p / 2, 1.25, .5, 1.95, 'arch')]
            g.fenster(rueck, Op(L / 2, 3.0, -1.0, 3.1, 'arch'), 14.2, frame=[(.42, 0), (.42, .06), (.32, .12), (.08, .10), (0, .04)], glas=None, mat=HS, sill=False, **K)
            for o in nt:
                g.fenster(rueck, Op(o.c, o.w, -1.0, o.y1, 'arch'), .3, frame=[(.24, 0), (.24, .05), (.06, .08), (0, .02)], glas=None, mat=HS, **K)
                q = o.ss()
                g.between(rueck, q, np.full_like(q, -1.0), o.hi(q), -.26, 'Gruen', age=0, ash=0)
            # querovale Fenster über den beiden Nebentüren
            ov = [Op(o.c, 1.1, 2.95, 3.62, 'oval') for o in nt]
            for o in ov:
                g.fenster(rueck, o, .28, frame=[(.22, 0), (.22, .05), (.06, .08), (0, .02)], cols=1, rows=1, holz='FrameBraun', mat=HS, **K)
            putz_sg(g, rueck, 0, L, -1.4, .5, [Op(o.c, o.w, -1.4, .5) for o in [t] + nt], .03)
            tapete(g, rueck, 0, L, .5, 4.18, [Op(o.c, o.w, .5, o.y1, o.kind) for o in [t] + nt] + ov, 'quader', 2.0)
            putz_sg(g, rueck, 0, L, 4.18, yo - .30, [Op(t.c, t.w, 4.18, 4.18, 'rect')][:0])
        else:
            y1 = yo - .30
            putz_sg(g, rueck, 0, L, y0, y1)
            fy, fh, fb, _ = FR[k - 1]
            for i in range(n):                             # Mitte Bogenbilder, außen Stuckfelder mit der Tür davor
                bild(g, rueck, i * p + .02, (i + 1) * p - .02, y0 + .55, y1 - .30, 'SchlossFresko', (i * fb + .03) / FR_B, ((i + 1) * fb - .03) / FR_B, (fy * FR_PX + 2) / 1024, ((fy + fh) * FR_PX - 2) / 1024, .015 if i in (0, 4) else .03)
            for i in (0, 4):
                c = (i + .5) * p
                o = Op(c, 1.05, y0 + .05, y0 + 1.75, 'arch')
                q = o.ss()
                g.between(rueck, q, o.lo(q), o.hi(q), .03, 'Gruen', age=0, ash=0)
                g.sweep(HS, o.contour(), [(.20, 0), (.20, .09), (.05, .10), (0, .02)], w=rueck, plane='v', caps=True, **K)
    # oberster Umgang: schlanke Säulen, Malerei, Pultdach
    y0, yd = 15.85, 20.1
    for i in range(n + 1):
        s = min(max(i * p, .28), L - .28)
        saeule(g, w, s, -.25, y0 + 1.05, yd - .28, .13)
        g.box(w, s - .2, s + .2, y0, y0 + 1.05, -.45, -.05, HS, faces='flrt', **K)
    putz_sg(g, rueck, 0, L, y0, yd)
    for q in (Wand([(u0 + .5, v1 - .6), (u0 + .5, v0)]), Wand([(u1 - .5, v0), (u1 - .5, v1 - .6)])):
        putz_sg(g, q, 0, q.L, y0, yd)
    for q in (Wand([(u0, -36.7), (u0, v1 - .6)]), Wand([(u1, v1 - .6), (u1, -36.6)])):
        putz_sg(g, q, 0, q.L, y0, yd)
    for a in (u0, u1 - .5):
        g.rect(Wand([(a, v1 - .6), (a + .5, v1 - .6)]), 0, .5, y0, yd, 0, HS, **K)
    fy, fh, fb, _ = FR[2]
    v = ((fy * FR_PX + 2) / 1024, ((fy + fh) * FR_PX - 4) / 1024)
    for nm, a, b in (('herme', .06 * p, .94 * p), ('gold_l', .97 * p, 1.31 * p), ('zug', 1.32 * p, 3.68 * p), ('gold_r', 3.69 * p, 4.03 * p), ('herme', 4.06 * p, 4.94 * p)):
        bild(g, rueck, a, b, y0 + .95, y0 + 3.45, 'SchlossFresko', (FR_OBEN[nm][0] + 1) / 2048, (FR_OBEN[nm][1] - 1) / 2048, *v, .03)
    ring = [(u0, v0), (u0, v1), (u1, v1), (u1, v0)]
    g.sweep(HS, ring, [(-.5, yd - .30), (0, yd - .30), (.04, yd - .1), (.30, yd + .02), (.42, yd + .10), (.42, yd + .2), (-.4, yd + .26)], **K)
    g.poly(HS, [(u0, yd - .02, v0), (u1, yd - .02, v0), (u1, yd - .02, v1), (u0, yd - .02, v1)], n=(0, -1, 0), **K)
    # Kassettendecke des Umgangs: Rippen längs und quer
    decke = lambda x0, x1, z0, z1, t: g.box(Wand([(x0, z1), (x1, z1)]), 0, x1 - x0, yd - t, yd - .02, z0 - z1, 0, HS, faces='flrb', **K)
    for z in (v0 + .02, (v0 + v1) / 2 - .10, v1 - .72):
        decke(u0 + .5, u1 - .5, z, z + .20, .12)
    for i in range(n * 3 + 1):
        x = u0 + .5 + (u1 - u0 - 1.0) * i / (n * 3)
        decke(x - (.14 if i % 3 == 0 else .07), x + (.14 if i % 3 == 0 else .07), v0 + .02, v1 - .52, .16 if i % 3 == 0 else .10)
    # Blechdach bis an die Turmwand, seitlich an die Ziegeldächer der Flügel
    vt = -36.8
    g.dach('CopperDark', [(u0 - .42, yd + .2, v1 + .42), (u1 + .42, yd + .2, v1 + .42), (u1 + .3, yd + 1.7, vt), (u0 - .3, yd + 1.7, vt)], age=.45, ash=0)
    g.poly('CopperDark', [(u0 - .3, yd + 1.7, vt), (u1 + .3, yd + 1.7, vt), (u1 + .3, yd + 1.7, -38.4), (u0 - .3, yd + 1.7, -38.4)], n=(0, 1, 0), age=.45, ash=0)
    for x0, x1, sg in ((u0 - .42, u0 - .3, -1), (u1 + .42, u1 + .3, 1)):
        g.poly('CopperDark', [(x0, yd + .2, v1 + .42), (x0, yd + .2, vt), (x1, yd + 1.7, vt)], n=(sg, 0, 0), age=.45, ash=0)
    for i in range(n + 1):
        x = min(max(u0 + i * p, u0 + .36), u1 - .36)
        g.kol([(x - .36, v1 - .6), (x - .36, v1), (x + .36, v1), (x + .36, v1 - .6)], -2, 4.8)


def _ab(ops, y):
    """Bogenöffnungen erst ab der Kämpferhöhe (darunter ist nichts als Säule und Luft)"""
    out = []
    for o in ops:
        q = Op(o.c, o.w, y, y, 'arch', n=o.n)
        q.rise, q.top = o.rise, o.top
        out.append(q)
    return out


def saeule(g, w, s, d, y0, y1, r):
    """Marmorsäule, Basis und Kapitell vergoldet"""
    G = dict(age=0, ash=0)
    h = y1 - y0
    g.lathe('HofStein', (s, d), [(r * 1.4, y0), (r * 1.4, y0 + .08), (r * 1.1, y0 + .121)], 14, w=w, age=.1, ash=0)
    g.lathe('Gold', (s, d), [(r * 1.18, y0 + .12), (r * 1.25, y0 + .13), (r * 1.25, y0 + .20), (r * 1.05, y0 + .24), (r * .9, y0 + .245)], 14, w=w, **G)
    # Schaft als Bild mit schraubenförmigen Adern, jede Säule um ein Stück verdreht
    t = np.linspace(0, 2 * math.pi, 9 if lmlib.GROB else 17)
    P = np.array([(r, y0 + .24), (r * 1.02, y0 + h * .35), (r * .96, y0 + h * .68), (r * .88, y1 - r * 1.9)])
    TT, RR = np.meshgrid(t, P[:, 0], indexing='ij')
    YY = np.repeat(P[None, :, 1], len(t), 0)
    N = np.stack([np.sin(TT + s * 1.9), np.zeros_like(TT), np.cos(TT + s * 1.9)], -1)
    V, N = w.map(s + RR * N[..., 0], YY, d + RR * N[..., 2], N)
    a, b, c, e = MARMOR_BILD
    lang = min(1.0, (P[-1, 1] - P[0, 1]) / 3.4)
    g.grid('SchlossFresko', V, N, np.stack([(a + 2 + (c - a - 4) * lang * (YY - P[0, 1]) / (P[-1, 1] - P[0, 1])) / 2048, (b + 1 + (e - b - 2) * TT / (2 * math.pi)) / 1024], -1), **G)
    hc = r * 1.9
    g.lathe('Gold', (s, d), [(r * .82, y1 - hc - .002), (r * .95, y1 - hc), (r * .95, y1 - hc + .05), (r * .86, y1 - hc + .07), (r * 1.0, y1 - hc * .5), (r * 1.35, y1 - .13), (r * 1.35, y1 - .12)], 14, w=w, **G)
    for a in range(8):
        t = math.radians(45 * a)
        o = (math.sin(t), math.cos(t))
        x, z = w.xz(s + o[0] * r * .9, d + o[1] * r * .9)
        x2, z2 = w.xz(s + o[0], d + o[1])
        x1, z1 = w.xz(s, d)
        g.leaf((x, y1 - hc + .06, z), (x2 - x1, 0, z2 - z1), (0, 1, 0), hc * .72, r * .62, r * .5, 'Gold', 3, 5, False, rueck=True, **G)
    g.box(w, s - r * 1.4, s + r * 1.4, y1 - .12, y1, d - r * 1.4, d + r * 1.4, 'HofStein', faces='flrtb', age=.1, ash=0)


def suedportal(g, w, s):
    """Portal aus gelbem Sandstein, zwölf Meter hoch: vier Säulen, Rundbogen, Balkon mit Gitter, bekröntes Fenster zwischen Standbildern"""
    K = dict(age=.40, ash=0.0)
    M = 'Stone'
    o = Op(s, 2.7, -1.0, 3.05, 'arch')
    g.fenster(w, o, .55, frame=[(.34, 0), (.34, .10), (.22, .14), (.05, .10), (0, .04)], glas=None, mat=M, **K)
    q = o.ss()
    g.between(w, q, o.lo(q), o.hi(q), -.5, 'Wood', age=0, ash=0)
    g.panel(w, s - 3.15, s + 3.15, -1.4, 5.0, [Op(s, 2.7, -1.4, 3.05, 'arch')], .06, M, ash=1, age=.4)
    for t in (-2.75, -2.0, 2.0, 2.75):
        g.column((s + t, .72), .24, .75, 4.75, w=w, mat=M, hc=.48, full=False, age=.4)
        g.box(w, s + t - .36, s + t + .36, -1.4, .75, 0, 1.12, M, faces='flrt', **K)
    g.sweep(M, kropf(w, [(s - 2.37, 1.52, 1.10), (s + 2.37, 1.52, 1.10)], s - 3.15, s + 3.15), [(0, 4.75), (.04, 4.92), (0, 4.98), (0, 5.45), (.14, 5.56), (.28, 5.72), (.28, 5.84), (-1.1, 5.88)], **K)
    g.box(w, s - 3.05, s + 3.05, 5.5, 5.88, 0, 1.1, M, faces='flrtb', **K)
    relief(g, w, s - 1.0, s + 1.0, 4.62, 5.30, 'ranke', 0, d=.12, age=.4)
    f = Op(s, 1.35, 7.2, 10.1)
    g.fenster(w, f, .3, d=.14, frame=[(.36, 0), (.36, .12), (.24, .18), (.05, .10), (0, .03)], cols=2, rows=4, bar=.04, holz='FrameGruen', mat=M, **K)
    g.panel(w, s - 1.35, s + 1.35, 5.88, 10.75, [f], .14, M, ash=1, age=.4)
    for q in (-1, 1):
        konsole(g, w, s + q * 1.18, 9.6, 10.7, .36, .5, mat=M, **K)
        g.scheibe(w, s + q * 1.42, 7.35, [(.42, 0), (.42, .30), (.28, .32), (.16, .20), (0, .30)], 14, M, **K)
    g.box(w, s - 1.55, s + 1.55, 10.65, 10.98, 0, .55, M, faces='flrb', **K)
    haube(g, w, s, 10.95, 3.3, 'seg', .85, .24, .60, **K)
    relief(g, w, s - .85, s + .85, 10.95, 11.75, 'kart', 0, d=.18, age=.4)
    for t in (-2.37, 2.37):
        g.box(w, s + t - .62, s + t + .62, 5.86, 6.95, .02, 1.0, M, faces='flrt', c=.03, **K)
        x, z = w.xz(s + t, .52)
        g.fig('heil_%s' % ('c' if t < 0 else 'd'), x, 6.95, z, w.yaw(s), 2.45)
    gelaender(g, [w.xz(s - 1.75, 1.0), w.xz(s + 1.75, 1.0)], 5.88, 1.05, True)
    g.kol([w.xz(s - 3.05, 0), w.xz(s - 3.05, 1.0), w.xz(s + 3.05, 1.0), w.xz(s + 3.05, 0)], -2, 6)


def brunnen(g, w, s):
    """Wandbrunnen mit Löwenmaske: halbrundes Becken auf Stufe"""
    K = dict(age=.80, ash=0.0)
    for prof, seg in (([(2.5, -.6), (2.5, .22), (2.46, .28), (1.6, .28)], 24), ([(1.75, .25), (1.72, .42), (1.62, .5), (1.62, 1.0), (1.78, 1.12), (1.84, 1.28), (1.80, 1.36), (1.58, 1.36), (1.55, .9)], 24)):
        g.lathe('Stone', (s, .1), prof, seg, a0=0, a1=180, w=w, sq=(1.0, .72), **K)
    g.poly('Glass', [raum(w, s + 1.55 * math.cos(a), 1.05, .1 + 1.55 * .72 * math.sin(a)) for a in np.linspace(0, math.pi, 13)], n=(0, 1, 0), age=0, ash=0)
    g.scheibe(w, s, 2.15, [(.78, 0), (.78, .14), (.60, .20), (.52, .12), (0, .14)], 24, 'Stone', **K)
    x, z = w.xz(s, .16)
    g.fig('maske', x, 1.78, z, w.yaw(s), .75)


HOF_ECKEN = [(-39.1, -36.3), (31.3, -37.2), (22.9, 5.5), (-39.1, 5.0)]
BELAG_U = 2.0                                               # östlich davon Sandsteinplatten, westlich Asphalt (Fotos vom April 2025)


def hofebene(v):
    """Höhe des Pflasters in Modellkoordinaten: knapp ein Prozent Gefälle nach Norden, aus dem Höhenmodell gemittelt.
    Dieselbe Ebene steht in landmarks.gd (SCHLOSSHOF_EBENE), dort liegt das Gelände gut einen Zentimeter tiefer"""
    return 1.0 - .165 + .00912 * v + .013


def wandanteil(P, hoch=10.0):
    """Anteil der unteren zehn Wandmeter am Blickfeld waagerechter Bodenpunkte, über 48 Himmelsrichtungen gemittelt"""
    E = np.array(HOF_ECKEN, float)
    A, S = E, np.roll(E, -1, 0) - E
    out = np.zeros(len(P))
    for w in np.linspace(0, 2 * math.pi, 48, endpoint=False):
        r = np.array([math.cos(w), math.sin(w)])
        q = A[None] - P[:, None]
        n = r[0] * S[:, 1] - r[1] * S[:, 0]
        n = np.where(np.abs(n) < 1e-9, 1e-9, n)
        t = (q[..., 0] * S[:, 1] - q[..., 1] * S[:, 0]) / n
        u = (q[..., 0] * r[1] - q[..., 1] * r[0]) / n
        d = np.where((u >= -1e-6) & (u <= 1 + 1e-6) & (t > -1e-6), np.maximum(t, 0), 1e3).min(1)
        out += hoch ** 2 / (hoch ** 2 + d ** 2) / 48
    return np.clip(out, 0, 1)


def hofboden(g):
    """Belag des Großen Schlosshofs. Rasen und Baum der Kartendaten gibt es dort nicht"""
    lage = lambda P: [(u, hofebene(v), v) for u, v in P]
    a, b, c, d = HOF_ECKEN
    n0 = a[1] + (b[1] - a[1]) * (BELAG_U - a[0]) / (b[0] - a[0])
    s0 = d[1] + (c[1] - d[1]) * (BELAG_U - d[0]) / (c[0] - d[0])
    K = dict(n=(0, 1, 0), age=.25, ash=0)
    for mat, ecken in (('HofPlatten', [(BELAG_U + .15, n0), b, c, (BELAG_U + .15, s0)]), ('HofAsphalt', [a, (BELAG_U - .15, n0), (BELAG_U - .15, s0), d])):
        if lmlib.GROB or lmlib.FLACH:
            g.poly(mat, lage(ecken), **K)
            continue
        # Raster von drei Metern: Das Alter trägt hier, wie viel angestrahlte Wand ein Bodenpunkt sieht (landmark_boden.gdshader)
        Q = np.array(ecken, float)
        i, j = np.meshgrid(np.linspace(0, 1, 15), np.linspace(0, 1, 15), indexing='ij')
        P = (1 - i)[..., None] * ((1 - j)[..., None] * Q[0] + j[..., None] * Q[3]) + i[..., None] * ((1 - j)[..., None] * Q[1] + j[..., None] * Q[2])
        V = np.stack([P[..., 0], hofebene(P[..., 1]), P[..., 1]], -1)
        N = np.zeros(V.shape)
        N[..., 1] = 1
        g.grid(mat, V, N, np.stack([P[..., 0], -P[..., 1]], -1), age=wandanteil(P.reshape(-1, 2)), ash=0)
    g.poly('HofPlatten', lage([(BELAG_U - .15, n0), (BELAG_U + .15, n0), (BELAG_U + .15, s0), (BELAG_U - .15, s0)]), uv=[(0, 0), (0, .3), (s0 - n0, .3), (s0 - n0, 0)], **K)


def bau():
    g = Geo()
    g.vorhang = True
    g.age, g.ash = .12, 0.0
    hofboden(g)
    # Pflaster unter der Loggia
    g.poly('HofPlatten', [(LOGGIA[0], hofebene(LOGGIA[2]), LOGGIA[2]), (LOGGIA[1], hofebene(LOGGIA[2]), LOGGIA[2]), (LOGGIA[1], hofebene(-36.4), -36.4), (LOGGIA[0], hofebene(-36.4), -36.4)], n=(0, 1, 0), age=.25, ash=0)
    # Hofwände, Laufrichtung so, dass die Normale in den Hof zeigt
    we = Wand([(-39.1, 5.0), (-39.1, -36.3)])
    no1, no2 = Wand([(-39.1, -36.3), (LOGGIA[0], -36.59)]), Wand([(LOGGIA[1], -36.92), (31.3, -37.2)])
    ost = Wand([(31.3, -37.2), (22.9, 5.5)])
    sued = Wand([(22.9, 5.5), (-39.1, 5.0)])
    hofwand(g, we, [(5.9, 'e'), (10.6, 'p'), (16.2, 'p'), (22.5, 'p'), (27.6, 'p'), (32.9, 'e')], 1, 4.6, 0)
    hofwand(g, no1, [(8.2, 'p'), (12.9, 'p'), (17.7, 'p'), (22.3, 'p')], 2, 7.4, 3, eg=[(8.2, 'p'), (12.9, 'p'), (17.7, 'p')], tuer=[(22.3, 1.3, 'arch')], start=3)
    hofwand(g, no2, [(2.2, 'p'), (6.5, 'p'), (10.7, 'p'), (15.0, 'p')], 3, 1.0, 6, start=5, eg=[(2.0, 'e'), (6.9, 'e'), (10.3, 'e'), (15.2, 'e')], tuer=[(4.4, 2.2, 'arch'), (12.75, 2.2, 'arch')])
    hofwand(g, ost, [(8.4, 'p'), (13.2, 'p'), (18.3, 'p'), (23.5, 'p'), (28.7, 'p'), (33.8, 'p')], 4, 3.9, 9, start=2)
    hofwand(g, sued, [(7.6, 'p'), (13.6, 'p'), (20.3, 'p'), (24.5, 'p'), (30.3, 'p'), (34.5, 'p'), (38.6, 'p'), (42.7, 'p'), (46.8, 'p'), (51.2, 'p'), (54.9, 'e')], 0, 11.0, 12, start=6,
            eg=[(7.4, 'e'), (19.6, 'e'), (30.5, 'e'), (35.8, 'e'), (41.0, 'e'), (46.5, 'e'), (51.2, 'e')], tuer=[(25.2, 1.4, 'arch')], portal=[(10.4, 16.8, 12.3)], loch=[(13.6, 3.3, -1.4, 4.85), (13.6, 2.0, 7.08, 10.6)])
    suedportal(g, sued, 13.6)
    brunnen(g, ost, 15.75)
    # Giebel
    hofgiebel(g, we, 22.4, 18.2, 5, 3)
    hofgiebel(g, no1, 12.9, 12.4, None, 2, 'heil_a')
    hofgiebel(g, no2, 10.7, 12.4, None, 2, 'heil_e')
    hofgiebel(g, ost, 23.5, 14.0, 6, 2, 'heil_h', h=(3.9, 3.4, 2.8))
    for s in (13.5, 30.2, 46.6):
        suedgiebel(g, sued, s)
    # Türme
    treppenturm(g, (-36.5, -34.5), None, 7)
    treppenturm(g, (-36.9, 3.5), None, 3)
    treppenturm(g, (26.2, -34.1), 7, 7)
    treppenturm(g, (21.0, 2.6), None, 5)
    loggia(g)
    # Dach des Südflügels: steile Schräge zum Hof, dahinter flach bis an das Glasdach und die Kuppel des Kleinen Hofs
    satteldach(g, (-38.6, 10.2), (30.2, 10.4), 5.1, TH, FLACH_S, rechts=False)
    g.poly('RoofMetal', [(-38.6, FLACH_S - .03, 10.2), (30.2, FLACH_S - .03, 10.4), (30.2, FLACH_S - .06, 13.0), (-38.6, FLACH_S - .06, 13.0)], n=(0, 1, 0), age=.4, ash=0)
    for a, b in ((6.6, 12.6), (32.0, 37.0)):
        bandgaube(g, we, a, b, 19.95, STEIL_W, 1.3, traufe=TH)
    for a, b in ((8.6, 16.0), (31.0, 37.4)):
        bandgaube(g, ost, a, b, 19.95, STEIL_O, 1.3, traufe=TH)
    for s in (8.8, 12.8, 16.6, 31.6, 35.6):
        luke(g, ost, s, 24.0, STEIL_O, 1.15, 1.1, traufe=TH)
    for s in (8.2, 10.8, 32.8, 35.4):
        luke(g, we, s, 24.0, STEIL_W, 1.2, 1.1, traufe=TH)
    for s in (21.5, 38.3):
        luke(g, sued, s, 20.9, STEIL_S, 1.1, 1.3, traufe=TH)
    for s in (6.9, 19.3, 22.9, 34.3, 37.4, 41.0, 51.6):
        luke(g, sued, s, 24.4, STEIL_S, 1.1, 1.2, traufe=TH)
    for u, v in ((12.8, 10.0), (5.6, 9.8), (-4.5, 10.0), (-11.7, 10.1), (-15.1, 10.7), (-20.9, 9.9), (-30.9, 10.6)):
        schornstein(g, u, v, 25.0, 30.1, .7, .46)
    # Kollision: Südflügel und Loggiarückwand (Nordwand steht im Westmodell)
    g.kol([(-39.1, 5.1), (22.9, 5.6), (30.8, 12.0), (30.8, 17.0), (-39.1, 17.0)], -2, 18.6)
    return g


def strahler():
    """Bodenstrahler dicht vor den Wänden: Das Licht nimmt nach oben ab und die Gesimse werfen Schatten nach oben. Vorher standen zehn
    starke Strahler in der Hofmitte, dadurch waren alle Wände bis zur Traufe gleich hell"""
    L = []
    E = [np.array(e) for e in HOF_ECKEN]
    m = sum(E) / 4
    for i, frei in enumerate(([(8.0, 23.5), (46.0, 60.0)], None, None, None)):
        a, b = E[i], E[(i + 1) % 4]
        lang = float(np.linalg.norm(b - a))
        t = (b - a) / lang
        n = np.array([-t[1], t[0]])
        n = n if n @ (m - a) > 0 else -n
        # Die Ecken gehören den Treppentürmen, vor der Nordwand steht die Loggia
        for s0, s1 in frei or [(8.0, lang - 8.0)]:
            k = max(1, round((s1 - s0) / 6.0))
            for j in range(k):
                p = a + t * (s0 + (j + .5) * (s1 - s0) / k)
                for ab, watt in ((4.0, 700.0), (2.5 if i == 1 else 1.6, 30.0)):         # im Osten steht ein Portal vor der Wand
                    q = p + n * ab
                    L.append(((float(q[0]), .4, float(q[1])), watt))
    for u in (-10.9, -4.4, 2.1):
        L += [((u, .4, -31.5), 700.0), ((u, .4, -34.3), 25.0)]
    # je zwei an der Hofseite jedes Treppenturms
    for c in ((-36.5, -34.5), (-36.9, 3.5), (26.2, -34.1), (21.0, 2.6)):
        w = math.atan2(m[1] - c[1], m[0] - c[0])
        for d in (-.45, .45):
            L.append(((c[0] + 6.2 * math.cos(w + d), .4, c[1] + 6.2 * math.sin(w + d)), 420.0))
    for c in ((-36.5, -34.5), (-36.9, 3.5), (26.2, -34.1), (21.0, 2.6)):
        for a in range(0, 360, 90):
            L.append(((c[0] + 3.4 * math.cos(math.radians(a)), 19.1, c[1] + 3.4 * math.sin(math.radians(a))), 70.0))
    for y in (1.0, 6.3, 11.4, 17.0):
        for u in (-10.4, -4.4, 1.6):
            L.append(((u, y, -36.6), 60.0))
    return L
