"""Loschwitzer Kirche, Dresden, Pillnitzer Landstraße (George Bähr und Johann Christian Fehre, 1705 bis 1708, nach der Zerstörung 1945 wiederaufgebaut 1991 bis 1994):
gestrecktes Achteck in Altrosa mit weißen Eckquadern, Kannelurenfries und Biberschwanz-Mansarddach, verschieferter Dachreiter mit vier Uhren, Laterne und Haube,
Sandsteinportal mit Wappenkartuschen, gemalte Sonnenuhr.

Rahmen: Mitte des Grundrisses im Stadtmodell (DESNATPU1000FhOY), +z Straßenseite mit Hauptportal (Süden), +x Sakristei, y über 5,11.
Grundriss aus LoD2, Höhen und Gliederung aus fünf gemeinsam gelösten Fotokameras (±0,05 bis 0,25 m), gegen DOM1 geprüft.
Nicht belegt: unterer Teil der Nordfenster (verdeckt), Nord- und Ostseite der Sakristei, der niedrige Anbau an der Nordostseite im Einzelnen, Türblätter des Westportals,
Fuß der Portalpfeiler. Zustand ohne die Leuchten und Grabsteine des Kirchhofs.
"""
from kirchenlib import *
from blasewitz import fuge, absatz

INFO = {"file": "loschwitz.glb", "x": 6104.399, "z": -194.096, "y": 5.11, "yaw": -44.452, "teilhoehe": 26.0, "zelle": 80.0, "boden": -.2, "glied": .10,
        "notes": "Loschwitzer Kirche: gestrecktes Achteck, Mansarddach, Dachreiter mit vier Uhren, Sandsteinportal, Sonnenuhr"}
P, W, SA, T, D, B, H, GL, EI, ZI = 'PutzLoschwitz', 'WeissLoschwitz', 'SandLoschwitz', 'BiberLoschwitz', 'Schiefer', 'BlechDunkel', 'TurmBraun', 'GlasKirche', 'Eisen', 'Zink'
CX, CZ, A0, B0, L0, C0 = -2.30, .91, 7.47, 7.89, 12.05, 3.27      # Achteck: halbe Länge der Südseite, halbe Tiefe, halbe Länge, halbe Breite der Ostseite
TX, TZ, TA, TB = -2.25, .88, 2.60, 1.36                           # Dachreiter
UK, RI = -2.0, 14.72                                              # Unterkante, Rinne
FI, RF = 25.69, 4.34                                              # First, halbe Länge
FX = (-4.29, -.02, 4.25)                                          # Fensterachsen der Langseiten
NX0, NX1, NZ = 2.85, 5.50, -9.20                                  # Treppenbau an der Nordseite
SX, SZ0, SZ1 = 14.29, -1.22, 4.85                                 # Sakristei
WK, ZK, HE = dict(ash=0, age=.30), dict(ash=0, age=0), dict(ash=0, age=.22)
PK, DK, TK, SK = dict(ash=0, age=.34), dict(ash=1.0, age=.40), dict(ash=1.0, age=.34), dict(ash=0, age=.45)
MANS = [(.92, 14.74), (.62, 15.02), (.36, 15.36), (.14, 15.76), (-.06, 16.28), (-.30, 16.95), (-.92, 18.40), (-1.76, 20.25)]      # Mansardprofil: Abstand vor der Wand, Höhe


def ring(o=0.0):
    """Achteck um o nach außen versetzt, Laufrichtung wie bei Wand: S, SO, O, NO, N, NW, W, SW"""
    dx, dz = L0 - A0, B0 - C0
    l = math.hypot(dx, dz)
    nx, nz = dz / l, dx / l
    k = nx * A0 + nz * B0 + o
    a, b, c, d = (k - nz * (B0 + o)) / nx, B0 + o, L0 + o, (k - nx * (L0 + o)) / nz
    return [(CX + x, CZ + z) for x, z in ((-a, b), (a, b), (c, d), (c, -d), (a, -b), (-a, -b), (-c, -d), (-c, d))]


def mans(y):
    """Abstand der Mansardfläche vor der Wand in Höhe y"""
    return float(np.interp(y, [q[1] for q in MANS], [q[0] for q in MANS]))


def umlauf(d, breit, ausser=()):
    """geschlossener Linienzug an der Wand mit Verkröpfung d über den Eckquadern (Breite breit je Seite)"""
    out = []
    for w in seiten(ring()):
        out += [w.xz(0, 0)] if False else []
        out += [w.xz(breit, d), w.xz(breit, 0), w.xz(w.L - breit, 0), w.xz(w.L - breit, d)]
        i = len(out)
    R = ring(d)
    Q = []
    for i in range(8):
        Q += out[4 * i:4 * i + 4] + [R[(i + 1) % 8]]
    return Q


def platte(g, w, V, d0, d1, mat=W, **k):
    """Platte vor der Wand: Umriss V = [(s, y)] im Uhrzeigersinn von außen gesehen"""
    k = k or WK
    flaeche(g, w, V, d1, mat, **k)
    if d1 - d0 > lmlib.GROB:
        g.sweep(mat, V, [(0, d0), (0, d1)], w=w, plane='v', closed=True, smooth=False, **k)


def leiste(g, w, s0, s1, prof, mat=W, **k):
    g.sweep(mat, [(s0, 0), (s1, 0)], prof, w=w, caps=True, **(k or WK))


# ---------------------------------------------------------------- Fenster
def schweif(s, y, b=1.22, e=.88, h=.25, n=9):
    """Linie der geschweiften Verdachung: waagerechte Enden, dazwischen flacher Bogen"""
    n = 5 if lmlib.GROB else n
    r = (e * e + h * h) / (2 * h)
    return [(s - b, y)] + [(s + x, y + h - r + math.sqrt(r * r - x * x)) for x in np.linspace(-e, e, n)] + [(s + b, y)]


def verdachung(g, w, s, y, m=1.0, d=0.0, aus=.17):
    """Verdachung: flache Blende mit Ohren, davor das profilierte Gesims und der doppelte Schlussstein; y = Oberkante der waagerechten Enden, m = Maßstab"""
    q = schweif(s, y, 1.22 * m, .88 * m, .25 * m)
    v = d + .055 * m
    if not lmlib.GROB or m > .8:
        platte(g, w, q + [(s + 1.22 * m, y - .16 * m), (s + 1.15 * m, y - .19 * m), (s + 1.08 * m, y - .28 * m), (s - 1.08 * m, y - .28 * m), (s - 1.15 * m, y - .19 * m), (s - 1.22 * m, y - .16 * m)], d - .01, v)
    q = schweif(s, y - .055 * m, 1.06 * m, .82 * m, .24 * m)
    pr = [(0, d), (0, d + aus), (-.035 * m, d + aus), (-.055 * m, d + aus * .84), (-.10 * m, d + aus * .74), (-.13 * m, d + aus * .55), (-.18 * m, d + aus * .46), (-.21 * m, d + aus * .20), (-.215 * m, d)]
    if lmlib.GROB:
        pr = [(0, d), (0, d + aus), (-.215 * m, d + .07), (-.215 * m, d)]
    g.sweep(W, q, pr, w=w, plane='v', caps=True, **WK)
    if lmlib.GROB and m < .8:
        return
    f = lambda b0, y0, b1, y1, yk: [(s - b0 * m, y + y0 * m), (s - b1 * m, y + y1 * m), (s, y + yk * m), (s + b1 * m, y + y1 * m), (s + b0 * m, y + y0 * m)]
    platte(g, w, f(.30, .06, .33, .33, .52), d, d + .12 * m)
    platte(g, w, f(.105, -.33, .185, .30, .44), d, d + aus + .06 * m, **HE)


def sprossen(g, w, o, d, felder, nx=2, ny=3):
    """feine Sprossen in den Feldern [(s0, s1, y0, y1)] eines Holzfensters"""
    if lmlib.GROB:
        return
    gr, g.grp = g.grp, 'nah'
    for a, b, u, v in felder:
        for i in range(1, nx):
            x = a + (b - a) * i / nx
            g.box(w, x - .011, x + .011, u, min(v, float(o.hi(x))), d, d + .022, 'Rahmen', faces='flr', **ZK)
        for j in range(1, ny):
            y = u + (v - u) * j / ny
            h = o.half(y)
            p, q = max(a, o.c - h), min(b, o.c + h)
            if q - p > .06:
                g.box(w, p, q, y - .011, y + .011, d, d + .022, 'Rahmen', faces='ftb', **ZK)
    g.grp = gr


def holzfenster(g, w, o, d, dep, n=4, mat=W):
    """Laibung, Glas und Eichenrahmen mit n Reihen zu je zwei Flügeln"""
    g.fenster(w, o, dep, d, None, mat, GL, 2, n, .055, .07, 'Rahmen', **WK)
    F = []
    for i in range(n):
        u, v = (o.y0 + (o.top - o.y0) * k / n for k in (i, i + 1))
        F += [(o.a + .07, o.c, u, v), (o.c, o.b - .07, u, v)]
    sprossen(g, w, o, d - dep + .02, F)


def fensterops(s, lang):
    return [Op(s, 1.32, 8.28, 11.72, 'seg', rise=.22)] + ([Op(s, 1.32, 4.66, 8.02)] if lang else [])


def fenster(g, w, s, lang=True, bogig=True):
    """Kirchenfenster in weißem Putzrahmen: äußere Blende mit Ohren, erhabene innere Fasche, Zwischenriegel, Verdachung, Sohlbank mit Schürze"""
    O = fensterops(s, lang)
    for o in O:
        if lmlib.FLACH:
            o.flach = True
    u = 4.60 if lang else 8.24
    g.panel(w, s - .90, s + .90, u, 12.0, O, .09, W, **WK)
    for q in (-1, 1):
        a = sorted((s + q * .90, s + q * 1.075))
        g.rect(w, a[0], a[1], u, 12.0, .05, W, **WK)
        if not lmlib.GROB:
            v = Wand([w.xz(s + q * .90, .05), w.xz(s + q * .90, .09)][::-q])
            g.rect(v, 0, v.L, u, 12.0, 0, W, **WK)
            v = Wand([w.xz(s + q * 1.075, 0), w.xz(s + q * 1.075, .05)][::-q])
            g.rect(v, 0, v.L, u, 12.0, 0, W, **WK)
        for y0, y1 in ([(u, 5.55), (7.92, 8.34)] if lang else [(u, 9.22)]):                 # Ohren
            a = sorted((s + q * 1.06, s + q * 1.135))
            g.box(w, a[0], a[1], y0, y1, 0, .062, W, faces='flrtb', **WK)
        if not lmlib.GROB:
            gr, g.grp = g.grp, 'nah'
            for x, y, d in ((.86, 11.02, .09), (1.035, 10.88, .05)):                          # Tropfen an den Faschen
                for i in range(3):
                    g.box(w, s + q * x - .028 + i * .028 - .009, s + q * x - .028 + i * .028 + .009, y, y + .14, d, d + .02, W, faces='flrb', **WK)
            g.grp = gr
    for o in O:
        holzfenster(g, w, o, .09, .34)
    verdachung(g, w, s, 11.98)
    # Sohlbank und Schürze
    if bogig:
        y = u - .06
        V = [(-1.18, y), (1.18, y), (1.18, y - .28), (.97, y - .31), (.90, y - .38), (.68, y - .47), (.36, y - .55), (0, y - .58), (-.36, y - .55), (-.68, y - .47), (-.90, y - .38), (-.97, y - .31), (-1.18, y - .28)]
    else:
        y = u - .02
        V = [(-1.17, y), (1.17, y), (1.17, 7.95), (-1.17, 7.95)]
    platte(g, w, [(s + a, b) for a, b in V], 0, .055)
    leiste(g, w, s - 1.08, s + 1.08, [(.04, u - .28), (.10, u - .26), (.10, u - .20), (.15, u - .17), (.18, u - .10), (.23, u - .08), (.23, u - .02), (.0, u + .06)])
    if not lmlib.GROB:
        for q in (-1, 1):
            a = sorted((s + q * 1.08, s + q * 1.20))
            g.box(w, a[0], a[1], u - .12, u - .03, 0, .10, W, faces='flrtb', **WK)


# ---------------------------------------------------------------- Wände
def eckquader(g):
    """genutete Eckpfeiler, um jede Ecke gewinkelt"""
    b, v, y0, y1 = .57, .085, .42, 12.90
    n = 28
    h = (y1 - y0) / n
    pr = []
    for i in range(n):
        pr += [(-.016, y0 + i * h), (0, y0 + i * h + .014), (0, y0 + (i + 1) * h - .014), (-.016, y0 + (i + 1) * h)]
    if lmlib.GROB:
        pr = [(0, y0), (0, y1)]
    S = seiten(ring())
    R = ring(v)
    for i in range(8):
        a, e = S[i - 1], S[i]
        g.sweep(W, [a.xz(a.L - b, 0), a.xz(a.L - b, v), R[i], e.xz(b, v), e.xz(b, 0)], pr, smooth=False, **WK)


FRIES = [(.03, 13.36), (.045, 13.60), (.09, 13.84), (.18, 14.05), (.31, 14.22)]


def friestiefe(y):
    return np.interp(y, [q[1] for q in FRIES], [q[0] for q in FRIES])


def kanneluren(g, w, s0, s1):
    """Kehlfries mit rundbogig geschlossenen Kanneluren: erhabene Stege und Zwickel vor der Kehle"""
    n = max(1, int(round((s1 - s0) / .19)))
    t = (s1 - s0) / n
    r, e = t * .39, .028
    yk, yo = 14.02, 14.20
    gr, g.grp = g.grp, 'nah'
    def netz(S, Y, off, nrm):
        S, Y = np.array(S, float), np.array(Y, float)
        N = np.zeros(S.shape + (3,))
        N[...] = nrm
        V, N = w.map(S, Y, friestiefe(Y) + off, N)
        g.grid(W, V, N, np.stack([S, Y], -1), **WK)
    ys = [13.40, 13.62, 13.84, yk]
    al = np.linspace(math.pi, 0, 5)
    for i in range(n + 1):
        x = s0 + i * t
        a, b = (x if i == 0 else x - t / 2 + r), (x if i == n else x + t / 2 - r)
        nm = np.array([0, -.25, .97])
        netz([[a] * 4, [b] * 4], [ys, ys], e, nm)
        for q, ok in ((a, i > 0), (b, i < n)):
            if ok:
                sg = -1 if q == a else 1
                S = np.full((2, 4), q)
                Y = np.array([ys, ys])
                N = np.zeros((2, 4, 3))
                N[..., 0] = sg
                V, N = w.map(S, Y, friestiefe(Y) + np.array([[0], [e]]), N)
                g.grid(W, V, N, np.stack([S, Y], -1), **WK)
        if i < n:
            c = x + t / 2
            sx, sy = c + r * np.cos(al), yk + r * np.sin(al)
            netz(np.stack([sx, sx], 1), np.stack([sy, np.full(5, yo)], 1), e, nm)
            N = np.zeros((5, 2, 3))
            N[..., 0], N[..., 1] = -np.cos(al)[:, None], -np.sin(al)[:, None]
            Y = np.stack([sy, sy], 1)
            V, N = w.map(np.stack([sx, sx], 1), Y, friestiefe(Y) + np.array([[0, e]]), N)
            g.grid(W, V, N, np.stack([Y, Y], -1), **WK)
            netz([[c - t / 2 + (0 if i else 0), c - r], [c - t / 2, c - r]], [[yk, yk], [yo, yo]], e, nm)
            netz([[c + r, c + t / 2], [c + r, c + t / 2]], [[yk, yk], [yo, yo]], e, nm)
    g.grp = gr


def muschel(g, w, s, q):
    """halbes Muschelblatt am Fries neben der Ecke s, Richtung q"""
    if lmlib.GROB:
        return
    gr, g.grp = g.grp, 'nah'
    p = lambda a, r, e: (lambda S, Y: punkt(w, S, Y, float(friestiefe(Y)) + e))(s + q * r * math.cos(a) * .62, 13.42 + r * math.sin(a) * .78)
    g.tube(W, [p(a, .98, .01) for a in np.radians(np.linspace(4, 90, 9))], .016, 5, **WK)
    for a, l in ((8, .86), (24, .90), (41, .92), (58, .92), (75, .92)):
        g.tube(W, [p(math.radians(a + z), l * f, .012 + .02 * math.sin(math.pi * f)) for f, z in ((.10, 0), (.34, 3), (.60, -2), (.82, 2), (1, 0))], [.014, .036, .052, .046, .008], 5, **WK)
    g.grp = gr


def gebaelk(g):
    v = .085
    g.sweep(W, umlauf(v, .62), [(0, 12.88), (.05, 12.89), (.05, 13.02), (.085, 13.03), (.085, 13.16), (.11, 13.18), (.12, 13.24), (.18, 13.31), (.18, 13.36), (-.02, 13.39)], closed=True, smooth=False, **WK)
    g.sweep(W, ring(), FRIES, closed=True, **WK)
    if not lmlib.GROB:
        for w in seiten(ring()):
            kanneluren(g, w, .66, w.L - .66)
            muschel(g, w, .02, 1)
            muschel(g, w, w.L - .02, -1)
    g.sweep(W, ring(), [(.30, 14.20), (.35, 14.22), (.37, 14.29), (.62, 14.32), (.63, 14.30), (.65, 14.30), (.65, 14.43), (.68, 14.45), (.71, 14.54), (.78, 14.61), (.82, 14.62), (.82, 14.68), (.0, 14.74)], closed=True, **WK)
    # Rinne
    g.sweep(B, ring(), [(.83, 14.70), (.86, 14.645), (.93, 14.62), (1.0, 14.65), (1.03, 14.71), (1.03, 14.79), (.99, 14.79), (.90, 14.73), (.80, 14.72)] if not lmlib.GROB else [(.83, 14.66), (1.0, 14.63), (1.03, 14.79), (.86, 14.75)], closed=True, **HE)


def rohr(g, w, s, y0=.1):
    if lmlib.GROB:
        return
    g.tube(B, [punkt(w, s, 14.66, .93), punkt(w, s, 14.46, .92), punkt(w, s, 13.02, .24), punkt(w, s, 12.80, .15), punkt(w, s, y0, .13)], .052, 7, **HE)
    gr, g.grp = g.grp, 'nah'
    for y in (2.6, 5.4, 8.2, 11.0):
        g.tube(B, [punkt(w, s, y - .02, .13), punkt(w, s, y + .02, .13)], .068, 7, **HE)
    g.grp = gr


def waende(g):
    S = seiten(ring())
    for i, w in enumerate(S):
        m = w.L / 2
        if i == 0:
            F = [(m + FX[0], True, True), (m + FX[1], False, False), (m + FX[2], True, True)]
        elif i == 4:
            F = [(m - x, True, True) for x in FX]
        elif i in (2, 6):
            F = [(m, False, True)]
        else:
            F = [(m, True, True)]
        O = [o for s, l, _ in F for o in fensterops(s, l)]
        if lmlib.FLACH:
            for o in O:
                o.flach = True
        if i == 0:
            O.append(tuer())
        if i == 6:
            O.append(westtuer(m))
        g.panel(w, 0, w.L, .40, 13.40, O, 0, P, **PK)
        for s, l, b in F:
            fenster(g, w, s, l, b)
    sockel(g)
    eckquader(g)
    gebaelk(g)
    for i, s in ((1, .68), (6, S[6].L - .68), (3, S[3].L - .92), (5, .70), (7, S[7].L - .70)):
        rohr(g, S[i], s)


def sockel(g):
    """Bruchsteinsockel rundum, an den beiden Portalen unterbrochen"""
    S, R, k = seiten(ring()), ring(), dict(ash=1.0, age=.80)
    (a, b), (c, d) = (A0 - 2.0, A0 + 2.0), (S[6].L / 2 - 1.2, S[6].L / 2 + 1.4)
    for L in ([S[0].xz(b)] + R[1:7] + [S[6].xz(c)], [S[6].xz(d), R[7], R[0], S[0].xz(a)]):
        g.sweep(SA, L, [(.05, UK), (.05, .36), (.0, .44)], **k)
    for w, s0, s1, o in ((S[0], a, b, tuer()), (S[6], c, d, westtuer(S[6].L / 2))):
        g.rect(w, s0, s1, UK, .0, .05, SA, **k)
        for u, v in ((s0, o.a), (o.b, s1)):
            g.rect(w, u, v, .0, .42, .05, SA, **k)


# ---------------------------------------------------------------- Sonnenuhr
def sonnenuhr(g, w):
    """gemaltes Schriftband rund um das Mittelfenster, Punkte aus dem entzerrten Foto (260 Bildpunkte je Meter)"""
    m = w.L / 2 - .04
    q = lambda L: [(m + x / 260 - 2.6, 12.8 - y / 260) for x, y in L]
    k = .012 if not lmlib.FLACH else .05
    TEILE = [
        [(200, 285), (250, 272), (268, 335), (300, 385), (316, 435), (316, 480), (308, 520), (240, 555), (180, 575), (182, 500), (175, 450), (163, 395), (150, 345), (180, 318)],
        [(75, 355), (85, 325), (110, 312), (145, 292), (165, 298), (180, 318), (150, 345), (150, 380), (110, 405), (85, 395)],
        [(250, 272), (275, 268), (295, 290), (298, 320), (272, 340), (264, 322)],
        [(150, 505), (182, 502), (180, 575), (240, 555), (308, 520), (306, 548), (262, 565), (240, 600), (230, 650), (235, 690), (246, 716), (200, 745), (150, 775), (118, 800), (107, 760), (96, 700), (97, 640), (108, 590), (130, 535)],
        [(118, 800), (130, 780), (155, 785), (160, 810), (155, 840), (135, 838), (122, 825)],
        [(246, 716), (270, 740), (285, 775), (295, 830), (298, 890), (290, 960), (285, 1020), (288, 1070), (300, 1120), (308, 1160), (290, 1175), (265, 1165), (250, 1095), (200, 1135), (147, 1155), (150, 1080), (155, 1000), (158, 920), (158, 850), (160, 800), (150, 775), (200, 745)],
        [(147, 1155), (133, 1175), (143, 1220), (165, 1270), (205, 1325), (260, 1375), (320, 1408), (390, 1428), (440, 1430), (520, 1418), (600, 1402), (690, 1395), (780, 1405), (860, 1425), (930, 1432), (1000, 1425), (1070, 1400), (1130, 1360), (1180, 1305), (1220, 1240),
         (1240, 1150), (1245, 1050), (1250, 950), (1250, 888), (1200, 845), (1140, 815), (1120, 800), (1100, 840), (1102, 900), (1102, 980), (1095, 1060), (1085, 1130), (1070, 1180), (1040, 1225), (1000, 1260), (950, 1285), (890, 1285), (820, 1275), (750, 1265), (690, 1262),
         (620, 1268), (540, 1280), (470, 1285), (410, 1285), (360, 1270), (320, 1240), (290, 1200), (262, 1165), (250, 1095), (200, 1135)],
        [(1093, 765), (1110, 755), (1138, 765), (1142, 800), (1125, 812), (1105, 795)],
        [(1130, 255), (1182, 268), (1192, 295), (1215, 300), (1240, 280), (1268, 274), (1300, 312), (1240, 345), (1222, 390), (1215, 450), (1220, 520), (1240, 590), (1265, 660), (1280, 730), (1285, 800), (1280, 860), (1262, 888), (1250, 888), (1200, 845), (1140, 815), (1142, 770),
         (1130, 700), (1105, 620), (1085, 550), (1075, 490), (1078, 430), (1095, 370), (1118, 310)],
        [(1300, 312), (1320, 335), (1315, 370), (1295, 390), (1275, 380), (1240, 345)]]
    for T_ in TEILE:
        V = q(T_)
        flaeche(g, w, V, k, 'PutzWeiss', ash=0, age=.10)
        if lmlib.GROB:
            continue
        gr, g.grp = g.grp, 'nah'
        for (x0, y0), (x1, y1) in zip(V, V[1:] + V[:1]):                                       # gemalte graue Umrisslinie
            t = np.array([x1 - x0, y1 - y0])
            t = t / max(1e-6, np.hypot(*t))
            n = np.array([-t[1], t[0]]) * .008
            X = np.array([(x0, y0) - n, (x1, y1) - n, (x1, y1) + n, (x0, y0) + n])
            v, N = w.map(X[:, 0], X[:, 1], np.full(4, k + .004), np.repeat([[0, 0, 1.0]], 4, 0))
            g.add('RahmenGrau', v, N, np.zeros((4, 2)), [(0, 1, 2), (0, 2, 3)], **ZK)
        g.grp = gr
    if lmlib.GROB:
        return
    gr, g.grp = g.grp, 'nah'

    def strich(c, a, p, e, b):
        """Strich von p nach e im gedrehten Ziffernfeld"""
        u, v = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
        A, E = (np.array(c) + u * z[0] + v * z[1] for z in (p, e))
        t = (E - A) / np.linalg.norm(E - A)
        n = np.array([-t[1], t[0]]) * b / 2
        X = np.array([A - n, E - n, E + n, A + n])
        V, N = w.map(X[:, 0], X[:, 1], np.full(4, k + .006), np.repeat([[0, 0, 1.0]], 4, 0))
        g.add(EI, V, N, np.zeros((4, 2)), [(0, 1, 2), (0, 2, 3)], **ZK)
    ZEI = {'I': (.115, [((0, -.5), (0, .5), .034)]), 'V': (.25, [((-.12, .5), (0, -.5), .034), ((0, -.5), (.12, .5), .013)]), 'X': (.27, [((-.13, .5), (.13, -.5), .034), ((-.13, -.5), (.13, .5), .013)])}
    O_ = np.array([m, 11.95])
    for n, x, y in (('X', 172, 685), ('XI', 295, 1318), ('XII', 655, 1334), ('I', 906, 1362), ('II', 1080, 1294), ('III', 1158, 1115), ('IV', 1178, 915), ('V', 1212, 765), ('VI', 1167, 578), ('VII', 1150, 420)):
        c = np.array(q([(x, y)])[0])
        a = math.atan2(*(O_ - c)[::-1]) - math.pi / 2
        b = -sum(ZEI[z][0] for z in n) / 2
        for z in n:
            for p, e, d in ZEI[z][1]:
                strich(c, a, (b + ZEI[z][0] / 2 + p[0], p[1] * .43), (b + ZEI[z][0] / 2 + e[0], e[1] * .43), d)
            b += ZEI[z][0]
    for x, y in ((222, 947), (497, 1355), (783, 1342), (1007, 1344)):
        c = q([(x, y)])[0]
        for a in (0, math.pi / 2):
            strich(c, a, (-.05, 0), (.05, 0), .045)
    # Zeigerstab parallel zur Erdachse: Fuß, Knoten und Ende aus zwei Fotos geschnitten, Richtung auf 2 Grad gleich der Himmelsachse
    F, R = np.array(punkt(w, m + .02, 11.90, .33)), np.array([.440, -.778, .449])
    E, M = F + R * 4.84, F + R * 2.55
    g.tube(EI, [F - R * .12, E], .019, 6, **ZK)
    g.tube(EI, [M, punkt(w, *q([(1075, 752)])[0], .0)], .013, 5, **ZK)
    g.tube(EI, [M, punkt(w, m + .61, 8.26, .20)], .013, 5, **ZK)
    g.box(w, *(lambda c: (c[0] - .055, c[0] + .055, c[1] - .055, c[1] + .055))(q([(1075, 752)])[0]), 0, .03, EI, **ZK)
    g.grp = gr


# ---------------------------------------------------------------- Hauptportal
def tuer():
    o = Op(A0, 2.20, .0, 3.56, 'arch', n=16)
    o.rise = .86
    o.top = o.y1 + o.rise
    return o


PF = [(2.43, .12), (2.19, .27), (1.99, .42)]                     # gestufte Pfeiler: äußere Kante, Vorsprung
PG = .12                                                          # Grundfläche zwischen den Pfeilern


def pfeilerpfad(m, q, aus=0.0):
    """Grundrisslinie eines Pfeilerbündels, q = Seite; Laufrichtung immer von links nach rechts"""
    L = [(2.43, 0), (2.43, .12), (2.19, .12), (2.19, .27), (1.99, .27), (1.99, .42), (1.43, .42), (1.43, PG - .02)]
    return [(m + q * s, d) for s, d in (L if q < 0 else L[::-1])]


def bogenlinie(m, y, h, e, n):
    r = (e * e + h * h) / (2 * h)
    return [(m + x, y + h - r + math.sqrt(r * r - x * x)) for x in np.linspace(-e, e, n)]


def volute(g, w, s, y, d, r=.125):
    g.scheibe(w, s, y, [(r, d - .10), (r, d + .02), (r * .74, d + .028), (r * .64, d - .012), (r * .40, d + .018), (r * .30, d - .004), (0, d + .035)], 14, SA, **SK)


def ranke(g, w, V, d, r, mat=SA, seg=5, k=None):
    """plastische Ranke: Linienzug [(s, y)] mit auf- und abschwellender Dicke"""
    n = len(V)
    R = [max(.008, r * (.35 + .85 * math.sin(math.pi * min(1, .15 + .85 * i / (n - 1))))) for i in range(n)]
    (a, b), (c, e) = V[0], V[1]
    f = R[0] / max(1e-6, math.hypot(c - a, e - b))
    g.tube(mat, [punkt(w, s, y, d + r * .4) for s, y in [(a + (a - c) * f, b + (b - e) * f)] + list(V)], [.001] + R[:-1] + [.001], seg, **(k or SK))                # beide Enden laufen spitz zu, damit keine Öffnung bleibt


def spirale(c, r, a0, wind, n=12, aus=1.0):
    """C-Schwung: Spirale um c, beginnt außen bei Winkel a0 (Grad)"""
    return [(c[0] + r * (1 - .80 * t) * math.cos(math.radians(a0 + wind * 360 * t)) * aus, c[1] + r * (1 - .80 * t) * math.sin(math.radians(a0 + wind * 360 * t))) for t in np.linspace(0, 1, n)]


def kartusche(g, w, m, q):
    """Wappenkartusche: gewölbter Schild in Rollwerk und Akanthus, nach außen geneigt"""
    c, a, b, al = (m + q * .56, 5.90), .27, .37, math.radians(-q * 28)
    ca, sa = math.cos(al), math.sin(al)
    f = lambda r, t: (c[0] + r * (a * math.cos(t) * ca - b * math.sin(t) * sa), c[1] + r * (a * math.cos(t) * sa + b * math.sin(t) * ca))
    n = 18 if not lmlib.GROB else 8
    T_ = np.linspace(0, 2 * math.pi, n + 1)
    R = (1.0, .82, .5, 0.0)
    S = np.array([[f(r, t) for r in R] for t in T_])
    Dd = np.array([[PG + .10 + .09 * math.sqrt(max(0, 1 - r * r)) for r in R] for t in T_])
    N = np.stack([(S[..., 0] - c[0]) * 1.1, (S[..., 1] - c[1]) * 1.1, np.ones(S.shape[:2])], -1)
    N /= np.linalg.norm(N, axis=-1, keepdims=True)
    V, N = w.map(S[..., 0], S[..., 1], Dd, N)
    g.grid(SA, V, N, S, ash=0, age=.30)
    fl = [f(1.42 + .10 * math.sin(5 * t), t) for t in T_[:-1]]
    platte(g, w, [(x, y) for x, y in fl][::-1], PG - .01, PG + .09, SA, **SK)
    if lmlib.GROB:
        return
    gr, g.grp = g.grp, 'nah'
    g.tube(SA, [punkt(w, *f(1.06, t), PG + .11) for t in T_], .028, 5, **SK)
    P_ = lambda x, y: (m + q * x, y)
    for V in ([P_(.16, 6.28), P_(.30, 6.36), P_(.46, 6.33), P_(.55, 6.24), P_(.50, 6.17)], [P_(.60, 6.33), P_(.75, 6.36), P_(.86, 6.27), P_(.84, 6.16), P_(.76, 6.17)],
              [P_(.88, 6.10), P_(.97, 5.98), P_(.96, 5.85), P_(.88, 5.80)], [P_(.84, 5.62), P_(1.02, 5.68), P_(1.17, 5.62), P_(1.21, 5.52), P_(1.13, 5.47)], [P_(.92, 5.52), P_(1.00, 5.44), P_(.92, 5.40), P_(.86, 5.46)],
              [P_(.20, 5.95), P_(.10, 5.88), P_(.08, 5.76), P_(.16, 5.70), P_(.22, 5.76)], [P_(.28, 5.66), P_(.16, 5.58), P_(.06, 5.60)], [P_(.62, 5.44), P_(.50, 5.40), P_(.42, 5.46), P_(.46, 5.54), P_(.54, 5.52)],
              [P_(.08, 6.14), P_(.18, 6.10), P_(.24, 6.18), P_(.18, 6.24)]):
        ranke(g, w, weich_(V), PG + .08, .048)
    g.grp = gr


def weich_(V, n=3):
    return [tuple(float(t) for t in p) for p in lmlib.weich(V, n)]


def portal(g, w):
    """Sandsteinportal: beiderseits drei gestufte Pfeiler mit ionischen Kapitellen und Gehängen, Wulstfries, aufgebogenes Gesims, Wappenkartuschen unter Krone"""
    m = A0
    o = tuer()
    y0, yk = -.05, 5.08
    alt = dict(ash=0, age=.78)
    # Grundfläche mit Türbogen
    A_ = bogenlinie(m, 5.90, .64, 1.46, 13 if not lmlib.GROB else 5)
    giebelwand(g, w, [(m - 1.46, 5.90)] + A_[1:-1] + [(m + 1.46, 5.90)], y0, [o], PG, SA, **SK)
    g.sweep(SA, o.contour(w.ds), [(0, PG), (0, -.38)], w=w, plane='v', **SK)
    for q in (-1, 1):
        L = pfeilerpfad(m, q)
        g.sweep(SA, L, [(.10, y0), (.10, .42), (.07, .46), (.09, .52), (.09, .58), (.03, .66), (0, .70), (0, 4.24), (.035, 4.27), (.035, 4.33), (.06, 4.36), (.06, 4.40), (0, 4.42), (0, yk)], w=w, smooth=False, **SK)
        g.sweep(SA, L, [(-.02, yk), (.05, yk + .01), (.05, yk + .07), (.02, yk + .08), (.02, yk + .15), (.06, yk + .19), (.10, yk + .26), (.10, yk + .30), (0, yk + .32)], w=w, smooth=False, **SK)
        g.sweep(SA, L, [(0, 5.40), (.022, 5.46), (.036, 5.56), (.040, 5.66), (.034, 5.78), (.018, 5.87), (0, 5.92)], w=w, **SK)
        # Hauptgesims der Pfeiler, oben abgedeckt
        G = [(0, 5.92), (.05, 5.93), (.05, 5.99), (.11, 6.02), (.15, 6.08), (.32, 6.10), (.32, 6.20), (.37, 6.22), (.44, 6.31), (.50, 6.33), (.50, 6.39)]
        g.sweep(SA, L, G, w=w, smooth=False, **alt)
        V = [(2.93, 0), (2.93, .62), (2.69, .62), (2.69, .77), (2.49, .77), (2.49, .92), (.93, .92), (.93, 0)]
        g.poly(SA, [punkt(w, m + q * s, 6.39, d) for s, d in V], n=(0, 1, 0), ash=0, age=.95)
        for (a, b, u, v, d) in ((1.05, 2.30, 6.38, 6.53, .40), (1.05, 2.02, 6.53, 6.66, .28), (.95, 1.75, 6.66, 6.78, .16)):                # Abtreppung über dem Gesims
            s = sorted((m + q * a, m + q * b))
            g.box(w, s[0], s[1], u, v, 0, d, SA, faces='flrt', ash=0, age=.95)
        if not lmlib.GROB:
            gr, g.grp = g.grp, 'nah'
            for s, d in ((1.43, .42), (1.99, .42), (2.19, .27), (2.43, .12)):                                                                # Voluten
                volute(g, w, m + q * (s - (.055 if s > 1.5 else -.055)), 4.90, d + .05)
            p = lambda s, y, e=.0: (m + q * s, y)
            g.box(w, *sorted((m + q * 1.52, m + q * 1.90)), 4.86, 5.00, .42, .47, SA, faces='flrtb', **SK)
            for i in range(7):                                                                                                              # Eierstab
                g.scheibe(w, m + q * (1.55 + .053 * i), 4.93, [(.020, .47), (0, .495)], 6, SA, **SK)
            for s0, s1, d, t in ((1.46, 1.96, .44, .17), (2.02, 2.18, .29, .10), (2.22, 2.42, .14, .11)):                                    # Fruchtgehänge
                V = [(s0 + (s1 - s0) * f, 4.70 - t * 4 * f * (1 - f)) for f in np.linspace(0, 1, 9)]
                g.tube(SA, [punkt(w, m + q * s, y, d) for s, y in V], [.022, .030, .036, .040, .052, .040, .036, .030, .022], 6, **SK)
                for s in (s0, s1):
                    g.tube(SA, [punkt(w, m + q * s, y, d) for y in (4.80, 4.72, 4.62, 4.54)], [.016, .034, .030, .006], 5, **SK)
            g.scheibe(w, m + q * 1.71, 4.52, [(.060, .42), (.065, .47), (.03, .50), (0, .505)], 9, SA, **SK)
            g.grp = gr
        # Kämpfer der Tür
        s = sorted((m + q * 1.08, m + q * 1.45))
        g.sweep(SA, [(s[0], 0), (s[1], 0)], [(PG, 3.38), (PG + .04, 3.39), (PG + .04, 3.45), (PG + .07, 3.48), (PG + .07, 3.53), (PG + .11, 3.57), (PG + .11, 3.62), (PG, 3.64)], w=w, caps=True, smooth=False, **SK)
    # aufgebogenes Mittelgesims
    n = 15 if not lmlib.GROB else 7
    Q = bogenlinie(m, 5.90, .64, 1.46, n)
    g.sweep(SA, Q, [(.46, -.02), (.46, .92), (.40, .92), (.36, .85), (.29, .80), (.27, .74), (.18, .74), (.16, .56), (.10, .52), (.07, .47), (0, .45), (0, PG)], w=w, plane='v', caps=True, smooth=False, **alt)
    # Schlussstein mit Inschrift, seitliche Keilsteine, Gebälkstücke darüber
    k = lambda a, u, b, v: [(m - a, u), (m - b, v), (m + b, v), (m + a, u)]
    platte(g, w, k(.19, 4.24, .405, yk), PG, .36, SA, **dict(ash=0, age=.34))
    for q in (-1, 1):
        V = [(m + q * .20, 4.30), (m + q * .40, yk), (m + q * .80, yk), (m + q * .47, 4.24)]
        platte(g, w, V if q > 0 else V[::-1], PG, .24, SA, **SK)
    e = [(-.02, yk), (.05, yk + .01), (.05, yk + .07), (.02, yk + .08), (.02, yk + .15), (.06, yk + .19), (.10, yk + .26), (.10, yk + .30), (-.10, yk + .32)]
    pf = [(-1.43, PG), (-.82, PG), (-.82, .24), (-.43, .24), (-.43, .36), (.43, .36), (.43, .24), (.82, .24), (.82, PG), (1.43, PG)]
    g.sweep(SA, [(m + s, d) for s, d in pf], e, w=w, smooth=False, **SK)
    g.rect(w, m - .43, m + .43, yk, yk + .3, .35, SA, **SK)
    for q in (-1, 1):
        kartusche(g, w, m, q)
    if not lmlib.GROB:
        schrift(g, w, m, 4.74, .19, 'DEO', SA, .3605, .48, .07, farbe=dict(ash=0, age=.80))
        schrift(g, w, m, 4.60, .085, 'REDDITUM', SA, .3605, .42, .07, farbe=dict(ash=0, age=.74))
        gr, g.grp = g.grp, 'nah'
        for q in (-1, 1):                                                                       # Akanthus über dem Schlussstein
            for V in ([(0, 5.44), (.10, 5.62), (.22, 5.60)], [(0, 5.44), (.18, 5.50), (.30, 5.46)], [(0, 5.44), (.03, 5.66), (.02, 5.80)]):
                ranke(g, w, weich_([(m + q * a, b) for a, b in V]), PG + .10, .040)
            volute(g, w, m + q * .17, 6.30, PG + .10, .075)
        # Krone unter dem Scheitel
        for i in range(7):
            t = -1 + 2 * i / 6
            s = m + .38 * t
            d = PG + .30 * math.sqrt(1.12 - t * t) + .04
            g.tube(SA, [punkt(w, s, 6.50, d), punkt(w, s + .03 * t, 6.60, d + .02), punkt(w, s + .08 * t, 6.70, d + .05)], [.050, .036, .004], 5, ash=0, age=.90)
        g.grp = gr
        for r0, y, h in ((.36, 6.38, .05), (.40, 6.46, .06)):
            V = [(m + r0 * math.cos(a), PG + r0 * .82 * math.sin(a)) for a in np.linspace(math.pi, 0, 11)]
            g.sweep(SA, V, [(0, y - .03), (.02, y), (.02, y + h), (-.08, y + h + .01)], w=w, ash=0, age=.80)
        V = [(m + .34 * math.cos(a), PG + .28 * math.sin(a)) for a in np.linspace(math.pi, 0, 11)]
        g.sweep(SA, V, [(-.30, 6.30), (0, 6.36)], w=w, **SK)
    tuerblatt(g, w, o, 3.40, 6, .38)
    for i in range(2):                                                                          # Schwelle
        g.box(w, m - 1.35 - .3 * i, m + 1.35 + .3 * i, -.15 - .13 * i, .01 - .13 * i, -.42 if i == 0 else 0, .62 + .32 * i, 'StufenSand', faces='flrt', ash=0, age=.45)


def tuerblatt(g, w, o, yk, nx, dep, mat='TuerHolz'):
    """zweiflüglige Eichentür mit Kämpfer und Oberlicht"""
    d = -dep + .02
    if lmlib.FLACH:
        g.rect(w, o.a, o.b, o.y0, yk, .02, mat, ash=0, age=.4)
        s = o.ss(w.ds)
        g.between(w, s, np.full_like(s, yk), o.hi(s), .02, GL, **ZK)
        return
    hk = dict(ash=0, age=.40)
    g.rect(w, o.a, o.b, o.y0, yk, d, mat, **hk)
    s = o.ss(w.ds)
    g.between(w, s, np.full_like(s, yk), np.maximum(o.hi(s), yk), d, GL, **ZK)
    g.sweep(mat, [(o.a, yk)] + o.contour(w.ds)[1:-1] + [(o.b, yk)], [(0, .06), (-.07, .06), (-.07, 0)], w=w, plane='v', base=d, **hk)
    leiste(g, w, o.a, o.b, [(d, yk - .14), (d + .06, yk - .13), (d + .06, yk - .08), (d + .12, yk - .04), (d + .12, yk + .02), (d, yk + .04)], mat, **hk)
    if lmlib.GROB:
        return
    gr, g.grp = g.grp, 'nah'
    g.box(w, o.c - .045, o.c + .045, o.y0, float(o.hi(o.c)), d, d + .07, mat, faces='flr', **hk)
    for i in range(1, nx):
        x = o.a + o.w * i / nx
        if abs(x - o.c) > .05:
            g.box(w, x - .014, x + .014, yk, float(o.hi(x)), d, d + .035, mat, faces='flr', **hk)
    for y in (yk + (o.top - yk) * .36, yk + (o.top - yk) * .70):
        b = o.half(y)
        g.box(w, o.c - b, o.c + b, y - .014, y + .014, d, d + .035, mat, faces='ftb', **hk)
    for q in (-1, 1):
        a, b = sorted((o.c + q * .13, o.c + q * (o.w / 2 - .09)))
        h = yk - .14 - o.y0
        for u, v in ((.10, .30), (.36, .60), (.66, .96)):
            y0, y1 = o.y0 + h * u, o.y0 + h * v
            g.box(w, a + .05, b - .05, y0, y1, d, d + .03, mat, faces='flrtb', c=.02, **hk)
            g.sweep(mat, [(a, y0 - .05), (a, y1 + .05), (b, y1 + .05), (b, y0 - .05)], [(0, d), (0, d + .022), (-.03, d + .022), (-.045, d)], w=w, plane='v', closed=True, **hk)
    g.tube(EI, [punkt(w, o.c + .10, o.y0 + 1.05, d + .02), punkt(w, o.c + .10, o.y0 + 1.05, d + .11), punkt(w, o.c + .20, o.y0 + 1.05, d + .11)], .014, 5, **ZK)
    g.grp = gr


# ---------------------------------------------------------------- Westportal
def westtuer(m):
    o = Op(m + .12, 1.46, .0, 2.62, 'arch', n=14)
    o.rise = .62
    o.top = o.y1 + o.rise
    return o


def westportal(g, w):
    m = w.L / 2 + .12
    o = westtuer(w.L / 2)
    k = dict(ash=0, age=.36)
    g.panel(w, m - 1.42, m + 1.42, -.05, 4.10, [o], .10, SA, **k)
    g.sweep(SA, o.contour(w.ds), [(0, .10), (0, -.34)], w=w, plane='v', **k)
    for q in (-1, 1):
        a, b = sorted((m + q * .98, m + q * 1.42))
        L = [(a, 0), (a, .24), (b, .24), (b, 0)]
        g.sweep(SA, L, [(.06, -.05), (.06, .36), (.03, .42), (0, .46), (0, 3.30), (.03, 3.33), (.03, 3.40), (.06, 3.43), (.06, 3.50), (.02, 3.53), (.02, 3.62), (.07, 3.66), (.07, 3.74), (.11, 3.79), (.11, 3.86), (0, 3.90), (0, 4.10)], w=w, smooth=False, **k)
        s = sorted((m + q * .72, m + q * .99))
        leiste(g, w, s[0], s[1], [(.10, 2.46), (.15, 2.48), (.15, 2.56), (.20, 2.60), (.20, 2.66), (.10, 2.68)], SA, **k)
    platte(g, w, [(m - .16, 3.02), (m - .34, 4.10), (m + .34, 4.10), (m + .16, 3.02)], .10, .30, SA, **k)
    L = [(m - 1.42, 0), (m - 1.42, .24), (m - .98, .24), (m - .98, .12), (m - .36, .12), (m - .36, .32), (m + .36, .32), (m + .36, .12), (m + .98, .12), (m + .98, .24), (m + 1.42, .24), (m + 1.42, 0)]
    g.sweep(SA, L, [(0, 4.08), (.05, 4.10), (.05, 4.18), (.12, 4.22), (.24, 4.25), (.24, 4.34), (.30, 4.38), (.36, 4.45), (.36, 4.50), (-.10, 4.52)], w=w, smooth=False, ash=0, age=.44)
    # geschweiftes Bleidach
    Y = [(.62, 4.49), (.60, 4.56), (.40, 4.62), (.22, 4.74), (.10, 4.92), (0, 5.02)]
    E = [(1.80, 4.49), (1.78, 4.56), (1.64, 4.62), (1.52, 4.74), (1.44, 4.92), (1.40, 5.02)]
    R = [[(m - e[0], y[1], 0), (m - e[0], y[1], y[0]), (m + e[0], y[1], y[0]), (m + e[0], y[1], 0)] for y, e in zip(Y, E)]
    n, t = w.n[0], w.t[0]
    for A, C in zip(R[:-1], R[1:]):
        for i, r in ((0, (-t[0], .3, -t[1])), (1, (n[0], .5, n[1])), (2, (t[0], .3, t[1]))):
            fuge(g, ZI, [punkt(w, *A[i]), punkt(w, *A[i + 1]), punkt(w, *C[i + 1]), punkt(w, *C[i])], r, **ZK)
    if not lmlib.GROB:
        gr, g.grp = g.grp, 'nah'
        for s in (-.9, -.3, .3, .9):
            g.tube(ZI, [punkt(w, m + s, y[1] + .01, y[0] + .005) for y in Y], .014, 4, **ZK)
        g.grp = gr
    tuerblatt(g, w, o, 2.56, 4, .34, 'TuerBraun')
    g.box(w, m - 1.0, m + 1.0, -.15, .01, -.36, .50, 'StufenSand', faces='flrt', ash=0, age=.45)


# ---------------------------------------------------------------- Dach
def gaube(g, w, s):
    """weiße Gaube mit Stichbogenfenster, Schlussstein und geschweifter Verdachung, Wangen verputzt"""
    d = .20
    o = Op(s, .74, 15.96, 17.10, 'seg', rise=.13)
    if lmlib.FLACH:
        o.flach = True
    g.panel(w, s - .56, s + .56, 15.72, 17.60, [o], d, W, **WK)
    g.fenster(w, o, .16, d, None, W, GL, 2, 2, .04, .055, 'Rahmen', **WK)
    y = (o.y0 + o.top) / 2
    sprossen(g, w, o, d - .14, [(a, b, u, v) for a, b in ((o.a + .05, o.c), (o.c, o.b - .05)) for u, v in ((o.y0, y), (y, o.top))], 1, 2)
    if not lmlib.GROB:
        g.sweep(W, [(s - .43, 15.90)] + [(a + (.06 if a > s else -.06) * 1, b + .06) for a, b in o.contour(w.ds)[1:-1]] + [(s + .43, 15.90)], [(0, d), (0, d + .03), (-.06, d + .03), (-.06, d)], w=w, plane='v', **WK)
    leiste(g, w, s - .70, s + .70, [(d - .06, 15.60), (d + .05, 15.62), (d + .06, 15.68), (d + .12, 15.72), (d + .12, 15.77), (d, 15.80)])
    verdachung(g, w, s, 17.62, .62, d, .13)
    Y = [15.62, 15.76, 16.28, 16.95, 17.60]
    n, t = w.n[0], w.t[0]
    for q in (-1, 1):
        x = s + q * .555
        V = [punkt(w, x, 15.62, d)] + [punkt(w, x, 17.60, d)] + [punkt(w, x, y, mans(y) - .12) for y in Y[::-1]]
        fuge(g, P, V, (t[0] * q, 0, t[1] * q), **PK)
        if not lmlib.GROB:                                                                      # Gesims an den Wangen
            v = Wand([w.xz(x, mans(17.6) - .15), w.xz(x, d + .10)][::-q])
            g.sweep(W, [(0, 0), (v.L, 0)], [(0, 17.42), (.04, 17.44), (.07, 17.51), (.17, 17.56), (.212, 17.59), (.212, 17.63), (0, 17.64)], w=v, caps=True, **WK)
    L = schweif(s, 17.635, .76, .55, .155, 7)
    g.sweep(B, L, [(.02, d - .02), (.02, d + .16), (-.02, d + .16), (-.045, d + .12), (-.045, d + .02)], w=w, plane='v', caps=True, **HE)
    for (a, ya), (b, yb) in zip(L[:-1], L[1:]):                                                 # Dach der Gaube
        g.dach(T, [punkt(w, a, ya, d + .155), punkt(w, b, yb, d + .155), punkt(w, b, yb + .02, mans(yb) - .15), punkt(w, a, ya + .02, mans(ya) - .15)], **TK)


def dach(g):
    M = MANS if not lmlib.GROB else [MANS[0], MANS[2], MANS[4], MANS[-1]]
    dach_ring(g, T, [(ring(o), y) for o, y in M], **TK)
    g.sweep(B, ring(), [(-1.80, 20.17), (-1.68, 20.20), (-1.64, 20.27), (-1.66, 20.36), (-1.74, 20.42), (-1.72, 20.56), (-1.62, 20.68), (-1.56, 20.78), (-1.56, 20.88), (-1.90, 20.97)] if not lmlib.GROB else [(-1.80, 20.17), (-1.62, 20.24), (-1.56, 20.88), (-1.90, 20.97)], closed=True, **HE)
    R, y0 = ring(-1.70), 20.90
    e, f = (CX + RF, CZ), (CX - RF, CZ)
    Z = [f, e, e, e, e, f, f, f]                                                                # Firstpunkt je Ecke
    for i in range(8):
        j = (i + 1) % 8
        q = [(R[i][0], y0, R[i][1]), (R[j][0], y0, R[j][1]), (Z[j][0], FI, Z[j][1])] + ([(Z[i][0], FI, Z[i][1])] if Z[i] != Z[j] else [])
        g.dach(T, q, **TK)
    if not lmlib.FLACH:
        k = dict(ash=0, age=.36)
        g.tube(T, [(f[0], FI + .02, CZ), (e[0], FI + .02, CZ)], .10, 6, **k)
        for i in range(8):
            g.tube(T, [(R[i][0], y0 + .03, R[i][1]), (Z[i][0], FI + .02, Z[i][1])], .09, 6, **k)
            g.tube(T, [(ring(o)[i][0], y + .03, ring(o)[i][1]) for o, y in M], .10, 6, **k)
    if not lmlib.GROB:                                                                          # Schneefanggitter auf dem Dachbruch
        gr, g.grp = g.grp, 'nah'
        for w in seiten(ring(-1.62)):
            for y in (20.98, 21.17):
                g.tube(EI, [punkt(w, 0, y), punkt(w, w.L, y)], .010, 4, **ZK)
            n = int(w.L / .17)
            for i in range(n):
                s = (i + .5) * w.L / n
                g.box(w, s - .007, s + .007, 20.88, 21.20, -.007, .007, EI, faces='flr', **ZK)
        g.grp = gr
    for i, w in enumerate(seiten(ring())):
        for s in ((w.L / 2 + x for x in (-4.15, .03, 4.30)) if i in (0, 4) else (w.L / 2,)):
            gaube(g, w, s)


# ---------------------------------------------------------------- Dachreiter
def acht(o=0.0):
    return lmlib.achteck(TA + o, TB + o * math.tan(math.pi / 8), (TX, TZ))


def turm(g):
    y0 = 21.6
    for w in seiten(acht(.04)):
        g.rect(w, 0, w.L, y0, 26.45, 0, D, **DK)
    # Schürze zwischen Sockel und Schaft
    g.sweep(B, acht(), [(.03, 26.16), (.10, 26.18), (.14, 26.24), (.36, 26.32), (.37, 26.37)], closed=True, **HE)
    dach_ring(g, D, [(acht(.38), 26.36), (acht(.16), 26.55), (acht(-.02), 26.86)], **DK)
    for i, w in enumerate(seiten(acht())):
        haupt = i % 2 == 0
        m = w.L / 2
        if not haupt:
            g.rect(w, 0, w.L, 26.7, 32.2, 0, D, **DK)
            continue
        for a, b in ((0, m - .86), (m + .86, w.L)):
            g.rect(w, a, b, 26.7, 32.2, 0, D, **DK)
        g.rect(w, m - .86, m + .86, 31.52, 32.2, 0, D, **DK)
        k = dict(ash=0, age=.40)
        lam = [Op(m + q * .37, .66, 27.80, 29.32) for q in (-1, 1)]
        for o in lam:
            if lmlib.FLACH:
                o.flach = True
        g.panel(w, m - .86, m + .86, 26.7, 31.52, lam, -.05, H, **k)
        for o in lam:
            if lmlib.GROB:
                g.rect(w, o.a, o.b, o.y0, o.y1, -.07 if not lmlib.FLACH else .01, 'LadenBraun', ash=0, age=.62)
                continue
            g.sweep(H, o.contour(w.ds) + [(o.a, o.y0)], [(0, -.05), (0, -.22)], w=w, plane='v', **k)
            g.rect(w, o.a, o.b, o.y0, o.y1, -.22, 'LadenBraun', ash=0, age=.95)
            gr, g.grp = g.grp, 'nah'
            for j in range(17):
                y = o.y0 + (j + .5) * (o.y1 - o.y0) / 17
                g.dach('LadenBraun', [punkt(w, o.a, y - .045, -.075), punkt(w, o.b, y - .045, -.075), punkt(w, o.b, y + .045, -.17), punkt(w, o.a, y + .045, -.17)], ash=0, age=.36)
                g.rect(w, o.a, o.b, y - .062, y - .045, -.075, 'LadenBraun', ash=0, age=.30)
            g.sweep(H, [(o.a - .045, o.y0 - .045), (o.a - .045, o.y1 + .045), (o.b + .045, o.y1 + .045), (o.b + .045, o.y0 - .045)], [(0, -.05), (0, -.02), (-.045, -.02), (-.045, -.05)], w=w, plane='v', closed=True, ash=0, age=.20)
            g.grp = gr
        if not lmlib.GROB:
            gr, g.grp = g.grp, 'nah'
            for q in (-1, 1):                                                                   # Laibung zwischen Schiefer und Bretterfeld, Leiste
                v = Wand([w.xz(m + q * .86, -.05), w.xz(m + q * .86, 0)][::q])
                g.rect(v, 0, v.L, 26.7, 31.52, 0, D, ash=0, age=.5)
            platte(g, w, [(m - .15, 30.42), (m - .27, 31.50), (m + .27, 31.50), (m + .15, 30.42)], -.05, -.01, H, ash=0, age=.30)
            for q in (-.29, 0, .29):
                g.box(w, m + q - .006, m + q + .006, 26.90, 27.72, -.05, -.042, EI, faces='f', **ZK)
            g.grp = gr
        uhrblatt(g, w, m, 29.87, .66, (10.2, 2.4))
    g.sweep(H, acht(), [(0, 31.46), (.06, 31.50), (.09, 31.58), (.09, 31.64), (0, 31.68)], closed=True, ash=0, age=.75)
    g.sweep(B, acht(), [(0, 31.92), (.07, 31.94), (.09, 32.02), (.22, 32.07), (.24, 32.14), (.42, 32.20), (.46, 32.30), (.60, 32.36), (.63, 32.42), (.63, 32.56), (.3, 32.62)], closed=True, **HE)
    # eingeschwungenes Dach, Hals, Haube
    Q = [(.64, 32.55), (.42, 32.68), (.10, 32.93), (-.24, 33.28), (-.56, 33.74), (-.88, 34.32), (-1.06, 34.95), (-1.15, 35.55), (-1.18, 36.02)]
    if lmlib.GROB:
        Q = [Q[0], Q[2], Q[4], Q[6], Q[8]] if not lmlib.FLACH else [Q[0], Q[3], Q[5], Q[8]]
    dach_ring(g, D, [(acht(o), y) for o, y in Q], **DK)
    g.sweep(B, acht(), [(-1.20, 35.90), (-1.13, 35.96), (-1.11, 36.04), (-1.05, 36.09), (-1.02, 36.14), (-1.02, 36.20), (-1.25, 36.24)], closed=True, **HE)
    kr = lambda a: lmlib.achteck(a, a * .583, (TX, TZ))
    K = [(1.56, 36.18), (1.66, 36.50), (1.69, 36.90), (1.66, 37.35), (1.53, 37.85), (1.32, 38.28), (1.05, 38.68), (.74, 39.05), (.46, 39.36), (.28, 39.62), (.18, 39.90)]
    if lmlib.GROB:
        K = [K[0], K[2], K[4], K[6], K[8], K[10]]
    for (a, y), (b, v) in zip(K[:-1], K[1:]):
        absatz(g, D, kr(a), y, kr(b), v, **DK)
    if not lmlib.GROB:                                                                          # Dachluke der Haube, Bleigrate
        gr, g.grp = g.grp, 'nah'
        for f, q in ((acht, Q), (kr, K)):
            for i in range(8):
                g.tube(D, [(f(o)[i][0], y + .01, f(o)[i][1]) for o, y in q], .028, 4, ash=0, age=.25)
        g.grp = gr
    fernprofil(g, ZI, (TX, TZ), [(.30, 39.62), (.20, 39.92), (.12, 40.30), (.075, 40.95)], 8, **ZK)
    kugel(g, (TX, TZ), 41.20, .275, 'Gold', 14)
    fernprofil(g, EI, (TX, TZ), [(.035, 41.45), (.022, 43.5)], 5, **ZK)
    fahne(g)
    for i, w in enumerate(seiten(acht())):
        if i % 2 == 0:
            luke(g, w)


def uhrblatt(g, w, s, y, R, zeit):
    """weißes Zifferblatt mit römischen Zahlen in dunklem Reif"""
    if lmlib.GROB:
        g.scheibe(w, s, y, [(R, .06), (0, .061)], 18, 'Zifferblatt', **ZK)
        return
    h = Geo()
    uhr(h, w, s, y, R, B, 'Zifferblatt', EI, zeit, 'roemisch')
    # nur Blatt, Zahlen und Zeiger übernehmen, der steinerne Ring entfällt
    h.ch = {k: v for k, v in h.ch.items() if k[1] != B}
    anfuegen(g, h)
    g.scheibe(w, s, y, [(R + .035, -.05), (R + .035, .045), (R - .01, .045), (R - .01, .025)], 32, B, **HE)


def fahne(g):
    """vergoldeter Pfeil mit Scheibe und dunkles Windrosenkreuz darüber"""
    c = np.array([TX, TZ])
    y = 42.62
    q = np.array([math.cos(math.radians(20)), math.sin(math.radians(20))])
    p = lambda a, h: (c[0] + q[0] * a, y + h, c[1] + q[1] * a)
    g.tube('Gold', [p(-.86, 0), p(.62, 0)], .020, 4, **ZK)
    if lmlib.GROB:
        return
    gr, g.grp = g.grp, 'nah'
    w = Wand([tuple(c - q), tuple(c + q)])
    for a, d in ((w, .012), (Wand([tuple(c + q), tuple(c - q)]), .012)):
        s = 1 + (.72 if a is w else -.72)
        a_ = 1 + (-.90 if a is w else .90)
        z = 1 if a is w else -1
        g.scheibe(a, s, y, [(.13, d), (.055, d)], 14, 'Gold', **ZK)
        flaeche(g, a, [(a_, y), (a_ + z * .22, y + .09), (a_ + z * .22, y - .09)], d, 'Gold', **ZK)
    for a in (0, 90):
        o = np.array([math.cos(math.radians(a)), math.sin(math.radians(a))]) * .30
        g.tube(EI, [(c[0] - o[0], 43.02, c[1] - o[1]), (c[0] + o[0], 43.02, c[1] + o[1])], .012, 4, **ZK)
    g.grp = gr


def luke(g, w):
    """kleine Dachgaube des Turmhelms: Fenster in verschieferten Wangen, Dreiecksgiebel mit goldener Kugel"""
    s, d = w.L / 2, -.30
    r = lambda y: float(np.interp(y, [32.55, 32.68, 32.93, 33.28, 33.74, 34.32, 34.95, 35.55], [.64, .42, .10, -.24, -.56, -.88, -1.06, -1.15]))
    o = Op(s, .52, 33.86, 34.86, 'arch' if False else 'rect')
    if lmlib.FLACH:
        o.flach = True
    g.panel(w, s - .39, s + .39, 33.25, 35.0, [o], d, H, ash=0, age=.30)
    g.fenster(w, o, .10, d, None, H, GL, 2, 3, .03, .045, 'Rahmen', ash=0, age=.3)
    t, n = w.t[0], w.n[0]
    for q in (-1, 1):
        x = s + q * .39
        V = [punkt(w, x, 33.25, d), punkt(w, x, 35.0, d)] + [punkt(w, x, y, r(y) - .12) for y in (35.0, 34.32, 33.74, 33.25)]
        fuge(g, D, V, (t[0] * q, 0, t[1] * q), **DK)
        g.dach(ZI if not lmlib.FLACH else D, [punkt(w, s, 35.36, d + .14), punkt(w, s + q * .62, 34.98, d + .14), punkt(w, s + q * .62, 34.98, r(34.98) - .15), punkt(w, s, 35.36, r(35.36) - .15)], **ZK)
        if not lmlib.GROB:
            fuge(g, B, [punkt(w, s, 35.35, d + .14), punkt(w, s + q * .62, 34.97, d + .14), punkt(w, s + q * .62, 34.88, d + .13), punkt(w, s, 35.24, d + .13)], (n[0], 0, n[1]), **HE)
            fuge(g, B, [punkt(w, s, 35.24, d + .13), punkt(w, s + q * .62, 34.88, d + .13), punkt(w, s + q * .62, 34.88, r(34.9) - .1), punkt(w, s, 35.24, r(35.24) - .1)], (0, -1, 0), **HE)
            fuge(g, B, [punkt(w, s + q * .62, 34.985, d + .14), punkt(w, s + q * .62, 34.88, d + .13), punkt(w, s + q * .62, 34.88, r(34.9) - .15), punkt(w, s + q * .62, 34.985, r(34.98) - .15)], (t[0] * q, 0, t[1] * q), **HE)
    flaeche(g, w, [(s - .42, 34.99), (s, 35.27), (s + .42, 34.99)], d + .02, H, ash=0, age=.30)
    c = w.xz(s, d + .06)
    kugel(g, c, 35.56, .095, 'Gold', 8)
    if not lmlib.GROB:
        g.tube(EI, [(c[0], 35.33, c[1]), (c[0], 35.50, c[1])], .025, 5, **ZK)
        leiste(g, w, s - .42, s + .42, [(d, 33.76), (d + .06, 33.78), (d + .06, 33.83), (d, 33.86)], ZI, **ZK)


# ---------------------------------------------------------------- Anbauten
def treppenbau(g):
    """schmaler Treppenbau vor der Nordwand mit eigenem Walm, der in das Mansarddach läuft"""
    z1 = CZ - B0
    Q = [(NX1, z1), (NX1, NZ), (NX0, NZ), (NX0, z1)]
    for i, w in enumerate(Wand([p, q]) for p, q in zip(Q[:-1], Q[1:])):
        O = [Op(w.L / 2 - .06, .36, 11.62, 12.38)] if i == 1 else []
        if lmlib.FLACH:
            for o in O:
                o.flach = True
        g.panel(w, 0, w.L, .40, 14.45, O, 0, P, **PK)
        for o in O:
            g.fenster(w, o, .24, .03, [(.15, 0), (.15, .03), (0, .03)], W, GL, 2, 2, .03, .04, 'Rahmen', **WK)
            leiste(g, w, o.a - .16, o.b + .16, [(0, 11.42), (.05, 11.44), (.05, 11.48), (0, 11.50)])
    q = [(NX1, z1 + .3), (NX1, NZ), (NX0, NZ), (NX0, z1 + .3)]
    g.sweep(SA, q, [(.05, UK), (.05, .36), (0, .44)], ash=1.0, age=.80)
    g.sweep(W, q, [(0, 13.52), (.03, 13.54), (.03, 13.62), (0, 13.64)], **WK)
    g.sweep(W, q, [(0, 14.28), (.06, 14.30), (.09, 14.42), (.20, 14.50), (.20, 14.60), (0, 14.64)], **WK)
    e = .30
    g.sweep(B, q, [(.21, 14.66), (.28, 14.60), (.36, 14.66), (.37, 14.76), (.22, 14.74)], **HE)
    m, zf = (NX0 + NX1) / 2, -7.95
    A_, C_, Y0, Y1 = [(NX0 - e, NZ - e), (NX1 + e, NZ - e)], [(NX0 - e, z1 + .9), (NX1 + e, z1 + .9)], 14.70, 17.15
    f, h = (m, Y1, zf), (m, Y1, z1 + 1.1)
    a, b = ((x, Y0, z) for x, z in A_)
    c, d = ((x, Y0, z) for x, z in C_)
    for V in ([a, b, f], [a, f, h, c], [b, d, h, f]):
        g.dach(T, V, **TK)
    if not lmlib.GROB:
        for V in ([a, f], [b, f], [f, h]):
            g.tube(T, [(x, y + .02, z) for x, y, z in V], .085, 6, ash=0, age=.36)


def sakristei(g):
    """niedriger Anbau an der Ostseite mit weißen Ecken und steilem Biberschwanzwalm gegen die Kirchenwand"""
    x0 = CX + L0
    Q = [(9.02, SZ1), (SX, SZ1), (SX, SZ0), (x0 - .3, SZ0)]
    for i, w in enumerate(Wand([p, q]) for p, q in zip(Q[:-1], Q[1:])):
        c = (2.45, 3.0, 2.0)[i]
        O = [Op(c, 1.0, 1.05, 2.75)]
        if lmlib.FLACH:
            O[0].flach = True
        g.panel(w, 0, w.L, .0, 3.60, O, 0, P, **PK)
        for o in O:
            g.fenster(w, o, .20, .04, [(.16, 0), (.16, .04), (0, .04)], W, GL, 2, 3, .03, .06, 'Rahmen', **WK)
            leiste(g, w, o.a - .20, o.b + .20, [(0, .86), (.08, .89), (.08, .97), (0, 1.0)])
            if i == 0 and not lmlib.GROB:                                                       # Gitter des Südfensters
                gr, g.grp = g.grp, 'nah'
                for j in range(9):
                    s = o.a + (j + .5) * o.w / 9
                    g.tube(EI, [punkt(w, s, o.y0 - .02, .07), punkt(w, s, o.y1 + .06, .07)], .010, 4, **ZK)
                for y in (1.3, 2.5):
                    g.box(w, o.a - .06, o.b + .06, y - .012, y + .012, .055, .08, EI, **ZK)
                g.grp = gr
    v, b = .06, .55
    for (x, z), (ax, az), (bx, bz) in (((SX, SZ1), (-1, 0), (0, -1)), ((SX, SZ0), (0, 1), (-1, 0))):
        n0, n1 = (-az, ax), (-bz, bx)                                                           # Außennormalen beider Seiten
        n0, n1 = ((0, 1), (1, 0)) if z > 0 else ((1, 0), (0, -1))
        L = [(x + ax * b, z + az * b), (x + ax * b + n0[0] * v, z + az * b + n0[1] * v), (x + (n0[0] + n1[0]) * v, z + (n0[1] + n1[1]) * v), (x + bx * b + n1[0] * v, z + bz * b + n1[1] * v), (x + bx * b, z + bz * b)]
        pr = []
        for j in range(8):
            y, h = .30 + j * .40, .40
            pr += [(-.014, y), (0, y + .012), (0, y + h - .012), (-.014, y + h)]
        g.sweep(W, L, pr if not lmlib.GROB else [(0, .3), (0, 3.5)], smooth=False, **WK)
    g.sweep(SA, Q, [(.05, UK), (.05, .24), (0, .32)], ash=1.0, age=.80)
    g.sweep(W, Q, [(0, 3.40), (.07, 3.42), (.07, 3.52), (.12, 3.56), (.12, 3.64), (.22, 3.72), (.26, 3.80), (.32, 3.82), (.32, 3.90), (0, 3.96)], **WK)
    s = (x0 + .02, 7.30, 1.12)
    pr = [(.40, 3.92), (.02, 4.22), (-.40, 4.62)]
    r = lambda o, y: [(9.02 - o, y, SZ1 + o), (SX + o, y, SZ1 + o), (SX + o, y, SZ0 - o), (x0, y, SZ0 - o)]
    R = [r(o, y) for o, y in pr]
    for A, C in zip(R[:-1], R[1:]):
        for i in range(3):
            g.dach(T, [A[i], A[i + 1], C[i + 1], C[i]], **TK)
    for i in range(3):
        g.dach(T, [R[-1][i], R[-1][i + 1], s], **TK)
    if not lmlib.GROB:
        for i in (1, 2):
            g.tube(T, [(q[i][0], q[i][1] + .03, q[i][2]) for q in R] + [s], .085, 6, ash=0, age=.36)
        g.sweep(B, Q, [(.33, 3.86), (.40, 3.82), (.47, 3.87), (.48, 3.96), (.34, 3.94)], **HE)
        for i in (0, 3):                                                                        # Blechanschluss an der Kirchenwand
            g.tube(B, [(q[i][0] + .03, q[i][1] + .03, q[i][2]) for q in R] + [(s[0], s[1] + .03, s[2])], .035, 4, **HE)


def anbau(g):
    """niedriger Anbau vor der Nordostseite: glatter Putzbau mit flachem Blechdach"""
    Q = [(13.28, SZ0), (13.28, -2.79), (6.15, -9.24), (NX1, -9.24)]
    y = 3.35
    for i, w in enumerate(Wand([p, q]) for p, q in zip(Q[:-1], Q[1:])):
        O = [Op(w.L * f, .80, 1.55, 2.60) for f in (.20, .50, .80)] if i == 1 else []
        if lmlib.FLACH:
            for o in O:
                o.flach = True
        g.panel(w, 0, w.L, .40, y, O, 0, P, **PK)
        for o in O:
            g.fenster(w, o, .20, .03, [(.13, 0), (.13, .03), (0, .03)], W, GL, 2, 2, .03, .05, 'Rahmen', **WK)
    g.sweep(SA, Q, [(.05, UK), (.05, .36), (0, .44)], ash=1.0, age=.80)
    g.sweep(W, Q, [(0, 3.12), (.05, 3.14), (.05, 3.22), (.14, 3.28), (.14, 3.35), (0, 3.38)], **WK)
    R = [(13.44, 3.40, SZ0), (13.44, 3.40, -2.86), (6.21, 3.40, -9.40), (NX1, 3.40, -9.40)]
    R += [(NX1, 3.80, -7.2), (5.17, 3.86, -6.90), (9.74, 3.86, -2.30), (9.74, 3.80, SZ0)]
    g.dach('Blechdeck', [R[0], R[1], R[6], R[7]], ash=0, age=.35)
    g.dach('Blechdeck', [R[1], R[2], R[5], R[6]], ash=0, age=.35)
    g.dach('Blechdeck', [R[2], R[3], R[4], R[5]], ash=0, age=.35)
    g.sweep(B, [(x, z) for x, _, z in R[:4]], [(-.02, 3.34), (.05, 3.34), (.06, 3.42), (-.03, 3.43)], **HE)


def kollision(g):
    g.kol(ring(), UK, 14.6)
    g.kol(ring(-1.2), 14.6, 21.0)
    g.kol(acht(), 21.0, 36.0)
    g.kol([(CX + L0 - .5, SZ1), (SX, SZ1), (SX, SZ0), (CX + L0 - .5, SZ0)], UK, 4.4)
    g.kol([(NX0, CZ - B0 + .4), (NX1, CZ - B0 + .4), (NX1, NZ), (NX0, NZ)], UK, 15.5)
    g.kol([(9.7, SZ0), (13.28, SZ0), (13.28, -2.79), (6.15, -9.24), (NX1, -9.24), (NX1, -7.0)], UK, 3.5)
    for q in (-1, 1):
        a, b = sorted((CX + q * 1.43, CX + q * 2.43))
        g.kol([(a, CZ + B0 + .42), (b, CZ + B0 + .42), (b, CZ + B0 - .1), (a, CZ + B0 - .1)], UK, 5.9)


def putzbild(Q, N):
    """leichte Wolken im Putz, unter dem Gebälk und über dem Boden etwas dunkler"""
    a = .10 * np.sin(Q[:, 0] * .7 + Q[:, 1] * .5) * np.sin(Q[:, 2] * .6 - Q[:, 1] * .3)
    return a + .10 * np.clip((1.6 - Q[:, 1]) / 1.6, 0, 1)


def bau():
    g = Geo()
    S = seiten(ring())
    waende(g)
    sonnenuhr(g, S[0])
    portal(g, S[0])
    westportal(g, S[6])
    dach(g)
    turm(g)
    treppenbau(g)
    sakristei(g)
    anbau(g)
    farbbild(g, P, putzbild)
    if not lmlib.GROB:
        kollision(g)
    return g


def umriss():
    """Umrissstufe ab 600 m: geschlossene Körper, Öffnungen als Felder"""
    g = Geo()
    p, k, t, d = dict(ash=0, age=.34), dict(ash=0, age=.30), dict(ash=0, age=.36), dict(ash=0, age=.40)
    S = seiten(ring())
    for i, w in enumerate(S):
        g.rect(w, 0, w.L, UK, 14.6, 0, P, **p)
        for a, b in ((0, .57), (w.L - .57, w.L)):
            g.rect(w, a, b, UK, 12.9, .05, W, **k)
        m = w.L / 2
        for s, l in (((m + FX[0], 1), (m, 0), (m + FX[2], 1)) if i in (0, 4) else ((m, i % 2),)):
            u = 4.6 if l or i == 4 else 8.2
            g.rect(w, s - 1.08, s + 1.08, u - .5, 12.3, .05, W, **k)
            g.rect(w, s - .66, s + .66, 8.28, 11.9, .09, GL, **ZK)
            if u < 5:
                g.rect(w, s - .66, s + .66, u + .06, 8.02, .09, GL, **ZK)
    w = S[0]
    g.box(w, A0 - 2.43, A0 + 2.43, UK, 5.9, 0, .3, SA, faces='flr', ash=0, age=.45)
    platte(g, w, [(A0 - 2.95, 5.9), (A0 - 2.95, 6.4), (A0 - 1.5, 6.4), (A0, 7.0), (A0 + 1.5, 6.4), (A0 + 2.95, 6.4), (A0 + 2.95, 5.9)], 0, .7, SA, ash=0, age=.62)
    g.rect(w, A0 - 1.1, A0 + 1.1, .0, 4.2, .33, 'TuerHolz', ash=0, age=.4)
    for a, b, u, v in ((-2.15, -1.5, 7.9, 11.6), (1.55, 2.2, 7.9, 11.6), (-2.0, 2.0, 7.35, 7.92)):
        g.rect(w, A0 + a, A0 + b, u, v, .06, 'PutzWeiss', ash=0, age=.1)
    w = S[6]
    g.box(w, w.L / 2 - 1.5, w.L / 2 + 1.7, UK, 4.6, 0, .4, SA, faces='flrt', ash=0, age=.4)
    g.sweep(W, ring(), [(0, 12.9), (.10, 13.3), (.28, 14.2), (.80, 14.6), (.98, 14.8)], closed=True, **k)
    dach_ring(g, T, [(ring(.98), 14.76), (ring(.14), 15.76), (ring(-1.72), 20.2)], **t)
    g.sweep(B, ring(), [(-1.76, 20.18), (-1.56, 20.85), (-1.8, 20.95)], closed=True, **HE)
    R, e, f = ring(-1.70), (CX + RF, CZ), (CX - RF, CZ)
    Z = [f, e, e, e, e, f, f, f]
    for i in range(8):
        j = (i + 1) % 8
        g.dach(T, [(R[i][0], 20.9, R[i][1]), (R[j][0], 20.9, R[j][1]), (Z[j][0], FI, Z[j][1])] + ([(Z[i][0], FI, Z[i][1])] if Z[i] != Z[j] else []), **t)
    for i, w in enumerate(S):
        for s in ((w.L / 2 + x for x in (-4.15, .03, 4.30)) if i in (0, 4) else (w.L / 2,)):
            g.box(w, s - .56, s + .56, 15.7, 17.75, -.9, .2, W, faces='flrt', **k)
            g.rect(w, s - .37, s + .37, 15.96, 17.15, .22, GL, **ZK)
    for w in seiten(acht()):
        g.rect(w, 0, w.L, 21.6, 32.2, 0, D, **d)
    g.sweep(D, acht(), [(0, 26.16), (.37, 26.35), (0, 26.86)], closed=True, **d)
    for i, w in enumerate(seiten(acht())):
        if i % 2 == 0:
            m = w.L / 2
            g.rect(w, m - .86, m + .86, 27.0, 31.5, .04, H, ash=0, age=.45)
            g.scheibe(w, m, 29.87, [(.70, .08), (0, .081)], 10, 'Zifferblatt', **ZK)
            g.box(w, m - .42, m + .42, 33.2, 35.2, -.95, -.30, D, faces='flrt', **d)
    g.sweep(B, acht(), [(0, 31.9), (.55, 32.3), (.63, 32.56)], closed=True, **HE)
    dach_ring(g, D, [(acht(o), y) for o, y in ((.64, 32.55), (-.24, 33.28), (-.88, 34.32), (-1.18, 36.1))], **d)
    kr = lambda a: lmlib.achteck(a, a * .583, (TX, TZ))
    K = [(1.56, 36.1), (1.69, 36.9), (1.32, 38.28), (.74, 39.05), (.18, 39.9)]
    for (a, y), (b, v) in zip(K[:-1], K[1:]):
        absatz(g, D, kr(a), y, kr(b), v, **d)
    fernprofil(g, ZI, (TX, TZ), [(.24, 39.7), (.08, 41.0)], 5, **ZK)
    kugel(g, (TX, TZ), 41.2, .40, 'Gold')
    fernprofil(g, EI, (TX, TZ), [(.06, 41.4), (.03, 43.5)], 4, **ZK)
    # Anbauten
    z1 = CZ - B0
    for a, b in (((NX1, z1), (NX1, NZ)), ((NX1, NZ), (NX0, NZ)), ((NX0, NZ), (NX0, z1))):
        v = Wand([a, b])
        g.rect(v, 0, v.L, UK, 14.7, 0, P, **p)
    m, q = (NX0 + NX1) / 2, [(NX0 - .3, 14.7, NZ - .3), (NX1 + .3, 14.7, NZ - .3), (NX1 + .3, 14.7, z1 + .9), (NX0 - .3, 14.7, z1 + .9)]
    f, h = (m, 17.15, -7.95), (m, 17.15, z1 + 1.1)
    for V in ([q[0], q[1], f], [q[0], f, h, q[3]], [q[1], q[2], h, f]):
        g.dach(T, V, **t)
    x0 = CX + L0
    Q = [(9.02, SZ1), (SX, SZ1), (SX, SZ0), (x0, SZ0)]
    s = (x0, 7.3, 1.12)
    for i in range(3):
        v = Wand([Q[i], Q[i + 1]])
        g.rect(v, 0, v.L, UK, 3.9, 0, P, **p)
        o = [(x + (.35 if x > x0 else 0), 3.9, z + (.35 if z > 0 else -.35)) for x, z in (Q[i], Q[i + 1])]
        g.dach(T, o + [s], **t)
    Q = [(13.28, SZ0), (13.28, -2.79), (6.15, -9.24), (NX1, -9.24)]
    for a, b in zip(Q[:-1], Q[1:]):
        v = Wand([a, b])
        g.rect(v, 0, v.L, UK, 3.4, 0, P, **p)
    for V in ([(13.28, 3.4, SZ0), (13.28, 3.4, -2.79), (9.74, 3.86, -2.3), (9.74, 3.8, SZ0)], [(13.28, 3.4, -2.79), (6.15, 3.4, -9.24), (5.17, 3.86, -6.9), (9.74, 3.86, -2.3)], [(6.15, 3.4, -9.24), (NX1, 3.4, -9.24), (NX1, 3.8, -7.2), (5.17, 3.86, -6.9)]):
        g.dach('Blechdeck', V, ash=0, age=.35)
    return g
