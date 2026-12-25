"""Hauptbahnhof, Südfront zur Bayrischen Straße: Sandsteinsockel unter den beiden Gütergleisen, dahinter die Stahlwand der Südhalle.

Zwei Hälften mit gemeinsamem Quelltext (hbf_sued_o, hbf_sued_w). Belegt: Lage des Viadukts und der Gleise, Raster, Aufbau von Sockel,
Betonrand, Geländer und Stahlwand (zwei Fotos). Angenommen: Höhen der Stahlwand wie an der Nordfront, Nutzung hinter den Bögen, Signalbrücke.
"""
from hbflib import *

TEIL = 8.90
VV = 66.5                       # Außenfläche des Sockels
YB = 1.95
OBEN = 17.45                    # Oberkante der Stahlwand
OFFEN = [(59.14, 49.10), (119.36, 109.33)]       # Felder mit Durchgang ins Innere


def info_halb(ost):
    s = (OST + TEIL) / 2 if ost else (WEST + TEIL) / 2
    return info('hbf_sued_o.glb' if ost else 'hbf_sued_w.glb', s, 62.0, 'Südfront Hauptbahnhof mit Güterviadukt, ' + ('Osthälfte' if ost else 'Westhälfte'))


def pfeiler(g, w, s):
    """gedoppelter, genieteter Pfeiler der Südwand mit zwei schmalen Kassettenfeldern"""
    b, d = .95, .28
    g.box(w, s - b, s + b, FU - .3, 16.55, -.3, d, 'HStahl', faces='flr', **N0)
    if lmlib.FLACH:
        return
    leiste(g, w, s - b, s + b, 12.35, d, .8, um=.4)
    g.box(w, s - b - .05, s + b + .05, FU - .3, 7.9, -.2, d + .05, 'HStahl', faces='flrt', **N0)
    if lmlib.GROB:
        return
    for q in (-1, 1):
        for y0, y1 in ((8.2, 12.05), (12.7, 16.2)):
            m = s + q * .46
            g.box(w, m - .30, m + .30, y0, y1, d, d + .04, 'HStahl', c=.012, **N0)
        niete(g, w, s + q * .86 - .04, s + q * .86 + .04, 8.0, 16.5, d)
    niete(g, w, s - .04, s + .04, 8.0, 16.5, d)


def fenster_sued(g, w, a, b):
    """Rundbogenfenster mit äußerem Strahlenkranz und rechtwinkliger Teilung innen"""
    c, h, ri = (a + b) / 2, (b - a) / 2 - .95 - .22, None
    ys, dg = 11.15, -.40
    ri = h - .85
    hi = lambda s, r=h: ys + np.sqrt(np.maximum(0, r * r - (np.asarray(s, float) - c) ** 2))
    s0, s1 = a + .95, b - .95
    g.rect(w, s0, s1, FU - .3, SO - .1, .05, 'HStahl', **N0)
    if lmlib.FLACH:
        g.rect(w, s0, s1, SO - .1, 16.55, 0, 'HStahl', **N0)
        s = c - h * np.cos(np.linspace(0, math.pi, 9))
        ferngals(g, w, s, np.full_like(s, SO), hi(s), .08, 0)
        return
    spandrille(g, w, s0, s1, SO - .1, 16.55, c, hi, h, 0)
    n = 10 if lmlib.GROB else 26
    P = [(c - h, SO - .1)] + bogenlinie(c, ys, h, 180, 0, n) + [(c + h, SO - .1)]
    g.sweep('HStahl', P, [(.20, 0), (.20, .07), (.05, .07), (0, .03), (0, dg - .05)], w=w, plane='v', **N0)
    if lmlib.GROB:
        s = c - h * np.cos(np.linspace(0, math.pi, 13))
        ferngals(g, w, s, np.full_like(s, SO), hi(s), dg, 0)
        reif(g, w, c, ys, ri - .05, ri + .05, 180, 0, dg, dg + .1, 16)
        return
    niete(g, w, s0, s1, 15.62, 15.70, 0)
    niete(g, w, s0, s1, 16.36, 16.44, 0)
    # innen
    Yu = np.linspace(SO, ys, 5)
    S = np.linspace(c - ri, c + ri, 9)
    verglasung(g, w, S, Yu, None, dg, 0)
    verglasung(g, w, S, ys + np.arange(0, 5) * .78, lambda s: hi(s, ri), dg, 0)
    reif(g, w, c, ys, ri - .05, ri + .05, 180, 0, dg, dg + .09, 30)
    g.box(w, c - h, c + h, ys - .05, ys + .05, dg, dg + .09, 'HStahl', faces='ftb', **N0)
    for q in (-1, 1):
        x0, x1 = sorted((c + q * ri, c + q * h))
        for y0, y1 in zip(Yu[:-1:2], Yu[2::2]):
            glasfeld(g, w, x0, x1, y0, y1, None, dg + .012, 0)
        for y in Yu[1:-1]:
            g.box(w, x0, x1, y - .02, y + .02, dg, dg + .05, 'HStahl', faces='ftb', **N0)
        g.box(w, c + q * ri - .05, c + q * ri + .05, SO, ys, dg, dg + .09, 'HStahl', faces='flr', **N0)
    # Kranz: 14 Keilfelder
    A = np.linspace(math.pi, 0, 15)
    vor = g.grp
    for a0, a1 in zip(A[:-1], A[1:]):
        q = [(ri, a0), (h, a0), (h, a1), (ri, a1)]
        S = np.array([c + r * math.cos(t) for r, t in q])
        Y = np.array([ys + r * math.sin(t) for r, t in q])
        V, N = w.map(S, Y, np.full(4, dg + .012), np.repeat([[0, 0, 1.0]], 4, 0))
        nr = int(abs(S.mean() * 7.1 + Y.mean() * 13.7) * 10) % 128
        g.grp = 'glas'
        g.add('GlasKlar', V, N, np.stack([S - S.mean() + 64 * nr, Y - Y.min()], 1), [(0, 1, 2), (0, 2, 3)], age=.08, ash=.1)
        g.grp = vor
    for t in A[1:-1]:
        stab(g, w, (c + ri * math.cos(t), ys + ri * math.sin(t)), (c + h * math.cos(t), ys + h * math.sin(t)), .05, dg + .06)


def sockelfeld(g, w, a, b, yo, offen):
    """Feld des Viaduktsockels: drei Stichbögen zwischen Gusssäulen, in der Mitte die Tür"""
    c = (a + b) / 2
    k = dict(age=.45, ash=1.0)
    y1 = min(yo, 5.05)
    m = 2.62
    ops = [Op(c + q * m, 2.25, YB, 3.95, 'seg', rise=.50) for q in (-1, 0, 1)]
    g.panel(w, a, b, YB - .9, yo, ops, mat='HPutzOcker', **N0)
    if lmlib.FLACH:
        for o in ops:
            g.scheibe_raum(w, o.a, o.b, YB + .8, 4.3, .06, 2)
        return
    for i, o in enumerate(ops):
        g.sweep('Stone', o.contour(), [(.24, 0), (.24, .05), (.04, .05), (0, .02), (0, -.55)], w=w, plane='v', age=.4, ash=0)
        if offen:
            continue
        tuer = i == 1
        if tuer:
            g.box(w, o.a, o.b, YB - .3, YB + .02, -.55, .02, 'Stone', faces='ft', **k)
        else:
            g.box(w, o.a, o.b, YB - .3, YB + .85, -.5, -.05, 'Stone', faces='ft', **k)
            g.box(w, o.a - .02, o.b + .02, YB + .80, YB + .92, -.55, .02, 'Stone', faces='ftb', **G_)
        y0 = YB if tuer else YB + .92
        s = o.ss()
        if lmlib.GROB:
            ferngals(g, w, s, np.full_like(s, y0), o.hi(s), -.50, 0)
            continue
        r_, g.raum = g.raum, 2
        g.between(w, s, np.full_like(s, y0), o.hi(s), -.50, 'GlasHaus', age=0, ash=0)
        g.raum = r_
        for q in ((-.98, 0, .98) if tuer else (-1.08, -.36, .36, 1.08)):
            x = o.c + q
            g.box(w, x - .035, x + .035, y0, float(o.hi(min(max(x, o.a + .01), o.b - .01))), -.50, -.44, 'HRahmen', faces='flr', **N0)
        for y in ((3.35,) if tuer else (3.35, YB + .96)):
            g.box(w, o.a, o.b, y - .04, y + .04, -.50, -.445, 'HRahmen', faces='ftb', **N0)
    r = .15
    for q in (-1.5, -.5, .5, 1.5):
        s = c + q * m
        g.box(w, s - .24, s + .24, YB - .6, YB + .35, -.1, .28, 'Stone', faces='flrt', **k)
        g.box(w, s - .20, s + .20, YB + .35, 3.80, -.1, .14, 'HGuss', c=.04, **N0)
        g.box(w, s - .27, s + .27, 3.80, 4.12, -.1, .24, 'HGuss', c=.03, **N0)
        if not lmlib.GROB:
            g.box(w, s - .11, s + .11, YB + .75, 3.45, .14, .175, 'HGuss', c=.02, **N0)
            g.box(w, s - .24, s + .24, YB + .35, YB + .50, -.1, .19, 'HGuss', **N0)
            g.scheibe(w, s, 3.62, [(.07, .14), (.07, .19), (0, .20)], 10, 'HGuss', **N0)


G_ = dict(age=.55, ash=0)


def quaderpfeiler(g, w, s, yo):
    """gequaderter Sandsteinpfeiler zwischen den Feldern, Lagen von 45 cm mit vertieften Fugen"""
    b, d = 1.02, .32
    if lmlib.GROB:
        g.box(w, s - b, s + b, YB - .9, yo, -.05, d, 'Stone', faces='flr', age=.5, ash=1.0)
        return
    g.box(w, s - b - .08, s + b + .08, YB - .9, YB + .55, -.05, d + .10, 'Stone', faces='flrt', age=.7, ash=0)
    g.box(w, s - b + .04, s + b - .04, YB + .55, yo, -.05, d - .035, 'Stone', faces='flr', age=.65, ash=0)
    y, i = YB + .57, 0
    while y < yo - .1:
        o = min(y + .435, yo)
        g.sweep('Stone', [(s - b, 0), (s - b, d), (s + b, d), (s + b, 0)], [(-.035, y), (0, y + .03), (0, o - .03), (-.035, o)], w=w, age=.38 + .12 * ((i * 7) % 3), ash=0, uvo=(i * 1.7, 0))
        y, i = y + .45, i + 1


def signalbruecke(g, s):
    """grüner Ausleger mit Lichtsignalen über den beiden Gütergleisen"""
    if lmlib.FLACH:
        return
    y = hoehe_gleis(s, True)
    quader(g, 'HGruen', s - .45, s + .45, VV - .2, VV + .5, y - 1.0, y + 7.4)
    quader(g, 'HGruen', s - .35, s + .35, 57.6, VV + .5, y + 6.7, y + 7.4, unten=True)
    if lmlib.GROB:
        return
    for q in (-1, 1):
        for h in (.5, 1.0):
            g.tube('HGruen', [(s + .45 * q, y + 7.4 + h, 57.6), (s + .45 * q, y + 7.4 + h, VV + .5)], .025, 5, **N0)
        for i in range(8):
            z = 57.6 + (VV + .5 - 57.6) * i / 7
            g.tube('HGruen', [(s + .45 * q, y + 7.4, z), (s + .45 * q, y + 8.4, z)], .02, 5, **N0)
    for z in (59.6, 63.8):
        for q in (-1, 1):
            quader(g, 'HLoch', s + q * .55 - .12, s + q * .55 + .12, z - .35, z + .35, y + 5.0, y + 6.5, unten=True)
        g.tube('HGruen', [(s, y + 6.7, z), (s, y + 4.8, z)], .06, 6, **N0)
    # Steigleiter am Pfosten
    for q in (-.2, .2):
        g.tube('HGruen', [(s + .55, y, VV + .15 + q), (s + .55, y + 8.4, VV + .15 + q)], .02, 5, **N0)
    for i in range(24):
        g.tube('HGruen', [(s + .55, y + .3 + .33 * i, VV - .05), (s + .55, y + .3 + .33 * i, VV + .35)], .012, 4, **N0)


def bau_halb(ost):
    g = Geo()
    s0, s1 = (TEIL, OST) if ost else (WEST, TEIL)
    pyl = [p for p in PYLONE_S if s0 - .01 <= p <= s1 + .01][::-1]         # von Westen nach Osten, wie die Wand läuft
    w = Wand([(s0, VS), (s1, VS)])
    lage = lambda s: s - s0
    for p in pyl:
        if ost or p != TEIL:
            pfeiler(g, w, lage(p))
    for a, b in zip(pyl[:-1], pyl[1:]):
        fenster_sued(g, w, lage(a), lage(b))
    e = lage(pyl[-1]) + .95 if ost else lage(pyl[0]) - .95
    for a, b in (((e, w.L),) if ost else ((0, e),)):
        g.rect(w, a, b, FU - .3, 16.55, .05, 'HStahl', **N0)
    g.sweep('HStahl', [(0, .28), (w.L, .28)], [(-.28, 16.50), (0, 16.55), (.04, 16.72), (.16, 16.86), (.22, 17.02), (.34, 17.10), (.34, 17.30), (.26, OBEN), (-1.2, OBEN + .02)], w=w, **N0)
    g.box(w, 0, w.L, 16.5, 16.55, -.1, .28, 'HStahl', faces='b', **N0)
    if not lmlib.GROB:
        niete(g, w, 0, w.L, 16.92, 17.0, .50)
    # Laufsteg mit Geländer auf dem Gesims
    if not lmlib.FLACH:
        n = int(w.L / 2.5)
        for h in ((.35, .70, 1.05) if not lmlib.GROB else (1.05,)):
            g.box(w, 0, w.L, OBEN + h - .02, OBEN + h + .02, .42, .46, 'HMast', faces='ftb', **N0)
        for i in range(n + 1):
            s = .05 + (w.L - .1) * i / n
            g.box(w, s - .025, s + .025, OBEN, OBEN + 1.05, .40, .46, 'HMast', faces='flr', **N0)
    ende = Wand([(OST, VS), (OST, VS - .9)]) if ost else Wand([(WEST, VS - .9), (WEST, VS)])
    g.rect(ende, 0, .9, FU - .3, OBEN, 0, 'HStahl', **N0)
    # Rückseite zur Halle
    if not lmlib.GROB:
        wi = Wand([(s1, VS - .8), (s0, VS - .8)])
        for a, b in zip(pyl[:-1], pyl[1:]):
            c, h = s1 - (a + b) / 2, (b - a) / 2 - 1.17
            hi = lambda s, c=c, h=h: 11.15 + np.sqrt(np.maximum(0, h * h - (np.asarray(s, float) - c) ** 2))
            spandrille(g, wi, s1 - b, s1 - a, SO - .1, OBEN, c, hi, h, 0, n=12)
            g.rect(wi, s1 - b, s1 - a, FU - .3, SO - .1, 0, 'HStahl', **N0)
        for p in pyl:
            g.box(wi, max(0, s1 - p - .5), min(wi.L, s1 - p + .5), FU - .3, OBEN, 0, .28, 'HStahl', faces='flr', **N0)
    # Deck der Gütergleise: Schotter, Betonrand mit Geländer
    streifen(g, 'HSchotter', s0, s1, VS + .3, VV - .45, -.03, True, age=.4)
    streifen(g, 'HBeton', s0, s1, VV - .45, VV + .75, .22, True)
    kante(g, 'HBeton', s0, s1, VV - .45, -1, -.03, .22, True)
    kante(g, 'HBeton', s0, s1, VV + .75, 1, -.72, .22, True)
    streifen(g, 'HBeton', s0, s1, VV - .2, VV + .75, -.72, True, oben=False)
    gelaender_laengs(g, s0, s1, VV + .55, 1, True, .22)
    # Sockel
    ws = Wand([(s0, VV), (s1, VV)])
    for a, b in zip(pyl[:-1], pyl[1:]):
        yo = min(hoehe_gleis(a, True), hoehe_gleis(b, True)) - .62
        sockelfeld(g, ws, lage(a), lage(b), yo, any(abs(a - v) < .1 and abs(b - u) < .1 for u, v in OFFEN))
    a, b = (lage(pyl[-1]), ws.L) if ost else (0, lage(pyl[0]))
    g.rect(ws, a, b, YB - .9, hoehe_gleis(s1 if ost else s0, True) - .6, .0, 'Stone', age=.5, ash=1.0)
    for p in pyl:
        if ost or p != TEIL:
            quaderpfeiler(g, ws, lage(p), hoehe_gleis(p, True) - .62)
    stirn = Wand([(OST, VV), (OST, VS)]) if ost else Wand([(WEST, VS), (WEST, VV)])
    g.rect(stirn, 0, stirn.L, .6, hoehe_gleis(s1 if ost else s0, True) - .05, 0, 'HBeton', age=.5, ash=0)
    if ost:
        signalbruecke(g, 104.3)
    # Physik: Sockelwand mit Lücken an den Durchgängen, Deck, Geländer, Stahlwand
    x = [s0]
    if ost:
        for u, v in sorted(OFFEN, key=lambda q: q[1]):
            x += [(u + v) / 2 - 3.9, (u + v) / 2 + 3.9]
    x.append(s1)
    for a, b in zip(x[::2], x[1::2]):
        g.kol([(a, VV - .8), (b, VV - .8), (b, VV + .3), (a, VV + .3)], 0, 5.4)
    if ost:
        for u, v in OFFEN:
            for q in (-1.31, 1.31):
                c = (u + v) / 2 + q
                g.kol([(c - .25, VV - .5), (c + .25, VV - .5), (c + .25, VV + .3), (c - .25, VV + .3)], 0, 5.4)
    g.kol([(s0, VS - .8), (s1, VS - .8), (s1, VS + .3), (s0, VS + .3)], 5.0, OBEN)
    n = max(1, int((s1 - s0) / 20))
    for i in range(n):
        a, b = s0 + (s1 - s0) * i / n, s0 + (s1 - s0) * (i + 1) / n
        ya, yb = hoehe_gleis(a, True), hoehe_gleis(b, True)
        for q in ([(a, ya, VS), (b, yb, VS), (b, yb, VV + .75), (a, ya, VV + .75)], [(a, ya, VV + .6), (b, yb, VV + .6), (b, yb + 1.3, VV + .6), (a, ya + 1.3, VV + .6)]):
            g.col += [q[0], q[1], q[2], q[0], q[2], q[3]]
    return fertig(g, info_halb(ost))


def strahler_halb(ost):
    s, v = info_halb(ost)['lage']
    return [(((a + b) / 2 - s, 4.4, VV - 1.5 - v), 160.0) for a, b in OFFEN] if ost else []
