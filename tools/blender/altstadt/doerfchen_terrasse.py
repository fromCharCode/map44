"""Umfeld des Italienischen Dörfchens: Stützmauer mit Eisengeländer über dem Terrassenufer, umlaufender Sockelaltan mit Treppen,
Biergartenweg, Schankpavillon auf der Mauerecke und die breite Treppe vom Theaterplatz zum Ufer.

Netz des Hauptbaus (a entlang der Platzfront, b zum Theaterplatz). Mauerverlauf aus der Karte, Höhen aus den Fotos 13 und 64.
"""
from doerfchenlib import *
from doerfchenlib import _p
from doerfchen import E, EA, EB, H, M, HT, OX, OZ, ohne, _w
from terrassenlib import futtermauer, schirm, tisch

OY = 0.0
INFO = {"file": "doerfchen_terrasse.glb", "x": OX, "z": OZ, "y": OY, "yaw": 0.0, "teilhoehe": 30.0, "zelle": 26.0, "boden": .5,
        "notes": "Italienisches Dörfchen, Terrassen: Mauerverlauf aus der Karte, Höhen aus zwei Fotos vom Elbufer."}
YP, YW, YO = .14, -.55, -.12                                       # Altan, Uferweg, obere Terrasse am Gang
AP, BP, BV = 21.1, -21.15, -.95                                    # Altankanten: Südost, Elbe, Platz
MW = [(43.85, -19.3), (43.85, -21.75), (24.75, -21.6), (24.75, -24.0), (-46.1, -24.3), (-49.7, -23.7), (-53.7, -22.3), (-56.3, -20.7), (-58.3, -18.6), (-59.7, -16.6), (-60.8, -12.5), (-61.2, -7.6)]
KD_ = dict(age=.84, ash=1.0)

ANSICHTEN = {
    'foto13': (_w(96.3, -49.1, 5.4), _w(18, -12, 0), 40, (120, 35)), 'elbe': (_w(10, -48, -1.5), _w(2, -20, .8), 62, (40, 40)), 'kiosk': (_w(66, -34, -1.0), _w(47, -17, 0), 52, (100, 38)),
    'weg': (_w(24.0, -23.0, 1.1), _w(4, -22.3, .3), 62, (150, 40)), 'suedost': (_w(27.5, -1.5, 1.2), _w(19, -9.0, .5), 66, (180, 42)), 'puter': (_w(26, 8, 1.0), _w(20.5, -3, .6), 52, (200, 42)),
    'gang': (_w(-46, -21.5, 1.6), _w(-24, -16.5, .3), 62, (60, 40)), 'west': (_w(-70, -1.5, .8), _w(-57, -10, .3), 56, (250, 38)), 'treppe': (_w(60, 6, 1.4), _w(54, -12, -2.5), 62, (160, 42)),
    'nw': (_w(-24, 5, .9), _w(-17.5, -2.5, .6), 60, (230, 40)), 'luft': (_w(60, -62, 42), _w(2, -10, 0), 46, (100, 42)),
}


def krone(x, z):
    a = x * EA[0] + z * EA[1]
    return float(np.interp(a, [-46, -39], [-.08, -.45]))


def fuss(x, z):
    """Gehweghöhe vor der Mauer: tiefster Geländepunkt im Umkreis von zwei Metern"""
    from gelaende import hoehe
    return min(hoehe(x + OX + 2.2 * math.cos(i * .7854), z + OZ + 2.2 * math.sin(i * .7854)) for i in range(8))


def ebene(g, P, y, mat='Klinker', **k):
    y = [y] * len(P) if np.isscalar(y) else y
    g.poly(mat, [H(a, b, h) for (a, b), h in zip(P, y)], n=(0, 1, 0), **(k or dict(age=.45, ash=1.0)))


def ring(w, s, br, d, r=0.0):
    """U-förmiger Stufengrundriss vor der Wand w, Ecken mit Radius r gerundet"""
    P = [(s - br, 0)]
    if r > .02:
        r = min(r, d - .02)
        for q, v in ((-1, np.linspace(math.pi, math.pi / 2, 6)), (1, np.linspace(math.pi / 2, 0, 6))):
            P += [(s + q * (br - r) + r * math.cos(t), d - r + r * math.sin(t)) for t in v]
    else:
        P += [(s - br, d), (s + br, d)]
    return [w.xz(a, b) for a, b in P + [(s + br, 0)]]


def treppe(g, w, s, br, y0, y1, n, tr=.30, podest=0.0, weit=0.0, rund=0.0, k=dict(age=.70, ash=0), mat=ST):
    """n Steigungen von y0 hinab auf y1 vor der Wand; die oberste Fläche ist der Altan oder ein Podest"""
    h = (y0 - y1) / n
    for i in range(0 if podest else 1, n):
        d, y = podest + tr * i, y0 - h * i
        P = ring(w, s, br + weit * i, d, rund)
        g.sweep(mat, P, [(-.02, y - h - (.6 if i == n - 1 else .02)), (-.02, y - .045), (0, y - .035), (0, y - .008), (-.010, y), (-tr - .06, y)], **mix(k, .05 * math.sin(i * 5)))
        g.kol([w.xz(s - br - weit * i, 0), w.xz(s - br - weit * i, d), w.xz(s + br + weit * i, d), w.xz(s + br + weit * i, 0)], y1 - .5, y)
    if podest:
        g.poly(mat, [_p(w, s - br + .02, y0 - .001, 0), _p(w, s + br - .02, y0 - .001, 0), _p(w, s + br - .02, y0 - .001, podest - .02), _p(w, s - br + .02, y0 - .001, podest - .02)], n=(0, 1, 0), **k)


# ---------------------------------------------------------------- Stützmauer am Ufer
def ufermauer(g):
    P = [E(*p) for p in MW]
    futtermauer(g, P, krone, alt=(.78, .86, .90), kante=.62, boesch=.045, sims=.16, step=3.0, fuss=fuss)
    # Geländer, auf der Mauerecke durch eine Brüstung aus Quadern ersetzt
    I = lambda L, d=.20: [tuple(q) for q in gehrung_offen(L, d)]
    A = I([E(*p) for p in MW[:3]])
    eisengelaender(g, A, krone(*A[0]) + .02, ho=.98, zier=True, feld=2.1)
    L = I([E(21.35, -24.0 - 3.4 / 70.85 * .3)] + [E(*p) for p in MW[4:]])
    eisengelaender(g, L, [krone(*p) + .02 for p in L], ho=.98, zier=True, feld=2.1)
    k = dict(age=.74, ash=1.0)
    B = [E(24.75, -21.55), E(24.75, -24.0), E(21.35, -24.015)]
    g.sweep(ST, B, [(0, -.47), (0, .54)], **k)
    g.sweep(ST, [E(21.35, -24.015), E(21.35, -23.55), E(24.30, -23.55), E(24.30, -21.55), E(24.75, -21.55)], [(0, YW - .1), (0, .54)], **k)
    R = [E(24.75, -21.55), E(24.75, -24.0), E(21.35, -24.0), E(21.35, -23.55), E(24.30, -23.55), E(24.30, -21.55)]
    g.sweep(ST, R, [(-.02, .54), (.035, .55), (.04, .57), (.04, .65), (.02, .68)], closed=True, age=.92, ash=0)
    for Q in ([(24.79, -21.51), (24.79, -24.04), (24.26, -24.04), (24.26, -21.51)], [(24.27, -24.04), (21.31, -24.04), (21.31, -23.51), (24.27, -23.51)]):
        ebene(g, Q, .68, ST, age=.92, ash=0)
        g.kol([E(a, b) for a, b in Q], YW - .2, .68)


def gehrung_offen(P, d):
    """offener Linienzug, um d nach innen (gegen die Außennormale) versetzt"""
    P = np.array(P, float)
    T = np.diff(P, axis=0)
    T /= np.hypot(T[:, 0], T[:, 1])[:, None]
    N = np.stack([-T[:, 1], T[:, 0]], 1)
    out = [P[0] - N[0] * d]
    for i in range(1, len(P) - 1):
        m = N[i - 1] + N[i]
        out.append(P[i] - m / (m @ m) * 2 * d)
    return out + [P[-1] - N[-1] * d]


# ---------------------------------------------------------------- Altan um den Hauptbau
def altan_(g):
    k = KD_
    AS, AE = Wand([E(AP, BV), E(AP, BP)]), Wand([E(AP, BP), E(-M, BP)])
    d = -.02
    X = [b + BV for b in (2.52, 8.88, 12.06, 15.24)]
    ops = [Op(s, 1.05, -.40, -.08) for s in X]
    for o in ops:
        g.raum = 2
        g.fenster(AS, o, .20, d=0, frame=[(.05, 0), (.05, .015), (0, .015)], mat=ST, cols=2, rows=1, bar=.03, rahmen=.03, glas='GlasHaus', holz='Eisen', **ohne(k))
        g.raum = 0
        gitter_(g, AS, o, -.05, .095)
    g.panel(AS, 0, AS.L, -1.3, -.02, ops, d=0, mat=ST, **k)
    for P in ([E(17.3, BV), E(AP, BV)], [E(AP, BP), E(-M - .04, BP), E(-M - .04, -14.2)]):
        g.sweep(ST, P, [(0, -1.3), (0, -.02)], **k)
    g.sweep(ST, [E(17.3, BV), E(AP, BV), E(AP, BP), E(-M - .04, BP), E(-M - .04, -14.2)], [(-.02, -.02), (.035, -.012), (.04, .0), (.04, .115), (.025, YP), (-.42, YP + .001)], **ohne(k, .06))
    ebene(g, [(17.1, BV - .2), (AP - .2, BV - .2), (AP - .2, -HT), (17.1, -HT)], YP, 'Platten', age=.55, ash=1.0)
    ebene(g, [(-M, -HT + .1), (AP - .2, -HT + .1), (AP - .2, BP + .2), (-M, BP + .2)], YP, 'Platten', age=.55, ash=1.0)
    g.kol([E(17, BV), E(AP, BV), E(AP, BP), E(17, BP)], -1.3, YP)
    g.kol([E(-M, -HT), E(17, -HT), E(17, BP), E(-M, BP)], -1.3, YP)
    treppe(g, AS, 6.75 + BV, 1.25, YP, YW, 5, .30, weit=.16, rund=.34)
    treppe(g, AE, AP, 1.42, YP, YW, 5, .30)
    # schlankes Geländer an der Altankante, vor den Treppen offen
    for w, L in ((AS, ((.9, 6.75 + BV - 1.3), (6.75 + BV + 1.3, AS.L - .1))), (AE, ((.1, AP - 9.4),))):
        for a, b in L:
            n = max(1, round((b - a) / 1.9))
            for i in range(n + 1):
                s = a + (b - a) * i / n
                balken(g, _p(w, s, YP, -.12), (_p(w, s, 0, -.12)[0] + 1e-4, YP + .78, _p(w, s, 0, -.12)[2]), .035, .035)
            balken(g, _p(w, a, YP + .79, -.12), _p(w, b, YP + .79, -.12), .045, .014)
    # Podest und Stufen der Nordwesttür
    treppe(g, Wand([E(-M, -HT), E(-M, 0)]), HT - 2.52, 1.30, YP, -.82, 6, .30, podest=1.05, weit=0, k=dict(age=.78, ash=0))


def platzseite(g):
    """verwitterte Pfeiler mit dem Puter, Glasschirm, Eisengitter vor dem Lindenhof"""
    k = dict(age=.90, ash=0)
    for a, b, h in ((AP - .36, BV + .02, .86), (25.45, -.55, .66)):
        P = [E(a - .40, b + .40), E(a + .40, b + .40), E(a + .40, b - .40), E(a - .40, b - .40)]
        g.sweep(ST, P, [(.05, -1.3), (.05, -.42), (.0, -.38), (0, h - .16), (.05, h - .13), (.055, h - .02), (.03, h), (-.42, h + .02)], closed=True, **k)
        g.kol(P, -1.3, h)
    x, z = E(AP - .36, BV + .02)
    w = Wand([E(0, 0), E(1, 0)])
    g.fig('do_truthahn', x, .88, z, w.yaw(0) - math.radians(20), .92, 'Kupfer')
    f = Wand([E(17.55, BV - .22), E(20.2, BV - .22)])
    g.box(f, .06, f.L - .06, YP + .10, YP + .92, -.006, .006, 'Milchglas', faces='flrtb', **N0)
    g.rect(Wand([f.xz(f.L, 0), f.xz(0, 0)]), .06, f.L - .06, YP + .10, YP + .92, .006, 'Milchglas', **N0)
    for s in (.03, f.L / 2, f.L - .03):
        balken(g, _p(f, s, YP), (_p(f, s, 0)[0] + 1e-4, YP + 1.0, _p(f, s, 0)[2]), .035, .035, 'Edelstahl')
    P = [E(25.9, -.45), E(43.5, -.6), E(43.0, -11.9)]
    g.sweep(ST, P, [(.11, -1.1), (.11, -.42), (.09, -.40), (-.11, -.40), (-.11, -1.1)], age=.8, ash=0)
    eisengelaender(g, P, -.40, ho=.88, zier=True, feld=2.0)
    rng = np.random.default_rng(31)
    for i in range(8):
        a = 27.0 + i * 2.08
        blumenkasten(g, E(a, -.62), E(a + 1.25, -.63), .12, rng, br=.19, ho=.17)


def wege(g):
    """Klinkerweg am Altan entlang, Uferweg, obere Terrasse am Gang und die runde Terrasse vor dem Pavillon"""
    ebene(g, [(AP - .1, .15), (24.95, .15), (24.95, -21.7), (AP - .1, -21.7)], YW)
    ebene(g, [(-39, BP + .1), (24.35, BP + .1), (24.35, -23.6), (-39, -23.75)], YW)
    ebene(g, [(-39, -17.6), (-M, -17.6), (-M, BP + .15), (-39, BP + .15)], YW)
    ebene(g, [(24.9, -21.45), (43.6, -21.55), (43.6, -19.2), (24.9, -19.2)], YW)
    ebene(g, [(-46, -17.6), (-39, -17.6), (-39, -23.75), (-46, -23.75)], [YO, YW, YW, YO])
    ebene(g, [(-46, -14.0), (-M, -14.1), (-M, -17.62), (-46, -17.62)], YO)
    ebene(g, [(-46, -13.7), (-46, -23.75), (-49.55, -23.2), (-53.4, -21.8), (-55.9, -20.2), (-57.8, -18.2), (-59.2, -16.3), (-60.25, -12.4), (-60.65, -7.75), (-55.6, -8.1), (-56.3, -12.2)], YO)
    # Absatz zwischen oberer Terrasse und Uferweg
    w = Wand([E(-M, -17.62), E(-39, -17.62)])
    k = dict(age=.80, ash=1.0)
    g.sweep(ST, [w.xz(0), w.xz(w.L)], [(0, -1.2), (0, -.27)], **k)
    g.sweep(ST, [w.xz(0), w.xz(w.L)], [(-.02, -.27), (.03, -.262), (.035, -.25), (.035, -.145), (.02, YO + .005), (-.36, YO + .006)], **ohne(k, .06))
    g.kol([E(-46, -14), E(-M, -14), E(-M, -17.62), E(-46, -17.62)], -1.2, YO)
    for a in (-22.0, -33.5):
        treppe(g, w, -M - a, 1.5, YO, YW, 3, .32)
    # Stufen am Südrand der runden Terrasse
    v = Wand([E(-61.2, -7.6), E(-55.75, -8.2)])
    for i in range(4):
        y = YO + .02 - .19 * i
        g.sweep(ST, [v.xz(-.05 * i, .02 + .34 * i), v.xz(v.L - .1, .02 + .34 * i)], [(0, y - .21 - (.6 if i == 3 else 0)), (0, y - .03), (-.015, y), (-.42, y), (-.42, y - .21 - (.6 if i == 3 else 0))], caps=True, age=.84, ash=0)
    eisengelaender(g, [v.xz(.12, -.12), v.xz(v.L - .25, -.12)], YO + .03, ho=.95, zier=True, feld=1.9)


# ---------------------------------------------------------------- Schankpavillon auf der Mauerecke
def kiosk(g):
    a0, a1, b0, b1 = 43.8, 47.7, -14.3, -19.45
    k = dict(age=.36, ash=1.0)
    P = [E(a0, b0), E(a1, b0), E(a1, b1), E(a0, b1)]
    g.sweep(ST, P, [(.19, -5.4), (.0, -.10)], closed=True, **k)
    g.sweep(ST, P, [(0, -.10), (.02, -.09), (.02, .02), (-.3, .03)], closed=True, **ohne(k, .1))
    g.kol(P, -5.4, 3.3)
    D = 'BlechDunkel'
    # Tür und Schlitze in der Treppenseite
    T_ = Wand([E(a1, b0), E(a1, b1)])
    s = 2.72
    g.box(T_, s - .72, s + .72, -5.0, -2.12, .0, .185, 'TuerGrau', faces='flrtb', **N0)
    for q in (-1, 1):
        for j in range(4):
            y = -4.10 + j * .46
            g.box(T_, s + q * .22 - .14, s + q * .22 + .14, y, y + .32, .18, .190, 'GlasHaus', faces='f', **N0)
            g.sweep('TuerGrau', [(s + q * .22 - .14, y), (s + q * .22 - .14, y + .32), (s + q * .22 + .14, y + .32), (s + q * .22 + .14, y)], [(.03, .185), (.03, .203), (0, .203), (0, .186)], w=T_, plane='v', closed=True, **N0)
    for q in (-1, 1):
        g.box(T_, s + q * .66 - .06, s + q * .66 + .06, -5.0, -2.06, .15, .225, 'TuerGrau', faces='flrtb', **N0)
    g.box(T_, s - .74, s + .74, -2.18, -2.02, .10, .235, 'TuerGrau', faces='flrtb', **N0)
    for s in (1.60, 2.55, 3.50):
        g.box(T_, s - .11, s + .11, -1.58, -.84, .0, .066, 'Eisen', faces='flrtb', **N0)
        for j in range(9):
            y = -1.55 + j * .08
            g.box(T_, s - .10, s + .10, y, y + .035, .06, .078, 'EisenHell', faces='ftb', **N0)
        g.box(T_, s - .15, s + .15, -1.64, -1.58, .03, .13, ST, faces='flrtb', **ohne(k))
    # Glaswände zwischen Stahlstützen
    R = [P[0], P[1], P[2], P[3], P[0]]
    for i in range(4):
        w = Wand([R[i], R[i + 1]])
        d = -.10
        g.box(w, .0, w.L, .03, .20, d - .05, d + .05, D, faces='ftb', **N0)
        g.box(w, .0, w.L, 2.98, 3.32, d - .05, d + .06, D, faces='ftb', **N0)
        n = 3
        for j in range(n + 1):
            s = .10 + (w.L - .20) * j / n
            g.box(w, s - .085, s + .085, .03, 3.10, d - .05, d + .07, D, faces='flr', **N0)
        for j in range(n):
            s0, s1 = .10 + (w.L - .20) * j / n + .085, .10 + (w.L - .20) * (j + 1) / n - .085
            tuer_ = i == 3 and j == 1
            g.raum = 4
            g.rect(w, s0, s1, .20, 2.98, d - .01, 'GlasHaus', **N0)
            g.raum = 0
            if not tuer_:
                g.box(w, s0, s1, .20, .92, d - .01, d + .02, 'SprosseWeiss', faces='ft', **N0)
            g.sweep('SprosseWeiss', [(s0, .20), (s0, 2.98), (s1, 2.98), (s1, .20)], [(0, d + .035), (-.05, d + .035), (-.05, d - .01)], w=w, plane='v', closed=True, **N0)
            m = (s0 + s1) / 2
            g.box(w, m - .018, m + .018, .92, 2.98, d - .01, d + .028, 'SprosseWeiss', faces='flr', **N0)
            for y in (.92, 1.58, 2.28):
                g.box(w, s0, s1, y - .018, y + .018, d - .01, d + .030, 'SprosseWeiss', faces='ftb', **N0)
    # Zeltdach mit runden Gauben
    e, y0, ys = .36, 3.42, 5.70
    g.sweep(D, P, [(-.12, 3.28), (.02, 3.30), (.05, 3.36), (e - .05, 3.36), (e, 3.40), (e, 3.49), (e - .03, 3.50), (e - .10, 3.45)], closed=True, **N0)
    c = E((a0 + a1) / 2, (b0 + b1) / 2)
    f = 1.05 / 2                                                       # kurzer First, weil der Grundriss kein Quadrat ist
    am = (a0 + a1) / 2
    F0, F1 = H(am, (b0 + b1) / 2 + f, ys), H(am, (b0 + b1) / 2 - f, ys)
    C = [H(a0 - e, b0 + e, y0), H(a1 + e, b0 + e, y0), H(a1 + e, b1 - e, y0), H(a0 - e, b1 - e, y0)]
    k = dict(age=.4, ash=0)
    for Q in ([C[0], C[1], F0], [C[1], C[2], F1, F0], [C[2], C[3], F1], [C[3], C[0], F0, F1]):
        g.dach(DA, Q, **k)
    for A, B in ((C[0], F0), (C[1], F0), (C[2], F1), (C[3], F1), (F0, F1)):
        balken(g, (A[0], A[1] + .012, A[2]), (B[0], B[1] + .012, B[2]), .09, .045, D)
    g.lathe(D, c, [(.08, ys), (.05, ys + .10), (.09, ys + .18), (.02, ys + .30), (0, ys + .42)], 8, **N0)
    for i in range(4):
        w = Wand([R[i], R[i + 1]])
        t = np.array(w.xz(1)) - np.array(w.xz(0))
        n = np.array(w.xz(0, 1)) - np.array(w.xz(0))
        m = np.array(w.xz(w.L / 2, -.62))
        y = 4.42
        A_ = np.linspace(0, 2 * math.pi, 15)
        V = np.array([[(m[0] + t[0] * .235 * math.cos(x) + n[0] * u, y + .235 * math.sin(x), m[1] + t[1] * .235 * math.cos(x) + n[1] * u) for u in (.16, -1.1)] for x in A_])
        N = np.array([[(t[0] * math.cos(x), math.sin(x), t[1] * math.cos(x))] * 2 for x in A_])
        g.grid(D, V, N, V[..., [0, 1]], **N0)
        g.scheibe(w, w.L / 2, y, [(.235, -.62 + .16), (.17, -.62 + .165), (.165, -.62 + .10), (0, -.62 + .10)], 14, D, **N0)
        vor, g.grp = g.grp, 'nah'
        L = 2.1 + (w.L if i % 2 else w.L) * 0
        for j in range(1, 8):                                          # Falze
            u = -e + (w.L + 2 * e) * j / 8
            r = min(1, (u + e) / (w.L / 2 + e - (f if i % 2 else 0)), (w.L + e - u) / (w.L / 2 + e - (f if i % 2 else 0)))
            dd = e - ((a1 - a0) / 2 + e if i % 2 else (b0 - b1) / 2 - f + e) * r
            balken(g, _p(w, u, y0 + .01, e), _p(w, u, y0 + (ys - y0) * r + .01, dd), .02, .03, D)
        g.grp = vor
    # Der Vorplatz endet an der Mauerkrone (30 cm tiefer), bis zur Außenkante gezogen hing er frei über der Ufertreppe
    ar = 46.76
    ebene(g, [(43.0, -11.8), (ar, -11.8), (ar, b0 + .02), (43.0, b0 + .02)], -.02, 'Klinker')
    g.poly(ST, [H(ar, -11.8, -.50), H(ar, b0 + .02, -.50), H(ar, b0 + .02, -.02), H(ar, -11.8, -.02)], n=(float(EA[0]), 0, float(EA[1])), age=.7, ash=1.0)


# ---------------------------------------------------------------- Treppe zum Terrassenufer
def ufertreppe(g):
    n, tr, y0, y1, b0 = 26, .42, -.45, -4.40, -4.30
    h = (y0 - y1) / n
    a0, a1 = 47.35, 66.85
    for i in range(n):
        y, b = y0 - h * i, b0 - tr * i
        g.sweep(ST, [E(a1, b), E(a0, b)], [(0, y - h - (.5 if i == n - 1 else .02)), (0, y - .03), (.018, y - .025), (.018, y - .006), (.008, y), (-tr - .03, y)], age=.52 + .12 * math.sin(i * 3.7), ash=0)
        g.kol([E(a0, b + tr + .1), E(a1, b + tr + .1), E(a1, b), E(a0, b)], y - .4, y)
    ebene(g, [(a0, b0 - .02), (a1, b0 - .02), (a1, -2.6), (a0, -2.6)], y0 + .002, 'Platten', age=.5, ash=1.0)
    k = dict(age=.72, ash=1.0)
    # Mauer am Lindenhof (Geländer) und Wange der Brücke
    for P, yo, gel in (([E(47.2, -3.4), E(47.2, -14.3)], -.30, True), ([E(a1, -19.4), E(a1, -3.6)], -.05, False)):
        g.sweep(ST, P, [(0, -5.2), (0, yo - .22)], **k)
        g.sweep(ST, P, [(-.02, yo - .22), (.07, yo - .20), (.08, yo - .18), (.08, yo - .03), (.05, yo), (-.45, yo), (-.45, yo - .5)], caps=True, **ohne(k, .10))
        L = gehrung_offen(P, .18)
        eisengelaender(g, [tuple(p) for p in L], yo, ho=.96, zier=True, feld=2.0)
        Q = [P[0], P[1], tuple(gehrung_offen(P, .45)[1]), tuple(gehrung_offen(P, .45)[0])]
        g.kol(Q, -5.2, yo + .9)
    for a in (53.6, 60.4):                                             # Handläufe teilen den breiten Lauf
        b, y = b0 - tr * (n - 1), y1 + h
        g.tube('Eisen', [H(a, b0 + .35, y0 + .92), H(a, b0, y0 + .92), H(a, b, y + .92), H(a, b - .35, y + .80)], .024, 6, **N0)
        for t in np.linspace(0, 1, 7):
            stab(g, H(a, b0 + (b - b0) * t - .02, y0 + (y - y0) * t - .05), H(a, b0 + (b - b0) * t - .02, y0 + (y - y0) * t + .92), .019, 6)


# ---------------------------------------------------------------- Ausstattung
def ausstattung(g):
    rng = np.random.default_rng(1911)
    vor, g.grp = g.grp, 'nah'
    for b in (-2.6, -4.4, -9.6, -11.6, -13.6, -15.6, -17.6):
        x, z = E(19.1 + rng.uniform(-.15, .15), b)
        tisch(g, x, z, YP, rng)
    for a in np.arange(19.4, -37, -2.15):
        if abs(a) > 2.6:
            x, z = E(a, -22.55 + rng.uniform(-.1, .1))
            tisch(g, x, z, YW, rng)
    for a in (14.2, 11.6, -10.6, -12.8, -15.2):
        x, z = E(a, -19.6)
        tisch(g, x, z, YP, rng)
    for a in np.arange(-19.5, -56, -2.3):
        x, z = E(a, -16.2 if a > -44 else -17.6)
        tisch(g, x, z, YO, rng)
    g.grp = vor
    for a, b, y, r, zu in ((19.2, -3.5, YP, 1.45, 0), (19.2, -10.6, YP, 1.45, 0), (19.2, -15.6, YP, 1.45, 0), (17.3, -22.5, YW, 1.5, 0), (10.8, -22.5, YW, 1.5, 0), (4.6, -22.5, YW, .3, 1), (-4.6, -22.5, YW, .3, 1), (-10.8, -22.5, YW, .3, 1),
                            (-17.4, -22.5, YW, .3, 1), (-24, -22.5, YW, .3, 1), (-30.4, -22.5, YW, .3, 1), (-26.6, -16.4, YO, .3, 1), (-37.6, -16.4, YO, .3, 1), (-48, -18, YO, 1.5, 0), (-53, -17, YO, 1.5, 0)):
        x, z = E(a, b)
        schirm(g, x, z, y, r, bool(zu), 'SchirmHell')
    # Kästen auf der Altankante zur Elbe, Kübel an den Treppen
    for a in (18.6, 16.4, 13.2, 11.0, -10.8, -13.0, -15.4):
        blumenkasten(g, E(a, BP + .28), E(a - 1.3, BP + .28), YP, rng, br=.24, ho=.22)
    for a, b, y in ((AP + .42, -6.75 + 2.35, YW), (AP + .42, -6.75 - 2.35, YW), (2.15, BP - .4, YW), (-2.15, BP - .4, YW), (-18.6, -3.7, -.80), (-38.4, -3.1, -.82), (-37.4, -3.1, -.82)):
        x, z = E(a, b)
        kuebel(g, x, z, y, rng)
    # Glasschirme und Kübel vor dem Gang zum Theaterplatz
    y = -.82
    P = [E(-36.2, -4.4), E(-36.2, -.9), E(-21.2, -.9), E(-21.2, -4.6)]
    for p, q in zip(P[:-1], P[1:]):
        w = Wand([p, q])
        n = max(1, round(w.L / 1.6))
        for i in range(n):
            s0, s1 = w.L * i / n + .05, w.L * (i + 1) / n - .05
            if abs(s0 + .7 - w.L / 2) < .9 and w.L > 10:
                continue                                               # Zugang
            for v in (w, Wand([q, p])):
                a, b = (s0, s1) if v is w else (w.L - s1, w.L - s0)
                g.rect(v, a, b, y + .12, y + 1.05, .008, 'Milchglas', **N0)
        for i in range(n + 1):
            x, z = w.xz(w.L * i / n)
            balken(g, (x, y - .05, z), (x + 1e-4, y + 1.12, z), .04, .04, 'Edelstahl')
    for a in (-35.2, -33.4, -24.4, -22.6):
        blumenkasten(g, E(a, -.55), E(a + 1.2, -.55), y, rng, br=.34, ho=.34)
    # Poller mit Ketten um die Pavillonecke
    B = [(-52.0, 5.2), (-54.6, 4.7), (-56.9, 3.7), (-58.9, 2.4), (-60.4, 1.1), (-61.9, -.8), (-62.9, -3.1), (-63.6, -5.3), (-64.0, -7.4), (-64.1, -9.6), (-64.0, -11.7), (-63.5, -13.9), (-62.8, -15.8)]
    from gelaende import hoehe
    Q = [E(*p) for p in B]
    Y = [hoehe(x + OX, z + OZ) for x, z in Q]
    for (x, z), y in zip(Q, Y):
        poller(g, x, z, y)
    for i, j in zip(range(len(Q) - 1), range(1, len(Q))):
        kette(g, (Q[i][0], Y[i] + .64, Q[i][1]), (Q[j][0], Y[j] + .64, Q[j][1]))


def bau():
    g = Geo()
    for f in (ufermauer, altan_, platzseite, wege, kiosk, ufertreppe, ausstattung):
        f(g)
    return g


def strahler():
    return [(H((43.8 + 47.7) / 2, -16.9, 2.6), 60)]
