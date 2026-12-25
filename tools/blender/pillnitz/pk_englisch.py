"""Englischer Pavillon im Park: runder Bau mit acht Paaren ionischer Säulen, Balkon mit Eisengitter, Trommel mit Pilasterpaaren und
Bleikuppel. Die Achsen wechseln: zwei Türen (Nord und Süd, zum Teich hin durch ein Foto belegt), zwei Figurennischen, vier Fensterachsen.
Radien und Höhen aus zwei gemeinsam gelösten Fotos, geeicht am DOM1 (Boden 5,15, Balkon 11,65, Kuppel 17,75); Rest 3 Bildpunkte"""
from pillib import *

INFO = info('pk_englisch.glb', 'Englischer Pavillon im Schlosspark Pillnitz', x=9642.46, z=4380.33, yaw=0.0, boden=5.10, flut=.35)
RW, RS, RG, RT = 3.80, 4.28, 4.60, 3.28                           # Wand, Säulenachse, Gebälk, Trommel
PO1, SO, BA = 5.66, 6.40, 11.64                                   # Podest, Oberkante der Postamente, Balkon
STEIN, HELL, HOLZ = 'PiStein', 'PiSandGrau', 'PiRahmenTuerkis'
DC = 5.3                                                          # halber Winkel zwischen den Säulen eines Paares


def kreis(r, a0=0.0, a1=360.0, n=None):
    n = n or max(4, int(abs(a1 - a0) / (18 if lmlib.FLACH else 9 if lmlib.GROB else 4.5)))
    return [(r * math.sin(math.radians(a)), r * math.cos(math.radians(a))) for a in np.linspace(a0, a1, n + 1)]


def ring(g, mat, r, prof, **k):
    g.sweep(mat, kreis(r)[:-1], prof, closed=True, **k)


def scheibe_(g, mat, r0, r1, y, ny=1, alt=.4):
    """Kreisring als ebene Fläche"""
    A, B = np.array(kreis(r0)), np.array(kreis(r1))
    V = np.stack([np.stack([Q[:, 0], np.full(len(Q), y), Q[:, 1]], 1) for Q in (A, B)], 1)
    g.grid(mat, V, np.tile([0, ny, 0.0], V.shape[:2] + (1,)), V[..., [0, 2]], age=alt, ash=0)


def ionisch(g, a):
    """Säule mit attischer Basis und vier schräg gestellten Voluten"""
    x, z = RS * math.sin(math.radians(a)), RS * math.cos(math.radians(a))
    m = dict(age=.4, ash=0)
    w = Wand([(x - z / RS, z + x / RS), (x + z / RS, z - x / RS)])
    g.box(w, .66, 1.34, SO, SO + .07, -.34, .34, HELL, faces='flrt', age=.6, ash=0)
    g.lathe(HELL, (x, z), [(.34, SO + .07), (.35, SO + .11), (.33, SO + .15), (.285, SO + .17), (.29, SO + .20), (.305, SO + .22), (.29, SO + .25), (.265, SO + .27)], 16, **m)
    g.lathe(HELL, (x, z), [(.262, SO + .27), (.26, SO + 1.4), (.245, SO + 2.6), (.22, 10.12), (.24, 10.14), (.24, 10.17), (.22, 10.18)], 14, **m)
    if lmlib.FLACH:
        g.box(w, .70, 1.30, 10.17, 10.42, -.30, .30, HELL, faces='flr', age=.45, ash=0)
        return
    g.lathe(HELL, (x, z), [(.22, 10.18), (.29, 10.24), (.30, 10.29), (.27, 10.33)], 14, **m)
    g.box(w, .67, 1.33, 10.36, 10.42, -.33, .33, HELL, age=.4, ash=0)
    if lmlib.GROB:
        g.box(w, .68, 1.32, 10.18, 10.36, -.31, .31, HELL, faces='flr', age=.45, ash=0)
        return
    for q in (45, 135, 225, 315):
        r = math.radians(a + q)
        c = np.array([x + .30 * math.sin(r), z + .30 * math.cos(r)])
        t = np.array([math.cos(r), -math.sin(r)])
        for s in (-1, 1):                                          # jede Volute zeigt zwei Ansichten
            v = Wand([tuple(c - t * s - np.array([math.sin(r), math.cos(r)]) * 0), tuple(c + t * s)])
            u = Wand([tuple(c + np.array([math.sin(r), math.cos(r)]) * .12 * (-s) + t * s * .055), tuple(c + np.array([math.sin(r), math.cos(r)]) * .12 * s + t * s * .055)])
            g.scheibe(u, u.L / 2, 10.245, [(.125, -.055), (.125, .0), (.075, -.012), (.0, .012)], 9, HELL, age=.4, ash=0)


def palme(g, w, s, y):
    """zwei gekreuzte Palmzweige als Relief"""
    if lmlib.GROB:
        return
    for q in (-1, 1):
        P = [(s - q * .10, y - .12), (s + q * .08, y + .02), (s + q * .24, y + .13), (s + q * .40, y + .14), (s + q * .54, y + .04)]
        X = [w.map(np.array(a), np.array(b), np.array(.03)) for a, b in P]
        g.tube(HELL, X, [.02, .02, .017, .013, .006], 4, age=.5, ash=0)
        for i, u in enumerate(np.linspace(.35, .98, 9)):
            a = np.array([np.interp(u, np.linspace(0, 1, 5), [p[k] for p in P]) for k in (0, 1)])
            for h in (-1, 1):
                l = .17 * math.sin(math.pi * (.25 + u * .7)) + .03
                e = a + np.array([q * l * .75, (-1.0 if h < 0 else .55) * l])
                n = np.array([-(e - a)[1], (e - a)[0]]) / max(1e-6, np.linalg.norm(e - a)) * .022
                k = (a + e) / 2
                S = np.array([a[0], k[0] + n[0], e[0], k[0] - n[0]])
                Y = np.array([a[1], k[1] + n[1], e[1], k[1] - n[1]])
                V, N = w.map(S, Y, np.array([.035, .028, .012, .028]), np.tile([0, 0, 1.0], (4, 1)))
                g.add(HELL, V, N, np.stack([S, Y], 1), [(0, 2, 1), (0, 3, 2)], age=.5, ash=0)


def tuerachse(g, w, s):
    o = Op(s, 1.07, PO1, 8.28)
    g.fenster(w, o, .20, frame=[(.20, 0), (.20, .05), (.12, .06), (.10, .03), (0, .03)], mat=HELL, glas='GlasHaus', holz=HOLZ, cols=2, rows=4, bar=.045, rahmen=.07, sill=False, age=.35, ash=0)
    g.box(w, s - .48, s + .48, PO1, 6.63, -.20, -.13, HOLZ, faces='ft', **N0)
    if not lmlib.GROB:
        g.box(w, s - .5, s + .5, 7.70, 7.80, -.20, -.10, HOLZ, faces='ftb', **N0)
        g.box(w, s - .05, s + .05, PO1, 8.24, -.20, -.10, HOLZ, faces='flr', **N0)
        for q in (-1, 1):
            g.box(w, s + q * .27 - .17, s + q * .27 + .17, PO1 + .22, 6.50, -.14, -.115, HOLZ, faces='flrt', **N0)
    # Verdachung: waagerecht, in der Mitte als Rundbogen aufgebogen, darin der Namenszug im Kranz
    P = [(s - .92, 8.62), (s - .56, 8.62)] + [(s - .56 * math.cos(t), 8.66 + .56 * math.sin(t)) for t in np.linspace(.1, math.pi - .1, 4 if lmlib.GROB else 12)] + [(s + .56, 8.62), (s + .92, 8.62)]
    g.sweep(HELL, P, [(.20, 0), (.20, .17), (.13, .20), (.08, .10), (0, .07), (0, 0)], w=w, plane='v', caps=True, age=.45, ash=0)
    if not lmlib.GROB:
        g.sweep(HELL, [(s + .27 * math.cos(t), 8.72 + .29 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 17)[:-1]], [(.035, 0), (.01, .035), (-.03, 0)], w=w, plane='v', closed=True, age=.55, ash=0)
        for a, b, c, d in ((-.07, 8.58, -.07, 8.88), (-.07, 8.88, .12, 8.88), (-.07, 8.74, .05, 8.74), (-.14, 8.56, .02, 8.86), (.02, 8.86, .15, 8.56), (-.08, 8.66, .10, 8.66)):
            g.tube(HELL, [w.map(np.array(s + a), np.array(b), np.array(.012)), w.map(np.array(s + c), np.array(d), np.array(.012))], .013, 4, age=.55, ash=0)
        g.sweep(HELL, [(s - .62, 9.52), (s - .62, 10.26), (s + .62, 10.26), (s + .62, 9.52)], [(.05, 0), (.04, .03), (0, .03), (-.02, 0)], w=w, plane='v', closed=True, age=.4, ash=0)
    palme(g, w, s, 9.88)
    return [o]


def fensterachse(g, w, s):
    ops = []
    for y0, y1, r in ((6.66, 8.29, 4), (9.30, 10.30, 2)):
        o = Op(s, 1.06, y0, y1)
        g.fenster(w, o, .16, frame=[(.15, 0), (.15, .045), (.09, .055), (.07, .03), (0, .03)], mat=HELL, glas='GlasHaus', holz=HOLZ, cols=2, rows=r if r == 2 else 3, bar=.05, rahmen=.07, sill=False, age=.4, ash=0)
        if not lmlib.GROB:
            g.box(w, s - .66, s + .66, y0 - .10, y0, 0, .08, HELL, age=.5, ash=0)
        ops.append(o)
    if not lmlib.GROB:
        g.between(w, np.linspace(s - .68, s + .68, 5), np.full(5, 8.47), np.full(5, 9.16), .02, STEIN, age=.8, ash=0)
        t = np.linspace(0, 1, 15)
        P = [w.xz(s + 1.16 * (u - .5), .05) for u in t]
        g.tube(HELL, [(p[0], 9.06 - .42 * math.sin(math.pi * u), p[1]) for p, u in zip(P, t)], [.03 + .035 * math.sin(math.pi * u) + .008 * (-1) ** i for i, u in enumerate(t)], 6, age=.7, ash=0)
        for q in (-.58, .58):
            x, z = w.xz(s + q, .05)
            g.tube(HELL, [(x, 9.10, z), (x, 8.85, z), (x, 8.58, z)], [.03, .045, .015], 5, age=.7, ash=0)
    return ops


def nischenachse(g, w, s):
    """hohe Rundbogennische, die Figur steht auf einem Sockel"""
    o = Op(s, 1.16, PO1 + .02, 8.05, 'arch')
    g.nische(w, o, .52, mat=HELL, segs=8, age=.55, ash=0)
    g.sweep(HELL, o.contour(), [(.18, 0), (.18, .05), (.10, .07), (.08, .03), (0, .03), (0, 0)], w=w, plane='v', age=.45, ash=0)
    if not lmlib.FLACH:
        g.box(w, s - .40, s + .40, PO1, 7.12, -.46, -.02, HELL, faces='flrt', age=.5, ash=0)
        g.box(w, s - .46, s + .46, 7.12, 7.20, -.50, .04, HELL, faces='flrtb', age=.5, ash=0)
        x, z = w.xz(s, -.26)
        g.fig('heil_h', x, 7.20, z, w.yaw(s), 1.42, HELL)
    if not lmlib.GROB:                                              # Relief über dem Bogen: gerahmtes Feld mit einer Gehängefigur
        q = [(s - .62, 9.08), (s - .62, 10.18), (s, 10.18), (s + .62, 10.18), (s + .62, 9.08), (s, 9.08)]
        g.sweep(HELL, q, [(.05, 0), (.04, .03), (0, .03), (-.02, 0)], w=w, plane='v', closed=True, age=.4, ash=0)
        for a, y, r, d in ((0, 9.96, .055, .06), (0, 9.82, .09, .06), (-.02, 9.66, .10, .06), (.10, 9.56, .12, .05), (-.13, 9.50, .13, .05), (.16, 9.40, .12, .05), (-.02, 9.36, .14, .06), (-.10, 9.24, .08, .04), (.06, 9.20, .07, .04)):
            g.scheibe(w, s + a, y, [(r, 0), (r * .75, d * .7), (0, d)], 8, HELL, age=.75, ash=0)
    return [o]


def bau():
    g = Geo()
    g.raum = MUSEUM
    # Stufen und Podest
    for i, r in enumerate((5.67, 5.33, 4.99)):
        y0, y1 = 5.12 + .18 * i, 5.30 + .18 * i
        ring(g, STEIN, r, [(0, y0 - (.4 if i == 0 else .02)), (0, y1 - .05), (.03, y1 - .04), (.03, y1), (-.40, y1)], age=.6, ash=.4)
    scheibe_(g, 'PiPlatten', 3.2, 4.62, PO1, alt=.55)
    # Achsen: 0 Süden (Tür), 45 Fenster, 90 Nische
    for i in range(8):
        a = 45.0 * i
        w = Wand(kreis(RW, a - 22.5, a + 22.5, 6 if lmlib.GROB else 12), True, .30)
        ops = (tuerachse if i % 4 == 0 else nischenachse if i % 4 == 2 else fensterachse)(g, w, w.L / 2)
        lochwand(g, w, 0, w.L, PO1 - .05, 10.55, ops, mat=STEIN, age=.35, ash=.2)
        if i % 4:
            u = [(s, 0) for s in np.linspace(0, w.L, 7)]
            if i % 4 != 2:
                g.sweep(STEIN, u, [(.06, PO1 - .02), (.06, 6.34), (.02, 6.38), (0, 6.38)], w=w, age=.6, ash=0)
        # Postament und Säulenpaar
        b = a + 22.5
        for r0, y0, y1, h in ((4.66, PO1 - .02, SO - .06, 9.7), (4.69, SO - .06, SO, 10.0)):
            P = kreis(r0, b - h, b + h, 6) + kreis(RW - .05, b + h, b - h, 1)
            v = Wand([kreis(RW - .1, b - h, b - h + 1, 1)[0]] + kreis(r0, b - h, b + h, 2 if lmlib.GROB else 5) + [kreis(RW - .1, b + h, b + h + 1, 1)[0]])
            g.rect(v, 0, v.L, y0, y1, 0, 'PiMauerDunkel', age=.45, ash=.5)
        g.poly('PiMauerDunkel', [(x, SO, z) for x, z in P], n=(0, 1, 0), age=.5, ash=0)
        for q in (-1, 1):
            ionisch(g, b + q * DC)
        # Pilasterpaar und Fenster der Trommel
        t = Wand(kreis(RT, a - 22.5, a + 22.5, 4 if lmlib.GROB else 10), True, .30)
        o = Op(t.L / 2, 1.04, BA + .02, 14.08)
        g.fenster(t, o, .18, frame=[(.15, 0), (.15, .045), (.09, .055), (.07, .03), (0, .03)], mat=HELL, glas='GlasHaus', holz=HOLZ, cols=2, rows=4, bar=.045, rahmen=.07, sill=False, age=.4, ash=0)
        g.box(t, o.a + .05, o.b - .05, BA, BA + .55, -.18, -.12, HOLZ, faces='ft', **N0)
        lochwand(g, t, 0, t.L, BA - .1, 14.55, [o], mat=STEIN, age=.45, ash=.4)
        k = Wand(kreis(RT, a, a + 45, 4 if lmlib.GROB else 10), True, .30)
        for q in (-1, 1):
            s = k.L / 2 + q * math.radians(5.4) * RT
            g.box(k, s - .19, s + .19, BA, 14.22, 0, .08, STEIN, faces='flr', age=.4, ash=.3)
            if not lmlib.GROB:
                g.sweep(STEIN, [(s - .11, 12.0), (s - .11, 14.0), (s + .11, 14.0), (s + .11, 12.0)], [(.02, .08), (0, .06), (-.02, .08)], w=k, plane='v', closed=True, age=.5, ash=0)
                g.box(k, s - .21, s + .21, 14.22, 14.28, 0, .12, HELL, age=.4, ash=0)
                for j in range(5):
                    g.box(k, s - .17 + j * .072, s - .13 + j * .072, 14.30, 14.43, .08, .12, HELL, faces='flr', age=.4, ash=0)
                for j in (-1, 1):
                    g.scheibe(k, s + j * .19, 14.42, [(.065, 0), (.065, .16), (.03, .17), (0, .14)], 9, HELL, age=.4, ash=0)
            g.box(k, s - .22, s + .22, 14.46, 14.56, 0, .15, HELL, age=.4, ash=0)
    # Gebälk mit Zahnschnitt, Unterseite, Balkonboden
    ring(g, HELL, RG, [(-.10, 10.42), (0, 10.42), (0, 10.53), (.02, 10.54), (.02, 10.66), (.04, 10.67), (.05, 10.74), (.0, 10.78), (0, 11.10), (.04, 11.14)], age=.45, ash=0)
    ring(g, STEIN, RG, [(.04, 11.14), (.04, 11.20), (.05, 11.30), (.13, 11.34), (.20, 11.38), (.21, 11.47), (.26, 11.53), (.26, 11.58), (.02, BA)], age=.75, ash=0)
    if not lmlib.GROB:
        for a in np.arange(0, 360, 360 / 104):
            v = Wand(kreis(RG + .04, a - .8, a + .8, 1))
            g.box(v, 0, v.L, 11.20, 11.29, 0, .06, HELL, faces='flr', age=.55, ash=0)
    scheibe_(g, HELL, RW - .05, RG - .05, 10.43, -1, .55)
    scheibe_(g, 'PiPlatten', RT - .1, RG + .04, BA, 1, .6)
    w = Wand(kreis(RG + .02, 0, 360, 48), True, .4)
    gelaender(g, w, 0, w.L, BA - .01, h=.88, mat='PiGitter')
    # oberes Gebälk, über den Pilasterpaaren vorgezogen
    P = []
    for i in range(8):
        for q, r in ((-22.5, RT + .08), (-13.2, RT + .08), (-13.1, RT), (13.1, RT), (13.2, RT + .08)) if not lmlib.FLACH else ((-22.5, RT + .08), (0, RT + .08)):
            n = 3 if (q, r) == (-13.1, RT) and not lmlib.GROB else 1
            P += [kreis(r, 45 * i + q + 26.2 * j / n, 0, 1)[0] for j in range(n)]
    g.sweep(HELL, P, [(0, 14.52), (.02, 14.60), (.05, 14.66), (.16, 14.72), (.28, 14.78), (.30, 14.84), (.34, 14.90), (.0, 15.0)], closed=True, age=.6, ash=0)
    ring(g, STEIN, RT, [(.14, 14.96), (-.06, 15.02), (-.06, 15.24), (0, 15.28), (0, 15.33), (-.10, 15.34)], age=.55, ash=0)
    ring(g, 'PiBlech', RT, [(-.12, 15.32), (-.12, 15.60), (-.18, 15.64), (-.26, 15.65)], age=.3, ash=0)
    n = 16
    R, H = 3.02, 2.10
    K = [(R * math.cos(t), 15.64 + H * math.sin(t)) for t in np.linspace(0, math.pi / 2 - .08, 5 if lmlib.FLACH else 7 if lmlib.GROB else 11)]
    g.lathe('PiKupferDunkel', (0, 0), K, 32, age=.35, ash=0)
    if not lmlib.GROB:
        for i in range(n):
            a = 2 * math.pi * (i + .5) / n
            g.tube('PiKupferDunkel', [(r * math.sin(a), y + .012, r * math.cos(a)) for r, y in K[::2]], .022, 4, age=.3, ash=0)
    g.lathe('BlechDunkel', (0, 0), [(.30, 17.70), (.26, 17.80), (.20, 17.84), (.12, 18.02), (.10, 18.08)], 12, age=.3, ash=0)
    g.lathe('Gold', (0, 0), [(.0, 18.04), (.13, 18.12), (.19, 18.26), (.13, 18.40), (.03, 18.46), (.02, 18.62), (0, 18.95)], 10, **N0)
    g.kol(kreis(4.66, 0, 360, 16)[:-1], 5.0, 10.4)
    g.kol(kreis(RG + .2, 0, 360, 16)[:-1], 10.4, BA)
    g.kol(kreis(RT + .1, 0, 360, 12)[:-1], BA, 17)
    for i, r in enumerate((5.67, 5.33, 4.99)):
        g.kol(kreis(r, 0, 360, 24)[:-1], 5.0, 5.30 + .18 * i)
    return entdoppeln(g)


def strahler():
    return [((6.6 * math.sin(a), 5.4, 6.6 * math.cos(a)), 90) for a in np.radians([45, 135, 225, 315])]
