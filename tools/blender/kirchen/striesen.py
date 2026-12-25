"""Versöhnungskirche Dresden-Striesen, Wittenberger und Schandauer Straße (Rumpelt & Krutzsch, 1905 bis 1909): Jugendstilbau aus dunklem Elbsandstein in groben Schichten
mit hellen Fugen, Kirche mit Eckturm, Gemeindesaal mit drei Westgiebeln und Kuppeltürmchen, dazwischen der Ehrenhof mit Kreuzgang.

Rahmen: x nach Osten, z nach Süden (Schandauer Straße), y über 1,10. Turmmitte (15,58, 5,18), Kirchenfirst x = 5,85, Saalfirst x = -5,55.
Grundriss aus LoD2 (DESNATPU1000C2Bc), Dächer und Kreuzgangflügel aus DOM1, Höhen und Fenster aus zehn gelösten Fotokameras (±0,2 bis 0,4 m, untere Ostseite ±0,6 m).
Nicht belegt: Nordseite von Chor und Nordbau, Ostwand des Kreuzgangs, Westseite des Verbindungsbaus unten. Der Brunnen im Ehrenhof und die Bauplastik sind nicht nachgebildet oder nur im Umriss angelegt.
"""
import kirchenlib
from kirchenlib import *
from blasewitz import fuge, block, absatz, prisma
from briesnitz import weiter
from fernlib import Fern, FERN_GLAS, FERN_STEIN
from martin import waende, platten, fallrohr, pfeiler
from garnison import W_, acht, vieleck, mauer, sims, schlag, kante, scheibchen, laden, saeule, bogenfenster, zahn, bogensaum, bogenstab, satteldach, E_

INFO = {"file": "striesen.glb", "x": 4800.879, "z": 976.742, "y": 1.10, "yaw": -29.639, "teilhoehe": 30.0, "zelle": 80.0, "boden": -.1, "glied": .10,
        "notes": "Versöhnungskirche Striesen: Eckturm mit Uhrengiebeln und Steinhelm, Kirche mit drei Walm- und drei Steingiebeln, Gemeindesaal mit Kuppeltürmchen und Glockenstuhl, Kreuzgang am Ehrenhof"}
S, B, H, KU, EI, GL, Z = 'SandMartin', 'BiberGarnison', 'HohlStriesen', 'Gruenspan', 'Eisen', 'GlasBlasewitz', 'ZiegelStriesen'
NAMEN = {S: 'SandStriesen', 'SandCotta': 'SandStriesen', B: 'BiberStriesen', 'BiberNeuStriesen': 'BiberStriesen'}
UK = -1.2
A, SAND, HELL, DU, NN = dict(ash=1.0, age=.42), dict(ash=0.0, age=.40), dict(ash=0.0, age=.16), dict(ash=0.0, age=.95), dict(ash=0, age=0)
AT, RAU = dict(ash=1.0, age=.55), dict(ash=0.0, age=.60)     # Turmwände, vortretende Rohsteine
BA, BN = dict(ash=1.0, age=.62), dict(ash=1.0, age=.16)      # alte und erneuerte Dachflächen
KK, GA = dict(ash=0, age=.18), dict(ash=0, age=.1)
HQ = .42                                                     # Schichthöhe
TX, TZ = 15.58, 5.18
C = (TX, TZ)
T1, T2, T3 = 3.56, 3.43, 2.98                                # Turm: Schaft, Glockengeschoss, Achteck (Innenhalbmesser)
XW, XO, ZN, ZS = -6.0, 17.0, -20.6, 8.75                      # Kirche
FX, FY, FN = 5.85, 25.05, 1.14                              # Kirchenfirst und Dachneigung
YW, YO = 14.55, 15.55                                        # Traufe der West- und der Ostseite
WA, OA = (-16.7, -9.1, -1.55), (-16.5, -9.1, -1.6)       # Achsen der Walme und der Steingiebel
NT, ND = (15.07, -22.18), 1.98                               # nordöstliches Türmchen
OT = (-1.80, 7.10)                                           # achteckiges Treppentürmchen
CX = 5.95                                                    # Achse von Südgiebel und Chor
CH = [(-1.25, -20.6), (-1.25, -24.75), (2.05, -29.5), (9.85, -29.5), (13.15, -24.75), (13.15, -20.6)]
SX, SN, SS = -5.55, 8.3, 33.82                               # Saalfirst, Nord- und Südgiebel des Saals
SO, SW_ = .10, -11.25                                        # Saalwände
SA = (27.95, 22.65, 17.25)                                   # Giebelachsen des Saals


# ---------------------------------------------------------------- Helfer
def steine(g, w, s0, s1, y0, y1, frei=(), dichte=.26, oben=None, d=0.0):
    """einzelne Rohsteine, die aus der Schichtung vortreten; frei = ausgesparte Rechtecke (s0, s1, y0, y1) oder Kreise (s, y, r), oben = Wandhöhe über s"""
    if lmlib.GROB or lmlib.FLACH:
        return
    gr, g.grp = g.grp, 'nah'
    rng = np.random.default_rng(int(abs(w.p[0, 0] * 731 + w.p[0, 1] * 317 + s0 * 97 + y0 * 53)) + 7)
    y = math.ceil(y0 / HQ - 1e-6) * HQ
    while y + HQ <= y1 + 1e-6:
        s = s0 + rng.uniform(0, .9)
        while s < s1 - .45:
            l = min(rng.uniform(.55, 1.15), s1 - s)
            if rng.random() < dichte and not (oben and min(oben(s), oben(s + l)) < y + HQ + .30):
                ok = True
                for f in frei:
                    if len(f) == 4:
                        ok &= s + l < f[0] or s > f[1] or y + HQ < f[2] or y > f[3]
                    else:
                        ok &= math.hypot(max(0, abs(s + l / 2 - f[0]) - l / 2), max(0, abs(y + HQ / 2 - f[1]) - HQ / 2)) > f[2]
                if ok:
                    t = rng.uniform(.04, .10)
                    e = .012
                    v = [(s + e, y + e), (s + l - e, y + e), (s + l - e, y + HQ - e), (s + e, y + HQ - e)]
                    i = [(s + .06, y + .05), (s + l - .06, y + .05), (s + l - .06, y + HQ - .05), (s + .06, y + HQ - .05)]
                    k = dict(ash=0, age=float(rng.uniform(.55, 1.0)))
                    n = w.n[0]
                    g.poly(S, [punkt(w, *q, d + t) for q in i], n=(n[0], 0, n[1]), **k)
                    for a in range(4):
                        b = (a + 1) % 4
                        o = ((0, -1), (1, 0), (0, 1), (-1, 0))[a]
                        fuge(g, S, [punkt(w, *v[a], d), punkt(w, *v[b], d), punkt(w, *i[b], d + t), punkt(w, *i[a], d + t)], (n[0] + w.t[0][0] * o[0], o[1], n[1] + w.t[0][1] * o[0]), **k)
            s += l + rng.uniform(0, .8)
        y += HQ
    g.grp = gr


def luft(O, r=.42):
    """Aussparungen der Rohsteine um Öffnungen"""
    return [(o.a - r, o.b + r, o.y0 - .3, float(o.hi(o.ss()).max()) + r) for o in O]


def keilring(g, w, m, y, r0, r1, n, a0=0.0, a1=180.0, vor=.05, d=0.0, k=None):
    """Bogen aus n Keilsteinen zwischen den Winkeln a0 und a1; aus der Ferne ein glatter Ring"""
    k = k or SAND
    if lmlib.FLACH:
        return
    P = lambda a, r: (m + r * math.cos(a), y + r * math.sin(a))
    zu = a1 - a0 > 359
    if lmlib.GROB:
        V = [P(a, r0) for a in np.radians(np.linspace(a1, a0, 9 if not zu else 13))]
        g.sweep(S, V[:-1] if zu else V, [(r1 - r0, 0), (r1 - r0, vor), (0, vor)], w=w, plane='v', base=d, closed=zu, **k)
        return
    gr, g.grp = g.grp, 'nah'
    rng = np.random.default_rng(int(abs(m * 131 + y * 71 + r0 * 17)) + n)
    N, X = np.subtract(w.xz(m, 1.0), w.xz(m, 0)), np.subtract(w.xz(m + .05, 0), w.xz(m - .05, 0)) * 10
    N = (N[0], 0, N[1])
    f = .012 / r1
    for i in range(n):
        a, b = (math.radians(a0 + (a1 - a0) * (i + e) / n) + q * f for e, q in ((0, 1), (1, -1)))
        t = vor + rng.uniform(-.018, .03)
        q = dict(ash=0, age=float(np.clip(k['age'] + rng.uniform(-.16, .22), 0, 1)))
        V = [P(a, r0), P(a, r1), P(b, r1), P(b, r0)]
        g.poly(S, [punkt(w, *p, d + t) for p in V], n=N, **q)
        c = (a + b) / 2
        for p, u, o in ((V[0], V[1], (math.sin(a), -math.cos(a))), (V[1], V[2], (math.cos(c), math.sin(c))), (V[2], V[3], (-math.sin(b), math.cos(b))), (V[3], V[0], (-math.cos(c), -math.sin(c)))):
            fuge(g, S, [punkt(w, *p, d), punkt(w, *u, d), punkt(w, *u, d + t), punkt(w, *p, d + t)], (X[0] * o[0], o[1], X[1] * o[0]), **q)
    g.grp = gr


def kaempfer(g, w, m, y, r0, r1, h=.30, vor=.16, d=0.0, k=DU):
    """Kämpfersteine unter den Enden eines Bogens"""
    if not lmlib.FLACH:
        for q in (-1, 1):
            block(g, w, *sorted((m + q * (r0 - .02), m + q * (r1 + .08))), y - h, y, d - .02, d + vor, S, **k)


def rohr(g, w, s, y0, y1, d=.12):
    """Kupferfallrohr mit Rinnenkessel"""
    if lmlib.GROB:
        return
    fallrohr(g, w, s, y0, y1, d)
    gr, g.grp = g.grp, 'nah'
    g.box(w, s - .13, s + .13, y1 - .02, y1 + .30, .02, .30, KU, faces='flrtb', **KK)
    g.grp = gr


def rinne(g, w, s0, s1, y, d=.10):
    """Kupferrinne auf kleinem Steingesims"""
    g.sweep(S, [(s0, 0), (s1, 0)], [(0, y - .42), (d * .6, y - .30), (d + .10, y - .16), (d + .10, y), (0, y)], w=w, caps=True, **DU)
    g.sweep(KU, [(s0, 0), (s1, 0)], [(d - .02, y), (d + .20, y + .02), (d + .24, y + .16), (d + .16, y + .16), (0, y + .10)], w=w, caps=True, **KK)


def rinnenzug(g, P, y, d=.10):
    """Kupferrinne auf Steingesims um die Ecken eines Grundrisses"""
    g.sweep(S, P, [(0, y - .42), (d * .6, y - .30), (d + .10, y - .16), (d + .10, y), (0, y)], caps=True, **DU)
    g.sweep(KU, P, [(d - .02, y), (d + .20, y + .02), (d + .24, y + .16), (d + .16, y + .16), (0, y + .10)], caps=True, **KK)


def rundfenster(g, w, m, y, r, R=None, yr=None, tief=.42, d=0.0, art='kreuz', n=17, glas=GL, k=HELL, oben_=True):
    """Rundfenster mit Steinkreuz: Laibung, Glas, zwei Pfosten und Querbalken (art 'kreuz') oder Jugendstilmaßwerk (art 'saal'); R = Außenhalbmesser des Bogens über yr. Liefert die Öffnung"""
    o = Op(m, 2 * r, y - r, y + r, 'oval', n=18)
    if lmlib.FLACH:
        g.scheibe(w, m, y, [(r, d + .05), (0, d + .051)], 10, glas, **NN)
        o.flach = True
        return o
    g.sweep(S, o.contour(), [(0, d), (-.0, d - tief)], w=w, plane='v', closed=True, **k)
    scheibchen(g, w, o, d - tief + .02, glas)
    if R:
        yr = y if yr is None else yr
        keilring(g, w, m, yr, r + .10, R, n, d=d, vor=.07)
        kaempfer(g, w, m, yr, r + .10, R, d=d)
        if R - r > .55 and not lmlib.GROB:
            g.sweep(S, [(m + R * math.cos(a), yr + R * math.sin(a)) for a in np.radians(np.linspace(180, 0, 15))], [(.10, 0), (.10, .12), (0, .10), (0, 0)], w=w, plane='v', base=d, caps=True, **DU)
        if not lmlib.GROB:
            keilring(g, w, m, y, r, r + .34, 9, 195, 345, vor=.025, d=d, k=SAND)
    if lmlib.GROB > .2:
        return o
    t, e = d - tief + .20, .085 if r > 1.5 else .075
    h = lambda x, v=1: y + v * math.sqrt(max(0, r * r - x * x))
    p = r * .36
    for q in (-1, 1):
        g.box(w, m + q * p - e, m + q * p + e, h(p, -1) - .02, h(p) + .02, d - tief, t, S, faces='flr', **HELL)
    yb = y + (r * .30 if art == 'kreuz' else r * .22)
    x = math.sqrt(r * r - (yb - y) ** 2)
    g.box(w, m - x, m + x, yb - e, yb + e, d - tief, t + .01, S, faces='ftb', **HELL)
    if art == 'saal' and not lmlib.GROB:
        gr, g.grp = g.grp, 'nah'
        q = r * .64
        bogenstab(g, w, m, yb, p * .98, t - .01, .055, 8, 0, 180)    # Rundbogen über dem Mittelfeld, darin zwei gegenläufige Bögen zur Spitze
        for v in (-1, 1):
            bogenstab(g, w, m + v * p, yb + p, p * .98, t - .01, .05, 6, *((180, 268) if v > 0 else (272, 360)))
            for yy, a in ((yb + r * .24, 1), (yb - r * .36, 1)):
                bogenstab(g, w, m + v * r * .92, yy, r * .27, t - .02, .05, 6, *((92, 262) if v > 0 else (-82, 88)))
        g.tube(S, [punkt(w, m, yb + p * .9, t + .02), punkt(w, m, h(0) - .02, t + .02)], .07, 5, **HELL)
        g.grp = gr
    if not lmlib.GROB and art != 'west':                     # Bleinetz
        gr, g.grp = g.grp, 'nah'
        for yy in np.arange(y - r * .75, y + r * .8, r * .38):
            x = math.sqrt(r * r - (yy - y) ** 2) - .02
            g.tube(EI, [punkt(w, m - x, yy, d - tief + .04), punkt(w, m + x, yy, d - tief + .04)], .016, 3, **NN)
        g.grp = gr
    return o


def fenster(g, w, c, b, y0, top, tief=.36, saum=.0, n=9, d=0.0, glas=GL, k=HELL):
    """Rundbogenfenster, saum = Breite des Keilsteinbogens"""
    o = bogenfenster(g, w, c, b, y0, top - b / 2, .07, tief, 0, glas, d=d, bank=.12, k=k)
    if saum and not lmlib.FLACH:
        keilring(g, w, c, top - b / 2, b / 2 + .08, b / 2 + .08 + saum, n, d=d, vor=.05)
        if not lmlib.GROB:
            g.sweep(S, [(c + (b / 2 + .08 + saum) * math.cos(a), top - b / 2 + (b / 2 + .08 + saum) * math.sin(a)) for a in np.radians(np.linspace(180, 0, 9))], [(.07, 0), (.07, .10), (0, .08), (0, 0)], w=w, plane='v', base=d, caps=True, **DU)
    return o


def schlitz(g, w, c, b, y0, y1, tief=.32, d=0.0, glas='TuerDunkel'):
    """schmales Rechteckfenster"""
    o = Op(c, b, y0, y1)
    if lmlib.FLACH:
        g.rect(w, o.a, o.b, y0, y1, d + .05, glas, **NN)
        o.flach = True
        return o
    g.sweep(S, [(o.a, y0), (o.a, y1), (o.b, y1), (o.b, y0)], [(0, d), (0, d - tief)], w=w, plane='v', closed=True, **HELL)
    scheibchen(g, w, o, d - tief + .01, glas)
    return o


def gsims(g, w, m, F, breite=.44, vor=.16, hinten=.45, zahnung=0.0, age=.95):
    """Giebelabdeckung längs F, auf Wunsch mit gezahnter Unterkante"""
    giebelkante(g, w, F, breite, vor, hinten, S, age=age)
    if zahnung and not lmlib.GROB:
        gr, g.grp = g.grp, 'nah'
        for a, b in zip(F[:-1], F[1:]):
            l = math.dist(a, b)
            n = max(1, int(l / zahnung))
            t = np.subtract(b, a) / l
            u = np.array([t[1], -t[0]])
            for i in range(n):
                p = np.array(a) + t * l * (i + .5) / n + u * (breite * .5)
                q = zahnung * .27
                V = [tuple(p + t * x + u * z_) for x, z_ in ((-q, 0), (q, 0), (q, .12), (-q, .12))]
                flaeche(g, w, V, vor * .8, S, **DU)
                fuge(g, S, [punkt(w, *V[2], 0), punkt(w, *V[3], 0), punkt(w, *V[3], vor * .8), punkt(w, *V[2], vor * .8)], (w.t[0][0] * u[0], u[1], w.t[0][1] * u[0]), **DU)
        g.grp = gr


def tuer(g, w, m, b, y0, ys, tief=.45, d=0.0, oberlicht=True):
    """zweiflügelige Holztür im Rundbogen, darüber Oberlicht; liefert die Öffnung"""
    o = Op(m, b, y0, ys, 'arch', n=12)
    s = o.ss()
    if lmlib.FLACH:
        g.between(w, s, o.lo(s), o.hi(s), d + .05, 'TuerBraun', ash=0, age=.6)
        o.flach = True
        return o
    g.sweep(S, o.contour(), [(0, d), (0, d - tief)], w=w, plane='v', **HELL)
    t = d - tief + .02
    g.between(w, s, np.full_like(s, ys - .02), o.hi(s), t, GL if oberlicht else 'TuerBraun', **NN)
    g.rect(w, o.a, o.b, y0, ys, t, 'TuerBraun', ash=0, age=.45)
    if lmlib.GROB:
        return o
    gr, g.grp = g.grp, 'nah'
    g.box(w, o.a, o.b, ys - .10, ys + .06, t, t + .10, 'TuerBraun', faces='ftb', ash=0, age=.6)
    g.box(w, m - .04, m + .04, y0, ys - .1, t, t + .06, 'TuerBraun', faces='flr', ash=0, age=.8)
    h = ys - .1 - y0
    for q in (-1, 1):
        for u, v in ((.05, .30), (.36, .66), (.72, .95)):
            g.box(w, *sorted((m + q * .12, m + q * (b / 2 - .10))), y0 + h * u, y0 + h * v, t, t + .035, 'TuerBraun', faces='flrtb', ash=0, age=.25)
    for a in np.radians((45, 90, 135)):
        g.tube('TuerBraun', [punkt(w, m + r * math.cos(a), ys + r * math.sin(a), t + .03) for r in (.05, b / 2 - .02)], .025, 4, ash=0, age=.6)
    g.grp = gr
    return o


def treppe(g, w, m, b, y1, n, t=.32, d=0.0, h=.16, mat='StufenSand', wangen=0.0):
    """Freitreppe vor der Wand, n Stufen von der Höhe y1 abwärts"""
    if lmlib.GROB > .2:
        n, h, t = 1, h * n, t * n * .6
    for i in range(n):
        g.box(w, m - b / 2, m + b / 2, UK, y1 - i * h, d - .3, d + t * (i + 1), mat, faces='flrt', ash=0, age=.45)
    if wangen:
        for q in (-1, 1):
            g.box(w, *sorted((m + q * b / 2, m + q * (b / 2 + wangen))), UK, y1 - n * h * .45, d, d + t * (n + 1), S, faces='flrt', **DU)


def strebe_(g, w, s, b, stufen, kopf):
    """Strebepfeiler mit vorkragenden Schrägsteinen: stufen [(y0, y1, Vorsprung)], kopf = Anschnitt an der Wand"""
    for i, (y0, y1, p) in enumerate(stufen):
        q, ye = (stufen[i + 1][2], stufen[i + 1][0]) if i + 1 < len(stufen) else (.02, kopf)
        g.sweep(S, [(s - b / 2, 0), (s - b / 2, p), (s + b / 2, p), (s + b / 2, 0)], [(0, y0), (0, y1)], w=w, **A)
        steine(g, W_(w.xz(s - b / 2, p), w.xz(s + b / 2, p)), 0, b, max(y0, .84), y1, (), .22)
        o, u = .07, .28
        prisma(g, w, s, b / 2 + o, p + o, y1 - .02, b / 2 + o, p + o, y1 + u - .1, S, **DU)
        fuge(g, S, [punkt(w, s + v * (b / 2 + o), y1 - .02, d) for v, d in ((-1, 0), (1, 0), (1, p + o), (-1, p + o))], (0, -1, 0), **DU)
        prisma(g, w, s, b / 2 + o, p + o, y1 + u - .1, b / 2 + (o if i + 1 == len(stufen) else 0), q, ye, S, **DU)


def gelaender(g, w, s, ya, yb, da, db, n=5):
    """eisernes Treppengeländer in der Falllinie"""
    if lmlib.GROB:
        return
    gr, g.grp = g.grp, 'nah'
    k = dict(ash=0, age=.2)
    P = lambda f, h: punkt(w, s, ya + (yb - ya) * f + h, da + (db - da) * f)
    for h in (.12, .95):
        g.tube(EI, [P(0, h), P(1, h)], .026, 4, **k)
    for i in range(n + 1):
        g.tube(EI, [P(i / n, .0), P(i / n, .95)], .022 if 0 < i < n else .035, 4, **k)
    g.grp = gr


# ---------------------------------------------------------------- Turm
def rundwand(c, r, w0, w1, n=16):
    """gekrümmte Wand von Winkel w0 nach w1 (Grad, 0 = Ost, 90 = Süd, Laufrichtung fallend); dazu die Umrechnung Winkel -> Laufmaß"""
    w = Wand(vieleck(c, r, w0, w1, n), glatt=True)
    return w, lambda a: (w0 - a) / (w0 - w1) * w.L


def eckzug(g, L, y0, y1, aus, w2, k=DU):
    """Gesimsstücke um die vier Turmecken, L[i] = halber Abstand von der Mitte der Seite i"""
    for i in range(4):
        a, b = w2[i], w2[(i + 1) % 4]
        sims(g, [a.xz(a.L / 2 + L[i]), a.xz(a.L), b.xz(b.L / 2 - L[(i + 1) % 4])], y0, y1, aus, k=k)


def steinblume(g, c, y0, y1, r):
    """kantige Kreuzblume: Ring, Schaft, vier Arme, Knauf"""
    h, k = y1 - y0, dict(ash=0, age=.95)
    g.lathe(S, c, [(r * .60, y0), (r * .78, y0 + .12 * h), (r * .78, y0 + .20 * h), (r * .50, y0 + .27 * h)], 8, **k)
    waende(g, quadrat(*c, r * .42), y0 + .22 * h, y1 - .08 * h, **k)
    for a, b in ((r, r * .30), (r * .305, r * .99)):
        Q = quadrat(*c, a, b)
        waende(g, Q, y0 + .48 * h, y0 + .78 * h, **k)
        for y, n in ((y0 + .48 * h, -1), (y0 + .78 * h, 1)):
            g.poly(S, [(x, y, z) for x, z in Q], n=(0, n, 0), **k)
    g.lathe(S, c, [(r * .40, y1 - .16 * h), (r * .62, y1 - .11 * h), (r * .62, y1 - .04 * h), (0, y1)], 8, **k)


def turm(g):
    P1, P2 = quadrat(TX, TZ, T1), quadrat(TX, TZ, T2)
    w1, w2 = [W_(P1[i], P1[(i + 1) % 4]) for i in range(4)], [W_(P2[i], P2[(i + 1) % 4]) for i in range(4)]
    ya = 30.6
    for i in range(4):
        glockenseite(g, w1[i], w2[i], i, ya)
    if not lmlib.FLACH:
        eckzug(g, [2.20, 1.83, 1.83, 1.83], 30.32, 30.88, .34, w2)
        eckzug(g, [2.05] * 4, 34.80, 35.12, .17, w2)
        eckzug(g, [2.20] * 4, 37.55, 37.92, .20, w2)
        g.sweep(S, P1, [(.24, UK), (.24, 1.05), (0, 1.35)], closed=True, **DU)
    g.poly(S, [(x, 37.74, z) for x, z in P2], n=(0, 1, 0), **DU)
    # Achteck mit dunklen Schlitzen in den Schrägseiten
    P = acht(C, T3)
    for a, b in zip(P, P[1:] + P[:1]):
        w = W_(a, b)
        O = [schlitz(g, w, w.L / 2, .52, 40.0, 41.9, .40)] if min(abs(w.n[0][0]), abs(w.n[0][1])) > .3 else []
        g.panel(w, 0, w.L, 37.7, 43.42, O, 0, S, **AT)
        if not lmlib.FLACH:
            zahn(g, w, 0, w.L, 43.12, .22, .34, .17)
    g.sweep(S, P, [(0, 43.02), (.05, 43.06), (.05, 43.14), (0, 43.16)], closed=True, **DU)
    g.sweep(S, P, [(0, 43.34), (.20, 43.40), (.24, 43.52), (.24, 43.70), (0, 43.80)], closed=True, **DU)
    R = [(3.00, 43.70), (.30, 58.0)]
    dach_ring(g, S, [(acht(C, r), y) for r, y in R], ash=1.0, age=.82)
    r = lambda y: float(np.interp(y, [q[1] for q in R], [q[0] for q in R]))
    for i in range(4):                                       # Schlitze im Helm
        t = math.radians(90 * i)
        o, u = np.array([math.cos(t), math.sin(t)]), np.array([-math.sin(t), math.cos(t)])
        p = lambda y, s, e: (C[0] + o[0] * (r(y) + e) + u[0] * s, y, C[1] + o[1] * (r(y) + e) + u[1] * s)
        fuge(g, 'TuerDunkel', [p(49.4, -.15, .03), p(49.4, .15, .03), p(51.5, .13, .03), p(51.5, -.13, .03)], (o[0], .1, o[1]), ash=0, age=1)
        if not lmlib.GROB:
            for s in (-1, 1):
                fuge(g, S, [p(49.3, s * .15, .0), p(49.3, s * .15, .12), p(51.6, s * .13, .12), p(51.6, s * .13, 0)], (-u[0] * s, 0, -u[1] * s), **DU)
                fuge(g, S, [p(49.3, s * .15, .12), p(49.3, s * .27, .10), p(51.6, s * .24, .10), p(51.6, s * .13, .12)], (o[0], .1, o[1]), **DU)
                fuge(g, S, [p(49.3, s * .27, .10), p(49.3, s * .27, 0), p(51.6, s * .24, 0), p(51.6, s * .24, .10)], (u[0] * s, 0, u[1] * s), **DU)
    steinblume(g, C, 57.7, 60.45, .54)
    # Ecktürmchen mit Schräge zu den Uhrengiebeln
    h = .37
    for sx in (-1, 1):
        for sz in (-1, 1):
            c = (TX + sx * (T2 - h), TZ + sz * (T2 - h))
            Q = quadrat(*c, h)
            waende(g, Q, 37.7, 39.62, **AT)
            sims(g, Q, 39.45, 39.85, .12, closed=True)
            q = quadrat(*c, h * .74)
            waende(g, q, 39.7, 40.85, **RAU)
            dach_ring(g, S, [(Q, 39.80), (q, 39.95)], **DU)
            u = np.array([sx, sz]) / math.sqrt(2)
            if lmlib.GROB:
                dach_ring(g, S, [(q, 40.85), ([c], 41.35)], **DU)
            else:
                g.tube(S, [(c[0] - u[1] * s, 40.92, c[1] + u[0] * s) for s in (-.34, -.33, .33, .34)], [.02, .33, .33, .02], 8, **DU)
                g.tube(S, [(c[0] + u[0] * .22 - u[1] * s, 40.70, c[1] + u[1] * .22 + u[0] * s) for s in (-.27, -.26, .26, .27)], [.02, .20, .20, .02], 7, **DU)
    for i, w in enumerate(w2):
        for q in (-1, 1):                                    # Flanken neben dem Eckpfeiler
            e = 0 if q < 0 else w.L
            V = [(e - q * 2 * h, 37.72), (e - q * 1.42, 37.72), (e - q * 2 * h, 39.25)]
            flaeche(g, w, V, 0, S, **AT)
            flaeche(g, W_(w.xz(w.L, -.40), w.xz(0, -.40)), [(w.L - s, y) for s, y in V], 0, S, **AT)
            g.dach(S, [punkt(w, *V[1], .0), punkt(w, *V[2], .0), punkt(w, *V[2], -.42), punkt(w, *V[1], -.42)], **DU)
    treppenturm(g)
    halbrund(g)


def glockenseite(g, w1, w2, i, ya):
    """eine Turmseite: Schaft, Schallfenster, Uhr und Uhrengiebel; Seite 0 = Süden mit Balkon"""
    sued = i == 0
    m = w2.L / 2 + (-.18 if sued else 0)
    e = w1.L / 2 - w2.L / 2
    v = T1 - T2
    b, y0, ys = (2.65, 24.8, 28.72) if sued else (2.45, 25.4, 31.35)
    o = Op(m, b, y0, ys, 'arch', n=14)
    dep = .62
    if lmlib.FLACH:
        g.rect(w1, 0, w1.L, UK, ya, 0, S, **AT)
        s = o.ss()
        g.between(w2, s, o.lo(s), o.hi(s), v + .06, 'LadenBraun', ash=0, age=.6)
        O = []
    else:
        g.rect(w1, 0, w1.L, UK, y0, 0, S, **AT)
        d = lambda q: (q[0] + e, q[1])
        if sued:
            g.panel(w1, 0, w1.L, y0, ya, [Op(m + e, b, y0, ys, 'arch', n=14)], 0, S, **AT)
            g.sweep(S, o.contour(), [(0, v), (0, -dep)], w=w2, plane='v', **HELL)
            O = []
        else:
            g.rect(w1, 0, o.a + e, y0, ya, 0, S, **AT)
            g.rect(w1, o.b + e, w1.L, y0, ya, 0, S, **AT)
            for p in ([(o.a, y0), (o.a, ya)], [(o.b, ya), (o.b, y0)]):
                g.sweep(S, p, [(0, v), (0, 0)], w=w2, plane='v', **HELL)
            g.sweep(S, o.contour(), [(0, 0), (0, -dep)], w=w2, plane='v', **HELL)
            O = [Op(m, b, ya, ys, 'arch', n=14)]
        g.dach(S, [punkt(w2, o.a, y0 - .02, v + .10), punkt(w2, o.b, y0 - .02, v + .10), punkt(w2, o.b, y0 + .26, -dep), punkt(w2, o.a, y0 + .26, -dep)], **DU)
        g.rect(w2, o.a, o.b, y0 - .20, y0 - .02, v + .10, S, **DU)
        s = o.ss()
        g.between(w2, s, o.lo(s), o.hi(s), -dep + .02, 'LadenBraun', ash=0, age=1)
        laden(g, w2, o, dep - .05, .33)
        for q in (-1, 1):                                    # zwei Pfosten
            g.box(w2, m + q * b / 6 - .10, m + q * b / 6 + .10, y0 + .1, o.hi(np.array([m + b / 6]))[0] + .02, -dep, -.16, S, faces='flr', **HELL)
        R = b / 2 + .60
        if sued:
            keilring(g, w2, m, ys, b / 2 + .06, R, 13, d=v, vor=.06)
            g.sweep(S, [(m + R * math.cos(a), ys + R * math.sin(a)) for a in np.radians(np.linspace(172, 8, 13))], [(.16, 0), (.16, .22), (.06, .30), (0, .22), (0, 0)], w=w2, plane='v', base=v, caps=True, **DU)
        else:
            keilring(g, w2, m, ys, b / 2 + .06, R, 13, vor=.06)
            g.sweep(S, [(m - R, 30.45)] + [(m + R * math.cos(a), ys + R * math.sin(a)) for a in np.radians(np.linspace(180, 0, 13))] + [(m + R, 30.45)], [(.20, 0), (.20, .16), (.10, .26), (0, .20), (0, 0)], w=w2, plane='v', caps=True, **DU)
    M = w2.L / 2
    if sued and not lmlib.FLACH:
        O = [bogenfenster(g, w2, M - .16 + q * 1.345, .75, 31.6, 33.28, .10, .42, 0, 'TuerDunkel', bank=0) for q in (-1, 0, 1)]
        for q in (-.5, .5):
            saeule(g, w2.xz(M - .16 + q * 1.345, .06), 31.9, 33.30, .13, segs=6, w=w2)
    elif sued:
        for q in (-1, 0, 1):
            g.rect(w2, M - .16 + q * 1.345 - .37, M - .16 + q * 1.345 + .37, 32.0, 33.6, .05, 'TuerDunkel', **NN)
    F = [(0, 37.75), (M - 1.93, 37.75), (M, 41.85), (M + 1.93, 37.75), (w2.L, 37.75)]
    g.panel(w2, 0, w2.L, ya, 37.75, O, 0, S, **AT)
    flaeche(g, w2, F[1:4], 0, S, **AT)
    satteldach(g, w2, M, 1.93, 37.75, 41.85, -(T2 - T3) - .02, -.05)
    steine(g, w1, 0, w1.L, .84, ya, [(m + e - 1.9, m + e + 1.9, y0 - .5, 34)] + ([(M - 2.4, M + 2.6, 28, 34)] if sued else []) + ([(0, w1.L, 0, 18.5)] if i == 3 else [(M - 3.2, M + 3.2, 0, 10.5)] if sued else [(0, 3.2, 0, 7), (4.2, 9, 0, 14.5)] if i == 1 else [(0, 1.8, 0, 14)] if i == 2 else []), .28)
    steine(g, w2, 0, w2.L, ya + .3, 37.4, [(M - 2.5, M + 2.5, 30, 34.6), (M, 36.4, 1.95)] + [(0, 9, 34.6, 35.2)], .28)
    uhr(g, w2, M, 36.4, 1.42, S, 'Zifferblatt', 'Eisen', (2.55, 6.3), 'roemisch', age=.8)
    if lmlib.FLACH:
        return
    st = 2.125
    x = 3.10 if i == 3 else 2.18                             # auf der Westseite laufen die Schrägen bis zum unteren Eckgesims
    gsims(g, w2, M, [(M - x, 41.95 - st * x), (M, 41.95), (M + x, 41.95 - st * x)], .34, .16, .30, .42)
    g.lathe(S, w2.xz(M, -.05), [(.20, 41.9), (.13, 42.05), (.24, 42.28), (.22, 42.45), (0, 42.62)], 6, **DU)
    if not lmlib.GROB:                                       # Reliefdreieck über der Uhr
        gr, g.grp = g.grp, 'nah'
        for y, t in ((38.55, 1.05), (39.05, .80), (39.55, .55)):
            g.sweep(S, [(M - t, y), (M, y + t * 1.75), (M + t, y)], [(.10, 0), (.05, .07), (-.05, .07), (-.10, 0)], w=w2, plane='v', caps=True, ash=0, age=.35)
        g.grp = gr
    if sued:
        balkon(g, w2, M - .22)


def balkon(g, w, m):
    """Balkon der Turmsüdseite auf vier Kragsteinen, Brüstung mit Kreuzmaßwerk"""
    b, t = 2.15, .70
    for s in (m - b + .30, m + b - .30):
        V = [(0, 29.05), (.22, 29.15), (.30, 29.55), (.55, 29.80), (.62, 30.40), (t, 30.55), (t, 30.9), (0, 30.9)]
        for q in (-1, 1):
            fuge(g, S, [punkt(w, s + q * .26, y, d) for d, y in V], (w.t[0][0] * q, 0, w.t[0][1] * q), **DU)
        for (d0, u), (d1, v) in zip(V[:-1], V[1:-1]):
            fuge(g, S, [punkt(w, s - .26, u, d0), punkt(w, s + .26, u, d0), punkt(w, s + .26, v, d1), punkt(w, s - .26, v, d1)], (w.n[0][0], -.4, w.n[0][1]), **DU)
    g.box(w, m - b, m + b, 30.62, 30.98, 0, t + .10, S, faces='flrtb', **DU)
    g.box(w, m - b + .06, m + b - .06, 30.98, 31.96, t - .16, t, S, faces='flr', ash=0, age=.55)
    v = W_(w.xz(m + b - .06, t - .16), w.xz(m - b + .06, t - .16))
    g.rect(v, 0, v.L, 30.98, 31.96, 0, S, **DU)
    for q in (-1, 1):
        block(g, w, *sorted((m + q * (b - .06), m + q * (b - .20))), 30.98, 31.96, 0, t, S, ash=0, age=.6)
    g.box(w, m - b - .02, m + b + .02, 31.94, 32.12, t - .24, t + .08, S, faces='flrtb', **DU)
    if lmlib.GROB:
        return
    gr, g.grp = g.grp, 'nah'
    for i in range(5):                                       # Kreuzmaßwerk
        s = m + (i - 2) * .78
        reif(g, w, s, 31.46, .29, t + .01, .045, S, 10, seg=4, **DU)
        for a in (45, 135):
            c, q = .29 * math.cos(math.radians(a)), .29 * math.sin(math.radians(a))
            g.tube(S, [punkt(w, s - c, 31.46 - q, t + .01), punkt(w, s + c, 31.46 + q, t + .01)], .04, 4, **DU)
    g.grp = gr


def treppenturm(g):
    """rundes Treppentürmchen in der Ecke zwischen Turm und Ostwand"""
    c, r = (18.10, .75), 1.12
    w, s = rundwand(c, r, 100, -170, 14)
    O = [schlitz(g, w, s(a), .30, y, y + 1.0, .25, glas=GL) for a, y in ((-62, 4.4), (-50, 7.4), (-50, 10.2))]
    t = Op(s(-95), .85, .75, 2.95)
    if lmlib.FLACH:
        g.rect(w, t.a, t.b, t.y0, t.y1, .04, 'TuerBraun', ash=0, age=.4)
        t.flach = True
    else:
        g.rect(w, t.a, t.b, t.y0, t.y1, -.14, 'TuerBraun', ash=0, age=.4)
        g.sweep(S, [(t.a, t.y0), (t.a, t.y1), (t.b, t.y1), (t.b, t.y0)], [(.16, 0), (.14, .04), (0, .04), (0, -.16)], w=w, plane='v', **SAND)
        g.rect(w, t.a - .01, t.b + .01, .5, t.y0 + .01, .075, S, **DU)
    g.panel(w, 0, w.L, UK, 13.1, O + [t], 0, S, **A)
    g.sweep(S, w.teil(0, w.L), [(.10, UK), (.10, .95), (0, 1.1)] if lmlib.FLACH else [(.09, UK), (.09, .62), (.01, .74)], **DU)
    sims(g, w.teil(0, w.L), 12.95, 13.35, .16)
    g.lathe(KU, c, [(r - .02, 13.28), (r + .24, 13.30), (r + .26, 13.38), (.80, 14.05), (.05, 15.15)], 12, **KK)
    if not lmlib.GROB:
        for a in range(-165, 110, 22):
            t = math.radians(a)
            g.tube(KU, [(c[0] + q * math.cos(t), y, c[1] + q * math.sin(t)) for q, y in ((r + .25, 13.40), (.80, 14.07), (.06, 15.15))], .025, 3, **KK)
        g.lathe(KU, c, [(.10, 15.05), (.05, 15.25), (.10, 15.35), (0, 15.45)], 6, **KK)


def halbrund(g):
    """halbrunder Vorbau an der Turmsüdseite: Bogenfenster zwischen Säulchen, Kupferkuppel mit Rippen"""
    c, r, z0 = (15.12, 10.0), 2.10, TZ + T1 - .05
    P = [(c[0] - r, z0)] + vieleck(c, r, 180, 0, 20) + [(c[0] + r, z0)]
    w = Wand(P, glatt=True)
    s = lambda a: c[1] - z0 + (180 - a) / 180 * (w.L - 2 * (c[1] - z0))
    M = [s(90 + q * 29) for q in range(3, -4, -1)]
    O = [fenster(g, w, x, .70, 6.98, 8.42, .30, 0) for x in M]
    U = [fenster(g, w, s(a), .60, 2.35, 3.55, .30, .16, 7, d=.14) for a in (118, 62)]
    g.panel(w, 0, w.L, 6.30, 8.95, O, 0, S, **A)
    g.panel(w, 0, w.L, UK, 6.30, U, .14, S, **A)
    if not lmlib.FLACH:
        for a, b in zip(M[:-1], M[1:]):
            saeule(g, w.xz((a + b) / 2, .05), 6.46, 8.10, .16, segs=6, k=SAND)
        g.sweep(S, w.teil(0, w.L), [(.24, UK), (.24, .8), (.14, 1.0)], **DU)
        sims(g, w.teil(0, w.L), 6.18, 6.52, .30)
        g.sweep(S, w.teil(0, w.L), [(.14, 5.42), (.19, 5.46), (.19, 6.02), (.14, 6.06)], ash=0, age=.2)   # Inschriftband, ohne Schrift
    sims(g, w.teil(0, w.L), 8.80, 9.18, .28)
    prof = [(r - .02, 9.16), (r + .30, 9.16), (r + .31, 9.30), (r + .10, 9.34)] + [((r + .1) * math.cos(t), 9.34 + 1.20 * math.sin(t)) for t in np.radians((18, 36, 54, 72))] + [(.05, 10.54)]
    g.lathe(KU, c, prof, 24, 0, 180, **KK)
    H_ = prof[3:]
    V = [(c[0] - q, y) for q, y in H_] + [(c[0] + q, y) for q, y in H_[::-1]]
    for (a, y), (b, v) in zip(V[:-1], V[1:]):                # Tonnenstück zwischen Kuppel und Turmwand
        g.dach(KU, [(a, y, c[1]), (b, v, c[1]), (b, v, z0), (a, y, z0)], **KK)
    for q in (-1, 1):
        g.sweep(KU, [(c[0] - r, z0), (c[0] - r, c[1])] if q < 0 else [(c[0] + r, c[1]), (c[0] + r, z0)], [(-.02, 9.16), (.30, 9.16), (.31, 9.30), (.10, 9.34)], **KK)
    if not lmlib.GROB:
        for a in np.linspace(2, 178, 17):
            t = math.radians(a)
            g.tube(KU, [(c[0] + q * math.cos(t), y + .01, c[1] + q * math.sin(t)) for q, y in H_], .03, 3, **KK)


# ---------------------------------------------------------------- Kirche
class Kreisstueck(Op):
    """Teil einer Kreisöffnung zwischen den Laufmaßen a und b"""

    def __init__(self, c, y, r, a, b):
        super().__init__((a + b) / 2, b - a, y - r, y + r, 'oval')
        self.m, self.y, self.r = c, y, r

    def ss(self, ds=1e9):
        t = np.linspace(math.acos(max(-1, min(1, (self.a - self.m) / self.r))), math.acos(max(-1, min(1, (self.b - self.m) / self.r))), 9 if not lmlib.GROB else 5)
        return self.m + self.r * np.cos(t)

    def hi(self, s):
        return self.y + np.sqrt(np.maximum(0, self.r ** 2 - (np.asarray(s, float) - self.m) ** 2))

    def lo(self, s):
        return 2 * self.y - self.hi(s)

    def contour(self, ds=1e9):
        s = self.ss()
        return [(float(a), float(b)) for a, b in zip(s, self.hi(s))] + [(float(a), float(b)) for a, b in zip(s[::-1], self.lo(s[::-1]))]


def suedgiebel(g):
    """Südgiebel zum Ehrenhof mit Strahlenrelief, großem Fenster, fünf Bogenfenstern und der Portallaube"""
    x0, x1 = -1.10, TX - T1 + .02
    w = W_((x0, ZS), (x1, ZS))
    q = lambda x: x - x0
    m = q(CX)
    yt, st = 25.30, 1.16
    y = lambda s: yt - st * abs(s - m)
    F = [(0, y(0)), (m, yt), (w.L, y(w.L))]
    b, y0, ys = 3.30, 10.70, 13.30
    haupt = Op(m, b, y0, ys, 'arch', n=16)
    seit = [Kreisstueck(m - 2.60, 11.8, 1.12, m - 3.70, m - 2.24), Kreisstueck(m + 2.60, 11.8, 1.12, m + 2.24, m + 3.70)]
    reihe = [fenster(g, w, q(x), .76, 8.95, 10.17, .34, 0, d=0) for x in (3.15, 4.55, 5.95, 7.35, 8.75)]
    sch = [schlitz(g, w, m + d, .30, 19.14 + (.25 if not d else 0), 20.24 + (.25 if not d else 0)) for d in (-.67, 0, .67)]
    tp = .50
    if lmlib.FLACH:
        s = haupt.ss()
        g.between(w, s, haupt.lo(s), haupt.hi(s), .05, GL, **NN)
        for o in seit:
            s = o.ss()
            g.between(w, s, o.lo(s), o.hi(s), .05, GL, **NN)
        for o in seit + [haupt]:
            o.flach = True
    else:
        g.sweep(S, haupt.contour(), [(0, 0), (0, -tp)], w=w, plane='v', **HELL)
        g.dach(S, [punkt(w, haupt.a, y0, .08), punkt(w, haupt.b, y0, .08), punkt(w, haupt.b, y0 + .22, -tp), punkt(w, haupt.a, y0 + .22, -tp)], **DU)
        g.rect(w, haupt.a, haupt.b, y0 - .2, y0, .08, S, **DU)
        scheibchen(g, w, haupt, -tp + .02)
        for o in seit:
            g.sweep(S, o.contour(), [(0, 0), (0, -.36)], w=w, plane='v', closed=True, **HELL)
            s = o.ss()
            g.between(w, s, o.lo(s) - .01, o.hi(s) + .01, -.34, GL, **NN)
        for d in (-1, 1):
            keilring(g, w, m + d * 2.60, 11.8, 1.15, 1.52, 9, *((90, 262) if d < 0 else (-82, 90)), vor=.05)
        keilring(g, w, m, ys, b / 2 + .10, 2.35, 19, vor=.09)
        kaempfer(g, w, m, ys, b / 2 + .10, 2.35, .42)
        g.sweep(S, [(m + 2.35 * math.cos(a), ys + 2.35 * math.sin(a)) for a in np.radians(np.linspace(180, 0, 17))], [(.14, 0), (.14, .16), (0, .14), (0, 0)], w=w, plane='v', caps=True, **DU)
        for d in (-1, 1):                                    # Pfosten und Maßwerk
            g.box(w, m + d * .80 - .11, m + d * .80 + .11, y0 + .1, ys + 1.42, -tp, -.12, S, faces='flr', **HELL)
            if not lmlib.GROB:
                bogenstab(g, w, m + d * 1.22, ys + .10, .38, -.16, .07, 7, 0, 180)
        if not lmlib.GROB:
            bogenstab(g, w, m, ys + .55, .72, -.16, .08, 9, 0, 180)
            gr, g.grp = g.grp, 'nah'
            for h in np.arange(y0 + .7, ys + .2, .62):
                g.tube(EI, [punkt(w, haupt.a, h, -tp + .05), punkt(w, haupt.b, h, -tp + .05)], .018, 3, **NN)
            for t in np.radians(np.linspace(-41, 41, 11)):   # Sonnenstrahlen unter der Giebelspitze
                a, r0, r1 = -math.pi / 2 + t, .55, 3.05 + .35 * abs(math.sin(t * 6.5))
                p = lambda r, e, d: punkt(w, m + r * math.cos(a) - e * math.sin(a), 24.35 + r * math.sin(a) + e * math.cos(a), d)
                V = [p(r0, -.03, .02), p(r1, -.13, .02), p(r1 + .1, 0, .02), p(r1, .13, .02), p(r0, .03, .02)]
                K = [p(r0, 0, .07), p(r1, 0, .10)]
                for P in ([V[0], V[1], K[1], K[0]], [K[0], K[1], V[3], V[4]], [V[1], V[2], K[1]], [V[2], V[3], K[1]]):
                    fuge(g, S, P, (0, 0, 1), **HELL)
            g.grp = gr
    giebelwand(g, w, F, UK, reihe + seit + [haupt] + sch, 0, S, **A)
    frei = luft(reihe + [haupt]) + [(o.m, o.y, 1.5) for o in seit] + [(m - 1.3, m + 1.3, 18.8, 20.9), (m, 24.0, 3.7), (m, ys, 2.7), (3.3, w.L, 0, 5.6)]
    steine(g, w, .1, w.L - .1, .84, 24, frei, .30, y)
    giebelkante(g, w, [(-.15, y(-.15)), (m, yt + .05), (w.L, y(w.L))], .40, .18, .55, S, age=.95)
    if not lmlib.FLACH:
        block(g, w, -.40, .32, y(0) - .75, y(0) - .05, -.45, .26, S, **DU)
        sims(g, [(0, 0), (w.L, 0)], 8.18, 8.44, .13, w=w)
        steinkreuz_(g, w, m, 25.2, 27.3)
        for d, h in ((-1, 22.9), (1, 22.74)):                # frei stehende Bögen vom Knauf zum Kreuzfuß
            s0 = m + d * 2.85
            g.lathe(S, w.xz(s0, -.18), [(.10, y(s0) + .05), (.30, h - .30), (.33, h - .08), (.20, h + .10), (0, h + .16)], 7, **DU)
            V = weich([(m + d * 2.80, h - .1), (m + d * 2.45, 23.62), (m + d * 1.90, 24.40), (m + d * 1.28, 25.05), (m + d * .62, 25.42), (m + d * .10, 25.48)], 3)
            V = V if d < 0 else V[::-1]
            g.sweep(S, V, [(.17, -.36), (.17, .02), (-.15, .02), (-.15, -.36), (.17, -.36)], w=w, plane='v', caps=True, **DU)
        giebelrueck(g, w, F, yt, st, m)
    laube(g)


def weich(P, n):
    return lmlib.weich(P, n)


def giebelrueck(g, w, F, yt, st, m, tief=.53, h=1.3):
    """Rückseite der Giebelabdeckung über dem Dach"""
    n = -w.n[0]
    for (a, b), (c, d) in zip(F[:-1], F[1:]):
        fuge(g, S, [punkt(w, a, b, -tief), punkt(w, c, d, -tief), punkt(w, c, d - h, -tief), punkt(w, a, b - h, -tief)], (n[0], 0, n[1]), **DU)


def steinkreuz_(g, w, m, y0, y1, arm=None, d=-.18):
    """lateinisches Steinkreuz auf Sockel"""
    h = y1 - y0
    arm = arm or h * .29
    t = h * .08
    g.lathe(S, w.xz(m, d), [(h * .20, y0 - .5), (h * .17, y0 + h * .08), (h * .12, y0 + h * .16), (h * .08, y0 + h * .22)], 6, **DU)
    ya = y0 + h * .60
    v, a = W_(w.xz(w.L, d - t), w.xz(0, d - t)), t * .98
    g.box(w, m - t, m + t, y0 + h * .15, y1, d - t, d + t, S, faces='flrt', **DU)
    g.rect(v, w.L - m - t, w.L - m + t, y0 + h * .15, y1, 0, S, **DU)
    g.box(w, m - arm, m + arm, ya - t, ya + t, d - a, d + a, S, faces='flrbt', **DU)
    g.rect(v, w.L - m - arm, w.L - m + arm, ya - t, ya + t, t - a, S, **DU)


def laube(g):
    """Portallaube vor der Südwand: drei Rundbögen auf gedrungenen Säulen, geschwungene Brüstung, Stufen"""
    z = ZS + 1.05
    w, yb = W_((3.55, z), (11.45, z)), 1.18
    s = lambda x: x - 3.55
    X = [(4.76, 1.0), (7.49, 1.0), (10.20, 1.0)]
    O = [Op(s(x), 2 * r, yb, 3.42, 'arch', n=14) for x, r in X]
    v = W_((3.55, ZS), (11.45, ZS))
    if lmlib.FLACH:
        g.rect(w, 0, w.L, UK, 5.15, 0, S, **A)
        for o in O:
            q = o.ss()
            g.between(w, q, o.lo(q), o.hi(q), .05, 'TuerDunkel', **NN)
        g.dach(S, [punkt(w, 0, 5.15, 0), punkt(w, w.L, 5.15, 0), punkt(w, w.L, 5.3, -1.1), punkt(w, 0, 5.3, -1.1)], **DU)
        g.rect(W_((3.55, ZS), (3.55, z)), 0, 1.05, UK, 5.15, 0, S, **A)
        g.rect(W_((11.45, z), (11.45, ZS)), 0, 1.05, UK, 5.15, 0, S, **A)
        return
    k = dict(ash=1.0, age=.30)
    kr = 3.42
    # Bogenwand über den Kämpfern, Pfeiler an den Enden, Säulen dazwischen
    oben = [Op(s(x), 2 * r, kr, kr, 'arch', n=14) for x, r in X]
    welle = lambda q: 5.12 + .16 * np.cos((np.asarray(q, float) - s(4.76)) * 2 * math.pi / 2.72)
    S_ = np.linspace(0, w.L, 25 if not lmlib.GROB else 7)
    giebelwand(g, w, [(float(a), float(welle(a))) for a in S_], kr, oben, 0, S, **k)
    r_ = W_((11.45, z - .55), (3.55, z - .55))
    g.panel(r_, 0, r_.L, kr, 4.62, [Op(r_.L - o.c, o.w, kr, kr, 'arch', n=14) for o in oben], 0, S, **k)
    for o in oben:
        g.sweep(S, [p for p in o.contour() if p[1] >= kr - 1e-6], [(0, 0), (0, -.55)], w=w, plane='v', **HELL)
        keilring(g, w, o.c, kr, o.w / 2 + .03, o.w / 2 + .40, 11, vor=.05, k=HELL)
    g.sweep(S, [(float(a), float(welle(a))) for a in S_], [(.12, -.60), (.10, .12), (-.02, .12), (-.06, 0)], w=w, plane='v', caps=True, **DU)
    for i, x in enumerate((6.05, 8.88)):
        c = (x, z - .28)
        e = .40
        g.poly(S, [(a, kr, b) for a, b in quadrat(*c, e, .28)], n=(0, -1, 0), **HELL)
        g.lathe(S, c, [(.42, yb), (.42, yb + .16), (.31, yb + .28), (.29, 2.85), (.33, 2.92), (.42, 3.18)], 10, **HELL)
        g.box(w, s(x) - .42, s(x) + .42, 3.16, kr + .01, -.58, .03, S, faces='flrkb', **SAND)
    for a, b in ((0, O[0].a), (O[2].b, w.L)):
        block(g, w, a, b, yb - .1, kr + .01, -.55, 0, S, **dict(k))
        g.box(w, a - .02, b + .04, kr - .30, kr, -.55, .07, S, faces='flrtb', **SAND)
    for x in (3.55, 11.45):                                  # Wangen
        P = ((x, ZS), (x, z)) if x < 5 else ((x, z), (x, ZS))
        g.rect(W_(*P), 0, 1.05, UK, 5.15, 0, S, **k)
        e = .04 if x < 5 else -.04
        g.rect(W_((x + e, P[1][1]), (x + e, P[0][1])), 0, 1.05, .9, 5.0, 0, S, **SAND)
    g.poly(S, [(3.55, 4.60, ZS), (11.45, 4.60, ZS), (11.45, 4.60, z), (3.55, 4.60, z)], n=(0, -1, 0), ash=0, age=.5)
    g.dach(S, [punkt(w, 0, 5.02, -.5), punkt(w, w.L, 5.02, -.5), punkt(w, w.L, 5.25, -1.05), punkt(w, 0, 5.25, -1.05)], **DU)
    g.poly('StufenSand', [(3.55, yb, ZS - .4), (11.45, yb, ZS - .4), (11.45, yb, z + .02), (3.55, yb, z + .02)], n=(0, 1, 0), ash=0, age=.5)
    # Türen und Fenster in der Kirchenwand
    for x in (4.76, 7.49):
        tuer_vor(g, v, s(x), 1.62, yb, 3.05)
    o = Op(s(10.2), 1.35, 2.05, 3.30, 'arch', n=10)
    q = o.ss()
    g.between(v, q, o.lo(q), o.hi(q), .02, GL, **NN)
    g.sweep(S, o.contour(), [(.14, 0), (.12, .09), (0, .09), (0, .02)], w=v, plane='v', **HELL)
    for i, (y_, d) in enumerate(((1.02, .36), (.86, .72), (.70, 1.08))):
        g.box(w, -.1, w.L + (0 if i else .0), UK, y_, 0, d, 'StufenSand', faces='flrt', ash=0, age=.45)


def tuer_vor(g, w, m, b, y0, ys):
    """Tür vor der geschlossenen Wand, mit vortretendem Gewände"""
    o = Op(m, b, y0, ys, 'arch', n=10)
    s = o.ss()
    g.between(w, s, o.lo(s), o.hi(s), .03, 'TuerBraun', ash=0, age=.45)
    g.sweep(S, o.contour(), [(.16, 0), (.14, .16), (0, .16), (0, .03)], w=w, plane='v', **HELL)
    if lmlib.GROB:
        return
    gr, g.grp = g.grp, 'nah'
    g.box(w, o.a, o.b, ys - .06, ys + .08, .03, .12, 'TuerBraun', faces='ftb', ash=0, age=.7)
    g.box(w, m - .04, m + .04, y0, ys, .03, .09, 'TuerBraun', faces='flr', ash=0, age=.9)
    h = ys - y0
    for q in (-1, 1):
        for u, v in ((.06, .30), (.36, .66), (.72, .92)):
            g.box(w, *sorted((m + q * .12, m + q * (b / 2 - .10))), y0 + h * u, y0 + h * v, .03, .065, 'TuerBraun', faces='flrtb', ash=0, age=.2)
    g.grp = gr


def westseite(g):
    """Westwand der Kirche: drei Rundfenster, zwei Strebepfeiler, durchlaufende Kupferrinne unter den Walmen"""
    w = W_((XW, -20.3), (XW, 2.12))
    s = lambda z: z + 20.3
    O = [rundfenster(g, w, s(z + (.75 if z < -15 else .35 if z < -5 else 0)), 11.28, 1.80, 2.34, glas='GlasStriesen') for z in WA]
    g.panel(w, 0, w.L, UK, YW, O, 0, S, **A)
    steine(g, w, .1, w.L - .1, .84, 13.9, [(o.c, 11.28, 2.6) for o in O] + [(s(z) - .8, s(z) + .8, 0, 13) for z in (-13.0, -5.4)], .30)
    rinne(g, w, -.35, w.L + .02, YW)
    for z in (-13.0, -5.4):
        strebe_(g, w, s(z), .95, [(UK, 6.4, 1.15), (7.2, 11.7, .75)], 12.85)
    rohr(g, w, s(-12.25), .6, YW - .1)
    rohr(g, w, .25, .6, YW - .1)
    g.sweep(S, [(0, 0), (w.L, 0)], [(.18, UK), (.18, 1.0), (0, 1.25)], w=w, caps=True, **DU)
    n = W_((CH[0][0], -20.3), (XW, -20.3))
    g.rect(n, 0, n.L, UK, YW, 0, S, **A)
    rinne(g, n, 0, n.L + .3, YW)
    e = W_((XW, 2.12), (-2.4, 2.12))
    g.rect(e, 0, e.L, 6, YW, 0, S, **A)
    rinne(g, e, 0, e.L, YW)


def ostseite(g):
    """Ostwand: drei Steingiebel mit Rundfenstern, darunter Dreiergruppen und Bogenfenster, Strebepfeiler, Kupferrohre"""
    za, ze = 1.60, -20.20
    w = W_((XO, za), (XO, ze))
    s = lambda z: za - z
    O, L = [], []
    for z in OA:
        m = s(z)
        O.append(rundfenster(g, w, m, 11.70, 1.92, 2.52, 11.95, glas='GlasStriesen'))
        for d in (-1.28, 0, 1.28):
            O.append(fenster(g, w, m + d, .78, 6.35, 9.02 + (.22 if not d else 0), .40, .20, 7))
        for d in (-1.42, 1.42):
            O.append(fenster(g, w, m + d, .95, 1.85, 4.40, .42, .28, 9))
    g.panel(w, 0, w.L, UK, YO, O, 0, S, **A)
    steine(g, w, .1, w.L - .1, .84, YO - .3, luft([o for o in O if o.kind != 'oval'], .4) + [(s(z), 11.8, 2.75) for z in OA] + [(s(z) - .8, s(z) + .8, 0, 14) for z in (-19.45, -12.95, -5.35)], .36)
    for z in (-19.55, -12.95, -5.35):
        strebe_(g, w, s(z), 1.10, [(UK, 5.35, 1.35), (6.2, 12.25, .92)], 13.5)
    for z in (-13.75, -6.1, -19.95):
        rohr(g, w, s(z), .5, YO - .2, .14)
    g.sweep(S, [(0, 0), (w.L, 0)], [(.22, UK), (.22, 1.05), (.12, 1.2), (.12, 1.55), (0, 1.75)], w=w, caps=True, **DU)
    # Giebel
    h, yf, yt = 2.42, 16.0, 20.95
    gr = [0] + [q for z in OA[::-1] for q in (s(z) - h, s(z) + h)] + [w.L]
    for a, b in zip(gr[::2], gr[1::2]):
        if b - a > .1:
            rinne(g, w, a, b, YO + .12, .12)
    for z in OA:
        m = s(z)
        Q = [schlitz(g, w, m + d, .26, 17.55, 18.75 + (.3 if not d else 0), .3) for d in (-.48, 0, .48)]
        F = [(m - h, yf), (m, yt), (m + h, yf)]
        giebelwand(g, w, F, YO, Q, 0, S, **A)
        for q in (-1, 1):                                    # Rückseite und Wangen des frei stehenden Giebels
            e = m + q * h
            flaeche(g, W_(w.xz(w.L, -.5), w.xz(0, -.5)), sorted([(w.L - e, YO), (w.L - e, yf), (w.L - m, yt), (w.L - m, YO)], key=lambda p: math.atan2(p[1] - 17.5, p[0] - (w.L - (e + m) / 2))), 0, S, **DU)
            fuge(g, S, [punkt(w, e, YO, 0), punkt(w, e, yf, 0), punkt(w, e, yf, -.5), punkt(w, e, YO, -.5)], (w.t[0][0] * q, 0, w.t[0][1] * q), **DU)
        steine(g, w, m - h + .1, m + h - .1, YO, yt - .6, [(m, 18.2, 1.25)], .28, lambda a: yt - (yt - yf) / h * abs(a - m))
        gsims(g, w, m, F, .46, .20, .56)
        if lmlib.FLACH:
            continue
        for q in (-1, 1):
            block(g, w, *sorted((m + q * (h - .12), m + q * (h + .30))), yf - .62, yf + .02, -.4, .30, S, **DU)
        block(g, w, m - .24, m + .24, yt - .15, yt + .35, -.5, .20, S, **DU)


def kirche(g):
    suedgiebel(g)
    westseite(g)
    ostseite(g)
    # Nordgiebel über dem Chordach
    w = W_((XO - 1.9, ZN), (-3.7, ZN))
    m = XO - 1.9 - FX
    y = lambda s: FY + .25 - FN * abs(s - m)
    F = [(0, y(0)), (m, y(m)), (w.L, y(w.L))]
    giebelwand(g, w, F, 9.0, (), 0, S, **A)
    giebelkante(g, w, [(p[0], p[1] + .05) for p in F], .40, .16, .55, S, age=.95)
    steine(g, w, .3, w.L - .3, 15, 24, (), .25, y)
    if not lmlib.FLACH:
        steinkreuz_(g, w, m, 25.25, 27.15, d=.04)
        giebelrueck(g, w, F, 0, 0, 0)


def tuermchen(g):
    """nordöstliches Türmchen mit Ziegelpyramide, Eingangsvorbau und runder Kapelle"""
    P = quadrat(*NT, ND)
    y1 = 18.55
    for i, w in enumerate(seiten(P)):
        m = w.L / 2
        O = [fenster(g, w, m + d, .52, 16.75, 17.75, .32, .14, 5) for d in (-.80, 0, .80)] if i != 3 else []
        for d in (-.40, .40) if O and not lmlib.FLACH else ():
            saeule(g, w.xz(m + d, .05), 16.45, 17.52, .11, segs=6, w=w)
        if i == 1:
            O += [fenster(g, w, m, .82, 6.55, 8.40, .36, .30, 9), schlitz(g, w, m - .9, .22, 11.9, 13.5)]
        if i == 2:
            O += [schlitz(g, w, m, .22, 14.2, 15.6)]
        g.panel(w, 0, w.L, UK, y1 + .5, O, 0, S, **A)
        steine(g, w, 0, w.L, .84, 16, luft([o for o in O if o.y0 < 16]) + ([(m - 1.7, m + 1.7, 0, 6.4)] if i == 1 else [(0, 9, 0, 13)] if i == 2 else [(0, 9, 0, 16.4)] if i == 0 else []), .34)
        if not lmlib.FLACH:
            zahn(g, w, 0, w.L, y1 - .22, .22, .24, .10)
    sims(g, P, y1 + .06, y1 + .40, .24, closed=True)
    g.sweep(KU, P, [(.10, y1 + .40), (.30, y1 + .42), (.36, y1 + .58), (.26, y1 + .58), (0, y1 + .50)], closed=True, **KK)
    R = [(ND + .24, y1 + .52), (ND - .30, y1 + 1.55), (.10, 24.55)]
    dach_ring(g, B, [(quadrat(*NT, a), y) for a, y in R], **BA)
    if not lmlib.GROB:
        for sx in (-1, 1):
            for sz in (-1, 1):
                g.tube(B, [(NT[0] + sx * a, y + .02, NT[1] + sz * a) for a, y in R], .09, 5, **BA)
    kupferknauf(g, NT, 24.45, 25.35)
    if not lmlib.FLACH:
        g.tube(EI, [(NT[0], 25.3, NT[1]), (NT[0], 25.75, NT[1])], .03, 4, **NN)
        w = W_((NT[0], NT[1] - 1), (NT[0], NT[1] + 1))       # Wetterhahn, von beiden Seiten
        V = [(.58, 25.95), (.80, 25.72), (1.10, 25.70), (1.28, 25.95), (1.42, 26.32), (1.30, 26.30), (1.14, 26.02), (.86, 26.02), (.66, 26.35), (.56, 26.18)]
        for s_, d in ((1, .012), (-1, -.012)):
            g.poly(EI, [punkt(w, *p, d) for p in V], n=(w.n[0][0] * s_, 0, w.n[0][1] * s_), **NN)
    vorbau(g)
    # runde Kapelle vor der Nordseite
    c, ra = (NT[0] + .13, -25.70), 1.90
    w = Wand([(c[0] + ra, NT[1] - ND + .05)] + vieleck(c, ra, 0, -180, 14) + [(c[0] - ra, NT[1] - ND + .05)], glatt=True)
    l = c[1] * -1 + (NT[1] - ND + .05)
    s = lambda a: l - a / 180 * (w.L - 2 * l)
    t = Op(s(-106), .92, .35, 1.95, 'arch', n=8)
    O = [fenster(g, w, s(-18), .85, 1.75, 3.35, .32, .26, 8), t] + [fenster(g, w, s(a), .60, 6.9, 8.4, .30, .16, 7) for a in (-50, -130)]
    if lmlib.FLACH:
        g.rect(w, t.a, t.b, t.y0, 2.2, .05, 'TuerBraun', ash=0, age=.5)
        t.flach = True
    else:
        g.sweep(S, t.contour(w.ds), [(0, 0), (0, -.24)], w=w, plane='v', **HELL)
        q = t.ss(w.ds)
        g.between(w, q, t.lo(q), t.hi(q), -.22, 'TuerBraun', ash=0, age=.5)
        keilring(g, w, t.c, t.y1, .50, .90, 11, vor=.05)
    g.panel(w, 0, w.L, UK, 9.45, O, 0, S, **A)
    T_ = w.teil(0, w.L)
    sims(g, T_, 5.72, 6.02, .14)
    g.sweep(S, T_, [(.12, UK), (.12, .3), (0, .5)], **DU)
    sims(g, T_, 9.20, 9.55, .20)
    g.sweep(KU, T_, [(.12, 9.55), (.32, 9.57), (.36, 9.72), (.26, 9.72), (0, 9.66)], **KK)
    a = ra + .28
    g.lathe(B, c, [(a, 9.64), (.03, 13.0)], 14, -180, 0, **BA)
    for q in (-1, 1):
        g.dach(B, [(c[0] + q * a, 9.64, c[1]), (c[0], 13.0, c[1]), (c[0], 13.0, NT[1] - ND), (c[0] + q * a, 9.64, NT[1] - ND)], **BA)


def kupferknauf(g, c, y0, y1):
    h = y1 - y0
    if lmlib.GROB:
        fernprofil(g, KU, c, [(.24, y0), (.12, y0 + h * .4), (.16, y0 + h * .7), (0, y1)], 5, **KK)
        return
    g.lathe(KU, c, [(.27, y0 - .12), (.12, y0 + h * .28), (.10, y0 + h * .40), (.22, y0 + h * .50), (.10, y0 + h * .62), (.10, y0 + h * .72), (.19, y0 + h * .84), (0, y1)], 8, **KK)


def vorbau(g):
    """Eingang im Türmchen: Rundbogen auf zwei Säulen unter steilem Giebel, kleines Ziegeldach, vier Stufen"""
    x1, h, yf, yt = 18.40, 1.42, 4.15, 6.20
    zc = NT[1] + .10
    w = W_((x1, zc + h), (x1, zc - h))
    b, ys, yb = 1.36, 3.10, 1.18
    F = [(0, yf - .35), (0.001, yf - .3), (h, yt), (2 * h - .001, yf - .3), (2 * h, yf - .35)]
    st = (yt - yf + .3) / h
    if lmlib.FLACH:
        giebelwand(g, w, [(0, yf - .3), (h, yt), (2 * h, yf - .3)], UK, (), 0, S, **SAND)
        o = Op(h, b, yb, ys, 'arch', n=6)
        q = o.ss()
        g.between(w, q, o.lo(q), o.hi(q), .04, 'TuerBraun', ash=0, age=.8)
    else:
        o = Op(h, b, ys, ys, 'arch', n=12)
        giebelwand(g, w, [(0, yf - .3), (h, yt), (2 * h, yf - .3)], ys, [o], 0, S, ash=1.0, age=.25)
        g.sweep(S, [p for p in o.contour() if p[1] > ys - 1e-6], [(0, 0), (0, -.42)], w=w, plane='v', **HELL)
        keilring(g, w, h, ys, b / 2 + .02, b / 2 + .42, 9, vor=.04, k=HELL)
        v = W_((x1 - .42, zc - h), (x1 - .42, zc + h))
        giebelwand(g, v, [(0, yt - .12 - st * h), (h, yt - .12), (2 * h, yt - .12 - st * h)], ys, [Op(h, b, ys, ys, 'arch', n=12)], 0, S, **SAND)
        for q in (-1, 1):
            e = h + q * (h + b / 2) / 2
            block(g, w, *sorted((h + q * (b / 2 - .02), h + q * (h + .04))), ys - .34, ys + .01, -.46, .05, S, **HELL)
            g.poly(S, [(*w.xz(s_, d_)[:1], ys - .335, *w.xz(s_, d_)[1:]) for s_, d_ in ((h + q * (b / 2 - .02), .05), (h + q * (h + .04), .05), (h + q * (h + .04), -.46), (h + q * (b / 2 - .02), -.46))], n=(0, -1, 0), **SAND)
            g.lathe(S, w.xz(e, -.22), [(.30, yb - .3), (.30, yb + .20), (.22, yb + .34), (.20, ys - .62), (.30, ys - .36), (.30, ys - .33)], 9, **SAND)
            g.box(w, *sorted((h + q * (b / 2 - .02), h + q * (h + .06))), UK, yb + .02, -.5, .06, S, faces='flrt', **DU)
        gsims(g, w, h, [(-.16, yt + .06 - st * (h + .16)), (h, yt + .06), (2 * h + .16, yt + .06 - st * (h + .16))], .26, .12, .30)
        g.lathe(S, w.xz(h, -.05), [(.15, yt), (.10, yt + .2), (.17, yt + .32), (0, yt + .5)], 6, **DU)
        t = W_((NT[0] + ND, zc + h), (NT[0] + ND, zc - h))
        tuer_vor(g, t, h, 1.30, yb, 2.95)
        g.poly('StufenSand', [(17.0, yb, zc + h), (x1, yb, zc + h), (x1, yb, zc - h), (17.0, yb, zc - h)], n=(0, 1, 0), ash=0, age=.5)
    for q in (-1, 1):                                        # Seitenwände, Dach und Rinne
        z, yw = zc + q * h, yt - .08 - st * h
        p = W_((17.0, z), (x1 - (0 if lmlib.FLACH else .44), z)) if q > 0 else W_((x1 - (0 if lmlib.FLACH else .44), z), (17.0, z))
        g.rect(p, 0, p.L, UK, yw, 0, S, **A)
        if not lmlib.FLACH:
            o_ = W_((x1 - .46, z), (x1, z)) if q > 0 else W_((x1, z), (x1 - .46, z))
            g.rect(o_, 0, o_.L, ys - .02, yw, 0, S, **SAND)
            fuge(g, S, [(17.0, yw - .04, z), (x1 - .2, yw - .04, z), (x1 - .2, yt - .12, zc), (17.0, yt - .12, zc)], (0, -1, -q), **SAND)
            i = W_(p.xz(p.L, -.05), p.xz(0, -.05))
            g.rect(i, 0, i.L, .8, yw + .04, 0, S, **SAND)
            e_ = W_((x1 - .44, z), (x1 - .44, z - q * .05)) if q > 0 else W_((x1 - .44, z + .05), (x1 - .44, z))
            g.rect(e_, 0, e_.L, .8, yw, 0, S, **SAND)
        e = q * (h + .20)
        g.dach(B, [(17.0, yt - .08 - st * (h + .20), zc + e), (x1 - .1, yt - .08 - st * (h + .20), zc + e), (x1 - .1, yt - .08, zc), (17.0, yt - .08, zc)], **BA)
        if not lmlib.GROB:
            y = yt - .10 - st * (h + .20)
            L = [(17.0, zc + q * (h + .06)), (x1 - .30, zc + q * (h + .06))]
            g.sweep(KU, L if q > 0 else L[::-1], [(0, y - .10), (.16, y - .08), (.20, y + .06), (.12, y + .06), (0, y)], caps=True, **KK)
    treppe(g, w, h, 2.1, yb - .16, 4, .30, .06, .20)
    gelaender(g, w, h + 1.0, yb - .1, yb - .85, .15, 1.3, 2)


def chor(g):
    """vieleckiger Chor mit Rundbogenfenstern unter dem Traufgesims, Nordbau und Schornstein"""
    P = CH[::-1]
    for i, (a, b) in enumerate(zip(P[:-1], P[1:])):
        w = W_(a, b)
        m = w.L / 2
        O = [fenster(g, w, m + d, 1.30, 7.9, 12.0, .45, .36, 11) for d in ((-2.1, 0, 2.1) if i == 2 else (0,))] if 0 < i < 4 else []
        g.panel(w, 0, w.L, UK, 14.65, O, 0, S, **A)
        steine(g, w, 0, w.L, .84, 13.8, luft(O, .6), .36)
    if not lmlib.FLACH:
        for y in (1.25, 5.85):
            g.sweep(S, P, [(.18, UK), (.18, 1.0), (0, 1.25)] if y < 2 else [(0, 5.60), (.10, 5.68), (.10, 5.82), (0, 6.0)], caps=True, **DU)
        for p in P[1:5]:                                     # wasserspeierartige Kragsteine an den Traufecken
            n = np.array(p) - (CX, -23.5)
            n = n / np.linalg.norm(n)
            g.tube(S, [(p[0] + n[0] * t, y, p[1] + n[1] * t) for t, y in ((-.1, 14.15), (.45, 14.30), (.80, 14.25), (.82, 14.23))], [.20, .19, .17, .02], 6, **DU)
    sims(g, P, 14.20, 14.65, .22)
    g.sweep(KU, P, [(.10, 14.65), (.30, 14.67), (.34, 14.83), (.24, 14.83), (0, 14.75)], caps=True, **KK)
    # Nordbau
    N_ = [(CH[0][0] + .1, -31.45), (-7.0, -31.45), (-7.0, -20.0), (XW, -20.0)]
    ops = {}
    for i, (a, b) in enumerate(zip(N_[:-1], N_[1:])):
        w = W_(a, b)
        n = (2, 4, 0)[i]
        O = [fenster(g, w, w.L * (j + .5) / n, .85, 1.7, 3.5, .34, .22, 7) for j in range(n)]
        g.panel(w, 0, w.L, UK, 5.15, O, 0, S, **A)
        steine(g, w, 0, w.L, .84, 5, luft(O), .30)
    rinnenzug(g, N_, 5.15, .08)
    x0, x1, z1, z2 = -2.35, 3.65, -34.35, -29.4              # Giebelteil
    w = W_((x1, z1), (x0, z1))
    m = w.L / 2
    O = [fenster(g, w, m + d, .85, 1.7, 3.7, .34, .24, 7) for d in (-1.2, 1.2)] + [schlitz(g, w, m, .30, 5.6, 7.0)]
    giebelwand(g, w, [(0, 4.9), (m, 8.55), (w.L, 4.9)], UK, O, 0, S, **A)
    steine(g, w, 0, w.L, .84, 8, luft(O), .3, lambda s: 8.4 - 1.22 * abs(s - m))
    gsims(g, w, m, [(-.1, 4.95), (m, 8.70), (w.L + .1, 4.95)], .36, .14, .45)
    for a, b in (((x1, z2), (x1, z1)), ((x0, z1), (x0, -31.4))):
        e = W_(a, b)
        g.rect(e, 0, e.L, UK, 4.85, 0, S, **A)
        steine(g, e, 0, e.L, .84, 4.4, (), .3)
        rinne(g, e, 0, e.L, 4.85, .08)
    # Schornstein mit Steigkorb
    c = (-.80, -21.25)
    waende(g, quadrat(*c, .78), 8, 20.05, **A)
    sims(g, quadrat(*c, .78), 19.95, 20.35, .10, closed=True)
    waende(g, quadrat(*c, .52), 20.15, 24.65, mat=Z, ash=1.0, age=.30)
    g.poly(S, [(x, 20.25, z) for x, z in quadrat(*c, .80)], n=(0, 1, 0), **DU)
    g.poly(Z, [(x, 24.65, z) for x, z in quadrat(*c, .52)], n=(0, 1, 0), ash=0, age=1)
    a, b = (c[0] + .77, -21.55), (.95, -21.55)               # Verbindung zum Giebel mit schräger Abdeckung
    for (p, q_), y in (((b, a), 0), (((a[0], -20.95), (b[0], -20.95)), 1)):
        w = W_(p, q_)
        h = [19.70, 18.80]
        giebelwand(g, w, [(0, h[0] if y else h[1]), (w.L, h[1] if y else h[0])], 16.5, (), 0, S, **A)
    g.dach(S, [(a[0], 19.77, -21.63), (b[0], 18.87, -21.63), (b[0], 18.87, -20.87), (a[0], 19.77, -20.87)], **DU)
    g.rect(W_((b[0], -20.95), (b[0], -21.55)), 0, .6, 16.5, 18.85, 0, S, **DU)
    if not lmlib.GROB:
        gr, g.grp = g.grp, 'nah'
        k = dict(ash=0, age=.2)
        Q = quadrat(*c, .60)
        g.sweep(EI, Q, [(-.02, 23.65), (.02, 23.65), (.02, 23.73), (-.02, 23.73)], closed=True, **k)
        for y in (25.15, 25.70):
            g.tube('Zink', [(x, y, z) for x, z in Q + Q[:1]], .022, 4, **k)
        for x, z in Q:
            g.tube('Zink', [(x, 23.75, z), (x, 25.70, z)], .022, 4, **k)
        g.tube('Zink', [(c[0] + .75, 20.35, c[1] + .5), (c[0] + .75, 25.70, c[1] + .5)], .022, 4, **k)
        g.tube('Zink', [(c[0] + .75, 20.35, c[1] + .1), (c[0] + .75, 25.70, c[1] + .1)], .022, 4, **k)
        for y in np.arange(20.6, 25.5, .42):
            g.tube('Zink', [(c[0] + .75, y, c[1] + .1), (c[0] + .75, y, c[1] + .5)], .015, 3, **k)
        g.grp = gr


def achtort(g):
    """achteckiges Treppentürmchen in der Ecke von Kirche und Saal, Ziegelhelm mit Kupferknauf"""
    P = acht(OT, 1.58)
    for a, b in zip(P, P[1:] + P[:1]):
        w = W_(a, b)
        O = [fenster(g, w, w.L / 2, .55, 18.1, 19.25, .30, .16, 5)]
        g.panel(w, 0, w.L, 11.5, 19.9, O, 0, S, **A)
        steine(g, w, 0, w.L, 14.6, 17.6, (), .30)
        if not lmlib.FLACH:
            zahn(g, w, 0, w.L, 19.56, .16, .26, .08)
    if not lmlib.FLACH:
        sims(g, P, 14.05, 14.45, .16, closed=True)
        sims(g, P, 17.55, 17.85, .10, closed=True)
    sims(g, P, 19.72, 20.05, .18, closed=True)
    g.sweep(KU, P, [(.08, 20.05), (.24, 20.07), (.28, 20.24), (.20, 20.24), (0, 20.16)], closed=True, **KK)
    R = [(1.80, 20.18), (1.48, 20.95), (.12, 24.55)]
    dach_ring(g, B, [(acht(OT, a), y) for a, y in R], ash=1.0, age=.12)
    if not lmlib.GROB:
        for i in range(8):
            g.tube(B, [(acht(OT, a)[i][0], y + .02, acht(OT, a)[i][1]) for a, y in R], .07, 4, ash=1, age=.1)
    kupferknauf(g, OT, 24.45, 25.9)


# ---------------------------------------------------------------- Gemeindesaal
YS = 10.25                                                   # Traufe des Saals


def rautenfries(g, w, s0, s1, y0, y1, n, frei=(), d=.012):
    """Rautenmuster aus hellen und dunklen Steinen, n Rauten in der Höhe"""
    if lmlib.GROB or lmlib.FLACH:
        return
    gr, g.grp = g.grp, 'nah'
    h = (y1 - y0) / n / 2
    m = max(1, int((s1 - s0) / (2 * h)))
    s0 = (s0 + s1) / 2 - m * h
    for i in range(2 * n - 1):
        for j in range(m - (i % 2)):
            s, y = s0 + h * (2 * j + 1 + i % 2), y0 + h * (i + 1)
            if any(math.hypot(s - f[0], y - f[1]) < f[2] + h * .8 for f in frei):
                continue
            e = h * .92
            flaeche(g, w, [(s - e, y), (s, y - e), (s + e, y), (s, y + e)], d, S, ash=0, age=.02 if i % 2 else .80)
    g.grp = gr


def saal(g):
    """Gemeindesaal: Ostseite mit drei Zwerchgiebeln, Nordgiebel über dem Verbinder, Südfront"""
    w = W_((SO, SS), (SO, ZS))
    s = lambda z: SS - z
    O = [rundfenster(g, w, s(z), 7.70, 1.42, 2.05, 7.75, .40, art='saal', n=17) for z in SA]
    O += [fenster(g, w, s(z), .80, 6.55, 8.40, .34, .24, 7) for z in (13.3, 11.2, 31.9)]
    K = [33.69 - 3.01 * i for i in range(9)]
    for i in (1, 3, 5, 7):
        O.append(fenster(g, w, s((K[i] + K[i + 1]) / 2 if i < 8 else K[i]), .95, 1.95, 3.75, .30))
    t = Op(s((K[2] + K[3]) / 2), 1.1, .95, 2.6, 'arch', n=8)
    g.panel(w, 0, w.L, UK, YS, O, 0, S, **A)
    if not lmlib.GROB:
        tuer_vor(g, w, t.c, 1.15, .72, 2.55)
    steine(g, w, .1, w.L, 6.2, YS, luft(O[3:6], .5) + [(s(z), 7.7, 2.45) for z in SA] + [(s(15.1), w.L, 8.3, 11), (0, s(30.4), 8.3, 11)], .34)
    h, yf, yt = 2.42, YS + .05, 14.45
    gr = [0] + [q for z in SA for q in (s(z) - h, s(z) + h)] + [w.L]
    for a, b in zip(gr[::2], gr[1::2]):
        rinne(g, w, a, b, YS)
    for z in (25.30, 19.95):
        rohr(g, w, s(z), 6.0, YS - .1)
    rautenfries(g, w, s(14.75), s(9.0), 8.72, 9.78, 2)
    rautenfries(g, w, .35, s(30.45), 8.72, 9.78, 2)
    for z in SA:
        m = s(z)
        F = [(m - h, yf), (m, yt), (m + h, yf)]
        giebelwand(g, w, F, YS, [schlitz(g, w, m, .30, 11.35, 12.55)], 0, S, **A)
        steine(g, w, m - h + .2, m + h - .2, YS, yt - .6, [(m, 11.9, .95)], .30, lambda a: yt - (yt - yf) / h * abs(a - m))
        gsims(g, w, m, F, .38, .18, .40)
        if lmlib.FLACH:
            continue
        for q in (-1, 1):
            block(g, w, *sorted((m + q * (h - .10), m + q * (h + .26))), yf - .42, yf + .02, -.3, .26, S, **DU)
        block(g, w, m - .21, m + .21, yt - .12, yt + .45, -.40, .18, S, **DU)
    # Westwand über dem Pultdach
    e = W_((SW_, 30.6), (SW_, SS))
    g.rect(e, 0, e.L, 8.6, YS, 0, S, **A)
    rinne(g, e, 0, e.L - .1, YS)
    # Nordgiebel über dem Verbinder
    w = W_((SO, SN), (SW_, SN))
    m = SO - SX
    y = lambda x: 18.0 - 1.18 * abs(x - m)
    F = [(0, y(0)), (m, 18.0), (w.L, y(w.L))]
    giebelwand(g, w, F, 9.5, (), 0, S, **A)
    giebelkante(g, w, [(p[0], p[1] + .04) for p in F], .34, .14, .50, S, age=.95)
    if not lmlib.FLACH:
        giebelrueck(g, w, F, 0, 0, 0, .48, .9)
        block(g, w, m - .24, m + .24, 17.8, 18.45, -.48, .16, S, **DU)
    suedfront(g)


def suedfront(g):
    """Schandauer Straße: Saalgiebel mit Rundfenster, Balkonportal und Glockenstuhl, links der ansteigende Flügel"""
    x0 = -16.60
    w = W_((x0, SS), (SO, SS))
    q = lambda x: x - x0
    m = q(SX)
    R = [(5.36, 10.95), (4.46, 12.38), (3.54, 13.46), (2.80, 14.45), (2.32, 15.20), (2.02, 15.95), (1.72, 16.45), (1.42, 16.95), (1.10, 17.45), (.80, 17.86), (.42, 18.12), (0, 18.20)]
    V = [(m - a, y) for a, y in R] + [(m + a, y) for a, y in R[-2::-1]]
    F = [(0, 7.15), (q(-11.45), 10.12), (q(SW_), 10.20), (q(SW_) + .01, 10.75)] + V + [(w.L - .01, 10.75), (w.L, 10.70)]
    O = [rundfenster(g, w, m, 10.32, 1.40, 1.88, 10.42, .45, art='saal', n=17), schlitz(g, w, m, .46, 14.1, 15.85)]
    d = Op(q(-5.62), .95, 6.0, 8.12)
    if lmlib.FLACH:
        g.rect(w, d.a, d.b, 6.0, 8.1, .05, 'TuerBraun', ash=0, age=.4)
        d.flach = True
    else:
        g.sweep(S, d.contour(), [(0, 0), (0, -.35)], w=w, plane='v', **HELL)
        g.rect(w, d.a, d.b, 6.0, 8.12, -.33, 'TuerBraun', ash=0, age=.35)
    O.append(d)
    O += [fenster(g, w, q(x), .57, y - 1.22, y, .34, .15, 7) for x, y in ((-14.75, 7.37), (-13.64, 8.02), (-12.53, 8.67), (-11.43, 9.32))]
    O += [fenster(g, w, q(-2.32), 1.04, 2.60, 4.68, .40, .27, 9), fenster(g, w, q(-9.28), 1.04, 2.60, 4.72, .40, .27, 9)]
    M = q(-12.66)
    O.append(tuer(g, w, M, 1.74, 1.70, 4.12, .55))
    p = tuer(g, w, q(-5.55), 1.60, 1.64, 3.90, .75)
    O.append(p)
    giebelwand(g, w, F, UK, O, 0, S, **A)
    if not lmlib.FLACH:
        keilring(g, w, M, 4.12, .89, 1.26, 13, vor=.06)
        kaempfer(g, w, M, 4.12, .89, 1.26, .24)
        g.sweep(S, [(M + 1.26 * math.cos(a), 4.12 + 1.26 * math.sin(a)) for a in np.radians(np.linspace(180, 0, 13))], [(.10, 0), (.10, .13), (0, .11), (0, 0)], w=w, plane='v', caps=True, **DU)
        g.sweep(S, [(0, 0), (w.L, 0)], [(.16, UK), (.16, .95), (0, 1.2)], w=w, caps=True, **DU)
    ho = lambda s: float(np.interp(s, [a for a, _ in F], [b for _, b in F]))
    steine(g, w, .1, w.L - .1, .84, 17, luft([o for o in O if o.kind != 'oval'], .5) + [(m, 10.4, 2.3), (q(-7.7), q(-3.4), 0, 6.9), (q(-14.4), q(-11.0), 0, 5.7)], .24, ho)
    gk = dict(age=.95)
    giebelkante(g, w, V, .34, .16, .55, S, **gk)
    giebelkante(g, w, [(-.1, 7.13), (q(-11.45), 10.10)], .28, .16, .50, S, **gk)
    if not lmlib.FLACH:
        giebelrueck(g, w, V, 0, 0, 0, .53, .9)
        for e in (-1, 1):
            block(g, w, *sorted((m + e * 5.55, m + e * 6.08)), 10.32, 10.98, -.5, .19, S, **DU)
            block(g, w, *sorted((m + e * 2.18, m + e * 2.62)), 15.10, 15.58, -.5, .20, S, **DU)
        g.box(w, w.L - .02, w.L, 9, 10.7, -.5, 0, S, faces='rt', **A)
    balkonportal(g, w, q(-5.55))
    glockenstuhl(g)
    treppe(g, w, M, 2.1, 1.54, 8, .30, .16, .165, wangen=.30)
    for d_ in (-1, 1):
        gelaender(g, w, M + d_ * 1.16, 1.65, .3, .2, 2.6, 6)


def balkonportal(g, w, m):
    """Eingang mit zwei Säulen und Rundbogen, darauf ein Balkon mit durchbrochener Brüstung, davor die Freitreppe"""
    t, b = .88, 1.62
    ys, r = 4.05, 1.03
    if lmlib.FLACH:
        g.box(w, m - b, m + b, UK, 5.5, 0, t, S, faces='flr', **SAND)
        g.box(w, m - b - .24, m + b + .24, 5.45, 6.6, 0, t + .22, S, faces='flrtb', **DU)
        o = Op(m, 2 * r, 1.6, ys, 'arch', n=6)
        q = o.ss()
        g.between(w, q, o.lo(q), o.hi(q), t + .04, 'TuerDunkel', **NN)
    else:
        v = W_(w.xz(m - b, t), w.xz(m + b, t))
        o = Op(b, 2 * r, ys, ys, 'arch', n=14)
        g.panel(v, 0, v.L, ys, 5.62, [o], 0, S, **A)
        g.sweep(S, [p for p in o.contour() if p[1] > ys - 1e-6], [(0, 0), (0, -t)], w=v, plane='v', **HELL)
        keilring(g, v, b, ys, r + .02, r + .40, 13, vor=.05)
        for q in (-1, 1):
            c = m + q * (r + b) / 2
            sa, sb = sorted((m + q * (r - .04), m + q * (b + .05)))
            g.box(w, sa, sb, ys - .34, ys + .01, 0, t + .06, S, faces='flrtb', **SAND)
            g.lathe(S, w.xz(c, t - .30), [(.29, 2.06), (.29, 2.16), (.215, 2.30), (.19, 3.34), (.23, 3.40), (.30, ys - .34)], 10, **HELL)
            g.box(w, sa, sb, UK, 2.08, 0, t + .06, S, faces='flrt', **DU)
            g.box(w, *sorted((m + q * (r - .02), m + q * (b + .01))), 2.0, ys, 0, .24, S, faces='flr', **SAND)
            E = w.xz(m + q * b, 0), w.xz(m + q * b, t)
            s_ = W_(*(E if q > 0 else E[::-1])) if W_(*E).n[0][0] * q > 0 else W_(*(E[::-1] if q > 0 else E))
            if s_.n[0][0] * q < 0:
                s_ = W_(s_.xz(s_.L, 0), s_.xz(0, 0))
            g.rect(s_, 0, s_.L, ys, 5.62, 0, S, **A)
        g.poly('StufenSand', [punkt(w, s, 1.64, d) for s, d in ((m - b, -.76), (m + b, -.76), (m + b, t + .3), (m - b, t + .3))], n=(0, 1, 0), ash=0, age=.5)
    # Balkon
    if not lmlib.FLACH:
        B0, T = 1.88, t + .24
        L = [(m - B0, 0), (m - B0, T), (m + B0, T), (m + B0, 0)]
        g.sweep(S, L, [(-.26, 5.34), (.0, 5.42), (.14, 5.50), (.14, 5.66), (0, 5.72)], w=w, **DU)
        g.poly(S, [punkt(w, s, 5.40, d) for s, d in ((m - B0, 0), (m + B0, 0), (m + B0, T), (m - B0, T))], n=(0, -1, 0), **DU)
        g.poly(S, [punkt(w, s, 5.70, d) for s, d in ((m - B0, 0), (m + B0, 0), (m + B0, T), (m - B0, T))], n=(0, 1, 0), **DU)
        g.sweep(S, L, [(0, 5.70), (0, 6.52)], w=w, ash=0, age=.62)
        g.sweep(S, [(m + B0 - .18, 0), (m + B0 - .18, T - .18), (m - B0 + .18, T - .18), (m - B0 + .18, 0)], [(0, 5.70), (0, 6.52)], w=w, ash=0, age=.8)
        g.sweep(S, L, [(-.22, 6.50), (.05, 6.50), (.09, 6.58), (.09, 6.64), (-.22, 6.64), (-.22, 6.50)], w=w, caps=True, **DU)
        block(g, w, m - 1.0, m + 1.0, 6.44, 6.68, T - .20, T + .03, S, ash=0, age=.62)
        block(g, w, m - 1.10, m + 1.10, 6.66, 6.80, T - .24, T + .10, S, **DU)
        for q in (-1, 1):                                    # Kragsteine an den Ecken
            g.tube(S, [punkt(w, m + q * (B0 - .1), 5.46, T - .3), punkt(w, m + q * (B0 + .16), 5.52, T + .06), punkt(w, m + q * (B0 + .30), 5.50, T + .16), punkt(w, m + q * (B0 + .34), 5.44, T + .2)], [.18, .17, .15, .02], 6, **DU)
            g.box(w, *sorted((m + q * 1.02, m + q * 1.10)), 5.72, 6.5, T, T + .045, S, faces='flr', ash=0, age=.5)
        if not lmlib.GROB:
            gr, g.grp = g.grp, 'nah'
            for y, h, L_ in ((6.32, 1, (-.72, -.36, 0, .36, .72)), (6.04, -1, (-.54, -.18, .18, .54))):
                for s in L_:                                 # Dreieckdurchbrüche im Mittelfeld
                    flaeche(g, w, [(m + s - .13, y + h * .09), (m + s, y - h * .13), (m + s + .13, y + h * .09)] if h > 0 else [(m + s - .13, y - .09), (m + s + .13, y - .09), (m + s, y + .13)], T + .008, 'TuerDunkel', **NN)
            for q in (-1, 1):
                s = m + q * 1.46
                flaeche(g, w, [(s - .15, 6.14), (s, 5.96), (s + .15, 6.14), (s, 6.32)], T + .008, 'TuerDunkel', **NN)
            g.grp = gr
    treppe(g, w, m, 2 * b, 1.48, 9, .32, t + .06, .158, wangen=.36)
    for q in (-1, 1):
        gelaender(g, w, m + q * (r + .10), 1.60, .2, t + .1, t + 3.0, 7)


def glockenstuhl(g):
    """offenes Glockentürmchen auf dem Südgiebel: vier Ecksäulen, Rundbögen, Wasserspeier und Steinpyramide"""
    a = 1.02
    c = (SX, SS - .06 - a)
    P = quadrat(*c, a)
    waende(g, P, 14.8, 18.36, **AT)
    g.poly(S, [(x, 18.36, z) for x, z in P], n=(0, 1, 0), **DU)
    y0, ys, y1 = 18.36, 19.86, 20.90
    b = 2 * (a - .42)
    for w in seiten(P):
        if lmlib.FLACH:
            g.rect(w, 0, w.L, y0, y1, 0, S, **AT)
            g.rect(w, .42, w.L - .42, y0 + .1, y1 - .45, .05, 'TuerDunkel', **NN)
            continue
        o = Op(w.L / 2, b, 19.32, ys, 'arch', n=8)
        g.panel(w, 0, w.L, 19.32, y1, [o], 0, S, **DU)
        g.sweep(S, [p for p in o.contour() if p[1] > 19.32 + 1e-6] and o.contour(), [(0, 0), (0, -.36)], w=w, plane='v', **DU)
        v = W_(w.xz(w.L, -.36), w.xz(0, -.36))
        g.panel(v, .36, v.L - .36, 19.32, y1, [Op(v.L / 2, b, 19.32, ys, 'arch', n=8)], 0, S, **DU)
    if not lmlib.FLACH:
        g.poly(S, [(x, y1 - .3, z) for x, z in quadrat(*c, a - .3)], n=(0, -1, 0), **DU)
        for sx in (-1, 1):
            for sz in (-1, 1):
                e = (c[0] + sx * (a - .21), c[1] + sz * (a - .21))
                K = quadrat(*e, .23)
                waende(g, K, y0 - .02, y0 + .20, **DU)
                g.poly(S, [(x, y0 + .20, z) for x, z in K], n=(0, 1, 0), **DU)
                g.lathe(S, e, [(.20, y0 + .20), (.165, y0 + .30), (.16, 19.06), (.23, 19.18), (.25, 19.32)], 8, **DU)
                g.poly(S, [(x, 19.32, z) for x, z in quadrat(*e, .25)], n=(0, -1, 0), **DU)
                waende(g, quadrat(*e, .25), 19.32, 19.42, **DU)
                g.poly(S, [(x, 19.42, z) for x, z in quadrat(*e, .25)], n=(0, 1, 0), **DU)
                n = np.array([sx, sz]) / math.sqrt(2)
                f = (c[0] + sx * a, c[1] + sz * a)
                g.tube(S, [(f[0] + n[0] * t, y, f[1] + n[1] * t) for t, y in ((-.15, 20.72), (.24, 20.76), (.42, 20.80), (.50, 20.68))], [.15, .14, .15, .02], 6, **DU)
        g.lathe('Bronze', c, [(0, 19.0), (.36, 19.0), (.36, 19.02), (.29, 19.16), (.22, 19.52), (.16, 19.68), (0, 19.73)], 10, ash=0, age=.4)
        g.tube(EI, [(c[0] - a + .3, 19.80, c[1]), (c[0] + a - .3, 19.80, c[1])], .05, 5, **NN)
    g.sweep(S, P, [(0, y1 - .16), (.12, y1 - .10), (.16, y1 - .02), (.16, y1 + .04), (0, y1 + .10)], closed=True, **DU)
    dach_ring(g, S, [(quadrat(*c, a + .14), y1 + .03), (quadrat(*c, a - .20), y1 + .48), (quadrat(*c, .13), 23.40)], ash=1.0, age=.85)
    if lmlib.GROB:
        fernprofil(g, S, c, [(.14, 23.3), (.28, 23.7), (0, 24.1)], 5, **DU)
    else:
        g.lathe(S, c, [(.15, 23.36), (.11, 23.50), (.30, 23.62), (.32, 23.74), (.13, 23.84), (.13, 23.92), (.16, 24.0), (0, 24.10)], 7, **DU)


def westfluegel(g):
    """drei Westgiebel mit Korbbogenschluss, Rundfenster, Kuppeltürmchen; Verbinder zur Kirche mit rundem Abschluss"""
    x = -17.48
    z0, z1 = 14.72, 30.55
    w = W_((x, z0), (x, z1))
    s = lambda z: z - z0
    gr = [z0, 20.0, 25.3, z1]
    C_ = [17.38, 22.65, 27.95]
    O = [rundfenster(g, w, s(c), 8.50, 1.42, 2.02, 8.55, .42, art='saal', n=17) for c in C_]
    O += [fenster(g, w, s(c + d), .92, 2.70, 4.70, .40, .26, 9) for c in C_ for d in (-.76, .76)]
    F = [(0, 11.1)]
    for c, a, b in zip(C_, gr[:-1], gr[1:]):
        F += [(s(c) - 1.5, 12.62), (s(c) - .95, 12.90), (s(c) - .4, 13.0), (s(c) + .4, 13.0), (s(c) + .95, 12.90), (s(c) + 1.5, 12.62), (s(b), 11.1)]
    giebelwand(g, w, F, UK, O, 0, S, **A)
    ho = lambda q: float(np.interp(q, [a for a, _ in F], [b for _, b in F]))
    steine(g, w, .1, w.L - .1, .84, 12.6, luft(O[3:], .5) + [(s(c), 8.5, 2.4) for c in C_], .30, ho)
    giebelkante(g, w, F, .30, .14, .40, S, age=.98)
    if not lmlib.FLACH:
        g.sweep(S, [(0, 0), (w.L, 0)], [(.16, UK), (.16, .95), (0, 1.2)], w=w, caps=True, **DU)
        for z in gr:
            block(g, w, max(0, s(z) - .30), min(w.L, s(z) + .30), 10.55, 11.15, -.3, .32, S, **DU)
    for z in gr[1:3]:
        rohr(g, w, s(z), .5, 10.45, .16)
    # Nordwand mit kleinem Anbau, Südwand über dem Pultdach
    n = W_((-12.6, z0), (x, z0))
    g.rect(n, 0, n.L, UK, 11.1, 0, S, **A)
    steine(g, n, 0, n.L, 8, 10.8, (), .3)
    e = W_((-10.8, 12.35), (-17.25, 12.35))                  # kleiner Anbau mit Pultdach in der Ecke
    giebelwand(g, e, [(0, 13.38), (e.L, 8.54)], UK, [fenster(g, e, 4.55, .70, 2.6, 4.4, .30, .16, 7)], 0, S, **A)
    e = W_((-17.25, 12.35), (-17.25, z0))
    g.rect(e, 0, e.L, UK, 8.45, 0, S, **A)
    rinne(g, e, 0, e.L, 8.45, .06)
    v = W_((x, 30.85), (SW_ + .1, 30.85))
    g.rect(v, 0, v.L, 6, 10.3, 0, S, **A)
    rinne(g, v, 1.5, v.L, 10.3, .06)
    # Verbinder
    c, r = (-10.0, 1.85), 3.5
    P = [(-6.5, 1.86)] + vieleck(c, r, 0, -180, 9)[1:-1] + [(-13.5, 1.85), (-13.5, z0)]
    for i, (a, b) in enumerate(zip(P[:-1], P[1:])):
        w = W_(a, b)
        gross = w.L > 3
        X = [t - 1.85 for t in (4.5, 7.2, 9.9)] if gross else [w.L / 2] if i % 2 else []
        O = [fenster(g, w, t, .72, 7.05, 8.85, .34, .22, 7) for t in X] + [fenster(g, w, t, .85, 1.9, 3.7, .34, .24, 7) for t in X]
        g.panel(w, 0, w.L, UK, 10.0, O, 0, S, **A)
        steine(g, w, 0, w.L, .84, 9.4, luft(O), .30)
    sims(g, P, 9.66, 10.0, .16)
    g.sweep(KU, P, [(.06, 10.0), (.24, 10.02), (.28, 10.18), (.20, 10.18), (0, 10.1)], caps=True, **KK)
    n = W_((XW + 2.1, 1.82), (-8.1, 1.82))
    g.rect(n, 0, n.L, UK, 11.45, 0, S, **A)
    rinne(g, n, 0, n.L - 1.0, 11.45, .06)
    kuppelturm(g)


def kuppelturm(g):
    """runder Eckturm mit Kupferkuppel und Adler"""
    c, r = (-17.55, 32.35), 2.0
    w, s = rundwand(c, r, 270, 0, 22)
    y1 = 9.35
    O = [fenster(g, w, s(a), .72, 7.02, 8.45, .32, .16, 7) for a in (215, 165, 115, 65)] + [fenster(g, w, s(a), .72, 3.05, 4.9, .32, .18, 7) for a in (165,)]
    g.panel(w, 0, w.L, 6.75, y1, O[:4], 0, S, **A)
    g.panel(w, 0, w.L, UK, 6.75, O[4:], .0, S, **A)
    T_ = w.teil(0, w.L)
    sims(g, T_, 6.42, 6.78, .26)
    g.sweep(KU, T_, [(.16, 6.78), (.34, 6.79), (.36, 6.90), (0, 7.0)], **KK)
    if not lmlib.FLACH:
        g.sweep(S, T_, [(.16, UK), (.16, .95), (0, 1.2)], **DU)
        g.sweep(S, T_, [(0, 8.72), (.05, 8.74), (.07, 8.95), (.05, 9.14), (0, 9.16)], ash=0, age=.55)
    sims(g, T_, 9.14, 9.46, .22)
    R = r + .30
    prof = [(r - .02, 9.45), (R, 9.46), (R + .02, 9.60), (R - .16, 9.66)] + [((R - .16) * math.cos(t), 9.66 + 1.72 * math.sin(t)) for t in np.radians((17, 34, 51, 68))] + [(.30, 11.38), (.05, 11.42)]
    g.lathe(KU, c, prof, 24, 0, 360, **KK)
    if not lmlib.GROB:
        for a in np.arange(0, 360, 20):
            t = math.radians(a)
            g.tube(KU, [(c[0] + q * math.cos(t), y + .01, c[1] + q * math.sin(t)) for q, y in prof[3:-1]], .028, 3, **KK)
    # Sockel und Adler nur im Umriss
    if lmlib.FLACH:
        g.lathe(S, c, [(.34, 11.3), (.26, 12.6), (0, 12.95)], 5, **DU)
        return
    g.lathe(S, c, [(.40, 11.30), (.36, 11.45), (.26, 11.52), (.30, 11.62), (.30, 11.80), (.20, 11.88)], 9, **DU)
    n = np.array([-.75, .66])                                # Blick nach Südwesten
    u = np.array([-n[1], n[0]])
    p = lambda a, y, b=0: (c[0] + n[0] * a + u[0] * b, y, c[1] + n[1] * a + u[1] * b)
    g.tube(S, [p(-.08, 11.82), p(-.04, 12.05), p(.04, 12.32), p(.06, 12.55), p(.05, 12.70), p(.10, 12.82), p(.12, 12.92)], [.10, .21, .27, .20, .13, .13, .02], 8, **DU)
    g.tube(S, [p(.12, 12.82), p(.26, 12.80), p(.32, 12.70)], [.08, .06, .01], 5, **DU)
    for q in (-1, 1):
        V = [p(-.02, 12.55, q * .24), p(-.18, 12.85, q * .26), p(-.36, 12.80, q * .22), p(-.42, 12.30, q * .16), p(-.34, 11.85, q * .12), p(-.10, 12.10, q * .24)]
        for h in (1, -1):
            g.poly(S, [(a + u[0] * q * h * .015, b, c_ + u[1] * q * h * .015) for a, b, c_ in V], n=(u[0] * q * h, 0, u[1] * q * h), **DU)


# ---------------------------------------------------------------- Kreuzgang
def arkade(g, w, K, boden, oben, ueber, r=1.15, dick=.50, stufen=2, tiefe=2.6, raute=True, decke=True):
    """Bogengang: K = Laufmaße der Stützen, boden und oben = Höhen über dem Laufmaß, ueber = Wandhöhe über dem Bogenscheitel"""
    for i, (a, b) in enumerate(zip(K[:-1], K[1:])):
        m = (a + b) / 2
        yk = oben(m) - ueber - r
        F = [(a, oben(a)), (b, oben(b))]
        if lmlib.FLACH:
            giebelwand(g, w, F, UK, (), 0, S, **SAND)
            o = Op(m, 2 * r, boden(m), yk, 'arch', n=6)
            q = o.ss()
            g.between(w, q, o.lo(q), o.hi(q), .04, 'TuerDunkel', **NN)
            continue
        o = Op(m, 2 * r, yk, yk, 'arch', n=12)
        giebelwand(g, w, F, yk, [o], 0, S, ash=0, age=.30)
        g.sweep(S, [p for p in o.contour() if p[1] > yk - 1e-6], [(0, 0), (0, -dick)], w=w, plane='v', **HELL)
        v = W_(w.xz(b, -dick), w.xz(a, -dick))
        g.panel(v, 0, v.L, yk, min(oben(a), oben(b)) - .22, [Op(v.L / 2, 2 * r, yk, yk, 'arch', n=12)], 0, S, **SAND)
        keilring(g, w, m, yk, r + .01, r + .36, 11, vor=.05, k=HELL)
        if raute:
            rautenfries(g, w, a, b, yk + r * .55, min(oben(a), oben(b)) - .16, 3, [(m, yk, r + .38)])
        if decke:
            g.poly(S, [punkt(w, a, oben(a) - .24, -dick), punkt(w, b, oben(b) - .24, -dick), punkt(w, b, oben(b) - .24, -tiefe), punkt(w, a, oben(a) - .24, -tiefe)], n=(0, -1, 0), **SAND)
        for j in range(stufen + 1):
            ya, yb, d0, d1 = boden(a) - .15 * j, boden(b) - .15 * j, -tiefe if j == 0 else 0, .22 + .34 * j     # Belag und Stufen folgen dem Gefälle des Hofs
            st = dict(ash=0, age=.50)
            fuge(g, 'StufenSand', [punkt(w, a, ya, d1), punkt(w, b, yb, d1), punkt(w, b, yb, d0), punkt(w, a, ya, d0)], (0, 1, 0), **st)
            flaeche(g, w, [(a, UK), (b, UK), (b, yb), (a, ya)], d1, 'StufenSand', **st)
            for s_, y_, v in (((a, ya, -1),) if i == 0 else ()) + (((b, yb, 1),) if i == len(K) - 2 else ()):
                fuge(g, 'StufenSand', [punkt(w, s_, UK, d0), punkt(w, s_, UK, d1), punkt(w, s_, y_, d1), punkt(w, s_, y_, d0)], (w.t[0][0] * v, 0, w.t[0][1] * v), **st)
    if lmlib.FLACH:
        return
    for i, s in enumerate(K):
        m = [(s + K[j]) / 2 for j in (i - 1, i + 1) if 0 <= j < len(K)]
        yk = [oben(x) - ueber - r for x in m]
        e = [abs(K[j] - s) / 2 - r for j in (i - 1, i + 1) if 0 <= j < len(K)]
        y0, yo = boden(s), min(yk)
        l, k_ = s - (e[0] if i else .02), s + (e[-1] if i < len(K) - 1 else .02)
        if 0 < i < len(K) - 1:
            block(g, w, l - .05, k_ + .05, yo - .22, max(yk) + .01, -dick - .04, .05, S, **SAND)
            e_ = [punkt(w, a_, yo - .215, d_) for a_, d_ in ((l - .05, .05), (k_ + .05, .05), (k_ + .05, -dick - .04), (l - .05, -dick - .04))]
            g.poly(S, e_, n=(0, -1, 0), **SAND)
            g.lathe(S, w.xz(s, -dick / 2), [(.36, y0 - .10), (.36, y0 + .14), (.27, y0 + .26), (.235, y0 + .32), (.21, yo - .62), (.25, yo - .56), (.25, yo - .50), (.34, yo - .24), (.34, yo - .20)], 10, **HELL)
        else:
            block(g, w, min(l, s - .22), max(k_, s + .22), y0 - .3, yo, -dick, .02, S, **k_an(A))
            block(g, w, min(l, s - .22) - .05, max(k_, s + .22) + .05, yo - .22, yo + .01, -dick - .04, .07, S, **SAND)


def k_an(k):
    return dict(k, age=.34)


def hofdach(e, x, z):
    return e[0] * x + e[1] * z + e[2]


EO = (.175, -.036, 1.382)                                    # Pultdach des Ostflügels


def kreuzgang(g):
    # Westflügel vor dem Saal
    xw = 2.97
    w = W_((xw, 33.75), (xw, 9.30))
    s = lambda z: 33.75 - z
    K = [s(z) for z in [33.69 - 3.01 * i for i in range(9)]]
    boden = lambda q: .50 + .024 * q
    oben = lambda q: 4.68 + .65 * q / 24
    arkade(g, w, K, boden, oben, 1.05, tiefe=xw - SO)
    for a, b in zip(K[:-1], K[1:]):
        g.dach(H, [(3.42, oben(a) + .02, 33.75 - a), (3.42, oben(b) + .02, 33.75 - b), (SO, oben(b) + .92, 33.75 - b), (SO, oben(a) + .92, 33.75 - a)], ash=1.0, age=.45)
    a, b = K[-1], s(ZS)
    g.dach(H, [(3.42, oben(a) + .02, 33.75 - a), (3.42, oben(b) + .02, ZS), (SO, oben(b) + .92, ZS), (SO, oben(a) + .92, 33.75 - a)], ash=1.0, age=.45)
    if not lmlib.FLACH:
        for a, b in ((K[0], s(ZS)),):                        # Traufbrett und Rinne in der Neigung der Traufe
            for d, h0, h1, mat in ((.47, -.04, .08, 'Zink'), (.30, -.18, -.02, 'LadenBraun')):
                if mat == 'Zink':
                    for h_, v in ((h0, -1), (h1, 1)):
                        fuge(g, mat, [punkt(w, s_, oben(s_) + h_, d_) for s_, d_ in ((a, d), (b, d), (b, d - .05), (a, d - .05))], (0, v, 0), ash=0, age=.4)
                for v in (0, 1) if mat == 'Zink' else (0,):
                    fuge(g, mat, [punkt(w, s_, oben(s_) + h_, d - .05 * v) for s_, h_ in ((a, h0), (b, h0), (b, h1), (a, h1))], (1 - 2 * v, 0, 0), ash=0, age=.4)
            fuge(g, 'LadenBraun', [punkt(w, a, oben(a) - .10, 0), punkt(w, b, oben(b) - .10, 0), punkt(w, b, oben(b) - .02, .44), punkt(w, a, oben(a) - .02, .44)], (0, -1, 0), ash=0, age=.6)
    # Südabschluss mit einem Bogen
    v = W_((SO, 33.76), (xw + .02, 33.76))
    F = [(0, 6.18), (v.L, 5.42)]
    if lmlib.FLACH:
        giebelwand(g, v, F, UK, (), 0, S, **SAND)
        g.rect(v, .45, 2.0, .5, 4.1, .04, 'TuerDunkel', **NN)
    else:
        o = Op(1.08, 1.78, .45, 3.04, 'arch', n=12)
        giebelwand(g, v, F, UK, [o], 0, S, **A)
        g.sweep(S, o.contour(), [(0, 0), (0, -.45)], w=v, plane='v', **HELL)
        keilring(g, v, 1.08, 3.04, .91, 1.22, 11, vor=.05, k=HELL)
        u = W_(v.xz(v.L, -.45), v.xz(0, -.45))
        giebelwand(g, u, [(0, 5.42), (u.L, 6.18)], .3, [Op(u.L - 1.08, 1.78, .45, 3.04, 'arch', n=12)], 0, S, **SAND)
        giebelkante(g, v, [(-.0, 6.23), (v.L + .1, 5.45)], .30, .12, .50, S, age=.9)
        g.rect(W_((xw + .02, 33.76), (xw + .02, 33.31)), 0, .45, UK, 5.42, 0, S, **A)
    # Nordflügel: Durchfahrt zwischen Turm und Nachbarhaus
    xt, xn, zn, zs = TX + T1 - .05, 26.35, 2.60, 10.0
    hn = lambda q: 5.78
    w = W_((xn, zn), (xt, zn))
    arkade(g, w, [.02, xn - 22.62, w.L - .02], lambda q: .85, hn, 1.0, r=1.46, stufen=1, tiefe=zs - zn - .5)
    w = W_((xt, zs), (28.5, zs))
    arkade(g, w, [.02, w.L / 3, w.L * 2 / 3, w.L - .25], lambda q: .85, hn, .85, stufen=2, tiefe=.62, decke=False)
    for a, b, F in (((xt + .02, 8.6), (xt + .02, zs), [(0, 6.20), (zs - 8.6, 5.89)]), ((xt + .34, zs - .4), (xt + .34, 8.6), [(0, 5.9), (zs - 9.0, 6.1)])):
        w = W_(a, b)                                         # Westende neben dem Turm
        giebelwand(g, w, F, UK, (), 0, S, **A)
    # Ostflügel
    xo, xr, z0, z1 = 28.5, 33.0, 6.42, 33.55
    ob = lambda q: hofdach(EO, xo, zs + .1 + q) - .10
    w = W_((xo, zs + .1), (xo, z1))
    arkade(g, w, [.05 + (w.L - .05) * i / 8 for i in range(9)], lambda q: .85 - .020 * q, ob, .85, tiefe=xr - xo - .3)
    oh = lambda x: max(6.68, hofdach(EO, x, z0))
    for i, (a, b, F) in enumerate((((xr, z1), (xr, z0), [(0, hofdach(EO, xr, z1)), (z1 - z0, hofdach(EO, xr, z0))]),
                                   ((xr, z0), (xn, z0), [(0, oh(xr)), (1.35, 6.68), (xr - xn, 6.69)]),
                                   ((xn, z0), (xn, zn), [(0, 6.69), (z0 - zn, 5.88)]))):
        w = W_(a, b)
        giebelwand(g, w, F, UK, (), 0, S, **A)
        steine(g, w, 0, w.L, .84, 5.4, (), .3)
        if not lmlib.FLACH:                                  # Innenseite, um die Ecke verlängert
            e = .3 if i else 0
            v = W_(w.xz(w.L + (.3 if i == 1 else 0), -.3), w.xz((.3, 0, -e)[i], -.3))
            G = [(v.L - s_ + (0 if i != 2 else 0), y - .02) for s_, y in ((p[0] + (0 if i != 2 else .3 if p[0] else 0), p[1]) for p in F)][::-1]
            G[0], G[-1] = (0, G[0][1]), (v.L, G[-1][1])
            giebelwand(g, v, G, 0, (), 0, S, **SAND)
    w = W_((xo, z1), (xr, z1))
    F = [(0, hofdach(EO, xo, z1) + .25), (w.L, hofdach(EO, xr, z1) + .30)]
    if lmlib.FLACH:
        giebelwand(g, w, F, UK, (), 0, S, **SAND)
    else:
        o = Op(2.1, 1.9, .40, 3.30, 'arch', n=12)
        giebelwand(g, w, F, UK, [o], 0, S, **A)
        g.sweep(S, o.contour(), [(0, 0), (0, -.45)], w=w, plane='v', **HELL)
        keilring(g, w, 2.1, 3.30, .97, 1.32, 11, vor=.05, k=HELL)
        u = W_(w.xz(w.L, -.45), w.xz(0, -.45))
        giebelwand(g, u, [(0, F[1][1]), (u.L, F[0][1])], .2, [Op(u.L - 2.1, 1.9, .40, 3.30, 'arch', n=12)], 0, S, **SAND)
        giebelkante(g, w, [(-.1, F[0][1] + .03), (w.L + .1, F[1][1] + .03)], .30, .12, .50, S, age=.9)
        g.poly(S, [(xn, 5.52, z0), (xr, 5.52, z0), (xr, 5.52, zs + .2), (xn, 5.52, zs + .2)], n=(0, -1, 0), **SAND)
        g.poly('StufenSand', [(xn - .2, .85, z0), (xr, .85, z0), (xr, .85, zs + .2), (xn - .2, .85, zs + .2)], n=(0, 1, 0), ash=0, age=.55)
        P = [(xt - .1, 2.35), (xn + .1, 2.35)][::-1], [(xt - .1, 10.25), (28.2, 10.25), (28.2, z1)]
        g.sweep('LadenBraun', P[0], [(-.30, 5.66), (.02, 5.72), (.02, 5.84)], caps=True, ash=0, age=.5)
        g.sweep('LadenBraun', P[1][:2], [(-.30, 5.66), (.02, 5.72), (.02, 5.84)], caps=True, ash=0, age=.5)
        a, b = (28.2, 10.25), (28.2, z1)
        f = lambda z, h: hofdach(EO, 28.2, z) + h
        fuge(g, 'LadenBraun', [(28.2, f(a[1], -.14), a[1]), (28.2, f(b[1], -.14), b[1]), (28.2, f(b[1], .0), b[1]), (28.2, f(a[1], 0), a[1])], (-1, 0, 0), ash=0, age=.5)
        fuge(g, 'LadenBraun', [(28.2, f(a[1], -.14), a[1]), (28.2, f(b[1], -.14), b[1]), (28.55, f(b[1], -.16), b[1]), (28.55, f(a[1], -.16), a[1])], (0, -1, 0), ash=0, age=.5)
        fuge(g, 'LadenBraun', [(28.2, f(z1, -.14), z1), (28.5, f(z1, -.158), z1), (28.5, f(z1, .05), z1), (28.2, f(z1, 0), z1)], (0, 0, 1), ash=0, age=.6)
        y = hofdach(EO, 33.15, 33.3)
        fuge(g, 'LadenBraun', [(32.95, y - .15, 33.3), (33.15, y - .15, 33.3), (33.15, y, 33.3), (32.95, y - .03, 33.3)], (0, 0, 1), ash=0, age=.6)
        no = lambda x: max(5.84 + .225 * 3.97, hofdach(EO, x, 6.28))
        gi = lambda z: 5.84 + .225 * (z - 2.35)
        xk = (5.84 + .225 * 3.97 - EO[2] - EO[1] * 6.28) / EO[0]
        L = [(33.15, hofdach(EO, 33.15, 33.3), 33.3), (33.15, no(33.15), 6.28), (xk, no(xk), 6.28), (26.50, no(26.5), 6.28), (26.50, gi(2.35), 2.35)]
        for p, q in zip(L[:-1], L[1:]):                      # Ortgang- und Traufbrett außen, bis an die Mauer unterzogen
            n = (1, 0) if p[0] == q[0] else (0, -1)
            u = [(e[0] - n[0] * .20, e[1] - .15, e[2] - n[1] * .20) for e in (p, q)]
            for k_, m_ in (((p, q, (q[0], q[1] - .15, q[2]), (p[0], p[1] - .15, p[2])), (n[0], 0, n[1])), (((p[0], p[1] - .15, p[2]), (q[0], q[1] - .15, q[2]), u[1], u[0]), (0, -1, 0))):
                fuge(g, 'LadenBraun', list(k_), m_, ash=0, age=.6)


# ---------------------------------------------------------------- Dächer
def dachkoerper():
    O_ = lambda m, x, y: E_((x, 9), (x, -9), m, y)
    W = lambda m, x, y: E_((x, -9), (x, 9), m, y)
    N = lambda m, z, y: E_((9, z), (-9, z), m, y)
    Sd = lambda m, z, y: E_((-9, z), (9, z), m, y)
    r = lambda x0, x1, z0, z1: [(x0, z1), (x1, z1), (x1, z0), (x0, z0)]
    a = (FY - YW) / FN
    cap = lambda y: (0.0, 0.0, y)
    K = [('alt', r(-3.95, 15.6, ZN + .3, ZS - .3), [W(FN, FX - a, YW), O_(FN, FX + a, YW)]),
         ('alt', r(XW, 4, 1.9, ZS - .3), [W(FN, FX - a, YW)]),
         ('blech', r(XW - .10, 2, -20.4, 2.15), [W(.45, XW - .10, YW + .08), N(1.470, -20.4, YW + .08), Sd(1.470, WA[2] + 3.70, YW + .08)]),
         ('alt', r(10, XO + .02, -20.2, 1.6), [O_(.45, XO + .02, YO + .18), N(1.566, -20.2, YO + .18)])]
    for z in WA:
        K.append(('neu', r(XW - .10, 4, z - 3.7, z + 3.7), [W(1.645, XW - .12, YW + .08), N(1.470, z - 3.70, YW + .08), Sd(1.470, z + 3.70, YW + .08)]))
    for z in OA:
        K.append(('alt', r(8, XO - .05, z - 3.7, z + 3.7), [N(1.60, z, 20.1), Sd(1.60, z, 20.1)]))
    # die beiden steigenden Ebenen eines Satteldachs brauchen den Fußpunkt, nicht den First
    for i, z in enumerate(OA):
        f = 20.1 - 1.60 * 3.7
        K[7 + i] = ('alt', r(8, XO - .05, z - 3.7, z + 3.7), [N(1.60, z - 3.7, f), Sd(1.60, z + 3.7, f)])
    # Chor
    V = [(p[0] + (.22 if p[0] > CX else -.22), p[1] - (.22 if p[1] < -24.6 else 0)) for p in CH][::-1]
    y = 14.75
    K.append(('alt', V, [E_(V[0], V[1], 1.13, y), E_(V[1], V[2], 1.22, y), E_(V[2], V[3], 1.30, y), E_(V[3], V[4], 1.22, y), E_(V[4], V[5], 1.13, y)]))
    # Nordbau: Walmdach mit flacher Mitte und Giebelteil
    G, e = r(-7.12, .5, -31.57, -19.95), [W(1.0, -7.12, 5.25), N(1.10, -31.57, 5.25), Sd(1.0, -19.95, 5.25)]
    K += [('blech', G, e + [cap(9.0)]), ('alt', G, e + [cap(8.99)])]
    K.append(('alt', r(-2.50, 3.80, -34.0, -27.5), [W(1.16, -2.50, 4.95), O_(1.16, 3.80, 4.95)]))
    # Saal
    a = SO + .03 - SX
    K.append(('alt', r(SX - a - .1, SX + a, SN + .3, SS - .35), [W((17.5 - YS - .1) / a, SX - a, YS + .1), O_((17.5 - YS - .1) / a, SX + a, YS + .1)]))
    for z in SA:
        K.append(('neu', r(SX, SO - .05, z - 2.55, z + 2.55), [N(1.70, z - 2.45, YS + .02), Sd(1.70, z + 2.45, YS + .02)]))
    # Westflügel und Verbinder mit gemeinsamem Flachdach
    y = 14.35
    G, e = r(-17.40, -5.8, 14.72, 30.92), [W(1.35, -17.40, 11.05), Sd(1.5, 30.92, 10.42), N(1.24, 14.72, 11.10)]
    K += [('blech', G, e + [cap(y)]), ('alt', G, e + [cap(y - .01)])]
    for z in (17.38, 22.65, 27.95):
        a = 2.63
        K.append(('neu', r(-17.36, -13.8, z - a, min(z + a, 29.88)), [W(1.35, -17.36, 12.92), N(1.24, z - a, 11.07), Sd(1.24, z + a, 11.07)]))
    c, R = (-10.0, 1.85), 3.72
    V = vieleck(c, R, 0, -180, 8)
    G = [(c[0] - R, 8.0), (c[0] + R, 8.0)] + V
    e = [E_(p, q, 1.13, 10.12) for p, q in zip(V[:-1], V[1:])] + [W(1.13, c[0] - R, 10.12), O_(1.13, c[0] + R, 10.12)]
    K += [('blech', G, e + [cap(y)]), ('neu', G, e + [cap(y - .01)])]
    G, e = r(c[0] - R, -5.8, 7.9, 17.6), [W(1.13, c[0] - R, 10.12)]
    K += [('blech', G, e + [cap(y)]), ('neu', G, e + [cap(y - .01)])]
    G, e = r(-9.98, -2.4, 1.76, SN + .2), [N(.68, 1.76, 11.55)]
    K += [('blech', G, e + [cap(y)]), ('neu', G, e + [cap(y - .01)])]
    K.append(('neu', r(-17.32, -10.6, 12.22, 14.72), [W(.75, -17.32, 8.52)]))
    K.append(('neu', r(-17.45, SW_ + .1, 30.8, SS - .1), [W(.575, -16.60, 7.10)]))
    # Kreuzgang
    K.append(('hohl', r(TX + T1 - .1, 26.50, 2.35, 10.25), [N(.225, 2.35, 5.84), Sd(.225, 10.25, 5.84)]))
    K.append(('hohl', r(26.45, 33.15, 6.28, 10.25), [Sd(.225, 10.25, 5.84)]))
    K.append(('hohl', r(28.2, 33.15, 6.28, 33.3), [EO]))
    return K


def fernkoerper(K):
    """Fernstufen ohne Verschneidung: von den Blechdächern bleibt nur die flache Mitte, etwas angehoben, damit sie nicht mit den Ziegelflächen zusammenfällt"""
    aus = []
    for mat, G, E in K:
        if mat == 'BlechStriesen':
            c = min(E, key=lambda e: abs(e[0]) + abs(e[1]))
            for e in E:
                if e is not c:
                    G = kirchenlib._halb(G, tuple(np.subtract(e, c)))
            E = [(c[0], c[1], c[2] + (.15 if abs(c[0]) + abs(c[1]) < 1e-6 else 0))]
        if G:
            aus.append((mat, G, E))
    return aus


def daecher(g):
    K = [({'alt': B, 'neu': 'BiberNeuStriesen', 'blech': 'BlechStriesen', 'hohl': H}[k], G, E) for k, G, E in dachkoerper()]
    frei = [quadrat(*C, T1 - .02), acht(OT, 1.56), quadrat(*NT, ND - .02), quadrat(SX, SS - 1.08, 1.0), quadrat(-.80, -21.25, .76)]
    if not lmlib.GROB:
        for z in WA:
            g.tube(EI, [(-2.81, 20.0, z), (-2.81, 20.85, z)], .02, 3, **NN)
    g.tube(B, [(FX, FY + .02, ZN + .3), (FX, FY + .02, ZS - .5)], .11, 6, **BA)
    dachwerk(g, K if not lmlib.FLACH else fernkoerper(K), frei=frei, grat={B: B, 'BiberNeuStriesen': 'BiberNeuStriesen'}, r=.10, schnitt=not lmlib.FLACH, **BA)


def kollision(g):
    g.kol(quadrat(*C, T1), UK, 37.8)
    g.kol(acht(C, T3), 37.8, 44.0)
    r = lambda x0, z0, x1, z1: [(x0, z0), (x0, z1), (x1, z1), (x1, z0)]
    g.kol(r(XW, ZN, XO, 1.6), UK, 15.5)
    g.kol(r(-1.1, 1.0, TX - T1 + .2, ZS), UK, 18.0)
    g.kol(vieleck((15.12, 10.0), 2.1, 180, 0, 6) + [(17.22, 8.6), (13.02, 8.6)], UK, 9.5)
    for x0, x1 in ((3.55, 3.76), (5.85, 6.25), (8.68, 9.08), (11.20, 11.45)):    # Stützen der Portallaube
        g.kol(r(x0, ZS + .5, x1, ZS + 1.05), UK, 3.5)
    g.kol(r(3.55, ZS, 11.45, ZS + 1.05), UK, 1.18)
    g.kol(r(3.55, ZS, 11.45, ZS + 1.05), 3.4, 5.2)
    g.kol(CH, UK, 15.0)
    g.kol(r(-7.0, -31.45, -1.0, -20.0), UK, 7.0)
    g.kol(r(-2.35, -34.35, 3.65, -29.0), UK, 6.5)
    g.kol(quadrat(-.80, -21.25, .78), 15.0, 24.6)
    g.kol(quadrat(*NT, ND), UK, 19.0)
    g.kol(vieleck((NT[0] + .13, -25.70), 1.9, 0, -180, 6) + [(NT[0] - 1.77, -24.0), (NT[0] + 2.03, -24.0)], UK, 9.7)
    g.kol(vieleck((18.10, .75), 1.12, 100, -80, 6), UK, 13.3)
    g.kol(acht(OT, 1.58), 11.0, 20.2)
    # Saal, Westflügel und Verbinder
    g.kol(r(SW_, SN, SO, SS), UK, 11.0)
    g.kol(r(-17.48, 14.72, SW_ + .2, 30.85), UK, 11.0)
    g.kol(r(-16.6, 30.6, SW_ + .2, SS), UK, 7.5)
    g.kol(r(-17.25, 12.35, -13.0, 14.9), UK, 8.5)
    g.kol(r(-13.5, 1.85, XW + .3, SN + .5), UK, 11.0)
    g.kol(vieleck((-10.0, 1.85), 3.5, 0, -180, 6), UK, 10.0)
    g.kol(r(XW, 1.6, SO, SN + .3), UK, 11.0)
    g.kol(vieleck((-17.55, 32.35), 2.0, 0, 315, 7), UK, 11.0)
    g.kol(quadrat(SX, SS - 1.08, 1.0), 14.0, 21.0)
    for x in (-5.55 - 1.33, -5.55 + 1.33):
        g.kol(r(x - .30, SS, x + .30, SS + .94), UK, 4.1)
    g.kol(r(-7.17, SS, -3.93, SS + .94), UK, 1.6)
    g.kol(r(-7.43, SS, -3.67, SS + 1.12), 4.0, 6.6)
    # Kreuzgang: Säulen, Böden und Außenwände, die Bogengänge bleiben begehbar
    for i in range(9):
        z = 33.69 - 3.01 * i
        g.kol(r(2.47, z - .30, 2.97, z + .30), UK, 4.7)
    g.kol(r(SO, ZS, 2.97, 33.75), UK, .55)
    g.kol(r(28.5, 10.1, 33.0, 33.55), UK, .45)
    for i in range(9):
        z = 10.15 + 23.38 * i / 8
        g.kol(r(28.5, z - .28, 29.0, z + .28), UK, 6.0)
    g.kol(r(33.0 - .3, 6.42, 33.0, 33.55), UK, 7.0)
    g.kol(r(26.35, 6.42, 33.0, 6.72), UK, 6.6)
    g.kol(r(26.05, 2.60, 26.35, 6.72), UK, 5.9)
    g.kol(r(TX + T1 - .1, 2.60, 28.5, 10.0), UK, .85)
    g.kol(r(22.37, 2.60, 22.87, 3.10), UK, 5.0)
    for x in (22.22, 25.36, 28.38):
        g.kol(r(x - .25, 9.5, x + .25, 10.0), UK, 5.0)


def steinfarbe(Q, N):
    """Westseiten und Turmhelm rußschwarz, Süden und Osten heller; große Wolken"""
    y = Q[:, 1]
    return .30 * np.clip(-N[:, 0], 0, 1) - .08 * np.clip(N[:, 2], 0, 1) + .09 * np.sin(Q[:, 0] * .8 + y * .55) * np.sin(Q[:, 2] * .7 - y * .4) + .12 * np.clip((y - 40) / 6, 0, 1) \
        + .16 * np.clip((y - 12) / 14, 0, 1) * ((abs(Q[:, 0] - TX) < 4.3) & (abs(Q[:, 2] - TZ) < 4.3))        # Turm schwärzer als die Kirche


def umbenennen(g):
    for k in list(g.ch):
        n = (k[0], NAMEN.get(k[1], k[1]))
        if n != k:
            g.ch.setdefault(n, []).extend(g.ch.pop(k))


def bau():
    raster, lmlib.RASTER = lmlib.RASTER, max(lmlib.RASTER, 7.0)
    g = Geo()
    for f in TEILE:
        f(g)
    farbbild(g, 'BiberNeuStriesen', lambda Q, N: -.44 + .10 * np.sin(Q[:, 2] * .9 + Q[:, 1]))
    farbbild(g, S, steinfarbe)
    ohne_entartete(g)
    if not lmlib.GROB:
        kollision(g)
    umbenennen(g)
    lmlib.RASTER = raster
    return g


TEILE = [turm, kirche, tuermchen, chor, achtort, saal, westfluegel, kreuzgang, daecher]


def umriss():
    """fernste Stufe: geschlossene Körper mit unter 1500 Dreiecken"""
    g = Geo()
    f = Fern(g)
    W, D, H_, R_, N_ = dict(ash=0, age=.42), dict(ash=0, age=.80), dict(ash=0, age=.62), dict(ash=0, age=.62), dict(ash=0, age=.16)
    glas = lambda w, s, y0, y1, b, d=.06: f.feld(w, [(s - b / 2, y0), (s + b / 2, y0), (s + b / 2, y1 - b * .35), (s, y1), (s - b / 2, y1 - b * .35)], d, GL, **FERN_GLAS)
    dunkel = lambda w, s, y0, y1, b, d=.06: f.feld(w, [(s - b / 2, y0), (s + b / 2, y0), (s + b / 2, y1 - b * .35), (s, y1), (s - b / 2, y1 - b * .35)], d, 'TuerDunkel', **FERN_GLAS)
    ring = lambda c, r, n, a=0.0: [(c[0] + r * math.cos(t), c[1] + r * math.sin(t)) for t in np.radians(a - 360 / n * np.arange(n))]
    # Turm
    f.zug(quadrat(*C, T1), UK, 30.6, S, True, **W)
    P = quadrat(*C, T2)
    f.zug(P, 30.6, 37.75, S, True, ash=0, age=.5)
    g.poly(S, [(x, 37.74, z) for x, z in P], n=(0, 1, 0), **DU)
    for i, w in enumerate(seiten(P)):
        m = w.L / 2
        b, y0, y1 = (2.65, 24.8, 30.0) if i == 0 else (2.45, 25.4, 32.55)
        f.feld(w, [(m - b / 2, y0), (m + b / 2, y0), (m + b / 2, y1 - .85), (m + b * .3, y1 - .15), (m - b * .3, y1 - .15), (m - b / 2, y1 - .85)], T1 - T2 + .06, 'LadenBraun', ash=0, age=.6)
        f.giebel(w, m, [(1.93, 37.75), (0, 41.95)], 37.70, dick=.45, t=.05, mat=S, k=W, rk=D)
        f.scheibe(w, m, 36.4, 1.42, 'Zifferblatt', 8, .10, ash=0, age=0)
        if i == 0:
            g.box(w, m - 2.35, m + 1.95, 30.6, 32.1, 0, .72, S, faces='flrt', **D)
            f.feld(w, [(m - 1.85, 32.15), (m + 1.55, 32.15), (m + 1.55, 33.5), (m - 1.85, 33.5)], .05, 'TuerDunkel', **FERN_GLAS)
    for x in (-1, 1):
        for z in (-1, 1):
            c = (TX + x * 3.06, TZ + z * 3.06)
            f.zug(quadrat(*c, .36), 37.7, 40.85, S, True, **D)
            f.helm(quadrat(*c, .40), 40.8, c, 41.45, 0, S, **D)
    A8 = acht(C, T3)
    f.zug(A8, 37.7, 43.7, S, True, **H_)
    f.helm(acht(C, T3 + .22), 43.62, C, 58.0, .30 / 3.2, S, **D)
    f.helm(ring(C, .30, 6), 57.6, C, 59.4, 1.9, S, **D)
    f.helm(ring(C, .57, 6), 59.4, C, 60.45, 0, S, **D)
    # Treppenturm und halbrunder Vorbau am Turm
    c = (18.10, .75)
    f.zug(ring(c, 1.20, 8, 22.5), UK, 13.3, S, True, **W)
    f.helm(ring(c, 1.46, 8, 22.5), 13.28, c, 15.3, 0, KU, **KK)
    c = (15.12, 10.0)
    V = [(c[0] - 2.1, 8.7)] + vieleck(c, 2.18, 180, 0, 6) + [(c[0] + 2.1, 8.7)]
    f.zug(V, UK, 9.2, S, **W)
    f.kranz(V[1:-1], 6.5, .25, .5, S, **D)
    for a, b in zip(V[1:-2], V[2:-1]):
        w = W_(a, b)
        f.feld(w, [(.15, 6.95), (w.L - .15, 6.95), (w.L - .15, 8.5), (.15, 8.5)], .05, GL, **FERN_GLAS)
    f.helm(ring(c, 2.44, 8, 0), 9.18, c, 10.15, .62, KU, **KK)
    f.helm(ring(c, 2.44 * .62, 8, 0), 10.15, c, 10.55, 0, KU, **KK)
    # Kirche: Südgiebel, West- und Ostwand, Nordgiebel
    rg = dict(mat=S, k=W, rk=D, t=.05)
    w = W_((-1.10, ZS), (TX - T1 + .02, ZS))
    m = CX + 1.10
    f.giebel(w, m, [(m + .15, 25.30 - 1.16 * (m + .15)), (0, 25.45)], UK, [(w.L - m, 25.30 - 1.16 * (w.L - m)), (0, 25.45)], dick=.55, **rg)
    glas(w, m, 10.7, 14.95, 3.3)
    for d in (-1, 1):
        f.scheibe(w, m + d * 3.0, 11.8, .80, GL, 5)
    for x in (3.15, 4.55, 5.95, 7.35, 8.75):
        f.feld(w, [(x + 1.10 - .38, 8.95), (x + 1.10 + .38, 8.95), (x + 1.10 + .38, 10.35), (x + 1.10 - .38, 10.35)], .06, GL, **FERN_GLAS)
    f.feld(w, [(m - .85, 19.14), (m + .85, 19.14), (m + .85, 20.3), (m - .85, 20.3)], .06, 'TuerDunkel', **FERN_GLAS)
    f.spitze(w.xz(m, -.2), 25.2, 27.4, .30)
    for d in (-1, 1):
        c = w.xz(m + d * 2.85, -.18)
        f.spitze(c, 21.8, 23.2, .32)
    w = W_((3.55, ZS + 1.05), (11.45, ZS + 1.05))
    f.zug([(3.55, ZS), (3.55, ZS + 1.05), (11.45, ZS + 1.05), (11.45, ZS)], UK, 5.15, S, **W)
    g.dach(S, [(3.55, 5.15, ZS + 1.05), (11.45, 5.15, ZS + 1.05), (11.45, 5.4, ZS), (3.55, 5.4, ZS)], **D)
    for x in (4.76, 7.49, 10.20):
        dunkel(w, x - 3.55, 1.18, 4.4, 2.0)
    w = W_((XW, ZN), (XW, 2.12))
    f.zug([(CH[0][0], ZN), (XW, ZN), (XW, 2.12), (-2.4, 2.12)], UK, YW, S, **W)
    f.kranz([(XW, ZN), (XW, 2.12)], YW + .12, .30, .32, KU, **KK)
    for z in WA:
        f.scheibe(w, z + (.75 if z < -15 else .35 if z < -5 else 0) - ZN, 11.28, 1.80, 'GlasStriesen', 8, ash=0, age=0)
    for z in (-13.0, -5.4):
        g.box(w, z - ZN - .47, z - ZN + .47, UK, 12.3, 0, .8, S, faces='flrt', **W)
    w = W_((XO, 1.6), (XO, ZN))
    f.zug([(XO, 1.6), (XO, ZN)], UK, YO, S, **W)
    for z in OA:
        m = 1.6 - z
        f.giebel(w, m, [(2.42, 16.0), (0, 21.15)], YO, dick=.5, **rg)
        f.scheibe(w, m, 11.7, 1.92, 'GlasStriesen', 8, ash=0, age=0)
        f.feld(w, [(m - 1.7, 6.35), (m + 1.7, 6.35), (m + 1.7, 9.1), (m - 1.7, 9.1)], .06, GL, **FERN_GLAS)
        for d in (-1.42, 1.42):
            f.feld(w, [(m + d - .48, 1.85), (m + d + .48, 1.85), (m + d + .48, 4.3), (m + d - .48, 4.3)], .06, GL, **FERN_GLAS)
    for z in (-19.55, -12.95, -5.35):
        g.box(w, 1.6 - z - .55, 1.6 - z + .55, UK, 12.9, 0, 1.0, S, faces='flrt', **W)
    w = W_((XO - 1.9, ZN), (-3.7, ZN))
    m = XO - 1.9 - FX
    f.giebel(w, m, [(m, FY + .30 - FN * m), (0, FY + .35)], 9.0, dick=.55, **rg)
    f.spitze(w.xz(m, 0), 25.2, 27.2, .28)
    # nordöstliches Türmchen, runde Kapelle, Eingangsvorbau
    P = quadrat(*NT, ND)
    f.zug(P, UK, 18.95, S, True, **W)
    f.helm(quadrat(*NT, ND + .30), 18.95, NT, 20.1, .74, B, **R_)
    f.helm(quadrat(*NT, (ND + .30) * .74), 20.1, NT, 24.6, 0, B, **R_)
    f.stab(NT, 24.4, 26.2, .12, KU, **KK)
    for w in seiten(P)[:3]:
        f.feld(w, [(w.L / 2 - 1.1, 16.75), (w.L / 2 + 1.1, 16.75), (w.L / 2 + 1.1, 17.85), (w.L / 2 - 1.1, 17.85)], .06, GL, **FERN_GLAS)
    c = (NT[0] + .13, -25.70)
    V = [(c[0] + 1.95, NT[1] - ND)] + vieleck(c, 1.95, 0, -180, 6) + [(c[0] - 1.95, NT[1] - ND)]
    f.zug(V, UK, 9.6, S, **W)
    for a, b in zip(V[1:-2], V[2:-1]):
        g.dach(B, [(a[0], 9.6, a[1]), (b[0], 9.6, b[1]), (c[0], 13.0, c[1])], **R_)
    for q in (0, 1):
        a, b = (V[0], V[1]) if q == 0 else (V[-2], V[-1])
        g.dach(B, [(a[0], 9.6, a[1]), (b[0], 9.6, b[1]), (c[0], 13.0, b[1]), (c[0], 13.0, a[1])], **R_)
    zc = NT[1] + .10
    w = W_((18.40, zc + 1.42), (18.40, zc - 1.42))
    f.giebel(w, 1.42, [(1.42, 3.9), (0, 6.2)], UK, dick=1.4, **rg)
    dunkel(w, 1.42, 1.18, 3.75, 1.36)
    # Chor, Nordbau, Schornstein
    P = CH[::-1]
    f.zug(P, UK, 14.75, S, **W)
    f.kranz(P, 14.85, .32, .32, KU, **KK)
    for i, (a, b) in enumerate(zip(P[:-1], P[1:])):
        w = W_(a, b)
        for d in ((-2.1, 0, 2.1) if i == 2 else (0,) if 0 < i < 4 else ()):
            glas(w, w.L / 2 + d, 7.9, 12.0, 1.30)
    f.zug([(CH[0][0], -31.45), (-7.0, -31.45), (-7.0, -20.0), (XW, -20.0)], UK, 5.2, S, **W)
    f.zug([(3.65, -29.4), (3.65, -34.35), (-2.35, -34.35), (-2.35, -31.4)], UK, 4.9, S, **W)
    w = W_((3.65, -34.35), (-2.35, -34.35))
    f.giebel(w, 3.0, [(3.0, 5.0), (0, 8.75)], 4.88, dick=.45, **rg)
    for d in (-1.2, 1.2):
        f.feld(w, [(3.0 + d - .42, 1.7), (3.0 + d + .42, 1.7), (3.0 + d + .42, 3.6), (3.0 + d - .42, 3.6)], .06, GL, **FERN_GLAS)
    c = (-.80, -21.25)
    f.zug(quadrat(*c, .80), 14, 20.3, S, True, **W)
    g.poly(S, [(x, 20.3, z) for x, z in quadrat(*c, .80)], n=(0, 1, 0), **DU)
    f.zug(quadrat(*c, .52), 20.2, 24.65, Z, True, ash=0, age=.3)
    g.poly(Z, [(x, 24.65, z) for x, z in quadrat(*c, .52)], n=(0, 1, 0), ash=0, age=1)
    # achteckiges Treppentürmchen
    P = acht(OT, 1.60)
    f.zug(P, 11.5, 20.1, S, True, **W)
    f.helm(acht(OT, 1.84), 20.1, OT, 24.7, 0, B, **N_)
    f.stab(OT, 24.4, 25.9, .14, KU, **KK)
    for w in seiten(P):
        f.feld(w, [(w.L / 2 - .28, 18.1), (w.L / 2 + .28, 18.1), (w.L / 2 + .28, 19.4), (w.L / 2 - .28, 19.4)], .06, GL, **FERN_GLAS)
    # Saal
    w = W_((SO, SS), (SO, ZS))
    f.zug([(SO, SS), (SO, ZS)], UK, YS + .1, S, **W)
    for z in SA:
        f.giebel(w, SS - z, [(2.42, YS + .05), (0, 14.65)], YS, dick=.4, **rg)
        f.scheibe(w, SS - z, 7.7, 1.42, GL, 8)
    w = W_((SO, SN), (SW_, SN))
    m = SO - SX
    f.giebel(w, m, [(m, 18.05 - 1.18 * m), (0, 18.1)], 9.5, dick=.5, **rg)
    w = W_((-16.60, SS), (SO, SS))
    m = SX + 16.60
    f.feld(w, [(0, UK), (5.5, UK), (5.5, 10.25), (5.15, 10.25), (0, 7.3)], 0, S, **W)
    f.giebel(w, m, [(5.65, 10.7), (5.36, 11.0), (4.46, 12.45), (3.17, 14.0), (2.02, 16.0), (1.10, 17.5), (0, 18.25)], UK, dick=.55, mat=S, k=W, rk=D, t=.12)
    f.scheibe(w, m, 10.32, 1.40, GL, 8)
    dunkel(w, m, 14.1, 15.95, .5)
    for x, y in ((-14.75, 7.37), (-13.64, 8.02), (-12.53, 8.67), (-11.43, 9.32)):
        f.feld(w, [(x + 16.6 - .28, y - 1.2), (x + 16.6 + .28, y - 1.2), (x + 16.6 + .28, y), (x + 16.6 - .28, y)], .06, GL, **FERN_GLAS)
    dunkel(w, 3.94, 1.6, 4.95, 1.74)
    for x in (-2.32, -9.28):
        glas(w, x + 16.6, 2.6, 4.7, 1.04)
    m = 11.05
    g.box(w, m - 1.62, m + 1.62, UK, 5.5, 0, .88, S, faces='flr', **W)
    g.box(w, m - 1.88, m + 1.88, 5.4, 6.6, 0, 1.12, S, faces='flrtb', **D)
    dunkel(w, m, 1.6, 5.05, 2.0, .94)
    c = (SX, SS - 1.08)
    f.zug(quadrat(*c, 1.02), 14.8, 21.0, S, True, **H_)
    for w in seiten(quadrat(*c, 1.02)):
        f.feld(w, [(.42, 18.5), (w.L - .42, 18.5), (w.L - .42, 20.4), (.42, 20.4)], .05, 'TuerDunkel', **FERN_GLAS)
    f.helm(quadrat(*c, 1.18), 20.95, c, 24.0, 0, S, **D)
    # Westflügel, Verbinder, Kuppelturm
    x, z0 = -17.48, 14.72
    w = W_((x, z0), (x, 30.85))
    f.zug([(-12.6, z0), (x, z0), (x, 30.85), (SW_ + .1, 30.85)], UK, 11.05, S, **W)
    for z in (17.38, 22.65, 27.95):
        f.giebel(w, z - z0, [(2.6, 11.0), (1.1, 13.0), (0, 13.2)], 10.95, dick=.4, **rg)
        f.scheibe(w, z - z0, 8.5, 1.42, GL, 8)
        f.feld(w, [(z - z0 - 1.2, 2.7), (z - z0 + 1.2, 2.7), (z - z0 + 1.2, 4.6), (z - z0 - 1.2, 4.6)], .06, GL, **FERN_GLAS)
    f.zug([(-13.45, 12.35), (-17.25, 12.35), (-17.25, z0)], UK, 8.52, S, **W)
    f.feld(W_((-10.8, 12.35), (-17.25, 12.35)), [(0, 8.5), (6.45, 8.5), (0, 13.38)], 0, S, **W)
    P = [(-5.9, 1.86)] + vieleck((-10.0, 1.85), 3.6, 0, -180, 6) + [(-13.6, z0)]
    f.zug(P, UK, 10.15, S, **W)
    f.feld(W_((-3.9, 1.82), (-8.1, 1.82)), [(0, 10), (4.2, 10), (4.2, 11.5), (0, 11.5)], 0, S, **W)
    for a, b in zip(P[1:-1], P[2:]):
        w = W_(a, b)
        for y in (1.9, 7.05):
            for s in ((2.65, 5.35, 8.05) if w.L > 3 else (w.L / 2,)):
                f.feld(w, [(s - .38, y), (s + .38, y), (s + .38, y + 1.8), (s - .38, y + 1.8)], .06, GL, **FERN_GLAS)
    c = (-17.55, 32.35)
    P = ring(c, 2.12, 8, 22.5)
    f.zug(P, UK, 9.5, S, True, **W)
    f.kranz(P, 6.95, .28, .5, KU, True, **KK)
    for i in (2, 3, 4, 5, 6):
        w = W_(P[i], P[(i + 1) % 8])
        f.feld(w, [(.3, 7.02), (w.L - .3, 7.02), (w.L - .3, 8.6), (.3, 8.6)], .05, GL, **FERN_GLAS)
    f.helm(ring(c, 2.40, 8, 22.5), 9.48, c, 10.75, .70, KU, **KK)
    f.helm(ring(c, 2.40 * .70, 8, 22.5), 10.75, c, 11.45, 0, KU, **KK)
    f.stab(c, 11.2, 12.95, .34, S, **D)
    # Kreuzgang
    dv = lambda V, k: g.dach(H, V, **k)
    hk = dict(ash=0, age=.45)
    xw = 2.97
    ho = lambda z: 4.70 + .65 * (33.75 - z) / 24
    w = W_((xw, 33.75), (xw, ZS))
    f.feld(w, [(0, UK), (w.L, UK), (w.L, ho(ZS)), (0, ho(33.75))], 0, S, **W)
    dv([(3.42, ho(33.75), 33.75), (3.42, ho(ZS), ZS), (SO, ho(ZS) + .9, ZS), (SO, ho(33.75) + .9, 33.75)], hk)
    v = W_((SO, 33.76), (xw, 33.76))
    f.feld(v, [(0, UK), (v.L, UK), (v.L, 5.45), (0, 6.2)], 0, S, **W)
    dunkel(v, 1.08, .45, 3.9, 1.78)
    for i in range(8):
        a = 1.57 + 3.01 * i
        z = 33.75 - a
        dunkel(w, a, .5 + .024 * a, ho(z) - 1.05, 2.3)
    xt, xn, zn, zs, xo, xr, z1 = TX + T1 - .05, 26.35, 2.60, 10.0, 28.5, 33.0, 33.55
    f.zug([(xr, 6.42), (xn, 6.42), (xn, zn), (xt, zn)], UK, 5.85, S, **W)
    f.feld(W_((xr, 6.42), (xn, 6.42)), [(0, 5.85), (xr - xn, 5.85), (xr - xn, 6.70), (0, 6.92)], 0, S, **W)
    f.zug([(xt, zs), (xo, zs)], UK, 5.85, S, **W)
    oe = lambda x, z: hofdach(EO, x, z)
    for a, b in (((xr, z1), (xr, 6.42)), ((xo, zs), (xo, z1)), ((xo, z1), (xr, z1))):
        w = W_(a, b)
        f.feld(w, [(0, UK), (w.L, UK), (w.L, oe(*b) + (.28 if a[1] == b[1] else 0)), (0, oe(*a) + (.28 if a[1] == b[1] else 0))], 0, S, **W)
    w = W_((xo, zs), (xo, z1))
    for i in range(8):
        s = .15 + (w.L - .17) * (i + .5) / 8
        dunkel(w, s, .85 - .02 * s, oe(xo, zs + s) - .95, 2.3)
    w = W_((xt, zs), (xo, zs))
    for i in range(3):
        dunkel(w, .1 + (w.L - .3) * (i + .5) / 3, .85, 4.9, 2.3)
    w = W_((xn, zn), (xt, zn))
    for i in range(2):
        dunkel(w, w.L * (i + .5) / 2, .85, 4.8, 2.9)
    K = [({'alt': B, 'neu': 'BiberNeuStriesen', 'blech': 'BlechStriesen', 'hohl': H}[k], G, E) for k, G, E in dachkoerper()]
    dachwerk(g, fernkoerper(K), frei=(), grat={}, r=0, schnitt=False, **R_)
    farbbild(g, 'BiberNeuStriesen', lambda Q, N: -.44 + 0 * Q[:, 1])
    farbbild(g, S, steinfarbe)
    ohne_entartete(g)
    umbenennen(g)
    f.ende()
    return g
