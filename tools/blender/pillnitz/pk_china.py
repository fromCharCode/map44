"""Chinesischer Pavillon von 1804 im Chinesischen Garten: Wandkasten mit Säulenhallen auf drei Seiten, geschweiftes Kupferdach mit
Schnabelecken, Laternenaufsatz mit gebogter Traufe und Drachenfahne. Rahmen: Mitte des Katasterumrisses, +z blickt zum Teich.
Maße aus einem Foto (Rest 3 Bildpunkte), geeicht am Kataster (Wandecken 3,14 und 4,35) und am DOM1 (Traufe 21,9, Terrasse 16,49).
Angenommen: rechte Seite als Spiegelbild, Rückseite ohne Öffnungen (steht an der Parkmauer), Rücktiefe der Seitenhallen auf 0,4 m"""
from pillib import *

INFO = info('pk_china.glb', 'Chinesischer Pavillon im Schlosspark Pillnitz', x=10026.78, z=4452.91, yaw=-40.75, boden=15.75, flut=.3)
TE, WX, WZ = 16.49, 3.14, 4.35                                   # Terrasse, halbe Wandlängen
SF = [(-3.12, 6.08), (-1.05, 6.08), (1.05, 6.08), (3.12, 6.08)]   # vordere Säulenreihe
SZ = (4.1, 2.05, 0.0, -2.0)                                      # seitliche Säulenreihe bei x = 5,15
SX = 5.15
LZ, LH, LR = 1.0, 2.10, 2.72                                     # Laterne: Mitte, halbe Breite, Traufe
HELL, GELB, BLAU, UNTEN = 'PiHell', 'PiOckerHell', 'PiBlauHell', 'PiUntersicht'
PROF = [(0, 0), (.16, .05), (.32, .15), (.48, .33), (.64, .62), (.80, 1.02), (.92, 1.36), (1.0, 1.58)]


def saeule_(g, x, z):
    g.lathe('PiWeiss', (x, z), [(.27, TE), (.27, TE + .13), (.24, TE + .15)], 8, a0=22.5, a1=382.5, age=.5, ash=0)
    g.lathe('PiWeiss', (x, z), [(.24, TE + .15), (.25, TE + .19), (.235, TE + .23), (.195, TE + .26), (.19, TE + .32), (.188, TE + 2.2), (.172, 21.52)], 12, age=.35, ash=0)
    if not lmlib.GROB:
        g.poly('PiWeiss', [(x + .24 * math.cos(a), TE + .15, z - .24 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 9)[:-1]], n=(0, 1, 0), age=.5, ash=0)
    w = Wand([(x - 1, z), (x + 1, z)])
    g.box(w, .84, 1.16, 21.50, 21.70, -.16, .16, 'PiWeiss', faces='flr', age=.3, ash=0)


def gebaelk(g, a, b):
    """Rautengitter und Rundholm zwischen zwei Säulen, darunter die abgewinkelten Hänger"""
    w = Wand([a, b])
    m = dict(age=.25, ash=0)
    g.box(w, .15, w.L - .15, 21.03, 21.17, -.06, .06, HELL, **m)
    if lmlib.FLACH:
        g.box(w, .1, w.L - .1, 21.17, 21.70, -.02, .02, GELB, faces='f', **m)
        return
    k = max(2, int(round((w.L - .4) / .34)))
    f = (w.L - .4) / k
    for i in range(-2, k):                                           # sich kreuzende Leisten über zwei Felder
        for q in (0, 1):
            s0, s1 = .2 + f * i, .2 + f * (i + 2)
            y0, y1 = 21.17, 21.68
            u0, u1 = max(0, (.2 - s0) / (s1 - s0)), min(1, (w.L - .2 - s0) / (s1 - s0))
            if q:
                y0, y1 = y1, y0
            P = [(s0 + (s1 - s0) * u, y0 + (y1 - y0) * u) for u in (u0, u1)]
            if P[1][0] - P[0][0] < .05:
                continue
            for d in (.02 if q else -.02,):
                S = np.array([P[0][0], P[1][0], P[1][0], P[0][0]])
                Y = np.array([P[0][1] - .032, P[1][1] - .032, P[1][1] + .032, P[0][1] + .032])
                for nn in (1, -1):
                    V, N = w.map(S, Y, np.full(4, d), np.tile([0, 0, float(nn)], (4, 1)))
                    F = [(0, 1, 2), (0, 2, 3)] if nn > 0 else [(0, 2, 1), (0, 3, 2)]
                    g.add(HELL, V, N, np.stack([S, Y], 1), F, **m)
    if lmlib.GROB:
        return
    for s, r in ((.17, 1), (w.L - .17, -1)):
        P = [w.xz(s, 0), w.xz(s + r * .42, 0)]
        g.tube(HELL, [(*P[0][:1], 20.80, P[0][1]), (P[1][0], 20.80, P[1][1]), (P[1][0], 21.05, P[1][1])], .055, 6, **m)


def rahmen_(g, w, s0, s1, y0, y1, mat=GELB, b=.05, d=.02, u=0.0):
    if not lmlib.GROB:
        g.sweep(mat, [(s0, y0), (s0, y1), (s1, y1), (s1, y0)], [(b, u), (b, d), (0, d), (0, u)], w=w, plane='v', closed=True, age=.25, ash=0)


def maeander(g, w, s0, s1, y):
    """Schlüsselband unter dem Fries"""
    if lmlib.GROB:
        return
    n = max(1, int(round((s1 - s0) / .42)))
    f = (s1 - s0) / n
    for i in range(n):
        s = s0 + f * i
        for a, b, c, d in ((0, f, .24, .28), (.04, .08, 0, .24), (.04, .24, 0, .04), (.20, .24, .04, .15), (.30, .34, .06, .24)):
            g.box(w, s + a, s + b, y + c, y + d, 0, .018, GELB, faces='f', age=.25, ash=0)


def waende(g):
    f = Wand([(-WX, WZ), (WX, WZ)])
    c = WX
    # Türöffnung mit abgeschrägten oberen Ecken
    K = [(-.84, TE), (-.84, 19.32), (-.40, 19.86), (.40, 19.86), (.84, 19.32), (.84, TE)]
    m = dict(age=.25, ash=0)
    g.rect(f, 0, c - .84, TE - .1, 21.72, 0, BLAU, **m)
    g.rect(f, c + .84, 2 * c, TE - .1, 21.72, 0, BLAU, **m)
    g.between(f, c + np.array([-.84, -.40, .40, .84]), np.array([19.32, 19.86, 19.86, 19.32]), np.full(4, 21.72), 0, BLAU, **m)
    P = [(c + s, y) for s, y in K]
    g.sweep('PiFlieseBlau', P, [(.24, 0), (.24, .06), (.20, .07), (.02, .02), (0, 0), (-.10, -.30)], w=f, plane='v', caps=True, age=.1, ash=0)
    g.sweep(GELB, P, [(.30, 0), (.30, .07), (.24, .07)], w=f, plane='v', age=.25, ash=0)
    g.rect(f, c - .76, c + .76, TE + .16, 19.02, -.30, 'PiTuerFlieder', **N0)
    g.between(f, c + np.array([-.76, -.36, .36, .76]), np.full(4, 19.02), np.array([19.30, 19.80, 19.80, 19.30]), -.30, 'GlasHaus', **N0)
    if not lmlib.GROB:
        g.box(f, c - .76, c + .76, 18.98, 19.12, -.30, -.24, 'PiTuerFlieder', faces='ftb', **N0)
        g.box(f, c - .02, c + .02, TE + .16, 18.98, -.30, -.27, 'PiTuerFlieder', faces='flr', **N0)
        for q in (-1, 1):
            for y0, y1 in ((TE + .32, 17.55), (17.75, 18.85)):
                rahmen_(g, f, c + min(q * .12, q * .64), c + max(q * .12, q * .64), y0, y1, 'PiTuerFlieder', .04, -.27, -.30)
                rahmen_(g, f, c + min(q * .26, q * .50), c + max(q * .26, q * .50), (y0 + y1) / 2 - .16, (y0 + y1) / 2 + .16, 'PiTuerFlieder', .025, -.28, -.30)
    g.box(f, c - 1.15, c + 1.15, TE, TE + .16, -.3, .16, 'PiSandGrau', age=.5, ash=0)
    # gelbe Lisenen und Felder
    for a, b in ((0, .22), (1.62, 1.88), (2 * c - 1.88, 2 * c - 1.62), (2 * c - .22, 2 * c)):
        g.box(f, a, b, TE, 21.40, 0, .025, GELB, faces='flr', **m)
    g.box(f, 0, 2 * c, 21.36, 21.72, 0, .03, GELB, faces='fb', **m)
    for a, b in ((.34, 1.50), (2 * c - 1.50, 2 * c - .34)):
        rahmen_(g, f, a, b, TE + .75, 21.24)
        rahmen_(g, f, a, b, TE + .12, TE + .62)
        maeander(g, f, a + .12, b - .12, 20.80)
    rahmen_(g, f, 2.0, 2 * c - 2.0, 20.36, 21.24)
    maeander(g, f, 2.12, 2 * c - 2.12, 20.82)
    # Seiten und Rückwand
    for P in ([(WX, WZ), (WX, -WZ)], [(-WX, -WZ), (-WX, WZ)]):
        w = Wand(P)
        o = Op(w.L / 2, .52, 17.62, 19.20, 'kiel', .62)
        g.fenster(w, o, .24, frame=[(.12, 0), (.12, .04), (0, .04)], mat=GELB, glas='GlasHaus', holz='PiRahmenHell', cols=2, rows=5, bar=.03, rahmen=.05, sill=False, **m)
        lochwand(g, w, 0, w.L, TE - .1, 21.72, [o], mat=BLAU, **m)
        for a in (0, 2.10, w.L - 2.32, w.L - .22):
            g.box(w, a, a + .22, TE, 21.40, 0, .025, GELB, faces='flr', **m)
        g.box(w, 0, w.L, 21.36, 21.72, 0, .03, GELB, faces='fb', **m)
        for a, b in ((.36, 1.96), (2.46, w.L - 2.46), (w.L - 1.96, w.L - .36)):
            rahmen_(g, w, a, b, TE + .75 if b - a < 2 else TE + .14, 21.24)
            maeander(g, w, a + .14, b - .14, 20.80)
    w = Wand([(WX, -WZ), (-WX, -WZ)])
    g.rect(w, 0, w.L, TE - .8, 21.72, 0, BLAU, **m)


def feld_(g, mat, E, L, y0, heb, n, unten=False, prof=PROF):
    """Dachfeld zwischen Traufe E (zwei Punkte) und Laternenkante L. heb = Anhebung der beiden Traufecken"""
    E, L = np.array(E, float), np.array(L, float)
    u = np.linspace(0, 1, (3 if lmlib.FLACH else max(3, n // 2) if lmlib.GROB else n) + 1)
    pr = np.array(prof if not lmlib.GROB else prof[::2] + ([prof[-1]] if len(prof) % 2 == 0 else []))
    lg = np.linalg.norm(E[1] - E[0])
    V = np.zeros((len(pr), len(u), 3))
    for i, (s, h) in enumerate(pr):
        a, b = E[0] + (L[0] - E[0]) * s, E[1] + (L[1] - E[1]) * s
        x = a[None] * (1 - u[:, None]) + b[None] * u[:, None]
        w0, w1 = np.maximum(0, 1 - u * lg / 1.9) ** 2, np.maximum(0, 1 - (1 - u) * lg / 1.9) ** 2
        V[i, :, 0], V[i, :, 2] = x[:, 0], x[:, 1]
        V[i, :, 1] = y0 + h + (1 - s) ** 5 * (heb[0] * w0 + heb[1] * w1)
    if len(u) > 1 and np.linalg.norm(L[1] - L[0]) < 1e-6:
        V[-1, :, :] = V[-1, :1, :]
        V[-1, 1:, 0] += 1e-5 * np.arange(1, len(u))
    du, ds = np.gradient(V, axis=1), np.gradient(V, axis=0)
    N = np.cross(du, ds)
    N /= np.maximum(1e-9, np.linalg.norm(N, axis=-1, keepdims=True))
    N = np.where(N[..., 1:2] < 0, -N, N)
    r = (E[1] - E[0]) / lg
    U = np.stack([V[..., 0] * r[0] + V[..., 2] * r[1], np.broadcast_to(np.concatenate([[0], np.cumsum(np.hypot(np.diff(pr[:, 0]) * 3.6, np.diff(pr[:, 1])))])[:, None], V.shape[:2])], -1)
    g.grid(mat, V, N, U, age=.3, ash=0)
    return V[0]                                                      # Trauflinie


def dach(g):
    TY = 21.90
    l0, l1 = LZ - LH, LZ + LH
    R, H = (4.30, 7.42), (6.15, 5.55)                                # Schnabelspitzen der Vorder- und der Seitenhalle
    IN, HI = (3.95, 5.25), (5.95, -2.55)
    HB = (3.75, -4.60)
    kanten = []
    F = lambda *a, **k: kanten.append(feld_(g, 'PiKupfer', *a, **k))
    for q in (1, -1):
        s = lambda p: (p[0] * q, p[1])
        E = [((R, IN), ((LH, l1), (LH, l1)), (.42, 0)), ((IN, H), ((LH, l1), (LH, l1)), (0, .42)), ((H, HI), ((LH, l1), (LH, l0)), (.42, .30)), ((HI, (3.95, -2.55)), ((LH, l0), (LH, l0)), (.30, 0)),
             (((3.95, -2.55), HB), ((LH, l0), (LH, l0)), (0, .15))]
        for e, l, h in E:
            e, l = [s(p) for p in e], [s(p) for p in l]
            if q < 0:
                e, l, h = e[::-1], l[::-1], h[::-1]
            F(e, l, TY, h, 10)
    F(((-R[0], R[1]), R), ((-LH, l1), (LH, l1)), TY, (.42, .42), 14)
    F((HB, (-HB[0], HB[1])), ((LH, l0), (-LH, l0)), TY, (.15, .15), 8)
    # Stirnbrett und Untersicht folgen der Trauflinie
    for K in kanten:
        P = [(x, z) for x, y, z in K]
        w = Wand(P)
        s = w.c
        g.between(w, s, K[:, 1] - .24, K[:, 1] + .01, .012, 'PiZinkGrau', age=.35, ash=0)
        mitte = np.array([0.0, LZ])
        I = np.array([np.sign(p) * np.minimum(np.abs(p), [3.0 if abs(p[0]) < 4.4 else 5.1, 9]) for p in np.array(P)])
        I[:, 1] = np.where(np.array(P)[:, 1] > 5.6, 6.0, np.clip(np.array(P)[:, 1], -4.3, 4.2))
        A = np.stack([K[:, 0], K[:, 1] - .235, K[:, 2]], 1)
        B = np.stack([I[:, 0], np.full(len(I), 21.69), I[:, 1]], 1)
        V = np.stack([A, B], 1)
        g.grid(UNTEN, V, np.tile([0, -1.0, 0], V.shape[:2] + (1,)), V[..., [0, 2]], age=.45, ash=0)
    if not lmlib.FLACH:
        for q in (-1, 1):                                            # Grate zu den vier Schnabelspitzen
            for (x, z), h, lz in ((R, .42, l1), (H, .42, l1), (HI, .30, l0)):
                T = [(q * (x + (LH - x) * s), TY + y + h * (1 - s) ** 5 + .015, z + (lz - z) * s) for s, y in PROF]
                g.tube('PiKupfer', T, .035, 5, age=.3, ash=0)
    # Decke der Hallen
    for ring in ([(-3.1, WZ), (-3.1, 6.1), (3.1, 6.1), (3.1, WZ)], [(WX, -2.1), (WX, 4.2), (5.15, 4.2), (5.15, -2.1)], [(-5.15, -2.1), (-5.15, 4.2), (-WX, 4.2), (-WX, -2.1)]):
        g.poly(UNTEN, [(x, 21.69, z) for x, z in ring], n=(0, -1, 0), age=.4, ash=0)


def laterne_(g):
    l0, l1 = LZ - LH, LZ + LH
    E = [(-LH, l1), (LH, l1), (LH, l0), (-LH, l0)]
    g.sweep('PiTuerBraun', E, [(.07, 23.10), (.07, 23.62), (0, 23.66)], closed=True, age=.3, ash=0)
    for i in range(4):
        w = Wand([E[i], E[(i + 1) % 4]])
        ops = []
        for s in (w.L / 2 - .68, w.L / 2 + .68):
            o = Op(s, 1.18, 23.86, 24.42)
            g.fenster(w, o, .10, frame=[(.05, 0), (.05, .02), (0, .02)], mat=HELL, glas='GlasHaus', holz='PiRahmenHell', cols=5, rows=3, bar=.022, rahmen=.03, sill=False, age=.2, ash=0)
            ops.append(o)
        lochwand(g, w, 0, w.L, 23.60, 24.90, ops, mat=HELL, age=.2, ash=0)
        if not lmlib.GROB:                                            # braune Zierrahmen neben den Fenstern
            for s in (.36, w.L - .36):
                P = [(s - .17, 23.80), (s - .11, 23.90), (s - .11, 24.38), (s - .17, 24.48), (s + .17, 24.48), (s + .11, 24.38), (s + .11, 23.90), (s + .17, 23.80)]
                g.sweep('PiTuerBraun', P, [(.018, 0), (.018, .008), (-.018, .008)], w=w, plane='v', closed=True, age=.2, ash=0)
    # Dach mit fünf Bögen je Seite, Rippen von den Bogenspitzen zum Hals
    nb = 5
    k = 1 if lmlib.FLACH else 2 if lmlib.GROB else 6
    pr = [(0, 24.70), (.18, 24.80), (.36, 25.02), (.55, 25.38), (.72, 25.82), (.88, 26.32), (1.0, 26.72)]
    if lmlib.GROB:
        pr = pr[::2]
    for i in range(4):
        a, b = [np.array(p, float) - [0, LZ] for p in (E[i], E[(i + 1) % 4])]
        t = np.linspace(0, 1, nb * k + 1)
        V = np.zeros((len(pr), len(t), 3))
        for j, (s, y) in enumerate(pr):
            for m, u in enumerate(t):
                p = a * (1 - u) + b * u
                n = p / np.linalg.norm(p)
                aus = p * (LR / LH)
                f = abs(math.sin(math.pi * u * nb))                     # 0 an den Spitzen, 1 in der Bogenmitte
                eck = max(0, 1 - min(u, 1 - u) * nb) * .10
                q = aus * (1 - .05 * f) * (1 - s) + n * .26 * s
                V[j, m] = (q[0], y - .20 * f * (1 - s) ** 3 + eck * (1 - s) ** 4 - .03 * f * (1 - s), q[1] + LZ)
        N = np.cross(np.gradient(V, axis=1), np.gradient(V, axis=0))
        N /= np.maximum(1e-9, np.linalg.norm(N, axis=-1, keepdims=True))
        N = np.where(N[..., 1:2] < 0, -N, N)
        L = np.linalg.norm(b - a)
        U = np.stack([np.broadcast_to(t[None] * L, V.shape[:2]), np.broadcast_to(np.array([p[1] for p in pr])[:, None] * 1.4, V.shape[:2])], -1)
        g.grid('PiKupfer', V, N, U, age=.3, ash=0)
        w = Wand([(x, z) for x, _, z in V[0]])
        I = np.array([[p[0], 24.86, p[1] + LZ] for p in (a * (1 - u) + b * u for u in t)])
        W = np.stack([V[0] - [0, .015, 0], I], 1)
        g.grid('PiKupferHell', W, np.tile([0, -1.0, 0], W.shape[:2] + (1,)), W[..., [0, 2]], age=.3, ash=0)
        if not lmlib.GROB:
            for m in range(0, nb * k, k):
                g.tube('PiKupfer', [tuple(V[j, m] + [0, .01, 0]) for j in range(len(pr))], .022, 4, age=.3, ash=0)
    c = (0, LZ)
    g.lathe('PiKupfer', c, [(.27, 26.68), (.25, 26.78), (.17, 26.88), (.15, 27.12), (.21, 27.18), (.21, 27.24), (.10, 27.30), (.03, 27.36)], 12, age=.3, ash=0)
    g.tube('PiEisen', [(0, 27.3, LZ), (0, 28.55, LZ)], .022, 5, **N0)
    drache(g, 0, 27.78, LZ)


def drache(g, x, y, z):
    """Wetterfahne: geflügelter Drache als getriebene Blechfigur, Blick nach +x"""
    m = dict(age=.2, ash=0)
    T = lambda P, R: g.tube('PiKupferHell', [(x + a, y + b, z) for a, b in P], R, 4 if lmlib.GROB else 7, **m)
    T([(-.40, .10), (-.18, .06), (.06, .02), (.22, .10), (.28, .26), (.24, .42), (.30, .54), (.42, .58)], [.05, .09, .11, .10, .07, .055, .06, .05])
    T([(.40, .59), (.50, .56), (.60, .57)], [.06, .04, .012])
    T([(.44, .54), (.56, .47)], [.03, .01])
    T([(-.38, .10), (-.56, .03), (-.68, .12), (-.60, .25), (-.50, .18)], [.055, .045, .04, .03, .01])
    T([(-.62, .24), (-.80, .34), (-.88, .28)], [.03, .03, .008])
    for a in (.0, .16):
        T([(a + .02, .0), (a + .12, -.10), (a + .06, -.20), (a + .18, -.24)], [.045, .035, .025, .02])
    if lmlib.FLACH:
        return
    w = Wand([(x - 1, z), (x + 1, z)])
    F = [(1.10, .16), (1.06, .40), (.86, .62), (.50, .66), (.18, .62), (.34, .52), (.40, .42), (.54, .46), (.62, .34), (.76, .36), (.84, .22), (.96, .22)]
    for d in (.05, -.05):
        P = [(*w.xz(s, d)[:1], y + b, w.xz(s, d)[1]) for s, b in F]
        for nn in (1, -1):
            g.poly('PiKupferHell', P, n=(0, 0, nn), **m)


def brueckengelaender(g, a, b):
    """weißes Holzgeländer mit asymmetrischer Teilung"""
    w = Wand([a, b])
    m = dict(age=.25, ash=0)
    L = w.L
    g.box(w, 0, L, TE + .86, TE + .93, -.04, .04, 'PiWeiss', **m)
    if lmlib.FLACH:
        return
    g.box(w, 0, L, TE + .08, TE + .13, -.02, .02, 'PiWeiss', **m)
    B = [(0, .05, 0, .9), (L - .05, L, 0, .9), (.30, .34, .1, .88), (.30, L * .72, .58, .62), (L * .72 - .04, L * .72, .30, .88), (.62, .66, .1, .60), (.62, L, .28, .32)]
    for p, q, u, v in B:
        if q > p:
            g.box(w, p, min(q, L), TE + u, TE + v, -.02, .02, 'PiWeiss', faces='flrt', **m)
            g.rect(Wand([w.xz(min(q, L), -.02), w.xz(p, -.02)]), 0, min(q, L) - p, TE + u, TE + v, 0, 'PiWeiss', **m)
    p, q = w.xz(0), w.xz(L)
    K = [(p[0], TE, p[1]), (q[0], TE, q[1]), (q[0], TE + .93, q[1]), (p[0], TE + .93, p[1])]
    g.col += [K[0], K[1], K[2], K[0], K[2], K[3], K[0], K[2], K[1], K[0], K[3], K[2]]


def terrasse(g):
    T = [(-5.55, -2.5), (-5.55, 5.72), (-3.62, 5.72), (-3.62, 6.50), (3.62, 6.50), (3.62, 5.72), (5.55, 5.72), (5.55, -2.5)]
    g.sweep('PiMauer', T, [(0, 15.2), (0, TE + .001 if lmlib.FLACH else TE - .16)], age=.7, ash=1, smooth=False)
    g.sweep('PiStein', T, [(0, TE - .16), (.04, TE - .15), (.04, TE)], age=.7, ash=0)
    k = 0 if lmlib.FLACH else .04
    g.poly('PiPlatten', [(x + k * (x > 0) - k * (x < 0), TE, z + k * (z > 0)) for x, z in T], n=(0, 1, 0), age=.6, ash=1)
    g.boden(T, TE)
    g.kol(T, 15.0, TE)
    for i in range(3):
        y, b, z0 = TE - .16 * (i + 1), 3.0 + .36 * i, 6.50 + .36 * i
        w = Wand([(-b, z0 + .36), (b, z0 + .36)])
        g.box(w, 0, 2 * b, y - (.5 if i == 2 else .17), y, -.38 if i else -.36, 0, 'PiMauerDunkel', faces='flrt', age=.6, ash=0)
    K = [(-3.2, TE, 6.5), (3.2, TE, 6.5), (3.2, TE - .60, 7.75), (-3.2, TE - .60, 7.75)]
    g.col += [K[0], K[2], K[1], K[0], K[3], K[2], K[0], K[1], K[2], K[0], K[2], K[3]]


def bau():
    g = Geo()
    g.raum = MUSEUM
    terrasse(g)
    waende(g)
    for x, z in SF + [(q * SX, z) for q in (-1, 1) for z in SZ]:
        saeule_(g, x, z)
        g.kol([(x - .2, z - .2), (x - .2, z + .2), (x + .2, z + .2), (x + .2, z - .2)], TE, 21)
    for a, b in zip(SF[:-1], SF[1:]):
        gebaelk(g, a, b)
    gebaelk(g, (-3.12, WZ), SF[0])
    gebaelk(g, SF[3], (3.12, WZ))
    for q in (-1, 1):
        P = [(q * WX, 4.1)] + [(q * SX, z) for z in SZ]
        for a, b in zip(P[:-1], P[1:]):
            gebaelk(g, *((a, b) if q > 0 else (b, a)))
        brueckengelaender(g, *(((q * 5.40, 5.55), (q * 5.40, SZ[0] - .1)) if q > 0 else ((q * 5.40, SZ[0] - .1), (q * 5.40, 5.55))))
        brueckengelaender(g, *(((q * 3.44, 5.55), (q * 5.40, 5.55)) if q > 0 else ((q * 5.40, 5.55), (q * 3.44, 5.55))))
        for a, b in zip(SZ[:-1], SZ[1:]):
            brueckengelaender(g, *(((q * SX, a - .22), (q * SX, b + .22)) if q > 0 else ((q * SX, b + .22), (q * SX, a - .22))))
    dach(g)
    laterne_(g)
    g.kol([(-WX, -WZ), (-WX, WZ), (WX, WZ), (WX, -WZ)], 15, 23)
    return entdoppeln(g)


def strahler():
    return [((q * 4.4, 16.7, 6.6), 90) for q in (-1, 1)]
