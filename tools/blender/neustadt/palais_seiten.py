"""Japanisches Palais, Seitenflügel nach Südosten und Nordwesten: Fassaden mit Balkonrisalit, Dächer, Hofwände mit Hermen und Terrasse, Hofboden."""
from palaislib import *

INFO = info("palais_seiten.glb", "Japanisches Palais, beide Seitenflügel mit Hofwänden, Terrassen und Hof. Rücksprung der Hofobergeschosse aus Foto und Grundriss geschlossen.")
ALT = {1: .40, -1: .46}
HOF = .36


def und(sg, P):
    """Punktliste der Südostseite; für die Nordwestseite gespiegelt und umgekehrt, damit die Laufrichtung stimmt"""
    return P if sg > 0 else [(-x, z) for x, z in P[::-1]]


def risalit(g, sg):
    al = ALT[sg]
    P = und(sg, [(RA, RVR), (PA, RVR), (PA, RVL), (RA, RVL)])
    n, t = .72, .10
    R = ring(P, (1, 2), n, t)
    w = Wand([P[1], P[2]])
    c = w.L / 2
    ax = [c + q * 4.09 for q in (-1, 0, 1)]
    eckwand(g, R[0:6], al)
    eckwand(g, R[6:12], al)
    gurt(g, R, al)
    gebaelk(g, R, al)
    a, b = n, w.L - n
    sockelzone(g, w, a, b, ax, al, br=1.70)
    erdgeschoss(g, w, a, b, ax, al, 'arch', 1.70, 5.66, 2.20)
    S, x = [], a
    for s in ax:
        o1 = bogenfenster(g, w, s, 1.70, 7.42, 10.69, d=-.07, frame=[(.33, 0), (.33, .10), (.26, .14), (.20, .08), (.05, .08), (0, .05)], alt=al)
        o2 = fenster_(g, w, s, 1.72, 13.56, 14.73, 'seg', .23, d=-.07, rows=3, kaempfer=None, alt=al)
        S += [(x, s - 1.53, 0.0), (s - 1.53, s + 1.53, -.07, [o1, o2])]
        x = s + 1.53
        g.box(w, s - 1.13, s + 1.13, 13.28, 13.54, -.07, .05, age=al + .1, ash=0)
        g.box(w, s - .80, s + .80, 12.78, 13.12, -.07, -.035, faces='flrt', age=al, ash=0)
        schweifhaube(g, w, s, 12.02, 3.08, -.07, al + .1)
        x_, z_ = w.xz(s, -.07)
        g.fig('jp_muschel', x_, 11.42, z_, w.yaw(s), 1.0)
    S.append((x, b, 0.0))
    streifen(g, w, S, GU, AR if lmlib.FLACH else FO, age=al, ash=1)
    g.box(w, a, b, FO, AR, -.07, 0, faces='fb', age=al, ash=1)
    balkon(g, w, c, al + .1)
    sg_ = 1 if sg > 0 else -1
    for q in (.16, w.L - .16):
        pass


def balkon(g, w, c, al):
    """Balkon auf vier Paaren von Volutenkonsolen mit Köpfen, durchbrochene Ovalbrüstung zwischen gekuppelten Pfosten"""
    h, t = 6.95, 1.30
    Q = [(c - h, 0), (c - h, t), (c + h, t), (c + h, 0)]
    g.sweep('Stone', Q, [(-t + .02, 7.08), (-.24, 7.08), (-.22, 7.12), (-.10, 7.16), (-.08, 7.24), (.02, 7.28), (.04, 7.36), (.0, 7.40)], w=w, smooth=False, age=al + .12, ash=0)
    g.box(w, c - h, c + h, 7.39, 7.41, 0, t, faces='t', age=al + .2, ash=0)
    for q in (-6.28, -2.10, 2.10, 6.28):
        g.sweep('Stone', [(c + q - .62, 0), (c + q - .62, 1.02), (c + q + .62, 1.02), (c + q + .62, 0)], [(-.2, 6.50), (0, 6.50), (0, 6.94), (.05, 6.98), (.08, 7.08)], w=w, age=al, ash=0)
        for e in (-.31, .31):
            s = c + q + e
            g.sweep('Stone', [(s - .19, 0), (s + .19, 0)], [(0, 4.98), (.16, 5.02), (.26, 5.14), (.24, 5.36), (.20, 5.62), (.34, 5.86), (.62, 6.02), (.86, 6.18), (.92, 6.34), (.92, 6.50), (0, 6.50)], w=w, caps=True, age=al + .04, ash=0)
            for q2 in (-1, 1):                                      # Schnecke an den Seiten der Konsole
                if not lmlib.GROB:
                    x, z = w.xz(s + q2 * .19, 0)
                    v = Wand([w.xz(s + .19, 1.2), w.xz(s + .19, 0)]) if q2 > 0 else Wand([w.xz(s - .19, 0), w.xz(s - .19, 1.2)])
                    m = 1.2 - .70 if q2 > 0 else .70
                    g.scheibe(v, m, 6.26, [(.20, 0), (.18, .035), (.10, .02), (.07, .05), (0, .06)], 10, age=al + .05, ash=0)
            x, z = w.xz(s, .84)
            g.fig('jp_kopf', x, 5.92, z, w.yaw(s), .56)
            x, z = w.xz(s, .20)
            g.fig('jp_blatt', x, 4.86, z, w.yaw(s), .42)
    y, hb = 7.40, .92
    pf = [-6.70, -5.98, -2.46, -1.74, 1.74, 2.46, 5.98, 6.70]
    for p in pf:
        postament(g, w, c + p, .46, y, hb + .04, d=t - .18, dep=.34, alt=al + .15)
    for a, b in ((-5.75, -2.69), (-1.51, 1.51), (2.69, 5.75)):
        ovalbalustrade(g, w, c + a, c + b, y, hb, d=t - .18, alt=al + .1, step=.33)
    for a, b in ((-6.47, -6.21), (-2.23, -1.97), (1.97, 2.23), (6.21, 6.47)):
        g.box(w, c + a, c + b, y, y + hb, t - .26, t - .12, faces='ft', age=al + .15, ash=0)
    vl = Wand([w.xz(c - h + .18, 0), w.xz(c - h + .18, t - .35)])
    vr = Wand([w.xz(c + h - .18, t - .35), w.xz(c + h - .18, 0)])
    for v in (vl, vr):
        ovalbalustrade(g, v, 0, v.L, y, hb, alt=al + .1, step=.33)


def ruecklagen(g, sg):
    al = ALT[sg]
    for P in (und(sg, [(RA, PSH), (RA, RVR)]), und(sg, [(RA, RVL), (RA, PNH)])):
        w = Wand(P)
        ax = [w.L / 2 + q * 2.75 for q in (-1, 0, 1)]
        sockelzone(g, w, 0, w.L, ax, al, br=1.42)
        erdgeschoss(g, w, 0, w.L, ax, al, 'rect', 1.42, 5.14, 2.20)
        og_ruecklage(g, w, 0, w.L, ax, al, 'rect', 1.42, y1=(11.45, 15.0), y0=(7.75, 13.62), haube_=False)
        for s in ax:                                              # schmale Leiste über den Fenstern des ersten Geschosses
            g.box(w, s - .95, s + .95, 11.98, 12.12, 0, .12, age=al + .15, ash=0)
        gurt(g, P, al)
        gebaelk(g, P, al)
    fallrohr(g, Wand(und(sg, [(RA, PSH), (RA, RVR)])), .2 if sg < 0 else 8.6, y0=-.6)
    fallrohr(g, Wand(und(sg, [(RA, RVL), (RA, PNH)])), 8.5 if sg < 0 else .2)


def dach(g, sg):
    satteldach(g, sg * (PA + .1), PNH - 4.5, sg * (HO - .65), PSH + 4.5, sg * 30.3, laengs='b')
    T = Wand(und(sg, [(PA + .1, PSH), (PA + .1, PNH)]))
    for b in (14.4, 5.6, -.6, -9.2):
        s = PSH - b if sg > 0 else b - PNH
        schleppgaube(g, T, s, 18.95, 19.70, 1.0, 2.3, 2.5)
    for b in (15.2, 6.7, -1.1, -10.4):
        schornstein(g, sg * 30.3, b, ab=.70)


def hofseite(g, sg):
    """Hofwand: Erdgeschoss mit Hermen und Balkon vorn, Obergeschosse drei Meter dahinter auf der Hauptmauer"""
    P = [(-HE, HS), (-HE, HN)] if sg < 0 else [(HE, HN), (HE, HS)]
    w = Wand(P)
    c = w.L / 2 + (.06 if sg < 0 else -.06)
    ax = [c + 3.90 * i for i in range(-3, 4)]
    he = [c + 3.90 * (i + .5) for i in range(-3, 3)]
    von, bis = (.62, w.L) if sg < 0 else (0, w.L - .62)
    hermenwand(g, w, 0, w.L, ax, [2.10] * 7, he, HOF, von=von, bis=bis, start=0 if sg < 0 else 3)
    a, b = (HO, HE - .1)
    g.poly('Platten', [(sg * a, HB[1] + .015, HS), (sg * a, HB[1] + .015, HN), (sg * b, HB[1] + .015, HN), (sg * b, HB[1] + .015, HS)], n=(0, 1, 0), age=.6, ash=1)
    Q = [(-HO, HS), (-HO, HN)] if sg < 0 else [(HO, HN), (HO, HS)]
    v = Wand(Q)
    hof_og(g, v, 0, v.L, ax, HOF, 1.72, blind=(ax[0], ax[-1]))
    hofgesims(g, Q, HOF)
    fallrohr(g, v, .16)
    fallrohr(g, v, v.L - .16)


def brunnen(g):
    """Brunnentrog vor der Nordwestwand mit Drachenkopf als Speier"""
    x, z = -HE + 1.25, -.95
    P = [(x - .62, z - 1.35), (x - .62, z + 1.35), (x - .30, z + 1.68), (x + .36, z + 1.68), (x + .70, z + 1.35), (x + .70, z - 1.35), (x + .36, z - 1.68), (x - .30, z - 1.68)]
    P = P if flaeche2(P) < 0 else P[::-1]
    P = P if True else P
    w = Wand([P[0], P[1]])
    m = np.mean(P, 0)
    if (np.array(w.xz(w.L / 2, 1)) - m) @ (np.array(w.xz(w.L / 2, 0)) - m) < (np.linalg.norm(np.array(w.xz(w.L / 2, 0)) - m)) ** 2:
        P = P[::-1]
    g.sweep('Stone', P, [(.16, -.3), (.16, -.02), (.08, .02), (.08, .10), (0, .14), (0, .72), (.05, .76), (.10, .84), (.10, .92), (.04, .95), (-.16, .95), (-.16, .70)], closed=True, age=.78, ash=0)
    g.poly('Wasser', [(a, .80, b) for a, b in gehrung(P, -.15)], n=(0, 1, 0), **N0)
    g.fig('jp_drache', -HE + .42, .80, z, -math.pi / 2, 1.0)


def bau():
    g = Geo()
    for sg in (1, -1):
        risalit(g, sg)
        ruecklagen(g, sg)
        dach(g, sg)
        hofseite(g, sg)
    y = -.12
    g.poly('Platten', [(-HE, y, HS), (HE, y, HS), (HE, y, HN), (-HE, y, HN)], n=(0, 1, 0), age=.62, ash=1)
    brunnen(g)
    kollision(g)
    return g


from palais_platz import hof_og, hofgesims


def kollision(g):
    """beide Seitenflügel: Erdgeschoss mit der Terrasse zum Hof, darüber die zurückgesetzten Obergeschosse"""
    for q in (-1, 1):
        A = [(RA, -13.70), (RA, RVL), (36.60, RVL), (36.60, RVR), (RA, RVR), (RA, PSH), (HO, PSH), (HO, HS), (HE, HS), (HE, HN), (HO, HN), (HO, -13.70)]
        g.kol([(q * x, z) for x, z in A], -4.0, HB[1])
        B = [(RA, -13.70), (RA, RVL), (36.60, RVL), (36.60, RVR), (RA, RVR), (RA, PSH), (HO, PSH), (HO, -13.70)]
        g.kol([(q * x, z) for x, z in B], HB[1], 17.8)
        x0, x1 = sorted((q * (HO + 3.0), q * (RA - 3.0)))
        kasten_(g, x0, -13.7, x1, PSH, 17.7, 20.6)
        for z in (-10.85, -6.95, -3.05, .85, 4.75, 8.65):
            x0, x1 = sorted((q * (HE - .60), q * HE))
            kasten_(g, x0, z - .5, x1, z + .5, -.6, HB[0])
    # Balkone der Außenseiten, Hofboden, Brunnentrog
    c = (RVL + RVR) / 2
    kasten_(g, 36.6, c - 6.95, 37.9, c + 6.95, 7.0, 8.4)
    kasten_(g, -37.9, c - 6.95, -36.6, c + 6.95, 7.0, 8.4)
    g.boden([(-HE, HN), (HE, HN), (HE, HS), (-HE, HS)], -.12)
    kasten_(g, -HE + .55, -2.7, -HE + 2.05, .8, -.4, .95)


ANSICHTEN = {
    'suedost': ansicht((62, 1.7, 6), (36, 9, 3), 66, (120, 35)), 'balkon': ansicht((46, 1.6, -4), (37, 8.5, 2.4), 72, (120, 35)), 'nordwest': ansicht((-66, 1.7, 20), (-36, 9, 2), 62, (290, 28)),
    'hof': ansicht((14, 1.6, 6), (-20, 5.5, -2), 66, (90, 50)), 'brunnen': ansicht((-15.6, 1.5, 2.2), (-20.8, 1.3, -1), 56, (90, 50)), 'luft': ansicht((58, 62, 78), (0, 6, 0), 50, (160, 42)),
}
