"""Albertinum, die beiden Stadtseiten: lange Front nach Südwesten mit Dreiachsenrisalit und Genius, Schmalseite nach Südosten mit Haupteingang und Saxonia.

Umriss LoD2, Achsen aus einem Luftbild und Schrägaufnahmen der Südostseite, Höhenplan wie an der Platzseite.
"""
import numpy as np
from albertinumlib import *

OY = .35
INFO = {"file": "albertinum_stadt.glb", "x": OX, "z": OZ, "y": OY, "yaw": 0.0, "teilhoehe": 12.0, "zelle": 24.0, "boden": -.35,
        "notes": "Albertinum, Stadtseiten: Umriss LoD2, Gliederung aus Luftbild und Schrägaufnahmen."}
sw, so = Seite('W', 'S'), Seite('S', 'O')
FUSS = -1.3
# Südwestseite
M1 = 52.6
A0, A1, AD, MD = M1 - 9.2, M1 + 9.2, 1.0, 1.64           # Risalit, seine Flucht, Flucht des Mittelteils
MB = 3.72                                               # halbe Breite des Mittelteils
AX1 = ([5.1 + 6.72 * i for i in range(6)], [67.2 + 6.74 * i for i in range(6)])
RX1 = [M1 - 6.5, M1, M1 + 6.5]
# Südostseite
M2 = 28.25
B0, B1, BD, FD = M2 - 5.75, M2 + 5.75, 1.30, -.35
E0, E1 = 5.5, so.L - 5.3
AX2 = ([8.3, 13.8, 19.3], [37.2, 42.7, 48.2])
_a = lambda w, s, d, y: (w.xz(s, d)[0] + OX, y, w.xz(s, d)[1] + OZ)
ANSICHTEN = {
    'sw_foto': (_a(sw, 108, 21, 2.6), _a(sw, 48, 0, 10.5), 44, (200, 42)), 'sw_mitte': (_a(sw, 44, 26, 2.2), _a(sw, 53, 0, 12), 62, (200, 42)),
    'sw_oben': (_a(sw, 60, 15, 19), _a(sw, 52.6, 0, 19), 66, (200, 42)), 'sw_portal': (_a(sw, 50, 10, 2.2), _a(sw, 53, 0, 5), 68, (200, 40)),
    'so_foto': (_a(so, 62, 22, 3.0), _a(so, 30, 0, 11), 62, (150, 40)), 'so_mitte': (_a(so, 30, 26, 3.0), _a(so, 28.2, 0, 12.5), 60, (150, 40)),
    'so_oben': (_a(so, 25, 13, 19), _a(so, 28.3, 0, 19), 66, (150, 40)), 'so_portal': (_a(so, 31, 10, 3.0), _a(so, 28, 0, 5), 68, (150, 40)),
    'ecke': (_a(so, -22, 26, 3.0), _a(so, 2, 0, 11), 62, (175, 40)), 'luft': ((950, 75, -20), (1000, 8, -140), 48, (190, 45)),
}


def mitteltuer(g, w, s, d, rng):
    """Mittelachse der langen Front: Rundbogentür mit bärtiger Maske im Schlussstein; d = Rustikaebene"""
    o = Op(s, 1.90, -.35, 3.75, 'arch', n=14)
    r = .95
    dt = d - .75
    g.sweep('Stone', o.contour(), [(0, d + .02), (0, dt)], w=w, plane='v', **k_(.6))
    t = np.linspace(s - r, s + r, 21)
    bo = Op(s, 1.9, 3.75, 3.75, 'arch', n=14)
    g.between(w, t, np.full(21, 3.2), bo.hi(t), dt + .02, 'GlasHaus', **N0)
    g.box(w, s - .04, s + .04, 3.2, 4.66, dt, dt + .09, 'TuerHolz', faces='flr', **N0)
    g.box(w, s - r, s + r, 3.05, 3.25, dt, dt + .14, 'TuerHolz', faces='ftb', **N0)
    for q in (-1, 1):
        a, b = sorted((s + q * .02, s + q * r))
        g.rect(w, a, b, -.3, 3.05, dt + .03, 'TuerHolz', **N0)
        for ya, yo in ((-.12, .55), (.72, 1.75), (1.92, 2.92)):
            g.sweep('TuerHolz', [(a + .11, ya), (a + .11, yo), (b - .11, yo), (b - .11, ya)], [(0, dt + .03), (0, dt + .07), (-.05, dt + .08), (-.10, dt + .04), (-.16, dt + .07)], w=w, plane='v', closed=True, **N0)
    g.box(w, s - .07, s + .07, -.3, 3.05, dt, dt + .11, 'TuerHolz', faces='flr', **N0)
    sp = faecher(g, w, o, d, [.86, .84, .82, .80, .78], .70, rng, halb=math.radians(90), mitte=lambda p: schlussstein(g, w, s, 3.75 + r - .04, 5.72, .60, .44, .26, .55, d0=d))
    x, z = w.xz(s, d + .22)
    g.fig('maske', x, 4.98, z, w.yaw(s), .66)
    # Laibungsquader bis zum Sockel
    for q in (-1, 1):
        for i in range(4):
            a, b = sorted((s + q * r, s + q * (r + (.80 if i % 2 else .52))))
            stein4(g, w, [(a, 1.90 + i * .4625), (a, 1.90 + (i + 1) * .4625), (b, 1.90 + (i + 1) * .4625), (b, 1.90 + i * .4625)], d, .07, .72, rng)
        a, b = sorted((s + q * r, s + q * 1.45))
        g.box(w, a, b, FUSS, 1.95, d - .1, d + .37, faces='flrt', c=.02, **k_(.85))
    return o, sp + [(s - r - .80, s + r + .80, 1.9, 3.76)]


def risalit_sw(g, rng):
    w = sw
    o, sp = mitteltuer(g, w, M1, AD + .10, rng)
    F = [M1 - 6.5, M1 + 6.5]
    sei, zug = risalit_unten(g, w, A0, A1, AD, 0, rng, F, F, frei=[(M1 - 1.45, M1 + 1.45)], sperr=sp, ops=[o])
    for s in RX1:
        balkon(g, w, s, AD + .1, 4.05)
    # Hauptgeschoss: drei Säulenädikulen, Mittelteil mit eigener Flucht
    O = [og_fenster(g, w, s, AD, True, rng=rng) for s in RX1]
    lochwand(g, w, A0, A1, 7.0, 14.1, O, d=AD, mat='Stone', age=.32, ash=1)
    g.box(w, A0, A1, 7.02, 7.34, AD, AD + .05, faces='ft', **k_(.45))
    for i, (a, b) in enumerate([(8.28, 8.72), (9.40, 9.84), (10.55, 10.99), (11.68, 12.12)]):
        reihe(g, w, A0, A1, a, b, AD, [(s - 1.82, s + 1.82, 0, 20) for s in RX1], 1.30, .5 * (i % 2), .075, .72, rng)
    for s in (A0 + .62, M1 - 3.25, M1 + 3.25, A1 - .62):
        rahmenfeld(g, w, s - .46, s + .46, 13.36, 13.90, AD, .03, .06, .5)
    KR = [(A0, 0), (A0, AD), (M1 - MB - .35, AD), (M1 - MB - .35, MD), (M1 + MB + .35, MD), (M1 + MB + .35, AD), (A1, AD), (A1, 0)]
    K = [w.xz(*q) for q in KR]
    g.sweep('Stone', K, GURT3, **k_(.66))
    # Deckplatte und Untersicht des vorgezogenen Mittelteils
    X = [(M1 - MB - .35, AD), (M1 - MB - .35, MD), (M1 + MB + .35, MD), (M1 + MB + .35, AD)]
    for y, n in ((14.44, 1), (13.98, -1)):
        g.poly('Stone', [(w.xz(*q)[0], y, w.xz(*q)[1]) for q in X], n=(0, n, 0), **k_(.7))
    # oberes Geschoss
    O = [saeulenbogen(g, w, s, AD, 2.36, 14.50, 17.45, 19.62) for s in RX1]
    lochwand(g, w, A0, A1, 14.38, 19.66, O, d=AD, mat='Stone', age=.38, ash=1)
    for q in (-1, 1):
        # gekuppelte Säulen zu beiden Seiten der Mittelachse, die innere trägt die Verkröpfung
        for u, d in ((MB - .32, AD + .30), (MB + .72, AD + .14)):
            s = M1 + q * u
            g.box(w, s - .47, s + .47, 14.40, 14.86, AD, d + .48, faces='flrt', c=.02, **k_(.62))
            g.column((s, d), .345, 14.86, 19.62, w=w, hc=.86, segs=20, age=.42, ash=0)
        s = M1 + q * (MB - .32)
        g.box(w, s - .40, s + .40, 14.86, 19.62, AD, AD + .10, faces='flr', **k_(.40))
        # Eckpfeiler mit Füllung
        s = M1 + q * 8.62
        wandpilaster(g, w, s, 1.10, .16, 14.40, 19.62, AD, .38, hb=.46, hc=.62)
    for u, q in ((sei[0], -1), (sei[1], 1)):
        g.box(u, 0, u.L, 14.40, 14.86, 0, .05, faces='ft', **k_(.5))
    G = [w.xz(*q) for q in [(A0, 0), (A0, AD), (M1 - MB, AD), (M1 - MB, MD), (M1 + MB, MD), (M1 + MB, AD), (A1, AD), (A1, 0)]]
    # Untersicht des vorgezogenen Gebälks
    X = [(M1 - MB, AD), (M1 - MB, MD), (M1 + MB, MD), (M1 + MB, AD)]
    g.poly('Stone', [(w.xz(*q)[0], 19.62, w.xz(*q)[1]) for q in X], n=(0, -1, 0), **k_(.6))
    gebaelk(g, G)
    # Attika: Eckpfeiler, Balusterfelder, Sockel der Gruppe
    h, v = AD - 1.0, AD - .10
    for q in (-1, 1):
        s = M1 + q * 8.35
        attikawand(g, w, s - .75, s + .75, 21.95, 24.05, h, v + .02)
        rahmenfeld(g, w, s - .50, s + .50, 22.42, 23.62, v + .02, .03, .07, .7)
        a, b = sorted((M1 + q * (MB + .15), M1 + q * 7.60))
        g.balustrade(w, a, b, 21.98, h=1.50, dep=.40, d=v - .35, step=.36, r=.115, age=.72)
        g.rect(Wand([w.xz(b, v - .62), w.xz(a, v - .62)]), 0, b - a, 21.95, 22.2, 0, **k_(.7))
    attikawand(g, w, M1 - MB - .15, M1 + MB + .15, 21.95, 23.55, h - .4, MD - .12)
    for a, b in ((M1 - 3.45, M1 - 2.35), (M1 - 2.05, M1 + 2.05), (M1 + 2.35, M1 + 3.45)):
        rahmenfeld(g, w, a, b, 22.34, 23.16, MD - .12, .035, .08, .7)
    gruppe(g, w, M1, (h - .4 + MD - .12) / 2 + .1, 23.57, 'stadt')
    # Zinkdach hinter dem Aufsatz
    aufsatzdach(g, w, A0 + .1, A1 - .1, h, 22.3, 23.3)


def aufsatzdach(g, w, a, b, h, y0, y1, e=-7.2):
    """flaches Zinksatteldach hinter der Attika bis in die Ziegelschräge, mit seitlichen Wangen"""
    m = (a + b) / 2
    P = lambda s, d, y: (w.xz(s, d)[0], y, w.xz(s, d)[1])
    n = max(1, int((b - a) / 2 / 5))
    for i in range(n):
        s0, s1 = a + (m - a) * i / n, a + (m - a) * (i + 1) / n
        f = lambda s: y0 + (y1 - y0) * (s - a) / (m - a)
        g.dach('ZinkDach', [P(s0, h, f(s0)), P(s1, h, f(s1)), P(s1, e, f(s1)), P(s0, e, f(s0))], **k_(.4))
        s0, s1 = 2 * m - s0, 2 * m - s1
        f = lambda s: y0 + (y1 - y0) * (b - s) / (b - m)
        g.dach('ZinkDach', [P(s1, h, f(s1)), P(s0, h, f(s0)), P(s0, e, f(s0)), P(s1, e, f(s1))], **k_(.4))
    for s, q in ((a, -1), (b, 1)):
        u = Wand([w.xz(s, e), w.xz(s, h)]) if q < 0 else Wand([w.xz(s, h), w.xz(s, e)])
        g.rect(u, 0, u.L, 19.3, y0 + .02, 0, 'ZinkDach', **k_(.4))
        g.sweep('Zink', [u.xz(0, 0), u.xz(u.L, 0)], [(0, y0 - .10), (.10, y0 - .06), (.10, y0 + .04), (-.1, y0 + .06)], **N0)


def eingang(g, w, s, d, rng):
    """Haupteingang: tiefer Bogengang mit Medusenhaupt, hinten die Glasfront; d = Rustikaebene"""
    r, yk = 1.55, 3.95
    o = Op(s, 2 * r, .0, yk, 'arch', n=20)
    dt = d - 2.4
    # Laibung aus glatten Quadern, Untersicht des Bogens kassettiert
    g.sweep('Stone', [(x, max(y, -.9)) for x, y in o.contour()], [(0, d + .02), (0, dt)], w=w, plane='v', age=.42, ash=1)
    g.raum = 5
    t = np.linspace(s - r, s + r, 25)
    bo = Op(s, 2 * r, yk, yk, 'arch', n=20)
    g.between(w, t, np.full(25, -.3), bo.hi(t), dt + .02, 'GlasHaus', **N0)
    for x in (-r + .05, -.80, 0, .80, r - .05):
        y = float(bo.hi(s + x)) if abs(x) < r - .06 else yk
        g.box(w, s + x - .04, s + x + .04, -.4, y, dt, dt + .12, 'Edelstahl', faces='flr', **N0)
    for y in (2.35, yk):
        g.box(w, s - r, s + r, y - .05, y + .05, dt, dt + .12, 'Edelstahl', faces='ftb', **N0)
    for q in (-1, 1):
        g.tube('Edelstahl', [w.xz(s + q * .10, dt + .20)[0:1] + (.55,) + w.xz(s + q * .10, dt + .20)[1:], w.xz(s + q * .10, dt + .20)[0:1] + (1.75,) + w.xz(s + q * .10, dt + .20)[1:]], .02, 6, **N0)
    # Fußboden des Bogengangs auf Höhe der Schwelle
    g.box(w, s - r, s + r, -.75, .62, dt, d + .30, 'Granit', faces='ft', **N0)
    sp = faecher(g, w, o, d, [1.06, 1.02, .98, .94, .90, .86], .52, rng, halb=math.radians(90), aus=.12, mitte=lambda p: schlussstein(g, w, s, yk + r - .05, 6.16, .74, .52, .36, .45, d0=d))
    x, z = w.xz(s, d + .28)
    g.fig('maske', x, 5.62, z, w.yaw(s), .98)
    for q in (-1, 1):
        for i in range(4):
            a, b = sorted((s + q * r, s + q * (r + (.95 if i % 2 else .62))))
            stein4(g, w, [(a, 2.10 + i * .4625), (a, 2.10 + (i + 1) * .4625), (b, 2.10 + (i + 1) * .4625), (b, 2.10 + i * .4625)], d, .09, .6, rng)
        a, b = sorted((s + q * r, s + q * (r + .42)))
        g.box(w, a, b, FUSS, 2.12, d - .1, d + .40, faces='flrt', c=.02, **k_(.8))
    return o, sp + [(s - r - .95, s + r + .95, 1.9, yk + .01)]


def risalit_so(g, rng):
    w = so
    d = BD
    o, sp = eingang(g, w, M2, d + .10, rng)
    F = [M2 - 3.9, M2 + 3.9]
    sei, zug = risalit_unten(g, w, B0, B1, d, FD, rng, (), F, frei=[(M2 - 1.97, M2 + 1.97)], sperr=sp, ops=[o])
    X = [M2 - 3.4, M2, M2 + 3.4]
    # Hauptgeschoss: Stichbogenfenster zwischen gebänderten Pfeilern, darüber Volutenkonsolen bis unter die Brüstung
    O = []
    for s in X:
        q = Op(s, 1.90, 7.50, 11.05, 'seg', .30)
        g.raum = 5
        g.fenster(w, q, .50, d=d, frame=[(.17, 0), (.17, .07), (.12, .09), (.04, .05), (0, .05)], cols=1, rows=1, rahmen=.09, glas='GlasHaus', holz='Rahmen', **k_(.4))
        holzkreuz(g, w, q, d - .48, 10.0)
        g.box(w, s - 1.12, s + 1.12, 7.36, 7.50, d, d + .15, faces='flrt', **k_(.55))
        O.append(q)
        schlussstein(g, w, s, 11.40, 13.0, .56, .42, .36, .5, d0=d)
        vor, g.grp = g.grp, 'nah'
        for u in (-.24, .24):
            g.scheibe(w, s + u, 12.74, [(.15, d + .30), (.15, d + .44), (.08, d + .47), (0, d + .48)], 9, **k_(.55))
        g.grp = vor
        for u in (-1, 1):
            stein4(g, w, [(s + u * .62 - .30, 11.50), (s + u * .62 - .30, 12.10), (s + u * .62 + .30, 12.10), (s + u * .62 + .30, 11.50)], d, .08, .55, rng)
    lochwand(g, w, B0, B1, 7.0, 14.45, O, d=d, mat='Stone', age=.34, ash=1)
    g.box(w, B0, B1, 7.02, 7.34, d, d + .05, faces='ft', **k_(.45))
    for i, (a, b) in enumerate([(8.14, 8.60), (9.20, 9.67), (10.35, 10.80), (11.52, 11.96)]):
        reihe(g, w, B0, B1, a, b, d, [(s - 1.14, s + 1.14, 0, 20) for s in X], 1.6, 0, .085, .70, rng)
    # Brüstung als Balkonkasten vor dem oberen Geschoss
    v = d + .62
    P = [w.xz(B0 + .02, d), w.xz(B0 + .02, v), w.xz(B1 - .02, v), w.xz(B1 - .02, d)]
    g.sweep('Stone', P, [(-.62, 12.84), (-.30, 12.86), (-.26, 12.98), (-.10, 13.02), (-.06, 13.12), (.0, 13.14), (.0, 13.26), (-.04, 13.30), (-.04, 14.12), (.02, 14.16), (.10, 14.26), (.10, 14.38), (-.62, 14.44)], **k_(.46))
    n = 7
    for i in range(n):
        a = B0 + .32 + (B1 - B0 - .64) * i / n
        rahmenfeld(g, w, a + .08, a + (B1 - B0 - .64) / n - .08, 13.44, 13.98, v - .04, .03, .06, .42)
    # Säulenstellung
    O = [saeulenbogen(g, w, s, d, 1.98, 14.50, 17.50, 19.62, aussen=.46) for s in X]
    lochwand(g, w, B0, B1, 14.38, 19.66, O, d=d, mat='Stone', age=.36, ash=1)
    for u in (-5.1, -1.7, 1.7, 5.1):
        s = M2 + u
        g.box(w, s - .47, s + .47, 14.40, 14.80, d, d + .84, faces='flrtb', c=.02, **k_(.5))
        g.column((s, d + .38), .36, 14.80, 19.62, w=w, hc=.88, segs=22, age=.40, ash=0)
        g.box(w, s - .34, s + .34, 14.80, 19.62, d, d + .06, faces='flr', **k_(.38))
    for u in sei:
        g.box(u, 0, u.L, 14.40, 14.80, 0, .05, faces='ft', **k_(.5))
    e = d + .74
    X4 = [(B0, d), (B0, e), (B1, e), (B1, d)]
    g.poly('Stone', [(w.xz(*q)[0], 19.62, w.xz(*q)[1]) for q in X4], n=(0, -1, 0), **k_(.55))
    gebaelk(g, [w.xz(B0, FD), w.xz(B0, e), w.xz(B1, e), w.xz(B1, FD)])
    # niedrige Attika mit dem Sockel der Saxonia
    h, v = d - .55, e - .10
    for q in (-1, 1):
        s = M2 + q * 5.0
        attikawand(g, w, s - .62, s + .62, 21.95, 23.05, h, v)
        a, b = sorted((M2 + q * 2.05, M2 + q * 4.38))
        attikawand(g, w, a, b, 21.95, 22.85, h + .15, v - .15)
        rahmenfeld(g, w, a + .2, b - .2, 22.24, 22.56, v - .15, .03, .06, .7)
    attikawand(g, w, M2 - 2.10, M2 + 2.10, 21.95, 23.95, h - .75, v + .08, .55)
    rahmenfeld(g, w, M2 - 1.80, M2 + 1.80, 22.40, 23.50, v + .08, .035, .08, .45)
    gruppe(g, w, M2, (h - .75 + v + .08) / 2 + .1, 23.97, 'saxonia')
    aufsatzdach(g, w, B0 + .1, B1 - .1, h, 22.2, 22.9)


def bau():
    g = Geo()
    rng = np.random.default_rng(3108)
    # lange Front
    w = sw
    for s0, s1, A, en in ((0, A0, AX1[0], (True, False)), (A1, w.L, AX1[1], (False, True))):
        sockelgeschoss(g, w, s0, s1, 0, FUSS, rng, enden=en, diamant=A)
        fluegel(g, w, s0, s1, A, 0, rng)
        Z = w.zug([(s0, s1, 0)], *en)
        g.sweep('Stone', Z, GURT, **k_(.62))
        g.sweep('Zink', Z, [(.425, 6.895), (.425, 6.915), (.0, 7.045)], **N0)
        g.sweep('Stone', Z, GURT2, **k_(.58))
        hauptgesims(g, w, [(s0, s1, 0)], *en)
    risalit_sw(g, rng)
    dachflaeche(g, 'W', 'S')
    dachrand(g, w, 'W', 'S')
    for s in (A0 - .18, A1 + .18):
        rohr(g, w, s, 2.05, 18.55, .12, .065, 'Zink')
        rohr(g, w, s, FUSS + .4, 1.95, .60, .065, 'Zink')
        a, b = w.xz(s, .12), w.xz(s, .60)
        g.tube('Zink', [(a[0], 2.10, a[1]), (b[0], 1.92, b[1])], .065, 7, **N0)
    # Schmalseite
    w = so
    tuer_o = Op(E1 + 2.65, 1.25, FUSS + .9, 3.55)
    sockelgeschoss(g, w, 0, E0, 0, FUSS, rng, enden=(True, False))
    sockelgeschoss(g, w, E1, w.L, 0, FUSS, rng, enden=(False, True), frei=[(E1 + 1.95, E1 + 3.35)])
    eckblock(g, w, 0, E0, rng)
    eckblock(g, w, E1, w.L, rng, sperr=[(E1 + 1.95, E1 + 3.35, 0, 3.9)], ops=[tuer_o])
    eckwangen(g, w, E0, E1, FD)
    s = E1 + 2.65
    g.sweep('Stone', [(s - .625, FUSS), (s - .625, 3.55), (s + .625, 3.55), (s + .625, FUSS)], [(.22, .08), (.22, .16), (.06, .16), (0, .12), (0, -.35)], w=w, plane='v', **k_(.6))
    tuer(g, w, s, 1.25, FUSS + .9, 3.55, -.30, 1, 4, 'TuerHolz')
    g.box(w, s - .70, s + .70, 3.62, 3.9, 0, .12, faces='flrtb', **k_(.7))
    for q in (-1, 1):
        a, b = sorted((s + q * .63, s + q * .72))
        g.box(w, a, b, FUSS, 2.1, -.05, .47, faces='flrt', **k_(.85))
    for s0, s1, A in ((E0, B0, AX2[0]), (B1, E1, AX2[1])):
        sockelgeschoss(g, w, s0, s1, FD, FUSS, rng, diamant=A)
        fluegel(g, w, s0, s1, A, FD, rng, pil=1.80)
    for st, li, re in (([(0, E0, 0), (E0, B0, FD)], True, False), ([(B1, E1, FD), (E1, w.L, 0)], False, True)):
        Z = w.zug(st, li, re)
        g.sweep('Stone', Z, GURT, **k_(.62))
        g.sweep('Zink', Z, [(.425, 6.895), (.425, 6.915), (.0, 7.045)], **N0)
        g.sweep('Stone', Z, GURT2, **k_(.58))
        hauptgesims(g, w, st, li, re)
    risalit_so(g, rng)
    dachflaeche(g, 'S', 'O')
    dachrand(g, w, 'S', 'O')
    for s in (B0 - .18, B1 + .18, E0 + .16, E1 - .16):
        rohr(g, w, s, 2.05, 18.55, FD + .12, .065, 'Zink')
        rohr(g, w, s, FUSS + .4, 1.95, FD + .60, .065, 'Zink')
        a, b = w.xz(s, FD + .12), w.xz(s, FD + .60)
        g.tube('Zink', [(a[0], 2.10, a[1]), (b[0], 1.92, b[1])], .065, 7, **N0)
    return g


def strahler():
    return []
