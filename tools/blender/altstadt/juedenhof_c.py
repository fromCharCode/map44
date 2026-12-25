"""Schössergasse 14 Ecke Sporergasse: graubeiges Barockhaus mit Putzfeldern, Sandsteinportal und dreigeschossigem Erker über Eck.

Grundriss LoD2, Hausgrenze, Achsen und Höhen aus einer Frontalaufnahme, Erker aus zwei Schrägaufnahmen, Dach nach dem Oberflächenmodell. Von der
Seite an der Sporergasse gibt es kein Foto, sie folgt der Gliederung der Schössergasse.
"""
from jhlib import *
from jhlib import _r
from johanneum import volutenkonsole

OX, OZ, OY = 583.0, -128.0, 0.0
INFO = {"file": "juedenhof_c.glb", "x": OX, "z": OZ, "y": OY, "yaw": 0.0, "teilhoehe": 34.0, "zelle": 26.0, "boden": .06,
        "notes": "Schössergasse 14: Grundriss LoD2, Westfront aus Frontalaufnahme, Dach nach dem Oberflächenmodell, Seite Sporergasse sinngemäß."}
ANSICHTEN = {}
E_ = ortsnetz(OX, OZ)
# scharfe Hausecke: Schnitt der beiden Fluchten, das LoD2 schrägt sie um 0,8 m ab; der flache Knick der Westflucht (7 cm) entfällt
ECK = treff(Wand([E_(C), E_(N)]), 0, Wand([E_(NW), E_(WG)]), 0)
FN, FW = Wand([E_(N30), ECK]), Wand([ECK, E_(WG)])
LN, LW = FN.L, FW.L
V0 = math.dist(ECK, E_(NW))                                        # Versatz der gemessenen Straßenmeter
FE, HE, HO = 'PutzGraugruen', 'PutzHell', 'FensterBraun'
OGS = ((5.40, 7.68), (9.81, 12.10), (14.29, 16.05))
FEL = ((4.66, 8.31), (9.22, 12.90), (13.73, 16.70))
PD, PR = Profil((-.34, 17.02), (7.60, 26.60)), Profil((7.60, 26.60), (14.75, 17.02))
ST = 'SteinHell'


def paar(g, w, a, e, einzel=False):
    """Doppelfenster in gemeinsamem hellem Rahmen; Rückgabe: Öffnungen aller Geschosse"""
    ops = []
    for u, o in OGS:
        gross = o - u > 2
        for x, b in (((a + e) / 2, e - a),) if einzel else ((a + .49, .98), (e - .49, .98)):
            ops.append(fenster(g, w, x, b, u, o, 0, 'ohne', HO, 3, HE, spal=2, reihen=(2, 2) if gross else (2, 1), quer=.60, tief=.16))
        f = .17
        for x0, x1, y0, y1 in ((a - f, a, u - f, o + f), (e, e + f, u - f, o + f), (a, e, o, o + f), (a, e, u - f, u)):
            flaeche(g, w, x0, x1, y0, y1, 0, .05, KP, 'flrtb', HE)
        if not einzel:
            flaeche(g, w, a + .98, e - .98, u, o, 0, .05, KP, 'flr', HE)
    return ops


def felder_(g, w, liste, ops):
    """vertiefte Putzfelder: heller Grund steht 3 cm vor der Feldfläche"""
    for a, e in liste:
        for u, o in FEL:
            lochwand(g, w, a, e, u, o, [q for q in ops if a < q.c < e and u < q.y0 < o], d=.006, mat=FE, **KP)
            b = .05
            for x0, x1, y0, y1 in ((a - b, a, u - b, o + b), (e, e + b, u - b, o + b), (a, e, o, o + b), (a, e, u - b, u)):
                flaeche(g, w, x0, x1, y0, y1, 0, .03, KP, 'flrtb', HE)


def gurte(g, w, s0, s1):
    for y0, y1 in ((8.86, 9.10), (13.0, 13.26)):
        zugleiste(g, HE, w, s0, s1, 0, [(0, y0 - .06), (.04, y0 - .04), (.05, y0 + .04), (.13, y0 + .08), (.17, y1 - .04), (.17, y1), (0, y1 + .05)], True, **KG)
        zugleiste(g, HE, w, s0, s1, 0, [(0, y0 - .34), (.03, y0 - .33), (.03, y0 - .27), (0, y0 - .26)], True, **KP)
        zugleiste(g, 'Zink', w, s0, s1, 0, [(.18, y1 - .01), (.18, y1 + .012), (0, y1 + .06)], False, **N0)
    zugleiste(g, HE, w, s0, s1, 0, [(0, 3.98), (.05, 4.0), (.06, 4.08), (.14, 4.14), (.18, 4.24), (.18, 4.32), (0, 4.37)], True, **KG)
    zugleiste(g, 'Zink', w, s0, s1, 0, [(.19, 4.31), (.19, 4.332), (0, 4.38)], False, **N0)


def portal(g, w, s, y0):
    """Sandsteinportal mit gequaderten Pfeilern, Stichbogen und gekröpftem Gesims"""
    o = bogenfeld(g, w, s, 1.80, y0, 2.62, .42, 0, ST, HO, True, 0, .42, 2.20)
    for q in (-1, 1):
        x = s + q * 1.13
        for i in range(7):                                         # wechselnd breite Quader
            y = y0 - .5 + (3.62 - y0) * i / 7 if i else -.6
            y1 = y0 - .5 + (3.62 - y0) * (i + 1) / 7
            b, v = (.24, .16) if i % 2 else (.21, .11)
            flaeche(g, w, x - b, x + b, y, y1 - .03, 0, v, KP, 'flrtb', ST)
        flaeche(g, w, x - .19, x + .19, -.6, 3.1, 0, .08, KP, 'flr', ST)
        volutenkonsole(g, w, x, 3.12, 3.90, .34, .30, .05, ST, KP)
    S = np.linspace(o.a, o.b, 11)
    g.sweep(ST, [(o.a, -.4)] + [(float(x), float(y)) for x, y in zip(S, o.hi(S))] + [(o.b, -.4)], [(.22, 0), (.22, .07), (.04, .07), (0, .03), (0, -.04)], w=w, plane='v', caps=False, **KG)
    zier(g, w, 'ta_maske_a', s, 3.0, 3.62, .07, .46, ST)
    P = [(s - 1.42, 0), (s - 1.42, .30), (s - .84, .30), (s - .84, .16), (s + .84, .16), (s + .84, .30), (s + 1.42, .30), (s + 1.42, 0)]
    g.sweep(ST, P, [(0, 3.80), (.03, 3.82), (.05, 3.92), (.14, 4.0), (.18, 4.12), (.18, 4.22), (0, 4.30)], w=w, caps=False, **KG)
    poly(g, ST, [_r(w, x, 4.30, d) for x, d in ((s - 1.42, 0), (s - 1.42, .30), (s + 1.42, .30), (s + 1.42, 0))], **KP)
    return o


def front(g, w, X, felder, liste, q):
    """Hauptfront; X = Fensterpaare, felder = Putzfelder, liste = Erdgeschoss, q = 1: Hausecke links, -1: rechts; alle Maße ab der Ecke"""
    m = (lambda a, e: (a, e)) if q > 0 else (lambda a, e: (w.L - e, w.L - a))
    ops = []
    for a, e in X:
        ops += paar(g, w, *m(a, e), e - a < 1.3)
    felder_(g, w, [m(a, e) for a, e in felder], ops)
    lochwand(g, w, 0, w.L, 4.0, 17.0, ops, mat=HE, **KW)
    gurte(g, w, 0, w.L)
    for a, e in (m(1.70, 2.12), m(w.L - .52, w.L - .06)):
        for y0, y1 in ((4.42, 8.48), (9.18, 12.62), (13.34, 16.62)):
            eckquader(g, w, a, e, y0, y1, .43, HE, 0, .03)
    eg = []
    for s, b, art in liste:
        x = m(s, s)[0]
        y0 = -.05 if q > 0 else -.12
        eg.append(portal(g, w, x, y0) if art == 'portal' else bogenfeld(g, w, x, b, y0, 3.36 - b / 2 + .02, b / 2 - .02, 0, HE, HO, art == 'tuer', .12, ym=2.36))
    lochwand(g, w, 0, w.L, -1.0, 4.02, eg, mat=HE, **KW)
    sockel(g, w, 0, w.L, eg, y=.42, aus=.05, rand=.12)
    K = sorted([(o.a - .16, o.b + .16) for o in eg])
    for (a, b), (c, d) in zip(K, K[1:]):                           # Spiegel auf den Pfeilern
        if .5 < c - b < 3:
            n = max(1, round((c - b) / 1.1))
            for i in range(n):
                f = (c - b) / n
                for y0, y1 in ((.72, 2.05), (2.25, 3.05)):
                    spiegelrahmen(g, w, b + f * (i + .5), f * .66, y0, y1, HE, .05, 0)
    x = m(0, 1.05)
    flaeche(g, w, *x, -1.0, 3.95, 0, .05, KP, 'flr', ST)            # Sandsteinpfeiler unter dem Erker
    zugleiste(g, HE, w, 0, w.L, 0, [(0, 16.62), (.05, 16.64), (.06, 16.74), (.12, 16.80), (.24, 16.90), (.30, 17.0), (.34, 17.02), (.34, 17.10), (0, 17.14)], True, **KG)


def erker_(g):
    """dreigeschossiger Kastenerker über Eck: breite Vorderseite nach Nordwesten, zwei schmale Seiten mit Rundbogenfenstern"""
    nn, nw = FN.n[0], FW.n[0]
    D = np.array([nn[0] + nw[0], nn[1] + nw[1]])
    D = D / np.linalg.norm(D)
    Q = np.array([-D[1], D[0]])                                    # quer zur Erkerachse, zur Schössergasse hin positiv
    Q = Q if Q @ np.array(FW.t[0]) > 0 else -Q
    O = np.array(ECK, float)
    f = lambda e, h: tuple(float(v) for v in O + D * e + Q * h)
    BZ = Wand([f(-1.4, -1.10), f(.67, -1.10), f(.67, 1.10), f(-1.4, 1.10)])
    T = [Wand([f(-1.4, -1.10), f(.67, -1.10)]), Wand([f(.67, -1.10), f(.67, 1.10)]), Wand([f(.67, 1.10), f(-1.4, 1.10)])]
    H = ((5.25, 7.95), (9.78, 12.42), (14.20, 16.10))
    for i, w in enumerate(T):
        s, b = (w.L / 2, 1.42) if i == 1 else ((w.L - .72, .70) if i == 0 else (.72, .70))
        ops = []
        for u, o in H:
            ops.append(fenster(g, w, s, b, u, o, 0, 'ohne', HO, 3, ST, bogen=.30 if i == 1 else .34, spal=4 if i == 1 else 2, reihen=(2, 2), quer=.58, tief=.15))
            for q in (-1, 1):                                      # Gewände und Keilsteine
                flaeche(g, w, *sorted((s + q * b / 2, s + q * (b / 2 + .11))), u, o - .32, 0, .04, KP, 'flrtb', ST)
            r = .30 if i == 1 else .34
            for k in range(-2, 3) if not lmlib.GROB else (0,):
                x = s + k * b * .24
                y = o - r * (abs(k) * .5) ** 2 * .96
                x1 = s + k * b * .34
                g.poly(ST, [_r(w, x - .07, y + .02, .05), _r(w, x + .07, y + .02, .05), _r(w, x1 + .10, o + .30, .05), _r(w, x1 - .10, o + .30, .05)], n=vorn_(w, s), **KP)
            flaeche(g, w, s - b / 2 - .04, s + b / 2 + .04, u - .72, u - .12, 0, .035, KP, 'flrtb', ST)
            if i == 1:
                zier(g, w, 'ta_ranke', s, u - .68, u - .16, .035, 1.2, ST)
        lochwand(g, w, 0, w.L, 4.3, 17.0, ops, mat=ST, **KW)
        for x in (.13, w.L - .13):                                 # Eckvorlagen
            for y0, y1 in ((4.44, 8.52), (9.16, 12.66), (13.32, 16.62)):
                flaeche(g, w, x - .13, x + .13, y0, y1, 0, .05, KP, 'flrt', ST)
                flaeche(g, w, x - .15, x + .15, y1 - .16, y1 - .04, 0, .09, KP, 'flrtb', ST)
    zugleiste(g, ST, BZ, 0, BZ.L, 0, [(-.80, 3.30), (-.62, 3.36), (-.55, 3.50), (-.30, 3.72), (-.10, 3.98), (-.06, 4.08), (.10, 4.12), (.18, 4.24), (.20, 4.36), (0, 4.42)], False, **KG)
    for y0, y1 in ((8.60, 9.10), (12.74, 13.26)):
        zugleiste(g, ST, BZ, 0, BZ.L, 0, [(0, y0), (.04, y0 + .02), (.05, y0 + .18), (.12, y0 + .26), (.20, y1 - .10), (.22, y1 - .02), (.22, y1), (0, y1 + .06)], False, **KG)
        zugleiste(g, 'Zink', BZ, 0, BZ.L, 0, [(.23, y1 - .01), (.23, y1 + .012), (0, y1 + .07)], False, **N0)
    zugleiste(g, ST, BZ, 0, BZ.L, 0, [(0, 16.60), (.05, 16.62), (.06, 16.76), (.14, 16.84), (.28, 17.0), (.34, 17.06), (.34, 17.18), (0, 17.24)], False, **KG)
    zugleiste(g, 'Zink', BZ, 0, BZ.L, 0, [(.33, 17.16), (.42, 17.16), (.46, 17.24), (.44, 17.27), (.10, 17.62), (-.30, 18.10), (-.62, 18.75), (-1.08, 19.35)], False, **N0)
    g.poly(ST, [(x, 3.31, z) for x, z in (f(-1.4, -.31), f(-.12, -.31), f(-.12, .31), f(-1.4, .31))], n=(0, -1, 0), **KG)


def dach_(g):
    hN = lambda t: schnitt_s(FN, FW, t)                            # Grat über der Hausecke
    hW = lambda t: schnitt_s(FW, FN, t)
    k = (26.60 - 17.02) / 7.15                                     # Neigung der Hofseite
    dach(g, FW, 0, LW, PD, 'BiberNeu', links=hW)
    dach(g, FN, 0, LN, PD, 'BiberNeu', rechts=hN, links=lambda t: LN - (7.60 + (26.60 - PD.y(t)) / k))
    dach(g, FW, 0, LW, PR, 'BiberNeu', links=lambda t: PD.t(26.60 - (t - 7.60) * k) if t > 7.61 else 7.60)
    first(g, _r(FW, hW(-.34), 17.05, .34), _r(FW, hW(7.6), 26.63, -7.6), 'BiberNeu')
    first(g, _r(FW, hW(7.6), 26.63, -7.6), _r(FW, LW, 26.63, -7.6), 'BiberNeu')
    for w, a, e in ((FW, 1.6, LW), (FN, 0, LN - 1.6)):
        zugleiste(g, 'Zink', w, a, e, 0, [(.32, 17.09), (.42, 17.08), (.48, 17.14), (.49, 17.22), (.46, 17.22), (.41, 17.14), (.31, 17.16)], True, **N0)
    for m in (4.15, 7.73, 10.74, 13.98, 17.58):
        spitzgaube(g, FW, m + V0, -.06, 17.52, .78, 1.78, 1.9, HE, HO, False, 'BiberNeu')
    for m in (7.35, 10.50, 13.60, 17.36):
        spitzgaube(g, FW, m + V0, -2.78, 20.72, .76, 1.50, 1.8, HE, HO, False, 'BiberNeu')
    for m in (4.60, 8.10, 11.50):
        spitzgaube(g, FN, LN - m, -.06, 17.52, .78, 1.78, 1.9, HE, HO, False, 'BiberNeu')
    spitzgaube(g, FN, LN - 8.0, -2.78, 20.72, .76, 1.50, 1.8, HE, HO, False, 'BiberNeu')
    for m in (8.6, 12.6, 16.7):
        kamin(g, FW, m + V0, 7.6, 25.6, 28.3, .62, .50, HE)
    P = Profil(PD.P[0], PD.P[1], PR.P[1])
    brandwand(g, FW, LW - .17, P, .30, .34, HE, 'BiberNeu')
    seitenwand(g, FW, LW, P, HE, 1, 14.0)


def bau():
    g = Geo()
    v = V0
    pa = [(3.09, 5.38), (6.93, 9.19), (10.42, 11.56), (12.82, 15.06), (16.60, 18.88)]
    front(g, FW, [(a + v, e + v) for a, e in pa], [(2.25 + v, 5.91 + v), (6.50 + v, 15.64 + v), (16.21 + v, 19.38 + v)],
          [(4.50 + v, 1.55, 'tuer'), (8.04 + v, 1.62, 'fenster'), (11.10 + v, 0, 'portal'), (14.0 + v, 1.80, 'fenster'), (17.80 + v, 1.80, 'fenster')], 1)
    front(g, FN, [(3.60, 5.89), (7.05, 9.34), (10.62, 11.76)], [(2.76, 6.42), (6.62, 12.35)], [(4.75, 1.55, 'fenster'), (8.20, 1.62, 'fenster'), (11.2, 1.30, 'tuer')], -1)
    erker_(g)
    dach_(g)
    # Hofseite
    a, b = innen(FW, LW, 14.95), innen(FW, 11.5, 14.95)
    hofwand(g, [a, b], 4.4, 17.2, ((5.4, 7.3), (9.8, 11.7), (14.1, 15.8)), HE, 2.6, 1.05)
    rohr(g, FW, 1.62, -.1, 16.4, .09, .05)
    rohr(g, FW, LW - .03, -.1, 16.4, .09, .05)
    kasten(g, [E_(N30), ECK, E_(WG), a, innen(FN, 0, 9.0)], -.6, 17.2)
    return g


def strahler():
    return []
