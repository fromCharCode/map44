"""Kraftwerk Mitte, Nachbarn der Maschinenhallen: Reaktanz (gebänderter Klinker), Heizzentrale (brauner Ziegel mit Glasstreifen), Intendanz
(grüner Putz mit Sandsteinrahmen) und der Speicher mit dem Kino.

Maße: Umrisse aus LoD2, Höhen aus dem Laserscan, Fassaden aus vier Fotos vom 25. Juli 2026.
Belegt sind Westseite und Südostecke der Reaktanz, Nordseite und südliche Westseite der Heizzentrale, Nord- und Westseite der Intendanz im Hof
und der Kinoeingang des Speichers. Angenommen: die übrigen Seiten in derselben Teilung. Wände ohne Beleg bleiben geschlossen.
Netz und Nullpunkt wie in mitte.py.
"""
import kwlib
from kwlib import *
from mitte import Q, W, P3, fen, sims, traufe, rohr, ERDE

MITTE = (-520.0, -230.0)
INFO = dict(file='mitte_ost.glb', x=MITTE[0], y=0.0, z=MITTE[1], yaw=0, boden=-1.1, ao_weite=5.0, zelle=60.0, teilhoehe=400.0, notes='Kraftwerk Mitte, Reaktanz, Heizzentrale, Intendanz, Speicher')
D, B_, Y, G, F = 'KZiegelM', 'KRollB', 'KTurmB', 'KPutzGr', 'KSandF'
# Rollschichten aus dunklem Klinker, paarweise, in Foto 024 an der Nordwestecke gemessen
BAENDER = [(b, b + .26) for b in (-.61, -.12, .46, 1.60, 2.21, 3.35, 3.97, 5.10, 5.72, 6.86)]


def baender(g, w, s0, s1, oben, frei=()):
    """Bänder zwischen s0 und s1, unterbrochen von den Öffnungen"""
    for u, o in BAENDER:
        if o > oben:
            continue
        x = s0
        for f in sorted((f for f in frei if f.y0 < o - .02 and f.top > u + .02), key=lambda f: f.a):
            g.box(w, x, f.a, u, o, 0, .035, B_, faces='flrtb', **N0)
            x = f.b
        g.box(w, x, s1, u, o, 0, .035, B_, faces='flrtb', **N0)


def reaktanz(g):
    s0, s1, m = 105.67, 118.53, 112.1
    E, H = 7.35, 9.0                                                      # Traufe der Kopfbauten und des Mittelteils
    # Kopfbauten im Norden und Süden mit flachem Mittelrisalit
    for q0, q1, nord in ((-.47, 3.92, True), (27.13, 31.65, False)):
        aussen = q0 if nord else q1
        for w, reihen in ((W((s0, q0), (s0, q1)), ((.72, 1.6), (2.47, 3.35))), (W((s1, q1), (s1, q0)), ((2.47, 3.35), (5.98, 6.86)))):
            O = [fen(g, w, w.L / 2 - .4, 1.05, a, b, cols=1, rows=2, mat=D) for a, b in reihen]
            g.panel(w, 0, w.L, ERDE, E, O, 0, D, **N0)
            baender(g, w, 0, w.L, E, O)
        A = [(s1, aussen), (113.54, aussen), (113.54, aussen - .6), (110.64, aussen - .6), (110.64, aussen), (s0, aussen)] if nord else \
            [(s0, aussen), (110.64, aussen), (110.64, aussen + .46), (113.54, aussen + .46), (113.54, aussen), (s1, aussen)]
        for a, b in zip(A[:-1], A[1:]):
            w = W(a, b)
            O = [fen(g, w, w.L / 2, 1.05, u, o, cols=1, rows=2, mat=D) for u, o in ((2.47, 3.35), (5.98, 6.86))] if w.L > 4 else []
            if nord and 2 < w.L < 4:                                         # Mittelfeld der Nordfront: zwei hohe Schlitze (Broschüre des Geländes 2020, Seite 21)
                O = [fen(g, w, w.L / 2 + c, .62, 2.3, 7.0, cols=1, rows=9, dep=.25, mat=D) for c in (-.44, .44)]
            g.panel(w, 0, w.L, ERDE, E, O, 0, D, **N0)
            baender(g, w, 0, w.L, E, O)
        y0, y1 = (aussen - .3, q1) if nord else (q0, aussen + .3)
        for a, b in (((s0 - .25, 7.4), (m, 8.3)), ((m, 8.3), (s1 + .25, 7.4))):
            g.dach('KDachM', [P3(a[0], a[1], y1), P3(b[0], b[1], y1), P3(b[0], b[1], y0), P3(a[0], a[1], y0)], **N0)
        w = W((s1, aussen), (s0, aussen)) if nord else W((s0, aussen), (s1, aussen))
        g.between(w, np.array([0, w.L / 2, w.L]), np.full(3, E), np.array([E + .05, 8.25, E + .05]), 0, D, **N0)
        w = W((s1, q1), (s0, q1)) if nord else W((s0, q0), (s1, q0))                     # Stirn des höheren Mittelteils
        g.between(w, np.array([0, w.L / 2, w.L]), np.full(3, 7.2), np.array([H, 10.7, H]), 0, D, **N0)
    # Mittelteil: Reihe schmaler hoher Schlitze zwischen Pfeilern
    for w, west in ((W((106.1, 3.92), (106.1, 27.13)), True), (W((118.1, 27.13), (118.1, 3.92)), False)):
        O = [fen(g, w, 1.35 + 1.71 * i, .72, 2.75 if west and i < 3 else .4 if i > 2 else 2.5, 6.1, cols=1, rows=6, dep=.34, mat=D) for i in range(13)]
        g.panel(w, 0, w.L, ERDE, H - .1, O, 0, D, **N0)
        for i in range(14):
            c = .50 + 1.71 * i
            if .2 < c < w.L - .2:
                g.box(w, c - .30, c + .30, 2.75 if west and i < 4 else ERDE, 6.45, 0, .13, D, faces='flrt', **N0)
        sims(g, w, 0, w.L, 6.45, 6.72, .06, B_)
        traufe(g, w, 0, w.L, H, d=.4)
        if west:                                                          # Eingangsblock aus hellem Blech und grauem Stahl
            g.box(w, .05, 2.9, ERDE, 2.62, 0, .55, 'KBlechS', faces='flrt', **N0)
            g.box(w, 2.9, 5.1, ERDE, 2.45, 0, .60, 'KStahlP', faces='flrt', **N0)
            for a, b in ((1.1, 2.2), (3.5, 4.5)):
                g.box(w, a, b, -.95, 1.55, .5, .63, 'KGlasD', faces='flrt', **N0)
            g.box(w, 15.8, 19.0, 1.75, 1.95, 0, 1.6, 'KStahlP', **N0)
    for a, b in (((105.75, 9.0), (m, 10.7)), ((m, 10.7), (118.45, 9.0))):
        g.dach('KDachM', [P3(a[0], a[1], 27.2), P3(b[0], b[1], 27.2), P3(b[0], b[1], 3.85), P3(a[0], a[1], 3.85)], **N0)


def block(g, ring_, y0, y1, dach, mat):
    """Wände mit Attika, Ring in s und q von außen gesehen von links nach rechts"""
    for a, b in zip(ring_, ring_[1:] + ring_[:1]):
        w = W(a, b)
        g.rect(w, 0, w.L, y0, y1, 0, mat, **N0)
    attika(g, [Q(*p) for p in ring_], y1, dach, .3, 'KBlechG', 'KBlechG')


def heizzentrale(g):
    A, B, C_, D_, E_ = 102.1, 111.75, 118.62, 47.2, 75.6
    n = W((C_, D_), (A, D_))
    schlitz = fen(g, n, 10.05, 1.25, 4.85, 10.7, cols=1, rows=4, dep=.18, mat=Y)
    tuer = Op(3.3, 3.2, ERDE, 2.45)
    g.fenster(n, tuer, .7, mat='KStahlP', glas='KGlasD', cols=3, rows=1, holz='KStahlP', sill=False, **N0)
    k = C_ - B
    g.panel(n, 0, k, ERDE, 13.0, [tuer], 0, Y, **N0)
    g.rect(n, 0, k, 13.0, 16.1, 0, Y, **N0)
    g.panel(n, k, n.L, ERDE, 13.0, [schlitz], 0, Y, **N0)
    g.between(n, np.array([k, n.L]), np.full(2, 13.0), np.array([14.5, 13.75]), 0, Y, **N0)
    g.box(n, 1.55, 5.8, 2.55, 2.8, 0, 1.35, 'KStahlP', **N0)
    w = W((A, D_), (A, E_))
    g.rect(w, 0, w.L, ERDE, 13.7, 0, Y, **N0)
    traufe(g, w, 0, w.L, 13.75, d=.4)
    rohr(g, w, .5, 13.6)
    o = W((C_, 88.98), (C_, D_))
    g.rect(o, 0, 13.38, ERDE, 12.7, 0, Y, **N0)
    g.rect(o, 13.38, o.L, ERDE, 16.1, 0, Y, **N0)
    if not lmlib.FLACH:                                                  # Hinterlage an der Fuge zur Intendanz, sonst bleiben dort 2 cm offen
        h = W((118.56, 89.3), (118.59, 88.8))
        g.rect(h, 0, h.L, ERDE, 12.7, 0, Y, **N0)
    s_ = W((A, E_), (C_, E_))
    g.rect(s_, 0, 2.62, ERDE, 13.75, 0, Y, **N0)
    g.between(s_, np.array([2.62, 9.65]), np.full(2, 12.5), np.array([13.95, 14.5]), 0, Y, **N0)
    g.rect(s_, 9.65, s_.L, 12.5, 16.1, 0, Y, **N0)
    g.dach('KDachM', [P3(A - .35, 13.72, D_ - .25), P3(A - .35, 13.72, E_ + .2), P3(B, 14.5, E_ + .2), P3(B, 14.5, D_ - .25)], **N0)
    g.rect(W((B, D_), (B, E_)), 0, E_ - D_, 14.3, 16.1, 0, Y, **N0)
    P = [(B, D_), (B, E_), (C_, E_), (C_, D_)]
    attika(g, [Q(*p) for p in P], 16.1, 15.85, .3, 'KBlechG', 'KBlechG')
    g.poly('KDachF', [P3(p[0], 15.85, p[1]) for p in P], n=(0, 1, 0), **N0)
    # südlicher Teil mit vier Geschossen, Treppenhaus hinter einem durchgehenden Glasstreifen
    A = 104.75
    w = W((A, E_), (A, 89.08))                                           # greift in die Intendanz, sonst bleibt an der Hausfuge ein Schlitz
    O = [fen(g, w, 5.1 + 2.05 * i, .88, y0, y1, cols=1, rows=1, dep=.2, mat=Y) for i in range(4) for y0, y1 in ((3.55, 5.07), (7.2, 8.75), (10.35, 11.85))]
    glas = Op(1.35, 2.3, 2.78, 12.35)
    g.fenster(w, glas, .12, mat='KStahlP', glas='GlasHaus', cols=1, rows=11, bar=.07, rahmen=.1, holz='KStahlP', sill=False, **N0)
    O.append(glas)
    for a, b in ((4.75, 8.2), (9.0, 12.4)):
        k = Op((a + b) / 2, b - a, ERDE + .5, 1.75)
        g.fenster(w, k, .25, mat='KStahlF', glas='GlasHaus', cols=3, rows=1, bar=.06, rahmen=.1, holz='KStahlF', sill=False, **N0)
        O.append(k)
    g.panel(w, 0, w.L, ERDE, 12.6, O, 0, Y, **N0)
    sims(g, w, 4.7, w.L, 1.85, 2.2, .03, B_)
    sims(g, w, 2.6, w.L, 6.2, 6.75, .02, D)
    g.box(w, .1, 4.65, 1.6, 2.6, 0, .45, 'KTorD', faces='flrtb', **N0)
    g.box(w, 2.95, 4.65, ERDE, 1.6, 0, .45, 'KTorD', faces='flr', **N0)
    g.rect(w, .1, 2.95, ERDE, 1.6, .02, 'KGlasD', **N0)
    traufe(g, w, 0, w.L, 12.72, d=.45)
    g.poly('KDachF', [P3(A - .3, 12.7, E_), P3(A - .3, 12.7, 89.0), P3(C_, 12.7, 89.0), P3(C_, 12.7, E_)], n=(0, 1, 0), **N0)
    g.rect(W((A, 89.0), (C_, 89.0)), 0, C_ - A, 11.0, 12.7, 0, Y, **N0)
    for a, b, c, d, h in ((107.0, 111.5, 78.0, 86.5, 14.6), (112.6, 116.8, 78.6, 85.0, 14.2)):
        block(g, [(a, c), (a, d), (b, d), (b, c)], 12.6, h, h - .1, 'KLamelleG')
        g.poly('KBlechG', [P3(a, h - .1, c), P3(a, h - .1, d), P3(b, h - .1, d), P3(b, h - .1, c)], n=(0, 1, 0), **N0)


GESCHOSSE = ((-.15, 1.75), (4.1, 6.35), (8.1, 10.4), (11.75, 14.0))


def intendanz(g):
    """Wohnhaus der Gründerzeit, heute Verwaltung: glatter grüner Putz, breite Sandsteinrahmen, Holzfenster"""
    P = [(118.7, 109.1), (118.6, 89.0), (104.73, 89.0), (104.73, 95.6), (95.46, 95.57), (95.24, 109.33)]
    T = 15.35
    achsen = {0: (2.4, 5.2, 8.0, 10.8, 13.6, 16.4), 2: (1.35, 3.45), 3: (1.2, 3.6, 5.65, 7.6), 4: (2.2, 4.9, 7.6, 10.9), 5: (1.9, 4.6, 7.3, 10.0, 12.7, 15.4, 18.1, 21.0)}
    for i, (a, b) in enumerate(zip(P, P[1:] + P[:1])):
        w = W(a, b)
        O = []
        for c in achsen.get(i, ()):
            for k, (u, o) in enumerate(GESCHOSSE):
                if i == 3 and k == 0 and c == 1.2:                         # Eingang im Hof
                    t = Op(c, 1.45, -.65, o)
                    g.fenster(w, t, .25, mat=F, glas='KHolzR', cols=2, rows=1, holz='KHolzR', sill=False, **N0)
                    O.append(t)
                    u = -.65
                else:
                    O.append(fen(g, w, c, 1.12, u, o, cols=2, rows=2, dep=.2, mat=F, holz='KHolzR'))
                x = O[-1]
                if not lmlib.FLACH:
                    for s0, s1, y0, y1 in ((x.a - .27, x.a, u - .22, o + .27), (x.b, x.b + .27, u - .22, o + .27), (x.a, x.b, o, o + .27), (x.a, x.b, u - .22, u)):
                        g.box(w, s0, s1, y0, y1, 0, .045, F, faces='flrtb', **N0)
        if i == 2:                                                          # Blindfenster neben dem Fallrohr
            for u, o in GESCHOSSE[1:]:
                g.box(w, 5.2, 6.2, u - .1, o + .2, 0, .04, F, faces='flrtb', **N0)
                g.rect(w, 5.4, 6.0, u + .1, o, .045, G, **N0)
        g.panel(w, 0, w.L, ERDE, T, O, 0, G, **N0)
        sims(g, w, 0, w.L, ERDE, -.45, .05, F)
        g.box(w, -.3 if i not in (2, 3) else 0, w.L + (.3 if i not in (2, 1) else 0), T - .22, T, 0, .5, F, faces='flrtb', **N0)
        traufe(g, w, 0, w.L, T + .1, d=.62)
    # Walmdach mit Quergiebel über dem Hofflügel, First nach dem Scan auf 19 m
    e, y = .5, T
    f0, f1, f2 = (101.0, 102.6), (112.0, 102.6), (112.0, 96.0)
    q3 = lambda p, h: P3(p[0], h, p[1])
    N_, S_, M = (95.0, 95.1), (95.0, 109.8), 'KDachT'
    for F_ in ([q3(N_, y), q3(S_, y), q3(f0, 19.0)], [q3(S_, y), q3((119.2, 109.6), y), q3(f1, 19.0), q3(f0, 19.0)],
               [q3((119.2, 109.6), y), q3((119.1, 88.5), y), q3(f2, 18.6), q3(f1, 19.0)], [q3((119.1, 88.5), y), q3((104.2, 88.5), y), q3(f2, 18.6)],
               [q3((104.2, 88.5), y), q3((104.2, 95.1), y), q3((107.6, 98.6), 17.0), q3(f2, 18.6)], [q3((104.2, 95.1), y), q3(N_, y), q3(f0, 19.0), q3((107.6, 98.6), 17.0)],
               [q3(f0, 19.0), q3(f1, 19.0), q3(f2, 18.6), q3((107.6, 98.6), 17.0)]):
        g.dach(M, F_, **N0)


def speicher(g):
    """zweigeschossiger Ziegelbau mit zugesetzten Stichbogenfenstern, davor der flache Kinoanbau mit rundem Vordach"""
    R = 'KZiegelS'
    a, b, v, c, d, e = (-47.52, -4.71), (-40.40, 3.03), (-25.60, -12.05), (-18.31, -12.05), (-18.36, -17.86), (-23.22, -29.54)
    T = 8.3
    for p, q, n, art in ((a, b, 2, 0), (b, v, 5, 1), (v, c, 2, 1), (c, d, 1, 1), (d, e, 3, 0), (e, a, 9, 0)):
        w = W(p, q)
        O = []
        for i in range(n):
            s = w.L * (i + .5) / n
            O.append(fen(g, w, s, 1.25, 5.1, 7.2, 'seg', cols=2 if art == 0 else 1, rows=3, rise=.22, dep=.16, mat=R, holz='KStahlP' if art == 0 else 'KBlechS'))
            if art == 0:
                O.append(fen(g, w, s, 1.25, .9, 3.1, 'seg', cols=2, rows=3, rise=.22, dep=.16, mat=R, holz='KStahlP'))
        g.panel(w, 0, w.L, ERDE, T, O, 0, R, **N0)
        if art == 0:
            sims(g, w, 0, w.L, ERDE, -.1, .08, 'KSteinH')
        g.box(w, 0, w.L, T - .05, T + .12, -.05, .5, 'KStahlP', faces='flrtb', **N0)
    r0, r1 = (-43.96, -.84), (-26.6, -18.6)
    q3 = lambda p, h: P3(p[0], h, p[1])
    y, f = T + .12, 12.0
    for F_ in ([q3((-47.9, -5.1), y), q3((-23.2, -30.2), y), q3(r1, f), q3(r0, f)][::-1], [q3((-23.2, -30.2), y), q3((-17.8, -17.9), y), q3(r1, f)][::-1], [q3((-17.8, -17.9), y), q3((-17.8, -11.6), y), q3(r1, f)][::-1],
               [q3((-17.8, -11.6), y), q3((-25.4, -11.6), y), q3(r1, f)][::-1], [q3((-25.4, -11.6), y), q3((-40.0, 3.4), y), q3(r0, f), q3(r1, f)][::-1]):
        g.dach('KDachZi', F_, **N0)
    w = W(a, b)
    g.between(w, np.array([0, w.L / 2, w.L]), np.full(3, T), np.array([T + .1, f - .05, T + .1]), 0, R, **N0)
    # Anbau
    K = [(-40.40, 3.03), (-34.06, 9.30), (-30.42, 5.61), (-29.35, 6.68), (-25.27, 2.55), (-26.35, 1.49), (-23.09, -1.81), (-22.92, -9.75)]
    for i, (p, q) in enumerate(zip(K[:-1], K[1:])):
        w = W(p, q)
        n = 3 if i == 6 else int(w.L / 2.9)
        C = [w.L * .2 + 1.95 * k for k in range(3)] if i == 6 else [w.L * (k + .5) / n for k in range(n)]
        O = [fen(g, w, s, 1.1, .45, 2.85, cols=1, rows=1, dep=.2, mat=R, holz='KStahlP') for s in C]
        if i == 6:
            O += [fen(g, w, s, .95, -.85, -.4, cols=1, rows=1, dep=.2, mat='KSteinH', holz='KStahlP') for s in C[:2]]
        g.panel(w, 0, w.L, ERDE, 3.6, [o for o in O if o.y0 > 0], 0, R, **N0) if i != 6 else (
            g.panel(w, 0, w.L, .05, 3.6, [o for o in O if o.y0 > 0], 0, R, **N0), g.panel(w, 0, w.L, ERDE, .05, [o for o in O if o.y0 < 0], .06, 'KSteinH', **N0))
        g.box(w, 0, w.L, 3.55, 3.8, -.1, .42, 'KStahlP', faces='flrtb', **N0)
    g.poly('KDachM', [P3(p[0], 3.8, p[1]) for p in K + [(-20.6, -12.05), (-25.60, -12.05)]], n=(0, 1, 0), **N0)
    w = W(K[-1], (-20.6, -12.05))                                         # Eingang im Winkel, darüber das runde Vordach
    t = Op(w.L / 2, 1.9, .35, 2.7)
    g.fenster(w, t, .35, mat='KSteinH', glas='GlasHaus', cols=2, rows=2, bar=.12, rahmen=.14, holz='KTorD', sill=False, **N0)
    g.panel(w, 0, w.L, ERDE, 3.6, [t], 0, R, **N0)
    for s0, s1, y0, y1 in ((t.a - .28, t.a, .35, 3.0), (t.b, t.b + .28, .35, 3.0), (t.a, t.b, 2.7, 3.0)):
        g.box(w, s0, s1, y0, y1, 0, .07, 'KSteinH', faces='flrtb', **N0)
    m = (-22.95, -12.05)
    bogen = lambda r, h, n=10: [P3(m[0] + r * math.sin(math.pi / 2 * i / n), h, m[1] + r * math.cos(math.pi / 2 * i / n)) for i in range(n + 1)]
    r = 3.5
    for h, o in ((3.8, 1), (3.55, -1)):
        g.poly('KStahlP', [P3(m[0], h, m[1])] + bogen(r, h), n=(0, o, 0), **N0)
    X = [(m[0] + r * math.sin(math.pi / 2 * i / 10), m[1] + r * math.cos(math.pi / 2 * i / 10)) for i in range(11)]
    for p, q in zip(X[:-1], X[1:]):
        k = W(p, q)
        g.rect(k, 0, k.L, 3.55, 3.8, 0, 'KStahlP', **N0)
    for i in range(8):                                                     # Freitreppe, unten am weitesten
        h, r = .35 - .175 * i, 2.7 + .36 * i
        g.poly('KBetonG', [P3(m[0], h, m[1])] + bogen(r, h), n=(0, 1, 0), **N0)
        X = [(m[0] + r * math.sin(math.pi / 2 * k / 10), m[1] + r * math.cos(math.pi / 2 * k / 10)) for k in range(11)]
        for p, q in zip(X[:-1], X[1:]):
            k = W(p, q)
            g.rect(k, 0, k.L, h - .175, h, 0, 'KBetonG', **N0)


def koerper(g):
    for R_, y1 in (([(105.67, -.5), (105.67, 31.65), (118.5, 31.65), (118.5, -.5)], 8.0), ([(102.1, 47.2), (102.1, 75.6), (118.6, 75.6), (118.6, 47.2)], 14.0),
                   ([(104.72, 75.6), (104.72, 89.0), (118.6, 89.0), (118.6, 75.6)], 12.7), ([(104.73, 89.0), (104.73, 95.6), (95.46, 95.57), (95.24, 109.33), (118.7, 109.1), (118.6, 89.0)], 16.0),
                   ([(-47.52, -4.71), (-40.40, 3.03), (-25.60, -12.05), (-18.31, -12.05), (-18.36, -17.86), (-23.22, -29.54)], 9.0),
                   ([(-40.40, 3.03), (-34.06, 9.30), (-30.42, 5.61), (-29.35, 6.68), (-25.27, 2.55), (-26.35, 1.49), (-23.09, -1.81), (-22.92, -9.75), (-25.6, -12.05)], 3.8)):
        g.kol([punkt(Q(*p)) for p in R_], ERDE, y1)


def bau():
    kwlib.ORT[:] = MITTE
    g = Geo()
    reaktanz(g)
    g.raum = 1                                                             # Heizzentrale: ein großer Raum
    heizzentrale(g)
    g.raum = 0
    intendanz(g)
    speicher(g)
    koerper(g)
    return g
