"""Sächsische Staatskanzlei, Nordseite des Mittelbaus: Rundbau, zwei Risalite mit Kronenaufsätzen und Goldtafeln, Felsenbrunnen."""
from kanzleilib import *
from akademielib import schrift

INFO = info("kanzlei_nord.glb", "Sächsische Staatskanzlei, Rundbau und Risalite an der Archivstraße mit Felsenbrunnen. Maße aus einem entzerrten Frontfoto (Rest der Kamera 3,4 Bildpunkte).")
VR, UA, UI = -17.2, 13.24, 7.42                             # Risalit: Flucht, Außen- und Innenkante
CR, RR = -14.59, 7.94                                       # Rundbau: Mittelpunkt (v) und Halbmesser
A0 = math.degrees(math.acos((CR - VR) / RR))                # halber Öffnungswinkel bis zur Risalitflucht
AR = 10.15                                                  # Fensterachse der Risalite
AG, AF = 46.0, 41.3                                         # Winkel der seitlichen Achsen: Erdgeschoss, Bogenfenster
PIL = (22.3, 59.5)                                          # Winkel der Wandpfeiler


def rund(d=0.0, n=60):
    t = np.radians(np.linspace(A0, -A0, n + 1))
    return Wand([((RR + d) * math.sin(a), CR - (RR + d) * math.cos(a)) for a in t], glatt=True, ds=.42)


def sw_(a):
    """Lauflänge auf der Rundwand zu einem Winkel (positiv = Osten)"""
    return math.radians(A0 - a) * RR


def rundbau(g, alt):
    w = rund()
    L = w.L
    U = [ug_fenster(g, w, sw_(a), 1.40 if a == 0 else 1.25, 4.02, 5.15, .36, alt=alt + .06) for a in (AG, 0, -AG)]
    E = [eg_fenster(g, w, sw_(a), 1.72 if a == 0 else 1.60, 7.42, 9.66, .42, alt=alt, kopf='sk_maske_a' if a == 0 else 'sk_maske_b') for a in (AG, 0, -AG)]
    quader(g, w, 0, L, U, UGZ, alt + .10, 401)
    quader(g, w, 0, L, E, EGZ, alt, 402)
    P = w.teil(0, L)
    for pr in (SOCKEL, SBAND, GURT):
        g.sweep('Stone', P, pr, age=alt + .14, ash=0)
    # Brüstung mit Konsolstein unter jedem Fenster
    g.sweep('Stone', P, [(.05, 11.5), (.05, 12.30), (.10, 12.36), (.20, 12.44), (.22, 12.56), (.0, 12.62)], age=alt + .10, ash=0)
    ops = []
    for a in (AF, 0, -AF):
        s = sw_(a)
        block(g, w, s - .34, s + .34, 11.55, 12.60, 0, .34, alt + .14, faces='flrt', c=.03)
        ops.append(fenster2(g, w, Op(s, 3.0, 14.68, 17.84, 'seg', 1.36, n=16), d=-.24, dep=.36, frame=[(.26, 0), (.26, .05), (.18, .08), (.0, .05)], alt=alt, kp=.62, sp=8, ob=5, un=(), raum=1, raster=7))
        for k in (-1, 1):
            o = Op(s + k * .84, 1.16, 12.66, 13.58, 'seg', .42, n=8)
            ops.append(fenster2(g, w, o, d=-.24, dep=.30, frame=FASG, alt=alt, kp=.5, sp=4, ob=3, un=(), raum=1, raster=2))
        block(g, w, s - 1.62, s + 1.62, 14.46, 14.66, -.24, -.06, alt + .14, faces='flrtb')
        # Archivolte und hoher Schlussstein im rechteckigen Blendfeld
        o = Op(s, 3.0, 14.68, 17.84, 'seg', 1.36, n=16)
        g.sweep('Stone', o.contour(w.ds), [(.62, 0), (.62, .10), (.54, .15), (.30, .15), (.27, .07)], w=w, plane='v', base=-.24, caps=True, age=alt + .04, ash=0)
        schlussstein(g, w, s, 19.06, 20.55, 1.0, .66, d=.36, alt=alt + .06, d0=-.24)
        f = [(s - 2.02, 12.62), (s - 2.02, 20.72)] + [(s + x, 20.72) for x in np.linspace(-1.6, 1.6, 9)] + [(s + 2.02, 20.72), (s + 2.02, 12.62)]
        g.sweep('Stone', f, [(.10, 0), (.08, .06), (0, .06), (-.05, .0), (-.05, -.24)], w=w, plane='v', age=alt + .06, ash=0)
        # Entlastungsbogen aus Keilsteinen über dem Blendfeld
        if not lmlib.GROB:
            for i in range(9):
                x0, x1 = s - 1.7 + 3.4 * i / 9, s - 1.7 + 3.4 * (i + 1) / 9
                e = lambda x: s + (x - s) * 1.10
                stein(g, w, [(x0, 20.95), (x1, 20.95), (e(x1), 21.62), (e(x0), 21.62)], -.01, .025, age=alt + .03 * (i % 3))
    # Wandfläche: im Blendfeld zurück, sonst außen
    F = [(sw_(a) - 2.02, sw_(a) + 2.02) for a in (AF, 0, -AF)]
    for a, b in F:
        lochwand(g, w, a, b, 12.55, 20.74, [o for o in ops if a < o.c < b], d=-.24, age=alt, ash=1)
        g.panel(w, a, b, 20.72, 23.3, [], age=alt, ash=1)
    x = [0] + [v for f in F for v in f] + [L]
    for a, b in zip(x[::2], x[1::2]):
        g.panel(w, a, b, 12.55, 23.3, [], age=alt, ash=1)
    # Wandpfeiler mit Sockel und Kapitellplatte
    vor = []
    for a in (PIL[1], PIL[0], -PIL[0], -PIL[1]):
        s = sw_(a)
        h = .74 if abs(a) < 40 else .62
        vor.append((s, 2 * h, .22))
        g.box(w, s - h, s + h, 12.55, 21.9, 0, .22, 'Stone', faces='flr', age=alt, ash=1)
        block(g, w, s - h - .06, s + h + .06, 11.52, 12.68, 0, .32, alt + .10, c=.02)
    K = kropf(w, vor)
    g.sweep('Stone', K, [(0, 21.84), (.04, 21.88), (.05, 21.98), (.0, 22.02), (0, 22.22), (.05, 22.28), (.10, 22.40), (.12, 22.54), (0, 22.60)], age=alt + .10, ash=0)
    g.sweep('Stone', K, [(0, 22.6), (.03, 22.62), (.03, 22.86), (.07, 22.90), (.07, 22.98), (0, 23.02), (0, 23.22), (.06, 23.28), (.14, 23.42), (.18, 23.46), (.18, 23.56), (.52, 23.64), (.56, 23.68), (.56, 23.84), (.64, 23.98),
                         (.70, 24.08), (.70, 24.16), (-.1, 24.26)], age=alt + .14, ash=0)
    # Attika mit Pfeilern und Deckplatte
    Q = rund(-.10)
    P = Q.teil(0, Q.L)
    f = Q.L / L
    K = kropf(Q, [(s * f, b, .16) for s, b, _ in vor])
    g.sweep('Stone', K, [(.06, 24.2), (.06, 24.42), (0, 24.48), (0, 25.28), (.05, 25.32), (.12, 25.40), (.13, 25.52), (.05, 25.60), (-.42, 25.62), (-.44, 25.5), (-.40, 24.35)], age=alt + .22, ash=0)
    R_ = [(-UI + .02, 24.38, -15.4)] + [(-x, 24.38, z) for x, z in rund(-.45, 30).p] + [(UI - .02, 24.38, -15.4)]
    g.poly('Zink', R_, n=(0, 1, 0), age=.5, ash=0)


def kleinkonsole(g, w, s, y0, y1, br, d, alt):
    konsole(g, w, s, y0, y1, br, d, age=alt)
    if not lmlib.GROB:
        block(g, w, s - br / 2 - .03, s + br / 2 + .03, y0 - .10, y0, 0, .10, alt + .1, faces='flrb')


def risalit_(g, q, alt, zeilen, zeichen):
    w = nord(q * UI, q * UA, VR)
    m = sn(w, q * AR)
    L = w.L
    ug = ug_fenster(g, w, m, 1.44, 4.22, 5.36, .36, alt=alt + .06)
    eg = eg_fenster(g, w, m, 1.66, 7.70, 10.02, .42, alt=alt)
    quader(g, w, 0, L, [ug], UGZ, alt + .10, 410 + q, (0, L))
    quader(g, w, 0, L, [eg], EGZ, alt, 412 + q, (0, L))
    a = og_fenster(g, w, m, 1.72, 13.0, 16.1, 'giebel', alt=alt)
    b = og_fenster(g, w, m, 1.72, 18.45, 21.5, '', alt=alt)
    block(g, w, m - 1.5, m + 1.5, 12.0, 12.78, 0, .10, alt + .05)
    feld(g, w, 0, L, GO, 24.4, [a, b], alt=alt)
    ea = sn(w, q * UA)
    vor = []
    for c, h in ((sn(w, q * 12.60), .60), (sn(w, q * 7.98), .54)):
        g.box(w, c - h, c + h, 12.5, 23.0, 0, .22, 'Stone', faces='flr', age=alt + .02, ash=1)
        block(g, w, c - h - .05, c + h + .05, 11.52, 12.6, 0, .32, alt + .10, c=.02)
        vor.append((c, 2 * h, .22))
    # Außenseite bis zum Nordflügel
    sw = kopfwand(q, VR, -12.2, UA)
    quader(g, sw, 0, sw.L, [], UGZ, alt + .10, 414 + q, (0, sw.L))
    quader(g, sw, 0, sw.L, [], EGZ, alt, 416 + q, (0, sw.L))
    c = sw.L / 2
    ops = [fenster2(g, sw, Op(c, 1.2, a_, b_), dep=.28, frame=FASG, alt=alt) for a_, b_ in ((13.0, 16.1), (18.45, 21.5))]
    feld(g, sw, 0, sw.L, GO, 24.9, ops, alt=alt)
    s2 = kopfwand(q, VR + .02, -13.6, AR + 2.98)
    feld(g, s2, 0, s2.L, 24.6, 29.2, [], alt=alt + .10)
    if not lmlib.GROB:                                         # Rückseite über dem Dach
        g.rect(Wand([s2.xz(s2.L, -.25), s2.xz(0, -.25)]), 0, s2.L, 24.6, 29.3, 0, 'PutzWeiss', age=.4, ash=0)
    zug(g, [s2.xz(0, 0), s2.xz(s2.L, 0)], [(0, 25.95), (.10, 26.0), (.16, 26.12), (.16, 26.24), (0, 26.30)], alt=alt + .2)
    zug(g, [s2.xz(0, 0), s2.xz(s2.L, 0)], [(0, 29.1), (.12, 29.14), (.40, 29.3), (.42, 29.42), (-1.2, 29.6)], alt=alt + .24)
    K = kropf(w, vor)
    S_ = [(q * UA, -12.0), (q * UA, VR)] if q > 0 else [(q * UA, VR), (q * UA, -12.0)]
    U_ = [S_[0], S_[1], w.xz(L, 0)] if q > 0 else [w.xz(0, 0), S_[0], S_[1]]
    KU = ([S_[0]] + K) if q > 0 else (K + [S_[1]])
    for pr in (SOCKEL, SBAND, GURT):
        zug(g, U_, pr, alt=alt + .14)
    zug(g, KU, [(0, 22.9), (.04, 22.94), (.05, 23.04), (0, 23.08), (0, 23.28), (.05, 23.34), (.12, 23.50), (.12, 23.62), (0, 23.68), (.03, 23.7), (.03, 23.98), (0, 24.02)], alt=alt + .10)
    zug(g, KU, heb(KRANZ, 24.22), alt=alt + .14)
    zug(g, KU, [(.745, 24.74), (.78, 24.78), (.78, 24.86), (-.3, 24.92)], alt=.45, mat='Zink')
    # Innenseite über dem Rundbau
    iw = west(VR + .02, -15.3, UI) if q > 0 else ost(VR + .02, -15.3, -UI)
    feld(g, iw, 0, iw.L, 24.2, 29.2, [], alt=alt + .12)
    aufsatz(g, w, m, q, alt, zeilen, zeichen)


def aufsatz(g, w, m, q, alt, zeilen, zeichen):
    """Attika des Risalits: Goldtafel zwischen Konsolpfeilern, geschweifter Giebel mit Namenszug, Krone und zwei Reichsäpfel"""
    L = w.L
    d = .05
    x0, x1 = .02, L - .02
    A, B = m - 2.98, m + 2.98
    P = schwung([(A, 29.12), (A, 29.12), (m - 2.45, 29.16), (m - 1.9, 29.36), (m - 1.35, 29.85), (m - .95, 30.42), (m - .82, 30.62), (m - .82, 30.62), (m, 30.66), (m + .82, 30.62), (m + .82, 30.62), (m + .95, 30.42), (m + 1.35, 29.85),
                 (m + 1.9, 29.36), (m + 2.45, 29.16), (B, 29.12), (B, 29.12)], 5)
    stirnwand(g, w, P, 24.8, None, d=d, tief=1.1, alt=alt + .10)
    block(g, w, x0, x1, 24.8, 25.55, d, d + .10, alt + .12)
    zug(g, [w.xz(x0, d), w.xz(x1, d)], [(0, 25.95), (.10, 26.0), (.16, 26.12), (.16, 26.24), (0, 26.30)], alt=alt + .2)
    giebelgesims(g, w, P, d=d, tief=1.15, dick=.30, aus=.42, alt=alt + .24, blech='Zink')
    for k in (-1, 1):
        x = m + k * 2.38
        block(g, w, x - .42, x + .42, 25.55, 29.05, d, d + .14, alt + .12)
        kleinkonsole(g, w, x, 27.72, 28.92, .52, d + .42, alt + .16)
        if not lmlib.GROB:
            for i in (-1, 0, 1):
                g.sweep('Stone', [(x + i * .15, 27.9), (x + i * .15, 28.7)], [(.045, d + .30), (0, d + .40), (-.045, d + .30)], w=w, plane='v', age=alt + .2, ash=0)
        kugel(g, w, m + k * 2.52, 29.42, d=-.45, r=.36, sockel=.46, alt=.8)
    # Goldtafel
    block(g, w, m - 1.72, m + 1.72, 26.42, 28.50, d, d + .06, alt + .3)
    if not lmlib.FLACH:
        g.sweep('Stone', [(m - 1.72, 26.42), (m - 1.72, 28.50), (m + 1.72, 28.50), (m + 1.72, 26.42)], [(.07, 0), (.06, .12), (-.02, .12), (-.05, .05)], w=w, plane='v', base=d, closed=True, age=alt + .2, ash=0)
    for i, t in enumerate(zeilen):
        schrift(g, w, m, 28.06 - i * .335, .24, t, d + .072, dick=.19, spat=.33)
    # Relief mit Namenszug im Giebelfeld
    x, z = w.xz(m, d + .02)
    g.fig('sk_namensfeld', x, 28.84, z, w.yaw(m), 1.0)
    namenszug(g, w, m, 28.92, d + .20, zeichen)
    pfahl(g, w, m, -.42, .84, .60, 30.6, 31.30, .72)
    pfahl(g, w, m, -.42, .70, .52, 31.30, 31.66, .76)
    x, z = w.xz(m, -.42)
    g.fig('sk_krone', x, 31.64, z, w.yaw(m), 1.18)


ZEICHEN = {
    'A': [[(-.52, .02), (-.30, .10), (-.05, .55), (.10, 1.02), (.12, 1.04), (.16, .60), (.20, .06)], [(-.30, .42), (.18, .44)]],
    'G': [[(.30, .92), (.10, 1.06), (-.22, .96), (-.40, .60), (-.28, .22), (.02, .10), (.26, .26), (.26, .50), (.02, .50)]],
    'R': [[(-.02, .10), (.0, .60), (.0, 1.04)], [(-.20, .96), (.12, 1.08), (.40, .92), (.34, .66), (.02, .54), (.26, .34), (.52, .06), (.78, .02), (.94, .18), (.86, .30)]],
    'fuss': [[(-.52, .02), (-.74, -.02), (-.92, .12), (-.86, .28), (-.74, .24)]],
}


def namenszug(g, w, m, y, d, zeichen):
    """goldenes Monogramm aus geschwungenen Rundstäben"""
    v = 1.05
    vor, g.grp = g.grp, 'main' if lmlib.GROB else 'nah'
    for z, dx in zip(zeichen, ((-.08, .06) if zeichen == 'AR' else (-.02, .02))):
        for P in ZEICHEN[z]:
            Q = schwung_(P, 3 if lmlib.GROB else 7)
            g.tube('Gold', [(w.xz(m + (a + dx) * v, d)[0], y + b * v * .98, w.xz(m + (a + dx) * v, d)[1]) for a, b in Q], .074, 4 if lmlib.GROB else 7, age=0, ash=0)
    for P in ZEICHEN['fuss']:
        Q = schwung_(P, 3 if lmlib.GROB else 7)
        g.tube('Gold', [(w.xz(m + (a - .02) * v, d)[0], y + b * v * .98, w.xz(m + (a - .02) * v, d)[1]) for a, b in Q], .066, 4 if lmlib.GROB else 7, age=0, ash=0)
    g.grp = vor


def schwung_(P, n):
    """Catmull-Rom ohne die Ordnung nach x (für Schriftzüge)"""
    P = np.array(P, float)
    Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    out = []
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]
        for u in np.linspace(0, 1, n, endpoint=False):
            out.append(tuple(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3)))
    return out + [tuple(P[-1])]


# ---------------------------------------------------------------- Brunnen
BZ, BR_ = -23.2, 7.6                                      # Becken: Mittelpunkt (v), Halbmesser


def fels(g, c, r, seed, alt):
    """einzelner Felsbrocken: verformte Kugel mit flachen Bruchflächen"""
    rng = np.random.default_rng(seed)
    nu, nv = (6, 4) if lmlib.GROB else (11, 7)
    U, V_ = np.meshgrid(np.linspace(0, 2 * math.pi, nu + 1), np.linspace(-1.25, math.pi / 2, nv), indexing='ij')
    D = np.stack([np.cos(V_) * np.cos(U), np.sin(V_), np.cos(V_) * np.sin(U)], -1)
    R_ = np.ones(U.shape)
    for _ in range(9):                                       # Bruchflächen schneiden die Kugel ab
        n = rng.normal(size=3)
        n[1] = abs(n[1]) * .7
        n /= np.linalg.norm(n)
        R_ = np.minimum(R_, rng.uniform(.62, .86) / np.maximum(.05, D @ n))
    R_ *= 1 + .05 * np.sin(U * 5 + rng.uniform(0, 6)) * np.cos(V_ * 6)
    R_[-1] = R_[0]
    V = np.array(c) + D * R_[..., None] * np.array(r)
    VV, NN, UV, FF = [], [], [], []
    for i in range(nu):
        for j in range(nv - 1):
            q = [V[i, j], V[i + 1, j], V[i + 1, j + 1], V[i, j + 1]]
            n = np.cross(q[2] - q[0], q[3] - q[1])
            l = np.linalg.norm(n)
            if l < 1e-9:
                continue
            n = n / l * (1 if n @ D[i, j] > 0 else -1)
            b = len(VV)
            VV += q
            NN += [n] * 4
            UV += [(U[i, j] * r[0], V_[i, j] * r[1]), (U[i + 1, j] * r[0], V_[i, j] * r[1]), (U[i + 1, j] * r[0], V_[i, j + 1] * r[1]), (U[i, j] * r[0], V_[i, j + 1] * r[1])]
            f = [(b, b + 1, b + 2), (b, b + 2, b + 3)]
            FF += f if np.cross(q[1] - q[0], q[2] - q[0]) @ n > 0 or np.linalg.norm(q[1] - q[0]) < 1e-9 and np.cross(q[2] - q[0], q[3] - q[0]) @ n > 0 else [(a, d, c_) for a, c_, d in f]
    g.add('Stone', np.array(VV), np.array(NN), np.array(UV), FF, age=alt, ash=0)


def brunnen(g):
    """flaches Sandsteinbecken um den Rundbau, darin ein Felsenhaufen mit fünf Wasserläufen"""
    # Kreis bis an die Rundwand: beide Kreise schneiden sich beiderseits
    t1 = 119.5
    t = np.radians(np.linspace(t1, -t1, 25 if lmlib.GROB else 73))
    P = [(BR_ * math.sin(a), BZ - BR_ * math.cos(a)) for a in t]
    g.sweep('SteinHell', P, [(.02, 1.0), (.02, 2.06), (.08, 2.10), (.10, 2.16), (.10, 2.24), (.04, 2.28), (-.44, 2.28), (-.48, 2.22), (-.46, 1.6)], age=.45, ash=0)
    g.poly('Wasser', [(x * .95, 2.10, BZ + (z - BZ) * .95) for x, z in P], n=(0, 1, 0), age=0, ash=0)
    rng = np.random.default_rng(7)
    B = []
    for i in range(58 if not lmlib.GROB else 14):
        a = rng.uniform(-1, 1)
        h = (1 - abs(a) ** 2.2) * 1.55
        k = rng.uniform(0, 1)
        r = rng.uniform(.30, .62) * (1.35 if lmlib.GROB else 1)
        B.append(((.5 + a * 3.0, 2.0 + h * k * .92, -26.1 + rng.uniform(-.95, .75) * (1 - .5 * k)), (r * 1.45, r * .52, r * 1.05)))
    for i, (c, r) in enumerate(B):
        fels(g, c, r, 50 + i, .40 + .25 * ((i * 7) % 5) / 5)
    if lmlib.GROB:
        return
    vor, g.grp = g.grp, 'nah'
    for i, u in enumerate((-1.6, -.4, .9, 2.1, 3.0)):        # Wasserläufe: schmale gewölbte Bänder
        h = 3.35 - .22 * abs(i - 2)
        L_ = [(-26.35, h), (-26.75, h + .02), (-27.05, h - .30), (-27.2, h - .75), (-27.28, 2.10)]
        S_ = np.linspace(-.07, .07, 5)
        V = np.array([[(u + s * (1 + .5 * j / 4), y, z - .05 * math.cos(s * 9)) for j, (z, y) in enumerate(L_)] for s in S_])
        N = np.zeros(V.shape)
        N[..., 2], N[..., 1] = -.85, .5
        N /= np.linalg.norm(N, axis=-1, keepdims=True)
        g.grid('Wasser', V, N, np.stack([V[..., 0], V[..., 1]], -1), age=0, ash=0)
    # niedriges Rohrgeländer um den Rasenring
    t = np.radians(np.linspace(118, -118, 41))
    R_ = 12.6
    Q = [(R_ * math.sin(a), BZ + 1.2 - R_ * math.cos(a)) for a in t]
    for h in (2.10, 2.34):
        g.tube('EisenHell', [(x, h, z) for x, z in Q], .022, 5, age=.3, ash=0)
    for x, z in Q[::2]:
        g.tube('EisenHell', [(x, 1.55, z), (x, 2.36, z)], .024, 5, age=.3, ash=0)
    g.grp = vor


def bau():
    g = Geo()
    al = ALT - .04
    rundbau(g, al)
    risalit_(g, 1, al, ("BEGONNEN", "UNTER DER", "REGIERUNG DES", "KOENIGS ALBERT", "IM JAHRE MCM"), 'AR')
    risalit_(g, -1, al, ("VOLLENDET", "UNTER DER", "REGIERUNG DES", "KOENIGS GEORG", "IM JAHRE MCMIV"), 'GR')
    # zurückliegende Wand über dem Rundbau
    w = nord(-UI, UI, -15.4)
    feld(g, w, 0, w.L, 24.2, 30.2, [], alt=al + .16)
    zug(g, [w.xz(0, 0), w.xz(w.L, 0)], [(0, 29.35), (.06, 29.4), (.06, 29.54), (0, 29.60), (.05, 29.85), (.16, 30.00), (.48, 30.1), (.54, 30.18), (.54, 30.35), (-.6, 30.45)], alt=al + .24)
    for k in (.35, w.L - .35):
        rohr_(g, w, k, 29.8, stufen=(), y0=24.5)
    brunnen(g)
    kasten_(g, -UA, VR, UA, -12.0, -1, 24.8)
    g.kol(rund(0, 14).p.tolist()[::-1], -1, 25.6)
    for q in (-1, 1):
        a, b = sorted((q * 7.1, q * 12.9))
        kasten_(g, a, VR, b, VR + 1.1, 24, 29.4)
    kasten_(g, -1.9, -26.8, 2.9, -24.9, 1, 3.3)
    t = np.radians(np.linspace(140, -140, 15))
    for a, b in zip(t[:-1], t[1:]):
        f = lambda x, r: (r * math.sin(x), BZ - r * math.cos(x))
        g.kol([f(a, BR_ + .08), f(b, BR_ + .08), f(b, BR_ - .45), f(a, BR_ - .45)], 1, 2.28)
    return g


strahler = lambda: []                                         # nur die Elbfront ist angestrahlt
ANSICHTEN = {
    'nord': ansicht((-6, 1.7, -58), (0, 14, -20), 56, (330, 30)), 'nah': ansicht((-7, 1.7, -36), (1, 6, -22), 66, (330, 35)), 'krone': ansicht((15, 27, -34), (10, 28.6, -17), 36, (330, 35)),
    'brunnen': ansicht((5, 1.7, -36), (0, 2.6, -26), 50, (330, 40)),
}
