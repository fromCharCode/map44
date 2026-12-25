"""Fahrbares Kamelienhaus (1992): zwölfeckiges Gewächshaus aus Stahl und Glas, steht im Sommer auf seinen Schienen neben der Kamelie.
Rahmen: Mitte des Hauses in Parkstellung, +z blickt zur Pflanze. Maße aus zwei gemeinsam gelösten Fotos (Rest 3,5 Bildpunkte), geeicht am DOM1,
das im Winter aufgenommen ist und das Haus über der Pflanze zeigt (Dachrand 18,85, Mitte 20,05, Boden 6,53).
Angenommen: Lage der Treppen und der Tür im Zwölfeck, Spurweite der Schienen"""
from pillib import *
import pk_palmen
from pk_palmen import leiste

INFO = info('pk_kamelie.glb', 'Fahrbares Kamelienhaus im Schlosspark Pillnitz', x=9719.0, z=4462.6, yaw=-103.2, boden=6.5, flut=.2)
RW, RB, RT = 7.35, 6.47, 6.40                                    # Umkreis der Wand, am Boden, am Rand der flachen Dachfläche
Y = (7.85, 10.27, 12.66, 15.05, 17.55)                           # Gurte zwischen den vier Rängen
YB, YR, YM = 6.62, 18.85, 20.05                                  # Boden, Dachrand, Dachmitte
STAHL, INNEN = 'PiStahlGrau', 'PiZinkGrau'
TUER = 1                                                         # Feld mit der Eingangstür, das Feld 0 blickt zur Pflanze


def glas(g, pts, n):
    pk_palmen.glas(g, pts, n, 'PiGlasKlar')                       # dunkler Stahl: auch aus der Ferne kein weißer Schleier


def ecke(i, r, y):
    a = math.radians(30 * i - 15)
    return np.array([r * math.sin(a), y, r * math.cos(a)])


def normale(i, neigung=0.0):
    """Außennormale des Feldes i, neigung = Anteil nach oben"""
    a = math.radians(30 * i)
    n = np.array([math.sin(a), neigung, math.cos(a)])
    return n / np.linalg.norm(n)


def ring(r):
    return [tuple(ecke(i, r, 0)[[0, 2]]) for i in range(12)]


def feld(g, i, r0, y0, r1, y1, n, teile=4, br=.05, hoch=.05, scheibe=True, aus=()):
    """verglastes Trapez zwischen zwei Gurten mit Sprossen; aus = Teilfelder ohne Glas"""
    A, B, C, D = ecke(i, r0, y0), ecke(i + 1, r0, y0), ecke(i + 1, r1, y1), ecke(i, r1, y1)
    if scheibe and not aus:
        glas(g, [A, B, C, D], n)
    elif scheibe:
        for j in range(teile):
            if j not in aus:
                u, v = j / teile, (j + 1) / teile
                glas(g, [A + (B - A) * u, A + (B - A) * v, D + (C - D) * v, D + (C - D) * u], n)
    if lmlib.FLACH:
        return
    k = 2 if lmlib.GROB else 1
    for j in range(k, teile, k):
        leiste(g, A + (B - A) * j / teile, D + (C - D) * j / teile, n, br * (1.4 if k > 1 else 1), hoch, mat=STAHL)


def huelle(g):
    for i in range(12):
        n = normale(i)
        for y0, y1 in zip(Y[:-1], Y[1:]):
            feld(g, i, RW, y0, RW, y1, n)
        # nach innen geneigte Schürze mit Klappen, die beim Verfahren hochgestellt werden
        m = normale(i, -(RW - RB) / (Y[0] - YB))
        if i != TUER:
            feld(g, i, RB, YB, RW, Y[0], m, br=.06)
            if not lmlib.GROB:
                A, B, C, D = ecke(i, RB, YB), ecke(i + 1, RB, YB), ecke(i + 1, RW, Y[0]), ecke(i, RW, Y[0])
                q = lambda u, v: (A + (B - A) * u) * (1 - v) + (D + (C - D) * u) * v
                for u, v in (((.25, .06), (.75, .06)), ((.25, .93), (.75, .93))):
                    leiste(g, q(*u), q(*v), m, .07, .06, mat=STAHL)
                for u, v in (((.02, .05), (.25, .95)), ((.98, .05), (.75, .95)), ((.30, .08), (.50, .92)), ((.70, .08), (.50, .92))):
                    leiste(g, q(*u) - m * .10, q(*v) - m * .10, m, .06, .05, mat=STAHL)
        # Eckstiele
        e = ecke(i, 1, 0)
        for r0, y0, r1, y1 in ((RB, YB, RW, Y[0]), (RW, Y[0], RW, Y[-1])):
            P, Q = ecke(i, r0, y0), ecke(i, r1, y1)
            t = (Q - P) / np.linalg.norm(Q - P)
            leiste(g, P, Q, np.cross(np.cross(t, e), t) / np.linalg.norm(np.cross(np.cross(t, e), t)), .16 if lmlib.GROB else .115, .07, mat=STAHL)
    E = ring(RW)
    m = N0
    if lmlib.FLACH:                                              # die Gurte sind schmaler als die Schwelle der Weitstufe
        for y in Y:
            for i in range(12):
                leiste(g, ecke(i, RW + .04, y), ecke(i + 1, RW + .04, y), normale(i), .16, 0, mat=STAHL)
    for y in Y:
        h = .16 if y in (Y[0], Y[-1]) else .075
        g.sweep(STAHL, E, [(-.06, y - h), (.07, y - h), (.07, y + .02), (-.06, y + .02)], closed=True, smooth=False, **m)
    g.sweep(STAHL, ring(RB), [(-.05, YB - .10), (.06, YB - .10), (.06, YB + .05), (-.05, YB + .05)], closed=True, smooth=False, **m)
    tuer(g)


def dach(g):
    """steiler Dachrand mit aufgestellten Lüftungsklappen, darüber flache verglaste Pyramide auf Speichenträgern"""
    f = (YM - YR) / RT
    for i in range(12):
        n = normale(i, (RW - RT) / (YR - Y[-1]))
        feld(g, i, RW, Y[-1], RT, YR, n, aus=(1, 2))
        A, B, C, D = ecke(i, RW, Y[-1]), ecke(i + 1, RW, Y[-1]), ecke(i + 1, RT, YR), ecke(i, RT, YR)
        leiste(g, A, D, (n + normale(i - 1, .7)) / np.linalg.norm(n + normale(i - 1, .7)), .12, .06, mat=STAHL)
        # Klappe: am oberen Rand angeschlagen, 28 Grad gegen die Waagerechte geneigt
        L = np.linalg.norm((A + B - C - D) / 2)
        a = math.radians(28)
        v = normale(i) * math.cos(a) * L + np.array([0, -math.sin(a) * L, 0])
        k = np.cross(np.cross(v, [0, 1, 0]), v)
        k = k / np.linalg.norm(k) * (1 if k[1] > 0 else -1)
        p, q = D + (C - D) * .25 + k * .06, D + (C - D) * .75 + k * .06
        w = ((B - A) * .5 - (C - D) * .5) / 2
        P = [p, q, q + v + w, p + v - w]
        glas(g, P, k)
        for s, t in ((0, 1), (1, 2), (2, 3), (3, 0)):
            leiste(g, P[s], P[t], k, .09, .05, mat=STAHL)
        if not lmlib.GROB:
            for s in (.3, .7):                                   # Stellstangen
                g.tube(INNEN, [tuple(A + (B - A) * (.25 + s * .5)), tuple(P[3] + (P[2] - P[3]) * s - v * .25)], .014, 4, **N0)
        # flache Dachfläche
        o = normale(i, 1 / f)
        M = np.array([0, YM, 0])
        glas(g, [D, C, M + (C - M) * .06, M + (D - M) * .06], o)
        leiste(g, D, M + (D - M) * .05, (o + normale(i - 1, 1 / f)) / np.linalg.norm(o + normale(i - 1, 1 / f)), .10, .05, mat=STAHL)
        if lmlib.GROB:
            continue
        for t in (.25, .5, .75):
            u = 1 - .06 if t == .5 else .5
            P = D + (C - D) * t
            leiste(g, P, P + (M + ((C + D) / 2 - M) * (1 - u) - P) if t == .5 else P + (D + (C - D) * (0 if t < .5 else 1) - P) * .5 + (M - P) * .5, o, .045, .04, mat=STAHL)
        for t in (.35, .68):
            leiste(g, D + (M - D) * t, C + (M - C) * t, o, .05, .04, mat=STAHL)
        # Speichenträger: Untergurt und zwei Streben unter jedem Grat
        s = D * [.98, 1, .98]
        U = [s + [0, -.75, 0], np.array([0, YM - 1.25, 0]) + s * [.05, 0, .05]]
        g.tube(INNEN, [tuple(q) for q in U], .04, 5, **N0)
        for a_, b_ in ((.0, .22), (.45, .22), (.45, .70), (.92, .70)):
            g.tube(INNEN, [tuple(s + (M - s) * a_ - [0, .06, 0]), tuple(U[0] + (U[1] - U[0]) * b_)], .028, 4, **N0)
    g.sweep(STAHL, ring(RT), [(-.05, YR - .06), (.06, YR - .06), (.06, YR + .05), (-.05, YR + .05)], closed=True, smooth=False, **N0)
    g.lathe(STAHL, (0, 0), [(.42, YM - .10), (.42, YM + .06), (0, YM + .10)], 6 if lmlib.GROB else 12, **N0)


def innen(g):
    """Stützen, Rundgänge auf drei Höhen und zwei Treppenläufe"""
    if lmlib.FLACH:
        return
    for i in range(12):
        x, _, z = ecke(i, 6.25, 0)
        g.tube(INNEN, [(x, YB, z), (x, YR - .1, z)], .075, 4 if lmlib.GROB else 6, **N0)
    r0, r1 = 5.35, 6.85
    for y in Y[:3]:
        d = Y[0] == y
        for i in range(12):
            if d and i in (TUER,):
                continue
            A, B, C, D = ecke(i, r1, y), ecke(i + 1, r1, y), ecke(i + 1, r0, y), ecke(i, r0, y)
            g.poly('PiGitterrost', [tuple(q) for q in (A, B, C, D)], n=(0, 1, 0), **N0)
            g.poly('PiGitterrost', [tuple(q - [0, .06, 0]) for q in (A, B, C, D)], n=(0, -1, 0), **N0)
            if lmlib.GROB:
                continue
            for h in (.08, .55, 1.05):                           # Geländer zur Pflanze
                g.tube(INNEN, [tuple(D + [0, h, 0]), tuple(C + [0, h, 0])], .02, 4, **N0)
            for t in (0, .5):
                P = D + (C - D) * t
                g.tube(INNEN, [tuple(P), tuple(P + [0, 1.05, 0])], .02, 4, **N0)
    if lmlib.GROB:
        return
    for k, (i, j) in enumerate(((3, 4), (4, 5))):                 # Treppen entlang der Wand
        P, Q = ecke(i, 6.1, Y[k]), ecke(j, 6.1, Y[k + 1])
        P, Q = P + (Q - P) * [.06, 0, .06], Q
        t = (Q - P) * [1, 0, 1]
        t /= np.linalg.norm(t)
        s = np.array([t[2], 0, -t[0]])
        for q in (-.38, .38):
            leiste(g, P + s * q, Q + s * q, np.cross(s, (Q - P) / np.linalg.norm(Q - P)) * np.sign(np.cross(s, Q - P)[1]), .05, .22, mat=INNEN)
            for h in (.5, 1.0):
                g.tube(INNEN, [tuple(P + s * q + [0, h, 0]), tuple(Q + s * q + [0, h, 0])], .02, 4, **N0)
        for m in range(1, 13):
            o = P + (Q - P) * m / 13
            g.poly('PiGitterrost', [tuple(o + s * a + t * b) for a, b in ((-.38, -.12), (.38, -.12), (.38, .12), (-.38, .12))], n=(0, 1, 0), **N0)


def tuer(g):
    """Eingang: senkrechtes Feld bis zum Boden, links die Tür, daneben Streben"""
    i, r = TUER, RW - .03
    n = normale(i)
    A, B, C, D = ecke(i, r, YB), ecke(i + 1, r, YB), ecke(i + 1, r, Y[0]), ecke(i, r, Y[0])
    glas(g, [A, B, C, D], n)
    P = lambda s, y: A + (B - A) * s + [0, y - YB, 0]
    for s, y1, b in ((.02, Y[1], .10), (.26, Y[1], .10), (.5, Y[0], .06), (.75, Y[0], .06), (.98, Y[0], .10)):
        leiste(g, P(s, YB), P(s, y1), n, b, .08, mat=STAHL)
    for a, b, y, h in ((0, .26, 8.92, .10), (0, 1, YB + .05, .10), (.02, .26, 7.70, .16)):
        leiste(g, P(a, y), P(b, y), n, h, .07, mat=STAHL)
    if not lmlib.GROB:
        for a, y0, b, y1 in ((.27, YB, .5, Y[0]), (.75, YB, .5, Y[0]), (.27, Y[1], .73, Y[0])):
            leiste(g, P(a, y0), P(b, y1), n, .07, .05, mat=STAHL)
    for q in (0, 1):                                             # seitliche Wangen schließen gegen die geneigte Schürze
        e = [ecke(i + q, RB, YB), ecke(i + q, r, YB), ecke(i + q, r, Y[0])]
        glas(g, e, np.cross(e[1] - e[0], e[2] - e[0]) / np.linalg.norm(np.cross(e[1] - e[0], e[2] - e[0])))


def gleis(g):
    """zwei im Kies liegende Schienen von der Parkstellung bis hinter die Kamelie"""
    for x in (-4.4, 4.4):
        w = Wand([(x, 23.2), (x, -5.4)])
        g.box(w, 0, w.L, 6.40, 6.60, -.035, .035, 'PiZinkGrau', faces='fbt' if not lmlib.GROB else 't', **N0)
        g.box(Wand([(x, -5.4), (x, 23.2)]), 0, w.L, 6.40, 6.60, .0, .035, 'PiZinkGrau', faces='f', **N0)


def absperrung(g):
    """Pfosten mit durchhängendem Seil um die Kamelie (Foto): innen hüfthoch am Beet, außen kniehohe Stäbe am Rundweg.
    Abstände und Radien aus dem Foto geschätzt. Zum Haus hin bleibt der äußere Ring offen, auf den Schienen steht kein Pfosten"""
    if lmlib.GROB:
        return
    alt, g.grp = g.grp, 'nah'
    M = np.array([0.0, 17.56])                                   # Standort der Pflanze, abgestimmt mit gruen
    for r, n, y0, y1, d, hang, luecke in ((6.2, 11, 6.2, 7.50, .034, .26, 0), (9.7, 22, 6.4, 7.18, .014, .15, 38)):
        P = []
        for i in range(n + 1):
            w = 360 * (i + .5) / n                                # 180 Grad blickt zum Haus
            x, z = M + np.array([math.sin(math.radians(w)), math.cos(math.radians(w))]) * r
            if abs(abs(x) - 4.4) < .30:
                x += .35 if abs(x) > 4.4 and x > 0 or abs(x) < 4.4 and x < 0 else -.35
            P.append(None if abs((w % 360) - 180) < luecke else (x, z))
        for i in range(n):
            if P[i] is None:
                continue
            g.tube(STAHL, [(P[i][0], y0, P[i][1]), (P[i][0], y1, P[i][1])], d, 6 if d > .02 else 4, **N0)
            if P[i + 1] is None:
                continue
            A, B = np.array([P[i][0], y1 - .05, P[i][1]]), np.array([P[i + 1][0], y1 - .05, P[i + 1][1]])
            g.tube('PiGitterrost', [tuple(A + (B - A) * t - [0, hang * 4 * t * (1 - t), 0]) for t in np.linspace(0, 1, 7)], .011, 3, **N0)
    g.grp = alt


def bau():
    g = Geo()
    g.raum = MUSEUM
    huelle(g)
    dach(g)
    innen(g)
    gleis(g)
    absperrung(g)
    g.kol(ring(RW), 6, 18.8)
    return entdoppeln(g)


def strahler():
    return []
