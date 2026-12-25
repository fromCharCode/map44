"""Rathaus Plauen, Dresden, Nöthnitzer Straße 2 (1893 bis 1894): zwei Flügel an der Straßenecke, dazwischen übereck der Rathausturm mit Uhrengiebel und Dachreiter,
Schaugiebel mit Portalbau an der Nöthnitzer Straße, Eckerker mit Spitzhelm, zwei Zwerchgiebel mit gemeinsamer Eckkartusche an der Chemnitzer Straße.

Rahmen: x läuft nach Osten entlang der Nöthnitzer Straße, -z zur Straße (Norden), y über 29,11. Lage und Höhen aus sieben gemeinsam gelösten Fotokameras (±0,05 bis 0,25 m),
Dächer gegen DOM1. LoD2 (DESNATPU1000GfPZ) liegt an der Chemnitzer Straße 0,5 bis 0,9 m zu weit innen und an den Spitzen zu hoch.
Nicht belegt: Hofseite samt Hofvorbau, Erdgeschoss der Südseite neben dem Giebel, Rückseite des Turms. Standbild, Kartuschen, Friese und Inschrifttafeln nur als Andeutung.
"""
from kirchenlib import *
from blasewitz import absatz, block, fuge
from briesnitz import gewaende
from loschwitz import platte, ranke, spirale, weich_
import cotta
from cotta import (Bau, balkon, blueten, bogenreihe, fallrohr, feinteilung, flachop, g_fuge, g_poly, gesims, gitter, glatt, laubwerk, licht, nah, ohren, rahmen, ruecken, saum, seiten_offen,
                   sohlbank, spiegelzug, steine, uhrblatt, versetzt, wappen)

INFO = {"file": "plauenrh.glb", "x": -1650.681, "z": 2353.758, "y": 29.11, "yaw": -20.45, "teilhoehe": 28.0, "zelle": 80.0, "boden": -.1, "glied": .10,
        "notes": "Rathaus Plauen: Eckturm mit Uhrengiebel und Dachreiter, Schaugiebel mit Portalbau, Eckerker mit Spitzhelm, zwei Zwerchgiebel"}
P, S, T, K, GL, H, EI = cotta.P, cotta.S, cotta.T, cotta.K, cotta.GL, cotta.H, cotta.EI       # die Bauteile von Cotta schreiben in diese Schlüssel, bau() benennt sie am Ende um
BR, KG = 'BruchPlauen', 'Gruenspan'
NAMEN = {P: 'PutzPlauen', S: 'SandPlauen', T: 'BiberPlauen', K: 'BlechPlauen', H: 'RahmenPlauen'}
SK, QK, DU, ZK, PK, TK, KK, XU = cotta.SK, cotta.QK, cotta.DU, cotta.ZK, cotta.PK, cotta.TK, cotta.KK, cotta.XU
EK = dict(ash=1.0, age=.40)                                         # Quaderwerk des Erdgeschosses
UK, UH = -1.0, -1.9                                                 # Unterkante an den Straßen und im tieferen Hof
XE, JX, ZA, ZR = 15.70, -7.88, -10.20, 3.90                         # Flügel an der Nöthnitzer Straße
XG, HG = 5.05, 5.05                                                 # Mitte und halbe Breite des Schaugiebels
TU, TN, TH, TT = (.803, -.596), (-.596, -.803), 3.80, 6.90          # Turm: Richtung nach links, Normale nach außen, halbe Breite, Tiefe
TM = (-11.50, -8.70)
BO, BD, BN = (-14.5, -4.4), (-.2524, .9676), (-.9676, -.2524)       # Flügel an der Chemnitzer Straße
SD, SN = (.966, .258), (-.258, .966)
OM, ON, OT = (16.72, -10.58), (.751, -.66), (-.66, -.751)           # Eckerker: Mitte der Front, Normale, Richtung nach rechts
EB = 1.645
EV = .18                                                            # der Helm sitzt etwas neben der Mitte des Erkers
EA = (OM[0] - 1.90 * ON[0] + EV * OT[0], OM[1] - 1.90 * ON[1] + EV * OT[1])
GU, TR = 6.29, 16.0                                                 # Oberkante Gurt, Traufe


def tp(u, n):
    """Grundrisspunkt am Turm: u nach links, n nach innen"""
    return TM[0] + u * TU[0] - n * TN[0], TM[1] + u * TU[1] - n * TN[1]


def bp(s, d):
    return BO[0] + s * BD[0] + d * BN[0], BO[1] + s * BD[1] + d * BN[1]


CE = bp(12.85, 0)


def sp(s, d):
    return CE[0] + s * SD[0] + d * SN[0], CE[1] + s * SD[1] + d * SN[1]


def ep(t, d):
    return OM[0] + t * OT[0] + d * ON[0], OM[1] + t * OT[1] + d * ON[1]


TQ = [tp(TH, 0), tp(-TH, 0), tp(-TH, TT), tp(TH, TT)]
B0 = bp(-1.504, 0)
CW, CS = bp(11.95, 0), sp(.90, 0)
PV = [(-5.35, 11.0), (-2.15, 12.07), (-1.10, 8.15), (-4.65, 7.45)]  # Treppenpavillon
TA = tp(0, 3.45)                                                    # Achse des Dachreiters
MO = 6.55                                                           # Mitte des Ostgiebels


def waende_():
    return dict(NA=Wand([(XE, ZA), (JX, ZA)]), OA=Wand([(XE, ZR), (XE, ZA)]), HA=Wand([(-3.33, ZR), (XE, ZR)]), WB=Wand([B0, CE]), SB=Wand([CE, sp(6.65, 0)]), SE=Wand([sp(6.65, 0), sp(6.65, -1.0)]),
                SR=Wand([sp(6.65, -1.0), sp(12.75, -1.0)]), HB=Wand([(-4.28, 7.6), (-3.33, ZR)]), VW=Wand([(1.6, ZR), (1.6, 7.15)]), VS=Wand([(1.6, 7.15), (8.2, 7.15)]), VE=Wand([(8.2, 7.15), (8.2, ZR)]),
                TF=Wand([TQ[0], TQ[1]]), TS=Wand([TQ[1], TQ[2]]), TR=Wand([TQ[2], TQ[3]]), TN=Wand([TQ[3], TQ[0]]))


nx = lambda x: XE - x                                                # Laufmaß auf der Nordwand
bs = lambda s: s + 1.504                                             # Laufmaß auf der Westwand


# ---------------------------------------------------------------- Fenster
def steinfenster(g, w, s, br, y0, y1, n=1, riegel=(), d=.03, rand=.24, pf=.16, sturz=.26, fuss=.20, ohr=True, k=SK, rows=1, bank=False):
    """Fenster in Werksteinplatte: n Lichter nebeneinander, durch steinerne Riegel [(y unten, y oben)] geteilt; liefert den Ausschnitt der Putzwand"""
    b = (br - (n - 1) * pf) / n
    Y = [y0] + [q for r in riegel for q in r] + [y1]
    La = []
    for i in range(n):
        x = s - br / 2 + b / 2 + i * (b + pf)
        for j, (u, v) in enumerate(zip(Y[::2], Y[1::2])):
            La.append(licht(g, w, flachop(x, b - .08, u + .04, v - .04), d, .24, .04, 2 if b > .75 else 1, 2 if v - u > 1.3 else rows, k=k))
    a, e = s - br / 2 - rand, s + br / 2 + rand
    rahmen(g, w, a, e, y0 - fuss, y1 + sturz, La, d, k)
    if ohr:
        ohren(g, w, a, e, y0 - fuss, y1 + sturz, d, k)
    if bank:
        sohlbank(g, w, s - br / 2 - .20, s + br / 2 + .20, y0 - .02)
    return flachop(s, br + 2 * rand - .06, y0 - fuss + .03, y1 + sturz - .03)


def giebelchen(g, w, s, half, y0, y1, zier=False, k=SK):
    """Dreiecksgiebel als Fensterverdachung: y0 = Unterkante des Gesimses, y1 = Spitze"""
    if lmlib.FLACH:
        return
    b = half - .16
    giebelwand(g, w, [(s - b, y0 + .16), (s, y1 - .14), (s + b, y0 + .16)], y0 + .14, (), .05, S, **k)
    gesims(g, [(s - half + .20, 0), (s + half - .20, 0)], y0 + .17, .20, .17, w=w, k=k)
    m = (y1 - y0 - .10) / half
    V = [(s - half, y0 + .10), (s, y0 + .10 + m * half), (s + half, y0 + .10)]
    g.sweep(S, V, [(.10, .0), (.10, .21), (.03, .23), (-.02, .13), (-.08, .10), (-.09, .04)], w=w, plane='v', caps=True, smooth=False, **DU)
    if zier and not lmlib.GROB:
        c = w.xz(s, .10)
        g.lathe(S, c, [(0, y0 + .30), (.16, y0 + .36), (.20, y0 + .62), (.13, y0 + .86), (0, y0 + .92)], 8, **DU)
        laubwerk(g, w, lambda a, y: .24 < abs(a - s) < half - .45 - (y - y0) * .9 and y > y0 + .24, s - half, s + half, y0 + .2, y1 - .3, .05, .16, .17, 7, DU, .05)


def rauten(g, w, o, d, teil, steil, r):
    """schräg gekreuzte Stäbe in der Öffnung o, d = Tiefe, teil = Abstand am Fuß, steil = seitlicher Versatz je Meter Höhe"""
    n, h = int(o.w / teil), o.top - o.y0
    gr, g.grp = g.grp, 'nah'
    m = int(h * steil / teil) + 1
    for q in (-1, 1):
        for i in range(-m, n + m):
            Q = [(o.a + (i + .5) * o.w / n + q * (y - o.y0) * steil, y) for y in np.linspace(o.y0, o.top, 13)]
            Q = [p for p in Q if abs(p[0] - o.c) < o.w / 2 - .02 and p[1] < float(o.hi(p[0])) - .01]
            if len(Q) > 1:
                g.tube(EI, [punkt(w, p[0], p[1], d) for p in (Q[0], Q[-1])], r, 3, **ZK)
    g.grp = gr


def bogenfenster(g, w, s, br, y0, top, weit=.36, k=EK, stab=9, luecke=True):
    """Rundbogenfenster des Erdgeschosses in breiter Fasche mit Hohlkehle und Schutzgitter"""
    o = flachop(s, br, y0, top - br / 2, 'arch', n=14)
    a = gewaende(g, w, o, [(weit, 0), (weit - .04, .05), (weit * .45, .05), (weit * .35, -.02), (.02, -.24), (0, -.28)], mat=S, k=SK, bank=0, bmat=S, bk=SK)
    saum(g, w, o, weit, 0, k)
    g.fenster(w, o, .12, -.28, None, S, GL, 2, 2, .05, .07, H, **SK)
    if not lmlib.GROB:
        rauten(g, w, o, -.19, .27, .72, .011)
    sohlbank(g, w, s - br / 2 - weit, s + br / 2 + weit, y0 - .01, .10)
    return a


def saalbogen(g, w, s, br, y0, top, ye=3.20):
    """große Schalterraumfenster: Rundbogen mit gestufter Archivolte, zwei Pfosten und Riegel aus Stein"""
    yk = max(y0 + .2, top - br / 2)
    o = flachop(s, br, y0, yk, 'arch', n=22)
    a = gewaende(g, w, o, [(.62, 0), (.60, .07), (.42, .07), (.38, .0), (.30, -.03), (.10, -.24), (0, -.28)], mat=S, k=SK, bank=0, bmat=S, bk=SK)
    saum(g, w, o, .62, 0, EK)
    g.fenster(w, o, .14, -.28, None, S, GL, 1, 1, .05, .06, H, **SK)
    if not lmlib.GROB:
        for q in (-1, 1):
            x = s + q * br * .175
            g.box(w, x - .09, x + .09, y0, float(o.hi(x)), -.42, -.24, S, faces='flr', c=.03, **SK)
        h = o.half(ye) if ye > yk else br / 2
        g.box(w, s - h, s + h, ye - .10, ye + .10, -.42, -.22, S, faces='ftb', **SK)
        rauten(g, w, o, -.385, .24, .62, .008)                                                      # Bleiglas als Rautennetz
    sohlbank(g, w, s - br / 2 - .62, s + br / 2 + .62, y0 - .01, .13)
    return a


def keller(g, w, s, d, b=1.20, y0=.40, y1=1.02):
    """Kellerfenster unter Stichbogen im Bruchsteinsockel"""
    o = flachop(s, b, y0, y1, 'seg', rise=.22)
    a = gewaende(g, w, o, [(.20, 0), (.18, .03), (.02, .02), (0, -.20)], mat=S, k=DU, d=d, bank=0, bmat=S, bk=DU)
    g.fenster(w, o, .10, d - .20, None, S, GL, 1, 1, .04, .06, H, **DU)
    gitter(g, w, o, d - .10, 7, (.3, .75))
    return a


@nah
def eckquader(g, w, s, q, y0, y1, h=.52, a=.55, b=.92):
    """Quaderkette an einer Wandkante, q = +1: Steine liegen rechts von s"""
    n = round((y1 - y0) / h)
    for i in range(n):
        u, v = y0 + (y1 - y0) * i / n, y0 + (y1 - y0) * (i + 1) / n
        t = a if i % 2 else b
        l, r = sorted((s, s + q * t))
        g.box(w, l, r, u + .012, v - .012, 0, .035, S, faces='flrtb', ash=0, age=.36 + .10 * ((i * 7) % 5) / 5)


def quaderstreifen(g, w, s0, s1, y0, y1, k=QK):
    """Werksteinfläche hinter der Quaderkette in den Fernstufen"""
    if lmlib.GROB and not lmlib.FLACH:
        g.rect(w, s0, s1, y0, y1, .035, S, **k)


# ---------------------------------------------------------------- Giebelteile
def kugelpfosten(g, c, y, r=.20, k=DU):
    if lmlib.GROB:
        if not lmlib.FLACH:
            fernprofil(g, S, c, [(r, y), (r, y + 2.4 * r), (0, y + 3.2 * r)], 4, **k)
        return
    g.lathe(S, c, [(r * .95, y), (r * .95, y + r * .25), (r * .55, y + r * .45), (r * .40, y + r * .9), (r * .62, y + r * 1.1), (r * .98, y + r * 1.6), (r, y + r * 2.0), (r * .75, y + r * 2.6), (0, y + r * 2.95)], 10, **k)


def pyramide(g, c, y0, y1, b, k=DU):
    """Obeliskaufsatz auf der Giebelspitze"""
    q = lambda a: quadrat(c[0], c[1], a)
    h = y1 - y0
    if lmlib.GROB:
        fernprofil(g, S, c, [(b * 1.2, y0), (b, y0 + h * .4), (0, y1)], 4, **k)
        return
    g.kasten_(c, b, y0, y0 + h * .16, k)
    g.sweep(S, q(b), [(0, y0 + h * .13), (.10, y0 + h * .17), (.14, y0 + h * .22), (0, y0 + h * .27)], closed=True, smooth=False, **k)
    absatz(g, S, q(b * .92), y0 + h * .26, q(.02), y1, **k)


def volute(g, w, m, q, x, y, r, k=DU):
    """Einrollungen auf einer Giebelflanke, q = Seite"""
    if lmlib.GROB:
        return
    gr, g.grp = g.grp, 'nah'
    ranke(g, w, spirale((m + q * x, y), r, 90 - 60 * q, -.95 * q, 12), .03, r * .26, mat=S, k=k)
    ranke(g, w, spirale((m + q * (x + r * 1.0), y - r * 2.1), r * .8, 90 + 90 * q, 1.0 * q, 10), .03, r * .22, mat=S, k=k)
    g.grp = gr


def stufe(g, w, m, F, y0, ops=(), dick=.45, mat=P, k=PK, kante=.15, F2=None, d=0.0):
    """ein Giebelgeschoss mit geschweiften Flanken F = [(halbe Breite, y)] von unten nach oben, Rückseite und Abdeckung; F2 = abweichende rechte Flanke"""
    R = F2 or F
    V = [(m - x, y) for x, y in F] + [(m + x, y) for x, y in reversed(R)]
    giebelwand(g, w, V, y0, ops, d, mat, **k)
    v = Wand([w.xz(w.L, d - dick), w.xz(0, d - dick)])
    giebelwand(g, v, [(w.L - s, y) for s, y in reversed(V)], y0, (), 0, mat, **k)
    if kante and lmlib.FLACH:                                                                   # schmale Randflächen statt der profilierten Abdeckung
        U = [(m - x, y) for x, y in F], [(m + x, y) for x, y in R]
        for q, E in zip((-1, 1), U):
            for (a, y), (b, z) in zip(E[:-1], E[1:]):
                l = math.hypot(b - a, z - y)
                n = np.array(w.t[0]) * (z - y) / l * q
                g.poly(S, [punkt(w, a, y, d), punkt(w, b, z, d), punkt(w, b, z, d - dick), punkt(w, a, y, d - dick)], n=(n[0], -(b - a) / l * q, n[1]), **DU)
    elif kante:
        giebelkante(g, w, [(m - x, y) for x, y in F], kante, .10 + d, dick - d + .03, S, **DU)
        giebelkante(g, w, [(m + x, y) for x, y in reversed(R)], kante, .10 + d, dick - d + .03, S, **DU)
    return V


def flanken(g, w, m, F, innen, y0, k=DU, d=.03):
    """Werksteinplatten auf den geschweiften Flanken, bis zum Pilaster bei innen"""
    if lmlib.FLACH:
        return
    F = [p for p in F if p[0] > innen + .02]
    y = max(p[1] for p in F)
    V = [(m - a, b) for a, b in F] + [(m - innen, y + .02)]
    giebelwand(g, w, V, y0, (), d, S, **k)
    giebelwand(g, w, [(2 * m - a, b) for a, b in reversed(V)], y0, (), d, S, **k)


def dreieck(g, w, m, half, y0, y1, dick=.45, mat=P, k=PK, y2=None, zier=False):
    """abschließendes Giebeldreieck mit Kugeln und Obelisk"""
    V = [(m - half + .12, y0), (m, y1 - .10), (m + half - .12, y0)]
    giebelwand(g, w, V, y0 - .05, (), 0, mat, **k)
    v = Wand([w.xz(w.L, -dick), w.xz(0, -dick)])
    giebelwand(g, v, [(w.L - s, y) for s, y in reversed(V)], y0 - .05, (), 0, mat, **k)
    Z = [(m - half, y0 + .02), (m, y1), (m + half, y0 + .02)]
    pr = [(-.05, -dick - .04), (.12, -dick - .04), (.12, .26), (.05, .30), (-.02, .20), (-.12, .14), (-.24, .11), (-.26, .02)]
    if lmlib.GROB:
        pr = [(.12, -dick - .04), (.12, .24), (-.18, .10)]
    g.sweep(S, Z, pr, w=w, plane='v', caps=True, smooth=False, **DU)
    if zier and not lmlib.GROB:
        c = w.xz(m, .06)
        g.lathe(S, c, [(0, y0 + .20), (.20, y0 + .26), (.24, y0 + .55), (.15, y0 + .85), (0, y0 + .92)], 8, **DU)
        laubwerk(g, w, lambda s, y: .30 < abs(s - m) < half - .5 - (y - y0) * half / (y1 - y0) and y > y0 + .15, m - half, m + half, y0 + .1, y1 - .4, .0, .17, .18, 5, DU, .06)
    pyramide(g, w.xz(m, -dick / 2 + .08), y1 - .12, y2 or y1 + 1.8, .20)


def pilaster(g, w, s, half, y0, y1, d=.08, k=SK):
    if lmlib.FLACH:
        return
    g.box(w, s - half, s + half, y0, y1, 0, d, S, faces='flr', **k)
    if not lmlib.GROB:
        g.box(w, s - half - .05, s + half + .05, y0, y0 + .22, 0, d + .05, S, faces='flrt', **k)
        g.box(w, s - half - .05, s + half + .05, y1 - .20, y1, 0, d + .06, S, faces='flrb', **k)


# ---------------------------------------------------------------- Flügel an der Nöthnitzer Straße
def nordfront(g, L):
    w = L['NA']
    O = [bogenfenster(g, w, nx(x), b, y0, y1) for x, b, y0, y1 in ((12.40, 1.95, 2.10, 4.95), (8.69, 1.60, 2.30, 4.80), (1.62, 1.60, 2.30, 4.80))]
    O.append(bogenfenster(g, w, nx(-7.42), .62, 2.30, 4.45, .20, stab=4))
    O.append(saalbogen(g, w, nx(-3.55), 3.60, 1.83, 4.58))
    O.append(portaltor(g, w, nx(5.06)))
    g.panel(w, 0, w.L, UK, 6.05, O, 0, S, **EK)
    # Bruchsteinsockel zwischen den Lisenen
    v = Wand([w.xz(0, .08), w.xz(w.L, .08)])
    for a, b, X in ((.45, nx(10.45), (12.40,)), (nx(10.0), nx(7.95), (8.70,)), (nx(2.2), nx(.10), (1.15,)), (nx(-.35), nx(-6.45), (-2.40, -4.70))):
        U = [keller(g, v, nx(x), 0, 1.15 if x != 1.15 else 1.0) for x in X]
        g.panel(v, a, b, UK, 1.60, U, 0, BR, **EK)
        g.sweep(S, [(a, 0), (b, 0)], [(.08, 1.56), (.13, 1.58), (.13, 1.68), (0, 1.76)], w=w, caps=True, smooth=False, **DU)
        for s, q in ((a, -1), (b, 1)):
            u = Wand([w.xz(s, 0), w.xz(s, .08)] if q < 0 else [w.xz(s, .08), w.xz(s, 0)])
            g.rect(u, 0, u.L, UK, 1.6, 0, BR, **EK)
    for x in (10.20, -.10):                                                                      # Lisenen unter den Giebelkonsolen
        s = nx(x)
        g.box(w, s - .25, s + .25, UK, 5.70, 0, .14, S, faces='flr', **EK)
        if not lmlib.FLACH:
            gesims(g, [(s - .25, .14), (s + .25, .14)], 1.80, .07, .22, w=w)
            gesims(g, [(s - .25, .14), (s + .25, .14)], 5.10, .06, .16, w=w)
            g.box(w, s - .31, s + .31, 5.50, 5.96, 0, .20, S, faces='flrb', **DU)
    if not lmlib.GROB:
        for x in (8.55, 1.55):                                                                   # Relieftafeln neben dem Portal
            s = nx(x)
            platte(g, w, [(s - .95, 5.62), (s + .95, 5.62), (s + .95, 5.14), (s - .95, 5.14)], 0, .03, S, **SK)
            laubwerk(g, w, lambda a, y, s=s: abs(a - s) < .85 - abs(y - 5.38) * 1.6 and abs(y - 5.38) < .19, s - .9, s + .9, 5.18, 5.6, .03, .14, .15, 11, DU, .04)
    # Putzgeschosse
    O = [steinfenster(g, w, nx(x), 1.80, 6.95, 9.50, 2, [(8.52, 8.70)]) for x in (12.29, 8.64, 1.60, -1.91, -5.0)]
    for x in (12.28, -1.84, -4.93):
        O.append(steinfenster(g, w, nx(x), 1.15, 11.40, 13.33, 1))
        giebelchen(g, w, nx(x), .98, 14.02, 15.18)
    O += [festfenster(g, w, nx(x)) for x in (8.62, 5.12, 1.65)]
    g.panel(w, 1.75, w.L, 6.05, 15.55, O, 0, P, **PK)
    eckquader(g, w, w.L, -1, 6.3, 15.4, .52, .30, .75)
    fallrohr(g, w, nx(-6.6), .0, 15.5, .12)
    if not lmlib.GROB:
        for x in (8.62, 1.65):                                                                   # Inschrifttafeln
            s = nx(x)
            platte(g, w, [(s - .88, 10.95), (s + .88, 10.95), (s + .88, 10.02), (s - .88, 10.02)], 0, .05, S, **SK)
            platte(g, w, [(s - .78, 10.86), (s + .78, 10.86), (s + .78, 10.11), (s - .78, 10.11)], .02, .065, S, ash=0, age=.24)
            for y in (10.66, 10.36):
                laubwerk(g, w, lambda a, b, s=s, y=y: abs(a - s) < .70 and abs(b - y) < .10, s - .72, s + .72, y - .09, y + .10, .065, .115, .10, 23, DU, .02)
    schaugiebel(g, w, nx(XG))
    portalbau(g, w, nx(XG))
    V = [(13.80, ZA), (JX, ZA)]
    traufe(g, V)
    gaube(g, w, nx(-3.17))


def traufe(g, pfad, y=TR, caps=True):
    g.sweep(S, pfad, [(0, y - .70), (.05, y - .68), (.05, y - .52), (.12, y - .46), (.14, y - .34), (.26, y - .22), (.30, y - .10), (.38, y - .06), (.38, y + .0), (0, y + .02)], smooth=False, caps=caps, **SK)
    if not lmlib.FLACH:
        g.sweep(K, pfad, [(.34, y - .02), (.50, y - .01), (.52, y + .10), (.48, y + .10), (.46, y + .03), (.30, y + .03)], smooth=False, caps=True, **KK)


def festfenster(g, w, s):
    """Rundbogenfenster des Festsaals: drei Bahnen, zwei Riegel, Archivolte mit Schlussstein auf durchgehender Bank"""
    br, y0, top, d = 2.0, 11.55, 14.78, .03
    yk = top - br / 2
    o = flachop(s, br, y0, yk, 'arch', n=18)
    a = gewaende(g, w, o, [(.36, 0), (.36, .06), (.24, .09), (.12, .06), (.08, .0), (0, -.10)], mat=S, k=SK, bank=0, bmat=S, bk=SK)
    saum(g, w, o, .36, 0, PK)
    g.fenster(w, o, .22, -.10, None, S, GL, 1, 1, .04, .05, H, **SK)
    if not lmlib.GROB:
        for q in (-1, 1):
            x = s + q * .36
            g.box(w, x - .07, x + .07, y0, float(o.hi(x)), -.30, -.06, S, faces='flr', c=.02, **SK)
        for y in (12.92, 13.62):
            h = o.half(y) if y > yk else br / 2
            g.box(w, s - h, s + h, y - .07, y + .07, -.30, -.05, S, faces='ftb', **SK)
        gr, g.grp = g.grp, 'nah'
        for u, v in ((s - 1, s - .43), (s - .29, s + .29), (s + .43, s + 1)):                      # Holzrahmen der Bahnen
            for y in (12.20,):
                g.box(w, u, v, y - .025, y + .025, -.30, -.25, H, faces='ftb', **ZK)
            m = (u + v) / 2
            g.box(w, m - .025, m + .025, y0, float(o.hi(m)), -.30, -.25, H, faces='flr', **ZK)
            for x in (u + .03, v - .03):
                g.box(w, x - .03, x + .03, y0, max(y0 + .1, float(o.hi(min(max(x, o.a + .02), o.b - .02)))), -.30, -.25, H, faces='flr', **ZK)
        for q in (-1, 1):                                                                         # Ohren der Fasche
            for u, v in ((11.6, 11.95), (13.45, 13.85)):
                l, r = sorted((s + q * (br / 2 + .35), s + q * (br / 2 + .52)))
                g.box(w, l, r, u, v, 0, .05, S, faces='flrtb', **SK)
        platte(g, w, [(s - .20, top + .48), (s + .20, top + .48), (s + .13, top - .02), (s - .13, top - .02)], .0, .15, S, **SK)
        g.grp = gr
    sohlbank(g, w, s - br / 2 - .40, s + br / 2 + .40, y0, .20)
    if not lmlib.GROB:
        for q in (-1, 1):
            g.box(w, s + q * 1.18 - .12, s + q * 1.18 + .12, 11.05, 11.34, 0, .15, S, faces='flrb', **DU)
    return a


def schaugiebel(g, w, m):
    """dreigeschossiger Renaissancegiebel über der Mittelachse"""
    if lmlib.FLACH:
        g.rect(w, m - HG, m + HG, 15.4, 17.42, .05, S, **SK)
    if not lmlib.FLACH:
        g.box(w, m - HG, m + HG, 15.95, 16.95, 0, .05, S, faces='flr', **SK)                      # Fries zwischen den beiden Gesimsen
        laubwerk(g, w, lambda s, y: abs(s - m) < HG - .55 and 16.10 < y < 16.80 and abs((s - m) % 1.24 - .62) > .12, m - HG, m + HG, 16.02, 16.88, .05, .155, .165, 3, DU, .05)
        gr, g.grp = g.grp, 'nah'
        for i in range(8 if not lmlib.GROB else 0):                                              # Trennsteine im Fries
            s = m + (i - 3.5) * 1.24
            g.box(w, s - .07, s + .07, 16.02, 16.86, .05, .11, S, faces='flr', **SK)
        g.grp = gr
    for q in (-1, 1):                                                                           # große Konsolen, darüber Postamente
        s = m + q * HG
        if not lmlib.FLACH:
            g.box(w, s - .30, s + .30, 15.30, 16.95, 0, .42, S, faces='flr', **SK)
            Pr = [(0, 14.20), (.10, 14.24), (.16, 14.42), (.14, 14.62), (.24, 14.76), (.38, 14.92), (.40, 15.14), (.44, 15.34), (.0, 15.36)]
            g.sweep(S, [(s - .24, 0), (s + .24, 0)], Pr, w=w, caps=True, **DU)
        if not lmlib.GROB:
            g.scheibe(w, s, 15.00, [(.15, .38), (.12, .46), (0, .48)], 8, S, **DU)
            g.scheibe(w, s, 14.42, [(.12, .14), (.09, .22), (0, .24)], 8, S, **DU)
        kugelpfosten(g, w.xz(s - q * .10, -.02), 17.42, .24)
    if not lmlib.GROB:
        for x in (1.70, -1.72):                                                                  # Masken zwischen den Bogenfenstern
            g.scheibe(w, m + x, 15.10, [(.24, 0), (.22, .08), (.10, .16), (0, .17)], 9, S, **DU)
            g.box(w, m + x - .08, m + x + .08, 14.55, 14.95, 0, .09, S, faces='flrb', **DU)
    gesims(g, [(m - HG - .28, .02), (m + HG + .28, .02)], 17.42, .42, .62, w=w, k=SK, dick=.5)
    # erstes Geschoss mit Kartuschen
    b1 = 3.76
    O = [steinfenster(g, w, m, 2.20, 17.66, 19.22, 2, d=.02, rand=.10, pf=.42, sturz=.14, fuss=.12, ohr=False, k=SK)]
    F = glatt([(4.70, 17.40), (4.68, 18.00), (4.42, 18.52), (4.10, 18.86), (4.02, 19.35), (3.78, 19.72)], 2)
    stufe(g, w, m, F, 17.3, O, mat=S, k=dict(ash=0, age=.30))
    for q in (-1, 1):
        for x in (1.62, 3.57):
            pilaster(g, w, m + q * x, .19, 17.44, 19.80)
        wappen(g, w, m + q * 2.59, 18.60, 1.45, 1.55, .0, DU)
        volute(g, w, m, q, 3.98, 19.25, .22)
        kugelpfosten(g, w.xz(m + q * 3.62, -.16), 20.42, .20)
    gesims(g, [(m - 3.72, .02), (m + 3.72, .02)], 20.42, .40, .58, w=w, k=SK, dick=.5)
    # zweites Geschoss mit Bogenfenster
    o = flachop(m, .78, 20.52, 21.45, 'arch', n=10)
    a = gewaende(g, w, o, [(.26, 0), (.26, .06), (.12, .07), (0, -.06)], mat=S, k=SK, bank=0, bmat=S, bk=SK)
    saum(g, w, o, .26, 0, PK)
    g.fenster(w, o, .16, -.06, None, S, GL, 2, 3, .035, .05, H, **SK)
    F = glatt([(3.20, 20.38), (3.14, 20.80), (2.78, 21.32), (2.40, 21.72), (2.30, 22.10), (2.14, 22.32)], 2)
    stufe(g, w, m, F, 20.3, [a])
    flanken(g, w, m, F, 2.0, 20.42, SK)
    if not lmlib.GROB:
        g.box(w, m - .12, m + .12, 21.78, 22.40, 0, .12, S, faces='flrb', **SK)
        for q in (-1, 1):
            g.box(w, m + q * .52 - .13, m + q * .52 + .13, 21.32, 21.46, 0, .11, S, faces='flrtb', **SK)
    for q in (-1, 1):
        pilaster(g, w, m + q * 1.90, .22, 20.44, 22.42)
        volute(g, w, m, q, 2.36, 21.85, .20)
        kugelpfosten(g, w.xz(m + q * 1.90, -.16), 23.02, .17)
    gesims(g, [(m - 2.18, .02), (m + 2.18, .02)], 23.02, .40, .60, w=w, k=SK, dick=.5)
    dreieck(g, w, m, 1.72, 23.02, 24.78, y2=26.55)


def portaltor(g, w, s):
    """Portalbogen mit gestuften Gewänden und zweiflügeliger Tür; liefert den Ausschnitt"""
    o = flachop(s, 2.0, .92, 3.62, 'arch', n=20)
    if lmlib.FLACH:
        g.fenster(w, o, .1, 0, None, S, 'TuerBraun', 1, 1, .05, .06, None, **SK)
    a = gewaende(g, w, o, [(.80, 0), (.76, .07), (.54, .07), (.50, -.06), (.30, -.10), (.26, -.24), (.05, -.28), (0, -.40)], mat=S, k=SK, bank=0, bmat='StufenSand', bk=SK)
    saum(g, w, o, .80, 0, EK)
    M, k, t = 'TuerBraun', dict(ash=0, age=.80), -.52
    if lmlib.FLACH:
        return a
    s_ = o.ss(w.ds)
    kr = np.full_like(s_, 3.42)
    g.sweep(S, [(o.a, o.y0)] + o.contour(w.ds)[1:-1] + [(o.b, o.y0)], [(0, -.40), (0, t)], w=w, plane='v', **SK)
    g.dach('StufenSand', [punkt(w, o.a, .92, -.40), punkt(w, o.b, .92, -.40), punkt(w, o.b, .92, t), punkt(w, o.a, .92, t)], **SK)
    g.between(w, s_, np.full_like(s_, o.y0), np.minimum(kr, o.hi(s_)), t, M, **k)
    g.between(w, s_, np.minimum(kr, o.hi(s_)), o.hi(s_), t - .02, GL, **ZK)
    if not lmlib.GROB:
        gr, g.grp = g.grp, 'nah'
        g.sweep(M, [(o.a, o.y0)] + o.contour(w.ds)[1:-1] + [(o.b, o.y0)], [(0, t - .02), (0, t + .06), (-.08, t + .06), (-.08, t - .02)], w=w, plane='v', smooth=False, **k)
        g.box(w, s - .95, s + .95, 3.34, 3.52, t, t + .13, M, faces='ftb', **k)
        g.box(w, s - .05, s + .05, .92, 3.34, t, t + .08, M, faces='flr', **k)
        for q in (-1, 1):
            g.box(w, s + q * .34 - .02, s + q * .34 + .02, 3.5, float(o.hi(s + q * .34)), t - .02, t + .04, M, faces='flr', **k)
            l, r = sorted((s + q * .13, s + q * .84))
            for y0, y1 in ((1.10, 1.72), (1.86, 2.40), (2.54, 3.22)):
                platte(g, w, [(l, y1), (r, y1), (r, y0), (l, y0)], t, t + .035, M, **k)
        for i in range(11):                                                                     # Rosetten in der Archivolte
            a_ = math.radians(180 * (i + .5) / 11)
            g.scheibe(w, s + 1.40 * math.cos(a_), 3.62 + 1.40 * math.sin(a_), [(.10, -.10), (.07, -.02), (.03, -.06), (0, -.02)], 7, S, **DU)
        g.grp = gr
    return a


def saeule(g, c, y0, y1, r, k=SK, seg=14):
    """Säule mit Basis, leichter Schwellung und Kapitell"""
    h = y1 - y0
    if lmlib.GROB:
        fernprofil(g, S, c, [(r * 1.1, y0), (r * .95, y1)], 6, **k)
        return
    g.lathe(S, c, [(r * 1.35, y0), (r * 1.35, y0 + .06), (r * 1.18, y0 + .10), (r * 1.25, y0 + .16), (r * 1.02, y0 + .22), (r * 1.04, y0 + h * .36), (r * .88, y1 - .34), (r * 1.02, y1 - .31), (r * 1.02, y1 - .26), (r * .90, y1 - .23),
                   (r * 1.02, y1 - .14), (r * 1.34, y1 - .05), (r * 1.38, y1)], seg, **k)
    q = quadrat(c[0], c[1], r * 1.42)
    for a, b in ((y0 - .08, y0), (y1, y1 + .08)):
        g.kasten_(c, r * 1.42, a, b, k)


def tafel(g, w, s0, s1, y0, y1, d, k=SK, saat=0):
    """erhabenes Feld mit Rankenfüllung"""
    if lmlib.GROB:
        return
    platte(g, w, [(s0, y1), (s1, y1), (s1, y0), (s0, y0)], d, d + .03, S, **k)
    if saat:
        m, h = (s0 + s1) / 2, (y0 + y1) / 2
        laubwerk(g, w, lambda s, y: s0 + .08 < s < s1 - .08 and y0 + .06 < y < y1 - .06, s0, s1, y0 + .02, y1, d + .03, .15, .15, saat, DU, .05)


def baluster(g, v, s0, s1, y0, y1, d, teil=.26, k=DU):
    """Reihe gebauchter Baluster vor dunklem Grund"""
    n = max(2, round((s1 - s0) / teil))
    if lmlib.GROB:
        g.rect(v, s0, s1, y0, y1, d, S, ash=0, age=.62)
        return
    gr, g.grp = g.grp, 'nah'
    h = y1 - y0
    for i in range(n):
        c = v.xz(s0 + (i + .5) * (s1 - s0) / n, d)
        g.lathe(S, c, [(.055, y0), (.055, y0 + h * .10), (.030, y0 + h * .18), (.075, y0 + h * .38), (.045, y0 + h * .62), (.030, y0 + h * .80), (.055, y0 + h * .90), (.055, y1)], 6, **k)
    g.grp = gr


def portalbau(g, w, m):
    """Vorbau der Mittelachse: Säulen auf Postamenten, Erker mit dreiteiligem Fenster, Altan mit Balustrade, Freitreppe"""
    t, hs = 1.12, 1.98                                                                           # Ausladung der Säulenachse, halber Abstand
    hw = 1.72
    for i, (d, h, y) in enumerate(((1.62, 2.55, .92), (1.98, 2.85, .69), (2.34, 3.15, .46), (2.70, 3.45, .23))):
        U = [w.xz(m - h, 0), w.xz(m - h, d), w.xz(m + h, d), w.xz(m + h, 0)]
        for v in seiten_offen(U):
            g.rect(v, 0, v.L, UK, y, 0, 'StufenSand', **SK)
        g.poly('StufenSand', [(x, y, z) for x, z in U], n=(0, 1, 0), **SK)
    for q in (-1, 1):
        s = m + q * hs
        c = w.xz(s, t)
        block(g, w, s - .40, s + .40, UK, 1.30, 0, t + .40, S, **dict(ash=0, age=.62))
        block(g, w, s - .34, s + .34, 1.30, 2.48, 0, t + .34, S, **DU)
        if not lmlib.GROB:
            gesims(g, [(s - .34, t + .34), (s + .34, t + .34)], 2.56, .06, .18, w=w)
        saeule(g, c, 2.60, 5.06, .235, dict(ash=0, age=.56))
        g.box(w, s - .24, s + .24, 2.4, 5.14, 0, .16, S, faces='flr', **SK)                      # Wandvorlage
    # Gebälk
    U = [(m - hs - .30, 0), (m - hs - .30, t + .30), (m + hs + .30, t + .30), (m + hs + .30, 0)]
    g.poly(S, [punkt(w, s, 5.13, d) for s, d in U], n=(0, -1, 0), **SK)
    g.sweep(S, U, [(0, 5.12), (.0, 5.32), (.03, 5.34), (.03, 5.40), (0, 5.42), (0, 5.84), (.05, 5.90), (.14, 5.98), (.24, 6.06), (.28, 6.18), (.28, 6.26), (0, 6.34)], w=w, smooth=False, **SK)
    g.poly(S, [punkt(w, s, 6.33, d) for s, d in U], n=(0, 1, 0), **DU)
    v = Wand([w.xz(m - hs - .3, t + .30), w.xz(m + hs + .3, t + .30)])
    tafel(g, v, .75, v.L - .75, 5.44, 5.80, 0, SK, 31)
    # Erkergeschoss: dreiteiliges Fenster zwischen vorgestellten Säulen
    B = [w.xz(m - hw, 0), w.xz(m - hw, t - .12), w.xz(m + hw, t - .12), w.xz(m + hw, 0)]
    for i, u in enumerate(seiten_offen(B)):
        O = []
        if i == 1:
            O = [steinfenster(g, u, u.L / 2, 2.92, 7.08, 9.62, 3, [(8.52, 8.74)], d=.02, rand=.10, pf=.19, sturz=.10, fuss=.10, ohr=False)]
        else:
            O = [steinfenster(g, u, u.L / 2, .50, 7.08, 9.62, 1, [(8.52, 8.74)], d=.02, rand=.10, sturz=.10, fuss=.10, ohr=False)]
        g.panel(u, 0, u.L, 6.3, 10.40, O, 0, S, **QK)
    g.sweep(S, B, [(0, 6.86), (.09, 6.90), (.09, 6.97), (0, 7.0)], smooth=False, **DU)
    for q in (-1, 1):
        s = m + q * hs
        c = w.xz(s, t)
        block(g, w, s - .29, s + .29, 6.32, 7.02, t - .29, t + .29, S, **DU)
        if not lmlib.GROB:
            tafel(g, w, s - .19, s + .19, 6.45, 6.90, t + .29, DU)
        saeule(g, c, 7.10, 9.80, .185, SK, 12)
        block(g, w, s - .27, s + .27, 9.86, 10.30, 0, t + .27, S, **SK)
    U = [(m - hs - .27, 0), (m - hs - .27, t + .27), (m + hs + .27, t + .27), (m + hs + .27, 0)]
    g.poly(S, [punkt(w, s, 9.90, d) for s, d in U], n=(0, -1, 0), **SK)
    g.sweep(S, U, [(0, 9.88), (0, 10.36), (.05, 10.42), (.10, 10.54), (.22, 10.66), (.28, 10.78), (.28, 10.90), (0, 10.96)], w=w, smooth=False, **SK)
    g.poly(S, [punkt(w, s, 10.95, d) for s, d in U], n=(0, 1, 0), **DU)
    v = Wand([w.xz(m - hs - .27, t + .27), w.xz(m + hs + .27, t + .27)])
    tafel(g, v, .7, v.L - .7, 9.98, 10.32, 0, SK, 37)
    # Balustrade
    a, b, d1 = hs + .20, .10, t + .20
    R = [w.xz(m - a, .02), w.xz(m - a, d1), w.xz(m + a, d1), w.xz(m + a, .02)]
    for i, u in enumerate(seiten_offen(R)):
        e0, e1 = (.42, .42) if i == 1 else ((.05, .30) if i == 0 else (.30, .05))
        for y0, y1, o in ((10.94, 11.08, .03), (11.58, 11.74, .05)):
            g.box(u, .0, u.L, y0, y1, -.20, o, S, faces='ftbk', **DU)
        baluster(g, u, e0, u.L - e1, 11.08, 11.58, -.09)
        if lmlib.GROB and not lmlib.FLACH:
            z = Wand([u.xz(u.L, -.12), u.xz(0, -.12)])
            g.rect(z, 0, z.L, 11.0, 11.7, 0, S, ash=0, age=.62)
    for q in (-1, 1):
        for d in (d1 - .10, .20):
            s = m + q * (a - .10)
            block(g, w, s - .19, s + .19, 10.94, 11.80, d - .19, d + .19, S, **DU)
            if not lmlib.FLACH:
                g.poly(S, [punkt(w, s + i, 11.80, d + j) for i, j in ((-.19, -.19), (.19, -.19), (.19, .19), (-.19, .19))], n=(0, 1, 0), **DU)
                if d > .5:
                    kugelpfosten(g, w.xz(s, d), 11.80, .17)


def gaube(g, w, s, b=.86, y=TR, d0=-.28, m=1.12, mr=0.0):
    """Giebelgaube aus Werkstein mit Ziegeldach"""
    a = Wand([w.xz(s - b, d0), w.xz(s + b, d0)])
    y1, yo = y + 1.78, y + 2.82
    O = [steinfenster(g, a, b, .94, y + .34, y + 1.42, 1, d=.02, rand=.12, sturz=.12, fuss=.08, ohr=False)]
    V = [(0, y1), (b, yo - .08), (2 * b, y1)]
    giebelwand(g, a, V, y - .6, O, 0, S, **SK)
    if not lmlib.FLACH:
        pilaster(g, a, .14, .12, y + .1, y1 - .06, .05)
        pilaster(g, a, 2 * b - .14, .12, y + .1, y1 - .06, .05)
        gesims(g, [(-.02, 0), (2 * b + .02, 0)], y1 + .12, .16, .18, w=a, k=SK)
        g.sweep(S, [(-.20, y1 + .04), (b, yo + .04), (2 * b + .20, y1 + .04)], [(.08, -.3), (.08, .17), (.02, .19), (-.03, .10), (-.12, .06), (-.13, .0)], w=a, plane='v', caps=True, smooth=False, **SK)
    n = (yo - y1) / b
    ti = lambda h: d0 - (.42 - d0) * 0 - max(0, (h - (15.65 if y == TR else y - .35) + m * d0) / m)                          # Tiefe, in der das Hauptdach die Höhe h erreicht
    p = lambda x, h, d: punkt(w, x, h, d)
    f = yo + .10
    tf, tt = ti(f) - .15, ti(y1) - .15
    for q in (-1, 1):
        x = s + q * (b + .16)
        g.dach(T, [p(s, f, d0 + .05), p(x, y1 - n * .16 + .10, d0 + .05), p(x, y1 - n * .16 + .10, tt), p(s, f, tf)], **TK)
        x = s + q * b
        yb = 15.65 + m * -d0 - .3
        g_poly(g, T, [p(x, yb, d0), p(x, y1 + .06, d0), p(x, y1 + .06, tt)], np.subtract(w.xz(1, 0), w.xz(0, 0)) * q, **TK)
    if not lmlib.GROB:
        g.tube(T, [p(s, f + .03, d0 + .05), p(s, f + .03, tf)], .08, 6, **TK)


# ---------------------------------------------------------------- Eckerker
def erkerring(o, t=-2.75):
    return [ep(-EB - o, t), ep(-EB - o, o), ep(EB + o, o), ep(EB + o, t)]


def okt_(a, c):
    """Achteck um die Helmachse in der Richtung des Erkers, c = abgeschnittene Ecke"""
    V = [(-a, a - c), (-a + c, a), (a - c, a), (a, a - c), (a, -a + c), (a - c, -a), (-a + c, -a), (-a, -a + c)]
    return [ep(t + EV, d - 1.90) for t, d in V]


def eckerker(g):
    # Eckstrebe, unten ausgestellt
    F = [(1.60, .40, UK), (1.19, -.06, .55), (1.02, -.31, 1.20), (.88, -.54, 1.85), (.80, -.73, 2.50), (.745, -.86, 3.30), (.745, -.87, 4.0)]
    if lmlib.FLACH:
        F = [F[0], F[3], F[6]]
    for (h0, d0, y0), (h1, d1, y1) in zip(F[:-1], F[1:]):
        k = dict(ash=1.0, age=.72 if y0 < 1.5 else .42)
        U, V = [ep(-h0, -2.6), ep(-h0, d0), ep(h0, d0), ep(h0, -2.6)], [ep(-h1, -2.6), ep(-h1, d1), ep(h1, d1), ep(h1, -2.6)]
        for i, n in enumerate(((-OT[0], -OT[1]), ON, OT)):
            fuge(g, S, [(U[i][0], y0, U[i][1]), (U[i + 1][0], y0, U[i + 1][1]), (V[i + 1][0], y1, V[i + 1][1]), (V[i][0], y1, V[i][1])], (n[0], .05, n[1]), **k)
    R = erkerring(0)
    g.sweep(S, R, [(-.90, 3.78), (-.80, 3.86), (-.78, 3.98), (-.70, 4.06), (-.60, 4.26), (-.50, 4.36), (-.46, 4.42), (-.46, 4.50), (-.54, 4.52), (-.52, 4.72), (-.42, 4.76), (-.40, 4.84), (-.22, 5.06), (-.08, 5.20), (-.06, 5.30),
                   (.02, 5.36), (.08, 5.50), (.04, 5.66), (.12, 5.72), (.34, 5.84), (.38, 5.92), (.38, 6.0), (0, 6.12)], smooth=False, **DU)
    W3 = seiten_offen(R)
    f = W3[1]
    if not lmlib.GROB:
        gr, g.grp = g.grp, 'nah'
        for i, u in enumerate(seiten_offen(erkerring(.05))):                                     # Eierstab
            n = round(u.L / .26)
            for j in range(n if i == 1 else n):
                s = (j + .5) * u.L / n
                g.scheibe(u, s, 5.51, [(.105, -.02), (.08, .05), (0, .08)], 7, S, **DU)
        for i, u in enumerate(seiten_offen(erkerring(-.52))):                                    # Zahnschnitt
            n = round(u.L / .24)
            for j in range(n):
                s = (j + .5) * u.L / n
                g.box(u, s - .06, s + .06, 4.54, 4.68, 0, .09, S, faces='flrb', **SK)
        c = ep(0, -.72)
        g.lathe(S, c, [(0, 3.30), (.10, 3.42), (.20, 3.66), (.27, 3.95), (.20, 4.15), (.24, 4.30), (0, 4.42)], 9, **DU)                    # Kopf unter der Konsole
        for q in (-1, 1):
            ranke(g, f, weich_([(EB + q * .20, 4.2), (EB + q * .50, 4.05), (EB + q * .44, 3.72), (EB + q * .22, 3.62)]), -.80, .09, mat=S, k=DU)
        g.grp = gr
    for i, u in enumerate(W3):
        O = []
        c = f.L / 2 if i == 1 else (u.L - 1.06 if i == 0 else 1.06)
        for y0, y1, r in ((6.92, 9.42, [(8.46, 8.78)]), (11.42, 13.50, [])):
            O.append(steinfenster(g, u, c, 2.09 if i == 1 else .97, y0, y1, 2 if i == 1 else 1, r, d=.03, rand=.09, pf=.33, sturz=.10, fuss=.06, ohr=False))
        g.panel(u, 0, u.L, 6.05, 15.6, O, 0, S, **dict(ash=0, age=.30))
        if lmlib.FLACH:
            continue
        X = (.28, u.L - .28) if i == 1 else ((u.L - .28,) if i == 0 else (.28,))
        for y0, y1 in ((6.95, 9.56), (11.40, 13.66)):
            for s in X:
                pilaster(g, u, s, .21, y0, y1, .07)
                tafel(g, u, s - .11, s + .11, y0 + .35, y1 - .35, .07)
        if i == 1:
            tafel(g, u, .75, u.L - .75, 9.94, 10.24, 0, SK, 41)
            tafel(g, u, .62, u.L / 2 - .14, 14.12, 14.68, 0, SK, 43)
            tafel(g, u, u.L / 2 + .14, u.L - .62, 14.12, 14.68, 0, SK, 44)
            for y in (6.24, 10.76):
                tafel(g, u, .62, u.L / 2 - .22, y, y + .42, 0)
                tafel(g, u, u.L / 2 + .22, u.L - .62, y, y + .42, 0)
        else:
            tafel(g, u, c - .5, c + .5, 14.12, 14.68, 0, SK, 47 + i)
    for y, a, h in ((6.88, .10, .16), (9.86, .10, .22), (10.62, .32, .40), (11.38, .10, .16), (13.98, .10, .26), (14.90, .08, .14)):
        gesims(g, R, y, a, h, caps=False, k=SK)
    if not lmlib.GROB:
        gr, g.grp = g.grp, 'nah'
        for i, u in enumerate(W3):                                                               # Konsolen unter der Traufe
            n = 6 if i == 1 else 4
            for j in range(n):
                s = (j + .5) * u.L / n
                g.box(u, s - .13, s + .13, 14.95, 15.40, 0, .22, S, faces='flrb', **SK)
        g.grp = gr
    R = erkerring(0, -3.7)
    g.sweep(S, R, [(0, 15.30), (.06, 15.34), (.10, 15.46), (.26, 15.58), (.34, 15.76), (.46, 15.88), (.50, 16.04), (.50, 16.14), (0, 16.2)], smooth=False, caps=True, **SK)
    if not lmlib.FLACH:
        g.sweep(K, R, [(.44, 16.10), (.58, 16.12), (.60, 16.24), (.40, 16.24)], smooth=False, caps=True, **KK)
    # Spitzhelm über quadratischem Fuß
    N = [(2.42, .06, 16.18), (2.02, .30, 16.55), (1.66, .62, 16.95), (1.34, .785, 17.40), (.80, .468, 20.40), (.08, .046, 24.62)]
    if lmlib.GROB:
        N = [N[0], N[3], N[5]]
    h, v, b, c = EB + .57, .57, -4.30, .05                                                      # Traufe folgt dem Gesims, nicht der Helmachse
    fuss = [ep(*q) for q in ((-h, v - c), (-h + c, v), (h - c, v), (h, v - c), (h, b + c), (h - c, b), (-h + c, b), (-h, b + c))]
    ring = lambda i: fuss if i == 0 else okt_(*N[i][:2])
    for i in range(len(N) - 1):
        absatz(g, T, ring(i), N[i][2], ring(i + 1), N[i + 1][2], **TK)
    if not lmlib.GROB:
        N = N[1:]
        for i in range(8):
            g.tube(T, [(okt_(a, c)[i][0], y + .02, okt_(a, c)[i][1]) for a, c, y in N], [.07] * (len(N) - 1) + [.03], 5, **TK)
        g.lathe(K, EA, [(.17, 24.2), (.15, 24.4), (.10, 24.75), (.05, 25.1), (.03, 25.3)], 8, **KK)
        kugel(g, EA, 25.34, .17, 'Gold', 12)
        lilie(g, EA, 25.5, 26.55, .42, 'Gold')
    else:
        fernprofil(g, K, EA, [(.14, 24.5), (.05, 25.3)], 5, **KK)
        kugel(g, EA, 25.34, .20, 'Gold')


# ---------------------------------------------------------------- Ostgiebel
def ostgiebel(g, L):
    w, m = L['OA'], MO
    O = [bogenfenster(g, w, 8.52, 1.0, 2.10, 4.80, .30, stab=6), bogenfenster(g, w, 4.25, 1.0, 2.10, 4.80, .30, stab=6)]
    g.panel(w, 0, w.L, UK, 6.05, O, 0, S, **EK)
    v = Wand([w.xz(0, .08), w.xz(w.L, .08)])
    g.rect(v, -.08, v.L - 1.4, UK, 1.60, 0, BR, **EK)
    g.sweep(S, [(-.08, 0), (w.L - 1.4, 0)], [(.08, 1.56), (.13, 1.58), (.13, 1.68), (0, 1.76)], w=w, smooth=False, **DU)
    O = []
    for s in (4.25, 8.62):
        O += [steinfenster(g, w, s, 1.10, 7.05, 9.50, 1), steinfenster(g, w, s, 1.10, 11.40, 13.45, 1), steinfenster(g, w, s, 1.10, 16.62, 18.30, 1, rand=.20)]
        giebelchen(g, w, s, .98, 14.20, 15.40)
    g.panel(w, 0, w.L - 1.9, 6.05, 16.05, O[0:2] + O[3:5], 0, P, **PK)
    fallrohr(g, w, w.L - 2.35, .0, 15.6, .12)
    eckquader(g, w, 0, 1, 6.3, 15.4)
    F = [(MO, 16.0)] + glatt([(MO - .02, 17.95), (6.40, 18.70), (6.02, 19.20), (5.72, 19.55), (5.55, 19.85)], 2)
    R = [(w.L - MO, 16.0)] + glatt([(w.L - MO - .02, 17.60), (6.95, 18.20), (6.25, 18.85), (5.75, 19.40), (5.55, 19.85)], 2)
    stufe(g, w, m, F, 16.05, [O[2], O[5]], .45, P, PK, .15, R)
    gesims(g, [(0, 0), (w.L - 1.9, 0)], 16.42, .18, .30, w=w, k=SK)
    kk = dict(k=SK, dick=.5)
    gesims(g, [(m - 5.55, 0), (m + 5.55, 0)], 20.32, .30, .46, w=w, **kk)
    X = []
    for s in (5.02, 7.95):
        o = flachop(s, .56, 20.60, 21.28, 'arch', n=8)
        X.append(gewaende(g, w, o, [(.17, 0), (.17, .03), (.02, .02), (0, -.14)], mat=S, k=SK, bank=0, bmat=S, bk=SK))
        saum(g, w, o, .17, 0, PK)
        g.fenster(w, o, .10, -.14, None, S, GL, 1, 2, .03, .05, H, **SK)
    stufe(g, w, m, glatt([(4.62, 20.28), (4.58, 20.75), (4.28, 21.38), (3.72, 21.80), (3.02, 22.05), (2.72, 22.45), (2.68, 22.72)], 2), 20.2, X)
    gesims(g, [(m - 2.82, 0), (m + 2.82, 0)], 23.12, .30, .44, w=w, **kk)
    stufe(g, w, m, glatt([(2.06, 23.08), (2.02, 23.60), (1.74, 24.14), (1.20, 24.48), (.78, 24.72), (.62, 25.10), (.56, 25.62)], 2), 23.0)
    for q in (-1, 1):
        kugelpfosten(g, w.xz(m + q * 5.02, -.2), 20.32, .21)
        kugelpfosten(g, w.xz(m + q * 2.60, -.2), 23.12, .21)
        if not lmlib.GROB:
            gr, g.grp = g.grp, 'nah'
            c = w.xz(m + q * .84, -.22)
            v = Wand([w.xz(m + q * .84 - 1, 0), w.xz(m + q * .84 + 1, 0)])
            g.scheibe(v, 1, 25.24, [(.30, -.46), (.30, .06), (.20, .10), (.12, .06), (0, .12)], 12, S, **DU)
            z = Wand([v.xz(2, -.46), v.xz(0, -.46)])
            g.scheibe(z, 1, 25.24, [(.30, 0), (0, .04)], 12, S, **DU)
            g.grp = gr
    # Schornsteinkopf im Giebelscheitel mit Vorlage an der Wand
    g.box(w, m - .46, m + .44, 19.15, 25.6, 0, .13, P, faces='flr', **PK)
    if not lmlib.GROB:
        g.sweep(S, [(m - .46, 0), (m + .44, 0)], [(0, 18.55), (.05, 18.70), (.13, 19.05), (.15, 19.17), (0, 19.2)], w=w, caps=True, **DU)
    c = w.xz(m, -.42)
    block(g, w, m - .52, m + .52, 24.6, 26.0, -.98, .14, P, **PK)
    Q = [w.xz(m - .52, .14), w.xz(m + .52, .14), w.xz(m + .52, -.98), w.xz(m - .52, -.98)]
    g.sweep(S, Q, [(0, 25.78), (.06, 25.82), (.06, 25.96), (.16, 26.10), (.20, 26.24), (.20, 26.32), (-.3, 26.42)], closed=True, smooth=False, **DU)
    if lmlib.GROB:
        g.poly(S, [(x, 26.40, z) for x, z in quadrat(c[0], c[1], .5)], n=(0, 1, 0), **DU)
        return
    g.poly(EI, [(x, 26.36, z) for x, z in quadrat(c[0], c[1], .45)], n=(0, 1, 0), **ZK)
    gr, g.grp = g.grp, 'nah'
    for a in (45, 135):                                                                         # grüner Bügel aus Kupfer
        u = np.array([math.cos(math.radians(a)), math.sin(math.radians(a))]) * .52
        g.tube(KG, [(c[0] + u[0] * math.cos(t), 26.36 + .52 * math.sin(t), c[1] + u[1] * math.cos(t)) for t in np.linspace(0, math.pi, 11)], .045, 5, ash=0, age=.4)
    g.lathe(KG, c, [(0, 26.82), (.09, 26.88), (.06, 26.98), (.12, 27.12), (0, 27.28)], 8, ash=0, age=.4)
    g.grp = gr


# ---------------------------------------------------------------- Turm
def boeschung(g, V, Z, k=dict(ash=1.0, age=.66)):
    """ausgestellter Mauerfuß entlang des offenen Linienzugs V, Z = [(Ausladung, Höhe)] von unten nach oben"""
    for (o, y), (p, z) in zip(Z[:-1], Z[1:]):
        A, B = versetzt(V, o), versetzt(V, p)
        for i in range(len(V) - 1):
            n = (-(V[i + 1][1] - V[i][1]), .02, V[i + 1][0] - V[i][0])
            fuge(g, S, [(A[i][0], y, A[i][1]), (A[i + 1][0], y, A[i + 1][1]), (B[i + 1][0], z, B[i + 1][1]), (B[i][0], z, B[i][1])], n, **k)
        for i, j in ((0, 1), (-1, -2)):
            t = np.subtract(V[i], V[j])
            fuge(g, S, [(V[i][0], y, V[i][1]), (A[i][0], y, A[i][1]), (B[i][0], z, B[i][1]), (V[i][0], z, V[i][1])], (t[0], .001, t[1]), **k)


def turm(g, L):
    w = L['TF']
    m = TH + .02
    # Erdgeschoss
    O = [saalbogen(g, w, m, 3.65, 1.80, 4.60)]
    g.panel(w, 0, w.L, UK, 6.05, O, 0, S, **EK)
    g.rect(L['TN'], 5.9, TT, UK, 6.05, 0, S, **EK)
    g.rect(L['TS'], 0, .75, UK, 6.05, 0, S, **EK)
    Z = [(.62, UK), (.44, .45), (.27, 1.20), (.13, 2.0), (.04, 2.7), (.0, 2.9)]
    if lmlib.GROB:
        Z = [Z[0], Z[2], Z[5]]
    n, s = L['TN'], L['TS']
    boeschung(g, [n.xz(5.96, 0), TQ[0], w.xz(1.12, 0)], Z)
    boeschung(g, [w.xz(w.L - 1.12, 0), TQ[1], s.xz(.70, 0)], Z)
    v = Wand([w.xz(0, .10), w.xz(w.L, .10)])
    U = [keller(g, v, x, 0, 1.0, .40, .92) for x in (2.45, 5.18)]
    g.panel(v, 1.1, w.L - 1.1, UK, 1.55, U, 0, S, **dict(ash=1.0, age=.66))
    g.sweep(S, [(1.1, 0), (w.L - 1.1, 0)], [(.10, 1.52), (.14, 1.54), (.14, 1.64), (0, 1.72)], w=w, smooth=False, **DU)
    # Schaft
    O = [steinfenster(g, w, m, 3.40, 7.00, 9.54, 3, [(8.52, 8.74)], pf=.20, rand=.28)]
    O.append(steinfenster(g, w, m, 2.64, 11.45, 14.32, 3, [(12.44, 12.62), (13.42, 13.58)], pf=.17, rand=.26, bank=True))
    giebelchen(g, w, m, 1.96, 14.98, 16.62, True)
    O += bogenreihe(g, w, m, 17.80, 19.74, 3.04, 3, .04, .38, .22, bank=False)
    if not lmlib.GROB:
        gr, g.grp = g.grp, 'nah'
        for q in (-1, 1):                                                                       # Säulchen der Drillingsbogen
            g.lathe(S, w.xz(m + q * .57, .06), [(.10, 17.8), (.07, 18.0), (.07, 19.46), (.13, 19.70), (.13, 19.78)], 8, **SK)
        g.grp = gr
    balkon(g, w, m, 2.02, 17.45, 18.50, 0, [m + q for q in (-1.74, -.58, .58, 1.74)], tief=1.30, kons=.70)
    g.panel(w, 0, w.L, 6.05, 21.35, O, 0, P, **PK)
    for s, q in ((0, 1), (w.L, -1)):
        eckquader(g, w, s, q, 6.35, 21.3, .52, .75 if q > 0 else .52, 1.10 if q > 0 else .85)
        quaderstreifen(g, w, *sorted((s, s + q * .75)), 6.3, 21.3)
    for n_, y0 in (('TN', 14.0), ('TS', 5.9), ('TR', 15.0)):
        v = L[n_]
        O = []
        if n_ == 'TS':
            O.append(steinfenster(g, v, 1.45, .50, 16.55, 17.75, 1, rand=.14, sturz=.14, fuss=.10, ohr=False))
        if n_ == 'TN':
            O.append(steinfenster(g, v, 5.55, .50, 16.55, 17.75, 1, rand=.14, sturz=.14, fuss=.10, ohr=False))
        if n_ == 'TN':
            g.rect(v, 5.85, v.L, 6.05, 14.0, 0, P, **PK)
        if n_ == 'TS':
            g.rect(v, 0, .8, 6.05, 14.0, 0, P, **PK)
            y0 = 14.0
        g.panel(v, 0, v.L, y0, 21.35, O, 0, P, **PK)
        kragbogen(g, v)
        s, q = (v.L, -1) if n_ == 'TN' else (0, 1)
        if n_ != 'TR':
            eckquader(g, v, s, q, 6.35, 19.8, .52, .60, .90)
    # Architrav, Fries und Hauptgesims
    pa = [(0, 21.28), (.05, 21.30), (.05, 21.40), (.09, 21.42), (.09, 21.54), (.15, 21.60), (.15, 21.68), (.05, 21.70)]
    g.sweep(S, TQ, pa if not lmlib.GROB else [pa[0], pa[4], pa[7]], closed=True, smooth=False, **SK)
    g.sweep(S, TQ, [(.05, 21.68), (.05, 22.26)], closed=True, smooth=False, **SK)
    pr = [(.05, 22.20), (.13, 22.22), (.15, 22.32), (.26, 22.40), (.28, 22.48), (.42, 22.54), (.46, 22.62), (.54, 22.72), (.54, 22.80), (.40, 22.84), (-.75, 22.90)]
    g.sweep(S, TQ, pr if not lmlib.GROB else [pr[0], pr[3], pr[7], pr[8], pr[10]], closed=True, smooth=False, **SK)
    if not lmlib.GROB:
        for q in (-1, 1):                                                                       # Verkröpfung über den Pilastern des Uhrengeschosses
            x = m + q * 2.28
            g.box(w, x - .36, x + .36, 21.72, 22.24, .05, .10, S, faces='flrb', **SK)
            g.scheibe(w, x, 22.0, [(.17, .10), (.14, .18), (0, .22)], 9, S, **DU)
            g.sweep(S, [(x - .40, 0), (x - .40, .16), (x + .40, .16), (x + .40, 0)], pr[:10], w=w, smooth=False, caps=True, **SK)
        for a, b in ((.25, 1.05), (2.05, 3.65), (3.95, 5.55), (6.55, 7.35)):
            tafel(g, w, a, b, 21.78, 22.16, .05, SK, 0)
    turmgiebel(g, w, m)
    turmdach(g)
    dachreiter(g)
    standbild(g, L['TN'])


def kragbogen(g, w):
    """Blendbogen auf Konsolen, die das Hauptgesims an den Turmseiten vortragen"""
    if lmlib.FLACH:
        g.box(w, 0, w.L, 20.6, 21.34, 0, .18, S, faces='fb', **SK)
        return
    n, r = 4, .53
    X = [1.07 + 1.43 * i if w.L < 7.2 else w.L * (i + .5) / 5 for i in range(n if w.L < 7.2 else 5)]
    O = [Op(x, 2 * r, 20.05, 20.55, 'arch', n=12) for x in X]
    g.panel(w, 0, w.L, 20.05, 21.34, O, .20, P, **PK)
    for o in O:
        g.sweep(P, [(o.a, o.y0)] + o.contour(w.ds)[1:-1] + [(o.b, o.y0)], [(0, .20), (0, -.01)], w=w, plane='v', **PK)
    S0 = [0] + [q for o in O for q in (o.a, o.b)] + [w.L]
    for s, q in ((0, -1), (w.L, 1)):                                                             # Stirnseiten der Vorkragung
        g.poly(S, [punkt(w, s, 20.05, 0), punkt(w, s, 20.05, .20), punkt(w, s, 21.34, .20), punkt(w, s, 21.34, 0)], n=tuple(np.array([w.t[0][0], 0, w.t[0][1]]) * q), **SK)
    for a, b in zip(S0[::2], S0[1::2]):
        g.sweep(S, [(a, 0), (b, 0)], [(0, 19.62), (.06, 19.68), (.10, 19.84), (.20, 19.94), (.23, 20.0), (.23, 20.08), (0, 20.09)], w=w, caps=True, smooth=False, **SK)


def turmgiebel(g, w, m):
    """Uhrengeschoss, Fenstergeschoss und Giebeldreieck vor dem Turmdach"""
    kk = dict(k=SK, dick=.55)
    F = glatt([(3.88, 22.88), (3.86, 23.30), (3.66, 23.68), (3.36, 24.05), (2.98, 24.60), (2.68, 25.18), (2.54, 25.50), (2.52, 25.92)], 2)
    stufe(g, w, m, F, 22.8, (), .5, P, PK, .17)
    flanken(g, w, m, F, 2.3, 22.9, XU)
    y, c = 24.12, m - .06
    if not lmlib.FLACH:                                                                         # quadratisches Zifferblatt in Steinrahmen
        platte(g, w, [(c - 1.20, y + 1.20), (c + 1.20, y + 1.20), (c + 1.20, y - 1.20), (c - 1.20, y - 1.20)], 0, .07, S, **SK)
        platte(g, w, [(c - .86, y + .86), (c + .86, y + .86), (c + .86, y - .86), (c - .86, y - .86)], .06, .085, 'Zifferblatt', **ZK)
        if not lmlib.GROB:
            g.sweep(S, [(c - .92, y - .92), (c - .92, y + .92), (c + .92, y + .92), (c + .92, y - .92)], [(.08, .06), (.06, .14), (-.04, .12), (-.06, .08)], w=w, plane='v', closed=True, smooth=False, **DU)
            gr, g.grp = g.grp, 'nah'
            for q in (-1, 1):
                for r in (-1, 1):
                    ranke(g, w, spirale((c + q * .72, y + r * .72), .10, 45, .9 * q * r, 8), .085, .022, mat=EI, k=ZK)
            g.grp = gr
    if lmlib.FLACH:
        g.rect(w, c - .86, c + .86, y - .86, y + .86, .08, 'Zifferblatt', **ZK)
    else:
        uhrblatt(g, Wand([w.xz(0, .07), w.xz(w.L, .07)]), c, y, .80, (9.6, 6.3))
    for q in (-1, 1):
        pilaster(g, w, m + q * 2.20, .23, 22.95, 25.90, .12, DU)
        volute(g, w, m, q, 2.80, 24.72, .24)
        if not lmlib.GROB:
            laubwerk(g, w, lambda s, y_, q=q: 2.52 < (s - m) * q < 3.55 - max(0, y_ - 23.5) * .7 and y_ < 24.3, *sorted((m + q * 2.5, m + q * 3.7)), 23.05, 24.4, .0, .19, .20, 61 + q, DU, .08)
            g.box(w, m + q * .95 - .30, m + q * .95 + .30, 25.55, 25.85, 0, .14, S, faces='flrb', **SK)
    m -= .10                                                                                    # der Aufsatz sitzt nach den Fotos etwas links der Turmmitte
    gesims(g, [(m - 2.80, .02), (m + 2.80, .02)], 26.62, .40, .72, w=w, **kk)
    O = [steinfenster(g, w, m, 1.02, 26.78, 27.94, 1, rand=.18, sturz=.18, fuss=.08, ohr=False)]
    F = glatt([(2.36, 26.58), (2.34, 27.08), (2.08, 27.50), (1.72, 27.95), (1.48, 28.25), (1.38, 28.62)], 2)
    stufe(g, w, m, F, 26.5, O, .5, P, PK, .15)
    flanken(g, w, m, F, 1.1, 26.6, XU)
    for q in (-1, 1):
        pilaster(g, w, m + q * 1.06, .16, 26.66, 28.62, .10, DU)
        volute(g, w, m, q, 1.56, 27.78, .20)
        kugelpfosten(g, w.xz(m + q * 2.46, -.2), 26.62, .15)
    gesims(g, [(m - 1.50, .02), (m + 1.50, .02)], 29.18, .36, .58, w=w, **kk)
    dreieck(g, w, m, 1.08, 29.18, 30.90, .5, S, SK, 32.25)
    if not lmlib.GROB:                                                                          # Muschel im Giebelfeld
        gr, g.grp = g.grp, 'nah'
        for i in range(-4, 5):
            a = i * .33
            l = min(1.02, .66 / max(.01, abs(math.sin(a)) + .62 * math.cos(a)))
            g.tube(S, [punkt(w, m + math.sin(a) * .10, 29.30 + math.cos(a) * .08, .03), punkt(w, m + math.sin(a) * l, 29.30 + math.cos(a) * l, .02)], [.035, .075], 5, **DU)
        g.grp = gr
    # Dachkörper zwischen Giebel und Turmdach
    P_ = lambda s, y_, d: punkt(w, s, y_, d)
    for half, y0, y1, d in ((2.55, 22.8, 26.35, -1.75), (1.30, 26.3, 28.9, -2.45)):
        for q in (-1, 1):
            s = m + q * half
            g_poly(g, P, [P_(s, y0, -.45), P_(s, y1, -.45), P_(s, y1, d), P_(s, y0, d)], np.subtract(w.xz(1, 0), w.xz(0, 0)) * q, **PK)
        if half > 2:
            g.poly(K, [P_(m - half - .05, y1, -.4), P_(m + half + .05, y1, -.4), P_(m + half + .05, y1, d), P_(m - half - .05, y1, d)], n=(0, 1, 0), **KK)
        else:
            for q in (-1, 1):
                g.dach(T, [P_(m, 30.30, -.45), P_(m + q * (half + .12), 28.86, -.45), P_(m + q * (half + .12), 28.86, d - .1), P_(m, 30.30, d - .2)], **TK)


def turmdach(g):
    """steiles Walmdach mit First parallel zur Front"""
    e, f = TH + .30, 1.62
    A = [(e, .50), (-e, .50), (-e, TT + .30), (e, TT + .30)]
    M_ = [(e - .42, .76), (-e + .42, .76), (-e + .42, TT - .24), (e - .42, TT - .24)]                  # leichter Knick über der Traufe
    F = [(f, 3.45), (-f, 3.45)]
    y0, ym, y1 = 22.80, 24.05, 34.42
    pt = lambda q, y: (tp(*q)[0], y, tp(*q)[1])
    for i in range(4):
        j = (i + 1) % 4
        g.dach(T, [pt(A[i], y0), pt(A[j], y0), pt(M_[j], ym), pt(M_[i], ym)], **TK)
    for V in ([pt(M_[0], ym), pt(M_[1], ym), pt(F[1], y1), pt(F[0], y1)], [pt(M_[1], ym), pt(M_[2], ym), pt(F[1], y1)], [pt(M_[2], ym), pt(M_[3], ym), pt(F[0], y1), pt(F[1], y1)], [pt(M_[3], ym), pt(M_[0], ym), pt(F[0], y1)]):
        g.dach(T, V, **TK)
    if lmlib.GROB:
        return
    for i, j in ((0, 0), (1, 1), (2, 1), (3, 0)):
        g.tube(T, [pt(A[i], y0 + .03), pt(M_[i], ym + .03), pt(F[j], y1 + .03)], .11, 6, **TK)
    g.tube(T, [pt(F[0], y1 + .04), pt(F[1], y1 + .04)], .12, 6, **TK)
    for q in F:
        c = tp(*q)
        g.lathe(K, c, [(.15, y1 - .1), (.12, y1 + .1), (.05, y1 + .3), (.03, y1 + .75)], 7, **KK)
        kugel(g, c, y1 + .86, .13, 'Gold', 10)
        lilie(g, c, y1 + 1.0, y1 + 1.95, .36, 'Gold')


def okt_t(r):
    """Achteck um die Turmachse, eine Seite zur Front, r = Inkreis"""
    q = r / math.cos(math.pi / 8)
    a = math.atan2(TN[1], TN[0]) + math.pi / 8
    return [(TA[0] + q * math.cos(a - math.pi / 4 * i), TA[1] + q * math.sin(a - math.pi / 4 * i)) for i in range(8)]


def dachreiter(g):
    """achteckiger Blechschaft, offene Laterne, geschweifte Haube, Spitze mit Kugel und Wetterfahne"""
    for (a, y), (b, z) in zip([(1.12, 28.6), (.94, 31.0), (.89, 33.0)], [(.94, 31.0), (.89, 33.0), (.89, 35.44)]):
        absatz(g, K, okt_t(a), y, okt_t(b), z, **KK)
    g.sweep(K, okt_t(.89), [(0, 35.30), (.05, 35.34), (.08, 35.52), (.18, 35.68), (.20, 35.82), (.02, 35.98), (-.15, 36.02)], closed=True, smooth=False, **KK)
    r = .80
    for w in seiten(okt_t(r)):
        if lmlib.FLACH:
            g.rect(w, 0, w.L, 35.9, 37.7, 0, K, **KK)
            g.rect(w, .14, w.L - .14, 36.4, 37.4, .03, GL, **ZK)
            continue
        o = Op(w.L / 2, w.L - .26, 36.42, 37.42 - (w.L - .26) / 2, 'arch', n=8)
        g.panel(w, 0, w.L, 35.95, 37.70, [o], 0, K, **KK)
        g.sweep(K, o.contour(w.ds), [(0, 0), (0, -.12)], w=w, plane='v', **KK)
        g.box(w, o.a, o.b, 36.30, 36.42, -.12, .04, K, faces='ftk', **KK)
        v = Wand([w.xz(w.L, -.12), w.xz(0, -.12)])
        g.panel(v, .05, v.L - .05, 35.95, 37.70, [Op(v.L / 2, o.w, o.y0, o.y1, 'arch', n=8)], 0, K, **KK)
    if not lmlib.FLACH:
        g.poly(K, [(x, 36.10, z) for x, z in okt_t(r - .02)], n=(0, 1, 0), **KK)
        g.poly(K, [(x, 37.66, z) for x, z in okt_t(r - .02)], n=(0, -1, 0), **KK)
    g.sweep(K, okt_t(r), [(0, 37.44), (.05, 37.48), (.08, 37.62), (.24, 37.76), (.30, 37.86), (.30, 37.96), (.10, 38.04)], closed=True, smooth=False, **KK)
    N = [(.80, 38.0), (.80, 38.12), (.74, 38.36), (.60, 38.62), (.42, 38.84), (.31, 39.04), (.24, 39.34), (.19, 39.8), (.13, 40.7), (.05, 42.3)]
    if lmlib.GROB:
        N = [N[i] for i in (0, 2, 5, 9)]
    for (a, y), (b, z) in zip(N[:-1], N[1:]):
        absatz(g, K, okt_t(a), y, okt_t(b), z, **KK)
    kugel(g, TA, 42.46, .17 if not lmlib.GROB else .24, 'Gold', 12)
    if lmlib.GROB:
        fernprofil(g, 'Gold', TA, [(.04, 42.6), (.03, 44.6)], 4, **ZK)
        return
    for i, (x, z) in enumerate(okt_t(.80)):                                                      # Grate der Haube
        g.tube(K, [(okt_t(a)[i][0], y, okt_t(a)[i][1]) for a, y in N[:8]], .025, 4, **KK)
    g.tube('Gold', [(TA[0], 42.6, TA[1]), (TA[0], 45.10, TA[1])], [.024, .008], 5, **ZK)
    u = np.array([math.cos(.5), math.sin(.5)])
    for q in (-1, 1):                                                                           # Wetterfahne nach den Fotos: Pfeil mit langer Zunge
        w = Wand([(TA[0] - q * u[0] - u[1] * .012 * q, TA[1] - q * u[1] + u[0] * .012 * q), (TA[0] + q * u[0] - u[1] * .012 * q, TA[1] + q * u[1] + u[0] * .012 * q)])
        V = [(1 + q * a, 43.75 + b) for a, b in ((-.72, .10), (-.12, .13), (.30, .06), (.62, .05), (.62, -.05), (.30, -.05), (-.12, -.09), (-.72, -.12), (-.55, .0))]
        flaeche(g, w, V if q > 0 else V[::-1], 0, 'Gold', **ZK)


def standbild(g, w):
    """gerüsteter Krieger unter grünem Baldachin an der Turmecke, nur als Andeutung"""
    s, d = 6.42, .42
    c = w.xz(s, d)
    if lmlib.GROB:
        if not lmlib.FLACH:
            fernprofil(g, S, c, [(.10, 5.2), (.45, 6.0), (.30, 6.3), (.32, 7.8), (.0, 8.5)], 6, **XU)
            fernprofil(g, KG, c, [(.55, 9.1), (.45, 9.5), (0, 10.0)], 6, ash=0, age=.35)
        return
    gr, g.grp = g.grp, 'nah'
    g.lathe(S, c, [(0, 5.10), (.08, 5.16), (.14, 5.34), (.10, 5.44), (.26, 5.56), (.44, 5.74), (.50, 5.92), (.46, 6.02), (.54, 6.10), (.54, 6.22), (0, 6.24)], 14, **DU)
    k = dict(ash=0, age=.30)
    P_ = lambda a, y, e: punkt(w, s + a, y, d + e)
    for q in (-1, 1):
        g.tube(S, [P_(q * .16, 6.22, .04), P_(q * .16, 6.62, .05), P_(q * .13, 7.05, .02), P_(q * .09, 7.35, 0)], [.10, .085, .12, .14], 8, **k)
        g.tube(S, [P_(q * .16, 6.27, .04), P_(q * .19, 6.27, .20), P_(q * .20, 6.25, .28)], [.08, .07, .02], 6, **k)
    g.lathe(S, c, [(.24, 7.05), (.25, 7.20), (.20, 7.40), (.19, 7.52), (.26, 7.85), (.24, 8.02), (.10, 8.12), (.09, 8.18)], 12, **k)
    g.lathe(S, w.xz(s, d + .02), [(0, 8.12), (.10, 8.16), (.13, 8.30), (.16, 8.36), (.16, 8.40), (.12, 8.50), (0, 8.60)], 10, **k)
    g.tube(S, [P_(-.24, 7.95, 0), P_(-.44, 7.85, .10), P_(-.46, 8.15, .22), P_(-.44, 8.30, .24)], [.08, .075, .06, .04], 7, **k)
    g.tube(S, [P_(.24, 7.95, 0), P_(.42, 7.70, .08), P_(.30, 7.46, .24), P_(.22, 7.44, .26)], [.08, .075, .06, .04], 7, **k)
    g.tube(EI, [P_(-.40, 6.24, .24), P_(-.48, 8.95, .24)], .018, 5, **ZK)
    for i in range(6):                                                                          # Umhang
        x = -.30 + .12 * i
        g.tube(S, [P_(x * .8, 7.95, -.14), P_(x * 1.1, 7.2, -.20), P_(x * 1.35, 6.35, -.16)], [.05, .075, .06], 6, **k)
    g.box(w, s - .34, s + .34, 6.22, 6.34, d - .30, d + .30, S, faces='flrt', c=.05, **k)
    # Baldachin
    b = w.xz(s, d - .05)
    g.lathe(S, b, [(0, 8.74), (.12, 8.76), (.20, 8.90), (.42, 9.04), (.50, 9.10), (.52, 9.20), (0, 9.22)], 12, **SK)
    g.lathe(KG, b, [(.58, 9.18), (.58, 9.24), (.50, 9.34), (.44, 9.56), (.34, 9.76), (.16, 9.90), (.06, 9.98), (.05, 10.14), (.11, 10.22), (.11, 10.32), (0, 10.42)], 12, ash=0, age=.35)
    g.grp = gr


# ---------------------------------------------------------------- Flügel an der Chemnitzer Straße
def westfront(g, L):
    w = L['WB']
    s0, s1 = bs(.53), bs(4.76)
    O = [saalbogen(g, w, bs(9.25), 3.70, 1.45, 4.32, 2.80)]
    g.panel(w, 0, w.L, UK, 6.05, O, 0, S, **EK)
    v = Wand([w.xz(0, .08), w.xz(w.L, .08)])
    g.panel(v, bs(5.6), w.L + .08, UK, 1.24, [keller(g, v, bs(x), 0, 1.0, .10, .72) for x in (8.2, 10.4)], 0, BR, **EK)
    g.sweep(S, [(bs(5.6), 0), (w.L, 0), (w.L, -6)], [(.08, 1.20), (.13, 1.22), (.13, 1.32), (0, 1.40)], w=w, smooth=False, **DU)
    O = [steinfenster(g, w, bs(s), 1.12, 6.98, 9.50, 1) for s in (7.80, 10.92)]
    for s in (7.65, 10.52):
        O.append(steinfenster(g, w, bs(s), 1.12, 11.40, 13.33, 1))
        giebelchen(g, w, bs(s), .98, 14.02, 15.18)
    O.append(steinfenster(g, w, bs(2.75), 2.05, 11.40, 13.33, 2))
    giebelwand(g, w, [(0, 15.55), (bs(11.95), 15.55), (bs(11.95) + .001, 15.30), (w.L, 14.30)], 6.05, O, 0, P, **PK)
    eckquader(g, w, w.L, -1, 6.35, 14.3)
    tafel(g, w, bs(1.55), bs(3.95), 14.05, 15.10, 0, SK, 0)
    if not lmlib.GROB:
        wappen(g, w, bs(2.75), 14.56, .9, .8, .03, DU)
        laubwerk(g, w, lambda s, y: .45 < abs(s - bs(2.75)) < 1.08 and abs(y - 14.57) < .40, bs(1.6), bs(3.9), 14.1, 15.05, .03, .17, .18, 71, DU, .05)
    erker_west(g, w, s0, s1)
    gaube(g, w, bs(3.20))


def erker_west(g, w, s0, s1):
    """Erker über offener Eingangslaube"""
    m, h, t = (s0 + s1) / 2, (s1 - s0) / 2, 1.46
    R = [w.xz(s0, 0), w.xz(s0, t), w.xz(s1, t), w.xz(s1, 0)]
    W3 = seiten_offen(R)
    for i, u in enumerate(W3):
        if i == 1:
            o = Op(u.L / 2, 3.10, UK, 3.42, 'seg', rise=1.05, n=14)
        else:
            o = Op(u.L / 2, .82, UK, 3.42, 'arch', n=10)
        if lmlib.FLACH:
            g.rect(u, 0, u.L, UK, 6.05, 0, S, **EK)
            g.rect(u, u.L * .2, u.L * .8, .9, 4.0, .03, EI, ash=0, age=.8)
        else:
            g.panel(u, 0, u.L, 2.9, 6.05, [Op(o.c, o.w, 2.9, o.y1, o.kind, rise=o.rise if o.kind == 'seg' else None, n=o.n)], 0, S, **EK)
            C = [(o.a, 2.9)] + o.contour(w.ds)[1:-1] + [(o.b, 2.9)]
            g.sweep(S, C, [(0, 0), (0, -.34)], w=u, plane='v', **SK)
            v = Wand([u.xz(u.L, -.34), u.xz(0, -.34)])
            g.panel(v, .34 if i == 1 else 0, v.L - (.34 if i == 1 else 0), 2.9, 5.6, [Op(v.L - o.c, o.w, 2.9, o.y1, o.kind, rise=o.rise if o.kind == 'seg' else None, n=o.n)], 0, S, **EK)
            for a, b in ((0, o.a), (o.b, u.L)):                                                   # Kämpferunterseite
                g.poly(S, [punkt(u, a, 2.9, 0), punkt(u, b, 2.9, 0), punkt(u, b, 2.9, -.34), punkt(u, a, 2.9, -.34)], n=(0, -1, 0), **SK)
            if not lmlib.GROB and i == 1:
                platte(g, u, [(o.c - .22, 5.10), (o.c + .22, 5.10), (o.c + .14, 4.36), (o.c - .14, 4.36)], 0, .20, S, **DU)
    if not lmlib.FLACH:
        g.poly(S, [(x, 5.55, z) for x, z in R], n=(0, -1, 0), **SK)
        X = [(s0 + .26, t - .26), (s1 - .26, t - .26), (s0 + .26, .20), (s1 - .26, .20)]
        for s, d in X:
            block(g, w, s - .30, s + .30, UK, .95, max(0, d - .30), d + .30, S, **DU)
            saeule(g, w.xz(s, d), 1.02, 2.84, .22, dict(ash=0, age=.44), 12)
        for d, y in ((t + .35, .23), (t + .02, .46), (t - .30, .69)):                              # Stufen und Boden
            U = [w.xz(s0 - (d - t) - .1, 0), w.xz(s0 - (d - t) - .1, d), w.xz(s1 + (d - t) + .1, d), w.xz(s1 + (d - t) + .1, 0)]
            for v in seiten_offen(U):
                g.rect(v, 0, v.L, UK, y, 0, 'StufenSand', **SK)
            g.poly('StufenSand', [(x, y, z) for x, z in U], n=(0, 1, 0), **SK)
        g.rect(w, m - .75, m + .75, .7, 3.3, .02, 'TuerBraun', ash=0, age=.7)
        if not lmlib.GROB:
            g.sweep(S, [(m - .75, .7), (m - .75, 3.3), (m + .75, 3.3), (m + .75, .7)], [(.24, 0), (.22, .12), (0, .10), (0, .02)], w=w, plane='v', smooth=False, **SK)
            for q in (-1, 1):
                for y0, y1 in ((.85, 1.6), (1.75, 3.15)):
                    l, r = sorted((m + q * .10, m + q * .64))
                    platte(g, w, [(l, y1), (r, y1), (r, y0), (l, y0)], .02, .055, 'TuerBraun', ash=0, age=.8)
    # Erkergeschoss
    for i, u in enumerate(W3):
        O = []
        if i == 1:
            for q in (-1, 0, 1):
                for y0, y1 in ((6.98, 8.24), (8.56, 9.22)):
                    O.append(licht(g, u, flachop(u.L / 2 + q * 1.16, .76, y0, y1), 0, .26, .05, 2, 1))
        else:
            for y0, y1 in ((6.98, 8.24), (8.56, 9.22)):
                O.append(licht(g, u, flachop(u.L / 2 + (.10 if i == 0 else -.10), .62, y0, y1), 0, .26, .05, 1, 1))
        g.panel(u, 0, u.L, 6.05, 10.45, O, 0, S, **dict(ash=0, age=.36))
        if not lmlib.GROB:
            for a, b in ((.03, .30), (u.L - .30, u.L - .03)):
                if (i == 0 and a < .1) or (i == 2 and a > .1):
                    continue
                pilaster(g, u, (a + b) / 2, .13, 6.92, 9.50, .07)
            tafel(g, u, .30, u.L - .30, 9.86, 10.16, 0, SK, 81 + i)
            tafel(g, u, .30, u.L - .30, 6.42, 6.72, 0)
    for y, a, h in ((6.92, .09, .16), (9.78, .10, .24)):
        gesims(g, R, y, a, h, caps=False, k=SK)
    g.sweep(S, R, [(0, 10.20), (.06, 10.24), (.08, 10.36), (.20, 10.46), (.26, 10.58), (.26, 10.66), (0, 10.70)], smooth=False, **SK)
    q = .36
    A = [punkt(w, s0 - q, 10.64, .0), punkt(w, s0 - q, 10.64, t + q), punkt(w, s1 + q, 10.64, t + q), punkt(w, s1 + q, 10.64, .0)]
    B = [punkt(w, s0 + .95, 11.32, .02), punkt(w, s1 - .95, 11.32, .02)]
    for V in ([A[1], A[2], B[1], B[0]], [A[0], A[1], B[0]], [A[2], A[3], B[1]]):
        g.dach(T, V, **TK)
    g.sweep(K, [w.xz(s0, 0), w.xz(s0, t), w.xz(s1, t), w.xz(s1, 0)], [(.20, 10.56), (q + .02, 10.58), (q + .04, 10.66), (.2, 10.67)], smooth=False, caps=True, **KK)


def zwerchgiebel(g, w, m, a, b):
    """Giebelgeschoss mit Fensterpaar, darüber Rundfenster zwischen Voluten und Dreiecksgiebel; a, b = Laufmaße der Wandkanten"""
    O = [steinfenster(g, w, m, 2.06, 16.20, 18.02, 2, pf=.16, rand=.20, sturz=.20, fuss=.10)]
    g.panel(w, a, b, 15.5, 18.95, O, 0, P, **PK)
    for s in (a + .17, b - .17):
        pilaster(g, w, s, .16, 16.02, 18.58, .08)
    o = Op(m, .84, 19.50, 20.34, 'oval', n=18)
    if lmlib.FLACH:
        g.fenster(w, o, .14, .02, None, S, GL, 2, 2, .04, .05, H, **SK)
    e = Op(m, 1.24, 19.30, 20.54, 'oval', n=18)
    if not lmlib.FLACH:
        g.sweep(S, o.contour(w.ds), [(.20, 0), (.18, .07), (.06, .08), (0, -.08)], w=w, plane='v', closed=True, **SK)
        g.fenster(w, o, .14, -.08, None, S, GL, 2, 2, .04, .05, H, **SK)
    F = glatt([(2.68, 19.06), (2.62, 19.48), (2.30, 20.02), (1.92, 20.42), (1.76, 20.74), (1.66, 21.02)], 2)
    stufe(g, w, m, F, 19.0, [e] if not lmlib.FLACH else [], .45)
    flanken(g, w, m, F, 1.5, 19.1, DU)
    for q in (-1, 1):
        pilaster(g, w, m + q * 1.44, .16, 19.12, 21.0)
        volute(g, w, m, q, 1.86, 20.50, .18)
    gesims(g, [(m - 1.62, .02), (m + 1.62, .02)], 21.40, .30, .42, w=w, k=SK, dick=.5)
    dreieck(g, w, m, 1.72, 21.40, 23.0, y2=24.0)


def eckgiebel(g, L):
    """beide Zwerchgiebel und die schräge Ecke mit der Kartusche"""
    zwerchgiebel(g, L['WB'], bs(8.92), bs(6.0), bs(11.95))
    zwerchgiebel(g, L['SB'], 3.80, .90, 6.65)
    f = Wand([CW, CS])
    g.panel(f, 0, f.L, 15.28, 18.95, (), 0, S, **QK)
    g.dach(S, [(CW[0], 15.29, CW[1]), (CS[0], 15.29, CS[1]), (CE[0], 14.29, CE[1])], **DU)       # Übergang zur vollen Ecke
    if not lmlib.GROB:
        m = f.L / 2
        wappen(g, f, m, 17.35, 1.55, 1.95, .02, XU)
        for s in (.07, f.L - .07):
            pilaster(g, f, s, .07, 16.05, 18.58, .07)
        gr, g.grp = g.grp, 'nah'
        g.lathe(S, f.xz(m, .02), [(0, 14.55), (.14, 14.7), (.30, 15.0), (.42, 15.28)], 10, **DU)
        g.grp = gr
    Z = [bp(6.0, -1.8), bp(6.0, 0), CW, CS, sp(6.65, 0), sp(6.65, -1.8)]
    g.sweep(S, Z, [(0, 18.54), (.05, 18.56), (.07, 18.70), (.20, 18.84), (.30, 18.96), (.30, 19.06), (0, 19.14)], smooth=False, caps=True, **SK)
    g.poly(K, [(x, 19.10, z) for x, z in (CW, CS, sp(.90, -.9), bp(11.95, -.9))], n=(0, 1, 0), **KK)
    for c in (bp(11.80, -.18), sp(1.05, -.18), bp(6.2, -.2), sp(6.45, -.2)):
        kugelpfosten(g, c, 19.10, .19)
    for w, n in ((Wand([bp(6.0, -2.9), bp(6.0, 0)]), 0), (Wand([sp(6.65, 0), sp(6.65, -3.0)]), 1)):   # Wangen über dem Hauptdach
        g.rect(w, 0, w.L, 15.4, 18.9, 0, P, **PK)


def suedfront(g, L):
    """Giebelseite nach Süden. Erdgeschoss und Obergeschosse stehen hinter Bäumen, Achsen sind nach der Westseite angenommen"""
    w = L['SB']
    O = [saalbogen(g, w, 4.45, 3.50, 1.45, 4.32, 2.80)]
    g.panel(w, 0, w.L, UK, 6.05, O, 0, S, **EK)
    O = []
    for s in (2.35, 5.05):
        O += [steinfenster(g, w, s, 1.12, 6.98, 9.50, 1), steinfenster(g, w, s, 1.12, 11.40, 13.33, 1)]
        giebelchen(g, w, s, .98, 14.02, 15.18)
    giebelwand(g, w, [(0, 14.30), (.899, 15.30), (.90, 15.55), (w.L, 15.55)], 6.05, O, 0, P, **PK)
    eckquader(g, w, 0, 1, 6.35, 14.3)
    for n in ('SE', 'SR'):
        w = L[n]
        g.rect(w, 0, w.L, UK, 6.05, 0, S, **EK)
        O = [steinfenster(g, w, s, 1.12, y0, y1, 1) for s in (1.7, 4.4) for y0, y1 in ((6.98, 9.50), (11.40, 13.33))] if n == 'SR' else []
        g.panel(w, 0, w.L, 6.05, 15.55, O, 0, P, **PK)
    gaube(g, L['SR'], 2.95)
    # Treppenpavillon
    for i, w in enumerate(seiten(PV)):
        g.rect(w, 0, w.L, UH, 6.05, 0, S, **EK)
        O = []
        if i != 2:
            o = Op(w.L / 2, .86, 16.72, 17.58, 'oval', n=16)
            if lmlib.FLACH:
                o.flach = True
            else:
                g.sweep(S, o.contour(w.ds), [(.16, 0), (.14, .06), (0, -.08)], w=w, plane='v', closed=True, **SK)
                g.fenster(w, o, .12, -.08, None, S, GL, 2, 2, .04, .05, H, **SK)
                O.append(Op(w.L / 2, 1.18, 16.56, 17.74, 'oval', n=16))
            if i == 0:
                O += [steinfenster(g, w, w.L / 2, 1.0, y0, y1, 1) for y0, y1 in ((7.0, 9.4), (11.0, 13.2))]
        g.panel(w, 0, w.L, 6.05, 18.0, O, 0, P, **PK)
    gesims(g, PV + PV[:1], 6.29, .16, .32, caps=False, k=SK)
    g.sweep(S, PV, [(0, 15.92), (.06, 15.96), (.10, 16.12), (.20, 16.26), (.20, 16.34), (0, 16.42)], closed=True, smooth=False, **SK)
    g.sweep(S, PV, [(0, 17.72), (.06, 17.76), (.10, 17.92), (.26, 18.06), (.34, 18.18), (.34, 18.28), (-.3, 18.34)], closed=True, smooth=False, **SK)
    c = (-3.15, 9.92)                                                                           # Spitze nach DOM1 und Foto
    q = lambda f: [(c[0] + (x - c[0]) * f, c[1] + (z - c[1]) * f) for x, z in PV]
    N = [(1.18, 18.26), (1.09, 18.70), (.99, 19.30), (.88, 19.90), (.75, 20.45), (.58, 20.98), (.38, 21.45), (.17, 21.88)]
    if lmlib.GROB:
        N = [N[i] for i in (0, 3, 5, 7)]
    for (a, y), (b, z) in zip(N[:-1], N[1:]):
        absatz(g, T, q(a), y, q(b), z, **TK)
    absatz(g, K, q(.19), 21.84, q(.02), 22.50, **KK)
    if not lmlib.GROB:
        for i in range(4):
            g.tube(T, [(q(a)[i][0], y + .02, q(a)[i][1]) for a, y in N], .08, 5, **TK)
        kugel(g, c, 22.62, .16, 'Gold', 10)
        lilie(g, c, 22.78, 23.6, .32, 'Gold')


# ---------------------------------------------------------------- Hof
def hof(g, L):
    """Hofseite nach LoD2 und DOM1, Fensterteilung angenommen"""
    def seite(w, X, y1, ab=()):
        O = [o for s in X for o in (steinfenster(g, w, s, 1.10, 2.2, 4.3, 1, ohr=False), steinfenster(g, w, s, 1.10, 7.0, 9.3, 1, ohr=False), steinfenster(g, w, s, 1.10, 11.2, 13.1, 1, ohr=False))]
        for a, b in ab or ((0, w.L),):
            g.panel(w, a, b, UH, y1, [o for o in O if a < o.c < b], 0, P, **PK)
    w = L['HA']
    u = lambda x: x + 3.33
    seite(w, (1.6, 3.6, u(10.0), u(12.0), u(14.0)), 15.9, ((0, u(1.6)), (u(8.2), w.L)))
    seite(L['HB'], (1.9,), 16.05)
    seite(L['VW'], (1.6,), 16.6)
    seite(L['VE'], (1.6,), 16.6)
    seite(L['VS'], (1.3, 3.3, 5.3), 16.5)
    for V in ([(-3.33, ZR), (1.6, ZR)], [(8.2, ZR), (XE, ZR)], [(-4.28, 7.6), (-3.33, ZR)]):
        g.sweep(S, V, [(0, 15.05), (.08, 15.12), (.12, 15.30), (.26, 15.44), (.26, 15.54), (0, 15.6)], smooth=False, caps=True, **SK)
    g.sweep(S, [(1.6, ZR), (1.6, 7.15), (8.2, 7.15), (8.2, ZR)], [(0, 15.65), (.08, 15.72), (.12, 15.90), (.26, 16.04), (.26, 16.16), (0, 16.2)], smooth=False, caps=True, **SK)
    # Schornstein nach DOM1
    f = Wand([(-2.5, 1.3), (-1.6, 1.3)])
    block(g, f, 0, .9, 19.0, 24.15, -2.6, 0, P, **PK)
    g.sweep(S, [(-2.5, 1.3), (-1.6, 1.3), (-1.6, -1.3), (-2.5, -1.3)], [(0, 23.7), (.08, 23.78), (.08, 23.98), (0, 24.1), (-.2, 24.16)], closed=True, smooth=False, **DU)
    g.poly(EI, [(-2.5, 24.13, 1.3), (-1.6, 24.13, 1.3), (-1.6, 24.13, -1.3), (-2.5, 24.13, -1.3)], n=(0, 1, 0), **ZK)


# ---------------------------------------------------------------- Dächer
def ebene(p, n, y, m):
    """Dachfläche der Höhe y im Punkt p, steigt in Richtung n um m je Meter"""
    return m * n[0], m * n[1], y - m * (n[0] * p[0] + n[1] * p[1])


def dachkoerper():
    neg = lambda v: (-v[0], -v[1])
    af, ab = ebene((0, -3.1), (0, 1), 23.6, 1.12), ebene((0, -3.1), (0, -1), 23.6, 1.10)
    bf, bb = ebene(bp(0, -6.5), neg(BN), 23.5, 1.12), ebene(bp(0, -6.5), BN, 23.5, 1.12)
    hs = ebene(sp(0, -.60), neg(SN), 16.0, 1.12)
    wn, so = ebene(bp(8.85, 0), BD, 21.9, 1.05), ebene(sp(3.80, 0), neg(SD), 21.9, 1.05)        # beide Zwerchdächer stoßen im rechten Winkel zusammen
    A = [(JX + .15, ZA - .42), (15.30, ZA - .42), (15.30, ZR + .34), (-10.2, ZR + .34), (-10.2, -1.0)]
    A2 = [(JX + .15, ZA - .42), (15.30, ZA - .42), (15.30, -8.0), (JX + .15, -8.0)]
    B = [bp(-1.7, -.05), bp(11.6, -.05), bp(12.2, -.70), bp(12.2, -13.25), bp(-4.0, -13.25)]
    B2 = [bp(-1.7, .42), bp(6.0, .42), bp(6.0, -2.2), bp(-1.7, -2.2)]
    S2 = [sp(6.65, -.58), sp(13.0, -.58), sp(13.0, -3.0), sp(6.65, -3.0)]
    ZG = [(XG - 4.75, -9.8), (XG + 4.75, -9.8), (XG + 4.75, -2.0), (XG - 4.75, -2.0)]
    ZW = [bp(6.05, -.4), bp(11.95, -.4), bp(11.95, -7), bp(6.05, -7)]
    ZS = [sp(.92, -.4), sp(6.60, -.4), sp(6.60, -7), sp(.92, -7)]
    VB = [(1.25, -1.8), (8.55, -1.8), (8.55, 7.5), (1.25, 7.5)]
    return [(T, A, [af, ab, bf]), (T, A2, [ebene((0, ZA - .42), (0, 1), TR + .02, .69)]), (T, B, [bf, bb, af, hs]), (T, B2, [ebene(bp(0, .42), neg(BN), TR + .02, .69)]),
            (T, S2, [ebene(sp(0, -.58), neg(SN), TR + .02, .69)]),
            (T, ZG, [ebene((XG, 0), (1, 0), 23.45, 1.24), ebene((XG, 0), (-1, 0), 23.45, 1.24), ab]), (T, ZW, [wn, ebene(bp(8.85, 0), neg(BD), 21.9, 1.05), so]),
            (T, ZS, [ebene(sp(3.80, 0), SD, 21.9, 1.05), so, wn]),
            (T, VB, [ebene((1.25, 0), (1, 0), 16.2, 1.5), ebene((8.55, 0), (-1, 0), 16.2, 1.5), ebene((0, 7.5), (0, -1), 16.2, 1.6)])]


def frei_():
    return [[tp(u * (TH - .03), n) for u, n in ((1, .03), (-1, .03), (-1, TT - .03), (1, TT - .03))]]


def daecher(g, L):
    dachwerk(g, dachkoerper(), frei=frei_(), grat=T, r=.10, **TK)
    traufe(g, [bp(-1.40, 0), bp(6.0, 0), CW, CS, sp(6.65, 0)], 16.0)
    traufe(g, [sp(6.65, -1.0), sp(12.6, -1.0)])
    for w in (Wand([(.30, -9.9), (.30, -8.0)]), Wand([(9.80, -8.0), (9.80, -9.9)])):             # Wangen des Schaugiebels
        g.rect(w, 0, w.L, 15.6, 17.6, 0, P, **PK)
    # kleine Blechgaube mit Kegelhaube
    if lmlib.GROB:
        return
    gr, g.grp = g.grp, 'nah'
    c, y = (-1.90, -6.75), 19.45
    g.lathe(K, c, [(.52, y - .8), (.52, y + .55), (.66, y + .62), (.62, y + .74), (.30, y + 1.02), (.10, y + 1.35), (.03, y + 2.0)], 12, **KK)
    v = Wand([(c[0] + 1, c[1] - .53), (c[0] - 1, c[1] - .53)])
    g.scheibe(v, 1, y + .15, [(.32, -.05), (.32, .05), (.24, .05), (.24, .0)], 12, K, **KK)
    g.scheibe(v, 1, y + .15, [(.25, .01), (0, .011)], 12, GL, **ZK)
    g.grp = gr


def gurte(g, L):
    """Gurtgesims über dem Erdgeschoss rings um beide Straßenseiten"""
    V = [(13.70, ZA), (JX, ZA), TQ[0], TQ[1], B0, bp(.53, 0)]
    pr = [(0, 5.94), (.05, 5.96), (.07, 6.08), (.18, 6.14), (.20, 6.22), (.20, 6.28), (0, 6.36)] if not lmlib.FLACH else [(0, 5.90), (.32, 6.15), (0, 6.40)]
    R = [bp(.53, 1.46), bp(4.76, 1.46), bp(4.76, 0), CE, sp(6.65, 0), sp(6.65, -1.0), sp(12.6, -1.0)]
    g.sweep(S, V[:-1] + [bp(.53, 0)] + R, pr, smooth=False, caps=True, **DU)
    g.sweep(S, [(XE, ZR), (XE, -7.75)], pr, smooth=False, caps=True, **DU)


# ---------------------------------------------------------------- Zusammenbau
def kollision(g):
    g.kol([(XE, ZA), (JX, ZA), (-10.2, -1.0), (-10.2, ZR), (XE, ZR)], UK, 17.0)
    g.kol([bp(-1.5, 0), CE, sp(12.7, 0), (-3.3, ZR), (-6.0, -4.0)], UK, 17.0)
    g.kol(TQ, UK, 24.0)
    g.kol([tp(1.9, 1.7), tp(-1.9, 1.7), tp(-1.9, 5.2), tp(1.9, 5.2)], 24.0, 34.0)
    g.kol(okt_t(.9), 34.0, 38.0)
    g.kol(erkerring(0), 4.0, 16.2)
    g.kol(PV, UH, 19.0)
    g.kol([(1.6, ZR), (1.6, 7.15), (8.2, 7.15), (8.2, ZR)], UH, 17.0)


def steinfarbe(Q, N):
    """Werkstein: Erdgeschoss ocker mit dunklen Partien am Fuß, Giebel und Turmaufsatz stark geschwärzt"""
    y = Q[:, 1]
    a = .10 * np.sin(Q[:, 0] * 1.3 + y * .9) * np.sin(Q[:, 2] * 1.1 - y * .7)
    return a + .30 * np.clip((1.9 - y) / 1.6, 0, 1) + .10 * np.clip((y - 17) / 5, 0, 1) + .12 * np.clip((y - 23) / 6, 0, 1)


def putzfarbe(Q, N):
    return .08 * np.sin(Q[:, 0] * .5 + Q[:, 1] * .4) * np.sin(Q[:, 2] * .55 - Q[:, 1] * .35) + .07 * np.clip((Q[:, 1] - 19) / 6, 0, 1)


def umbenennen(g):
    for k in list(g.ch):
        n = (k[0], NAMEN.get(k[1], k[1])) if isinstance(k, tuple) else NAMEN.get(k, k)
        if n != k:
            g.ch.setdefault(n, []).extend(g.ch.pop(k))


def bau():
    g = Bau()
    L = waende_()
    nordfront(g, L)
    ostgiebel(g, L)
    eckerker(g)
    turm(g, L)
    westfront(g, L)
    suedfront(g, L)
    eckgiebel(g, L)
    hof(g, L)
    gurte(g, L)
    daecher(g, L)
    farbbild(g, S, steinfarbe)
    farbbild(g, P, putzfarbe)
    if not lmlib.GROB:
        kollision(g)
    umbenennen(g)
    return g


def umriss():
    """fernste Stufe: geschlossene Körper mit unter 1500 Dreiecken"""
    alt = lmlib.GROB, lmlib.FLACH
    lmlib.GROB, lmlib.FLACH = .02, True
    g, L = Bau(), waende_()
    NN, AS, AP, SW = dict(ash=0, age=.5), dict(ash=0, age=.42), dict(ash=0, age=.30), dict(ash=0, age=.72)

    def feld_(w, V, d, mat, **k):
        """ebene Fläche aus Punkten (Laufmaß, Höhe) vor der Wand w"""
        g_poly(g, mat, [punkt(w, s, y, d) for s, y in V], w.n[0], **k)

    def zug(V, y0, y1, mat=P, zu=False, **k):
        V = list(V) + ([V[0]] if zu else [])
        for a, b in zip(V[:-1], V[1:]):
            if math.dist(a, b) > .02:
                feld_(Wand([a, b]), [(0, y0), (math.dist(a, b), y0), (math.dist(a, b), y1), (0, y1)], 0, mat, **(k or (AS if mat == S else AP)))

    def kranz(V, pr, mat=S, zu=False, **k):
        g.sweep(mat, V, pr, closed=zu, caps=not zu, smooth=False, **(k or AS))

    def helm_(P_, y0, c, y1, r=0.0, mat=T, **k):
        n = len(P_)
        for i in range(n):
            a, b = P_[i], P_[(i + 1) % n]
            A_, B_ = ((c[0] + (p[0] - c[0]) * r, y1, c[1] + (p[1] - c[1]) * r) for p in (a, b))
            g.dach(mat, [(a[0], y0, a[1]), (b[0], y0, b[1]), B_, A_] if r else [(a[0], y0, a[1]), (b[0], y0, b[1]), (c[0], y1, c[1])], **(k or TK))

    def fenster_(w, X, y0, y1, b, rand=.24):
        for s in X:
            if rand:
                feld_(w, [(s - b / 2 - rand, y0 - .2), (s + b / 2 + rand, y0 - .2), (s + b / 2 + rand, y1 + .26), (s - b / 2 - rand, y1 + .26)], .03, S, **AS)
            feld_(w, [(s - b / 2, y0), (s + b / 2, y0), (s + b / 2, y1), (s - b / 2, y1)], .06, GL, **NN)

    def bogen_(w, s, b, y0, top, n=4):
        V = [(s + b / 2 * math.cos(a), top - b / 2 + b / 2 * math.sin(a)) for a in np.linspace(0, math.pi, n + 1)]
        feld_(w, [(s - b / 2, y0), (s + b / 2, y0)] + V, .05, GL, **NN)

    def giebel_(w, V, d=0.0, dick=.5, mat=P, **k):
        """freistehender Giebel: Vorder-, Rück- und Randflächen"""
        feld_(w, V, d, mat, **(k or AP))
        v = Wand([w.xz(w.L, d - dick), w.xz(0, d - dick)])
        feld_(v, [(w.L - s, y) for s, y in V[::-1]], 0, mat, **(k or AP))
        for (s, y), (r, z) in zip(V[1:], V[2:] + V[:1]):
            t0, h0 = r - s, z - y
            n_ = np.array([w.t[0][0], w.t[0][1]]) * h0
            g.poly(S, [punkt(w, s, y, d), punkt(w, r, z, d), punkt(w, r, z, d - dick), punkt(w, s, y, d - dick)], n=np.array([n_[0], -t0, n_[1]]) / math.hypot(t0, h0), **SW)

    def spitze(c, y0, y1, r=.24):
        helm_([(c[0] - r, c[1] + r), (c[0] + r, c[1] + r), (c[0] + r, c[1] - r), (c[0] - r, c[1] - r)], y0, c, y1, 0, S, **SW)
    # Wände
    AU = [(XE, ZA), (JX, ZA), TQ[0]]
    BU = [B0, CE, sp(6.65, 0), sp(6.65, -1.0), sp(12.75, -1.0)]
    HU = [(-4.28, 7.6), (-3.33, ZR), (1.6, ZR), (1.6, 7.15), (8.2, 7.15), (8.2, ZR), (XE, ZR), (XE, ZA)]
    zug(AU, UK, 6.1, S)
    zug(AU, 6.1, 15.6)
    zug(BU, UK, 6.1, S)
    zug([B0, bp(11.95, 0)], 6.1, 15.6)
    zug([sp(.9, 0)] + BU[2:], 6.1, 15.6)
    zug([bp(11.95, 0), CE, sp(.9, 0)], 6.1, 14.8)
    zug([CW, CS], 14.8, 19.0, S)
    g.dach(S, [(CW[0], 14.8, CW[1]), (CS[0], 14.8, CS[1]), (CE[0], 14.8, CE[1])], **SW)
    zug(HU[:2], UH, 16.0)
    zug(HU[1:3], UH, 15.9)
    zug(HU[2:6], UH, 16.3)
    zug(HU[5:7], UH, 15.9)
    zug(HU[6:], UK, 6.1, S)
    zug(HU[6:], 6.1, 16.2)
    zug(PV, UH, 6.1, S, True)
    zug(PV, 6.1, 18.2, P, True)
    zug(TQ, UK, 6.1, S, True)
    zug(TQ, 6.1, 21.3, P, True)
    for q, (i, j) in ((0, (0, 1)), (1, (0, 3)), (2, (1, 2))):                                     # Eckquader der Turmfront als Streifen
        w = Wand([TQ[0], TQ[1]]) if q == 0 else L['TN' if q == 1 else 'TS']
        for a in ((0, w.L - .75) if q == 0 else ((w.L - .75,) if q == 1 else (0,))):
            feld_(w, [(a, 6.1), (a + .75, 6.1), (a + .75, 21.3), (a, 21.3)], .03, S, **AS)
    kranz(TQ, [(0, 21.3), (.12, 21.6), (.08, 22.2), (.54, 22.75), (-.75, 22.9)], S, True)
    kranz([(XE, ZA), (JX, ZA), TQ[0], TQ[1], B0, CE, sp(6.65, 0)], [(0, 5.95), (.20, 6.2), (0, 6.36)])
    kranz([(13.6, ZA), (JX + .2, ZA)], [(0, 15.2), (.42, 15.9), (0, 16.1)])
    kranz([bp(-1.4, 0), CW, CS, sp(6.65, 0)], [(0, 15.2), (.42, 15.9), (0, 16.1)])
    kranz([sp(6.65, -1.0), sp(12.6, -1.0)], [(0, 15.2), (.42, 15.9), (0, 16.1)])
    # Fenster
    N_, W_ = L['NA'], L['WB']
    for x, b in ((12.40, 1.9), (8.62, 1.9), (5.05, 3.4), (1.70, 1.9), (-1.87, 1.9), (-5.01, 1.9)):
        fenster_(N_, [nx(x)], 6.98, 9.4, b, .24 if b < 3 else 0)
    fenster_(N_, [nx(x) for x in (12.35, -1.87, -5.01)], 11.4, 13.3, 1.15)
    for x in (8.62, 5.05, 1.50):
        bogen_(N_, nx(x), 2.1, 11.2, 14.0)
    for x, b, top in ((12.27, 1.9, 4.4), (8.64, 1.4, 4.2), (1.55, 1.4, 4.2), (-3.6, 3.6, 4.6)):
        bogen_(N_, nx(x), b, 1.8, top)
    fenster_(W_, [bs(7.8), bs(10.92)], 6.98, 9.5, 1.1)
    fenster_(W_, [bs(7.65), bs(10.52)], 11.4, 13.3, 1.1)
    fenster_(W_, [bs(2.75)], 11.4, 13.3, 2.05)
    fenster_(W_, [bs(8.92)], 16.2, 18.0, 2.06)
    bogen_(W_, bs(9.25), 3.7, 1.45, 4.32)
    w = L['SB']
    fenster_(w, [2.35, 5.05], 6.98, 9.5, 1.1)
    fenster_(w, [2.35, 5.05], 11.4, 13.3, 1.1)
    fenster_(w, [3.8], 16.2, 18.0, 2.06)
    bogen_(w, 4.45, 3.5, 1.45, 4.32)
    w = L['OA']
    for y0, y1 in ((6.98, 9.4), (11.4, 13.3), (17.0, 18.8)):
        fenster_(w, [MO - 1.9, MO + 1.9], y0, y1, 1.15)
    w = L['TF']
    m = TH + .02
    fenster_(w, [m], 7.0, 9.54, 3.4)
    fenster_(w, [m], 11.45, 14.32, 2.64)
    bogen_(w, m, 3.65, 1.8, 4.6)
    for q in (-1, 0, 1):
        bogen_(w, m + q * 1.14, .8, 17.8, 20.1, 4)
    g.box(w, m - 2.1, m + 2.1, 17.45, 18.5, 0, 1.3, S, faces='flrtb', **SW)
    feld_(w, [(m - 2.0, 15.0), (m + 2.0, 15.0), (m, 16.6)], .15, S, **SW)
    # Uhrengiebel
    giebel_(w, [(m - 3.86, 22.85), (m + 3.86, 22.85), (m + 3.76, 23.5), (m + 2.6, 25.4), (m + 2.8, 26.6), (m + 2.2, 27.1), (m + 1.45, 28.3), (m + 1.75, 29.2), (m + 1.0, 29.3), (m - .1, 30.9),
                (m - 1.2, 29.3), (m - 1.95, 29.2), (m - 1.65, 28.3), (m - 2.4, 27.1), (m - 3.0, 26.6), (m - 2.6, 25.4), (m - 3.76, 23.5)], 0, .5, S, **SW)
    feld_(w, [(m - 1.95, 22.95), (m + 1.95, 22.95), (m + 1.95, 25.8), (m - 1.95, 25.8)], .04, P, **AP)
    fenster_(w, [m - .1], 26.8, 27.95, 1.02, 0)
    feld_(w, [(m - .92, 23.26), (m + .80, 23.26), (m + .80, 24.98), (m - .92, 24.98)], .08, 'Zifferblatt', **ZK)
    spitze(w.xz(m - .1, -.2), 30.7, 32.25)
    for half, y0, y1, d in ((2.5, 22.8, 26.35, -1.8), (1.3, 26.3, 28.9, -2.5)):
        for q in (-1, 1):
            s = m + q * half
            g_poly(g, P, [punkt(w, s, y0, -.45), punkt(w, s, y1, -.45), punkt(w, s, y1, d), punkt(w, s, y0, d)], np.subtract(w.xz(1, 0), w.xz(0, 0)) * q, **AP)
            if half < 2:
                g.dach(T, [punkt(w, m, 30.3, -.45), punkt(w, m + q * 1.42, 28.86, -.45), punkt(w, m + q * 1.42, 28.86, d), punkt(w, m, 30.3, d)], **TK)
        if half > 2:
            g.poly(K, [punkt(w, m - half, y1, -.4), punkt(w, m + half, y1, -.4), punkt(w, m + half, y1, d), punkt(w, m - half, y1, d)], n=(0, 1, 0), **KK)
    turmdach(g)
    # Dachreiter
    a = lambda r: okt_t(r)[::1]
    for (r, y), (q, z) in zip([(1.0, 29.0), (.89, 35.6)], [(.89, 35.6), (1.08, 35.95)]):
        absatz(g, K, a(r), y, a(q), z, **KK)
    zug(a(.80), 36.0, 37.6, K, True, **KK)
    for v in seiten(a(.80)):
        feld_(v, [(.14, 36.45), (v.L - .14, 36.45), (v.L - .14, 37.4), (.14, 37.4)], .03, GL, **NN)
    for (r, y), (q, z) in zip([(.80, 37.5), (1.10, 37.85), (.72, 38.4), (.26, 39.2)], [(1.10, 37.85), (.72, 38.4), (.26, 39.2), (.04, 42.4)]):
        absatz(g, K, a(r), y, a(q), z, **KK)
    kugel(g, TA, 42.46, .28, 'Gold')
    fernprofil(g, 'Gold', TA, [(.05, 42.6), (.04, 44.4)], 3, **ZK)
    # Schaugiebel der Nordfront
    v = Wand([(XE, ZA - .06), (JX, ZA - .06)])
    m = nx(XG)
    giebel_(v, [(m - 5.3, 15.4), (m + 5.3, 15.4), (m + 5.3, 17.4), (m + 4.2, 18.9), (m + 3.1, 20.1), (m + 3.2, 20.5), (m + 2.0, 21.2), (m + 1.5, 23.2), (m + 1.9, 23.7), (m, 25.4),
                (m - 1.9, 23.7), (m - 1.5, 23.2), (m - 2.0, 21.2), (m - 3.2, 20.5), (m - 3.1, 20.1), (m - 4.2, 18.9), (m - 5.3, 17.4)], 0, .5, S, **AS)
    fenster_(v, [m - .62, m + .62], 17.85, 19.4, .92, 0)
    bogen_(v, m, .9, 21.2, 22.6, 4)
    feld_(v, [(m - 1.35, 23.75), (m + 1.35, 23.75), (m, 25.0)], .03, P, **AP)
    spitze(v.xz(m, -.2), 25.1, 26.9)
    # Portalbau
    g.box(N_, m - 2.45, m + 2.45, UK, 10.5, 0, 1.25, S, faces='flrt', **AS)
    v = Wand([N_.xz(0, 1.25), N_.xz(N_.L, 1.25)])
    fenster_(v, [m], 7.0, 9.4, 3.3, 0)
    bogen_(v, m, 2.0, .6, 4.2)
    # Zwerchgiebel West und Süd
    for v, m, a_, b_ in ((L['WB'], bs(8.92), bs(6.0), bs(11.95)), (L['SB'], 3.80, .90, 6.65)):
        feld_(v, [(a_, 15.5), (b_, 15.5), (b_, 19.0), (a_, 19.0)], 0, P, **AP)
        giebel_(v, [(m - 2.68, 18.9), (m + 2.68, 18.9), (m + 2.62, 19.5), (m + 1.8, 20.6), (m + 1.95, 21.4), (m, 23.05), (m - 1.95, 21.4), (m - 1.8, 20.6), (m - 2.62, 19.5)], 0, .45, P, **AP)
        g.scheibe(v, m, 19.92, [(.42, .05), (0, .051)], 8, GL, **NN)
        spitze(v.xz(m, -.2), 22.8, 24.0)
    kranz([bp(6.0, -2.0), bp(6.0, 0), CW, CS, sp(6.65, 0), sp(6.65, -2.0)], [(0, 18.55), (.30, 18.95), (0, 19.14)])
    g.poly(K, [(x, 19.08, z) for x, z in (CW, CS, sp(.90, -2.2), bp(11.95, -2.2))], n=(0, 1, 0), **KK)
    v = Wand([CW, CS])
    feld_(v, [(.25, 16.2), (v.L - .25, 16.2), (v.L - .25, 18.4), (.25, 18.4)], .05, S, **dict(ash=0, age=.95))
    for v in (Wand([bp(6.0, -2.9), bp(6.0, 0)]), Wand([sp(6.65, 0), sp(6.65, -3.0)]), Wand([(.30, -9.9), (.30, -8.0)]), Wand([(9.80, -8.0), (9.80, -9.9)])):
        feld_(v, [(0, 15.4), (v.L, 15.4), (v.L, 18.9 if v.L > 2 else 17.6), (0, 18.9 if v.L > 2 else 17.6)], 0, P, **AP)
    # Westerker über der Laube
    s0, s1 = bs(.53), bs(4.76)
    R = [W_.xz(s0, 0), W_.xz(s0, 1.46), W_.xz(s1, 1.46), W_.xz(s1, 0)]
    zug(R, UK, 10.5, S)
    for i, v in enumerate(seiten_offen(R)):
        fenster_(v, [v.L / 2], 6.98, 9.2, 3.0 if i == 1 else .62, 0)
        bogen_(v, v.L / 2, 3.1 if i == 1 else .82, .9, 4.45 if i == 1 else 3.8)
    kranz(R, [(0, 10.2), (.34, 10.6), (0, 10.7)])
    q = [W_.xz(s0 - .36, 0), W_.xz(s0 - .36, 1.82), W_.xz(s1 + .36, 1.82), W_.xz(s1 + .36, 0)]
    k0, k1 = W_.xz(s0 + .95, 0), W_.xz(s1 - .95, 0)
    pt = lambda c, y: (c[0], y, c[1])
    for V in ([pt(q[1], 10.64), pt(q[2], 10.64), pt(k1, 11.32), pt(k0, 11.32)], [pt(q[0], 10.64), pt(q[1], 10.64), pt(k0, 11.32)], [pt(q[2], 10.64), pt(q[3], 10.64), pt(k1, 11.32)]):
        g.dach(T, V, **TK)
    # Eckerker
    R = erkerring(0, -3.7)
    zug(R, 5.9, 15.6, S)
    for i, v in enumerate(seiten_offen(R)):
        s = v.L / 2 if i == 1 else (v.L - 1.06 if i == 0 else 1.06)
        for y0, y1 in ((6.92, 9.42), (11.42, 13.5)):
            fenster_(v, [s], y0, y1, 2.0 if i == 1 else .97, 0)
    F = [(1.60, .40, UK), (.88, -.54, 1.85), (.745, -.87, 4.0), (EB + .1, .1, 5.9)]
    for (h0, d0, y0), (h1, d1, y1) in zip(F[:-1], F[1:]):
        U, V = [ep(-h0, -2.6), ep(-h0, d0), ep(h0, d0), ep(h0, -2.6)], [ep(-h1, -2.6), ep(-h1, d1), ep(h1, d1), ep(h1, -2.6)]
        for i, n in enumerate(((-OT[0], -OT[1]), ON, OT)):
            g.poly(S, [(U[i][0], y0, U[i][1]), (U[i + 1][0], y0, U[i + 1][1]), (V[i + 1][0], y1, V[i + 1][1]), (V[i][0], y1, V[i][1])], n=(n[0], 0, n[1]), **SW)
    kranz(R, [(0, 15.3), (.54, 16.05), (0, 16.2)])
    kranz(erkerring(0, -2.75), [(0, 10.2), (.34, 10.6), (0, 10.75)])
    h, v, b = EB + .57, .57, -4.30
    U = [ep(-h, v), ep(h, v), ep(h, b), ep(-h, b)]
    helm_(U, 16.18, ep(EV, -1.90), 17.2, .66)
    c = ep(EV, -1.90)
    helm_([(c[0] + (x - c[0]) * .66, c[1] + (z - c[1]) * .66) for x, z in U], 17.2, c, 24.7)
    # Ostgiebel
    v = L['OA']
    m = MO
    giebel_(v, [(m - 6.4, 15.6), (m + 6.4, 15.6), (m + 6.5, 16.9), (m + 5.8, 18.4), (m + 3.9, 20.3), (m + 1.9, 22.7), (m + 1.3, 23.9), (m + .6, 24.7), (m + .55, 26.5),
                (m - .55, 26.5), (m - .6, 24.7), (m - 1.3, 23.9), (m - 1.9, 22.7), (m - 3.9, 20.3), (m - 5.8, 18.4), (m - 6.5, 16.9)], .02, .5, P, **AP)
    # Pavillonhaube
    kranz(PV, [(0, 17.72), (.34, 18.2), (-.3, 18.34)], S, True)
    c = (-3.15, 9.92)
    q = lambda f: [(c[0] + (x - c[0]) * f, c[1] + (z - c[1]) * f) for x, z in PV]
    for (f, y), (e, z) in zip([(1.18, 18.26), (.90, 19.8)], [(.90, 19.8), (.38, 21.45)]):
        absatz(g, T, q(f), y, q(e), z, **TK)
    helm_(q(.38), 21.45, c, 22.6)
    # Dächer, Schornstein, Gauben
    dachwerk(g, [k_ for i, k_ in enumerate(dachkoerper()) if i not in (1, 3, 4)], grat=None, **TK)
    f = Wand([(-2.5, 1.3), (-1.6, 1.3)])
    g.box(f, 0, .9, 19.0, 24.15, -2.6, 0, P, faces='fklrt', **AP)
    for w, s in ((N_, nx(-3.17)), (W_, bs(3.2)), (L['SR'], 2.95)):
        feld_(w, [(s - .86, 16.1), (s + .86, 16.1), (s + .86, 17.7), (s, 18.9), (s - .86, 17.7)], -.28, S, **AS)
        feld_(w, [(s - .4, 16.5), (s + .4, 16.5), (s + .4, 17.5), (s - .4, 17.5)], -.24, GL, **NN)
        for q in (-1, 1):
            g.dach(T, [punkt(w, s, 18.95, -.2), punkt(w, s + q * 1.0, 17.6, -.2), punkt(w, s + q * 1.0, 17.6, -1.75), punkt(w, s, 18.95, -2.95)], **TK)
            g_poly(g, P, [punkt(w, s + q * .86, 16.1, -.28), punkt(w, s + q * .86, 17.7, -.28), punkt(w, s + q * .86, 17.7, -1.85)], w.t[0] * q, **AP)
    farbbild(g, S, steinfarbe)
    umbenennen(g)
    lmlib.GROB, lmlib.FLACH = alt
    return g
