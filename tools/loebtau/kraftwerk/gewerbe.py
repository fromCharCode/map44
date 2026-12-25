"""Gewerbebauten an der Fabrikstraße südlich der früheren Fleischfabrik: Halle Fabrikstraße 48, Shedhalle mit weißem Kopfbau dahinter, der
Bau mit der beigen Wand gegenüber, die kleine Shedhalle daneben und die lange Halle an der Oederaner Straße.

Umrisse aus LoD2, Dachformen und Höhen aus dem Laserscan, Farben der Dächer nach dem städtischen Luftbild von 2025/2026. Fassaden nach einem Foto
von 2010: Süd- und Ostseite der Halle 48, Straßenfront der Shedhalle, Südwand des beigen Baus, Westwand der langen Halle.
Angenommen, weil auf keinem Foto zu sehen: alle übrigen Wände. Sie bleiben schlichte Blechflächen ohne Tore und Fenster. Das Schleppdach an
der Südseite der Halle 48 (2010) fehlt im Laserscan und ist deshalb nicht gebaut, die Wand dahinter ist als geschlossen angenommen.

Dazu die Technik zwischen Straße und Bahn: blaue Kranbahn und Fachwerkbrücke mit Rohren nach einem Foto von 2022, Lage nach dem Luftbild, Höhen
nach dem Laserscan. Der gelbe Laufkran von 2022 fehlt im jüngeren Luftbild und ist nicht gebaut.
"""
import hof
import kwlib
from kwlib import *

MITTE = (-1595.0, 1430.0)
INFO = dict(file='gewerbe.glb', x=MITTE[0], y=0.0, z=MITTE[1], yaw=0, boden=10.5, ao_weite=6.0, zelle=60.0, teilhoehe=400.0, notes='Gewerbehallen an der Fabrikstraße')
kwlib.ORT[:] = MITTE

ERDE = 10.6                                          # Wände reichen unter das Gelände (11,1 bis 12,1)


def viereck(R):
    """R von außen gesehen von links nach rechts: vorn links, vorn rechts, hinten rechts, hinten links. Liefert P(u, t) und die Breite vorn"""
    A, B, C, D = (np.array(punkt(p)) for p in R)
    return (lambda u, t: tuple(A + (B - A) * u + ((D - A) * (1 - u) + (C - B) * u) * t)), float(np.hypot(*(B - A)))


def stirn(g, w, prof, y0, mat, umgekehrt=False):
    """Wand bis unter ein Dachprofil [(Weg, Höhe)], Sprünge haben zwei Höhen am selben Weg"""
    for (a, ya), (b, yb) in zip(prof[:-1], prof[1:]):
        if b - a < .01:
            continue
        # Die Rückseite ist etwas kürzer als die Schauseite, das Profil läuft dort im selben Verhältnis mit; oben schließt die Wand an die Dachhaut an
        s, h = np.array([a, b]) * w.L / prof[-1][0], np.array([ya, yb]) + .11
        if umgekehrt:
            s, h = w.L - s[::-1], h[::-1]
        g.between(w, s * 1.0, np.full(2, y0), h, 0, mat, **N0)


def sheddach(g, P, L, prof, mat, t0=0.0, t1=1.0, glas='KGlasD', ueber=.12):
    """Dachflächen zu einem Profil quer zur Schauseite. An jedem Sprung steht ein Fensterband, das zur niedrigen Seite schaut"""
    for (a, ya), (b, yb) in zip(prof[:-1], prof[1:]):
        u, v = a / L, b / L
        if b - a > .01:
            q = [(u, ya, t0), (v, yb, t0), (v, yb, t1), (u, ya, t1)]
            g.dach(mat(a, b) if callable(mat) else mat, [(*(P(k, t)[:1]), y + ueber, P(k, t)[1]) for k, y, t in q], **N0)
            continue
        w = Wand([P(u, t0), P(u, t1)] if yb < ya else [P(u, t1), P(u, t0)])
        lo, hi = min(ya, yb), max(ya, yb)
        g.rect(w, 0, w.L, lo, lo + .75, 0, 'KBlechG', **N0)
        g.rect(w, 0, w.L, hi - .45, hi + ueber, 0, 'KBlechG', **N0)
        g.rect(w, 0, w.L, lo + .75, hi - .45, -.06 if not lmlib.GROB else 0, glas, **N0)
        if not lmlib.GROB:
            n = max(2, int(round(w.L / 2.4)))
            for i in range(n + 1):
                s = min(max(w.L * i / n, .05), w.L - .05)
                g.box(w, s - .05, s + .05, lo + .75, hi - .45, -.06, .01, 'KBlechG', faces='flr', **N0)


def krone(g, w, s0, s1, y, mat='KBlech', h=.18, d=.07):
    """Blechkante auf einer Mauer"""
    g.box(w, s0, s1, y - h, y + .05, -.25, d, mat, faces='flrtb', **N0)


def flach(g, R, y1, waende, dach, kante='KBlech', y0=ERDE):
    """Flachbau: je Seite ein Werkstoff, None lässt die Wand weg, weil dort ein Nachbar anschließt"""
    E = [punkt(p) for p in R]
    for i, m in enumerate(waende):
        if m:
            w = Wand([E[i], E[(i + 1) % len(E)]])
            g.rect(w, 0, w.L, y0, y1, 0, m, **N0)
            krone(g, w, 0, w.L, y1, kante)
    g.dach(dach, [(x, y1 - .02, z) for x, z in E], **N0)
    if not lmlib.GROB:
        g.kol(E, y0, y1)


# ---------- Halle Fabrikstraße 48 (GJZZ)
SW, SO, NO, NW = (-1648.32, 1401.62), (-1601.15, 1410.98), (-1590.61, 1358.22), (-1638.13, 1349.07)
H48 = [(0, 28.2), (10.0, 24.7), (19.5, 28.2), (19.5, 24.7), (29.1, 28.2), (29.1, 24.8), (38.7, 28.2), (38.7, 24.8), (48.09, 28.2)]


def halle48(g):
    P, L = viereck((SW, SO, NO, NW))
    k = L / 48.09
    prof = [(a * k, y) for a, y in H48]
    # Der Süden des Dachs ist verrostet. Die Grenze läuft im Luftbild unregelmäßig, deshalb hat jeder Streifen seine eigene
    g_ = np.random.default_rng(48)
    for (a, ya), (b, yb) in zip(prof[:-1], prof[1:]):
        if b - a < .01:
            continue
        n = 1 if lmlib.FLACH else 2 if lmlib.GROB else 6
        for i in range(n):
            s0, s1 = a + (b - a) * i / n, a + (b - a) * (i + 1) / n
            y_ = [ya + (yb - ya) * i / n + .12, ya + (yb - ya) * (i + 1) / n + .12]
            m = .43 + (0 if lmlib.FLACH else float(g_.uniform(-.045, .045)))
            for t0, t1, mat in ((0, m, 'KDachRo'), (m, 1, 'KDachZ')):
                g.dach(mat, [(P(s / L, t)[0], y, P(s / L, t)[1]) for s, y, t in ((s0, y_[0], t0), (s1, y_[1], t0), (s1, y_[1], t1), (s0, y_[0], t1))], **N0)
    sheddach(g, P, L, [q for i, q in enumerate(prof) if i in (2, 3)], 'KDachZ')
    sheddach(g, P, L, prof[4:6], 'KDachZ')
    sheddach(g, P, L, prof[6:8], 'KDachZ')
    o = 28.3
    s = wand(SW, SO)
    g.rect(s, 0, s.L, 14.05, o, 0, 'KTrapezS', **N0)
    g.rect(s, 0, s.L, ERDE, 14.05, .04, 'KPutzS', **N0)
    v = wand(SO, NO)
    tore = [(6.9, 13.7, 11.75, 16.8), (28.0, 33.7, 11.6, 15.8)]
    feld(g, v, 0, 20.8, 14.05, o, 'KRaster', ops=[loch(6.9, 13.7, 14.05, 16.8, tief=False)])
    feld(g, v, 20.8, v.L, 14.05, o, 'KBlechN', ops=[loch(28.0, 33.7, 14.05, 15.8, tief=False)])
    feld(g, v, 0, v.L, ERDE, 14.05, 'KPutzS', d=.04, ops=[loch(a, b, u, 14.05, tief=False) for a, b, u, _ in tore])
    for i, (a, b, u, y) in enumerate(tore):
        tor(g, v, a, b, u, y, ('KTorC', 'KTorW')[i])
        if not lmlib.GROB:
            g.box(v, a - .5, b + .5, y + .10, y + .28, .02, .16, 'KStahlD', faces='flrtb', **N0)      # Laufschiene
            for q in (.25, .5, .75):
                m = a + (b - a) * q
                g.box(v, m - .04, m + .04, u, y, -.22, -.17, 'KStahlD', faces='flr', **N0)
    if not lmlib.GROB:
        for a, y in ((21.7, 25.9), (38.2, 25.9)):                      # zwei Lüftungsklappen unter der Dachkante
            g.box(v, a, a + 2.4, y, y + 1.5, 0, .10, 'KDunkel', faces='flrtb', **N0)
    r, b = wand(NO, NW), wand(NW, SW)
    g.rect(r, 0, r.L, 20.0, o, 0, 'KBlechN', **N0)                     # nur über dem Nachbardach zu sehen
    g.rect(b, 0, b.L, ERDE, o, 0, 'KTrapezS', **N0)
    for w in (s, v, r, b):
        krone(g, w, 0, w.L, o, 'KWeiss', .30)
        if w in (s, r):                                                # Rückseite der Mauer über den Dachkehlen
            q = Wand([w.xz(w.L, -.25), w.xz(0, -.25)])
            g.rect(q, 0, q.L, 24.6, o, 0, 'KBlechG', **N0)
    for w, a in ((s, s.L - .32), (v, 0), (s, 0), (b, b.L - .32)):      # weiße Eckbleche
        g.box(w, a, a + .32, 14.05, o, 0, .05, 'KWeiss', faces='flr', **N0)
    for x, z in ((-1625.0, 1373.3), (-1614.7, 1371.3), (-1606.3, 1377.2), (-1629.5, 1396.2), (-1619.2, 1394.5), (-1610.5, 1400.3)):
        kasten(g, (x, z), (SO[0] - SW[0], SO[1] - SW[1]), 2.6, 1.7, 25.5, 28.4, 'KWeiss')
    if not lmlib.GROB:
        g.kol([punkt(p) for p in (SW, SO, NO, NW)], ERDE, o)


# ---------- Shedhalle nördlich davon mit dem weißen Kopfbau an der Straße (ExJ8)
A2, B2, C2, D2 = (-1650.53, 1346.65), (-1590.75, 1358.02), (-1583.60, 1316.02), (-1641.12, 1303.94)
P2 = [(0, 20.25), (4.0, 20.3), (12.7, 23.65), (12.7, 20.3), (22.9, 23.75), (22.9, 20.3), (32.3, 23.7), (32.3, 20.3), (42.0, 23.8), (42.0, 20.3), (51.4, 23.8), (51.4, 20.4), (60.85, 23.8)]
FRONT = [(-1588.91, 1358.37), (-1583.38, 1330.32), (-1581.72, 1316.38)]


def shedhalle(g):
    P, L = viereck((A2, B2, C2, D2))
    prof = [(a * L / 60.85, y) for a, y in P2]
    sheddach(g, P, L, prof, 'KDachS')
    h = Wand([P(1, 1), P(0, 1)])
    stirn(g, h, prof, ERDE, 'KBlechN', umgekehrt=True)
    stirn(g, Wand([P(0, 0), P(1, 0)]), prof, 20.0, 'KBlechN')
    w = Wand([P(0, 1), P(0, 0)])
    g.rect(w, 0, w.L, ERDE, 20.3, 0, 'KBlechN', **N0)
    flach(g, [(-1653.76, 1330.21), (-1647.56, 1331.42), D2, (-1648.59, 1303.62)], 20.3, ['KBlechN', None, 'KBlechN', 'KBlechN'], 'KDachS', 'KBlechG')
    # Hallenwand über dem Kopfbau: weiß mit sieben kleinen Fenstern, dahinter graues Blech
    v = Wand([P(1, 0), P(1, 1)])
    F = [(1.0 + 1.9 * i, 1.55 + 1.9 * i, 20.8, 21.45) for i in range(7)]
    feld(g, v, 0, 14.0, 19.0, 23.9, 'KPutzW', ops=[loch(*q, tief=False) for q in F])
    g.rect(v, 14.0, v.L, 19.0, 23.9, 0, 'KBlechG2', **N0)
    krone(g, v, 0, v.L, 23.95, 'KBlechG')
    for q in F:
        fenster(g, v, *q, raum=0, rahmen='KStahlD', fluegel=1, kopf=0, t=.10)
    # Kopfbau: zwei Geschosse mit schmalen hohen Fenstern
    f = wand(FRONT[0], FRONT[1])
    y1 = 19.75
    G = [(1.6 + 1.85 * i, 2.2 + 1.85 * i, u, o) for u, o in ((13.2, 14.85), (16.75, 18.6)) for i in range(7) if not (u < 14 and i > 3)]
    feld(g, f, 0, 14.3, ERDE, y1, 'KPutzW', ops=[loch(*q, tief=False) for q in G] + [loch(9.6, 11.4, ERDE, 14.4, tief=False)])
    for q in G:
        fenster(g, f, *q, raum=0, rahmen='KStahlD', fluegel=1, kopf=.35, t=.14)
    tor(g, f, 9.6, 11.4, ERDE, 14.4, 'KTorB')
    if not lmlib.GROB:
        g.box(f, 8.6, 13.4, 15.2, 15.5, 0, 1.5, 'KStahlD', **N0)
    feld(g, f, 14.3, f.L, ERDE, 18.9, 'KBlechG2', ops=[loch(20.5, 24.5, 11.3, 15.4, tief=False)])
    tor(g, f, 20.5, 24.5, 11.3, 15.4, 'KTorC')
    g.box(f, 14.3, f.L, 18.9, y1, 0, .05, 'KRostF', faces='flb', **N0)
    k = wand(FRONT[1], FRONT[2])
    g.rect(k, 0, k.L, ERDE, 18.9, 0, 'KBlechG2', **N0)
    g.box(k, 0, k.L, 18.9, y1, 0, .05, 'KRostF', faces='flrb', **N0)
    for q in (f, k):
        krone(g, q, 0, q.L, y1, 'KBlech')
    g.dach('KDachS', [(x, y1, z) for x, z in [punkt(p) for p in FRONT] + [P(1, 1), P(1, 0)]], **N0)
    if not lmlib.GROB:
        g.kol([P(0, 0), P(1, 0), P(1, 1), P(0, 1)], ERDE, 21.5)


# ---------- beiger Bau (GcAK) und die kleine Shedhalle dahinter (HAHJ, E0tQ)
def gegenueber(g):
    R = [(-1579.0, 1403.63), (-1569.13, 1405.58), (-1562.4, 1372.09), (-1572.38, 1370.11)]
    flach(g, R, 19.75, ['KPutzBe', None, 'KPutzBe', 'KBlechBe'], 'KDachD')
    s, w = wand(R[0], R[1]), wand(R[3], R[0])
    if not lmlib.GROB:
        for r, d, m in ((.36, .04, 'KStahlP'), (.28, .05, 'KDunkel')):   # runde Lüftung unter der Dachkante
            K = [(2.5 + r * math.cos(k * math.pi / 8), 18.9 + r * math.sin(k * math.pi / 8)) for k in range(16)]
            n = s.n[0]
            g.poly(m, [(s.xz(u, d)[0], y, s.xz(u, d)[1]) for u, y in K], n=(n[0], 0, n[1]), **N0)
        a, b = s.xz(.8, .10), s.xz(s.L - .2, .10)
        stab(g, (a[0], 12.3, a[1]), (b[0], 12.3, b[1]), .05, 'KWeiss', 6)
        for q in (.4, 5.2, 11.5, 18.0, 24.5, w.L - .3):                # schwarze Fallrohre an der Westseite
            x, z = w.xz(q, .10)
            stab(g, (x, 11.0, z), (x, 19.4, z), .07, 'KStahlF', 6)
    P, L = viereck(((-1562.4, 1372.09), (-1567.81, 1398.91), (-1544.53, 1403.53), (-1539.15, 1376.73)))
    prof = [(0, 25.9), (8.75, 22.4), (8.75, 25.9), (17.95, 22.4), (17.95, 25.85), (L, 22.1)]
    sheddach(g, P, L, prof, 'KDachW')
    stirn(g, Wand([P(0, 0), P(1, 0)]), prof, 19.0, 'KBlechBe')
    stirn(g, Wand([P(1, 1), P(0, 1)]), prof, 19.0, 'KBlechBe', umgekehrt=True)
    s, n = Wand([P(1, 0), P(1, 1)]), Wand([P(0, 1), P(0, 0)])
    g.rect(s, 0, s.L, ERDE, 22.2, 0, 'KBlechBe', **N0)
    krone(g, s, 0, s.L, 22.25)
    g.rect(n, 0, n.L, ERDE, 26.0, 0, 'KBlechBe', **N0)
    krone(g, n, 0, n.L, 26.05)
    if not lmlib.GROB:
        g.kol([P(0, 0), P(1, 0), P(1, 1), P(0, 1)], ERDE, 24.0)
    flach(g, [(-1544.53, 1403.53), (-1536.45, 1405.23), (-1531.11, 1378.34), (-1539.15, 1376.73)], 19.75, ['KBlechBe', 'KBlechBe', 'KBlechBe', None], 'KDachD')


# ---------- lange Halle an der Oederaner Straße (GKaU): zwei Schiffe mit gewölbten Oberlichtern
LW, LN = (-1624.28, 1553.3), (-1576.04, 1410.84)


def lange_halle(g):
    a, b = np.array(LW), np.array(LN)
    l = (b - a) / np.hypot(*(b - a))                                   # nach Norden
    q = np.array([-l[1], l[0]])                                        # nach Osten
    B = 40.3
    R = [tuple(a), tuple(a + q * B), tuple(b + q * B), tuple(b)]
    P, L = viereck(R)
    prof = [(0, 21.2), (B / 4, 22.15), (B / 2, 21.2), (B * 3 / 4, 22.15), (B, 21.2)]
    sheddach(g, P, L, prof, 'KDachBe', ueber=.05)
    ZONEN = ((ERDE, 13.2, 'KBlechW'), (13.2, 16.9, 'KBlechBe'), (17.2, 21.2, 'KBlechW'))
    for i, (u, v) in enumerate((((0, 0), (1, 0)), ((1, 0), (1, 1)), ((1, 1), (0, 1)), ((0, 1), (0, 0)))):
        w = Wand([P(*u), P(*v)])
        for y0, y1, m in ZONEN:
            g.rect(w, 0, w.L, y0, y1, 0, m, **N0)
        g.rect(w, 0, w.L, *((16.9, 17.2, 0) if lmlib.GROB else (16.8, 17.36, -.05)), 'KDunkel', **N0)
        if i % 2 == 0:
            for j in range(4):
                s = np.array([prof[j][0], prof[j + 1][0]])
                h = np.array([prof[j][1], prof[j + 1][1]]) + .05
                if i == 2:
                    s, h = w.L - s[::-1], h[::-1]
                g.between(w, s, np.full(2, 21.2), h, 0, 'KBlechW', **N0)
        else:
            krone(g, w, 0, w.L, 21.25)
        if lmlib.FLACH:
            continue
        n = int(round(w.L / (6.0 if i % 2 else 6.7)))                  # Stahlstützen vor der Wand
        for j in range(n + 1):
            s = min(max(w.L * j / n, .25), w.L - .25)
            g.box(w, s - .11, s + .11, ERDE, 21.1, .22, .46, 'KStahlH', faces='flrb', **N0)
            if not lmlib.GROB:
                for y in (13.3, 17.05, 20.8):
                    g.box(w, s - .05, s + .05, y - .05, y + .05, 0, .24, 'KStahlH', faces='lrtb', **N0)
    for f in (.25, .75):                                               # vier Oberlichter, Lage im Laserscan gemessen (von Norden)
        for t0, t1 in ((11.5, 70.0), (82.0, 142.0)):
            m = b + q * B * f - l * (t0 + t1) / 2
            tonne(g, tuple(m), tuple(l), t1 - t0, 4.4, 21.75, 22.3, 23.0)
    # Anbauten: im Osten flach über fast die ganze Länge, im Westen höher im Südteil
    o0, o1 = b + q * B - l * 29.7, b + q * B - l * 150.0
    flach(g, [tuple(o1), tuple(o1 + q * 4.15), tuple(o0 + q * 4.15), tuple(o0)], 15.3, ['KBlechBe', 'KBlechBe', 'KBlechBe', None], 'KDachD')
    flach(g, [(-1630.12, 1551.33), LW, (-1604.85, 1495.92), (-1610.66, 1493.94)], 19.2, ['KBlechBe', None, 'KBlechBe', 'KBlechBe'], 'KDachBe')
    if not lmlib.GROB:
        g.kol([P(0, 0), P(1, 0), P(1, 1), P(0, 1)], ERDE, 21.2)


# ---------- Kranbahn, Rohrbrücken und Fernwärmeleitung
def kranbahn(g, A, B, oben=18.8, felder=7, boden=10.4):
    """Vollwandträger mit Schiene und Laufsteg auf Doppelstützen, am Straßenende ein Treppenturm"""
    w = wand(A, B)
    m = 'KStahlBl'
    for y0, y1, d in ((oben - .86, oben - .80, .20), (oben - .06, oben, .20)):
        quader(g, w, 0, w.L, y0, y1, -d, d, m)
    g.box(w, 0, w.L, oben - .80, oben - .06, -.03, .03, m, faces='fblr' if lmlib.GROB else 'flr', **N0)
    if not lmlib.GROB:
        q = wand(B, A)
        g.rect(q, 0, q.L, oben - .80, oben - .06, .03, m, **N0)
        for i in range(int(w.L / 1.4) + 1):                             # Aussteifungen
            g.box(w, 1.4 * i, 1.4 * i + .03, oben - .80, oben - .06, .03, .18, m, faces='flr', **N0)
        g.box(w, 0, w.L, oben, oben + .10, -.035, .035, 'KStahlB', faces='flrt', **N0)
    quader(g, w, 0, w.L, oben - .22, oben - .14, .24, 1.15, 'KRost')  # Laufsteg zur Halle hin
    reling(g, w, .2, w.L - .2, oben - .14, 1.12, mat=m)
    for i in range(felder + 1):
        s = .9 + (w.L - 3.2) * i / felder
        for k in (0, 1.3):
            quader(g, w, s + k - .12, s + k + .12, boden, oben - .86, -.14, .14, m, 'flr')
        if not lmlib.GROB:
            for y in (13.0, 15.0, 16.9):
                a, b = w.xz(s, 0), w.xz(s + 1.3, 0)
                stab(g, (a[0], y, a[1]), (b[0], y, b[1]), .07, m, 5)
    if lmlib.GROB:
        return
    P = [(2.4, 4.6, 13.4), (-.7, 1.2, 15.1), (2.4, 4.6, 16.9)]          # Podeste mit gegenläufigen Treppen
    for s0, s1, y in P:
        quader(g, w, s0, s1, y - .10, y, -.5, 1.9, 'KRost')
        reling(g, w, s0, s1, y, 1.88, mat=m)
        for s in (s0 + .05, s1 - .05):
            a = w.xz(s, 1.85)
            stab(g, (a[0], boden, a[1]), (a[0], y + 1.05, a[1]), .05, m, 5)
    H = [(-.9, 11.4), (2.4, 13.4), (1.2, 15.1), (2.4, 16.9), (.9, oben - .14)]
    for i, ((sa, ya), (sb, yb)) in enumerate(zip(H[:-1], H[1:])):
        d = .75 + .85 * (i % 2)
        for e in (0, .7):
            a, b = w.xz(sa, d + e - .35), w.xz(sb, d + e - .35)
            stab(g, (a[0], ya, a[1]), (b[0], yb, b[1]), .06, m, 5)
            stab(g, (a[0], ya + 1.0, a[1]), (b[0], yb + 1.0, b[1]), .025, m, 5)
        n = 8
        for j in range(1, n):
            s, y = sa + (sb - sa) * j / n, ya + (yb - ya) * j / n
            g.box(w, s - .12, s + .12, y - .02, y + .02, d - .35, d + .35, 'KRost', **N0)


def fachwerk(g, A, B, unten=16.6, oben=18.7, feld_=4.2, breite=1.6, stuetzen=(), rohre=2, boden=10.4):
    """Fachwerkbrücke aus Stahl, darin silberne Rohre"""
    w = wand(A, B)
    m = 'KStahlBl'
    n = max(1, int(round(w.L / feld_)))
    f = w.L / n
    for d in (-breite / 2, breite / 2):
        for y in (unten, oben):
            g.box(w, 0, w.L, y - .09, y + .09, d - .09, d + .09, m, **N0)
        if lmlib.FLACH:
            continue
        for i in range(n):
            u, k, v = w.xz(f * i, d), w.xz(f * (i + .5), d), w.xz(f * (i + 1), d)
            g.tube(m, [(u[0], unten, u[1]), (k[0], oben, k[1])], .055, 4, **N0)
            g.tube(m, [(k[0], oben, k[1]), (v[0], unten, v[1])], .055, 4, **N0)
    if not lmlib.GROB:
        for i in range(2 * n + 1):                                      # Querriegel oben und unten
            for y in (unten, oben):
                a, b = w.xz(f * i / 2, -breite / 2), w.xz(f * i / 2, breite / 2)
                stab(g, (a[0], y, a[1]), (b[0], y, b[1]), .045, m, 4)
    for i in range(rohre):
        d = (i - (rohre - 1) / 2) * .62
        a, b = w.xz(-.6, d), w.xz(w.L + .2, d)
        g.tube('KRohrS', [(a[0], unten + .42, a[1]), (b[0], unten + .42, b[1])], .22, 6 if lmlib.GROB else 10, **N0)
    for s in stuetzen:
        for d in (-breite / 2, breite / 2):
            a = w.xz(s, d)
            g.tube(m, [(a[0], boden, a[1]), (a[0], unten, a[1])], .13, 5, **N0)
        if not lmlib.GROB:
            for y0, y1 in ((11.6, 14.0), (14.0, unten)):
                a, b = w.xz(s, -breite / 2), w.xz(s, breite / 2)
                stab(g, (a[0], y0, a[1]), (b[0], y1, b[1]), .04, m, 4)


def technik(g):
    kranbahn(g, (-1567.25, 1346.82), (-1512.9, 1358.26))
    fachwerk(g, (-1561.9, 1325.6), (-1507.9, 1336.3), stuetzen=(.1, 15.0, 30.0, 45.0, 53.8))
    fachwerk(g, (-1531.3, 1378.5), (-1518.0, 1381.9), stuetzen=(.1, 13.0), rohre=0)
    # Straßenseite nach dem Foto von 2022: verputzte Mauer, blaues Schiebetor, Stabgitterzaun bis zum beigen Bau
    m = wand((-1572.2, 1369.6), (-1566.9, 1343.5), (-1565.4, 1335.5), (-1563.7, 1323.2))
    s0, s1 = m.c[1], m.c[2]
    g.box(m, s1, m.L, 10.6, 13.0, -.24, 0, 'KPutzBe', faces='flrtb', **N0)
    r = wand((-1563.7, 1323.2), (-1565.4, 1335.5))
    g.rect(r, 0, r.L, 10.6, 13.0, .24, 'KPutzBe', **N0)
    g.box(m, s0, s1, 11.65, 13.05, -.05, 0, 'KStahlBl', **N0)
    if not lmlib.GROB:
        n = int((s1 - s0) / .16)
        for i in range(n):                                             # senkrechte Stäbe des Tors
            k = s0 + (s1 - s0) * (i + .5) / n
            g.box(m, k - .03, k + .03, 11.7, 13.0, 0, .05, 'KStahlBl', faces='flr', **N0)
    hof.zaun(g, [(-1572.2, 1369.6, 11.45), (-1566.9, 1343.7, 11.55)])
    # Braune Rohre über die Fabrikstraße, Unterkante gut 5 m über der Fahrbahn
    a, b = np.array(punkt((-1582.0, 1317.9))), np.array(punkt((-1562.6, 1325.0)))
    n = np.array([-(b - a)[1], (b - a)[0]]) / np.hypot(*(b - a))
    for d, r in ((-.35, .28), (.35, .20)):
        g.tube('KRohrB', [(a[0] + n[0] * d, 17.05, a[1] + n[1] * d), (b[0] + n[0] * d, 17.05, b[1] + n[1] * d)], r, 6 if lmlib.GROB else 10, **N0)
    # Weiße Doppelleitung der Fernwärme an der Bahn und an der langen Halle entlang
    k = np.array(LN) + np.array([.9471722, .3207255]) * 41.6
    l = np.array([-.3207255, .9471722])
    W = [(-1501.6, 1348.6, 10.6), (-1501.9, 1349.4, 15.9), (-1510.0, 1366.0, 15.9), (-1518.1, 1382.5, 16.1), (-1529.6, 1380.3, 16.1), (-1534.2, 1409.5, 16.2),
         (-1539.4, 1412.4, 16.2), (-1536.4, 1417.6, 16.3), (*(k + l * 6.0), 16.5), (*(k + l * 140.0), 16.7)]
    hof.leitung(g, W, r=.36, abstand=1.05, bock=8.0, mat='KWeiss', bockmat='KStahlH', fuss=10.0)


def bau():
    kwlib.ORT[:] = MITTE
    g = Geo()
    halle48(g)
    shedhalle(g)
    gegenueber(g)
    lange_halle(g)
    technik(g)
    return g
