"""Neumarkt 12, Heinrich-Schütz-Haus: weißes Eckhaus mit gelber Gliederung, elf Achsen am Neumarkt, scharfer Ecke im Erdgeschoss und farbig gefasstem Runderker.

Grundriss LoD2, die Hausgrenze zum Neubau nach dem Oberflächenmodell. Achsen und Höhen aus zwei gemeinsam angepassten Fotos, deren Maßstab an First
und Schornsteinen festgemacht ist. Erker nach Detailaufnahmen.
"""
from barocklib import *
from barocklib import _r

OX, OZ, OY = 706.0, -30.0, 0.0
INFO = {"file": "schuetz_a.glb", "x": OX, "z": OZ, "y": OY, "yaw": 0.0, "teilhoehe": 32.0, "zelle": 26.0, "boden": .05,
        "notes": "Heinrich-Schütz-Haus, Neumarkt 12: Grundriss LoD2, Gliederung aus angepassten Fotos, Dach nach dem Oberflächenmodell, Erker nach Detailfotos."}
ANSICHTEN = {}
GE, ER, WS, HO, ZI, BL = 'PutzLand', 'PutzGewand', 'PutzWeiss', 'Rahmen', 'SteinHell', 'FassBlau'

_L, _K, _R = np.array([716.2, -14.4]), np.array([703.1, -41.6]), np.array([684.7, -39.3])
_a, _b = (_K - _L) / np.linalg.norm(_K - _L), (_R - _K) / np.linalg.norm(_R - _K)
E_ = lambda p: (float(p[0] - OX), float(p[1] - OZ))
SA = 2.6                                                           # Abschrägung der Ecke über dem Erdgeschoss
N0_, K_, C1, C2, B_ = E_(_L + _a * 3.95), E_(_K), E_(_K - _a * SA), E_(_K + _b * SA), E_(_K + _b * 8.87)
F, G, S_ = Wand([N0_, K_]), Wand([K_, B_]), Wand([C1, C2])
EW = Wand([N0_, C1, C2, B_])
XF = [2.2, 4.05, 5.93, 7.8, 10.55, 12.42, 15.12, 17.02, 18.93, 20.83, 22.77]
XG = [4.0, 5.97, 7.92]
PU = Profil((-.42, 16.06), (.50, 18.70))                           # unteres Mansarddach
PO = Profil((.55, 19.16), (4.35, 23.25))                           # oberes Dach bis zum First
MI = np.array(S_.xz(S_.L / 2, 0))                                  # Mitte des Runderkers liegt auf der Schräge
RE = 1.80


def rund(r, grad=90, n=28):
    """Kreisbogen um die Erkermitte als Wand, s läuft von links nach rechts"""
    t, m = np.array(S_.t[0]), np.array(S_.n[0])
    return Wand([tuple(float(v) for v in MI + r * (m * math.cos(x) + t * math.sin(x))) for x in np.radians(np.linspace(-grad, grad, n + 1))], glatt=True)


Z = rund(RE)
bei = lambda w, grad: w.L * (grad + 90) / 180                      # Winkel vor der Erkermitte -> Wandkoordinate


def ring(g, mat, prof, grad=90, k=KG, **o):
    """Profil (Halbmesser, Höhe) um den Erker"""
    w = rund(1.0, grad, 10 if lmlib.FLACH else 16 if lmlib.GROB else 28)
    g.sweep(mat, [w.xz(s, 0) for s in w.c], [(r - 1.0, y) for r, y in prof], caps=False, **k, **o)


def kranz(g, r, y0, y1, n, mat, aus=.06, grad=88, spitz=1.0, dreh=0.0):
    """Reihe gewölbter Blätter oder Eier um den Erker; spitz = 1 Blatt, 0 = Ei, dreh = Neigung der Blätter"""
    if lmlib.GROB:
        return
    vor, g.grp = g.grp, 'nah'
    t, m = np.array(S_.t[0]), np.array(S_.n[0])
    st = math.radians(2 * grad / n)
    U, V = np.linspace(-1, 1, 5), np.linspace(0, 1, 5)
    for i in range(n):
        c = -math.radians(grad) + st * (i + .5)
        P = np.empty((5, 5, 3))
        for a, u in enumerate(U):
            for b, v in enumerate(V):
                h = math.sqrt(max(0, 1 - .93 * v ** 4)) if spitz else math.sqrt(max(0, 1 - (2 * v - 1) ** 2 * .96))
                q = c + st * .50 * u * h + dreh * st * (v - .5)
                d = aus * (1 - u * u * .92) * (1 + (.28 if a == 2 else 0) * (1 - v)) * ((.50 + .95 * v ** 2 - .75 * v ** 6) if spitz else math.sqrt(max(0, 1 - (2 * v - 1) ** 2)))
                x = MI + (r + d) * (m * math.cos(q) + t * math.sin(q))
                P[a, b] = (x[0], y1 + (y0 - y1) * v if spitz else y0 + (y1 - y0) * v, x[1])
        du, dv = np.gradient(P, axis=0), np.gradient(P, axis=1)
        N = np.cross(du, dv)
        o = np.array([m[0] * math.cos(c) + t[0] * math.sin(c), 0, m[1] * math.cos(c) + t[1] * math.sin(c)])
        if (N[2, 2] @ o) < 0:
            P, N = P[::-1], -N[::-1]
        N = N / np.maximum(1e-9, np.linalg.norm(N, axis=2, keepdims=True))
        g.grid(mat, P, N, np.zeros((5, 5, 2)), **KG)
    g.grp = vor


def zaehne(g, r, y0, y1, n, mat, br=.5, vor=.02, grad=88):
    """Reihe kleiner Klötze um den Erker"""
    if lmlib.GROB:
        return
    alt, g.grp = g.grp, 'nah'
    w = rund(r, grad)
    st = w.L / n
    for i in range(n):
        s = st * (i + .5)
        g.box(w, s - st * br / 2, s + st * br / 2, y0, y1, 0, vor, mat, faces='flrtb', **KP)
    g.grp = alt


def konsolfuss(g):
    """abgestufter Fuß des Erkers; er schrumpft auf die scharfe Hausecke zu und endet dort in zwei Lappen"""
    ring(g, GE, [(1.86, 4.36), (1.94, 4.40), (1.96, 4.46), (2.02, 4.50), (2.02, 4.56), (1.5, 4.60)][::1])
    ring(g, 'Zink', [(2.035, 4.50), (2.035, 4.575), (1.80, 4.63)], k=N0)
    ring(g, BL, [(1.80, 3.94), (1.80, 4.38)], k=KP)                 # Grund des Kinderfrieses
    ring(g, GE, [(1.80, 3.62), (1.83, 3.62), (1.84, 3.80), (1.88, 3.82), (1.90, 3.88), (1.86, 3.93), (1.80, 3.95)])
    ring(g, GE, [(1.70, 3.42), (1.75, 3.43), (1.76, 3.56), (1.80, 3.62)])
    ring(g, ZI, [(1.76, 3.44), (1.82, 3.46), (1.85, 3.52), (1.82, 3.58), (1.76, 3.60)])
    ring(g, BL, [(1.66, 3.28), (1.74, 3.30), (1.755, 3.44)], k=KP)
    ring(g, ZI, [(1.62, 3.12), (1.70, 3.14), (1.735, 3.20), (1.70, 3.27), (1.62, 3.29)])
    ring(g, GE, [(1.50, 2.90), (1.53, 2.91), (1.56, 3.02), (1.64, 3.09), (1.66, 3.13)])
    ring(g, BL, [(1.42, 2.76), (1.50, 2.80), (1.525, 2.91)], k=KP)
    ring(g, BL, [(1.38, 2.64), (1.44, 2.65), (1.44, 2.77)], k=KP)
    ring(g, ZI, [(1.10, 2.44), (1.24, 2.47), (1.34, 2.54), (1.39, 2.65)])
    kranz(g, 1.812, 3.445, 3.60, 40, ZI, .050, spitz=0, dreh=1.0)   # gedrehter Wulst
    kranz(g, 1.68, 3.13, 3.28, 40, ZI, .075, spitz=0)               # Eierstab
    kranz(g, 1.47, 2.78, 2.92, 24, ZI, .085)
    kranz(g, 1.34, 2.52, 2.66, 28, ZI, .075)
    zaehne(g, 1.745, 3.38, 3.445, 52, GE, .96, .016)
    zaehne(g, 1.745, 3.29, 3.39, 52, GE, .40, .016)
    zaehne(g, 1.435, 2.66, 2.76, 26, GE, .5, .02)
    # Zierband: blaue Felder mit hellen Stäben, dazwischen rote Punkte und Rauten
    if not lmlib.GROB:
        w = rund(1.838, 88)
        alt, g.grp = g.grp, 'nah'
        for i in range(16):
            s = w.L * (i + .5) / 16
            if i % 2:
                for q in range(-3, 4):
                    g.box(w, s + q * .042 - .013, s + q * .042 + .013, 3.66, 3.79, 0, .006, BL, faces='f', **N0)
                    g.box(w, s + q * .042 - .013, s + q * .042 + .013, 3.66, 3.72, .006, .012, ZI, faces='ft', **N0)
            else:
                g.scheibe(w, s, 3.72, [(.05, 0), (.045, .012), (0, .014)], 4 if i % 4 else 10, 'GlasfeldRot', **N0)
        g.grp = alt
    # Kinderfries: zwei Felder zwischen drei Konsolen
    for q in (-1, 1):
        for w_, n in ((26.4, 'hs_reigen_a'), (62.4, 'hs_reigen_b')):
            figur(g, n, Z, bei(Z, q * w_), 3.955, .02, .385, ZI)
    for p in (0, -84, 84):
        s = bei(Z, p)
        flaeche(g, Z, s - .13, s + .13, 3.94, 4.38, 0, .10, KP, 'flr', GE)
        for q in (-.05, .05):
            flaeche(g, Z, s + q - .022, s + q + .022, 4.02, 4.32, .10, .106, N0, 'f', BL)
        g.lathe(GE, (s, .02), [(.02, 3.76), (.12, 3.82), (.17, 3.88), (.17, 3.94), (.13, 3.97)], 10, w=Z, **KG)
        g.lathe(GE, (s, .02), [(.13, 4.36), (.20, 4.42), (.24, 4.50), (.24, 4.57), (.02, 4.62)], 10, w=Z, **KG)
        figur(g, 'jo_palmette', Z, s, 3.42, .12, .40, ZI)


def bruestung(g):
    """gefasste Brüstung mit zwei Reihen Akanthusblättern, Hermen an den Pfeilern und kleinen Docken dazwischen"""
    ring(g, GE, [(1.80, 4.60), (1.90, 4.62), (1.92, 4.70), (1.84, 4.76)])
    ring(g, BL, [(1.79, 4.74), (1.79, 5.32)], k=KP)
    ring(g, GE, [(1.79, 5.30), (1.82, 5.31), (1.82, 5.44), (1.88, 5.48), (1.90, 5.56), (1.76, 5.60)])
    kranz(g, 1.79, 4.78, 5.00, 30, ZI, .075)
    kranz(g, 1.79, 5.07, 5.31, 26, ZI, .080)
    zaehne(g, 1.79, 5.01, 5.06, 60, GE, .5, .02)
    if not lmlib.GROB:
        w = rund(1.823, 88)
        alt, g.grp = g.grp, 'nah'
        for i in range(22):
            g.scheibe(w, w.L * (i + .5) / 22, 5.375, [(.03, 0), (0, .01)], 4 if i % 2 else 8, 'GlasfeldRot' if i % 3 else BL, **N0)
        g.grp = alt
    for p in (0, -84, 84):
        s = bei(Z, p)
        flaeche(g, Z, s - .15, s + .15, 4.62, 5.46, 0, .085, KP, 'flr', BL)
        for q in (-1, 1):
            flaeche(g, Z, *sorted((s + q * .15, s + q * .185)), 4.62, 5.46, 0, .11, KP, 'flr', GE)
        g.lathe(GE, (s, .03), [(.13, 5.42), (.19, 5.48), (.22, 5.54), (.22, 5.59), (.02, 5.63)], 10, w=Z, **KG)
        figur(g, 'jo_ranke' if p else 'hs_herme', Z, s, 4.66, .11, .76, ZI)
    for p in (-42, 42):
        g.lathe(ZI, (bei(Z, p), .05), [(.03, 4.72), (.09, 4.76), (.06, 4.84), (.10, 4.98), (.10, 5.08), (.05, 5.20), (.10, 5.28), (.08, 5.36), (.02, 5.38)], 8, w=Z, **KG)


def erker(g):
    konsolfuss(g)
    bruestung(g)
    fen = []
    for u, o in ((5.64, 7.42), (9.46, 11.34)):
        for p in (-61.5, -23.2, 23.2, 61.5):
            fen.append(ku.stock(g, Z, bei(Z, p), .90, u, o, 0, tief=.20, fas=0, spal=3, reihen=(3, 2), quer=u + (o - u) * .60, raum=3, bank=False, rahmen=.05, holz=HO, mat=GE, kp=KP))
    lochwand(g, Z, 0, Z.L, 5.56, 12.5, fen, mat=ER, **KW)
    # Pilaster in der Mitte und an den Seiten, zwischen den Fenstern flache Pfosten
    for u, o in ((5.60, 7.62), (9.40, 11.62)):
        for p in (0, -84.5, 84.5):
            s = bei(Z, p)
            flaeche(g, Z, s - .19, s + .19, u, o, 0, .10, KP, 'flr', GE)
            flaeche(g, Z, s - .24, s + .24, u, u + .16, 0, .15, KP, 'flrt', GE)
            flaeche(g, Z, s - .10, s + .10, u + .34, o - .30, .10, .085, KP, 'f', ER)
        for p in (-42.3, 42.3):
            s = bei(Z, p)
            flaeche(g, Z, s - .09, s + .09, u, o, 0, .045, KP, 'flr', GE)
    for p in (0, -84.5, 84.5):                                     # Volutenkapitelle unter dem oberen Gebälk
        s = bei(Z, p)
        for q in (-1, 1):
            g.scheibe(Z, s + q * .17, 11.80, [(.10, .02), (.10, .16), (.06, .17), (.05, .14), (0, .18)], 10, GE, **KP)
        flaeche(g, Z, s - .24, s + .24, 11.88, 11.98, 0, .20, KP, 'flrtb', GE)
    # Gebälk des ersten Geschosses, Brüstung und Sohlbank des zweiten
    ring(g, GE, [(1.80, 7.60), (1.84, 7.61), (1.85, 7.74), (1.90, 7.76), (1.91, 7.86), (1.86, 7.90), (1.86, 8.02), (1.96, 8.08), (2.00, 8.16), (2.04, 8.18), (2.04, 8.25), (1.80, 8.31)])
    zaehne(g, 1.85, 7.91, 8.00, 46, GE, .5, .045)
    ring(g, GE, [(1.80, 8.66), (1.86, 8.68), (1.88, 8.76), (1.97, 8.82), (2.01, 8.90), (2.01, 8.97), (1.80, 9.03)])
    ring(g, 'Zink', [(2.022, 8.93), (2.022, 8.985), (1.80, 9.05)], k=N0)
    ring(g, GE, [(1.80, 9.24), (1.88, 9.26), (1.91, 9.34), (1.91, 9.40), (1.80, 9.43)])
    # oberes Gebälk und Balkon
    ring(g, GE, [(1.80, 11.98), (1.86, 12.0), (1.87, 12.12), (1.90, 12.14), (1.90, 12.24), (1.98, 12.30), (2.02, 12.38), (2.10, 12.42), (2.10, 12.50), (1.9, 12.54)])
    m = rund(2.0)
    deck(g, 'Zink', [tuple(float(v) for v in m.xz(s, 0)) for s in np.linspace(0, m.L, 15)][::-1], 12.54, age=.4, ash=0)
    k = dict(age=.24, ash=0)
    q = rund(1.90)
    ring(g, GE, [(1.80, 12.54), (1.80, 12.66), (1.99, 12.66), (1.99, 12.54)][::-1], k=KP)
    ring(g, GE, [(1.80, 13.10), (1.80, 13.24), (1.84, 13.28), (1.98, 13.28), (2.02, 13.22), (2.02, 13.16), (1.98, 13.10), (1.80, 13.10)][::-1], k=KP)
    for p in (-86, -43, 0, 43, 86):
        s = bei(q, p)
        flaeche(g, q, s - .13, s + .13, 12.66, 13.10, -.10, .10, KP, 'flr', GE)
    if not lmlib.FLACH:
        for i in range(4):
            for j in range(4):
                x, z = q.xz(bei(q, -86 + 43 * i + 43 * (j + 1) / 5), 0)
                g.baluster(x, z, 12.66, .44, .062, 5 if lmlib.GROB else 8, GE, **k)
    eisen = rund(1.93, 88)
    P = lambda y, n=20: [(lambda c: (c[0], y, c[1]))(eisen.xz(eisen.L * i / n, 0)) for i in range(n + 1)]
    for y in (13.33, 13.72):
        g.tube('Eisen', P(y), .014 if y < 13.5 else .02, 5, **N0)
    if not lmlib.GROB:
        alt, g.grp = g.grp, 'nah'
        n = 14
        for i in range(n):                                         # Ranken aus gegenläufigen Bögen
            c, st = eisen.L * (i + .5) / n, eisen.L / n
            L_ = [(c + st * .40 * math.cos(x) * (-1 if i % 2 else 1), 13.525 + .165 * math.sin(x)) for x in np.linspace(-.4, 4.6, 9)]
            g.tube('Eisen', [(lambda c_, y=y: (c_[0], y, c_[1]))(eisen.xz(min(max(s, 0), eisen.L), 0)) for s, y in L_], .009, 4, **N0)
        g.grp = alt


def schraege(g):
    """abgeschrägte Hausecke hinter dem Erker mit der Balkontür"""
    m = S_.L / 2
    o = Op(m, 1.42, 12.60, 14.02, 'arch', .71)
    g.raum = 3
    g.fenster(S_, o, .24, frame=[(.16, 0), (.16, .05), (.03, .05), (0, .03)], mat=GE, cols=4, rows=4, bar=.03, rahmen=.07, glas='GlasHaus', holz=HO, sill=False, **KP)
    g.raum = 0
    lochwand(g, S_, 0, S_.L, 4.55, 15.55, [o], mat=WS, **KW)
    for a, e in ((0, .34), (m - 1.32, m - .94), (m + .94, m + 1.32), (S_.L - .34, S_.L)):
        lisene_(g, S_, a, e)
    g.poly('Zink', [(p[0], 4.58, p[1]) for p in (C1, K_, C2)], n=(0, 1, 0), **N0)


def lisene_(g, w, a, e):
    flaeche(g, w, a, e, 4.6, 15.5, 0, .05, KP, 'flr', GE)
    flaeche(g, w, a - .04, e + .04, 4.6, 5.25, 0, .085, KP, 'flrt', GE)
    for y, h, v in ((14.72, .07, .09), (14.92, .10, .12)):
        flaeche(g, w, a - .04, e + .04, y, y + h, 0, v, KP, 'flrtb', GE)


def lambrequin(g, w, s, y):
    """Sohlbank mit dem geschweiften Behang darunter"""
    g.sweep(GE, [(s - .84, 0), (s + .84, 0)], [(0, y - .12), (.08, y - .10), (.10, y - .04), (.16, y - .02), (.16, y + .03), (0, y + .05)], w=w, caps=True, **KG)
    P = [(-.74, 0), (-.74, -.22), (-.62, -.20), (-.50, -.32), (-.30, -.30), (-.14, -.44), (0, -.50), (.14, -.44), (.30, -.30), (.50, -.32), (.62, -.20), (.74, -.22), (.74, 0)]
    Q = [(s + x, y - .12 + h) for x, h in P]
    g.poly(GE, [_r(w, a, b, .045) for a, b in Q], n=(w.n[0][0], 0, w.n[0][1]), **KP)
    if not lmlib.GROB:
        g.sweep(GE, Q[1:-1], [(0, .045), (0, 0)], w=w, plane='v', caps=False, **KP)


def geschosse(g):
    of, og = [], []
    for w, X, ziel in ((F, XF, of), (G, XG, og)):
        for i, s in enumerate(X):
            mitte = w is F and i in (4, 5)
            for j, (u, o) in enumerate(((5.64, 7.40), (9.36, 11.12), (12.98, 14.80))):
                ziel.append(fenster(g, w, s, 1.02, u, o, 0, 'profil' if mitte else 'glatt', HO, 3, GE, .20, spal=4, reihen=(3, 2), quer=.60, tief=.20))
                if mitte:
                    if j < 2:
                        verdachung(g, w, s, 1.02, o + .02, 'kiel' if j else 'schweif', None, .78, .90, .24, 0, GE, .34, .55)
                    if j:
                        lambrequin(g, w, s, u - .12)
                    else:
                        flaeche(g, w, s - .66, s + .66, 4.62, u - .06, 0, .045, KP, 'flrt', GE)
    lochwand(g, F, 0, F.L - SA, 4.55, 15.55, of, mat=WS, **KW)
    lochwand(g, G, SA, 8.87, 4.55, 15.55, og, mat=WS, **KW)
    for a, e in ((.12, .82), (8.88, 9.55), (13.42, 14.08)):
        lisene_(g, F, a, e)


def erdgeschoss_(g):
    of = [fenster(g, F, s, 1.02, 1.36, 3.36, 0, 'glatt', HO, 3, GE, .17, spal=4, reihen=(3, 2), quer=.62, tief=.24) for i, s in enumerate(XF) if i not in (4, 5)]
    og = [fenster(g, G, s, 1.02, 1.36, 3.36, 0, 'glatt', HO, 3, GE, .17, spal=4, reihen=(3, 2), quer=.62, tief=.24) for s in XG]
    m = 11.50
    t = Op(m, 2.36, -.3, 3.30, 'seg', .44)
    g.fenster(F, t, .55, frame=None, mat='Stone', glas=None, **KP)
    tuer(g, F, m, 2.32, .06, 3.16, -.50, 2, 4, 'TuerHolz')
    Q = np.linspace(t.a, t.b, 11)
    g.between(F, Q, np.full(11, 3.16), t.hi(Q), -.48, 'TuerHolz', age=.2, ash=0)
    g.box(F, t.a, t.b, 3.14, 3.28, -.50, -.38, 'TuerHolz', faces='ftb', **N0)
    figur(g, 'jo_ranke_breit', F, m, 3.27, -.47, .42, 'TuerHolz')
    g.poly('Granit', [_r(F, t.a, .06, .02), _r(F, t.b, .06, .02), _r(F, t.b, .06, -.52), _r(F, t.a, .06, -.52)], n=(0, 1, 0), **N0)
    lochwand(g, F, 0, F.L, -.8, 4.6, of + [t], mat=ER, **KW)
    lochwand(g, G, 0, 8.87, -.8, 4.6, og, mat=ER, **KW)
    portal = Op(m, 3.44, -.3, 4.36)
    putzquader(g, F, of + [portal], .02, F.L - .0, .80, 4.22, .57, ER, fuge=.035)
    putzquader(g, G, og, .0, 8.85, .80, 4.22, .57, ER, fuge=.035)
    ecke = Wand([N0_, K_, B_])
    for a, e in ((0, m - 1.72), (m + 1.72, F.L + 8.87)):
        zugleiste(g, GE, ecke, a, e, 0, [(0, -.8), (.07, -.8), (.07, .70), (.045, .76), (0, .78)], True, **KT)
    # Sandsteinportal: Pfosten aus Quadern, Bogenfeld, Schlussstein mit Löwenkopf, Relieffries und Deckgesims
    for q in (-1, 1):
        for i in range(7):
            y, h = .02 + i * .555, .555
            b = .60 if i % 2 else .44
            g.box(F, *sorted((m + q * 1.18, m + q * (1.18 + b))), y + .015, y + h - .015, 0, .13, 'Stone', faces='flrtb', c=.02, **KG)
        flaeche(g, F, *sorted((m + q * 1.18, m + q * 1.60)), -.5, 3.92, 0, .10, KG, 'flr', 'Stone')
    Q = np.linspace(t.a, t.b, 13)
    g.between(F, Q, t.hi(Q), np.full(13, 3.98), .10, 'Stone', **KG)
    K = [(x, float(y)) for x, y in zip(Q, t.hi(Q))]
    g.sweep('Stone', K, [(0, .10), (0, .16), (.10, .17), (.16, .13), (.16, .10)], w=F, plane='v', caps=True, **KG)
    g.sweep('Stone', K, [(0, .16), (0, -.05)], w=F, plane='v', caps=False, **KG)
    flaeche(g, F, m - 1.70, m + 1.70, 3.96, 4.36, 0, .13, KG, 'flrb', 'Stone')
    for q in (-1, 1):
        figur(g, 'ta_ranke', F, m + q * .92, 4.09, .13, .72, 'Stone')
    figur(g, 'loewe', F, m, 3.74, .16, .66, 'Stone')
    g.sweep('Stone', [(m - 1.72, 0), (m + 1.72, 0)], [(.10, 4.34), (.18, 4.36), (.20, 4.42), (.28, 4.46), (.28, 4.52), (0, 4.56)], w=F, caps=True, **KG)
    # Gurt über dem Erdgeschoss, vor der Ecke läuft er in den Erkerfuß
    gurt(g, ecke, 0, F.L + 8.87, 4.60, 0, GE, .34, .18)
    for w, s in ((F, .06), (F, F.L - SA - .08), (G, 8.78)):
        rohr(g, w, s, .75, 15.6, .10, .05)


def dachteil(g):
    traufe(g, EW, 0, EW.L, 16.05, 0, GE, .68, .42)
    dachzug(g, EW, PU, 'Biber')
    g.sweep(GE, EW.teil(0, EW.L, -.50), [(-.02, 18.62), (.06, 18.66), (.07, 18.82), (.16, 18.92), (.18, 19.06), (.02, 19.12)], caps=True, **KG)
    g.sweep('Zink', EW.teil(0, EW.L, -.50), [(.20, 19.04), (.20, 19.09), (-.10, 19.19)], caps=False, **N0)
    dachzug(g, EW, PO, 'Biber')
    # Rückseite: flachere Schleppe zum Hof
    r = [EW_i(4.35, i) for i in range(4)]
    h0, h1, h2 = f_(F, 0, 7.6), treff(F, 7.6, G, 7.6), f_(G, 8.87, 7.6)
    e = lambda p, y: (p[0], y, p[1])
    yb = 21.45
    for P in ([e(r[0], 23.25), e(r[1], 23.25), e(h1, yb), e(h0, yb)], [e(r[1], 23.25), e(r[2], 23.25), e(h1, yb)], [e(r[2], 23.25), e(r[3], 23.25), e(h2, yb), e(h1, yb)]):
        n = np.cross(np.array(P[1]) - P[0], np.array(P[2]) - P[0])
        n = n / np.linalg.norm(n) * (1 if n[1] > 0 else -1)
        g.poly('Biber', P, n=tuple(n), age=.34, ash=1.0)
    for p, q in ((h1, h0), (h2, h1)):
        v = Wand([p, q])
        g.rect(v, 0, v.L, 18.3, yb, 0, WS, **KW)
        g.sweep('Zink', [(0, 0), (v.L, 0)], [(-.02, yb - .10), (.10, yb - .10), (.15, yb - .03), (.15, yb + .03), (0, yb + .02)], w=v, caps=True, **N0)
    # Gauben: unten über den Achsen, oben elf am Neumarkt und zwei an der Frauenstraße, dazu je eine über der Schräge
    for w, X, Y in ((F, XF, (1.62, 3.42, 5.24, 7.08, 9.72, 11.58, 13.45, 16.1, 18.05, 19.9, 21.8)), (G, XG, (4.75, 6.85)), (S_, [S_.L / 2], [S_.L / 2])):
        for i, s in enumerate(X):
            gross = (w is F and i in (4, 5)) or w is S_
            bogengaube(g, w, s, .47, 16.30, .90, 2.0, 1.7, .22, .20, GE, HO, 'Zink', False, .26, .12 if gross else 0, 3)
        for s in Y:
            bogengaube(g, w, s, -.60, 19.34, .84, 1.75, 1.9, .21, .19, GE, HO, 'Zink', False, .20, 0, 3)
    for s in (3.55, 11.55, 21.45):
        kamin(g, F, s, 4.35, 22.6, 24.9, .52, .42, GE)
    kamin(g, G, 5.3, 4.1, 22.6, 24.7, .45, .38, GE)
    voll = Profil((-.42, 16.06), (.50, 18.95), (4.35, 23.25), (7.6, 21.45))
    brandwand(g, F, .14, voll, .24, .28, WS, 'Zink', 1.2)
    g.poly(WS, [_r(F, 0, y, -t) for t, y in ((0, 15.0), (0, 16.4), (.5, 18.9), (4.35, 23.2), (7.6, 21.4), (7.6, 15.0))], n=(-F.t[0][0], 0, -F.t[0][1]), **KW)
    # Schneefanggitter auf dem Band zwischen beiden Dachflächen
    if not lmlib.GROB:
        q = EW.teil(0, EW.L, -.72)
        for y in (19.44, 19.56):
            g.sweep('EisenHell', q, [(0, y), (.015, y), (.015, y + .02), (0, y + .02)], closed=False, caps=False, **N0)


f_ = lambda w, s, t: tuple(float(v) for v in w.xz(s, -t))
_V = [F, S_, G]


def EW_i(t, i):
    """Eckpunkt i der um t nach innen versetzten Straßenfront"""
    if i == 0:
        return f_(F, 0, t)
    if i == 3:
        return f_(G, 8.87, t)
    return treff(_V[i - 1], t, _V[i], t)


def bau():
    g = Geo()
    geschosse(g)
    schraege(g)
    erdgeschoss_(g)
    erker(g)
    dachteil(g)
    kasten(g, [N0_, K_, B_, f_(G, 8.87, 7.6), treff(F, 7.6, G, 7.6), f_(F, 0, 7.6)], -.4, 18)
    umfaerben(g, ku.PK, GE)
    return umfaerben(g, 'Biber', 'BiberNeu')


def strahler():
    return []
