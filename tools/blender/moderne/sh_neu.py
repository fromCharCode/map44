"""Neubau der Schwimmhalle (2016) an der Freiberger Straße und der niedrige Zwischenbau zur alten Halle.

Verputzter Kubus von 40,6 x 61,8 m, Oberkante 12,0 m. Fensterband an der Straße und an der Maternistraße, blaue Leuchtschrift, auf dem
Dach zwei Felder Solarmodule und kleine Oberlichter. Durch das Band sieht man die Schwimmhalle mit gelben Tribünensitzen. Das Zeichen des
Betreibers fehlt mit Absicht. Geschätzt: Südseite, Lage des Beckens, Aufbau der Tribüne, Technik auf dem Zwischenbau.
"""
from shlib import *

MITTE = (-29.2, 32.6)
INFO = info('sh_neu.glb', MITTE, zelle=34.0, teilhoehe=99.0, notes='Neubau der Schwimmhalle an der Freiberger Straße, nach Fotos, Höhenmodell und Kataster eigen modelliert')
# Pfosten der Straßenseite als s-Werte (von West nach Ost), Türfelder nach den Fotos
PF_N = [-52.52, -50.94, -48.1, -45.15, -42.2, -39.1, -36.08, -33.05, -31.62, -28.4, -25.25, -23.45, -20.5, -17.57, -14.57, -11.55, -8.5, -5.4, -2.3]
TUER_N = [(-52.52, -50.94), (-33.05, -31.62), (-25.25, -23.45)]
PF_W = [7.45 + 3.032 * i for i in range(18)]


def huelle(g):
    n = Wand([(W0, V_N), (N_W, V_N)])                       # Straßenseite, von außen von links nach rechts
    X = lambda s: W0 - s
    p = [X(s) for s in PF_N[::-1]]
    ecke = X(N_O)
    wand_loch(g, n, TIEF, F_H, [(p[0], ecke, FU, FO)], s0=0, s1=ecke)
    wand_loch(g, n, TIEF, N_H, [(ecke, p[-1], FU, FO)], s0=ecke, s1=n.L)
    tu = [i for i, (a, b) in enumerate(zip(p[:-1], p[1:])) if any(abs(a - X(q)) < .1 for _, q in TUER_N)]
    band(g, n, p, FU, FO, tueren=tu)
    if not lmlib.GROB:                                      # helle Sohlbank aus Betonwerkstein
        liegend(g, n, p[0], p[-1], -.14, .16, FU, 'ShBeton')
        g.box(n, p[0], p[-1], FU - .16, FU, 0, .16, 'ShBeton', faces='fblr', age=.4, ash=0)
    w = Wand([(N_W, V_N), (N_W, V_S)])                      # Maternistraße
    q = [v - V_N for v in PF_W]
    wand_loch(g, w, TIEF, N_H, [(q[0], q[-1], .68, 4.85)])
    band(g, w, q, .68, 4.85)
    if not lmlib.GROB:                                      # der Hallenboden liegt höher als die Straße: Brüstung hinter dem Glas
        iw = Wand([(N_W + .26, V_N + q[0]), (N_W + .26, V_N + q[-1])])
        g.rect(iw, 0, iw.L, .68, BODEN, 0, 'ShIDunkel', **N0)
    s = Wand([(N_W, V_S), (W0, V_S)])                       # Hofseite
    e = N_O - N_W
    fe = [(4.0 + 3.0 * i, 6.4 + 3.0 * i, 2.35, 4.45) for i in range(12)]
    fz = [(e + 1.6 + 3.0 * i, e + 4.0 + 3.0 * i, 2.35, 4.45) for i in range(4)]
    tor = (e + 13.7, e + 16.1, BODEN, 4.10)
    wand_loch(g, s, TIEF, N_H, fe, s0=0, s1=e)
    wand_loch(g, s, TIEF, F_H - .15, fz + [tor], s0=e, s1=s.L)
    for a, b, u, o in fe + fz:
        band(g, s, [a, (a + b) / 2, b], u, o, raum=0 if a > e else 2)
        if not lmlib.GROB:
            g.box(s, a - .03, b + .03, u - .05, u, -.14, .05, KAPPE, faces='ftblr', **N0)
    if lmlib.GROB:
        g.rect(s, tor[0], tor[1], tor[2], tor[3], .02, 'ShTuer', **N0)
    else:
        g.rect(s, *tor, -.14, 'ShTuer', **N0)
        for x in (tor[0] + .03, (tor[0] + tor[1]) / 2 - .01, tor[1] - .05):
            g.box(s, x, x + .02, tor[2], tor[3], -.14, -.125, 'ShFuge', faces='f', **N0)
    o_ = Wand([(N_O, V_S), (N_O, V_N)])                     # über dem Dach des Zwischenbaus
    g.rect(o_, 0, o_.L, 6.3, N_H, 0, PUTZ, **P)
    # Dachränder und Flächen
    kappe(g, eck(N_W, N_O, V_N, V_S), N_H - .09)
    deckel(g, 'ShKies', eck(N_W + .3, N_O - .3, V_N + .3, V_S - .3), 11.68, True, age=.35, ash=0)
    if not lmlib.GROB:
        innenwand(g, N_W + .42, N_O - .42, V_N + .42, V_S - .42, 11.68, N_H - .03, PUTZ, weite=9)
    k = dict(age=.2, ash=0)
    for w_, a, b, y in ((n, 0, ecke, F_H - .09), (s, e, s.L, F_H - .24)):
        g.box(w_, a, b, y, y + .09, -.40, .045, KAPPE, faces='ftbl' if w_ is n else 'ftbr', **k)
    deckel(g, 'ShKies', eck(N_O, W0, V_N + .3, V_S - .3), 6.42, True, age=.35, ash=0)
    if not lmlib.GROB:
        for w_ in (Wand([(N_O, V_N + .40), (W0, V_N + .40)]), Wand([(W0, V_S - .40), (N_O, V_S - .40)])):
            g.rect(w_, 0, w_.L, 6.42, F_H - .1, 0, PUTZ, **P)
        wo = Wand([(W0, V_S), (W0, V_S - .4)])
        g.rect(wo, 0, .4, 6.3, F_H - .2, 0, PUTZ, **P)


def aufbauten(g):
    """Solarmodule, Oberlichter, Lüftungsgeräte; Lage nach dem Luftbild"""
    if lmlib.FLACH:
        return
    y = 11.68
    kip = .16
    for v0, v1 in ((4.4, 31.0), (34.2, 60.6)):
        s, i = N_W + 2.2, 0
        while s < -30.2:                                    # Ost-West-Aufstellung: je zwei Reihen als flaches Satteldach
            a, b = s, s + 1.62
            ya, yb = (y + .16, y + .16 + kip) if i % 2 == 0 else (y + .16 + kip, y + .16)
            ka = math.copysign(kip, yb - ya)
            vieleck(g, 'ShPV', [(a, ya, v0), (b, yb, v0), (b, yb, v1), (a, ya, v1)], (-ka, 1.62, 0), 30.0, age=.2, ash=0)
            if not lmlib.GROB:
                for v, n in ((v0, -1), (v1, 1)):
                    vieleck(g, 'ShStahl', [(a, y, v), (b, y, v), (b, yb, v), (a, ya, v)], (0, 0, n), 30.0, **N0)
                if i % 2 == 0:
                    vieleck(g, 'ShStahl', [(a, y, v0), (a, y, v1), (a, ya, v1), (a, ya, v0)], (-1, 0, 0), 30.0, **N0)
            s += 1.70 if i % 2 == 0 else 1.78
            i += 1
    z = random.Random(5)
    for j in range(9):
        v = 5.4 + 6.35 * j
        for s in (-28.0, -25.8, -23.6):
            quader(g, 'ShLichtkuppel', s, s + 1.0, v, v + 1.0, y, y + .42, weite=9.0)
        for s in (-29.0, -26.7, -24.4, -22.1):
            if z.random() < .85 and not lmlib.GROB:
                vieleck(g, 'ShPV', [(s, y + .2, v + 2.4), (s + 2.0, y + .2, v + 2.4), (s + 2.0, y + .42, v + 4.0), (s, y + .42, v + 4.0)], (0, 1.6, -.22), 9.0, age=.2, ash=0)
    y = 6.42
    for a, b, v0, v1, h in ((-17.4, -14.7, 43.6, 46.2, 2.1), (-5.2, -2.7, 55.8, 61.0, 2.9), (-17.4, -15.9, 9.0, 11.2, 2.6), (-17.4, -16.2, 14.0, 16.4, 2.5)):
        quader(g, 'ShBlechG', a, b, v0, v1, y, y + h, weite=9.0)
        if not lmlib.GROB:
            for w in waende_um(a, b, v0, v1):
                n = int((h - .5) / .12)
                if w.L > 1.4:
                    for i in range(n):
                        g.box(w, .25, w.L - .25, y + .3 + i * .12, y + .36 + i * .12, 0, .03, 'ShStahl', faces='ftb', **N0)
    if not lmlib.GROB:
        for s, v in ((-13.0, 24.5), (-9.0, 24.5), (-12.0, 32.0), (-8.0, 48.0), (-13.5, 52.0), (-7.0, 12.0), (-11.0, 7.0)):
            quader(g, 'ShLichtkuppel', s, s + 1.1, v, v + 1.1, y, y + .40, weite=9.0)
        for s, v in ((-3.6, 20.0), (-6.4, 38.0), (-14.2, 36.5)):
            g.lathe('ShStahl', (s, v), [(.11, y), (.11, y + .55), (.20, y + .57), (.20, y + .66)], 10)


def leuchtschrift(g):
    if lmlib.GROB:
        return
    n = Wand([(W0, V_N), (N_W, V_N)])
    m = W0 + (43.27 + 56.69) / 2                            # Mitte der Schrift, von der alten Halle aus gemessen
    # weißer Umriss, davor der blaue Leuchtkörper
    schrift(g, n, m, 9.19, 1.28, 'SCHWIMMHALLE', .10, 'ShBlauR', dick=.245, spat=.184)
    schrift(g, n, m, 9.25, 1.16, 'SCHWIMMHALLE', .14, 'ShBlau', dick=.205, spat=.267)


def halle(g):
    """Schwimmhalle hinter dem Fensterband: Becken in Nord-Süd-Richtung, östlich die Tribüne mit gelben Sitzen, darunter Nebenräume"""
    if lmlib.FLACH:
        return
    x0, x1, z0, z1 = N_W + .3, -31.6, V_N + .3, V_S - .3
    y, yd = BODEN, 9.6
    bx = (-55.6, -35.6)
    bz = (7.2, 57.2)
    for q in ((x0, x1, z0, bz[0] - .55), (x0, x1, bz[1] + .55, z1), (x0, bx[0] - .55, bz[0] - .55, bz[1] + .55), (bx[1] + .55, x1, bz[0] - .55, bz[1] + .55)):
        boden_(g, 'ShIBoden', *q, y, 3.2)
    becken(g, *bx, *bz, y, 8, 'z')
    innenwand(g, x0, x1 + 9.0, z0, z1, 4.95, yd, 'ShIWand', 'SWN')
    innenwand(g, x0, x1, z0, z1, y, 4.95, 'ShIFliese', 'S')
    decke(g, 'ShIDecke', x0, x1 + 9.0, z0, z1, yd, 3.2)
    wo = Wand([(x1, z1), (x1, z0)])
    g.rect(wo, 0, wo.L, y, 3.0, 0, 'ShIFliese', **N0)
    if not lmlib.GROB:
        sitzreihen(g, z0 + .3, z1 - .3, x1, 2.6, 9, .85, .42, 'ShSitzG', 'z', 1)
        for v in np.arange(7.0, 61.0, 5.4):                 # Stahlbetonbinder
            balken(g, (x0, yd, v), (x1 + 9.0, yd, v), .42, 1.15, 'ShIBeton')
        for v in np.arange(9.7, 58.0, 5.4):
            for s in (-55.0, -49.5, -44.0, -38.5, -33.0):
                flaeche(g, 'ShLicht', s, s + 2.4, v - .10, v + .10, yd - .06, False, 9.0)
                lampe(s + 1.2, yd - .6, v, 120)
        # Wimpelleine über dem Becken und Uhr an der Stirnwand
        g.grp = 'nah'
        for v in (12.2, 52.2):
            stange(g, (bx[0] - .4, y + 1.9, v), (bx[1] + .4, y + 1.9, v), .008, 'ShStahl', 4)
            for i in range(38):
                s = bx[0] + .3 + i * .52
                vieleck(g, 'ShLeineR' if i % 2 else 'ShLeineW', [(s, y + 1.9, v), (s + .26, y + 1.9, v), (s + .13, y + 1.62, v)], (0, 0, -1), 9.0, **N0)
        g.grp = 'main'
    # Nebenräume unter der Tribüne und Zwischenbau: Umkleiden, Flur an der Straße
    a, b, c = x1 + .02, W0 - .2, V_N + 7.4
    boden_(g, 'ShIBoden', a, b, V_N + .3, c, y, 3.2)
    decke(g, 'ShIDecke', a, b, V_N + .3, c, FO + .05, 3.2)
    innenwand(g, a, b, V_N + .3, c, y, FO + .05, 'ShIWand', 'SWO', 3.2)
    if lmlib.GROB:
        return
    lichtleisten(g, a, b, V_N + 1.0, c - .4, FO + .05, 'x', 1.6, .08, 3.0, 2.0)
    for s in np.arange(a + 2.2, b, 5.6):
        lampe(s, FO - .5, V_N + 3.8, 26 if s < N_O else 60)
    r = random.Random(11)
    for s in np.arange(a + 2.5, b - 2, 4.4):                # Türen, Bänke und Schrankreihen an der Rückwand
        w_ = Wand([(s + 1.6, c - .02), (s, c - .02)])
        g.box(w_, 0, 1.0, y, y + 2.12, 0, .04, 'ShIHolz' if r.random() < .5 else 'ShIDunkel', faces='flrt', **N0)
        quader(g, 'ShIHolz', s + 1.9, s + 3.9, c - .55, c - .10, y + .40, y + .46, weite=9.0)
        quader(g, 'ShIWand', s + 2.0, s + 2.1, c - .5, c - .15, y, y + .40, weite=9.0)
        quader(g, 'ShIWand', s + 3.7, s + 3.8, c - .5, c - .15, y, y + .40, weite=9.0)


def strahler():
    if not LAMPEN:
        bau()
    return lampen_ort(LAMPEN, MITTE)


def bau():
    LAMPEN.clear()
    g = Geo()
    g.grp = 'main'
    huelle(g)
    aufbauten(g)
    leuchtschrift(g)
    halle(g)
    g.kol(eck(N_W, N_O, V_N, V_S), TIEF, 11.7)
    g.kol(eck(N_O, W0, V_N, V_S), TIEF, 6.5)
    return an_ort(g, MITTE)
