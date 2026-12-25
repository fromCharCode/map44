"""Hotel de Saxe am Neumarkt (Quartier IV): Neumarktfront mit 16 Achsen und Balkon, Seite zur Moritzgasse mit 13 Achsen, daran der Neubau aus Naturstein.

Grundriss LoD2, Achsen und Höhen aus entzerrten Fotos (Traufe über das Seitenverhältnis von drei Aufnahmen geprüft), Mansarde, Plattform
und Lichthof nach dem Oberflächenmodell. Die Südostseite und die Hofwände sind ohne Foto schlicht ergänzt.
"""
from barocklib import *
from barocklib import _r

OX, OZ, OY = 772.0, -10.0, 0.0
INFO = {"file": "saxe_a.glb", "x": OX, "z": OZ, "y": OY, "yaw": 0.0, "teilhoehe": 32.0, "zelle": 26.0, "boden": .17,
        "notes": "Hotel de Saxe, Neumarkt 9: Grundriss LoD2, Achsen und Höhen aus entzerrten Fotos, Dächer und Lichthof nach dem Oberflächenmodell."}
ANSICHTEN = {}


def E_(x, z):
    return (x - OX, z - OZ)


GELB, SAND, FELD, HF = 'PutzTasch', 'PutzSand', 'PutzGreige', 'SprosseHell'
NO, NW, KN, SW, SO = E_(778.0, -39.8), E_(749.2, -22.4), E_(754.35, -13.89), E_(769.0, 13.8), E_(793.0, -4.0)
N, W1, W2, S_ = Wand([NO, NW]), Wand([NW, KN]), Wand([KN, SW]), Wand([SW, SO])
NEU = 31.5 - W1.L                                                  # Beginn des Neubaus auf W2
ALT = Wand([NO, NW, KN, tuple(float(v) for v in W2.xz(NEU))])       # Putzbau mit Gurten und Gesims
P = Profil((-.42, 18.05), (.82, 22.1), (4.9, 27.7))
OG = [(5.62, 7.45), (9.38, 11.12), (12.70, 14.45), (15.97, 17.08)]
WEG_ = lambda s: .17
# Lichthof: Wandfuß der vier Hofseiten, dazu die Hofmansarde
HW_, HN, HO, HS = E_(772.55, -15.95), E_(788.2, -25.65), E_(793.95, -17.6), E_(778.4, -4.95)
HOF = [Wand([HO, HS]), Wand([HS, HW_]), Wand([HW_, HN])]
HNO = Wand([HN, HO])                                               # vierte Seite, gehört zum weißen Haus (saxe_b)
PI = Profil((-.18, 18.4), (.62, 22.4), (2.1, 27.7))
TI = 2.1                                                           # Rand der Plattform über dem Hof
GRENZE = 17.0                                                      # Neumarkt 8 stößt auf der Hofnordwand bei dieser Länge an
f_ = lambda w, s, t: tuple(float(v) for v in w.xz(s, -t))


def putzbau(g, w, X, eg, s1, bogen, rohre):
    """Putzfassade: Dreieckgiebel im ersten Geschoss, Sohlbankgesims mit Feldern, Gurt unter dem niedrigen Obergeschoss"""
    ops = []
    for s in X:
        for f, (y0, y1) in enumerate(OG):
            ops.append(fenster(g, w, s, 1.0, y0, y1, 0, 'glatt', HF, 3, SAND, .18, .16 if f == 3 and bogen else 0, spal=4, reihen=(3, 2) if f < 3 else (2, 1)))
        verdachung(g, w, s, 1.0, 7.52, 'giebel', None, .80, .74, .22, 0, SAND, .30)
        rahmenfeld(g, w, s, 1.34, 4.98, 5.38, 0, FELD, SAND, .06)
    wandzug(g, w, 0, s1, 4.65, 17.62, ops, mat=GELB, **KW)
    O = erdgeschoss(g, w, s1, eg, 4.90, GELB, 0, None, 'SteinHell', HF, sh=.62, weg=WEG_)
    putzquader(g, w, O, .04, s1 - .04, .70, 4.56, .48, GELB)
    for a, s, br, y1, *_ in eg:                                     # Markisenkästen über den Läden
        if a != 'x':
            g.box(w, s - br / 2 - .08, s + br / 2 + .08, y1 + .20, y1 + .32, 0, .17, 'PutzWeiss', faces='flrtb', **N0)
    for s in rohre:
        rohr(g, w, s, .5, 17.5, .10, .055)


def balkon(g):
    """Balkon über elf Achsen: Steinplatte auf Konsolen, Eisengeländer zwischen Sandsteinpfosten"""
    w, a, e, t = N, 3.8, 26.9, 1.18
    b = Wand([w.xz(a, 0), w.xz(a, t), w.xz(e, t), w.xz(e, 0)])
    zugleiste(g, SAND, b, 0, b.L, 0, [(-.34, 4.40), (-.14, 4.42), (-.12, 4.52), (-.04, 4.58), (-.03, 4.74), (.05, 4.80), (.05, 4.96), (-.10, 5.0)], False, **KG)
    R = [w.xz(a, 0), w.xz(e, 0), w.xz(e, t), w.xz(a, t)]
    deck(g, 'Granit', [tuple(float(v) for v in p) for p in R], 5.0, age=.4, ash=0)
    g.poly(SAND, [_r(w, a + .2, 4.41, 0), _r(w, e - .2, 4.41, 0), _r(w, e - .2, 4.41, t - .2), _r(w, a + .2, 4.41, t - .2)], n=(0, -1, 0), **KG)
    PF = [4.05, 8.7, 12.4, 18.3, 22.0, 26.65]
    for s in PF:
        konsole(g, w, s, .40, .98, 3.72, 4.41, SAND)
        q = [w.xz(s - .15, t - .34), w.xz(s + .15, t - .34), w.xz(s + .15, t - .04), w.xz(s - .15, t - .04)]
        q = q if flaeche2(q) < 0 else q[::-1]
        g.sweep(SAND, q, [(.03, 5.0), (.03, 5.10), (0, 5.12), (0, 5.74), (.05, 5.78), (.05, 5.86), (-.149, 5.90)], closed=True, **KG)
    def gitter(v, s0, s1, d):
        g.box(v, s0, s1, 5.76, 5.80, d - .03, d + .03, 'Zink', faces='flrtb', **N0)
        g.box(v, s0, s1, 5.12, 5.15, d - .015, d + .015, 'Zink', faces='fbt', **N0)
        vor, g.grp = g.grp, 'nah'
        n = max(2, int((s1 - s0) / .125))
        for i in range(1, n):
            x = s0 + (s1 - s0) * i / n
            g.box(v, x - .009, x + .009, 5.15, 5.76, d - .009, d + .009, 'Zink', faces='flr', **N0)
            if i % 2 == 0:                                         # kleine Ringe im oberen Drittel
                g.scheibe(v, x + .0625, 5.62, [(.045, d - .006), (.045, d + .008), (.028, d + .008)], 8, 'Zink', **N0)
        g.grp = vor
    for u, v in zip(PF, PF[1:]):
        gitter(w, u + .15, v - .15, t - .19)
    for s, q in ((a + .10, 0), (e - .10, 1)):
        v = Wand([w.xz(s, 0), w.xz(s, t - .34)] if q == 0 else [w.xz(s, t - .34), w.xz(s, 0)])
        gitter(v, .02, v.L, 0)


def vorbau(g):
    """flach gewölbter gläserner Eingang unter dem Balkon"""
    a, e, n = 12.55, 19.45, 7
    X = np.linspace(a, e, n + 1)
    D = .14 + .82 * (1 - ((X - (a + e) / 2) / ((e - a) / 2)) ** 2)
    for i in range(n):
        v = Wand([N.xz(X[i], D[i]), N.xz(X[i + 1], D[i + 1])])
        o = Op(v.L / 2, v.L - .09, .20, 3.36)
        g.raum = 4
        g.fenster(v, o, .04, frame=None, mat='TuerDunkel', cols=2 if i == 3 else 1, rows=2, bar=.04, rahmen=.05, glas='GlasHaus', holz='TuerDunkel', **N0)
        g.raum = 0
        lochwand(g, v, 0, v.L, .02, 3.42, [o], mat='TuerDunkel', **N0)
    L = [N.xz(float(x), float(d)) for x, d in zip(X, D)]
    v = Wand(L)
    zugleiste(g, 'BlechDunkel', v, 0, v.L, 0, [(-.03, 3.42), (.06, 3.42), (.06, 3.62), (-.10, 3.65)], False, **N0)
    deck(g, 'BlechDunkel', [tuple(float(q) for q in p) for p in [N.xz(a, 0)] + L + [N.xz(e, 0)]], 3.63, age=.3, ash=0)
    for s, d, q in ((a, D[0], -1), (e, D[-1], 1)):
        g.poly('TuerDunkel', [_r(N, s, y, z) for y, z in ((.02, 0), (.02, d), (3.62, d), (3.62, 0))], n=(N.t[0][0] * q, 0, N.t[0][1] * q), **N0)


def steinfenster(g, w, s, br, y0, y1, rot, d=0.0):
    """Fenster des Neubaus: vortretender Blechrahmen, seitlich ein rotes Glasfeld (rot = -1 links, 1 rechts, 0 ohne)"""
    o = Op(s, br, y0, y1)
    g.raum = 3
    g.fenster(w, o, .20, d=d, frame=[(.075, 0), (.075, .05), (0, .05)], mat='BlechDunkel', cols=2, rows=1, bar=.045, rahmen=.055, glas='GlasHaus', holz='BlechDunkel', **N0)
    g.raum = 0
    if rot:
        a, e = sorted((s + rot * (br / 2 - .02), s + rot * (br / 2 - .47)))
        g.box(w, a, e, y0 + .03, y1 - .02, d - .16, d - .08, 'GlasfeldRot', faces='flr', **N0)
    if y1 - y0 > 2.5:                                              # Brüstungsriegel vor den hohen Fenstern
        g.box(w, s - br / 2, s + br / 2, y0 + .92, y0 + .98, d - .16, d - .07, 'BlechDunkel', faces='ftb', **N0)
    return o


def neubau(g):
    """Natursteinfront an der Moritzgasse mit vier Achsen, Blechkästen im Dach"""
    w, a, e = W2, NEU, W2.L
    X = [s - W1.L for s in (32.95, 35.15, 37.45, 39.72)]
    ops = [steinfenster(g, w, s, 1.28, y0, y1, r) for s in X for y0, y1, r in ((5.0, 7.95, 1), (9.10, 11.10, 1), (12.12, 14.15, 1), (15.32, 17.32, -1))]
    ops += [steinfenster(g, w, X[0] + .22, 1.36, .45, 3.42, 0), steinfenster(g, w, X[1] + .35, 1.32, .45, 3.42, 0)]
    t = Op(38.95 - W1.L, 3.5, -.2, 3.50)                           # Tür und Tor
    g.fenster(w, t, .22, frame=[(.06, 0), (.06, .04), (0, .04)], mat='BlechDunkel', glas=None, **N0)
    m = t.a + 1.05
    g.rect(w, t.a, m - .04, -.2, 3.5, -.16, 'BlechDunkel', **N0)
    vor, g.grp = g.grp, 'nah'
    for i in range(13):
        g.box(w, m + .02, t.b - .03, .20 + i * .25, .42 + i * .25, -.21, -.17, 'BlechDunkel', faces='ftb', **N0)
    g.grp = vor
    g.rect(w, m, t.b, -.2, 3.5, -.21, 'TuerDunkel', **N0)
    g.box(w, m - .05, m + .02, -.2, 3.5, -.21, -.06, 'BlechDunkel', faces='flr', **N0)
    g.scheibe(w, m - .16, 1.2, [(.03, -.16), (.03, -.09), (0, -.08)], 8, 'Edelstahl', **N0)
    lochwand(g, w, a, e, -.9, 17.72, ops + [t], mat='Quarzit', **KW)
    g.sweep('BlechDunkel', [(a, 0), (e, 0)], [(0, 17.70), (.10, 17.72), (.12, 17.98), (.24, 18.0), (.24, 18.10), (-.3, 18.14)], w=w, caps=True, smooth=False, **N0)
    for s in X:
        for yb, h, vor_ in ((18.55, 1.60, .22), (22.25, 1.45, .55)):
            kastengaube(g, w, s, 1.18, h, yb, P, 'BlechDunkel', 'BlechDunkel', vor_, .10)
            d = vor_ - P.t(yb)
            g.box(w, s - .57, s - .12, yb + .03, yb + h - .02, d - .13, d - .06, 'GlasfeldRot', faces='flr', **N0)


def suedseite(g):
    """glatte Seite über dem Nachbarhof: gleiches Steinraster, die Wand reicht bis zur Dachplattform"""
    w, L = S_, S_.L
    X = [3.0 + 2.62 * i for i in range(10)]
    ops = [steinfenster(g, w, s, 1.28, y0, y1, r) for i, s in enumerate(X) for y0, y1, r in ((5.9, 7.95, 1), (9.10, 11.10, 1), (12.12, 14.15, 1), (15.32, 17.32, -1))]
    ops += [steinfenster(g, w, s, 1.28, 1.2, 3.3, 0) for s in X[1::2]]
    lochwand(g, w, 0, L, -.9, 18.05, ops, mat='Quarzit', **KW)
    oben = [steinfenster(g, w, s, 1.28, y0, y1, -1) for s in X[1:] for y0, y1 in ((18.95, 20.85), (22.3, 24.2))]
    lochwand(g, w, 4.3, L, 18.05, 26.4, oben, mat='Quarzit', **KW)
    n = (w.n[0][0], 0, w.n[0][1])
    y = P.y
    for Q in ([(0, 18.05), (.82, 18.05), (.82, 22.1)], [(.82, 18.05), (4.3, 18.05), (4.3, y(4.3)), (.82, 22.1)], [(4.3, 26.4), (4.9, 26.4), (4.9, 27.7), (4.3, y(4.3))], [(4.9, 26.4), (L, 26.4), (L, 27.7), (4.9, 27.7)]):
        g.poly('Quarzit', [_r(w, s, z, 0) for s, z in Q], n=n, **KW)
    g.sweep('Zink', [(4.8, 0), (L, 0)], [(0, 27.55), (.06, 27.55), (.06, 27.95), (-.35, 27.95), (-.35, 27.68)], w=w, caps=True, smooth=False, **N0)
    brandwand(g, W2, W2.L - .12, P, h=.14, b=.24, mat='Zink', oben='Zink', unten=.25)


def lichthof(g):
    """drei Hofseiten mit steilem Ziegeldach und Blechgauben, unten das flache Glasdach der Halle"""
    n = len(HOF)
    for i, w in enumerate(HOF):
        L = w.L
        hofwand(g, [w.xz(0), w.xz(L)], 9.2, 18.25, [(9.95, 11.6), (12.85, 14.6), (15.75, 17.4)], GELB, 2.7, 1.1)
        g.sweep('PutzSand', [(0, 0), (L, 0)], [(0, 18.05), (.12, 18.10), (.16, 18.34), (0, 18.42)], w=w, caps=False, **KG)
        dach(g, w, 0, L if i < 2 else GRENZE, PI, links=(lambda t, v=w, u=HOF[i - 1]: schnitt_s(v, u, t)) if i else (lambda t: schnitt_s(HOF[0], HNO, t)), rechts=(lambda t, v=w, u=HOF[i + 1]: schnitt_s(v, u, t)) if i < n - 1 else None)
        k = max(2, int((L - 1.5) / 3.2))
        for j in range(k):
            kastengaube(g, w, L * (j + .5) / k, 1.15, 1.55, 19.0, PI, 'BlechDunkel', 'RahmenGrau', .12, .10)
    R = [HW_, HN, HO, HS]
    m = np.mean(np.array(R), axis=0)
    I = [tuple(m + (np.array(p) - m) * .52) for p in R]
    for a, b, c, d in zip(R, R[1:] + R[:1], I, I[1:] + I[:1]):
        q = np.cross(np.array([b[0] - a[0], 0, b[1] - a[1]]), np.array([c[0] - a[0], 1.75, c[1] - a[1]]))
        q = q / np.linalg.norm(q) * (1 if q[1] > 0 else -1)
        g.poly('GlasDach', [(a[0], 9.55, a[1]), (b[0], 9.55, b[1]), (d[0], 11.3, d[1]), (c[0], 11.3, c[1])], n=tuple(q), **N0)
        vor, g.grp = g.grp, 'nah'
        k = int(math.dist(a, b) / 1.25)
        for j in range(k + 1):
            u = j / k
            p0, p1 = np.array(a) * (1 - u) + np.array(b) * u, np.array(c) * (1 - u) + np.array(d) * u
            g.tube('RahmenGrau', [(p0[0], 9.58, p0[1]), (p1[0], 11.33, p1[1])], .035, 4, **N0)
        g.grp = vor
    deck(g, 'GlasDach', I, 11.3, age=.1, ash=0)


def plattform(g):
    """Flachdach zwischen Straßen- und Hofmansarde mit Schornsteinen und Technik"""
    t = 4.9
    ho, hs, hw = treff(HOF[0], TI, HNO, TI), treff(HOF[0], TI, HOF[1], TI), treff(HOF[1], TI, HOF[2], TI)
    hn = f_(HOF[2], GRENZE, TI)
    an = f_(N, 0, 0)
    q = np.array(N.xz(0, -1)) - np.array(N.xz(0, 0))
    k = float((np.array(hn) - np.array(an)) @ q)                   # Fußpunkt auf der Grenze zu Neumarkt 8
    R = [f_(N, 0, t), treff(N, t, W1, t), treff(W1, t, W2, t), f_(S_, 4.9, 0), SO, E_(803.0, -11.42), ho, hs, hw, hn, tuple(np.array(an) + q * k)]
    deck(g, 'Dachbahn', R, 27.68, age=.4, ash=0)
    # Brandwand über dem niedrigeren Nachbarn Neumarkt 8
    n = (-N.t[0][0], 0, -N.t[0][1])
    for Q in ([(0, 15.9), (.95, 20.2), (.82, 22.1), (0, 18.0)], [(.95, 20.2), (4.9, 24.3), (4.9, 27.7), (.82, 22.1)], [(4.9, 24.3), (k + TI, 24.3), (k + TI, 27.7), (4.9, 27.7)]):
        g.poly(GELB, [_r(N, 0, y, -d) for d, y in Q], n=n, **KW)
    brandwand(g, N, .12, P, h=.32, b=.26, mat='Zink', oben='Zink', unten=.3)
    g.sweep('Zink', [(0, -4.8), (0, -k)], [(-.02, 27.6), (-.02, 28.0), (.24, 28.0), (.24, 27.66)], w=N, caps=True, smooth=False, **N0)
    for w, s in ((N, 9.9), (N, 14.9), (W2, 10.2), (W2, 15.0), (W2, 17.3), (W2, 22.1)):
        kamin(g, w, s, 6.6, 27.5, 29.1, .42, .34, 'PutzCreme')
    c = E_(767.4, -19.6)
    block(g, [(c[0] - 1.7, c[1] - .7), (c[0] + .7, c[1] - 1.9), (c[0] + 1.7, c[1] + .5), (c[0] - .7, c[1] + 1.8)], 27.6, 29.3, 'TuerRot', 'Dachbahn', .05)
    for x, z, a, h in ((763.0, -18.5, .55, .9), (766.5, -9.5, .5, 1.3), (771.5, -2.0, .55, .8), (775.8, 2.6, .8, .7), (783.5, -1.6, .55, 1.0), (788.6, -5.4, .7, .8), (775.0, -29.0, .6, .9)):
        c = E_(x, z)
        block(g, [(c[0] - a, c[1] - a), (c[0] + a, c[1] - a), (c[0] + a, c[1] + a), (c[0] - a, c[1] + a)], 27.6, 27.7 + h, 'BlechWeiss', 'BlechWeiss', .02)


def bau():
    g = Geo()
    XN = [1.0, 3.0, 4.95, 6.95, 9.40, 11.40, 13.40, 15.40, 17.40, 19.40, 21.70, 23.70, 25.70, 27.72, 29.68, 31.65]
    putzbau(g, N, XN, [('b', 1.9, 2.8, 3.32), ('b', 6.35, 2.4, 3.32), ('g', 10.0, 1.95, 3.32), ('b', 22.95, 2.1, 3.32), ('g', 27.15, 2.6, 3.32), ('b', 31.05, 1.85, 3.32)], N.L, True, (7.95, 20.55))
    putzbau(g, W1, [2.45, 4.65, 6.85, 8.98], [('g', 3.35, 2.45, 3.32), ('b', 6.70, 1.0, 3.32), ('b', 8.90, 1.0, 3.32)], W1.L, False, ())
    k = W1.L
    putzbau(g, W2, [s - k for s in (11.45, 13.65, 15.85, 18.20, 20.52, 22.92, 25.30, 27.65, 30.0)], [('b', 11.45 - k, .92, 3.32), ('b', 13.62 - k, .92, 3.32), ('b', 15.85 - k, .92, 3.32), ('g', 19.4 - k, 2.35, 3.32),
            ('b', 23.05 - k, .92, 3.32), ('b', 25.45 - k, .92, 3.32), ('g', 29.1 - k, 2.2, 3.32)], NEU, False, (.28, 16.95 - k))
    L = ALT.L
    gurt(g, ALT, 0, L, 4.90, 0, SAND, .26, .17)
    gurt(g, ALT, 0, L, 5.56, 0, SAND, .14, .10)
    gurt(g, ALT, 0, L, 15.92, 0, SAND, .20, .12)
    traufe(g, ALT, 0, L, 18.05, 0, SAND, .60)
    balkon(g)
    vorbau(g)
    neubau(g)
    dachzug(g, Wand([NO, NW, KN, SW]), P)
    for w, X in ((N, XN), (W1, [2.55, 4.70, 6.85, 8.98]), (W2, [s - k for s in (11.45, 13.65, 15.85, 18.20, 20.52, 22.92, 25.30, 27.65, 30.0)])):
        for s in X:
            spitzgaube(g, w, s, .08 - P.t(18.75), 18.75, .76, 1.32, 2.0, SAND, HF)
    for w, X in ((N, [1.1] + XN[1:-1]), (W1, [5.6, 7.7]), (W2, [s - k for s in (9.9 + .25, 12.0, 14.3, 16.5, 18.7, 20.9, 23.1, 27.7, 30.0)])):
        for s in X:
            spitzgaube(g, w, s, .06 - P.t(22.45), 22.45, .74, 1.22, 2.2, SAND, HF)
    suedseite(g)
    lichthof(g)
    plattform(g)
    kasten(g, [NO, NW, KN, SW, SO, E_(803.0, -11.42), HO, HN, f_(N, 0, 17.4)], -.4, 22)
    return umfaerben(g, 'Biber', 'BiberNeu')


def strahler():
    return []

