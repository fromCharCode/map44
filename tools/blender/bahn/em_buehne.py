"""Bühne der 23-m-Drehscheibe im Bahnbetriebswerk Dresden-Altstadt: Vollwandträger, Bohlenbelag, Geländer, Bedienerhaus. x längs der Bühne,
y = 0 Schienenoberkante, Drehpunkt im Ursprung. Aussehen nach Fotos"""
from bahnlib import *

INFO = {'file': 'em_buehne.glb', 'teilhoehe': 99.0, 'zelle': 60.0, 'boden': -1.3, 'ao_weite': 3.0, 'notes': 'Drehscheibenbühne Eisenbahnmuseum'}
R = 11.5
HX0, HX1, HZ0, HZ1 = 5.4, 8.4, 2.15, 4.15          # Bedienerhaus neben der Bühne


def bau():
    g = Geo()
    for q in (1, -1):
        for a, b in ((-.036, .036),):
            klotz(g, 'EmSchiene', -R, R, -.14, 0, q * .7525 + a, q * .7525 + b)
        # Fischbauchträger mit Steifen und Gurten
        P = [(-R + .1, -.24), (R - .1, -.24), (R - .1, -.62), (5.2, -1.12), (-5.2, -1.12), (-R + .1, -.62)]
        from loklib import platte
        platte(g, 'EmGrau', P, 1.12, .03, q)
        for (xa, ya), (xb, yb) in ((P[2], P[3]), (P[3], P[4]), (P[4], P[5])):
            n = (yb - ya, -(xb - xa)) if xb > xa else (-(yb - ya), xb - xa)
            for s, e in ((-1, 0), (1, .03)):
                g.poly('EmGrau', [(xa, ya + e, q * .97), (xb, yb + e, q * .97), (xb, yb + e, q * 1.27), (xa, ya + e, q * 1.27)], n=(0, s, 0), **N0)
        if not lmlib.GROB:
            for x in np.linspace(-R + .5, R - .5, 15):
                yu = -.62 - .5 * min(1, (R - .1 - abs(x)) / 6.2)
                klotz(g, 'EmGrau', x - .02, x + .02, yu, -.24, q * 1.0, q * 1.25)
                g.poly('EmGrau', [(x, -.24, q * 1.14), (x, -.24, q * 2.12), (x, -.40, q * 2.12), (x, max(yu, -.85), q * 1.14)], n=(1, 0, 0), **N0)
                g.poly('EmGrau', [(x - .02, -.24, q * 1.14), (x - .02, -.24, q * 2.12), (x - .02, -.40, q * 2.12), (x - .02, max(yu, -.85), q * 1.14)], n=(-1, 0, 0), **N0)
        klotz(g, 'EmGelaender', -R, R, -.40, -.02, q * 2.10, q * 2.18)
        # Geländer, am Bedienerhaus unterbrochen
        T = [(-R + .25, R - .25)] if q < 0 else [(-R + .25, HX0 - 1.0), (HX1 + .1, R - .25)]
        for a, b in T:
            for y in (.52, 1.02):
                g.tube('EmGelaender', [(a, y, q * 2.14), (b, y, q * 2.14)], .024, 6, **N0)
            n = max(1, round((b - a) / 1.9))
            for i in range(n + 1):
                x = a + (b - a) * i / n
                klotz(g, 'EmGelaender', x - .03, x + .03, -.3, 1.04, q * 2.11, q * 2.17)
            za, zb = sorted((q * 2.05, q * 2.2))
            g.kol([(a, zb), (b, zb), (b, za), (a, za)], -.4, 1.1)
    for x in np.linspace(-R + .7, R - .7, 13):                   # Querträger
        klotz(g, 'EmGrau', x - .06, x + .06, -.6, -.24, -1.1, 1.1)
    # Bohlen, quer verlegt
    for z0, z1 in ((-2.12, -.80), (-.70, .70), (.80, 2.12)):
        flaeche(g, 'EmBohle', -R, R, z0, z1, -.03, True, 3)
        flaeche(g, 'EmBohle', -R, R, z0, z1, -.16, False, 6)
    for x, s in ((-R, -1), (R, 1)):
        w = Wand([(x, -2.12), (x, 2.12)]) if s < 0 else Wand([(x, 2.12), (x, -2.12)])
        g.rect(w, 0, w.L, -.40, -.03, 0, 'EmGrau', **N0)
    g.boden([(-R, -2.12), (R, -2.12), (R, 2.12), (-R, 2.12)], -.02)
    # Laufräder auf dem Schienenkranz
    for q in (1, -1):
        for z in (-1.75, 1.75):
            dreh_x(g, 'EmStahl', [(q * 10.72, 0), (q * 10.72, .33), (q * 10.70, .36), (q * 10.62, .36), (q * 11.0, .33), (q * 11.0, 0)] if False else [(q * 10.74, 0), (q * 10.74, .37), (q * 10.79, .37), (q * 10.79, .33), (q * 11.0, .33), (q * 11.0, 0)], -.74, z, 20)
        klotz(g, 'EmGrau', q * 10.3, q * 11.3, -.72, -.40, -2.1, -1.4)
        klotz(g, 'EmGrau', q * 10.3, q * 11.3, -.72, -.40, 1.4, 2.1)
    haus(g)
    # Drehscheibensignal: Laterne mit waagerechtem Strich
    for x, s in ((-R + .45, -1), (R - .45, 1)):
        g.tube('EmStahl', [(x, 0, -1.98), (x, 2.5, -1.98)], .04, 8, **N0)
        klotz(g, 'EmStahl', x - .16, x + .16, 2.5, 3.0, -2.25, -1.71)
        klotz(g, 'EmSignal', x - .17, x + .17, 2.55, 2.95, -2.20, -1.76)
        klotz(g, 'EmStahl', x - .175, x + .175, 2.70, 2.80, -2.16, -1.80)
    return aussen(g)         # dreht sich im Freien


def haus(g):
    x0, x1, z0, z1 = HX0, HX1, HZ0, HZ1
    fl = -.02
    klotz(g, 'EmGrau', x0 - 1.0, x1 + .1, -.35, -.10, z0 - .02, z1 + .1)
    flaeche(g, 'EmBohle', x0 - 1.0, x1 + .1, z0 - .04, z1 + .1, fl, True, 3)
    g.boden([(x0 - 1.0, z0 - .1), (x1 + .1, z0 - .1), (x1 + .1, z1 + .1), (x0 - 1.0, z1 + .1)], fl)
    for x in (x0 + .2, x1 - .2):
        g.tube('EmGrau', [(x, -.9, 1.15), (x, -.2, z1)], .05, 6, **N0)
    yv, yh = 2.55, 2.30                                          # Pultdach fällt zur Bühne hin ab
    tuer = Op(.75, .85, 0, 2.05)                                 # an der Bühnenseite
    seiten = [(Wand([(x0, z1), (x1, z1)]), [Op(.55, .8, .95, 1.95), Op(1.5, .8, .95, 1.95), Op(2.45, .8, .95, 1.95)]),
        (Wand([(x1, z0), (x0, z0)]), [Op(.65, .8, .95, 1.95), Op(1.6, .7, .95, 1.95), Op(2.5, .85, fl, 2.05)]),
        (Wand([(x0, z0), (x0, z1)]), [Op(.55, .75, .95, 1.95), Op(1.42, .75, .95, 1.95)]),
        (Wand([(x1, z1), (x1, z0)]), [Op(.55, .75, .95, 1.95), Op(1.42, .75, .95, 1.95)])]
    for n, (w, ops) in enumerate(seiten):
        for k in (1, -1):
            v = w if k > 0 else Wand([w.xz(w.L, -.06), w.xz(0, -.06)])
            sp = [o if k > 0 else Op(w.L - o.c, o.w, o.y0, o.top) for o in ops]
            m = 'EmBretter' if k > 0 else 'EmInnen'
            g.panel(v, 0, w.L, fl, 2.28, sp, mat=m, **N0)
            if k > 0:
                for o in ops:
                    if o.y0 > .5:
                        g.fenster(v, o, .03, glas='EmGlas', cols=2, rows=2, mat='EmRahmen', holz='EmRahmen', age=0, frame=[(.05, 0), (.05, .02), (0, .02), (0, 0)])
        for s in (0, w.L):
            g.box(w, max(-.03, s - .06), min(w.L + .03, s + .06), fl, 2.3, 0, .03, 'EmRahmen', **N0)
        g.box(w, 0, w.L, .86, .93, 0, .03, 'EmRahmen', **N0)
        g.box(w, 0, w.L, 2.02, 2.10, 0, .03, 'EmRahmen', **N0)
    o = [(x0 - .25, yh, z0 - .3), (x1 + .25, yh, z0 - .3), (x1 + .25, yv, z1 + .3), (x0 - .25, yv, z1 + .3)]
    g.poly('EmPappe', [(x, y + .09, z) for x, y, z in o], n=(0, 1, -.1), **N0)
    g.poly('EmBretter', o, n=(0, -1, .1), **N0)
    for i in range(4):
        a, b = np.array(o[i]), np.array(o[(i + 1) % 4])
        m = (a + b) / 2 - np.mean(o, 0)
        g.poly('EmRahmen', [tuple(a), tuple(b), tuple(b + [0, .09, 0]), tuple(a + [0, .09, 0])], n=(m[0], 0, m[2]), **N0)
    # Kollision der Wände mit freier Tür (s 2,075 bis 2,925 von rechts, also x von x1-2,925 bis x1-2,075)
    ta, tb = x1 - 2.925, x1 - 2.075
    for a, b, c, d in ((x0, x1, z1 - .06, z1), (x0, x0 + .06, z0, z1), (x1 - .06, x1, z0, z1), (x0, ta, z0, z0 + .06), (tb, x1, z0, z0 + .06)):
        g.kol([(a, d), (b, d), (b, c), (a, c)], fl, 2.3)
    if lmlib.GROB:
        return
    # Fahrschalter und Bremskurbel am Fenster, Hocker, Ofen
    klotz(g, 'EmBlech', x1 - 1.0, x1 - .6, fl, .95, z1 - .75, z1 - .35)
    g.lathe('EmStahl', (x1 - .8, z1 - .55), [(.17, .95), (.17, 1.0), (.05, 1.04), (0, 1.05)], 16, **N0)
    g.tube('LokMessing', [(x1 - .8, 1.03, z1 - .55), (x1 - .95, 1.06, z1 - .70), (x1 - .95, 1.16, z1 - .70)], .016, 6, **N0)
    g.tube('EmStahl', [(x1 - .45, fl, z1 - .5), (x1 - .45, 1.0, z1 - .5)], .04, 8, **N0)
    k = [(x1 - .45 + .16 * math.cos(t), 1.0, z1 - .5 + .16 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 13)]
    g.tube('EmRot', k, .015, 5, **N0)
    klotz(g, 'EmBohle', x0 + .35, x0 + .75, .42, .47, z1 - .6, z1 - .2)
    klotz(g, 'EmStahl', x0 + .40, x0 + .70, fl, .42, z1 - .55, z1 - .25)
    g.kol([(x1 - 1.0, z1 - .35), (x1 - .6, z1 - .35), (x1 - .6, z1 - .75), (x1 - 1.0, z1 - .75)], fl, 1.0)
