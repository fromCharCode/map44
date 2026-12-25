"""Sächsisches Finanzministerium: gemeinsame Maße, Geschosszonen, Fenster, Gebälk und Dächer der sechs Teilmodelle.

Rahmen: Ursprung in der Mitte der Anlage, x = u (nach Osten längs der Elbfront), z = v (nach Süden zur Elbe), y = Höhe im Spiel.
Belegt: Grundriss aus LoD2 (DESNATP1Ak0000UU, DESNATP1Ak0000UW); Achsen und Höhen aus vier gelösten Kameras (Elbfront, Mittelbau, Ostkopf,
Nordfront), an der Elbfront und am Ostkopf rund ±0,15 m genau. Angenommen: Westkopf nach dem Ostkopf ergänzt, wo die Fotos ihn verdecken;
Höfe nur nach Luftbildern und Hoffotos; Räume hinter den Fenstern frei.
"""
import kanzleilib
from kanzleilib import *
from akademielib import modillons, ionisch, schrift

OX, OZ, YAW = 1019.58, -696.33, -6.269
EV, UV, SV = .20, .26, .45                                  # Vorsprung von Erdgeschoss, Untergeschoss und Sockel vor die Obergeschosse
FUSS, SOK = .35, 4.22
UGZ, EGZ = (4.25, 6.68, 4), (7.00, 11.83, 10)               # Quaderzonen: Unterkante, Oberkante, Schichten
SCH = .483
YK = 7.00 + 6 * SCH                                         # Kämpfer der Rundbogenfenster, liegt auf einer Lagerfuge
OG0, AR, TRF = 12.40, 21.75, 24.24                          # Beginn der Obergeschosse, Unterkante Architrav, Oberkante Hauptgesims
F1, F2 = (13.35, 16.30), (19.06, 21.08)                     # Fenster im ersten und zweiten Obergeschoss
ROT, SCHIEFER, BLECH = 'FensterRot', 'Schiefer', 'BlechDunkel'
HELL, WAND, DUNKEL, SCHWARZ = .10, .24, .52, .84            # Patina: Werkstücke, Wandflächen, Quaderpfeiler, Attika

SOCKEL = [(SV, FUSS), (SV, 3.78), (.49, 3.84), (.52, 3.92), (.52, 4.0), (.46, 4.12), (.34, 4.16), (.30, 4.22), (.05, 4.26)]
SBAND = [(.05, 6.64), (.30, 6.68), (.32, 6.74), (.36, 6.80), (.36, 6.88), (.27, 6.97), (.05, 7.02)]
GURT = [(.05, 11.80), (.23, 11.83), (.25, 11.90), (.33, 11.96), (.38, 12.02), (.38, 12.16), (.30, 12.24), (.20, 12.32), (.08, 12.39), (-.03, 12.42)]
GURT2 = [(-.02, 18.54), (.04, 18.56), (.06, 18.66), (.14, 18.74), (.17, 18.80), (.17, 18.89), (.06, 18.97), (-.02, 18.99)]
ARCHI = [(-.02, 21.73), (.05, 21.75), (.05, 21.90), (.08, 21.92), (.08, 22.07), (.14, 22.15), (.17, 22.19), (.17, 22.25), (.05, 22.28), (.05, 23.15)]
KRANZ = [(.05, 23.14), (.09, 23.17), (.10, 23.21), (.22, 23.36), (.25, 23.42), (.25, 23.47), (.29, 23.48), (.29, 23.80), (.95, 23.82), (.97, 23.83), (.97, 24.02), (1.03, 24.05),
         (1.12, 24.14), (1.17, 24.20), (1.17, 24.25), (-.20, 24.36)]
ATTIKA = [(-.10, 24.30), (-.10, 24.44), (-.16, 24.49), (-.16, 24.88), (-.10, 24.93), (-.07, 24.98), (-.07, 25.05), (-.55, 25.08)]


def info(datei, notiz, **k):
    return dict({"file": datei, "x": OX, "z": OZ, "y": 0.0, "yaw": YAW, "teilhoehe": 60.0, "zelle": 34.0, "boden": -.2, "flutref": 75.0, "notes": notiz}, **k)


def strahler():
    # Elbfront wie an der Staatskanzlei, dazu Leuchten auf dem Boden der Säulenhalle und auf dem Hauptgesims vor dem Giebelbild
    L = kanzleilib.elbstrahler(lambda u: 38.5 if abs(u) < 17 else 32.6 if abs(u) < 54 else 35.5, 76, 10)
    return L + [((u, 12.9, 36.9), 60.0) for u in (-11, -6.6, -2.2, 2.2, 6.6, 11)] + [((u, 24.7, 38.2), 90.0) for u in (-11, -5.5, 0, 5.5, 11)]


def ansicht(kam, ziel, fov=60, sonne=(200, 35)):
    a, b = math.cos(math.radians(YAW)), math.sin(math.radians(YAW))
    w = lambda p: (OX + a * p[0] + b * p[2], p[1], OZ - b * p[0] + a * p[2])
    return (w(kam), w(ziel), fov, sonne)


# Mauerwerk aus ockerbraunen Quadern, davor stehen die hellen Werkstücke (Gewände, Vorlagen, Gebälk) aus grauweißem Sandstein
QU = 'NstQuader'
_quaderwand = quaderwand


def quaderwand(*a, **k):
    k.setdefault('mat', QU)
    return _quaderwand(*a, **k)


# ---------------------------------------------------------------- Umriss
def versetzt(P, d, zu=False):
    """Linienzug parallel nach außen verschoben, Ecken auf Gehrung"""
    P = np.array(P, float)
    n = len(P)
    t = np.roll(P, -1, 0) - P
    t /= np.maximum(1e-9, np.linalg.norm(t, axis=1))[:, None]
    m = np.stack([-t[:, 1], t[:, 0]], 1)
    Q = []
    for i in range(n):
        a = m[i - 1] if i or zu else m[0]
        b = m[i] if i < n - 1 or zu else m[n - 2]
        Q.append(tuple(P[i] + (a + b) / (1 + a @ b) * d))
    return Q


class Front:
    """Umriss eines Baukörpers in der Flucht der Obergeschosse, von außen gesehen von links nach rechts"""

    def __init__(self, P, zu=False):
        self.P, self.zu = [tuple(map(float, p)) for p in P], zu
        self.n = len(P) - (0 if zu else 1)

    def wand(self, i, d=0.0):
        Q = versetzt(self.P, d, self.zu)
        return Wand([Q[i], Q[(i + 1) % len(Q)]])

    def innen(self, i):
        """liegt am Anfang und am Ende der Seite eine einspringende Ecke?"""
        P, n = np.asarray(self.P, float), len(self.P)
        kreuz_ = lambda u, v: u[..., 0] * v[..., 1] - u[..., 1] * v[..., 0]
        k = lambda j: float(kreuz_(P[j % n] - P[(j - 1) % n], P[(j + 1) % n] - P[j % n]))
        o = float(kreuz_(P, np.roll(P, -1, 0)).sum())
        return k(i) * o < -1e-6, k(i + 1) * o < -1e-6

    def teile(self, luecken=(), von=0, bis=None):
        """Linienzüge ohne die Lücken [(Seite, ca, cb)], ca und cb als Hauskoordinate"""
        L, akt = [], [self.P[von]]
        for i in range(von, self.n if bis is None else bis):
            w = self.wand(i)
            for a, b in sorted(tuple(sorted((sn(w, a), sn(w, b)))) for j, a, b in luecken if j == i):
                if a > .01:
                    akt.append(w.xz(a, 0))
                if len(akt) > 1:
                    L.append(akt)
                akt = [w.xz(b, 0)] if b < w.L - .01 else []
            akt.append(self.P[(i + 1) % len(self.P)])
        if len(akt) > 1:
            L.append(akt)
        return L


def glied(g, L, prof, alt=.4, mat='Stone', zu=False, **k):
    for P in L:
        g.sweep(mat, P, prof, age=alt, ash=0, caps=not zu, closed=zu, **k)


# ---------------------------------------------------------------- Unter- und Erdgeschoss
class Bogenloch:
    """Rundbogenfenster im Quaderwerk mit einem Fächer strahlig versetzter Keilsteine, die oben am Gurt enden"""
    ganz, bank = None, False

    def __init__(self, op, zone=EGZ, seit=.72, hoch=2.30, n=9, hell=.45):
        self.op, self.ys, self.zone, self.n, self.hell = op, op.y1, zone, n, hell
        self.c, self.R, self.A, self.B = op.c, op.w / 2, op.w / 2 + seit, hoch

    def h(self, y):
        if y < self.op.y0 - .02:
            return self.R + .10                              # Brüstungsfeld unter dem Fenster
        if y <= self.ys + 5e-4:
            return self.R
        return self.A * math.sqrt(max(0, 1 - ((y - self.ys) / self.B) ** 2))

    def faecher(self, g, w, tief, al):
        qo = self.zone[1]
        th = np.linspace(math.pi, 0, self.n + 1)
        e = lambda t: self.A * self.B / math.hypot(self.B * math.cos(t), self.A * math.sin(t))
        for i in range(self.n):
            if i == self.n // 2:
                continue                                      # der Schlussstein steht als eigener Block davor
            a, b = th[i], th[i + 1]
            p = lambda r, t: (self.c + r * math.cos(t), self.ys + r * math.sin(t))
            Q = [p(self.R, b), p(self.R, a)]
            for t in (a, b):
                r = e(t)
                if self.ys + r * math.sin(t) > qo:
                    r = (qo - self.ys) / math.sin(t)
                Q.append(p(r, t))
            a_ = al()
            stein(g, w, Q, -tief, .0, age=min(a_, self.hell * a_ + .06), mat=QU, fase=.022, fug=.007)


class Sturzloch:
    """Rechteckfenster im Bossenwerk mit scheitrechtem Sturz aus zwei Keilsteinen und Schlussstein"""
    ganz, bank = None, False

    def __init__(self, op, zone=UGZ, kl=1.0):
        self.op, self.ys, self.zone, self.c, self.kl = op, op.y1, zone, op.c, kl

    def h(self, y):
        o = self.op
        return o.w / 2 if y <= o.y1 + .02 else o.w / 2 + .34 * self.kl * (y - o.y1) / (self.zone[1] - o.y1)

    def faecher(self, g, w, tief, al):
        o, qo = self.op, self.zone[1]
        rnd = np.random.default_rng(int(abs(o.c) * 97) % 9973)
        for q in (-1, 1):
            Q = [(o.c + q * .17 * self.kl, o.y1), (o.c + q * o.w / 2, o.y1), (o.c + q * (o.w / 2 + .33 * self.kl), qo), (o.c + q * .23 * self.kl, qo)]
            stein(g, w, Q, -tief, 0, fase=.03, fug=.008, age=al(), mat='Bossen', kissen=.05, rnd=rnd)


def kreuz(g, w, o, zz, kp=.66, un=(), oben=True, mat=ROT, br=.10):
    """roter Kreuzstock: Mittelpfosten, Kämpfer, Sprossen; oben = Pfosten läuft auch durch das Oberlicht"""
    if lmlib.FLACH:
        return
    y1 = o.top
    yk = o.y0 + (y1 - o.y0) * kp
    h = o.half(yk)
    g.box(w, o.c - br / 2, o.c + br / 2, o.y0, y1 - .02 if oben else yk, zz, zz + .075, mat, faces='flr', **N0)
    g.box(w, o.c - h, o.c + h, yk - .06, yk + .06, zz, zz + .10, mat, faces='ftb', **N0)
    for f in un:
        y = o.y0 + (y1 - o.y0) * f
        g.box(w, o.a, o.b, y - .025, y + .025, zz, zz + .05, mat, faces='ftb', **N0)


FASQ_ = [(.05, -.045), (.05, .0), (0, .0)]


def scheibe_(g, w, o, d=0.0, dep=.34, frame=None, raum=AMT, alt=HELL, holz_=ROT, hz=True, mat='Stone', **k):
    r0, g.raum = g.raum, raum
    g.fenster(w, o, dep, d=d, frame=frame, mat=mat, cols=1, rows=1, rahmen=.075, glas='GlasHaus', holz=holz_, age=alt, ash=0)
    g.raum = r0
    if hz:
        kreuz(g, w, o, d - dep + .02, mat=holz_, **k)
    return o


@nah
def stabgitter(g, w, o, d=-.04, step=.15, y0=None):
    """Eisengitter in der Laibung: senkrechte Stäbe, zwei Querstäbe"""
    ya = o.y0 + .04 if y0 is None else y0
    for i in range(1, int(round(o.w / step))):
        x = o.a + o.w * i / round(o.w / step)
        a, b = w.xz(x, d)
        g.tube('Eisen', [(a, ya, b), (a, float(o.hi(x)) - .03, b)], .012, 4, **N0)
    for y in ((ya + .18, o.top - .22) if y0 is None else (ya,)):
        h = o.half(y)
        a, b = w.xz(o.c - h, d + .01), w.xz(o.c + h, d + .01)
        g.tube('Eisen', [(a[0], y, a[1]), (b[0], y, b[1])], .015, 4, **N0)


def ug_f(g, w, s, br=1.20, alt=.5, kl=1.0):
    o = Op(s, br, 4.62, UGZ[0] + 3 * (UGZ[1] - UGZ[0]) / 4)
    scheibe_(g, w, o, dep=.42, frame=FASQ_, raum=KELLER_, alt=alt, kp=.62)
    stabgitter(g, w, o, -.10)
    block(g, w, s - br / 2, s + br / 2, UGZ[0], o.y0, -.42, .02, alt + .1, faces='ft')
    schlussstein(g, w, s, o.y1 - .05, UGZ[1] + .03, .46 * kl, .34 * kl, d=.10, alt=HELL + .06)
    return Sturzloch(o, kl=kl)


def ringband(g, w, s0, s1, y0, y1, d, alt=.3, tief=.10, mitten=None):
    """Brüstungsfüllung aus aneinandergereihten Steinringen; -> Ringmitten. mitten gibt sie vor (Rückseite einer gebogenen Brüstung)"""
    r = (y1 - y0) / 2
    n = max(1, int(round((s1 - s0) / (2 * r * 1.02))))
    p = (s1 - s0) / n
    mitten = [s0 + p * (i + .5) for i in range(n)] if mitten is None else mitten
    ops = [Op(m, min(p, 2 * r) * .66, y0 + r * .34, y1 - r * .34, 'oval', n=12) for m in mitten]
    if lmlib.GROB:
        g.rect(w, s0, s1, y0, y1, d, age=alt + .1, ash=0)
        return mitten
    g.panel(w, s0, s1, y0, y1, ops, d=d, age=alt, ash=0)
    for o in ops:
        g.sweep('Stone', o.contour(), [(0, 0), (0, -tief)], w=w, plane='v', closed=True, base=d, age=alt + .2, ash=0)
    return mitten


def eg_f(g, w, s, br=1.53, y0=7.96, alt=.4, ringe=False, luenette=False, n=9, hell=.45, tuer_=False, seit=.72):
    """Rundbogenfenster mit Schlussstein, Sohlbank und glattem Brüstungsfeld"""
    o = Op(s, br, y0, YK, 'arch', n=16)
    kp = (YK - y0) / (o.top - y0)
    scheibe_(g, w, o, dep=.40, frame=FASQ_, alt=alt * .6, kp=kp, un=() if tuer_ else (.27,), raum=AMT)
    if luenette:
        stabgitter(g, w, o, -.10, y0=YK + .10)
    R = br / 2
    if tuer_:
        g.rect(w, o.a, o.b, y0, y0 + 1.0, -.33, 'TuerRot', **N0)
    else:
        block(g, w, s - R - .10, s + R + .10, 7.0, y0 - .14, -.06, -.02, alt * .7, faces='f')
        block(g, w, s - R - .16, s + R + .16, y0 - .15, y0, -.06, .13, alt * .8 + .1, faces='flrtb', c=.02)
        if not lmlib.GROB:
            for q in (-1, 1):
                x = s + q * (R - .02)
                block(g, w, x - .11, x + .11, 7.02, y0 - .15, -.06, .06, alt * .7, faces='flr')
        if ringe:
            ringband(g, w, s - R + .12, s + R - .12, 7.10, y0 - .20, .04, alt * .7)
    schlussstein(g, w, s, o.top - .03, EGZ[1] + .02, .30 + R * .36, .14 + R * .26, d=.11, alt=HELL + .05)
    return Bogenloch(o, n=n, hell=hell, seit=seit)


def unterbau_(g, F, i, ug, eg, ganz=(), alt=.42, seed=0, br=1.53, hellq=.16, **k):
    """Bossenwerk und Quaderwerk einer Seite; ug, eg = Fensterachsen, ganz = Felder ohne Quader, alles als Hauskoordinate"""
    wu, we = F.wand(i, UV), F.wand(i, EV)
    U = [(c[2] if len(c) > 2 else ug_f)(g, wu, sn(wu, c[0]), alt=alt + .1, **c[1]) if isinstance(c, tuple) else ug_f(g, wu, sn(wu, c), alt=alt + .1) for c in ug]
    E = [(c[2] if len(c) > 2 else eg_f)(g, we, sn(we, c[0]), alt=alt, **c[1]) if isinstance(c, tuple) else eg_f(g, we, sn(we, c), br, alt=alt, **k) for c in eg]
    f = lambda w: [Loch(ganz=tuple(sorted((sn(w, a), sn(w, b))))) for a, b in ganz]
    k_ = dict(innen=F.innen(i))
    quaderwand(g, wu, 0, wu.L, U + f(wu), alt=alt + .20, seed=seed, rand=(0, wu.L), tief=.055, zone=UGZ, laenge=1.18, zier=False, streu=.13, hell=.04, fase=.028, fug=.008, mat='Bossen', kissen=.055, **k_)
    quaderwand(g, we, 0, we.L, E + f(we), alt=alt, seed=seed + 50, rand=(0, we.L), tief=.05, zone=EGZ, laenge=1.06, zier=False, streu=.13, hell=hellq, fase=.026, fug=.007, **k_)


@nah
def zahnleiste(g, w, s, y, br, d, alt, h=.10, step=.17, aus=.07):
    """Zahnschnitt, Unterkante y"""
    n = max(1, int(br / step))
    for i in range(n):
        x = s - br / 2 + br * (i + .5) / n
        block(g, w, x - step * .32, x + step * .32, y, y + h, d - .01, d + aus, alt, faces='flrb')


# ---------------------------------------------------------------- Obergeschosse
FASF = [(.30, 0), (.30, .06), (.27, .09), (.22, .09), (.20, .06), (.08, .05), (.06, .08), (0, .07)]
FASI = [(.02, .0), (.0, .0)]


def sturzfaecher(g, w, s, b, y0, y1, d=0.0, n=6, alt=HELL):
    """Reihe heller, fast quadratischer Werkstücke über den Zwillingsfenstern, unter dem Architrav"""
    if lmlib.GROB:
        return
    x = np.linspace(s - b, s + b, n + 1)
    rnd = np.random.default_rng(int(abs(s) * 31) % 997)
    for a, c in zip(x[:-1], x[1:]):
        stein(g, w, [(a, y0), (c, y0), (c, y1), (a, y1)], d - .02, d + .04, fase=.014, fug=.012, age=float(alt + rnd.uniform(-.06, .08)))


def gruppe(g, w, s, br=.92, pf=.40, n=2, y=F2, rand=.25, d=.0, alt=HELL, raum=AMT, bank=.10, aus=.07, sturz=0.0, kp=.70):
    """gekuppelte Fenster in einem gemeinsamen Rahmen aus hellem Stein: n Öffnungen der Breite br, dazwischen Pfosten"""
    h = (n * br + (n - 1) * pf) / 2
    ops = [Op(s - h + br / 2 + i * (br + pf), br, y[0], y[1]) for i in range(n)]
    a, b, u, o = s - h - rand, s + h + rand, y[0] - .02, y[1] + rand
    for q in ops:
        scheibe_(g, w, q, d=d + aus, dep=.34, frame=None, alt=alt, raum=raum, kp=kp, oben=False)
    if lmlib.FLACH:
        g.rect(w, a, b, u, o, d + .05, age=alt, ash=0)
        return ops
    g.panel(w, a, b, u, o, ops, d=d + aus, age=alt, ash=0)
    if not lmlib.GROB:
        g.sweep('Stone', [(a, u), (a, o), (b, o), (b, u)], [(.05, d), (.05, d + aus + .03), (.0, d + aus + .04), (-.05, d + aus)], w=w, plane='v', age=alt + .04, ash=0)
        for q in ops[:-1]:                                   # Pfosten mit schmalem Vorsprung
            x = q.b + pf / 2
            block(g, w, x - pf * .30, x + pf * .30, y[0], y[1], d + aus, d + aus + .05, alt, faces='flrt')
    if bank:
        block(g, w, a - .08, b + .08, u - .14, u + .02, d - .02, d + aus + bank, alt + .22, faces='flrtb', c=.02)
    elif not lmlib.GROB:                                     # Unterkante des Rahmens
        block(g, w, a - .05, b + .05, u - .06, u + .01, d - .01, d + aus + .03, alt + .1, faces='flrb')
    if sturz:
        sturzfaecher(g, w, s, h + rand, o + .04, AR - .04, d)
    return ops


def sohlbank(g, w, s, b, y, d=0.0, alt=HELL):
    block(g, w, s - b, s + b, y - .20, y, d - .02, d + .20, alt + .25, faces='flrtb', c=.02)
    if not lmlib.GROB:
        for q in (-1, 1):
            block(g, w, s + q * (b - .28) - .13, s + q * (b - .28) + .13, y - .46, y - .20, d - .02, d + .13, alt + .1, faces='flrb')


def og1_gerade(g, w, s, br=1.53, y=F1, d=0.0, alt=HELL, raum=AMT):
    """Einzelfenster mit breiter Fasche, Fries und gerader Verdachung"""
    o = Op(s, br, *y)
    scheibe_(g, w, o, d=d, dep=.36, frame=FASF, alt=alt, raum=raum, un=(.28,))
    b = br / 2 + .30
    sohlbank(g, w, s, b + .14, y[0], d, alt)
    block(g, w, s - b, s + b, y[1] + .29, y[1] + .62, d - .01, d + .05, alt + .02, faces='flr')
    haube(g, w, s, y[1] + .60, 2 * b + .52, 'gerade', dick=.30, aus=.44, base=d, age=alt + .22)
    if not lmlib.FLACH:                                      # gekehlte Blechabdeckung
        g.sweep(BLECH, [(s - b - .24, 0), (s + b + .24, 0)], [(d + .44, y[1] + .90), (d + .26, y[1] + .97), (d + .14, y[1] + 1.10), (d - .01, y[1] + 1.14)], w=w, caps=True, age=.4, ash=0)
    return [o]


def aedikula(g, w, s, br, art, y=F1, ab=1.20, d=0.0, alt=HELL, n=1, pf=.36, saeule=True, raum=AMT, hb=None):
    """Fenster im ersten Obergeschoss mit Dreiviertelsäulen auf Postamenten, Gebälk mit Zahnschnitt und Giebel (drei oder seg)"""
    if n == 1:
        o = Op(s, br, *y)
        scheibe_(g, w, o, d=d, dep=.36, frame=[(.20, 0), (.20, .05), (.15, .07), (.06, .04), (0, .06)], alt=alt, raum=raum, un=(.28,))
        ops = [o]
    else:
        ops = gruppe(g, w, s, br, pf, n, y, .16, d, alt, raum, bank=0, kp=.66)
    hb = hb or ab + .44
    ya, yb = y[1] + .27, y[1] + .88                         # Gebälk
    if saeule:
        for q in (-1, 1):
            x = s + q * ab
            zug(g, [w.xz(x - .29, 0), w.xz(x - .29, d + .46), w.xz(x + .29, d + .46), w.xz(x + .29, 0)],
                [(-.28, OG0 - .02), (.03, OG0 - .02), (.03, OG0 + .14), (0, OG0 + .18), (0, y[0] - .16), (.04, y[0] - .12), (.04, y[0] - .02), (-.2, y[0])], alt=alt + .14)
            dorisch(g, w, x, d + .24, .205, y[0], ya, alt=alt, segs=14, teller=.27)
        block(g, w, s - ab + .29, s + ab - .29, OG0, y[0] - .14, d - .01, d + .06, alt + .1, faces='f')
        block(g, w, s - ab + .27, s + ab - .27, y[0] - .14, y[0], d - .01, d + .16, alt + .2, faces='ftb')
    t = .42 if saeule else .20
    P = [w.xz(s - hb + .22, 0), w.xz(s - hb + .22, d + t), w.xz(s + hb - .22, d + t), w.xz(s + hb - .22, 0)]
    zug(g, P, [(-.2, ya), (.0, ya), (.0, ya + .16), (.03, ya + .20), (.01, ya + .22), (.01, yb - .19), (.05, yb - .16), (.05, yb - .06), (.08, yb - .04), (.08, yb), (-.3, yb + .01)], alt=alt + .02)
    zahnleiste(g, w, s, yb - .16, 2 * hb - .5, d + t + .04, alt)
    r = .74 if art == 'drei' else .52
    haube(g, w, s, yb - .01, 2 * hb, art, rise=r, dick=.26, aus=t + .28, base=d, age=alt + .30)
    if art == 'drei':
        giebelfeld(g, w, s, yb, 2 * hb - .3, r - .05, d + t - .10, alt=alt)
    else:
        x = np.linspace(-hb + .05, hb - .05, 9)
        R = (hb * hb + r * r) / (2 * r)
        g.between(w, s + x, np.full(9, yb - .02), yb + r - R + np.sqrt(np.maximum(0, R * R - x * x)) + .05, d + t - .10, age=alt, ash=0)
    if not lmlib.GROB:
        haube(g, w, s, yb - .02, 2 * hb, 'gerade', dick=.09, aus=t + .20, base=d, age=alt + .22)
    return ops


def og_wand(g, F, i, ops, y0=OG0 - .02, y1=AR + .02, alt=WAND, a=None, b=None, d=0.0):
    w = F.wand(i)
    s = sorted((0 if a is None else sn(w, a), w.L if b is None else sn(w, b)))
    feld(g, w, s[0], s[1], y0, y1, [o for o in ops if s[0] < o.c < s[1]], alt=alt, d=d, mat=QU)


def quaderpfeiler(g, F, i, a, b, d=.16, y0=13.14, y1=21.20, alt=DUNKEL, seed=0, kap=True, ecke=(False, False)):
    """Eckpfeiler aus glatten Quadern mit Sockel und verziertem Halsband; ecke = freie Hausecke links und rechts"""
    w = F.wand(i, d)
    s0, s1 = sorted((sn(w, a), sn(w, b)))
    s0, s1 = 0 if ecke[0] else s0, w.L if ecke[1] else s1    # an der freien Ecke bis zur vorgezogenen Nachbarwand
    n = int(round((y1 - y0) / .44))
    quaderwand(g, w, s0, s1, [], alt=alt, seed=seed, rand=[s for s, e in zip((s0, s1), ecke) if e], tief=.02, zone=(y0, y1, n), laenge=.92, zier=False, streu=.14, hell=.09, fase=.010, fug=.004)
    for s, e, fa in ((s0, ecke[0], 'l'), (s1, ecke[1], 'r')):
        if not e:
            wange(g, w, s0, s1, OG0, AR, -d, 0, alt, fa, mat=QU, ash=1)
    w0 = F.wand(i)
    k = d if ecke[0] else 0, d if ecke[1] else 0             # Lage auf der Wand ohne Vorsprung
    x0, x1 = sorted((sn(w0, a), sn(w0, b)))
    P = ([] if ecke[0] else [w0.xz(x0, 0)]) + [w0.xz(x0 - k[0], d), w0.xz(x1 + k[1], d)] + ([] if ecke[1] else [w0.xz(x1, 0)])
    zug(g, P, [(.09, OG0 - .03), (.09, OG0 + .34), (.05, OG0 + .40), (.05, 12.98), (.02, 13.05), (.0, 13.16)], alt=alt + .12)
    if kap:
        zug(g, P, [(-.02, y1 - .01), (.03, y1 + .02), (.03, y1 + .07), (.0, y1 + .10), (.0, y1 + .26), (.06, y1 + .34), (.07, y1 + .40), (.10, y1 + .43), (.10, y1 + .53), (-.1, AR + .02)], alt=HELL + .1)
        blattfries(g, w, s0, s1, y1 + .11, .16, .0, HELL + .1)


@nah
def blattfries(g, w, s0, s1, y, h, d, alt=.3, step=.15):
    """Reihe aufrechter Blätter an Halsbändern und Kapitellen"""
    n = max(1, int((s1 - s0) / step))
    p = (s1 - s0) / n
    for i in range(n):
        c = s0 + p * (i + .5)
        S = np.array([c - p * .42, c, c + p * .42, c + p * .30, c, c - p * .30])
        Y = np.array([y, y, y, y + h * .8, y + h, y + h * .8])
        D = d + np.array([.004, .02, .004, .012, .035, .012])
        N = np.array([[-.5, 0, 1], [0, 0, 1], [.5, 0, 1], [.5, .3, 1], [0, .3, 1], [-.5, .3, 1]], float)
        V, N = w.map(S, Y, D, N / np.linalg.norm(N, axis=1)[:, None])
        g.add('Stone', V, N, np.stack([S, Y], 1), [(0, 1, 4), (0, 4, 5), (1, 2, 3), (1, 3, 4)], age=alt, ash=0)


def ion_kapitell(g, w, s, y, br, d, alt=HELL, h=.66):
    """ionisches Pilasterkapitell: Halsring, Eierstab, Volutenpaar, Deckplatte"""
    k = dict(age=alt, ash=0)
    b = br / 2
    P = [w.xz(s - b, 0), w.xz(s - b, d), w.xz(s + b, d), w.xz(s + b, 0)]
    zug(g, P, [(0, y), (.035, y + .02), (.035, y + .07), (.0, y + .10), (.02, y + .22), (.09, y + .34), (.09, y + .46), (.02, y + .47)], alt=alt)
    zug(g, P, [(.02, y + h - .15), (.13, y + h - .13), (.15, y + h - .04), (.15, y + h), (-.1, y + h)], alt=alt + .06)
    if lmlib.FLACH:
        return
    block(g, w, s - b - .10, s + b + .10, y + .40, y + h - .13, 0, d + .11, alt)
    for q in (-1, 1):
        g.scheibe(w, s + q * (b + .02), y + .30, [(.215, d - .02), (.215, d + .12), (.17, d + .145), (.15, d + .10), (.10, d + .11), (.075, d + .15), (0, d + .17)], 14, **k)
    blattfries(g, w, s - b + .18, s + b - .18, y + .20, .18, d + .06, alt)


def ion_pilaster(g, w, s, br=.97, d=.17, alt=HELL + .06, y1=21.72, schmuck=True, y0=OG0):
    """ionischer Pilaster der Kopfbauten: Postament, attische Basis, Schmuckfeld im unteren Schaftteil, glatter Schaft"""
    b = br / 2
    P = [w.xz(s - b, 0), w.xz(s - b, d), w.xz(s + b, d), w.xz(s + b, 0)]
    hk = .66
    zug(g, P, [(.17, y0 - .02), (.17, y0 + .12), (.13, y0 + .16), (.13, y0 + .58), (.18, y0 + .64), (.18, y0 + .74), (.12, y0 + .76),
               (.12, y0 + .86), (.13, y0 + .90), (.13, y0 + .95), (.07, y0 + .99), (.05, y0 + 1.03), (.08, y0 + 1.09), (.03, y0 + 1.14), (.0, y0 + 1.18)], alt=alt + .16)
    if schmuck:
        zug(g, P, [(.0, y0 + 1.16), (.03, y0 + 1.18), (.03, y0 + 2.68), (.07, y0 + 2.72), (.07, y0 + 2.80), (.01, y0 + 2.90)], alt=alt)
        if not lmlib.GROB:
            a, c, u, o = s - b + .16, s + b - .16, y0 + 1.36, y0 + 2.52
            g.sweep('Stone', [(a, u), (a, o), (c, o), (c, u)], [(.05, d + .03), (.045, d + .055), (.0, d + .055), (-.02, d + .035)], w=w, plane='v', closed=True, age=alt, ash=0)
    g.box(w, s - b, s + b, y0 + 1.16, y1 - hk + .02, 0, d, faces='flr', age=alt, ash=1)
    ion_kapitell(g, w, s, y1 - hk, br, d, HELL + .02, hk)


def pilaster_(g, w, s, br=1.2, d=.14, alt=DUNKEL, y0=OG0, y1=AR):
    """glatter Wandpfeiler mit Fußplatte und Halsglied"""
    b = br / 2
    P = [w.xz(s - b, 0), w.xz(s - b, d), w.xz(s + b, d), w.xz(s + b, 0)]
    zug(g, P, [(.09, y0 - .02), (.09, y0 + .60), (.05, y0 + .66), (.05, y0 + .78), (.0, y0 + .84)], alt=alt + .12)
    g.box(w, s - b, s + b, y0 + .8, y1 - .45, 0, d, faces='flr', age=alt, ash=1)
    zug(g, P, [(0, y1 - .47), (.03, y1 - .45), (.03, y1 - .40), (.0, y1 - .37), (.0, y1 - .24), (.06, y1 - .16), (.08, y1 - .10), (.08, y1 - .01), (-.1, y1)], alt=HELL + .08)


# ---------------------------------------------------------------- Hauptgesims
@nah
def eier(g, P, y, d, h=.27, step=.40, alt=.35, br=.28, aus=.17):
    """Eierstab: halbe Ellipsoide unter dem Hauptgesims"""
    k = np.array([[0, 0, 1.0], [-1, 0, .12], [0, 1, .12], [1, 0, .12], [0, -1, .02], [-.7, .75, .1], [.7, .75, .1]])
    F = [(0, 2, 5), (0, 5, 1), (0, 6, 2), (0, 3, 6), (0, 1, 4), (0, 4, 3)]
    for p, q in zip(P, P[1:]):
        w = Wand([p, q])
        n = int((w.L - .1) / step)
        for i in range(n):
            s = w.L * (i + .5) / n
            x = s + w.L / n / 2                              # Pfeilspitze zwischen den Eiern
            if i < n - 1:
                V, N = w.map(np.array([x - .045, x, x + .045, x]), np.array([y + h / 2, y - h * .55, y + h / 2, y + h / 2]), d + np.array([.0, .05, .0, .09]), np.array([[-.7, 0, .7], [0, 0, 1.], [.7, 0, .7], [0, 0, 1.]]))
                g.add('Stone', V, N, np.array([[0, 0], [.1, 0], [.2, 0], [.1, .1]]), [(0, 1, 3), (3, 1, 2)], age=alt + .1, ash=0)
            S, Y, D = s + k[:, 0] * br / 2, y + k[:, 1] * h / 2, d + k[:, 2] * aus
            N = k * [1, 1, 1.2]
            V, N = w.map(S, Y, D, N / np.linalg.norm(N, axis=1)[:, None])
            g.add('Stone', V, N, np.stack([S, Y], 1), F, age=alt, ash=0)


def haubendach(g, r0, r1, prof, mat='KupferBraun', alt=.4, falz=.62):
    """geschweiftes Walmdach zwischen zwei Rechtecken (x0, z0, x1, z1): prof = [(Anteil des Einzugs, Höhe)]; stehende Falze als Rippen"""
    pr = np.array(prof, float)
    if lmlib.FLACH and len(pr) > 4:
        pr = pr[::2] if len(pr) % 2 else np.vstack([pr[::2], pr[-1:]])
    e = lambda t, i: [(r0[k] + (r1[k] - r0[k]) * t) for k in i]
    m = 1 if lmlib.GROB else 6
    f = np.linspace(0, 1, m + 1)
    dt = np.gradient(pr, axis=0)
    for q, (a, b, fest) in enumerate(((0, 2, 3), (3, 1, 2), (2, 0, 1), (1, 3, 0))):          # Süd, Ost, Nord, West
        A, B, C = (r0[i] + (r1[i] - r0[i]) * pr[:, 0] for i in (a, b, fest))
        X = A[None] + (B - A)[None] * f[:, None]
        Z = np.repeat(C[None], m + 1, 0)
        Y = np.repeat(pr[:, 1][None], m + 1, 0)
        ein = abs(r1[fest] - r0[fest])
        no = np.stack([dt[:, 1], dt[:, 0] * ein], 1)
        no /= np.linalg.norm(no, axis=1)[:, None]
        v = (1 if q in (0, 1) else -1)
        L = np.concatenate([[0], np.cumsum(np.hypot(np.diff(pr[:, 0]) * ein, np.diff(pr[:, 1])))])
        if q in (0, 2):
            V, N = np.stack([X, Y, Z], -1), np.stack([X * 0, Y * 0 + no[:, 1], Y * 0 + no[:, 0] * v], -1)
        else:
            V, N = np.stack([Z, Y, X], -1), np.stack([Y * 0 + no[:, 0] * v, Y * 0 + no[:, 1], X * 0], -1)
        g.grid(mat, V, N, np.stack([X, np.repeat(L[None], m + 1, 0)], -1), age=alt, ash=0)
        if falz and not lmlib.GROB:
            vor, g.grp = g.grp, 'nah'
            n = int(abs(B[0] - A[0]) / falz)
            for i in range(1, n):
                x = A[0] + (B[0] - A[0]) * i / n
                ok = np.minimum(A, B) - 1e-6 <= x
                ok &= x <= np.maximum(A, B) + 1e-6
                if ok.sum() < 2:
                    continue
                y, z = pr[ok, 1], C[ok]
                xs = np.full(ok.sum(), x)
                nn = no[ok]
                p = lambda h, s: np.stack([xs + s, y + nn[:, 1] * h, z + nn[:, 0] * h * v], -1) if q in (0, 2) else np.stack([z + nn[:, 0] * h * v, y + nn[:, 1] * h, xs + s], -1)
                for s, sg in ((-.015, -1), (.015, 1)):
                    n_ = np.zeros((2, ok.sum(), 3))
                    n_[..., 0 if q in (0, 2) else 2] = sg
                    g.grid(mat, np.stack([p(-.01, s), p(.045, 0)]), n_, np.stack([np.stack([y * 0, y], -1), np.stack([y * 0 + .05, y], -1)]), age=alt + .15, ash=0)
            g.grp = vor


def hauptgesims(g, L, alt=.46, dy=0.0, fries=True, konsolen=True, zahn=True, luft=.29):
    """Architrav, glatter Fries, Eierstab, Kragsteine, Hängeplatte; dy verschiebt die ganze Ordnung (Portikus)"""
    h = lambda pr: [(a, b + dy) for a, b in pr]
    for P in L:
        if fries:
            g.sweep('Stone', P, h(ARCHI), age=HELL + .04, ash=0, caps=True)
        g.sweep('Stone', P, h(KRANZ), age=alt, ash=0, caps=True)
        if konsolen:
            Q = versetzt(P, luft)
            modillons(g, Q, 23.52 + dy, 23.81 + dy, 0, .58, .79, .30, alt + .05, rand=.16)
            eier(g, versetzt(P, .07), 23.33 + dy, 0, alt=alt - .1)


def attika(g, L, posten=(), alt=SCHWARZ - .1):
    """niedrige Attika mit Postamenten [(Wand, s)]"""
    for P in L:
        g.sweep('Stone', P, ATTIKA, age=alt, ash=0, caps=True)
    for w, s in posten:
        block(g, w, s - .62, s + .62, 24.32, 25.12, -.6, -.08, alt - .1, faces='flrt', c=.0)
        block(g, w, s - .68, s + .68, 25.10, 25.22, -.66, -.02, alt, faces='flrtb', c=.02)


def palmetten(g, P, y, step=.36, h=.40, mat='Eisen'):
    """gusseisernes Ornamentband am Dachfuß: Leiste, darauf eine Reihe Palmetten"""
    for p, q in zip(P, P[1:]):
        w = Wand([p, q])
        g.box(w, 0, w.L, y, y + h * .30, -.02, .02, mat, faces='ft', **N0)
        if lmlib.GROB:
            g.rect(w, 0, w.L, y + h * .30, y + h * .72, 0, mat, **N0)
            continue
        vor, g.grp = g.grp, 'nah'
        n = max(1, int(w.L / step))
        e = w.L / n
        t = np.linspace(0, math.pi, 8)
        r = np.array([1, .80, 1, .84, .84, 1, .80, 1])
        for i in range(n):
            s = e * (i + .5)
            S = np.concatenate([[s], s + np.cos(t) * r * e * .47])
            Y = np.concatenate([[y + h * .26], y + h * .30 + np.sin(t) * r * h * .70])
            V, N = w.map(S, Y, np.full(9, .0), np.repeat([[0, 0, 1.0]], 9, 0))
            g.add(mat, V, N, np.stack([S, Y], 1), [(0, j, j + 1) for j in range(1, 8)], **N0)
        g.grp = vor


@nah
def firstgitter(g, P, y, h=.62, step=.42):
    """Ziergitter auf dem First: zwei Stäbe, abwechselnd hohe und niedrige Spitzen mit Querblatt, dazwischen Ringe"""
    for p, q in zip(P, P[1:]):
        w = Wand([p, q])
        for f in (.10, .62):
            a, b = w.xz(0, 0), w.xz(w.L, 0)
            g.tube('Eisen', [(a[0], y + h * f, a[1]), (b[0], y + h * f, b[1])], .014, 4, **N0)
        n = max(1, int(round(w.L / step)))
        for i in range(n + 1):
            s = w.L * i / n
            x, z = w.xz(s, 0)
            o = h * (1.25 if i % 3 == 0 else .80)
            g.tube('Eisen', [(x, y, z), (x, y + o, z)], [.013, .007], 4, **N0)
            if lmlib.GROB or i == n:
                continue
            a, b = w.xz(s - .07, 0), w.xz(s + .07, 0)
            if i % 3 == 0:
                g.tube('Eisen', [(a[0], y + o - .13, a[1]), (b[0], y + o - .13, b[1])], .010, 3, **N0)
            r, c = step * .36, s + w.L / n / 2
            g.tube('Eisen', [(w.xz(c + r * math.cos(u), 0)[0], y + h * .36 + r * math.sin(u), w.xz(c + r * math.cos(u), 0)[1]) for u in np.linspace(0, 2 * math.pi, 7)], .009, 3, **N0)


def gitterpfosten(g, x, z, y, gross=False):
    """konischer Pfosten des Firstgitters, in der Mitte jeder Seite eine große Urne"""
    k = 1.55 if gross else 1.0
    P = [(.10, 0), (.10, .10), (.055, .16), (.075, .30), (.13, .86), (.17, .92), (.17, .98), (.09, 1.02), (0, 1.03)]
    if gross:
        P = P[:-2] + [(.07, 1.02), (.13, 1.12), (.10, 1.24), (.04, 1.30), (.05, 1.38), (0, 1.48)]
    g.lathe('Eisen', (x, z), [(r * k, y + h * (1.25 if gross else 1.0)) for r, h in P], 8, **N0)


def dachfenster(g, w, s, y, nei, br=.78, h=1.18, mat=BLECH):
    """Dachflächenfenster auf einer geneigten Fläche; w = Wand auf der Traufe, nei(y) = Rücksprung der Dachfläche in Höhe y"""
    a = nei(y), nei(y + h)
    P = [(s - br / 2, y, -a[0]), (s + br / 2, y, -a[0]), (s + br / 2, y + h, -a[1]), (s - br / 2, y + h, -a[1])]
    n = np.array([0, a[1] - a[0], h])
    n /= np.linalg.norm(n)
    v = lambda p, e: np.array(w.map(np.array([p[0]]), np.array([p[1] + n[1] * e]), np.array([p[2] + n[2] * e]))).reshape(-1, 3)[0]
    q = lambda r, e: [v((s + (p[0] - s) * r, y + h / 2 + (p[1] - y - h / 2) * r, (-a[0] - a[1]) / 2 + (p[2] + (a[0] + a[1]) / 2) * r), e) for p in P]
    A, B, C = q(1.0, .0), q(1.0, .09), q(.84, .10)
    if lmlib.GROB:
        flaeche(g, 'GlasHaus', B, age=0, ash=0)
        return
    for i in range(4):
        j = (i + 1) % 4
        g.poly(mat, [A[i], A[j], B[j], B[i]], age=.4, ash=0)
        g.poly(mat, [B[i], B[j], C[j], C[i]], age=.4, ash=0)
    flaeche(g, 'GlasHaus', C, age=0, ash=0)


def walm(g, r0, y0, r1, y1, mat=SCHIEFER, alt=.35, offen=(), grat=True):
    """vier Dachflächen zwischen zwei Rechtecken (x0, z0, x1, z1); offen = Seiten ohne Fläche (S, O, N, W)"""
    e = lambda r, y: [(r[0], y, r[3]), (r[2], y, r[3]), (r[2], y, r[1]), (r[0], y, r[1])]
    P, Q = e(r0, y0), e(r1, y1)
    for i, n in enumerate('SONW'):
        if n in offen:
            continue
        j = (i + 1) % 4
        flaeche(g, mat, [P[i], P[j], Q[j], Q[i]], age=alt, ash=1)
    if grat:
        for i in range(4):
            if 'SONW'[i] in offen or 'SONW'[i - 1] in offen:
                continue
            first(g, P[i], Q[i], .07, BLECH, .02, age=.5)


def flachdach(g, r, y, mat=SCHIEFER, alt=.5):
    flaeche(g, mat, [(r[0], y, r[3]), (r[2], y, r[3]), (r[2], y, r[1]), (r[0], y, r[1])], age=alt, ash=0)


def dachkante(g, P, y, zu=False, k=1.0):
    """Blechgesims am Dachknick"""
    g.sweep(BLECH, P, [(-.02, y - .30 * k), (.10 * k, y - .20 * k), (.14 * k, y - .06 * k), (.24 * k, y), (.26 * k, y + .12 * k), (.0, y + .18 * k), (-.40, y + .20 * k)], closed=zu, caps=not zu, age=.5, ash=0)


def lichtkuppel(g, x, z, y, a=.9, b=.9, h=.45):
    w = Wand([(x - 1, z), (x + 1, z)])
    pfahl(g, w, 1, 0, a, b, y - .1, y + .22, .3, 'Zink', deckel=False)
    n = 1 if lmlib.GROB else 4
    g.sweep('Milchglas', [w.xz(1 - a, -b), w.xz(1 - a, b), w.xz(1 + a, b), w.xz(1 + a, -b)], [(-min(a, b) * (1 - math.cos(t)) , y + .22 + h * math.sin(t)) for t in np.linspace(0, math.pi / 2, n + 2)], closed=True, age=0, ash=0)


# ---------------------------------------------------------------- Dreiecksgiebel
def quaderfeld(g, w, a, b, y0, y1, d=.03, alt=WAND, seed=0, hell=.18, streu=.13):
    """Wandstück mit sichtbaren Quaderfugen, liegt knapp vor der glatten Wand"""
    v = Wand([w.xz(a, d), w.xz(b, d)])
    quaderwand(g, v, 0, b - a, [], alt=alt, seed=seed, rand=(0, b - a), tief=.02, zone=(y0, y1, max(1, int(round((y1 - y0) / .44)))), laenge=.84, zier=False, streu=streu, hell=hell, fase=.012, fug=.005)
    if not lmlib.GROB:
        wange(g, w, a, b, y0, y1, -.01, d - .012, alt, mat=QU)
        g.box(w, a, b, y1 - .002, y1, -.01, d - .013, QU, faces='t', age=alt, ash=0)
        g.box(w, a, b, y0, y0 + .002, -.01, d - .013, QU, faces='b', age=alt, ash=0)


def wange(g, w, a, b, y0, y1, d0, d1, alt, faces='lr', mat='Stone', ash=0):
    """nur die Seitenflächen eines Vorsprungs; box zeichnet die Vorderseite immer mit"""
    for f, P in (('l', [w.xz(a, d0), w.xz(a, d1)]), ('r', [w.xz(b, d1), w.xz(b, d0)])):
        if f in faces:
            v = Wand(P)
            g.rect(v, 0, v.L, y0, y1, 0, mat, age=alt, ash=ash)


def schraeggiebel(g, w, m, b, ge, sp, aus=1.12, ti=-.28, k=.82, hinten=(6.0, 6.0), konsolen=True, alt=.60, dach='KupferGrau', feld_=.28):
    """Dreiecksgiebel über dem Hauptgesims: b = halbe Breite in der Flucht, ge = Fußhöhe, sp = Spitze, ti = Tiefe des Giebelfelds;
    hinten = Rücklauf des Dachs an First und Traufe"""
    e_ = b + aus
    nei = (sp - ge) / e_
    wi = math.atan(nei)
    co, si = math.cos(wi), math.sin(wi)
    top = lambda x: sp - abs(x) * nei
    ub = ge - .10
    b0 = (sp - .70 * k - ub) / nei
    giebelfeld(g, w, m, ub, 2 * b0, sp - .70 * k - ub, ti, alt=feld_)
    B = [(m - e_, ge), (m, sp), (m + e_, ge)]
    pr = [(0, -.6), (0, aus), (-.06, aus), (-.13, aus - .07), (-.17, aus - .10), (-.40, aus - .10), (-.42, .27), (-.74, .25), (-.76, .20), (-.82, .19), (-.98, .05), (-1.03, .03), (-1.05, ti + .02), (-1.30, ti + .02), (-1.32, ti)]
    g.sweep('Stone', B, [(u * k, v) for u, v in pr], w=w, plane='v', caps=True, age=alt, ash=0)
    if not lmlib.GROB:
        vor, g.grp = g.grp, 'nah'
        K = np.array([[0, 0, 1.0], [-1, 0, .12], [0, 1, .12], [1, 0, .12], [0, -1, .02], [-.7, .75, .1], [.7, .75, .1]])
        r = .115
        for q in (-1, 1):
            i = 0
            while konsolen:                                  # Kragsteine senkrecht unter der schrägen Hängeplatte
                x = .40 + i * .79
                i += 1
                yo = lambda s: top(s) - .42 * k / co
                if yo(x + .15) - .34 < ge + .16:
                    break
                a, c = (x - .15, x + .15)
                P = [(m + q * a, yo(a)), (m + q * c, yo(c))]
                (a, ya), (c, yc) = P if q > 0 else P[::-1]
                h, d0, d1 = .27, .20, aus - .22
                f = lambda *R: g.poly('Stone', [(w.xz(s, d)[0], y, w.xz(s, d)[1]) for s, y, d in R], age=alt, ash=0)
                f((a, ya - h, d1 - .08), (c, yc - h, d1 - .08), (c, yc, d1), (a, ya, d1))
                f((a, ya - h, d0), (c, yc - h, d0), (c, yc - h, d1 - .08), (a, ya - h, d1 - .08))
                f((a, ya - h, d0), (a, ya - h, d1 - .08), (a, ya, d1), (a, ya, d0))
                f((c, yc - h, d1 - .08), (c, yc - h, d0), (c, yc, d0), (c, yc, d1))
            for i in range(200):
                l = .28 + i * .36
                y = sp - l * si - .90 * k / co
                if y < ge + .14:
                    break
                A, H = K[:, 0] * r, K[:, 1] * r
                s = m + q * (l * co + A * co)
                yy = y - A * si + H
                V, N = w.map(s, yy, .05 + K[:, 2] * .13, K / np.linalg.norm(K, axis=1)[:, None])
                g.add('Stone', V, N, np.stack([s, yy], 1), [(0, 2, 5), (0, 5, 1), (0, 6, 2), (0, 3, 6), (0, 1, 4), (0, 4, 3)], age=alt - .15, ash=0)
        g.grp = vor
    v = aus + .03
    p = lambda s, d, y: (w.xz(s, d)[0], y, w.xz(s, d)[1])
    hf, ht = hinten
    y = .03
    flaeche(g, dach, [p(m - e_ - .02, v, ge + y), p(m, v, sp + y), p(m, -hf, sp + y), p(m - e_ - .02, -ht, ge + y)], age=.45, ash=0)
    flaeche(g, dach, [p(m, v, sp + y), p(m + e_ + .02, v, ge + y), p(m + e_ + .02, -ht, ge + y), p(m, -hf, sp + y)], age=.45, ash=0)
    g.tube(BLECH, [p(m, v, sp + .06), p(m, -hf, sp + .06)], .06, 6, age=.5, ash=0)


def ion_saeule(g, w, s, d, r=.45, alt=HELL + .06, y0=OG0, y1=AR):
    """freie ionische Säule der Giebelrisalite: Postament, attische Basis, reliefierte Trommel, glatter Schaft, Volutenkapitell"""
    k = dict(ash=0)
    b = r * 1.42
    Q = [w.xz(s - b, d + b), w.xz(s + b, d + b), w.xz(s + b, d - b), w.xz(s - b, d - b)]
    ys, yt = y0 + .80, y0 + 1.16                             # Oberkante Postament, Oberkante Basis
    g.sweep('Stone', Q, [(.08, y0 - .02), (.08, y0 + .12), (.03, y0 + .18), (.0, y0 + .22), (.0, ys - .14), (.05, ys - .10), (.05, ys), (-b, ys + .005)], closed=True, age=alt + .16, **k)
    g.lathe('Stone', (s, d), [(r * 1.36, ys), (r * 1.40, ys + .06), (r * 1.36, ys + .13), (r * 1.18, ys + .16), (r * 1.14, ys + .21), (r * 1.24, ys + .27), (r * 1.18, yt - .02), (r * 1.06, yt)], 28, w=w, age=alt + .08, **k)
    x, z = w.xz(s, d)
    g.fig('fm_trommel', x, yt, z, w.yaw(s), 1.0)
    a, e, hk = yt + 1.40, y1 - .74, .74
    if lmlib.GROB:
        g.lathe('Stone', (s, d), [(r * 1.04, yt), (r, a), (r * .86, e)], 12, w=w, age=alt, **k)
    else:
        n = 5
        R = lambda y: r * (1 - .14 * ((y - a) / (e - a)) ** 1.7)
        Y = np.linspace(a, e, n + 1)
        for i in range(n):                                   # Trommeln mit feiner Lagerfuge
            u, o = Y[i], Y[i + 1]
            g.lathe('Stone', (s, d), [(R(u) - .006, u), (R(u), u + .008), (R((u + o) / 2), (u + o) / 2), (R(o), o - .008), (R(o) - .006, o)], 28, w=w, age=alt + .05 * ((i * 7) % 3 - 1), **k)
    q = r * .86
    g.lathe('Stone', (s, d), [(q, e), (q + .045, e + .02), (q + .045, e + .07), (q, e + .09), (q, e + .24), (q + .05, e + .28), (q + .16, e + .40), (q + .17, e + .46), (q, e + .47)], 24, w=w, age=alt, **k)
    block(g, w, s - r * 1.05, s + r * 1.05, e + .40, e + .60, d - r * .98, d + r * .98, alt)
    P = [w.xz(s - r * 1.16, d + r * 1.12), w.xz(s + r * 1.16, d + r * 1.12), w.xz(s + r * 1.16, d - r * 1.12), w.xz(s - r * 1.16, d - r * 1.12)]
    g.sweep('Stone', P, [(-.10, e + .59), (.02, e + .60), (.06, e + .66), (.06, e + hk), (-.5, e + hk + .005)], closed=True, age=alt + .06, **k)
    if lmlib.GROB:
        return
    vor, g.grp = g.grp, 'nah'
    for v in (-1, 1):
        c = s + v * r * 1.08
        g.scheibe(w, c, e + .33, [(.235, d + r * .80), (.235, d + r * 1.02), (.19, d + r * 1.10), (.165, d + r * 1.0), (.11, d + r * 1.03), (.08, d + r * 1.13), (0, d + r * 1.17)], 16, age=alt, **k)
        # Polster zwischen vorderer und hinterer Volute
        x0, z0 = w.xz(c, d + r * .85)
        x1, z1 = w.xz(c, d - r * .85)
        t = np.linspace(0, 1, 7)
        g.tube('Stone', [(x0 + (x1 - x0) * u, e + .33, z0 + (z1 - z0) * u) for u in t], [.235 - .085 * math.sin(math.pi * u) for u in t], 12, age=alt, **k)
    g.grp = vor
    blattfries(g, w, s - r * .72, s + r * .72, e + .24, .20, d + r * .88, alt)


def zwilling(g, w, s, br=2.62, alt=.4, y0=7.96, **k):
    """zwei Rundbogenfenster in heller Steinplatte unter einem gemeinsamen Quaderbogen"""
    o = Op(s, br, y0, YK, 'arch', n=20)
    g.sweep('Stone', o.contour(), [(0, 0), (0, -.26)], w=w, plane='v', base=0, age=HELL + .08, ash=0)
    l, a = .90, .67
    ops = [Op(s + q * a, l, y0, YK - .02, 'arch', n=14) for q in (-1, 1)]
    for p in ops:
        scheibe_(g, w, p, d=-.24, dep=.24, frame=[(.07, 0), (.07, .035), (.02, .05), (0, .05)], alt=HELL, kp=(YK - y0) / (p.top - y0), un=(.27,))
    g.panel(w, s - br / 2 - .02, s + br / 2 + .02, y0 - .02, o.top + .02, ops, d=-.24, age=HELL, ash=0)
    if not lmlib.GROB:
        block(g, w, s - .14, s + .14, y0, YK, -.24, -.14, HELL + .04, faces='flr')
        g.scheibe(w, s, YK + .78, [(.20, -.24), (.20, -.20), (.15, -.18), (.12, -.23), (.0, -.21)], 14, age=HELL, ash=0)
    R = br / 2
    block(g, w, s - R - .16, s + R + .16, y0 - .16, y0, -.26, .12, alt * .8 + .1, faces='flrtb', c=.02)
    block(g, w, s - R - .10, s + R + .10, 7.0, y0 - .14, -.06, -.02, alt * .7, faces='f')
    if not lmlib.GROB:
        for q in (-1, 0, 1):
            block(g, w, s + q * (R - .10) - .16, s + q * (R - .10) + .16, 7.02, y0 - .15, -.06, .06, alt * .7, faces='flr')
    schlussstein(g, w, s, o.top - .03, EGZ[1] + .02, .72, .48, d=.12, alt=HELL + .05)
    return Bogenloch(o, n=11, hell=.45, seit=.72)


def entlastung(g, w, s, b, y0=17.02, y1=18.42, d=0.0, n=7, alt=HELL + .10):
    """scheitrechter Entlastungsbogen aus Keilsteinen im Mauerwerk zwischen den Geschossen"""
    if lmlib.GROB:
        return
    x = np.linspace(-1, 1, n + 1)
    rnd = np.random.default_rng(int(abs(s) * 13) % 991)
    for a, c in zip(x[:-1], x[1:]):
        stein(g, w, [(s + a * b * .56, y0), (s + c * b * .56, y0), (s + c * b, y1), (s + a * b, y1)], d - .02, d + .018, fase=.010, fug=.005, age=float(alt + rnd.uniform(-.07, .10)))


def quaderstreifen(g, w, a, b, d=.10, y0=OG0, y1=AR, alt=WAND, seed=0):
    """senkrechter Streifen aus Quadern vor der Wand"""
    v = Wand([w.xz(a, d), w.xz(b, d)])
    quaderwand(g, v, 0, b - a, [], alt=alt, seed=seed, tief=.02, zone=(y0, y1, 21), laenge=.62, zier=False, streu=.12, hell=.18, fase=.012, fug=.005)
    wange(g, w, a, b, y0, y1, -.01, d, alt, mat=QU)
