"""St.-Markus-Kirche Dresden-Pieschen, Bürgerstraße (geweiht 1888): Backsteinbau mit Formsteinen und schwarz verwittertem Elbsandstein, Turm im Osten mit Portalvorbau,
Uhrgiebeln und schlankem Schieferhelm, Halle mit drei Querdächern, Chor aus fünf Achteckseiten mit roten Dachgauben, zwei Sakristeien, zwei Treppenhäuser.

Rahmen: x zum Turm (Osten), z nach Süden, y über 0,26. Kirchenachse z = 0,10, Turmmitte x = 12,88.
Grundriss aus LoD2 (DESNATPU1000GxST) und DOM1, Höhen und Gliederung aus acht gemeinsam gelösten Fotokameras, Maßstab an den Ziegelschichten (7,7 cm) geprüft.
Nicht belegt: Nordseite (nach Süden gespiegelt), Stirn der seitlichen Vorbauten, untere Wandteile hinter Büschen. Fensterbilder, Mosaik und Portalfiguren sind Stellvertreter in Farbe, Haltung und Größe.
"""
import kirchenlib
from kirchenlib import *
from blasewitz import fuge, block, prisma, krabbe
from briesnitz import weiter, Vier
from fernlib import Fern, FERN_GLAS
from garnison import W_, acht, sims, scheibchen, bogenstab, E_
from herzjesu import Klee, spitz, tafel, kappe, kappenmitte, rohr, licht
from leuben import streif, pfosten, passring, steinkreuz

INFO = {"file": "markus.glb", "x": -478.034, "z": -3027.436, "y": 0.26, "yaw": -5.189, "teilhoehe": 30.0, "zelle": 80.0, "boden": -.1, "glied": .10,
        "notes": "St.-Markus-Kirche Pieschen: Turm mit Portalvorbau, Uhrgiebeln und Schieferhelm, Halle mit drei Querdächern, Chor mit Dachgauben, Sakristeien, Treppenhäuser"}
B, R, F, S = 'ZiegelPetri', 'RollMarkus', 'FormPetri', 'SandMartin'           # Mauerwerk, Rollschichten der Bögen, Formsteine ohne Fugen, Sandstein
T, ZI, EI, GL, HO, TU = 'SchieferHerzJesu', 'ZinkPlauen', 'Eisen', 'GlasBlasewitz', 'RotPlauen', 'TuerDunkel'
NAMEN = {B: 'ZiegelMarkus', F: 'FormMarkus', S: 'SandMarkus', 'SandCotta': 'SandMarkus', 'SandPetri': 'SandMarkus', 'RinneHerzJesu': ZI}
FIG = 'SandMarkus'
UK, SO = -1.2, 1.24                                          # Unterkante, Oberkante des Sandsteinsockels
A, BD, RO, FO = dict(ash=1.0, age=.36), dict(ash=1.0, age=.80), dict(ash=1.0, age=.40), dict(ash=0, age=.36)      # Ziegel, Rücklagen, Bogenläufe, Formsteine
SAND, HELL, DU, NN = dict(ash=0, age=.44), dict(ash=0, age=.16), dict(ash=0, age=.92), dict(ash=0, age=0)
SQ, TK, TD = dict(ash=1.0, age=.60), dict(ash=1.0, age=.34), dict(ash=0, age=.45)                                 # Sockelquader, Schieferdach, Schieferplatten
ZA = .10                                                     # Kirchenachse
TX, TH = 12.88, 2.99                                         # Turm: Mitte, halbe Breite
PX, PB = 17.22, 2.76                                         # Portalvorbau: Front, halbe Breite
HX0, HX1, HV = -9.85, 10.38, 9.34                            # Halle: West- und Ostwand, halbe Breite
YT, YF = 11.52, 16.95                                        # Traufe, First
CX, CA = -11.84, 5.42                                        # Chor: Mitte, Innenhalbmesser
SF = (6.40, .05, -6.25)                                      # Achsen der Hallenfenster
SP = (3.20, -3.10)                                           # Strebepfeiler der Langseiten, an den Ecken stehen sie diagonal
PF = 2.33                                                    # Abstand der Turmpfeiler von der Achse
TG, TN = 28.40, 2.16                                         # Uhrgiebel: Scheitel, Steigung
TRP = ((10.37, 4.95), (12.76, 4.95), (13.69, 4.11), (13.69, 3.0))                                                 # Treppenhaus am Turm
SAK = ((-9.86, 9.25), (-10.5, 9.60), (-12.9, 10.55), (-15.3, 8.10), (-14.45, 6.10), (-14.17, 6.20), (-13.88, 5.46))         # Sakristei
VO = (-1.36, 1.45, 11.15)                                    # Seitenvorbau: x von, x bis, Front


# ---------------------------------------------------------------- Helfer
def laengs(q, v, x0, x1):
    """Längswand im Abstand v von der Achse, q = 1 nach Süden; Umrechnung x -> Laufmaß"""
    z = ZA + q * v
    if q > 0:
        return W_((x0, z), (x1, z)), lambda x: x - x0
    return W_((x1, z), (x0, z)), lambda x: x1 - x


def quer(o, x, v0, v1):
    """Querwand bei x, o = 1 nach Osten, v0 < v1 Abstände von der Achse (Süden positiv); Umrechnung v -> Laufmaß"""
    if o > 0:
        return W_((x, ZA + v1), (x, ZA + v0)), lambda v: v1 - v
    return W_((x, ZA + v0), (x, ZA + v1)), lambda v: v - v0


def aussen(q, *P):
    """Weg (x, v) um einen Anbau, für beide Seiten in der Laufrichtung der Wände"""
    P = [(x, ZA + q * v) for x, v in P]
    return P if q > 0 else P[::-1]


def wand(g, w, y0, y1, O=(), s0=0.0, s1=None, d=0.0, k=None):
    s1 = w.L if s1 is None else s1
    O = [o for o in O if not (lmlib.FLACH and getattr(o, 'flach', False))]
    (giebelwand(g, w, [(s0, y1), (s1, y1)], y0, O, d, B, **(k or A)) if O else g.rect(w, s0, s1, y0, y1, d, B, **(k or A)))


def gesims(g, P, y0, y1, aus, k=DU, closed=False):
    if lmlib.FLACH:
        streif(g, list(P) + ([P[0]] if closed else []), y0, y1 - .05, .07, k)
    else:
        sims(g, list(P), y0, y1, aus, closed=closed, k=k)


def fuss(g, *P, closed=False):
    """Sandsteinsockel mit Schräge und Ziegelrücksprung"""
    if lmlib.FLACH:
        streif(g, list(P) + ([P[0]] if closed else []), UK, SO, .08, dict(ash=0, age=.60))
    else:
        g.sweep(S, list(P), [(.13, UK), (.13, SO - .16), (0, SO)], closed=closed, caps=not closed, **SQ)


def kaff(g, *P, closed=False):
    """Kaffgesims über dem Erdgeschoss"""
    gesims(g, P, 4.14, 4.52, .13, closed=closed)


def gewaende(g, w, c, b, y0, ys, top=None, u=.30, tief=.36, n=3, d=0.0, glas=GL, rand=.13, stab=True, stein=0.0):
    """Bogenöffnung mit gestuftem Ziegelgewände (n Stufen, zusammen u breit und tief tief) und Rollschicht; top = Scheitel eines Spitzbogens, sonst Rundbogen.
    Liefert die Öffnung für die Wand und die lichte Öffnung"""
    i = spitz(c, b, y0, ys, top) if top else Op(c, b, y0, ys, 'arch', n=12 if b > .5 else 7)
    a = weiter(i, u)
    if lmlib.FLACH:
        if glas:
            s = i.ss()
            g.between(w, s, i.lo(s), i.hi(s), max(d, 0) + .05, glas, **NN)
        a.flach = True
        return a, i
    P = [(0, d)]
    for j in range(n):
        P += [(-u * j / n, d - tief * (j + 1) / n), (-u * (j + 1) / n, d - tief * (j + 1) / n)]
    P.append((-u, d - tief - .05))
    a.y0 -= .16                                              # Laibung bis unter die schräge Sohlbank
    V = a.contour(w.ds)
    a.y0 += .16
    g.sweep(R, V, P if not lmlib.GROB else [(0, d), (-u, d - tief), (-u, d - tief - .05)], w=w, plane='v', **RO)
    if not lmlib.GROB:
        K = [p for p in V if p[1] >= ys - 1e-6]
        if rand:
            g.sweep(R, K, [(rand, 0), (rand, .018), (0, .018), (0, 0)], w=w, plane='v', base=d, caps=True, **RO)
        if stab and u > .2 and b > .5:                                  # Rundstab in der äußersten Kehle
            gr, g.grp = g.grp, 'nah'
            g.tube(F, [punkt(w, p[0] + (.05 if p[0] < c else -.05), min(p[1], 1e9) - (.05 if p[1] > ys + .3 * b else 0), d - tief / n * .45) for p in V], .045, 4, **FO)
            g.grp = gr
    if stein and not lmlib.GROB:                             # schmaler Rahmen aus Sandstein vor dem Glas
        g.sweep(S, i.contour(w.ds), [(.01, d - tief), (.01, d - tief + .03), (-stein, d - tief + .03), (-stein, d - tief - .05)], w=w, plane='v', **HELL)
    if glas:
        scheibchen(g, w, i, d - tief - .04, glas)
    return a, i


def sohle(g, w, a, b, y, tief, d=0.0, vor=.10, h=.16, k=DU):
    """Sohlbank aus Sandstein: Schräge vom Glas bis vor die Wand"""
    if lmlib.FLACH:
        return
    P = lambda s, yy, e: punkt(w, s, yy, e)
    g.dach(S, [P(a, y - h, d + vor), P(b, y - h, d + vor), P(b, y + .01, d - tief), P(a, y + .01, d - tief)], **k)
    if not lmlib.GROB:
        g.box(w, a, b, y - h - .10, y - h, d, d + vor, S, faces='flrb', **k)
        for s, q in ((a, -1), (b, 1)):
            fuge(g, S, [P(s, y - h, d + vor), P(s, y - h, d), P(s, y - h + (vor / (vor + tief)) * h, d)], (w.t[0][0] * q, 0, w.t[0][1] * q), **k)


def masswerkfenster(g, w, c, b, y0, ys, top, bahnen, kreis, d=0.0, u=.30, haube=8.2, bank=True):
    """Hallenfenster: gestuftes Ziegelgewände, darin die Sandsteintafel mit Kleeblattbahnen [(Mitte, Breite, Kämpfer, Scheitel)] und Vierpass kreis (y, Halbmesser)"""
    a, i = gewaende(g, w, c, b, y0, ys, top, u, .30, 3, d, None)
    e = d - .30
    if lmlib.FLACH:
        s = i.ss()
        g.between(w, s, i.lo(s), i.hi(s), .04, S, **HELL)
        for m, q, y1, t in bahnen:
            o = Klee(c + m, q, y0 + .1, y1, t)
            s = o.ss()
            g.between(w, s, o.lo(s), o.hi(s), .08, GL, **NN)
        g.scheibe(w, c, kreis[0], [(kreis[1], .08), (0, .081)], 6, GL, **NN)
        return a
    O = [Klee(c + m, q, y0 + .06, y1, t) for m, q, y1, t in bahnen]
    y, r = kreis
    O.append(Vier(c, 2 * r, y - r, y + r) if not lmlib.GROB else Op(c, 2 * r, y - r, y + r, 'oval', n=8))
    s = i.ss()
    giebelwand(g, w, list(zip(s, i.hi(s) + .02)), y0, O, e, S, **HELL)
    if not lmlib.GROB:
        g.sweep(S, i.contour(w.ds), [(0, e), (-.02, e + .07), (-.10, e + .05), (-.12, e)], w=w, plane='v', **HELL)
    for o in O:
        g.sweep(S, o.contour(w.ds) + ([] if o.kind == 'oval' else [(o.a, o.y0)]), [(.05, e), (0, e - .05), (0, e - .17)] if not lmlib.GROB else [(0, e), (0, e - .17)], w=w, plane='v', closed=o.kind == 'oval', **HELL)
        scheibchen(g, w, o, e - .16, GL)
        if not lmlib.GROB:
            gr, g.grp = g.grp, 'nah'
            if o.kind == 'oval':
                for t in (45, 135):
                    x, z = r * .95 * math.cos(math.radians(t)), r * .95 * math.sin(math.radians(t))
                    g.tube(EI, [punkt(w, c - x, y - z, e - .13), punkt(w, c + x, y + z, e - .13)], .014, 3, ash=0, age=0)
            else:
                for j in range(1, 6):
                    yy = o.y0 + (o.y1 + .2 - o.y0) * j / 6
                    g.box(w, o.a, o.b, yy - .014, yy + .014, e - .16, e - .12, EI, faces='ft', **NN)
            g.grp = gr
    sohle(g, w, a.a, a.b, y0 + .02, .30, d, .06, .14)
    a.y0 = y0 - .14 * .30 / .36 + .02
    return a


def haubengesims(g, w, s0, s1, bogen_, y=8.2, k=DU):
    """Kaffsims in Höhe y, das um die Fensterbögen bogen_ = [(Mitte, halbe Breite, Kämpfer, Scheitel)] herumläuft"""
    P = [(s0, y)]
    for c, h, ys, top in bogen_:
        o = spitz(c, 2 * h, y, ys, top, 12)
        P += o.contour(w.ds)
    P.append((s1, y))
    if lmlib.FLACH:
        for (a, p), (b, q) in zip(P, P[1:]):
            if abs(p - q) < .01 and b - a > .6:
                g.rect(w, a, b, y - .10, y + .10, .07, S, **k)
        return
    g.sweep(S, P, [(.09, 0), (.05, .11), (-.05, .12), (-.09, .05), (-.10, 0)] if not lmlib.GROB else [(.09, 0), (0, .12), (-.10, 0)], w=w, plane='v', caps=True, **k)


# Maßwerkfries aus Formziegeln: eine Zelle in Einheiten der Zellenbreite (x) und Bandhöhe (y)
def _zelle(t, h):
    r = .33 * t / h
    f = lambda X: np.maximum(np.sqrt(np.maximum(0, .48 ** 2 - (X - .52) ** 2)), np.where(X < .46, .54 + np.sqrt(np.maximum(0, .46 ** 2 - X ** 2)), 0))
    xs = np.array([0, .075, .17, .25, .33, .5])
    X4, X3, Xo = np.minimum(1, (.5 - xs) / .33), np.minimum(1, xs / .33), np.minimum(1, xs / .17)
    v = np.where(X4 < 1, f(X4) * r, 0)
    d = np.where(X3 < 1, f(X3) * r, 0)
    n = np.where(Xo < 1, .20 * (1 - Xo), 0)
    lagen = [(.13 + d, .62 - v), (.62 + v, 1 - n)]            # darunter läuft ein glatter Streifen durch
    fl, la = [], []
    for i in range(5):
        for lo, hi in lagen:
            if hi[i] - lo[i] > 1e-6 or hi[i + 1] - lo[i + 1] > 1e-6:
                fl.append([(xs[i], lo[i]), (xs[i + 1], lo[i + 1]), (xs[i + 1], hi[i + 1]), (xs[i], hi[i])])
        for c in (.13 + d, .62 + v, 1 - n):                 # obere Laibungen, von unten sichtbar
            if abs(c[i] - c[i + 1]) > 1e-6 and (c is not (1 - n)):
                la.append([(xs[i], c[i]), (xs[i + 1], c[i + 1])])
    fl += [[(1 - x, y) for x, y in q[::-1]] for q in fl]
    la += [[(1 - x, y) for x, y in q[::-1]] for q in la]
    return np.array(fl), np.array(la)


def fries(g, w, s0, s1, y0, y1, d=0.0):
    """Maßwerkfries zwischen zwei Gesimsen: zwei versetzte Reihen von Vier- und Dreipässen vor dunkler Rücklage"""
    if s1 - s0 < .25:
        g.rect(w, s0, s1, y0, y1, d, B, **A)
        return
    h = y1 - y0
    n = max(1, int(round((s1 - s0) / (h * .83))))
    t = (s1 - s0) / n
    if lmlib.GROB:
        g.rect(w, s0, s1, y0, y1, d, B, ash=0, age=.62)
        if not lmlib.FLACH:
            for i in range(n):
                s = s0 + (i + .5) * t
                g.poly(F, [punkt(w, s + a * t, y0 + h * b, d + .012) for a, b in ((-.3, .62), (0, .36), (.3, .62), (0, .88))], n=(w.n[0][0], 0, w.n[0][1]), ash=0, age=.98)
        return
    g.rect(w, s0, s1, y0, y1, d - .09, B, **BD)
    fuge(g, B, [punkt(w, s0, y1, d - .09), punkt(w, s1, y1, d - .09), punkt(w, s1, y1, d), punkt(w, s0, y1, d)], (0, -1, 0), **BD)
    fl, la = _zelle(t, h)
    gr, g.grp = g.grp, 'nah'
    g.rect(w, s0, s1, y0, y0 + .13 * h, d, F, **FO)
    X = s0 + (np.arange(n)[:, None, None] + fl[None, ..., 0]) * t
    Y = np.broadcast_to(y0 + fl[None, ..., 1] * h, X.shape)
    V, N = w.map(X.ravel(), Y.ravel(), np.full(X.size, d), np.tile([0, 0, 1.0], (X.size, 1)))
    q = np.arange(X.size // 4)[:, None] * 4
    g.add(F, V, N, np.stack([X.ravel(), Y.ravel()], 1), np.concatenate([q + [0, 1, 2], q + [0, 2, 3]]), **FO)
    X = s0 + (np.arange(n)[:, None, None] + la[None, ..., 0]) * t
    Y = np.broadcast_to(y0 + la[None, ..., 1] * h, X.shape)
    m = X.shape[0] * X.shape[1]
    X, Y = X.reshape(m, 2), Y.reshape(m, 2)
    XX, YY = np.concatenate([X, X[:, ::-1]], 1), np.concatenate([Y, Y[:, ::-1]], 1)
    D = np.tile([d, d, d - .09, d - .09], (m, 1))
    dx, dy = X[:, 1] - X[:, 0], Y[:, 1] - Y[:, 0]
    l = np.hypot(dx, dy)
    NL = np.repeat(np.stack([dy / l, -dx / l, np.zeros(m)], 1), 4, 0)
    V, N = w.map(XX.ravel(), YY.ravel(), D.ravel(), NL)
    q = np.arange(m)[:, None] * 4
    g.add(F, V, N, np.stack([XX.ravel(), YY.ravel()], 1), np.concatenate([q + [0, 1, 2], q + [0, 2, 3]]), ash=0, age=.55)
    g.grp = gr


def hinterpfeiler(g, w, s):
    """flacher Schaft an der Turmecke zur Halle"""
    if lmlib.FLACH:
        g.box(w, s - .35, s + .35, 8.0, 15.2, 0, .28, B, faces='flr', **A)
        prisma(g, w, s, .37, .32, 15.15, .35, .0, 16.0, S, **DU)
        return
    g.sweep(B, [(s - .35, 0), (s - .35, .28), (s + .35, .28), (s + .35, 0)], [(0, 7.9), (0, 15.16)], w=w, **A)
    sims(g, [(s - .35, 0), (s - .35, .28), (s + .35, .28), (s + .35, 0)], 15.10, 15.32, .06, w=w)
    schraege(g, w, s, .35, 15.28, .28, 16.0, .0, 2)


def schraege(g, w, s, h, ya, p, yb, q, n):
    """Wasserschlag aus n überlappenden Platten zwischen den Wangen eines Pfeilers, Vorsprung p unten und q oben"""
    n = n if not lmlib.GROB else 1
    f = lambda t: p + (q - p) * t
    y_ = lambda t: ya + (yb - ya) * t
    for i in range(n):
        u, v = i / n, (i + 1) / n
        o = .03 if i else 0
        prisma(g, w, s, h + .012, f(u) + .02 + o, y_(u) - (.04 if o else 0), h + .012, f(v) + .02, y_(v), S, **DU)


def pfeiler(g, w, s, b, p0, p1, p2, p3=0.0, kopf=(9.92, 10.90), hell=True, y0=UK, podest=False):
    """Strebepfeiler: Sockel und Erdgeschoss mit Vorsprung p0, darüber p1 bis zum Kaffsims, p2 bis zum Giebelkopf; p3 = Schaft über dem Kopf (Turm).
    p1 = p2: glatter Pfeiler ohne Absätze; podest = Standplatz einer Figur statt des unteren Wasserschlags"""
    h = b / 2
    U = lambda e, q: [(s - e, 0), (s - e, q), (s + e, q), (s + e, 0)]
    P = lambda a, y, d: punkt(w, a, y, d)

    def rund(p, ya, yb, aus):                                # Gesims um den Pfeiler
        if lmlib.FLACH:
            g.box(w, s - h - .06, s + h + .06, ya, yb, 0, p + .06, S, faces='flr', **DU)
        else:
            sims(g, U(h, p), ya, yb, aus, w=w)
    if p0:
        if y0 < 0:
            g.sweep(S, U(h, p0), [(.13, UK), (.13, SO - .16), (0, SO)] if not lmlib.FLACH else [(.06, UK), (.06, SO)], w=w, **(SQ if not lmlib.FLACH else dict(ash=0, age=.60)))
        g.sweep(B, U(h, p0), [(0, UK if lmlib.FLACH else y0 if y0 > 0 else SO - .05), (0, 5.30 if podest else 4.24)], w=w, **A)
        rund(p0, 4.14, 4.52, .12)
        if podest:
            rund(p0, 5.18, 5.46, .11)
            g.poly(S, [P(s - h, 5.45, 0), P(s + h, 5.45, 0), P(s + h, 5.45, p0), P(s - h, 5.45, p0)], n=(0, 1, 0), **DU)
            if not lmlib.GROB:
                g.box(w, s - h - .01, s + h + .01, 4.50, 5.20, p0 - .34, p0 + .01, S, faces='flr', ash=0, age=.62)
        else:
            schraege(g, w, s, h, 4.42, p0, 5.36, p1, 4)
        ya = 5.2
    else:
        ya = y0
    if hell and not lmlib.GROB:
        g.sweep(S, U(h, p1), [(.0, 5.56), (.015, 5.57), (.015, 5.82), (0, 5.83)], w=w, **HELL)
    if p1 > p2:
        g.sweep(B, U(h, p1), [(0, ya), (0, 8.32)], w=w, **A)
        schraege(g, w, s, h, 8.42, p1, 8.94, p2, 2)
        ya = 8.8
    rund(p1, 8.24, 8.50, .10)
    yt, yg = kopf
    f = h + .035
    e = kappenmitte(h, f, yt, yg, .12)
    m = kappenmitte(0, f, yt, yg, .12)
    g.sweep(B, U(h, p2), [(0, ya), (0, e)], w=w, **A)
    fuge(g, B, [P(s - h, e, p2), P(s + h, e, p2), P(s, m, p2)], (w.n[0][0], 0, w.n[0][1]), **A)
    kappe(g, w.xz(s, max(0, p3 - .04) - .02), w.xz(s, p2 + .06), f, yt, yg, .12, S, DU)
    if not lmlib.GROB:
        g.box(w, s - .17, s + .20, yg - .20, yg + .05, p3, p3 + .012, S, faces='flrt', **HELL)                  # helles Werkstück hinter der Spitze
        for q in (-1, 1):                                    # helle Fußstücke unter den Schrägen
            fuge(g, S, [P(s + q * (h - .02), e - .04, p2 + .008), P(s + q * (h - .15), e - .04, p2 + .008), P(s + q * (h - .15), e + .20, p2 + .008)], (w.n[0][0], 0, w.n[0][1]), **HELL)
    if p3:
        g.sweep(B, U(h, p3), [(0, yt - .1), (0, 15.16)], w=w, **A)
        if lmlib.FLACH:
            prisma(g, w, s, h + .05, p3 + .05, 15.1, h, .0, 16.45, S, **DU)
            return
        for q in (-1, 1):                                    # Traufplatte läuft am Schaft entlang bis zur Turmwand
            g.dach(S, [P(s + q * f, yt, 0), P(s + q * f, yt, p3), P(s + q * (h - .02), yt + .16, p3), P(s + q * (h - .02), yt + .16, 0)], **DU)
            fuge(g, S, [P(s + q * f, yt, 0), P(s + q * f, yt, p3), P(s + q * f, yt - .10, p3), P(s + q * f, yt - .10, 0)], (w.t[0][0] * q, 0, w.t[0][1] * q), **DU)
            fuge(g, S, [P(s + q * f, yt - .10, 0), P(s + q * f, yt - .10, p3), P(s + q * (h - .02), yt - .10, p3), P(s + q * (h - .02), yt - .10, 0)], (0, -1, 0), **DU)
        rund(p3, 15.10, 15.36, .08)
        schraege(g, w, s, h, 15.30, p3, 16.42, .0, 3)


def eckpfeiler(g, p, n, *a, ein=.12, **k):
    """Strebepfeiler an der Mauerecke p in Richtung n, Ansatz um ein hinter p"""
    n = np.array(n, float) / math.hypot(*n)
    t = np.array([-n[1], n[0]])
    w = W_(tuple(p - t * .6 - n * ein), tuple(p + t * .6 - n * ein))
    if w.n[0] @ n < 0:
        w = W_(tuple(p + t * .6 - n * ein), tuple(p - t * .6 - n * ein))
    pfeiler(g, w, .6, *a, **k)


# ---------------------------------------------------------------- Turm
def turmseiten():
    return seiten([(TX - TH, ZA + TH), (TX + TH, ZA + TH), (TX + TH, ZA - TH), (TX - TH, ZA - TH)])


def turm(g):
    """Schaft bis zum Gurt unter den Glocken; Seiten in der Reihenfolge Süd, Ost, Nord, West"""
    for i, w in enumerate(turmseiten()):
        m = w.L / 2
        if i == 3:
            wand(g, w, 11.0, 16.8)
            continue
        O = []
        for v in (-.93, 0, .93):                             # drei schmale Rundbogenfenster
            a, _ = gewaende(g, w, m + v, .34, 12.86, 15.08, None, .17, .28, 2, rand=.11, stab=False)
            O.append(a)
            if not lmlib.GROB:
                block(g, w, a.a - .02, a.b + .02, 12.74, 12.90, -.28, .05, S, **HELL)
        if i == 1:
            O.append(rosenfeld(g, w, m))
        wand(g, w, UK if i != 1 else 4.3, 16.8, O)
        e = PF - .46
        if i == 1:                                           # schmale Streifen neben dem Portalvorbau
            for a, b in ((0, TH - PB + .02), (TH + PB - .02, 2 * TH)):
                g.rect(w, a, b, UK, 4.32, 0, B, **A)
                fuss(g, w.xz(a), w.xz(b))
        if i != 1:
            gesims(g, [w.xz(m - 1.62), w.xz(m + 1.62)], 12.56, 12.78, .10, SAND)
            kaff(g, w.xz(m - e), w.xz(m + e))
        for a, b in ((m - e, m + e),):
            gesims(g, [w.xz(a), w.xz(b)], 10.82, 11.02, .08, SAND)
            fries(g, W_(w.xz(a, .012), w.xz(b, .012)), 0, b - a, 11.02, 11.44)
            gesims(g, [w.xz(a), w.xz(b)], 11.42, 11.74, .16)
        for q in (-1, 1):
            if i == 1:
                pfeiler(g, w, m + q * PF, .92, 0, 1.0, .70, .50, hell=False, y0=4.4)
            elif w.xz(m + q * PF)[0] < TX:                   # hinten nur ein Schaft über dem Dach des Treppenhauses
                hinterpfeiler(g, w, m + q * PF)
            else:
                pfeiler(g, w, m + q * PF, .92, 1.32, 1.0, .70, .50, hell=False, podest=True)
        if not lmlib.GROB:                                   # Unterband um die Pfeilerschäfte und die Turmecke
            for q in (-1, 1):
                a, b = m + q * PF - .46, m + q * PF + .46
                g.sweep(S, [w.xz(a, .0), w.xz(a, .5), w.xz(b, .5), w.xz(b, 0)], [(0, 10.96), (.06, 11.0), (.06, 11.08), (0, 11.12)], caps=True, **SAND)
    if not lmlib.GROB:
        for i, (w, v) in enumerate(zip(turmseiten(), turmseiten()[1:] + turmseiten()[:1])):
            if i > 1:
                continue
            for ya, yb, t in ((8.26, 8.50, .10), (10.96, 11.14, .06), (11.42, 11.76, .15)):
                sims(g, [w.xz(w.L - .20), w.xz(w.L), v.xz(.20)], ya, yb, t)
    relief(g, turmseiten()[1])


def rosenfeld(g, w, m):
    """Spitzbogenblende der Turmfront mit Vierpassrose und zwei Blendnischen; liefert die Öffnung"""
    H, t, y, R0 = 1.32, .14, 8.84, 1.03
    o = spitz(m, 2 * H, 4.3, 8.57, 10.62, 20)
    v = W_(w.xz(0, -t), w.xz(w.L, -t))
    if lmlib.FLACH:
        g.scheibe(w, m, y, [(R0 + .02, .05), (0, .051)], 14, S, **HELL)
        for a in range(4):
            g.scheibe(w, m + .50 * math.cos(a * math.pi / 2), y + .50 * math.sin(a * math.pi / 2), [(.42, .09), (0, .091)], 6, GL, **NN)
        o.flach = True
        return o
    V = o.contour(w.ds)
    g.sweep(R, V, [(0, 0), (0, -.07), (-.07, -.07), (-.07, -t)], w=w, plane='v', **RO)
    if not lmlib.GROB:
        g.sweep(R, [p for p in V if p[1] >= 8.56], [(.15, 0), (.15, .02), (0, .02), (0, 0)], w=w, plane='v', caps=True, **RO)
    r = Op(m, 2 * R0 + .44, y - R0 - .22, y + R0 + .22, 'oval', n=32)
    g.sweep(R, r.contour(), [(0, 0), (0, -.08), (-.11, -.08), (-.11, -.16), (-.22, -.16), (-.22, -.34)] if not lmlib.GROB else [(0, 0), (-.22, -.16), (-.22, -.34)], w=v, plane='v', closed=True, **RO)
    passring(g, v, m, y, R0, 4, -.24, .12, k=HELL)
    if not lmlib.GROB:
        g.sweep(R, r.contour(), [(.12, 0), (.12, .02), (0, .02), (0, 0)], w=v, plane='v', closed=True, **RO)
        gr, g.grp = g.grp, 'nah'
        for a in (22.5, 67.5, 112.5, 157.5):
            x, z = .66 * math.cos(math.radians(a)), .66 * math.sin(math.radians(a))
            g.tube(EI, [punkt(v, m - x, y - z, -.30), punkt(v, m + x, y + z, -.30)], .014, 3, **NN)
        g.grp = gr
    g.scheibe(v, m, y, [(R0 + .02, -.33), (0, -.331)], 20, GL, **NN)
    N = []
    for q in (-1, 1):
        n = Op(m + q * .71, .84, 4.3, 7.09, 'arch', n=12)
        g.sweep(R, n.contour(), [(0, 0), (0, -.14)], w=v, plane='v', **RO)
        s = n.ss()
        g.between(v, s, n.lo(s), n.hi(s), -.14, B, **BD)
        if not lmlib.GROB:
            g.sweep(R, [p for p in n.contour() if p[1] >= 7.08], [(.13, 0), (.13, .02), (0, .02), (0, 0)], w=v, plane='v', caps=True, **RO)
        N.append(n)
    s = o.ss()
    giebelwand(g, v, list(zip(s, o.hi(s) + .02)), 4.3, [r] + N, 0, B, **A)
    for q in (-1, 1):                                        # Kaffsims neben der Blende
        a, b = sorted((m + q * (H + .06), m + q * (PF - .46)))
        gesims(g, [w.xz(a), w.xz(b)], 8.26, 8.50, .10)
    return o


def buckel(g, w, s, y, rx, ry, h, d=0.0, k=SAND):
    """flacher eiförmiger Reliefkörper"""
    g.scheibe(w, s, y, [(1, d), (.88, d + h * .5), (.55, d + h * .86), (0, d + h)], 10, S, sq=(rx, ry), **k)


def relief(g, w):
    """Tafel mit dem geflügelten Markuslöwen zwischen zwei Rankenfeldern"""
    m = w.L / 2
    y0, y1 = 11.74, 12.52
    if lmlib.FLACH:
        g.rect(w, m - 1.15, m + 1.15, y0, y1, .07, S, **HELL)
        return
    block(g, w, m - 1.30, m + 1.30, y1, y1 + .12, -.05, .20, S, **DU)
    g.dach(S, [punkt(w, m - 1.30, y1 + .12, .20), punkt(w, m + 1.30, y1 + .12, .20), punkt(w, m + 1.30, y1 + .24, 0), punkt(w, m - 1.30, y1 + .24, 0)], **SAND)
    for q in (-1, 1):
        a, b = sorted((m + q * .62, m + q * 1.15))
        g.box(w, a, b, y0, y1, 0, .11, S, faces='flr', **HELL)
        if not lmlib.GROB:
            gr, g.grp = g.grp, 'nah'
            c = (a + b) / 2
            o = spitz(c, .36, y0 + .08, y1 - .24, y1 - .07, 8)
            g.sweep(S, o.contour() + [(o.a, o.y0)], [(.03, .11), (.03, .14), (0, .14), (0, .11)], w=w, plane='v', **SAND)
            for j in range(4):
                for e in (-1, 1):
                    buckel(g, w, c + e * .075, y0 + .15 + j * .125, .055, .05, .04, .11, SAND)
            g.grp = gr
    g.rect(w, m - .62, m + .62, y0, y1, .02, S, ash=0, age=.98)
    k = dict(ash=0, age=.30)
    for s, y, rx, ry, h in ((.17, .27, .30, .13, .13), (-.18, .33, .15, .17, .16), (-.24, .55, .13, .13, .17), (-.33, .52, .07, .06, .20), (.38, .20, .15, .13, .15), (-.22, .10, .22, .045, .13), (.28, .06, .25, .045, .13)):
        buckel(g, w, m + s, y0 + y, rx, ry, h, .02, k)
    if not lmlib.GROB:
        gr, g.grp = g.grp, 'nah'
        for j in range(5):                                   # Schwinge
            a = math.radians(12 + 17 * j)
            P = [(m - .06 + .02 * j, y0 + .36), (m - .06 + .55 * math.cos(a), y0 + .36 + .38 * math.sin(a)), (m - .06 + .50 * math.cos(a + .24), y0 + .36 + .34 * math.sin(a + .24))]
            flaeche(g, w, P, .10 + .012 * j, S, **k)
        g.tube(S, [punkt(w, m + a, y0 + b, .08) for a, b in ((.48, .24), (.56, .34), (.52, .46), (.58, .54))], .025, 5, **k)
        block(g, w, m - .50, m - .30, y0 + .12, y0 + .30, .02, .12, S, **k)       # Buch
        g.grp = gr


class Drei(Op):
    """Blende aus einem großen und zwei seitlichen kleineren Bögen über der Uhr"""

    def __init__(self, c, y0):
        super().__init__(c, 3.30, y0, 23.47, 'arch', n=24)
        self.top = 24.13 + .93

    def ss(self, ds=1e9):
        x = np.array([0, .04, .12, .28, .48, .72, .84]) if not lmlib.GROB else np.array([0, .12, .48, .84])
        a = np.linspace(-.8, 0, 7 if not lmlib.GROB else 4)
        x = np.concatenate([x - 1.65, a])
        return self.c + np.concatenate([x, -x[::-1][1:]])

    def hi(self, s):
        x = np.abs(np.asarray(s, float) - self.c)
        a = 23.47 + np.sqrt(np.maximum(0, .81 ** 2 - (x - .84) ** 2))
        return np.maximum(a, 24.13 + np.sqrt(np.maximum(0, .93 ** 2 - x ** 2)) * (x < .93))


def glocken(g):
    """Glockengeschoss mit Ecklisenen, je zwei Schallöffnungen, darüber die Uhrgiebel"""
    W = turmseiten()
    P = [w.xz(0) for w in W]
    gesims(g, P, 16.58, 16.84, .12, closed=True)
    e, f, L = .06, .12, 1.72                                 # Rücksprung über den Lisenenkappen, Rücksprung des Felds, halbe Feldbreite
    Q = quadrat(TX, ZA, TH - e)
    for i, w in enumerate(W):
        m = w.L / 2
        O = []
        for q in (-1, 1):
            a, o = gewaende(g, w, m + q * .89, .86, 17.44, 21.57, None, .26, .42, 3, -f, TU, rand=.14)
            O.append(a)
            if lmlib.FLACH:
                continue
            o.top = 22.0
            if lmlib.GROB:
                s = o.ss()
                g.between(w, s, np.maximum(o.lo(s), 21.25), o.hi(s), -f - .30, 'LadenBraun', ash=0, age=.2)
            else:
                lamellen(g, w, Op(o.c, o.w, o.y0, 21.30), f + .40, 'LadenBraun', .17)
                s = o.ss()
                g.between(w, s, np.full_like(s, 21.28), o.hi(s), -f - .30, 'LadenBraun', ash=0, age=.2)
        if lmlib.FLACH:
            g.rect(w, 0, w.L, 16.75, 22.6, 0, B, **A)
            for q in (-1, 1):
                g.rect(w, *sorted((m + q * L, m + q * TH)), 20.98, 21.45, .07, S, **DU)
        else:
            wand(g, w, 17.36, 22.50, O, m - L, m + L, -f)
            for q in (-1, 1):
                a, b = sorted((m + q * L, m + q * TH))
                g.rect(w, a, b, 16.75, 21.1, 0, B, **A)
                a, b = sorted((m + q * L, m + q * (TH - e)))
                g.rect(w, a, b, 21.0, 22.55, -e, B, **A)
                s = m + q * L                                # Stufe zwischen Lisene und Feld
                v = [(s, 0), (s, -f)] if q < 0 else [(s, -f), (s, 0)]
                g.sweep(F, v, [(0, 17.0), (0, 21.6)], w=w, **FO)
                g.sweep(F, [(p, max(-f, min(-e, d))) for p, d in v], [(0, 21.0), (0, 22.5)], w=w, **FO)
            for j in range(4 if not lmlib.GROB else 2):      # Sandsteinstufen unter den Schallöffnungen
                n = 4 if not lmlib.GROB else 2
                h = .60 / n
                block(g, w, m - 1.92 + .10 * j * 4 / n, m + 1.92 - .10 * j * 4 / n, 16.80 + h * j, 16.80 + h * (j + 1), -f - .35, .10 - .055 * j * 4 / n, S, **(DU if j % 2 == 0 else HELL))
        # Uhrgeschoss und Giebel
        z = [(e, 23.30), (m - 2.36, 23.30), (m - 2.34, TG - TN * 2.34 - .06), (m, TG - .06), (m + 2.34, TG - TN * 2.34 - .06), (m + 2.36, 23.30), (w.L - e, 23.30)]
        o = Drei(m, 23.24)
        O = [o]
        if lmlib.FLACH:
            o.flach = True
        else:
            g.sweep(R, o.contour() + [(o.a, o.y0)], [(0, -e), (0, -e - .07), (-.05, -e - .07), (-.05, -e - .16)] if not lmlib.GROB else [(0, -e), (-.03, -e - .16)], w=w, plane='v', **RO)
            s = o.ss()
            g.between(w, s, o.lo(s), o.hi(s), -e - .15, B, **A)
            if not lmlib.GROB:
                g.sweep(R, o.contour()[1:-1], [(.13, 0), (.13, .02), (0, .02), (0, 0)], w=w, plane='v', base=-e, caps=True, **RO)
                for j in range(5):
                    n = Klee(m + (j - 2) * .60, .27, 22.70, 22.95, 23.16)
                    g.sweep(F, n.contour() + [(n.a, n.y0)], [(0, -e), (0, -e - .14)], w=w, plane='v', ash=0, age=.5)
                    s = n.ss()
                    g.between(w, s, n.lo(s), n.hi(s), -e - .14, B, ash=0, age=.98)
                    O.append(n)
        giebelwand(g, w, z, 22.45, O, -e if not lmlib.FLACH else 0, B, **A)
        uhr(g, W_(w.xz(0, -e - .12 if not lmlib.FLACH else .06), w.xz(w.L, -e - .12 if not lmlib.FLACH else .06)), m, 24.10, .68, F, ziffern='roemisch', rand=False)
        # Abdeckung mit eingebundenen Ecksteinen
        K = [(m - 2.40, TG - TN * 2.40), (m, TG), (m + 2.40, TG - TN * 2.40)]
        g.sweep(S, K, [(-.02, -.58), (.03, -.58), (.03, .07), (-.16, .07), (-.24, .02), (-.24, -e)] if not lmlib.GROB else [(.03, -.58), (.03, .07), (-.22, .07), (-.22, -e)], w=w, plane='v', caps=True, **HELL)
        if not lmlib.FLACH:
            n = -w.n[0]
            for q in (-1, 1):                                # Rückseite über dem Helmansatz
                fuge(g, S, [punkt(w, s, y, -.57) for s, y in ((m, TG), (m + q * 1.45, TG - TN * 1.45), (m + q * 1.45, TG - TN * 1.45 - 1.6), (m, TG - 2.6))], (n[0], 0, n[1]), **SAND)
        if not lmlib.GROB:
            gr, g.grp = g.grp, 'nah'
            c, si = 1 / math.hypot(1, TN), TN / math.hypot(1, TN)
            for q in (-1, 1):
                for j in range(4):
                    y = 24.35 + j * .98
                    s = (TG - y) / TN - .24 / si
                    l = .24 if j % 2 else .30
                    P_ = [(m + q * (s + .04), y - .19), (m + q * (s - l), y - .19), (m + q * (s - l), y + .19), (m + q * (s + .04 - .38 / TN), y + .19)]
                    flaeche(g, w, P_, -e + .014, S, **HELL)
            g.grp = gr
        c = w.xz(m, -.24)
        g.lathe(S, c, [(.20, TG - .28), (.17, TG + .06), (.13, TG + .30)], 6, **HELL)
        if i == 3:
            g.lathe(S, c, [(.13, TG + .29), (.17, TG + .34), (0, TG + .42)], 6, **DU)
        else:
            kreuzblume(g, c, TG + .26, .82, .26, S, **DU)
        # Traufecke
        v = W[(i + 1) % 4]
        X = [w.xz(m + 2.26), w.xz(w.L), v.xz(m - 2.26)]
        g.sweep(S, X, [(-e - .02, 23.08), (.03, 23.12), (.07, 23.22), (.15, 23.32), (.16, 23.42), (.0, 23.50)] if not lmlib.GROB else [(-e, 23.08), (.16, 23.36), (.0, 23.50)], caps=True, **DU)
        if not lmlib.GROB:
            g.sweep(ZI, X, [(.12, 23.41), (.24, 23.43), (.27, 23.54), (.05, 23.57)], caps=True, **NN)
            gr, g.grp = g.grp, 'nah'
            o_ = np.array([w.n[0][0] + v.n[0][0], w.n[0][1] + v.n[0][1]]) / math.sqrt(2)
            K_ = np.array(w.xz(w.L))
            p = lambda r, y: (K_[0] + o_[0] * r, y, K_[1] + o_[1] * r)
            g.tube(ZI, [p(.2, 23.50), p(.75, 23.45), p(1.20, 23.40), p(1.21, 23.40)], [.08, .07, .055, .002], 6, **NN)
            g.tube(EI, [p(1.02, 23.35), p(.45, 23.04), p(.02, 22.70)], .022, 4, **NN)
            g.grp = gr
    gesims(g, Q if not lmlib.FLACH else P, 22.50, 22.64, .07, closed=True)
    if not lmlib.FLACH:                                      # gestufte Kappen der Ecklisenen
        for i, w in enumerate(W):
            v = W[(i + 1) % 4]
            X = [w.xz(TH + L - .08), w.xz(w.L), v.xz(TH - L + .08)]
            g.sweep(S, X, [(-.12, 20.98), (.03, 21.0), (.13, 21.07), (.13, 21.18), (.05, 21.19), (.05, 21.32), (-.0, 21.33), (-.0, 21.46), (-e - .05, 21.47)] if not lmlib.GROB else [(-.12, 20.98), (.13, 21.07), (.13, 21.18), (-e - .05, 21.47)], caps=True, **DU)


def helmflaechen(g):
    """vierseitiger Schieferhelm mit Knick, hinter jedem Uhrgiebel ein kleines Satteldach"""
    H = [(3.27, 23.52), (2.62, 25.35), (2.36, 26.45), (2.0, 28.0), (.30, 43.98)]
    p = lambda q, s, h, y: (TX + q[0] * h + q[1] * s, y, ZA + q[1] * h - q[0] * s)
    rand = lambda y: max(0, (TG - y) / TN - .10)             # Innenkante hinter der Giebelabdeckung
    for q in ((0, 1), (1, 0), (0, -1), (-1, 0)):
        for (h0, y0), (h1, y1) in zip(H[:-1], H[1:]):
            if y0 < 26.4:
                for o in (-1, 1):
                    g.dach(T, [p(q, o * rand(y0), h0, y0), p(q, o * h0, h0, y0), p(q, o * h1, h1, y1), p(q, o * rand(y1), h1, y1)], **TK)
                    if y0 < 24 and not lmlib.FLACH:          # Wange zwischen Helmschräge und Giebelabdeckung
                        fuge(g, T, [p(q, o * rand(y0), h0, y0), p(q, o * rand(y1), h1, y1), p(q, o * rand(y1), 2.3, y1), p(q, o * rand(y0), 2.3, y0)], (-q[1] * o, 0, q[0] * o), **TK)
            else:
                g.dach(T, [p(q, -h0, h0, y0), p(q, h0, h0, y0), p(q, h1, h1, y1), p(q, -h1, h1, y1)], **TK)
        if not lmlib.FLACH:                                  # Satteldach
            for o in (-1, 1):
                g.dach(T, [p(q, 0, 2.52, 27.02), p(q, o * 1.35, 2.52, 27.02 - TN * 1.35), p(q, o * 1.35, 1.9, 27.02 - TN * 1.35), p(q, 0, 1.9, 27.02)], **TK)
            if not lmlib.GROB:
                g.tube(ZI, [p(q, 0, 2.50, 27.04), p(q, 0, 2.15, 27.04)], .035, 4, **NN)


def helm(g):
    """Schieferhelm mit Zinkspitze, Kugel und Kreuz"""
    helmflaechen(g)
    p = lambda q, s, h, y: (TX + q[0] * h + q[1] * s, y, ZA + q[1] * h - q[0] * s)
    c = (TX, ZA)
    if lmlib.GROB:
        fernprofil(g, ZI, c, [(.40, 43.7), (.12, 45.6), (.09, 46.85)], 4, **NN)
    else:
        for (h0, y0), (h1, y1) in zip(((.38, 43.80), (.34, 44.12), (.20, 45.0), (.11, 46.0)), ((.34, 44.12), (.20, 45.0), (.11, 46.0), (.075, 46.4))):
            for q in ((0, 1), (1, 0), (0, -1), (-1, 0)):
                g.dach(ZI, [p(q, -h0, h0, y0), p(q, h0, h0, y0), p(q, h1, h1, y1), p(q, -h1, h1, y1)], **NN)
        g.lathe(ZI, c, [(.07, 46.35), (.15, 46.42), (.15, 46.50), (.07, 46.58), (.06, 46.90)], 8, **NN)
    kugel(g, c, 47.20, .37, 'Gold', 12)
    kopfkreuz(g, c, 47.5, 50.5, .62)


def kopfkreuz(g, c, y0, y1, a, mat=EI, r=.035, fahne=False):
    """schmiedeeisernes Kreuz mit Ring und Lilienenden, Arme in z-Richtung"""
    yk = y0 + (y1 - y0) * .68
    P = lambda s, y: (c[0], y, c[1] + s)
    k = dict(ash=0, age=0)
    if lmlib.GROB:
        for w in (W_((c[0], c[1] + .06), (c[0], c[1] - .06)), W_((c[0] - .06, c[1]), (c[0] + .06, c[1]))):
            for v in (w, W_(w.xz(w.L), w.xz(0))):
                g.rect(v, 0, v.L, y0, y1, 0, mat, **k)
        for v in (W_((c[0], c[1] + a), (c[0], c[1] - a)), W_((c[0], c[1] - a), (c[0], c[1] + a))):
            g.rect(v, 0, v.L, yk - .05, yk + .05, 0, mat, **k)
        return
    g.tube(mat, [P(0, y0 - .1), P(0, y1), P(0, y1 + .01)], [r * 1.2, r * .8, .002], 5, **k)
    g.tube(mat, [P(-a - .01, yk), P(-a, yk), P(a, yk), P(a + .01, yk)], [.002, r * .8, r * .8, .002], 5, **k)
    g.tube(mat, [P(.52 * a * math.cos(t), yk + .52 * a * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 17)], r * .6, 4, **k)
    gr, g.grp = g.grp, 'nah'
    for s, t in ((1, 0), (-1, 0), (0, 1)):
        for e in (-1, 1):
            Q = [(.62, 0), (.76, .13 * e), (.88, .20 * e), (.97, .12 * e)]
            g.tube(mat, [P((s * u + t * v) * a, yk + (t * u * (y1 - yk) / a + s * s * v) * a) for u, v in Q], [r * .5, r * .6, r * .6, r * .3], 3, **k)
    for y in (y0 + .25 * (y1 - y0),):
        g.lathe(mat, c, [(0, y - .10), (.09, y), (0, y + .10)], 6, **k)
    if fahne:
        for w in (W_((c[0], c[1] + .02), (c[0], c[1] + .55)), W_((c[0], c[1] + .55), (c[0], c[1] + .02))):
            g.rect(w, 0, w.L, y0 + .62, y0 + .86, .002, mat, **k)
    g.grp = gr


# ---------------------------------------------------------------- Portal
def saeulchen(g, c, y0, y1, r, k=HELL):
    """Säule mit rötlichem Schaft, attischem Fuß und Blattkapitell"""
    if lmlib.FLACH:
        return
    n = 10 if not lmlib.GROB else 5
    f, h = r * 2.6, r * 2.9
    g.lathe(S, c, [(r * 1.9, y0), (r * 1.9, y0 + f * .35), (r * 1.55, y0 + f * .5), (r * 1.45, y0 + f * .8), (r, y0 + f)], n, **dict(ash=0, age=.40))
    g.lathe('SaeuleGarnison', c, [(r, y0 + f), (r * .95, y1 - h)], n, ash=0, age=.35)
    g.lathe(S, c, [(r * 1.15, y1 - h), (r * 1.2, y1 - h * .92), (r * 1.05, y1 - h * .85), (r * 1.35, y1 - h * .40), (r * 1.95, y1 - h * .16), (r * 1.95, y1)], n, **k)
    if not lmlib.GROB:
        gr, g.grp = g.grp, 'nah'
        for i in range(8):
            a = i * math.pi / 4
            krabbe(g, (c[0] + r * 1.5 * math.cos(a), c[1] + r * 1.5 * math.sin(a)), y1 - h * (.34 if i % 2 else .52), r * .30, S, **k)
        g.grp = gr


def portal(g):
    """Portalvorbau: gestuftes Rundbogenportal mit sechs Säulen, Wimperg mit Christusmosaik, dahinter ein Satteldach"""
    w = W_((PX, ZA + PB), (PX, ZA - PB))
    m, tt = PB, PX - TX - TH                                 # Tiefe bis zur Turmwand
    spg = lambda P: [(2 * m - s, d) for s, d in P[::-1]]     # rechte Hälfte
    PL = [(0, -tt), (0, 0), (m - 1.46, 0), (m - 1.46, -.45), (m - 1.06, -1.56)]
    PJ = [(0, -tt), (0, 0), (m - 1.92, 0), (m - 1.92, -.42), (m - 1.62, -.42), (m - 1.62, -.82), (m - 1.39, -.82), (m - 1.39, -1.17), (m - 1.10, -1.17), (m - 1.07, -1.56)]
    k3 = 3.30
    BF = [(0, 4.24), (m - 1.78, 4.24), (m - 1.76, 4.28), (m, 7.20), (m + 1.76, 4.28), (m + 1.78, 4.24), (2 * m, 4.24)]
    o = Op(m, 3.0, k3 - .05, k3, 'arch', n=28)
    if lmlib.FLACH:
        for L in ([(0, -tt), (0, 0)], [(2 * m, 0), (2 * m, -tt)]):
            g.sweep(B, L, [(0, UK), (0, 4.3)], w=w, **A)
        o.flach = True
        giebelwand(g, w, BF, UK, [o], 0, B, **A)
        s = o.ss()
        g.between(w, s, np.full_like(s, .62), o.hi(s), .05, R, ash=0, age=.85)
        g.rect(w, m - .85, m + .85, .62, 2.9, .09, TU, **NN)
        u = Op(m, 1.9, k3, k3, 'arch', n=8)
        s = u.ss()
        g.between(w, s, u.lo(s), u.hi(s), .09, GL, **NN)
        g.box(w, 0, 2 * m, UK, SO, 0, .10, S, faces='f', **dict(ash=0, age=.6))
    else:
        for h, L in ((-1, PL), (1, spg(PL))):
            g.sweep(S, L, [(.10, UK), (.10, SO - .16), (0, SO)], w=w, **SQ)
            g.sweep(B, L, [(0, SO - .05), (0, 1.48)], w=w, **A)
            g.sweep(S, L, [(0, 1.43), (.10, 1.47), (.11, 1.57), (.06, 1.63), (-.02, 1.64)], w=w, **SAND)
            g.sweep(S, L, [(-.02, 3.04), (.03, 3.05), (.05, 3.10), (.09, 3.13), (.09, 3.24), (-.02, 3.31)], w=w, **SAND)
        for h, L in ((-1, PJ), (1, spg(PJ))):
            g.sweep(B, L, [(0, 1.5), (0, 3.2)], w=w, **A)
        for ho, Q, n in ((1.635, 1, 1), (3.05, 1, -1), (3.302, 1, 1)):       # Deckplatten über den Vorsprüngen
            L = PL[2:] + ([(m - 2.0, -1.56), (m - 2.0, -.01)] if ho > 3 else PJ[2:][::-1])
            for V in (L, [(2 * m - s, d) for s, d in L]):
                fuge(g, S, [punkt(w, s, ho, d) for s, d in V], (0, n, 0), **SAND)
        giebelwand(g, w, BF, k3 - .02, [o], 0, B, **A)
        for L in ([(0, -tt), (0, 0)], [(2 * m, 0), (2 * m, -tt)]):
            g.sweep(B, L, [(0, 3.2), (0, 4.26)], w=w, **A)
        V = [(m - 1.5 * math.cos(a), k3 + 1.5 * math.sin(a)) for a in np.linspace(0, math.pi, 29 if not lmlib.GROB else 13)]
        g.sweep(R, V, [(0, 0), (0, -.45), (-.12, -.45), (-.12, -.80), (-.26, -.80), (-.26, -1.15), (-.39, -1.15), (-.39, -1.48), (-.48, -1.48), (-.48, -1.58)] if not lmlib.GROB else [(0, 0), (-.26, -.9), (-.48, -1.58)], w=w, plane='v', **RO)
        g.sweep(R, V, [(.42, 0), (.42, .035), (.03, .035), (0, .0)], w=w, plane='v', caps=True, **RO)
        torflaeche(g, w, m, k3)
        for q in (-1, 1):
            for v, d, r in ((1.69, -.21, .125), (1.485, -.68, .10), (1.255, -1.03, .10)):
                saeulchen(g, w.xz(m + q * v, d), 1.63, 3.06, r)
    if not lmlib.GROB:
        gr, g.grp = g.grp, 'nah'
        for i in range(27):                                  # ausgesparte Ziegel im Bogen
            a = math.radians(6 + 168 * i / 26)
            for r0, r1, d in ((1.68, 1.77, .040),):
                P_ = [(m - r * math.cos(a + e), k3 + r * math.sin(a + e)) for r, e in ((r0, -.026), (r1, -.026), (r1, .026), (r0, .026))]
                flaeche(g, w, P_, d, B, ash=0, age=.98)
        for r, d, dick in ((1.49, .0, .065), (1.395, -.44, .05), (1.255, -.79, .05), (1.125, -1.14, .045)):
            reif(g, w, m, k3, r, d, dick, F, 28, 0, 180, 5, **FO)
        for i in range(7):                                   # Knollen am Rundstab
            a = math.radians(12 + 156 * i / 6)
            krabbe(g, w.xz(m - 1.49 * math.cos(a), .03), k3 + 1.49 * math.sin(a), .115, F, ash=0, age=.30)
        for q in (-1, 1):                                    # Rundstäbe an den Kanten der Wandvorlagen
            for v, d in ((2.52, .0), (2.02, .0)):
                s = m + q * v
                g.sweep(F, [(s - .035, 0), (s - .02, .03), (s + .02, .03), (s + .035, 0)], [(0, 1.70), (0, 2.98)], w=w, caps=False, **FO)
        g.tube(EI, [punkt(w, m, 4.76, -.55), punkt(w, m, 4.40, -.55)], .012, 4, **NN)
        g.lathe(EI, w.xz(m, -.55), [(0, 3.90), (.03, 3.93), (.075, 3.98), (.10, 4.28), (.13, 4.30), (.03, 4.42)], 6, **NN)
        g.grp = gr
    # Gesims, Schräge, Giebelabdeckung
    for L in ([(0, -tt), (0, 0), (m - 1.84, 0)], [(m + 1.84, 0), (2 * m, 0), (2 * m, -tt)]):
        gesims(g, [w.xz(s, d) for s, d in L], 4.14, 4.38, .12)
    for a, b in ((-.12, m - 1.42), (m + 1.42, 2 * m + .12)):
        g.dach(S, [punkt(w, a, 4.33, .10), punkt(w, b, 4.33, .10), punkt(w, b, 4.68, -.40), punkt(w, a, 4.68, -.40)], **DU)
        if not lmlib.FLACH:
            fuge(g, S, [punkt(w, a, 4.20, .10), punkt(w, b, 4.20, .10), punkt(w, b, 4.34, .10), punkt(w, a, 4.34, .10)], (w.n[0][0], 0, w.n[0][1]), **DU)
            for u, v, d in ((a, b, 0), (*((a, 0) if a < 0 else (2 * m, b)), -.40)):
                fuge(g, S, [punkt(w, u, 4.20, .10), punkt(w, v, 4.20, .10), punkt(w, v, 4.20, d), punkt(w, u, 4.20, d)], (0, -1, 0), **DU)
            s, e = (a, -1) if a < 0 else (b, 1)
            fuge(g, S, [punkt(w, s, 4.33, .10), punkt(w, s, 4.68, -.40), punkt(w, s, 4.20, -.40), punkt(w, s, 4.20, .10)], (w.t[0][0] * e, 0, w.t[0][1] * e), **DU)
    K = [(m - 1.82, 4.20), (m, 7.24), (m + 1.82, 4.20)]
    g.sweep(S, K, [(.0, -.32), (.10, -.30), (.13, .02), (.10, .11), (-.08, .11), (-.12, 0)] if not lmlib.GROB else [(.0, -.32), (.12, -.30), (.12, .11), (-.12, .06)], w=w, plane='v', caps=True, **DU)
    n = -w.n[0]
    if not lmlib.FLACH:
        for q in (-1, 1):
            fuge(g, S, [punkt(w, s, y, -.31) for s, y in ((m, 7.22), (m + q * 1.6, 7.22 - 1.6 * 1.67), (m + q * 1.6, 6.28 - 1.6 * 1.67), (m, 6.28))], (n[0], 0, n[1]), **DU)
    for q in (-1, 1):
        P = lambda v, y, d: punkt(w, m + q * v, y, d)
        g.dach(T, [P(0, 7.0, -.28), P(1.66, 4.23, -.28), P(1.66, 4.23, -tt - .02), P(0, 7.0, -tt - .02)], **TK)
        if not lmlib.GROB:
            gr, g.grp = g.grp, 'nah'
            g.dach(ZI, [P(-.02, 7.02, -tt + .16), P(1.55, 4.43, -tt + .16), P(1.55, 4.50, -tt), P(-.02, 7.10, -tt)], **NN)
            for j in range(6):
                f = .10 + .152 * j
                krabbe(g, w.xz(m + q * (1.82 * (1 - f) + .13), -.05), 4.24 + 3.04 * f + .14, .125, S, **DU)
            g.grp = gr
    c = w.xz(m, -.10)
    if lmlib.FLACH:
        pfosten(g, w, m - .10, m + .10, 7.1, 8.5, -.20, .0, S, **DU)
    else:
        g.lathe(S, c, [(.24, 7.0), (.17, 7.30), (.14, 7.62)], 6, **HELL)
        kreuzblume(g, c, 7.62, .98, .27, S, **DU)
    mosaik(g, w, m, 5.85)
    freitreppe(g, w, m)


def torflaeche(g, w, m, k3):
    """Türwand mit Sandsteinrahmen, Doppeltür und Bogenfeld mit Steinkreuz"""
    d, y0 = -1.55, .62
    t = Op(m, 1.70, y0, 2.76, 'seg', rise=.18, n=8)
    g.panel(w, m - 1.10, m + 1.10, .50, k3 + .02, [t], d, S, **HELL)
    g.sweep(S, t.contour(), [(0, d), (-.03, d - .02), (-.03, d - .24)] if not lmlib.GROB else [(0, d), (0, d - .24)], w=w, plane='v', **HELL)
    g.rect(w, t.a, t.b, y0 - .1, 3.0, d - .20, TU, **NN)
    g.box(w, m - 1.10, m + 1.10, 3.12, k3 + .04, d, d + .09, S, faces='ftb', **HELL)
    u = Op(m, 1.98, k3, k3, 'arch', n=20)
    g.sweep(S, u.contour(), [(.06, d - .02), (-.05, d - .02), (-.05, d - .12)], w=w, plane='v', **HELL)
    s = u.ss()
    g.between(w, s, u.lo(s), u.hi(s), d - .11, GL, **NN)
    g.dach('GranitHell', [punkt(w, s, y0 - .02, e) for s, e in ((m - 1.46, .10), (m + 1.46, .10), (m + 1.46, -.45), (m + 1.07, d), (m + 1.07, d - .3), (m - 1.07, d - .3), (m - 1.07, d), (m - 1.46, -.45))], **NN)
    if lmlib.GROB:
        return
    gr, g.grp = g.grp, 'nah'
    k = dict(HELL, age=.30)
    block(g, w, m - .075, m + .075, k3, k3 + .96, d - .11, d - .03, S, **k)
    block(g, w, m - .92, m + .92, k3 + .33, k3 + .47, d - .11, d - .035, S, **k)
    for x, y, r in ((0, .40, .16), (-.52, .40, .13), (.52, .40, .13), (0, .82, .12), (0, .06, .12)):
        g.scheibe(w, m + x, k3 + y, [(r, d - .10), (r, d + .0), (r * .82, d + .01), (r * .75, d - .02), (r * .3, d - .02), (0, d + .0)], 12, S, **k)
    e = d - .20                                              # Türblätter: Rahmen, Schrägbretter, Bänder
    g.box(w, m - .05, m + .05, y0, 2.93, e, e + .07, TU, faces='flr', **NN)
    for q in (-1, 1):
        a, b = sorted((m + q * .08, m + q * .83))
        for ya, yb in ((.72, 1.12), (1.22, 1.98), (2.06, 2.62)):
            g.sweep(TU, [(a + .06, ya), (a + .06, yb), (b - .06, yb), (b - .06, ya)], [(0, e), (0, e + .03), (-.05, e + .03), (-.05, e)], w=w, plane='v', closed=True, **NN)
            n = 5
            for i in range(n):
                s = a + .13 + (b - a - .32) * i / n
                l = min((yb - ya) - .14, b - .13 - s)
                flaeche(g, w, [(s, ya + .07), (s + .03, ya + .07), (s + .03 + l * .9, ya + .07 + l * .9), (s + l * .9, ya + .07 + l * .9)] if q > 0 else [(a + b - s, ya + .07), (a + b - s - .03, ya + .07), (a + b - s - .03 - l * .9, ya + .07 + l * .9), (a + b - s - l * .9, ya + .07 + l * .9)], e + .012, EI, **NN)
        for y in (1.17, 2.02):
            g.box(w, *sorted((m + q * .85, m + q * .30)), y - .025, y + .025, e + .03, e + .045, EI, faces='ftb', **NN)
            for v in (-1, 1):
                bogenstab(g, w, m + q * .52, y + v * .10, .10, e + .04, .014, 6, *((-90, 130) if q * v < 0 else (50, 270)), mat=EI)
    g.scheibe(w, m + .12, 1.62, [(.035, e + .06), (.03, e + .10), (0, e + .10)], 6, ZI, **NN)
    g.grp = gr


def mosaik(g, w, m, y):
    """Christusmosaik, nur als Farbeindruck: Schriftring, Goldgrund, helles Gewand mit blauem Mantel"""
    d = .0 if not lmlib.FLACH else .06
    if lmlib.GROB:
        g.scheibe(w, m, y, [(.56, d + .03), (.36, d + .031)], 12, 'ZinkPlauen', **NN)
        g.scheibe(w, m, y, [(.38, d + .04), (0, d + .041)], 10, 'Mosaik', **NN)
        return
    gr, g.grp = g.grp, 'nah'
    g.scheibe(w, m, y, [(.57, 0), (.57, .05), (.53, .06), (.51, .025)], 24, S, **HELL)
    g.scheibe(w, m, y, [(.52, .02), (.39, .021)], 24, 'MosaikMarkusRing', **NN)
    g.scheibe(w, m, y, [(.40, .024), (0, .025)], 24, 'Mosaik', **NN)
    E = lambda P, d, mat, **k: flaeche(g, w, [(m + a, y + b) for a, b in P], d, mat, **(k or NN))
    E([(-.32, -.23), (-.20, -.34), (0, -.39), (.10, -.38), (.06, .02), (-.10, .04), (-.24, -.06)], .030, 'Zifferblatt')
    E([(.02, -.39), (.20, -.34), (.33, -.21), (.26, -.05), (.10, .04), (.05, .0)], .031, 'MosaikMarkusBlau')
    E([(-.13, .0), (-.14, .16), (-.08, .27), (0, .30), (.08, .27), (.14, .16), (.13, .0)], .032, HO, ash=0, age=.6)
    E([(-.065, .06), (-.075, .16), (-.04, .245), (.04, .245), (.075, .16), (.065, .06), (0, .0)], .034, 'MosaikMarkusHaut')
    g.grp = gr


def freitreppe(g, w, m):
    """Podest mit drei Granitstufen, links flache Rampe, zwei Handläufe"""
    a, b, t = m - 2.08, m + 1.92, 1.32
    for i in range(3 if lmlib.GROB < .2 else 1):
        g.box(w, a - .21 * i, b + .25 * i, UK, .60 - .17 * i, -.2, t + .31 * i, 'GranitHell', faces='flrt', **NN)
    if lmlib.GROB:
        return
    g.dach('GranitHell', [punkt(w, a - 3.4, .10, .15), punkt(w, a, .60, .15), punkt(w, a, .60, 1.25), punkt(w, a - 3.4, .10, 1.25)], **NN)
    fuge(g, 'GranitHell', [punkt(w, a - 3.4, .10, 1.25), punkt(w, a, .60, 1.25), punkt(w, a, UK, 1.25), punkt(w, a - 3.4, UK, 1.25)], (w.n[0][0], 0, w.n[0][1]), **NN)
    fuge(g, 'GranitHell', [punkt(w, a - 3.4, .10, .15), punkt(w, a, .60, .15), punkt(w, a, UK, .15), punkt(w, a - 3.4, UK, .15)], (-w.n[0][0], 0, -w.n[0][1]), **NN)
    fuge(g, 'GranitHell', [punkt(w, a - 3.4, .10, .15), punkt(w, a - 3.4, .10, 1.25), punkt(w, a - 3.4, UK, 1.25), punkt(w, a - 3.4, UK, .15)], (-w.t[0][0], 0, -w.t[0][1]), **NN)
    gr, g.grp = g.grp, 'nah'
    for q in (-1, 1):
        s = m + q * 1.52
        g.tube(EI, [punkt(w, s, 1.50, .02), punkt(w, s, 1.50, .16), punkt(w, s + q * .10, 1.36, .34), punkt(w, s + q * .30, 1.02, .78), punkt(w, s + q * .32, .94, .82), punkt(w, s + q * .31, .92, .76)], .022, 5, **NN)
        g.tube(EI, [punkt(w, s + q * .26, 1.08, .70), punkt(w, s + q * .40, 1.0, .40), punkt(w, s + q * .40, 1.0, .08)], .016, 4, **NN)
    g.grp = gr


def standfigur(g, w, s, d0, name, hell):
    """Portalfigur auf Konsole unter einem Baldachin, vor einem Pfeiler mit dem Vorsprung d0"""
    k = HELL if hell else DU
    if lmlib.FLACH:
        block(g, w, s - .34, s + .34, 4.6, 5.4, d0, d0 + .6, S, **SAND)
        pfosten(g, w, s - .22, s + .22, 5.4, 7.2, d0 + .1, d0 + .45, S, **SAND)
        block(g, w, s - .34, s + .34, 7.2, 7.7, d0, d0 + .6, S, **k)
        return
    block(g, w, s - .33, s + .33, 4.50, 5.02, d0 - .02, d0 + .55, S, **SAND)
    g.sweep(S, [(s - .33, d0), (s - .33, d0 + .55), (s + .33, d0 + .55), (s + .33, d0)], [(0, 5.00), (.03, 5.03), (.03, 5.08), (.09, 5.20), (.13, 5.24), (.13, 5.32), (.04, 5.37), (-.20, 5.38)] if not lmlib.GROB else [(0, 5.0), (.13, 5.24), (.13, 5.32), (-.20, 5.38)], w=w, **DU)
    block(g, w, s - .30, s + .30, 5.34, 5.47, d0 + .0, d0 + .56, S, **HELL)
    x, z = w.xz(s, d0 + .29)
    g.fig(name, x, 5.46, z, w.yaw(s), 1.80, FIG)
    c = w.xz(s, d0 + .22)
    n = 6 if not lmlib.GROB else 4
    g.lathe(S, c, [(0, 7.42), (.30, 7.36), (.38, 7.28), (.42, 7.28), (.42, 7.62), (.24, 7.70), (.22, 7.98), (.25, 8.02), (.17, 8.08), (.05, 8.50), (0, 8.54)], n, **k)
    if not lmlib.GROB:                                       # Binderstein des Baldachins, an den Pfeilerwangen sichtbar
        g.box(w, s - .468, s + .468, 7.24, 7.58, d0 - .55, d0 + .008, S, faces='flrtb', **HELL)
        gr, g.grp = g.grp, 'nah'
        for i in range(2):
            for q in (-1, 1):
                buckel(g, w, s + q * .16, 4.76 + .06 * i, .11 - .03 * i, .15 - .06 * i, .05 + .03 * i, d0 + .55, HELL)
        for a in (-90, -30, 30, 90):                         # Wimperge am Baldachin
            t = math.radians(a)
            nx, nz = w.n[0] * math.cos(t) + w.t[0] * math.sin(t)
            for h, r, y, hh in ((.21, .37, 7.40, .36), (.11, .215, 7.92, .22)):
                P = lambda e, yy, dd: (c[0] + nx * (r + dd) - nz * e, yy, c[1] + nz * (r + dd) + nx * e)
                fuge(g, S, [P(-h, y, .035), P(h, y, .035), P(0, y + hh, .035)], (nx, 0, nz), **k)
                for e in (-1, 1):
                    g.dach(S, [P(e * h, y, .035), P(0, y + hh, .035), P(0, y + hh, -.14), P(e * h, y, -.14)], **k)
        g.grp = gr


def figuren_(g):
    W = turmseiten()
    m = TH
    for i, v, nm, hell in ((1, -PF, 'ki_weisender', False), (1, PF, 'ki_heiliger', True), (0, PF, 'ki_segnender', True), (2, -PF, 'ki_segnender', False)):
        standfigur(g, W[i], m + v, 1.0, nm, hell)


# ---------------------------------------------------------------- Treppenhäuser
def treppenhaeuser(g):
    for q in (-1, 1):
        P = aussen(q, *TRP)
        for n, (a, b) in enumerate(zip(P, P[1:])):
            j = n if q > 0 else 2 - n                        # 0 Längswand, 1 Schräge, 2 Stirnwand
            w = W_(a, b)
            m = w.L / 2
            O = []
            if j < 2:
                c = m if j else (1.50 if q > 0 else w.L - 1.50)
                o, _ = gewaende(g, w, c, .52, 4.80, 6.25, 6.82, .10, .16, 1, rand=.12, stab=False, stein=.07)
                O.append(o)
                sohle(g, w, o.a, o.b, 4.84, .16, 0, .05, .10, HELL)
                if not lmlib.GROB:                           # Sohlbank mit hochgezogenen Ohren
                    for e in (o.a - .10, o.b):
                        g.box(w, e, e + .10, 4.62, 4.98, 0, .03, S, faces='flrt', **HELL)
                o.y0 = 4.80 - .06
            wand(g, w, UK, 8.02, O)
            fries(g, w, .08, w.L - .08, 8.02, 8.42)
            for s0, s1 in ((0, .08), (w.L - .08, w.L)):
                g.rect(w, s0, s1, 8.02, 8.42, 0, B, **A)
        fuss(g, *P)
        kaff(g, *P)
        gesims(g, P, 7.90, 8.03, .07, SAND)
        traufe(g, P, 8.42, 8.62, .24)
        treppenportal(g, q)
        w = W_(*(P[2:] if q > 0 else P[:2]))
        rohr(g, w, w.L - .22 if q > 0 else .22, .2, 8.6, .10)


def treppenportal(g, q):
    """Eingang im Winkel zwischen Halle und Treppenhaus: schräge Wand mit Rundbogentür und Wimperg"""
    w = W_(*aussen(q, (10.74, 5.60), (12.12, 4.93)))
    m = w.L / 2
    o, _ = gewaende(g, w, m, .70, .15, 1.62, None, .13, .24, 2, glas=TU, rand=.10, stab=False)
    y = lambda s: 3.86 - abs(s - m) * 1.86 / m * .90
    giebelwand(g, w, [(0, y(0)), (m, 3.86), (2 * m, y(0))], UK, [o], 0, B, **A)
    for a, b in ((0, o.a), (o.b, 2 * m)):
        fuss(g, w.xz(a), w.xz(b))
    for e in (-1, 1):                                        # Dachflächen hinter dem Wimperg
        g.dach(S, [punkt(w, m, 3.88, -.2), punkt(w, m, 3.88, -1.5), punkt(w, m + e * m, y(0), -1.5), punkt(w, m + e * m, y(0), -.2)], **DU)
    if lmlib.FLACH:
        g.rect(w, o.a, o.b, .15, 1.9, .05, TU, **NN)
        return
    g.sweep(S, [(-.02, 2.10), (m, 3.92), (2 * m + .02, 2.10)], [(.0, -.30), (.09, -.30), (.09, .10), (-.09, .10), (-.12, 0)] if not lmlib.GROB else [(.0, -.30), (.09, .10), (-.12, .04)], w=w, plane='v', caps=True, **DU)
    c = w.xz(m, -.05)
    g.lathe(S, c, [(.11, 3.75), (.10, 4.08), (.15, 4.14), (.08, 4.22), (.12, 4.42), (.07, 4.50), (.09, 4.64), (0, 4.88)] if not lmlib.GROB else [(.13, 3.75), (.10, 4.4), (0, 4.88)], 6, **SAND)
    if lmlib.GROB:
        return
    for a, b in ((-.12, .22), (2 * m - .22, 2 * m + .12)):   # Kragsteine an den Füßen
        g.box(w, a, b, 2.02, 2.16, -.1, .13, S, faces='flrtb', **SAND)
    g.box(w, o.a - .1, o.b + .1, UK, .14, -.1, .42, 'GranitHell', faces='flrt', **NN)


def traufe(g, P, y0, y1, aus, closed=False):
    """Kehle aus Sandstein und Zinkrinne"""
    h = y1 - y0
    if lmlib.FLACH:
        g.sweep(S, list(P), [(0, y0 - .1), (aus + .1, y1 - .02), (0, y1 + .05)], closed=closed, caps=not closed, **DU)
        return
    g.sweep(S, list(P), [(0, y0), (.05, y0 + .02), (.06, y0 + h * .25), (aus * .9, y0 + h * .75), (aus, y0 + h)], closed=closed, caps=not closed, ash=0, age=.62)
    g.sweep(ZI, list(P), [(aus - .04, y1 - .02), (aus + .08, y1 - .01), (aus + .11, y1 + .05), (aus + .11, y1 + .12), (aus - .06, y1 + .12)], closed=closed, caps=not closed, **NN)


def seitentuer(g, w, m, b, y0, ys, top):
    """kleine Spitzbogentür mit Sandsteinrahmen und Wimperg"""
    o = spitz(m, b, y0, ys, top)
    if lmlib.FLACH:
        g.rect(w, o.a, o.b, y0, top - .1, .05, TU, **NN)
        o.flach = True
        return o
    g.sweep(S, o.contour(), [(0, 0), (-.05, -.07), (0, -.09), (0, -.30)] if not lmlib.GROB else [(0, 0), (0, -.30)], w=w, plane='v', **HELL)
    scheibchen(g, w, o, -.27, TU)
    g.dach('GranitHell', [punkt(w, o.a, y0, .02), punkt(w, o.b, y0, .02), punkt(w, o.b, y0, -.3), punkt(w, o.a, y0, -.3)], **NN)
    if not lmlib.GROB:
        gr, g.grp = g.grp, 'nah'
        g.sweep(S, o.contour(), [(.16, 0), (.16, .02), (0, .02), (0, 0)], w=w, plane='v', caps=True, **HELL)
        for y in (y0 + .35, y0 + 1.35):
            g.box(w, o.a, o.a + b * .8, y - .03, y + .03, -.27, -.245, EI, faces='ftb', **NN)
        g.grp = gr
    g.box(w, m - .75, m + .75, UK, y0 - .01, -.1, .55, 'GranitHell', faces='flrt', **NN)
    return o


# ---------------------------------------------------------------- Halle
def halle(g):
    zwei = [(-.395, .70, 8.22, 8.68), (.395, .70, 8.22, 8.68)]
    drei = [(-.71, .63, 8.10, 8.54), (0, .63, 8.20, 8.64), (.71, .63, 8.10, 8.54)]
    for q in (-1, 1):
        w, s = laengs(q, HV, HX0, HX1)
        O, H = [], []
        for x in SF:
            O.append(masswerkfenster(g, w, s(x), 2.16, 5.02, 8.56, 9.98, drei, (9.27, .58)))
            H.append((s(x), 1.44, 8.86, 10.44))
            kleinpaar(g, w, s(x), O, .60 if abs(x) > 1 else 0)
        wand(g, w, UK, 11.04, O)
        E = sorted((s(x) for x in SP))
        H.sort()
        K = [0.0] + E + [w.L]
        for a, b in zip(K, K[1:]):                           # Kaffsims je Joch um das Fenster herum
            a, b = a + (.46 if a else .24), b - (.46 if b < w.L else .24)
            h = [t for t in H if a < t[0] < b]
            if b - a > .15:
                haubengesims(g, w, a, b, h, 8.34)
        fuss(g, w.xz(0), w.xz(w.L))
        kaff(g, w.xz(0), w.xz(w.L))
        for x in SF:
            schwelle(g, w, s(x), 1.30)
        for x in SP:
            pfeiler(g, w, s(x), .92, .92, .78, .60)
        for x in (HX0, HX1):
            o = math.copysign(1, x)                          # steht 38 Grad schräg und um eine halbe Breite zur Langseite versetzt
            eckpfeiler(g, (x - o * .19, ZA + q * (HV + .25)), (o * .788, q * .616), .54, 1.77, 1.45, 1.21, kopf=(9.96, 10.84), ein=.65)
        oberwand(g, w, 0, w.L)
        for x in (3.20, -3.10):
            rohr(g, w, s(x + .62), .2, 11.3, .10)
        # Ostwand
        v, t = quer(1, HX1, *sorted((q * TH, q * HV)))
        c = t(q * 7.15)
        O = [masswerkfenster(g, v, c, 1.62, 5.02, 8.66, 9.98, zwei, (9.25, .62))]
        kleinpaar(g, v, c, O, .53)
        wand(g, v, UK, 11.04, O)
        a, b = sorted((t(q * 5.55), t(q * (HV - .24))))
        haubengesims(g, v, a, b, [(c, 1.17, 8.96, 10.42)], 8.34)
        gesims(g, [v.xz(min(t(q * TH), t(q * 4.86))), v.xz(max(t(q * TH), t(q * 4.86)))], 8.24, 8.44, .11)
        fuss(g, v.xz(0), v.xz(v.L))
        kaff(g, v.xz(0), v.xz(v.L))
        schwelle(g, v, c, 1.0)
        pfeiler(g, v, t(q * 5.23), .58, 0, .42, .42, kopf=(9.98, 10.80), hell=False)
        oberwand(g, v, 0, v.L)
        rohr(g, v, t(q * (HV - .34)), .2, 11.4, .10)
        # Westwand neben dem Chor
        v, t = quer(-1, HX0, *sorted((q * 5.0, q * HV)))
        wand(g, v, UK, 11.04)
        gesims(g, [v.xz(0), v.xz(v.L)], 8.24, 8.44, .11)
        fuss(g, v.xz(0), v.xz(v.L))
        oberwand(g, v, 0, v.L)
    for q in (-1, 1):
        P = aussen(q, (HX0, 5.4), (HX0, HV), (HX1, HV), (HX1, TH))
        traufe(g, P, 11.38, 11.50, .30)


def oberwand(g, w, s0, s1):
    """Fries zwischen Unterband und Traufgesims, an den Enden glatte Ecklisenen"""
    e = .22
    fries(g, w, s0 + e, s1 - e, 11.04, 11.42)
    for a, b in ((s0, s0 + e), (s1 - e, s1)):
        g.rect(w, a, b, 11.04, 11.42, 0, B, **A)
    gesims(g, [w.xz(s0), w.xz(s1)], 10.90, 11.05, .07, SAND)


def kleinpaar(g, w, c, O, teil):
    """gekuppelte kleine Spitzbogenfenster unter dem Kaffgesims"""
    for v in ((-teil, teil) if teil else ()):
        o, i = gewaende(g, w, c + v, .60, SO + .04, 2.60, 3.24, .13, .24, 2, rand=.12, stab=False, stein=.07)
        O.append(o)
        if not lmlib.GROB:                                   # helle Sohlbank mit Ohren auf dem Sockel
            sohle(g, w, o.a, o.b, SO + .05, .24, 0, .05, .10, HELL)
            for e in (o.a - .10, o.b):
                g.box(w, e, e + .10, SO - .06, SO + .22, 0, .03, S, faces='flrt', **HELL)
        o.y0 = SO - .02


def schwelle(g, w, c, h):
    """Zahnschnitt und Sandsteinfeld unter einem Hallenfenster"""
    if lmlib.GROB:
        return
    g.box(w, c - h - .12, c + h + .12, 4.40, 4.66, 0, .03, S, faces='flrt', **SAND)
    gr, g.grp = g.grp, 'nah'
    n = int(2 * h / .16)
    for i in range(n):
        s = c - h + 2 * h * (i + .5) / n
        g.rect(w, s - .035, s + .035, 4.70, 4.78, .006, B, ash=0, age=.98)
    g.grp = gr


def vorbauten(g):
    """niedrige Eingangsbauten in der Mitte der Langseiten"""
    x0, x1, v = VO
    m, h = (x0 + x1) / 2, (x1 - x0) / 2
    for q in (-1, 1):
        w, s = laengs(q, v, x0, x1)
        o = seitentuer(g, w, h, 1.24, .30, 2.35, 3.25)
        F_ = [(0, 3.95), (h, 5.62), (2 * h, 3.95)]
        giebelwand(g, w, F_, UK, [o], 0, B, **A)
        g.sweep(S, [(-.12, 3.82), (h, 5.70), (2 * h + .12, 3.82)], [(.0, -.34), (.10, -.34), (.10, .09), (-.10, .09), (-.12, 0)] if not lmlib.GROB else [(.0, -.34), (.10, -.34), (.10, .09), (-.12, .04)], w=w, plane='v', caps=True, **DU)
        if not lmlib.FLACH:
            steinkreuz(g, w, h, 5.72, 6.55, .26, d=-.12)
        for o_, x in ((-1, x0), (1, x1)):
            u, t = quer(o_, x, *sorted((q * HV, q * v)))
            f, _ = gewaende(g, u, u.L / 2, .30, 1.6, 2.5, 2.85, .10, .2, 1, rand=.10, stab=False)
            wand(g, u, UK, 3.95, [f])
            fuss(g, u.xz(0), u.xz(u.L))
            gesims(g, [u.xz(0), u.xz(u.L)], 3.72, 3.92, .10)
        for a, b in ((0, h - .62), (h + .62, 2 * h)):
            fuss(g, w.xz(a), w.xz(b))
        for o_ in (-1, 1):
            P = lambda a, y, vv: (m + o_ * a, y, ZA + q * vv)
            n = 1.67 / h
            g.dach(T, [P(0, 5.66, v - .30), P(0, 5.66, HV - .02), P(h + .16, 5.66 - n * (h + .16), HV - .02), P(h + .16, 5.66 - n * (h + .16), v - .30)], **TK)


# ---------------------------------------------------------------- Chor und Sakristeien
def chorseiten():
    """sichtbare Seiten des Achtecks als zusammenhängender Zug von Nord über West nach Süd"""
    L = [w for w in seiten(acht((CX, ZA), CA)) if w.n[0][0] < .1]
    return sorted(L, key=lambda w: math.atan2(w.n[0][1], -w.n[0][0]))


def chor(g):
    zwei = [(-.35, .61, 8.12, 8.54), (.35, .61, 8.12, 8.54)]
    for w in chorseiten():
        m = w.L / 2
        O = [masswerkfenster(g, w, m, 1.44, 5.14, 8.50, 9.80, zwei, (9.08, .56))]
        wand(g, w, UK, 11.04, O)
        haubengesims(g, w, .30, w.L - .30, [(m, 1.08, 8.80, 10.28)], 8.34)
        fuss(g, w.xz(0), w.xz(w.L))
        if not lmlib.FLACH:                                  # Stufengesims
            g.sweep(S, [w.xz(.22), w.xz(w.L - .22)], [(0, 3.86), (.10, 3.92), (.14, 4.02), (.14, 4.20), (.09, 4.26), (.09, 4.50), (0, 4.58)] if not lmlib.GROB else [(0, 3.86), (.14, 4.02), (.14, 4.2), (0, 4.58)], caps=True, **DU)
        else:
            streif(g, [w.xz(0), w.xz(w.L)], 3.9, 4.5)
        oberwand(g, w, 0, w.L)
    R_ = [w.xz(0) for w in chorseiten()] + [chorseiten()[-1].xz(chorseiten()[-1].L)]
    traufe(g, R_, 11.38, 11.50, .30)
    for p in R_[1:-1]:
        eckpfeiler(g, p, np.subtract(p, (CX, ZA)), .56, .92, .76, .56, kopf=(10.02, 10.80), hell=False)
    rohr(g, chorseiten()[2], .42, .2, 11.3, .10)
    w = chorseiten()[3]
    rohr(g, w, w.L - .42, .2, 11.3, .10)


def sakristeien(g):
    sp = (-12.3, 7.72, 7.55)                                 # Dachspitze (x, Abstand, y)
    for q in (-1, 1):
        P = aussen(q, *SAK[::-1])
        for a, b in zip(P, P[1:]):
            w = W_(a, b)
            O = []
            if w.L > 3.0 and w.n[0][0] < -.3:                # Schräge mit zwei Spitzbogenfenstern
                for v in (-.55, .55):
                    o, _ = gewaende(g, w, w.L / 2 + v, .52, 1.75, 3.10, 3.62, .12, .22, 2, rand=.12, stab=False)
                    O.append(o)
            wand(g, w, UK, 4.18, O)
            if w.L > .7:
                fries(g, w, .06, w.L - .06, 4.18, 4.52)
                for s0, s1 in ((0, .06), (w.L - .06, w.L)):
                    g.rect(w, s0, s1, 4.18, 4.52, 0, B, **A)
            else:
                g.rect(w, 0, w.L, 4.18, 4.52, 0, B, **A)
        fuss(g, *P)
        gesims(g, P, 4.02, 4.20, .08)
        traufe(g, P, 4.52, 4.70, .22)
        # Zeltdach über dem Umriss mit Überstand
        w_ = [W_(a, b) for a, b in zip(P, P[1:])]
        Q = [w_[0].xz(0, .30)] + [tuple(np.array(b) + (u.n[0] + v.n[0]) / (1 + u.n[0] @ v.n[0]) * .30) for u, v, b in zip(w_, w_[1:], P[1:])] + [w_[-1].xz(w_[-1].L, .30)]
        c = (sp[0], sp[2], ZA + q * sp[1])
        for a, b in zip(Q, Q[1:]):
            g.dach(T, [(a[0], 4.78, a[1]), (b[0], 4.78, b[1]), c], **TK)
        i = (HX0 + .02, 6.0, ZA + q * (CA - .02))
        a, b = (Q[0], Q[-1])
        for e in (a, b):
            g.dach(T, [(e[0], 4.78, e[1]), i, c], **TK)
        p = (sp[0], ZA + q * sp[1])
        if lmlib.FLACH:
            continue
        g.lathe(ZI, p, [(.20, 7.32), (.10, 7.75), (.05, 8.20), (.05, 8.30), (.13, 8.42), (.13, 8.52), (0, 8.62)] if not lmlib.GROB else [(.18, 7.35), (.05, 8.3), (0, 8.6)], 8, **NN)


# ---------------------------------------------------------------- Dächer
def dachkoerper():
    r = lambda x0, x1, v0, v1: [(x0, ZA + v1), (x1, ZA + v1), (x1, ZA + v0), (x0, ZA + v0)]
    N = lambda m, v, y: E_((9, ZA + v), (-9, ZA + v), m, y)   # Traufe im Norden bei v
    Sd = lambda m, v, y: E_((-9, ZA + v), (9, ZA + v), m, y)
    X = lambda o, m, x, y: E_((x, 9 * o), (x, -9 * o), m, y)  # Traufe im Osten (o = 1) oder Westen
    u, h = HV + .34, YF - YT
    xo, xw = HX1 + .34, HX0 - .34
    K = [(r(xw, xo, -u, u), [(0, .51, YF - .51 * ZA), (0, -.51, YF + .51 * ZA), X(1, h / (xo - 6.85), xo, YT), X(-1, h / (-6.50 - xw), xw, YT), N(1.34, -u, YT), Sd(1.34, u, YT)])]
    for x, a, b in ((6.85, xo - 6.85, h / 1.31), (.05, h / 1.31, h / 1.31), (-6.50, h / 1.31, -6.50 - xw)):
        K.append((r(max(xw, x - b), min(xo, x + a), -u, u), [X(1, h / a, x + a, YT), X(-1, h / b, x - b, YT), N(1.34, -u, YT), Sd(1.34, u, YT)]))
    G = acht((CX, ZA), CA + .34)
    K.append((G, [E_(p, q, 1.55, YT) for p, q in zip(G, G[1:] + G[:1])]))
    for q in (-1, 1):                                        # Treppenhäuser
        a = .27
        P = [(10.37, 4.95 + a), (12.87, 4.95 + a), (13.69 + a, 4.22), (13.69 + a, TH - .02), (10.37, TH - .02)]
        P = [(x, ZA + q * v) for x, v in P]
        P = P if q > 0 else P[::-1]
        F_ = list(zip(P, P[1:] + P[:1]))
        F_ = F_[:3] if q > 0 else F_[1:4]
        K.append((P, [E_(a_, b_, 1.03, 8.66) for a_, b_ in F_]))
    return K


def gaube(g, c, n, y, m):
    """rote Holzgaube mit Giebeldach: Fußmitte c der Front in Höhe y auf der Dachfläche, n Gefällerichtung, m Dachneigung"""
    n = np.array(n, float)
    t = np.array([-n[1], n[0]])
    w = W_(tuple(np.array(c) - t * .4), tuple(np.array(c) + t * .4))
    if w.n[0] @ n < 0:
        w = W_(tuple(np.array(c) + t * .4), tuple(np.array(c) - t * .4))
    k = dict(ash=0, age=.40)
    b, yt, yg, h = .36, y + .72, y + 1.78, .60
    hin = (yg - y) / m + .1
    kappe(g, w.xz(.4, -hin), w.xz(.4, .34), h, yt, yg, .06, T, TD)
    g.box(w, .4 - b, .4 + b, y - .15, yt + .1, -.75, 0, HO, faces='flr', **k)
    fuge(g, HO, [punkt(w, .4 - b, yt, 0), punkt(w, .4 + b, yt, 0), punkt(w, .4, yg - .14, 0)], (n[0], 0, n[1]), **k)
    if lmlib.GROB:
        return
    gr, g.grp = g.grp, 'nah'
    g.rect(w, .4 - b + .08, .4 + b - .08, y + .12, yt - .04, .012, TU, **NN)
    g.box(w, .4 - .025, .4 + .025, y + .1, yt, .0, .035, HO, faces='flr', **k)
    g.dach(ZI, [punkt(w, .4 - b - .08, y - .24, .22), punkt(w, .4 + b + .08, y - .24, .22), punkt(w, .4 + b + .08, y + .05, .02), punkt(w, .4 - b - .08, y + .05, .02)], **NN)
    for q in (-1, 1):                                        # Kopfband und helle Ortgangbretter
        g.tube(HO, [punkt(w, .4 + q * (b - .02), y + .40, .02), punkt(w, .4 + q * (b + .02), yt + .05, .28)], .03, 4, **k)
        g.tube('Zifferblatt', [punkt(w, .4 + q * (h + .01), yt - .03, .36), punkt(w, .4, yg - .02, .36)], .022, 4, **NN)
    g.tube(HO, [punkt(w, .4 - .42, yt + .12, .30), punkt(w, .4 + .42, yt + .12, .30)], .03, 4, **k)
    g.tube(HO, [punkt(w, .4, yt + .12, .30), punkt(w, .4, yg - .12, .30)], .03, 4, **k)
    g.grp = gr


def dachspitze(g, c, y0, y1, r=.12):
    if lmlib.FLACH:
        return
    g.lathe(ZI, c, [(r, y0 - .1), (r * .55, y0 + .25), (r * .9, y0 + .32), (r * .35, y0 + .42), (r * .30, y1 - .18), (r * .8, y1 - .09), (0, y1)] if not lmlib.GROB else [(r, y0 - .1), (r * .4, y0 + .4), (0, y1)], 6, **NN)


def daecher(g):
    K = [(T, G, E) for G, E in dachkoerper()]
    frei = [quadrat(TX, ZA, TH - .02)]
    dachwerk(g, K, frei, grat={}, schnitt=not lmlib.FLACH, **TK)
    y1 = YT + 1.55 * (CA + .34)
    fernprofil(g, ZI, (CX, ZA), [(.30, y1 - .45), (.10, y1 + .75), (.06, y1 + 1.0)], 4, **NN) if lmlib.GROB else g.lathe(ZI, (CX, ZA), [(.34, y1 - .55), (.16, y1 + .15), (.08, y1 + .85), (.18, y1 + .95), (.20, y1 + 1.10), (.10, y1 + 1.22), (.05, y1 + 1.45)], 8, **NN)
    kopfkreuz(g, (CX, ZA), y1 + 1.35, 24.3, .55, r=.03, fahne=True)
    for w in chorseiten():
        n = w.n[0]
        d = CA + .34 - (12.88 - YT) / 1.55
        gaube(g, (CX + n[0] * d, ZA + n[1] * d), n, 12.88, 1.55)
    u = HV + .34
    for q in (-1, 1):
        for x in (6.85, .05, -6.50):
            gaube(g, (x, ZA + q * (u - (13.0 - YT) / 1.34)), (0, q), 13.0, 1.34)
            dachspitze(g, (x, ZA + q * (u - (YF - YT) / 1.34)), YF, YF + 1.15)
    # Schornstein neben dem Turm
    w = W_((9.02, ZA + 3.30), (9.80, ZA + 3.30))
    block(g, w, 0, w.L, 12.0, 15.0, -.72, 0, B, **A)
    block(g, w, 0, w.L, 15.0, 17.0, -.72, 0, 'BruchPetri', ash=1.0, age=.45)
    block(g, w, -.05, w.L + .05, 16.95, 17.08, -.77, .05, S, **DU)
    if not lmlib.GROB:
        g.sweep(ZI, [(w.L * .5 + .42 * math.cos(a), 17.08 + .34 * math.sin(a)) for a in np.linspace(math.pi, 0, 9)], [(0, -.70), (.02, -.70), (.02, -.02), (0, -.02)], w=w, plane='v', caps=True, **NN)
        H_ = [(w.L * .5 + .42 * math.cos(a), 17.08 + .34 * math.sin(a)) for a in np.linspace(math.pi, 0, 9)]
        flaeche(g, w, H_, -.06, TU, **NN)
        fuge(g, TU, [punkt(w, s, y, -.66) for s, y in H_], (-w.n[0][0], 0, -w.n[0][1]), **NN)
    if lmlib.GROB:
        return
    gr, g.grp = g.grp, 'nah'
    Z = lambda a, b, r=.045: g.tube(ZI, [a, b], r, 4, **NN)
    h = YF - YT
    xo, xw = HX1 + .34, HX0 - .34
    vf = u - h / 1.34
    for q in (-1, 1):                                        # Zinkgrate der Querdächer
        for x, a, b in ((6.85, xo - 6.85, h / 1.31), (.05, h / 1.31, h / 1.31), (-6.50, h / 1.31, -6.50 - xw)):
            for o, e in ((1, a), (-1, b)):
                t = .80 if not (x > 6 and o > 0 or x < -6 and o < 0) else 1.0
                Z((x, YF + .02, ZA + q * vf), (x + o * e * t, YF - h * t + .02, ZA + q * (vf + (u - vf) * t)))
            Z((x, YF + .02, ZA + q * vf), (x, YF + .02, ZA + q * .1), .05)
    Z((-6.5, YF + .02, ZA), (6.85, YF + .02, ZA), .05)
    for p in acht((CX, ZA), CA + .34):
        if p[0] < HX0 - .2:
            Z((p[0], YT + .03, p[1]), (CX, y1 + .02, ZA))
    # Dachfenster und Schneefang
    for o, x, v, mm in ((1, xo, 6.6, h / (xo - 6.85)), (-1, xw, -7.4, h / (-6.5 - xw))):
        y = 13.05
        d = (y - YT) / mm
        w = W_((x - o * d, ZA + v + .38 * o), (x - o * d, ZA + v - .38 * o))
        p = lambda s, t, e: punkt(w, s, y + t * mm / math.hypot(1, mm) + e / math.hypot(1, mm), -t / math.hypot(1, mm) + e * mm / math.hypot(1, mm))
        g.dach(ZI, [p(0, 0, .07), p(.76, 0, .07), p(.76, .95, .07), p(0, .95, .07)], **NN)
        g.dach(GL, [p(.08, .08, .08), p(.68, .08, .08), p(.68, .87, .08), p(.08, .87, .08)], **NN)
        for a, b in (((0, 0), (.76, 0)), ((.76, 0), (.76, .95)), ((.76, .95), (0, .95)), ((0, .95), (0, 0))):
            m_ = np.subtract(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), (.38, .475))
            fuge(g, ZI, [p(*a, -.02), p(*b, -.02), p(*b, .07), p(*a, .07)], np.subtract(p(*(m_ + (.38, .475)), 0), p(.38, .475, 0)), **NN)
    def fang(a, b, n, m, y):
        """Schneefanggitter längs der Traufe a -> b (Grundriss), n nach außen"""
        l = math.dist(a, b)
        P = lambda f, t, e: (a[0] + (b[0] - a[0]) * f - n[0] * t, y + m * t + e, a[1] + (b[1] - a[1]) * f - n[1] * t)
        for e in (.10, .27):
            g.tube(ZI, [P(0, .14, e), P(1, .14, e)], .014, 3, **NN)
        k_ = max(2, int(l / .20))
        v = W_(P(0, .14, 0)[::2], P(1, .14, 0)[::2])
        for i in range(k_ + 1):
            f = i / k_ * l
            g.rect(v, f - .02, f + .02, y + m * .14 - (.05 if i % 6 == 0 else -.06), y + m * .14 + .28, 0, ZI, **NN)
    for q in (-1, 1):
        a, b = aussen(q, (HX0 + .3, u), (HX1 - .1, u))
        fang(a, b, (0, q), 1.34, YT)
        a, b = aussen(q, (xo, HV), (xo, TH + 1.6))
        fang(a, b, (1, 0), h / (xo - 6.85), YT)
        a, b = aussen(q, (10.7, 5.22), (12.7, 5.22))
        fang(a, b, (0, q), 1.03, 8.66)
        a, b = aussen(q, (12.95, 5.12), (13.88, 4.29))
        fang(a, b, (.666, q * .746), 1.03, 8.66)
    for w in chorseiten():
        fang(w.xz(.3, .34), w.xz(w.L - .3, .34), w.n[0], 1.55, YT)
    g.grp = gr


def kehlsattel(g):
    """geschweifter Schiefersattel zwischen Ostwalm der Halle und Turmpfeiler, mit Zink eingefasst"""
    if lmlib.FLACH:
        return
    k = (YF - YT) / (HX1 + .34 - 6.85)
    L = [(9.25, 4.36), (9.40, 4.12), (9.64, 4.32), (9.94, 4.50), (10.20, 4.52), (10.40, 4.37), (10.55, 3.90)]
    R_ = [(8.69, .0, 2.73), (9.12, .16, 3.0), (9.60, .32, 3.10), (10.06, .46, 3.24), (10.12, .34, 3.27), (10.25, .20, 3.27), (10.6, .05, 3.27)]
    f = lambda x, h: YT + k * (HX1 + .34 - x) + .02 + h
    for q in (-1, 1):
        A_ = [(x, f(x, 0), ZA + q * v) for x, v in L]
        B_ = [(x, f(x, h), ZA + q * v) for x, h, v in R_]
        M_ = [tuple((np.array(a) + b) / 2 - (0, .06, 0)) for a, b in zip(A_, B_)]
        for X in (A_, M_), (M_, B_):
            for i in range(len(L) - 1):
                g.dach(T, [X[0][i], X[0][i + 1], X[1][i + 1], X[1][i]], **TK)
        if lmlib.GROB:
            continue
        gr, g.grp = g.grp, 'nah'
        g.tube(ZI, A_, .03, 4, **NN)
        g.tube(ZI, [A_[0], M_[0], B_[0]], .05, 4, **NN)
        g.tube(ZI, B_, .055, 4, **NN)
        g.grp = gr


def treppendachgrate(g):
    """Zinkgrate und Wandanschlüsse der Treppenhausdächer"""
    if lmlib.GROB:
        return
    a, m, y0 = .27, 1.03, 8.68
    P = [np.array(p) for p in ((10.38, 4.95 + a), (12.87, 4.95 + a), (13.69 + a, 4.22), (13.69 + a, TH))]
    n = [np.array([b[1] - c[1], c[0] - b[0]]) / math.dist(b, c) for b, c in zip(P, P[1:])]
    n = [v if v @ (p - (11.5, 3.5)) > 0 else -v for v, p in zip(n, P)]
    gr, g.grp = g.grp, 'nah'
    for q in (-1, 1):
        o = lambda p, y: (p[0], y, ZA + q * p[1])
        A3 = np.array([[*n[i], 1.0] for i in range(3)])      # Schnittpunkt der drei Dachflächen, Einrückung als dritte Unbekannte
        x = np.linalg.solve(A3, [n[i] @ P[i] for i in range(3)])
        K, k_ = x[:2], x[2]
        if K[1] > TH:
            for i in (1, 2):
                g.tube(ZI, [o(P[i], y0), o(K, y0 + m * k_)], .05, 4, **NN)
            r = np.linalg.solve(np.array([n[0], n[2]]), (-1.0, -1.0))
            l = (TH - K[1]) / r[1]
            ende = [(K + r * l, y0 + m * (k_ + l))]
            g.tube(ZI, [o(K, y0 + m * k_), o(*ende[0])], .05, 4, **NN)
        else:
            ende = []
            for i in (1, 2):                                 # Grat: beide Flächen steigen gleich schnell
                r = np.linalg.solve(np.array([n[i - 1], n[i]]), (-1.0, -1.0))
                l = (TH - P[i][1]) / r[1]
                ende.append((P[i] + r * l, y0 + m * l))
                g.tube(ZI, [o(P[i], y0), o(*ende[-1])], .05, 4, **NN)
        yw = y0 + m * (4.95 + a - TH)
        g.dach(ZI, [(HX1 + .16, y0, ZA + q * (4.95 + a)), (HX1 + .16, yw, ZA + q * TH), (HX1 + .012, yw + .20, ZA + q * TH), (HX1 + .012, y0 + .20, ZA + q * (4.95 + a))], **NN)
        X = [(HX1, yw)] + [(p[0], y) for p, y in ende] + [(13.69 + a, y0)]
        for (x0, ya), (x1, yb) in zip(X, X[1:]):
            g.dach(ZI, [(x0, ya + .01, ZA + q * (TH + .12)), (x1, yb + .01, ZA + q * (TH + .12)), (x1, yb + .16, ZA + q * (TH + .012)), (x0, ya + .16, ZA + q * (TH + .012))], **NN)
    g.grp = gr


# ---------------------------------------------------------------- Abschluss
def kollision(g):
    r = lambda x0, v0, x1, v1: [(x0, ZA + v0), (x0, ZA + v1), (x1, ZA + v1), (x1, ZA + v0)]
    q4 = lambda a: r(TX - a, -a, TX + a, a)
    g.kol(q4(TH), UK, 25.0)
    g.kol(q4(1.7), 25.0, 34.0)
    g.kol(q4(.8), 34.0, 44.0)
    for q in (-1, 1):
        f = lambda x0, a, x1, b, y, y0=UK: g.kol(r(x0, *sorted((q * a, q * b))[:1], x1, *sorted((q * a, q * b))[1:]), y0, y)
        f(PX - 1.35, 1.06, PX, PB, 4.4)                      # Portal bleibt offen
        for s in (-1, 1):
            f(TX + s * PF - .46, TH, TX + s * PF + .46, TH + 1.3, 5.2)
        f(HX1, TH, 13.3, 4.75, 9.0)
        f(VO[0], HV, VO[1], VO[2], 4.6)
        f(-14.9, 5.3, HX0, 9.6, 5.5)
        for x in SP:
            f(x - .46, HV, x + .46, HV + .9, 8.6)
    g.kol(r(PX - 1.35, -1.1, PX, 1.1), 3.0, 6.0)
    g.kol(r(HX0, -HV, HX1, HV), UK, 12.5)
    g.kol(r(-8.0, -6.5, 8.5, 6.5), 12.5, 16.5)
    g.kol(acht((CX, ZA), CA), UK, 12.5)
    g.kol(acht((CX, ZA), 2.6), 12.5, 17.5)
    g.boden([(PX - 1.8, ZA - 1.4), (PX - 1.8, ZA + 1.4), (PX + 1.32, ZA + 2.08), (PX + 1.32, ZA - 1.92)], .60)
    for i in range(1, 3):
        g.boden([(PX + 1.32 + .31 * (i - 1), ZA - 2.6), (PX + 1.32 + .31 * (i - 1), ZA + 2.6), (PX + 1.32 + .31 * i, ZA + 2.6), (PX + 1.32 + .31 * i, ZA - 2.6)], .60 - .17 * i)


def ziegelbild(Q, N):
    """Backstein gleichmäßig, an der Wetterseite und im Spritzwasser dunkler, große sanfte Wolken"""
    x, y, z = Q[:, 0], Q[:, 1], Q[:, 2]
    d = np.interp(y, [1.2, 2.4, 4.2, 10.5, 11.4, 11.8, 22, 23.4, 24], [.12, .05, 0, 0, .05, 0, 0, .05, 0])
    return d + .05 * np.clip(-N[:, 0], 0, 1) + .05 * np.clip(-N[:, 2], 0, 1) + .05 * np.sin(x * .8 + y * .45) * np.sin(z * .7 - y * .4)


def steinfarbe(Q, N):
    """nach oben gewandte Flächen dunkler, Fronten fleckig"""
    x, y, z = Q[:, 0], Q[:, 1], Q[:, 2]
    return .12 * np.clip(N[:, 1], 0, 1) + .08 * np.sin(x * 2.1 + y * 1.7) * np.sin(z * 2.3 - y * 1.3)


def umbenennen(g):
    for k in list(g.ch):
        n = (k[0], NAMEN.get(k[1], k[1]))
        if n != k:
            g.ch.setdefault(n, []).extend(g.ch.pop(k))


TEILE = [turm, glocken, helm, portal, figuren_, treppenhaeuser, halle, vorbauten, chor, sakristeien, daecher, kehlsattel, treppendachgrate]


def bau():
    raster, lmlib.RASTER = lmlib.RASTER, max(lmlib.RASTER, 7.0)
    g = Geo()
    for f in TEILE:
        f(g)
    for b in (B, R, F):
        farbbild(g, b, ziegelbild)
    farbbild(g, S, steinfarbe)
    ohne_entartete(g)
    if not lmlib.GROB:
        kollision(g)
    umbenennen(g)
    lmlib.RASTER = raster
    return g


def umriss():
    """fernste Stufe: geschlossene Körper mit unter 1500 Dreiecken"""
    g = Geo()
    f = Fern(g)
    W, D, L_ = dict(ash=0, age=.40), dict(ash=0, age=.88), dict(ash=0, age=.18)
    R_ = dict(ash=0, age=.36)
    C = (TX, ZA)
    spitz_ = lambda w, s, y0, y1, b, d=.06, mat=GL, k=FERN_GLAS: f.feld(w, [(s - b / 2, y0), (s + b / 2, y0), (s + b / 2, y1 - b * .6), (s, y1), (s - b / 2, y1 - b * .6)], d, mat, **k)
    SK = dict(ash=0, age=.60)

    def kasten(w, s, b, y0, y1, d, k=W, faces='flr'):        # Pfeiler, unten Sandstein
        if y0 < SO < y1:
            g.box(w, s - b, s + b, y0, SO, 0, d, S, faces='flr', **SK)
            y0 = SO
        g.box(w, s - b, s + b, y0, y1, 0, d, B, faces=faces, **k)

    def mauer(P, y, zu=False):                               # Wand auf Sandsteinsockel
        f.zug(P, UK, SO, S, zu, **SK)
        f.zug(P, SO, y, B, zu, **W)

    def absatz(w, s, h, ya, p, yb, q):                       # geneigte Abdeckung eines Pfeilers
        P = lambda a, y, d: punkt(w, a, y, d)
        g.dach(S, [P(s - h, ya, p), P(s + h, ya, p), P(s + h, yb, q), P(s - h, yb, q)], **D)

    def fenster(w, m, b, y0, y1, d=.05):                     # helles Maßwerk mit zwei Bahnen
        spitz_(w, m, y0, y1, b, d, S, L_)
        for e in (-1, 1):
            f.feld(w, [(m + e * b * .25 - b * .19, y0 + .1), (m + e * b * .25 + b * .19, y0 + .1), (m + e * b * .25 + b * .19, y1 - b * .85), (m + e * b * .25 - b * .19, y1 - b * .85)], d + .05, GL, **FERN_GLAS)
        f.scheibe(w, m, y1 - b * .47, b * .27, GL, 6, d + .05)
    # Turm
    P = quadrat(TX, ZA, TH)
    mauer(P, 23.3, True)
    f.kranz(P, 16.84, .12, .35, S, True, **D)
    for i, w in enumerate(turmseiten()):
        m = w.L / 2
        for q in (-1, 1):
            spitz_(w, m + q * .89, 17.4, 22.1, 1.0, .05, 'LadenBraun', dict(ash=0, age=.6))
            f.feld(w, [(m + q * TH - (1.27 if q > 0 else 0), 20.98), (m + q * TH + (1.27 if q < 0 else 0), 20.98), (m + q * TH + (1.27 if q < 0 else 0), 21.45), (m + q * TH - (1.27 if q > 0 else 0), 21.45)], .06, S, **D)
        f.giebel(w, m, [(2.42, 23.2), (0, TG)], 22.9, dick=.5, t=.05, d=.06, mat=B, k=W, rk=L_)
        for q in (-1, 1):                                    # helle Giebelschrägen
            f.feld(w, [(m + q * 2.42, 23.2), (m, TG), (m, TG - .55), (m + q * 2.18, 23.2)], .10, S, **L_)
        f.scheibe(w, m, 24.10, .72, 'Zifferblatt', 8, .12, ash=0, age=0)
        f.spitze(w.xz(m, -.24), TG - .3, TG + 1.0, .16)
        if i == 3:
            continue
        for v in (-.93, 0, .93):
            f.feld(w, [(m + v - .2, 12.86), (m + v + .2, 12.86), (m + v + .2, 15.2), (m + v - .2, 15.2)], .05, GL, **FERN_GLAS)
        f.feld(w, [(m - 1.85, 11.42), (m + 1.85, 11.42), (m + 1.85, 11.74), (m - 1.85, 11.74)], .10, S, **D)
        for q in (-1, 1):
            s = m + q * PF
            if i != 1 and w.xz(s)[0] < TX:
                kasten(w, s, .35, 8.0, 15.3, .28)
                absatz(w, s, .35, 15.3, .3, 16.0, 0)
                continue
            if i != 1:
                kasten(w, s, .46, UK, 5.4, 1.32, faces='flrt')
            kasten(w, s, .46, 5.4 if i != 1 else 4.4, 8.4, 1.0)
            absatz(w, s, .48, 8.4, 1.05, 8.95, .7)
            kasten(w, s, .46, 8.9, 10.2, .70)
            for e in (-1, 1):
                g.dach(S, [punkt(w, s + e * .5, 9.95, 0), punkt(w, s + e * .5, 9.95, .75), punkt(w, s, 10.9, .75), punkt(w, s, 10.9, 0)], **D)
            f.feld(w, [(s - .46, 9.95), (s + .46, 9.95), (s, 10.85)], .70, B, **W)
            kasten(w, s, .46, 10.2, 15.3, .50)
            absatz(w, s, .48, 15.3, .55, 16.4, 0)
            pfosten(g, w, s - .22, s + .22, 5.4, 7.9, 1.05, 1.45, S, **(L_ if (i, q) in ((1, 1), (0, 1)) else D))
        if i == 1:
            f.scheibe(w, m, 8.84, 1.05, S, 10, .05, **L_)
            f.scheibe(w, m, 8.84, .80, GL, 8, .09)
    q4 = lambda h: quadrat(TX, ZA, h)
    helmflaechen(g)
    f.helm(q4(.34), 43.8, C, 46.9, .2, ZI, **NN)
    fernprofil(g, 'Gold', C, [(0, 46.75), (.42, 47.2), (0, 47.65)], 5, ash=0, age=.1)
    kreuzchen = lambda c, y0, y1, a: (f.stab(c, y0, y1, .07, EI, **NN), [f.feld(v, [(0, y0 + (y1 - y0) * .64), (2 * a, y0 + (y1 - y0) * .64), (2 * a, y0 + (y1 - y0) * .70), (0, y0 + (y1 - y0) * .70)], 0, EI, **NN) for v in (W_((c[0], c[1] + a), (c[0], c[1] - a)), W_((c[0], c[1] - a), (c[0], c[1] + a)))])
    kreuzchen(C, 47.5, 50.5, .62)
    # Portalvorbau
    mauer([(PX, ZA + PB), (PX, ZA - PB)], 4.3)
    mauer([(TX + TH, ZA + PB), (PX, ZA + PB)], 4.3)
    mauer([(PX, ZA - PB), (TX + TH, ZA - PB)], 4.3)
    w = W_((PX, ZA + PB), (PX, ZA - PB))
    g.dach(S, [(PX + .1, 4.3, ZA + PB + .1), (PX + .1, 4.3, ZA - PB - .1), (TX + TH, 4.7, ZA - PB - .1), (TX + TH, 4.7, ZA + PB + .1)], **D)
    f.giebel(w, PB, [(1.82, 4.25), (0, 7.24)], 4.2, dick=.3, t=.05, d=.05, mat=B, k=W, rk=D)
    f.feld(w, [(PB - 1.5, .6), (PB + 1.5, .6), (PB + 1.5, 3.3), (PB + 1.06, 4.36), (PB, 4.8), (PB - 1.06, 4.36), (PB - 1.5, 3.3)], .07, R, ash=0, age=.85)
    f.feld(w, [(PB - .85, .6), (PB + .85, .6), (PB + .85, 3.6), (PB, 4.2), (PB - .85, 3.6)], .11, TU, **NN)
    f.scheibe(w, PB, 5.85, .5, 'Mosaik', 8, .10, ash=0, age=0)
    for q in (-1, 1):
        g.dach(T, [(PX - .25, 7.2, ZA), (TX + TH, 7.2, ZA), (TX + TH, 4.2, ZA + q * 1.82), (PX - .25, 4.2, ZA + q * 1.82)], **R_)
    f.spitze(w.xz(PB, -.1), 7.1, 8.5, .16)
    g.box(w, PB - 2.3, PB + 2.2, UK, .55, 0, 1.6, 'GranitHell', faces='flrt', **NN)
    # Halle, Treppenhäuser, Vorbauten, Sakristeien
    mauer([(HX0, ZA - 5.0), (HX0, ZA - HV)][::-1], YT)
    mauer([(HX0, ZA + HV), (HX0, ZA + 5.0)][::-1], YT)
    for q in (-1, 1):
        w, s = laengs(q, HV, HX0, HX1)
        mauer([w.xz(0), w.xz(w.L)], YT)
        for x in SF:
            fenster(w, s(x), 2.3, 5.1, 10.1)
            if abs(x) > 1:
                f.feld(w, [(s(x) - .95, 1.3), (s(x) + .95, 1.3), (s(x) + .95, 3.0), (s(x) - .95, 3.0)], .04, GL, **FERN_GLAS)
        for x in SP:
            kasten(w, s(x), .46, UK, 8.4, .85)
            absatz(w, s(x), .46, 8.4, .87, 8.95, .6)
            kasten(w, s(x), .46, 8.9, 10.4, .60, D)
        for x in (HX0, HX1):
            o = math.copysign(1, x)
            n = np.array([o * .788, q * .616])
            t = np.array([-n[1], n[0]])
            p = np.array([x - o * .19, ZA + q * (HV + .25)]) - n * .65
            v = W_(tuple(p - t * .6), tuple(p + t * .6))
            if v.n[0] @ n < 0:
                v = W_(tuple(p + t * .6), tuple(p - t * .6))
            kasten(v, .6, .28, UK, 8.4, 1.5)
            kasten(v, .6, .28, 8.4, 10.5, 1.21, D)
        for a, b in (((0, YT - .48), (w.L, YT)),):           # Fries und Traufe
            f.feld(w, [(a[0], a[1]), (b[0], a[1]), (b[0], b[1] - .1), (a[0], b[1] - .1)], .05, F, ash=0, age=.62)
        v, t = quer(1, HX1, *sorted((q * TH, q * HV)))
        mauer([v.xz(0), v.xz(v.L)], YT)
        fenster(v, t(q * 7.15), 1.6, 5.1, 9.98)
        f.feld(v, [(t(q * 7.15) - .85, 1.3), (t(q * 7.15) + .85, 1.3), (t(q * 7.15) + .85, 3.0), (t(q * 7.15) - .85, 3.0)], .04, GL, **FERN_GLAS)
        P = aussen(q, *TRP)
        mauer(P, 8.65)
        for n, (a, b) in enumerate(zip(P, P[1:])):
            if (n if q > 0 else 2 - n) < 2:
                w = W_(a, b)
                spitz_(w, w.L / 2, 4.8, 6.8, .55)
        K = (12.0, 10.75, ZA + q * TH)
        E = [(HX1, 8.62, ZA + q * 5.22), (12.87, 8.62, ZA + q * 5.22), (13.96, 8.62, ZA + q * 4.22), (13.96, 8.62, ZA + q * TH)]
        g.dach(T, [E[0], E[1], K, (HX1, 10.75, ZA + q * TH)], **R_)
        g.dach(T, [E[1], E[2], K], **R_)
        g.dach(T, [E[2], E[3], K], **R_)
        x0, x1, v_ = VO                                      # Seitenvorbau
        w, s = laengs(q, v_, x0, x1)
        f.giebel(w, w.L / 2, [(w.L / 2, 3.95), (0, 5.62)], SO, dick=.3, t=.05, mat=B, k=W, rk=D)
        mauer([w.xz(0), w.xz(w.L)], SO + .001)
        spitz_(w, w.L / 2, .3, 3.2, 1.2, .05, TU, NN)
        for o, x in ((-1, x0), (1, x1)):
            u, _ = quer(o, x, *sorted((q * HV, q * v_)))
            mauer([u.xz(0), u.xz(u.L)], 3.95)
            m = (x0 + x1) / 2
            g.dach(T, [(m, 5.6, ZA + q * v_), (m, 5.6, ZA + q * HV), (x + o * .16, 3.75, ZA + q * HV), (x + o * .16, 3.75, ZA + q * v_)], **R_)
        P = aussen(q, *SAK[::-1])                            # Sakristei
        mauer(P, 4.75)
        c = (-12.3, 7.55, ZA + q * 7.72)
        for a, b in zip(P, P[1:]):
            g.dach(T, [(a[0], 4.72, a[1]), (b[0], 4.72, b[1]), c], **R_)
            w = W_(a, b)
            if w.L > 3.0 and w.n[0][0] < -.3:
                for e in (-.55, .55):
                    spitz_(w, w.L / 2 + e, 1.75, 3.6, .55)
        i = (HX0 + .02, 6.0, ZA + q * (CA - .02))
        for a in (P[0], P[-1]):
            g.dach(T, [(a[0], 4.72, a[1]), i, c], **R_)
    # Chor
    for w in chorseiten():
        mauer([w.xz(0), w.xz(w.L)], YT)
        fenster(w, w.L / 2, 1.7, 5.2, 9.9)
        f.feld(w, [(0, 3.9), (w.L, 3.9), (w.L, 4.5), (0, 4.5)], .08, S, **D)
        f.feld(w, [(0, YT - .48), (w.L, YT - .48), (w.L, YT - .1), (0, YT - .1)], .05, F, ash=0, age=.62)
        kasten(w, 0, .28, UK, 8.4, .80)
        kasten(w, 0, .28, 8.4, 10.5, .56, D)
    # Dächer, Gauben, Schornstein
    dachwerk(g, [(T, G, E) for G, E in dachkoerper()[:-2]], [quadrat(TX, ZA, TH - .02)], grat={}, schnitt=False, **TK)
    y1 = YT + 1.55 * (CA + .34)
    f.spitze((CX, ZA), y1 - .4, y1 + 1.4, .28, ZI, **NN)
    kreuzchen((CX, ZA), y1 + 1.2, 24.3, .55)

    def gaube_(c, n, y, m):
        n = np.array(n, float)
        t = np.array([-n[1], n[0]])
        X = lambda a, b, y_: (c[0] + t[0] * a + n[0] * b, y_, c[1] + t[1] * a + n[1] * b)
        g.poly(HO, [X(-.4, 0, y - .1), X(.4, 0, y - .1), X(.4, 0, y + .75), X(0, 0, y + 1.6), X(-.4, 0, y + .75)], n=(n[0], 0, n[1]), ash=0, age=.4)
        for e in (-1, 1):
            g.dach(T, [X(0, .3, y + 1.78), X(0, -1.78 / m, y + 1.78), X(e * .6, -.72 / m, y + .72), X(e * .6, .3, y + .72)], **R_)
    for w in chorseiten():
        d = CA + .34 - (12.88 - YT) / 1.55
        gaube_((CX + w.n[0][0] * d, ZA + w.n[0][1] * d), w.n[0], 12.88, 1.55)
    for q in (-1, 1):
        for x in (6.85, .05, -6.50):
            gaube_((x, ZA + q * (HV + .34 - (13.0 - YT) / 1.34)), (0, q), 13.0, 1.34)
    w = W_((9.02, ZA + 3.30), (9.80, ZA + 3.30))
    block(g, w, 0, w.L, 12.0, 17.2, -.72, 0, 'BruchPetri', ash=0, age=.45)
    f.ende()
    for b in (B, F):
        farbbild(g, b, ziegelbild)
    umbenennen(g)
    return g
