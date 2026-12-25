"""Jägerhof, Dach und Rückseite: steiles Biberschwanzdach mit Gaubenbändern, drei Querdächer, Westseite, Nordgiebel, Kollision.

Die Westseite ist auf keinem Foto zu sehen; Fensterteilung, Gaubenbänder und Quergiebel sind von der Hofseite übernommen."""
from jaegerhoflib import *

INFO = info('jaegerhof_dach.glb', 'Dächer, Gaubenbänder, Westseite und Nordgiebel des Jägerhofs')
# Gaubenbänder: Enden und Putzfelder (Mitte, Breite) in z, dazwischen Dreiergruppen von Fenstern
BAND = [(-11.25, -32.12, [(-15.02, .85), (-19.0, .80), (-24.08, .84), (-28.0, .85), (-31.80, .60)]),
        (-36.55, -60.30, [(-39.97, .75), (-43.97, .75), (-47.90, .80), (-51.98, .75), (-56.0, .78), (-59.95, .66)])]
KU = 'KupferGrau'


def seite(q, x, z0, z1):
    """Wand parallel zum First auf der Ost- (q = 1) oder Westseite; s = -z beziehungsweise z"""
    return Flucht((x, z0), (x, z1), -z0) if q > 0 else Flucht((-x, z1), (-x, z0), z1)


def gaubenband(g, q, z0, z1, felder):
    w = seite(q, 3.40, z0, z1)
    F = []
    zz = z0
    for m, b in felder + [(z1, 0)]:                          # von Süden nach Norden
        o = m + b / 2
        n = int(round((zz - o) / 1.06))
        F += [('f', zz + (o - zz) * i / n, zz + (o - zz) * (i + 1) / n) for i in range(n)]
        if b:
            F.append(('p', m + b / 2, m - b / 2))
        zz = m - b / 2
    F = [(t, -a, -b) for t, a, b in F] if q > 0 else [(t, b, a) for t, a, b in F[::-1]]
    holzfront(g, w, F, 8.78, 10.10)
    # Fußbrett auf den Ziegeln
    k = dict(age=.55, ash=0)
    if not lmlib.GROB:
        g.box(w, w.s0, w.s0 + w.L, 8.72, 8.80, .0, .09, 'NstTuerBraun', faces='flrt', **k)
        g.box(w, w.s0, w.s0 + w.L, 10.08, 10.14, -.05, .20, 'NstTuerBraun', faces='flrtb', **k)


def dachflaechen(g):
    H = lambda q, x, y, z: (q * x, y, z)
    for q in (-1, 1):
        al = .30 if q > 0 else .46
        def fl(P, a=al, **k):
            flaeche(g, ZIEGEL, P if q < 0 else [P[1], P[0], P[3], P[2]], age=a, ash=1, **k)
        # steile Flächen am Südblock und am Nordende: unten bis zum Knick, First bis zur Achse des Querdachs
        for za, zb, fa, fb in ((-.44, -6.76, -.44, QUER[0]), (-64.54, N0Z - .12, QUER[2], N0Z - .12)):
            fl([H(q, FX, FY, za), H(q, FX, FY, zb), H(q, 0, FI, fb), H(q, 0, FI, fa)])
        for (z0, z1, _), fa, fb in ((BAND[0], QUER[0], QUER[1]), (BAND[1], QUER[1], QUER[2])):
            fl([H(q, BX, BY, z0), H(q, BX, BY, z1), H(q, 0, FI, fb), H(q, 0, FI, fa)], al + .10)
            if not lmlib.FLACH:                               # Traufkante der Gauben: Stirnbrett und dunkle Rinne
                w = seite(q, BX, z0, z1)
                g.box(w, w.s0, w.s0 + w.L, BY - .10, BY - .01, -.55, .0, 'NstTuerBraun', faces='flrb', age=.6, ash=0)
                rinne(g, [w.p3(s, 0, 0)[::2] for s in (w.s0, w.s0 + w.L)], BY + .02, mat='KupferBraun', r=.055)
        # Ziegelschürze unter den Gauben und Aufschiebling, im Westen von den Quergiebeln unterbrochen
        S_ = [(-.44, N0Z - .12)] if q > 0 else [(-.44, QUER[0] + QB), (QUER[0] - QB, QUER[1] + QB), (QUER[1] - QB, QUER[2] + QB), (QUER[2] - QB, N0Z - .12)]
        for z0, z1 in S_:
            fl([H(q, RX, RI_, z0), H(q, RX, RI_, z1), H(q, FX, FY, z1), H(q, FX, FY, z0)], al - .06)
            if q < 0 and not lmlib.GROB:                      # Stirnseiten der Schürze
                for z, n in ((z0, 1), (z1, -1)):
                    g.poly('SteinHell', [H(q, RX, RI_ - .01, z), H(q, FX, FY - .01, z), H(q, FX, RI_ - .1, z), H(q, RX, RI_ - .1, z)], n=(0, 0, n), age=.4, ash=0)
    first(g, (0, FI, -.44), (0, FI, N0Z - .12), .115, ZIEGEL, .02)
    if not lmlib.GROB:                                       # Blitzschutzdraht auf Stützen
        vor, g.grp = g.grp, 'nah'
        for z in np.arange(-1.5, -69, -2.6):
            g.tube('Zink', [(0, FI + .10, z), (0, FI + .24, z)], .010, 4, **N0)
        g.tube('Zink', [(0, FI + .24, -1.5), (0, FI + .24, -68.6)], .006, 4, **N0)
        g.grp = vor
    firstende(g, (0, FI + .02, N0Z - .12), (0, 0, -1), .115)


def querdach(g, zc, xo, sued, nord):
    """Querdach mit Satteldach vom Treppenturm (bis x = xo) zur Westwand; sued, nord = grenzt dort ein Gaubenband an"""
    m = (FI - QY) / QB
    u = .20
    yt = QY - u * m
    band = lambda y: (FI - y) * BX / (FI - BY)
    for q, an in ((1, sued), (-1, nord)):                    # q = 1: Südhang
        z, zt = zc + q * QB, zc + q * (QB + u)
        xi = (band(yt) if an else dachpunkt(yt)) - .15
        for v, xa in ((1, xo), (-1, -W0 + .16)):              # Ost- und Westteil
            P = [(v * xi, yt, zt), (v * xa, yt, zt), (v * xa, FI, zc), (0, FI, zc)]
            flaeche(g, ZIEGEL, P if q * v > 0 else [P[1], P[0], P[3], P[2]], .9, age=.28 if v > 0 else .44, ash=1)
            # Wand darunter mit Traufprofil; unten folgt sie der Schürze
            xe = xo if v > 0 else -W0
            K = [(1.35, QY), (1.35, 8.7), (3.38, 8.7), (4.42, 7.70), (xe, 7.70), (xe, QY)] if v > 0 else [(1.35, QY), (1.35, 8.7), (3.38, 8.7), (xe, 8.05), (xe, QY)]
            g.poly(KELLE, [(v * x, y, z) for x, y in K], n=(0, 0, q), age=.34 if v > 0 else .5, ash=0)
            if lmlib.GROB:
                continue
            nah_ = dict(age=.6, ash=0)                       # Untersicht des Überstands an Traufe und Ortgang
            ziegelkante(g, (v * xi, yt, zt), (v * xa, yt, zt), (0, 0, q), u=u)
            if v < 0:
                g.poly(ZIEGEL, [(-xa, yt - .035, zt), (-xa, FI - .035, zc), (-xa, FI, zc), (-xa, yt, zt)], n=(-1, 0, 0), **nah_)
                g.poly('NstTuerBraun', [(-xa, yt - .03, zt), (-xa, FI - .03, zc), (W0, FI - .03, zc), (W0, yt - .03, zt)], n=(0, -.65, q * .76), **nah_)
            a, b = sorted((v * (xi - .1), v * xe))
            w = Flucht((a, z), (b, z), a) if q > 0 else Flucht((b, z), (a, z), -b)
            g.sweep('SteinHell', [(w.s0, 0), (w.s0 + w.L, 0)], [(-.02, QY - .42), (.03, QY - .40), (.04, QY - .34), (.08, QY - .31), (.09, QY - .27), (.14, QY - .24), (.15, QY - .215)], w=w, age=.25, ash=0)
    first(g, (0, FI, zc), (xo - .05, FI, zc), .11, ZIEGEL, .02)
    first(g, (0, FI, zc), (W0 - .16, FI, zc), .11, ZIEGEL, .02)
    firstende(g, (W0 - .16, FI + .02, zc), (-1, 0, 0))
    # Giebel über der Westwand
    w = WEST
    o = Op(zc, .95, 9.25, 10.60)
    o.flach = lmlib.FLACH
    x = np.array([zc - QB, zc - .475, zc, zc + .475, zc + QB])
    top = np.array([QY, FI - .475 * m, FI, FI - .475 * m, QY])
    k = dict(age=.42, ash=0)
    if lmlib.FLACH:
        g.between(w, x, np.full(5, TR), top, 0, KELLE, **k)
    else:
        for i in (0, 3):
            g.between(w, x[i:i + 2], np.full(2, TR), top[i:i + 2], 0, KELLE, **k)
        g.between(w, x[1:4], np.full(3, 10.60), top[1:4], 0, KELLE, **k)
        g.rect(w, zc - .475, zc + .475, TR, 9.25, 0, KELLE, **k)
    fr = [(.15, 0), (.15, .02), (.142, .028), (.03, .028), (0, 0)]
    r0, g.raum = g.raum, MUSEUM
    g.fenster(w, o, .22, frame=fr, cols=1, rows=1, rahmen=.06, glas='GlasHaus', holz=HOLZ, mat=WEISS, age=.2, ash=0)
    g.raum = r0
    fluegel(g, w, o, -.20)
    if not lmlib.GROB:                                       # Ortgang: Mörtelleiste unter den Ziegeln
        g.sweep('SteinHell', [(zc - QB - u, yt - .02), (zc, FI - .02), (zc + QB + u, yt - .02)], [(0, 0), (0, .15), (-.07, .15), (-.11, .05), (-.11, 0)], w=w, plane='v', caps=True, age=.4, ash=0)


def westseite(g):
    w = WEST
    fen, pf = [], []
    P = [(4.6, 5.4, 5.85, 6.65), (12.3, 13.1, 13.55, 14.35), (17.26, 18.05, 18.5, 19.3), (21.65, 22.42, 22.92, 23.70), (26.80, 27.60, 28.07, 28.86), (39.6, 40.4, 40.85, 41.65), (46.35, 47.15, 47.60, 48.39),
         (51.3, 52.1, 52.55, 53.35), (56.32, 57.08, 57.63, 58.46)]
    for p in P:
        L, m = zwilling(*[-v for v in p[::-1]], 4.95, 6.35)
        fen += [(o, {}) for o in L]
        pf.append(m)
    for s in (8.9, 34.3, 62.4, 66.6, 1.9):
        fen.append((Loch(-s, .80, 4.95, 6.35), {}))
    for s in (2.0, 6.2, 12.9, 16.6, 20.4, 25.2, 30.0, 38.0, 42.6, 47.4, 52.3, 57.4, 62.4, 66.8):
        fen.append((Loch(-s, .74, 1.10, 2.33), dict(gitter=(4, 6))))
    fen.append((Loch(-34.3, 1.05, .22, 2.35), dict(r=.16, holz='TuerDunkel')))
    wand1(g, w, N0Z, 0, FUSS, TR + .1, fen, doppel=pf, alt=.42)
    for z0, z1 in ((-.02, QUER[0] + QB), (QUER[0] - QB, QUER[1] + QB), (QUER[1] - QB, QUER[2] + QB), (QUER[2] - QB, N0Z)):
        traufe(g, w, z1, z0)
    for s in (11.4, 31.8, 49.5, 59.9):
        fallrohr(g, w, -s, 7.76)
    eckquader(g, NORD, -W0, WEST, N0Z, .15, 7.40, 51)


def nordgiebel(g):
    """Giebel zur Tiefe des Grundstücks: glatter Putz mit drei Fensterreihen"""
    w = NORD
    P = [(-RX + .37, 7.55), (-FX, FY - .02), (0, FI - .03), (FX, FY - .02), (RX - .37, 7.55)]
    wand1(g, w, -E0, -W0, FUSS, 7.55, [(Loch(s, .80, 4.95, 6.35), {}) for s in (-2.2, 0, 2.2)] + [(Loch(1.9, .74, 1.10, 2.33), dict(gitter=(4, 6)))], alt=.40)
    fen = [(Loch(s, .80, 8.95, 10.25), {}) for s in (-1.25, 1.25)] + [(Loch(0, .60, 11.1, 11.95), dict(fl=dict(sp=2)))]
    for e, _ in fen:
        e.flach = lmlib.FLACH
    x = lambda y: float(np.interp(y, [7.55, FY - .02, FI - .03], [RX - .37, FX, 0]))
    Y = [7.55, 8.80, 10.40, 10.85, 12.10, FI - .03] if not lmlib.FLACH else [7.55, 8.80, FI - .03]
    for u, v in zip(Y, Y[1:]):                                # waagerechte Streifen, damit die Fenster ausgespart werden können
        ops = [e for e, _ in fen if e.y0 > u and e.top < v]
        b = x(v)
        if b > .3:
            g.panel(w, -b, b, u, v, ops, mat=KELLE, age=.4, ash=0)
        for q in (-1, 1):
            s = np.array([q * b, q * x(u)][::q])
            g.between(w, s, np.full(2, u), np.array([v, u] if q > 0 else [u, v], float), 0, KELLE, age=.4, ash=0)
    for e, k in fen:
        fenster1(g, w, e, **k)
    if not lmlib.GROB:
        g.sweep('SteinHell', [(-RX, RI_ - .02), (-FX, FY - .02), (0, FI - .02), (FX, FY - .02), (RX, RI_ - .02)], [(0, 0), (0, .12), (-.07, .12), (-.11, .04), (-.11, 0)], w=w, plane='v', caps=True, age=.4, ash=0)


def ortgang_nord(g):
    """Untersicht der Dachkante vor dem Nordgiebel"""
    if lmlib.GROB:
        return
    z0, z1 = N0Z, N0Z - .12
    L = [(RX, RI_), (FX, FY), (0, FI)]
    for q in (-1, 1):
        for (a, ya), (b, yb) in zip(L, L[1:]):
            n = np.array([-abs(yb - ya) * q, -abs(a - b), 0.0])
            g.poly('NstTuerBraun', [(q * a, ya - .03, z0), (q * b, yb - .03, z0), (q * b, yb - .03, z1), (q * a, ya - .03, z1)], n=n / np.linalg.norm(n), age=.6, ash=0)
            g.poly(ZIEGEL, [(q * a, ya - .035, z1), (q * b, yb - .035, z1), (q * b, yb, z1), (q * a, ya, z1)], n=(0, 0, -1), age=.5, ash=0)


def kollision(g):
    r = [(W0, 0), (E0, 0), (E0, N0Z), (W0, N0Z)]
    g.kol(r, FUSS, 7.6)
    a, b = [(-RX, -.3), (RX, -.3), (RX, N0Z), (-RX, N0Z)], [(-.05, -.3), (.05, -.3), (.05, N0Z), (-.05, N0Z)]
    g.band(a, 7.7, b, FI)
    g.kol([(-2.10, 0), (-2.10, 2.78), (4.06, 2.78), (4.06, 0)], FUSS, 6.90)
    g.kol([(E0, .35), (8.49, .35), (8.49, -7.8), (E0, -7.8)], FUSS, 4.4)
    g.kol([(E0, -63.26), (9.03, -63.26), (9.03, N0Z), (E0, N0Z)], FUSS, 3.45)
    for T in (T_S, T_M, T_N):
        g.kol(T.ring(), FUSS, 13.8)
        g.band(T.ring(T.h + .2), 13.8, T.ring(.3), 17.4)


def bau():
    g = Geo()
    dachflaechen(g)
    for q in (-1, 1):
        for z0, z1, f in BAND:
            gaubenband(g, q, z0, z1, f)
    querdach(g, QUER[0], 4.62, False, True)
    querdach(g, QUER[1], 4.50, True, True)
    querdach(g, QUER[2], 4.78, True, False)
    westseite(g)
    nordgiebel(g)
    ortgang_nord(g)
    kollision(g)
    return g


ANSICHTEN = {'luft': ansicht((34, 30, 18), (0, 8, -30), 55), 'west': ansicht((-20, 1.7, -14), (-4, 7, -34), 60), 'nord': ansicht((-16, 6, -88), (0, 7, -66), 50)}
