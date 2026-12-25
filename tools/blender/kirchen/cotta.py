"""Rathaus Cotta, Dresden, Lübecker Straße 121 (1899 bis 1901): Langflügel an der Straße mit Rathausturm und Westgiebel, schräg gestellter Kopfbau mit dreiachsiger Schauseite,
zwei Eckrisalite mit Erkern, Staffelgiebel und Fachwerkgeschoss am Hof.

Rahmen: x läuft nach Osten entlang der Straßenfront, -z zur Straße (Norden), y über 2,72. Grundriss aus LoD2 (DESNATPU1000HuYb), Höhen und Gliederung aus sieben
gemeinsam gelösten Fotokameras (±0,05 bis 0,25 m), First gegen DOM1 geprüft.
Nicht belegt: Hofseite und Westwand des Westflügels (Bäume), Westuhr des Turms, Türen am Hof, Schornsteine. Bildhauerarbeit an Portal, Wappen und Friesen nur als Andeutung.
"""
from kirchenlib import *
from blasewitz import absatz, block, speier
from briesnitz import gewaende
from loschwitz import platte, ranke, spirale, weich_, uhrblatt, tuerblatt

INFO = {"file": "cotta.glb", "x": -2952.035, "z": -698.284, "y": 2.72, "yaw": -37.85, "teilhoehe": 28.0, "zelle": 80.0, "boden": -.1, "glied": .10,
        "notes": "Rathaus Cotta: Langflügel mit Uhrturm, Kopfbau mit Schaugiebel und zwei Eckerkern, Staffelgiebel"}
P, S, T, K, GL, H, EI = 'PutzCotta', 'SandCotta', 'BiberCotta', 'KupferCotta', 'GlasKirche', 'RahmenGrau', 'Eisen'
SK, QK, DU, ZK, PK, TK = dict(ash=0, age=.38), dict(ash=1.0, age=.34), dict(ash=0, age=.54), dict(ash=0, age=0), dict(ash=0, age=.30), dict(ash=1.0, age=.34)
KK = dict(ash=0, age=.30)
XU = dict(ash=0, age=.92)                                          # verkrustete Bildhauerarbeit
UK = -1.0
FX, FZ = (.8176, -.5758), (.5758, .8176)                         # Richtung der Südseite (nach rechts) und ihre Normale nach außen
A, B = (16.82, -10.95), (22.84, 2.14)                              # Nord- und Südecke der Schauseite
J = (B[0] - 7.30 * FX[0], B[1] - 7.30 * FX[1])
J1 = (J[0] - .42 * FZ[0], J[1] - .42 * FZ[1])
D = (J1[0] - 8.46 * FX[0], J1[1] - 8.46 * FX[1])
E = (D[0] - 9.06 * FZ[0], D[1] - 9.06 * FZ[1])
C1 = (3.48, -.28)
C2 = (E[0] + .95 * FX[0], E[1] + .95 * FX[1])
R0, Z0, ZW = 9.88, -10.35, -10.42
TX, TZ, TH = -9.50, -8.00, 2.85                                    # Turm
TE, TW, TN = TX + TH, TX - TH, TZ - TH
WX, WZ, WZ2, HX, WM = -22.87, 3.15, 4.88, -4.11, -17.75
EG, TR = 6.40, 14.42                                               # Oberkante Quaderwerk, Traufe


def waende_():
    return dict(F=Wand([B, A]), NR=Wand([A, (R0, A[1])]), N1=Wand([(R0, A[1]), (R0, Z0)]), N=Wand([(R0, Z0), (TE, Z0)]), SR=Wand([J, B]), S1=Wand([J1, J]), S=Wand([D, J1]), GW=Wand([E, D]),
                C3=Wand([C2, E]), C=Wand([C1, C2]), H=Wand([(HX, C1[1]), C1]), W=Wand([(TW, ZW), (WX, ZW)]), WE=Wand([(WX, ZW), (WX, WZ)]), WS=Wand([(WX, WZ), (-12.97, WZ)]),
                WP=Wand([(-12.97, WZ), (-12.97, WZ2)]), WT=Wand([(-12.97, WZ2), (HX, WZ2)]), HW=Wand([(HX, WZ2), (HX, C1[1])]))


def nah(f):
    """Kleinteile nur in der Nahstufe"""
    def h(g, *a, **k):
        if lmlib.GROB:
            return
        gr, g.grp = g.grp, 'nah'
        f(g, *a, **k)
        g.grp = gr
    return h


def flachop(*a, **k):
    o = Op(*a, **k)
    if lmlib.FLACH:
        o.flach = True
    return o


# ---------------------------------------------------------------- Fenster
def licht(g, w, o, d, dep=.26, fase=.06, cols=1, rows=1, mat=S, k=SK):
    """eine lichte Öffnung mit gefaster Kante, Laibung, Glas und dunklem Holzrahmen; liefert den Ausschnitt"""
    if lmlib.GROB or fase <= 0:                                                                 # die gefaste Kante ist aus der Ferne kleiner als ein Bildpunkt
        if lmlib.FLACH:
            o.flach = True
        g.fenster(w, o, dep, d, None, mat, GL, cols, rows, .035, .055, H, **k)
        return o
    a = Op(o.c, o.w + 2 * fase, o.y0, o.y1 + (fase if o.kind == 'rect' else 0), o.kind, n=o.n)
    g.sweep(mat, o.contour(w.ds), [(fase, 0), (0, -fase)], w=w, plane='v', base=d, **k)
    g.dach(mat, [punkt(w, a.a, o.y0, d), punkt(w, a.b, o.y0, d), punkt(w, o.b, o.y0, d - fase), punkt(w, o.a, o.y0, d - fase)], **k)
    g.fenster(w, o, dep - fase, d - fase, None, mat, GL, cols, rows, .035, .055, H, **k)
    return a


@nah
def feinteilung(g, w, o, d, nx, ny):
    """feine Sprossen der Oberlichter"""
    for i in range(1, nx):
        x = o.a + o.w * i / nx
        g.box(w, x - .012, x + .012, o.y0, float(o.hi(x)), d, d + .03, H, faces='flr', **ZK)
    for j in range(1, ny):
        y = o.y0 + (o.y1 - o.y0) * j / ny
        g.box(w, o.a, o.b, y - .012, y + .012, d, d + .03, H, faces='ftb', **ZK)


@nah
def zahnung(g, w, s0, s1, y0, y1, h=.36, d=.022, k=SK):
    """verzahnte Gewändesteine beiderseits eines Fensters"""
    n = max(2, round((y1 - y0) / h))
    for i in range(0, n, 2):
        u, v = (y0 + (y1 - y0) * q / n for q in (i, i + 1))
        for a, b in ((s0 - .17, s0 + .02), (s1 - .02, s1 + .17)):
            g.box(w, a, b, u, v, 0, d, S, faces='flrtb', **k)


def sohlbank(g, w, a, b, y, aus=.15, d=0.0, k=DU):
    g.sweep(S, [(a, 0), (b, 0)], [(d, y - .23), (d + aus * .20, y - .21), (d + aus * .36, y - .15), (d + aus * .82, y - .11), (d + aus, y - .09), (d + aus, y - .02), (d + .01, y + .012)], w=w, caps=True, smooth=False, **k)


def rahmen(g, w, s0, s1, y0, y1, ops, d=.03, k=SK):
    """Werksteinplatte mit Öffnungen und Schmalseiten"""
    g.panel(w, s0, s1, y0, y1, ops, d, S, **k)
    if not lmlib.GROB:
        g.sweep(S, [(s0, y0), (s0, y1), (s1, y1), (s1, y0)], [(0, -.01), (0, d)], w=w, plane='v', closed=True, smooth=False, **k)


@nah
def ohren(g, w, a, e, y0, y1, d, k=SK):
    """Sturzplatte mit seitlichen Ohren und kleine Quader an der Bank"""
    for q, s in ((-1, a), (1, e)):
        for u, v, b in ((y1 - .46, y1, .17), (y0, y0 + .30, .13)):
            l, r = sorted((s - q * .01, s + q * b))
            g.box(w, l, r, u, v, 0, d, S, faces='flrtb', **k)


def kreuzfenster(g, w, s, y0=6.55, y1=9.06, yt=8.20, br=2.10, d=.03, fein=False, kiel=True, bank=True, n=2, putz=True, rand=.22):
    """steinernes Kreuzfenster: n Lichter über n Lichtern, oben mit Kielbogen; liefert den Ausschnitt der Putzwand"""
    pf = .16
    b = (br - (n - 1) * pf) / n
    X = [s - br / 2 + b / 2 + i * (b + pf) for i in range(n)]
    O = []
    for x in X:
        O.append(licht(g, w, flachop(x, b - .10, y0, yt - .13), d))
        o = flachop(x, b - .10, yt + .07, y1 - (.10 if kiel else .06), 'seg' if kiel else 'rect', rise=.07 if kiel else None)
        O.append(licht(g, w, o, d, fase=0 if kiel else .06))
        if fein:
            feinteilung(g, w, o, d - .24, 3, 3)
    a, e = s - br / 2 - rand, s + br / 2 + rand
    rahmen(g, w, a, e, y0, y1 + .24, O, d)
    if kiel and not lmlib.GROB:
        for x in X:                                                                              # Kielbogenleiste
            V = [(x - b / 2 - .02, y1 - .17), (x - b * .36, y1 - .04), (x - b * .16, y1 + .02), (x - b * .05, y1 + .08), (x, y1 + .19), (x + b * .05, y1 + .08), (x + b * .16, y1 + .02), (x + b * .36, y1 - .04), (x + b / 2 + .02, y1 - .17)]
            g.sweep(S, V, [(.035, 0), (.035, .055), (-.035, .055), (-.035, 0)], w=w, plane='v', base=d, caps=True, smooth=False, **SK)
    if putz:
        ohren(g, w, a, e, y0, y1 + .24, d)
    if bank:
        sohlbank(g, w, s - br / 2 - .16, s + br / 2 + .16, y0)
    return flachop(s, br + 2 * rand - .06, y0 + .004, y1 + .20)


def bogenreihe(g, w, s, y0=10.80, yk=12.62, br=2.46, n=3, d=.03, pf=.15, rand=.15, bank=True, k=SK):
    """gekuppelte Rundbogenfenster in einer Platte mit mehrfach gerundetem Umriss"""
    b = (br - (n - 1) * pf) / n
    X = [s - br / 2 + b / 2 + i * (b + pf) for i in range(n)]
    O = [licht(g, w, flachop(x, b - .06, y0, yk + .05, 'arch', n=10), d, fase=.05, rows=2, k=k) for x in X]
    R = max(b / 2 + rand, math.hypot(b / 2 + .05, (b + pf) / 2) if n > 1 else 0)                    # Zwickel müssen den Ausschnitt decken
    if lmlib.GROB:
        V = [(s - br / 2 - rand, yk + R * .6), (s + br / 2 + rand, yk + R * .6)]
        g.panel(w, V[0][0], V[1][0], y0, yk + R * .8, O, d, S, **k)
    else:
        q = np.unique(np.concatenate([x + R * np.cos(np.linspace(math.pi, 0, 13)) for x in X] + [np.array([(p + r) / 2 for p, r in zip(X[:-1], X[1:])])]))
        V = [(float(a), yk + float(max(math.sqrt(max(0, R * R - (a - x) ** 2)) for x in X))) for a in q]
        giebelwand(g, w, V, y0, O, d, S, **k)
        g.sweep(S, [(V[0][0], y0)] + V + [(V[-1][0], y0)], [(0, -.01), (0, d)], w=w, plane='v', closed=True, smooth=False, **k)
    if bank:
        sohlbank(g, w, s - br / 2 - .20, s + br / 2 + .20, y0)
    return [flachop(x, b + .02, y0 + .004, yk + .05, 'arch', n=10) for x in X]


@nah
def gitter(g, w, o, d, n=9, quer=(.12, .62), zier=False):
    """schmiedeeisernes Gitter vor einem Bogenfenster"""
    for i in range(n):
        x = o.a + o.w * (i + .5) / n
        g.tube(EI, [punkt(w, x, o.y0 + .05, d), punkt(w, x, float(o.hi(x)) - .03, d)], .013, 4, **ZK)
    for q in quer:
        y = o.y0 + (o.y1 - o.y0) * q
        e = .28 if zier else 0
        g.box(w, o.a - e, o.b + e, y - .02, y + .02, d - .01, d + .025, EI, faces='ftblr', **ZK)
        if zier:
            for a in (o.a - e, o.b + e):
                g.scheibe(w, a, y, [(.09, d), (.05, d + .04), (0, d + .05)], 6, EI, **ZK)
    if zier:
        for i in range(5):
            x = o.c + o.w * (i - 2) / 5.4
            y = float(o.hi(x)) - .30
            for q in (-1, 1):
                g.tube(EI, [punkt(w, x, y - .22, d + .02), punkt(w, x + q * .13, y, d + .03), punkt(w, x + q * .04, y + .16, d + .02)], .014, 4, **ZK)


def saum(g, w, o, weit, d=0.0, k=SK):
    """schmaler Streifen knapp hinter der Wandflucht: schließt die Bogenkante, wo Wand und Gewände verschieden geteilt sind"""
    if not lmlib.FLACH:
        g.sweep(S, [(o.a, o.y0)] + o.contour(w.ds)[1:-1] + [(o.b, o.y0)], [(weit + .05, -.012), (weit - .012, -.012)], w=w, plane='v', base=d, **k)


def bogenfenster(g, w, s, br=1.86, y0=2.28, top=4.85, d=0.0, zier=False, weit=.40, k=SK):
    """Rundbogenfenster des Erdgeschosses in breit abgeschrägter Laibung"""
    o = flachop(s, br, y0, top - br / 2, 'arch', n=14)
    a = gewaende(g, w, o, [(weit, 0), (weit - .06, -.05), (.02, -.30), (0, -.34)], mat=S, k=k, d=d, bank=0, bmat=S, bk=k)
    saum(g, w, o, weit, d, k)
    g.fenster(w, o, .14, d - .34, None, S, GL, 3, 2, .06, .08, H, **k)
    gitter(g, w, o, d - .26 if not zier else d - .02, 11 if zier else 9, (.30, .92) if zier else (.12, .45, .95), zier)
    return a


def kellerfenster(g, w, s, d, y0=.08, h=.87, b=.80, luft=.17):
    O = []
    for q in (-1, 1):
        o = flachop(s + q * (b + luft) / 2, b, y0, y0 + h)
        g.fenster(w, o, .28, d, None, S, GL, 1, 1, .04, .06, H, **DU)
        O.append(o)
        rose(g, w, o, d - .10)
    return O


@nah
def rose(g, w, o, d):
    """Kellergitter mit Blüte und geschwungenen Stäben"""
    c, y = o.c, (o.y0 + o.y1) / 2 + .10
    reif(g, w, c, y, .11, d, .012, EI, 8, seg=4, **ZK)
    g.scheibe(w, c, y, [(.05, d), (0, d + .03)], 6, EI, **ZK)
    for q in (-1, 1):
        g.tube(EI, [punkt(w, c + q * a, o.y0 + b, d) for a, b in ((.03, .02), (.10, .22), (.28, .30), (.33, .52), (.24, .72), (.20, .86))], .014, 4, **ZK)
        g.tube(EI, [punkt(w, c + q * .12, y, d), punkt(w, c + q * .39, y, d)], .012, 4, **ZK)
    g.tube(EI, [punkt(w, c, y + .11, d), punkt(w, c, o.y1 - .01, d)], .012, 4, **ZK)


# ---------------------------------------------------------------- Zierat
def zapfen(g, c, y, h, r=.13, post=.0, k=DU):
    """Pinienzapfen auf kleinem Postament (post = Höhe des Pfostens darunter)"""
    if post:
        b = r * .85
        g.kasten_(c, b, y, y + post, k)
        y += post
    pr = [(0, y), (r * .95, y), (r * 1.15, y + h * .06), (r * .70, y + h * .16), (r * .62, y + h * .24), (r * 1.0, y + h * .40), (r * .85, y + h * .62), (r * .35, y + h * .88), (0, y + h)]
    if lmlib.GROB:
        fernprofil(g, S, c, [(r, y), (0, y + h)], 4, **k)
    else:
        g.lathe(S, c, pr, 8, **k)


class Bau(Geo):
    def kasten_(g, c, b, y0, y1, k, mat=S, oben=True):
        Q = quadrat(c[0], c[1], b)
        for w in seiten(Q):
            g.rect(w, 0, w.L, y0, y1, 0, mat, **k)
        if oben:
            g.poly(mat, [(x, y1, z) for x, z in Q], n=(0, 1, 0), **k)
            if not lmlib.GROB:
                g.poly(mat, [(x, y0, z) for x, z in Q], n=(0, -1, 0), **k)


@nah
def riffeln(g, w, V, y0, teil=.115, d=.0, rand=.10):
    """senkrechte Stäbe in einem Feld unter dem Linienzug V = [(s, y)]"""
    ps, py = zip(*V)
    n = int((ps[-1] - ps[0] - 2 * rand) / teil)
    for i in range(n):
        s = ps[0] + rand + (i + .5) * (ps[-1] - ps[0] - 2 * rand) / n
        y = float(min(np.interp(s - .03, ps, py), np.interp(s + .03, ps, py))) - .20
        if y > y0 + .15:
            g.box(w, s - .030, s + .030, y0 + .08, y, d, d + .04, S, faces='flrt', **SK)


@nah
def laubwerk(g, w, drin, s0, s1, y0, y1, d, dichte=.17, gr=.17, saat=3, k=SK, hoch=.05):
    """flächiges Rankenrelief: versetzt gestreute, gewölbte Blätter und kurze Stiele innerhalb drin(s, y)"""
    z = np.random.default_rng(saat)
    ny, nx = int((y1 - y0) / dichte), int((s1 - s0) / dichte)
    for j in range(ny + 1):
        for i in range(nx + 1):
            s = s0 + (i + .5 * (j % 2) + z.uniform(-.22, .22)) * dichte
            y = y0 + (j + z.uniform(-.22, .22)) * dichte
            a = z.uniform(0, 2 * math.pi)
            l, b = gr * z.uniform(.8, 1.15), gr * z.uniform(.34, .48)
            c, q = math.cos(a), math.sin(a)
            V = [(s + c * l * .62, y + q * l * .62), (s - q * b, y + c * b), (s - c * l * .55, y - q * l * .55), (s + q * b, y - c * b)]
            if not all(drin(*v) for v in V):
                continue
            m = punkt(w, s, y, d + hoch * z.uniform(.8, 1.3))
            U = [punkt(w, a_, b_, d) for a_, b_ in V]
            n = w.at(np.array([s]))[1][0]
            for u, v in zip(U, U[1:] + U[:1]):
                t = np.cross(np.subtract(v, u), np.subtract(m, u))
                t = t / (np.linalg.norm(t) + 1e-9)
                t = t if t[0] * n[0] + t[2] * n[1] > 0 else -t
                g.poly(S, [u, v, m], n=tuple(t), **k)


@nah
def wappen(g, w, s, y, b, h, d, k=SK):
    """Schild in Rollwerk"""
    V = [(-.30, .30), (-.18, .36), (0, .33), (.18, .36), (.30, .30), (.27, .02), (.20, -.20), (0, -.34), (-.20, -.20), (-.27, .02)]
    V = [(s + a * b, y + c * h) for a, c in V]
    platte(g, w, V, d, d + .07, S, **k)
    W2 = [(s + (p - s) * .72, y + (q - y) * .72) for p, q in V]
    platte(g, w, W2, d + .06, d + .11, S, **k)
    for q in (-1, 1):
        for Z in ([(.34, .34), (.46, .22), (.40, .06), (.30, .10)], [(.32, .04), (.44, -.06), (.42, -.24), (.30, -.22)], [(.10, -.36), (.26, -.38), (.38, -.44), (.46, -.36), (.40, -.30)],
                  [(.06, .40), (.20, .46), (.34, .44), (.44, .47), (.46, .38)], [(.02, -.40), (.12, -.46), (.24, -.47)]):
            ranke(g, w, weich_([(s + q * a * b, y + c * h) for a, c in Z]), d + .03, .055, mat=S, k=k)


def balkon(g, w, m, half, y0, yk, d, posten, k=DU, tief=.95, kons=.75):
    """Steinbalkon: Konsolen, profilierte Platte, durchbrochene Brüstung mit Blütenfeldern; y0 = Unterkante Platte, yk = Oberkante Brüstung"""
    U = [(m - half, 0), (m - half, tief), (m + half, tief), (m + half, 0)]
    g.sweep(S, U, [(-.10, y0), (.02, y0 + .02), (.02, y0 + .08), (.08, y0 + .13), (.10, y0 + .22), (.0, y0 + .25)], w=w, smooth=False, **k)
    P_ = lambda s, y, q: punkt(w, s, y, q)
    g.poly(S, [P_(m - half + .1, y0, 0), P_(m + half - .1, y0, 0), P_(m + half - .1, y0, tief - .1), P_(m - half + .1, y0, tief - .1)], n=(0, -1, 0), **k)
    g.poly(S, [P_(m - half, y0 + .25, 0), P_(m + half, y0 + .25, 0), P_(m + half, y0 + .25, tief), P_(m - half, y0 + .25, tief)], n=(0, 1, 0), **k)
    v = Wand([w.xz(m - half + .03, tief - .03), w.xz(m + half - .03, tief - .03)])
    seit = [Wand([w.xz(m - half + .03, 0), w.xz(m - half + .03, tief - .03)]), Wand([w.xz(m + half - .03, tief - .03), w.xz(m + half - .03, 0)])]
    a, b = y0 + .21, yk - .12
    for i, u in enumerate([v] + seit):
        for t in (0, 1):
            x = Wand([u.xz(0, 0), u.xz(u.L, 0)]) if t == 0 else Wand([u.xz(u.L, -.14), u.xz(0, -.14)])
            e = .14 if t and i == 0 else 0
            g.rect(x, e, x.L - e, a, b, 0, S, **k)
    g.sweep(S, U, [(-.20, b), (.05, b), (.07, b + .05), (.05, b + .12), (-.20, b + .12)], w=w, smooth=False, **k)
    for s in posten:
        x = s - (m - half + .03)
        g.box(v, max(0, x - .21), min(v.L, x + .21), a, b, 0, .05, S, faces='flr', **k)
        if lmlib.GROB:
            g.box(w, s - .16, s + .16, y0 - kons * .6, y0, 0, tief * .7, S, faces='flrb', **k)
        else:                                                                                   # S-förmig geschwungene Konsole
            Pr = [(0, 1.0), (.18, .99), (.31, .94), (.37, .86), (.36, .76), (.32, .66), (.33, .56), (.41, .46), (.56, .39), (.72, .33), (.81, .24), (.84, .13), (.80, .03), (.80, .0), (0, .0)]
            g.sweep(S, [(s - .16, 0), (s + .16, 0)], [(tief * u, y0 - kons * h) for u, h in Pr], w=w, caps=True, **k)
        blueten(g, w, s, y0, kons, tief)
    felder = sorted(posten)
    for p, q in zip(felder[:-1], felder[1:]):
        bluetenreihe(g, v, p - (m - half + .03) + .24, q - (m - half + .03) - .24, a + .08, b - .03)


@nah
def blueten(g, w, s, y0, kons, tief):
    g.scheibe(w, s, y0 - kons * .15, [(.10, tief * .80), (.07, tief * .83 + .03), (0, tief * .83 + .05)], 7, S, **DU)
    g.scheibe(w, s, y0 - kons * .84, [(.11, tief * .34), (.08, tief * .37 + .03), (0, tief * .37 + .05)], 7, S, **DU)


@nah
def bluetenreihe(g, v, s0, s1, y0, y1):
    """Kreise mit Blüten im Brüstungsfeld, dazwischen dunkler Grund"""
    h = y1 - y0
    n = max(1, round((s1 - s0) / (h * .92)))
    for i in range(n):
        c = s0 + (i + .5) * (s1 - s0) / n
        r = min(h, (s1 - s0) / n) * .47
        g.scheibe(v, c, (y0 + y1) / 2, [(r, 0), (r, .05), (r * .72, .05), (r * .70, .006)], 10, S, **DU)
        g.scheibe(v, c, (y0 + y1) / 2, [(r * .50, .006), (r * .42, .05), (r * .20, .03), (0, .06)], 8, S, **SK)


def gesims(g, pfad, y, aus=.16, h=.24, w=None, k=DU, caps=True, dick=0):
    """Gurtgesims mit Wasserschlag, y = Oberkante; dick = Mauerstärke, wenn das Gesims einen frei stehenden Giebel umgreift"""
    if dick and not lmlib.FLACH:
        a, b = pfad[0][0] + aus * .5, pfad[1][0] - aus * .5
        pfad = [(a, -dick - .02), (a, 0), (b, 0), (b, -dick - .02)]
        p = lambda s, h_, d: punkt(w, s, h_, d)
        for y_, n in ((y - h + .001, -1), (y + .019, 1)):
            g.poly(S, [p(a, y_, 0), p(b, y_, 0), p(b, y_, -dick - .02), p(a, y_, -dick - .02)], n=(0, n, 0), **k)
        v = Wand([w.xz(b + aus, -dick - .02), w.xz(a - aus, -dick - .02)])
        g.rect(v, aus, v.L - aus, y - h, y + .02, 0, S, **k)
    g.sweep(S, pfad, [(0, y - h), (aus * .35, y - h + .02), (aus * .45, y - h * .62), (aus, y - h * .45), (aus, y - h * .22), (0, y + .02)], w=w, smooth=False, caps=caps, **k)


def fallrohr(g, w, s, y0, y1, d=.13):
    if lmlib.GROB:
        return
    g.tube(K, [punkt(w, s, y1, d + .22), punkt(w, s, y1 - .45, d), punkt(w, s, 2.6, d), punkt(w, s, 2.35, d + .16), punkt(w, s, 1.9, d + .16), punkt(w, s, y0, d + .14)], .055, 7, **KK)


# ---------------------------------------------------------------- Sockel und Straßenwände
def versetzt(V, o):
    """offener Linienzug um o nach außen versetzt (Laufrichtung wie Wand)"""
    out = []
    for i, p in enumerate(V):
        N = []
        for a, b in ((i - 1, i), (i, i + 1)):
            if a >= 0 and b < len(V):
                l = math.dist(V[a], V[b])
                N.append((-(V[b][1] - V[a][1]) / l, (V[b][0] - V[a][0]) / l))
        m = np.sum(N, 0)
        m = m / (m @ np.array(N[0]))
        out.append((p[0] + o * m[0], p[1] + o * m[1]))
    return out


def sockel(g):
    """Bossensockel mit Kellerfenstern, darüber das kräftige Sockelgesims"""
    V = [E, D, J1, J, B, A, (R0, A[1]), (R0, Z0), (TE - .02, Z0)]
    U = versetzt(V, .10)
    keller = {1: (2.40, 6.62), 3: (3.60,), 4: (2.50, 7.20, 11.91), 5: (3.47,), 7: (2.28, 6.33, 10.43, 14.60)}
    for i, (a, b, u, v) in enumerate(zip(V[:-1], V[1:], U[:-1], U[1:])):
        w = Wand([u, v])
        t = np.subtract(b, a) / math.dist(a, b)
        dx = float(np.dot(np.subtract(a, u), t))
        O = [o for s in keller.get(i, ()) for o in kellerfenster(g, w, s + dx, 0.0)]
        g.panel(w, 0, w.L, UK, 1.98, O, 0, S, **dict(ash=1.0, age=.46))
        if w.L > 3:
            steine(g, w, O, i)
    g.sweep(S, V, [(.10, 1.96), (.13, 1.98), (.13, 2.04), (.20, 2.09), (.20, 2.17), (0, 2.27)], smooth=False, caps=True, **DU)
    W_ = [(TW - .55, ZW), (WX, ZW), (WX, WZ)]
    U = versetzt(W_, .10)
    for i in (0, 1):
        w = Wand([U[i], U[i + 1]])
        O = [o for s in ((2.65, 6.90) if i == 0 else ()) for o in kellerfenster(g, w, s, 0.0)]
        g.panel(w, 0, w.L, UK, 1.98, O, 0, S, **dict(ash=1.0, age=.46))
        if i == 0:
            steine(g, w, O, 9)
    g.sweep(S, W_, [(.10, 1.96), (.13, 1.98), (.13, 2.04), (.20, 2.09), (.20, 2.17), (0, 2.27)], smooth=False, caps=True, **DU)


@nah
def steine(g, w, O, saat):
    """einzelne grob gespitzte Quader im Sockel und der dunkle Sockelstreifen"""
    z = np.random.default_rng(saat)
    for j, (y, h) in enumerate(((1.55, .36), (1.12, .38))):
        s = z.uniform(.4, 1.6)
        while s < w.L - 1.3:
            b = z.uniform(.65, 1.15)
            if not any(o.a - .05 < s + b and s < o.b + .05 and o.y1 > y - .02 for o in O):
                g.box(w, s, s + b, y, y + h, 0, .045, S, faces='flrtb', c=.02, ash=0, age=float(z.uniform(.45, .75)))
            s += b + z.uniform(1.1, 3.4)
    x = 0
    for a, b in sorted((o.a, o.b) for o in O) + [(w.L, w.L)]:
        if a - x > .05:
            g.box(w, x, a, -.30, .06, 0, .04, S, faces='ft', ash=0, age=.80)
        x = b
    for a, b in sorted((o.a, o.b) for o in O):
        g.box(w, a, b, -.30, .02, 0, .04, S, faces='ft', ash=0, age=.80)


def langfront(g, L):
    """Straßenseite des Langflügels: vier Achsen"""
    w = L['N']
    X = (2.28, 6.33, 10.43, 14.60)
    g.panel(w, 0, w.L, 2.2, EG, [bogenfenster(g, w, s) for s in X], 0, S, **QK)
    O = [f for s in X for f in (kreuzfenster(g, w, s), *bogenreihe(g, w, s))]
    g.panel(w, 0, w.L, EG, 14.2, O, 0, P, **PK)
    fallrohr(g, w, w.L - .16, -.2, 14.3)
    w = L['N1']
    g.rect(w, 0, w.L, 2.2, EG, 0, S, **QK)
    g.rect(w, 0, w.L, EG, 15.3, 0, P, **PK)


def suedfront(g, L):
    """zwei Achsen neben dem Staffelgiebel, dazu der kleine Versatz zum Risalit"""
    w = L['S']
    X = (2.40, 6.62)
    g.panel(w, 0, w.L, 2.2, EG, [bogenfenster(g, w, s) for s in X], 0, S, **QK)
    g.panel(w, 0, w.L, EG, 14.2, [f for s in X for f in (kreuzfenster(g, w, s), *bogenreihe(g, w, s, 10.92, 12.72))], 0, P, **PK)
    fallrohr(g, w, w.L - .12, -.2, 14.3)
    w = L['S1']
    g.rect(w, 0, w.L, 2.2, EG, 0, S, **QK)
    g.rect(w, 0, w.L, EG, 15.3, 0, P, **PK)


def traufe(g, pfad, y=TR, caps=True):
    g.sweep(S, pfad, [(0, y - .46), (.06, y - .44), (.08, y - .34), (.20, y - .24), (.24, y - .12), (.32, y - .08), (.32, y - .02), (0, y)], smooth=False, caps=caps, **SK)
    if not lmlib.FLACH:
        g.sweep(K, pfad, [(.30, y - .03), (.44, y - .02), (.46, y + .10), (.42, y + .10), (.40, y + .02), (.28, y + .02)], smooth=False, caps=True, **KK)


# ---------------------------------------------------------------- Risalite mit Erker
def glatt(V, n=3):
    return [tuple(float(t) for t in p) for p in lmlib.weich(V, n if not lmlib.GROB else 1)]


def spiegelzug(L, m):
    """linke Hälfte eines Umrisses [(Abstand von der Mitte, y)] zum vollen Linienzug"""
    a = [(m - x, y) for x, y in L]
    b = [(m + x, y) for x, y in reversed(L)]
    return a + (b[1:] if abs(L[-1][0]) < 1e-6 else b)


def ruecken(g, w, V, y0, dick, mat=S, k=QK):
    """Rückseite einer frei stehenden Giebelmauer"""
    v = Wand([w.xz(w.L, -dick), w.xz(0, -dick)])
    giebelwand(g, v, [(w.L - s, y) for s, y in reversed(V)], y0, (), 0, mat, **k)


def spitzaufsatz(g, w, m, y0, b, y1, yb, d=-.20, k=DU):
    """geschweifte Bekrönung zwischen zwei Zapfen: y0 = Gesims, b = halbe Breite, y1 = Hals, yb = Spitze der Blume"""
    h = y1 - y0
    L = glatt([(b, y0), (b * 1.02, y0 + h * .22), (b * .86, y0 + h * .42), (b * .50, y0 + h * .64), (b * .27, y0 + h * .84), (.13, y1)], 3)
    V = spiegelzug(L, m)
    giebelwand(g, w, V, y0, (), .0, S, **QK)
    v = Wand([w.xz(m + b * 1.1, -.36), w.xz(m - b * 1.1, -.36)])
    giebelwand(g, v, [(m + b * 1.1 - s, y) for s, y in reversed(V)], y0, (), 0, S, **QK)
    giebelkante(g, w, V, .11, .09, .40, S, **k)
    c = w.xz(m, d)
    hb = yb - y1
    if lmlib.GROB:
        fernprofil(g, S, c, [(.20, y1 - .05), (.15, y1 + hb * .6), (0, yb)], 5, **k)
        return
    g.lathe(S, c, [(.14, y1 - .10), (.30, y1 - .03), (.33, y1 + .04), (.24, y1 + .10), (.22, y1 + hb * .20), (.27, y1 + hb * .24), (.27, y1 + hb * .30), (.16, y1 + hb * .36), (.13, y1 + hb * .46), (.20, y1 + hb * .58),
                   (.20, y1 + hb * .72), (.11, y1 + hb * .80), (.17, y1 + hb * .88), (.10, y1 + hb * .96), (0, yb)], 8, **k)


def risalitgiebel(g, w, m, yl, yr):
    """Schweifgiebel der Eckrisalite: Flanken mit Einrollung, Mittelstück mit Kartusche, Bekrönung"""
    hl, hr = m, w.L - m
    def flanke(h, y):
        return glatt([(h, y), (h - .28, y + .22), (h - .62, y + .62), (h - .92, y + 1.15), (h - 1.22, y + 1.62), (1.80, 17.72)], 3)
    a, b = flanke(hl, yl), flanke(hr, yr)
    V = [(m - x, y) for x, y in a] + [(m - 1.76, 17.90), (m + 1.76, 17.90)] + [(m + x, y) for x, y in reversed(b)]
    giebelwand(g, w, V, 14.2, (), 0, S, **QK)
    ruecken(g, w, V, 14.6, .40)
    for q, Z in ((-1, a), (1, b)):
        U = [(m + q * x, y) for x, y in Z][::q * -1]
        giebelkante(g, w, U, .16, .12, .44, S, **DU)
        v = spirale((m + q * 1.98, 17.42), .24, 90 if q < 0 else 90, .9 * -q, 10)
        ranke(g, w, v, .02, .07, mat=S, k=DU) if not lmlib.GROB else None
        riffeln(g, w, sorted([(m + q * x, y) for x, y in Z]), max(yl if q < 0 else yr, 15.35) - .1, d=0.0)
    if not lmlib.FLACH:
        gesims(g, [(m - 1.86, 0), (m + 1.86, 0)], 17.36, .12, .20, w=w)
    gesims(g, [(m - 1.86, 0), (m + 1.86, 0)], 17.98, .20, .24, w=w, dick=0.4)
    # Mittelstück
    M = glatt([(1.70, 17.96), (1.66, 18.35), (1.42, 18.80), (1.18, 19.35), (1.08, 20.20)], 3)
    V = spiegelzug(M, m)
    giebelwand(g, w, V, 17.9, (), 0, S, **QK)
    ruecken(g, w, V, 17.9, .40)
    for q in (-1, 1):
        giebelkante(g, w, [(m + q * x, y) for x, y in M][::-q], .13, .10, .44, S, **DU)
        zapfen(g, w.xz(m + q * 1.74, -.18), 17.98, .55, .13, .42)
        zapfen(g, w.xz(m + q * 1.00, -.18), 20.42, .52, .11, .55)
        if not lmlib.GROB:
            g.box(w, m + q * .82 - .09, m + q * .82 + .09, 17.98, 20.2, 0, .07, S, faces='flr', **DU)
    wappen(g, w, m, 19.10, 1.45, 1.85, .02, DU)
    gesims(g, [(m - 1.22, 0), (m + 1.22, 0)], 20.44, .17, .24, w=w, dick=0.4)
    spitzaufsatz(g, w, m, 20.40, .86, 21.75, 22.95)


def erker(g, w, m):
    """dreiseitiger Erker über zwei Geschosse auf Kelchkonsole, mit geschweifter Blechhaube"""
    Q = [(m - 1.73, 0), (m - 1.05, .95), (m + 1.05, .95), (m + 1.73, 0)]
    pf = [w.xz(*q) for q in Q]
    W3 = [Wand([a, b]) for a, b in zip(pf[:-1], pf[1:])]
    k = dict(ash=0, age=.36)
    # Fuß: zwei Rippen schwingen aus den Pfeilern im Bogen zu den Erkerecken aus, dazwischen und seitlich Hohlkehlen
    KU = [(.10, 4.30), (.11, 4.52), (.16, 4.74), (.27, 4.95), (.44, 5.14), (.65, 5.30), (.86, 5.42), (.95, 5.52)]          # (Ausladung, Höhe) der Rippe
    if lmlib.GROB:
        KU = [KU[0], KU[4], KU[7]]
    xr = lambda d: .70 + .35 * max(0, d - .10) / .85                                              # Lage der Rippe neben der Mitte
    vq = lambda *P: g_fuge(g, S, [punkt(w, *p) for p in P], w, **k)
    def unten(P):
        n = np.zeros(3)
        R = [np.array(punkt(w, *p)) for p in P]
        R = [p for i, p in enumerate(R) if np.linalg.norm(p - R[i - 1]) > 1e-4]
        if len(R) < 3:
            return
        for p, q in zip(R, R[1:] + R[:1]):
            n += np.cross(p, q)
        n /= np.linalg.norm(n) + 1e-12
        g.poly(S, [tuple(p) for p in R], n=tuple(n if n[1] < 0 else -n), **k)
    b = .11
    for q in (-1, 1):
        for (d0, y0), (d1, y1) in zip(KU[:-1], KU[1:]):
            x0, x1 = xr(d0), xr(d1)
            unten([(m + q * (x0 - b), y0, d0), (m + q * (x0 + b), y0, d0), (m + q * (x1 + b), y1, d1), (m + q * (x1 - b), y1, d1)])
        for s_ in (-1, 1):                                                                       # Wangen der Rippe
            V = [(m + q * (xr(d) + s_ * b), y, d) for d, y in KU]
            V = [(m + q * (.70 + s_ * b), KU[0][1], -.28)] + V + [(m + q * (.70 + s_ * b), 5.52, -.28)]
            for i in range(1, len(V) - 2):
                P3 = [V[i], V[i + 1], (V[i + 1][0], 5.52, V[i + 1][2]), (V[i][0], 5.52, V[i][2])]
                g_seite(g, S, [punkt(w, *p) for p in P3], np.subtract(w.xz(1, 0), w.xz(0, 0)) * q * s_, **k)
            P3 = [V[0], V[1], (V[1][0], 5.52, V[1][2]), V[-1]]
            g_seite(g, S, [punkt(w, *p) for p in P3], np.subtract(w.xz(1, 0), w.xz(0, 0)) * q * s_, **k)
        # äußere Hohlkehle zwischen Rippe und Wand
        A_ = [(xr(d) + b * .5, y, d) for d, y in KU]
        W_ = [(.80 + .84 * ((y - 4.30) / 1.22) ** 2.2, y, .0) for d, y in KU]
        for (p0, p1), (r0, r1) in zip(zip(A_[:-1], A_[1:]), zip(W_[:-1], W_[1:])):
            for P3 in ((p0, p1, r1), (p0, r1, r0)):
                unten([(m + q * x, y + (.05 if d > 0 else 0) * (y < 5.5), max(d - .04, 0)) for x, y, d in P3])
    M_ = [(-.02, 4.96), (.10, 5.01), (.27, 5.10), (.46, 5.21), (.66, 5.33), (.85, 5.44), (.94, 5.52)]                       # mittlere Hohlkehle
    if lmlib.GROB:
        M_ = [M_[0], M_[3], M_[6]]
    for (d0, y0), (d1, y1) in zip(M_[:-1], M_[1:]):
        x0, x1 = xr(d0) - b + .02, xr(d1) - b + .02
        unten([(m - x0, y0, d0), (m + x0, y0, d0), (m + x1, y1, d1), (m - x1, y1, d1)])
    g.sweep(S, pf, [(-.10, 5.48), (.02, 5.50), (.04, 5.56), (.12, 5.62), (.12, 5.72), (.0, 5.80)], smooth=False, **DU)
    # Wände mit Fenstern
    for i, v in enumerate(W3):
        c = v.L / 2
        O = []
        X = [(c, .70)] if i != 1 else [(c - .43, .70), (c + .43, .70)]
        for y0, yt, y1, bogen in ((6.62, 8.12, 9.10, False), (10.94, 12.30, 12.98, True)):
            if i == 1:
                O.append(licht(g, v, flachop(c, 1.58, y0, yt - .10), 0, cols=2))
            else:
                O.append(licht(g, v, flachop(c, .72, y0, yt - .10), 0))
            for x, b in X:
                o = flachop(x, b, yt + .07, y1 if bogen else y1 - .10, 'arch' if bogen else 'kiel', rise=None if bogen else .11)
                O.append(licht(g, v, o, 0, fase=.05 if bogen else 0))
                if not bogen:
                    feinteilung(g, v, o, -.20, 3, 3)
        g.panel(v, 0, v.L, 5.7, 14.15, O, 0, S, **k)
        if i == 1:
            wappen(g, v, c, 10.08, 1.25, 1.0, .0)
        elif not lmlib.GROB:
            g.box(v, c - .40, c + .40, 9.72, 10.44, 0, .025, S, faces='flrtb', **SK)
    for y, a in ((6.60, .13), (9.62, .11), (10.78, .15)):
        gesims(g, pf, y, a, .20, caps=False)
    g.sweep(S, pf, [(0, 13.72), (.05, 13.74), (.07, 13.86), (.16, 13.96), (.20, 14.08), (.30, 14.14), (.30, 14.24), (0, 14.30)], smooth=False, **DU)
    # Blechhaube: hohl geschweift zur Giebelwand
    N = [(0, 14.24, 0), (.20, 14.62, .17), (.42, 15.20, .36), (.66, 16.05, .56), (.86, 16.95, .74), (.97, 17.36, .88)]
    if lmlib.GROB:
        N = [N[0], N[2], N[5]]
    R_ = lambda t, y, q: [(m - 1.98 + .90 * t, .02), (m - 1.24 + .16 * t, 1.22 * (1 - q) + .06), (m + 1.24 - .16 * t, 1.22 * (1 - q) + .06), (m + 1.98 - .90 * t, .02)]
    for (t, y, q), (u, z, r) in zip(N[:-1], N[1:]):
        U, V = R_(t, y, q), R_(u, z, r)
        for i in range(3):
            g_fuge(g, K, [punkt(w, U[i][0], y, U[i][1]), punkt(w, U[i + 1][0], y, U[i + 1][1]), punkt(w, V[i + 1][0], z, V[i + 1][1]), punkt(w, V[i][0], z, V[i][1])], w, **KK)
    if not lmlib.GROB:                                                                          # Stehfalze
        gr, g.grp = g.grp, 'nah'
        for f in np.linspace(-1, 1, 7):
            g.tube(K, [punkt(w, m + f * (1.24 - .16 * t), y, 1.22 * (1 - q) + .085) for t, y, q in N], .018, 4, **KK)
        for q_ in (-1, 1):
            for f in (.35, .7):
                g.tube(K, [punkt(w, m + q_ * ((1.24 - .16 * t) * (1 - f) + (1.98 - .90 * t) * f), y, (1.22 * (1 - q) + .06) * (1 - f) + .02 * f + .03) for t, y, q in N], .018, 4, **KK)
        g.grp = gr
    g.sweep(K, [w.xz(m - 2.0, 0), w.xz(m - 1.26, 1.27), w.xz(m + 1.26, 1.27), w.xz(m + 2.0, 0)], [(-.12, 14.20), (.02, 14.22), (.02, 14.27), (-.12, 14.30)], smooth=False, **KK)


def g_seite(g, mat, P, n, **k):
    """ebenes, senkrechtes Vieleck mit gegebener Normalenrichtung im Grundriss (Richtung wird aus der Fläche genauer bestimmt)"""
    P = [p for i, p in enumerate(P) if math.dist(p, P[i - 1]) > 1e-4]
    if len(P) < 3:
        return
    v = np.zeros(3)
    for p, q in zip(P, P[1:] + P[:1]):
        v += np.cross(p, q)
    v /= np.linalg.norm(v) + 1e-12
    if v[0] * n[0] + v[2] * n[1] < 0:
        v = -v
    g.poly(mat, P, n=tuple(v), **k)


def g_fuge(g, mat, P, w, **k):
    """Viereck mit Normale vor die Wand w"""
    P = [p for i, p in enumerate(P) if math.dist(p, P[i - 1]) > 1e-4]
    if len(P) < 3:
        return
    n = np.zeros(3)
    for p, q in zip(P, P[1:] + P[:1]):
        n += np.cross(p, q)
    n /= np.linalg.norm(n) + 1e-12
    o = w.at(np.array([w.L / 2]))[1][0]
    if n[0] * o[0] + n[2] * o[1] < 0:
        n = -n
    g.poly(mat, P, n=tuple(n), **k)


def risalit(g, w, m, yl, yr):
    """Eckrisalit: Dreibogenfenster hinter den Erkerstützen, Putzwand, Erker, Giebel"""
    o = flachop(m, 2.55, 2.28, 3.62, 'arch', n=14)
    a = gewaende(g, w, o, [(.36, 0), (.30, -.05), (.02, -.28), (0, -.32)], mat=S, k=QK, bank=0, bmat=S, bk=QK)
    saum(g, w, o, .36, 0, QK)
    g.fenster(w, o, .14, -.32, None, S, GL, 4, 2, .06, .08, H, **SK)
    gitter(g, w, o, -.26, 12, (.12, .5, .95))
    g.panel(w, 0, w.L, 2.2, EG, [a], 0, S, **QK)
    if not lmlib.FLACH:
        for q in (-1, 1):                                                                       # Stützen unter dem Kelch
            g.box(w, m + q * .70 - .11, m + q * .70 + .11, 2.27, 4.31, -.30, .10, S, faces='flr', **SK)
    g.rect(w, 0, w.L, EG, 14.2, 0, P, **PK)
    gesims(g, [(0, 0), (w.L, 0)], 15.02, .15, .26, w=w, caps=True)
    risalitgiebel(g, w, m, yl, yr)
    erker(g, w, m)


# ---------------------------------------------------------------- Schauseite des Kopfbaus
def schauseite(g, w):
    X, m = (2.50, 7.20, 11.91), 7.205
    g.panel(w, 0, w.L, 2.2, EG, [bogenfenster(g, w, s, 2.0) for s in X], 0, S, **QK)
    O = [kreuzfenster(g, w, s, 6.55, 9.06) for s in X]
    O += bogenreihe(g, w, X[0]) + bogenreihe(g, w, X[2])
    # Mittelfeld aus Werkstein mit Bogenfeld und Rankenfries
    a, b = m - 2.40, m + 2.40
    M = bogenreihe(g, w, m, 10.62, 12.40, 3.10, 3, .05, .22, .10, bank=False)
    F = flachop(m, 4.80, 9.95, 14.68)
    O.append(F)
    rahmen(g, w, a, b, 9.95, 14.70, M, .02, QK)
    if not lmlib.FLACH:
        V = [(m + 1.86 * math.cos(t), 12.36 + 1.48 * math.sin(t)) for t in np.linspace(math.pi, 0, 17 if not lmlib.GROB else 7)]
        g.sweep(S, V, [(.13, .02), (.13, .10), (.04, .17), (-.05, .12), (-.09, .02)], w=w, plane='v', caps=True, **DU)
        for q in (-1, 1):
            g.box(w, m + q * 1.90 - .16, m + q * 1.90 + .16, 12.12, 12.36, .02, .22, S, faces='flrtb', **DU)
            g.box(w, m + q * 1.90 - .10, m + q * 1.90 + .10, 11.92, 12.12, .02, .14, S, faces='flrb', **DU)
    bogen = lambda s, y, r=1.0: ((s - m) / (1.98 * r)) ** 2 + (max(0, y - 12.36) / (1.60 * r)) ** 2
    laubwerk(g, w, lambda s, y: a + .07 < s < b - .07 and 12.50 < y < 14.63 and bogen(s, y) > 1.0, a, b, 12.45, 14.66, .02, .125, .155, 5, DU, .07)
    if not lmlib.GROB:                                                                          # zwei Bäumchen wachsen auf den Mittelpfosten ins Bogenfeld
        for q in (-1, 1):
            x = m + q * .555
            ranke(g, w, [(x, 10.75), (x - .02, 11.4), (x + .02, 12.1), (x, 12.75), (x, 13.10)], .04, .055, mat=S, k=DU)
            for a_, r_ in ((-52, .72), (-26, .80), (0, .74), (26, .72), (52, .58)):
                u, v = math.sin(math.radians(a_)), math.cos(math.radians(a_))
                ranke(g, w, weich_([(x, 12.85), (x + u * r_ * .35, 12.95 + v * r_ * .30), (x + u * r_ * .85, 12.95 + v * r_ * .75)]), .05, .045, mat=S, k=DU)
        laubwerk(g, w, lambda s, y: abs(abs(s - m) - .555) < .085 and 10.8 < y < 12.75, m - .7, m + .7, 10.8, 12.8, .05, .10, .11, 9, DU, .05)
        laubwerk(g, w, lambda s, y: bogen(s, y, .93) < 1 and 12.95 < y and abs(abs(s - m) - .60) < .14 + .62 * (y - 12.95), a, b, 12.9, 13.95, .03, .115, .14, 8, DU, .07)
    fallrohr(g, w, .13, -.2, 14.5)
    for q in (-1, 1):                                                                           # Lisenen
        g.box(w, m + q * 2.44 - .09, m + q * 2.44 + .09, 9.95, 19.0, 0, .08, S, faces='flr', **SK)
    g.panel(w, 0, w.L, EG, 14.70, O, 0, P, **PK)
    balkon(g, w, m, 2.80, 9.72, 10.60, 0, [m + q for q in (-2.58, -1.22, 1.22, 2.58)], kons=.80)
    # Giebelgeschoss
    G = [kreuzfenster(g, w, s, 15.06, 17.02, 16.30, 1.84, .02, True, False, False, 2, False, .10) for s in X]
    gesims(g, [(0, 0), (w.L, 0)], 14.92, .17, .30, w=w)
    if not lmlib.GROB:
        gr, g.grp = g.grp, 'nah'
        for s in (1.18, 3.82, m - 2.44, m + 2.44, w.L - 3.82, w.L - 1.18):
            g.box(w, s - .09, s + .09, 14.38, 14.68, 0, .12, S, faces='flrb', **DU)
        g.grp = gr
    halb = [(7.205, 15.70), (6.95, 15.98), (6.62, 16.42), (6.38, 16.95), (6.24, 17.45), (6.17, 17.86)]
    Fl = glatt(halb, 3)
    V = spiegelzug(Fl + [(6.10, 18.04), (3.42, 18.04), (3.38, 18.50)] + glatt([(3.36, 18.55), (3.20, 18.86), (2.92, 19.02), (2.56, 19.12)], 3) + [(2.50, 19.14)], m)
    giebelwand(g, w, V, 14.70, G, 0, S, **QK)
    ruecken(g, w, V, 14.9, .45)
    for q in (-1, 1):
        giebelkante(g, w, [(m + q * x, y) for x, y in Fl][::-q], .18, .13, .50, S, **DU)
        riffeln(g, w, sorted((m + q * x, y) for x, y in Fl), 14.95, rand=.12)
        Z = [(3.38, 18.02), (3.36, 18.55), (3.20, 18.86), (2.92, 19.02), (2.46, 19.12)]
        giebelkante(g, w, [(m + q * x, y) for x, y in Z][::-q], .16, .12, .50, S, **DU)
        s = sorted((m + q * 6.20, m + q * 2.40))
        gesims(g, [(s[0], 0), (s[1], 0)], 17.52, .11, .18, w=w)
        s = sorted((m + q * 6.26, m + q * 3.30))
        gesims(g, [(s[0], 0), (s[1], 0)], 18.10, .20, .26, w=w, dick=0.45)
        zapfen(g, w.xz(m + q * 3.38, -.2), 18.10, .60, .13, .55)
        zapfen(g, w.xz(m + q * 2.40, -.2), 19.22, .62, .14, .62)
        if not lmlib.GROB:
            for x in (3.36, 6.10):
                g.box(w, m + q * x - .08, m + q * x + .08, 14.92, 18.0, 0, .06, S, faces='flr', **SK)
        zwerchgiebel(g, w, m + q * 4.705)
    # Mittelstück mit Stadtwappen, Schwüngen und Bekrönung
    gesims(g, [(m - 2.52, 0), (m + 2.52, 0)], 19.24, .20, .26, w=w, dick=0.45)
    Z = glatt([(2.36, 19.24), (1.90, 19.46), (1.58, 19.92), (1.36, 20.50), (1.27, 21.20), (1.20, 21.82)], 3)
    V = spiegelzug(Z, m)
    giebelwand(g, w, V, 19.1, (), 0, S, **QK)
    ruecken(g, w, V, 19.1, .45)
    for q in (-1, 1):
        giebelkante(g, w, [(m + q * x, y) for x, y in Z][::-q], .16, .12, .50, S, **DU)
        riffeln(g, w, sorted((m + q * x, y) for x, y in Z if x > 1.24), 19.22, rand=.06)
        g.box(w, m + q * 1.12 - .08, m + q * 1.12 + .08, 19.24, 21.8, 0, .10, S, faces='flr', **DU)
        zapfen(g, w.xz(m + q * 1.20, -.2), 22.02, .60, .13, .52)
    wappen(g, w, m, 20.55, 2.0, 2.35, .02, DU)
    gesims(g, [(m - 1.38, 0), (m + 1.38, 0)], 22.04, .18, .26, w=w, dick=0.45)
    spitzaufsatz(g, w, m, 22.00, 1.00, 24.05, 25.30)


def zwerchgiebel(g, w, c):
    """seitliches Ziergiebelchen mit Kuppelkappe"""
    Z = glatt([(1.38, 18.08), (1.15, 18.24), (.80, 18.66), (.58, 19.10), (.47, 19.72)], 3)
    V = spiegelzug(Z, c)
    giebelwand(g, w, V, 18.0, (), 0, S, **QK)
    ruecken(g, w, V, 18.0, .45)
    riffeln(g, w, V, 18.10, rand=.28)
    for q in (-1, 1):
        giebelkante(g, w, [(c + q * x, y) for x, y in Z][::-q], .13, .10, .50, S, **DU)
    g.box(w, c - .60, c + .60, 19.72, 19.84, -.62, .17, S, faces='flrtbk', **DU)
    p = w.xz(c, -.225)
    if lmlib.GROB:
        fernprofil(g, S, p, [(.46, 19.8), (.36, 20.2), (0, 20.95)], 5, **DU)
        return
    g.lathe(S, p, [(.47, 19.84), (.48, 19.98), (.42, 20.18), (.28, 20.34), (.15, 20.42), (.12, 20.52), (.19, 20.58), (.12, 20.64), (.09, 20.74), (.15, 20.86), (.10, 20.98), (0, 21.10)], 10, **DU)
    g.tube(EI, [(p[0], 21.05, p[1]), (p[0], 21.5, p[1])], [.012, .004], 4, **ZK)


# ---------------------------------------------------------------- Westbau mit Saalfenster
def westbau(g, w):
    m = TW - WM
    X = (TW + 15.46, TW + 19.66)
    g.panel(w, 0, w.L, 2.2, EG, [bogenfenster(g, w, s, 2.36, 2.28, 4.92, zier=True, weit=.36) for s in X], 0, S, **QK)
    # sechs Lichter unter dem Balkon
    O, La = [], []
    for i in range(3):
        for q in (-1, 1):
            c = m + (i - 1) * 2.42 + q * .54
            La.append(licht(g, w, flachop(c, .84, 6.62, 8.20), .03))
            o = flachop(c, .84, 8.42, 8.98)
            La.append(licht(g, w, o, .03))
            feinteilung(g, w, o, -.18, 3, 2)
    rahmen(g, w, m - 3.68, m + 3.68, 6.60, 9.22, La, .03)
    ohren(g, w, m - 3.68, m + 3.68, 6.60, 9.22, .03)
    sohlbank(g, w, m - 3.80, m + 3.80, 6.56, .17)
    O.append(flachop(m, 7.30, 6.62, 9.18))
    balkon(g, w, m, 4.02, 9.86, 10.75, 0, [m + q for q in (-3.82, -1.32, 1.32, 3.82)], tief=.95, kons=.82)
    # Saalfenster: unten Riegel mit vier Lichtern, oben drei Bögen unter gemeinsamem Korbbogen
    d, La = .03, []
    for c, b in ((-2.10, 1.34), (-.54, .88), (.54, .88), (2.10, 1.34)):
        La.append(licht(g, w, flachop(m + c, b, 10.72, 11.98), d, cols=1))
    for c, b, yk in ((-2.10, 1.34, 14.18), (0, 1.96, 15.05), (2.10, 1.34, 14.18)):
        o = flachop(m + c, b, 12.24, yk, 'arch', n=14)
        La.append(licht(g, w, o, d, .34, .10, 3, 5))
    kb = lambda t, r=0.0: (m + (3.02 + r) * math.cos(t), 14.35 + (2.17 + r) * math.sin(t))
    TT = np.linspace(math.pi, 0, 19 if not lmlib.GROB else 7)
    V = [(m - 3.02, 14.35)] + [kb(t) for t in TT[1:-1]] + [(m + 3.02, 14.35)]
    giebelwand(g, w, V, 10.70, La, d, S, **SK)
    if not lmlib.GROB:
        g.sweep(S, [(m - 3.02, 10.7)] + V + [(m + 3.02, 10.7)], [(0, -.01), (0, d)], w=w, plane='v', smooth=False, **SK)
    if not lmlib.FLACH:
        g.sweep(S, [kb(t, .02) for t in TT], [(.12, .0), (.14, .12), (.05, .20), (-.06, .14), (-.10, .03)], w=w, plane='v', caps=True, **DU)
        for q in (-1, 1):
            g.box(w, m + q * 3.06 - .17, m + q * 3.06 + .17, 14.12, 14.40, 0, .24, S, faces='flrtb', **DU)
            for x, y0, y1 in ((1.21, 10.75, 14.18), (2.98, 10.75, 14.12)):                       # Säulchen an den Pfosten
                g.box(w, m + q * x - .07, m + q * x + .07, y0, y1, d, d + .10, S, faces='flr', **SK)
            g.box(w, m + q * 1.21 - .20, m + q * 1.21 + .20, 14.10, 14.28, d, d + .16, S, faces='flrtb', **DU)
    O += [flachop(m, 5.80, 10.74, 14.90), flachop(m, 2.20, 14.90, 16.05)]
    # Putz bis zum Giebelgesims; der Giebelfuß aus Werkstein liegt davor
    g.panel(w, .0, w.L, EG, 18.0, O, 0, P, **PK)
    stein = lambda s, y: ((s - m) / 3.16) ** 2 + (max(0, y - 14.35) / 2.31) ** 2
    if not lmlib.GROB:
        for q in (-1, 1):                                                                       # Zwickel über dem Bogen
            Z = [(m + q * 3.12, 17.86)] + [(m + q * (3.12 * math.cos(t)), 14.35 + 2.27 * math.sin(t)) for t in np.linspace(.0, math.pi / 2, 9)] + [(m, 17.86)]
            platte(g, w, Z[::q], 0, .02, S, **QK)
    if not lmlib.GROB:
        gr, g.grp = g.grp, 'nah'
        for a in (8, 20, 44, 56, 124, 136, 160, 172):                                                    # Rosettenblöcke im Bogenlauf
            t_ = math.radians(a)
            c = kb(t_, .05)
            v = np.array([math.cos(t_) / 3.02, math.sin(t_) / 2.17])
            v /= np.linalg.norm(v)
            u = np.array([v[1], -v[0]])
            platte(g, w, [tuple(np.array(c) + v * i * .19 + u * j * .15) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], .0, .24, S, **DU)
            g.scheibe(w, c[0], c[1], [(.12, .24), (.08, .29), (.04, .26), (0, .30)], 8, S, **DU)
        krabbe_ = lambda c, d: g.scheibe(w, c[0], c[1], [(.15, d), (.13, d + .09), (.06, d + .06), (0, d + .13)], 7, S, **DU)
        for q in (-1, 1):                                                                       # Kielbogen über dem Scheitel mit Krabben
            Kb = weich_([(m + q * 1.50, 16.20), (m + q * 1.02, 16.44), (m + q * .58, 16.76), (m + q * .28, 17.20), (m + q * .10, 17.72)], 2)
            g.sweep(S, Kb if q < 0 else Kb[::-1], [(.09, .0), (.10, .12), (.03, .19), (-.05, .14), (-.08, .0)], w=w, plane='v', caps=True, **DU)
            for c in ((1.02, 16.66), (.66, 16.92), (.42, 17.30)):
                krabbe_((m + q * c[0], c[1]), .02)
        laubwerk(g, w, lambda s, y: ((s - m) / 3.02) ** 2 + ((y - 14.35) / 2.27) ** 2 > 1 and abs(s - m) < .95 - .62 * (y - 16.5) and y < 17.6, m - 1.1, m + 1.1, 16.5, 17.65, .03, .125, .15, 12, DU, .08)
        g.lathe(S, w.xz(m, .06), [(0, 17.30), (.10, 17.34), (.09, 17.60), (.24, 17.74), (.13, 17.90), (.22, 18.06)], 8, **DU)
        g.grp = gr
    for q in (-1, 1):                                                                           # Friesstücke unter dem Giebelfuß
        a, b = sorted((m + q * 3.16, m + q * 5.05))
        a, b = max(a, 0.02), min(b, w.L)
        g.box(w, a, b, 17.02, 17.92, 0, .06, S, faces='flrtb', **DU)
        laubwerk(g, w, lambda s, y: a + .1 < s < b - .1 and 17.1 < y < 17.85, a, b, 17.05, 17.9, .06, .19, .17, 21 + q, DU, .07)
        s = m + q * 4.92
        s = min(max(s, .16), w.L - .16)
        g.box(w, s - .12, s + .12, 16.62, 17.06, 0, .16, S, faces='flrb', **DU)
    gesims(g, [(max(0, m - 5.1), 0), (min(w.L, m + 5.1), 0)], 18.10, .20, .26, w=w)
    # Giebel
    l, r = m, w.L - m
    def flanke(h):
        return glatt([(h, 18.62), (h - .22, 19.10), (h - .62, 19.62), (3.98, 20.06), (3.55, 20.40), (3.30, 20.86), (3.22, 21.20)], 3)
    a, b = flanke(l), flanke(r)
    V = [(m - x, y) for x, y in a] + [(m + x, y) for x, y in reversed(b)]
    giebelwand(g, w, V, 18.0, (), 0, S, **QK)
    ruecken(g, w, V, 17.4, .42)
    for q, Z in ((-1, a), (1, b)):
        giebelkante(g, w, [(m + q * x, y) for x, y in Z][::-q], .18, .13, .46, S, **DU)
        zapfen(g, w.xz(m + q * 3.16, -.2), 21.36, .58, .13, .55)
        zapfen(g, w.xz(m + q * ((l if q < 0 else r) - .16), -.2), 18.70, .50, .12, .40)
        g.box(w, m + q * 1.28 - .06, m + q * 1.28 + .06, 18.1, 20.5, 0, .05, S, faces='flr', **SK)
        g.box(w, m + q * 3.08 - .08, m + q * 3.08 + .08, 18.1, 20.5, 0, .06, S, faces='flr', **SK)
    figur(g, w, m, 18.05, .10)
    if not lmlib.FLACH:
        gesims(g, [(m - 3.24, 0), (m + 3.24, 0)], 20.66, .13, .20, w=w)
    gesims(g, [(m - 3.34, 0), (m + 3.34, 0)], 21.38, .20, .26, w=w, dick=0.42)
    Z = glatt([(2.92, 21.40), (2.50, 21.66), (1.98, 22.12), (1.52, 22.72), (1.30, 23.40), (1.24, 24.10)], 3)
    V = spiegelzug(Z, m)
    giebelwand(g, w, V, 21.2, (), 0, S, **QK)
    ruecken(g, w, V, 21.2, .42)
    for q in (-1, 1):
        giebelkante(g, w, [(m + q * x, y) for x, y in Z][::-q], .16, .12, .46, S, **DU)
        zapfen(g, w.xz(m + q * 1.18, -.2), 24.34, .58, .13, .62)
    laubwerk(g, w, lambda s, y: abs(s - m) < 1.0 and 21.5 < y < 24.0, m - 1.1, m + 1.1, 21.45, 24.05, .0, .21, .20, 31, DU, .09)
    wappen(g, w, m, 22.75, 1.7, 2.1, .03, DU)
    gesims(g, [(m - 1.42, 0), (m + 1.42, 0)], 24.36, .18, .26, w=w, dick=0.42)
    spitzaufsatz(g, w, m, 24.32, 1.00, 26.45, 27.85)


@nah
def figur(g, w, s, y, d):
    """kleine Standfigur auf der Bogenspitze, nur im Umriss"""
    c = w.xz(s, d + .10)
    g.lathe(S, c, [(0, y - .16), (.30, y - .15), (.26, y), (.20, y + .06), (.24, y + .45), (.17, y + .75), (.22, y + .98), (.10, y + 1.14), (.13, y + 1.28), (.10, y + 1.42), (0, y + 1.48)], 8, **XU)
    for q in (-1, 1):
        ranke(g, w, weich_([(s + q * .15, y + 1.0), (s + q * .42, y + .95), (s + q * .45, y + .55), (s + q * .30, y + .35)]), d + .05, .07, mat=S, k=XU)


# ---------------------------------------------------------------- Turm
def okt(r, dreh=22.5):
    """Achteck um die Turmachse, r = Inkreis"""
    q = r / math.cos(math.pi / 8)
    return [(TX + q * math.cos(math.radians(90 + dreh - 45 * i)), TZ + q * math.sin(math.radians(90 + dreh - 45 * i))) for i in range(8)]


def turmschaft(g):
    Q = quadrat(TX, TZ, TH)
    WS_ = seiten(Q)
    for w in WS_:
        n = w.at(np.array([w.L / 2]))[1][0]
        sued, ost, nord, west = n[1] > .5, n[0] > .5, n[1] < -.5, n[0] < -.5
        O, y0 = [], 14.0
        if nord:
            xp = TE + 10.02                                                                      # Portalachse vom Osteck
            O.append(portalbogen(g, w, xp))
            O += [kreuzfenster(g, w, xp, 6.52, 8.90, 7.86, 2.36, n=3, kiel=False, bank=False, putz=False, rand=.18)]
            if not lmlib.FLACH:
                gesims(g, [(xp - 1.42, 0), (xp + 1.42, 0)], 9.42, .14, .22, w=w, k=SK)
            for y, h in ((10.72, 2.36), (15.06, 1.86)):                                          # gekuppelte Fenster
                La = [licht(g, w, flachop(xp + q * .52, .80, y, y + h), .025, rows=2) for q in (-1, 1)]
                rahmen(g, w, xp - 1.10, xp + 1.10, y - .02, y + h + .20, La, .025)
                O.append(flachop(xp, 2.14, y, y + h + .16))
                sohlbank(g, w, xp - 1.08, xp + 1.08, y, .11)
            O.append(schlitz(g, w, 2.90, 22.50, 24.60))
            g.panel(w, 0, w.L, UK, EG, [O[0]], 0, S, **QK)
            g.panel(w, 0, w.L, 6.4, 28.75, O[1:], 0, P, **PK)
            blattuhr(g, w, 2.90, True)
        else:
            if ost:
                La = []
                for q in (-1, 1):
                    La += [licht(g, w, flachop(2.85 + q * .29, .40, y, y + h), .025) for y, h in ((19.20, 1.15), (20.50, .62))]
                rahmen(g, w, 2.20, 3.50, 19.12, 21.32, La, .025)
                O.append(flachop(2.85, 1.24, 19.15, 21.28))
            elif sued:
                O.append(schlitz(g, w, 2.45, 22.50, 24.60))
            g.panel(w, 0, w.L, y0, 28.75, O, 0, P, **PK)
            if ost or west:
                a, b = (w.L - .60, w.L) if ost else (0, .60)
                g.rect(w, a, b, UK, EG, 0, S, **QK)
                g.rect(w, a, b, EG, 14.0, 0, P, **PK)
            blattuhr(g, w, 2.85, False)
        kragfries(g, w, nord)
    return WS_


def schlitz(g, w, s, y0, y1):
    o = licht(g, w, flachop(s, .30, y0, y1), .025, .30, .04)
    rahmen(g, w, s - .28, s + .28, y0 - .10, y1 + .16, [o], .025)
    return flachop(s, .48, y0 - .06, y1 + .12)


def blattuhr(g, w, s, gross):
    y, R = 27.35, 1.18
    if gross and not lmlib.FLACH:                                                               # Nordseite: Rankenrahmen um die ganze Uhr
        V = [(s - 1.52, 28.75), (s + 1.52, 28.75), (s + 1.56, 26.2), (s + 1.40, 25.82), (s + .7, 25.70), (s, 25.62), (s - .7, 25.70), (s - 1.40, 25.82), (s - 1.56, 26.2)]
        platte(g, w, V, 0, .05, S, **DU)
        laubwerk(g, w, lambda a, b: 1.27 < math.hypot(a - s, b - y) and abs(a - s) < 1.52 and b < 28.75, s - 1.5, s + 1.5, 25.75, 28.8, .05, .20, .19, 41, DU, .09)
    elif not lmlib.GROB:                                                                        # übrige Seiten: Laub nur über der Uhr
        laubwerk(g, w, lambda a, b: 1.27 < math.hypot(a - s, b - y) < 1.85 and 27.95 < b < 28.70, s - 1.8, s + 1.8, 27.9, 28.75, .0, .165, .19, 43, DU, .09)
    if gross and not lmlib.FLACH:
        w = Wand([w.xz(0, .05), w.xz(w.L, .05)])
    uhrblatt(g, w, s, y, R, (10.2, 2.4))


def kragfries(g, w, nord):
    """Laubkonsolen unter der Galerie"""
    laubwerk(g, w, lambda s, y: -.15 < s < w.L + .15 and 28.88 < y < 29.42, -.2, w.L + .2, 28.90, 29.45, .16, .165, .20, 51 + nord, dict(ash=0, age=.70), .13)
    laubwerk(g, w, lambda s, y: .03 < min(s, w.L - s) < .72 - .8 * max(0, 28.45 - y) and 28.10 < y < 28.70, 0, w.L, 28.10, 28.70, .0, .165, .20, 53 + nord, dict(ash=0, age=.70), .10)

def galerie(g, W4):
    Q = quadrat(TX, TZ, TH)
    g.sweep(S, Q, [(0, 28.62), (.06, 28.74), (.14, 28.86), (.16, 29.40), (.26, 29.66), (.36, 29.76), (.40, 29.84), (.42, 30.04), (.0, 30.05)], closed=True, smooth=False, **DU)
    a = TH + .30
    for w in seiten(quadrat(TX, TZ, a)):
        if lmlib.GROB:
            g.box(w, 0, w.L, 30.05, 31.0, -.22, 0, S, faces='ftk', **DU)
            continue
        g.box(w, .3, w.L - .3, 30.05, 30.20, -.22, .02, S, faces='ftk', **DU)
        g.box(w, .3, w.L - .3, 30.84, 31.02, -.24, .05, S, faces='ftbk', **DU)
        gr, g.grp = g.grp, 'nah'
        X = [.62 + (w.L - 1.24) * (i + .5) / 13 for i in range(13)]
        for i, s in enumerate(X):
            b = .15 if i in (4, 8) else .075
            g.box(w, s - b, s + b, 30.20, 30.84, -.17 - (.02 if b > .1 else 0), -.04 + (.04 if b > .1 else 0), S, faces='flrk', **DU)
        g.grp = gr
    # zurückgesetztes Obergeschoss mit je drei Rundbogen
    b = 2.50
    for w in seiten(quadrat(TX, TZ, b)):
        O = [licht(g, w, flachop(w.L / 2 + q * 1.36, .94, 30.62, 32.02, 'arch', n=12), 0, .34, .07, 2, 2) for q in (-1, 0, 1)]
        g.panel(w, 0, w.L, 30.0, 33.0, O, 0, S, **QK)
        if not lmlib.GROB:
            gr, g.grp = g.grp, 'nah'
            for q in (-1, 0, 1):
                c = w.L / 2 + q * 1.36
                g.sweep(S, [(c + .60 * math.cos(t), 32.02 + .60 * math.sin(t)) for t in np.linspace(math.pi, 0, 11)], [(.05, 0), (.05, .06), (-.05, .06), (-.05, 0)], w=w, plane='v', **SK)
            n = 19
            for i in range(n):                                                                  # Zahnschnitt
                s = .15 + (w.L - .3) * (i + .5) / n
                g.box(w, s - .06, s + .06, 32.98, 33.12, 0, .12, S, faces='flrb', **SK)
            g.grp = gr
    g.sweep(S, quadrat(TX, TZ, b), [(0, 32.84), (.05, 32.88), (.05, 33.10), (.16, 33.14), (.20, 33.26), (.26, 33.34), (.0, 33.36)], closed=True, smooth=False, **SK)
    # Ecktürmchen
    for i, (qx, qz) in enumerate(((1, 1), (1, -1), (-1, -1), (-1, 1))):
        c = (TX + qx * 2.70, TZ + qz * 2.70)
        R8 = lambda r: [(c[0] + r / math.cos(math.pi / 8) * math.cos(math.radians(67.5 - 45 * j)), c[1] + r / math.cos(math.pi / 8) * math.sin(math.radians(67.5 - 45 * j))) for j in range(8)]
        for w in seiten(R8(.56)):
            g.rect(w, 0, w.L, 30.05, 33.2, 0, S, **QK)
        if not lmlib.GROB:
            gr, g.grp = g.grp, 'nah'
            for j in range(5):                                                                  # Bänderung
                y = 30.42 + j * .54
                g.sweep(S, R8(.56), [(0, y), (.03, y + .02), (.03, y + .25), (0, y + .27)], closed=True, smooth=False, **SK)
            g.grp = gr
        g.sweep(S, R8(.56), [(0, 30.98), (.09, 31.0), (.09, 31.08), (0, 31.10)], closed=True, smooth=False, **DU)
        g.sweep(S, R8(.56), [(0, 33.02), (.08, 33.08), (.12, 33.16), (.04, 33.24), (.04, 33.62), (.10, 33.68), (.10, 33.80), (-.2, 33.82)], closed=True, smooth=False, **DU)
        pr = [(.50, 33.79), (.69, 33.80), (.69, 33.86), (.64, 34.06), (.58, 34.30), (.44, 34.56), (.27, 34.80), (.21, 34.90), (.21, 35.36), (.27, 35.44), (.27, 35.52), (.20, 35.62), (.21, 35.74), (.13, 35.92), (.05, 36.06), (.04, 36.22)]
        if lmlib.GROB:
            fernprofil(g, K, c, [(.70, 33.80), (.60, 34.3), (.22, 34.9), (.22, 35.6), (0, 36.4)], 6, **KK)
        else:
            g.lathe(K, c, pr, 12, **KK)
            kugel(g, c, 36.30, .09, K, segs=8)
            g.tube(EI, [(c[0], 36.3, c[1]), (c[0], 37.05, c[1])], [.014, .006], 4, **ZK)
            g.box(Wand([(c[0] - .13, c[1] + .009), (c[0] + .13, c[1] + .009)]), 0, .26, 36.72, 36.745, -.018, 0, EI, faces='flrtbk', **ZK)


def turmhelm(g):
    """Ziegelpyramide, offene Laterne, Zwiebelhaube, Umgang, kleine Laterne, Kappe, Stange mit Kugel und Fahne"""
    def quad(a, y):
        return [(x, y, z) for x, z in quadrat(TX, TZ, a)]
    N = [(2.76, 33.32), (2.42, 33.54), (2.12, 33.88), (1.90, 34.25), (1.70, 34.65), (1.52, 35.05), (1.35, 35.48), (1.20, 35.92), (1.05, 36.38)]
    if lmlib.GROB:
        N = [N[i] for i in (0, 2, 5, 8)]
    for (a, y), (b, z) in zip(N[:-1], N[1:]):
        U, V = quad(a, y), quad(b, z)
        for i in range(4):
            g.dach(T, [U[i], U[(i + 1) % 4], V[(i + 1) % 4], V[i]], **TK)
    if not lmlib.GROB:
        for i in range(4):
            g.tube(T, [quad(a, y + .02)[i] for a, y in N], .085, 6, ash=0, age=.35)
    r0 = 1.63
    F = seiten(okt(r0))
    for w in F:                                                                                 # verkleideter Fuß und Brüstung
        g.rect(w, 0, w.L, 34.4, 36.32, 0, K, **KK)
        if lmlib.FLACH:
            g.rect(w, 0, w.L, 36.32, 38.50, 0, K, **KK)
            g.rect(w, .28, w.L - .28, 37.05, 38.3, .03, GL, **ZK)
            continue
        o = Op(w.L / 2, w.L - .46, 37.04, 38.40 - (w.L - .46) / 2, 'arch', n=10)
        g.panel(w, 0, w.L, 37.04, 38.60, [o], 0, K, **KK)
        g.sweep(K, o.contour(w.ds), [(0, 0), (0, -.16)], w=w, plane='v', **KK)
        v = Wand([w.xz(w.L, -.16), w.xz(0, -.16)])
        g.panel(v, .07, v.L - .07, 37.04, 38.60, [Op(v.L / 2, o.w, o.y0, o.y1, 'arch', n=10)], 0, K, **KK)
        for y, h in ((36.32, .10), (36.93, .12)):
            g.box(w, 0, w.L, y, y + h, -.14, .035, K, faces='ftbk', **KK)
        for s in (.10, w.L - .10):
            g.box(w, s - .10, s + .10, 36.4, 37.0, -.12, 0, K, faces='flrk', **KK)
        if not lmlib.GROB:
            gr, g.grp = g.grp, 'nah'
            for i in range(5):
                s = .23 + (w.L - .46) * (i + .5) / 5
                g.box(w, s - .035, s + .035, 36.42, 36.93, -.09, -.02, K, faces='flrk', **KK)
            g.box(w, -.05, .05, 36.35, 38.50, 0, .06, K, faces='flr', **KK)
            g.grp = gr
    Bo = okt(r0 - .02)
    g.poly(K, [(x, 36.36, z) for x, z in Bo], n=(0, 1, 0), **KK)
    g.poly(K, [(x, 38.56, z) for x, z in Bo], n=(0, -1, 0), **KK)
    g.sweep(K, okt(r0), [(0, 38.42), (.06, 38.46), (.08, 38.58), (.18, 38.68), (.20, 38.82), (.0, 38.92), (-.16, 39.02)], closed=True, smooth=False, **KK)
    if not lmlib.GROB:
        for x, z in okt(r0 + .10):                                                              # Knäufe auf den Ecken
            g.lathe(K, (x, z), [(0, 38.28), (.05, 38.33), (.10, 38.44), (.05, 38.58), (.07, 38.88), (.10, 39.02), (.04, 39.20), (0, 39.36)], 6, **KK)
    PR = [(1.46, 38.98), (1.53, 39.20), (1.62, 39.60), (1.66, 40.02), (1.63, 40.46), (1.50, 40.92), (1.27, 41.36), (1.03, 41.76), (.87, 42.14), (.78, 42.52), (.76, 42.78)]
    if lmlib.GROB:
        PR = PR[::2] if not lmlib.FLACH else [PR[i] for i in (0, 3, 6, 10)]
    for (a, y), (b, z) in zip(PR[:-1], PR[1:]):
        absatz(g, K, okt(a), y, okt(b), z, **KK)
    if not lmlib.GROB:
        for i in range(8):                                                                      # Rippen
            g.tube(K, [(okt(a)[i][0], y, okt(a)[i][1]) for a, y in PR], .035, 5, **KK)
    g.sweep(K, okt(.76), [(0, 42.72), (.06, 42.78), (.10, 42.92), (.22, 43.06), (.26, 43.16), (.31, 43.24), (.31, 43.32), (-.3, 43.34)], closed=True, smooth=False, **KK)
    if not lmlib.GROB:                                                                          # Umgang mit gebauchtem Gitter
        gr, g.grp = g.grp, 'nah'
        for w in seiten(okt(1.04)):
            g.box(w, 0, w.L, 44.10, 44.14, -.02, .02, EI, faces='ftbk', **ZK)
            for i in range(3):
                s = w.L * (i + .5) / 3
                g.tube(EI, [punkt(w, s + a, y, d) for a, y, d in ((0, 43.32, -.05), (.05, 43.50, .13), (-.05, 43.72, .15), (.04, 43.94, .02), (0, 44.12, 0))], .012, 4, **ZK)
                g.tube(EI, [punkt(w, s + a, y, d) for a, y, d in ((-.13, 43.40, .02), (.02, 43.62, .15), (.13, 43.84, .10), (.0, 44.08, .0))], .009, 4, **ZK)
        g.grp = gr
    for w in seiten(okt(.55)):
        o = flachop(w.L / 2, w.L - .20, 43.60, 45.00, 'arch', n=8)
        g.fenster(w, o, .10, 0, None, K, GL, 1, 1, .03, .03, K, **KK)
        g.panel(w, 0, w.L, 43.25, 45.44, [o], 0, K, **KK)
    KP = [(.55, 45.34), (.68, 45.42), (.75, 45.50), (.75, 45.58), (.66, 45.76), (.58, 46.05), (.47, 46.42), (.33, 46.74), (.19, 47.00), (.12, 47.16)]
    if lmlib.GROB:
        KP = [KP[i] for i in (0, 3, 6, 9)]
    for (a, y), (b, z) in zip(KP[:-1], KP[1:]):
        absatz(g, K, okt(a), y, okt(b), z, **KK)
    c = (TX, TZ)
    if lmlib.GROB:
        fernprofil(g, K, c, [(.14, 47.3), (.08, 50.1)], 5, **KK)
        kugel(g, c, 50.38, .34, 'Gold')
        fernprofil(g, 'Gold', c, [(.05, 50.6), (.05, 51.3), (0, 51.5)], 4, **ZK)
        return
    g.lathe(K, c, [(.12, 47.12), (.17, 47.18), (.12, 47.26), (.105, 48.4), (.09, 49.4), (.07, 50.12)], 8, **KK)
    kugel(g, c, 50.38, .28, 'Gold', segs=14)
    g.tube(EI, [(TX, 50.6, TZ), (TX, 51.75, TZ)], [.03, .012], 5, **ZK)
    # Wetterfahne: schreitendes Tier, nur als Umriss
    V = [(-.52, .30), (-.40, .36), (-.12, .34), (.10, .42), (.24, .56), (.40, .52), (.46, .38), (.36, .28), (.26, .22), (.30, .02), (.20, .02), (.12, .18), (-.18, .16), (-.24, .0), (-.34, .0), (-.32, .18), (-.52, .20), (-.74, .34), (-.70, .22)]
    for q in (-1, 1):
        w = Wand([(TX - q * 1.0, TZ + q * .015), (TX + q * 1.0, TZ + q * .015)])
        U = [(1.0 + q * a, 51.10 + b) for a, b in V]
        flaeche(g, w, U if q < 0 else U[::-1], 0, 'Gold', **ZK)


# ---------------------------------------------------------------- Portal
def portaltuer(g, w, o):
    """dreiteilige Tür: breiter Mittelflügel, schmale Seitenflügel, geschwungener Kämpfer, geteiltes Oberlicht"""
    M, t, k = 'TuerBraun', -.38, dict(ash=0, age=.95)
    kr = lambda s: 3.02 + .32 * np.maximum(0, 1 - ((np.asarray(s, float) - o.c) / .74) ** 2)
    s = np.unique(np.concatenate([o.ss(w.ds), np.linspace(o.c - .74, o.c + .74, 11)]))
    g.between(w, s, np.full_like(s, o.y0), np.minimum(kr(s), o.hi(s)), t, M, **k)
    g.between(w, s, np.minimum(kr(s), o.hi(s)), o.hi(s), t - .02, GL, **ZK)
    if lmlib.GROB:
        return
    g.sweep(M, [(o.a, o.y0)] + o.contour(w.ds)[1:-1] + [(o.b, o.y0)], [(0, t - .02), (0, t + .07), (-.09, t + .07), (-.09, t - .02)], w=w, plane='v', smooth=False, **k)
    g.sweep(M, [(float(x), float(kr(x))) for x in np.linspace(o.a + .05, o.b - .05, 19)], [(.07, t - .02), (.07, t + .06), (.02, t + .11), (-.05, t + .11), (-.09, t + .05), (-.09, t)], w=w, plane='v', smooth=False, **k)
    gr, g.grp = g.grp, 'nah'
    for q in (-1, 1):
        x = o.c + q * .70
        g.box(w, x - .055, x + .055, o.y0, 3.04, t, t + .09, M, faces='flr', **k)                  # Pfosten
        g.box(w, x - .035, x + .035, 3.04, float(o.hi(x)), t - .02, t + .05, M, faces='flr', **k)
        a, b = sorted((o.c + q * .78, o.c + q * 1.12))
        for y0, y1 in ((.32, 1.05), (1.17, 1.95), (2.07, 2.82)):                                 # Füllungen der Seitenflügel
            platte(g, w, [(a, y1), (b, y1), (b, y0), (a, y0)], t, t + .035, M, **k)
        a, b = sorted((o.c + q * .05, o.c + q * .60))
        for y0, y1 in ((.32, 1.00), (1.14, 2.92)):                                               # Mittelflügel
            platte(g, w, [(a, y1), (b, y1), (b, y0), (a, y0)], t, t + .035, M, **k)
            platte(g, w, [(a + .09, y1 - .09), (b - .09, y1 - .09), (b - .09, y0 + .09), (a + .09, y0 + .09)], t + .03, t + .06, M, **k)
    for y in (3.80,):
        h = o.half(y)
        g.box(w, o.c - h, o.c + h, y - .018, y + .018, t - .02, t + .03, M, faces='ftb', **k)
    g.tube(EI, [punkt(w, o.c + .64, 1.08, t + .10), punkt(w, o.c + .64, 1.40, t + .10)], .018, 5, **ZK)
    g.grp = gr


def portalbogen(g, w, m):
    """Rundbogenportal zwischen Säulen, darüber Brüstung mit Schilden, Löwen und Maske; liefert den Ausschnitt der Turmwand"""
    y0, yk, r, sx = .12, 3.33, 1.225, 1.66
    o = Op(m, 2 * r, y0, yk, 'arch', n=18)
    # Vorlage
    a, b = m - 2.85, m + 2.85
    au = Op(m, 2 * r + .40, UK, yk, 'arch', n=18)
    if lmlib.FLACH:
        au.flach = True
        g.box(w, a, b, UK, 5.62, 0, .34, S, faces='flrt', **QK)
        g.rect(w, o.a, o.b, y0, yk, .36, 'TuerBraun', ash=0, age=.4)
        s = o.ss(w.ds)
        g.between(w, s, np.full_like(s, yk), o.hi(s), .36, GL, **ZK)
        g.box(w, m - 2.76, m + 2.76, 5.55, 6.44, .1, .72, S, faces='flrtb', **DU)
        for q in (-1, 1):
            g.box(w, m + q * sx - .3, m + q * sx + .3, UK, 3.4, .3, .62, S, faces='flrt', **DU)
        return flachop(m, 2.2, UK, 3.3)
    v = Wand([w.xz(a, .34), w.xz(b, .34)])
    au2 = Op(m - a, au.w, UK, yk, 'arch', n=18)
    g.panel(v, 0, v.L, UK, 5.62, [au2], 0, S, **QK)
    for s, q in ((a, -1), (b, 1)):
        u = Wand([w.xz(s, -.5), w.xz(s, .34)] if q < 0 else [w.xz(s, .34), w.xz(s, -.5)])
        g.rect(u, 0, u.L, UK, 5.62, 0, S, **QK)
    g.sweep(S, [(au.a, UK)] + au.contour(w.ds)[1:-1] + [(au.b, UK)], [(0, .34), (-.03, .30), (-.04, .20), (-.09, .14), (-.11, .04), (-.16, -.04), (-.20, -.08), (-.20, -.42)], w=w, plane='v', **SK)
    portaltuer(g, w, o)
    g.box(w, au.a, au.b, UK, y0, -.42, .30, 'StufenSand', faces='ft', **SK)
    g.box(w, m - 1.30, m + 1.30, UK, y0 - .16, .30, .66, 'StufenSand', faces='flrt', **SK)
    # Archivolte mit Rollwerk
    A_ = [(m - 1.56, 3.28)] + [(m + 1.56 * math.cos(t), yk + .12 + 1.56 * math.sin(t)) for t in np.linspace(math.pi, 0, 19)] + [(m + 1.56, 3.28)]
    g.sweep(S, A_, [(.17, .30), (.17, .44), (.08, .50), (-.08, .48), (-.17, .40), (-.17, .30)], w=w, plane='v', caps=True, **SK)
    if not lmlib.GROB:
        gr, g.grp = g.grp, 'nah'
        for i in range(1, 6):
            for q in (-1, 1):
                t = math.radians(90 - q * (12 + 13.5 * i))
                c = (m + 1.88 * math.cos(t), yk + .12 + 1.88 * math.sin(t))
                ranke(g, w, spirale(c, .18, math.degrees(t) + 90 * q, -.8 * q, 9), .36, .075, mat=S, k=DU)
        g.grp = gr
    for q in (-1, 1):                                                                           # Säulen, Sockel, Kapitell, Schilde
        c = m + q * sx
        block(g, w, c - .36, c + .36, UK, .58, .10, .82, S, ash=0, age=.80)
        block(g, w, c - .33, c + .33, .58, 1.22, .10, .78, S, **SK)
        p = w.xz(c, .46)
        g.lathe(S, p, [(.31, 1.22), (.33, 1.30), (.28, 1.40), (.25, 1.46), (.25, 2.74), (.28, 2.80)], 12 if not lmlib.GROB else 6, **SK)
        g.box(w, c - .36, c + .36, 2.80, 3.30, .10, .80, S, faces='flrtb', c=.05, **DU)
        if not lmlib.GROB:
            z = np.random.default_rng(7 + q)
            gr, g.grp = g.grp, 'nah'
            for i in range(9):                                                                  # Fruchtkranz
                g.scheibe(w, c - .28 + .07 * i, 3.05 + .10 * (-1) ** i, [(.10, .79), (.07, .86), (0, .88)], 7, S, ash=0, age=float(z.uniform(.4, .65)))
            g.grp = gr
            wappen(g, w, c + q * .04, 3.86, .62, 1.05, .46, DU)
    # Brüstung über dem Portal
    zug = [(m - 2.76, 0), (m - 2.76, .52), (m - 2.12, .52), (m - 1.96, .74), (m - 1.36, .74), (m - 1.20, .52), (m + 1.20, .52), (m + 1.36, .74), (m + 1.96, .74), (m + 2.12, .52), (m + 2.76, .52), (m + 2.76, 0)]
    g.sweep(S, zug, [(-.25, 5.42), (.0, 5.44), (.03, 5.54), (.10, 5.60), (.10, 5.68), (0, 5.72), (0, 6.26), (.05, 6.30), (.09, 6.38), (.09, 6.46), (-.16, 6.47)], w=w, smooth=False, **SK)
    g.poly(S, [punkt(w, s, 6.46, max(0, d - .02)) for s, d in zug], n=(0, 1, 0), **SK)
    if not lmlib.GROB:
        g.poly(S, [punkt(w, s, 5.44, max(0, d - .02)) for s, d in zug], n=(0, -1, 0), **DU)
        gr, g.grp = g.grp, 'nah'
        for q in (-1, 1):
            for x in (.95, 2.42):
                V = [(m + q * x + e, y) for e, y in ((-.14, 6.20), (.14, 6.20), (.14, 5.94), (.09, 5.83), (0, 5.78), (-.09, 5.83), (-.14, 5.94))]
                platte(g, w, V, .52, .56, S, **SK)
            c = w.xz(m + q * 2.72, .42)                                                          # kleiner Kopf auf der Brüstungsecke
            g.lathe(S, c, [(0, 5.98), (.10, 6.00), (.17, 6.12), (.15, 6.24), (.09, 6.32), (.15, 6.44), (.17, 6.56), (.12, 6.68), (0, 6.74)], 8, **DU)
        g.grp = gr
        for q in (-1, 1):
            x, z = w.xz(m + q * 2.60, .45)
            n = w.at(np.array([m]))[1][0]
            t = np.subtract(w.xz(1, 0), w.xz(0, 0))
            speier(g, (x, z), math.degrees(math.atan2(q * t[1] + .5 * n[1], q * t[0] + .5 * n[0])), 5.52, .85, mat=S)
            loewe(g, w, m + q * sx, 6.46, .48)
        maske(g, w, m, 6.06, .56)
    return Op(m, 4.6, UK, 5.3)


@nah
def loewe(g, w, s, y, d):
    """sitzender Schildhalter, vereinfacht"""
    c = w.xz(s, d - .04)
    g.box(w, s - .27, s + .27, y - .01, y + .08, d - .28, d + .27, S, faces='flrtb', **XU)
    g.lathe(S, c, [(.20, y + .07), (.25, y + .25), (.22, y + .50), (.19, y + .74), (.25, y + .92), (.24, y + 1.10), (.15, y + 1.26), (0, y + 1.32)], 10, **XU)
    k = w.xz(s, d + .13)
    g.lathe(S, k, [(0, y + .84), (.11, y + .88), (.13, y + .98), (.08, y + 1.08), (0, y + 1.10)], 8, **XU)
    V = [(s + a, y + b) for a, b in ((-.16, .72), (.16, .72), (.16, .38), (.10, .22), (0, .14), (-.10, .22), (-.16, .38))]
    platte(g, w, V, d + .14, d + .26, S, **{**SK, 'age': .62})
    for q in (-1, 1):
        g.tube(S, [punkt(w, s + q * .12, y + .84, d - .04), punkt(w, s + q * .23, y + .78, d + .04), punkt(w, s + q * .27, y + .60, d + .14), punkt(w, s + q * .13, y + .52, d + .28), punkt(w, s + q * .07, y + .52, d + .26)], [.05, .085, .07, .055, .001], 6, **XU)
        g.tube(S, [punkt(w, s + q * .10, y + .34, d - .02), punkt(w, s + q * .20, y + .28, d + .08), punkt(w, s + q * .22, y + .13, d + .22), punkt(w, s + q * .21, y + .10, d + .33)], [.05, .11, .08, .001], 6, **XU)


@nah
def maske(g, w, s, y, d):
    """Kopf im Scheitel der Brüstung, nur als Andeutung: Gesicht, Haar, Blütenkrone"""
    c = w.xz(s, d - .08)
    g.lathe(S, c, [(0, y - .60), (.14, y - .55), (.24, y - .36), (.31, y - .06), (.30, y + .18), (.18, y + .38), (0, y + .43)], 14, **{**SK, 'age': .62})
    P_ = lambda a, b, e: punkt(w, s + a, y + b, d + e)
    g.tube(S, [P_(0, .14, .20), P_(0, .08, .235), P_(0, -.10, .28), P_(0, -.14, .20)], [.001, .03, .055, .001], 6, **{**SK, 'age': .62})                                     # Nase
    for q in (-1, 1):
        g.tube(S, [P_(q * .03, .12, .22), P_(q * .11, .17, .22), P_(q * .22, .10, .15)], [.001, .035, .001], 5, **{**SK, 'age': .62})                                       # Braue
        g.tube(S, [P_(0, -.24, .20), P_(q * .08, -.25, .19), P_(q * .15, -.21, .14)], [.03, .028, .001], 5, **XU)                                            # Mund
        for V in ([(.02, .38), (.24, .36), (.38, .14), (.38, -.18), (.52, -.44), (.70, -.40)], [(.05, .48), (.34, .44), (.52, .20), (.52, -.10), (.66, -.24)], [(.12, -.54), (.34, -.66), (.56, -.60), (.66, -.74)],
                  [(.30, .40), (.52, .42), (.66, .26), (.72, .06)]):
            ranke(g, w, weich_([(s + q * a, y + b) for a, b in V]), d - .06, .11, mat=S, k=XU)
        g.scheibe(w, s + q * .26, y + .55, [(.15, d - .10), (.12, d + .06), (0, d + .10)], 7, S, **XU)
    g.scheibe(w, s, y + .68, [(.21, d - .12), (.16, d + .08), (.07, d + .05), (0, d + .12)], 8, S, **XU)
    g.scheibe(w, s, y + .93, [(.12, d - .12), (.08, d + .02), (0, d + .06)], 6, S, **XU)


# ---------------------------------------------------------------- Staffelgiebel und Hof
def staffelgiebel(g, w):
    """Giebel des Südflügels zum Hof und zur Nebenstraße"""
    m = 4.50
    O = [bogenfenster(g, w, 6.02, 1.80, 2.10, 5.02, weit=.18), bogenfenster(g, w, 1.50, 1.10, 2.40, 4.92, weit=.18),
         kreuzfenster(g, w, 6.02, 6.60, 9.05, 8.0, 1.90, kiel=False), kreuzfenster(g, w, 1.50, 6.35, 8.90, 7.9, 1.06, n=1, kiel=False),
         *bogenreihe(g, w, 6.02, 10.95, 12.62, 1.92, 2), *bogenreihe(g, w, 1.50, 10.85, 12.40, 1.12, 1)]
    for s, y0, y1, b in ((6.02, 15.45, 16.95, .72), (2.05, 15.30, 16.95, .72), (4.40, 19.25, 20.55, .46)):
        O.append(licht(g, w, flachop(s, b, y0, y1), 0, .30))
    n = flachop(m - .05, .66, 23.45, 23.86, 'arch')
    if not lmlib.FLACH:                                                                         # offenes Nischenrund in der obersten Staffel
        g.fenster(w, n, .30, 0, None, P, GL, 1, 1, .03, .04, H, **PK)
        O.append(n)
    staffeln(g, w, m, [(.84, 25.40), (1.68, 23.12), (2.46, 21.40), (3.32, 19.62), (4.10, 17.98), (m, 16.30)], O, 14.0)
    aus = tuple(float(q) for q in w.at(np.array([1.0]))[1][0])
    zu = lambda mat, V, **k: g_poly(g, mat, [punkt(w, *p) for p in V], aus, **k)
    zu(P, [(0, 16.28, -.03), (.42, 16.28, -.03), (.42, 16.88, -.03), (0, 16.33, -.03)], **PK)          # Restfläche unter der Dachschräge
    zu(P, [(-.26, 14.06, 0), (0, 14.06, 0), (0, 14.30, 0)], **PK)                                    # Stirn des Ziegelabsatzes am Hof
    zu(S, [(w.L, TR - .02, -.03), (w.L + .36, TR - .02, -.03), (w.L, TR + .64, -.03)], **SK)              # Stirn der Straßentraufe


def staffeln(g, w, m, St, O, yb):
    """abgetreppte Giebelmauer mit Ziegelabdeckung: St = [(halbe Breite, Oberkante)] von oben nach unten, yb = Unterkante der Rückseite"""
    V = [(m - x, y) for x, y in [q for i in range(len(St) - 1, -1, -1) for q in ((St[i][0], St[i][1]), (St[i - 1][0] + 1e-4 if i else 0, St[i][1]))]]
    V = V + [(2 * m - s, y) for s, y in reversed(V[:-1])]
    V[-1] = (w.L, V[-1][1])
    V[0] = (0, V[0][1])
    giebelwand(g, w, V, 2.2, O, 0, P, **PK)
    v = Wand([w.xz(w.L, -.40), w.xz(0, -.40)])
    giebelwand(g, v, [(w.L - s, y) for s, y in reversed(V)], yb, (), 0, P, **PK)
    for i, (x, y) in enumerate(St):                                                             # Staffeln mit Ziegelabdeckung und Wangen
        for q in (-1, 1):
            i_ = St[i - 1][0] if i else 0
            if i == 0 and q < 0:
                continue
            a, b = sorted((m + q * x, m + q * i_)) if i else (m - x, m + x)
            a, b = max(a, -.02), min(b, w.L + .02)
            g.box(w, a - (.07 if q < 0 or i == 0 else 0), b + (.07 if q > 0 or i == 0 else 0), y - .02, y + .06, -.50, .12, T, faces='flrbk', ash=0, age=.35)
            P_ = lambda s, h, d: punkt(w, s, h, d)
            a, b = a - (.07 if q < 0 or i == 0 else 0), b + (.07 if q > 0 or i == 0 else 0)
            g.dach(T, [P_(a, y + .06, .12), P_(b, y + .06, .12), P_(b, y + .30, -.19), P_(a, y + .30, -.19)], **TK)
            g.dach(T, [P_(a, y + .06, -.50), P_(b, y + .06, -.50), P_(b, y + .30, -.19), P_(a, y + .30, -.19)], **TK)
            for s, e in ((a, -1), (b, 1)):
                g_poly(g, T, [P_(s, y + .06, .12), P_(s, y + .30, -.19), P_(s, y + .06, -.50)], np.subtract(w.xz(1, 0), w.xz(0, 0)) * e, ash=0, age=.35)
            yu = St[i + 1][1] if i + 1 < len(St) else yb
            for s in ((m + q * x,) if i else (m - x, m + x)):
                e = 1 if s > m else -1
                s = min(max(s, 0), w.L)
                u = Wand([w.xz(s, 0), w.xz(s, -.40)] if e > 0 else [w.xz(s, -.40), w.xz(s, 0)])
                g.rect(u, 0, .40, yu, y, 0, P, **PK)


def g_poly(g, mat, P, n, **k):
    g.poly(mat, P, n=(float(n[0]), 0, float(n[1])), **k)


def hof(g, L):
    """Hofseite: Putz mit Werksteingewänden, unter dem Dach ein Fachwerkgeschoss über kleinem Ziegelabsatz"""
    X = {'H': (2.40, 5.90), 'C': (1.90,)}
    V = [(HX, C1[1]), C1, C2, E]
    U = {o: versetzt(V, o) for o in (.26, -.32, -.34)}
    for i, n in enumerate(('H', 'C', 'C3')):
        w = L[n]
        O = []
        for s in X.get(n, ()):
            O += [bogenfenster(g, w, s, 1.80, 2.30, 4.85, weit=.18, k=dict(ash=0, age=.45)), kreuzfenster(g, w, s, 5.80, 8.45, 7.40, 2.0, kiel=False), *bogenreihe(g, w, s, 10.22, 12.35, 2.04, 2)]
        g.panel(w, 0, w.L, UK, 14.0, O, 0, P, **PK)
        if not lmlib.GROB:
            g.box(w, 0, w.L, UK, .55, 0, .05, S, faces='ft', **DU)
        (a, b), (c, d) = U[.26][i:i + 2], U[-.34][i:i + 2]                                      # Ziegelabsatz
        g.dach(T, [(a[0], 14.06, a[1]), (b[0], 14.06, b[1]), (d[0], 14.62, d[1]), (c[0], 14.62, c[1])], **TK)
        v = Wand(U[-.32][i:i + 2])
        if n == 'C3':
            v = Wand([v.xz(0, 0), v.xz(v.L - .03, 0)])
        g.rect(v, 0, v.L, 14.5, 16.4, 0, 'PutzWeiss', ash=0, age=.25)
        fachwerk(g, v, n)
    g.sweep(S, V, [(0, 13.82), (.06, 13.86), (.10, 14.0), (.16, 14.06), (0, 14.10)], smooth=False, **SK)
    westhof(g, L)
    fallrohr(g, L['H'], .14, 0, 14.0)


def westhof(g, L):
    """Westflügel zum Hof und nach Westen. Belegt sind Treppenfenster und rechte Achse am Treppenhaus (Foto e) sowie Dachform und Westgiebel (DOM1), die übrigen Achsen sind angenommen"""
    ein = lambda w, s, y0, y1, b=.80: kreuzfenster(g, w, s, y0, y1, y1 - .72, b, n=1, kiel=False, putz=False, rand=.16)
    w = L['HW']
    g.rect(w, 0, w.L, UK, 17.55, 0, P, **PK)
    w = L['WP']
    g.rect(w, 0, w.L, UK, 17.60, 0, P, **PK)
    # Treppenhaus
    w = L['WT']
    O = [ein(w, 7.58, y0, y1, .96) for y0, y1 in ((5.16, 7.18), (9.52, 11.60))] + [ein(w, 2.40, y0, y1, .96) for y0, y1 in ((2.60, 4.60), (7.10, 9.10), (11.60, 13.60))]
    o = flachop(7.58, .96, 14.16, 15.72, 'seg', rise=.48)
    O.append(licht(g, w, o, 0))
    if not lmlib.FLACH:
        g.sweep(S, [(o.a, 14.16)] + o.contour(w.ds)[1:-1] + [(o.b, 14.16)], [(.20, 0), (.20, .025), (.05, .025), (.05, 0)], w=w, plane='v', caps=True, **SK)
        sohlbank(g, w, o.a - .14, o.b + .14, 14.16)
        g.box(w, w.L - .62, w.L + .02, 15.72, 16.52, -.05, .02, S, faces='flrtb', **SK)
    for y0, y1 in ((8.55, 10.32), (4.72, 5.72)):
        O.append(schraegfenster(g, w, 5.05, 1.40, y0, .55, y1, .78))
    g.panel(w, 0, w.L, UK, 17.55, O, 0, P, **PK)
    # Südwand mit Krüppelwalm
    w = L['WS']
    O = [ein(w, s, y0, y1) for s in (2.30, 5.36, 8.42) for y0, y1 in ((5.50, 7.26), (9.55, 11.50), (13.80, 15.70))]
    V = [(0, 17.38), (-17.66 - 2.15 - WX, 21.26), (-17.66 + 2.12 - WX, 21.26), (w.L, 17.95)]
    giebelwand(g, w, V, UK, O, 0, P, **PK)
    for a, b in ((V[0], V[1]), (V[2], V[3])):                                                   # Ortgang
        g.sweep('TurmBraun', [a, b], [(.04, -.02), (.04, .30), (-.02, .30), (-.02, -.02)], w=w, plane='v', caps=True, smooth=False, ash=0, age=.35)
    g.sweep(K, [(V[1][0] - .15, 0), (V[2][0] + .15, 0)], [(0, 20.78), (.30, 20.82), (.42, 20.84), (.44, 20.96), (.34, 20.96)], w=w, smooth=False, caps=True, **KK)
    if not lmlib.GROB:
        for n in ('HW', 'WP', 'WT', 'WS'):
            v = L[n]
            g.box(v, 0, v.L, UK, .55, 0, .05, S, faces='ftlr', **DU)
    # Westwand mit Staffelgiebel
    w = L['WE']
    O = [ein(w, s, y0, y1) for s in (2.6, 5.5, 8.6, 11.4) for y0, y1 in ((3.0, 4.8), (6.9, 8.9), (11.0, 13.0), (14.8, 16.4))] + [ein(w, 7.03, 18.6, 20.4)]
    staffeln(g, w, 7.03, [(.84, 25.30), (1.80, 24.15), (2.80, 23.00), (3.80, 21.90), (4.80, 20.80), (5.80, 19.70), (7.03, 18.30)], O, 17.2)
    fallrohr(g, w, .14, -.2, 17.2)
    u = Wand([w.xz(w.L, 0), w.xz(w.L, -.40)])
    g.rect(u, 0, .40, 17.3, 18.3, 0, P, **PK)
    # Traufe des Treppenhauses
    g.sweep(S, [(-12.97, WZ2), (HX, WZ2), (HX, C1[1] + .3)], [(0, 17.10), (.06, 17.14), (.10, 17.26), (.24, 17.36), (.24, 17.44), (0, 17.50)], smooth=False, caps=True, **SK)


def schraegfenster(g, w, c, b, y0, dy0, y1, dy1, t=.22):
    """Treppenfenster mit ansteigender Bank (y0, um dy0 höher rechts) und ansteigendem Sturz (y1, dy1); liefert den rechteckigen Wandausschnitt"""
    a, e = c - b / 2, c + b / 2
    o = flachop(c, b, y0, y1 + dy1)
    if lmlib.FLACH:
        g.fenster(w, o, .1, 0, None, S, GL, 1, 1, .04, .06, H, **SK)
        return o
    p = lambda s, y, d: punkt(w, s, y, d)
    n = w.at(np.array([c]))[1][0]
    vor = (float(n[0]), 0, float(n[1]))
    g.poly(P, [p(a, y1, 0), p(e, y1 + dy1, 0), p(a, y1 + dy1, 0)], n=vor, **PK)
    g.poly(P, [p(a, y0, 0), p(e, y0, 0), p(e, y0 + dy0, 0)], n=vor, **PK)
    U = [(a, y0), (a, y1), (e, y1 + dy1), (e, y0 + dy0)]
    g.sweep(S, U, [(.17, 0), (.17, .025), (0, .025), (0, -t)], w=w, plane='v', closed=True, smooth=False, **SK)
    g.rect(w, a, e, y0, y1 + dy1, -t, GL, **ZK)
    g.sweep(H, U, [(0, -t), (0, -t + .05), (-.07, -t + .05), (-.07, -t)], w=w, plane='v', closed=True, smooth=False, **ZK)
    g.box(w, c - .035, c + .035, y0 + dy0 * .5, y1 + dy1 * .5, -t, -t + .045, H, faces='flr', **ZK)
    return o


@nah
def fachwerk(g, w, n):
    """Ständer, Riegel und Andreaskreuze, dazwischen kleine Fenster"""
    k = dict(ash=0, age=.4)
    M = 'TurmBraun'
    b = lambda a, e, u, v: g.box(w, a, e, u, v, 0, .045, M, faces='flrtb', **k)
    b(0, w.L, 14.58, 14.76)
    b(0, w.L, 16.14, 16.32)
    Fe = {'H': (2.02, 5.45), 'C': (1.85,)}.get(n, ())
    xs = [0.0]
    for c in Fe:
        xs += [c - .72, c + .72]
    xs.append(w.L)
    for i, (a, e) in enumerate(zip(xs[:-1], xs[1:])):
        if i % 2:                                                                               # zwei Fensterflügel
            for q in (-1, 1):
                c = (a + e) / 2 + q * .34
                o = Op(c, .56, 14.84, 16.08)
                g.box(w, o.a, o.b, o.y0, o.y1, 0, .03, GL, faces='f', **ZK)
                g.sweep(H, [(o.a, o.y0), (o.a, o.y1), (o.b, o.y1), (o.b, o.y0)], [(.0, .03), (.0, .06), (-.05, .06), (-.05, .03)], w=w, plane='v', closed=True, **ZK)
        elif e - a > .6:
            m = max(1, round((e - a) / 1.15))
            for j in range(m):
                u, v = a + (e - a) * j / m, a + (e - a) * (j + 1) / m
                for (p, q_), (r, s) in (((u + .06, 14.76), (v - .06, 16.14)), ((u + .06, 16.14), (v - .06, 14.76))):
                    t = np.array([r - p, s - q_])
                    l = np.linalg.norm(t)
                    x = np.array([-t[1], t[0]]) / l * .055
                    V = [(p - x[0], q_ - x[1]), (p + x[0], q_ + x[1]), (r + x[0], s + x[1]), (r - x[0], s - x[1])]
                    platte(g, w, V, 0, .035 if s > q_ else .040, M, **k)
                b(u - .06, u + .06, 14.76, 16.14)
    for x in xs:
        b(max(0, x - .08), min(w.L, x + .08), 14.76, 16.14)


# ---------------------------------------------------------------- Dächer
def rahmenpunkt(s, d):
    """Punkt neben dem Ostrisalit: s entlang der Südseite ab J, d nach außen"""
    return (J[0] + s * FX[0] + d * FZ[0], J[1] + s * FX[1] + d * FZ[1])


def dachkoerper():
    """Baukörper des Dachs: Kopfbau und Südflügel aus Firstpunkten der Fotos a, c, d, e und DOM1, Westbau nach DOM1 (Rest im Median 0,06 m)"""
    v = lambda p, n, d: (p[0] + d * n[0], p[1] + d * n[1])
    pn = dachebene((A[0], Z0 - .36), (TE, Z0 - .36), TR, 54.4)
    ps = dachebene(v(D, FZ, .36), v(J1, FZ, .36), TR, 61.3)
    f = np.subtract(A, B) / math.dist(A, B)
    n = np.array([-f[1], f[0]])
    n = n if n[0] > 0 else -n
    first = (13.235, -.825)                                                                     # Firstmitte des Kopfbaus
    quer = lambda n_, m: (-m * n_[0], -m * n_[1], 26.56 + m * (n_[0] * first[0] + n_[1] * first[1]))
    pf, pb = quer(n, math.tan(math.radians(54.5))), quer(-n, math.tan(math.radians(48)))
    r1 = (1.143, .726, 13.289)
    c = np.subtract(C2, C1) / math.dist(C1, C2)
    ca = (C1[0] - .16 * c[1], C1[1] + .16 * c[0])
    r2 = dachebene(ca, (ca[0] + c[0], ca[1] + c[1]), 16.30, 49.6)
    q0 = v(B, n, -.30)
    e = lambda s, d: (E[0] + s * FZ[0] + d * FX[0], E[1] + s * FZ[1] + d * FX[1])
    pg = dachebene(e(-.02, 6), e(-.02, .2), 16.30, 53.0)
    pl = dachebene((HX, C1[1] + .16), (C1[0] + 5, C1[1] + .16), 16.30, 44.9)
    cb = (C2[0] - .16 * c[1], C2[1] + .16 * c[0])
    kopf = [ca, cb, v(J1, FZ, .3), q0, (16.60, Z0 - .36), (ca[0], Z0 - .36)]
    fluegel = [e(-.02, .03), e(9.42, .03), e(9.42, 8.75), e(-.02, 8.75)]
    lang = [(HX - 6, C1[1] + .16), (11.5, C1[1] + .16), (11.5, Z0 - .36), (HX - 6, Z0 - .36)]
    # Westbau: First von Nord nach Süd, Querfirst zum Westgiebel, Krüppelwalm im Süden; hinter dem Turm ein zweites, niedrigeres Dach
    we, ww, wk = (-1.28, 0.0, 24.0 - 1.28 * 17.66), (1.26, 0.0, 24.0 + 1.26 * 17.66), (0.0, -1.15, 24.93)
    west = [(WX + .3, ZW + .3), (-12.0, ZW + .3), (-12.0, WZ + .30), (WX + .3, WZ + .30)]
    qn, qs = (0.0, .92, 24.04 + .92 * 3.39), (0.0, -.95, 24.04 - .95 * 3.39)
    quer_w = [(WX + .3, ZW + .3), (-17.66, ZW + .3), (-17.66, WZ + .30), (WX + .3, WZ + .30)]
    he, hw, hs = (-.86, 0.0, 17.40 - .86 * 3.77), (.89, 0.0, 21.5 + .89 * 8.57), (0.0, -.87, 17.40 + .87 * 5.22)
    x = -13.10
    hinten = [(x, -5.10), (HX + .34, -5.10), (HX + .34, WZ2 + .34), (x, WZ2 + .34)]
    # Querdächer hinter den Eckgiebeln
    x0, x1 = R0 + 3.47 - 3.3, R0 + 3.47 + 3.3
    nr = [(x0, -10.60), (x1, -10.60), (x1, -2.5), (x0, -2.5)]
    kr = [dachebene((x1, -2.5), (x1, -10.6), 15.25, 59), dachebene((x0, -10.6), (x0, -2.5), 15.25, 59)]
    p = rahmenpunkt
    sr = [p(.28, -.36), p(6.88, -.36), p(6.88, -8), p(.28, -8)]
    ks = [dachebene(p(6.88, -.36), p(6.88, -8), 15.25, 59), dachebene(p(.28, -8), p(.28, -.36), 15.25, 59)]
    return [(T, lang, [pn, pl]), (T, fluegel, [ps, pg]), (T, west, [we, ww, wk]), (T, quer_w, [qn, qs]), (T, hinten, [he, hw, hs]), (T, kopf, [pn, ps, pf, pb, r1, r2]), (T, nr, kr), (T, sr, ks)]


def daecher(g, L):
    dachwerk(g, dachkoerper(), frei=[quadrat(TX, TZ, TH - .02)], grat=T, r=.10, **TK)
    traufe(g, [(R0 - .02, Z0), (TE, Z0)])
    traufe(g, [D, (J1[0], J1[1])])
    E_ = (E[0] - .03 * FX[0] * -1, E[1] - .03 * FX[1] * -1)
    g.sweep(K, [(HX, C1[1]), C1, C2, E_], [(-.34, 16.20), (.10, 16.22), (.26, 16.26), (.28, 16.38), (.16, 16.38), (.02, 16.38)], smooth=False, caps=True, **KK)
    g.sweep(K, [(-12.97, WZ2), (HX, WZ2), (HX, C1[1] + .3)], [(.24, 17.34), (.42, 17.36), (.44, 17.48), (.34, 17.47), (.14, 17.47)], smooth=False, caps=True, **KK)
    dachfenster(g)
    # Gauben: Hauben mit Spitze, dazwischen Schleppgauben
    w, m = L['N'], math.tan(math.radians(53))
    for s in (3.95, 11.95):
        haube(g, w, s, m)
    for s, b in ((2.72, .98), (5.24, 1.10), (8.35, 2.0), (10.72, .98), (13.24, 1.10), (15.50, 1.75)):
        schlepp(g, w, s, b, m)
    w, m = L['S'], math.tan(math.radians(61.5))
    for s in (2.22, 6.30):
        haube(g, w, s, m)
    for w, y, n in ((L['N'], 15.35, 34), (L['S'], 15.35, 18)):                                  # Schneefang
        if lmlib.GROB:
            break
        gr, g.grp = g.grp, 'nah'
        m = math.tan(math.radians(53 if n == 34 else 61.5))
        d = lambda h: .36 - (h - TR) / m
        for h in (14.92, 15.02):
            g.tube(EI, [punkt(w, .3, h, d(h) + .10), punkt(w, w.L - .3, h, d(h) + .10)], .012, 4, **ZK)
        for i in range(n):
            s = .3 + (w.L - .6) * i / (n - 1)
            g.tube(EI, [punkt(w, s, 14.80, d(14.80)), punkt(w, s, 15.04, d(15.04) + .10)], .010, 4, **ZK)
        g.grp = gr


@nah
def dachfenster(g):
    """liegende Dachfenster (Fotos a, c, d, e)"""
    F = dachkoerper()
    for x, z, k, m in ((11.55, 6.39, 1, 0), (14.81, 4.01, 1, 0), (-1.56, -6.73, 0, 0), (14.35, -9.35, 6, 0), (-1.44, -3.31, 0, 1), (5.77, -3.01, 0, 1)):
        a, b, c = F[k][2][m]
        l = math.hypot(a, b)
        auf = np.array([a / l, l, b / l]) / math.hypot(1, l)                                     # Falllinie aufwärts
        n = np.array([-a, 1, -b]) / math.sqrt(1 + a * a + b * b)
        q = np.cross(auf, n)
        o = np.array([x, a * x + b * z + c, z])
        E4 = [o + s * q * .36 + t * auf * .50 for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        I4 = [o + s * q * .29 + t * auf * .42 + n * .09 for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        O4 = [p + n * .09 for p in E4]
        for i in range(4):
            j = (i + 1) % 4
            v = np.cross(O4[j] - O4[i], n)
            v = v if v @ (O4[i] - o) > 0 else -v
            g.poly(H, [tuple(E4[i] - n * .05), tuple(E4[j] - n * .05), tuple(O4[j]), tuple(O4[i])], n=tuple(v / np.linalg.norm(v)), **ZK)
            g.poly(H, [tuple(O4[i]), tuple(O4[j]), tuple(I4[j]), tuple(I4[i])], n=tuple(n), **ZK)
        g.poly(GL, [tuple(p) for p in I4], n=tuple(n), **ZK)


def haube(g, w, s, m):
    """fünfseitige Blechgaube mit Fenstern und geschweifter Haube"""
    d0 = -.02
    Q = [(s - .78, d0 - 1.3), (s - .78, d0 - .42), (s - .42, d0), (s + .42, d0), (s + .78, d0 - .42), (s + .78, d0 - 1.3)]
    pf = [w.xz(*q) for q in Q]
    for i, v in enumerate(seiten_offen(pf)):
        O = []
        if i in (1, 2, 3):
            O = [licht(g, v, flachop(v.L / 2, v.L - (.20 if i == 2 else .16), 15.42, 16.55), 0, .10, 0, 1, 1, K, KK)]
            feinteilung(g, v, Op(v.L / 2, v.L - .2, 16.22, 16.55), -.07, 3 if i == 2 else 2, 2)
        g.panel(v, 0, v.L, 14.35, 16.72, O, 0, K, **KK)
    g.sweep(K, pf, [(0, 15.24), (.07, 15.28), (.07, 15.36), (0, 15.40)], smooth=False, **KK)
    g.sweep(K, pf, [(0, 16.60), (.10, 16.66), (.16, 16.74), (.16, 16.82), (-.10, 16.86)], smooth=False, **KK)
    c = w.xz(s, d0 - .72)
    pr = [(.92, 16.80), (.93, 16.92), (.84, 17.14), (.66, 17.38), (.42, 17.60), (.22, 17.80), (.11, 18.06), (.05, 18.5), (.012, 19.12)]
    if lmlib.GROB:
        fernprofil(g, K, c, [(.92, 16.8), (.70, 17.35), (.18, 17.85), (0, 19.0)], 6, **KK)
        return
    g.lathe(K, c, pr, 14, **KK)


def seiten_offen(P):
    return [Wand([a, b]) for a, b in zip(P[:-1], P[1:])]


def schlepp(g, w, s, b, m):
    """Schleppgaube mit Ziegeldach"""
    d0, y1, n = -.22, 16.52, math.tan(math.radians(24))
    dach = lambda y: .36 - (y - TR) / m                                                          # Lage der Dachfläche in Höhe y
    v = Wand([w.xz(s - b / 2, d0), w.xz(s + b / 2, d0)])
    k = max(1, round(b / .95))
    O = [licht(g, v, flachop(b * (i + .5) / k, b / k - .18, 15.40, 16.40), 0, .10, 0, 1, 1, K, KK) for i in range(k)]
    g.panel(v, 0, b, 14.9, y1, O, 0, K, **KK)
    # Tiefe, in der das flache Gaubendach das Hauptdach trifft
    t = (y1 - TR - m * (.36 - d0)) / (m - n)
    P_ = lambda x, y, d: punkt(w, x, y, d)
    o = .12
    g.dach(T, [P_(s - b / 2 - o, y1 - n * .16 + .10, d0 + .16), P_(s + b / 2 + o, y1 - n * .16 + .10, d0 + .16), P_(s + b / 2 + o, y1 + n * (t + .1) + .10, d0 - t - .1), P_(s - b / 2 - o, y1 + n * (t + .1) + .10, d0 - t - .1)], **TK)
    g.box(w, s - b / 2 - o, s + b / 2 + o, y1 - n * .16 - .02, y1 - n * .16 + .10, d0 + .02, d0 + .16, K, faces='fb', **KK)
    for q in (-1, 1):
        x = s + q * b / 2
        yb = TR + m * (.36 - d0)
        V = [P_(x, yb - .05, d0), P_(x, y1 + .08, d0), P_(x, y1 + n * t + .08, d0 - t)]
        g_poly(g, T, V, np.subtract(w.xz(1, 0), w.xz(0, 0)) * q, **TK)
        x += q * o
        V = [P_(x, y1 - n * .16 - .02, d0 + .16), P_(x, y1 - n * .16 + .10, d0 + .16), P_(x, y1 + n * t + .10, d0 - t), P_(x, y1 + n * t - .02, d0 - t)]
        g_poly(g, K, V, np.subtract(w.xz(1, 0), w.xz(0, 0)) * q, **KK)


# ---------------------------------------------------------------- Zusammenbau
def kollision(g):
    g.kol([E, D, J1, J, B, A, (R0, A[1]), (R0, Z0), (C1[0], Z0), C1, C2], UK, 15.5)
    g.kol([(HX, C1[1]), C1, (C1[0], Z0), (HX, Z0)], UK, 16.3)
    g.kol([(WX, WZ), (-12.97, WZ), (-12.97, WZ2), (HX, WZ2), (HX, ZW), (WX, ZW)], UK, 18.0)
    g.kol(quadrat(TX, TZ, TH), UK, 30.0)
    g.kol(quadrat(TX, TZ, 2.5), 30.0, 34.0)
    g.kol(okt(1.7), 34.0, 43.0)


def steinfarbe(Q, N):
    """Werkstein: nach oben an den Giebeln und unter Vorsprüngen dunkler, am Straßensockel vergraut"""
    a = .07 * np.sin(Q[:, 0] * 1.3 + Q[:, 1] * .9) * np.sin(Q[:, 2] * 1.1 - Q[:, 1] * .7)
    return a + .13 * np.clip((Q[:, 1] - 17) / 6, 0, 1) + .14 * np.clip((.6 - Q[:, 1]) / 1.4, 0, 1)


def putzfarbe(Q, N):
    return .08 * np.sin(Q[:, 0] * .5 + Q[:, 1] * .4) * np.sin(Q[:, 2] * .55 - Q[:, 1] * .35) + .06 * np.clip((Q[:, 1] - 12.5) / 2, 0, 1) * (Q[:, 1] < 14.5)


def bau():
    g = Bau()
    L = waende_()
    sockel(g)
    langfront(g, L)
    suedfront(g, L)
    risalit(g, L['NR'], 3.47, 15.90, 15.70)
    fallrohr(g, L['NR'], .16, -.2, 14.5)
    risalit(g, L['SR'], 3.60, 15.90, 15.90)
    schauseite(g, L['F'])
    westbau(g, L['W'])
    turmschaft(g)
    galerie(g, None)
    turmhelm(g)
    staffelgiebel(g, L['GW'])
    hof(g, L)
    daecher(g, L)
    farbbild(g, S, steinfarbe)
    farbbild(g, P, putzfarbe)
    if not lmlib.GROB:
        kollision(g)
    return g


def umriss():
    """Umrissstufe ab 600 m: geschlossene Körper, Fenster als Felder"""
    g = Bau()
    L = waende_()
    p, s_, d_ = dict(ash=0, age=.30), dict(ash=0, age=.40), dict(ash=0, age=.66)
    hoch = dict(F=14.8, NR=15.0, N1=14.8, N=TR, SR=15.0, S1=14.8, S=TR, GW=15, C3=16.4, C=16.4, H=16.4, W=18.0, WE=17.5, WS=19.4, WP=17.6, WT=17.6, HW=17.6)
    for n, w in L.items():
        strasse = n in ('F', 'NR', 'N', 'SR', 'S', 'W')
        if strasse:
            g.rect(w, 0, w.L, UK, EG, .03, S, **s_)
        g.rect(w, 0, w.L, EG if strasse else UK, hoch[n], 0, P, **p)
        X = dict(F=(2.5, 7.2, 11.91), N=(2.28, 6.33, 10.43, 14.6), S=(2.4, 6.62), H=(2.4, 5.9), W=(3.1, 7.3)).get(n, ())
        for x in X:
            for y0, y1, b in ((2.4, 4.6, .95), (6.6, 9.0, 1.0), (10.8, 12.9, 1.2)):
                if n == 'W' and y0 > 10:
                    continue
                g.rect(w, x - b, x + b, y0, y1, .06, GL, **ZK)
    w = L['W']
    g.rect(w, 5.4 - 2.7, 5.4 + 2.7, 10.8, 15.2, .06, GL, **ZK)
    g.box(w, 5.4 - 4.0, 5.4 + 4.0, 9.9, 10.7, 0, .9, S, faces='flrtb', **d_)
    def giebel(w, V, y0, mat=S, k=s_):
        for v, U in ((w, V), (Wand([w.xz(w.L, -.4), w.xz(0, -.4)]), [(w.L - s, y) for s, y in reversed(V)])):
            giebelwand(g, v, U, y0, (), .02, mat, **k)
    giebel(w, [(.4, 18.6), (2.2, 21.2), (4.1, 23.0), (4.3, 25.0), (5.4, 27.6), (6.5, 25.0), (6.7, 23.0), (8.6, 21.2), (10.4, 18.6)], 17.4)
    giebel(L['F'], [(0, 15.7), (1.05, 18.0), (2.05, 19.2), (2.5, 21.0), (2.95, 19.2), (3.9, 18.1), (4.8, 19.2), (5.9, 20.4), (6.2, 22.8), (7.2, 25.2), (8.2, 22.8), (8.5, 20.4), (9.6, 19.2), (10.5, 18.1), (11.45, 19.2), (11.9, 21.0), (12.35, 19.2), (13.35, 18.0), (14.4, 15.7)], 14.7)
    for n, m in (('NR', 3.47), ('SR', 3.6)):
        w = L[n]
        giebel(w, [(0, 15.8), (1.7, 17.9), (2.4, 20.2), (2.7, 21.2), (m, 22.8), (m + .8, 21.2), (m + 1.1, 20.2), (m + 1.75, 17.9), (w.L, 15.8)], 14.9)
        Q = [w.xz(m - 1.73, 0), w.xz(m - 1.05, .95), w.xz(m + 1.05, .95), w.xz(m + 1.73, 0)]
        for i, v in enumerate(seiten_offen(Q)):
            g.rect(v, 0, v.L, 5.4, 14.3, 0, S, **s_)
            for y0, y1 in ((6.6, 9.0), (10.9, 13.2)):
                g.rect(v, v.L * .2, v.L * .8, y0, y1, .03, GL, **ZK)
        U = [w.xz(m - 1.0, .02), w.xz(m - .9, .1), w.xz(m + .9, .1), w.xz(m + 1.0, .02)]
        for i in range(3):
            g_fuge(g, K, [(Q[i][0], 14.3, Q[i][1]), (Q[i + 1][0], 14.3, Q[i + 1][1]), (U[i + 1][0], 17.4, U[i + 1][1]), (U[i][0], 17.4, U[i][1])], w, **KK)
    giebel(L['GW'], [(0, 16.5), (1.2, 18.6), (2.9, 21.6), (3.66, 25.5), (5.34, 25.5), (6.1, 21.6), (7.8, 18.6), (9.06, 16.5)], 14.8, P, p)
    dachwerk(g, dachkoerper(), frei=[quadrat(TX, TZ, TH - .02)], ash=0, age=.36)
    for q in (3.95, 11.95):
        g.box(L['N'], q - .8, q + .8, 14.8, 17.2, -1.8, 0, K, faces='flrt', **KK)
    for q in (2.22, 6.3):
        g.box(L['S'], q - .8, q + .8, 14.8, 17.2, -1.5, 0, K, faces='flrt', **KK)
    for w in seiten(quadrat(TX, TZ, TH)):
        g.rect(w, 0, w.L, UK, 28.8, 0, P, **p)
        g.scheibe(w, 2.85, 27.35, [(1.25, .04), (0, .041)], 10, 'Zifferblatt', **ZK)
    g.box(Wand([(TE, TN), (TW, TN)]), .0, 5.7, UK, 6.4, 0, .4, S, faces='flrt', **d_)
    g.sweep(S, quadrat(TX, TZ, TH), [(0, 28.6), (.40, 29.9), (.36, 31.0), (-.4, 31.0)], closed=True, **d_)
    for w in seiten(quadrat(TX, TZ, 2.5)):
        g.rect(w, 0, w.L, 30.5, 33.3, 0, S, **s_)
        g.rect(w, .7, w.L - .7, 30.9, 32.4, .03, GL, **ZK)
    for qx, qz in ((1, 1), (1, -1), (-1, -1), (-1, 1)):
        fernprofil(g, S, (TX + qx * 2.7, TZ + qz * 2.7), [(.62, 30.5), (.62, 33.8)], 4, **s_)
        fernprofil(g, K, (TX + qx * 2.7, TZ + qz * 2.7), [(.74, 33.8), (.22, 34.9), (.2, 35.6), (0, 36.6)], 4, **KK)
    q0, q1 = quadrat(TX, TZ, 2.8), quadrat(TX, TZ, 1.55)
    for i in range(4):
        j = (i + 1) % 4
        g.dach(T, [(q0[i][0], 33.3, q0[i][1]), (q0[j][0], 33.3, q0[j][1]), (q1[j][0], 36.45, q1[j][1]), (q1[i][0], 36.45, q1[i][1])], ash=0, age=.36)
    fernprofil(g, K, (TX, TZ), [(1.75, 34.9), (1.75, 37.2)], 8, **KK)
    fernprofil(g, 'LadenBraun', (TX, TZ), [(1.60, 37.2), (1.60, 38.7)], 8, **KK)
    fernprofil(g, K, (TX, TZ), [(1.95, 38.7), (1.65, 39.2), (1.90, 40.4), (1.15, 42.0), (.85, 43.1), (1.2, 43.6), (.62, 43.9), (.62, 45.6), (.84, 45.8), (.6, 46.7), (.14, 47.3), (.08, 50.0)], 8, **KK)
    kugel(g, (TX, TZ), 50.38, .40, 'Gold')
    return g
