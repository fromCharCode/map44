"""Bauglieder der Altmarktbebauung der 1950er Jahre: Sandstein in Quadern, Putzfelder, weiße Holzfenster, Arkaden, Eisengitter.

Gemeinsam für Altmarkt 25 und die Häuser der Westseite und der Seestraße. Alle Wände: s von links nach rechts von außen gesehen, d nach außen.
"""
from aglib import *

ST = dict(age=.40, ash=0)


def felder(g, w, s0, s1, y0, y1, ops, d, mat, **k):
    """Wandstück mit rechteckigen Löchern (s0, s1, y0, y1)"""
    schnitt(g, w, s0, s1, y0, y1, ops, d, mat, **{**ST, **k})


def bogenrand(g, w, c, r, y, d0, d1, breit=.22, vor=.05, mat='ASandstein', **k):
    """Laibung eines Rundbogens über dem Kämpfer y und der flache Rahmen davor"""
    n = 8 if lmlib.FLACH else 12 if lmlib.GROB else 24
    A = np.linspace(math.pi, 0, n + 1)
    pth = [(c + r * math.cos(a), y + r * math.sin(a)) for a in A]
    k = {**ST, **k}
    if lmlib.GROB:
        g.sweep(mat, pth, [(0, d1), (0, d0)], w=w, plane='v', **k)
        return
    g.sweep(mat, pth, [(breit, d1), (breit, d1 + vor - .015), (breit - .015, d1 + vor), (.05, d1 + vor), (0, d1 + vor * .4), (0, d0)], w=w, plane='v', caps=True, **k)


def keilring(g, w, c, r, y, d, breit=.50, n=13, mat='ASandstein'):
    """Keilsteine um den Bogen, bündig mit der Wand: jeder Stein mit eigener Tönung, dazwischen die Fuge"""
    if lmlib.GROB:
        return
    vor, g.grp = g.grp, 'nah'
    z = random.Random(int(c * 100))
    for i in range(n):
        a0, a1 = math.pi * (1 - i / n) - .004, math.pi * (1 - (i + 1) / n) + .004
        P = [(c + q * math.cos(a), y + q * math.sin(a)) for q, a in ((r, a0), (r + breit, a0), (r + breit, (a0 + a1) / 2), (r + breit, a1), (r, a1), (r, (a0 + a1) / 2))]
        V, N = w.map(np.array([p[0] for p in P]), np.array([p[1] for p in P]), np.full(6, d + .008), np.repeat([[0, 0, 1.0]], 6, 0))
        o = np.array([z.uniform(0, 9), z.uniform(0, 9)])
        g.add('AKeil', V, N, np.array(P) + o, [(0, 1, 2), (0, 2, 5), (5, 2, 3), (5, 3, 4)], age=z.uniform(.15, .7), ash=z.uniform(0, 1))
    g.grp = vor


def bogenwand(g, w, s0, s1, y0, y1, B, d, mat='ASandstein', **k):
    """Wandfläche mit Rundbögen; B: Liste (Mitte, Radius, Kämpferhöhe)"""
    ops = [lmlib.Op(c, 2 * r, y0, y, 'arch', n=24) for c, r, y in B]
    g.panel(w, s0, s1, y0, y1, ops, d=d, mat=mat, **{**ST, **k})


def pfeilerseiten(g, w, c, r, y0, y, d0, d1, mat='ASandstein', kaempfer=.25, vor=.07):
    """senkrechte Laibungen unter dem Bogen mit umlaufendem Kämpferstein"""
    leibung(g, w, c - r, c + r, y0, y, d0, d1, mat, 'lr', **ST)
    if lmlib.FLACH:
        return
    for a, q in ((c - r, 1), (c + r, -1)):
        s0, s1 = sorted((a - q * .30, a + q * vor))
        kasten(g, w, s0, s1, y - kaempfer, y, d0 + .02, d1 + vor, mat, 'flrtb', **ST)
        if not lmlib.GROB:
            s0, s1 = sorted((a - q * .28, a + q * (vor * .45)))
            kasten(g, w, s0, s1, y - kaempfer - .07, y - kaempfer, d0 + .02, d1 + vor * .45, mat, 'flrb', **ST)


def fluegel(g, w, s0, s1, y0, y1, d, spalten=2, riegel=(.45,), raum=3, holz='AHolz', rahmen=.075, sprosse=.045):
    """weißes Holzfenster: eine Glasfläche mit Raum dahinter, davor Rahmen, Kämpfer und Sprossen"""
    g.scheibe_raum(w, s0, s1, y0, y1, d, raum)
    if lmlib.FLACH:
        return
    if lmlib.GROB:
        for q in riegel:
            y = y0 + (y1 - y0) * q
            g.rect(w, s0, s1, y - .05, y + .05, d + .03, holz, **N0)
        return
    t = d + .055
    for a, b in ((s0, s0 + rahmen), (s1 - rahmen, s1)):
        kasten(g, w, a, b, y0, y1, d, t, holz, 'flr')
    for a, b in ((y0, y0 + rahmen * 1.2), (y1 - rahmen, y1)):
        kasten(g, w, s0, s1, a, b, d, t, holz, 'ftb')
    for q in riegel:
        y = y0 + (y1 - y0) * q
        kasten(g, w, s0, s1, y - .05, y + .05, d, t + .025, holz, 'ftb')
    for i in range(1, spalten):
        x = s0 + (s1 - s0) * i / spalten
        kasten(g, w, x - sprosse / 2, x + sprosse / 2, y0, y1, d, t - .01, holz, 'flr')


def steinrahmen(g, w, s0, s1, y0, y1, loecher, d=0.0, vor=.07, tief=.22, mat='ASims', wand='APutz', kante=True):
    """glatter Steinrahmen mit mehreren Lichtern, steht um vor vor der Fläche d; liefert die Tiefe der Fenster"""
    if lmlib.FLACH:
        g.rect(w, s0, s1, y0, y1, d + .03, mat, **ST)
        return d + .06
    felder(g, w, s0, s1, y0, y1, loecher, d + vor, mat)
    if lmlib.GROB:
        return d + vor + .02
    wangen(g, w, s0, s1, y0, y1, d, d + vor, mat, 'lrtb', **ST)
    for a, b, u, v in loecher:
        leibung(g, w, a, b, u, v, d - tief, d + vor, mat, 'lrtb', **ST)
    if kante:                                                                        # schmale äußere Leiste
        e, f = .055, .035
        for a, b, u, v, k in ((s0 - .01, s0 + e, y0, y1, 'flr'), (s1 - e, s1 + .01, y0, y1, 'flr'), (s0 - .01, s1 + .01, y1 - e, y1 + .01, 'ftb')):
            kasten(g, w, a, b, u, v, d + vor, d + vor + f, mat, k, **ST)
    return d - tief


def gitter(g, w, s0, s1, y0, y1, d, zier=0, mat='AEisen'):
    """Eisengitter vor bodentiefen Fenstern: 0 Stäbe, 1 Kreise und Voluten"""
    if lmlib.GROB:
        if not lmlib.FLACH:
            g.rect(w, s0, s1, y1 - .05, y1, d, mat, **N0)
        return
    for y in (y0 + .06, y1):
        kasten(g, w, s0, s1, y - .018, y + .018, d - .018, d + .018, mat, 'ftb')
    vor, g.grp = g.grp, 'nah'
    n = max(3, int(round((s1 - s0) / .125)))
    x = lambda s, y: (w.xz(s, d)[0], y, w.xz(s, d)[1])
    for i in range(n + 1):
        s = s0 + (s1 - s0) * i / n
        if zier and abs(s - (s0 + s1) / 2) < (y1 - y0) * .30:
            continue
        g.tube(mat, [x(s, y0 + .06), x(s, y1)], .009, 4, **N0)
    m, h = (s0 + s1) / 2, y1 - y0 - .06
    if zier:
        ym = y0 + .06 + h / 2
        for r in (h * .46, h * .25):
            g.tube(mat, [x(m + r * math.cos(a), ym + r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 21)], .010, 4, **N0)
        for i in range(8):
            a = math.pi * i / 4 + .39
            g.tube(mat, [x(m + r * math.cos(a + q), ym + r * math.sin(a + q)) for r, q in ((h * .10, 0), (h * .25, .15), (h * .46, -.1))], .009, 4, **N0)
        g.tube(mat, [x(m, y0 + .06), x(m, y1)], .009, 4, **N0)
    else:
        for i in range(n):
            s = s0 + (s1 - s0) * (i + .5) / n
            r = (s1 - s0) / n * .42
            g.tube(mat, [x(s + r * math.cos(a), y1 - r * 1.2 + r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 9)], .007, 4, **N0)
    g.grp = vor


def kragsteine(g, w, s0, s1, y0, y1, d, aus=.42, step=.48, br=.28, mat='ASims'):
    if lmlib.GROB:
        if not lmlib.FLACH:
            kasten(g, w, s0, s1, y0 + (y1 - y0) * .5, y1, d, d + aus * .6, mat, 'fb', **ST)
        return
    n = max(1, int(round((s1 - s0) / step)))
    for i in range(n):
        s = s0 + (s1 - s0) * (i + .5) / n
        h = y1 - y0
        g.sweep(mat, [(s - br / 2, 0), (s + br / 2, 0)], [(d, y0), (d + aus * .4, y0 + .02), (d + aus * .8, y0 + h * .25), (d + aus, y0 + h * .55), (d + aus, y1), (d, y1)], w=w, caps=True, **ST)


def schlitzwand(g, w, s0, s1, y0, y1, n, d, dick=.30, br=.24, mat='ASandstein'):
    """Brüstung mit schmalen rundbogigen Schlitzen, vorn und hinten sichtbar"""
    h = y1 - y0
    u, o = y0 + h * .10, y1 - h * .14 - br / 2
    if lmlib.GROB or n == 0:
        g.rect(w, s0, s1, y0, y1, d, mat, **ST)
        v = Wand([w.xz(s1, d - dick), w.xz(s0, d - dick)])
        g.rect(v, 0, v.L, y0, y1, 0, mat, **ST)
        if lmlib.GROB and not lmlib.FLACH:
            for i in range(n):
                c = s0 + (s1 - s0) * (i + .5) / n
                g.rect(w, c - br / 2, c + br / 2, u, o + br / 2, d + .01, 'ADunkel', **N0)
        return
    C = [s0 + (s1 - s0) * (i + .5) / n for i in range(n)]
    ops = [lmlib.Op(c, br, u, o, 'arch', n=8) for c in C]
    g.panel(w, s0, s1, y0, y1, ops, d=d, mat=mat, **ST)
    v = Wand([w.xz(s1, d - dick), w.xz(s0, d - dick)])
    g.panel(v, 0, v.L, y0, y1, [lmlib.Op(s1 - c, br, u, o, 'arch', n=8) for c in C[::-1]], d=0, mat=mat, **ST)
    for q in ops:
        g.sweep(mat, q.contour(1e9), [(0, d), (0, d - dick)], w=w, plane='v', **ST)
        wangen(g, w, q.a, q.b, u - 1, u, d - dick, d, mat, 't', **ST)


def strahlerkasten(g, w, s, y, d):
    """kleine Fassadenstrahler auf den Gesimsen (auf den Fotos als weiße Kästchen)"""
    if not lmlib.GROB:
        kasten(g, w, s - .09, s + .09, y + .04, y + .22, d - .09, d + .09, 'GKappe', 'flrb')
        kasten(g, w, s - .07, s + .07, y + .21, y + .225, d - .07, d + .07, 'GStrahler', 't')


def relief(g, w, s, y, br, h, d, saat=0, mat='ARelief'):
    """gerahmtes Feld mit flachem Blattwerk, aus der Nähe plastisch"""
    r = random.Random(saat)
    g.rect(w, s - br / 2, s + br / 2, y - h / 2, y + h / 2, d - .05, mat, **ST)
    if lmlib.GROB:
        return
    leibung(g, w, s - br / 2, s + br / 2, y - h / 2, y + h / 2, d - .05, d, mat, 'lrtb', **ST)
    vor, g.grp = g.grp, 'nah'
    n = max(3, int(br / h * 2.2))
    for i in range(n):
        c = s - br / 2 + br * (i + .5) / n
        q = h * r.uniform(.24, .36)
        e = h * r.uniform(-.14, .14)
        g.scheibe(w, c, y + e, [(q, d - .05), (q * .8, d - .012), (q * .45, d + .015), (0, d + .005)], 9, mat, sq=(1.0, r.uniform(.6, 1.0)), **ST)
        a = r.uniform(0, 6.28)
        P = [(c + q * 1.1 * math.cos(a + t), y + e + q * 1.1 * math.sin(a + t) * .8) for t in (0, .7, 1.4, 2.1)]
        g.tube(mat, [(w.xz(p, d - .03)[0], v, w.xz(p, d - .03)[1]) for p, v in P], [h * .05, h * .07, h * .06, h * .02], 5, **ST)
    g.grp = vor


def rosette(g, w, s, y, r, d, mat='ARelief'):
    """rundes Schmuckfeld mit Randstab"""
    g.scheibe(w, s, y, [(r, d), (r, d + .05), (r * .88, d + .07), (r * .80, d + .03), (0, d + .03)], 20, mat, **ST)
    if lmlib.GROB:
        return
    vor, g.grp = g.grp, 'nah'
    for i in range(6):
        a = math.pi * i / 3
        g.scheibe(w, s + r * .45 * math.cos(a), y + r * .45 * math.sin(a), [(r * .24, d + .03), (r * .16, d + .06), (0, d + .065)], 8, mat, **ST)
    g.scheibe(w, s, y, [(r * .18, d + .03), (r * .12, d + .075), (0, d + .08)], 8, mat, **ST)
    g.grp = vor


# Gesimsprofile (Ausladung, Höhe), von unten nach oben
GURT = lambda y: [(0, y), (.06, y), (.08, y + .10), (.20, y + .16), (.20, y + .30), (.26, y + .36), (.38, y + .52), (.42, y + .56), (.42, y + .62), (-.35, y + .68)]
KRANZ = lambda y: [(0, y), (.06, y), (.09, y + .16), (.32, y + .22), (.36, y + .34), (.62, y + .38), (.62, y + .64), (.70, y + .72), (.86, y + .94), (.93, y + 1.0), (.93, y + 1.14), (-.4, y + 1.22)]
FUSS = lambda y: [(0, y), (.04, y + .02), (.07, y + .08), (.07, y + .14), (0, y + .18)]
'''Profil der Kopfplatte einer Brüstung'''
PLATTE = lambda y: [(0, y), (.05, y + .03), (.09, y + .10), (.12, y + .13), (.12, y + .28), (.05, y + .32), (-.42, y + .32), (-.42, y + .13), (-.30, y)]
