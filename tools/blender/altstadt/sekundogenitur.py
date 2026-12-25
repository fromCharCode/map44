"""Sekundogenitur an der Brühlschen Terrasse mit Untergeschoss zur Terrassengasse und gläsernem Verbindungsgang.

Grundriss LoD2, Höhen aus einem Telefoto vom Neustädter Ufer (Maßstab über die 23,5 m breite Mittelfront): Traufgesims 11,1 m,
Dachknick 13,4 m, First 14,8 m über der Terrasse; Fensterachsen aus demselben Bild, die Tiefenstaffelung herausgerechnet.
Heutiger Anstrich weiß mit Sandsteingliederung.

Achsen: a längs der Front (positiv nach Osten), b in die Tiefe (positiv nach Süden).
"""
import math
import numpy as np
import lmlib
from lmlib import *
from stadtlib import *
from terrassenlib import *

OX, OZ = 731.0, -310.0
INFO = {"file": "sekundogenitur.glb", "x": OX, "z": OZ, "yaw": 0.0, "teilhoehe": 30.0, "zelle": 34.0, "boden": -3.0, "flut": .5,
        "notes": "Sekundogenitur: Grundriss LoD2, Höhen und Achsen aus Fotos."}
WI = math.radians(12.65)
T, N_ = np.array([math.cos(WI), math.sin(WI)]), np.array([-math.sin(WI), math.cos(WI)])
pt = lambda a, b: tuple(T * a + N_ * b)
T0 = 4.72
YP, YC = T0 + .62, T0 + 11.1                      # Sockel, Oberkante Traufgesims
OST, WEST, BS = 31.1, -31.35, 7.86
R0, L0, BF = 11.67, -11.84, -4.0                  # Mittelbau
BG = 6.35                                         # halbe Breite der geschwungenen Mitte
DECK, BRUEST = 1.75, 2.57
WEISS = 'PutzWeiss'
ANSICHTEN = {
    'portal': ((735.5, 6.4, -328.5), (731.9, 11.4, -315), 66, (330, 48)),
    'front': ((727, 6.3, -346), (731.5, 11.0, -314), 62, (330, 42)), 'ost': ((784, 6.3, -322), (752, 9.5, -306), 58, (70, 38)),
    'nah': ((728, 6.3, -326), (731.6, 9.5, -314.5), 70, (330, 48)), 'gasse': ((783, -.8, -283), (757, 7, -302), 62, (150, 40)),
    'west': ((684, 7.3, -326), (715, 10, -311), 62, (290, 38)), 'fluss': ((735, 2, -420), (730, 7, -312), 42, (330, 40)),
    'oben': ((770, 26, -345), (735, 14, -308), 55, (60, 45)), 'sued': ((742, -.6, -288), (722, 6, -302), 75, (200, 45)),
}
KW = [(0, -.92), (.05, -.90), (.05, -.80), (.10, -.76), (.12, -.64), (.20, -.54), (.20, -.46), (.33, -.38), (.33, -.33), (.30, -.31)]
KG = [(.28, -.33), (.42, -.31), (.42, -.17), (.47, -.13), (.55, -.03), (.56, 0), (0, .02)]
FF = [(.33, 0), (.33, .07), (.28, .11), (.11, .11), (.07, .05), (0, .03)]


def fenster(g, w, s, y0, y1, br=1.44, krone=None, alt=.45, dep=.30, raum=4, schmuck=True):
    """Stichbogenfenster mit profilierter Sandsteinfasche, Kreuzstock, vier Reihen Sprossen"""
    g.raum = raum
    o = Op(s, br, y0, y1 - .22, 'seg', .22)
    g.fenster(w, o, dep, frame=FF, cols=2, rows=4, bar=.032, rahmen=.07, glas='GlasHaus', holz='Rahmen', age=alt, ash=0)
    m = y0 + (y1 - y0) * .47
    g.box(w, o.a, o.b, m - .05, m + .05, -dep + .02, -dep + .11, 'Rahmen', faces='ftb', **N0)
    g.box(w, o.a - .33, o.b + .33, y0 - .27, y0, 0, .115, age=alt + .1, ash=0)
    if krone == 'stein':
        schluss(g, w, s, y1 + .02, y1 + .58, alt)
        if schmuck:
            for q in (-1, 1):
                zweig(g, w, s + q * .20, y1 + .30, s + q * .92, y1 + .10, .13)
    elif krone == 'muschel':
        muschel(g, w, s, y1 + .42, .46)
    elif krone == 'haube':
        haube(g, w, s, y1 + .62, 2.25, 'schweif', rise=.42, dick=.20, aus=.34, age=alt + .25)
        schluss(g, w, s, y1 + .02, y1 + .40, alt)
        for q in (-1, 1):
            zweig(g, w, s + q * .85, y1 + .50, s + q * 1.02, y1 - .35, .12)
    g.raum = 0
    return o


def schluss(g, w, s, y0, y1, alt):
    q = [(s - .15, y0), (s - .21, y1), (s + .21, y1), (s + .15, y0)]
    g.sweep('Stone', q, [(0, 0), (0, .17), (-.02, .19)], w=w, plane='v', closed=True, age=alt, ash=0)
    V, N = w.map(np.array([p[0] for p in q]), np.array([p[1] for p in q]), np.full(4, .19), np.repeat([[0, 0, 1.0]], 4, 0))
    g.add('Stone', V, N, np.array(q), [(0, 1, 2), (0, 2, 3)], age=alt, ash=0)


def zweig(g, w, s0, y0, s1, y1, r, mat=WEISS, n=4, d=.02, bieg=.25):
    """Blattzweig als Stuckrelief: Stängel mit wechselständigen Blättern"""
    vor = g.grp
    g.grp = 'nah'
    L = math.hypot(s1 - s0, y1 - y0)
    t = np.array([(s1 - s0) / L, (y1 - y0) / L])
    q = np.array([-t[1], t[0]])
    f = lambda u: np.array([s0, y0]) + t * L * u + q * bieg * L * math.sin(math.pi * u) * .5
    P = [f(u) for u in np.linspace(0, 1, 6)]
    g.tube(mat, [(w.xz(p[0], d)[0], p[1], w.xz(p[0], d)[1]) for p in P], [r * .16 * (1.2 - u) for u in np.linspace(0, 1, 6)], 4, age=.3, ash=0)
    _, nn = w.at(np.array([s0]))
    aus = np.array([nn[0, 0], 0, nn[0, 1]])
    tw = np.array([nn[0, 1], 0, -nn[0, 0]])
    for i in range(n):
        for e in (-1, 1):
            p = f((i + .5 + .2 * e) / n)
            a = math.atan2(t[1], t[0]) + e * .8
            up = tw * math.cos(a) + np.array([0, 1, 0]) * math.sin(a)
            x, z = w.xz(p[0], d)
            g.leaf((x, p[1], z), aus, up, r * 1.5, r * .8, r * .35, mat, nu=3, nv=4, lobes=False, age=.3, ash=0)
    g.grp = vor


def volute(g, w, s, y, r, um, d=.03, dick=.05, mat=WEISS, a0=0.0, w_=1.6):
    """C-Schnecke aus einem sich verjüngenden Wulst"""
    if lmlib.FLACH:
        return
    t = np.linspace(0, 1, 8 if lmlib.GROB else 16)
    P = []
    for u in t:
        a = a0 + um * u * w_ * 2 * math.pi
        rr = r * (1 - .82 * u)
        x, z = w.xz(s + rr * math.cos(a), d + .05 * u)
        P.append((x, y + rr * math.sin(a), z))
    g.tube(mat, P, [dick * (1 - .45 * u) for u in t], 5, age=.3, ash=0)


def muschel(g, w, s, y, r, mat=WEISS):
    """Muschelwerk über einem Fenster"""
    vor = g.grp
    g.grp = 'nah'
    x, z = w.xz(s, .02)
    _, nn = w.at(np.array([s]))
    aus, tw = np.array([nn[0, 0], 0, nn[0, 1]]), np.array([nn[0, 1], 0, -nn[0, 0]])
    for i in range(7):
        a = math.radians(10 + i * 160 / 6)
        g.leaf((x, y - .18, z), aus, tw * math.cos(a) + np.array([0, 1, 0]) * math.sin(a), r * (.8 + .25 * math.sin(a)), r * .32, .09, mat, nu=3, nv=4, lobes=False, age=.3, ash=0)
    g.scheibe(w, s, y - .16, [(.12, .02), (.10, .10), (0, .14)], 10, mat, age=.3, ash=0)
    for q in (-1, 1):
        volute(g, w, s + q * .50, y - .20, .17, -q, a0=math.pi / 2)
    g.grp = vor


def medaillon(g, w, s, y, r=.34):
    """Stuckfeld: Trophäe aus Kopfmedaillon, Akanthus und Zweigen, flacher Schweifrahmen"""
    vor = g.grp
    g.grp = 'nah'
    g.sweep(WEISS, oval(s, y + .06, r, r * 1.14, 20), [(.03, 0), (.04, .06), (0, .08), (-.05, .05), (-.07, .045)], w=w, plane='v', closed=True, age=.3, ash=0)
    g.scheibe(w, s, y + .06, [(r * .92, .045), (0, .05)], 18, WEISS, sq=(1.0, 1.14), age=.3, ash=0)
    g.scheibe(w, s + .02, y + .13, [(.14, .04), (.125, .10), (.07, .145), (0, .155)], 12, WEISS, sq=(.85, 1.2), age=.3, ash=0)
    g.scheibe(w, s, y - .13, [(.18, .04), (.11, .075), (0, .085)], 10, WEISS, sq=(1.1, .6), age=.3, ash=0)
    for q in (-1, 1):
        Z = lambda *p: [(s + q * a, y + b) for a, b in p]
        akanthus(g, w, Z((.06, -.46), (.34, -.50), (.58, -.30), (.62, .02), (.48, .24)), .035, .02, .20, .02, ende=q)
        akanthus(g, w, Z((.52, -.18), (.74, -.10), (.90, .08)), .025, .012, .15, .02)
        akanthus(g, w, Z((.10, .50), (.30, .60), (.50, .52)), .028, .014, .15, .02)
    g.grp = vor


def bandlisene(g, w, a, b, y0, y1, vor=.07):
    """Ecklisene mit Putzbändern"""
    n = int(round((y1 - y0) / .49))
    h = (y1 - y0) / n
    pr = []
    for i in range(n):
        u, o = y0 + h * i, y0 + h * (i + 1)
        pr += [(vor - .03, u), (vor - .03, u + .012), (vor, u + .035), (vor, o - .035), (vor - .03, o - .012)]
    g.sweep(WEISS, [(a, 0), (b, 0)], pr + [(vor - .03, y1), (0, y1)], w=w, caps=True, age=.32, ash=0)


def lisene(g, w, a, b, y0, y1, vor=.05):
    g.box(w, a, b, y0, y1, 0, vor, WEISS, faces='flr', age=.3, ash=0)


def verlaengert(w, s0, s1, a=0.0, b=0.0):
    """Teilstück einer geraden Wand, an den Enden um a und b über die Hausecke hinaus, damit vorstehende Sockel dort zusammentreffen"""
    p, t = np.asarray(w.p[0], float), np.asarray(w.t[0], float)
    return [tuple(p + t * (s0 - a)), tuple(p + t * (s1 + b))]


def fassade(g, w, achsen, unten, oben, lisenen=(), eck=(), sockel=True, y0=None, tueren=()):
    """Putzwand mit Fenstern (s, Krone) je Geschoss, Lisenen zwischen den Achsen, Fries- und Sockelband"""
    ops = []
    for (s, k), hoch in [(q, 0) for q in unten] + [(q, 1) for q in oben]:
        ho = hoch
        if isinstance(s, tuple):
            s, y_ = s
        else:
            y_ = 0
        a, b = ((T0 + 6.15, T0 + 8.83) if ho else (T0 + .83 + y_, T0 + 3.65))
        ops.append(fenster(g, w, s, a, b, krone=k, raum=3 if ho else 4))
    lo = [o for o in ops if o.y0 < T0 + 4] + list(tueren)
    hi = [o for o in ops if o.y0 > T0 + 4]
    g.panel(w, 0, w.L, YP, T0 + 4.7, lo, mat=WEISS, age=.32, ash=0)
    g.panel(w, 0, w.L, T0 + 4.7, YC - .76, hi, mat=WEISS, age=.30, ash=0)
    for a, b in lisenen:
        lisene(g, w, a, b, YP, T0 + 9.62)
    for a, b in eck:
        bandlisene(g, w, a, b, YP, T0 + 9.62)
    g.box(w, -.054, w.L + .054, T0 + 9.62, T0 + 9.95, 0, .055, WEISS, faces='ftblr', age=.3, ash=0)
    if sockel:
        ys = T0 - 1.0 if y0 is None else y0
        g.sweep('Stone', verlaengert(w, 0, w.L, .139, .139), [(.14, ys), (.14, YP - .10), (.10, YP - .03), (0, YP)], caps=True, age=.82, ash=1.0)


def achsenlisenen(S, br, L, rand):
    """Streifen zwischen den Fensterfeldern"""
    S = sorted(S)
    return [((a + b) / 2 - br / 2, (a + b) / 2 + br / 2) for a, b in zip(S, S[1:])]


def nordfluegel(g, seite):
    """fünfachsiger Flügel links und rechts vom Mittelbau"""
    A = [28.9, 25.3, 21.7, 18.2, 14.8]
    if seite > 0:
        w = Wand([pt(OST, .2), pt(R0, .2)])
        S = [OST - a for a in A]
    else:
        w = Wand([pt(L0, .13), pt(-22.37, .13)])
        w2 = Wand([pt(-22.37, -.23), pt(WEST, -.23)])
        S = [L0 + a for a in A[::-1]]
    if seite > 0:
        k = ['haube', 'haube', 'stein', 'haube', 'stein']
        o = ['muschel', 'muschel', 'stein', 'muschel', 'stein']
        fassade(g, w, S, list(zip(S, k)), list(zip(S, o)), achsenlisenen(S, 1.15, w.L, 0) + [(w.L - 1.6, w.L)], [(0, 1.02)])
        rohr(g, w, OST - 23.2, T0, YC - .5, d=.16, r=.06, mat='Kupfer')
        rohr(g, w, w.L - .25, T0, YC - .5, d=.16, r=.06, mat='Kupfer')
    else:
        a = [s for s in S if s < w.L]
        b = [s - w.L for s in S if s > w.L]
        fassade(g, w, a, list(zip(a, ('stein', 'haube', 'stein'))), list(zip(a, ('stein', 'muschel', 'stein'))), achsenlisenen(a, 1.15, w.L, 0) + [(0, 1.6)])
        fassade(g, w2, b, [((s, .27), 'haube') for s in b], [(s, 'muschel') for s in b], achsenlisenen(b, 1.15, w2.L, 0), [(w2.L - 1.02, w2.L)])
        q = Wand([pt(-22.37, .13), pt(-22.37, -.23)])
        g.rect(q, 0, q.L, T0 - 1, YC - .76, 0, WEISS, age=.32, ash=0)
        rohr(g, w, .25, T0, YC - .5, d=.16, r=.06, mat='Kupfer')
        rohr(g, w, w.L - .22, T0, YC - .5, d=.16, r=.06, mat='Kupfer')


def giebellinie(halb, mitte):
    """Höhe der geschweiften Traufe über ihrer waagerechten Lage, mitte = (a, y)-Punkte einer Hälfte von außen nach innen"""
    P = mitte
    A = np.array([p[0] for p in P])[::-1]
    Y = np.array([p[1] for p in P])[::-1]
    return lambda a: float(np.interp(abs(a), A, Y))


def mitte_kurve():
    """Ogee, Schulterknick und Segmentbogen des Mittelgiebels"""
    og = weich([(BG, 0), (5.85, .02), (5.25, .16), (4.65, .48), (4.1, .95), (3.65, 1.42), (3.36, 1.66)], 4)
    r = (2.62 ** 2 + 1.05 ** 2) / (2 * 1.05)
    bo = [(a, 1.80 + 1.05 - r + math.sqrt(r * r - a * a)) for a in np.linspace(2.62, 0, 9)]
    return og + bo


def schweifgiebel(g, w, L, kurve, kreuz, dach=3.0, mat=WEISS, unten=YC - .76):
    """Traufgesims entlang der Kurve, Putzfeld darunter, Blechdach dahinter. kreuz(a) -> Laufmeter"""
    halb = kurve
    pth = [(kreuz(a), YC + y) for a, y in halb] + [(kreuz(-a), YC + y) for a, y in halb[::-1][1:]]
    if pth[0][0] > pth[-1][0]:
        pth = pth[::-1]
    g.sweep('Stone', pth, [(.02, 0)] + [(q, d) for d, q in KG[::-1]][1:], w=w, plane='v', age=.88, ash=0)
    g.sweep(mat, pth, [(q, d) for d, q in KW[::-1]], w=w, plane='v', age=.34, ash=0)
    S, Y = np.array([p[0] for p in pth]), np.array([p[1] for p in pth])
    g.between(w, S, np.full_like(S, unten), np.maximum(Y - .70, unten), 0, mat, age=.30, ash=0)
    # Blech: von der Gesimskante waagerecht nach hinten
    D = np.array([.50, -dach]) if lmlib.GROB else np.array([.50, .30, 0, -dach * .5, -dach])
    V = np.empty((len(S), len(D), 3)); N = np.empty_like(V)
    ty = np.gradient(Y, S)
    for i, (s, y) in enumerate(zip(S, Y)):
        _, n = w.at(np.array([s]))
        tw = np.array([n[0, 1], 0, -n[0, 0]])
        nn = np.array([0, 1.0, 0]) - tw * ty[i]
        for j, d in enumerate(D):
            x, z = w.xz(s, d)
            V[i, j], N[i, j] = (x, y + (.004 if j == 0 else .035 if j == 1 else .055), z), nn / np.linalg.norm(nn)
    fl = np.stack([np.repeat(np.concatenate([[0], np.cumsum(np.hypot(np.diff(S), np.diff(Y)))])[:, None], len(D), 1), np.repeat(D[None], len(S), 0)], -1)
    g.grid('Kupfer', V, N, fl, age=.45, ash=0)
    return pth


def mittelbau(g):
    # Seiten mit je einer Achse
    for q in (1, -1):
        w = Wand([pt(R0, .2), pt(R0, BF)] if q > 0 else [pt(L0, BF), pt(L0, .13)])
        s = w.L * (.44 if q > 0 else .56)
        fassade(g, w, [s], [(s, 'stein')], [(s, 'stein')], [], [(w.L - .85, w.L)] if q > 0 else [(0, .85)])
    # gerade Außenstücke
    for q in (1, -1):
        w = Wand([pt(R0, BF), pt(BG, BF)] if q > 0 else [pt(-BG, BF), pt(L0, BF)])
        s = R0 - 9.05 if q > 0 else 9.05 - BG
        e = [(0, 1.02)] if q > 0 else [(w.L - 1.02, w.L)]
        fassade(g, w, [s], [(s, 'haube')], [(s, 'muschel')], [(w.L - .35, w.L)] if q > 0 else [(0, .35)], e)
    # geschwungene Mitte, sie beginnt 10 cm vor den Außenstücken: schmale Stirn dazwischen
    for q in (1, -1):
        w = Wand([pt(q * BG, BF), pt(q * BG, BF - .10)][::q])
        g.rect(w, 0, w.L, YP - .1, YC - .05, 0, WEISS, age=.35, ash=0)
    f = np.linspace(BG, -BG, 29)
    w = Wand([pt(a, BF - .10 - .75 * (1 - (a / BG) ** 2)) for a in f], glatt=True, ds=.45)
    kreuz = lambda a: w.L / 2 - a * w.L / (2 * BG)
    ops = []
    for a in (3.66, -3.66):
        s = kreuz(a)
        ops.append(fenster(g, w, s, T0 + .83, T0 + 3.85, krone=None, br=1.5))
        ops.append(fenster(g, w, s, T0 + 6.15, T0 + 8.83, krone='stein', raum=3))
        medaillon(g, w, s, T0 + 4.92)
    # Balkontür mit Gewände, Verdachung und Gehängen
    s = kreuz(0)
    g.raum = 1
    tb = Op(s, 1.55, T0 + 5.25, T0 + 8.85, 'seg', .32)
    g.fenster(w, tb, .34, frame=[(.36, 0), (.36, .12), (.30, .17), (.12, .17), (.08, .07), (0, .04)], cols=2, rows=1, bar=.07, rahmen=.10, glas='GlasHaus', holz='Rahmen', age=.5, ash=0)
    g.raum = 0
    g.box(w, tb.a, tb.b, T0 + 7.72, T0 + 7.86, -.32, -.20, 'Rahmen', faces='ftb', **N0)
    for x in (-.38, .38):
        g.box(w, s + x - .02, s + x + .02, tb.y0, T0 + 7.72, -.32, -.27, 'Rahmen', faces='flr', **N0)
    for r_ in (.28, .52):
        t_ = np.linspace(.15, math.pi - .15, 9)
        P = [w.xz(s + r_ * 1.25 * math.cos(q), -.28) for q in t_]
        g.tube('Rahmen', [(p[0], T0 + 7.86 + r_ * 1.35 * math.sin(q), p[1]) for p, q in zip(P, t_)], .018, 4, **N0)
    haube(g, w, s, T0 + 9.62, 2.75, 'schweif', rise=.40, dick=.22, aus=.44, age=.72)
    for q in (-1, 1):
        zweig(g, w, s + q * 1.18, T0 + 9.5, s + q * 1.24, T0 + 7.2, .16, n=7, bieg=0)
        konsole(g, w, s + q * 1.12, T0 + 9.05, T0 + 9.66, .22, .34, age=.6)
    ops.append(tb)
    # Portalöffnung
    po = Op(s, 1.86, T0 + .35, T0 + 3.10)
    lo = [o for o in ops if o.y0 < T0 + 4] + [po]
    hi = [o for o in ops if o.y0 > T0 + 4 and o is not tb]
    g.panel(w, 0, w.L, YP - .4, T0 + 5.25, lo, mat=WEISS, age=.32, ash=0)
    g.panel(w, 0, w.L, T0 + 5.25, YC - .76, hi + [tb], mat=WEISS, age=.30, ash=0)
    for q in (-1, 1):
        a = s + q * 2.05
        sp = (0, s - 1.62) if q < 0 else (s + 1.62, w.L)
        g.sweep('Stone', w.teil(*sp), [(.14, T0 - 1.0), (.14, YP - .10), (.10, YP - .03), (0, YP)], age=.82, ash=1.0)
        # Kolossallisenen mit Kartuschen
        x = kreuz(-q * 5.75)
        lisene(g, w, x - .58, x + .58, YP, YC - .8, .10)
        muschel(g, w, x, T0 + 9.55, .42)
        zweig(g, w, x, T0 + 8.0, x, T0 + 7.1, .14, d=.12, bieg=0)
        g.grp = 'nah'
        g.sweep(WEISS, oval(x, T0 + 8.78, .24, .36, 18, .12), [(.03, .10), (.03, .17), (-.03, .18), (-.08, .14), (-.24, .15)], w=w, plane='v', closed=True, age=.35, ash=0)
        for e in (-1, 1):
            akanthus(g, w, [(x + e * .06, T0 + 8.22), (x + e * .34, T0 + 8.30), (x + e * .42, T0 + 8.70), (x + e * .34, T0 + 9.06)], .03, .018, .17, .11, ende=e)
            akanthus(g, w, [(x + e * .04, T0 + 9.20), (x + e * .22, T0 + 9.36), (x + e * .36, T0 + 9.28)], .028, .014, .16, .11)
            akanthus(g, w, [(x + e * .02, T0 + 4.15), (x + e * .20, T0 + 4.45), (x - e * .06, T0 + 4.85), (x + e * .16, T0 + 5.25), (x, T0 + 5.60)], .022, .012, .15, .11)
        g.grp = 'main'
    schweifgiebel(g, w, w.L, mitte_kurve(), kreuz, 3.6)
    giebelrelief(g, w, kreuz)
    portal_(g, w, s, po)
    # Vase auf dem Scheitel, Puttengruppen auf den Schultern
    vase(g, w, s, YC + 2.86)
    for q in (-1, 1):
        x, z = w.xz(kreuz(q * 5.78), .12)
        g.sweep('Stone', viereck(w, kreuz(q * 5.78), .12, .42), [(0, YC), (0, YC + .22), (.03, YC + .25), (.03, YC + .32), (0, YC + .34)], closed=True, age=.95, ash=0)
        putten(g, x, YC + .32, z, w.yaw(kreuz(q * 5.78)))


def viereck(w, s, d, h):
    P = [w.xz(s - h, d - h), w.xz(s + h, d - h), w.xz(s + h, d + h), w.xz(s - h, d + h)]
    return P if flaeche2(P) < 0 else P[::-1]


def putten(g, x, y, z, yaw):
    """dunkle Kindergruppe: zwei Figuren aus dem Figurenvorrat, sitzend und stehend"""
    c, s = math.cos(yaw), math.sin(yaw)
    for dx, dz, dr, m, nm in ((-.26, 0, .5, 1.62, 'putto_b'), (.30, .05, -.5, 1.9, 'putto_a')):
        g.fig(nm, x + dx * c + dz * s, y, z - dx * s + dz * c, yaw + dr, m)


def vase(g, w, s, y):
    """bekrönende Prunkvase mit Widderköpfen"""
    x, z = w.xz(s, .10)
    k = dict(age=.97, ash=0)
    g.sweep('Stone', viereck(w, s, .10, .40), [(0, y - .25), (0, y + .10), (.04, y + .14), (.04, y + .22), (-.05, y + .26), (-.39, y + .27)], closed=True, **k)
    g.lathe('Stone', (x, z), [(.30, y + .26), (.32, y + .36), (.17, y + .50), (.20, y + .58), (.42, y + .82), (.56, y + 1.12), (.58, y + 1.30), (.44, y + 1.42), (.34, y + 1.54), (.46, y + 1.64), (.44, y + 1.72), (.22, y + 1.84),
                                (.16, y + 1.96), (.24, y + 2.06), (.17, y + 2.18), (.09, y + 2.28), (.12, y + 2.36), (0, y + 2.46)], 18, **k)
    for i in range(8):
        a = math.radians(45 * i + 22)
        c, q = math.cos(a), math.sin(a)
        g.leaf((x + .22 * c, y + .56, z + .22 * q), (c, 0, q), (0, 1, 0), .62, .34, .30, nu=3, nv=5, **k)
    for i in range(4):
        a = math.radians(90 * i + 45)
        c, q = math.cos(a), math.sin(a)
        g.lathe('Stone', (x + .60 * c, z + .60 * q), [(0, y + 1.02), (.10, y + 1.08), (.14, y + 1.22), (.12, y + 1.36), (0, y + 1.44)], 8, **k)


def portaltuer(g, w, s, br, y0, y1, d):
    """zweiflügelige Tür, oben geschweift schließende Füllungen, unten kurze Felder"""
    m = 'TuerDunkel'
    g.rect(w, s - br / 2, s + br / 2, y0, y1, d, m, **N0)
    pr = [(0, d), (0, d + .05), (-.045, d + .02), (-.09, d + .02), (-.14, d + .055)]
    yq = y0 + (y1 - y0) * .34
    for q in (-1, 1):
        a, b = sorted((s + q * .10, s + q * (br / 2 - .09)))
        g.sweep(m, [(a, y0 + .22), (a, yq - .10), (b, yq - .10), (b, y0 + .22)], pr, w=w, plane='v', closed=True, **N0)
        g.rect(w, a + .14, b - .14, y0 + .36, yq - .24, d + .055, m, **N0)
        o = [(b - (b - a) * u, y1 - .30 + .15 * (.5 - .5 * math.cos(math.pi * (u if q > 0 else 1 - u)))) for u in np.linspace(0, 1, 9)][::-1]
        g.sweep(m, [(a, yq + .10)] + o + [(b, yq + .10)], pr, w=w, plane='v', closed=True, **N0)
        S = np.linspace(a + .14, b - .14, 9)
        g.between(w, S, np.full(9, yq + .24), np.interp(S, [x for x, _ in o], [y for _, y in o]) - .14, d + .055, m, **N0)
        g.box(w, a - .05, b + .05, yq - .055, yq + .055, d, d + .04, m, faces='ftb', **N0)
    g.box(w, s - .055, s + .055, y0, y1, d, d + .085, m, faces='flr', **N0)
    x, z = w.xz(s + .13, d + .10)
    x1, z1 = w.xz(s + .26, d + .10)
    g.tube('Messing', [(x, y0 + 1.05, z), (x1, y0 + 1.05, z1)], .013, 6, **N0)
    g.box(w, s + .105, s + .155, y0 + .92, y0 + 1.12, d + .05, d + .075, 'Messing', **N0)


def oberlicht(g, w, s, br, y0, y1, d):
    """vergoldetes Schmiedegitter: Rahmen, große Endschnecken, Herzform in der Mitte"""
    k = dict(mat='Gold')
    h = y1 - y0
    m = (y0 + y1) / 2
    for a, b, u, o in ((s - br / 2, s + br / 2, y0 - .03, y0), (s - br / 2, s + br / 2, y1, y1 + .03), (s - br / 2, s - br / 2 + .03, y0, y1), (s + br / 2 - .03, s + br / 2, y0, y1)):
        g.box(w, a, b, u, o, d - .02, d + .025, 'Gold', faces='flrtb', **N0)
    vor = g.grp
    g.grp = 'nah'
    for q in (-1, 1):
        volute(g, w, s + q * (br / 2 - .19), m, h * .47, -q, d=d, dick=.021, a0=math.pi / 2, w_=1.75, **k)
        volute(g, w, s + q * .17, m + .01, h * .38, q, d=d, dick=.021, a0=-math.pi / 2, w_=1.5, **k)
        for e, x, y, r in ((1, .42, m - h * .30, .075), (-1, .42, m + h * .30, .075), (1, .60, m - h * .33, .06), (-1, .34, m - h * .36, .05)):
            volute(g, w, s + q * x, y, r, e * q, d=d, dick=.015, a0=e * .8, w_=1.3, **k)
        for (x0, v0), (x1, v1) in (((.50, 0), (.42, 1)), ((.36, 0), (.44, 1)), ((.36, .55), (.52, .55)), ((0, .12), (.17, 0))):
            p, t = w.xz(s + q * x0, d), w.xz(s + q * x1, d)
            stab(g, (p[0], y0 + h * v0, p[1]), (t[0], y0 + h * v1, t[1]), .013, mat='Gold')
    g.scheibe(w, s, y0 + .09, [(.07, d), (.06, d + .03), (0, d + .045)], 9, 'Gold', sq=(1.0, 1.15), **N0)
    g.grp = vor


def akanthus(g, w, pts, r0, r1, blatt, d=.03, mat=WEISS, ende=0, n=None):
    """Akanthusranke: Stängel entlang pts [(s, y)], beidseitig gelappte Blätter, am Ende eine Schnecke"""
    P = np.array(weich(pts, 5), float)
    L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
    u = L / L[-1]
    X = [w.xz(p[0], d + .06 * math.sin(math.pi * v)) for p, v in zip(P, u)]
    g.tube(mat, [(x[0], p[1], x[1]) for x, p in zip(X, P)], [r0 + (r1 - r0) * v for v in u], 6, age=.3, ash=0)
    n = n or max(3, int(L[-1] / (blatt * .42)))
    for i in range(n):
        v = (i + .5) / n
        s, y = np.interp(v, u, P[:, 0]), np.interp(v, u, P[:, 1])
        h = .02
        t = math.atan2(np.interp(min(v + h, 1), u, P[:, 1]) - np.interp(max(v - h, 0), u, P[:, 1]), np.interp(min(v + h, 1), u, P[:, 0]) - np.interp(max(v - h, 0), u, P[:, 0]))
        x, z = w.xz(s, d)
        _, nn = w.at(np.array([s]))
        aus, tw = np.array([nn[0, 0], 0, nn[0, 1]]), np.array([nn[0, 1], 0, -nn[0, 0]])
        for e in (-1, 1):
            a = t + e * (.75 + .25 * v)
            g.leaf((x, y, z), aus, tw * math.cos(a) + np.array([0, 1, 0]) * math.sin(a), blatt * (1.05 - .45 * v), blatt * (.62 - .25 * v), blatt * .30, mat, nu=5, nv=5, age=.3, ash=0)
    if ende:
        t = math.atan2(P[-1, 1] - P[-2, 1], P[-1, 0] - P[-2, 0])
        r = r1 * 4.2
        c = P[-1] + r * np.array([-math.sin(t), math.cos(t)]) * ende
        volute(g, w, c[0], c[1], r, ende, d=d + .02, dick=r1 * 1.05, mat=mat, a0=t - ende * math.pi / 2, w_=1.4)
        g.scheibe(w, c[0], c[1], [(r * .34, d), (r * .26, d + .09), (0, d + .12)], 9, mat, age=.3, ash=0)


def oval(s, y, a, b, n=26, spitz=0.0):
    """Kartuschenumriss, Umlauf wie die Öffnungskonturen; spitz zieht den Fuß zusammen"""
    t = np.linspace(-math.pi / 2, -math.pi / 2 - 2 * math.pi, n + 1)[:-1]
    return [(s + a * math.cos(q) * (1 + spitz * math.sin(q)), y + b * math.sin(q)) for q in t]


def giebelrelief(g, w, kreuz):
    """Wappenkartusche mit vergoldetem Monogramm, Königskrone und Akanthusranken"""
    s, y = kreuz(0), YC + .62
    vor = g.grp
    k = dict(age=.34, ash=0)
    g.sweep(WEISS, oval(s, y, .64, .80, spitz=.10), [(.13, 0), (.15, .10), (.08, .18), (0, .17), (-.05, .09), (-.10, .07)], w=w, plane='v', closed=True, **k)
    g.scheibe(w, s, y, [(.58, .07), (.44, .13), (.22, .17), (0, .18)], 24, WEISS, sq=(.95, 1.24), **k)
    # Krone: Reif mit Zacken, fünf Bügel mit Perlen, Kreuz
    yk = y + 1.10
    for r, a, b in ((.40, -.10, .0), (.44, .0, .10), (.40, .10, .20)):
        V = [(s - r, yk + a), (s - r, yk + b), (s + r, yk + b), (s + r, yk + a)]
        g.sweep(WEISS, [(s - r, 0), (s - r * .72, .22), (s, .31), (s + r * .72, .22), (s + r, 0)], [(0, yk + a), (.02, (2 * yk + a + b) / 2), (0, yk + b), (-.05, yk + b)], w=w, **k)
    for i in range(7):
        x = (i - 3) / 3.0
        d = .29 * math.sqrt(max(0, 1 - x * x * .92))
        g.scheibe(w, s + .40 * x, yk + .27, [(.062, d - .03), (.05, d + .05), (0, d + .075)], 8, WEISS, sq=(.9, 1.35), **k)
    for i in range(5):
        x = (i - 2) / 2.0
        B = [(.38 * x, .22, .27 * math.sqrt(max(0, 1 - x * x * .9))), (.45 * x, .42, .27 * math.sqrt(max(0, 1 - x * x * .8))), (.30 * x, .60, .20), (.05 * x, .66, .14)]
        g.tube(WEISS, [(w.xz(s + a, d)[0], yk + b, w.xz(s + a, d)[1]) for a, b, d in B], .036, 6, **k)
        for a, b, d in B[1:3]:
            g.scheibe(w, s + a, yk + b, [(.05, d), (.04, d + .055), (0, d + .07)], 7, WEISS, **k)
    g.scheibe(w, s, yk + .72, [(.085, .10), (.075, .20), (0, .24)], 10, WEISS, **k)
    g.box(w, s - .022, s + .022, yk + .78, yk + .98, .13, .18, WEISS, **k)
    g.box(w, s - .07, s + .07, yk + .86, yk + .90, .13, .18, WEISS, **k)
    g.grp = 'nah'
    for q in (-1, 1):                                  # Monogramm aus gespiegelten Schleifen
        for x, h, r, um, a0, n_ in ((.10, .20, .17, 1, 1.2, 1.2), (.12, -.14, .15, -1, 1.9, 1.2), (.05, .02, .21, 1, -.4, .8)):
            volute(g, w, s + q * x, y + h, r, um * q, a0=a0 if q > 0 else math.pi - a0, d=.175, dick=.020, mat='Gold', w_=n_)
        Z = lambda *p: [(s + q * a, y + b) for a, b in p]
        akanthus(g, w, Z((.48, .74), (.78, .86), (1.06, .66), (1.02, .34), (.80, .10), (.84, -.22), (1.10, -.40)), .075, .045, .34, .05, ende=q)
        akanthus(g, w, Z((.95, .30), (1.30, .42), (1.62, .24), (1.74, -.06)), .06, .035, .30, .04, ende=-q)
        akanthus(g, w, Z((.22, -.86), (.62, -.92), (1.02, -.78), (1.40, -.50), (1.78, -.42), (2.10, -.56)), .065, .035, .28, .04, ende=q)
        akanthus(g, w, Z((1.72, -.30), (2.10, -.16), (2.46, -.28), (2.72, -.54)), .05, .028, .23, .03, ende=-q)
        akanthus(g, w, Z((2.20, -.72), (2.70, -.80), (3.15, -.70), (3.55, -.78), (3.95, -.90)), .04, .018, .17, .02)
        akanthus(g, w, Z((.55, .95), (.72, 1.16), (.98, 1.12)), .05, .03, .22, .05, ende=-q)
    for i in range(5):                                 # Muschel am Fuß der Kartusche
        a = math.radians(-150 + 30 * i)
        x, z = w.xz(s, .10)
        _, nn = w.at(np.array([s]))
        g.leaf((x, y - .78, z), np.array([nn[0, 0], 0, nn[0, 1]]), np.array([nn[0, 1], 0, -nn[0, 0]]) * math.cos(a) + np.array([0, 1, 0]) * math.sin(a), .36, .20, .12, WEISS, nu=3, nv=5, lobes=False, **k)
    g.grp = vor


def portal_(g, w, s, po):
    """Säulenportal mit geschwungenem Gebälk, Balkon mit durchbrochener Brüstung und Vasen"""
    y0 = T0 + .35
    k = dict(age=.62, ash=0)
    # drei Stufen
    for i in range(3):
        e = .34 * (2 - i)
        P = [(s - 1.75 - e, .1), (s - 1.75 - e, 1.15 + e), (s + 1.75 + e, 1.15 + e), (s + 1.75 + e, .1)]
        y = T0 + .1167 * (i + 1)
        g.sweep('Stone', P, [(0, y - .1167 - (.3 if i == 0 else .02)), (0, y - .015), (-.015, y)], w=w, age=.7, ash=0)
        g.box(w, s - 1.735 - e, s + 1.735 + e, y - .01, y, 0, 1.135 + e, faces='t', age=.65, ash=0)
    # Rückwand des Portals und Türgewände
    g.box(w, s - 1.55, po.a - .28, y0, T0 + 4.35, 0, .16, faces='fl', **k)
    g.box(w, po.b + .28, s + 1.55, y0, T0 + 4.35, 0, .16, faces='fr', **k)
    g.box(w, po.a - .28, po.b + .28, po.y1 + .28, T0 + 4.35, 0, .16, faces='f', **k)
    c = [(po.a, y0), (po.a, po.y1), (po.b, po.y1), (po.b, y0)]
    g.sweep('Stone', c, [(.28, .10), (.28, .26), (.20, .28), (.17, .22), (.07, .22), (.04, .17), (0, .17), (0, -.42)], w=w, plane='v', **k)
    portaltuer(g, w, s, po.w, y0, T0 + 2.58, -.36)
    g.raum = 1
    ol = Op(s, po.w, T0 + 2.68, po.y1)
    g.fenster(w, ol, .36, glas='GlasHaus', cols=1, rows=1, holz='Rahmen', age=.5, ash=0)
    g.raum = 0
    g.box(w, po.a, po.b, T0 + 2.56, T0 + 2.70, -.36, -.20, 'Rahmen', faces='ftb', **N0)
    oberlicht(g, w, s, po.w, T0 + 2.72, T0 + 3.07, -.27)
    # ovales vergoldetes Gitter mit Kranz
    g.scheibe(w, s, T0 + 3.86, [(.56, .14), (.56, .22), (.48, .27), (.42, .20), (.41, .10)], 22, sq=(1.0, .70), **k)
    g.scheibe(w, s, T0 + 3.86, [(.42, .12), (0, .12)], 20, 'Eisen', sq=(1.0, .70), **N0)
    g.scheibe(w, s, T0 + 3.86, [(.42, .12), (.42, .155), (.385, .155), (.385, .12)], 24, 'Gold', sq=(1.0, .70), **N0)
    for i in range(8):
        a = math.radians(45 * i + 22)
        volute(g, w, s + .25 * math.cos(a), T0 + 3.86 + .175 * math.sin(a), .11, 1 if i % 2 else -1, d=.145, dick=.019, mat='Gold', a0=a, w_=1.3)
        p, q = w.xz(s + .06 * math.cos(a), .15), w.xz(s + .20 * math.cos(a), .15)
        stab(g, (p[0], T0 + 3.86 + .05 * math.sin(a), p[1]), (q[0], T0 + 3.86 + .14 * math.sin(a), q[1]), .012, mat='Gold')
    g.scheibe(w, s, T0 + 3.86, [(.09, .14), (.05, .20), (0, .21)], 9, 'Gold', **N0)
    for q in (-1, 1):
        zweig(g, w, s + q * .30, T0 + 4.28, s + q * .86, T0 + 3.62, .16, 'Stone', n=5, d=.17, bieg=-.4 * q)
        # Säule auf Postament, dahinter Pilaster
        x = s + q * 1.92
        g.box(w, x - .36, x + .36, T0 - .5, y0 + .28, 0, .98, faces='flrt', c=.03, age=.85, ash=0)
        g.column((x, .60), .245, y0 + .28, T0 + 4.05, w=w, segs=20, age=.60, ash=0)
        g.box(w, x - .26, x + .26, y0 + .28, T0 + 4.05, 0, .22, faces='flr', **k)
        # Gebälkblock
        pr = [(0, T0 + 4.05), (.03, T0 + 4.05), (.03, T0 + 4.28), (.07, T0 + 4.31), (.02, T0 + 4.34), (.02, T0 + 4.50), (.12, T0 + 4.58), (.24, T0 + 4.62), (.24, T0 + 4.70), (.30, T0 + 4.76), (.30, T0 + 4.80)]
        P = [(x - .29, .0), (x - .29, .87), (x + .29, .87), (x + .29, .0)]
        g.sweep('Stone', P, pr, w=w, age=.7, ash=0)
        g.box(w, x - .59, x + .59, T0 + 4.79, T0 + 4.80, 0, 1.17, faces='t', age=.8, ash=0)
        g.box(w, x - .29, x + .29, T0 + 4.05, T0 + 4.06, .0, .87, faces='b', **k)
        prunkvase(g, *w.xz(x, .66), T0 + 4.80)
    # geschwungener Mittelteil des Gebälks
    t = np.linspace(-1, 1, 17)
    pth = [(s + q * 1.63, T0 + 4.05 + .74 * (math.cos(q * math.pi) * .5 + .5) ** 1.15) for q in t]
    g.sweep('Stone', pth, [(.75, 0), (.75, 1.00), (.69, 1.02), (.62, .92), (.52, .88), (.46, .72), (.26, .70), (.22, .74), (.18, .68), (0, .66), (0, 0)], w=w, plane='v', age=.72, ash=0)
    schl = [(s - .16, T0 + 4.62), (s - .26, T0 + 5.44), (s + .26, T0 + 5.44), (s + .16, T0 + 4.62)]
    g.sweep('Stone', schl, [(0, .6), (0, 1.06), (-.03, 1.09)], w=w, plane='v', closed=True, age=.6, ash=0)
    V, N = w.map(np.array([p[0] for p in schl]), np.array([p[1] for p in schl]), np.full(4, 1.09), np.repeat([[0, 0, 1.0]], 4, 0))
    g.add('Stone', V, N, np.array(schl), [(0, 1, 2), (0, 2, 3)], age=.6, ash=0)
    # Balkon: Platte, Brüstung mit Langlöchern
    yb = T0 + 5.25
    B = [(s - 1.55, .0), (s - 1.55, .62), (s - .98, 1.02), (s + .98, 1.02), (s + 1.55, .62), (s + 1.55, .0)]
    g.sweep('Stone', B, [(-.05, yb - .42), (.02, yb - .36), (.10, yb - .22), (.12, yb - .10), (.12, yb), (.05, yb + .02)], w=w, age=.88, ash=0)
    Q = [w.xz(*p) for p in B]
    g.poly('Stone', [(x, yb + .01, z) for x, z in Q], n=(0, 1, 0), age=.8, ash=0)
    g.poly('Stone', [(x, yb - .40, z) for x, z in Q], n=(0, -1, 0), age=.8, ash=0)
    g.sweep('Stone', B, [(.06, yb), (.06, yb + .16), (.0, yb + .20)], w=w, age=.88, ash=0)
    g.sweep('Stone', B, [(.0, yb + .84), (.07, yb + .88), (.09, yb + .98), (.05, yb + 1.03), (-.22, yb + 1.03), (-.24, yb + .90), (-.18, yb + .84), (0, yb + .84)], w=w, age=.90, ash=0)
    for (s0, d0), (s1, d1) in zip(B, B[1:]):
        p, q = w.xz(s0, d0), w.xz(s1, d1)
        ww = Wand([p, q])
        n = max(1, int(round(ww.L / .40)))
        O = [Op(ww.L * (i + .5) / n, .20, yb + .28, yb + .76, 'oval', n=10) for i in range(n)]
        g.panel(ww, 0, ww.L, yb + .18, yb + .86, O, age=.86, ash=0)
        ri = Wand([ww.xz(ww.L, -.14), ww.xz(0, -.14)])
        g.panel(ri, 0, ri.L, yb, yb + .86, [Op(ri.L * (i + .5) / n, .20, yb + .28, yb + .76, 'oval', n=10) for i in range(n)], age=.8, ash=0)
        for o in O:
            g.sweep('Stone', o.contour(), [(.06, 0), (.06, .035), (0, .035), (0, -.14)], w=ww, plane='v', closed=True, age=.86, ash=0)


def prunkvase(g, x, z, y):
    k = dict(age=.97, ash=0)
    g.lathe('Stone', (x, z), [(.24, y), (.24, y + .10), (.13, y + .20), (.12, y + .28), (.30, y + .52), (.36, y + .74), (.30, y + .92), (.20, y + 1.00), (.26, y + 1.08), (.14, y + 1.18), (.10, y + 1.26), (.13, y + 1.34), (0, y + 1.46)], 14, **k)
    for i in range(6):
        a = math.radians(60 * i)
        c, q = math.cos(a), math.sin(a)
        g.leaf((x + .15 * c, y + .30, z + .15 * q), (c, 0, q), (0, 1, 0), .46, .26, .24, nu=3, nv=4, **k)


def stirn(g, seite):
    """Stirnseite mit Segmentgiebel und Ovalfenster"""
    b0 = .2 if seite > 0 else -.23
    w = Wand([pt(OST, BS), pt(OST, b0)] if seite > 0 else [pt(WEST, b0), pt(WEST, BS)])
    m = w.L / 2
    unten = -3.2 if seite < 0 else DECK - .2             # im Westen bis zur Gasse, die Terrassenmauer stößt hier an
    o = Op(m, 1.5, T0 + 1.05, T0 + 3.55, 'seg', .22)
    lo = [] if seite < 0 else [(m, 'haube')]
    fassade(g, w, [m], lo, [(m, 'haube')], [(1.35, 2.2), (w.L - 2.2, w.L - 1.35)], [(0, 1.02), (w.L - 1.02, w.L)], y0=unten, tueren=[o] if seite < 0 else [])
    if seite < 0:                                      # Tür zur Terrasse
        g.raum = 4
        g.fenster(w, o, .30, d=.02, frame=FF, cols=2, rows=3, glas='GlasHaus', holz='Rahmen', age=.45, ash=0)
        g.raum = 0
        haube(g, w, m, o.top + .62, 2.25, 'schweif', rise=.42, dick=.20, aus=.34, age=.7)
        g.box(w, m - 1.3, m + 1.3, T0 + .6, T0 + 1.05, 0, .42, faces='flrt', c=.02, age=.7, ash=0)
    if seite > 0:                                      # Kellerfenster im hohen Sockel
        for q in (-1.9, 1.9):
            g.box(w, m + q - .62, m + q + .62, T0 - 1.55, T0 - .35, .10, .20, faces='flrtb', c=.02, age=.7, ash=0)
            g.rect(w, m + q - .42, m + q + .42, T0 - 1.36, T0 - .54, .205, 'Eisen', **N0)
    P = weich([(w.L / 2, 0), (3.2, 0), (2.92, .06), (2.66, .42), (2.30, .98), (1.75, 1.48), (.95, 1.84), (0, 1.96)], 3)
    kreuz = lambda a: m - a
    pth = schweifgiebel(g, w, w.L, P, kreuz, 3.2)
    o = Op(m, 1.30, YC - .20, YC + .72, 'oval')
    g.raum = 2
    g.scheibe(w, m, YC + .26, [(.92, .0), (.92, .09), (.82, .14), (.72, .10), (.66, .03), (.64, .0)], 26, 'Stone', sq=(1.0, .72), age=.5, ash=0)
    g.scheibe(w, m, YC + .26, [(.66, .012), (0, .012)], 24, 'Rahmen', sq=(1.0, .72), **N0)
    S = o.ss()
    q = .90
    g.between(w, m + (S - m) * q, (o.lo(S) - YC - .26) * q + YC + .26, (o.hi(S) - YC - .26) * q + YC + .26, .02, 'GlasHaus', age=0, ash=0)
    g.raum = 0
    for a in range(6):
        t = math.radians(60 * a + 30)
        p, r = w.xz(m + .28 * math.cos(t), .035), w.xz(m + .60 * math.cos(t), .035)
        stab(g, (p[0], YC + .26 + .20 * math.sin(t), p[1]), (r[0], YC + .26 + .43 * math.sin(t), r[1]), .016, mat='Rahmen')
    schluss(g, w, m, YC + .88, YC + 1.42, .5)
    for q in (-1, 1):
        girlande(g, w, m + q * .75, m + q * 1.75, YC + .42 - (0 if q < 0 else 0), .55, .02, r=.10, alt=.35)
    x, z = w.xz(m, -.05)
    g.sweep('Stone', viereck(w, m, -.05, .26), [(0, YC + 1.85), (0, YC + 2.20), (.04, YC + 2.24), (.04, YC + 2.30), (-.25, YC + 2.32)], closed=True, age=.95, ash=0)
    g.lathe('Stone', (x, z), [(.10, YC + 2.30), (.12, YC + 2.38)] + [(.33 * math.sin(a), YC + 2.68 - .33 * math.cos(a)) for a in np.linspace(.4, math.pi, 9)], 16, age=.97, ash=0)


def suedseite(g):
    """schmucklose Rückseite zur Terrassengasse über hohem Sandsteinsockel, drei Anbauten"""
    w = Wand([pt(WEST, BS), pt(OST, BS)])
    anb = [(-15.65, -13.36), (-9.64, -7.48), (-3.76, -1.69)]
    S = [a - WEST for a in (-28.9, -25.3, -21.7, -18.1, -11.5, -5.6, .9, 4.5, 7.6, 14.8, 18.2, 21.7, 25.3, 28.9)]
    ops = []
    for s in S:
        for y0, y1, r in ((T0 + .83, T0 + 3.65, 4), (T0 + 6.15, T0 + 8.83, 3)):
            if r == 4 and abs(s - (10.45 - WEST)) < 2.4:
                continue
            ops.append(fenster(g, w, s, y0, y1, br=1.34, krone=None, raum=r, schmuck=False))
    g.panel(w, 0, w.L, YP, T0 + 4.9, [o for o in ops if o.y0 < T0 + 4], mat=WEISS, age=.34, ash=0)
    g.panel(w, 0, w.L, T0 + 4.9, YC - .76, [o for o in ops if o.y0 > T0 + 4], mat=WEISS, age=.32, ash=0)
    for a, b in ((0, 1.02), (w.L - 1.02, w.L)):
        bandlisene(g, w, a, b, YP, T0 + 9.62)
    g.box(w, -.054, w.L + .054, T0 + 9.62, T0 + 9.95, 0, .055, WEISS, faces='ftblr', age=.3, ash=0)
    m = 12.3 - WEST
    g.sweep('Stone', verlaengert(w, m, w.L, 0, .139), [(.14, DECK - .2), (.14, YP - .10), (.10, YP - .03), (0, YP)], caps=True, age=.80, ash=1.0)
    g.sweep('Stone', w.teil(0, m), [(.34, -3.2), (.22, 1.4), (.30, 1.46), (.30, 1.60), (.14, 1.70), (.14, YP - .10), (.10, YP - .03), (0, YP)], caps=True, age=.86, ash=1.0)
    # Eckpfeiler zwischen Gassendurchfahrt und Haus
    Q = [pt(-31.80, 6.5), pt(-31.80, 8.26), pt(-30.9, 8.26), pt(-30.9, 6.5)]
    Q = Q if flaeche2(Q) < 0 else Q[::-1]
    g.sweep('Stone', Q, [(.03, -3.2), (0, 1.42), (.07, 1.47), (.07, 1.62), (-.12, 1.72), (-.12, YP - .12), (-.44, YP - .04)], closed=True, age=.88, ash=1.0)
    for s in np.arange(2.6, m - 1, 4.2):
        if any(a - .9 < s + WEST < b + .9 for a, b in anb):
            continue
        g.box(w, s - .62, s + .62, 2.4, 3.5, .12, .24, faces='flrtb', c=.02, age=.7, ash=0)
        g.rect(w, s - .42, s + .42, 2.6, 3.3, .245, 'Eisen', **N0)
    for s in (.35, 21.0, 40.5, w.L - .35):
        rohr(g, w, s, DECK if s > m else -2.4, YC - .5, d=.36, r=.06, mat='Kupfer')
    for a0, a1 in anb:
        P = [pt(a0, BS), pt(a0, 11.12), pt(a1, 11.12), pt(a1, BS)]
        for p, q in zip(P, P[1:]):
            ww = Wand([p, q])
            o = []
            if ww.L < 2.6:
                for y in (T0 + 1.2, T0 + 6.2):
                    o.append(fenster(g, ww, ww.L / 2, y, y + 1.9, br=.9, raum=2, schmuck=False))
            g.panel(ww, 0, ww.L, YP, T0 + 4.9, [x for x in o if x.y0 < T0 + 4], mat=WEISS, age=.34, ash=0)
            g.panel(ww, 0, ww.L, T0 + 4.9, YC - 1.3, [x for x in o if x.y0 > T0 + 4], mat=WEISS, age=.32, ash=0)
        g.sweep('Stone', P, [(.20, -3.2), (.12, 1.4), (.20, 1.46), (.20, 1.60), (.10, 1.70), (.10, YP - .08), (0, YP)], age=.86, ash=1.0)
        g.sweep('Stone', P, [(0, YC - 1.55), (.06, YC - 1.5), (.18, YC - 1.36), (.24, YC - 1.24), (.23, YC - 1.2), (0, YC - 1.2)], age=.7, ash=0)
        g.dach('Kupfer', [(p[0], y, p[1]) for p, y in zip([pt(a0 - .2, BS), pt(a0 - .2, 11.35), pt(a1 + .2, 11.35), pt(a1 + .2, BS)], (YC - .8, YC - 1.2, YC - 1.2, YC - .8))], age=.5, ash=0)
        n = np.array(pt(1, 0)) - np.array(pt(0, 0))
        for a, q in ((a0, -1), (a1, 1)):                          # Zwickel zwischen Kranz und Pultdach
            g.poly(WEISS, [(pt(a + q * .19, b)[0], y, pt(a + q * .19, b)[1]) for b, y in ((BS, YC - 1.25), (BS, YC - .81), (11.33, YC - 1.2), (11.33, YC - 1.25))], n=(n[0] * q, 0, n[1] * q), age=.5, ash=0)
        g.kol(P, -3, YC - 1.2)


def mansarde(g, a0, a1, b0, b1, first, enden=(1, 1), k=1.0):
    """geschweiftes Mansarddach mit Knickgesims und flachem Walm darüber; enden = Walm im Westen, im Osten"""
    R = [pt(a1, b0), pt(a0, b0), pt(a0, b1), pt(a1, b1)]
    pr = [(.50, YC + .01), (.46, YC + .07), (.14, YC + .26), (-.16, YC + .60), (-.46, YC + 1.10), (-.74, YC + 1.66), (-.96, YC + 2.22), (-.84, YC + 2.26), (-.82, YC + 2.36), (-1.02, YC + 2.42)]
    g.sweep('Kupfer', R, pr, closed=True, age=.45, ash=0)
    i = 1.02
    y0, y1 = YC + 2.42, YC + first
    h = (b1 - b0) / 2 - i
    m = (b0 + b1) / 2
    P = lambda a, b, y: (*pt(a, b), y)
    q = lambda *v: [(p[0], p[2], p[1]) for p in v]
    A0, A1 = a0 + i, a1 - i
    w0, w1 = A0 + (h * 1.0 if enden[0] else 0), A1 - (h * 1.0 if enden[1] else 0)
    n = max(1, int((w1 - w0) / 4))
    f = np.linspace(w0, w1, n + 1)
    for s, b in ((-1, b0 + i), (1, b1 - i)):
        for x, y in zip(f, f[1:]):
            g.dach('Kupfer', q(P(x, b, y0), P(y, b, y0), P(y, m, y1), P(x, m, y1)), age=.38, ash=0)
        if enden[0]:
            g.dach('Kupfer', q(P(A0, b, y0), P(w0, b, y0), P(w0, m, y1)), age=.38, ash=0)
        if enden[1]:
            g.dach('Kupfer', q(P(A1, b, y0), P(w1, b, y0), P(w1, m, y1)), age=.38, ash=0)
    if enden[0]:
        g.dach('Kupfer', q(P(A0, b0 + i, y0), P(A0, b1 - i, y0), P(w0, m, y1)), age=.38, ash=0)
    if enden[1]:
        g.dach('Kupfer', q(P(A1, b0 + i, y0), P(A1, b1 - i, y0), P(w1, m, y1)), age=.38, ash=0)
    # First- und Gratwulste
    g.tube('Kupfer', q(P(w0, m, y1 + .02), P(w1, m, y1 + .02)), .06, 6, age=.5, ash=0)
    for e, x, z in ((enden[0], w0, A0), (enden[1], w1, A1)):
        if e:
            for b in (b0 + i, b1 - i):
                g.tube('Kupfer', q(P(x, m, y1 + .02), P(z, b, y0 + .02)), .05, 6, age=.5, ash=0)


def gaube(g, a, b, nord=True, oval=False, klein=False):
    """Dachgaube mit Sandsteinrahmen, Stichbogen- oder Ovalfenster"""
    e = 1 if nord else -1
    w = Wand([pt(a + e * 1.5, b), pt(a - e * 1.5, b)])
    g.raum = 2
    tief = 1.7
    if oval:
        o = Op(1.5, 1.02, YC + .62, YC + 1.32, 'oval')
        g.fenster(w, o, .20, frame=[(.42, -tief), (.42, 0), (.36, .06), (.12, .06), (.06, .02), (0, .02)], cols=2, rows=2, bar=.03, rahmen=.06, glas='GlasHaus', holz='Rahmen', age=.55, ash=0)
        g.box(w, .72, 2.28, YC + .05, YC + .45, -.8, .03, faces='flrt', age=.65, ash=0)
        top = YC + 1.74
    else:
        br, y0, y1 = (.8, YC + .55, YC + 1.45) if klein else (1.08, YC + .46, YC + 1.88)
        o = Op(1.5, br, y0, y1 - .2, 'seg', .2)
        g.fenster(w, o, .20, frame=[(.36, -tief), (.36, 0), (.31, .06), (.10, .06), (.05, .02), (0, .02)], cols=2, rows=3, bar=.028, rahmen=.06, glas='GlasHaus', holz='Rahmen', age=.55, ash=0)
        g.box(w, 1.5 - br / 2 - .42, 1.5 + br / 2 + .42, YC + .04, y0, -.8, .06, faces='flrt', age=.65, ash=0)
        top = o.top + .36
        for q in (-1, 1):
            volute(g, w, 1.5 + q * (br / 2 + .48), YC + .62, .20, q, d=-.05, dick=.06, mat='Stone', a0=math.pi / 2)
    g.raum = 0
    # Kupferhaut auf der Verdachung
    h = (o.w / 2 + .46)
    r = .34 if not oval else .44
    R = (h * h + r * r) / (2 * r)
    S = np.linspace(-h, h, 9)
    Y = top + .05 - R + np.sqrt(R * R - S * S)
    V, N = np.empty((9, 3, 3)), np.empty((9, 3, 3))
    for i, (s, y) in enumerate(zip(S, Y)):
        for j, d in enumerate((.16, -.4, -tief - .2)):
            x, z = w.xz(1.5 + s, d)
            n = np.array([w.n[0][1] * s, math.sqrt(R * R - s * s), -w.n[0][0] * s]) / R
            V[i, j], N[i, j] = (x, y, z), n
    g.grid('Kupfer', V, N, np.stack([np.repeat(S[:, None], 3, 1), np.repeat(np.array([[.16, -.4, -tief]]), 9, 0)], -1), age=.5, ash=0)
    g.sweep('Stone', [(1.5 + s, y) for s, y in zip(S, Y)], [(-.02, -tief), (-.02, .13), (-.09, .13), (-.14, .06), (-.14, -tief)], w=w, plane='v', caps=True, age=.65, ash=0)
    if nord:
        x, z = w.xz(1.5, -.05)
        g.lathe('Stone', (x, z), [(.11, top), (.10, top + .14), (.05, top + .18), (.12, top + .30), (.13, top + .38), (.07, top + .50), (0, top + .54)], 10, age=.95, ash=0)


def daecher(g):
    # hinter den Giebeln tritt der Dachfuß um seine Ausladung zurück
    mansarde(g, 6.0, OST - .66, .2, BS, 3.55, (0, 1))
    mansarde(g, WEST + .66, -6.0, .13, BS, 3.55, (1, 0))
    mansarde(g, L0, R0, BF + .66, BS, 3.95)
    for a, b in ((BG - .4, R0 + .5), (L0 - .5, -BG + .4)):
        g.dach('Kupfer', [(p[0], y, p[1]) for p, y in ((pt(a, BF - .42), YC + .03), (pt(b, BF - .42), YC + .03), (pt(b, BF + .9), YC + .42), (pt(a, BF + .9), YC + .42))], age=.5, ash=0)
        g.poly('Kupfer', [(p[0], y, p[1]) for p, y in ((pt(a, BF - .42), YC), (pt(b, BF - .42), YC), (pt(b, BF + .9), YC + .39), (pt(a, BF + .9), YC + .39))], n=(0, -1, 0), age=.5, ash=0)
    # Traufgesims: umlaufend, vor der geschwungenen Mitte unterbrochen; an den Stirnseiten übernimmt der Giebel,
    # das Gesims läuft dafür noch 4 cm um die Hausecke
    Z = [[pt(OST, .24), pt(OST, .2), pt(R0, .2), pt(R0, BF), pt(BG, BF)], [pt(-BG, BF), pt(L0, BF), pt(L0, .13), pt(-22.37, .13), pt(-22.37, -.23), pt(WEST, -.23), pt(WEST, -.19)], [pt(WEST, BS - .04), pt(WEST, BS), pt(OST, BS), pt(OST, BS - .04)]]
    for P in Z:
        g.sweep(WEISS, P, [(d, YC + y) for d, y in KW], caps=True, age=.34, ash=0)
        g.sweep('Stone', P, [(d, YC + y) for d, y in KG], caps=True, age=.88, ash=0)
    # Bucht der Mitte vor dem Mansardfuß mit Blech schließen
    f = np.linspace(BG, -BG, 15)
    V = np.array([[(*pt(a, BF - .10 - .75 * (1 - (a / BG) ** 2) + .12), YC + .03), (*pt(a, BF + .2), YC + .10)] for a in f])[:, :, [0, 2, 1]]
    g.grid('Kupfer', V, np.broadcast_to([0, 1.0, 0], V.shape).copy(), np.stack([np.repeat(f[:, None], 2, 1), np.repeat([[0, 1.0]], 15, 0)], -1), age=.5, ash=0)
    for a, ov in ((27.1, 0), (18.3, 1), (-27.1, 0), (-18.3, 1)):
        gaube(g, a, .30 if a > 0 else .16, True, bool(ov))
    for a in (-27.0, -20.0, -12.5, -5.5, 1.5, 8.5, 15.5, 22.0, 27.8):
        gaube(g, a, BS - .35, False, False, True)
    # Lüftungsgitter am Knick des Mittelbaus, Schornsteine
    for a in (8.6, -8.6):
        w = Wand([pt(a + 1.1, BF + .80), pt(a - 1.1, BF + .80)])
        for i in range(5):
            g.box(w, 0, 2.2, YC + 1.72 + .10 * i, YC + 1.77 + .10 * i, -.3, .06, 'Eisen', **N0)
    for a, b in ((3.5, 3.0), (-16.0, 4.6), (22.5, 4.6)):
        w = Wand([pt(a + .6, b), pt(a - .6, b)])
        schacht(g, w, 0, 1.2, YC + 2.6, YC + 4.5, -.55, 0, WEISS, age=.6, ash=0)
        schacht(g, w, -.06, 1.26, YC + 4.5, YC + 4.62, -.61, .06, 'Stone', age=.8, ash=0)


def untergeschoss(g):
    """Terrasse des Lokals über den Gewölben der Terrassengasse"""
    A, B, C, D = (5.08, 11.32), (34.5, 11.11), (34.39, 7.07), (40.75, 6.76)
    P = [pt(*p) for p in (A, B, C, D)]
    w = Wand([P[0], P[1]])
    ops = []
    for s in (9.6, 14.6, 19.6, 24.6):
        o = Op(s, 2.7, -2.7, -1.0, 'arch', n=14)
        o.rise, o.top = 1.25, .25
        ops.append(o)
        g.sweep('Stone', o.contour(), [(.34, 0), (.34, .07), (.02, .07), (0, .04), (0, -.45)], w=w, plane='v', age=.78, ash=0)
        g.raum = 4
        S = o.ss()
        g.between(w, S, o.lo(S), o.hi(S), -.42, 'GlasHaus', age=0, ash=0)
        g.raum = 0
        for x in (-.9, 0, .9):
            g.box(w, s + x - .04, s + x + .04, -2.7, float(o.hi(s + x)), -.42, -.34, 'Eisen', faces='flr', **N0)
        g.box(w, o.a, o.b, -1.04, -.94, -.42, -.33, 'Eisen', faces='ftb', **N0)
    pr = lambda a: [(0, BRUEST - .16), (.07, BRUEST - .14), (.07, BRUEST - .03), (.05, BRUEST), (-.36, BRUEST + .01), (-.36, DECK - .1)]
    g.panel(w, 0, w.L, -3.2, BRUEST - .16, ops, age=.86, ash=1.0)
    # Ostende der Terrasse und Rücksprung bis an das Haus
    for p, q in ((pt(40.75, 6.76), pt(40.5, -.2)), (pt(40.5, -.2), pt(33.99, -1.80))):
        ww = Wand([p, q])
        g.panel(ww, 0, ww.L, -3.2, BRUEST - .16, [], age=.84, ash=1.0)
        g.sweep('Stone', ww.teil(0, ww.L), pr(0), caps=True, age=.8, ash=0)
    for i, (p, q) in enumerate(zip(P[1:], P[2:])):
        ww = Wand([p, q])
        o = [Op(ww.L * .5, 1.5, -2.6, -.30), ] if i == 0 else [Op(ww.L * .30, 1.0, -2.6, -.45), Op(ww.L * .72, 1.7, -1.6, -.45)]
        for x in o:
            g.raum = 4
            g.fenster(ww, x, .30, frame=[(.20, 0), (.20, .05), (0, .05)], cols=2 if x.w > 1.2 else 1, rows=3, bar=.05, glas='GlasHaus', holz='Eisen', age=.75, ash=0)
            g.raum = 0
            g.box(ww, x.a - .2, x.b + .2, x.y1 + .22, x.y1 + .52, 0, .05, faces='flrtb', age=.35, ash=0)
        g.panel(ww, 0, ww.L, -3.2, BRUEST - .16, o, age=.84, ash=1.0)
    m = 12.4 - 5.08
    g.sweep('Stone', [w.xz(m), P[1], P[2], P[3]], pr(0), caps=True, age=.8, ash=0)
    g.sweep('Stone', [P[0], w.xz(m)], [(0, BRUEST - .16), (.07, BRUEST - .14), (.07, BRUEST - .75), (0, BRUEST - .75)][:2] + [(.05, BRUEST - .1), (-.36, BRUEST - .1)], age=.8, ash=0)
    d = [pt(*p) for p in ((5.08, 11.3), (34.5, 11.1), (34.39, 7.07), (40.7, 6.76), (40.45, -.2), (33.99, -1.80), (31.06, .30), (31.1, 7.86), (5.08, 7.86))]
    g.poly('Platten', [(x, DECK, z) for x, z in d], n=(0, 1, 0), age=.6, ash=1.0)
    o = Wand([pt(5.08, 7.86), pt(5.08, 11.32)])
    g.rect(o, 0, o.L, -3.2, BRUEST - .1, age=.86, ash=1.0)
    g.kol(d, -3.4, DECK)
    for p, q in ((P[0], P[1]), (P[1], P[2]), (P[2], P[3])):
        g.col += quad((p[0], DECK, p[1]), (q[0], DECK, q[1]), (q[0], BRUEST, q[1]), (p[0], BRUEST, p[1]))
    rng = np.random.default_rng(8)
    for a, b, zu in ((36.4, 1.6, 1), (36.6, 4.8, 0), (33.0, 5.2, 0), (29.0, 9.6, 1), (24.5, 9.5, 0), (20.0, 9.6, 1)):
        x, z = pt(a, b)
        schirm(g, x, z, DECK, 1.6, bool(zu), 'SchirmHell')
        for e in (-.9, .9):
            tisch(g, *pt(a + e, b + .25 * e), DECK, rng)


def gang(g):
    """verglaster Verbindungsgang zum Hotel über der Terrassengasse"""
    a0, a1, b0, b1 = 8.8, 12.1, 8.0, 18.4
    yu, yb, yo = 2.0, 3.05, 6.05
    for P in ([pt(a1, b1), pt(a1, b0)], [pt(a0, b0), pt(a0, b1)]):
        w = Wand(P)
        g.box(w, 0, w.L, yu, yb, -.12, .04, 'Blechdeck', faces='flrtb', **N0)
        n = 9
        g.raum = 4
        for j, (u, o) in enumerate(((yb + .06, yb + 1.0), (yb + 1.08, yo - .06))):
            for i in range(n):
                s = w.L * i / n
                g.rect(w, s + .05, s + w.L / n - .05, u, o, -.06, 'GlasHaus', age=0, ash=0)
        g.raum = 0
        for i in range(n + 1):
            s = min(max(w.L * i / n, .05), w.L - .05)
            g.box(w, s - .05, s + .05, yb, yo, -.10, .03, 'Eisen', faces='flr', **N0)
        for y in (yb, yb + 1.0, yo - .08):
            g.box(w, 0, w.L, y, y + .09, -.10, .035, 'Eisen', faces='ftb', **N0)
    # Stirnwand am Hotel; am eigenen Haus sitzt der Gang vor der Fassade
    for P in ([pt(a0, b1), pt(a1, b1)], [pt(a1, b0), pt(a0, b0)]):
        w = Wand(P)
        g.rect(w, 0, w.L, yu, yo + .02, .01, 'Blechdeck', **N0)
    q = [pt(a0, b0), pt(a1, b0), pt(a1, b1), pt(a0, b1)]
    g.poly('Blechdeck', [(x, yo + .22, z) for x, z in gehrung(q[::-1] if flaeche2(q) > 0 else q, .15)], n=(0, 1, 0), **N0)
    r = q[::-1] if flaeche2(q) > 0 else q
    g.sweep('Zink', r, [(-.16, yo), (.05, yo), (.15, yo + .04), (.15, yo + .22)], closed=True, **N0)
    g.poly('Blechdeck', [(x, yu, z) for x, z in q], n=(0, -1, 0), **N0)
    g.poly('PutzWeiss', [(x, yo + .02, z) for x, z in q], n=(0, -1, 0), **N0)
    g.kol(q, yu, yo + .2)


# Berichtigung der Höhen nach der amtlichen Befliegung: (Höhe im Bauplan, Verschiebung)
HOEHEN = [(5.2, 0), (17.8, 1.15), (20.0, 1.1)]


@gehoben(HOEHEN)
def strahler():
    """nur der geschwungene Mittelbau zur Terrasse ist angestrahlt, sonst fällt allein Laternenlicht auf die Wände"""
    return [((pt(a, BF - 2.6)[0], 5.0, pt(a, BF - 2.6)[1]), 500.0) for a in (-4.2, 0.0, 4.2)]


@gehoben(HOEHEN)
def bau():
    g = Geo()
    nordfluegel(g, 1)
    nordfluegel(g, -1)
    mittelbau(g)
    stirn(g, 1)
    stirn(g, -1)
    suedseite(g)
    daecher(g)
    untergeschoss(g)
    gang(g)
    g.kol([pt(OST, .2), pt(R0, .2), pt(R0, BF), pt(BG, BF), pt(0, BF - .85), pt(-BG, BF), pt(L0, BF), pt(L0, .13), pt(WEST, -.2), pt(WEST, BS), pt(OST, BS)], -3, YC + 2.4)
    rng = np.random.default_rng(4)
    # Freisitz vor dem Ostflügel
    for i, a in enumerate((14.5, 18.4, 22.3, 26.2, 30.1)):
        x, z = pt(a, -3.4)
        schirm(g, x, z, T0 + .02, 1.75, i in (1, 4), 'SchirmHell')
        for e in (-1.0, 1.0):
            tisch(g, *pt(a + e, -3.4 + .5 * e), T0 + .02, rng)
            tisch(g, *pt(a + e, -5.6 - .3 * e), T0 + .02, rng)
    for a, b in ((-2.55, -7.3), (2.55, -7.3), (-5.2, -6.3), (5.2, -6.3), (-8.0, -5.2), (8.0, -5.2)):
        kuebelbaum(g, *pt(a, b), T0 + .02, rng)
    return g
