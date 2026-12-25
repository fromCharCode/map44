"""Pferderampe und Pferdeschwemme im Stallhof.

Die LoD2-Umrisse der Rampe liegen bis zu 1,8 m neben den Fotos. Lage, Höhen und Achsen stammen deshalb aus vier Fotos, deren Standorte
über das Kanzleihaus eingemessen sind (Kontrollpunkte auf 0,1 bis 0,2 m). Die Höhen treffen die LoD2-Dachpunkte (2,0 / 4,5 / 7,7 m).

Aufbau: drei Läufe um die Südwestecke des Hofs, dahinter die Wand mit den vier Nischen, am Ostende der Torbogen vor dem Johanneum.
q zählt vom Knick P2 nach Süden, s vom Knick P3 nach Osten; y Meter über dem Bezugsmaß der Fotos (OY über der Spielnull).
"""
import math
import numpy as np
from lmlib import *
from stadtlib import *
from terrassenlib import balken, stab
from kanzleihaus import wandlaterne, O_ as KO_, OX as KX, OZ as KZ
import gelaende

OX, OZ, OY = 602.0, -207.0, .30
INFO = {"file": "pferderampe.glb", "x": OX, "z": OZ, "y": OY, "yaw": 0.0, "teilhoehe": 30.0, "zelle": 24.0, "boden": -.35,
        "notes": "Pferderampe und Pferdeschwemme: Lage und Höhen aus eingemessenen Fotos."}
E_ = lambda x, z: (x - OX, z - OZ)


def ko(s, d):
    """Punkt vor der Hoffront des Kanzleihauses"""
    x, z = KO_.xz(s, d)
    return (x + KX - OX, z + KZ - OZ)


P1, P2, P3, P4 = E_(597.30, -229.62), E_(588.30, -217.75), E_(592.68, -197.85), E_(610.33, -193.61)
J, JS, F1 = E_(615.50, -194.80), E_(616.93, -190.18), E_(609.92, -188.84)          # Westfront des Johanneums, Ecke des Hauses dahinter
P0, IC = E_(583.86, -217.67), E_(589.02, -194.26)                                 # Vorderseite der Nischenwand: Nordkante, Südecke
B0, B1 = E_(582.27, -216.95), E_(587.16, -194.78)                                 # ihre Rückseite an der Schössergasse
H1, H2, H3, HM, H4, HJ = .10, 2.0, 4.52, 5.38, 6.46, 7.12                         # Oberkante der Abdeckung an den Knicken
FU = -1.5
KRONE = 10.50
GR, WS, ST = 'PutzGrau', 'PutzWeiss', 'Stone'
KG, KS, KH = dict(age=.40, ash=0), dict(age=.62, ash=0), dict(age=.72, ash=1.0)
R1, R2, R3, R4 = Wand([P2, P1]), Wand([P3, P2]), Wand([P4, P3]), Wand([J, P4])      # von außen links nach rechts
NW_ = Wand([IC, P0])                                                              # Nischenwand von der Rampe aus
RW_ = Wand([B0, B1])                                                          # von der Schössergasse aus
SM = R3.L * .5
k1 = lambda s: H2 + (H1 - H2) * s / R1.L
k2 = lambda s: H3 + (H2 - H3) * s / R2.L
k3 = lambda s: float(np.interp(s, [0, SM, R3.L], [H4, HM, H3]))
k4 = lambda s: HJ + (H4 - HJ) * s / R4.L
ANSICHTEN = {
    'plan': ((602, 70, -205), (602, 0, -207), 44, (200, 50)),
    'foto17': ((610.6, 3.3, -229.8), (606, 4.4, -200), 62, (150, 42)), 'foto8': ((629.3, 2.3, -232.7), (597, 4.2, -207), 62, (120, 42)),
    'foto22': ((596, 9.4, -243), (589, 2.8, -213), 58, (120, 45)), 'rampe': ((598.0, 1.5, -233.5), (586.5, 3.2, -210), 66, (120, 45)),
    'oben': ((592.0, 6.6, -196.5), (584.5, 5.6, -217), 78, (120, 45)), 'lauf3': ((591.6, 6.6, -196.4), (612, 7.2, -191.5), 70, (150, 45)),
    'tor': ((609.5, 1.5, -205.5), (612.6, 3.4, -194), 62, (150, 40)), 'suedwand': ((602.5, 1.5, -206), (601.5, 2.2, -196), 84, (150, 40)),
    'bogen': ((598.6, 1.5, -203.5), (590, 1.6, -201), 60, (100, 38)), 'schwemme': ((621.5, 1.6, -210.5), (600, -.6, -214.5), 58, (120, 48)),
    'widder': ((602, .6, -214), (593.8, -.4, -217), 50, (100, 48)), 'schacht': ((599.5, 4.2, -231.5), (586.5, .8, -221), 50, (100, 50)),
    'gasse': ((575.5, 1.5, -190), (585, 4.5, -207), 76, (255, 42)), 'luft': ((634, 34, -240), (601, 1, -207), 46, (140, 50)),
}


# ---------- Grundbausteine
def kwand(g, a, b, y0, y1):
    """senkrechtes Hindernis, von beiden Seiten fest"""
    q = [(a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y1, b[1]), (a[0], y1, a[1])]
    g.col += [q[0], q[1], q[2], q[0], q[2], q[3], q[0], q[2], q[1], q[0], q[3], q[2]]


def flur(g, a, b, mat='Platten', alt=.42, breit=2.0, kol=True, ash=1.0):
    """Belag zwischen zwei Linienzügen mit gleicher Punktzahl [(x, y, z)], fein genug für die gebackene Verdeckung"""
    a, b = np.array(a, float), np.array(b, float)
    weg = 0.0
    for i in range(len(a) - 1):
        L, B = np.linalg.norm(a[i + 1] - a[i]), max(np.linalg.norm(b[i] - a[i]), np.linalg.norm(b[i + 1] - a[i + 1]))
        n, m = max(1, int(math.ceil(L / breit))), max(1, int(math.ceil(B / breit)))
        u, v = np.linspace(0, 1, n + 1)[:, None, None], np.linspace(0, 1, m + 1)[None, :, None]
        V = (a[i] * (1 - u) + a[i + 1] * u) * (1 - v) + (b[i] * (1 - u) + b[i + 1] * u) * v
        N = np.cross(np.gradient(V, axis=0), np.gradient(V, axis=1))
        N /= np.linalg.norm(N, axis=-1, keepdims=True)
        N *= np.where(N[..., 1:2] < 0, -1, 1)
        UV = np.stack(np.meshgrid(weg + np.linspace(0, L, n + 1), np.linspace(0, B, m + 1), indexing='ij'), -1)
        g.grid(mat, V, N, UV, age=alt, ash=ash)
        weg += L
        if kol:
            for d in range(n):
                for e in range(m):
                    q = [tuple(V[d, e]), tuple(V[d + 1, e]), tuple(V[d + 1, e + 1]), tuple(V[d, e + 1])]
                    g.col += [q[0], q[1], q[2], q[0], q[2], q[3], q[0], q[2], q[1], q[0], q[3], q[2]]


def hang_(g, w, s0, s1, unten, oben, mat=GR, d=0.0, n=None, **k):
    """Wandstück zwischen zwei Höhenlinien unten(s) und oben(s)"""
    k = {**KG, **k}
    n = n or max(1, int(math.ceil((s1 - s0) / 1.6)))
    s = np.linspace(s0, s1, n + 1)
    g.between(w, s, np.array([unten(x) for x in s]), np.array([oben(x) for x in s]), d, mat, **k)


def abdeckung(g, P, Y, prof, mat, geschl=False, **k):
    """Profil [(d, dy)] entlang einer steigenden Linie, Ecken auf Gehrung; d nach außen"""
    P, Y = np.array(P, float), np.array(Y, float)
    t = np.diff(P, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    n = np.stack([-t[:, 1], t[:, 0]], 1)
    for i in range(len(P) - 1):
        def rand(j, a, b):
            m = n[a] + n[b]
            return m / (1 + n[a] @ n[b])
        m0, m1 = rand(i, max(i - 1, 0), i), rand(i + 1, i, min(i + 1, len(n) - 1))
        L = np.linalg.norm(P[i + 1] - P[i])
        q = max(1, int(math.ceil(L / 2.4)))
        for (d0, y0), (d1, y1) in zip(prof, prof[1:]):
            V = []
            for f in np.linspace(0, 1, q + 1):
                p, y, m = P[i] * (1 - f) + P[i + 1] * f, Y[i] * (1 - f) + Y[i + 1] * f, m0 * (1 - f) + m1 * f
                V.append([(p[0] + m[0] * d0, y + y0, p[1] + m[1] * d0), (p[0] + m[0] * d1, y + y1, p[1] + m[1] * d1)])
            V = np.array(V)
            N = np.cross(V[-1, 0] - V[0, 0], V[0, 1] - V[0, 0])
            N /= np.linalg.norm(N)
            aus = np.array([n[i][0] * (y1 - y0), -(d1 - d0), n[i][1] * (y1 - y0)])       # Profil läuft von unten nach oben
            N = N if N @ aus > 0 else -N
            UV = np.stack(np.meshgrid(np.linspace(0, L, q + 1), [0, math.hypot(d1 - d0, y1 - y0)], indexing='ij'), -1)
            g.grid(mat, V, np.broadcast_to(N, V.shape), UV, **k)


def gelaender(g, P, ho=1.05, d=-.13, knoten=True, step=1.75, anfang=.0, ende=.0):
    """Stabgeländer: flacher Holm, Rundstäbe bis auf den Stein, jeder zweite mit Kugelknoten; P Raumpunkte der Mauerkante"""
    P = [np.array(p, float) for p in P]
    for i, (a, b) in enumerate(zip(P, P[1:])):
        t = b - a
        h = math.hypot(t[0], t[2])
        n = np.array([-t[2], 0, t[0]]) / h
        a, b = a + n * d, b + n * d
        if i == 0:
            a = a + t / h * anfang
        if i == len(P) - 2:
            b = b - t / h * ende
        L = math.hypot(b[0] - a[0], b[2] - a[2])
        e = np.array([0, 1.0, 0])
        balken(g, a + e * ho, b + e * ho, .052, .022)
        m = max(1, int(round(L / step)))
        for j in range(m + 1):
            p = a + (b - a) * j / m
            g.lathe('Eisen', (p[0], p[2]), [(.019, p[1] - .06), (.019, p[1] + ho)], 6, **N0)
        kwand(g, (a[0], a[2]), (b[0], b[2]), min(a[1], b[1]) - .1, max(a[1], b[1]) + ho)
        vor, g.grp = g.grp, 'nah'
        m = max(2, int(round(L / .122)))
        for j in range(1, m):
            p = a + (b - a) * j / m
            stab(g, p - e * .04, p + e * ho, .0085, 5)
            if knoten and j % 2:
                y = p[1] + ho * .56
                g.lathe('Eisen', (p[0], p[2]), [(.008, y - .022), (.021, y - .009), (.021, y + .009), (.008, y + .022)], 6, **N0)
        g.grp = vor


def prisma(g, q, y0, y1, spitze=None, **k):
    """allseits geschlossener Steinblock über dem Viereck q, wahlweise mit flacher Pyramide abgedeckt"""
    q = list(q) if flaeche2(q) < 0 else list(q)[::-1]
    if np.array(Wand([q[0], q[1]]).n[0]) @ (np.array(q[2]) - np.array(q[1])) > 0:
        q = q[::-1]
    for a, b in zip(q, q[1:] + q[:1]):
        u = Wand([a, b])
        g.box(u, 0, u.L, y0, y1, -.05, 0, ST, faces='f', c=.02, **k)
        if spitze:
            m = (sum(x for x, _ in q) / 4, sum(z for _, z in q) / 4)
            n = np.array([u.n[0][0] * .3, 1.0, u.n[0][1] * .3])
            g.poly(ST, [(a[0], y1, a[1]), (b[0], y1, b[1]), (m[0], spitze, m[1])], n=n / np.linalg.norm(n), **k)
    if not spitze:
        g.poly(ST, [(x, y1, z) for x, z in q], n=(0, 1, 0), **k)
    g.kol(q, y0, y1)


def saeulchen(g, p, y0, y1, sockel=None):
    """Steinpfosten am Rampenknick: runder Schaft auf dunklem Ring, ausladender Teller"""
    if sockel:
        t = np.array(R1.t[0]) * .33
        n = np.array(R1.n[0]) * .33
        prisma(g, [tuple(np.array(p) + a * t + b * n) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], sockel, y0, age=.90, ash=0)
    h = y1 - y0
    g.lathe(ST, p, [(.225, y0 - .04), (.225, y0 + .20), (.205, y0 + .225)], 20, age=.95, ash=0)
    g.lathe(ST, p, [(.200, y0 + .225), (.196, y0 + h * .55), (.186, y1 - .22)], 20, age=.50, ash=0)
    g.lathe(ST, p, [(.186, y1 - .22), (.205, y1 - .205), (.205, y1 - .175), (.215, y1 - .16), (.275, y1 - .085)], 20, age=.70, ash=0)
    g.lathe(ST, p, [(.275, y1 - .085), (.295, y1 - .075), (.295, y1 - .015), (.275, y1), (0, y1 + .012)], 20, age=.92, ash=0)
    g.kol([(p[0] - .2, p[1] - .2), (p[0] + .2, p[1] - .2), (p[0] + .2, p[1] + .2), (p[0] - .2, p[1] + .2)], y0 - .1, y1)


def bretter(g, w, a, b, y0, y1, d, mat='TuerRot', br=.145):
    """Bretterfläche mit offenen Fugen"""
    g.rect(w, a, b, y0, y1, d, mat, **N0)
    vor, g.grp = g.grp, 'nah'
    n = max(1, int(round((b - a) / br)))
    for i in range(n):
        x0, x1 = a + (b - a) * i / n + .006, a + (b - a) * (i + 1) / n - .006
        g.box(w, x0, x1, y0, y1, d, d + .012, mat, faces='flr', **N0)
    g.grp = vor


def faschen(g, w, a, b, y0, y1, jb=.24, dep=.12, unten=False, mat=WS):
    """weiß geputztes Gewände mit abgesetzter Außenkante; gibt die lichte Öffnung zurück"""
    o = Op((a + b) / 2, b - a - 2 * jb, y0 + (jb * .85 if unten else 0), y1 - jb * .9)
    Q = [(o.a, o.y0), (o.a, o.y1), (o.b, o.y1), (o.b, o.y0)]
    g.sweep(mat, Q, [(jb, 0), (jb, .045), (.06, .055), (.05, .035), (0, .030), (0, -dep)], w=w, plane='v', closed=unten, age=.30, ash=0)
    return o


def tuer_rot(g, w, a, b, y0, y1, jb=.24, dep=.12, unten=False):
    o = faschen(g, w, a, b, y0, y1, jb, dep, unten)
    bretter(g, w, o.a, o.b, o.y0, o.y1, -dep)
    if not unten:
        for y in (o.y0 + .35, o.y1 - .35):
            g.box(w, o.a, o.a + o.w * .7, y - .025, y + .025, -dep + .012, -dep + .020, 'Eisen', faces='ftb', **N0)
        g.lathe('Eisen', (o.b - .10, -dep + .05), [(0, o.y0 + 1.02), (.022, o.y0 + 1.04), (.022, o.y0 + 1.07), (0, o.y0 + 1.09)], 8, w=w, **N0)
    return o


def rohr_(g, w, s, y0, y1):
    """Fallrohr mit großem Wasserkasten"""
    rohr(g, w, s, y0, y1 - .25, mat='RohrBraun')
    g.box(w, s - .17, s + .17, y1 - .06, y1 + .10, .0, .30, 'RohrBraun', **N0)
    g.box(w, s - .12, s + .12, y1 - .24, y1 - .06, .02, .24, 'RohrBraun', **N0)


def bank(g, w, s, L=1.85):
    """Parkbank mit Gusseisenfüßen und geschwungener Lattenlehne"""
    y = min(HF(*w.xz(s + f * L, .35)) for f in (-.4, 0, .4))
    prof = [(.60, .43), (.53, .455), (.46, .455), (.39, .445), (.32, .435), (.25, .43), (.185, .47), (.15, .54), (.125, .61), (.10, .68), (.075, .75), (.04, .81)]
    for d, h in prof:
        g.box(w, s - L / 2, s + L / 2, y + h - .014, y + h + .014, d + .06 - .026, d + .06 + .026, 'TuerDunkel', faces='flrtb', **N0)
        g.rect(Wand([w.xz(s + L / 2, d + .034), w.xz(s - L / 2, d + .034)]), 0, L, y + h - .014, y + h + .014, 0, 'TuerDunkel', **N0)
    r = lambda x, d, h: (*w.xz(x, d + .06), y + h)
    for x in (s - L / 2 + .16, s, s + L / 2 - .16):
        for K in ([(.62, 0), (.55, .24), (.60, .41), (.25, .41), (.13, .52), (.02, .82)], [(.10, 0), (.20, .22), (.30, .41)], [(.55, .24), (.20, .22)]):
            g.tube('Eisen', [(p[0], p[2], p[1]) for p in (r(x, *q) for q in K)], .019, 5, **N0)
    a, b, c, e = w.xz(s - L / 2, .05), w.xz(s + L / 2, .05), w.xz(s + L / 2, .68), w.xz(s - L / 2, .68)
    g.kol([a, b, c, e], y - .1, y + .46)


def feld_():
    f = gelaende.Feld(OX - 34, OZ - 38, OX + 34, OZ + 30)
    return lambda x, z: f(x + OX, z + OZ) - OY


HF = feld_()


# ---------- Rampe
def rampe(g):
    kerb = -.06
    boden = lambda s: min(H2 + kerb, -.42 + (18.55 - s) * .162)
    # erster Lauf entlang der Hoffront bis an den Rundturm, Innenkante am Lichtschacht
    n = 7
    A, B = [], []
    for i in range(n + 1):
        f = i / n
        s_, d_ = 18.54 + (4.06 - 18.54) * f, 7.88 + (4.92 - 7.88) * f
        si = 18.54 + (2.21 - 18.54) * f
        A.append((*ko(s_, d_ - .10),))
        B.append((*ko(si, 1.02 + .33 * min(1, (1 - f) * 8)),))
        A[-1] = (A[-1][0], boden(s_), A[-1][1])
        B[-1] = (B[-1][0], boden(si), B[-1][1])
    # Auslauf in das Pflaster des Hofs
    C = ko(19.9, 8.05), ko(19.9, 1.35)
    flur(g, [(C[0][0], -.47, C[0][1])] + A, [(C[1][0], -.47, C[1][1])] + B, alt=.50)
    r = lambda p, y: (p[0], y, p[1])
    flur(g, [r(P2, H2 + kerb), r(P3, H3 + kerb)], [r(P0, H2 + kerb), r(IC, 4.72)], alt=.50)
    pm, im = R3.xz(R3.L - SM), Wand([IC, F1]).xz(Wand([IC, F1]).L * .52)
    flur(g, [r(P3, H3 + kerb), r(pm, HM + kerb), r(P4, H4 + kerb)], [r(IC, 4.72), r(im, HM + kerb), r(F1, H4 + kerb)], alt=.50)
    flur(g, [r(P4, H4 + kerb), r(J, HJ + kerb)], [r(F1, H4 + kerb), r(JS, HJ + kerb)], alt=.50)
    # Rückseite zum Nachbargrundstück: geschlossene Mauer unter der Fahrbahn
    # (östlich davon steht der Torbogen, der seine eigene Südseite mit der Öffnung hat)
    q = Wand([F1, IC])
    g.between(q, np.array([0, q.L]), np.full(2, FU), np.array([H4, 4.72]) + kerb, .01, GR, **KG)
    # Außenmauern
    g.rect(R1, 0, R1.L, FU, H1 - .3, 0, GR, **KG)
    hang_(g, R1, 0, R1.L, lambda s: H1 - .3, k1)
    g.box(R1, R1.L - .20, R1.L, -.8, H1 - .1, 0, .035, WS, faces='fl', age=.35, ash=0)
    ostmauer(g)
    suedmauer(g)
    torbogen(g)
    # Abdeckung: weiß geputzter Sims außen, Sandsteinplatte oben mit kleiner Schwelle zur Rampe
    K, Y = [J, P4, pm, P3, P2, P1], [HJ, H4, HM, H3, H2, H1]
    abdeckung(g, K, Y, [(0, -.27), (.045, -.25), (.05, -.20), (.10, -.16), (.115, -.14), (.12, -.045)], WS, age=.22, ash=0)
    abdeckung(g, K, Y, [(.12, -.045), (.10, 0), (-.30, 0), (-.30, -.62)], ST, age=.66, ash=0)
    for a, b, y0, y1 in zip(K, K[1:], Y, Y[1:]):
        kwand(g, a, b, FU, min(y0, y1))
    L = [r(p, y) for p, y in zip(K, Y)]
    gelaender(g, L[:2], ende=.24)
    gelaender(g, L[1:4], anfang=.24, ende=.24)
    gelaender(g, L[3:5], anfang=.24, ende=.24)
    gelaender(g, L[4:], anfang=.24, ende=.36)
    innen = lambda p, q, f=.15: (p[0] + q[0] * f, p[1] + q[1] * f)
    n4, n3, n2, n1 = (np.array(w.n[0]) * -1 for w in (R4, R3, R2, R1))
    saeulchen(g, innen(P4, n4 + n3, .08), H4, 7.86)
    saeulchen(g, innen(P3, n3 + n2, .09), H3, 5.86)
    saeulchen(g, innen(P2, n2 + n1, .08), H2, 3.35)
    e = R1.xz(R1.L - .02, -.17)
    saeulchen(g, e, H1, 1.49, sockel=-.75)
    lichtschacht(g, boden)


def lichtschacht(g, boden):
    """Schacht vor den Kellerfenstern des Kanzleihauses, zur Rampe hin mit Mauer und Geländer"""
    a, b, c, e = 3.10, 14.75, 1.35, .30
    w = Wand([ko(a, c), ko(b, c)])                             # Laufrichtung Süd nach Nord, Ansicht vom Haus aus
    w = w if (np.array(w.n[0]) @ (np.array(ko(a, 0)) - np.array(ko(a, c)))) > 0 else Wand([ko(b, c), ko(a, c)])
    vorn = np.hypot(*(np.array(w.xz(0)) - np.array(ko(a, c)))) < .01
    s_ = (lambda x: a + x) if vorn else (lambda x: b - x)
    oben = lambda x: boden(s_(x)) + .13
    hang_(g, w, 0, w.L, lambda x: -.9, oben, ST, age=.72, ash=1.0)
    P, Y = [w.xz(0), w.xz(w.L)], [oben(0), oben(w.L)]
    abdeckung(g, P, Y, [(0, -.02), (.03, 0), (-.26, 0), (-.26, -.3)], ST, age=.7, ash=0)
    gelaender(g, [(p[0], y, p[1]) for p, y in zip(P, Y)], ho=1.0)
    q = Wand([ko(a, c), ko(a, .02)])
    q = q if (np.array(q.n[0]) @ (np.array(ko(b, 0)) - np.array(ko(a, 0)))) > 0 else Wand([ko(a, .02), ko(a, c)])
    y = boden(a)
    g.rect(q, 0, q.L, -.9, y, 0, ST, age=.72, ash=1.0)
    gelaender(g, [(q.xz(0)[0], y, q.xz(0)[1]), (q.xz(q.L)[0], y, q.xz(q.L)[1])], ho=1.0, d=-.06)
    p = [ko(2.0, c), ko(a, c), ko(a, 0), ko(2.0, 0)]
    g.poly('Platten', [(x, y, z) for x, z in p], n=(0, 1, 0), age=.5, ash=1.0)
    p = [ko(a, c), ko(b, c), ko(b, 0), ko(a, 0)]
    g.poly('Platten', [(x, -.03, z) for x, z in p], n=(0, 1, 0), age=.75, ash=1.0)
    # Kette am Fuß der Rampe
    A, B = np.array(R1.xz(R1.L - .55, -.1)), np.array(ko(18.35, 2.45))
    f = np.linspace(0, 1, 15)
    g.grp = 'nah'
    g.tube('Eisen', [(A[0] + (B[0] - A[0]) * t, .55 - 1.5 * t * (1 - t), A[1] + (B[1] - A[1]) * t) for t in f], .009, 4, **N0)
    g.grp = 'main'


def ostmauer(g):
    """Mauer des zweiten Laufs: Durchgang zur Schössergasse, Blendbogen mit Tür, Bretterverschlag"""
    w, L = R2, R2.L
    s = lambda q: L - q
    # Durchgang
    o = Op(s(18.16), 3.80, FU, 3.58 - 1.90, 'arch', n=20)
    bl = Op(s(12.49), 3.84, FU, .42, 'arch', 1.72, n=18)
    a, b, c = s(20.35), s(15.4), s(9.9)
    lochwand(g, w, 0, b, FU, 3.72, [o], mat=GR, **KG)
    hang_(g, w, 0, b, lambda x: 3.72, k2)
    lochwand(g, w, b, c, FU, 2.6, [bl], mat=GR, **KG)
    hang_(g, w, b, c, lambda x: 2.6, k2)
    g.rect(w, c, L, FU, 1.7, 0, GR, **KG)
    hang_(g, w, c, L, lambda x: 1.7, k2)
    durchgang(g, w, o)
    # Blendbogen
    g.sweep(GR, bl.contour(), [(0, 0), (0, -.13)], w=w, plane='v', **KG)
    t = Op(s(12.43), 1.24 - .0, FU, 1.75)
    g.panel(w, bl.a, bl.b, FU, bl.top, [Op(t.c, t.w - .30, FU, 1.60)], -.13, GR, **KG)
    q = Wand([w.xz(bl.a, -.13), w.xz(bl.b, -.13)])
    tuer_rot(g, q, t.a - bl.a, t.b - bl.a, -.62, 1.75, jb=.20, dep=.14)
    # Verschlag: vorn abgeschrägt, Zinkhaube mit Spitze
    m = s(9.18)
    P = [w.xz(m - .78, 0), w.xz(m - .78, .52), w.xz(m - .42, .92), w.xz(m + .42, .92), w.xz(m + .78, .52), w.xz(m + .78, 0)]
    for p, r in zip(P, P[1:]):
        u = Wand([p, r])
        bretter(g, u, 0, u.L, -.62, 1.86, 0)
        g.box(u, 0, u.L, 1.78, 1.88, 0, .03, 'TuerRot', faces='ftb', **N0)
    sp = (*w.xz(m, .30), 2.32)
    D = [w.xz(m - .90, 0), w.xz(m - .90, .58), w.xz(m - .48, 1.05), w.xz(m + .48, 1.05), w.xz(m + .90, .58), w.xz(m + .90, 0)]
    for p, r in zip(D, D[1:]):
        g.poly('ZinkDach', [(p[0], 1.88, p[1]), (r[0], 1.88, r[1]), (sp[0], sp[2], sp[1])], age=.4, ash=0)
        u = Wand([p, r])
        g.rect(u, 0, u.L, 1.84, 1.88, 0, 'ZinkDach', age=.4, ash=0)
    g.lathe('ZinkDach', (sp[0], sp[1]), [(.03, 2.30), (.045, 2.36), (.012, 2.42), (.012, 2.56), (0, 2.6)], 8, age=.4, ash=0)
    g.kol(P, FU, 1.9)
    rohr_(g, w, s(.63), -.7, 1.62)
    wandlaterne(g, w, s(15.62), 2.62)
    bank(g, w, s(6.45))
    for x in (3.6, 7.4):
        bank(g, R1, x)


def durchgang(g, w, o):
    """Tonnengewölbter Durchgang mit Bruchsteinwänden"""
    dir_ = np.array(w.n[0]) * -1
    n = 9

    def bis_wand(p):
        """Länge bis zur Rückseite an der Schössergasse"""
        q0, q1 = np.array(B0), np.array(B1)
        M = np.array([dir_, -(q1 - q0)]).T
        return float(np.linalg.solve(M, q0 - p)[0])
    ks = o.contour()
    V, N, U = [], [], []
    weg = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(np.array(ks), axis=0).T))])
    K = np.array(ks)
    tk = np.gradient(K, axis=0)
    tk /= np.linalg.norm(tk, axis=1, keepdims=True)
    tw = np.array(w.t[0])
    for (x, y), t_, u in zip(ks, tk, weg):
        p = np.array(w.xz(x))
        l = bis_wand(p)
        nn = np.array([t_[1], -t_[0]])                          # in die Öffnung
        m = np.array([(o.a + o.b) / 2, o.y1]) - np.array([x, y])
        nn = nn if nn @ m > 0 else -nn
        V.append([(p[0] + dir_[0] * l * f, y, p[1] + dir_[1] * l * f) for f in np.linspace(0, 1, n)])
        N.append([(tw[0] * nn[0], nn[1], tw[1] * nn[0])] * n)
        U.append([(l * f, u) for f in np.linspace(0, 1, n)])
    g.grid('Bruch', np.array(V), np.array(N), np.array(U), age=.62, ash=1.0)
    for x in (o.a, o.b):
        p = np.array(w.xz(x))
        q = p + dir_ * bis_wand(p)
        kwand(g, tuple(p), tuple(q), FU, 3.5)
    # weiß gerahmte Tür in der Nordwand
    p = np.array(w.xz(o.b))
    A, B = tuple(p + dir_ * .55), tuple(p + dir_ * 1.60)
    u = Wand([A, B])
    u = u if np.array(u.n[0]) @ (np.array(w.xz(o.a)) - p) > 0 else Wand([B, A])
    g.box(u, 0, u.L, -.72, 1.36, 0, .05, WS, faces='flrt', age=.3, ash=0)
    g.rect(u, .14, u.L - .14, -.72, 1.22, .055, 'SprosseHell', **N0)


def suedmauer(g):
    """Mauer des dritten Laufs mit Türen, Luken, Ochsenaugen und dem vergitterten Doppelfenster"""
    w, L = R3, R3.L
    s = lambda x: L - x
    ops = []
    for a, b, y0, y1, u in ((15.03, 16.80, -.62, 2.34, 0), (15.03, 16.76, 2.74, 4.31, 1), (8.90, 10.70, -.80, 2.15, 0), (8.94, 10.71, 2.46, 4.05, 1), (1.40, 2.94, -.95, 1.64, 0)):
        o = tuer_rot(g, w, s(b), s(a), y0, y1, .27 if b > 3 else .21, .13, bool(u))
        ops.append(Op(o.c, o.w + .1, max(o.y0 - (.05 if u else 0), FU), o.y1 + .05))
    a, b, y0, y1 = s(5.73), s(3.26), .22, 1.82
    for i in range(2):
        m = (b - a) / 2
        o = faschen(g, w, a + i * m, a + (i + 1) * m, y0, y1, .19, .16, True)
        g.rect(w, o.a, o.b, o.y0, o.y1, -.16, 'GlasHaus', **N0)
        gitter_(g, w, o, -.03, .105)
        ops.append(Op(o.c, o.w + .1, o.y0 - .05, o.y1 + .05))
    def feld(x0, x1, yo):
        k = [o for o in ops if x0 < o.c < x1]
        tief, hoch = [o for o in k if o.top <= 2.36], [o for o in k if o.top > 2.36]
        lochwand(g, w, x0, x1, FU, 2.36, tief, mat=GR, **KG)
        lochwand(g, w, x0, x1, 2.36, yo, hoch, mat=GR, **KG)
        hang_(g, w, x0, x1, lambda x: yo, k3)
    feld(0, s(12.6), 5.2)
    feld(s(12.6), s(7.6), 4.6)
    feld(s(7.6), L, 4.2)
    for x, y in ((16.0, 4.86), (9.85, 4.57)):
        g.scheibe(w, s(x), y, [(.40, 0), (.40, .045), (.34, .055), (.21, .055), (.185, .035), (.175, .004)], 28, WS, sq=(1.0, 1.03), age=.3, ash=0)
        g.scheibe(w, s(x), y, [(.178, .006), (0, .006)], 20, 'TuerDunkel', sq=(1.0, 1.03), **N0)
        for i in range(-3, 4):
            h = math.sqrt(max(0, .17 ** 2 - (i * .048) ** 2))
            g.box(w, s(x) - h, s(x) + h, y + i * .048 - .008, y + i * .048 + .008, .006, .02, 'Eisen', faces='ftb', **N0)
    rohr_(g, w, s(.70), -1.0, 4.02)
    wandlaterne(g, w, s(17.95), 3.80)
    # verhängte Hinweistafel
    g.box(w, s(8.05), s(6.80), 1.10, 1.93, 0, .16, 'Kuebel', c=.03, **N0)
    g.box(w, s(8.12), s(6.73), 1.86, 1.98, 0, .20, 'Kuebel', c=.05, **N0)
    bank(g, w, s(7.15))
    bank(g, w, s(13.4))


def torbogen(g):
    """Bogen vor dem Johanneum: der letzte Lauf überspannt die Zufahrt von Süden"""
    vorn, hinten = R4, Wand([F1, JS])
    u0, mitte, r, kb, hb = 3.90, 1.55, 2.35, 4.28, 1.86           # Öffnung ab der Johanneumswand gemessen, Kämpfer, Stich
    y = lambda u: kb + hb * math.sqrt(max(0.0, 1 - ((u - mitte) / r) ** 2))
    U = mitte + r * np.cos(np.linspace(0, math.pi - math.acos(mitte / r), 19))          # von der Kante bis zur Johanneumswand
    U[0], U[-1] = u0, 0.0
    VO = np.array([vorn.xz(u) for u in U])
    HI = np.array([hinten.xz(hinten.L - u) for u in U])
    oben_h = lambda x: H4 + (HJ - H4) * x / hinten.L
    g.rect(vorn, u0, vorn.L, FU, kb, 0, GR, **KG)
    hang_(g, vorn, u0, vorn.L, lambda s: kb, k4)
    sv = U[::-1]
    g.between(vorn, sv, np.array([y(u) for u in sv]), np.array([k4(u) for u in sv]), 0, GR, **KG)
    x0 = hinten.L - u0
    g.rect(hinten, 0, x0, FU, kb, 0, GR, **KG)
    hang_(g, hinten, 0, x0, lambda s: kb, oben_h)
    sh = hinten.L - U
    g.between(hinten, sh, np.array([y(u) for u in U]), np.array([oben_h(x) for x in sh]), 0, GR, **KG)
    # Leibung
    n = 6
    V = np.array([[(a[0] + (b[0] - a[0]) * f, y(u), a[1] + (b[1] - a[1]) * f) for f in np.linspace(0, 1, n)] for a, b, u in zip(VO, HI, U)])
    N = np.zeros(V.shape)
    tx = np.array(vorn.t[0])
    for i, u in enumerate(U):
        a = np.array([(mitte - u) / r ** 2, -(y(u) - kb) / hb ** 2])
        a /= np.linalg.norm(a) + 1e-9
        N[i] = (tx[0] * a[0], a[1], tx[1] * a[0])
    g.grid(GR, V, N, np.stack(np.meshgrid(np.linspace(0, 6, len(U)), np.linspace(0, 4.8, n), indexing='ij'), -1), age=.5, ash=0)
    p, q = tuple(VO[0]), tuple(HI[0])
    u = Wand([p, q])
    u = u if np.array(u.n[0]) @ tx < 0 else Wand([q, p])
    g.rect(u, 0, u.L, FU, kb, 0, GR, **KG)
    g.box(u, 0, u.L, FU, .28, 0, .05, GR, faces='ft', age=.55, ash=0)
    g.box(vorn, u0, vorn.L, FU, .28, 0, .05, GR, faces='flrt', age=.55, ash=0)
    # Pfeiler als Hindernis, Gewölbe bleibt frei
    g.kol([p, tuple(np.array(P4)), tuple(np.array(F1)), q], FU, kb)
    # Südseite: Abdeckung und Geländer
    abdeckung(g, [F1, JS], [H4, HJ], [(0, -.27), (.045, -.25), (.05, -.20), (.10, -.16), (.115, -.14), (.12, -.045)], WS, age=.22, ash=0)
    abdeckung(g, [F1, JS], [H4, HJ], [(.12, -.045), (.10, 0), (-.30, 0), (-.30, -.4)], ST, age=.66, ash=0)
    gelaender(g, [(F1[0], H4, F1[1]), (JS[0], HJ, JS[1])], anfang=.1)
    # verschlossenes Gittertor unter dem Bogen zur Gasse hinter dem Johanneum
    a, b, d, fu, M = x0, hinten.L, -.80, -.14, 'BlechDunkel'
    for y in (fu + .12, fu + 1.15, fu + 2.62):
        g.box(hinten, a, b, y, y + .055, d - .012, d + .012, M, faces='ftbk', **N0)
    n = 6 if lmlib.GROB else 17
    for i in range(1, n):
        s = a + (b - a) * i / n
        g.tube(M, [(*hinten.xz(s, d + .02)[:1], y, hinten.xz(s, d + .02)[1]) for y in (fu, fu + 2.80, fu + 2.92)], .015, 5, **N0)
    m = (a + b) / 2
    g.box(hinten, m - .05, m + .05, fu + 1.05, fu + 1.32, d - .04, d + .05, 'Edelstahl', **N0)
    kwand(g, hinten.xz(a, d), hinten.xz(b, d), FU, fu + 2.9)
    # Tür in das Johanneum am Ende der Rampe
    w = Wand([J, JS])
    w = w if np.array(w.n[0]) @ (np.array(P4) - np.array(J)) > 0 else Wand([JS, J])
    c, b = w.L / 2, .68
    g.box(w, c - b, c + b, HJ - .06, HJ + 2.35, 0, .035, 'TuerDunkel', faces='f', **N0)
    for i in range(3):
        for v in (-1, 1):
            m = c + v * b / 2
            g.box(w, m - .24, m + .24, HJ + .15 + i * .72, HJ + .15 + i * .72 + .58, .035, .055, 'TuerDunkel', faces='flrtb', **N0)
    g.sweep(ST, [(c - b, HJ - .06), (c - b, HJ + 2.35), (c + b, HJ + 2.35), (c + b, HJ - .06)], [(.20, 0), (.20, .10), (.05, .11), (.02, .06), (0, .03)], w=w, plane='v', age=.45, ash=0)
    g.sweep(ST, [(c - b - .3, 0), (c + b + .3, 0)], [(0, HJ + 2.56), (.12, HJ + 2.60), (.24, HJ + 2.68), (.25, HJ + 2.74), (0, HJ + 2.80)], w=w, base=0, caps=True, age=.5, ash=0)


# ---------- Wand mit den vier Nischen
def nischenwand(g):
    w, r = NW_, RW_
    s = lambda q: w.L - q
    N = [(3.10, 3.68, 8.45, 3.12, 1.24, 5.60, 4.70), (8.45, 3.72, 8.42, 3.78, 1.24, 6.22, 5.38), (13.78, 3.70, 8.38, 4.44, 1.22, 6.84, 6.06), (19.10, 3.68, 8.30, 5.12, 1.22, 7.50, 6.72)]
    ops, hin = [], []
    for i, (c, b, oben, fu, bf, fo, kopf) in enumerate(N):
        o = Op(s(c), b, 3.66 if i == 3 else 1.4, oben - b / 2, 'arch', n=20)      # die letzte steht über dem Durchgang
        ops.append(o)
        T, t2 = .50, .42                                       # Tiefe der großen und der kleinen Nische
        g.sweep(GR, o.contour(), [(0, 0), (0, -T)], w=w, plane='v', **KG)
        f = Op(s(c), bf, fu, fo - bf / 2, 'arch', n=14)
        rueck(g, w, o, f, T)
        g.sweep(GR, f.contour(), [(0, 0), (0, -t2)], w=w, plane='v', base=-T, **KG)
        g.box(w, f.a - .06, f.b + .06, fu - .09, fu, -T, -T + .07, ST, age=.6, ash=0)
        zz = -T - t2
        g.poly(ST, [(w.xz(x, d)[0], fu, w.xz(x, d)[1]) for x, d in ((f.a, -T), (f.b, -T), (f.b, zz), (f.a, zz))], n=(0, 1, 0), age=.6, ash=0)
        # rechteckiges Fenster mit weißem Rahmen, Himmel von der Gasse her
        q = Op(f.c, bf - .30, fu + .10, kopf - .14)
        z = Wand([w.xz(f.a, zz), w.xz(f.b, zz)])
        qz = Op(q.c - f.a, q.w, q.y0, q.y1)
        g.panel(z, 0, f.w, fu, f.y1, [qz], 0, GR, **KG)
        bogenrest(g, z, f, zz)
        g.sweep(WS, [(qz.a, qz.y0), (qz.a, qz.y1), (qz.b, qz.y1), (qz.b, qz.y0)], [(.14, 0), (.14, .035), (0, .035), (0, -.5)], w=z, plane='v', closed=True, age=.25, ash=0)
        gitter_(g, z, qz, .0, .125)
        hin.append(q)
        if i == 2:                                             # hier liegt altes Mauerwerk frei
            P = [(-1.35, 7.02), (-1.30, 7.35), (-.98, 7.80), (-.52, 8.10), (-.22, 8.12), (-.18, 7.74), (-.42, 7.62), (-.46, 7.28), (-.92, 7.10)]
            P = [(o.c + x, y) for x, y in P]
            g.poly('Bruch', [(w.xz(x, -T + .012)[0], y, w.xz(x, -T + .012)[1]) for x, y in P], n=(w.n[0][0], 0, w.n[0][1]), age=.35, ash=1.0)
    lochwand(g, w, 0, s(16.0), 3.66, KRONE, ops[3:], mat=GR, **KG)
    lochwand(g, w, s(16.0), w.L, 1.4, KRONE, ops[:3], mat=GR, **KG)
    # abgesetzte Kante der älteren Mauer
    g.sweep(GR, [(0, 0), (s(22.2), 0)], [(0, 6.7), (.045, 7.12), (.045, 7.18), (0, 7.20)], w=w, base=0, caps=True, **KG)
    g.sweep(GR, [(s(17.2), 0), (s(15.7), 0)], [(0, 6.6), (.045, 7.03), (.045, 7.09), (0, 7.11)], w=w, base=0, caps=True, **KG)
    g.sweep(GR, [(s(11.9), 0), (s(10.4), 0)], [(0, 6.6), (.045, 6.98), (.045, 7.04), (0, 7.06)], w=w, base=0, caps=True, **KG)
    # Rückseite zur Gasse
    ro = []
    for q in hin:
        p = np.array(w.xz(q.c, -1.45))
        x = float((p - np.array(r.p[0])) @ np.array(r.t[0]))
        o = Op(x, q.w, q.y0, q.y1)
        ro.append(o)
        g.sweep(GR, [(o.a, o.y0), (o.a, o.y1), (o.b, o.y1), (o.b, o.y0)], [(0, 0), (0, -.62)], w=r, plane='v', closed=True, **KG)
    c = R2.xz(R2.L - 18.16)
    d_ = np.array(R2.n[0]) * -1
    M = np.array([d_, -(np.array(B1) - np.array(B0))]).T
    p = np.array(c) + d_ * float(np.linalg.solve(M, np.array(B0) - np.array(c))[0])
    x = float((p - np.array(r.p[0])) @ np.array(r.t[0]))
    tor = Op(x, 2.80, FU, 2.70, 'arch', n=20)                      # außen enger und höher als der Durchgang
    rueckwand(g, r, tor, ro)
    # Stirnseiten
    for a, b in ((P0, B0), (B1, IC)):
        u = Wand([a, b])
        g.rect(u, 0, u.L, FU, KRONE, 0, GR, **KG)
        kwand(g, a, b, FU, KRONE)
    kwand(g, IC, P0, 3.66, KRONE)
    ring = [IC, P0, B0, B1]
    kappe(g, r, w)
    g.kol([tuple(p) for p in ring], KRONE - .4, KRONE)
    kwand(g, B0, r.xz(tor.c), FU, KRONE)
    kwand(g, r.xz(tor.b), B1, FU, KRONE)


def rueck(g, w, o, f, T):
    """Rückwand der Nische um das kleine Bogenfenster f, oben vom Nischenbogen begrenzt"""
    x = np.unique(np.concatenate([o.ss(.4), f.ss(.2), [f.a - .001, f.b + .001]]))
    x = x[(x >= o.a) & (x <= o.b)]
    for a, b in zip(x[:-1], x[1:]):
        m = (a + b) / 2
        t = np.array([a, b])
        ho = np.array([float(o.hi(np.array([v]))[0]) if hasattr(o.hi(np.array([v])), '__len__') else float(o.hi(v)) for v in t])
        if f.a < m < f.b:
            t_ = np.clip(t, f.a, f.b)
            u = np.array([float(np.ravel(f.hi(np.array([v])))[0]) for v in t_])
            g.between(w, t, np.full(2, o.y0), np.full(2, f.y0), -T, GR, **KG)
            g.between(w, t, u, ho, -T, GR, **KG)
        else:
            g.between(w, t, np.full(2, o.y0), ho, -T, GR, **KG)


def bogenrest(g, z, f, zz):
    """Bogenfeld über dem Rechteckfenster"""
    x = np.array(f.ss(.2))
    g.between(z, x - f.a, np.full_like(x, f.y1), np.array([float(np.ravel(f.hi(np.array([v])))[0]) for v in x]), 0, GR, **KG)


def bosse(g, w, Q, aus, mat='Patina', f=.055):
    """grob behauener Quader: Q = vier Ecken (s, y) im Umlauf, gewölbte Stirn mit gebrochenen Kanten"""
    Q = np.array(Q, float)
    m = Q.mean(0)
    n0 = np.array([w.n[0][0], 0, w.n[0][1]])
    p = lambda q, d: (w.xz(q[0], d)[0], float(q[1]), w.xz(q[0], d)[1])
    k = dict(age=.70, ash=.6)

    def innen_(b):
        v = m - Q
        return Q + v / np.linalg.norm(v, axis=1, keepdims=True) * b * 1.41
    R = [(Q, -.02), (Q, aus - f), (innen_(f), aus)] if lmlib.GROB else [(Q, -.02), (Q, aus - f * 1.3), (innen_(f * .45), aus - f * .45), (innen_(f * 1.6), aus)]
    for (A, a), (B, b) in zip(R, R[1:]):
        for i in range(4):
            j = (i + 1) % 4
            e = np.array([Q[j][0] - Q[i][0], Q[j][1] - Q[i][1]])
            s = np.array([e[1], -e[0]]) / np.linalg.norm(e)
            s = s if s @ (Q[i] - m) > 0 else -s
            h = np.array([w.t[0][0] * s[0], s[1], w.t[0][1] * s[0]])
            q = h * max(b - a, .001) + n0 * float(np.linalg.norm((A[i] - B[i]) @ s))
            g.poly(mat, [p(A[i], a), p(A[j], a), p(B[j], b), p(B[i], b)], n=tuple(q / np.linalg.norm(q)), **k)
    g.poly(mat, [p(q, R[-1][1]) for q in R[-1][0]], n=tuple(n0), **k)


def loewentor(g, r, tor):
    """Bogentor aus Bossenquadern mit grauem Stahltor: links geschlossen, rechts steht der Flügel offen"""
    R, ym, c = tor.w / 2, tor.y1, tor.c
    T = .50
    g.sweep(ST, tor.contour(), [(.02, .02), (0, .0), (0, -T)], w=r, plane='v', age=.72, ash=1.0)
    # Gewändequader, abwechselnd lang und kurz, unten ein vorstehender Prellstein
    n, y0 = 7, -.92
    h = (ym - y0) / n
    for q in (-1, 1):
        for i in range(n):
            b = (.92, .74)[i % 2] + (.10 if i == 0 else 0)
            u, o = y0 + h * i + .012, y0 + h * (i + 1) - .012
            bosse(g, r, [(c + q * R, u), (c + q * (R + b), u), (c + q * (R + b), o), (c + q * R, o)], .24 if i == 0 else (.17, .14)[i % 2], 'Bruch' if (i * 3 + q) % 5 == 1 else 'Patina')
    n = 13
    for i in range(n):
        a0, a1 = math.pi * i / n + .008, math.pi * (i + 1) / n - .008
        A = R + ((.92, .72)[(i + 1) % 2] if i != n // 2 else 1.06)
        bosse(g, r, [(c + math.cos(a) * k, ym + math.sin(a) * k) for a, k in ((a0, R), (a0, A), (a1, A), (a1, R))], (.17, .14)[(i + 1) % 2] if i != n // 2 else .24, 'Bruch' if i % 5 == 3 else 'Patina')
    # Stahltor
    M, yf, d = 'BlechDunkel', 2.32, -.34
    v = Wand([r.xz(r.L, 0), r.xz(0, 0)])
    feld = Op(c, tor.w, yf, ym, 'arch', n=20)
    x = np.array(feld.ss(.25))
    for w, X, dd in ((r, x, d), (v, r.L - x[::-1], -d + .05)):
        z = x if w is r else x[::-1]
        g.between(w, X, np.full_like(X, yf), np.array([float(np.ravel(feld.hi(np.array([s])))[0]) for s in z]), dd, M, **N0)
    g.rect(r, c - R, c, FU, yf - .02, d, M, **N0)
    g.rect(v, r.L - c, r.L - c + R, FU, yf - .02, -d + .05, M, **N0)
    for s, y0, y1 in ((c, yf, ym + R - .02), (c - .03, -.8, yf), (c - R + .05, -.8, yf)):
        g.box(r, s - .03, s + .03, y0, y1, d, d + .025, M, faces='flrtb', **N0)
    for y in (yf, .75, -.50):
        g.box(r, c - R, c + (R if y == yf else 0), y - .035, y + .035, d, d + .03, M, faces='ftb', **N0)
    if not lmlib.GROB:
        g.tube('Eisen', [(*r.xz(c - .42 + .11 * math.cos(a), d + .05)[:1], .72 + .15 * math.sin(a), r.xz(c - .42 + .11 * math.cos(a), d + .05)[1]) for a in np.linspace(0, 2 * math.pi, 13)], .014, 5, **N0)
    # offener Flügel, nach innen an die Laibung geschwenkt
    a, b = r.xz(c + R - .10, d), r.xz(c + R - .24, d - R + .06)
    for p, q in ((a, b), (b, a)):
        u = Wand([p, q])
        g.rect(u, 0, u.L, -.70, yf - .03, .02, M, **N0)
        g.box(u, 0, u.L, .71, .79, .02, .045, M, faces='ftb', **N0)
    kwand(g, a, b, FU, yf)
    # Rückseite der engeren Öffnung zum breiteren Durchgang hin
    s0, s1 = r.L - c - 1.9, r.L - c + 1.9
    for x0, x1 in ((s0, r.L - c - R), (r.L - c + R, s1)):
        g.rect(v, x0, x1, FU, 3.60, T, 'Bruch', age=.62, ash=1.0)


def rueckwand(g, r, tor, ro):
    """Ansicht von der Schössergasse: grauer Putz auf Bruchsteinsockel, Bossentor, fünf weiß gerahmte Gitterfenster, heller Kranz mit Ziegeldach"""
    p_ = lambda s, y, d: (r.xz(s, d)[0], y, r.xz(s, d)[1])
    fe = []
    for i_, o in enumerate(sorted(ro, key=lambda o: o.c)):          # Laibung weitet sich nach außen und oben
        q = Op(o.c, .98, o.y0 + .11 * i_, o.y0 + .11 * i_ + 1.70)
        fe.append(q)
        A = [(q.a, q.y0), (q.a, q.y1), (q.b, q.y1), (q.b, q.y0)]
        B = [(o.a, o.y0), (o.a, o.y1), (o.b, o.y1), (o.b, o.y0)]
        for i, n in enumerate(((1, 0), (0, -1), (-1, 0), (0, 1))):
            j = (i + 1) % 4
            g.poly(GR if i != 3 else ST, [p_(*A[i], 0), p_(*A[j], 0), p_(*B[j], -.62), p_(*B[i], -.62)], n=(r.t[0][0] * n[0], n[1], r.t[0][1] * n[0]), **KG)
    e = Op(21.80, .80, .62, 2.02)                                  # Fenster rechts neben dem Tor
    g.sweep(GR, [(e.a, e.y0), (e.a, e.y1), (e.b, e.y1), (e.b, e.y0)], [(0, 0), (0, -.24)], w=r, plane='v', closed=True, **KG)
    g.rect(r, e.a, e.b, e.y0, e.y1, -.24, 'GlasHaus', **N0)
    for q in fe + [e]:
        g.sweep(WS, [(q.a, q.y0), (q.a, q.y1), (q.b, q.y1), (q.b, q.y0)], [(.17, 0), (.17, .035), (.03, .04), (0, .015), (0, -.05)], w=r, plane='v', closed=True, age=.25, ash=0)
        gitter_(g, r, q, -.05, .125)
    ab = tor.a - 1.6
    lochwand(g, r, 0, ab, FU, KRONE, [q for q in fe if q.b < ab], mat=GR, **KG)
    lochwand(g, r, ab, r.L, FU, 4.75, [tor, e], mat=GR, **KG)
    lochwand(g, r, ab, r.L, 4.75, KRONE, [q for q in fe if q.b >= ab], mat=GR, **KG)
    # abgesetzte Mauerkante, Bruchsteinsockel
    g.sweep(GR, [(9.9, 0), (17.9, 0)], [(0, 6.6), (.045, 7.03), (.045, 7.09), (0, 7.11)], w=r, base=0, caps=True, **KG)
    for a, b in ((0, tor.a - .84), (tor.b + .84, r.L)):
        g.sweep('Bruch', [(a, 0), (b, 0)], [(.09, FU), (.09, -.22), (.05, -.16), (0, -.13)], w=r, base=0, caps=True, age=.8, ash=1.0)
    loewentor(g, r, tor)


def kappe(g, r, w):
    """Kranzgesims zur Gasse und Ziegelabdeckung, die vom Hof zur Gasse fällt"""
    u, o = 9.98, KRONE + .12
    g.sweep(WS, [(0, 0), (r.L, 0)], [(0, u - .42), (.04, u - .40), (.05, u - .30), (.10, u - .24), (.18, u - .16), (.20, u - .06), (.20, u), (0, u + .02)], w=r, base=0, caps=True, age=.3, ash=0)
    a, b = np.array(r.xz(0, .30)), np.array(r.xz(r.L, .30))
    c, d = np.array(w.xz(0, .05)), np.array(w.xz(w.L, .05))          # Hofkante: w läuft von Süd nach Nord
    P = [(a[0], u + .02, a[1]), (b[0], u + .02, b[1]), (c[0], o, c[1]), (d[0], o, d[1])]
    n = np.cross(np.array(P[1]) - P[0], np.array(P[2]) - P[0])
    n = n / np.linalg.norm(n) * (1 if n[1] > 0 else -1)
    g.poly('Biber', P, n=tuple(n), age=.35, ash=0)
    g.sweep('Zink', [(0, 0), (r.L, 0)], [(.24, u - .05), (.31, u - .05), (.32, u + .03), (.29, u + .03)], w=r, base=0, caps=True, **N0)
    g.sweep('Zink', [(0, 0), (w.L, 0)], [(0, KRONE - .10), (.06, KRONE - .10), (.06, o + .02), (-.10, o + .02)], w=w, base=0, caps=True, **N0)
    for x, y in ((P[0], P[3]), (P[1], P[2])):                       # Stirnen
        q = [(x[0], u - .4, x[2]), x, y, (y[0], u - .4, y[2])]
        v = np.array([y[2] - x[2], 0, x[0] - y[0]])
        m = np.array([(P[0][0] + P[1][0]) / 2 - x[0], 0, (P[0][2] + P[1][2]) / 2 - x[2]])
        v = v if v @ m < 0 else -v
        g.poly(GR, q, n=tuple(v / np.linalg.norm(v)), **KG)


# ---------- Pferdeschwemme
BECKEN = [E_(*p) for p in ((616.7, -208.4), (611.1, -210.0), (604.1, -206.2), (596.8, -208.4), (593.5, -214.4), (595.2, -219.7), (601.7, -223.2), (608.0, -221.5), (612.6, -214.8), (617.9, -213.3))]
RAND, WASSER = -.38, -1.57                                    # Beckenrand, Wasserspiegel


def rand_y(x, z):
    """Der Rand folgt dem leichten Gefälle des Hofs"""
    return float(np.interp(x + OX, [593.5, 604.0, 612.0, 617.5], [RAND, RAND, RAND + .02, RAND + .02]))


def schwemme(g):
    w = Wand(BECKEN)
    Y = [rand_y(*p) for p in BECKEN]
    # Wände aus Sandsteinquadern, zum Boden hin nass und dunkel
    for i, (a, b) in enumerate(zip(BECKEN, BECKEN[1:])):
        u = Wand([a, b])
        g.rect(u, 0, u.L, -1.22, RAND - .02, 0, ST, age=.66, ash=1.0)
        g.rect(u, 0, u.L, -2.1, -1.22, 0, ST, age=.92, ash=1.0)
        kwand(g, a, b, -2.0, RAND)
    abdeckung(g, BECKEN, Y, [(0, -.03), (.03, -.02), (.035, .10), (.02, .12), (-.42, .12), (-.45, .10), (-.45, -.4)], ST, age=.82, ash=0)
    P = [np.array((x, y + .12, z)) for (x, z), y in zip(BECKEN, Y)]
    # Widderkopf in der Mitte der Westseite unterbricht das Geländer
    a, b = P[4], P[5]
    t = (b - a) / np.linalg.norm(b - a)
    L = np.linalg.norm(b - a)
    gelaender(g, P[:5] + [a + t * (L / 2 - 1.12)], d=-.20, anfang=.34)
    gelaender(g, [b - t * (L / 2 - 1.12)] + P[5:], d=-.20, ende=.34)
    widder(g, Wand([BECKEN[4], BECKEN[5]]), L / 2)
    # Zufahrt fällt ins Wasser
    m = lambda i, j, f: (np.array(BECKEN[i]) * (1 - f) + np.array(BECKEN[j]) * f)
    s0, s1 = [np.array(BECKEN[0]), np.array(BECKEN[1]), m(1, 2, .55), m(1, 2, 1.0)], [np.array(BECKEN[9]), np.array(BECKEN[8]), m(8, 7, .62), m(8, 7, 1.0)]
    h = [-.44, -1.26, -1.58, -1.72]
    flur(g, [(p[0], y, p[1]) for p, y in zip(s0, h)], [(p[0], y, p[1]) for p, y in zip(s1, h)], alt=.48)
    g.poly('Platten', [(x, -1.78, z) for x, z in BECKEN[2:8]], n=(0, 1, 0), age=.9, ash=1.0)
    g.poly('Wasser', [(x, WASSER, z) for x, z in BECKEN[1:9]], n=(0, 1, 0), **N0)
    q = BECKEN[2:8]
    for i in range(1, len(q) - 1):
        a, b, c = q[0], q[i], q[i + 1]
        t3 = [(a[0], -1.78, a[1]), (b[0], -1.78, b[1]), (c[0], -1.78, c[1])]
        g.col += t3 + [t3[0], t3[2], t3[1]]
    tor_becken(g)
    # Plattenkranz bis an das Pflaster des Hofs, verdeckt den Geländesprung
    A = np.array(gehrung_offen(BECKEN, -.44))
    B = np.array(gehrung_offen(BECKEN, -2.75))
    fa, fb = [], []
    for i in range(len(A) - 1):
        n = max(1, int(round(np.hypot(*(B[i + 1] - B[i])) / 1.6)))
        for j in range(n + (i == len(A) - 2)):
            f = j / n
            p, q = A[i] * (1 - f) + A[i + 1] * f, B[i] * (1 - f) + B[i + 1] * f
            fa.append((p[0], rand_y(*p) + .10, p[1]))
            fb.append((q[0], HF(*q) + .02, q[1]))
    flur(g, fa, fb, alt=.45, breit=1.4)


def gehrung_offen(P, d):
    P = np.array(P, float)
    t = np.diff(P, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    n = np.stack([-t[:, 1], t[:, 0]], 1)
    out = []
    for i in range(len(P)):
        a, b = n[max(i - 1, 0)], n[min(i, len(n) - 1)]
        m = (a + b) / (1 + a @ b)
        out.append(P[i] + m * d)
    return out


def widder(g, w, c):
    """gemauerter Block mit Widderkopf als Wasserspeier"""
    y = RAND + .10
    prisma(g, [w.xz(c - 1.1, -.95), w.xz(c + 1.1, -.95), w.xz(c + 1.1, .1), w.xz(c - 1.1, .1)], y - .5, y + .92, age=.88, ash=1.0)
    g.sweep(ST, [(c - 1.10, -.95), (c - 1.10, .10), (c + 1.10, .10), (c + 1.10, -.95)], [(0, y + .92), (.05, y + .94), (.06, y + 1.05), (.03, y + 1.08)], w=w, base=0, age=.95, ash=0)
    g.poly(ST, [(w.xz(a, d)[0], y + 1.08, w.xz(a, d)[1]) for a, d in ((c - 1.13, -.98), (c - 1.13, .13), (c + 1.13, .13), (c + 1.13, -.98))], n=(0, 1, 0), age=.95, ash=0)
    # Kartusche
    g.scheibe(w, c, y + .36, [(.46, .10), (.46, .16), (.40, .19), (.36, .15), (0, .15)], 24, 'Patina', sq=(1.0, 1.15), age=.6, ash=0)
    r = lambda a, h, d: (w.xz(c + a, d)[0], y + h, w.xz(c + a, d)[1])
    # Kopf: Stirn, Nasenrücken, Maul mit Rohr
    g.tube('Patina', [r(0, .62, .14), r(0, .58, .28), r(0, .46, .40), r(0, .30, .47), r(0, .16, .47), r(0, .10, .42)], [.10, .155, .150, .105, .085, .045], 12, age=.5, ash=0)
    for v in (-1, 1):
        H = []
        for i in range(19):                                    # Schneckenhorn
            f = i / 18
            a = math.radians(100 - 430 * f)
            q = .20 * (1 - .68 * f)
            H.append(r(v * (.27 + q * math.cos(a) * .9), .44 + q * math.sin(a), .22 + .16 * f))
        g.tube('Patina', H, [.075 * (1 - .75 * i / 18) + .006 for i in range(19)], 8, age=.45, ash=0)
        g.tube('Patina', [r(v * .14, .50, .26), r(v * .26, .44, .30), r(v * .34, .36, .28)], [.035, .045, .012], 6, age=.5, ash=0)
        g.lathe('Eisen', w.xz(c + v * .085, .435), [(0, y + .425), (.022, y + .435), (.022, y + .455), (0, y + .465)], 8, **N0)
    g.tube('Zink', [r(0, .17, .44), r(0, .165, .60)], .022, 8, **N0)
    g.box(w, c - .62, c + .62, -1.75, y - .5, 0, .07, 'SteinHell', faces='flrt', age=.45, ash=0)


def tor_becken(g):
    """Gittertor der Zufahrt zwischen zwei alten Steinpfeilern"""
    a, b = np.array(BECKEN[0]), np.array(BECKEN[9])
    L = np.hypot(*(b - a))
    t = (b - a) / L
    for p in (a - t * .06, b + t * .06):
        n = np.array([-t[1], t[0]]) * .30
        prisma(g, [tuple(p - t * .27 - n), tuple(p + t * .27 - n), tuple(p + t * .27 + n), tuple(p - t * .27 + n)], -.95, .68, .80, age=.93, ash=0)
    e = np.array([0, 1.0, 0])
    r = lambda f, y: np.array([a[0] + t[0] * f, y, a[1] + t[1] * f])
    st = [.26, 1.42, L / 2 - .02, L / 2 + .02, L - 1.42, L - .26]
    for f in st:
        balken(g, r(f - .022, .13), r(f + .022, .13), .045, 1.15)
    for f0, f1 in ((.26, 1.42), (1.47, L / 2 - .02), (L / 2 + .02, L - 1.47), (L - 1.42, L - .26)):
        for y in (.68, -.34):
            balken(g, r(f0, y), r(f1, y), .036, .024)
        g.grp = 'nah'
        n = max(2, int(round((f1 - f0) / .125)))
        for i in range(1, n):
            p = r(f0 + (f1 - f0) * i / n, 0)
            stab(g, p - e * .34, p + e * .68, .0085, 5)
        g.grp = 'main'
    balken(g, r(L / 2 - .16, .52), r(L / 2 + .16, .52), .07, .20)
    kwand(g, tuple(a), tuple(b), -.6, .7)


def bau():
    g = Geo()
    rampe(g)
    nischenwand(g)
    schwemme(g)
    return g
