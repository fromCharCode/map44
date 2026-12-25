"""Italienisches Dörfchen, Nordwestteil: kleiner Pavillon mit Walmdach und Brunnennische sowie der niedrige Verbindungsgang zum Hauptbau.

Netz: u läuft entlang der Front zum Theaterplatz von West nach Ost, v zeigt nach vorn (Süden), Nullpunkt an der Westecke der Front.
"""
from doerfchenlib import *
from doerfchenlib import _p
from akademielib import schrift
from doerfchen import EA, EB, mix, ohne
from doerfchen import OX as HX, OZ as HZ

OX, OZ, OY = 445.34, -464.22, 0.0
INFO = {"file": "doerfchen_klein.glb", "x": OX, "z": OZ, "y": OY, "yaw": 0.0, "teilhoehe": 20.0, "zelle": 20.0, "boden": .5,
        "notes": "Italienisches Dörfchen, Pavillon und Verbindungsgang: Grundriss LoD2, Höhen und Achsen aus vier Fotos."}
E2 = np.array([13.33, 6.70]) / 14.92
N2 = np.array([-E2[1], E2[0]])
L, T = 14.92, 10.51
FUSS, YS, YK, YB, YT = -1.8, -.04, 2.43, 3.55, 4.34                # Mauerfuß, Schwelle, Kämpfer, Unterkante Gebälk, Dachkante
UE, NEI = .45, (9.09 - 4.34) / (T / 2 + .45)
KS, KW, KN = dict(age=.40, ash=1.0), dict(age=.66, ash=1.0), dict(age=.42, ash=1.0)     # Front, Westseite (dunkel verkrustet), Elbseite
KD = dict(age=.40, ash=0)
KG_ = dict(age=.46, ash=1.0)


def E(u, v):
    p = E2 * u + N2 * v
    return (float(p[0]), float(p[1]))


def H(u, v, y):
    x, z = E(u, v)
    return (x, y, z)


def A(a, b):
    """Punkt aus dem Netz des Hauptbaus"""
    p = EA * a + EB * b + (HX - OX, HZ - OZ)
    return (float(p[0]), float(p[1]))


def _w(u, v, y):
    x, z = E(u, v)
    return (x + OX, y, z + OZ)


ANSICHTEN = {
    'foto61': (_w(-8.5, 16.5, .9), _w(9.5, -3, 2.4), 62, (215, 40)), 'foto48': (_w(-11, 2.0, .9), _w(0, -5.0, 2.9), 62, (250, 40)), 'front': (_w(8, 13, 1.0), _w(8, 0, 3.2), 66, (205, 45)),
    'bogen': (_w(5.0, 5.6, .9), _w(5.0, 0, 2.0), 60, (190, 45)), 'nische': (_w(-4.6, -4.4, 1.0), _w(0, -5.25, 1.7), 60, (260, 35)), 'gang': (_w(25, 14, 1.0), _w(27, 0, 2.4), 62, (200, 45)),
    'elbe': (_w(16, -34, 1.5), _w(16, -8, 2.8), 60, (60, 40)), 'dach': (_w(-6, 14, 15), _w(10, -5, 4), 46, (215, 45)),
}
SU, WE_, NO, OS = Wand([E(0, 0), E(L, 0)]), Wand([E(0, -T), E(0, 0)]), Wand([E(L, -T), E(0, -T)]), Wand([E(L, 0), E(L, -T)])
RING = [E(0, 0), E(L, 0), E(L, -T), E(0, -T)]
AX = [L / 2 + 2.65 * i for i in range(-2, 3)]
ZW = [L / 2 + 2.65 * (i + .5) for i in range(-2, 2)]
G0, G1, H0, H1 = A(-40.30, -4.74), A(-17.17, -5.62), A(-41.64, -14.20), A(-17.19, -14.27)
GV, GH = Wand([G0, G1]), Wand([H1, H0])                            # Gang vorn und hinten
GT, GF, GU = 3.58, 6.55, .40                                       # Gang: Dachkante, First, Überstand


def bogen(g, w, s, k, i, tuer=False, halb=1.045):
    o = bogenfenster(g, w, s, 1.42, YS, YK, T=.22, tuer=tuer, schmal=True, k=ohne(k, -.06))
    archivolte(g, w, o, .26, -.08, ohne(k, -.05))
    zwickel(g, w, s, halb, YB - .015, i, m=.74)
    return o


def pavillon(g):
    for w, k, kann in ((SU, KS, 7), (NO, KN, 0)):
        lochwand(g, w, 0, L, -.10, 3.66, [bogen(g, w, s, k, i) for i, s in enumerate(AX)], d=0, mat=ST, **k)
        for s in [.30, .94] + ZW + [L - .94, L - .30]:
            pilaster(g, w, s, .54, .115, -.06, YB, ohne(k, .07), kann=kann, hc=.27)
    # Westseite: zwei Fenster, dazwischen die Brunnennische
    ops = [bogen(g, WE_, s, KW, i) for i, s in enumerate((2.15, T - 2.15))]
    n = Op(T / 2, 1.55, .50, 2.375, 'arch')
    lochwand(g, WE_, 0, T, -.10, 3.66, ops + [n], d=0, mat=ST, **KW)
    for s in (.30, .94, 3.50, 4.14, T - 4.14, T - 3.50, T - .94, T - .30):
        pilaster(g, WE_, s, .54, .115, -.06, YB, ohne(KW, .06), kann=7, hc=.27)
    brunnen(g, n)
    g.rect(OS, 0, OS.L, -.10, 3.66, 0, ST, **KS)
    kg = dict(age=.52, ash=0)
    gebaelk(g, RING, YB, UE, kg)
    for w in (SU, WE_, NO, OS):
        mutuli(g, w, -.33, w.L + .33, YB, UE, kg)
    # Sockel mit Kellergittern
    d = .17
    ks = dict(age=.78, ash=1.0)
    for w, X in ((SU, AX), (WE_, ()), (NO, AX), (OS, ())):
        ops = [Op(s, 1.0, -.55, -.20) for s in X]
        for o in ops:
            g.raum = 2
            g.fenster(w, o, .20, d=d, frame=[(.05, 0), (.05, .02), (0, .02)], mat=ST, cols=2, rows=1, bar=.03, rahmen=.03, glas='GlasHaus', holz='Eisen', **ohne(ks))
            g.raum = 0
            gitter_(g, w, o, d - .05, .095)
        g.panel(w, -d, w.L + d, FUSS, -.19, ops, d=d, mat=ST, **ks)
    g.sweep(ST, RING, [(d - .02, -.22), (d + .03, -.215), (d + .045, -.20), (d + .045, -.09), (d + .03, -.065), (-.05, -.06)], closed=True, **ohne(ks))
    # Straßenschild an der Ecke
    g.box(SU, .36, .92, 2.42, 2.64, .118, .130, 'TafelBlau', faces='flrtb', **N0)
    schrift(g, SU, .64, 2.50, .075, 'THEATERPLATZ', .131, 'SprosseWeiss', dick=.10)


def brunnen(g, n):
    """Wandbrunnen: dunkle Bronze in der hell verputzten Nische, vorn halbrunde Schale auf einem Pfeiler"""
    k = dict(age=.62, ash=0)
    g.nische(WE_, n, .52, mat=ST, kalotte=None, segs=12, **dict(age=.45, ash=0))
    archivolte(g, WE_, n, .17, .50, k, vor=.05, n=9)
    c = T / 2
    x, z = WE_.xz(c, .09)
    g.fig('do_kopf_b', x, YB - .01, z, WE_.yaw(c), 1.05)
    x, z = WE_.xz(c, -.06)
    g.fig('do_brunnen', x, .50, z, WE_.yaw(c), .98, 'Bronze')
    kb = dict(age=.80, ash=0)
    g.sweep(ST, [(c - .52, 0), (c - .52, .62), (c + .52, .62), (c + .52, 0)], [(.10, FUSS), (.10, -.52), (.04, -.46), (0, -.44), (0, -.12), (.03, -.10), (.05, -.04), (-.3, -.02)], w=WE_, **kb)
    P = [(.30, -.06), (.44, -.03), (.62, .06), (.76, .19), (.84, .33), (.86, .36), (.90, .375), (.91, .42), (.89, .455), (.82, .465), (.78, .44), (.70, .30), (.45, .16), (0, .12)]
    g.lathe(ST, (c, .10), P, 26, -7, 187, w=WE_, **kb)
    g.lathe('Wasser', (c, .10), [(.755, .375), (0, .376)], 22, 0, 180, w=WE_, **N0)
    g.kol([WE_.xz(c - .8, 0), WE_.xz(c - .8, .95), WE_.xz(c + .8, .95), WE_.xz(c + .8, 0)], FUSS, .45)


def pavillondach(g):
    e, h = UE, T / 2
    yf = YT + NEI * (h + e)
    q = [H(-e, e, YT), H(L + e, e, YT), H(L + e, -T - e, YT), H(-e, -T - e, YT)]
    F0, F1 = H(h, -h, yf), H(L - h, -h, yf)
    for P in ([q[0], q[1], F1, F0], [q[1], q[2], F1], [q[2], q[3], F0, F1], [q[3], q[0], F0]):
        g.dach(DA, P, **KD)
    traufe(g, RING, YT - .01, UE)
    for a, b in ((q[0], F0), (q[1], F1), (q[2], F1), (q[3], F0), (F0, F1)):
        balken(g, (a[0], a[1] + .015, a[2]), (b[0], b[1] + .015, b[2]), .11, .05, 'BlechDunkel')
    vor, g.grp = g.grp, 'nah'
    R = h + e
    for u in np.arange(-e + .35, L + e, .58):
        t = min(1, (u + e) / R, (L + e - u) / R)
        for v, s in ((e, -1), (-T - e, 1)):
            balken(g, H(u, v, YT + .012), H(u, v + s * R * t, YT + (yf - YT) * t + .012), .022, .032, 'BlechDunkel')
    for v in np.arange(-T - e + .35, e, .58):
        t = 1 - abs(v + h) / R
        for u, s in ((-e, 1), (L + e, -1)):
            balken(g, H(u, v, YT + .012), H(u + s * R * t, v, YT + (yf - YT) * t + .012), .022, .032, 'BlechDunkel')
    g.grp = vor
    D = {w: Dach(w, UE, YT, NEI) for w in (SU, WE_, NO, OS)}
    ga = dict(br=.84, y0=5.50, ho=.46, stich=.55, ueb=.17, wand=.17)
    for s in (3.25, 7.05, 10.95):
        gaube(g, D[SU], s, **ga)
        gaube(g, D[NO], L - s, **ga)
    for s in (T / 2 - 1.62, T / 2 + 1.62):
        gaube(g, D[WE_], s, **ga)
    for s in (6.05, 8.75):
        tonnenluke(g, D[SU], s, 7.85)
        tonnenluke(g, D[NO], L - s, 7.85)
    tonnenluke(g, D[WE_], T / 2, 7.95)
    for s in (7.35,):
        x, z = E(s, -3.30)
        g.lathe('BlechDunkel', (x, z), [(.05, 7.2), (.05, 7.72), (.075, 7.73), (.075, 7.82), (0, 7.84)], 8, **N0)
    for w in (SU, WE_, NO):
        fanggitter(g, D[w], .08, w.L - .08)


# ---------------------------------------------------------------- Verbindungsgang
def gang(g):
    k = KG_
    for w, S in ((GV, [GV.L / 2 + 3.2 * i for i in range(-3, 4)]), (GH, [GH.L / 2 + 3.2 * i for i in range(-3, 4)])):
        ops = []
        for s in S:
            o = klappfenster(g, w, s, .90, .06, 2.12, 0, ohne(k, -.05), reihen=5, T=.18, lb=.47, raum=4, bank=False)
            z = -.18 + .055
            g.box(w, o.a, o.b, .06, .66, z - .02, z + .015, WE, faces='ft', **N0)            # geschlossene Brüstungsfelder
            for q in (-1, 1):
                g.box(w, s + q * .205 - .13, s + q * .205 + .13, .16, .56, z + .015, z + .027, WE, faces='flrtb', **N0)
            g.sweep(ST, [(o.a, .06), (o.a, o.y1), (o.b, o.y1), (o.b, .06)], [(.10, 0), (.10, .025), (0, .025), (0, -.02)], w=w, plane='v', **ohne(k))
            ops += [o, luenette(g, w, s, 2.245, ohne(k))]
        lochwand(g, w, 0, w.L, -.40, 3.30, ops, d=0, mat=ST, **k)
        g.sweep(ST, [w.xz(0), w.xz(w.L)], [(.09, FUSS), (.09, -.14), (.07, -.10), (0, -.08)], **dict(age=.72, ash=1.0))
        g.sweep(ST, [w.xz(0), w.xz(w.L)], [(0, 3.02), (.03, 3.03), (.03, 3.13), (.06, 3.16), (.06, 3.20), (.10, 3.24), (.13, 3.27), (.24, 3.285), (.24, 3.37), (.30, 3.44), (.33, 3.47), (.33, 3.52), (0, 3.54)], **dict(age=.54, ash=0))
        traufe(g, [w.xz(0), w.xz(w.L)], GT - .01, GU - .02, closed=False)
    # Dach: First und Traufen laufen im Grundriss leicht auseinander
    F0, F1 = A(-43.6, -9.60), A(-16.1, -10.03)
    for w, sg in ((GV, 1), (GH, -1)):
        p, q = w.xz(-.5 if sg > 0 else w.L + .5, GU), w.xz(w.L + .9 if sg > 0 else -.9, GU)
        a, b, c, d = (p[0], GT, p[1]), (q[0], GT, q[1]), (F1[0], GF, F1[1]), (F0[0], GF, F0[1])
        g.dach(DA, [a, b, c, d] if sg > 0 else [b, a, d, c], **KD)
        vor, g.grp = g.grp, 'nah'
        P, Q, R_, S_ = (np.array(v) for v in (a, b, c, d))
        n = 44
        for i in range(1, n):
            f0, f1 = P + (Q - P) * i / n, S_ + (R_ - S_) * i / n
            balken(g, tuple(f0 + (0, .012, 0)), tuple(f1 + (0, .012, 0)), .022, .032, 'BlechDunkel')
        g.grp = vor
        ti = math.hypot(*(np.array(F0) - np.array(p))) * .985
        D = Dach(w, GU, GT, (GF - GT) / 5.25)
        for s in (4.4, 11.6, 18.8):
            tonnenluke(g, D, s if sg > 0 else w.L - s, 5.05, r=.19)
        fanggitter(g, D, .3, w.L - .3)
    balken(g, (F0[0], GF + .015, F0[1]), (F1[0], GF + .015, F1[1]), .12, .05, 'BlechDunkel')
    rohr(g, GV, .55, -.8, 3.3, .09, .045, 'BlechDunkel')
    rohr(g, GV, GV.L - .55, -.8, 3.3, .09, .045, 'BlechDunkel')


def kollision(g):
    g.kol([E(0, -T), E(0, 0), E(L, 0), E(L, -T)], -3, 4.3)
    g.kol([H0, G0, G1, H1], -3, 3.5)


# Berichtigung der Höhen nach der amtlichen Befliegung: (Höhe im Bauplan, Verschiebung)
HOEHEN = [(.5, 0), (4.0, -.35), (15.0, -.33)]


@gehoben(HOEHEN)
def bau():
    g = Geo()
    for f in (pavillon, pavillondach, gang, kollision):
        f(g)
    return g
