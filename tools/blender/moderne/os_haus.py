"""Haus Altmarkt (Altmarkt 4), Kopfbau an der Ecke zur Wilsdruffer Straße: Arkaden, Säulenportal mit Bronzegruppen, Balustrade mit Obelisken,
gesprengter Giebel, Dachreiter.

Westfront aus der Entzerrung eines frontalen Fotos, Nordfront nach zwei Schrägfotos (vier Achsen, Mauer beginnt 0,9 m westlich der Katasterecke),
Dach und Dachreiter nach Laserdaten. Angenommen: Räume, Tiefe des Laubengangs (Mitte liegt auf dem ersten Westbogen), Figuren frei gestaltet.
"""
from oslib import *

MITTE = (623.0, 79.0)
INFO = info('os_haus.glb', MITTE, ao_weite=3.0, teilhoehe=9.0, notes='Westfront entzerrt, Nordfront nach Schrägfotos, Dach nach Laserdaten; Räume, Tiefe des Laubengangs und Figuren angenommen')
WE, NO = Wand([KN_, KS]), Wand([KO, KN_])                                            # West- und Nordfront
RO, RS = Wand([WW, KO]), Wand([KS, ZN])                                              # kurze Rücksprünge zu den beiden Zeilen
HO = Wand([(628.7, 96.9), HI])                                                       # Hofseite
L = WE.L
U = 1.0                                                                              # Boden der Arkaden
XW = [3.04, 6.86, 10.66, 22.09, 25.88, 29.70]
XN = [3.0, 7.0, 11.0, 15.0]
R, KA, DICK = 1.08, 4.45, .85                                                        # Bögen: Radius, Kämpfer, Mauerdicke
R0, R1, DR = 12.47, 20.28, .20                                                       # Mittelrisalit
CM = 16.375
G_ = [(0, 10.24), (.05, 10.25), (.09, 10.34), (.20, 10.40), (.26, 10.54), (.40, 10.60), (.42, 10.72), (.04, 10.80)]
Z_ = [(0, 22.88), (.05, 22.90), (.08, 23.02), (.22, 23.10), (.27, 23.24), (.44, 23.32), (.48, 23.46), (.48, 23.54), (0, 23.62)]
H_ = [(0, 26.18), (.05, 26.20), (.10, 26.36), (.28, 26.44), (.33, 26.58), (.58, 26.66), (.64, 26.82), (.64, 26.92), (-.45, 27.02)]
TR, FI = 27.90, 34.45


def fassade(g, w, s0, s1, A, d=0.0, bogen=True, hoch=True, tuer=()):
    """ein Abschnitt der Front mit den Achsen A: Stein unten, Putz darüber, Dachgeschoss mit Fensterpaaren"""
    stein, putz, oben = [], [], []
    B = [(c, R, KA) for c in A] if bogen else []
    if lmlib.FLACH:
        felder(g, w, s0, s1, -.6, 10.3, [], d, 'OQuader')
        for c, r, y in B:
            X = c + r * np.array([-1, -.7, 0, .7, 1])
            g.between(w, X, np.full(5, U), y + r * np.array([0, .7, 1, .7, 0]), d + .03, 'ADunkel', **N0)
    else:
        bogenwand(g, w, s0, s1, -.6, 6.0, B, d, 'OQuader') if B else felder(g, w, s0, s1, -.6, 6.0, [], d, 'OQuader')
    for c in A:
        stein.append(fenster(g, w, c, .98, 7.32, 9.33, d, rand=.10, oben=.10, unten=.10, re=5, bank=False))
        if not lmlib.GROB:                                                           # vergoldete Leiste um die Fenster des Zwischengeschosses
            P = [(c - .73, 7.0), (c - .73, 9.24), (c - .80, 9.24), (c - .80, 9.80), (c + .80, 9.80), (c + .80, 9.24), (c + .73, 9.24), (c + .73, 7.0), (c - .73, 7.0)]
            g.sweep('AGold', P, [(.016, d), (.016, d + .014), (-.016, d + .014), (-.016, d)], w=w, plane='v', smooth=False, **N0)
        if hoch:
            putz.append(bogenfenster(g, w, c, 1.78, 10.92, 13.92, .42, d, rand=.30, oben=.28, gold=True))
            haube(g, w, c, 2.40, 15.06, d + .02, .32, .30, unten=14.55)
        else:
            putz.append(fenster(g, w, c, 1.24, 10.95, 13.95, d, rand=.24, re=4))
        if not lmlib.GROB:                                                           # Brüstungsfeld, geschweiftes Feld zwischen den oberen Fenstern
            kasten(g, w, c - .80, c + .80, 15.86, 16.62, d, d + .028, 'OPutzKopf', 'flrtb', **ST)
            Y = np.linspace(19.44, 20.42, 9)
            X = .84 - .16 * np.sin(np.pi * np.clip((Y - 19.55) / .75, 0, 1)) ** .8
            P = [(c - x, y) for x, y in zip(X, Y)] + [(c + x, y) for x, y in zip(X[::-1], Y[::-1])]
            n = (w.n[0][0], 0, w.n[0][1])
            g.poly(SIMS, [f3(w, a, d + .05, b) for a, b in P], n=n, **ST)
            g.sweep(SIMS, P, [(0, d), (0, d + .05)], w=w, plane='v', closed=True, **ST)
            kasten(g, w, c - .52, c + .52, 19.60, 20.24, d + .05, d + .07, SIMS, 'flrtb', **ST)
        putz.append(fenster(g, w, c, 1.26, 17.17, 19.22, d, rand=.26, oben=.20, unten=.30, re=4, gitter_=True))
        putz.append(fenster(g, w, c, 1.26, 20.66, 22.42, d, rand=.26, oben=.22, unten=.16, re=4))
        oben.append(fenster(g, w, c, 2.10, 24.22, 25.68, d, n=2, rand=.22, oben=.20, unten=.60, sp=1, re=3, bank=False))
        if not lmlib.GROB:                                                           # Brüstungsfelder unter den Dachgeschossfenstern
            for q in (-1, 1):
                kasten(g, w, *sorted((c + q * .16, c + q * 1.0)), 23.74, 24.10, d + .05, d + .075, SIMS, 'flrtb', **ST)
    o = rahmen_ops
    felder(g, w, s0, s1, -.6 if lmlib.FLACH else 6.0, 10.3, o(stein), d, 'OQuader')
    felder(g, w, s0, s1, 10.3, 22.95, o(putz), d, 'OPutzKopf')
    felder(g, w, s0, s1, 23.5, 26.3, o(oben), d, HELL)
    if lmlib.GROB:
        return
    P = [s0] + [q for c in A for q in ((c - R, c + R) if bogen else (c - .8, c + .8))] + [s1]
    for a, b in zip(P[::2], P[1::2]):
        if b - a > .1:
            kasten(g, w, a, b, -.6, 1.62, d, d + .07, 'AGranit', 'flrt', **ST)
    for c in A if bogen else ():                                                     # glatter Bogenrahmen auf dem Quaderwerk
        bogenrand(g, w, c, R, KA, d - DICK, d, .34, .035, SIMS)
        leibung(g, w, c - R, c + R, -.6, KA, d - DICK, d, STEIN, 'lr', **ST)
        kasten(g, w, c - R - .02, c + R + .02, -.6, U, d - DICK, d + .07, 'AGranit', 't', **ST)


def pfeiler(g, w, L_, d=0.0):
    """helle Wandvorlagen: Bereiche (von, bis), im Sockel als flache Steinvorlage"""
    for a, b in L_:
        lisene(g, w, a, b, 10.78, 22.92, d, .10)
        kasten(g, w, a, b, 23.55, 26.25, d, d + .07, HELL, 'flr', **ST)
        kasten(g, w, a, b, 23.55, 24.20, d, d + .09, SIMS, 'flrt', **ST)
        if not lmlib.GROB:
            kasten(g, w, a, b, 5.95, 10.28, d, d + .05, 'OQuader', 'flr', **ST)
            kasten(g, w, a - .04, b + .04, 9.42, 9.56, d, d + .10, SIMS, 'flrtb', **ST)


def portal(g):
    """vier Säulen auf Granitsockeln, Gebälk mit Bronzegruppen, Gitterbalkon, Bogentor in die Hotelhalle"""
    w, d = WE, DR
    ST2 = dict(age=.35, ash=0)
    DS, DV = 1.20, 1.86                                                              # Säulenachse und Vorderkante des Gebälks
    S = [CM - 3.82, CM - 2.56, CM + 2.56, CM + 3.82]
    r, k = 1.43, 4.18
    # Rückwand des Portals
    felder(g, w, R0, R1, 7.3, 10.3, [], d, 'OQuader')
    if lmlib.FLACH:
        g.rect(w, R0, R1, -.6, 7.3, d, 'OQuader', **ST)
        X = CM + r * np.array([-1, -.7, 0, .7, 1])
        g.between(w, X, np.full(5, U), k + r * np.array([0, .7, 1, .7, 0]), d + .03, 'ADunkel', **N0)
    else:
        bogenwand(g, w, R0, R1, -.6, 7.3, [(CM, r, k)], d, 'OQuader')
        bogenrand(g, w, CM, r, k, d - .8, d, .30, .06, SIMS)
        leibung(g, w, CM - r, CM + r, -.6, k, d - .8, d, STEIN, 'lr', **ST)
        haube(g, w, CM, 3.5, 6.36, d, .72, .30, unten=5.98)
        z = d - 1.9                                                                  # Halle hinter dem Tor
        for s, q in ((CM - r, 1), (CM + r, -1)):
            v = Wand([w.xz(s, z), w.xz(s, d - .78)]) if q < 0 else Wand([w.xz(s, d - .78), w.xz(s, z)])
            v = Wand([w.xz(s, d - .78), w.xz(s, z)]) if v.n[0] @ (np.array(w.xz(CM, z)) - np.array(w.xz(s, z))) < 0 else v
            g.rect(v, 0, v.L, U, 5.7, 0, 'APutzHell', **ST)
        liegend(g, w, CM - r, CM + r, z, d - .7, 5.7, 'APutzHell', False)
        liegend(g, w, CM - r, CM + r, z - .1, d + .1, U + .004, 'AGranit')
        if lmlib.GROB:
            g.scheibe_raum(w, CM - r, CM + r, U, 5.7, z, 4)
        else:
            glasfeld(g, w, [CM - r, CM - .8, CM + .8, CM + r], [U, 3.55, 5.7], z, (), 4, offen=(0, 1), mat='GRahmenS')
            ladenraum(g, w, CM - 3.2, CM + 3.2, 'cafe', 7, U=U, vorn=z - .06, tiefe=5.0, oben=5.6)
            lampe(w, CM, z - 2, 4.4, 260)
            schrift(g, w, CM, 8.44, .50, 'HAUS', d + .05, 'AGold', dick=.12)
            schrift(g, w, CM, 7.64, .50, 'ALTMARKT', d + .05, 'AGold', dick=.12)
    # Säulen
    for s in S:
        c = w.xz(s, DS)
        if lmlib.GROB:
            g.lathe(STEIN, c, [(.47, 1.9), (.42, 8.2), (.56, 9.35)], 6 if lmlib.FLACH else 10, **ST2)
        else:
            g.lathe(STEIN, c, [(.60, 1.98), (.60, 2.08), (.63, 2.12), (.63, 2.20), (.55, 2.26), (.50, 2.32), (.49, 2.42), (.485, 4.0), (.47, 6.2), (.445, 8.06), (.50, 8.09), (.50, 8.16), (.44, 8.19)], 28, **ST2)
            g.lathe(SIMS, c, [(.42, 8.18), (.44, 8.4), (.50, 8.75), (.58, 9.02), (.62, 9.06), (.66, 9.14), (.66, 9.24), (.60, 9.30), (.60, 9.32)], 28, **ST2)
            blattkorb(g, c, 8.20, 9.02)
        for v, m, e in ((w, s, 0), (Wand([w.xz(s + 1, DS), w.xz(s - 1, DS)]), 1.0, 1)):
            q = DS if not e else 0
            kasten(g, v, m - .66, m + .66, -.6, 1.98, q, q + .66, 'AGranit', 'flrt', **ST)
            kasten(g, v, m - .64, m + .64, 9.32, 9.46, q, q + .64, SIMS, 'flrtb', **ST)
        kasten(g, w, s - .44, s + .44, -.6, 9.46, d, d + .10, STEIN, 'flr', **ST)      # Vorlage an der Wand
    # Gebälk: verkröpft über den Säulenpaaren
    a0, a1, b0, b1 = S[0] - .58, S[1] + .58, S[2] - .58, S[3] + .58
    P = [(a0, 0), (a0, DV), (a1, DV), (a1, DV - .12), (b0, DV - .12), (b0, DV), (b1, DV), (b1, 0)]
    g.sweep(STEIN, P, [(0, 9.46), (0, 9.86), (.03, 9.88), (.03, 10.24)], w=w, smooth=False, **ST)
    g.sweep(SIMS, P, [(.03, 10.22), (.09, 10.30), (.14, 10.40), (.34, 10.46), (.38, 10.60), (.52, 10.66), (.54, 10.80), (.54, 10.88), (-.4, 10.96)], w=w, **EIS)
    g.poly(SIMS, [f3(w, s, e, 9.46) for s, e in P[::-1]], n=(0, -1, 0), **ST)
    g.poly('GPlatten', [f3(w, s, e, 10.93) for s, e in P], n=(0, 1, 0), **ST)
    for q in (-1, 1):                                                                # Postamente mit den Figurengruppen
        c = CM + q * 3.20
        block(g, w, c - 1.04, c + 1.04, 10.9, 11.86, .32, DV - .02, STEIN)
        if not lmlib.GROB:
            g.sweep(SIMS, [(c - 1.04, .32), (c - 1.04, DV - .02), (c + 1.04, DV - .02), (c + 1.04, .32)], [(0, 11.84), (.05, 11.86), (.09, 11.94), (.09, 12.02), (-.9, 12.04)], w=w, **EIS)
        else:
            liegend(g, w, c - 1.04, c + 1.04, .3, DV, 11.87, SIMS)
        paar(g, w, c - q * .05, 1.02, 11.98, q)
    if not lmlib.GROB:                                                               # geschwungenes Gitter zwischen den Postamenten
        n = 24
        T = np.linspace(-1, 1, n + 1)
        F = lambda t: (CM + t * 2.12, 1.30 + .42 * float(np.clip(1.6 * (1 - t * t), 0, 1)))
        for y in (11.06, 11.98):
            g.tube('AEisen', [f3(w, *F(t), y) for t in T], .020, 5, **N0)
        vor, g.grp = g.grp, 'nah'
        for i, t in enumerate(T):
            g.tube('AEisen', [f3(w, *F(t), 11.06), f3(w, *F(t), 11.98)], .010, 4, **N0)
        for i in range(0, n, 1):
            a, b = F(T[i]), F(T[i + 1])
            for r_ in (1, -1):
                g.tube('AGold', [f3(w, *(a if r_ > 0 else b), 11.10), f3(w, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + .02, 11.54), f3(w, *(a if r_ > 0 else b), 11.94)], .009, 4, **N0)
        g.grp = vor
    # Fenster über dem Balkon
    ops = [bogenfenster(g, w, CM, 1.86, 11.06, 14.02, .44, d, rand=.30, oben=.24, brust=0, gold=True)]
    for q in (-1, 1):
        ops.append(fenster(g, w, CM + q * 1.72, .52, 11.06, 13.95, d, rand=.17, fl=1, re=4, bank=False, kampf=13.4))
    haube(g, w, CM, 2.7, 15.12, d + .04, .34, .32)
    if not lmlib.FLACH:                                                              # geschweiftes Steinfeld mit einer Garbe aus Weinlaub darüber
        K = [(2.12, 14.50), (2.12, 14.74), (1.86, 14.92), (1.62, 15.22), (1.46, 15.62), (1.40, 16.02), (1.44, 16.34), (1.58, 16.46), (1.74, 16.50), (1.74, 17.02)]
        P = [(CM + x, y) for x, y in K] + [(CM - x, y) for x, y in K[::-1]]
        g.poly(SIMS, [f3(w, a, d + .035, b) for a, b in P], n=(w.n[0][0], 0, w.n[0][1]), **ST)
        if not lmlib.GROB:
            g.sweep(SIMS, P[::-1], [(0, d), (0, d + .035)], w=w, plane='v', closed=True, smooth=False, **ST)
            garbe(g, w, CM, 15.62, d + .035)
    ops.append(fenster(g, w, CM, 3.06, 17.32, 19.40, d, n=2, rand=.26, oben=.30, unten=.32, re=4, gitter_=True))
    ops.append(fenster(g, w, CM, 3.06, 20.82, 22.60, d, n=2, rand=.26, oben=.24, unten=.24, re=4))
    if not lmlib.GROB:
        kasten(g, w, CM - 1.79, CM + 1.79, 19.78, 20.52, d, d + .04, SIMS, 'flrtb', **ST)
    felder(g, w, R0, R1, 10.3, 22.95, rahmen_ops(ops), d, 'OPutzKopf')
    q = fenster(g, w, CM, 3.06, 24.02, 25.74, d, n=2, rand=.26, oben=.32, unten=.1, re=3, bank=False)
    felder(g, w, R0, R1, 23.5, 27.05, rahmen_ops([q]), d, 'OPutzKopf')
    pfeiler(g, w, [(R0 + .02, R0 + .98), (R1 - .98, R1 - .02)], d)
    pfeiler(g, w, [(R0 + .98, R0 + 1.56), (R1 - 1.56, R1 - .98)], d - .05)
    wangen(g, w, R0, R1, -.6, 27.0, 0, d, 'OPutzKopf', 'lr', **ST)
    balustrade(g, w, R0 + .02, R1 - .02, [(R0 + .02, R0 + 1.56), (R1 - 1.56, R1 - .02)], 23.60, 24.62, d + .24, tief=.34)
    for s in (R0 - .28, R1 + .28):
        fallrohr(g, w, s, .9, 26.2)


def garbe(g, w, c, y, d):
    """flaches Pflanzenrelief über dem Mittelfenster: Stängel, nach außen fallende Blätter und Trauben"""
    r = random.Random(11)
    T = lambda pts, rr, n=6: g.tube('ARelief', [f3(w, c + a, d + b, y + e) for a, b, e in pts], rr, n, **ST)
    for a in (-.10, 0, .10):
        T([(a * .6, .02, 0), (a, .06, .5), (a * 1.6, .05, .95)], [.045, .040, .025])
    for q in (-1, 1):
        for h, l, u in ((.10, .34, .22), (.34, .46, .30), (.62, .44, .26), (.84, .32, .20)):
            T([(0, .03, h), (q * l * .45, .11, h + u), (q * l * .85, .10, h + u * .85), (q * l, .05, h + u * .30)], [.035, .085, .075, .012], 7)
    for i in range(16):
        o = f3(w, c + r.gauss(0, .07), d + .10, y + .62 + .30 * r.random())
        g.lathe('ARelief', (o[0], o[2]), [(0, o[1] - .05), (.05, o[1]), (0, o[1] + .05)], 6, **ST)


def blattkorb(g, c, y0, y1):
    """Weinlaub am Säulenkapitell: versetzte Blätter, Trauben und Ranken"""
    vor, g.grp = g.grp, 'nah'
    z = random.Random(int(c[1] * 10))
    ra = lambda y: .43 + .16 * ((y - y0) / (y1 - y0)) ** 1.6
    for j in range(4):
        y = y0 + .10 + (y1 - y0 - .16) * j / 3.3
        n = 9
        for i in range(n):
            t = 2 * math.pi * (i + .5 * (j % 2)) / n + z.uniform(-.08, .08)
            r = ra(y)
            e, h = np.array([math.cos(t), 0, math.sin(t)]), np.array([-math.sin(t), 0, math.cos(t)])
            o = np.array([c[0], y, c[1]]) + e * (r + .015)
            if z.random() < .30:                                                     # Traube
                for q in range(6):
                    p = o + h * z.uniform(-.045, .045) + np.array([0, -.13 + .045 * q, 0]) + e * .012
                    g.lathe(SIMS, (p[0], p[2]), [(0, p[1] - .030), (.030, p[1]), (0, p[1] + .030)], 6, **ST)
                continue
            m = z.uniform(1.35, 1.75)
            A = [z.uniform(-.4, .4) + math.pi * 2 * k_ / 5 for k_ in range(5)]
            for a in A:                                                              # fünf Lappen
                u = h * math.cos(a) + np.array([0, 1, 0]) * math.sin(a)
                g.tube(SIMS, [tuple(o), tuple(o + u * .055 * m + e * .020), tuple(o + u * .105 * m + e * .004)], [.030 * m, .038 * m, .008], 5, **ST)
        for i in range(n):
            t0, t1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
            P = [(c[0] + (ra(y) + .012) * math.cos(t0 + (t1 - t0) * q), y + .06 * math.sin(q * 2 * math.pi + j), c[1] + (ra(y) + .012) * math.sin(t0 + (t1 - t0) * q)) for q in (0, .33, .66, 1)]
            g.tube(SIMS, P, .012, 4, **ST)
    g.grp = vor


def giebel(g):
    """gesprengter Bogengiebel vor der Balustrade: zwei eingerollte Schenkel, Spruchband ohne Text"""
    w, d = WE, DR + .01
    n = (w.n[0][0], 0, w.n[0][1])
    y0 = 26.0
    A = [(-2.05, y0), (-2.05, 26.95), (-2.80, 26.96), (-2.72, 27.50), (-2.42, 28.12), (-1.95, 28.75), (-1.40, 29.30), (-.98, 29.66), (-.66, 29.86)]
    I = [(-.62, 29.52), (-.74, 29.16), (-.70, 28.78), (-.46, 28.44), (0, 28.27)]
    P = [(CM + a, b) for a, b in A + I] + [(CM - a, b) for a, b in (A + I[:-1])[::-1]]
    g.poly('OPutzKopf', [f3(w, a, d, b) for a, b in P[::-1]], n=n, **ST)
    v = rueck(w, 0, L, d - .55)
    g.poly(SIMS, [f3(v, L - a, 0, b) for a, b in P], n=(v.n[0][0], 0, v.n[0][1]), **ST)
    for q in (-1, 1):
        K = [(CM + q * a, b) for a, b in ([(-a, b) for a, b in A[2:]])]
        K = K if q < 0 else K[::-1]
        K = [(CM - 0 + (s - CM), y) for s, y in K]
        if lmlib.GROB:
            for (a, u), (b, o) in zip(K[:-1], K[1:]):
                g.poly(SIMS, [f3(w, a, d, u), f3(w, b, d, o), f3(w, b, d - .55, o), f3(w, a, d - .55, u)], n=(0, 1, 0), **ST)
            continue
        K = sorted(K)
        g.sweep(SIMS, K, [(.18, d - .60), (.18, d + .34), (.10, d + .38), (.05, d + .36), (-.02, d + .24), (-.10, d + .20), (-.16, d + .10), (-.34, d + .08), (-.38, d + .04), (-.38, d)], w=w, plane='v', caps=True, **EIS)
    if lmlib.GROB:
        return
    vor, g.grp = g.grp, 'nah'                                                         # geschwungenes Spruchband, bewusst ohne Schrift
    X = np.linspace(-1.32, 1.32, 25)
    m = 27.72 + .46 * (np.abs(X) / 1.32) ** 2.1
    t = d + .06 + .10 * (1 - (X / 1.32) ** 2)
    k = 'OSimsDunkel'
    for o in (-1, 1):                                                                # Band bauscht sich in der Mitte nach vorn
        V = np.zeros((25, 2, 3))
        for q, h in enumerate((-.23, .23)):
            for i, x in enumerate(X):
                V[i, q] = f3(w, CM + x, float(t[i]) + (.02 if o > 0 else -.02), float(m[i]) + h)
        N = np.broadcast_to(np.array([w.n[0][0], 0, w.n[0][1]]) * o, V.shape).copy()
        g.grid(k, V if o > 0 else V[:, ::-1], N, np.stack([np.broadcast_to(X[:, None], (25, 2)), np.broadcast_to([[0, .46]], (25, 2))], -1), **ST)
    for h in (-.23, .23):
        g.tube(k, [f3(w, CM + x, float(a), float(b) + h) for x, a, b in zip(X, t, m)], .028, 6, **ST)
    for q in (-1, 1):                                                                # aufgerollte Enden
        g.tube(k, [f3(w, CM + q * a, d + b, y) for a, b, y in ((1.30, .06, 28.00), (1.30, .08, 28.20), (1.30, .06, 28.42))], [.05, .06, .05], 6, **ST)
        g.tube(k, [f3(w, CM + q * a, d + .05, y) for a, y in ((1.30, 28.30), (1.52, 28.46), (1.74, 28.56), (1.92, 28.52))], [.21, .19, .15, .05], 8, **ST)
    g.grp = vor


def laubengang(g):
    """Gang hinter der Nordfront mit Kreuzgewölben und Laternen; er endet am ersten Bogen der Westfront"""
    w, d0, d1 = NO, -DICK, -5.35
    k, h = 4.45, 1.15
    m = (d0 + d1) / 2
    E = [.75, 5.0, 9.0, 13.0, NO.L - DICK]                                            # Gurtbögen zwischen den Feldern
    liegend(g, w, .3, NO.L - .3, 0, d1, U, 'GPlatten')
    v = rueck(w, .3, NO.L - .1, d0)
    X = [NO.L - .1 - c for c in XN]
    if lmlib.GROB:
        g.rect(v, 0, v.L, U, 6.0, 0, STEIN, **ST)
        if lmlib.FLACH:
            g.rect(w, .3, NO.L - .3, U, 5.6, d1, 'ADunkel', **N0)
            return
    else:
        bogenwand(g, v, 0, v.L, U - .2, 5.9, sorted((x, R, KA) for x in X), 0, STEIN)
    B = [(c, 1.35, 4.05) for c in XN]                                                # verglaste Bögen zum Lokal
    bogenwand(g, w, .3, NO.L - .3, U - .2, 5.9, B, d1, STEIN) if not lmlib.GROB else g.rect(w, .3, NO.L - .3, U, 5.9, d1, STEIN, **ST)
    for i, c in enumerate(XN):
        if lmlib.GROB:
            g.scheibe_raum(w, c - 1.35, c + 1.35, U + .3, 5.2, d1 + .03, 4)
            continue
        bogenrand(g, w, c, 1.35, 4.05, d1 - .5, d1, .22, .05, SIMS)
        leibung(g, w, c - 1.35, c + 1.35, U, 4.05, d1 - .5, d1, STEIN, 'lr', **ST)
        z = d1 - .42
        S = [c - 1.35, c - .55, c + .55, c + 1.35]
        glasfeld(g, w, S, [U, 3.55, 5.42], z, (), 4, offen=(0, 1), mat='GRahmenS')
        liegend(g, w, c - 1.35, c + 1.35, z - .07, d1 + .02, U + .003, 'GPlatten')     # Schwelle unter der Verglasung
        ladenraum(g, w, c - 1.33, c + 1.33, 'cafe', 40 + i, U=U, vorn=z - .06, tiefe=4.2, oben=5.4)
        lampe(w, c, z - 1.8, 4.2, 170)
        kreuzgewoelbe(g, w, E[i] + (.35 if i else 0), E[i + 1] - (.35 if i < 3 else 0), d1, d0, k, h)
        laterne(g, w.xz((E[i] + E[i + 1]) / 2, m), 3.95, .78, 120, kette=k + h)
    if lmlib.GROB:
        liegend(g, w, .3, NO.L - .3, 0, d1, 5.5, 'APutzHell', False)
        return
    for e in E[1:4]:                                                                 # Gurtbögen quer zum Gang
        for s, r in ((e - .35, -1), (e + .35, 1)):
            q = Wand([w.xz(s, d0), w.xz(s, d1)] if r < 0 else [w.xz(s, d1), w.xz(s, d0)])
            q = q if (q.n[0] @ w.t[0]) * r > 0 else Wand([q.xz(q.L), q.xz(0)])
            bogenwand(g, q, 0, q.L, U - .2, 5.9, [(q.L / 2, 1.62, 3.72)], 0, STEIN)
            bogenrand(g, q, q.L / 2, 1.62, 3.72, -.35, 0, .16, .03, SIMS)
            leibung(g, q, q.L / 2 - 1.62, q.L / 2 + 1.62, U, 3.72, -.35, 0, STEIN, 'lr', **ST)
    for s, r in ((.3, 1), (NO.L - DICK, -1)):                                        # Stirnwände: Osten geschlossen, Westen der Bogen zum Platz
        q = Wand([w.xz(s, d1), w.xz(s, d0)] if r > 0 else [w.xz(s, d0), w.xz(s, d1)])
        q = q if (q.n[0] @ w.t[0]) * r > 0 else Wand([q.xz(q.L), q.xz(0)])
        if r > 0:
            g.rect(q, 0, q.L, U - .2, 5.9, 0, STEIN, **ST)
        else:
            c = np.array(WE.xz(XW[0], -DICK)) - np.array(q.xz(0))
            bogenwand(g, q, 0, q.L, U - .2, 5.9, [(float(c @ q.t[0]), R, KA)], 0, STEIN)


def nischen(g):
    """verglaste Bögen der Westfront: rechts und links des Portals Lokale, etwas zurückgesetzt"""
    w = WE
    if lmlib.FLACH:
        return
    for i, c in enumerate(XW[1:]):
        z = -DICK - (.75 if i < 2 else .12)
        a, b = c - R - .12, c + R + .12
        if z < -DICK - .3:
            liegend(g, w, a, b, z, -DICK + .02, 5.62, 'APutzHell', False)
            for s, r in ((a, 1), (b, -1)):
                q = Wand([w.xz(s, z), w.xz(s, -DICK)])
                q = q if (q.n[0] @ w.t[0]) * r > 0 else Wand([q.xz(q.L), q.xz(0)])
                g.rect(q, 0, q.L, U, 5.62, 0, STEIN, **ST)
        liegend(g, w, a, b, z, .02, U + .003, 'GPlatten')
        if lmlib.GROB:
            g.scheibe_raum(w, a, b, U, 5.62, z, 4)
            continue
        glasfeld(g, w, [a, c - .58, c + .58, b], [U, 3.35, 4.45, 5.62], z, (), 4, offen=(0, 1, 2), mat='GRahmenS')
        for x in (-.05, .05):
            kasten(g, w, c + x - .02, c + x + .02, U, 3.35, z - .03, z + .06, 'GRahmenS', 'flr')
        ladenraum(g, w, a, b, 'cafe' if i != 1 else 'waren', 20 + i, U=U, vorn=z - .06, tiefe=4.6, oben=5.6)
        lampe(w, c, z - 1.8, 4.4, 180)
        if i in (0, 3):
            schrift(g, w, c, 4.62, .26, ('KAFFEE', '', '', 'KAFFEEHAUS')[i], -.30, 'AGold' if i == 3 else 'GSchriftWeiss', dick=.18)


def dach(g):
    """Walmdach mit höherem Mittelteil, dahinter der kupferne Dachreiter"""
    w, t = WE, HO
    e, b = -.42, -18.55
    F = lambda s, d, y: f3(w, s, d, y)
    r0, r1, dm = 8.6, L - 8.0, -9.3
    A, B, C, E = F(.42, e, TR), F(L - .42, e, TR), F(L - .42, b, TR), F(.42, b, TR)
    P, Q = F(r0, dm, FI), F(r1, dm, FI)
    m = 'OZiegel'
    for p in ([A, B, Q, P], [C, E, P, Q], [E, A, P], [B, C, Q]):
        g.dach(m, p, age=.4, ash=0)
    a0, a1, h0, h1, y = 8.3, 24.5, 12.5, 20.2, 35.95                                  # angehobener Mittelteil
    v, h = [F(a0, e, TR + .04), F(a1, e, TR + .04)], [F(a0, b, TR + .04), F(a1, b, TR + .04)]
    p, q = F(h0, dm, y), F(h1, dm, y)
    mk = lambda s: F(s, dm, FI - .03)
    for z in ([v[0], v[1], q, p], [h[1], h[0], p, q], [v[0], p, mk(10.4)], [h[0], p, mk(10.4)], [v[1], q, mk(22.4)], [h[1], q, mk(22.4)]):
        g.dach(m, z, age=.4, ash=0)
    if not lmlib.GROB:
        for z in ([A, P], [B, Q], [P, mk(10.4)], [Q, mk(22.4)], [v[0], p], [v[1], q], [p, q], [C, Q], [E, P], [h[0], p], [h[1], q]):
            g.tube('OFirst', [tuple(np.array(k) + np.array([0, .03, 0])) for k in z], .11, 6, **N0)
        for w2, s0, s1 in ((WE, .3, L - .3), (NO, .3, NO.L - .3)):                    # Dachboden hinter der Balustrade
            liegend(g, w2, s0, s1, -1.0, -.1, 27.0, 'GKies')
    D = Dach(TR, FI, e, dm)
    for w2, S in ((WE, (7.2, L - 7.2)), (NO, (7.0, 11.0))):
        for s in S:
            ochsenauge(g, w2, s, D)
    dachreiter(g)


def ochsenauge(g, w, c, D):
    """steinerne Gaube mit ovalem Fenster hinter der Balustrade"""
    y0, y1, h = 27.85, 29.10, .80
    d = D.tiefe(y0) + .05
    f, nl, nr, nv = _nn(w)
    X = np.linspace(-h, h, 3 if lmlib.GROB else 11)
    Y = y1 + .42 * (1 - (X / h) ** 2)
    if lmlib.GROB:
        g.rect(w, c - h, c + h, y0, y1, d, SIMS, **ST)
        g.scheibe_raum(w, c - .28, c + .28, 28.2, 29.05, d + .02, 3)
    else:
        op = lmlib.Op(c, .62, 28.12, 29.04, 'oval', n=20)
        g.panel(w, c - h, c + h, y0, y1, [op], d=d, mat=SIMS, **ST)
        P = [(c + .31 * math.cos(t), 28.58 + .46 * math.sin(t)) for t in np.linspace(math.pi, -math.pi, 21)[:-1]]
        g.sweep(SIMS, P, [(.13, d), (.13, d + .06), (.02, d + .06), (0, d + .02), (0, d - .14)], w=w, plane='v', closed=True, **ST)
        g.scheibe_raum(w, c - .32, c + .32, 28.10, 29.06, d - .12, 3)
        for a, b, u, o in ((-.02, .02, 28.1, 29.06), (-.32, .32, 28.56, 28.60)):
            kasten(g, w, c + a, c + b, u, o, d - .12, d - .08, 'AHolz', 'flrtb')
        for q in (-1, 1):
            kasten(g, w, *sorted((c + q * h, c + q * (h - .22))), y0, y1 + .02, d, d + .10, SIMS, 'flrt', **ST)
    g.between(w, c + X, np.full(len(X), y1 - .001), Y, d, SIMS, **ST)
    for q, n in ((-1, nl), (1, nr)):
        g.poly('OSchiefer', [f(c + q * h, d, y0), f(c + q * h, d, y1), f(c + q * h, D.tiefe(y1), y1)], n=n, **N0)
    P = [(c + x * 1.14, y + .02) for x, y in zip(X, Y)]
    g.sweep('ABlei', P, [(.10, D.tiefe(y1 + .4) - .1), (.10, d + .20), (0, d + .20), (0, d)], w=w, plane='v', **N0)


def _nn(w):
    return lambda s, d, y: f3(w, s, d, y), (-w.t[0][0], 0, -w.t[0][1]), (w.t[0][0], 0, w.t[0][1]), (w.n[0][0], 0, w.n[0][1])


def dachreiter(g):
    """kupferner Aufsatz: geschweifter Sockel, offene Laterne aus vier Pfeilern mit Bögen, Kugel und Spitze"""
    w, m, d, k = WE, CM + .05, -9.3, 'AKupfer'
    Q = lambda r: [w.xz(m - r, d + r), w.xz(m + r, d + r), w.xz(m + r, d - r), w.xz(m - r, d - r)]
    S = lambda pr, mat=k: g.sweep(mat, Q(1.0), [(r - 1.0, y) for r, y in pr], closed=True, **N0)
    e, h = .66, .19                                                                  # Pfeilerachsen und halbe Pfeilerbreite
    if lmlib.GROB:
        for (r0, y0), (r1, y1) in zip([(1.32, 34.2), (1.0, 36.6)], [(1.0, 36.6), (1.0, 37.5)]):
            a, b = Q(r0), Q(r1)
            for i in range(4):
                j = (i + 1) % 4
                g.poly(k, [(a[i][0], y0, a[i][1]), (a[j][0], y0, a[j][1]), (b[j][0], y1, b[j][1]), (b[i][0], y1, b[i][1])], **N0)
    else:
        S([(1.36, 34.0), (1.26, 34.9), (1.10, 35.8), (1.01, 36.5), (.98, 37.0), (.98, 37.2), (1.10, 37.28), (1.14, 37.38), (1.14, 37.46), (.9, 37.54)])
    g.poly(k, [(q[0], 37.5, q[1]) for q in Q(1.0)], n=(0, 1, 0), **N0)
    for x, z in ((-e, -e), (e, -e), (e, e), (-e, e)):
        R_ = [w.xz(m + x + a, d + z + b) for a, b in ((-h, h), (h, h), (h, -h), (-h, -h))]
        for i in range(4):
            v = Wand([R_[i], R_[(i + 1) % 4]])
            g.rect(v, 0, v.L, 37.48, 39.60, 0, k, **N0)
        if not lmlib.GROB:
            for y in (37.60, 38.90):
                g.sweep(k, R_, [(0, y), (.045, y + .02), (.045, y + .08), (0, y + .10)], closed=True, **N0)
    for i in range(4):                                                               # Bögen zwischen den Pfeilern
        c0, c1 = Q(e + h)[i], Q(e + h)[(i + 1) % 4]
        for v, dd in ((Wand([c0, c1]), 0), (Wand([c1, c0]), -2 * h)):
            if lmlib.GROB:
                if not dd:
                    g.rect(v, 0, v.L, 39.4, 40.05, 0, k, **N0)
                continue
            g.panel(v, .28, v.L - .28, 38.95, 40.05, [lmlib.Op(v.L / 2, .94, 38.95, 39.02, 'arch', n=12)], d=dd, mat=k, **N0)
            if not dd:
                g.sweep(k, [(v.L / 2 + .47 * math.cos(t), 39.02 + .47 * math.sin(t)) for t in np.linspace(math.pi, 0, 13)], [(.06, 0), (.06, .03), (0, .03), (0, -2 * h)], w=v, plane='v', **N0)
    if lmlib.GROB:
        a, o = Q(1.24), w.xz(m, d)
        for i in range(4):
            j = (i + 1) % 4
            g.poly(k, [(a[i][0], 40.1, a[i][1]), (a[j][0], 40.1, a[j][1]), (o[0], 40.9, o[1])], **N0)
        g.poly(k, [(q[0], 40.09, q[1]) for q in a[::-1]], n=(0, -1, 0), **N0)
    else:
        S([(.84, 39.96), (.92, 40.00), (.96, 40.08), (1.16, 40.16), (1.23, 40.26), (1.23, 40.34), (.74, 40.52), (.44, 40.70), (.32, 40.86)])
        g.poly('AKupferDunkel', [(q[0], 40.0, q[1]) for q in Q(.84)[::-1]], n=(0, -1, 0), **N0)
    g.lathe(k, w.xz(m, d), [(.34, 40.5), (.28, 40.72), (.40, 40.76), (.56, 40.96), (.61, 41.22), (.56, 41.48), (.38, 41.70), (.15, 41.80), (.09, 41.90), (.045, 42.05), (.025, 43.6), (0, 43.7)], 8 if lmlib.GROB else 20, **N0)
    if not lmlib.GROB:
        g.lathe('AGold', w.xz(m, d), [(0, 42.02), (.11, 42.13), (0, 42.26)], 12, **N0)


def bau():
    g = Geo()
    LAMPEN.clear()
    fassade(g, WE, 0, R0, XW[:3])
    fassade(g, WE, R1, L, XW[3:])
    fassade(g, NO, 0, NO.L, XN)
    fassade(g, RO, 0, RO.L, [2.35], bogen=False, hoch=False)
    fassade(g, RS, 0, RS.L, [2.55], bogen=False)
    PL, PR = [(0, 1.04), (4.38, 5.36), (8.18, 9.20)], [(23.53, 24.51), (27.37, 28.32), (L - 1.04, L)]
    PN = [(0, 1.05), (4.52, 5.48), (8.52, 9.48), (12.52, 13.48), (NO.L - 1.05, NO.L)]
    pfeiler(g, WE, PL + PR)
    pfeiler(g, NO, PN)
    pfeiler(g, RO, [(RO.L - 1.0, RO.L)])
    pfeiler(g, RS, [(0, 1.0)])
    portal(g)
    laubengang(g)
    nischen(g)
    X = lambda w, S: [w.xz(*q) for q in S]
    v = .0 if lmlib.GROB else .10
    A = [RO.xz(0, 0)] + [NO.xz(-v, v)] + X(NO, verkroepft(NO, 0, NO.L, PN)[1:-1]) + [WE.xz(-v, v)] + X(WE, verkroepft(WE, 0, R0, PL)[1:])
    B = X(WE, verkroepft(WE, R1, L, PR)[:-1]) + [WE.xz(L + v, v), RS.xz(RS.L)]
    M = X(WE, verkroepft(WE, R0, R1, [(R0, R0 + 1.56), (R1 - 1.56, R1)], DR))
    for P_, w0, w1 in ((A[:-1] + [WE.xz(CM - 4.4)], 0, 0), ([WE.xz(CM + 4.4)] + B[1:], 0, 0)):                        # Hauptgurt endet beiderseits am Portalgebälk
        g.sweep(SIMS, P_, G_, smooth=False, **EIS)
    g.sweep(SIMS, A + M + B, Z_, smooth=False, **EIS)
    if lmlib.GROB:
        g.sweep(SIMS, A + M + B, H_, **EIS)
    else:                                                                            # Hauptgesims in der Mitte für den Giebel unterbrochen
        e = 2.02
        g.sweep(SIMS, A + M[:3] + X(WE, [(CM - e, DR), (CM - e, -.2)]), H_, smooth=False, **EIS)
        g.sweep(SIMS, X(WE, [(CM + e, -.2), (CM + e, DR)]) + M[-3:] + B, H_, smooth=False, **EIS)
    # Dachbalustrade
    y0, y1, d = 27.0, 27.95, -.12
    PW = [(0, 1.08), (4.39, 5.38), (8.15, 9.23), (12.40, 13.55), (L - 13.55, L - 12.40), (L - 9.23, L - 8.15), (L - 5.38, L - 4.39), (L - 1.08, L)]
    balustrade(g, WE, 0, 13.60, PW[:4], y0, y1, d)
    balustrade(g, WE, L - 13.60, L, PW[4:], y0, y1, d)
    balustrade(g, NO, 0, NO.L, PN, y0, y1, d)
    balustrade(g, RO, 0, RO.L, [(RO.L - .9, RO.L)], y0, y1, d)
    balustrade(g, RS, 0, RS.L, [(0, .9)], y0, y1, d)
    for s in (.75, 4.92, 8.70, 13.02, L - 13.02, L - 8.70, L - 4.92, L - .75):
        obelisk(g, WE, s, y1, d)
    for s in (5.0, 9.0, 13.0, .75):
        obelisk(g, NO, s, y1, d)
    giebel(g)
    dach(g)
    for v in (Wand([RO.xz(-2.4), RO.xz(0)]), Wand([RS.xz(RS.L), RS.xz(RS.L + 2.4)])):                               # Seitenflächen hinter den zurückgesetzten Dachgeschossen
        g.rect(v, 0, v.L, 23.2, TR + .1, 0, 'OPutzKopf', **ST)
    # Hofseite über dem niedrigen Vorbau
    hoffront(g, HO, 0, HO.L, {3.0: 2, 7.2: 2, 11.4: 2}, frei=17.0, unten=False)
    felder(g, HO, 0, HO.L, TRAUFE - .4, TR + .05, [], -.45, 'OPutzOcker')
    kasten(g, HO, 0, HO.L, TR - .16, TR + .04, -.6, .10, 'ODachkasten', 'fb', **ST)
    for w, S in ((WE, (5.0, 8.75, 24.0, 27.8)), (NO, (5.0, 13.0))):                  # Strahler auf dem Hauptgurt
        for s in S:
            strahlerkasten(g, w, s, 10.78, .26)
    # Stufen und Platten
    stufen(g, [NO.xz(.4), KN_, WE.xz(CM - 3.9)], U)
    stufen(g, [WE.xz(CM + 3.9), WE.xz(L - .2)], U)
    k = [(1 - math.cos(t), math.sin(t)) for t in np.linspace(0, math.pi / 2, 4 if lmlib.GROB else 8)]                  # Portaltreppe mit runden Ecken
    V = [(CM - 4.5, 0)] + [(CM - 4.5 + .9 * a, 1.0 + .9 * b) for a, b in k]
    stufen(g, [WE.xz(*q) for q in V + [(2 * CM - a, b) for a, b in V[::-1]]], U, vor=.02)
    liegend(g, WE, CM - 4.5, CM + 4.5, 0, 1.92, U, 'AGranit')
    # Physik
    B = lambda w, a, b, d0, d1, u, o: g.kol([w.xz(a, d1), w.xz(b, d1), w.xz(b, d0), w.xz(a, d0)], u, o)
    g.kol([RO.xz(0), RO.xz(RO.L), NO.xz(NO.L), WE.xz(L), RS.xz(RS.L), HO.xz(0), HO.xz(HO.L)], 5.6, 27.0)
    S = [(0, XN[0] - R)] + [(a + R, b - R) for a, b in zip(XN[:-1], XN[1:])] + [(XN[-1] + R, NO.L)]
    for a, b in S:
        B(NO, a, b, -DICK, 0, -.6, 5.7)
    B(NO, 0, NO.L - DICK, -9.0, -5.8, -.6, 5.7)
    B(NO, 0, .3, -5.8, 0, -.6, 5.7)
    B(WE, XW[0] + R, XW[1] - R, -1.7, 0, -.6, 5.7)
    B(WE, 5.35, CM - 1.43, -1.7, -1.62, -.6, 5.7)
    for a, b in ((XW[1] + R, XW[2] - R), (XW[2] + R, CM - 1.43), (CM + 1.43, XW[3] - R), (XW[3] + R, XW[4] - R), (XW[4] + R, XW[5] - R), (XW[5] + R, L)):
        B(WE, a, b, -1.0, 0, -.6, 5.7)
    B(WE, CM - 1.43, CM + 1.43, -1.9, -1.7, -.6, 5.7)
    B(WE, CM + 1.4, L, -1.2, -.95, -.6, 5.7)
    B(WE, CM - 1.43, L, -2.2, -1.9, -.6, 5.7)
    for s in (CM - 3.82, CM - 2.56, CM + 2.56, CM + 3.82):
        B(WE, s - .6, s + .6, .6, 1.84, -.6, 9.5)
    g.boden([NO.xz(.3, .4), NO.xz(NO.L + .4, .4), NO.xz(NO.L + .4, -5.8), NO.xz(.3, -5.8)], U)
    g.boden([WE.xz(5.3, .4), WE.xz(L, .4), WE.xz(L, -2), WE.xz(5.3, -2)], U)
    return an_ort(g, MITTE)


def strahler():
    return lampen_ort(LAMPEN, MITTE)
