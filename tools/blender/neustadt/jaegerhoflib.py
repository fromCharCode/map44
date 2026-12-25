"""Jägerhof (Museum für Sächsische Volkskunst): gemeinsame Maße, Wände, Fenster, Eckquader und Treppentürme der drei Teilmodelle.

Rahmen: Ursprung in der Mitte des Südgiebels, x nach Osten (zum Hof), z nach Süden (zur Köpckestraße), y = Höhe im Spiel. Der Bau ist
69 m lang und liegt mit der Schmalseite an der Straße. Auf allen Hauptwänden ist s die Koordinate längs der Wand (Süd: x, Ost: -z, West: z).

Belegt: Grundriss aus LoD2 (DESNATPU1000C5jo) und Orthofoto; Höhen, Fenster der Süd- und Ostseite, Türme, Gaubenbänder und Giebel aus vier
gemeinsam gelösten Fotos (2004, 2007, 2010, 2013), mittlerer Fehler ein bis zwei Bildpunkte, rund ±0,10 m; Rollwerk des Giebels nach dem
Aufriss bei Gurlitt (1903) und Fotos. Angenommen: die gesamte Westseite und die Westgiebel der Querdächer (kein Foto vorhanden, aus der
Ostseite abgeleitet), der Nordgiebel, der flache Anbau im Nordosten, von Büschen verdeckte Erdgeschossfenster, die Räume hinter den
Fenstern. Weggelassen: die Clownfigur auf der Weltkugel, Werbebanner, Lichterketten samt Haken, Fahnenmasten und der Bauzaun.
"""
import blockhauslib
from blockhauslib import *
from blockhauslib import Front

OX, OZ, YAW = 958.88, -768.60, -13.7931
W0, E0, N0Z = -4.10, 4.08, -69.16                           # West- und Ostwand, Nordgiebel
FUSS = -.7                                                  # Unterkante aller Mauern im Boden
TR, RI_ = 7.45, 7.80                                        # Unterkante Traufgesims, Dachkante
FI, FX, FY = 13.42, 3.45, 8.80                              # First, Knick des Dachs (Abstand von der Mitte, Höhe)
RX = 4.45                                                   # Dachkante, Abstand von der Mitte
BX, BY = 3.65, 10.22                                        # Traufe des Gaubenbands
KN = 7.65                                                   # bis hier stehen die Türme mit gerader Wand am Langbau
QUER = (-8.9, -34.3, -62.4)                                 # Firste der drei Querdächer
QB, QY = 2.15, 10.90                                        # halbe Breite und Traufhöhe der Querdächer
MUSEUM = 5
HOLZ, KELLE, OCKER, WEISS, RUSS, ZIEGEL = 'NstTuerBraun', 'PutzKelle', 'PutzOcker', 'SteinWeiss', 'SteinRuss', 'Biber'
TAN = math.tan(math.pi / 8)


def info(datei, notiz, **k):
    return dict({"file": datei, "x": OX, "z": OZ, "y": 0.0, "yaw": YAW, "teilhoehe": 60.0, "zelle": 34.0, "boden": .1, "grobfig": 120, "notes": notiz}, **k)


def ansicht(kam, ziel, fov=60, sonne=(200, 35)):
    a, b = math.cos(math.radians(YAW)), math.sin(math.radians(YAW))
    w = lambda p: (OX + a * p[0] + b * p[2], p[1], OZ - b * p[0] + a * p[2])
    return (w(kam), w(ziel), fov, sonne)


# ---------------------------------------------------------------- Wände
class Flucht(Wand):
    """gerade Wand von a nach b (von außen links nach rechts), deren Laufkoordinate am Anfang s0 beträgt"""

    def __init__(self, a, b, s0=0.0):
        super().__init__([a, b])
        self.s0 = s0

    def at(self, s):
        return super().at(np.asarray(s, float) - self.s0)

    def ort(self, x, z):
        """Laufkoordinate eines Punktes im Grundriss"""
        return self.s0 + float((np.array([x, z]) - self.p[0]) @ self.t[0])

    def p3(self, s, d, y):
        x, z = self.xz(s, d)
        return (x, y, z)


SUED = Flucht((W0, 0), (E0, 0), W0)
OST = Flucht((E0, 0), (E0, N0Z), 0)
WEST = Flucht((W0, N0Z), (W0, 0), N0Z)
NORD = Flucht((E0, N0Z), (W0, N0Z), -E0)


class Loch(Op):
    """Fensteröffnung mit umlaufendem Gewände; Sohlbank und Sturz dürfen schräg liegen (Treppenfenster der Türme).
    u, o = Höhe unten und oben, je eine Zahl oder (links, rechts)"""

    def __init__(self, c, w, u, o):
        u, o = (u, u) if np.isscalar(u) else u, (o, o) if np.isscalar(o) else o
        super().__init__(c, w, min(u), max(o), 'oval')
        self.u, self.o, self.top = u, o, max(o)

    def _z(self, p, s):
        return p[0] + (p[1] - p[0]) * (np.asarray(s, float) - self.a) / self.w

    def lo(self, s):
        return self._z(self.u, s)

    def hi(self, s):
        return self._z(self.o, s)

    def ss(self, ds=1e9):
        return np.array([self.a, self.b])

    def half(self, y):
        return self.w / 2

    def contour(self, ds=1e9):
        return [(self.a, self.u[0]), (self.a, self.o[0]), (self.b, self.o[1]), (self.b, self.u[1])]


def stab(g, w, P, Q, b, t, zz, mat, **k):
    """Leiste auf der Wand von P nach Q (s, y): Breite b, Dicke t vor der Ebene zz"""
    k = k or N0
    g.sweep(mat, [P, Q], [(b / 2, 0), (b / 2, t), (-b / 2, t), (-b / 2, 0)], w=w, plane='v', base=zz, caps=False, smooth=False, **k)


def fluegel(g, w, o, zz, mat=HOLZ, sp=4, ob=2, un=2, kp=.5, pf=.085, st=.028):
    """zweiflügeliges Fenster mit Kämpfer und Sprossen, folgt der Neigung der Öffnung"""
    if lmlib.FLACH:
        return
    y = lambda x, f: float(o.lo(x) + (o.hi(x) - o.lo(x)) * f)
    wa = lambda f, b, t: stab(g, w, (o.a, y(o.a, f)), (o.b, y(o.b, f)), b, t, zz, mat)
    se = lambda x, b, t: stab(g, w, (x, y(x, 0)), (x, y(x, 1)), b, t, zz, mat)
    if sp > 1:
        se(o.c, pf, .075)
    if kp:
        wa(kp, .075, .085)
    vor, g.grp = g.grp, 'nah' if not lmlib.GROB else g.grp
    for i in range(1, sp):
        if 2 * i != sp:
            se(o.a + o.w * i / sp, st, .035)
    for j in range(1, un):
        wa((kp or 1) * j / un, st, .035)
    for j in range(1, ob):
        if kp:
            wa(kp + (1 - kp) * j / ob, st, .035)
    g.grp = vor


def eisen(g, w, o, d, nx=5, ny=7):
    """geschmiedetes Fenstergitter aus Vierkantstäben vor der Laibung"""
    if lmlib.GROB:
        return
    y = lambda x, f: float(o.lo(x) + (o.hi(x) - o.lo(x)) * f)
    vor, g.grp = g.grp, 'nah'
    for i in range(nx):
        x = o.a + o.w * (i + .5) / nx
        stab(g, w, (x, y(x, .01)), (x, y(x, .99)), .022, .022, d, 'Eisen')
    for j in range(ny):
        f = (j + .5) / ny
        stab(g, w, (o.a, y(o.a, f)), (o.b, y(o.b, f)), .024, .024, d + .008, 'Eisen')
    g.grp = vor


def fenster1(g, w, o, d=0.0, dep=.22, r=.15, mat=WEISS, alt=.16, gitter=None, holz=HOLZ, raum=MUSEUM, vor=.028, fl=None, rundum=None):
    """Fenster mit umlaufendem hellem Gewände, das bündig mit dem Kellenputz steht oder knapp vortritt"""
    K = dict(age=alt, ash=0)
    if rundum:                                               # Rundfenster: breiter Ring, Speichenkreuz
        r0, g.raum = g.raum, raum
        g.fenster(w, o, dep, d=d, frame=[(rundum, 0), (rundum, .025), (rundum - .02, .035), (.04, .035), (0, 0)], cols=2, rows=2, bar=.03, rahmen=.03, glas='GlasHaus', holz=holz, mat=mat, **K)
        g.raum = r0
        return
    if lmlib.FLACH and r and isinstance(o, Loch):
        a = Loch(o.c, o.w + 2 * r, tuple(np.array(o.u) - r), tuple(np.array(o.o) + r))
        q = a.ss()
        g.between(w, q, a.lo(q), a.hi(q), d + .04, mat, **K)
    r0, g.raum = g.raum, raum
    fr = [(r, 0), (r, vor - .008), (r - .008, vor), (.03, vor), (0, vor - .03)] if r else [(0, 0)]
    g.fenster(w, o, dep, d=d, frame=None if lmlib.FLACH else fr, cols=1, rows=1, rahmen=.06, glas='GlasHaus', holz=holz, mat=mat, **K)
    g.raum = r0
    fluegel(g, w, o, d - dep + .02, holz, **(fl or {}))
    if gitter:
        eisen(g, w, o, d - .10, *gitter)


def wand1(g, w, s0, s1, y0, y1, fen, mat=KELLE, alt=.3, d=0.0, doppel=(), offen=()):
    """Putzwand mit Fenstern: fen = [(Loch, Einstellungen für fenster1)], doppel = [(s0, s1, y0, y1)] steinerne Pfosten zwischen Zwillingsfenstern"""
    for o, _ in fen:
        o.flach = lmlib.FLACH                                # in der Fernstufe liegt das Fenster als Feld auf der ungeteilten Wand
    lochwand(g, w, s0, s1, y0, y1, [o for o, _ in fen] + list(offen), d=d, mat=mat, age=alt, ash=0)
    for o, k in fen:
        fenster1(g, w, o, d, **k)
    for a, b, u, v in doppel:
        g.box(w, a, b, u, v, d, d + .020, WEISS, faces='f', age=.16, ash=0)


def zwilling(a, b, c, e, u, o, r=.15):
    """zwei gekuppelte Fenster a..b und c..e mit gemeinsamem Gewände: Öffnungen und der steinerne Pfosten dazwischen"""
    return [Loch((a + b) / 2, abs(b - a), u, o), Loch((c + e) / 2, abs(e - c), u, o)], (max(a, b) + r - .02, min(c, e) - r + .02, u - r, o + r)


# ---------------------------------------------------------------- Eckquader
def eckquader(g, wl, sl, wr, sr, y0, y1, seed=1, h=.302, lang=.58, kurz=.38, mat=WEISS, links=True, rechts=True):
    """weiße Quader um eine Hausecke: auf Wand wl endet die Ecke bei sl, auf Wand wr beginnt sie bei sr; abwechselnd lange und kurze Schenkel"""
    r = np.random.default_rng(seed)
    n = max(1, int(round((y1 - y0) / h)))
    h = (y1 - y0) / n
    if lmlib.FLACH:
        m = (lang + kurz) / 2
        g.rect(wl, sl - m, sl, y0, y1, .02, mat, age=.2, ash=0)
        g.rect(wr, sr, sr + m, y0, y1, .02, mat, age=.2, ash=0)
        return
    if not lmlib.GROB:                                       # dunkler Grund hinter den offenen Fugen
        g.rect(wl, sl - kurz + .01, sl, y0, y1, .004, RUSS, age=.75, ash=0)
        g.rect(wr, sr, sr + kurz - .01, y0, y1, .004, RUSS, age=.75, ash=0)
    for k in range(n):
        a, b = y1 - (k + 1) * h, y1 - k * h
        u, v = (lang, kurz) if (k + seed) % 2 else (kurz, lang)
        u, v = u + float(r.uniform(-.05, .05)), v + float(r.uniform(-.05, .05))
        al = float(np.clip(r.normal(.17, .07), .03, .45)) + (.22 if y0 < .5 and k > n - 4 else 0)
        if lmlib.GROB:
            g.rect(wl, sl - u, sl, a, b, .02, mat, age=al, ash=0)
            g.rect(wr, sr, sr + v, a, b, .02, mat, age=al, ash=0)
            continue
        P = [wl.xz(sl - u), wl.xz(sl), wr.xz(sr + v)]
        g.sweep(mat, P, [(0, a + .006), (.016, a + .008), (.024, a + .018), (.024, b - .018), (.016, b - .008), (0, b - .006)], smooth=False, caps=True, age=al, ash=0)


# ---------------------------------------------------------------- Türme
GESIMS = [(-.05, 13.37), (0, 13.38), (.03, 13.40), (.04, 13.46), (.09, 13.50), (.095, 13.53), (.16, 13.60), (.20, 13.66), (.21, 13.70), (.29, 13.705), (.31, 13.77), (.05, 13.80)]
HAUBE_S = [(3.00, 13.80), (2.58, 14.30), (2.28, 15.05), (2.07, 15.60), (1.72, 16.05), (1.05, 16.45), (.68, 16.88), (.31, 17.50), (.11, 18.25)]
HAUBE_M = [(2.93, 13.80), (2.54, 14.27), (2.29, 15.05), (2.07, 15.62), (1.70, 16.05), (1.10, 16.42), (.66, 16.90), (.31, 17.55), (.12, 18.39)]
HAUBE_N = [(2.72, 13.80), (2.32, 14.30), (2.10, 15.20), (1.90, 15.70), (1.55, 16.10), (1.05, 16.40), (.58, 16.95), (.29, 17.57), (.12, 18.30)]


_schlank = lambda H, h, f=.90: [(h + .33, H[0][1])] + [(r * (f if y < 16.2 else .95), y) for r, y in H[1:-1]] + [H[-1]]      # gemessen sind Umrissbreiten, gebraucht wird das Maß über die Flächen


class Turm:
    """regelmäßiges Achteck; Wand 0 blickt nach Süden, 1 nach Südosten, 2 nach Osten und so weiter; s = 0 ist die Wandmitte"""

    def __init__(self, x, z, weite, haube, mat, kugel, stange):
        self.x, self.z, self.h, self.haube, self.mat, self.kugel, self.stange = x, z, weite / 2, haube, mat, kugel, stange
        self.u = self.h * TAN
        self.w = [Flucht(*self.kante(i, self.h), -self.u) for i in range(8)]

    def kante(self, i, r):
        """linke und rechte Ecke der Wand i im Abstand r von der Achse"""
        a = math.radians(45 * i)
        n, t = (math.sin(a), math.cos(a)), (math.cos(a), -math.sin(a))
        return [(self.x + n[0] * r + t[0] * q * r * TAN, self.z + n[1] * r + t[1] * q * r * TAN) for q in (-1, 1)]

    def ring(self, r=None):
        return [self.kante(i, r or self.h)[0] for i in range(8)]


T_S = Turm(6.01, -8.89, 5.09, _schlank(HAUBE_S, 2.545), 'Schiefer', 19.60, 21.1)
T_M = Turm(5.61, -34.03, 4.97, _schlank(HAUBE_M, 2.485), 'Kupfer', 19.77, 21.1)
T_N = Turm(5.79, -62.45, 4.57, _schlank(HAUBE_N, 2.285), 'Schiefer', 19.65, 20.5)


def haube(g, T):
    """geschweifte Haube: acht gewölbte Bahnen, Grate, Kupferhülse, Kugel und Stange"""
    n = 1 if lmlib.FLACH else 2 if lmlib.GROB else 7
    P = np.array(weich(T.haube, n))
    r, y = P.T
    dr, dy = np.gradient(r), np.gradient(y)
    l = np.hypot(dr, dy)
    v = np.concatenate([[0], np.cumsum(np.hypot(np.diff(r), np.diff(y)))])
    kupfer = T.mat == 'Kupfer'
    for i in range(8):
        a = math.radians(45 * i)
        nn, t = np.array([math.sin(a), 0, math.cos(a)]), np.array([math.cos(a), 0, -math.sin(a)])
        q = np.array([-1.0, 0.0, 1.0])
        c = np.array([T.x, 0, T.z])
        V = c + nn * r[None, :, None] + t * (q[:, None] * r[None, :] * TAN)[..., None] + np.array([0, 1, 0]) * y[None, :, None]
        N = np.broadcast_to(nn * (dy / l)[:, None] - np.array([0, 1, 0]) * (dr / l)[:, None], V.shape)
        # Kupfer: vier Bahnen, die sich nach oben verjüngen; Schiefer: gleich große Platten in allen Höhen
        U = np.stack([np.repeat((q * 2 * .62)[:, None], len(r), 1) if kupfer else q[:, None] * r[None, :] * TAN, np.repeat(v[None], 3, 0)], -1)
        g.grid(T.mat, V, N, U, age=.30 if kupfer else .35, ash=0 if kupfer else 1)
        if not lmlib.GROB:
            k = [tuple(c + nn * a_ - t * a_ * TAN + np.array([0, b_, 0])) for a_, b_ in zip(r, y)]
            g.tube(T.mat, k, [.034 + .012 * min(1, a_) for a_ in r], 5, age=.2 if kupfer else .5, ash=0)
    c, yo = (T.x, T.z), T.haube[-1][1]
    seg = 6 if lmlib.GROB else 14
    KU_ = dict(age=.12, ash=0)
    k = T.kugel
    g.lathe('Kupfer', c, [(.20, yo - .22), (.20, yo - .18), (.155, yo - .10), (.135, yo + .02), (.115, yo + .35), (.082, k - .30), (.072, k - .22)], seg, **KU_)
    g.lathe('Kupfer', c, [(.072, k - .24), (.11, k - .23), (.11, k - .20)] + [(.21 * math.cos(t), k + .21 * math.sin(t)) for t in np.linspace(-1.15, 1.35, 4 if lmlib.GROB else 11)] + [(0, k + .21)], seg, **KU_)
    g.tube('Eisen', [(T.x, k + .15, T.z), (T.x, k + .75, T.z), (T.x, T.stange, T.z)], [.030, .022, .010], 5, **N0)
    if not lmlib.GROB:
        g.tube('Eisen', [(T.x, k + .75, T.z), (T.x, k + .80, T.z)], .034, 6, **N0)


def rinne(g, P, y, closed=False, mat='Zink', r=.075):
    """halbrunde Hängerinne entlang P, Außenkante des Dachs bei Ausladung null"""
    if lmlib.FLACH:
        return
    pr = [(r * (1 + math.cos(t)) - .03, y + r * math.sin(t)) for t in np.linspace(-math.pi, 0, 4 if lmlib.GROB else 7)]
    pr += [(pr[-1][0] + .012, y + .01), (pr[-1][0] - .012, y + .012)] + [(r * (1 + math.cos(t)) * .94 - .025, y + r * .92 * math.sin(t)) for t in np.linspace(0, -math.pi, 3 if lmlib.GROB else 5)]
    g.sweep(mat, P, pr, closed=closed, caps=not closed, **N0)


def fallrohr(g, w, s, y1, y0=.1, d=.14, knick=2.6, r=.052, kasten=True, aus=.42):
    """Regenrohr mit Trichterkasten: oben Zinkblech, unten ein braun gestrichenes Standrohr"""
    q = lambda e, y: w.p3(s, e, y)
    g.tube('Zink', [q(aus, y1), q(aus, y1 - .16), q(d, y1 - .55), q(d, knick)], r, 7, **N0)
    g.tube('KupferBraun', [q(d, knick + .05), q(d, y0)], r + .012, 7, age=.3, ash=0)
    if lmlib.GROB:
        return
    vor, g.grp = g.grp, 'nah'
    x, _, z = q(aus, 0)
    if kasten:
        g.lathe('Zink', (x, z), [(.05, y1 - .20), (.075, y1 - .12), (.13, y1 - .02), (.13, y1 + .06), (.115, y1 + .06)], 8, **N0)
    for y in list(np.arange(knick, y1 - .8, 1.9)):
        x, _, z = q(d, 0)
        g.lathe('Zink', (x, z), [(r, y), (r + .016, y + .006), (r + .016, y + .05), (r, y + .056)], 7, **N0)
        g.box(w, s - .012, s + .012, y + .01, y + .045, 0, d, 'Eisen', faces='lrtb', **N0)
    g.grp = vor


def traufe(g, w, s0, s1):
    """Traufgesims mit Hängerinne"""
    g.sweep('SteinHell', [(s0, 0), (s1, 0)], [(-.02, TR), (.04, TR + .01), (.05, TR + .05), (.10, TR + .08), (.11, TR + .12), (.20, TR + .19), (.27, TR + .23), (.28, TR + .27), (.35, TR + .28), (.36, TR + .33), (-.02, TR + .36)], w=w, caps=True, age=.22, ash=0)
    p = [w.xz(s0, .37), w.xz(s1, .37)]
    rinne(g, p, 7.83)


def turm(g, T, fen, seed=3, ab=.15):
    """Turmschaft mit Kellenputz, Eckquadern, Gesims, Rinne und Haube; fen = {Wand: [(Loch, Einstellungen)]}.
    Bis zur Traufe des Langbaus laufen Süd- und Nordwand gerade bis an dessen Mauer, erst darüber löst sich das volle Achteck vom Haus"""
    zs, zn, u = T.z + T.h, T.z - T.h, T.u
    unten = {0: Flucht((E0, zs), (T.x + u, zs), E0 - T.x), 4: Flucht((T.x + u, zn), (E0, zn), -u)}
    for i, w in enumerate(T.w):
        F, al = fen.get(i, []), .32 + .05 * (i in (3, 4))
        if i in unten:
            v = unten[i]
            wand1(g, v, v.s0, v.s0 + v.L, FUSS, KN, [q for q in F if q[0].top < KN], alt=al)
            wand1(g, w, -u, u, KN, 13.44, [q for q in F if q[0].top >= KN], alt=al)
            P = [(E0, KN, T.z + q * T.h) if e else (T.x - u, KN, T.z + q * T.h) for q in ((1,) if i == 0 else (-1,)) for e in (0, 1)]
            g.poly('KupferGrau', P + [(E0, KN, T.z + (T.h - (T.x - u - E0)) * (1 if i == 0 else -1))], n=(0, 1, 0), age=.4, ash=0)
        else:
            wand1(g, w, -u, u, 7.2 if i in (5, 6, 7) else FUSS, 13.44, F, alt=al)
    for i in range(8):                                       # Ecke zwischen Wand i-1 und i
        eckquader(g, T.w[i - 1], u, T.w[i], -u, KN if i in (0, 5) else 8.8 if i in (6, 7) else ab, 13.375, seed + i)
    g.sweep('SteinHell', T.ring(), GESIMS, closed=True, age=.26, ash=0)
    rinne(g, T.ring(T.h + .31), 13.80, True, 'KupferGrau' if T.mat == 'Schiefer' else 'Kupfer', .055)
    haube(g, T)
    x, z = T.x - u - .10, zs + .10                           # Regenrohr an der Südwestecke bis auf das Dach des Langbaus
    g.tube('Zink', [(x - .16, 13.74, z + .26), (x - .16, 13.55, z + .26), (x, 13.05, z), (x, 8.25, z), (x + .05, 8.05, z + .10)], .050, 7, **N0)


def rund(g, w, c, y, r, ra):
    """kleines Rundfenster mit steinernem Ring"""
    o = Op(c, 2 * r, y - r, y + r, 'oval')
    return o, dict(rundum=ra - r)


def dachpunkt(y):
    """Abstand der Dachfläche von der Mitte in Höhe y (steiler Teil ohne Gauben)"""
    return FX * (FI - y) / (FI - FY) if y >= FY else FX + (RX - FX) * (FY - y) / (FY - RI_)


# ---------------------------------------------------------------- Bauteile
def platte(g, w, P, d0, d1, mat, fase=.012, hinten=False, **k):
    """gefaste Steinplatte mit beliebigem Umriss P [(s, y)], im Uhrzeigersinn von außen gesehen"""
    P = [np.array(p, float) for p in P]
    f = 0 if lmlib.GROB else fase
    n = len(P)
    if f:
        Q = []
        for i in range(n):
            a, b = P[i] - P[i - 1], P[(i + 1) % n] - P[i]
            a, b = a / np.linalg.norm(a), b / np.linalg.norm(b)
            na, nb = np.array([-a[1], a[0]]), np.array([-b[1], b[0]])
            m = (na + nb) / max(.3, 1 + float(na @ nb))
            Q.append(P[i] - m * f)
    else:
        Q = P
    g.sweep(mat, [tuple(p) for p in P], [(0, d0), (0, d1 - f), (-f, d1)] if f else [(0, d0), (0, d1)], w=w, plane='v', closed=True, **k)
    _, nn = w.at(np.array(float(P[0][0])))
    g.poly(mat, [w.p3(q[0], d1, q[1]) for q in Q][::-1], n=(float(nn[0]), 0, float(nn[1])), **k)
    if hinten:
        g.poly(mat, [w.p3(q[0], d0, q[1]) for q in P], n=(-float(nn[0]), 0, -float(nn[1])), **k)


def koerper(g, w, s0, s1, y0, y1, d0, d1, mat, faces='flrt', **k):
    """Quader mit Rückseite"""
    g.box(w, s0, s1, y0, y1, d0, d1, mat, faces=faces, **k)
    r = Flucht(w.xz(s1, d0), w.xz(s0, d0), -s1)
    g.rect(r, -s1, -s0, y0, y1, 0, mat, **k)


def holzfront(g, w, felder, y0, y1, raum=MUSEUM, putz='PutzCreme', holz='SprosseHell'):
    """Gaubenfront aus dunklem Holz: felder = [(Art, s0, s1)] mit 'p' = Putzfeld, 'f' = Fenster mit hellen Flügeln"""
    M = 'NstTuerBraun'
    a, b = felder[0][1], felder[-1][2]
    fen = [(Loch((u + v) / 2, v - u - .15, y0 + .17, y1 - .13), dict(r=0, dep=.07, holz=holz, raum=raum, alt=.5, mat=M, fl=dict(sp=2, kp=None, un=2, pf=.07, st=.026))) for t, u, v in felder if t == 'f']
    wand1(g, w, a, b, y0, y1, fen, M, .55)
    k = dict(age=.55, ash=0)
    for t, u, v in felder:
        if t == 'p':
            g.rect(w, u + .06, v - .06, y0 + .13, y1 - .10, .008, putz, age=.25, ash=0)
    if lmlib.GROB:
        return
    for x in sorted({round(q, 3) for _, u, v in felder for q in (u, v)}):       # Ständer
        g.box(w, max(a, x - .065), min(b, x + .065), y0 + .1, y1 - .08, 0, .03, M, faces='flr', **k)
    g.box(w, a, b, y0, y0 + .13, 0, .055, M, faces='flrt', **k)
    g.box(w, a, b, y1 - .10, y1 + .02, 0, .045, M, faces='flrb', **k)


def ziegelkante(g, A, B, n, h=.035, u=None):
    """Stirn der untersten Ziegelreihe von A nach B; u = Tiefe der verbretterten Untersicht zur Wand hin (gegen n)"""
    if lmlib.GROB:
        return
    A, B, n = np.array(A, float), np.array(B, float), np.array(n, float)
    v = np.array([0, h, 0])
    g.poly(ZIEGEL, [A - v, B - v, B, A], n=n, age=.55, ash=0)
    if u:
        g.poly('NstTuerBraun', [A - v, B - v, B - v - n * u, A - v - n * u], n=(0, -1, 0), age=.6, ash=0)


def firstende(g, P, n, r=.11, mat=ZIEGEL):
    """Stirnkappe des letzten Firstziegels"""
    if lmlib.GROB:
        return
    n = np.array(n, float)
    a = np.cross([0, 1, 0], n)
    t = np.linspace(0, 2 * math.pi, 9)[:-1]
    g.poly(mat, [np.array(P, float) + n * .004 + a * r * math.cos(q) + np.array([0, r * math.sin(q), 0]) for q in t], n=n, age=.35, ash=0)
