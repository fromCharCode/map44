"""Garnisonkirche St. Martin Dresden, Albertstadt, Stauffenbergallee (Lossow & Viehweger, 1895 bis 1900): neuromanische Doppelkirche aus gelbem Sandstein
mit roten Säulen, der evangelische Teil im Westen, der katholische im Osten, dazwischen vor der Straßenseite der Hauptturm mit Steinhelm.

Rahmen: x nach Osten längs der Kirche, z nach Süden (Straße im Norden, -z), y über 22,39. First bei z = -4,35.
Grundriss und Dachformen aus LoD2 (DESNATPU1000HpTL) und DOM1, Höhen aus acht gelösten Fotokameras (±0,2 bis 0,4 m, an den roten Türmen im Grundriss ±0,5 m).
Nicht belegt: Rückseiten des Hauptturms unter der Dachhöhe, das Innere der Turmhalle, die Südwand hinter den Rundtreppen. Bauplastik nur im Umriss.
"""
import kirchenlib
from kirchenlib import *
from blasewitz import fuge, block, absatz, prisma, speier as speier_
from blasewitz import plan as plan_
from briesnitz import weiter
import martin
from fernlib import Fern, FERN_GLAS, FERN_STEIN
from martin import waende, platten, traufe, fallrohr, pfeiler

INFO = {"file": "garnison.glb", "x": 2099.415, "z": -2646.032, "y": 22.39, "yaw": -28.795, "teilhoehe": 30.0, "zelle": 80.0, "boden": -.1, "glied": .10,
        "notes": "Garnisonkirche St. Martin: Hauptturm mit Balkon, Uhren und Steinhelm, drei Türme mit Ziegelhelmen, zwei Dachreiter, Rosengiebel, Rundfensterchor, Apsis mit Umgang"}
S, T, B, KU, EI, GL = 'SandMartin', 'TurmGarnison', 'BiberGarnison', 'Gruenspan', 'Eisen', 'GlasBlasewitz'
UK = -1.2
A, SAND, HELL, DU, NN = dict(ash=1.0, age=.34), dict(ash=0.0, age=.32), dict(ash=0.0, age=.12), dict(ash=0.0, age=.98), dict(ash=0, age=0)
AT, TK, HK = dict(ash=1.0, age=.52), dict(ash=1.0, age=.40), dict(ash=1.0, age=.72)   # Turmfelder, verfugte Turmpfeiler, Steinhelm
BK, ZK = dict(ash=1.0, age=.30), dict(ash=0.0, age=.40)
GA = dict(age=.1, ash=0)
SW = 1.0                                                     # Oberkante des Sockels
TX, TZ = .82, -23.05                                         # Hauptturm
C = (TX, TZ)
XW, XO, ZN, ZS, ZM = -30.40, 25.55, -13.32, 4.62, -4.35      # Langhaus und First
TR = 15.0                                                    # Traufhöhe
RT = {'NW': (-23.45, -19.80), 'SW': (-23.20, 11.50), 'SO': (-2.45, 11.45)}   # rote Türme
RH = 3.0                                                     # halbe Breite
RR = {'NW': (-24.0, -24.55), 'SW': (-23.3, 15.85), 'SO': (-2.1, 15.85)}    # Rundtreppen
QX, PX = -12.75, 16.75                                       # Achsen des westlichen und des östlichen Querarms
QN, PN = -26.05, -18.62                                      # deren Giebelwände
QB, PB = 6.35, 4.90                                          # deren halbe Breite
OY = 23.5                                                    # Rundfenster im Ostgiebel
CH = [(-19.18, 8.0), (-19.18, 16.38), (-15.69, 20.50), (-10.06, 20.50), (-6.49, 16.38), (-6.49, 8.0)]
AC = (16.70, 4.55)                                           # Mitte der Ostapsis


# ---------------------------------------------------------------- Helfer
def W_(*p):
    return Wand(list(p))


def acht(c, a, dreh=False):
    """Achteck mit dem Innenhalbmesser a, Seiten nach den Haupt- und Schrägrichtungen; dreh: Eckhalbmesser a, Ecken in den Hauptrichtungen"""
    if not dreh:
        return lmlib.achteck(a, None, c)
    return [(c[0] + a * math.cos(t), c[1] + a * math.sin(t)) for t in np.radians(90 - 45 * np.arange(8))]


def vieleck(c, r, w0, w1, n):
    """n Seiten eines Vielecks mit dem Eckhalbmesser r zwischen den Winkeln w0 und w1 (Grad, 90 = Süd), Laufrichtung wie Wand"""
    return [(c[0] + r * math.cos(t), c[1] + r * math.sin(t)) for t in np.radians(np.linspace(w0, w1, n + 1))]


def mauer(g, P, y1, ops=None, y0=UK, k=A, d=0.0):
    """Wände über dem offenen Linienzug P, ops = {Seite: Öffnungen}"""
    for i, (a, b) in enumerate(zip(P[:-1], P[1:])):
        if math.dist(a, b) > 1e-3:
            w = W_(a, b)
            O = [o for o in (ops or {}).get(i, ()) if not getattr(o, 'flach', False)]
            (g.panel(w, 0, w.L, y0, y1, O, d, S, **k) if O else g.rect(w, 0, w.L, y0, y1, d, S, **k))


def sockel(g, P, caps=True, closed=False):
    g.sweep(S, P, [(.16, UK), (.16, SW - .22), (.10, SW - .06), (0, SW)], caps=caps and not closed, closed=closed, **dict(DU, age=.88))


def schlag(g, P, y, aus=.22, h=.55, caps=True, closed=False, w=None):
    """Wasserschlag: Kehle, Platte und dunkle Schräge zurück zur Wand"""
    g.sweep(S, P, [(0, y - .30), (aus * .5, y - .20), (aus, y - .12), (aus, y), (0, y + h)], w=w, caps=caps and not closed, closed=closed, **DU)


def sims(g, pfad, y0, y1, aus, w=None, closed=False, k=DU, mat=S):
    """Gesims: Kehle, Platte, Wasserschlag"""
    h = y1 - y0
    g.sweep(mat, pfad, [(0, y0), (aus * .5, y0 + h * .24), (aus, y0 + h * .46), (aus, y0 + h * .74), (0, y1)], w=w, closed=closed, caps=not closed, **k)


def kante(g, w, P, b, vor, hinten, mat, age):
    """Abdeckung kleiner Zwerchgiebel, drei Flächen"""
    g.sweep(mat, P, [(b * .5, -hinten), (b * .6, vor), (-b * .5, vor), (-b * .5, 0)], w=w, plane='v', caps=True, ash=0, age=age)


def scheibchen(g, w, o, d, glas=GL):
    """Glas hinter der Laibung: ein Rechteck genügt, die Ecken stecken im Mauerwerk"""
    g.rect(w, o.a - .02, o.b + .02, o.y0 - .02, float(o.hi(o.ss()).max()) + .01, d, glas, **NN)


def laden(g, w, o, dep, teil=.36):
    """schräge Schallbretter, von beiden Seiten sichtbar"""
    if lmlib.GROB:
        return
    gr, g.grp = g.grp, 'nah'
    n = int(round((o.top - o.y0) / teil))
    for i in range(n):
        y = o.y0 + (o.top - o.y0) * (i + 1) / n
        h = min(o.half(y - .02), o.w / 2)
        if h > .12:
            g.dach('LadenBraun', [punkt(w, o.c - h, y - .22, -dep + .30), punkt(w, o.c + h, y - .22, -dep + .30), punkt(w, o.c + h, y, -dep + .05), punkt(w, o.c - h, y, -dep + .05)], age=.35, ash=0)
    g.grp = gr


def saeule(g, c, y0, y1, r, k=None, segs=8, rot=False, w=None):
    """Säule mit Fuß und Kelchkapitell; die vielen dünnen Schäfte dieses Baus haben nur vier Seiten, vor einer Wand w nur die beiden vorderen"""
    if lmlib.FLACH:
        return
    k = k or SAND
    m, q = ('ZiegelPetri', dict(ash=0, age=.48)) if rot else (S, k)
    h = r * (2.6 if r < .2 else 1.7)
    f = 1.5 if r < .2 else .8
    if lmlib.GROB:
        g.lathe(m, c, [(r, y0), (r, y1)], 4, **q)
        return
    if r < .125:
        f = math.degrees(math.atan2(w.n[0][1], w.n[0][0])) if w is not None else 0
        a = (2, f - 90, f + 90) if w is not None else (4, 0, 360)
        g.lathe(m, c, [(r * 1.1, y0), (r * 1.1, y1 - h)], *a, **q)
        g.lathe(S, c, [(r * 1.0, y1 - h), (r * 2.0, y1)], *a, **k)
        return
    n = 6 if r < .2 else 8
    g.lathe(S, c, [(r * 1.6, y0), (r, y0 + r * f)], n, **k)
    g.lathe(m, c, [(r, y0 + r * f), (r, y1 - h)], n, **q)
    g.lathe(S, c, [(r, y1 - h), (r * 1.3, y1 - h * .6), (r * 1.85, y1)], n, **k)


def bogenfenster(g, w, c, br, y0, ys, weit=.13, tief=.34, licht=0, glas=GL, d=0.0, bank=.16, k=None):
    """kleines Rundbogenfenster: gekehltes Gewände, schräge Bank, dunkle Scheibe; liefert den Ausschnitt für die Wand"""
    k = k or SAND
    o = Op(c, br, y0, ys, 'arch', n=8 if br > .9 else 5 if br > .55 else 4)
    s = o.ss(w.ds)
    if lmlib.FLACH:
        g.between(w, s, o.lo(s), o.hi(s), d + .05, glas, **NN)
        o.flach = True
        return o
    a = weiter(o, weit)
    a.y0 = y0 - bank
    L = [(o.a, a.y0)] + o.contour(w.ds)[1:-1] + [(o.b, a.y0)]
    g.sweep(S, L, [(weit, 0), (weit * .25, -.12), (0, -tief)] if br > .65 else [(weit, 0), (0, -tief)], w=w, plane='v', base=d, **k)
    scheibchen(g, w, o, d - tief + .02, glas)
    g.dach(S, [punkt(w, a.a, a.y0, d), punkt(w, a.b, a.y0, d), punkt(w, a.b, y0 + .01, d - tief + .02), punkt(w, a.a, y0 + .01, d - tief + .02)], **DU)
    return a


def fries(g, w, s0, s1, y0, y1, aus=.14, teil=.58):
    """Rundbogenfries: Hängebögen auf kleinen Kragsteinen vor der glatten Wand"""
    if lmlib.FLACH:
        return
    k = dict(ash=0, age=.50)
    if lmlib.GROB:
        g.box(w, s0, s1, y0 + .35 * (y1 - y0), y1, 0, aus, S, faces='fb', **k)
        return
    n = max(1, int(round((s1 - s0) / teil)))
    b = (s1 - s0) / n
    r = min(b * .37, y1 - y0 - .14)
    gr, g.grp = g.grp, 'nah'
    f = np.linspace(math.pi, 0, 4 if y0 > 9 else 5)
    ym = y1 - r - .10
    for i in range(n):
        c = s0 + (i + .5) * b
        s, lo = c + r * np.cos(f), ym + r * np.sin(f)
        g.between(w, s, lo, np.full_like(s, y1), aus, S, **k)
        V = [(c + r * math.cos(a), ym + r * math.sin(a)) for a in f]
        g.sweep(S, V, [(0, aus), (0, 0)], w=w, plane='v', **DU)
    for i in range(n + 1):
        a, e = max(s0, s0 + i * b - (b / 2 - r)), min(s1, s0 + i * b + (b / 2 - r))
        if y0 > 9:                                           # hoch oben: Kragstein als Keil
            g.dach(S, [punkt(w, a, ym, aus), punkt(w, e, ym, aus), punkt(w, e, y1, aus), punkt(w, a, y1, aus)], **k)
            fuge(g, S, [punkt(w, a, y0 - .12, 0), punkt(w, e, y0 - .12, 0), punkt(w, e, ym, aus), punkt(w, a, ym, aus)], (w.n[0][0], -.5, w.n[0][1]), **DU)
        else:
            g.box(w, a, e, y0 - .05, y1, 0, aus, S, faces='flrb', **k)
    g.grp = gr


def zahn(g, w, s0, s1, y, h, teil=.34, aus=.16):
    """Zahnschnitt unter dem Gesims"""
    if lmlib.GROB:
        return
    gr, g.grp = g.grp, 'nah'
    n = max(1, int((s1 - s0) / teil))
    for i in range(n):
        s = s0 + (s1 - s0) * (i + .5) / n
        g.box(w, s - teil * .27, s + teil * .27, y, y + h + .12, 0, aus, S, faces='flrb', **DU)
    g.grp = gr


def perle(g, c, y, r):
    """kleine Kugel an den Goldkreuzen"""
    fernprofil(g, 'Gold', c, [(0, y - r), (r, y), (0, y + r)], 4, **GA)


def bahn(g, w, c, b, y0, ys, tief=.34, weit=.13, d=0.0, glas=GL, bank=.16):
    """kleines Rundbogenfenster"""
    return bogenfenster(g, w, c, b, y0, ys, weit, tief, 0, glas, d=d, bank=bank)


def reihe(g, w, cs, b, y0, top, tief=.34, weit=.11, r=.085, d=0.0, glas=GL, rand=True, k=SAND):
    """Fensterreihe mit roten Säulchen auf den Zwischenpfeilern; liefert die Öffnungen"""
    O = [bogenfenster(g, w, c, b, y0, top - b / 2, weit, tief, 0, glas, d=d, bank=.14, k=k) for c in cs]
    if not lmlib.FLACH:
        t = (cs[1] - cs[0]) / 2 if len(cs) > 1 else b
        for c in [(p + q) / 2 for p, q in zip(cs[:-1], cs[1:])] + ([cs[0] - t, cs[-1] + t] if rand else []):
            saeule(g, w.xz(c, d + .03), y0 - .04, top - b / 2 + .05, r, segs=6, rot=True, w=w)
    return O


def blenden(g, w, s0, s1, n, y0, y1, tief=.16, d=0.0, r=.07, luft=.30, saeulen=True, k=AT):
    """Blendarkade aus n Rundbögen mit roten Säulchen; liefert die Öffnungen für die Wand"""
    t = (s1 - s0) / n
    b = t * (1 - luft)
    O = [Op(s0 + (i + .5) * t, b, y0, y1 - b / 2, 'arch', n=5) for i in range(n)]
    for o in O:
        if lmlib.FLACH:
            o.flach = True
            continue
        g.sweep(S, o.contour(w.ds), [(0, d), (0, d - tief)], w=w, plane='v', **dict(k, ash=0))
        g.rect(w, o.a - .01, o.b + .01, y0, o.top + .01, d - tief, S, **k)
        g.dach(S, [punkt(w, o.a, y0, d), punkt(w, o.b, y0, d), punkt(w, o.b, y0 + .03, d - tief), punkt(w, o.a, y0 + .03, d - tief)], **DU)
    if saeulen and not lmlib.GROB:
        for i in range(n + 1):
            saeule(g, w.xz(s0 + i * t, d + .01), y0, y1 - b / 2 + .03, r, segs=6, rot=True, w=w)
    return O


def bogensaum(g, w, o, weit, vor=.07, d=0.0, k=SAND):
    """vortretende Bogenrahmung über dem Kämpfer"""
    if not lmlib.FLACH:
        V = [p for p in o.contour(w.ds) if p[1] >= o.y1 - 1e-6]
        g.sweep(S, V, [(weit, 0), (weit - .03, vor), (0, vor * .6)], w=w, plane='v', base=d, caps=True, **k)


def bogenstab(g, w, s, y, r, d, dick, n, a0, a1, mat=None):
    """Maßwerkstab auf einem Kreisbogen, zwei schräge Flächen nach vorn; mat = anderer Werkstoff, etwa Eisen"""
    g.sweep(mat or S, [(s + r * math.cos(a), y + r * math.sin(a)) for a in np.radians(np.linspace(a1, a0, n + 1))], [(dick, d - dick * .3), (0, d + dick), (-dick, d - dick * .3)], w=w, plane='v', ash=0, age=0 if mat else .30)


def passkreis(g, w, m, y, R, n, d, stab=.05, mitte=0.0, dreh=0.0):
    """Vielpass aus Rundstäben im Kreis vom Halbmesser R"""
    if lmlib.GROB:
        return
    k = dict(ash=0, age=.30)
    q = R * math.sin(math.pi / n) / (1 + math.sin(math.pi / n)) * 1.06
    for i in range(n):
        a = 360 * i / n + 90 + dreh
        t = math.radians(a)
        bogenstab(g, w, m + (R - q) * math.cos(t), y + (R - q) * math.sin(t), q, d, stab, 5 if R < 1 else 8, a - 108, a + 108)
    if mitte:
        reif(g, w, m, y, mitte, d, stab, S, 12, seg=4, **k)


def grossfenster(g, w, c, y0=6.30, b=1.36, top=9.72, yr=10.88, r=.80, br=1.96, rot=True):
    """Kirchenfenster in gemeinsamer Rundbogenblende: unten eine Rundbogenbahn, darüber ein Sechspass, seitlich rote Dienste"""
    o = Op(c, br, y0, yr + .06, 'arch', n=10)
    if lmlib.FLACH:
        u = Op(c, b, y0, top - b / 2, 'arch', n=6)
        s = u.ss()
        g.between(w, s, u.lo(s), u.hi(s), .06, GL, **NN)
        g.scheibe(w, c, yr, [(r, .06), (0, .061)], 8, GL, **NN)
        o.flach = True
        return o
    t = .20
    g.sweep(S, Op(c, br, y0 - .28, yr + .06, 'arch', n=10).contour(w.ds), [(.16, 0), (.10, .07), (0, 0), (0, -t)], w=w, plane='v', **SAND)
    g.dach(S, [punkt(w, o.a, y0 - .20, .03), punkt(w, o.b, y0 - .20, .03), punkt(w, o.b, y0 + .02, -t), punkt(w, o.a, y0 + .02, -t)], **DU)
    g.rect(w, o.a, o.b, y0 - .28, y0 - .20, .03, S, **DU)
    u = bogenfenster(g, w, c, b, y0, top - b / 2, .10, .30, 0, GL, d=-t, bank=0, k=HELL)
    k = Op(c, 2 * r, yr - r, yr + r, 'oval', n=12)
    g.sweep(S, k.contour(), [(.09, .02), (0, .0), (0, -.24)], w=w, plane='v', closed=True, base=-t, **HELL)
    scheibchen(g, w, k, -t - .23)
    giebelwand(g, w, [(o.a, o.top + .01), (o.b, o.top + .01)], y0, [u, k], -t, S, **SAND)
    passkreis(g, w, c, yr, r, 6, -t - .12, .045)
    if rot and not lmlib.GROB:
        for q in (-1, 1):
            saeule(g, w.xz(c + q * (br / 2 - .07), -.06), y0, yr + .06, .065, segs=6, rot=True, w=w)
        for h in np.linspace(y0 + .6, top - .55, 4):
            g.tube(EI, [punkt(w, c - b / 2 + .02, h, -t - .24), punkt(w, c + b / 2 - .02, h, -t - .24)], .016, 4, **NN)
    o.y0 = y0 - .22
    return o


def rose(g, w, m, y, R, n, nabe, dreh=0.0, rahmen=.42):
    """Fensterrose: gekehlter Ring, Nabe vom Halbmesser nabe * R, n Blätter; dreh in Blattbreiten (.5: zwei Blätter beiderseits des Scheitels)"""
    o = Op(m, 2 * R, y - R, y + R, 'oval', n=24)
    if lmlib.FLACH:
        g.scheibe(w, m, y, [(R + rahmen * .8, .05), (R, .06)], 14, S, **HELL)
        g.scheibe(w, m, y, [(R, .07), (0, .071)], 12, GL, **NN)
        o.flach = True
        return o
    g.sweep(S, o.contour(), [(rahmen, 0), (rahmen * .85, .09), (rahmen * .4, .08), (.06, -.10), (0, -.42)], w=w, plane='v', closed=True, **HELL)
    scheibchen(g, w, o, -.40)
    d, k = -.27, dict(ash=0, age=.30)
    r0 = R * nabe
    dreh += .5 if n % 2 else 0
    if lmlib.GROB:
        for i in range(n):
            a = 2 * math.pi * (i + .5 + dreh) / n + math.pi / 2
            g.tube(S, [punkt(w, m + r * math.cos(a), y + r * math.sin(a), d) for r in (r0, R)], .09, 4, **k)
        return o
    gr, g.grp = g.grp, 'nah'
    g.scheibe(w, m, y, [(r0, d - .05), (r0 - .04, d + .09), (r0 * .66, d + .06), (r0 * .60, d - .05)], 16, S, **k)
    rc = (R - .05) / (1 + math.sin(math.pi / n))             # Säulchen von der Nabe zum Ring, dazwischen runde Blattköpfe
    b = rc * math.sin(math.pi / n)
    for i in range(n):
        a = 2 * math.pi * (i + .5 + dreh) / n + math.pi / 2
        e = (math.cos(a), math.sin(a))
        g.tube(S, [punkt(w, m + e[0] * r, y + e[1] * r, d) for r in (r0 - .05, rc * .97)], .062, 4, **k)
        a = 2 * math.pi * (i + dreh) / n + math.pi / 2
        f = 90 + 180 / n
        bogenstab(g, w, m + rc * math.cos(a), y + rc * math.sin(a), b, d, .085, 6, math.degrees(a) - f, math.degrees(a) + f)
    g.grp = gr
    return o


def rosenfeld(g, w, m, y, R, n, nabe, dienst, bogen, yk, y0, ysims, fenster, zwickel, dreh=0.0):
    """Lichtwand der drei Straßen- und Westgiebel: helles Feld in einer Bogenblende auf roten Diensten, darin Rose, Eckkreise und Fensterreihe.
    dienst Achse der Dienste, bogen Außenhalbmesser des Bogens, yk Kämpfer, y0 Fuß, fenster (Anzahl, Abstand, Breite, Bank, Scheitel), zwickel (Abstand, Höhe, Halbmesser)"""
    t = .16
    v = W_(w.xz(0, -t if not lmlib.FLACH else 0), w.xz(w.L, -t if not lmlib.FLACH else 0))
    z, a, b, ya, yb = fenster
    r = rose(g, v, m, y, R, n, nabe, dreh, min(.42, dienst - .05 - R))
    F = reihe(g, v, [m + (i - (z - 1) / 2) * a for i in range(z)], b, ya, yb, glas='GlasMilch', tief=.26)
    if lmlib.FLACH:
        return [r] + F
    h = dienst + .10
    B = Op(m, 2 * h, y0, yk, 'arch', n=14)
    Z = [Op(m + q * zwickel[0], 2 * zwickel[2], zwickel[1] - zwickel[2], zwickel[1] + zwickel[2], 'oval', n=8) for q in (-1, 1)]
    for o in Z:
        g.sweep(S, o.contour(), [(.10, 0), (.05, .05), (0, 0), (0, -.14)], w=v, plane='v', closed=True, **HELL)
        scheibchen(g, v, o, -.12)
    V, u = B.contour(w.ds), bogen - h
    g.sweep(S, V, [(0, 0), (0, -t)], w=w, plane='v', **SAND)
    V = [p for p in V if p[1] >= yk - 1e-6]
    g.sweep(S, V, [(u, 0), (u - .05, .20), (u * .60, .17), (u * .55, .06)], w=w, plane='v', caps=True, **DU)
    g.sweep(S, V, [(u * .55, .06), (.05, .05), (0, 0)], w=w, plane='v', **HELL)
    giebelwand(g, v, [(B.a - .01, B.top + .01), (B.b + .01, B.top + .01)], y0, [r] + F + Z, 0, S, **HELL)
    sims(g, [v.xz(B.a), v.xz(B.b)], ysims - .16, ysims + .16, .22)
    block(g, w, B.a - .05, B.b + .05, y0 - .42, y0, -t, .10, S, **DU)
    for q in (-1, 1):
        s = m + q * dienst
        if not lmlib.GROB:
            saeule(g, w.xz(s, .02), y0, yk - .30, .12, segs=6, rot=True, w=w)
        block(g, w, *sorted((s - q * .24, m + q * (bogen + .08))), yk - .32, yk, -.14, .26, S, **DU)
    return [B]


def steigbogen(g, w, m, half, yt, st, n, unten, b=.60):
    """treppenförmig steigende Bögen unter der Giebelschräge: yt Giebelspitze, st Neigung (Tangens)"""
    if lmlib.GROB:
        return
    gr, g.grp = g.grp, 'nah'
    t = (half - unten) / n
    for q in (-1, 1):
        for i in range(n):
            a = .30 + i * t
            y = yt - st * (a + t) - .16
            s = sorted((m + q * a, m + q * (a + t)))
            c = sum(s) / 2
            V = [(c + b / 2 * math.cos(f), y - .28 + b / 2 * math.sin(f)) for f in np.linspace(math.pi, 0, 5)]
            e = c + q * b / 2                                # der untere Schenkel läuft auf einem Kragstein aus
            V = sorted(V) + [(e, y - .62)] if q > 0 else [(e, y - .62)] + sorted(V)
            g.sweep(S, V, [(.15, 0), (.13, .10), (0, .10), (0, 0)], w=w, plane='v', caps=True, ash=0, age=.62)
    g.grp = gr


def tabernakel(g, c, y0, y1, a=.62, scheiben=True, k=DU):
    """Eckaufsatz der Giebel: Würfel mit Rundscheiben, Gesims, offenes Häuschen, Pyramide mit Knopf"""
    h = y1 - y0
    P = quadrat(c[0], c[1], a)
    waende(g, P, y0, y0 + h * .40, **dict(SAND, age=.66))
    if lmlib.FLACH:
        dach_ring(g, S, [(quadrat(c[0], c[1], a * 1.05), y0 + h * .40), ([c], y1)], **k)
        return
    if scheiben and not lmlib.GROB:
        for w in seiten(P):
            g.scheibe(w, w.L / 2, y0 + h * .20, [(.28, .06), (0, .02)], 6, S, **k)
    sims(g, P, y0 + h * .38, y0 + h * .47, .13, closed=True)
    e = a * .72
    if lmlib.GROB:
        waende(g, quadrat(c[0], c[1], e), y0 + h * .44, y0 + h * .70, mat=S, **k)
    else:
        waende(g, quadrat(c[0], c[1], e * .55), y0 + h * .44, y0 + h * .70, mat='LadenBraun', ash=0, age=1)
        for x in (-1, 1):
            for z in (-1, 1):
                saeule(g, (c[0] + x * e * .82, c[1] + z * e * .82), y0 + h * .44, y0 + h * .68, .10, k=DU, segs=6)
        for w in seiten(quadrat(c[0], c[1], e)):
            o = Op(w.L / 2, w.L * .60, y0 + h * .58, y0 + h * .60, 'arch', n=4)
            g.panel(w, 0, w.L, y0 + h * .60, y0 + h * .72, [o], 0, S, **k)
    g.sweep(S, quadrat(c[0], c[1], e), [(0, y0 + h * .70), (.12, y0 + h * .73), (.12, y0 + h * .76), (0, y0 + h * .78)], closed=True, **k)
    dach_ring(g, S, [(quadrat(c[0], c[1], e * 1.02), y0 + h * .765), (quadrat(c[0], c[1], .07), y0 + h * .96)], **k)
    g.lathe(S, c, [(.05, y0 + h * .93), (.13, y0 + h * .97), (0, y1)], 5, **k)


def steinkreuz(g, w, m, y0, y1, d=0.0, arm=None):
    """Giebelkreuz mit verbreiterten Armen auf kurzem Sockel"""
    h = y1 - y0
    arm = arm or h * .27
    c = w.xz(m, d)
    g.lathe(S, c, [(h * .17, y0 - .25), (h * .16, y0 + h * .16), (h * .09, y0 + h * .24), (h * .06, y0 + h * .34)], 6, **DU)
    ya, t = y0 + h * .68, h * .055
    g.box(w, m - t, m + t, y0 + h * .25, y1, d - .10, d + .10, S, faces='flrkt', **DU)
    g.box(w, m - arm, m + arm, ya - t, ya + t, d - .098, d + .098, S, faces='flrkbt', **DU)
    if lmlib.GROB:
        return
    for s, y in ((m, y1 - t), (m - arm + t, ya), (m + arm - t, ya)):
        g.scheibe(w, s, y, [(t * 1.9, d - .09), (t * 1.9, d + .11), (0, d + .13)], 8, S, **DU)


def giebelabdeckung(g, w, m, half, yt, st, breite=.42, vor=.16, hinten=.55, ruecken=True):
    P = [(m - half, yt - st * half), (m, yt), (m + half, yt - st * half)]
    giebelkante(g, w, P, breite, vor, hinten, S, age=.97)
    if ruecken and not lmlib.FLACH:
        n = -w.n[0]
        for q in (-1, 1):
            fuge(g, S, [punkt(w, s, y, -hinten + .02) for s, y in ((m, yt), (m + q * half, yt - st * half), (m + q * half, yt - st * half - 1.6), (m, yt - 1.6))], (n[0], 0, n[1]), **DU)


def knopfspitze(g, c, y, h=.95, r=.17):
    """Blei- oder Steinspitze mit Kugel auf Kegel- und Zeltdächern"""
    k = dict(ash=0, age=.75)
    if lmlib.GROB:
        fernprofil(g, KU, c, [(r * .8, y - .15), (r * .3, y + h * .6), (r, y + h * .8), (0, y + h)], 5, **k)
        return
    g.lathe(KU, c, [(r * 1.3, y - .25), (r * .45, y + h * .2), (r * .33, y + h * .58), (r * 1.05, y + h * .78), (0, y + h)], 6, **k)


def gauben(g, x, y, z, q, b=.62, h=1.05):
    """dreieckige Dachluke auf der Süd- (q = 1) oder Nordfläche (q = -1): Fuß (x, y, z)"""
    w = W_((x - b * q, z), (x + b * q, z))
    n = 1.45
    if lmlib.GROB > .2:
        return
    V = [(0, y), (2 * b, y), (b, y + h)]
    flaeche(g, w, V, 0, 'LadenBraun', ash=0, age=.8)
    t = h / n + .12
    for e in (0, 1):
        g.dach(B, [punkt(w, b + (2 * e - 1) * (b + .12), y - .08, .10), punkt(w, b, y + h + .08, .10), punkt(w, b, y + h + .08, -t), punkt(w, b + (2 * e - 1) * (b + .12), y - .08, .02)], **BK)
    if not lmlib.GROB:
        g.sweep(S, [(-.10, y - .02), (b, y + h + .04), (2 * b + .10, y - .02)], [(.09, .0), (.09, .14), (-.03, .14), (-.03, 0)], w=w, plane='v', caps=True, **DU)
        g.lathe(S, w.xz(b, .05), [(.05, y + h), (.03, y + h + .25), (.09, y + h + .36), (0, y + h + .46)], 5, **DU)


def speier(g, c, a, y, l=1.1, r0=0.0):
    if lmlib.GROB > .2:
        return
    o = np.array([math.cos(math.radians(a)), math.sin(math.radians(a))])
    P = lambda r, h: (c[0] + o[0] * (r0 + r), y + h, c[1] + o[1] * (r0 + r))
    g.tube(S, [P(-.25, -.05), P(.55 * l, .02), P(.90 * l, .12), P(1.08 * l, .0)], [q * min(1, l) for q in (.17, .13, .14, .002)], 4 if not lmlib.GROB else 4, **DU)


def giebelhelm(g, c, a, yf, yg, ringe, mat, k, grat=None, r=.09, haken=True, gk=None):
    """achtseitiger Helm hinter acht Giebeln: a Innenhalbmesser der Giebelwände, yf Kehlfuß, yg Giebelspitze, ringe [(Eckhalbmesser, y)], Grate über den Giebelspitzen"""
    e = 1 / math.cos(math.pi / 8)
    G = acht(c, ringe[0][0], True)
    V = acht(c, a, True)
    gk = gk or k
    for i in range(8):
        t = math.radians(90 - 45 * i - 22.5)
        f = (c[0] + (a * e - .05) * math.cos(t), yf, c[1] + (a * e - .05) * math.sin(t))
        p, q = ((G[j % 8][0], ringe[0][1], G[j % 8][1]) for j in (i, i + 1))
        g.dach(mat, [f, q, p], **k)
        for j, s in ((i, p), ((i + 1) % 8, q)):              # Satteldächlein vom Giebel zum Grat
            g.dach(mat, [f, (V[j][0], yg, V[j][1]), s], **gk)
    dach_ring(g, mat, [(acht(c, r_, True), y) for r_, y in ringe], **k)
    if grat and not lmlib.GROB:
        for i in range(8):
            g.tube(grat, [(V[i][0], yg + .02, V[i][1])] + [(acht(c, r_, True)[i][0], y + .03, acht(c, r_, True)[i][1]) for r_, y in ringe], r, 3, **k)
    if grat and haken and lmlib.GROB == 0:
        L = [(math.hypot(1, 1) * 0 + R_, y) for R_, y in ringe]
        for i in range(8):
            t = math.radians(90 - 45 * i)
            hakenziegel(g, [(c[0] + R_ * math.cos(t), y, c[1] + R_ * math.sin(t)) for R_, y in L], (math.cos(t), math.sin(t)), grat, k)


def hakenziegel(g, L, o, mat='BiberGarnison', k=None, teil=.52):
    """aufgebogene Gratziegel längs des Linienzugs L, o = Richtung, in die der Grat weist"""
    if lmlib.GROB:
        return
    k = k or BK
    gr, g.grp = g.grp, 'nah'
    for A_, B_ in zip(L[:-1], L[1:]):
        A_, B_ = np.array(A_, float), np.array(B_, float)
        l = np.linalg.norm(B_ - A_)
        n = max(1, int(round(l / teil)))
        for j in range(n):
            p = A_ + (B_ - A_) * (j + .5) / n
            P = lambda u, h, s: (p[0] + o[0] * u - o[1] * s, p[1] + h, p[2] + o[1] * u + o[0] * s)
            for s in (-1, 1):
                fuge(g, mat, [P(.03, -.09, s * .045), P(.21, .05, 0), P(.0, .13, s * .045)], (-o[1] * s, .1, o[0] * s), **k)
    g.grp = gr


def goldkreuz(g, c, y0, y1, r=.03, fahne=False, stern=False):
    """vergoldete Spitze: Stange mit Kugelchen, dazu Wetterfahne, Rosette oder Kreuz"""
    if lmlib.FLACH:
        fernprofil(g, 'Gold', c, [(r * 1.6, y0), (r, y1)], 4, **GA)
        return
    g.tube('Gold', [(c[0], y0, c[1]), (c[0], y1, c[1])], r, 5, **GA)
    h = y1 - y0
    if fahne:
        w = W_((c[0] - 2, c[1]), (c[0] + 2, c[1]))
        for d, s in ((.012, 1), (-.012, -1)):
            n = w.n[0] * s
            g.poly('Gold', [punkt(w, *p, d) for p in ((1.70, y0 + h * .66), (1.45, y0 + h * .72), (1.70, y0 + h * .78), (2.0, y0 + h * .82), (2.62, y0 + h * .86), (2.45, y0 + h * .72), (2.62, y0 + h * .58), (2.0, y0 + h * .62))], n=(n[0], 0, n[1]), **GA)
        return
    perle(g, c, y0 + h * .22, r * 2.8)
    m = y0 + h * (.66 if stern else .62)
    w = W_((c[0] - 2, c[1]), (c[0] + 2, c[1]))
    R = h * (.24 if stern else .20)
    reif(g, w, 2, m, R * .70, 0, r * .9, 'Gold', 10, seg=3, **GA)
    if stern:
        for i in range(6):
            t = math.radians(60 * i)
            perle(g, w.xz(2 + R * math.cos(t), 0), m + R * math.sin(t), r * 2.4)
    else:
        g.tube('Gold', [punkt(w, 2 - R * 1.55, m, 0), punkt(w, 2 + R * 1.55, m, 0)], r * 1.1, 5, **GA)
        for s, y in ((-1.55, 0), (1.55, 0), (0, 1.75)):
            for u, v in ((.0, .18), (.16, -.08), (-.16, -.08)):
                perle(g, w.xz(2 + R * (s + (u if y else math.copysign(v, s))), 0), m + R * (y + (v if y else u)), r * 2.0)


def portal(g, w, m, b, ys, y0, stufen=2, tuer=True, zier=True, saeulen=True, tief=.40, d=0.0, giebel=None, scheibe_=True, bogen_=None):
    """Rundbogenportal mit abgetrepptem Gewände, roten Säulen und Kämpfergesims; b lichte Breite, ys Kämpfer, y0 Schwelle.
    giebel = (halbe Breite, Fußhöhe, Spitze). Liefert die Öffnung für die Wand"""
    t = .27
    aussen = b + 2 * t * stufen
    o = Op(m, aussen, y0, ys, 'arch', n=10)
    if lmlib.FLACH:
        s = Op(m, b, y0, ys, 'arch', n=6)
        g.between(w, s.ss(), s.lo(s.ss()), s.hi(s.ss()), d + .06, 'TuerBraun', ash=0, age=.7)
        o.flach = True
        return o
    pr = [(0, 0)]
    for i in range(stufen):
        pr += [(-t * i, -tief * .5 * (i + 1)), (-t * (i + 1), -tief * .5 * (i + 1))]
    T_ = -tief * .5 * stufen - .18
    pr += [(-t * stufen, T_)]
    g.sweep(S, o.contour(w.ds), pr, w=w, plane='v', base=d, **SAND)
    bogensaum(g, w, o, .20, .08, d, HELL)
    i_ = Op(m, b, y0, ys, 'arch', n=12)
    s = i_.ss()
    if tuer:
        g.box(w, i_.a, i_.b, ys - .22, ys - .02, d + T_ - .02, d + T_ + .10, S, **HELL)
        g.between(w, s, np.full_like(s, ys - .03), i_.hi(s), d + T_, 'LadenBraun', ash=0, age=.9)
        g.rect(w, i_.a, i_.b, y0, ys - .2, d + T_, 'TuerBraun', ash=0, age=.75)
        if not lmlib.GROB:
            gr, g.grp = g.grp, 'nah'
            g.box(w, m - .03, m + .03, y0, ys - .2, d + T_, d + T_ + .05, 'TuerBraun', faces='flr', ash=0, age=1)
            for q in (-1, 1):
                for u, v in ((.12, .44), (.54, .90)):
                    h = ys - .2 - y0
                    g.box(w, *sorted((m + q * .10, m + q * (b / 2 - .10))), y0 + h * u, y0 + h * v, d + T_, d + T_ + .03, 'TuerBraun', faces='flrtb', ash=0, age=.45)
            for a in np.linspace(30, 150, 5):                # Gitterwerk im Bogenfeld
                a = math.radians(a)
                g.tube(EI, [punkt(w, m + r * math.cos(a), ys + r * math.sin(a), d + T_ + .04) for r in (.1, b / 2 - .03)], .018, 4, **NN)
            reif(g, w, m, ys, b * .28, d + T_ + .04, .018, EI, 8, 0, 180, 4, **NN)
            g.grp = gr
    if saeulen and not lmlib.GROB:
        for q in (-1, 1):
            for i in range(stufen):
                saeule(g, w.xz(m + q * (aussen / 2 - t * i - t * .42), d - tief * .5 * i - .02), y0 + .30, ys - .16, .085, segs=7, rot=True, w=w)
        L = [(o.a - .16, d)] + [(o.a - x, d + e) for x, e in pr]
        for q in (L, [(2 * m - s_, e) for s_, e in L[::-1]]):
            g.sweep(S, q, [(0, ys - .20), (.05, ys - .12), (.09, ys - .08), (.09, ys + .02), (0, ys + .05)], w=w, **DU)
            g.sweep(S, q, [(.07, y0), (.07, y0 + .24), (0, y0 + .32)], w=w, **SAND)
    if zier and not lmlib.GROB:                              # Blattfries in der Bogenlaibung
        gr, g.grp = g.grp, 'nah'
        n = int((aussen / 2 - t * .5) * math.pi / .38)
        for i in range(n):
            a = math.pi * (i + .5) / n
            r = aussen / 2 - t * .55
            g.scheibe(w, m + r * math.cos(a), ys + r * math.sin(a), [(.14, d - tief * .5), (0, d - tief * .5 + .07)], 4, S, **HELL)
        g.grp = gr
    return o


def kreuzdach(g, c, a, y0, yf, yg, k=DU, mat=S, blume=True):
    """Würfel mit vier Giebeln und gekreuzten Satteldächern"""
    Q = quadrat(c[0], c[1], a)
    for w in seiten(Q):
        giebelwand(g, w, [(0, yf), (a, yg), (2 * a, yf)], y0, (), 0, S, **k)
        if not lmlib.GROB:
            g.scheibe(w, a, yf + (yg - yf) * .33, [(a * .26, .05), (0, .02)], 6, S, **k) if a > .6 else None
            kante(g, w, [(-.04, yf - .03), (a, yg), (2 * a + .04, yf - .03)], .12, .07, .05, S, age=.98)
    m = (c[0], yg, c[1])
    for i in range(4):
        p, q = Q[i], Q[(i + 1) % 4]
        s = ((p[0] + q[0]) / 2, yg, (p[1] + q[1]) / 2)
        g.dach(mat, [(p[0], yf, p[1]), s, m], **k)
        g.dach(mat, [(q[0], yf, q[1]), m, s], **k)
    if blume:
        g.lathe(S, c, [(.11, yg - .12), (.09, yg + .22), (.17, yg + .34), (.13, yg + .50), (0, yg + .60)], 6, **k)


def laterne(g, c, a, y0, ys, b, yf, yg, r, wand=.34, k=SAND, mat=S, sockel_=.0, saum=True, rot=True, vor=.10):
    """offenes achteckiges Geschoss: je Seite ein Rundbogen (Breite b, Kämpfer ys) unter einem Giebel (Fuß yf, Spitze yg), starke rote Säulen an den Kanten"""
    P = acht(c, a)
    o_ = lambda w: Op(w.L / 2, b, y0, ys, 'arch', n=10)
    for w in seiten(P):
        o = o_(w)
        m = w.L / 2
        F = [(0, yf), (m, yg), (w.L, yf)]
        if lmlib.FLACH:
            s = o.ss()
            giebelwand(g, w, F, y0, (), 0, mat, **k)
            g.between(w, s, o.lo(s), o.hi(s), .04, 'TuerDunkel', **NN)
            continue
        s = np.array(sorted(set(o.ss(w.ds)) | {0, m, w.L}))
        giebelwand(g, w, F, ys, [Op(m, b, ys, ys, 'arch', n=10)], 0, mat, **k)
        g.sweep(mat, [p for p in o.contour(w.ds) if p[1] >= ys - 1e-6], [(0, 0), (0, -wand)], w=w, plane='v', **k)
        if saum:
            bogensaum(g, w, o, .20, .07, 0, k)
            kante(g, w, F, .16, .12, .10, S, age=.97)
    if lmlib.FLACH:
        return
    I = acht(c, a - wand)
    for i in range(8):                                       # Rückseite der Bögen und Decke
        w = W_(I[(i + 1) % 8], I[i])
        g.panel(w, 0, w.L, ys - .02, yf, [Op(w.L / 2, b, ys - .02, ys, 'arch', n=10)], 0, mat, **dict(k, age=.8))
    g.poly(mat, [(x, yf - .02, z) for x, z in I], n=(0, -1, 0), **dict(ash=0, age=1))
    e = 1 / math.cos(math.pi / 8)
    for i in range(8):
        t = math.radians(22.5 + 45 * i)
        p = (c[0] + (a * e - wand * .62) * math.cos(t), c[1] + (a * e - wand * .62) * math.sin(t))
        u = (P[0][0] - P[7][0], 0)
        K = [(p[0] + r * 1.6 * math.cos(t + f), p[1] + r * 1.6 * math.sin(t + f)) for f in np.radians([45, 135, 225, 315])]
        K = K if (K[1][0] - K[0][0]) * (K[2][1] - K[1][1]) - (K[1][1] - K[0][1]) * (K[2][0] - K[1][0]) < 0 else K[::-1]
        waende(g, K, y0, y0 + sockel_ + .02, **k)
        g.poly(mat, [(x, y0 + sockel_ + .02, z) for x, z in K], n=(0, 1, 0), **k)
        saeule(g, p, y0 + sockel_, ys - .16, r, k=k, segs=8, rot=rot)
        g.sweep(mat, K, [(-.05, ys - .16), (.04, ys - .12), (.04, ys), (0, ys + .01)], closed=True, **k)
        g.poly(mat, [(x, ys - .16, z) for x, z in K], n=(0, -1, 0), **k)
        g.poly(mat, [(x, ys, z) for x, z in K], n=(0, 1, 0), **k)


# ---------------------------------------------------------------- Hauptturm
def tplan(a, r, b0, b1):
    return plan_(a, r, b0, b1, C)


TSTUFEN = [(UK, 4.05, 4.60, 5.55, 3.34, 5.32), (6.0, 8.90, 4.60, 5.30, 3.34, 4.98), (9.35, 14.45, 4.50, 5.16, 3.46, 4.98), (15.20, 19.40, 4.50, 5.06, 3.56, 4.86)]
TA, TR_, TB = 4.18, 4.50, 2.58                               # oberer Schaft: Feld, Ecke, innere Eckkante


def tkanten(P):
    """vorspringende Teile eines Turmgrundrisses als offene Züge (Ecke mit zwei Pfeilern)"""
    return [[P[(7 * j + e) % 28] for e in (4, 5, 6, 7, 8, 9, 10)] for j in range(4)]


def turm(g):
    U = [tplan(*s[2:]) for s in TSTUFEN]
    kern = (3, 10, 17, 24)                                   # Wandfelder zwischen den Pfeilern
    for i, (y0, y1, *_) in enumerate(TSTUFEN):
        waende(g, U[i], y0, y1, kern, **(A if i < 3 else AT))
    platten(g, U[0], 4.05, U[1], 6.0, 5, ohne=kern)
    if not lmlib.FLACH:
        for K in tkanten(U[0]):
            g.sweep(S, K, [(0, 3.88), (.09, 3.95), (.09, 4.06), (0, 4.10)], caps=True, **DU)
    sockel_zug = U[0]
    g.sweep(S, sockel_zug, [(.16, UK), (.16, .66), (0, .84)], closed=True, **dict(DU, age=.74))
    # umlaufende Gesimse
    sims(g, U[1], 8.80, 9.36, .22, closed=True)
    sims(g, U[2], 14.40, 15.22, .34, closed=True)
    sims(g, U[3], 19.34, 19.74, .22, closed=True)
    if not lmlib.FLACH:
        for K in tkanten(U[3]):                              # Pfeilerabsatz
            g.sweep(S, K, [(0, 18.14), (.10, 18.22), (.10, 18.36), (0, 18.86)], caps=True, **DU)
    Q5 = quadrat(TX, TZ, 4.86)
    sims(g, Q5, 20.62, 21.12, .30, closed=True)
    Q6 = quadrat(TX, TZ, TR_)
    platten(g, Q5, 21.12, Q6, 22.02, 3, **dict(ash=1.0, age=.80))
    for i, w in enumerate(seiten(quadrat(TX, TZ, 4.60))):
        turmfuss(g, w, i)
    for i, w in enumerate(seiten(quadrat(TX, TZ, 4.50))):
        turmmitte(g, w, i)
    for i, w in enumerate(seiten(Q5)):
        m = w.L / 2
        O = blenden(g, w, m - 3.02, m + 3.02, 7, 19.80, 20.52, .16, 0, .075, .34)
        O += [o for q in (-1, 1) for o in blenden(g, w, m + q * 4.12 - .42, m + q * 4.12 + .42, 1, 19.80, 20.50, .14, 0, .07, .30)]
        g.panel(w, 0, w.L, 19.60, 20.80, O, 0, S, **AT)
    for x in (-1, 1):
        for z in (-1, 1):
            kreuzdach(g, (TX + x * 4.14, TZ + z * 4.14), .74, 21.0, 21.36, 22.24)
    P = tplan(TA, TR_, TB, TR_)
    waende(g, P, 21.9, 39.2, kern, T, **TK)
    for i, w in enumerate(seiten(quadrat(TX, TZ, TA))):
        glockenfeld(g, w, i)
    turmhalle(g)
    turmkrone(g)


def turmfuss(g, w, i):
    """Erdgeschoss: offene Bogenhalle nach Norden und Osten, darüber Blendarkade; Süden und Westen verdeckt"""
    m, b = w.L / 2, 3.36
    a, e = m - b, m + b
    if i in (0, 3):
        g.rect(w, a, e, UK, 9.4, 0, S, **A)
        if i == 0:
            return
    else:
        o = portal(g, w, m, 4.72, 3.25, .30, stufen=3, tuer=False, tief=.50)
        g.panel(w, a, e, UK, 7.0, [o], 0, S, **A)
        if not lmlib.FLACH:
            for q in (-1, 1):
                g.scheibe(w, m + q * 2.80, 6.34, [(.42, 0), (.40, .07), (.31, .08), (.27, .02), (.16, .03), (0, .08)], 14, S, **HELL)
    if i != 3:
        O = blenden(g, w, m - 3.05, m + 3.05, 7, 7.42, 8.52, .16, 0, .075, .34, k=A)
        g.panel(w, a, e, 7.0, 9.4, O, 0, S, **A)
    if not lmlib.FLACH:
        g.sweep(S, [(a, 0), (e, 0)], [(0, 6.80), (.11, 6.88), (.11, 6.98), (0, 7.14)], w=w, **DU)


def turmhalle(g):
    """Vorfahrt unter dem Turm: Kasten mit zwei Bogenöffnungen, dahinter die Kirchentüren"""
    if lmlib.FLACH:
        return
    a, y0, y1 = 3.66, .30, 6.3
    k = dict(ash=1.0, age=.72)
    c = quadrat(TX, TZ, a)
    for i in range(4):
        w = W_(c[(i + 1) % 4], c[i])
        if i in (1, 2):
            g.panel(w, 0, w.L, y0, y1, [Op(w.L / 2, 4.72, y0, 3.25, 'arch', n=16)], 0, S, **k)
            continue
        m = w.L / 2
        o = Op(m, 2.0, y0, 3.2, 'arch', n=12)
        g.panel(w, 0, w.L, y0, y1, [o], 0, S, **k)
        g.sweep(S, o.contour(), [(.18, 0), (.14, .06), (0, .06), (0, -.30)], w=w, plane='v', **k)
        s = o.ss()
        g.between(w, s, np.full_like(s, 3.05), o.hi(s), -.28, 'LadenBraun', ash=0, age=.9)
        g.rect(w, o.a, o.b, y0, 3.05, -.28, 'TuerBraun', ash=0, age=.8)
    g.poly(S, [(x, y1, z) for x, z in c], n=(0, -1, 0), **dict(ash=0, age=.85))
    F = quadrat(TX, TZ, 4.60)
    g.poly('StufenSand', [(x, y0, z) for x, z in F], n=(0, 1, 0), ash=0, age=.5)
    for i, w in enumerate(seiten(F)):
        if i in (1, 2):
            for j, (y, d) in enumerate(((.30, .35), (.14, .75))):
                g.box(w, w.L / 2 - 2.9, w.L / 2 + 2.9, UK, y, -.9, d, 'StufenSand', faces='flrt', ash=0, age=.45)


def turmmitte(g, w, i):
    """Wappengeschoss und Glockenstuhlgeschoss zwischen den Eckpfeilern"""
    m, b = w.L / 2, 3.60
    a, e = m - b, m + b
    if i in (0, 2) or lmlib.FLACH:
        g.rect(w, a, e, 9.2, 14.6, 0, S, **A)
    if i == 2:
        wappen(g, w, m)
    elif i and not lmlib.FLACH:
        O = reihe(g, w, [m - .98, m, m + .98], .58, 10.22, 11.42, rand=False)
        g.panel(w, a, e, 9.2, 14.6, O, 0, S, **A)
    if i:
        fries(g, w, m - 3.30, m + 3.30, 13.0, 13.68, .13, .82)
        zahn(g, w, a, e, 14.02, .26, .52, .15)
    O = reihe(g, w, [m - .96, m, m + .96], .66, 15.60, 17.30, rand=False, glas='LadenBraun')
    g.panel(w, a, e, 15.0, 19.7, O, 0, S, **AT)
    fries(g, w, m - 3.36, m + 3.36, 18.30, 19.04, .13, 1.10)
    if not lmlib.GROB:
        for q in (-1, 1):                                    # seitliche Lisenen des Wandfelds
            g.box(w, *sorted((m + q * 3.30, m + q * 3.58)), 9.3, 13.7, 0, .13, S, faces='flrt', **A)


def wappen(g, w, m):
    """Reliefplatte über der Straßenseite: drei Bögen auf roten Säulchen unter einem Ziegeldächlein; das Wappen nur im Umriss"""
    if lmlib.FLACH:
        g.box(w, m - 1.45, m + 1.45, 10.0, 12.2, 0, .3, S, faces='flrt', **SAND)
        return
    block(g, w, m - 1.50, m + 1.50, 9.86, 10.06, 0, .42, S, **DU)
    if not lmlib.GROB:
        zahn(g, w, m - 1.3, m + 1.3, 9.62, .20, .30, .26)
    O = [Op(m + q * .80, .60, 10.10, 11.52, 'arch', n=10) for q in (-1, 0, 1)]
    g.panel(w, m - 1.36, m + 1.36, 10.06, 11.98, O, .30, S, **HELL)
    for o in O:
        feld(g, w, o, .24, S, d=.30, **HELL)
    g.box(w, m - 1.36, m + 1.36, 10.06, 11.98, 0, .30, S, faces='lr', **HELL)
    for q in (-1.24, -.40, .40, 1.24):
        saeule(g, w.xz(m + q, .33), 10.08, 11.50, .075, segs=6, rot=True, w=w)
    if not lmlib.GROB:
        gr, g.grp = g.grp, 'nah'
        g.scheibe(w, m, 10.95, [(.36, .06), (.33, .22), (0, .26)], 8, S, **HELL)
        g.lathe(S, w.xz(m, .20), [(.26, 11.28), (.30, 11.42), (.16, 11.60), (0, 11.72)], 8, **HELL)
        for q in (-1, 1):                                    # Schildhalter
            g.tube(S, [punkt(w, m + q * s, y, .20) for s, y in ((.96, 10.14), (.92, 10.50), (.80, 10.90), (.72, 11.20), (.60, 11.36))], [.10, .13, .16, .12, .10], 6, **HELL)
            g.tube(S, [punkt(w, m + q * s, y, .28) for s, y in ((.78, 11.02), (.56, 11.0), (.38, 11.10))], .055, 5, **HELL)
        g.grp = gr
    P = lambda s, y, d: punkt(w, m + s, y, d)
    for q in (-1, 1):
        g.dach(B, [P(q * 1.70, 11.92, .62), P(q * 1.70, 11.92, 0), P(q * 1.15, 12.52, .0)], **dict(BK, age=.75))
    g.dach(B, [P(-1.70, 11.92, .62), P(1.70, 11.92, .62), P(1.15, 12.52, 0), P(-1.15, 12.52, 0)], **dict(BK, age=.75))
    g.poly(S, [P(-1.70, 11.92, .62), P(1.70, 11.92, .62), P(1.70, 11.92, 0), P(-1.70, 11.92, 0)], n=(0, -1, 0), **DU)


def glockenfeld(g, w, i):
    """oberer Turmschaft: zwei Drillingsfenster übereinander, dazwischen der Balkon"""
    m, b = w.L / 2, TB + .02
    a, e = m - b, m + b
    if lmlib.FLACH:
        g.rect(w, a, e, 21.8, 39.2, 0, T, **TK)
        for x, y0, y1 in ((-1.38, 22.95, 27.0), (0, 22.95, 27.2), (1.38, 22.95, 27.0), (-1.30, 30.2, 34.5), (0, 30.7, 35.8), (1.30, 30.2, 34.5)):
            g.rect(w, m + x - .46, m + x + .46, y0, y1, .05, 'TuerDunkel', **NN)
        g.box(w, m - 2.6, m + 2.6, 28.1, 29.65, 0, 1.15, S, faces='flrtb', **DU)
        g.box(w, m - 1.6, m + 1.6, 39.2, 42.9, 0, .45, S, faces='flrt', **SAND)
        g.scheibe(w, m, 40.34, [(1.30, .48), (0, .481)], 12, 'Zifferblatt', **NN)
        return
    # unteres Drilling
    O = []
    for q, y1 in ((-1, 27.12), (0, 27.38), (1, 27.12)):
        o = Op(m + q * 1.38, .96, 22.95, y1 - .48, 'arch', n=7)
        O.append(o)
        g.sweep(S, o.contour(w.ds), [(.10, .0), (.05, .06), (0, -.42)], w=w, plane='v', **SAND)
        scheibchen(g, w, o, -.40, 'TuerDunkel')
        laden(g, w, o, .44)
        g.rect(w, o.a, o.b, 22.75, 22.95, .05, S, **DU)
    for q in (-1.5, -.5, .5, 1.5):
        c = w.xz(m + q * 1.38, .06)
        saeule(g, c, 22.75, 26.66, .15, segs=8, rot=True)
        if not lmlib.GROB:
            g.lathe(S, c, [(.15, 24.58), (.22, 24.72), (.15, 24.86)], 6, **SAND)
            block(g, w, m + q * 1.38 - .20, m + q * 1.38 + .20, 22.05, 22.75, 0, .22, S, **SAND)
    g.panel(w, a, e, 21.8, 28.6, O, 0, S, **AT)
    # Balkon auf Kragsteinen
    ba, be, bt = m - TB + .03, m + TB - .03, 1.22
    for s in (-2.2, -.75, .75, 2.2):
        if not lmlib.GROB:
            block(g, w, m + s - .16, m + s + .16, 27.55, 28.12, 0, .55, S, **SAND)
            block(g, w, m + s - .16, m + s + .16, 27.82, 28.12, .55, 1.02, S, **SAND)
    block(g, w, ba, be, 28.12, 28.46, -.02, bt + .08, S, **DU)
    v = W_(w.xz(ba, bt - .20), w.xz(ba, bt), w.xz(be, bt), w.xz(be, bt - .20))
    Z = [(ba, 0), (ba, bt), (be, bt), (be, 0)]
    g.sweep(S, Z, [(-.18, 28.46), (0, 28.46), (0, 29.48), (.09, 29.52), (.09, 29.66), (-.20, 29.70), (-.20, 28.46)], w=w, **SAND)
    if not lmlib.GROB:
        gr, g.grp = g.grp, 'nah'
        for s in np.linspace(m - 2.0, m + 2.0, 6):           # Kreuze in der Brüstung
            for u, h in ((.05, .26), (.22, .055)):
                g.box(w, s - u, s + u, 28.98 - h, 28.98 + h, bt, bt + .012, 'LadenBraun', faces='f', ash=0, age=1)
        g.grp = gr
    # oberes Drilling in gemeinsamer Bogenblende
    B0 = Op(m, 4.05, 29.75, 34.70, 'arch', n=14)
    t = .34
    g.sweep(S, B0.contour(w.ds), [(.25, 0), (.20, .11), (.06, .04), (0, 0), (0, -t)], w=w, plane='v', **SAND)
    O = [Op(m, .98, 30.70, 35.42, 'arch', n=7)] + [Op(m + q * 1.36, .86, 30.15, 34.28, 'arch', n=7) for q in (-1, 1)]
    R = [Op(m + q * 1.28, .58, 35.12, 35.70, 'oval', n=8) for q in (-1, 1)]
    for o in O + R:
        g.sweep(S, o.contour(w.ds), [(.08, .0), (.04, .05), (0, -.40)], w=w, plane='v', base=-t, closed=o in R, **SAND)
        scheibchen(g, w, o, -t - .38, 'TuerDunkel')
        if o not in R:
            laden(g, w, o, t + .42)
    giebelwand(g, w, [(B0.a, B0.top + .01), (B0.b, B0.top + .01)], 29.75, O + R, -t, S, **AT)
    g.dach(S, [punkt(w, B0.a, 29.72, .02), punkt(w, B0.b, 29.72, .02), punkt(w, B0.b, 29.92, -t), punkt(w, B0.a, 29.92, -t)], **DU)
    for q in (-1, 1):
        saeule(g, w.xz(m + q * .72, -t + .05), 30.15, 34.32, .14, segs=8, rot=True, w=w)
        block(g, w, m + q * 2.20 - .20, m + q * 2.20 + .16, 34.18, 34.62, 0, .26, S, **DU)
        if not lmlib.GROB:
            g.lathe(S, w.xz(m + q * .72, -t + .05), [(.14, 32.08), (.21, 32.22), (.14, 32.36)], 6, **SAND)
    g.panel(w, a, e, 28.6, 39.2, [B0], 0, S, **AT)
    fries(g, w, a, e, 38.10, 38.66, .30, 1.02)
    zahn(g, w, a, e, 38.72, .30, .52, .34)
    # Kreuzplatten der Ecken
    v = seiten(quadrat(TX, TZ, TR_))[i]
    for q in (-1, 1):
        c = v.L / 2 + q * 3.60
        g.sweep(S, Op(c, 1.28, 37.62, 39.02).contour(), [(.12, 0), (.12, .10), (0, .10), (0, .02)], w=v, plane='v', closed=True, **DU)
        if not lmlib.GROB:
            gr, g.grp = g.grp, 'nah'
            for f in (0, 90, 180, 270):
                f = math.radians(f)
                g.scheibe(v, c + .32 * math.cos(f), 38.32 + .32 * math.sin(f), [(.21, .02), (0, .09)], 6, S, **DU)
            g.scheibe(v, c, 38.32, [(.16, .03), (0, .13)], 6, S, **DU)
            g.grp = gr


def turmkrone(g):
    """Uhren, Ecktürmchen, achteckiges Glockengeschoss und Steinhelm mit Umgang"""
    Q = quadrat(TX, TZ, TR_)
    sims(g, Q, 39.06, 39.56, .36, closed=True)
    a = 4.18
    P = acht(C, a)
    for x, z, f in ((1, 1, 45), (-1, 1, 135), (-1, -1, 225), (1, -1, 315)):
        speier(g, (TX, TZ), f, 39.24, 1.5, TR_ * 1.414)
        c = (TX + x * 3.50, TZ + z * 3.50)
        dach_ring(g, S, [(quadrat(c[0], c[1], 1.10), 39.42), (quadrat(c[0], c[1], .80), 40.25)], **DU)
        waende(g, quadrat(c[0], c[1], .80), 40.2, 40.62, **DU)
        if lmlib.GROB:
            waende(g, quadrat(c[0], c[1], .55), 40.6, 42.0, **DU)
        else:
            waende(g, quadrat(c[0], c[1], .30), 40.6, 42.0, mat='LadenBraun', ash=0, age=1)
            for u in (-1, 0, 1):
                for v in (-1, 0, 1):
                    if u or v:
                        saeule(g, (c[0] + u * .62, c[1] + v * .62), 40.6, 41.94, .11, k=DU, segs=6, rot=True)
        g.poly(S, [(p, 40.62, q) for p, q in quadrat(c[0], c[1], .80)], n=(0, 1, 0), **DU)
        g.poly(S, [(p, 41.94, q) for p, q in quadrat(c[0], c[1], .82)], n=(0, -1, 0), **DU)
        g.sweep(S, quadrat(c[0], c[1], .82), [(0, 41.94), (0, 42.12), (.12, 42.24), (.12, 42.40), (0, 42.46)], closed=True, **DU)
        A8 = acht(c, .92)
        g.poly(S, [(p, 42.44, q) for p, q in quadrat(c[0], c[1], .94)], n=(0, 1, 0), **DU)
        dach_ring(g, S, [(A8, 42.44), (acht(c, .84), 43.2), (acht(c, .10), 45.85)], **DU)
        g.lathe(S, c, [(.13, 45.7), (.08, 45.95), (.21, 46.15), (0, 46.45)], 6, **DU)
    # Tafel mit Uhr
    for i, w in enumerate(seiten(quadrat(TX, TZ, TA))):
        m = w.L / 2
        if not lmlib.FLACH:
            g.box(w, m - 1.66, m + 1.66, 39.0, 42.66, -.3, .46, S, faces='flr', **dict(SAND, age=.62))
            g.sweep(S, [(m - 1.66, -.2), (m - 1.66, .46), (m + 1.66, .46), (m + 1.66, -.2)], [(0, 42.60), (.16, 42.74), (.16, 42.92), (-.30, 43.30)], w=w, **DU)
            v = W_(w.xz(0, .46), w.xz(w.L, .46))
            uhr(g, v, m, 40.36, 1.27, S, ziffern='roemisch', zeiger='Gold', zeit=(10.2, 2.0), **SAND)
            if not lmlib.GROB:
                g.sweep(S, Op(m, 2.94, 38.98, 42.40).contour(), [(.10, 0), (.10, .05), (0, .05), (0, 0)], w=v, plane='v', closed=True, **SAND)
    # Glockengeschoss
    waende(g, P, 39.3, 43.4, mat=T, **TK)
    if lmlib.FLACH:
        for w in seiten(P):
            m = w.L / 2
            giebelwand(g, w, [(0, 48.3), (m, 50.5), (w.L, 48.3)], 43.4, (), 0, T, **HK)
            g.rect(w, m - .55, m + .55, 45.1, 46.9, .05, 'TuerDunkel', **NN)
            g.scheibe(w, m, 47.9, [(.85, .05), (0, .051)], 8, 'TuerDunkel', **NN)
        g.sweep(S, P, [(0, 43.3), (.25, 43.7), (0, 45.0)], closed=True, **DU)
    else:
        sims(g, P, 43.32, 43.78, .26, closed=True)
        for i, w in enumerate(seiten(P)):
            glockenseite(g, w)
        g.poly(T, [(x, 45.1, z) for x, z in acht(C, a - .1)], n=(0, 1, 0), **HK)
        I = acht(C, a - .55)
        for i in range(8):
            w = W_(I[(i + 1) % 8], I[i])
            m = w.L / 2
            g.panel(w, 0, w.L, 45.1, 49.3, [Op(m, 1.06, 45.15, 46.62), Op(m, 1.76, 47.05, 48.81, 'oval', n=12)], 0, T, **dict(HK, age=.9))
        g.poly(T, [(x, 49.3, z) for x, z in I], n=(0, -1, 0), ash=0, age=1)
        e = a / math.cos(math.pi / 8)
        for i in range(8):
            f = 22.5 + 45 * i
            t = math.radians(f)
            for y in (47.98, 45.95):
                speier(g, C, f, y, .95, e - .05)
            for u in (-1, 1):
                q = t + u * .055
                saeule(g, (TX + (e - .10) * math.cos(q), TZ + (e - .10) * math.sin(q)), 45.2, 47.7, .13, k=DU, segs=7, rot=True)
    H = [(3.52, 50.5), (3.40, 51.8), (3.2, 53.8), (2.79, 57.5), (2.30, 60.6), (1.93, 63.2), (1.88, 63.6)]
    giebelhelm(g, C, a, 48.25, 50.5, H, T, HK, grat=T, r=.09, haken=False)
    for y, sel in ((60.75, (0, 2, 4, 6)), (56.75, (0, 2, 4, 6)), (58.8, (1, 3, 5, 7))):
        for i in sel:                                        # Luken im Helm
            r = float(np.interp(y, [q[1] for q in H], [q[0] for q in H])) * math.cos(math.pi / 8)
            t = math.radians(22.5 + 45 * i)
            o, n = (math.cos(t), math.sin(t)), (-math.sin(t), math.cos(t))
            c = (TX + o[0] * (r + .10), TZ + o[1] * (r + .10))
            w = W_((c[0] - (-o[1]) * 1, c[1] - o[0] * 1), (c[0] + (-o[1]) * 1, c[1] + o[0] * 1))
            w = w if w.n[0] @ np.array(o) > 0 else W_(w.xz(2), w.xz(0))
            if lmlib.FLACH:
                continue
            g.rect(w, .78, 1.22, y, y + .55, .0, 'TuerDunkel', **NN)
            if not lmlib.GROB:
                block(g, w, .68, .78, y - .05, y + .55, -.35, .07, T, **HK)
                block(g, w, 1.22, 1.32, y - .05, y + .55, -.35, .07, T, **HK)
                block(g, w, .64, 1.36, y + .55, y + .72, -.45, .12, T, **HK)
                block(g, w, .64, 1.36, y - .16, y - .04, -.35, .12, T, **HK)
    # Umgang
    b = 1.95
    absatz(g, T, acht(C, 1.72), 63.35, acht(C, b), 63.95, **HK)
    if not lmlib.FLACH:
        g.sweep(T, acht(C, b), [(0, 63.86), (.12, 63.94), (.12, 64.06), (0, 64.12)], closed=True, **HK)
    for w in seiten(acht(C, b)):
        m = w.L / 2
        o = Op(m, .60, 64.25, 65.15, 'arch', n=8)
        if not lmlib.FLACH:
            g.sweep(T, o.contour(), [(.10, 0), (.08, .06), (0, .05), (0, -.35)], w=w, plane='v', **HK)
            s = o.ss()
            g.between(w, s, o.lo(s), o.hi(s), -.32, 'TuerDunkel', **NN)
        giebelwand(g, w, [(0, 65.3), (m, 66.5), (w.L, 65.3)], 63.9, [o] if not lmlib.FLACH else [], 0, T, **HK)
        if not lmlib.GROB:
            kante(g, w, [(0, 65.3), (m, 66.5), (w.L, 65.3)], .12, .10, .05, T, age=.86)
            for q in (-1, 1):
                saeule(g, w.xz(m + q * .40, .04), 64.2, 65.18, .07, k=DU, segs=6, rot=True, w=w)
    if not lmlib.FLACH:
        for i in range(8):
            speier(g, C, 22.5 + 45 * i, 64.95, .62, b / math.cos(math.pi / 8) - .05)
    giebelhelm(g, C, b, 65.2, 66.5, [(1.64, 66.5), (1.37, 68.6), (.85, 72.3), (.40, 74.75)], T, HK, grat=T, r=.06, haken=False)
    g.sweep(T, acht(C, .40), [(0, 74.55), (.14, 74.75), (.14, 75.05), (.02, 75.25), (.10, 75.45), (.0, 75.62)], closed=True, **HK)
    g.lathe(KU, C, [(.36, 75.5), (.27, 75.9), (.24, 76.45)], 10, **dict(ash=0, age=.6))
    if lmlib.GROB:
        fernprofil(g, 'Gold', C, [(0, 76.4), (.60, 77.05), (.45, 77.55), (0, 77.8)], 8, **GA)
    else:
        g.lathe('Gold', C, [(.22, 76.35), (.30, 76.45), (.24, 76.55), (.46, 76.70), (.61, 76.95), (.62, 77.15), (.50, 77.42), (.24, 77.60), (.10, 77.75), (0, 77.95)], 14, **GA)
    goldkreuz(g, C, 77.7, 81.5, .055)


def glockenseite(g, w):
    """eine der acht Seiten des Glockengeschosses: Brüstung mit Säulchen, Türöffnung, darüber der Fünfpass in einer Bogenblende, Giebel"""
    m = w.L / 2
    O = blenden(g, w, m - 1.50, m + 1.50, 5, 43.84, 44.80, .18, 0, .075, .34, k=HK)
    g.panel(w, 0, w.L, 43.4, 45.0, O, 0, T, **HK)
    g.sweep(S, [(0, 0), (w.L, 0)], [(0, 44.86), (.13, 44.92), (.13, 45.04), (0, 45.12)], w=w, **DU)
    B0 = Op(m, 2.40, 45.10, 47.92, 'arch', n=10)
    t = .24
    g.sweep(S, B0.contour(w.ds), [(.16, 0), (.12, .09), (0, .03), (0, -t)], w=w, plane='v', **dict(DU, age=.88))
    tu, ro = Op(m, 1.06, 45.15, 46.62), Op(m, 1.76, 47.05, 48.81, 'oval', n=12)
    for o in (tu, ro):
        g.sweep(S, o.contour(), [(0, 0), (0, -.32)], w=w, plane='v', base=-t, closed=o is ro, **DU)
    giebelwand(g, w, [(B0.a, B0.top + .01), (B0.b, B0.top + .01)], 45.10, [tu, ro], -t, T, **HK)
    passkreis(g, w, m, 47.93, .90, 5, -t - .12, .075)
    giebelwand(g, w, [(0, 48.25), (m, 50.5), (w.L, 48.25)], 45.0, [B0], 0, T, **HK)
    kante(g, w, [(0, 48.25), (m, 50.5), (w.L, 48.25)], .20, .14, .10, S, age=.97)
    if not lmlib.GROB:
        g.lathe(S, w.xz(m, .02), [(.10, 50.35), (.07, 50.62), (.15, 50.76), (0, 50.98)], 6, **DU)


# ---------------------------------------------------------------- kleine Türme
def roter_turm(g, nm, seiten_offen=(0, 1, 2, 3), portalseite=None):
    """quadratischer Eckturm mit achteckiger Säulenlaube und Ziegelhelm"""
    c = RT[nm]
    Q = quadrat(c[0], c[1], RH)
    for i, w in enumerate(seiten(Q)):
        m = w.L / 2
        O, y0 = [], UK
        if i == portalseite:
            q = {'NW': -.40, 'SO': 0.0}.get(nm, 0)
            turmportal(g, w, m + q)
            O = [bahn(g, w, m + q, .46, 7.75, 9.95, bank=.25)]
            o = Op(m, .84, 11.05, 11.89, 'oval', n=14)
            if not lmlib.FLACH:
                g.sweep(S, o.contour(), [(.14, 0), (.11, .05), (.03, .04), (0, -.05), (0, -.26)], w=w, plane='v', closed=True, **SAND)
                s = o.ss()
                g.between(w, s, o.lo(s), o.hi(s), -.24, S, **DU)
                O.append(o)
            P_ = [Op(m + q, 2.02, SW - .4, 3.40, 'arch', n=14)]
            g.panel(w, 0, w.L, UK, 6.0, [] if lmlib.FLACH else P_, 0, S, **A)
            y0 = 6.0
        elif i in seiten_offen and nm != 'NW':
            O = [bahn(g, w, m, .46, 7.75, 9.95, bank=.25)] if i == 0 else []
        g.panel(w, 0, w.L, y0, 14.5, O, 0, S, **A)
        if i in seiten_offen:
            fries(g, w, .55, w.L - .55, 13.02, 13.56, .12, .98)
            if not lmlib.FLACH:
                for a, e in ((0, .55), (w.L - .55, w.L)):
                    g.box(w, a, e, 5.6 if i == portalseite else 5.2, 13.56, 0, .12, S, faces='flrb', **A)
                zahn(g, w, 0, w.L, 13.86, .22, .46, .18)
    sims(g, Q, 14.06, 14.70, .30, closed=True)
    a = 2.62
    P = acht(c, a)
    schraege(g, Q, 14.70, P, 15.05)
    for w in seiten(P):
        O = blenden(g, w, w.L / 2 - .60, w.L / 2 + .60, 2, 15.12, 15.78, .16, 0, .055, .34) if not lmlib.GROB else []
        g.panel(w, 0, w.L, 14.7, 16.3, O, 0, S, **AT)
    sims(g, P, 16.02, 16.58, .24, closed=True)
    g.poly(S, [(x, 16.56, z) for x, z in P], n=(0, 1, 0), **DU)
    laterne(g, c, a, 16.56, 18.36, 1.42, 19.30, 21.25, .215, sockel_=.32)
    e = a / math.cos(math.pi / 8)
    for i in range(8):
        speier(g, c, 22.5 + 45 * i, 19.16, .72, e - .1)
    if lmlib.FLACH:
        g.poly(S, [(x, 19.3, z) for x, z in P], n=(0, 1, 0), **DU)
    for w in seiten(P) if not lmlib.GROB else ():
        g.lathe(S, w.xz(w.L / 2, .02), [(.10, 21.1), (.07, 21.35), (.15, 21.50), (0, 21.72)], 6, **DU)
    giebelhelm(g, c, a, 19.30, 21.25, [(2.56, 21.25), (.30, 28.35)], B, BK, grat=B, r=.085)
    g.lathe(S, c, [(.34, 28.15), (.46, 28.34), (.46, 28.50), (.30, 28.66)], 8, **DU)
    g.lathe(KU, c, [(.28, 28.6), (.15, 29.5), (.16, 29.66)], 8, **dict(ash=0, age=.6))
    kugel(g, c, 29.86, .25, 'Gold', 10, **GA)
    goldkreuz(g, c, 30.05, 32.75, .03, stern=True)


def schraege(g, Q, ya, P, ye, mat=S, k=DU):
    """Übergang vom Quadrat zum Achteck (Reihenfolge wie lmlib.achteck)"""
    # Achteck: S-Ende, dann SO, O, NO, N, NW, W, SW; Quadrat: SW, SO, NO, NW
    E = lmlib.achteck(1.0, None, (0, 0))
    N = [int(np.argmin([math.dist(q, (Q[j][0], Q[j][1])) for j in range(4)])) for q in P]
    for i in range(8):
        j = (i + 1) % 8
        a, b = Q[N[i]], Q[N[j]]
        q = [(a[0], ya, a[1])] + ([(b[0], ya, b[1])] if N[i] != N[j] else []) + [(P[j][0], ye, P[j][1]), (P[i][0], ye, P[i][1])]
        g.dach(mat, q, **k)


def turmportal(g, w, m):
    """Giebelportal am Fuß der Ecktürme mit seitlichen Pfeilern und Aufsätzen"""
    d = .62
    v = W_(w.xz(0, d), w.xz(w.L, d))
    if lmlib.FLACH:
        giebelwand(g, v, [(m - 1.70, 4.6), (m, 6.6), (m + 1.70, 4.6)], UK, (), 0, S, **A)
        g.rect(v, m - .8, m + .8, SW - .5, 4.2, .05, 'TuerBraun', ash=0, age=.8)
    else:
        o = portal(g, v, m, 1.58, 3.36, SW - .45, stufen=2, tief=.44)
        giebelwand(g, v, [(m - 1.72, 4.62), (m, 6.62), (m + 1.72, 4.62)], UK, [o], 0, S, **A)
        g.scheibe(v, m, 5.72, [(.30, 0), (.28, .05), (.20, .02), (0, .05)], 10, S, **HELL)
        giebelkante(g, v, [(m - 1.72, 4.62), (m, 6.62), (m + 1.72, 4.62)], .26, .14, d + .02, S, age=.97)
        for q in (-1, 1):
            c = w.xz(m + q * 2.02, d * .5 + .05)
            waende(g, quadrat(c[0], c[1], .36), UK, 3.95, **A)
            tabernakel(g, c, 3.95, 5.55, .36, scheiben=False)
    for q in (-1, 1):
        u = W_(w.xz(m + q * 1.72, 0 if q < 0 else d), w.xz(m + q * 1.72, d if q < 0 else 0))
        g.rect(u, 0, u.L, UK, 4.62, 0, S, **A)
    P = lambda s, y, e: punkt(w, m + s, y, e)
    for q in (-1, 1):
        g.dach(S, [P(q * 1.80, 4.60, d), P(0, 6.70, d), P(0, 6.70, 0), P(q * 1.80, 4.60, 0)], **DU)
    # Dächlein als Verdachung vor dem Schaft
    dach_ring(g, S, [([w.xz(m - .85, .30), w.xz(m + .85, .30), w.xz(m + .85, -.05), w.xz(m - .85, -.05)], 6.75), ([w.xz(m - .35, .06), w.xz(m + .35, .06), w.xz(m + .35, -.05), w.xz(m - .35, -.05)], 7.55)], **DU)
    if not lmlib.FLACH:
        g.box(w, m - 1.05, m + 1.05, UK, SW - .45, 0, d + .35, 'StufenSand', faces='flrt', ash=0, age=.5)


def rundtreppe(g, nm, vorn, tuer=()):
    """Treppenturm: unten achteckig mit Blendbögen, oben runde Trommel mit Fensterkranz und Ziegelkegel; vorn = Mittelwinkel der freien Seite in Grad"""
    c = RR[nm]
    P = acht(c, 2.28)
    for i, w in enumerate(seiten(P)):
        n = math.degrees(math.atan2(w.n[0][1], w.n[0][0]))
        d = abs((n - vorn + 180) % 360 - 180)
        m = w.L / 2
        if d > 125 or lmlib.FLACH:
            g.rect(w, 0, w.L, UK, 5.4, 0, S, **A)
            continue
        o = Op(m, 1.26, SW + .10, 4.05, 'arch', n=12)
        g.sweep(S, o.contour(), [(0, 0), (0, -.11)], w=w, plane='v', **SAND)
        O = [bahn(g, w, m, .46, 1.55, 2.55, d=-.11, bank=.12)] if i % 2 == 0 else [bahn(g, w, m, .30, 3.15, 4.15, d=-.11, bank=.12)]
        s = o.ss()
        giebelwand(g, w, list(zip(s, o.hi(s))), o.y0, O, -.11, S, **A)
        g.dach(S, [punkt(w, o.a, o.y0 - .06, .02), punkt(w, o.b, o.y0 - .06, .02), punkt(w, o.b, o.y0 + .06, -.11), punkt(w, o.a, o.y0 + .06, -.11)], **DU)
        g.panel(w, 0, w.L, UK, 5.4, [o], 0, S, **A)
    sockel(g, P, closed=True)
    n = 18
    r = 2.25
    ring = lambda q, n_=n: [(c[0] + q * math.cos(t), c[1] + q * math.sin(t)) for t in np.radians(90 - 360 / n_ * (np.arange(n_) - .5))]
    sims(g, P, 5.14, 5.62, .22, closed=True)
    R = ring(r / math.cos(math.pi / n))
    g.sweep(S, ring(2.42), [(.12, 5.5), (0, 5.62), (-.18, 6.16)], closed=True, **DU)
    for w in seiten(R):
        f = math.degrees(math.atan2(w.n[0][1], w.n[0][0]))
        d = abs((f - vorn + 180) % 360 - 180)
        if d > 118 or lmlib.FLACH:
            g.rect(w, 0, w.L, 5.6, 8.5, 0, S, **SAND)
            if lmlib.FLACH and d < 118:
                g.rect(w, w.L / 2 - .24, w.L / 2 + .24, 6.25, 7.45, .04, GL, **NN)
            continue
        g.panel(w, 0, w.L, 5.6, 8.5, [bogenfenster(g, w, w.L / 2, .48, 6.25, 7.24, .07, .28, 0, 'GlasMilch', bank=.08)], 0, S, **A)
        saeule(g, w.xz(0, .02), 6.18, 7.26, .085, segs=6, rot=True, w=w)
    g.sweep(S, R, [(0, 8.28), (.10, 8.36), (.26, 8.56), (.26, 8.66), (.10, 8.70)], closed=True, **DU)
    g.sweep(KU, R, [(.20, 8.62), (.36, 8.66), (.38, 8.80), (.28, 8.80)], closed=True, **ZK)
    g.lathe(B, c, [(r + .34, 8.66), (1.66, 9.78), (.10, 12.25)], n, 10, 370, **BK)
    knopfspitze(g, c, 12.2, .85, .15)


def dachreiter(g, c, hoch, y0=26.6, a=1.22, art='fahne'):
    """verkleideter Dachreiter: achteckiger Fuß, offene Laterne mit Giebelchen, Spitzhelm; hoch = Höhe des Knopfs"""
    k, d = dict(ash=0, age=.55), dict(ash=0, age=.80)
    Z = 'DachreiterGarnison'
    yb = hoch - 9.25
    P = acht(c, a)
    dach_ring(g, Z, [(acht(c, a * 1.42), y0), (acht(c, a * 1.10), yb - .7), (acht(c, a * 1.02), yb)], **k)
    g.sweep(Z, P, [(.06, yb - .16), (.24, yb - .02), (.24, yb + .10), (0, yb + .22)], closed=True, **d)
    ys, yf, yg = yb + 1.50, yb + 2.15, yb + 3.05
    e = 1 / math.cos(math.pi / 8)
    for i, w in enumerate(seiten(P)):
        m = w.L / 2
        o = Op(m, w.L * .62, yb + .2, ys, 'arch', n=8)
        F = [(0, yf), (m, yg), (w.L, yf)]
        if lmlib.FLACH:
            giebelwand(g, w, F, yb, (), 0, Z, **k)
            g.rect(w, o.a, o.b, yb + .3, ys + .2, .03, 'TuerDunkel', **NN)
            continue
        giebelwand(g, w, F, ys, [Op(m, o.w, ys, ys, 'arch', n=8)], 0, Z, **k)
        if not lmlib.GROB:
            kante(g, w, F, .10, .08, .05, Z, age=.8)
        t = math.radians(math.degrees(math.atan2(P[i][1] - c[1], P[i][0] - c[0])))
        q = (c[0] + (a * e - .10) * math.cos(t), c[1] + (a * e - .10) * math.sin(t))
        g.lathe(Z, q, [(.12, yb + .1), (.10, ys - .1), (.16, ys + .5)], 4, **d)
        g.tube(Z, [(c[0] + (a * e + q_) * math.cos(t), yf - .04 + q_ * .1, c[1] + (a * e + q_) * math.sin(t)) for q_ in (-.05, .34)], [.06, .03], 3, **d)
    g.poly(Z, [(x, yb + .2, z) for x, z in P], n=(0, 1, 0), **d)
    g.poly(Z, [(x, yf, z) for x, z in P], n=(0, -1, 0), **d)
    giebelhelm(g, c, a, yf, yg, [(a * .96, yg), (.74, yb + 4.75), (.10, hoch - .25)], Z, k, grat=Z, r=.035, haken=False)
    kugel(g, c, hoch, .19, 'Gold', 6, **GA)
    goldkreuz(g, c, hoch + .1, hoch + (2.3 if art == 'fahne' else 2.7), .028, fahne=art == 'fahne')


# ---------------------------------------------------------------- Langhaus
YT = 14.66                                                   # Oberkante des Traufgesimses
YD = 15.05                                                   # Dachhöhe über der Wandflucht


def fuss(g, w, U=(), s0=0.0, s1=None, aus=.20, caps=True):
    """Untergeschoss unter dem Wasserschlag; U = Öffnungen als Aufruf f(wand)"""
    s1 = w.L if s1 is None else s1
    v = W_(w.xz(s0, aus), w.xz(s1, aus))
    O = [o for f in U for o in f(v)]
    g.panel(v, 0, v.L, UK, 4.42, O, 0, S, **A)
    g.sweep(S, [(s0, 0), (s1, 0)], [(aus, 4.16), (aus + .06, 4.24), (aus + .13, 4.28), (aus + .13, 4.42), (0, 5.02)], w=w, caps=caps, **DU)
    g.sweep(S, [(0, 0), (v.L, 0)], [(.14, UK), (.14, SW - .22), (.09, SW - .06), (0, SW)], w=v, caps=True, **dict(DU, age=.88))
    for s in (s0, s1):
        if not lmlib.FLACH:
            a = w.xz(s, 0), w.xz(s, aus)
            u = W_(*(a if s == s0 else a[::-1]))
            u = W_(a[1], a[0]) if (u.n[0] @ w.t[0]) * (1 if s == s0 else -1) > 0 else u
            g.rect(u, 0, u.L, UK, 4.3, 0, S, **A)


def joch(g, a, b, F=(), U=(), fr=True, lis=.55, unten=True, y1=None, k=A, unt=(0, None), zz=False):
    """Langhauswand von a nach b: Wasserschlag, Kirchenfenster an den Stellen F, Rundbogenfries zwischen Lisenen, Zahnreihe"""
    w = W_(a, b)
    O = [grossfenster(g, w, c) for c in F]
    if unten:
        fuss(g, w, U, unt[0], unt[1])
    g.panel(w, 0, w.L, 4.9 if unten else UK, y1 or 14.5, O, 0, S, **k)
    if fr or zz:
        zahn(g, w, 0, w.L, 13.96, .20, .52, .18)
    if fr:
        fries(g, w, lis, w.L - lis, 12.98, 13.60, .12, .82)
        if lis and not lmlib.GROB:
            for s0, s1 in ((0, lis), (w.L - lis, w.L)):
                g.box(w, s0, s1, 5.0, 13.60, 0, .12, S, faces='flrt', **A)
    return w


def trauf(g, *P):
    traufe(g, list(P), 14.14, YT, .30)


def kleinfenster(cs, y0=1.85, top=3.35, b=.62):
    return lambda v: None


def galerie(g, w):
    """Zwergarkade aus fünf Bögen über den schmalen Verbindungswänden"""
    m = w.L / 2
    n = 5 if w.L > 3 else 4
    O = blenden(g, w, .28, w.L - .28, n, 14.05, 15.28, .42, 0, .085, .30)
    g.panel(w, 0, w.L, 13.6, 15.4, O, 0, S, **A)
    sims(g, [w.xz(0), w.xz(w.L)], 13.62, 13.98, .16)
    sims(g, [w.xz(0), w.xz(w.L)], 15.34, 15.72, .24)


def langhaus(g):
    rf = lambda cs, y0, top, b: lambda v: reihe(g, v, cs, b, y0, top, rand=False)
    # Süden, von West nach Ost
    joch(g, (XW, ZS), (-25.5, ZS), [2.45], [rf([1.6, 2.55, 3.5], 1.8, 3.3, .60)])
    joch(g, (.05, ZS), (11.86, ZS), [1.98, 9.72], [rf([.98, 2.85], 1.75, 3.25, .62), rf([8.45], 1.75, 3.25, .62)])
    joch(g, (21.56, ZS), (XO, ZS), [2.0], [rf([1.0], 2.0, 3.5, .8)] if False else [])
    # Norden, von Ost nach West
    joch(g, (XO, ZN), (PX + PB, ZN), [1.72], [rf([1.35, 2.35], 1.9, 3.5, .60)])
    joch(g, (PX - PB, ZN), (.70, ZN), [], [], unten=False)
    joch(g, (-26.2, ZN), (XW, ZN), [2.15], [rf([1.05, 2.0, 2.95], 1.8, 3.3, .60)])
    trauf(g, (XW + .2, ZS), (-25.5, ZS))
    trauf(g, (.05, ZS), (11.86, ZS))
    trauf(g, (21.56, ZS), (XO - .2, ZS))
    trauf(g, (XO - .2, ZN), (PX + PB, ZN))
    trauf(g, (PX - PB, ZN), (.70, ZN))
    trauf(g, (-26.2, ZN), (XW + .2, ZN))
    # Verbindungswände zu den Ecktürmen mit Zwergarkade
    for a, b in (((-25.5, ZS + .001), (-25.5, 8.52)), ((.05, 8.47), (.05, ZS)), ((-26.2, -16.82), (-26.2, ZN))):
        if a[0] < 0 and a[1] > 0:                            # Westwand: von Nord nach Süd
            pass
        w = joch(g, a, b, [math.dist(a, b) / 2], [rf([math.dist(a, b) / 2 - .5, math.dist(a, b) / 2 + .5], 1.8, 3.3, .60)], fr=False, y1=13.62)
        galerie(g, w)
    # Giebelchen über der Traufe
    for x, z, q in ((6.0, ZS, 1), (6.2, ZN, -1)):
        w = W_((x - 2.4 * q, z), (x + 2.4 * q, z))
        w = W_(w.xz(0, .06), w.xz(w.L, .06))
        P = [(.55, 14.75), (2.4, 17.1), (4.25, 14.75)]
        o = Op(2.4, .34, 15.05, 15.95, 'arch', n=7)
        if lmlib.FLACH:
            giebelwand(g, w, P, 13.9, (), 0, S, **SAND)
        else:
            feld(g, w, o, .3, 'LadenBraun', ash=0, age=1)
            giebelwand(g, w, P, 13.9, [o], 0, S, **SAND)
            giebelkante(g, w, P, .24, .14, .35, S, age=.98)
            g.lathe(S, w.xz(2.4, -.05), [(.13, 17.0), (.10, 17.35), (.20, 17.55), (.16, 17.75), (0, 17.90)], 6, **DU)
            for s in (.45, 4.35):
                block(g, w, s - .16, s + .16, 14.2, 15.0, -.1, .30, S, **DU)
        for e in (0, 1):
            s = .50 if e == 0 else 4.30
            p = [punkt(w, s, 14.75, -.02), punkt(w, 2.4, 17.12, -.02), punkt(w, 2.4, 17.12, -1.65)]
            g.dach(B, p, **BK)
    # Schornstein auf dem First
    waende(g, quadrat(5.5, ZM, .85, .62), 26.5, 30.0, mat=S, **DU)
    g.sweep(S, quadrat(5.5, ZM, .85, .62), [(0, 29.85), (.14, 29.95), (.14, 30.12), (0, 30.3), (-.12, 30.62)], closed=True, **DU)
    g.poly(S, [(x, 30.58, z) for x, z in quadrat(5.5, ZM, .75, .52)], n=(0, 1, 0), **dict(ash=0, age=1))


def giebelfront(g, w, m, half, yt, st, y0, O=(), pf=None, fuss_=None):
    """Giebelwand mit Abdeckung; m = Mitte, half = halbe Breite, yt = Spitze, st = Neigung"""
    P = [(m - half, yt - st * half), (m, yt), (m + half, yt - st * half)]
    giebelwand(g, w, P, y0, O, 0, S, **A)
    giebelabdeckung(g, w, m, half + .06, yt + .04, st)
    n = w.n[0]
    if not lmlib.FLACH:                                      # Rückseite über dem Dach
        fuge(g, S, [punkt(w, s, y, -.54) for s, y in P], (-n[0], 0, -n[1]), **DU)


def ecke(g, w, s, b, y1, tief=1.0):
    """Rückseite eines Strebepfeilers, der über die Wandecke hinaussteht"""
    if lmlib.FLACH:
        return
    Q = [w.xz(s - b / 2, -tief), w.xz(s - b / 2, 0), w.xz(s + b / 2, 0), w.xz(s + b / 2, -tief)]
    for a, e in ((Q[0], Q[1]), (Q[2], Q[3]), (Q[3], Q[0])):
        v = W_(a, e)
        g.rect(v, 0, v.L, UK, y1, 0, S, **A)
    g.poly(S, [(x, y1, z) for x, z in Q], n=(0, 1, 0), **DU)


def eckaufsatz(g, w, s, b, y0, y1, kopf_, aus=.36, a=.62, t=None):
    """Giebelpfeiler: Vorlage der Breite b bis y1, Gesims, darauf der Eckaufsatz"""
    d = t or b
    c = w.xz(s, aus - d / 2)
    Q = [w.xz(s - b / 2, aus - d), w.xz(s - b / 2, aus), w.xz(s + b / 2, aus), w.xz(s + b / 2, aus - d)]
    waende(g, Q, y0, y1, **A)
    sims(g, Q, y1 - .22, y1 + .20, .16, closed=True)
    g.poly(S, [(x, y1 + .05, z) for x, z in Q], n=(0, 1, 0), **DU)
    if kopf_:
        tabernakel(g, c, y1 + .02, kopf_, a)


def nordarm_west(g):
    """evangelische Straßenfront: drei Giebelportale, sechsteilige Fensterreihe, Rose unter steigenden Bögen"""
    A_, E_ = (QX + QB, QN), (QX - QB, QN)
    w = W_(A_, E_)
    m = QB
    # Seitenwände
    joch(g, (QX + QB, -17.0), A_, unten=False, fr=False, zz=True)
    joch(g, E_, (QX - QB, -17.0), unten=False, fr=False, zz=True)
    trauf(g, (QX + QB, -17.0), (QX + QB, QN + .2))
    trauf(g, (QX - QB, QN + .2), (QX - QB, -17.0))
    F = rosenfeld(g, w, m, 13.0, 2.42, 10, .39, 2.92, 3.66, 13.0, 7.80, 10.22, (5, 1.06, .62, 8.12, 9.66), (2.22, 10.86, .27))
    S_ = [bahn(g, w, m + q * 1.10, .40, 18.05, 19.50) for q in (-1, 1)]
    N = Op(m, .92, 20.35, 21.62, 'arch', n=10)
    if not lmlib.FLACH:
        feld(g, w, N, .30, S, **SAND)
        bogensaum(g, w, N, .14, .07)
        S_ += [N]
        g.lathe(S, w.xz(m, .05), [(.10, 17.15), (.26, 17.45), (.36, 17.75), (.44, 17.85), (.44, 18.05), (0, 18.06)], 8, **DU)
    st = 1.36
    P = [(m - QB - .35, 23.70 - st * (QB + .35)), (m, 23.70), (m + QB + .35, 23.70 - st * (QB + .35))]
    giebelwand(g, w, [(0, 23.70 - st * QB), (m, 23.70), (2 * m, 23.70 - st * QB)], UK, F + S_, 0, S, **A)
    giebelabdeckung(g, w, m, QB + .30, 23.80, st)
    steigbogen(g, w, m, QB - .9, 23.70, st, 6, .2)
    kreuzblume(g, w.xz(m, -.15), 23.6, 3.0, .56, S)
    for q in (-1, 1):
        s = m + q * 6.45
        pfeiler(g, w, s, 1.40, [(UK, 7.35, 1.25), (8.35, 8.36, .75)], 9.2)
        ecke(g, w, s, 1.40, 9.0)
        eckaufsatz(g, w, s, 1.36, 8.0, 14.55, 18.75, .40, .60)
        baldachin(g, w, m + q * 4.62, 8.85, 12.95)
    drei_portale(g, w, m)


def baldachin(g, w, s, y0, y1):
    """Konsole und Baldachin für eine Figur (Figuren fehlen seit langem, die Standplätze sind leer)"""
    if lmlib.GROB:
        return
    c = w.xz(s, .30)
    g.lathe(S, c, [(0, y0 - .42), (.16, y0 - .32), (.36, y0 - .10), (.46, y0 - .02), (.46, y0 + .14), (0, y0 + .15)], 8, **DU)
    Q = [w.xz(s - .46, 0), w.xz(s - .46, .66), w.xz(s + .46, .66), w.xz(s + .46, 0)]
    waende(g, Q, y1 - 1.0, y1 - .62, **DU)
    g.poly(S, [(x, y1 - 1.0, z) for x, z in Q], n=(0, -1, 0), **DU)
    v = W_(w.xz(s - .46, .66), w.xz(s + .46, .66))
    giebelwand(g, v, [(-.05, y1 - .66), (.46, y1), (.97, y1 - .66)], y1 - .67, (), .01, S, **DU)
    P = lambda a, y, d: punkt(w, s + a, y, d)
    for q in (-1, 1):
        g.dach(S, [P(q * .55, y1 - .70, .72), P(0, y1 + .05, .72), P(0, y1 + .05, 0), P(q * .55, y1 - .70, 0)], **DU)
    g.lathe(S, w.xz(s, .40), [(.10, y1 - .1), (.07, y1 + .25), (.16, y1 + .42), (0, y1 + .62)], 5, **DU)


def giebelportal(g, v, m, b, ys, y0, half, yf, yg, stufen=2, tief=.42, rosette_=True):
    """Portalwand mit Giebel in der Ebene v"""
    o = portal(g, v, m, b, ys, y0, stufen=stufen, tief=tief)
    F = [(m - half, yf), (m, yg), (m + half, yf)]
    giebelwand(g, v, F, UK, [o], 0, S, **A)
    if not lmlib.FLACH:
        if rosette_:
            g.scheibe(v, m, yf + (yg - yf) * .42, [(.30, 0), (.28, .05), (.20, .02), (0, .05)], 10, S, **HELL)
        giebelkante(g, v, F, .26, .14, .5, S, age=.97)
        g.lathe(S, v.xz(m, -.1), [(.13, yg - .1), (.10, yg + .18), (.19, yg + .34), (.14, yg + .48), (0, yg + .60)], 6, **DU)


def satteldach(g, w, m, half, yf, yg, d0, d1, mat=S, k=DU):
    """kleines Satteldach, First quer zur Wand, von Tiefe d0 bis d1"""
    P = lambda s, y, d: punkt(w, m + s, y, d)
    for q in (-1, 1):
        g.dach(mat, [P(q * half, yf, d1), P(0, yg, d1), P(0, yg, d0), P(q * half, yf, d0)], **k)


def drei_portale(g, w, m):
    d = 1.95
    v = W_(w.xz(0, d), w.xz(w.L, d))
    for q in (-1, 0, 1):
        c = m + q * 4.56
        giebelportal(g, v, c, 2.0, 3.20, .32, 1.78, 4.75, 6.32, 2, .5)
        satteldach(g, w, c, 1.82, 4.72, 6.36, 0, d)
    for s, e in ((m - 6.9, m - 6.34), (m - 2.78, m - 1.78), (m + 1.78, m + 2.78), (m + 6.34, m + 6.9)):
        g.rect(v, s, e, UK, 4.30, 0, S, **A)
        c = v.xz((s + e) / 2, .12)
        Q = quadrat(c[0], c[1], min((e - s) / 2, .46))
        waende(g, Q, UK, 4.30, **A)
        tabernakel(g, c, 4.30, 6.55, min((e - s) / 2, .44), scheiben=False)
        P = lambda a, y, t: punkt(w, a, y, t)
        g.dach(S, [P(max(s - .9, m - 6.86), 4.72, d - .1), P(min(e + .9, m + 6.86), 4.72, d - .1), P(min(e + .9, m + 6.86), 7.6, 0), P(max(s - .9, m - 6.86), 7.6, 0)], **DU)
    a, b = m - 6.9, m + 6.9
    for s, q in ((a, 0), (b, 1)):
        u = W_(w.xz(s, 0), w.xz(s, d)) if q == 0 else W_(w.xz(s, d), w.xz(s, 0))
        giebelwand(g, u, [(0, 7.5), (d, 4.5)] if q == 0 else [(0, 4.5), (d, 7.5)], UK, (), 0, S, **A)
    g.box(v, a, b, UK, .32, -.9, .9, 'StufenSand', faces='flrt', ash=0, age=.45)
    if not lmlib.GROB:
        for s0, s1 in ((m - 6.9, m - 6.0), (m - 3.0, m - 1.5), (m + 1.5, m + 3.0), (m + 6.0, m + 6.9)):
            g.sweep(S, [(s0, 0), (s1, 0)], [(.12, .3), (.12, .84), (0, 1.0)], w=v, caps=True, **DU)


def nordarm_ost(g):
    """katholische Straßenfront: achtblättrige Rose, vierteilige Fensterreihe, Vorhalle mit Giebelportal"""
    A_, E_ = (PX + PB, PN), (PX - PB, PN)
    w = W_(A_, E_)
    m = PB
    joch(g, (PX + PB, ZN), A_, unten=True, fr=False, zz=True)
    joch(g, E_, (PX - PB, ZN), unten=False, fr=False, zz=True)
    trauf(g, (PX + PB, ZN), (PX + PB, PN + .2))
    trauf(g, (PX - PB, PN + .2), (PX - PB, ZN))
    F = rosenfeld(g, w, m, 11.55, 1.98, 8, .36, 2.33, 2.92, 11.35, 6.88, 9.18, (4, 1.05, .62, 7.10, 8.76), (1.72, 9.84, .23))
    S_ = [bahn(g, w, m + q * .90, .34, 16.0, 17.12) for q in (-1, 1)]
    N = Op(m, .80, 18.10, 19.0, 'arch', n=10)
    if not lmlib.FLACH:
        feld(g, w, N, .28, S, **SAND)
        bogensaum(g, w, N, .13, .06)
        S_ += [N]
    st = 1.24
    giebelwand(g, w, [(0, 21.25 - st * PB), (m, 21.25), (2 * m, 21.25 - st * PB)], UK, F + S_, 0, S, **A)
    giebelabdeckung(g, w, m, PB + .25, 21.35, st)
    steigbogen(g, w, m, PB - .7, 21.25, st, 5, .2)
    kreuzblume(g, w.xz(m, -.15), 21.3, 2.0, .36, S)
    for q in (-1, 1):
        s = m + q * 4.55
        pfeiler(g, w, s, 1.0, [(UK, 6.6, .95), (7.4, 7.41, .55)], 8.2)
        ecke(g, w, s, 1.0, 8.0)
        eckaufsatz(g, w, s, .96, 7.2, 14.05, 18.0, .34, .50)
    # Vorhalle
    d = 2.60
    v = W_(w.xz(0, d), w.xz(w.L, d))
    c = m - 1.15
    giebelportal(g, v, c, 2.1, 2.75, .15, 1.95, 4.45, 6.30, 2, .5)
    satteldach(g, w, c, 2.0, 4.42, 6.34, 0, d, B, BK)
    for q in (-1, 1):
        p = v.xz(c + q * 2.42, .06)
        waende(g, quadrat(p[0], p[1], .42), UK, 4.10, **A)
        tabernakel(g, p, 4.10, 6.30, .42, scheiben=False)
    a, b = .25, w.L - .25
    u = [o for o in reihe(g, v, [c + 3.55], .62, 1.1, 2.7, rand=False)]
    g.rect(v, a, c - 1.95, UK, 4.05, 0, S, **A)
    g.panel(v, c + 1.95, b, UK, 4.05, u, 0, S, **A)
    P = lambda s, y, t: punkt(w, s, y, t)
    for s, e in ((a - .15, c - .9), (c + .9, b + .15)):
        g.dach(B, [P(s, 4.0, d + .25), P(e, 4.0, d + .25), P(e, 5.55, 0), P(s, 5.55, 0)], **BK)
        g.sweep(S, [(s, 0), (e, 0)], [(d, 3.72), (d + .22, 3.88), (d + .22, 4.0), (d, 4.02)], w=w, caps=True, **DU)
    for s, q in ((a, 0), (b, 1)):
        x = W_(w.xz(s, 0), w.xz(s, d)) if q == 0 else W_(w.xz(s, d), w.xz(s, 0))
        giebelwand(g, x, [(0, 5.55), (d, 4.136)] if q == 0 else [(0, 4.136), (d, 5.55)], UK, (), 0, S, **A)
    sockel(g, [v.xz(a), v.xz(c - 2.0)])
    sockel(g, [v.xz(c + 2.0), v.xz(b)])
    g.box(v, c - 1.6, c + 1.6, UK, .15, -.6, .8, 'StufenSand', faces='flrt', ash=0, age=.45)


def fuellbauten(g):
    """niedrige Zwischenbauten in den Winkeln und der Verbindungsbau zum Hauptturm"""
    # Verbindung Turm und Langhaus
    joch(g, (-4.5, -17.75), (-4.5, -13.3), unten=False, fr=False)
    joch(g, (.70, -13.3), (.70, -17.95), unten=False, fr=False)
    w = W_((.70, -18.4), (-6.45, -18.4))
    g.rect(w, 0, w.L, UK, 14.6, 0, S, **A)
    giebelwand(g, w, [(0, YD + .02), (w.L, YD + .36 * w.L)], 14.6, (), .03, KU, ash=0, age=.4)
    # niedriger Anbau östlich des Turms
    v = W_((PX - PB, -17.75), (5.3, -17.75))
    O = reihe(g, v, [1.3, 2.3, 3.3, 4.3], .60, 1.75, 3.35, rand=False)
    g.panel(v, 0, v.L, UK, 4.7, O, 0, S, **A)
    sockel(g, [v.xz(0), v.xz(v.L)])
    traufe(g, [v.xz(0), v.xz(v.L)], 4.30, 4.72, .24)
    g.dach(B, [(5.2, 4.78, -18.0), (PX - PB, 4.78, -18.0), (PX - PB, 5.85, ZN), (5.2, 5.85, ZN)], **BK)
    g.dach(B, [(.70, 5.55, -14.3), (5.4, 5.55, -14.3), (5.4, 5.85, ZN), (.70, 5.85, ZN)], **BK)
    # Füllkörper der Winkel
    for Q, y in (([(-20.6, 14.0), (-19.1, 14.0), (-19.1, 7.0), (-20.6, 7.0)], 14.5), ([(-6.6, 14.0), (-5.0, 14.0), (-5.0, 7.0), (-6.6, 7.0)], 14.5),
                 ([(-20.9, -17.0), (-18.9, -17.0), (-18.9, -22.0), (-20.9, -22.0)], 13.9), ([(-6.5, -17.5), (-4.6, -17.5), (-4.6, -25.0), (-6.5, -25.0)], 13.9)):
        for i, w in enumerate(seiten(Q)):
            O = [bahn(g, w, w.L / 2, .34, 10.6, 12.2)] if i == 0 and w.n[0][1] > .5 and Q[0][1] > 0 else []
            g.panel(w, 0, w.L, UK, y, O, 0, S, **A)
        traufe(g, Q, y - .42, y, .16, closed=True, kupfer=False)
        g.poly(KU, [(x, y - .01, z) for x, z in Q], n=(0, 1, 0), ash=0, age=.55)


# ---------------------------------------------------------------- Westfront
def westfront(g):
    w = W_((XW, ZN), (XW, ZS))
    m = (ZS - ZN) / 2
    F = rosenfeld(g, w, m, 14.55, 2.85, 12, .40, 3.42, 4.85, 14.75, 8.95, 11.14, (6, 1.06, .64, 9.24, 10.66), (2.72, 11.86, .32), .5)
    S_ = [bahn(g, w, m + q * .78, .42, 20.65, 22.0 + (.3 if q == 0 else 0)) for q in (-1, 0, 1)]
    st = 1.295
    h = m + .02
    giebelwand(g, w, [(0, 27.05 - st * m), (m, 27.05), (2 * m, 27.05 - st * m)], UK, F + S_, 0, S, **A)
    giebelabdeckung(g, w, m, m + .30, 27.15, st)
    steigbogen(g, w, m, m - 1.0, 27.05, st, 8, .2)
    steinkreuz(g, w, m, 27.05, 29.9, -.15)
    for q in (-1, 1):
        s = m + q * 8.55
        pfeiler(g, w, s, 1.50, [(UK, 4.45, 1.9), (5.2, 9.0, 1.45)], 10.8)
        ecke(g, w, s, 1.50, 10.6)
        eckaufsatz(g, w, s, 1.36, 9.6, 14.45, 18.45, .40, .60)
        # achteckige Treppentürmchen
        c = (-31.62, ZM + q * 6.25)
        P = acht(c, 1.45)
        for i, v in enumerate(seiten(P)):
            vorn = v.n[0][0] < .3
            O = [bogenfenster(g, v, v.L / 2, .60, 8.62, 9.42, .10, .30, 0, 'GlasMilch', bank=.10)] if vorn else []
            if vorn:
                saeule(g, v.xz(0, .0), 8.45, 9.66, .10, segs=6, rot=True, w=v)
            if i % 2 == 0 and vorn:
                O2 = [bahn(g, v, v.L / 2, .28, 6.0, 7.35, bank=.10)]
            else:
                O2 = []
            g.panel(v, 0, v.L, UK, 7.9, O2, 0, S, **A)
            g.panel(v, 0, v.L, 7.9, 10.4, O, 0, S, **A)
        g.sweep(S, P, [(0, 7.98), (.16, 8.12), (.16, 8.28), (0, 8.46)], closed=True, **DU)
        traufe(g, P, 10.16, 10.58, .22, closed=True, kupfer=False)
        dach_ring(g, B, [(acht(c, 1.72), 10.56), (acht(c, .10), 13.0)], **BK)
        knopfspitze(g, c, 12.95, .8, .14)
        if not lmlib.GROB:
            for i in range(8):
                t = math.radians(22.5 + 45 * i)
                e = 1 / math.cos(math.pi / 8)
                hakenziegel(g, [(c[0] + 1.72 * e * math.cos(t), 10.6, c[1] + 1.72 * e * math.sin(t)), (c[0] + .12 * math.cos(t), 13.0, c[1] + .12 * math.sin(t))], (math.cos(t), math.sin(t)))
    westvorhalle(g)


def westvorhalle(g):
    """Vorhalle der evangelischen Kirche: Mittelportal unter Giebel über der Freitreppe, seitliche Bogentüren"""
    x = -33.35
    a, b = ZM - 6.4, ZM + 6.4
    w = W_((x, a), (x, b))
    m = w.L / 2
    sd = [portal(g, w, m + q * 4.62, 1.55, 2.85, .35, stufen=1, tief=.36) for q in (-1, 1)]
    F = [o for q in (-1, 1) for o in reihe(g, w, [m + q * 2.75], .60, 2.3, 3.75, rand=False)]
    g.panel(w, 0, w.L, UK, 5.7, sd + F, 0, S, **A)
    for s0, s1 in ((0, m - 5.6), (m - 3.6, m + 3.6), (m + 5.6, w.L)):
        g.sweep(S, [(s0, 0), (s1, 0)], [(.14, UK), (.14, SW - .22), (.09, SW - .06), (0, SW)], w=w, caps=True, **DU)
    fries(g, w, .3, w.L - .3, 4.55, 5.05, .12, .62)
    traufe(g, [w.xz(0), w.xz(w.L)], 5.22, 5.70, .26)
    P = lambda s, y, d: punkt(w, s, y, d)
    t = XW - x
    g.dach(B, [P(-.05, 5.76, .30), P(w.L + .05, 5.76, .30), P(w.L + .05, 7.85, -t), P(-.05, 7.85, -t)], **BK)
    for s, q in ((0, 0), (w.L, 1)):
        u = W_(w.xz(s, -t), w.xz(s, 0)) if q == 0 else W_(w.xz(s, 0), w.xz(s, -t))
        yt = 5.76 + 2.09 * .30 / (t + .30)
        giebelwand(g, u, [(0, 7.85), (t, yt)] if q == 0 else [(0, yt), (t, 7.85)], UK, (), 0, S, **A)
    # Mittelportal
    d = 1.35
    v = W_(w.xz(0, d), w.xz(w.L, d))
    giebelportal(g, v, m, 2.1, 4.15, 1.50, 2.05, 5.75, 7.75, 2, .5)
    satteldach(g, w, m, 2.1, 5.72, 7.80, -1.6, d)
    for q in (-1, 1):
        u = W_(w.xz(m + q * 2.05, 0 if q < 0 else d), w.xz(m + q * 2.05, d if q < 0 else 0))
        g.rect(u, 0, u.L, UK, 5.75, 0, S, **A)
        c = v.xz(m + q * 2.45, -.15)
        waende(g, quadrat(c[0], c[1], .42), UK, 5.0, **A)
        tabernakel(g, c, 5.0, 7.1, .42, scheiben=False)
    n = 9
    for i in range(n):                                       # Freitreppe
        g.box(v, m - 2.6 - (0 if i else 0), m + 2.6, UK, 1.50 - i * .165, 0, .9 + i * .34, 'StufenSand', faces='flrt', ash=0, age=.45)
    for q in (-1, 1):
        block(g, v, m + q * 2.85 - .25, m + q * 2.85 + .25, UK, 1.35, 0, 1.6, S, **DU)
    for q in (-1, 1):
        g.box(w, m + q * 4.62 - 1.2, m + q * 4.62 + 1.2, UK, .35, -.4, .7, 'StufenSand', faces='flrt', ash=0, age=.45)


# ---------------------------------------------------------------- Ostfront
def ostfront(g):
    w = W_((XO, ZS), (XO, ZN))
    m = (ZS - ZN) / 2
    st = 1.265
    rf = lambda cs, y0, top, b: lambda v: reihe(g, v, cs, b, y0, top, rand=False)
    ro = Op(m, 1.10, OY - .55, OY + .55, 'oval', n=14)
    O = []
    if not lmlib.FLACH:
        g.sweep(S, ro.contour(), [(.20, 0), (.16, .07), (.05, .05), (0, 0), (0, -.30)], w=w, plane='v', closed=True, **SAND)
        s = ro.ss()
        g.between(w, s, ro.lo(s), ro.hi(s), -.28, GL, **NN)
        O = [ro]
    giebelwand(g, w, [(0, 26.95 - st * m), (m, 26.95), (2 * m, 26.95 - st * m)], 4.0, O, 0, S, **A)
    giebelabdeckung(g, w, m, m + .30, 27.05, st)
    steigbogen(g, w, m, m - .9, 26.95, st, 8, .2)
    c = w.xz(m, -.15)
    g.lathe(S, c, [(.46, 26.5), (.42, 27.35), (.58, 27.55), (.58, 27.75), (.30, 27.95), (.26, 28.6), (.44, 28.8), (.50, 29.1), (.40, 29.4), (0, 29.6)], 8, **DU)
    for q in (-1, 1):
        g.lathe(S, w.xz(m + q * .62, -.15), [(0, 26.9), (.22, 27.15), (.16, 27.4), (0, 27.6)], 6, **DU)
    for q in (-1, 1):
        s = m + q * 8.55
        eckaufsatz(g, w, s, 1.36, UK, 15.45, 19.55, .40, .62)
        pfeiler(g, w, s, 1.30, [(UK, 4.6, 1.5), (5.4, 8.6, 1.1)], 10.2)
        baldachin(g, w, m + q * 6.62, 10.6, 14.0)
        for u, e in ((-1, 0), (1, 0)):
            pass
    # Risalit
    xr = 29.40
    zr = -4.27
    b = 5.18
    v = W_((xr, zr + b), (xr, zr - b))
    n = b
    c = 13.05
    R = Op(n, 3.10, c - 1.55, c + 1.55, 'oval', n=28)
    Sl = [bahn(g, v, n + q * .68, .40, 16.30, 17.75 + (.35 if q == 0 else 0)) for q in (-1, 0, 1)]
    if lmlib.FLACH:
        g.scheibe(v, n, c, [(2.2, .04), (1.6, .05)], 14, S, **HELL)
        g.scheibe(v, n, c, [(1.6, .06), (0, .061)], 12, GL, **NN)
        R.flach = True
    else:
        g.sweep(S, R.contour(), [(.62, 0), (.58, .10), (.46, .12), (.36, .02), (.10, -.10), (0, -.14), (0, -.46)], w=v, plane='v', closed=True, **HELL)
        s = R.ss()
        g.between(v, s, R.lo(s) - .01, R.hi(s) + .01, -.44, 'GlasMilch', **NN)
        passkreis(g, v, n, c, 1.60, 6, -.28, .075, .46)
        for i in range(6 if not lmlib.GROB else 0):          # Säulchen zwischen den Pässen
            a = math.radians(60 * i + 60)
            g.tube(S, [punkt(v, n + r_ * math.cos(a), c + r_ * math.sin(a), -.27) for r_ in (.46, 1.02)], [.07, .10], 5, **HELL)
        bogensaum(g, v, Op(n, 4.66, c - 1.0, c, 'arch', n=20), .30, .14)
        for q in (-1, 1):
            saeule(g, v.xz(n + q * 2.48, .10), 11.2, c - .05, .10, segs=6, rot=True, w=v)
        sims(g, [v.xz(n - 3.3), v.xz(n + 3.3)], 10.95, 11.25, .16)
    s2 = 1.32
    P = [(n - 4.15, 21.95 - s2 * 4.15), (n, 21.95), (n + 4.15, 21.95 - s2 * 4.15)]
    giebelwand(g, v, [(0, P[0][1]), P[0], P[1], P[2], (2 * b, P[2][1])], UK, [R] + Sl, 0, S, **A)
    giebelabdeckung(g, v, n, 4.25, 22.05, s2)
    steigbogen(g, v, n, 3.9, 21.95, s2, 5, .3)
    kreuzblume(g, v.xz(n, -.15), 22.0, 1.75, .34, S)
    for q in (-1, 1):
        eckaufsatz(g, v, n + q * 4.68, 1.0, UK, 14.85, 18.25, .28, .50, t=1.3)
        u = W_((XO - .1, zr + b), (xr, zr + b)) if q < 0 else W_((xr, zr - b), (XO - .1, zr - b))
        g.rect(u, 0, u.L, UK, 14.9, 0, S, **A)
        traufe(g, [u.xz(0), u.xz(u.L)], 14.42, 14.90, .24, kupfer=False)
    y = lambda s: 21.72 - s2 * abs(s)
    for q in (-1, 1):                                        # Satteldach des Risalits
        g.dach(B, [(XO - .3, y(5.35), zr + q * 5.35), (xr - .5, y(5.35), zr + q * 5.35), (xr - .5, y(0), zr), (XO - .3, y(0), zr)], **BK)
    ostvorhalle(g, xr, zr)


def ostvorhalle(g, xr, zr):
    """zweigeschossige Vorhalle mit neun Rundbogenfenstern, Giebelportal auf roten Säulen und Freitreppe"""
    x = 33.20
    b = 5.20
    w = W_((x, zr + b), (x, zr - b))
    m = b
    s = lambda z: zr + b - z
    ob = reihe(g, w, [s(z) for z in (-.48, -1.21, -2.0)], .52, 6.28, 7.44) + reihe(g, w, [s(z) for z in (-6.35, -7.12, -7.90)], .52, 6.28, 7.44)
    mi = [reihe(g, w, [s(z)], .52, 6.28, 7.44, rand=False)[0] for z in (-3.42, -5.12)]
    if not lmlib.FLACH:                                      # höheres Mittelfenster
        mi.insert(1, bogenfenster(g, w, m, .56, 6.28, 7.72, .11, .34, 0, GL, bank=.14))
        saeule(g, w.xz(m - .42, .03), 6.24, 7.3, .085, segs=6, rot=True, w=w)
        saeule(g, w.xz(m + .42, .03), 6.24, 7.3, .085, segs=6, rot=True, w=w)
    un = [q for z in (-.72, -2.0, -6.54, -7.82) for q in reihe(g, w, [s(z)], .54, 2.50, 3.66, rand=False)]
    G = [(m - 1.52, 8.05), (m - 1.52, 8.35), (m, 9.80), (m + 1.52, 8.35), (m + 1.52, 8.05)]
    g.panel(w, 0, w.L, UK, 5.2, un, 0, S, **A)
    ob = [o for o in ob]
    g.panel(w, 0, m - 1.52, 5.2, 8.05, ob[:3], 0, S, **A)
    g.panel(w, m + 1.52, w.L, 5.2, 8.05, ob[3:], 0, S, **A)
    giebelwand(g, w, [(m - 1.52, 8.35), (m, 9.80), (m + 1.52, 8.35)], 5.2, mi, 0, S, **A)
    if not lmlib.FLACH:
        giebelkante(g, w, [(m - 1.62, 8.28), (m, 9.86), (m + 1.62, 8.28)], .22, .14, .5, S, age=.97)
        g.lathe(S, w.xz(m, -.1), [(.12, 9.75), (.10, 10.05), (.20, 10.20), (.14, 10.36), (0, 10.5)], 6, **DU)
        for q in (-1, 1):
            g.sweep(S, [(m + q * 3.55 - 1.65, 0), (m + q * 3.55 + 1.65, 0)], [(0, 6.02), (.12, 6.08), (.12, 6.20), (0, 6.28)], w=w, caps=True, **DU)
            fries(g, w, m + q * 3.55 - 1.6, m + q * 3.55 + 1.6, 5.50, 6.0, .10, .46)
            for z in (.64, -.64):
                bogensaum(g, w, Op(m + q * 2.91 + z * 1.0, 1.05, 3.4, 3.85, 'arch', n=10), .10, .05) if not lmlib.GROB else None
    satteldach(g, w, m, 1.60, 8.28, 9.84, -2.3, 0, B, BK)
    for q in (-1, 1):
        a, e = (0, m - 1.45) if q < 0 else (m + 1.45, w.L)
        traufe(g, [w.xz(a), w.xz(e)], 7.76, 8.16, .22)
        t = x - xr
        g.dach(B, [punkt(w, a, 8.18, .24), punkt(w, e, 8.18, .24), punkt(w, e, 10.95, -t), punkt(w, a, 10.95, -t)], **BK)
        g.dach(B, [punkt(w, m + q * 1.45, 8.18, .24), punkt(w, m, 8.18, .24), punkt(w, m, 10.95, -t), punkt(w, m + q * 1.45, 10.95, -t)], **BK) if lmlib.FLACH else None
        g.dach(B, [punkt(w, m + q * 1.45, 9.60, -1.7), punkt(w, m, 9.60, -1.7), punkt(w, m, 10.95, -t), punkt(w, m + q * 1.45, 10.95, -t)], **BK) if not lmlib.FLACH else None
        # Schrägmauern mit Giebelchen und Aufsatz
        se = -.02 if q < 0 else w.L + .02
        u = W_(w.xz(se, -t), w.xz(se, 0)) if q < 0 else W_(w.xz(se, 0), w.xz(se, -t))
        u = u if u.n[0] @ (w.t[0] * q) > 0 else W_(u.xz(u.L), u.xz(0))
        D = [(0, 11.35), (t * .55, 9.3), (t, 8.45)]
        if abs(u.xz(0)[0] - xr) > .5:
            D = [(t - s_, y_) for s_, y_ in D[::-1]]
        giebelwand(g, u, D, UK, (), 0, S, **A)
        i = W_(u.xz(u.L, -.62), u.xz(0, -.62))
        giebelwand(g, i, [(u.L - s_, y_) for s_, y_ in D[::-1]], 7.9, (), 0, S, **A)
        for (s0, y0), (s1, y1) in zip(D[:-1], D[1:]):
            g.dach(S, [punkt(u, s0, y0 + .06, .10), punkt(u, s1, y1 + .06, .10), punkt(u, s1, y1 + .06, -.70), punkt(u, s0, y0 + .06, -.70)], **DU)
            fuge(g, S, [punkt(u, s0, y0 - .12, .10), punkt(u, s1, y1 - .12, .10), punkt(u, s1, y1 + .06, .10), punkt(u, s0, y0 + .06, .10)], (u.n[0][0], 0, u.n[0][1]), **DU)
        c = w.xz(.36 if q < 0 else w.L - .36, -.35)
        kreuzdach(g, c, .52, 7.9, 8.55, 9.35)
        c = (xr + .42, zr - q * 4.72)
        tabernakel(g, c, 10.3, 12.35, .42, scheiben=False)
    # Portal
    d = 2.0
    v = W_(w.xz(0, d), w.xz(w.L, d))
    y0 = 1.62
    F = [(m - 1.72, 4.52), (m, 6.05), (m + 1.72, 4.52)]
    o = Op(m, 1.98, y0, 2.90, 'arch', n=16)
    if lmlib.FLACH:
        giebelwand(g, v, F, UK, (), 0, S, **A)
        s_ = o.ss()
        g.between(v, s_, o.lo(s_), o.hi(s_), .05, 'TuerDunkel', **NN)
    else:
        g.sweep(S, [p for p in o.contour() if p[1] >= 2.9 - 1e-6], [(.32, 0), (.28, .08), (.20, .02), (.10, .06), (0, 0), (0, -.5)], w=v, plane='v', **HELL)
        giebelwand(g, v, F, 2.90, [Op(m, 1.98, 2.90, 2.90, 'arch', n=16)], 0, S, **A)
        g.scheibe(v, m, 5.02, [(.28, 0), (.26, .05), (.18, .02), (0, .05)], 10, S, **HELL)
        giebelkante(g, v, [(m - 1.95, 4.32), (m, 6.05), (m + 1.95, 4.32)], .30, .16, .6, S, age=.97)
        for q in (-1, 1):
            c = v.xz(m + q * 1.32, -.30)
            saeule(g, c, y0, 2.90, .24, segs=12, rot=True)
            Q = quadrat(c[0], c[1], .34)
            waende(g, Q, 2.88, 4.3, **A)
            g.poly(S, [(p, 2.88, r) for p, r in Q], n=(0, -1, 0), **SAND)
            waende(g, quadrat(c[0], c[1], .42), UK, y0, **dict(DU, age=.7))
            g.poly(S, [(p, y0, r) for p, r in quadrat(c[0], c[1], .42)], n=(0, 1, 0), **DU)
    for q in (-1, 1):                                        # Seitenwände der Portalvorhalle
        for a_, e_ in ((0, 1.3),):
            u = W_(w.xz(m + q * 1.62, a_ if q < 0 else e_), w.xz(m + q * 1.62, e_ if q < 0 else a_))
            g.rect(u, 0, u.L, UK, 4.5, 0, S, **A)
            if not lmlib.FLACH:
                i = W_(w.xz(m + q * 1.5, e_ if q < 0 else a_), w.xz(m + q * 1.5, a_ if q < 0 else e_))
                g.rect(i, 0, i.L, y0, 4.5, 0, S, **A)
                g.rect(v, m + q * 1.56 - .06, m + q * 1.56 + .06, y0, 4.5, -.7, S, **A)
    satteldach(g, w, m, 1.98, 4.30, 6.10, 0, d, S, DU)
    if not lmlib.FLACH:
        t_ = Op(m, 1.5, y0, 3.2, 'arch', n=10)
        s_ = t_.ss()
        g.between(w, s_, t_.lo(s_), t_.hi(s_), .02, 'TuerBraun', ash=0, age=.9)
    g.box(w, m - 1.7, m + 1.7, UK, y0, 0, d + .2, 'StufenSand', faces='flrt', ash=0, age=.5)
    for i in range(1, 6):
        g.box(v, m - 1.5, m + 1.5, UK, y0 - i * .27, .2, .2 + i * .36, 'StufenSand', faces='flrt', ash=0, age=.45)
    for q in (-1, 1):
        block(g, v, m + q * 1.78 - .26, m + q * 1.78 + .26, UK, 1.45, .1, 2.0, S, **DU)
    # seitliche Rundbauten
    for q, zc in ((1, 2.95), (-1, -11.45)):
        rundbau(g, (33.0, zc), q)


def rundbau(g, c, q):
    """niedriger halbrunder Eckbau vor der Ostfront mit Drillingsfenster und Ziegelkegel; q = 1 südlich, -1 nördlich"""
    n, r = 16, 2.35
    ring = lambda R_: [(c[0] + R_ * math.cos(t), c[1] + R_ * math.sin(t)) for t in np.radians(90 - 360 / n * (np.arange(n) - .5))]
    P = ring(r)
    for i, w in enumerate(seiten(P)):
        a = math.degrees(math.atan2(w.n[0][1], w.n[0][0]))
        a = (a + 180) % 360 - 180
        O = []
        if abs(a) < 30:
            O = reihe(g, w, [w.L / 2], .52, 2.50, 4.20 if abs(a) > 5 else 4.52, rand=False, tief=.3)
            if abs(a) < 5:
                for s in (0, w.L):
                    saeule(g, w.xz(s, .02), 2.45, 3.95, .10, segs=6, rot=True, w=w)
        g.panel(w, 0, w.L, UK, 5.3, O, 0, S, **A)
        fries(g, w, 0, w.L, 4.62, 5.06, .10, .46) if abs(a) < 120 else None
    sockel(g, P, closed=True)
    traufe(g, P, 5.12, 5.56, .20, closed=True)
    g.lathe(B, c, [(r + .32, 5.56), (.10, 7.62)], n, 360 / n / 2, 360 + 360 / n / 2, **BK)
    knopfspitze(g, c, 7.55, .75, .13)
    # Verbindungsbau zum Risalit
    z0, z1 = (c[1] - 2.0, c[1] + 2.35) if q > 0 else (c[1] - 2.35, c[1] + 2.0)
    zs = z1 if q > 0 else z0
    w = W_((26.0, zs), (33.0, zs)) if q > 0 else W_((33.0, zs), (26.0, zs))
    if q > 0:
        o = portal(g, w, 2.25, 1.95, 2.80, .10, stufen=1, tuer=False, tief=.5)
        O = [o] + reihe(g, w, [4.25, 5.15], .62, 1.75, 3.25)
        g.rect(w, 1.0, 3.5, UK, 4.2, -1.3, 'TuerBraun', ash=0, age=.9)
    else:
        O = reihe(g, w, [1.3, 2.3], .56, 1.9, 3.5, rand=False)
    g.panel(w, 0, w.L, UK, 5.3, O, 0, S, **A)
    fries(g, w, 0, w.L - .0, 4.62, 5.06, .10, .5)
    traufe(g, [w.xz(0), w.xz(w.L)], 5.12, 5.56, .20)
    zm = c[1]
    for s, z in ((1, z1 + .28), (-1, z0 - .28)):
        g.dach(B, [(25.6, 5.56, z), (33.0, 5.56, z), (33.0, 7.55, zm), (25.6, 7.55, zm)], **BK)
    if q < 0:
        nordostecke(g)


def nordostecke(g):
    """achteckiges Treppentürmchen mit Bogenportal an der Nordostecke"""
    c = (27.65, -14.40)
    P = acht(c, 1.42)
    for w in seiten(P):
        frei = w.n[0][1] < .3
        O = [bogenfenster(g, w, w.L / 2, .56, 5.72, 6.56, .09, .30, 0, 'GlasMilch', bank=.10)] if frei else []
        g.panel(w, 0, w.L, UK, 7.3, O, 0, S, **A)
    sims(g, P, 4.95, 5.42, .22, closed=True)
    traufe(g, P, 7.02, 7.44, .18, closed=True)
    dach_ring(g, B, [(acht(c, 1.68), 7.44), (acht(c, .10), 9.55)], **BK)
    knopfspitze(g, c, 9.5, .7, .13)
    v = W_((28.9, -15.95), (25.6, -15.95))
    giebelportal(g, v, 1.65, 1.58, 3.35, .20, 1.55, 4.55, 5.75, 2, .42, False)
    for a, b in (((28.8, -13.6), (28.8, -15.95)), ((25.7, -15.95), (25.7, -13.3))):
        w = W_(a, b)
        g.rect(w, 0, w.L, UK, 4.6, 0, S, **A)
    satteldach(g, v, 1.65, 1.65, 4.52, 5.80, -1.5, 0)
    # niedriger Anbau zwischen Querarm und Türmchen
    w = W_((25.7, -15.4), (PX + PB, -15.4))
    O = reihe(g, w, [1.35, 2.35], .56, 2.25, 3.80, rand=False)
    g.panel(w, 0, w.L, UK, 4.5, O, 0, S, **A)
    traufe(g, [w.xz(0), w.xz(w.L)], 4.12, 4.52, .20)
    g.dach(B, [(PX + PB, 4.56, -15.65), (25.7, 4.56, -15.65), (25.7, 6.9, ZN), (PX + PB, 6.9, ZN)], **BK)
    sockel(g, [w.xz(0), w.xz(w.L)])


# ---------------------------------------------------------------- Chor und Kapellen
def chor(g):
    rose_ = []
    for i, (a, b) in enumerate(zip(CH[:-1], CH[1:])):
        w = W_(a, b)
        m = w.L / 2
        if i in (0, 4):
            joch(g, a, b, unten=False, lis=.4)
            continue
        c = 10.90
        R = Op(m, 3.50, c - 1.75, c + 1.75, 'oval', n=20)
        F = reihe(g, w, [m + (j - 1) * 1.0 for j in range(3)] if i != 2 else [m + (j - 1.5) * 1.0 for j in range(4)], .62, 7.42, 8.42, glas='GlasMilch', tief=.3)
        if lmlib.FLACH:
            g.scheibe(w, m, c, [(2.2, .04), (1.75, .05)], 14, S, **HELL)
            g.scheibe(w, m, c, [(1.75, .06), (0, .061)], 12, 'GlasMilch', **NN)
            g.rect(w, 0, w.L, UK, 14.5, 0, S, **A)
            continue
        g.sweep(S, R.contour(), [(.72, 0), (.66, .12), (.48, .06), (.12, -.12), (0, -.18), (0, -.48)], w=w, plane='v', closed=True, **SAND)
        s = R.ss()
        g.between(w, s, R.lo(s) - .01, R.hi(s) + .01, -.46, 'GlasMilch', **NN)
        passkreis(g, w, m, c, 1.80, 6, -.30, .075)
        Z = [Op(m + q * 1.95, .52, 8.98, 9.50, 'oval', n=10) for q in (-1, 1)]
        for o in Z:
            feld(g, w, o, .12, S, **SAND)
        g.panel(w, 0, w.L, UK, 8.7, F, 0, S, **A)
        g.panel(w, 0, w.L, 8.7, 14.5, [R] + Z, 0, S, **A)
        fries(g, w, .7, w.L - .7, 13.32, 13.80, .10, .62)
        zahn(g, w, 0, w.L, 13.96, .20, .52, .18)
    traufe(g, CH[0:6], 14.14, YT, .30)
    for i in (1, 2, 3, 4):                                   # Strebepfeiler mit Aufsätzen
        p = np.array(CH[i])
        n = np.array([p[0] + 12.84, (p[1] - 13.2)])
        n = n / np.linalg.norm(n)
        t = np.array([-n[1], n[0]])
        q0 = p + n * .0
        w = W_(tuple(q0 - (-n[1], n[0]) * np.array(1.0) * -1), tuple(q0 + (-n[1], n[0]) * np.array(1.0) * -1))
        w = w if w.n[0] @ n > 0 else W_(w.xz(w.L), w.xz(0))
        pfeiler(g, w, 1.0, 1.05, [(UK, 8.5, 1.25), (9.3, 12.2, .85)], 13.0)
        c = tuple(p + n * .12)
        waende(g, quadrat(c[0], c[1], .56), 14.2, 15.35, **DU)
        g.poly(S, [(x, 14.2, z) for x, z in quadrat(c[0], c[1], .56)], n=(0, -1, 0), **DU)
        g.sweep(S, quadrat(c[0], c[1], .56), [(0, 15.1), (.12, 15.22), (.12, 15.36), (-.16, 15.6)], closed=True, **DU)
        waende(g, quadrat(c[0], c[1], .40), 15.5, 16.4, **DU)
        g.sweep(S, quadrat(c[0], c[1], .40), [(0, 16.3), (.17, 16.42), (.17, 16.62), (-.30, 17.0)], closed=True, **DU)
        g.poly(S, [(x, 16.99, z) for x, z in quadrat(c[0], c[1], .12)], n=(0, 1, 0), **DU)
        speier(g, tuple(p), math.degrees(math.atan2(n[1], n[0])), 14.35, 1.0, .45)
    # Dachreiterkreuz am Chorfirst
    for c in ((-19.10, 19.05), (-6.90, 19.0)):
        kapelle(g, c)
    sakristei(g)


def kapelle(g, c):
    """achteckige Kapelle neben dem Chor mit Zwillingsfenstern und Ziegelzelt"""
    P = acht(c, 3.90)
    for w in seiten(P):
        aussen = (w.n[0][0] * (c[0] + 12.95) > -.2 and w.n[0][1] > -.8) or w.n[0][1] > .9
        aussen = aussen and not (w.n[0][0] * (c[0] + 12.95) < 0 and w.n[0][1] < .9)
        m = w.L / 2
        O = reihe(g, w, [m - .5, m + .5], .60, 1.42, 3.10) if aussen else []
        g.panel(w, 0, w.L, UK, 4.3, O, 0, S, **A)
        if aussen:
            zahn(g, w, 0, w.L, 3.60, .16, .36, .14)
    sockel(g, P, closed=True)
    traufe(g, P, 3.86, 4.36, .26, closed=True)
    e = 1 / math.cos(math.pi / 8)
    dach_ring(g, B, [(acht(c, 4.20), 4.38), (acht(c, .10), 8.35)], **BK)
    knopfspitze(g, c, 8.3, .7, .13)
    for i in range(8):
        t = math.radians(22.5 + 45 * i)
        o = np.array([math.cos(t), math.sin(t)])
        if o[1] < -.8 or (o[0] * (c[0] + 12.95) < -.3 and o[1] < .8):
            continue
        p = np.array(c) + o * (3.90 * e)
        w = W_(tuple(p - np.array([o[1], -o[0]]) * -1.0), tuple(p + np.array([o[1], -o[0]]) * -1.0))
        w = w if w.n[0] @ o > 0 else W_(w.xz(w.L), w.xz(0))
        w = W_(w.xz(0, -.25), w.xz(w.L, -.25))
        strebchen(g, w, 1.0, .62, .62, 3.05, 3.95)
        g.tube(B, [(c[0] + 4.20 * e * o[0], 4.42, c[1] + 4.20 * e * o[1]), (c[0] + .1 * o[0], 8.36, c[1] + .1 * o[1])], .085, 5, **BK) if not lmlib.GROB else None
        hakenziegel(g, [(c[0] + 4.20 * e * o[0], 4.42, c[1] + 4.20 * e * o[1]), (c[0] + .1 * o[0], 8.36, c[1] + .1 * o[1])], tuple(o))


def strebchen(g, w, s, b, vor, y1, yg):
    """niedriger Strebepfeiler mit Giebelköpfchen"""
    Q = [w.xz(s - b / 2, 0), w.xz(s - b / 2, vor), w.xz(s + b / 2, vor), w.xz(s + b / 2, 0)]
    for i in range(3):
        v = W_(Q[i], Q[i + 1])
        g.rect(v, 0, v.L, UK, y1, 0, S, **A)
    v = W_(Q[1], Q[2])
    giebelwand(g, v, [(-.08, y1), (b / 2, yg), (b + .08, y1)], y1 - .10, (), .06, S, **DU)
    P = lambda a, y, d: punkt(w, s + a, y, d)
    for q in (-1, 1):
        g.dach(S, [P(q * (b / 2 + .08), y1 - .02, vor + .06), P(0, yg, vor + .06), P(0, yg, 0), P(q * (b / 2 + .08), y1 - .02, 0)], **DU)
        fuge(g, S, [P(q * b / 2, y1 - .10, vor + .06), P(q * (b / 2 + .08), y1 - .02, vor + .06), P(q * (b / 2 + .08), y1 - .02, 0), P(q * b / 2, y1 - .10, 0)], (w.t[0][0] * q, -.5, w.t[0][1] * q), **DU)


def sakristei(g):
    """niedrige Sakristei vor dem Chorhaupt, dreiseitig geschlossen"""
    V = [(-15.70, 20.4), (-15.70, 27.36), (-14.46, 28.95), (-11.36, 28.92), (-10.07, 27.37), (-10.06, 20.4)]
    for i, (a, b) in enumerate(zip(V[:-1], V[1:])):
        w = W_(a, b)
        m = w.L / 2
        O = []
        if i == 2:
            O = reihe(g, w, [m - .92, m, m + .92], .60, 1.72, 3.12)
        elif i in (1, 3):
            O = reihe(g, w, [m], .60, 1.72, 3.12, rand=False)
        g.panel(w, 0, w.L, UK, 5.2, O, 0, S, **A)
        fries(g, w, .1, w.L - .1, 4.30, 4.76, .10, .48)
    sockel(g, V)
    traufe(g, V, 4.82, 5.24, .24)
    sp = (-12.90, 25.6)
    f = 8.75
    A_ = [(p[0] + (.26 if p[0] > -12.9 else -.26), p[1] + (.26 if p[1] > 28 else .08)) for p in V]
    y = 5.24
    for i, (a, b) in enumerate(zip(A_[:-1], A_[1:])):
        if i in (0, 4):
            n = 20.45
            hin = [(a[0], y, a[1]), (b[0], y, b[1])]
            g.dach(B, hin + ([(sp[0], f, sp[1]), (sp[0], f, n)] if i == 0 else [(sp[0], f, n), (sp[0], f, sp[1])]), **BK)
        else:
            g.dach(B, [(a[0], y, a[1]), (b[0], y, b[1]), (sp[0], f, sp[1])], **BK)
    if not lmlib.GROB:
        for p in A_[1:-1]:
            g.tube(B, [(p[0], y + .04, p[1]), (sp[0], f, sp[1])], .085, 5, **BK)
            o = np.subtract(p, sp) / math.dist(p, sp)
            hakenziegel(g, [(p[0], y + .04, p[1]), (sp[0], f, sp[1])], tuple(o))
    knopfspitze(g, sp, f - .05, .8, .13)
    for q in (-1, 1):                                        # seitliche Verbinder
        a, b = (-17.6, -15.7) if q < 0 else (-10.06, -8.2)
        w = W_((a, 25.80), (b, 25.80))
        O = reihe(g, w, [w.L / 2], .56, 1.6, 3.0, rand=False)
        g.panel(w, 0, w.L, UK, 4.4, O, 0, S, **A)
        traufe(g, [(a, 25.80), (b, 25.80)], 4.05, 4.42, .18, kupfer=False)
        g.dach(B, [(a, 4.42, 26.0), (b, 4.42, 26.0), (b, 5.9, 23.0), (a, 5.9, 23.0)], **BK)
        u = W_((a, 23.0), (a, 25.80)) if q < 0 else W_((b, 25.80), (b, 23.0))
        giebelwand(g, u, [(0, 5.9), (2.8, 4.52)] if q < 0 else [(0, 4.52), (2.8, 5.9)], UK, (), 0, S, **A)


# ---------------------------------------------------------------- Ostapsis
def apsisring(r, w0=0.0, w1=180.0, n=5):
    """halbes Zehneck um AC mit dem Innenhalbmesser r, von West über Süd nach Ost"""
    e = r / math.cos(math.radians(18))
    return [(AC[0] + e * math.cos(t), AC[1] + e * math.sin(t)) for t in np.radians(np.linspace(180, 0, n + 1))]


def apsis(g):
    P = apsisring(4.85)
    e = 4.85 / math.cos(math.radians(18))
    for a, b in zip(P[:-1], P[1:]):
        w = W_(a, b)
        O = [grossfenster(g, w, w.L / 2, b=1.44, top=9.80, yr=11.0, r=.86, br=2.08)]
        g.panel(w, 0, w.L, 4.6, 14.4, O, 0, S, **A)
        fries(g, w, .3, w.L - .3, 12.90, 13.42, .11, .62)
        zahn(g, w, 0, w.L, 13.86, .20, .52, .18)
    traufe(g, P, 14.02, 14.56, .30)
    for i in range(1, 5):                                    # Pfeiler an den Kanten
        o = np.subtract(P[i], AC) / math.dist(P[i], AC)
        w = W_(tuple(np.array(P[i]) - np.array([-o[1], o[0]])), tuple(np.array(P[i]) + np.array([-o[1], o[0]])))
        w = w if w.n[0] @ o > 0 else W_(w.xz(w.L), w.xz(0))
        w = W_(w.xz(0, -.12), w.xz(w.L, -.12))
        pfeiler(g, w, 1.0, .72, [(4.6, 8.7, .92), (9.3, 12.0, .60)], 12.9)
        speier(g, P[i], math.degrees(math.atan2(o[1], o[0])), 14.24, .95, .35)
    # Umgang
    U = apsisring(7.35)
    U = [(U[0][0], ZS)] + U[1:-1] + [(U[-1][0], ZS)]
    for i, (a, b) in enumerate(zip(U[:-1], U[1:])):
        w = W_(a, b)
        m = w.L / 2
        O = reihe(g, w, [m - .52, m + .52], .64, 1.35, 2.75)
        g.panel(w, 0, w.L, UK, 4.2, O, 0, S, **A)
        fries(g, w, .45, w.L - .45, 3.28, 3.74, .10, .52)
    sockel(g, U)
    traufe(g, U, 3.80, 4.24, .24)
    A_, I = apsisring(7.62), apsisring(4.80)
    A_ = [(A_[0][0], ZS)] + A_[1:-1] + [(A_[-1][0], ZS)]
    for i in range(5):
        g.dach(B, [(A_[i][0], 4.26, A_[i][1]), (A_[i + 1][0], 4.26, A_[i + 1][1]), (I[i + 1][0], 6.0, I[i + 1][1]), (I[i][0], 6.0, I[i][1])], **BK)
    for i in range(1, 5):
        o = np.subtract(U[i], AC) / math.dist(U[i], AC)
        w = W_(tuple(np.array(U[i]) - np.array([-o[1], o[0]])), tuple(np.array(U[i]) + np.array([-o[1], o[0]])))
        w = w if w.n[0] @ o > 0 else W_(w.xz(w.L), w.xz(0))
        w = W_(w.xz(0, -.25), w.xz(w.L, -.25))
        strebchen(g, w, 1.0, .66, .62, 4.05, 5.0)
    # Anbau zwischen Umgang und Ostfront
    V = [(22.6, 7.2), (26.0, 7.2), (26.0, ZS)]
    w = W_(V[0], V[1])
    g.panel(w, 0, w.L, UK, 4.3, reihe(g, w, [2.0], .86, 1.60, 2.90, rand=False), 0, S, **A)
    w = W_(V[1], V[2])
    giebelwand(g, w, [(0, 4.3), (w.L, 5.85)], UK, (), 0, S, **A)
    sockel(g, V)
    traufe(g, V[:2], 3.92, 4.36, .22)
    g.dach(B, [(22.6, 4.36, 7.46), (26.1, 4.36, 7.46), (26.1, 5.95, ZS), (22.6, 5.95, ZS)], **BK)


def seiteneingang(g):
    """Eingang in der Südwand mit achteckigem Treppentürmchen"""
    z = 7.55
    V = [(4.35, ZS), (4.35, z), (9.85, z), (9.85, ZS)]
    for i, (a, b) in enumerate(zip(V[:-1], V[1:])):
        w = W_(a, b)
        if i == 1:
            o = portal(g, w, 1.65, 1.66, 2.35, .30, stufen=1, tief=.4)
            O = [o] + reihe(g, w, [4.2], .60, 1.5, 2.9, rand=False)
            g.panel(w, 0, w.L, UK, 4.0, O, 0, S, **A)
            g.box(w, .5, 2.8, UK, .30, -.4, .8, 'StufenSand', faces='flrt', ash=0, age=.45)
        else:
            g.rect(w, 0, w.L, UK, 4.0, 0, S, **A)
    sockel(g, [V[0], V[1], (V[1][0] + .5, z)])
    sockel(g, [(V[1][0] + 2.8, z), V[2], V[3]])
    g.sweep(S, V, [(0, 3.62), (.08, 3.70), (.20, 3.76), (.20, 3.92), (-.30, 4.5)], caps=True, **DU)
    g.dach(B, [(4.35, 4.3, z + .1), (9.85, 4.3, z + .1), (9.85, 5.75, ZS), (4.35, 5.75, ZS)], **BK)
    c = (6.10, 4.70)
    P = acht(c, 1.62)
    for w in seiten(P):
        s = w.n[0][1] > -.3
        O = [bogenfenster(g, w, w.L / 2, .58, 9.0, 9.80, .10, .30, 0, 'GlasMilch', bank=.12)] if s else []
        if s:
            saeule(g, w.xz(0, .0), 8.88, 10.02, .10, segs=6, rot=True, w=w)
        g.panel(w, 0, w.L, 4.0, 8.3, [bahn(g, w, w.L / 2, .36, 5.5, 6.75)] if w.n[0][1] > .9 else [], 0, S, **A)
        g.panel(w, 0, w.L, 8.3, 11.1, O, 0, S, **A)
    sims(g, P, 8.22, 8.72, .20, closed=True)
    traufe(g, P, 10.84, 11.28, .22, closed=True, kupfer=False)
    dach_ring(g, B, [(acht(c, 1.92), 11.28), (acht(c, .10), 13.55)], **BK)
    knopfspitze(g, c, 13.5, .7, .13)
    e = 1 / math.cos(math.pi / 8)
    for i in range(8):
        t = math.radians(22.5 + 45 * i)
        hakenziegel(g, [(c[0] + 1.92 * e * math.cos(t), 11.3, c[1] + 1.92 * e * math.sin(t)), (c[0] + .12 * math.cos(t), 13.5, c[1] + .12 * math.sin(t))], (math.cos(t), math.sin(t)))


# ---------------------------------------------------------------- Dächer
def E_(p, q, m, y=YD):
    return dachebene(p, q, y, math.degrees(math.atan(m)))


def dachkoerper():
    o = .30
    N = lambda m, z=ZN, y=YD: E_((9, z), (-9, z), m, y)
    Sd = lambda m, z=ZS, y=YD: E_((-9, z), (9, z), m, y)
    Ost = lambda m, x, y=YD: E_((x, 9), (x, -9), m, y)
    West = lambda m, x, y=YD: E_((x, -9), (x, 9), m, y)
    r = lambda x0, x1, z0, z1: [(x0, z1), (x1, z1), (x1, z0), (x0, z0)]
    m = 1.486
    a, b = ZN - o, ZS + o
    K = [
        (B, r(XW + .3, 3.75, a, b), [N(m), Sd(m), West(1.50, XW), Ost(1.88, 3.60)]),
        (B, r(7.85, XO - .3, a, b), [N(m), Sd(m), West(1.88, 8.0), Ost(1.52, XO)]),
        (B, r(-6.0, 17.0, a, b), [N(m, ZN, YD - .28), Sd(m, ZS, YD - .28)]),
        (B, r(XW + .3, -18.0, a, b), [N(1.28), Sd(1.28)]),
        (B, r(16.0, XO - .3, a, b), [N(1.28), Sd(1.28)]),
        # Vierung und Querarme
        (B, [(-20.35, 9.2), (-19.2, 11.2), (-5.9, 11.2), (-4.75, 9.2), (-4.75, -17.9), (-6.4, -19.8), (-18.6, -19.8), (-20.35, -17.9)],
         [Ost(1.755, -4.9), West(1.755, -20.2), N(1.57, -19.76), Sd(1.57, 11.08)]),
        (B, r(QX - QB - o, QX + QB + o, QN + .3, -15.0), [Ost(1.30, QX + QB), West(1.30, QX - QB)]),
        (B, [(p[0] + (.25 if p[0] > QX else -.25), p[1] + (.25 if p[1] > 20 else 0)) for p in CH],
         [E_(p, q, s) for p, q, s in ((CH[0], CH[1], 1.235), (CH[1], CH[2], 1.22), (CH[2], CH[3], 1.16), (CH[3], CH[4], 1.22), (CH[4], CH[5], 1.235))]),
        (B, r(PX - PB - o, PX + PB + o, PN + .3, -9.0), [Ost(1.20, PX + PB), West(1.20, PX - PB)]),
        # Apsis
        (B, r(AC[0] - 5.15, AC[0] + 5.15, -2.0, AC[1]), [Ost(1.19, AC[0] + 4.85), West(1.19, AC[0] - 4.85)]),
        # schmale Verbindungen
        (B, r(-26.1, -19.0, -16.82, ZN), [N(1.19, -16.82), Sd(1.19, ZN), West(1.4, -26.2)]),
        (B, r(-25.4, -19.0, ZS, 8.0), [N(1.19, ZS), Sd(1.19, 8.0), West(1.4, -25.5)]),
        (B, r(-6.0, -.05, ZS, 8.0), [N(1.19, ZS), Sd(1.19, 8.0), Ost(1.4, .05)]),
        # flaches Blechdach zwischen Westarm und Hauptturm, das Blech zieht sich am Langhausdach hoch
        (KU, r(-6.45, 1.0, -18.45, -11.0), [Ost(.36, .70)]),
        (KU, r(-7.6, -.6, -13.6, -9.75), [N(m)]),
    ]
    P = apsisring(4.85 + o)
    K.append((B, P, [E_(p, q, 1.19, YD - o * 1.19) for p, q in zip(P[:-1], P[1:])] + [(0, 0, 40)]))
    return K


def frei_():
    F = [quadrat(TX, TZ, 4.4)]
    F += [quadrat(*RT[k], RH - .04) for k in RT]
    F.append(acht((6.10, 4.70), 1.60))
    return F


def daecher(g):
    fl = lmlib.FLACH
    dachwerk(g, dachkoerper(), frei=frei_(), grat={B: B}, r=.10, schnitt=not fl, **BK)
    if lmlib.GROB == 0 and not fl:                           # Hakenziegel längs der Grate
        z = lambda x, zz, y: (x, y, zz)
        for x0, x1, q in ((XW, -21.45, -1), (XO, 16.5, 1), (3.60, -3.50, 1), (8.0, 15.05, -1)):
            for zz in (ZN, ZS):
                s = 1 if zz > 0 else -1
                hakenziegel(g, [z(x0, zz, YD + .1), z(x1, ZM, 28.45)], (q * .75, s * .66))
    knopfspitze(g, (-21.45, ZM), 28.35, 1.55, .24)
    knopfspitze(g, (-3.5, ZM), 28.35, 1.55, .24)
    dachreiter(g, (16.45, ZM), 36.8, 26.0)
    dachreiter(g, (-12.79, ZM), 38.7, 27.0)
    dachreiter(g, (-12.95, 13.48), 31.4, 19.6, 1.22, 'kreuz')
    kugel(g, (AC[0], AC[1] + .1), 21.15, .20, 'Gold', 6, **GA)
    goldkreuz(g, (AC[0], AC[1] + .1), 21.2, 24.2, .03)
    for x in (1.0, 9.8, 17.6):
        for q in (-1, 1):
            if q > 0 and x > 17:
                continue
            zz = ZS - (23.3 - YD) / 1.486 + .35 if q > 0 else ZN + (23.3 - YD) / 1.486 - .35
            gauben(g, x, 23.15, zz, q)


def kollision(g):
    g.kol(quadrat(TX, TZ, 4.9), 5.0, 39.0)
    for x in (-1, 1):
        for z in (-1, 1):
            if (x, z) != (1, 1):
                g.kol(quadrat(TX + x * 4.2, TZ + z * 4.2, 1.1), UK, 5.0)
    g.kol(quadrat(TX, TZ + 4.2, 5.3, 1.1), UK, 5.0)
    g.kol(quadrat(TX - 4.2, TZ, 1.1, 5.3), UK, 5.0)
    g.kol(acht(C, 3.4), 39.0, 66.0)
    g.kol([(XW, ZN), (XW, ZS), (XO, ZS), (XO, ZN)], UK, 22.0)
    g.kol([(QX - QB, QN - 1.9), (QX - QB, -13.0), (QX + QB, -13.0), (QX + QB, QN - 1.9)], UK, 7.0)
    g.kol([(QX - QB, QN), (QX - QB, -13.0), (QX + QB, -13.0), (QX + QB, QN)], UK, 17.0)
    g.kol([(PX - PB, PN), (PX - PB, -13.0), (PX + PB, -13.0), (PX + PB, PN)], UK, 16.0)
    g.kol([(5.3, -18.0), (5.3, -13.0), (12.0, -13.0), (12.0, -18.0)], UK, 5.5)
    g.kol([(PX - PB, PN - 2.6), (PX - PB, PN), (PX + PB, PN), (PX + PB, PN - 2.6)], UK, 5.0)
    g.kol([(-4.5, -18.5), (-4.5, -13.0), (.7, -13.0), (.7, -18.5)], UK, 16.0)
    for k in RT:
        g.kol(quadrat(*RT[k], RH), UK, 19.0)
        g.kol(acht(RR[k], 2.3), UK, 9.0)
    g.kol([CH[0], CH[1], CH[2], CH[3], CH[4], CH[5]], UK, 17.0)
    for c in ((-19.10, 19.05), (-6.90, 19.0)):
        g.kol(acht(c, 3.9), UK, 5.5)
    g.kol([(-15.70, 20.4), (-15.70, 27.36), (-14.46, 28.95), (-11.36, 28.92), (-10.07, 27.37), (-10.06, 20.4)], UK, 6.5)
    g.kol(apsisring(4.85), UK, 15.5)
    g.kol(apsisring(7.35), UK, 4.6)
    g.kol([(4.35, 4.0), (4.35, 7.55), (9.85, 7.55), (9.85, 4.0)], UK, 5.0)
    g.kol([(XO, 1.0), (33.2, 1.0), (33.2, -9.5), (XO, -9.5)], UK, 9.0)
    g.kol([(XO, 5.3), (34.5, 5.3), (35.3, 3.0), (34.5, .8), (XO, .8)], UK, 6.0)
    g.kol([(XO, -9.3), (34.5, -9.3), (35.3, -11.5), (34.5, -13.8), (XO, -13.8)], UK, 6.0)
    g.kol([(21.6, -15.9), (21.6, -13.0), (28.9, -13.0), (28.9, -15.9)], UK, 6.0)
    g.kol([(-33.35, ZM - 6.4), (-33.35, ZM + 6.4), (XW, ZM + 6.4), (XW, ZM - 6.4)], UK, 6.5)


def steinfarbe(Q, N):
    """Sandstein: große Wolken, unter Traufen und an Westseiten dunkler"""
    y = Q[:, 1]
    return .10 * np.sin(Q[:, 0] * .8 + y * .55) * np.sin(Q[:, 2] * .7 - y * .4) + .10 * np.clip((y - 15) / 8, 0, 1)


def turmfarbe(Q, N):
    """Turm: Nordseite brauner, Süden, Westen und Osten rußiger; nach oben zunehmend schwarz"""
    y = Q[:, 1]
    return .14 * np.clip((y - 24) / 20, 0, 1) - .14 * np.clip(-N[:, 2], 0, 1) * np.clip((44 - y) / 6, 0, 1) + .08 * np.sin(Q[:, 0] * 1.1 + y * .7) * np.sin(Q[:, 2] * 1.0 - y * .5)


NAMEN = {'SandMartin': 'SandGarnison', 'SandCotta': 'SandGarnison', 'ZiegelPetri': 'SaeuleGarnison', 'Gruenspan': 'BlechGarnison'}


def umbenennen(g):
    for k in list(g.ch):
        n = (k[0], NAMEN.get(k[1], k[1]))
        if n != k:
            g.ch.setdefault(n, []).extend(g.ch.pop(k))


def bau():
    raster, lmlib.RASTER = lmlib.RASTER, max(lmlib.RASTER, 7.0)   # 70 m langer Bau: gröberes Eckpunktraster der Wände
    g = Geo()
    langhaus(g)
    nordarm_west(g)
    nordarm_ost(g)
    fuellbauten(g)
    westfront(g)
    ostfront(g)
    chor(g)
    apsis(g)
    seiteneingang(g)
    turm(g)
    roter_turm(g, 'NW', (0, 2, 3), 3)
    roter_turm(g, 'SW', (0, 2, 3))
    roter_turm(g, 'SO', (0, 1), 1)
    rundtreppe(g, 'NW', 225)
    rundtreppe(g, 'SW', 135)
    rundtreppe(g, 'SO', 45)
    daecher(g)
    farbbild(g, S, steinfarbe)
    farbbild(g, T, turmfarbe)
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
    W, D, H, R_ = dict(ash=0, age=.36), dict(ash=0, age=.80), dict(ash=0, age=.72), dict(ash=0, age=.30)
    Z = 'DachreiterGarnison'
    dunkel = lambda w, s, y0, y1, b, d=.06: f.feld(w, [(s - b / 2, y0), (s + b / 2, y0), (s + b / 2, y1 - b * .4), (s, y1), (s - b / 2, y1 - b * .4)] if b > 1.45 else [(s - b / 2, y0), (s + b / 2, y0), (s + b / 2, y1 - .2), (s - b / 2, y1 - .2)], d, 'TuerDunkel', **FERN_GLAS)
    glas = lambda w, s, y0, y1, b, mat=GL, d=.06: f.feld(w, [(s - b / 2, y0), (s + b / 2, y0), (s + b / 2, y1 - .2), (s - b / 2, y1 - .2)], d, mat, **FERN_GLAS)
    # Hauptturm
    Q = quadrat(TX, TZ, 4.90)
    f.zug(Q, UK, 14.8, S, True, **W)
    f.zug(quadrat(TX, TZ, 4.80), 14.8, 20.9, S, True, ash=0, age=.46)
    f.helm(quadrat(TX, TZ, 5.1), 20.8, C, 22.1, .86, S, **D)
    P = quadrat(TX, TZ, 4.42)
    f.zug(P, 22.0, 39.4, T, True, ash=0, age=.46)
    f.kranz(P, 39.5, .40, .5, S, True, **D)
    for w in seiten(quadrat(TX, TZ, 4.90))[1:3]:
        f.feld(w, [(3.2, UK), (6.6, UK), (6.6, 4.4), (4.9, 6.0), (3.2, 4.4)], .05, 'TuerDunkel', **FERN_GLAS)
    for w in seiten(P):
        m = w.L / 2
        dunkel(w, m, 22.9, 27.2, 3.6)
        dunkel(w, m, 30.2, 36.0, 3.6)
        g.box(w, m - 2.55, m + 2.55, 28.0, 29.66, 0, .95, S, faces='flrt', **D)
        f.feld(w, [(m - 1.66, 39.3), (m + 1.66, 39.3), (m + 1.66, 42.9), (m - 1.66, 42.9)], .22, S, **W)
        f.scheibe(w, m, 40.36, 1.32, 'Zifferblatt', 6, .28, ash=0, age=0)
    for x in (-1, 1):
        for z in (-1, 1):
            c = (TX + x * 3.5, TZ + z * 3.5)
            f.zug(quadrat(*c, .82), 39.4, 42.4, S, True, **D)
            f.helm(quadrat(*c, .92), 42.4, c, 46.2, 0, S, **D)
    G = acht(C, 4.18)
    f.zug(G, 39.4, 48.3, T, True, **H)
    for w in seiten(G):
        m = w.L / 2
        dunkel(w, m, 45.1, 48.4, 1.4)
        f.feld(w, [(0, 48.3), (w.L, 48.3), (m, 50.4)], 0, T, **H)
    f.helm(G, 48.3, C, 50.5, .80, T, **H)
    for (a, y), (b, z) in zip([(3.36, 50.4), (1.95, 63.6), (1.80, 65.5)], [(1.74, 63.6), (1.95, 65.5), (.24, 75.9)]):
        f.helm(acht(C, a), y, C, z, b / a, T, **H) if a != b else f.zug(acht(C, a), y, z, T, True, **D)
    fernprofil(g, 'Gold', C, [(0, 76.2), (.70, 77.05), (0, 77.9)], 4, **GA)
    f.stab(C, 77.7, 81.5, .10, **GA)
    for w in (W_((TX - 2, TZ), (TX + 2, TZ)), W_((TX + 2, TZ), (TX - 2, TZ))):
        f.feld(w, [(1.1, 79.75), (2.9, 79.75), (2.9, 80.05), (1.1, 80.05)], .02, 'Gold', **GA)
    # rote Türme und Rundtreppen
    ring6 = lambda c, r: [(c[0] + r * math.cos(u), c[1] + r * math.sin(u)) for u in np.radians(-90 - 60 * np.arange(6))]
    for k in RT:
        c = RT[k]
        Q = quadrat(*c, RH)
        f.zug(Q, UK, 14.4, S, True, **W)
        f.helm(quadrat(*c, RH + .32), 14.3, c, 15.0, .80, S, **D)
        P = acht(c, 2.62)
        f.zug(P, 14.7, 19.5, S, True, **W)
        for w in seiten(P):
            dunkel(w, w.L / 2, 16.7, 19.2, 1.4)
            f.feld(w, [(0, 19.5), (w.L, 19.5), (w.L / 2, 21.2)], 0, S, **W)
        f.helm(acht(c, 2.62), 19.4, c, 29.0, 0, B, **R_)
        f.stab(c, 28.5, 32.7, .10, **GA)
        c = RR[k]
        P = ring6(c, 2.46)
        f.zug(P, UK, 8.7, S, True, **W)
        for w in seiten(P):
            if (w.n[0][1] < -.3 if k == 'NW' else w.n[0][1] > .3) or (abs(w.n[0][1]) < .3 and w.n[0][0] * (1 if k == 'SO' else -1) > 0):
                f.feld(w, [(.2, 6.25), (w.L - .2, 6.25), (w.L - .2, 7.4), (.2, 7.4)], .05, 'GlasMilch', **FERN_GLAS)
        f.helm(ring6(c, 2.75), 8.6, c, 12.5, 0, B, **R_)
    # Langhaus, Querarme, Chor, Apsis
    A0, A1 = (QX + QB, QN), (QX - QB, QN)
    B0, B1 = (PX + PB, PN), (PX - PB, PN)
    for V, y in (([(XW, ZS), (-25.5, ZS), (-25.5, 9.0)], YT), ([(.05, 9.0), (.05, ZS), (XO, ZS)], YT), ([(XO, ZN), (PX + PB, ZN), B0], YT), ([B1, (PX - PB, ZN), (.70, ZN)], YT),
                 ([(QX + QB, -17.0), A0], YT), ([A1, (QX - QB, -17.0)], YT), ([(-26.2, -17.0), (-26.2, ZN), (XW, ZN)], YT), (CH, YT), (apsisring(4.85), 14.5)):
        f.zug(V, UK, y, S, **W)
    f.zug([(.70, ZN), (.70, -18.0)], UK, 15.0, S, **W)
    f.zug([(-20.6, 13.9), (-19.0, 13.9)], UK, 14.6, S, **W)
    f.zug([(-6.6, 13.9), (-5.0, 13.9)], UK, 14.6, S, **W)
    f.zug([(.70, -18.4), (-6.5, -18.4)], UK, 14.6, S, **W)
    rg = dict(mat=S, k=W, rk=D, dick=.55, t=.05)
    m = (ZS - ZN) / 2
    w = W_((XW, ZN), (XW, ZS))
    f.giebel(w, m, [(m + .1, 27.15 - 1.295 * m), (0, 27.3)], UK, **rg)
    f.scheibe(w, m, 14.55, 2.7, GL, 10)
    f.feld(w, [(m - 3.0, 9.25), (m + 3.0, 9.25), (m + 3.0, 10.6), (m - 3.0, 10.6)], .06, 'GlasMilch', **FERN_GLAS)
    f.spitze(w.xz(m, -.2), 27.1, 29.9, .28)
    w = W_((XO, ZS), (XO, ZN))
    f.giebel(w, m, [(m + .1, 27.05 - 1.265 * m), (0, 27.2)], UK, **rg)
    f.spitze(w.xz(m, -.2), 27.0, 29.6, .45)
    for (a, e), yt, st, b, ry, r, rb, ys in (((A0, A1), 23.8, 1.36, QB, 13.0, 2.3, 2.5, 8.15), ((B0, B1), 21.35, 1.24, PB, 11.55, 1.85, 2.0, 7.1)):
        w = W_(a, e)
        f.giebel(w, b, [(b + .1, yt - st * b), (0, yt + .15)], UK, **rg)
        f.scheibe(w, b, ry, r, GL, 10)
        f.feld(w, [(b - rb, ys), (b + rb, ys), (b + rb, ys + 1.5), (b - rb, ys + 1.5)], .06, 'GlasMilch', **FERN_GLAS)
        f.spitze(w.xz(b, -.2), yt, yt + 2.6, .26)
    for x in (XW + .3, XO - .3):                             # Eckaufsätze und Strebepfeiler der Giebelseiten
        for q in (-1, 1):
            c = (x, ZM + q * 8.55)
            f.zug(quadrat(*c, .72), UK, 15.0, S, True, **W)
            f.spitze(c, 15.0, 18.9, .60)
    for X, b, z, h in ((QX, 6.45, QN + .3, 18.7), (PX, 4.55, PN + .2, 18.0)):
        for q in (-1, 1):
            c = (X + q * b, z)
            f.zug(quadrat(*c, .70 if X < 0 else .5), UK, 14.7, S, True, **W)
            f.spitze(c, 14.6, h, .55 if X < 0 else .42)
    for i, (a, b) in enumerate(zip(CH[:-1], CH[1:])):
        w = W_(a, b)
        if 0 < i < 4:
            f.scheibe(w, w.L / 2, 10.9, 1.7, 'GlasMilch', 8)
    for p in CH[1:5]:
        n = np.array([p[0] + 12.84, p[1] - 13.2])
        c = tuple(np.array(p) + n / np.linalg.norm(n) * .25)
        f.spitze(c, 14.4, 17.8, .55)
    P = apsisring(4.85)
    for a, b in zip(P[:-1], P[1:]):
        w = W_(a, b)
        glas(w, w.L / 2, 6.3, 12.0, 1.7)
    for a, b, X in (((XW, ZS), (-25.5, ZS), [2.45]), ((.05, ZS), (11.86, ZS), [1.98, 9.72]), ((21.56, ZS), (XO, ZS), [2.0]), ((XO, ZN), (PX + PB, ZN), [1.72]), ((-26.2, ZN), (XW, ZN), [2.15])):
        for s in X:
            glas(W_(a, b), s, 6.3, 11.7, 1.5)
    # niedrige Anbauten
    U = apsisring(7.35)
    U = [(U[0][0], ZS)] + U[1:-1] + [(U[-1][0], ZS)]
    f.zug(U, UK, 4.24, S, **W)
    I = apsisring(4.80)
    for i in range(5):
        g.dach(B, [(U[i][0], 4.24, U[i][1]), (U[i + 1][0], 4.24, U[i + 1][1]), (I[i + 1][0], 6.0, I[i + 1][1]), (I[i][0], 6.0, I[i][1])], **R_)
    dv = lambda x0, x1, za, ya, zb, yb: g.dach(B, [(x0, ya, za), (x1, ya, za), (x1, yb, zb), (x0, yb, zb)], **R_)
    f.zug([(4.35, ZS), (4.35, 7.55), (9.85, 7.55), (9.85, ZS)], UK, 4.3, S, **W)
    dv(4.35, 9.85, 7.65, 4.3, ZS, 5.75)
    f.zug([(5.3, ZN), (5.3, -17.75)][::-1], UK, 4.72, S, **W)
    f.zug([(PX - PB, -17.75), (5.3, -17.75)], UK, 4.72, S, **W)
    dv(5.3, PX - PB, -18.0, 4.72, ZN, 5.85)
    for c, r, y0, y1, a in (((-31.62, ZM - 6.25), 1.45, 10.5, 13.6, 1.72), ((-31.62, ZM + 6.25), 1.45, 10.5, 13.6, 1.72), ((6.10, 4.70), 1.62, 11.2, 14.1, 1.92), ((27.65, -14.40), 1.42, 7.4, 10.1, 1.68), ((33.0, 2.95), 2.35, 5.5, 8.2, 2.66), ((33.0, -11.45), 2.35, 5.5, 8.2, 2.66),
                            ((-19.10, 19.05), 3.9, 4.3, 8.8, 4.2), ((-6.90, 19.0), 3.9, 4.3, 8.8, 4.2)):
        n = 6 if r > 2 else 4
        ring = lambda q: [(c[0] + q * math.cos(u), c[1] + q * math.sin(u)) for u in np.radians(-90 - 360 / n * (np.arange(n) + (.5 if n == 4 else 0)))]
        e = 1.08 if n > 4 else 1.25
        f.zug(ring(r * e), UK, y0, S, True, **W)
        f.helm(ring(a * e), y0 - .04, c, y1, 0, B, **R_)
    V = [(-15.70, 20.4), (-15.70, 27.36), (-14.46, 28.95), (-11.36, 28.92), (-10.07, 27.37), (-10.06, 20.4)]
    f.zug(V, UK, 5.24, S, **W)
    sp = (-12.90, 25.6)
    for i, (a, b) in enumerate(zip(V[:-1], V[1:])):
        q = [(a[0], 5.2, a[1]), (b[0], 5.2, b[1])] + ([(sp[0], 8.75, sp[1])] if 0 < i < 4 else [(sp[0], 8.75, sp[1]), (sp[0], 8.75, 20.45)] if i == 0 else [(sp[0], 8.75, 20.45), (sp[0], 8.75, sp[1])])
        g.dach(B, q, **R_)
    # Westvorhalle, drei Portale, Vorhalle Ost
    w = W_((-33.35, ZM - 6.4), (-33.35, ZM + 6.4))
    f.zug([(XW, ZM - 6.4), w.xz(0), w.xz(w.L), (XW, ZM + 6.4)], UK, 5.7, S, **W)
    g.dach(B, [(-33.65, 5.7, ZM - 6.4), (-33.65, 5.7, ZM + 6.4), (XW, 7.85, ZM + 6.4), (XW, 7.85, ZM - 6.4)], **R_)
    f.giebel(w, w.L / 2, [(2.1, 5.7), (0, 7.8)], UK, d=1.35, dick=1.35, mat=S, k=W, rk=D, t=.05)
    dunkel(w, w.L / 2, 1.4, 5.3, 2.1, 1.42)
    w = W_(A0, A1)
    for q in (-1, 0, 1):
        s = QB + q * 4.56
        f.giebel(w, s, [(2.28, 4.6), (1.75, 4.8), (0, 6.36)], UK, d=1.95, dick=1.95, mat=S, k=W, rk=D, t=.05)
        dunkel(w, s, .3, 4.3, 2.0, 2.0)
    g.dach(S, [w.xz(QB - 6.8, 1.8)[:1] + (4.7,) + w.xz(QB - 6.8, 1.8)[1:], w.xz(QB + 6.8, 1.8)[:1] + (4.7,) + w.xz(QB + 6.8, 1.8)[1:], w.xz(QB + 6.8)[:1] + (7.6,) + w.xz(QB + 6.8)[1:], w.xz(QB - 6.8)[:1] + (7.6,) + w.xz(QB - 6.8)[1:]], **D)
    f.zug([(PX + PB - .2, PN), (PX + PB - .2, PN - 2.6), (PX - PB + .2, PN - 2.6), (PX - PB + .2, PN)], UK, 4.0, S, **W)
    dv(PX - PB, PX + PB, PN - 2.8, 4.0, PN, 5.55)
    w = W_(B0, B1)
    f.giebel(w, PB - 1.15, [(1.95, 4.4), (0, 6.3)], UK, d=2.65, dick=2.6, mat=S, k=W, rk=D, t=.05)
    dunkel(w, PB - 1.15, .2, 3.8, 2.0, 2.72)
    zr, b = -4.27, 5.18
    f.zug([(XO, zr + b), (29.4, zr + b)], UK, 14.9, S, **W)
    f.zug([(29.4, zr - b), (XO, zr - b)], UK, 14.9, S, **W)
    w = W_((29.4, zr + b), (29.4, zr - b))
    f.giebel(w, b, [(b, 15.2), (0, 22.1)], UK, **rg)
    f.scheibe(w, b, 13.05, 1.5, 'GlasMilch', 8)
    f.spitze(w.xz(b, -.2), 22.0, 24.2, .26)
    for q in (-1, 1):
        g.dach(B, [(XO - .3, 14.7, zr + q * 5.35), (29.0, 14.7, zr + q * 5.35), (29.0, 21.7, zr), (XO - .3, 21.7, zr)], **R_)
        f.spitze(w.xz(b + q * 4.68, -.2), 14.9, 18.2, .5)
    f.zug([(29.4, zr + 5.2), (33.2, zr + 5.2), (33.2, zr - 5.2), (29.4, zr - 5.2)], UK, 8.15, S, **W)
    g.dach(B, [(33.4, 8.15, zr + 5.2), (33.4, 8.15, zr - 5.2), (29.4, 10.95, zr - 5.2), (29.4, 10.95, zr + 5.2)], **R_)
    for q in (-1, 1):
        w = W_((29.4, zr + q * 5.2), (33.2, zr + q * 5.2)) if q > 0 else W_((33.2, zr + q * 5.2), (29.4, zr + q * 5.2))
        f.feld(w, [(0, 8.1), (3.8, 8.1), (0, 11.3)] if q > 0 else [(0, 8.1), (3.8, 8.1), (3.8, 11.3)], 0, S, **W)
    w = W_((33.2, zr + 5.2), (33.2, zr - 5.2))
    f.feld(w, [(.9, 6.3), (9.5, 6.3), (9.5, 7.4), (.9, 7.4)], .05, GL, **FERN_GLAS)
    f.giebel(w, 5.2, [(1.95, 4.4), (0, 6.1)], UK, d=2.0, dick=2.0, mat=S, k=W, rk=D, t=.05)
    dunkel(w, 5.2, 1.5, 3.9, 2.0, 2.06)
    # Verbinder der Rundbauten
    for z0, z1 in ((.95, 5.3), (-13.8, -9.45)):
        for a, e in (((25.6, z1), (33.0, z1)), ((33.0, z0), (25.6, z0))):
            f.zug([a, e], UK, 5.5, S, **W)
        for z in (z0 - .2, z1 + .2):
            g.dach(B, [(25.6, 5.5, z), (33.0, 5.5, z), (33.0, 7.6, (z0 + z1) / 2), (25.6, 7.6, (z0 + z1) / 2)], **R_)
    # Dachreiter
    for c, h, y0 in (((16.45, ZM), 36.8, 26.5), ((-12.79, ZM), 38.7, 27.0), ((-12.95, 13.48), 31.4, 20.0)):
        yb = h - 9.25
        f.helm(quadrat(*c, 1.45), y0, c, yb, .78, Z, **FERN_STEIN)
        f.zug(quadrat(*c, 1.05), yb, yb + 2.4, Z, True, ash=0, age=1)
        f.helm(quadrat(*c, 1.30), yb + 2.3, c, h, 0, Z, **FERN_STEIN)
        f.stab(c, h - .1, h + 2.4, .08, **GA)
    dachwerk(g, dachkoerper(), schnitt=False, **R_)
    farbbild(g, S, steinfarbe)
    ohne_entartete(g)
    umbenennen(g)
    f.ende()
    return g
