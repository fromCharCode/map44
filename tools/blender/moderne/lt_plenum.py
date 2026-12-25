"""Plenarsaal des Sächsischen Landtags mit Dachplatte auf vier Kreuzstützen, Nordgang, Westflügel und Hofterrasse (Peter Kulka, 1991 bis 1994).

Belegt: runder Saal hinter Glas unter quadratischem Stahldach auf vier Kreuzstützen. Gemessen aus angepassten Fotos, Kataster, Luftbild und
Höhenmodell: Trommel mit 40 Feldern und ihren Reihen, geneigte Scheibe, Stützen, Dachhöhen, Lamellen, Türen, Nordgang, Bänder des Westflügels,
Schriftzug, Becken, Treppe, Splittfeld mit drei Rostplatten. Angenommen: Bestuhlung und Räume, Gliederung der Straßenseite des Nordgangs, Stufen
vor der Terrasse am Altbau, Westende des Beckens unter dem Flügel.
"""
from ltlib import *

MITTE = (55.0, -92.0)
INFO = info('lt_plenum.glb', MITTE, ao_weite=3.0, teilhoehe=8.0, notes='Trommel, Dach und Hofseite aus angepassten Fotos, Innenräume und Straßenseite angenommen')
CX, CZ, R = 79.8, -93.1, 13.44                              # Trommel
FELDER, VERSATZ = 40, 4.2                                   # Teilung und Lage der Sprossen, Grad
REIHEN = [.02, 2.68, 5.50, 8.35, 11.20]
DX, DZ, HALB, KERN = 75.68, -88.82, 21.8, 20.18               # Dachplatte: Mitte, halbe Breite, Trägerkranz
DU, DK, DO = 12.60, 13.55, 13.98                            # Unterkante und Oberkante des Kranzes, Oberkante des Randes
SOFF = 12.95
PX, PZ = (60.3, 90.75), (-103.85, -73.95)                  # Kreuzstützen
HW, HS, HN = 55.75, -69.10, -100.7                          # Glasebenen der Halle
XO, ZN = 95.8, -108.6                                       # Terrassenkanten
HOF = -1.92
GS, GN, GO = -96.0, -107.35, 9.35                           # Nordgang: Südfront, Nordfront, Oberkante


def kreis(grad, r=R):
    a = math.radians(grad)
    return (CX + r * math.cos(a), CZ + r * math.sin(a))


def seg(a, b):
    return Wand([a, b])


# ---------------------------------------------------------------- Dach
def dachplatte(g):
    q = lambda h: [(DX - h, DZ - h), (DX - h, DZ + h), (DX + h, DZ + h), (DX + h, DZ - h)]
    deckel(g, 'LDachplatten', q(HALB - .02), DO, age=.75)
    deckel(g, 'LDachplatten', q(KERN - .05), DO + .13, age=.4)
    zug(g, 'LAlu', q(KERN), [(-.22, DO + .13), (-.22, DO + .20), (0, DO + .20), (0, DO)])
    zug(g, 'LBlende', q(HALB), [(0, DO - .16), (.02, DO - .14), (.02, DO), (0, DO + .004)])
    zug(g, 'LUnterD', q(KERN), [(0, DK), (HALB - KERN, DO - .16)])                    # Untersicht des dünnen Randes
    zug(g, 'LBlende', q(KERN), [(-.30, DU + .30), (-.30, DU + .03), (.06, DU + .03) if lmlib.GROB else (-.30, DU), (.06, DU), (.06, DU + .04), (0, DU + .05), (0, DK)])
    for x0, x1, z0, z1 in ((DX - KERN + .3, DX + KERN - .3, DZ - KERN + .3, DZ + KERN - .3),):
        flaeche(g, 'LUnterD', x0, x1, z0, z1, SOFF, False, 2.475)
    if not lmlib.FLACH:
        # Trägerrost: Hauptträger in den Stützenachsen, dazwischen ein schmalerer
        a, b = DX - KERN + .2, DX + KERN - .2
        c, d = DZ - KERN + .2, DZ + KERN - .2
        for x, br, h in [(p, .44, .33) for p in PX] + [(DX, .26, .24)]:
            balken(g, (x, SOFF, c), (x, SOFF, d), br, h, 'LUnterD')
        for z, br, h in [(p, .44, .33) for p in PZ] + [(DZ, .26, .24)]:
            balken(g, (a, SOFF, z), (b, SOFF, z), br, h, 'LUnterD')
        for w in waende_um(DX - KERN, DX + KERN, DZ - KERN, DZ + KERN):
            n = 16
            for i in range(n):                              # kurze Kragrippen, zum Rand verjüngt
                s = w.L * (i + .5) / n
                P = [(0, DK - .20), (0, DK + .02), (1.18, DO - .24), (1.18, DO - .29)]
                for e in (-.025, .025):
                    p = [w.xz(s + e, o) for o, y in P]
                    g.poly('LUnterD', [(x, y, z) for (x, z), (o, y) in zip(p, P)], n=(w.t[0][0] * (1 if e > 0 else -1), 0, w.t[0][1] * (1 if e > 0 else -1)), **N0)
                if not lmlib.GROB:
                    k, l = P[0], P[3]
                    p = [(*w.xz(s + e, o), y) for e, (o, y) in ((-.025, k), (.025, k), (.025, l), (-.025, l))]
                    g.poly('LUnterD', [(x, y, z) for x, z, y in p], n=(0, -1, 0), **N0)
            if not lmlib.GROB:
                for i in range(1, 8):                       # Blechstöße im Kranz
                    s = w.L * i / 8
                    g.rect(w, s - .012, s + .012, DU + .06, DK, .003, 'LFuge', **N0)
        for i in range(4):                                  # Gratrippen an den Ecken
            sx, sz = (-1, 1, 1, -1)[i], (-1, -1, 1, 1)[i]
            balken(g, (DX + sx * KERN, DK + .02, DZ + sz * KERN), (DX + sx * (HALB - .15), DO - .17, DZ + sz * (HALB - .15)), .05, .20, 'LUnterD')
    # Glasdach über der Saalmitte und das kleine Oberlicht über dem Foyer
    y = DO + .13
    for x0, x1, z0, z1, n, h in ((74.6, 84.95, -98.25, -87.65, 5, .42), (58.95, 62.85, -76.0, -71.95, 3, .26)):
        quader(g, 'LAlu', x0, x1, z0, z1, y, y + h, weite=5)
        deckel(g, 'LDachglas', eck(x0 + .12, x1 - .12, z0 + .12, z1 - .12), y + h + .012)
        if not lmlib.GROB:
            for i in range(1, n):
                x, z = x0 + (x1 - x0) * i / n, z0 + (z1 - z0) * i / n
                quader(g, 'LAlu', x - .04, x + .04, z0 + .1, z1 - .1, y + h, y + h + .05, weite=9)
                quader(g, 'LAlu', x0 + .1, x1 - .1, z - .04, z + .04, y + h, y + h + .05, weite=9)


def kreuzstuetzen(g):
    """Kreuzstützen aus Stahl: vier breite Flansche, dazwischen tiefe Winkel, oben ein Gelenk"""
    a, b, y = .66, .21, 12.30
    for x in PX:
        for z in PZ:
            K = [(b, b), (b, a), (-b, a), (-b, b), (-a, b), (-a, -b), (-b, -b), (-b, -a), (b, -a), (b, -b), (a, -b), (a, b)]
            P = [(x + p, z + q) for p, q in K]
            for p, q in zip(P, P[1:] + P[:1]):
                w = Wand([q, p]) if flaeche2(P) > 0 else Wand([p, q])
                g.rect(w, 0, w.L, 0, y, 0, 'LBlende', dy=3.0, **N0)
            deckel(g, 'LBlende', P, y)
            quader(g, 'LStahl', x - .17, x + .17, z - .17, z + .17, y, SOFF - .3, False)
            if not lmlib.GROB:
                quader(g, 'LStahl', x - .40, x + .40, z - .40, z + .40, SOFF - .40, SOFF - .33, True, True)
                for p, q in ((a - .05, 0), (-a + .05, 0), (0, a - .05), (0, -a + .05)):
                    quader(g, 'LBlende', x + p - .05, x + p + .05, z + q - .05, z + q + .05, y, y + .07)
            g.kol([(x + p, z + q) for p, q in ((-a, -b), (-b, -a), (b, -a), (a, -b), (a, b), (b, a), (-b, a), (-a, b))], -.1, SOFF)


# ---------------------------------------------------------------- Trommel
def trommel(g):
    st = 360 / FELDER
    nah = [VERSATZ + st * i for i in range(-20, 10)]
    aussen = [q for q in nah if -146 < q < 59]
    aussen = sorted(aussen, reverse=True)                                            # gegen den Uhrzeigersinn, Normale nach außen
    for a, b in zip(aussen[:-1], aussen[1:]):
        w = seg(kreis(a), kreis(b))
        if lmlib.FLACH:
            g.rect(w, 0, w.L, REIHEN[0], REIHEN[-1], 0, 'LGlasT', uvo=((a - 58.2) * R * math.pi / 180, 0), age=0, ash=himmel(w) / 4 + .05)
        else:
            front(g, w, 0, w.L, REIHEN, 1, lb=.075, qb=.075, lt=.12, vor=.02, fern='LGlasT', uv0=(58.2 - a) * R * math.pi / 180)
    ring = [kreis(q) for q in np.arange(0, 360, st if not lmlib.GROB else st * 2)]
    k = dict(closed=True, smooth=not lmlib.GROB, **N0)
    ring = ring if flaeche2(ring) < 0 else ring[::-1]
    g.sweep('LBlende', ring, [(-.25, REIHEN[-1] - .02), (.06, REIHEN[-1] - .02), (.10, REIHEN[-1] + .05), (.10, 11.76), (.02, 11.80), (-.30, 11.80)], **k)
    g.sweep('LUnterD', ring, [(-.42, 11.78), (-.42, SOFF)], **k)
    for i in range(4 if not lmlib.GROB else 0):                                     # Lüftungslamellen über dem Ring
        y = 11.88 + .17 * i
        g.sweep('LLamelle', ring, [(-.22, y + .10), (-.05, y + .02), (-.05, y), (-.22, y + .08)][::-1], closed=True, smooth=False, **N0)
    if lmlib.GROB and not lmlib.FLACH:
        g.sweep('LLamelle', ring, [(-.10, 11.84), (-.10, 12.55)], **k)
    # Rückwand zum Foyer: Holz unten, darüber weiß
    innen = [VERSATZ + st * i for i in range(5, 26)]
    innen = [q for q in innen if 57 < q < 215]
    L = sorted(innen, reverse=True)
    for a, b in zip(L[:-1], L[1:]):
        w = seg(kreis(a, R - .05), kreis(b, R - .05))
        v = seg(kreis(b, R - .35), kreis(a, R - .35))
        g.rect(w, 0, w.L, 0, 4.2, 0, 'LIHolz', **N0)
        g.rect(w, 0, w.L, 4.2, SOFF, 0, 'LIWand', dy=3.0, **N0)
        if not lmlib.FLACH:
            g.rect(v, 0, v.L, 0, 3.0, 0, 'LIHolz', **N0)
            g.rect(v, 0, v.L, 3.0, 10.9, 0, 'LIWand', dy=3.0, **N0)
    voll = [kreis(q, R - .10) for q in np.arange(0, 360, st)]
    deckel(g, 'LIHolz', voll, .035)
    deckel(g, 'LIDecke', voll, REIHEN[-1] + .10, False)
    if not lmlib.GROB:
        saal(g)
    g.kol([kreis(q, R) for q in range(0, 360, 20)], -2.6, 11.8)


def saal(g):
    """Bestuhlung des Plenums, angenommen: vier Bankreihen im Halbrund zur Elbe, Präsidium und Rednerpult vor der Holzwand"""
    from lt_neu import stuhl
    vor, g.grp = g.grp, 'nah'
    x0 = CX - 3.2
    for r, y in ((5.0, .035), (6.8, .20), (8.6, .365), (10.4, .53)):
        B = np.radians(np.linspace(-68, 68, 15))
        P = [(x0 + r * math.cos(a), CZ + r * math.sin(a)) for a in B[::-1]]
        if y > .1:
            U = [(x0 + (r - .75) * math.cos(a), CZ + (r - .75) * math.sin(a)) for a in B]
            A_ = [(x0 + min(r + 1.05, 12.0) * math.cos(a), CZ + min(r + 1.05, 12.0) * math.sin(a)) for a in B[::-1]]
            deckel(g, 'LIBoden', U + A_, y)
            g.sweep('LIHolz', U, [(0, .03), (0, y)], smooth=True, **N0)
        g.sweep('LIHolz', P, [(-.30, y + .02), (-.30, y + .74), (.25, y + .74), (.25, y + .70), (-.26, y + .70), (-.26, y + .02)][::-1], smooth=False, **N0)
        n = int(r * math.radians(136) / .95)
        for i in range(n):
            if n > 8 and i in (n // 3, n - 1 - n // 3):                              # Gänge
                continue
            a = math.radians(-66 + 132 * (i + .5) / n)
            stuhl(g, x0 + (r + .62) * math.cos(a), CZ + (r + .62) * math.sin(a), y, 1)
    quader(g, 'LIHolz', 69.2, 70.0, -97.4, -88.8, .03, 1.15, weite=2)
    quader(g, 'LIBoden', 67.4, 70.0, -98.0, -88.2, .03, .40, weite=2)
    for i in range(5):
        stuhl(g, 68.6, -96.6 + 1.75 * i, .40, -1)
    quader(g, 'LIHolz', 72.0, 72.5, -93.6, -92.6, .03, 1.15)
    for r in (3.6, 7.2, 10.6):                                                       # Lichtkränze der Decke
        n = int(r * 3)
        for i in range(n):
            a = 2 * math.pi * i / n
            x, z = CX + r * math.cos(a), CZ + r * math.sin(a)
            flaeche(g, 'LILicht', x - .16, x + .16, z - .16, z + .16, REIHEN[-1] + .085, False, 99)
    g.grp = vor


def verzerren(g, vorher, w, S, K):
    """Lotrechte Pfosten einer Front auf neigen: im Kopf wandert die Stelle s je Meter Höhe um K(s) zur Seite"""
    o, t = np.array(w.xz(0)), w.t[0]
    for k, L in g.ch.items():
        for i in range(vorher.get(k, 0), len(L)):
            V, N, Uv, C, F = L[i]
            V = V.copy()
            s = (V[:, 0] - o[0]) * t[0] + (V[:, 2] - o[1]) * t[1]
            q = np.interp(s, S, K) * V[:, 1]
            V[:, 0] += q * t[0]
            V[:, 2] += q * t[1]
            L[i] = (V, N, Uv, C, F)


def schraegglas(g):
    """nach oben breiter werdender Glaskörper zwischen Elbflügel und Trommel, darauf Gesims und Lüftungskasten"""
    A, t = np.array([85.7, -77.0]), np.array([.9119, -.4104])
    p = lambda s, r=0.0: tuple(A + t * s + np.array([.4104, .9119]) * r)
    Rh = [.02, 2.68, 5.62, 8.82, 11.50, 12.10]
    vorher = {k: len(L) for k, L in g.ch.items()}
    w = seg(p(-.43), p(4.50))
    S = [-.43, 1.22, 2.86, 4.50]
    for a, b in zip(S[:-1], S[1:]):
        front(g, w, a + .43, b + .43, Rh, 1, lb=.07, qb=.075, lt=.12, fern='LGlasH')
    verzerren(g, vorher, w, [s + .43 for s in S], [-.0870, .012, .030, .049])
    # rechte Seite zur Trommel, linke Seite in die Halle, jeweils mit derselben Neigung am vorderen Rand
    for a, b, k0, vorn in ((p(4.50), (87.75, -82.2), .049, True), ((83.4, -80.4), p(-.43), -.0870, False)):
        vorher = {k: len(L) for k, L in g.ch.items()}
        v = seg(a, b)
        front(g, v, 0, v.L, Rh, 2, lb=.07, qb=.075, lt=.12, fern='LGlasH')
        for k, L in g.ch.items():
            for i in range(vorher.get(k, 0), len(L)):
                V, N, Uv, C, F = L[i]
                V = V.copy()
                s = ((V[:, 0] - a[0]) * v.t[0][0] + (V[:, 2] - a[1]) * v.t[0][1]) / v.L
                q = k0 * V[:, 1] * np.clip(1 - s if vorn else s, 0, 1)
                V[:, 0] += q * t[0]
                V[:, 2] += q * t[1]
                L[i] = (V, N, Uv, C, F)
    U = [p(-1.59, .10), p(5.22, .10), (87.7, -82.7), (83.0, -80.9)]
    zug(g, 'LBlende', U, [(-.30, 12.08), (.0, 12.08), (.03, 12.11), (.03, 12.57), (0, 12.60), (-.30, 12.60)])
    deckel(g, 'LUnterD', U, 12.10, False)
    if not lmlib.GROB:
        for i in range(3):
            zug(g, 'LLamelle', U, [(-.22, 12.71 + .10 * i), (-.10, 12.64 + .10 * i), (-.10, 12.62 + .10 * i), (-.22, 12.69 + .10 * i)][::-1])
    zug(g, 'LUnterD' if not lmlib.GROB else 'LLamelle', U, [(-.24, 12.59), (-.24, SOFF)])
    # Glaswand unter und hinter dem Ende des Elbflügels
    o = seg((85.7, -71.4), (85.7, -76.6))
    front(g, o, 0, o.L, [.02, 2.58, 4.37, 6.9, 9.6, 11.5, SOFF], 3, lb=.07, qb=.07, lt=.10, fern='LGlasH')
    glastuer(g, o, 3.62, 4.72, .02, 2.58, .02, 1)
    s = seg((71.0, -71.35), (85.7, -71.35))
    front(g, s, 0, s.L, [9.6, 11.4], 6, lb=.06, qb=.07, lt=.10)
    lamellenband(g, s)


# ---------------------------------------------------------------- Halle mit Lamellen
def lamellenband(g, w, y0=11.40):
    """Stahlgurt und Lüftungslamellen zwischen Glas und Dach"""
    g.box(w, 0, w.L, y0, y0 + .55, -.2, .06, 'LBlende', faces='ftb', **N0)
    g.rect(w, 0, w.L, y0 + .55, SOFF, -.2, 'LUnterD' if not lmlib.GROB else 'LLamelle', **N0)
    if not lmlib.GROB:
        for i in range(6):
            y = y0 + .62 + .15 * i
            g.sweep('LLamelle', [(0, .0), (w.L, .0)], [(-.12, y + .10), (.02, y + .02), (.02, y), (-.12, y + .08)][::-1], w=w, smooth=False, **N0)


def lamellen(g, w, S):
    """13 schräg gestellte Lochbleche je Feld zwischen Stangen, die bis zum Dach reichen"""
    n, y0, y1 = 13, 2.77, 11.48
    h = (y1 - y0) / n
    if lmlib.FLACH:
        g.rect(w, S[0], S[-1], y0, y1, .60, 'LLamelleF', uvo=(0, -y0), **N0)
        return
    for a, b in zip(S[:-1], S[1:]):
        for i in range(n):
            y = y0 + h * (i + .5)
            if lmlib.GROB:
                g.sweep('LLamelle', [(a + .04, 0), (b - .04, 0)], [(.52, y + .255), (.685, y + .06), (.79, y - .22)][::-1], w=w, smooth=False, **N0)
                continue
            # gewölbtes Blech, unten zu einem Rohr gerollt
            pr = [(.52, y + .255), (.605, y + .175), (.685, y + .06), (.745, y - .08), (.765, y - .165), (.795, y - .18), (.805, y - .205), (.79, y - .228), (.76, y - .222), (.745, y - .17), (.725, y - .085), (.665, y + .045), (.595, y + .15), (.515, y + .235)]
            g.sweep('LLamelle', [(a + .035, 0), (b - .035, 0)], pr[::-1], w=w, caps=True, smooth=False, **N0)
    if lmlib.GROB:
        return
    for s in S:
        x, z = w.xz(s, .66)
        g.tube('LEdelstahl', [(x, y0 - .10, z), (x, DU + .5, z)], .035, 8, **N0)
        for i in range(0, n, 3):                            # Halter zurück zur Fassade
            y = y0 + h * i + .02
            p = w.xz(s, .02)
            g.tube('LStahl', [(x, y, z), (p[0], y, p[1])], .022, 5, **N0)


def halle(g):
    Rh = [.02, 2.66, 4.40, 6.15, 7.90, 9.65, 11.45]
    k = dict(lb=.07, qb=.07, lt=.11, fern='LGlasH')
    k_oben = dict(k, fern='LGlasF')
    west = seg((HW, GS), (HW, HS))
    sued = seg((HW, HS), (71.0, HS))
    # Westseite: von Norden ein schmales und fünf breite Felder, die Türen jeweils vor der nächsten Stange
    T = [.06] + [-93.95 + 4.93 * i - GS for i in range(5)] + [west.L - .26]
    front(g, west, 0, T[1], Rh, 1, **k)
    front(g, west, T[1], west.L, Rh, 10, **k)
    front(g, sued, 0, sued.L, Rh, 6, **k)
    for w in (west, sued):                                  # dunkle Tafeln über den Lamellen
        g.rect(w, 0, w.L, Rh[-1], SOFF, .04, 'LUnterD', **N0)
    for b in T[2:6]:
        glastuer(g, west, b - 2.42, b - .04, .02, 2.66, .03, 2)
    lamellen(g, west, T)
    lamellen(g, sued, [-.55, 4.38, 9.31, 14.24])
    n = seg((68.7, HN), (58.2, HN))
    front(g, n, 0, n.L, Rh, 5, **k)
    lamellenband(g, n, Rh[-1])
    glastuer(g, n, 2.2, 3.35, .02, 2.66, .03, 1)
    v = seg((58.2, HN), (58.2, GN))
    front(g, v, 0, v.L, [.02, 1.57, 3.22], 3, fern='LGlasV')
    front(g, v, 0, v.L, [3.47, 4.88, 6.43, 7.28, 9.0], 3, fern='LGlasV')
    q = seg((HW, GS), (HW, HN))                             # über dem Nordgang
    front(g, q, 0, q.L, [GO, Rh[-1]], 2, **k_oben)
    lamellenband(g, q, Rh[-1])
    q = seg((58.2, HN), (HW, HN))
    front(g, q, 0, q.L, [GO, Rh[-1]], 1, **k_oben)
    lamellenband(g, q, Rh[-1])
    # Innen: Boden, Decke, Sitzgruppen
    flaeche(g, 'LIStein', HW, 70.5, HN, HS, .025, True, 2.475)
    flaeche(g, 'LIStein', 70.5, 85.7, -84.0, -71.4, .025, True, 2.475)
    flaeche(g, 'LIDecke', HW + .1, 85.6, HN + .1, HS - .1, SOFF - .36, False, 2.475) if not lmlib.GROB else None
    # Sockel unter den Fronten zum Hof
    gitterwand(g, seg((HW, HS + .1), (71.1, HS + .1)), 0, 71.1 - HW, HOF - .5, .02)
    if lmlib.GROB:
        return
    from lt_neu import stuhl, strahlerrund
    vor, g.grp = g.grp, 'nah'
    for x, z in ((57.9, -72.0), (57.7, -77.6), (57.8, -82.4), (57.6, -87.4), (57.8, -92.4), (64.5, -71.8), (69.0, -74.6)):
        g.lathe('LTisch', (x, z), [(.22, .03), (.22, .05), (.025, .06), (.025, .72), (.36, .72), (.36, .75), (0, .75)], 12, **N0)
        for r in (-1, 1):
            stuhl(g, x + r * .72, z, .025, r, 'LSitzHell')
    for x in (58.0, 61.5):
        for i in range(7):
            strahlerrund(g, x, -72.0 - 4.2 * i, SOFF - .37, .16)
    g.grp = vor


# ---------------------------------------------------------------- Nordgang und Westflügel
def bandblech(g, w, s0, s1, y0, y1, vor=.10):
    """weißes, genietetes Stahlband auf Deckenhöhe"""
    g.box(w, s0, s1, y0, y1, -.10, vor, 'LAlu', faces='flrtb', **N0)
    if lmlib.GROB:
        return
    v, g.grp = g.grp, 'nah'
    n = int((s1 - s0) / .42)
    for i in range(n):
        s = s0 + (s1 - s0) * (i + .5) / n
        m = (y0 + y1) / 2
        g.rect(w, s - .018, s + .018, m - .018, m + .018, vor + .003, 'LFuge', **N0)
    g.grp = v


def nordgang(g):
    x0, x1 = 25.6, 58.2
    U_, O_ = [.02, 1.57, 3.22], [3.47, 4.88, 6.43, 7.28, 9.0]
    P0, PM = 28.5, 3.68                                      # Pfostenlage aus vier Hofbildern
    s = seg((x0, GS), (HW, GS))
    n = seg((x1, GN), (x0, GN))
    X = [x0] + [P0 + PM * i for i in range(8)] + [HW]
    for i, (a, b) in enumerate(zip(X[:-1], X[1:])):
        front(g, s, a - x0, b - x0, U_, 1, fern='LGlasV')
        front(g, s, a - x0, b - x0, O_, 1, fern='LGlasV')
        if i % 2 == 1:                                       # jedes zweite Feld mit Tür und Lüftungsflügel
            if i < 7:
                glastuer(g, s, a - x0 + .05, a - x0 + 1.22, .02, 2.70, .03, 1)
            if not lmlib.GROB:
                fluegelrahmen(g, s, a - x0 + 1.28, b - x0 - .06, 6.50, 7.24, .03, .07, 'LAlu')
    front(g, n, 0, n.L, U_, 9, raum=0)
    front(g, n, 0, n.L, O_, 9, raum=0, offen=[(i, 2) for i in range(1, 9, 2)])
    for w in (s, n, seg((x1, HN), (x1, GN))):
        bandblech(g, w, 0, w.L, 3.22, 3.47)
        g.box(w, 0, w.L, 9.0, GO, -.45, .10, 'LAlu', faces='flrtb', **N0)
    flaeche(g, 'LDachkies', x0, HW, GN + .4, GS - .4, GO - .12, True, 4.0)
    flaeche(g, 'LDachkies', HW, x1, GN + .4, HN, GO - .12, True, 4.0)
    flaeche(g, 'LIStein', x0, x1, GN, GS, .025, True, 2.475)
    # Raum hinter der Hofseite: rote Wände, Zwischendecke
    h = seg((x0, GS - 3.4), (x1, GS - 3.4))
    f = 38.0 - x0
    for y0, y1 in ((0, 3.15), (3.60, 8.95)):
        g.rect(h, 0, f, y0, y1, 0, 'LIWand', dy=2.2, **N0)
        g.rect(h, f, h.L, y0, y1, 0, 'LIRot', dy=2.2, **N0)
    flaeche(g, 'LIDecke', x0, x1, GS - 3.4, GS - .15, 3.15, False, 2.475)
    flaeche(g, 'LIBoden', x0, x1, GS - 3.4, GS - .15, 3.60, True, 2.475)
    flaeche(g, 'LIDecke', x0, x1, GS - 3.4, GS - .15, 8.95, False, 2.475)
    if not lmlib.GROB:
        from lt_neu import strahlerrund
        for i in range(13):
            for y in (3.15, 8.95):
                strahlerrund(g, x0 + 1.25 + 2.42 * i, GS - 1.7, y, .11)
    g.kol(eck(x0, x1, GN, GS), -3.4, GO)


def westfluegel(g):
    x0, x1, z0, z1 = 15.95, 25.5, -110.0, -70.2
    UK_, OK_ = 5.20, 15.96
    G = [([5.55, 6.64, 7.74, 8.86], (8.86, 9.09)), ([9.09, 10.08, 11.08, 12.09], (12.09, 12.32)), ([12.32, 13.40, 14.48, 15.60], None)]
    s, w, n, o = waende_um(x0, x1, z0, z1)
    r = random.Random(11)
    for q, k in ((o, 27), (w, 27), (n, 6), (s, 6)):
        m = q.L / k
        for reihen, band in G:
            offen = [(i, 1) for i in range(1, k - 1, 2)]
            front(g, q, 0, q.L, reihen, k, raum=0, offen=offen, lb=.045, qb=.05)
            if band:
                bandblech(g, q, 0, q.L, *band)
            if not lmlib.GROB and k > 6:
                zu = [r.random() < .55 for _ in range(k // 3 + 1)]
                for i in range(k):                          # herabgelassene Außenjalousien, immer mehrere Felder nebeneinander
                    if zu[i // 3]:
                        t = reihen[0] + (r.choice((0, 0, 0, .4)) * (reihen[-1] - reihen[0]))
                        g.box(q, m * i + .04, m * (i + 1) - .04, t + .04, reihen[-1] - .04, .07, .10, 'LBehang', faces='fb', **N0)
                y = reihen[0] + 1.05
                a, b = q.xz(0, .16), q.xz(q.L, .16)
                g.tube('LEdelstahl', [(a[0], y, a[1]), (b[0], y, b[1])], .018, 5, **N0)
            elif lmlib.GROB and not lmlib.FLACH and k > 6:
                for i in range(0, k, 6):
                    g.rect(q, m * i + .05, m * (i + 3) - .05, reihen[0] + .1, reihen[-1] - .04, .06, 'LBehang', **N0)
        g.box(q, 0, q.L, UK_, G[0][0][0], -.2, .06, 'LStahl', faces='ftb', **N0)
        g.box(q, 0, q.L, 15.60, OK_, -.45, .12, 'LAlu', faces='flrtb', **N0)
    flaeche(g, 'LDachkies', x0 + .4, x1 - .4, z0 + .4, z1 - .4, OK_ - .12, True, 5.0)
    flaeche(g, 'LUntersicht', x0, x1, -90.9, z1, UK_ + .02, False, 3.0)
    for x in (17.2, 23.4):
        if not lmlib.FLACH:
            balken(g, (x, UK_ + .02, -90.9), (x, UK_ + .02, z1), .26, .38, 'LStahl')
    for z in (-73.3, -80.6, -87.9):                         # Stützen mit Querträgern
        if not lmlib.FLACH:
            balken(g, (x0, UK_ + .02, z), (x1, UK_ + .02, z), .26, .38, 'LStahl')
        for x in (17.2, 23.4):
            stuetze(g, x, z, .19, 0, UK_ - .36, 'LStahl', 16 if not lmlib.GROB else 7)
            g.kol(eck(x - .19, x + .19, z - .19, z + .19), 0, UK_)
    # Treppenhaus: weiße Tafeln unter und neben dem Flügel
    a = seg((12.3, -90.8), (x1, -90.8))
    g.rect(a, 0, 5.4, -3.4, UK_, 0, 'LTafel', dy=2.0, **N0)
    g.rect(a, 5.4, a.L, -3.4, UK_, 0, 'LBlende', dy=1.3, **N0)
    glastuer(g, a, 10.2, 11.4, .02, 2.6, .03, 1)
    b = seg((x1, GS), (x1, -90.8))
    front(g, b, 0, b.L, [.02, 1.57, 3.22, UK_], 3, raum=2)
    g.rect(b, 0, b.L, -3.4, .02, 0, 'LBeton', **N0)
    for za, zb, h in ((-97.0, -90.8, 17.40), (-102.9, -97.0, 16.05), (-106.4, -102.9, 18.40)):
        for i, q in enumerate(waende_um(12.3, x0, za, zb)):
            if i != 3 or h > OK_:
                g.rect(q, 0, q.L, OK_ - .1 if i == 3 else -3.4, h, 0, 'LTafel', dy=3.0, **N0)
        deckel(g, 'LDachkies', eck(12.3, x0, za, zb), h - .08)
        zug(g, 'LAlu', eck(12.3, x0, za, zb), [(0, h - .22), (.03, h - .22), (.03, h), (-.25, h), (-.25, h - .08)])
        g.kol(eck(12.3, x0, za, zb), -3.4, h)
    s2 = seg((12.3, -90.78), (x0, -90.78))
    front(g, s2, .6, s2.L - .6, [5.6, 7.5, 9.4, 11.3, 13.2, 15.1, 16.9], 2, raum=2, d=.04)
    for q in (seg((x1, GN), (x1, z0)), seg((x1, z0), (x0, z0)), seg((x0, z0), (x0, -106.4))):   # Nordende bis zum Boden
        g.rect(q, 0, q.L, -3.4, UK_, 0, 'LTafel', dy=2.0, **N0)
    # Anschluss an den Altbau: verglastes Treppenhaus mit Technik auf dem Dach
    x2, x3, zb, h = 13.6, 24.4, -67.2, 16.1
    R = [HOF, .4, 2.7, 5.0, 7.3, 9.6, 11.9, 13.9, 15.8]
    for q, t, k in ((seg((x3, zb), (x3, z1)), R, 2), (seg((x2, z1), (x2, zb)), R, 2), (seg((x0, z1), (x2, z1)), R, 2), (seg((x3, z1), (x0, z1)), [.02, 2.6, 5.15], 5)):
        front(g, q, 0, q.L, t, k, raum=2)
    zug(g, 'LAlu', eck(x2, x3, z1, zb), [(-.1, h - .3), (.05, h - .3), (.05, h), (-.25, h), (-.25, h - .08)])
    deckel(g, 'LDachkies', eck(x2, x3, z1, zb), h - .08)
    if not lmlib.FLACH:
        quader(g, 'LTafel', 21.3, 24.15, -70.0, -67.45, h - .1, 18.35, weite=2)      # Aufzugskopf
        quader(g, 'LAlu', 16.3, 18.9, -68.5, -67.6, h + .4, 18.2, weite=2)
    g.kol(eck(x2, x3, z1, zb), -3.0, h)
    g.kol(eck(x0, x1, z0, z1), UK_, OK_)
    g.kol(eck(12.3, x1, z0, -90.8), -3.4, UK_)


# ---------------------------------------------------------------- Hofterrasse, Treppe, Becken, Hof
def bank(g, x0, x1, z, y=0.0):
    """Bank aus vier dunklen Bohlen auf Edelstahlwangen"""
    h, b = .45, .23
    if lmlib.GROB:
        if not lmlib.FLACH:
            quader(g, 'LBank', x0, x1, z - b, z + b, y + .32, y + h)
        return
    for i in range(4):
        q = z - b + .115 * i
        quader(g, 'LBank', x0 + .06, x1 - .06, q + .006, q + .109, y + h - .05, y + h, True, True, weite=1.5)
    for x in (x0, x1 - .06):
        quader(g, 'LEdelstahl', x, x + .06, z - b, z + b, y + h - .10, y + h + .004, True, True)
        for q in (z - b, z + b - .06):
            quader(g, 'LEdelstahl', x, x + .06, q, q + .06, y, y + h - .10, False)
    g.kol(eck(x0, x1, z - b, z + b), y, y + h)


def schlot(g, x, z, y0, y1, r=.77):
    """Edelstahlrohr der Lüftung mit Rundstößen und dunklem Lamellenkopf"""
    n = 28 if not lmlib.GROB else (12 if not lmlib.FLACH else 8)
    k = y1 - .95
    Y = [y0] + list(np.arange(y0 + 2.1, k - .5, 2.35)) + [k]
    for a, b in zip(Y[:-1], Y[1:]):
        g.lathe('LRohr', (x, z), [(r, a), (r, b - .012), (r - .008, b - .006), (r - .008, b)] if not lmlib.GROB else [(r, a), (r, b)], n, **N0)
    if lmlib.GROB:
        g.lathe('LStahl', (x, z), [(r * .96, k), (r * .96, y1), (0, y1)], n, **N0)
        return
    g.lathe('LStahl', (x, z), [(r * .80, k), (r * .80, y1)], n, **N0)
    for i in range(7):
        y = k + .04 + .125 * i
        g.lathe('LStahl', (x, z), [(r * .80, y + .02), (r * 1.01, y), (r * 1.01, y + .055), (r * .80, y + .085)], n, **N0)
    g.lathe('LStahl', (x, z), [(r * .80, y1 - .02), (r * 1.02, y1 - .02), (r * 1.02, y1 + .03), (0, y1 + .05)], n, **N0)


def hofterrasse(g):
    x0, x1, zs, zn = 16.1, HW, -69.0, GS
    bx0, bx1, bz0, bz1 = 19.5, 45.7, -86.3, -81.1
    for a, b, c, d in ((x0, bx0, -90.8, zs - 1.2), (bx0, 25.6, -90.8, bz0), (bx0, 25.6, bz1, zs - 1.2), (25.6, bx1, zn, bz0), (25.6, bx1, bz1, zs), (bx1, x1, zn, zs)):
        flaeche(g, 'LPlatten', a, b, c, d, 0, True, 3.0)
    deckel(g, 'LWasser', eck(bx0, bx1, bz0, bz1), -.07)
    if not lmlib.GROB:
        quader(g, 'LStahl', bx0, bx1, bz0, bz1, -.30, 0, False, False, innen=True)
    # Kanten zum Hof: Gitterwand mit Betonrand, an der Treppe offen
    tx0, tx1 = 31.6, 43.4
    for a, b in ((25.6, tx0), (tx1, x1)):
        gitterwand(g, seg((a, zs), (b, zs)), 0, b - a, HOF - .5, 0)
        reling(g, [(a + .05, zs - .05), (b - .05, zs - .05)])
    w = seg((x0, -90.8), (x0, -70.2))
    gitterwand(g, w, 0, w.L, HOF - .5, 0)
    reling(g, [(x0 + .06, -90.7), (x0 + .06, -70.3)])
    treppenanlage(g, tx0, tx1, zs)
    for a, z in ((39.9, -86.8), (39.9, -80.1), (29.0, -86.8), (29.0, -80.1)):
        bank(g, a, a + 2.6, z)
    bank_laengs(g, 46.6, -84.8, -82.2)
    for x, z, y0, y1, r in ((48.2, -94.2, 0, 16.56, .77), (50.7, -94.2, 0, 16.56, .77), (30.75, -20.7, HOF - .2, 1.35, .82), (33.5, -20.7, HOF - .2, 1.35, .82), (6.75, -89.4, HOF - .2, .4, .5), (10.3, -89.4, HOF - .2, .4, .5)):
        schlot(g, x, z, y0, y1, r)
        g.kol([(x + r * math.cos(a), z + r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 9)[:-1]], y0, y1)
    if not lmlib.GROB:
        for x, z in ((33.0, -70.8), (52.5, -71.0), (28.0, -78.6), (54.2, -95.2)):
            g.lathe('LEdelstahl', (x, z), [(.09, .0), (.09, .012), (.05, .015), (.05, .86), (0, .88)], 10, **N0)
    g.kol(eck(x0, x1, zn, zs), HOF - .6, 0)


def bank_laengs(g, x, z0, z1, y=0.0):
    """dieselbe Bank in Hofrichtung gedreht"""
    h, b = .45, .23
    if lmlib.GROB:
        if not lmlib.FLACH:
            quader(g, 'LBank', x - b, x + b, z0, z1, y + .32, y + h)
        return
    for i in range(4):
        q = x - b + .115 * i
        quader(g, 'LBank', q + .006, q + .109, z0 + .06, z1 - .06, y + h - .05, y + h, True, True, weite=1.5)
    for z in (z0, z1 - .06):
        quader(g, 'LEdelstahl', x - b, x + b, z, z + .06, y + h - .10, y + h + .004, True, True)
        for q in (x - b, x + b - .06):
            quader(g, 'LEdelstahl', q, q + .06, z, z + .06, y, y + h - .10, False)
    g.kol(eck(x - b, x + b, z0, z1), y, y + h)


def treppenanlage(g, x0, x1, zs):
    """breite Freitreppe zum Hof: außen je ein Lauf mit zwölf Stufen, dazwischen vier Sitzstufen aus Granit auf Stahlböcken"""
    a, b, n, t = 34.6, 40.9, 12, .44
    m = t * n / 4
    h = -HOF / n
    if lmlib.FLACH:
        for i in range(4):
            quader(g, 'LGranitP', x0, x1, zs + m * i, zs + m * (i + 1), HOF - .3, HOF * (i + 1) / 4 + .22)
    else:
        for u, v in ((x0, a), (b, x1)):
            for i in range(n):
                y, z = -h * (i + 1) + h, zs + t * i
                if lmlib.GROB:
                    quader(g, 'LGranitP', u, v, z, z + t, HOF - .3, y - h * .5)
                    continue
                quader(g, 'LGranitP', u, v, z - .015, z + t + .015, y - h - .055 + h * .5, y - h * .5, True, True, weite=2.0)
            if not lmlib.GROB:
                for x in ((u + .12, (u + v) / 2, v - .12) if v - u > 2 else (u + .12, v - .12)):
                    P = [(x, -h * .5 - .06, zs), (x, HOF + h * .5 - .06, zs + t * (n - 1)), (x, HOF, zs + t * n), (x, HOF, zs + t * n - 1.0), (x, -.75, zs)]
                    for q in (-.03, .03):
                        g.poly('LStahl', [(p[0] + q, p[1], p[2]) for p in P], n=(1.0 if q > 0 else -1.0, 0, 0), **N0)
        for i in range(4):                                  # Sitzstufen
            y, z = HOF * (i + 1) / 4 + .215, zs + m * i
            quader(g, 'LGranitP', a + .10, b - .10, z + .05, z + m - .06, y - .09, y, True, True, weite=1.65)
            if lmlib.GROB:
                quader(g, 'LStahl', a + .14, b - .14, z + .30, z + m - .13, HOF - .2, y - .09, False)
                continue
            for k in range(5):
                x = a + .16 + (b - a - .32) * k / 4
                quader(g, 'LStahl', x - .02, x + .02, z + .12, z + m - .13, HOF - .1 if i == 3 else y - .52, y - .09, False)
            g.rect(seg((a + .14, z + .12), (b - .14, z + .12)), 0, b - a - .28, HOF - .1, y - .09, 0, 'LStahl', **N0)
        f = lambda px, pz: HOF * min(1, max(0, (pz - zs) / (t * n)))
        for x in (x0 + .03, x1 - .03):
            reling(g, [(x, zs - .02), (x, zs + t * n)], hoehen=f, h=.98)
    for u, v in ((x0, a), (b, x1)):
        p, q, r, s = (u, 0.0, zs), (v, 0.0, zs), (v, HOF, zs + t * n), (u, HOF, zs + t * n)
        g.col += [p, s, r, p, r, q]
    for i in range(4):
        g.kol(eck(a, b, zs + m * i, zs + m * (i + 1)), HOF - .3, HOF * (i + 1) / 4 + .215)


def hof(g):
    """bewachsenes Pflaster, Splittfeld mit drei Rostplatten und Bänken, Terrasse vor dem Altbau, tiefer westlicher Hof"""
    E = (71.2, -38.85), (68.6, -38.85), (68.6, -53.8), (71.1, -53.8), (71.1, -57.55), (64.7, -57.55), (64.7, -61.4), (71.1, -61.4), (71.1, HS + .1)
    x0, x1, z0, z1 = 43.7, 51.3, -57.3, -24.2                # Splittfeld
    deckel(g, 'LRasenpflaster', [(24.95, zk := -68.9), (24.95, -17.5), (x0, -17.5), (x0, zk)], HOF)
    deckel(g, 'LRasenpflaster', [(x1, zk), (x1, -17.5), (71.2, -17.5), *E, (HW, HS + .1), (HW, zk)], HOF)
    for a, b in ((zk, z0), (z1, -17.5)):
        deckel(g, 'LRasenpflaster', eck(x0, x1, a, b), HOF)
    deckel(g, 'LSplitt', eck(x0, x1, z0, z1), HOF)
    for z in (-52.1, -40.85, -29.5):
        r = 1.95
        n = 40 if not lmlib.GROB else 14
        g.lathe('LRost', (47.4, z), [(r, HOF - .02), (r, HOF + .09), (0, HOF + .09)], n, **N0)
        if not lmlib.GROB:                                   # Trennfugen der Platten
            for u, v in (((-1.90, .35), (1.55, 1.12)), ((-1.60, -1.05), (1.90, -.40)), ((-.75, -.86), (-.20, .75)), ((.55, -.62), (1.05, 1.0))):
                a, b = np.array(u), np.array(v)
                q = (b - a)[::-1] * [-1, 1] / np.hypot(*(b - a)) * .012
                g.poly('LFuge', [(47.4 + p[0], HOF + .092, z + p[1]) for p in (a - q, a + q, b + q, b - q)], n=(0, 1, 0), **N0)
    for z in (-54.6, -47.8, -41.0, -34.2, -27.4):
        for x in (x0 - .35, x1 + .35):
            bank_laengs(g, x, z - 1.3, z + 1.3, HOF)
    bank(g, 46.8, 49.4, z0 - .8, HOF)
    # Terrasse vor dem Altbau mit breiter Treppe
    y, a, b = -.42, 24.95, 28.4
    quader(g, 'LBetonHell', a, b, -47.0, -23.6, y - .22, y - .03, False, True, weite=4)
    flaeche(g, 'LHolzdeck', a, b, -47.0, -23.6, y, True, 3.0)
    zug(g, 'LBetonHell', eck(a + .1, b, -47.0, -23.6), [(0, y - .03), (.02, y - .03), (.02, y), (0, y + .001)])
    n = 8
    for i in range(n - 1):
        h = y + (HOF - y) * (i + 1) / n
        quader(g, 'LBetonHell', b + .36 * i, b + .36 * (i + 1) + .02, -32.5, -23.6, h - .09 if not lmlib.GROB else HOF - .1, h, True, True, weite=2)
    quader(g, 'LUnterD', b - .6, b + .2, -32.4, -23.7, HOF - .1, y - .2, False, weite=9)
    reling(g, [(a + .2, -46.95), (b - .05, -46.95), (b - .05, -32.55)], y)
    g.kol(eck(a, b, -47.0, -23.6), HOF - .3, y)
    p, q, c, d = (b, y, -32.5), (b, y, -23.6), (b + .36 * n, HOF, -23.6), (b + .36 * n, HOF, -32.5)
    g.col += [p, q, c, p, c, d]
    # westlicher Hof
    deckel(g, 'LHofgruen', [(.65, -70.35), (16.05, -70.35), (16.05, -90.75), (12.35, -90.75), (12.35, -96.5), (.75, -96.6), (.65, -88.1), (3.45, -86.8), (3.35, -80.3), (.65, -79.0)], HOF - .02)
    deckel(g, 'LWasser', eck(8.75, 15.0, -86.4, -81.0), HOF + .01)
    for a, b, c, d in ((8.55, 15.2, -81.0, -80.8), (8.55, 15.2, -86.6, -86.4), (8.55, 8.75, -86.4, -81.0), (15.0, 15.2, -86.4, -81.0)):
        quader(g, 'LBetonHell', a, b, c, d, HOF - .1, HOF + .05)


def nordterrasse(g):
    """umlaufende Terrasse zur Elbe und zur Kleinen Packhofstraße auf der vergitterten Sockelwand"""
    xw = 25.6
    flaeche(g, 'LPlatten', 58.2, XO, ZN, HN, 0, True, 3.0)
    zk, xk = -70.4, 90.6
    flaeche(g, 'LPlatten', 85.7, XO, HN, -71.4, 0, True, 3.0)
    flaeche(g, 'LPlatten', xk, XO, -71.4, zk, 0, True, 3.0)
    flaeche(g, 'LPlatten', xw, 58.2, ZN, GN, 0, True, 3.0)
    n, o, s = seg((XO, ZN), (xw, ZN)), seg((XO, zk), (XO, ZN)), seg((xk, zk), (XO, zk))
    for w, u in ((n, -3.4), (o, -2.6), (s, -2.6)):
        gitterwand(g, w, 0, w.L, u, 0)
    if not lmlib.GROB:
        schrift(g, n, XO - 91.12, -.71, .30, NAME, .05, mat='LSchrift', dick=.24, spat=.17)
        for a, b in ((52.0, 53.1), (40.0, 41.1)):           # Türen in der Sockelwand
            g.box(n, XO - b, XO - a, -2.75, -.62, 0, .04, 'LTor', faces='flrtb', **N0)
    e = .06
    reling(g, [(xk - e, zk - e), (XO - e, zk - e), (XO - e, ZN + e), (76.0, ZN + e), (58.0, ZN + e), (xw + .1, ZN + e)])
    for x in (63.0, 64.5):                                # zwei Rohre durch das Dach
        y = 16.45
        g.lathe('LRohr', (x, -102.2), [(.36, 0), (.36, 5.2), (.36, DO - .1), (.36, y)], 20 if not lmlib.GROB else 8, **N0)
        for i in range(5 if not lmlib.GROB else 0):
            g.lathe('LRohr', (x, -102.2), [(.36, y - .75 + .15 * i), (.44, y - .72 + .15 * i), (.44, y - .66 + .15 * i), (.36, y - .63 + .15 * i)], 20, **N0)
        g.lathe('LZink', (x, -102.2), [(.42, y), (0, y + .05)], 20 if not lmlib.GROB else 8, **N0)
        g.kol(eck(x - .36, x + .36, -102.56, -101.84), 0, 12)
    for P, u in ((eck(58.2, XO, ZN, HN), -3.4), (eck(85.7, XO, HN, -71.4), -2.6), (eck(xw, 58.2, ZN, GN), -3.4)):
        g.kol(P, u, 0)


def bau():
    g = Geo()
    dachplatte(g)
    kreuzstuetzen(g)
    trommel(g)
    schraegglas(g)
    halle(g)
    nordgang(g)
    westfluegel(g)
    hofterrasse(g)
    hof(g)
    nordterrasse(g)
    q = lambda h: [(DX - h, DZ - h), (DX - h, DZ + h), (DX + h, DZ + h), (DX + h, DZ - h)]
    g.kol(q(HALB), DU + .3, DO)
    g.kol([(HW, HN), (HW, HS), (71.0, HS), (71.0, -71.4), (85.7, -71.4), (85.7, -84.0), (72.0, HN)], -2.4, SOFF)
    g.boden(eck(HW, 85.7, HN, HS), .025)
    return an_ort(g, MITTE)


def strahler():
    L = []
    for r, n in ((3.6, 5), (7.2, 9), (10.6, 13)):           # Saaldecke
        L += [((CX + r * math.cos(6.283 * i / n), 10.7, CZ + r * math.sin(6.283 * i / n)), 95) for i in range(n)]
    for x in (58.0, 61.5):                                  # Foyer
        L += [((x, 11.0, -72.0 - 4.2 * i), 90) for i in range(7)]
    L += [((x, 10.5, z), 80) for x in (70.0, 76.0, 82.0) for z in (-74.0, -78.0)]
    for i in range(7):                                      # Nordgang
        L += [((27.5 + 4.6 * i, y, -97.7), 45) for y in (2.8, 8.5)]
    L += [((20.3, 4.6, -76.5 - 5.0 * i), 35) for i in range(3)]
    return lampen_ort(L, MITTE)
