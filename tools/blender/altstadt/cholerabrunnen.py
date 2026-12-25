"""Cholerabrunnen (Gutschmid-Brunnen) an der Sophienstraße, Gottfried Semper 1846: achteckiges Becken mit Eisengitter, vier Schalen
auf knienden Trägern, neugotischer Turm mit vier Heiligen, Laterne und durchbrochenem Helm, 18 m hoch.

Kamera eines senkrecht entzerrten Fotos aus der Gesamthöhe und dem Achteck des Gitters gelöst; Höhen daraus auf etwa 10 cm genau.
Ausrichtung nach dem Glockenspielpavillon im Hintergrund. Örtliches Kreuz: Heiligenseiten auf den Achsen, Strebepfeiler und Schalen
auf den Diagonalen; -z ist die Seite des Wittekind (Norden).
"""
import math
import numpy as np
from lmlib import *
from stadtlib import *
from akademielib import schrift

OX, OZ = 318.3, -148.8
BODEN = -.93
INFO = {"file": "cholerabrunnen.glb", "x": OX, "z": OZ, "yaw": -13.0, "y": BODEN, "teilhoehe": 6.0, "zelle": 12.0, "boden": 0.0,
        "notes": "Cholerabrunnen: Maße aus Fotos, Gesamthöhe 18 m."}
OY = BODEN
W = lambda a, y, b: (OX + a, y + OY, OZ + b)              # Ansichten im örtlichen Kreuz, ungedreht
ANSICHTEN = {
    'foto1': (W(14.4, 1.81, 14.7), W(.8, 9.0, -.8), 52, (215, 42)), 'schale': (W(3.1, 2.5, 3.1), W(1.0, 1.9, 1.0), 48, (215, 42)),
    'foto22': (W(5.0, 2.5, .2), W(0, 3.6, 0), 56, (150, 45)), 'foto21': (W(.2, 2.5, -5.0), W(0, 3.6, 0), 56, (60, 45)),
    'foto20': (W(-4.6, 2.0, -.8), W(0, 3.3, 0), 60, (260, 42)), 'foto41': (W(1.0, 1.8, 7.0), W(0, 11.0, 0), 55, (215, 42)),
    'mitte': (W(9.0, 7.0, 6.0), W(0, 7.4, 0), 36, (200, 42)), 'laterne': (W(9.0, 12.0, 6.0), W(0, 12.4, 0), 36, (200, 42)),
    'spitze': (W(8.0, 15.5, 5.0), W(0, 16.2, 0), 26, (200, 42)), 'gitter': (W(1.2, 1.7, 8.0), W(.3, .9, 4.0), 46, (215, 42)),
    'luft': (W(9, 13, 12), W(0, 3, 0), 45, (215, 42)), 'innen': (W(.9, 5.6, 3.2), W(0, 7.2, 0), 58, (215, 42)),
}
k = lambda a, f=0: dict(age=a, ash=f)
D2 = math.sqrt(.5)
SL = .15                                                 # Oberkante der Sockelplatte
RG, RB = 4.86, 3.58                                      # Eckhalbmesser von Gitter und Becken
RAND = SL + 1.30
GR = SL + .74                                            # Oberkante des Granitblocks
SCH = 1.70                                               # Abstand der Schalen von der Mitte, auf der Diagonalen


def eck(r, n=8, a0=0.0):
    """Vieleck mit Ecke in Richtung a0 (Grad), Umlauf für sweep nach außen"""
    P = [(r * math.sin(math.radians(a0 + 360 / n * i)), -r * math.cos(math.radians(a0 + 360 / n * i))) for i in range(n)]
    return P if flaeche2(P) < 0 else P[::-1]


def dreh(i, P):
    """Punkte (a, b) der Nordseite um i Viertel drehen"""
    c, s = ((1, 0), (0, 1), (-1, 0), (0, -1))[i]
    return [(a * c - b * s, a * s + b * c) for a, b in P]


def seite(i, h, r):
    """Wand der Seite i (0 Nord, 1 Ost, 2 Süd, 3 West) im Abstand r von der Mitte, halbe Breite h"""
    return Wand(dreh(i, [(h, -r), (-h, -r)]))


def spitz(c, w, y0, y1, h, n=12):
    """Öffnung mit Spitzbogen: lichte Weite w, Kämpfer y1, Stich h"""
    o = Op(c, w, y0, y1, 'arch', n=n)
    o.rise, o.top = h, y1 + h
    a = w / 2
    R = (a * a + h * h) / (2 * a)
    o.hi = lambda s: y1 + np.sqrt(np.maximum(0, R * R - (np.abs(np.asarray(s, float) - c) + R - a) ** 2))
    o.half = lambda y: a if y <= y1 else math.sqrt(max(0, R * R - (y - y1) ** 2)) - R + a
    return o


def block(g, P, y0, y1, prof=None, mat='Stone', deckel=True, **q):
    """senkrechtes Prisma über dem Ring P"""
    g.sweep(mat, P, prof or [(0, y0), (0, y1)], closed=True, **(q or k(.95)))
    if deckel:
        g.poly(mat, [(x, y1, z) for x, z in P], n=(0, 1, 0), **(q or k(.95)))


def quad(cx, cz, h, dreh45=False):
    P = [(cx - h, cz - h), (cx + h, cz - h), (cx + h, cz + h), (cx - h, cz + h)]
    if dreh45:
        r = h * math.sqrt(2)
        P = [(cx, cz - r), (cx + r, cz), (cx, cz + r), (cx - r, cz)]
    return P if flaeche2(P) < 0 else P[::-1]


# ---------------------------------------------------------------- Becken und Gitter
def becken(g):
    A = eck(RG + .30, 8, 45)
    g.sweep('Granit', A, [(0, -.6), (0, SL - .02), (-.02, SL)], closed=True, **k(.35))
    g.poly('Granit', [(x * .996, SL, z * .996) for x, z in A], n=(0, 1, 0), **k(.45, 1))
    B = eck(RB, 8, 45)
    g.sweep('Granit', B, [(.10, SL - .01), (.10, SL + .16), (.07, SL + .20), (.02, SL + .24), (0, SL + .27)], closed=True, **k(.45))
    g.sweep('Granit', B, [(0, RAND - .22), (.03, RAND - .20), (.03, RAND - .15), (.07, RAND - .12), (.09, RAND - .06), (.07, RAND - .015), (.02, RAND), (-.24, RAND), (-.27, RAND - .03),
                          (-.27, SL + .10)], closed=True, **k(.40))
    for i in range(8):
        w = Wand([B[i], B[(i + 1) % 8]])
        o = Op(w.L / 2, w.L - .30, SL + .34, RAND - .30)
        g.panel(w, 0, w.L, SL + .27, RAND - .22, [o], 0, 'Granit', **k(.42))
        g.sweep('Granit', [(o.a, o.y0), (o.a, o.y1), (o.b, o.y1), (o.b, o.y0)], [(0, 0), (-.035, -.035)], w=w, plane='v', closed=True, **k(.5))
        g.rect(w, o.a + .035, o.b - .035, o.y0 + .035, o.y1 - .035, -.035, 'Granit', **k(.46))
    I = eck(RB - .27 / math.cos(math.pi / 8), 8, 45)
    g.poly('Wasser', [(x, SL + .52, z) for x, z in I], n=(0, 1, 0), **N0)
    # Granitblock unter dem Turm
    block(g, quad(0, 0, 1.27), SL + .1, GR, mat='Granit', **k(.60))


def gitter(g):
    """Rautengitter mit Lilienfries; Pfosten teilen jede Seite in 1,0 / 1,7 / 1,0 m"""
    Q = eck(RG, 8, 45)
    M, y0, y1 = 'Eisen', SL + .10, SL + 1.52
    for i in range(8):
        w = Wand([Q[i], Q[(i + 1) % 8]])
        X = [0, w.L * .27, w.L * .73]
        for j, x in enumerate(X):
            b = .032 if j == 0 else .024
            g.box(w, x - b, x + b, SL, y1 + .16, -b, b, M, faces='flrtb', **N0)
            g.rect(Wand([w.xz(x + b, -b), w.xz(x - b, -b)]), 0, 2 * b, SL, y1 + .16, 0, M, **N0)
            g.box(w, x - b - .014, x + b + .014, y1 - .03, y1 + .06, -b - .014, b + .014, M, faces='flrtb', **N0)
            for u, v, r in ((0, .34, 1.25), (-.095, .215, 1.0), (.095, .215, 1.0)):
                p, q = w.xz(x + u, 0)
                g.fig('ch_bluete', p, y1 + v, q, w.yaw(x), r, M)
                g.tube(M, [(*(lambda c: (c[0], yy, c[1]))(w.xz(x + uu, 0)),) for uu, yy in ((0, y1 + .10), (u, y1 + .14 if u else y1 + .2), (u, y1 + v))], .011, 4, **N0)
        for a, b in zip(X, X[1:] + [w.L]):
            a, b = a + .024, b - .024
            for y, h in ((y1 - .012, .014), (y1 - .185, .009), (y0, .012), (y0 + .17, .009)):
                g.box(w, a, b, y - h, y + h, -.011, .011, M, faces='fbt', **N0)
                g.rect(Wand([w.xz(b, -.011), w.xz(a, -.011)]), 0, b - a, y - h, y + h, 0, M, **N0)
            g.grp = 'nah'
            n = max(1, round((b - a) / .205))
            t = (b - a) / n
            u0, u1 = y0 + .17, y1 - .185
            m = 4
            h = (u1 - u0) / m
            for s in (-1, 1):
                # Schrägstäbe: über die ganze Feldhöhe laufen sie um m/2 Rauten weiter, an den Pfosten enden sie
                for j in range(-m, n + m):
                    x0, x1 = a + t * (j + .5 if s > 0 else j + .5), 0
                    x1 = x0 + s * t * m * .5
                    q0, q1 = 0.0, 1.0
                    for e, d in ((a, 1), (b, -1)):
                        f0, f1 = (x0 - e) * d, (x1 - e) * d
                        if f0 < 0 and f1 < 0:
                            q0, q1 = 1, 0
                        elif f0 < 0:
                            q0 = max(q0, f0 / (f0 - f1))
                        elif f1 < 0:
                            q1 = min(q1, f0 / (f0 - f1))
                    if q1 - q0 < .02:
                        continue
                    P = [(*(lambda c: (c[0], u0 + (u1 - u0) * q, c[1]))(w.xz(x0 + (x1 - x0) * q, .005 * s)),) for q in (q0, q1)]
                    g.tube(M, P, .0095, 4, **N0)
            # Bunde an den Kreuzungen, Lilien oben und unten, Blüten auf der Oberkante
            for r in range(2 * m + 1):
                for j in range(n + 1):
                    x = a + t * (j + (.5 if r % 2 == 0 else 0))
                    if x < b - .02 and x > a + .02:
                        p, q = w.xz(x, 0)
                        g.lathe(M, (p, q), [(0, u0 + h * r / 2 - .026), (.021, u0 + h * r / 2), (0, u0 + h * r / 2 + .026)], 4, **N0)
            for j in range(n):
                p, q = w.xz(a + t * (j + .5), 0)
                g.fig('ch_lilie', p, y1 - .098, q, w.yaw(0), 1.05, M)
                g.fig('ch_lilie', p, y0 + .080, q, w.yaw(0), 1.0, M)
                if j % 2 == 0 or n < 6:
                    g.fig('ch_bluete', p, y1 + .055, q, w.yaw(0), .9, M)
            g.grp = 'main'


# ---------------------------------------------------------------- Schalen
def schalen(g):
    for i in range(4):
        a = math.radians(45 + 90 * i)                    # 45 = Nordost, Drehsinn mit der Uhr
        n = (math.sin(a), -math.cos(a))
        c = (SCH * n[0], SCH * n[1])
        yaw = -a
        q = lambda e: (c[0] + e[0] * -n[1] + e[1] * n[0], c[1] + e[0] * n[0] + e[1] * n[1])          # (rechts, nach außen)
        # Platte unter Säule und Träger
        P = [q(e) for e in ((-.21, .12), (-.21, .78), (.21, .78), (.21, .12))]
        P = P if flaeche2(P) < 0 else P[::-1]
        g.sweep('Stone', P, [(-.06, GR - .06), (0, GR), (0, GR + .10), (-.01, GR + .11)], closed=True, **k(.45))
        g.poly('Stone', [(x, GR + .105, z) for x, z in P], n=(0, 1, 0), **k(.5))
        g.poly('Stone', [(c[0] + (x - c[0]) * .97, GR - .055, c[1] + (z - c[1]) * .97) for x, z in P], n=(0, -1, 0), **k(.7))
        # Säule: attische Basis, Schaft, Kelch zur Schale
        y = GR + .02
        g.lathe('Stone', c, [(.285, GR - .02), (.29, y + .06), (.275, y + .09), (.235, y + .11), (.225, y + .13), (.235, y + .16), (.215, y + .19), (.185, y + .20), (.175, y + .24), (.170, y + .60),
                             (.19, y + .62), (.195, y + .645), (.18, y + .67), (.19, y + .71), (.23, y + .78), (.245, y + .83), (.225, y + .85), (.30, y + .92), (.46, y + 1.02), (.580, SL + 1.858)], 24, **k(.75))
        yb = SL + 1.86                                    # Unterkante der Schalenlippe
        g.lathe('Stone', c, [(.575, yb - .005), (.60, yb + .01), (.635, yb + .055), (.640, yb + .085), (.625, yb + .100), (.600, yb + .115), (.585, yb + .135), (.565, yb + .150), (.555, yb + .165),
                             (.553, yb + .325), (.565, yb + .340), (.575, yb + .360), (.590, yb + .375), (.595, yb + .405), (.585, yb + .425), (.560, yb + .435), (.510, yb + .435), (.495, yb + .42), (.485, yb + .30)], 40, **k(.55))
        g.poly('Stone', [(c[0] + .50 * math.cos(t), yb + .31, c[1] - .50 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 33)[:-1]], n=(0, 1, 0), **k(.95))      # Schalenboden
        g.poly('Wasser', [(c[0] + .49 * math.cos(t), yb + .385, c[1] - .49 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 33)[:-1]], n=(0, 1, 0), **N0)
        for j in range(8):
            t = a + math.radians(-126 + 36 * j)
            m = (math.sin(t), -math.cos(t))
            x, z = c[0] + .565 * m[0], c[1] + .565 * m[1]
            g.fig('ch_echse', x, yb + .435, z, -t, .95 if j % 2 else 1.02, 'Patina')
            v = Wand([(c[0] + .553 * m[0] - m[1] * -.03, c[1] + .553 * m[1] + m[0] * -.03), (c[0] + .553 * m[0] - m[1] * .03, c[1] + .553 * m[1] + m[0] * .03)])
            if v.n[0][0] * m[0] + v.n[0][1] * m[1] < 0:
                v = Wand([v.xz(v.L), v.xz(0)])
            g.box(v, .005, v.L - .005, yb + .165, yb + .335, -.01, .022, 'Stone', faces='flrt', **k(.6))
        # Mittelstock: gekehlter Fuß, achteckiges Löwenbecken, Schaft, Zinnenkrone
        y2 = SL + 2.34
        g.lathe('Stone', c, [(.215, yb + .30), (.215, y2 - .02), (.200, y2 + .01), (.165, y2 + .05), (.145, y2 + .12), (.145, y2 + .20), (.165, y2 + .26), (.21, y2 + .29)], 24, **k(.9))
        E = [(c[0] + x, c[1] + z) for x, z in eck(.315, 8, math.degrees(a) + 22.5)]
        yl = SL + 2.62
        g.sweep('Stone', E, [(-.10, yl - .02), (-.03, yl), (.0, yl + .015), (.0, yl + .035), (-.030, yl + .055), (-.030, yl + .225), (-.012, yl + .240), (.0, yl + .255), (.0, yl + .275), (-.03, yl + .285), (-.20, yl + .285)],
                closed=True, **k(.80))
        for j in range(8):
            v = Wand([E[j], E[(j + 1) % 8]])
            x, z = v.xz(v.L / 2, -.022)
            if (x - c[0]) * n[0] + (z - c[1]) * n[1] > -.12:
                g.fig('ch_loewe', x, yl + .135, z, v.yaw(0), .29)
            # Eckdienste auf Konsolen
            x, z = E[j]
            e = (c[0] + (x - c[0]) * .97, c[1] + (z - c[1]) * .97)
            g.lathe('Stone', e, [(.0, yl - .15), (.018, yl - .13), (.012, yl - .11), (.030, yl - .075), (.026, yl - .045), (.044, yl - .005), (.046, yl + .035), (.026, yl + .055), (.024, yl + .225), (.044, yl + .245), (.046, yl + .275), (0, yl + .29)], 8, **k(.8))
        ys = yl + .285
        g.lathe('Stone', c, [(.20, ys - .005), (.20, ys + .04), (.185, ys + .06), (.165, ys + .075), (.170, ys + .10), (.150, ys + .13), (.135, ys + .15), (.125, ys + .18), (.115, ys + .55), (.128, ys + .565),
                             (.128, ys + .585), (.140, ys + .60), (.185, ys + .67), (.215, ys + .72), (.222, ys + .75), (.205, ys + .765), (.200, ys + .85), (.165, ys + .85), (.16, ys + .74), (0, ys + .74)], 24, **k(.92))
        for j in range(8):
            t = a + math.radians(22.5 + 45 * j)
            m = (math.sin(t), -math.cos(t))
            v = Wand([(c[0] + .200 * m[0] + m[1] * .042, c[1] + .200 * m[1] - m[0] * .042), (c[0] + .200 * m[0] - m[1] * .042, c[1] + .200 * m[1] + m[0] * .042)])
            if v.n[0][0] * m[0] + v.n[0][1] * m[1] < 0:
                v = Wand([v.xz(v.L), v.xz(0)])
            g.box(v, 0, v.L, ys + .84, ys + .905, -.036, .004, 'Stone', faces='flrt', **k(.95))
            g.rect(Wand([v.xz(v.L, -.036), v.xz(0, -.036)]), 0, v.L, ys + .84, ys + .905, 0, 'Stone', **k(.95))
        for j in range(5):
            t = a + math.radians(-140 + 70 * j)
            m = (math.sin(t), -math.cos(t))
            g.fig('ch_echse_k', c[0] + .205 * m[0], ys + .755, c[1] + .205 * m[1], -t, .95, 'Patina')
            # Wasserstrahl aus dem Maul in die Schale
            if j in (1, 2, 3):
                r, h0 = .205 + .10, ys + .90
                T = [(r + .24 * u, h0 - 1.05 * u * u - .02 * u) for u in np.linspace(0, 1, 7)]
                g.tube('Wasser', [(c[0] + rr * m[0], hh, c[1] + rr * m[1]) for rr, hh in T], [.006, .006, .007, .007, .008, .009, .010], 4, **N0)
        for j in range(8):                                # Strahlen der Echsen auf dem Schalenrand ins Becken
            t = a + math.radians(-126 + 36 * j)
            m = (math.sin(t), -math.cos(t))
            if m[0] * n[0] + m[1] * n[1] > -.1:
                T = [(.68 + .30 * u, yb + .335 - (yb + .335 - SL - .52) * u ** 1.8) for u in np.linspace(0, 1, 8)]
                g.tube('Wasser', [(c[0] + rr * m[0], hh, c[1] + rr * m[1]) for rr, hh in T], [.005, .006, .006, .007, .007, .008, .009, .011], 4, **N0)
        g.fig('ch_traeger_%s' % 'abab'[i], *(lambda e: (e[0], GR + .105, e[1]))(q((0, .43))), yaw, 1.0)


# ---------------------------------------------------------------- Turm
A_, N_, P_ = .43, .815, .33                               # Untergeschoss: halbe Feldbreite, Ecke, Vorsprung der Strebepfeiler
A2, N2, P2 = .516, .776, .20                              # Obergeschoss
FE, IN = .70, .60                                         # Fensterebene und Innenwand
YS, YT, YK, YG = SL + 3.50, SL + 5.02, SL + 7.43, SL + 9.12   # Sohle der Heiligen, Absatz, Kämpfer, Kranzgesims
TEXT = {0: ('DENN ER HAT', 'SEINEN', 'ENGELN BEFOHLEN', 'ÜBER DIR', 'PS 91 V 6 7 11'), 1: ('OB TAUSEND FALLEN ZU', 'DEINER SEITEN U ZEHN', 'TAUSEND ZU DEINER', 'RECHTEN SO WIRD ES', 'DOCH DICH NICHT TREFFEN'),
        2: ('ER WIRD DICH', 'ERRETTEN', 'VOR DER SEUCHE', 'DIE IM MITTAG', 'VERDERBET')}
NAME = {0: ('ch_wittekind', 'WITTEKIND'), 1: ('ch_winfried', 'WINFRIED'), 2: ('ch_johannes', 'ST JOHAN BPT'), 3: ('ch_elisabeth', 'ST ELISABETH')}


def pfeiler(g, i, a, n, p, y0, y1, alt, boesch=0.0):
    """die beiden Strebepfeiler der Seite i samt Flanken; boesch weitet den Fuß"""
    for s in (-1, 1):
        w = Wand(dreh(i, [(-n * s, -n), (-n * s, -n - p), (-a * s, -n - p), (-a * s, -FE)][::-1] if s > 0 else [(-n * s, -n), (-n * s, -n - p), (-a * s, -n - p), (-a * s, -FE)]))
        g.sweep('Stone', w.p, [(boesch, y0), (0, y1)] if boesch else [(0, y0), (0, y1)], **k(alt, .6))
    return


def blende(g, w, s, br, y0, y1, d, h, alt):
    """vertieftes Feld mit Spitzbogen und Nasen auf einem Pfeiler (aufgesetzte Rahmen)"""
    o = spitz(s, br, y0, y1, h, 8)
    g.sweep('Stone', [(o.a, y0)] + o.contour()[1:-1] + [(o.b, y0)], [(.022, 0), (.018, .016), (.004, .018), (0, .0)], w=w, plane='v', base=d, closed=True, **k(alt))
    for q in (-1, 1):
        g.lathe('Stone', (s + q * br * .30, d + .002), [(0, y1 + h * .10), (br * .15, y1 + h * .14), (br * .15, y1 + h * .22), (0, y1 + h * .26)], 6, w=w, **k(alt))


def unten(g):
    for i in range(4):
        w = seite(i, .9, N_ + P_)                          # Vorderflucht der Strebepfeiler
        m = w.L / 2
        # unterer Sockel mit Böschung bis zum Schalenrand, darüber der Pfeiler
        pfeiler(g, i, A_, N_, P_, GR, SL + 1.98, .62, .05)
        pfeiler(g, i, A_, N_, P_, SL + 2.10, YT, .93)
        for s in (-1, 1):
            Q = [(-N_ * s, -N_), (-N_ * s, -N_ - P_), (-A_ * s, -N_ - P_), (-A_ * s, -FE)]
            Q = dreh(i, Q[::-1] if s > 0 else Q)
            g.sweep('Stone', Q, [(0, SL + 1.98), (.035, SL + 2.00), (.040, SL + 2.03), (.018, SL + 2.05), (.022, SL + 2.075), (0, SL + 2.10)], **k(.9))
            # Absatz: Kaffgesims, Satteldach zum schlankeren Obergeschoss
            g.sweep('Stone', Q, [(0, YT - .09), (.025, YT - .06), (.035, YT - .03), (.070, YT), (.075, YT + .035), (-.09, YT + .22)], **k(1))
            blende(g, w, m + s * (A_ + N_) / 2, .19, YT - .62, YT - .30, 0, .16, 1.0)
            c = m + s * (A2 + N2) / 2
            g.lathe('Stone', (c, -.17), [(.0, YT + .10), (.075, YT + .10), (.05, YT + .22), (.018, YT + .32), (.030, YT + .335), (.030, YT + .365), (0, YT + .39)], 4, w=w, **k(1))
        # Sockelfeld mit Schrägen
        f = -(P_ + N_) + 1.06
        for y0, y1, d0, d1, alt in ((GR, SL + 1.20, -.02, -.02, .55), (SL + 1.20, SL + 1.33, -.02, -.10, .45), (SL + 1.33, SL + 1.93, -.10, -.10, .62), (SL + 1.93, SL + 2.10, -.10, -.20, .55), (SL + 2.10, SL + 2.30, -.20, -.235, .70)):
            V = []
            for s in (m - A_ - .02, m + A_ + .02):
                V.append([(*(lambda e: (e[0], y, e[1]))(w.xz(s, d)),) for y, d in ((y0, d0), (y1, d1))])
            g.poly('Stone', [V[0][0], V[0][1], V[1][1], V[1][0]], n=(w.n[0][0], .2, w.n[0][1]), **k(alt, .5))
        # Tafel im gestuften Rahmen
        t0, t1 = SL + 2.30, SL + 3.17
        o = Op(m, .84, t0, t1)
        g.sweep('Stone', [(o.a, t0), (o.a, t1), (o.b, t1), (o.b, t0)], [(.03, 0), (0, 0), (-.012, -.02), (-.035, -.02), (-.045, -.05), (-.070, -.05), (-.085, -.085), (-.095, -.085)], w=w, plane='v', base=-.17, **k(.62))
        g.rect(w, o.a + .09, o.b - .09, t0, t1 - .09, -.255, 'Stone', **k(.42))
        if i in TEXT:
            for j, z in enumerate(TEXT[i]):
                b = .56 if i != 1 else .60
                schrift(g, w, m, t1 - .20 - .128 * j, min(.070, b / (len(z) * .70)), z, -.252, 'Stone', alt=.85, dick=.20)
        else:
            x, z = w.xz(m, -.245)
            g.fig('ch_wappen', x, SL + 2.74, z, w.yaw(m), 1.0)
            # Bronzetafel von 1891
            g.box(w, m - .36, m + .36, SL + 1.40, SL + 1.86, -.10, -.075, 'Patina', faces='flrtb', c=.01, **N0)
            g.sweep('Patina', [(m - .36, SL + 1.40), (m - .36, SL + 1.86), (m + .36, SL + 1.86), (m + .36, SL + 1.40)], [(0, 0), (-.005, .014), (-.025, .014), (-.035, 0)], w=w, plane='v', base=-.075, closed=True, **N0)
            for j, z in enumerate(('NACH GOTTFRIED SEMPERS ENTWURFE', 'ERRICHTET IM JAHRE 1846 VON', 'LUDWIG ALFRED CLEMENTIN EUGEN', 'FREIHERRN VON GUTSCHMID', 'ERNEUERT 1891')):
                schrift(g, w, m, SL + 1.775 - .072 * j, .0285, z, -.074, 'Patina', alt=0, dick=.18)
        # Laubfries, Deckplatte und Dachschräge bis zur Fensterbank
        g.sweep('Stone', [(m - A_ - .01, -.16), (m + A_ + .01, -.16)], [(0, t1 - .01), (.02, t1 + .005), (.02, t1 + .02), (.0, t1 + .03), (.0, t1 + .125), (.05, t1 + .145), (.075, t1 + .165), (.075, t1 + .185)], w=w, **k(.95))
        for q in (-1, 1):
            x, z = w.xz(m + q * .215, -.155)
            g.fig('ch_laub', x, t1 + .078, z, w.yaw(m), .72)
        V = [[(*(lambda e: (e[0], y, e[1]))(w.xz(s, d)),) for y, d in ((t1 + .185, -.085), (YS + .02, -(N_ + P_ - IN)))] for s in (m - A_ - .01, m + A_ + .01)]
        g.poly('Stone', [V[0][0], V[0][1], V[1][1], V[1][0]], n=(w.n[0][0] * .34, .94, w.n[0][1] * .34), **k(.90))
        # Konsole mit Schriftband, darauf der Heilige
        P = [w.xz(m + a, d) for a, d in ((-.205, -.42), (-.205, -.075), (.205, -.075), (.205, -.42))]
        P = P if flaeche2(P) < 0 else P[::-1]
        yk = SL + 3.30
        g.sweep('Stone', P, [(-.16, yk - .06), (-.05, yk - .04), (-.03, yk + .02), (-.01, yk + .20), (.0, yk + .22), (.03, yk + .25), (.035, yk + .275), (.01, yk + .29), (-.02, yk + .30), (-.02, yk + .42)], closed=True, **k(.9))
        g.poly('Stone', [(x + (w.xz(m, -.25)[0] - x) * .08, yk + .42, z + (w.xz(m, -.25)[1] - z) * .08) for x, z in P], n=(0, 1, 0), **k(.9))
        schrift(g, w, m, yk + .085, .040, NAME[i][1], -.093, 'Stone', alt=.3, dick=.2)
        x, z = w.xz(m, -.245)
        g.fig(NAME[i][0], x, yk + .42, z, w.yaw(m), 1.17)
        x, z = w.xz(m, -.36)
        g.fig('ch_schirm', x, SL + 4.76, z, w.yaw(m), 1.0)


def oben(g):
    """Obergeschoss mit den vier Fenstern, Wimpergen und Kranzgesims"""
    for i in range(4):
        pfeiler(g, i, A2, N2, P2, YT + .1, SL + 7.02, 1.0)
        w = seite(i, .9, N2 + P2)
        m = w.L / 2
        ax = lambda s, d: w.xz(m + s, d)
        for s in (-1, 1):
            c = s * (A2 + N2) / 2
            b = (N2 - A2) / 2
            Q = [(-N2 * s, -N2), (-N2 * s, -N2 - P2), (-A2 * s, -N2 - P2), (-A2 * s, -FE)]
            Q = dreh(i, Q[::-1] if s > 0 else Q)
            g.sweep('Stone', Q, [(.035, YT + .15), (.035, YT + .28), (.012, YT + .32), (.02, YT + .35), (0, YT + .38)], **k(1))
            for q in (-1, 1):                             # Rundstäbe an den Pfeilerkanten
                x, z = ax(c + q * (b - .022), -.004)
                g.lathe('Stone', (x, z), [(.034, YT + .36), (.020, YT + .42), (.018, SL + 6.95), (.030, SL + 7.0)], 6, **k(.9))
            blende(g, w, m + c, .15, YT + .55, SL + 6.72, 0, .16, 1)
            x, z = ax(c, .0)
            g.fig('ch_wimperg', x, SL + 6.86, z, w.yaw(m), .34)
            # zweites Stockwerk der Fiale, davor die Laterne mit Krabben bis über das Gesims
            h2 = .092
            R = [ax(c + u, v) for u, v in ((-h2, -.20), (-h2, -.035), (h2, -.035), (h2, -.20))]
            R = R if flaeche2(R) < 0 else R[::-1]
            block(g, R, SL + 6.9, SL + 8.02, **k(1))
            x, z = ax(c, -.115)
            g.fig('ch_fiale', x, SL + 7.86, z, w.yaw(m), 1.36)
        # Gewände: fünffach gestuft, im Grundriss schräg
        o = spitz(m, .58, YS + .02, YK, .72, 14)
        C = o.contour()
        T = N2 + P2 - FE                                   # Tiefe vom Pfeiler bis zum Fenster
        pr = [(.215, -P2 * .55), (.205, -.10), (.185, -.085), (.170, -.10), (.165, -.135), (.140, -.150), (.125, -.135), (.110, -.150), (.105, -.185), (.080, -.200), (.065, -.185), (.050, -.200), (.045, -.235),
              (.020, -.250), (.010, -.240), (.0, -.262), (.0, -T - .10)]
        g.sweep('Stone', C, pr, w=w, plane='v', **k(.80))
        # Kapitellband der Dienste
        for s in (-1, 1):
            for e, d in ((.185, -.09), (.125, -.14), (.065, -.19), (.012, -.245)):
                g.lathe('Stone', (m + s * (.29 + e), d), [(.022, YK - .10), (.030, YK - .085), (.022, YK - .07), (.034, YK - .02), (.038, YK + .01), (.022, YK + .025)], 8, w=w, **k(1))
                g.lathe('Stone', (m + s * (.29 + e), d), [(.036, YS + .06), (.036, YS + .16), (.026, YS + .19), (.032, YS + .22), (.020, YS + .25)], 8, w=w, **k(1))
        x, z = ax(0, -T)
        g.fig('ch_masswerk', x, YK, z, w.yaw(m), 1.0)
        # Mittelpfosten
        c = ax(0, -T)
        g.lathe('Stone', c, [(.05, YS + .02), (.05, YS + .16), (.032, YS + .20), (.028, YK - .06)], 8, **k(.9))
        # Wandfläche über dem Bogen zwischen den Pfeilern
        o2 = spitz(m, .58 + .43, YK - .6, YK, .72 * 1.40, 14)
        g.panel(w, m - N2, m + N2, YK - .6, YG + .02, [o2], -P2 * .55, 'Stone', **k(1))
        x, z = ax(0, -P2 * .55)
        g.fig('ch_giebel', x, YK, z, w.yaw(m), 1.0)
        # Kranzgesims mit Laubwerk
        g.sweep('Stone', dreh(i, [(N2 + .001, -N2 - P2 * .45), (-N2 - .001, -N2 - P2 * .45)]), [(0, YG - .06), (.03, YG - .04), (.0, YG), (.0, YG + .12), (.06, YG + .15), (.10, YG + .18), (.10, YG + .215), (.03, YG + .24), (-.20, YG + .27)], **k(1))
        for u in (-.62, .62):
            x, z = ax(u, -P2 * .55 + .012)
            g.fig('ch_laub', x, YG + .055, z, w.yaw(m), .60)
        # Ecke: Dienst zwischen den Strebepfeilern bis zum Gesims
        x, z = dreh(i, [(N2, -N2)])[0]
        g.lathe('Stone', (x, z), [(.10, YT + .2), (.10, YT + .34), (.085, YT + .38), (.080, YG - .16), (.10, YG - .13), (.095, YG - .08), (.13, YG)], 12, **k(.95))
        E = dreh(i, [(N2 - .02, -N2 - .09), (N2 + .09, -N2 - .09), (N2 + .09, -N2 + .02), (N2 - .02, -N2 + .02)])
        E = E if flaeche2(E) < 0 else E[::-1]
        g.sweep('Stone', E, [(0, YG - .06), (.03, YG - .04), (0, YG), (0, YG + .12), (.06, YG + .15), (.10, YG + .18), (.10, YG + .215), (.03, YG + .24), (-.05, YG + .25)], closed=True, **k(1))
        g.poly('Stone', [(x, YG + .245, z) for x, z in E], n=(0, 1, 0), **k(1))
        for a in (0, 45, 90):
            t = math.radians(90 * i + a)
            g.fig('ch_krabbe', E[0][0] * 0 + dreh(i, [(N2 + .03, -N2 - .03)])[0][0] + .10 * math.sin(t), YG + .06, dreh(i, [(N2 + .03, -N2 - .03)])[0][1] - .10 * math.cos(t), -t, .85)
        # Wand innen (Blick durch die Fenster) mit gleichem Ausschnitt
        v = Wand(dreh(i, [(-IN, -IN), (IN, -IN)]))
        oi = spitz(IN, .58, YS + .02, YK, .72, 14)
        g.panel(v, 0, 2 * IN, YS + .02, SL + 8.35, [oi], 0, 'Stone', **k(.95))
    # Boden, Gewölbe mit Rippen
    R = quad(0, 0, IN + .01)
    g.poly('Stone', [(x, YS + .02, z) for x, z in R], n=(0, 1, 0), **k(.9))
    n = 9
    u = np.linspace(-IN, IN, n)
    X, Z = np.meshgrid(u, u, indexing='ij')
    H = SL + 7.55 + .78 * np.sqrt(np.clip(1 - (np.minimum(np.abs(X), np.abs(Z)) / IN) ** 2, 0, 1))
    V = np.stack([X, H, Z], -1)
    Nn = np.zeros_like(V)
    Nn[..., 1] = -1
    g.grid('Stone', V, Nn, np.stack([X, Z], -1), **k(.95))
    for s in (-1, 1):
        g.tube('Stone', [(t, SL + 7.53 + .78 * math.sqrt(max(0, 1 - (t / IN) ** 2)), s * t) for t in np.linspace(-IN * .98, IN * .98, 13)], .035, 6, **k(1))


# ---------------------------------------------------------------- Laterne und Helm
Y0 = YG + .25
RL = .60                                                  # Seitenabstand des Laternenachtecks
YL = SL + 13.30                                           # Kämpfer der Laternenbögen


def laterne(g):
    C8 = math.cos(math.pi / 8)
    A = eck(RL / C8, 8, 22.5)
    g.poly('Stone', [(x, Y0 + .02, z) for x, z in quad(0, 0, N2 + .10)], n=(0, 1, 0), **k(1))
    # geschlossener Unterbau, darüber acht Pfeiler mit schmalen Öffnungen
    g.sweep('Stone', A, [(.05, Y0 - .02), (.05, Y0 + .30), (.0, Y0 + .38), (0, Y0 + .55), (.03, Y0 + .57), (.03, Y0 + .60), (-.12, Y0 + .66)], closed=True, **k(1))
    I = eck((RL - .14) / C8, 8, 22.5)
    yt = SL + 14.05
    for i in range(8):
        w = Wand([A[i], A[(i + 1) % 8]])
        m = w.L / 2
        o = spitz(m, .23, Y0 + .60, YL, .22, 8)
        g.panel(w, 0, w.L, Y0 + .60, yt, [o], 0, 'Stone', **k(.95))
        g.sweep('Stone', o.contour(), [(.055, 0), (.045, .018), (.030, .018), (.022, -.005), (.012, -.012), (0, -.035), (0, -.14)], w=w, plane='v', **k(.9))
        v = Wand([I[(i + 1) % 8], I[i]])
        oi = spitz(v.L / 2, .23, Y0 + .60, YL, .22, 8)
        g.panel(v, 0, v.L, Y0 + .60, yt, [oi], 0, 'Stone', **k(1))
        x, z = w.xz(m, .0)
        g.fig('ch_wimperg', x, YL + .02, z, w.yaw(m), .47)
        # Eckdienste, Wasserspeier in zwei Reihen
        x, z = A[i]
        n = math.hypot(x, z)
        t = math.atan2(x, -z)
        g.lathe('Stone', (x, z), [(.055, Y0 + .60), (.055, Y0 + .70), (.036, Y0 + .74), (.034, YL - .10), (.052, YL - .05), (.055, YL + .02), (.03, YL + .05)], 8, **k(.95))
        g.fig('ch_speier', x * .97, (YL + .16) if i % 2 else (YL - .28), z * .97, -t, .95)
        g.fig('ch_fiale', x * 1.02, YL + .22, z * 1.02, -t, .78)
    g.poly('Stone', [(x, yt - .1, z) for x, z in A], n=(0, -1, 0), **k(1))


def eckpfeiler(g):
    """vier Eckpfeiler mit Blendbögen, durch Stege und Strebebögen mit der Laterne verbunden"""
    for i in range(4):
        d = dreh(i, [(1, -1)])[0]
        cx, cz = .665 * d[0], .665 * d[1]
        h = .19
        y1 = SL + 11.20
        Q = quad(cx, cz, h)
        g.sweep('Stone', Q, [(.02, Y0 - .02), (.02, Y0 + .10), (0, Y0 + .14), (0, Y0 + .52), (.022, Y0 + .55), (.022, Y0 + .58), (0, Y0 + .62), (0, y1)], closed=True, **k(.95))
        g.poly('Stone', [(x, y1, z) for x, z in Q], n=(0, 1, 0), **k(1))
        for j in range(4):
            w = Wand([Q[j], Q[(j + 1) % 4]])
            if w.n[0][0] * d[0] + w.n[0][1] * d[1] < 0:
                continue
            blende(g, w, h, .24, Y0 + .68, y1 - .32, 0, .20, 1)
            blende(g, w, h, .24, Y0 + .22, Y0 + .36, 0, .12, 1)
            x, z = w.xz(h, 0)
            g.fig('ch_wimperg', x, y1 - .22, z, w.yaw(0), .40)
        for x, z in Q:
            g.fig('ch_fiale', x * .985, y1 - .10, z * .985, 0, .58)
        Q2 = quad(cx, cz, .115)
        y2 = SL + 11.95
        block(g, Q2, y1 - .02, y2, **k(1))
        for j in range(4):
            w = Wand([Q2[j], Q2[(j + 1) % 4]])
            x, z = w.xz(.115, 0)
            g.fig('ch_wimperg', x, y2 - .22, z, w.yaw(0), .25)
        g.fig('ch_fiale', cx, y2 - .16, cz, 0, 1.18)
        # Steg zur Laterne, oben schräg abgedeckt; darüber der Strebebogen
        n = (d[0] * D2, d[1] * D2)
        q = (-n[1], n[0])
        r0, r1, b = RL - .03, .665 * math.sqrt(2) - .12, .075
        for s in (-1, 1):
            v = [(n[0] * r + q[0] * b * s, n[1] * r + q[1] * b * s) for r in (r0, r1)]
            g.poly('Stone', [(v[0][0], Y0, v[0][1]), (v[1][0], Y0, v[1][1]), (v[1][0], y1 + .12, v[1][1]), (v[0][0], y1 + .22, v[0][1])], n=(q[0] * s, 0, q[1] * s), **k(1))
        P = lambda r, y, s: (n[0] * r + q[0] * s, y, n[1] * r + q[1] * s)
        g.dach('Stone', [P(r0, y1 + .22, -b - .02), P(r1, y1 + .12, -b - .02), P(r1, y1 + .12, b + .02), P(r0, y1 + .22, b + .02)], **k(1))
        B = [(r1 + .02, y1 + .42), (r1 - .06, y1 + .62), (r0 + .08, y1 + .84), (r0, y1 + .98)]
        g.tube('Stone', [P(r, y, 0) for r, y in B], [.045, .04, .04, .045], 6, **k(1))
        g.tube('Stone', [P(r, y, 0) for r, y in ((r1, y1 + .20), (r1 - .10, y1 + .45), (r0 + .12, y1 + .55), (r0, y1 + .50))], .030, 6, **k(1))


def helm(g):
    """achtseitiger durchbrochener Helm: Grate mit Krabben, zwei Kränze, schmale Schlitze"""
    ya, yb = SL + 13.95, SL + 16.88
    ra, rb = .50, .105
    R = lambda y: ra + (rb - ra) * (y - ya) / (yb - ya)
    T = [math.radians(22.5 + 45 * i) for i in range(8)]
    e = lambda t, y, f=1.0: (R(y) * f * math.sin(t), y, -R(y) * f * math.cos(t))
    ST = [ya, SL + 14.35, SL + 14.86, SL + 14.95, SL + 15.36, SL + 15.45, SL + 16.10, yb]
    OFFEN = {1: .46, 3: .46, 5: .34}                       # Stufen mit Schlitz: Anteil der Feldbreite
    for i in range(8):
        a, b = T[i], T[(i + 1) % 8]
        mt = a + math.radians(22.5)
        n = (math.sin(mt), .14, -math.cos(mt))
        for j in range(len(ST) - 1):
            y0, y1 = ST[j], ST[j + 1]
            A0, B0, A1, B1 = (np.array(e(t, y)) for y in (y0, y1) for t in (a, b))
            q = OFFEN.get(j)
            S = [(0, 1)] if q is None else [(0, .5 - q / 2), (.5 + q / 2, 1)]
            for s0, s1 in S:
                F = [A0 + (B0 - A0) * s0, A1 + (B1 - A1) * s0, A1 + (B1 - A1) * s1, A0 + (B0 - A0) * s1]
                for v, f in ((n, 1.0), ((-n[0], -.14, -n[2]), .90)):
                    g.poly('Stone', [(p[0] * f, p[1], p[2] * f) for p in F], n=v, **k(1))
            if q:                                         # Laibungen der Schlitze
                for s in (.5 - q / 2, .5 + q / 2):
                    p0, p1 = A0 + (B0 - A0) * s, A1 + (B1 - A1) * s
                    c = (math.cos(mt) * (1 if s < .5 else -1), 0, math.sin(mt) * (1 if s < .5 else -1))
                    g.poly('Stone', [tuple(p0), tuple(p1), (p1[0] * .9, p1[1], p1[2] * .9), (p0[0] * .9, p0[1], p0[2] * .9)], n=c, **k(1))
        g.tube('Stone', [e(a, ya, 1.02), e(a, yb, 1.04)], [.030, .018], 6, **k(1))
        for j in range(12):
            y = SL + 14.42 + .205 * j
            p = e(a, y, 1.03)
            g.fig('ch_krabbe', p[0], y, p[2], -a, 1.45 - .035 * j)
    for y in (SL + 14.90, SL + 15.40):
        P = [(p[0], p[2]) for p in (e(t, y) for t in T)]
        P = P if flaeche2(P) < 0 else P[::-1]
        g.sweep('Stone', P, [(-.05, y - .055), (.022, y - .045), (.034, y - .02), (.034, y + .02), (.012, y + .045), (-.05, y + .055)], closed=True, **k(1))
    g.lathe('Stone', (0, 0), [(.10, yb - .10), (.115, yb - .02), (.10, yb + .01)], 8, **k(1))
    g.fig('ch_kreuzblume', 0, yb - .01, 0, 0, 1.0)


def bau():
    g = Geo()
    becken(g)
    gitter(g)
    schalen(g)
    unten(g)
    oben(g)
    laterne(g)
    eckpfeiler(g)
    helm(g)
    g.kol(eck(RG + .30, 8, 45), -.5, SL)
    Q = eck(RG + .03, 8, 45)
    for i in range(8):
        a, b = Q[i], Q[(i + 1) % 8]
        n = lambda p, f: (p[0] * f, p[1] * f)
        g.kol([a, b, n(b, .985), n(a, .985)], SL, SL + 1.6)
    g.kol(quad(0, 0, 1.2), -.2, SL + 14)
    return g


def strahler():
    L = []
    for i in range(4):
        a = math.radians(45 + 90 * i)
        for b in (-.5, .5):
            L.append(((3.0 * math.sin(a + b), SL + .75, -3.0 * math.cos(a + b)), 45.0))
    return L
