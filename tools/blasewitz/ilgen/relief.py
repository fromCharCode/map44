"""Giebelreliefs der Villa Ilgen. garten(): Siegesgöttin mit Kränzen zwischen Landbau und Krieg; preller(): thronende Landesmutter zwischen Gewerbe und Künsten.

Gelenkpunkte nach den Fotos 587, 588 und 1615, 1617 (Kalispera Dell) und "die Villa Ilgen" (Dguendel) abgelesen, alle Personen in langen Gewändern."""
import os

from figur import *  # noqa: F401,F403
from netz import st

STEIN, EISEN = "IlgenRelief", "Eisengrau"
KARTE = (2048, 612)              # Bildpunkte je Relief; beide liegen in einer Karte untereinander
WEIT = dict(garten=3.55, preller=2.80)      # halbe Breite des Ausschnitts in Metern
OBEN = dict(garten=1.86, preller=1.66)
F = st(0.45, 0.0, 0.9)
VORN, HOCH = (0, 0, 1), (0, 1, 0)


def fluegel(s, rand, wurzeln, spitzen, wurzeln2, spitzen2, z=.10, w=.036):
    """Flügel der rechten (s = 1) oder linken Bildseite: Rand mit Deckfedern, zwei Reihen Schwungfedern"""
    m = lambda P: [(s * a, b) for a, b in P]          # noqa: E731
    rand, wurzeln, spitzen, wurzeln2, spitzen2 = (m(P) for P in (rand, wurzeln, spitzen, wurzeln2, spitzen2))

    def fn(p):
        d = None
        for A, B, br, zz in ((wurzeln, spitzen, w, z), (wurzeln2, spitzen2, w * .95, z + .035)):
            for a, b in zip(A, B):
                e = feder(p, a, b, br, zz, kipp=.22 * s)
                d = e if d is None else smin(d, e, .003)
        x = -p[:, 0] * s
        r = kette(p * V3(1, 1, 1.4), [q(a, b, (z + .05) * 1.4) for a, b in rand], [.075] + [.085] * (len(rand) - 2) + [.06], .05) / 1.2
        d = smin(d, r - .013 * schuppen(x, p[:, 1] + .5 * x, .046), .01)
        return smin(d, kette(p, [q(a * 1.0 + s * .010, b + .055, z + .07) for a, b in rand], [.026] * len(rand), .03), .012)
    P = np.array(rand + spitzen + wurzeln)
    return Form(fn, (-P[:, 0].max() - .12, P[:, 1].min() - .08, -(z + .22)), (-P[:, 0].min() + .12, P[:, 1].max() + .15, .02))


def kranz(X, Y, Z, r=.075, seed=0):
    """Lorbeerkranz, flach von vorn gesehen"""
    w = np.linspace(0, 2 * np.pi, 15)[:-1]
    O, D, N = [], [], []
    for i, a in enumerate(w):
        c, s = np.cos(a), np.sin(a)
        for k, (h, o) in enumerate(((.5, 1), (-.45, .4), (.1, 1.0))):
            O.append((X + r * c, Y + .42 * r * s, Z + r * s * -.5))
            D.append((-s + h * c, .42 * c + h * .7, -.5 * c + .5))
            N.append((c * .5, .7 + .3 * k, .9))
    return laub(O, D, N, .072, .017, STEIN, F)


def garbe(p):
    """Ährengarbe: Halme laufen schräg von oben rechts, die Ähren hängen nach links unten"""
    d = None
    for i in range(13):
        u = i / 12 - .5
        a, b = q(-.375 + .06 * u, .42 - .10 * u, .30 + .05 * np.cos(u * 3)), q(-.535 + .035 * u, .275 - .055 * u, .38 + .03 * np.cos(u * 3))
        w = np.radians(222 + 62 * u + 5 * np.sin(i * 2.4))
        l = .245 + .03 * np.sin(i * 1.7)
        c = b + q(np.cos(w), np.sin(w), .05) * l * .5
        e = b + q(np.cos(w) , np.sin(w) - .10, .02) * l
        h = kette(p, (a, b, c), (.013, .010, .008), .01)
        t, wi = laengs(p, c, e)
        h = smin(h, kapsel(p, c, e, .019, .009) - .0055 * np.abs(np.sin(t * 15)) - .003 * np.cos(wi * 4), .006)
        d = h if d is None else smin(d, h, .004)
    return smin(d, kapsel(p, q(-.575, .315, .43), q(-.500, .235, .43), .024) - .005 * np.sin(p[:, 0] * 260), .008)


def sichel(p):
    x, y = -p[:, 0] + .465, p[:, 1] - .125
    r = np.hypot(x, y)
    w = np.arctan2(y, x)
    d = np.maximum(np.hypot((r - .085), (p[:, 2] + .36)) - np.interp(w, [-3.1, -1.5, 1.6, 2.6], [.006, .022, .017, .010]), 0 * r - 1)
    return smin(smax(d, np.where((w > 2.55), .02, -.02), .004), kapsel(p, q(-.545, .085, .36), q(-.61, .055, .38), .014, .017), .006)


def korb(p):
    """Flechtkorb mit Trauben und Obst"""
    x, y, z = -p[:, 0] + 2.415, p[:, 1], -p[:, 2] - .20
    r = np.hypot(x, z)
    w = np.arctan2(x, z)
    b = .085 + .24 * (y - .13)
    d = np.maximum((r - b) * .9 - .006 * np.sin(w * 14) * np.sin(y * 95), np.maximum(.13 - y, y - .335))
    d = smin(d, np.hypot(r - .138, y - .335) - .013, .006)
    g = np.random.default_rng(5)
    for i in range(26):
        a, h = g.uniform(-1.5, 1.5), g.uniform(0, 1)
        c = V3(-(-2.415 + .115 * np.sin(a) * (1 - .55 * h)), .36 + .125 * h, -(.20 + .10 * np.cos(a) * (1 - .5 * h)))
        d = smin(d, np.linalg.norm(p - c, axis=1) - g.uniform(.022, .038), .005)
    for i in range(17):                                     # Traube hängt über den Rand
        h = i / 16
        a = i * 2.4
        c = V3(2.39 + .042 * np.cos(a) * (1 - .75 * h), .375 - .17 * h, -(.335 + .022 * np.sin(a)))
        d = smin(d, np.linalg.norm(p - c, axis=1) - .0185, .003)
    return d


def schild(p):
    """Rundschild mit Buckel und Rand"""
    x, y, z = -p[:, 0] - 1.405, p[:, 1] - .525, -p[:, 2] - .19
    r = np.hypot(x / .245, y / .285)
    d = np.maximum((r - 1) * .245, np.abs(z) - .030)
    d = smin(d, np.maximum(np.abs(r - .90) * .25 - .022, np.abs(z - .035) - .020), .012)
    b = ell(np.stack([x, y, z], 1), V3(0, 0, .02), V3(.165, .195, .115))
    u = x * .82 - -y * -.57                                  # quer zum Schriftband
    b = b + .006 * (np.abs(np.abs(x * .82 + y * .57 - .012) - .046) < .0045)
    return smin(d, b, .008)


def helm(p):
    """abgelegter Helm mit Rossschweif"""
    c = q(1.715, .215, .30)
    t = rot_z(p - c, -.35)
    d = ell(t, V3(0, 0, 0), V3(.112, .125, .13))
    d = smax(d, -.085 - t[:, 1], .012)
    d = smin(d, np.maximum(np.hypot(t[:, 0] / 1.25, t[:, 2]) - .135, np.abs(t[:, 1] + .080) - .014), .02)
    X, Y = -p[:, 0] - 1.715, p[:, 1] - .215                  # Kamm: Bogen über der Kalotte, vorn breit, zum Nacken schmaler, mit Haarstrichen
    r, a = np.hypot(X, Y), np.mod(np.arctan2(Y, X) - .80 + np.pi, 2 * np.pi) - np.pi
    b = .040 - .006 * a
    k = np.maximum(np.hypot(np.maximum(np.abs(r - .168) - b * .55, 0), np.abs(p[:, 2] + .30) * .8) - b * .55, (np.abs(a) - 1.75) * .16)
    d = smin(d, np.maximum(np.abs(r - .128) - .014, np.maximum(np.abs(p[:, 2] + .30) - .020, (np.abs(a) - 1.70) * .13)), .006)      # Steg
    return smin(d, k - .0045 * np.sin(a * 62 + 9 * (r - .168)), .005)


def schwert(p):
    d = kasten(p, q(.685, .385, .47), (.040, .255, .020), .008) - .004 * (np.abs(p[:, 0] + .685) < .008)
    d = smin(d, kasten(p, q(.685, .655, .47), (.062, .016, .026), .006), .004)
    d = smin(d, kapsel(p, q(.685, .66, .47), q(.685, .83, .47), .017) - .003 * np.sin(p[:, 1] * 220), .004)
    d = smin(d, np.linalg.norm(p - q(.685, .855, .47), axis=1) - .034 - .004 * np.cos(np.arctan2(p[:, 0] + .685, p[:, 1] - .855) * 8), .006)
    r = np.hypot(-p[:, 0] - .665, p[:, 1] - .115)
    return smin(d, np.maximum(np.abs(r - .030) - .012, np.abs(p[:, 2] + .47) - .022), .008)


def fackel(p):
    a, b, c = q(-1.165, .475, .34), q(-1.375, .690, .40), q(-1.505, .810, .40)
    d = kapsel(p, a, b, .015, .018)
    t, w = laengs(p, b, c)
    d = smin(d, kapsel(p, b, c, .024, .056) - .007 * np.cos(w * 7 + t * 2.5), .012)
    d = smin(d, kapsel(p, q(-1.485, .792, .40), q(-1.50, .806, .40), .062), .006)
    f = kette(p, (q(-1.515, .825, .40), q(-1.555, .880, .39), q(-1.545, .925, .38)), (.040, .026, .004), .02) - .006 * np.sin(p[:, 1] * 120 + p[:, 0] * 90)
    f = smin(f, bahn(p, (q(-1.42, .735, .36), q(-1.30, .735, .33), q(-1.18, .700, .28), q(-1.08, .690, .22)), (.040, .040, .030, .006), 5, .30, 1), .02)
    return smin(d, f, .008)


def zweig(P, l=.085, z=.36, n=9):
    O, D, N = [], [], []
    P = np.array(P, float)
    for i in range(n):
        u = i / (n - 1) * (len(P) - 1)
        j = min(int(u), len(P) - 2)
        c, t = P[j] + (P[j + 1] - P[j]) * (u - j), P[j + 1] - P[j]
        t = t / np.linalg.norm(t)
        for s in (-1, 1):
            O.append((*c, z))
            D.append((*(t * .8 + np.array([-t[1], t[0]]) * s * .8), .15))
            N.append((0, .2, 1))
    return laub(O, D, N, l, .017, STEIN, F)


def saeumung(p, zuege):
    """Tuchzüge am Boden und über den Knien"""
    d = None
    for P, r, n, ph in zuege:
        e = bahn(p, [q(*w) for w in P], r, n, .20, ph)
        d = e if d is None else smin(d, e, .02)
    return d


def tuecher(zuege):
    P = np.array([w for z in zuege for w in z[0]])
    r = max(max(z[1]) for z in zuege) * 1.3
    return Form(lambda p: saeumung(p, zuege), (-P[:, 0].max() - r, P[:, 1].min() - r, -P[:, 2].max() - r), (-P[:, 0].min() + r, P[:, 1].max() + r, -P[:, 2].min() + r))


def kasten_(c, h, r=.01):
    return lambda p: kasten(p, q(*c), h, r)


def form(fn, x0, x1, y0, y1, z1):
    return Form(fn, (-x1, y0, -z1), (-x0, y1, .02))


def garten_teile():
    sieg = fig(1.76, 31, (0, .755, .20), (0, 1.145, .17), {1: ((-.49, 1.125, .24), (-.725, 1.245, .30), (-1, .10, .15), (0, 1, .3), .55), -1: ((.47, 1.120, .24), (.690, 1.265, .30), (1, .10, .15), (0, 1, .3), .55)},
               {1: ((-.165, .69, .58), (-.125, .14, .42), (0, -.2, 1)), -1: ((.165, .73, .60), (.165, .16, .52), (.1, -.2, 1))}, (-.005, 1.545, .25), "frau", saum=1.0, weit=.030, sitzt=True, frau=True, aermel=.86, blick=(.16, .10, .05), bein=False)
    ernte = fig(1.68, 32, (-.80, .34, .22), (-.865, .700, .20), {1: ((-1.125, .555, .30), (-1.345, .655, .38), (-.7, .75, .1), (-.5, -.3, .8), .95), -1: ((-.585, .575, .28), (-.500, .345, .36), (.05, -1, .1), (.5, 0, .8), .35)},
                {1: ((-1.215, .40, .38), (-1.640, .175, .30), (-1, -.2, .2)), -1: ((-1.170, .245, .50), (-1.610, .085, .44), (-1, -.1, .3))}, (-.905, 1.045, .24), "frau", quer=(-.95, -.12, .25), querb=(-.75, .1, .6), saum=.92, weit=.022, sitzt=True, frau=True, aermel=.60, blick=(-.05, -.42, .06))
    junge = fig(1.15, 33, (-2.09, .215, .17), (-1.975, .385, .17), {1: ((-2.185, .430, .26), (-2.300, .460, .32), (-1, .1, .1), (0, .9, .4), .4), -1: ((-1.755, .270, .26), (-1.855, .350, .36), (-.5, .8, .2), (.4, .2, .8), .9)},
                {1: ((-2.315, .165, .25), (-2.550, .070, .22), (-1, -.3, .3)), -1: ((-2.290, .110, .38), (-2.090, .055, .42), (1, 0, .3))}, (-1.885, .635, .22), "juengling", quer=(-.82, .45, .1), querb=(-.6, .5, .5), sitzt=True, blick=(-.02, .10, -.06), **KIND)
    krieger = fig(1.70, 34, (.835, .335, .20), (.835, .705, .19), {1: ((.545, .565, .30), (.665, .700, .42), (.35, .5, .8), (-.7, .3, .6), .95), -1: ((1.145, .640, .16), (1.355, .775, .17), (.3, .75, .3), (0, .3, -1), .75)},
                  {1: ((1.215, .285, .44), (1.590, .110, .36), (1, -.25, .3)), -1: ((1.215, .545, .46), (1.110, .105, .50), (.35, -.25, 1))}, (.855, 1.055, .22), "euripides", quer=(-1, -.03, .15), querb=(-.9, 0, .5), klasse=Krieger, saum=.80, weit=.012, sitzt=True, aermel=.55, blick=(-.05, .45, -.05))
    knabe = fig(1.15, 35, (2.175, .225, .17), (2.030, .385, .18), {1: ((2.245, .365, .26), (2.410, .290, .30), (.9, -.3, .2), (.2, .9, .3), .8), -1: ((1.860, .480, .22), (1.755, .550, .26), (-.6, .7, .1), (-.5, .2, .8), .95)},
                {1: ((2.385, .165, .28), (2.610, .070, .24), (1, -.3, .1)), -1: ((2.370, .115, .38), (2.540, .055, .40), (1, -.2, .2))}, (2.015, .625, .20), "juengling", quer=(.82, .45, .1), querb=(.6, .6, .5), sitzt=True, blick=(.0, 2.55, .05), **KIND)
    T = [(*x, STEIN, F) for x in [*leute(sieg, ziel=2300, kopfziel=950), *leute(ernte, ziel=2100, kopfziel=850), *leute(junge, ziel=1100, kopfziel=650), *leute(krieger, ziel=2300, kopfziel=950), *leute(knabe, ziel=1100, kopfziel=450)]]
    R = ((.140, 1.27), (.185, 1.455), (.290, 1.500), (.400, 1.415), (.480, 1.270))
    W, S = ((.36, 1.20), (.40, 1.21), (.44, 1.22), (.47, 1.22), (.49, 1.21), (.50, 1.20), (.51, 1.20)), ((.275, .87), (.355, .82), (.435, .79), (.515, .775), (.590, .785), (.665, .815), (.725, .89))
    W2, S2 = ((.26, 1.22), (.31, 1.24), (.37, 1.24), (.43, 1.24), (.47, 1.24), (.50, 1.24)), ((.240, 1.00), (.325, .965), (.415, .945), (.500, .95), (.585, .975), (.660, 1.03))
    for s in (-1, 1):
        T.append((fluegel(s, R, W, S, W2, S2), .0085, 900, STEIN, F))
    f = lambda fn, *k, z=.010, n=300, m=STEIN: T.append((form(fn, *k), z, n, m, F))          # noqa: E731
    T += [(haarkranz(c, r, dick=d), .007, 220, STEIN, F) for c, r, d in (((-.905, 1.105, .235), .096, .013), ((-1.885, .690, .215), .088, .013), ((2.015, .680, .205), .088, .012))]
    T.append((blattkrone((-.005, 1.615, .245), .094, 9, .076), .0052, 900, STEIN, F))
    for s in (-1, 1):                                        # weite Ärmel, die vom Oberarm in tiefen Falten herabfallen
        T.append((tuecher([(((s * .190, 1.270, .22), (s * .270, 1.185, .27), (s * .300, 1.060, .29), (s * .265, .945, .29)), (.085, .105, .095, .055), 6, .5 + s)]), .0085, 800, STEIN, F))
    T.append((tuecher([(((.930, .925, .27), (1.040, .850, .27), (1.095, .700, .23), (1.075, .540, .18)), (.048, .078, .080, .055), 5, 1.1),          # Umhang des Kriegers, auf der Schulter gerafft
                       (((.935, .930, .27), (.850, .905, .29), (.760, .915, .26)), (.040, .046, .036), 4, .3)]), .0085, 900, STEIN, F))
    f(garbe, -.82, -.30, .0, .50, .56, z=.0065, n=850)
    f(sichel, -.65, -.35, .01, .24, .42, n=130, z=.007)
    f(korb, -2.60, -2.24, .10, .54, .42, z=.0065, n=750)
    f(schild, 1.13, 1.68, .22, .83, .40, z=.008, n=600)
    f(helm, 1.56, 1.97, .01, .52, .47, z=.008, n=450)
    f(schwert, .60, .78, .05, .92, .53, z=.007, n=260)
    f(fackel, -1.63, -1.04, .43, .96, .50, z=.007, n=420)
    f(lambda p: np.minimum(kasten(p, q(0, .275, .06), (.335, .275, .12), .005), kasten(p, q(0, .585, .06), (.375, .030, .15), .008)), -.42, .42, -.01, .66, .30, n=60)        # Thron
    f(lambda p: kasten(p, q(.02, .005, .10), (2.66, .036, .30), .012) - .010 * np.sin(p[:, 0] * 7) * np.sin(p[:, 0] * 17 + 1), -2.72, 2.76, -.05, .08, .46, z=.014, n=220)     # Standleiste
    T.append((tuecher([
        (((-.33, .70, .30), (-.22, .74, .62), (-.02, .665, .72), (.17, .745, .70), (.30, .62, .50), (.33, .34, .34)), (.07, .085, .080, .085, .075, .05), 5, .4),
        (((-.17, .60, .66), (-.06, .34, .66), (-.02, .16, .62), (-.12, .065, .58), (-.27, .055, .48), (-.36, .115, .38)), (.05, .075, .075, .06, .05, .02), 5, 1.2),
        (((.25, .66, .60), (.28, .36, .56), (.25, .10, .56)), (.05, .07, .09), 6, 2.0)]), .0095, 1100, STEIN, F))
    T.append((tuecher([
        (((-.66, .34, .38), (-.92, .43, .50), (-1.20, .455, .52), (-1.40, .30, .50), (-1.56, .10, .46)), (.06, .085, .080, .080, .05), 5, .8),
        (((-.72, .20, .46), (-.98, .15, .58), (-1.24, .075, .58), (-1.46, .045, .54)), (.07, .085, .065, .03), 5, 2.2),
        (((-1.08, .60, .22), (-1.24, .52, .24), (-1.44, .50, .24), (-1.60, .575, .20), (-1.655, .66, .14)), (.04, .055, .055, .050, .012), 5, .2)]), .0095, 1000, STEIN, F))
    T.append((tuecher([
        (((.56, .84, .10), (.52, .55, .16), (.55, .28, .26), (.52, .07, .36)), (.04, .07, .085, .06), 5, 1.4),
        (((.98, .83, .14), (1.08, .66, .16), (1.10, .45, .18)), (.05, .06, .05), 5, .3),
        (((.95, .30, .44), (1.10, .12, .52), (1.28, .05, .48), (1.45, .045, .40)), (.05, .06, .055, .03), 5, 2.0)]), .0095, 700, STEIN, F))
    T.append((tuecher([
        (((-1.72, .19, .24), (-1.86, .09, .36), (-2.10, .045, .44), (-2.34, .035, .38)), (.05, .055, .045, .015), 4, .9),
        (((1.98, .16, .36), (2.16, .06, .44), (2.36, .045, .44), (2.52, .035, .36)), (.04, .055, .045, .015), 4, .3)]), .0095, 420, STEIN, F))
    return T


BUCHSTABEN = {
    "S": [((.85, .80), (.70, .97), (.35, .97), (.15, .78), (.28, .57), (.68, .44), (.85, .24), (.65, .03), (.30, .03), (.12, .20))],
    "P": [((.20, 0), (.20, 1)), ((.20, 1), (.62, 1), (.84, .84), (.84, .64), (.62, .48), (.20, .48))],
    "Q": [((.50, .98), (.18, .80), (.10, .50), (.18, .20), (.50, .02), (.82, .20), (.90, .50), (.82, .80), (.50, .98)), ((.55, .28), (.95, -.08))],
    "R": [((.20, 0), (.20, 1)), ((.20, 1), (.62, 1), (.84, .84), (.84, .66), (.62, .50), (.20, .50)), ((.50, .50), (.88, 0))]}


def grund(k, seed):
    """gestockter Giebelgrund: dichte flache Einschläge"""
    g = np.random.default_rng(seed)
    h = weich(g.normal(size=k.Z.shape), 2.6)
    h = np.minimum(h / h.std(), .4) * .0030
    k.relief(h, (k.nr == 0).astype(float))
    f = weich(g.normal(size=k.Z.shape), 1.1)
    k.relief(f / f.std() * .00022, (k.nr > 0).astype(float))


def karte(name):
    k = Karte(-WEIT[name], WEIT[name], OBEN[name], *KARTE)
    k.name, k.w = name, WEIT[name]
    return k


def flaeche(k):
    """Bildmaß jedes Bildpunkts"""
    H, B = k.Z.shape
    return np.meshgrid(k.x0 + (np.arange(B) + .5) * k.d, k.y1 - (np.arange(H) + .5) * k.d)


def garten():
    """Relief der Gartenseite: Karte und Teile je Stufe"""
    k = karte("garten")
    G = [flachlegen(z) for z in (kranz(-.835, 1.225, .34), kranz(.800, 1.255, .34), zweig(((2.20, .43), (2.34, .355), (2.46, .28), (2.60, .20)), z=.40), zweig(((-1.865, .37), (-1.84, .43)), .045, .44, 2))]
    for _, _, P, N in G:
        k.auf(P, np.arange(len(P)).reshape(-1, 3), None, N[::3])
    A = bauen(garten_teile(), (0,), .62, True, k, "garten", (os.path.abspath(__file__),), DICHTE)
    # Schriftzug auf dem Schildbuckel
    X, Y = flaeche(k)
    e, o = np.array([.558, -.830]), np.array([.830, .558])
    h = np.zeros_like(k.Z)
    for i, c in enumerate("SPQR"):
        m = np.array([1.321, .611]) + (np.array([1.461, .403]) - [1.321, .611]) * i / 3
        x, y = ((X - m[0]) * e[0] + (Y - m[1]) * e[1]) / .052 + .5, ((X - m[0]) * o[0] + (Y - m[1]) * o[1]) / .066 + .5
        nah = (np.abs(x - .5) < 1) & (np.abs(y - .5) < 1)
        for P in BUCHSTABEN[c]:
            h[nah] = np.maximum(h[nah], .0050 * (1 - glatt(.09, .17, zug(x[nah], y[nah], np.array(P)))))
    k.relief(h)
    grund(k, 3)
    A[0] += G
    from netz import Netz, v
    for s in (0,):                                          # Speer des Knaben, Eisen
        z = Netz()
        z.rohr(EISEN, [v(1.80, .45, .20), v(1.355, 1.02, .22)], .010, 6 if s == 0 else 3, farbe=st())
        A[s].append((EISEN, st(), *(np.concatenate([l[i] for l in z.teile[EISEN]]) for i in (0, 1))))
        sp = np.array([(1.36, 1.015), (1.325, 1.015), (1.285, 1.11), (1.375, 1.045)])
        A[s].append((EISEN, st(), np.array([[*sp[i], t] for i, t in ((0, .235), (3, .22), (2, .22), (0, .235), (2, .22), (1, .22))]), np.repeat([[0, 0, 1.0]], 6, 0)))
    return k, A


def krone_(c, r):
    """Bügelkrone mit Blattzacken und Kreuz"""
    c = q(*c)

    def fn(p):
        t = p - c
        w, h = np.arctan2(t[:, 0], -t[:, 2]), np.hypot(t[:, 0], t[:, 2])
        d = np.maximum(np.abs(h - r) - .010, np.abs(t[:, 1]) - .016) - .003 * np.cos(w * 16)
        z = np.abs(np.mod(w / (2 * np.pi) * 8 + .5, 1) - .5) * 2 * np.pi * r / 8
        d = smin(d, np.maximum(np.abs(h - r - .10 * (t[:, 1] - .02)) - .008, np.hypot(z, (t[:, 1] - .034) * .8) - .019), .006)
        b = np.hypot(h / (r * 1.28), (t[:, 1] - .040) / .050) - 1
        d = smin(d, np.maximum(np.maximum(np.abs(b * r) - .008, z - .013), .02 - t[:, 1]), .006)
        d = smin(d, np.linalg.norm(t - V3(0, .094, 0), axis=1) - .017, .004)
        return np.minimum(d, np.minimum(kasten(t, V3(0, .126, 0), (.006, .018, .006), .002), kasten(t, V3(0, .129, 0), (.015, .006, .006), .002)))
    return Form(fn, c - V3(r + .05, .04, r + .05), c + V3(r + .05, .20, r + .05))


def blattkrone(c, r, n=9, hoch=.088):
    """Offene Krone: breiter Reif mit Perlen, darauf Blattzacken, die sich leicht nach außen neigen"""
    c = q(*c)

    def fn(p):
        t = p - c
        w, h, y = np.arctan2(t[:, 0], -t[:, 2]), np.hypot(t[:, 0], t[:, 2]), t[:, 1]
        d = np.maximum(np.abs(h - r) - .011, np.abs(y) - .021)
        d = smin(d, np.hypot(h - r - .008, np.abs(y) - .019) - .0075, .003)               # Wulst oben und unten
        z = (np.mod(w / (2 * np.pi) * n + .5, 1) - .5) * 2 * np.pi * r / n
        d = smin(d, np.sqrt((h - r - .010) ** 2 + z ** 2 + y ** 2) - .012, .002)            # Steine
        f = np.clip((y - .018) / hoch, 0, 1)
        b = 2 * np.pi * r / n * (.20 + .30 * np.sin(np.clip(f * 1.25, 0, 1) * np.pi) ** 1.5) * np.sqrt(np.clip(1 - f ** 4, 0, 1))
        g = np.maximum(np.maximum(np.abs(z) - b, np.abs(h - r - .22 * np.maximum(y, 0) - .25 * z ** 2 / r) - .009), np.maximum(.012 - y, y - .018 - hoch))
        return smin(d, g * .7, .003)
    a = r + .06
    return Form(fn, c - V3(a, .05, a), c + V3(a, hoch + .04, a))


def haarkranz(c, r, y=.62, n=17, dick=.015):
    """Blattkranz im Haar"""
    c = q(*c)

    def fn(p):
        t = p - c
        w, h = np.arctan2(t[:, 0], -t[:, 2]), np.hypot(t[:, 0], t[:, 2] * y)
        d = None
        for o in (-1, 1):                                    # zwei Reihen spitzer Blätter, schräg gegeneinander
            v = t[:, 1] - .012 * np.cos(w)
            s = np.mod(w / (2 * np.pi) * n + o * v * 14 + .25 * o, 1) - .5
            e = np.hypot(h - r, v - o * .010) - dick * (.45 + .85 * (1 - np.abs(s * 2) ** 1.4))
            d = e if d is None else smin(d, e, .003)
        return d * .7
    return Form(fn, c - V3(r + .05, .06, r / y + .05), c + V3(r + .05, .06, r / y + .05))


def bueste(c, h, art):
    """Bildnisbüste: aegypten mit Kopftuch auf breitem Bruststück, rom mit Helm auf rundem Fuß. c: Fuß, h: Höhe"""
    c = q(*c)

    def fn(p):
        t = (p - c) / h
        x, y, z = np.abs(t[:, 0]), t[:, 1], t[:, 2]
        m = np.stack([x, y, z], 1)
        r = np.hypot(t[:, 0], z)
        g = 1.28
        if art == "rom":
            d = np.maximum(r - np.interp(y, [0, .05, .07, .13, .20, .24, .27], [.120, .120, .092, .062, .090, .105, .06]), np.maximum(-y, y - .27))
            b = smin(kasten(t, V3(0, .335, 0), (.110, .062, .080), .045), kapsel(m, V3(.02, .385, 0), V3(.150, .345, .01), .058, .052), .03)
            d = smin(d, b - .006 * np.sin(t[:, 0] * 60 + y * 40), .02)
            k0, hals = V3(0, .690, -.02), (.42, .60)
        else:
            d = kasten(t, V3(0, .150, .01), (.200, .150, .105), .035)
            d = smin(d, kapsel(m, V3(.03, .355, 0), V3(.165, .300, .01), .062, .055), .04)
            d = d - .004 * glatt(-.3, .3, np.cos(np.hypot(t[:, 0], y - .47) * 85)) * (y > .20)      # Halskragen
            k0, hals = V3(0, .690, -.02), (.38, .60)
        d = smin(d, kapsel(t, V3(0, hals[0], 0), V3(0, hals[1], -.01), .068, .062), .03)
        k = (t - k0) / g
        km = np.stack([np.abs(k[:, 0]), k[:, 1], k[:, 2]], 1)
        e = smin(ell(k, V3(0, .02, .02), V3(.098, .125, .115)), ell(k, V3(0, -.055, -.035), V3(.066, .085, .070)), .03)
        e = smin(e, kapsel(k, V3(0, .012, -.092), V3(0, -.040, -.120), .012, .019), .012)
        e = smin(e, kapsel(k, V3(-.026, -.077, -.094), V3(.026, -.077, -.094), .010), .010)
        e = smax(e, -ell(km, V3(.042, .008, -.108), V3(.026, .014, .020)), .012)
        e = smin(e, ell(km, V3(.041, .006, -.088), V3(.015, .012, .013)), .003)
        if art == "rom":
            u = smax(ell(k, V3(0, .055, .02), V3(.122, .150, .140)), np.where(k[:, 2] < -.045, .060, -.10) - k[:, 1], .012)
            u = smin(u, np.maximum(np.maximum(np.abs(k[:, 0]) - .016, np.abs(np.hypot(k[:, 1] - .03, k[:, 2] - .04) - .172) - .024), .10 - k[:, 1] - .35 * k[:, 2]), .010)
            u = smin(u, kapsel(k, V3(-.07, .078, -.10), V3(.07, .078, -.10), .014), .008)
        else:
            u = smax(ell(k, V3(0, .035, .035), V3(.128, .150, .13)), -ell(k, V3(0, -.03, -.13), V3(.094, .118, .12)), .010)
            la = np.maximum(np.abs(km[:, 0] - (.122 - .10 * (k[:, 1] + .1))) - .034, np.maximum(np.abs(k[:, 1] + .110) - .115, np.abs(k[:, 2] + .010) - .055))
            u = smin(u, la, .02) - .003 * np.sin(k[:, 1] * 170)
        return smin(d, smin(e, u, .004) * g, .010) * h
    return Form(fn, c - V3(.30 * h, .01, .26 * h), c + V3(.30 * h, 1.02 * h, .26 * h))


def wappen(p):
    """Wappenschild: neun Balken mit Rautenkranz"""
    x, y, z = -p[:, 0] - .435, p[:, 1], -p[:, 2] - .23
    y = y + .10 * x
    s = np.clip((y - .075) / .47, 0, 1)
    hw = .172 * np.sqrt(np.clip(1 - (1 - s) ** 2.1, 0, 1)) + .010 * glatt(.80, .93, y)
    rand = np.maximum((np.abs(x) - hw) * .85, np.maximum(.075 - y, y - .93))
    z = z + .9 * x * x                                       # leicht gewölbt
    d = np.maximum(rand, np.abs(z) - .026)
    b = y / .092
    hoch = glatt(-.10, .10, np.cos(b * np.pi * 1.0))
    punkt = np.exp(-((np.mod(x / .034 + .5 * np.floor(b), 1) - .5) ** 2 + (np.mod(y / .034, 1) - .5) ** 2) / .035)
    d = d - np.where(rand < -.012, .0090 * hoch + .0050 * punkt * (1 - hoch), .009)
    u, l = (x + .045) * .930 + (y - .60) * .368, (x + .045) * .368 - (y - .60) * .930
    u = u - .25 * l ** 2 + .01                               # gebogener Kranz von oben links nach unten rechts
    k = np.maximum(np.abs(u) - .034 - .014 * np.abs(np.sin(l * 42)), rand + .004)
    return smin(d, np.maximum(k, np.abs(z - .020) - .024) + .003 * np.cos(u * 180), .004)


def zahnrad(p):
    x, y, z = -p[:, 0] - 2.205, p[:, 1] - .285, -p[:, 2] - .10
    r, w = np.hypot(x, y), np.arctan2(y, x)
    a = .122 + .024 * glatt(-.25, .25, np.cos(w * 18))
    d = np.maximum(np.maximum(r - a, .092 - r) * .8, np.abs(z) - .034)
    s = np.abs(np.mod(w / (2 * np.pi) * 6, 1) - .5) * 2 * np.pi / 6 * r
    d = np.minimum(d, np.maximum(np.maximum(s - .012, r - .10), np.abs(z) - .022))
    return smin(d, np.maximum(np.abs(r - .024) - .014, np.abs(z) - .040), .004)


def anker(p):
    d = np.minimum(kapsel(p, q(-2.135, .345, .20), q(-2.390, .175, .22), .015), kapsel(p, q(-2.215, .375, .19), q(-2.105, .270, .21), .013))
    x, y = -p[:, 0] + 2.112, p[:, 1] - .372
    d = np.minimum(d, np.hypot(np.hypot(x, y) - .027, p[:, 2] + .20) - .008)
    k = kette(p, (q(-2.395, .330, .20), q(-2.430, .255, .21), q(-2.395, .165, .22), q(-2.330, .110, .22), q(-2.240, .100, .22)), (.007, .017, .019, .017, .007), .02)
    return smin(d, k, .006)


def schlangenstab(p):
    """Stab mit zwei Schlangen und Flügeln am Boden"""
    a, b = q(-1.375, .135, .36), q(-1.625, .245, .30)
    t, w = laengs(p, a, b)
    d = kapsel(p, a, b, .011)
    e = (b - a) / np.linalg.norm(b - a)
    n = np.cross(e, V3(0, 0, 1))
    l = np.linalg.norm(b - a)
    for s in (-1, 1):
        f = t * 7.5
        c = a + np.outer(t * l, e) + np.outer(s * (.052 - .022 * t) * np.cos(f), n) + np.outer(s * .020 * np.sin(f), V3(0, 0, 1))
        d = smin(d, np.maximum(np.linalg.norm(p - c, axis=1) * .72 - .010, np.maximum(-t, t - 1) * l - .012), .003)
    return smin(d, np.linalg.norm(p - q(-1.36, .128, .365), axis=1) - .020, .004)


def kapitell(p):
    """ionisches Kapitell auf einem Säulenstumpf"""
    c = q(1.095, 0, .20)
    t = p - c
    r, y = np.hypot(t[:, 0], t[:, 2]), t[:, 1]
    w = np.arctan2(t[:, 0], t[:, 2])
    d = np.maximum(r - np.interp(y, [0, .055, .060, .085, .090, .105, .110, .20], [.125, .125, .118, .128, .110, .110, .102, .098]) - .003 * np.cos(w * 20) * (y > .11), y - .21)
    d = np.minimum(d, kasten(t, V3(0, .300, 0), (.150, .016, .135), .004))
    d = np.minimum(d, kasten(t, V3(0, .262, 0), (.120, .024, .115), .006))
    for s in (-1, 1):
        x, h = t[:, 0] - s * .125, y - .222
        rr, ww = np.hypot(x, h), np.arctan2(h, -s * x)
        v = np.maximum(rr - .056, np.abs(t[:, 2]) - .120) + .006 * glatt(-.4, .4, np.cos(ww + rr * 330)) * (np.abs(t[:, 2]) > .10)
        d = np.minimum(d, v)
    return smin(d, np.maximum(np.abs(r - .105) - .012, np.abs(y - .222) - .016) - .005 * np.cos(w * 16), .006)


def palette_(p):
    c = q(1.222, .475, .32)
    t = rot_z(p - c, .12)
    r = np.hypot(t[:, 0] / .068, t[:, 1] / .135)
    d = np.maximum((r - 1) * .068, np.abs(t[:, 2]) - .011)
    return smax(d, .017 - np.hypot(t[:, 0] - .018, t[:, 1] + .060), .004)


def scheibe(p):
    t = p - q(-1.045, .665, .36)
    r = np.hypot(t[:, 0], t[:, 1])
    return np.maximum(r - .084, np.abs(t[:, 2]) - .016) - .005 * glatt(-.3, .3, np.cos(r * 210)) - .002 * np.cos(np.arctan2(t[:, 0], t[:, 1]) * 9) * (r < .05)


def buch(x, y, z, b, kipp=0.0):
    """aufgeschlagenes Buch, von vorn gesehen"""
    c = q(x, y, z)

    def fn(p):
        t = rot_z(p - c, kipp)
        a = np.abs(t[:, 0])
        h = .030 * np.sin(np.clip(a / b, 0, 1) * 2.6)
        return np.maximum(np.maximum(np.abs(t[:, 1] - h) - .017 - .002 * np.sin(t[:, 1] * 900), a - b), np.abs(t[:, 2]) - .055)
    return Form(fn, c - V3(b + .03, .08, .08), c + V3(b + .03, .09, .08))


def stab(p):
    return kapsel(p, q(-.750, .553, .34), q(-.515, .562, .36), .016)


def hocker(p):
    """Sitz mit offenem Gestell"""
    d = kasten(p, q(-.90, .235, .13), (.165, .022, .16), .006)
    for x in (-1.045, -.925):
        d = np.minimum(d, kasten(p, q(x, .11, .24), (.020, .115, .022), .004))
    return np.minimum(d, kasten(p, q(-.985, .022, .24), (.080, .022, .024), .004))


def preller_teile():
    saxonia = fig(1.55, 41, (0, .665, .20), (0, 1.010, .17), {1: ((-.345, .860, .22), (-.470, 1.120, .29), (-.15, 1, .1), (.3, .1, .9), .45), -1: ((.310, .760, .22), (.430, .905, .28), (.35, -.25, .8), (0, .6, .8), .25)},
                  {1: ((-.170, .600, .56), (-.090, .150, .44), (0, -.2, 1)), -1: ((.165, .625, .57), (.050, .110, .56), (0, -.25, 1))}, (0, 1.365, .24), "frau", saum=1.0, weit=.030, sitzt=True, frau=True, aermel=.62, blick=(-.03, .02, .06), bein=False)
    muse = fig(1.42, 42, (-.835, .330, .19), (-.865, .640, .18), {1: ((-1.125, .560, .26), (-.955, .535, .36), (1, -.1, .1), (0, .3, .9), .45), -1: ((-.690, .610, .24), (-.600, .600, .34), (.9, -.1, .2), (0, .8, .5), .6)},
               {1: ((-.820, .470, .50), (-.800, .100, .42), (-.1, -.2, 1)), -1: ((-.590, .450, .48), (-.465, .100, .40), (.3, -.2, 1))}, (-.878, .930, .23), "frau", saum=1.0, weit=.026, sitzt=True, frau=True, aermel=.70, blick=(.05, .12, .05), bein=False)
    merkur = fig(1.30, 43, (-1.975, .205, .17), (-1.725, .300, .18), {1: ((-1.705, .195, .36), (-1.610, .085, .40), (.8, -.4, .3), (-.3, .8, .5), .35), -1: ((-1.425, .215, .27), (-1.492, .395, .22), (-.25, .95, .05), (.8, .1, .5), .55)},
                 {1: ((-2.190, .195, .30), (-2.415, .080, .24), (-1, -.3, .2)), -1: ((-2.080, .115, .42), (-2.330, .058, .40), (-1, -.2, .3))}, (-1.645, .500, .24), "juengling", quer=(-.75, .35, .35), querb=(-.4, .5, .75), saum=.85, weit=.018, sitzt=True, aermel=.60, blick=(.05, .30, .05))
    kunst = fig(1.45, 44, (.880, .350, .19), (.912, .665, .18), {1: ((.745, .610, .26), (.725, .500, .38), (.2, -.6, .7), (-.4, .1, .9), .7), -1: ((1.120, .510, .26), (1.150, .395, .37), (.3, -.7, .5), (.6, .2, .7), .6)},
                {1: ((.725, .470, .50), (.655, .100, .40), (-.3, -.2, 1)), -1: ((.965, .465, .49), (.905, .100, .44), (0, -.2, 1))}, (.900, .970, .23), "frau", saum=1.0, weit=.026, sitzt=True, frau=True, aermel=.60, blick=(.05, .22, .06), bein=False)
    fleiss = fig(1.30, 45, (1.925, .205, .17), (1.690, .335, .18), {1: ((1.520, .225, .30), (1.610, .135, .40), (.9, -.2, .2), (0, .8, .5), .6), -1: ((1.935, .275, .26), (2.060, .235, .34), (1, -.2, .1), (0, .7, .6), .5)},
                 {1: ((2.115, .175, .34), (2.370, .070, .30), (1, -.3, .2)), -1: ((2.060, .105, .44), (2.300, .058, .42), (1, -.2, .3))}, (1.690, .590, .23), "juengling", quer=(-.80, -.35, .3), querb=(-.45, -.45, .75), saum=.85, weit=.018, sitzt=True, aermel=.60, blick=(.04, .20, .05))
    T = [(*x, STEIN, F) for x in [*leute(saxonia, ziel=2300, kopfziel=950), *leute(muse, ziel=2000, kopfziel=800), *leute(merkur, ziel=1500, kopfziel=700), *leute(kunst, ziel=2000, kopfziel=850), *leute(fleiss, ziel=1500, kopfziel=750)]]
    t = lambda F_, z=.0075, n=300, m=STEIN: T.append((F_, z, n, m, F))          # noqa: E731
    f = lambda fn, *k, z=.0085, n=300: t(form(fn, *k), z, n)          # noqa: E731
    t(krone_((0, 1.478, .24), .082), .0050, 800)
    t(haarkranz((0, 1.425, .235), .100), .007, 220)
    t(haarkranz((.900, 1.035, .225), .092), .007, 220)
    t(haarkranz((1.690, .655, .225), .086, dick=.022), .007, 220)
    t(haarkranz((-.870, 1.005, .215), .086, dick=.015), .007, 160)
    t(bueste((-1.150, .0, .30), .505, "aegypten"), .0065, 700)
    t(bueste((.718, .500, .36), .500, "rom"), .0060, 750)
    f(wappen, .24, .64, .06, 1.0, .32, n=800)
    f(zahnrad, 2.03, 2.38, .11, .46, .16, n=520, z=.007)
    f(anker, -2.48, -2.04, .05, .42, .27, n=300, z=.007)
    f(schlangenstab, -1.70, -1.31, .05, .33, .44, n=420, z=.0065)
    f(kapitell, .90, 1.29, .0, .33, .36, n=620, z=.0075)
    f(palette_, 1.12, 1.32, .32, .63, .36, n=160)
    f(scheibe, -1.16, -.93, .55, .78, .42, n=200, z=.007)
    t(buch(-.655, .605, .34, .085), .007, 140)
    t(buch(1.605, .155, .42, .085, -.25), .007, 140)
    f(stab, -.79, -.48, .52, .60, .41, n=60, z=.007)
    f(hocker, -1.09, -.71, -.01, .27, .31, n=90)
    f(lambda p: np.minimum(kasten(p, q(0, .25, .06), (.33, .25, .12), .005), kasten(p, q(-.19, .055, .26), (.14, .055, .20), .006)), -.36, .36, -.01, .52, .48, n=60)        # Thron und Fußbank
    f(lambda p: smin(kapsel(p, q(2.30, .075, .32), q(2.42, .135, .24), .011), kasten(rot_z(p - q(2.375, .155, .24), .45), V3(0, 0, 0), (.022, .042, .024), .005), .003), 2.27, 2.47, .04, .24, .36, n=110, z=.007)     # Hammer
    f(lambda p: kasten(p, q(-.03, .005, .10), (2.50, .030, .30), .012) - .008 * np.sin(p[:, 0] * 7) * np.sin(p[:, 0] * 17 + 1), -2.60, 2.54, -.05, .07, .46, z=.014, n=200)
    # Flügelhut des Merkur
    def hut(p):
        x = rot_z(p - q(-1.648, .560, .235), .20)
        d = smax(ell(x, V3(0, .010, 0), V3(.100, .072, .100)), -.012 - x[:, 1], .008)
        d = smin(d, np.maximum(np.hypot(x[:, 0], x[:, 2] * .95) - .138, np.abs(x[:, 1] + .010 - .10 * x[:, 0] ** 2 / .14) - .008), .010)
        for s in (-1, 1):
            for i in range(3):
                d = smin(d, kapsel(x, V3(s * .085, .025 + .012 * i, -.055), V3(s * (.175 - .02 * i), .055 + .030 * i, -.030), .015, .006), .006)
        return d
    f(hut, -1.86, -1.44, .50, .70, .40, n=420, z=.0065)
    # Schleier der sitzenden Frau
    def schleier(p):
        x = p - q(-.878, .930, .22)
        d = np.abs(ell(x, V3(0, .025, .015), V3(.118, .150, .125))) - .007
        d = smax(d, -ell(x, V3(0, -.035, -.15), V3(.088, .145, .12)), .008)
        return smin(smax(d, -.10 - x[:, 1], .02), bahn(p, (q(-.990, .95, .20), q(-1.005, .85, .20), q(-1.010, .74, .20), q(-1.00, .62, .22)), (.030, .040, .042, .030), 3, .25, .5), .015)
    f(schleier, -1.08, -.74, .60, 1.12, .38, n=520, z=.007)
    T.append((tuecher([
        (((-.24, .655, .30), (-.17, .690, .58), (0, .620, .66), (.17, .690, .64), (.27, .560, .42)), (.06, .085, .085, .085, .05), 5, .4),
        (((-.20, .62, .60), (-.24, .40, .56), (-.16, .18, .54), (-.06, .055, .56), (.06, .035, .60)), (.05, .075, .080, .06, .03), 5, 1.1),
        (((.17, .62, .62), (.19, .36, .60), (.20, .12, .52), (.28, .04, .42)), (.05, .080, .085, .04), 6, 2.0),
        (((-.14, 1.115, .22), (-.265, 1.085, .20), (-.335, .930, .20), (-.330, .760, .20), (-.250, .690, .26)), (.045, .070, .070, .055, .03), 5, .8),
        (((.14, 1.125, .22), (.225, 1.040, .22), (.270, .880, .20), (.260, .720, .24)), (.045, .065, .065, .04), 5, 1.7)]), .0095, 1200, STEIN, F))
    T.append((tuecher([
        (((-.99, .855, .20), (-1.13, .785, .22), (-1.27, .720, .22), (-1.39, .635, .20), (-1.455, .530, .18), (-1.385, .455, .16)), (.03, .050, .058, .058, .045, .010), 5, .2),
        (((-1.10, .745, .22), (-1.22, .650, .20), (-1.26, .540, .18), (-1.20, .480, .16)), (.03, .045, .040, .010), 4, 1.4),
        (((-.96, .420, .34), (-.80, .485, .54), (-.60, .470, .54), (-.47, .330, .44), (-.42, .130, .38)), (.05, .075, .075, .065, .03), 5, .9),
        (((-.80, .44, .54), (-.82, .25, .52), (-.76, .06, .48)), (.05, .075, .08), 5, .3),
        (((-.59, .43, .53), (-.62, .22, .50), (-.55, .05, .46)), (.05, .07, .075), 5, 1.9)]), .0095, 1150, STEIN, F))
    T.append((tuecher([
        (((1.04, .845, .18), (1.17, .755, .22), (1.31, .665, .22), (1.45, .690, .20), (1.525, .610, .18), (1.440, .500, .16)), (.03, .055, .060, .055, .045, .012), 5, .5),
        (((1.27, .640, .18), (1.36, .460, .16), (1.40, .260, .16), (1.365, .050, .18)), (.03, .050, .055, .045), 5, 2.2),
        (((1.12, .400, .32), (.98, .490, .54), (.74, .490, .54), (.60, .320, .44), (.57, .130, .38)), (.05, .075, .075, .060, .03), 5, 1.2),
        (((.96, .44, .53), (.93, .24, .52), (.88, .06, .50)), (.05, .075, .08), 5, .8),
        (((.72, .45, .53), (.74, .24, .50), (.71, .05, .46)), (.05, .07, .075), 5, 2.4)]), .0095, 1150, STEIN, F))
    T.append((tuecher([
        (((-1.79, .350, .20), (-1.94, .330, .28), (-2.08, .245, .32), (-2.24, .110, .36)), (.04, .065, .060, .025), 5, .6),
        (((-1.82, .150, .34), (-2.02, .080, .48), (-2.24, .045, .46), (-2.42, .035, .36)), (.05, .065, .045, .015), 5, 1.8),
        (((1.80, .300, .24), (1.93, .230, .40), (2.02, .130, .48), (2.16, .050, .46), (2.34, .035, .38)), (.04, .070, .065, .045, .015), 5, 1.0),
        (((1.55, .330, .22), (1.46, .190, .24), (1.47, .050, .28)), (.03, .050, .045), 4, .4)]), .0095, 700, STEIN, F))
    return T


def preller():
    """Relief der Prellerstraße: Karte und Teile je Stufe"""
    k = karte("preller")
    A = bauen(preller_teile(), (0,), .62, True, k, "preller", (os.path.abspath(__file__),), DICHTE)
    grund(k, 7)
    from netz import Netz, v
    for s in (0,):                                          # Herrscherstab, Eisen
        z = Netz()
        n = 8 if s == 0 else 4
        z.rohr(EISEN, [v(-.612, 1.400, .36), v(-.375, .035, .36)], .014, n, farbe=st())
        z.rohr(EISEN, [v(-.6190, 1.440, .36), v(-.6115, 1.397, .36)], .026, n, farbe=st())
        A[s].append((EISEN, st(), *(np.concatenate([l[i] for l in z.teile[EISEN]]) for i in (0, 1))))
    return k, A


DICHTE = .46


def flachlegen(k):
    m, f, P, N = k
    return m, f, P * [1, 1, .62], N


def uv(k, reihe, H):
    """Lage in der gemeinsamen Karte der Höhe H"""
    B = KARTE[0]
    return lambda P: np.c_[(P[:, 0] - k.x0) / k.d / B, ((k.y1 - P[:, 1]) / k.d + reihe * KARTE[1]) / H]


def feld(n, R, x, fw, y0, spitze, t, k, reihe, H, alter, haut=STEIN):
    """Giebelfeld: der Ausschnitt der Karte trägt den gestockten Grund, die spitzen Ecken daneben sind glatter Stein"""
    h = lambda a: (spitze - y0) * (1 - abs(a) / fw)          # noqa: E731
    w = min(k.w - .02, fw - .05)
    P = np.array([(-w, -.03, 0), (w, -.03, 0), (w, h(w), 0), (0, h(0), 0), (-w, h(w), 0)], float)
    I = [0, 1, 2, 0, 2, 3, 0, 3, 4]
    n._rein(haut, np.array([R.p(x + a, y0 + b, t) for a, b, _ in P])[I], np.repeat(R.a[None], 9, 0), uv(k, reihe, H)(P)[I], np.repeat([(F[0] * .80, F[1], min(alter + .22, 1.0), F[3])], 9, 0))
    for s in (-1, 1):
        q_ = [R.p(x + s * w, y0 - .03, t), R.p(x + s * fw, y0 - .03, t), R.p(x + s * w, y0 + h(w), t)]
        n.vieleck("Stein#b3a68f", q_ if s > 0 else q_[::-1], st(.55, 0.0), None, R.a)


def schau(k, datei, sonne=(-.55, .75, .75), hell=1.0):
    """Probeansicht der Karte mit Sonne und Schlagschatten"""
    from PIL import Image
    l = np.array(sonne) / np.linalg.norm(sonne)
    ao, sch = k.schatten(), np.ones_like(k.Z)
    H, B = k.Z.shape
    for r in np.arange(1, 60) * 2.0:
        i, j = int(round(r * l[0] / np.hypot(l[0], l[1]))), int(round(-r * l[1] / np.hypot(l[0], l[1])))
        z = np.zeros_like(k.Z)
        z[max(-j, 0):H - max(j, 0), max(-i, 0):B - max(i, 0)] = k.Z[max(j, 0):H - max(-j, 0), max(i, 0):B - max(-i, 0)]
        sch = np.minimum(sch, np.clip(1 - (z - k.Z - np.hypot(i, j) * k.d * l[2] / np.hypot(l[0], l[1])) / .004, 0, 1))
    w = (.30 * ao + .75 * np.clip(k.N @ l, 0, 1) * sch) * hell
    Image.fromarray((np.clip(w[..., None] * np.array([.78, .71, .58]), 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)).save(datei, quality=92)


if __name__ == "__main__":
    import sys
    import time
    t = time.time()
    for w in sys.argv[2:] or ["garten"]:
        k, A = globals()[w]()
        print(w, {s: sum(len(a[2]) for a in l) // 3 for s, l in A.items()}, round(time.time() - t, 1), "s")
        np.savez_compressed(os.path.join(sys.argv[1], f"k_{w}.npz"), Z=k.Z, N=k.N)
