"""Annenkirche, Chor: gebogene Südwestwand mit Pilastergruppen, großem Maßwerkfenster, Portal D und Segmentgiebel mit Kreuz."""
from annenlib import *

INFO = info("annen_chor.glb", "Annenkirche, Chorwand mit Maßwerkfenster, Portal D und Segmentgiebel. Maße aus drei Fotokameras von 2020 bis 2026; Zierformen der Brüstungsfelder nur angedeutet.")
W = U.wand('CH')
S = lambda z: U.s('CH', z)
M0 = S(0.0)
FK, FR_ = 14.67, 1.90                                       # großes Fenster: Kämpfer und Halbmesser der Haube
FW = 2.80                                                   # lichte Breite zwischen den Gewänden
HELL, SCHWARZ = .16, .86


def bau():
    g = Geo()
    al = ALT + .04
    glieder(g, True, [('CH', S(-1.90), S(1.90))], [('CH', M0, FR_, FK, 'SteinHell')])
    fries(g, 'CH', S(-CUT), S(CUT), [(M0, FR_ - .02, FK)], alt=al, seed=5, hell=.22)
    P = lambda a, b: U.zug(('CH', S(a)), ('CH', S(b)), BLOCK)
    for a, b in ((-6.34, -3.40), (3.40, 6.34)):
        modillons(g, P(a, b), FR + .18, FR + .32, .12, .22, step=.21, br=.12, alt=al + .15, rand=.05)
    # Putzflächen
    for q in (-1, 1):
        a, b = sorted((S(q * 7.0), S(q * CUT)))
        o = Op(S(q * 8.5), 1.02, 11.92, 13.46, 'oval', n=22)
        g.panel(W, a, b, SOK - .02, AR + .02, [o], mat=PUTZ, age=.32, ash=0)
        ovalfenster(g, o, al)
        for z in (4.845,):                                    # schmale Fenster zwischen den Pilasterschäften
            schlitz(g, S(q * z), .14, 4.12, 4.82)
        schlitz(g, S(q * 2.62), 0.0, 4.02, 4.82)
    lo = [(M0 - 1.62, M0 + 1.62, 8.6, AR + .03), (M0 - 1.80, M0 + 1.80, SOK - .03, 8.4)]
    Y = sorted({SOK - .02, AR + .02} | {y for q in lo for y in q[2:] if SOK < y < AR})
    for u, v in zip(Y[:-1], Y[1:]):
        x = S(-3.55)
        for q in lo:
            if q[2] < (u + v) / 2 < q[3]:
                putz(g, 'CH', x, q[0], u, v, False)
                x = q[1]
        putz(g, 'CH', x, S(3.55), u, v, False)
    for q in (-1, 1):                                        # Zwickel neben dem Bogenanfang
        a, b = sorted((M0 + q * 1.62, M0 + q * 1.36))
        g.rect(W, a, b, FK - .02, AR + .02, 0, 'SteinHell', **N0)
    masswerk(g)
    portal(g)
    giebel(g, al)
    kollision(g)
    return g


def schlitz(g, s, d, y0, y1, br=.30):
    """kleines Fenster mit glatter Steinfasche und zwei Gitterstäben"""
    o = Op(s, br, y0, y1)
    g.box(W, s - br / 2 - .10, s + br / 2 + .10, y0 - .12, y1 + .12, d - .04, d + .035, faces='flrtb', age=.30, ash=0)
    g.rect(W, o.a, o.b, y0, y1, d + .038, 'GlasHaus', **N0)
    if lmlib.GROB:
        return
    vor, g.grp = g.grp, 'nah'
    g.sweep('Stone', [(o.a, y0), (o.a, y1), (o.b, y1), (o.b, y0)], [(.05, d + .035), (.045, d + .07), (0, d + .07), (0, d + .035)], w=W, plane='v', closed=True, age=.34, ash=0)
    for q in (-.25, .25):
        g.box(W, s + q * br - .008, s + q * br + .008, y0, y1, d + .04, d + .06, 'Eisen', faces='f', **N0)
    for y in (y0 + .22, y0 + .46):
        g.box(W, o.a, o.b, y - .008, y + .008, d + .04, d + .062, 'Eisen', faces='f', **N0)
    g.grp = vor


def stab(g, P, br, d0, d1, mat='Stone', age=.3, fase=.035):
    """Maßwerkstab entlang P [(s, y)] mit gefasten Kanten"""
    g.sweep(mat, P, [(br / 2, d0), (br / 2, d1 - fase), (br / 2 - fase, d1), (-br / 2 + fase, d1), (-br / 2, d1 - fase), (-br / 2, d0)], w=W, plane='v', age=age, ash=0)


def ovalfenster(g, o, al):
    F = [(.21, 0), (.21, .10), (.17, .13), (.13, .13), (.10, .08), (.04, .07), (.03, .10), (0, .10)]
    r0, g.raum = g.raum, SAAL
    g.fenster(W, o, .34, frame=F, glas='GlasHaus', holz=None, age=al + .12, ash=0)
    g.raum = r0
    if lmlib.FLACH:
        return
    s, ym = o.c, (o.y0 + o.y1) / 2
    for y, h in ((o.y1 + .11, .30), (o.y0 - .11, .30)):       # Platten oben und unten am Gewände
        g.box(W, s - h, s + h, y - .11, y + .13, 0, .115, faces='flrtb', c=.02, age=al + .12, ash=0)
    b = lambda P, br=.085: stab(g, P, br, -.30, -.12, 'Stone', al)
    bo = lambda c, r, a0, a1: [(c - r * math.cos(t), ym + .02 + r * math.sin(t)) for t in np.linspace(math.radians(a0), math.radians(a1), 7)]
    for q in (-1, 1):
        b([(s + q * .17, float(o.lo(s + q * .17))), (s + q * .17, ym + .02)])
        b([(s + q * .30, ym + .17), (s + q * .33, float(o.hi(s + q * .33)))])
        c = s + q * .37
        b(bo(c, .20, 0 if q > 0 else 30, 150 if q > 0 else 180), .075)
    b(bo(s, .17, 0, 180))


# ---------------------------------------------------------------- großes Fenster
def masswerk(g):
    """fünfbahniges Fenster: unten verwitterter dunkler Stein mit Brüstungsfeldern, darüber helles erneuertes Bogenmaßwerk"""
    R = FW / 2
    y0 = 8.92
    o = Op(M0, FW, y0, FK, 'arch', n=26)
    r0, g.raum = g.raum, SAAL
    x = o.ss(W.ds)
    d = -.52
    g.between(W, x, np.full_like(x, y0), o.hi(x), d, 'GlasHaus', age=0, ash=0)
    g.raum = r0
    # Gewände: unten dunkel, ab 13,95 hell; nach außen gestufte Hohlkehle
    F = [(.44, 0), (.44, .09), (.36, .11), (.30, .05), (.24, .02), (.20, -.06), (.08, -.10), (.06, -.05), (0, -.05), (0, d)]
    for q in (-1, 1):
        P = [(M0 - R, y0), (M0 - R, 13.95)] if q < 0 else [(M0 + R, 13.95), (M0 + R, y0)]
        g.sweep('Stone', P, F, w=W, plane='v', caps=True, age=SCHWARZ - .12, ash=0)
    bo = [(M0 - R, 13.95)] + [(M0 - R * math.cos(t), FK + R * math.sin(t)) for t in np.linspace(0, math.pi, 9 if lmlib.GROB else 23)] + [(M0 + R, 13.95)]
    g.sweep('SteinHell', bo, F, w=W, plane='v', caps=True, age=.06, ash=0)
    g.box(W, M0 - 1.92, M0 + 1.92, 8.40, y0 + .02, -.5, .15, age=SCHWARZ, ash=0)
    if lmlib.FLACH:
        return
    st = FW / 5
    # senkrechte Stäbe und Sohlbank
    for i in range(1, 5):
        x = M0 - R + st * i
        stab(g, [(x, y0), (x, 13.24)], .13, d, -.10, age=.55 + .12 * (i % 2), fase=.04)
    for i in range(5):
        c = M0 - R + st * (i + .5)
        q = lambda y, r, k: [(c - r * math.cos(t), y + k * r * math.sin(t)) for t in np.linspace(0, math.pi, 7)]
        P = q(9.98, st / 2 - .05, .8)                         # kleine Kielbögen über den unteren Scheiben
        xx = np.array([p[0] for p in P])
        g.between(W, xx, np.array([p[1] for p in P]), np.full(7, 10.34), -.16, age=.72, ash=0)
        g.sweep('Stone', P, [(0, 0), (0, -.34)], w=W, plane='v', base=-.16, age=.8, ash=0)
        g.box(W, c - st / 2 + .05, c + st / 2 - .05, 10.30, 10.36, d, -.14, faces='ft', age=.6, ash=0)
        # Brüstungsfeld mit Bogenfries
        g.box(W, c - st / 2 + .04, c + st / 2 - .04, 13.20, 13.72, d, -.20, faces='fb', age=.66, ash=0)
        if not lmlib.GROB:
            vor, g.grp = g.grp, 'nah'
            for k in range(5):
                u = c + (k - 2) * .078
                g.box(W, u - .028, u + .028, 13.56, 13.69, -.20, -.165, faces='flrb', age=.75, ash=0)
            g.box(W, c - .17, c + .17, 13.26, 13.50, -.20, -.18, faces='flrtb', age=.55, ash=0)
            for y in np.arange(10.75, 13.1, .42):
                g.box(W, c - st / 2 + .06, c + st / 2 - .06, y, y + .022, d, d + .03, 'Eisen', faces='f', **N0)
            g.grp = vor
    for i in range(6):
        x = M0 - R + st * i
        g.box(W, x - .065, x + .065, 13.20, 13.74, -.5, -.08, faces='flr', c=.03, age=.6, ash=0)
    g.box(W, M0 - R, M0 + R, 13.72, 13.95, d, -.04, age=.8, ash=0, c=.03)
    # helles Maßwerk: rundbogige Bahnen, die Stäbe laufen darüber geschwungen in den großen Bogen
    H = [14.38, 14.80, 14.98, 14.80, 14.38]
    r = st / 2 - .055
    for i in range(5):
        c = M0 - R + st * (i + .5)
        k = [(c - r * math.cos(t), H[i] + r * math.sin(t)) for t in np.linspace(0, math.pi, 9)]
        g.sweep('SteinHell', [(c - r, 13.95)] + k + [(c + r, 13.95)], [(.115, -.12), (.10, -.10), (.03, -.10), (0, -.15), (0, d)], w=W, plane='v', age=.10, ash=0)
        if i in (0, 4):                                       # die äußeren Bahnen enden im Bogen
            continue
    for i, (ub, uy) in enumerate(((-1.10, 15.52), (-.42, 16.0), (.42, 16.0), (1.10, 15.52))):
        x = M0 - R + st * (i + 1)
        y = max(H[i], H[i + 1]) + .02
        z = min(H[i], H[i + 1])
        P = [(x, 13.95), (x, z), (x, y), (x + (M0 + ub - x) * .25, y + (uy - y) * .5), (M0 + ub, uy)]
        stab(g, P, .13, d, -.09, 'SteinHell', .10, .04)
    if not lmlib.GROB:
        vor, g.grp = g.grp, 'nah'
        for y in (14.25, 14.60):
            g.box(W, M0 - R + .05, M0 + R - .05, y, y + .022, d, d + .03, 'Eisen', faces='f', **N0)
        g.grp = vor


# ---------------------------------------------------------------- Portal D
def portal(g):
    """tief eingeschnittenes Portal: Kastenrahmen, Schlussstein mit Mutter und Kind, flache Segmentverdachung"""
    dv, B, H = .30, 1.20, 6.75
    K = dict(age=.62, ash=0)
    yb = 3.02
    # Körper vor der Wand
    o = Op(M0, 2 * B, yb, H)
    kopf = Op(M0, 3.10, 7.12, 7.12, 'seg', .56, n=14)
    x = np.concatenate([[M0 - 1.92], kopf.ss(), [M0 + 1.92]])
    g.rect(W, M0 - 1.92, M0 - 1.55, yb - .5, 7.12, dv, **K)
    g.rect(W, M0 + 1.55, M0 + 1.92, yb - .5, 7.12, dv, **K)
    yo = lambda s: 7.60 + .52 * np.maximum(0, 1 - (np.abs(s - M0) / 1.92) ** 2)
    g.between(W, x, np.where(np.abs(x - M0) > 1.56, 7.12, kopf.hi(np.clip(x, kopf.a, kopf.b))), yo(x), dv, **K)
    for q in (-1, 1):
        s = M0 + q * 1.92
        Q = [W.xz(s, 0), W.xz(s, dv)]
        g.rect(Wand(Q if q < 0 else Q[::-1]), 0, dv, FUSS, 7.62, 0, **K)
    # innerer Rahmen, der oben als Stichbogen über das Bogenfeld läuft
    P = [(kopf.a, yb - .4)] + kopf.contour()[1:-1] + [(kopf.b, yb - .4)]
    g.sweep('Stone', P, [(0, dv), (.0, dv - .02), (-.05, dv - .04), (-.10, dv + .02), (-.16, dv + .02), (-.18, dv - .05), (-.18, dv - .12)], w=W, plane='v', **K)
    d1 = dv - .12
    g.rect(W, M0 - 1.38, M0 - B, yb - .4, 7.1, d1, **K)
    g.rect(W, M0 + B, M0 + 1.38, yb - .4, 7.1, d1, **K)
    x = np.linspace(M0 - 1.38, M0 + 1.38, 13)
    g.between(W, x, np.full(13, H), kopf.hi(x) - .1, d1, age=.44, ash=0)
    T = 1.50
    g.sweep('Stone', [(M0 - B, yb), (M0 - B, H), (M0 + B, H), (M0 + B, yb)], [(0, d1), (-.04, d1 - .04), (-.04, -T)], w=W, plane='v', age=.50, ash=0)
    for q in (-1, 1):                                          # helle Ersatzsteine am Fuß
        a, b = sorted((M0 + q * 1.21, M0 + q * 1.93))
        g.box(W, a, b, FUSS, 4.45 if q < 0 else 3.45, -.02, dv + .03, 'SteinHell' if q < 0 else 'Stone', faces='flrt', c=.02, age=.12 if q < 0 else .8, ash=0)
    g.box(W, M0 - B - .1, M0 + B + .1, 2.5, yb, -T, .52, age=.5, ash=0)
    # Verdachung: kurze gerade Enden, dazwischen flacher Bogen
    b, e = 2.48, 1.86
    li = [(-b, 8.02), (-e, 8.04)]
    r = (e ** 2 + .52 ** 2) / 1.04
    mi = [(u, 8.56 - r + math.sqrt(r * r - u * u)) for u in np.linspace(-e, e, 7 if lmlib.GROB else 17)][1:-1]
    V = [(M0 + u, y) for u, y in li + mi + [(-u, y) for u, y in li[::-1]]]
    g.sweep('Stone', V, [(0, 0), (0, .86), (-.05, .87), (-.10, .82), (-.15, .74), (-.19, .72), (-.21, .66), (-.31, .65), (-.32, .50), (-.37, .47), (-.42, .40), (-.46, .36), (-.50, .30), (-.52, dv)], w=W, plane='v', caps=True, age=SCHWARZ, ash=0)
    g.sweep(RINNE, V, [(.03, 0), (.03, .89), (-.02, .895)], w=W, plane='v', age=.7, ash=0)
    if not lmlib.GROB:                                         # Kragstücke unter den Enden, senkrecht geschlitzt
        vor, g.grp = g.grp, 'nah'
        for q in (-1, 1):
            s = M0 + q * 1.72
            g.box(W, s - .13, s + .13, 7.02, 7.52, dv, dv + .10, c=.015, age=.7, ash=0)
            for k in (-1, 0, 1):
                g.box(W, s + k * .07 - .02, s + k * .07 + .02, 6.80, 7.02, dv, dv + .06, faces='flrb', age=.7, ash=0)
        t = np.linspace(-1.75, 1.75, 34)                      # Zahnschnitt unter dem Bogen
        for u in t:
            y = 8.56 - r + math.sqrt(r * r - u * u) if abs(u) < e else 8.04
            g.box(W, M0 + u - .032, M0 + u + .032, y - .60, y - .50, dv, dv + .08, faces='flrb', age=.8, ash=0)
        g.grp = vor
        X, Z = W.xz(M0, d1)
        g.fig('ak_anna', X, 6.62, Z, W.yaw(M0), 1.0)
    # Tür und Leibung
    zz = -T + .02
    tuer(g, W, M0, 2 * B - .08, yb, 5.72, zz, 2, 3, 'NstTuerBraun')
    g.box(W, M0 - B, M0 + B, 5.72, 5.86, zz, zz + .10, 'NstTuerBraun', faces='ftb', **N0)
    r0, g.raum = g.raum, FOYER
    g.rect(W, M0 - B, M0 + B, 5.86, H, zz, 'GlasHaus', **N0)
    g.raum = r0
    for u in (-.80, -.40, 0, .40, .80):
        g.box(W, M0 + u - .03, M0 + u + .03, 5.86, H, zz, zz + .06, 'NstTuerBraun', faces='flr', **N0)
    if lmlib.GROB:
        return
    Lw = Wand([W.xz(M0 - B + .04, d1), W.xz(M0 - B + .04, -T)])  # linke Leibung mit Buchstabe, Klingeltafel und Aushang
    schrift(g, Lw, .55, 5.05, .36, 'D', .012, mat='KupferBuchstabe', dick=.13)
    g.box(Lw, .88, 1.16, 3.98, 4.46, 0, .03, 'Eisen', **N0)
    g.box(Lw, .92, 1.10, 4.62, 4.92, 0, .012, 'SprosseWeiss', **N0)


# ---------------------------------------------------------------- Segmentgiebel
def giebel(g, al):
    b, y0, y1 = GIB
    n = 13 if lmlib.GROB else 37
    R = (b * b + (y1 - y0) ** 2) / (2 * (y1 - y0))
    Z = [R * math.sin(t) for t in np.linspace(-math.asin(b / R), math.asin(b / R), n)]
    P = [(S(z), giebel_oben(z)) for z in Z]
    prof = [(0, 0), (0, .90), (-.05, .90), (-.11, .86), (-.18, .77), (-.22, .69), (-.24, .66), (-.40, .66), (-.41, .30), (-.44, .28), (-.49, .24), (-.55, .16), (-.57, .12), (-.73, .12), (-.77, .06), (-.82, .04), (-.82, 0)]
    # über den Pilastergruppen tritt der Bogen wie das Gesims darunter vor
    zk = 4.93
    kr = [(S(q * zk), giebel_oben(zk)) for q in (-1, 1)]
    mi = [kr[0]] + [q for z, q in zip(Z, P) if abs(z) < zk - .05] + [kr[1]]
    vor_ = lambda L, e: [(o, d + (e if d > .2 else 0)) for o, d in L]
    for Q, e in ((mi, -.12), ([q for z, q in zip(Z, P) if z < -zk - .05] + [kr[0]], .02), ([kr[1]] + [q for z, q in zip(Z, P) if z > zk + .05], .02)):
        g.sweep('Stone', Q, vor_(prof, e), w=W, plane='v', caps=not lmlib.FLACH, age=al + .24, ash=0)
        g.sweep(RINNE, Q, vor_([(.03, .3), (.03, .93), (-.03, .935)], e), w=W, plane='v', age=.7, ash=0)
    # Abdeckung vom Giebel zurück bis auf die Dachfläche
    V = []
    for z in Z:
        y = giebel_oben(z)
        a = math.asin(z / CR)
        f = lambda r, y: (CX - r * math.cos(a), y, r * math.sin(a))
        k = CR + UEB - 1.79 * dach_h(max(y, 18.1))
        V.append([f(CR + (.80 if abs(z) < zk else .93), y + .028), f(CR + .30, y + .05), f(min(k, CR + .28) - .60, y + .06)])
    V = np.array(V)
    N = np.cross(np.gradient(V, axis=0), np.gradient(V, axis=1))
    N /= np.maximum(1e-9, np.linalg.norm(N, axis=-1, keepdims=True))
    N = np.where(N[..., 1:2] < 0, -N, N)
    g.grid(RINNE, V, N, V[..., [2, 0]], age=.65, ash=0)
    # Zahnschnitt im Bogen
    if not lmlib.GROB:
        L = np.array(P)
        c = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(L, axis=0).T))])
        for t in np.arange(1.0, c[-1] - .95, .235):
            p = np.array([np.interp(t, c, L[:, 0]), np.interp(t, c, L[:, 1])])
            e = np.array([np.interp(t + .05, c, L[:, 0]), np.interp(t + .05, c, L[:, 1])]) - p
            e /= np.linalg.norm(e)
            m = np.array([-e[1], e[0]])
            q = [tuple(p + e * u + m * v) for u, v in ((-.065, -.72), (.065, -.72), (.065, -.58), (-.065, -.58))]
            klotz(g, q, .12, .23, al + .22)
    # Putzfeld mit zwei Lisenen
    zi = [z for z in np.linspace(-6.6, 6.6, 25) if giebel_oben(z) - .80 > TR + .05]
    x = np.array([S(z) for z in zi])
    o = Op(M0, 1.36, 18.32, 19.68, 'oval', n=22)
    top = lambda s: np.interp(s, [p[0] for p in P], [p[1] for p in P]) - .74
    for a, b_ in ((x[0], o.a), (o.b, x[-1])):
        q = np.concatenate([[a], x[(x > a + .01) & (x < b_ - .01)], [b_]])
        g.between(W, q, np.full_like(q, TR - .02), top(q), 0, PUTZ, age=.30, ash=0)
    if lmlib.FLACH:
        g.between(W, np.array([o.a, o.b]), np.full(2, TR - .02), top(np.array([o.a, o.b])), 0, PUTZ, age=.30, ash=0)
    else:
        q = o.ss()
        g.between(W, q, np.full_like(q, TR - .02), o.lo(q), 0, PUTZ, age=.30, ash=0)
        g.between(W, q, o.hi(q), top(q), 0, PUTZ, age=.30, ash=0)
    for v in (-1, 1):
        c = S(v * 2.95)
        q = np.array([c - .27, c + .27])
        g.between(W, q, np.full(2, TR - .02), top(q) + .02, .05, PUTZ, age=.30, ash=0)
        for e, k in ((c - .27, 1), (c + .27, -1)):
            Q = [W.xz(e, 0), W.xz(e, .05)]
            g.rect(Wand(Q if k > 0 else Q[::-1]), 0, .05, TR - .02, float(top(np.array(e))), 0, PUTZ, age=.34, ash=0)
    # Radfenster
    r0, g.raum = g.raum, DACHBODEN
    g.fenster(W, o, .32, frame=[(.27, 0), (.27, .09), (.22, .12), (.15, .12), (.12, .07), (.05, .07), (0, .10)], glas='GlasHaus', holz=None, mat='SteinHell', age=.12, ash=0)
    g.raum = r0
    if not lmlib.FLACH:
        ym = 19.0
        for a in (40, 140, 220, 320):
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            stab(g, [(M0 + c * .10, ym + s * .10), (M0 + c * .70, ym + s * .70)], .13, -.28, -.05, 'SteinHell', .14, .03)
        g.scheibe(W, M0, ym, [(.19, -.28), (.19, -.05), (.16, -.02), (.10, -.02), (.08, -.10), (0, -.10)], 16, 'SteinHell', age=.14, ash=0)
        for q in (-1, 1):
            g.box(W, M0 - .30, M0 + .30, *sorted((ym + q * .90, ym + q * 1.02)), 0, .10, 'SteinHell', faces='flrtb', c=.015, age=.14, ash=0)
    X, Z_ = W.xz(M0, .22)
    g.fig('ak_kreuz', X, y1 - .02, Z_, W.yaw(M0), 1.0)


def klotz(g, P, d0, d1, age):
    """kleiner Block über einem Viereck der Wandebene"""
    V, N = W.map(np.array([p[0] for p in P]), np.array([p[1] for p in P]), np.full(4, d1), np.repeat([[0, 0, 1.0]], 4, 0))
    vor, g.grp = g.grp, 'nah'
    g.add('Stone', V, N, np.array(P), [(0, 1, 2), (0, 2, 3)], age=age, ash=0)
    for i in (0, 1, 3):
        p, q = np.array(P[i]), np.array(P[(i + 1) % 4])
        t = q - p
        n = np.array([t[1], -t[0]]) / np.linalg.norm(t)
        V, N = W.map(np.array([p[0], q[0], q[0], p[0]]), np.array([p[1], q[1], q[1], p[1]]), np.array([d0, d0, d1, d1]), np.repeat([[n[0], n[1], 0.0]], 4, 0))
        g.add('Stone', V, N, np.array([[0, 0], [.1, 0], [.1, .1], [0, .1]]), [(0, 1, 2), (0, 2, 3)], age=age, ash=0)
    g.grp = vor


def kollision(g):
    a, b = W.xz(M0 - 1.92, .30), W.xz(M0 + 1.92, .30)
    kasten_(g, a[0], a[1], -19.0, b[1], 0.0, 8.4)
    kasten_(g, -20.4, -5.0, -17.5, 5.0, 17.9, 19.6)
    kasten_(g, -20.4, -3.0, -18.0, 3.0, 19.6, 20.9)


ANSICHTEN = {
    'suedwest': ansicht((-46, 4.8, 9), (-19, 13, 0), 60, (240, 35)), 'fenster': ansicht((-29, 4.8, 4), (-20, 11, 0), 66, (240, 35)),
    'portal': ansicht((-27.5, 4.8, 3.6), (-20, 5.4, 0), 60, (240, 35)), 'giebel': ansicht((-36, 24, 9), (-20, 19, 0), 46, (240, 35)),
}
