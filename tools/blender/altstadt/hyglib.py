"""Deutsches Hygiene-Museum (Wilhelm Kreis, 1930): gemeinsame Achsen, Maße und Bauteile.

Der Bau ist bis auf wenige Zentimeter symmetrisch. Deshalb rechnen alle Teile in eigenen Achsen: U läuft vom Riegel zum Lingnerplatz (Südost),
V quer dazu nach Südwesten, V = 0 ist die Mittelachse. q = 1 meint die Südhälfte, q = -1 die gespiegelte Nordhälfte, a ist der Abstand von der Achse.
Umriss LoD2, Dächer und Aufbauten aus dem Oberflächenmodell (1 m), Fassadenteilung aus fünf eingemessenen Fotos.
"""
from jhlib import *
from jhlib import _r
from terrassenlib import schirm, tisch

W0 = math.radians(33.195)
EU, EV, O_ = np.array([math.cos(W0), math.sin(W0)]), np.array([-math.sin(W0), math.cos(W0)]), np.array([1135.203, 700.634])
ST, WS, BL, RG = 'SteinMuschel', 'PutzMuseum', 'PutzSchiefer', 'RahmenGrau'   # Muschelkalk, weißer Putz, blaugraue Hallenwand, Fensterrahmen
# Höhen über der Spielnull
SO, E1, B0, F0, F1, B1, GU, GO = 2.15, 3.68, 6.20, 6.42, 8.35, 8.95, 9.52, 10.24      # Kopfbau: Sockel, Fenster, Steinband, Gesims
TR = 18.02                                                         # Traufe von Langflügel und Riegel
HA, HP = 27.95, 29.45                                              # Attika des Hochbaus, Pylone
HALLE = 2.28                                                       # Boden der Pfeilerhalle


def netz(ox, oz):
    """Umrechnung Gebäudeachsen -> Modellmeter"""
    def H(u, v):
        p = O_ + u * EU + v * EV
        return float(p[0] - ox), float(p[1] - oz)
    return H


def zug(H, q, *P):
    """Wandzug durch die Punkte (U, a), von außen links nach rechts für die Südhälfte; die Nordhälfte läuft gespiegelt"""
    p = [H(u, q * a) for u, a in P]
    return Wand(p if q > 0 else p[::-1])


def lage(w, q, s):
    return s if q > 0 else w.L - s


def strecke(w, q, a, b):
    return tuple(sorted((lage(w, q, a), lage(w, q, b))))


def ring(H, q, P):
    """Umriss in Modellmetern mit einheitlichem Umlaufsinn"""
    R = [H(u, q * a) for u, a in P]
    return R if flaeche2(R) < 0 else R[::-1]


def fensterreihe(g, w, X, br, y0, y1, tief, d=0.0, mat=WS, rahmen=None, cols=2, raum=2, holz=RG):
    ops = []
    for x in X:
        o = Op(x, br, y0, y1)
        g.raum = raum
        g.fenster(w, o, tief, d=d, frame=rahmen, mat=mat, cols=cols, rows=1, bar=.05, rahmen=.06, glas='GlasHaus', holz=holz, **KP)
        g.raum = 0
        ops.append(o)
    return ops


def wandfeld(g, w, s0, s1, y0, y1, mat=WS, rand=.45, d=0.0, feld=5.0, **k):
    """große glatte Wand mit schmalen Randstreifen: Die gebackene Verschattung an Ecken und Gesimsen bleibt so am Rand und zieht nicht über das Feld"""
    def teile(a, b):
        if b - a < 3 * rand:
            return [a, b]
        n = max(1, round((b - a - 2 * rand) / feld))
        return [a] + [a + rand + (b - a - 2 * rand) * i / n for i in range(n + 1)] + [b]
    S, Y = teile(s0, s1), teile(y0, y1)
    if lmlib.GROB:
        S, Y = [s0, s1], [y0, y1]
    for a, b in zip(S, S[1:]):
        for u, o in zip(Y, Y[1:]):
            g.rect(w, a, b, u, o, d, mat, **(k or KW))


def steinband(g, w, X, br=2.1):
    """Obergeschoss der Kopfbauten: Fensterband in Muschelkalk, jedes Fenster in einem vortretenden Rahmen"""
    v = .06
    ops = fensterreihe(g, w, X, br, F0, F1, .46, v, ST, [(.20, 0), (.20, .07), (.13, .07), (.10, .03), (0, .03)])
    g.panel(w, 0, w.L, B0, B1, ops, v, ST, **KP)
    zugleiste(g, ST, w, 0, w.L, 0, [(0, B0 - .10), (.13, B0 - .07), (.15, B0 + .02), (.06, B0 + .05)], False, **KG)
    zugleiste(g, ST, w, 0, w.L, 0, [(.06, B1 - .10), (.12, B1 - .08), (.12, B1 + .02), (0, B1 + .05)], False, **KG)


def kopfwand(g, w, X, br=1.95, tueren=(), oben=True):
    """Front eines Kopfbaus: Steinsockel, weiße Wand mit Erdgeschossfenstern, Steinband, weißer Streifen; X = Fensterachsen"""
    ops = fensterreihe(g, w, X, br, SO + .02, E1, .30)
    lochwand(g, w, 0, w.L, SO, B0, ops, mat=WS, **KW)
    g.rect(w, 0, w.L, B1, GU + .1, 0, WS, **KW)
    if oben:
        steinband(g, w, X)


def sockelzug(g, w, s0, s1, y0=-.7, yo=SO):
    """Quadersockel, oben mit kleiner Fase"""
    zugleiste(g, ST, w, s0, s1, 0, [(.07, y0), (.07, yo - .05)], False, **KG)
    zugleiste(g, ST, w, s0, s1, 0, [(.07, yo - .05), (.04, yo), (-.02, yo + .01)], False, **KG)


def gesimszug_(g, w, s0, s1, caps=True):
    """Kranzgesims der Kopfbauten: zwei Platten in Stein, Blechabdeckung"""
    zugleiste(g, ST, w, s0, s1, 0, [(0, GU - .02), (.10, GU), (.14, GU + .07), (.14, GU + .20), (.30, GU + .25), (.34, GU + .31), (.34, GU + .58), (.30, GU + .62)], caps, **KG)
    zugleiste(g, 'Zink', w, s0, s1, 0, [(.30, GU + .62), (.37, GU + .62), (.37, GO - .02), (-.40, GO), (-.40, GO - .25)], caps, **N0)


def stange(g, w, s0, s1, y, d, r, mat='EisenHell', n=5):
    g.tube(mat, [_r(w, s0, y, d), _r(w, s1, y, d)], r, n, **N0)


def dachgelaender(g, w, s0, s1, y=GO, d=-.22, hoch=1.05, y1=None, mat='EisenHell'):
    """Geländer aus Pfosten, Handlauf und vier dünnen Stäben; y1 = Höhe am Ende, wenn es einer Rampe folgt"""
    y1 = y if y1 is None else y1
    n = max(1, round((s1 - s0) / 1.55))
    for i in range(n + 1):
        s, h = s0 + (s1 - s0) * i / n, y + (y1 - y) * i / n
        g.tube(mat, [_r(w, s, h - .06, d), _r(w, s, h + hoch, d)], .02, 5, **N0)
    lauf_ = lambda h, r, k: g.tube(mat, [_r(w, s0, y + h, d), _r(w, s1, y1 + h, d)], r, k, **N0)
    lauf_(hoch, .026, 6)
    vor, g.grp = g.grp, 'nah'
    for i in range(1, 5):
        lauf_(hoch * i / 5, .009, 4)
    g.grp = vor


def glasband(g, w, s0, s1, u, o, tief=.10, feld=4.6, spr=.80, d=0.0):
    """Verglasung der Ausstellungsgeschosse: grünliches Glas zwischen hellen Metallsprossen, kräftige Pfosten je Feld"""
    g.rect(w, s0, s1, u, o, d - tief, 'GlasProfil', **N0)
    n = max(1, round((s1 - s0) / feld))
    f = (s1 - s0) / n
    m = max(1, round(f / spr))
    for i in range(n):
        a = s0 + f * i
        if i:
            g.box(w, a - .05, a + .05, u, o, d - tief, d - tief + .07, 'Edelstahl', faces='flr', **N0)
        for j in range(1, m):
            x = a + f * j / m
            g.box(w, x - .022, x + .022, u, o, d - tief, d - tief + .05, 'Edelstahl', faces='flr', **N0)
    for y in (u, o - .06):
        g.box(w, s0, s1, y, y + .06, d - tief, d - tief + .07, 'Edelstahl', faces='ftb', **N0)
    for s in (s0, s1):
        g.box(w, s - .03 if s > s0 else s, s if s > s0 else s + .03, u, o, d - tief, d, 'Edelstahl', faces='flr', **N0)


def platte(g, mat, H, P, **k):
    """ebene oder geneigte Fläche durch die Punkte (U, V, Höhe), Normale nach oben"""
    q = [H(u, v) for u, v, _ in P]
    poly(g, mat, [(x, p[2], z) for (x, z), p in zip(q, P)], **(k or dict(age=.3, ash=0)))


def quader(g, H, u0, u1, v0, v1, y0, y1, mat, oben=True, **k):
    """achsenparalleler Kasten in Gebäudeachsen, ringsum geschlossen"""
    R = [H(u0, v0), H(u1, v0), H(u1, v1), H(u0, v1)]
    R = R if flaeche2(R) < 0 else R[::-1]
    g.sweep(mat, R, [(0, y0), (0, y1)], closed=True, smooth=False, **(k or KT))
    if oben:
        g.poly(mat, [(x, y1, z) for x, z in R], n=(0, 1, 0), **(k or KT))
