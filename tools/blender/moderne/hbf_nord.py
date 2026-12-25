"""Hauptbahnhof, Nordfront zur Wiener Straße: Sandsteinsockel, darüber die genietete Stahlwand mit den beiden Rundbogenportalen.

Zwei Hälften mit gemeinsamem Quelltext (hbf_nord_o, hbf_nord_w), geteilt am Pylon bei s = -1. Aufgemessen aus drei Fotos vom Vorplatz.
Belegt: Lage aller Pylone, Höhen der Gesimse, Bogenmaße, Sprossenteilung, Portalgruppen.
Angenommen: Nutzung einzelner Erdgeschossfelder westlich von s = -40, Tiefe der Laibungen, Rückseite.
"""
from hbflib import *

TEIL = -1.00
YB = 1.85                       # Pflaster vor der Nordfront
# Nutzung der Erdgeschossfelder von Osten nach Westen, beginnend am Pylon 129,40
FELDER = ['f1', 'portal', 'f1', 'laden', 'laden', 'f3', 'laden', 'f1', 'portal', 'f1', 'laden', 'laden', 'f3', 'f3', 'tor3', 'f3', 'f3', 'laden', 'f3', 'tor3', 'f3', 'f3', 'tor3', 'f3', 'f3', 'tor3', 'f3']


def info_halb(ost):
    s = (OST + TEIL) / 2 if ost else (WEST + TEIL) / 2
    return info('hbf_nord_o.glb' if ost else 'hbf_nord_w.glb', s, VN + 2, 'Nordfront Hauptbahnhof, ' + ('Osthälfte' if ost else 'Westhälfte'))


def portal_unten(g, w, a, b):
    """Durchgang unter dem Portal: im Sandstein eine breite Öffnung, darin ein Eisenrahmen mit drei Stichbögen auf Gusssäulen"""
    c = (a + b) / 2
    k = dict(age=.5, ash=1.0)
    gr = Op(c, 9.5, YB, 5.72)
    seit = [Op(c + q * 6.0, 1.05, 2.9, 4.9) for q in (-1, 1)]
    g.panel(w, a, b, YB - .6, 5.72, [gr] + seit, mat='Stone', **k)
    for o in seit:
        if lmlib.FLACH:
            g.scheibe_raum(w, o.a, o.b, o.y0, o.y1, .06, 2)
            continue
        g.sweep('Stone', o.contour(), [(.15, 0), (.15, .03), (0, .03), (0, -.40)], w=w, plane='v', age=.4, ash=0)
        laden(g, w, o.c, o.w, o.y0, o.y1, 0, .30, 'HRahmen', 2, 2, .70)
    ops = [Op(c + q * 2.95, 2.60, YB, 4.72, 'seg', rise=.58) for q in (-1, 0, 1)]
    g.panel(w, gr.a, gr.b, YB, 5.72, ops, d=-.12, mat='HStahl', **N0)
    g.rect(w, gr.a, gr.b, YB - .6, YB, -.02, 'Stone', **k)
    for q in (-1, 1):
        g.box(w, c + q * 4.55 - .22, c + q * 4.55 + .22, YB - .1, 5.72, -.2, .10, 'HStahl', faces='flr', **N0)
    if lmlib.FLACH:
        return
    for o in ops:
        g.sweep('HStahl', o.contour(), [(.16, -.12), (.16, -.05), (.05, -.05), (0, -.09), (0, -.62)], w=w, plane='v', **N0)
        if lmlib.GROB:
            continue
        # Rosette im Zwickel, Schlussstück
        g.box(w, o.c - .13, o.c + .13, 5.18, 5.66, -.12, .03, 'HStahl', c=.03, **N0)
        niete(g, w, o.a - .1, o.b + .1, 5.52, 5.60, -.12)
    r = .15
    for q in (-4.42, -1.475, 1.475, 4.42):
        g.lathe('HGuss', (c + q, .10), [(r * 1.9, YB - .3), (r * 1.9, YB + .35), (r * 1.35, YB + .45), (r, YB + .6), (r * .9, 4.0), (r * 1.2, 4.05), (r, 4.12), (r * 1.7, 4.5), (r * 1.9, 4.70)], 16, w=w, **N0)
        g.box(w, c + q - .30, c + q + .30, 4.68, 4.84, -.3, .40, 'HGuss', **N0)
    vordach(g, w, c + .35, 14.6)


def vordach(g, w, c, br):
    """dünnes Stahlvordach mit weit gerundeten Enden, unten Rippen und Leuchten"""
    t, r, y = 2.7, 2.6, 6.02
    P = [(c - br / 2, .1)] + [(c - br / 2 + r * 1.5 * (1 - math.cos(q)), t - r + r * math.sin(q)) for q in np.linspace(0, math.pi / 2, 9)]
    P += [(2 * c - s, d) for s, d in P[::-1]]
    g.sweep('HStahl', P, [(-.05, y), (.03, y + .02), (.05, y + .05), (.05, y + .20), (0, y + .26), (-.10, y + .28)], w=w, **N0)
    R = [w.xz(s, d) for s, d in P]
    for yy, n in ((y + .27, 1), (y + .10, -1)):
        g.poly('HStahl', [(x, yy, z) for x, z in R], n=(0, float(n), 0), **N0)
    if lmlib.GROB:
        return
    n = 11
    for i in range(1, n):
        s = c - br / 2 + br * i / n
        q = abs(s - c) - (br / 2 - r * 1.5)
        l = t if q <= 0 else t - r + r * math.sqrt(max(0, 1 - (q / (r * 1.5)) ** 2))
        g.box(w, s - .035, s + .035, y - .06 , y + .10, .1, l - .06, 'HStahl', faces='flrb', **N0)
        if i % 2 and l > 1.8:
            x, z = w.xz(s + br / n / 2, 1.4)
            g.poly('HLampe', [(x + .15 * math.cos(q), y + .09, z + .15 * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 11)[:-1]], n=(0, -1, 0), **N0)


def bahnhofsuhr(g, w, s, y, r=.46):
    """zweiseitige Uhr an einem Ausleger vor dem Portalpfeiler, quer zur Wand, Zeiger auf halb zwei"""
    if lmlib.GROB:
        return
    (x0, z0), (x, z) = w.xz(s, 0), w.xz(s, .95)
    g.tube('HStahl', [(x0, y + r + .16, z0), (x, y + r + .16, z)], .035, 7, **N0)
    g.tube('HStahl', [(x, y + r + .18, z), (x, y + r - .02, z)], .04, 7, **N0)
    for q in (-1, 1):
        ww = Wand([w.xz(s, .95 - q), w.xz(s, .95 + q)])          # Zifferblatt blickt an der Front entlang
        g.scheibe(ww, 1.0, y, [(r + .05, 0), (r + .05, .10), (r, .12), (r, .10)], 28, 'HStahl', **N0)
        g.scheibe(ww, 1.0, y, [(r, .10), (0, .10)], 28, 'HUhr', **N0)
        for i in range(12):
            t = math.radians(30 * i)
            stab(g, ww, (1 + r * .78 * math.sin(t), y + r * .78 * math.cos(t)), (1 + r * .94 * math.sin(t), y + r * .94 * math.cos(t)), .035 if i % 3 else .055, .106, 'HLoch', 0)
        for t, l, b in ((math.radians(45), .52, .055), (math.radians(180), .80, .040)):
            stab(g, ww, (1 - .1 * r * math.sin(t), y - .1 * r * math.cos(t)), (1 + l * r * math.sin(t), y + l * r * math.cos(t)), b, .112, 'HLoch', 0)


def bau_halb(ost):
    g = Geo()
    pyl = [p for p in PYLONE if (p >= TEIL if ost else p <= TEIL)]
    s0, s1 = (OST, TEIL) if ost else (TEIL, WEST)
    w = Wand([(s0, VN), (s1, VN)])
    lage = lambda s: s0 - s
    # der Pylon auf der Teilung gehört zur Osthälfte
    for p in pyl:
        if ost or p != TEIL:
            pylon(g, w, lage(p), p in GROSSE)
    for p, q in zip(pyl[:-1], pyl[1:]):
        if (p, q) in PORTALE:
            portalfeld(g, w, lage(p), lage(q), 2)
        else:
            hallenfeld(g, w, lage(p), lage(q), 2, p in GROSSE and q in GROSSE)
    # Endstück der Wand hinter dem letzten Pylon
    e = lage(pyl[0]) if ost else lage(pyl[-1])
    a, b = (0, e - .6) if ost else (e + .6, w.L)
    g.rect(w, a, b, FU, ATG if ost else AT, 0, 'HStahl', **N0)
    ende = Wand([(OST, VN + .9), (OST, VN)]) if ost else Wand([(WEST, VN), (WEST, VN + .9)])
    g.rect(ende, 0, .9, YB - .6, ATG if ost else AT, 0, 'HStahl', **N0)
    # Rückseite zur Halle, Rinne
    wi = Wand([(min(s0, s1), VN + .9), (max(s0, s1), VN + .9)])
    rueckseite(g, wi, lambda s: s - min(s0, s1), pyl)
    flaeche(g, 'HDeckel', min(s0, s1), max(s0, s1), VN + .6, VN + 1.5, RINNE, True, 12)
    # Erdgeschoss
    vor = []
    n0 = 0 if ost else PYLONE.index(TEIL)
    for i, (p, q) in enumerate(zip(pyl[:-1], pyl[1:])):
        typ = FELDER[n0 + i]
        if typ == 'portal':
            portal_unten(g, w, lage(p), lage(q))
        else:
            erdgeschoss(g, w, lage(p), lage(q), typ, YB)
    g.rect(w, a if ost else e, e if ost else b, YB - .6, 5.72, 0, 'Stone', age=.5, ash=1.0)
    for p in pyl:
        if ost or p != TEIL:
            pfeilervorlage(g, w, lage(p), YB, 1.75 if p in GROSSE else 1.95)
            vor.append((lage(p), 1.75 if p in GROSSE else 1.95, .5))
    sockelgesims(g, w, 0, w.L, vor)
    if ost:
        for p, q in PORTALE:
            bahnhofsuhr(g, w, lage(p) + 2.0, 5.15)
    # Kollision: Wandscheibe mit offenen Durchgängen
    if ost:
        L = [OST] + [v for p, q in PORTALE for v in ((p + q) / 2 + 4.25, (p + q) / 2 - 4.25)] + [TEIL]
        for o, u in zip(L[::2], L[1::2]):
            g.kol([(u, VN - .4), (o, VN - .4), (o, VN + .9), (u, VN + .9)], YB - 2, AT)
        for p, q in PORTALE:
            c = (p + q) / 2
            g.kol([(c - 4.3, VN - .4), (c + 4.3, VN - .4), (c + 4.3, VN + .9), (c - 4.3, VN + .9)], 5.0, 22.0)
            for k in (-1.475, 1.475):
                g.kol([(c + k - .2, VN - .4), (c + k + .2, VN - .4), (c + k + .2, VN + .9), (c + k - .2, VN + .9)], YB - 2, 5.0)
    else:
        g.kol([(WEST, VN - .4), (TEIL, VN - .4), (TEIL, VN + .9), (WEST, VN + .9)], YB - 2, AT)
    return fertig(g, info_halb(ost))


def strahler_halb(ost):
    """Vordachleuchten, Licht der Halle hinter den Fenstern streift die Laibungen"""
    s, v = info_halb(ost)['lage']
    L = []
    if ost:
        for p, q in PORTALE:
            c = (p + q) / 2
            L += [((c + x - s, 5.7, VN - 1.3 - v), 260.0) for x in (-4.2, 0, 4.2)]
    return L
