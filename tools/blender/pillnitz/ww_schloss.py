"""Schloss Wachwitz (1934 bis 1937) am Königsweg über dem Elbtal: Mittelbau mit acht Achsen, zwei schräg nach hinten laufende Seitenflügel,
Mansarddächer mit Segmentgauben, kupferner Dachreiter, runder Eckpavillon am südöstlichen Flügel.
Rahmen: +z blickt zur Elbe. Umriss aus dem Stadtmodell, Höhen aus DOM1 (First 119,6, Turm 129), Achsen und Geschosse aus zwei Fotos der Elbseite.
Angenommen: Hofseite, Rückenden der Flügel, Außenseite des nordwestlichen Flügels nach dem Muster des anderen"""
from pillib import *

INFO = info('ww_schloss.glb', 'Schloss Wachwitz', x=6916.48, z=591.54, yaw=-67.67, boden=105.2, flut=.4)
YG, YS, YT = 101.6, 105.76, 113.72                               # Wandfuß unter dem fallenden Gelände, Sockel, Traufe
PUTZ, WEISS, DACH = 'PiTon', 'PiWeiss', 'PiZiegel'
R = [(-23.9, -1.5), (-14.5, -1.5), (-14.5, 0), (14.5, 0), (14.5, -1.5), (23.9, -1.5), (23.95, -10.0), (27.25, -27.9), (18.75, -29.45), (15.75, -13.4), (15.0, -13.4), (15.0, -10.6), (3.65, -10.6),
     (3.65, -16.8), (2.75, -17.7), (-2.75, -17.7), (-3.65, -16.8), (-3.65, -10.6), (-15.0, -10.6), (-15.0, -13.4), (-15.75, -13.4), (-18.75, -29.45), (-27.25, -27.9), (-23.95, -10.0)]
AX = [3.295 * (i - 3.5) for i in range(8)]                       # Achsen des Mittelbaus
FL = (15.9, 18.65, 21.4)                                         # Achsen der Flügelfronten


def og(g, w, s, tuer=False):
    return fenster(g, w, s, 1.06, 110.12 if tuer else 110.78, 112.36, 'seg', .17, fasche=(WEISS, .17), dep=.16, cols=2, rows=4 if tuer else 3, holz='PiRahmenHell', bank=not tuer)


def eg(g, w, s, tuer=False):
    return fenster(g, w, s, 1.18, 105.80 if tuer else 106.22, 108.92, fasche=(WEISS, .18), dep=.18, cols=2, rows=5, holz='PiRahmenHell', bank=not tuer)


def wand(g, w, ops, y1=YT, y0=YG):
    lochwand(g, w, 0, w.L, y0, y1 - .30, ops, mat=PUTZ, age=.3, ash=0)
    tueren = [o for o in ops if o.y0 < YS]
    k = [0] + [q for o in sorted(tueren, key=lambda o: o.a) for q in (o.a - .2, o.b + .2)] + [w.L]
    for a, b in zip(k[::2], k[1::2]):
        g.sweep('PiSandGrau', [(a, 0), (b, 0)], [(.05, y0), (.05, YS - .03), (0, YS)], w=w, age=.55, ash=.2)


def seite(g, a, b, S, dt=(), et=()):
    """Wandstück mit Fenstern an den Stellen S; dt und et nennen Fenstertüren im Ober- und Erdgeschoss"""
    w = Wand([a, b])
    wand(g, w, [og(g, w, s, i in dt) for i, s in enumerate(S)] + [eg(g, w, s, i in et) for i, s in enumerate(S)])
    return w


def stufen(g, w, s, br, y1, y0):
    n = 1 if lmlib.FLACH else max(1, int(round((y1 - y0) / .17)))
    for i in range(1, n + 1):
        t = 1.05 + .30 * (i - 1)
        y = y1 - .17 * (i - 1)
        g.box(w, s - br / 2, s + br / 2, y0 - .4 if i == n else y - .17, y, 0, t, 'PiSandGrau', faces='flrt', age=.6, ash=0)


def balkon(g, w, s, b, t, rund=False):
    """Balkonplatte auf Volutenkonsolen mit dunklem Eisengeländer"""
    y0, y1 = 109.80, 110.06
    if rund:
        P = [(s - b, 0), (s - b, .25)] + [(s - b * math.cos(q), .25 + (t - .25) * math.sin(q) ** .8) for q in np.linspace(.25, math.pi - .25, 7)] + [(s + b, .25), (s + b, 0)]
    else:
        P = [(s - b, 0), (s - b, t - .35), (s - b + .35, t), (s + b - .35, t), (s + b, t - .35), (s + b, 0)]
    P = [w.xz(u, d) for u, d in P]
    platte(g, P, y0, y1, .08, mat='PiSandGrau', unter=True)
    g.poly('PiSandGrau', [(x, y1 + .012, z) for x, z in P], n=(0, 1, 0), age=.5, ash=0)
    gelaender(g, Wand(P), .04, Wand(P).L - .04, y1, d=-.07, h=.95, mat='PiGitterGrau', holm='BlechDunkel')
    for u in ((-.75, .75) if rund else (-6.2, -3.3, 0, 3.3, 6.2)):
        konsole_(g, w, s + u, 109.22, y0, .26, t * .78, mat='PiSandGrau')
    g.boden(P, y1)


def mansarde(g, Q, prof, F0, F1, zu, seiten=None):
    """Mansarddach über einem Vieleck: unterer Teil als geschweifte Fläche nach prof = [(Einzug, Höhe)], darüber ebene Flächen zum First.
    zu nennt je Ecke das Firstende (0 oder 1), seiten die Kanten, die gebaut werden"""
    Q = np.array(Q, float)
    n, m = len(Q), Q.mean(0)
    v = []
    for i in range(n):
        q = []
        for a, b in ((Q[i - 1], Q[i]), (Q[i], Q[(i + 1) % n])):
            t = np.array([-(b - a)[1], (b - a)[0]]) / np.linalg.norm(b - a)
            q.append(t if t @ (m - a) > 0 else -t)
        v.append((q[0] + q[1]) / (1 + q[0] @ q[1]))
    P = [np.array([(Q[i][0] + v[i][0] * d, y, Q[i][1] + v[i][1] * d) for d, y in prof]) for i in range(n)]
    F = [np.array(F0, float), np.array(F1, float)]
    d, y = prof[-1]
    K = [np.array([Q[i][0] + v[i][0] * (d - .10), y + .04, Q[i][1] + v[i][1] * (d - .10)]) for i in range(n)]
    for i in range(n) if seiten is None else seiten:
        j = (i + 1) % n
        haut(g, P[i], P[j], DACH, .35, m=1 if lmlib.FLACH else None, u0=23.0 * i)
        a, b = F[zu[i]], F[zu[j]]
        g.dach(DACH, [tuple(q) for q in ((K[i], K[j], b, a) if zu[i] != zu[j] else (K[i], K[j], a))], age=.35, ash=0)
        if not lmlib.FLACH:                                      # Tropfkante am Knick
            g.tube('PiBlech', [tuple(K[i] - [0, .03, 0]), tuple(K[j] - [0, .03, 0])], .045, 5, **N0)
        if not lmlib.GROB:
            e = np.cross(K[j] - K[i], [0, 1.0, 0])
            e /= np.linalg.norm(e)
            e = e if e @ np.array([m[0] - Q[i][0], 0, m[1] - Q[i][1]]) > 0 else -e
            g.grp, vor = 'nah', g.grp
            for h in (.14, .30):                                 # Schneefang
                g.tube('PiStahlGrau', [tuple(K[i] + e * .35 + [0, .25 + h, 0]), tuple(K[j] + e * .35 + [0, .25 + h, 0])], .015, 3, **N0)
            g.grp = vor
    if not lmlib.GROB:
        for i in range(n):
            g.tube(DACH, [tuple(K[i]), tuple(F[zu[i]])], .07, 5, age=.5, ash=0)
        g.tube(DACH, [tuple(F[0]), tuple(F[1])], .09, 6, age=.5, ash=0)


def unten(yk, dk=.90):
    """Schweifung der unteren Dachfläche von der Traufe bis zum Knick"""
    h = yk - YT - .1
    return [(-.42, YT + .10), (-.12, YT + .10 + h * .07), (dk * .28, YT + .10 + h * .27), (dk * .60, YT + .10 + h * .60), (dk, yk)]


def gauben(g, a, b, S, d=.32, br=1.50):
    """Segmentgauben über den Achsen einer Wand"""
    w = Wand([a, b])
    grad = math.degrees(math.atan2(a[1] - b[1], b[0] - a[0]))
    for s in S:
        x, z = w.xz(s, -d)
        gaube(g, x, YT + .62, z, grad, br, 1.92, 1.9, art='rund', wand='PiBeige', wange='PiBeige', dach='PiZinkGrau')


def dachfenster(g, x, y, z, grad, neig, br=.78, h=1.1):
    if lmlib.GROB:
        return
    c, s = math.cos(math.radians(neig)), math.sin(math.radians(neig))
    h_ = Geo()
    q = lambda u, v, t: (u, v * s + t * c, -v * c + t * s)
    b = br / 2
    for mat, e, t in (('BlechDunkel', 0, .08), ('GlasHaus', .09, .095)):
        h_.poly(mat, [q(-b + e, e, t), q(b - e, e, t), q(b - e, h - e, t), q(-b + e, h - e, t)], n=q(0, 0, 1), **N0)
    for A, B, n in (((-b, 0), (b, 0), q(0, -1, 0)), ((b, 0), (b, h), (1, 0, 0)), ((-b, h), (-b, 0), (-1, 0, 0)), ((b, h), (-b, h), q(0, 1, 0))):
        h_.poly('BlechDunkel', [q(*A, -.06), q(*B, -.06), q(*B, .08), q(*A, .08)], n=n, **N0)
    setze(g, h_, x, y, z, grad)


def schornstein(g, x, z, y0, y1, a=.5, b=.5):
    P = [(x - a, z + b), (x + a, z + b), (x + a, z - b), (x - a, z - b)]
    g.sweep('PiBeige', P, [(0, y0), (0, y1 - .14), (.07, y1 - .12), (.07, y1), (-.1, y1 + .02)], closed=True, smooth=False, age=.4, ash=0)
    g.poly('BlechDunkel', [(u, y1 + .02, v) for u, v in P], n=(0, 1, 0), **N0)


def turm_(g, x=.15, z=-5.3):
    """Dachreiter: blechverkleideter Sockel, offene Laterne mit vier Bogen und schrägen Eckpfeilern, Zwiebelhaube, Nadel"""
    K, m = 'PiKupferHell', dict(age=.3, ash=0)
    q = lambda b, c=0.0: [(x - b + c, z + b), (x + b - c, z + b), (x + b, z + b - c), (x + b, z - b + c), (x + b - c, z - b), (x - b + c, z - b), (x - b, z - b + c), (x - b, z + b - c)] if c else [(x - b, z + b), (x + b, z + b), (x + b, z - b), (x - b, z - b)]
    g.sweep(K, q(1.6), [(0, 117.6), (0, 119.55), (.10, 119.60), (.10, 119.74), (0, 119.80), (-.16, 119.92), (-.30, 120.20), (-.36, 120.52), (-.6, 120.54)], closed=True, **m)
    b, c, y0, y1 = 1.24, .52, 120.4, 124.85
    P = q(b, c)
    for i in range(8):
        w = Wand([P[i], P[(i + 1) % 8]])
        if i % 2 == 0:
            o = Op(w.L / 2, .80, 120.62, 123.55, 'arch')
            g.fenster(w, o, .26, frame=[(.09, 0), (.09, .04), (0, .04)], mat=K, glas=None, holz=None, sill=False, **m)
            lochwand(g, w, 0, w.L, y0, y1, [o], mat=K, **m)
            if not lmlib.GROB:
                gelaender(g, w, .34, w.L - .34, 120.62, d=-.10, h=.85, mat='PiGitterGrau', holm='BlechDunkel', sperre_=False)
        else:
            g.rect(w, 0, w.L, y0, y1, 0, K, **m)
            g.box(w, .10, w.L - .10, y0, y1 - .55, 0, .11, K, faces='flr', **m)
            konsole_(g, w, w.L / 2, y1 - .85, y1 - .05, w.L - .16, .34, mat=K)
    I = q(b - .28, c - .10)
    for i in range(8):                                           # Innenseite der Laterne
        w = Wand([I[(i + 1) % 8], I[i]])
        o = [Op(w.L / 2, .80, 120.62, 123.55, 'arch')] if i % 2 == 0 else []
        g.panel(w, 0, w.L, 120.5, y1, o, 0, K, **m)
    g.poly(K, [(a, 120.62, e) for a, e in I], n=(0, 1, 0), **m)
    g.poly(K, [(a, y1 - .2, e) for a, e in I], n=(0, -1, 0), **m)
    g.sweep(K, P, [(0, y1 - .10), (.05, y1 - .05), (.10, y1 + .08), (.26, y1 + .18), (.28, y1 + .32), (.05, y1 + .40), (-.18, y1 + .58), (-.26, y1 + .80)], closed=True, **m)
    H = [(1.02, 125.62), (1.12, 125.70), (1.27, 125.98), (1.34, 126.32), (1.28, 126.66), (1.02, 126.94), (.66, 127.12), (.36, 127.36), (.20, 127.78), (.12, 128.35), (.09, 128.82), (.12, 128.86), (.03, 128.95), (.025, 131.0), (0, 131.05)]
    g.lathe(K, (x, z), H[::2] + [H[-1]] if lmlib.FLACH else H, 8 if lmlib.GROB else 24, **m)
    if not lmlib.GROB:
        for i in range(12):                                      # Grate der Haube
            t = 2 * math.pi * (i + .5) / 12
            g.tube(K, [(x + r * math.cos(t), y, z + r * math.sin(t)) for r, y in H[:9]], .035, 4, **N0)


def pavillon(g):
    """runder Eckpavillon mit geknicktem Haubendach vor dem südöstlichen Flügel"""
    cx, cz, r, y1 = 28.05, -5.98, 3.05, 109.60
    n = 6 if lmlib.FLACH else 10 if lmlib.GROB else 18
    bg = [(cx + r * math.cos(t), cz + r * math.sin(t)) for t in np.linspace(math.pi / 2, -math.pi / 2, n + 1)]
    P = [(23.9, cz + r)] + bg + [(23.9, cz - r)]
    w = Wand(P, glatt=True)
    L0, B = cx - 23.9, math.pi * r
    ops = [fenster(g, w, s, 1.02, 106.62, 108.42, 'seg', .14, fasche=(WEISS, .14), dep=.14, cols=3, rows=3, holz='PiRahmenHell') for s in (L0 * .5, L0 + B * .18, L0 + B * .5, L0 + B * .82, L0 * 1.5 + B)]
    lochwand(g, w, 0, w.L, YG + 1.5, y1 - .2, ops, mat=PUTZ, age=.3, ash=0)
    g.sweep('PiSandGrau', P, [(.05, YG + 1.5), (.05, YS - .03), (0, YS)], age=.55, ash=.2)
    g.sweep(WEISS, P, [(0, y1 - .42), (.06, y1 - .38), (.08, y1 - .22), (.24, y1 - .08), (.28, y1 + .02)], age=.3, ash=0)
    g.sweep('PiZinkGrau', P, [(.28, y1), (.36, y1 + .02), (.38, y1 + .12), (.24, y1 + .12)], **N0)
    U = [(.32, y1 + .10), (.10, y1 + .26), (-.18, y1 + .72), (-.48, y1 + 1.24), (-.85, y1 + 1.85)]
    g.sweep(DACH, P, U[::2] if lmlib.GROB else U, age=.35, ash=0)
    k = [w.xz(s, -.80) for s in ([0, L0] + [L0 + B * i / n for i in range(1, n)] + [L0 + B, w.L])]
    g.poly(DACH, [(x, y1 + 1.86, z) for x, z in k], n=(0, 1, 0), age=.4, ash=0)
    g.lathe(DACH, (cx, cz), [(r - .74, y1 + 1.82), (r - .80, y1 + 1.90), (1.1, y1 + 2.75), (.12, y1 + 3.42), (0, y1 + 3.50)], 8 if lmlib.GROB else 20, age=.35, ash=0)
    g.kol(P, YG, y1 + 2)


def bau():
    g = Geo()
    # Elbseite
    f = seite(g, (-14.5, 0), (14.5, 0), [x + 14.5 for x in AX], dt=(2, 3, 4, 5), et=(2, 3, 4, 5))
    for i in (0, 1, 6, 7):
        haube(g, f, AX[i] + 14.5, 109.28, 1.95, rise=.30, dick=.17, aus=.26, mat='PiSandGrau')
    balkon(g, f, 14.5, 6.75, 1.35)
    gauben(g, (-14.5, 0), (14.5, 0), [x + 14.5 for x in AX])
    stufen(g, f, 14.5, 11.6, YS + .02, 105.0)
    for q in (-1, 1):
        w = seite(g, *(((-23.9, -1.5), (-14.5, -1.5)) if q < 0 else ((14.5, -1.5), (23.9, -1.5))), [x - 14.5 if q > 0 else 23.9 - x for x in (FL if q > 0 else FL[::-1])], dt=(1,), et=(1,))
        s = 18.65 - 14.5 if q > 0 else 23.9 - 18.65
        balkon(g, w, s, 1.35, 1.05, rund=True)
        stufen(g, w, s, 1.9, YS + .02, 104.2 if q < 0 else 104.65)
        g.rect(Wand([(-14.5, -1.5), (-14.5, 0)] if q < 0 else [(14.5, 0), (14.5, -1.5)]), 0, 1.5, YG, YT - .3, 0, PUTZ, age=.3, ash=0)
        gauben(g, *(((-23.9, -1.5), (-14.5, -1.5)) if q < 0 else ((14.5, -1.5), (23.9, -1.5))), [s])
        # Außenseite: gerader Teil, dann der schräge Rücken
        A, B, C, D, E = (q * 23.9, -1.5), (q * 23.95, -10.0), (q * 27.25, -27.9), (q * 18.75, -29.45), (q * 15.75, -13.4)
        V = lambda a, b: (a, b) if q > 0 else (b, a)
        l = lambda a, b, S: S if q > 0 else [math.dist(a, b) - s for s in S]
        kurz = [2.0, 5.1, 7.7] if q < 0 else [7.95]              # am Pavillon bleibt die Wand ohne Fenster
        w = Wand(list(V(A, B)))
        obere = l(A, B, [2.0, 5.1, 7.7])
        wand(g, w, [og(g, w, s) for s in obere if q < 0 or s < 1.2 or s > 7.3] + [eg(g, w, s) for s in l(A, B, kurz) if q < 0])
        gauben(g, *V(A, B), obere)
        S = [1.9 + 3.55 * i for i in range(5)]
        seite(g, *V(B, C), l(B, C, S))
        gauben(g, *V(B, C), l(B, C, S))
        S = [1.75, 4.32, 6.9]
        seite(g, *V(C, D), l(C, D, S))
        gauben(g, *V(C, D), l(C, D, S[1:2]))
        S = [2.2 + 3.0 * i for i in range(5)]
        seite(g, *V(D, E), l(D, E, S))
        gauben(g, *V(D, E), l(D, E, S))
        for a, b in ((E, (q * 15.0, -13.4)), ((q * 15.0, -13.4), (q * 15.0, -10.6))):
            w = Wand(list(V(a, b)))
            g.rect(w, 0, w.L, YG, YT - .3, 0, PUTZ, age=.3, ash=0)
        # Hofseite: Obergeschoss über dem niedrigen Anbau
        w = Wand(list(V((q * 15.0, -10.6), (q * 3.65, -10.6))))
        S = [1.9 + 3.1 * i for i in range(4)] if q > 0 else [w.L - 1.9 - 3.1 * i for i in range(4)]
        lochwand(g, w, 0, w.L, 109.5, YT - .3, [og(g, w, s) for s in S], mat=PUTZ, age=.3, ash=0)
        gauben(g, *V((q * 15.0, -10.6), (q * 3.65, -10.6)), S[:3])
        w = Wand(list(V((q * 15.0, -13.4), (q * 3.65, -13.4))))
        lochwand(g, w, 0, w.L, YG + 3, 109.72, [eg(g, w, s) for s in S], mat=PUTZ, age=.3, ash=0)
        g.sweep(WEISS, [w.xz(0), w.xz(w.L)], [(0, 109.45), (.06, 109.48), (.18, 109.66), (.18, 109.82), (-.25, 109.84)], age=.35, ash=0)
        g.poly('PiZinkGrau', [(a, 109.76, b) for a, b in ((q * 15.0, -13.3), (q * 3.65, -13.3), (q * 3.65, -10.6), (q * 15.0, -10.6))], n=(0, 1, 0), **N0)
        # Seiten des Hofvorbaus
        w = Wand(list(V((q * 3.65, -10.6), (q * 3.65, -16.8))))
        s = 4.5 if q > 0 else w.L - 4.5
        wand(g, w, [og(g, w, s), eg(g, w, s)])
        w = Wand(list(V((q * 3.65, -16.8), (q * 2.75, -17.7))))
        g.rect(w, 0, w.L, YG, YT - .3, 0, PUTZ, age=.3, ash=0)
    w = Wand([(2.75, -17.7), (-2.75, -17.7)])
    o = fenster(g, w, 2.75, 1.7, 105.55, 108.6, 'arch', fasche=('PiSandGrau', .28), dep=.35, cols=4, rows=5, holz='PiTuerBraun', bank=False)
    wand(g, w, [o] + [og(g, w, s) for s in (.95, 2.75, 4.55)])
    gauben(g, (2.75, -17.7), (-2.75, -17.7), [2.75])
    # Gesims rundum, mit dünnem weißem Strich darunter
    g.sweep(WEISS, R, [(0, YT - .72), (.05, YT - .70), (.05, YT - .56), (.18, YT - .40), (.25, YT - .36), (.25, YT - .22), (.38, YT - .08), (.38, YT + .02), (.30, YT + .04)], closed=True, age=.3, ash=0)
    g.sweep('PiZinkGrau', R, [(.38, YT), (.46, YT + .01), (.50, YT + .10), (.36, YT + .13)], closed=True, **N0)
    if not lmlib.GROB:
        g.sweep(WEISS, R, [(0, YT - 1.02), (.012, YT - 1.02), (.012, YT - .95), (0, YT - .95)], closed=True, **N0)
    # Dächer
    mansarde(g, [(-14.5, 0), (14.5, 0), (14.5, -10.6), (-14.5, -10.6)], unten(116.40), (-9.35, 119.62, -5.3), (9.35, 119.62, -5.3), (0, 1, 1, 0))
    K = unten(115.98, .85)
    for q in (-1, 1):
        mansarde(g, [(q * 23.9, -1.5), (q * 9.0, -1.5), (q * 9.0, -10.3), (q * 23.9, -10.3)], K, (q * 19.5, 119.10, -5.9), (q * 10.0, 119.10, -5.9), (0, 1, 1, 0), seiten=(0, 2, 3))
        mansarde(g, [(q * 22.42, -1.6), (q * 13.58, -1.6), (q * 18.75, -29.45), (q * 27.25, -27.9)], K, (q * 18.78, 119.08, -5.9), (q * 22.22, 119.08, -24.4), (0, 0, 1, 1), seiten=(1, 2, 3))
        schornstein(g, q * 7.0, -5.3, 119.0, 120.55, .30, .30)
    mansarde(g, [(-3.65, -6.0), (3.65, -6.0), (3.65, -16.8), (2.75, -17.7), (-2.75, -17.7), (-3.65, -16.8)], unten(115.98, .75), (0, 118.62, -6.0), (0, 118.62, -14.1), (0, 0, 1, 1, 1, 1), seiten=(1, 2, 3, 4, 5))
    schornstein(g, 16.8, -4.4, 117.4, 120.5, .38, .34)
    schornstein(g, -13.1, -5.9, 118.6, 120.0, .26, .26)
    schornstein(g, 20.1, -12.8, 118.4, 119.95, .34, .60)
    schornstein(g, 21.6, -21.0, 118.4, 119.95, .34, .60)
    for x in (-8.0, -6.3, -4.0, -2.5, 1.9, 3.5, 5.8, 7.5):
        dachfenster(g, x, 117.45, -2.35, 0, 36)
    for x in (-18.3, -16.0, -13.8):
        dachfenster(g, x, 117.25, -3.75, 0, 42)
    turm_(g)
    pavillon(g)
    if not lmlib.FLACH:
        for x, z, nx, nz in ((-14.35, 0, 0, 1), (14.35, 0, 0, 1), (23.9, -1.9, 1, 0), (-23.9, -1.9, -1, 0)):
            g.tube('PiZinkGrau', [(x + nx * .44, YT + .02, z + nz * .44), (x + nx * .10, YT - .75, z + nz * .10), (x + nx * .10, 105.0, z + nz * .10)], .055, 6, **N0)
    g.kol(R, YG, YT)
    return entdoppeln(g)


def strahler():
    return []
