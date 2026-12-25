"""Militärhistorisches Museum: Vorplatz mit Stützmauer, Freitreppe, Belägen, Lichtstelen und Betonbänken.

Grundriss nach dem amtlichen Luftbild, Höhen nach dem Oberflächenmodell: Am Haus liegt der Platz auf 0, er fällt bis zur Mauer auf
-0,56. Unten steigt die Straße von der Treppe nach beiden Seiten an. platz(v) und unten(s, v) stehen gleichlautend in
scripts/moderne_mhm.gd, dort formen sie das Gelände. Geschätzt: Profile der Geländerpfosten, Bankauflagen, Aufbau der Stelen.
"""
from mhlib import *

INFO = info('mh_platz.glb', (0.0, 5.0), zelle=48.0, teilhoehe=99.0, notes='Militärhistorisches Museum, Vorplatz')
W_L, O_L = (-94.5, -6.0), (5.1, 92.0)                       # Rasenfelder
RV0, RV1 = 12.2, 42.0
MAUER_V, KR_A, KR_I = 44.62, 44.75, 44.05                   # Bruchsteinfläche, Vorder- und Hinterkante der Krone
KRONE = -.02
UNTEN = [(-95, -.60), (-90, -.62), (-80, -.91), (-70, -1.40), (-60, -1.93), (-50, -2.53), (-40, -3.09), (-30, -3.55), (-20, -3.85), (-10, -4.02), (0, -4.08), (10, -4.00), (20, -3.85),
         (30, -3.66), (40, -3.15), (50, -2.57), (60, -1.95), (70, -1.43), (80, -.90), (90, -.50), (95, -.35)]
TR_W, TR_O = -8.6, 7.7                                      # Laufbreite der Freitreppe
STUFE, AUFTRITT = .150, .465


def platz(v):
    return -.56 * min(1.0, max(0.0, (v - 8.0) / 32.0))


def unten(s, v):
    return float(np.interp(s, *zip(*UNTEN))) - .035 * max(v - 52.0, 0.0)


# ---------------------------------------------------------------- Beläge
def belag(g, mat, Q, d=0.0, weite=2.4):
    """ebenes Vieleck (s, v), das dem Gefälle des Platzes folgt"""
    if lmlib.GROB:
        weite = 60.0
    n = lambda v: np.array([0, 1.0, .0175 if 8 < v < 40 else 0]) / math.hypot(1, .0175 if 8 < v < 40 else 0)
    for T in konvexe(Q):
        for a, b in ((-200, 8.0), (8.0, 40.0), (40.0, 200)):
            S = schneide(schneide(T, 0, 1, b), 0, -1, -a)
            if len(S) < 3:
                continue
            x, y = [p[0] for p in S], [p[1] for p in S]
            for i in range(math.floor(min(x) / weite), math.ceil(max(x) / weite)):
                Z = schneide(schneide(S, 1, 0, (i + 1) * weite), -1, 0, -i * weite)
                if len(Z) < 3:
                    continue
                for j in range(math.floor(min(y) / weite), math.ceil(max(y) / weite)):
                    K = schneide(schneide(Z, 0, 1, (j + 1) * weite), 0, -1, -j * weite)
                    if len(K) > 2 and abs(inhalt(K)) > 1e-4:
                        g.poly(mat, [(s, platz(v) + d, v) for s, v in K], uv=[(s, v) for s, v in K], n=n((a + b) / 2), **N0)


def viertel(c, r, a0, n=6):
    """Zwickel zwischen Rasenecke und Belag: Punkt der Ecke, dann der Bogen"""
    m = (c[0] + r * math.cos(math.radians(a0)) * math.sqrt(2), c[1] + r * math.sin(math.radians(a0)) * math.sqrt(2))
    w0 = a0 + 180 - 45
    return [c] + [(m[0] + r * math.cos(math.radians(w0 + 90 * i / n)), m[1] + r * math.sin(math.radians(w0 + 90 * i / n))) for i in range(n + 1)]


re = lambda a, b, c, d: [(a, c), (b, c), (b, d), (a, d)]
WEG_W = [(-77.0, RV0), (-62.0, RV0), (-6.0, 32.7), (-6.0, 37.8)]
WEG_O = [(38.4, RV0), (45.2, RV0), (16.0, RV1), (9.7, RV1)]
ECKEN = [((-6.0, RV0), 135), ((5.1, RV0), 45), ((-6.0, RV1), 225), ((5.1, RV1), 315)]


def belaege(g):
    P1, P2 = 'MhPflaster', 'MhWeg'
    # Vorplatz bis an den Sockel, die Vorsprünge des Hauses bleiben frei
    for a, b, v in ((-68.0, -61.0, -80.0), (-61.0, -56.0, -.1), (-56.0, -39.9, 4.8), (-39.9, -15.4, -.1), (-15.4, -10.4, 4.8), (-10.4, -3.4, 6.1), (-3.4, 3.2, 4.9), (3.2, 10.2, 6.1), (10.2, 15.2, 4.8),
                    (15.2, 39.5, -.1), (39.5, 55.7, 4.8), (55.7, 60.8, -.1), (60.8, 67.5, -80.0)):
        belag(g, P1, re(a, b, v, RV0))
    for q in (re(-94.5, -68.0, 4.6, RV0), re(67.5, 92.0, 4.6, RV0), re(W_L[1], O_L[0], RV0, RV1), re(-94.5, 92.0, RV1, KR_I + .1),
              re(-34.6, 34.35, -80.0, -62.0), re(-34.6, -4.0, -62.0, -26.5), re(26.3, 34.35, -62.0, -58.0), [(8.0, -26.5), (34.35, -26.5), (34.35, -46.5)], re(-94.5, -68.0, -78.0, -69.5), re(-61.0, -34.6, -80.0, -67.2),
              re(34.35, 60.8, -80.0, -67.2)):
        belag(g, P1, q)
    belag(g, P1, [(-15.2, KR_I + .1), (15.0, KR_I + .1), (15.0, 48.7), (13.4, 50.4), (-13.8, 50.4), (-15.2, 48.7)])
    belag(g, P2, WEG_W)
    belag(g, P2, WEG_O)
    if lmlib.GROB:
        return
    for c, a in ECKEN:
        belag(g, P1, viertel(c, 2.6, a))
    # Einfassung der Rasenfelder: schmaler Granitbord, zwei Zentimeter über dem Belag
    def bord(Q, zu=False):
        n = len(Q)
        for i in range(n if zu else n - 1):
            a, b = Q[i], Q[(i + 1) % n]
            L = math.dist(a, b)
            if L < .05:
                continue
            w = Wand([a, b])
            m = max(1, math.ceil(L / 8))
            for k in range(m):
                s0, s1 = L * k / m, L * (k + 1) / m
                v0, v1 = w.xz(s0, 0)[1], w.xz(s1, 0)[1]
                h0, h1 = platz(v0) + .02, platz(v1) + .02
                p = lambda s, d, y: (*w.xz(s, d)[:1], y, w.xz(s, d)[1])
                nx, nz = w.n[0]
                g.poly('MhBord', [p(s0, -.08, h0), p(s1, -.08, h1), p(s1, .08, h1), p(s0, .08, h0)], n=(0, 1, 0), **N0)
                for d in (-.08, .08):
                    g.poly('MhBord', [p(s0, d, h0 - .16), p(s1, d, h1 - .16), p(s1, d, h1), p(s0, d, h0)], n=(nx * np.sign(d), 0, nz * np.sign(d)), **N0)
    bogen = lambda i: viertel(*ECKEN[i][:1], 2.6, ECKEN[i][1])[1:]
    bw, bo, uw, uo = (bogen(i) for i in range(4))
    dreh = lambda B, p: B if math.dist(B[0], p) < math.dist(B[-1], p) else B[::-1]
    bord([(-94.5, RV0), WEG_W[0]])
    bord([WEG_W[1]] + dreh(bw, (-20, RV0)) + [WEG_W[2]])
    bord([WEG_W[3]] + dreh(uw, (-6, 30)) + [(-94.5, RV1), (-94.5, RV0)])
    bord([WEG_O[3]] + dreh(uo, (20, RV1)) + dreh(bo, (5.1, 30)) + [WEG_O[0]])
    bord([WEG_O[1], (92.0, RV0), (92.0, RV1), WEG_O[2]])
    bord([WEG_W[0], WEG_W[3]])
    bord([WEG_W[1], WEG_W[2]])
    bord([WEG_O[0], WEG_O[3]])
    bord([WEG_O[1], WEG_O[2]])


# ---------------------------------------------------------------- Mauer
def mauer(g, a, b, nr, enden=(False, False), pfosten=True):
    """Stützmauer von a nach b, von der Straße gesehen links nach rechts: Bruchstein mit leichtem Anlauf, Gesims, Kronenquader, Geländer"""
    w = Wand([a, b])
    L = w.L
    fu = lambda s: unten(w.xz(s, 0)[0], w.xz(s, 0)[1]) - .5
    k = dict(age=.45, ash=1.0)                              # COLOR.g schaltet im Shader die Lagerfugen
    n = max(1, math.ceil(L / (30 if lmlib.GROB else 3.0)))
    y1 = KRONE - .72
    V = lambda s, y, d: (w.xz(s, d)[0], y, w.xz(s, d)[1])
    nx, nz = w.n[0]
    for i in range(n):
        s0, s1 = L * i / n, L * (i + 1) / n
        u0, u1 = fu(s0), fu(s1)
        if lmlib.GROB:
            g.poly('MhMauer', [V(s0, u0, 0), V(s1, u1, 0), V(s1, KRONE, 0), V(s0, KRONE, 0)], uv=[(s0, u0), (s1, u1), (s1, KRONE), (s0, KRONE)], n=(nx, 0, nz), **k)
            continue
        m0, m1 = (u0 + y1) / 2, (u1 + y1) / 2
        dd = lambda y: .045 * (y1 - y)
        for (p, q, r, t) in ((u0, u1, m1, m0), (m0, m1, y1, y1)):
            g.poly('MhMauer', [V(s0, p, dd(p)), V(s1, q, dd(q)), V(s1, r, dd(r)), V(s0, t, dd(t))], uv=[(s0, p), (s1, q), (s1, r), (s0, t)], n=(nx, .045, nz), **k)
    if lmlib.GROB:
        g.poly('MhKrone', [V(0, KRONE, 0), V(L, KRONE, 0), V(L, KRONE, -.6), V(0, KRONE, -.6)], n=(0, 1, 0), age=.5, ash=0)
        return
    g.sweep('MhKrone', [(0, 0), (L, 0)], [(0, y1 - .16), (.09, y1 - .15), (.13, y1 - .07), (.13, y1), (.05, y1 + .01)], w=w, smooth=False, age=.55, ash=0)
    # Kronenquader wechseln zwischen altem dunklem und ersetztem hellem Stein
    z = random.Random(nr * 31 + 7)
    m = max(1, round(L / 1.16))
    x = 0.0
    br = [.85 + .3 * z.random() for _ in range(m)]
    f = L / sum(br)
    for i, bq in enumerate(br):
        bq *= f
        alt = z.choice((.12, .30, .55, .72, .85, .92))
        d = .08 + .012 * z.random()
        ho = KRONE - .012 * z.random()
        g.box(w, x + .004, x + bq - .004, y1, ho, -.60 - .01 * z.random(), d, 'MhKrone', faces='flrtb', c=.028, age=alt, ash=0)
        x += bq
    if pfosten:
        gelaender(g, w, enden)
    g.kol([w.xz(0, .1), w.xz(L, .1), w.xz(L, -.6), w.xz(0, -.6)], min(fu(0), fu(L)), KRONE)


def gelaender(g, w, enden):
    """einfacher Rohrholm auf gedrehten Gusspfosten mit Kugel"""
    L = w.L
    n = max(1, round(L / 2.35))
    y = KRONE + .50
    vor, g.grp = g.grp, 'nah'
    for i in range(n + 1):
        if (i == 0 and enden[0]) or (i == n and enden[1]):
            continue
        s = min(max(L * i / n, .10), L - .10)
        x, z = w.xz(s, -.26)
        g.lathe('MhGuss', (x, z), [(.105, KRONE - .01), (.105, KRONE + .03), (.085, KRONE + .05), (.050, KRONE + .10), (.030, KRONE + .17), (.026, KRONE + .30), (.040, KRONE + .33), (.044, KRONE + .36),
                                   (.036, KRONE + .39), (.050, KRONE + .44), (.062, y), (.052, y + .045), (.026, y + .07), (0, y + .075)], 10, **N0)
    a, b = w.xz(0, -.26), w.xz(L, -.26)
    g.tube('MhRohr', [(a[0], y, a[1]), (b[0], y, b[1])], .024, 8, **N0)
    g.grp = vor


PODEST_W = [(-15.33, KR_A - .02), (-15.33, 48.85), (-13.95, 50.55), (TR_W - .62, 50.55)]
PODEST_O = [(TR_O + .62, 50.55), (13.25, 50.55), (15.13, 48.75), (15.13, KR_A - .02)]


def mauern(g):
    mauer(g, (-87.2, MAUER_V), (-15.33, MAUER_V), 1)
    mauer(g, (15.13, MAUER_V), (85.4, MAUER_V), 2)
    for i, (a, b) in enumerate(zip(PODEST_W, PODEST_W[1:])):
        mauer(g, a, b, 3 + i, (True, False))
    for i, (a, b) in enumerate(zip(PODEST_O, PODEST_O[1:])):
        mauer(g, a, b, 7 + i, (False, True))
    if lmlib.GROB:
        return
    # Köpfe an beiden Enden
    for s, r in ((-87.2, -1), (85.4, 1)):
        w = Wand([(s, KR_I), (s, KR_A)]) if r < 0 else Wand([(s, KR_A), (s, KR_I)])
        g.rect(w, 0, w.L, -2.0, KRONE - .02, 0, 'MhKrone', age=.6, ash=0)


# ---------------------------------------------------------------- Freitreppe
def treppe(g):
    """25 Stufen mit Zwischenpodest, seitlich fallende Wangen aus Quadern, zwei Geländer auf den Stufen"""
    y = platz(50)
    v = 51.25
    fr = Wand([(TR_W, 0), (TR_O, 0)])
    L = fr.L
    kanten = []                                             # (v, Höhe) der Vorderkanten für Handläufe und Kollision
    k = lambda i: dict(age=.25 + .3 * ((i * 7919) % 13) / 13, ash=0)
    belag(g, 'MhStufe', [(TR_W, 50.4), (TR_O, 50.4), (TR_O, v), (TR_W, v)], .0)
    kanten.append((v, y))
    if lmlib.GROB:
        for a, b, ya, yb in ((v, v + 17 * AUFTRITT, y, y - 17 * STUFE), (v + 17 * AUFTRITT, v + 17 * AUFTRITT + 3, y - 17 * STUFE, y - 17 * STUFE), (v + 17 * AUFTRITT + 3, v + 25 * AUFTRITT + 3, y - 17 * STUFE, y - 25 * STUFE)):
            n = np.array([0, b - a, ya - yb])
            g.poly('MhStufe', [(TR_W, ya, a), (TR_O, ya, a), (TR_O, yb, b), (TR_W, yb, b)], n=n / np.linalg.norm(n), age=.4, ash=0)
    for i in range(25):
        breit = 1.0 if i >= 23 else 0.0
        if not lmlib.GROB:
            w = Wand([(TR_W - breit, v), (TR_O + breit, v)])
            # Trittstufe mit kleiner Schattenkante
            g.sweep('MhStufe', [(0, 0), (w.L, 0)], [(-.02, y - STUFE), (-.02, y - .035), (.015, y - .03), (.015, y - .006), (.006, y)], w=w, smooth=False, **k(i))
        t = AUFTRITT + (3.0 if i == 16 else 0) if i < 24 else 0
        y -= STUFE
        if t and not lmlib.GROB:
            for a, b in rasten_(TR_W - breit, TR_O + breit, 2.7):
                g.poly('MhStufe', [(a, y, v - .02), (b, y, v - .02), (b, y, v + t + .006), (a, y, v + t + .006)], uv=[(a, v), (b, v), (b, v + t), (a, v + t)], n=(0, 1, 0), **k(i + int(a * 10)))
        v += t
        kanten.append((v, y))
    hoehe = lambda x: float(np.interp(x, [50.4, 51.25, 51.25 + 17 * AUFTRITT, 54.25 + 17 * AUFTRITT, 54.25 + 25 * AUFTRITT], [platz(50)] * 2 + [platz(50) - 17 * STUFE] * 2 + [platz(50) - 25 * STUFE]))
    # Wangen
    v1 = 61.6
    for r, s in ((-1, TR_W), (1, TR_O)):
        a, b = (s, 50.55), (s, v1)
        innen = Wand([a, b]) if r < 0 else Wand([b, a])
        aussen = Wand([(s + r * .62, v1), (s + r * .62, 50.55)]) if r < 0 else Wand([(s + r * .62, 50.55), (s + r * .62, v1)])
        n = 1 if lmlib.GROB else 11
        z = random.Random(5 + r)
        for i in range(n):
            va, vb = 50.55 + (v1 - 50.55) * i / n, 50.55 + (v1 - 50.55) * (i + 1) / n
            ya = KRONE - (hoehe(50.4) - hoehe(va)) - .02 * i / n
            yb = KRONE - (hoehe(50.4) - hoehe(vb)) - .02 * (i + 1) / n
            alt = dict(age=z.choice((.2, .4, .6, .8)), ash=0)
            x0, x1 = sorted((s, s + r * .62))
            u = unten(s, vb) - .5
            nn = np.array([0, vb - va, ya - yb])
            g.poly('MhKrone', [(x0, ya, va), (x1, ya, va), (x1, yb, vb), (x0, yb, vb)], n=nn / np.linalg.norm(nn), **alt)
            for x, q in ((s, -r), (s + r * .62, r)):
                g.poly('MhMauer' if q == r else 'MhKrone', [(x, u, va), (x, u, vb), (x, yb, vb), (x, ya, va)], uv=[(va, u), (vb, u), (vb, yb), (va, ya)], n=(q, 0, 0), age=alt['age'], ash=1.0)
        yb = KRONE - (hoehe(50.4) - hoehe(v1)) - .02
        u = unten(s, v1) - .5
        x0, x1 = sorted((s, s + r * .62))
        g.poly('MhKrone', [(x0, u, v1), (x1, u, v1), (x1, yb, v1), (x0, yb, v1)], n=(0, 0, 1), age=.4, ash=0)
        # Eckpfeiler am Fuß, dazwischen ein kurzes Gitter
        pv = 64.6
        w = waende_um(s + r * .31 - .33, s + r * .31 + .33, pv - .33, pv + .33)
        yp = hoehe(pv) + 1.02
        for x in w:
            g.rect(x, 0, x.L, unten(s, pv) - .5, yp - .1, 0, 'MhKrone', age=.25, ash=0)
        deckel(g, 'MhKrone', eck(s + r * .31 - .38, s + r * .31 + .38, pv - .38, pv + .38), yp)
        if not lmlib.GROB:
            for x in waende_um(s + r * .31 - .38, s + r * .31 + .38, pv - .38, pv + .38):
                g.rect(x, 0, x.L, yp - .1, yp, 0, 'MhKrone', age=.3, ash=0)
            deckel(g, 'MhKrone', eck(s + r * .31 - .38, s + r * .31 + .38, pv - .38, pv + .38), yp - .1, False)
            handlauf(g, [(s + r * .31, hoehe(x) + .1, x) for x in (v1 + .05, 62.3, pv - .36)], .72)
            g.kol(eck(x0, x1, 50.55, v1), u, KRONE - 1.0)
            g.kol(eck(s + r * .31 - .33, s + r * .31 + .33, pv - .33, pv + .33), u, yp)
    if lmlib.GROB:
        return
    for s in (-5.7, 4.95):                                  # zweimal je Lauf ein Stabgeländer auf den Stufen
        handlauf(g, [(s, hoehe(x), x) for x in (51.35, 51.25 + 17 * AUFTRITT)], .95, .3)
        handlauf(g, [(s, hoehe(x), x) for x in (54.35 + 17 * AUFTRITT, 54.25 + 25 * AUFTRITT)], .95, .3)
    R = lambda x: hoehe(x) + .01
    for a, b in zip((51.25, 51.25 + 17 * AUFTRITT, 54.25 + 17 * AUFTRITT), (51.25 + 17 * AUFTRITT, 54.25 + 17 * AUFTRITT, 54.25 + 25 * AUFTRITT)):
        q = [(TR_W - .1, R(a), a), (TR_O + .1, R(a), a), (TR_O + .1, R(b), b), (TR_W - .1, R(b), b)]
        g.col += [q[0], q[1], q[2], q[0], q[2], q[3]]


def rasten_(a, b, w):
    n = max(1, round((b - a) / w))
    return [(a + (b - a) * i / n, a + (b - a) * (i + 1) / n) for i in range(n)]


def handlauf(g, P_, h, stab=.13):
    """Geländer aus Rundstahl entlang eines Linienzugs; P_ sind die Fußpunkte"""
    vor, g.grp = g.grp, 'nah'
    g.tube('MhRohr', [(x, y + h, z) for x, y, z in P_], .021, 8, **N0)
    g.tube('MhRohr', [(x, y + .12, z) for x, y, z in P_], .012, 5, **N0)
    for a, b in zip(P_, P_[1:]):
        L = math.dist(a, b)
        n = max(1, round(L / stab))
        for i in range(n + 1):
            p = [a[j] + (b[j] - a[j]) * i / n for j in range(3)]
            g.tube('MhRohr', [(p[0], p[1] - .02 if i % 4 == 0 else p[1] + .12, p[2]), (p[0], p[1] + h, p[2])], .012 if i % 4 else .019, 5, **N0)
    g.grp = vor


# ---------------------------------------------------------------- Ausstattung
STELEN = [(-91.0, 15.2), (-69.5, 15.2), (-49.0, 15.0), (-28.5, 15.0), (-8.0, 15.0), (6.4, 15.0), (26.5, 15.0), (47.5, 15.0), (68.0, 15.0), (89.0, 15.0), (-7.8, 38.6), (6.4, 38.6)]
STELEN_U = [(-75.0, 57.3), (-54.5, 57.3), (-37.5, 57.0), (-12.7, 57.0), (11.4, 56.6), (35.0, 56.4), (53.0, 56.2)]
POLLER = [(s, 12.75) for s in (-55.7, -47.2, -38.6, -21.6, -13.1, 12.8, 21.2, 29.6, 55.4, 63.8, 72.2, 80.6)] + [(s, 41.55) for s in (-80.5, -64.8, -49.5, -34.0, -20.5, 20.5, 34.0, 49.2, 64.0, 79.5)]
BAENKE = [(-76.5, -68.7), (-61.0, -53.2), (-46.0, -38.3), (38.4, 45.6), (52.8, 60.3), (67.6, 75.4)]
MASTEN = [(51.0, 22.0), (54.5, 22.5), (57.7, 23.0), (61.2, 23.6)]


def stele(g, s, v, y):
    """Lichtstele: Vierkantrohr, oben ein offener Rahmen mit leuchtendem Kern"""
    b, h0, h1 = .095, 4.15, 5.95
    for w in waende_um(s - b, s + b, v - b, v + b):
        g.rect(w, 0, w.L, y - .3, y + h0, 0, 'MhStele', **N0)
    deckel(g, 'MhStele', eck(s - b, s + b, v - b, v + b), y + h0)
    for w in waende_um(s - b, s + b, v - b, v + b):
        g.rect(w, 0, w.L, y + h1, y + h1 + .12, 0, 'MhStele', **N0)
    deckel(g, 'MhStele', eck(s - b, s + b, v - b, v + b), y + h1 + .12)
    c = .045
    for w in waende_um(s - c, s + c, v - c, v + c):
        g.rect(w, 0, w.L, y + h0, y + h1, 0, 'MhLicht', **N0)
    if lmlib.GROB:
        return
    deckel(g, 'MhStele', eck(s - b, s + b, v - b, v + b), y + h1, False)
    for i in (-1, 1):
        for j in (-1, 1):
            for w in waende_um(*sorted((s + i * b, s + i * (b - .022))), *sorted((v + j * b, v + j * (b - .022)))):
                g.rect(w, 0, w.L, y + h0, y + h1, 0, 'MhStele', **N0)
    vor, g.grp = g.grp, 'nah'
    for w in waende_um(s - b - .001, s + b + .001, v - b - .001, v + b + .001)[:1]:
        g.rect(w, .035, w.L - .035, y + .55, y + .98, .001, 'MhKante', **N0)
    g.grp = vor
    lampe(s + .5, y + 5.2, v + .5, 130)
    lampe(s - .5, y + 5.2, v - .5, 130)


def poller(g, s, v, y):
    if lmlib.GROB:
        return
    b = .08
    for w in waende_um(s - b, s + b, v - b, v + b):
        g.rect(w, 0, w.L, y - .2, y + .62, 0, 'MhStele', **N0)
        g.rect(w, .0, w.L, y + .86, y + .96, 0, 'MhStele', **N0)
        g.rect(w, .025, w.L - .025, y + .62, y + .86, -.025, 'MhLicht', **N0)
        for a in (0, w.L - .02):
            g.rect(w, a, a + .02, y + .62, y + .86, 0, 'MhStele', **N0)
    deckel(g, 'MhStele', eck(s - b, s + b, v - b, v + b), y + .62)
    deckel(g, 'MhStele', eck(s - b, s + b, v - b, v + b), y + .96)
    lampe(s, y + .75, v + .35, 16)


def bank(g, a, b):
    """weißer Betonblock aus drei Stücken, darauf zwei Sitzauflagen aus Leisten"""
    y = platz(42)
    w = Wand([(a, 42.15), (b, 42.15)])
    L = w.L
    for i, (s0, s1, h) in enumerate(((0, L * .42, .42), (L * .42 + .012, L * .56, .40), (L * .56 + .012, L, .44))):
        g.box(w, s0, s1, y - .15, y + h, -.55, 0, 'MhBeton', faces='flrtb', c=0 if lmlib.GROB else .012, **N0)
        if lmlib.GROB or i == 1:
            continue
        m = (s0 + s1) / 2
        for p, q in ((m - 1.02, m - .02), (m + .04, m + 1.04)):
            for k in range(9):
                d = -.50 + k * .05
                g.box(w, p, q, y + h + .018, y + h + .042, d, d + .034, 'MhLeiste', faces='flrt', **N0)
            for x in (p + .12, q - .12):
                g.box(w, x - .02, x + .02, y + h, y + h + .018, -.49, -.07, 'MhStele', faces='flr', **N0)
    if not lmlib.GROB:
        g.kol([w.xz(s, d) for s, d in ((0, 0), (L, 0), (L, -.55), (0, -.55))], y - .1, y + .45)


def schildmauer(g):
    """lange Betonmauer, von 1,35 m am Eingang auf Kniehöhe fallend, am Weg unterbrochen"""
    a, b = (14.0, 15.9), (60.0, 23.0)
    w = Wand([a, b])
    h = lambda s: 1.35 - 1.05 * s / w.L
    y = lambda s: platz(w.xz(s, 0)[1])
    for s0, s1 in ((0, 17.4), (23.6, w.L - 8.0)):
        n = 1 if lmlib.GROB else 4
        for i in range(n):
            p, q = s0 + (s1 - s0) * i / n, s0 + (s1 - s0) * (i + 1) / n
            E = lambda s, d, t: (w.xz(s, d)[0], t, w.xz(s, d)[1])
            nx, nz = w.n[0]
            for d, r in ((0, 1), (-.34, -1)):
                g.poly('MhBeton', [E(p, d, y(p) - .2), E(q, d, y(q) - .2), E(q, d, y(q) + h(q)), E(p, d, y(p) + h(p))], n=(nx * r, 0, nz * r), **N0)
            g.poly('MhBeton', [E(p, 0, y(p) + h(p)), E(q, 0, y(q) + h(q)), E(q, -.34, y(q) + h(q)), E(p, -.34, y(p) + h(p))], n=(0, 1, 0), **N0)
        tx, tz = w.t[0]
        for s, r in ((s0, -1), (s1, 1)):
            g.poly('MhBeton', [E(s, 0, y(s) - .2), E(s, -.34, y(s) - .2), E(s, -.34, y(s) + h(s)), E(s, 0, y(s) + h(s))], n=(tx * r, 0, tz * r), **N0)
        if not lmlib.GROB:
            g.kol([w.xz(s, d) for s, d in ((s0, 0), (s1, 0), (s1, -.34), (s0, -.34))], y(s1) - .2, y(s0) + h(s1))
    if not lmlib.GROB:
        for i, t in enumerate(('MILITÄR', 'HISTORISCHES', 'MUSEUM')):
            br = sum(schriftbreite(c) for c in t) * .17 - .24 * .17
            schrift(g, w, .28 + br / 2, y(1.0) + .93 - i * .27, .17, t, .006, mat='MhStele', dick=.17)


def schriftbreite(c):
    import akademielib
    return akademielib.ABC[c][0] + .24


def ausstattung(g):
    if lmlib.FLACH:
        return
    for s, v in STELEN:
        stele(g, s, v, platz(v))
    for s, v in STELEN_U:
        stele(g, s, v, unten(s, v))
    for s, v in POLLER:
        poller(g, s, v, platz(v))
    for a, b in BAENKE:
        bank(g, a, b)
    schildmauer(g)
    for s, v in MASTEN:
        y = platz(v)
        g.lathe('MhRohr', (s, v), [(.09, y - .2), (.09, y + .4), (.075, y + 4), (.045, y + 9.6), (.06, y + 9.62), (.06, y + 9.7), (0, y + 9.72)], 6 if lmlib.GROB else 12, **N0)


def kollision(g):
    """Beläge als Fläche der Physik, sie liegen sechs Zentimeter über dem Gelände"""
    for a, b in ((-94.5, 92.0),):
        for v0, v1 in ((4.6, 8.0), (8.0, 40.0), (40.0, KR_I)):
            q = [(a, platz(v0), v0), (b, platz(v0), v0), (b, platz(v1), v1), (a, platz(v1), v1)]
            g.col += [q[0], q[1], q[2], q[0], q[2], q[3]]
    g.boden([(-15.2, KR_I), (15.0, KR_I), (15.0, 48.7), (13.4, 50.4), (TR_O, 50.4), (TR_O, 51.3), (TR_W, 51.3), (TR_W, 50.4), (-13.8, 50.4), (-15.2, 48.7)], platz(48))
    g.boden(re(-68.0, 67.5, -80.0, 4.6), 0.0)


def strahler():
    return lampen_ort(LAMPEN, INFO['mitte'])


def bau():
    LAMPEN.clear()
    g = Geo()
    belaege(g)
    mauern(g)
    treppe(g)
    ausstattung(g)
    if not lmlib.GROB:
        kollision(g)
    return an_ort(g, INFO['mitte'])
