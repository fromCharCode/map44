"""Kraftwerk Mitte am Wettiner Platz: die beiden Maschinenhallen mit Staffelgiebeln und Ecktürmen, der weiße Bunkerturm, die Verbindungsbrücke,
der Betonrahmen in der Gasse, die Theatereingänge und die Bauten an der Nordseite.

Maße: Umrisse aus LoD2, Dächer und Höhen aus dem Laserscan, Fassaden aus sechs entzerrten Fotos vom 25. Juli 2026 (beide Westgiebel, Nordwand
der Südhalle, Südwand der Nordhalle, Bunkerturm von Westen und Osten, Nordfront) und dem Ostgiebel der Südhalle.
Angenommen, weil auf keinem Foto frei zu sehen: Ostgiebel der Nordhalle unterhalb der Bogenfenster (wie Westgiebel), die westliche Hälfte ihrer
Südwand (Achsmaß der Osthälfte fortgesetzt), die Nordfront des zweiten Giebelhauses (2026 eingerüstet, wie das erste) und die Bauten östlich davon.
Schriften, Fahnen und Schilder fehlen mit Absicht.

Die Hallen stehen parallel. Alle Maße laufen deshalb in einem gemeinsamen Netz: s von Westen nach Osten an der Nordwand der Südhalle,
q quer dazu nach Süden, Nullpunkt an ihrer Nordwestecke.
"""
import hof
import kwlib
from kwlib import *

MITTE = (-555.0, -285.0)
INFO = dict(file='mitte.glb', x=MITTE[0], y=0.0, z=MITTE[1], yaw=0, boden=-1.2, ao_weite=6.0, zelle=40.0, teilhoehe=400.0, notes='Kraftwerk Mitte, Maschinenhallen und Bunkerturm')
kwlib.ORT[:] = MITTE

_L = math.hypot(85.48, 29.81)
U = (85.48 / _L, -29.81 / _L)
NULL = (-590.32, -248.56)
ERDE = -1.6
Z, R, S, H = 'KZiegelO', 'KZiegelR', 'KStein', 'KSteinH'
RAHMEN = [(.40, 0), (.40, .05), (.24, .05), (.24, -.03), (.10, -.03), (.10, -.12)]     # gestufte Leibung aus rotem Formziegel


def Q(s, q):
    return (NULL[0] + U[0] * s - U[1] * q, NULL[1] + U[1] * s + U[0] * q)


def W(*P):
    return wand(*(Q(*p) for p in P))


def P3(s, y, q):
    x, z = punkt(Q(s, q))
    return (x, y, z)


def fen(g, w, c, b, y0, top, art='rect', dep=.28, cols=2, rows=3, rahmen=None, mat=None, holz='KStahlF', d=0.0, rise=None):
    """Fenster mit Leibung und Sprossen, liefert die Öffnung für die Wandfläche"""
    o = Op(c, b, y0, top - (b / 2 if art == 'arch' else rise or 0), art, rise)
    g.fenster(w, o, dep, d=d, frame=rahmen, mat=mat or (R if rahmen else Z), glas='GlasHaus', cols=cols, rows=rows, bar=.035, rahmen=.07, holz=holz, **N0)
    return o


def sims(g, w, s0, s1, y0, y1, d, mat=S):
    g.box(w, s0, s1, y0, y1, 0, d, mat, faces='flrtb', **N0)


def zahnfries(g, w, s0, s1, y, h=.32, d=.09, teil=.52, mat=R):
    """Bogenfries der Traufe, vereinfacht zu Zähnen"""
    if lmlib.GROB:
        return
    n = max(1, int((s1 - s0) / teil))
    for i in range(n):
        a = s0 + (s1 - s0) * (i + .25) / n
        g.box(w, a, a + (s1 - s0) / n * .5, y, y + h, 0, d, mat, faces='flrb', **N0)
    g.box(w, s0, s1, y + h, y + h + .16, 0, d + .03, mat, faces='fb', **N0)


def schraege(g, w, a, b, h, d, mat=S):
    """steigendes Gesims in der Wandebene von a nach b, h = halbe Dicke"""
    g.sweep(mat, [a, b], [(-h, 0), (-h, d), (h, d), (h, 0)], w=w, plane='v', smooth=False, **N0)


# ---------------------------------------------------------------- Staffelgiebel
STAFFEL = (1.35, 3.60, 5.85, 8.10)                                       # Lage der Pfeiler neben der Achse
KOPF = (16.25, 15.30, 14.40, 13.30)                                      # ihre Oberkanten, im Laserscan bestätigt
MAUER = (15.45, 14.65, 13.55, 12.45, 11.25)                              # Mauerkrone zwischen den Pfeilern


def giebel(g, w, m, s0, s1, oeff, trenn, oben=S, scheitel=13.1, kappe=S):
    """Staffelgiebel mit Achse m zwischen s0 und s1. trenn = Höhe des Sandsteinbands, an dem die Wandfläche geteilt ist"""
    unten = [o for o in oeff if o.top <= trenn + .01]
    hoch = [o for o in oeff if o.y0 >= trenn - .01]
    g.panel(w, s0, s1, ERDE, trenn, unten, 0, Z, **N0)
    x = [m - 99] + [m - a for a in STAFFEL[::-1]] + [m + a for a in STAFFEL] + [m + 99]
    y = list(MAUER[:0:-1]) + list(MAUER)
    rueck = Wand([w.xz(s1, -.42), w.xz(s0, -.42)])
    for a, b, k in zip(x[:-1], x[1:], y):
        a, b = max(a, s0), min(b, s1)
        if b - a < .05:
            continue
        g.panel(w, a, b, trenn, k, [o for o in hoch if a <= o.c <= b], 0, Z, **N0)
        quader(g, w, a, b, k - .02, k + .20, -.48, .12, kappe)
        g.rect(rueck, s1 - b, s1 - a, 9.4, k, 0, Z, **N0)
    for a, k in zip(STAFFEL, KOPF):
        for c in (m - a, m + a):
            if not s0 + .3 < c < s1 - .3:
                continue
            g.box(w, c - .30, c + .30, k - 2.85, k - .32, 0, .17, Z, faces='flrb', **N0)
            g.box(w, c - .30, c + .30, 11.0, k - .32, -.62, 0, Z, faces='lr', **N0)
            g.rect(rueck, s1 - c - .30, s1 - c + .30, 11.0, k - .32, .20, Z, **N0)
            quader(g, w, c - .37, c + .37, k - .32, k - .14, -.69, .24, oben)
            V = [(c - .37, k - .14), (c, k + .05), (c + .37, k - .14)]                # Satteldeckel, First quer zum Giebel
            vorn, hinten = ([(w.xz(s, d)[0], h, w.xz(s, d)[1]) for s, h in V] for d in (.24, -.69))
            g.poly(oben, vorn, n=(w.n[0][0], 0, w.n[0][1]), **N0)
            for i in (0, 1):
                g.dach(oben, [vorn[i], vorn[i + 1], hinten[i + 1], hinten[i]], **N0)
            if not lmlib.GROB:
                for i in (-1, 1):                                                 # Konsolen unter dem Pfeiler
                    g.box(w, c + i * .16 - .10, c + i * .16 + .10, k - 3.13, k - 2.85, 0, .11, R, faces='flrb', **N0)
    f = lambda a, o, st: o - st * abs(a)
    for v in (-1, 1):
        aussen = min(8.4, (m - s0) if v < 0 else (s1 - m))
        schraege(g, w, *sorted([(m, 15.05), (m + v * aussen, f(aussen, 15.05, .505))]), .09, .10)
        knick = min(7.9, aussen)
        schraege(g, w, *sorted([(m, scheitel), (m + v * knick, f(knick, scheitel, .475))]), .15, .17)
        yk = f(knick, scheitel, .475)
        rand = s0 if v < 0 else s1
        if abs(rand - m) > knick + .1:
            sims(g, w, *sorted((m + v * knick, rand)), yk - .15, yk + .15, .17)
        if not lmlib.GROB:                                                            # Treppenfries unter der oberen Schräge
            n = int(aussen / .42)
            for i in range(n):
                a = m + v * (.21 + i * .42)
                k = f(.21 + i * .42, 15.05, .505) - .42
                g.box(w, a - .21, a + .21, k - (.30 if i % 2 else .14), k + .02, 0, .055, R, faces='flrb', **N0)


def giebel_nord(g, w, m, s0, s1, sockel=True):
    """Giebel der Nordhalle: fünf Bogenfenster über einem Steinband, darunter sechs Fenster mit gemeinsamem Rücksprung"""
    O = [fen(g, w, m + a, b, 6.6, t, 'arch', .42, 4, r, RAHMEN) for a, b, t, r in ((-4.65, 1.12, 9.35, 5), (-2.35, 1.12, 10.35, 7), (0.1, 1.5, 11.45, 9), (2.4, 1.12, 10.35, 7), (4.65, 1.12, 9.35, 5))]
    for i in range(6):
        c = m - 5.15 + 2.26 * i
        O.append(fen(g, w, c, 1.25, 2.45, 3.95, cols=2, rows=1, holz='KRahmenG'))
        sims(g, w, c - .75, c + .75, 2.32, 2.45, .10, H)
        zahnfries(g, w, c - .72, c + .72, 4.35, .18, .05, .3)
        if i in (1, 3, 4, 5):
            O.append(fen(g, w, c, 1.05, .55, 1.2, cols=2, rows=1, holz='KRahmenG'))
    giebel(g, w, m, s0, s1, O, 6.5, H, 13.35)
    sims(g, w, s0, s1, 6.15, 6.5, .14)
    sims(g, w, s0, s1, 1.72, 2.0, .10, H)


def giebel_sued(g, w, m, s0, s1):
    """Giebel der Südhalle: Bogenfenster über Rechteckfenstern, Tor mit zwei Pfeilern"""
    O = []
    for a, b, y0, t, r in ((0, 1.42, 8.5, 11.1, 5), (-2.42, 1.18, 8.45, 9.98, 3), (2.42, 1.18, 8.45, 9.98, 3), (-4.68, 1.16, 8.4, 9.0, 1), (4.68, 1.16, 8.4, 9.0, 1)):
        O.append(fen(g, w, m + a, b, y0, t, 'arch', .30, 4, r, RAHMEN))
        O.append(fen(g, w, m + a, b, 6.1, 7.9, cols=4, rows=4))
        sims(g, w, m + a - b / 2 - .28, m + a + b / 2 + .28, 7.98, 8.36, .06, R)
    for a, b in ((-6.9, 1.2), (6.9, 1.2), (8.95, .82)):
        if s0 + .6 < m + a < s1 - .5:
            O.append(fen(g, w, m + a, b, 6.1, 7.9, cols=4 if b > 1 else 3, rows=4))
            sims(g, w, m + a - b / 2 - .12, m + a + b / 2 + .12, 7.95, 8.2, .04, R)
    for a in (-5.6, -3.4, 3.4, 5.6):
        if m + a > s0 + 3.0:
            O.append(fen(g, w, m + a, 1.2, 1.35, 3.35, 'seg', .30, 4, 4, rise=.2))
            sims(g, w, m + a - .8, m + a + .8, 3.95, 4.1, .06, R)
    O.append(fen(g, w, m + 8.8, .85, 1.3, 3.1, cols=3, rows=4))
    if s0 < m - 6.6:
        O.append(fen(g, w, s0 + 1.4, 2.6, 3.05, 4.1, cols=5, rows=2))
        O.append(fen(g, w, s0 + 1.4, 2.6, .1, 2.5, cols=4, rows=1))
    t = Op(m - .1, 1.75, ERDE, 3.05, 'seg', .35)
    g.fenster(w, t, .35, mat=Z, glas='KTorG', cols=2, rows=1, holz='KTorG', sill=False, **N0)
    O.append(t)
    giebel(g, w, m, s0, s1, O, 5.95, S, 13.0)
    sims(g, w, s0, s1, 5.55, 5.95, .15)
    for c in (m - 1.55, m + 1.45):
        g.box(w, c - .32, c + .32, ERDE, 5.1, 0, .42, Z, faces='flr', **N0)
        g.box(w, c - .38, c + .38, 5.1, 5.35, 0, .50, S, faces='flrtb', **N0)
    sims(g, w, m - 1.2, m + 1.1, 4.85, 5.02, .22)
    zahnfries(g, w, m - 1.2, m + 1.1, 4.1, .2, .10, .36)
    sims(g, w, m + 1.9, s1, 1.0, 1.22, .13)
    if not lmlib.GROB:
        for i in range(4):                                                            # Stufen vor dem Tor
            g.box(w, m - 1.15, m + 1.0, -1.05 + .17 * i, -.88 + .17 * i, 0, 1.5 - .3 * i, 'KBetonG', faces='flrt', **N0)
    g.box(w, s1 - .32, s1, ERDE, 10.25, 0, .05, 'KBetonB', faces='flrt', **N0)


# ---------------------------------------------------------------- Ecktürme
def turm(g, s, q, b=3.45, seiten='wsno', stange=0.0, fenster=((2.35, 3.75), (6.65, 8.2)), sockel=1.95, tiefst=ERDE):
    """Eckturm um (s, q): Schaft, Sandsteingesims, Übergang ins Achteck, Zierfenster, Ziegelhelm"""
    h = b / 2
    E = dict(w=((s - h, q - h), (s - h, q + h)), s=((s - h, q + h), (s + h, q + h)), o=((s + h, q + h), (s + h, q - h)), n=((s + h, q - h), (s - h, q - h)))
    for k, (a, c) in E.items():
        w = W(a, c)
        O = []
        if k in seiten:
            O = [fen(g, w, h, .55, y0, y1, 'arch', .32, 2, 4, [(.22, 0), (.22, .04), (.10, .04), (.10, -.05)]) for y0, y1 in fenster]
        g.panel(w, 0, w.L, tiefst if k in seiten else 9.0, 9.6, O, 0, Z, **N0)
        if k in seiten:
            zahnfries(g, w, 0, w.L, 8.85, .3, .10)
            for u in (0, w.L - .75):
                sims(g, w, u, u + .75, 5.95, 6.28, .16)
    ring_ = [punkt(Q(s + a * h, q + c * h)) for a, c in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
    g.sweep(S, ring_, [(0, 9.45), (.17, 9.55), (.17, 9.82), (0, 9.95)], closed=True, smooth=False, **N0)
    if sockel and tiefst == ERDE:
        g.sweep(S, ring_, [(.26, ERDE), (.26, sockel - .35), (.36, sockel - .25), (.36, sockel - .05), (0, sockel + .1)], closed=True, smooth=False, **N0)
    r, c, y0, y1 = 1.30, 1.30 * math.tan(math.pi / 8), 9.9, 11.25
    A = [(-c, r), (c, r), (r, c), (r, -c), (c, -r), (-c, -r), (-r, -c), (-r, c)]       # Achteck, vom Süden aus gegen den Uhrzeiger
    X = lambda p, y: P3(s + p[0], y, q + p[1])
    K = [(-h, h), (h, h), (h, -h), (-h, -h)]
    for i in range(4):
        g.dach(Z, [X(K[i], y0), X(K[(i + 1) % 4], y0), X(A[2 * i + 1], y1), X(A[2 * i], y1)], **N0)
        g.dach(Z, [X(K[(i + 1) % 4], y0), X(A[(2 * i + 2) % 8], y1), X(A[2 * i + 1], y1)], **N0)
    for i in range(8):
        a, e = A[i], A[(i + 1) % 8]
        w = W((s + a[0], q + a[1]), (s + e[0], q + e[1]))
        o = []
        if i % 2 == 0 and not lmlib.FLACH:                                            # Blende unter einer Sandsteinkappe
            m = w.L / 2
            n = Op(m, .5, 11.65, 12.75, 'arch')
            g.box(w, m - .47, m - .25, 11.0, 13.2, 0, .22, Z, faces='flr', **N0)
            g.box(w, m + .25, m + .47, 11.0, 13.2, 0, .22, Z, faces='flr', **N0)
            g.panel(w, m - .25, m + .25, 12.6, 13.2, [Op(m, .5, 12.6, 12.75, 'arch')], .20, Z, **N0)
            g.box(w, m - .56, m + .56, 13.2, 13.48, 0, .32, S, faces='flrtb', **N0)
            g.box(w, m - .47, m + .47, 11.35, 11.6, 0, .26, S, faces='flrtb', **N0)
        g.panel(w, 0, w.L, y1, 14.3, o, 0, Z, **N0)
        if not lmlib.GROB:
            zahnfries(g, w, 0, w.L, 13.75, .26, .07, .4)
    P = [punkt(Q(s + a[0], q + a[1])) for a in A]
    g.sweep(S, P, [(0, 14.12), (.14, 14.2), (.30, 14.34), (.30, 14.47), (0, 14.56)], closed=True, smooth=False, **N0)
    f = 1.42 / 1.30                                                                   # der Helm sitzt innen auf dem Steinkranz
    for i in range(8):
        a, e = A[i], A[(i + 1) % 8]
        g.dach('KTurmziegel', [X((a[0] * f, a[1] * f), 14.44), X((e[0] * f, e[1] * f), 14.44), X((e[0] * .08, e[1] * .08), 17.25), X((a[0] * .08, a[1] * .08), 17.25)], **N0)
    x, _, z = P3(s, 0, q)
    g.lathe('KRohrS', (x, z), [(.20, 17.05), (.12, 17.3), (.09, 17.42), (.19, 17.56), (.16, 17.74), (0, 17.82)], 8, **N0)
    if stange:
        g.tube('KStahlF', [(x, 17.7, z), (x, 17.7 + stange, z)], [.06, .02], 5, **N0)


# ---------------------------------------------------------------- Dächer
def sattel(g, s0, s1, q0, q1, y0, y1, first, mat, qf=None, giebel_=('w', 'o'), wandmat=Z, ueber=.25, basis=None):
    """Satteldach, First in Richtung s. q0 Nordtraufe (Höhe y0), q1 Südtraufe (Höhe y1)"""
    qf = (q0 + q1) / 2 if qf is None else qf
    a, b = (first - y0) / (qf - q0), (first - y1) / (q1 - qf)
    g.dach(mat, [P3(s0, y0 - a * ueber, q0 - ueber), P3(s1, y0 - a * ueber, q0 - ueber), P3(s1, first, qf), P3(s0, first, qf)], **N0)
    g.dach(mat, [P3(s0, first, qf), P3(s1, first, qf), P3(s1, y1 - b * ueber, q1 + ueber), P3(s0, y1 - b * ueber, q1 + ueber)], **N0)
    for k in giebel_:
        w = W((s0, q0), (s0, q1)) if k == 'w' else W((s1, q1), (s1, q0))
        k0 = qf - q0 if k == 'w' else q1 - qf
        h = (y0, first, y1) if k == 'w' else (y1, first, y0)
        g.between(w, np.array([0, k0, w.L]), np.full(3, min(y0, y1) if basis is None else basis), np.array(h), 0, wandmat, **N0)


def laterne(g, s0, s1, q, b, y0, yt, first, dach='KDachM'):
    """Oberlicht auf dem First: verglaste Seiten, flaches Satteldach"""
    for w in (W((s1, q - b), (s0, q - b)), W((s0, q + b), (s1, q + b))):
        g.rect(w, 0, w.L, y0, yt - .95, 0, 'KDachM', **N0)
        g.rect(w, 0, w.L, yt - .95, yt, 0, 'KGlasD', **N0)
        if not lmlib.GROB:
            n = int(w.L / 1.3)
            for i in range(n + 1):
                k = min(max(w.L * i / n, .04), w.L - .04)
                g.box(w, k - .04, k + .04, yt - .95, yt, 0, .05, 'KStahlP', faces='flr', **N0)
    sattel(g, s0, s1, q - b, q + b, yt, yt, first, dach, wandmat='KDachM', ueber=.3, basis=y0)


def traufe(g, w, s0, s1, y, mat='KDachM', d=.34):
    """Dachrinne"""
    g.box(w, s0, s1, y - .12, y + .06, .12, d, mat, faces='flrtb', **N0)


# ---------------------------------------------------------------- Südhalle mit Theaterfoyer
def suedhalle(g):
    w = W((-1.78, 3.12), (-1.78, 21.43))
    giebel_sued(g, w, 7.62, 0, w.L)
    turm(g, -1.29, 1.37, 3.5, 'wn', fenster=((6.95, 8.35),), sockel=1.75)
    # Nordwand: Achsen zu 5,15 m, von Westen nach Osten gezählt. Die Wand läuft von außen gesehen von Osten nach Westen
    n = W((70.4, 0), (.46, 0))
    X = lambda s: 70.4 - s
    achsen = [63.15 - 5.15 * k for k in range(11)]
    O = []
    for s in achsen:
        O.append(fen(g, n, X(s), 3.5, 2.0, 8.45, 'arch', .55, 4, 5, [(.62, 0), (.62, .06), (.34, .06), (.34, -.04), (.14, -.04), (.14, -.16)]))
        sims(g, n, X(s) - 1.85, X(s) + 1.85, 1.80, 2.0, .16, H)
    for s in (67.75, 6.7):
        O.append(fen(g, n, X(s), 1.25, 1.75, 5.45, 'seg', .4, 3, 6, rise=.25))
        zahnfries(g, n, X(s) - .85, X(s) + .85, 8.1, .14, .05, .3)
    g.panel(n, 0, n.L, ERDE, 10.05, O, 0, Z, **N0)
    sims(g, n, 0, n.L, 1.12, 1.62, .20)
    grenzen = [(a + b) / 2 for a, b in zip(achsen[:-1], achsen[1:])] + [65.75, 9.1, 70.0]
    for s in grenzen:
        c = X(s)
        a, b = max(0, c - .45), min(n.L, c + .45)
        g.box(n, a, b, 1.62, 9.2, 0, .13, Z, faces='flr', **N0)
        g.box(n, a - .05 if a else 0, b + .05, 9.2, 9.5, 0, .22, R, faces='flrb', **N0)
        g.box(n, a - .12 if a else 0, b + .12, ERDE, 1.12, 0, .24, S, faces='flr', **N0)
    for a, b in zip(sorted(grenzen)[:-1], sorted(grenzen)[1:]):
        zahnfries(g, n, X(b) + .45, X(a) - .45, 9.15, .28, .09)
    sims(g, n, 0, n.L, 9.62, 9.9, .16, R)
    traufe(g, n, 0, n.L, 10.05)
    for s in (62.0 - 5.15, 62.0 - 5.15 * 4, 62.0 - 5.15 * 7, 1.4):
        rohr(g, n, X(s) + .9, 9.95)
    sattel(g, -1.36, 70.4, 0, 21.5, 10.1, 10.55, 15.45, 'KDachM', 10.7, giebel_=())
    laterne(g, 5.2, 61.0, 10.7, 3.05, 13.8, 16.05, 17.3)
    # östlicher Teil: glatter Ziegelbau mit neun Fensterschlitzen
    n = W((93.5, 0), (70.4, 0))
    O = []
    for i in range(9):
        O.append(fen(g, n, 1.25 + 2.4 * i, .95, 3.1, 9.7, 'rect', .22, 1, 7, mat='KZiegelM'))
        sims(g, n, .7 + 2.4 * i, 1.8 + 2.4 * i, 2.98, 3.1, .05, 'KZiegelM')
    g.panel(n, 0, n.L, ERDE, 11.55, O, 0, 'KZiegelM', **N0)
    o = W((93.5, 21.5), (93.5, 0))
    # Ostgiebel nach Foto 024: acht hohe Schlitze im Zweimeterraster, darüber Lüftungsgitter, eine Stahltür
    O = [fen(g, o, 3.75 + 2.0 * i, 1.0, 3.1, 9.2, 'rect', .22, 2, 8, mat='KZiegelM') for i in range(8)]
    tuer = Op(9.95, 1.2, ERDE, 1.45)
    g.fenster(o, tuer, .15, mat='KZiegelM', glas='KTorD', holz=None, sill=False, **N0)
    O.append(tuer)
    for i in (1, 2, 5, 6):
        g.box(o, 3.25 + 2.0 * i, 4.25 + 2.0 * i, 10.0, 10.6, 0, .03, 'KLamelleS', faces='flrtb', **N0)
    g.panel(o, 0, o.L, ERDE, 11.55, O, 0, 'KZiegelM', **N0)
    g.between(o, np.array([0, 10.8, o.L]), np.full(3, 11.55), np.array([11.6, 13.15, 11.6]), 0, 'KZiegelM', **N0)
    ww = W((70.4, 0), (70.4, 21.5))
    g.between(ww, np.array([0, 10.7, ww.L]), np.array([9.9, 15.0, 10.4]) * 0 + 9.9, np.array([11.6, 13.15, 11.6]), 0, 'KZiegelM', **N0)
    sattel(g, 70.4, 93.5, 0, 21.5, 11.6, 11.6, 13.2, 'KDachM', 10.7, giebel_=(), ueber=.1)
    ostgiebel_alt = W((70.4, 21.5), (70.4, 0))
    g.between(ostgiebel_alt, np.array([0, 10.8, 21.5]), np.array([10.5, 13.0, 10.0]), np.array([10.55, 15.4, 10.1]), .02, Z, **N0)
    for w_ in (n, o):
        g.box(w_, 0, w_.L if w_ is n else .01, 11.55, 11.72, -.2, .10, 'KDachM', faces='flrtb', **N0)
    for a, b in ((46.0, 49.65), (55.5, 59.15)):
        eingang(g, a, b)


def rohr(g, w, s, oben, unten=-1.1, mat='KRohrS'):
    if lmlib.GROB:
        return
    p, q_ = w.xz(s, .24), w.xz(s, .30)
    g.tube(mat, [(p[0], oben, p[1]), (p[0], unten, p[1])], .055, 6, **N0)


def eingang(g, a, b, t=3.1):
    """Theatereingang: verglaster Kasten, darüber gelochter Cortenstahl"""
    for w, tuer in ((W((b, -t), (a, -t)), True), (W((a, -t), (a, 0)), False), (W((b, 0), (b, -t)), False)):
        g.rect(w, 0, w.L, 4.12, 8.05, .04, 'KCortenL', **N0)
        g.rect(w, 0, w.L, -1.2, 4.12, -.05, 'KGlasD', **N0)
        g.box(w, 0, w.L, 3.95, 4.15, -.05, .10, 'KStahlF', **N0)
        g.box(w, 0, w.L, 1.45, 1.6, -.05, .03, 'KStahlF', faces='ftb', **N0)
        n = 2 if tuer else 1
        for i in range(n + 1):
            k = min(max(w.L * i / n, .08), w.L - .08)
            g.box(w, k - .08, k + .08, -1.2, 4.0, -.05, .04, 'KStahlF', faces='flr', **N0)
        if not lmlib.GROB:
            for i in range(1, 4 if tuer else 3):
                k = w.L * i / (4 if tuer else 3)
                g.box(w, k - .015, k + .015, 4.15, 8.05, .04, .055, 'KRostF', faces='flr', **N0)
    g.poly('KRostF', [P3(a, 8.05, -t), P3(b, 8.05, -t), P3(b, 8.05, 0), P3(a, 8.05, 0)], n=(0, 1, 0), **N0)


# ---------------------------------------------------------------- Nordhalle
def nordhalle(g):
    w = W((-1.9, -32.33), (-1.9, -14.6))
    giebel_nord(g, w, 9.5, 0, w.L)
    o = W((87.3, -14.97), (87.3, -30.6))
    giebel_nord(g, o, 7.88, 0, o.L)
    turm(g, -1.3, -12.85, 3.48, 'ws')
    turm(g, 86.8, -13.3, 3.4, 'so', 1.6)
    turm(g, 87.0, -31.3, 3.0, 'on', 1.6, fenster=((6.65, 8.2),))
    s_ = W((.45, -11.63), (85.1, -11.63))
    X = lambda s: s - .45
    O, breit, schmal = [], [], []
    for k in range(17):                                                                 # abwechselnd schmale und breite Achsen, von Osten gezählt
        s = 82.6 - 4.85 * k
        if 25.6 < s < 33.5 or s < 9.5:
            continue
        (schmal if k % 2 == 0 or k == 1 else breit).append(s)
    for s in breit:
        O.append(fen(g, s_, X(s), 2.6, 4.65, 7.9, 'arch', .42, 4, 5, RAHMEN))
        O.append(fen(g, s_, X(s), 2.3, 1.55, 3.6, cols=4, rows=3))
        sims(g, s_, X(s) - 1.4, X(s) + 1.4, 4.5, 4.65, .12, H)
    for s in schmal:
        O.append(fen(g, s_, X(s), 1.25, 6.05, 7.5, cols=3, rows=3))
        O.append(fen(g, s_, X(s), 1.5, 2.0, 5.55, 'arch', .42, 3, 6, RAHMEN))
        zahnfries(g, s_, X(s) - .85, X(s) + .85, 7.75, .14, .05, .3)
    for y0, y1 in ((5.5, 7.7), (2.6, 4.6)):                                             # erste Achse am Westturm nach dem Foto
        O.append(fen(g, s_, X(1.7), 1.4, y0, y1, cols=3, rows=4))
        sims(g, s_, X(.85), X(2.55), y1, y1 + .16, .03, 'KStahlF')
    for s in (1.95, 5.9):
        O.append(fen(g, s_, X(s), 1.0, -.55, .35, cols=2, rows=1))
    O.append(fen(g, s_, X(5.85), .8, 1.6, 2.6, cols=2, rows=2))
    g.panel(s_, 0, s_.L, ERDE, 9.95, O, 0, Z, **N0)
    for a, b in ((0, X(26.6)), (X(32.5), s_.L)):
        sims(g, s_, a, b, .95, 1.42, .20)
        sims(g, s_, a, b, 9.5, 9.8, .16, R)
        traufe(g, s_, a, b, 9.98)
    alle = sorted(breit + schmal)
    gr = [3.75] + [(a + b) / 2 for a, b in zip(alle[:-1], alle[1:]) if b - a < 6] + [80.8]
    gr = [s for s in sorted(set(round(x, 2) for x in gr)) if not 25.6 < s < 33.5]
    for s in gr:
        g.box(s_, X(s) - .42, X(s) + .42, 1.42, 9.05, 0, .13, Z, faces='flr', **N0)
        g.box(s_, X(s) - .5, X(s) + .5, 9.05, 9.35, 0, .22, R, faces='flrb', **N0)
        g.box(s_, X(s) - .55, X(s) + .55, ERDE, .95, 0, .24, S, faces='flr', **N0)
    for a, b in zip(gr[:-1], gr[1:]):
        if b - a < 6:
            zahnfries(g, s_, X(a) + .42, X(b) - .42, 9.0, .28, .09)
    for s in (4.45, 17.0, 36.6, 51.0, 65.7, 75.3):
        rohr(g, s_, X(s), 9.9)
    sattel(g, -1.48, 86.9, -32.5, -11.63, 10.95, 10.0, 15.4, 'KDachM', -22.9, giebel_=())
    laterne(g, 33.4, 58.6, -22.9, 2.5, 14.0, 16.05, 17.05)
    # Verglaster Vorbau unter dem Betonrahmen
    for k in (W((18.6, -11.63), (18.6, -10.1)), W((18.6, -10.1), (26.4, -10.1)), W((26.4, -10.1), (26.4, -11.63))):
        g.rect(k, 0, k.L, -1.2, 2.2, 0, 'KGlasD', **N0)
        n = max(1, int(k.L / 1.3))
        for i in range(n + 1):
            c = min(max(k.L * i / n, .05), k.L - .05)
            g.box(k, c - .05, c + .05, -1.2, 2.2, 0, .05, 'KStahlF', faces='flr', **N0)
        g.box(k, -.1, k.L + .1, 2.2, 2.45, -.2, .2, 'KStahlF', **N0)
    g.poly('KDachT', [P3(18.6, 2.45, -11.6), P3(26.4, 2.45, -11.6), P3(26.4, 2.45, -10.1), P3(18.6, 2.45, -10.1)], n=(0, 1, 0), **N0)


# ---------------------------------------------------------------- Bunkerturm
def bunker(g):
    """weiß geputzter Kohlebunker auf der Nordhalle, Dach bei 27,9 m"""
    s0, s1, q0, q1 = 26.6, 32.5, -33.0, -11.58
    y0, y1, M = 9.4, 28.35, 'KPutzW'
    w = W((s0, q0), (s0, q1))
    hoch = [Op((a + b) / 2, b - a, 24.35, 25.75) for a, b in ((3.2, 9.6), (12.5, 19.1))]
    for o in hoch:                                                                       # zwei tiefe Öffnungen mit Kopfstreben
        g.fenster(w, o, 1.1, mat=M, glas='KDunkel', holz=None, **N0)
        g.box(w, o.a - 1.1, o.b + 1.1, 23.15, 24.35, 0, .75, M, faces='flrtb', **N0)
        if not lmlib.GROB:
            for i in range(4):
                c = o.a - .1 + (o.b - o.a + .2) * i / 3
                g.box(w, c - .17, c + .17, 22.55, 23.15, 0, .55, M, faces='flrb', **N0)
                if i in (1, 2):
                    g.box(w, c - .12, c + .12, 24.35, 25.75, -.9, -.5, 'KStahlP', faces='flr', **N0)
    kl = [fen(g, w, c, .8, a, b, cols=1, rows=1, dep=.12, mat=M, holz='KBlechG') for c, a, b in ((11.0, 20.7, 22.4), (2.6, 21.6, 22.4), (13.2, 21.7, 22.5), (18.7, 15.2, 16.1))]
    g.panel(w, 0, w.L, 12.0, y1, hoch + kl, 0, M, **N0)
    for a, b in ((3.4, 9.2), (12.6, 18.6)):                                               # senkrechte Vorlagen unter den Öffnungen
        for i in range(5):
            c = a + (b - a) * i / 4
            if not any(o.a - .2 < c < o.b + .2 for o in kl):
                g.box(w, c - .16, c + .16, 16.0, 22.6, 0, .16, M, faces='flrtb', **N0)
    s_ = W((s0, q1), (s1, q1))
    O = [fen(g, s_, c, .42, y, y + .75, cols=1, rows=1, dep=.15, mat=M) for c in (1.6, 3.6) for y in (11.2, 14.2, 17.5, 20.6, 23.6, 25.7)]
    g.panel(s_, 0, s_.L, y0, y1, O, 0, M, **N0)
    o = W((s1, q1), (s1, q0))
    n = int(o.L / 1.52)
    B = []
    for i in range(n):                                                                    # Blendfelder: oben kurze mit Spitzbogen, darunter lange
        c = 1.6 + (o.L - 3.2) * (i + .5) / n
        for a, b, art in ((22.6, 24.35, 'kiel'), (13.5, 21.6, 'rect')):
            k = Op(c, 1.06, a, b, art, .32 if art == 'kiel' else None)
            g.fenster(o, k, .10, mat=M, glas=M, holz=None, **N0)
            B.append(k)
    g.panel(o, 0, o.L, 12.0, y1, B, 0, M, **N0)
    nn = W((s1, q0), (s0, q0))
    g.rect(nn, 0, nn.L, 12.0, y1, 0, M, **N0)
    E = [punkt(Q(*p)) for p in ((s0, q1), (s1, q1), (s1, q0), (s0, q0))]
    g.sweep(M, E, [(0, 26.55), (.16, 26.62), (.16, 26.82), (0, 26.9)], closed=True, smooth=False, **N0)
    g.sweep(M, E, [(0, y1 - .2), (.10, y1 - .15), (.10, y1), (-.35, y1), (-.35, 27.9)], closed=True, smooth=False, **N0)
    if not lmlib.GROB:
        for k in (w, o):                                                                  # Kragsteine unter der Mauerkrone
            m = int(k.L / 2.0)
            for i in range(m):
                c = k.L * (i + .5) / m
                g.sweep(M, [(c - .55, 27.05), (c - .15, 27.55), (c + .45, 27.55)], [(.10, 0), (.10, .22), (-.10, .22), (-.10, 0)], w=k, plane='v', smooth=False, caps=True, **N0)
    g.poly('KDach', [P3(s0, 27.9, q1), P3(s1, 27.9, q1), P3(s1, 27.9, q0), P3(s0, 27.9, q0)], n=(0, 1, 0), **N0)
    # Laufsteg an der Westseite mit Treppe nach Süden
    if lmlib.FLACH:
        return
    quader(g, w, 3.0, 17.9, 19.85, 20.0, 0, 1.25, 'KRost')
    reling(g, w, 3.0, 17.9, 20.0, 1.2, mat='KStahlF')
    if not lmlib.GROB:
        for i in range(6):
            c = 3.4 + 14.0 * i / 5
            a, b, e = w.xz(c, .02), w.xz(c, 1.2), w.xz(c, .02)
            stab(g, (b[0], 19.85, b[1]), (e[0], 17.2, e[1]), .06, 'KStahlF', 4)
            stab(g, (a[0], 19.8, a[1]), (b[0], 19.8, b[1]), .07, 'KStahlF', 4)
        for h in (0, .55, 1.05):
            a, b = w.xz(17.9, 1.2), w.xz(21.0, 1.2)
            stab(g, (a[0], 19.95 + h, a[1]), (b[0], 18.4 + h, b[1]), .025 if h else .07, 'KStahlF', 4)
        for c in (11.9, 19.9):
            fx, fz = w.xz(c, .12)
            g.tube('KRohrS', [(fx, 26.4, fz), (fx, 15.0, fz)], .06, 6, **N0)
    for a, b in ((29.55, -14.0), (28.0, -31.0), (31.2, -30.2)):
        fangstange(g, Q(a, b), 27.9, 32.0)


# ---------------------------------------------------------------- Brücke und Betonrahmen in der Gasse
def bruecke(g):
    a, b, q0, q1 = 5.7, 8.35, -11.63, 0.0
    for w, f in ((W((a, q0), (a, q1)), False), (W((b, q1), (b, q0)), True)):
        O = [fen(g, w, c, .72, 5.75, 6.78, cols=2, rows=2, dep=.12, mat='KPutzW') for c in (2.3, 4.02, 5.75, 7.5, 9.25)]
        g.panel(w, 0, w.L, 4.05, 7.15, O, 0, 'KPutzW', **N0)
        for u, v, k0, k1 in ((0, 1.35, 3.0, 4.05), (w.L - 1.35, w.L, 4.05, 3.0)):
            g.between(w, np.array([u, v]), np.array([k0, k1]), np.full(2, 4.05), 0, 'KPutzW', **N0)
        sims(g, w, 0, w.L, 6.98, 7.18, .10, 'KPutzW')
        traufe(g, w, 0, w.L, 7.28, d=.28)
        for o in O:
            sims(g, w, o.a - .06, o.b + .06, 5.68, 5.75, .07, 'KStahlF')
    for u, v, k0, k1 in ((q0, q0 + 1.35, 3.0, 4.05), (q0 + 1.35, -1.35, 4.05, 4.05), (-1.35, 0, 4.05, 3.0)):
        P = [P3(a, k0, u), P3(b, k0, u), P3(b, k1, v), P3(a, k1, v)]
        n = np.cross(np.subtract(P[1], P[0]), np.subtract(P[3], P[0]))
        n = n / np.linalg.norm(n)
        g.poly('KPutzF', P, n=tuple(-n if n[1] > 0 else n), **N0)
    m = (a + b) / 2
    for u, v in ((a - .2, m), (b + .2, m)):
        g.dach('KDachM', [P3(u, 7.25, q0), P3(u, 7.25, q1), P3(v, 8.0, q1), P3(v, 8.0, q0)], **N0)


def rahmen(g):
    """Betonrahmen der früheren Rohrbrücke: zwei Joche mit Vouten, darauf eine Rinne in Längsrichtung"""
    M = 'KBetonR'
    for s in (19.0, 26.0):
        for q in (-8.9, -2.75):
            for w in (W((s - .3, q - .3), (s - .3, q + .3)), W((s - .3, q + .3), (s + .3, q + .3)), W((s + .3, q + .3), (s + .3, q - .3)), W((s + .3, q - .3), (s - .3, q - .3))):
                g.rect(w, 0, w.L, -1.3, 5.1, 0, M, **N0)
        for w in (W((s - .3, -11.6), (s - .3, 0)), W((s + .3, 0), (s + .3, -11.6))):
            f = (lambda k: k) if w.p[0][1] < w.p[1][1] else (lambda k: w.L - k)
            K = sorted((f(k), y) for k, y in ((0, 4.45), (.9, 5.1), (1.5, 5.1), (2.4, 4.45), (3.0, 4.45), (4.0, 5.1), (7.55, 5.1), (8.55, 4.45), (9.15, 4.45), (10.1, 5.1), (10.7, 5.1), (11.6, 4.45)))
            g.between(w, np.array([k for k, _ in K]), np.array([y for _, y in K]), np.full(len(K), 5.95), 0, M, **N0)
        g.poly(M, [P3(s - .3, 5.95, -11.6), P3(s + .3, 5.95, -11.6), P3(s + .3, 5.95, 0), P3(s - .3, 5.95, 0)], n=(0, 1, 0), **N0)
        for u, v in ((-11.6, -9.2), (-8.6, -3.05), (-2.45, 0)):
            g.poly(M, [P3(s - .3, 5.08, u), P3(s - .3, 5.08, v), P3(s + .3, 5.08, v), P3(s + .3, 5.08, u)], n=(0, -1, 0), **N0)
    for w in (W((18.7, -10.1), (18.7, -7.9)), W((18.7, -7.9), (26.3, -7.9)), W((26.3, -7.9), (26.3, -10.1)), W((26.3, -10.1), (18.7, -10.1))):
        g.rect(w, 0, w.L, 5.95, 7.3, 0, M, **N0)
    for y, n in ((7.3, 1), (5.95, -1)):
        g.poly(M, [P3(18.7, y, -10.1), P3(26.3, y, -10.1), P3(26.3, y, -7.9), P3(18.7, y, -7.9)], n=(0, n, 0), **N0)


# ---------------------------------------------------------------- Bauten an der Nordseite
def giebelhaus(g, s0, s1, q0, q1, yt, yf, zweites=False):
    """hohes Giebelhaus quer zu den Hallen: Dreiecksgiebel mit weißem Gesims, drei Fensterreihen, Eckvorlagen"""
    w = W((s1, q0), (s0, q0))
    m, L = w.L / 2, w.L
    O = []
    for c in (m - 1.6, m + 2.0):
        for y0, y1 in ((8.4, 10.5), (4.7, 6.7), (.7, 2.7)):
            O.append(fen(g, w, c, 2.0, y0, y1, cols=4, rows=3, rahmen=[(.42, 0), (.42, .05), (.10, .05), (.10, -.04)], mat='KKlinkerD'))
    for i in range(4):
        O.append(fen(g, w, 3.1 + (L - 6.2) * i / 3, .62, 13.75, 14.35, cols=1, rows=1, dep=.2, holz='KBlechG'))
    if not zweites:                                                                      # Tür mit hohem Oberlicht, Oberkante wie die Fenster
        O = [o for o in O if not (o.y0 == .7 and o.c > m)]
        c = m + 2.0
        O.append(fen(g, w, c, 2.0, 1.22, 2.7, cols=5, rows=2, mat='KKlinkerD'))
        t = Op(c, 2.0, ERDE, 1.22)
        g.fenster(w, t, .28, mat='KKlinkerD', glas='KTorD', cols=2, rows=1, holz='KTorD', sill=False, **N0)
        O.append(t)
    g.panel(w, 0, L, ERDE, yt - .1, O, 0, Z, **N0)
    for a, b in ((0, 1.45), (L - 1.45, L)):
        g.box(w, a, b, -.05, yt - .1, 0, .16, Z, faces='flr', **N0)
    for a, b in ((0, m + 1.0), (m + 3.0, L)):
        sims(g, w, a, b, ERDE, -.05, .22, H)
    M = 'KSimsW'
    g.sweep(M, [(-.1, 0), (L + .1, 0)], [(0, yt - .5), (.25, yt - .42), (.30, yt - .15), (.72, yt - .05), (.80, yt + .18), (0, yt + .28)], w=w, smooth=False, caps=True, **N0)
    st = (yf - yt) / m
    g.between(w, np.array([0, m, L]), np.full(3, yt), np.array([yt, yf - .1, yt]), .05, Z, **N0)
    for v in (-1, 1):
        schraege(g, w, *sorted([(m, yf - .32), (m + v * (m + .75), yt - .32 - st * .75 + .32)]), .21, .72, M)
    if not lmlib.GROB:                                                                   # Zierschild im Giebelfeld, ohne Zeichen
        x, z = w.xz(m, .06)
        g.box(w, m - .42, m + .42, yt + .75, yt + 2.1, .05, .24, M, faces='flrtb', c=.12, **N0)
        g.box(w, m - .28, m + .28, yt + 2.1, yt + 2.5, .05, .20, M, faces='flrtb', c=.1, **N0)
    # Seitenwände über den Nachbardächern sind verputzt, die ersten beiden Meter noch Ziegel
    for k, von in ((W((s0, q0), (s0, q1)), 0), (W((s1, q1), (s1, q0)), 1)):
        a, b = (0, 2.2) if von == 0 else (k.L - 2.2, k.L)
        g.rect(k, a, b, ERDE, yt, 0, Z, **N0)
        g.rect(k, *((2.2, k.L) if von == 0 else (0, k.L - 2.2)), 9.0, yt, 0, Z if zweites else 'KPutzF', **N0)
        sims(g, k, 0, k.L, yt - .35, yt - .02, .35, M)
        if zweites and not lmlib.GROB:                                                 # Lamellen und vermauerte Öffnungen unter der Traufe
            for i in range(5):
                c = 3.6 + 2.9 * i
                g.box(k, c - .8, c + .8, yt - 2.5, yt - 1.6, 0, .04, 'KLamelleG' if i % 2 else R, faces='flrtb', **N0)
    mi = (s0 + s1) / 2
    for a in (s0, s1):
        g.dach('KDachM' if zweites else 'KDachZi', [P3(a + (-.55 if a == s0 else .55), yt - .1, q0 - .75), P3(mi, yf, q0 - .75), P3(mi, yf, q1), P3(a + (-.55 if a == s0 else .55), yt - .1, q1)], **N0)
    r = W((s0, q1), (s1, q1))
    g.between(r, np.array([0, r.L / 2, r.L]), np.full(3, 10.8), np.array([yt, yf - .1, yt]), 0, 'KPutzF', **N0)
    # Dachaufsatz mit Lamellen
    for k in (W((mi - 2.2, q0 + 5), (mi - 2.2, q0 + 13)), W((mi - 2.2, q0 + 13), (mi + 2.2, q0 + 13)), W((mi + 2.2, q0 + 13), (mi + 2.2, q0 + 5)), W((mi + 2.2, q0 + 5), (mi - 2.2, q0 + 5))):
        g.rect(k, 0, k.L, yf - 1.6, yf + .15, 0, 'KLamelleG', **N0)
    g.poly('KDachM', [P3(mi - 2.4, yf + .15, q0 + 4.8), P3(mi + 2.4, yf + .15, q0 + 4.8), P3(mi + 2.4, yf + .15, q0 + 13.2), P3(mi - 2.4, yf + .15, q0 + 13.2)], n=(0, 1, 0), **N0)


def nordbau(g):
    giebelhaus(g, 13.05, 27.3, -53.95, -33.0, 16.05, 19.75)
    giebelhaus(g, 49.05, 63.3, -54.0, -32.6, 16.3, 19.1, True)
    # Zwischenbau: Ziegelpfeiler, dazwischen verputzte Felder mit breiten Fenstern
    w = W((49.05, -51.8), (27.3, -51.8))
    P = [(max(0, 4.35 * i - .62), min(w.L, 4.35 * i + .62)) for i in range(6)]
    for (a, b), (c, _) in zip(P[:-1], P[1:]):
        O = [fen(g, w, (b + c) / 2, 2.95, y0, y1, cols=5, rows=2, d=-.18, mat='KPutzF') for y0, y1 in ((8.15, 10.1), (4.5, 6.45))]
        g.panel(w, b, c, ERDE, 10.9, O, -.18, 'KPutzF', **N0)
        if c < 9:
            lamellen(g, w, b + .35, c - .35, .4, 3.4, 'KLamelleS', .06, 'KBlechG', d=-.14)
    for a, b in P:
        g.box(w, a, b, ERDE, 10.9, -.18, 0, Z, faces='flr', **N0)
    sims(g, w, 0, w.L, 10.85, 11.35, .22, 'KSimsW')
    traufe(g, w, 0, w.L, 11.5, d=.42)
    sattel(g, 27.3, 49.05, -51.8, -32.4, 11.55, 11.0, 14.6, 'KDachM', -42.0, giebel_=())
    # Dreigeschosser mit abgeschrägter Ecke
    K = [(-.55, -32.33), (-.55, -42.83), (8.2, -51.8), (13.05, -52.02)]
    F = [(8.5, 10.25), (4.9, 6.65), (1.2, 3.0)]
    n = W(K[3], K[2])
    sch = W(K[2], K[1])
    we = W(K[1], K[0])
    for v, C in ((n, (2.15,)), (sch, (2.0, 6.1, 10.15)), (we, (2.4, 6.6))):
        O = [fen(g, v, c, 1.95 if v is n else 2.3, y0, y1, cols=5, rows=3) for c in C for y0, y1 in F]
        g.panel(v, 0, v.L, ERDE, 11.0, O, 0, Z, **N0)
        for a in [0.0] + [(p + q_) / 2 for p, q_ in zip(C[:-1], C[1:])] + [v.L]:
            a0, a1 = max(0, a - .55), min(v.L, a + .55)
            g.box(v, a0, a1, ERDE, 10.75, 0, .10, Z, faces='flr', **N0)
        for c in C:
            for y0, y1 in F:
                sims(g, v, c - 1.4, c + 1.4, y1, y1 + .24, .03, R)
        g.sweep('KSimsW', [(0, 0), (v.L, 0)], [(0, 10.75), (.12, 10.8), (.16, 11.1), (.42, 11.2), (.48, 11.42), (0, 11.5)], w=v, smooth=False, **N0)
        traufe(g, v, 0, v.L, 11.52, 'KStahlP', .62)
    D = [(-1.05, -32.33), (-1.05, -43.1), (7.95, -52.35), (13.05, -52.5)]
    f0, f1, y = (6.4, -40.2), (13.05, -42.5), 14.9
    q3 = lambda p, h: P3(p[0], h, p[1])
    for P in ([q3(D[0], 11.5), q3(D[1], 11.5), q3(f0, y), q3((6.4, -32.33), y - .2)], [q3(D[1], 11.5), q3(D[2], 11.5), q3(f0, y)], [q3(D[2], 11.5), q3(D[3], 11.5), q3(f1, y), q3(f0, y)],
              [q3(f0, y), q3(f1, y), q3((13.05, -32.4), 13.0), q3((6.4, -32.33), y - .2)]):
        g.dach('KDachZi', P, **N0)
    fluchttreppe(g)
    # östlich des zweiten Giebelhauses: angenommen schlicht
    w = W((77.4, -51.75), (63.3, -51.75))
    O = [fen(g, w, 2.0 + 3.4 * i, 1.7, y0, y1, 'seg', cols=4, rows=4, rise=.2) for i in range(4) for y0, y1 in ((1.2, 3.6), (6.4, 9.2))]
    g.panel(w, 0, w.L, ERDE, 11.4, O, 0, Z, **N0)
    zahnfries(g, w, 0, w.L, 10.7, .3, .09)
    traufe(g, w, 0, w.L, 11.75)
    sattel(g, 63.3, 77.4, -51.75, -32.5, 11.8, 11.0, 14.1, 'KDachM', -42.0, giebel_=('o',), basis=ERDE)
    w = W((85.6, -51.7), (77.4, -51.7))
    O = [fen(g, w, c, 1.7, 1.2, 4.2, 'seg', cols=4, rows=5, rise=.2) for c in (2.3, 5.9)]
    g.panel(w, 0, w.L, ERDE, 7.9, O, 0, Z, **N0)
    sattel(g, 77.4, 85.6, -51.7, -34.0, 7.95, 7.95, 9.3, 'KDachM', -42.4, giebel_=())
    A = [Q(85.6, -34.2), Q(88.1, -34.2), Q(88.1, -51.6), Q(85.6, -51.6)]
    o = wand(A[1], A[2])
    O = [fen(g, o, c, 1.5, 1.4, 4.4, 'seg', cols=4, rows=5, rise=.2) for c in (2.4, 6.6, 10.8, 15.0)]
    g.panel(o, 0, o.L, ERDE, 8.4, O, 0, Z, **N0)
    for k in (wand(A[2], A[3]), wand(A[0], A[1])):
        g.rect(k, 0, k.L, ERDE, 8.4, 0, Z, **N0)
    k = wand(A[3], A[0])
    g.rect(k, 0, k.L, 7.5, 8.4, 0, Z, **N0)
    g.poly('KDachF', [(punkt(p)[0], 8.4, punkt(p)[1]) for p in A], n=(0, 1, 0), **N0)
    for v in (o, wand(A[2], A[3])):
        sims(g, v, 0, v.L, 8.25, 8.5, .12, H)


def fluchttreppe(g, s=-1.85, q=-40.75, a=1.22, b=2.05):
    """Fluchttreppe an der Nordwestecke: zwei längliche Podeste mit geschwungener Blechbrüstung, dazwischen gewendelte Stufen"""
    def ort(w, f=1.0):                                                                   # Langrund, w im Bogenmaß
        c, e = math.cos(w), math.sin(w)
        return (s - f * a * math.copysign(abs(c) ** .7, c), q + f * b * math.copysign(abs(e) ** .7, e))
    n = 24
    R_ = [2 * math.pi * i / n for i in range(n)]
    for y in (3.75, 7.5):
        for v, d in ((y, 1), (y - .18, -1)):
            g.poly('KRost', [P3(ort(w)[0], v, ort(w)[1]) for w in R_], n=(0, d, 0), **N0)
        for w0, w1 in zip(R_, R_[1:] + R_[:1]):
            if math.cos((w0 + w1) / 2) < -.55:                                           # Seite zur Wand offen
                continue
            for f, k0, k1 in ((1.0, w0, w1), (.97, w1, w0)):
                v = wand(punkt_(ort(k0, f)), punkt_(ort(k1, f)))
                if v.n[0][0] * (Q(*ort(w0))[0] - Q(s, q)[0]) + v.n[0][1] * (Q(*ort(w0))[1] - Q(s, q)[1]) < 0 and f == 1.0:
                    v = wand(punkt_(ort(k1, f)), punkt_(ort(k0, f)))
                elif f < 1.0 and v.n[0][0] * (Q(*ort(w0))[0] - Q(s, q)[0]) + v.n[0][1] * (Q(*ort(w0))[1] - Q(s, q)[1]) > 0:
                    v = wand(punkt_(ort(k1, f)), punkt_(ort(k0, f)))
                g.rect(v, 0, v.L, y - .18, y + 1.12, 0, 'KBlechG', **N0)
    x, _, z = P3(s, 0, q)
    g.tube('KStahlP', [(x, -1.3, z), (x, 8.6, z)], .13, 8, **N0)
    if lmlib.GROB:
        return
    N = 44
    for i in range(N):
        y, w = -1.0 + 8.5 * i / N, math.radians(200 + 720 * i / N)
        e = math.radians(20)
        A = [P3(*v) for v in ((ort(w, .1)[0], y, ort(w, .1)[1]), (ort(w, .95)[0], y, ort(w, .95)[1]), (ort(w + e, .95)[0], y, ort(w + e, .95)[1]))]
        for d in (1, -1):
            g.poly('KRost', A, n=(0, d, 0), **N0)
    for w in (.6, 1.9, 3.6, 4.6, 5.7):
        c = P3(ort(w)[0], 0, ort(w)[1])
        g.tube('KStahlP', [(c[0], -1.3, c[2]), (c[0], 7.4, c[2])], .05, 5, **N0)


def punkt_(p):
    return Q(*p)


def koerper(g):
    """Kollision aus schlichten Körpern"""
    for R_, y0, y1 in (([(-1.8, 0), (-1.8, 21.5), (93.5, 21.5), (93.5, 0)], ERDE, 11.0), ([(-1.9, -32.3), (-1.9, -11.63), (88.5, -11.63), (88.5, -32.3)], ERDE, 11.0),
                       ([(-3.04, -.38), (-3.04, 3.12), (.46, 3.12), (.46, -.38)], ERDE, 14.6), ([(-3.04, -14.6), (-3.04, -11.1), (.43, -11.1), (.43, -14.6)], ERDE, 14.6),
                       ([(26.6, -33), (26.6, -11.6), (32.5, -11.6), (32.5, -33)], 9.0, 28.0), ([(-.55, -42.8), (-.55, -32.3), (13.05, -32.3), (13.05, -52), (8.2, -51.8)], ERDE, 11.5),
                       ([(13.05, -54), (13.05, -32.3), (27.3, -32.3), (27.3, -54)], ERDE, 16.0), ([(27.3, -51.8), (27.3, -32.3), (49.05, -32.3), (49.05, -51.8)], ERDE, 11.5),
                       ([(49.05, -54), (49.05, -32.3), (63.3, -32.3), (63.3, -54)], ERDE, 16.2), ([(63.3, -51.7), (63.3, -32.3), (77.4, -32.3), (77.4, -51.7)], ERDE, 11.8),
                       ([(77.4, -51.7), (77.4, -32.3), (88.1, -32.3), (88.1, -51.7)], ERDE, 8.2), ([(5.7, -11.6), (5.7, 0), (8.35, 0), (8.35, -11.6)], 4.05, 7.6),
                       ([(46, -3.1), (46, 0), (49.65, 0), (49.65, -3.1)], ERDE, 8.05), ([(55.5, -3.1), (55.5, 0), (59.15, 0), (59.15, -3.1)], ERDE, 8.05),
                       ([(18.6, -11.6), (18.6, -10.1), (26.4, -10.1), (26.4, -11.6)], ERDE, 2.4)):
        g.kol([punkt(Q(*p)) for p in R_], y0, y1)
    for s in (19.0, 26.0):
        for q in (-8.9, -2.75):
            g.kol([punkt(Q(s + a * .3, q + b * .3)) for a, b in ((-1, -1), (-1, 1), (1, 1), (1, -1))], ERDE, 5.1)


def bau():
    kwlib.ORT[:] = MITTE
    g = Geo()
    g.raum = 1                                                             # die Hallen sind große Räume ohne Gardinen
    suedhalle(g)
    nordhalle(g)
    g.raum = 0
    bunker(g)
    bruecke(g)
    rahmen(g)
    nordbau(g)
    koerper(g)
    return g
