"""Bahnhof Dresden-Neustadt: Empfangsgebäude am Schlesischen Platz, begehbare Empfangshalle mit Glasdach, Flügel, Altan im Nordosten"""
from neulib import *

INFO = {'file': 'neu_empfang.glb', 'teilhoehe': 99.0, 'zelle': 48.0, 'ao_weite': 5.0, 'boden': -1.0, 'x': 753.82, 'z': -1692.06, 'yaw': 44.5, 'notes': 'Empfangsgebäude Bahnhof Neustadt'}
MI = 3.15                                       # Symmetrieachse
PO = (-16.75, 23.05)                            # Portale
PF = [(-24.3, -20.2), (-13.3, -9.0), (15.3, 19.6), (26.5, 30.6)]      # Pfeiler neben den Portalen
R0, R1, RQ, RF = -22.8, 29.1, 26.2, 54.9        # Innenraum
B0, B1 = -8.0, 14.3                             # Gurtbögen, dazwischen das Oberlicht
L0, L1, LQ0, LQ1 = -5.4, 11.7, 34.6, 46.4       # Oberlicht
HB = [-19.75, -8.25, 3.25, 14.75, 26.25]        # Achsen der Bogenfenster zur Bahnsteighalle
SP, CR = 12.0, 16.5                             # Kämpfer und Scheitel des Gewölbes


def y_decke(q):
    h, r = (RF - RQ) / 2, CR - SP
    R = (h * h + r * r) / (2 * r)
    return SP + r - R + math.sqrt(max(R * R - (q - (RF + RQ) / 2) ** 2, 0))


def giebelbogen(s, c, br=17.8, y0=15.3, y1=18.3):
    h, r = br / 2, y1 - y0
    R = (h * h + r * r) / (2 * r)
    return y0 + r - R + np.sqrt(np.maximum(R * R - (np.asarray(s, float) - c) ** 2, 0))


def front(g):
    w = Wand([(H0, QF), (H1, QF)])
    S = lambda a: a - H0
    portale = [Op(S(c), 6.7, YI, 8.4, 'arch') for c in PO]
    fenster = [Op(S(c), 4.0, .75, 8.15, 'arch') for c in (MI - 7.85, MI, MI + 7.85)]
    ops = sorted(portale + fenster, key=lambda o: o.c)
    g.panel(w, 0, w.L, -1.8, 14.6, ops, mat='Stone', **K)
    fr = [(.62, .0), (.62, .16), (.40, .20), (.36, .10), (.12, .10), (.08, 0), (0, 0)]
    for o in fenster:
        g.fenster(w, o, .5, frame=fr, glas='NGlasKlar', cols=4, rows=6, holz='NStahl')
        g.box(w, o.a - .5, o.b + .5, .45, .75, 0, .35, 'Stone', **G_)
        for q in (-1, 1):                                          # Schlussstein und Kämpfer
            g.box(w, o.c + q * 2.35 - .38, o.c + q * 2.35 + .38, 7.9, 8.3, 0, .30, 'Stone', **G_)
        g.box(w, o.c - .32, o.c + .32, 10.0, 11.0, 0, .42, 'Stone', c=.05, **G_)
    for o in portale:
        g.fenster(w, o, .7, frame=[(1.15, 0), (1.15, .30), (.86, .36), (.80, .20), (.44, .20), (.40, .08), (.06, .08), (0, 0)], glas=None)
        if not lmlib.FLACH:
            s = np.linspace(o.a, o.b, 25)
            g.between(w, s, np.full(25, 3.55), o.hi(s), -.68, 'NGlasKlar', age=0, ash=0)
        else:
            s = np.linspace(o.a, o.b, 13)
            g.between(w, s, np.full(13, YI), o.hi(s), .05, 'NFenster', **N0)
        for i in range(9):
            x = o.a + .06 + (o.w - .12) * i / 8
            g.box(w, x - .045, x + .045, 3.5, float(o.hi(x)), -.70, -.58, 'NStahl', faces='flr', **N0)
        for y in (3.5, 5.1, 6.7, 8.3, 9.9):
            h = o.half(y) if y > 8.4 else o.w / 2
            g.box(w, o.c - h, o.c + h, y - .05, y + .07, -.70, -.57, 'NStahl', faces='ftb', **N0)
        zifferblatt(g, w, o.c, 9.35, .82, -.45, 'HUhr', 'HZiffer', zeit=(1.5, 6.0))
        g.scheibe(w, o.c, 9.35, [(.95, -.62), (.95, -.44), (.84, -.40), (.82, -.45)], 28, 'NStahl', **N0)
        # Eingang: feststehende Felder außen, in der Mitte offene Türen
        for i in range(7):
            x = o.a + .06 + (o.w - .12) * i / 6
            g.box(w, x - .05, x + .05, YI, 3.5, -.72, -.58, 'NStahl', faces='flr', **N0)
        g.box(w, o.a, o.b, 1.95, 2.05, -.72, -.58, 'NStahl', faces='ftb', **N0)
        for i in range(6):
            p, q = o.a + o.w * i / 6 + .06, o.a + o.w * (i + 1) / 6 - .06
            g.scheibe_klar(w, p, q, 2.08, 3.45, -.65, 0, mat='NGlasKlar')
            if i in (0, 5):
                g.scheibe_klar(w, p, q, YI + .05, 1.95, -.65, 0, mat='NGlasKlar')
                x0, x1 = H0 + p - .06, H0 + q + .06
                g.kol([(x0, QF - .55), (x1, QF - .55), (x1, QF - .75), (x0, QF - .75)], YI, 3.5)
        # Vordach aus Stahl und Glas
        x0, x1 = H0 + o.c - 5.6, H0 + o.c + 5.6
        g.poly('NGlasDach', [(x0, 4.35, QF + 5.2), (x1, 4.35, QF + 5.2), (x1, 4.0, QF + 1.5), (x0, 4.0, QF + 1.5)], n=(0, 1, 0), **N0)
        klotz(g, 'NStahl', x0 - .1, x1 + .1, 4.12, 4.42, QF + 5.15, QF + 5.3)
        for i in range(6):
            x = x0 + (x1 - x0) * i / 5
            g.poly('NStahl', [(x, 4.32, QF + 5.2), (x, 3.97, QF + 1.5), (x, 3.80, QF + 1.5), (x, 4.16, QF + 5.2)], n=(1, 0, 0), **N0)
            if i in (0, 5):
                g.tube('NStahl', [(x, -.8, QF + 4.9), (x, 4.2, QF + 4.9)], .07, 8, **N0)
                g.kol([(x - .1, QF + 5.0), (x + .1, QF + 5.0), (x + .1, QF + 4.8), (x - .1, QF + 4.8)], -1, 4.1)
    # Pfeiler mit Quaderung, gekuppelte Säulen vor den Fensterachsen
    vor = []
    for a, b in PF:
        p, q = S(a), S(b)
        g.box(w, p, q, -1.8, 12.95, 0, 1.45, 'Bossen', faces='flr', c=.05, **K)
        g.box(w, p - .12, q + .12, -1.8, .55, 0, 1.60, 'Stone', faces='flrt', **K)
        g.box(w, p - .10, q + .10, 7.95, 8.35, 0, 1.56, 'Stone', faces='flrtb', **G_)
        vor.append(((p + q) / 2, q - p + .1, 1.5))
        g.kol([(a, QF + 1.5), (b, QF + 1.5), (b, QF), (a, QF)], -1.8, 13)
    for c in (MI - 3.95, MI + 3.95):
        p, q = S(c) - 1.65, S(c) + 1.65
        g.box(w, p, q, -1.8, .75, 0, 1.25, 'Stone', faces='flrt', **K)
        for d in (-.78, .78):
            g.column((c + d, QF + .68), .42, .75, 12.95, w=None, segs=16, **K)
        vor.append(((p + q) / 2, q - p, 1.2))
        g.kol([(c - 1.65, QF + 1.25), (c + 1.65, QF + 1.25), (c + 1.65, QF), (c - 1.65, QF)], -1.8, 13)
    for c in (B0 - .1, B1 + .1):
        g.box(w, S(c) - .7, S(c) + .7, -1.8, .75, 0, 1.25, 'Stone', faces='flrt', **K)
        g.column((c, QF + .68), .42, .75, 12.95, w=None, segs=16, **K)
        vor.append((S(c), 1.3, 1.2))
    vor.sort()
    g.sweep('Stone', kropf(w, vor), profil_gebaelk(12.95, 14.6, .65), **G_)
    # Segmentgiebel über den Portalen
    for c in PO:
        s = np.linspace(max(0, S(c) - 8.9), min(w.L, S(c) + 8.9), 25)
        o = giebelbogen(s, S(c))
        g.between(w, s, np.full(25, 14.6), o, .10, 'Stone', **K)
        g.sweep('Stone', list(zip(s, o)), [(.75, -.6), (.75, .95), (.55, .95), (.45, .72), (.22, .60), (.16, .35), (0, .28), (0, .1)], w=w, plane='v', caps=True, **G_)
        g.box(w, S(c) - .55, S(c) + .55, 15.0, 18.9, 0, .75, 'Stone', **G_)
        for q in (-1, 1):
            g.scheibe(w, S(c) + q * 3.6, 15.75, [(.62, .1), (.62, .28), (.44, .30), (.40, .16), (0, .16)], 20, 'Stone', **G_)
        g.lathe('Stone', (c, QF - .1), [(.55, 18.9), (.55, 19.3), (.30, 19.4), (.24, 19.9), (.38, 20.2), (.12, 20.6), (0, 20.7)], 12, **G_)
        g.tube('NStahl', [(c, 20.5, QF - .1), (c, 26.5, QF - .1)], .05, 6, **N0)
        # Rücken des Giebels, damit er vom Dach aus nicht hohl aussieht
        b = Wand([(H1, QF - .5), (H0, QF - .5)])
        g.between(b, w.L - s[::-1], np.full(25, 14.6), o[::-1], 0, 'Stone', **K)
    # Attika mit Schriftfeld, die Schrift setzt bahnhof_neustadt.gd
    p, q = S(B0 - .4), S(B1 + .4)
    g.box(w, p, q, 14.6, 17.0, -.5, .15, 'Stone', faces='ft', **K)
    g.box(w, p + .9, q - .9, 14.95, 16.65, .15, .32, 'NSchild', faces='flrtb', **N0)
    g.sweep('Stone', [(p, 0), (q, 0)], [(.15, 16.9), (.30, 17.0), (.55, 17.15), (.55, 17.4), (0, 17.45)], w=w, caps=True, **G_)
    for a, b in ((H0, PO[0] - 3.35), (PO[0] + 3.35, PO[1] - 3.35), (PO[1] + 3.35, H1)):
        g.kol([(a, QF), (b, QF), (b, RF), (a, RF)], -1.8, 17)


def seitenwaende(g):
    for w, x in ((Wand([(H0, 24.4), (H0, QF)]), -1), (Wand([(H1, QF), (H1, 24.4)]), 1)):
        g.panel(w, 0, w.L, -1.8, 16.9, [], mat='Stone', **K)
        g.sweep('Stone', [(0, 0), (w.L, 0)], [(.05, 16.0), (.25, 16.2), (.50, 16.55), (.50, 16.85), (0, 16.95)], w=w, **G_)
        g.sweep('Stone', [(0, 0), (w.L, 0)], profil_gebaelk(12.95, 14.6, .5), w=w, **G_)
    w = Wand([(H1, 24.4), (H0, 24.4)])
    g.panel(w, 0, w.L, 12.6, 17.2, [], mat='Stone', **K)
    for x0, x1 in ((H0, R0), (R1, H1)):
        g.kol([(x0, QF), (x1, QF), (x1, 24.4), (x0, 24.4)], -1.8, 17)


def dach(g):
    """flach geneigtes Dach, darauf die Glaspyramide mit kurzem First"""
    P = [(H0, 16.95, 24.4), (H1, 16.95, 24.4), (H1, 16.95, QF - .4), (H0, 16.95, QF - .4)]
    hx, hq, qm = 12.6, 10.0, (LQ0 + LQ1) / 2
    I = [(MI - hx, 18.4, qm - hq), (MI + hx, 18.4, qm - hq), (MI + hx, 18.4, qm + hq), (MI - hx, 18.4, qm + hq)]
    T = [(MI - 2.4, 28.6, qm), (MI + 2.4, 28.6, qm)]
    for i in range(4):
        j = (i + 1) % 4
        m = np.mean([P[i], P[j]], 0) - np.array([MI, 0, qm])
        g.poly('NPappe', [P[i], P[j], I[j], I[i]], n=(m[0] * .1, 10, m[2] * .1), **N0)
    F = [(I[0], I[1], T[1], T[0]), (I[1], I[2], T[1], None), (I[2], I[3], T[0], T[1]), (I[3], I[0], T[0], None)]
    for a, b, c, d in F:
        pts = [a, b, c] + ([d] if d else [])
        m = np.mean(pts, 0) - np.array([MI, 18, qm])
        g.poly('NGlasDach', pts, n=(m[0], 6, m[2]), **N0)
        e = d or c
        n = 12 if not lmlib.GROB else 2
        A, B_, C, D = map(np.array, (a, b, c, e))
        for i in range(n + 1):
            f = i / n
            u, o = A + (B_ - A) * f, D + (C - D) * f
            g.tube('NMast', [tuple(u), tuple(o)], .05 if i % n else .10, 4, **N0)
        if not lmlib.GROB:
            for i in range(1, 12):
                f = i / 12
                g.tube('NMast', [tuple(A + (D - A) * f), tuple(B_ + (C - B_) * f)], .035, 4, **N0)
    g.tube('NMast', [T[0], T[1]], .12, 6, **N0)
    klotz(g, 'NStahl', MI - hx - .15, MI + hx + .15, 18.1, 18.45, qm - hq - .15, qm - hq + .15)
    klotz(g, 'NStahl', MI - hx - .15, MI + hx + .15, 18.1, 18.45, qm + hq - .15, qm + hq + .15)


def wand_innen(g):
    # Front von innen, Bogenfenster und Portale wie außen
    w = Wand([(R1, RF), (R0, RF)])
    S = lambda a: R1 - a
    k = N0
    ops = [Op(S(c), 6.7, YI, 8.4, 'arch') for c in PO] + [Op(S(c), 4.0, .75, 8.15, 'arch') for c in (MI - 7.85, MI, MI + 7.85)]
    g.panel(w, 0, w.L, YI, SP + .1, ops, mat='NIWand', **k)
    for o in ops:
        g.fenster(w, o, .2, frame=[(.42, 0), (.42, .06), (.10, .06), (0, 0)], glas=None, mat='NIWand', **k)
    # Rückwand: Bogenfenster zur Bahnsteighalle, unten der Aufgang zum Tunnel
    w = Wand([(R0, RQ), (R1, RQ)])
    S2 = lambda a: a - R0
    auf = Op(S2(MI), TA1 - TA0 + 1.0, YI, 4.6)
    for y0, y1, o in ((YI, 5.0, [auf]), (5.0, SP + .1, [Op(S2(c), 5.9, 5.9, 8.6, 'arch') for c in HB])):
        g.panel(w, 0, w.L, y0, y1, o, mat='NIWand', **k)
        if y0 > 0:
            for q in o:
                g.fenster(w, q, .35, frame=[(.42, 0), (.42, .06), (.10, .06), (0, 0)], glas='NGlasKlar', mat='NIWand', cols=6, rows=4, holz='NStahl', **k)
    # Wände der Stirnseiten bis unter das Gewölbe, mit Blendbogen
    q = np.linspace(RQ, RF, 25)
    Y = np.array([y_decke(t) for t in q])
    for w in (Wand([(R0, RF), (R0, RQ)]), Wand([(R1, RQ), (R1, RF)])):
        s = q - RQ
        g.between(w, s, np.full(25, SP), Y, 0, 'NIWand', **k)
        tuer = [Op(w.L * f, 2.0, YI, 2.4, 'arch') for f in (.28, .5, .72)]
        g.panel(w, 0, w.L, YI, SP, tuer, mat='NIWand', **k)
        for o in tuer:
            g.fenster(w, o, .25, frame=[(.30, 0), (.30, .07), (.06, .07), (0, 0)], glas='NHolzDunkel', mat='NIWand', cols=2, rows=2, holz='NHolzDunkel', **k)
        a = np.radians(np.linspace(180, 0, 33))
        P = [(w.L / 2 + 8.4 * math.cos(t), 6.6 + 6.6 * math.sin(t)) for t in a]
        g.sweep('NIGold', P, [(.30, 0), (.30, .06), (.10, .09), (0, .09), (0, 0)], w=w, plane='v', caps=True, **k)
        g.box(w, w.L / 2 - 8.9, w.L / 2 + 8.9, 6.3, 6.6, 0, .14, 'NIWand', **k)
    # Sockel ringsum
    for w in (Wand([(R0, RF), (R0, RQ)]), Wand([(R1, RQ), (R1, RF)])):
        g.box(w, 0, w.L, YI, YI + .9, 0, .05, 'NISockel', **k)


def gewoelbe(g):
    """flaches Tonnengewölbe in drei Feldern, im mittleren das Oberlicht; gemalte Bänder als dünne Auflagen"""
    A = sorted({R0, B0, B1, R1, L0, L1, *np.linspace(R0, B0, 5), *np.linspace(B1, R1, 5), *np.linspace(L0, L1, 6)})
    Q = sorted({LQ0, LQ1, *np.linspace(RQ, LQ0, 6), *np.linspace(LQ1, RF, 6), *np.linspace(LQ0, LQ1, 6)})
    n_ = lambda q: np.array([0, -1.0, (y_decke(q + .01) - y_decke(q - .01)) / .02 if RQ < q < RF else 0])

    def feld(a0, a1, q0, q1, mat, tief=0.0, na=1, nq=1):
        qq, aa = np.linspace(q0, q1, nq + 1), np.linspace(a0, a1, na + 1)
        V = np.array([[(a, y_decke(q) - tief, q) for q in qq] for a in aa])
        N_ = np.array([[n_(min(max(q, RQ + .02), RF - .02)) for q in qq] for a in aa])
        N_ /= np.linalg.norm(N_, axis=-1, keepdims=True)
        g.grid(mat, V, N_, V[..., [0, 2]], **N0)
    for a0, a1 in zip(A, A[1:]):
        for q0, q1 in zip(Q, Q[1:]):
            if a0 >= L0 - .01 and a1 <= L1 + .01 and q0 >= LQ0 - .01 and q1 <= LQ1 + .01:
                continue
            feld(a0, a1, q0, q1, 'NIDecke')
    if lmlib.GROB:
        return
    # Gurte, Randstreifen und Rahmen des Oberlichts
    for a in (R0 + .5, B0, B1, R1 - .5):
        feld(a - .55, a + .55, RQ, RF, 'NIWand', .10, 1, 24)
        for d in (-.62, .62):
            feld(a + d - .10, a + d + .10, RQ, RF, 'NIGold', .12, 1, 24)
    for q0, q1 in ((RQ, RQ + .6), (RF - .6, RF)):
        feld(R0, R1, q0, q1, 'NIGold', .06, 24, 2)
    for a0, a1 in ((R0 + 1.9, B0 - 1.6), (B1 + 1.6, R1 - 1.9)):         # gemalte Rahmen der Seitenfelder
        for q0, q1, p0, p1 in ((RQ + 2.2, RQ + 2.5, a0, a1), (RF - 2.5, RF - 2.2, a0, a1)):
            feld(p0, p1, q0, q1, 'NIGold', .05, 4, 1)
        for p in (a0, a1 - .3):
            feld(p, p + .3, RQ + 2.2, RF - 2.2, 'NIGold', .05, 1, 20)
        for q in (RQ + 4.6, (RQ + RF) / 2, RF - 4.6):
            ranke(g, (a0 + a1) / 2, q, y_decke, n_)
    y = y_decke(LQ0) - .1
    for a0, a1, q0, q1 in ((L0 - .9, L1 + .9, LQ0 - .9, LQ0), (L0 - .9, L1 + .9, LQ1, LQ1 + .9), (L0 - .9, L0, LQ0, LQ1), (L1, L1 + .9, LQ0, LQ1)):
        klotz(g, 'NIWand', a0, a1, y - .32, y + 1.2, q0, q1)
    for a0, a1, q0, q1 in ((L0 - .75, L1 + .75, LQ0 - .75, LQ0 - .25), (L0 - .75, L1 + .75, LQ1 + .25, LQ1 + .75), (L0 - .75, L0 - .25, LQ0, LQ1), (L1 + .25, L1 + .75, LQ0, LQ1)):
        klotz(g, 'NIGold', a0, a1, y - .36, y - .30, q0, q1)
    flaeche(g, 'NGlasMatt', L0, L1, LQ0, LQ1, y + .25, False, 4)
    for i in range(1, 18):
        x = L0 + (L1 - L0) * i / 18
        klotz(g, 'NStahl', x - .03, x + .03, y + .12, y + .24, LQ0, LQ1)
    for i in range(1, 12):
        q = LQ0 + (LQ1 - LQ0) * i / 12
        klotz(g, 'NStahl', L0, L1, y + .16, y + .24, q - .02, q + .02)
    for a in (L0 - 1.6, L1 + 1.6):
        for q in (LQ0, (LQ0 + LQ1) / 2, LQ1):
            ranke(g, a, q, y_decke, n_, .7)


def ranke(g, a, q, hoehe, n_, k=1.0):
    """gemaltes Kastanienlaub: Stängel und Blätter als flache Auflage unter der Decke"""
    def pt(u, v):
        z = min(max(q + v * k, RQ + .1), RF - .1)
        return (a + u * k, hoehe(z) - .07, z)
    for m in range(5):
        w0 = math.radians(-90 + 40 * (m - 2))
        r = 1.15 if m % 2 == 0 else .85
        cx, cz = r * math.cos(w0) * 1.4, r * math.sin(w0) * -1 - .4
        for b in range(5):
            t = w0 + math.radians(36 * (b - 2))
            P = [(cx, cz)]
            for f, s in ((.35, .10), (.62, .13), (.9, 0), (.62, -.13), (.35, -.10)):
                P.append((cx + .62 * (f * math.cos(t) - s * math.sin(t)), cz - .62 * (f * math.sin(t) + s * math.cos(t))))
            g.poly('NILaub', [pt(*p) for p in P], n=n_(q), **N0)
        L = np.linspace(0, 1, 6)
        X = [(cx * f ** .7, -1.3 + (cz + 1.3) * f) for f in L]
        for (x0, z0), (x1, z1) in zip(X, X[1:]):
            g.poly('NIGold', [pt(x0 - .03, z0), pt(x0 + .03, z0), pt(x1 + .03, z1), pt(x1 - .03, z1)], n=n_(q), **N0)


def einbauten(g):
    flaeche(g, 'NIBoden', R0, R1, RQ + 4.9, RF + .8, YI, True, 3)
    for a, b in ((R0, TA0 - .5), (TA1 + .5, R1)):
        flaeche(g, 'NIBoden', a, b, RQ, RQ + 4.9, YI, True, 3)
    g.boden([(R0, RQ + 4.9), (R1, RQ + 4.9), (R1, QF + .1), (R0, QF + .1)], YI)
    # Stufen zum Tunnel
    n, q1 = 15, RQ + 4.9
    if lmlib.FLACH:
        return
    a, b = TA0 - .5, TA1 + .5
    for i in range(n):
        y, z = YI + (i + 1) * (TY - YI) / n, q1 - i * 4.8 / n
        flaeche(g, 'NKante', a, b, z - 4.8 / n, z, y, True, 9)
        g.rect(Wand([(a, z), (b, z)]), 0, b - a, y - .16, y, 0, 'NKante', **N0)
    flaeche(g, 'NBoden', a, b, 24.0, q1 - 4.8, TY, True, 3)
    g.col += [(a, YI, q1), (b, YI, q1), (b, TY, q1 - 4.8), (a, YI, q1), (b, TY, q1 - 4.8), (a, TY, q1 - 4.8)]
    g.boden([(a, 24.0), (b, 24.0), (b, q1 - 4.8), (a, q1 - 4.8)], TY)
    flaeche(g, 'NDecke2', a, b, 24.4, RQ, 4.6, False, 3)
    for x, s in ((a, 1), (b, -1)):
        w = Wand([(x, RQ), (x, 24.2)]) if s > 0 else Wand([(x, 24.2), (x, RQ)])
        g.rect(w, 0, w.L, TY, 4.6, 0, 'NFliese', **N0)
        klotz(g, 'NISockel', *sorted((x, x - s * .25)), YI, 1.0, RQ, q1)
        g.kol([(x - s * .25, q1), (x, q1), (x, RQ), (x - s * .25, RQ)] if s > 0 else [(x, q1), (x + .25, q1), (x + .25, RQ), (x, RQ)], YI, 2.6)
        g.tube('NMast', [(x + s * .1, YI + 1.0, q1), (x + s * .1, TY + 1.0, q1 - 4.8)], .025, 6, **N0)
    for x0, x1 in ((TA0 - .5, TA0), (TA1, TA1 + .5)):                 # Stirn zwischen Treppe und schmalerem Tunnel
        g.rect(Wand([(x0, 24.7), (x1, 24.7)]), 0, x1 - x0, TY, 4.6, 0, 'NFliese', **N0)
        g.kol([(x0, 24.7), (x1, 24.7), (x1, 24.2), (x0, 24.2)], TY, 4.6)
    g.kol([(R0, RQ), (a, RQ), (a, 24.4), (R0, 24.4)], -1.8, 17)
    g.kol([(b, RQ), (R1, RQ), (R1, 24.4), (b, 24.4)], -1.8, 17)
    g.col += [(a, 4.6, RQ), (b, 4.6, RQ), (b, 12, RQ), (a, 4.6, RQ), (b, 12, RQ), (a, 12, RQ)]
    # Ladenzeile vor der Rückwand, gegenüber drei freistehende Stände
    for x0, x1 in ((R0 + 1.0, a - 1.2), (b + 1.2, R1 - 1.0)):
        zeile(g, x0, x1, RQ, RQ + 4.0, 4.1, 1)
    for c in (MI - 7.85, MI, MI + 7.85):
        zeile(g, c - 3.1, c + 3.1, RF - 3.4, RF - .3, 2.95, -1)
    # Kugelleuchten an langen Pendeln
    for x in (-17.5, -9.6, MI - 4.4, MI + 4.4, 15.9, 23.8):
        for q in (33.0, 48.0):
            y = y_decke(q)
            g.tube('NStahl', [(x, y, q), (x, 7.6, q)], .015, 4, **N0)
            g.lathe('NStahl', (x, q), [(.05, 7.9), (.14, 7.8), (.16, 7.55), (.14, 7.5)], 12, **N0)
            g.lathe('NILampe', (x, q), [(0, 6.92), (.18, 6.98), (.30, 7.2), (.28, 7.4), (.14, 7.52)], 16, **N0)
    # Bänke Rücken an Rücken und Pflanzkübel
    for x in (-12.5, -6.0, 12.0, 18.5):
        for d in (-1, 1):
            for i in range(4):
                z = 40.3 + i * .62
                klotz(g, 'NHolz', x + d * .05, x + d * .52, YI + .43, YI + .48, z - .27, z + .27)
                klotz(g, 'NHolz', x + d * .03, x + d * .07, YI + .48, YI + .92, z - .27, z + .27)
        klotz(g, 'NStahl', x - .4, x + .4, YI + .36, YI + .43, 40.0, 42.5)
        for z in (40.3, 42.2):
            klotz(g, 'NStahl', x - .35, x + .35, YI, YI + .36, z - .04, z + .04)
        g.kol([(x - .5, 42.5), (x + .5, 42.5), (x + .5, 40.0), (x - .5, 40.0)], YI, YI + .9)
        for z in (39.2, 43.3):
            klotz(g, 'NISockel', x - .42, x + .42, YI, YI + .72, z - .42, z + .42)
            g.kol([(x - .42, z + .42), (x + .42, z + .42), (x + .42, z - .42), (x - .42, z - .42)], YI, YI + 1.2)
            for i in range(26):
                t, r = i * 2.4, .10 + .30 * ((i * .618) % 1)
                p = np.array([x + r * math.cos(t), YI + .72, z + r * math.sin(t)])
                q = p + np.array([.22 * math.cos(t), .45 + .35 * ((i * .37) % 1), .22 * math.sin(t)])
                m = (p + q) / 2
                v = np.array([-math.sin(t), 0, math.cos(t)]) * .07
                g.poly('NBlatt', [tuple(p), tuple(m - v), tuple(q), tuple(m + v)], n=(math.cos(t) * .6, .8, math.sin(t) * .6), **N0)


def zeile(g, x0, x1, q0, q1, h, blick):
    """verglaste Läden mit leuchtender Blende; blick = Seite, zu der die Front zeigt (1 zum Platz, -1 zur Rückwand)"""
    y = YI
    fronten = [Wand([(x0, q1), (x1, q1)]) if blick > 0 else Wand([(x1, q0), (x0, q0)])]
    fronten += [Wand([(x0, q0), (x0, q1)]), Wand([(x1, q1), (x1, q0)])]
    for i, w in enumerate(fronten):
        n = max(1, int(round(w.L / 1.55)))
        g.rect(w, 0, w.L, y, y + .35, 0, 'NStahl', **N0)
        for j in range(n):
            p, q = w.L * j / n + .03, w.L * (j + 1) / n - .03
            g.scheibe_raum(w, p, q, y + .35, y + h - .75, -.04, 4)
        for j in range(n + 1):
            s = min(max(w.L * j / n, .03), w.L - .03)
            g.box(w, s - .03, s + .03, y + .35, y + h - .75, -.04, .02, 'NMast', faces='flr', **N0)
        g.box(w, 0, w.L, y + h - .75, y + h, 0, .22 if i == 0 else .02, 'NStahl', faces='flrtb', **N0)
    quader(g, 'NStahl', x0, x1, q0, q1, y + h - .02, y + h, unten=False)
    g.kol([(x0, q1), (x1, q1), (x1, q0), (x0, q0)], y, y + h)


def fluegel(g, rechts):
    """Seitenflügel mit Arkadenfenstern, am Ende ein vortretender Pavillon"""
    f = (lambda a: 2 * MI - a) if rechts else (lambda a: a)
    e, t = f(-73.4), H1 if rechts else H0
    x0, x1 = min(e, t), max(e, t)
    w = Wand([(x0, QF), (x1, QF)])
    S = lambda a: f(a) - x0
    ach = [-59.4, -53.6, -47.8, -42.0, -36.2, -30.4]
    ops = [Op(S(a), 3.1, .35, 6.0, 'arch') for a in ach + [-67.9]]
    pa, pb = sorted((S(-72.2), S(-63.6)))
    g.panel(w, 0, w.L, -1.8, 12.0, sorted([o for o in ops if not pa < o.c < pb], key=lambda o: o.c), mat='Stone', **K)
    v = Wand([(x0 + pa, QF + 1.4), (x0 + pb, QF + 1.4)])
    po = Op(4.3, 4.4, .35, 6.4, 'arch')
    g.panel(v, 0, 8.6, -1.8, 12.0, [po], mat='Stone', **K)
    for s, d in ((pa, -1), (pb, 1)):
        x = x0 + s
        u = Wand([(x, QF), (x, QF + 1.4)]) if d < 0 else Wand([(x, QF + 1.4), (x, QF)])
        g.rect(u, 0, 1.4, -1.8, 12.0, 0, 'Stone', **K)
    fr = [(.55, 0), (.55, .12), (.34, .15), (.30, .06), (.08, .06), (0, 0)]
    for o, ww in [(o, w) for o in ops if not pa < o.c < pb] + [(po, v)]:
        g.fenster(ww, o, .42, frame=fr, cols=3 if o.w < 4 else 4, rows=5, holz='NStahl', glas='GlasHaus')
        g.box(ww, o.a - .4, o.b + .4, .05, .35, 0, .28, 'Stone', **G_)
        g.box(ww, o.c - .26, o.c + .26, o.top - .1, o.top + .75, 0, .30, 'Stone', c=.04, **G_)
    for s in (.55, 8.05):                                           # Lisenen am Pavillon
        g.box(v, s - .55, s + .55, -1.8, 11.2, 0, .22, 'Bossen', faces='flrt', **K)
    U = [(0, 0)] + [(pa, 0), (pa, 1.4), (pb, 1.4), (pb, 0)] + [(w.L, 0)]
    g.sweep('Stone', U, [(.22, -1.8), (.22, -.15), (0, .02)], w=w, **K)
    g.sweep('Stone', U, [(0, 8.55), (.16, 8.65), (.20, 8.85), (0, 8.95)], w=w, **G_)
    g.sweep('Stone', U, profil_gebaelk(10.9, 12.3, .55), w=w, **G_)
    g.sweep('Stone', U, [(0, 12.3), (0, 13.1), (.14, 13.15), (.14, 13.35), (-.35, 13.38), (-.35, 12.4)], w=w, **G_)
    # freie Stirn: verputzt, drei Geschosse mit einfachen Fenstern
    s = Wand([(e, QF), (e, 24.4)]) if rechts else Wand([(e, 24.4), (e, QF)])
    fe = [Op(s.L * (i + .5) / 6, 1.25, y, y + h) for y, h in ((.6, 2.0), (5.0, 2.1), (8.9, 1.8)) for i in range(6)]
    for y0, y1, L in ((-1.8, 4.0, fe[:6]), (4.0, 8.2, fe[6:12]), (8.2, 12.3, fe[12:])):
        g.panel(s, 0, s.L, y0, y1, L, mat='NPutzAussen', age=.3, ash=.4)
    for o in fe:
        g.fenster(s, o, .18, frame=[(.14, 0), (.14, .04), (0, .04), (0, 0)], mat='Stone', cols=2, rows=3, glas='GlasHaus', holz='NStahl')
    for y in (4.0, 8.2):
        g.box(s, 0, s.L, y - .1, y + .12, 0, .10, 'Stone', **G_)
    g.sweep('Stone', [(0, 0), (s.L, 0)], [(0, 12.0), (.3, 12.2), (.3, 12.4), (.05, 12.5), (.05, 13.35), (-.35, 13.38), (-.35, 12.4)], w=s, **G_)
    r = Wand([(x1, 24.4), (x0, 24.4)])
    fr_ = [Op(r.L * (i + .5) / 9, 1.3, 7.6, 9.8) for i in range(9)]
    g.panel(r, 0, r.L, 4.8, 13.3, fr_, mat='NPutzAussen', age=.4, ash=.5)
    for o in fr_:
        g.fenster(r, o, .18, mat='Stone', cols=2, rows=3, glas='GlasHaus', holz='NStahl')
    flaeche(g, 'NPappe', x0, x1, 24.4, QF, 12.5, True, 12)
    flaeche(g, 'NPappe', x0 + pa, x0 + pb, QF, QF + 1.4, 12.5, True, 12)
    for a, q, b, d, h in ((-60, 33, 1.0, .7, 15.2), (-44, 30, .9, .7, 15.0), (-33, 45, 1.2, .7, 15.4)):
        klotz(g, 'Bossen', f(a) - b / 2, f(a) + b / 2, 12.4, h, q - d / 2, q + d / 2, **K)
    a, b = sorted((f(-55.0), f(-49.5)))                           # Lichthof
    klotz(g, 'NPutzAussen', a, b, 12.45, 13.3, 36.5, 41.5)
    flaeche(g, 'NFenster', a + .3, b - .3, 36.8, 41.2, 13.32, True, 9)
    g.kol([(x0, QF), (x1, QF), (x1, 24.4), (x0, 24.4)], -1.8, 12.6)
    g.kol([(x0 + pa, QF + 1.4), (x0 + pb, QF + 1.4), (x0 + pb, QF), (x0 + pa, QF)], -1.8, 12.6)


def altan(g):
    """niedriger Vorbau im Nordosten, einst Eingang zu den Fürstengemächern: Bogenfenster, darüber eine Terrasse mit Balustrade"""
    x0, x1, q0, q1, y = 2 * MI + 73.4, 103.7, 30.2, 55.4, 4.6
    for w, n in ((Wand([(x0, q1), (x1, q1)]), 5), (Wand([(x1, q1), (x1, q0)]), 5), (Wand([(x1, q0), (x0, q0)]), 4)):
        o = [Op(w.L * (i + .5) / n, 2.5, .3, 2.35, 'arch') for i in range(n)]
        g.panel(w, 0, w.L, -1.8, y, o, mat='Stone', **K)
        for q in o:
            g.fenster(w, q, .35, frame=[(.35, 0), (.35, .10), (.06, .10), (0, 0)], cols=3, rows=4, holz='NStahl', glas='GlasHaus')
        g.sweep('Stone', [(0, 0), (w.L, 0)], [(.05, 4.0), (.12, 4.1), (.4, 4.35), (.4, 4.62), (0, 4.66)], w=w, **G_)
        g.balustrade(w, .2, w.L - .2, y + .06, h=1.0, d=-.25, **G_)
    flaeche(g, 'NPlatten', x0, x1, q0, q1, y + .05, True, 6)
    g.kol([(x0, q1), (x1, q1), (x1, q0), (x0, q0)], -1.8, 5.6)


def bau():
    g = Geo()
    front(g)
    seitenwaende(g)
    dach(g)
    if not lmlib.FLACH:
        wand_innen(g)
        gewoelbe(g)
    einbauten(g)
    fluegel(g, False)
    fluegel(g, True)
    altan(g)
    return umbenennen(g)


def strahler():
    L = [((x, 7.0, q), 420.0) for x in (-17.5, -9.6, MI - 4.4, MI + 4.4, 15.9, 23.8) for q in (33.0, 48.0)]
    L += [((c, 3.6, QF + 3.0), 160.0) for c in PO]
    L += [((a, .6, QF + 6.5), 1500.0) for a in (-60, -44, -30, -5, 11, 36, 50, 66)]
    return L
