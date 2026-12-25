"""Kronentor des Zwingers.

Maße aus einem fast entzerrungsfreien Frontfoto über den ganzen Hof (134 m Abstand), geeicht an Hofboden und Terrasse (8,75 m) und
an den Fensterachsen der Langgalerie; die Höhe der Spitze (30,3 m) stimmt mit dem LoD2-Dach überein. Säulenstellung aus dem Frontfoto vom Graben und einem schrägen Hoffoto:
Die Paare am Bogen stehen gut einen halben Meter vor den übrigen Säulen, der äußerste Vorsprung folgt dem LoD2-Umriss.
Lokale Achsen: x entlang der Galerie, -z zum Graben, +z zum Hof.
"""
import math

import numpy as np

import lmlib
from figuren_fein import KUPPEL, KUPPEL_ECKE
from lmlib import *
from zwinger_terrassen import laterne

E0, E1, TER = 7.45, 8.75, 8.75
BODEN, BAL = 9.22, 10.10                    # Belag der Dachterrasse und Handlauf wie an den Galerien
X0, Z0 = 67.6, 48.2
HB, TZ = 6.8, 3.95                          # halbe Breite und Tiefe des Erdgeschosses in der Wandflucht
GAL = 3.4                                   # Wandflucht der Langgalerie
BOGEN = 3.15
PAAR, EINZEL = (2.04, 2.67), (3.67, 6.38)   # Säulenachsen: Paar am Bogen, einzeln zu Seiten der Nische
VP, VE = .97, .48                           # Abstand dieser Achsen von der Wand
RS = .235                                   # Säulenhalbmesser
NISCHE = 5.0
RUSS = 1.0                                  # Alter der Gesimsoberseiten, Brüstungen und Giebelrücken: fast schwarz
YS, YK, YG, YA = 10.05, 14.35, 15.55, 17.35  # Sockel, Säulenkopf, Gebälk und Attika des Obergeschosses


def T(x, z):
    return X0 - z, Z0 + x


def W(*p):
    return Wand([T(*q) for q in p])


def ringsum(g, R, y0, y1):
    """Kollisionsblock, Umlaufsinn egal"""
    g.kol(R if sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(R, R[1:] + R[:1])) < 0 else R[::-1], y0, y1)


def gebaelk(g, linie, y0, y1, aus):
    """Gebälk in zwei Zügen: Architrav und Fries bleiben hell, das Kranzgesims ist verrußt"""
    pr = profil_gebaelk(y0, y1, aus)
    j = next(i for i, p in enumerate(pr) if p[0] >= .30 * aus - 1e-6 and p[1] > y0 + .58 * (y1 - y0))
    g.sweep('Stone', linie, pr[:j + 1], ash=0, age=.34)
    g.sweep('Stone', linie, pr[j:], ash=0, age=.86)


def viertelgiebel(g, w, s0, y0, s1, y1, bauch, d=.95):
    """gesprengtes Segmentgiebelstück von (s0, y0) nach (s1, y1), nach oben gewölbt, mit Zahnschnitt und gefülltem Zwickel"""
    t = np.linspace(0, 1, 12)
    S = s0 + (s1 - s0) * t
    Y = y0 + (y1 - y0) * t + bauch * np.sin(t * math.pi)
    P = list(zip(S, Y))
    l = P if s0 < s1 else P[::-1]
    g.sweep('Stone', l, [(.34, -.3), (.34, d), (.28, d + .07), (.18, d + .05), (.12, d - .08), (.03, d - .12), (0, d - .30), (0, -.3)], w=w, plane='v', caps=True, ash=0, age=.95)
    o = np.argsort(S)
    g.between(w, S[o], np.full(12, min(y0, y1) - .02), Y[o] + .02, d - .34, ash=0, age=.4)
    for q in np.linspace(.06, .94, 9):
        a, b = np.interp(q, t, S), np.interp(q, t, Y)
        g.box(w, a - .06, a + .06, b - .15, b + .02, d - .32, d - .16, 'Stone', faces='flrb', ash=0, age=.5)
    # Kopfstück am freien Ende
    e = P[-1] if y1 > y0 else P[0]
    r = .20
    q = 1 if (s1 > s0) == (y1 > y0) else -1
    g.scheibe(w, e[0] + q * .06, e[1] + .14, [(r, -.2), (r, d + .06), (r * .66, d + .08), (r * .5, d), (r * .2, d + .08), (0, d + .09)], 14, ash=0, age=.6)


def bandbruestung(g, w, s0, s1, y0, h, d):
    """geschlossene Brüstung über den Nischen: dunkle Platte, davor Bänder, die sich in kleinen Ringen treffen"""
    ya, yb = y0 + .20 * h, y0 + .80 * h
    for a, b, o in ((y0, ya, .17), (yb, y0 + h, .20)):
        g.box(w, s0, s1, a, b, d - o, d + o, 'Stone', faces='ftb', ash=0, age=RUSS)
        r = Wand([w.xz(s1, d - o), w.xz(s0, d - o)])
        g.rect(r, 0, r.L, a, b, 0, 'Stone', ash=0, age=RUSS)
    g.rect(w, s0, s1, ya, yb, d + .06, 'Stone', ash=0, age=.92)
    r = Wand([w.xz(s1, d - .06), w.xz(s0, d - .06)])
    g.rect(r, 0, r.L, ya, yb, 0, 'Stone', ash=0, age=.9)
    if lmlib.GROB:
        return
    alt, g.grp = g.grp, 'nah'
    n = max(1, int(round((s1 - s0) / .31)))
    p, m, hh = (s1 - s0) / n, (ya + yb) / 2, (yb - ya) / 2
    pkt = lambda s, y: (w.xz(s, d + .075)[0], y, w.xz(s, d + .075)[1])
    k = dict(ash=0, age=.38)
    for i in range(n + 1):
        s = s0 + p * i
        for e in (-1, 1):
            t = np.linspace(-1, 1, 7)
            c = [(s + e * (.036 + (p * .5 - .05) * abs(q) ** 1.4), m + hh * q) for q in t]
            c = [q for q in c if s0 <= q[0] <= s1]
            if len(c) > 1:
                for u in ([q for q in c if q[1] <= m], [q for q in c if q[1] >= m]):
                    if len(u) > 1:
                        g.tube('Stone', [pkt(*q) for q in u], .021, 4, **k)
        if 0 < i < n:
            g.scheibe(w, s, m, [(.058, d + .05), (.056, d + .105), (.028, d + .105), (.024, d + .07), (0, d + .07)], 10, ash=0, age=.38)
        if i < n:
            # kleine Schnecke am Fuß und Blattzunge am Kopf jedes Felds
            c = s + p / 2
            g.tube('Stone', [pkt(c + .05 * math.cos(a), m - hh * .55 + .045 * math.sin(a)) for a in np.linspace(.3, 5.2, 7)], .016, 4, **k)
            q = w.xz(c, d + .07)
            nn = np.array(w.xz(c, 1.0)) - np.array(w.xz(c, 0.0))
            g.leaf((q[0], yb - .015, q[1]), np.array([nn[0], 0, nn[1]]), np.array([0, -1.0, 0]), hh * .55, .13, .05, 'Stone', **k)
    g.grp = alt


def laubfeld(g, w, s, y, d, b=.34, h=.40):
    """Pfostenfeld: Rahmen, darin ein Büschel Laub"""
    for u, v, a, e in ((-b / 2, b / 2, h / 2 - .035, h / 2), (-b / 2, b / 2, -h / 2, -h / 2 + .035), (-b / 2, -b / 2 + .035, -h / 2, h / 2), (b / 2 - .035, b / 2, -h / 2, h / 2)):
        g.box(w, s + u, s + v, y + a, y + e, d, d + .022, 'Stone', faces='flrtb', ash=0, age=.45)
    if lmlib.GROB:
        return
    alt, g.grp = g.grp, 'nah'
    x, z = w.xz(s, d + .005)
    nn = np.array(w.xz(s, 1.0)) - np.array(w.xz(s, 0.0))
    aus, laengs = np.array([nn[0], 0, nn[1]]), np.array([-nn[1], 0, nn[0]])
    for i in range(7):
        a = 2 * math.pi * i / 7 + .4
        auf = np.array([0, math.sin(a), 0]) + laengs * math.cos(a)
        g.leaf((x, y, z), aus, auf, .145 if i % 2 else .17, .10, .05, 'Stone', ash=0, age=.62)
    g.grp = alt


def stirn(self, sg):
    """Erdgeschossfront zum Graben (sg = -1) oder zum Hof (sg = 1)"""
    g = self.g
    w = W((HB, -TZ), (-HB, -TZ)) if sg < 0 else W((-HB, TZ), (HB, TZ))
    m = HB
    o = Op(m, BOGEN, .02, 6.05, 'arch', n=24)
    g.age, g.ash = .24, 0.0
    g.fenster(w, o, 1.1, frame=[(.27, 0), (.27, .16), (.21, .22), (.15, .22), (.12, .12), (.03, .12), (0, .05)], glas=None)
    for q in (-1, 1):
        # Kämpfer
        g.sweep('Stone', [(m + q * BOGEN / 2, -.9), (m + q * BOGEN / 2, .16), (m + q * (BOGEN / 2 + .28), .16)][::q], [(0, 5.78), (.05, 5.80), (.05, 5.92), (.12, 5.98), (.12, 6.06), (0, 6.08)], w=w, ash=0, age=.45)
    ops = [o]
    for q in (-1, 1):
        c = m + q * NISCHE
        on = Op(c, 1.22, 3.05, 5.80, 'arch', n=16)
        g.age = .30
        g.nische(w, on, .72, ash=0)
        g.sweep('Stone', on.contour(), [(.22, 0), (.22, .09), (.12, .13), (0, .06), (0, -.02)], w=w, plane='v', ash=0)
        ops.append(on)
        # Statue auf Postament mit Muschelwerk, Maske mit Tuch über der Nische
        g.sweep('Stone', [w.xz(c - .46, -.55), w.xz(c - .46, .26), w.xz(c + .46, .26), w.xz(c + .46, -.55)], [(.06, 3.03), (.06, 3.22), (0, 3.28), (-.02, 3.62), (.05, 3.72), (.07, 3.84), (-.4, 3.86)], ash=0, age=.4)
        x, z = w.xz(c, .24)
        g.fig('kartusche', x, 3.20, z, w.yaw(m), .60)
        x, z = w.xz(c, -.10)
        g.fig({(-1, -1): 'nymphe_b', (-1, 1): 'heil_f', (1, -1): 'heil_d', (1, 1): 'nymphe_c'}[(sg, q)], x, 3.86, z, w.yaw(m), 1.85)
        x, z = w.xz(c, .06)
        g.fig('bogen_b', x, 6.48, z, w.yaw(m), .46)
        x, z = w.xz(c, .16)
        g.fig('bogen_a', x, 7.66, z, w.yaw(m), .26)
    g.age, g.ash = .32, 1.0
    g.panel(w, 0, w.L, -.4, E0 + .1, ops)
    vor = []
    vp, ve = VP + .30, VE + .30                      # Vorsprung des Gebälks über den Säulen
    # Der Bau tritt vor die Langgalerie, die Stirn dieses Vorsprungs schließt seitlich
    for q in (-1, 1):
        A = [w.xz(m + q * HB, 0), w.xz(m + q * HB, -(TZ - GAL) - .05)]
        g.panel(Wand(A if q > 0 else A[::-1]), 0, TZ - GAL + .05, -.4, TER, [])
    for q in (-1, 1):
        # Rücklage hinter dem Paar: Die Säulen stehen frei davor, dazwischen bleibt es dunkel
        u, v = sorted((m + q * (BOGEN / 2 + .28), m + q * 3.0))
        g.box(w, u, v, 2.95, E0 + .02, 0, .40, 'Stone', faces='flr', c=.03, ash=0, age=.34)
        for c, d in [(c, VP) for c in PAAR] + [(c, VE) for c in EINZEL]:
            s = m + q * c
            vorn = d == VP
            g.age, g.ash = .20, 0.0
            g.pilaster(w, s, .44 if vorn else .60, .47 if vorn else .10, 2.98, E0, hb=.26, hc=.3, cap=False, full=False)
            g.column((s, d), RS, 2.98, E0, w=w, hb=.25, hc=.72, segs=16, full=True, trommel=1.6, kap=.95)
            zierde(self, w, s, E0 - .70, 1.05, d + .13)
        for a, b, p in ((1.70, 3.03, VP + .36), (3.29, 4.05, VE + .36), (5.98, 6.80, VE + .36)):
            u, v = sorted((m + q * a, m + q * b))
            v, u = min(v, w.L), max(u, 0)
            g.sweep('Stone', [w.xz(u, 0), w.xz(u, p), w.xz(v, p), w.xz(v, 0)], [(.10, -4.5), (.10, .95), (.05, 1.05), (0, 1.08), (0, 2.68), (.05, 2.78), (.07, 2.94), (-.3, 2.98)], ash=0, age=.5)
            g.box(w, u + .14, v - .14, 1.28, 2.50, p, p + .035, 'Stone', faces='flrtb', c=.02, ash=0, age=.42)
            ringsum(g, [w.xz(u, -.2), w.xz(u, p + .06), w.xz(v, p + .06), w.xz(v, -.2)], -2, 2.98)
        # Der Kropf der dritten Säule schließt an den des Paars an: In einem schmalen Rücksprung würde sich das Gesims falten
        vor += [(m + q * 2.355, 1.27, vp), (m + q * 3.515, 1.05, ve), (m + q * 6.40, .80, ve)]
    g.age = .56
    # Gebälk, über dem Bogen gesprengt: dort greift der Schlussstein bis auf die Terrasse
    s0, s1 = m - 1.80, m + 1.80
    vor.sort()
    # Das Kopfstück am Bogen läuft um die Ecke bis zur Wand zurück
    gebaelk(g, [w.xz(0, -.05)] + kropf(w, vor[:3], 0, s0) + [w.xz(s0, -.05)], E0, E1, .46)
    gebaelk(g, [w.xz(s1, -.05)] + kropf(w, vor[3:], s1, w.L) + [w.xz(w.L, -.05)], E0, E1, .46)
    for s, br, p in vor:
        g.box(w, max(0, s - br / 2 - .1), min(w.L, s + br / 2 + .1), E1 - .02, E1 + .05, -.2, p + .1, 'Stone', faces='t', ash=0, age=RUSS)
    g.rect(w, s0, s1, E0, BAL, .02, ash=0)
    g.box(w, s0, s1, TER, BAL, -.35, .02, 'Stone', faces='tb', ash=0, age=.7)
    # Die Kartusche hängt vor dem Bogenscheitel und tritt bis zwischen die Giebelstücke vor
    g.box(w, m - .52, m + .52, 7.80, TER + .55, 0, .44, 'Stone', faces='flrtb', c=.12, ash=0, age=.8)
    x, z = w.xz(m, .50)
    g.fig('torschmuck', x, 7.55, z, w.yaw(m), 1.0, 'SteinDunkel')
    for q in (-1, 1):
        viertelgiebel(g, w, m + q * 1.46, 8.80, m + q * 3.16, 9.72, .34, vp + .22)
        x, z = w.xz(m + q * 2.58, .92)
        # die Liegefiguren zum Hof sind schwarz verkrustet, die zum Graben gereinigt
        g.fig('sitz_l' if q > 0 else 'sitz_r', x, 9.96, z, w.yaw(m) + q * .45, 2.2, 'SteinDunkel' if sg > 0 else None)
        # Brüstung mit Bandwerk über den Nischen, Laubwerk auf den Pfosten
        g.age = RUSS
        bandbruestung(g, w, m + q * 5.02 - 1.02, m + q * 5.02 + 1.02, TER, BAL - TER, .10)
        for c in EINZEL:
            g.pfosten(w, m + q * c, .66, TER, BAL + .02 - TER, .6, d=VE)
            laubfeld(g, w, m + q * c, TER + .72, VE + .30)
        x, z = w.xz(m + q * 6.38, VE + .02)
        g.fig('putto_a' if q * sg > 0 else 'putto_b', x, BAL + .02, z, w.yaw(m) + q * .3, 1.45)
        if sg > 0:
            # Standbilder zu Seiten der Durchfahrt, auf der Hofseite stehen sie auf niedrigen Sockeln
            s = m + q * 2.36
            g.box(w, s - .45, s + .45, 0, .55, VP + .30, 2.18, 'Stone', faces='flrt', c=.03, ash=0, age=.6)
            x, z = w.xz(s, 1.78)
            g.fig('heil_g' if q < 0 else 'nymphe_a', x, .55, z, w.yaw(m) + q * .2, 2.0)
            ringsum(g, [w.xz(s - .45, 2.18), w.xz(s + .45, 2.18), w.xz(s + .45, 1.2), w.xz(s - .45, 1.2)], -1, 2.4)


def zierde(self, w, s, y, h, d):
    """Fruchtgehänge unter dem Kapitell"""
    self.k += 1
    x, z = w.xz(s, d)
    self.g.fig('kapitell_a' if self.k % 2 else 'kapitell_b', x, y - h, z, w.yaw(s), h / 1.7, 'SteinDunkel')


def geschoss(self):
    """offenes Obergeschoss: vier Bögen zwischen Eckpfeilern, jeder mit einer Säule vor der Schräge"""
    g = self.g
    a, b, f = 4.2, 3.75, .92
    P = [(-a + f, b), (a - f, b), (a, b - f), (a, -b + f), (a - f, -b), (-a + f, -b), (-a, -b + f), (-a, b - f)]
    K = [W(P[i], P[(i + 1) % 8]) for i in range(8)]
    lok = lambda w, s, d: w.xz(s, d)
    ge = []
    for i, w in enumerate(K):
        m = w.L / 2
        front, seite = i in (0, 4), i in (2, 6)
        if i % 2:
            # Eckschräge: eine Säule auf hohem Postament, dahinter die Wand
            g.age, g.ash = .30, 1.0
            g.panel(w, 0, w.L, TER, YK + .1, [])
            # Innenseite der Schräge zwischen den Innenwänden der beiden Nachbarn
            u, v = K[(i + 1) % 8], K[i - 1]
            wi = Wand([u.xz(.30, -.85), v.xz(v.L - .30, -.85)])
            g.panel(wi, 0, wi.L, TER, 16.25, [], age=.36)
            saule(self, w, m, .50)
            v = [(m, .80, .80)]
        else:
            br, y1 = (3.0, 14.35) if front else (2.75, 14.1)
            o = Op(m, br, BODEN, y1, 'arch', n=22)
            g.age, g.ash = .24, 0.0
            g.fenster(w, o, .85, frame=[(.34, 0), (.34, .12), (.25, .18), (.16, .18), (.12, .08), (0, .04)], glas=None)
            g.age, g.ash = .30, 1.0
            g.panel(w, 0, w.L, TER, 16.25, [o])
            wi = Wand([w.xz(w.L - .30, -.85), w.xz(.30, -.85)])
            g.panel(wi, 0, wi.L, TER, 16.25, [Op(wi.L / 2, br, BODEN, y1, 'arch', n=22)], age=.36)
            for q in (-1, 1):
                g.sweep('Stone', [(m + q * br / 2, -.8), (m + q * br / 2, .14), (m + q * (br / 2 + .34), .14)][::q], [(0, y1 - .28), (.05, y1 - .26), (.05, y1 - .14), (.11, y1 - .08), (.11, y1), (0, y1 + .02)], w=w, ash=0, age=.45)
            v = []
            for q in (-1, 1):
                if front:
                    # zwei Pilaster auf gemeinsamer Vorlage, daneben die freie Ecksäule im Schatten
                    for c in (2.23, 2.92):
                        pfeiler(self, w, m + q * c, .36)
                    v += [(m + q * 2.575, 1.41, .54)]
                else:
                    saule(self, w, m + q * 1.92, .48)
                    v += [(m + q * 1.92, .80, .78)]
        ge.append((w, sorted(v), i))
    # Sockel und Gebälk; über den Bögen gesprengt
    att = [(-.10, YG - .02), (-.10, YA - .34), (-.05, YA - .30), (.06, YA - .18), (.08, YA - .04), (.02, YA), (-1.1, YA + .02)]
    for w, v, i in ge:
        g.age = .58
        if i % 2:
            # Block über der Ecksäule; die schmalen Rücksprünge daneben überdecken die Gesimse von beiden Seiten
            s, br, p = v[0]
            q = [w.xz(s - br / 2, -.05), w.xz(s - br / 2, p), w.xz(s + br / 2, p), w.xz(s + br / 2, -.05)]
            g.box(w, 0, w.L, YK, YA, -.3, 0, 'Stone', faces='f', ash=0, age=.4)
            gebaelk(g, q, YK, YG, .48)
            g.sweep('Stone', q, att, ash=0, age=.62)
            g.sweep('Stone', q, [(.08, TER), (.08, BODEN + .18), (.02, BODEN + .26), (-.06, BODEN + .28)], ash=0)
        else:
            h = w.L / 2
            lim = 1.87 if i in (0, 4) else 1.60
            for k, (s0, s1) in enumerate(((0, h - lim), (h + lim, w.L))):
                vv = [t for t in v if s0 < t[0] < s1]
                q = kropf(w, vv, s0, s1)
                e = w.xz(s1 if not k else s0, -.6)
                q = q + [e] if not k else [e] + q
                if i in (0, 4):                      # der Kropf reicht bis zur Ecke und kehrt dort zur Wand zurück
                    rand = w.xz(0 if not k else w.L, -.05)
                    q = [rand] + q if not k else q + [rand]
                gebaelk(g, q, YK, YG, .48)
                g.sweep('Stone', q, att, ash=0, age=.62)
            for s, br_, p in v:
                g.box(w, s - .26, s + .26, YG + .45, YA - .55, p - .10, p - .06, 'Stone', faces='flrtb', c=.01, ash=0, age=.45)
    ring = [w.xz(w.L * t, .0) for w in K for t in (0,)]
    g.poly('Stone', [(x, YA, z) for x, z in ring], n=(0, 1, 0), ash=0, age=.8)
    g.poly('SchlossPutz', [(x, 16.2, z) for x, z in [T(p[0] * .93, p[1] * .93) for p in P]], n=(0, -1, 0), ash=0, age=.5)
    g.poly('Stone', [(x, BODEN + .01, z) for x, z in ring], n=(0, 1, 0), ash=1, age=.55)
    # Giebelstücke, Kartuschen, Vasen und Figuren
    for w, v, i in ge:
        m = w.L / 2
        if i % 2:
            x, z = w.xz(m, .56)
            g.fig('blumen', x, YG + .02, z, w.yaw(m), 1.45)
            x, z = w.xz(m, .30)
            self.k += 1
            g.fig(['nymphe_c', 'heil_d', 'nymphe_b', 'heil_g'][i // 2], x, YA, z, w.yaw(m), 2.0)
            continue
        front = i in (0, 4)
        k = 1.0 if front else .82
        for q in (-1, 1):
            if front:
                viertelgiebel(g, w, m + q * 3.15, YG + .02, m + q * 1.72, 16.95, .38, .92)
            else:
                viertelgiebel(g, w, m + q * 2.45, YG + .02, m + q * 1.45, 16.55, .28, 1.06)
            x, z = w.xz(m + q * (2.75 if front else 2.15), .05)
            g.fig('nymphe_a' if q * (i - 3) > 0 else 'nymphe_b', x, YA, z, w.yaw(m) + q * .25, 1.75)
            x, z = w.xz(m + q * 1.42 * k, .16)
            g.fig('blumen', x, 15.72 + 3.17 * k, z, w.yaw(m), 1.25 * k)
        x, z = w.xz(m, .14)
        g.fig('kronschild', x, 15.72, z, w.yaw(m), k, 'SteinDunkel')
        # Rückseite der Kartusche: glatte Steinplatte bis zum Dach
        y1 = 15.72 + 3.0 * k
        # Zwischen den gesprengten Gebälkstücken schließt die Attikawand glatt
        g.box(w, m - 1.90, m + 1.90, 16.0, YA, -1.0, .02, 'Stone', faces='ftb', ash=0, age=.6)
        r = Wand([w.xz(m + 1.90, -1.0), w.xz(m - 1.90, -1.0)])
        g.panel(r, 0, r.L, 16.0, YA, [], ash=0, age=.7)
        g.box(w, m - 1.40 * k, m + 1.40 * k, 15.5, y1, -.75, .10, 'Stone', faces='lrtb', ash=0, age=.7)
        r = Wand([w.xz(m + 1.40 * k, -.75), w.xz(m - 1.40 * k, -.75)])
        g.panel(r, 0, r.L, 15.5, y1, [], ash=0, age=.7)
    # Brüstung in den Bögen zu Hof und Graben
    g.age = RUSS
    for i in (0, 4):
        w = K[i]
        g.balustrade(w, w.L / 2 - 1.5, w.L / 2 + 1.5, BODEN, 1.0, .32, d=-.45, step=.30, r=.095)
    # Kollision: vier Eckpfeiler, Brüstungen
    for sx in (-1, 1):
        for sz in (-1, 1):
            Q = [T(sx * 1.52, sz * (b + .1)), T(sx * (a - f), sz * (b + .1)), T(sx * (a + .1), sz * (b - f)), T(sx * (a + .1), sz * 1.40), T(sx * (a - .85), sz * 1.40), T(sx * (a - .85), sz * (b - .85)), T(sx * 1.52, sz * (b - .85))]
            for tl in ([0, 1, 5, 6], [1, 2, 4, 5], [2, 3, 4]):
                R = [Q[j] for j in tl]
                g.kol(R if sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(R, R[1:] + R[:1])) < 0 else R[::-1], TER - .5, YG)
    for sz in (-1, 1):
        R = [T(-1.55, sz * (b - .3)), T(1.55, sz * (b - .3)), T(1.55, sz * (b - .6)), T(-1.55, sz * (b - .6))]
        g.kol(R if sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(R, R[1:] + R[:1])) < 0 else R[::-1], TER - .5, BODEN + 1.0)
    g.kol([T(*p) for p in P], 16.1, YA)


def saule(self, w, s, d):
    g = self.g
    g.age = .20
    g.sweep('Stone', [(s - .38, 0), (s - .38, d + .34), (s + .38, d + .34), (s + .38, 0)], [(.05, TER), (.05, BODEN + .16), (0, BODEN + .22), (0, YS - .20), (.05, YS - .12), (.06, YS - .02), (-.3, YS)], w=w, ash=0, age=.88)
    g.box(w, s - .24, s + .24, BODEN + .30, YS - .28, d + .34, d + .37, 'Stone', faces='flrtb', c=.01, ash=0, age=.8)
    g.pilaster(w, s, .62, .10, YS, YK, hb=.24, hc=.28, cap=False, full=False, ash=0)
    g.column((s, d), RS, YS, YK, w=w, hb=.25, hc=.70, segs=16, full=True, trommel=1.5, kap=.95)
    zierde(self, w, s, YK - .68, 1.05, d + .13)


def pfeiler(self, w, s, t):
    g = self.g
    g.sweep('Stone', [(s - .38, 0), (s - .38, t + .06), (s + .38, t + .06), (s + .38, 0)], [(.05, TER), (.05, BODEN + .16), (0, BODEN + .22), (0, YS - .20), (.05, YS - .12), (.06, YS - .02), (-.3, YS)], w=w, ash=0, age=.88)
    g.pilaster(w, s, .62, t, YS, YK, hb=.25, hc=.70, cap=False, full=False, ash=0, age=.22)
    zierde(self, w, s, YK - .02, 1.60, t)


def kuppel(self):
    """Kupferhals, Palmettenfries, Zwiebel mit goldenen Ranken, Laterne, vier Adler, Königskrone"""
    g = self.g
    # Grundriss: Quadrat mit gekappten Ecken, vier große Seiten zu den Bögen, vier kleine über den Ecksäulen
    q_ = KUPPEL_ECKE
    rq = lambda r: [T(a * r, b * r) for a, b in ((-q_, 1), (q_, 1), (1, q_), (1, -q_), (q_, -1), (-q_, -1), (-1, -q_), (-1, q_))]

    def ring(mat, pr, **e):
        """Mantel aus acht ebenen Bahnen, an Kanten über 32 Grad bricht die Schattierung"""
        e = {**dict(age=.45, ash=1.0), **e}
        pr = np.array(pr, float)
        d = np.diff(pr, axis=0)
        wi = np.unwrap(np.arctan2(d[:, 1], d[:, 0]))
        lauf = [0] + [i + 1 for i in range(len(wi) - 1) if abs(wi[i + 1] - wi[i]) > math.radians(32)] + [len(d)]
        E = np.array([np.array(p) - (X0, Z0) for p in rq(1.0)])
        for i in range(8):
            A, B = E[i], E[(i + 1) % 8]
            n = np.array([-(B - A)[1], (B - A)[0]])
            n = n / np.linalg.norm(n) * (1 if n @ (A + B) > 0 else -1)
            f, b = n @ A, np.linalg.norm(B - A)
            for a, z in zip(lauf, lauf[1:]):
                P, D = pr[a:z + 1], d[a:z]
                t = np.stack([D[:, 1], -D[:, 0] * f], 1)
                t = t / np.linalg.norm(t, axis=1)[:, None]
                m = np.concatenate([t[:1], t[:-1] + t[1:], t[-1:]])
                m = m / np.linalg.norm(m, axis=1)[:, None]
                V = np.array([[(X0 + c[0] * r, y, Z0 + c[1] * r) for c in (A, B)] for r, y in P])
                N = np.repeat(np.stack([n[0] * m[:, 0], m[:, 1], n[1] * m[:, 0]], 1)[:, None], 2, 1)
                l = np.concatenate([[0], np.cumsum(np.linalg.norm(D, axis=1))])
                UV = np.stack([np.stack([s * b * P[:, 0], l], 1) for s in (-.5, .5)], 1)
                if np.cross(V[1, 0] - V[0, 0], V[1, 1] - V[0, 0]) @ N[0, 0] < 0:
                    V, N, UV = V[:, ::-1], N[:, ::-1], UV[:, ::-1]
                g.grid(mat, V, N, UV, **e)

    # Der Hals schwingt von den Ecken der Attika zur engsten Stelle unter dem Fries
    A = [T(x * 4.0, z * 3.6) for x, z in ((-.80, 1), (.80, 1), (1, .78), (1, -.78), (.80, -1), (-.80, -1), (-1, -.78), (-1, .78))]
    st = [(1, 17.30), (.90, 17.42), (.70, 17.85), (.42, 18.45), (.20, 19.05), (.06, 19.50), (0, 19.82)]
    H = np.array(rq(2.42))
    V = np.array([[(*(H[i % 8] + (np.array(A[i % 8]) - H[i % 8]) * f), y) for i in range(9)] for f, y in st])
    for i in range(8):
        for j in range(len(st) - 1):
            q = [V[j, i], V[j, i + 1], V[j + 1, i + 1], V[j + 1, i]]
            g.dach('CopperDark', [(float(p[0]), float(p[2]), float(p[1])) for p in q], age=.5, ash=0)
    ring('CopperDark', [(2.42, 19.78), (2.60, 19.84), (2.70, 19.94), (2.70, 20.04), (2.58, 20.12), (2.56, 20.18), (2.66, 20.42), (2.86, 20.72), (3.00, 20.86), (3.16, 20.90), (3.26, 20.98), (3.26, 21.08), (3.18, 21.15)])
    ring('CopperDark', [(3.18, 21.15)] + KUPPEL[1:] + [(1.20, 23.80)], age=.38)
    # Fries aus kleinen Palmetten, größere Muscheln über den Hauptseiten
    for i in range(8):
        w = Wand([rq(2.62)[i], rq(2.62)[(i + 1) % 8]])
        n = round(w.L / .56)
        for j in range(n):
            s = w.L * (j + .5) / n
            x, z = w.xz(s, .06)
            g.fig('palmette', x, 20.14, z, w.yaw(s), .62, 'Gold')
        if i % 2 == 0:
            u = Wand([rq(3.30)[i], rq(3.30)[(i + 1) % 8]])
            x, z = u.xz(u.L / 2, .10)
            g.fig('palmette', x, 21.12, z, u.yaw(u.L / 2), .92, 'Gold')
    for p in rq(1.0):
        n = np.array([p[0] - X0, p[1] - Z0])
        a = math.atan2(-n[0], -n[1])
        gross = np.array([np.sign(n[0]), 0]) if abs(n[0]) > abs(n[1]) else np.array([0, np.sign(n[1])])        # Richtung der großen Seite an diesem Grat
        rechts = (gross - n) @ (math.cos(a), -math.sin(a)) > 0
        g.fig('rippe' if rechts else 'rippe_b', X0, 0.0, Z0, a, 1.0, 'Gold')
    # Laterne: goldener Behang, schmaler Schaft mit vier Masken, ausladendes Gesims
    ring('CopperDark', [(1.30, 23.78), (1.18, 24.0), (1.06, 24.26), (1.02, 24.46)], age=.4)
    for i in range(8):
        w = Wand([rq(1.30)[i], rq(1.30)[(i + 1) % 8]])
        # Behang: goldene Lappen auf der Schräge
        nb = 3 if i % 2 == 0 else 2
        for j in range(nb):
            s = w.L * (j + .5) / nb
            h = .17
            P = [w.xz(s - h, .10), w.xz(s + h, .10), w.xz(s + h * .62, -.24), w.xz(s - h * .62, -.24)]
            Y = (23.70, 23.70, 24.42, 24.42)
            n = np.array(w.xz(s, 1)) - np.array(w.xz(s, 0))
            g.poly('Gold', [(p[0], y + .03, p[1]) for p, y in zip(P, Y)], n=(float(n[0]), .45, float(n[1])), age=0, ash=0)
            g.scheibe(w, s, 23.72, [(.17, .08), (.17, .14), (.10, .18), (0, .19)], 10, 'Gold', age=0, ash=0)
    ring('CopperDark', [(1.02, 24.42), (1.20, 24.48), (1.28, 24.56), (1.26, 24.66), (1.08, 24.76), (1.02, 24.86), (1.02, 25.30), (1.10, 25.40), (1.28, 25.50), (1.46, 25.66), (1.50, 25.76), (1.50, 25.92), (1.38, 26.0), (1.06, 26.10), (.92, 26.22), (.90, 26.50), (0.05, 26.54)], age=.4)
    for i in range(0, 8, 2):
        w = Wand([rq(1.02)[i], rq(1.02)[(i + 1) % 8]])
        x, z = w.xz(w.L / 2, .04)
        g.fig('maske', x, 24.80, z, w.yaw(w.L / 2), .92, 'Gold')
        x, z = w.xz(w.L / 2, -.34)
        g.fig('wappenadler', x, 26.50, z, w.yaw(w.L / 2), 1.18, 'Gold')
    g.lathe('Gold', (X0, Z0), [(.60, 26.5), (.58, 26.7), (.44, 27.0), (.40, 27.5), (.46, 27.85), (.60, 28.05), (.62, 28.12), (0, 28.14)], 8, a0=22.5, a1=382.5, age=0, ash=0)
    g.fig('goldkrone', X0, 28.10, Z0, 0.0, 1.05, 'Gold')


def kronentor(self):
    g = self.g
    for sg in (-1, 1):
        stirn(self, sg)
    # Durchfahrt: Seitenwände, Gurtbogen in der Mitte, Tonne
    gr = np.radians(np.linspace(0, 180, 19))
    r, ys = BOGEN / 2 + .42, 6.05
    z0, z1 = -TZ + 1.1, TZ - 1.1
    for sx in (-1, 1):
        A = [T(sx * r, z0), T(sx * r, z1)]
        w = Wand(A if sx < 0 else A[::-1])
        if w.at(np.array([.1]))[1][0] @ (np.array(T(0, 0)) - np.array(T(sx, 0))) < 0:
            w = Wand(A[::-1] if sx < 0 else A)
        g.panel(w, 0, w.L, -.3, ys, [], age=.4, ash=1)
        for z in (z0, z1):
            # Stirnseiten zwischen Leibung und breiterer Halle
            e = Wand([T(sx * BOGEN / 2, z), T(sx * r, z)])
            n = np.array(T(0, 0)) - np.array(T(0, z))
            if e.at(np.array([.1]))[1][0] @ n < 0:
                e = Wand([T(sx * r, z), T(sx * BOGEN / 2, z)])
            g.panel(e, 0, e.L, -.3, ys, [], age=.4, ash=1)
        for sg in (-1, 1):
            R = [T(sx * BOGEN / 2, sg * TZ), T(sx * HB, sg * TZ), T(sx * HB, 0), T(sx * BOGEN / 2, 0)]
            g.kol(R if sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(R, R[1:] + R[:1])) < 0 else R[::-1], -2, BODEN)
    B = np.array([[(*T(r * math.cos(a), z), ys + r * math.sin(a)) for a in gr] for z in (z0, z1)])
    N = np.array([[(*(np.array(T(-math.cos(a), 0)) - np.array(T(0, 0))), -math.sin(a)) for a in gr] for z in (z0, z1)])
    g.grid('Stone', B[..., [0, 2, 1]], N[..., [0, 2, 1]], np.stack([np.repeat(gr[None] * r, 2, 0), np.repeat(np.array([[z0], [z1]]), 19, 1)], -1), age=.42, ash=1)
    for z, n in ((z0, 1), (z1, -1)):
        for a, b in zip(gr, gr[1:]):
            q = [T(BOGEN / 2 * math.cos(a), z), T(r * math.cos(a), z), T(r * math.cos(b), z), T(BOGEN / 2 * math.cos(b), z)]
            h = [ys + BOGEN / 2 * math.sin(a), ys + r * math.sin(a), ys + r * math.sin(b), ys + BOGEN / 2 * math.sin(b)]
            d = np.array(T(0, n)) - np.array(T(0, 0))
            g.poly('Stone', [(p[0], y, p[1]) for p, y in zip(q, h)], n=(float(d[0]), 0, float(d[1])), age=.45, ash=0)
    P = [T(-BOGEN / 2 - .4, -4.55), T(BOGEN / 2 + .4, -4.55), T(BOGEN / 2 + .4, 4.55), T(-BOGEN / 2 - .4, 4.55)]
    # Oberkante wie der Plattenweg im Hof (zwingerhof.py), die Physik liegt darauf
    g.poly('Platten', [(x, .018, z) for x, z in P], n=(0, 1, 0), age=.45, ash=1)
    g.boden(P, .018)
    # Decke des Erdgeschosses ist zugleich die Terrasse
    R = [T(-HB, -TZ), T(HB, -TZ), T(HB, TZ), T(-HB, TZ)]
    g.poly('Stone', [(x, BODEN, z) for x, z in R], n=(0, 1, 0), age=.62, ash=1)
    g.poly('Stone', [(x, BODEN - .03, z) for x, z in R], n=(0, -1, 0), age=.62, ash=0)
    g.kol(R if sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(R, R[1:] + R[:1])) < 0 else R[::-1], TER - .5, BODEN)
    geschoss(self)
    kuppel(self)
