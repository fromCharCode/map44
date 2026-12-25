"""Bauglieder des Italienischen Dörfchens (Hans Erlwein, 1911 bis 1913), gemeinsam für Hauptbau, Verbindungsgang und Kleinbau:
bodentiefe weiße Bogenfenster mit Fächeroberlicht, Archivolten aus einzelnen Keilsteinen, kannelierte ionische Pilaster, Gebälk mit
Mutuli, Klappläden, Gauben im Blechdach und die schlichten Eisengeländer.

Maße aus einem gemeinsamen Ausgleich von acht Fotos und den daraus entzerrten Ansichten.
"""
import lmlib
from stadtlib import *
from terrassenlib import balken, stab
from wache import schnecke, polster

ST, WE, DA = 'Stone', 'SprosseWeiss', 'BlechGruen'
KG = dict(age=.62, ash=0)


def _p(w, s, y, d=0.0):
    x, z = w.xz(s, d)
    return (x, y, z)


def mix(k, plus):
    return dict(k, age=min(1.0, k['age'] + plus))


# ---------------------------------------------------------------- weiße Bogenfenster
def bogen_(g, w, s, y, r, br, d0, d1, mat=WE, n=18, k=N0):
    """halbkreisförmige Leiste mit rechteckigem Querschnitt"""
    a = np.linspace(math.pi, 0, n + 1)
    g.sweep(mat, [(s + r * math.cos(x), y + r * math.sin(x)) for x in a], [(br / 2, d0), (br / 2, d1), (-br / 2, d1), (-br / 2, d0)], w=w, plane='v', **k)


def speiche(g, w, s, y, a, r0, r1, br, d0, d1, mat=WE):
    c, h = math.cos(a), math.sin(a)
    g.sweep(mat, [(s + r0 * c, y + r0 * h), (s + r1 * c, y + r1 * h)], [(br / 2, d0), (br / 2, d1), (-br / 2, d1), (-br / 2, d0)], w=w, plane='v', **N0)


def rosette(g, w, s, y, r, d, mat=WE):
    """vierteilige Rosette in der Türfüllung"""
    g.scheibe(w, s, y, [(r * .30, d), (r * .26, d + .016), (0, d + .020)], 8, mat, **N0)
    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2
        g.scheibe(w, s + r * .62 * math.cos(a), y + r * .62 * math.sin(a), [(r * .40, d), (r * .30, d + .014), (r * .12, d + .006), (0, d + .010)], 8, mat, **N0)


def bogenfenster(g, w, s, br, y0, ka, T=.24, d=0.0, raum=4, tuer=False, k=dict(age=.4, ash=0), schmal=False):
    """bodentiefes Fenster: vier schmale Flügel mit je acht Scheiben über Rosettenfüllungen, Kämpferholz, Oberlicht mit zwei Fächern.
    y0 Schwelle, ka Kämpfer, schmal = Flügel des Pavillons mit nur einer Scheibenreihe; gibt die Öffnung zurück"""
    r = br / 2
    o = Op(s, br, y0, ka, 'arch')
    g.fenster(w, o, T, d=d, mat=ST, glas=None, **k)
    z = d - T
    vor, g.raum = g.raum, raum
    S = o.ss(w.ds)
    g.between(w, S, np.full(len(S), y0 + (.75 if not tuer else .72)), o.hi(S), z + .015, 'GlasHaus', age=0, ash=0)
    g.raum = vor
    rb, f = (.055, .85) if schmal else (.09, 1.0)
    # Blendrahmen, Kämpferholz mit Tropfleiste
    g.sweep(WE, o.contour(w.ds), [(0, z + .09), (-rb, .09 + z), (-rb, z)], w=w, plane='v', **N0)
    g.box(w, o.a, o.b, ka - .20, ka, z, z + .085, WE, faces='ftb', **N0)
    g.sweep(WE, [(o.a, 0), (o.b, 0)], [(z + .08, ka - .045), (z + .125, ka - .035), (z + .13, ka - .012), (z + .08, ka + .008)], w=w, **N0)
    # Oberlicht: innerer Fächer mit Nabe, äußerer Ring in zwei Reihen
    R, ri = r - rb, r * .52
    bogen_(g, w, s, ka, ri, .070, z, z + .075)
    g.scheibe(w, s, ka + .002, [(r * .13, z), (r * .13, z + .05), (0, z + .055)], 14, WE, **N0)
    nah, g.grp = g.grp, 'nah'
    bogen_(g, w, s, ka, (R + ri) / 2 + .02, .026, z, z + .045)
    bogen_(g, w, s, ka, ri * .62, .020, z, z + .040, n=12)
    for i in range(1, 9):
        speiche(g, w, s, ka, math.pi * i / 9, ri, R, .026, z, z + .045)
    for i in range(1, 10):
        speiche(g, w, s, ka, math.pi * i / 10, r * .12, ri - .02, .018, z, z + .040)
    g.grp = nah
    # Flügel
    a0, b0, yo = o.a + rb, o.b - rb, ka - .20
    bw = (b0 - a0) / 4
    yb = y0 + .76                                                      # Oberkante der Füllungen
    g.rect(w, a0, b0, y0, yb, z + .045, WE, **N0)
    g.box(w, a0, b0, yb - .055, yb + .02, z, z + .085, WE, faces='ftb', **N0)
    g.box(w, a0, b0, yo - .075, yo, z, z + .060, WE, faces='fb', **N0)
    g.box(w, a0, b0, y0, y0 + .10, z, z + .062, WE, faces='ft', **N0)
    for i in range(5):
        x = a0 + bw * i
        b = f * (.050 if i in (0, 4) else (.064 if i != 2 else .075))
        g.box(w, max(a0, x - b), min(b0, x + b), y0, yo, z, z + (.062 if i != 2 else .072), WE, faces='flr', **N0)
    g.box(w, s - .022, s + .022, y0 + .02, yo, z + .07, z + .098, WE, faces='flr', **N0)
    if tuer:
        for q in (-1, 1):
            g.box(w, s + q * .055 - .016, s + q * .055 + .016, y0 + .92, y0 + 1.14, z + .07, z + .085, 'Messing', faces='flrtb', **N0)
            g.box(w, s + q * .055 - (.10 if q < 0 else 0), s + q * .055 + (.10 if q > 0 else 0), y0 + 1.02, y0 + 1.045, z + .11, z + .13, 'Messing', faces='flrtb', **N0)
    nah, g.grp = g.grp, 'nah'
    for i in range(4):
        a, b = a0 + bw * i + (.05 if i == 0 else .06) * f, a0 + bw * (i + 1) - (.05 if i == 3 else .06) * f
        c = (a + b) / 2
        if not schmal:
            g.box(w, c - .011, c + .011, yb, yo - .06, z + .012, z + .050, WE, faces='flr', **N0)
        for j in range(1, 4):
            y = yb + .02 + (yo - .075 - yb - .02) * j / 4
            g.box(w, a, b, y - .011, y + .011, z + .012, z + .050, WE, faces='ftb', **N0)
        F = [(a + .015, y0 + .14), (a + .015, yb - .09), (b - .015, yb - .09), (b - .015, y0 + .14)]
        g.sweep(WE, F, [(0, z + .045), (0, z + .068), (-.020, z + .068), (-.035, z + .047)], w=w, plane='v', closed=True, **N0)
        rosette(g, w, c, (y0 + .14 + yb - .09) / 2 + .06, min(.115, (b - a) * .36), z + .046)
    g.grp = nah
    return o


def archivolte(g, w, o, aus, fuss, k, d=0.0, vor=.075, n=11):
    """Steinrahmen der Bogenöffnung: Gewände aus Quadern bis zum Sockel, darüber einzelne Keilsteine mit eigener Tönung"""
    rng = np.random.default_rng(int(abs(w.xz(o.c)[0] * 37 + w.xz(o.c)[1] * 91)) + 5)
    prof = [(aus, d - .01), (aus, d + vor * .55), (aus - .03, d + vor * .62), (aus - .045, d + vor), (.045, d + vor), (.012, d + vor - .025), (0, d + vor - .035), (0, d - .02)]
    f = .004                                                           # Fuge
    r = o.w / 2
    if lmlib.GROB:                                                     # Fernstufe: Kasten statt Karnies, weniger Steine
        prof, n = [(aus, d - .01), (aus - .03, d + vor), (0, d + vor - .02), (0, d - .02)], max(5, n // 2)
    ys = np.linspace(fuss, o.y1, 6)
    for q in (-1, 1):
        for y0, y1 in zip(ys[:-1], ys[1:]):
            P = [(o.c - r, y0 + f), (o.c - r, y1 - f)] if q < 0 else [(o.c + r, y1 - f), (o.c + r, y0 + f)]
            g.sweep(ST, P, prof, w=w, plane='v', **mix(k, float(rng.normal(0, .07))))
    W = np.linspace(math.pi, 0, n + 1)
    for a, b in zip(W[:-1], W[1:]):
        A = np.linspace(a - f / r, b + f / r, 4)
        g.sweep(ST, [(o.c + r * math.cos(x), o.y1 + r * math.sin(x)) for x in A], prof, w=w, plane='v', **mix(k, float(rng.normal(.04, .08))))


def zwickel(g, w, s, halb, y, i, d=0.0, kopf=True, m=1.0):
    """Genien in den Bogenzwickeln und Kopf auf dem Schlussstein; halb = Abstand der Achse zum Pilaster"""
    a, b = ('do_genius_la', 'do_genius_rb') if i % 2 else ('do_genius_lb', 'do_genius_ra')
    x, z = w.xz(s - halb + .01, d)
    g.fig(a, x, y, z, w.yaw(s - halb), m)
    x, z = w.xz(s + halb - .01, d)
    g.fig(b, x, y, z, w.yaw(s + halb), m)
    if kopf:
        x, z = w.xz(s, d + .045)
        g.fig('do_kopf_' + 'abc'[i % 3], x, y + .005, z, w.yaw(s), m)


# ---------------------------------------------------------------- Pilaster
def kapitell(g, w, s, b, d, y0, y1, k, t=.0):
    """ionisches Pilasterkapitell: Eierstab, durchhängendes Band, zwei Schnecken, Deckplatte; b = Schaftbreite, d = Vorderkante"""
    r = .108
    yv, xv = y1 - .055 - r, b / 2 + .015
    g.box(w, s - b / 2 - .012, s + b / 2 + .012, y0, y0 + .035, d - .10, d + .016, ST, faces='flrtb', **k)
    X = np.linspace(-xv, xv, 9)
    L = [(s + float(x), y1 - .052 - .024 * math.cos(x / xv * math.pi / 2)) for x in X]
    g.sweep(ST, L, [(0, d - .03), (0, d + .060), (-.014, d + .066), (-.026, d + .050), (-.075, d + .050), (-.088, d + .064), (-.102, d + .054), (-.102, d - .02)], w=w, plane='v', **k)
    g.box(w, s - b / 2 - .01, s + b / 2 + .01, y0 + .03, y1 - .05, d - .12, d + .030, ST, faces='flrb', **k)
    for q in (-1, 1):
        prof = [(r * (.72 + .28 * abs(u) ** 2), d - .10 + .16 * (u + 1) / 2) for u in np.linspace(-1, 1, 5)]
        polster(g, w, s + q * xv, yv, prof, k)
        schnecke(g, w, s + q * xv, yv, r, d + .060, -q, k)
    vor, g.grp = g.grp, 'nah'
    for i in range(-2, 3):
        g.scheibe(w, s + i * b * .155, y0 + .085, [(.040, d + .02), (.034, d + .058), (0, d + .072)], 7, ST, sq=(1, 1.3), **k)
    g.grp = vor
    g.sweep(ST, [(s - b / 2 - .055, d - .12), (s - b / 2 - .055, d + .055), (s + b / 2 + .055, d + .055), (s + b / 2 + .055, d - .12)], [(-.02, y1 - .058), (.0, y1 - .050), (.022, y1 - .018), (.022, y1)], w=w, **k)


def pilaster(g, w, s, b, p, y0, y1, k, d=0.0, kann=7, hc=.30, links=True, rechts=True):
    """ionischer Pilaster mit attischem Fuß; kann = Zahl der Kanneluren, 0 = glatt"""
    P = [(s - b / 2, d), (s - b / 2, d + p), (s + b / 2, d + p), (s + b / 2, d)]
    g.sweep(ST, P, [(.055, y0), (.055, y0 + .075), (.048, y0 + .078), (.056, y0 + .10), (.056, y0 + .125), (.030, y0 + .145), (.024, y0 + .165), (.040, y0 + .185), (.040, y0 + .21), (.012, y0 + .225), (0, y0 + .26)], w=w, **k)
    yo, yu = y1 - hc, y0 + .255
    if not kann:
        g.sweep(ST, P, [(0, yu), (0, yo + .01)], w=w, **dict(k, ash=1.0))
    else:
        u0, u1 = yu + .14, yo - .10
        for a, c in ((yu, u0), (u1, yo + .01)):
            g.box(w, s - b / 2, s + b / 2, a, c, d, d + p, ST, faces='flrtb', **k)
        # Steg und Kehle: die Kehlen enden stumpf an den glatten Stücken
        st = b / (kann * 1.30 + .30)
        Q, x = [(-b / 2, d), (-b / 2, d + p), (-b / 2 + st * .30, d + p)], -b / 2 + st * .30
        for i in range(kann):
            for u, t in ((.08, .45), (.30, .92), (.50, 1.0), (.70, .92), (.92, .45), (1.0, 0)):
                Q.append((x + st * u, d + p - .028 * t))
            x += st
            Q.append((x + st * .30, d + p))
            x += st * .30
        Q += [(b / 2, d)]
        g.sweep(ST, [(s, u0), (s, u1)], [(-x_, z_) for x_, z_ in Q], w=w, plane='v', smooth=False, **k)
    kapitell(g, w, s, b, d + p, yo, y1, mix(k, .06))


# ---------------------------------------------------------------- Gebälk
def gebaelk(g, P, y, e, k, closed=True, p=.13, caps=False, hoehe=.74, blech=True):
    """Architrav mit zwei Faszien, Mutulusplatte und Rinnleiste; P Grundriss der Wandflucht, y Unterkante, e Ausladung an der Oberkante y + hoehe"""
    h = hoehe / .74
    Y = lambda v: y + v * h
    g.sweep(ST, P, [(-.02, Y(0)), (p, Y(0)), (p, Y(.125)), (p + .018, Y(.13)), (p + .018, Y(.245)), (p + .045, Y(.265)), (p + .05, Y(.29)), (p + .012, Y(.30)), (p + .012, Y(.35)), (p + .05, Y(.375)), (p + .055, Y(.40))], closed=closed, caps=caps, **k)
    a = e - .10
    g.sweep(ST, P, [(p + .055, Y(.40)), (p + .055, Y(.455)), (a, Y(.475))], closed=closed, caps=caps, **mix(k, .10))
    g.sweep(ST, P, [(a, Y(.475)), (a, Y(.575)), (a + .022, Y(.585)), (a + .030, Y(.61)), (a + .075, Y(.67)), (a + .10, Y(.695)), (a + .10, Y(.74)), (a - .1, Y(.745))], closed=closed, caps=caps, **mix(k, -.05))


def mutuli(g, w, s0, s1, y, e, k, p=.13, teilung=.262, br=.135, hoehe=.74, tropfen=False):
    """Klötzchenreihe unter der Hängeplatte (Abstand aus vier entzerrten Fotos), auf Wunsch mit Tropfen"""
    if lmlib.FLACH:
        return
    h = hoehe / .74
    n = max(1, int(round((s1 - s0) / teilung)))
    st = (s1 - s0) / n
    d0, d1, y0, y1 = p + .05, e - .125, y + .385 * h, y + .475 * h
    Ks, Ds = np.meshgrid(np.linspace(-.37, .37, 5), np.linspace(.22, .82, 3), indexing='ij')
    for i in range(n):
        c = s0 + st * (i + .5)
        g.box(w, c - br / 2, c + br / 2, y0, y1, d0, d1, ST, faces='flrb', **mix(k, .08))
        if tropfen:
            vor, g.grp = g.grp, 'nah'
            V, F = [], []
            r, t = .017, .028
            for a, b in zip((c + Ks * br).ravel(), (d0 + (d1 - d0) * Ds).ravel()):
                j = len(V)
                V += [(a - r, y0, b - r), (a + r, y0, b - r), (a + r, y0, b + r), (a - r, y0, b + r), (a, y0 - t, b)]
                F += [(j, j + 1, j + 4), (j + 1, j + 2, j + 4), (j + 2, j + 3, j + 4), (j + 3, j, j + 4)]
            V, F = np.array(V), np.array(F)
            T = V[F].reshape(-1, 3)
            N = np.tile([[0, -.8, .6]], (len(T), 1))
            X, N3 = w.map(T[:, 0], T[:, 1], T[:, 2], N)
            q = X.reshape(-1, 3, 3)
            nn = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])
            nn = nn * np.where(nn[:, 1:2] > 0, -1, 1)
            nn = nn / np.maximum(1e-9, np.linalg.norm(nn, axis=1, keepdims=True))
            g.add(ST, X, np.repeat(nn, 3, 0), T[:, [0, 2]], np.arange(len(T)).reshape(-1, 3), **mix(k, .1))
            g.grp = vor


# ---------------------------------------------------------------- Obergeschoss
def laden(g, w, s0, s1, y0, y1, d):
    """offener weißer Klappladen: Rahmen, obere Hälfte mit Lamellen, untere mit Füllung"""
    g.box(w, s0, s1, y0, y1, d + .012, d + .042, WE, faces='flrtb', **N0)
    vor, g.grp = g.grp, 'nah'
    r, m = .055, y0 + (y1 - y0) * .36
    n = max(4, int((y1 - m - .10) / .062))
    for i in range(n):                                                 # schräge Lamellen
        a = m + .05 + (y1 - m - .10) * i / n
        h = (y1 - m - .10) / n
        g.sweep(WE, [(s0 + r, 0), (s1 - r, 0)], [(d + .058, a), (d + .058, a + .012), (d + .043, a + h * .92)], w=w, smooth=False, **N0)
    F = [(s0 + r, y0 + .06), (s0 + r, m), (s1 - r, m), (s1 - r, y0 + .06)]
    g.sweep(WE, F, [(0, d + .042), (0, d + .054), (-.016, d + .054), (-.026, d + .042)], w=w, plane='v', closed=True, **N0)
    for y in (y0 + .16, y1 - .16):                                     # Angeln
        g.box(w, s0 - .03, s0 + .03, y - .012, y + .012, d, d + .05, 'Eisen', faces='flrtb', **N0)
    g.grp = vor


def klappfenster(g, w, s, br, y0, y1, d, k, spal=4, reihen=3, T=.17, lb=.48, raum=3, bank=True):
    """Fenster mit weißem Rahmen zwischen zwei Klappläden"""
    o = Op(s, br, y0, y1)
    vor, g.raum = g.raum, raum
    g.fenster(w, o, T, d=d, mat=ST, cols=2, rows=1, bar=.055, rahmen=.055, glas='GlasHaus', holz=WE, **k)
    g.raum = vor
    z = d - T + .02
    nah, g.grp = g.grp, 'nah'
    for i in range(1, spal):
        if i * 2 != spal:
            x = o.a + br * i / spal
            g.box(w, x - .012, x + .012, y0, y1, z, z + .030, WE, faces='flr', **N0)
    for j in range(1, reihen):
        y = y0 + (y1 - y0) * j / reihen
        g.box(w, o.a, o.b, y - .012, y + .012, z, z + .030, WE, faces='ftb', **N0)
    g.grp = nah
    if bank:
        g.box(w, o.a - .05, o.b + .05, y0 - .075, y0 + .004, d - .05, d + .065, ST, faces='flrtb', **mix(k, .12))
    if lb:
        laden(g, w, o.a - .035 - lb, o.a - .035, y0 - .03, y1 + .04, d)
        laden(g, w, o.b + .035, o.b + .035 + lb, y0 - .03, y1 + .04, d)
    return o


# ---------------------------------------------------------------- Dach
def luenette(g, w, c, y, k, br=1.10):
    """Blendbogen über einem Fenster mit rundem Medaillon und schmaler Gesimsbank; gibt die Öffnung zurück"""
    b = Op(c, br, y, y + .005, 'arch')
    m = br / 1.10
    g.fenster(w, b, .07, mat=ST, glas=None, frame=[(.13, 0), (.13, .035), (.03, .035), (0, .015)], **mix(k, -.05))
    S = b.ss(9)
    g.between(w, S, b.lo(S), b.hi(S), -.07, ST, **mix(k, -.1))
    g.scheibe(w, c, y + .225 * m, [(.215 * m, -.07), (.215 * m, -.035), (.185 * m, -.03), (.175 * m, -.055), (.13 * m, -.052), (.10 * m, -.03), (.05 * m, -.012), (0, -.008)], 20, ST, **k)
    g.box(w, c - br * .6, c + br * .6, y - .075, y, 0, .06, ST, faces='flrtb', **mix(k, .05))
    return b


class Dach:
    """geneigte Dachfläche über einer Traufwand: y = y0 + neig * (e - d), d Abstand vor der Wand (negativ = nach innen)"""

    def __init__(self, w, e, y0, neig):
        self.w, self.e, self.y0, self.n = w, e, y0, neig

    def y(self, d):
        return self.y0 + self.n * (self.e - d)

    def d(self, y):
        return self.e - (y - self.y0) / self.n

    def p(self, s, d, h=0.0):
        return _p(self.w, s, self.y(d) + h, d)


def gaube(g, D, s, br, y0, ho, stich, ueb=.20, wand=.09, fenster=True, k=dict(age=.45, ash=0), mat=DA):
    """Satteldachgaube: br lichte Fensterbreite, y0 Brüstung, ho Fensterhöhe, stich Firsthöhe über dem Sturz"""
    w, d = D.w, D.d(y0 - .035)
    h, yt = br / 2 + wand, y0 + ho + .05
    V = 'BlechDunkel'
    o = Op(s, br, y0, y0 + ho)
    g.panel(w, s - h, s + h, y0 - .06, yt, [o], d=d, mat=V, **k)
    if fenster:
        g.raum = 3
        g.fenster(w, o, .07, d=d, mat=V, cols=2, rows=1, bar=.05, rahmen=.045, glas='GlasHaus', holz=WE, **k)
        g.raum = 0
        nah, g.grp = g.grp, 'nah'
        for q in (-1, 1):
            g.box(w, s + q * br / 4 - .010, s + q * br / 4 + .010, y0, y0 + ho, d - .05, d - .022, WE, faces='flr', **N0)
        g.box(w, o.a, o.b, y0 + ho / 2 - .010, y0 + ho / 2 + .010, d - .05, d - .022, WE, faces='ftb', **N0)
        g.grp = nah
    else:                                                              # Lüftungsluke mit Lamellen
        g.fenster(w, o, .05, d=d, mat=V, glas=None, **k)
        g.rect(w, o.a, o.b, y0, y0 + ho, d - .05, 'Eisen', **N0)
        nah, g.grp = g.grp, 'nah'
        for i in range(4):
            a = y0 + ho * i / 4
            g.sweep(V, [(o.a, 0), (o.b, 0)], [(d - .012, a), (d - .045, a + ho * .22)], w=w, smooth=False, **k)
        g.grp = nah
    # Giebel und Wangen
    f = yt + stich
    g.poly(V, [_p(w, s - h, yt, d), _p(w, s + h, yt, d), _p(w, s, yt + stich * h / (h + ueb), d)], n=_n(w, s), **k)
    for q in (-1, 1):
        x = s + q * h
        P = [_p(w, x, y0 - .06, d), _p(w, x, yt, d), _p(w, x, yt, D.d(yt)), _p(w, x, y0 - .06, D.d(y0 - .06))]
        t = _t(w, s)
        g.poly(V, P, n=(q * t[0], 0, q * t[1]), **k)
    # Dach: beide Flächen bis zur Verschneidung, Stirn- und Traufkanten mit Dicke
    u, v = h + ueb, d + ueb * .75
    ya = yt + stich * (1 - u / (h + ueb))
    for q in (-1, 1):
        A, B = _p(w, s + q * u, ya, v), _p(w, s, f, v)
        C, E = _p(w, s, f, D.d(f)), _p(w, s + q * u, ya, D.d(ya))
        g.dach(mat, [A, B, C, E] if q < 0 else [B, A, E, C], **k)
        g.poly(V, [(a[0], a[1] - .045, a[2]) for a in (A, B, C, E)], n=(0, -1, 0), **k)
        balken(g, (A[0], A[1] - .025, A[2]), (B[0], B[1] - .025, B[2]), .05, .055, V)
        balken(g, (A[0], A[1] - .025, A[2]), (E[0], E[1] - .025, E[2]), .05, .055, V)
    balken(g, _p(w, s, f + .008, v), _p(w, s, f + .008, D.d(f)), .06, .03, V)


def tonnenluke(g, D, s, y0, r=.27, k=dict(age=.45, ash=0), mat=DA):
    """kleine Lüftungsluke mit halbrundem Dach und Lamellen"""
    w, d = D.w, D.d(y0 - .03)
    A = np.linspace(math.pi, 0, 9)
    R = r + .06
    V = np.array([[(s + R * math.cos(a), y0 + .10 + R * math.sin(a), q) for q in (d + .10, D.d(y0 + .10 + R * math.sin(a)))] for a in A])
    N = np.array([[(math.cos(a), math.sin(a), 0)] * 2 for a in A])
    X, N2 = w.map(V[..., 0], V[..., 1], V[..., 2], N)
    g.grid(mat, X, N2, V[..., [0, 2]], **k)
    for q in (-1, 1):
        P = [_p(w, s + q * R, y0 - .04, d), _p(w, s + q * R, y0 + .10, d), _p(w, s + q * R, y0 + .10, D.d(y0 + .10)), _p(w, s + q * R, y0 - .04, D.d(y0 - .04))]
        t = _t(w, s)
        g.poly('BlechDunkel', P, n=(q * t[0], 0, q * t[1]), **k)
    o = Op(s, 2 * r, y0, y0 + .10, 'arch')
    S = o.ss(7)
    g.between(w, S, o.lo(S), o.hi(S), d - .03, 'Eisen', **N0)
    g.sweep('BlechDunkel', [(s - R, y0 - .04)] + [(s + R * math.cos(a), y0 + .10 + R * math.sin(a)) for a in A] + [(s + R, y0 - .04)], [(0, d + .10), (0, d + .115), (-.07, d + .115), (-.07, d - .03)], w=w, plane='v', **k)
    vor, g.grp = g.grp, 'nah'
    for i in range(4):
        a = y0 + (r + .10) * i / 4
        h = o.half(a + .02) if a > y0 + .10 else r
        g.sweep('BlechDunkel', [(s - h, 0), (s + h, 0)], [(d + .03, a), (d - .02, a + .075)], w=w, smooth=False, **k)
    g.grp = vor


def _n(w, s):
    a, b = w.xz(s, 0), w.xz(s, 1)
    return (b[0] - a[0], 0, b[1] - a[1])


def _t(w, s):
    a, b = w.xz(max(0, s - .01)), w.xz(max(0, s - .01) + .02)
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    return ((b[0] - a[0]) / L, (b[1] - a[1]) / L)


def traufe(g, P, y, e, closed=True, hoehe=.42, k=KG):
    """dunkle Traufkante mit Rinne und Schneefanggitter über dem Gesims"""
    g.sweep('BlechDunkel', P, [(e - .10, y - .055), (e + .02, y - .055), (e + .045, y - .02), (e + .045, y + .035), (e + .015, y + .045), (e + .0, y + .012), (e - .06, y + .02)], closed=closed, **k)


def fanggitter(g, D, s0, s1, dy=.42):
    """Schneefang: zwei Rohre auf Haltern"""
    d = D.d(D.y0 + dy)
    for h in (.07, .15):
        g.tube('Eisen', [D.p(s0, d, h), D.p(s1, d, h)], .013, 4, **N0)
    vor, g.grp = g.grp, 'nah'
    n = max(1, int((s1 - s0) / 1.1))
    for i in range(n + 1):
        s = s0 + (s1 - s0) * i / n
        stab(g, D.p(s, d - .10, .01), D.p(s, d, .18), .012)
        stab(g, D.p(s, d + .12, .01), D.p(s, d, .18), .012)
    g.grp = vor


# ---------------------------------------------------------------- Eisen
def eisengelaender(g, P, y, ho=.92, teil=.125, feld=1.9, zier=False, unten=.07):
    """schlichtes Stabgeländer aus Flacheisen entlang der Weltpunkte P; y Fußhöhe je Punkt oder Zahl. zier: Ringe unter dem Holm"""
    Y = [y] * len(P) if np.isscalar(y) else list(y)
    for (a, b, ya, yb) in zip(P[:-1], P[1:], Y[:-1], Y[1:]):
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        if L < .05:
            continue
        Q = lambda t, h: (a[0] + (b[0] - a[0]) * t, ya + (yb - ya) * t + h, a[1] + (b[1] - a[1]) * t)
        balken(g, Q(0, ho), Q(1, ho), .050, .022)
        balken(g, Q(0, unten), Q(1, unten), .030, .018)
        if zier:
            balken(g, Q(0, ho - .15), Q(1, ho - .15), .026, .016)
        m = max(1, round(L / feld))
        for i in range(m + 1):
            balken(g, Q(i / m, -.02), (Q(i / m, ho)[0] + 1e-4, Q(i / m, ho)[1], Q(i / m, ho)[2]), .038, .038)
        vor, g.grp = g.grp, 'nah'
        n = max(2, round(L / teil))
        for i in range(n):
            t = (i + .5) / n
            stab(g, Q(t, unten), Q(t, ho - (.15 if zier else 0)), .0085)
            if zier:
                w_ = np.linspace(0, 2 * math.pi, 7)
                g.tube('Eisen', [np.array(Q(t, ho - .075)) + np.array([(b[0] - a[0]) / L * math.cos(x), math.sin(x), (b[1] - a[1]) / L * math.cos(x)]) * .052 for x in w_], .007, 4, **N0)
        g.grp = vor


# ---------------------------------------------------------------- Blumen
def blumen(g, a, b, y, rng, tief=.16, hoch=.20, farben=('BluetenRot', 'BluetenRosa'), dicht=1.0):
    """Geranien in Reihe von a nach b (Weltpunkte): grüner Kern für die Ferne, davor einzelne Blätter und Blütendolden"""
    a, b = np.array(a, float), np.array(b, float)
    L = float(np.hypot(*(b - a)))
    t = (b - a) / L
    n = np.array([-t[1], t[0]])
    m = max(2, int(L / .22))
    Q = []
    for i in range(m + 1):
        f = .72 + .28 * math.sin(i * 2.3 + a[0]) * math.cos(i * 1.1)
        Q.append([(-tief * f, 0), (-tief * .7 * f, hoch * .55 * f), (0, hoch * .78 * f), (tief * .7 * f, hoch * .55 * f), (tief * f, 0)])
    V = np.array([[(*(a + t * L * i / m + n * u),) for u, _ in q] for i, q in enumerate(Q)])
    V = np.stack([V[..., 0], y + np.array([[h for _, h in q] for q in Q]), V[..., 1]], -1)
    N = np.array([[(n[0] * c, s, n[1] * c) for c, s in ((-.9, .3), (-.6, .7), (0, 1), (.6, .7), (.9, .3))]] * (m + 1), float)
    g.grid('Laub', V, N, V[..., [0, 2]], **N0)
    vor, g.grp = g.grp, 'nah'
    for mat, k, r0, r1 in [('Laub', int(70 * L * dicht), .030, .055)] + [(f, int(26 * L * dicht), .022, .036) for f in farben]:
        k = max(4, k)
        s = rng.uniform(0, L, k)
        w = rng.uniform(0, math.pi, k)
        h = rng.uniform(.75, 1.12, k) + (.12 if mat != 'Laub' else 0)
        d = np.stack([n[0] * np.cos(w), np.sin(w), n[1] * np.cos(w)], 1)
        c = np.stack([a[0] + t[0] * s, np.full(k, y), a[1] + t[1] * s], 1) + d * np.stack([tief * h, hoch * .85 * h, tief * h], 1)
        u = np.cross(d, rng.normal(size=(k, 3)))
        u /= np.maximum(1e-6, np.linalg.norm(u, axis=1))[:, None]
        q = np.cross(d, u)
        r = rng.uniform(r0, r1, k)[:, None]
        W = np.linspace(0, 2 * math.pi, 7)[:-1]
        P = np.stack([c + d * .012] + [c + (u * math.cos(x) + q * math.sin(x)) * r for x in W], 1)
        F = [(i * 7, i * 7 + 1 + j, i * 7 + 1 + (j + 1) % 6) for i in range(k) for j in range(6)]
        g.add(mat, P.reshape(-1, 3), np.repeat(d, 7, 0), np.zeros((7 * k, 2)), F, **N0)
    g.grp = vor


def blumenkasten(g, a, b, y, rng, br=.20, ho=.18, mat='Ton', **k):
    """länglicher Kasten mit Geranien, a und b Weltpunkte der Enden, y Unterkante"""
    a, b = np.array(a, float), np.array(b, float)
    t = (b - a) / np.hypot(*(b - a))
    n = np.array([-t[1], t[0]]) * br / 2
    Q = [tuple(a - n), tuple(b - n), tuple(b + n), tuple(a + n)]
    Q = Q if flaeche2(Q) < 0 else Q[::-1]
    g.sweep(mat, Q, [(-.015, y), (0, y + ho), (-.02, y + ho), (-.02, y + ho - .03)], closed=True, **N0)
    g.poly('Erde', [(x, y + ho - .03, z) for x, z in gehrung(Q, -.02)], n=(0, 1, 0), **N0)
    blumen(g, a + t * .05, b - t * .05, y + ho - .03, rng, tief=br * .95, **k)


def kuebel(g, x, z, y, rng, r=.24, ho=.50, mat='Granit', **k):
    """quadratischer Pflanzkübel mit Geranienkuppel"""
    Q = [(x - r, z - r), (x + r, z - r), (x + r, z + r), (x - r, z + r)]
    Q = Q if flaeche2(Q) < 0 else Q[::-1]
    g.sweep(mat, Q, [(-.07, y), (0, y + ho - .06), (.025, y + ho - .05), (.025, y + ho), (-.03, y + ho), (-.03, y + ho - .04)], closed=True, **N0)
    blumen(g, (x - r * .7, z), (x + r * .7, z), y + ho - .04, rng, tief=r * 1.05, hoch=.26, **k)


def poller(g, x, z, y, ho=.82):
    """gusseiserner Poller mit Knauf"""
    g.lathe('EisenHell', (x, z), [(.085, y - .3), (.085, y + .10), (.070, y + .13), (.055, y + .16), (.050, y + ho - .20), (.062, y + ho - .18), (.062, y + ho - .14), (.045, y + ho - .12), (.060, y + ho - .07), (.045, y + ho - .02), (0, y + ho)], 10, **N0)


def kette(g, a, b, durch=.16):
    a, b = np.array(a, float), np.array(b, float)
    P = [a + (b - a) * t - np.array([0, durch * 4 * t * (1 - t), 0]) for t in np.linspace(0, 1, 7)]
    g.tube('EisenHell', P, .013, 4, **N0)
