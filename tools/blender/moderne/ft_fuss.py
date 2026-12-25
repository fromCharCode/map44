"""Fuß des Fernsehturms: Technikgebäude mit Betonrippen, flache Eingangshalle mit Vordach, Wirtschaftsflügel und die Technik davor.

Belegt: Technikgebäude rund 30 x 30 m, dreigeschossig, Eingangshalle mit zugemauerter Fensterfront (Machbarkeitsstudie 2017).
Grundrisse und Dachhöhen aus dem Stadtmodell, Gliederung aus Fotos vom März 2018. Angenommen: Ostseite des Technikgebäudes,
Rückseite des Flügels, Maße der Geräte. Ursprung wie beim Turm: Turmachse auf 118,0, x nach Osten, z nach Süden.
"""
import math
import random
import numpy as np
import lmlib
from modlib import *
from synlib import leibung
from fernsehturm import pol, pkt, stab, kasten, r_schaft, umlauf

INFO = dict(file='ft_fuss.glb', x=7592.53, y=118.0, z=1281.29, yaw=0.0, ao_weite=3.0, teilhoehe=12.0,
            notes='Grundrisse aus dem Stadtmodell, Gliederung aus Fotos von 2018, Ostseite angenommen')

NW, NO, SO, SW = (-1.16, -47.19), (27.60, -46.97), (27.39, -19.32), (-1.35, -19.50)
OBEN, UNTEN = 9.05, -1.6
HALLE_O = 4.07                       # Oberkante Dach der Eingangshalle
R0 = 5.06


def techbau(g):
    west, nord, ost, sued = Wand([NW, SW]), Wand([NO, NW]), Wand([SO, NO]), Wand([SW, SO])
    # Westseite: Rippen vor zurückliegender Wand
    T, S_, K = .95, .42, 1.02                     # Tiefe, Breite der Wangen, Höhe des Dachbands
    L = west.L
    if lmlib.FLACH:
        g.rect(west, 0, L, UNTEN, OBEN, 0, 'FWand', age=.3, ash=.05)
        g.rect(west, S_, L - S_, 5.0, 7.7, .02, 'FBand', **N0)
        g.rect(west, S_, L - S_, .3, 3.9, .02, 'FBand', **N0)
        n = 30
        for i in range(1, n, 2):
            s = S_ + (L - 2 * S_) * i / n
            g.box(west, s - .3, s + .3, .1, OBEN - K, 0, .06, 'FRippe', faces='f', **N0)
    else:
        for a, b in ((0, S_), (L - S_, L)):
            g.rect(west, a, b, UNTEN, OBEN, 0, 'FWand', age=.35, ash=.08)
        g.rect(west, S_, L - S_, OBEN - K, OBEN, 0, 'FWand', age=.4, ash=.12)
        g.rect(west, S_, L - S_, UNTEN, .02, 0, 'FWand', age=.5, ash=.2)
        leibung(g, west, S_, L - S_, .02, OBEN - K, -T, 0, 'FWand', faces='lrtb', age=.6, ash=.2)
        for a, b, m in ((.02, .35, 'FWand'), (.35, 3.75, 'FBand'), (3.75, 4.95, 'FWand'), (4.95, 7.70, 'FBand'), (7.70, OBEN - K, 'FWand')):
            g.rect(west, S_, L - S_, a, b, -T, m, age=.5, ash=.1)
        n = 30
        rnd = random.Random(5)
        for i in range(n):
            a, b = S_ + (L - 2 * S_) * i / n, S_ + (L - 2 * S_) * (i + 1) / n
            if i < 8:                              # oben im Norden sind die Felder mit braunen Platten geschlossen
                g.rect(west, a, b, 4.95, 7.70, -T + .03, 'FBraun', **N0)
            if i == 0:
                continue
            # Rippe: Dreieck im Grundriss, Schneide nach außen
            h, t = .21, .08
            P = [(a - h, -T), (a - t, -.03), (a + t, -.03), (a + h, -T)]
            q = [west.xz(s, d) for s, d in P]
            w = Wand(q, ds=99)
            for u, v in zip(w.c[:-1], w.c[1:]):
                g.rect(w, u, v, .02, OBEN - K, 0, 'FRippe', age=.3 + .2 * rnd.random(), ash=.05)
    # Nordseite: Fensterstreifen oben und unten, Tor, Schornstein
    n1 = nord.L
    ops = [(9.2, 16.0, 5.30, 6.45, 3), (9.2, 16.0, 1.10, 2.35, 3), (20.6, 21.2, 6.2, 6.8, 1)]
    tor = (18.2, 21.6, -.2, 2.9)
    _wand(g, nord, 0, n1, ops, tor)
    # Südseite: geschlossen, Kabelpritsche, Leiter mit Rückenschutz
    g.rect(sued, 0, sued.L, UNTEN, OBEN, 0, 'FWand', age=.3, ash=.05)
    if not lmlib.GROB:
        for s, br, m in ((8.2, .34, 'FKabel'), (9.7, .05, 'FStahl'), (10.15, .05, 'FStahl')):
            g.box(sued, s - br / 2, s + br / 2, 2.2 if br > .1 else 4.3, OBEN + (.05 if br > .1 else 1.0), .06, .12, m, faces='flrtb', **N0)
        for i in range(16):
            g.box(sued, 9.7, 10.15, 4.4 + .3 * i, 4.43 + .3 * i, .08, .10, 'FStahl', faces='ftb', **N0)
        for i in range(6):
            y = 5.6 + .75 * i
            g.tube('FStahl', [tuple(np.insert(np.array(sued.xz(9.925 + .36 * math.cos(a), .10 + .68 * math.sin(a))), 1, y)) for a in np.linspace(0, math.pi, 9)], .018, 4, **N0)
        g.box(sued, 14.0, 15.6, 6.9, 7.0, 0, .02, 'FBand', faces='f', **N0)
        g.box(sued, 14.0, 15.6, 7.15, 7.25, 0, .02, 'FBand', faces='f', **N0)
    _wand(g, ost, 0, ost.L, [(4, 10.8, 5.3, 6.5, 3), (14, 20.8, 5.3, 6.5, 3)], None)
    # Attika mit Blechkante, Kiesdach
    ring_ = [NW, SW, SO, NO]
    prof = [(-.36, 0), (-.36, .05), (.05, .05), (.05, -.16), (.0, -.16)]
    g.sweep('FKante', ring_, prof[::-1], closed=True, base=OBEN, smooth=False, **N0)
    if not lmlib.FLACH:
        g.sweep('FWand', ring_, [(-.36, -.42), (-.36, .02)][::-1], closed=True, base=OBEN, smooth=False, **N0)
    deck(g, 'FKies', [(NW[0] + .36, NW[1] + .36), (SW[0] + .36, SW[1] - .36), (SO[0] - .36, SO[1] - .36), (NO[0] - .36, NO[1] + .36)], OBEN - (.40 if not lmlib.FLACH else .02))
    dachtechnik(g)


def deck(g, mat, ring_, y, **k):
    P = [(x, y, z) for x, z in ring_]
    g.poly(mat, P, uv=[[x, z] for x, z in ring_], n=(0, 1, 0), **{**N0, **k})


def _wand(g, w, a, b, ops, tor):
    if lmlib.FLACH:
        g.rect(w, a, b, UNTEN, OBEN, 0, 'FWand', age=.3, ash=.05)
        for s0, s1, y0, y1, n in ops:
            g.rect(w, s0, s1, y0, y1, .02, 'FBand', **N0)
        return
    O = [Op((s0 + s1) / 2, s1 - s0, y0, y1) for s0, s1, y0, y1, n in ops]
    # übereinanderliegende Öffnungen: Wand in zwei Streifen
    for lo, hi in ((UNTEN, 4.2), (4.2, OBEN)):
        X = [o for o in O if lo <= o.y0 < hi]
        if tor and lo == UNTEN:
            X.append(Op((tor[0] + tor[1]) / 2, tor[1] - tor[0], tor[2], tor[3]))
        g.panel(w, a, b, lo, hi, X, 0, 'FWand', age=.3, ash=.05)
    for s0, s1, y0, y1, n in ops:
        leibung(g, w, s0, s1, y0, y1, -.16, 0, 'FWand', faces='lrtb', age=.5, ash=.1)
        for i in range(n):
            u, v = s0 + (s1 - s0) * i / n, s0 + (s1 - s0) * (i + 1) / n
            m = 3 if n > 1 else 1
            for j in range(m):
                p, q = u + (v - u) * j / m, u + (v - u) * (j + 1) / m
                g.rect(w, p + .04, q - .04, y0 + .05, y1 - .05, -.13, 'FFenster', **N0)
                if not lmlib.GROB:
                    for e in ((p, p + .05, y0, y1), (q - .05, q, y0, y1), (p, q, y0, y0 + .06), (p, q, y1 - .06, y1)):
                        g.box(w, e[0], e[1], e[2], e[3], -.16, -.10, 'FRahmenG', faces='flrtb', **N0)
            if n > 1 and i:
                g.box(w, u - .09, u + .09, y0, y1, -.16, .0, 'FWand', faces='flr', **N0)
    if tor:
        s0, s1, y0, y1 = tor
        leibung(g, w, s0, s1, y0, y1, -.35, 0, 'FWand', faces='lrt', age=.6, ash=.2)
        g.rect(w, s0, s1, y0, y1, -.33, 'FTuer', **N0)
        if not lmlib.GROB:
            for i in range(1, 6):
                y = y0 + (y1 - y0) * i / 6
                g.box(w, s0, s1, y - .012, y + .012, -.34, -.315, 'FStahl', faces='ftb', **N0)
        s = 7.2                                         # Edelstahlschornstein
        x, z = w.xz(s, .28)
        g.lathe('FZink', (x, z), [(.16, 1.2), (.16, OBEN + 1.2), (.13, OBEN + 1.2)], 12, **N0)
        # Leuchten über dem Hof
        for q in (12.6, 23.6):
            g.tube('FStahl', [tuple(np.insert(np.array(w.xz(q, d)), 1, y)) for d, y in ((.02, 6.6), (.30, 7.2), (1.0, 7.45), (1.3, 7.4))], .035, 5, **N0)
            g.box(w, q - .11, q + .11, 7.32, 7.44, 1.15, 1.75, 'FSpiegel', **N0)


def dachtechnik(g):
    if lmlib.FLACH:
        return
    y = OBEN - .40
    for x, z, a, b, h in ((6.5, -38, 1.0, .8, .75), (9.0, -35.5, .8, .8, .6), (12.5, -39.5, 1.0, 1.0, .7), (14.5, -33.5, 1.5, .4, .5), (5.2, -30.5, .6, .6, .9)):
        w = Wand([(x, z + b), (x + a, z + b), (x + a, z), (x, z), (x, z + b)])
        umlauf(g, w, y, y + h, 0, 'FWand', **N0)
        deck(g, 'FKante', [(x, z), (x, z + b), (x + a, z + b), (x + a, z)], y + h)
    # Rohrtrasse und Geländer am Südrand
    for i in range(4):
        z = -21.6 - .32 * i
        g.tube('FStahl', [(4.0, y + .35, z), (17.0, y + .35, z)], .06, 6, **N0)
    if lmlib.GROB:
        return
    for a, b in (((SW[0] + .3, SW[1] - 9.0), (SW[0] + .3, SW[1] - .3)), ((SW[0] + .3, SW[1] - .3), (SO[0] - 6.0, SO[1] - .3))):
        w = Wand([a, b])
        n = max(1, int(round(w.L / 1.8)))
        for i in range(n + 1):
            x, z = w.xz(w.L * i / n)
            stab(g, 'FStahl', (x, OBEN, z), (x, OBEN + 1.1, z), .022, 5)
        for h in (.55, 1.1):
            stab(g, 'FStahl', (a[0], OBEN + h, a[1]), (b[0], OBEN + h, b[1]), .02, 5)
    for x, z, h in ((1.5, -20.2, 5.5), (3.0, -34.0, 3.5), (14.0, -22.0, 3.6), (20.0, -40.0, 3.6)):
        g.tube('FStahl', [(x, y, z), (x, y + h, z)], .015, 4, **N0)
    g.tube('FRost', [(12.0, y, -20.6), (12.0, y + 2.6, -20.6)], .09, 8, **N0)
    x, z = 18.2, -20.3                                   # kleine Satellitenschüssel
    g.tube('FStahl', [(x, y, z), (x, y + 1.5, z)], .04, 6, **N0)
    w = Wand([(x - 1, z + .12), (x + 1, z + .12)], ds=99)
    g.scheibe(w, 1.0, y + 1.75, [(.55, .10), (.40, .04), (0, .0)], 20, 'FSpiegel', sq=(.88, 1.0), **N0)
    g.scheibe(w, 1.0, y + 1.75, [(0, -.02), (.40, .02), (.55, .08)], 20, 'FSpiegel', sq=(.88, 1.0), **N0)


# ---------------------------------------------------------------- Eingangshalle, Vordach, Flügel
UMRISS = [(.45, -19.5), (.03, -5.03), (4.75, -1.6), (5.03, .4), (4.4, 2.45), (3.7, 3.4), (2.41, 4.43), (4.19, 9.88), (10.33, 7.66), (8.97, 3.89), (25.77, -1.39), (28.48, 12.48), (35.58, 10.92), (29.71, -19.18), (27.39, -19.32)]
WAND_S = [(4.0, 3.05), (8.55, 2.15), (25.35, -3.10)]            # Wand unter dem Vordach, 1,8 m zurück


def halle(g):
    # Dachplatte: Betonstirn, darüber die Blechkante
    ring_ = [(.45, -19.5), (.05, -5.0)] + [pol(R0 - .04, a) for a in (0, 30, 60, 90, 120, 150)][1:] + UMRISS[7:]
    aussen = Wand(UMRISS[6:14])
    if lmlib.FLACH:
        umlauf(g, aussen, HALLE_O - .6, HALLE_O + .12, 0, 'FMauer', age=.5, ash=.1)
    else:
        umlauf(g, aussen, HALLE_O - .52, HALLE_O - .10, 0, 'FMauer', age=.65, ash=.3)
        g.sweep('FKante', UMRISS[6:14], [(.0, -.12), (.07, -.12), (.07, .10), (-.22, .10), (-.22, .0)], base=HALLE_O, smooth=False, **N0)
    P = [(x, HALLE_O, z) for x, z in ring_]
    g.poly('FKies', P, uv=[[p[0], p[2]] for p in P], n=(0, 1, 0), **N0)
    # Untersicht des Vordachs
    if not lmlib.FLACH:
        U = [pol(R0 - .04, 150), (4.19, 9.88), (10.33, 7.66), (8.97, 3.89), (25.77, -1.39), WAND_S[2], WAND_S[1], WAND_S[0]]
        g.poly('FBetonU', [(x, HALLE_O - .52, z) for x, z in U], n=(0, -1, 0), age=.6, ash=.3)
    # Wände: Betonfelder mit Fugen (die alte Glasfront ist zugemauert), eine Tür
    w = Wand(WAND_S)
    umlauf(g, w, UNTEN, HALLE_O - .5, 0, 'FMauer', age=.55, ash=.2)
    if not lmlib.GROB:
        for i in range(1, 8):
            s = w.c[1] + (w.L - w.c[1]) * i / 8 - .1
            g.box(w, s - .10, s + .10, -.3, HALLE_O - .52, 0, .10, 'FMauer', faces='flr', age=.5, ash=.1)
        g.box(w, w.c[1] + 5.3, w.c[1] + 6.3, 0, 2.15, 0, .03, 'FWand', faces='flrt', **N0)
    fl = Wand([WAND_S[2], (25.77, -1.39), (28.48, 12.48), (35.58, 10.92), (29.71, -19.18), (27.39, -19.32)])
    umlauf(g, fl, UNTEN, HALLE_O - .5, 0, 'FKlinker', age=.6, ash=.3)
    # Westwand unter dem roten Geländer, Doppeltür neben dem Schaft
    ww = Wand([(.45, -19.5), (.03, -5.0)])
    g.rect(ww, 0, ww.L, UNTEN, HALLE_O - .5, -.35, 'FMauer', age=.6, ash=.2)
    g.box(ww, 0, ww.L, HALLE_O - .5, HALLE_O + .02, -.4, .12, 'FMauer', faces='fb', age=.6, ash=.25)
    if not lmlib.FLACH:
        g.box(ww, 0, ww.L, HALLE_O - .06, HALLE_O + .06, .10, .16, 'FKante', faces='ftb', **N0)
        for a in (12.0, 13.05):
            g.box(ww, a, a + 1.0, -.1, 2.35, -.36, -.30, 'FTuer', faces='flrt', **N0)
    # rotes Stabgeländer
    y0 = HALLE_O + .04
    if lmlib.GROB:
        for q in (0, 1):
            g.rect(ww if q == 0 else Wand([(.03, -5.0), (.45, -19.5)]), 0, ww.L, y0 + .1, y0 + 1.0, .05 if q == 0 else -.05, 'FGelRot', **N0)
    else:
        for a, b in ((y0 + .94, y0 + 1.02), (y0 + .10, y0 + .15)):
            g.box(ww, 0, ww.L, a, b, .0, .07, 'FGelRot', faces='flrtb', **N0)
        for i in range(int(ww.L / .12)):
            s = .06 + .12 * i
            dick = i % 14 == 0
            g.box(ww, s - (.04 if dick else .018), s + (.04 if dick else .018), y0 - (.0 if dick else -.12), y0 + .96, .01, .06, 'FGelRot', faces='flr', **N0)
            rw = (s - (.04 if dick else .018), s + (.04 if dick else .018))
            q = Wand([ww.xz(rw[1], .01), ww.xz(rw[0], .01)])
            g.rect(q, 0, q.L, y0 + .12, y0 + .96, 0, 'FGelRot', **N0)
    # Stütze unter der Ecke des Vordachs
    if not lmlib.FLACH:
        g.lathe('FMauer', (9.05, 6.75), [(.18, -1.0), (.18, HALLE_O - .5)], 18, age=.55, ash=.1)


def geraete(g):
    """Lüftung auf und unter dem Vordach, Netzersatzanlage, Rückkühler, Schaltschrank: was heute vor dem Turm steht"""
    if lmlib.FLACH:
        kiste(g, 'FContainer', -5.1, -2.7, -27.2, -21.2, -.3, 2.4)
        kiste(g, 'FStahl', -4.9, -3.3, -38.0, -28.2, -.2, 2.8)
        kiste(g, 'FZink', 4.0, 5.9, 4.6, 6.0, HALLE_O, HALLE_O + 2.3)
        return
    kiste(g, 'FContainer', -5.1, -2.7, -27.2, -21.2, -.15, 2.45, rippen=True)
    kiste(g, 'FContainer', -3.2, -.35, -12.6, -9.6, -.15, 2.45)
    # Tür des Schaltschranks und Dachkante
    w = Wand([(-3.2, -9.6), (-.35, -9.6)])
    if not lmlib.GROB:
        g.box(w, .85, 1.85, .0, 2.05, 0, .03, 'FTuer', faces='flrt', **N0)
        kiste(g, 'FKante', -3.28, -.27, -12.68, -9.52, 2.45, 2.62)
        w = Wand([(-5.1, -27.2), (-5.1, -21.2)])
        for a, b in ((.15, 1.35), (4.3, 5.3)):
            for i in range(12):
                g.box(w, a, b, .30 + .15 * i, .38 + .15 * i, 0, .035, 'FLuefter', faces='ftb', **N0)
        g.tube('FRost', [(-3.9, 2.4, -26.2), (-3.9, 2.95, -26.2), (-3.9, 3.05, -25.9), (-3.9, 3.05, -24.6), (-3.9, 2.95, -24.3), (-3.9, 2.4, -24.3)], .13, 10, **N0)
    # Rückkühler: zwei Gestelle mit Lüftern
    for z0, z1, n in ((-38.2, -32.4, 6), (-31.8, -28.4, 4)):
        for x in (-5.0, -3.4):
            for i in range(n + 1):
                z = z0 + (z1 - z0) * i / n
                stab(g, 'FStahl', (x, -.4, z), (x, 2.95, z), .04, 4)
            for y in (.15, 1.45, 2.90):
                stab(g, 'FStahl', (x, y, z0), (x, y, z1), .04, 4)
        w = Wand([(-4.75, z0), (-4.75, z1)])
        for i in range(n):
            s = w.L * (i + .5) / n
            for y in (.80, 2.10):
                kiste(g, 'FKante', -4.75, -4.15, z0 + s - .42, z0 + s + .42, y - .45, y + .45)
                if not lmlib.GROB:
                    g.scheibe(w, s, y, [(.38, .0), (.38, .05), (.34, .05), (.34, .012), (.0, .012)], 18, 'FLuefter', **N0)
                    g.scheibe(w, s, y, [(.10, .03), (.09, .055), (0, .055)], 10, 'FStahl', **N0)
    # Kanal am Schaft hinauf zum Dach, Geräte auf dem Vordach
    x, z = pol(R0 + .42, 168)
    kiste(g, 'FZink', x - .45, x + .45, z - .38, z + .38, .9, HALLE_O + 1.35)
    kiste(g, 'FZink', x, x + 2.6, z - .38, z + .38, HALLE_O + .55, HALLE_O + 1.45)
    kiste(g, 'FZink', x + 2.6, x + 3.3, z - .7, z + .7, HALLE_O + .05, HALLE_O + 2.05)
    kiste(g, 'FZink', x + 3.5, x + 5.3, z - .9, z + .7, HALLE_O + .05, HALLE_O + 2.2, luft=True)
    kiste(g, 'FKante', x + 3.4, x + 5.4, z - 1.0, z + .8, HALLE_O + 2.2, HALLE_O + 2.35)
    kiste(g, 'FZink', x + .2, x + 2.4, z + .1, z + 1.3, .15, 1.75)
    kiste(g, 'FMauer', x - .6, x + 2.7, z - .1, z + 1.6, -.6, .15)
    if lmlib.GROB:
        return
    # Rohrgeländer auf dem Vordach, Sperrpfosten, Kiesstreifen mit Bord
    R = [(3.95, 9.5), (9.95, 7.4), (8.6, 3.75)]
    for a, b in zip(R[:-1], R[1:]):
        w = Wand([a, b])
        n = max(1, int(round(w.L / 1.9)))
        for i in range(n + 1):
            x, z = w.xz(w.L * i / n)
            stab(g, 'FGelHell', (x, HALLE_O, z), (x, HALLE_O + 1.05, z), .022, 5)
        for h in (.55, 1.05):
            stab(g, 'FGelHell', (a[0], HALLE_O + h, a[1]), (b[0], HALLE_O + h, b[1]), .022, 5)
    for x, z in ((-6.0, -28.0), (-5.9, -19.6), (-4.3, -8.6)):
        for i in range(8):
            y = -.45 + .19 * i
            g.lathe('FRot' if i % 2 else 'FWeiss', (x, z), [(.055, y), (.055, y + .19)], 10, **N0)
        g.lathe('FWeiss', (x, z), [(.055, 1.07), (.0, 1.10)], 10, **N0)
    A = np.radians(np.linspace(190, 338, 26))
    for r0, r1, y, m in ((R0 - .05, 5.80, .07, 'FSplitt'), (5.80, 5.92, .12, 'FBord')):
        V = np.stack([np.outer(np.sin(A), [r0, r1]), np.full((26, 2), y), np.outer(-np.cos(A), [r0, r1])], -1)
        N = np.zeros_like(V)
        N[..., 1] = 1
        g.grid(m, V, N, np.stack([V[..., 0], V[..., 2]], -1), **N0)
    w = Wand([pol(5.92, a) for a in np.linspace(338, 190, 26)])
    umlauf(g, w, -.35, .12, 0, 'FBord', **N0)
    # Funkmast an der Nordwestecke
    x, z = -4.6, -44.6
    g.tube('FRost', [(x, -.8, z), (x, 14.5, z)], .13, 10, **N0)
    for s in (-.18, .18):
        stab(g, 'FStahl', (x + s, 0, z - .25), (x + s, 14.0, z - .25), .018, 4)
    for i in range(46):
        stab(g, 'FStahl', (x - .18, .3 + .3 * i, z - .25), (x + .18, .3 + .3 * i, z - .25), .01, 3)
    for y in (10.2, 14.0):
        stab(g, 'FStahl', (x, y, z), (x + .9, y + 1.1, z + 1.1), .04, 5)


def kiste(g, mat, x0, x1, z0, z1, y0, y1, rippen=False, luft=False):
    w = Wand([(x0, z1), (x1, z1), (x1, z0), (x0, z0), (x0, z1)])
    umlauf(g, w, y0, y1, 0, mat, **N0)
    deck(g, mat, [(x0, z0), (x0, z1), (x1, z1), (x1, z0)], y1)
    if lmlib.GROB:
        return
    if rippen:                                            # Sicken des Containers
        for a, b in zip(w.c[:-1], w.c[1:]):
            n = int((b - a) / .28)
            for i in range(n):
                s = a + (b - a) * (i + .5) / n
                g.box(w, s - .07, s + .07, y0 + .15, y1 - .15, 0, .025, mat, faces='flrtb', **N0)
    if luft:
        for a, b in zip(w.c[:-1], w.c[1:]):
            for i in range(int((y1 - y0 - .3) / .11)):
                y = y0 + .15 + .11 * i
                g.box(w, a + .12, b - .12, y, y + .05, 0, .03, mat, faces='ftb', **N0)


def bau():
    g = Geo()
    techbau(g)
    halle(g)
    geraete(g)
    if not lmlib.GROB:
        g.kol([NW, SW, SO, NO], -2.0, OBEN)
        g.kol([(.45, -19.5), (.03, -4.9), (4.0, 3.05), (8.55, 2.15), (25.35, -3.10), (27.39, -19.32)], -2.0, HALLE_O)
        g.kol([(25.77, -19.3), (25.77, -1.39), (28.48, 12.48), (35.58, 10.92), (29.71, -19.18)], -2.0, HALLE_O)
        g.kol([(4.1, 3.2), (4.19, 9.88), (10.33, 7.66), (8.97, 3.89)], HALLE_O - .5, HALLE_O)
        for x0, x1, z0, z1, y1 in ((-5.1, -2.7, -27.2, -21.2, 2.45), (-3.2, -.35, -12.6, -9.6, 2.6), (-5.0, -3.4, -38.2, -28.4, 2.95), (1.4, 3.6, 5.3, 7.0, 1.75), (8.87, 9.23, 6.57, 6.93, 3.5)):
            g.kol([(x0, z0), (x0, z1), (x1, z1), (x1, z0)], -1.0, y1)
    return g


def strahler():
    return []
