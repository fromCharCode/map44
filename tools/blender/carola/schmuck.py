"""Schmuck der Königin-Carola-Brücke, je Teil ein eigenes Netz um den Nullpunkt: Laterne, Geländerfeld, Baluster, Pavillon, Kartusche.

Formen nach Klette 1897 (Fig. 4 und Fig. 10) und den Aufnahmen vom Sommer 1895. Maße der Laterne und des Geländers aus Fig. 10 bei
1,10 m Geländerhöhe, Maße des Pavillons aus dem Vergleich mit der Laterne im selben Bild.
"""
import math

import numpy as np
from kit import Kit
from zier import E, TAU, UP, blatt, dreh, eben, ellipsoid, gitter, kurve, perlen, rohr, rundung, spirale, werkstein, wulst

G = "guss"
V = lambda *a: np.array(a, float)


def rad(a):
    """Richtung nach außen und quer dazu"""
    return V(math.cos(a), math.sin(a), 0), V(-math.sin(a), math.cos(a), 0)


def baluster(k=None, mat="elbstein", o=(0, 0, 0)):
    """doppelt gebauchte Docke, 0,66 m hoch, quadratische Platten oben und unten"""
    k = k or Kit(1000.0)
    o = V(*o)
    for y, h, b in ((.03, .03, .105), (.63, .03, .10)):
        werkstein(k, mat, o + V(0, 0, y), V(b, 0, 0), V(0, b, 0), V(0, 0, h), .008, 1, sicht="+x-x+y-y+z-z", top=o[2] + .8, base=o[2] - 3)
    p = [(.078, .06)] + wulst(.070, .062, .105, .022, 5) + [(.052, .115), (.050, .135)] + rundung(.050, .135, .098, .225, 5, -1) + rundung(.098, .225, .046, .40, 7, -1)[1:]
    p = [(.078, .06)] + wulst(.070, .062, .105, .022, 5) + [(.055, .112), (.052, .130), (.070, .150), (.090, .180), (.099, .215), (.098, .245), (.088, .285), (.070, .330), (.054, .375), (.046, .415), (.046, .435)]
    p += wulst(.050, .440, .470, .018, 4) + [(.050, .478), (.060, .492), (.070, .520), (.071, .545), (.062, .568), (.055, .580)] + wulst(.066, .582, .602, .014, 3)
    dreh(k, mat, o, p, 14, kind=4, breite=0.0, top=o[2] + .8, base=o[2] - 3)
    return k


def laterne():
    """Gaslaterne auf dem Geländerpfosten, 2,73 m über dem Handlauf"""
    k = Kit(1000.0)
    O = V(0, 0, 0)
    dreh(k, G, O, [(.0, .0), (.13, .0), (.135, .02), (.12, .045), (.085, .06), (.075, .12), (.062, .22), (.066, .27), (.085, .30), (.105, .33), (.118, .38), (.116, .44), (.105, .48)] + wulst(.108, .485, .51, .016, 4) + [(.075, .525), (.055, .55)]
         + wulst(.085, .555, .585, .018, 4) + [(.055, .60), (.050, .63)], 20, kind=3)
    dreh(k, G, O, rundung(.05, .635, .128, .69, 4) + rundung(.128, .69, .10, .75, 4, -1)[1:] + [(.085, .765)], 40, kind=3, welle=lambda a, y: 1 + .055 * abs(math.sin(a * 10)) * (1 if .64 < y < .76 else 0))
    dreh(k, G, O, [(.085, .765), (.058, .775), (.055, .80), (.066, .82), (.066, .90), (.075, .92), (.078, .94), (.055, .955), (.048, .97)], 16, kind=3)
    dreh(k, G, O, [(.046, .97), (.036, 1.44)], 32, kind=3, welle=lambda a, y: 1 - .10 * (0.5 + 0.5 * math.cos(a * 8)))
    dreh(k, G, O, [(.036, 1.44), (.05, 1.45), (.052, 1.47), (.045, 1.48), (.07, 1.53), (.082, 1.58), (.075, 1.63), (.050, 1.66), (.06, 1.675), (.06, 1.69), (.030, 1.70), (.024, 1.86), (.05, 1.875), (.0, 1.885)], 16, kind=3)
    for i in range(8):                                     # Blattkranz am Kelch
        r, q = rad(TAU * i / 8 + .2)
        blatt(k, G, r * .094 + UP * .295, q, E(UP + r * .22), E(r - UP * .22), .20, .092, .26, 3, .010, 9, kind=3)
    for i in range(6):
        r, q = rad(TAU * i / 6)
        blatt(k, G, r * .058 + UP * 1.485, q, E(UP + r * .22), E(r - UP * .22), .17, .078, .40, 3, .008, 8, kind=3)
    for i in range(4):
        r, q = rad(TAU * i / 4 + math.pi / 4)
        # Volutenfüße
        a = spirale((.235, .064), .057, -math.pi / 2, .95, .3, 16)[::-1]
        b = spirale((.135, .285), .036, math.pi / 2 + .4, -1.0, .3, 14)
        rohr(k, G, eben(O, r, UP, kurve(np.concatenate([a, [(.255, .16), (.195, .235)], b]), 3)), .0155, 6, .8, q, kind=3)
        blatt(k, G, r * .255 + UP * .012, q, r, UP, .07, .05, .3, 2, .006, 6, kind=3)
        # vier Arme unter dem Glas
        p = kurve([(.03, 1.66), (.10, 1.69), (.155, 1.755), (.165, 1.83), (.135, 1.87), (.145, 1.90)], 5)
        rohr(k, G, eben(O, r, UP, p), .012, 6, .8, q, kind=3)
        rohr(k, G, eben(O, r, UP, spirale((.112, 1.80), .040, 0, 1.0, .3, 12)), .009, 5, 1, q, kind=3)
        rohr(k, G, eben(O, r, UP, spirale((.185, 1.515), .066, math.pi, -1.2, .28, 18)), .012, 5, 1, q, kind=3)
        rohr(k, G, [r * .052 + UP * 1.590, r * .18 + UP * 1.582, r * .285 + UP * 1.585], [.013, .013, .004], 6, kind=3)
        for x_, d_ in ((.175, .024), (.235, .020)):
            ellipsoid(k, G, r * x_ + UP * 1.583, r * d_ * .7, q * d_, UP * d_, 8, 6, kind=3)
        rohr(k, G, [r * .115 + UP * .74, r * .118 + UP * 1.50], .0055, 5, kind=3)
        for y0, y1, x0, x1 in ((1.945, 2.30, .150, .207),):    # Sprossen des Glaskegels
            rohr(k, G, [r * x0 + UP * y0, r * x1 + UP * y1], .006, 5, kind=3)
    dreh(k, G, O, wulst(.150, 1.885, 1.935, .022, 6) + [(.128, 1.935), (.128, 1.885), (.150, 1.885)], 24, kind=3)
    dreh(k, "laternenglas", O, [(.146, 1.94), (.203, 2.30)], 24, kind=3)
    dreh(k, "leuchte_licht", O, [(.0, 2.02), (.016, 2.03), (.026, 2.07), (.026, 2.12), (.016, 2.17), (.0, 2.20)], 10)
    rohr(k, G, [V(0, 0, 1.88), V(0, 0, 2.03)], .006, 5, kind=3)
    dreh(k, G, O, [(.0, 2.31), (.20, 2.30), (.235, 2.295)] + wulst(.236, 2.295, 2.335, .016, 5) + [(.226, 2.345), (.215, 2.375), (.16, 2.42), (.085, 2.455), (.078, 2.47), (.078, 2.60), (.10, 2.605), (.105, 2.62), (.08, 2.635), (.03, 2.67), (.014, 2.685), (.022, 2.70), (.022, 2.71), (.010, 2.72), (.0, 2.745)], 28, kind=3)
    for i in range(16):                                    # Palmettenkranz am Dach
        r, q = rad(TAU * i / 16)
        blatt(k, G, r * .236 + UP * 2.325, q, UP, r, .105 if i % 2 else .070, .062, .10, 2, .007, 6, kind=3)
    for i in range(8):                                     # Lüftungsschlitze
        r, q = rad(TAU * i / 8)
        rohr(k, G, [r * .079 + UP * 2.48, r * .079 + UP * 2.59], .008, 4, kind=3)
    return k


def feld(L=2.68, n=6):
    """Gusseisernes Geländerfeld: Wellenfries, abwechselnd hohe Barockrahmen und kleine Ovale zwischen Stäben, Pfosten am Feldanfang"""
    k = Kit(1000.0)
    m = "gelaender"
    ex, q = V(1, 0, 0), V(0, 1, 0)
    e = L / n
    kante = lambda x0, x1, y, h, b: werkstein(k, m, V((x0 + x1) / 2, 0, y), V((x1 - x0) / 2, 0, 0), V(0, b, 0), V(0, 0, h), .004, kind=3, sicht="+y-y+z-z", breite=.1)
    for y, h, b in ((1.085, .014, .036), (1.062, .012, .026), (.862, .012, .020), (.115, .018, .024), (.045, .009, .016)):
        kante(0, L, y, h, b)
    flach = lambda P, r=.0125, seg=5: rohr(k, m, eben(V(0, 0, 0), ex, UP, P), r, seg, .85, q, kind=3)
    for i in range(n):
        x = i * e
        a, b = x + .083, x + .083 + .277                  # Stäbe links und rechts des hohen Rahmens
        for s in (a, b):
            rohr(k, m, [V(s, 0, .0), V(s, 0, .862)], .0130, 6, kind=3)
            for y in (.117, .49, .862):
                ellipsoid(k, m, V(s, 0, y), V(.023, 0, 0), V(0, .023, 0), V(0, 0, .018), 8, 5, kind=3)
        c, h = (a + b) / 2, .49
        R = []
        for sx, sy in ((1, 1), (1, -1), (-1, -1), (-1, 1)):
            z = [(.0, .285), (.028, .268), (.040, .235), (.078, .222), (.082, .165), (.082, .06), (.118, .0)]
            z = [(c + sx * u, h + sy * w) for u, w in z]
            R += z if sx * sy > 0 else z[::-1]
        R = [p for i_, p in enumerate(R) if i_ == 0 or math.hypot(p[0] - R[i_ - 1][0], p[1] - R[i_ - 1][1]) > 1e-4]
        flach(R + [R[0]], .0125)
        for sy in (-1, 1):                                 # eingerollte Blüten oben und unten am Rahmen
            for sx in (-1, 1):
                flach(spirale((c + sx * .017, h + sy * .318), .021, -sy * math.pi / 2 + (0 if sx > 0 else 0), sx * sy * .9, .35, 10), .0095)
            ellipsoid(k, m, V(c, 0, h + sy * .345), V(.012, 0, 0), V(0, .012, 0), V(0, 0, .02), 7, 5, kind=3)
        o = x + (0 if i else 0) + .0
        for ce in ([o] if i else []) + ([L - .0] if False else []):
            flach([(ce + .050 * math.cos(t), h + .072 * math.sin(t)) for t in np.linspace(0, TAU, 17)], .0125)
            for sy in (-1, 1):
                flach(spirale((ce + .012, h + sy * .098), .020, -sy * 1.2, sy * .9, .35, 10), .0095)
                ellipsoid(k, m, V(ce, 0, h + sy * .128), V(.011, 0, 0), V(0, .011, 0), V(0, 0, .016), 7, 5, kind=3)
            for sx in (-1, 1):
                rohr(k, m, [V(ce + sx * .050, 0, h), V(ce + sx * .083, 0, h)], .0115, 5, kind=3)
        for sx, w in ((a, c - .118), (b, c + .118)):
            rohr(k, m, [V(sx, 0, h), V(w, 0, h)], .0115, 5, kind=3)
        # Wellenfries: zwei C-Ranken je Einheit
        for j in range(2):
            w = x + e * (j + .5) / 2
            P = spirale((w + .012, .966), .080, math.pi * 1.12, -1.35, .20, 24)
            flach(np.concatenate([[(w - .135, .905), (w - .100, .912), (w - .076, .935)], P]), .0125)
            ellipsoid(k, m, V(P[-1][0], 0, P[-1][1]), V(.021, 0, 0), V(0, .017, 0), V(0, 0, .021), 8, 5, kind=3)
            ellipsoid(k, m, V(w - .098, 0, .985), V(.013, 0, 0), V(0, .013, 0), V(0, 0, .030), 7, 5, kind=3)
    # Pfosten am Feldanfang: Gusskörper mit Kartusche und Voluten
    for a, b, x, y in ((.0, .07, .085, .075), (.07, .11, .070, .060), (.98, 1.06, .062, .055), (1.06, 1.115, .078, .066)):
        werkstein(k, m, V(0, 0, (a + b) / 2), V(x, 0, 0), V(0, y, 0), V(0, 0, (b - a) / 2), .010, kind=3, breite=.2)
    Y = [(.11, .058), (.30, .050), (.52, .060), (.66, .072), (.78, .070), (.88, .056), (.98, .054)]
    Q = np.array([[V(sx * w, sy * w * .8, y) for sx, sy in ((-1, -.7), (-.7, -1), (.7, -1), (1, -.7), (1, .7), (.7, 1), (-.7, 1), (-1, .7))] for y, w in Y])
    gitter(k, m, Q, zu=True, aussen=V(0, 0, .55), kind=3, knick=50, breite=.2)
    for sy in (-1, 1):
        ellipsoid(k, m, V(0, sy * .052, .70), V(.040, 0, 0), V(0, 0, .055), V(0, sy * .028, 0), 12, 5, halb=True, kind=3)
        blatt(k, m, V(0, sy * .044, .16), ex, UP, V(0, sy, 0), .34, .085, .25, 3, .008, 9, kind=3)
        blatt(k, m, V(0, sy * .054, .80), ex, UP, V(0, sy, 0), .15, .08, .35, 2, .008, 7, kind=3)
        for sx in (-1, 1):
            flach(spirale((sx * .088, .80), .034, math.pi if sx > 0 else 0, -sx * 1.0, .3, 12), .008)
            flach(spirale((sx * .088, .245), .034, math.pi if sx > 0 else 0, sx * 1.0, .3, 12), .008)
    for sx in (-1, 1):                                     # Voluten seitlich am Pfosten: oben, in der Mitte, unten
        flach(np.concatenate([spirale((sx * .118, .775), .050, math.pi / 2, -sx * 1.1, .28, 16)[::-1], [(sx * .092, .835)]]), .012)
        flach(kurve(np.concatenate([spirale((sx * .125, .50), .046, math.pi / 2, sx * 1.1, .28, 14)[::-1], [(sx * .070, .56), (sx * .076, .66)]]), 2), .012)
        flach(np.concatenate([spirale((sx * .125, .195), .052, -math.pi / 2, sx * 1.1, .28, 16)[::-1], [(sx * .080, .13)]]), .012)
        blatt(k, m, V(sx * .06, 0, .30), q, UP, V(sx, 0, 0), .26, .07, .30, 3, .010, 8, kind=3)
        rohr(k, m, [V(sx * .055, y_ * .058, .62 - .05 * j) for j, y_ in enumerate((-1, -.5, 0, .5, 1))], .010, 5, kind=3)
    return k


def feld_fern(k, L=2.68):
    k.quad("gelaender_fern", V(0, 0, .04), V(L, 0, .04), V(L, 0, 1.10), V(0, 0, 1.10), V(0, 1, 0), [(0, .04), (L, .04), (L, 1.10), (0, 1.10)])


def pavillon():
    """offener Rundtempel aus Guss: acht Säulen mit Zierhülse, Gebälk, Kartuschenkranz, Rippenkuppel mit Glaskugeln, Spitze. 13,2 m hoch.
    Halbmesser und Höhen aus der Aufnahme vom Sommer 1895 zurückgerechnet, Relief nach der Vergrößerung ergänzt"""
    k = Kit(1000.0)
    O = V(0, 0, 0)
    n, R = 8, 1.85
    dreh(k, G, O, [(.0, .10), (2.20, .10), (2.24, .09), (2.26, .05), (2.34, .045), (2.36, .0)], 48, kind=3)
    A = [TAU * (i + .5) / n for i in range(n)]
    for i, a in enumerate(A):
        r, q = rad(a)
        c = r * R
        for y, h, b in ((.15, .05, .345), (.215, .015, .325), (.47, .24, .295), (.725, .015, .33), (.765, .025, .37), (.80, .012, .345)):
            werkstein(k, G, c + UP * y, q * b, r * b, UP * h, .012, kind=3, breite=.4)
        for s, u in ((r, q), (q, r), (-q, r), (-r, q)):     # Spiegel
            rohr(k, G, eben(c + s * .297 + UP * .47, u, UP, [(-.21, -.18), (.21, -.18), (.21, .18), (-.21, .18), (-.21, -.18)]), .014, 5, kind=3)
        # Brüstung zwischen den Postamenten mit zwei Leisten, zur Straße (Winkel pi) offen
        b = A[(i + 1) % n] + (TAU if i == n - 1 else 0)
        if abs((a + b) / 2 - math.pi) > .1:
            d = .56 / R
            W = np.linspace(a + d / 2, b - d / 2, 7)
            sec = [(1.79, .10), (1.79, .42), (1.75, .44), (1.75, .49), (1.79, .51), (1.79, .60), (1.72, .62), (1.70, .68), (2.00, .68), (1.98, .62), (1.91, .60), (1.91, .51), (1.95, .49), (1.95, .44), (1.91, .42), (1.91, .10)]
            Q = np.array([[V(x * math.cos(w), x * math.sin(w), y) for x, y in sec] for w in W])
            M = np.array([[V(1.85 * math.cos(w), 1.85 * math.sin(w), min(max(y, .2), .6)) for y in [(p[1] + o[1]) / 2 for p, o in zip(sec, sec[1:] + sec[:1])]] for w in (W[1:] + W[:-1]) / 2])
            gitter(k, G, Q, zu=True, aussen=M, kind=3, breite=.4)
        # Säule: ausladender Fuß, Zierhülse, glatter Schaft, Kapitell
        S = c + UP * .81
        dreh(k, G, S, [(.31, .0), (.31, .02)] + rundung(.30, .02, .225, .14, 5, -1) + wulst(.225, .14, .20, .03, 4) + [(.212, .205), (.205, .235)], 24, kind=3)
        dreh(k, G, S, [(.200, .235), (.203, .60), (.200, 1.0)], 24, kind=3)
        for j in range(4):                                  # Hülse: Akanthus unten, Gehänge mit Rosetten, Bänder dazwischen
            r2, q2 = rad(a + TAU * j / 4)
            P = kurve([(-.150, .90), (-.095, .76), (0, .69), (.095, .76), (.150, .90)], 4)
            Z = np.array([S + r2 * (.204 * math.cos(x / .204) + .012) + UP * y + q2 * .204 * math.sin(x / .204) for x, y in P])
            rohr(k, G, Z, .020 + .022 * np.sin(np.linspace(0, math.pi, len(Z))), 6, kind=3)
            ellipsoid(k, G, S + r2 * .208 + UP * .875, q2 * .045, UP * .045, r2 * .032, 8, 4, halb=True, kind=3)
            blatt(k, G, S + r2 * .198 + UP * .25, q2, UP, r2, .40, .24, .30, 3, .016, 9, kind=3)
            r2, q2 = rad(a + TAU * (j + .5) / 4)
            blatt(k, G, S + r2 * .198 + UP * .25, q2, UP, r2, .28, .15, .30, 3, .014, 8, kind=3)
            for w in (-1, 1):
                rohr(k, G, [S + r2 * .203 * math.cos(w * v_) + q2 * .203 * math.sin(w * v_) + UP * y for v_, y in ((.02, .55), (.16, .62), (.20, .72), (.08, .80), (.0, .76))], [.012, .018, .018, .014, .008], 6, kind=3)
        dreh(k, G, S, [(.20, 1.0)] + wulst(.205, 1.0, 1.05, .022, 4) + [(.196, 1.06), (.196, 1.09)] + wulst(.202, 1.09, 1.125, .014, 3) + [(.190, 1.14)], 24, kind=3)
        dreh(k, G, S, [(.190, 1.14), (.187, 2.0), (.178, 2.8), (.166, 3.40)], 24, kind=3)
        dreh(k, G, S, wulst(.166, 3.40, 3.44, .020, 4) + [(.160, 3.45), (.160, 3.48)] + wulst(.164, 3.48, 3.51, .014, 3) + [(.158, 3.52), (.165, 3.66), (.205, 3.82), (.27, 3.90)], 20, kind=3)
        for j in range(8):
            r2, q2 = rad(a + TAU * j / 8)
            blatt(k, G, S + r2 * .155 + UP * (3.52 if j % 2 else 3.54), q2, UP, r2, .24 if j % 2 else .35, .150, .46, 3, .014, 9, kind=3)
        for j in range(4):
            r2, q2 = rad(a + TAU * (j + .5) / 4)
            for w in (-1, 1):
                rohr(k, G, eben(S + r2 * .275 + UP * 3.845, E(q2 * .7 * w + r2 * .7), UP, spirale((0, 0), .068, math.pi, -1.2, .3, 12)), .018, 6, kind=3)
            ellipsoid(k, G, S + rad(a + TAU * j / 4)[0] * .275 + UP * 3.90, rad(a + TAU * j / 4)[1] * .05, UP * .045, rad(a + TAU * j / 4)[0] * .04, 8, 4, halb=True, kind=3)
        werkstein(k, G, S + UP * 3.955, q * .30, r * .30, UP * .035, .012, kind=3, breite=.4)
        ellipsoid(k, G, r * 2.13 + UP * 5.03, r * .055, q * .055, UP * .055, 12, 8, kind=3)     # Knauf am Architrav über der Säule
    # Gebälk als geschlossener Ring: Architrav, tiefe Kehle, weit ausladende Platte
    y = 4.80
    aus = [(2.10, .0), (2.10, .10), (2.13, .115), (2.13, .20), (2.17, .215), (2.185, .24), (2.17, .265), (2.05, .29), (2.03, .42)] + rundung(2.05, .43, 2.28, .60, 6, -1) + [(2.36, .605), (2.38, .63), (2.38, .70)] + rundung(2.38, .70, 2.43, .765, 4, -1) + [(2.44, .79), (2.42, .815), (2.30, .835), (1.55, .86)]
    inn = [(1.55, .60), (1.64, .50), (1.64, .06), (1.66, .0)]
    dreh(k, G, O, [(r_, y + h) for r_, h in aus], 64, kind=3)
    dreh(k, G, O, [(r_, y + h) for r_, h in inn], 48, kind=3, blick="innen")
    dreh(k, G, O, [(1.66, y), (2.10, y)], 48, kind=3, blick="unten")
    for i in range(80):                                     # Blattstab in der Kehle
        r, q = rad(TAU * i / 80)
        blatt(k, G, r * 2.045 + UP * (y + .43), q, E(UP * .8 + r * .55), E(r * .8 - UP * .55), .20, .13, .22, 1, .008, 5, kind=3)
    # Kartuschenkranz: acht gewölbte Ovale mit Blattgehänge zwischen acht kannelierten Voluten
    y = 5.64
    dreh(k, G, O, [(2.12, y), (2.12, y + .06), (1.98, y + .10), (1.86, y + .55), (1.70, y + .86), (1.62, y + .92), (1.50, y + .94)], 48, kind=3)
    for i in range(n):
        a = TAU * i / n
        r, q = rad(a)
        h = E(UP * .90 - r * .40)
        z = E(np.cross(q, h))
        z = z if z @ r > 0 else -z
        c = r * 1.99 + UP * (y + .50)
        ellipsoid(k, G, c, q * .33, h * .20, z * .13, 24, 6, halb=True, kind=3)
        W = np.linspace(0, TAU, 37)
        rohr(k, G, [c + q * .375 * math.cos(w) + h * .245 * math.sin(w) + z * .04 for w in W], .034, 7, kind=3)
        W = np.linspace(math.pi * .98, math.pi * 2.02, 23)  # Laubgewinde unter dem Oval
        L = np.array([c + q * .47 * math.cos(w) + h * (.02 + .37 * math.sin(w)) + z * .06 for w in W])
        rohr(k, G, L, .045 + .028 * np.sin(np.linspace(0, math.pi, len(L))), 7, kind=3)
        for j in range(1, len(L) - 1):
            d = E(L[j + 1] - L[j - 1])
            for s in (-1, 1):
                m = E(np.cross(d, z)) * s
                blatt(k, G, L[j] + z * .035, E(np.cross(m * .8 + d * .6, z)), E(m * .8 + d * .6), z, .115, .075, .30, 1, .008, 5, kind=3)
        bo = [c + q * x + h * (.31 + .10 * math.cos(x / .48 * math.pi / 2)) + z * .05 for x in np.linspace(-.48, .48, 13)]
        rohr(k, G, bo, .042, 7, kind=3)                     # Bügel über dem Oval
        # Volute über der Säule: rollt oben und unten nach außen, Rücken mit drei Stäben
        r, q = rad(a + TAU / n / 2)
        pr = np.concatenate([spirale((1.88, y + .82), .17, -math.pi * .55, .95, .30, 14)[::-1], kurve([(1.99, y + .64), (2.00, y + .50), (2.04, y + .36), (2.13, y + .25)], 3)[:-1], spirale((2.13, y + .15), .12, math.pi / 2, -.95, .30, 12)])
        T = E(np.gradient(pr, axis=0))
        nn = np.stack([T[:, 1], -T[:, 0]], 1)
        nn = nn * np.sign((nn[len(pr) // 2] @ [1, 0]) or 1)
        X = np.linspace(-1, 1, 25)
        rel = .045 * np.abs(np.sin(X * math.pi * 1.5)) ** .6
        br = np.interp(np.arange(len(pr)), [0, len(pr) * .45, len(pr) - 1], [.29, .17, .23])
        Q = np.array([[r * (p[0] + m[0] * (e if abs(x) < 1 else -.05)) + UP * (p[1] + m[1] * (e if abs(x) < 1 else -.05)) + q * x * b_ for x, e in zip(X, rel)] for p, m, b_ in zip(pr, nn, br)])
        M = np.array([[r * (p[0] - m[0]) + UP * (p[1] - m[1])] for p, m in zip(pr[:-1], nn[:-1])])
        gitter(k, G, Q, aussen=M, knick=48, kind=3, breite=.4)
        gitter(k, G, Q - np.array([r * m[0] + UP * m[1] for m in nn])[:, None] * .05, aussen=2 * Q[:-1, :-1] - M, knick=48, kind=3, breite=.4)
        for s in (-1, 1):
            for (cx, cy), rr, w in (((1.88, y + .82), .19, .28), ((2.13, y + .15), .13, .22)):
                rohr(k, G, eben(q * s * w, r, UP, spirale((cx, cy), rr, 0, 1.3, .16, 20)), .032, 6, kind=3)
                ellipsoid(k, G, r * cx + UP * cy + q * s * w, r * .06, UP * .06, q * s * .06, 9, 4, halb=True, kind=3)
            rohr(k, G, [r * (p[0] + m[0] * .01) + UP * (p[1] + m[1] * .01) + q * s * b_ for p, m, b_ in zip(pr, nn, br)], .030, 6, kind=3)
            blatt(k, G, r * 1.92 + q * s * .22 + UP * (y + .84), E(q * .8 * s - r * .2), E(UP * .85 + q * s * .5 + r * .1), r, .44, .26, .42, 3, .018, 9, kind=3)
        blatt(k, G, r * 1.86 + UP * (y + .92), q, E(UP + r * .15), r, .55, .34, .45, 3, .022, 11, kind=3)
        blatt(k, G, r * 2.06 + UP * (y + .62), q, -UP, r, .40, .24, .30, 3, .018, 9, kind=3)
    # zweiter, kleiner Kranz am Fuß der Rippen
    dreh(k, G, O, [(1.50, 6.58), (1.52, 6.66), (1.46, 6.70)] + wulst(1.46, 6.70, 6.79, .045, 5) + [(1.42, 6.82), (1.34, 6.86), (1.22, 6.87)], 48, kind=3)
    dreh(k, G, O, [(1.22, 6.87), (1.22, 6.50)], 48, kind=3, blick="innen")
    # Rippenkuppel
    K = kurve([(1.30, 6.86), (1.335, 7.20), (1.29, 7.55), (1.17, 7.90), (.97, 8.22), (.75, 8.44), (.52, 8.56)], 4)
    for i in range(n):
        r, q = rad(TAU * (i + .5) / n)
        P = eben(O, r, UP, K)
        T = E(np.gradient(P, axis=0))
        N = E(np.cross(q, T))
        N = N * np.sign((N @ r).sum() + 1e-9)
        b = np.linspace(.115, .070, len(P))[:, None]
        t = np.linspace(.085, .06, len(P))[:, None]
        Q = np.stack([P - q * b - N * t, P - q * b + N * t * .6, P - q * b * .55 + N * t, P + q * b * .55 + N * t, P + q * b + N * t * .6, P + q * b - N * t], 1)
        gitter(k, G, Q, zu=True, aussen=((P[1:] + P[:-1]) / 2)[:, None], kind=3, breite=.25)
        X = np.linspace(2, len(P) - 1.01, 21)
        perlen(k, G, [P[int(x)] * (1 - x % 1) + P[int(x) + 1] * (x % 1) + N[int(x)] * float(t[int(x), 0]) for x in X], .038, N[X.astype(int)], 8, kind=3)
        for s in (-1, 1):                                  # Laub und Ranken am Rippenfuß
            rohr(k, G, [r * (1.36 + .05 * math.sin(j * .7)) + q * s * x + UP * z_ for j, (x, z_) in enumerate(spirale((.24, 7.02), .13, math.pi * 1.2, -1.1, .25, 16))], .028, 6, kind=3)
            blatt(k, G, r * 1.38 + q * s * .10 + UP * 6.86, q, E(UP * .8 + q * s * .5), r, .42, .22, .42, 3, .016, 9, kind=3)
        blatt(k, G, r * 1.40 + UP * 6.84, q, UP, r, .78, .36, .50, 4, .024, 13, kind=3)
        # Voluten an der Schulter unter der Haube
        rohr(k, G, eben(O, r, UP, kurve(np.concatenate([spirale((.98, 8.60), .10, -math.pi / 2, .9, .25, 14)[::-1], [(.80, 8.52), (.66, 8.66)], spirale((.60, 8.88), .10, -.4, 1.0, .25, 12)]), 2)), .034, 6, kind=3)
        blatt(k, G, r * .78 + UP * 8.54, q, E(r * .5 + UP * .8), E(r * .8 - UP * .5), .34, .20, .45, 3, .014, 9, kind=3)
        # Glaskugeln zwischen den Rippen
        r2, q2 = rad(TAU * i / n)
        g = r2 * .99 + UP * 8.27
        ellipsoid(k, "opalglas", g, r2 * .225, q2 * .225, UP * .225, 18, 11, kind=0)
        dreh(k, G, g, [(.0, .31), (.05, .30), (.07, .26), (.14, .22), (.17, .18), (.16, .165), (.10, .20)], 16, kind=3)
        rohr(k, G, eben(O, r2, UP, kurve([(.52, 8.56), (.70, 8.62), (.90, 8.64), (.99, 8.55)], 5)), .030, 6, kind=3)
    dreh(k, G, O, [(.44, 8.46), (.60, 8.46), (.63, 8.50), (.63, 8.56), (.56, 8.60)], 32, kind=3)
    dreh(k, G, O, [(.44, 8.46), (.44, 8.64)], 32, kind=3, blick="innen")
    # Haube und Spitze
    dreh(k, G, O, [(.56, 8.60), (.55, 8.66), (.47, 8.72), (.41, 8.80), (.37, 8.92), (.30, 9.03), (.20, 9.10), (.17, 9.14)] + wulst(.17, 9.14, 9.22, .05, 5) + [(.14, 9.24), (.14, 9.28), (.22, 9.33), (.33, 9.42), (.35, 9.48), (.26, 9.53), (.17, 9.56), (.14, 9.62), (.14, 9.70), (.20, 9.74)], 28, kind=3)
    dreh(k, G, O, [(.20, 9.74), (.40, 9.78), (.50, 9.83), (.51, 9.87), (.44, 9.89), (.18, 9.92), (.12, 10.00), (.12, 10.06), (.21, 10.10), (.215, 10.13), (.12, 10.16), (.09, 10.24)] + rundung(.09, 10.26, .18, 10.42, 5) + rundung(.18, 10.42, .08, 10.62, 5, -1)[1:] + [(.07, 10.72), (.10, 10.76), (.07, 10.82), (.055, 11.60), (.045, 12.42)], 24, kind=3)
    for i in range(8):
        r, q = rad(TAU * i / 8)
        blatt(k, G, r * .46 + UP * 9.86, q, E(UP * .6 + r * .6), E(r * .6 - UP * .6), .20, .16, .40, 2, .012, 8, kind=3)
        blatt(k, G, r * .13 + UP * 9.26, q, UP, r, .30, .15, .45, 3, .012, 8, kind=3)
        blatt(k, G, r * .10 + UP * 10.22, q, UP, r, .28, .11, .35, 3, .010, 8, kind=3)
    for i in range(4):                                      # Kronenbügel und durchbrochene Ranken, nach oben schmaler
        r, q = rad(TAU * i / 4 + .4)
        for y0, w, h in ((10.72, .36, .15), (11.06, .22, .11), (11.34, .14, .08)):
            rohr(k, G, eben(O, r, UP, kurve(np.concatenate([[(.06, y0), (w * .55, y0 - .03)], spirale((w - h * .45, y0 + h * .5), h * .62, -math.pi / 2, 1.05, .25, 14)]), 2)), .020, 6, kind=3)
            blatt(k, G, r * .06 + UP * (y0 + .05), q, E(UP * .85 + r * .5), E(r * .85 - UP * .5), h * 1.9, h * .7, .35, 3, .010, 8, kind=3)
        blatt(k, G, r * .045 + UP * 12.40, q, UP, r, .36, .13, .40, 3, .010, 8, kind=3)
        blatt(k, G, r * .05 + UP * 12.72, q, UP, r, .26, .10, .38, 2, .008, 8, kind=3)
    dreh(k, G, O, wulst(.05, 12.36, 12.44, .045, 5) + rundung(.05, 12.46, .10, 12.62, 4) + rundung(.10, 12.62, .045, 12.78, 4, -1)[1:] + wulst(.05, 12.80, 12.92, .045, 5) + [(.03, 12.96), (.022, 13.08), (.0, 13.22)], 14, kind=3)
    # Ampel unter der Kuppel
    rohr(k, G, [UP * 8.50, UP * 6.55], .014, 6, kind=3)
    dreh(k, G, O, [(.02, 6.56), (.12, 6.52), (.16, 6.46), (.165, 6.44)], 16, kind=3)
    ellipsoid(k, "opalglas", UP * 6.32, V(.15, 0, 0), V(0, .15, 0), UP * .16, 16, 10)
    return k


def kartusche():
    """Guss am Scheitel des Außenbogens: Oval im Kranz aus Halbkugeln (Bruchstück 2018 fotografiert), Voluten, Muschel. x längs, y nach außen"""
    k = Kit(1000.0)
    m = "guss_hell"
    q, r = V(1, 0, 0), V(0, 1, 0)
    ellipsoid(k, m, V(0, 0, 0), q * .34, UP * .42, r * .16, 28, 8, halb=True, kind=3)
    W = np.linspace(0, TAU, 49)
    rohr(k, m, [q * .40 * math.cos(w) + UP * .48 * math.sin(w) + r * .03 for w in W], .042, 8, kind=3)
    for w in np.linspace(0, TAU, 26, False):
        ellipsoid(k, m, q * .505 * math.cos(w) + UP * .585 * math.sin(w) + r * .02, q * .062, UP * .062, r * .062, 10, 5, halb=True, kind=3)
    rohr(k, m, [q * .60 * math.cos(w) + UP * .68 * math.sin(w) + r * .02 for w in W], .036, 7, kind=3)
    for s in (-1, 1):
        o = spirale((.62, .62), .26, math.pi * .9, -1.2, .18, 26)
        u = spirale((.52, -.60), .20, math.pi, 1.15, .18, 22)
        rohr(k, m, eben(r * .10, q * s, UP, kurve(np.concatenate([o[::-1], [(.55, .20), (.66, -.05), (.52, -.32)], u]), 2)), .062, 8, kind=3)
        for L, B, a in ((.70, .36, .25), (.55, .30, -.35), (.42, .26, -.95)):
            d = E(q * s * math.cos(a) + UP * math.sin(a))
            blatt(k, m, q * s * .62 + UP * (.05 + .25 * a) + r * .05, np.cross(d, r), d, r, L, B, .42, 4, .03, 12, kind=3)
    for j in range(-3, 4):
        d = E(UP * math.cos(j * .36) + q * math.sin(j * .36))
        blatt(k, m, UP * .52 + r * .10, np.cross(d, r), d, r, .56 - .045 * abs(j), .17, .36, 1, .026, 10, kind=3)
    ellipsoid(k, m, UP * .56 + r * .16, q * .10, UP * .10, r * .08, 14, 5, halb=True, kind=3)
    blatt(k, m, -UP * .56 + r * .08, q, -UP, r, .42, .30, .45, 3, .03, 10, kind=3)
    return k


def gelaenderkartusche():
    """Kartusche über dem Bogenscheitel im Geländer (Klette, Fig. 4), auf beiden Seiten gleich"""
    k, m = Kit(1000.0), "guss_hell"
    q, r = V(1, 0, 0), V(0, 1, 0)
    c = UP * .66
    for e in (-1, 1):
        ellipsoid(k, m, c + r * e * .03, q * .24, UP * .31, r * e * .10, 20, 6, halb=True, kind=3)
        for s in (-1, 1):
            rohr(k, m, eben(c + r * e * .05, q * s, UP, kurve(np.concatenate([spirale((.33, .42), .15, math.pi * .9, -1.15, .2, 18)[::-1], [(.30, .16), (.36, -.06), (.29, -.26)], spirale((.33, -.44), .12, math.pi, 1.1, .2, 16)]), 2)), .034, 7, kind=3)
            blatt(k, m, c + q * s * .33 + r * e * .03 - UP * .05, UP, E(q * s + UP * .3), r * e, .36, .20, .42, 3, .018, 9, kind=3)
    for j in range(-2, 3):
        d = E(UP * math.cos(j * .42) + q * math.sin(j * .42))
        for e in (-1, 1):
            blatt(k, m, c + UP * .34 + r * e * .02, np.cross(d, r), d, r * e, .46 - .05 * abs(j), .15, .30, 2, .016, 9, kind=3)
    rohr(k, m, [c + q * .27 * math.cos(w) + UP * .345 * math.sin(w) for w in np.linspace(0, TAU, 33)], .040, 7, kind=3)
    return k


def kaempferzier():
    """Kartusche am Bogenfuß: verdeckt das Kämpfergelenk, darunter ein langes Akanthusblatt auf dem Pfeiler (Klette, Fig. 4). x längs, y nach außen"""
    k, m = Kit(1000.0), "guss_hell"
    q, r = V(1, 0, 0), V(0, 1, 0)
    ellipsoid(k, m, V(0, 0, .10), q * .30, UP * .42, r * .17, 22, 7, halb=True, kind=3)
    rohr(k, m, [q * .36 * math.cos(w) + UP * (.10 + .49 * math.sin(w)) + r * .03 for w in np.linspace(0, TAU, 37)], .048, 8, kind=3)
    for s in (-1, 1):
        rohr(k, m, eben(r * .08, q * s, UP, kurve(np.concatenate([spirale((.48, .66), .21, math.pi * .9, -1.2, .18, 22)[::-1], [(.42, .28), (.50, .02), (.40, -.26)], spirale((.40, -.50), .16, math.pi, 1.1, .2, 18)]), 2)), .054, 8, kind=3)
        for z, a, l in ((.18, .5, .42), (-.12, -.25, .40)):
            d = E(q * s * math.cos(a) + UP * math.sin(a))
            blatt(k, m, q * s * .44 + UP * z + r * .04, E(np.cross(d, r)), d, r, l, .26, .42, 3, .024, 10, kind=3)
        blatt(k, m, q * s * .20 - UP * .52 + r * .05, q, E(-UP + q * s * .35), r, .75, .26, .30, 4, .026, 12, kind=3)
    for j in range(-2, 3):
        d = E(UP * math.cos(j * .42) + q * math.sin(j * .42))
        blatt(k, m, UP * .56 + r * .06, E(np.cross(d, r)), d, r, .52 - .05 * abs(j), .17, .40, 2, .022, 9, kind=3)
    blatt(k, m, -UP * .46 + r * .08, q, -UP, r, 1.25, .46, .28, 5, .034, 16, kind=3)
    ellipsoid(k, m, UP * .60 + r * .14, q * .09, UP * .09, r * .08, 12, 5, halb=True, kind=3)
    return k


def stab():
    """flacher, nach unten breiterer Brüstungsstab der Rampe (Aufnahme von 1908), 0,66 m hoch"""
    k = Kit(1000.0)
    m = "elbstein"
    P = [(.075, .0), (.075, .07), (.060, .085), (.070, .17), (.066, .28), (.050, .42), (.042, .52), (.055, .56), (.062, .58), (.062, .66)]
    X = [(-1, -.7), (-.7, -1), (.7, -1), (1, -.7), (1, .7), (.7, 1), (-.7, 1), (-1, .7)]
    G = np.array([[V(b * .085, a * r, y) for a, b in X] for r, y in P])
    gitter(k, m, G, zu=True, aussen=np.array([[UP * (a[1] + b[1]) / 2] for a, b in zip(P[:-1], P[1:])]), kind=4, breite=0.0, knick=30, top=1.0, base=-4.8)
    return k


def _dreieck(O, d, rc=.17, R=1.0, n=9):
    """gerundetes Dreieck mit Ecken bei 60, 180 und 300 Grad, um d nach außen versetzt"""
    o = []
    for e in (60, 180, 300):
        c = math.radians(e)
        for w in np.linspace(c - math.pi / 3, c + math.pi / 3, n):
            o.append(O + V(R * math.cos(c) + (rc + d) * math.cos(w), R * math.sin(c) + (rc + d) * math.sin(w), 0))
    return np.array(o)


def _maske(k, m, O, q, r, s=1.0, **g):
    """Reliefkopf nach Art der Schlusssteinmasken: Gesicht, Stirnwulst, Nase, Mund, Haar aus Blättern"""
    ellipsoid(k, m, O, q * .16 * s, UP * .22 * s, r * .15 * s, 18, 8, halb=True, **g)
    for w in (-1, 1):
        rohr(k, m, [O + q * w * x * s + UP * y * s + r * z * s for x, y, z in ((.015, .055, .155), (.06, .075, .145), (.115, .045, .10))], .017 * s, 6, **g)
        ellipsoid(k, m, O + q * w * .065 * s + UP * .025 * s + r * .125 * s, q * .028 * s, UP * .014 * s, r * .016 * s, 8, 4, halb=True, **g)
        ellipsoid(k, m, O + q * w * .085 * s - UP * .055 * s + r * .10 * s, q * .045 * s, UP * .045 * s, r * .035 * s, 9, 4, halb=True, **g)
    rohr(k, m, [O + UP * y * s + r * z * s for y, z in ((.05, .145), (.0, .175), (-.035, .195), (-.05, .165))], np.array([.016, .02, .027, .018]) * s, 7, **g)
    rohr(k, m, [O + q * x * s - UP * .095 * s + r * (.15 - 2.2 * x * x) * s for x in np.linspace(-.05, .05, 6)], .014 * s, 6, **g)
    for j in range(-4, 5):
        d = E(UP * math.cos(j * .42) + q * math.sin(j * .42))
        blatt(k, m, O + d * .13 * s + r * .06 * s, E(np.cross(d, r)), d, r, (.26 - .012 * abs(j)) * s, .13 * s, .42, 2, .016, 8, **g)


def zifferblatt(k, O, q, u, r, R, art):
    """Zifferblatt mit Rahmen; art uhr: römische Ziffern und Minutenring, sonst eine Skala mit Zeiger"""
    P = lambda a, ro, h=0.0: O + (q * math.sin(a) + u * math.cos(a)) * ro + r * h
    W = np.linspace(0, TAU, 41)
    gitter(k, "zifferblatt", [[O + r * .0] * 41, [P(a, R) for a in W]], aussen=O - r * 9, kind=0, breite=.5)
    for ro, d, h in ((R + .02, .045, .02), (R + .085, .030, .0)):
        rohr(k, "elbstein", [P(a, ro, h) for a in W], d, 7, kind=4, breite=0.0)
    strich = lambda a, r0, r1, b, dx=0.0, kipp=0.0: k.beam("guss", P(a, r0, .006) + E(np.cross(P(a, 1) - O, r)) * (dx - kipp), P(a, r1, .006) + E(np.cross(P(a, 1) - O, r)) * (dx + kipp), b, .008, side=None, kind=3)
    if art == "uhr":
        for i in range(60):
            strich(TAU * i / 60, R * (.88 if i % 5 else .85), R * .95, .010 if i % 5 else .020)
        for i, z in enumerate(("XII", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI")):
            a = TAU * i / 12
            br = {"I": .022, "V": .044, "X": .044}
            x = -sum(br[c] for c in z) / 2
            for c in z:
                m = -(x + br[c] / 2)
                if c == "I":
                    strich(a, R * .60, R * .80, .012, m)
                elif c == "V":
                    strich(a, R * .60, R * .80, .012, m + .010, .012), strich(a, R * .60, R * .80, .006, m - .010, -.012)
                else:
                    strich(a, R * .60, R * .80, .012, m, .016), strich(a, R * .60, R * .80, .006, m, -.016)
                x += br[c]
    else:
        for i in range(41):
            a = math.radians(-130 + 6.5 * i)
            strich(a, R * (.78 if i % 5 else .68), R * .90, .008 if i % 5 else .016)
        strich(math.radians(20 if art == "wetter" else -35), -R * .18, R * .74, .016)
        ellipsoid(k, "guss", O + r * .01, q * .03, u * .03, r * .02, 10, 4, halb=True, kind=3)


def zeiger(lang):
    """Uhrzeiger, zeigt nach oben (y), Drehpunkt im Ursprung; x nach rechts, Blick auf die Vorderseite"""
    k = Kit(1000.0)
    R = .40
    l, b = (R * .84, .022) if lang else (R * .56, .034)
    P = [(-b * .6, -R * .20), (b * .6, -R * .20), (b * .45, 0), (b * .9, l * .62), (b * 2.0, l * .72), (0, l), (-b * 2.0, l * .72), (-b * .9, l * .62), (-b * .45, 0)]
    r = V(1, 0, 0)
    k.plate("guss", [V(.014 if lang else .008, x, y) for x, y in P], r, .006, 3)
    ellipsoid(k, "guss", V(.012, 0, 0), V(0, .026, 0), UP * .026, r * .012, 10, 4, halb=True, kind=3)
    return k


UHR_R, UHR_Y, UHR_NEIG = .92, 4.22, .16                      # Lage der drei Zifferblätter am Türmchen


def turmuhr(art):
    """die drei runden Zifferblätter des Türmchens"""
    k = Kit(1000.0)
    for e in (60, 180, 300):
        c, q, u, n = uhrlage(e)
        zifferblatt(k, c + n * .004, -q, u, n, .40, art)
    return k


def uhrlage(e):
    """Mitte, Querachse, Hochachse und Normale eines Zifferblatts"""
    r, q = rad(math.radians(e))
    n = E(r + UP * UHR_NEIG)
    u = np.cross(q, -n)
    u = u if u[2] > 0 else -u
    return r * UHR_R + UP * UHR_Y, q, u, n


def turm():
    """Uhr- und Wettertürmchen (Klette, Fig. 9): dreiseitiger Schaft mit Ecksäulen, Instrumentennische zur Straße (+x), geschweifte Haube mit
    drei runden Zifferblättern, Vase. 6,3 m über der Rundbrüstung"""
    k = Kit(1000.0)
    m, O = "elbstein", V(0, 0, 0)
    g = dict(kind=4, breite=0.0, top=8.0, base=-4.0)

    def mantel(prof, mat=m, knick=32):
        G = np.array([_dreieck(O, d) + UP * y for d, y in prof])
        gitter(k, mat, G, zu=True, aussen=np.array([[UP * (a[1] + b[1]) / 2] for a, b in zip(prof[:-1], prof[1:])]), knick=knick, **g)
    fuss = [(.62, .0), (.62, .07), (.56, .10)] + [(.56 - .50 * math.sin(f), .10 + .42 * (1 - math.cos(f))) for f in np.linspace(.15, math.pi / 2, 8)]
    mantel(fuss + [(.06, .56), (.0, .60)])
    for i in range(5):
        y0, y1 = .60 + .43 * i, .60 + .43 * (i + 1)
        mantel([(-.02, y0), (.0, y0 + .015), (.0, y1 - .015), (-.02, y1)])
    # Ecksäulen mit Gehänge
    for e in (60, 180, 300):
        r, q = rad(math.radians(e))
        c = r * 1.06
        dreh(k, m, c + UP * .42, [(.30, .0), (.30, .06)] + wulst(.25, .06, .13, .035, 4) + [(.22, .16), (.205, .20), (.205, .8), (.195, 1.4), (.175, 1.98)], 22, **g)
        dreh(k, m, c + UP * 2.40, wulst(.175, .0, .035, .02, 4) + [(.17, .05), (.18, .16), (.22, .25), (.28, .30)], 18, **g)
        for j in range(8):
            r2, q2 = rad(math.radians(e) + TAU * j / 8)
            blatt(k, m, c + r2 * .165 + UP * (2.44 if j % 2 else 2.42), q2, UP, r2, .20 if j % 2 else .28, .14, .46, 3, .012, 8, **g)
        for w in (-1, 1):
            rohr(k, m, eben(c + r * .22 + q * w * .15 + UP * 2.66, E(q * w + r * .4), UP, spirale((0, 0), .075, math.pi, -1.2, .3, 12)), .02, 6, **g)
        if e == 180:                                          # flussseitige Ecke: Kopf und schweres Gehänge (Fig. 2)
            _maske(k, m, c + r * .26 + UP * 2.18, q, r, 1.25, **g)
            for w in (-1, 1):
                P = kurve([(.16, 2.10), (.36, 1.74), (.66, 1.55), (.98, 1.70), (1.18, 2.16)], 5)
                D_ = np.roll(_dreieck(O, .09, n=17), -25, 0)[::w]
                D_ = np.roll(D_, 1, 0) if w < 0 else D_
                l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(D_, axis=0), axis=1))]
                Z = np.array([V(np.interp(x, l, D_[:, 0]), np.interp(x, l, D_[:, 1]), y) for x, y in P])
                rohr(k, m, Z, .045 + .055 * np.sin(np.linspace(0, math.pi, len(Z))), 8, **g)
                blatt(k, m, c + r * .20 + q * w * .12 + UP * 2.02, E(q * w * .3 + r * .1 - UP * .1), E(-UP + q * w * .15), r, .70, .22, .20, 3, .03, 9, **g)
    # Gebälk mit gebogener Verdachung über jeder Seite
    mantel([(.02, 2.72), (.10, 2.74), (.10, 2.84), (.12, 2.86), (.12, 2.98), (.09, 3.00), (.09, 3.08), (.16, 3.12), (.20, 3.15)] + rundung(.20, 3.15, .36, 3.26, 4, -1)[1:] + [(.38, 3.28), (.38, 3.38), (.42, 3.40), (.44, 3.45), (.40, 3.48), (.10, 3.56), (-.20, 3.60)])
    for e in (0, 120, 240):
        r, q = rad(math.radians(e))
        c = r * .78 + UP * 3.10
        f = np.linspace(-1, 1, 17)
        prof = [(.0, -.05), (.0, .34), (.04, .36), (.06, .40), (.13, .42), (.16, .46), (.20, .46), (.22, .42), (.22, -.05)]
        G = np.array([[c + q * x * .80 + UP * (.16 + h + .34 * (.5 + .5 * math.cos(math.pi * x))) + r * o for x in f] for h, o in prof])
        gitter(k, m, G, aussen=(c + UP * .2 + r * .1 + q[None] * f[:-1, None] * .8 + UP[None] * .34 * (.5 + .5 * np.cos(math.pi * f[:-1, None])))[None], knick=30, **g)
        o = c + r * .34 + UP * .16                              # Kartusche: Oval mit Perlkette, Schleifen, Blattschopf
        ellipsoid(k, m, o, q * .17, UP * .19, r * .11, 20, 6, halb=True, **g)
        perlen(k, m, [o + q * .225 * math.cos(w) + UP * .245 * math.sin(w) + r * .01 for w in np.linspace(math.pi * .95, math.pi * 2.05, 15)], .028, r, 8, **g)
        for w in (-1, 1):
            rohr(k, m, eben(o + r * .02, q * w, UP, kurve(np.concatenate([spirale((.30, .26), .10, math.pi * .9, -1.1, .22, 14)[::-1], [(.30, .10), (.42, -.04), (.56, -.10)], spirale((.60, -.18), .07, math.pi / 2, -1.0, .25, 10)]), 2)), .035, 7, **g)
            blatt(k, m, o + q * w * .22 - UP * .08, E(UP + q * w * .2), E(q * w - UP * .25), r, .46, .24, .35, 3, .02, 10, **g)
            blatt(k, m, o + q * w * .06 - UP * .24, q, E(-UP + q * w * .8), r, .26, .16, .42, 2, .018, 8, **g)
        for j in range(-2, 3):
            d = E(UP * math.cos(j * .5) + q * math.sin(j * .5))
            blatt(k, m, o + UP * .19 + r * .02, E(np.cross(d, r)), d, r, .28 - .03 * abs(j), .13, .45, 2, .016, 8, **g)
    # Instrumentennische zur Straße, auf den beiden anderen Seiten Reliefs
    for e in (0, 120, 240):
        r, q = rad(math.radians(e))
        c = r * .675 + UP * 1.62
        form = lambda w, s: c + q * (.36 + .05 * math.sin(w)) * s * math.cos(w) + UP * (.92 * math.sin(w) * (s if s > 1 else s ** .5))
        W = np.linspace(0, TAU, 49)
        if e:
            rohr(k, m, [form(w, 1.0) + r * .02 for w in W], .05, 7, **g)
            for j in range(-3, 4):                             # Fledermaus- bzw. Libellenflügel um einen Kopf
                d = E(q * math.sin(j * .5) + UP * (math.cos(j * .5) * .6 + .2))
                blatt(k, m, c + UP * .05, E(np.cross(d, r)), d, r, .62, .18, .10, 1, .03, 9, **g)
            _maske(k, m, c + UP * .02 + r * .05, q, r, .8, **g)
            blatt(k, m, c - UP * .18, q, -UP, r, .60, .34, .30, 4, .03, 11, **g)
            continue
        gitter(k, "instrument", [[c + r * .012] * 49, [form(w, .97) + r * .012 for w in W]], aussen=c - r * 9, kind=0, breite=.5)
        for s, d, o in ((1.0, .055, .05), (1.13, .035, .02)):
            rohr(k, m, [form(w, s) + r * o for w in W], d, 8, **g)
        zifferblatt(k, c + UP * .56 + r * .03, q, UP, r, .17, "baro")
        for w in (-1, 1):                                      # Thermometer auf weißen Tafeln, darunter Schilder
            k.box("zifferblatt", c + q * w * .17 + UP * .04 + r * .03, q * .055, r * .008, UP * .25, kind=0)
            rohr(k, "guss", [c + q * w * .17 + UP * y + r * .045 for y in (-.16, .24)], .008, 5, kind=3)
            ellipsoid(k, "guss", c + q * w * .17 - UP * .17 + r * .045, q * .016, UP * .016, r * .012, 8, 4, halb=True, kind=3)
            k.box("zifferblatt", c + q * w * .12 - UP * .34 + r * .03, q * .08, r * .006, UP * .05, kind=0)
        k.box("bronze", c + UP * .06 + r * .04, q * .05, r * .02, UP * .16, kind=2)
        k.box("bronze", c - UP * .60 + r * .03, q * .04, r * .015, UP * .10, kind=2)
        gitter(k, "laternenglas", [[c + r * .075] * 49, [form(w, .96) + r * .075 for w in W]], aussen=c - r * 9, kind=0)
    # Haube: aus dem Dreieck in die Rundung, Zifferblätter über den Ecken, dazwischen Stäbe
    W = np.linspace(0, TAU, 49)[:-1]
    H = [(3.56, .92, .10), (3.64, .90, .10), (3.70, .80, .05), (4.0, .74, .04), (4.4, .61, .03), (4.75, .44, .02), (4.95, .30, .0), (5.05, .25, .0)]
    G = np.array([[V((R - b * math.cos(3 * w)) * math.cos(w), (R - b * math.cos(3 * w)) * math.sin(w), y) for w in W] for y, R, b in H])
    gitter(k, m, G, zu=True, aussen=np.array([[UP * (a[0] + b[0]) / 2] for a, b in zip(H[:-1], H[1:])]), knick=40, **g)
    for e in (60, 180, 300):
        r, q = rad(math.radians(e))
        c, q, u, n = uhrlage(e)
        dreh_ = [c + (q * math.cos(w) + u * math.sin(w)) * .52 - n * d for d in (.0, .45) for w in W]
        gitter(k, m, np.array(dreh_).reshape(2, 48, 3), zu=True, aussen=c - n * .2, **g)
        gitter(k, m, [[c + (q * math.cos(w) + u * math.sin(w)) * s - n * .002 for w in W] for s in (.40, .52)], zu=True, aussen=c - n * 9, **g)
        for w in (-1, 1):
            blatt(k, m, c + q * w * .40 - u * .42 + n * .02, E(q * w * .7 + u * .7), E(q * w - u * .5), n, .34, .20, .40, 3, .02, 9, **g)
        r, q = rad(math.radians(e + 60))
        P = kurve([(.98, 3.62), (.92, 3.80), (.84, 4.10), (.70, 4.45), (.52, 4.78), (.36, 4.98)], 5)
        rohr(k, m, eben(O, r, UP, P), np.linspace(.15, .085, len(P)), 12, **g)
        ellipsoid(k, m, r * .37 + UP * 4.97, q * .10, r * .10, UP * .12, 12, 7, **g)
        for w in (-1, 1):
            rohr(k, m, eben(r * .98 + q * w * .13 + UP * 3.74, r, UP, spirale((.02, .0), .12, math.pi / 2, -1.2, .22, 14)), .035, 6, **g)
    dreh(k, m, O, [(.30, 5.02), (.36, 5.05), (.38, 5.10), (.36, 5.15), (.27, 5.18), (.23, 5.24), (.23, 5.30), (.28, 5.33), (.38, 5.38), (.40, 5.44), (.37, 5.49), (.24, 5.52), (.15, 5.56), (.14, 5.60)] + rundung(.14, 5.60, .30, 5.80, 6) + [(.33, 5.86), (.33, 5.92), (.28, 5.95), (.20, 5.97), (.17, 6.02), (.17, 6.06)], 28, **g)
    for i in range(10):
        r, q = rad(TAU * i / 10)
        blatt(k, m, r * .20 + UP * 5.60, q, E(UP + r * .62), E(r - UP * .62), .33, .18, .25, 2, .016, 9, **g)
        if i % 2:
            rohr(k, m, eben(r * .30 + UP * 5.96, r, UP, spirale((.03, .04), .07, -math.pi / 2, 1.1, .25, 12)), .022, 6, **g)
    dreh(k, m, O, [(.17, 6.06), (.20, 6.10), (.18, 6.17), (.13, 6.19), (.14, 6.23), (.11, 6.29), (.06, 6.32), (.07, 6.36), (.0, 6.44)], 18, **g)
    return k


def mast():
    """Schmuckmast der Strompfeiler (Aufnahme von 1895, zwei Vergrößerungen): Sockel mit vier Delphinkonsolen, Obelisk mit Reliefs, Kartuschenkopf,
    zwei Schalen, Leuchterkranz mit sechs Glaskugeln, Stange. 18 m über dem Gehweg"""
    k = Kit(1000.0)
    O, st = V(0, 0, 0), "elbstein"
    g = dict(kind=4, breite=0.0, top=8.0, base=-4.0)
    D = [rad(math.pi / 2 * i) for i in range(4)]

    def vier(prof, mat=st, kw=None, fase=.10):
        X = [(1, -1 + fase), (1, 1 - fase), (1 - fase, 1), (-1 + fase, 1), (-1, 1 - fase), (-1, -1 + fase), (-1 + fase, -1), (1 - fase, -1)]
        G = np.array([[V(a * r, b * r, y) for a, b in X] for r, y in prof])
        gitter(k, mat, G, zu=True, aussen=np.array([[UP * (a[1] + b[1]) / 2] for a, b in zip(prof[:-1], prof[1:])]), knick=30, **(kw or g))
    vier([(1.75, .0), (1.75, .30), (1.68, .36), (1.52, .40), (1.52, .46), (1.45, .52), (1.05, .62), (.98, .75), (.95, 2.20), (1.02, 2.34), (1.12, 2.42)])
    vier([(1.12, 2.42), (1.28, 2.46), (1.34, 2.52), (1.36, 2.64), (1.28, 2.70), (1.22, 2.76), (1.18, 2.86), (1.22, 2.90), (1.22, 2.98), (1.10, 3.06), (1.00, 3.12), (.96, 3.22)], "elbstein_gesims")
    vier([(.96, 3.22), (.90, 3.40), (.62, 5.30), (.60, 5.42)])
    for r, q in D:
        for s in (-1, 1):                                      # Rahmen und Relief am Obelisken
            rohr(k, st, [r * (.955 - .147 * (y - 3.22)) + q * s * (.70 - .125 * (y - 3.22)) + UP * y for y in np.linspace(3.45, 5.05, 5)], .035, 6, **g)
        for y in (3.45, 5.05):
            b = .70 - .125 * (y - 3.22)
            rohr(k, st, [r * (.955 - .147 * (y - 3.22)) + q * x * b + UP * y for x in (-1, 0, 1)], .035, 6, **g)
        a = lambda y: r * (.945 - .147 * (y - 3.22)) + UP * y
        rohr(k, "bronze", [a(3.88) + q * .17 * math.cos(w) + UP * .17 * math.sin(w) + r * .03 for w in np.linspace(0, TAU, 25)], .035, 7, kind=2)
        ellipsoid(k, "bronze", a(3.88) + r * .02, q * .10, UP * .10, r * .06, 12, 5, halb=True, kind=2)
        for s in (-1, 1):
            rohr(k, "bronze", [a(y) + q * s * x + r * .03 for x, y in kurve([(.03, 4.12), (.13, 4.26), (.02, 4.42), (-.10, 4.56), (.0, 4.72), (.12, 4.86)], 4)], .022, 6, kind=2)
        for y, s in ((4.22, 1), (4.36, -1), (4.56, 1), (4.70, -1)):
            blatt(k, "bronze", a(y) + r * .02, E(UP * .8 - q * s * .6), E(q * s + UP * .6), r, .26, .13, .30, 2, .014, 8, kind=2)
        blatt(k, "bronze", a(3.64) + r * .02, q, -UP, r, .22, .20, .35, 2, .014, 8, kind=2)
    # Delphinkonsolen an den Sockelecken
    for i in range(4):
        r, q = rad(math.pi / 2 * i + math.pi / 4)
        P = eben(O, r, UP, kurve([(1.95, .98), (2.12, .72), (1.98, .52), (1.72, .56), (1.55, .86), (1.52, 1.25), (1.62, 1.62), (1.56, 2.0), (1.36, 2.26)], 4))
        R = np.interp(np.linspace(0, 1, len(P)), [0, .10, .24, .42, .7, .92, 1], [.10, .19, .27, .28, .20, .12, .07])
        rohr(k, "bronze", P, R, 12, flach=.82, n0=q, kind=2, breite=.4)
        c = P[5]
        for s in (-1, 1):
            ellipsoid(k, "bronze", P[4] + q * s * .19 + UP * .02, r * .05, UP * .05, q * s * .04, 9, 4, halb=True, kind=2)
            blatt(k, "bronze", P[12] + q * s * .18, UP, E(q * s + r * .5 + UP * .2), E(r - q * s * .3), .52, .36, .25, 3, .02, 9, kind=2)
            blatt(k, "bronze", P[-1], E(q + UP * .2 * s), E(q * s * .9 + UP * .6 + r * .2), r, .55, .34, .38, 3, .02, 10, kind=2)
        for j in range(6, len(P) - 6, 3):                      # Rückenflossen
            d = E(P[j + 1] - P[j - 1])
            o = E(np.cross(q, d))
            o = o if o @ (r * .5 + UP * .1) > 0 else -o
            blatt(k, "bronze", P[j] + o * R[j] * .8, d, E(o * .8 + d * .6), q, .22, .18, .15, 1, .014, 6, kind=2)
    for r, q in D:                                             # Schild und Gehänge an den Sockelflächen
        c = r * .99 + UP * 1.45
        ellipsoid(k, "bronze", c, q * .30, UP * .40, r * .14, 20, 6, halb=True, kind=2)
        rohr(k, "bronze", [c + q * .37 * math.cos(w) + UP * .48 * math.sin(w) + r * .03 for w in np.linspace(0, TAU, 33)], .045, 7, kind=2)
        for s in (-1, 1):
            rohr(k, "bronze", eben(c + r * .05, q * s, UP, np.concatenate([spirale((.52, .42), .16, math.pi * .9, -1.1, .22, 16)[::-1], [(.46, .10), (.52, -.18)], spirale((.50, -.40), .13, math.pi, 1.1, .22, 14)])), .045, 7, kind=2)
    # Kopf: Kartuschen im Kranz, Voluten an den Ecken
    vier([(.60, 5.42), (.70, 5.48), (.70, 5.58), (.58, 5.64), (.56, 6.55), (.66, 6.66), (.70, 6.74), (.66, 6.84), (.48, 6.90), (.34, 7.00), (.28, 7.12)])
    for i, (r, q) in enumerate(D):
        c = r * .60 + UP * 6.02
        ellipsoid(k, "bronze", c, q * .24, UP * .28, r * .15, 20, 6, halb=True, kind=2)
        perlen(k, "bronze", [c + q * .32 * math.cos(w) + UP * .37 * math.sin(w) + r * .02 for w in np.linspace(0, TAU, 22, False)], .036, r, 8, kind=2)
        for w0 in (math.pi, 0):                                # Laubkranz
            pass
        L = np.array([c + q * .52 * math.cos(w) + UP * (-.05 + .62 * math.sin(w)) + r * .04 for w in np.linspace(math.pi * .85, math.pi * 2.15, 21)])
        rohr(k, "bronze", L, .05 + .035 * np.sin(np.linspace(0, math.pi, 21)), 7, kind=2)
        for j in range(1, 20, 2):
            d = E(L[j + 1] - L[j - 1])
            for s in (-1, 1):
                n = E(np.cross(d, r)) * s
                blatt(k, "bronze", L[j] + r * .04, E(np.cross(n * .8 + d * .6, r)), E(n * .8 + d * .6), r, .17, .10, .30, 1, .012, 6, kind=2)
        rohr(k, "bronze", [c + q * x + UP * (.52 + .16 * math.cos(x * 2.2)) + r * .08 for x in np.linspace(-.62, .62, 13)], .05, 7, kind=2)
        r2, q2 = rad(math.pi / 2 * i + math.pi / 4)
        P = kurve(np.concatenate([spirale((.98, 6.60), .17, -math.pi * .5, 1.0, .25, 16)[::-1], [(.86, 6.30), (.82, 5.95)], spirale((.92, 5.62), .14, math.pi * .6, -1.1, .25, 14)]), 2)
        rohr(k, "bronze", eben(O, r2, UP, P), .055, 8, kind=2)
        blatt(k, "bronze", r2 * .84 + UP * 6.72, q2, E(UP + r2 * .3), r2, .46, .30, .45, 3, .02, 10, kind=2)
    # zwei Schalen
    dreh(k, G, O, [(.28, 7.10), (.34, 7.16), (.34, 7.24), (.20, 7.32), (.17, 7.46), (.20, 7.54)] + rundung(.20, 7.54, .46, 7.92, 7) + [(.50, 7.98), (.50, 8.06), (.44, 8.10), (.24, 8.14), (.19, 8.24), (.19, 8.36), (.23, 8.42)] + rundung(.23, 8.42, .44, 8.80, 7) + [(.49, 8.86), (.49, 8.93), (.43, 8.97), (.20, 9.02), (.15, 9.12), (.14, 9.9), (.13, 10.6), (.15, 10.7), (.12, 10.8)], 28, kind=3)
    for i in range(10):
        r, q = rad(TAU * i / 10)
        for y, l in ((7.56, .46), (8.44, .44)):
            blatt(k, G, r * .27 + UP * (y - .02), q, E(UP + r * .62), E(r - UP * .62), l, .24, .24, 3, .02, 10, kind=3)
        if i % 2:
            for y in (8.02, 8.90):
                ellipsoid(k, G, r * .51 + UP * y, q * .05, UP * .05, r * .04, 9, 4, halb=True, kind=3)
    # Leuchterkranz
    n = 6
    dreh(k, G, O, wulst(.14, 9.62, 9.74, .06, 5) + wulst(.14, 10.20, 10.34, .07, 5), 20, kind=3)
    for i in range(n):
        r, q = rad(TAU * i / n)
        P = kurve(np.concatenate([[(.12, 10.05), (.40, 9.98), (.72, 10.22), (.98, 10.42)], spirale((1.10, 10.30), .14, math.pi * .6, -.75, .5, 10)]), 4)
        rohr(k, G, eben(O, r, UP, P), np.linspace(.055, .030, len(P)), 7, kind=3)
        rohr(k, G, eben(O, r, UP, np.concatenate([kurve([(.12, 10.55), (.34, 10.62), (.55, 10.48)], 5), spirale((.58, 10.36), .11, math.pi * .5, -1.1, .25, 14)])), .034, 6, kind=3)
        for x, y, a, l in ((.34, 9.99, 1.0, .42), (.62, 10.16, 1.1, .44), (.88, 10.38, 1.2, .40), (.50, 10.05, -.9, .30)):
            d = E(r * math.cos(a) + UP * math.sin(a))
            blatt(k, G, r * x + UP * y, q, d, E(np.cross(d, q)) * (1 if a > 0 else -1), l, .22, .42, 3, .015, 9, kind=3)
        c = r * 1.12 + UP * 9.80
        ellipsoid(k, "opalglas", c, r * .25, q * .25, UP * .25, 18, 11)
        dreh(k, G, c, [(.0, .40), (.04, .39), (.05, .32), (.12, .27), (.17, .20), (.16, .185), (.08, .22)], 14, kind=3)
        rohr(k, G, [c + UP * .38, c + UP * .52], .02, 6, kind=3)
        r2, q2 = rad(TAU * (i + .5) / n)
        blatt(k, G, r2 * .12 + UP * 10.35, q2, E(UP * .8 + r2 * .5), E(r2 * .8 - UP * .5), .72, .32, .40, 4, .02, 12, kind=3)
        blatt(k, G, r2 * .11 + UP * 10.85, q2, UP, r2, .55, .22, .40, 3, .016, 10, kind=3)
    # Kegel aus Laub, kleine Kugelleuchte, Stange mit Knäufen
    dreh(k, G, O, [(.12, 10.8), (.20, 10.9), (.17, 11.2), (.12, 11.55), (.10, 11.75)], 18, kind=3)
    ellipsoid(k, "opalglas", UP * 11.95, V(.14, 0, 0), V(0, .14, 0), UP * .14, 16, 9)
    dreh(k, G, O, [(.10, 11.75), (.13, 11.80), (.12, 11.83)], 14, kind=3)
    for r, q in D:
        rohr(k, G, eben(O, r, UP, kurve([(.12, 11.70), (.21, 11.95), (.12, 12.20), (.05, 12.30)], 5)), .016, 6, kind=3)
    dreh(k, G, O, [(.05, 12.20), (.10, 12.26), (.10, 12.32), (.05, 12.40)] + wulst(.05, 12.52, 12.62, .05, 4) + [(.045, 12.7), (.038, 14.5), (.032, 16.40), (.05, 16.44), (.10, 16.56), (.11, 16.62), (.05, 16.70), (.028, 16.78), (.022, 17.45), (.05, 17.52), (.07, 17.60), (.05, 17.68), (.02, 17.76), (.0, 17.95)], 12, kind=3)
    for r, q in D:
        blatt(k, G, r * .035 + UP * 16.36, q, E(UP + r * .4), r, .30, .11, .40, 2, .010, 8, kind=3)
        blatt(k, G, r * .04 + UP * 12.62, q, UP, r, .42, .12, .30, 3, .010, 9, kind=3)
    return k
