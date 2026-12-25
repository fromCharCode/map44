"""Italienisches Dörfchen, Hauptbau: Erdgeschoss aus bodentiefen Bogenfenstern zwischen ionischen Pilastern, Säulenvorbauten zum
Theaterplatz und zur Elbe, zurückgesetztes Obergeschoss mit Klappläden, Tempelgiebel und hohes Walmdach aus Blech.

Örtliches Netz: a läuft entlang der Platzfront von Nordwest nach Südost, b zeigt zum Theaterplatz, Nullpunkt in der Mitte der Front.
Grundriss LoD2, Höhen und Achsen aus einem gemeinsamen Ausgleich von acht Fotos.
"""
from doerfchenlib import *
from doerfchenlib import _p
from wache import schraeggesims
from akademielib import schrift
from terrassenlib import schirm, tisch

OX, OZ, OY = 489.435, -431.355, 0.0
INFO = {"file": "doerfchen.glb", "x": OX, "z": OZ, "y": OY, "yaw": 0.0, "teilhoehe": 20.0, "zelle": 24.0, "boden": .5,
        "notes": "Italienisches Dörfchen, Hauptbau: Grundriss LoD2, Höhen und Achsen aus acht gemeinsam ausgeglichenen Fotos."}
EA, EB = np.array([.8217, .5700]), np.array([-.5700, .8217])
M, HT, RB, RT = 17.16, 17.76, 8.64, 18.84                          # halbe Länge, Tiefe; Risalit der Elbseite
FUSS, YS = -1.7, .16                                               # Mauerfuß, Schwelle der Türen
YA, YT, YD = 4.31, 5.05, 5.07                                      # Unterkante Gebälk, Traufe, Altan
U = .95                                                            # Rücksprung des Obergeschosses
G = 4.90                                                           # halbe Breite der Giebelbauten
KF, KO, KE = dict(age=.50, ash=1.0), dict(age=.30, ash=1.0), dict(age=.34, ash=1.0)       # Platzfront, Südostseite, Elbseite
KN = dict(age=.42, ash=1.0)
KS = dict(age=.74, ash=1.0)                                        # Sockel, dunkel verkrustet
KD = dict(age=.40, ash=0)


def ohne(k, plus=0.0):
    return dict(k, ash=0, age=min(1, k['age'] + plus))


def E(a, b):
    p = EA * a + EB * b
    return (float(p[0]), float(p[1]))


def H(a, b, y):
    x, z = E(a, b)
    return (x, y, z)


def _w(a, b, y):
    x, z = E(a, b)
    return (x + OX, y, z + OZ)


ANSICHTEN = {
    'front': (_w(0, 34, 1.2), _w(0, 0, 6.2), 62, (215, 42)), 'suedost': (_w(29, 19, 1.5), _w(8, -3, 5.6), 54, (190, 40)), 'elbe': (_w(38, -48, 5.0), _w(4, -12, 5.0), 50, (120, 40)),
    'vorbau': (_w(6.5, 11.5, 1.3), _w(-.5, 0, 3.0), 66, (215, 42)), 'fenster': (_w(11.5, 5.4, 1.1), _w(12.0, 0, 2.6), 62, (215, 45)), 'kapitell': (_w(14.6, 3.2, 3.3), _w(15.6, 0, 4.1), 46, (200, 45)),
    'giebel': (_w(-2, 16, 8.6), _w(0, 0, 9.8), 52, (215, 45)), 'og': (_w(12, 9, 6.6), _w(10, -1, 7.6), 56, (215, 40)), 'dach': (_w(26, 26, 19), _w(4, -8, 10), 46, (200, 45)),
    'halle_e': (_w(12, -29, 1.8), _w(1, -18.5, 3.4), 66, (60, 35)), 'nw': (_w(-32, 12, 2), _w(-14, -4, 4.4), 52, (250, 35)), 'luft': (_w(-34, -46, 34), _w(0, -9, 4), 42, (60, 45)),
}
VF, SO, NW = Wand([E(-M, 0), E(M, 0)]), Wand([E(M, 0), E(M, -HT)]), Wand([E(-M, -HT), E(-M, 0)])
HL, RI, HR = Wand([E(M, -HT), E(RB, -HT)]), Wand([E(RB, -RT), E(-RB, -RT)]), Wand([E(-RB, -HT), E(-M, -HT)])
RL, RR = Wand([E(RB, -HT), E(RB, -RT)]), Wand([E(-RB, -RT), E(-RB, -HT)])
RING = [E(-M, 0), E(M, 0), E(M, -HT), E(RB, -HT), E(RB, -RT), E(-RB, -RT), E(-RB, -HT), E(-M, -HT)]
O_ = M - U
OF, OS, OH, ON = Wand([E(-O_, -U), E(O_, -U)]), Wand([E(O_, -U), E(O_, -HT + U)]), Wand([E(O_, -HT + U), E(-O_, -HT + U)]), Wand([E(-O_, -HT + U), E(-O_, -U)])
ORING = [E(-O_, -U), E(O_, -U), E(O_, -HT + U), E(-O_, -HT + U)]
YE, NEI = 7.91, (15.13 - 7.91) / (HT / 2 - .82)                    # Hauptdach: Traufe und Neigung
TV, TH = Wand([E(-G, 0), E(G, 0)]), Wand([E(G, -HT), E(-G, -HT)])  # Giebelbauten vorn und hinten
AF = (-14.50, -10.94, -7.32, 7.32, 10.94, 14.50)
SX = (-4.76, -1.59, 1.59, 4.76)
CB = 2.05


# ---------------------------------------------------------------- Erdgeschoss
def erdgeschoss(g):
    # Platzfront: sechs Fenster, drei Türen
    ops, n = [], 0
    for a in AF + (-3.16, 0.0, 3.16):
        t = abs(a) < 5
        o = bogenfenster(g, VF, a + M, 1.95, YS, 2.765, T=.20, tuer=t, k=ohne(KF, -.10))
        archivolte(g, VF, o, .345, .10, ohne(KF, -.08))
        zwickel(g, VF, a + M, 1.50 if not t else 1.56, 4.29, n)
        ops.append(o)
        n += 1
    lochwand(g, VF, 0, VF.L, .08, 4.42, ops, d=0, mat=ST, **KF)
    for a in (-16.83, -16.13, -12.72, -9.13, -5.70, 5.70, 9.13, 12.72, 16.13, 16.83):
        pilaster(g, VF, a + M, .61, .12, .13, YA, ohne(KF, .08))
    # Südostseite: fünf etwas schmalere Fenster, an den Ecken glatte Pilaster
    ops = []
    for i, b in enumerate((2.52, 5.70, 8.88, 12.06, 15.24)):
        o = bogenfenster(g, SO, b, 1.70, YS, 2.86, T=.20, k=ohne(KO, -.05))
        archivolte(g, SO, o, .285, .10, ohne(KO, -.04))
        zwickel(g, SO, b, 1.29, 4.29, i + 1)
        ops.append(o)
    lochwand(g, SO, 0, SO.L, .08, 4.42, ops, d=0, mat=ST, **KO)
    for b, f in ((.34, 0), (1.06, 0), (4.11, 7), (7.29, 7), (10.47, 7), (13.65, 7), (HT - 1.06, 0), (HT - .34, 0)):
        pilaster(g, SO, b, .61, .12, .13, YA, ohne(KO, .06), kann=f)
    # Nordwestseite: Tür vor dem Gang, sonst geschlossen
    o = bogenfenster(g, NW, HT - 2.52, 1.70, YS, 2.80, T=.20, tuer=True, k=ohne(KN, -.05))
    archivolte(g, NW, o, .285, .10, ohne(KN))
    zwickel(g, NW, HT - 2.52, 1.29, 4.29, 2)
    lochwand(g, NW, 0, NW.L, .08, 4.42, [o], d=0, mat=ST, **KN)
    for b in (.34, 1.06, HT - 4.11, HT - 1.06, HT - .34):
        pilaster(g, NW, b, .61, .12, .13, YA, ohne(KN, .06), kann=0)
    # Elbseite: zwei Fenster je Flügel, fünf Türen im Risalit
    for w, X, P in ((HL, (M - 14.49, M - 10.89), (.34, 1.06, M - 12.69, M - 9.10)), (HR, (10.89 - RB, 14.49 - RB), (9.10 - RB, 12.69 - RB, w_l(HR) - 1.06, w_l(HR) - .34))):
        ops = []
        for i, s in enumerate(X):
            o = bogenfenster(g, w, s, 1.95, YS, 2.765, T=.20, k=ohne(KE, -.08))
            archivolte(g, w, o, .345, .10, ohne(KE, -.05))
            zwickel(g, w, s, 1.46, 4.29, i)
            ops.append(o)
        lochwand(g, w, 0, w.L, .08, 4.42, ops, d=0, mat=ST, **KE)
        for s in P:
            pilaster(g, w, s, .61, .12, .13, YA, ohne(KE, .05), kann=0)
    ops = []
    for i, a in enumerate((6.22, 3.12, 0, -3.12, -6.22)):
        o = bogenfenster(g, RI, RB - a, 1.95, YS, 2.765, T=.20, tuer=True, k=ohne(KE, -.08))
        archivolte(g, RI, o, .345, .10, ohne(KE, -.05))
        zwickel(g, RI, RB - a, 1.54, 4.29, i + 1)
        ops.append(o)
    lochwand(g, RI, 0, RI.L, .08, 4.42, ops, d=0, mat=ST, **KE)
    for s in (.36, RI.L - .36):
        pilaster(g, RI, s, .61, .12, .13, YA, ohne(KE, .05))
    for w in (RL, RR):
        g.rect(w, 0, w.L, .08, 4.42, 0, ST, **KE)
    # Gebälk rundum
    k = dict(age=.50, ash=0)
    gebaelk(g, RING, YA, .54, k)
    for w, L in ((VF, ((0, M - 5.5), (M + 5.5, 2 * M))), (SO, ((-.42, HT + .42),)), (NW, ((-.42, HT + .42),)), (HL, ((-.42, HL.L - .45),)), (HR, ((.45, HR.L + .42),))):
        for a, b in L:
            mutuli(g, w, a if a else -.42, b if b < w.L - .1 or b > w.L else w.L + .42, YA, .54, k)


def w_l(w):
    return float(w.L)


def sockel(g):
    """vorgezogener Sockel mit Sitzbankplatte und vergitterten Kellerfenstern"""
    d = .30
    for w, a, b, X in ((VF, -d, M - 5.28, (M - 14.5, M - 10.94, M - 7.32)), (VF, M + 5.28, 2 * M + d, (M + 7.32, M + 10.94, M + 14.5)), (NW, -d, NW.L + d, ())):
        ops = [Op(s, 1.02, -.52, -.17) for s in X]
        for o in ops:
            g.raum = 2
            g.fenster(w, o, .22, d=d, frame=[(.05, 0), (.05, .02), (0, .02)], mat=ST, cols=2, rows=1, bar=.03, rahmen=.03, glas='GlasHaus', holz='Eisen', **ohne(KS))
            g.raum = 0
            gitter_(g, w, o, d - .06, .095)
        g.panel(w, a, b, FUSS, .0, ops, d=d, mat=ST, **KS)
    pl = [(d - .02, -.055), (d + .035, -.05), (d + .06, -.035), (d + .06, .105), (d + .045, .13), (-.05, .135)]
    g.sweep(ST, [E(M, -HT), E(-M, -HT)][::1] and [E(-M, -HT), E(-M, 0), E(-5.28, 0)], pl, caps=True, **ohne(KS, .06))
    g.sweep(ST, [E(5.28, 0), E(M, 0), E(M, -HT)], pl, caps=True, **ohne(KS, .04))
    g.sweep(ST, [E(M, 0), E(M, -HT), E(-M, -HT)], [(d, FUSS), (d, 0)], **ohne(KS))
    g.sweep(ST, [E(M, -HT), E(RB, -HT), E(RB, -RT), E(-RB, -RT), E(-RB, -HT), E(-M, -HT)], pl, **ohne(KS, -.1))


# ---------------------------------------------------------------- Säulen
def saeule(g, a, b, y0, y1, k, seite=1, hinten=True, ru=.385, ro=.325):
    """glatte ionische Säule mit leichter Schwellung; Schnecken zur Platz- und zur Hausseite"""
    c = E(a, b)
    w = Wand([E(a - 1, b), E(a + 1, b)][::seite])                      # s = 1 ist die Achse, d = 0 die Säulenmitte
    e = ru * 1.32
    g.box(w, 1 - e, 1 + e, y0, y0 + .10, -e, e, ST, faces='flrt', **mix(k, .25))
    g.rect(Wand([w.xz(1 + e, -e), w.xz(1 - e, -e)]), 0, 2 * e, y0, y0 + .10, 0, ST, **mix(k, .25))
    B = [(ru * 1.28, y0 + .10), (ru * 1.33, y0 + .14), (ru * 1.33, y0 + .17), (ru * 1.27, y0 + .205), (ru * 1.13, y0 + .215), (ru * 1.09, y0 + .24), (ru * 1.13, y0 + .265), (ru * 1.20, y0 + .275), (ru * 1.22, y0 + .305), (ru * 1.17, y0 + .335), (ru * 1.05, y0 + .345), (ru, y0 + .40)]
    hc = .30
    yh = y1 - hc
    for u in np.linspace(0, 1, 7)[1:]:
        B.append((ru - (ru - ro) * u ** 1.8, y0 + .40 + (yh - y0 - .40) * u))
    g.lathe(ST, c, B, 28, **k)
    g.lathe(ST, c, [(ro, yh - .01), (ro + .025, yh), (ro + .030, yh + .018), (ro + .012, yh + .035), (ro + .02, yh + .05), (ro + .085, yh + .13)], 28, **k)
    r, t = .125, ro + .055
    yv, xv = y1 - .062 - r, ro + .045
    for q in (-1, 1):
        prof = [(r * (.72 + .28 * abs(u) ** 2.2), t * u) for u in np.linspace(-1, 1, 7)]
        polster(g, w, 1 + q * xv, yv, prof, k)
        for v in (-1, 1):
            if v < 0 and not hinten:
                continue
            u = w if v > 0 else Wand([w.xz(2), w.xz(0)])
            schnecke(g, u, 1 + q * xv * v, yv, r, t, -q * v, k)
    for v in (-1, 1):
        if v < 0 and not hinten:
            continue
        u = w if v > 0 else Wand([w.xz(2), w.xz(0)])
        X = np.linspace(-xv, xv, 9)
        g.sweep(ST, [(1 + float(x), y1 - .058 - .026 * math.cos(x / xv * math.pi / 2)) for x in X], [(0, t - .08), (0, t + .008), (-.016, t + .016), (-.028, t), (-.085, t), (-.10, t + .014), (-.115, t + .006), (-.115, t - .08)], w=u, plane='v', **k)
        vor, g.grp = g.grp, 'nah'
        for i in range(-2, 3):
            g.scheibe(u, 1 + i * .105, yh + .085, [(.044, ro - .02), (.038, ro + .075), (0, ro + .09)], 7, ST, sq=(1, 1.35), **k)
        g.grp = vor
    f = ro + .12
    g.sweep(ST, [w.xz(1 - f, f - .04), w.xz(1 + f, f - .04), w.xz(1 + f, -f + .04), w.xz(1 - f, -f + .04)], [(-.05, y1 - .062), (0, y1 - .052), (.03, y1 - .018), (.03, y1), (-.3, y1)], closed=True, **mix(k, .06))


def vorbau(g):
    """Säulenvorbau am Theaterplatz mit Freitreppe und Altan"""
    k = dict(age=.52, ash=0)
    for a in SX:
        saeule(g, a, CB, YS, 4.36, mix(k, .06 * math.sin(a * 3)))
    for q in (-1, 1):
        saeule(g, q * 4.76, .10, YS, 4.36, k, hinten=False)
    # Gebälk über den Säulen, Unterseite und Decke
    Q = [E(-4.97, 0), E(-4.97, 2.19), E(4.97, 2.19), E(4.97, 0)]
    gebaelk(g, Q, 4.36, .51, dict(age=.56, ash=0), closed=False, hoehe=.52)
    wl, wv, wr = Wand([Q[0], Q[1]]), Wand([Q[1], Q[2]]), Wand([Q[2], Q[3]])
    for w, a, b in ((wl, .2, wl.L + .35), (wv, -.35, wv.L + .35), (wr, -.35, wr.L - .2)):
        mutuli(g, w, a, b, 4.36, .51, dict(age=.56, ash=0), hoehe=.52)
    deckenbalken(g, 5.10, 0, 2.32, 4.48, 1.72, 4.36, 4.62, k)
    # Postamente, Treppenlauf dazwischen
    ks = dict(age=.62, ash=1.0)
    lo = (YS - FUSS_V) / 6
    for i, a in enumerate(SX):
        h = .52
        a0, a1 = a - h, a + h
        if i == 0:
            a0 = -5.28
        if i == 3:
            a1 = 5.28
        b0 = -.1 if i in (0, 3) else 1.33
        P = [E(a0, b0), E(a0, 2.58), E(a1, 2.58), E(a1, b0)]
        g.sweep(ST, P, [(0, FUSS), (0, -.055)], **ks)
        g.sweep(ST, P, [(0, -.056), (.035, -.05), (.05, -.035), (.05, .115), (.035, YS), (-.3, YS)], **ohne(ks, .12))
        g.poly(ST, [H(a0, b0, YS), H(a0, 2.56, YS), H(a1, 2.56, YS), H(a1, b0, YS)], n=(0, 1, 0), **ohne(ks))
        g.kol([E(a0, b0), E(a0, 2.6), E(a1, 2.6), E(a1, b0)], FUSS, YS)
    g.poly('Platten', [H(-5.2, -.02, YS - .002), H(5.2, -.02, YS - .002), H(5.2, 1.36, YS - .002), H(-5.2, 1.36, YS - .002)], n=(0, 1, 0), age=.5, ash=1.0)
    g.boden([E(-5.2, -.02), E(5.2, -.02), E(5.2, 1.36), E(-5.2, 1.36)], YS)
    kt = dict(age=.70, ash=0)
    for l, r in ((SX[0] + .52, SX[1] - .52), (SX[1] + .52, SX[2] - .52), (SX[2] + .52, SX[3] - .52)):
        for i in range(5):
            y, b = YS - lo * i, 1.36 + .30 * i
            g.sweep(ST, [E(l, b), E(r, b)], [(0, y - lo - .02), (0, y - .035), (.022, y - .030), (.022, y - .006), (.012, y), (-.32, y)], **kt)
        g.kol([E(l, 1.36), E(l, 2.56), E(r, 2.56), E(r, 1.36)], FUSS, YS - .4)
    y, b = YS - lo * 5, 1.36 + 1.5
    g.sweep(ST, [E(-4.6, 2.5), E(-4.6, b), E(4.6, b), E(4.6, 2.5)], [(0, FUSS), (0, y - .035), (.022, y - .030), (.022, y - .006), (.012, y), (-.6, y)], **kt)
    # Handläufe an den mittleren Postamenten
    for a in (SX[1] - .60, SX[2] + .60):
        P = [H(a, 1.30, YS + .92), H(a, 2.86, y + .92)]
        g.tube('Eisen', [H(a, 1.05, YS + .92)] + P + [H(a, 3.02, y + .86)], .021, 6, **N0)
        g.tube('Eisen', [H(a, 1.30, YS), P[0]], .017, 5, **N0)
        g.tube('Eisen', [H(a, 2.86, y), P[1]], .017, 5, **N0)
    altan(g, 5.10, 0, 2.38, 5.48, 2.70, 1)


FUSS_V = -.66                                                      # Gehweg vor der Freitreppe


def deckenbalken(g, a1, b0, b1, a2, b2, y0, y1, k):
    """Unterseite des Architravs und Decke dahinter; b läuft von der Wand nach außen (Vorzeichen frei)"""
    u = dict(k, ash=0)
    for P in ([(-a1, b0), (-a1, b1), (-a2, b2), (-a2, b0)], [(-a1, b1), (a1, b1), (a2, b2), (-a2, b2)], [(a1, b1), (a1, b0), (a2, b0), (a2, b2)]):
        g.poly(ST, [H(a, b, y0) for a, b in P], n=(0, -1, 0), **u)
    s = 1 if b1 > b0 else -1
    for A, B in (((-a2, b0), (-a2, b2)), ((-a2, b2), (a2, b2)), ((a2, b2), (a2, b0))):
        w = Wand([E(*A), E(*B)][::-s])
        g.rect(w, 0, w.L, y0, y1 + .01, 0, ST, **u)
    g.poly('Putz', [H(-a2, b0, y1), H(a2, b0, y1), H(a2, b2, y1), H(-a2, b2, y1)], n=(0, -1, 0), age=.25, ash=0)


def altan(g, a, bw, b, ae, be, s):
    """begehbares Dach des Vorbaus: Blechkante, Platten, Geländer; s = 1 vorn, -1 zur Elbe, bw Wandflucht"""
    P = [E(-a + .05, bw), E(-a + .05, b - s * .05), E(a - .05, b - s * .05), E(a - .05, bw)][::s]
    e = abs(be - b) + .05
    g.sweep(DA, P, [(e, 4.875), (e, 4.895), (.02, YD - .01), (-.05, YD)], **KD)
    g.poly('Platten', [H(-a, bw - s * .6, YD), H(a, bw - s * .6, YD), H(a, b, YD), H(-a, b, YD)], n=(0, 1, 0), age=.45, ash=1.0)
    Q = [E(-a, bw), E(-a, b), E(a, b), E(a, bw)]
    eisengelaender(g, Q, YD, ho=.90)


# ---------------------------------------------------------------- Obergeschoss
def obergeschoss(g):
    fe = dict(br=.90, y0=6.17, y1=7.11)
    for w, X, k in ((OF, [a + O_ for a in (-14.23, -11.79, -9.34, -6.88, 6.88, 9.34, 11.79, 14.23)], KF), (OS, [-b - U for b in (-2.89, -5.29, -7.72, -10.11, -12.54, -14.90)], KO),
                    (OH, [O_ - a for a in (14.23, 11.79, 9.34, 6.88, -6.88, -9.34, -11.79, -14.23)], KE), (ON, [HT - U + b for b in (-2.89, -5.29, -7.72, -10.11, -12.54, -14.90)], KN)):
        ops = [klappfenster(g, w, s, d=0, k=ohne(k, -.05), **fe) for s in X]
        lochwand(g, w, 0, w.L, 5.80, 7.60, ops, d=0, mat=ST, **k)
    g.sweep(ST, ORING, [(0, 7.46), (.025, 7.47), (.025, 7.55), (.045, 7.565), (.045, 7.60), (.012, 7.615), (.012, 7.70), (.05, 7.735), (.06, 7.76), (.075, 7.77), (.085, 7.82), (.115, 7.855), (.115, 7.90)], closed=True, age=.52, ash=0)
    traufe(g, ORING, YE, .13)
    # Pultdach über dem Erdgeschoss, vor den Giebelbauten ausgespart
    traufe(g, [E(-5.05, 0), E(-M, 0), E(-M, -HT), E(-8.2, -HT)][::-1], YT + .02, .54, closed=False)
    traufe(g, [E(5.05, 0), E(M, 0), E(M, -HT), E(8.2, -HT)], YT + .02, .54, closed=False)
    n = (5.88 - YT) / (U + .54)
    A, T_ = M + .56, .56
    y0, y1 = YT + .045, 5.90
    for q in (-1, 1):
        g.dach(DA, [H(q * G, T_, y0), H(q * A, T_, y0), H(q * O_, -U, y1), H(q * G, -U, y1)], **KD)
        g.dach(DA, [H(q * A, T_, y0), H(q * A, -HT - T_, y0), H(q * O_, -HT + U, y1), H(q * O_, -U, y1)], **KD)
        g.dach(DA, [H(q * 8.14, -HT - T_, y0), H(q * A, -HT - T_, y0), H(q * O_, -HT + U, y1), H(q * 8.14, -HT + U, y1)], **KD)
        g.poly(DA, [H(q * 8.05, -HT + .1, YD - .012), H(q * 9.2, -HT + .1, YD - .012), H(q * 9.2, -RT - .56, YD - .012), H(q * 8.05, -RT - .56, YD - .012)], n=(0, 1, 0), **KD)
        balken(g, H(q * A, T_, y0 + .01), H(q * O_, -U, y1 + .01), .05, .04, 'BlechDunkel')
        balken(g, H(q * A, -HT - T_, y0 + .01), H(q * O_, -HT + U, y1 + .01), .05, .04, 'BlechDunkel')
        g.poly(ST, [H(q * 8.14, -HT - T_, YD), H(q * 8.14, -HT - T_, y0), H(q * 8.14, -HT + U, y1), H(q * 8.14, -HT + U, YD)], n=(-q * EA[0], 0, -q * EA[1]), age=.5, ash=0)
    vor, g.grp = g.grp, 'nah'
    m = (y1 - y0) / (U + T_)
    for v in np.arange(G + .3, A, .60):
        t = min(1, (A - v) / (T_ + U))
        for q in (-1, 1):
            balken(g, H(q * v, T_, y0 + .012), H(q * v, T_ - (T_ + U) * t, y0 + .012 + (y1 - y0) * t), .022, .032, 'BlechDunkel')
            if v > 8.3:
                balken(g, H(q * v, -HT - T_, y0 + .012), H(q * v, -HT - T_ + (T_ + U) * t, y0 + .012 + (y1 - y0) * t), .022, .032, 'BlechDunkel')
    for b in np.arange(-HT - T_ + .5, T_, .60):
        t = min(1, (T_ - b) / (T_ + U), (b + HT + T_) / (T_ + U))
        for q in (-1, 1):
            balken(g, H(q * A, b, y0 + .012), H(q * (A - (T_ + U) * t), b, y0 + .012 + (y1 - y0) * t), .022, .032, 'BlechDunkel')
    g.grp = vor


def giebelbau(g, w, s, k, text):
    """Mittelbau mit Tempelgiebel, w = Wand, s = 1 vorn / -1 zur Elbe"""
    kp = ohne(k, .06)
    ops, blind = [], []
    for i, c in enumerate((G - 2.90, G, G + 2.90)):
        o = klappfenster(g, w, c, .98, YD + .03, 7.06, 0, ohne(k, -.05), spal=4, reihen=6, T=.20, lb=.56, bank=False)
        ops.append(o)
        # Rahmen und Sturz, darüber Blendlünette mit Medaillon
        g.sweep(ST, [(o.a, YD), (o.a, o.y1), (o.b, o.y1), (o.b, YD)], [(.10, 0), (.10, .03), (.0, .03), (0, -.02)], w=w, plane='v', **ohne(k, -.08))
        b = luenette(g, w, c, 7.215, ohne(k))
        blind.append(b)
    lochwand(g, w, 0, w.L, YD - .3, 8.50, ops + blind, d=0, mat=ST, **k)
    for c in (.255, G - 1.60, G + 1.60, 2 * G - .255):
        for i in range(7):                                            # Pilaster aus Quaderlagen mit offenen Fugen
            y0 = YD + (8.04 - YD) * i / 7
            g.box(w, c - .25, c + .25, y0 + .008, YD + (8.04 - YD) * (i + 1) / 7 - .008, 0, .075, ST, faces='flrtb', **mix(kp, .05 * math.sin(i * 7 + c)))
        kapitell(g, w, c, .47, .09, 8.12, 8.46, kp)
        vor, g.grp = g.grp, 'nah'
        for i in range(-2, 3):                                        # Blattkranz unter den Schnecken
            g.scheibe(w, c + i * .105, 8.115, [(.055, .07), (.046, .115), (0, .125)], 7, ST, sq=(.9, 1.7), **kp)
        g.grp = vor
    if text:
        schrift(g, w, G, 8.185, .15, 'ITALIENISCHES DÖRFCHEN', .012, 'Gold')
        schrift(g, w, G, 7.965, .15, 'WEINGUT JAKOB GERHARDT', .012, 'Gold')
    # Gebälk und Giebel
    b0 = 0 if s > 0 else -HT
    P = [E(-G, b0 - 2.7 * s), E(-G, b0), E(G, b0), E(G, b0 - 2.7 * s)][::s]
    kg = dict(age=k['age'] + .10, ash=0)
    g.sweep(ST, P, [(-.02, 8.46), (.09, 8.46), (.09, 8.56), (.105, 8.565), (.105, 8.67), (.135, 8.70), (.135, 8.72), (.09, 8.73), (.09, 8.83), (.12, 8.86), (.15, 8.885), (.15, 8.90), (.29, 8.915), (.29, 9.00), (.31, 9.015), (.34, 9.055), (.35, 9.08), (0, 9.10)], **kg)
    for q in (0, 2):
        u = Wand([P[q], P[q + 1]])
        g.rect(u, 0, u.L, YD, 8.47, 0, ST, **k)
        g.rect(u, 0, u.L, 9.07, 9.47, 0, ST, **k)                                       # bis unter die Dachschräge
    hb, yg, ne = G + .35, 9.08, .588
    pr = [(.12, .10), (.12, .40), (.10, .405), (.075, .385), (.03, .35), (.005, .335), (0, .33), (0, .31), (-.10, .31), (-.10, .29)]
    pi = [(-.10, .30), (-.10, .17), (-.13, .155), (-.17, .10), (-.19, .095), (-.19, .04), (-.27, .035), (-.29, .02), (-.29, -.02)]
    schraeggesims(g, w, G, hb, yg, ne, pr, pi, .75, dict(kg, age=kg['age'] + .08))
    f = yg + ne * hb
    # Giebelfläche bis unter die Dachhaut, sonst bleibt hinter dem Schräggesims ein Schlitz offen
    g.poly(ST, [_p(w, 0, yg), _p(w, 2 * G, yg), _p(w, 2 * G, yg + .33), _p(w, G, f + .11), _p(w, 0, yg + .33)], n=(s * EB[0], 0, s * EB[1]), **k)
    for nm, u in (('do_ross_l', -2.52), ('do_traeger', 0), ('do_ross_r', 2.52)):
        x, z = w.xz(G + u, .012)
        g.fig(nm, x, yg + .015, z, w.yaw(G), 1.0)
    # Satteldach des Giebelbaus läuft in das Hauptdach
    dt = .12 * math.sqrt(1 + ne * ne)
    v = b0 + s * .37
    bd = lambda y: (-.82 - (y - YE) / NEI) if s > 0 else (-HT + .82 + (y - YE) / NEI)
    yt = yg + dt + .012
    for q in (-1, 1):
        X = [H(q * hb, v, yt), H(0, v, f + dt + .012), H(0, bd(f + dt), f + dt + .012), H(q * hb, bd(yt), yt)]
        g.dach(DA, X, **KD)
        # Unterseite des Dachüberstands neben dem Hauptdach
        g.poly('BlechDunkel', [H(q * hb, v, yt - .02), H(q * (G - .05), v, yt - .02 + ne * .4), H(q * (G - .05), bd(yt), yt - .02 + ne * .4), H(q * hb, bd(yt), yt - .02)], n=(0, -1, 0), **N0)
        balken(g, H(q * (hb + .03), v, yt - .02), H(q * (hb + .03), bd(yt), yt - .02), .10, .09, 'BlechDunkel')
        vor, g.grp = g.grp, 'nah'
        for b in np.arange(.4, abs(bd(yt) - v) + 3.4, .60):
            bb = v - s * b
            y0 = yt
            # Falz endet an der Kehle zum Hauptdach
            yk = YE + NEI * ((-.82 - bb) if s > 0 else (bb + HT - .82))
            t0 = np.clip((yk - yt) / (f + dt - yt), 0, 1)
            if t0 < .98:
                balken(g, H(q * hb * (1 - t0), bb, yt + (f + dt - yt) * t0 + .02), H(0, bb, f + dt + .025), .022, .032, 'BlechDunkel')
        g.grp = vor
        balken(g, X[3], X[2], .10, .03, 'BlechDunkel')
    balken(g, H(0, v, f + dt + .03), H(0, bd(f + dt), f + dt + .03), .10, .05, 'BlechDunkel')


# ---------------------------------------------------------------- Hauptdach
def hauptdach(g):
    e, yf = O_ + .13, YE + NEI * (HT / 2 - .82)
    b0, b1, bm = -U + .13, -HT + U - .13, -HT / 2
    af = e - (yf - YE) / NEI
    F0, F1 = H(-af, bm, yf), H(af, bm, yf)
    C = [H(-e, b0, YE), H(e, b0, YE), H(e, b1, YE), H(-e, b1, YE)]
    for P in ([C[0], C[1], F1, F0], [C[1], C[2], F1], [C[2], C[3], F0, F1], [C[3], C[0], F0]):
        g.dach(DA, P, **KD)
    for A, B in ((C[0], F0), (C[1], F1), (C[2], F1), (C[3], F0), (F0, F1)):
        balken(g, (A[0], A[1] + .015, A[2]), (B[0], B[1] + .015, B[2]), .12, .05, 'BlechDunkel')
    # Stehfalze
    vor, g.grp = g.grp, 'nah'
    for a in np.arange(-e + .35, e, .60):
        t = min(1, (e - abs(a)) / (e - af))
        for b, s in ((b0, -1), (b1, 1)):
            balken(g, H(a, b, YE + .012), H(a, b + s * abs(bm - b) * t, YE + (yf - YE) * t + .012), .022, .032, 'BlechDunkel')
    for b in np.arange(b1 + .35, b0, .60):
        t = 1 - abs(b - bm) / (b0 - bm)
        for q in (-1, 1):
            balken(g, H(q * e, b, YE + .012), H(q * (e - (e - af) * t), b, YE + (yf - YE) * t + .012), .022, .032, 'BlechDunkel')
    g.grp = vor
    DF, DS, DH, DN = (Dach(w, .13, YE, NEI) for w in (OF, OS, OH, ON))
    for a in (-10.72, -7.34, 7.34, 10.72):
        gaube(g, DF, a + O_, 1.09, 9.42, .52, .62)
        gaube(g, DH, O_ - a, 1.09, 9.42, .52, .62)
    for b in (-6.33, -8.95, -11.55):
        gaube(g, DS, -b - U, 1.09, 9.42, .52, .62)
        gaube(g, DN, HT - U + b, 1.09, 9.42, .52, .62)
    for a in (-7.35, -4.40, -1.47, 1.47, 4.40, 7.35):
        gaube(g, DF, a + O_, .54, 13.70, .26, .32, ueb=.13, wand=.04, fenster=False)
        gaube(g, DH, O_ - a, .54, 13.70, .26, .32, ueb=.13, wand=.04, fenster=False)
    gaube(g, DS, HT / 2 - U, .54, 13.80, .26, .32, ueb=.13, wand=.04, fenster=False)
    gaube(g, DN, HT / 2 - U, .54, 13.80, .26, .32, ueb=.13, wand=.04, fenster=False)
    # Entlüftungsrohre
    for a in (-8.8, -5.05, 5.05, 8.8):
        g.lathe('BlechDunkel', E(a, -4.73), [(.05, 11.3), (.05, 11.78), (.075, 11.79), (.075, 11.88), (0, 11.90)], 8, **N0)
    for w, D in ((OF, DF), (OH, DH)):
        for a, b in ((.25, O_ - 5.6), (O_ + 5.6, w.L - .25)):
            fanggitter(g, D, a, b)
    for w, D in ((OS, DS), (ON, DN)):
        fanggitter(g, D, .25, w.L - .25)
    for a in (-3.0, 3.0):
        schornstein(g, a)


def schornstein(g, a):
    b0, b1, h = -8.22, -9.54, .44
    P = [E(a - h, b0), E(a + h, b0), E(a + h, b1), E(a - h, b1)]
    g.sweep('PutzWeiss', P, [(0, 14.2), (0, 15.50)], closed=True, age=.30, ash=0)
    g.sweep('BlechDunkel', P, [(0, 15.36), (.15, 15.42), (.20, 15.55), (.20, 15.60), (.17, 15.61), (.06, 15.72), (.02, 15.88), (-.02, 15.93), (-.40, 15.95)], closed=True, **N0)
    g.poly('BlechDunkel', [(x, 15.95, z) for x, z in gehrung(P, -.38)], n=(0, 1, 0), **N0)
    for u in (-.34, .34):
        for b in (b0 - .10, b1 + .10):
            g.lathe('BlechDunkel', E(a + u, b), [(.030, 15.92), (.045, 15.98), (.020, 16.02), (0, 16.10)], 6, **N0)


# ---------------------------------------------------------------- Elbseite
def elbhalle(g):
    """sechssäulige Vorhalle zur Elbe, an den Enden verdoppelt"""
    k = dict(age=.32, ash=0)
    for a in (-7.72, -4.62, -1.56, 1.56, 4.62, 7.72):
        saeule(g, a, -20.59, YS, 4.36, mix(k, .10 * math.sin(a * 5)), seite=-1)
    for q in (-1, 1):
        saeule(g, q * 7.72, -19.85, YS, 4.36, k, seite=-1)
    Q = [E(7.93, -RT), E(7.93, -20.73), E(-7.93, -20.73), E(-7.93, -RT)]
    kg = dict(age=.40, ash=0)
    gebaelk(g, Q, 4.36, .51, kg, closed=False, hoehe=.52)
    wl, wv, wr = Wand([Q[0], Q[1]]), Wand([Q[1], Q[2]]), Wand([Q[2], Q[3]])
    for w, a, b in ((wl, .5, wl.L + .35), (wv, -.35, wv.L + .35), (wr, -.35, wr.L - .5)):
        mutuli(g, w, a, b, 4.36, .51, kg, hoehe=.52)
    deckenbalken(g, 8.06, -RT, -20.86, 7.42, -20.24, 4.36, 4.62, k)
    altan(g, 8.10, -HT + U, -20.92, 8.44, -21.24, -1)


def moebel(g):
    """Schirme und Tische auf dem Altan am Theaterplatz"""
    rng = np.random.default_rng(23)
    vor, g.grp = g.grp, 'nah'
    for a in (-3.0, 3.0):
        x, z = E(a, 1.45)
        schirm(g, x, z, YD, 1.30, mat='SchirmHell')
    for a in (-4.2, -1.7, 1.7, 4.2):
        x, z = E(a, 1.25)
        tisch(g, x, z, YD, rng)
    for a in (-6.2, -3.1, 0.2, 3.3, 6.1):
        x, z = E(a, -19.6)
        tisch(g, x, z, YD, rng)
    for a in (-4.8, 0, 4.8):
        x, z = E(a, -19.4)
        schirm(g, x, z, YD, 1.9, mat='SchirmHell')
    g.grp = vor


def kollision(g):
    g.kol([E(-M, -HT), E(-M, 0), E(M, 0), E(M, -HT)], -3, 5.05)
    g.kol([E(-RB, -RT), E(-RB, -HT), E(RB, -HT), E(RB, -RT)], -3, 5.05)
    g.kol([E(-O_, -HT + U), E(-O_, -U), E(O_, -U), E(O_, -HT + U)], 5, 10)
    for a in SX:
        g.kol([E(a - .36, CB - .36), E(a - .36, CB + .36), E(a + .36, CB + .36), E(a + .36, CB - .36)], 0, 4.4)
    for a in (-7.72, -4.62, -1.56, 1.56, 4.62, 7.72):
        g.kol([E(a - .36, -20.95), E(a - .36, -20.23), E(a + .36, -20.23), E(a + .36, -20.95)], -1, 4.4)


TEILE = [erdgeschoss, sockel, vorbau, obergeschoss, lambda g: giebelbau(g, TV, 1, KF, True), lambda g: giebelbau(g, TH, -1, KE, False), hauptdach, elbhalle, moebel, kollision]


# Berichtigung der Höhen nach der amtlichen Befliegung: (Höhe im Bauplan, Verschiebung)
HOEHEN = [(.5, 0), (4.0, -.35), (15.0, -.33)]


@gehoben(HOEHEN)
def bau():
    g = Geo()
    for f in TEILE:
        f(g)
    return g


def strahler():
    """Nachts ist die Vorhalle zur Elbe warm ausgeleuchtet, der Vorbau am Theaterplatz nur schwach"""
    out = [(H(a, -19.5, 4.2), 120) for a in (-6.2, -3.1, 0, 3.1, 6.2)]
    return out + [(H(a, 1.0, 4.2), 40) for a in (-3.16, 0, 3.16)]
