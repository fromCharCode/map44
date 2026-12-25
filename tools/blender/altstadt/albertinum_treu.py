"""Albertinum, Seite zum Georg-Treu-Platz: zwei Flügel mit je drei Achsen, Mittelrisalit mit zwei Achsen, zwei toskanische Portale.

Achsen und Höhen aus drei Fotos vom Platz, gemeinsam auf eine Kamera gerechnet; Risalitkanten nach LoD2.
"""
import numpy as np
from albertinumlib import *

OY = .35                                               # die Fotomaße beziehen sich auf eine Bodenlinie, die im Gelände 35 cm höher liegt
INFO = {"file": "albertinum_treu.glb", "x": OX, "z": OZ, "y": OY, "yaw": 0.0, "teilhoehe": 12.0, "zelle": 24.0, "boden": -.35,
        "notes": "Albertinum, Platzseite: Umriss LoD2, Gliederung aus gemeinsam gelösten Fotos."}
w = Seite('N', 'W')
L = w.L
M = 28.85                                              # Mitte des Risalits
R0, R1, RD = M - 5.46, M + 5.46, 1.15
E0, E1, FD = 5.5, L - 5.5, -.30                        # Eckbauten, Flucht der Flügel
ACHSEN = ([8.65, 14.55, 20.65], [37.05, 43.15, 49.05])
PORTALE = (14.55, 43.15)
FUSS = -1.3
_a = lambda s, d, y: (w.xz(s, d)[0] + OX, y, w.xz(s, d)[1] + OZ)
ANSICHTEN = {
    'foto32': ((934.33, 1.98, -223.2), (934.33 + math.sin(math.radians(120.4)) * 30, 1.98 + math.tan(math.radians(18.2)) * 30, -223.2 - math.cos(math.radians(-120.4)) * 30), 51, (285, 42)),
    'foto31': ((934.6, .95, -223.7), (934.6 + math.sin(math.radians(164.8)) * 30, .95 + math.tan(math.radians(20.4)) * 30, -223.7 - math.cos(math.radians(164.8)) * 30), 51, (285, 42)),
    'portal': (_a(14.5, 9, 1.7), _a(14.5, 0, 4.2), 62, (285, 40)), 'risalit': (_a(27, 17, 1.7), _a(28.8, 0, 11.5), 66, (285, 40)),
    'fenster': (_a(18.5, 7.5, 5.5), _a(20.6, 0, 8.6), 66, (285, 40)), 'oben': (_a(24, 12, 17), _a(29, 0, 18), 62, (285, 40)),
    'ecke': (_a(-9, 15, 1.7), _a(5, 0, 9), 62, (285, 40)), 'suedecke': (_a(65, 17, 1.7), _a(50, 0, 9), 62, (285, 40)), 'luft': (_a(10, 62, 46), _a(28, 0, 12), 50, (285, 45)),
    'platz': (_a(30, 42, 1.7), _a(28.5, 0, 9), 62, (285, 40)),
}


def portal(g, s, d, rng, offen=False, schrift_=''):
    """toskanisches Portal: gebänderte Säulen, Gebälk mit Giebel zwischen zwei Postamenten, Rundbogentür. d = Wandflucht des Flügels"""
    k = k_(.56)
    v = d + .55                                        # Vorderfläche des Portalkörpers
    r, yk = 1.50, 2.35
    o = Op(s, 2 * r, FUSS + .6, yk, 'arch', n=18)
    g.panel(w, s - 2.75, s + 2.75, FUSS, 4.40, [o], d=v, mat='Stone', **k)
    wangen(g, w, s - 2.75, s + 2.75, FUSS, 4.40, d - .2, v, **k)
    # Laibung mit Tür: Kämpferholz, Bogenfenster mit zwei Pfosten, zwei Flügel
    g.sweep('Stone', o.contour(), [(0, v), (0, v - (1.0 if offen else .85))], w=w, plane='v', **k)      # bei offenen Flügeln bis an die zurückliegende Glastür
    dt = v - .85
    g.raum = 1
    ob = Op(s, 2 * r, yk + .12, yk + .12, 'arch', n=18)
    bo = Op(s, 2 * r, yk + .0, yk + .0, 'arch', n=18)
    t = np.linspace(s - r, s + r, 25)
    g.between(w, t, np.full(25, yk + .1), bo.hi(t), dt + .02, 'GlasHaus', **N0)
    g.sweep('TuerHolz', bo.contour(), [(0, .10), (-.12, .10), (-.12, 0)], w=w, plane='v', base=dt, **N0)
    for q in (-.36, .36):
        g.box(w, s + q * r - .055, s + q * r + .055, yk, float(bo.hi(s + q * r)) - .04, dt, dt + .12, 'TuerHolz', faces='flr', **N0)
    g.box(w, s - r, s + r, yk - .16, yk + .14, dt, dt + .20, 'TuerHolz', faces='ftb', **N0)
    g.box(w, s - r, s + r, yk + .06, yk + .14, dt, dt + .27, 'TuerHolz', faces='ftb', **N0)
    perlen(g, w, (s - r + .1, yk - .06), (s + r - .1, yk - .06), dt + .20, .16, .045, 0)
    yb = -.42
    for q in (-1, 1):
        a, b = sorted((s + q * .10, s + q * (r - .10)))
        if offen:
            # Flügel stehen nach außen offen, dahinter die Glastür
            g.rect(w, a, b, yb, yk + .05, dt - .10, 'GlasHaus', **N0)
            for x in (a, b):
                g.box(w, x - .05, x + .05, yb, yk - .16, dt - .10, dt - .04, 'TuerHolz', faces='flr', **N0)
            g.box(w, a, b, .55, .67, dt - .10, dt - .04, 'TuerHolz', faces='ftb', **N0)
            x0, z0 = w.xz(s + q * (r - .06), dt + .06)
            x1, z1 = w.xz(s + q * (r + .16), dt + 1.36)
            f = Wand([(x0, z0), (x1, z1)] if q < 0 else [(x1, z1), (x0, z0)])
            for u in (f, Wand([f.xz(f.L, -.07), f.xz(0, -.07)])):
                g.rect(u, 0, u.L, yb, yk - .2, 0, 'TuerHolz', **N0)
                for ya, yo in ((yb + .15, .35), (.50, 1.95)):
                    g.sweep('TuerHolz', [(.14, ya), (.14, yo), (u.L - .14, yo), (u.L - .14, ya)], [(0, 0), (0, .03), (-.06, .03), (-.10, .0)], w=u, plane='v', closed=True, **N0)
            g.box(f, 0, f.L, yk - .22, yk - .2, -.07, 0, 'TuerHolz', faces='t', **N0)
            wangen(g, f, 0, f.L, yb, yk - .2, -.07, 0, 'TuerHolz', 'lr', **N0)
        else:
            g.rect(w, a, b, yb, yk - .16, dt + .03, 'TuerHolz', **N0)
            for ya, yo in ((yb + .16, .50), (.66, 1.30), (1.42, 2.08)):
                for x0, x1 in ((a + .10, (a + b) / 2 - .04), ((a + b) / 2 + .04, b - .10)):
                    g.sweep('TuerHolz', [(x0, ya), (x0, yo), (x1, yo), (x1, ya)], [(0, dt + .03), (0, dt + .07), (-.05, dt + .08), (-.09, dt + .045), (-.13, dt + .045), (-.20, dt + .075)], w=w, plane='v', closed=True, **N0)
                    g.rect(w, x0 + .20, x1 - .20, ya + .20, yo - .20, dt + .075, 'TuerHolz', **N0) if x1 - x0 > .42 and yo - ya > .42 else None
        g.box(w, *sorted((s + q * r, s + q * (r - .10))), yb, yk - .16, dt, dt + .10, 'TuerHolz', faces='flr', **N0)
    g.box(w, s - .10, s + .10, yb, yk - .16, dt, dt + .13, 'TuerHolz', faces='flr', **N0)
    for i in range(6):
        g.scheibe(w, s, yb + .35 + i * .38, [(.035, dt + .13), (.03, dt + .16), (0, dt + .165)], 6, 'TuerHolz', **N0)
    # glatte Bogenquader, Schlussstein als Volutenkonsole
    faecher(g, w, o, v, [.78, .80, .82, .84, .80], .50, rng, aus=.045, halb=math.radians(90), schluss=True, mitte=lambda p: schlussstein(g, w, s, yk + r - .06, 4.40, .52, .34, .34, .55, d0=v))
    x, z = w.xz(s, v + .26)
    g.fig('maske', x, yk + r + .12, z, w.yaw(s), .50)
    # Laibungsquader unterhalb des Kämpfers
    for q in (-1, 1):
        for i in range(5):
            y0 = -.60 + i * .59
            a, b = sorted((s + q * (r + .01), s + q * (r + .42)))
            stein4(g, w, [(a, y0), (a, y0 + .585), (b, y0 + .585), (b, y0)], v, .045, .52, rng, mat='Stone', ash=0, rand=.025)
    # Säulen: attische Basis auf zwei Plinthen, breite Bossentrommel unten und in der Mitte
    for q in (-1, 1):
        x, dd = s + q * 2.28, v + .20
        g.box(w, x - .56, x + .56, FUSS, -.12, v - .1, dd + .58, faces='flrt', **k_(.86))
        g.box(w, x - .47, x + .47, -.12, .06, v - .1, dd + .49, faces='flrt', c=.02, **k_(.74))
        R = .375
        pr = [(R * 1.24, .06), (R * 1.28, .11), (R * 1.24, .17), (R * 1.08, .19), (R * 1.02, .24), (R * 1.10, .28), (R * 1.10, .33), (R, .36)]
        for i, (a, b, u) in enumerate(((.36, .95, 1.0), (.95, 1.55, 1.10), (1.55, 2.12, 1.0), (2.12, 2.72, 1.10), (2.72, 3.86, .97))):
            pr += [(R * u - .02, a + .005), (R * u, a + .03), (R * u * (1 if i < 4 else .93), b - .03), (R * u - .02 if i < 4 else R * .90, b - .005)]
        pr += [(R * .96, 3.88), (R * .96, 3.93), (R * .88, 3.95), (R * .88, 4.06), (R * .98, 4.10), (R * 1.18, 4.20)]
        g.lathe('Stone', (x, dd), pr, 22, w=w, **k_(.58))
        g.box(w, x - .47, x + .47, 4.20, 4.33, v - .1, dd + .47, faces='flrtb', c=.015, **k_(.66))
    # Gebälk mit Verkröpfung, Zahnleiste
    e = 2.78
    P = w.teil(s - e, s + e, v + .18)
    Pz = [w.xz(s - e, d), *P, w.xz(s + e, d)]
    K = [w.xz(s - e, d)] + [w.xz(a, b) for a, b in ((s - e, v + .64), (s - e + 1.0, v + .64), (s - e + 1.0, v + .16), (s + e - 1.0, v + .16), (s + e - 1.0, v + .64), (s + e, v + .64))] + [w.xz(s + e, d)]
    g.sweep('Stone', K, [(-.4, 4.33), (0, 4.33), (0, 4.56), (.04, 4.58), (.04, 4.80), (.09, 4.86), (.09, 4.93), (.02, 4.95), (.02, 5.46), (.08, 5.52), (.12, 5.60), (.14, 5.62)], **k_(.60))
    g.sweep('Stone', K, [(.14, 5.62), (.34, 5.65), (.36, 5.82), (.46, 5.94), (.47, 6.0), (-.7, 6.06)], **k_(.80))
    for q in (-1, 1):
        x = s + q * (e - .5)
        g.box(w, x - .36, x + .36, 6.0, 6.16, d, v + .68, faces='flrt', c=.02, **k_(.88))
        g.box(w, x - .30, x + .30, 6.16, 6.98, d, v + .62, faces='flr', c=.02, **k_(.90))
        rahmenfeld(g, w, x - .20, x + .20, 6.28, 6.88, v + .62, .03, .05, .92)
        g.box(w, x - .38, x + .38, 6.98, 7.14, d, v + .70, faces='flrtb', c=.02, **k_(.94))
    haube(g, w, s, 6.02, 3.86, 'drei', 1.02, .22, v + .60 - d, **k_(.80)) if d > -.05 else g.sweep('Stone', [(s - 1.93, 6.02), (s, 7.04), (s + 1.93, 6.02)], [(.24, d), (.24, v + .56), (.17, v + .56), (.14, v + .46), (.07, v + .40), (.06, v + .24), (0, v + .20), (0, d)], w=w, plane='v', caps=True, **k_(.80))
    giebelfeld(g, w, s, 6.02, 3.80, .98, v + .16, .55)
    if schrift_:
        schrift(g, w, s, 5.03, .36, schrift_, v + .20, 'Milchglas', dick=.14, spat=.20)


def risalit(g, rng):
    B = [M - 2.63, M + 2.63]
    d = RD
    sei, zug = risalit_unten(g, w, R0, R1, d, FD, rng, B, B, fuss=FUSS)
    for s in B:
        balkon(g, w, s, d + .1, 4.05)
    # Hauptgeschoss
    O = [og_fenster(g, w, s, d, True, rng=rng) for s in B]
    lochwand(g, w, R0, R1, 7.0, 14.1, O, d=d, mat='Stone', age=.32, ash=1)
    g.box(w, R0, R1, 7.02, 7.34, d, d + .05, faces='ft', **k_(.45))
    sp = [(s - 1.82, s + 1.82, 0, 20) for s in B]
    for i, (a, b) in enumerate([(8.28, 8.72), (9.40, 9.84), (10.55, 10.99), (11.68, 12.12)]):
        reihe(g, w, R0, R1, a, b, d, sp, 1.30, .5 * (i % 2), .075, .72, rng)
    for s in (R0 + .55, M, R1 - .55):
        rahmenfeld(g, w, s - (.45 if s != M else .80), s + (.45 if s != M else .80), 13.40, 13.92, d, .03, .06, .5)
    g.sweep('Stone', zug, [(0, 13.0), (.05, 13.03), (.05, 13.14), (.0, 13.2)], **k_(.6))
    g.sweep('Stone', zug, [(0, 13.98), (.06, 14.0), (.10, 14.10), (.24, 14.14), (.26, 14.28), (.30, 14.32), (.30, 14.38), (.0, 14.44)], **k_(.66))
    # zweites Obergeschoss
    O = [bogenfenster(g, w, s, d) for s in B]
    lochwand(g, w, R0, R1, 14.38, 19.66, O, d=d, mat='Stone', age=.38, ash=1)
    for s, b in ((R0 + .52, 1.04), (M, 1.76), (R1 - .52, 1.04)):
        # gequaderte Pfeiler: glatte und dunkle Schichten im Wechsel, Kapitell mit Blattreihe
        a, c = s - b / 2, s + b / 2
        g.box(w, a, c, 14.40, 14.72, d, d + .16, faces='flrt', **k_(.6))
        for i, (y0, y1, al) in enumerate(((14.76, 15.62, .72), (15.68, 16.08, .62), (16.14, 17.0, .68), (17.06, 17.60, .60), (17.92, 19.10, .40))):
            c4 = [(a, y0), (a, y1), (c, y1), (c, y0)]
            g.sweep('Stone', c4, [(0, d), (0, d + .09), (-.04, d + .13)], w=w, plane='v', closed=True, **k_(al))
            g.rect(w, a + .04, c - .04, y0 + .04, y1 - .04, d + .13, age=al, ash=0)
            if i == 4:
                rahmenfeld(g, w, a + .10, c - .10, y0 + .12, y1 - .12, d + .13, .03, .06, .45)
        Q = [w.xz(a, d), w.xz(a, d + .13), w.xz(c, d + .13), w.xz(c, d)]
        g.sweep('Stone', Q, [(0, 17.62), (.05, 17.66), (.05, 17.80), (.0, 17.86)], **k_(.6))
        g.sweep('Stone', Q, [(0, 19.14), (.03, 19.18), (0, 19.22), (.03, 19.44), (.10, 19.50), (.10, 19.62), (0, 19.66)], **k_(.55))
        perlen(g, w, (a, 19.34), (c, 19.34), d + .15, .16, .06, .55, .10)
    for s in B:
        zwickel(g, w, s, d, 1.97 / 2 + .58, 17.47, 1.68, 19.60)
    # Gebälk des Risalits
    prof = [(0, 19.62), (.05, 19.62), (.05, 19.76), (.09, 19.78), (.09, 19.92), (.15, 19.98), (.15, 20.06), (.02, 20.10), (.02, 20.86), (.06, 20.88), (.16, 21.05), (.18, 21.08), (.18, 21.36),
            (.66, 21.38), (.68, 21.56), (.73, 21.60), (.80, 21.75), (.83, 21.79), (.83, 21.85), (-.5, 22.02)]
    g.sweep('Stone', zug, prof, **k_(.62))
    g.sweep('Zink', zug, [(.835, 21.84), (.835, 21.865), (-.5, 22.035)], **N0)
    perlen(g, w, (R0 + .02, 20.97), (R1 - .02, 20.97), d + .09, .215, .085, .55, .10)
    modillons(g, [w.xz(R0 - .12, d), w.xz(R1 + .12, d)], 21.07, 21.37, .17, .58, .66, .20, .62, .12)
    for u in sei:
        modillons(g, [u.xz(0, 0), u.xz(u.L, 0)], 21.07, 21.37, .17, .58, .66, .20, .62, .2)
        perlen(g, u, (0, 20.97), (u.L, 20.97), .09, .215, .085, .55, .10)
    for a, b in ((R0 + .28, M - 3.35), (M - 2.05, M - .95), (M + .95, M + 2.05), (M + 3.35, R1 - .28)):
        rahmenfeld(g, w, a, b, 20.22, 20.76, d + .02, .035, .06, .42)
    for q in (-1, 1):
        s = M + q * 2.68
        g.scheibe(w, s, 20.49, [(.42, d + .02), (.42, d + .07), (.34, d + .09), (.30, d + .05), (.22, d + .05), (.19, d + .10), (0, d + .11)], 20, **k_(.42))
    x, z = w.xz(M, d + .06)
    g.fig('kartusche_ak', x, 19.95, z, w.yaw(M), 1.45)
    attika(g, d, sei)


def attika(g, d, sei):
    """gestufter Aufsatz: Eckpfosten, Füllungen, Ankerrelief, Rundbogenfeld"""
    v, h = d - .22, d - 1.05
    k = k_(.86)
    for a, b, y0, y1 in ((R0 + .1, R1 - .1, 21.95, 23.78), (M - 2.75, M + 2.75, 23.78, 24.32), (M - 1.35, M + 1.35, 24.32, 24.98), (M - .80, M + .80, 24.98, 25.50)):
        t = 0 if y0 < 23 else .06
        g.box(w, a, b, y0, y1, h, v - t, faces='flrt', **k)
        u = Wand([w.xz(b, h), w.xz(a, h)])
        g.rect(u, 0, u.L, y0, y1, 0, **k)
        g.sweep('Stone', [w.xz(a, h), w.xz(a, v - t), w.xz(b, v - t), w.xz(b, h)], [(0, y1 - .16), (.05, y1 - .13), (.10, y1 - .10), (.10, y1), (-.3, y1 + .03)], **k_(.95))
    for s in (R0 + .62, R1 - .62):
        g.box(w, s - .5, s + .5, 21.95, 23.86, h - .06, v + .10, faces='flrt', c=.02, **k_(.80))
        g.sweep('Stone', [w.xz(s - .5, h), w.xz(s - .5, v + .10), w.xz(s + .5, v + .10), w.xz(s + .5, h)], [(0, 23.72), (.05, 23.76), (.12, 23.80), (.12, 23.92), (-.5, 23.96)], **k_(.95))
        rahmenfeld(g, w, s - .36, s + .36, 22.30, 23.60, v + .10, .03, .07, .70)
    for q in (-1, 1):
        a, b = sorted((M + q * 2.95, M + q * 4.70))
        rahmenfeld(g, w, a, b, 22.36, 23.50, v, .05, .10, .72)
        g.box(w, *sorted((M + q * 2.75, M + q * 2.40)), 22.0, 24.14, v, v + .06, faces='flrt', **k_(.72))
        a, b = sorted((M + q * .80, M + q * 2.30))
        ranke(g, w, a, b, 22.55, 23.48, v + .02, .85)
        s = M + q * .95
        g.scheibe(w, s, 23.16, [(.24, v), (.24, v + .10), (.15, v + .12), (.12, v + .04), (0, v + .05)], 12, **k_(.85))
    g.box(w, M - .85, M + .85, 22.42, 23.20, v, v + .05, 'TafelBlau', faces='flrt', **N0)
    rahmenfeld(g, w, M - .88, M + .88, 22.38, 23.24, v + .04, .05, .09, .8)
    # Bogenfeld
    r = .72
    c = [(M - r * math.cos(t), 23.98 + r * math.sin(t)) for t in np.linspace(0, math.pi, 15)]
    c = [(M - r, 23.44)] + c + [(M + r, 23.44)]
    g.sweep('Stone', c, [(.14, v), (.14, v + .12), (.04, v + .16), (-.02, v + .06), (-.05, v + .03)], w=w, plane='v', caps=True, **k_(.45))
    P = np.array(c)
    V, N = w.map(P[:, 0], P[:, 1], np.full(len(P), v + .03), np.repeat([[0, 0, 1.0]], len(P), 0))
    g.add('Stone', V, N, P, [(0, i, i + 1) for i in range(1, len(P) - 1)], **k_(.25))
    # Zinkdach hinter dem Aufsatz bis in die Ziegelschräge
    e = -7.0
    A, B, C_, D_ = [(w.xz(a, b)[0], y, w.xz(a, b)[1]) for a, b, y in ((R0 + .2, h, 22.6), (M, h, 24.0), (M, e, 24.0), (R0 + .2, e, 22.6))]
    g.dach('ZinkDach', [A, B, C_, D_], **k_(.4))
    A, B, C_, D_ = [(w.xz(a, b)[0], y, w.xz(a, b)[1]) for a, b, y in ((M, h, 24.0), (R1 - .2, h, 22.6), (R1 - .2, e, 22.6), (M, e, 24.0))]
    g.dach('ZinkDach', [A, B, C_, D_], **k_(.4))
    for s, q in ((R0 + .2, -1), (R1 - .2, 1)):
        u = Wand([w.xz(s, e), w.xz(s, h)]) if q < 0 else Wand([w.xz(s, h), w.xz(s, e)])
        g.rect(u, 0, u.L, 19.5, 22.62, 0, 'ZinkDach', **k_(.4))
        g.sweep('Zink', [u.xz(0, 0), u.xz(u.L, 0)], [(0, 22.50), (.10, 22.54), (.10, 22.64), (-.1, 22.66)], **N0)


def bau():
    g = Geo()
    rng = np.random.default_rng(3107)
    # Sockel und Eckbauten
    fr = [(s - 2.86, s + 2.86) for s in PORTALE]
    sockelgeschoss(g, w, 0, E0, 0, FUSS, rng, enden=(True, False))
    sockelgeschoss(g, w, E1, L, 0, FUSS, rng, enden=(False, True))
    eckblock(g, w, 0, E0, rng)
    eckblock(g, w, E1, L, rng)
    eckwangen(g, w, E0, E1, FD)
    for s0, s1, A in ((E0, R0, ACHSEN[0]), (R1, E1, ACHSEN[1])):
        p = [s for s in PORTALE if s0 < s < s1][0]
        sockelgeschoss(g, w, s0, s1, FD, FUSS, rng, frei=fr, diamant=[s for s in A if s != p])
        fluegel(g, w, s0, s1, A, FD, rng, egfen=[s for s in A if s != p], sperr=[(p - 2.72, p + 2.72, 0, 6.2)], ops=[Op(p, 3.2, 1.9, 4.0)])
        portal(g, p, FD, rng, offen=p > M, schrift_='ALBERTINUM' if p > M else '')
    # Gurtgesimse und Hauptgesims, um die Eckbauten verkröpft; am Risalit laufen sie gegen dessen Seitenwand
    for st, li, re in (([(0, E0, 0), (E0, R0, FD)], True, False), ([(R1, E1, FD), (E1, L, 0)], False, True)):
        Z = w.zug(st, li, re)
        g.sweep('Stone', Z, GURT, **k_(.62))
        g.sweep('Zink', Z, [(.425, 6.895), (.425, 6.915), (.0, 7.045)], **N0)
        g.sweep('Stone', Z, GURT2, **k_(.58))
        hauptgesims(g, w, st, li, re)
    risalit(g, rng)
    dachflaeche(g, 'N', 'W')
    dachrand(g, w, 'N', 'W')
    # Zwickel im Dachgraben zwischen der Traufe hier und dem Giebelrisalit der Elbseite
    g.poly('Zink', [(x - OX, 19.42, z - OZ) for x, z in ((975.6, -219.6), (976.6, -220.1), (978.1, -218.3), (980.0, -215.7), (979.4, -215.2), (978.3, -216.4), (976.9, -218.0))], n=(0, 1, 0), **N0)
    # Fallrohre in den Winkeln neben Risalit und Eckbauten
    for s, q in ((E0 + .16, 1), (R0 - .18, -1), (R1 + .18, 1), (E1 - .16, -1)):
        rohr(g, w, s, 2.05, 18.55, FD + .12, .065, 'Zink')
        rohr(g, w, s, FUSS + .4, 1.95, FD + .60, .065, 'Zink')
        a, b = w.xz(s, FD + .12), w.xz(s, FD + .60)
        g.tube('Zink', [(a[0], 2.10, a[1]), (b[0], 1.92, b[1])], .065, 7, **N0)
    return g


def strahler():
    return []
