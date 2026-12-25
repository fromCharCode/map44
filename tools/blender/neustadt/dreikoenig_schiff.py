"""Dreikönigskirche, Schiff: beide Langseiten mit Eckpfeilern, Ziegeldach mit Gauben, Westaltan mit Balustrade."""
from dreikoeniglib import *

INFO = info("dreikoenig_schiff.glb", "Dreikönigskirche, Kirchenschiff mit Langseiten, Dach und Gauben. Seitenportale nach zwei Schrägfotos, Dachfenster nach dem Blick vom Turm der Kreuzkirche.")
ALT = .20
HL = 1.50                                                   # halbe Breite der Seitenportale


def langseite(g, i, seed):
    w = R.w[i]
    al = ALT + (.05 if i == NORD else 0)
    loecher, ops = [Loch(ganz=(s_(i, 0) - HL, s_(i, 0) + HL))], []
    for u in AX_L:
        loecher.append(eg_fenster(g, w, s_(i, u), alt=al))
    for u in AX_L + [0]:
        ops.append(hohes_fenster(g, w, s_(i, u), alt=al))
    quaderwand(g, w, 0, w.L, loecher, alt=al + .05, seed=seed, rand=(0, w.L))
    # Putzflächen zwischen den Pilastern
    x = sorted([s_(i, -L + 2.2), s_(i, L - 2.2)] + [s_(i, q * 19.1 + e * .72) for q in (-1, 1) for e in (-1, 1)])
    for a, b in zip(x[::2], x[1::2]):
        putzfeld(g, i, a, b, [o for o in ops if a < o.c < b])
    seitenportal(g, w, s_(i, 0), al)
    for u in (-25.7, -11.5, 11.5, 25.7):
        regenrohr(g, w, s_(i, u))


def seitenportal(g, w, s, alt):
    """flache Rahmung mit Rundbogen, der hohe Schlussstein trägt den verkröpften Gurt; zwei Wandlaternen"""
    K = dict(age=alt + .05, ash=0)
    yb = 1.35
    o = Op(s, 1.52, yb, 4.62, 'arch', n=12)
    d = .10
    g.fenster(w, o, .62, d=d, frame=[(.30, 0), (.30, .06), (.24, .08), (.20, .04), (.06, .03), (.04, .06), (0, .05)], glas=None, holz=None, **K)
    g.panel(w, s - HL, s + HL, SO, GU, [Op(s, 1.52, SO, 4.62, 'arch', n=12)], d=d, **K)
    for q in (-1, 1):
        a, b = sorted((s + q * .76, s + q * (HL + .02)))
        g.box(w, a, b, FUSS, SO, 0, d + .10, faces='flrt', **K)
        x = s + q * HL
        g.box(w, x - .001, x + .001, SO, GU, -.03, d, faces='lr', **K)
    # Tür mit Oberlicht
    zz = d - .62
    tuer(g, w, s, 1.46, yb, 4.10, zz, 2, 3, 'TuerDunkel')
    g.box(w, s - .76, s + .76, 4.10, 4.26, zz, zz + .10, 'TuerDunkel', faces='ftb', **N0)
    r0, g.raum = g.raum, FOYER
    ol = Op(s, 1.52, 4.26, 4.62, 'arch', n=12)
    x = ol.ss()
    g.between(w, x, np.full_like(x, 4.26), ol.hi(x), zz + .02, 'GlasHaus', age=0, ash=0)
    g.raum = r0
    for t in (30, 60, 90, 120, 150):
        c, q = math.cos(math.radians(t)), math.sin(math.radians(t))
        n = np.array([-q, c]) * .018
        A, Z = np.array([s, 4.28]), np.array([s + .74 * c, 4.62 + .74 * q])
        g.sweep('TuerDunkel', [tuple(Z), tuple(A)], [(.018, 0), (.018, .05), (-.018, .05), (-.018, 0)], w=w, plane='v', base=zz + .02, **N0)
    g.box(w, s - .76, s + .76, .9, yb, -.5, .42, age=alt + .3, ash=0)                                     # Schwelle
    # Schlussstein und Gurtstück
    schlussstein(g, w, s, 5.28, GU + .02, .62, .40, d=.16, alt=alt + .05, d0=d)
    g.box(w, s - .62, s + .62, GO - .02, 7.42, 0, .30, c=.02, **K)
    g.box(w, s - .78, s + .78, 7.42, 7.52, 0, .38, c=.02, age=alt + .14, ash=0)
    for q in (-1, 1):
        laterne(g, w, s + q * 1.86, 3.55, .0)


def laterne(g, w, s, y, d):
    """schmiedeeiserner Wandarm mit sechseckiger Laterne"""
    if lmlib.GROB:
        return
    vor, g.grp = g.grp, 'nah'
    p = lambda q: [(w.xz(s, a)[0], b, w.xz(s, a)[1]) for a, b in q]
    g.tube('Eisen', p([(.02, y - .75), (.06, y - .45), (.18, y - .20), (.36, y - .08), (.50, y - .06)]), .018, 6, **N0)
    g.tube('Eisen', p([(.02, y - .16), (.25, y - .15), (.36, y - .08)]), .014, 6, **N0)
    x, z = w.xz(s, .50)
    g.lathe('Eisen', (x, z), [(.02, y - .10), (.05, y - .06), (.05, y - .02), (.12, y), (.12, y + .03)], 6, **N0)
    g.lathe('Milchglas', (x, z), [(.105, y + .03), (.165, y + .38)], 6, **N0)
    g.lathe('Eisen', (x, z), [(.19, y + .37), (.20, y + .41), (.13, y + .52), (.05, y + .60), (.05, y + .64), (.03, y + .68), (0, y + .76)], 6, **N0)
    for i in range(6):
        t = math.radians(60 * i)
        g.tube('Eisen', [(x + .107 * math.cos(t), y + .03, z + .107 * math.sin(t)), (x + .168 * math.cos(t), y + .38, z + .168 * math.sin(t))], .009, 4, **N0)
    g.grp = vor


# ---------------------------------------------------------------- Dach
E, WR = .62, -24.80                                         # Überstand der Traufe, westlicher Fuß des Daches
AU, AY = .95, DO + 1.05                                     # Aufschiebling: Tiefe und Oberkante
K0 = (-16.40, 25.60, 7.10)                                  # Rechteck am Dachknick
FI, FY = (-11.60, 21.20), 38.0
NEIG = (KN - AY) / (B + E - AU - K0[2])


def dachtiefe(y):
    """Abstand der Dachfläche von der Traufwand nach innen in Höhe y (Langseiten)"""
    return -E + (AU * (y - DO) / (AY - DO) if y < AY else AU + (y - AY) / NEIG)


def dachtiefe_ost(y):
    n = (KN - AY) / (L + E - AU - K0[1])
    return -E + (AU * (y - DO) / (AY - DO) if y < AY else AU + (y - AY) / n)


def dachflaechen(g):
    K = dict(age=.34, ash=1)
    r = lambda u0, u1, v, y: [(u0, y, v), (u1, y, v), (u1, y, -v), (u0, y, -v)]          # SW, SO, NO, NW
    unten, mitte = r(WR, L + E, B + E, DO), r(WR + .55, L + E - AU, B + E - AU, AY)
    oben, knick = r(K0[0], K0[1], K0[2], KN), r(K0[0] - .16, K0[1] + .16, K0[2] + .16, KN + .60)
    first = [(FI[0], FY, 0), (FI[1], FY, 0), (FI[1], FY, 0), (FI[0], FY, 0)]
    for P, Q in ((unten, mitte), (mitte, oben), (knick, first)):
        for i in range(4):
            j = (i + 1) % 4
            flaeche(g, 'Biber', [P[i], P[j], Q[j], Q[i]], **K)
    # Gesims am Dachknick
    k = [(p[0], p[2]) for p in r(K0[0], K0[1], K0[2], 0)]
    g.sweep('BlechDunkel', k, [(-.05, KN - .12), (.12, KN - .02), (.20, KN + .16), (.22, KN + .36), (.32, KN + .44), (.34, KN + .58), (.05, KN + .64)], closed=True, age=.55, ash=0)
    # Gratziegel und First
    z = lambda a, b, h=.05: [tuple(np.array(a) * (1 - t) + np.array(b) * t + np.array([0, h, 0])) for t in np.linspace(0, 1, 5)]
    for P, Q in ((unten, mitte), (mitte, oben), (knick, first)):
        for i in range(4):
            g.tube('Biber', z(P[i], Q[i]), .13, 7, age=.42, ash=0)
    g.tube('Biber', z(first[0], first[1]), .15, 7, age=.42, ash=0)
    if lmlib.GROB:
        return
    # Schneefang über der Traufe und Leiterhaken am Knick
    vor, g.grp = g.grp, 'nah'
    for (P, Q, h) in ((unten, mitte, .32), (knick, first, .28)):
        f = .75 if P is unten else .06
        ring_ = [np.array(P[i]) * (1 - f) + np.array(Q[i]) * f for i in range(4)]
        for i in ((0, 1, 2) if P is unten else range(4)):
            a, b = ring_[i], ring_[(i + 1) % 4]
            n = int(np.linalg.norm(b - a) / .95)
            for t in np.linspace(0, 1, n + 1):
                p = a + (b - a) * t
                g.tube('Eisen', [tuple(p), tuple(p + np.array([0, h, 0]))], .016, 4, **N0)
            for q in (.45, .95):
                g.tube('Eisen', [tuple(a + np.array([0, h * q, 0])), tuple(b + np.array([0, h * q, 0]))], .014, 4, **N0)
    g.grp = vor


def gauben(g):
    for i in (SUED, NORD):
        w = R.w[i]
        al = .24 if i == SUED else .30
        for u in (-15.4, -7.7, 0, 7.7, 15.4, 22.8):
            steingaube(g, w, s_(i, u), dachtiefe(19.95) + .10, 19.85, 1.34, 20.20, 22.55, .42, dachtiefe, al)
        for k, u in enumerate((-11.55, -3.85, 3.85, 11.55, 19.1)):
            steingaube(g, w, s_(i, u), dachtiefe(27.75) + .10, 27.60, .94, 28.10, 29.65, .28, dachtiefe, al, cols=3, rows=3, lamellen=u == -11.55 and i == SUED)
    w = Wand([(L, B), (L, -B)])
    for v in (-7.8, 7.8):
        steingaube(g, w, B - v, dachtiefe_ost(19.95) + .10, 19.85, 1.34, 20.20, 22.55, .42, dachtiefe_ost, .24)
    steingaube(g, w, B, dachtiefe_ost(27.75) + .10, 27.60, .94, 28.10, 29.65, .28, dachtiefe_ost, .24, cols=3, rows=3)
    # liegende Dachfenster der Südseite
    n = np.array([0, 1 / NEIG, 1.0])
    n /= np.linalg.norm(n)
    f = np.array([0, 1.0, -1 / NEIG])
    f /= np.linalg.norm(f)
    for u in (6.9, 9.9, 12.6, 16.3, 19.7, 23.0, 26.0):
        c = np.array([u, 26.6, B - dachtiefe(26.6)])
        q = lambda a, b, h: tuple(c + np.array([a, 0, 0]) + f * b + n * h)
        X, Y = (.36, .50)
        R4 = [(-X, -Y), (X, -Y), (X, Y), (-X, Y)]
        g.poly('GlasHaus', [q(a, b, .05) for a, b in R4], n=n, age=0, ash=0)
        for j in range(4):
            a, b = R4[j], R4[(j + 1) % 4]
            m = lambda p, e: (p[0] * e, p[1] + math.copysign((e - 1) * .36, p[1]))
            A, B2 = m(a, 1.22), m(b, 1.22)
            g.poly('BlechDunkel', [q(*A, .09), q(*B2, .09), q(*b, .09), q(*a, .09)], n=n, age=.6, ash=0)
            aus = np.array([b[1] - a[1], 0, 0]) + f * (a[0] - b[0])
            aus = aus / np.linalg.norm(aus)
            g.poly('BlechDunkel', [q(*A, -.05), q(*B2, -.05), q(*B2, .09), q(*A, .09)], n=aus, age=.6, ash=0)


def altan(g):
    """flacher Westteil zwischen Dach und Turm, ringsum mit Balustrade"""
    F_ = [(-L - .30, DO - .01, B + .45), (WR + .1, DO - .01, B + .45), (WR + .1, DO - .01, -B - .45), (-L - .30, DO - .01, -B - .45)]
    flaeche(g, BLECH, F_, 3.0, age=.6, ash=0)
    al, y0, y1 = .46, DO - .02, 21.40
    d = -.30
    for i, q in ((SUED, 1), (NORD, -1)):
        w = R.w[i]
        a, b = sorted((s_(i, -L + .55), s_(i, WR - .10)))
        schlitzbruestung(g, w, a, b, y0, y1, d=d, alt=al)
        pfeiler(g, w, s_(i, WR - .10), 1.0, y0, y1, d=d, alt=al)
        k = WE if q > 0 else WA
        w2 = R.w[k]
        e = s_(k, q * (B - .55))
        i_ = s_(k, q * 6.35)
        schlitzbruestung(g, w2, *sorted((e, i_)), y0, y1, d=d, alt=al)
        # Eckpfeiler über Eck
        W_ = Wand([(-L, q * B), (-L + 1, q * B)] if q > 0 else [(-L + 1, q * B), (-L, q * B)])
        pfeiler(g, W_, .56 if q > 0 else 1 - .56, 1.30, y0, y1 + .05, dep=1.30, d=-.56, alt=al)


def bau():
    g = Geo()
    for i, seed in ((SUED, 1), (NORD, 2)):
        langseite(g, i, seed)
    # Eckfelder der Stirnseiten gehören zum Eckpfeiler
    for k, (i, q) in enumerate(((OA, 1), (OE, -1), (WA, -1), (WE, 1))):
        w = R.w[i]
        a, b = sorted((s_(i, q * E1), s_(i, q * B)))
        quaderwand(g, w, a, b, [], alt=ALT + .05, seed=10 + k, rand=(a, b))
    t = t_(SUED, 0)
    n = t_(NORD, 0)
    glieder(g, False, ALT, luecken=[(t - HL - .02, t + HL + .02), (n - HL - .02, n + HL + .02)], gurtvor=[(t - .62, t + .62, .16), (n - .62, n + .62, .16)])
    rinne(g, R.t[OE], R.t[WA + 1])                             # an den Risaliten sitzt statt der Rinne der Giebel
    rinne(g, R.t[WE], R.L + R.t[OA + 1])
    dachflaechen(g)
    gauben(g)
    altan(g)
    kollision(g)
    return g


def kollision(g):
    g.kol([(-L, B), (L, B), (L, -B), (-L, -B)], -1.0, DO)
    for q in (1, -1):
        kasten_(g, q * RIS if q < 0 else L - .1, -RB, -L + .1 if q < 0 else RIS, RB, -1.0, TR)
    a, k = AU, (KN - AY) / 3
    for i in range(3):                                         # Dach als Stufen
        y = AY + k * i
        f = dachtiefe(y + k * .5)
        kasten_(g, WR + 1.0 + i * 2.6, -B + f, L - f, B - f, y - 1.5, y + k)
    kasten_(g, -14, -4, 23, 4, KN - .5, 36.6)


ANSICHTEN = {
    'suedost': ansicht((58, 1.7, 46), (18, 13, 8), 56, (120, 38)), 'langseite': ansicht((14, 1.7, 34), (8, 10, 15), 66, (170, 40)),
    'nah': ansicht((26, 1.7, 21.5), (28.4, 4.2, 15), 74, (150, 35)), 'portal': ansicht((3.0, 1.7, 21), (0, 4.0, 15), 66, (150, 35)), 'dach': ansicht((40, 34, 46), (4, 24, 6), 54, (150, 45)),
}
