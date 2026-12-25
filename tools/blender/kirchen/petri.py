"""St.-Petri-Kirche Dresden, Großenhainer Platz (Julius Zeißig, 1889 bis 1890, Chorumgang mit Sakristei Schilling & Graebner 1906 bis 1907):
Backsteinbau mit eingestelltem Westturm, Querhaus, Chor aus fünf Zehneckseiten und niedrigem Umgang.

Rahmen: Mitte des Grundrisses im Stadtmodell (DESNATPU1000Eesd), x nach Osten längs der Kirche, z nach Süden, y über 0,59.
Grundriss aus LoD2, Dachformen aus DOM1, Höhen aus sechs gemeinsam gelösten Fotokameras (±0,3 bis 0,4 m).
Nicht belegt: Breite und Oberkante der Langhausfenster (Bäume), Fenster des westlichen Querhausanbaus, Südwand des Umgangs, Ostseite des Turms.
Das Medaillon über dem Ostportal (1909) ist nur als Farbeindruck angelegt.
"""
import kirchenlib
from kirchenlib import *

INFO = {"file": "petri.glb", "x": 477.084, "z": -2504.774, "y": 0.59, "yaw": 26.509, "teilhoehe": 30.0, "zelle": 80.0, "boden": -.1, "glied": .10,
        "notes": "St.-Petri-Kirche: Westturm mit Zwerggalerie, Portal und Ecktürmchen, Treppentürme, Querhaus, Chor, Umgang mit Ostportal"}
B, F, S, D, GL, GM = 'ZiegelPetri', 'FormPetri', 'SandPetri', 'Schiefer', 'GlasKirche', 'GlasPetri'
UK, FB = -1.2, 1.45                                          # Unterkante im Boden, Schwelle des Westportals
SK, GU, KA, KP, TR = 1.92, 10.80, 11.16, 13.04, 14.20        # Sockel, Gurtgesims, Galeriefuß, Kämpfer, Traufgesims am Turmfuß
TX, TA = -18.79, 3.87                                        # Turmachse, halbe Breite
XF, XP, PX0, PX1, PZ0, PZ1 = -22.95, -24.05, -23.25, -21.22, 2.90, 4.62      # Westwand, Portalbau, Eckvorlage
TC, RT = (-17.6, 5.31), 1.97                                 # Treppenturm
NZ, QX, QB, QZ = 6.285, 3.45, 5.95, 13.5                     # Schiffswand, Querhaus: Achse, halbe Breite, Giebelwand
CX, CR = 12.49, 7.2                                          # Chor
W1, H0 = dict(ash=1.0, age=.40), dict(ash=0.0, age=.40)
SAND = dict(ash=0.0, age=.46)
FRONT = [(-19.0, -TA), (PX1, -TA), (PX1, -PZ1), (PX0, -PZ1), (PX0, -PZ0), (XF, -PZ0), (XF, PZ0), (PX0, PZ0), (PX0, PZ1), (PX1, PZ1), (PX1, TA), (-19.0, TA)]


def sockel(g, pfad, y=SK, aus=.13, caps=True, kante=S, alter=.45, quader=()):
    """Bruchstein mit Sandsteinkante, darüber ein Backsteinabsatz"""
    g.sweep('BruchPetri', pfad, [(aus, UK), (aus, y - .34)], caps=False, uvy=True, ash=1.0, age=alter)
    g.sweep(kante, pfad, [(aus - .02, y - .34), (aus + .05, y - .32), (aus + .06, y - .16), (0, y)], caps=caps, **SAND)
    if y > 1:
        g.sweep(B, pfad, [(.06, y - .02), (.06, y + .74), (0, y + .82)], caps=caps, ash=1.0, age=.45, uvy=True)
    if quader and not lmlib.GROB:                            # Sandsteinquader an den Ecken, abwechselnd Läufer und Binder
        gr, g.grp = g.grp, 'nah'
        ho, n = (y - .36 + .02) / 4, 4
        for e in quader:
            a, c, b = (np.array(pfad[i], float) for i in (e - 1, e, e + 1))
            u, v = (a - c) / np.linalg.norm(a - c), (b - c) / np.linalg.norm(b - c)
            for i in range(n):
                l0, l1 = (.62, .34) if i % 2 else (.34, .62)
                y0 = i * ho
                g.sweep(S, [tuple(c + u * l0), tuple(c), tuple(c + v * l1)], [(aus - .01, y0), (aus + .012, y0 + .012), (aus + .012, y0 + ho - .012), (aus - .01, y0 + ho)], caps=True, ash=0, age=.18 + .12 * ((i * 7 + e * 3) % 4))
        g.grp = gr


def gurt(g, pfad, y0=GU, y1=KA, aus=.17, caps=True, age=.72):
    h = y1 - y0
    g.sweep(S, pfad, [(0, y0), (.05, y0 + .10 * h), (.06, y0 + .30 * h), (aus * .8, y0 + .48 * h), (aus, y0 + .55 * h), (aus, y0 + .78 * h), (0, y1)], caps=caps, ash=0, age=age)


def traufe(g, pfad, y, caps=True):
    """vorkragende Ziegelschichten mit Dachrinne, y = Unterkante der Rinne"""
    g.sweep(F, pfad, [(.10, y - .30), (.15, y - .27), (.15, y - .19), (.20, y - .16), (.20, y - .07), (.24, y - .04), (.24, y), (-.1, y + .02)], caps=caps, ash=0, age=.5)
    g.sweep('BlechDunkel', pfad, [(.24, y - .02), (.36, y - .01), (.40, y + .05), (.40, y + .14), (.1, y + .15)], caps=caps, ash=0, age=.3)


def bogenring(g, w, o, innen, aussen, vor, mat=F, **k):
    """Ziegelring um den Bogen der Öffnung o, nur oberhalb des Kämpfers"""
    q = Spitz(o.c, o.w, o.y1 - .02, o.y1, o.q, o.n) if isinstance(o, Spitz) else Op(o.c, o.w, o.y1 - .02, o.y1, 'arch', n=o.n)
    g.sweep(mat, q.contour(w.ds), [(aussen, 0), (aussen, vor), (innen, vor), (innen, 0)], w=w, plane='v', caps=True, **(k or H0))


# ---------------------------------------------------------------- Westbau
def arkade(g, w, mitten, br, s0, s1, tief, saeulen, yb=KA, alt=.5):
    """Zwerggalerie: Bögen auf Säulchen vor einer Rücklage; liefert die Bogenöffnungen"""
    ops = [Spitz(c, br, KP, KP, .56, n=10) for c in mitten]
    if lmlib.FLACH:
        g.rect(w, s0, s1, yb, KP, 0, B, **W1)
        g.rect(w, s0 + .1, s1 - .1, yb + .1, KP + .3, .05, F, ash=0, age=.95)
        for o in ops:
            o.flach = True
        return ops
    if w.glatt:
        i = Wand([w.xz(s, -tief) for s in np.linspace(s0, s1, 13)], glatt=True, ds=.8)
        g.rect(i, 0, i.L, yb, KP + .6, 0, F, ash=0, age=1.0)
        for a, b in ((w.xz(s0), w.xz(s0, -tief)), (w.xz(s1, -tief), w.xz(s1))):
            v = Wand([a, b])
            g.rect(v, 0, v.L, yb, KP + .6, 0, F, ash=0, age=1.0)
    else:
        g.sweep(B, [(s0, 0), (s0, -tief), (s1, -tief), (s1, 0)], [(0, yb), (0, KP)], w=w, ash=1.0, age=.6, uvy=True)
        g.rect(w, s0, s1, KP, KP + .6, -tief, B, ash=1.0, age=.75)
    g.box(w, s0, s1, yb - .08, yb + .01, -tief, 0, S, faces='t', **SAND)
    for o in ops:
        g.sweep(F, o.contour(w.ds), [(0, 0), (0, -tief)], w=w, plane='v', ash=0, age=.5)
        bogenring(g, w, o, 0, .16, .035)
    E = [s0] + [q for o in ops for q in (o.a, o.b)] + [s1]
    for a, b in zip(E[::2], E[1::2]):
        if b - a > .02:
            g.box(w, a, b, KP - .07, KP + .01, -tief, .02, S, faces='flrb', **SAND)
    for s in saeulen:
        g.column((s, -tief * .42), .10, yb, KP - .06, w=w, mat=S, hb=.17, hc=.36, segs=10, full=False, trommel=1.9, ash=0, age=alt)
    return ops


def westwand(g):
    w = Wand([(XF, -PZ0), (XF, PZ0)])
    m, sch = PZ0, 1.707
    P = [(0, TR + .1), (m, TR + .1 + sch * m), (2 * m, TR + .1)]
    loch = Spitz(m, 5.3, 4.9, 4.9, .535)                     # Durchgang hinter dem Portalbau
    giebelwand(g, w, [(0, GU + .05), (2 * m, GU + .05)], 4.9, [loch], 0, B, **W1)
    ops = arkade(g, w, [m + (i - 2) * .98 for i in range(5)], .78, m - 2.56, m + 2.56, .45, [m + (i - 2.5) * .98 for i in range(6)])
    for a, b in ((0, m - 2.56), (m + 2.56, 2 * m)):
        g.rect(w, a, b, GU, KP, 0, B, **W1)
    ro = Op(m, 1.66, 15.75 - .83, 15.75 + .83, 'oval', n=20)
    giebelwand(g, w, P, KP, ops + [ro], 0, B, **W1)
    vierpass(g, w, m - 2.55, m + 2.55, 13.70, 14.14, teil=.392)
    rosette(g, w, ro, 6, .26, GM, pass_=.335)
    giebelkante(g, w, [(-.12, P[0][1] - .12 * sch), P[1], (2 * m + .12, P[0][1] - .12 * sch)], .25, .15, .36, S, age=.55)
    kreuzblume(g, (XF - .05, 0), P[1][1] + .28, 1.5, .40, S)
    gurt(g, FRONT)


def rosette(g, w, o, n, dep, glas=GL, mat=S, rand=.20, stab=.045, pass_=None):
    """rundes Fenster mit Steinring, n Pässen und Mittelkreis"""
    R = o.w / 2
    c = (o.y0 + o.y1) / 2
    g.fenster(w, o, dep=dep, mat=mat, glas=glas, holz=None, frame=[(rand, 0), (rand, .07), (rand * .55, .10), (rand * .2, .05), (0, 0)], **SAND)
    if lmlib.FLACH:
        return
    q = R * math.sin(math.pi / n) / (1 + math.sin(math.pi / n)) * .98
    d = -dep + .07
    k = dict(ash=0, age=.40)
    if pass_:                                                # Vielpass: große, sich überschneidende Bögen um einen Mittelkreis
        for i in range(n):
            a = 360 * (i + .5) / n
            t = math.radians(a)
            reif(g, w, o.c + (R - pass_) * math.cos(t), c + (R - pass_) * math.sin(t), pass_, d, stab, mat, 14, a - 118, a + 118, 5, **k)
        reif(g, w, o.c, c, R * .30, d, stab, mat, 14, seg=5, **k)
        return
    for i in range(n):
        a = 2 * math.pi * (i + .5) / n
        reif(g, w, o.c + (R - q) * math.cos(a), c + (R - q) * math.sin(a), q, d, stab, mat, 12, seg=5, **k)
        b = 2 * math.pi * i / n
        g.tube(mat, [punkt(w, o.c + r * math.cos(b), c + r * math.sin(b), d) for r in (max(.1, R - 2 * q), R)], stab, 5, **k)
    reif(g, w, o.c, c, max(.12, R - 2 * q), d, stab * 1.2, mat, 14, seg=5, **k)


def portal(g):
    w = Wand([(XP, -3.1), (XP, 3.1)])
    m = 3.1
    o = Spitz(m, 4.87, FB, 4.5, .535, n=24)
    r0 = o.q * o.w
    P = [(0, 5.66), (.35, 5.66), (m, 9.80), (2 * m - .35, 5.66), (2 * m, 5.66)]
    giebelwand(g, w, P, UK, [o], 0, B, **W1)
    n, st, tf, t0 = 5, .21, .20, 1.15                        # Stufen des Gewändes
    tuer = -t0 - n * tf
    prof = [(0, 0), (0, -t0)] + [q for i in range(1, n + 1) for q in ((-st * i, -t0 - tf * (i - 1)), (-st * i, -t0 - tf * i))]
    g.sweep(F, o.contour(), prof if not lmlib.FLACH else [(0, 0), (0, tuer)], w=w, plane='v', ash=0, age=.48)
    bogenring(g, w, o, .0, .30, .02)
    bogenring(g, w, o, .30, .42, .08)
    wi = o.w - 2 * st * n * (0 if lmlib.FLACH else 1)
    ol = Spitz(m, wi, 4.5, 4.5, (r0 - st * n * (0 if lmlib.FLACH else 1)) / wi, n=16)
    u = Spitz(m, wi + .12, 4.5, 4.5, (r0 - st * n * (0 if lmlib.FLACH else 1) + .06) / (wi + .12), n=16)      # Scheibe greift 6 cm hinter das Gewände
    s = u.ss()
    g.between(w, s, u.lo(s), u.hi(s), tuer + .03, GL, age=0, ash=0)
    g.rect(w, ol.a, ol.b, FB, 4.5, tuer + .03, 'TuerBraun', age=.45, ash=0)
    g.box(w, ol.a, ol.b, 4.38, 4.62, tuer, tuer + .16, 'TuerBraun', age=.5, ash=0)
    g.box(w, m - 2.7, m + 2.7, FB - .3, FB, tuer, .27, 'StufenSand', faces='ft', age=.45, ash=0)
    a, b = o.a, o.b
    if not lmlib.GROB:
        L = [(a, -t0)] + [(a + st * i, -t0 - tf * j) for i in range(1, n + 1) for j in (i - 1, i)]
        R = [(a + b - x, d) for x, d in L[::-1]]
        for q in (L, R):
            g.sweep(S, q, [(0, 4.12), (.05, 4.20), (.03, 4.38), (.08, 4.50), (.08, 4.60), (0, 4.63)], w=w, **SAND)
            g.sweep(S, q, [(.05, FB), (.05, FB + .72), (0, FB + .84)], w=w, **SAND)
            g.sweep(F, q, [(0, 2.92), (.04, 2.96), (.04, 3.06), (0, 3.10)], w=w, **H0)
        gr, g.grp = g.grp, 'nah'
        for i in range(1, n):                                # Rundstäbe in den Rücksprüngen
            x, d = st * i + .01, -t0 - tf * i + .07
            for q in (a + x + .06, b - x - .06):
                g.lathe(F, (q, d), [(.075, FB + .80), (.075, 4.14)], 8, w=w, **H0)
            u = Spitz(m, o.w - 2 * x - .12, 4.6, 4.5, (r0 - x - .06) / (o.w - 2 * x - .12), n=20)
            t = u.ss()
            g.tube(F, [punkt(w, p, y, d) for p, y in zip(t, u.hi(t))], .075, 6, **H0)
        # Beschläge der Doppeltür und Stäbe des Bogenfelds
        z = tuer + .055
        k = dict(age=0, ash=0)
        g.box(w, m - .05, m + .05, FB, 4.4, z - .02, z + .04, 'TuerBraun', age=.6, ash=0)
        for q in (-1, 1):
            for y in (FB + .45, FB + 1.45, FB + 2.45):
                g.box(w, *sorted((m + q * .12, m + q * 1.36)), y - .035, y + .035, z - .02, z + .02, 'Eisen', faces='ftb', **k)
                for e in (.42, .92):
                    for v in (-1, 1):
                        reif(g, w, m + q * e, y + v * .20, .15, z, .016, 'Eisen', 10, seg=4, **k)
        for q in (-1, 1):
            u = np.linspace(0, 1, 9)
            g.tube('Eisen', [punkt(w, m + q * (1.36 - 1.9 * t ** 1.15), 4.55 + 1.52 * math.sin(min(1, t * 1.02) * math.pi / 2) - .35 * t * t * t, tuer + .07) for t in u], .028, 4, **k)
        # vergoldetes Kreuz im Giebel
        for s0, s1, y0, y1 in ((m - .15, m + .15, 7.62, 9.05), (m - .53, m + .53, 8.36, 8.64)):
            g.box(w, s0, s1, y0, y1, 0, .05 if s1 - s0 < .5 else .045, 'Gold', faces='flrtb', age=.2, ash=0)
        g.scheibe(w, m, 8.50, [(.24, 0), (.24, .065), (.18, .08), (0, .07)], 16, 'Gold', age=.2, ash=0)
        g.box(w, 2 * m - .86, 2 * m - .18, 2.95, 3.5, 0, .04, S, ash=0, age=.1)             # Schrifttafel
        for q in (-1, 1):                                    # Wandlaternen in der Laibung
            x = m + q * 2.12
            g.box(w, x - .11, x + .11, 3.55, 4.0, -.78, -.56, 'Mosaik', age=.3, ash=0)
            g.lathe('Eisen', (x, -.67), [(.19, 4.0), (.03, 4.18), (.02, 4.3)], 4, 45, 405, w=w, **k)
            g.box(w, x - .13, x + .13, 3.48, 3.56, -.80, -.54, 'Eisen', **k)
            g.tube('Eisen', [punkt(w, x, 3.48, -.67), punkt(w, x + q * .05, 3.25, -.67), punkt(w, x + q * .32, 3.25, -.67)], .02, 5, **k)
        g.grp = gr
    giebelkante(g, w, [(.22, 5.62), P[2], (2 * m - .22, 5.62)], .34, .15, .05, S, age=.42)
    kreuzblume(g, (XP - .02, 0), P[2][1] + .25, 1.75, .42, S)
    for q in (-1, 1):                                        # Satteldach des Portalbaus
        g.dach(D, [(XP + .02, 5.60, q * 2.95), (XF + .05, 5.60, q * 2.95), (XF + .05, 10.05, 0), (XP + .02, 10.05, 0)], ash=1.0, age=.35)
    # Freitreppe, Wangen, Geländer
    n = 8
    for i in range(1, n):
        y = FB - (FB - .02) * i / n
        g.box(w, m - 2.25, m + 2.25, UK if i == n - 1 else y - .4, y, .27 + .32 * (i - 1), .27 + .32 * i, 'StufenSand', faces='ft', age=.45, ash=0)
    for q in (-1, 1):
        e = sorted((m + q * 2.25, m + q * 3.12))
        g.sweep(S, [(e[0], 0), (e[1], 0)], [(2.72, UK), (2.72, .52), (2.42, .56), (.42, 1.62), (0, 1.64), (0, UK)], w=w, caps=True, ash=0, age=.92)
        if not lmlib.GROB:
            x = m + q * 2.12
            g.tube('Eisen', [punkt(w, x, y, d) for d, y in ((.1, FB + .02), (.1, FB + .92), (.3, FB + .95), (2.45, 1.0), (2.7, .98), (2.7, .02))], .025, 6, age=0, ash=0)
            for t in (.3, .6, .9):
                g.tube('Eisen', [punkt(w, x, FB + .95 + (.98 - FB - .95) * t, .3 + 2.2 * t), punkt(w, x, max(.02, FB - 1.2 * t - .1), .3 + 2.2 * t)], .014, 4, age=0, ash=0)


def turmfuss(h):
    """südliche Hälfte: Eckvorlage mit gekreuzten Giebelchen, Seitenwand, Flanke des Portalbaus"""
    w = Wand([(XP, PZ0), (XP, 3.1), (PX0, 3.1)])
    h.rect(Wand([(XP, 3.1), (PX0, 3.1)]), 0, PX0 - XP, UK, 5.66, 0, B, **W1)
    k = [(XP, 2.70), (XP, 3.1), (PX0, 3.1)]
    h.sweep(B, k, [(0, 4.66), (.10, 4.74), (.10, 5.60)], caps=True, uvy=True, ash=0, age=.4)
    h.sweep('BlechGruen', k, [(.10, 5.55), (.24, 5.58), (.24, 5.70), (0, 5.74)], caps=True, ash=0, age=.45)
    a, b, c = XP - .24, 3.34, XP + .32
    kk = dict(ash=0, age=.4)
    h.dach('BlechGruen', [(a, 5.70, 2.50), (a, 5.70, b), (c, 6.38, 3.02), (c, 6.38, 2.50)], **kk)
    h.dach('BlechGruen', [(a, 5.70, b), (PX0, 5.70, b), (PX0, 6.38, 3.02), (c, 6.38, 3.02)], **kk)
    h.dach('BlechGruen', [(c, 6.38, 2.40), (c, 6.38, 3.02), (PX0 + .3, 6.38, 3.02), (PX0 + .3, 6.38, 2.40)], **kk)
    h.poly('BlechGruen', [(a, 5.60, 2.50), (a, 5.70, 2.50), (c, 6.38, 2.50), (c, 5.60, 2.50)], n=(0, 0, -1), **kk)
    sockel(h, [(XP, 2.56), (XP, 3.1), (PX0, 3.1), (PX0, PZ1), (PX1, PZ1), (PX1, TA), (-19.0, TA)], quader=(3, 4))
    for q, y0 in (([(XF, PZ0), (PX0, PZ0)], 5.0), ([(PX0, PZ0), (PX0, PZ1)], UK), ([(PX0, PZ1), (PX1, PZ1)], UK), ([(PX1, PZ1), (PX1, TA)], UK)):
        v = Wand(q)
        h.rect(v, 0, v.L, y0, TR + .1, 0, B, **W1)
        if v.L > 1:
            vierpass(h, v, v.L / 2 - .62, v.L / 2 + .62, 13.70, 14.14, teil=.41)
    v = Wand([(PX1, TA), (-17.9, TA)])
    ops = [Op(.62, .34, 8.25, 9.75, 'arch', n=8), Op(1.12, .34, 8.25, 9.75, 'arch', n=8), Op(.87, .62, 2.85, 4.45, 'arch', n=10)]
    for o in ops:
        h.fenster(v, o, dep=.32, mat=F, glas=GL, holz=None, **H0)
    h.panel(v, 0, v.L, UK, 6.5, ops[2:], 0, B, **W1)
    h.panel(v, 0, v.L, 6.5, TR + .1, ops[:2], 0, B, **W1)
    # Kopf der Eckvorlage
    R = [(PX0, PZ0), (PX0, PZ1), (PX1, PZ1), (PX1, PZ0)]
    h.sweep(S, R, [(0, TR - .02), (.06, TR + .02), (.08, TR + .12), (.16, TR + .20), (.16, TR + .28), (0, TR + .32)], closed=True, ash=0, age=.62)
    y0, y1 = TR + .30, 16.42
    mx, mz = (PX0 + PX1) / 2, (PZ0 + PZ1) / 2
    A = dict(w=(PX0 - .05, mz), s=(mx, PZ1 + .05), o=(PX1 + .05, mz), n=(mx, PZ0 - .05))
    M = (mx, y1, mz)
    E = [(PX0 - .16, PZ0 - .16, 'w', 'n'), (PX0 - .16, PZ1 + .16, 'w', 's'), (PX1 + .16, PZ1 + .16, 's', 'o'), (PX1 + .16, PZ0 - .16, 'o', 'n')]
    for x, z, p, q in E:
        for t in (p, q):
            f = lambda c: (c[0], y1, c[1])
            h.dach('BlechGruen', [(x, y0 - .02, z), f(A[t]), M], ash=0, age=.55)
    for i, q in enumerate(([R[0], R[1]], [R[1], R[2]], [R[2], R[3]], [R[3], R[0]])):
        v = Wand(q)
        c, t = v.L / 2, v.L / 2 + .12
        flaeche(h, v, [(c - t, y0 - .02), (c + t, y0 - .02), (c, y1 - .03)], .06, S, ash=0, age=.18)
        giebelkante(h, v, [(c - t - .04, y0 - .02), (c, y1), (c + t + .04, y0 - .02)], .16, .13, .02, S, age=.5)
        if i < 3 and not lmlib.GROB:
            for a_ in (90, 210, 330):
                h.scheibe(v, c + .20 * math.cos(math.radians(a_)), y0 + .72 + .20 * math.sin(math.radians(a_)), [(.20, .06), (.18, .10), (.13, .09), (.12, .062), (0, .061)], 10, S, ash=0, age=.35)
            h.scheibe(v, c, y0 + .72, [(.10, .11), (0, .115)], 8, S, ash=0, age=.6)


def treppenturm(h):
    a0, a1 = 227.0, 14.0
    w = Wand(bogen(*TC, RT, a0, a1, 32), glatt=True, ds=.62)
    s_ = lambda a: math.radians(a0 - a) * w.L / math.radians(a0 - a1)
    ops = []
    for a, y0, y1 in ((180, 6.30, 7.55), (180, 2.95, 4.20), (90, 7.25, 8.50), (90, 3.65, 4.90)):
        o = Op(s_(a), .46, y0, y1, 'arch', n=8)
        h.fenster(w, o, dep=.34, mat=F, glas=GL, holz=None, **H0)
        ops.append(o)
    h.panel(w, 0, w.L, UK, KA, ops, 0, B, **W1)
    pf = w.teil(0, w.L)
    sockel(h, pfad=pf, caps=False)
    gurt(h, pf, caps=False)
    n = 6
    t = w.L / n
    A = arkade(h, w, [t * (i + .5) for i in range(n)], .86, 0, w.L, .44, [t * i for i in range(n + 1)], alt=.88)
    h.panel(w, 0, w.L, KP, TR + .1, A, 0, B, **W1)
    vierpass(h, w, 0, w.L, 13.70, 14.14, teil=.40)
    h.sweep(S, pf, [(0, TR), (.08, TR + .04), (.12, TR + .16), (.18, TR + .24), (.20, TR + .34), (-.3, TR + .36)], caps=True, ash=0, age=.8)
    h.lathe(D, TC, [(2.17, TR + .335), (1.90, 15.45), (1.50, 17.0), (.88, 19.7), (.40, 22.4)], 24, ash=1.0, age=.35)
    h.lathe('BlechDunkel', TC, [(.42, 22.32), (.36, 22.6), (.10, 25.0), (.06, 25.6)], 12, age=.35, ash=0)
    kugel(h, TC, 25.80, .21)
    lilie(h, TC, 25.9, 27.95, .30)


# ---------------------------------------------------------------- Turm
def schaft(g):
    y1 = 31.78
    for w in seiten(quadrat(TX, 0, TA)):
        aus = [Op(TA + q * .92, 1.32, 21.0, 30.2, 'arch', n=14) for q in (-1, 1)]
        g.panel(w, 0, 2 * TA, TR - .1, y1, aus, 0, B, **W1)
        for o in aus:
            g.sweep(F, o.contour(), [(0, 0), (0, -.16)], w=w, plane='v', **H0)
            ob, un = Op(o.c, .98, 26.5, 30.2, 'arch', n=12), Op(o.c, .98, 21.15, 25.62, 'seg', rise=.13)
            for i in (ob, un):
                g.fenster(w, i, dep=.48, d=-.16, mat=F, glas=GL, holz=None, **H0)
                lamellen(g, w, i if i is ob else Op(o.c, .98, 22.2, 25.62, 'seg', rise=.13), .60)
            s = o.ss()
            giebelwand(g, w, list(zip(s, o.hi(s))), 21.0, [un, ob], -.16, B, **W1)
            if not lmlib.FLACH:
                g.dach(F, [punkt(w, un.a, 21.17, -.16), punkt(w, un.b, 21.17, -.16), punkt(w, un.b, 22.30, -.62), punkt(w, un.a, 22.30, -.62)], **H0)
                g.box(w, o.a, o.b, 20.98, 21.02, -.16, 0, F, faces='t', **H0)
            bogenring(g, w, o, 0, .25, .03)
        g.box(w, TA - 1.72, TA + 1.72, 20.84, 21.0, 0, .08, F, **H0)
        for a, b in ((.52, TA - 1.84), (TA + 1.84, 2 * TA - .52)):
            g.box(w, a, b, 30.14, 30.28, 0, .06, F, **H0)
        for a, b in ((0, .50), (2 * TA - .50, 2 * TA)):       # Sandsteinblöcke unter den Kragsteinen
            g.box(w, a, b, 30.55, y1, 0, .03, S, ash=0, age=.2)
        # Uhrgeschoss
        f = [Op(TA + q, .35, 32.12, 33.78, 'arch', n=8) for q in (-2.62, -2.10, 2.10, 2.62)]
        g.panel(w, 0, 2 * TA, y1, 34.55, f, 0, B, **W1)
        for o in f:
            if lmlib.FLACH:
                o.flach = True
                g.rect(w, o.a, o.b, o.y0, o.top, .06, 'PutzCreme', ash=0, age=.1)
                continue
            g.sweep(F, o.contour(), [(0, 0), (0, -.09)], w=w, plane='v', **H0)
            s = o.ss()
            g.between(w, s, o.lo(s), o.hi(s), -.085, 'PutzCreme', ash=0, age=.1)
        if lmlib.FLACH:
            g.rect(w, 0, 2 * TA, y1, 34.55, 0, B, **W1)
        v = Wand([w.xz(0, .13), w.xz(2 * TA, .13)])
        a, b, st = TA - 1.70, TA + 1.70, 1.744
        P = [(a, 38.02 - st * 1.70), (TA, 38.02), (b, 38.02 - st * 1.70)]
        o = Op(TA, .54, 35.92 - .27, 35.92 + .27, 'oval', n=12)
        g.fenster(v, o, dep=.35, mat=F, glas=GL, holz=None, frame=[(.12, 0), (.12, .04), (0, .04), (0, 0)], **H0)
        giebelwand(g, v, P, 31.95, [o], 0, B, **W1)
        g.sweep(B, [(a, -.13), (a, 0)], [(0, 31.95), (0, 35.2)], w=v, uvy=True, **W1)
        g.sweep(B, [(b, 0), (b, -.13)], [(0, 31.95), (0, 35.2)], w=v, uvy=True, **W1)
        uhr(g, v, TA, 33.80, 1.04, F, age=.35)
        giebelkante(g, v, [(TA - 2.08, 38.02 - st * 2.08), (TA, 38.02), (TA + 2.08, 38.02 - st * 2.08)], .20, .17, .2, 'BlechDunkel', age=.3)
        for q in (-1, 1):
            g.dach(D, [punkt(v, TA + q * 2.10, 34.44, .10), punkt(v, TA, 38.13, .10), punkt(v, TA, 38.13, -1.2), punkt(v, TA + q * 2.10, 34.44, -.75)], ash=1.0, age=.35)
    Q = quadrat(TX, 0, TA)
    g.sweep(S, Q, [(0, y1 - .04), (.09, y1 + .02), (.14, y1 + .12), (.14, y1 + .19), (0, y1 + .26)], closed=True, ash=0, age=.55)
    g.sweep(F, Q, [(0, 34.22), (.10, 34.32), (.10, 34.42), (.20, 34.48), (.20, 34.54), (-.4, 34.56)], closed=True, **H0)
    achteckhelm(g, D, (TX, 0), TA + .20, 34.53, 2.92, 39.6, 68.5, .17, .75, ash=1.0, age=.35)
    g.lathe('Zink', (TX, 0), [(.31, 67.3), (.20, 68.6), (.16, 68.8)], 12, age=0, ash=0)
    kugel(g, (TX, 0), 69.06, .40, segs=16)
    kreuz(g, (TX, 0), 69.4, 75.86, 1.0, 73.9, .10, .08, mat='Eisen')
    if not lmlib.GROB:
        w = Wand([(TX, -5), (TX, 5)])
        k = dict(age=0, ash=0)
        reif(g, w, 5, 73.9, .44, 0, .028, 'Eisen', 18, seg=5, **k)
        for a in (0, 90, 180, 270):                          # Lilienenden und Ranken in den Winkeln
            t = math.radians(a)
            o, q = np.array([math.cos(t), math.sin(t)]), np.array([-math.sin(t), math.cos(t)])
            e = 1.0 if a % 180 == 0 else (1.62 if a == 90 else 1.4)
            for v in (-1, 1):
                L = [o * (e - .10), o * (e + .06) + q * v * .16, o * (e - .04) + q * v * .28, o * (e - .16) + q * v * .22]
                g.tube('Eisen', [punkt(w, 5 + p[0], 73.9 + p[1], 0) for p in L], .024, 4, **k)
                L = [o * .44 + q * v * .02, o * .62 + q * v * .24, o * .50 + q * v * .46, o * .36 + q * v * .36]
                g.tube('Eisen', [punkt(w, 5 + p[0], 73.9 + p[1], 0) for p in L], .020, 4, **k)
    for x in (-1, 1):
        for z in (-1, 1):
            ecktuermchen(g, (TX + x * 3.78, z * 3.78))


def ecktuermchen(g, c):
    A = lmlib.achteck(.70, None, c)
    g.lathe(S, c, [(0, 30.33), (.10, 30.38), (.17, 30.54), (.12, 30.70), (.26, 30.92), (.40, 31.45), (.52, 31.62), (.52, 31.72), (.74, 32.02), (.88, 32.12), (.88, 32.30), (.70, 32.40)], 8, 22.5, 382.5, ash=0, age=.82)
    for w in seiten(A):
        o = Op(w.L / 2, .17, 32.95, 34.25)
        g.fenster(w, o, dep=.2, mat=F, glas=GL, holz=None, **H0)
        g.panel(w, 0, w.L, 32.35, 35.62, [o], 0, B, **W1)
        vierpass(g, w, .04, w.L - .04, 34.90, 35.22, teil=.25)
    g.sweep(F, A, [(0, 35.38), (.08, 35.48), (.08, 35.56), (.17, 35.64), (.17, 35.72), (-.2, 35.74)], closed=True, **H0)
    R = lambda r: lmlib.achteck(r, None, c)
    dach_ring(g, D, [(R(.87), 35.71), (R(.66), 36.5), (R(.15), 42.2)], ash=1.0, age=.35)
    g.lathe('Zink', c, [(.158, 42.1), (.13, 42.5), (.045, 43.6)], 8, age=0, ash=0)
    kugel(g, c, 43.78, .18, segs=10)
    lilie(g, c, 43.9, 45.45, .30)


# ---------------------------------------------------------------- Schiff, Querhaus
def spitzfenster(g, w, o, bahnen, dep=.45, ring=(.34, .50), kreis=True):
    g.fenster(w, o, dep=dep, mat=F, glas=GM, holz=None, **H0)
    masswerk(g, w, o, bahnen, dep, 0, .065, S, kreis, ash=0, age=.22)
    bogenring(g, w, o, 0, .28, .02)
    bogenring(g, w, o, ring[0], ring[1], .09)
    if not lmlib.GROB:
        for i in range(1, 7):                                # Windeisen
            y = o.y0 + (o.y1 - o.y0) * i / 7
            g.box(w, o.a, o.b, y - .02, y + .02, -dep + .02, -dep + .06, 'Eisen', faces='ftb', age=0, ash=0)
    g.box(w, o.a - .12, o.b + .12, o.y0 - .22, o.y0 - .02, 0, .10, F, **H0)


def schiff(h):
    x0, x1 = -16.0, -5.22
    w = Wand([(x0, NZ), (x1, NZ)])
    ops = []
    for x in (-11.70, -7.85):
        o = Spitz(x - x0, 2.4, 2.75, 10.6, .7, n=16)
        spitzfenster(h, w, o, 2)
        ops.append(o)
    h.panel(w, 0, w.L, UK, 14.3, ops, 0, B, **W1)
    for x in (-9.78, -5.98):
        strebe(h, w, x - x0, .78, [(UK, 5.2, .95), (5.2, 11.9, .50)], B, **W1)
    pf = [(x0, NZ), (x1, NZ)]
    sockel(h, pf)
    bogenfries(h, w, .3, w.L, 13.32, 13.92, F, aus=.10)
    traufe(h, pf, 14.18)
    k = dict(ash=1.0, age=.35)
    y = lambda z: 23.25 - 1.3405 * z
    h.dach(D, [(-15.95, y(6.72), 6.72), (QX, y(6.72), 6.72), (QX, 23.25, 0), (-14.95, 23.25, 0), (-14.95, y(3.85), 3.85), (-15.95, y(3.85), 3.85)], **k)
    v = Wand([(-15.85, 3.8), (-15.85, NZ - .005)])                # Westgiebel hinter dem Treppenturm
    giebelwand(h, v, [(0, y(3.8) - .05), (v.L, y(NZ) - .05)], 9.0, (), 0, B, **W1)
    if not lmlib.GROB:
        h.tube('Zink', [(-14.9, 23.27, .02), (QX, 23.27, .02)], .08, 6, age=0, ash=0)


def querhaus(h):
    x0, x1 = QX - QB, QX + QB
    w = Wand([(x0, QZ), (x1, QZ)])
    st = 1.47
    y1 = 23.35
    fe = Spitz(QB, 5.3, 2.75, 10.4, .686, n=22)
    ro = Op(QB, 3.0, 17.3 - 1.5, 17.3 + 1.5, 'oval', n=24)
    giebelwand(h, w, [(0, y1 - st * QB), (QB, y1), (2 * QB, y1 - st * QB)], UK, [fe, ro], 0, B, **W1)
    grossfenster(h, w, fe)
    rosette(h, w, ro, 8, .22, 'PutzCreme', S, .30, .06)
    h.scheibe(w, QB, 17.3, [(.18, -.20), (.15, -.12), (0, -.10)], 10, F, ash=0, age=.2)
    P = [(.70, y1 - st * (QB - .70)), (QB, y1), (2 * QB - .70, y1 - st * (QB - .70))]
    giebelkante(h, w, P, .36, .16, .45, S, age=.72)
    h.sweep(F, P, [(-.20, 0), (-.20, .10), (-.40, .10), (-.40, 0)], w=w, plane='v', **H0)
    if not lmlib.GROB:
        gr, h.grp = h.grp, 'nah'
        for q in (-1, 1):
            for i in range(17):
                s = QB + q * (.36 + i * .29)
                y = y1 - st * abs(s - QB) - .70
                h.box(w, s - .065, s + .065, y - .30, y + .02, 0, .09, F, faces='flrb', **H0)
        h.grp = gr
    kreuz(h, (QX, QZ - .12), y1 + .55, 25.28, .40, 24.72, .17, .17, mat=S, quer='x')
    h.lathe(S, (QX, QZ - .04), [(.34, y1 + .02), (.34, y1 + .28), (.22, y1 + .36), (.16, y1 + .60), (0, y1 + .61)], 8, ash=0, age=.8)
    # Eckpfeiler mit Strebepfeilern nach außen
    for q in (-1, 1):
        c = (QX + q * 5.86, 13.20)
        R = quadrat(*c, 1.04, .40)
        V = seiten(R)
        for v in V:
            h.rect(v, 0, v.L, UK, 15.2, 0, B, **W1)
        h.sweep(S, R, [(0, 15.12), (.10, 15.2), (.14, 15.26), (.14, 15.36), (0, 15.4)], closed=True, ash=0, age=.7)
        d, e = c[1] - .465, c[1] + .465
        for s in (-1, 1):
            h.dach(D, [(c[0] + s * 1.16, 15.36, d), (c[0] + s * 1.16, 15.36, e), (c[0], 16.05, e), (c[0], 16.05, d)], ash=0, age=.45)
        flaeche(h, V[0], [(-.12, 15.36), (2.20, 15.36), (1.04, 16.05)], .06, S, ash=0, age=.6)
        flaeche(h, V[2], [(-.12, 15.36), (2.20, 15.36), (1.04, 16.05)], .06, S, ash=0, age=.6)
        strebe(h, V[0], 1.04, 1.0, [(UK, 4.9, 1.45), (4.9, 11.2, .92)], B, **W1)
        if q < 0:
            strebe(h, V[3], .40, .80, [(UK, 9.0, .52)], B, **W1)
    sockel(h, [(x0 + .8, QZ), (x1 - .8, QZ)])
    # Seitenwände und Dach
    for p, b in (([(x0, 6.0), (x0, 13.3)], (2.72, 6.75)), ([(x1, 13.3), (x1, 6.0)], (.55, 4.6))):
        v = Wand(p)
        h.rect(v, 0, v.L, 4.9, 14.3, 0, B, **W1)
        bogenfries(h, v, *b, 13.32, 13.92, F, aus=.10)
        traufe(h, p, 14.10)
    k = dict(ash=1.0, age=.35)
    for q in (-1, 1):
        h.dach(D, [(QX + q * 6.33, 14.14, 0), (QX + q * 6.33, 14.14, QZ - .3), (QX, 23.30, QZ - .3), (QX, 23.30, 0)], **k)
    if not lmlib.GROB:
        h.tube('Zink', [(QX, 23.32, 0), (QX, 23.32, QZ - .4)], .08, 6, age=0, ash=0)
    winkel(h)


def grossfenster(g, w, o):
    """Querhausfenster: vier Bahnen, darüber drei Kreise mit Vierpässen"""
    dep = .50
    g.fenster(w, o, dep=dep, mat=F, glas=GM, holz=None, **H0)
    bogenring(g, w, o, 0, .30, .02)
    bogenring(g, w, o, .36, .54, .10)
    g.box(w, o.a - .15, o.b + .15, o.y0 - .24, o.y0 - .02, 0, .12, F, **H0)
    if lmlib.FLACH:
        return
    k = dict(ash=0, age=.06)
    d, b = -dep + .08, o.w / 4
    for i in range(1, 4):
        g.tube(S, [punkt(w, o.a + b * i, o.y0, d), punkt(w, o.a + b * i, 7.55 if i != 2 else 8.6, d)], .085 if i == 2 else .065, 6, **k)
    for i in range(4):
        u = Spitz(o.a + b * (i + .5), b, 7.5, 7.55, 1.0, n=10)
        s = u.ss()
        g.tube(S, [punkt(w, a, y, d) for a, y in zip(s, u.hi(s))], .06, 6, **k)
    for q in (-1, 1):
        u = Spitz(o.c + q * b, 2 * b, 7.5, 7.55, .95, n=14)
        s = u.ss()
        g.tube(S, [punkt(w, a, y, d) for a, y in zip(s, u.hi(s))], .075, 6, **k)
    for s, y, r in ((o.c - 1.22, 10.05, 1.12), (o.c + 1.22, 10.05, 1.12), (o.c, 12.05, 1.12)):
        reif(g, w, s, y, r, d, .075, S, 20, **k)
        for a in (0, 90, 180, 270):
            t = math.radians(a + (45 if s != o.c else 0))
            reif(g, w, s + r * .50 * math.cos(t), y + r * .50 * math.sin(t), r * .46, d, .045, S, 10, a + (45 if s != o.c else 0) - 125, a + (45 if s != o.c else 0) + 125, 5, **k)
    if not lmlib.GROB:
        for i in range(1, 6):
            y = o.y0 + (7.5 - o.y0) * i / 5.6
            g.box(w, o.a, o.b, y - .02, y + .02, -dep + .02, -dep + .06, 'Eisen', faces='ftb', age=0, ash=0)


def winkel(h):
    """Ecktürme zwischen Schiff, Querhaus und Chor, niedriger Anbau im Westen des Querhauses"""
    k = dict(ash=1.0, age=.35)
    A, E = [(-5.22, NZ - .3), (-5.22, 8.64), (-2.4, 8.64)], [(9.3, 8.6), (11.4, 8.6), (11.4, 6.9)]
    for P, y0, yt in ((A, UK, 14.02), (E, 4.9, 14.42)):
        for a, b in zip(P[:-1], P[1:]):
            v = Wand([a, b])
            h.rect(v, 0, v.L, y0, yt, 0, B, **W1)
            h.box(v, 0, v.L, yt - .62, yt - .28, 0, .10, F, faces='fb', **H0)
        traufe(h, P, yt)
    sockel(h, A)
    dach_ring(h, D, [([(-5.58, 9.0), (-2.5, 9.0), (-2.5, 6.3), (-5.58, 6.3)], 14.06), ([(-4.05, 7.7)], 17.35)], **k)
    h.dach(D, [(11.76, 14.46, 8.96), (11.76, 14.46, 5.4), (8.5, 15.95, 5.4), (8.5, 15.95, 7.2)], **k)
    h.dach(D, [(9.4, 14.46, 8.96), (11.76, 14.46, 8.96), (8.5, 15.95, 7.2)], **k)
    if not lmlib.GROB:
        for x, z, y0, y1 in ((-5.32, 6.75, .1, 14.0), (11.52, 7.0, 5.5, 14.4), (-3.2, 8.76, 9.2, 14.0)):
            h.tube('RohrBraun', [(x, y0, z), (x, y1, z)], .06, 6, age=0, ash=0)
    # Anbau mit Pultdach
    P = [(-5.22, 8.64), (-5.76, 8.64), (-5.76, 12.75), (-3.3, 12.75)]
    for i, (a, b) in enumerate(zip(P[:-1], P[1:])):
        v = Wand([a, b])
        ops = [Op(v.L / 2 + q * .95, .8, 3.0, 4.6, 'arch', n=10) for q in (-1, 1)] if i == 1 else []
        for o in ops:
            h.fenster(v, o, dep=.3, mat=F, glas=GL, holz=None if lmlib.GROB else 'SprosseHell', cols=2, rows=4, rahmen=.05, bar=.03, **H0)
        h.panel(v, 0, v.L, UK, 6.45, ops, 0, B, **W1)
        if i == 2:
            giebelwand(h, v, [(0, 6.69), (v.L, 6.69 + .801 * v.L)], 6.45, (), 0, B, **W1)
    sockel(h, P[1:])
    traufe(h, P[1:3], 6.45)
    h.dach(D, [(-6.12, 6.42, 8.5), (-6.12, 6.42, 12.95), (-2.5, 9.32, 12.95), (-2.5, 9.32, 8.5)], **k)
    h.poly(F, [(-6.12, 6.26, 12.95), (-2.5, 9.16, 12.95), (-2.5, 9.32, 12.95), (-6.12, 6.42, 12.95)], n=(0, 0, 1), **H0)              # Ortgang mit Untersicht
    h.poly(F, [(-6.12, 6.26, 12.70), (-2.5, 9.16, 12.70), (-2.5, 9.16, 12.95), (-6.12, 6.26, 12.95)], n=(.625, -.781, 0), **H0)
    h.poly(F, [(-6.12, 6.26, 12.70), (-6.12, 6.26, 12.95), (-6.12, 6.42, 12.95), (-6.12, 6.42, 12.70)], n=(-1, 0, 0), **H0)


# ---------------------------------------------------------------- Chor
def ecke(a, r=CR):
    return (CX + r * math.cos(math.radians(a)), r * math.sin(math.radians(a)))


def chorseite(g, w, bahnen):
    m = w.L / 2
    o = Spitz(m, 2.64, 7.7, 11.17, .669, n=22)
    dep = .42
    g.fenster(w, o, dep=dep, mat=F, glas=GM, holz=None, **H0)
    g.panel(w, 0, w.L, 4.9, 14.45, [o], 0, B, **W1)
    bogenring(g, w, o, 0, .40, .02)
    bogenring(g, w, o, .40, .52, .09)
    if not lmlib.GROB:
        for q in (-1, 1):                                    # Fußstücke des Blendbogens
            s = m + q * (1.32 + .58)
            g.box(w, s - .18, s + .18, 11.05, 11.17, 0, .09, F, **H0)
    if not lmlib.FLACH:
        k = dict(ash=0, age=.15)
        d = -dep + .08
        c, r = 11.18, 1.27
        reif(g, w, m, c, r, d, .06, S, 24, **k)
        reif(g, w, m, c, .75, d, .045, S, 18, seg=5, **k)
        for i in range(6):                                   # Sechspass
            a = 60 * i + 30
            t = math.radians(a)
            reif(g, w, m + .85 * math.cos(t), c + .85 * math.sin(t), .35, d, .036, S, 10, a - 112, a + 112, 5, **k)
        for a in (0, 90):
            t = math.radians(a)
            g.tube(S, [punkt(w, m + e * .75 * math.cos(t), c + e * .75 * math.sin(t), d) for e in (-1, 1)], .03, 4, **k)
        b = o.w / bahnen
        for i in range(bahnen):
            if i:
                g.tube(S, [punkt(w, o.a + b * i, o.y0, d), punkt(w, o.a + b * i, 9.5, d)], .055, 6, **k)
            ys = 9.36 if bahnen == 3 and i == 1 else 9.47
            u = Spitz(o.a + b * (i + .5), b, ys - .05, ys, .5, n=10)
            s = u.ss()
            g.tube(S, [punkt(w, a, y, d) for a, y in zip(s, u.hi(s))], .045, 5, **k)
    bogenfries(g, w, .10, w.L - .10, 13.50, 14.08, F, B, aus=.10)


def chor(g, h):
    chorseite(g, Wand([ecke(18), ecke(-18)]), 3)
    P = [(11.4, CR), (CX, CR), ecke(54), ecke(18)]
    v = Wand(P[:2])
    h.rect(v, 0, v.L, 4.9, 14.45, 0, B, **W1)
    for a, b in zip(P[1:-1], P[2:]):
        chorseite(h, Wand([a, b]), 2)
    traufe(g, P + [(x, -z) for x, z in P[::-1]], 14.42)
    for a in (18, 54):
        t = math.radians(a)
        o, q = np.array([math.cos(t), math.sin(t)]), np.array([-math.sin(t), math.cos(t)])
        p = np.array(ecke(a)) - o * .35
        v = Wand([tuple(p + q * 2), tuple(p - q * 2)])
        strebe(h, v, 2, .98, [(4.9, 7.6, 1.15), (7.6, 12.1, .75)], B, **W1)
    k = dict(ash=1.0, age=.35)
    r, y0, sp = 7.62, 14.50, (CX, 24.0, 0)
    e = lambda a: (ecke(a, r)[0], y0, ecke(a, r)[1])
    g.dach(D, [e(18), e(-18), sp], **k)
    h.dach(D, [e(54), e(18), sp], **k)
    h.dach(D, [e(90), e(54), sp], **k)
    h.dach(D, [e(90), sp, (QX, 23.30, 0)], **k)
    h.dach(D, [e(90), (QX, 23.30, 0), (QX, 14.3, r)], **k)
    g.lathe('Zink', (CX, 0), [(.22, 23.72), (.10, 24.1), (.09, 24.35), (.16, 24.5), (.05, 24.62), (0, 24.9)], 8, age=0, ash=0)


def zinnen(g, w, y, s0=0.0, s1=None, teil=.79):
    """Terrakottakamm nach Foto C: auf niedrigem Band Pfosten mit Knauf im Abstand von 0,79 m, dazwischen durchbrochener Ring mit zwei Schnecken"""
    s1 = w.L if s1 is None else s1
    k = dict(ash=0, age=.35)
    h = .45 if lmlib.GROB else .16
    g.box(w, s0, s1, y, y + h, -.14, 0, F, faces='ft', **k)
    v = Wand([w.xz(s1, -.14), w.xz(s0, -.14)])
    g.rect(v, 0, v.L, y, y + h, 0, F, **k)
    if lmlib.GROB:
        return
    n = max(1, int(round((s1 - s0) / teil)))
    b = (s1 - s0) / n
    gr, g.grp = g.grp, 'nah'
    for i in range(n):
        s = s0 + (i + .5) * b
        reif(g, w, s, y + .36, .155, -.07, .042, F, 12, seg=4, **k)
        for q in (-1, 1):
            reif(g, w, s + q * .235, y + .245, .075, -.07, .034, F, 7, seg=4, **k)
        if i:
            g.lathe(F, w.xz(s0 + i * b, -.07), [(.10, y + .14), (.10, y + .38), (.145, y + .43), (.145, y + .49), (.085, y + .53), (.055, y + .64), (.075, y + .70), (0, y + .79)], 8, **k)
    g.grp = gr


def pfosten(g, c, y, h=1.35):
    g.lathe(F, c, [(.21, y - .1), (.21, y + .42 * h), (.29, y + .46 * h), (.29, y + .53 * h), (.20, y + .57 * h), (.06, y + .93 * h), (.04, y + h), (0, y + h)], 8, 22.5, 382.5, ash=0, age=.4)


def umgang(g, h):
    U = [(9.6, 13.55), (16.3, 13.55), (20.85, 9.40), (23.40, 4.45)]
    y1 = 5.24
    for i, (a, b) in enumerate(zip(U[:-1], U[1:])):
        w = Wand([a, b])
        m = w.L / 2 + (.6 if i == 0 else 0)
        ops = []
        for q in (-1, 0, 1):
            o = Op(m + q * .98, .62, 2.12, 3.40, 'arch', n=10)
            h.fenster(w, o, dep=.30, mat=F, glas=GL, holz=None if lmlib.GROB else 'SprosseHell', cols=2, rows=5, rahmen=.045, bar=.028, **H0)
            bogenring(h, w, o, 0, .13, .025)
            ops.append(o)
        h.panel(w, 0, w.L, UK, y1, ops, 0, B, **W1)
        h.box(w, m - 1.42, m + 1.42, 1.96, 2.10, 0, .10, F, **H0)
        h.box(w, m - 1.42, m + 1.42, 1.78, 1.96, 0, .05, F, faces='flrb', **H0)
        zinnen(h, w, 5.50, .25, w.L - .25)
    sockel(h, U, .80, .10, kante=F, alter=.95)
    h.sweep(F, U, [(0, 4.80), (.05, 4.84), (.05, 5.02), (.12, 5.08), (.12, y1 - .02)], caps=True, **H0)
    h.sweep('Zink', U, [(.10, y1 - .04), (.32, y1), (.33, y1 + .07), (.02, y1 + .28), (-.25, y1 + .29)], caps=True, age=0, ash=0)
    for p in U[1:3]:
        pfosten(h, (p[0] - .05, p[1] - .07), 5.5)
    h.poly('BlechDunkel', [(9.4, 5.42, 0), (9.4, 5.42, 13.5), (16.3, 5.42, 13.5), (20.8, 5.42, 9.36), (23.35, 5.42, 4.4), (23.35, 5.42, 0)], n=(0, 1, 0), ash=0, age=.4)
    # Pultdach am Querhaus
    h.dach('BiberKirche', [(QX + QB, 9.3, 8.6), (QX + QB, 9.3, 12.4), (12.9, 5.43, 12.4), (12.9, 5.43, 8.6)], ash=1.0, age=.5)
    v = Wand([(QX + QB, 12.4), (12.9, 12.4)])
    giebelwand(h, v, [(0, 9.28), (v.L, 5.43)], 5.40, (), 0, B, **W1)
    # Vorbau mit großer Bogennische
    w = Wand([(24.05, 4.45), (24.05, -4.45)])
    m, y1, t = 4.45, 6.14, 1.30
    o = Op(m, 5.8, UK, 2.42, 'arch', n=30)
    g.panel(w, 0, w.L, UK, y1, [o], 0, B, **W1)
    g.sweep(F, o.contour(), [(0, 0), (0, -t)], w=w, plane='v', **H0)
    s = o.ss()
    g.between(w, s, o.lo(s), o.hi(s), -t + .02, 'NischeBlau', age=0, ash=0)
    bogenring(g, w, o, 0, .16, .05)
    bogenring(g, w, o, .16, .42, .10)
    g.sweep(F, [(m - .48, 0), (m + .48, 0)], [(0, 5.10), (.16, 5.22), (.26, 5.62), (.26, 5.95), (0, 6.0)], w=w, caps=True, **H0)
    for q in (-1, 1):
        e = sorted((m + q * 1.22, m + q * 2.90))
        g.box(w, *e, UK, 2.04, -t, -.22, 'GranitHell', age=0, ash=0)
        e = sorted((m + q * 2.90, m + q * 4.52))
        g.box(w, *e, UK, .89, -.65, .07, 'GranitHell', faces='flrt', age=0, ash=0)
        for y in (3.0, 3.75, 4.5):                           # Ziegelmuster der Pfeiler
            if not lmlib.GROB:
                x = m + q * 3.85
                g.box(w, x - .10, x + .10, y - .22, y + .22, 0, .035, F, faces='flrtb', ash=0, age=.75)
    for i in range(4):                                       # vier Stufen, nach unten breiter; Gelände bei -0,5 (DOM1 und Foto C)
        b = 1.22 + .18 * i
        g.box(w, m - b, m + b, UK, .21 - .175 * i, -t if i == 0 else -.25, -.20 + .30 * i, 'GranitHell', faces='flrt', age=0, ash=0)
    g.rect(w, m - 1.22, m + 1.22, .20, 2.30, -t + .06, 'TuerDunkel', age=0, ash=0)
    if not lmlib.GROB:
        k = dict(age=0, ash=0)
        for x in (-1.20, -.05, 1.12):
            g.box(w, m + x, m + x + .09, .20, 2.30, -t + .06, -t + .10, 'TuerDunkel', **k)
        for y in (.20, .82, 1.50, 2.20):
            g.box(w, m - 1.22, m + 1.22, y, y + .10, -t + .06, -t + .095, 'TuerDunkel', **k)
        g.scheibe(w, m, 3.36, [(.74, -t + .02), (.74, -t + .16), (.65, -t + .20), (.58, -t + .12), (.36, -t + .16), (0, -t + .22)], 24, 'Bronze', age=.4, ash=0)
        reif(g, w, m, 3.36, .81, -t + .10, .035, 'Eisen', 24, **k)
    P = [(22.75, 4.45), (24.05, 4.45), (24.05, -4.45), (22.75, -4.45)]
    for a, b in ((P[0], P[1]), (P[2], P[3])):
        v = Wand([a, b])
        g.rect(v, 0, v.L, UK, y1, 0, B, **W1)
        zinnen(g, v, 6.40, .1, v.L - .25)
    v = Wand([P[3], P[0]])
    g.rect(v, 0, v.L, 5.3, 6.42, 0, B, **W1)
    g.sweep(F, P, [(0, 5.78), (.05, 5.82), (.05, 5.96), (.12, 6.02), (.12, y1 - .02)], caps=True, **H0)
    g.sweep('Zink', P, [(.10, y1 - .04), (.32, y1), (.33, y1 + .07), (.02, y1 + .28), (-.25, y1 + .29)], caps=True, age=0, ash=0)
    g.poly('BlechDunkel', [(x, 6.41, z) for x, z in P], n=(0, 1, 0), ash=0, age=.4)
    zinnen(g, w, 6.40, .25, w.L - .25)
    for z in (-1, 1):
        pfosten(g, (23.96, z * 4.36), 6.4)


def kollision(g):
    g.kol([(XP, -3.1), (XP, 3.1), (PX0, 3.1), (PX0, PZ1), (PX1, PZ1), (PX1, TA), (-14.92, TA), (-14.92, -TA), (PX1, -TA), (PX1, -PZ1), (PX0, -PZ1), (PX0, -3.1)], UK, 14.4)
    g.kol(quadrat(TX, 0, TA), 14.4, 34.5)
    g.kol(quadrat(-9.0, 0, 7.0, NZ), UK, 15.5)
    g.kol(quadrat(QX, 0, QB + .9, QZ + .3), UK, 15.0)
    for q in (-1, 1):
        g.kol([(x, q * z) for x, z in bogen(*TC, RT, 180, -180, 10)[:-1]][::q], UK, 15.0)
        g.kol([(x, q * z) for x, z in quadrat(-4.0, 9.6, 1.76, 3.15)][::q], UK, 7.5)
    g.kol([(9.0, 13.55), (16.3, 13.55), (20.85, 9.4), (23.4, 4.45), (24.05, 4.45), (24.05, -4.45), (23.4, -4.45), (20.85, -9.4), (16.3, -13.55), (9.0, -13.55)], UK, 5.5)
    g.kol([(9.0, CR), (CX, CR), ecke(54), ecke(18), ecke(-18), ecke(-54), (CX, -CR), (9.0, -CR)], 5.5, 15.0)
    for i in range(8):
        y = FB - (FB - .02) * i / 8
        d0, d1 = (0, .27) if i == 0 else (.27 + .32 * (i - 1), .27 + .32 * i)
        g.boden([(XP - d0, -2.25), (XP - d1, -2.25), (XP - d1, 2.25), (XP - d0, 2.25)], y)


def ziegelbild(P, N):
    """Backstein gleichmäßig, unter den Gesimsen und an der Wetterseite etwas dunkler, am Sockel Spritzwasser"""
    y = P[:, 1]
    d = np.interp(y, [.8, 2.2, 4.0, 12.0, 14.2, 14.4, 28, 31.8, 33], [.16, .08, 0, 0, .07, 0, 0, .06, 0])
    return d + .07 * np.clip(-N[:, 0], 0, 1) + .05 * np.clip(-N[:, 2], 0, 1)


def bau():
    g, h = Geo(), Geo()
    westwand(g)
    portal(g)
    schaft(g)
    turmfuss(h)
    treppenturm(h)
    schiff(h)
    querhaus(h)
    chor(g, h)
    umgang(g, h)
    anfuegen(g, h)
    spiegeln(g, h)
    farbbild(g, B, ziegelbild)
    farbbild(g, F, ziegelbild)
    if not lmlib.GROB:
        kollision(g)
    return g


def umriss():
    """Umrissstufe ab 600 m: geschlossene Körper, Öffnungen als dunkle Felder"""
    g = Geo()
    k, d = dict(ash=0, age=.42), dict(ash=0, age=.35)

    def koerper(P, y0, y1, mat=B, **q):
        for w in seiten(P):
            g.rect(w, 0, w.L, y0, y1, 0, mat, **(q or k))
    koerper(quadrat(TX, 0, TA), 5.0, 34.5)
    for w in seiten(quadrat(TX, 0, TA)):
        for q in (-1, 1):
            g.rect(w, TA + q * .92 - .52, TA + q * .92 + .52, 21.6, 30.6, .06, GL, ash=0, age=0)
        g.poly(B, [punkt(w, TA - 1.9, 34.5, .05), punkt(w, TA + 1.9, 34.5, .05), punkt(w, TA, 38.1, .05)], n=(w.n[0][0], 0, w.n[0][1]), **k)
        for q in (-1, 1):
            g.dach(D, [punkt(w, TA + q * 2.0, 34.4, .1), punkt(w, TA, 38.2, .1), punkt(w, TA, 38.2, -1.1), punkt(w, TA + q * 2.0, 34.4, -.7)], **d)
        g.scheibe(w, TA, 33.8, [(1.02, .10), (0, .101)], 10, 'Zifferblatt', age=0, ash=0)
        g.rect(w, 0, 2 * TA, 31.75, 32.0, .08, S, ash=0, age=.5)
    alt, lmlib.GROB = lmlib.GROB, .3
    achteckhelm(g, D, (TX, 0), TA + .24, 34.5, 2.92, 39.6, 68.5, .17, .75, **d)
    kugel(g, (TX, 0), 69.06, .42)
    kreuz(g, (TX, 0), 69.3, 75.86, 1.0, 73.9, .16, .14, mat='Eisen')
    lmlib.GROB = alt
    for x in (-1, 1):
        for z in (-1, 1):
            c = (TX + x * 3.78, z * 3.78)
            g.lathe(S, c, [(.1, 30.4), (.85, 32.3)], 6, ash=0, age=.8)
            g.lathe(B, c, [(.74, 32.3), (.74, 35.7)], 6, **k)
            g.lathe(D, c, [(.95, 35.7), (.62, 36.6), (.04, 43.6)], 6, **d)
            g.lathe('Gold', c, [(0, 43.5), (.2, 43.78), (0, 44.1)], 5, age=.1, ash=0)
    w = Wand([(XF, -PZ0), (XF, PZ0)])
    giebelwand(g, w, [(0, 14.3), (PZ0, 19.3), (2 * PZ0, 14.3)], 5.0, (), 0, B, **k)
    g.rect(w, .5, 5.3, 11.3, 13.4, .05, F, ash=0, age=.95)
    g.scheibe(w, PZ0, 15.75, [(1.0, .06), (0, .061)], 8, S, ash=0, age=.7)
    g.rect(w, 0, 2 * PZ0, 10.8, 11.15, .1, S, ash=0, age=.6)
    w = Wand([(XP, -3.1), (XP, 3.1)])
    giebelwand(g, w, [(0, 5.66), (3.1, 10.05), (6.2, 5.66)], UK, (), 0, B, **k)
    for q in (-1, 1):                                        # helle Giebelschrägen aus Sandstein
        for v, m, y0, y1, b in ((w, 3.1, 5.66, 10.05, 3.1), (Wand([(XF, -PZ0), (XF, PZ0)]), PZ0, 14.3, 19.3, PZ0)):
            g.poly(S, [punkt(v, m + q * b, y0, .05), punkt(v, m, y1, .05), punkt(v, m, y1 - .55, .05), punkt(v, m + q * b, y0 - .55, .05)], n=(v.n[0][0], 0, v.n[0][1]), ash=0, age=.4)
    o = Spitz(3.1, 4.6, FB, 4.5, .535, n=8)
    s = o.ss()
    g.between(w, s, o.lo(s), o.hi(s), .06, F, ash=0, age=1)
    for q in (-1, 1):
        g.dach(D, [(XP, 5.6, q * 3.1), (XF, 5.6, q * 3.1), (XF, 10.05, 0), (XP, 10.05, 0)], **d)
    h = Geo()
    for w in seiten([(PX0, PZ0), (PX0, PZ1), (PX1, PZ1), (PX1, PZ0)][::1]):
        h.rect(w, 0, w.L, UK, 14.4, 0, B, **k)
        h.poly(S, [punkt(w, 0, 14.4, 0), punkt(w, w.L, 14.4, 0), punkt(w, w.L / 2, 16.4, 0)], n=(w.n[0][0], 0, w.n[0][1]), ash=0, age=.25)
    R = [(PX0, 14.4, PZ0), (PX0, 14.4, PZ1), (PX1, 14.4, PZ1), (PX1, 14.4, PZ0)]
    mx, mz = (PX0 + PX1) / 2, (PZ0 + PZ1) / 2
    A = [(PX0, 16.4, mz), (mx, 16.4, PZ1), (PX1, 16.4, mz), (mx, 16.4, PZ0)]
    for i in range(4):
        h.dach('BlechGruen', [R[i], A[i], (mx, 16.4, mz)], ash=0, age=.5)
        h.dach('BlechGruen', [R[i], A[i - 1], (mx, 16.4, mz)], ash=0, age=.5)
    h.rect(Wand([(PX1, TA), (-18, TA)]), 0, 3.2, UK, 14.4, 0, B, **k)
    h.lathe(B, TC, [(RT, UK), (RT, 14.4)], 9, **k)
    h.lathe(F, TC, [(RT + .04, 11.4), (RT + .04, 13.3)], 9, ash=0, age=.95)
    h.lathe(D, TC, [(2.20, 14.4), (1.5, 17.0), (.85, 19.9), (.05, 25.6)], 9, **d)
    h.lathe('Gold', TC, [(0, 25.5), (.22, 25.8), (0, 26.1)], 5, age=.1, ash=0)
    w = Wand([(-16.0, NZ), (-5.22, NZ)])
    h.rect(w, 0, w.L, UK, 14.3, 0, B, **k)
    for x in (-11.7, -7.85):
        h.rect(w, x + 16 - 1.1, x + 16 + 1.1, 2.75, 11.6, .06, GM, age=0, ash=0)
    y = lambda z: 23.25 - 1.3405 * z
    h.dach(D, [(-15.95, y(6.72), 6.72), (QX, y(6.72), 6.72), (QX, 23.25, 0), (-14.95, 23.25, 0), (-14.95, y(3.85), 3.85), (-15.95, y(3.85), 3.85)], **d)
    v = Wand([(-15.85, 3.8), (-15.85, NZ - .005)])
    giebelwand(h, v, [(0, y(3.8) - .05), (v.L, y(NZ) - .05)], 9.0, (), 0, B, **k)
    x0, x1 = QX - QB, QX + QB
    w = Wand([(x0, QZ), (x1, QZ)])
    giebelwand(h, w, [(0, 14.6), (QB, 23.6), (2 * QB, 14.6)], UK, (), 0, B, **k)
    o = Spitz(QB, 5.1, 2.75, 10.4, .686, n=8)
    s = o.ss()
    h.between(w, s, o.lo(s), o.hi(s), .06, GM, age=0, ash=0)
    h.scheibe(w, QB, 17.3, [(1.75, .06), (0, .061)], 10, S, ash=0, age=.3)
    h.poly(B, [(x0, 14.6, QZ - .4), (x1, 14.6, QZ - .4), (QX, 23.6, QZ - .4)], n=(0, 0, -1), **k)
    alt, lmlib.GROB = lmlib.GROB, .3
    kreuz(h, (QX, QZ - .1), 23.5, 25.28, .42, 24.72, .2, .2, mat=S, quer='x')
    lmlib.GROB = alt
    for q in (-1, 1):
        c = (QX + q * 5.86, 13.4)
        for v in seiten(quadrat(*c, 1.04, .6)):
            h.rect(v, 0, v.L, UK, 15.3, 0, B, **k)
        dach_ring(h, D, [(quadrat(*c, 1.1, .65), 15.3), ([c], 16.05)], **d)
        h.dach(D, [(QX + q * 6.33, 14.14, 0), (QX + q * 6.33, 14.14, QZ - .1), (QX, 23.30, QZ - .1), (QX, 23.30, 0)], **d)
        x = QX + q * QB
        p = [(x, 6.0), (x, 12.6)]
        v = Wand(p[::-q])
        h.rect(v, 0, v.L, 4.9, 14.2, 0, B, **k)
    for P, y0, yt in (([(-5.22, NZ - .3), (-5.22, 8.64), (-2.4, 8.64)], UK, 14.02), ([(9.3, 8.6), (11.4, 8.6), (11.4, 6.9)], 4.9, 14.42), ([(-5.76, 8.6), (-5.76, 12.75), (-3.3, 12.75)], UK, 6.45)):
        for a, b in zip(P[:-1], P[1:]):
            v = Wand([a, b])
            h.rect(v, 0, v.L, y0, yt, 0, B, **k)
    dach_ring(h, D, [([(-5.58, 9.0), (-2.5, 9.0), (-2.5, 6.3), (-5.58, 6.3)], 14.06), ([(-4.05, 7.7)], 17.35)], **d)
    h.dach(D, [(11.76, 14.46, 8.96), (11.76, 14.46, 5.4), (8.5, 15.95, 5.4), (8.5, 15.95, 7.2)], **d)
    h.dach(D, [(9.4, 14.46, 8.96), (11.76, 14.46, 8.96), (8.5, 15.95, 7.2)], **d)
    h.dach(D, [(-6.12, 6.42, 8.5), (-6.12, 6.42, 12.95), (-2.5, 9.32, 12.95), (-2.5, 9.32, 8.5)], **d)
    P = [(11.4, CR), (CX, CR), ecke(54), ecke(18)]
    r = 7.62
    e = lambda a: (ecke(a, r)[0], 14.45, ecke(a, r)[1])
    sp = (CX, 24.0, 0)
    for i, (a, b) in enumerate(zip(P[:-1], P[1:])):
        v = Wand([a, b])
        h.rect(v, 0, v.L, 4.9, 14.45, 0, B, **k)
        if i:
            h.rect(v, v.L / 2 - 1.2, v.L / 2 + 1.2, 7.7, 12.3, .06, GM, age=0, ash=0)
    h.dach(D, [e(54), e(18), sp], **d)
    h.dach(D, [e(90), e(54), sp], **d)
    h.dach(D, [e(90), sp, (QX, 23.30, 0)], **d)
    h.dach(D, [e(90), (QX, 23.30, 0), (QX, 14.3, r)], **d)
    U = [(9.6, 13.55), (16.3, 13.55), (20.85, 9.40), (23.40, 4.45), (24.05, 4.45)]
    for i, (a, b) in enumerate(zip(U[:-1], U[1:])):
        v = Wand([a, b])
        h.rect(v, 0, v.L, UK, 5.9 if i < 3 else 6.8, 0, B, **k)
        if i < 3:
            h.rect(v, v.L / 2 - 1.1, v.L / 2 + 1.1, 2.1, 3.5, .05, GL, age=0, ash=0)
    h.poly('BlechDunkel', [(9.4, 5.6, 0), (9.4, 5.6, 13.5), (16.3, 5.6, 13.5), (20.8, 5.6, 9.36), (23.35, 5.6, 4.4), (24.0, 5.6, 4.4), (24.0, 5.6, 0)], n=(0, 1, 0), ash=0, age=.4)
    anfuegen(g, h)
    spiegeln(g, h)
    v = Wand([ecke(18), ecke(-18)])
    g.rect(v, 0, v.L, 4.9, 14.45, 0, B, **k)
    g.rect(v, v.L / 2 - 1.2, v.L / 2 + 1.2, 7.7, 12.3, .06, GM, age=0, ash=0)
    g.dach(D, [e(18), e(-18), sp], **d)
    v = Wand([(24.05, 4.45), (24.05, -4.45)])
    g.rect(v, 0, v.L, UK, 6.8, 0, B, **k)
    o = Op(4.45, 5.8, UK, 2.42, 'arch', n=10)
    s = o.ss()
    g.between(v, s, o.lo(s), o.hi(s), .06, 'NischeBlau', age=0, ash=0)
    farbbild(g, B, ziegelbild)
    return g
