"""Bahnhof Dresden-Neustadt: dreischiffige Bahnsteighalle auf Hochlage, Fußgängertunnel mit Treppen, Stützmauer zur Hansastraße"""
from neulib import *

INFO = {'file': 'neu_halle.glb', 'teilhoehe': 99.0, 'zelle': 48.0, 'ao_weite': 5.0, 'boden': -1.0, 'x': 753.82, 'z': -1692.06, 'yaw': 44.5, 'notes': 'Bahnsteighalle Bahnhof Neustadt'}
AX = [A0 + FELD * i for i in range(13)]


def stab(g, p, q, r, segs=4, mat='NStahl'):
    g.tube(mat, [p, q], r, segs, **N0)


def fachwerk(g, P, Q, r=.10, d=.045):
    """zwei Gurte P und Q (gleich viele Punkte) mit Streben im Zickzack"""
    g.tube('NStahl', P, r, 4, **N0)
    g.tube('NStahl', Q, r, 4, **N0)
    if lmlib.GROB:
        return
    for i in range(len(P) - 1):
        stab(g, P[i], Q[i + 1], d)
        stab(g, Q[i], P[i + 1], d)
        stab(g, P[i], Q[i], d)


def stuetze(g, a, q):
    """genieteter Doppelpfosten auf Steinsockel, nach oben breiter"""
    if lmlib.FLACH:
        return
    klotz(g, 'NStein', a - .85, a + .85, GLEIS - .3, 6.05, q - .62, q + .62)
    klotz(g, 'NStein', a - .68, a + .68, 6.05, 6.35, q - .48, q + .48)
    for s in (-1, 1):
        b0, b1 = .34, .62
        for d in (-1, 1):
            z = q + d * .30
            P = [(a + s * b0 - .13, 6.35, z), (a + s * b0 + .13, 6.35, z), (a + s * b1 + .16, 14.1, z), (a + s * b1 - .16, 14.1, z)]
            g.poly('NStahl', P, n=(0, 0, d), **N0)
        for d in (-1, 1):
            x0, x1 = a + s * b0 + d * .13, a + s * b1 + d * .16
            g.poly('NStahl', [(x0, 6.35, q - .30), (x0, 6.35, q + .30), (x1, 14.1, q + .30), (x1, 14.1, q - .30)], n=(d, 0, 0), **N0)
    if not lmlib.GROB:
        for z in (q - .28, q + .28):
            for i in range(7):
                y0, y1 = 6.7 + i, 7.7 + i
                b = lambda y: .30 + .28 * (y - 6.35) / 7.75
                stab(g, (a - b(y0), y0, z), (a + b(y1), y1, z), .028)
                stab(g, (a + b(y0), y0, z), (a - b(y1), y1, z), .028)
    g.kol([(a - .8, q + .5), (a + .8, q + .5), (a + .8, q - .5), (a - .8, q - .5)], GLEIS, 14)


def dach(g):
    # Mittelschiff: Schale außen und innen, im Scheitel ein Oberlichtband
    n = 22 if not lmlib.GROB else 8
    q = np.linspace(QA - .6, QB + .6, n + 1)
    Y = np.array([y_bogen(min(max(t, QA), QB)) - (.12 if t < QA or t > QB else 0) for t in q])
    al = np.linspace(A0 - 1.2, A1 + 1.2, 13 if not lmlib.GROB else 4)
    for i in range(n):
        dq, dy = q[i + 1] - q[i], Y[i + 1] - Y[i]
        nn = np.array([0, dq, -dy]) / math.hypot(dq, dy)
        mitte = abs((q[i] + q[i + 1]) / 2 - QM) < 1.75
        for mat, off, s in (('NPappe', .22, 1), ('NDecke', 0, -1)):
            if mitte and s < 0 and not lmlib.FLACH:
                mat = 'NGlasMatt'
            V = np.array([[(a, Y[i] + off, q[i]), (a, Y[i + 1] + off, q[i + 1])] for a in al])
            U = np.array([[(a, q[i]), (a, q[i + 1])] for a in al])
            g.grid(mat, V, np.broadcast_to(nn * s, V.shape).copy(), U, **N0)
    y = y_bogen(QM) + .22
    for s in (-1, 1):
        w = Wand([(A0 + 8, QM + 1.9), (A1 - 8, QM + 1.9)]) if s > 0 else Wand([(A1 - 8, QM - 1.9), (A0 + 8, QM - 1.9)])
        P = [(A0 + 8, y - .1, QM + 1.9 * s), (A1 - 8, y - .1, QM + 1.9 * s), (A1 - 8, y + 1.25, QM), (A0 + 8, y + 1.25, QM)]
        g.poly('NGlasDach', P, n=(0, 1.9, 1.35 * s), **N0)
        if not lmlib.GROB:
            for i in range(0, 62):
                a = A0 + 8 + i * 2
                stab(g, (a, y - .1, QM + 1.9 * s), (a, y + 1.27, QM), .035, 3, 'NMast')
    # Seitenschiffe mit quer liegenden Oberlichtern
    for q0, q1 in ((QS + .5, QB), (QN - .5, QA)):
        s = 1 if q0 > q1 else -1
        y0, y1 = y_pult(q0), y_pult(q1)
        nn = np.array([0, abs(q1 - q0), s * (y1 - y0)])
        for mat, off, t in (('NPappe', .20, 1), ('NDecke', 0, -1)):
            for i in range(12 if not lmlib.GROB else 3):
                L = (A1 - A0 + 2.4) / (12 if not lmlib.GROB else 3)
                a, b = A0 - 1.2 + i * L, A0 - 1.2 + (i + 1) * L
                V = np.array([[(p, y0 + off + (y1 - y0) * f, q0 + (q1 - q0) * f) for f in (0, .33, .67, 1)] for p in (a, (a + b) / 2, b)])
                g.grid(mat, V, np.broadcast_to(nn * t / np.linalg.norm(nn), V.shape).copy(), V[..., [0, 2]], **N0)
        for i in range(12):
            m = A0 + FELD * (i + .5)
            za, zb = q0 + (q1 - q0) * .22, q0 + (q1 - q0) * .80
            ya, yb = y0 + (y1 - y0) * .22, y0 + (y1 - y0) * .80
            for t in (-1, 1):
                g.poly('NGlasDach', [(m + t * 1.75, ya + .22, za), (m + t * 1.75, yb + .22, zb), (m, yb + 1.75, zb), (m, ya + 1.75, za)], n=(t * 1.5, 1.7, 0), **N0)
                if not lmlib.GROB:
                    for j in range(8):
                        f = j / 7
                        z, y = za + (zb - za) * f, ya + (yb - ya) * f
                        stab(g, (m + t * 1.75, y + .24, z), (m, y + 1.77, z), .03, 3, 'NMast')
            for z, y, d in ((za, ya, s), (zb, yb, -s)):
                g.poly('NMast', [(m - 1.75, y + .2, z), (m + 1.75, y + .2, z), (m, y + 1.75, z)], n=(0, 0, d), **N0)
            if not lmlib.FLACH:
                g.poly('NGlasMatt', [(m - 1.7, ya - .02, za), (m + 1.7, ya - .02, za), (m + 1.7, yb - .02, zb), (m - 1.7, yb - .02, zb)], n=-nn, **N0)
        # Rinne am Rand
        w = Wand([(A0 - 1.2, q0), (A1 + 1.2, q0)]) if s > 0 else Wand([(A1 + 1.2, q0), (A0 - 1.2, q0)])
        g.box(w, 0, w.L, y0 - .25, y0 + .32, -.1, .18, 'NMast', **N0)


def tragwerk(g):
    if lmlib.FLACH:
        return
    m = 16 if not lmlib.GROB else 6
    for a in AX:
        Q = np.linspace(QA, QB, m + 1)
        fachwerk(g, [(a, y_bogen(q) - .10, q) for q in Q], [(a, y_bogen(q) - 1.0 - .5 * abs((q - QM) / 17.6) ** 3, q) for q in Q], .11)
        for q0, q1 in ((QB, QS), (QA, QN)):
            T = np.linspace(q0, q1, 9 if not lmlib.GROB else 4)
            fachwerk(g, [(a, y_pult(q) - .10, q) for q in T], [(a, y_pult(q) - .75 - 1.5 * (1 - abs(q - q0) / 17.0) ** 2, q) for q in T], .08)
        for q in (QA, QB):
            stuetze(g, a, q)
    for q in (QA, QB):
        n = 72 if not lmlib.GROB else 12
        L = np.linspace(A0, A1, n + 1)
        fachwerk(g, [(a, 16.0, q) for a in L], [(a, 14.2, q) for a in L], .11, .05)
        # Lichtband zwischen Seitendach und Bogen
        for s in (1, -1):
            w = Wand([(A0, q), (A1, q)]) if s > 0 else Wand([(A1, q), (A0, q)])
            g.rect(w, 0, w.L, 16.2, 18.9, .03, 'NGlasMatt', dy=2, **N0)
            if not lmlib.GROB:
                for i in range(1, 60):
                    g.box(w, w.L * i / 60 - .03, w.L * i / 60 + .03, 16.2, 18.9, .03, .08, 'NStahl', faces='flr', **N0)
                g.box(w, 0, w.L, 17.5, 17.58, .03, .08, 'NStahl', faces='ftb', **N0)
            g.box(w, 0, w.L, 18.7, 19.05, 0, .16, 'NStahl', faces='ftb', **N0)


def giebel(g, a, blick):
    """verglaste Bogenstirn mit Rautengitter, an den Seiten die Binder der Pultdächer"""
    q = np.linspace(QA, QB, 25 if not lmlib.GROB else 9)
    o = np.array([y_bogen(t) for t in q])
    wd = lambda Y: [(a, y, z) for y, z in zip(Y, q)]
    for t in (1, -1):
        for i in range(len(q) - 1):
            g.poly('NGlasStirn', [(a, 14.9, q[i]), (a, 14.9, q[i + 1]), (a, o[i + 1], q[i + 1]), (a, o[i], q[i])], n=(t, 0, 0), **N0)
    x = a + blick * .10
    g.tube('NStahl', [(x, y, z) for y, z in zip(o, q)], .30, 6, **N0)
    for y in (14.2, 15.0):
        g.tube('NStahl', [(x, y, QN), (x, y, QS)] if y < 15 else [(x, y, QA), (x, y, QB)], .16, 4, **N0)
    if lmlib.GROB:
        return
    for i in range(-30, 31):                    # Rauten unter 45 Grad
        for s in (1, -1):
            P = []
            for z in np.linspace(QA, QB, 71):
                y = 15.0 + s * (z - QM) + i * 1.5
                if 15.0 <= y <= y_bogen(z):
                    P.append((x, y, z))
            if len(P) > 1:
                g.tube('NStahl', [P[0], P[-1]], .032, 4, **N0)
    for i in range(24):
        z0, z1 = QA + (QB - QA) * i / 24, QA + (QB - QA) * (i + 1) / 24
        stab(g, (x, 14.2, z0), (x, 15.0, z1), .05)
        stab(g, (x, 15.0, z0), (x, 14.2, z1), .05)
    for i in range(17):                         # Kugeln auf dem Ortgang
        z = QA + (QB - QA) * i / 16
        g.lathe('NStahl', (x, z), [(.05, y_bogen(z) + .2), (.20, y_bogen(z) + .38), (.22, y_bogen(z) + .52), (.12, y_bogen(z) + .68), (0, y_bogen(z) + .72)], 8, **N0)
    for q0, q1 in ((QB, QS), (QA, QN)):
        T = np.linspace(q0, q1, 10)
        for i in range(9):
            stab(g, (x, y_pult(T[i]) - .1, T[i]), (x, 14.2 if y_pult(T[i + 1]) > 14.4 else 12.9, T[i + 1]), .05)
        g.tube('NStahl', [(x, y_pult(q0), q0), (x, y_pult(q1), q1)], .16, 4, **N0)


def aussenwand(g, q, blick):
    """Bogenfenster in jeder Achse, außen und innen gemauert. Zum Empfangsgebäude hin stehen die Fenster der Mitte offen verglast"""
    for t in (1, -1):
        w = Wand([(A0, q + .3 * t), (A1, q + .3 * t)]) if t > 0 else Wand([(A1, q - .3), (A0, q - .3)])
        aus = t == blick
        mat = 'Stone' if aus else 'NStein'
        k = K if aus else N0
        for i in range(12):
            s = i * FELD
            o = Op(s + FELD / 2, 6.0, 7.1, 9.2, 'arch')
            g.panel(w, s, s + FELD, GLEIS - .4, 12.75, [o], mat=mat, **k)
            g.fenster(w, o, .28, glas='NGlasDach' if aus else None, mat=mat, cols=6, rows=5, holz='NStahl' if aus else None, **({'ash': 0} if aus else {}))
            g.box(w, s - .8 if i else 0, s + .8, GLEIS - .4, 12.6, 0, .28, mat, faces='flrt', **k)
        g.box(w, w.L - .8, w.L, GLEIS - .4, 12.6, 0, .28, mat, faces='flrt', **k)
        g.sweep(mat, [(0, 0), (w.L, 0)], [(0, 11.95), (.18, 12.05), (.22, 12.3), (.42, 12.5), (.42, 12.72), (0, 12.75)], w=w, **G_)
        g.sweep(mat, [(0, 0), (w.L, 0)], [(.16, GLEIS - .4), (.16, 6.7), (0, 6.85)], w=w, **k)
    g.kol([(A0, q + .5), (A1, q + .5), (A1, q - .5), (A0, q - .5)], GLEIS - .5, 12.7)


def steige(g):
    x0, x1 = TA1 + .1, TA1 + 9.7
    for v0, v1 in STEIGE:
        m = (v0 + v1) / 2
        for a, b, p, q in ((A0, x0, v0, v1), (x1, A1, v0, v1), (x0, x1, v0, m - 1.6), (x0, x1, m + 1.6, v1)):
            e = (.45 if p == v0 else 0, .45 if q == v1 else 0)
            flaeche(g, 'NBelag', a, b, p + e[0], q - e[1], STEIG, True, 4)
            g.boden([(a, p), (b, p), (b, q), (a, q)], STEIG)
        for v, s in ((v0, -1), (v1, 1)):
            w = Wand([(A1, v), (A0, v)]) if s < 0 else Wand([(A0, v), (A1, v)])
            flaeche(g, 'NKante', A0, A1, *sorted((v, v - .45 * s)), STEIG, True, 8)
            g.rect(w, 0, w.L, STEIG - .14, STEIG, 0, 'NKante', **N0)
            g.rect(w, 0, w.L, GLEIS - .4, STEIG - .14, -.10, 'NBeton', **N0)
            if not lmlib.GROB:
                u = v - 1.05 * s
                flaeche(g, 'NLeit', A0, A1, u - .15, u + .15, STEIG + .004, True, 12)
        for a, s in ((A0, -1), (A1, 1)):
            w = Wand([(a, v0), (a, v1)]) if s < 0 else Wand([(a, v1), (a, v0)])
            g.rect(w, 0, v1 - v0, GLEIS - .4, STEIG, 0, 'NBeton', **N0)
        for i, a in enumerate(np.linspace(A0 + 7, A1 - 7, 9)):
            if x0 - 3 < a < x1 + 3:
                continue
            hbflib.leuchte(g, a, m, STEIG)
            if i % 2:
                hbflib.bank(g, a + 4.5, m, STEIG)
        for a in (A0 + 22, x1 + 6, A1 - 20):
            hbflib.tafel(g, a, m, STEIG)
        treppe(g, x0, x1 - .6, m)
    for q0, q1 in ((QN + .3, -41.6), (-33.3, -24.0), (-15.1, -7.2), (1.8, 10.7), (19.0, QS - .3)):
        flaeche(g, 'NSchotter', A0, A1, q0, q1, GLEIS, True, 5, age=.4)
        g.boden([(A0, q0), (A1, q0), (A1, q1), (A0, q1)], GLEIS)


def treppe(g, a0, a1, m):
    """aus dem Tunnel auf den Bahnsteig, nach Nordosten steigend"""
    if lmlib.FLACH:
        return
    n = 28 if not lmlib.GROB else 7
    h, t = (STEIG - TY) / n, (a1 - a0) / n
    for i in range(n):
        s, y = a0 + i * t, TY + (i + 1) * h
        flaeche(g, 'NKante', s, s + t, m - 1.6, m + 1.6, y, True, 9)
        g.rect(Wand([(s, m - 1.6), (s, m + 1.6)]), 0, 3.2, y - h, y, 0, 'NKante', **N0)
    flaeche(g, 'NBelag', a1, a1 + .6, m - 1.6, m + 1.6, STEIG, True, 4)
    g.col += [(a0, TY, m - 1.6), (a1, STEIG, m - 1.6), (a1, STEIG, m + 1.6), (a0, TY, m - 1.6), (a1, STEIG, m + 1.6), (a0, TY, m + 1.6)]
    g.boden([(a1, m - 1.6), (a1 + .6, m - 1.6), (a1 + .6, m + 1.6), (a1, m + 1.6)], STEIG)
    for s in (-1, 1):
        w = Wand([(a1, m + 1.6), (a0, m + 1.6)]) if s > 0 else Wand([(a0, m - 1.6), (a1, m - 1.6)])
        g.rect(w, 0, w.L, TY - .2, STEIG, 0, 'NFliese', dy=1.2, **N0)
        z = m + s * 1.72
        e = [(a0, TY, m + s * 1.6), (a1, TY, m + s * 1.6), (a1, STEIG + 1.1, m + s * 1.6), (a0, STEIG + 1.1, m + s * 1.6)]
        g.col += [e[0], e[1], e[2], e[0], e[2], e[3]]
        klotz(g, 'NKante', a0 - .25, a1, STEIG, STEIG + .12, *sorted((m + s * 1.6, m + s * 1.85)))
        g.tube('NMast', [(a0 - .12, STEIG + 1.05, z), (a1, STEIG + 1.05, z)], .028, 6, **N0)
        if not lmlib.GROB:
            for i in range(38):
                a = a0 + (a1 - a0) * i / 37
                stab(g, (a, STEIG + .1, z), (a, STEIG + 1.05, z), .012 if i % 6 else .025, 4, 'NMast')
            g.tube('NMast', [(a0, TY + .95, m + s * 1.5), (a1, STEIG + .95, m + s * 1.5)], .024, 6, **N0)
    # Brüstung über dem Tunnelmund
    klotz(g, 'NKante', a0 - .25, a0, STEIG, STEIG + .12, m - 1.85, m + 1.85)
    g.tube('NMast', [(a0 - .12, STEIG + 1.05, m - 1.72), (a0 - .12, STEIG + 1.05, m + 1.72)], .028, 6, **N0)
    if not lmlib.GROB:
        for i in range(25):
            z = m - 1.72 + 3.44 * i / 24
            stab(g, (a0 - .12, STEIG + .1, z), (a0 - .12, STEIG + 1.05, z), .012 if i % 6 else .025, 4, 'NMast')
    w = Wand([(a0, m - 1.6), (a0, m + 1.6)])
    g.rect(Wand([w.p[1], w.p[0]]), 0, 3.2, TH - .02, STEIG, 0, 'NFliese', **N0)
    e = [(a0, TH, m - 1.6), (a0, TH, m + 1.6), (a0, STEIG + 1.1, m + 1.6), (a0, STEIG + 1.1, m - 1.6)]
    g.col += [e[0], e[1], e[2], e[0], e[2], e[3]]


def tunnel(g):
    if lmlib.FLACH:
        return
    q0, q1 = -39.4, QS + 1.2
    flaeche(g, 'NBoden', TA0, TA1, q0, q1, TY, True, 3)
    g.boden([(TA0, q0), (TA1 + .1, q0), (TA1 + .1, q1), (TA0, q1)], TY)
    flaeche(g, 'NDecke2', TA0, TA1, q0, q1, TH, False, 3)
    m = [(a + b) / 2 for a, b in STEIGE]
    w = Wand([(TA0, q1), (TA0, q0)])
    for i in range(int(w.L / 3)):
        g.rect(w, i * w.L / 21, (i + 1) * w.L / 21, TY, TH, 0, 'NFliese', **N0)
    g.col += [(TA0, TY, q0), (TA0, TY, q1), (TA0, TH, q1), (TA0, TY, q0), (TA0, TH, q1), (TA0, TH, q0)]
    r = [q0] + sorted(x for c in m for x in (c - 1.6, c + 1.6)) + [q1]
    for a, b in zip(r[::2], r[1::2]):
        g.rect(Wand([(TA1, a), (TA1, b)]), 0, b - a, TY, TH, 0, 'NFliese', **N0)
        g.kol([(TA1, b), (TA1 + .1, b), (TA1 + .1, a), (TA1, a)], TY, TH)
    g.rect(Wand([(TA0, q0), (TA1, q0)]), 0, TA1 - TA0, TY, TH, 0, 'NFliese', **N0)
    g.col += [(TA0, TY, q0), (TA1, TY, q0), (TA1, TH, q0), (TA0, TY, q0), (TA1, TH, q0), (TA0, TH, q0)]
    if not lmlib.GROB:
        for i in range(17):
            z = q1 - 2.5 - i * 3.6
            flaeche(g, 'HLampe', TA0 + .5, TA0 + .68, z - 1.2, z + 1.2, TH - .03, False, 9)
            flaeche(g, 'HLampe', TA1 - .68, TA1 - .5, z - 1.2, z + 1.2, TH - .03, False, 9)
        for a, b in zip(r[::2], r[1::2]):
            g.box(Wand([(TA1, a), (TA1, b)]), 0, b - a, TY, TY + .15, 0, .02, 'NLeit', **N0)
        g.box(w, 0, w.L, TY, TY + .15, 0, .02, 'NLeit', **N0)


def warteraum(g, a, m):
    """hölzernes Wartehäuschen auf dem Bahnsteig, hell gestrichen mit dunklem Sockel und Kragdach"""
    if lmlib.FLACH:
        return
    x, z, y = 2.9, 1.75, STEIG
    for w, br in ((Wand([(a - x, m + z), (a + x, m + z)]), 2 * x), (Wand([(a + x, m - z), (a - x, m - z)]), 2 * x), (Wand([(a - x, m - z), (a - x, m + z)]), 2 * z), (Wand([(a + x, m + z), (a + x, m - z)]), 2 * z)):
        n = 3 if br > 4 else 2
        o = [Op(br * (i + .5) / n, .95, y + 1.05, y + 2.25, 'seg') for i in range(n)]
        g.panel(w, 0, br, y + .75, y + 3.1, o, mat='NHolz', **N0)
        for q in o:
            g.fenster(w, q, .10, glas='NFenster', mat='NHolz', cols=2, rows=3, holz='NHolz', bar=.03, rahmen=.06, **{'age': 0})
        g.rect(w, 0, br, y, y + .75, .03, 'NHolzDunkel', **N0)
        g.box(w, 0, br, y + .72, y + .80, 0, .08, 'NHolzDunkel', **N0)
        g.box(w, 0, br, y + 2.72, y + 2.80, 0, .06, 'NHolz', **N0)
        if not lmlib.GROB:
            for i in range(int(br / .14)):
                g.box(w, i * .14 + .06, i * .14 + .075, y + 2.82, y + 3.08, 0, .015, 'NHolz', faces='flr', **N0)
            for i in range(n + 1):
                s = min(max(br * i / n, .08), br - .08)
                g.box(w, s - .08, s + .08, y + .8, y + 3.1, 0, .05, 'NHolz', **N0)
                g.box(w, s - .07, s + .07, y + 2.95, y + 3.2, .05, .55, 'NHolz', **N0)
    klotz(g, 'NHolzDunkel', a - x - .75, a + x + .75, y + 3.2, y + 3.32, m - z - .75, m + z + .75)
    klotz(g, 'NHolzDunkel', a - x - .3, a + x + .3, y + 3.32, y + 3.45, m - z - .3, m + z + .3)
    g.kol([(a - x, m + z), (a + x, m + z), (a + x, m - z), (a - x, m - z)], y, y + 3.3)


def sockel(g):
    """Stützmauer der Hochlage zur Hansastraße, Widerlager im Südwesten, Boden dazwischen"""
    w = Wand([(80.0, -55.6), (-63.6, -55.6)])
    g.rect(w, 0, w.L, -1.8, 5.55, 0, 'Stone', dy=2.4, **K)
    for i in range(15):
        s = 1.6 + i * 10.05
        if s < w.L - 1:
            g.box(w, s - 1.05, s + 1.05, -1.8, 5.0, 0, .55, 'Stone', faces='flrt', **K)
    g.sweep('Stone', [(0, 0), (w.L, 0)], [(0, 5.1), (.20, 5.2), (.62, 5.4), (.62, 5.72), (0, 5.74)], w=w, **G_)
    g.poly('Stone', [(80.0, 5.74, -55.6), (-63.6, 5.74, -55.6), (-63.6, 5.74, -55.1), (80, 5.74, -55.1)], n=(0, 1, 0), **G_)
    g.rect(Wand([(-63.6, -55.1), (80, -55.1)]), 0, 143.6, 5.2, 5.74, 0, 'Stone', **G_)
    if not lmlib.GROB:
        gelaender(g, Wand([(80.0, -55.35), (-63.6, -55.35)]), .3, w.L - .3, 5.74, 0, mat='NStahl', stab='NStahl')
    g.kol([(-63.6, -55.0), (80, -55.0), (80, -55.6), (-63.6, -55.6)], -1.8, 6.7)
    u = Wand([(-63.6, -55.6), (-74.2, 24.0)])
    g.rect(u, 0, u.L, -1.8, 5.36, 0, 'Stone', dy=2.4, **K)
    g.sweep('Stone', [(0, 0), (u.L, 0)], [(0, 4.75), (.15, 4.85), (.3, 5.0), (.3, 5.36), (0, 5.38)], w=u, **G_)
    g.poly('NSchotter', [(-63.6, 5.40, -55.1), (A0 + .1, 5.40, -55.1), (A0 + .1, 5.40, 24.3), (-74.2, 5.40, 24.3)], n=(0, 1, 0), **N0)
    g.boden([(-63.6, -55.1), (A0, -55.1), (A0, 24.3), (-74.2, 24.3)], 5.40)
    g.col += [(-63.6, -1.8, -55.6), (-74.2, -1.8, 24.0), (-74.2, 5.4, 24.0), (-63.6, -1.8, -55.6), (-74.2, 5.4, 24.0), (-63.6, 5.4, -55.6)]


def bau():
    g = Geo()
    dach(g)
    tragwerk(g)
    giebel(g, A0 - .9, -1)
    giebel(g, A1 + .9, 1)
    aussenwand(g, QN, -1)
    aussenwand(g, QS, 1)
    steige(g)
    tunnel(g)
    sockel(g)
    warteraum(g, -22.0, 14.85)
    warteraum(g, 38.0, -2.7)
    return umbenennen(g)


def strahler():
    L = [((a, 11.5, q), 900.0) for a in AX[::2] for q in (14.8, -2.7, -19.5, -37.4)]
    L += [((3.15, 4.3, q), 90.0) for q in (20, 11, 2, -7, -16, -25, -34)]
    return L
