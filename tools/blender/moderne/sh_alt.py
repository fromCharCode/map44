"""Schwimmhalle von 1969: Hängedach zwischen zwei hohen Rändern, geschlossene rote Giebelscheiben, verglaste Längsseiten.

Alle 6,08 m steht ein Binder: außen eine Konsole aus Beton unter dem Randträger, darunter eine schräge Stahlstrebe nach außen und ein
Betonbein nach innen. Das Dach hängt um 3,8 m durch, Verlauf nach dem Oberflächenmodell. Geschätzt: Aufbau der Decke, Becken und Tribüne.
"""
from shlib import *

MITTE = (30.65, 19.5)
INFO = info('sh_alt.glb', MITTE, zelle=32.0, teilhoehe=99.0, notes='Schwimmhalle Freiberger Platz von 1969 mit Hängedach, nach Fotos, Höhenmodell und Kataster eigen modelliert')
SOFF = 10.84                                                # Unterkante der Randträger
VN, VS = -1.45, 40.60                                       # Vorderkanten der Randträger
ON, OS = -1.16, 40.22                                       # Enden der Ortgangbleche, die Randträger stehen davor


def giebel(g, a, b, aussen):
    """Giebelscheibe zwischen s = a und b: rot verputzt, die schrägen Stirnen mit Kunststeinplatten"""
    kn = lambda y: -1.02 - (11.1 - y) * .291                # nördliche und südliche Kante, unten weiter außen
    ks = lambda y: 40.02 + (11.1 - y) * .240
    V = [ks(TIEF)] + ([kn(TIEF)] if not lmlib.GROB else [kn(TIEF)])
    oben = [(v, dach(v) - .30) for v in ([-1.02] + [q[0] for q in DACH[2:-1]] + [40.02])]
    if lmlib.GROB:
        oben = oben[::3] + [oben[-1]]
    for x, s in ((a, -1), (b, 1)):
        w = Wand([(x, 45.0), (x, -5.0)]) if s > 0 else Wand([(x, -5.0), (x, 45.0)])
        q = (lambda v: 45.0 - v) if s > 0 else (lambda v: v + 5.0)
        innen = (s > 0) != aussen
        # in lotrechten Streifen, damit jeder Streifen konvex bleibt
        vs = sorted({p[0] for p in oben})
        rand = [(kn(TIEF), TIEF), (vs[0], oben[0][1]), (vs[0], TIEF)]
        m = 'ShIWand' if innen else ROT
        senkrecht(g, w, m, [(q(v), y) for v, y in rand], **P)
        senkrecht(g, w, m, [(q(v), y) for v, y in [(ks(TIEF), TIEF), (vs[-1], oben[-1][1]), (vs[-1], TIEF)]], **P)
        for (v0, y0), (v1, y1) in zip(oben[:-1], oben[1:]):
            senkrecht(g, w, m, [(q(v0), TIEF), (q(v1), TIEF), (q(v1), y1), (q(v0), y0)], **P)
    # schräge Stirnen: Kunststeinplatten von 1,02 m Höhe mit offener Fuge
    for k, ri in ((kn, -1), (ks, 1)):
        u = 1.27 if ri < 0 else 6.45
        lagen = [u] + [y for y in (2.30, 3.30, 4.33, 5.33, 6.40, 7.39, 8.37, 9.41, 10.42) if y > u + .3] + [11.12]
        if lmlib.GROB:
            lagen = [TIEF, 11.12]
        for y0, y1 in zip(lagen[:-1], lagen[1:]):
            f = 0 if lmlib.GROB else .006
            y0, y1 = y0 + f, y1 - f
            Q = [(a, y0, k(y0) + ri * .03), (b, y0, k(y0) + ri * .03), (b, y1, k(y1) + ri * .03), (a, y1, k(y1) + ri * .03)]
            vieleck(g, STEIN, Q, (0, .2, ri), 2.0, age=.35, ash=0)
            if not lmlib.GROB:
                for x, s in ((a, -1), (b, 1)):
                    vieleck(g, STEIN, [(x, y0, k(y0)), (x, y0, k(y0) + ri * .03), (x, y1, k(y1) + ri * .03), (x, y1, k(y1))], (s, 0, 0), 4.0, age=.35, ash=0)
                for y, s in ((y0, -1), (y1, 1)):
                    vieleck(g, STEIN, [(a, y, k(y)), (b, y, k(y)), (b, y, k(y) + ri * .03), (a, y, k(y) + ri * .03)], (0, s, 0), 4.0, age=.4, ash=0)
        if not lmlib.GROB:
            vieleck(g, 'ShFuge', [(a, TIEF, k(TIEF)), (b, TIEF, k(TIEF)), (b, 11.12, k(11.12)), (a, 11.12, k(11.12))], (0, .2, ri), 4.0, age=.6, ash=0)


def ortgang(g, a, b, s):
    """dunkle Blechkante auf der Giebelscheibe, folgt dem Durchhang; s = Außenseite"""
    x0, x1 = (a - .10, b) if s < 0 else (a, b + .10)
    q = DACH if not lmlib.GROB else DACH[::3] + [DACH[-1]]
    q = [(min(max(v, ON), OS), dach(min(max(v, ON), OS))) for v, y in q]
    for (v0, y0), (v1, y1) in zip(q[:-1], q[1:]):
        for x, n in ((x0, -1), (x1, 1)):
            vieleck(g, 'ShOrtgang', [(x, y0 - .36, v0), (x, y1 - .36, v1), (x, y1 + .06, v1), (x, y0 + .06, v0)], (n, 0, 0), 9.0, age=.3, ash=0)
        vieleck(g, 'ShOrtgang', [(x0, y0 + .06, v0), (x1, y0 + .06, v0), (x1, y1 + .06, v1), (x0, y1 + .06, v1)], (0, 1, 0), 9.0, age=.3, ash=0)
        if not lmlib.GROB:
            u = (x1 - .10, x1) if s > 0 else (x0, x0 + .10)
            vieleck(g, 'ShOrtgang', [(u[0], y0 - .36, v0), (u[1], y0 - .36, v0), (u[1], y1 - .36, v1), (u[0], y1 - .36, v1)], (0, -1, 0), 9.0, age=.5, ash=0)
    for v, n in ((ON, -1), (OS, 1)):
        y = dach(v)
        vieleck(g, 'ShOrtgang', [(x0, y - .36, v), (x1, y - .36, v), (x1, y + .06, v), (x0, y + .06, v)], (0, 0, n), 9.0, age=.3, ash=0)


def dachhaut(g):
    q = DACH if not lmlib.GROB else DACH[::2] + [DACH[-1]]
    xs = rasten(W1, O0, 6.08 if not lmlib.GROB else 80)
    for (v0, y0), (v1, y1) in zip(q[:-1], q[1:]):
        for x0, x1 in zip(xs[:-1], xs[1:]):
            m = 'ShDach' if v0 > -1.2 and v1 < 40 else KAPPE
            vieleck(g, m, [(x0, y0, v0), (x1, y0, v0), (x1, y1, v1), (x0, y1, v1)], (0, 1, 0), 9.0, age=.45, ash=0)
    if lmlib.GROB:
        return
    # Untersicht: helle Akustikdecke, darunter an jedem Binder eine flache Rippe
    vs = np.arange(-.30, 39.51, 1.99)
    for v0, v1 in zip(vs[:-1], vs[1:]):
        y0, y1 = dach(v0) - .55, dach(v1) - .55
        for x0, x1 in zip(xs[:-1], xs[1:]):
            vieleck(g, 'ShIDecke', [(x0, y0, v0), (x1, y0, v0), (x1, y1, v1), (x0, y1, v1)], (0, -1, 0), 9.0, **N0)
        for x in ACHSEN:
            balken(g, (x, y0 + .02, v0), (x, y1 + .02, v1), .34, .22, 'ShIWand')
    # Lichtbänder quer zu den Bahnen
    for x in [3.15] + [a + 3.04 for a in ACHSEN]:
        for i in range(2, 18, 2):
            v0, v1 = vs[i], vs[i] + 1.6
            y0, y1 = dach(v0) - .62, dach(v1) - .62
            vieleck(g, 'ShLicht', [(x - .10, y0, v0), (x + .10, y0, v0), (x + .10, y1, v1), (x - .10, y1, v1)], (0, -1, 0), 9.0, **N0)
        for v in (6.0, 14.0, 22.0, 30.0):
            lampe(x, dach(v) - 1.0, v, 95)


def randtraeger(g):
    """weißer Randträger mit Blechabdeckung, Untersicht steigt zum Glas leicht an"""
    for ri, v_a, v_g in ((-1, VN, GN), (1, VS, GS)):
        a, b = W1 - .27, O0 + .27                           # die Enden greifen über die Stirnen der Giebelscheiben
        w = Wand([(b, v_a), (a, v_a)]) if ri < 0 else Wand([(a, v_a), (b, v_a)])
        g.rect(w, 0, w.L, SOFF, 11.36, 0, WEISS, age=.25, ash=0)
        v_o = ON if ri < 0 else OS
        for x, n in ((a, -1), (b, 1)):
            vieleck(g, WEISS, [(x, SOFF, v_a), (x, SOFF, v_o), (x, 11.36, v_o), (x, 11.36, v_a)], (n, 0, 0), 9.0, age=.25, ash=0)
        if lmlib.GROB:
            continue
        g.box(w, 0, w.L, 11.33, 11.44, -.30, .035, KAPPE, faces='flrtb', age=.2, ash=0)
        for x0, x1 in ((a, W1), (O0, b)):
            vieleck(g, WEISS, [(x0, SOFF, v_a), (x1, SOFF, v_a), (x1, SOFF - .02, v_o), (x0, SOFF - .02, v_o)], (0, -1, 0), 9.0, age=.35, ash=0)
        xs = rasten(W1, O0, 3.04)
        for x0, x1 in zip(xs[:-1], xs[1:]):
            vieleck(g, WEISS, [(x0, SOFF, v_a), (x1, SOFF, v_a), (x1, 10.66, v_g), (x0, 10.66, v_g)], (0, -1, 0), 9.0, age=.35, ash=0)


def konsolen(g):
    for ri, v_g in ((-1, GN), (1, GS)):
        for x in ACHSEN:
            a, b = x - .31, x + .31
            vo, vu = v_g + ri * .55, v_g + ri * .59
            ob, un, hi = 10.86, 8.16, 7.93
            if lmlib.FLACH:
                w = Wand([(b, vu), (a, vu)]) if ri < 0 else Wand([(a, vu), (b, vu)])
                g.rect(w, 0, w.L, un, ob, 0, WEISS, age=.25, ash=0)
                continue
            vieleck(g, WEISS, [(a, un, vu), (b, un, vu), (b, ob, vo), (a, ob, vo)], (0, 0, ri), 1.5, age=.25, ash=0)
            vieleck(g, WEISS, [(a, un, vu), (b, un, vu), (b, hi, v_g), (a, hi, v_g)], (0, -1, 0), 2.0, age=.4, ash=0)
            for xx, n in ((a, -1), (b, 1)):
                vieleck(g, WEISS, [(xx, hi, v_g), (xx, un, vu), (xx, ob, vo), (xx, ob, v_g)], (n, 0, 0), 1.5, age=.25, ash=0)
            if ri < 0:
                strebe(g, x)
            # Betonbein nach innen, unten breiter. Im Süden steht das äußere Bein im Gang hinter der Halle und tritt durch dessen Dach
            for r2 in ((-ri,) if ri < 0 else (-1, 1)):
                y0 = BODEN if ri > 0 else 1.70
                k, f = v_g + r2 * .12, (8.0 - y0) * .455
                q = lambda y, d: (y, k + r2 * (f * (8.0 - y) / (8.0 - y0) + d))
                A, B = [q(8.0, 0), q(8.0, .42), q(y0, .85), q(y0, 0)], 'ShIBeton' if r2 == -ri else WEISS
                for xx, n in ((x - .20, -1), (x + .20, 1)):
                    vieleck(g, B, [(xx, *p) for p in A], (n, 0, 0), 2.0, **N0)
                for (p1, p2), n in (((A[1], A[2]), r2), ((A[3], A[0]), -r2)):
                    vieleck(g, B, [(x - .20, *p1), (x + .20, *p1), (x + .20, *p2), (x - .20, *p2)], (0, .3 if n == r2 else -.3, n), 2.0, **N0)


def strebe(g, x):
    """Stahlstrebe: Kopf- und Fußstück aus Blechen, dazwischen ein Hohlprofil, das sich zum Fuß verjüngt"""
    m = 'ShStrebe'
    def prisma(p, q, br0, br1, t0, t1):
        p, q = np.array(p), np.array(q)                     # (v, y)
        e = (q - p) / np.linalg.norm(q - p)
        n = np.array([-e[1], e[0]])                         # nach oben außen
        if n[1] < 0:
            n = -n
        E = [(x + sx * br, *(r + n * sn * t)[::-1]) for r, br, t in ((p, br0, t0), (q, br1, t1)) for sx, sn in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        c = np.mean(E, 0)
        for f in ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (0, 1, 2, 3), (4, 5, 6, 7)):
            Q = [E[i] for i in f]
            vieleck(g, m, Q, np.mean(Q, 0) - c, 3.0, age=.2, ash=0)
    if lmlib.GROB:
        prisma((-.72, 8.02), (-3.45, 1.40), .11, .09, .11, .08)
        return
    prisma((-.62, 8.05), (-.74, 7.50), .17, .17, .15, .17)
    prisma((-.70, 7.62), (-1.06, 6.86), .13, .10, .16, .11)
    prisma((-1.02, 6.95), (-3.16, 2.12), .10, .085, .11, .085)
    prisma((-3.13, 2.20), (-3.40, 1.62), .085, .12, .085, .13)
    prisma((-3.38, 1.66), (-3.52, 1.16), .15, .15, .10, .12)
    g.grp = 'nah'
    for s in (-1, 1):                                       # Bolzenköpfe
        w = Wand([(x + s * .17, -.4), (x + s * .17, -1.4)]) if s > 0 else Wand([(x + s * .17, -1.4), (x + s * .17, -.4)])
        g.scheibe(w, .30 if s > 0 else .70, 7.70, [(0, .035), (.055, .035), (.055, 0)], 10, m, **N0)
    g.grp = 'main'
    quader(g, 'ShBeton', x - .30, x + .30, -3.85, -3.10, .75, 1.12, weite=9.0)


def glas(g):
    for ri, v in ((-1, GN), (1, GS)):
        w = Wand([(O0, v), (W1, v)]) if ri < 0 else Wand([(W1, v), (O0, v)])
        X = (lambda x: O0 - x) if ri < 0 else (lambda x: x - W1)
        reihen = REIHEN if ri < 0 else [6.62] + REIHEN[6:]
        kanten = [W1] + [e for x in ACHSEN for e in (x - .31, x + .31)] + [O0]
        S = [kanten[0]]
        for i, (a, b) in enumerate(zip(kanten[:-1], kanten[1:])):
            S += [a + (b - a) * k / 3 for k in (1, 2, 3)] if i % 2 == 0 else [b]
        S = sorted(X(s) for s in S)
        if lmlib.GROB:
            g.rect(w, 0, w.L, reihen[0], reihen[-1], 0, 'ShGlasA', uvo=(0, -reihen[0]), age=0, ash=himmel(w) / 4 + .05)
        else:
            tuer = X(56.95 + 1.82) if ri < 0 else None
            for a, b in zip(S[:-1], S[1:]):
                R = list(reihen)
                if tuer is not None and abs(a - tuer) < .1:
                    R = [REIHEN[0]] + REIHEN[2:]
                    for u, o in ((a + .03, a + .13), (b - .13, b - .03)):
                        g.box(w, u, o, R[0] + .02, R[1], -.05, .05, GOLD, faces='flr', **N0)
                    for u, o in ((R[0] + .02, R[0] + .15), (R[1] - .12, R[1] - .02)):
                        g.box(w, a + .13, b - .13, u, o, -.05, .05, GOLD, faces='ftb', **N0)
                    g.grp = 'nah'
                    g.tube('ShEdel', [(*w.xz(b - .16, .05)[:1], 2.72, w.xz(b - .16, .05)[1]), (w.xz(b - .16, .11)[0], 2.72, w.xz(b - .16, .11)[1]), (w.xz(b - .29, .11)[0], 2.72, w.xz(b - .29, .11)[1])], .012, 6)
                    g.grp = 'main'
                for u, o in zip(R[:-1], R[1:]):
                    g.scheibe_klar(w, a + .015, b - .015, u + .03, o - .03, 0, himmel(w), 'ShGlasK')
                for y in R[1:-1]:                           # der Riegel in Höhe der Konsolen ist doppelt
                    dick = abs(y - 7.91) < .01
                    g.box(w, a, b, y - (.13 if dick else .035), y + .035, -.12, .035, GOLD, faces='ftb', **N0)
                    if dick:
                        g.box(w, a, b, y - .055, y - .040, .035, .037, 'ShFuge', faces='f', **N0)
            for s in S:
                a, b = max(0, s - .035), min(w.L, s + .035)
                g.box(w, a, b, reihen[0], reihen[-1], -.12, .045, GOLD, faces='flr', **N0)
            for u, o in ((reihen[0], reihen[0] + .06), (reihen[-1] - .07, reihen[-1] + .02)):
                g.box(w, 0, w.L, u, o, -.12, .05, GOLD, faces='ftb', **N0)
        if ri < 0:
            g.rect(w, 0, w.L, TIEF, REIHEN[0], .04, WEISS, age=.55, ash=0)
            if not lmlib.GROB:
                liegend(g, w, 0, w.L, -.12, .09, REIHEN[0], KAPPE)
                g.box(w, 0, w.L, REIHEN[0] - .05, REIHEN[0], .04, .09, KAPPE, faces='fb', **N0)
        else:
            g.rect(w, 0, w.L, 6.3, 6.62, .04, WEISS, age=.4, ash=0)


def innen(g):
    """Badehalle: 50-m-Becken längs, südlich eine Tribüne über den Umkleiden"""
    if lmlib.FLACH:
        return
    x0, x1, y = W1, O0, 1.70
    for q in ((x0, x1, GN + .12, 3.6), (x0, x1, 25.4, 29.0), (x0, 5.0, 3.6, 25.4), (56.1, x1, 3.6, 25.4)):
        boden_(g, 'ShIBoden', *q, y, 3.0)
    becken(g, 5.55, 55.55, 4.15, 24.85, y, 8)
    w = Wand([(x1, 29.0), (x0, 29.0)])
    g.rect(w, 0, w.L, y, 3.30, 0, 'ShIFliese', **N0)
    if not lmlib.GROB:
        sitzreihen(g, x0 + .4, x1 - .4, 29.0, 3.0, 9, .85, .38, 'ShSitzB', 'x', 1)
        boden_(g, 'ShIBoden', x0, x1, 36.65, GS - .12, 6.42, 3.0)
        for x in ACHSEN[::2]:                               # Trennwand der Sprungbretter und Uhr entfallen, nur Pfeilervorlagen
            quader(g, 'ShIBeton', x - .2, x + .2, 28.75, 29.0, y, 3.3, weite=9.0)
    g.grp = 'main'


def strahler():
    if not LAMPEN:
        bau()
    return lampen_ort(LAMPEN, MITTE)


def bau():
    LAMPEN.clear()
    g = Geo()
    g.grp = 'main'
    giebel(g, O0, O1, True)
    giebel(g, W0, W1, False)
    ortgang(g, O0, O1, 1)
    ortgang(g, W0, W1, -1)
    dachhaut(g)
    randtraeger(g)
    konsolen(g)
    glas(g)
    innen(g)
    g.kol([(W0, -3.0), (O1, -3.0), (O1, 40.5), (W0, 40.5)], TIEF, 11.2)
    return an_ort(g, MITTE)
