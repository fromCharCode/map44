"""Annenkirche, Schiff: geschwungene Langseiten mit Portalen, Turmschultern, Mansarddach mit Gauben und Schornsteinen."""
from annenlib import *

INFO = info("annen_schiff.glb", "Annenkirche, Kirchenschiff mit Langseiten, Turmschultern und Dach. Maße aus fünf Fotokameras von 2014 bis 2026; südlicher Schornstein nur aus einem Foto.")
PB, PY = 1.95, 6.02                                         # lichte Breite und Kämpfer der Seitenportale


def seite(g, q):
    """eine Langseite; q = +1 Südosten (Portal C), -1 Nordwesten (Portal E)"""
    n = 'S' if q > 0 else 'N'
    N = {'aussen': [(n + ('1' if q > 0 else '5'), -12.05), (n + ('5' if q > 0 else '1'), 12.05)], 'welle': [(n + 'B', -5.75), (n + 'A', 5.75)]}
    al = dunkel(n)
    for k, (nm, x) in enumerate(N['aussen'] + N['welle']):
        w, c = U.wand(nm), U.s(nm, x)
        if k < 2:
            a, b = sorted((U.s(nm, math.copysign(9.60, x)), U.s(nm, math.copysign(14.55, x))))
        else:
            a, b = 0.0, w.L
        fries(g, nm, 0.0, w.L, [c], seed=20 + k + 40 * (q > 0))
        feldwand(g, nm, a, b, [c], [c])
        oberfenster(g, w, c, al)
        unterfenster(g, w, c, al - .06)
    w, c = U.wand(n + 'M'), U.wand(n + 'M').L / 2
    fries(g, n + 'M', 0.0, w.L, [c], seed=33 + 40 * (q > 0))
    feldwand(g, n + 'M', c - 2.40, c + 2.40, [], [c], extra=[(c, 2.86, SOK - .02, 8.0)])
    oberfenster(g, w, c, al, bank=True)
    portal(g, w, c, 'C' if q > 0 else 'E', al - .12)
    # Zahnschnitt nur am Mittelfeld, er läuft um die beiden Pilaster herum
    P = U.zug((n + 'M', 0.0), (n + 'M', w.L), BLOCK)
    modillons(g, P, FR + .18, FR + .32, .12, .22, step=.21, br=.12, alt=al + .1, rand=.05)
    for x in (-7.86, 7.86):
        nm = n + ('A' if x > 0 else 'B')
        fallrohr(g, U.wand(nm), U.s(nm, x))


def schulter(g, q):
    """Stirnseite neben dem Turm mit Fenster und Seitentür (B im Süden, F im Norden)"""
    nm = 'OSS' if q > 0 else 'OSN'
    w, c = U.wand(nm), U.s(nm, q * 7.73)
    al = dunkel(nm)
    fries(g, nm, 0.0, w.L, [c], seed=60 + q)
    a, b = sorted((U.s(nm, q * 5.75), U.s(nm, q * 9.98)))
    feldwand(g, nm, a, b, [c], [c], ry=(SOK - .02, 7.15), oy=(10.42, 14.98))
    oberfenster(g, w, c, al, y0=10.75, unten=.34)
    seitentuer(g, w, c, 'B' if q > 0 else 'F', al - .06)
    fallrohr(g, w, U.s(nm, q * 6.02), d=.16)
    nt = 'TS' if q > 0 else 'TN'
    fries(g, nt, 0.0, U.wand(nt).L, seed=64 + q)
    feldwand(g, nt, *sorted((U.s(nt, 17.16), U.s(nt, 17.6))))   # Streifen zwischen Eckpilaster und Turmschaft


def seitentuer(g, w, s, text, alt):
    """Seitentür: ein gemeinsames Gewände fasst Tür, Relieffeld mit Kopf und Bogenfenster zusammen"""
    K = dict(age=alt, ash=0)
    yb = 2.85
    o = Op(s, 1.56, yb, 7.15, 'arch', n=16)
    F = [(.42, 0), (.42, .10), (.37, .13), (.31, .13), (.27, .08), (.12, .075), (.08, .11), (0, .11)]
    g.fenster(w, o, .46, frame=F, glas=None, holz=None, **K)
    g.box(w, s - 1.24, s - .76, FUSS, 3.45, 0, .16, faces='flrt', **K)
    g.box(w, s + .76, s + 1.24, FUSS, 3.45, 0, .16, faces='flrt', **K)
    g.sweep('Stone', [(s - .40, 7.15 + 1.04), (s - .40, 7.15 + 1.28), (s + .40, 7.15 + 1.28), (s + .40, 7.15 + 1.04)], [(0, 0), (0, .10), (-.10, .11), (-.12, 0)], w=w, plane='v', **K)
    ol = Op(s, 1.56, 6.42, 7.15, 'arch', n=16)
    r0, g.raum = g.raum, FOYER
    x = ol.ss()
    g.between(w, x, np.full_like(x, 6.42), ol.hi(x), -.44, 'GlasHaus', age=0, ash=0)
    g.raum = r0
    if not lmlib.FLACH:
        g.sweep(HOLZ, ol.contour(), [(0, .06), (-.07, .06), (-.07, 0)], w=w, plane='v', base=-.42, **N0)
        holzteilung(g, w, ol, -.42, 3, 1)
    g.box(w, s - .78, s + .78, 6.22, 6.42, -.46, .02, age=alt - .25, ash=0)
    g.box(w, s - .78, s + .78, 5.18, 6.22, -.46, -.20, age=alt - .3, ash=0)
    g.sweep('Stone', [(s - .66, 5.34), (s - .66, 6.12), (s + .66, 6.12), (s + .66, 5.34)], [(.07, -.20), (.05, -.16), (.0, -.165), (0, -.20)], w=w, plane='v', closed=True, age=alt - .3, ash=0)
    X, Z = w.xz(s, -.21)
    if not lmlib.GROB:
        g.fig('ak_kopf', X, 5.38, Z, w.yaw(s), 1.0)
    tuer(g, w, s, 1.56, yb, 5.20, -.42, 2, 3, 'NstTuerBraun')
    g.box(w, s - .78, s + .78, 2.5, yb, -.46, .34, age=alt + .1, ash=0)
    for q in (-1, 1):
        buchstabe(g, w, s + q * 1.42, 5.62, text)


# ---------------------------------------------------------------- Seitenportale
def schweif(s, b=2.10, y0=8.10, bk=1.24, yk=8.76, top=9.26, n=9):
    """Oberkante der Verdachung: beidseits hochschwingende Kehle, darüber ein flacher Bogen"""
    li = [(-b, y0), (-b + .10, y0 + .015)]
    for t in np.linspace(.12, 1, n):
        a = t * math.radians(76)
        li.append((-b + .10 + (b - bk - .10) * math.sin(a) / math.sin(math.radians(76)), y0 + .015 + (yk - y0 - .015) * (1 - math.cos(a)) / (1 - math.cos(math.radians(76)))))
    r = (bk ** 2 + (top - yk - .07) ** 2) / (2 * (top - yk - .07))
    mi = [(x, top - r + math.sqrt(r * r - x * x)) for x in np.linspace(-bk - .02, bk + .02, 2 * n + 1)]
    return [(s + x, y) for x, y in li + mi + [(-x, y) for x, y in li[::-1]]]


def portal(g, w, s, text, alt):
    """rundbogiges Seitenportal mit geschweifter Verdachung und Reliefkartusche, innen Eichentür, davor das blaue Schmiedegitter"""
    K = dict(age=alt, ash=0)
    yb = 2.90
    o = Op(s, PB, yb, PY, 'arch', n=20)
    F = [(.52, .06), (.52, .17), (.46, .21), (.40, .21), (.36, .15), (.27, .135), (.23, .18), (.17, .19), (.12, .12), (.03, .11), (0, .08)]
    g.fenster(w, o, .92, frame=F, glas=None, holz=None, **K)
    for q in (-1, 1):
        a, b = sorted((s + q * (PB / 2 - .01), s + q * 1.53))
        g.box(w, a, b, FUSS, 3.42, -.2, .26, faces='flrt', c=.02, age=alt + .1, ash=0)
        a, b = sorted((s + q * 1.44, s + q * 1.56))
        g.box(w, a, b, FUSS, 5.95, 0, .06, faces='flr', age=alt - .05, ash=0)
    # Steinfeld hinter dem Relief
    P = schweif(s)
    px, py = np.array(P).T
    li = Op(s, PB + .80, PY, PY, 'arch', n=22)
    x = np.concatenate([[s - 1.56], li.ss(), [s + 1.56]])
    lo = np.where(np.abs(x - s) < PB / 2 + .40 - 1e-6, li.hi(np.clip(x, li.a, li.b)), 5.95)
    g.between(w, x, lo, np.interp(x, px, py) - .22, .06, age=alt - .16, ash=0)
    for q in (-1, 1):
        W = Wand([w.xz(s + q * 1.56, 0), w.xz(s + q * 1.56, .06)][::1 if q < 0 else -1])
        g.rect(W, 0, .06, 5.95, 8.0, 0, age=alt, ash=0)
    prof = [(0, 0), (0, .60), (-.05, .61), (-.09, .57), (-.12, .52), (-.18, .50), (-.24, .44), (-.30, .33), (-.33, .30), (-.36, .22), (-.42, .18), (-.47, .11), (-.50, .06)]
    g.sweep('Stone', P, prof, w=w, plane='v', caps=True, age=alt + .06, ash=0)
    g.sweep(RINNE, P, [(.015, 0), (.015, .63), (-.015, .635)], w=w, plane='v', age=.7, ash=0)
    if not lmlib.FLACH:
        X, Z = w.xz(s, .05)
        g.fig('ak_relief_' + text.lower(), X, 6.90, Z, w.yaw(s), 1.0)
    # Tür
    zz = -.86
    tuer(g, w, s, PB, yb, 5.42, zz, 2, 3, 'NstTuerBraun')
    g.box(w, s - PB / 2, s + PB / 2, 5.42, 5.66, zz, zz + .13, 'NstTuerBraun', faces='ftb', **N0)
    ol = Op(s, PB, 5.66, PY, 'arch', n=20)
    r0, g.raum = g.raum, FOYER
    x = ol.ss()
    g.between(w, x, np.full_like(x, 5.66), ol.hi(x), zz + .02, 'GlasHaus', age=0, ash=0)
    g.raum = r0
    g.sweep('NstTuerBraun', ol.contour(), [(0, .08), (-.09, .08), (-.09, 0)], w=w, plane='v', base=zz + .02, **N0)
    for e in (-.5, 0, .5):
        g.box(w, s + e - .025, s + e + .025, 5.66, float(ol.hi(s + e)), zz, zz + (.07 if e else .10), 'NstTuerBraun', faces='flr', **N0)
    g.box(w, s - PB / 2, s + PB / 2, 6.12, 6.17, zz, zz + .07, 'NstTuerBraun', faces='ftb', **N0)
    g.box(w, s - PB / 2 - .1, s + PB / 2 + .1, 2.55, yb, -.92, .36, age=alt + .12, ash=0)
    if lmlib.GROB:
        return
    X, Z = w.xz(s, -.45)
    g.lathe('Eisen', (X, Z), [(.0, 6.62), (.06, 6.62), (.065, 6.66), (.065, 6.97)], 9, **N0)
    ziergitter(g, w, s, -.02, yb + .05)
    for q in (-1, 1):
        buchstabe(g, w, s + q * 1.80, 5.42, text)


# ---------------------------------------------------------------- Dach
def _netz(g, mat, V, alt, oben=True, mitte=None):
    """gekrümmte Dachfläche [Spalte, Zeile]: Normalen und Ziegelraster aus der Fläche selbst"""
    V = np.asarray(V, float)
    a, b = np.gradient(V, axis=0), np.gradient(V, axis=1)
    N = np.cross(b, a)
    L = np.linalg.norm(N, axis=-1, keepdims=True)
    N = np.where(L > 1e-6, N / np.maximum(L, 1e-9), 0)
    for j in range(V.shape[1] - 1, 0, -1):                    # am Zusammenlauf der Spalten gilt die Normale der Zeile darunter
        weg = L[:, j, 0] < 1e-3
        N[weg, j] = N[weg, j - 1]
    N = np.where((N[..., 1:2] < 0), -N, N)
    m = V.shape[0] // 2 if mitte is None else mitte
    u = np.cumsum(np.concatenate([np.zeros((1, V.shape[1])), np.linalg.norm(np.diff(V, axis=0), axis=-1)]), 0)
    u = u - u[m:m + 1]
    v = np.cumsum(np.concatenate([np.zeros((V.shape[0], 1)), np.linalg.norm(np.diff(V, axis=1), axis=-1)], 1), 1)
    v = np.broadcast_to(v[m:m + 1], v.shape)
    g.grid(mat, V, N, np.stack([u, v], -1), age=alt, ash=1)


def zeilen():
    n = 4 if lmlib.FLACH else 7 if lmlib.GROB else 14
    y = np.linspace(_PR0, KNY, n)
    return y


_PR0 = 18.08


def spalten(a, b, weite):
    k = 4.0 if lmlib.FLACH else 1.6 if lmlib.GROB else 1.0
    n = max(2, int(math.ceil(abs(b - a) / (weite * k))))
    return np.linspace(a, b, n + (n % 2) + 1)


def dach(g):
    Y = zeilen()
    XE, W = HX + UEB, west_traufe()
    XW = W[0][0]
    for q in (1, -1):                                       # Langseiten
        X = np.unique(np.concatenate([spalten(XW, XE, .62)]))
        V = [[(x + ((KNO if x > 0 else -KNW) / abs(XE if x > 0 else XW) - 1) * x * dach_h(y), y, q * dach_z(x, y)) for y in Y] for x in X]
        _netz(g, 'Biber', V, .30 if q > 0 else .38)
    Z = spalten(-traufe(17), traufe(17), .7)                # Turmseite
    _netz(g, 'Biber', [[(XE + (KNO - XE) * dach_h(y), y, z * (1 + (KNZ / traufe(17) - 1) * dach_h(y))) for y in Y] for z in Z], .36)
    # über dem Chor: beiderseits des Segmentgiebels bis zur Traufe, dahinter erst ab der Giebeloberkante
    w = np.array(W)
    t = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(w, axis=0).T))])
    tt = spalten(0, t[-1], .6)
    P = np.stack([np.interp(tt, t, w[:, 0]), np.interp(tt, t, w[:, 1])], 1)
    ze = traufe(17)

    def ort(p, y):
        h = dach_h(y)
        k = (west_knick(p[1] * KNZ / ze), p[1] * KNZ / ze)
        return (p[0] + (k[0] - p[0]) * h, y, p[1] + (k[1] - p[1]) * h)
    V = []
    for p in P:
        y0 = Y[0] if abs(p[1]) > GIB[0] else max(Y[0], giebel_oben(p[1]) - .06)
        V.append([ort(p, y) for y in np.linspace(y0, KNY, len(Y))])
    _netz(g, 'Biber', V, .32)
    # Dachknick
    zk = spalten(-KNZ, KNZ, .8)
    kn = [(KNO, KNZ), (KNO, -KNZ)] + [(west_knick(z), z) for z in zk]
    R = [(x, z) for x, z in kn]
    g.sweep('KupferBraun', R, [(-.06, KNY - .14), (.06, KNY - .12), (.10, KNY - .04), (.15, KNY + .02), (.17, KNY + .16), (.27, KNY + .24), (.30, KNY + .30), (.30, KNY + .38), (-.12, KNY + .46)], closed=True, age=.75, ash=0)
    yk = KNY + .40
    o = [(KNO + .22, KNZ + .22), (KNO + .22, -KNZ - .22)]
    K = dict(age=.55, ash=1)
    f = [(FI[0], FIRST, 0), (FI[1], FIRST, 0)]
    ww = (KNW - .22, KNZ + .22)
    for q in (1, -1):
        A, B = (ww[0], yk, q * ww[1]), (o[0][0], yk, q * o[0][1])
        flaeche(g, 'Biber', [A, B, f[1], f[0]] if q > 0 else [B, A, f[0], f[1]], **K)
    flaeche(g, 'Biber', [(o[0][0], yk, o[0][1]), (o[1][0], yk, o[1][1]), f[1], f[1]], **K)
    m = 5 if lmlib.FLACH else 7 if lmlib.GROB else 10
    V = []
    for z in zk:
        z_ = z * (KNZ + .22) / KNZ
        p = np.array([west_knick(z) - .22, yk, z_])
        V.append([p + (np.array(f[0]) - p) * t_ for t_ in np.linspace(0, 1, m)])
    _netz(g, 'Biber', V, .55)
    # Grat- und Firstziegel
    grat = lambda P, r=.12: g.tube('Biber', [tuple(np.array(p) + np.array([0, .04, 0])) for p in P], r, 7, age=.45, ash=0)
    for q in (1, -1):
        grat([(XE + (KNO - XE) * dach_h(y), y, q * (traufe(17) + (KNZ - traufe(17)) * dach_h(y))) for y in Y])
        grat([(XW + (KNW - XW) * dach_h(y), y, q * (traufe(17) + (KNZ - traufe(17)) * dach_h(y))) for y in Y])
        for A, B in (((o[0][0], yk, q * o[0][1]), f[1]), ((ww[0], yk, q * ww[1]), f[0])):
            grat([np.array(A) + (np.array(B) - np.array(A)) * t_ for t_ in np.linspace(0, 1, 6)])
    grat([np.array(f[0]) + (np.array(f[1]) - np.array(f[0])) * t_ for t_ in np.linspace(0, 1, 6)], .14)
    # Rinne, ohne den Giebelbereich
    Lx = [(x, traufe(x)) for x in spalten(XW, XE, .62)]
    nord = [(x, -z) for x, z in Lx][::-1]
    a = [p for p in W if p[1] < -GIB[0] + .1]
    b = [p for p in W if p[1] > GIB[0] - .1]
    RP = [(-.06, TR - .02), (.03, TR - .05), (.10, TR - .03), (.14, TR + .04), (.14, TR + .10), (.11, TR + .10), (.05, TR + .03), (-.02, TR + .05)]
    g.sweep(RINNE, [(XE, -5.6)] + nord[:-1] + a, RP, age=.6, ash=0)
    g.sweep(RINNE, b + Lx[1:] + [(XE, 5.6)], RP, age=.6, ash=0)
    if lmlib.GROB:
        return
    vor, g.grp = g.grp, 'nah'
    for L_ in (nord, Lx):                                    # Rinnenhalter
        for x, z in L_[1:-1:2]:
            g.tube('EisenHell', [(x, TR + .11, z - math.copysign(.10, z)), (x, TR + .12, z + math.copysign(.15, z)), (x, TR - .03, z + math.copysign(.12, z))], .012, 4, **N0)
    # Schneefang auf dem Dachknick
    Q = [np.array((x, yk, z)) for x, z in [(ww[0], ww[1]), (o[0][0], o[0][1]), (o[1][0], o[1][1]), (ww[0], -ww[1])]]
    for A, B in zip(Q[:-1], Q[1:]):
        n = int(np.linalg.norm(B - A) / 1.0)
        i = np.array([0, .10, 0]) - .14 * np.array([np.sign(A[0] + B[0]) if A[0] == B[0] else 0, 0, np.sign(A[2] + B[2]) if A[2] == B[2] else 0])
        for t_ in np.linspace(.02, .98, n + 1):
            p = A + (B - A) * t_ + i
            g.tube('Eisen', [tuple(p), tuple(p + np.array([0, .30, 0]))], .012, 4, **N0)
        for h in (.12, .28):
            g.tube('Eisen', [tuple(A + i + np.array([0, h, 0])), tuple(B + i + np.array([0, h, 0]))], .010, 4, **N0)
    g.grp = vor


def gaube(g, q, x, alt=.80):
    """stehende Gaube mit steinerner Stirn, Stichbogenfenster und Segmenthaube, Wangen aus Biberschwänzen"""
    dy = -.30 if abs(x) < 1 else -.20
    yf = 19.50 + dy
    zf = dach_z(x, yf) + .03
    W = Wand([(x - 3, zf), (x + 3, zf)]) if q > 0 else Wand([(x + 3, -zf), (x - 3, -zf)])
    s, b = 3.0, 1.15
    dz = lambda y: dach_z(x, min(y, KNY - .02)) - zf         # Lage der Dachfläche hinter der Stirn (negativ)
    K = dict(age=alt, ash=0)
    o = Op(s, 1.64, 19.90 + dy, 21.36 + dy, 'seg', .36, n=8)
    P = [(s + u, 22.46 + dy - .62 * (abs(u) / 1.29) ** 2) for u in np.linspace(-1.29, 1.29, 5 if lmlib.FLACH else 13)]
    px, py = np.array(P).T
    r0, g.raum = g.raum, DACHBODEN
    g.fenster(W, o, .20, frame=[(.15, 0), (.15, .05), (.10, .06), (.04, .03), (0, .03)], cols=3, rows=3, bar=.055, rahmen=.06, glas='GlasHaus', holz=HOLZ, **K)
    g.raum = r0
    S_ = np.linspace(s - b, s + b, 13)
    g.panel(W, s - b, s + b, yf - .25, 21.80 + dy, [o], **K)
    g.between(W, S_, np.full(13, 21.80 + dy), np.maximum(21.80 + dy, np.interp(S_, px, py) - .1), 0, **K)
    for e in (-1, 1):                                       # Pfosten mit Ohren am Fuß
        u, v = sorted((s + e * .98, s + e * 1.16))
        g.box(W, u, v, 19.86 + dy, 21.72 + dy, 0, .05, faces='flr', **K)
        u, v = sorted((s + e * .98, s + e * 1.21))
        g.box(W, u, v, 19.86 + dy, 20.25 + dy, 0, .055, faces='flrt', **K)
    g.box(W, s - b - .08, s + b + .08, 19.52 + dy, 19.86 + dy, -.05, .08, age=alt + .08, ash=0)
    g.sweep('Stone', P, [(0, 0), (0, .32), (-.05, .33), (-.09, .27), (-.15, .24), (-.21, .12), (-.26, .09), (-.29, 0)], w=W, plane='v', caps=True, age=alt + .06, ash=0)
    # Wangen und Blechhaube bis auf das Dach
    t, nn = W.at(np.array(.05))
    for e in (-1, 1):
        y = np.linspace(yf - .1, 21.95 + dy, 7)
        u = s + e * (b - .01)
        pts = [W.map(np.array(u), np.array(v), np.array(0.0)) for v in y] + [W.map(np.array(u), np.array(v), np.array(min(0, dz(v)) - .05)) for v in y[::-1]]
        n = (e * float(nn[1]), 0, -e * float(nn[0]))
        uv = [(float(p[2]), float(p[1])) for p in pts]
        g.poly('Biber', pts, uv=np.array(uv), n=n, age=.34, ash=1)
    Y2 = np.stack([py + .02, py + .06], 1)
    D2 = np.stack([np.full(len(P), .34), np.array([dz(v) - .25 for v in py])], 1)
    S2 = np.stack([px, px], 1)
    N = np.zeros(S2.shape + (3,))
    N[..., 0], N[..., 1] = (2 * .62 * (px - s) / 1.29 ** 2)[:, None], 1
    N /= np.linalg.norm(N, axis=-1, keepdims=True)
    V, N = W.map(S2, Y2, D2, N)
    g.grid(RINNE, V, N, np.stack([S2, D2], -1), age=.7, ash=0)
    if not lmlib.GROB:                                       # Untersicht der überstehenden Haube
        V, N = W.map(S2, Y2 - .05, np.minimum(D2, .0), -N * 0 + np.array([0, -1.0, 0]))
        g.grid('Stone', V, N, np.stack([S2, D2], -1), age=alt, ash=0)
    g.sweep(RINNE, P, [(.02, .30), (.02, .345), (-.03, .35)], w=W, plane='v', age=.7, ash=0)


def esse(g, x, z, y0, ya, y1):
    """kupferverkleideter Schornstein: breiter Fuß, Absatz mit Gesims, oben zwei gebogene Rohrhauben"""
    M = 'Kupfer'
    r = lambda a: [(x - a, z + a), (x + a, z + a), (x + a, z - a), (x - a, z - a)]
    ym = (y0 + ya) / 2 + .3
    g.sweep(M, r(.29), [(0, y0), (0, ym), (-.035, ym + .03), (-.04, ya - .25), (.07, ya - .16), (.10, ya - .10), (.10, ya), (-.08, ya + .05), (-.10, ya + .06), (-.10, y1), (-.29, y1 + .01)], smooth=False, closed=True, age=.35, ash=0)
    for e in (-1, 1):
        g.tube(M if lmlib.GROB else 'Eisen', [(x + e * .09, y1 - .05, z), (x + e * .10, y1 + .22, z), (x + e * .13, y1 + .34, z), (x + e * .21, y1 + .37, z), (x + e * .26, y1 + .29, z)], .080, 9, age=.5, ash=0)
    if lmlib.GROB:
        return
    vor, g.grp = g.grp, 'nah'
    for y in np.arange(y0 + 1.0, ya - .4, .95):              # Falze der Kupferbleche
        g.sweep(M, r(.29 if y < ym else .252), [(.0, y), (.010, y + .01), (.010, y + .03), (0, y + .04)], closed=True, age=.6, ash=0)
    g.grp = vor


def bau():
    g = Geo()
    luecke = [(n, U.wand(n).L / 2 - 1.53, U.wand(n).L / 2 + 1.53) for n in ('NM', 'SM')]
    luecke += [(n, U.s(n, v * 7.73) - 1.24, U.s(n, v * 7.73) + 1.24) for n, v in (('OSN', -1), ('OSS', 1))]
    augen = [(n, U.s(n, x)) for n, x in (('OSN', -7.73), ('N1', 12.05), ('NA', 5.75), ('NM', 0), ('NB', -5.75), ('N5', -12.05), ('S1', -12.05), ('SB', -5.75), ('SM', 0), ('SA', 5.75), ('S5', 12.05), ('OSS', 7.73))]
    glieder(g, False, luecke, augen)
    for q in (1, -1):
        seite(g, q)
        schulter(g, q)
        nm = 'WS' if q > 0 else 'WN'
        fries(g, nm, 0.0, U.wand(nm).L, seed=70 + q)
        a, b = sorted((U.s('CH', q * CUT), U.s('CH', q * 9.94)))
        fries(g, 'CH', a, b, seed=75 + q, alt=dunkel(nm))
        feldwand(g, 'CH', a, b, fugen=False)
        for x in (-12.1, -5.85, 0, 5.85, 12.1):
            gaube(g, q, x)
    dach(g)
    esse(g, -12.70, -4.30, 26.0, 30.3, 31.3)
    esse(g, -12.70, 3.90, 26.0, 30.3, 31.3)
    kollision(g)
    return g


def kollision(g):
    R = [(HX, HZ), (HX, -HZ)] + [(x, -z) for x, z in ((8.0, HZ), (6.2, 10.95), (3.4, 12.0))] + [(-3.4, -12.0), (-6.2, -10.95), (-8.0, -HZ), (-HX, -HZ)] \
        + [(CX - CR * math.cos(t), CR * math.sin(t)) for t in np.linspace(-.62, .62, 9)] + [(-HX, HZ), (-8.0, HZ), (-6.2, 10.95), (-3.4, 12.0), (3.4, 12.0), (6.2, 10.95), (8.0, HZ)]
    g.kol(R, 0.0, TR)
    for i in range(3):
        y = 18 + i * 1.6
        k = dach_h(y + .8)
        a = HZ + UEB - k * 1.79
        kasten_(g, -17.4 + k * 1.9, -a, HX + UEB - k * 1.98, a, y - 1.0, y + 1.6)
    for i in range(4):
        t = (i + .5) / 4
        kasten_(g, KNW + (FI[0] - KNW) * t - (3.0 if i == 0 else 1.0), -KNZ * (1 - t), KNO + (FI[1] - KNO) * t, KNZ * (1 - t), 22.8 + i * 2, 24.9 + i * 2)


ANSICHTEN = {
    'suedost': ansicht((-34, 1.7 + 3, 30), (-4, 13, 4), 62, (150, 38)), 'nordwest': ansicht((4, 4.8, -46), (2, 14, 0), 60, (300, 25)),
    'portal': ansicht((2.5, 4.8, 19.5), (0, 6.6, 12), 62, (150, 40)), 'schulter': ansicht((29, 4.8, 22), (13, 9, 8), 60, (90, 35)), 'dach': ansicht((-34, 36, 34), (-2, 22, 2), 50, (150, 45)),
}
