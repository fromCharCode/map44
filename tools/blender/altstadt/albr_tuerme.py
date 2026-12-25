"""Schloss Albrechtsberg: die beiden niedrigen Eckbauten mit Dachterrassen und die zwei Aussichtstürme.

Die Ostseite ist nach Fotos gegliedert (drei Portale über der Osttreppe), die Westseite nach einem Foto mit verdecktem Unterteil.
"""
import math
import numpy as np
import lmlib
from lmlib import *
from stadtlib import *
from albertinumlib import maeander
from johanneum import volutenkonsole
from lingnerlib import urne
from albrlib import *
from albrlib import _an_ as _an

INFO = {"file": "albr_tuerme.glb", "x": OX, "z": OZ, "y": OY, "yaw": -GRAD, "teilhoehe": 45.0, "zelle": 60.0, "boden": -1.0,
        "notes": "Schloss Albrechtsberg, Eckbauten und Türme: Grundriss LoD2, Höhen aus Fotoausgleich und Befliegung."}
ANSICHTEN = {
    'ost': _an((68, 6.4, 0), (26, 15.5, 0), 48, (110, 38)), 'ostnah': _an((41, 8.0, 7), (26, 9.6, 0), 60, (120, 40)), 'turm': _an((58, 9, -8), (24, 28, 0), 26, (110, 40)),
    'elbe': _an((36, 2, 46), (23, 13, 4), 46, (205, 40)), 'nord': _an((30, 1, -40), (23, 13, -4), 46, (35, 40)), 'west': _an((-62, 2, 10), (-24, 15, 0), 50, (250, 40)), 'terrasse': _an((38, 24, 20), (22, 14, 3), 46, (150, 45)),
}
ZT = 6.12                                                           # Achsen der äußeren Portale
YO = 6.25                                                           # Podest vor der Ostseite
MB, TG, TP = 24.50, 25.05, 26.35                                    # Mäanderband, Turmgesims, Fuß der Aussichtsgeschosse
KA, TT = 30.92, 32.10                                               # Kapitelle und Traufe der Türme


def umriss(q):
    """Außenkante eines Eckbaus samt Turm, von außen gesehen links nach rechts"""
    P = [(XH, ZE), (XE, ZE), (XE, TZ), (XT, TZ), (XT, -TZ), (XE, -TZ), (XE, ZF), (XH, ZF)]
    return P if q > 0 else [(-x, z) for x, z in P][::-1]


def turmring(q):
    a, b = (TI, XT) if q > 0 else (-XT, -TI)
    return [(a, TZ), (b, TZ), (b, -TZ), (a, -TZ)]


def rauten(g, w, s, br, y0, y1, dep=.22, d=0.0, frame=None, sill=False):
    """dunkles Eisenfenster mit Raute im Sprossenkreuz"""
    o = Op(s, br, y0, y1)
    g.fenster(w, o, dep, d=d, frame=frame, cols=1, rows=1, bar=.03, rahmen=.05, glas='GlasHaus', holz='Eisen', sill=sill, age=.5, ash=0)
    if lmlib.GROB:
        return o
    vor, f = nah(g), d - dep + .03
    r, m = br * .24, y0 + (y1 - y0) * .62
    L = [((s, y0), (s, m - r)), ((s, m + r), (s, y1)), ((o.a, m), (s - r, m)), ((s + r, m), (o.b, m)), ((o.a, y0 + (y1 - y0) * .30), (o.b, y0 + (y1 - y0) * .30))]
    R = [(s, m - r), (s + r, m), (s, m + r), (s - r, m)]
    for a, b in L + list(zip(R, R[1:] + R[:1])):
        g.tube('Eisen', [raum(w, *a, f), raum(w, *b, f)], .018, 4, **k(0))
    g.grp = vor
    return o


# ---------------------------------------------------------------- Eckbauten
def eckbau(g, q):
    P = umriss(q)
    for a, b in zip(P, P[1:]):
        w = Wand([a, b])
        nx, nz = w.n[0]
        ost = nx > .9 and q > 0
        turm = abs(a[0]) > XE + .1 and abs(b[0]) > XE + .1
        if abs(nz) > .9 and w.L < 1:                                # schmale Seiten des Turmvorsprungs
            g.rect(w, 0, w.L, -1.0, CT, 0, ST, **k(.5, 1.0))
            continue
        if ost:
            ostwand(g, w, turm)
            continue
        y0 = .4 if nz > .9 else -.8 if nz < -.9 else -1.0
        s = w.L / 2 if turm else abs(w.p[0][0] - q * 22.55) if abs(nz) > .9 else abs(abs(w.p[0][1]) - ZT)
        eg, og = [], []
        if q > 0 and nz < -.9:                                      # Durchfahrt zur Vorfahrt
            o = Op(w.L / 2, 3.0, y0, 3.35, 'arch')
            durchfahrt_(g, w, o)
            eg.append(o)
        elif q > 0 and nz > .9:                                     # Bogentür zur Elbseite
            o = Op(s, 1.62, .42, 3.65, 'arch')
            g.fenster(w, o, .34, frame=None, cols=2, rows=1, bar=.06, rahmen=.10, glas='GlasHaus', holz='TuerRot', age=.45, ash=0)
            if not lmlib.FLACH:
                for e in (-1, 1):
                    g.box(w, s + e * .385 - .36, s + e * .385 + .36, .44, 2.2, -.32, -.27, 'TuerRot', faces='ftlr', **k(0))
                g.box(w, o.a, o.b, 3.55, 3.70, -.32, -.24, 'TuerRot', faces='ftb', **k(0))
            keilsteine(g, w, o, breit=.42, d=.03, n=9, schluss=.10, mat=ST, **k(.45))
            eg.append(o)
        else:
            br = 1.86 if turm else 1.10
            eg += [fe(g, w, s, br, E0, E1, cols=2 if br < 1.5 else 3, rows=2, dep=.24, frame=[(.14, 0), (.14, .035), (0, .035)], laden=.60 if nz > .9 else 0), keller(g, w, s, y0=.92 if y0 > 0 else .45, y1=1.58 if y0 > 0 else 1.10)]
        br = 1.86 if turm else 1.16
        og.append(fe(g, w, s, br, F0, F1 + .12, cols=2 if br < 1.5 else 3, rows=3, dep=.28))
        verdachung(g, w, s, br, F1 + .12)
        sockel(g, w, 0, w.L, y0, eg)
        g.panel(w, 0, w.L, SO, GU - .28, [o for o in eg if o.top > SO], mat=NU, age=.45, ash=1.0)
        lochwand(g, w, 0, w.L, GU - .28, CT - .5, og, mat=ST, age=.44, ash=1.0)
    if q > 0:                                                       # Gurtgesims endet am Podest der Ostseite
        gurtgesims(g, P[:2] + [(XE, ZE - .9)])
        gurtgesims(g, [(XE, ZF + .9)] + P[-2:])
    else:
        gurtgesims(g, P)
    terrassengesims(g, P)
    terrasse(g, q, P)


def durchfahrt_(g, w, o):
    """offene Tordurchfahrt im nordöstlichen Eckbau: Keilsteinbogen, Tonne, hinten eine Treppentür"""
    keilsteine(g, w, o, breit=.55, d=.03, n=11, schluss=.24, mat=ST, **k(.45))
    t = 5.6
    K = [(o.a, o.y0), (o.a, o.y1)] + [(o.c - o.w / 2 * math.cos(a), o.y1 + o.w / 2 * math.sin(a)) for a in np.linspace(0, math.pi, 13)[1:-1]] + [(o.b, o.y1), (o.b, o.y0)]
    mi = (o.c, o.y1)
    for (s0, y0), (s1, y1) in zip(K, K[1:]):
        m = np.array([mi[0] - (s0 + s1) / 2, (0 if y0 < o.y1 - .01 and y1 < o.y1 - .01 or abs(y1 - y0) > 1 else mi[1] - (y0 + y1) / 2)])
        m = m / max(1e-6, np.linalg.norm(m))
        g.poly(ST, [raum(w, s0, y0, 0), raum(w, s1, y1, 0), raum(w, s1, y1, -t), raum(w, s0, y0, -t)], n=(w.t[0][0] * m[0], m[1], w.t[0][1] * m[0]), **k(.55))
    h = Wand([w.xz(o.a - .3, -t), w.xz(o.b + .3, -t)])
    p = Op(h.L / 2, 1.5, o.y0, 1.9)
    g.fenster(h, p, .12, frame=[(.16, 0), (.16, .04), (0, .04)], cols=2, rows=1, rahmen=.10, bar=.06, glas='GlasHaus', holz='TuerHolz', age=.5, ash=0)
    g.panel(h, 0, h.L, o.y0, o.top + .2, [p], mat='PutzCreme', age=.5, ash=0)
    g.poly('Platten', [raum(w, o.a, o.y0 + .02, .1), raum(w, o.b, o.y0 + .02, .1), raum(w, o.b, o.y0 + .02, -t), raum(w, o.a, o.y0 + .02, -t)], n=(0, 1, 0), **k(.6))


def ostwand(g, w, turm):
    """Ostseite über dem Podest: Portale mit Rosettenrahmen, das mittlere unter einem Säulenvorbau"""
    s = w.L / 2 if turm else abs(abs(w.p[0][1]) - ZT)
    y0, y1, br = 6.75, 10.30 if turm else 10.10, 1.66
    o = Op(s, br, y0, y1)
    g.fenster(w, o, .55, frame=[(.40, 0), (.40, .06), (.34, .09), (.31, .05), (.07, .05), (.04, .08), (0, .08)], cols=1, rows=1, rahmen=.08, glas='TuerHolz', holz='TuerHolz', sill=False, age=.42, ash=0)
    if not lmlib.GROB:
        vor = nah(g)
        n = 16
        for i in range(n):                                          # Rosettenkranz im Rahmen
            y = y0 + .12 + (y1 + .19 - y0 - .12) * i / (n - 1)
            for e in (-1, 1):
                g.scheibe(w, s + e * (br / 2 + .19), y, [(.062, .05), (.05, .085), (0, .095)], 7, **k(.5))
        for i in range(1, 8):
            g.scheibe(w, s - br / 2 - .19 + (br + .38) * i / 8, y1 + .19, [(.062, .05), (.05, .085), (0, .095)], 7, **k(.5))
        for i in range(12):                                         # Türblatt mit waagerechten Leisten
            y = y0 + .15 + (y1 - y0 - .2) * i / 12
            g.box(w, o.a + .06, o.b - .06, y, y + .05, -.55, -.52, 'TuerHolz', faces='ftb', **k(.4))
        g.grp = vor
    g.panel(w, 0, w.L, -1.0, CT - .5, [o], mat=ST, age=.44, ash=1.0)
    for a, b in ((0, o.a - .42), (o.b + .42, w.L)):
        g.sweep(ST, [(a, 0), (b, 0)], [(.10, 5.6), (.10, 6.72), (.05, 6.82), (0, 6.88)], w=w, caps=True, smooth=False, **k(.62))
    if turm:
        for e in (-1, 1):
            korinthisch(g, w, s + e * 1.55, 1.45, .235, y0, 10.90, n=20)
            g.pilaster(w, s + e * 1.55, .46, .10, y0, 10.90, hb=.22, hc=.42, cap=False, **k(.45))
        dreiecksgiebel(g, w, s, 1.86, 10.90, 1.70, aus=.34, d=1.72, geb=.62, akro=0, alt=.45)
        g.box(w, s - 1.84, s + 1.84, 10.88, 10.90, 0, 1.71, faces='b', **k(.6))
        for i in range(3):                                          # Stufen auf ganzer Breite des Vorbaus
            t = 2.75 - .36 * i
            g.box(w, s - 2.55 + .36 * i * .8, s + 2.55 - .36 * i * .8, YO - .05 + (.55 if i == 2 else .167 * i + .05) - (.0 if i == 2 else 0), YO + .167 * (i + 1), 0, t, faces='flrt', **k(.65))
    else:
        g.sweep(ST, [(s - 1.62, 0), (s + 1.62, 0)], [(0, 10.78), (.06, 10.80), (.09, 10.92), (.34, 10.96), (.34, 11.10), (.42, 11.20), (.42, 11.25), (0, 11.32)], w=w, caps=True, smooth=False, **k(.6))
        zahnreihe(g, w, s - 1.56, s + 1.56, 10.83, 10.92, .06, .15, .11)
        g.rect(w, s - 1.24, s + 1.24, 10.48, 10.80, .05, ST, **k(.4))
        for e in (-1, 1):
            volutenkonsole(g, w, s + e * 1.40, 9.75, 10.95, .20, .30, mat=ST, k=k(.5))
        g.scheibe(w, s, 10.64, [(.13, .05), (.12, .09), (.06, .07), (0, .12)], 12, **k(.5))
        for i in range(3):
            t = 1.35 - .36 * i
            g.box(w, s - 1.15, s + 1.15, YO + .167 * i - (.05 if i == 0 else 0), YO + .167 * (i + 1), 0, t, faces='flrt', **k(.65))
        for e in (-1, 1):
            kandelaber_(g, *w.xz(s + e * 1.42, 1.05), YO)


def kandelaber_(g, x, z, y):
    """gusseiserner Laternenmast auf Steinsockel"""
    w = Wand([(x - .24, z + .24), (x + .24, z + .24)])
    g.pfosten(w, .24, .44, y, .66, dep=.44, d=-.24, **k(.6))
    g.lathe('Eisen', (x, z), [(.12, y + .66), (.13, y + .74), (.07, y + .82), (.09, y + .98), (.045, y + 1.10), (.036, y + 1.9), (.055, y + 1.95), (.034, y + 2.0), (.028, y + 2.75), (.07, y + 2.82), (.03, y + 2.88)], 10, **k(0))
    r = lambda R, yy: [(x + R * math.cos(a), yy, z + R * math.sin(a)) for a in np.arange(4) * math.pi / 2 + math.pi / 4]
    u, o, p = r(.12, y + 2.92), r(.20, y + 3.38), r(.05, y + 3.62)
    for i in range(4):
        j = (i + 1) % 4
        m = np.array([u[i][0] + u[j][0] - 2 * x, 0, u[i][2] + u[j][2] - 2 * z])
        m = tuple(m / np.linalg.norm(m))
        g.poly('Milchglas', [u[i], u[j], o[j], o[i]], n=m, **k(0))
        g.poly('Eisen', [o[i], o[j], p[j], p[i]], n=(m[0], .8, m[2]), **k(0))
        g.tube('Eisen', [u[i], o[i]], .012, 4, **k(0))
        g.tube('Eisen', [o[i], o[j]], .016, 4, **k(0))
    g.lathe('Eisen', (x, z), [(.05, y + 3.60), (.03, y + 3.68), (.045, y + 3.74), (0, y + 3.84)], 8, **k(0))


def terrasse(g, q, P):
    """Dachterrasse mit Balustrade und Tonschalen auf den Ecken"""
    B, D, y = 13.02, -.24, 13.95
    f = lambda R: g.poly('Platten', [(x, 13.05, z) for x, z in R], n=(0, 1, 0), **k(.6))
    for z0, z1 in ((TZ - .02, ZE - .1), (ZF + .1, -TZ + .02)):
        f([(q * (XH - .02), z0), (q * (XE - .1), z0), (q * (XE - .1), z1), (q * (XH - .02), z1)])
    for a, b in zip(P, P[1:]):
        w = Wand([a, b])
        nx, nz = w.n[0]
        if w.L < 1 or abs(a[0]) > XE + .1 and abs(b[0]) > XE + .1:
            continue
        g.sweep(ST, [(0, 0), (w.L, 0)], [(-.02, CT + .02), (-.02, CT + .20), (-.46, CT + .20), (-.46, 13.03)], w=w, caps=True, smooth=False, **k(.6))
        ecke = 0 if abs(abs(a[0]) - XE) < .01 and abs(abs(a[1]) - TZ) > .1 else 1 if abs(abs(b[0]) - XE) < .01 and abs(abs(b[1]) - TZ) > .1 else None
        s = (.24, w.L - .24)[ecke]
        g.balustrade(w, .26 if ecke == 0 else 0, w.L - .26 if ecke == 1 else w.L, CT + .20, h=y - CT - .20, dep=.30, d=D, step=.29, r=.09, **k(.48))
        if abs(nz) > .9:
            g.pfosten(w, s, .52, CT + .18, y - CT - .16, dep=.52, d=D, **k(.55))
            x, z = w.xz(s, D)
            g.lathe('Ton', (x, z), [(.17, y + .02), (.17, y + .08), (.09, y + .13), (.10, y + .22), (.24, y + .34), (.33, y + .46), (.35, y + .52), (.31, y + .52), (.26, y + .40), (0, y + .36)], 14, **k(.4))


# ---------------------------------------------------------------- Türme
def turm(g, q):
    R = turmring(q)
    for i in range(4):
        w = Wand([R[i], R[(i + 1) % 4]])
        aussen, innen = w.n[0][0] * q > .9, w.n[0][0] * q < -.9
        c, L = w.L / 2, w.L
        ops = []
        y0 = 18.6 if innen else CT - .5
        if aussen:
            ops += aedikula_(g, w, c, q)
        if not innen:                                               # Rundfenster mit Speichen
            o = Op(c, .84, 19.03, 19.87, 'oval', n=20)
            g.fenster(w, o, .20, frame=[(.15, 0), (.15, .04), (.05, .05), (0, .02)], cols=1, rows=1, bar=.02, rahmen=.03, glas='GlasHaus', holz='Eisen', age=.45, ash=0)
            if not lmlib.GROB:
                vor = nah(g)
                for a in np.arange(8) * math.pi / 4:
                    g.tube(ST, [raum(w, c + .12 * math.cos(a), 19.45 + .12 * math.sin(a), -.10), raum(w, c + .41 * math.cos(a), 19.45 + .41 * math.sin(a), -.10)], .028, 5, **k(.4))
                g.scheibe(w, c, 19.45, [(.15, -.13), (.14, -.06), (.07, -.04), (0, -.06)], 12, **k(.4))
                g.grp = vor
            ops.append(o)
        for e in (-1, 1):
            ops.append(rauten(g, w, c + e * .65, .70, 21.45, 23.35))
        g.sweep(ST, [(c - 1.18, 21.30), (c - 1.18, 23.50), (c + 1.18, 23.50), (c + 1.18, 21.30)], [(.17, 0), (.17, .035), (0, .035), (0, 0)][::-1], w=w, plane='v', closed=True, smooth=False, **k(.40))
        lochwand(g, w, 0, L, y0, MB - .05, ops, mat=ST, age=.50, ash=1.0)
        aussicht(g, w)
        maeander(g, w, .15, L - .15, MB + .07, MB + .30, .03, .5)
    g.sweep(ST, R, [(0, MB - .06), (.05, MB - .04), (.05, MB + .02), (.03, MB + .04), (.03, MB + .34), (.08, MB + .36), (.10, MB + .40), (.28, MB + .44), (.30, TG - .04), (.30, TG), (0, TG + .04)], closed=True, smooth=False, **k(.55))
    g.sweep(ST, R, [(.05, TG), (.05, TG + .16), (0, TG + .20), (0, TP - .16), (.06, TP - .12), (.09, TP - .02), (-.10, TP + .01)], closed=True, smooth=False, **k(.5))
    # Gebälk, Zahnschnitt, weit ausladende Hängeplatte
    y = TT
    g.sweep(ST, R, [(-.02, KA), (.02, KA + .01), (.02, KA + .17), (.05, KA + .18), (.05, KA + .34), (.09, KA + .39), (.0, KA + .42), (.0, y - .52), (.05, y - .48), (.06, y - .32), (.16, y - .30), (.18, y - .26), (.56, y - .22), (.56, y - .10), (.62, y - .03), (.62, y), (-.1, y + .06)], closed=True, smooth=False, **k(.58))
    for w in seiten(R):
        zahnreihe(g, w, -.02, w.L + .02, y - .45, y - .32, .06, .145, .16)
    for i, w in enumerate(seiten(gehrung(R + R[:1], .54)[:4] if False else ring_aussen(R, .54))):
        palmettenreihe(g, w, y + .02, 0, 12, .50, .34, (1, 0))
    # flaches Zeltdach, Krone aus Blattwerk, Fahnenmast
    a = ring_aussen(R, .40)
    mx, mz = (R[0][0] + R[1][0]) / 2, 0.0
    for i in range(4):
        p, r = a[i], a[(i + 1) % 4]
        g.dach('ZinkDach', [(p[0], y + .06, p[1]), (r[0], y + .06, r[1]), (mx, y + .95, mz)], **k(.4))
    g.lathe(ST, (mx, mz), [(.62, y + .55), (.62, y + .80), (.52, y + .86), (.30, y + .95), (.24, y + 1.5), (.10, y + 1.6), (0, y + 1.62)], 12, **k(.3))
    for i in range(6):
        t = i * math.pi / 3
        g.fig('li_palmette', mx + .40 * math.sin(t), y + .78, mz + .40 * math.cos(t), math.degrees(t) + 180, .82)
    g.lathe('SprosseHell', (mx, mz), [(.075, y + 1.4), (.065, y + 5.0), (.035, 41.55), (.07, 41.62), (.07, 41.70), (0, 41.78)], 8, **k(0))


def ring_aussen(R, d):
    cx, cz = sum(p[0] for p in R) / 4, sum(p[1] for p in R) / 4
    return [(x + math.copysign(d, x - cx), z + math.copysign(d, z - cz)) for x, z in R]


def aedikula_(g, w, c, q):
    """Doppelfenster über der Dachterrasse; an der Ostseite mit Pilastern, Rosettenfries und Giebel, davor die Brüstung"""
    if q < 0:
        ops = [fe(g, w, c + e * .62, .92, 14.0, M1, cols=2, rows=2, dep=.24, frame=[(.14, 0), (.14, .04), (.03, .04), (0, .015)], sims=True) for e in (-1, 1)]
    else:
        ops = [rauten(g, w, c + e * .77, .92, 14.0, 15.92, dep=.26, frame=[(.09, 0), (.09, .03), (0, .03)]) for e in (-1, 1)]
        for e in (-1, 0, 1):
            g.pilaster(w, c + e * 1.52, .30, .09, 13.98, 16.02, hb=.12, hc=.30, **k(.42))
        dreiecksgiebel(g, w, c, 1.70, 16.02, 1.62, aus=.28, d=.10, geb=.66, akro=.92, fries=True)
    g.box(w, c - 1.95, c + 1.95, 13.90, 14.00, 0, .14, **k(.5))
    a, b = (c - 1.72, c + 1.72)
    for s0, s1 in ((0, a), (b, w.L)):
        g.box(w, s0, s1, CT, 13.80, 0, .08, faces='flrt', **k(.48))
        g.box(w, s0, s1, 13.80, 13.95, 0, .13, faces='flrtb', **k(.55))
    for e in (-1, 0, 1):
        g.box(w, c + e * 1.52 - .18, c + e * 1.52 + .18, CT, 13.93, 0, .10, faces='flr', **k(.45))
    for s0, s1 in ((c - 1.34, c - .18), (c + .18, c + 1.34)):
        g.balustrade(w, s0, s1, CT + .05, h=.92, dep=.16, d=.02, step=.24, r=.07, **k(.45))
    return ops


def aussicht(g, w):
    """Aussichtsgeschoss: Eckpilaster, Felder, hohes Bogenfenster, davor der kleine Balkon mit zwei Urnen"""
    L, c, r = w.L, w.L / 2, .82
    o = Op(c, 2 * r, TP, 29.0, 'arch')
    lochwand(g, w, 0, L, TG, KA + .05, [o], mat=ST, age=.42, ash=0)
    T = .42                                                         # Mauerstärke; innen offen, man sieht durch den Turm hindurch
    g.sweep(ST, o.contour(w.ds), [(0, 0), (0, -T)], w=w, plane='v', closed=False, **k(.5))
    v = Wand([w.xz(L - T, -T), w.xz(T, -T)])
    p = Op(v.L / 2, 2 * r, TP, 29.0, 'arch')
    g.panel(v, 0, v.L, TP, KA + .05, [p], mat='PutzCreme', age=.45, ash=0)
    f = -.22
    if not lmlib.FLACH:
        for x in (-r + .03, 0, r - .03):
            g.box(w, c + x - .03, c + x + .03, TP, 29.0 if x else 29.78, f - .03, f + .03, 'SprosseHell', faces='flr', **k(0))
        g.sweep('SprosseHell', [(c + (r - .03) * math.cos(a), 29.0 + (r - .03) * math.sin(a)) for a in np.linspace(math.pi, 0, 15)], [(-.03, f - .03), (-.03, f + .03), (.03, f + .03)], w=w, plane='v', **k(0))
        for y in (TP + .62, TP + 1.32, TP + 1.98, 29.0):
            g.box(w, c - r, c + r, y - .025, y + .025, f - .02, f + .03, 'SprosseHell', faces='ftb', **k(0))
    if not lmlib.GROB:
        vor = nah(g)
        for x in (-r / 2, r / 2):
            g.box(w, c + x - .014, c + x + .014, TP, 29.0, f - .01, f + .02, 'SprosseHell', faces='flr', **k(0))
        for a in (.25, .75):
            g.tube('SprosseHell', [raum(w, c, 29.0, f), raum(w, c + .8 * math.cos(math.pi * a), 29.0 + .8 * math.sin(math.pi * a), f)], .016, 4, **k(0))
        g.scheibe(w, c, 29.0, [(.15, f), (.15, f + .05), (.08, f + .05), (.07, f)], 14, 'SprosseHell', **k(0))
        g.grp = vor
    # Pfeiler und Bogen
    bogenring_(g, w, o, br=.24, alt=.4, schluss=False)
    for e in (-1, 1):
        g.box(w, c + e * (r + .14) - .14, c + e * (r + .14) + .14, TP, 28.80, 0, .05, faces='flr', **k(.4))
        g.scheibe(w, c + e * .95, 30.05, [(.15, .02), (.15, .05), (.11, .06), (.08, .03), (.03, .03), (0, .07)], 12, **k(.5))
        rahmenfeld(g, w, c + e * 1.72, 27.62, .62, 2.30, 0, alt=.45)
        rahmenfeld(g, w, c + e * 1.72, 29.76, .62, 1.50, 0, alt=.45)
        s = .30 if e < 0 else L - .30
        ch = [(s - .27, 0), (s + .27, 0)]
        g.pilaster(w, s, .52, .10, TP, KA, hb=.20, hc=.62, **k(.42))
        g.box(w, s - .34, s + .34, TG + .18, TP - .14, 0, .07, faces='flr', **k(.45))
        rahmenfeld(g, w, s, (TG + TP) / 2 + .02, .40, .62, .07, alt=.5)
        rahmenfeld(g, w, c + e * 1.80, (TG + TP) / 2 + .02, .62, .62, 0, alt=.5)
    g.sweep(ST, [(c - 1.28, 0), (c - 1.28, .05), (c + 1.28, .05), (c + 1.28, 0)], [(0, 30.42), (.03, 30.44), (.05, 30.52), (.12, 30.56), (.13, 30.62), (0, 30.66)], w=w, caps=False, smooth=False, **k(.5))
    # Balkon auf zwei Konsolen vor dem Mäanderband
    e, vor_ = 1.42, .66
    U = [(c - e, 0), (c - e, vor_), (c + e, vor_), (c + e, 0)]
    g.sweep(ST, U, [(-.10, TG - .12), (0, TG - .10), (.03, TG - .02), (.09, TG + .04), (.09, TG + .10), (-.15, TG + .13)], w=w, smooth=False, **k(.5))
    g.box(w, c - e, c + e, TG - .12, TG + .12, 0, vor_, faces='tb', **k(.6))
    for q in (-1, 1):
        volutenkonsole(g, w, c + q * 1.02, MB - .06, TG - .11, .36, vor_ - .10, mat=ST, k=k(.5))
        g.pfosten(w, c + q * 1.12, .46, TG + .10, TP - TG - .06, dep=.42, d=vor_ - .24, **k(.45))
        x, z = w.xz(c + q * 1.12, vor_ - .24)
        urne(g, x, z, TP + .04, .82)
        s = Wand([w.xz(c + q * 1.12, 0), w.xz(c + q * 1.12, vor_ - .45)][::-q])
        g.rect(s, 0, s.L, TG + .1, TP, .20, ST, **k(.5))
    g.balustrade(w, c - .89, c + .89, TG + .11, h=TP - TG - .08, dep=.24, d=vor_ - .22, step=.25, r=.085, **k(.42))


def innen(g, q):
    """Boden und Decke der Aussichtsgeschosse"""
    a, b = (TI, XT) if q > 0 else (-XT, -TI)
    R = [(a + .3, TZ - .3), (b - .3, TZ - .3), (b - .3, -TZ + .3), (a + .3, -TZ + .3)]
    g.poly('Platten', [(x, TP + .01, z) for x, z in R], n=(0, 1, 0), **k(.5))
    g.poly('PutzCreme', [(x, KA, z) for x, z in R], n=(0, -1, 0), **k(.4))


def kollision(g):
    f = lambda P: P if flaeche2(P) < 0 else P[::-1]
    for q in (-1, 1):
        P = umriss(q)
        if q < 0:
            g.kol(f(P), -1.0, 13.05)
        else:                                                       # die Durchfahrt bleibt begehbar
            g.kol(f([(XH, ZE), (XE, ZE), (XE, ZF + 5.6), (XH, ZF + 5.6)]), -1.0, 13.05)
            for x0, x1 in ((XH, 21.29), (24.29, XE)):
                g.kol(f([(x0, ZF + 5.6), (x1, ZF + 5.6), (x1, ZF), (x0, ZF)]), -1.0, 13.05)
        g.kol(f(turmring(q)), -1.0, TT)
    for z in (-ZT, 0, ZT):                                          # Schwellen der Ostportale als Rampe
        b, t = (2.5, 2.75) if z == 0 else (1.15, 1.35)
        x = XT if z == 0 else XE
        A = [(x + t, YO, z + b), (x + t, YO, z - b), (x + t - .72, 6.75, z - b), (x + t - .72, 6.75, z + b), (x, 6.75, z - b), (x, 6.75, z + b)]
        g.col.extend([A[i] for i in (0, 1, 2, 0, 2, 3, 3, 2, 4, 3, 4, 5)])


def bau():
    g = Geo()
    for q in (-1, 1):
        eckbau(g, q)
        turm(g, q)
        innen(g, q)
    kollision(g)
    return g


def strahler():
    return [((x, 27.0, 0), 30) for x in (-23.15, 23.15)] + [((XE + 2.6, YO + 3.2, z), 25) for z in (-ZT, ZT)]
