"""Heilig-Geist-Kirche Dresden-Blasewitz, Berggartenstraße (Karl Emil Scherz, 1891 bis 1893): Backsteinbau mit Sandsteingliederung,
seitlich vorn stehender Turm mit Wimpergportal, Schiff mit vier Zwerchgiebeln je Langseite, Rosenfenster am Westgiebel, Vieleckchor mit niedrigem Kranz.

Rahmen: Mitte des Grundrisses im Stadtmodell (DESNATPU1000C9VE), +x Straßenseite mit Turm, -z Westgiebel, +z Chor, y über 1,79.
Grundriss aus LoD2, Dachformen aus DOM1, Höhen und Gliederung aus elf gemeinsam gelösten Fotokameras (±0,1 bis 0,2 m am Schiff, ±0,4 m an der Turmspitze).
Nicht belegt: Ziegelflächen und Öffnungen des Zwischenjochs vor dem Chor, Fenster der Straßensakristei, Turmseiten zum Schiff hin, Erdgeschoss der drei hinteren Gartenjoche.
Figuren am Portal (Friedrich Hecht 1893) und die Christusfigur im Westgiebel sind Stellvertreter in Größe, Haltung und Farbe, das Medaillon im Bogenfeld nur Umriss.
"""
import kirchenlib
from kirchenlib import *

INFO = {"file": "blasewitz.glb", "x": 5376.043, "z": 307.221, "y": 1.79, "yaw": 40.99, "teilhoehe": 26.0, "zelle": 80.0, "boden": -.1, "glied": .10,
        "notes": "Heilig-Geist-Kirche Blasewitz: Turm mit Wimpergportal und Uhrgiebeln, vier Zwerchgiebel je Seite, Westrose, Vieleckchor"}
B, S, BO, MO, D, GL, GR, PU = 'ZiegelBlasewitz', 'SandPetri', 'BossenBlasewitz', 'MoosSand', 'Schiefer', 'GlasBlasewitz', 'Gruenspan', 'PutzRose'
UK, PO, KU, KO = -1.2, 1.01, 3.69, 4.05                      # Unterkante im Boden, Sockel, Kaffgesims unten und oben
X0, XS, XG, HB = -.655, 7.36, -8.67, 8.015                   # Firstachse, Straßen- und Gartenwand, halbe Breite
ZW, ZA, ZE, ZH = -20.93, -13.90, 10.85, 13.35                # Westwand, Beginn des breiten Schiffs, dessen Ende, Ende des Zwischenjochs
FI, KI, KY, TV, ZF = 22.72, 2.85, 18.43, 13.16, 17.45        # First, Dachknick (Abstand, Höhe), Kehlen, First der Zwerchdächer
XZ = KI + (KY - ZF) / ((KY - TV) / (HB - KI))                # Abstand, in dem die Zwerchfirste das Hauptdach treffen
TX, TZ, RT = 6.92, -16.87, 2.76                              # Turmachse, halbe Breite des Glockengeschosses
PS, PG = (4.65, -1.49, -7.43), (-13.33, -7.60, -1.30, 4.68)  # Pfeilerachsen Straße und Garten
CS, CG = (7.60, 1.58, -4.46, -10.42), (-10.44, -4.45, 1.69, 7.70)            # Giebelachsen
TU = (8.30, -12.90)                                          # Rundtreppe
W1, H0, HELL, DU = dict(ash=1.0, age=.40), dict(ash=0.0, age=.40), dict(ash=0.0, age=.30), dict(ash=0.0, age=.92)
SAND = dict(ash=0.0, age=.45)
CP = [(-9.97, 13.45), (-10.41, 13.42), (-11.22, 14.31), (-11.30, 16.98), (-10.15, 17.95), (-6.62, 17.97), (-6.30, 18.40), (-3.49, 21.19), (-2.67, 21.56), (1.44, 21.53), (2.34, 21.28), (5.44, 18.22),
      (6.19, 17.92), (9.02, 17.94), (10.37, 16.64), (10.38, 14.18), (9.43, 12.93), (8.85, 12.95)]


def vor(x, z0, d, b=.58):
    """Umriss eines Strebepfeilers vor der Langwand, Laufrichtung wie bei Wand"""
    q = 1 if x > 0 else -1
    P = [(x, z0 + b), (x + d, z0 + b), (x + d, z0 - b), (x, z0 - b)]
    return P if q > 0 else [(x, z0 - b), (x - d, z0 - b), (x - d, z0 + b), (x, z0 + b)]


def ring():
    """Umriss des Erdgeschosses ohne Chor von der Straßenseite über Westen zur Gartenseite; dazu je Kante der Werkstoff"""
    P, M = [(8.85, 12.95), (8.85, 10.36), (XS, 10.36)], [B, BO]
    for z in PS:
        P += vor(XS, z, 1.49)
        M += [B, BO, BO, BO]
    a = [(TU[0] + 2.10 * math.cos(t), TU[1] + 2.10 * math.sin(t)) for t in np.radians(np.linspace(116.6, 0, 9 if not lmlib.GROB else 5))]
    P += a + [(11.3, TZ + 4.02), (11.3, ZW), (5.32, ZW)]
    M += [B] * len(a) + [BO] * 3
    P += [(5.66, -21.37), (4.93, -22.03), (3.83, ZW), (-5.65, ZW), (-6.44, -21.60), (-7.28, -21.08), (-6.42, -20.13), (-6.42, -18.15), (-8.78, -18.15), (-10.09, -17.10), (-10.35, -15.10), (-9.22, ZA - .01), (XG, ZA - .01)]
    M += [BO] * 3 + [B] + [BO] * 3 + [B] * 6
    for z in PG:
        P += vor(XG, z, 1.33)[0 if z > -13 else 1:]
        M += [B, BO, BO, BO] if z > -13 else [BO] * 3
    P += [(XG, 10.29), (-9.97, 10.29), CP[0]]
    M += [B, BO, B]
    return P, M


def fuge(g, mat, pts, aus, **k):
    """ebenes Vieleck, Normale zur Seite aus gewandt"""
    P = np.array(pts, float)
    n = sum(np.cross(P[i], P[(i + 1) % len(P)]) for i in range(len(P)))
    n = n / max(1e-9, np.linalg.norm(n))
    g.poly(mat, pts, n=n if n @ np.array(aus, float) >= 0 else -n, **k)


def prisma(g, w, s, b0, d0, y0, b1, d1, y1, mat, **k):
    """Pfeilerstück vor der Wand: unten halbe Breite b0 und Vorsprung d0, oben b1 und d1"""
    n, t = w.at(np.array([s]))[1][0], w.t[0]
    p = lambda a, y, d: punkt(w, a, y, d)
    fuge(g, mat, [p(s - b0, y0, d0), p(s + b0, y0, d0), p(s + b1, y1, d1), p(s - b1, y1, d1)], (n[0], .01, n[1]), **k)
    for q in (-1, 1):
        fuge(g, mat, [p(s + q * b0, y0, 0), p(s + q * b0, y0, d0), p(s + q * b1, y1, d1), p(s + q * b1, y1, 0)], (t[0] * q, .01, t[1] * q), **k)


def block(g, w, s0, s1, y0, y1, d0, d1, mat, **k):
    """freistehender Quader mit Rückseite"""
    g.box(w, s0, s1, y0, y1, d0, d1, mat, faces='flrtb' if not lmlib.GROB else 'flrt', **k)
    if not lmlib.FLACH:
        v = Wand([w.xz(s1, d0), w.xz(s0, d0)])
        g.rect(v, 0, v.L, y0, y1, 0, mat, **k)


def absatz(g, mat, A, ya, E, ye, **k):
    """Schräge zwischen zwei Umrissen gleicher Punktzahl, Normalen vom Baukörper weg"""
    for i in range(len(A)):
        j = (i + 1) % len(A)
        q = [p for p in ((A[i][0], ya, A[i][1]), (A[j][0], ya, A[j][1]), (E[j][0], ye, E[j][1]), (E[i][0], ye, E[i][1]))]
        q = [p for n, p in enumerate(q) if math.dist(p, q[n - 1]) > 1e-4]
        t = np.subtract(A[j], A[i]) + np.subtract(E[j], E[i])
        if len(q) > 2:
            fuge(g, mat, q, (-t[1], .02, t[0]), **k)


def band(g, pfad, y, h=.16, vorn=.018, mat=S, w=None, **k):
    g.sweep(mat, pfad, [(0, y), (vorn, y), (vorn, y + h), (0, y + h)], w=w, caps=True, **(k or DU))


def schuppen(g, w, s, b, d0, y0, d1, y1, n=5, mat=MO, **k):
    """Wasserschlag eines Pfeilers aus übereinanderliegenden Steinplatten"""
    k = k or DU
    if lmlib.GROB:
        prisma(g, w, s, b, d0, y0, b, d1, y1, mat, **k)
        return
    for i in range(n):
        a, e = d0 + (d1 - d0) * i / n, d0 + (d1 - d0) * (i + 1) / n
        u, o = y0 + (y1 - y0) * i / n, y0 + (y1 - y0) * (i + 1) / n
        prisma(g, w, s, b + .03, a + .06, u, b + .03, a + .055, u + .07, mat, **k)
        prisma(g, w, s, b + .03, a + .055, u + .07, b, e, o, mat, **k)
        fuge(g, mat, [punkt(w, s + q * (b + .03), u, d) for q, d in ((-1, 0), (1, 0), (1, a + .06), (-1, a + .06))], (0, -1, 0), **k)


def krabbe(g, c, y, r, mat=S, **k):
    """Knolle aus wenigen Flächen für Krabben und Kapitelle"""
    g.lathe(mat, c, [(r * .5, y - r), (r, y - r * .1), (r * .6, y + r * .75), (0, y + r)], 5, **dict(dict(ash=0, age=.95), **k))


def speier(g, c, a, y, l=1.25, r0=0.0, mat=S):
    """Wasserspeier: liegender Tierleib mit Kopf und kleinen Schwingen, Richtung a in Grad"""
    if lmlib.GROB > .2:
        return
    o = np.array([math.cos(math.radians(a)), math.sin(math.radians(a))])
    q = np.array([-o[1], o[0]])
    P = lambda r, h, s=0.0: (c[0] + o[0] * (r0 + r) + q[0] * s, y + h, c[1] + o[1] * (r0 + r) + q[1] * s)
    g.tube(mat, [P(-.25, -.05), P(.35 * l, 0), P(.75 * l, .05), P(.88 * l, .10), P(l, .05), P(l * 1.08, .0), P(l * 1.09, .0)], [.17, .15, .11, .13, .12, .05, .002], 6 if not lmlib.GROB else 4, **DU)
    if lmlib.GROB:
        return
    for s in (-1, 1):
        o_ = [P(.40 * l, .34, s * .20), P(.12, .30, s * .22)]                # Schwinge als Keil: Außen- und Innenseite
        fuge(g, mat, [P(.10, .02, s * .13), P(.62 * l, .04, s * .11)] + o_, (q[0] * s, .1, q[1] * s), **DU)
        fuge(g, mat, [P(.10, .12, s * .03), P(.62 * l, .10, s * .03)] + o_, (-q[0] * s, .1, -q[1] * s), **DU)
        fuge(g, mat, [P(.62 * l, .04, s * .11), P(.62 * l, .10, s * .03), o_[0]], (o[0], .3, o[1]), **DU)
        fuge(g, mat, [P(.10, .02, s * .13), P(.10, .12, s * .03), o_[1]], (-o[0], .1, -o[1]), **DU)


def fallrohr(g, w, s, y0, y1, d=.10):
    if not lmlib.GROB:
        g.tube('Eisen', [punkt(w, s, y1, d), punkt(w, s, y0, d)], .055, 6, age=0, ash=0)


def rauten(g, w, s0, s1):
    """heller Fries unter dem Kaffgesims: Rautenreihe über glattem Schriftband"""
    g.rect(w, s0, s1, 3.30, KU, .012, S, **HELL)
    if lmlib.GROB:
        return
    gr, g.grp = g.grp, 'nah'
    n = max(1, int(round((s1 - s0) / .21)))
    b = (s1 - s0) / n
    N = w.n[0]
    for i in range(n):
        s = s0 + (i + .5) * b
        g.poly(S, [punkt(w, s + u * b * .40, 3.60 + v * .062, .016) for u, v in ((-1, 0), (0, -1), (1, 0), (0, 1))], n=(N[0], 0, N[1]), ash=0, age=.82)
    g.sweep(S, [(s0, 0), (s1, 0)], [(.012, 3.50), (.03, 3.505), (.03, 3.525), (.012, 3.53)], w=w, **SAND)
    g.grp = gr


def zwilling(g, w, s, y0, y1, br=.44, luft=.16, rand=.20, rund=False, dep=.28, n=2, sprossen=4):
    """n schmale Lichter in bündigem Sandsteinrahmen; liefert die Öffnung für die Ziegelwand"""
    W = n * br + (n - 1) * luft
    o = Op(s, W + 2 * rand, y0 - .14, y1 + .20)
    L = [Op(s + (i - (n - 1) / 2) * (br + luft), br, y0, y1 - (br / 2 if rund else 0), 'arch' if rund else 'rect', n=8) for i in range(n)]
    if rund and not lmlib.FLACH:                              # jeder Bogen mit eigenem Rahmen, Pfosten als Säulchen
        for i, l in enumerate(L):
            v = .02 + .004 * i
            g.fenster(w, l, dep=dep, mat=S, glas=GL, holz=None if lmlib.GROB else 'Eisen', cols=2, rows=sprossen, rahmen=.02, bar=.018, frame=[(rand, 0), (rand, v), (.03, v), (0, -.01)], **HELL)
        if not lmlib.GROB and n > 1:
            g.lathe(S, w.xz(s, -.02), [(luft * .62, y0), (luft * .62, y0 + .12), (luft * .42, y0 + .18), (luft * .42, L[0].y1 - .14), (luft * .7, L[0].y1)], 8, **HELL)
        g.box(w, o.a, o.b, y0 - .14, y0, 0, .05, S, faces='flrtb', **HELL)
        return L
    for l in L:
        g.fenster(w, l, dep=dep, mat=S, glas=GL, holz=None if lmlib.GROB else 'Eisen', cols=2, rows=sprossen, rahmen=.02, bar=.018, **HELL)
    if lmlib.FLACH:
        g.rect(w, o.a, o.b, o.y0, o.y1, .04, S, **HELL)
        o.flach = True
        return [o]
    g.panel(w, o.a, o.b, o.y0, o.y1, L, 0, S, **HELL)
    return [o]


# ---------------------------------------------------------------- Erdgeschoss
def erdgeschoss(g):
    P, M = ring()
    i = P.index((11.3, TZ + 4.02))
    links, rechts = P[:i + 1] + [(11.3, TZ + 3.30)], [(11.3, TZ - 3.30)] + P[i + 1:]      # der Portalbau dazwischen steht für sich
    g.sweep(BO, rechts + CP[1:-1] + links, [(.15, UK), (.15, .84), (.02, PO), (0, PO)], ash=.6, age=.93, uvy=True)
    n = 0
    for (a, b), m in zip(zip(P[:-1], P[1:]), M):
        w = Wand([a, b])
        if w.L < .02:
            continue
        ops = []
        if a == P[i]:
            for s0, s1 in ((0, .72), (w.L - .76, w.L)):
                g.rect(w, s0, s1, PO, KU, 0, m, ash=1.0, age=.42)
            continue
        if m == B and a == (3.83, ZW):                       # Westwand: zwei Doppelfenster, Portal davor
            for x in (2.42, -3.70):
                ops.extend(zwilling(g, w, 3.83 - x, 1.22, 3.02, .50, .17, .16))
        if a == (XG, PG[0] + .58):
            ops.extend(zwilling(g, w, w.L / 2, 1.45, 3.05, .40, .13, .14, rund=True, sprossen=5))
        if a == (XS, PS[2] - .58):                           # Straßenseite neben der Rundtreppe
            ops.extend(zwilling(g, w, 1.35, 1.45, 3.05, .40, .13, .14, rund=True, sprossen=5))
        if a in ((-8.78, -18.15), (-10.09, -17.10)):
            ops.extend(zwilling(g, w, w.L / 2, 1.30, 2.15, .24, 0, .12, n=1))
        if m == B and w.L > .7 and a[1] < 10.4 and a[1] > -30:
            rauten(g, w, 0, w.L)
        g.panel(w, 0, w.L, PO, KU, ops, 0, m, **(W1 if m == B else dict(ash=1.0, age=.42)))
        if a == (-6.42, -18.15):                             # Tür des Achteckanbaus mit Bogenfeld und Stufen
            s = 1.12
            g.box(w, s - .72, s + .72, PO - .1, 3.36, 0, .06, S, faces='flrt', **HELL)
            g.rect(w, s - .42, s + .42, .62, 2.55, .075, 'TuerDunkel', age=0, ash=0)
            reif(g, w, s, 2.68, .50, .07, .05, S, 12, 0, 180, **HELL)
            for i in range(4):
                g.box(w, s - .62, s + .62, UK if i == 3 else .3 - .18 * i, .62 - .18 * i, .06 if i == 0 else .30 + .28 * i, .58 + .28 * i, MO, faces='flrt', ash=0, age=.6)
    # Kaffgesims mit steilem Wasserschlag um Schiff, Pfeiler, Turm und Anbau
    for p in (links[1:], rechts[:-1]):
        g.sweep(MO, p, [(0, KU - .03), (.05, KU), (.07, KU + .06), (.15, KU + .10), (.15, KU + .19), (0, KO)], caps=True, ash=0, age=.80)
    if not lmlib.GROB:
        w = Wand([(XS, 4.07), (XS, -.91)])
        schrift(g, w, w.L / 2, 3.34, .115, 'WIR PREISEN SELIG DIE ERDULDET HABEN', 'LadenBraun', d=.018)


# ---------------------------------------------------------------- Langseiten
def langpfeiler(g, x, z, d0, oben=True):
    q = 1 if x > 0 else -1
    w = Wand([(x, z + 3 * q), (x, z - 3 * q)])
    s = 3.0
    prisma(g, w, s, .58, d0, KO - .02, .50, .97, KO + .50, MO, ash=0, age=.8)
    f = lambda y: .97 + (.64 - .97) * (y - 4.5) / (9.88 - 4.5)
    Y = [4.52] + [t for y in (5.60, 6.70, 7.82, 8.90) for t in (y, y + .17)] + [9.88]
    for i, (a, b) in enumerate(zip(Y[:-1], Y[1:])):
        v = .015 if i % 2 else 0
        prisma(g, w, s, .50 + v, f(a) + v, a, .50 + v, f(b) + v, b, S if i % 2 else B, **(DU if i % 2 else W1))
    schuppen(g, w, s, .50, .64, 9.88, .28, 11.30, 6)
    # Aufsatz vor der Dachkehle: Block mit Säulchen, Wasserspeier
    g.box(w, s - .30, s + .30, 10.60, TV - .06, 0, .24, S, faces='flrt', **DU)
    g.box(w, s - .36, s + .36, 12.02, 12.20, 0, .52, S, faces='flrtb', **DU)
    g.box(w, s - .36, s + .36, 12.62, TV + .10, 0, .46, S, faces='flrtb', **DU)
    c = w.xz(s, .38)
    if not lmlib.GROB:
        g.lathe(S, c, [(.10, 10.92), (.15, 10.96), (.15, 11.06), (.10, 11.12), (.10, 11.42), (.13, 11.46), (.13, 11.52), (.10, 11.56), (.10, 11.82), (.17, 12.02)], 10, **SAND)
    speier(g, w.xz(s, .30), 0 if q > 0 else 180, 12.38, 1.15)
    for e in (-1, 1):
        fallrohr(g, w, s + e * .67, PO + .1, 12.3)


def rosenfeld(g, w, c, y, d):
    """vermauerte Rose: Steinring mit sieben Pässen und sieben kleinen Löchern, Grund verputzt"""
    R = 1.76
    o = Op(c, 3.0, y - 1.5, y + 1.5, 'oval', n=28)
    if lmlib.FLACH:
        g.scheibe(w, c, y, [(R, d + .06), (R, d + .09), (1.5, d + .09), (1.45, d + .07), (0, d + .071)], 14, S, **HELL)
        return o
    g.scheibe(w, c, y, [(R + .08, d), (R + .08, d + .05), (R, d + .10), (R - .08, d + .10), (R - .14, d + .03), (R - .20, d + .03), (R - .24, d - .02)], 36 if not lmlib.GROB else 16, S, **HELL)
    g.scheibe(w, c, y, [(R - .22, d - .02), (0, d - .019)], 28 if not lmlib.GROB else 16, PU, age=.35, ash=0)
    if lmlib.GROB:
        return o
    gr, g.grp = g.grp, 'nah'
    for i in range(7):
        a = 90 + 360 * i / 7
        t = math.radians(a)
        reif(g, w, c + .90 * math.cos(t), y + .90 * math.sin(t), .425, d + .0, .05, S, 9, a - 94, a + 94, 4, **HELL)
        t = math.radians(a + 180 / 7)
        g.scheibe(w, c + 1.29 * math.cos(t), y + 1.29 * math.sin(t), [(.145, d - .02), (.145, d + .02), (.10, d + .02), (.09, d - .012), (0, d - .011)], 10, S, ash=0, age=.45)
        g.scheibe(w, c + 1.29 * math.cos(t), y + 1.29 * math.sin(t), [(.095, d - .008), (0, d - .0079)], 10, 'TuerDunkel', age=0, ash=0)
    g.grp = gr
    return o


def jochfenster(g, w, c):
    """Spitzbogennische des Jochs: Rose über vier Bahnen auf steilem Wasserschlag; liefert die Öffnung für die Ziegelwand"""
    o = Spitz(c, 4.16, KO, 10.10, .655, n=20)
    t, yr = .34, 10.94
    i = Spitz(c, 4.16 + .68, KO, 10.10, (o.q * o.w + .34) / (4.16 + .68), n=22)
    if lmlib.FLACH:
        s = i.ss()
        g.between(w, s, i.lo(s) * 0 + 4.9, i.hi(s), .03, S, **HELL)
        s = o.ss()
        g.between(w, s, o.lo(s) * 0 + 4.95, o.hi(s), .06, B, **W1)
        rosenfeld(g, w, c, yr, 0)
        g.rect(w, c - 1.9, c + 1.9, 4.95, 8.9, .09, GL, age=0, ash=0)
        for q in (-1, 0, 1):
            g.rect(w, c + q * .98 - .09, c + q * .98 + .09, 4.95, 8.9, .11, S, **HELL)
        o.flach = True
        return o
    # Gewände bündig in der Wand, mit Quadern verzahnt, Laibung zweimal gestuft
    g.sweep(S, o.contour(w.ds), [(.34, 0), (.34, .03), (.05, .03), (0, -.02), (0, -.16), (-.06, -.18), (-.06, -t)], w=w, plane='v', caps=False, **HELL)
    if not lmlib.GROB:
        gr, g.grp = g.grp, 'nah'
        for q in (-1, 1):
            for j in range(8):
                e = sorted((c + q * (o.w / 2 + .33), c + q * (o.w / 2 + .33 + .17)))
                g.box(w, *e, 5.0 + .64 * j, 5.0 + .64 * j + .32, 0, .03, S, faces='flrtb', **HELL)
            e = sorted((c + q * (o.w / 2 - .02), c + q * (o.w / 2 + .10)))
            g.box(w, *e, 9.62, 9.92, -.05, .10, S, c=.03, faces='flrtb', **SAND)
            g.box(w, *e, 5.15, 5.40, -.05, .08, S, c=.03, faces='flrtb', **SAND)
        g.grp = gr
    # Wasserschlag in der Nische, zwei Bahnen
    a, b = c - o.w / 2, c + o.w / 2
    g.sweep(MO, [(a, 0), (b, 0)], [(.02, KO - .02), (-.02, KO + .22), (-.14, KO + .40), (-.11, KO + .42), (-t, 4.92)], w=w, ash=0, age=.72)
    # Rückwand: Ziegelzwickel um Rose und Bahnen
    s = o.ss(w.ds)
    ro = Op(c, 3.52, yr - 1.76, yr + 1.76, 'oval', n=24)
    L = [Op(c + (j - 1.5) * .985, .80, 5.06, 8.56, 'arch', n=8) for j in range(4)]
    P = [(float(x), float(y)) for x, y in zip(s, np.interp(s, s, o.hi(s)))]
    giebelwand(g, w, P, 9.20, [ro], -t, B, **W1)
    rosenfeld(g, w, c, yr, -t)
    g.panel(w, a, b, 4.90, 9.08, L, -t + .02, S, **HELL)
    g.box(w, a, b, 9.08, 9.20, -t, -t + .10, S, faces='ftb', **SAND)
    for l in L:
        g.fenster(w, l, dep=.26, d=-t + .02, mat=S, glas=GL, holz=None if lmlib.GROB else 'Eisen', cols=3, rows=10, rahmen=.02, bar=.014, frame=[(.05, 0), (.03, .035)], **HELL)
    if not lmlib.GROB:
        gr, g.grp = g.grp, 'nah'
        for j in range(5):
            x = c + (j - 2) * .985
            if j in (0, 4):
                x += .05 if j == 0 else -.05
            else:
                g.lathe(S, (x, -t + .04), [(.085, 5.0), (.085, 5.16), (.06, 5.22), (.06, 8.42), (.085, 8.48), (.09, 8.56)], 8, w=w, **HELL)
            g.scheibe(w, x, 8.90, [(.115, -t + .02), (.115, -t + .05), (.07, -t + .07), (0, -t + .04)], 6, S, ash=0, age=.45)
        g.grp = gr
    return o


def zwerchgiebel(g, w, c, v0, v1, fenster=True, y0=KU):
    """Joch von Pfeiler zu Pfeiler samt Giebel; v0 und v1 Kehlen auf der Wandlänge"""
    P = [(v0, TV), (c, ZF - .02), (v1, TV)]
    ops = [jochfenster(g, w, c)] if fenster else []
    sl = Op(c, .17, 14.20, 15.62)
    if lmlib.FLACH:
        g.rect(w, sl.a, sl.b, sl.y0, sl.y1, .04, GL, age=0, ash=0)
    else:
        g.fenster(w, sl, dep=.25, mat=S, glas=GL, holz=None, frame=[(.12, 0), (.12, .015), (0, .015)], **SAND)
        ops.append(sl)
    giebelwand(g, w, P, y0, ops, 0, B, **W1)
    # Steinschichten: durchlaufend in Höhe der Kehlen, darunter seitlich des Bogens
    k = (ZF - TV) / (c - v0)
    a, b = v0 + .32 / k, v1 - .32 / k
    band(g, [(a, 0), (b, 0)], 13.42, .20, w=w, ash=0, age=.62)
    for e0, e1 in ((v0 + .5, c - 2.46), (c + 2.46, v1 - .5)):
        if e1 - e0 > .1:
            for y in (8.90,):
                band(g, [(e0, 0), (e1, 0)], y, .16, w=w, ash=0, age=.55)
    giebelkante(g, w, P, .30, .14, .34, S, age=.92)
    # Aufsatz auf der Giebelspitze
    for h, y, z, d in ((.27, ZF - .25, ZF + .28, .17), (.20, ZF + .28, ZF + .78, .10), (.26, ZF + .78, ZF + 1.05, .16)):
        block(g, w, c - h, c + h, y, z, -.38, d, S, **DU)
    if not lmlib.GROB:
        gr, g.grp = g.grp, 'nah'
        for q in (-1, 1):
            for t in (.18, .40, .62, .84):                   # Krabben
                x = c + q * (c - v0) * t
                krabbe(g, w.xz(x, .02), ZF - .02 - (ZF - TV) * t + .22, .10)
        g.grp = gr


def langseiten(g):
    vs = (10.62,) + PS + (-13.33,)
    w = Wand([(XS, vs[0]), (XS, vs[-1])])
    for c, a, b in zip(CS, vs[:-1], vs[1:]):
        zwerchgiebel(g, w, vs[0] - c, vs[0] - a, vs[0] - b)
    vg = PG + (ZE - .05,)
    w = Wand([(XG, vg[0]), (XG, vg[-1])])
    for c, a, b in zip(CG, vg[:-1], vg[1:]):
        zwerchgiebel(g, w, c - vg[0], a - vg[0], b - vg[0])
    for z in PS + (ZE,):
        langpfeiler(g, XS, z, 1.49)
    for z in PG + (ZE,):
        langpfeiler(g, XG, z, 1.33)
    v = Wand([(XG, ZA), (XG, PG[0])])
    g.rect(v, 0, v.L, KU, TV, 0, B, **W1)
    v = Wand([(XS, vs[-1]), (XS, ZA)])                       # kurzes Wandstück zwischen letztem Giebel und Turm
    g.rect(v, 0, v.L, KU, TV, 0, B, **W1)


# ---------------------------------------------------------------- Westgiebel
def westgiebel(g):
    w = Wand([(5.32, ZW), (-6.42, ZW)])
    m = 5.95
    st = 1.425
    P = [(0, FI - .05 - st * m), (m, FI - .05), (w.L, FI - .05 - st * (w.L - m))]
    o = Spitz(m, 6.40, 6.66, 10.02, .672, n=26)
    t = .50
    og, ug = Op(m, 6.40, 15.86, 17.72), Op(m, 6.40, 5.08, 6.46)
    if lmlib.FLACH:
        giebelwand(g, w, P, KU, (), 0, B, **W1)
        a = Spitz(m, 7.6, 6.66, 10.02, (o.q * o.w + .6) / 7.6, n=12)
        s = a.ss()
        g.between(w, s, a.lo(s), a.hi(s), .04, S, **HELL)
        s = o.ss()
        g.between(w, s, o.lo(s), o.hi(s), .07, B, **W1)
        g.scheibe(w, m, 9.93, [(3.1, .10), (2.62, .11), (0, .111)], 16, S, **HELL)
        g.scheibe(w, m, 9.93, [(2.60, .14), (0, .141)], 14, 'GlasMilch', age=0, ash=0)
        for i in range(12):
            r = math.radians(30 * i + 15)
            g.tube(S, [punkt(w, m + q * math.cos(r), 9.93 + q * math.sin(r), .16) for q in (.4, 2.6)], .09, 4, **HELL)
        g.rect(w, og.a, og.b, 15.70, 17.94, .05, S, ash=0, age=.8)
        g.rect(w, ug.a, ug.b, 5.0, 6.62, .05, S, **HELL)
        for q in range(-4, 5):
            if q:
                g.rect(w, m + q * .64 - .1, m + q * .64 + .1, 5.2, 6.0, .08, GL, age=0, ash=0)
    else:
        giebelwand(g, w, P, KU, [ug, o, og], 0, B, **W1)
        r = o.q * o.w
        # Bogen: äußere Hohlkehle, Rundstab, innere Kante
        g.sweep(S, o.contour(w.ds), [(.62, 0), (.62, .06), (.50, .12), (.42, .05), (.30, .05), (.22, .11), (.12, .09), (.04, -.04), (0, -.10), (0, -.26), (-.10, -.30), (-.10, -t)], w=w, plane='v', **HELL)
        s = o.ss(w.ds)
        ro = Op(m, 6.16, 9.93 - 3.08, 9.93 + 3.08, 'oval', n=40)
        giebelwand(g, w, [(float(x), float(y)) for x, y in zip(s, o.hi(s))], o.y0, [ro], -t, B, **W1)
        westrose(g, w, m, 9.93, -t)
        for q in (-1, 1):                                    # Säulenpaare unter dem Bogenanfang
            for x, d in ((3.30, .05), (3.66, .14)):
                c = w.xz(m + q * x, d)
                g.lathe(S, c, [(.17, 6.68), (.17, 6.80), (.115, 6.90), (.115, 8.25), (.15, 8.29), (.15, 8.37), (.115, 8.41), (.115, 9.62)] if not lmlib.GROB else [(.13, 6.68), (.13, 9.62)], 10, **HELL)
                if not lmlib.GROB:
                    g.lathe(S, c, [(.115, 9.60), (.14, 9.70), (.21, 9.84), (.18, 9.90), (.24, 9.92), (.24, 10.04), (0, 10.04)], 8, 22.5, 382.5, **SAND)
        blendgalerie(g, w, m, 6.40, 5.0, 6.62, 10, HELL)
        blendgalerie(g, w, m, 6.40, 15.70, 17.94, 8, DU, mitte=1.0)
    g.sweep(S, [(m - 3.55, 0), (m + 3.55, 0)], [(0, 6.56), (.08, 6.60), (.14, 6.66), (.14, 6.74), (0, 6.80)], w=w, caps=True, **SAND)
    g.sweep(MO, [(m - 3.62, 0), (m + 3.62, 0)], [(.02, KO - .02), (.10, KO + .1), (.06, KO + .30), (.02, 5.02), (0, 5.02)], w=w, caps=True, ash=0, age=.8)
    # dunkle Rahmung: Gesims unter der oberen Galerie, senkrecht herab, waagerecht zur Ecke
    for q in (-1, 1):
        L = [(m + q * 3.38, 15.62), (m + q * 3.38, 13.55), (m + q * 5.86, 13.55)]
        g.sweep(S, L if q > 0 else L[::-1], [(.09, 0), (.09, .10), (-.03, .14), (-.09, .05), (-.09, 0)], w=w, plane='v', caps=True, **DU)
        for y in (6.50, 8.62, 11.2):
            e = sorted((m + q * 3.95, m + q * 5.2))
            band(g, [(e[0], 0), (e[1], 0)], y, .17, w=w, ash=0, age=.7)
    g.sweep(S, [(m - 3.5, 0), (m + 3.5, 0)], [(0, 15.52), (.10, 15.58), (.16, 15.66), (.16, 15.74), (0, 15.78)], w=w, caps=True, **DU)
    g.sweep(S, [(m - 3.2, 0), (m + 3.2, 0)], [(0, 17.90), (.07, 17.93), (.07, 18.03), (0, 18.08)], w=w, caps=True, **DU)
    for s, y in ((m - 1.55, 18.88), (m + 1.55, 18.88), (m, 21.10)):
        g.box(w, s - .40, s + .40, y - .40, y + .40, 0, .04, S, faces='flrtb', **DU)
        if not lmlib.GROB:
            for a in range(4):
                reif(g, w, s + .13 * math.cos(math.radians(90 * a)), y + .13 * math.sin(math.radians(90 * a)), .13, .045, .03, S, 8, 90 * a - 110, 90 * a + 110, 4, ash=0, age=.5)
            g.scheibe(w, s, y, [(.20, .043), (0, .044)], 8, 'TuerDunkel', age=0, ash=0)
    # Giebelabdeckung mit Aufsatz und Schulterstücken
    giebelkante(g, w, [(-.10, P[0][1] - .14), P[1], (w.L + .10, P[2][1] - .14)], .42, .20, .45, S, age=.92)
    for h, y, z, d in ((.52, FI - .30, FI + .55, .24), (.40, FI + .55, FI + 1.10, .16), (.48, FI + 1.10, FI + 1.48, .24)):
        block(g, w, m - h, m + h, y, z, -.52, d, S, **DU)
    for s in (0, w.L):
        g.box(w, s - .34, s + .34, P[0][1] - .75, P[0][1] + .12, -.4, .26, S, faces='flrtb', **DU)
    if not lmlib.GROB:
        # Christusfigur unter dem Baldachin
        g.sweep(S, [(m - .34, 0), (m - .34, .42), (m + .34, .42), (m + .34, 0)], [(-.30, 14.02), (-.12, 14.25), (-.10, 14.50), (.04, 14.66), (.04, 14.80), (-.34, 14.80)], w=w, **SAND)
        x, z = w.xz(m, .30)
        g.fig('ki_segnender', x, 14.80, z, w.yaw(m), 2.70, S)
        for q in (-1, 1):
            g.lathe(S, w.xz(m + q * .46, .40), [(.09, 16.9), (.06, 17.05), (.06, 17.7), (.10, 17.85)], 8, **DU)
            g.box(w, m + q * .46 - .10, m + q * .46 + .10, 16.75, 16.92, 0, .50, S, faces='flrtb', **DU)
        v = Wand([w.xz(m - .62, .56), w.xz(m + .62, .56)])
        u = Spitz(.62, .84, 17.80, 17.85, .62, n=8)
        G = [(0, 18.10), (.62, 19.28), (1.24, 18.10)]
        giebelwand(g, v, G, 17.80, [u], 0, S, **DU)
        g.sweep(S, u.contour(), [(0, 0), (0, -.5)], w=v, plane='v', **DU)
        giebelkante(g, v, G, .14, .06, .56, S, age=.95)
        for q in (0, 1):
            a, b = (0, .62) if q == 0 else (.62, 1.24)
            g.dach(S, [punkt(v, a, G[q][1], 0), punkt(v, b, G[q + 1][1], 0), punkt(v, b, G[q + 1][1], -.56), punkt(v, a, G[q][1], -.56)], **DU)
            y = [punkt(v, 0 if q == 0 else 1.24, h, d) for h, d in ((17.8, 0), (18.1, 0), (18.1, -.56), (17.8, -.56))]
            fuge(g, S, y, (w.t[0][0] * (2 * q - 1), 0, w.t[0][1] * (2 * q - 1)), **DU)
        fuge(g, S, [punkt(v, s, 17.8, d) for s, d in ((0, 0), (.2, 0), (.2, -.56), (0, -.56))], (0, -1, 0), **DU)
        fuge(g, S, [punkt(v, s, 17.8, d) for s, d in ((1.04, 0), (1.24, 0), (1.24, -.56), (1.04, -.56))], (0, -1, 0), **DU)
        kreuzblume(g, w.xz(m, .5), 19.3, .8, .22, S)
    # Eckpfeiler schräg
    for a, b in (((5.66, -21.37), (4.93, -22.03)), ((-6.44, -21.60), (-7.28, -21.08))):
        a, b = np.array(a), np.array(b)
        t = (b - a) / np.linalg.norm(b - a)
        n = np.array([-t[1], t[0]]) if (np.array([-t[1], t[0]]) @ np.array([0, -1.0])) > 0 else np.array([t[1], -t[0]])
        c = (a + b) / 2 - n * 1.25
        v = Wand([tuple(c - t * 2), tuple(c + t * 2)])
        prisma(g, v, 2, .49, 1.25, KO - .02, .46, .98, KO + .50, MO, ash=0, age=.8)
        f = lambda y: .98 - .26 * (y - 4.6) / 5.8
        Y = [4.52] + [q for y in (5.45, 6.50, 7.56, 8.62, 9.68) for q in (y, y + .17)] + [10.45]
        for i, (y0, y1) in enumerate(zip(Y[:-1], Y[1:])):
            q = .015 if i % 2 else 0
            prisma(g, v, 2, .46 + q, f(y0) + q, y0, .46 + q, f(y1) + q, y1, S if i % 2 else B, **(DU if i % 2 else W1))
        schuppen(g, v, 2, .46, .72, 10.45, .05, 11.75, 6)


def westrose(g, w, c, y, d):
    """Rose mit zwölf Rundfenstern, zwölf Speichenfeldern und Nabe; Steinplatte mit ausgeschnittenen Öffnungen"""
    k = HELL
    g.scheibe(w, c, y, [(3.12, d), (3.12, d + .08), (3.02, d + .16), (2.90, d + .16), (2.82, d + .06), (2.74, d + .06), (2.70, d - .02)], 48 if not lmlib.GROB else 20, S, **k)
    g.scheibe(w, c, y, [(2.72, d - .12), (0, d - .119)], 40 if not lmlib.GROB else 20, 'GlasMilch', age=0, ash=0)
    P = lambda r, a: (c + r * math.cos(math.radians(a)), y + r * math.sin(math.radians(a)))
    n1 = 16 if not lmlib.GROB else 8
    N = w.n[0]
    for i in range(12):
        a = 90 + 30 * i
        x, h = P(2.15, a)
        g.scheibe(w, x, h, [(.575, d - .11), (.575, d + .02), (.52, d + .06), (.46, d + .02), (.44, d - .11)], n1, S, **k)
        if lmlib.GROB:
            g.tube(S, [punkt(w, *P(r, a + 15), d - .02) for r in (.4, 1.62)], .09, 4, **k)
            continue
        # Speiche mit Kapitell zwischen den Feldern, Kleeblattbogen zum Kranz
        g.tube(S, [punkt(w, *P(r, a + 15), d + .0) for r in (.50, .60, 1.28, 1.36, 1.48)], [.085, .055, .055, .09, .10], 6, **k)
        for q in (-1, 1):
            g.tube(S, [punkt(w, *P(r, a + q * u), d - .02) for r, u in ((1.44, 14), (1.56, 11.5), (1.64, 7.0), (1.62, 3.0), (1.70, 0))], .05, 5, **k)
        # Zwickel zwischen Rundfenstern und Kranz, mit kleinem Loch
        pts = [P(2.72, a + u) for u in (7, 11, 15, 19, 23)] + [P(2.42, a + 20.0), P(2.15 * .966, a + 15), P(2.42, a + 10.0)]
        g.poly(S, [punkt(w, s, h, d + .0) for s, h in pts], n=(N[0], 0, N[1]), **k)
        g.scheibe(w, *P(2.60, a + 15), [(.13, d + .0), (.13, d + .04), (.085, d + .04), (.08, d + .002), (0, d + .003)], 8, S, ash=0, age=.4)
        g.scheibe(w, *P(2.60, a + 15), [(.08, d + .006), (0, d + .0061)], 8, 'TuerDunkel', age=0, ash=0)
        pts = [P(1.72, a + 15 + u) for u in (-14, -9)] + [P(1.58, a + 15), P(1.72, a + 24), P(1.72, a + 29), P(2.10, a + 15.8), P(2.10, a + 14.2)]
        g.poly(S, [punkt(w, s, h, d - .03) for s, h in pts], n=(N[0], 0, N[1]), **k)
    g.scheibe(w, c, y, [(.54, d - .11), (.54, d + .03), (.47, d + .07), (.36, d + .03), (.33, d - .11)], 18 if not lmlib.GROB else 8, S, **k)
    if not lmlib.GROB:                                       # Bleistege
        gr, g.grp = g.grp, 'nah'
        for i in range(12):
            x, h = P(2.15, 90 + 30 * i)
            for e in (-.15, .15):
                for t in ((0, 1), (1, 0)):
                    g.tube('Eisen', [punkt(w, x + e * t[0] + q * .41 * t[1], h + e * t[1] + q * .41 * t[0], d - .10) for q in (-1, 1)], .012, 3, age=0, ash=0)
        g.grp = gr


def blendgalerie(g, w, m, br, y0, y1, n, k, mitte=0.0, dep=.34):
    """Blendbögen auf Säulchen vor einer Rücklage mit schmalen Lichtern; mitte = halbe Breite, die eine Figur verdeckt"""
    a, b = m - br / 2, m + br / 2
    t = br / n
    ks = y1 - .10 - t * .62
    ops = [Op(a + (i + .5) * t, t - .20, y0 + .22, ks, 'arch', n=6) for i in range(n)]
    g.panel(w, a, b, y0, y1, ops, .03, S, **k)
    g.sweep(S, [(a, 0), (b, 0)], [(0, y0 + .08), (0, y0 + .081)], w=w, **k)
    g.rect(w, a, b, y0 + .05, y1 - .16, -dep, S, **dict(k, age=min(1, k['age'] + .2)))
    g.box(w, a, b, y0 + .10, y0 + .22, -dep, .03, S, faces='t', **k)
    g.box(w, a, b, y1 - .2, y1 - .16, -dep, .0, S, faces='b', **k)
    for o in ops:
        g.sweep(S, o.contour(w.ds), [(0, .03), (0, -.18)], w=w, plane='v', **k)
        h = (ks - y0) * .62
        g.box(w, o.c - .11, o.c + .11, y0 + .34, y0 + .34 + h, -dep, -dep + .015, GL, faces='f', age=0, ash=0)
        if not lmlib.GROB:
            reif(g, w, o.c, ks, o.w / 2 + .05, .035, .035, S, 6, 0, 180, 4, **k)
    if not lmlib.GROB:
        for i in range(n + 1):
            x = min(max(a + i * t, a + .07), b - .07)
            g.lathe(S, w.xz(x, .06), [(.09, y0 + .22), (.09, y0 + .30), (.055, y0 + .36), (.055, ks - .22), (.10, ks - .06), (.11, ks), (0, ks)], 8, **k)


def westportal(g):
    """Seitenportal unter der Rose: Vorbau mit Krabbengiebel, Rundfenster im Bogenfeld"""
    v = .55
    w = Wand([(-.66 + 2.02, ZW - v), (-.66 - 2.02, ZW - v)])
    m = 2.02
    o = Spitz(m, 1.92, .40, 2.92, .60, n=16)
    P = [(0, 3.62), (m, 6.02), (2 * m, 3.62)]
    giebelwand(g, w, P, UK, [o] if not lmlib.FLACH else [], 0, BO, ash=1.0, age=.30)
    for q in (0, 1):
        s = Wand([(w.xz(0)[0], ZW), w.xz(0)] if q == 0 else [w.xz(2 * m), (w.xz(2 * m)[0], ZW)])
        g.rect(s, 0, v, UK, 3.62, 0, BO, ash=1.0, age=.35)
        x = w.xz(2 * m * q)[0]
        g.dach(MO, [(x, 3.60, ZW - v), (-.66, 6.0, ZW - v), (-.66, 6.0, ZW), (x, 3.60, ZW)], ash=0, age=.9)
    giebelkante(g, w, [(-.12, 3.52), P[1], (2 * m + .12, 3.52)], .30, .16, .30, MO, age=.92)
    if lmlib.FLACH:
        s = o.ss()
        g.between(w, s, o.lo(s), o.hi(s), .03, S, **HELL)
        g.rect(w, m - .80, m + .80, .42, 2.64, .06, 'TuerDunkel', age=0, ash=0)
        g.scheibe(w, m, 3.30, [(.34, .06), (0, .061)], 8, GL, age=0, ash=0)
    else:
        g.sweep(S, o.contour(w.ds), [(.30, 0), (.30, .07), (.18, .10), (.04, .05), (0, 0), (0, -.22), (-.12, -.22), (-.12, -.50)], w=w, plane='v', **HELL)
        s = np.linspace(o.a + .1, o.b - .1, 15)
        g.between(w, s, np.full(15, 2.66), o.hi(s) - .02, -.46, S, **HELL)
        g.box(w, o.a + .1, o.b - .1, 2.60, 2.70, -.5, -.40, S, faces='ftb', **HELL)
        g.rect(w, o.a + .1, o.b - .1, .40, 2.62, -.48, 'TuerDunkel', age=0, ash=0)
        g.scheibe(w, m, 3.34, [(.44, -.46), (.44, -.41), (.36, -.39), (.33, -.45)], 16, S, **HELL)
        g.scheibe(w, m, 3.34, [(.34, -.452), (0, -.4519)], 16, GL, age=0, ash=0)
        kreuzblume(g, (w.xz(m)[0], ZW - v + .1), 6.10, .95, .26, S)
    if not lmlib.GROB:
        gr, g.grp = g.grp, 'nah'
        for q in (-1, 1):
            c = w.xz(m + q * 1.12, .06)
            g.lathe(S, c, [(.14, 1.0), (.14, 1.12), (.09, 1.2), (.09, 2.52), (.17, 2.74), (.17, 2.86), (0, 2.86)], 10, **HELL)
            g.box(w, m + q * 1.12 - .17, m + q * 1.12 + .17, .4, 1.0, 0, .24, BO, faces='flrt', ash=0, age=.5)
            for t in (.2, .4, .6, .8):
                krabbe(g, w.xz(m + q * m * t, .02), 6.02 - 2.4 * t + .33, .12, MO)
        g.box(w, m - .02, m + .02, .4, 2.6, -.48, -.45, 'Eisen', age=0, ash=0)
        for y in (.75, 1.5, 2.25):
            g.box(w, m - .78, m + .78, y - .03, y + .03, -.48, -.46, 'Eisen', faces='ftb', age=0, ash=0)
        g.grp = gr
    for i in range(3):
        g.box(w, m - 1.5 - .25 * i, m + 1.5 + .25 * i, UK if i == 2 else 0, .40 - .17 * i, -.5 if i == 0 else .2, .62 + .32 * i, MO, faces='flrt', ash=0, age=.55)


# ---------------------------------------------------------------- Achteckanbau, Rundtreppe
def anbauten(g):
    A = [(-6.42, -18.15), (-8.78, -18.15), (-10.09, -17.10), (-10.35, -15.10), (-9.22, ZA - .01), (-8.60, ZA - .01)]
    for i, (a, b) in enumerate(zip(A[:-1], A[1:])):
        w = Wand([a, b])
        ops = []
        if i in (0, 1, 2):
            ops = zwilling(g, w, w.L / 2, 4.86, 6.02, .24, .17, .16, n=3, sprossen=3)
        g.panel(w, 0, w.L, KO - .1, 6.46, ops, 0, B, **W1)
    g.sweep(S, A, [(0, 6.22), (.04, 6.24), (.10, 6.34), (.10, 6.46), (0, 6.47)], caps=True, **SAND)
    g.sweep('Zink', A, [(.10, 6.44), (.24, 6.46), (.26, 6.54), (.05, 6.60)], caps=True, age=0, ash=0)
    c = (-8.38, -16.25)
    E = [(-6.42, -18.35), (-8.86, -18.36), (-10.28, -17.18), (-10.56, -15.04), (-9.30, -13.92), (-6.42, -13.92)]
    for a, b in zip(E[:-1], E[1:]):
        g.dach(D, [(a[0], 6.52, a[1]), (b[0], 6.52, b[1]), (c[0], 9.75, c[1])], ash=1.0, age=.35)
    g.dach(D, [(E[-1][0], 6.52, E[-1][1]), (E[0][0], 6.52, E[0][1]), (c[0], 9.75, c[1])], ash=1.0, age=.35)
    g.lathe('Zink', c, [(.34, 9.30), (.12, 10.0), (.03, 10.74), (0, 10.76)], 8, age=0, ash=0)
    # Rundtreppe zwischen Schiff und Turm
    r = 2.10
    q = [(TU[0] + r * math.cos(t), TU[1] + r * math.sin(t)) for t in np.radians(np.linspace(116.6, 0, 13 if not lmlib.GROB else 5))]
    w = Wand(q, glatt=True, ds=.35)
    ops = [Op(w.L * f, .30, 4.62, 5.30 - .15, 'arch', n=6) for f in (.30, .46, .62)]
    for o in ops:
        g.fenster(w, o, dep=.24, mat=S, glas=GL, holz=None, frame=[(.13, 0), (.13, .015), (0, .015)], **HELL)
    g.panel(w, 0, w.L, KO - .1, 5.62, ops, 0, B, **W1)
    g.sweep(S, q, [(0, 5.36), (.05, 5.40), (.10, 5.52), (.10, 5.62), (0, 5.63)], **SAND)
    g.sweep('KupferRinne', q, [(.10, 5.60), (.22, 5.62), (.24, 5.70), (.04, 5.76)], age=.5, ash=0)
    e = [(TU[0] + 2.32 * math.cos(t), 5.68, TU[1] + 2.32 * math.sin(t)) for t in np.radians(np.linspace(130, -12, 15 if not lmlib.GROB else 6))]
    for a, b in zip(e[:-1], e[1:]):
        g.dach(D, [a, b, (TU[0], 10.9, TU[1] - .5)], ash=1.0, age=.35)


# ---------------------------------------------------------------- Dächer des Schiffs
def daecher(g):
    k = dict(ash=1.0, age=.35)
    y = lambda X: FI - (FI - KY) * X / KI if X <= KI else KY - (KY - TV) * (X - KI) / (HB - KI)
    sv = 1.425
    for q, CC, VV in ((1, CS[::-1], (PG[0],) + PS[::-1] + (10.62,)), (-1, CG, PG + (ZE,))):
        p = lambda X, h, z: (X0 + q * X, h, z)
        g.dach(D, [p(0, FI, ZW + .3), p(0, FI, ZE), p(KI, KY, ZE), p(KI, KY, ZW + .3)], **k)
        xe = 5.80 + .22
        g.dach(D, [p(KI, KY, ZW + .3), p(KI, KY, ZA), p(xe, KY - sv * (xe - KI), ZA), p(xe, KY - sv * (xe - KI), ZW + .3)], **k)
        g.dach(D, [p(KI, KY, ZA), p(KI, KY, ZE), p(XZ, ZF, ZE), p(XZ, ZF, ZA)], **k)
        for c, a, b in zip(CC, VV[:-1], VV[1:]):
            for v in (a, b):
                g.dach(D, [p(HB - .05, ZF, c), p(XZ, ZF, c), p(HB, TV + .02, v)], **k)
        g.dach(D, [p(XZ, ZF, ZA), p(XZ, ZF, PG[0]), p(HB, TV + .02, PG[0]), p(HB, TV + .02, ZA)], **k)
        Z = [PG[0]] + list(CC) + [ZE]
        for i, v in enumerate(VV):
            if Z[i + 1] - Z[i] > .02:
                g.dach(D, [p(XZ, ZF, Z[i]), p(XZ, ZF, Z[i + 1]), p(HB, TV + .02, v)], **k)
        if VV[-1] < ZE - .02:
            g.dach(D, [p(XZ, ZF, ZE), p(HB, TV + .02, VV[-1]), p(HB, TV + .02, ZE)], **k)
        if q > 0:                                            # Rücksprung hinter dem Turm
            fuge(g, B, [p(KI, KY - .05, ZA), p(HB, TV - .02, ZA), p(HB, 12.0, ZA), p(5.8, 12.0, ZA), p(5.8, KY - sv * (5.8 - KI) - .04, ZA)], (0, 0, -1), **W1)
        # Ostwand über dem Zwischenjoch
        P = [p(0, 13.9, ZE), p(0, FI - .03, ZE), p(KI, KY - .03, ZE), p(HB, TV - .02, ZE), p(HB, 10.9, ZE)]
        fuge(g, B, P, (0, 0, 1), **W1)
        # Zwischenjoch mit abgewalmtem Dach
        ye, st = 11.0, 1.2
        o = HB + .22
        yh = lambda d: ye - .22 * st + st * d
        t = ZH + .22 - ZE
        g.dach(D, [p(o, yh(0), ZE), p(o, yh(0), ZH + .22), p(o - t, yh(t), ZE)], **k)
        g.dach(D, [p(o, yh(0), ZH + .22), p(4.4, yh(0), ZH + .22), p(4.4, yh(t), ZE), p(o - t, yh(t), ZE)], **k)
        W = [(X0 + q * HB, ZH), (X0 + q * HB, ZE)][::q]
        w = Wand(W)
        g.rect(w, 0, w.L, 4.0, ye, 0, B, **W1)
        W = [(X0 + q * 4.55, ZH), (X0 + q * HB, ZH)][::q]
        w = Wand(W)
        g.rect(w, 0, w.L, 4.0, ye, 0, B, **W1)
        for yb in (6.50, 8.62):
            band(g, [(0, 0), (w.L, 0)], yb, .17, w=w, ash=0, age=.7)
        T = [(X0 + q * 4.6, ZH), (X0 + q * HB, ZH), (X0 + q * HB, ZE + .5)][::q]
        g.sweep(S, T, [(0, ye - .42), (.05, ye - .38), (.12, ye - .22), (.12, ye - .10), (0, ye - .08)], caps=True, **SAND)
        g.sweep('KupferRinne', T, [(.12, ye - .20), (.28, ye - .18), (.32, ye - .10), (.30, ye - .02), (.05, ye)], caps=True, age=.5, ash=0)
    # Westteil: Gartenwand, Rücksprung zum breiten Schiff, Traufe
    w = Wand([(-6.42, ZW), (-6.42, ZA)])
    yt = KY - sv * (5.80 - KI) - .04
    g.rect(w, 0, w.L, KU, yt, 0, B, **W1)
    g.sweep(S, [(0, 0), (w.L, 0)], [(0, yt - .40), (.05, yt - .36), (.12, yt - .20), (.12, yt - .06), (0, yt - .04)], w=w, caps=True, **SAND)
    g.sweep('KupferRinne', [(.3, 0), (w.L, 0)], [(.12, yt - .14), (.30, yt - .12), (.34, yt - .04), (.32, yt + .04), (.05, yt + .06)], w=w, caps=True, age=.5, ash=0)
    for yb in (9.75, 13.4):
        band(g, [(0, 0), (w.L, 0)], yb, .17, w=w, ash=0, age=.7)
    P = [(X0 - X, h, ZA) for X, h in ((KI, KY - .05), (HB, TV - .02), (HB, KU), (5.76, KU), (5.76, yt))]
    fuge(g, B, P, (0, 0, -1), **W1)
    w = Wand([(-6.42, ZA), (XG, ZA)])
    for yb in (9.75,):
        band(g, [(0, 0), (w.L, 0)], yb, .17, w=w, ash=0, age=.7)
    # Firstkamm aus Blech
    g.sweep('BlechDunkel', [(X0, ZE), (X0, ZW + .5)], [(.16, FI - .20), (.16, FI - .17), (.05, FI + .05), (-.05, FI + .05), (-.16, FI - .17), (-.16, FI - .20)], ash=0, age=.3)


def dachreiter(g):
    """Glockentürmchen über dem Chorbogen: schieferbekleideter Fuß, Kupferlaterne mit Giebelchen, spitzer Schieferhelm, Kupferspitze"""
    c = (X0 - .03, 8.05)
    a = lambda r: lmlib.achteck(r, None, c)
    k = dict(ash=1.0, age=.4)
    dach_ring(g, D, [(a(1.02), 21.0), (a(.90), 23.6), (a(.84), 24.0)], **k)
    kg = dict(ash=0, age=.35)
    P = a(.84)
    g.sweep(GR, P, [(0, 23.92), (.10, 23.98), (.10, 24.10), (.02, 24.16), (.02, 24.42), (.09, 24.46), (.09, 24.54), (0, 24.56)], closed=True, **kg)
    for w in seiten(a(.74)):
        o = Op(w.L / 2, w.L * .56, 24.56, 25.10, 'arch', n=6)
        g.panel(w, 0, w.L, 24.50, 25.52, [o] if not lmlib.FLACH else [], 0, GR, **kg)
        if lmlib.FLACH:
            g.rect(w, o.a, o.b, 24.6, 25.2, .03, 'LadenBraun', ash=0, age=1)
            continue
        g.sweep(GR, o.contour(w.ds), [(0, 0), (0, -.14)], w=w, plane='v', **kg)
        s = o.ss(w.ds)
        g.between(w, s, o.lo(s), o.hi(s), -.14, 'LadenBraun', ash=0, age=.9)
    g.sweep(GR, a(.74), [(0, 25.34), (.12, 25.42), (.16, 25.50), (.16, 25.56), (0, 25.60)], closed=True, **kg)
    dach_ring(g, D, [(a(.86), 25.52), (a(.52), 26.35), (a(.20), 31.65)], **k)
    for i, w in enumerate(seiten(a(.84))):
        if i % 2 == 0:                                       # Giebelchen mit Kupferkante
            m = w.L / 2
            G = [(m - .30, 25.55), (m, 26.75), (m + .30, 25.55)]
            flaeche(g, w, G, .02, GR, **kg)
            for q in (0, 1):
                g.dach(GR, [punkt(w, *G[q], .02), punkt(w, *G[q + 1], .02), punkt(w, *G[q + 1], -.45), punkt(w, *G[q], -.12)], **kg)
            if not lmlib.GROB:
                g.lathe(GR, w.xz(m, .0), [(.05, 26.6), (.03, 27.0), (.06, 27.08), (0, 27.2)], 6, **kg)
        elif not lmlib.GROB:
            speier(g, c, math.degrees(math.atan2(w.n[0][1], w.n[0][0])), 25.52, .42, .80, GR)
    fernprofil(g, GR, c, [(.24, 31.62), (.24, 31.76), (.17, 32.4), (.20, 32.46), (.13, 33.1), (.16, 33.16), (.08, 33.9), (.05, 34.6)], 8, **kg)
    kugel(g, c, 34.78, .17, 'Gold')
    g.lathe(GR, c, [(.035, 34.9), (.01, 35.55)], 5, **kg)


# ---------------------------------------------------------------- Turm
def plan(a, r, b0, b1, c=(TX, TZ)):
    """Turmgrundriss: Kern a, Eckpfeiler von b0 bis b1 mit Vorderkante r; Laufrichtung wie seiten(quadrat())"""
    L = []
    for n, t in (((0, 1), (1, 0)), ((1, 0), (0, -1)), ((0, -1), (-1, 0)), ((-1, 0), (0, 1))):
        L += [(c[0] + n[0] * o + t[0] * s, c[1] + n[1] * o + t[1] * s) for s, o in ((-b1, b1), (-b1, r), (-b0, r), (-b0, a), (b0, a), (b0, r), (b1, r))]
    return L


def sauber(P):
    return [p for i, p in enumerate(P) if math.dist(p, P[i - 1]) > 1e-4]


def turm(g):
    c = (TX, TZ)
    P0, P1, P2, P3 = plan(2.95, 3.86, 2.08, 3.20), plan(2.95, 3.66, 2.08, 3.18), plan(2.78, 3.13, 2.00, 2.90), plan(2.52, RT, 1.98, RT)
    zu = lambda P: sauber(P) + [sauber(P)[0]]

    def mantel(P, y0, y1, mat, ohne=(), **k):
        Q = zu(P)
        for i, (a, b) in enumerate(zip(Q[:-1], Q[1:])):
            if i in ohne:
                continue
            w = Wand([a, b])
            g.rect(w, 0, w.L, y0, y1, 0, mat, **k)
    # Sandsteinfuß der Eckpfeiler hinter dem Portal, dunkler Wasserschlag, darüber Backstein mit Steinschichten
    mantel(P0, KU, 6.50, BO, ash=1.0, age=.62)
    g.sweep(MO, sauber(P0), [(0, 6.40), (.07, 6.46), (.07, 6.58), (0, 6.62)], closed=True, **DU)
    absatz(g, MO, P0, 6.60, P1, 6.96, **DU)
    W = [Wand([P1[7 * i + 3], P1[7 * i + 4]]) for i in range(4)]
    ohne = [7 * i + 3 for i in range(4)]
    mantel(P1, 6.60, 13.12, B, ohne, **W1)
    for i, w in enumerate(W):
        ops = []
        if i in (1, 2):                                      # Straße und Westen: zwei hohe Schlitze
            for q in (-1, 1):
                o = Op(w.L / 2 + q * .62, .26, 7.35, 12.0)
                g.fenster(w, o, dep=.30, mat=S, glas=GL, holz=None, **SAND)
                if not lmlib.GROB:
                    for j in range(1, 12):
                        g.tube('Eisen', [punkt(w, o.a, 7.35 + .39 * j, -.27), punkt(w, o.b, 7.35 + .39 * j, -.27)], .012, 3, age=0, ash=0)
                ops.append(o)
                if not lmlib.GROB:
                    g.box(w, o.c - .22, o.c + .22, 7.05, 7.35, 0, .02, S, faces='flrtb', **SAND)
                    g.box(w, o.c - .22, o.c + .22, 12.0, 12.22, 0, .02, S, faces='flrtb', **SAND)
        g.panel(w, 0, w.L, 6.60, 13.12, ops, 0, B, **W1)
    for y in (7.56, 8.62, 9.68, 10.74, 11.80):
        Q = zu(P1)
        for i, (a, b) in enumerate(zip(Q[:-1], Q[1:])):
            w = Wand([a, b])
            if i in ohne and i // 7 in (1, 2):
                for e0, e1 in ((0, 1.35), (1.61, 2.59), (2.85, w.L)):
                    band(g, [(e0, 0), (e1, 0)], y, .16, .014, w=w, ash=0, age=.62)
            else:
                g.rect(w, 0, w.L, y, y + .16, .014, S, ash=0, age=.62)
    g.sweep(S, sauber(P1), [(0, 12.96), (.06, 13.0), (.12, 13.10), (.12, 13.20), (0, 13.24)], closed=True, **DU)
    n = 3 if not lmlib.GROB else 1
    zw = lambda A, E, t: [tuple(np.array(p) * (1 - t) + np.array(q) * t) for p, q in zip(A, E)]
    for i in range(n):                                       # gestaffelter Wasserschlag
        a, e = i / n, (i + 1) / n
        absatz(g, MO, zw(P1, P2, a), 13.18 + .84 * a + (.09 if i else 0), zw(P1, P2, e), 13.18 + .84 * e, **DU)
        if i:
            mantel(zw(P1, P2, a), 13.16 + .84 * a, 13.18 + .84 * a + .09, MO, **DU)
    # Mittelgeschoss mit Blendbögen
    mantel(P2, 13.95, 16.92, B, ohne if not lmlib.FLACH else (), **W1)
    for i in range(4):
        w = Wand([P2[7 * i + 3], P2[7 * i + 4]])
        m = w.L / 2
        if lmlib.FLACH:
            g.rect(w, m - 1.75, m + 1.75, 14.2, 16.1, .04, S, ash=0, age=.6)
            continue
        o = Op(m, 3.50, 14.25, 15.95)
        g.panel(w, 0, w.L, 13.95, 16.92, [o], 0, B, **W1)
        blendgalerie(g, w, m, 3.50, 14.12, 16.12, 5, dict(ash=0, age=.55))
    g.sweep(S, sauber(P2), [(0, 16.72), (.06, 16.76), (.13, 16.86), (.13, 16.96), (0, 17.0)], closed=True, **DU)
    absatz(g, MO, P2, 16.95, P3, 17.36, **DU)
    # Glockengeschoss
    mantel(P3, 17.30, 28.35, S, [k for k in range(20) if k % 5 == 1], ash=.5, age=.90)
    GH, st = 30.45, 1.85
    for i in range(4):
        w = Wand([P3[7 * i + 3], P3[7 * i + 4]])
        m = w.L / 2
        G = [(0, 28.35), (m - (GH - 28.35) / st, 28.35), (m, GH), (m + (GH - 28.35) / st, 28.35), (w.L, 28.35)]
        o = Spitz(m, 2.50, 17.95, 25.60, .67, n=20)
        glocken(g, w, m, o)
        giebelwand(g, w, G, 17.30, [o], 0, B, **W1)
        band(g, [(0, 0), (m - 1.50, 0)], 22.30, .17, w=w, ash=0, age=.8)
        band(g, [(m + 1.50, 0), (w.L, 0)], 22.30, .17, w=w, ash=0, age=.8)
        # Giebelschenkel laufen auf der Wand bis zur Kämpferhöhe herab
        L = [(m - 1.82, 26.0), (m - (GH - 28.45) / st, 28.45), (m, GH), (m + (GH - 28.45) / st, 28.45), (m + 1.82, 26.0)]
        P = [(m - (GH - 28.42) / st, 28.42), (m, GH - .02), (m + (GH - 28.42) / st, 28.42)]
        flaeche(g, w, P, .012, S, **DU)                      # Giebeldreieck über der Traufe aus Sandstein
        giebelkante(g, w, L, .24, .34, .25, S, age=.95)
        kreuzblume(g, w.xz(m, -.02), GH + .12, 1.78, .36, S)
        if not lmlib.GROB:                                   # Eckquader mit Verzahnung, Kapitellband
            gr, g.grp = g.grp, 'nah'
            for j in range(13):
                for q in (0, 1):
                    e = (-.01, .15) if q == 0 else (w.L - .15, w.L + .01)
                    g.box(w, *e, 17.5 + .62 * j, 17.5 + .62 * j + .31, 0, .10, S, faces='flrtb', **DU)
            g.grp = gr
    for i in range(4):
        a = 45 + 90 * i
        o = np.array([math.cos(math.radians(a)), math.sin(math.radians(a))])
        speier(g, (TX, TZ), a, 24.75, 1.10, RT * 2 ** .5 - .12)
        # Traufgesims über den Ecken, dort auch das Kapitellband
        sx, sz = np.sign(o)
        e = [(TX + sx * RT, TZ + sz * 1.98), (TX + sx * RT, TZ + sz * RT), (TX + sx * 1.98, TZ + sz * RT)]
        t = [(TX + sx * RT, TZ + sz * 1.15), (TX + sx * RT, TZ + sz * RT), (TX + sx * 1.15, TZ + sz * RT)]
        if sx * sz > 0:
            e, t = e[::-1], t[::-1]
        g.sweep(S, e, [(0, 25.12), (.04, 25.16), (.10, 25.30), (.10, 25.42), (0, 25.48)], caps=True, **DU)
        g.sweep(S, t, [(0, 27.98), (.05, 28.02), (.14, 28.20), (.14, 28.34), (0, 28.36)], caps=True, **DU)
        if not lmlib.GROB:                                   # schlanke Säulchen in den Eckblenden
            for v in ((TX + sx * (RT + .02), TZ + sz * 2.38), (TX + sx * 2.38, TZ + sz * (RT + .02))):
                g.lathe(S, v, [(.13, 25.48), (.13, 25.62), (.08, 25.70), (.08, 27.0), (.14, 27.22), (.14, 27.34), (0, 27.34)], 8, ash=0, age=.6)
    helm(g, GH, st)


def glocken(g, w, m, o):
    """tiefe Spitzbogennische: Uhr im Bogen, darunter Steinplatte mit zwei Rundlöchern und zwei Schallöffnungen"""
    if lmlib.FLACH:
        s = o.ss()
        g.between(w, s, o.lo(s), o.hi(s), .03, S, ash=0, age=.7)
        for q in (-1, 1):
            g.rect(w, m + q * .55 - .40, m + q * .55 + .40, 18.2, 23.4, .06, 'LadenBraun', ash=0, age=1)
        g.scheibe(w, m, 25.45, [(1.0, .10), (0, .101)], 14, 'Zifferblatt', age=0, ash=0)
        o.flach = True
        return
    t = .30
    g.sweep(S, o.contour(w.ds), [(.24, 0), (.24, .10), (.14, .14), (.04, .08), (0, 0), (0, -t)], w=w, plane='v', ash=0, age=.55)
    s = o.ss(w.ds)
    L = [Op(m + q * .56, .84, 18.25, 23.10, 'arch', n=8) for q in (-1, 1)]
    P = [(float(x), float(y)) for x, y in zip(s, o.hi(s))]
    giebelwand(g, w, P, 17.95, L, -t, S, ash=0, age=.70)
    g.box(w, o.a, o.b, 17.90, 18.02, -t, .10, S, faces='ftb', **DU)
    for l in L:
        g.fenster(w, l, dep=.45, d=-t, mat=S, glas='LadenBraun', holz=None, frame=[(.05, 0), (.05, .04), (0, .02)], ash=0, age=.6)
        v = Wand([w.xz(0, -t), w.xz(w.L, -t)])
        lamellen(g, v, l, .45, teil=.36)
    g.box(w, m - .07, m + .07, 18.0, 23.2, -t, -t + .10, S, faces='flr', ash=0, age=.55)
    for q in (-1, 1):
        g.scheibe(w, m + q * .56, 24.02, [(.36, -t), (.36, -t + .06), (.29, -t + .06), (.26, -t + .01), (0, -t + .011)], 14 if not lmlib.GROB else 8, S, ash=0, age=.85)
    v = Wand([w.xz(0, -t), w.xz(w.L, -t)])
    uhr(g, v, m, 25.45, .95, S, age=.45, ziffern='roemisch', zeit=(4.75, 8.95))


def helm(g, GH, st):
    c = (TX, TZ)
    k, kg = dict(ash=1.0, age=.42), dict(ash=0, age=.30)
    R = [(2.92, 28.35), (2.56, 29.00), (2.32, 30.20), (2.02, 32.45)]
    h = lambda y: max(0, (GH + .05 - y) / st)
    rad = lambda y: float(np.interp(y, [q[1] for q in R], [q[0] for q in R]))
    for i in range(4):                                       # geschweifte Schieferschürze, an den Uhrgiebeln ausgeschnitten
        n, t = (((0, 1), (1, 0)), ((1, 0), (0, -1)), ((0, -1), (-1, 0)), ((-1, 0), (0, 1)))[i]
        p = lambda s, r, y: (TX + n[0] * r + t[0] * s, y, TZ + n[1] * r + t[1] * s)
        for (r0, y0), (r1, y1) in zip(R[:-1], R[1:]):
            if h(y0) > .3 or h(y1) > 0:
                for q in (-1, 1):
                    g.dach(D, [p(q * h(y0), r0, y0), p(q * r0, r0, y0), p(q * r1, r1, y1), p(q * h(y1), r1, y1)], **k)
            else:
                yg = GH + .05
                if y0 < yg < y1:
                    rg = rad(yg)
                    for q in (-1, 1):
                        g.dach(D, [p(q * h(y0), r0, y0), p(q * r0, r0, y0), p(q * rg, rg, yg), p(0, rg, yg)], **k)
                    g.dach(D, [p(-rg, rg, yg), p(rg, rg, yg), p(r1, r1, y1), p(-r1, r1, y1)], **k)
                else:
                    g.dach(D, [p(-r0, r0, y0), p(r0, r0, y0), p(r1, r1, y1), p(-r1, r1, y1)], **k)
        Y = [28.35, 29.00, 30.20, GH + .05]
        for q in (-1, 1):                                    # Satteldächer der Uhrgiebel
            g.dach(D, [p(0, 2.54, GH + .05), p(q * h(28.35), 2.54, 28.35)] + [p(q * h(y), rad(y), y) for y in Y], **k)
    Q = lambda a: quadrat(TX, TZ, a)
    # Kupfergalerie mit Eckhäuschen
    g.sweep(GR, Q(1.96), [(.0, 32.36), (.12, 32.44), (.14, 32.56), (.04, 32.64), (-.3, 32.66)], closed=True, **kg)
    for i, w in enumerate(seiten(Q(1.70))):
        g.rect(w, 0, w.L, 32.6, 33.75, 0, D, **k)
        m = w.L / 2
        for q in (-1, 1):
            s = m + q * 1.30
            o = Op(s, .50, 32.82, 33.22, 'arch', n=6)
            v = Wand([w.xz(0, .20), w.xz(w.L, .20)])
            if lmlib.FLACH:
                g.rect(v, s - .43, s + .43, 32.62, 33.72, 0, GR, **kg)
                g.rect(v, o.a, o.b, o.y0, 33.4, .04, 'LadenBraun', ash=0, age=1)
                continue
            g.panel(v, s - .43, s + .43, 32.62, 33.72, [o], 0, GR, **kg)
            g.fenster(v, o, dep=.18, mat=GR, glas='LadenBraun', holz=None, frame=[(.07, 0), (.07, .04), (0, .02)], **kg)
            for e, f in ((s - .43, -1), (s + .43, 1)):
                fuge(g, GR, [punkt(v, e, y, d) for y, d in ((32.62, 0), (33.72, 0), (33.72, -.2), (32.62, -.2))], (w.t[0][0] * f, 0, w.t[0][1] * f), **kg)
    g.sweep(GR, Q(1.72), [(.0, 33.58), (.22, 33.66), (.30, 33.78), (.32, 33.92), (.26, 34.0), (-.4, 34.10)], closed=True, **kg)
    # Achteckhelm, Ecktürmchen, Kupferspitze
    a = lambda r: lmlib.achteck(r, None, c)
    T = [(1.66, 34.02), (1.26, 38.6), (.86, 43.4), (.44, 48.30)] if not lmlib.GROB else [(1.66, 34.02), (.44, 48.30)]
    dach_ring(g, D, [(a(r), y) for r, y in T], **k)
    for x in (-1, 1):
        for z in (-1, 1):
            e = (TX + x * 1.27, TZ + z * 1.27)
            f = lambda r: lmlib.achteck(r, None, e)
            dach_ring(g, D, [(quadrat(TX + x * 1.13, TZ + z * 1.13, .55), 34.04), (quadrat(*e, .12), 38.25)], **k)
            fernprofil(g, GR, e, [(.18, 38.18), (.20, 38.32), (.12, 38.9), (.15, 38.95), (.07, 39.6), (.04, 40.2)], 6, **kg)
            kugel(g, e, 40.36, .12, 'Gold', 8)
            g.lathe(GR, e, [(.02, 40.4), (.008, 40.85)], 4, **kg)
    fernprofil(g, GR, c, [(.50, 48.22), (.54, 48.44), (.44, 48.52), (.36, 49.36), (.41, 49.42), (.41, 49.52), (.28, 50.28), (.33, 50.34), (.33, 50.42), (.19, 51.16), (.24, 51.22), (.24, 51.29), (.13, 52.04), (.16, 52.1), (.09, 52.92)], 8, **kg)
    kugel(g, c, 53.14, .28, 'Gold')
    g.lathe(GR, c, [(.05, 53.35), (.012, 54.1)], 5, **kg)


# ---------------------------------------------------------------- Portal
def portal(g):
    xp, hb = 11.55, 3.36
    w = Wand([(xp, TZ + hb), (xp, TZ - hb)])
    m = hb
    P = [(0, 3.86), (m, 7.36), (2 * m, 3.86)]
    kb = dict(ash=1.0, age=.28)
    o = Spitz(m, 3.90, .48, 3.34, .556, n=26)
    giebelwand(g, w, P, UK, [o] if not lmlib.FLACH else [], 0, BO, **kb)
    for q in (0, 1):
        z = TZ + hb * (1 - 2 * q)
        v = Wand([(11.28, z), (xp, z)] if q == 0 else [(xp, z), (11.28, z)])
        g.rect(v, 0, v.L, UK, 3.86, 0, BO, **kb)
        g.dach(MO, [(xp, 3.86, z), (xp, 7.36, TZ), (9.85, 7.36, TZ), (9.85, 3.86, z)], ash=0, age=.85)
    g.sweep(BO, [(0, 0), (2 * m, 0)], [(.13, UK), (.13, .84), (0, PO)], w=w, caps=True, ash=.6, age=.9, uvy=True)
    for x0, x1, z0, z1 in ((5.4, 9.95, -4.02, 4.0), (9.95, 11.3, -4.02, -2.25), (9.95, 11.3, 2.25, 4.0)):
        g.poly(MO, [(x0, KO - .02, TZ + z1), (x1, KO - .02, TZ + z1), (x1, KO - .02, TZ + z0), (x0, KO - .02, TZ + z0)], n=(0, 1, 0), ash=0, age=.9)
    giebelkante(g, w, [(-.24, 3.60), (m, 7.40), (2 * m + .24, 3.60)], .40, .22, .30, MO, age=.92)
    # Kreuz auf dem Giebel
    c = (xp - .02, TZ)
    block(g, w, m - .34, m + .34, 7.30, 7.72, -.32, .24, S, **DU)
    for h, y, z in ((.14, 7.70, 8.98), (.50, 8.36, 8.64)):
        block(g, w, m - h, m + h, y, z, -.16, .08, MO, **DU)
    if not lmlib.GROB:
        for x, y in ((m - .50, 8.50), (m + .50, 8.50), (m, 9.02), (m, 8.50)):
            g.scheibe(w, x, y, [(.19, -.18), (.19, .10), (.14, .13), (.10, .09), (0, .13)], 10, MO, **DU)
    if lmlib.FLACH:
        s = o.ss()
        g.between(w, s, o.lo(s), o.hi(s), .04, S, **HELL)
        g.rect(w, m - .98, m + .98, .48, 2.95, .08, 'TuerBlau', age=0, ash=0)
        return stufen(g, w, m)
    # Gewände in drei Stufen, Wulste im Bogen, Türblatt
    tt = [0, .55, .85, 1.15]
    H = [1.95, 1.62, 1.34, .97]
    prof = [(.30, 0), (.30, .06), (.22, .10), (.06, .08), (0, 0)]
    for i in range(3):
        a, b = H[0] - H[i], H[0] - H[i + 1]
        prof += [(-a, -tt[i + 1])] + [(-b, -tt[i + 1])]
    prof += [(-(H[0] - H[3]), -1.45)]
    g.sweep(S, o.contour(), prof, w=w, plane='v', ash=0, age=.25)
    r0 = o.q * o.w
    u = Spitz(m, 2 * H[3] + .12, 2.96, 3.34, (r0 - (H[0] - H[3]) + .06) / (2 * H[3] + .12), n=16)
    s = u.ss()
    g.between(w, s, u.lo(s), u.hi(s), -1.38, S, ash=0, age=.18)
    g.box(w, m - H[3] - .04, m + H[3] + .04, 2.94, 3.08, -1.45, -1.24, S, faces='ftb', ash=0, age=.25)
    g.rect(w, m - H[3] - .05, m + H[3] + .05, .48, 2.96, -1.36, 'TuerBlau', age=0, ash=0)
    g.box(w, m - 1.95, m + 1.95, .30, .48, -1.45, .10, MO, faces='ft', ash=0, age=.5)
    if not lmlib.GROB:
        gr, g.grp = g.grp, 'nah'
        for q in (-1, 1):
            for x, d, r in ((1.80, -.12, .125), (1.47, -.72, .115), (1.20, -1.0, .115)):
                p = w.xz(m + q * x, d)
                g.box(w, m + q * x - .17, m + q * x + .17, .48, 1.16, d - .17, d + .17, S, faces='flrt', ash=0, age=.4)
                g.lathe(S, p, [(r + .05, 1.16), (r + .05, 1.24), (r + .01, 1.32), (r, 1.34), (r, 1.93), (r + .045, 1.96), (r + .045, 2.06), (r, 2.09), (r, 2.80), (r + .03, 2.86), (r + .09, 3.06), (r + .10, 3.10)], 12, ash=0, age=.2)
                g.box(w, m + q * x - .24, m + q * x + .24, 3.10, 3.28, d - .24, d + .24, S, c=.03, ash=0, age=.35)
                for a in (45, 135, 225, 315):
                    krabbe(g, (p[0] + .16 * math.cos(math.radians(a)), p[1] + .16 * math.sin(math.radians(a))), 2.98, .07, age=.3)
        # Laubfries im Bogen, Medaillon und Rosetten im Bogenfeld
        n = 26
        v = Spitz(m, 2 * 1.47, 3.34, 3.34, (r0 - .48) / 2.94, n=40)
        t = v.ss()
        L = np.array([(a, b) for a, b in zip(t, v.hi(t))])
        q = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))])
        for f in np.linspace(.04, .96, n) * q[-1]:
            g.scheibe(w, float(np.interp(f, q, L[:, 0])), float(np.interp(f, q, L[:, 1])), [(.085, -.56), (.08, -.50), (.03, -.47), (0, -.49)], 6, S, ash=0, age=.35)
        g.scheibe(w, m, 3.80, [(.50, -1.38), (.50, -1.32), (.44, -1.30), (.40, -1.36), (.24, -1.34), (0, -1.28)], 24, S, ash=0, age=.28)
        for q in (-1, 1):
            g.scheibe(w, m + q * .68, 3.40, [(.12, -1.38), (.11, -1.33), (0, -1.31)], 8, S, ash=0, age=.4)
        # Türbeschläge
        k = dict(age=0, ash=0)
        g.box(w, m - .03, m + .03, .48, 2.95, -1.36, -1.31, 'TuerBlau', **k)
        for q in (-1, 1):
            for y in (.92, 1.62, 2.40):
                g.box(w, *sorted((m + q * .10, m + q * .94)), y - .03, y + .03, -1.36, -1.335, 'Eisen', faces='ftb', **k)
                for e in (-1, 1):
                    reif(g, w, m + q * .62, y + e * .16, .13, -1.345, .014, 'Eisen', 9, seg=4, **k)
        # Laterne im Bogen
        z = -.10
        g.tube('Eisen', [punkt(w, m, 5.42, z), punkt(w, m, 4.55, z)], .012, 4, **k)
        g.box(w, m - .14, m + .14, 4.0, 4.44, z - .14, z + .14, 'GlasMilch', **k)
        g.lathe('Eisen', w.xz(m, z), [(.24, 4.44), (.22, 4.48), (.05, 4.60), (0, 4.62)], 4, 45, 405, **k)
        g.lathe('Eisen', w.xz(m, z), [(0, 3.95), (.18, 3.96), (.20, 4.0)], 4, 45, 405, **k)
        for a in (-.14, .14):
            for b in (-.14, .14):
                g.tube('Eisen', [punkt(w, m + a, 3.98, z + b), punkt(w, m + a, 4.45, z + b)], .014, 4, **k)
        g.box(w, 2 * m - 1.05, 2 * m - .35, 1.35, 2.35, 0, .05, 'Zink', **k)                 # Schaukasten
        # Krabben auf dem Giebel
        for q in (-1, 1):
            for t in np.linspace(.12, .96, 9):
                p = w.xz(m + q * (m + .15) * t, .02)
                y = 7.40 - 3.74 * t + .36
                krabbe(g, p, y, .15, MO)
                krabbe(g, (p[0], p[1] - q * .10), y + .10, .10, MO)
        g.grp = gr
    stufen(g, w, m)
    # Figuren auf den Pfeilerecken: Säule mit Laubkapitell als Konsole, Baldachin aus sieben Zacken
    for q, nm in ((1, 'ki_weisender'), (-1, 'ki_mahner')):
        x, z = TX + 3.62, TZ + q * 3.62
        kk = 22.5, 382.5
        g.lathe(S, (x, z), [(.30, KO - .05), (.30, 4.55), (.24, 4.72), (.24, 4.80), (.17, 4.88), (.17, 5.62), (.23, 5.66), (.23, 5.76), (.18, 5.82), (.20, 6.0), (.33, 6.30), (.30, 6.36), (.42, 6.40), (.42, 6.60), (0, 6.60)], 8, *kk, ash=0, age=.62)
        if lmlib.GROB:
            g.lathe(S, (x, z), [(.28, 6.6), (.32, 7.5), (.22, 8.2), (.12, 8.45), (0, 8.46)], 6, **DU)
            g.lathe(S, (x, z), [(0, 8.75), (.46, 8.8), (.46, 9.2), (0, 9.40)], 6, **DU)
            continue
        fx, fz = .30, .95 * q
        g.fig(nm, x, 6.60, z, math.atan2(-fx, -fz), 1.86, S)
        g.lathe(S, (x, z), [(0, 8.86), (.30, 8.84), (.36, 8.78), (.40, 8.90), (.47, 9.0), (.47, 9.16)], 8, *kk, ash=0, age=.55)
        g.lathe(MO, (x, z), [(.47, 9.14), (.53, 9.18), (.53, 9.28), (.36, 9.44), (.12, 9.52), (0, 9.52)], 8, *kk, **DU)
        for a in range(6):
            b = math.radians(60 * a)
            krabbe(g, (x + .36 * math.cos(b), z + .36 * math.sin(b)), 8.66, .10, age=.6)


def stufen(g, w, m):
    for i in range(3):
        b = 1.95 + .46 * i
        g.box(w, m - b, m + b, UK if i == 2 else 0, .42 - .20 * i, 0, .72 + .40 * i, MO, faces='flrt', ash=0, age=.5)
    if lmlib.GROB:
        return
    k = dict(age=0, ash=0)
    for q in (-1, 1):
        x = m + q * 1.95
        g.tube('Eisen', [punkt(w, x, y, d) for y, d in ((1.22, .12), (1.36, .20), (1.34, .36), (1.02, 1.12), (.96, 1.22), (.88, 1.18))], .022, 5, **k)
        for d, y in ((.30, 1.35), (1.08, 1.03)):
            g.tube('Eisen', [punkt(w, x, y, d), punkt(w, x, .0, d)], .018, 5, **k)


# ---------------------------------------------------------------- Chor
CH = 4.55
CZ = 15.20
OV = CH * math.tan(math.pi / 8)


def chorring(r, z=CZ):
    """Vieleckchor von der Gartenseite um den Schluss zur Straßenseite"""
    t = r * math.tan(math.pi / 8)
    return [(X0 - r, ZE), (X0 - r, z + t), (X0 - t, z + r), (X0 + t, z + r), (X0 + r, z + t), (X0 + r, ZE)]


def chorfenster(g, w, m, y0=5.95):
    """zwei Bahnen und Kreis im Spitzbogen, helles verzahntes Gewände"""
    o = Spitz(m, 1.90, y0, 10.72, .66, n=16)
    if lmlib.FLACH:
        a = Spitz(m, 2.58, y0 - .1, 10.72, (o.q * o.w + .34) / 2.58, n=8)
        s = a.ss()
        g.between(w, s, a.lo(s), a.hi(s), .03, S, **HELL)
        s = o.ss()
        g.between(w, s, o.lo(s), o.hi(s), .06, GL, age=0, ash=0)
        o.flach = True
        return o
    g.fenster(w, o, dep=.42, mat=S, glas=GL, holz=None, frame=[(.35, 0), (.35, .03), (.10, .03), (.04, .0), (0, -.05)], **HELL)
    if lmlib.GROB:
        masswerk(g, w, o, 2, .42, 0, .06, S, **HELL)
        return o
    gr, g.grp = g.grp, 'nah'
    d = -.34
    c, r = 10.98, .80
    reif(g, w, m, c, r, d, .07, S, 20, seg=6, **HELL)
    reif(g, w, m, c, .26, d, .03, S, 10, seg=4, **HELL)
    for i in range(6):
        t = math.radians(60 * i + 30)
        g.tube(S, [punkt(w, m + q * math.cos(t), c + q * math.sin(t), d) for q in (.26, .78)], .028, 4, **HELL)
    g.tube(S, [punkt(w, m, y0, d), punkt(w, m, 9.5, d)], .07, 6, **HELL)
    for q in (-1, 1):
        u = Spitz(m + q * .475, .93, 9.0, 9.33, .60, n=10)
        s = u.ss()
        g.tube(S, [punkt(w, a, y, d) for a, y in zip(s, u.hi(s))], .055, 5, **HELL)
        for j in range(7):
            e = sorted((m + q * 1.29, m + q * 1.47))
            g.box(w, *e, 6.1 + .62 * j, 6.1 + .62 * j + .31, 0, .03, S, faces='flrtb', **HELL)
        for j in range(1, 8):
            y = y0 + .45 * j
            g.tube('Eisen', [punkt(w, m + q * .06, y, -.385), punkt(w, m + q * .93, y, -.385)], .012, 3, age=0, ash=0)
        g.tube('Eisen', [punkt(w, m + q * .48, y0, -.385), punkt(w, m + q * .48, 9.7, -.385)], .012, 3, age=0, ash=0)
    g.grp = gr
    return o


def chor(g):
    Q = chorring(CH)
    YT = 14.02
    for i, (a, b) in enumerate(zip(Q[:-1], Q[1:])):
        w = Wand([a, b])
        m = w.L / 2 if i in (1, 2, 3) else (ZH + 17.08) / 2 - ZE if i == 0 else w.L - ((ZH + 17.08) / 2 - ZE)
        o = chorfenster(g, w, m)
        g.panel(w, 0, w.L, 4.6, YT, [o], 0, B, **W1)
        g.box(w, m - 1.24, m + 1.24, 5.72, 5.95, 0, .10, S, faces='flrtb', **SAND)
        for y in (6.50, 8.62):
            for e0, e1 in ((.0, m - 1.42), (m + 1.42, w.L)):
                if e1 - e0 > .1:
                    band(g, [(e0, 0), (e1, 0)], y, .16, .014, w=w, ash=0, age=.6)
        bogenfries(g, w, .02, w.L - .02, 13.34, 13.90, S, B, aus=.09, teil=.42, enden=False, age=.35)
    g.sweep(S, Q, [(.08, 13.88), (.14, 13.92), (.20, 14.0), (.20, 14.08), (0, 14.10)], caps=True, **SAND)
    g.sweep('KupferRinne', Q, [(.20, 14.02), (.34, 14.04), (.38, 14.12), (.36, 14.20), (.05, 14.22)], caps=True, age=.45, ash=0)
    k = dict(ash=1.0, age=.35)
    R = [(x, 14.14, z) for x, z in chorring(CH + .26)]
    sp, an = (X0, 21.0, 16.75), (X0, 20.92, ZE - .1)
    g.dach(D, [R[0], R[1], sp, an], **k)
    g.dach(D, [R[1], R[2], sp], **k)
    g.dach(D, [R[2], R[3], sp], **k)
    g.dach(D, [R[3], R[4], sp], **k)
    g.dach(D, [R[4], R[5], an, sp], **k)
    fernprofil(g, GR, (X0, 16.75), [(.24, 20.62), (.09, 21.05), (.05, 21.4), (.08, 21.46), (.04, 21.9)], 6, ash=0, age=.35)
    kugel(g, (X0, 16.75), 22.0, .10, 'Gold', 8)
    # Pfeiler an den Ecken des Vielecks
    M = np.array([X0, CZ])
    for i in range(1, 5):
        p = np.array(Q[i])
        o = (p - M) / np.linalg.norm(p - M)
        t = np.array([-o[1], o[0]])
        c = p - o * .30
        v = Wand([tuple(c + t * 2), tuple(c - t * 2)])
        f = lambda y: 1.20 - .22 * (y - 4.6) / 5.5
        Y = [4.4] + [q for y in (5.45, 6.50, 7.56, 8.62) for q in (y, y + .17)] + [9.90]
        for j, (y0, y1) in enumerate(zip(Y[:-1], Y[1:])):
            q = .015 if j % 2 else 0
            prisma(g, v, 2, .42 + q, f(y0) + q, y0, .42 + q, f(y1) + q, y1, S if j % 2 else B, **(DU if j % 2 else W1))
        schuppen(g, v, 2, .42, .98, 9.90, .32, 11.05, 5)
        speier(g, tuple(c), math.degrees(math.atan2(o[1], o[0])), 13.25, .80, .35)
        g.box(v, 1.74, 2.26, 11.0, 13.4, .1, .42, S, faces='flrt', ash=0, age=.6)
    # Schornstein am Chordach
    for w in seiten(quadrat(-1.75, 12.75, .48, .48)):
        g.rect(w, 0, w.L, 17.4, 21.90, 0, B, ash=1.0, age=.5)
    g.sweep(S, quadrat(-1.75, 12.75, .48, .48), [(0, 21.75), (.08, 21.81), (.08, 21.97), (-.1, 22.01)], closed=True, ash=0, age=.75)
    g.poly('Eisen', [(x, 21.99, z) for x, z in quadrat(-1.75, 12.75, .42)], n=(0, 1, 0), age=0, ash=0)


def chorkranz(g):
    """niedriger Kranz um den Chor mit beiden Sakristeien"""
    P = [(XG - .02, ZH + .10)] + CP[1:-1] + [(XS + .02, ZH + .10)]
    P = [(-9.97, 10.6)] + CP[:-1] + [(8.85, 12.95), (8.85, 10.6)]
    YT = 4.08
    for a, b in zip(P[:-1], P[1:]):
        w = Wand([a, b])
        ops = []
        m = w.L / 2
        if w.L > 3.3:                                        # Zwillingsfenster an den Schrägseiten belegt, an den übrigen gleich angenommen
            for s in ((m,) if w.L < 4.3 else (m,)):
                ops.extend(zwilling(g, w, s, 1.32, 2.98, .52, .20, .20, rund=True, sprossen=6))
        elif w.L > 1.8:
            ops.extend(zwilling(g, w, m, 1.45, 2.90, .44, 0, .18, n=1, rund=True, sprossen=5))
        g.panel(w, 0, w.L, PO, YT, ops, 0, B, **W1)
        if w.L > .5:
            if lmlib.GROB:
                g.rect(w, 0, w.L, 3.30, 3.78, .02, S, **HELL)
            else:
                bogenfries(g, w, 0, w.L, 3.40, 3.80, S, S, aus=.05, teil=.44, enden=False, age=.28)
                g.rect(w, 0, w.L, 3.22, 3.40, .012, S, **HELL)
    g.sweep(S, P, [(.05, 3.78), (.10, 3.82), (.16, 3.92), (.16, 4.02), (0, 4.04)], caps=True, **SAND)
    g.sweep('KupferRinne', P, [(.16, 4.0), (.32, 4.02), (.37, 4.10), (.35, 4.19), (.05, 4.22)], caps=True, age=.45, ash=0)
    k = dict(ash=1.0, age=.35)
    # Pultdach um das Vieleck
    I = chorring(CH)[1:5]
    A = [(X0 - 5.98, 18.42), (X0 - 2.92, 21.50), (X0 + 2.92, 21.50), (X0 + 5.98, 18.42)]
    for i in range(3):
        g.dach(D, [(A[i][0], 4.14, A[i][1]), (A[i + 1][0], 4.14, A[i + 1][1]), (I[i + 1][0], 5.55, I[i + 1][1]), (I[i][0], 5.55, I[i][1])], **k)
    # Sakristeidächer: flache Walme zum Chor hin
    for q, E in ((-1, [CP[0]] + CP[1:6]), (1, [CP[-1]] + CP[-2:-7:-1])):
        cx = X0 + q * 8.0
        c0, c1 = (cx, 6.42, 15.65), (X0 + q * CH, 6.42, 15.65)
        o = [(p[0] + (.26 if p[0] > cx else -.26) * (abs(p[0] - cx) > .8), 4.14, p[1] + (.26 if p[1] > 15.65 else -.26)) for p in E]
        o[0] = (E[0][0] + q * .2, 4.14, E[0][1] - .1)
        for i in range(1, 4):
            g.dach(D, [o[i], o[i + 1], c0], **k)
        i4, i5 = o[4], o[5]
        g.dach(D, [i4, i5, (X0 + q * CH, 4.14, 18.22), c1, c0], **k)
        g.dach(D, [o[1], c0, c1, (X0 + q * CH, 4.9, ZH), (X0 + q * HB, 4.9, ZH), o[0]], **k)
        # schmaler Anbau am Zwischenjoch mit Pultdach
        x = 8.85 + .26 if q > 0 else -9.97 - .26
        g.dach(D, [(x, 4.14, ZE - .8), (x, 4.14, ZH + .25), (X0 + q * HB, 5.30, ZH + .25), (X0 + q * HB, 5.30, ZE - .8)], **k)
        zz = 10.36 if q > 0 else 10.29
        fuge(g, B, [(x - q * .26, 3.6, zz), (x - q * .26, 4.14, zz), (X0 + q * HB, 5.3, zz), (X0 + q * HB, 3.6, zz)], (0, 0, -1), **W1)
        xw = x - q * .26                                     # Wandstück bis zum ersten Pfeiler, über dessen Kaffgesims
        fuge(g, S, [(xw, 3.68, zz), (xw, 3.68, 10.62), (xw, 4.14, 10.62), (xw, 4.14, zz)], (q, 0, 0), **SAND)


# ---------------------------------------------------------------- Zusammenbau
def kollision(g):
    P, _ = ring()
    g.kol([(5.3, ZW), (-6.42, ZW), (-6.42, -18.15), (-8.78, -18.15), (-10.2, -16.9), (-10.2, -15.0), (-9.2, ZA), (XG, ZA), (XG, ZH), (XS, ZH), (XS, -12.0), (5.3, -12.0)], UK, 13.5)
    g.kol([(11.3, TZ + 4.02), (11.3, ZW), (3.2, ZW), (3.2, TZ + 4.02)], UK, 13.5)
    g.kol(quadrat(TX, TZ, RT), 13.5, 34.0)
    for z in PS + (ZE,):
        g.kol(vor(XS, z, 1.49), UK, 10.0)
    for z in PG + (ZE,):
        g.kol(vor(XG, z, 1.33), UK, 10.0)
    g.kol(CP, UK, 4.5)
    g.kol([(TU[0] + 2.1 * math.cos(t), TU[1] + 2.1 * math.sin(t)) for t in np.radians(np.linspace(180, -180, 11))[:-1]], UK, 6.0)
    for i in range(3):
        b = 1.95 + .46 * i
        g.boden([(11.5, TZ + b), (11.55 + .72 + .40 * i, TZ + b), (11.55 + .72 + .40 * i, TZ - b), (11.5, TZ - b)], .42 - .20 * i)


def ziegelbild(P, N):
    """Backstein: unter den Gesimsen und am Turm oben dunkler, am Sockel Spritzwasser"""
    d = np.interp(P[:, 1], [.9, 1.6, 2.8, 12.4, 13.2, 13.6, 26.0, 28.4], [.14, .05, 0, 0, .05, 0, .02, .08])
    return d + .05 * np.clip(-N[:, 0], 0, 1) + .05 * np.clip(-N[:, 2], 0, 1)


def bau():
    g = Geo()
    erdgeschoss(g)
    langseiten(g)
    westgiebel(g)
    westportal(g)
    anbauten(g)
    daecher(g)
    dachreiter(g)
    turm(g)
    portal(g)
    chor(g)
    chorkranz(g)
    farbbild(g, B, ziegelbild)
    if not lmlib.GROB:
        kollision(g)
    return g


def umriss():
    """Umrissstufe ab 600 m: geschlossene Körper, Öffnungen als Felder"""
    g = Geo()
    k, d, h = dict(ash=0, age=.44), dict(ash=0, age=.35), dict(ash=0, age=.45)

    def wand(P, y0, y1, mat=B, **q):
        for a, b in zip(P[:-1], P[1:]):
            w = Wand([a, b])
            g.rect(w, 0, w.L, y0, y1, 0, mat, **(q or k))
    # Schiff
    y = lambda X: FI - (FI - KY) * X / KI if X <= KI else KY - (KY - TV) * (X - KI) / (HB - KI)
    for q, CC, VV in ((1, CS[::-1], (ZA,) + PS[::-1] + (ZE,)), (-1, CG, (ZA,) + PG[1:] + (ZE,))):
        p = lambda X, t, z: (X0 + q * X, t, z)
        g.dach(D, [p(0, FI, ZW), p(0, FI, ZE), p(XZ, ZF, ZE), p(XZ, ZF, ZA), p(XZ, ZF, ZW)], **d)
        g.dach(D, [p(XZ, ZF, ZW), p(XZ, ZF, ZA), p(6.0, 14.0, ZA), p(6.0, 14.0, ZW)], **d)
        for c, a, b in zip(CC, VV[:-1], VV[1:]):
            for v in (a, b):
                g.dach(D, [p(HB, ZF, c), p(XZ, ZF, c), p(HB, TV, v)], **d)
            w = Wand([(X0 + q * HB, b), (X0 + q * HB, a)][::q])
            m = abs((b if q > 0 else a) - c)
            giebelwand(g, w, [(0, TV), (m, ZF), (w.L, TV)], UK, (), 0, B, **k)
            g.rect(w, 0, w.L, 3.7, 4.3, .10, MO, ash=0, age=.8)
            g.rect(w, m - 2.0, m + 2.0, 4.9, 8.7, .08, GL, age=0, ash=0)
            g.scheibe(w, m, 10.72, [(1.9, .08), (0, .081)], 8, S, **h)
        Z = [ZA] + list(CC) + [ZE]
        for i, v in enumerate(VV):
            g.dach(D, [p(XZ, ZF, Z[i]), p(XZ, ZF, Z[i + 1]), p(HB, TV, v)], **d)
        fuge(g, B, [p(0, 11, ZE), p(0, FI, ZE), p(KI, KY, ZE), p(HB, TV, ZE), p(HB, 11, ZE)], (0, 0, 1), **k)
        t = ZH - ZE
        g.dach(D, [p(HB, 11.0, ZE), p(HB, 11.0, ZH), p(HB - t, 14.0, ZE)], **d)
        g.dach(D, [p(HB, 11.0, ZH), p(4.4, 11.0, ZH), p(4.4, 14.0, ZE), p(HB - t, 14.0, ZE)], **d)
        wand([(X0 + q * 4.55, ZH), (X0 + q * HB, ZH), (X0 + q * HB, ZE)][::q], UK, 11.0)
        for z in (PS if q > 0 else PG) + (ZE,):
            w = Wand([(X0 + q * HB, z + 2 * q), (X0 + q * HB, z - 2 * q)])
            prisma(g, w, 2, .5, 1.2, UK, .5, .66, 9.6, B, **k)
            prisma(g, w, 2, .5, .66, 9.6, .5, .1, 11.2, MO, ash=0, age=.9)
    w = Wand([(5.32, ZW), (-6.42, ZW)])
    giebelwand(g, w, [(0, 14.2), (5.95, FI), (w.L, 14.2)], UK, (), 0, B, **k)
    giebelkante_f = [(0, 14.2), (5.95, FI + .3), (w.L, 14.2)]
    g.sweep(S, giebelkante_f, [(.2, -.3), (.2, .15), (-.2, .15)], w=w, plane='v', **DU)
    g.box(w, 5.45, 6.45, FI, FI + 1.45, -.4, .2, S, faces='flrt', **DU)
    g.scheibe(w, 5.95, 9.93, [(3.6, .06), (2.7, .07)], 12, S, **h)
    g.scheibe(w, 5.95, 9.93, [(2.7, .08), (0, .081)], 12, 'GlasMilch', age=0, ash=0)
    g.rect(w, 2.7, 9.2, 15.7, 17.9, .06, S, ash=0, age=.85)
    g.rect(w, 2.7, 9.2, 5.0, 6.6, .06, S, **h)
    g.rect(w, 0, w.L, 3.7, 4.3, .10, MO, ash=0, age=.8)
    v = Wand([(1.36, ZW - .55), (-2.68, ZW - .55)])
    giebelwand(g, v, [(0, 3.6), (2.02, 6.0), (4.04, 3.6)], UK, (), 0, BO, ash=0, age=.35)
    g.rect(v, 1.2, 2.84, .4, 2.7, .05, 'TuerDunkel', age=0, ash=0)
    wand([(-6.42, ZW), (-6.42, ZA), (XG, ZA)], UK, 13.4)
    # Anbau und Rundtreppe
    A = [(-6.42, -18.15), (-8.78, -18.15), (-10.09, -17.10), (-10.35, -15.10), (-9.22, ZA)]
    wand(A, UK, 6.5)
    for a, b in zip(A[:-1], A[1:]):
        g.dach(D, [(a[0], 6.5, a[1]), (b[0], 6.5, b[1]), (-8.38, 10.4, -16.25)], **d)
    q = [(TU[0] + 2.1 * math.cos(t), TU[1] + 2.1 * math.sin(t)) for t in np.radians(np.linspace(117, 0, 5))]
    wand(q, UK, 5.65)
    for a, b in zip(q[:-1], q[1:]):
        g.dach(D, [(a[0], 5.65, a[1]), (b[0], 5.65, b[1]), (TU[0], 10.9, TU[1] - .5)], **d)
    # Turm
    wand([(11.3, TZ + 4.02), (11.3, ZW), (5.3, ZW)], UK, 4.2, BO, ash=0, age=.4)
    wand([(9.0, TZ + 4.02), (11.3, TZ + 4.02)], UK, 4.2, BO, ash=0, age=.4)
    for a, y0, y1 in ((3.5, 4.0, 13.2), (3.05, 13.2, 17.1)):
        for w in seiten(quadrat(TX, TZ, a)):
            g.rect(w, 0, w.L, y0, y1, 0, B, **k)
    dach_ring(g, MO, [(quadrat(TX, TZ, 3.5), 13.2), (quadrat(TX, TZ, 3.05), 14.0)], ash=0, age=.9)
    g.poly(MO, [(x, 4.2, z) for x, z in quadrat(TX, TZ, 4.4, 4.02)], n=(0, 1, 0), ash=0, age=.9)
    for w in seiten(quadrat(TX, TZ, 2.75)):
        m = 2.75
        g.poly(B, [punkt(w, s, y_, 0) for s, y_ in ((0, 17.1), (2 * m, 17.1), (2 * m, 28.35), (m + 1.13, 28.35), (m, 30.45), (m - 1.13, 28.35), (0, 28.35))], n=(w.n[0][0], 0, w.n[0][1]), ash=0, age=.62)
        for q in (-1, 1):
            g.rect(w, *sorted((m + q * m, m + q * 2.0)), 17.1, 28.3, .05, S, ash=0, age=.92)
            g.rect(w, m + q * .55 - .42, m + q * .55 + .42, 18.2, 23.5, .06, 'LadenBraun', ash=0, age=1)
            g.dach(D, [punkt(w, m + q * 1.16, 28.35, .1), punkt(w, m, 30.5, .1), punkt(w, m, 30.5, -.55)], **d)
        g.scheibe(w, m, 25.45, [(1.0, .08), (0, .081)], 10, 'Zifferblatt', age=0, ash=0)
        g.lathe(S, w.xz(m, 0), [(.12, 30.4), (.12, 31.4), (.34, 31.6), (.05, 32.3)], 4, **DU)
    Q = lambda a: quadrat(TX, TZ, a)
    dach_ring(g, D, [(Q(2.92), 28.35), (Q(2.44), 29.6), (Q(2.02), 32.5)], **d)
    for w in seiten(Q(1.92)):
        g.rect(w, 0, w.L, 32.45, 34.0, 0, D, **d)
        for y0, y1 in ((32.4, 32.65), (33.7, 34.05)):
            g.rect(w, -.1, w.L + .1, y0, y1, .1, GR, ash=0, age=.35)
    g.poly(GR, [(x, 34.05, z) for x, z in Q(2.02)], n=(0, 1, 0), ash=0, age=.4)
    a = lambda r: lmlib.achteck(r, None, (TX, TZ))
    dach_ring(g, D, [(a(1.66), 34.02), (a(.44), 48.30)], **d)
    alt, lmlib.GROB = lmlib.GROB, .3
    fernprofil(g, GR, (TX, TZ), [(.54, 48.3), (.30, 50.3), (.12, 52.9)], 6, ash=0, age=.35)
    kugel(g, (TX, TZ), 53.14, .32)
    g.lathe(GR, (TX, TZ), [(.06, 53.3), (.02, 54.1)], 4, ash=0, age=.35)
    for x in (-1, 1):
        for z in (-1, 1):
            e = (TX + x * 1.27, TZ + z * 1.27)
            dach_ring(g, D, [(quadrat(TX + x * 1.13, TZ + z * 1.13, .55), 34.04), (quadrat(*e, .12), 38.25)], **d)
            fernprofil(g, GR, e, [(.18, 38.2), (.05, 40.6)], 4, ash=0, age=.35)
    # Dachreiter
    c = (X0 - .03, 8.05)
    a = lambda r: lmlib.achteck(r, None, c)
    dach_ring(g, D, [(a(1.0), 21.0), (a(.84), 24.0)], **d)
    dach_ring(g, GR, [(a(.84), 24.0), (a(.80), 25.55)], ash=0, age=.4)
    dach_ring(g, D, [(a(.86), 25.52), (a(.20), 31.65)], **d)
    fernprofil(g, GR, c, [(.24, 31.62), (.05, 34.6)], 5, ash=0, age=.35)
    kugel(g, c, 34.78, .2)
    lmlib.GROB = alt
    # Portal
    w = Wand([(11.55, TZ + 3.36), (11.55, TZ - 3.36)])
    giebelwand(g, w, [(0, 3.86), (3.36, 7.6), (6.72, 3.86)], UK, (), 0, BO, ash=0, age=.35)
    o = Spitz(3.36, 3.9, .48, 3.34, .556, n=8)
    s = o.ss()
    g.between(w, s, o.lo(s), o.hi(s), .05, S, ash=0, age=.35)
    g.rect(w, 2.4, 4.3, .48, 2.95, .08, 'TuerBlau', age=0, ash=0)
    for q in (0, 1):
        z = TZ + 3.36 * (1 - 2 * q)
        g.dach(MO, [(11.55, 3.86, z), (11.55, 7.6, TZ), (9.8, 7.6, TZ), (9.8, 3.86, z)], ash=0, age=.9)
    # Chor
    P = chorring(CH)
    wand(P, 4.0, 14.1)
    for i, (a, b) in enumerate(zip(P[:-1], P[1:])):
        w = Wand([a, b])
        m = w.L / 2 if i in (1, 2, 3) else 4.3 if i == 0 else w.L - 4.3
        g.rect(w, m - .9, m + .9, 6.0, 11.4, .06, GL, age=0, ash=0)
    R = [(x, 14.14, z) for x, z in chorring(CH + .26)]
    sp, an = (X0, 21.0, 16.75), (X0, 20.92, ZE - .1)
    for t in ([R[0], R[1], sp, an], [R[1], R[2], sp], [R[2], R[3], sp], [R[3], R[4], sp], [R[4], R[5], an, sp]):
        g.dach(D, t, **d)
    for w in seiten(quadrat(-1.75, 12.75, .48)):
        g.rect(w, 0, w.L, 17.4, 22.0, 0, B, **k)
    C = [(-9.97, 10.3)] + CP[:-1] + [(8.85, 12.95), (8.85, 10.36)]
    wand(C, UK, 4.15)
    I = P[1:5]
    A = [(X0 - 5.98, 18.42), (X0 - 2.92, 21.50), (X0 + 2.92, 21.50), (X0 + 5.98, 18.42)]
    for i in range(3):
        g.dach(D, [(A[i][0], 4.14, A[i][1]), (A[i + 1][0], 4.14, A[i + 1][1]), (I[i + 1][0], 5.55, I[i + 1][1]), (I[i][0], 5.55, I[i][1])], **d)
    for q in (-1, 1):
        x0, x1, c = X0 + q * 10.4, X0 + q * CH, (X0 + q * 8.0, 6.42, 15.65)
        e = (x1, 6.42, 15.65)
        g.dach(D, [(x0, 4.14, 13.4), (x0, 4.14, 17.9), c], **d)
        for z in (13.4, 18.1):
            g.dach(D, [(x0, 4.14, z), c, e, (x1, 4.14, z)], **d)
        g.dach(D, [(X0 + q * 9.5, 4.14, 10.3), (X0 + q * 9.5, 4.14, 13.5), (X0 + q * HB, 5.3, 13.5), (X0 + q * HB, 5.3, 10.3)], **d)
    farbbild(g, B, ziegelbild)
    return g
