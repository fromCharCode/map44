"""Albertinum, Seite zur Brühlschen Terrasse mit Mittelbau, dazu das Flachdach über dem Hof.

Beide Flügel tragen je sieben Bogenfenster unter einem Fries aus Bronzereliefs, an den Enden Giebelrisalite. Achsen und Höhen aus zwei entzerrten
Aufnahmen der Terrassenseite (Mittelbau, Südflügel), Vorsprünge nach LoD2.
"""
import numpy as np
from albertinumlib import *
from lipsiusbau import palmette

OY = .35
INFO = {"file": "albertinum_elbe.glb", "x": OX, "z": OZ, "y": OY, "yaw": 0.0, "teilhoehe": 12.0, "zelle": 24.0, "boden": 1.4,
        "notes": "Albertinum, Terrassenseite: Umriss LoD2, Gliederung aus entzerrten Fotos."}
w = Seite('O', 'N')
L = w.L
FL = .60                                                # Flucht der Flügel
G0, G1, GD = (8.6, 15.1), (92.4, 99.1), 1.65            # Giebelrisalite
M, MB0, MB1, MD, VD = 53.95, 44.3, 63.6, 5.45, 5.95     # Mittelbau, Flucht seines Mittelteils
E0, E1 = 4.0, 103.8
SUED = [17.8 + 4.0667 * i for i in range(7)]
NORD = [65.7 + 4.0667 * i for i in range(7)]
AUSSEN = (6.3, 101.4)
GIEBEL = (11.85, 95.75)
AUF = .30                                               # Alter der gereinigten Steine
_a = lambda s, d, y: (w.xz(s, d)[0] + OX, y, w.xz(s, d)[1] + OZ)
ANSICHTEN = {
    'mitte': (_a(64, 19, 9.5), _a(54.5, 0, 14.5), 62, (75, 42)), 'sued': (_a(24, 27, 4.2), _a(22, 0, 11.5), 56, (75, 42)), 'nord': (_a(80, 19, 10.5), _a(84, 0, 11.5), 60, (75, 42)),
    'fenster': (_a(19, 8.5, 9.5), _a(21, 0, 10.3), 66, (60, 42)), 'relief': (_a(24, 9.5, 16), _a(26, 0, 16.4), 66, (60, 42)), 'portal': (_a(57, 17, 5.4), _a(54, 0, 8.6), 60, (75, 42)),
    'oben': (_a(60, 20, 22), _a(54, 0, 23), 62, (75, 42)), 'giebel': (_a(7, 12, 19), _a(11.5, 0, 18.5), 66, (75, 42)), 'luft': ((1085, 72, -250), (1003, 14, -165), 50, (75, 45)),
    'winkel': (_a(76, 14, 6.0), _a(64, 0, 12), 66, (75, 42)), 'dach': ((940, 62, -95), (995, 24, -165), 48, (200, 45)), 'ecke': (_a(118, 16, 6.5), _a(103, 0, 11), 66, (75, 42)),
}


# ---------------------------------------------------------------- Unterbau
def kellerfenster(g, s, d, rng):
    """niedriges Gitterfenster unter einem Blendbogen mit Rundschild; d = Rustikaebene"""
    o = Op(s, 1.83, 3.0, 4.35)
    b = Op(s, 2.02, 2.80, 4.62, 'seg', .72, n=12)
    dt = d - .30
    # Blendnische, darin das eigentliche Fenster und das Bogenfeld
    g.sweep('Stone', b.contour(), [(0, d + .01), (0, dt)], w=w, plane='v', **k_(.55))
    t = np.linspace(b.a, b.b, 17)
    g.between(w, t, np.full(17, 4.35), b.hi(t), dt, 'Stone', **k_(.5))
    for x0, x1, y0, y1 in ((b.a, o.a, 2.8, 4.35), (o.b, b.b, 2.8, 4.35), (o.a, o.b, 2.8, 3.0)):
        g.rect(w, x0, x1, y0, y1, dt, 'Stone', **k_(.6))
    g.raum = 1
    g.fenster(w, o, .32, d=dt, frame=None, cols=2, rows=1, rahmen=.07, glas='GlasHaus', holz='Rahmen', **k_(.6))
    g.sweep('Stone', [(o.a - .06, 4.40), (o.b + .06, 4.40)], [(0, dt), (0, dt + .10), (-.10, dt + .10), (-.12, dt)], w=w, plane='v', caps=True, **k_(.6))
    r = .60
    c = [(s - r * math.cos(a), 4.46 + r * math.sin(a)) for a in np.linspace(.1, math.pi - .1, 13)]
    g.sweep('Stone', c, [(.09, dt), (.09, dt + .07), (0, dt + .09), (-.03, dt + .02)], w=w, plane='v', caps=True, **k_(.5))
    g.scheibe(w, s, 4.72, [(.20, dt), (.20, dt + .08), (.13, dt + .10), (0, dt + .06)], 12, **k_(.5))
    vor, g.grp = g.grp, 'nah'
    for i in range(9):
        x = o.a + o.w * (i + .5) / 9
        g.box(w, x - .013, x + .013, 3.0, 4.35, dt - .06, dt - .034, 'EisenHell', faces='flr', **N0)
    for y in (3.35, 4.0):
        g.box(w, o.a, o.b, y - .015, y + .015, dt - .034, dt - .02, 'EisenHell', faces='ftb', **N0)
    g.grp = vor
    sp = faecher(g, w, b, d, [.96, .94, .90, .72], .52, rng, halb=math.radians(64), aus=.10, mitte=lambda p: (stein4(g, w, p, d, .10, .4, rng, mat='Stone', ash=0, rand=.05), stein4(g, w, [(s + (x - s) * .55, y + (.12 if y < 5.8 else -.12)) for x, y in p], d + .10, .06, .35, rng, mat='Stone', ash=0, rand=.05)))
    return b, sp + [(b.a - .02, b.b + .02, 0, 4.7)]


def unterbau(g, s0, s1, d, rng, keller=(), y0=1.0, vor=0.0):
    """Rustikasockel bis zum Sohlbankgesims, unten läuft er glatt ins Gelände"""
    sp, O = [], []
    for s in keller:
        o, q = kellerfenster(g, s, d + .06, rng)
        O.append(o)
        sp += q
    rueckwand(g, w, s0, s1, y0 - .9, 6.40, d + .05, O, .86, vor=max(0, vor - .01))
    s0, s1 = ecken(w, s0, s1, d + .06)[:2]
    s0, s1 = s0 - vor, s1 + vor
    n = int((6.35 - y0) / .47)
    for i in range(n):
        y = 6.35 - .47 * (n - i)
        reihe(g, w, s0, s1, y, y + .47, d + .06, sp, 1.02, .5 * (i % 2), .075, .50, rng)


SOHL = [(.05, 6.30), (.10, 6.34), (.10, 6.46), (.16, 6.52), (.20, 6.66), (.20, 6.76), (.03, 6.86)]
FUSSBAND = [(.03, 6.84), (.10, 6.86), (.10, 7.10), (.05, 7.18), (0, 7.20)]
GURTN = [(0, 13.44), (.04, 13.46), (.05, 13.56), (.0, 13.60), (.0, 13.66), (.12, 13.70), (.20, 13.80), (.22, 13.90), (.22, 13.96), (.0, 14.04)]
SOCKBAND = [(0, 14.02), (.07, 14.04), (.07, 14.40), (.03, 14.46), (0, 14.48)]


# ---------------------------------------------------------------- Hauptgeschoss der Flügel
def bogenachse(g, s, d, rng):
    """großes Bogenfenster mit Pfeilerchen, Archivolte, Volutenschlussstein und geschmiedetem Gitter"""
    br, y0, yk = 2.08, 7.58, 10.98
    o = Op(s, br, y0, yk, 'arch', n=16)
    r = br / 2
    g.raum = 5
    g.fenster(w, o, .60, d=d, frame=None, cols=1, rows=1, rahmen=.10, glas='GlasHaus', holz='Rahmen', **k_(AUF))
    holzkreuz(g, w, o, d - .58, yk - .05, st=.09)
    c = [(s - r * math.cos(t), yk + r * math.sin(t)) for t in np.linspace(0, math.pi, 19)]
    a = .58
    g.sweep('Stone', c, [(a, d), (a, d + .13), (a * .86, d + .18), (a * .74, d + .14), (a * .70, d + .10), (a * .36, d + .10), (a * .30, d + .06), (.05, d + .06), (0, d)], w=w, plane='v', caps=True, **k_(AUF + .05))
    for q in (-1, 1):
        x0, x1 = sorted((s + q * r, s + q * (r + a - .06)))
        g.box(w, x0, x1, 7.2, yk - .32, d, d + .12, faces='flr', **k_(AUF))
        rahmenfeld(g, w, x0 + .10, x1 - .10, 7.75, yk - .48, d + .12, .02, .05, AUF)
        P = [w.xz(x0, d - .02), w.xz(x0, d + .12), w.xz(x1, d + .12), w.xz(x1, d - .02)]
        g.sweep('Stone', P, [(.05, 7.18), (.05, 7.46), (.02, 7.52), (0, 7.56)], **k_(AUF + .1))
        g.sweep('Stone', P, [(0, yk - .34), (.03, yk - .32), (.0, yk - .27), (.0, yk - .20), (.06, yk - .14), (.10, yk - .05), (.10, yk + .02), (-.1, yk + .03)], **k_(AUF + .12))
    g.box(w, s - r - .1, s + r + .1, 7.44, y0, d - .1, d + .20, faces='flrtb', c=.02, **k_(AUF + .2))
    # Schlussstein: Volutenkonsole mit Schuppen, trägt das Gurtgesims
    schlussstein(g, w, s, yk + r + .10, 13.44, .62, .44, .40, AUF + .06, d0=d)
    vor, g.grp = g.grp, 'nah'
    for q in (-1, 1):
        g.scheibe(w, s + q * .25, 13.22, [(.15, d + .34), (.15, d + .48), (.08, d + .51), (0, d + .52)], 9, **k_(AUF + .1))
    g.grp = vor
    rautengitter(g, w, o, d - .14, .215, 1.25, y1=yk)
    rankengitter(g, w, o, d - .14)
    g.box(w, s - r, s + r, yk - .08, yk, d - .17, d - .11, 'RostEisen', faces='ftb', **N0)
    for x in (-r + .03, -.10, .10, r - .03):
        g.box(w, s + x - .018, s + x + .018, y0, yk - .06, d - .16, d - .12, 'RostEisen', faces='flr', **N0)
    vor, g.grp = g.grp, 'nah'
    g.scheibe(w, s, 9.35, [(.15, d - .12), (.15, d - .08), (.10, d - .05), (0, d - .04)], 10, 'RostEisen', **N0)
    g.grp = vor
    return o


def bruchbloecke(g, a, b, d, rng, kanten=False):
    """Zierquader zwischen zwei Archivolten (oder zwischen Archivolte und Mauerkante)"""
    m = (a + b) / 2
    for i, y in enumerate((7.57, 8.60, 9.66, 10.73)):
        quader_(g, w, a + .04, b - .04, y - .19 + (.04 if i == 0 else 0), y + .19, d, .085, .56, rng)
    quader_(g, w, a - .06, b + .06, 11.60, 11.98, d, .085, .56, rng)


def schraegsteine(g, s, d, rng, seiten=(-1, 1)):
    """schräg gestellte Bossen über der Archivolte, dazwischen liegt ein waagerechter Stein"""
    for q in seiten:
        for e0, e1 in ((math.radians(33), math.radians(46)),):
            P = lambda e, r: (s + q * math.sin(e) * r, 10.98 + math.cos(e) * r)
            p = [P(e0, 1.72), P(e0, 2.42), P(e1, 2.62), P(e1, 1.76)]
            if q < 0:
                p = p[::-1]
            stein4(g, w, p if q > 0 else [p[0], p[1], p[2], p[3]], d, .09, .56, rng)


def hauptwand(g, s0, s1, achsen, d, rng, kanten=(True, True)):
    """Mauer der Fensterzone zwischen Sohlbankgesims und Gurt"""
    O = [bogenachse(g, s, d, rng) for s in achsen]
    lochwand(g, w, s0, s1, 6.80, 13.48, O, d=d, mat='Stone', age=AUF, ash=1)
    R = 1.68
    x = [s0] + [q for s in achsen for q in (s - R, s + R)] + [s1]
    for i, (a, b) in enumerate(zip(x[::2], x[1::2])):
        rand = i == 0 or i == len(achsen)
        if b - a < .30:
            continue
        if rand:
            for j, y in enumerate((7.60, 8.60, 9.66, 10.73, 11.79)):
                reihe(g, w, a, b, y - .19, y + .19, d, (), 1.5, .3 * (j % 2), .085, .56, rng)
        else:
            bruchbloecke(g, a, b, d, rng)
            m = (a + b) / 2
            stein4(g, w, [(m - .42, 12.86), (m - .42, 13.14), (m + .42, 13.14), (m + .42, 12.86)], d, .10, .72, rng)
    for s in achsen:
        schraegsteine(g, s, d, rng, [q for q in (-1, 1) if s0 + 1.9 < s + q * 1.9 + .001 * q < s1 + .1 or abs(s + q * 1.9 - s0) < .4])
    # Scheibenband unter dem Gurt
    vor, g.grp = g.grp, 'nah'
    for a, b in zip([s0] + list(achsen), list(achsen) + [s1]):
        a, b = a + (.42 if a > s0 else .2), b - (.42 if b < s1 else .2)
        n = int((b - a) / .62)
        for i in range(n):
            g.scheibe(w, a + (b - a) * (i + .5) / n, 13.29, [(.10, d), (.10, d + .05), (.06, d + .06), (.04, d + .02), (0, d + .05)], 10, **k_(AUF + .1))
    g.grp = vor


# ---------------------------------------------------------------- Friesgeschoss
def feldrahmen(g, a, b, y0, y1, d):
    g.sweep('Stone', [(a, y0), (a, y1), (b, y1), (b, y0)], [(.16, d), (.16, d + .05), (.10, d + .08), (.05, d + .08), (.02, d + .04), (0, d - .04)], w=w, plane='v', closed=True, **k_(AUF + .08))


def medaillon(g, s, d, i):
    """Nische mit Büste im Lorbeerkranz"""
    y = 15.75
    feldrahmen(g, s - 1.05, s + 1.05, 14.72, 16.76, d)
    g.scheibe(w, s, y, [(.76, d + .004), (.70, d - .02), (.60, d - .02), (.55, d + .0), (.0, d + .0)], 24, **k_(.6))
    x, z = w.xz(s, d + .03)
    g.fig('al_lorbeer', x, y, z, w.yaw(s), 1.72)
    x, z = w.xz(s, d + .10)
    g.fig('bueste', x, y - .72, z, w.yaw(s) + (.35, -.4, .15, -.2)[i % 4], 1.22)
    g.box(w, s - .18, s + .18, y - .98, y - .62, d, d + .24, faces='flrtb', c=.03, **k_(AUF + .1))


def lisenen(g, s, d, breit=1.42):
    """Pilasterbündel zwischen den Friesfeldern: Mittelpfeiler vor zwei Rücklagen"""
    for b, p in ((breit, .06), (breit * .50, .13)):
        wandpilaster(g, w, s, b, p, 14.46, 17.06, d, AUF + .03, hb=.20, hc=.26, fuell=False)
    rahmenfeld(g, w, s - breit * .25 + .10, s + breit * .25 - .10, 14.82, 16.66, d + .13, .02, .05, AUF)
    for q in (-1, 1):
        rahmenfeld(g, w, *sorted((s + q * (breit * .25 + .06), s + q * (breit / 2 - .05))), 14.82, 16.66, d + .06, .015, .04, AUF)
    # Rosette im Fries darüber
    x, z = w.xz(s, d + .02)
    g.leaf((x, 17.68, z), tuple(np.r_[w.at(np.array([s]))[1][0][0], 0, w.at(np.array([s]))[1][0][1]]), (0, 1, 0), .30, .42, .10, 'Stone', nu=3, nv=4, **k_(AUF + .15))


def friesflügel(g, ax, d, folge, spiegel):
    """Medaillon, Langrelief über zwei Achsen, Kleinrelief, Langrelief, Medaillon"""
    m = lambda i, j: (ax[i] + ax[j]) / 2
    medaillon(g, ax[0], d, 0 + 2 * spiegel)
    medaillon(g, ax[6], d, 1 + 2 * spiegel)
    for s, n in ((m(1, 2), folge[0]), (ax[3], folge[1]), (m(4, 5), folge[2])):
        b = 6.1 if n[0] == 'l' else 2.0
        feldrahmen(g, s - b / 2 - .02, s + b / 2 + .02, 14.76, 16.73, d)
        relief(g, w, s, 14.78, n, d + .008, spiegel=spiegel)
    for i in (0, 2, 3, 5):
        lisenen(g, m(i, i + 1) + (-.0 if i in (0, 3) else 0), d)


# ---------------------------------------------------------------- Attika
def attika(g, s0, s1, d, pfosten, ringe=True):
    """niedrige Brüstung über dem Hauptgesims mit Ringen, auf den Pfosten Palmetten"""
    v = d - .10
    g.sweep('Stone', [w.xz(s0, v), w.xz(s1, v)], [(.06, 19.08), (.06, 19.26), (0, 19.32), (0, 19.92), (.05, 19.96), (.10, 20.04), (.10, 20.14), (-.45, 20.18), (-.45, 19.0)], caps=True, **k_(.55))
    P = [s0] + [p for p in pfosten if s0 < p < s1] + [s1]
    for a, b in zip(P, P[1:]):
        a, b = a + .5, b - .5
        n = max(1, int(round((b - a) / 2.6)))
        for i in range(n):
            u, o = a + (b - a) * i / n + .08, a + (b - a) * (i + 1) / n - .08
            m = (u + o) / 2
            for x0, x1 in ((u, m - .30), (m + .30, o)):
                if x1 - x0 > .3:
                    rahmenfeld(g, w, x0, x1, 19.40, 19.84, v, .02, .05, .5)
            g.scheibe(w, m, 19.62, [(.24, v), (.24, v + .05), (.18, v + .07), (.13, v + .03), (.13, v - .05), (0, v - .05)], 16, **k_(.5))
    for p in pfosten:
        if s0 < p < s1:
            g.box(w, p - .36, p + .36, 19.1, 20.26, d - .62, d + .04, faces='flrt', c=.02, **k_(.55))
            palmette(g, w, p, d - .28, 20.26, .84, 1.02, .85)


# ---------------------------------------------------------------- Giebelrisalite
def giebelrisalit(g, s0, s1, m, rng, keller, y0):
    d, fd = GD, FL
    sei = wangen_risalit(w, s0, s1, d, fd)
    zug = [w.xz(s0, fd), w.xz(s0, d), w.xz(s1, d), w.xz(s1, fd)]
    unterbau(g, s0, s1, d, rng, keller, y0, vor=.06)
    n = int((6.35 - y0) / .47)
    wange(g, sei, 6.35 - .47 * n, 6.35, .05, .06, .47, 1.2, .075, .5, rng, False)
    for u in sei:
        g.rect(u, 0, u.L, y0 - .9, 19.2, 0, age=AUF, ash=1)
        for y in (7.60, 8.60, 9.66, 10.73, 11.79):
            reihe(g, u, 0, u.L, y - .19, y + .19, 0, (), 1.6, 0, .085, .56, rng)
    hauptwand(g, s0, s1, [m], d, rng)
    for p in (SOHL, FUSSBAND, GURTN, SOCKBAND):
        g.sweep('Stone', zug, p, **k_(AUF + .15))
    g.rect(w, s0, s1, 14.0, 17.3, d, age=AUF, ash=1)
    lisenen(g, s0 + .95, d, 1.5)
    lisenen(g, s1 - .95, d, 1.5)
    feldrahmen(g, m - 1.35, m + 1.35, 14.80, 16.66, d)
    g.rect(w, m - 1.35, m + 1.35, 14.80, 16.66, d - .03, age=AUF + .05, ash=0)
    # Attikablock mit Füllung, Giebel, Palmetten
    v, h = d - .12, d - 2.3
    a, b = s0 + .25, s1 - .25
    g.box(w, a, b, 19.05, 20.50, h, v, faces='flr', **k_(.42))
    P = [w.xz(a, h), w.xz(a, v), w.xz(b, v), w.xz(b, h)]
    g.sweep('Stone', P, [(.08, 19.05), (.08, 19.26), (0, 19.34)], **k_(.5))
    g.sweep('Stone', P, [(0, 20.26), (.05, 20.30), (.07, 20.44), (.24, 20.50), (.30, 20.62), (.30, 20.70), (-.3, 20.74)], **k_(.55))
    rahmenfeld(g, w, m - 1.95, m + 1.95, 19.48, 20.14, v, .04, .09, .4)
    for q in (-1, 1):
        rahmenfeld(g, w, *sorted((m + q * 2.12, m + q * (b - m - .12))), 19.48, 20.14, v, .03, .07, .4)
    hw, ri = (b - a) / 2 + .02, 1.62
    haube(g, w, m, 20.68, 2 * hw - .6, 'drei', ri, .28, v + .24, **k_(.5))
    giebelfeld(g, w, m, 20.70, 2 * hw - .9, ri * .90, v - .02, .35)
    # Satteldach hinter dem Giebel
    P = lambda s, dd, y: (w.xz(s, dd)[0], y, w.xz(s, dd)[1])
    e = -4.2
    for q in (-1, 1):
        A, B = P(m + q * (hw - .32), v, 20.74), P(m, v, 20.68 + ri + .22)
        C, D = P(m, e, 20.68 + ri + .22), P(m + q * (hw - .32), e, 20.74)
        g.dach('ZinkDach', [A, B, C, D] if q < 0 else [B, A, D, C], **k_(.4))
    g.poly('Stone', [P(m + x, v - .01, y) for x, y in ((-hw + .32, 20.6), (-hw + .32, 20.72), (0, 20.66 + ri + .22), (hw - .32, 20.72), (hw - .32, 20.6))], n=(w.n[0][0], 0, w.n[0][1]), **k_(.45))
    u = Wand([w.xz(b, h), w.xz(a, h)])
    palmette(g, w, m, v - .06, 20.68 + ri + .20, 1.05, 1.30, .92)
    for q in (-1, 1):
        palmette(g, w, m + q * (hw - .45), v - .06, 20.98, .85, .95, .92)
        x = [(m + q * (hw - 1.05), 21.45), (m + q * (hw - 1.5), 21.90), (m + q * (hw - 2.1), 21.98), (m + q * .75, 22.62)]
        akanthus_(g, w, x, .05, .04, .22, v - .06, alt=.9)


# ---------------------------------------------------------------- Mittelbau
def seitenfenster(g, s, d, rng):
    """vergittertes Fenster im Unterbau des Mittelbaus mit Pilastern und Dreiecksgiebel"""
    o = Op(s, 1.50, 5.55, 8.25)
    g.raum = 1
    g.fenster(w, o, .42, d=d, frame=[(.20, 0), (.20, .08), (.14, .10), (.04, .06), (0, .06)], cols=1, rows=1, rahmen=.08, glas='GlasHaus', holz='Rahmen', **k_(AUF + .05))
    holzkreuz(g, w, o, d - .40, 7.35)
    rautengitter(g, w, o, d - .10, .20)
    g.box(w, s - 1.38, s + 1.38, 5.22, 5.50, d, d + .26, faces='flrtb', c=.02, **k_(.5))
    for q in (-1, 1):
        x = s + q * 1.16
        g.box(w, x - .20, x + .20, 5.50, 6.90, d, d + .20, faces='flrt', c=.02, **k_(.4))
        g.box(w, x - .15, x + .15, 6.90, 8.32, d, d + .14, faces='flr', **k_(AUF))
        g.capital(w, x, 8.30, .46, .30, .14, age=AUF + .1, ash=0)
    P = [w.xz(s - 1.36, d), w.xz(s - 1.36, d + .18), w.xz(s + 1.36, d + .18), w.xz(s + 1.36, d)]
    g.sweep('Stone', P, [(0, 8.74), (.02, 8.76), (.02, 8.98), (.08, 9.02), (.20, 9.06), (.24, 9.16), (-.2, 9.18)], **k_(.5))
    haube(g, w, s, 9.12, 3.10, 'drei', .82, .20, d + .34, **k_(.55))
    giebelfeld(g, w, s, 9.14, 2.6, .74, d + .12, .4)
    return o


def portal(g, d, rng):
    """Terrassenportal: Säulen auf Podesten, gerades Gebälk mit Inschrift, tiefe Bogennische mit Holztür"""
    s = M
    r, yk = 1.30, 8.55
    o = Op(s, 2 * r, 4.62, yk, 'arch', n=18)
    dt = d - .85
    g.sweep('Stone', o.contour(), [(0, d + .05), (0, dt)], w=w, plane='v', **k_(.4))
    c = [(s - r * math.cos(t), yk + r * math.sin(t)) for t in np.linspace(0, math.pi, 19)]
    g.sweep('Stone', c, [(.42, d), (.42, d + .14), (.34, d + .18), (.26, d + .12), (.10, d + .10), (.06, d + .06), (0, d + .05)], w=w, plane='v', caps=True, **k_(AUF + .05))
    for q in (-1, 1):
        a, b = sorted((s + q * r, s + q * (r + .40)))
        g.box(w, a, b, 3.0, yk - .26, d, d + .12, faces='flr', **k_(AUF + .05))
        rahmenfeld(g, w, a + .07, b - .07, 6.1, yk - .45, d + .12, .02, .05, AUF)
        g.sweep('Stone', [w.xz(a, d), w.xz(a, d + .12), w.xz(b, d + .12), w.xz(b, d)], [(0, yk - .28), (.03, yk - .25), (.0, yk - .20), (.06, yk - .10), (.09, yk), (-.1, yk + .02)], **k_(.45))
    # Tür: zwei Flügel, Kämpfer, Radfenster
    g.raum = 5
    t = np.linspace(s - r, s + r, 25)
    bo = Op(s, 2 * r, yk, yk, 'arch', n=18)
    g.between(w, t, np.full(25, yk - .1), bo.hi(t), dt + .02, 'GlasHaus', **N0)
    g.sweep('TuerHolz', bo.contour(), [(0, .10), (-.11, .10), (-.11, 0)], w=w, plane='v', base=dt, **N0)
    for a in (45, 90, 135):
        e = math.radians(a)
        band_(g, w, [(s + .40 * math.cos(e), yk + .40 * math.sin(e)), (s + 1.22 * math.cos(e), yk + 1.22 * math.sin(e))], dt + .07, .06, 'TuerHolz')
    band_(g, w, [(s - .42 * math.cos(a), yk + .42 * math.sin(a)) for a in np.linspace(0, math.pi, 13)], dt + .07, .06, 'TuerHolz')
    g.box(w, s - r, s + r, yk - .30, yk + .04, dt, dt + .20, 'TuerHolz', faces='ftb', **N0)
    for q in (-1, 1):
        a, b = sorted((s + q * .02, s + q * r))
        g.rect(w, a, b, 4.62, yk - .3, dt + .03, 'TuerHolz', **N0)
        for ya, yo in ((4.80, 5.55), (5.72, 7.0), (7.16, 8.10)):
            g.sweep('TuerHolz', [(a + .13, ya), (a + .13, yo), (b - .13, yo), (b - .13, ya)], [(0, dt + .03), (0, dt + .08), (-.05, dt + .09), (-.10, dt + .04), (-.17, dt + .07)], w=w, plane='v', closed=True, **N0)
    g.box(w, s - .08, s + .08, 4.62, yk - .3, dt, dt + .12, 'TuerHolz', faces='flr', **N0)
    schlussstein(g, w, s, yk + r - .05, 10.35, .44, .30, .26, .4, d0=d)
    # Säulen
    v = d + .62
    for q in (-1, 1):
        x = s + q * 2.16
        g.box(w, x - .46, x + .46, 2.6, 5.72, d - .02, v + .46, faces='flrt', c=.02, **k_(.5))
        g.sweep('Stone', [w.xz(x - .46, d), w.xz(x - .46, v + .46), w.xz(x + .46, v + .46), w.xz(x + .46, d)], [(0, 5.66), (.06, 5.70), (.07, 5.82), (-.3, 5.88)], **k_(.55))
        rahmenfeld(g, w, x - .32, x + .32, 4.75, 5.52, v + .46, .03, .07, .45)
        g.column((x, v), .315, 5.84, 10.35, w=w, hc=.72, segs=20, age=AUF + .05, ash=0)
        g.box(w, x - .30, x + .30, 5.84, 10.35, d, d + .08, faces='flr', **k_(AUF))
    # geschlossene Brüstung unter der Tür
    g.box(w, s - 1.72, s + 1.72, 2.6, 4.62, d - .9, d + .30, faces='ft', **k_(.35))
    e = 2.62
    P = [w.xz(s - e, d), w.xz(s - e, v + .34), w.xz(s + e, v + .34), w.xz(s + e, d)]
    g.poly('Stone', [(p[0], 10.35, p[1]) for p in P], n=(0, -1, 0), **k_(.5))
    g.sweep('Stone', P, [(0, 10.35), (0, 10.52), (.03, 10.54), (.03, 10.72), (.07, 10.78), (.0, 10.82), (.0, 11.26), (.06, 11.30), (.10, 11.44), (.34, 11.48), (.36, 11.66), (.44, 11.78), (.44, 11.84), (-.5, 11.96)], **k_(.42))
    g.poly('Zink', [(p[0], 11.96, p[1]) for p in [w.xz(s - e, d), w.xz(s - e, v), w.xz(s + e, v), w.xz(s + e, d)]], n=(0, 1, 0), **N0)
    perlen(g, w, (s - e, 11.37), (s + e, 11.37), v + .42, .16, .06, .5, .09)
    schrift(g, w, s, 10.90, .27, 'SKULPTURENSAMMLUNG', v + .345, 'Gold', dick=.15, spat=.26)
    return o


def mittelbau(g, rng):
    d, fd = MD, FL
    s0, s1 = MB0, MB1
    sei = wangen_risalit(w, s0, s1, d, fd)
    zug = [w.xz(s0, fd), w.xz(s0, d), w.xz(s1, d), w.xz(s1, fd)]
    AX = [M - 6.5, M, M + 6.5]
    # Unterbau
    F = [seitenfenster(g, s, d, rng) for s in (AX[0], AX[2])]
    p = portal(g, d, rng)
    lochwand(g, w, s0, s1, 2.0, 11.60, F + [p], d=d, mat='Stone', age=AUF, ash=1)
    sp = [(M - 6.5 - 1.45, M - 6.5 + 1.45, 0, 10.05), (M + 6.5 - 1.45, M + 6.5 + 1.45, 0, 10.05), (M - 2.75, M + 2.75, 0, 12.1)]
    for u, a0, sperr in [(w, None, sp)] + [(q, 0, ()) for q in sei]:
        x0, x1, dd = (s0, s1, d) if a0 is None else (0, u.L, 0)
        if a0 is not None:
            g.rect(u, 0, u.L, 2.0, 25.0, 0, age=AUF + .08, ash=1)
        # die beiden unteren Schichten stehen 20 cm vor: eigene Rückwand, an der Kante um dieselbe Tiefe verlängert
        li, re = (.2, .2) if a0 is None else ((0, .2) if u is sei[0] else (.2, 0))
        for a, b in ([(x0 - li * .95, M - 2.75), (M + 2.75, x1 + re * .95)] if a0 is None else [(x0 - li * .95, x1 + re * .95)]):
            g.box(u, a, b, 2.86, 5.06, dd, dd + .19, faces='flrtb' if a0 is None else 'ftb', **k_(.9))
        x0, x1 = x0 - li, x1 + re
        reihe(g, u, x0, x1, 2.9, 3.95, dd + .20, [(M - 2.75, M + 2.75, 0, 20)] if a0 is None else (), 1.7, .2, .03, .55, rng)
        reihe(g, u, x0, x1, 3.95, 5.0, dd + .20, [(M - 2.75, M + 2.75, 0, 20)] if a0 is None else (), 1.7, .7, .03, .5, rng)
        x0, x1 = x0 + li, x1 - re
        for i in range(3):
            reihe(g, u, x0, x1, 5.18 + .47 * i, 5.18 + .47 * (i + 1), dd, sperr, 1.15, .5 * (i % 2), .085, .52, rng)
        for i, (a, b) in enumerate([(7.2, 7.6), (8.26, 8.65), (9.35, 9.70), (10.38, 10.76)]):
            reihe(g, u, x0, x1, a, b, dd, sperr, 1.15, .5 * (i % 2), .085, .56, rng)
    # umlaufende Gesimse, am Portal unterbrochen
    X = [M - 6.5 - 1.40, M - 6.5 + 1.40, M - 2.70], [M + 2.70, M + 6.5 - 1.40, M + 6.5 + 1.40]
    for z in ([zug[0], zug[1], w.xz(X[0][0], d)], [w.xz(X[0][1], d), w.xz(X[0][2], d)], [w.xz(X[1][0], d), w.xz(X[1][1], d)], [w.xz(X[1][2], d), zug[2], zug[3]]):
        g.sweep('Stone', z, [(0, 6.58), (.08, 6.60), (.12, 6.70), (.12, 6.80), (0, 6.88)], caps=True, **k_(.5))
    for z in ([zug[0], zug[1], w.xz(M - 2.70, d)], [w.xz(M + 2.70, d), zug[2], zug[3]]):
        g.sweep('Stone', z, [(.24, 4.98), (.26, 5.02), (.26, 5.12), (.0, 5.22)], caps=True, **k_(.55))
    g.sweep('Stone', zug, [(0, 11.48), (.05, 11.50), (.07, 11.62), (.20, 11.68), (.24, 11.80), (.24, 11.88), (0, 11.98)], **k_(.5))
    # Brüstungszone mit Löwenreliefs, Mittelteil vorgezogen
    KR = lambda a: [(s0, fd), (s0, d), (M - a, d), (M - a, VD), (M + a, VD), (M + a, d), (s1, d), (s1, fd)]
    Z = [w.xz(*q) for q in KR(4.5)]
    g.rect(w, s0, s1, 11.5, 14.45, d, age=AUF, ash=1)
    g.box(w, M - 4.5, M + 4.5, 11.96, 14.36, d, VD, faces='flrtb', **k_(AUF))
    g.sweep('Stone', Z, [(0, 11.96), (.09, 11.98), (.09, 12.16), (.03, 12.22), (0, 12.24)], **k_(.45))
    g.sweep('Stone', Z, [(0, 13.72), (.05, 13.76), (.07, 13.86), (.16, 13.90), (.18, 14.02), (.18, 14.08), (0, 14.16)], **k_(.45))
    for s in (AX[0], AX[2]):
        feldrahmen(g, s - 1.30, s + 1.30, 12.52, 13.50, d)
        ranke(g, w, s - 1.05, s - .34, 12.66, 13.36, d + .01, .5)
        ranke(g, w, s + .34, s + 1.05, 12.66, 13.36, d + .01, .5)
        x, z = w.xz(s, d + .02)
        g.fig('loewe', x, 12.68, z, w.yaw(s), .66)
    for a, b in ((M - 4.35, M - 2.25), (M - 1.95, M + 1.95), (M + 2.25, M + 4.35)):
        rahmenfeld(g, w, a, b, 12.46, 13.54, VD, .04, .09, .4)
    for q in (-1, 1):
        for a, b in ((8.35, 9.5), (4.65, 4.95)):
            rahmenfeld(g, w, *sorted((M + q * a, M + q * b)), 12.46, 13.54, d, .03, .06, .4)
    # Hauptgeschoss: drei Bogenfenster, Säulenpaare
    O = []
    for s in AX:
        O.append(bogenfenster(g, w, s, d, AUF + .03, 2.50, 14.22, 17.75, .56, True, True, .60))
        zwickel(g, w, s, d, 1.25 + .56, 17.77, 2.05, 20.0, .42)
    lochwand(g, w, s0, s1, 14.1, 20.06, O, d=d, mat='Stone', age=AUF, ash=1)
    for q in (-1, 1):
        for u in (2.72, 3.86):
            s = M + q * u
            g.box(w, s - .45, s + .45, 14.12, 14.46, d, VD + .50, faces='flrt', c=.02, **k_(.45))
            g.column((s, d + .52), .345, 14.46, 20.04, w=w, hc=.88, segs=20, age=AUF + .05, ash=0)
        a, b = sorted((M + q * 2.36, M + q * 4.22))
        g.box(w, a, b, 14.46, 20.04, d, d + .10, faces='flr', **k_(AUF))
        s = M + q * 9.10
        g.box(w, s - .50, s + .50, 14.12, 14.50, d, d + .20, faces='flrt', c=.02, **k_(.45))
        g.box(w, s - .42, s + .42, 14.50, 19.30, d, d + .14, faces='flr', **k_(AUF))
        g.capital(w, s, 19.24, .80, .84, .14, age=AUF + .1, ash=0)
        rahmenfeld(g, w, s - .28, s + .28, 14.85, 18.95, d + .14, .025, .06, AUF)
    for u in sei:
        # dunkle Quader auf den Seitenwänden, wie sie heute zu sehen sind
        for i in range(9):
            y = 14.55 + .60 * i
            for x in (.35 + .55 * (i % 3), 2.4 + .5 * ((i * 2) % 3)):
                g.box(u, x, x + .95, y, y + .585, 0, .006, faces='f', **k_(.80))
    # Gebälk, über den Säulenpaaren verkröpft
    q0, q1 = 2.24, 4.34
    G = [(s0, fd), (s0, d), (M - q1, d), (M - q1, VD + .42), (M - q0, VD + .42), (M - q0, VD - .10), (M + q0, VD - .10), (M + q0, VD + .42), (M + q1, VD + .42), (M + q1, d), (s1, d), (s1, fd)]
    U = [(M - q1, d), (M - q1, VD + .42), (M - q0, VD + .42), (M - q0, d)]
    for ua, un in ((-q1, -q0), (q0, q1)):
        g.poly('Stone', [(w.xz(*q)[0], 20.02, w.xz(*q)[1]) for q in ((M + ua, d), (M + ua, VD + .42), (M + un, VD + .42), (M + un, d))], n=(0, -1, 0), **k_(.45))
    g.poly('Stone', [(w.xz(*q)[0], 20.02, w.xz(*q)[1]) for q in ((M - q0, d), (M - q0, VD - .10), (M + q0, VD - .10), (M + q0, d))], n=(0, -1, 0), **k_(.45))
    gebaelk(g, [w.xz(*q) for q in G], .45, .40)
    aufsatz(g, d, sei)


def aufsatz(g, d, sei):
    """Attika des Mittelbaus mit Palmetten, Mittelädikula mit Inschrift, Giebel und Geniengruppe"""
    v, h = d - .16, d - 1.0
    s0, s1 = MB0 + .12, MB1 - .12
    e = 4.10
    # Brüstungen vorn und auf den Seiten
    for a, b in ((s0, M - e), (M + e, s1)):
        attikawand(g, w, a, b, 22.35, 24.98, h, v, .62)
        rahmenfeld(g, w, a + 1.0, b - .45, 22.90, 24.28, v, .05, .11, .55)
    for q in (-1, 1):
        s = (s0 if q < 0 else s1) - q * .48
        schacht(g, w, s - .52, s + .52, 22.35, 25.02, h, v + .10, **k_(.7))
        rahmenfeld(g, w, s - .34, s + .34, 22.90, 24.28, v + .10, .03, .07, .6)
        for u in (-.26, .26):
            palmette(g, w, s + u, v - .18, 25.0, .55, .95, .92)
    for u in sei:
        a, b = (.62, u.L - 1.0) if u is sei[0] else (1.0, u.L - .62)
        schacht(g, u, 0, u.L - .1 if u is sei[0] else u.L, 22.35, 24.98, -.95, -.16, **k_(.7))
        g.sweep('Stone', [u.xz(0, -.16), u.xz(u.L, -.16)], [(0, 24.74), (.05, 24.78), (.12, 24.82), (.12, 24.96), (-.79, 25.01), (-.85, 24.96), (-.85, 24.74)], **k_(.8))
        rahmenfeld(g, u, a, b, 22.90, 24.28, -.16, .05, .11, .6)
        for x in ((.5, 1.0) if u is sei[0] else (u.L - 1.0, u.L - .5)):
            palmette(g, u, x, -.36, 25.0, .55, .95, .92)
    # Ädikula
    vd, hd = VD + .18, d - 1.6
    g.box(w, M - e, M + e, 22.35, 26.40, hd, vd, faces='flr', **k_(AUF + .1))
    u = Wand([w.xz(M + e, hd), w.xz(M - e, hd)])
    g.rect(u, 0, u.L, 22.35, 27.2, 0, **k_(.5))
    P = [w.xz(M - e, hd), w.xz(M - e, vd), w.xz(M + e, vd), w.xz(M + e, hd)]
    g.sweep('Stone', P, [(.10, 22.35), (.10, 22.62), (.03, 22.70), (0, 22.72)], **k_(.45))
    for q in (-1, 1):
        for x, b in ((3.35, 1.30),):
            wandpilaster(g, w, M + q * x, b, .16, 22.72, 25.55, vd, AUF + .08, hb=.24, hc=.34)
    rahmenfeld(g, w, M - 2.15, M + 2.15, 23.02, 25.02, vd, .06, .13, .4)
    schrift(g, w, M, 24.18, .42, 'ALBERTINUM', vd + .01, 'Gold', dick=.14, spat=.24)
    schrift(g, w, M, 23.44, .32, '1559  1889', vd + .01, 'Gold', dick=.14, spat=.24)
    PG = [w.xz(M - e, hd), w.xz(M - e, vd + .16), w.xz(M + e, vd + .16), w.xz(M + e, hd)]
    g.sweep('Stone', PG, [(0, 25.52), (.04, 25.54), (.04, 25.76), (.09, 25.80), (0, 25.86), (0, 26.20), (.05, 26.24), (.12, 26.40), (.12, 26.62), (.56, 26.64), (.58, 26.84), (.68, 27.00), (.72, 27.06), (.72, 27.14), (-.6, 27.24)], caps=True, **k_(.48))
    perlen(g, w, (M - e, 26.30), (M + e, 26.30), vd + .24, .20, .075, .45, .09)
    for a, b in zip(PG, PG[1:]):
        t = Wand([a, b])
        modillons(g, [t.xz(0, 0), t.xz(t.L, 0)], 26.40, 26.63, .12, .50, .60, .18, .48, .1)
    # Giebel als Körper bis hinter die Ädikula
    hw, ri = e + .62, 2.05
    haube(g, w, M, 27.12, 2 * hw - .5, 'drei', ri, .34, vd + .62, **k_(.5))
    giebelfeld(g, w, M, 27.14, 2 * hw - .9, ri * .90, vd + .12, .4)
    Q = lambda s, dd, y: (w.xz(s, dd)[0], y, w.xz(s, dd)[1])
    for q in (-1, 1):
        n = 3
        for i in range(n):
            x0, x1 = hw * (1 - i / n), hw * (1 - (i + 1) / n)
            f = lambda x: 27.18 + (ri + .30) * (1 - x / hw)
            A = [Q(M + q * x0, vd + .3, f(x0)), Q(M + q * x1, vd + .3, f(x1)), Q(M + q * x1, hd - .5, f(x1)), Q(M + q * x0, hd - .5, f(x0))]
            g.dach('ZinkDach', A if q < 0 else [A[1], A[0], A[3], A[2]], **k_(.4))
    g.poly('Stone', [Q(M + x, vd + .28, y) for x, y in ((-hw, 27.1), (-hw, 27.16), (0, 27.16 + ri + .30), (hw, 27.16), (hw, 27.1))], n=(w.n[0][0], 0, w.n[0][1]), **k_(.5))      # Stirn unter der Dachkante
    T = np.array([Q(M + hw, hd - .5, 27.18), Q(M - hw, hd - .5, 27.18), Q(M, hd - .5, 27.18 + ri + .30)])
    nn = np.array(Q(0, -1, 0)) - np.array(Q(0, 0, 0))
    g.poly('Stone', [tuple(q) for q in T], n=tuple(nn), **k_(.6))
    dm = vd - 1.40
    g.box(w, M - 1.68, M + 1.68, 27.6, 29.45, dm - 1.15, dm + 1.15, faces='flrt', c=.03, **k_(.75))
    gruppe(g, w, M, dm, 29.46, 'elbe', 1.12)
    # Zinkwalmdach zwischen Mittelbau und Hauptdach
    y0, y1 = 24.6, 26.55
    e0, e1 = h, -6.4
    a, b = s0 + .75, s1 - .75
    m0, m1 = a + 4.2, b - 4.2
    A, B, C, D = Q(a, e0, y0), Q(b, e0, y0), Q(b, e1, y0), Q(a, e1, y0)
    F1, F2, K1, K2 = Q(m0, e0 - 4.2, y1), Q(m1, e0 - 4.2, y1), Q(m0, e1, y1), Q(m1, e1, y1)
    g.dach('ZinkDach', [A, B, F2, F1], **k_(.4))
    g.dach('ZinkDach', [D, A, F1, K1], **k_(.4))
    g.dach('ZinkDach', [B, C, K2, F2], **k_(.4))
    g.dach('ZinkDach', [F1, F2, K2, K1], **k_(.4))
    for s, q in ((a, -1), (b, 1)):
        u = Wand([w.xz(s, e1), w.xz(s, fd_())]) if q < 0 else Wand([w.xz(s, fd_()), w.xz(s, e1)])
        g.rect(u, 0, u.L, 19.6, y0 + .02, 0, 'ZinkDach', **k_(.4))


def fd_():
    return FL - .2


# ---------------------------------------------------------------- Dach
def dach(g):
    """Schräge zur Terrasse: unten Blechstreifen mit Oberlichtern, darüber Ziegel; dahinter das flache Hofdach"""
    f = lambda d: DACH0[1] + (DACH1[1] - DACH0[1]) * (d - DACH0[0]) / (DACH1[0] - DACH0[0])
    m = (-BRUCH, f(-BRUCH))
    dachflaeche(g, 'O', 'N', von=m, bis=DACH1)
    P = lambda s, d, y: (w.xz(s, d)[0], y, w.xz(s, d)[1])
    # unterer Streifen: an beiden Enden Ziegel bis zum Grat, dazwischen Blech
    g0, g1, h0, h1 = (np.array(gratpunkt(e, *p)) for e, p in (('O', DACH0), ('N', DACH0), ('O', m), ('N', m)))
    a, b = 12.4, 95.4
    A = [np.array(P(s, d, y)) for s, d, y in ((a, *DACH0), (b, *DACH0), (b, *m), (a, *m))]
    g.dach('Biber', [tuple(g0), tuple(A[0]), tuple(A[3]), tuple(h0)], **k_(.3))
    g.dach('Biber', [tuple(A[1]), tuple(g1), tuple(h1), tuple(A[2])], **k_(.3))
    n = 14
    for i in range(n):
        u, v = i / n, (i + 1) / n
        g.dach('ZinkDach', [tuple(A[0] * (1 - u) + A[1] * u), tuple(A[0] * (1 - v) + A[1] * v), tuple(A[3] * (1 - v) + A[2] * v), tuple(A[3] * (1 - u) + A[2] * u)], **k_(.45))
    g.tube('ZinkDach', [tuple(A[3] + [0, .04, 0]), tuple(A[2] + [0, .04, 0])], .09, 6, **k_(.5))
    dachrand(g, w, 'O', 'N')
    dachring(g)
    depot(g)
    # gemauerter Schornstein am First, Lüfter
    s = 68.0
    schacht(g, w, s - .95, s + .95, 24.6, 28.7, -8.1, -6.6, **k_(.35))
    g.sweep('Stone', [w.xz(s - .95, -8.1), w.xz(s - .95, -6.6), w.xz(s + .95, -6.6), w.xz(s + .95, -8.1)], [(0, 28.35), (.06, 28.40), (.10, 28.55), (.10, 28.75), (-.3, 28.78)], closed=True, **k_(.5))
    for s in (22, 39, 77, 90):
        x, z = w.xz(s, -7.05)
        g.lathe('Zink', (x, z), [(.28, 26.6), (.28, 27.55), (.42, 27.6), (.42, 27.72), (.10, 27.88), (0, 27.9)], 10, **N0)


# Dachquerschnitte hinter dem First der Ziegelschräge: (Abstand von der Flucht, Höhe), aus Befliegung und Luftbild. An drei Seiten steigt das
# Dach über Zinkblech und ein Glasband bis zum First in zehn Metern Tiefe und fällt dann in den Graben vor dem Depotkörper. An der Elbseite liegt
# der First gleich hinter der Schräge.
HALLE = [(6.5, 26.6), (7.3, 27.25), (7.6, 27.42), (9.75, 28.62), (10.0, 28.78), (10.25, 28.62), (12.4, 27.62), (12.75, 27.40), (18.6, 21.30)]
ELBE = [(6.5, 26.6), (7.2, 26.92), (11.7, 21.90), (12.7, 21.55), (12.72, 21.28)]
GRABEN = 21.3
DEPOT = {'NW': 13.7, 'WS': 19.2, 'SO': 13.7, 'ON': 12.8}      # Wände des Depotkörpers hinter der jeweiligen Flucht


def eckpunkt(a, da, db):
    """Schnitt der Parallelen zu den beiden Fluchten der Ecke a; da hinter der ankommenden, db hinter der abgehenden Seite"""
    i = FOLGE.index(a)
    p, c, q = ECK[FOLGE[i - 1]], ECK[a], ECK[FOLGE[(i + 1) % 4]]
    u, v = (c - p) / np.linalg.norm(c - p), (q - c) / np.linalg.norm(q - c)
    n1, n2 = np.array([-u[1], u[0]]), np.array([-v[1], v[0]])
    return c + np.linalg.solve(np.array([n1, n2]), np.array([-da, -db]))


def dachring(g):
    """Dächer der vier Flügel zwischen Ziegelschräge und Graben, auf den Eckgraten verschnitten"""
    for a, b in ('NW', 'WS', 'SO', 'ON'):
        prof = ELBE if a + b == 'ON' else HALLE
        for (d0, y0), (d1, y1) in zip(prof, prof[1:]):
            P = [np.array(gratpunkt(e, -d, y)) for e, d, y in ((a, d0, y0), (b, d0, y0), (b, d1, y1), (a, d1, y1))]
            L = np.linalg.norm(P[1] - P[0])
            n = max(1, int(L / 9))
            glas = prof is HALLE and round(d0, 2) in (7.6, 10.25)
            # Das Glasband läuft nicht bis in die Ecken: dort Zinkblech
            e = 5.0 / L
            for i in range(n):
                u, v = (i / n, (i + 1) / n) if not glas else (e + (1 - 2 * e) * i / n, e + (1 - 2 * e) * (i + 1) / n)
                X = [tuple(P[0] * (1 - u) + P[1] * u), tuple(P[0] * (1 - v) + P[1] * v), tuple(P[3] * (1 - v) + P[2] * v), tuple(P[3] * (1 - u) + P[2] * u)]
                g.dach('GlasDach' if glas else 'ZinkDach', X, **(N0 if glas else k_(.4)))
            if glas:
                for u, v in ((0, e), (1 - e, 1)):
                    g.dach('ZinkDach', [tuple(P[0] * (1 - u) + P[1] * u), tuple(P[0] * (1 - v) + P[1] * v), tuple(P[3] * (1 - v) + P[2] * v), tuple(P[3] * (1 - u) + P[2] * u)], **k_(.4))
                m = 6 if lmlib.FLACH else int(L * (1 - 2 * e) / 1.25)
                for i in range(m + 1):
                    u = e + (1 - 2 * e) * i / m
                    A, B_ = P[0] * (1 - u) + P[1] * u, P[3] * (1 - u) + P[2] * u
                    g.tube('EisenHell', [tuple(A + [0, .03, 0]), tuple(B_ + [0, .03, 0])], .035, 4, **N0)
        q = max(prof, key=lambda t: t[1])
        g.tube('ZinkDach', [gratpunkt(a, -q[0], q[1] + .03), gratpunkt(b, -q[0], q[1] + .03)], .10, 6, **k_(.4))
        if a + b == 'WS' and not lmlib.FLACH:             # Dachfenster auf der Grabenseite
            d, y = 16.2, 23.80
            A, B_ = np.array(gratpunkt(a, -d, y)), np.array(gratpunkt(b, -d, y))
            t = (B_ - A) / np.linalg.norm(B_ - A)
            v = np.array(gratpunkt(a, -d - .5, y - .5213)) - A
            v -= t * (v @ t)
            for i in range(5):
                c = A + (B_ - A) * (i + 1) / 6 + [0, .10, 0]
                g.dach('GlasDach', [tuple(c - t * .55 - v), tuple(c + t * .55 - v), tuple(c + t * .55 + v), tuple(c - t * .55 + v)], **N0)
    # An den beiden Ecken der Elbseite treffen ungleiche Querschnitte aufeinander: Wand auf dem Grat
    for e in 'ON':
        D = sorted({d for d, _ in HALLE + ELBE})
        o, u = [float(np.interp(d, *zip(*HALLE))) for d in D], [float(np.interp(d, *zip(*ELBE))) for d in D]
        for k in range(len(D) - 1):
            X = [gratpunkt(e, -D[k], u[k]), gratpunkt(e, -D[k + 1], u[k + 1]), gratpunkt(e, -D[k + 1], o[k + 1]), gratpunkt(e, -D[k], o[k])]
            r = np.array(X[1]) - np.array(X[0])
            n = np.array([-r[2], 0, r[0]])
            m = np.array(w.xz(w.L / 2, 0)) - np.array([X[0][0], X[0][2]])
            n = n if n[0] * m[0] + n[2] * m[1] > 0 else -n
            if o[k] - u[k] + o[k + 1] - u[k + 1] > .02:
                g.poly('ZinkDach', X, n=tuple(n / np.linalg.norm(n)), **k_(.45))
    # Grabensohle
    R = [eckpunkt(e, 12.0, 12.0) for e in 'NWSO']
    deck(g, 'Blechdeck', [tuple(p) for p in R], GRABEN, **k_(.6))


def depot(g):
    """Depotkörper über dem Hof: Lichtband unter flach gewölbter Decke"""
    K = [eckpunkt('N', DEPOT['ON'], DEPOT['NW']), eckpunkt('W', DEPOT['NW'], DEPOT['WS']), eckpunkt('S', DEPOT['WS'], DEPOT['SO']), eckpunkt('O', DEPOT['SO'], DEPOT['ON'])]
    y0, y1 = 26.35, 27.75
    for i in range(4):
        p, q = K[i], K[(i + 1) % 4]
        u = Wand([tuple(p), tuple(q)])
        g.rect(u, 0, u.L, GRABEN - .1, y0, 0, 'Blechdeck', **k_(.4))
        g.raum = 5
        g.rect(u, 0, u.L, y0, y1 - .55, 0, 'GlasHaus', **N0)
        g.rect(u, 0, u.L, y1 - .55, y1, .02, 'Blechdeck', **k_(.35))
        for x in np.arange(1.5, u.L - .5, 3.0 if lmlib.FLACH else 1.5):
            g.box(u, x - .03, x + .03, y0, y1 - .55, 0, .05, 'EisenHell', faces='flr', **N0)
    Q_ = [tuple(p) for p in K]
    g.sweep('Zink', Q_, [(.02, y1 - .10), (.14, y1 - .07), (.14, y1 + .07), (-.3, y1 + .09)], closed=True, **N0)
    n0, w0, s0, o0 = (np.array((p[0], y1 + .05, p[1])) for p in K)
    nq, nl = 8, 7
    f = lambda a, b: tuple((n0 * (1 - b) + w0 * b) * (1 - a) + (o0 * (1 - b) + s0 * b) * a + np.array([0, .52 * math.sin(math.pi * b) * min(1, a * nl, (1 - a) * nl), 0]))
    for i in range(nq):
        for j in range(nl):
            a0, a1, b0, b1 = j / nl, (j + 1) / nl, i / nq, (i + 1) / nq
            g.dach('Blechdeck', [f(a0, b0), f(a0, b1), f(a1, b1), f(a1, b0)], **k_(.35))


def bau():
    g = Geo()
    rng = np.random.default_rng(3109)
    B = 1.0                                             # tiefer als jede Geländehöhe vor der Terrassenseite
    # Eckbauten wie an den Nachbarseiten, damit Gesimse und Bänder um die Ecke laufen
    for s0, s1, en in ((0, E0, (True, False)), (E1, L, (False, True))):
        sockelgeschoss(g, w, s0, s1, 0, -.6, rng, enden=en)
        eckblock(g, w, s0, s1, rng)
        Z = w.zug([(s0, s1, 0)], *en)
        g.sweep('Stone', Z, GURT, **k_(.62))
        g.sweep('Zink', Z, [(.425, 6.895), (.425, 6.915), (.0, 7.045)], **N0)
        g.sweep('Stone', Z, GURT2, **k_(.58))
    # Wangen der vorgezogenen Außenfelder zu den Eckbauten
    for u in (Wand([w.xz(E0, 0), w.xz(E0, FL)]), Wand([w.xz(E1, FL), w.xz(E1, 0)])):
        g.rect(u, 0, u.L, .4, 19.0, 0, age=AUF + .1, ash=1)
        for y in (7.60, 8.60, 9.66, 10.73, 11.79):
            quader_(g, u, 0, u.L, y - .19, y + .19, 0, .06, .56, rng)
    # Außenfelder und Flügel
    TEILE = [(E0, G0[0], [AUSSEN[0]], [AUSSEN[0]], B), (G0[1], MB0, SUED, SUED, B), (MB1, G1[0], NORD, [NORD[6]], 2.6), (G1[1], E1, [AUSSEN[1]], [AUSSEN[1]], 2.6)]
    for s0, s1, A, K, y0 in TEILE:
        unterbau(g, s0, s1, FL, rng, K, y0)
        hauptwand(g, s0, s1, A, FL, rng)
        g.rect(w, s0, s1, 14.0, 17.3, FL, age=AUF, ash=1)
        for p in (SOHL, FUSSBAND, GURTN, SOCKBAND):
            g.sweep('Stone', [w.xz(s0, FL), w.xz(s1, FL)], p, caps=True, **k_(AUF + .15))
    friesflügel(g, SUED, FL, ('lang_a', 'kurz_a', 'lang_b'), False)
    friesflügel(g, NORD, FL, ('lang_b', 'kurz_b', 'lang_a'), True)
    for i, s in enumerate(AUSSEN):
        medaillon(g, s, FL, 2 + i)
    # Randlisenen der Flügel am Mittelbau und an den Giebelrisaliten
    for s in (G0[1] + .52, MB0 - .52, MB1 + .52, G1[0] - .52):
        wandpilaster(g, w, s, .74, .08, 14.46, 17.06, FL, AUF + .03, hb=.20, hc=.26)
    giebelrisalit(g, *G0, GIEBEL[0], rng, [GIEBEL[0]], B)
    giebelrisalit(g, *G1, GIEBEL[1], rng, [GIEBEL[1]], 2.6)
    mittelbau(g, rng)
    # Hauptgesims in zwei Zügen bis an den Mittelbau
    hauptgesims(g, w, [(0, E0, 0), (E0, G0[0], FL), (G0[0], G0[1], GD), (G0[1], MB0, FL)], True, False, .48, attika=False)
    hauptgesims(g, w, [(MB1, G1[0], FL), (G1[0], G1[1], GD), (G1[1], E1, FL), (E1, L, 0)], False, True, .48, attika=False)
    m = lambda A, i: (A[i] + A[i + 1]) / 2
    # Blechstreifen zwischen Attika und Dachfuß: Auf dieser Seite steht die Attika einen halben Meter vor der Rinne
    g.poly('ZinkDach', [(*w.xz(s, d_)[:1], y_, w.xz(s, d_)[1]) for s, d_, y_ in ((0, -.3, 20.10), (0, -1.08, 20.24), (w.L, -1.08, 20.24), (w.L, -.3, 20.10))], n=(0, 1, 0), **k_(.45))
    attika(g, G0[1] - .2, MB0, FL, [m(SUED, i) for i in (0, 2, 3, 5)])
    attika(g, MB1, G1[0] + .2, FL, [m(NORD, i) for i in (0, 2, 3, 5)])
    for a, b, en in ((0, G0[0] + .3, (True, False)), (G1[1] - .3, L, (False, True))):
        einspringend(g, 'Stone', w, [(a, b, 0)], *en, ATTIKA, **k_(.75))
    dach(g)
    # Kollision: Grundriss mit Vorsprüngen, wie ihn das ersetzte Stadtmodell hatte
    n_, w_, s_, o_ = (tuple(ECK[k]) for k in 'NWSO')
    TW, SW, SO = Seite('N', 'W'), Seite('W', 'S'), Seite('S', 'O')
    ring = [n_, TW.xz(23.4, 0), TW.xz(23.4, 1.15), TW.xz(34.3, 1.15), TW.xz(34.3, 0), w_, SW.xz(43.4, 0), SW.xz(43.4, 1.0), SW.xz(61.8, 1.0), SW.xz(61.8, 0), s_,
            SO.xz(22.5, 0), SO.xz(22.5, 1.3), SO.xz(34.0, 1.3), SO.xz(34.0, 0), o_, w.xz(E0, FL), w.xz(G0[0], FL), w.xz(G0[0], GD), w.xz(G0[1], GD), w.xz(G0[1], FL),
            w.xz(MB0, FL), w.xz(MB0, MD), w.xz(MB1, MD), w.xz(MB1, FL), w.xz(G1[0], FL), w.xz(G1[0], GD), w.xz(G1[1], GD), w.xz(G1[1], FL), w.xz(E1, FL)]
    g.kol(ring if flaeche2(ring) < 0 else ring[::-1], -2.0, 26.5)
    for s, q in ((G0[1] + .14, 1), (MB0 - .16, -1), (MB1 + .16, 1), (G1[0] - .14, -1), (E0 + .14, 1), (E1 - .14, -1)):
        rohr(g, w, s, 1.6 if s < M else 3.6, 18.5, FL + .24, .065, 'Zink')
    return g


def strahler():
    return []
