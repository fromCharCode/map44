"""Herbert-Wehner-Platz: Glashalle mit rundem Aufbau hinter der Seestraße (Markthalle, Anbau um 2013 bis 2017).

Grundriss aus dem Kataster (Halle, Trommel mit 9,0 m Halbmesser, Nebenbau), Höhen aus den Laserdaten (Halle 10,5, Trommel 17,0),
Bänder der Trommel, Attika der Halle und offene Nordwestecke nach zwei Fotos der Bauzeit von 2013 gemessen.
Angenommen: Süd- und Westseite der Halle, Nebenbau, Einrichtung. Schriftzüge der Betreiber fehlen.
"""
import cafe
from cafe import *

MITTE = (416.0, 221.0)
INFO = info('cafe_anbau.glb', MITTE, ao_weite=5.0, teilhoehe=6.5, notes='Glashalle mit Trommel am Herbert-Wehner-Platz')

MT, RT = (413.36, 214.21), 9.0
W0, W1 = math.radians(225.0), math.radians(112.5)                                    # Bogen der Trommel vor der Halle
BO, DA, AU, OB = .90, 8.35, 8.45, 10.62                                              # Boden, Decke, Attika der Halle
EM, EM0 = 5.05, 4.65                                                                 # Empore
WNO = Wand([(428.57, 197.78), (405.91, 202.41)])
WNW = Wand([(405.91, 202.41), (406.99, 207.81)])
WSW = Wand([(409.93, 222.47), (414.14, 243.48)])
WSU = Wand([(414.14, 243.48), (423.44, 244.43)])
LICHT = []


def ring(r, n, a0=0.0, a1=2 * math.pi):
    """Punkte auf dem Kreis, gegen den Uhrzeigersinn von oben gesehen (x, z)"""
    return [(MT[0] + r * math.cos(a), MT[1] + r * math.sin(a)) for a in np.linspace(a0, a1, n + 1)]


def mantel(g, mat, r, y0, y1, n, a0=0.0, a1=2 * math.pi, innen=False, **k):
    """Zylinderfläche mit glatten Normalen"""
    A = np.linspace(a0, a1, n + 1)
    q = -1.0 if innen else 1.0
    V = np.array([[(MT[0] + r * math.cos(a), y, MT[1] + r * math.sin(a)) for y in (y0, y1)] for a in A])
    N = np.array([[(q * math.cos(a), 0, q * math.sin(a))] * 2 for a in A])
    uv = np.array([[(r * a, y) for y in (y0, y1)] for a in A])
    g.grid(mat, V, N, uv, **{**N0, **k})


def kreisring(g, mat, r0, r1, y, n, oben, a0=0.0, a1=2 * math.pi):
    A = np.linspace(a0, a1, n + 1)
    V = np.array([[(MT[0] + r * math.cos(a), y, MT[1] + r * math.sin(a)) for r in (r0, r1)] for a in A])
    N = np.zeros_like(V)
    N[..., 1] = 1 if oben else -1
    g.grid(mat, V, N, V[..., [0, 2]], **N0)


def trommel(g):
    n = 12 if lmlib.FLACH else 24 if lmlib.GROB else 80
    vorn = (W1, W0)                                                                  # nur dieser Teil steht unter dem Hallendach frei
    m = lambda mat, r, y0, y1, a=(0.0, 2 * math.pi), **k: mantel(g, mat, r, y0, y1, max(4, int(n * (a[1] - a[0]) / 6.283)), *a, **k)
    m('CBlech', RT, 14.25, 17.0)
    m('CBlech', RT, 13.35, 13.98)
    m('CRot', RT + .07, 13.98, 14.25)
    m('CBlech', RT + .02, 9.45, 11.35, vorn)
    m('CBlech', RT + .02, OB - .3, 11.35)
    m('CRot', RT, 5.45, 7.40, vorn)
    if not lmlib.GROB:
        for y, o in ((13.98, False), (14.25, True)):
            kreisring(g, 'CRot', RT - .02, RT + .07, y, 80, o)
        for r, y, o, a in ((RT, 13.35, False, (0, 6.2832)), (RT + .02, 11.35, True, (0, 6.2832)), (RT + .02, 9.45, False, vorn), (RT, 7.40, True, vorn)):
            kreisring(g, 'CBlech', RT - .30, r, y, 80, o, *a)
        m('GKappe', RT - .30, 16.62, 17.0, innen=True)
        kreisring(g, 'CBlech', RT - .30, RT, 17.0, 80, True)
    g.poly('GKies', [(x, 16.62 if not lmlib.GROB else 16.98, z) for x, z in ring(RT - (.30 if not lmlib.GROB else 0), 32 if not lmlib.GROB else n)[:-1]], n=(0, 1, 0), **ST)
    g.poly('CBlech', [(x, 5.45, z) for x, z in ring(RT, 40 if not lmlib.GROB else n, *vorn)], n=(0, -1, 0), **N0)
    # Glasbänder
    k = 48 if not lmlib.GROB else 16
    for y0, y1, a in ((11.35, 13.35, (0.0, 2 * math.pi)), (7.40, 9.45, vorn)):
        c = max(4, int(round(k * (a[1] - a[0]) / 6.283)))
        P = ring(RT - .16, c, *a)
        for i, (p, q) in enumerate(zip(P[:-1], P[1:])):
            w = Wand([q, p])                                                         # von außen gesehen links nach rechts
            w = w if w.n[0] @ (np.array(w.xz(w.L / 2)) - np.array(MT)) > 0 else Wand([p, q])
            g.scheibe_raum(w, 0, w.L, y0, y1, 0, 4)
            if not lmlib.GROB:
                kasten(g, w, -.03, .03, y0, y1, -.05, .07, 'GRahmenS', 'flr')
                for u, o in ((y0, y0 + .07), (y1 - .07, y1)):
                    kasten(g, w, 0, w.L, u, o, -.05, .05, 'GRahmenS', 'ftb')
    if lmlib.GROB:
        return
    vor, g.grp = g.grp, 'nah'                                                        # senkrechte Fugen der Bleche
    for i in range(22):
        a = 2 * math.pi * i / 22 + .07
        e = np.array([math.cos(a), math.sin(a)])
        frei = W1 < a % (2 * math.pi) < W0
        for r, y0, y1, ok in ((RT, 14.27, 17.0, True), (RT + .02, 10.7, 11.33, True), (RT + .02, 9.45, 10.7, frei), (RT, 5.45, 7.40, frei)):
            if ok:
                p = np.array(MT) + e * r
                t = np.array([-e[1], e[0]]) * .012
                w = Wand([tuple(p + t), tuple(p - t)])
                w = w if w.n[0] @ e > 0 else Wand([tuple(p - t), tuple(p + t)])
                g.rect(w, 0, w.L, y0, y1, .004, 'ADunkel', **N0)
    g.grp = vor
    # verglastes Erdgeschoss, zurückgesetzt unter der Auskragung
    P = ring(RT - 2.1, 18, *vorn)
    for i, (p, q) in enumerate(zip(P[:-1], P[1:])):
        w = Wand([p, q])
        w = w if w.n[0] @ (np.array(w.xz(w.L / 2)) - np.array(MT)) > 0 else Wand([q, p])
        g.scheibe_raum(w, 0, w.L, BO, 5.45, 0, 4)
        kasten(g, w, -.03, .03, BO, 5.45, -.04, .06, 'GMetallH', 'flr')
        for y in (BO + .04, 3.1, 5.41):
            kasten(g, w, 0, w.L, y - .035, y + .035, -.04, .05, 'CRot' if y == 3.1 else 'GMetallH', 'ftb')
    for i, (x, z) in enumerate(ring(RT - .9, 5, W1 + .16, W0 - .16)):
        g.lathe('CBeton', (x, z), [(.19, BO - .3), (.19, 5.45)], 14, **N0)


def attika(g, w, s0, s1, links=0.0, rechts=0.0):
    """glattes Blechband mit einer Längsnut und senkrechten Fugen"""
    if lmlib.GROB:
        g.rect(w, s0, s1, AU, OB, .05, 'CBlech', **N0)
        return
    for u, o in ((AU, 9.18), (9.22, OB)):
        kasten(g, w, s0, s1, u, o, -.3, .05, 'CBlech', 'ftb')
    g.rect(w, s0, s1, 9.16, 9.24, .015, 'ADunkel', **N0)
    vor, g.grp = g.grp, 'nah'
    n = max(1, int(round((s1 - s0) / 2.6)))
    for i in range(1, n):
        s = s0 + (s1 - s0) * i / n
        g.rect(w, s - .010, s + .010, AU, OB, .054, 'ADunkel', **N0)
    g.grp = vor


def vorhang(g, w, s0, s1, d=0.0, feld=1.30):
    """Glaswand der Halle: helle Pfosten, einzelne rote Riegel"""
    if lmlib.GROB:
        g.scheibe_raum(w, s0, s1, BO, AU, d, 4)
        if not lmlib.FLACH:
            g.rect(w, s0, s1, EM0, EM, d + .02, 'CRot', **N0)
        return
    n = max(1, int(round((s1 - s0) / feld)))
    S = [s0 + (s1 - s0) * i / n for i in range(n + 1)]
    ri = himmel(w)
    for a, b in zip(S[:-1], S[1:]):
        g.scheibe_klar(w, a + .025, b - .025, BO + .06, AU - .04, d, ri)
    for s in S:
        x = min(max(s, s0 + .025), s1 - .025)
        kasten(g, w, x - .025, x + .025, BO, AU, d - .10, d + .04, 'GMetallH', 'flr')
    for y, m in ((BO + .03, 'GMetallH'), (2.95, 'CRot'), (4.85, 'CRot'), (6.75, 'CRot'), (AU - .03, 'GMetallH')):
        kasten(g, w, s0, s1, y - .028, y + .028, d - .08, d + .03, m, 'ftb')


def halle(g):
    a = 17.6                                                                         # bis hierher Glas, danach die offene Ecke
    LN_, LW = WNO.L, WNW.L
    vorhang(g, WNO, 0, a)
    vorhang(g, WSW, 0, WSW.L)
    vorhang(g, WSU, 0, WSU.L)
    attika(g, WNO, 0, LN_ + .05)
    attika(g, WNW, -.05, LW)
    attika(g, WSW, 0, WSW.L + .05)
    attika(g, WSU, -.05, WSU.L)
    # Rücksprung der Ecke: Glas quer, dann bis zur Trommel
    p, q = WNO.xz(a, 0), WNO.xz(a, -4.6)
    v = Wand([p, q])
    v = v if v.n[0] @ (np.array(WNO.xz(LN_, -2)) - np.array(p)) > 0 else Wand([q, p])
    vorhang(g, v, 0, v.L)
    # Dach
    B = [(MT[0] + RT * math.cos(t), MT[1] + RT * math.sin(t)) for t in np.linspace(W1, W0 - 2 * math.pi, 6 if lmlib.GROB else 22)]
    ost = [WSU.xz(WSU.L, 0), WNO.xz(0, 0)]
    R = [WNO.xz(LN_, 0), WNW.xz(LW, 0)] + B[::-1] + [WSW.xz(WSW.L, 0)] + ost
    R = [tuple(map(float, r)) for r in R]
    R = [r for i, r in enumerate(R) if math.hypot(r[0] - R[i - 1][0], r[1] - R[i - 1][1]) > .05]
    g.poly('GKies', [(x, OB - .12, z) for x, z in R], n=(0, 1, 0), **ST)
    if lmlib.GROB:
        return
    g.poly('GSoffitW', [(x, DA, z) for x, z in R], n=(0, -1, 0), **N0)
    g.poly('GPlatten', [(x, BO, z) for x, z in R], n=(0, 1, 0), **ST)
    for w in (WNO, WNW, WSW, WSU):
        g.rect(w, 0, w.L, -.4, BO, 0, 'GPlatten', **ST)
    # Innenwand der Trommel und Empore entlang der Ostseite
    mantel(g, 'GIWand', RT - .02, BO, DA, 36, W0 - 2 * math.pi, W1)
    o = Wand([ost[0], ost[1]])                                                       # Steinwand des Bestands, die Halle liegt westlich davon
    if o.n[0] @ (np.array(MT) - np.array(o.xz(1))) < 0:
        o = Wand([ost[1], ost[0]])
    g.poly('GIBoden', [f3(o, 0, 0, EM), f3(o, o.L, 0, EM), f3(o, o.L, 3.2, EM), f3(o, 0, 3.2, EM)], n=(0, 1, 0), **N0)
    g.poly('GIDecke', [f3(o, 0, 0, EM0), f3(o, o.L, 0, EM0), f3(o, o.L, 3.2, EM0), f3(o, 0, 3.2, EM0)], n=(0, -1, 0), **N0)
    g.rect(o, 0, o.L, EM0, EM + 1.0, 3.2, 'CRot', **N0)
    r = Wand([o.xz(o.L, 3.2), o.xz(0, 3.2)])
    g.rect(r, 0, r.L, EM, EM + 1.0, 0, 'CRot', **N0)
    # Ecke: Stützen und Zwischenboden mit roter Brüstung
    E = [WNO.xz(a, 0), WNO.xz(LN_, 0), WNW.xz(LW, 0), WNO.xz(a, -4.6)]
    for y, up in ((EM, True), (EM0, False)):
        g.poly('GPlatten' if up else 'GSoffitW', [(float(x), y, float(z)) for x, z in E], n=(0, 1 if up else -1, 0), **N0)
    for w, s0, s1 in ((WNO, a, LN_), (WNW, 0, LW)):
        kasten(g, w, s0, s1, EM0 - .25, EM + 1.0, -.05, -.02, 'CRot', 'fb')
        v = Wand([w.xz(s1, -.05), w.xz(s0, -.05)])
        g.rect(v, 0, v.L, EM0 - .25, EM + 1.0, 0, 'CRot', **N0)
    for s, d in ((LN_ - .55, -.55), (a + .5, -.55), (LN_ - .9, -4.3)):
        g.lathe('CBeton', WNO.xz(s, d), [(.20, BO - .3), (.20, DA)], 16, **N0)
    # Stützen und Marktstände
    z = random.Random(5)
    for s in np.arange(2.5, o.L - 1, 6.2):
        g.lathe('CBeton', o.xz(s, 3.6), [(.20, BO), (.20, DA)], 14, **N0)
        LICHT.append((f3(o, s, 5.2, 6.6), 260.0))
    for i, s in enumerate(np.arange(2.0, o.L - 3, 5.0)):
        for d in (5.0, 9.0):
            x = np.array(o.xz(s + 1.5, d + .6))
            if np.hypot(*(x - MT)) < RT + 1.6 or not drin(tuple(x), R, 1.6):
                continue
            stand(g, o, s, s + 3.0, d, i * 2 + int(d))
    for i in range(int(o.L / 3.1)):
        for d in (4.8, 8.0):
            x = o.xz(1.5 + 3.1 * i, d)
            if np.hypot(x[0] - MT[0], x[1] - MT[1]) > RT + .8 and drin(x, R, .8):
                leuchte(g, x[0], x[1], DA, .22, True, 'GILicht', 'GMetallH')


def drin(p, R, rand=0.0):
    """Punkt im Vieleck, mit Mindestabstand zum Rand"""
    x, y, n, c = p[0], p[1], len(R), False
    for i in range(n):
        (a, b), (e, f) = R[i], R[(i + 1) % n]
        if (b > y) != (f > y) and x < (e - a) * (y - b) / (f - b) + a:
            c = not c
        v = np.array([e - a, f - b])
        t = np.clip((np.array([x - a, y - b]) @ v) / (v @ v), 0, 1)
        if np.hypot(x - a - v[0] * t, y - b - v[1] * t) < rand:
            return False
    return c


def stand(g, w, s0, s1, d, saat):
    """Marktstand: Theke mit schräger Auslage, Pfosten und Blende"""
    z = random.Random(saat)
    kasten(g, w, s0, s1, BO, BO + .95, d, d + .8, 'GIRegal', 'flrt')
    v = Wand([w.xz(s1, d), w.xz(s0, d)])
    g.rect(v, 0, v.L, BO, BO + .95, 0, 'GIRegal', **N0)
    x = s0 + .05
    while x < s1 - .3:
        b = z.uniform(.35, .55)
        m = z.choice(['GKleidR', 'GLaub', 'GKleidH', 'GSchriftOrange', 'GIRegal'])
        g.poly(m, [f3(w, x, d + .1, BO + 1.18), f3(w, min(s1, x + b), d + .1, BO + 1.18), f3(w, min(s1, x + b), d + .78, BO + .98), f3(w, x, d + .78, BO + .98)], n=(w.n[0][0] * .3, .95, w.n[0][1] * .3), **N0)
        x += b + .03
    for s in (s0 + .04, s1 - .04):
        for q in (d + .04, d + .76):
            kasten(g, w, s - .03, s + .03, BO + .95, BO + 2.5, q - .03, q + .03, 'GMetallDunkel', 'flr')
    m = z.choice(['CRot', 'GKleidH', 'GKleidB', 'GLaub'])
    kasten(g, w, s0 - .05, s1 + .05, BO + 2.35, BO + 2.75, d - .05, d + .95, m, 'flrtb')


def nebenbau(g):
    """niedriger Bau südlich der Halle"""
    P = [(422.72, 250.85), (416.45, 250.16), (416.99, 243.72), (423.44, 244.43)]
    for i in range(3):
        a, b = P[i], P[i + 1]
        w = Wand([b, a])
        c = np.mean(P, 0)
        w = w if w.n[0] @ (np.array(w.xz(w.L / 2)) - c) > 0 else Wand([a, b])
        g.rect(w, 0, w.L, -.5, 5.6, 0, 'CBlech', **N0)
        if lmlib.GROB:
            continue
        kasten(g, w, 0, w.L, 5.45, 5.66, 0, .05, 'GKappe', 'flrtb')
        T = [(.9, 2.0), (w.L - 3.4, w.L - 1.0)] if i < 2 else []
        for u, v in T:
            kasten(g, w, u - .06, v + .06, BO - .1, 3.06, 0, .03, 'GRahmenS', 'flrt')
            kasten(g, w, u, v, BO, 3.0, 0, .05, 'GTorGrau', 'f')
    g.poly('GKies', [(x, 5.6, z) for x, z in P], n=(0, 1, 0), **ST)


def bau():
    g = Geo()
    LICHT.clear()
    trommel(g)
    halle(g)
    nebenbau(g)
    P = ring(RT, 16)[:-1]
    g.kol(P, 5.45, 17.0)
    g.kol(ring(RT - 2.1, 14)[:-1], -.5, 5.45)
    for R in ([WSW.xz(0, 0), WSW.xz(WSW.L, 0), WSU.xz(WSU.L, 0), (425.5, 222.0)], [WNO.xz(0, 0), WNO.xz(17.6, 0), WNO.xz(17.6, -4.6), (425.5, 222.0)]):
        g.kol([tuple(map(float, p)) for p in R], -.5, OB)
    g.kol([tuple(map(float, p)) for p in (WNO.xz(17.6, 0), WNO.xz(WNO.L, 0), WNW.xz(WNW.L, 0), WNO.xz(17.6, -4.6))], EM0 - .25, OB)
    g.kol([(422.72, 250.85), (416.45, 250.16), (416.99, 243.72), (423.44, 244.43)], -.5, 5.6)
    return an_ort(g, MITTE)


def strahler():
    return lampen_ort(LICHT, MITTE)
