"""Palais im Großen Garten, südöstliche Hälfte des Mittelbaus; die nordwestliche ist dasselbe Modell, um die Mitte gedreht.

Risalit mit Säulenportal und Segmentgiebel, die beiden Hoffronten, dreiläufige Hoftreppen zum Festsaal, Dach mit Firstgitter und Schornstein.
"""
from pgglib import *
from pgglib import _r
from pgg_fluegel import gitterbogen, KN, YK, YF, VF

OX, OZ, OY = float(O_[0]), float(O_[1]), 0.0
INFO = {"file": "pgg_mitte.glb", "x": OX, "z": OZ, "y": OY, "yaw": 0.0, "teilhoehe": 34.0, "zelle": 34.0, "boden": .06,
        "notes": "Palais im Großen Garten, halber Mittelbau mit Hoftreppen: Umriss LoD2, Fassade aus zwei Fotos, Treppenlage aus eingemessenem Südostfoto."}
H = netz(OX, OZ)
UW, UR, VR, VH = 7.0, 10.2, 5.5, 12.55                              # Hofwand, Risalit, halbe Risalitbreite, Hofseite der Flügel
VS = .92                                                           # Ausladung der Säulenpaare
YB = .86                                                           # Hofboden
FIRST = 23.30
ANSICHTEN = {}
WF = Wand([H(UR, VR), H(UR, -VR)])                                 # Risalitfront, s = VR - V


def wn(a, b, n):
    """Wand von a nach b in Gebäudeachsen, so gerichtet, dass ihre Normale nach n = (u, v) zeigt"""
    t = (b[0] - a[0], b[1] - a[1])
    return Wand([H(*a), H(*b)] if -t[1] * n[0] + t[0] * n[1] > 0 else [H(*b), H(*a)])


# ---------------------------------------------------------------- Risalit
def risalit(g):
    w, m, L = WF, VR, 2 * VR
    P = [(m - 3.25, m - 1.42), (m + 1.42, m + 3.25)]               # Säulenpaare
    X = [m - 2.80, m - 1.82, m + 1.82, m + 2.80]
    # ---- Erdgeschoss: Bogenportal zwischen dorischen Säulenpaaren
    g.st = SU
    o = Op(m, 2.56, FU, 4.12, 'arch')
    g.fenster(w, o, .62, frame=[(.30, 0), (.30, .06), (.24, .10), (.16, .07), (.06, .08), (0, .05)], glas=None, sill=False, **KP)
    tuerblatt(g, w, m, 2.56, .92, 3.98, -.52)
    g.box(w, o.a, o.b, 3.96, 4.16, -.60, -.42, RG, faces='ftb', **N0)
    k = Op(m, 2.56, 4.12, 4.12, 'arch')
    g.rect(w, o.a, o.b, 4.10, 5.42, -.58, 'GlasMatt', **N0)
    gitterbogen(g, w, k, -.50)
    g.box(w, o.a - .3, o.b + .3, FU, .92, -.7, .16, faces='flrt', c=.02, **KP)
    for q in (-1, 1):
        a, b = sorted((m + q * 1.30, m + q * 1.62))
        g.sweep('Stone', [(a, 0), (b, 0)], [(.04, 3.88), (.10, 3.92), (.14, 4.02), (.14, 4.08), (.04, 4.13)], w=w, caps=True, **KG)
    figur(g, 'pg_satyr', w, m, 5.28, .06, 1.0, SO_)
    lochwand(g, w, 0, L, FU, GU + .05, [o], **KW)
    bossen(g, w, 0, L, [(m, lambda y: 1.62 if y < 4.2 else 1.46)])
    sockelzug(g, w, 0, L, [(o.a - .3, o.b + .3)] + P)
    for a, b in P:
        g.sweep('Stone', [(a - .04, 0), (a - .04, VS + .06), (b + .04, VS + .06), (b + .04, 0)], [(.05, FU), (.05, 1.02), (0, 1.08), (0, 1.14)], w=w, **KP)
        g.box(w, a - .04, b + .04, 1.13, 1.14, 0, VS + .06, faces='t', **KG)
        # Gebälkblock mit Triglyphen
        g.box(w, a, b, 5.36, GU + .06, -.02, VS, faces='flrb', **KP)
        g.sweep('Stone', [(a, 0), (a, VS), (b, VS), (b, 0)], [(0, 5.80), (.045, 5.83), (.045, 5.89), (0, 5.90)], w=w, **KG)
        g.sweep('Stone', [(a, 0), (a, VS), (b, VS), (b, 0)], [(0, 6.50), (.05, 6.55), (.05, 6.64), (0, 6.66)], w=w, **KG)
        if not lmlib.GROB:
            for x in (a + .30, (a + b) / 2, b - .30):
                for t in (-1, 0, 1):
                    g.box(w, x + t * .105 - .038, x + t * .105 + .038, 5.92, 6.50, VS, VS + .05, faces='flr', c=.015, **KP)
                    g.box(w, x + t * .105 - .028, x + t * .105 + .028, 5.70, 5.78, VS, VS + .05, faces='flrb', **KG)
    for x in X:
        dorisch(g, w, x, VS / 2, .285, 1.14, 5.36, alt=.42)
        dorisch_wand(g, w, x, 1.14, 5.36)
    # ---- Obergeschoss: Festsaalfenster, ionische Säulen, Nischenfiguren
    g.st, D = SO_, DO
    f = fenster(g, w, m, 2.56, GO + .06, 11.02, D, 'arch', cols=3, rows=7, tief=.55, frame=[(.20, 0), (.20, .06), (.14, .09), (.08, .05), (.02, .05), (0, .02)])
    docken(g, w, f.a, f.b, GO + .06, 8.40, D - .06, 8)
    figur(g, 'pg_kopf_a', w, m, 12.36, D + .04, 1.06)
    ops = [f]
    for i, q in enumerate((-1, 1)):
        c = m + q * 4.08
        n = Op(c, 1.04, 8.56, 10.62, 'arch')
        ops.append(n)
        g.nische(w, n, .44, d=D, segs=10, **KP)
        g.sweep('Stone', n.contour(), [(.11, 0), (.11, .045), (.03, .05), (0, .01)], w=w, plane='v', base=D, **KP)
        g.box(w, c - .62, c + .62, 8.42, 8.56, D - .4, D + .14, faces='flrtb', c=.02, **KG)
        figur(g, ('ab_d', 'ab_c')[i], w, c, 8.56, D - .10, 1.98)
        figur(g, 'pg_brust', w, c, 11.48, D, .80)
        figur(g, 'sc_gehaenge', w, c, 12.80, D, .78)
        putzfeld_(g, w, c, 1.10, GO + .34, 8.24, D)
        figur(g, 'pg_brust', w, c, 7.86, D, .68)
        pilaster(g, w, *sorted((m + q * 5.42, m + q * 4.80)), D)
        a, b = P[i]
        # Postament der Säulen
        g.sweep('Stone', [(a, D), (a, VS), (b, VS), (b, D)], [(.06, GO - .06), (.06, GO + .16), (0, GO + .24), (0, 8.24), (.05, 8.30), (.07, 8.42), (0, BZ)], w=w, **KP)
        g.box(w, a, b, BZ - .01, BZ, D, VS, faces='t', **KG)
        g.box(w, a, b, AR, AR + .02, D, VS, faces='b', **KP)
        for x in (a + .45, b - .40) if q < 0 else (a + .40, b - .45):
            g.box(w, x - .24, x + .24, BZ, KA, D - .02, D + .05, faces='flr', c=.012, **KP)
            ionkapitell(g, w, x, .46, D, D + .05, KA, AR)
        figur(g, 'pg_schnur', w, (a + b) / 2, 11.10, D, .74)
    for x in X:
        saeule(g, w, x, VS / 2, .255, BZ, AR)
    wandstreifen(g, w, 0, L, GO - .01, AR + .02, ops, D, **KW)
    # ---- Attika: Büste zwischen Volutenpaaren
    attika(g, w, 0, L, m, 4.02, 0, 'pg_bueste_a', .87, 1.02, (5.42, 4.90), False)
    for x in X:
        volute(g, w, x)
    segmentgiebel(g, w, m)
    # ---- Seiten mit den Türen der Hoftreppen
    for q in (1, -1):
        s = wn((UW, q * VR), (UR, q * VR), (0, q))
        c, e = (1.60, (2.52, 3.12)) if q > 0 else (1.60, (.08, .68))
        g.st = SU
        g.rect(s, 0, s.L, FU, GU + .05, 0, 'Stone', **KW)
        bossen(g, s, 0, s.L)
        sockelzug(g, s, 0, s.L)
        g.st = SO_
        o = fenster(g, s, c, 1.30, 7.10, 11.20, D, 'arch', cols=2, rows=5, tief=.40, frame=[(.16, 0), (.16, .05), (.10, .08), (.03, .05), (0, .02)])
        tuerblatt(g, s, c, 1.22, 7.12, 10.05, D - .36)
        g.box(s, o.a, o.b, 7.02, 7.12, D - .5, D + .12, faces='ft', **KP)
        figur(g, 'pg_kopf_b', s, c, 11.98, D + .03, .72)
        lochwand(g, s, 0, s.L, GO - .01, AR + .02, [o], d=D, **KW)
        pilaster(g, s, *e, D)
        t = fenster(g, s, c, 1.02, 14.90, 16.20, DA_, cols=2, rows=3, bank=True, frame=[(.12, 0), (.12, .035), (.04, .045), (0, .02)])
        lochwand(g, s, 0, s.L, AT - .02, 16.68, [t], d=DA_, **KW)


def dorisch_wand(g, w, x, y0, y1):
    """flacher Wandpfeiler hinter jeder Portalsäule"""
    g.box(w, x - .30, x + .30, y0, y1 - .22, -.02, .09, faces='flr', c=.015, **KP)
    g.box(w, x - .36, x + .36, y1 - .24, y1, -.02, .15, faces='flrb', c=.02, **KG)


def volute(g, w, s, b=.36, mat='SteinRuss'):
    """große Volutenkonsole der Attika mit Fruchtschnur auf der Stirn, vom Regen geschwärzt"""
    P = [(DA_, 14.28), (.58, 14.28), (.76, 14.32), (.88, 14.44), (.92, 14.62), (.86, 14.80), (.74, 14.91), (.60, 14.97), (.47, 15.10), (.39, 15.34), (.35, 15.64), (.34, 15.94), (.38, 16.14), (.43, 16.30), (.40, 16.48), (.28, 16.58), (DA_, 16.60)]
    g.sweep(mat, [(s - b / 2, 0), (s + b / 2, 0)], P, w=w, caps=True, **KP)
    if lmlib.GROB:
        return
    v, g.grp = g.grp, 'nah'
    for q in (-1, 1):
        for cx, cy, r, a0, dr in ((.60, 14.62, .27, -1.4, 8.5), (.26, 16.36, .17, 1.2, -7.0)):
            t = np.linspace(0, 1, 20)
            g.tube(mat, [_r(w, s + q * (b / 2 + .005), cy + r * (1 - .82 * u) * math.sin(a0 + dr * u), cx + r * (1 - .82 * u) * math.cos(a0 + dr * u)) for u in t], [.034 * (1 - .5 * u) for u in t], 5, **KG)
    g.grp = v
    figur(g, 'pg_schnur_k', w, s, 16.34, .36, .86, mat)


def segmentgiebel(g, w, m):
    """Segmentgiebel mit Wappenrelief, Statue und Fruchtvasen"""
    y, b, h = AO + .10, 4.45, 2.02
    r = (b * b + h * h) / (2 * h)
    A = math.asin(b / r)
    n = 12 if lmlib.GROB else 28
    B = [(m + r * math.sin(t), y + h - r + r * math.cos(t)) for t in np.linspace(-A, A, n + 1)]
    g.box(w, 0, 2 * VR, AO, y, -.6, .34, faces='ft', **KG)
    V, N = w.map(np.array([p[0] for p in B]), np.array([p[1] for p in B]), np.full(n + 1, .02), np.repeat([[0, 0, 1.0]], n + 1, 0))
    g.add('Stone', V, N, np.array(B), [(0, i, i + 1) for i in range(1, n)], **KG)
    figur(g, 'pg_segment', w, m, y + .02, .03, 1.10, 'SteinRuss')
    g.sweep('Stone', B, [(.34, -.5), (.34, .46), (.27, .46), (.22, .38), (.13, .34), (.10, .16), (.02, .12), (0, .02), (0, -.5)], w=w, plane='v', caps=True, fest=True, **KD)
    # Dach hinter dem Giebel läuft als flache Tonne in das Hauptdach
    r2 = r + .33
    T = [(m + r2 * math.sin(t), y + h - r + r2 * math.cos(t)) for t in np.linspace(-A * .98, A * .98, 9 if lmlib.GROB else 17)]
    T = [(-.5, TR - .02)] + T + [(2 * VR + .5, TR - .02)]
    for (s0, y0), (s1, y1) in zip(T, T[1:]):
        dachflaeche(g, _r(w, s0, y0, .30), _r(w, s1, y1, .30), _r(w, s0, y0, -5.6), _r(w, s1, y1, -5.6), DA, 2, .45)
    e = y + h + .32
    g.box(w, m - .32, m + .32, e - .12, e + .34, -.34, .30, c=.02, **KD)
    figur(g, 'ab_b', w, m, e + .34, -.02, 2.02, 'SteinRuss')
    for q in (-1, 1):
        c = m + q * 5.02
        g.box(w, c - .33, c + .33, AO, AO + .62, -.36, .30, c=.02, **KD)
        figur(g, 'pg_vase', w, c, AO + .62, -.03, .96)


# ---------------------------------------------------------------- Hoffronten
def hoffront(g, q):
    w = wn((UW, q * VR), (UW, q * VH), (1, 0))
    sv = lambda a: VH - a if q > 0 else a - VR                     # Abstand von der Mittelachse -> Wandmeter
    X = (sv(7.30), sv(10.75))
    g.st = SU
    c = sv(10.90)
    o = fenster(g, w, c, 1.40, 5.06, 6.20, 0, cols=3, rows=2, tief=.36, frame=[(.14, 0), (.14, .04), (.03, .05), (0, .02)])
    rautengitter(g, w, Op(c, 1.38, 5.08, 6.18), -.14, step=.24, mat='Eisen')
    lochwand(g, w, 0, w.L, FU, GU + .05, [o], **KW)
    bossen(g, w, 0, w.L, [(c, lambda y: .86 if 5.0 < y < 6.3 else 0)])
    sockelzug(g, w, 0, w.L)
    g.st = SO_
    ops, at = [], []
    for i, c in enumerate(X):
        f = fenster(g, w, c, 1.34, GO + .06, 10.85, DO, cols=2, rows=6, tief=.40)
        docken(g, w, f.a, f.b, GO + .06, 8.08, DO - .10, 5, .080)
        ops.append(f)
        for t in (-1, 1):
            lmlib.konsole(g, w, c + t * .92, 10.62, 11.34, .17, .20, base=DO, **KG)
        g.box(w, c - .80, c + .80, 11.04, 11.34, DO - .02, DO + .05, faces='flrb', **KP)
        g.sweep('Stone', [(c - 1.06, DO), (c - 1.06, DO + .10), (c + 1.06, DO + .10), (c + 1.06, DO)], [(0, 11.33), (.05, 11.37), (.16, 11.42), (.18, 11.50), (.02, 11.53)], w=w, caps=True, **KG)
        lmlib.haube(g, w, c, 11.52, 2.42, 'drei', .60, .15, .30, base=DO, **KG)
        giebelfeld(g, w, c, 11.50, 2.28, .62, DO + .09)
        figur(g, 'ta_maske_a', w, c, 11.50, DO + .09, .62)
        at.append(fenster(g, w, c, 1.32, 14.72, 16.05, DA_, cols=3, rows=3, bank=True, frame=[(.12, 0), (.12, .035), (.04, .045), (0, .02)]))
        s = Wand([w.xz(0, -.62), w.xz(w.L, -.62)])
        kleine_gaube(g, s, c, 18.02, 2.2)
    lochwand(g, w, 0, w.L, GO - .01, AR + .02, ops, d=DO, **KW)
    lochwand(g, w, 0, w.L, AT - .02, 16.68, at, d=DA_, **KW)


def gesimse(g):
    s = VS
    v = [(UW, VH), (UW, VR), (UR, VR), (UR, 3.25), (UR + s, 3.25), (UR + s, 1.42), (UR, 1.42), (UR, -1.42), (UR + s, -1.42), (UR + s, -3.25), (UR, -3.25), (UR, -VR), (UW, -VR), (UW, -VH)]
    simse(g, Wand([H(*p) for p in v]), was=(0, 1))
    glatt = Wand([H(*p) for p in (v[0], v[1], v[2], v[11], v[12], v[13])])
    simse(g, glatt, was=(2, 3))
    for a, b in ((v[0], v[1]), (v[12], v[13])):
        simse(g, Wand([H(*a), H(*b)]), was=(4,))


# ---------------------------------------------------------------- Dach
def dach(g):
    a = .46
    E, K, F = UW + a, UW + a - KN, 0.0
    X = K * (FIRST - YF) / (FIRST - YK)                            # dort trifft die Dachfläche auf den Flügelfirst
    dachband(g, H, [(E, 13.4), (E, -13.4)], [(K, 15.9), (K, -15.9)], TR, YK)
    dachband(g, H, [(K, 15.9), (K, -15.9)], [(X, 17.75), (X, -17.75)], YK, YF)
    dachband(g, H, [(X, 17.75), (X, -17.75)], [(F, 16.3), (F, -16.3)], YF, FIRST)
    gratleiste(g, H, (K, 15.0, YK + .02), (K, -15.0, YK + .02))
    for q in (-1, 1):
        P = [H(0, q * 16.3), H(X, q * 17.75), H(0, q * 17.75)]
        g.dach(DA, [(P[0][0], FIRST, P[0][1]), (P[1][0], YF, P[1][1]), (P[2][0], YF, P[2][1])], age=.45, ash=1.0)
        gratleiste(g, H, (F, q * 16.3, FIRST + .02), (X, q * 17.70, YF + .02))
    firstgitter(g)
    schornstein(g, 16.75)


def firstgitter(g):
    """Eisenbrüstung auf dem First: dunkle Tafeln mit hell gerahmten Durchbrüchen, darauf große Blüten; die andere Hälfte bringt der gedrehte Bau mit"""
    L, B = 16.1, 4.17
    y0, y1 = FIRST - .06, FIRST + .96
    w = wn((0, L), (0, 0), (1, 0))
    r = wn((0, L), (0, 0), (-1, 0))
    C = [B * (i + (j + .5) / 3) for i in range(4) for j in range(3) if B * (i + (j + .5) / 3) < L - .5]
    for f, sv in ((w, lambda v: L - v), (r, lambda v: v)):
        ops = [Op(sv(v), .64, y0 + .24, y1 - .20) for v in C]
        g.panel(f, 0, L, y0, y1, ops, d=.05, mat='BlechDunkel', **N0)
        for o in ops:
            c = o.contour()
            g.sweep('SprosseWeiss', c + [c[0]], [(.0, .05), (.0, .075), (-.075, .075), (-.075, -.02)], w=f, plane='v', **N0)
            if not lmlib.GROB:
                for x in (o.a, o.b):
                    for y in (o.y0, o.y1):
                        g.box(f, x - .055, x + .055, y - .055, y + .055, .05, .085, 'SprosseWeiss', faces='flrtb', **N0)
        g.sweep('BlechDunkel', [(0, 0), (L, 0)], [(.05, y0), (.09, y0 + .02), (.09, y0 + .12), (.05, y0 + .14)], w=f, **N0)
        g.sweep('BlechDunkel', [(0, 0), (L, 0)], [(.05, y1 - .12), (.11, y1 - .06), (.13, y1), (.13, y1 + .05), (-.01, y1 + .06)], w=f, **N0)
        for i in range(4):
            g.box(f, sv(B * i) - .15 if i else sv(0) - (.15 if f is w else 0), sv(B * i) + .15 if i else sv(0) + (0 if f is w else .15), y0, y1, .04, .10, 'BlechDunkel', faces='flr', **N0)
    for i in range(4):
        x, z = H(0, B * i)
        g.lathe('BlechDunkel', (x, z), [(.20, y1 + .03), (.19, y1 + .08), (.15, y1 + .10)], 8, **N0)
        g.fig('pg_bluete', x, y1 + .08, z, -math.degrees(W0), .98, 'Eisen')


def schornstein(g, v):
    """Schornstein in Obeliskenform: getäfelter Schaft, Kopf mit Bogenkranz, Zapfenurne"""
    a = .66
    P = lambda k: [H(-k, v + k), H(k, v + k), H(k, v - k), H(-k, v - k)]
    ring = lambda k: Wand(P(k) + P(k)[:1])
    w = ring(a)
    g.sweep('Stone', P(a), [(.10, 21.2), (.10, 23.0), (0, 23.08), (0, 25.55), (.06, 25.60), (.14, 25.70), (.14, 25.82), (-.06, 25.90), (-.06, 26.10), (-.12, 26.14), (-.12, 26.40)], closed=True, **KG)
    for i in range(4):
        s = 2 * a * (i + .5)
        putzfeld_(g, w, s, .74, 23.34, 25.32, 0)
        if not lmlib.GROB:
            figur(g, 'pg_schnur_k', w, s, 25.10, .0, .84)
            for q in (-1, 1):                                      # Voluten tragen den Bogenkranz
                g.scheibe(w, s + q * .34, 26.24, [(.17, -.16), (.17, .02), (.10, .0), (0, .06)], 9, **KG)
    x, z = H(0, v)
    n = 8 if lmlib.GROB else 16
    g.lathe('Stone', (x, z), [(.50, 26.36), (.62, 26.42), (.64, 26.52), (.52, 26.56), (.40, 26.60), (.40, 26.96), (.56, 27.02), (.60, 27.12), (.44, 27.18), (.30, 27.22)], n, **KD)
    if not lmlib.GROB:
        for i in range(10):
            t = 2 * math.pi * i / 10
            g.tube('Stone', [(x + r_ * math.cos(t), y, z + r_ * math.sin(t)) for r_, y in ((.60, 26.50), (.66, 26.72), (.56, 27.04))], .045, 5, **KD)
    g.fig('pg_zapfen', x, 27.16, z, 0, .80, 'SteinRuss')


# ---------------------------------------------------------------- Hoftreppe
A0, A1, A2, U1, U2, U3 = 4.50, 9.40, 9.25, 14.0, 10.70, 10.50        # Antritt, Podestkante, innere Wange; Innenkante, Austritt des mittleren Laufs, Vorderkante oben
Y1, Y2, Y3 = 3.18, 4.80, 7.12                                      # Podeste und Saalschwelle


def stufen(g, w, n, auftritt, y0, y1):
    """n Steigungen vor der Wandlinie w, nach hinten steigend, mit vorstehender Trittkante"""
    h = (y1 - y0) / n
    if lmlib.FLACH:
        V = [_r(w, 0, y0, 0), _r(w, w.L, y0, 0), _r(w, w.L, y1, -auftritt * (n - 1)), _r(w, 0, y1, -auftritt * (n - 1))]
        g.poly('Stone', V, n=(0, 1, 0), **KG)
        return
    for i in range(n):
        y, d = y0 + h * (i + 1), -auftritt * i
        g.sweep('Stone', [(0, d), (w.L, d)], [(-.03, y - h - .02), (-.03, y - .055), (0, y - .045), (0, y - .012), (-.012, y), (-auftritt - .04, y)], w=w, caps=True, smooth=False, age=.55, ash=0)


def wangenmauer(g, w, P, d0, d1, breit=.05):
    """Treppenwange: Mauer bis zur schrägen Oberkante, darauf Deckplatten; P = Oberkante [(s, y)] von links nach rechts"""
    Q = [(P[0][0], FU)] + P + [(P[-1][0], FU)]
    wange(g, w, Q, d0, d1)
    g.sweep('Stone', P, [(.10, d0 - breit), (.10, d1 + breit), (.02, d1 + breit), (0, d1 + breit - .02), (0, d1 - .02)], w=w, plane='v', caps=True, fest=True, **KG)
    g.sweep('Stone', P, [(0, d0 + .02), (0, d0 - breit), (.10, d0 - breit)], w=w, plane='v', caps=False, fest=True, **KG)


def schichten(g, w, P, vor=.045, k=0):
    """Bandrustika unter einer schrägen Oberkante"""
    if lmlib.GROB:
        return
    s = np.array([p[0] for p in P])
    y = np.array([p[1] for p in P])
    x = np.linspace(s[0], s[-1], 200)
    yo = np.interp(x, s, y)
    while SL + QH * k < yo.max() - .2:
        u, o = SL + QH * k, SL + QH * (k + 1)
        m = x[yo > o + .02]
        if len(m) and m[-1] - m[0] > .15:
            a, b = m[0], m[-1]
            g.sweep('Stone', [(a, 0), (b, 0)], [(0, u + .012), (vor - .02, u + .016), (vor, u + .040), (vor, o - .040), (vor - .02, o - .016), (0, o - .012)], w=w, caps=True, smooth=False, uvy=True, **KW)
        k += 1


def kante(w, *P):
    """Punkte (Gebäudekoordinate längs, Höhe) in Wandmetern, von links nach rechts"""
    return sorted(P)


def treppe(g, q):
    g.st = SU
    V = lambda a: q * a
    # unterer Lauf
    w = wn((U1 + .04, V(A0)), (16.74, V(A0)), (0, -q))
    stufen(g, w, 15, .35, YB, Y1)
    # vordere Wange, bündig mit der Stirnseite des Flügels
    f = wn((17.0, V(5.55)), (17.0, V(VH)), (1, 0))
    sf = (lambda a: VH - a) if q > 0 else (lambda a: a - 5.55)
    y_ = lambda a: YB + (Y1 - YB) * (a - A0 + .20) / (A1 - A0)
    P = sorted([(sf(5.55), y_(5.55) + .08), (sf(A1 - .10), Y1 - .02), (sf(VH), Y1 - .02)])
    wangenmauer(g, f, P, -.27, 0)
    schichten(g, f, P)
    sockelzug(g, f, 0, f.L)
    # Block am Antritt
    b = wn((17.04, V(4.38)), (17.04, V(5.62)), (1, 0))
    g.box(b, 0, b.L, FU, 1.52, -.52, 0, faces='flrtb', c=.02, **KP)
    g.box(b, -.04, b.L + .04, 1.50, 1.62, -.56, .04, faces='flrtb', c=.02, **KG)
    for u in (17.04 - .52,):
        k = wn((u, V(4.38)), (u, V(5.62)), (-1, 0))
        g.rect(k, 0, k.L, FU, 1.52, 0, 'Stone', **KP)
        g.rect(k, -.04, k.L + .04, 1.50, 1.62, .04, 'Stone', **KG)
    # innere Wange des unteren Laufs
    i = wn((U1, V(A0 - .02)), (U1, V(A2)), (-1, 0))
    si = (lambda a: a - A0 + .02) if (np.array(i.xz(0)) - np.array(H(U1, V(A0 - .02)))) @ np.ones(2) == 0 or np.hypot(*(np.array(i.xz(0)) - np.array(H(U1, V(A0 - .02))))) < .01 else (lambda a: A2 - a)
    P = sorted([(si(A0 - .02), YB + .18), (si(A2), y_(A2) + .02)])
    wangenmauer(g, i, P, -.16, 0, .03)
    # Podest 1
    deck(g, 'Stone', ringzug(H, [(U1 - .02, V(A1 - .05)), (17.0, V(A1 - .05)), (17.0, V(VH)), (U1 - .02, V(VH))]), Y1, age=.55, ash=0)
    e = wn((17.0, V(A1 - .1)), (17.0, V(VH)), (1, 0))
    g.sweep('Stone', [(0, 0), (e.L, 0)], [(0, Y1 - .26), (.05, Y1 - .22), (.09, Y1 - .12), (.09, Y1 - .02), (.05, Y1 + .012), (-.35, Y1 + .014)], w=e, caps=True, **KG)
    # mittlerer Lauf an der Flügelwand
    w = wn((U1, V(A2 + .16)), (U1, V(VH)), (1, 0))
    stufen(g, w, 10, (U1 - U2) / 9, Y1, Y2)
    m = wn((U3, V(A2)), (U1, V(A2)), (0, -q))
    vorn = np.hypot(*(np.array(m.xz(0)) - np.array(H(U3, V(A2))))) < .01
    sm = (lambda u: u - U3) if vorn else (lambda u: U1 - u)
    P = sorted([(sm(U3), Y2 + .12), (sm(U2), Y2 + .12), (sm(U1), Y1 + .12)])
    wangenmauer(g, m, P, -.20, 0, .04)
    schichten(g, m, P)
    # Podest 2
    deck(g, 'Stone', ringzug(H, [(UW, V(A2)), (U2 + .02, V(A2)), (U2 + .02, V(VH)), (UW, V(VH))]), Y2, age=.55, ash=0)
    # oberer Lauf vor der Hofwand
    w = wn((UW, V(A2)), (U3 - .24, V(A2)), (0, q))
    n = 14
    stufen(g, w, n, (A2 - 5.62) / (n - 1), Y2, Y3)
    deck(g, 'Stone', ringzug(H, [(UW, V(5.45)), (U3 - .2, V(5.45)), (U3 - .2, V(5.64)), (UW, V(5.64))]), Y3, age=.5, ash=0)
    v = wn((U3, V(VR)), (U3, V(A2)), (1, 0))
    sv = (lambda a: A2 - a) if q > 0 else (lambda a: a - VR)
    o = Op(sv(7.40), 1.02, FU, 3.42, 'arch')
    ov = [Op(sv(a), .44, 2.28, 3.24, 'oval') for a in (6.05, 8.72)]
    g.fenster(v, o, .16, frame=[(.16, 0), (.16, .05), (.03, .05), (0, .02)], glas=None, sill=False, **KP)
    g.rect(v, o.a, o.b, FU, 3.96, -.15, SO_, **KW)
    for z in ov:
        g.fenster(v, z, .30, frame=[(.10, 0), (.10, .035), (0, .02)], glas='GlasMatt', holz=None, **KP)
        g.rect(v, z.a, z.b, z.y0, z.y1, -.29, 'Eisen', **N0)
        rautengitter(g, v, z, -.12, step=.15, mat='Eisen')
    yu = Y2 - .04
    r = wn((UR - .02, V(VR)), (U3, V(VR)), (0, -q))                # Rücksprung zur Risalitfront
    g.rect(r, 0, r.L, FU, Y3 + .14, 0, 'Stone', **KP)
    lochwand(g, v, 0, v.L, FU, yu, [o] + ov, **KW)
    bossen(g, v, 0, v.L, [(o.c, lambda y: .70 if y < 3.42 else .74 if y < 4.2 else 0)] + [(z.c, lambda y: .34 if 2.1 < y < 3.4 else 0) for z in ov], y1=SL + 6 * QH, vor=.045)
    sockelzug(g, v, 0, v.L, [(o.a - .16, o.b + .16)])
    P = sorted([(sv(VR), Y3 + .14), (sv(5.62), Y3 + .14), (sv(A2), Y2 + .12)])
    schichten(g, v, P, k=6)
    T = [(P[0][0], yu)] + P + [(P[-1][0], yu)]
    T = [p for j, p in enumerate(T) if j == 0 or math.dist(p, T[j - 1]) > .02]
    wange(g, v, T, -.22, 0)
    g.sweep('Stone', P, [(.10, -.26), (.10, .04), (.02, .04), (0, .02), (0, -.24)], w=v, plane='v', caps=True, fest=True, **KG)
    # Hofboden in der Treppengabel
    deck(g, 'PlattenGrau', ringzug(H, [(UR - .1, V(3.4)), (17.0, V(3.4)), (17.0, V(A0 + .1)), (U1 + .1, V(A0 + .1)), (U1 + .1, V(A2 + .1)), (UR - .1, V(A2 + .1))]), YB + .02, age=.4, ash=0)
    # Geländer
    R = lambda u, a, y: (H(u, V(a))[0], y, H(u, V(a))[1])
    gelaender(g, [R(U1 - .08, A0 + .05, YB + .24), R(U1 - .08, A2 - .06, y_(A2) + .10)])
    gelaender(g, [R(U1 - .05, A2 + .10, Y1 + .20), R(U2, A2 + .10, Y2 + .20), R(U3 - .11, A2 + .06, Y2 + .20), R(U3 - .11, 5.62, Y3 + .22)])
    gelaender(g, [R(16.92, A1 - .05, Y1), R(16.92, VH - .12, Y1)])
    # Kollision: Podeste als Blöcke, Läufe als Rampen, Wangen als Mauern
    for u0, u1, a0, a1, y in ((U1, 17.0, A1, VH, Y1), (UW, U2, A2, VH, Y2), (16.55, 17.05, 4.38, 5.62, 1.62), (UW, U3, VR, 5.7, Y3)):
        g.kol(ringzug(H, [(u0, V(a0)), (u1, V(a0)), (u1, V(a1)), (u0, V(a1))]), FU, y)
    for Q in ([R(U1, A0, YB), R(17.0, A0, YB), R(17.0, A1, Y1), R(U1, A1, Y1)], [R(U1, A2, Y1), R(U1, VH, Y1), R(U2, VH, Y2), R(U2, A2, Y2)], [R(UW, A2, Y2), R(U3, A2, Y2), R(U3, 5.62, Y3), R(UW, 5.62, Y3)]):
        n = np.cross(np.subtract(Q[1], Q[0]), np.subtract(Q[2], Q[0]))
        Q = Q if n[1] > 0 else Q[::-1]
        g.col += [Q[0], Q[1], Q[2], Q[0], Q[2], Q[3]]
    for u0, u1, a0, a1, y in ((16.74, 17.0, 5.55, A1, Y1), (U3 - .22, U3, VR, A2, Y2), (U2, U1, A2, A2 + .2, Y1 + .6), (U1 - .1, U1 + .06, 6.8, A2, 2.9)):
        g.kol(ringzug(H, [(u0, V(a0)), (u1, V(a0)), (u1, V(a1)), (u0, V(a1))]), FU, y)
    g.st = SO_


def bau():
    g = Geo()
    risalit(g)
    for q in (1, -1):
        hoffront(g, q)
        treppe(g, q)
    gesimse(g)
    dach(g)
    for P, y in (([(0, VR), (UR, VR), (UR, -VR), (0, -VR)], TR), ([(0, VH), (UW, VH), (UW, -VH), (0, -VH)], TR), ([(0, 16.3), (3.2, 15), (3.2, -15), (0, -16.3)], 21.4)):
        g.kol(ringzug(H, P), FU if y == TR else TR, y)
    for q in (1, -1):
        for a, b in ((1.42, 3.25),):
            g.kol(ringzug(H, [(UR, q * a), (UR + VS, q * a), (UR + VS, q * b), (UR, q * b)]), FU, 5.36)
    return g


def strahler():
    return []
