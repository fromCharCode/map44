"""Neumarkt 11: geschwungener Neubau mit zwei Rücksprüngen am Übergang zum Kulturpalast, dazu das Innere des Blocks mit Südflügel, Höfen und Treppenturm.

Umriss LoD2, Achsen und Höhen der Ostseite aus der Kameraanpassung am Nachbarhaus, Dachstufen und Höfe nach dem Oberflächenmodell.
Die Südseite ist ohne Foto im selben Rhythmus ergänzt.
"""
from barocklib import *
from barocklib import _r
from figuren_co import glatt
import schuetz_a as ha
import schuetz_b as hb

OX, OZ, OY = 704.0, -10.0, 0.0
INFO = {"file": "schuetz_c.glb", "x": OX, "z": OZ, "y": OY, "yaw": 0.0, "teilhoehe": 34.0, "zelle": 26.0, "boden": .05,
        "notes": "Neumarkt 11 und Blockinneres: Umriss LoD2, Ostseite aus Frontalfoto, Dachstufen nach dem Oberflächenmodell, Südseite sinngemäß."}
ANSICHTEN = {}
PZ, ME, GB = 'PutzTaube', 'BlechDunkel', 'PutzGewand'

E_ = lambda p: (float(p[0] - OX), float(p[1] - OZ))
_a = ha._L + ha._a * 3.95                                          # Hausgrenze zu Nr. 12 am Neumarkt
KS = [(690.6, -6.4), (693.4, -4.5), (696.3, -2.8), (699.3, -1.4), (702.5, -.3), (705.7, .6), (709.0, 1.2), (712.3, 1.6), (715.6, 1.6)]
KO = [(715.6, 1.6), (715.9, -4.2), (716.9, -7.7), (717.0, -9.1), (716.8, -11.8), (716.2, -14.4), tuple(_a)]
_n = 3 if lmlib.GROB else 6
PS = [E_(q) for q in glatt(KS, _n)]
PO_ = [E_(q) for q in glatt(KO, _n)]
RING = PS + PO_[1:]
IE = len(PS) - 1                                                   # Index der scharfen Südostecke


def _parallel(P, t):
    P = np.array(P)
    q = np.diff(P, axis=0)
    q /= np.hypot(q[:, 0], q[:, 1])[:, None]
    n = np.stack([-q[:, 1], q[:, 0]], 1)
    v = np.vstack([n[:1], n[:-1] + n[1:], n[-1:]])
    v /= np.hypot(v[:, 0], v[:, 1])[:, None]
    c = np.concatenate([[1], np.sum(v[1:-1] * n[1:], axis=1), [1]])
    return P - v * (t / c)[:, None]


def _gleich(P, n):
    """Linienzug mit n gleichmäßig verteilten Punkten"""
    P = np.array(P)
    c = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
    s = np.linspace(0, c[-1], n)
    return [(float(np.interp(q, c, P[:, 0])), float(np.interp(q, c, P[:, 1]))) for q in s]


def versatz(t):
    """Umriss um t nach innen gerückt. Süd- und Ostbogen werden an der scharfen Ecke miteinander verschnitten, sonst liefen beide über sie hinaus."""
    A, B = _parallel(PS, t), _parallel(PO_, t)
    for i in range(len(A) - 2, -1, -1):
        for j in range(len(B) - 1):
            p, r, q, s = A[i], A[i + 1] - A[i], B[j], B[j + 1] - B[j]
            d = r[0] * s[1] - r[1] * s[0]
            if abs(d) < 1e-9:
                continue
            u = ((q - p)[0] * s[1] - (q - p)[1] * s[0]) / d
            v = ((q - p)[0] * r[1] - (q - p)[1] * r[0]) / d
            if -1e-6 <= u <= 1 + 1e-6 and -1e-6 <= v <= 1 + 1e-6:
                x = p + r * u
                return _gleich([*A[:i + 1], x] if u > 1e-6 else A[:i + 1], len(PS)) + _gleich([x, *B[j + 1:]], len(PO_))[1:]
    raise ValueError('Bögen schneiden sich nicht')


def waende(t):
    P = versatz(t)
    return Wand(P[:IE + 1], glatt=True), Wand(P[IE:], glatt=True)


# Abstände von der Südostecke: Fensterachsen, Ladenöffnungen und Türen der beiden Rücksprünge
XU = [1.9, 3.6, 5.3, 7.0, 8.75, 10.45, 13.85, 15.55, 17.3, 18.95, 22.3, 24.0, 25.7]
EG = [(1.0, 3.7), (4.4, 5.4), (6.0, 8.8), (9.5, 10.7), (13.3, 16.05), (16.75, 19.45), (21.6, 24.3), (25.0, 26.4)]
X1 = [7.5, 9.2, 10.85, 12.5, 14.35, 16.9, 18.6, 21.9, 24.2]
X2 = [8.2, 9.85, 11.3, 12.8, 14.55, 16.15, 18.25, 21.6]
T1, T2, Y1, Y2 = 1.8, 3.8, 18.90, 21.55


def scheibe_(g, w, s, br, y0, y1, bar=.06):
    """zweiflügeliges Metallfenster in vorstehendem Kastenrahmen"""
    o = Op(s, br, y0, y1)
    g.raum = 3
    g.fenster(w, o, .13, frame=[(.075, 0), (.075, .055), (0, .055), (0, -.02)], mat=ME, glas='GlasHaus', cols=2, rows=1, bar=bar, rahmen=.075, holz=ME, sill=False, **KP)
    g.raum = 0
    return o


def rundbau(g):
    S_, O_ = waende(0)
    for w, m in ((S_, -1), (O_, 1)):
        pos = (lambda u: u) if m > 0 else (lambda u: w.L - u)
        ops = [scheibe_(g, w, pos(u), 1.15, y0, y1) for u in XU if .9 < pos(u) < w.L - .9 for y0, y1 in ((5.2, 7.8), (8.9, 11.4), (12.6, 15.0))]
        lochwand(g, w, 0, w.L, 4.45, 16.0, ops, mat=PZ, **KW)
        eg = []
        for a, b in EG:
            a, b = sorted((pos(a), pos(b)))
            if a > .3 and b < w.L - .3:
                eg.append(ladenglas(g, w, (a + b) / 2, b - a, .02, 3.42, .30, 1 if b - a < 1.5 else 3, 1, ME, PZ))
        lochwand(g, w, 0, w.L, -.8, 4.45, eg, mat=PZ, **KW)
        frei = [0] + [q for o in sorted(eg, key=lambda o: o.c) for q in (o.a - .02, o.b + .02)] + [w.L]
        for a, b in zip(frei[::2], frei[1::2]):                    # Natursteinsockel und schmale Eckleisten der Läden
            q = w.teil(a, b, 0) if b - a > .8 else None
            if q:
                g.sweep('SteinHell', q, [(0, -.8), (.035, -.8), (.035, .46), (0, .48)], caps=True, **KT)
            else:
                g.box(w, a, b, -.8, .46, 0, .035, 'SteinHell', faces='flrt', **KT)
    z = lambda m, pr, k=KG: g.sweep(m, RING, pr, caps=True, **k)
    z(PZ, [(0, 4.42), (.05, 4.43), (.05, 4.55), (0, 4.57)])
    z(ME, [(0, 4.565), (.06, 4.555), (.06, 4.58), (0, 4.60)], N0)
    stufe(g, 0, T1, 16.0)
    for t, y0, y1, X, br, h in ((T1, 16.0, Y1, X1, 1.45, 2.15), (T2, Y1, Y2, X2, 1.40, 2.05)):
        S1, O1 = waende(t)
        for w, w0, m in ((S1, S_, -1), (O1, O_, 1)):
            pos = lambda u: u * w.L / w0.L if m > 0 else w.L - u * w.L / w0.L
            ops = [scheibe_(g, w, pos(u), br, y0 + .20, y0 + .12 + h) for u in X if 1.0 < pos(u) < w.L - 1.0]
            lochwand(g, w, 0, w.L, y0 - .1, y1, ops, mat=PZ, **KW)
        stufe(g, t, T2 if t == T1 else None, y1)


def stufe(g, t0, t1, y):
    """Mauerkrone mit Blechabdeckung und Stabgeländer, dahinter der Belag der Dachterrasse"""
    A = versatz(t0)
    B = versatz(t0 + .30)
    f = lambda P, h: [(x, h, z) for x, z in P]
    bahn(g, ME, f(A, y + .04), f(B, y + .04))
    g.sweep(ME, A, [(0, y - .10), (.035, y - .10), (.035, y + .04), (0, y + .04)], caps=True, **N0)
    I = Wand(B[::-1])
    for i in range(len(I.t)):
        v = Wand([I.xz(I.c[i] + 1e-4), I.xz(I.c[i + 1] - 1e-4)])
        g.rect(v, 0, v.L, y - .25, y + .04, 0, PZ, **KW)
    if t1:
        bahn(g, 'Platten', f(B, y - .20), f(versatz(t1 + .05), y - .20))
    vor, g.grp = g.grp, 'nah'
    M = Wand(versatz(t0 + .12))
    s = .06
    while s < M.L:                                                 # Stäbe, eng genug, dass das Gitter auch schräg dicht wirkt
        x, z = M.xz(s)
        tx, tz = M.t[0]
        g.tube('Eisen', [(x, y + .04, z), (x, y + .98, z)], .011 if round(s / .13) % 11 else .02, 3, **N0)
        s += .13
    for h, r in ((.98, .022), (.14, .012)):
        g.tube('Eisen', [(x, y + h, z) for x, z in versatz(t0 + .12)], r, 5, **N0)
    g.grp = vor


def bahn(g, mat, A, B):
    """waagerechter Streifen zwischen zwei gleich langen Linienzügen"""
    for i in range(len(A) - 1):
        g.poly(mat, [A[i], A[i + 1], B[i + 1], B[i]], n=(0, 1, 0), **KG)


# Blockinneres
_q = np.array(ha._a) / np.hypot(*ha._a)                            # Richtung der Neumarktfront nach Nordwesten
_i = np.array([_q[1], -_q[0]])                                     # ins Haus
HA = _a + _i * 7.6                                                 # Rückwand von Nr. 12 an der Hausgrenze
an = lambda z: tuple(HA + _q * ((z - HA[1]) / _q[1]))              # Punkt der Rückwand in der Zeile z
SOx, D1, D2, D3 = (690.6, -6.4), (700.0, -12.2), (700.0, -16.9), (690.8, -16.9)
OBEN = [(19.0, 21.0), (22.0, 23.8), (25.0, 26.8)]


def rand(g, P, y, mat='Zink'):
    g.sweep(mat, [E_(q) for q in P], [(-.02, y - .14), (.08, y - .14), (.08, y + .05), (-.24, y + .05), (-.24, y)], caps=True, **N0)


def suedfluegel(g):
    """Südflügel des Köhlerschen Hauses: Flachdach auf Firsthöhe, zum Hof eine steile Ziegelfläche"""
    first = tuple(np.array(hb.f_(hb.QW, hb.QW.L, 5.5)) + (hb.OX, hb.OZ))
    k = (686.1, -12.8)
    deck(g, 'Dachbahn', [E_(q) for q in (first, SOx, D1, (700.0, -12.8), k)], 28.20, [])
    P = [(*E_(k), 28.2), (*E_((700.0, -12.8)), 28.2), (*E_(D2), 24.1), (*E_(D3), 24.1)]
    P = [(x, y, z) for x, z, y in P]
    g.poly('Biber', P, n=(0, .707, -.707), age=.34, ash=1.0)
    w = Wand([E_(SOx), E_(D1)])
    ops = [fenster(g, w, s, 1.0, u, o, 0, 'glatt', 'SprosseWeiss', 3, WE, .15, spal=2, reihen=(2, 2), quer=.52, tief=.18) for s in (5.6, 7.6, 9.6) for u, o in OBEN[1:]]
    lochwand(g, w, 0, w.L, 15.7, 28.2, ops, mat=GB, **KW)
    w = Wand([E_(D1), E_(D2)])
    g.poly(GB, [_r(w, 0, 21.0, 0), _r(w, w.L, 21.0, 0), _r(w, w.L, 24.1, 0), _r(w, .6, 28.2, 0), _r(w, 0, 28.2, 0)], n=(1, 0, 0), **KW)
    hofwand(g, [E_(D2), E_(D3)], .4, 24.1, [(1.4, 3.2), (5.4, 7.2), (9.4, 11.1), (13.1, 14.7), (20.0, 21.6)], WE, 2.7, 1.05)
    rand(g, [D2, D3], 24.06)
    rand(g, [SOx, D1, (700.0, -12.8)], 28.20)
    for (x, z), a, b, h in (((691.2, -10.6), 2.6, 1.8, 1.5), ((696.2, -12.4), .9, .9, 1.1), ((689.0, -9.0), .8, .8, 1.3)):
        aufbau(g, x, z, a, b, 28.2, h)
    kamin(g, Wand([E_((686.0, -12.8)), E_((700.0, -12.8))]), 11.0, 0, 27.8, 29.6, .56, .40, WE)


def aufbau(g, x, z, a, b, y, h, mat='Zink'):
    x, z = E_((x, z))
    w = Wand([(x - a / 2, z + b / 2), (x + a / 2, z + b / 2)])
    g.box(w, 0, a, y, y + h, -b, 0, mat, faces='flrtb', **N0)


def innen(g):
    """Flachdach über dem Hofbau mit Lichtschacht, zwei tiefe Höfe, Treppenturm"""
    R = [E_(q) for q in ((690.8, -31.0), (690.8, -29.0), (694.9, -29.0), (694.9, -16.9), (699.0, -16.9), (699.0, -21.2), an(-21.2), an(-33.2), (694.6, -33.6), (694.6, -31.0))]
    S1 = [E_(q) for q in ((697.3, -31.2), (697.3, -28.0), (699.7, -28.0), (699.7, -31.2))]
    deck(g, 'Dachbahn', R, 18.60, [S1])
    deck(g, 'Platten', S1, 5.30, [])
    H1 = [E_(q) for q in ((690.8, -25.0), (690.8, -16.9), (694.9, -16.9), (694.9, -25.0))]
    H2 = [E_(q) for q in ((699.0, -21.2), (699.0, -16.9), an(-16.9), an(-21.2))]
    for H in (H1, H2):
        deck(g, 'Platten', H, .40, [])
    R3, R5 = [(1.4, 3.2), (5.4, 7.2), (9.4, 11.1), (13.1, 14.7)], [(1.4, 3.2), (5.4, 7.2), (9.4, 11.1), (13.1, 14.7), (18.2, 20.0)]
    for a, b, y, r in ((H1[3], H1[2], 19.1, R3), (H2[1], H2[0], 19.1, R3), (H2[0], H2[3], 19.1, R3), (H2[3], H2[2], 18.4, R3), (H2[2], H2[1], 21.55, R5)):
        w = Wand([a, b])
        hofwand(g, [a, b], .4, y, r, 'PutzWeiss', 2.4, 1.05)
    for i in range(4):                                             # Lichtschacht
        w = Wand([S1[i], S1[(i + 1) % 4]])
        g.rect(w, 0, w.L, 5.3, 18.95, 0, 'PutzWeiss', **KW)
        v = Wand([w.xz(w.L, -.25), w.xz(0, -.25)])
        g.rect(v, 0, v.L, 18.55, 18.95, 0, 'PutzWeiss', **KW)
        g.sweep('Zink', [(0, 0), (w.L, 0)], [(.04, 18.95), (.04, 19.0), (-.29, 19.0), (-.29, 18.95)], w=w, caps=True, **N0)
    for a, b in ((H1[2], H1[3]), (H2[0], H2[1])):                  # Rückseiten der Brüstungen am Flachdach
        w = Wand([a, b])
        g.rect(w, 0, w.L, 18.55, 19.1, 0, 'PutzWeiss', **KW)
    # Treppenturm
    T = [E_(q) for q in ((690.8, -25.0), (694.9, -25.0), (694.9, -29.0), (690.8, -29.0))]
    for i in range(3):
        w = Wand([T[i], T[i + 1]])
        g.rect(w, 0, w.L, .4 if i == 0 else 18.5, 26.0, 0, 'PutzWeiss', **KW)
    deck(g, 'Dachbahn', T, 25.95, [])
    g.sweep('Zink', T, [(-.02, 25.9), (.06, 25.9), (.06, 26.05), (-.22, 26.05), (-.22, 25.95)], closed=False, caps=True, **N0)
    # Dachplatte des Rundbaus bis zur Rückwand von Nr. 12
    B = versatz(T2 + .28)
    deck(g, 'Dachbahn', B + [E_(HA), E_(an(-16.9)), E_((700.0, -16.9)), E_(D1)], Y2 - .15, [])
    for x, z, a, b, h in ((708.0, -8.5, 3.2, 1.6, 1.2), (703.5, -13.0, 2.2, 1.2, 1.0), (706.0, -4.4, 1.0, 1.0, .9), (697.4, -22.5, 1.6, 1.2, 1.1), (700.6, -25.0, 1.2, 2.2, 1.0)):
        aufbau(g, x, z, a, b, Y2 - .15 if z > -14 else 18.6, h)


def bau():
    g = Geo()
    rundbau(g)
    suedfluegel(g)
    innen(g)
    k = E_((700.0, -16.9))
    kasten(g, versatz(0) + [E_(HA), E_(an(-16.9)), k, E_(D1)], -.4, 16.2)
    kasten(g, [E_(q) for q in (SOx, D1, D2, D3)], -.4, 28)
    kasten(g, [E_(q) for q in ((694.9, -33.2), (694.9, -16.9), (699.0, -16.9), (699.0, -21.2), an(-21.2), an(-33.2))], -.4, 18.6)
    return umfaerben(g, 'Biber', 'BiberNeu')


def strahler():
    return []
