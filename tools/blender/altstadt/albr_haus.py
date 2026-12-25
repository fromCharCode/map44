"""Schloss Albrechtsberg, Hauptbau: Elbseite mit Polygonerker, Ädikulen und Klappläden, Nordseite mit ionischem Portikus, Hauptgesims,
Attika mit Vasen und Statuen, Blechdach. Maße siehe albrlib.py; Türme und Eckbauten stehen in albr_tuerme.py.
"""
import math
import numpy as np
import lmlib
from lmlib import *
from stadtlib import *
from johanneum import volutenkonsole
from albrlib import *
from albrlib import _an_ as _an

INFO = {"file": "albr_haus.glb", "x": OX, "z": OZ, "y": OY, "yaw": -GRAD, "teilhoehe": 24.0, "zelle": 24.0, "boden": -.8,
        "notes": "Schloss Albrechtsberg, Hauptbau: Grundriss LoD2, Höhen aus Fotoausgleich und Befliegung."}
ANSICHTEN = {
    'elbe': _an((0, -4, 90), (0, 11, 0), 30), 'foto38': _an((-27.4, 1.5, 27.4), (-8, 9.6, 10), 72, (215, 38)), 'foto85': _an((.3, -8, 50), (0, 13, 10.5), 30), 'erker': _an((-6, 4.5, 26), (0, 8.5, 14), 50, (215, 42)),
    'nord': _an((3, -1, -75), (0, 9.5, -9), 30, (30, 38)), 'portikus': _an((8, .8, -27), (0, 8.5, -9.5), 58, (30, 40)), 'nordost': _an((32, 14, -40), (2, 9, -9), 52, (40, 40)),
    'luft': _an((-30, 48, 40), (0, 14, 0), 46, (200, 45)), 'attika': _an((-11, 23, 24), (-14, 19.6, 9.8), 50, (200, 40)), 'giebel': _an((0, 13, -22), (0, 15, -10), 50, (20, 45)), 'fuss': _an((-20, 1.6, 21), (-13, 2.4, 9.8), 60, (215, 40)),
}

SUED = [(-XH, ZE), (-XH, ZS), (-XS, ZS), (-XS, ZM), (XS, ZM), (XS, ZS), (XH, ZS), (XH, ZE)]
NORD = [(XH, ZF), (XH, ZN), (XN, ZN), (XN, ZR), (-XN, ZR), (-XN, ZN), (-XH, ZN), (-XH, ZF)]
RING = SUED[1:-1] + NORD[1:-1]                                      # Umriss oberhalb der Eckbauten
AE = 8.42                                                           # Achse der Ädikulen
ER = [(-5.80, ZM), (-5.80, 11.10), (-2.72, 14.76), (2.72, 14.76), (5.80, 11.10), (5.80, ZM)]
EY = 17.05                                                          # Traufe des Erkers
PX, PZ = 5.75, -10.16                                               # Portikus: halbe Breite, Außenwand
SX, SZ, SR = (4.66, 1.56, -1.56, -4.66), -9.72, .33                 # Säulen
BX = (3.09, 0.0, -3.09)


def geschosse(g, w, y0, eg, og, mz, laden=0.0):
    """Wand über drei Geschosse: Sockel, Bandquader, glatte Quader; eg, og, mz sind fertige Öffnungen"""
    L = w.L
    sockel(g, w, 0, L, y0, eg)
    g.panel(w, 0, L, SO, GU - .28, [o for o in eg if o.y1 > SO], mat=NU, age=.45, ash=1.0)
    lochwand(g, w, 0, L, GU - .28, CT, og, mat=ST, age=.42, ash=1.0)
    lochwand(g, w, 0, L, CT, AR + .05, mz, mat=ST, age=.45, ash=1.0)


def halbfenster(g, w, s, br=.92):
    return fe(g, w, s, br, M0, M1, cols=2, rows=2, dep=.24, frame=[(.14, 0), (.14, .04), (.03, .04), (0, .015)], sims=True)


def achse(g, w, s, laden, y0):
    """eine gewöhnliche Fensterachse der Außenteile"""
    e = fe(g, w, s, .90, E0, E1, cols=2, rows=2, dep=.24, frame=[(.13, 0), (.13, .035), (0, .035)], laden=laden)
    ke = keller(g, w, s) if y0 > 0 else keller(g, w, s, y0=.45, y1=1.10)
    o = fe(g, w, s, .98, F0, F1, cols=2, rows=3, dep=.28)
    verdachung(g, w, s, .98, F1)
    return [e, ke], [o], [halbfenster(g, w, s)]


def elbseite(g):
    for p, q in zip(SUED, SUED[1:]):
        w = Wand([p, q])
        eg, og, mz = [], [], []
        if w.L > 6 and w.L < 10:                                    # Außenteile mit drei Achsen
            for a in AX:
                s = abs(abs(w.p[0][0]) - a)
                A, B_, C = achse(g, w, s, .52, .4)
                eg, og, mz = eg + A, og + B_, mz + C
        elif w.L > 20:                                              # Mittelteil: Ädikulen beidseits des Erkers
            for x in (-AE, AE):
                s = XS + x
                for e in (-1, 1):
                    t = s + e * .86
                    eg += [fe(g, w, t, .82, E0, E1, cols=2, rows=2, dep=.24, frame=[(.12, 0), (.12, .035), (0, .035)]), keller(g, w, t)]
                    klappladen(g, w, s + e * (.86 + .41 + .06 + .24), .46, E0 - .02, E1 + .02)
                    klappladen(g, w, s + e * .225, .41, E0 - .02, E1 + .02)
                    og.append(fe(g, w, t, .98, GO + .45, F1 - .35, cols=2, rows=4, dep=.30, frame=[(.16, 0), (.16, .05), (.11, .06), (.02, .04), (0, .015)]))
                    mz.append(halbfenster(g, w, s + e * .66, .94))
                aedikula(g, w, s)
        L = w.L
        if L > 20:                                                  # hinter dem Erker bleibt die Wand geschlossen
            sockel(g, w, 0, L, .4, eg)
            g.panel(w, 0, L, SO, GU - .28, [o for o in eg if o.y1 > SO], mat=NU, age=.45, ash=1.0)
            lochwand(g, w, 0, L, GU - .28, CT, og, mat=ST, age=.42, ash=1.0)
            lochwand(g, w, 0, L, CT, AR + .05, mz, mat=ST, age=.45, ash=1.0)
        else:
            geschosse(g, w, .4, eg, og, mz)
    gurtgesims(g, SUED[:4] + [(ER[0][0], ZM)])
    gurtgesims(g, [(ER[-1][0], ZM)] + SUED[4:])


def aedikula(g, w, s):
    """dreisäulige Ädikula mit Dreiecksgiebel auf einem Balkon mit Volutenkonsolen"""
    v = .92
    balkon(g, w, s - 2.32, s + 2.32, 6.50, F0, v, (s - 1.74, s, s + 1.74), (s - 2.12, s, s + 2.12))
    for q in (-1, 0, 1):
        korinthisch(g, w, s + q * 1.74, v - .24, .165, F0 + .01, 10.66)
        g.pilaster(w, s + q * 1.74, .34, .06, F0 - .9, 10.66, hb=.16, hc=.34, cap=False, **k(.42))
    dreiecksgiebel(g, w, s, 2.02, 10.66, 1.82, aus=.30, d=v - .06, tief=0.0, fries=True)
    g.box(w, s - 2.0, s + 2.0, 10.64, 10.66, 0, v - .07, faces='b', **k(.55))


def erker(g):
    """Polygonerker: im Erdgeschoss drei Fenstertüren mit hohen Läden, darüber drei Bogenfenster in Rahmenfeldern mit Zwickelfiguren"""
    for i, w in enumerate(seiten(ER)[:5]):
        L = w.L
        if L < 1:
            sockel(g, w, 0, L, .4)
            g.panel(w, 0, L, SO, GU - .28, mat=NU, age=.45, ash=1.0)
            g.rect(w, 0, L, GU - .28, EY - .5, 0, ST, **k(.40, 1.0))
            continue
        s, f = L / 2, abs(i - 2) < 1
        t = Op(s, 1.66, 1.18, 5.20)
        g.fenster(w, t, .32, frame=[(.14, 0), (.14, .035), (0, .035)], cols=2, rows=1, bar=.10, rahmen=.10, glas='GlasHaus', holz=HO, age=.4, ash=0)
        if not lmlib.FLACH:
            g.box(w, t.a, t.b, 4.18, 4.32, -.30, -.18, HO, faces='ftb', **k(0))
            g.box(w, t.a, t.b, 1.18, 1.95, -.30, -.21, HO, faces='ft', **k(0))
            for e in (-1, 1):
                g.box(w, s + e * .42 - .27, s + e * .42 + .27, 1.32, 1.80, -.21, -.19, HO, faces='flrtb', **k(0))
        for e in (-1, 1):
            klappladen(g, w, s + e * (.83 + .06 + .49), .98, 1.16, 5.24)
        sockel(g, w, 0, L, .4, [t])
        g.panel(w, 0, L, SO, GU - .28, [t], mat=NU, age=.42, ash=1.0)
        # Rahmenfeld mit Bogenfenster; Scheitel aus der Entzerrung 14,05
        r = 1.46 if f else 1.40
        o = saalfenster(g, w, s, r, 6.62, 12.55)
        lochwand(g, w, 0, L, GU - .28, EY - .55, [o], mat=ST, age=.36, ash=0)
        F = r + .62
        for a, b, y0, y1 in ((s - F - .12, s - F, 6.55, 15.08), (s + F, s + F + .12, 6.55, 15.08), (s - F, s + F, 14.96, 15.08)):
            g.box(w, a, b, y0, y1, 0, .07, faces='flrtb', **k(.42))
        if not lmlib.GROB:                                          # Perlstab im Rahmen
            vor = nah(g)
            for q in (-1, 1):
                g.tube(ST, [raum(w, s + q * (F + .02), y, .075) for y in (7.7, 14.9)], .022, 4, **k(.55))
            g.tube(ST, [raum(w, s - F, 14.98, .075), raum(w, s + F, 14.98, .075)], .022, 4, **k(.55))
            g.grp = vor
        bogen(g, w, o, .42)
        for q in (-1, 1):                                           # Kämpferpfeiler mit Rundmedaillon
            c = s + q * (r + .24)
            g.box(w, c - .21, c + .21, 7.66, 12.05, 0, .06, faces='flr', **k(.38))
            g.sweep(ST, [(c - .24, 0), (c - .24, .06), (c + .24, .06), (c + .24, 0)], [(0, 12.03), (.03, 12.06), (.03, 12.12), (0, 12.14), (0, 12.40), (.05, 12.46), (.05, 12.53), (0, 12.55)], w=w, smooth=False, **k(.45))
            g.scheibe(w, c, 10.65, [(.20, .06), (.20, .09), (.16, .10), (.13, .075), (.05, .075), (.03, .11), (0, .115)], 14, **k(.5))
            if not lmlib.FLACH:
                g.fig('zwickel_l' if q < 0 else 'zwickel_r', *raum(w, s + q * (r + .10), 13.42, .02), w.yaw(s), 1.42)
        schlussstein(g, w, s, o.top - .03, 14.94, .34, .24, d=.20, alt=.5)
        if not lmlib.GROB:
            for q in (-1, 1):
                girlande(g, w, s + min(q * .22, q * 1.0), s + max(q * .22, q * 1.0), 14.82, .20, .06, r=.05, alt=.5)
        balkon(g, w, s - (2.30 if f else 1.95), s + (2.30 if f else 1.95), 6.62, F0, .92, [s + q * (1.95 if f else 1.6) for q in (-1, 0, 1)], [s + q * (2.10 if f else 1.75) for q in (-1, 0, 1)])
    # Gurtband, Architrav, Fries und Traufgesims des Erkers
    g.sweep(ST, ER, [(0, 5.62), (.03, 5.64), (.03, 5.92), (.06, 5.95), (.06, 6.05), (0, 6.08)], smooth=False, **k(.5))
    y = EY
    g.sweep(ST, ER, [(0, y - 1.80), (.03, y - 1.79), (.03, y - 1.55), (.06, y - 1.54), (.06, y - 1.30), (.10, y - 1.24), (0, y - 1.20), (0, y - .60), (.04, y - .57), (.05, y - .43), (.15, y - .41), (.18, y - .35), (.52, y - .30), (.52, y - .15), (.58, y - .05), (.62, y - .03), (.62, y), (0, y + .04)], smooth=False, **k(.42))
    for w in seiten(ER)[:5]:
        zahnreihe(g, w, 0, w.L, y - .55, y - .43, .05, .125, .13)
    for i, w in enumerate(seiten(gehrung(ER, .50))[1:4]):
        palmettenreihe(g, w, y, 0, 15 if i == 1 else 13, .52, .30, (1, 1 if i == 2 else 0))
    a = gehrung(ER, .30)[1:5]
    D = [(-5.8, ZM), (-3.0, ZM), (3.0, ZM), (5.8, ZM)]
    for i in range(3):
        g.dach('ZinkDach', [(a[i][0], y + .03, a[i][1]), (a[i + 1][0], y + .03, a[i + 1][1]), (D[i + 1][0], y + .42, D[i + 1][1]), (D[i][0], y + .42, D[i][1])], **k(.4))
    for q, (p, e) in ((-1, (a[0], D[0])), (1, (a[3], D[3]))):
        g.dach('ZinkDach', [(p[0], y + .03, p[1]), (e[0], y + .42, e[1]), (e[0] + q * .32, y + .03, e[1])], **k(.4))


def bogen(g, w, o, br, alt=.4):
    """breite Archivolte in drei Stufen mit Eierstab"""
    r = o.w / 2
    P = [(o.c + (r + br) * math.cos(a), o.y1 + (r + br) * math.sin(a)) for a in np.linspace(math.pi, 0, 9 if lmlib.GROB else 25)]
    g.sweep(ST, P, [(0, 0), (0, .09), (-.05, .10), (-.09, .07), (-br * .48, .07), (-br * .52, .045), (-br * .82, .045), (-br * .86, .02), (-br, .02), (-br, 0)], w=w, plane='v', **k(alt))


def nordseite(g):
    for p, q in zip(NORD, NORD[1:]):
        w = Wand([p, q])
        eg, og, mz = [], [], []
        ax = AX if 6 < w.L < 10 else AI if w.L > 20 else ()
        for a in ax:
            for e in ((-1, 1) if w.L > 20 else (1 if w.p[0][0] > 0 else -1,)):
                A, B_, C = achse(g, w, w.p[0][0] - e * a, 0, -.8)
                eg, og, mz = eg + A, og + B_, mz + C
        if w.L > 20:
            c = w.p[0][0]
            fs = [saalfenster(g, w, c - x, 1.11, 6.42, 12.20) for x in BX]
            for o in fs:
                bogenring_(g, w, o, br=.26, schluss=False)
            og += fs
        geschosse(g, w, -.8, eg, og, mz)
    gurtgesims(g, NORD[:4] + [(PX, ZR)])
    gurtgesims(g, [(-PX, ZR)] + NORD[4:])
    portikus(g)


def portikus(g):
    """Vorbau der Nordseite: drei Bogentüren, darüber die Loggia mit vier ionischen Säulen und Giebel"""
    w = Wand([(PX, PZ), (-PX, PZ)])
    zu = []
    for x in BX:
        s = PX - x
        o = Op(s, 2.12, -.60, 4.15, 'arch')
        zu.append(o)
        g.fenster(w, o, .42, frame=None, cols=1, rows=1, bar=.08, rahmen=.10, glas='GlasHaus', holz='TuerHolz', age=.4, ash=0)
        if not lmlib.FLACH:
            f = -.40
            g.box(w, o.a, o.b, 3.92, 4.18, f, f + .16, 'TuerHolz', faces='ftb', **k(.3))
            for q in (-1, 1):
                m = s + q * .53
                g.box(w, m - .50, m + .50, -.60, .45, f, f + .08, 'TuerHolz', faces='ftlr', **k(.3))
                for a, b in ((m - .50, m - .36), (m + .36, m + .50)):
                    g.box(w, a, b, .45, 3.92, f, f + .08, 'TuerHolz', faces='flr', **k(.3))
                g.box(w, m - .36, m + .36, 2.95, 3.08, f, f + .07, 'TuerHolz', faces='ftb', **k(.3))
                g.box(w, m - .30, m + .30, -.42, .28, f + .08, f + .10, 'TuerHolz', faces='flrtb', **k(.4))
            if not lmlib.GROB:
                vor = nah(g)
                for a in (.6, 1.18, 1.96, 2.54):
                    g.tube('TuerHolz', [raum(w, s + .34 * math.cos(a), 4.18 + .34 * math.sin(a), f + .06), raum(w, s + 1.02 * math.cos(a), 4.18 + 1.0 * math.sin(a), f + .06)], .022, 4, **k(.3))
                g.tube('TuerHolz', [raum(w, s + .36 * math.cos(a), 4.18 + .36 * math.sin(a), f + .06) for a in np.linspace(0, math.pi, 13)], .026, 4, **k(.3))
                g.grp = vor
        keilsteine(g, w, o, breit=.55, d=.03, n=9, schluss=.24, mat=ST, **k(.42))
    seite = (Wand([(PX, ZR), (PX, PZ)]), Wand([(-PX, PZ), (-PX, ZR)]))
    lochwand(g, w, 0, w.L, -.80, 5.66, zu, mat=ST, age=.40, ash=1.0)
    for v in seite:
        g.rect(v, 0, v.L, -.80, 5.66, 0, ST, **k(.42, 1.0))
    U = [(PX, ZR), (PX, PZ), (-PX, PZ), (-PX, ZR)]
    # Kämpferband zwischen den Bögen, Sockel, Gebälk des Vorbaus
    fr = [0] + [q for o in sorted(zu, key=lambda o: o.a) for q in (o.a, o.b)] + [w.L]
    for a, b in zip(fr[::2], fr[1::2]):
        g.sweep(ST, [(a, 0), (b, 0)], [(0, 3.92), (.04, 3.95), (.04, 4.06), (.09, 4.11), (.09, 4.17), (0, 4.19)], w=w, caps=True, smooth=False, **k(.5))
        g.sweep(ST, [(a, 0), (b, 0)], [(.06, -.80), (.06, -.30), (0, -.24)], w=w, caps=True, smooth=False, **k(.65))
    g.sweep(ST, U, [(0, 5.55), (.04, 5.58), (.04, 5.80), (.02, 5.82), (.02, 5.93), (.06, 5.96), (.06, 6.06), (.24, 6.09), (.26, 6.13), (.38, 6.17), (.38, 6.27), (.44, 6.34), (.44, 6.38), (-.2, 6.42)], smooth=False, caps=True, **k(.5))
    zahnreihe(g, w, 0, w.L, 5.97, 6.06, .06, .14, .14)
    g.poly('Platten', [(PX, 6.41, ZR), (PX, 6.41, PZ), (-PX, 6.41, PZ), (-PX, 6.41, ZR)], n=(0, 1, 0), **k(.6))
    d = PZ - SZ                                                      # Säulenachse liegt hinter der Außenwand
    for i, x in enumerate(SX):
        s = PX - x
        g.pfosten(w, s, .94, 6.38, F0 - 6.38 + .01, dep=.92, d=d, **k(.42))
        for r, z0 in ((.24, d + .46),):
            g.scheibe(w, s, 7.0, [(r, z0), (r, z0 + .05), (r * .72, z0 + .06), (r * .66, z0 + .02), (0, z0 + .02)], 14, **k(.55))
        ionisch_k(g, w, s, d, SR, F0, 14.66)
        r = Wand([(XN, ZR), (-XN, ZR)])
        g.pilaster(r, XN - x, .62, .10, 6.40, 14.66, hb=.24, hc=.46, **k(.42))
    for a, b in zip(SX, SX[1:]):
        g.balustrade(w, PX - a + .47, PX - b - .47, 6.40, h=F0 - 6.40, dep=.30, d=d + .18, step=.29, r=.09, **k(.45))
    for v, q in zip(seite, (0, 1)):
        g.balustrade(v, .02 if q == 0 else 1.02, v.L - 1.02 if q == 0 else v.L - .02, 6.40, h=F0 - 6.40, dep=.30, d=-1.0, step=.29, r=.09, **k(.45))
    t = Wand([(PX, SZ - .34), (-PX, SZ - .34)])
    tief = abs(ZR - (SZ - .34))
    dreiecksgiebel(g, t, PX, 5.04, 14.66, 3.55, aus=.52, d=0.0, tief=tief, geb=1.72, akro=0, schmuck=False)
    g.poly(ST, [(5.04, 14.66, ZR), (-5.04, 14.66, ZR), (-5.04, 14.66, SZ - .34), (5.04, 14.66, SZ - .34)], n=(0, -1, 0), **k(.5))
    if not lmlib.GROB:                                              # Giebelfeld: Wappenschild, beidseits Akanthusranken
        vor = nah(g)
        y0 = 14.66 + 1.86
        g.scheibe(t, PX, y0 + .60, [(.40, .02), (.40, .09), (.30, .15), (.16, .11), (0, .17)], 16, sq=(.85, 1.15), **k(.5))
        for q in (-1, 1):
            for c, r in ((.78, .30), (1.48, .25), (2.10, .20), (2.62, .15), (3.02, .11)):
                P = []
                for v in np.linspace(0, 1, 17):
                    a = math.pi * (.5 + 2.6 * v) * (1 if int(c * 10) % 2 else -1)
                    P.append(raum(t, PX + q * (c + r * (1 - .8 * v) * math.cos(a)), y0 + r * 1.15 + r * (1 - .8 * v) * math.sin(a), .05))
                g.tube(ST, P, [r * .20 * (1 - .5 * v) for v in np.linspace(0, 1, 17)], 5, **k(.55))
                g.scheibe(t, PX + q * c, y0 + r * 1.15, [(r * .34, .03), (r * .24, .10), (0, .12)], 8, **k(.5))
                for e in (-1, 1):
                    g.scheibe(t, PX + q * (c + r * .95), y0 + r * 1.15 + e * r * .75, [(r * .34, .01), (r * .24, .07), (0, .08)], 6, sq=(1.5, .7), **k(.55))
        g.grp = vor
    vordach(g)


def vordach(g):
    """Vordach aus Eisen und Milchglas über den Eingängen"""
    y0, y1, z1 = 5.55, 5.02, -13.75
    X = np.linspace(-4.95, 4.95, 10)
    for u, v, n in ((0, .02, 1), (.0, 0, -1)):
        g.poly('Milchglas', [(X[0], y0 + v, PZ - .02), (X[-1], y0 + v, PZ - .02), (X[-1], y1 + v, z1), (X[0], y1 + v, z1)][::n], n=(0, n, 0), **k(0))
    for x in X:
        g.tube('Eisen', [(x, y0 + .03, PZ), (x, y1 + .03, z1)], .028, 4, **k(0))
    for t in (0, .5, 1):
        z, y = PZ + (z1 - PZ) * t - .02, y0 + (y1 - y0) * t
        g.tube('Eisen', [(X[0], y, z), (X[-1], y, z)], .035, 4, **k(0))
    if lmlib.FLACH:
        return
    w = Wand([(4.95, z1), (-4.95, z1)])
    g.box(w, 0, w.L, y1 - .10, y1 + .06, 0, .03, 'Eisen', faces='flrtb', **k(0))
    if not lmlib.GROB:
        vor = nah(g)
        for i in range(int(w.L / .22)):
            g.scheibe(w, .11 + .22 * i, y1 + .10, [(.07, .01), (.05, .03), (0, .03)], 6, 'Eisen', **k(0))
        g.grp = vor
    for x in (-4.95, 4.95):                                         # Tragarme
        P = [(x, 4.0, PZ + .05), (x, 4.25, PZ - .8), (x, 4.75, PZ - 1.9), (x, y1 - .02, z1 + .2)]
        g.tube('Eisen', weich3(P), .035, 5, **k(0))


def weich3(P, n=4):
    """Punktfolge im Raum mit Catmull-Rom geglättet"""
    P = np.array([P[0]] + list(P) + [P[-1]], float)
    aus = []
    for i in range(1, len(P) - 2):
        a, b, c, d = P[i - 1:i + 3]
        for t in np.linspace(0, 1, n, endpoint=False):
            aus.append(tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)))
    return aus + [tuple(P[-2])]


STATUEN = ('ab_a', 'ab_b', 'ab_c', 'ab_d')


def attika(g):
    """Sockel, Balustrade, Postamente mit Deckelvasen und Statuen"""
    P = RING
    g.sweep(ST, P, [(0, HG), (0, AT - .14), (.05, AT - .10), (.05, AT), (-.55, AT), (-.55, HG - .35)], closed=True, smooth=False, **k(.55))
    e = -.26
    V, S_ = {ZS: (15.5,), ZM: (6.6, 2.1), ZN: (15.5,), ZR: (6.6, 2.1)}, []
    n = 0
    for w in seiten(P):
        L = w.L
        if L < 1.2:
            continue
        zp = w.p[0][1]
        if abs(w.n[0][0]) > .9:                                     # Schmalseiten: Balustrade bis an den Turm
            for a, b in ((0, ZS - TZ), (ZS + TZ, L) if w.p[0][1] > 0 else (0, 0)):
                pass
            fr = [(.52, abs(zp) - TZ + .0), (abs(zp) + TZ, L - .52)]
            for a, b in fr:
                g.balustrade(w, a, b, AT, h=HL - AT, dep=.32, d=e, step=.29, r=.095, **k(.42))
            continue
        po = [.30 if abs(w.p[0][0]) > XH - .1 else -.02, L - (.30 if abs(w.p[-1][0]) > XH - .1 else -.02)]
        vz = [s for x in V.get(zp, ()) for s in ([abs(w.p[0][0] - q * x) for q in (-1, 1)] if L > 20 else [abs(abs(w.p[0][0]) - x)])]
        alle = sorted(po + vz)
        for s in alle:
            gr = s in po and L < 20
            br = .62 if s in po else .56
            if s in po and L > 20:
                continue                                            # das Postament am Rücksprung gehört zum Außenteil
            g.pfosten(w, s, br, AT, HL - AT + .02, dep=.56, d=e, **k(.55))
            x, z = w.xz(s, e)
            if s in po:
                g.fig(STATUEN[n % 4], x, HL + .02, z, w.yaw(s), 2.62)
                g.box(Wand([w.xz(s - .30, e + .28), w.xz(s + .30, e + .28)]), 0, .60, HL, HL + .10, -.56, 0, faces='flrt', **k(.6))
                n += 1
            else:
                deckelvase(g, x, z, HL)
        for a, b in zip(alle, alle[1:]):
            g.balustrade(w, a + .30, b - .30, AT, h=HL - AT, dep=.32, d=e, step=.29, r=.095, **k(.42))


def dach(g):
    """Blechdach: Rinnen zwischen den Traufen, hoher First in der Mitte, dahinter Schornsteine"""
    R = gehrung(RING, -.50)
    xs = XH - .52
    zs, zn = ZS - .52, ZN + .52
    yr, yt, yf = 19.05, 19.86, 21.36
    for z0, z1 in ((zs, 4.5), (zn, -4.5)):
        P = [(-xs, yt, z0), (xs, yt, z0), (xs, yr, z1), (-xs, yr, z1)]
        g.dach('ZinkDach', P, **k(.4))
        g.dach('ZinkDach', [(-xs, yr, z1), (xs, yr, z1), (xs - 1.5, yf, 0), (-xs + 1.5, yf, 0)], **k(.4))
    # Streifen über den Mittelteilen, wo die Flucht vor- oder zurückspringt
    g.dach('ZinkDach', [(-XS + .5, yt, ZM - .52), (XS - .5, yt, ZM - .52), (XS - .5, yt - .01, zs), (-XS + .5, yt - .01, zs)], **k(.4))
    for q in (-1, 1):
        g.dach('ZinkDach', [(q * xs, yr, -4.5), (q * xs, yr, 4.5), (q * (xs - 1.5), yf, 0)], **k(.4))
        w = Wand([(q * xs, -4.5 * q), (q * xs, 4.5 * q)])
    g.tube('ZinkDach', [(-xs + 1.5, yf + .02, 0), (xs - 1.5, yf + .02, 0)], .07, 6, **k(.4))
    for x, z, a, b in ((-3.2, 7.6, 1.1, .7), (-7.6, -6.6, 1.4, .7), (-11.6, -6.6, 1.4, .7), (6.4, 7.6, 1.1, .7), (12.0, 7.4, 1.1, .7), (10.0, -6.8, 1.1, .7)):
        w = Wand([(x - a / 2, z + b / 2), (x + a / 2, z + b / 2)])
        g.box(w, 0, a, 18.9, 21.3, -b, 0, 'PutzGrau', faces='flr', **k(.5))
        r = Wand([(x + a / 2, z - b / 2), (x - a / 2, z - b / 2)])
        g.rect(r, 0, a, 18.9, 21.3, 0, 'PutzGrau', **k(.5))
        g.box(w, -.06, a + .06, 21.3, 21.42, -b - .06, .06, faces='flrtb', **k(.6))
        g.rect(Wand([(x + a / 2 + .06, z - b / 2 - .06), (x - a / 2 - .06, z - b / 2 - .06)]), 0, a + .12, 21.3, 21.42, 0, ST, **k(.6))


def schmalseiten(g):
    """Seitenwände über den Terrassen der Eckbauten, je eine Tür beidseits des Turms"""
    for q in (-1, 1):
        w = Wand([(q * XH, q * ZS), (q * XH, ZN if q > 0 else -ZN * 1.0)]) if q > 0 else Wand([(-XH, ZN), (-XH, ZS)])
        ops = []
        for z in (6.05, -5.85):
            s = abs(w.p[0][1] - z)
            o = fe(g, w, s, .95, CT + .10, 15.22, cols=2, rows=3, dep=.24, frame=[(.15, 0), (.15, .045), (.03, .045), (0, .015)])
            g.sweep(ST, [(s - .82, 0), (s + .82, 0)], [(.05, 15.40), (.05, 15.55), (.09, 15.58), (.24, 15.62), (.24, 15.70), (.28, 15.76), (0, 15.79)], w=w, caps=True, smooth=False, **k(.55))
            ops.append(o)
        lochwand(g, w, 0, w.L, CT - .1, AR + .05, ops, mat=ST, age=.46, ash=1.0)


def kollision(g):
    f = lambda P: P if flaeche2(P) < 0 else P[::-1]
    g.kol(f(RING), -.8, 21.0)
    g.kol(f(ER), .4, EY + .2)
    U = [(PX, ZR), (PX, PZ), (-PX, PZ), (-PX, ZR)]
    g.kol(f(U), -.8, 7.6)
    for q in (-1, 1):
        a = [(q * AE - 2.3, ZM), (q * AE - 2.3, ZM + .92), (q * AE + 2.3, ZM + .92), (q * AE + 2.3, ZM)]
        g.kol(f(a), 6.1, 7.6)


def bau():
    g = Geo()
    elbseite(g)
    erker(g)
    nordseite(g)
    schmalseiten(g)
    hauptgesims(g, RING)
    attika(g)
    dach(g)
    kollision(g)
    return g


def strahler():
    """warmes Licht vor der Elbseite und unter dem Vordach"""
    return [((x, .7, 17.5), 60) for x in (-15, -6, 6, 15)] + [((x, 4.6, -11.4), 25) for x in (-3.1, 3.1)]
