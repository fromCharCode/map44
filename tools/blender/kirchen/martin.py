"""Martin-Luther-Kirche Dresden, Äußere Neustadt, Martin-Luther-Platz (Giese & Weidner, 1883 bis 1887): Sandsteinbau in Formen zwischen Romanik und
Gotik mit steinernem Westturm, Treppentürmen über den Westkapellen, Querhaus, runder Apsis und zwei Chorflankentürmen.

Rahmen: x nach Osten längs der Kirche, z nach Süden, z = 0 ist die Kirchenachse, y über 3,00. Turm im Westen (-x).
Grundriss und Dachformen aus LoD2 (DESNATPU1000GBez) und DOM1, Höhen aus sechs gelösten Fotokameras (±0,2 bis 0,4 m, Turmspitze ±1 m).
Die Nordseite ist nach dem Foto von Nordwesten das Spiegelbild der Südseite. Nicht belegt: Fenster und Türen an der Südseite der Choranbauten,
heutiger Efeustand (2004 und 2013 am Unterbau, nicht gebaut); die Figuren der Turmspitze stehen nur im Umriss.
"""
import kirchenlib
from kirchenlib import *
from blasewitz import fuge, prisma, block, absatz, speier
from blasewitz import plan as plan_
from briesnitz import weiter
from petri import rosette

INFO = {"file": "martin.glb", "x": 1899.905, "z": -1495.950, "y": 3.0, "yaw": -22.482, "teilhoehe": 30.0, "zelle": 80.0, "boden": -.1, "glied": .10,
        "notes": "Martin-Luther-Kirche: steinerner Westturm mit Uhrgiebeln und Helmumgang, Treppentürme, Querhaus mit Radfenster, runde Apsis, Chorflankentürme"}
S, D, GL, KU, EI = 'SandMartin', 'Schiefer', 'GlasKirche', 'Gruenspan', 'Eisen'
UK = -1.2
A, SAND, HELL, DU = dict(ash=1.0, age=.50), dict(ash=0.0, age=.52), dict(ash=0.0, age=.06), dict(ash=0.0, age=.84)
AT, AO = dict(ash=1.0, age=.64), dict(ash=1.0, age=.30)       # Turm dunkler, Ostgiebel heller als das Schiff (Fotos 2004 und 2021)
SCH = dict(ash=1.0, age=.38)
KK = dict(ash=0, age=.35)
ROT = ('ZiegelPetri', dict(ash=0, age=.86))                  # rötliche Säulenschäfte
NN = dict(ash=0, age=0)

TX, TZ = -22.315, .25                                       # Turmachse; der Turm steht nach sechs Fotokameras 0,25 m südlich der Kirchenachse
C = (TX, 0.0)
HK, RK, BK = 3.70, 4.43, 2.47                                # Glockengeschoss: Ecke, Pfeilerfront, innere Pfeilerkante
DY = 43.10                                                   # Boden des Turmumgangs
XK, ZK, KX1 = -22.50, 11.50, -17.75                          # Westkapelle: Wände des Obergeschosses, Ostende
TC, TA = (-19.85, 8.45), 2.0                                 # Treppenturm
ZN, ZA = 7.18, 10.95                                         # Mittelschiff, Seitenschiff
QX, QB, QZ = 3.535, 7.175, 13.30                             # Querhaus: Achse, halbe Breite, Giebelwand
XO, XA, RA, RU = 14.71, 19.72, 6.03, 8.23                    # Ostgiebel, Mitte der Apsis, Halbmesser oben und unten
FT = (11.735, 8.60)                                          # Chorflankenturm


# ---------------------------------------------------------------- Helfer
def plan(a, r, b0, b1):
    return plan_(a, r, b0, b1, C)


def waende(g, P, y0, y1, ohne=(), mat=S, **k):
    for i in range(len(P)):
        if i not in ohne and math.dist(P[i], P[(i + 1) % len(P)]) > 1e-3:
            v = Wand([P[i], P[(i + 1) % len(P)]])
            g.rect(v, 0, v.L, y0, y1, 0, mat, **(k or A))


def platten(g, P, ya, Q, ye, n=4, mat=S, ohne=(), **k):
    """Wasserschlag aus n Lagen von Steinplatten zwischen zwei Umrissen gleicher Punktzahl"""
    k = k or DU
    if lmlib.GROB:
        n = 1
    P, Q = np.array(P, float), np.array(Q, float)
    h = (ye - ya) / n
    m = len(P)
    for i in range(n):
        a, b = P + (Q - P) * i / n, P + (Q - P) * (i + 1) / n
        y = ya + h * i
        for j in range(m):
            if j in ohne:
                continue
            e = (j + 1) % m
            if n > 1 and np.linalg.norm(a[e] - a[j]) > 1e-3:
                v = Wand([tuple(a[j]), tuple(a[e])])
                g.rect(v, 0, v.L, y, y + h * .42, 0, mat, **k)
            q = [(a[j][0], y + (h * .42 if n > 1 else 0), a[j][1]), (a[e][0], y + (h * .42 if n > 1 else 0), a[e][1]), (b[e][0], y + h, b[e][1]), (b[j][0], y + h, b[j][1])]
            q = [p for u, p in enumerate(q) if math.dist(p, q[u - 1]) > 1e-4]
            if len(q) > 2:
                n_ = np.array([a[e][1] - a[j][1], 0, a[j][0] - a[e][0]]) if np.linalg.norm(a[e] - a[j]) > 1e-3 else np.array([b[e][1] - b[j][1], 0, b[j][0] - b[e][0]])
                fuge(g, mat, q, -n_ / max(np.linalg.norm(n_), 1e-6) + (0, .01, 0), **k)


def sims(g, pfad, y0, y1, aus, w=None, closed=False, k=DU, mat=S):
    """Gesims: Kehle, Platte, Wasserschlag"""
    h = y1 - y0
    g.sweep(mat, pfad, [(0, y0), (aus * .35, y0 + h * .12), (aus * .55, y0 + h * .34), (aus * .92, y0 + h * .42), (aus, y0 + h * .48), (aus, y0 + h * .74), (0, y1)], w=w, closed=closed, caps=not closed, **k)


def fries(g, w, s0, s1, y0, y1, aus=.14, teil=.58):
    """Rundbogenfries: weite Hängebögen auf kleinen Kragsteinen vor der glatten Wand"""
    if lmlib.FLACH:
        return
    k = dict(ash=0, age=.55)
    if lmlib.GROB:
        g.box(w, s0, s1, y0 + .35 * (y1 - y0), y1, 0, aus, S, faces='fb', **k)
        return
    n = max(1, int(round((s1 - s0) / teil)))
    b = (s1 - s0) / n
    r = min(b * .37, y1 - y0 - .14)
    gr, g.grp = g.grp, 'nah'
    O = [Op(s0 + (i + .5) * b, 2 * r, y0, y1 - r - .10, 'arch', n=6) for i in range(n)]
    g.panel(w, s0, s1, y0, y1, O, aus, S, **k)
    for o in O:
        g.sweep(S, o.contour(w.ds), [(0, aus), (0, 0)], w=w, plane='v', **DU)
    E = [s0] + [q for o in O for q in (o.a, o.b)] + [s1]
    for a, e in zip(E[::2], E[1::2]):
        g.box(w, a, e, y0 - .09, y0, 0, aus * .8, S, faces='flrb', **k)
    for a, f in ((s0, 'l'), (s1 - .01, 'r')):
        g.box(w, a, a + .01, y0, y1, 0, aus + .001, S, faces=f, **k)
    g.grp = gr


def rinne(g, pfad, y, d=.24):
    """Kupferrinne vor der Traufe: d = Ausladung des Gesimses, y = dessen Oberkante"""
    g.sweep(KU, pfad, [(d - .06, y - .01), (d + .08, y), (d + .17, y + .07), (d + .17, y + .17), (d + .10, y + .17), (d + .06, y + .12), (d - .06, y + .12)], caps=True, **KK)


def traufe(g, pfad, y0, y1, aus, w=None, closed=False, kupfer=True):
    """Traufgesims mit ebener Oberkante, darauf die Rinne"""
    h = y1 - y0
    g.sweep(S, pfad, [(0, y0), (aus * .35, y0 + h * .14), (aus * .55, y0 + h * .40), (aus * .92, y0 + h * .50), (aus, y0 + h * .58), (aus, y1), (-.10, y1)], w=w, closed=closed, caps=not closed, **DU)
    if kupfer:
        rinne(g, pfad if w is None else [w.xz(*p) for p in pfad], y1, aus)


def fallrohr(g, w, s, y0, y1, d=.13):
    if not lmlib.GROB:
        gr, g.grp = g.grp, 'nah'
        g.tube(KU, [punkt(w, s, y1, d + .10), punkt(w, s, y1 - .35, d), punkt(w, s, y0, d)], .065, 6, **KK)
        g.grp = gr


def bogenfenster(g, w, c, br, y0, ys, weit=.36, tief=.46, licht=.13, glas=GL, mass=None, quer=0, k=SAND, bank=.22, d=0.0):
    """Rundbogenfenster: gekehltes Gewände, helle innere Fasche, Bleiglas; liefert den Ausschnitt für die Wand"""
    o = Op(c, br, y0, ys, 'arch', n=13 if br > 1.2 else 8)
    if lmlib.FLACH:
        a = weiter(o, licht)
        s = a.ss(w.ds)
        g.between(w, s, a.lo(s), a.hi(s), d + .05, S, **(HELL if licht else k))
        s = o.ss(w.ds)
        g.between(w, s, o.lo(s), o.hi(s), d + .09, glas, **NN)
        o.flach = True
        return o
    a = weiter(o, weit)
    a.y0 = y0 - bank
    bahn = [(o.a, a.y0)] + o.contour(w.ds)[1:-1] + [(o.b, a.y0)]
    m = licht + (weit - licht) * .55
    g.sweep(S, bahn, [(weit, 0), (weit - .05, -.05), (m + .03, -.07), (m, -.17), (licht + .03, -.19), (licht, -.26)], w=w, plane='v', base=d, **k)
    g.sweep(S, bahn, [(licht, -.26), (0, -.29), (0, -tief)] if licht else [(0, -.26), (0, -tief)], w=w, plane='v', base=d, **(HELL if licht else k))
    s = o.ss(w.ds)
    g.between(w, s, o.lo(s) - .02, o.hi(s) + .01, d - tief + .02, glas, **NN)
    P = lambda s_, y, q: punkt(w, s_, y, d + q)
    n = max(1, int(math.ceil((a.b - a.a) / w.ds)))
    for i in range(n):
        u, v = (a.a + (a.b - a.a) * (i + t) / n for t in (0, 1))
        g.dach(S, [P(u, a.y0, .0), P(v, a.y0, .0), P(v, y0 + .01, -tief + .02), P(u, y0 + .01, -tief + .02)], **DU)
    if lmlib.GROB:
        return a
    gr, g.grp = g.grp, 'nah'
    z = d - tief + .05
    if mass == 'zwei':                                       # helle Steinplatte: zwei Rundbogenbahnen, darüber ein Dreipass
        ya, s = ys - .60, o.ss(w.ds)
        bo = [Op(c + q * br * .245, br * .40, ya, ys - .42, 'arch', n=10) for q in (-1, 1)]
        kr = Op(c, br * .42, ys + br * .04, ys + br * .46, 'oval', n=14)
        giebelwand(g, w, list(zip(s, np.maximum(o.hi(s) - .01, ya + .01))), ya, bo + [kr], z + .06, S, **HELL)
        for e in bo + [kr]:
            g.sweep(S, e.contour(), [(0, .06), (0, -.03)], w=w, plane='v', closed=e is kr, base=z, **HELL)
        g.box(w, c - .07, c + .07, y0, ya + .02, z - .02, z + .10, S, faces='flr', **HELL)
        for t_ in (90, 210, 330):
            t_ = math.radians(t_)
            reif(g, w, c + br * .088 * math.cos(t_), ys + br * .25 + br * .088 * math.sin(t_), br * .10, z + .05, .035, S, 10, seg=4, **HELL)
    elif mass == 'mitte':
        g.box(w, c - .05, c + .05, y0, o.top - .02, z - .02, z + .08, S, faces='flr', **HELL)
    for i in range(1, quer + 1):
        y = y0 + (o.top - y0) * i / (quer + 1)
        h = o.half(y) - .01
        g.tube(EI, [punkt(w, c - h, y, z), punkt(w, c + h, y, z)], .014, 4, **NN)
    g.grp = gr
    return a


def saeule(g, c, y0, y1, r, k=SAND, segs=8, rot=False):
    """Säulchen mit Fuß und Knospenkapitell"""
    if lmlib.FLACH:
        return
    h = r * 3.0
    segs = 6 if r < .11 else segs
    m, q = ROT if rot else (S, k)
    if lmlib.GROB:
        g.lathe(m, c, [(r, y0), (r, y1)], 6, **q)
        return
    g.lathe(S, c, [(r * 1.7, y0), (r * 1.6, y0 + r * .8), (r * 1.3, y0 + r * 1.3), (r, y0 + r * 1.8)], segs, **k)
    g.lathe(m, c, [(r, y0 + r * 1.8), (r, y1 - h)], segs, **q)
    g.lathe(S, c, [(r, y1 - h), (r * 1.2, y1 - h * .92), (r * 1.1, y1 - h * .7), (r * 1.85, y1 - h * .2), (r * 1.65, y1), (0, y1 + .001)], segs, **k)


def knauf(g, c, y, h, r):
    """gedrungene Blume der Turmgiebel und Fialen: Hals, vier Eckblätter, Spitze"""
    g.lathe(S, c, [(r * .42, y - .1), (r * .36, y + h * .34), (r * .60, y + h * .42), (r * .42, y + h * .52), (r * .95, y + h * .76), (r * .45, y + h * .88), (0, y + h)], 6, **DU)
    if lmlib.GROB:
        return
    gr, g.grp = g.grp, 'nah'
    for a in (0, 90, 180, 270):
        o = (math.cos(math.radians(a)), math.sin(math.radians(a)))
        g.lathe(S, (c[0] + o[0] * r * .80, c[1] + o[1] * r * .80), [(0, y + h * .56), (r * .34, y + h * .70), (0, y + h * .86)], 4, **DU)
    g.grp = gr


def luke(g, p, n, b=.42, h=.62, t=1.0, hut=1.45):
    """Dachhäuschen mit spitzem Schieferhut: p = Fußpunkt vorn auf der Dachfläche, n = Richtung zur Traufe"""
    n = np.array(n, float) / np.linalg.norm(n)
    v = Wand([(p[0] - n[1] * -b, p[2] + n[0] * -b), (p[0] + n[1] * -b, p[2] - n[0] * -b)])
    if (v.n[0] @ n) < 0:
        v = Wand([tuple(v.p[1]), tuple(v.p[0])])
    y = p[1]
    if lmlib.GROB > .2:
        return
    g.rect(v, 0, v.L, y - .1, y + h, 0, 'LadenBraun', ash=0, age=.9)
    for a, e in ((punkt(v, 0, y - .1, 0), punkt(v, 0, y - .1, -t)), (punkt(v, v.L, y - .1, -t), punkt(v, v.L, y - .1, 0))):
        u = Wand([(e[0], e[2]), (a[0], a[2])])
        g.rect(u, 0, u.L, y - .1, y + h, 0, D, **SCH)
    q = b * 1.35
    R = [punkt(v, b - q, y + h - .05, .14), punkt(v, b + q, y + h - .05, .14), punkt(v, b + q, y + h + .02, -t), punkt(v, b - q, y + h + .02, -t)]
    sp = punkt(v, b, y + h + hut, -.36)
    fuge(g, D, R, (0, -1, 0), **SCH)
    for i in range(4):
        g.dach(D, [R[i], R[(i + 1) % 4], sp], **SCH)
    if not lmlib.GROB:
        g.tube(EI, [tuple(np.add(sp, (0, -.1, 0))), tuple(np.add(sp, (0, .55, 0)))], .022, 4, **NN)
        kugel(g, (sp[0], sp[2]), sp[1] + .22, .06, KU, 6)


def rippenhelm(g, c, ringe, rippe=.06, mat=S, k=None, rk=DU):
    """achtseitiger Steinhelm mit Rundstäben auf den Graten: ringe = [(Innenhalbmesser der Haupt-, der Schrägseiten, y)]"""
    k = k or dict(ash=1.0, age=.80)
    t = math.tan(math.pi / 8)

    def acht(a, b):
        # Schnitt der Hauptseiten im Abstand a mit den Schrägseiten im Abstand b
        q = b * math.sqrt(2) - a
        return [(c[0] + x, c[1] + z) for x, z in ((-q, a), (q, a), (a, q), (a, -q), (q, -a), (-q, -a), (-a, -q), (-a, q))]
    R = [(acht(a, b), y) for a, b, y in ringe]
    dach_ring(g, mat, R, **k)
    if rippe and not lmlib.GROB:
        for i in range(8):
            g.tube(mat, [(P[i][0], y, P[i][1]) for P, y in R], rippe, 5, **rk)
    return R


# ---------------------------------------------------------------- Turm
STUFEN = [(UK, 11.90, 5.95, 2.80, 4.70), (12.70, 14.95, 5.85, 2.80, 4.65), (14.95, 19.95, 5.80, 2.82, 4.62), (21.45, 26.90, 4.90, 2.75, 4.20)]


def turmschaft(g):
    WA = 4.15                                                # Wandflucht unter der Glockenstube
    kern = (3, 10, 17, 24)
    osten = tuple(range(7, 14))
    U = [plan(WA, r, b0, b1) for _, _, r, b0, b1 in STUFEN]
    oben = plan(3.62, RK, BK, HK)
    for i, (y0, y1, r, b0, b1) in enumerate(STUFEN):
        aus = kern + (osten if y1 < 21 else ())
        waende(g, U[i], y0, y1, aus + ((1, 5, 15, 19, 22, 26) if i == 2 else ()))
        if i == 1:
            absatz(g, S, U[1], y1, U[2], y1 + .001, **DU)
        elif i == 2:
            waende(g, U[3], y1, 21.45, kern)
            absatz(g, S, U[2], y1, U[3], y1 + .001, **DU)
        else:
            platten(g, U[i], y1, oben if i == 3 else U[1], 28.70 if i == 3 else 12.70, 6 if i == 3 else 3, ohne=aus)
        if not lmlib.FLACH:                                  # Tropfkanten und Pfeilergesimse
            for j in range(4):
                for a in ((0, 1, 2), (4, 5, 6)):
                    if j == 1 and y1 < 21:
                        continue
                    P = [U[i][(7 * j + e) % 28] for e in (*a, a[-1] + 1)]
                    if i == 1:
                        sims(g, P, 14.80, 15.25, .13)
                    elif i != 2:
                        g.sweep(S, P, [(0, y1 - .16), (.09, y1 - .10), (.09, y1 + .02), (0, y1 + .06)], caps=True, **DU)
    # Sockel, Pfeilerköpfe
    P = U[0]
    for j in (0, 2, 3):
        for a in ((0, 1, 2), (4, 5, 6)):
            Q = [P[(7 * j + e) % 28] for e in (*a, a[-1] + 1)]
            g.sweep(S, Q, [(.14, UK), (.14, .75), (0, .95)], caps=True, **DU)
    _, _, rp, b0, b1 = STUFEN[2]
    for i, w in enumerate(seiten(quadrat(TX, 0, rp))):
        if i != 1:
            for q in (-1, 1):
                pfeilerkopf(g, w, w.L / 2 + q * (b0 + b1) / 2, (b1 - b0) / 2)
    if not lmlib.FLACH:                                      # Eckdienst in der eingezogenen Pfeilerecke
        for x, z in ((-1, -1), (-1, 1), (1, 1), (1, -1)):
            c = quadrat(TX + x * 4.50, z * 4.50, .42)
            waende(g, c, UK, 21.55, **SAND)
            g.sweep(S, c, [(0, 21.40), (.10, 21.46), (.10, 21.62), (-.42, 22.15)], closed=True, **DU)
    # Wandfelder zwischen den Pfeilern
    for i, w in enumerate(seiten(quadrat(TX, 0, WA))):
        m = w.L / 2
        a, b = m - 2.85, m + 2.85
        if i == 1:
            g.rect(w, a, b, 19.0, 28.7, 0, S, **AT)
            continue
        ops = blendfenster(g, w, m)
        if i == 3:
            tri = [bogenfenster(g, w, m + q * 1.12, .74, 10.65, 12.65, .16, .32, 0) for q in (-1, 0, 1)]
            g.panel(w, a, b, UK, 14.5, tri, 0, S, **AT)
            for q in (-.56, .56):
                saeule(g, w.xz(m + q, .06), 10.50, 12.70, .10)
        else:
            g.rect(w, a, b, UK, 14.5, 0, S, **AT)
        g.rect(w, a, b, 14.5, 21.0, 0, S, **AT)
        laube(g, w, m)
        g.panel(w, a, b, 21.0, 28.7, ops, 0, S, **AT)
        balkon(g, w, m)
        fries(g, w, m - 2.75, m + 2.75, 28.05, 28.55, .16, .70)
        g.sweep(S, [(m - 2.75, 0), (m + 2.75, 0)], [(.0, 28.50), (.16, 28.55), (.30, 28.72), (.30, 28.92), (-.55, 29.50)], w=w, **DU)


def pfeilerkopf(g, w, s, b):
    """Strebepfeiler unter dem Balkon: Nische mit zwei roten Säulen auf Postamenten, Giebel mit Satteldach bis an den Turm"""
    y0, yt, yg = 14.95, 19.95, 21.15
    P = [(s - b, yt), (s, yg), (s + b, yt)]
    o = Op(s, .84, 16.05, 18.55, 'arch', n=12)
    if lmlib.FLACH:
        giebelwand(g, w, P, y0, (), 0, S, **A)
    else:
        g.sweep(S, o.contour(), [(.16, 0), (.14, .05), (0, .03), (0, -.45)], w=w, plane='v', **SAND)
        e = o.ss()
        g.between(w, e, o.lo(e), o.hi(e), -.44, S, **A)
        giebelwand(g, w, P, y0, [o], 0, S, **A)
        g.box(w, s - .42, s + .42, 16.0, 16.05, -.45, .02, S, faces='t', **DU)
        for q in (-1, 1):
            c = s + q * .55
            g.box(w, c - .17, c + .17, 15.2, 16.10, 0, .22, S, faces='flrtb', **DU)
            saeule(g, w.xz(c, .08), 16.10, 18.55, .11, segs=8, rot=True)
        giebelkante(g, w, P, .22, .16, .10, S, age=.85)
        knauf(g, w.xz(s, .02), yg + .05, .60, .17)
    for q in (-1, 1):
        g.dach(S, [punkt(w, s + q * (b + .10), yt - .06, .05), punkt(w, s, yg + .10, .05), punkt(w, s, yg + .10, -1.0), punkt(w, s + q * (b + .10), yt - .06, -1.0)], **DU)


def blendfenster(g, w, m):
    """großes Blendbogenfeld mit Doppelfenster und Rundfenster"""
    o = Op(m, 4.30, 21.45, 24.85, 'arch', n=18)
    if lmlib.FLACH:
        g.box(w, m - 1.20, m + 1.20, 21.7, 25.0, 0, .06, GL, faces='f', **NN)
        o.flach = True
        return [o]
    prof = [(0, 0), (0, -.14), (-.20, -.14), (-.24, -.30), (-.42, -.30), (-.42, -.42)]
    g.sweep(S, o.contour(), prof, w=w, plane='v', **SAND)
    g.dach(S, [punkt(w, o.a, 21.45, 0), punkt(w, o.b, 21.45, 0), punkt(w, o.b, 21.62, -.42), punkt(w, o.a, 21.62, -.42)], **DU)
    i = Op(m, 3.46, 21.45, 24.85, 'arch', n=18)
    d = -.42
    fe = [bogenfenster(g, w, m + q * .74, .92, 21.75, 24.45, .13, .30, 0, d=d, bank=.12) for q in (-1, 1)]
    ro = Op(m, .72, 25.72, 26.44, 'oval', n=14)
    g.sweep(S, ro.contour(), [(.16, 0), (.12, .07), (0, .02), (0, -.20)], w=w, plane='v', closed=True, base=d, **SAND)
    s = ro.ss()
    g.between(w, s, ro.lo(s), ro.hi(s), d - .19, S, **DU)
    s = i.ss()
    giebelwand(g, w, list(zip(s, i.hi(s))), 21.45, fe + [ro], d, S, **A)
    for q in (-1.42, 0, 1.42):
        saeule(g, w.xz(m + q, d + .14), 21.75, 24.50, .12)
    return [o]


def laube(g, w, m):
    """offene Laube unter dem Balkon: vier runde Bögen auf roten Säulen vor der Turmwand"""
    a, b, d = m - 2.80, m + 2.80, .42
    P = [(a, d), (b, d)]
    if lmlib.FLACH:
        g.box(w, a, b, 14.95, 19.7, 0, d, S, faces='fb', **SAND)
        return
    O = [Op(m + (i - 1.5) * 1.18, .94, 16.10, 18.45, 'arch', n=10) for i in range(4)]
    for o in O:
        g.sweep(S, o.contour(), [(.10, .0), (.08, .04), (0, .02), (0, -d)], w=w, plane='v', base=d, **SAND)
        g.box(w, o.a, o.b, 16.0, 16.10, 0, d, S, faces='t', **DU)
    g.panel(w, a, b, 15.2, 19.75, O, d, S, **SAND)
    g.sweep(S, P, [(-d, 14.72), (-.06, 14.86), (.10, 14.95), (.10, 15.10), (0, 15.25)], w=w, **DU)
    for i in range(5):
        c = m + (i - 2) * 1.18
        g.box(w, c - .17, c + .17, 15.2, 16.15, d, d + .20, S, faces='flrtb', **DU)
        saeule(g, w.xz(c, d + .07), 16.15, 18.45, .115, segs=8, rot=True)


def balkon(g, w, m):
    b = 2.72
    if lmlib.FLACH:
        g.box(w, m - b, m + b, 19.7, 21.1, 0, .95, S, faces='flrtb', **DU)
        return
    g.sweep(S, [(m - b, 0), (m - b, .95), (m + b, .95), (m + b, 0)], [(-.12, 19.80), (.04, 19.88), (.07, 20.0), (.07, 20.10), (0, 20.16)], w=w, **DU)
    g.poly(S, [punkt(w, s, 19.80, d) for s, d in ((m - b + .1, 0), (m + b - .1, 0), (m + b - .1, .85), (m - b + .1, .85))], n=(0, -1, 0), **DU)
    g.poly(S, [punkt(w, s, 20.16, d) for s, d in ((m - b, 0), (m - b, .95), (m + b, .95), (m + b, 0))], n=(0, 1, 0), **DU)
    for i in range(5):                                       # Kragsteine
        s = m + (i - 2) * 1.18
        g.sweep(S, [(s - .15, 0), (s + .15, 0)], [(.35, 19.18), (.52, 19.26), (.58, 19.46), (.80, 19.54), (.86, 19.81), (.35, 19.81)], w=w, caps=True, **DU)
    bruestung(g, [(m - b + .06, 0), (m - b + .06, .89), (m + b - .06, .89), (m + b - .06, 0)], 20.16, 21.08, w)


def bruestung(g, pfad, y0, y1, w=None, dick=.16, teil=.42, gruppen=3):
    """durchbrochene Steinbrüstung: Gruppen von Dreipässen zwischen glatten Feldern, Deckplatte"""
    P = [w.xz(*p) for p in pfad] if w is not None else pfad
    for a, b in zip(P[:-1], P[1:]):
        v = Wand([a, b])
        if lmlib.GROB:
            g.box(v, 0, v.L, y0, y1, -dick, 0, S, faces='fkt', **DU)
            continue
        h = y1 - y0
        gn = gruppen if v.L > 3 else 1
        je = max(1, int((v.L / gn - .28) / teil))
        O = [Op(v.L * (k + .5) / gn + (i - (je - 1) / 2) * teil, teil * .74, y0 + h * .24, y0 + h * .68, 'oval', n=6) for k in range(gn) for i in range(je)]
        g.panel(v, 0, v.L, y0, y1 - .1, O, 0, S, **DU)
        g.panel(Wand([v.xz(v.L, -dick), v.xz(0, -dick)]), 0, v.L, y0, y1 - .1, [Op(v.L - o.c, o.b - o.a, o.y0, o.top, 'oval', n=6) for o in O], 0, S, **DU)
        gr, g.grp = g.grp, 'nah'
        for o in O:
            g.sweep(S, o.contour(), [(0, 0), (0, -dick)], w=v, plane='v', closed=True, **DU)
        g.grp = gr
    g.sweep(S, P, [(-.01, y1 - .12), (.05, y1 - .12), (.05, y1 - .03), (-dick * .5, y1), (-dick - .05, y1 - .03), (-dick - .05, y1 - .12), (-dick + .01, y1 - .12)], caps=True, **DU)


def glockenstube(g):
    Y0, YK, YS = 28.70, 38.80, 38.60
    WA = 3.62
    P = plan(WA, RK, BK, HK)
    kern = (3, 10, 17, 24)
    waende(g, P, Y0, 42.75, kern, **AT)
    if not lmlib.FLACH:
        for j in range(4):
            for a in ((0, 1, 2), (4, 5, 6)):
                Q = [P[(7 * j + e) % 28] for e in (*a, a[-1] + 1)]
                g.sweep(S, Q, [(.10, 29.3), (.10, 29.9), (0, 30.25)], caps=True, **DU)
                sims(g, Q, 38.20, 38.82, .15)
                sims(g, Q, 40.25, 40.62, .12)
    IN = 2.45                                                # Innenflucht
    for i, w in enumerate(seiten(quadrat(TX, 0, WA))):
        m = w.L / 2
        o = Op(m, 4.70, 29.45, YS, 'arch', n=18)
        st = [(0, 0), (0, -.24), (-.22, -.24), (-.22, -.50), (-.44, -.50), (-.44, -.76), (-.64, -.76), (-.64, -(WA - IN))]
        g.panel(w, m - BK, m + BK, 28.7, 42.75, [o], 0, S, **AT)
        g.sweep(S, o.contour(), st if not lmlib.FLACH else [(0, 0), (-.64, -(WA - IN))], w=w, plane='v', **SAND)
        if not lmlib.GROB:
            g.sweep(S, Op(m, 4.70, 38.55, YS, 'arch', n=18).contour(), [(.20, 0), (.20, .06), (.02, .06), (0, 0)], w=w, plane='v', caps=True, **SAND)
            L = [(o.a + -x, d) for x, d in st]
            for q in (L, [(2 * m - s, d) for s, d in L[::-1]]):
                g.sweep(S, q, [(0, 38.10), (.05, 38.16), (.05, 38.28), (.12, 38.40), (.12, 38.56), (0, 38.62)], w=w, **DU)
                g.sweep(S, q, [(.05, 29.5), (.05, 30.2), (0, 30.35)], w=w, **SAND)
        # Innenwand, Brüstungsgitter
        v = Wand([w.xz(m + IN, -(WA - IN)), w.xz(m - IN, -(WA - IN))])
        g.panel(v, 0, v.L, 29.45, 42.4, [Op(IN, 4.70 - 1.28, 29.45, YS, 'arch', n=18)], 0, S, ash=1.0, age=.70)
        g.box(w, m - 2.35, m + 2.35, 29.40, 29.46, -(WA - IN), 0, S, faces='t', **DU)
        if not lmlib.GROB:
            gr, g.grp = g.grp, 'nah'
            for y in (29.75, 30.15, 30.55):
                g.tube(EI, [punkt(w, m - 1.71, y, -.62), punkt(w, m + 1.71, y, -.62)], .022, 4, **NN)
            for t in np.linspace(-1.71, 1.71, 9):
                g.tube(EI, [punkt(w, m + t, 29.45, -.62), punkt(w, m + t, 30.55, -.62)], .018, 4, **NN)
            g.tube(EI, [punkt(w, m - 1.72, 38.45, -.90), punkt(w, m + 1.72, 38.45, -.90)], .035, 4, **NN)
            g.grp = gr
        fries(g, w, m - BK, m + BK, 42.10, 42.72, .30, .68)
    B = quadrat(TX, 0, IN)
    g.poly(S, [(x, 29.46, z) for x, z in B], n=(0, 1, 0), ash=0, age=.8)
    g.poly('ZiegelPetri', [(x, 42.4, z) for x, z in B], n=(0, -1, 0), ash=1.0, age=.75)
    if not lmlib.GROB:                                       # eiserne Wendeltreppe, Glocken
        gr, g.grp = g.grp, 'nah'
        c = (-23.75, -1.45)
        g.tube(KU, [(c[0], 29.4, c[1]), (c[0], 42.4, c[1])], .06, 6, **KK)
        n = 48
        P = lambda i, r, dy=0: (c[0] + r * math.cos(i * .52), 29.5 + i * .268 + dy, c[1] + r * math.sin(i * .52))
        for i in range(n):
            g.poly(KU, [P(i, .05), P(i, .72), P(i + 1, .72, -.268), P(i + 1, .05, -.268)], n=(0, 1, 0), **KK)
        for dy in (0, .95):
            g.tube(KU, [P(i, .74, dy) for i in range(n)], .025, 4, **KK)
        for x, z, r, y in ((TX + .75, .55, .80, 40.0), (TX - .55, 1.15, .58, 40.4)):
            g.lathe(EI, (x, z), [(0, y - r * .6), (r * .8, y - r * .7), (r, y - r * .9), (r * .93, y - r * .75), (r * .62, y - r * .2), (r * .52, y + r * .45), (r * .3, y + r * .72), (0, y + r * .75)], 14, **NN)
        for z in (-1.2, .55, 1.6):
            g.tube('LadenBraun', [(TX - 2.45, 41.0, z), (TX + 2.45, 41.0, z)], .14, 4, ash=0, age=.7)
        g.grp = gr


def umgang(g):
    """Turmumgang mit Brüstung, zurückgesetztes Uhrgeschoss, übereck gestellte Fialtürmchen"""
    A0, A1 = plan(3.62, RK, BK, HK), plan(4.42, 4.62, 2.40, 3.95)
    absatz(g, S, A0, 42.72, A1, 42.80, **DU)
    g.sweep(S, A1, [(0, 42.78), (.07, 42.84), (.10, 42.94), (.10, 43.04), (0, DY)], closed=True, **DU)
    g.poly(S, [(x, DY - .01, z) for x, z in A1], n=(0, 1, 0), ash=1.0, age=.75)
    e = 3.47
    R = .92                                                  # halbe Diagonale der Türmchen
    for i, w in enumerate(seiten(quadrat(TX, 0, 4.40))):
        m = w.L / 2
        bruestung(g, [w.xz(m - e + R * .55), w.xz(m + e - R * .55)], DY, 43.97, None, .20, .42)
    AG = 3.10
    for w in seiten(quadrat(TX, 0, AG)):
        m = w.L / 2
        O = []
        for q in (-1, 0, 1):
            o = Op(m + q * 1.42, .66, 44.25, 46.60, 'arch', n=8)
            if lmlib.FLACH:
                s = o.ss()
                g.between(w, s, o.lo(s), o.hi(s), .06, 'LadenBraun', ash=0, age=1)
                o.flach = True
            else:
                g.sweep(S, o.contour(), [(0, 0), (-.07, -.12), (-.07, -.45)], w=w, plane='v', **SAND)
                g.between(w, o.ss(), o.lo(o.ss()), o.hi(o.ss()), -.44, 'LadenBraun', ash=0, age=1)
            O.append(o)
        g.panel(w, 0, w.L, DY - .05, 47.40, O, 0, S, **A)
        zahn(g, w, .75, w.L - .75, 47.12, .16)
    g.sweep(S, quadrat(TX, 0, AG), [(0, 47.36), (.18, 47.42), (.24, 47.55), (.34, 47.62), (.34, 47.78), (0, 48.12)], closed=True, **DU)
    for x in (-1, 1):
        for z in (-1, 1):
            tuermchen(g, (TX + x * e, z * e), R, finial=not (x > 0 and z > 0))
            speier(g, (TX + x * 3.62, z * 3.62), math.degrees(math.atan2(z, x)), 42.62, 1.30, .55, S)


def zahn(g, w, s0, s1, y, h, teil=.34, aus=.16):
    """Zahnschnitt unter dem Gesims"""
    if lmlib.GROB:
        return
    gr, g.grp = g.grp, 'nah'
    n = int((s1 - s0) / teil)
    for i in range(n):
        s = s0 + (s1 - s0) * (i + .5) / n
        g.box(w, s - teil * .27, s + teil * .27, y, y + h + .12, 0, aus, S, faces='flrb', **DU)
    g.grp = gr


def tuermchen(g, c, R, finial=True):
    P = lambda r: [(c[0] - r, c[1]), (c[0], c[1] + r), (c[0] + r, c[1]), (c[0], c[1] - r)]
    for w in seiten(P(R)):
        o = Op(w.L / 2, .74, 44.10, 46.25, 'arch', n=10)
        if lmlib.FLACH:
            o.flach = True
            s = o.ss()
            g.between(w, s, o.lo(s), o.hi(s), .05, 'LadenBraun', ash=0, age=1)
        else:
            g.sweep(S, o.contour(), [(0, 0), (0, -.20)], w=w, plane='v', **SAND)
            v = Wand([w.xz(w.L - .2, -.20), w.xz(.2, -.20)])
            if not lmlib.GROB:
                g.panel(v, 0, v.L, 44.05, 47.3, [Op(v.L / 2, .74, 44.10, 46.25, 'arch', n=10)], 0, S, **DU)
        g.panel(w, 0, w.L, DY - .6, 47.35, [o], 0, S, **SAND)
    if not lmlib.GROB:
        for q in P(R - .02):
            saeule(g, q, 44.10, 46.35, .115, segs=6)
        g.sweep(S, P(R), [(0, 43.82), (.07, 43.88), (.07, 43.98), (0, 44.10)], closed=True, **DU)
        for w in seiten(P(R)):
            zahn(g, w, .08, w.L - .08, 47.05, .16, .30, .12)
    g.sweep(S, P(R), [(0, 47.28), (.12, 47.36), (.18, 47.52), (.26, 47.62), (.26, 47.80), (0, 47.95)], closed=True, **DU)
    ye, r1 = 54.55, .07
    rad = lambda y: (R - .02) + (r1 - R + .02) * (y - 47.93) / (ye - 47.93)
    dach_ring(g, S, [(P(R - .02), 47.93), (P(r1), ye)], ash=1.0, age=.86)
    for w in seiten(P(R)):                                   # Giebelchen
        m, t = w.L / 2, 2.05
        b = w.L * .43
        flaeche(g, w, [(m - b, 47.93), (m + b, 47.93), (m, 47.93 + t)], 0, S, **SAND)
        i = (R - rad(47.93 + t)) / math.sqrt(2) + .02
        for q in (-1, 1):
            g.dach(S, [punkt(w, m + q * b * 1.08, 47.93, .02), punkt(w, m, 48.02 + t, .02), punkt(w, m, 48.02 + t, -i), punkt(w, m + q * b * 1.08, 47.93, -.02)], **DU)
        if not lmlib.GROB:
            giebelkante(g, w, [(m - b, 47.93), (m, 47.93 + t), (m + b, 47.93)], .13, .07, .05, S, age=.86)
    if finial:
        knauf(g, c, ye - .05, 1.30, .27)


def helm(g):
    """Uhrgiebel, Steinhelm mit Umgang und vier Erkern, Engelgruppe"""
    AG = 3.10
    b = lambda y: 1.99 + (61.2 - y) * .092                   # Innenhalbmesser des unteren Helms, Hauptseiten; Schrägseiten etwas weiter außen
    e = 1.04
    GF, GB = 58.50, 2.62                                     # Giebelspitze, halbe Breite am Fuß
    for i, w in enumerate(seiten(quadrat(TX, 0, AG))):
        m = w.L / 2
        fe = Op(m, .40, 52.05, 53.85, 'arch', n=8)
        if lmlib.FLACH:
            fe.flach = True
        else:
            g.sweep(S, fe.contour(), [(.10, 0), (.08, .04), (0, 0), (0, -.3)], w=w, plane='v', **SAND)
            g.between(w, fe.ss(), fe.lo(fe.ss()), fe.hi(fe.ss()), -.28, GL, **NN)
        G = [(m - GB, 48.05), (m, GF), (m + GB, 48.05)]
        giebelwand(g, w, G, 48.0, [fe], 0, S, **A)
        uhr(g, w, m, 49.92, 1.10, S, zeit=(10.2, 4.0), ziffern='roemisch', age=.55)
        giebelkante(g, w, G, .17, .06, .20, S, age=.86)
        for q in (-1, 1):                                    # Satteldach des Giebels läuft in den Helm
            platte = [punkt(w, m + q * (GB + .08), 48.0, -.02), punkt(w, m, GF + .10, -.02), punkt(w, m, GF + .10, -1.0), punkt(w, m + q * (GB + .08), 48.0, -1.3)]
            g.dach(S, platte, ash=1.0, age=.80)
        knauf(g, w.xz(m, -.05), GF - .05, 1.85, .40)
    rippenhelm(g, C, [(2.95, b(48.0) * e, 48.0), (2.80, b(53.0) * e, 53.0), (b(57.6), b(57.6) * e, 57.6)], .09)
    # Umgang: Gesims auf dem Achteck, über den Schrägseiten zur Ecke vorgezogen
    r, q, i = b(57.6), 2.16, 1.26
    U = []
    for x, z in ((-1, 1), (1, 1), (1, -1), (-1, -1)):
        E = [(x * i, z * q), (x * q, z * q), (x * q, z * i)]
        U += [(TX + u, v) for u, v in (E if x * z > 0 else E[::-1])]
    U = U[::1]
    F = lambda s: [(TX + (u - TX) * s, v * s) for u, v in U]
    if sum((U[k_][0] * U[(k_ + 1) % 12][1] - U[(k_ + 1) % 12][0] * U[k_][1]) for k_ in range(12)) > 0:
        U = U[::-1]
    a = lambda r_: lmlib.achteck(r_, None, C)
    g.sweep(S, U, [(-.30, 57.12), (-.05, 57.30), (.05, 57.48), (.14, 57.60), (.14, 57.84), (0, 57.95)], closed=True, **DU)
    g.poly(S, [(x, 57.94, z) for x, z in U], n=(0, 1, 0), **DU)
    g.poly(S, [(TX + (x - TX) * .97, 57.14, z * .97) for x, z in U], n=(0, -1, 0), **DU)
    for x, z in ((1, 1), (1, -1), (-1, -1), (-1, 1)):        # Erker auf den Schrägseiten, eine Ecke nach außen
        q, i = 2.10, 1.18
        E = [(TX + x * i, z * q), (TX + x * q, z * q), (TX + x * q, z * i)]
        for p, r in zip(E[:-1], E[1:]):
            v = Wand([p, r])
            if (v.n[0] @ np.array([x, z])) < 0:
                v = Wand([r, p])
            O = [] if lmlib.GROB else [Op(v.L * t, .16, 58.30, 58.82, 'rect') for t in (.28, .66)]
            for o in O:
                feld(g, v, o, .14, S, ash=0, age=1.0)
            g.panel(v, 0, v.L, 57.9, 59.10, O, 0, S, **A)
        o = [(TX + x * (q + .10), z * (q + .10)), (TX + x * (q + .10), z * (i - .20)), (TX + x * (i - .20), z * (q + .10))]
        t = (TX + x * b(59.9) * .72, z * b(59.9) * .72)
        for p in (o[1], o[2]):
            g.dach(S, [(o[0][0], 59.12, o[0][1]), (p[0], 59.12, p[1]), (t[0], 59.95, t[1])], **DU)
            fuge(g, S, [(o[0][0], 58.98, o[0][1]), (p[0], 58.98, p[1]), (p[0], 59.12, p[1]), (o[0][0], 59.12, o[0][1])], (x, 0, z), **DU)
        fuge(g, S, [(u, 58.98, v) for u, v in o], (0, -1, 0), **DU)
        if not lmlib.GROB:                                   # Kragstück unter der Ecke
            g.lathe(S, (TX + x * 1.94, z * 1.94), [(0, 55.4), (.13, 55.5), (.16, 55.8), (.10, 56.1), (.17, 56.4), (.30, 56.9), (.34, 57.3)], 6, **DU)
    rippenhelm(g, C, [(b(57.9), b(57.9) * e, 57.9), (b(68.3), b(68.3) * e, 68.3)], .08)
    luken = [(63.4, b), (67.0, b), (70.6, None), (73.6, None)] if not lmlib.GROB else []
    g.sweep(S, a(b(68.3)), [(-.02, 68.10), (.08, 68.30), (.13, 68.55), (.13, 68.80), (-.15, 69.30)], closed=True, **DU)
    b2 = lambda y: 1.21 - (y - 69.25) * .093
    rippenhelm(g, C, [(b2(69.25), b2(69.25) * e, 69.25), (b2(76.0), b2(76.0) * e, 76.0)], .065)
    for y, f in luken:
        for i, w in enumerate(seiten(a((f or b2)(y)))):      # Schlitze in den Hauptseiten
            if i % 2 == 0:
                g.box(w, w.L / 2 - .10, w.L / 2 + .10, y - .32, y + .32, -.10, .035, 'LadenBraun', faces='f', ash=0, age=1)
    fernprofil(g, S, C, [(.62, 75.9), (.70, 76.05), (.72, 76.3), (.90, 76.7), (.94, 77.0), (.94, 77.45), (.78, 77.62), (.60, 77.70), (.0, 77.72)], 8, **DU)
    engel(g)


def engel(g):
    """Engelgruppe der Turmspitze: vier geflügelte Gestalten um einen Pfeiler, nur im Umriss"""
    k = dict(ash=0, age=.95)
    fernprofil(g, S, C, [(.30, 77.65), (.26, 79.3), (.38, 79.7), (.30, 80.0), (.12, 80.3), (.0, 80.75)], 6, **k)
    if lmlib.GROB > .2:
        fernprofil(g, S, C, [(.72, 77.7), (.55, 78.6), (.74, 79.8), (0, 80.3)], 6, **k)
        return
    for i in range(4):
        t = math.radians(45 + 90 * i)
        o, q = np.array([math.cos(t), math.sin(t)]), np.array([-math.sin(t), math.cos(t)])
        c = (C[0] + o[0] * .42, C[1] + o[1] * .42)
        g.lathe(S, c, [(.26, 77.68), (.22, 78.3), (.15, 78.75), (.20, 79.15), (.10, 79.35), (.13, 79.5), (.11, 79.68), (0, 79.76)], 8, **k)
        for s in (-1, 1):
            P = lambda r, u, y: (C[0] + o[0] * r + q[0] * u * s, y, C[1] + o[1] * r + q[1] * u * s)
            F = [P(.30, .08, 78.9), P(.36, .34, 78.55), P(.46, .56, 79.35), P(.52, .52, 80.25), P(.34, .20, 79.8)]
            fuge(g, S, F, (o[0], 0, o[1]), **k)
            fuge(g, S, [tuple(np.subtract(p, (o[0] * .06, 0, o[1] * .06))) for p in F], (-o[0], 0, -o[1]), **k)


# ---------------------------------------------------------------- Vorhalle
def vorhalle(g):
    """Portalvorbau zwischen den Westpfeilern: gestufter Rundbogen, Giebel mit Kupferdach, innen das eigentliche Portal"""
    XP, b = -28.95, 2.93
    w = Wand([(XP, -b), (XP, b)])
    m, FB = b, .45
    o = Op(m, 5.10, FB, 5.30, 'arch', n=22)
    G = [(0, 7.15), (m, 10.10), (2 * m, 7.15)]
    giebelwand(g, w, G, UK, [o], 0, S, **A)
    st = [(0, 0), (0, -.20), (-.25, -.20), (-.25, -.42), (-.50, -.42), (-.50, -.64), (-.72, -.64), (-.72, -.95)]
    g.sweep(S, o.contour(), st if not lmlib.FLACH else [(0, 0), (-.72, -.95)], w=w, plane='v', ash=0, age=.30)
    tz = 4.15 - (-XP + TX) - .02                             # Tiefe der Turmwand hinter der Vorhalle
    ti = -1.75
    i = Op(m, 5.10 - 1.44, FB, 5.30, 'arch', n=22)
    g.sweep(S, i.contour(), [(0, -.95), (0, ti)], w=w, plane='v', ash=0, age=.22)
    s = i.ss()
    p = Op(m, 2.30, FB, 4.55, 'arch', n=14)
    giebelwand(g, w, list(zip(s, i.hi(s) + .02)), UK, [p], ti, S, **HELL)
    if not lmlib.FLACH:
        g.sweep(S, p.contour(), [(.42, 0), (.42, .10), (.30, .14), (.12, .08), (0, .08), (0, -.30)], w=w, plane='v', base=ti, **HELL)
        s = p.ss()
        g.between(w, s, p.lo(s), p.hi(s), ti - .28, 'TuerBraun', ash=0, age=.35)
        g.box(w, p.a, p.b, 4.40, 4.60, ti - .28, ti - .12, S, **HELL)
        if not lmlib.GROB:
            gr, g.grp = g.grp, 'nah'
            for q in (-1, 1):
                for y0, y1 in ((.75, 1.75), (1.95, 3.0), (3.2, 4.2)):
                    e = sorted((m + q * .12, m + q * 1.02))
                    g.box(w, *e, y0, y1, ti - .28, ti - .24, 'TuerBraun', faces='flrtb', ash=0, age=.7)
            L = [(o.a - x, d) for x, d in st]
            for q in (L, [(2 * m - s, d) for s, d in L[::-1]]):
                g.sweep(S, q, [(0, 4.86), (.05, 4.90), (.05, 5.02), (.13, 5.14), (.13, 5.28), (0, 5.33)], w=w, **DU)
                g.sweep(S, q, [(.06, FB), (.06, FB + .55), (0, FB + .68)], w=w, **SAND)
            for q in (-1, 1):
                for x, d in ((.11, -.09), (.36, -.31), (.61, -.53)):
                    saeule(g, w.xz(m + q * (2.55 - x), d), FB + .6, 4.92, .10, segs=8)
            g.sweep(S, Op(m, 5.10, 5.28, 5.30, 'arch', n=22).contour(), [(.24, 0), (.24, .06), (.03, .06), (0, 0)], w=w, plane='v', caps=True, **DU)
            for y in (.62, 1.50):                            # Gittertor
                g.tube(EI, [punkt(w, m - 1.8, y, -.75), punkt(w, m + 1.8, y, -.75)], .02, 4, **NN)
            for t in np.linspace(-1.8, 1.8, 25):
                g.tube(EI, [punkt(w, m + t, FB, -.75), punkt(w, m + t, 1.72, -.75)], .013, 3, **NN)
            g.grp = gr
    g.box(w, 0, 2 * m, FB - .02, FB, ti - .3, .02, 'StufenSand', faces='t', ash=0, age=.5)
    for i_ in range(3):
        y = FB - .15 * i_
        g.box(w, m - 2.6, m + 2.6, UK if i_ == 2 else y - .16, y, .0 if i_ == 0 else .02 + .34 * (i_ - 1), .02 + .34 * i_ if i_ else .02, 'StufenSand', faces='ftlr', ash=0, age=.5)
    dy = 10.10 - 7.15
    P = [(-.30, 7.15 - .30 * dy / m), (m, 10.10), (2 * m + .30, 7.15 - .30 * dy / m)]
    giebelkante(g, w, P, .24, .16, .05, S, age=.62)
    for q in (-1, 1):
        g.dach(KU, [(XP - .20, 7.02, q * (b + .30)), (XP + 1.05, 7.02, q * (b + .30)), (XP + 1.05, 10.32, 0), (XP - .20, 10.32, 0)], ash=0, age=.18)
        fuge(g, KU, [(XP + 1.05, 7.02, q * (b + .30)), (XP + 1.05, 10.32, 0), (XP + 1.05, 10.0, 0), (XP + 1.05, 6.70, q * (b + .30))], (1, 0, 0), ash=0, age=.18)
        for i_ in range(5 if not lmlib.GROB else 1):         # dahinter Steinplatten bis an die Turmwand
            n_ = 5 if not lmlib.GROB else 1
            u0, u1 = i_ / n_, (i_ + 1) / n_
            y_, z_ = lambda u: 6.72 + 3.30 * u, lambda u: (b + .24) * (1 - u)
            h_ = .10 if n_ > 1 else 0
            g.dach(S, [(XP + .9, y_(u0) + h_, q * z_(u0)), (TX - 4.1, y_(u0) + h_, q * z_(u0)), (TX - 4.1, y_(u1), q * z_(u1)), (XP + .9, y_(u1), q * z_(u1))], **DU)
            if h_:
                fuge(g, S, [(XP + .9, y_(u0), q * z_(u0)), (TX - 4.1, y_(u0), q * z_(u0)), (TX - 4.1, y_(u0) + h_, q * z_(u0)), (XP + .9, y_(u0) + h_, q * z_(u0))], (0, 0, q), **DU)
        v = Wand([(XP, q * b), (TX - 4.1, q * b)] if q > 0 else [(TX - 4.1, q * b), (XP, q * b)])
        g.rect(v, 0, v.L, UK, 7.0, 0, S, **A)
        e = [(TX - 5.9, q * b), (XP, q * b), (XP, q * (b - .42))][::-q]
        sims(g, e, 6.45, 6.95, .16)
    g.lathe(S, (XP + .02, 0), [(.26, 10.05), (.26, 10.42), (.14, 10.60), (.11, 10.80)], 8, **SAND)
    if not lmlib.FLACH:                                      # Steinkreuz mit Kleeblattenden, quer zur Kirchenachse
        k_ = Wand([(XP + .02, -1), (XP + .02, 1)])
        g.box(k_, .91, 1.09, 10.7, 11.95, -.09, .09, S, faces='flrtk', **SAND)
        g.box(k_, .55, 1.45, 11.28, 11.46, -.085, .085, S, faces='flrtbk', **SAND)
        for s_, y_ in ((1, 12.0), (.50, 11.37), (1.50, 11.37)):
            kugel(g, k_.xz(s_, 0), y_, .15, S, 8)


# ---------------------------------------------------------------- Westkapelle mit Treppenturm
def kapelle(h):
    U, O = .34, 0.0
    # Untergeschoss
    PU = [(XK - U, 4.0), (XK - U, ZK + U), (KX1 + .1, ZK + U)]
    PO = [(XK, 4.0), (XK, ZK), (KX1 + .1, ZK)]
    wu = [Wand(PU[:2]), Wand(PU[1:])]
    c = 9.0 - 4.0
    o = bogenfenster(h, wu[0], c, .92, 3.75, 5.15, .22, .40, .10)
    h.panel(wu[0], 0, wu[0].L, UK, 6.25, [o], 0, S, **A)
    n = Op(2.75, 1.45, .35, 4.65, 'arch', n=12)              # zugesetzte Bogentür mit Backsteinfüllung
    if lmlib.FLACH:
        n.flach = True
    else:
        h.sweep(S, n.contour(), [(0, 0), (0, -.20)], w=wu[1], plane='v', **SAND)
        s = n.ss()
        h.between(wu[1], s, n.lo(s), n.hi(s), -.19, 'ZiegelPetri', ash=1, age=.35)
    h.panel(wu[1], 0, wu[1].L, UK, 6.25, [n], 0, S, **A)
    h.sweep(S, PU, [(.12, UK), (.12, .70), (0, .92)], caps=True, **DU)
    h.sweep(S, PU, [(0, 6.05), (.08, 6.10), (.08, 6.28), (0, 6.34)], caps=True, **DU)
    for a, b, e, f in ((PU[0], PU[1], PO[0], PO[1]), (PU[1], PU[2], PO[1], PO[2])):
        platten(h, [a, b], 6.25, [e, f], 7.45, 4, ohne=(1,))
    # östlicher Rücksprung zum Seitenschiff
    xe = KX1 + .1
    h.rect(Wand([(xe, ZK + U), (xe, ZA - .1)]), 0, ZK + U - ZA + .1, UK, 6.30, 0, S, **A)
    h.rect(Wand([(xe, ZK), (xe, ZA - .1)]), 0, ZK - ZA + .1, 6.0, 14.75, 0, S, **A)
    fuge(h, S, [(xe, 6.25, ZK + U), (xe, 6.25, ZK), (xe, 7.45, ZK)], (1, 0, 0), **DU)
    # Obergeschoss
    v = [Wand(PO[:2]), Wand(PO[1:])]
    mw, ms = 9.10 - 4.0, 2.25
    for w, m, l in ((v[0], mw, (2.55, 7.5)), (v[1], ms, (0, 4.75))):
        o = bogenfenster(h, w, m, 1.86, 7.95, 12.05, .50, .52, .14, GL, 'zwei', 5)
        h.panel(w, 0, w.L, 6.6, 14.35, [o], 0, S, **A)
        for a, b in ((l[0], l[0] + .75), (l[1] - .75 if w is v[0] else l[1] - .55, l[1])):
            if lmlib.FLACH:
                continue
            h.box(w, a, b, 7.4, 12.25, 0, .16, S, faces='flr', **A)
            h.sweep(S, [(a, .16), (b, .16)], [(-.16, 12.15), (.06, 12.2), (.10, 12.36), (-.16, 12.62)], w=w, caps=True, **DU)
        fries(h, w, l[0], l[1], 13.70, 14.22, .16, .72)
    sims(h, PO, 14.22, 14.80, .30)
    # Übergang ins Achteck aus Steinplatten
    x0, x1, z0, z1 = XK - .24, KX1 + .05, 5.05, ZK + .24
    R = [(x0, z1), (x1, z1), (x1, z1), (x1, z0), (x1, z0), (x0, z0), (x0, z0), (x0, z1)]
    platten(h, R, 14.72, lmlib.achteck(TA + .10, None, TC), 16.80, 7)
    treppenturm(h)


def treppenturm(h):
    P = lmlib.achteck(TA, None, TC)
    ye = 20.10
    for i, w in enumerate(seiten(P)):
        m = w.L / 2
        o = Op(m, 1.14, 16.95, 18.62, 'arch', n=12)
        if lmlib.FLACH:
            o.flach = True
            s = o.ss()
            h.between(w, s, o.lo(s), o.hi(s), .05, GL, **NN)
        else:
            h.sweep(S, o.contour(), [(.12, 0), (.10, .07), (.02, .07), (0, 0), (0, -.24)], w=w, plane='v', **SAND)
            s = o.ss()
            if i % 2 == 0:                                   # Fenster in der Blende
                f = Op(m, .74, 16.95, 18.50, 'arch', n=10)
                h.sweep(S, f.contour(), [(0, 0), (-.03, -.22)], w=w, plane='v', base=-.24, **HELL)
                giebelwand(h, w, list(zip(s, o.hi(s))), 16.6, [f], -.24, S, **A)
                e = f.ss()
                h.between(w, e, f.lo(e), f.hi(e), -.44, GL, **NN)
            else:
                h.between(w, s, o.lo(s), o.hi(s), -.23, S, **A)
                if not lmlib.GROB:                           # Dreipassrelief über kleinem Blattwerk
                    gr, h.grp = h.grp, 'nah'
                    for t in (90, 210, 330):
                        t = math.radians(t)
                        reif(h, w, m + .15 * math.cos(t), 18.62 + .15 * math.sin(t), .15, -.20, .045, S, 8, seg=4, **SAND)
                    reif(h, w, m, 18.62, .36, -.21, .05, S, 12, seg=4, **SAND)
                    h.grp = gr
            fuge(h, S, [punkt(w, o.a, 16.95, .02), punkt(w, o.b, 16.95, .02), punkt(w, o.b, 17.02, -.46), punkt(w, o.a, 17.02, -.46)], (0, 1, 0), **DU)
        h.panel(w, 0, w.L, 16.4, ye, [o], 0, S, **A)
        zahn(h, w, .06, w.L - .06, 19.72, .14, .30, .10)
    for q in lmlib.achteck(TA + .02, None, TC):
        saeule(h, q, 16.80, 18.66, .115, segs=6)
    h.sweep(S, P, [(0, 19.84), (.12, 19.92), (.20, 20.08), (.32, 20.16), (.32, 20.40), (0, 20.62)], closed=True, **DU)
    b = lambda y: 1.94 - (y - 20.5) * .108
    rippenhelm(h, TC, [(b(20.5), b(20.5), 20.5), (b(30.6), b(30.6), 30.6)], .06)
    for i, w in enumerate(seiten(lmlib.achteck(TA + .06, None, TC))):
        m, t = w.L / 2, 2.75
        q0 = w.L * .46
        flaeche(h, w, [(m - q0, 20.45), (m + q0, 20.45), (m, 20.45 + t)], 0, S, **SAND)
        e = TA + .06 - b(20.45 + t) + .03
        for q in (-1, 1):
            h.dach(S, [punkt(w, m + q * q0 * 1.08, 20.42, .02), punkt(w, m, 20.55 + t, .02), punkt(w, m, 20.55 + t, -e), punkt(w, m + q * q0 * 1.08, 20.42, -.14)], **DU)
        if not lmlib.GROB:
            giebelkante(h, w, [(m - q0, 20.45), (m, 20.45 + t), (m + q0, 20.45)], .15, .08, .05, S, age=.86)
            h.scheibe(w, m, 21.25, [(.13, .012), (0, .013)], 8, 'LadenBraun', ash=0, age=1)
            knauf(h, w.xz(m, 0), 20.45 + t, .55, .13)
    for a in (22.5, 67.5, 112.5, 157.5, 202.5, 247.5):
        speier(h, TC, a, 20.35, .95, TA + .15, S)
    a = lambda r: lmlib.achteck(r, None, TC)
    h.sweep(S, a(b(30.6)), [(-.02, 30.45), (.06, 30.58), (.12, 30.80), (.12, 31.0), (-.14, 31.30)], closed=True, **DU)
    c = lambda y: .66 - (y - 31.2) * .100
    rippenhelm(h, TC, [(c(31.2), c(31.2), 31.2), (c(33.55), c(33.55), 33.55)], .045)
    fernprofil(h, S, TC, [(.42, 33.45), (.50, 33.62), (.50, 33.86), (.34, 34.0), (.17, 34.1), (.15, 36.0), (.22, 36.1), (.20, 36.35), (0, 36.55)], 8, **DU)
    if not lmlib.FLACH:
        for t in (0, 90, 180, 270):                          # Kreuzblume mit vier Knollen
            o = (math.cos(math.radians(t)), math.sin(math.radians(t)))
            h.tube(S, [(TC[0] + o[0] * r, y, TC[1] + o[1] * r) for r, y in ((.1, 34.9), (.40, 35.1), (.62, 35.05), (.60, 34.85))], [.10, .13, .17, .06], 6, **DU)
            krabbe_(h, (TC[0] + o[0] * .30, TC[1] + o[1] * .30), 35.95, .15)


def krabbe_(g, c, y, r):
    g.lathe(S, c, [(0, y - r), (r * .8, y - r * .5), (r, y), (r * .6, y + r * .8), (0, y + r)], 6, **DU)


# ---------------------------------------------------------------- Langhaus
FX, SP = (-14.95, -10.02, -5.95), (-12.16, -7.95)            # Fensterachsen, Strebepfeiler


def seitenschiff(h):
    x0, x1 = KX1, QX - QB
    wo, wu = Wand([(x0, ZA), (x1, ZA)]), Wand([(x0, ZA + .26), (x1, ZA + .26)])
    O, V = [], []
    for x in FX:
        O.append(bogenfenster(h, wo, x - x0, 1.50, 7.65, 12.75, .30, .46, .14, GL, None, 4))
        V.append(bogenfenster(h, wu, x - x0, .46, 3.70, 5.55, .16, .36, 0))
    h.panel(wo, 0, wo.L, 6.4, 15.0, O, 0, S, **A)
    h.panel(wu, 0, wu.L, UK, 6.35, V, 0, S, **A)
    sims(h, [(x0, ZA + .26), (x1, ZA + .26)], 6.15, 6.60, .10)
    platten(h, [(x0, ZA + .30), (x1, ZA + .30)], 6.52, [(x0, ZA), (x1, ZA)], 7.0, 1, ohne=(1,))
    h.sweep(S, [(x0, ZA + .26), (x1, ZA + .26)], [(.12, UK), (.12, .70), (0, .92)], caps=True, **DU)
    G = [0] + [x - x0 for x in SP] + [wo.L]
    for a, b in zip(G[:-1], G[1:]):
        fries(h, wo, a + (.48 if a else 0), b - (.48 if b < wo.L else 0), 14.08, 14.60, .15, .72)
    for x in SP:
        pfeiler(h, wo, x - x0, .92, [(UK, 6.3, .98), (7.0, 12.2, .70)], 13.35)
    traufe(h, [(x0, ZA), (x1 - .8, ZA)], 14.60, 15.05, .26)
    h.dach(D, [(x0, 15.06, ZA + .36), (x1, 15.06, ZA + .36), (x1, 19.05, ZN), (x0, 19.05, ZN)], **SCH)
    fallrohr(h, wo, wo.L - .75, .2, 15.0, .30)
    for x in (-13.4, -8.6, -5.9):
        luke(h, (x, 16.15, ZA - .66), (0, 1), .24, .20, .7, .75)


def pfeiler(g, w, s, b, stufen, kopf, mat=S):
    """Strebepfeiler mit Plattenabdeckung: stufen [(y0, y1, Vorsprung)], kopf = Höhe, in der die letzte Schräge die Wand trifft"""
    for i, (y0, y1, p) in enumerate(stufen):
        g.sweep(mat, [(s - b / 2, 0), (s - b / 2, p), (s + b / 2, p), (s + b / 2, 0)], [(0, y0), (0, y1)], w=w, **A)
        q, ye = (stufen[i + 1][2], stufen[i + 1][0]) if i + 1 < len(stufen) else (0.02, kopf)
        n = 1 if lmlib.GROB else 3
        if not lmlib.FLACH:
            g.sweep(mat, [(s - b / 2, 0), (s - b / 2, p), (s + b / 2, p), (s + b / 2, 0)], [(0, y1 - .16), (.08, y1 - .08), (.08, y1 + .02), (0, y1 + .08)], w=w, caps=True, **DU)
        for j in range(n):
            d0, d1, u, o = p + (q - p) * j / n, p + (q - p) * (j + 1) / n, y1 + (ye - y1) * j / n, y1 + (ye - y1) * (j + 1) / n
            prisma(g, w, s, b / 2, d0, u, b / 2, d0 - .001, u + (o - u) * .4, mat, **DU)
            prisma(g, w, s, b / 2, d0, u + (o - u) * .4, b / 2, d1, o, mat, **DU)


def mittelschiff(h):
    for x0, x1, y0 in ((KX1, QX - QB, 18.6), (QX + QB, XO, 0.0)):
        w = Wand([(x0, ZN), (x1, ZN)])
        h.rect(w, 0, w.L, y0, 20.7, 0, S, **A)
        fries(h, w, 0, w.L, 19.80, 20.32, .12, .72)
        traufe(h, [(x0, ZN), (x1, ZN)], 20.32, 20.80, .24)
    if lmlib.FLACH:
        return
    v = Wand([(KX1, 4.0), (KX1, ZN)])                        # Westwand neben dem Turm
    giebelwand(h, v, [(0, 24.2), (v.L, 20.9)], 14.0, (), 0, S, **A)


def hauptdach(g):
    """Kreuzdach über Mittelschiff und Querhaus, darüber First mit Kupferkamm"""
    T, n = 20.84, 46.0
    e = .34
    k1 = (D, [(KX1 - .02, -ZN - e), (XO - .30, -ZN - e), (XO - .30, ZN + e), (KX1 - .02, ZN + e)], [dachebene((KX1, ZN + e), (XO, ZN + e), T, n), dachebene((XO, -ZN - e), (KX1, -ZN - e), T, n)])
    a, b = QX - QB - e, QX + QB + e
    k2 = (D, [(a, -QZ + .40), (b, -QZ + .40), (b, QZ - .40), (a, QZ - .40)], [dachebene((a, -QZ), (a, QZ), T, n), dachebene((b, QZ), (b, -QZ), T, n)])
    dachwerk(g, [k1, k2], **SCH)
    if lmlib.GROB:
        return
    y = T + (ZN + e) * math.tan(math.radians(n))
    gr, g.grp = g.grp, 'nah'
    for p, q in (((KX1, 0), (XO - .3, 0)), ((QX, -QZ + .4), (QX, QZ - .4))):
        g.tube(KU, [(p[0], y + .02, p[1]), (q[0], y + .02, q[1])], .07, 6, **KK)
        l = math.dist(p, q)
        for i in range(1, int(l / 2.3)):
            t = i * 2.3 / l
            c = (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)
            g.lathe(EI, c, [(.03, y), (.02, y + .42), (.07, y + .48), (.02, y + .55), (.0, y + .80)], 4, **NN)
    g.grp = gr
    for q in (-1, 1):
        for s in (-1, 1):
            luke(g, (QX + s * (QB - 1.75), T + 2.05, q * 10.3), (s, 0), .36, .42)
        luke(g, (-8.6, T + 2.05, q * (ZN - 1.75)), (0, q), .36, .42)


# ---------------------------------------------------------------- Querhaus
def querhaus(h):
    x0, x1 = QX - QB, QX + QB
    w = Wand([(x0, QZ), (x1, QZ)])
    m = QB
    YR, RR = 12.90, 3.42
    ro = Op(m, 2 * RR, YR - RR, YR + RR, 'oval', n=36)
    if lmlib.FLACH:
        h.scheibe(w, m, YR, [(RR + .4, .05), (RR + .02, .06)], 16, S, **SAND)
        h.scheibe(w, m, YR, [(RR, .08), (0, .081)], 14, GL, **NN)
        ro.flach = True
    else:
        h.sweep(S, ro.contour(), [(.46, 0), (.42, .07), (.30, .09), (.24, .0), (.06, -.10), (.04, -.22), (0, -.24), (0, -.50)], w=w, plane='v', closed=True, **SAND)
        s = ro.ss()
        h.between(w, s, ro.lo(s) - .01, ro.hi(s) + .01, -.48, GL, **NN)
        radfenster(h, w, m, YR, RR, -.40)
    kl = [Op(m + q * 4.72, .96, 17.10, 18.10, 'oval', n=14) for q in (-1, 1)]
    for o in kl:
        if lmlib.FLACH:
            o.flach = True
            continue
        h.sweep(S, o.contour(), [(.16, 0), (.13, .06), (0, .02), (0, -.2)], w=w, plane='v', closed=True, **SAND)
        s = o.ss()
        h.between(w, s, o.lo(s), o.hi(s), -.19, S, **DU)
    bl = [Op(m + (i - 2.5) * .98, .62, 7.45, 8.25, 'arch', n=8) for i in range(6)]
    for o in bl:
        feld(h, w, o, .20, S, **DU)
    sch = [Op(m, .26, 22.75, 24.25, 'rect'), Op(m - .42, .56, 23.45, 23.70, 'rect'), Op(m + .42, .56, 23.45, 23.70, 'rect')]
    for o in sch:
        feld(h, w, o, .25, S, ash=0, age=1)
    GF, st = 29.35, 8.95 / 7.45
    G = [(0, GF - st * QB), (m, GF), (2 * m, GF - st * QB)]
    giebelwand(h, w, G, 6.4, [ro] + kl + bl + sch, 0, S, **A)
    fries(h, w, .5, 2 * m - .5, 19.04, 19.56, .16, .70)
    h.sweep(S, [(0, -1.3), (0, 0), (2 * m, 0), (2 * m, -1.3)], [(0, 19.55), (.10, 19.62), (.16, 19.80), (.30, 19.88), (.30, 20.08), (0, 20.45)], w=w, caps=True, **DU)
    # Untergeschoss
    u = Wand([(x0 - .26, QZ + .30), (x1 + .26, QZ + .30)])
    V = [bogenfenster(h, u, u.L / 2 + q, .56, 3.70, 5.40, .18, .36, 0) for q in (-2.05, -.95, .95, 2.05)]
    h.panel(u, 0, u.L, UK, 6.35, V, 0, S, **A)
    L_ = lambda e: [(x0 - e, ZA + .2), (x0 - e, QZ + e), (x1 + e, QZ + e), (x1 + e, ZA + .2)]
    sims(h, L_(.28), 6.12, 6.55, .10)
    platten(h, L_(.34), 6.48, L_(0.0), 7.05, 2, ohne=(3,))
    h.sweep(S, L_(.28), [(.12, UK), (.12, .70), (0, .92)], caps=True, **DU)
    # Giebelschrägen
    P = [(-.40, G[0][1] - .40 * st), (m, GF), (2 * m + .40, G[0][1] - .40 * st)]
    giebelkante(h, w, P, .44, .16, .55, S, age=.82)
    fuge(h, S, [(x0 - .3, G[0][1] - .3 * st, QZ - .42), (x1 + .3, G[0][1] - .3 * st, QZ - .42), (QX, GF, QZ - .42)], (0, 0, -1), **DU)
    c = (QX, QZ - .12)
    kreuzblume(h, c, GF + .25, 2.80, .55, S, age=.90)
    for q in (0, 2 * m):                                     # kleine Blume auf dem Giebelfuß
        g_ = w.xz(q, -.18)
        h.lathe(S, g_, [(.30, 20.0), (.30, 20.75), (.36, 20.85), (.0, 21.35)], 4, **DU)
        knauf(h, g_, 21.1, .75, .20)
    if not lmlib.GROB:                                       # Schmiedestrebe hinter der Blume
        gr, h.grp = h.grp, 'nah'
        h.tube(EI, [(QX, GF - .1, QZ - 2.0), (QX, GF + .75, QZ - 1.5), (QX, GF + 1.75, QZ - .35)], .03, 5, **NN)
        for a in range(2):
            h.tube(EI, [(QX, GF + .35 + .28 * math.sin(t) * (1 - t / 14), QZ - 1.05 - .28 * math.cos(t) * (1 - t / 14)) for t in np.linspace(0, 9, 16)], .02, 4, **NN) if a == 0 else None
        h.grp = gr
    # Eckpfeiler: je einer auf Stirn- und Langseite, die Ecke bleibt eingezogen
    for q in (-1, 1):
        s = m + q * (QB - .72)
        pfeiler(h, w, s, 1.36, [(UK, 6.35, 1.08), (7.10, 11.95, .86), (12.85, 15.35, .62)], 16.45)
        v = Wand([(x1, QZ), (x1, ZN)]) if q > 0 else Wand([(x0, ZN), (x0, QZ)])
        s = .72 if q > 0 else v.L - .72
        pfeiler(h, v, s, 1.36, [(UK, 6.35, 1.08), (7.10, 11.95, .86), (12.85, 15.35, .62)], 16.45)
        h.rect(v, 0, v.L, 6.4, 20.7, 0, S, **A)
        v2 = Wand([(x1 + .26, QZ + .30), (x1 + .26, ZA)]) if q > 0 else Wand([(x0 - .26, ZA), (x0 - .26, QZ + .30)])
        h.rect(v2, 0, v2.L, UK, 6.35, 0, S, **A)
        l = (.42, v.L) if q > 0 else (0, v.L - .42)
        fries(h, v, *l, 19.80, 20.32, .12, .72)
        traufe(h, [v.xz(l[0]), v.xz(l[1])], 20.32, 20.80, .24)
        if q < 0:
            fallrohr(h, v, v.L - 1.75, 15.0, 20.8, .16)
        else:
            fallrohr(h, v, 1.95, 7.2, 20.8, .16)


def radfenster(h, w, m, y, R, d):
    """Radfenster: Nabe, zwölf Speichen mit Rundbögen, Außenkranz aus Kreisen"""
    k = dict(ash=0, age=.62)
    n = 12
    if lmlib.GROB:
        for i in range(n):
            a = 2 * math.pi * i / n
            h.tube(S, [punkt(w, m + r * math.cos(a), y + r * math.sin(a), d) for r in (.6, R)], .09, 4, **k)
        return
    gr, h.grp = h.grp, 'nah'
    h.scheibe(w, m, y, [(.78, d), (.74, d + .10), (.52, d + .12), (.46, d + .02)], 20, S, **k)
    reif(h, w, m, y, .24, d + .02, .05, S, 12, seg=5, **k)
    r1 = 2.42
    b = r1 * math.sin(math.pi / n)
    for i in range(n):
        a = 2 * math.pi * i / n
        h.tube(S, [punkt(w, m + r * math.cos(a), y + r * math.sin(a), d + .02) for r in (.72, r1)], .075, 6, **k)
        c = a + math.pi / n
        rc = r1 * math.cos(math.pi / n)
        reif(h, w, m + rc * math.cos(c), y + rc * math.sin(c), b, d + .02, .075, S, 8, math.degrees(c) - 92, math.degrees(c) + 92, 5, **k)
        q = R - .30
        reif(h, w, m + q * math.cos(a), y + q * math.sin(a), .30, d + .02, .055, S, 10, seg=4, **k)
    h.grp = gr


# ---------------------------------------------------------------- Chor
FW, PW = (0.0, 39.0, -39.0, 78.0, -78.0), (19.5, -19.5, 58.5, -58.5)


def bogenwand(r, a0=100.0, a1=-100.0, n=48):
    return [(XA + r * math.cos(t), r * math.sin(t)) for t in np.radians(np.linspace(a0, a1, n + 1))]


def apsis(g):
    A0 = 100.0
    s_ = lambda w, a: math.radians(A0 - a) * w.L / math.radians(2 * A0)
    wo, wu = Wand(bogenwand(RU), glatt=True, ds=.8), Wand(bogenwand(RA), glatt=True, ds=.6)
    U = [bogenfenster(g, wo, s_(wo, a), .98, 2.62, 4.20, .30, .42, .14, GL, None, 3) for a in FW[:3]]
    g.panel(wo, 0, wo.L, UK, 5.55, U, 0, S, **A)
    n = 24 if not lmlib.GROB else 12
    R = lambda r: bogenwand(r, n=n)
    p = lambda r: [tuple(q) for q in R(r)]
    g.sweep(S, p(RU), [(.12, UK), (.12, .70), (0, .92)], caps=True, **DU)
    g.sweep(S, p(RU), [(0, 5.20), (.10, 5.28), (.10, 5.42), (.22, 5.50), (.22, 5.66), (.1, 5.72)], caps=True, **DU)
    k = 5 if not lmlib.GROB else 1
    for i in range(k):                                       # Steinplatten zwischen Unter- und Obergeschoss
        r0, r1 = RU + .16 - (RU + .16 - RA) * i / k, RU + .16 - (RU + .16 - RA) * (i + 1) / k
        y0, y1 = 5.68 + 1.70 * i / k, 5.68 + 1.70 * (i + 1) / k
        t = .08 if k > 1 else 0
        if t:
            g.sweep(S, p(r0), [(0, y0), (0, y0 + t)], caps=False, **DU)
        regel(g, S, [(x, y0 + t, z) for x, z in R(r0)], [(x, y1, z) for x, z in R(r1)], **DU)
    O = [bogenfenster(g, wu, s_(wu, a), 1.60, 7.78, 12.62, .34, .48, .18, GL, None, 4) for a in FW]
    g.panel(wu, 0, wu.L, 7.2, 14.6, O, 0, S, **A)
    fries(g, wu, 0, wu.L, 14.00, 14.54, .15, .86)
    q = p(RA)
    traufe(g, q, 14.50, 15.02, .30)
    for a in PW:
        t = math.radians(a)
        o = np.array([math.cos(t), math.sin(t)])
        c = lambda r: (XA + o[0] * r, o[1] * r)
        e = np.array([o[1], -o[0]])
        v = Wand([tuple(np.array(c(RA - .05)) - e * 1.0), tuple(np.array(c(RA - .05)) + e * 1.0)])
        pfeiler(g, v, 1.0, .74, [(5.6, 7.45, 1.85), (9.60, 12.45, .72)], 13.45)
        u = Wand([tuple(np.array(c(RU - .05)) - e * 1.0), tuple(np.array(c(RU - .05)) + e * 1.0)])
        pfeiler(g, u, 1.0, .86, [(UK, 3.85, 1.20), (4.75, 6.65, .55)], 6.67)
        if not lmlib.FLACH:                                  # Giebelchen auf dem unteren Pfeiler
            flaeche(g, u, [(.52, 6.65), (1.48, 6.65), (1.0, 7.45)], .58, S, **SAND)
            giebelkante(g, u, [(.50, 6.65), (1.0, 7.45), (1.50, 6.65)], .15, .66, .0, S, age=.85)
            knauf(g, u.xz(1.0, .52), 7.42, .62, .16)
            for q_ in (-1, 1):
                g.dach(S, [punkt(u, 1 + q_ * .50, 6.62, .64), punkt(u, 1, 7.46, .64), punkt(u, 1, 7.46, -1.0), punkt(u, 1 + q_ * .50, 6.62, -1.0)], **DU)
    # Chorjoch
    for z in (-1, 1):
        P = [(XO - .4, z * RA), (XA, z * RA)][::z]
        v = Wand(P)
        g.rect(v, 0, v.L, 5.0, 14.8, 0, S, **A)
        fries(g, v, 0, v.L, 14.00, 14.54, .15, .86)
        traufe(g, P, 14.50, 15.02, .30)
        g.dach(D, [(XO - .1, 15.03, z * (RA + .42)), (XA, 15.03, z * (RA + .42)), (XA, 23.10, 0), (XO - .1, 23.10, 0)], **SCH)
    K = [(x, 15.03, z) for x, z in bogenwand(RA + .42, 90, -90, 20 if not lmlib.GROB else 10)]
    if lmlib.GROB:
        for a_, b_ in zip(K[:-1], K[1:]):
            g.dach(D, [a_, b_, (XA, 23.10, 0)], **SCH)
    else:
        M = [(XA + (x - XA) * .04, 22.78, z * .04) for x, _, z in K]
        regel(g, D, K, M, teile=4, **SCH)
    fernprofil(g, KU, (XA, 0), [(.30, 22.7), (.20, 23.0), (.10, 23.2), (.17, 23.35), (.08, 23.5), (.17, 23.7), (.08, 23.85), (.15, 24.05), (.07, 24.2), (.20, 24.55), (.06, 24.7), (0, 24.9)], 8, **KK)
    if not lmlib.FLACH:
        g.tube(EI, [(XA, 24.6, 0), (XA, 27.2, 0)], .035, 5, **NN)
        g.tube(EI, [(XA, 26.2, -.62), (XA, 26.2, .62)], .03, 4, **NN)
        reif_ = [(XA, 26.2 + .36 * math.sin(t), .36 * math.cos(t)) for t in np.linspace(0, 2 * math.pi, 15)]
        g.tube(EI, reif_, .022, 4, **NN)
    for a in (58.0, 0.0, -58.0):
        t = math.radians(a)
        r = 4.30
        luke(g, (XA + r * math.cos(t), 17.75, r * math.sin(t)), (math.cos(t), math.sin(t)), .36, .42)


def ostgiebel(g):
    """Giebel des Mittelschiffs über dem Chor mit steigendem Bogenfries und Schornstein"""
    w = Wand([(XO, ZN), (XO, -ZN)])
    m, GF, st = ZN, 28.60, 1.055
    G = [(0, GF - st * m), (m, GF), (2 * m, GF - st * m)]
    sl = [Op(m + q * 3.35, .24, 20.9, 22.1, 'rect') for q in (-1, 1)]
    for o in sl:
        feld(g, w, o, .2, S, **DU)
    giebelwand(g, w, G, 14.0, sl, 0, S, **AO)
    giebelkante(g, w, [(-.5, G[0][1] - .5 * st), (m, GF), (2 * m + .5, G[0][1] - .5 * st)], .40, .18, .45, S, age=.82)
    fuge(g, S, [(XO - .40, G[0][1], -ZN), (XO - .40, G[0][1], ZN), (XO - .40, GF, 0)], (-1, 0, 0), **DU)
    if not lmlib.GROB:                                       # treppenförmig steigende Bögen
        gr, g.grp = g.grp, 'nah'
        n, b_ = 6, 1.06
        for q in (-1, 1):
            for i in range(n):
                a, b = .42 + i * b_, .42 + (i + 1) * b_
                y = GF - st * b - .30
                s = sorted((m + q * a, m + q * b))
                o = Op(sum(s) / 2, .72, y - .46, y - .20, 'arch', n=10)
                g.panel(w, *s, y - .46, y + .80, [o], .14, S, **SAND)
                g.sweep(S, o.contour(), [(0, .14), (0, 0)], w=w, plane='v', **DU)
                for e, f in ((s[0], o.a), (o.b, s[1])):
                    g.box(w, e, f, y - .66, y - .46, 0, .14, S, faces='flrb', **DU)
        g.grp = gr
    c = quadrat(XO - .42, 0, .62, .74)                        # Schornstein auf dem First
    waende(g, c, 26.8, 30.75, **SAND)
    if not lmlib.GROB:
        for v in seiten(c):
            for s in np.linspace(.22, v.L - .22, 3):
                g.box(v, s - .13, s + .13, 29.0, 30.35, 0, .05, S, faces='flrtb', **DU)
    g.sweep(S, c, [(0, 28.45), (.10, 28.52), (.10, 28.66), (0, 28.76)], closed=True, **DU)
    g.sweep(S, c, [(0, 30.42), (.10, 30.50), (.16, 30.66), (.16, 30.86), (-.2, 30.98)], closed=True, **DU)
    g.poly(EI, [(x, 30.92, z) for x, z in quadrat(XO - .42, 0, .46, .58)], n=(0, 1, 0), **NN)


def chorturm(h):
    a = lambda r: lmlib.achteck(r, None, FT)
    P = a(1.95)
    for w in seiten(P):
        m = w.L / 2
        o = Op(m, 1.10, 21.15, 22.62, 'arch', n=12)
        if lmlib.FLACH:
            o.flach = True
            s = o.ss()
            h.between(w, s, o.lo(s) + .1, o.hi(s) - .1, .05, GL, **NN)
        else:
            f = Op(m, .60, 21.25, 22.50, 'arch', n=10)
            h.sweep(S, o.contour(), [(.12, 0), (.10, .06), (0, .02), (0, -.24)], w=w, plane='v', **SAND)
            h.sweep(S, f.contour(), [(0, 0), (-.03, -.2)], w=w, plane='v', base=-.24, **SAND)
            s = o.ss()
            giebelwand(h, w, list(zip(s, o.hi(s))), 21.10, [f], -.24, S, **A)
            e = f.ss()
            h.between(w, e, f.lo(e), f.hi(e), -.42, GL, **NN)
            fuge(h, S, [punkt(w, o.a, 21.15, .02), punkt(w, o.b, 21.15, .02), punkt(w, o.b, 21.26, -.44), punkt(w, o.a, 21.26, -.44)], (0, 1, 0), **DU)
        h.panel(w, 0, w.L, 14.5, 24.0, [o], 0, S, **A)
        if not lmlib.GROB:                                   # Hängebögen unter der Traufe
            fries(h, w, .10, w.L - .10, 23.30, 23.72, .10, .68)
    for q in a(1.98):
        saeule(h, q, 21.12, 22.66, .11, segs=6)
    h.sweep(S, P, [(0, 20.40), (.10, 20.48), (.16, 20.62), (.26, 20.70), (.26, 20.86), (0, 21.12)], closed=True, **DU)
    h.sweep(S, P, [(0, 23.70), (.10, 23.76), (.14, 23.92), (.18, 23.98), (.18, 24.08), (-.1, 24.08)], closed=True, **DU)
    h.sweep(KU, P, [(.12, 24.06), (.28, 24.08), (.36, 24.16), (.36, 24.30), (.26, 24.30), (.12, 24.24)], closed=True, **KK)
    # quadratischer Unterbau mit Bogenfries und abgetreppten Ecken
    x0, x1, z1 = QX + QB, 14.46, 11.02
    B = [(x0, z1), (x1, z1), (x1, RA - .1)]
    for p, q in zip(B[:-1], B[1:]):
        w = Wand([p, q])
        h.rect(w, 0, w.L, UK, 14.5, 0, S, **A)
        fries(h, w, 0, w.L, 13.62, 14.14, .14, .74)
        if not lmlib.FLACH:
            for s in ((w.L - .7, w.L) if p[1] == q[1] else (0, .7),):
                h.box(w, *s, 5.0, 14.1, 0, .13, S, faces='flr', **A)
    sims(h, B, 14.14, 14.70, .28)
    e = .24
    q0, q1, z0 = 2 * FT[0] - x1, x1 + e, 2 * FT[1] - z1
    R = [(q0, z1 + e), (q1, z1 + e), (q1, z1 + e), (q1, z0), (q1, z0), (q0, z0), (q0, z0), (q0, z1 + e)]
    platten(h, R, 14.62, a(2.0), 16.20, 5)
    fallrohr(h, Wand([(x1, z1), (x1, 6.0)]), 2.35, 5.0, 14.0, .12)
    dach_ring(h, D, [(a(2.24), 24.22), (a(1.52), 25.75), (a(.14), 32.75)], **SCH)
    for i in (0, 2, 4, 6):
        t = math.radians(90 - 45 * i)
        o = (math.cos(t), math.sin(t))
        luke(h, (FT[0] + o[0] * 1.08, 27.85, FT[1] + o[1] * 1.08), o, .24, .40, .6)
    fernprofil(h, EI, FT, [(.22, 32.55), (.13, 32.9), (.07, 33.2), (.06, 33.3), (.24, 33.42), (.27, 33.55), (.12, 33.72), (.03, 33.9)], 8, **NN)
    if not lmlib.FLACH:
        h.tube(EI, [(FT[0], 33.6, FT[1]), (FT[0], 35.4, FT[1])], .028, 4, **NN)
        for t in (0, 90):
            q = (math.cos(math.radians(t)) * .42, math.sin(math.radians(t)) * .42)
            h.tube(EI, [(FT[0] - q[0], 34.7, FT[1] - q[1]), (FT[0] + q[0], 34.7, FT[1] + q[1])], .022, 4, **NN)


def choranbau(h):
    """niedriger Anbau neben der Apsis: Zeltdach, nach Osten eine kleine Rundung mit dreiteiligem Fenster, im Winkel zum Querhaus der Seiteneingang"""
    x0, x1, z0, z1 = 13.20, 19.50, 6.0, 13.95
    w = Wand([(x0, z1), (x1, z1)])
    V = [bogenfenster(h, w, s, .56, 2.40, 4.00, .18, .36, 0) for s in (1.35, 2.25, 4.05, 4.95)]
    h.panel(w, 0, w.L, UK, 5.3, V, 0, S, **A)
    v = Wand([(x1, z1), (x1, z0)])
    h.rect(v, 0, v.L, UK, 5.3, 0, S, **A)
    k = [(x0, 12.0), (x0, z1), (x1, z1), (x1, z0)]
    h.rect(Wand(k[:2]), 0, z1 - 12.0, UK, 5.3, 0, S, **A)
    h.sweep(S, k, [(.12, UK), (.12, .70), (0, .92)], caps=True, **DU)
    traufe(h, k, 5.05, 5.42, .20)
    yt, yf, zm, e = 5.44, 10.35, 10.55, .30
    F0 = (16.55, yf, zm)
    E_ = [(x0 - e, yt, z1 + e), (x1 + e, yt, z1 + e), (x1 + e, yt, 2 * zm - z1 - e), (x0 - e, yt, 2 * zm - z1 - e)]
    for p, q in zip(E_, E_[1:] + E_[:1]):
        h.dach(D, [p, q, F0], **SCH)
    fernprofil(h, KU, (F0[0], zm), [(.20, 10.15), (.14, 10.5), (.06, 10.7), (.16, 10.85), (.05, 11.0), (.04, 11.6), (0, 11.65)], 6, **KK)
    xq, ze = QX + QB, 13.20                                  # Seiteneingang mit Pultdach, nur durch Freitreppe und Dachreste belegt
    u = Wand([(xq, ze), (x0, ze)])
    o = Op(1.45, 1.10, .75, 2.75, 'arch', n=10)
    if lmlib.FLACH:
        o.flach = True
    else:
        h.sweep(S, o.contour(), [(.16, 0), (.12, .05), (0, 0), (0, -.35)], w=u, plane='v', **SAND)
        s = o.ss()
        h.between(u, s, o.lo(s), o.hi(s), -.33, 'TuerBraun', ash=0, age=.45)
    h.panel(u, 0, u.L, UK, 5.1, [o], 0, S, **A)
    sims(h, [(xq, ze), (x0, ze)], 4.85, 5.20, .20)
    h.dach(D, [(xq, 5.16, ze + .26), (x0 + .5, 5.16, ze + .26), (x0 + .5, 8.4, 10.3), (xq, 8.4, 10.3)], **SCH)
    for i in range(5):
        y = .75 - .15 * i
        h.box(u, .75, 2.15, UK if i == 4 else y - .16, y, 0, .35 + .30 * i, 'StufenSand', faces='ftlr', ash=0, age=.5)
    c, r = (19.55, 10.70), 2.30
    R = [(c[0] + r * math.cos(t), c[1] + r * math.sin(t)) for t in np.radians(np.linspace(90, -80, 17))]
    u = Wand(R, glatt=True, ds=.5)
    s0 = r * math.radians(90)
    O = [bogenfenster(h, u, s0 + q * .92, .60, 2.05, 3.85, .15, .36, 0) for q in (-1, 0, 1)]
    h.panel(u, 0, u.L, UK, 5.3, O, 0, S, **A)
    for q in (-.46, .46):
        saeule(h, u.xz(s0 + q, .02), 2.05, 3.95, .12, k=HELL)
    h.sweep(S, R, [(.12, UK), (.12, .70), (0, .92)], caps=True, **DU)
    zahn(h, u, .1, u.L - .1, 4.95, .14, .62, .10)
    traufe(h, R, 5.05, 5.42, .20)
    T = [(c[0] + (r + e) * math.cos(t), yt, c[1] + (r + e) * math.sin(t)) for t in np.radians(np.linspace(90, -90, 13))]
    for a, b in zip(T[:-1], T[1:]):
        h.dach(D, [a, b, (c[0] + .1, 9.0, c[1])], **SCH)
    fernprofil(h, KU, (c[0] + .1, c[1]), [(.16, 8.75), (.10, 9.0), (.05, 9.15), (.13, 9.3), (0, 9.42)], 6, **KK)
    for s in (.40, 3.15, w.L - .40):
        pfeiler(h, w, s, .66, [(UK, 3.9, .60)], 4.7)
    pfeiler(h, v, .42, .74, [(UK, 3.9, .72)], 4.7)


# ---------------------------------------------------------------- Zusammenbau
def kollision(g):
    g.kol(plan(4.15, 5.65, 2.95, 4.35), UK, 20.0)
    g.kol(quadrat(TX, 0, 4.0), 20.0, DY)
    g.kol(quadrat(TX, 0, 3.1), DY, 58.0)
    g.kol(quadrat((KX1 + QX - QB) / 2, 0, (QX - QB - KX1) / 2, ZA + .3), UK, 16.0)
    g.kol(quadrat(QX, 0, QB + .3, QZ + .4), UK, 21.0)
    g.kol(quadrat((KX1 + XO) / 2, 0, (XO - KX1) / 2, ZN), 16.0, 21.0)
    for q in (-1, 1):
        g.kol([(x, q * z) for x, z in quadrat((XK + KX1) / 2, 8.2, (KX1 - XK) / 2 + .3, 3.65)][::q], UK, 15.0)
        g.kol([(x, q * z) for x, z in lmlib.achteck(1.9, None, FT)][::q], UK, 24.0)
        g.kol([(x, q * z) for x, z in quadrat(15.0, 9.8, 4.4, 3.9)][::q], UK, 6.0)
        g.kol([(x, q * z) for x, z in lmlib.achteck(2.25, None, (19.35, 10.15))][::q], UK, 6.0)
    g.kol(bogenwand(RU, 90, -90, 10) + [(XO, -RU), (XO, RU)], UK, 6.0)
    g.kol(bogenwand(RA, 90, -90, 10) + [(XO, -RA), (XO, RA)], 6.0, 15.0)


def steinbild(P, N):
    """Der Turm ist oben fast schwarz, unten rötlich braun; Wetterseite im Westen heller nachgedunkelt, Südwände am hellsten"""
    y, x = P[:, 1], P[:, 0]
    a = .09 * np.sin(x * .83 + y * .47) * np.sin(P[:, 2] * .71 - y * .33)
    a = a + np.where(x < -17.2, np.interp(y, [6, 22, 40, 60], [0, .06, .16, .20]), np.interp(y, [6, 14, 22, 30], [-.06, 0, .03, .10]))
    return a + .05 * np.clip(-N[:, 2], 0, 1) - .06 * np.clip(N[:, 0], 0, 1) * (x > 10)


def versetzt(ziel, t, dz):
    """Bauteil t um dz nach Süden versetzt anfügen"""
    for L in t.ch.values():
        for q in L:
            q[0][:, 2] += dz
    anfuegen(ziel, t)


def bau():
    g, h, t = Geo(), Geo(), Geo()
    turmschaft(t)
    glockenstube(t)
    umgang(t)
    helm(t)
    vorhalle(t)
    versetzt(g, t, TZ)
    hauptdach(g)
    ostgiebel(g)
    apsis(g)
    kapelle(h)
    seitenschiff(h)
    mittelschiff(h)
    querhaus(h)
    chorturm(h)
    choranbau(h)
    anfuegen(g, h)
    spiegeln(g, h)
    farbbild(g, S, steinbild)
    if not lmlib.GROB:
        kollision(g)
    return g


def umriss():
    """fernste Stufe: geschlossene Körper mit unter 1500 Dreiecken"""
    alt = lmlib.GROB, lmlib.FLACH
    lmlib.GROB, lmlib.FLACH = .02, True
    g, h, t = Geo(), Geo(), Geo()

    def mauer(q, P, y0, y1, **k):
        for a, b in zip(P, P[1:] + P[:1]):
            if math.dist(a, b) > 1e-3:
                fuge(q, S, [(a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y1, b[1]), (a[0], y1, a[1])], (a[1] - b[1], 0, b[0] - a[0]), **(k or A))

    def korpus(q, P, y0, y1, mat=S, **k):
        mauer(q, P, y0, y1, **k)
        q.dach(S, [(x, y1, z) for x, z in P], **DU)

    def helm_(q, mat, P, y0, c, y1, r=0.0, **k):
        n = len(P)
        for i in range(n):
            a, b = P[i], P[(i + 1) % n]
            if r:
                A_, B_ = ((c[0] + (p[0] - c[0]) * r, y1, c[1] + (p[1] - c[1]) * r) for p in (a, b))
                q.dach(mat, [(a[0], y0, a[1]), (b[0], y0, b[1]), B_, A_], **k)
            else:
                q.dach(mat, [(a[0], y0, a[1]), (b[0], y0, b[1]), (c[0], y1, c[1])], **k)
    SW = dict(ash=0, age=.88)
    # Turm
    kreuz_ = lambda r_, b: [(TX + x, z) for x, z in ((-b, b), (-b, r_), (b, r_), (b, b), (r_, b), (r_, -b), (b, -b), (b, -r_), (-b, -r_), (-b, -b), (-r_, -b), (-r_, b))]
    U = [kreuz_(5.8, 4.62), kreuz_(4.90, 4.20), kreuz_(RK, HK)]
    for P, y0, y1 in ((U[0], UK, 20.6), (U[1], 20.6, 27.8)):
        mauer(t, P, y0, y1, **AT)
    absatz(t, S, U[0], 20.6, U[1], 20.61, **DU)
    absatz(t, S, U[1], 27.8, U[2], 27.81, **DU)
    mauer(t, U[2], 27.8, 43.95, **AT)
    t.dach(S, [(x, 43.95, z) for x, z in U[2]], **DU)
    for i, w in enumerate(seiten(quadrat(TX, 0, RK))):
        t.box(w, w.L / 2 - 1.75, w.L / 2 + 1.75, 29.6, 40.2, 0, .04, 'LadenBraun', faces='f', ash=0, age=.9)
        if i != 1:
            v = Wand([w.xz(0, .47), w.xz(w.L, .47)])
            t.box(v, w.L / 2 - 1.2, w.L / 2 + 1.2, 21.7, 25.0, 0, .04, GL, faces='f', **NN)
    mauer(t, quadrat(TX, 0, 3.10), 43.95, 48.0, **SAND)
    for w in seiten(quadrat(TX, 0, 3.10)):
        m = w.L / 2
        flaeche(t, w, [(m - 2.85, 48.0), (m + 2.85, 48.0), (m, 58.8)], 0, S, **SAND)
        t.scheibe(w, m, 49.92, [(1.10, .05), (0, .051)], 8, 'Zifferblatt', **NN)
        for q in (-1, 1):
            t.dach(S, [punkt(w, m + q * 2.85, 48.0, 0), punkt(w, m, 58.8, 0), punkt(w, m, 58.8, -1.2), punkt(w, m + q * 2.85, 48.0, -1.2)], **SW)
    for x in (-1, 1):
        for z in (-1, 1):
            c = (TX + x * 3.47, z * 3.47)
            P = [(c[0] - .95, c[1]), (c[0], c[1] + .95), (c[0] + .95, c[1]), (c[0], c[1] - .95)]
            mauer(t, P, 43.95, 47.9, **SAND)
            helm_(t, S, P, 47.9, c, 55.4, **SW)
    a = lambda r, c=C: lmlib.achteck(r, None, c)
    helm_(t, S, a(2.95), 48.0, C, 57.7, 2.36 / 2.95, **SW)
    helm_(t, S, a(2.36), 57.7, C, 68.6, 1.36 / 2.36, **SW)
    helm_(t, S, a(1.26), 68.6, C, 76.6, .62 / 1.26, **SW)
    mauer(t, a(.85), 76.4, 79.6, **SW)
    helm_(t, S, a(.85), 79.6, C, 80.9, **SW)
    # Vorhalle
    P = [(-28.95, 2.93), (TX - 4.1, 2.93), (TX - 4.1, -2.93), (-28.95, -2.93)]
    mauer(t, P, UK, 7.1, **AT)
    w = Wand([P[3], P[0]])
    flaeche(t, w, [(0, 7.1), (w.L, 7.1), (w.L / 2, 10.2)], 0, S, **A)
    t.box(w, w.L / 2 - 1.9, w.L / 2 + 1.9, .4, 6.6, 0, .04, 'LadenBraun', faces='f', ash=0, age=.9)
    for q in (-1, 1):
        t.dach(KU, [(-29.1, 7.0, q * 3.2), (TX - 4.1, 7.0, q * 3.2), (TX - 4.1, 10.3, 0), (-29.1, 10.3, 0)], ash=0, age=.18)
    # Westkapelle mit Treppenturm
    P = [(XK - .1, 4.0), (XK - .1, ZK + .1), (KX1, ZK + .1), (KX1, 4.0)]
    mauer(h, P, UK, 14.7, **A)
    x0, x1, z0, z1 = XK - .24, KX1 + .05, 5.05, ZK + .24
    platten(h, [(x0, z1), (x1, z1), (x1, z1), (x1, z0), (x1, z0), (x0, z0), (x0, z0), (x0, z1)], 14.7, a(2.1, TC), 16.8, 1)
    mauer(h, a(2.05, TC), 16.8, 20.4, **A)
    helm_(h, S, a(2.2, TC), 20.4, TC, 31.0, .42, **SW)
    helm_(h, S, a(.72, TC), 31.0, TC, 34.0, .5, **SW)
    helm_(h, S, a(.42, TC), 33.6, TC, 36.5, **SW)
    vw, vs = Wand([P[0], P[1]]), Wand([P[1], P[2]])
    for w, m in ((vw, 5.1), (vs, 2.3)):
        h.box(w, m - .9, m + .9, 7.9, 12.7, 0, .04, GL, faces='f', **NN)
    # Schiff, Querhaus
    korpus(h, [(KX1, ZA + .1), (QX - QB, ZA + .1), (QX - QB, 0), (KX1, 0)], UK, 15.0)
    h.dach(D, [(KX1, 15.05, ZA + .4), (QX - QB, 15.05, ZA + .4), (QX - QB, 19.0, ZN), (KX1, 19.0, ZN)], **SCH)
    w = Wand([(KX1, ZA + .1), (QX - QB, ZA + .1)])
    for x in FX:
        h.box(w, x - KX1 - .75, x - KX1 + .75, 7.6, 13.3, 0, .04, GL, faces='f', **NN)
    mauer(g, [(KX1, ZN), (XO, ZN), (XO, -ZN), (KX1, -ZN)], 0, 20.85, **A)
    w = Wand([(XO, ZN), (XO, -ZN)])
    flaeche(g, w, [(0, 20.85), (w.L, 20.85), (ZN, 28.6)], 0, S, **AO)
    w = Wand([(KX1, -ZN), (KX1, ZN)])
    flaeche(g, w, [(0, 20.85), (w.L, 20.85), (ZN, 28.6)], 0, S, **A)
    hauptdach(g)
    korpus(g, quadrat(XO - .42, 0, .62, .74), 26.8, 30.9)
    korpus(h, [(QX - QB, QZ), (QX + QB, QZ), (QX + QB, 0), (QX - QB, 0)], UK, 20.4)
    w = Wand([(QX - QB, QZ), (QX + QB, QZ)])
    flaeche(h, w, [(0, 20.4), (w.L, 20.4), (QB, 29.6)], 0, S, **A)
    fuge(h, S, [(QX - QB, 20.4, QZ - .5), (QX + QB, 20.4, QZ - .5), (QX, 29.6, QZ - .5)], (0, 0, -1), **DU)
    for q in (-1, 1):
        h.dach(S, [(QX + q * (QB + .1), 20.4, QZ + .1), (QX, 29.7, QZ + .1), (QX, 29.7, QZ - .5), (QX + q * (QB + .1), 20.4, QZ - .5)], **DU)
        s = QB + q * (QB - .72)
        h.box(w, s - .68, s + .68, UK, 15.6, 0, .85, S, faces='flrt', **A)
    h.scheibe(w, QB, 12.9, [(3.42, .05), (0, .051)], 12, GL, **NN)
    helm_(h, S, [(QX - .3, QZ + .1), (QX + .3, QZ + .1), (QX + .3, QZ - .4), (QX - .3, QZ - .4)], 29.4, (QX, QZ - .15), 32.3, **SW)
    # Chor
    for r_, y0, y1, n in ((RU, UK, 5.7, 10), (RA, 5.0, 15.0, 10)):
        P = bogenwand(r_, 90, -90, n) + [(XO - .4, -r_), (XO - .4, r_)]
        korpus(g, P, y0, y1)
    K = bogenwand(RA + .42, 90, -90, 10)
    for p, q in zip(K[:-1], K[1:]):
        g.dach(D, [(p[0], 15.03, p[1]), (q[0], 15.03, q[1]), (XA, 23.1, 0)], **SCH)
    for z in (-1, 1):
        g.dach(D, [(XO - .1, 15.03, z * (RA + .42)), (XA, 15.03, z * (RA + .42)), (XA, 23.1, 0), (XO - .1, 23.1, 0)], **SCH)
    for f in FW:
        c = np.radians([f + 7.6, f - 7.6])
        w = Wand([(XA + (RA + .02) * math.cos(b), (RA + .02) * math.sin(b)) for b in c])
        g.box(w, 0, w.L, 7.8, 13.2, 0, .06, GL, faces='f', **NN)
    # Chorflankenturm, Anbau
    korpus(h, [(QX + QB, 11.02), (14.46, 11.02), (14.46, 5.0), (QX + QB, 5.0)], UK, 15.2)
    mauer(h, a(1.98, FT), 14.5, 24.1, **A)
    helm_(h, D, a(2.28, FT), 24.1, FT, 25.75, .67, **SCH)
    helm_(h, D, a(1.52, FT), 25.75, FT, 33.6, **SCH)
    P = [(13.2, 13.95), (19.5, 13.95), (19.5, 5.0), (13.2, 5.0)]
    korpus(h, P, UK, 5.4)
    helm_(h, D, [(12.9, 14.25), (19.8, 14.25), (19.8, 6.85), (12.9, 6.85)], 5.44, (16.55, 10.55), 10.35, **SCH)
    c = (19.55, 10.70)
    P = [(c[0] + 2.4 * math.cos(b), c[1] + 2.4 * math.sin(b)) for b in np.radians(np.linspace(90, -90, 7))]
    mauer(h, P + [(19.0, P[-1][1]), (19.0, P[0][1])], UK, 5.4, **A)
    helm_(h, D, [(c[0] + (x - c[0]) * 1.1, c[1] + (z - c[1]) * 1.1) for x, z in P] + [(19.0, c[1] - 2.6), (19.0, c[1] + 2.6)], 5.4, c, 9.0, **SCH)
    korpus(h, [(QX + QB, 13.2), (13.2, 13.2), (13.2, 9.0), (QX + QB, 9.0)], UK, 6.2)
    versetzt(g, t, TZ)
    anfuegen(g, h)
    spiegeln(g, h)
    farbbild(g, S, steinbild)
    lmlib.GROB, lmlib.FLACH = alt
    return g
