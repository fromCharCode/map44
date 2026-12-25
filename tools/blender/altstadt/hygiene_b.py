"""Deutsches Hygiene-Museum: zwei Ausstellungsflügel und Riegel um den großen Hof.

Außen weiße Wände mit durchlaufendem Glasband unter der Traufe, am Riegel zwei verglaste Treppentürme zwischen schlanken Pfeilern. Teilung aus drei
eingemessenen Fotos. Die Hofseiten sind nur auf Aufnahmen von 1990 zu sehen und nach dem heutigen Luftbild vereinfacht.
"""
from hyglib import *
from hyglib import _r
from akademie_sued import blatt

OX, OZ, OY = 1080.0, 665.0, 0.0
INFO = {"file": "hygiene_b.glb", "x": OX, "z": OZ, "y": OY, "yaw": 0.0, "teilhoehe": 34.0, "zelle": 36.0, "boden": .06,
        "notes": "Deutsches Hygiene-Museum, Ausstellungsflügel: Umriss LoD2, Dächer Oberflächenmodell, Hofseiten sinngemäß."}
H = netz(OX, OZ)
ANSICHTEN = {}
R0, R1, R2, FE, AO, AN = -108.7, -92.2, -87.6, -8.9, 35.4, 23.7     # Riegel außen/innen/Anbau, Flügelende, Außen- und Innenwand der Flügel
G0, G1 = 14.95, 17.78                                              # Glasband
SB = 1.40                                                          # Sockel
PYL = ((21.35, 22.5), (30.35, 31.4))


def traufe_(g, w, s0, s1, caps=True):
    zugleiste(g, 'BlechDunkel', w, s0, s1, 0, [(0, G1), (.30, G1 + .02), (.36, G1 + .08), (.36, TR), (.30, TR + .03), (-.3, TR + .04)], caps, **N0)


def sohlbank_(g, w, s0, s1):
    zugleiste(g, 'BlechDunkel', w, s0, s1, 0, [(0, G0 - .07), (.05, G0 - .06), (.05, G0 - .01), (-.12, G0 + .01)], True, **N0)


def rundfenster(g, w, s):
    """rundes Fenster mit acht Speichen"""
    o = Op(s, 4.56, 10.05 - 2.28, 10.05 + 2.28, 'oval', n=20 if lmlib.GROB else 44)
    g.raum = 2
    g.fenster(w, o, .34, frame=[(.09, 0), (.09, .05), (0, .05)], mat=RG, cols=1, rows=1, rahmen=.10, glas='GlasHaus', holz=RG, **KP)
    g.raum = 0
    for a in range(4):
        c, e = math.cos(math.pi * a / 4) * 2.2, math.sin(math.pi * a / 4) * 2.2
        g.tube(RG, [_r(w, s - c, 10.05 - e, -.28), _r(w, s + c, 10.05 + e, -.28)], .045, 5, **N0)
    return o


def fluegel(g, q):
    w = zug(H, q, (R0, AO), (FE, AO))
    L = lambda u: lage(w, q, u - R0)
    # Erdgeschoss
    ops = fensterreihe(g, w, [L(-17.4 - 3.85 * i) for i in range(21)], 2.6, SB + .02, 3.92, .26)
    ops += [fensterreihe(g, w, [L(u)], br, SB + .02, 3.65, .26, cols=1 if br < 2 else 2)[0] for u, br in ((-106.7, 1.8), (-103.5, 1.6), (-100.0, 2.1))]
    tor = Op(L(-13.35), 3.0, -.5, 3.92)
    g.fenster(w, tor, .22, frame=None, mat=WS, glas=RG, holz=None, sill=False, **KP)
    for i in range(1, 8):                                          # Lamellen des Tors
        g.box(w, tor.a, tor.b, .1 + i * .48, .13 + i * .48, -.20, -.16, 'EisenHell', faces='ftb', **N0)
    unten = sorted(ops, key=lambda o: o.c)
    g.panel(w, 0, w.L, SB, 4.25, unten + [Op(tor.c, 3.0, SB, 3.92)], 0, WS, **KW)
    for s0, s1 in ((0, tor.a), (tor.b, w.L)):
        sockelzug(g, w, s0, s1, -.8, SB)
    a, e = sorted((L(-96.0), L(-10.0)))
    zugleiste(g, ST, w, a, e, 0, [(0, 3.97), (.16, 3.99), (.18, 4.02), (.18, 4.20), (0, 4.25)], True, **KG)
    # weiße Wand mit Rundfenster und zwei kleinen Fenstern
    r = rundfenster(g, w, L(-19.4))
    k = [fensterreihe(g, w, [L(-52.6)], .9, y - .45, y + .45, .2, cols=1)[0] for y in (7.8, 11.55)]
    m = 1.2                                                        # Felder mit Öffnung knapp fassen, der Rest ist glatte Wand
    for x, o, h0 in ((L(-19.4), [r], 2.28 + .9), (L(-52.6), k, .45 + m)):
        lochwand(g, w, x - h0, x + h0, 4.7, G0 - .45, o, mat=WS, **KW)
        for u, v in ((4.25, 4.7), (G0 - .45, G0)):
            g.rect(w, x - h0, x + h0, u, v, 0, WS, **KW)
    for u0, u1 in ((-89.7, -52.6 - .45 - m), (-52.6 + .45 + m, -19.4 - 3.18), (-19.4 + 3.18, FE)):
        wandfeld(g, w, *sorted((L(u0), L(u1))), 4.25, G0)
    for y0, y1 in ((4.25, 9.28), (9.78, G0)):                      # hier läuft das Gurtgesims des Riegels noch ein Stück mit
        wandfeld(g, w, *sorted((L(R0), L(-89.7))), y0, y1)
    glasband(g, w, 0, w.L, G0, G1)
    sohlbank_(g, w, 0, w.L)
    traufe_(g, w, 0, w.L, False)
    # Stirnwand über dem Kopfbau und verglaster Gang zum Hochbau
    s = zug(H, q, (FE, AO), (FE, 26.4))
    wandfeld(g, s, 0, s.L, 9.9, G0)
    glasband(g, s, 0, s.L, G0, G1)
    sohlbank_(g, s, 0, s.L)
    traufe_(g, s, 0, s.L, False)
    gang = zug(H, q, (FE, 26.4), (4.5, 26.4))
    glasband(g, gang, 0, gang.L, G0 - .35, G1)
    traufe_(g, gang, 0, gang.L)
    e = zug(H, q, (4.5, 26.4), (4.5, 25.1))
    g.rect(e, 0, e.L, G0 - .35, G1 + .05, 0, 'GlasProfil', **N0)
    for y, n in ((G0 - .35, -1), (TR, 1)):
        P = ring(H, q, [(FE, 25.1), (4.5, 25.1), (4.5, 26.4), (FE, 26.4)])
        g.poly('Zink', [(x, y, z) for x, z in P], n=(0, n, 0), **KT)
    # Dach
    platte(g, 'Dachbahn', H, [(R0, q * AO, TR + .03), (FE, q * AO, TR + .03), (FE, q * AN, 17.1), (R1, q * AN, 17.1)], age=.4, ash=0)
    for u in (-93.7, -75.5, -57.5, -39.4) + ((-22.3,) if q > 0 else ()):
        oberlicht(g, u, q * 30.7, 2.6, 1.2, 17.35)
    # Hofseite
    h = zug(H, q, (-21.3, AN), (R1, AN))
    X = [h.L * (i + .5) / 18 for i in range(18)]
    o = fensterreihe(g, h, X, 2.4, 2.45, 4.0, .2) + fensterreihe(g, h, X, 2.4, 6.4, 8.2, .2)
    lochwand(g, h, 0, h.L, -.6, 8.8, o, mat=WS, **KW)
    wandfeld(g, h, 0, h.L, 8.8, 17.0)
    zugleiste(g, 'BlechDunkel', h, 0, h.L, 0, [(0, 16.94), (.16, 16.96), (.18, 17.10), (-.3, 17.13)], True, **N0)
    kasten(g, ring(H, q, [(R0, AO), (FE, AO), (FE, AN), (R1, AN), (R1, 0), (R0, 0)]), -.8, TR)


def oberlicht(g, u, v, l, b, y):
    quader(g, H, u - l / 2, u + l / 2, v - b / 2, v + b / 2, y - .5, y + .38, 'BlechWeiss', False, **KT)
    platte(g, 'Milchglas', H, [(u - l / 2, v - b / 2, y + .40), (u + l / 2, v - b / 2, y + .40), (u + l / 2, v + b / 2, y + .40), (u - l / 2, v + b / 2, y + .40)], age=.1, ash=0)


# ---------------------------------------------------------------- Riegel
def riegel(g):
    w = Wand([H(R0, -AO), H(R0, AO)])
    s = lambda v: v + AO
    X = [(v, 3.2) for v in (-10.5, -6.3, -2.1, 2.1, 6.3, 10.5)] + [(q * v, b) for q in (-1, 1) for v, b in ((19.7, 2.0), (24.2, 3.1), (28.35, 3.1), (32.9, 2.2))]
    ops = [fensterreihe(g, w, [s(v)], b, SB + .02, 3.65, .26, cols=2 if b < 3 else 4)[0] for v, b in sorted(X)]
    g.panel(w, 0, w.L, SB, 4.1, ops, 0, WS, **KW)
    wandfeld(g, w, 0, w.L, 4.1, 9.28)
    sockelzug(g, w, 0, w.L, -.6, SB)
    kanten = [-AO, -PYL[1][1], -PYL[1][0], -PYL[0][1], -PYL[0][0], PYL[0][0], PYL[0][1], PYL[1][0], PYL[1][1], AO]
    for i in range(0, 10, 2):
        a, b = s(kanten[i]), s(kanten[i + 1])
        if i in (2, 6):                                            # Treppentürme, siehe turm()
            continue
        wandfeld(g, w, a, b, 9.78, G0)
        if i == 4:                                                 # Mittelteil: an beiden Enden abgesetzte Felder
            for x0, x1 in ((a, s(-17.4)), (s(-17.4), s(17.4)), (s(17.4), b)):
                glasband(g, w, x0, x1, G0, G1)
            for v in (-17.4, 17.4):
                g.box(w, s(v) - .14, s(v) + .14, G0, G1, -.12, .02, 'BlechDunkel', faces='flr', **N0)
        else:
            glasband(g, w, a, b, G0, G1, feld=4.0)
        sohlbank_(g, w, a, b)
        traufe_(g, w, a, b, False)
    for q in (-1, 1):
        turm(g, w, s, q)
    # Gurtgesims, läuft um beide Ecken ein Stück an den Flügeln entlang
    z = Wand([H(-89.7, -AO), H(R0, -AO), H(R0, AO), H(-89.7, AO)])
    zugleiste(g, ST, z, 0, z.L, 0, [(0, 9.26), (.30, 9.32), (.42, 9.42), (.44, 9.62), (.40, 9.68)], True, **KG)
    zugleiste(g, 'Zink', z, 0, z.L, 0, [(.40, 9.68), (.46, 9.68), (.46, 9.73), (0, 9.80)], True, **N0)
    platte(g, 'Dachbahn', H, [(R0, -AO, TR + .03), (R0, AO, TR + .03), (R1, AN, 17.1), (R1, -AN, 17.1)], age=.4, ash=0)
    for v in (-9.3, 9.3):
        oberlicht(g, -104.3, v, 1.2, 2.6, 17.65)
    for v in (-16.1, 16.1):
        oberlicht(g, -96.4, v, 1.3, 1.9, 17.25)


def turm(g, w, s, q):
    """verglaster Treppenturm zwischen zwei weißen Pfeilern, darüber ein flaches Zeltdach aus Blech"""
    a, b = sorted((s(q * PYL[0][1]), s(q * PYL[1][0])))
    yu = 11.8
    wandfeld(g, w, a, b, 9.78, yu)
    glasband(g, w, a, b, yu, G1, .10, 2.62, 1.31)
    for y in (13.8, 15.8):
        g.box(w, a, b, y - .04, y + .04, -.10, -.02, 'Edelstahl', faces='ftb', **N0)
    zugleiste(g, 'BlechDunkel', w, a, b, 0, [(0, yu - .06), (.05, yu - .05), (.05, yu), (-.12, yu + .02)], True, **N0)
    traufe_(g, w, a, b, True)
    for i, j in PYL:
        x0, x1 = sorted((s(q * i), s(q * j)))
        P = [w.xz(x0, -.3), w.xz(x0, .55), w.xz(x1, .55), w.xz(x1, -.3)]
        P = P if flaeche2(P) < 0 else P[::-1]
        g.sweep(WS, P, [(0, -.5), (0, 19.08)], closed=True, smooth=False, **KW)
        g.sweep('Zink', P, [(0, 19.08), (.04, 19.08), (.04, 19.15), (-.2, 19.17)], closed=True, **N0)
        g.poly('Zink', [(x, 19.165, z) for x, z in P], n=(0, 1, 0), **N0)
        g.kol(P, -.5, 19.1)
    m = 26.43
    e = lambda u, v, y: (H(u, q * v)[0], y, H(u, q * v)[1])
    A, B, C, D, E = e(R0 - .3, 22.5, 18.05), e(R0 - .3, 30.35, 18.05), e(-100.6, 30.5, 17.95), e(-94.4, m, 17.30), e(-100.6, 22.4, 17.65)
    F, G_ = e(R0 + .6, m, 18.45), e(-101.2, m, 18.80)
    for P in ((A, E, G_, F), (E, D, G_), (D, C, G_), (C, B, F, G_), (A, F, B)):
        poly(g, 'ZinkDach', list(P), age=.1, ash=0)


def hof(g):
    """Hofseite des Riegels als weißes Raster, zwei Anbauten, gepflasterte Terrasse mit Treppe"""
    w = Wand([H(R1, AN), H(R1, -AN)])
    X = [w.L * (i + .5) / 14 for i in range(14)]
    ops = []
    for y0, y1 in ((5.2, 8.0), (10.0, 12.7), (13.3, 16.1)):
        ops += fensterreihe(g, w, X, 2.9, y0, y1, .3)
    lochwand(g, w, 0, w.L, 4.2, 17.0, ops, mat=WS, **KW)
    zugleiste(g, 'BlechDunkel', w, 0, w.L, 0, [(0, 16.94), (.16, 16.96), (.18, 17.10), (-.3, 17.13)], True, **N0)
    for v0, v1, y in ((-9.0, 9.0, 9.42), (9.0, AN, 4.27), (-AN, -9.0, 4.27)):
        P = [H(R1, v1), H(R2, v1), H(R2, v0), H(R1, v0)]
        for i, (a, b) in enumerate(zip(P, P[1:])):
            c = Wand([a, b])
            o = []
            if i == 1:
                n = round(c.L / 3.6)
                for u, t in ((1.0, 3.5),) + (((5.6, 8.4),) if y > 8 else ()):
                    o += fensterreihe(g, c, [c.L * (j + .5) / n for j in range(n)], 2.6, u, t, .2)
            lochwand(g, c, 0, c.L, -.6, y, o, mat=WS, **KW)
            zugleiste(g, 'Zink', c, 0, c.L, 0, [(0, y - .06), (.06, y - .06), (.06, y + .08), (-.3, y + .09)], True, **N0)
        g.poly('Dachbahn', [(x, y + .03, z) for x, z in P], n=(0, 1, 0), age=.4, ash=0)
        kasten(g, P, -.6, y)
    # Terrasse vor dem Hochbau: Belag nur in der Mitte, seitlich Rasen. Lage aller Kanten aus dem Luftbild, Höhen aus dem Oberflächenmodell
    yt, yr, vb = 2.14, 2.25, 12.9
    platte(g, 'PlattenGrau', H, [(-50.3, -vb, yt), (-21.2, -vb, yt), (-21.2, vb, yt), (-50.3, vb, yt)], age=.3, ash=0)
    for v0, v1, ur in ((-AN, -vb, -50.9), (vb, AN, -48.9)):
        for i in range(6):
            a, b_ = ur + (-21.2 - ur) * i / 6, ur + (-21.2 - ur) * (i + 1) / 6
            platte(g, 'Rasen', H, [(a, v0, yr), (b_, v0, yr), (b_, v1, yr), (a, v1, yr)], age=0, ash=0)
        q = vb if v0 > 0 else -vb                                  # Bordkante zum Belag
        quader(g, H, ur, -21.2, min(q, q - math.copysign(.10, q)), max(q, q - math.copysign(.10, q)), 1.9, yr + .02, 'BetonHell', **KG)
    # vier Sitzstufen bis an den Südflügel
    U = (-54.2, -52.85, -51.5, -50.2, -48.9)
    for i, y in enumerate((.67, 1.15, 1.62, yt)):
        v0 = -8.6
        quader(g, H, U[i], U[i + 1] + .3, v0, AN if i < 3 else vb, -.3, y, 'BetonHell', **KG)
    quader(g, H, U[3], U[4], vb, AN, -.3, yt, 'BetonHell', **KG)
    quader(g, H, U[4] - .12, U[4], vb, AN, -.3, yr + .02, 'BetonHell', **KG)
    # Lauftreppe daneben, dreizehn flache Stufen
    n, u0, tr, yu = 13, -54.2, .385, .20
    w = Wand([H(u0, -vb), H(u0, -8.6)])
    st = (yt - yu) / n
    for i in range(n):
        y = yu + st * (i + 1)
        d = -tr * i
        g.sweep('BetonHell', [(0, d), (w.L, d)], [(-.03, y - st - .03), (0, y - .02), (-.01, y), (-tr - .05, y + .001)], w=w, caps=True, smooth=False, **KG)
    # Hochbeet vor dem Nordflügel: Mauer mit heller Deckplatte, darin eine dichte Hecke
    for u0, u1, v0, v1 in ((-54.4, -54.1, -AN, -vb), (-54.1, -49.4, -vb - .3, -vb)):
        quader(g, H, u0, u1, v0, v1, -.4, 2.42, 'BetonHell', False, **KG)
        quader(g, H, u0 - .04, u1 + .04, v0 - .04, v1 + .04, 2.42, 2.50, 'BetonHell', **KG)
    quader(g, H, -51.0, -50.8, -AN, -vb - .3, 1.9, 2.34, 'BetonHell', **KG)
    platte(g, 'Erde', H, [(-54.1, -AN, 2.32), (-51.0, -AN, 2.32), (-51.0, -vb - .3, 2.32), (-54.1, -vb - .3, 2.32)], age=0, ash=0)
    hecke(g, -53.9, -51.2, -AN + .35, -vb - .5, 2.3, 3.15)


def hecke(g, u0, u1, v0, v1, y0, y1):
    """geschnittene Hecke im Hochbeet: dunkler Kern, nah dichtes Blattwerk"""
    rng = np.random.default_rng(5)
    quader(g, H, u0 + .08, u1 - .08, v0 + .08, v1 - .08, y0, y1 - .08, 'Laub', **N0)
    R = [H(u0, v0), H(u1, v0), H(u1, v1), H(u0, v1)]
    w = Wand((R if flaeche2(R) < 0 else R[::-1]) + [(R if flaeche2(R) < 0 else R[::-1])[0]])
    alt, g.grp = g.grp, 'nah'
    for _ in range(int(w.L * (y1 - y0) * 34)):
        blatt(g, w, rng.uniform(0, w.L), rng.uniform(y0, y1), -.05 + rng.uniform(-.05, .08), rng)
    o = Wand([H(u0, v0), H(u0, v1)])
    for _ in range(int((u1 - u0) * (v1 - v0) * 30)):
        blatt(g, o, rng.uniform(0, o.L), y1 - .06 + rng.uniform(-.04, .12), -rng.uniform(0, u1 - u0), rng, True)
    g.grp = alt


def bau():
    g = Geo()
    fluegel(g, 1)
    fluegel(g, -1)
    riegel(g)
    hof(g)
    return g


def strahler():
    return []
