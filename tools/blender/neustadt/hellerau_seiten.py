"""Festspielhaus Hellerau, Längsseiten: Ost- und Westfront der Seitenflügel mit Treppenhausfenstern, Seitentüren und den beiden flachen Anbauten."""
from helleraulib import *

INFO = info('hellerau_seiten.glb', 'Längsseiten des Festspielhauses Hellerau mit den flachen Anbauten')
AX, AS, AN = 31.42, 1.46, -5.30                             # Anbau: Außenwand, Süd- und Nordwand
OG = [(5.25, 6.55), (2.40, 3.66), (-1.21, .03), (-4.07, -2.85), (-7.70, -6.44), (-10.55, -9.32)]     # Obergeschoss des Mittelfelds in z


def steintuer(g, w, m, br, y0, y1, breit, aus, zwei=False, licht=1, schwelle=.10):
    """Seitentür mit Sandsteingewände und Deckplatte; m = Mitte, br = lichte Breite, y0..y1 = Öffnung, breit = äußere Breite"""
    o = Op(m, br, y0, y1, 'rect')
    k = dict(age=.36, ash=0)
    h = y1 + .30
    if lmlib.FLACH:
        g.rect(w, m - breit / 2, m + breit / 2, y0, h, aus + .05, SAND, **k)
        g.rect(w, o.a, o.b, y0, y1, aus + .10, HOLZ, **N0)
        return
    d = aus + .025
    for a, b in ((m - breit / 2, o.a), (o.b, m + breit / 2)):
        g.box(w, a, b, y0 - .25, y1, aus, d, SAND, faces='flr', c=.006, **k)
    g.box(w, m - breit / 2, m + breit / 2, y1, h, aus, d, SAND, faces='flrb', c=.006, **k)
    g.sweep(SAND, [(m - breit / 2 - .10, aus), (m + breit / 2 + .10, aus)], [(.0, h), (.10, h + .01), (.14, h + .03), (.14, h + .075), (.0, h + .10)], w=w, caps=True, smooth=False, age=.62, ash=0)
    t = aus - .24
    g.sweep(SAND, o.contour(1e9), [(0, .025), (0, -.24)], w=w, plane='v', base=aus, smooth=False, **k)
    g.box(w, o.a, o.b, y0 - schwelle, y0, t - .05, aus + .04, SAND, faces='ft', age=.5, ash=0)
    K = N0
    g.sweep(HOLZ, o.contour(1e9), [(0, .07), (-.075, .07), (-.075, 0)], w=w, plane='v', base=t, smooth=False, **K)
    fl = [(o.a + .07, m), (m, o.b - .07)] if zwei else [(o.a + .07, o.b - .07)]
    r0, g.raum = g.raum, HAUS
    for a, b in fl:
        g.rect(w, a + .10, b - .10, y0 + .26, y1 - .19, t + .02, 'GlasHaus', age=0, ash=0)
        for u, v, y, z in ((a, a + .11, y0, y1 - .07), (b - .11, b, y0, y1 - .07), (a + .11, b - .11, y0, y0 + .27), (a + .11, b - .11, y1 - .20, y1 - .07)):
            g.box(w, u, v, y, z, t, t + .05, HOLZ, faces='flrtb', **K)
    g.raum = r0
    if not lmlib.GROB:
        s = m - .06 if zwei else o.a + .13
        x, z = w.xz(s, t + .10)
        g.tube('EisenHell', [(x, y0 + 1.05, z), (w.xz(s + .13, t + .10)[0], y0 + 1.05, w.xz(s + .13, t + .10)[1])], .011, 5, **N0)
        g.box(w, s - .025, s + .025, y0 + .93, y0 + 1.15, t + .05, t + .062, 'EisenHell', faces='flrtb', **N0)


def stufen(g, q, zm, y, unten, n, x0, br, tritt=.30):
    """Stufen vor einer Seitentür, an drei Seiten abgetreppt; y = Höhe des Podests, unten = Gelände"""
    if lmlib.FLACH:                                          # ein glatter Block, einzelne Stufen wären zu klein für die Weitstufe
        a, b = x0 + 1.05 + tritt * n * .5, br / 2 + tritt * n * .5
        o = [(q * x0, zm + b), (q * a, zm + b), (q * a, zm - b), (q * x0, zm - b)]
        g.sweep(SAND, o if q > 0 else o[::-1], [(0, unten - .6), (0, y)], smooth=False, age=.55, ash=0)
        flaeche(g, SAND, [(u, y, v) for u, v in o], 2.5, age=.5, ash=0)
        return
    h = (y - unten) / n
    R = lambda a: [(x0, zm + br / 2 + a), (x0 + 1.05 + a, zm + br / 2 + a), (x0 + 1.05 + a, zm - br / 2 - a), (x0, zm - br / 2 - a)]
    for i in range(n):
        o, z = R(tritt * i), y - h * i
        P = [(q * a, b) for a, b in (o if q > 0 else o[::-1])]
        g.sweep(SAND, P, [(-.008, z - h - (.5 if i == n - 1 else .02)), (-.008, z - .012), (0, z - .008), (-.004, z)] if not lmlib.GROB else [(0, z - h - .3), (0, z)], smooth=False, age=.55, ash=0)
        a, b = (0, R(0)) if i == 0 else (i, R(tritt * (i - 1)))
        if i == 0:
            flaeche(g, SAND, [(q * p[0], z, p[1]) for p in o], 2.5, age=.5, ash=0)
        else:
            for u, v, s, t in ((b[1], b[2], o[2], o[1]), (b[0], b[1], o[1], o[0]), (b[2], b[3], o[3], o[2])):
                flaeche(g, SAND, [(q * p[0], z, p[1]) for p in (u, v, s, t)], 2.5, age=.5, ash=0)
    p = lambda L: [(q * a, b) for a, b in L]
    g.band(p(R(tritt * n)), unten, p(R(0)), y)
    g.boden(p(R(0)), y)


def laengsseite(g, q):
    """Ost- (q = 1) oder Westfront: Mittelfeld mit Zahnfries zwischen zwei leicht vortretenden Eckfeldern"""
    w = seite(q, WX, -WZ, WZ)
    S = lambda a, b: tuple(sorted((-q * a, -q * b)))
    fe = lambda a, b, y0, y1, art, **k: off(*S(a, b), y0, y1, art, **k)
    D = -RUECK
    # südliches Eckfeld
    eg = [fe(13.45, 14.76, 1.72, 3.78, 'd'), fe(16.73, 18.07, 1.74, 3.80, 'd')]
    eg += [fe(20.11, 20.67, 2.60, 3.41, 's'), fe(21.12, 21.70, 2.60, 3.41, 's')] if q > 0 else [fe(20.10, 21.50, 1.74, 3.80, 'd')]
    putzwand(g, w, *S(RZ_, WZ), DU, 8.0, eg + [fe(13.73, 15.42, 4.40, 7.04, 'b'), fe(19.08, 20.76, 4.40, 7.04, 'b')], alt=.22)
    # Mittelfeld: Treppenhaus, Säle, Fenster hinter dem Anbau
    tuer = [Op(-q * 8.74, 1.02, .88, 3.12, 'rect')]
    treppe = [fe(9.93, 10.82, 6.67, 7.84, 'k'), fe(8.33, 9.20, 6.67, 7.84, 'k'), fe(9.93, 10.82, 4.50, 5.58, 'k'), fe(8.33, 9.20, 4.50, 5.58, 'k'), fe(9.93, 10.82, 2.01, 3.21, 'k')]
    putzwand(g, w, *S(7.4, RZ_), DU, 8.0, treppe, offen=tuer, d=D, alt=.28)
    steintuer(g, w, -q * 8.74, 1.02, .88, 3.12, 1.66, D)
    putzwand(g, w, *S(-RZ_ - .1, 7.4), DU, 8.0, [fe(a, b, 5.20, 7.12, 'd') for a, b in (OG if q > 0 else OG[:4] + [(-7.44, -6.20)] + OG[5:])] + [fe(3.05, 5.95, 2.26, 3.72, 't'), fe(-10.10, -7.20, 2.38, 3.84, 't')], d=D, alt=.26)
    # nördliches Eckfeld
    nz = -RZ_ - .1
    y = 1.05 if q > 0 else 1.28
    putzwand(g, w, *S(-15.5, nz), DU, 8.0, [fe(-14.93, -13.67, 5.20, 7.12, 'd'), fe(-14.95, -13.72, 1.88, 3.80, 'd')], alt=.24)
    putzwand(g, w, *S(-18.30, -15.5), DU, 8.0, [fe(-17.98, -17.13, 4.62, 5.76, 'k')], offen=[Op(q * 17.53, 1.42, y, 3.32, 'rect')], alt=.26)
    steintuer(g, w, q * 17.53, 1.42, y, 3.32, 2.12, 0, True)
    fr = [fe(-22.22, -20.86, 1.58, 3.56, 'd')] if q > 0 else []
    tor = [] if q > 0 else [Op(-21.64, 2.36, 1.12, 3.92, 'rect')]
    putzwand(g, w, *S(-20.2, -18.30), DU, 8.0, [fe(-19.58, -18.64, 4.02, 5.22, 'k'), fe(-19.60, -18.64, 1.30, 2.50, 'k')] if q > 0 else [fe(-19.84, -18.90, 4.22, 5.42, 'k'), fe(-19.82, -18.86, 1.80, 2.84, 'k')], alt=.28)
    putzwand(g, w, *S(-WZ, -20.2), DU, 8.0, fr + [fe(-22.22, -20.90, 5.00, 7.10, 'd') if q > 0 else fe(-22.20, -20.98, 5.18, 7.02, 'd')], offen=tor, alt=.30)
    if tor:
        gate(g, w, tor[0])
    # Absätze zwischen Mittel- und Eckfeldern, Sandsteinkanten
    for z, e in ((RZ_, 1), (nz, -1)):
        a = w.xz(-q * z, D)
        b = w.xz(-q * z, 0)
        i = Flucht(b, a) if (e * q > 0) else Flucht(a, b)
        g.rect(i, 0, i.L, DU, 8.0, 0, SAND, age=.3, ash=0)
        quaderband(g, w, *S(z, z + e * .28), .1, 7.895, 80 + 3 * e + q)
        quaderband(g, w, *S(e * WZ, e * (WZ - .28)), .1, 7.895, 90 + 3 * e + q)
        if not lmlib.GROB:
            s0, s1 = S(z, e * WZ)
            g.sweep(PUTZ, [(s0, 0), (s1, 0)], [(0, 7.90), (.012, 7.902), (.012, 7.98)], w=w, smooth=False, caps=True, age=.2, ash=0)
    zahnschnitt(g, w, *S(nz + .32, RZ_ - .32), D)
    regenrohr(g, w, -q * (RZ_ - .09), .2, d=-.045)
    regenrohr(g, w, -q * (nz + .09), .3 if q > 0 else .8, d=-.045)
    wandleuchte(g, w, -q * 9.72, 2.86)
    wandleuchte(g, w, q * (16.28 if q < 0 else 16.28), 3.12)
    if q < 0:
        keller(g, w, [S(13.6, 14.6) + (-.02, .30), S(16.9, 17.9) + (-.02, .30)])
    else:
        keller(g, w, [S(5.4, 6.27) + (.34, .57), S(3.06, 4.04) + (.34, .57)], d=D)
    stufen(g, q, 8.74, .80, .30, 3, WI, 2.4)
    if q > 0:
        stufen(g, q, -17.53, .97, .35, 4, WX, 2.7)
    else:
        g.box(w, -18.75, -16.4, .7, 1.20, 0, .55, SAND, faces='flrt', age=.5, ash=0)


def gate(g, w, o):
    """weißes zweiflügeliges Holztor am Nordende der Westseite"""
    g.box(w, o.a - .12, o.b + .12, o.y1 + .06, o.y1 + .11, 0, .08, 'Zink', faces='flrtb', **N0)
    if lmlib.FLACH:
        g.rect(w, o.a, o.b, o.y0, o.y1, .06, HOLZ, **N0)
        return
    g.sweep(HOLZ, o.contour(1e9), [(.10, 0), (.10, .035), (0, .035), (0, -.08), (-.07, -.08), (-.07, -.12)], w=w, plane='v', smooth=False, caps=True, **N0)
    g.rect(w, o.a, o.b, o.y0, o.y1, -.12, HOLZ, **N0)
    c = o.c
    for a, b in ((o.a + .07, c), (c, o.b - .07)):
        for u, v, y, z in ((a, a + .14, o.y0, o.y1), (b - .14, b, o.y0, o.y1), (a + .14, b - .14, o.y0, o.y0 + .26), (a + .14, b - .14, o.y1 - .30, o.y1 - .07)):
            g.box(w, u, v, y, z, -.12, -.09, HOLZ, faces='flrtb', **N0)
        if not lmlib.GROB:
            g.box(w, a + .12, b - .12, o.y1 - .34, o.y1 - .315, -.09, -.06, 'Eisen', **N0)
    if not lmlib.GROB:
        g.box(w, c + .05, c + .10, o.y0 + .98, o.y0 + 1.22, -.09, -.078, 'EisenHell', **N0)
        g.box(w, c + .06, c + .20, o.y0 + 1.09, o.y0 + 1.11, -.05, -.03, 'EisenHell', **N0)
    g.box(w, o.a - .1, o.b + .1, o.y0 - .3, o.y0, -.1, .05, SAND, faces='ft', age=.6, ash=0)


def anbau(g, q):
    """flacher Anbau in der Mitte der Längsseite mit gegliedertem Gesims und Blechwalmdach"""
    x0 = WI
    wo = seite(q, AX, AN, AS)
    s = Flucht((x0, AS), (AX, AS), x0) if q > 0 else Flucht((-AX, AS), (-x0, AS), -AX)      # Südwand
    n = Flucht((AX, AN), (x0, AN), -AX) if q > 0 else Flucht((-x0, AN), (-AX, AN), x0)      # Nordwand
    V = lambda a, b: tuple(sorted((q * a, q * b)))
    O = 4.42
    k = dict(alt=.28)
    putzwand(g, s, s.s0, s.s0 + s.L, DU, O, [off(*V(26.90, 29.25), 2.26, 3.74, 't'), off(*V(30.08, 30.68), 2.13, 2.92, 'e')], **k)
    putzwand(g, n, n.s0, n.s0 + n.L, DU, O, [off(*((-29.20, -26.85) if q > 0 else (26.85, 29.20)), 2.40, 3.86, 't')], **k)
    if q > 0:
        t = Op(1.87, .96, .42, 2.62, 'rect')
        putzwand(g, wo, -AS, -AN, DU, O, (), offen=[t], **k)
        steintuer(g, wo, 1.87, .96, .42, 2.62, 1.30, 0)
        wandleuchte(g, wo, .92, 2.42)
        wandleuchte(g, wo, 2.82, 2.42)
    else:
        putzwand(g, wo, AN, AS, DU, O, (), **k)
    P = [(x0, AS), (AX, AS), (AX, AN), (x0, AN)] if q > 0 else [(-x0, AN), (-AX, AN), (-AX, AS), (-x0, AS)]
    g.sweep('SteinHell', P, [(0, 4.40), (.025, 4.405), (.025, 4.50), (.05, 4.51), (.05, 4.605), (.08, 4.62), (.10, 4.66), (.10, 4.72), (.0, 4.74)] if not lmlib.GROB else [(0, 4.40), (.10, 4.72)], smooth=False, age=.3, ash=0)
    if not lmlib.GROB:
        rinne(g, [(a + np.sign(a) * (.16 if abs(a) > x0 else 0), b + (.16 if b == AS else -.16)) for a, b in P], 4.83, r=.062)
    u, m, y0, y1 = .20, (AS + AN) / 2, 4.84, 5.28
    h = (AS - AN) / 2 + u
    A, B, C, D = (q * x0, y0, AS + u), (q * (AX + u), y0, AS + u), (q * (AX + u), y0, AN - u), (q * x0, y0, AN - u)
    E, F = (q * x0, y1, m), (q * (AX + u - h), y1, m)
    for Q in ((A, B, F, E), (C, D, E, F), (B, C, F, F)):
        flaeche(g, 'RoofMetal', Q, 3, age=.3, ash=0)
    if not lmlib.GROB:
        for a, b in ((B, F), (C, F), (E, F)):
            g.tube('RoofMetal', [a, b], .025, 5, age=.4, ash=0)
        R = [(q * x0, AS + u), (q * (AX + u), AS + u), (q * (AX + u), AN - u), (q * x0, AN - u)]
        g.sweep('RoofMetal', R if q > 0 else R[::-1], [(-.24, y0 - .115), (-.05, y0 - .10), (0, y0 - .05), (0, y0)], smooth=False, age=.4, ash=0)
        x, z = s.xz(q * 29.72, 0)
        ro = s
        S0 = q * 29.72
        g.tube('Zink', [ro.p3(S0, .24, 4.78), ro.p3(S0, .10, 4.45), ro.p3(S0, .10, .5)], .045, 7, **N0)
        for y in (1.6, 3.2):
            xx, zz = ro.xz(S0, .10)
            g.lathe('Zink', (xx, zz), [(.045, y), (.06, y + .006), (.06, y + .05), (.045, y + .056)], 7, **N0)
    r = [(q * x0, AS), (q * AX, AS), (q * AX, AN), (q * x0, AN)]
    g.kol(r, DU, 4.85)
    if q > 0 and not lmlib.GROB:
        keller(g, s, [(27.0, 28.0, .34, .55)])


def bau():
    g = Geo()
    for q in (-1, 1):
        laengsseite(g, q)
        anbau(g, q)
    return g


ANSICHTEN = {'ost': ansicht((46.8, 1.6, 22.8), (27, 5, 6), 50), 'west': ansicht((-37.3, 2.8, -28), (-27, 5, -14), 50), 'ostweit': ansicht((66, 2.5, 0), (27, 6, 0), 50)}
