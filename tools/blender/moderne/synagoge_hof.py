"""Hof zwischen Synagoge und Gemeindehaus: Belag, Mauern zu Hasenberg und Straßenbahn, Treppenanlage mit Tor, Geländer.

Mauerlinien aus der Karte, Höhen aus Fotos: zur Straßenbahn sechs Schichten über dem Hof, zum Hasenberg eine Schicht mit Geländer. Die
Mauern schließen bündig an die Synagoge an, deshalb folgt jede Schicht am nördlichen Ende der Drehung des Baukörpers. Koordinaten sind
Spielkoordinaten ab dem Nullpunkt in INFO. Angenommen: Mauerdicke 50 cm, Podesthöhe, Belag der Streifen an der Straße.
"""
from synlib import *
from akademielib import schrift

L = Lage(1155.0, -192.0)
INFO = dict(file='synagoge_hof.glb', **L.info, ao_weite=2.5, teilhoehe=6.0, notes='Mauerlinien nach Karte, Höhen nach Fotos')

DICK = .50
O_SUED = (1163.85, -167.47)                                            # Mauer zur Straßenbahn beginnt am Gemeindehaus
W1 = [(1143.96, -196.04), (1128.23, -149.83)]                         # Mauer zum Hasenberg, südlicher Teil
RAMPE = -.58                                                           # Der Weg am Gemeindehaus fällt nach Süden auf Straßenhöhe
W2 = (1145.87, -201.94)                                                # nördlicher Teil: von hier zur Südwestecke der Synagoge
I = [(1149.16, -204.28), (1145.23, -192.73)]                           # innere Stützmauer an der Treppe
TREPPEN = [((1145.05, -195.66), (1144.19, -193.13), 10), ((1146.91, -201.39), (1148.01, -204.71), 10)]      # Fuß, Kopf, Steigungen
PODEST = -1.60
# Umriss der 1938 zerstörten alten Synagoge: Ihr Grundriss ist im Hof mit Glasscherben nachgezeichnet. Form aus dem Lageplan, Lage und
# Maßstab an zwei Linienstücken ausgerichtet, die ein Foto vom Fuß der Treppe zeigt. Was östlich der Hofmauer läge, entfällt
ALT = [(1172.66, -190.54), (1170.45, -170.61), (1149.30, -173.02), (1149.31, -174.72), (1141.53, -175.85), (1141.97, -179.67), (1144.74, -179.70),
       (1145.52, -186.94), (1142.92, -187.17), (1143.49, -191.49), (1151.50, -190.83), (1151.50, -192.10)]
RESTE = 12.4                                                              # Mauerrest der alten Synagoge: Abstand vom Gemeindehaus, aus einem Foto
MAST = (1145.9, -234.4)                                                   # Flutlichtmast am Hasenberg, Lage aus einem Foto (Fuß auf Geländehöhe)
MAST_H = 9.9
KRONE_O, KRONE_W = 6, 1                                                # Schichten über dem Hof
_feld = {}


def gelaende(x, z):
    """Gelände des Spiels, Weltkoordinaten hinein, Höhe über dem Hof heraus"""
    if 'f' not in _feld:
        try:
            import gelaende as gl
            _feld['f'] = gl.Feld(1112, -262, 1200, -130)
        except Exception:
            _feld['f'] = None
    return _feld['f'](x, z) - HOF if _feld['f'] else 0.0


def einheit(a, b):
    d = np.array(b, float) - np.array(a, float)
    return d / np.linalg.norm(d)


def quer(a, b, d, p):
    """Punkt p um d nach außen (rechts der Laufrichtung a-b, wie Wand)"""
    t = einheit(a, b)
    return (p[0] - t[1] * d, p[1] + t[0] * d)


def mauer(g, linie, unten, oben, saat, kopf=(False, False), dick=DICK, ops=(), dunkel=None, innen=()):
    """Mauer aus Formsteinen: linie(j) = (Anfang, Ende) der Außenkante je Schicht, oben als Schicht über dem Hof.
    kopf: Stirnseiten sichtbar, innen: Aussparungen nur in der Hofseite, (Mitte vom Anfang, Schicht)"""
    for j in range(unten, oben):
        a, b = linie(j)
        ln = math.dist(a, b)
        n = max(2, int(round(ln / HALB)))
        w = Wand([L.ort(*a), L.ort(*b)])
        v = Wand([w.xz(w.L, -dick), w.xz(0, -dick)])
        o = [(p / ln * n, q / ln * n) for p, q, u, h in ops if u <= j <= h]
        schicht(g, w, j, n, j % 2 == 0, o, saat, dunkel=dunkel, laenge=ln, randl=kopf[0], randr=kopf[1])
        u = [(n - q, n - p) for p, q in o]
        for s, h in innen:
            if h == j and not lmlib.FLACH:                       # ein ganzer Stein, an den Stoßfugen der Schicht ausgerichtet
                i = int(round(((ln - s) / ln * n - 1 - (j % 2)) / 2)) * 2 + (j % 2)
                u.append((i, i + 2))
                reste(g, v, i / n * ln, (i + 2) / n * ln, j * H, (j + 1) * H)
        schicht(g, v, j, n, j % 2 == 0, u, saat + 1, laenge=ln, randl=kopf[1], randr=kopf[0])
        for i, (k, s) in enumerate(((kopf[0], 0), (kopf[1], w.L))):
            if k:
                q = Wand([w.xz(0, -dick), w.xz(0)]) if i == 0 else Wand([w.xz(w.L), w.xz(w.L, -dick)])
                g.rect(q, 0, dick, j * H + .002, (j + 1) * H - .002, 0, 'SBlock', age=.36, ash=0)
        if j == oben - 1:                                        # Krone: Decksteine mit Stoßfugen
            m = max(1, n // 2) if not lmlib.GROB else max(1, n // 12)
            r = random.Random(saat)
            for i in range(m):
                p, q = w.L * i / m, w.L * (i + 1) / m
                f = 0 if lmlib.GROB else .003
                S, D = np.meshgrid([p + f, q - f], [-dick + .004, -.004], indexing='ij')
                N = np.zeros(S.shape + (3,))
                N[..., 1] = 1
                V, N = w.map(S, np.full(S.shape, (j + 1) * H - .001), D, N)
                g.grid('SBlock', V, N, np.stack([S, D], -1), age=.45 + .2 * r.random(), ash=0)
    # Physik: ein Körper je Mauer, Mitte der sichtbaren Schichten
    a, b = linie((max(unten, 0) + oben) // 2)
    w = Wand([L.ort(*a), L.ort(*b)])
    if not ops:
        g.kol([w.xz(0), w.xz(w.L), w.xz(w.L, -dick), w.xz(0, -dick)], unten * H, oben * H)


def reste(g, w, s0, s1, y0, y1):
    """Mauerwerk der alten Synagoge hinter einer Öffnung von der Größe eines Formsteins: Bruchsteine in drei Lagen"""
    d = -.075
    leibung(g, w, s0, s1, y0, y1, d, 0, 'SBlock', age=.45, ash=0)
    g.rect(w, s0, s1, y0, y1, d, 'SRest', age=.95, ash=0)
    if lmlib.GROB:
        return
    r = random.Random(1840)
    y = y0 + .006
    for hoch, teile_ in ((.225, (.9, 1.5, .9)), (.205, (.8, 1.3, 1.0)), (.135, (.8, .9, 1.2, .7))):
        s, k = s0 + .008, (s1 - s0 - .016) / sum(teile_)
        for b in teile_:
            f = .005 + .006 * r.random()
            v_ = d + .014 + .030 * r.random()
            a, e, u, o = s + f, s + b * k - f, y + f * r.random(), y + hoch - f * (.6 + r.random())
            # Buckel: Ansichtsfläche kleiner als der Stein, die Ränder brechen schräg weg
            c = .007 + .010 * r.random()
            aus = [(a, u), (e, u + .012 * r.random()), (e - .01 * r.random(), o), (a + .012 * r.random(), o - .010 * r.random())]
            ein = [(a + c, u + c), (e - c, u + c * 1.1), (e - c * 1.2, o - c), (a + c * 1.1, o - c)]
            alter = .15 + .7 * r.random()
            for i in range(4):
                m = (i + 1) % 4
                facette(g, w, [(*aus[i], d + .001), (*aus[m], d + .001), (*ein[m], v_), (*ein[i], v_)], 'SRest', alter)
            facette(g, w, [(*q, v_ + (.006 if i in (1, 3) else 0)) for i, q in enumerate(ein)], 'SRest', alter)
            s += b * k
        y += hoch + .004


def facette(g, w, P, mat, alter):
    """Viereck aus Punkten im Wandraum (s, y, d), gegen den Uhrzeigersinn von außen gesehen"""
    A = [np.array([w.xz(s, d)[0], y, w.xz(s, d)[1]]) for s, y, d in P]
    n = np.cross(A[2] - A[0], A[3] - A[1])
    n /= np.linalg.norm(n)
    V = np.array([[A[0], A[3]], [A[1], A[2]]])
    U = np.array([[P[0][:2], P[3][:2]], [P[1][:2], P[2][:2]]], float)
    aussen = np.array([w.xz(P[0][0], 1)[0] - w.xz(P[0][0], 0)[0], 0, w.xz(P[0][0], 1)[1] - w.xz(P[0][0], 0)[1]])
    if n @ aussen < 0:
        raise ValueError('Umlaufsinn')
    g.grid(mat, V, np.broadcast_to(n, V.shape), U, age=alter, ash=0)


def umriss_alt(g):
    """Schmale Fuge aus Glasscherben, bündig im Belag"""
    if lmlib.GROB:
        return
    e0, e1 = linie_ost(0)
    e = einheit(e0, e1)
    nach = np.array([-e[1], e[0]])                                      # nach Osten
    tief = lambda p: (np.array(p) - e0) @ nach + DICK + .02              # über null: in oder hinter der Mauer
    for a, b in zip(ALT, ALT[1:] + ALT[:1]):
        a, b = np.array(a), np.array(b)
        ta, tb = tief(a), tief(b)
        if ta > 0 and tb > 0:
            continue
        if ta > 0:
            a = b + (a - b) * (tb / (tb - ta))
        elif tb > 0:
            b = a + (b - a) * (ta / (ta - tb))
        t = einheit(a, b)
        a, b = a - t * .025, b + t * .025
        P = [L.ort(*x) for x in (quer(a, b, .025, a), quer(a, b, .025, b), quer(a, b, -.025, b), quer(a, b, -.025, a))]
        patch(g, 'SScherben', *P, .006, max(1, int(np.linalg.norm(b - a) / 1.5)), 1, age=.4, ash=0)


def mast(g):
    """Flutlichtmast: Stahlrohr mit Querholm und drei Strahlern, die auf die Westseite der Synagoge blicken"""
    x, z = L.ort(*MAST)
    y0 = gelaende(*MAST)
    k = y0 + MAST_H
    g.tube('MStahl', [(x, y0 - .1, z), (x, y0 + 3.2, z), (x, k, z)], [.075, .070, .045], 10, **N0)
    if lmlib.GROB:
        return
    g.lathe('MStahl', (x, z), [(.14, y0 - .05), (.14, y0 + .03), (.085, y0 + .05)], 12, **N0)
    m = np.array(L.ort(*MITTE)) - (x, z)
    m /= np.linalg.norm(m)
    q = np.array([-m[1], m[0]])
    w = Wand([(x + q[0] * .75, z + q[1] * .75), (x - q[0] * .75, z - q[1] * .75)])
    if (np.array(w.xz(.75, 1)) - (x, z)) @ m < 0:                       # Vorderseite zur Synagoge
        w = Wand([(x - q[0] * .75, z - q[1] * .75), (x + q[0] * .75, z + q[1] * .75)])
    g.box(w, 0, 1.5, k - .04, k + .04, -.04, .04, 'MStahl', faces='flrtb', **N0)
    g.rect(Wand([w.xz(1.5, -.04), w.xz(0, -.04)]), 0, 1.5, k - .04, k + .04, 0, 'MStahl', **N0)
    for s, b, h in ((.20, .30, .26), (.75, .44, .40), (1.28, .30, .26)):
        g.box(w, s - b / 2, s + b / 2, k + .07, k + .07 + h, -.13, .10, 'SPortal', faces='lrtb', **N0)
        g.rect(Wand([w.xz(s + b / 2, -.13), w.xz(s - b / 2, -.13)]), 0, b, k + .07, k + .07 + h, 0, 'SPortal', **N0)
        g.rect(w, s - b / 2, s + b / 2, k + .07, k + .07 + h, .085, 'SPortal', **N0)
        g.rect(w, s - b / 2 + .02, s + b / 2 - .02, k + .09, k + .05 + h, .088, 'SFlutlicht', **N0)
        g.box(w, s - .02, s + .02, k + .03, k + .08, -.03, .03, 'MStahl', faces='flr', **N0)


def gelaender_(g, a, b, d, y, felder, hoch=.46):
    """Flachstahlholm auf Vierkantpfosten, auf der Mauerkrone"""
    w = Wand([L.ort(*a), L.ort(*b)])
    if lmlib.FLACH:
        return
    g.box(w, 0, w.L, y + hoch - .035, y + hoch, d - .035, d + .035, 'SGelaender', faces='flrtb', **N0)
    if lmlib.GROB:
        return
    n = max(1, int(round(w.L / felder)))
    for i in range(n + 1):
        s = min(max(w.L * i / n, .05), w.L - .05)
        g.box(w, s - .022, s + .022, y, y + hoch - .035, d - .03, d + .03, 'SGelaender', faces='flr', **N0)
        for q in (d - .06, d + .03):
            g.box(w, s - .05, s + .05, y, y + .008, q, q + .03, 'SGelaender', faces='flrt', **N0)
        g.rect(Wand([w.xz(s + .022, d - .03), w.xz(s - .022, d - .03)]), 0, .044, y, y + hoch - .035, 0, 'SGelaender', **N0)


# ---------------------------------------------------------------- Umriss des Hofs
def linie_ost(j):
    """Mauer zur Straßenbahn: Außenkante bis zur Südostecke der Synagoge in dieser Schicht"""
    return (O_SUED, ecken_welt(max(UNTEN, min(OBEN, j)))[1])


def linie_west(j):
    return (ecken_welt(max(UNTEN, min(OBEN, j)))[0], W2)


def schnitt(p, q, a, b):
    """Schnittpunkt der Geraden pq und ab"""
    d, e, f = np.subtract(q, p), np.subtract(b, a), np.subtract(a, p)
    t = (f[0] * e[1] - f[1] * e[0]) / (d[0] * e[1] - d[1] * e[0])
    return tuple(np.add(p, d * t))


def belag(g):
    t = np.array([math.cos(math.radians(HAUS_GRAD)), math.sin(math.radians(HAUS_GRAD))])
    zeile = lambda p, a, b: schnitt(p, np.add(p, t), a, b)                 # quer durch den Hof in Richtung des Gemeindehauses
    sw, so, no, nw = (L_HAUS.welt(*p) for p in ((-HX / 2, HZ / 2), (HX / 2, HZ / 2), (HX / 2, -HZ / 2), (-HX / 2, -HZ / 2)))
    e0, e1 = linie_ost(0)
    s_sw, s_so, _, _ = ecken_welt(0)
    k1, k2 = TREPPEN[0][1], TREPPEN[1][1]                              # Köpfe der Treppen
    w_n = zeile(nw, W1[0], W1[1])
    w_t = zeile(k1, W1[0], W1[1])
    i_t = zeile(k1, *I)
    i_n = zeile(k2, *I)
    o_t, o_n = zeile(k1, e0, e1), zeile(k2, e0, e1)
    w_2 = zeile(k2, *linie_west(0))
    alt = dict(age=.32, ash=0)
    F = [
        (W1[1], sw, nw, w_n, 3, 18),                                  # Weg westlich des Gemeindehauses
        (L_HAUS.welt(-HX / 2 + .3, -HZ / 2 + GT), L_HAUS.welt(HX / 2 - .3, -HZ / 2 + GT), L_HAUS.welt(HX / 2 - .3, -HZ / 2), L_HAUS.welt(-HX / 2 + .3, -HZ / 2), 18, 3),
        (w_n, e0, o_t, w_t, 22, 14),
        (i_t, o_t, o_n, i_n, 18, 8),
        (w_2, o_n, s_so, s_sw, 18, 10),
    ]
    for i, (a, b, c, d, nu, nv) in enumerate(F):
        P = [L.ort(*p) for p in (a, b, c, d)]
        if i == 0:                                                     # Rampe: vom Hof auf drei Metern Länge ausgerundet
            A, D = np.array(P[0]), np.array(P[3])
            e = (D - A) / np.linalg.norm(D - A)
            ln = np.linalg.norm(D - A)

            def hoehen(X, Z):
                t = np.clip(((X - A[0]) * e[0] + (Z - A[1]) * e[1]) / ln, 0, 1)
                return RAMPE * (1 - t)
            patch(g, 'SHof', *P, 0, nu, nv, hoehen=hoehen, rand=.012, **alt)
            Y = (RAMPE, RAMPE, 0.0, 0.0)
            g.col += [(P[k][0], Y[k], P[k][1]) for k in (0, 1, 2, 0, 2, 3)]
            continue
        patch(g, 'SHof', *P, 0.0, nu, nv, rand=.012, **alt)
        g.boden(P, 0.0)
    return F


def treppe_(g, fuss, kopf, n, west):
    """Blockstufen zwischen Außenmauer und Stützmauer. west: Linie der Außenmauer"""
    a, b = np.array(fuss), np.array(kopf)
    t = einheit(a, b)
    ln = np.linalg.norm(b - a)
    h, tr = -PODEST / n, ln / (n - 1)
    q = np.array([math.cos(math.radians(HAUS_GRAD)), math.sin(math.radians(HAUS_GRAD))])

    def rand(p):
        return L.ort(*schnitt(p, p + q, *west)), L.ort(*schnitt(p, p + q, *I))
    for i in range(n):
        p0 = a + t * tr * i
        p1 = a + t * (tr * (i + 1) if i < n - 1 else tr * i + .30)
        y0, y1 = PODEST + h * i, PODEST + h * (i + 1)
        l0, r0 = rand(p0)
        l1, r1 = rand(p1)
        w = Wand([l0, r0])
        aus = np.array(L.ort(*(p0 - t))) - np.array(L.ort(*p0))
        if w.n[0] @ aus < 0:
            w = Wand([r0, l0])
        if lmlib.FLACH:
            continue
        if lmlib.GROB:
            g.rect(w, 0, w.L, y0, y1, 0, 'STreppe', age=.4, ash=0)
        else:
            g.sweep('STreppe', [(0, 0), (w.L, 0)], [(-.01, y0), (0, y0), (0, y1 - .008), (-.008, y1)], w=w, smooth=False, age=.42, ash=0)
        if i < n - 1:
            l0_, r0_ = (np.array(l0), np.array(r0)) if lmlib.GROB else (np.array(l0) - aus * .008, np.array(r0) - aus * .008)
            patch(g, 'STreppe', l0_, r0_, r1, l1, y1, 5, 1, age=.30, ash=0)
    l0, r0 = rand(a - t * .02)
    l1, r1 = rand(b)
    for tri in ((l0, r0, r1), (l0, r1, l1)):
        g.col += [(p[0], PODEST if p in (l0, r0) else 0.0, p[1]) for p in tri]
    # Handlauf an der Stützmauer
    if not lmlib.GROB:
        o = quer(I[0], I[1], .10, (0, 0))
        F, K = schnitt(a, a + q, *I), schnitt(b, b + q, *I)
        o = (-q[0] * .10, -q[1] * .10)
        A, B = L.ort(F[0] + o[0], F[1] + o[1]), L.ort(K[0] + o[0], K[1] + o[1])
        g.tube('SGelaender', [(A[0], PODEST + .95, A[1]), (B[0], .95, B[1]), (B[0] + (B[0] - A[0]) * .12, .95, B[1] + (B[1] - A[1]) * .12)], .021, 8, **N0)
        for f in (.08, .5, .92):
            x, z = A[0] + (B[0] - A[0]) * f, A[1] + (B[1] - A[1]) * f
            y = PODEST + .95 - PODEST * f
            g.tube('SGelaender', [(x, y - .03, z), (x + q[0] * .10, y - .06, z + q[1] * .10)], .008, 5, **N0)


def tor(g, a, b, y0, hoch=1.55, luft=.08):
    """Stabgittertor in einem Flachstahlrahmen"""
    w = Wand([L.ort(*a), L.ort(*b)])
    if lmlib.GROB:
        return
    p, q = .06, w.L - .06
    for u, v, y, z in ((p, p + .045, y0 + luft, y0 + hoch), (q - .045, q, y0 + luft, y0 + hoch), (p, q, y0 + luft, y0 + luft + .045), (p, q, y0 + hoch - .045, y0 + hoch)):
        g.box(w, u, v, y, z, -.02, .02, 'SGelaender', faces='flrtb', **N0)
        g.rect(Wand([w.xz(v, -.02), w.xz(u, -.02)]), 0, v - u, y, z, 0, 'SGelaender', **N0)
    vor, g.grp = g.grp, 'nah'
    n = int((q - p) / .115)
    for i in range(1, n):
        s = p + (q - p) * i / n
        g.tube('SGelaender', [(*(lambda c: (c[0], y0 + luft + .03, c[1]))(w.xz(s)),), (*(lambda c: (c[0], y0 + hoch - .03, c[1]))(w.xz(s)),)], .008, 5, **N0)
    g.grp = vor


def bau():
    g = Geo()
    nass = lambda s, j: .16 if j <= -2 else .08 if j == -1 else 0
    # Mauer zur Straßenbahn: außen liegt die Straße bis zu 1,7 m über dem Hof
    mauer(g, linie_ost, -2, KRONE_O, 31, innen=[(RESTE, 2)])
    mauer(g, linie_west, -5, KRONE_W, 33, kopf=(False, True), dunkel=nass)
    mauer(g, lambda j: (W1[0], W1[1]), -4, KRONE_W, 35, kopf=(True, True), dunkel=nass)
    # Stützmauer: die Sichtseite blickt zur Treppe, dahinter liegt der Hof
    i0, i1 = I
    t = einheit(i1, i0)
    tuer = (4.0, 5.05, -3, -1)
    mauer(g, lambda j: (i0, i1), -4, KRONE_W, 39, kopf=(True, True), ops=[tuer], dunkel=nass)
    w = Wand([L.ort(*i0), L.ort(*i1)])
    g.kol([w.xz(0), w.xz(w.L), w.xz(w.L, -DICK), w.xz(0, -DICK)], -2.4, KRONE_W * H)
    g.rect(w, tuer[0], tuer[1], -1.8, 0, -.09, 'STuer', **N0)
    if not lmlib.GROB:
        schrift(g, w, w.L - 1.84, .245, .10, 'GEMEINDEHAUS', .003, 'SPortal', dick=.15, spat=.14)     # Wegweiser an der Treppe, nach Foto
    if not lmlib.GROB:
        leibung(g, w, tuer[0], tuer[1], -1.8, 0, -.09, 0, 'SBlock', 'lrt', age=.5, ash=0)
        g.box(w, tuer[0] + .10, tuer[0] + .22, -.62, -.59, -.09, -.02, 'MStahl', faces='flrtb', **N0)
        g.box(w, tuer[0] + .10, tuer[0] + .14, -.72, -.55, -.09, -.08, 'MStahl', faces='flrtb', **N0)
        g.rect(Wand([w.xz(tuer[1], -DICK), w.xz(tuer[0], -DICK)]), 0, tuer[1] - tuer[0], -1.8, 0, .0, 'SBlock', age=.4, ash=0)
    # Podest auf Straßenhöhe und die beiden Läufe
    q = np.array([math.cos(math.radians(HAUS_GRAD)), math.sin(math.radians(HAUS_GRAD))])
    f1, f2 = np.array(TREPPEN[0][0]), np.array(TREPPEN[1][0])
    aussen = (W1[0], W2)
    a, b = schnitt(f1, f1 + q, *I), schnitt(f2, f2 + q, *I)
    c, d = schnitt(f2, f2 + q, *aussen), schnitt(f1, f1 + q, *aussen)
    P = [L.ort(*p) for p in (d, a, b, c)]
    patch(g, 'SPlatten', *P, PODEST, 4, 6, rand=.05, age=.35, ash=1)
    g.boden(P, PODEST)
    treppe_(g, *TREPPEN[0], (W1[0], W1[1]))
    treppe_(g, *TREPPEN[1], linie_west(0))
    # Tore: im Norden geschlossen, im Süden offen an der Stützmauer
    n0 = f2 + einheit(*TREPPEN[1][:2]) * -.10
    tor(g, quer(W1[0], W2, .0, schnitt(n0, n0 + q, W1[0], W2)), schnitt(n0, n0 + q, *I), PODEST)
    s0 = np.array(schnitt(f1, f1 + q, *I)) - q * .07
    tor(g, tuple(s0 + t * 2.0), tuple(s0), PODEST)
    belag(g)
    umriss_alt(g)
    mast(g)
    # Geländer: auf der Stützmauer und auf den Mauern zum Hasenberg
    y = KRONE_W * H
    gelaender_(g, I[0], I[1], -.30, y, 1.9)
    gelaender_(g, *linie_west(0), -.25, y, 1.9)
    gelaender_(g, W1[0], W1[1], -.25, y, 1.9)
    # Streifen aus Platten außen an der hohen Mauer: Er folgt der Straße und deckt den Geländesprung an der Mauer ab. Das Spiel senkt
    # das Gelände bis 0,72 m neben der Mauer (moderne.gd, SYN_HOF), mit der Rasterweite reicht die Böschung bis 1,95 m
    if not lmlib.FLACH:
        a, b = linie_ost(2)
        a = tuple(np.array(a) - einheit(a, b) * 1.6)
        no = ecken_welt(2)[2]
        for p, r, n in ((a, b, 40), (b, no, 20)):
            w1, w2 = quer(p, r, 2.0, p), quer(p, r, 2.0, r)
            p_, r_ = quer(p, r, -.2, p), quer(p, r, -.2, r)
            K = [L.ort(*x) for x in (w1, w2, r_, p_)]
            aus, ein = np.array(K[0]), np.array(K[1])

            def hoehen(X, Z, aus=aus, ein=ein):
                d = ein - aus
                u = np.clip(((X - aus[0]) * d[0] + (Z - aus[1]) * d[1]) / (d @ d), 0, 1)
                return np.vectorize(lambda f: gelaende(*(L.welt(*(aus + d * f)))) + .025)(u)
            patch(g, 'SPlatten', *K, 0, n, 2, hoehen=hoehen, age=.3, ash=1)
            for i in range(n // 4):                                    # begehbar, das Gelände darunter liegt tiefer
                q = [aus + (ein - aus) * f / (n // 4) for f in (i, i + 1)]
                h = [float(hoehen(*np.array(c).reshape(2, 1))[0]) for c in q]
                v = [q[0] + np.array(K[3]) - aus, q[1] + np.array(K[2]) - ein]
                E = [(q[0], h[0]), (q[1], h[1]), (v[1], h[1]), (v[0], h[0])]
                g.col += [(E[k][0][0], E[k][1], E[k][0][1]) for k in (0, 1, 2, 0, 2, 3)]
    return g


def strahler():
    # zwei Mastleuchten der Straße reichen nicht in den Hof: niedrige Leuchten an der Mauer, angenommen
    a, b = linie_ost(1)
    t = einheit(a, b)
    out = []
    for s in (6, 14, 22, 30, 38):
        p = np.array(a) + t * s
        x, z = L.ort(*quer(a, b, -.62, p))
        out.append(((x, .45, z), 45.0))
    return out
