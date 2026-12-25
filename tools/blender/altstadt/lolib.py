"""Quartier VIII/2 zwischen Sporergasse und Stallhof: gemeinsame Eckpunkte und kleine Bauteile."""
from jhlib import *
from jhlib import _r

# Weltmeter (LoD2): Bosesches Haus, Neubau, Sporergasse 9, Löwenhof
A, BN, D, E, F = (578.0, -143.9), (599.87, -140.29), (612.2, -139.5), (625.2, -139.8), (619.6, -157.9)
G0, G1 = (581.1, -161.5), (589.45, -159.95)                        # Nordgiebel des Boseschen Hauses
LN, LW, LS, L1, L2, L3, L4, L5 = (609.9, -188.8), (587.2, -194.8), (585.4, -186.6), (588.9, -185.6), (588.7, -184.9), (600.1, -179.7), (599.4, -171.9), (601.7, -159.9)
WS, RA = 'PutzWeiss', 'PutzHell'                                   # weißer Putz, graue Steinrahmen


def rundkamin(g, w, s, t, y0, y1, la=.62, lb=.42, mat=WS):
    """weiß geputzter Schornstein mit Tonnenhaube aus Blech, Haubenachse längs der Traufe"""
    P = [w.xz(s - la, -t - lb), w.xz(s + la, -t - lb), w.xz(s + la, -t + lb), w.xz(s - la, -t + lb)]
    P = P if flaeche2(P) < 0 else P[::-1]
    h = lb + .02
    g.sweep('Zink', P, [(.03, y0), (.03, y1 - h - 1.5), (0, y1 - h - 1.45)], closed=True, **N0)
    g.sweep(mat, P, [(0, y1 - h - 1.45), (0, y1 - h - .14), (.06, y1 - h - .10), (.06, y1 - h), (-.05, y1 - h)], closed=True, **KT)
    n = 3 if lmlib.GROB else 9
    a = [math.pi * i / n for i in range(n + 1)]
    for u, v in zip(a, a[1:]):
        m = (u + v) / 2
        k = np.array(w.n[0]) * math.cos(m)
        g.poly('Zink', [_r(w, x, y1 - h + h * math.sin(c), -t + h * math.cos(c)) for x, c in ((s - la - .04, u), (s + la + .04, u), (s + la + .04, v), (s - la - .04, v))], n=(float(k[0]), math.sin(m), float(k[1])), **N0)
    for q in (-1, 1):
        g.poly('Zink', [_r(w, s + q * (la + .03), y1 - h + h * math.sin(c), -t + h * math.cos(c)) for c in a], n=(w.t[0][0] * q, 0, w.t[0][1] * q), **N0)


def schleppgaube(g, w, s, d, y0, br, h, pr, steigung=.42, mat=RA, holz=HB, dachmat='BiberNeu', rand=.13, reihen=2):
    """Gaube mit abgeschlepptem Ziegeldach: Stirn d vor der Wandebene, das Dach läuft mit geringerer Neigung in die Fläche zurück"""
    a, e, yt = s - br / 2 - rand, s + br / 2 + rand, y0 + h + .16
    o = Op(s, br, y0 + .10, y0 + h)
    g.raum = 3
    g.fenster(w, o, .12, d=d, frame=[(.05, 0), (.05, .025), (0, .015)], mat=mat, cols=2, rows=reihen, bar=.03, rahmen=.05, glas='GlasHaus', holz=holz, **KP)
    g.raum = 0
    g.panel(w, a, e, y0 - .35, yt, [o], d, mat, **KP)
    (t0, h0), (t1, h1) = pr.P[0], pr.P[1]
    k = (h1 - h0) / (t1 - t0)
    te = (yt - steigung * -d - h0 + k * t0) / (k - steigung)        # Schnitt der Gaubenfläche mit dem Hauptdach
    ye = yt + steigung * (te + d)
    for q, x in ((-1, a), (1, e)):
        g.poly(mat, [_r(w, x, y0 - .35, d), _r(w, x, yt, d), _r(w, x, ye, -te)], n=(w.t[0][0] * q, 0, w.t[0][1] * q), **KW)
    c = .10
    P = [_r(w, a - c, yt + .03, d + .14), _r(w, e + c, yt + .03, d + .14), _r(w, e + c, ye + .10, -te - .06), _r(w, a - c, ye + .10, -te - .06)]
    poly(g, dachmat, P, age=.1, ash=0)
    g.sweep('Zink', [(a - c, d + .10), (e + c, d + .10)], [(0, yt - .04), (.05, yt - .03), (.06, yt + .035), (0, yt + .06)], w=w, caps=True, **N0)
    for q, x in ((-1, a - c), (1, e + c)):                          # Ortgang
        g.poly('Zink', [_r(w, x, yt - .05, d + .14), _r(w, x, yt + .03, d + .14), _r(w, x, ye + .10, -te - .06), _r(w, x, ye, -te - .06)], n=(w.t[0][0] * q, 0, w.t[0][1] * q), **N0)


def gewaende(g, w, s, br, y0, y1, d=0.0, holz=HB, reihen=(2, 2), mat=RA, fas=.19, doppel=0.0, raum=3, tief=.17):
    """Fenster mit flachem Steinrahmen; doppel = Achsabstand eines Paars in gemeinsamem Rahmen"""
    if not doppel:
        return [fenster(g, w, s, br, y0, y1, d, 'glatt', holz, raum, mat, fas, spal=2, reihen=reihen, quer=.55, vorn=.03, tief=tief)]
    X = [s - doppel / 2, s + doppel / 2]
    ops = [fenster(g, w, x, br, y0, y1, d, 'ohne', holz, raum, mat, spal=2, reihen=reihen, quer=.55, tief=tief) for x in X]
    a, e = X[0] - br / 2, X[1] + br / 2
    for x0, x1, u, o in ((a - fas, a, y0 - fas, y1 + fas), (e, e + fas, y0 - fas, y1 + fas), (a, e, y1, y1 + fas), (a, e, y0 - fas, y0), (a + br, e - br, y0, y1)):
        flaeche(g, w, x0, x1, u, o, d, d + .03, KP, 'flrtb', mat)
    return ops


def laden(g, w, s, br, y0, y1, holz='RahmenGrau', tuer=False, mat=RA, teile=1, tief=.24):
    """Ladenöffnung im Erdgeschoss: gefaster Steinrahmen, großes Glas mit Oberlicht"""
    o = Op(s, br, -.6 if tuer else y0, y1)
    g.fenster(w, o, tief + .03, frame=[(.20, 0), (.20, .04), (.13, .05), (.05, .02), (0, -.02)], mat=mat, glas=None, sill=False, **KP)
    ym = y1 - .55
    g.raum = 4
    for i in range(teile):
        f = br / teile
        g.fenster(w, Op(o.a + f * (i + .5), f, y0 + .02, ym), tief, frame=None, mat=holz, cols=1, rows=1, bar=.05, rahmen=.075 if tuer else .05, glas='GlasHaus', holz=holz, sill=False, **N0)
    g.fenster(w, Op(s, br, ym + .05, y1), tief, frame=None, mat=holz, cols=teile, rows=1, bar=.05, rahmen=.05, glas='GlasHaus', holz=holz, sill=False, **N0)
    g.raum = 0
    g.box(w, o.a, o.b, ym - .02, ym + .07, -tief - .02, -tief + .06, holz, faces='ftb', **N0)
    if tuer:
        g.box(w, o.a, o.b, -.8, y0, -tief - .04, .02, 'Granit', faces='ft', **N0)
    return o


def ballen(g, w, s, y, r, d, mat, sq=(1.0, 1.0), n=10):
    """flach gewölbter Knopf oder Schild auf der Wand"""
    g.scheibe(w, s, y, [(r, d), (r * .96, d + r * .22), (r * .72, d + r * .42), (r * .36, d + r * .52), (0, d + r * .55)], n, mat, sq=sq, **KT)


# ---------------------------------------------------------------- gemeinsame Dachpunkte des Löwenhofs (Weltmeter, Höhe zuletzt)
L6 = (606.17, -159.0)                                              # Nordwestecke von Sporergasse 9, Beginn des Ostflügels
NN, OO, HH = Wand([LN, LW]), Wand([F, LN]), Wand([L6, F])          # Nordfront, Ostfront, Grenze zu Sporergasse 9
YL = 12.80                                                         # Traufhöhe beider Flügel
PN, PE = Profil((-.5, YL), (4.3, 18.35)), Profil((-.5, YL), (6.25, YL + 6.75 * 5.55 / 5.04))
SN = 1.183                                                         # Neigung der Hofseite des Nordflügels
R0 = treff(NN, 4.3, OO, 4.54) + (18.35,)                           # First und Grat treffen sich über der Nordostecke
RS = treff(OO, 6.25, HH, 0) + (PE.Y[-1],)
GF = treff(NN, -.5, OO, -.5) + (YL,)
FS = tuple(NN.xz(4.0, -4.3)) + (18.35,)                            # hier beginnt das flache Hofdach am Nordfirst
K0 = (592.9, -186.3)
K0 += (18.35 - (float(-(np.array(K0) - np.array(LN)) @ np.array(NN.n[0])) - 4.3) * SN,)
K1, K2, K3 = (601.8, -181.3, 16.0), (601.75, -172.0, 15.5), (605.0, -159.24, 16.9)   # Kante des Hofdachs


def lauf(w, p):
    """Weg des Punkts p längs der geraden Wand w"""
    return float((np.array(p[:2]) - np.array(w.xz(0, 0))) @ np.array(w.t[0]))


def tiefe(w, p):
    """Abstand des Punkts p hinter der geraden Wand w"""
    return -float((np.array(p[:2]) - np.array(w.xz(0, 0))) @ np.array(w.n[0]))


def gelaender(g, w, s0, s1, y, d=-.05, hoch=1.04, mat='EisenHell', takt=.125):
    """Stabgeländer: flacher Handlauf, Untergurt, dünne Stäbe"""
    g.box(w, s0, s1, y + hoch - .035, y + hoch, d - .05, d, mat, faces='ftbkrl', **N0)
    g.box(w, s0, s1, y + .08, y + .11, d - .035, d - .015, mat, faces='ftb', **N0)
    n = max(1, round((s1 - s0) / 1.9))
    for i in range(n + 1):
        s = s0 + .02 + (s1 - s0 - .04) * i / n
        g.box(w, s - .02, s + .02, y - .02, y + hoch - .03, d - .04, d - .01, mat, faces='flr', **N0)
    if not lmlib.GROB:
        vorher, g.grp = g.grp, 'nah'
        n = int((s1 - s0) / takt)
        for i in range(1, n):
            s = s0 + (s1 - s0) * i / n
            g.box(w, s - .007, s + .007, y + .1, y + hoch - .03, d - .032, d - .018, mat, faces='flr', **N0)
        g.grp = vorher
