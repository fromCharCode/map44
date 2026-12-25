"""Sprunghalle mit gläsernem Treppenhaus, dahinter Nebengebäude und Hof.

Nordseite nach Foto: in der Mitte ein Feld aus grauen Fassadentafeln (9 x 14 Tafeln, 1,54 x 1,0 m) mit verstreuten dunkleren Rechtecken,
beiderseits weiße Flächen, flaches Satteldach mit breitem hellem Blechrand. Das Treppenhaus hat dunkelbraune Bekleidung und helle Stahlriegel alle
2,24 m. Grundriss und Höhen nach Kataster und Oberflächenmodell. Geschätzt: die drei anderen Seiten der Sprunghalle, Nebengebäude und Turm innen.
"""
from shlib import *

MITTE = (68.0, 95.0)
INFO = info('sh_sprung.glb', MITTE, zelle=34.0, teilhoehe=99.0, notes='Sprunghalle mit Treppenhaus und Nebengebäude, nach Fotos und Höhenmodell eigen modelliert, drei Seiten angenommen')
A0, A1, B0, B1 = 63.57, 85.07, 83.42, 111.75               # Sprunghalle
TR, FI, FS = 17.05, 17.75, 74.32                            # Unterkante Dachrand an Traufe und First, Lage des Firsts
FELD = (67.42, 81.30)
T0, T1, TV0, TV1, TH = 85.07, 93.33, 83.75, 111.50, 13.65   # Treppenhaus


def giebelseite(g, w, X, nord):
    """Stirnseite: weiße Felder, dazwischen die grauen Tafeln"""
    f0, f1 = sorted((X(FELD[0]), X(FELD[1])))
    oben = lambda s: TR + (FI - TR) * (1 - abs(s - X(FS)) / (FS - A0))
    for a, b, m in ((0, f0 - .06, 'ShTafelW'), (f1 + .06, w.L, 'ShTafelW')):
        P_ = [(a, TIEF), (b, TIEF), (b, oben(b)), (a, oben(a))]
        senkrecht(g, w, m, P_, .10, 2.4, age=.2, ash=0)
        if not lmlib.GROB:
            for s in (a, b):
                wangen(g, w, s, s + 1e-3, TIEF, oben(s), 0, .10, m, 'l' if s == a else 'r', age=.2, ash=0)
    senkrecht(g, w, 'ShSockel', [(f0 - .06, TIEF), (f1 + .06, TIEF), (f1 + .06, oben(f1)), (X(FS), oben(X(FS))), (f0 - .06, oben(f0))], 0, 2.4, age=.3, ash=0)
    if lmlib.GROB:
        g.rect(w, f0, f1, 2.38, 16.42, .05, 'ShTafel', age=.2, ash=0)
        return
    r = random.Random(17 if nord else 18)
    b_, h_ = (f1 - f0) / 9, 1.003
    for j in range(14):
        y0 = 2.38 + j * h_
        for i in range(9):
            a = f0 + b_ * i
            g.box(w, a + .005, a + b_ - .005, y0 + .005, y0 + h_ - .005, 0, .07, 'ShTafel', faces='flrtb', age=.2, ash=0)
            for _ in range(r.choice((0, 1, 1, 1, 2))):      # aufgedruckte dunklere Felder, stehend oder quadratisch
                bb, hh = r.choice(((.33, .66), (.33, .33), (.28, .60), (.42, .38)))
                x, y = a + .03 + r.random() * (b_ - bb - .06), y0 + .03 + r.random() * (h_ - hh - .06)
                g.rect(w, x, x + bb, y, y + hh, .0712, 'ShTafelD', age=.2, ash=0)
    for y in (1.55, 1.80, 2.05):                            # Lüftungsschlitze im dunklen Sockel
        g.box(w, f0, f1, y, y + .03, 0, .03, 'ShRahmen', faces='ftb', **N0)


def sprunghalle(g):
    n = Wand([(A1, B0), (A0, B0)])
    s = Wand([(A0, B1), (A1, B1)])
    giebelseite(g, n, lambda x: A1 - x, True)
    giebelseite(g, s, lambda x: x - A0, False)
    w = Wand([(A0, B0), (A0, B1)])
    o = Wand([(A1, B1), (A1, B0)])
    ob = [(2.1 + 3.02 * i, 4.5 + 3.02 * i, 12.6, 15.9) for i in range(8)]     # hohes Fensterband nach Westen und Osten
    for q in (w, o):
        wand_loch(g, q, 5.8 if q is w else TH - .4, TR, ob if q is w else [], 'ShTafelW', age=.2, ash=0)
    for a, b, u, h in ob:
        band(g, w, rasten(a, b, 1.2), u, h, raum=2)
        if not lmlib.GROB:
            g.box(w, a - .03, b + .03, u - .05, u, -.14, .05, KAPPE, faces='ftblr', **N0)
    # Dach: flaches Satteldach, umlaufend breiter heller Blechrand mit Überstand
    ue, h = .62, .52
    x0, x1, z0, z1 = A0 - ue, A1 + .45, B0 - ue, B1 + ue
    st = (FI - TR) / (FS - A0)
    yo = lambda x: FI + h - st * abs(x - FS)
    for a, b in ((x0, FS), (FS, x1)):
        n_ = (-st if a == x0 else st, 1, 0)
        xs = rasten(a, b, 3.0) if not lmlib.GROB else [a, b]
        zs = rasten(z0, z1, 3.0) if not lmlib.GROB else [z0, z1]
        for p, q in zip(xs[:-1], xs[1:]):
            for u, v in zip(zs[:-1], zs[1:]):
                vieleck(g, 'ShKies', [(p, yo(p) - .06, u), (q, yo(q) - .06, u), (q, yo(q) - .06, v), (p, yo(p) - .06, v)], n_, 9.0, age=.35, ash=0)
        for z, nn in ((z0, -1), (z1, 1)):
            vieleck(g, 'ShBlechG', [(a, yo(a) - h, z), (b, yo(b) - h, z), (b, yo(b), z), (a, yo(a), z)], (0, 0, nn), 9.0, age=.2, ash=0)
            if not lmlib.GROB:
                i = z - nn * .30
                vieleck(g, 'ShBlechG', [(a, yo(a), z), (b, yo(b), z), (b, yo(b), i), (a, yo(a), i)], n_, 9.0, age=.2, ash=0)
                k = z - nn * (ue - .10)
                vieleck(g, 'ShBlechG', [(a, yo(a) - h, z), (b, yo(b) - h, z), (b, yo(b) - h - .02, k), (a, yo(a) - h - .02, k)], (0, -1, 0), 9.0, age=.4, ash=0)
    for x, nn, wx in ((x0, -1, A0), (x1, 1, A1)):
        vieleck(g, 'ShBlechG', [(x, yo(x) - h, z0), (x, yo(x) - h, z1), (x, yo(x), z1), (x, yo(x), z0)], (nn, 0, 0), 9.0, age=.2, ash=0)
        if not lmlib.GROB:
            vieleck(g, 'ShBlechG', [(x, yo(x) - h, z0), (x, yo(x) - h, z1), (wx, yo(x) - h - .02, z1), (wx, yo(x) - h - .02, z0)], (0, -1, 0), 9.0, age=.4, ash=0)
    if not lmlib.GROB:                                      # Fallrohr an der Nordwestecke
        g.tube('ShStahl', [(A0 - .10, TR - .1, B0 + .25), (A0 - .10, 6.4, B0 + .25)], .06, 8)
        for a, b, c, d in ((66.0, 87.6, 1.7, 18.6), (69.6, 87.6, 1.7, 18.6), (77.8, 91.0, 1.7, 12.6), (81.2, 97.0, 1.7, 11.4)):
            # Solarmodule parallel zur Dachfläche
            v = b
            while v < b + d - 1.0:
                p, q = a, a + 2 * c - .3
                y = lambda x: yo(x) + .10
                vieleck(g, 'ShPV', [(p, y(p), v), (q, y(q), v), (q, y(q), v + 1.0), (p, y(p), v + 1.0)], (st if p > FS else -st, 1, 0), 9.0, age=.2, ash=0)
                v += 1.06
        for a, b in ((74.6, 89.0), (75.2, 97.8), (75.2, 104.0), (75.6, 108.6)):
            quader(g, 'ShLichtkuppel', a, a + 1.1, b, b + 1.1, yo(a) - .1, yo(a) + .45, weite=9.0)


def treppenhaus(g):
    """Glasfront zwischen dunklen Pfeilern, dahinter Treppenläufe und helle Podeste"""
    n = Wand([(T1, TV0), (T0, TV0)])
    X = lambda x: T1 - x
    a, b = X(92.76), X(85.74)
    lin = [1.50, 3.82, 6.10, 8.36, 10.60, 12.80]
    sen = [X(q) for q in (92.76, 92.08, 89.80, 88.72, 86.42, 85.74)]
    br = 'ShBraun'
    if lmlib.GROB:
        g.rect(n, 0, n.L, TIEF, TH, 0, br, age=.2, ash=0)
        g.rect(n, a, b, lin[0], lin[-1], .04, 'ShGlasF', uvo=(-a, -lin[0]), age=0, ash=NORD / 4 + .05)
    else:
        wand_loch(g, n, TIEF, TH, [(a, b, lin[0], lin[-1])], br, tief=.30, age=.2, ash=0)
        for i, (p, q) in enumerate(zip(sen[:-1], sen[1:])):
            for j, (u, h) in enumerate(zip(lin[:-1], lin[1:])):
                if j == 0 and i == 3:
                    continue
                g.scheibe_klar(n, p + .02, q - .02, u + .04, h - .04, -.12, NORD)
        for s in sen:
            g.box(n, max(a, s - .03), min(b, s + .03), lin[0], lin[-1], -.22, -.09, 'ShStahl', faces='flr', **N0)
        for y in lin:                                       # helle Riegel laufen über die braunen Pfeiler durch
            g.box(n, 0, n.L, y - .035, y + .035, -.02, .05, 'ShBlechG', faces='ftblr', **N0)
            g.box(n, a, b, y - .035, y + .035, -.22, -.02, 'ShBlechG', faces='tb', **N0)
        p, q = sen[3], sen[4]                               # zweiflüglige Tür mit hellem Rahmen
        for x0, x1 in ((p, p + .10), ((p + q) / 2 - .06, (p + q) / 2 + .06), (q - .10, q)):
            g.box(n, x0, x1, 1.5, 3.80, -.18, .06, 'ShBlechG', faces='flr', **N0)
        for y0, y1 in ((1.5, 1.60), (3.68, 3.80)):
            g.box(n, p, q, y0, y1, -.18, .06, 'ShBlechG', faces='ftb', **N0)
        for x0, x1 in ((p + .10, (p + q) / 2 - .06), ((p + q) / 2 + .06, q - .10)):
            g.scheibe_klar(n, x0, x1, 1.60, 3.68, -.06, NORD)
            g.box(n, (x0 + x1) / 2 - .02, (x0 + x1) / 2 + .02, 2.2, 3.0, -.02, .03, 'ShEdel', **N0)
        quader(g, 'ShStufe', T0 + .2, T1 - .2, TV0 - 1.5, TV0, .7, 1.47, weite=9.0)
    # Ostseite: braune Bekleidung mit liegenden Fensterbändern, Südseite geschlossen
    o = Wand([(T1, TV1), (T1, TV0)])
    fe = [(2.0 + 4.2 * i, 5.0 + 4.2 * i, y, y + 1.55) for i in range(5) for y in (2.45, 6.95, 11.0)]
    wand_loch(g, o, TIEF, TH, fe, br, age=.2, ash=0)
    for p, q, u, h in fe:
        band(g, o, rasten(p, q, 1.0), u, h, raum=0)
    if not lmlib.GROB:
        for y in lin[1:]:
            z = [0] + [e for l in fe[::3] for e in l[:2]] + [o.L]
            frei = any(u - .1 < y < h + .1 for _, _, u, h in fe[:3])
            for p, q in (zip(z[::2], z[1::2]) if frei else ((0, o.L),)):
                g.box(o, p, q, y - .035, y + .035, 0, .05, 'ShBlechG', faces='ftb', **N0)
    s = Wand([(T0, TV1), (T1, TV1)])
    g.rect(s, 0, s.L, TIEF, TH, 0, br, age=.2, ash=0)
    deckel(g, 'ShKies', eck(T0, T1 - .3, TV0 + .3, TV1 - .3), TH - .12, True, age=.35, ash=0)
    for q, L in ((n, n.L), (o, o.L), (s, s.L)):
        g.box(q, 0, L, TH - .02, TH + .07, -.32, .045, 'ShBlechG', faces='ftblr', **N0)
    if lmlib.FLACH:
        return
    # innen: Podeste, zwei Läufe je Geschoss, weiße Rückwand
    z1 = TV0 + 6.2
    innenwand(g, T0 + .2, T1 - .3, TV0 + .35, z1, 1.5, 13.2, 'ShIWand', 'SWO', 3.0)
    boden_(g, 'ShIBoden', T0 + .2, T1 - .3, TV0 + .3, z1, 1.52, 3.0)
    decke(g, 'ShIDecke', T0 + .2, T1 - .3, TV0 + .3, z1, 13.2, 3.0)
    for y in (6.10, 10.60):
        quader(g, 'ShIBeton', T0 + .2, T1 - .3, z1 - 1.7, z1 - .01, y - .25, y, unten=True, weite=3.0)
    if lmlib.GROB:
        return
    for y in (1.52, 6.10):
        ym = y + 2.26
        quader(g, 'ShIBeton', T0 + .4, T1 - .5, TV0 + .75, TV0 + 1.9, ym - .2, ym, unten=True, weite=3.0)
        for x0, x1, ya, yb, za, zb in ((87.0, 88.7, y, ym, z1 - 1.7, TV0 + 1.9), (89.6, 91.3, ym, y + 4.54, TV0 + 1.9, z1 - 1.7)):
            nst = 13
            for i in range(nst):
                za_, zb_ = za + (zb - za) * i / nst, za + (zb - za) * (i + 1) / nst
                yy = ya + (yb - ya) * (i + 1) / nst
                quader(g, 'ShIBeton', x0, x1, min(za_, zb_), max(za_, zb_), yy - .30, yy, unten=True, weite=9.0)
            for x in (x0 + .05, x1 - .05):
                stange(g, (x, ya + .98, za), (x, yb + .98, zb), .022, 'ShEdel', 6)
                for i in range(5):
                    t = i / 4
                    yy, zz = ya + (yb - ya) * t, za + (zb - za) * t
                    stange(g, (x, yy, zz), (x, yy + .98, zz), .014, 'ShEdel', 5)
    for y in (3.55, 5.75, 10.2, 13.1):
        for x in (87.2, 90.6):
            flaeche(g, 'ShLicht', x, x + 1.4, z1 - 1.0, z1 - .85, y - .02, False, 9.0)
        lampe(89.2, y - .5, z1 - 1.6, 90)
    flaeche(g, 'ShIDunkel', T0 + 1.0, T1 - 1.0, TV0 + .5, TV0 + 2.2, 1.535, True, 9.0)


def nebenbau(g):
    """Turnhalle und Technik im Hof: verputzte Körper mit flachen Dächern"""
    # Halle mit leichtem Pultdach (8,95 m im Westen, 8,15 m im Osten)
    a0, a1, b0, b1 = 36.15, 52.55, 71.6, 98.5
    yw, yo_ = 8.95, 8.15
    for w, ya, yb in zip(waende_um(a0, a1, b0, b1), (yw, yw, yo_, yo_), (yo_, yw, yw, yo_)):
        lang = w.L > 20
        f = [(1.8 + 4.15 * i, 4.9 + 4.15 * i, 5.0, 7.3) for i in range(6)] if lang else []
        tor = [(2.0, 4.4, 1.35, 3.9)] if not lang else []
        gl = min(ya, yb) - .02
        wand_loch(g, w, TIEF, gl, f + tor)
        if ya != yb:
            senkrecht(g, w, PUTZ, [(0, gl), (w.L, gl), (w.L, yb), (0, ya)], 0, 6.0, **P)
        for p, q, u, h in f:
            band(g, w, rasten(p, q, 1.05), u, h, raum=2)
        for t in tor:
            g.rect(w, *t, -.14 if not lmlib.GROB else .02, 'ShTuer', **N0)
    vieleck(g, 'ShDach', [(a0, yw + .05, b0), (a1, yo_ + .05, b0), (a1, yo_ + .05, b1), (a0, yw + .05, b1)], (.05, 1, 0), 6.0, age=.45, ash=0)
    k = dict(age=.2, ash=0)
    for p, q in (((a0 - .05, b0 - .05), (a1 + .05, b0 - .05)), ((a1 + .05, b0 - .05), (a1 + .05, b1 + .05)), ((a1 + .05, b1 + .05), (a0 - .05, b1 + .05)), ((a0 - .05, b1 + .05), (a0 - .05, b0 - .05))):
        y = lambda x: yw if x < 40 else yo_
        c = np.array([(a0 + a1) / 2, 0, (b0 + b1) / 2])
        Q = [(p[0], y(p[0]) - .12, p[1]), (q[0], y(q[0]) - .12, q[1]), (q[0], y(q[0]) + .10, q[1]), (p[0], y(p[0]) + .10, p[1])]
        m = np.mean(Q, 0) - c
        m[1] = 0
        m = (np.sign(m[0]), 0, 0) if abs(p[0] - q[0]) < .1 else (0, 0, np.sign(m[2]))
        vieleck(g, KAPPE, Q, m, 9.0, **k)
        i0, i1 = [(e[0] + (.3 if e[0] < 40 else -.3), e[1] + (.3 if e[1] < 85 else -.3)) for e in (p, q)]
        vieleck(g, KAPPE, [(p[0], y(p[0]) + .10, p[1]), (q[0], y(q[0]) + .10, q[1]), (i1[0], y(q[0]) + .09, i1[1]), (i0[0], y(p[0]) + .09, i0[1])], (0, 1, 0), 9.0, **k)
    # Verbindung zum Foyer
    quader(g, PUTZ, a1, 55.9, 78.45, 85.0, TIEF, 6.05, weite=3.0)
    # Technikgebäude im Süden
    c0, c1, d0, d1, hh = 47.41, 60.23, 106.52, 118.95, 9.72
    for i, w in enumerate(waende_um(c0, c1, d0, d1)):
        f = [(1.4 + 3.2 * j, 3.6 + 3.2 * j, u, u + 1.5) for j in range(3) for u in (2.5, 6.2)] if i in (0, 3) else [(1.2, 3.8, 1.35, 4.2), (5.0, 7.6, 1.35, 4.2)] if i == 1 else []
        wand_loch(g, w, TIEF, hh, f)
        for p, q, u, h in f:
            if i == 1:
                g.rect(w, p, q, u, h, -.14 if not lmlib.GROB else .02, 'ShTuer', **N0)
            else:
                band(g, w, rasten(p, q, 1.1), u, h, raum=2)
    kappe(g, eck(c0, c1, d0, d1), hh - .09)
    deckel(g, 'ShKies', eck(c0 + .3, c1 - .3, d0 + .3, d1 - .3), hh - .28, True, age=.35, ash=0)
    if not lmlib.GROB:
        innenwand(g, c0 + .42, c1 - .42, d0 + .42, d1 - .42, hh - .28, hh - .03, PUTZ, weite=9)
        quader(g, 'ShBlechG', 50.0, 53.6, 110.0, 112.4, hh - .28, hh + 1.3, weite=9.0)
        for x in (41.0, 46.5):
            for v in (77.0, 85.0, 93.0):
                y = yw - .049 * (x - a0) + .03
                quader(g, 'ShLichtkuppel', x, x + 1.2, v, v + 1.2, y - .1, y + .35, weite=9.0)


def strahler():
    if not LAMPEN:
        bau()
    return lampen_ort(LAMPEN, MITTE)


def bau():
    LAMPEN.clear()
    g = Geo()
    g.grp = 'main'
    sprunghalle(g)
    treppenhaus(g)
    nebenbau(g)
    g.kol(eck(A0, A1, B0, B1), TIEF, 17.4)
    g.kol(eck(T0, T1, TV0, TV1), TIEF, 13.5)
    g.kol(eck(36.15, 52.55, 71.6, 98.5), TIEF, 8.4)
    g.kol(eck(52.55, 55.9, 78.45, 85.0), TIEF, 6.05)
    g.kol(eck(47.41, 60.23, 106.52, 118.95), TIEF, 9.5)
    return an_ort(g, MITTE)
