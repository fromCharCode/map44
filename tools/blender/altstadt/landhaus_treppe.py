"""Landhaus (Stadtmuseum), Teil 3: die stählerne Fluchttreppe vor der Ostseite.

Ein verdrehter Korb aus verzinkten Rohren trägt eine eckige Wendeltreppe, die je Geschoss auf eine Brücke zu den Türen führt.
Die Knoten stammen aus zwei Fotos von Garten und Pirnaischem Platz, in Haus-Koordinaten (a, b, y).
"""
from landhauslib import *
from terrassenlib import balken, stab

INFO = {"file": "landhaus_treppe.glb", "x": OX, "z": OZ, "y": OY, "yaw": 0.0, "teilhoehe": 26.0, "zelle": 30.0, "boden": .3,
        "notes": "Fluchttreppe am Landhaus: Rohrkorb, Podeste, Läufe und Brücken nach zwei Fotos trianguliert."}
RO, TR = 'Zink', 'EisenHell'
F0 = .30
SP = [                                                             # Stützen: Kopf, dann Knoten von oben nach unten
    [(41.2, -3.0, 18.0), (42.6, -3.9, 11.3), (43.6, -3.1, 6.35), (45.1, -3.9, 2.2), (44.7, -3.6, F0)],
    [(43.7, -4.5, 18.3), (43.3, -4.2, 11.3), (44.7, -4.7, 6.35), (45.2, -4.1, 2.2), (45.4, -4.4, F0)],
    [(43.7, -4.5, 18.3), (44.0, -5.2, 11.3), (44.8, -4.9, 6.35), (44.9, -6.4, 2.2), (44.2, -6.9, F0)],
    [(44.8, -6.2, 18.7), (45.0, -6.5, 11.75), (45.3, -6.2, 6.80), (44.3, -8.1, 2.85), (45.0, -8.6, F0)],
    [(47.2, -8.0, 19.6), (46.3, -8.2, 11.75), (45.6, -7.6, 6.80), (44.3, -8.3, 2.85), (45.2, -8.9, F0)],
    [(45.2, -9.4, 19.2), (46.5, -8.9, 11.75), (45.2, -9.2, 6.80), (43.6, -9.8, 2.85), (43.8, -10.1, F0)],
    [(45.2, -9.4, 19.2), (45.6, -10.2, 11.75), (44.9, -9.9, 6.80), (42.6, -10.5, 2.85), (43.2, -10.4, F0)],
    [(42.2, -10.0, 18.3), (43.7, -10.6, 11.75), (43.6, -10.7, 6.80), (42.2, -10.6, 2.85), (42.5, -10.2, F0)],
    [(39.2, -9.9, 17.2), (40.4, -10.2, 13.75), (40.2, -10.2, 8.80), (39.8, -10.2, 4.65), (39.6, -10.1, F0)],
    [(36.6, -8.9, 16.2), (37.2, -9.6, 13.75), (37.3, -9.6, 8.80), (37.3, -9.5, 4.65), (37.3, -9.3, F0)],
    [(37.4, -5.4, 16.0), (37.6, -5.6, 13.75), (37.5, -5.2, 8.80), (37.6, -5.1, 4.65), (38.0, -5.1, F0)],
    [(37.4, -5.4, 16.0), (38.4, -4.9, 13.75), (38.2, -4.7, 8.80), (38.3, -4.7, 4.65), (38.4, -4.8, F0)],
    [(39.9, -4.0, 17.4), (40.9, -4.0, 11.3), (42.4, -2.9, 6.35), (43.3, -2.7, 2.2), (43.4, -2.9, F0)],
]
KOPF = [(41.2, -3.0, 18.0), (43.7, -4.5, 18.3), (44.8, -6.2, 18.7), (47.2, -8.0, 19.6), (45.2, -9.4, 19.2), (42.2, -10.0, 18.3), (39.2, -9.9, 17.2), (36.6, -8.9, 16.2), (37.4, -5.4, 16.0), (39.9, -4.0, 17.4)]
BR_ = (4.80, 8.98, 13.90)                                          # Brücken
L1_, L2_ = (2.35, 6.50, 11.45), (3.00, 6.95, 11.90)                # Podeste zum Garten und zur Straße
AU = ([(43.4, -2.8), (45.1, -4.0), (44.8, -6.5), (42.4, -5.6)], [(42.5, -3.0), (44.6, -4.8), (44.9, -5.9), (42.5, -5.5)], [(42.0, -3.9), (43.3, -4.4), (44.7, -6.2), (42.0, -5.8)])
AS = ([(44.6, -7.3), (44.1, -8.3), (43.4, -10.0), (42.4, -10.4), (42.4, -7.2)], [(45.1, -6.7), (45.4, -7.7), (44.8, -9.8), (43.4, -10.5), (42.5, -7.0)], [(45.2, -7.0), (46.1, -8.3), (45.4, -10.0), (43.5, -10.4), (42.4, -7.2)])
WAND = 31.32
ANSICHTEN = {'t2': ((937, 1.8, 109.5), (917, 9.5, 69), 34, (200, 45)), 't51': ((1006, 2.1, 83.6), (922, 9, 76), 20, (120, 40)), 'tnah': ((940, 2, 88), (923, 5, 80), 64, (180, 45)), 'tluft': ((950, 30, 100), (922, 8, 78), 36, (170, 45)), 'tbr': ((935, 11, 70), (921, 9, 76), 60, (120, 45))}


def v(p):
    return np.array(h_(*p), float)


def rohr_(g, a, b, r=.105, mat=RO, segs=9):
    g.tube(mat, [tuple(v(a)), tuple(v(b))], r, segs, **N0)


def handlauf(g, P, ende=(True, True)):
    """Geländer aus Flachstahlpfosten, Handlauf und vier gespannten Seilen; P = Raumpunkte am Fuß"""
    P = [np.array(p, float) for p in P]
    vor = g.grp
    e = np.array([0, 1.0, 0])
    for a, b in zip(P, P[1:]):
        g.tube(TR, [a + e * 1.05, b + e * 1.05], .021, 6, **N0)
        g.grp = 'nah'
        for h in (.18, .38, .58, .80):
            g.tube('Edelstahl', [a + e * h, b + e * h], .005, 3, **N0)
        n = max(1, int(round(np.linalg.norm(b - a) / 1.25)))
        for i in range(n + 1):
            p = a + (b - a) * i / n
            g.lathe(TR, (p[0], p[2]), [(.026, p[1] - .16), (.026, p[1] + 1.05)], 4, **N0)
        g.grp = vor


def rost(g, P, y, d=.20):
    """Podest aus Gitterrost mit umlaufendem U-Profil; P in Haus-Koordinaten"""
    Q = [E_(*p) for p in P]
    if flaeche2(Q) > 0:
        Q = Q[::-1]
    for yy, n in ((y, 1), (y - .045, -1)):
        g.poly('Rost', [(x, yy, z) for x, z in (Q if n > 0 else Q[::-1])], n=(0, n, 0), **N0)
    for a, b in zip(Q, Q[1:] + Q[:1]):
        balken(g, (a[0], y - d / 2, a[1]), (b[0], y - d / 2, b[1]), .06, d, TR)
    # Unterzüge
    c = np.mean(np.array(Q), 0)
    vor, g.grp = g.grp, 'nah'
    for a in Q:
        balken(g, (a[0], y - .13, a[1]), (c[0], y - .13, c[1]), .05, .12, TR)
    g.grp = vor


def lauf(g, a, b, breite=1.25):
    """gerader Lauf zwischen zwei Punkten (a, b, y) auf Podesthöhe: Wangen und Gitterroststufen mit offenem Tritt"""
    A, B = v(a), v(b)
    t = B - A
    q = np.array([-t[2], 0, t[0]])
    q = q / np.linalg.norm(q) * breite / 2
    n = max(2, int(round(abs(t[1]) / .175)))
    for s in (-1, 1):
        balken(g, A + q * s + (0, -.05, 0), B + q * s + (0, -.05, 0), .05, .26, TR)
        handlauf(g, [A + q * s, B + q * s])
    h = np.array([t[0], 0, t[2]]) / n
    for i in range(n):
        p = A + t * (i + .5) / n + (0, abs(t[1]) / n / 2, 0)
        E = [p - q - h * .55, p + q - h * .55, p + q + h * .55, p - q + h * .55]
        g.poly('Rost', [tuple(x) for x in E], n=(0, 1, 0), **N0)
        g.poly('Rost', [tuple(x - (0, .04, 0)) for x in E], n=(0, -1, 0), **N0)
        for u, w in ((E[0], E[1]), (E[2], E[3])):
            balken(g, u - (0, .02, 0), w - (0, .02, 0), .012, .045, TR)


def korb(g):
    for S in SP:
        for a, b in zip(S, S[1:]):
            rohr_(g, a, b)
            x = v(b)
            g.lathe(RO, (x[0], x[2]), [(0, x[1] - .115), (.08, x[1] - .09), (.112, x[1]), (.08, x[1] + .09), (0, x[1] + .115)], 9, **N0)
        x = v(S[-1])
        g.lathe('Granit', (x[0], x[2]), [(.26, F0 - .4), (.26, F0 + .03), (0, F0 + .03)], 10, **N0)
    for a, b in zip(KOPF, KOPF[1:] + KOPF[:1]):
        u, w = np.array(a), np.array(b)
        rohr_(g, u - (0, 0, .22), w - (0, 0, .22), .062, TR, 7)
        t = (w - u) / np.linalg.norm(w - u)
        for p, s in ((u, 1), (w, -1)):                             # Laschen mit Bolzen
            balken(g, v(p - (0, 0, .22)), v(p - (0, 0, .22) + t * s * .55), .05, .15, RO)
        x = v(a)
        g.lathe(RO, (x[0], x[2]), [(.105, x[1] - .01), (.105, x[1] + .16), (.085, x[1] + .20), (0, x[1] + .21)], 9, **N0)
    # Querriegel zwischen benachbarten Knoten, Seilkreuze in den Feldern
    n = len(SP)
    for i in range(n):
        S, T = SP[i], SP[(i + 1) % n]
        for k in (1, 2, 3):
            d = math.dist(S[k], T[k])
            if d < 2.9 and abs(S[k][2] - T[k][2]) < .7:
                rohr_(g, S[k], T[k], .06, RO, 7)
        vor, g.grp = g.grp, 'nah'
        for k in range(4):
            if math.dist(S[k], T[k + 1]) < 8.5 and math.dist(S[k], T[k]) > .4 or k == 0:
                g.tube('Edelstahl', [tuple(v(S[k])), tuple(v(T[k + 1]))], .011, 4, **N0)
                g.tube('Edelstahl', [tuple(v(T[k])), tuple(v(S[k + 1]))], .011, 4, **N0)
        g.grp = vor
    # Innere Masten mit Kopfplatten
    for a, b, h, da, db in ((41.3, -5.95, 15.6, .35, .25), (41.7, -6.9, 13.4, -.5, .3), (41.2, -6.9, 14.9, .25, -.35), (39.2, -6.3, 14.6, -.2, .1), (39.4, -7.6, 13.2, .3, .2)):
        rohr_(g, (a, b, F0), (a + da, b + db, h), .095, TR, 9)
        p = v((a + da, b + db, h))
        g.lathe(RO, (p[0], p[2]), [(.20, p[1] - .02), (.20, p[1] + .04), (0, p[1] + .04)], 8, **N0)
    for y in BR_ + L1_[1:]:                                        # Ringe, an denen die Podeste hängen
        P = [(41.4, -5.8), (41.9, -6.8), (41.2, -7.1), (39.3, -7.5), (39.2, -6.2)]
        for a, b in zip(P, P[1:] + P[:1]):
            rohr_(g, (*a, y - .28), (*b, y - .28), .05, TR, 6)


def treppe(g):
    u = F0
    for k in range(3):
        y1, y2, yb = L1_[k], L2_[k], BR_[k]
        A, S = AU[k], AS[k]
        # Lauf vom Boden oder von der Brücke hinaus zum Podest auf der Gartenseite
        x0 = 38.9 if k == 0 else 39.4
        m = ((A[0][0] + A[3][0]) / 2, (A[0][1] + A[3][1]) / 2)
        lauf(g, (x0, -4.75 if k else -4.6, u), (m[0] + .05, m[1], y1), 1.35 if k < 2 else 1.25)
        rost(g, A, y1)
        handlauf(g, [h_(*p, y1) for p in (A[0], A[1], A[2])])
        # drei Stufen hoch zum Podest an der Straßenseite
        p, q = ((A[2][0] + A[3][0]) / 2, (A[2][1] + A[3][1]) / 2), ((S[0][0] + S[-1][0]) / 2, (S[0][1] + S[-1][1]) / 2)
        lauf(g, (*p, y1), (*q, y2), 2.0)
        rost(g, S, y2)
        handlauf(g, [h_(*p, y2) for p in S[:4]])
        # Lauf zurück zur Brücke
        lauf(g, (42.55, -9.75, y2), (39.9, -9.55, yb), 1.25)
        P = [(39.95, -10.15), (39.95, -8.9), (39.5, -8.3), (39.5, -5.45), (39.4, -4.1), (38.2, -4.2), (37.4, -5.6), (37.3, -8.0), (WAND, -8.0), (WAND, -9.40), (37.3, -9.75)]
        if k == 2:                                                 # oben endet die Treppe, das Podest reicht nur bis zur Brücke
            P = [(39.95, -10.15), (39.95, -8.9), (38.8, -8.0), (WAND, -8.0), (WAND, -9.40), (37.3, -9.75)]
        rost(g, P, yb, .24)
        if k < 2:
            handlauf(g, [h_(*p, yb) for p in P[2:4]])
            handlauf(g, [h_(*p, yb) for p in P[5:9]])
        else:
            handlauf(g, [h_(*p, yb) for p in P[1:4]])
        handlauf(g, [h_(*p, yb) for p in (P[-2], P[-1], P[0])])
        for a in (31.9,):                                          # Konsolen an der Hauswand
            for b in (-8.1, -9.3):
                balken(g, h_(31.3, b, yb - .75), h_(a + .5, b, yb - .22), .06, .08, TR)
        u = yb
    # Poller auf dem Gehweg vor den Türen
    for i in range(7):
        x, z = E_(33.6 + .15 * i, -9.6 - 1.55 * i)
        g.lathe('Edelstahl', (x, z), [(.05, .0), (.05, 1.18), (.04, 1.20), (0, 1.20)], 9, **N0)


def kollision(g):
    for S in SP:
        x = v(S[-1])
        g.kol([(x[0] - .12, x[2] - .12), (x[0] + .12, x[2] - .12), (x[0] + .12, x[2] + .12), (x[0] - .12, x[2] + .12)], -.5, 3.0)


TEILE = (korb, treppe, kollision)


def bau():
    g = Geo()
    for f in TEILE:
        f(g)
    return g
