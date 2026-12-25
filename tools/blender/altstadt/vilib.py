"""Quartier VI am Neumarkt: gemeinsame Eckpunkte und Bauteile (Gussgitter, Pfeilerkapitell, Festons, Kleinkonsolen)."""
from barocklib import *
from barocklib import _r

# Ecken des Quartiers in Weltmetern (LoD2), im Uhrzeigersinn ab der Südwestecke gegen die Laufrichtung der Wände
SW, KS, SO, NO, K, R, R2, NW, XW, IW = ((642.3, -45.5), (671.7, -48.6), (695.4, -50.6), (672.3, -107.7), (656.0, -102.4), (638.0, -100.8), (638.1, -98.5), (625.6, -98.6), (624.7, -85.5), (639.4, -83.3))


def punkt(a, b, s):
    """Weltpunkt s Meter hinter a auf dem Weg nach b"""
    k = s / math.dist(a, b)
    return (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k)


def ortsnetz(ox, oz):
    """Umrechnung Weltmeter -> Modellmeter"""
    return lambda p: (float(p[0] - ox), float(p[1] - oz))


F35 = punkt(KS, SO, 5.87)                                          # Hausgrenzen: Frauenstraße 5 | Neumarkt 13
N14, N17, N46 = punkt(SO, NO, 14.2), punkt(SO, NO, 16.8), punkt(SO, NO, 46.5)
innen = lambda w, s, t: tuple(float(v) for v in w.xz(s, -t))


def poly(g, mat, P, **k):
    """ebene Fläche, Normale zeigt nach oben"""
    n = np.cross(np.array(P[1], float) - P[0], np.array(P[2], float) - P[0])
    n = n / np.linalg.norm(n) * (1 if n[1] > 0 else -1)
    g.poly(mat, P, n=tuple(n), **(k or dict(age=.34, ash=1.0)))


def gussgitter(g, w, s0, s1, y0, h, d, mat='Eisen', teil=.56):
    """gusseisernes Geländer: Holme, Pfosten und je Feld vier C-Schnörkel um eine Mittelrosette"""
    p = lambda s, y, e=0.0: _r(w, s, y, d + e)
    for y, k in ((y0 + .06, .018), (y0 + h, .024)):
        g.box(w, s0, s1, y - k, y + k, d - k, d + k, mat, faces='flrtb', **N0)
        g.poly(mat, [p(s1, y - k, -k), p(s0, y - k, -k), p(s0, y + k, -k), p(s1, y + k, -k)], n=(-w.n[0][0], 0, -w.n[0][1]), **N0)
    n = max(1, round((s1 - s0) / teil))
    b = (s1 - s0) / n
    for i in range(n + 1):
        x = s0 + b * i
        k = .020 if i % 2 == 0 else .010
        a, e = max(s0, x - k), min(s1, x + k)
        for q, N in ((k, 1), (-k, -1)):
            Q = [p(a, y0, q), p(e, y0, q), p(e, y0 + h, q), p(a, y0 + h, q)]
            g.poly(mat, Q if N > 0 else Q[::-1], n=(w.n[0][0] * N, 0, w.n[0][1] * N), **N0)
    if lmlib.FLACH:
        return
    vor, g.grp = g.grp, 'nah'
    u, o = y0 + .08, y0 + h - .02
    r = min(b * .235, (o - u) * .125)
    A = np.linspace(-.5 * math.pi, 1.15 * math.pi, 8)
    for i in range(n):
        m, c = s0 + b * (i + .5), (u + o) / 2
        for qy in (-1, 1):
            for zy in (.30, .74):
                for q in (-1, 1):                                  # eingerollter Schnörkel, spiegelbildlich
                    y = c + qy * zy * (o - u) / 2
                    P = [p(m + q * (b * .25 + r * (1 - .055 * j) * math.cos(t)), y + qy * r * (1 - .055 * j) * math.sin(t)) for j, t in enumerate(A)]
                    P.append(p(m + q * b * .27, y))
                    g.tube(mat, P, .0085, 3, **N0)
        g.scheibe(w, m, c, [(.040, d - .01), (.040, d + .012), (.015, d + .024), (0, d + .02)], 6, mat, **N0)
        g.tube(mat, [p(m, u), p(m, o)], .007, 3, **N0)
    g.grp = vor


def balkon(g, w, s, br, aus, y, h, mat=WE, gitter=None, dick=.18):
    """Balkonplatte mit profilierter Kante und Gussgitter auf drei Seiten; y = Boden"""
    a, e = s - br / 2, s + br / 2
    L = Wand([w.xz(a, 0), w.xz(a, aus), w.xz(e, aus), w.xz(e, 0)])
    zugleiste(g, mat, L, 0, L.L, 0, [(-.10, y - dick), (-.02, y - dick + .02), (.02, y - dick * .45), (.06, y - dick * .30), (.06, y - .02), (0, y)], False, **KG)
    zugleiste(g, 'Zink', L, 0, L.L, 0, [(.072, y - .045), (.072, y + .002), (0, y + .012)], False, **N0)
    q = [w.xz(a, 0), w.xz(a, aus), w.xz(e, aus), w.xz(e, 0)]
    g.poly('Zink', [(x, y, z) for x, z in q], n=(0, 1, 0), **N0)
    g.poly(mat, [(x, y - dick, z) for x, z in (w.xz(a + .1, 0), w.xz(a + .1, aus - .1), w.xz(e - .1, aus - .1), w.xz(e - .1, 0))], n=(0, -1, 0), **KG)
    l, r = Wand([w.xz(a + .05, 0), w.xz(a + .05, aus - .05)]), Wand([w.xz(e - .05, aus - .05), w.xz(e - .05, 0)])
    gussgitter(g, w, a + .05, e - .05, y + .02, h, aus - .05)
    gussgitter(g, l, 0, l.L, y + .02, h, 0)
    gussgitter(g, r, 0, r.L, y + .02, h, 0)


def kapitell(g, w, s, y0, y1, br, d, vor, mat=WE):
    """Pfeilerkapitell: Halsring, Eckvoluten, Akanthusblatt und Deckplatte"""
    b, h = br / 2, y1 - y0
    flaeche(g, w, s - b - .02, s + b + .02, y0, y0 + .05, d, d + vor + .03, KG, 'flrtb', mat)
    flaeche(g, w, s - b, s + b, y0 + .05, y1 - .07, d, d + vor, KP, 'flr', mat)
    g.sweep(mat, [(s - b, d), (s - b, d + vor), (s + b, d + vor), (s + b, d)], [(.01, y0 + .06), (.03, y0 + h * .45), (.10, y1 - .12), (.10, y1 - .07), (0, y1 - .07)], w=w, caps=False, **KG)
    flaeche(g, w, s - b - .13, s + b + .13, y1 - .07, y1, d, d + vor + .13, KG, 'flrtb', mat)
    if lmlib.FLACH:
        return
    for q in (-1, 1):
        g.scheibe(w, s + q * (b + .02), y1 - .16, [(.085, d + vor - .02), (.085, d + vor + .10), (.055, d + vor + .12), (.03, d + vor + .10), (0, d + vor + .13)], 10, mat, **KP)
    figur(g, 'jo_palmette', w, s, y0 + .07, d + vor + .02, h * .82, mat)


def festons(g, w, s0, s1, y, h, d, mat=WE, teil=1.02):
    """Fries aus durchhängenden Gewinden zwischen Rosetten"""
    n = max(1, round((s1 - s0) / teil))
    b = (s1 - s0) / n
    vor, g.grp = g.grp, 'nah' if not lmlib.GROB else g.grp
    if not lmlib.FLACH:
        for i in range(n):
            a = s0 + b * i
            T = np.linspace(.10, .90, 5 if lmlib.GROB else 8)
            for f, r in ((1.0, .060), (.62, .036)):
                g.tube(mat, [_r(w, a + b * t, y - h * f * 4 * (t - .1) * (.9 - t) / .64, d + .02 + .02 * math.sin(math.pi * t)) for t in T], r, 5, **KP)
            g.scheibe(w, a, y + .01, [(.10, d), (.10, d + .05), (.06, d + .06), (.04, d + .03), (0, d + .07)], 8, mat, **KP)
            g.tube(mat, [_r(w, a, y - .06, d + .03), _r(w, a, y - h * .95, d + .03)], .035, 4, **KP)
    g.grp = vor


def kleinkonsolen(g, w, s0, s1, y0, y1, aus, step=.62, br=.17, d=0.0, mat=WE):
    """geschweifte Kragsteine unter der Hängeplatte"""
    if lmlib.FLACH:
        return
    n = max(1, round((s1 - s0) / step))
    h = y1 - y0
    for i in range(n):
        x = s0 + (s1 - s0) * (i + .5) / n
        if lmlib.GROB:
            flaeche(g, w, x - br / 2, x + br / 2, y0 + h * .3, y1, d, d + aus * .9, KG, 'flrb', mat)
        else:
            g.sweep(mat, [(x - br / 2, d), (x + br / 2, d)], [(0, y0), (aus * .22, y0 + h * .10), (aus * .30, y0 + h * .45), (aus * .85, y0 + h * .55), (aus, y0 + h * .75), (aus * .96, y1), (0, y1)], w=w, caps=True, **KG)


def eckquader(g, w, s0, s1, y0, y1, step, mat, d=0.0, vor=.05, ops=()):
    """genutetes Eckfeld: vortretende Lisene, waagerecht in Schichten geteilt"""
    flaeche(g, w, s0, s1, y0, y1, d, d + vor, KP, 'flrtb', mat)
    putzquader(g, w, list(ops), s0 + .012, s1 - .012, y0 + .02, y1 - .02, step, mat, d + vor, .03, .02)


def giebelgaube(g, w, s, d, y0, br, h, tief, mat=WE, holz=HW, dachmat='Zink', fr=.18, first=.30, reihen=2):
    """Gaube mit geradem Fenster und flachem Dreiecksgiebel; das Dach läuft in die Dachfläche zurück"""
    b = br / 2 + fr
    o = Op(s, br, y0 + .10, y0 + h)
    g.raum = 3
    g.fenster(w, o, .13, d=d, frame=[(.06, 0), (.06, .03), (0, .015)], mat=mat, cols=2, rows=reihen, bar=.03, rahmen=.05, glas='GlasHaus', holz=holz, **KP)
    g.raum = 0
    yt = y0 + h + .13
    g.panel(w, s - b, s + b, y0 - .30, yt, [o], d, mat, **KP)
    n = (w.n[0][0], 0, w.n[0][1])
    g.poly(mat, [_r(w, s - b, yt, d), _r(w, s + b, yt, d), _r(w, s, yt + first, d)], n=n, **KP)
    for q in (-1, 1):
        g.poly(mat, [_r(w, s + q * b, y, e) for y, e in ((y0 - .30, d), (yt, d), (yt, d - tief), (y0 - .30, d - tief))], n=(w.t[0][0] * q, 0, w.t[0][1] * q), **KW)
        A, B_, C, D = _r(w, s + q * (b + .12), yt - .035, d + .13), _r(w, s, yt + first + .05, d + .13), _r(w, s, yt + first + .05, d - tief), _r(w, s + q * (b + .12), yt - .035, d - tief)
        poly(g, dachmat, [A, B_, C, D], age=.1, ash=0)
        g.poly(mat, [A, B_, _r(w, s, yt + first - .05, d + .11), _r(w, s + q * (b + .10), yt - .13, d + .11)], n=n, **KG)
        g.poly(mat, [_r(w, s + q * (b + .12), yt - .04, d + .13), D, _r(w, s + q * b, yt - .10, d - tief), _r(w, s + q * b, yt - .10, d)], n=(w.t[0][0] * q * .5, -.85, w.t[0][1] * q * .5), **KG)
    g.box(w, o.a - .05, o.b + .05, o.y0 - .05, o.y0, d, d + .06, 'Zink', faces='flrtb', **N0)


def bogenladen(g, w, s, br, y1, st, holz='RahmenGrau', d=0.0, n=3, yk=None, bank=.34, rahmen=WE, rb=.16, tuer=None, tief=.34, ys=.28):
    """Laden unter einem Stichbogen: Putzrahmen, Brüstung, Kämpfer und Oberlicht; tuer = Flügel (0..n-1), der bis zum Boden reicht,
    ys = Höhe der Schwelle über Spielnull, bank = Brüstungshöhe darüber"""
    bank = ys + bank
    o = Op(s, br, -.4, y1 - st, 'seg' if st else 'rect', st or None)
    g.fenster(w, o, tief + .04, d=d, frame=None, mat=rahmen, glas=None, sill=False, **KP)
    S = np.linspace(o.a, o.b, 11 if st else 2)
    if rb:
        g.sweep(rahmen, [(o.a, -.4)] + [(float(x), float(y)) for x, y in zip(S, o.hi(S))] + [(o.b, -.4)], [(rb, d), (rb, d + .035), (.01, d + .035), (0, d + .01), (0, d - .02)], w=w, plane='v', caps=False, **KG)
    yk = yk or min(2.75, y1 - st - .12)
    f = br / n
    g.raum = 4
    for i in range(n):
        u = ys if tuer == i else bank
        g.fenster(w, Op(o.a + f * (i + .5), f, u, yk), tief, d=d, frame=None, mat=holz, cols=1, rows=1, bar=.04, rahmen=.055, glas='GlasHaus', holz=holz, sill=False, **N0)
        if tuer != i:
            g.rect(w, o.a + f * i, o.a + f * (i + 1), .0, bank, d - tief + .04, holz, **N0)
            flaeche(g, w, o.a + f * i + .09, o.a + f * (i + 1) - .09, ys + .06, bank - .06, d - tief + .04, d - tief + .06, N0, 'flrtb', holz)
    g.fenster(w, Op(s, br, yk + .08, y1 - st, o.kind, o.rise), tief, d=d, frame=None, mat=holz, cols=n, rows=1, bar=.04, rahmen=.055, glas='GlasHaus', holz=holz, sill=False, **N0)
    g.raum = 0
    g.box(w, o.a, o.b, yk - .02, yk + .10, d - tief - .02, d - tief + .09, holz, faces='ftb', **N0)
    g.box(w, o.a, o.b, -.5, ys, d - tief - .04, d + .02, 'SteinHell', faces='ft', **N0)
    return o


def sockel(g, w, s0, s1, ops, y=.66, aus=.06, mat='SteinHell', d=0.0, rand=.16):
    """Steinsockel zwischen den Öffnungen"""
    Z = [s0] + [v for o in sorted(ops, key=lambda o: o.c) for v in (o.a - rand, o.b + rand)] + [s1]
    for a, e in zip(Z[::2], Z[1::2]):
        if e - a > .06:
            zugleiste(g, mat, w, a, e, d, [(0, -.8), (aus, -.8), (aus, y - .05), (aus * .6, y), (0, y + .02)], True, **KT)


def seitenwand(g, w, s, pr, mat, q, y0, t1=None):
    """sichtbarer Teil einer Brandwand unter dem Dachprofil; q = Seite, zu der sie schaut (-1 links, 1 rechts)"""
    n = (w.t[0][0] * q, 0, w.t[0][1] * q)
    for (t, y), (u, v) in zip(pr.P, pr.P[1:]):
        if t1 is not None and u > t1:
            u, v = t1, y + (v - y) * (t1 - t) / (u - t) if u > t else v
        t = max(t, 0)
        if u > t and max(y, v) > y0:
            g.poly(mat, [_r(w, s, min(y0, y), -t), _r(w, s, y, -t), _r(w, s, v, -u), _r(w, s, min(y0, v), -u)], n=n, **KW)
        if t1 is not None and u >= t1:
            break


def spiegelrahmen(g, w, s, br, y0, y1, mat=WE, b=.10, d=0.0):
    """aufgemalter Putzspiegel: umlaufendes helles Band"""
    for a, e, u, o in ((s - br / 2, s + br / 2, y0, y0 + b), (s - br / 2, s + br / 2, y1 - b, y1), (s - br / 2, s - br / 2 + b, y0 + b, y1 - b), (s + br / 2 - b, s + br / 2, y0 + b, y1 - b)):
        flaeche(g, w, a, e, u, o, d, d + .012, KP, 'flrtb', mat)


def erkerkasten(g, w, s, b, t, geschosse, wand, mat=WE, holz=HW, pil=.36, kap=False):
    """Kastenerker aus einzelnen Geschossen. Jedes Geschoss: u, o Unter- und Oberkante, f0, f1 Fenster, br Fensterbreite,
    art 'drei' | 'zwei' | 'bogen' (Mitte mit zwei Bögen, schmale Seiten), ges (Höhe des Gesimses, Ausladung), zier (Name, y0, y1, Breite), fries (ebenso, im Gebälk)"""
    e = erkerwand(w, s, b, t)
    c1, c2 = float(e.c[1]), float(e.c[2])
    m = (c1 + c2) / 2
    f = Wand([w.xz(s - b / 2, t), w.xz(s + b / 2, t)])
    for k in geschosse:
        u, o, y0, y1, br = k['u'], k['o'], k['f0'], k['f1'], k['br']
        qu = k.get('quer', y0 + (y1 - y0) * .60)
        ops = []
        rows = lambda a, z: max(1, round((z - a) / .55))
        teile = {'drei': [(-1, 1 / 3), (0, 1 / 3), (1, 1 / 3)], 'zwei': [(-.5, .5), (.5, .5)]}.get(k['art'])
        g.raum = 3
        ganz = Op(m, br, y0, y1)
        ops.append(ganz)
        g.fenster(e, ganz, .15, frame=None, mat=mat, glas=None, sill=False, **KP)
        if teile:
            for x, v in teile:
                c = m + x * br * (1 / 3 if len(teile) == 3 else .5)
                for a, z in ((y0, qu), (qu, y1)):
                    g.fenster(e, Op(c, br * v, a, z), .12, frame=None, mat=mat, cols=2 if br * v > .5 else 1, rows=rows(a, z), bar=.025, rahmen=.05, glas='GlasHaus', holz=holz, sill=False, **KP)
        else:
            sb = k.get('seite', .38)
            mb = br - 2 * sb
            for x in (-1, 1):
                for a, z in ((y0, qu), (qu, y1 - .34)):
                    g.fenster(e, Op(m + x * (br - sb) / 2, sb, a, z), .12, frame=None, mat=mat, cols=1, rows=rows(a, z), bar=.025, rahmen=.045, glas='GlasHaus', holz=holz, sill=False, **KP)
                g.rect(e, *sorted((m + x * br / 2, m + x * mb / 2)), y1 - .34, y1, -.02, mat, **KP)
                for a, z in ((y0, qu), (qu, y1)):
                    g.fenster(e, Op(m + x * mb / 4, mb / 2, a, z), .12, frame=None, mat=mat, cols=2, rows=rows(a, z), bar=.025, rahmen=.045, glas='GlasHaus', holz=holz, sill=False, **KP)
                X = np.linspace(0, mb / 2, 7)
                h = lambda v: y1 - .26 * abs(v / (mb / 2) * 2 - 1) ** 2.4
                for p, q in zip(X, X[1:]):
                    P = [_r(e, m + x * v, y, -.015) for v, y in ((p, h(p)), (p, y1), (q, y1), (q, h(q)))]
                    g.poly(mat, P, n=(f.n[0][0], 0, f.n[0][1]), **KP)
        g.raum = 0
        if t > .6:
            for a, z in ((0, c1), (c2, e.L)):
                op = Op((a + z) / 2, min(.42, (z - a) * .5), y0, y1 - (.12 if not teile else 0))
                g.raum = 3
                g.fenster(e, op, .13, frame=None, mat=mat, cols=1, rows=4, bar=.025, rahmen=.045, glas='GlasHaus', holz=holz, sill=False, **KP)
                g.raum = 0
                ops.append(op)
        lochwand(g, e, 0, e.L, u, o, ops, mat=wand, **KP)
        g.sweep(mat, [(m - br / 2 - .07, 0), (m + br / 2 + .07, 0)], [(0, y0 - .12), (.05, y0 - .11), (.08, y0 - .04), (.08, y0), (0, y0 + .01)], w=e, caps=True, **KG)
        yg = o - k.get('ges', (.30, .2))[0]
        for q in (-1, 1):                                          # Eckpfeiler mit Kapitell
            x = m + q * (b / 2 - pil / 2)
            flaeche(g, f, x - c1 - pil / 2, x - c1 + pil / 2, u + .02, k.get('kap', yg), 0, .045, KP, 'flrt', mat if not kap else wand)
            if kap and not lmlib.FLACH:
                yk = k.get('kap', yg)
                flaeche(g, f, x - c1 - pil / 2 - .05, x - c1 + pil / 2 + .05, yk - .06, yk, 0, .10, KG, 'flrtb', mat)
                zier(g, f, 'jo_palmette', x - c1, yk - .40, yk - .04, .045, pil + .06, mat)
                for z in (-1, 1):
                    g.scheibe(f, x - c1 + z * pil * .46, yk - .13, [(.07, .03), (.07, .11), (.045, .13), (.02, .10), (0, .13)], 8, mat, **KP)
        h, aus = k.get('ges', (.30, .2))
        zugleiste(g, mat, e, 0, e.L, 0, [(0, yg), (.04, yg + .02), (.05, yg + h * .30), (aus * .55, yg + h * .50), (aus, yg + h * .62), (aus, yg + h * .90), (0, o)], False, **KG)
        zugleiste(g, 'Zink', e, 0, e.L, 0, [(aus + .02, yg + h * .84), (aus + .02, yg + h * .93), (0, o + .03)], False, **N0)
        for nm in ('zier', 'fries'):
            if k.get(nm):
                n, a, z, bz = k[nm]
                zier(g, f, n, b / 2, a, z, .015, bz, mat)
        if k.get('feld'):
            spiegelrahmen(g, f, b / 2, k['feld'][2], k['feld'][0], k['feld'][1], mat, .07)
    return e


def docke(g, w, s, d, y0, h, mat=WE):
    """gedrehter Baluster vor der Wand w"""
    P = [(.060, 0), (.060, .05), (.034, .07), (.040, .13), (.066, .24), (.062, .32), (.034, .50), (.030, .62), (.044, .66), (.044, .70), (.060, .72), (.060, .78)]
    P = [(r * min(1, h / .55), y0 + y * h / .78) for r, y in P]
    g.lathe(mat, w.xz(s, d), [P[0], P[4], P[6], P[-1]] if lmlib.GROB else P, 5 if lmlib.GROB else 8, **KP)


def dockenbruest(g, w, s, b, t, y, h, mat=WE, n=7, dick=.18):
    """Brüstung mit Docken auf dem Erker, drei Seiten"""
    L = Wand([w.xz(s - b / 2, 0), w.xz(s - b / 2, t), w.xz(s + b / 2, t), w.xz(s + b / 2, 0)])
    if lmlib.FLACH:
        zugleiste(g, mat, L, 0, L.L, 0, [(0, y), (0, y + h)], False, **KP)
        return
    for y0, y1, e in ((y, y + h * .16, 0), (y + h * .84, y + h, .03)):
        zugleiste(g, mat, L, .01, L.L - .01, 0, [(-dick, y0), (e, y0), (e, y1), (-dick, y1), (-dick, y0)], False, **KP)
    c = (float(L.c[1]), float(L.c[2]))
    for x in c:
        X, Z = w.xz(s - b / 2 + .13 if x == c[0] else s + b / 2 - .13, t - .12)
        g.lathe(mat, (X, Z), [(.20, y), (.20, y + h + .01), (0, y + h + .02)], 4, **KP)
    for i in range(n):
        docke(g, w, s - b / 2 + .30 + (b - .60) * (i + .5) / n, t - dick / 2, y + h * .15, h * .70, mat)
    m = max(1, int((t - .3) / .32))
    for q in (-1, 1):
        for i in range(m):
            docke(g, w, s + q * (b / 2 - dick / 2), .08 + (t - .34) * (i + .5) / m, y + h * .15, h * .70, mat)
    g.poly('Zink', [_r(w, a, y + .02, d) for a, d in ((s - b / 2 + .05, 0), (s + b / 2 - .05, 0), (s + b / 2 - .05, t - .05), (s - b / 2 + .05, t - .05))], n=(0, 1, 0), **N0)


def erkerplatte(g, w, s, b, t, y0, y1, aus=.35, mat=WE):
    """breite, nach unten in Stufen einlaufende Platte unter dem Erker"""
    P = [w.xz(s - b / 2, -.02), w.xz(s - b / 2, t), w.xz(s + b / 2, t), w.xz(s + b / 2, -.02)]
    h = y1 - y0
    g.sweep(mat, P, [(-t * .62, y0), (-t * .30, y0 + h * .10), (-t * .12, y0 + h * .34), (0, y0 + h * .44), (.02, y0 + h * .50), (aus * .55, y0 + h * .62), (aus * .80, y0 + h * .74), (aus, y0 + h * .80), (aus, y0 + h * .94), (0, y1)], caps=False, **KG)
    q = [w.xz(s - b / 2 + t * .62, 0), w.xz(s - b / 2 + t * .62, t * .38), w.xz(s + b / 2 - t * .62, t * .38), w.xz(s + b / 2 - t * .62, 0)]
    g.poly(mat, [(x, y0, z) for x, z in q], n=(0, -1, 0), **KG)
