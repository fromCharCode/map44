"""Sächsische Staatskanzlei: Eckpavillons und gemeinsame Teile der beiden Kopfbauten.

q = -1 West, q = 1 Ost; a = Abstand von der Mittelachse nach außen, v = Lage quer zur Elbfront.
"""
from kanzleilib import *

PI0, PA_ = 58.1, 77.4                                       # Pavillon: innere und äußere Flucht
AXU = (63.6, 67.65, 71.7)                                   # Achsen der Elb- und Nordseite
KMF = 76.75                                                 # Flucht der Wand zwischen den Pavillons
KTR, KFI, FIU = 24.72, 31.80, 67.6                          # Kopfmitte: Dachfuß, First, Lage des Firsts
PTF, PDF = 28.78, .72                                       # Dachfuß der Pavillons: Höhe und Rücksprung hinter der Attika
ECK, EV = 1.55, .24                                         # Ecklisene: Breite, Vorsprung


class Pavillon:
    def __init__(self, q, v0, v1):
        self.q, self.v0, self.v1 = q, v0, v1
        a, b = sorted((q * PI0, q * PA_))
        self.r = (a, v0, b, v1)
        self.R = Ring([(a, v0), (a, v1), (b, v1), (b, v0)])  # West, Süd, Ost, Nord
        self.kopf = 0 if q < 0 else 2
        self.vor = [(t - ECK, t + ECK, EV) for t in self.R.t[:4]]

    def zug(self, d=0.0, vor=True):
        return self.R.zug(0, self.R.L, self.vor if vor else (), d)


def pav_seite(g, p, i, achsen, alt, gaube, seed):
    """eine Schauseite des Pavillons mit drei Achsen"""
    w = p.R.w[i]
    m = achsen[1]
    unterbau(g, w, 0, w.L, achsen, achsen, alt=alt, seed=seed, rand=(0, w.L), y=(7.45, 9.85, .42), brg=1.72, bru=1.45)
    ops = []
    for s in achsen:
        mitte = s == m
        ops.append(og_fenster(g, w, s, 1.72, 13.0, 16.15, '' if mitte else 'stein', alt=alt))
        ops.append(og_fenster(g, w, s, 1.72, 18.45, 21.55, 'giebel' if mitte else '', alt=alt))
    feld(g, w, ECK, w.L - ECK, GO, 24.2, ops, alt=alt)
    for a, b in ((0, ECK), (w.L - ECK, w.L)):                # Ecklisenen
        g.box(w, a, b, GO, 24.2, 0, EV, 'Stone', faces='flr', age=alt + .04, ash=1)
        lisene(g, w, a + .22, b - .22, 12.2, 23.4, d=.05, d0=EV, alt=alt)
    x = [ECK] + sorted(v for s in achsen for v in (s - 1.36, s + 1.36)) + [w.L - ECK]
    for a, b in zip(x[::2], x[1::2]):
        if b - a > .2:
            lisene(g, w, a, b, GO, 22.6, d=.10, alt=alt)
    # Balkonplatte unter dem mittleren Fenster
    for k in (-1, 1):
        konsole(g, w, m + k * 1.42, 16.15, 17.42, .40, .62, age=alt + .08)
        block(g, w, m + k * 1.42 - .20, m + k * 1.42 + .20, 13.0, 16.15, 0, .08, alt, faces='flr')
    g.sweep('Stone', [(m - 1.92, 0), (m - 1.92, .58), (m + 1.92, .58), (m + 1.92, 0)], [(-.6, 17.40), (.02, 17.42), (.06, 17.52), (.18, 17.58), (.20, 17.62), (.20, 17.80), (.12, 17.88), (-.6, 17.92)], w=w, age=alt + .18, ash=0)
    block(g, w, m - 1.7, m + 1.7, 17.88, 18.25, 0, .40, alt + .10, faces='flrt')
    # Attikageschoss
    ops = []
    for s in achsen:
        if s == m and gaube:
            continue
        o = Op(s, 1.62, 26.02, 27.22, 'seg', .46, n=8)
        ops.append(fenster2(g, w, o, dep=.30, frame=FASG, alt=alt + .04, kp=.62, sp=6, ob=1, un=(.3,)))
        haube(g, w, s, 27.80, 2.30, 'seg', rise=.36, dick=.22, aus=.28, age=alt + .16)
        schlussstein(g, w, s, 27.62, 28.36, .48, .34, d=.30, alt=alt + .08)
        block(g, w, s - .98, s + .98, 25.86, 26.02, 0, .16, alt + .18, faces='flrtb')
    n_ = [(m - 2.62, m + 2.62)] if gaube else []
    fl = [(0, n_[0][0]), (n_[0][1], w.L)] if gaube else [(0, w.L)]
    for a, b in fl:
        g.panel(w, a, b, 25.5, 28.15, [o for o in ops if a < o.c < b], age=alt + .06, ash=1)
    for s in (m - 6.05, m - 2.03, m + 2.03, m + 6.05):
        if gaube and abs(s - m) < 2.7:
            continue
        block(g, w, s - .50, s + .50, 25.6, 28.05, 0, .17, alt + .08)
        kupfermedaillon(g, w, s, 28.02, .22)
    if gaube:
        kronengaube(g, w, m, alt + .04)


def kupfermedaillon(g, w, s, y, d):
    """ovales Schild in Kupfer mit seitlichen Voluten und einem Zapfen über dem Traufgesims"""
    x, z = w.xz(s, d - .12)
    if lmlib.GROB:
        block(g, w, s - .5, s + .5, y, y + .8, d - .3, d + .2, .4, GRUEN)
        return
    g.fig('sk_medaillon', x, y, z, w.yaw(s), 1.0, GRUEN)
    x, z = w.xz(s, d - .02)
    g.lathe(GRUEN, (x, z), [(.10, y + .74), (.12, y + .80), (.07, y + .86), (.15, y + 1.0), (.17, y + 1.10), (.12, y + 1.24), (.04, y + 1.36), (0, y + 1.48)], 9, age=.4, ash=0)


def kronengaube(g, w, m, alt):
    """hohe Steingaube über der Mittelachse: Bogenfenster, Konsolpfeiler, Rundgiebel, Krone und zwei Reichsäpfel"""
    o = Op(m, 1.92, 25.95, 27.86, 'seg', .72, n=12)
    d = .16
    fenster2(g, w, o, d=d, dep=.42, frame=[(.34, 0), (.34, .06), (.26, .09), (.22, .05), (.08, .04), (.05, .07), (0, .05)], alt=alt, kp=.58, sp=4, ob=2, un=(.32,), raum=1)
    P = schwung([(m - 2.62, 28.42), (m - 2.62, 28.42), (m - 2.2, 28.46), (m - 1.7, 28.74), (m - 1.0, 29.38), (m, 29.70), (m + 1.0, 29.38), (m + 1.7, 28.74), (m + 2.2, 28.46), (m + 2.62, 28.42), (m + 2.62, 28.42)], 6)
    stirnwand(g, w, [(a, b + .05) for a, b in P], 25.5, o, d=d, tief=.9, alt=alt, ash=0)
    Q = [(a + (a - m) * .10, b) for a, b in P]
    giebelgesims(g, w, Q, d=d, tief=1.6, dick=.36, aus=.42, alt=alt + .14)
    schlussstein(g, w, m, 28.50, 29.62, .62, .36, d=.20, alt=alt + .06, d0=d)
    for k in (-1, 1):
        x = m + k * 1.86
        block(g, w, x - .24, x + .24, 25.6, 27.30, d, d + .12, alt + .04)
        konsole(g, w, x, 27.20, 28.42, .50, .40, age=alt + .08)
        block(g, w, m + k * 2.38 - .18, m + k * 2.38 + .18, 25.6, 28.42, d - .04, d + .07, alt)
        kugel(g, w, m + k * 2.42, 28.78, d=-.12, r=.31, sockel=.72, smat=GRUEN, alt=.8)
    block(g, w, m - 1.35, m + 1.35, 25.72, 25.95, 0, d + .16, alt + .16, faces='flrt')
    # Tonnendach hinter dem Giebel
    if not lmlib.FLACH:
        n = 6 if lmlib.GROB else 14
        x = np.linspace(m - 2.3, m + 2.3, n)
        y = np.interp(x, [a for a, b in P], [b for a, b in P]) + .33
        SS, DD = np.meshgrid(x, [-.5, -3.6], indexing='ij')
        N = np.zeros(SS.shape + (3,))
        N[..., 1] = 1
        N[..., 0] = -np.gradient(y, x)[:, None]
        N /= np.linalg.norm(N, axis=-1, keepdims=True)
        V, N = w.map(SS, np.repeat(y[:, None], 2, 1), DD, N)
        g.grid(ROT, V, N, np.stack([SS, DD], -1), age=.4, ash=1)
    # Sockel und Krone
    for a, b, y0, y1 in ((.66, .50, 29.9, 30.22), (.52, .40, 30.22, 30.62)):
        pfahl(g, w, m, -.28, a, b, y0, y1, alt + .22)
    x, z = w.xz(m, -.28)
    g.fig('sk_krone', x, 30.60, z, w.yaw(m), 1.0)


def pav_glatt(g, p, i, alt, ops=()):
    """innere Seiten: Quader unten, glatte Wand oben, am Flügel und Kopfbau großenteils verdeckt"""
    w = p.R.w[i]
    g.panel(w, 0, w.L, 3.45, GU, [], age=alt + .1, ash=1)
    feld(g, w, 0, w.L, GO - .1, 28.15, list(ops), alt=alt)
    for a, b in ((0, ECK), (w.L - ECK, w.L)):
        g.box(w, a, b, GO, 24.2, 0, EV, 'Stone', faces='flr', age=alt + .04, ash=1)
    for s in (w.L / 2 - 6.05, w.L / 2 - 2.03, w.L / 2 + 2.03, w.L / 2 + 6.05):
        if .4 < s < w.L - .4:
            kupfermedaillon(g, w, s, 28.02, .22)
            block(g, w, s - .50, s + .50, 25.6, 28.05, 0, .17, alt + .08)


def pavillon(g, q, v0, v1, aussen, alt, kupfergaube_=False, seed=0):
    """Eckpavillon; aussen = 'sued' oder 'nord': die Schauseite neben der Kopfseite"""
    p = Pavillon(q, v0, v1)
    m = (v0 + v1) / 2
    for i in range(4):
        w = p.R.w[i]
        if i == p.kopf:
            pav_seite(g, p, i, sorted(sn(w, m + k * 4.05) for k in (-1, 0, 1)), alt, False, seed + i)
        elif i == (1 if aussen == 'sued' else 3):
            pav_seite(g, p, i, sorted(sn(w, q * u) for u in AXU), alt, True, seed + i)
        else:
            pav_glatt(g, p, i, alt)
    P = p.zug()
    C = dict(closed=True, caps=False)
    zug(g, p.zug(vor=False), SOCKEL, alt=alt + .16, **C)
    zug(g, p.zug(vor=False), SBAND, alt=alt + .12, **C)
    zug(g, P, [(-.30, 11.08)] + GURT, alt=alt + .12, **C)      # die Verkröpfung steht vor, unten bis auf die Quader schließen
    zug(g, P, [(0, 11.5), (.07, 11.52), (.07, 12.05), (.02, 12.12), (-.1, 12.13)], alt=alt + .06, **C)
    zug(g, P, heb(KRANZ, 25.05), alt=alt + .14, **C)
    zug(g, P, [(.745, 25.57), (.79, 25.61), (.79, 25.70), (.70, 25.74), (-.5, 25.86)], alt=.4, mat=GRUEN, **C)
    # Traufgesims in Kupfer
    # an der Kronengaube setzt es aus
    i = 1 if aussen == 'sued' else 3
    s = sn(p.R.w[i], q * AXU[1])
    ta, te = p.R.at(i, s + 2.32), p.R.at(i, s - 2.32) + p.R.L
    zug(g, p.R.zug(ta, te), [(.0, 27.98), (.10, 28.02), (.14, 28.12), (.20, 28.18), (.20, 28.44), (.26, 28.50), (.26, 28.62), (.16, 28.72), (-1.0, 28.86)], alt=.38, mat=GRUEN, caps=True)
    # Dach
    a, v0_, b, v1_ = p.r
    ia, ib = (2.35, 2.75) if q < 0 else (2.75, 2.35)          # der Knick liegt nach LoD2 außen etwas weiter zurück
    r1 = (a + ia, v0_ + 2.35, b - ib, v1_ - 2.35)
    mu = (r1[0] + r1[2]) / 2
    mansarde(g, (a + PDF, v0_ + PDF, b - PDF, v1_ - PDF), PTF, r1, 32.46, (mu - 1.85, m, mu + 1.85, m), 37.08)
    if kupfergaube_:
        kupfergaube(g, p.R.w[p.kopf], sn(p.R.w[p.kopf], m))
    return p


def kupfergaube(g, w, s):
    """kleine Gaube ganz aus Kupfer in der unteren Dachfläche der Westseite"""
    f = lambda y: PDF + (y - PTF) * (2.4 - PDF) / (32.46 - PTF)
    y0, d = 29.95, -f(29.95) + .35
    o = Op(s, .92, y0 + .72, y0 + .94, 'seg', .34, n=7)
    P = schwung([(s - 1.22, y0 + .20), (s - 1.05, y0 + .24), (s - .98, y0 + .9), (s - .98, y0 + .9), (s - .74, y0 + 1.42), (s, y0 + 1.72), (s + .74, y0 + 1.42), (s + .98, y0 + .9), (s + .98, y0 + .9), (s + 1.05, y0 + .24), (s + 1.22, y0 + .20)], 5)
    r0, g.raum = g.raum, KELLER_
    g.fenster(w, o, .14, d=d, frame=[(.16, 0), (.16, .06), (.05, .08), (0, .04)], cols=3, rows=2, bar=.03, rahmen=.04, glas='GlasHaus', holz=WEISS, mat=GRUEN, age=.3, ash=0)
    g.raum = r0
    stirnwand(g, w, P, y0, o, d=d, tief=.3, alt=.35, mat=GRUEN, ash=0, hinten=False)
    K = P[4:-4] if not lmlib.GROB else P[1:-1]
    g.sweep(GRUEN, K, [(.10, -2.0), (.10, .16), (.03, .18), (0, 0)], w=w, plane='v', base=d, caps=False, age=.4, ash=0)
    for k in (-1, 1):
        g.poly(GRUEN, [w.map(np.array(s + k * .98), np.array(y), np.array(e)) for y, e in ((y0, d), (y0 + 1.0, d), (y0 + 1.0, -f(y0 + 1.0) - .2), (y0, -f(y0) - .1))], n=(w.t[0][0] * k, 0, w.t[0][1] * k), age=.45, ash=0)
        g.scheibe(w, s + k * .80, y0 + 1.02, [(.15, d), (.15, d + .09), (.08, d + .12), (0, d + .10)], 10, GRUEN, age=.3, ash=0)
    block(g, w, s - 1.25, s + 1.25, y0 - .02, y0 + .10, d - .1, d + .14, .45, GRUEN, faces='flrt')


def dach_k(y):
    """Abstand der äußeren Dachfläche der Kopfmitte von der Wandflucht"""
    return -.55 + (y - KTR) * (KMF - FIU + .55) / (KFI - KTR)


def kopfmitte(g, q, v0, v1, achsen, alt, seed, luecke=None, giebelachse=None):
    """Wand zwischen den Pavillons mit Gesimsen; luecke = (s0, s1) für den Risalit"""
    w = kopfwand(q, v0, v1, KMF)
    st = [(0, w.L)] if luecke is None else [(0, luecke[0]), (luecke[1], w.L)]
    for a, b in st:
        s = [x for x in achsen if a < x < b]
        ganz = [giebelachse] if giebelachse and a < giebelachse[0] < b else []
        unterbau(g, w, a, b, [x for x in s if not any(k[0] < x < k[1] for k in ganz)], [x for x in s if not any(k[0] < x < k[1] for k in ganz)], alt=alt, seed=seed, ganz=ganz)
        ops = []
        for x in s:
            mitte = bool(ganz) and ganz[0][0] < x < ganz[0][1]
            ops.append(og_fenster(g, w, x, 1.62, 12.85, 15.95, 'giebel' if mitte else 'stein', alt=alt))
            ops.append(og_fenster(g, w, x, 1.62, 18.25, 21.30, '', alt=alt))
        feld(g, w, a, b, GO, 23.4, ops, alt=alt)
        P = [w.xz(a, 0), w.xz(b, 0)]
        for pr in (SOCKEL, SBAND):
            for c, e in ([(a, b)] if not ganz else [(a, ganz[0][0]), (ganz[0][1], b)]):
                zug(g, [w.xz(c, 0), w.xz(e, 0)], pr, alt=alt + .14)
        zug(g, P, GURT, alt=alt + .12)
        zug(g, P, [(0, 17.95), (.09, 17.98), (.13, 18.06), (.13, 18.12), (0, 18.16)], alt=alt + .10)
        zug(g, P, [(.0, 21.92), (.08, 21.96), (.08, 22.08), (.12, 22.12), (.12, 22.22), (0, 22.28)], alt=alt + .08)
        zug(g, P, KRANZ, 24.0, alt=alt + .14)
        zug(g, P, [(.745, 24.52), (.78, 24.56), (.78, 24.66), (.72, 24.70), (-.7, 24.80)], alt=.4, mat=GRUEN)
    return w


def kopfdach(g, q, v0, v1, w, kamine, gauben_):
    """Satteldach zwischen den Pavillons mit Schornsteinen und Fledermausgauben"""
    x = lambda a: q * a
    F = [(x(KMF + .55), KTR, v0 - 3.5), (x(KMF + .55), KTR, v1 + 3.5), (x(FIU), KFI, v1 + 5.5), (x(FIU), KFI, v0 - 5.5)]
    dachteil(g, F)
    dachteil(g, [(x(PI0), 25.6, v0 - 3.5), (x(PI0), 25.6, v1 + 3.5), (x(FIU), KFI, v1 + 5.5), (x(FIU), KFI, v0 - 5.5)])
    first(g, (x(FIU), KFI, v0 - 5.5), (x(FIU), KFI, v1 + 5.5), .15)
    schneefang(g, (x(KMF + .1), KTR + .25, v0), (x(KMF + .1), KTR + .25, v1))
    for a, v in kamine:
        y = KFI - abs(a - FIU) * (KFI - KTR) / (KMF - FIU)
        schornstein_(g, x(a), v, y - .8, 32.35 + (.7 if abs(a - FIU) < 3 else 0), .44, .58)
    for v in gauben_:
        fledermaus(g, w, sn(w, v), 25.75, dach_k)
    # Innenseite: Hofwand
    i = west(v0, v1, x(PI0)) if q > 0 else ost(v0, v1, x(PI0))
    ops = []
    for s in np.arange(2.2, i.L - 1.5, 3.9):
        for ya, yb in ((7.4, 10.0), (12.4, 15.2), (17.4, 20.0)):
            ops.append(fenster2(g, i, Op(float(s), 1.45, ya, yb), dep=.24, frame=FASG, alt=.35))
    lochwand(g, i, 0, i.L, FUSS, 25.6, ops, mat='PutzCreme', age=.35, ash=0)
    zug(g, [i.xz(0, 0), i.xz(i.L, 0)], [(0, 25.1), (.08, 25.14), (.32, 25.46), (.34, 25.58), (-.2, 25.72)], alt=.4)


def zeltdach(g, q, u, v, h=4.25):
    """Glaszelt über dem Treppenhaus am Anschluss der Nordflügel: verputzter Unterbau, Metallkranz, Glaspyramide mit Sprossen"""
    c = (q * u, v)
    r = lambda k: [(c[0] - k, v - k), (c[0] - k, v + k), (c[0] + k, v + k), (c[0] + k, v - k)]
    g.sweep('PutzWeiss', r(h - .25), [(0, 24.0), (0, 29.0)], closed=True, smooth=False, age=.3, ash=0)
    g.sweep('Zink', r(h - .25), [(0, 28.8), (.12, 28.86), (.32, 29.1), (.34, 29.32), (-.2, 29.40), (-.9, 29.78)], closed=True, age=.4, ash=0)
    k = h - 1.05
    P = r(k)
    top = (c[0], 34.35, c[1])
    for i in range(4):
        a, b = P[i], P[(i + 1) % 4]
        A, B_ = np.array([a[0], 29.72, a[1]]), np.array([b[0], 29.72, b[1]])
        g.dach('GlasHaus', [tuple(A), tuple(B_), top], age=0, ash=0)
        g.tube('Zink', [tuple(A), top], .07, 5, age=.3, ash=0)
        if lmlib.GROB:
            continue
        T = np.array(top)
        for t in np.linspace(0, 1, 9)[1:-1]:
            p = A + (B_ - A) * t
            f = 1 - 2 * abs(t - .5)
            g.tube('Zink', [tuple(p + np.array([0, .03, 0])), tuple(p + ((A if t < .5 else B_) * 0 + T - (A + B_) / 2) * f + np.array([0, .03, 0]))], .028, 4, age=.3, ash=0)


def kopf_kollision(g, q, v0, v1, n0, s1):
    def k(a, b, c, d, y):
        x = sorted((q * a, q * b))
        kasten_(g, x[0], c, x[1], d, -1.0, y)
    for a, b in ((n0, v0), (v1, s1)):
        k(PI0, PA_, a, b, 28.6)
        k(PI0 + 2.2, PA_ - 2.2, a + 2.2, b - 2.2, 32.6)
        k(PI0 + 5.5, PA_ - 5.5, a + 5, b - 5, 36.0)
    k(PI0, KMF, v0, v1, KTR)
    k(PI0 + 4, KMF - 4, v0, v1, 28.8)
    k(PI0 + 7, KMF - 7, v0, v1, 31.6)
