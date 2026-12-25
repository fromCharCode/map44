"""Dresden Hauptbahnhof: gemeinsame Maße und Bauglieder der sieben Teilmodelle (Empfangsgebäude, Nord- und Südfront, Hallen).

Gebaut wird in Hallenkoordinaten: s (x) entlang der Halle nach Ostsüdost, v (z) quer dazu nach Südsüdwest, y = Höhe im Spiel.
Jedes Teilmodell verschiebt sich am Ende auf seine eigene Mitte, damit Sichtweiten und Fernstufen richtig greifen.

Maße: Grundriss aus dem Stadtmodell, Höhen und Teilung der Fronten aus sechs Fotos ausgeglichen (Reste um einen halben
Dezimeter). Dokumentiert: Hallenbreiten 59, 31 und 32 m, Scheitel der Mittelhalle 32 m, Mittelhalle 186 m lang, 67 Schlitzoberlichter
über den Bögen, 15 m weites Folienkissen, Membrandach von 2006.
"""
import math
import numpy as np
import lmlib
from lmlib import *
from stadtlib import N0, wangen
from modlib import Geo, flaeche, quader, gelaender

DREH = math.radians(28.3595)
MITTE = (66.35, 1117.64)
VN, VS = -65.9, 57.0            # Wandebene der Nord- und der Südfront
SN, SS = -33.0, 26.0            # Stützenreihen zwischen den Hallen
MN, MM, MS = -49.5, -3.5, 41.5  # Hallenachsen
OST, WEST, WESTM, OSTM = 130.4, -130.6, -121.65, 65.5

FU, SO, KA, KB, F0, F1, GE = 6.73, 8.05, 11.79, 15.02, 15.78, 16.48, 17.37      # Fuß, Glas unten, Kämpfer, Kapitell, Fries, Gesims
AT, ATG, BL, BLG = 18.15, 19.70, 17.05, 19.30                                    # Attika und Pylonkopf, G = Portalgruppe
RP, YP = 6.45, 12.65            # großer Portalbogen: Halbmesser und Höhe der Mitte
RG, YG = 10.70, 11.60           # Giebelbogen darüber

# Pylonmitten: Ostgruppe mit Portal, vier Felder, Westgruppe mit Portal, danach das Raster von 10,03 m bis zum Westende
OSTGR = [129.40, 124.04, 108.85, 103.49]
ZWISCHEN = [93.86, 84.23, 74.60]
WESTGR = [64.97, 59.61, 44.42, 39.06]
RASTER_W = [29.03, 19.00, 8.90, -1.00, -11.17, -21.10, -31.10, -41.00, -50.80, -60.70, -70.70, -80.70, -90.70, -101.00, -110.90, -120.40, -129.60]
PYLONE = OSTGR + ZWISCHEN + WESTGR + RASTER_W
PORTALE = [(124.04, 108.85), (59.61, 44.42)]
GROSSE = set(OSTGR + WESTGR)
# Südfront: das Raster läuft ohne Portalgruppen bis zum Ostende durch
PYLONE_S = [129.40, 119.36, 109.33, 99.29, 89.25, 79.21, 69.17, 59.14, 49.10, 39.06] + RASTER_W
# Binder stehen an jedem Pylon ihrer Halle, die Mittelhalle reicht von der Westschürze bis vor das Empfangsgebäude
BINDER_N = PYLONE[1:-1]
BINDER_S = PYLONE_S[1:-1]
BINDER_M = [s for s in PYLONE_S if WESTM + 1 < s < OSTM]
# Gitterstützen in den beiden Reihen neben der Mittelhalle
STUETZEN = {SN: [59.40, 49.10, 44.42] + [s for s in BINDER_M if s < 40], SS: BINDER_M}


def info(datei, s, v, notes, **k):
    c, q = math.cos(DREH), math.sin(DREH)
    d = dict(file=datei, x=round(MITTE[0] + s * c - v * q, 3), y=0.0, z=round(MITTE[1] + s * q + v * c, 3), yaw=-28.3595, ao_weite=4.0, teilhoehe=99.0, zelle=44.0,
             notes=notes, lage=(s, v))
    d.update(k)
    return d


def fertig(g, inf):
    """Hallenkoordinaten auf die Mitte des Teilmodells beziehen"""
    s, v = inf['lage']
    o = np.array([s, 0.0, v])
    for k, L in g.ch.items():
        g.ch[k] = [(V - o, N, U, C, F) for V, N, U, C, F in L]
    g.inst = [(n, (p[0] - s, p[1], p[2] - v), yw, sc) for n, p, yw, sc in g.inst]
    g.col = [(p[0] - s, p[1], p[2] - v) for p in g.col]
    return g


FLUR = 2.70                     # Querbahnsteig und Kopfbahnsteige


def hoehe_gleis(s, sued):
    """Gleislage in den Seitenhallen: gerade vom Brückenende im Osten (Karte) zum Bahndamm im Westen (Karte). Dazwischen folgte die Karte
    dem Boden der Halle"""
    t = min(1, max(0, (131.0 - s) / 286.0))
    return (6.85 - .65 * t) if sued else (6.60 - 1.30 * t)


# ---------- Stahlbau
def niete(g, w, s0, s1, y0, y1, d, zwei=False, mat='HNiet'):
    """Nietreihe: schmaler Streifen, die Köpfe zeichnet moderne_niet.gdshader. u läuft an der Reihe entlang, v = 0 in ihrer Mitte"""
    if lmlib.GROB:
        return
    vor, g.grp = g.grp, 'nah'
    hoch = (y1 - y0) > (s1 - s0)
    S = np.array([[s0, s0], [s1, s1]], float)
    Y = np.array([[y0, y1], [y0, y1]], float)
    N = np.zeros((2, 2, 3))
    N[..., 2] = 1
    V, N = w.map(S, Y, np.full((2, 2), d + .006), N)
    U = np.stack([Y, S - (s0 + s1) / 2], -1) if hoch else np.stack([S, Y - (y0 + y1) / 2], -1)
    g.grid(mat, V, N, U, age=.3, ash=1.0 if zwei else 0.0)
    g.grp = vor


def kreuze(g, w, s0, s1, y0, y1, n, d, mat='HStahl'):
    """durchbrochener Fries aus Andreaskreuzen: dunkle Öffnung, davor die Stäbe mit Scheibe in der Mitte"""
    if lmlib.FLACH:
        return
    g.rect(w, s0, s1, y0, y1, d + .004, 'HLoch', **N0)
    b, L = .055, (s1 - s0) / n
    vor = g.grp
    for i in range(n):
        a, c = s0 + i * L, s0 + (i + 1) * L
        for p, q in (((a, y0), (c, y1)), ((a, y1), (c, y0))):
            stab(g, w, p, q, b * 1.3, d + .055, mat)
        if not lmlib.GROB:
            g.grp = 'nah'
            g.scheibe(w, (a + c) / 2, (y0 + y1) / 2, [(.075, d + .055), (.070, d + .080), (0, d + .085)], 8, mat, **N0)
            g.grp = vor
        if i:
            g.box(w, a - .025, a + .025, y0, y1, d, d + .05, mat, faces='flr', **N0)


def stab(g, w, p, q, b, d, mat='HStahl', tief=.05, **k):
    """Flachstab in der Wandebene zwischen zwei Punkten (s, y): Ansicht und zwei Kanten"""
    p, q = np.array(p, float), np.array(q, float)
    t = q - p
    l = np.hypot(*t)
    if l < 1e-3 or (lmlib.GROB and b < lmlib.GROB * .5):
        return
    t /= l
    n = np.array([-t[1], t[0]]) * b / 2
    P = np.array([p - n, p + n, q + n, q - n])
    k = {**N0, **k}
    V, N = w.map(P[:, 0], P[:, 1], np.full(4, d), np.repeat([[0, 0, 1.0]], 4, 0))
    g.add(mat, V, N, np.array([[0, 0], [0, b], [l, b], [l, 0]]), [(0, 1, 2), (0, 2, 3)], **k)
    if lmlib.GROB or not tief:
        return
    for i, j, sg in ((1, 2, 1), (0, 3, -1)):
        nn = np.array([n[0], n[1], 0]) * sg / (b / 2)
        V, N = w.map(P[[i, i, j, j], 0], P[[i, i, j, j], 1], np.array([d, d - tief, d - tief, d]), np.repeat(nn[None], 4, 0))
        g.add(mat, V, N, np.array([[0, 0], [0, tief], [l, tief], [l, 0]]), [(0, 1, 2), (0, 2, 3)], **k)


def bogenlinie(c, y, r, a0, a1, n):
    """Punkte (s, y) eines Kreisbogens, Winkel in Grad gegen den Uhrzeigersinn, von links nach rechts bei a0 > a1"""
    return [(c + r * math.cos(math.radians(a)), y + r * math.sin(math.radians(a))) for a in np.linspace(a0, a1, n + 1)]


def reif(g, w, c, y, r0, r1, a0, a1, d0, d1, n=28, mat='HStahl', kanten=True, **k):
    """ebener Bogenring zwischen den Halbmessern r0 und r1 mit Innen- und Außenkante"""
    if lmlib.GROB:
        n = max(6, n // (4 if lmlib.FLACH else 2))
    k = {**N0, **k}
    a = np.radians(np.linspace(a0, a1, n + 1))
    R = np.array([r0, r1])
    S, Y = c + np.outer(np.cos(a), R), y + np.outer(np.sin(a), R)
    N = np.zeros(S.shape + (3,))
    N[..., 2] = 1
    V, N = w.map(S, Y, np.full(S.shape, d1), N)
    g.grid(mat, V, N, np.stack([np.repeat((a * r1)[:, None], 2, 1), np.repeat(R[None], n + 1, 0)], -1), **k)
    if not kanten or d1 - d0 < max(1e-3, lmlib.GROB):
        return
    for r, sg in ((r0, -1), (r1, 1)):
        S, Y = (np.repeat((c + r * np.cos(a))[:, None], 2, 1), np.repeat((y + r * np.sin(a))[:, None], 2, 1))
        N = np.stack([np.repeat(sg * np.cos(a)[:, None], 2, 1), np.repeat(sg * np.sin(a)[:, None], 2, 1), np.zeros(S.shape)], -1)
        V, N = w.map(S, Y, np.repeat([[d0, d1]], n + 1, 0), N)
        g.grid(mat, V, N, np.stack([np.repeat((a * r)[:, None], 2, 1), np.repeat([[d0, d1]], n + 1, 0)], -1), **k)


LEISTE = [(0, -.10), (.05, -.07), (.10, -.01), (.12, 0), (.12, .04), (0, .07)]


def leiste(g, w, s0, s1, y, d, aus=1.0, mat='HStahl', um=None):
    """gewalzte Gesimsleiste; um = Tiefe, um die sie seitlich herumläuft (Pylone)"""
    P = [(s0, d), (s1, d)] if um is None else [(s0, d - um), (s0, d), (s1, d), (s1, d - um)]
    g.sweep(mat, P, [(a * aus, y + b) for a, b in LEISTE], w=w, **N0)


def pylon(g, w, s, gross):
    """genieteter Pfeiler der Hallenfront mit Kassetten, Kreuzfeld und Kopfstück mit Scheibe"""
    b, d = .63, .50
    y1 = BLG if gross else BL
    g.box(w, s - b, s + b, FU, y1, -.30, d, 'HStahl', faces='flr', **N0)
    g.box(w, s - b - .06, s + b + .06, FU, SO - .05, -.2, d + .06, 'HStahl', faces='flrt', **N0)
    for y in (KA, KB) + ((GE,) if gross else ()):
        leiste(g, w, s - b, s + b, y, d, um=.6)
    leiste(g, w, s - b, s + b, F0 - .08, d, .6, um=.6)
    if not lmlib.FLACH:
        for a, c in ((SO + .35, KA - .38), (KA + .36, KB - .34)):
            g.box(w, s - .38, s + .38, a, c, d, d + .045, 'HStahl', c=.012, **N0)
        kreuze(g, w, s - .34, s + .34, F0 + .04, F1, 1, d)
        for q in (-1, 1):
            niete(g, w, s + q * .53 - .045, s + q * .53 + .045, SO + .1, y1 - .05, d)
        for q in range(6):
            niete(g, w, s - .5 + q * .2 - .03, s - .5 + q * .2 + .03, FU + .08, SO - .12, d + .06)
    kopf(g, w, s, y1, 1.0 if gross else .86, d)


def kopf(g, w, s, y, m, d):
    """Pylonkopf: geschweifter Block mit Scheibe, Fuß- und Deckplatte"""
    b, t = .66 * m, .70 * m
    dm = d - t + .06
    R = [(s - b, dm - t), (s - b, dm + t), (s + b, dm + t), (s + b, dm - t)]
    pr = [(.05, y), (.07, y + .06), (0, y + .10), (0, y + .42 * m), (-.05, y + .68 * m), (-.10, y + .90 * m), (-.10, y + .98 * m), (-.02, y + 1.03 * m), (0, y + 1.08 * m), (0, y + 1.15 * m), (-.2, y + 1.22 * m)]
    if lmlib.GROB:
        pr = [(.03, y), (0, y + .6 * m), (-.05, y + 1.18 * m)]
    g.sweep('HStahl', R, pr, w=w, closed=True, **N0)
    x = [w.xz(q[0] + (.2 if q[0] < s else -.2), q[1] + (.2 if q[1] < dm else -.2)) for q in R]
    g.poly('HStahl', [(p[0], y + (1.18 if lmlib.GROB else 1.22) * m, p[1]) for p in x], n=(0, 1, 0), **N0)
    g.scheibe(w, s, y + .50 * m, [(.32 * m, dm + t - .02), (.32 * m, dm + t + .05), (.27 * m, dm + t + .07), (0, dm + t + .07)], 20, 'HStahl', **N0)


def kassetten(g, w, s0, s1, n, d):
    """Brüstung unter den Fenstern: vertiefte Felder"""
    if lmlib.GROB:
        g.rect(w, s0, s1, FU, SO, d, 'HStahl', **N0)
        return
    L = (s1 - s0) / n
    ops = [Op(s0 + L * (i + .5), L - .26, FU + .42, SO - .34) for i in range(n)]
    g.panel(w, s0, s1, FU, SO, ops, d=d, mat='HStahl', **N0)
    for o in ops:
        g.rect(w, o.a, o.b, o.y0, o.y1, d - .05, 'HStahl', **N0)
        for s, nx in ((o.a, 1.0), (o.b, -1.0)):
            V, N = w.map(np.full((2, 2), s), np.array([[o.y0, o.y1]] * 2), np.array([[d - .05] * 2, [d] * 2]), np.tile([nx, 0, 0], (2, 2, 1)))
            g.grid('HStahl', V, N, np.zeros((2, 2, 2)), **N0)
        for y, ny in ((o.y0, 1.0), (o.y1, -1.0)):
            V, N = w.map(np.array([[o.a, o.b]] * 2), np.full((2, 2), y), np.array([[d - .05] * 2, [d] * 2]), np.tile([0, ny, 0], (2, 2, 1)))
            g.grid('HStahl', V, N, np.zeros((2, 2, 2)), **N0)
    niete(g, w, s0, s1, FU + .12, FU + .20, d)
    niete(g, w, s0, s1, SO - .16, SO - .08, d)


def glasfeld(g, w, s0, s1, y0, y1, hi, d, seite):
    """einzelne Scheibe, oben vom Bogen hi(s) beschnitten"""
    s = np.linspace(s0, s1, 2 if hi is None else 6)
    yb = np.full_like(s, y1) if hi is None else np.clip(np.minimum(y1, hi(s)), y0, None)
    if yb.max() - y0 < .04:
        return
    if (yb >= y1 - 1e-6).all():
        s, yb = np.array([s0, s1], float), np.full(2, float(y1))
    vor, r = g.grp, g.raum
    g.grp, g.raum = 'glas', seite
    g.between(w, s, np.full_like(s, y0), yb, d, 'GlasHaus', age=0, ash=0)
    g.ch.setdefault(('glas', 'GlasKlar'), []).append(g.ch[('glas', 'GlasHaus')].pop())
    if not g.ch[('glas', 'GlasHaus')]:
        del g.ch[('glas', 'GlasHaus')]
    g.grp, g.raum = vor, r


def ferngals(g, w, s, ya, yb, d, seite):
    g.between(w, s, ya, yb, d, 'MGlasHalle', age=0, ash=seite / 4 + .05)


def sprossen(g, w, S, Y, hi, d, mat='HStahl', b=.040):
    """Sprossen auf den Teilungen S und Y (ohne die Ränder), oben vom Bogen hi beschnitten"""
    if lmlib.GROB:
        return
    y0, y1 = Y[0], Y[-1]
    for s in S[1:-1]:
        o = min(y1, float(hi(np.array([s]))[0]) if hi else y1)
        if o > y0 + .05:
            g.box(w, s - b / 2, s + b / 2, y0, o, d, d + .05, mat, faces='flr', **N0)
    for y in Y[1:-1]:
        a, c = S[0], S[-1]
        if hi:
            q = np.linspace(a, c, 60)
            q = q[hi(q) > y]
            if len(q) < 2:
                continue
            a, c = q[0], q[-1]
        g.box(w, a, c, y - b / 2, y + b / 2, d, d + .05, mat, faces='ftb', **N0)


def verglasung(g, w, S, Y, hi, d, seite):
    """Scheiben und Sprossen eines Fensterfelds"""
    if lmlib.GROB:
        return
    for a, b in zip(S[:-1], S[1:]):
        for c, e in zip(Y[:-1], Y[1:]):
            glasfeld(g, w, a, b, c, e, hi, d + .012, seite)
    sprossen(g, w, S, Y, hi, d)


def zierstuetze(g, w, s, y0, y1, d):
    """gusseiserne Fensterstütze: Rechteckpfosten mit vorgelegter, zweimal gebundener Halbsäule"""
    g.box(w, s - .13, s + .13, y0, y1, -.55, d - .05, 'HStahl', faces='flr', **N0)
    if lmlib.GROB:
        return
    vor, g.grp = g.grp, 'nah'
    r = .085
    pr = [(r * 1.5, SO), (r * 1.5, SO + .12), (r, SO + .18), (r, SO + 1.0), (r * 1.4, SO + 1.03), (r * 1.4, SO + 1.13), (r, SO + 1.16), (r * .92, KA - .85), (r * 1.4, KA - .80), (r * 1.4, KA - .70),
          (r, KA - .66), (r * 1.9, KA - .30), (r * 2.0, KA - .12)]
    g.lathe('HStahl', (s, d - .05), pr, 10, 0, 180, w=w, **N0)
    if y1 > KA + 1.0:
        pr = [(r * 1.4, KA + .16), (r * 1.4, KA + .3), (r, KA + .36), (r, y1 - .75), (r * 1.4, y1 - .70), (r * 1.4, y1 - .60), (r, y1 - .55), (r * 1.7, y1 - .2)]
        g.lathe('HStahl', (s, d - .05), pr, 10, 0, 180, w=w, **N0)
    g.grp = vor


def spandrille(g, w, s0, s1, y0, y1, c, hi, h, d, mat='HStahl', n=18):
    """Wandblech mit Bogenöffnung (Halbbreite h um c)"""
    if lmlib.GROB:
        n = 6 if lmlib.FLACH else 10
    g.rect(w, s0, c - h, y0, y1, d, mat, **N0)
    g.rect(w, c + h, s1, y0, y1, d, mat, **N0)
    s = c - h * np.cos(np.linspace(0, math.pi, n + 1))
    g.between(w, s, np.clip(hi(s), y0, y1), np.full_like(s, y1), d, mat, **N0)


def hallenfeld(g, w, a, b, seite, gross=False):
    """Feld zwischen zwei Pylonen: a, b = Lagen der Pylonmitten auf der Wand"""
    s0, s1, c = a + .63, b - .63, (a + b) / 2
    L = b - a
    eng = L < 7
    h = 1.80 if eng else (L - 2.23) / 2                   # halbe Glasbreite
    ys = 12.60 if eng else 14.98 - h                      # Bogenmitte
    hi = lambda s: ys + np.sqrt(np.maximum(0, h * h - (np.asarray(s, float) - c) ** 2))
    d, dg = 0.0, -.45
    y2 = ATG if gross else AT
    kassetten(g, w, s0, s1, 4 if eng else 9, .06)
    # Bogenwand mit Laibung und Archivolte, darüber Schlussstein, Fries und Attika
    if lmlib.FLACH:
        g.rect(w, s0, s1, SO, y2, d, 'HStahl', **N0)
        s = c - h * np.cos(np.linspace(0, math.pi, 9))
        ferngals(g, w, s, np.full_like(s, SO), hi(s), d + .08, seite)
        leiste(g, w, s0, s1, GE, d + .05)
        return
    spandrille(g, w, s0, s1, SO, F0 - .08, c, hi, h, d)
    n = 10 if lmlib.GROB else 24
    P = [(c - h, SO)] + bogenlinie(c, ys, h, 180, 0, n) + [(c + h, SO)]
    g.sweep('HStahl', P, [(0, 0), (0, dg - .05)], w=w, plane='v', **N0)
    g.sweep('HStahl', bogenlinie(c, ys, h, 180, 0, n), [(.55, 0), (.55, .06), (.46, .10), (.40, .10), (.36, .06), (.24, .06), (.20, .14), (.06, .14), (0, .08), (0, 0)], w=w, plane='v', **N0)
    if not lmlib.GROB:
        g.box(w, c - .20, c + .20, ys + h - .05, ys + h + .62, 0, .22, 'HStahl', c=.03, **N0)
        niete(g, w, s0, s1, KB - .16, KB - .08, d)
        niete(g, w, s0, s1, F0 - .17, F0 - .10, d)
    # Kämpferriegel quer durch das Fenster
    g.box(w, c - h, c + h, KA - .17, KA + .15, dg - .1, -.10, 'HStahl', faces='ftb', **N0)
    leiste(g, w, c - h, c + h, KA + .04, -.10, .7)
    if lmlib.GROB:
        s = c - h * np.cos(np.linspace(0, math.pi, 13))
        ferngals(g, w, s, np.full_like(s, SO), hi(s), dg, seite)
    if eng:
        S = [np.linspace(c - h, c - .06, 3), np.linspace(c + .06, c + h, 3)]
        g.box(w, c - .09, c + .09, SO, ys + h, dg - .1, dg + .16, 'HStahl', faces='flr', **N0)
    else:
        m = 1.45
        S = [np.linspace(c - h, c - m - .13, 4), np.linspace(c - m + .13, c + m - .13, 5), np.linspace(c + m + .13, c + h, 4)]
        for q in (-1, 1):
            zierstuetze(g, w, c + q * m, FU, float(hi(c + q * m)), -.02)
    for q in S:
        verglasung(g, w, q, np.linspace(SO, KA - .17, 5), None, dg, seite)
        verglasung(g, w, q, np.linspace(KA + .15, KA + .15 + .84 * 4, 5), hi, dg, seite)
    # Fries
    g.rect(w, s0, s1, F0 - .08, F1 + .08, d, 'HStahl', **N0)
    leiste(g, w, s0, s1, F0 - .08, d, .6)
    m = 1 if eng else 3
    f = (s1 - s0 - .30) / m
    for i in range(m):
        kreuze(g, w, s0 + .15 + f * i + .09, s0 + .15 + f * (i + 1) - .09, F0 + .04, F1, 6 if eng else 4, d + .02)
    attika(g, w, s0, s1, F1 + .08, y2, d)


def attika(g, w, s0, s1, y0, y1, d):
    leiste(g, w, s0, s1, GE, d + .02)
    g.rect(w, s0, s1, y0, y1, d + .02, 'HStahl', **N0)
    g.box(w, s0 - .1, s1 + .1, y1 - .06, y1 + .03, -.35, d + .08, 'HStahl', faces='ftb', **N0)
    n = max(2, int(round((s1 - s0) / 1.35)))
    for i in range(n + 1):
        s = s0 + .05 + (s1 - s0 - .1) * i / n
        niete(g, w, s - .06, s + .06, y0 + .02, y1 - .08, d + .02, True)
    niete(g, w, s0, s1, y1 - .17, y1 - .09, d + .02)


def portalfeld(g, w, a, b, seite):
    """Portal der Nordfront: großer Rundbogen mit zweitem Bogen darin, Kranz aus Kreuzfeldern, Giebelbogen"""
    c, h = (a + b) / 2, (b - a) / 2 - .63
    d, dg = 0.0, -.45
    hi = lambda s: YP + np.sqrt(np.maximum(0, RP * RP - (np.asarray(s, float) - c) ** 2))
    oben = lambda s: YG + np.sqrt(np.maximum(0, RG * RG - (np.asarray(s, float) - c) ** 2))
    n = 10 if lmlib.FLACH else 16 if lmlib.GROB else 40
    kassetten(g, w, c - h, c + h, 10, .06)
    s = c - RP * np.cos(np.linspace(0, math.pi, n + 1))
    dw = d + .05
    if lmlib.FLACH:
        q = np.linspace(c - h, c + h, 11)
        g.between(w, q, np.full_like(q, SO), oben(q), dw, 'HStahl', **N0)
        ferngals(g, w, s, np.full_like(s, SO), hi(s), dw + .08, seite)
    else:
        g.between(w, s, np.maximum(hi(s), SO), oben(s), dw, 'HStahl', **N0)
        for p, q in ((c - h, c - RP), (c + RP, c + h)):
            t = np.array([p, q])
            g.between(w, t, np.full(2, SO), oben(t), dw, 'HStahl', **N0)
    # Giebelkante mit Tiefe
    e = math.degrees(math.acos(h / RG))
    g.sweep('HStahl', bogenlinie(c, YG, RG, 180 - e, e, max(8, n // 2)), [(0, -.5), (.05, -.5), (.05, .10), (0, .10), (-.05, .06), (-.10, .05)], w=w, plane='v', **N0)
    if lmlib.FLACH:
        return
    P = [(c - RP, SO)] + bogenlinie(c, YP, RP, 180, 0, n) + [(c + RP, SO)]
    g.sweep('HStahl', P, [(.10, .05), (.10, .14), (0, .14), (0, dg - .05)], w=w, plane='v', **N0)
    e = math.degrees(math.acos(h / 7.95)) + .3
    g.sweep('HStahl', bogenlinie(c, YP - .25, 7.95, 180 - e, e, max(10, n // 2)), [(.12, .05), (.12, .12), (.06, .17), (0, .17), (-.05, .12), (-.05, .05)], w=w, plane='v', **N0)
    # Kranz: zehn Kreuzfelder zwischen gedoppelten Stegen
    for i in range(10):
        a0, a1 = math.radians(143 - 10.6 * i - .6), math.radians(143 - 10.6 * (i + 1) + 1.6)
        r0, r1 = 6.92, 7.60
        E = [(c + r * math.cos(q), YP + r * math.sin(q)) for r, q in ((r0, a0), (r1, a0), (r1, a1), (r0, a1))]
        V, N = w.map(np.array([p[0] for p in E]), np.array([p[1] for p in E]), np.full(4, dw + .004), np.repeat([[0, 0, 1.0]], 4, 0))
        g.add('HLoch', V, N, np.array(E), [(0, 1, 2), (0, 2, 3)], **N0)
        stab(g, w, E[0], E[2], .075, dw + .05)
        stab(g, w, E[1], E[3], .075, dw + .05)
        if not lmlib.GROB:
            g.scheibe(w, sum(p[0] for p in E) / 4, sum(p[1] for p in E) / 4, [(.08, dw + .05), (.07, dw + .08), (0, dw + .08)], 8, 'HStahl', **N0)
            for q in (a1 - .010, a1 - .036):
                stab(g, w, (c + 6.85 * math.cos(q), YP + 6.85 * math.sin(q)), (c + 7.68 * math.cos(q), YP + 7.68 * math.sin(q)), .05, dw + .05)
    if not lmlib.GROB:
        for i in range(7):
            x = c - h + .1 + (2 * h - .2) * i / 6
            niete(g, w, x - .06, x + .06, max(float(oben(x)) - 1.9, YP - .2 + math.sqrt(max(0, 8.15 ** 2 - (x - c) ** 2))), float(oben(x)) - .12, dw, True)
        for q in (-1, 1):
            niete(g, w, c + q * (h - .08) - .045, c + q * (h - .08) + .045, SO + .1, 16.4, dw)
    # Glas: innerer Bogen, zwei Pfosten, zwei Strahlen, Kämpfer
    ri, ro, yi, m = 3.95, 4.30, 12.40, 1.55
    if lmlib.GROB:
        ferngals(g, w, s, np.full_like(s, SO), hi(s), dg, seite)
    reif(g, w, c, yi, ri, ro, 180, 0, dg - .1, -.05, 14 if lmlib.GROB else 30)
    for q in (-1, 1):
        g.box(w, c + q * (ri + ro) / 2 - (ro - ri) / 2, c + q * (ri + ro) / 2 + (ro - ri) / 2, FU, yi, dg - .1, -.05, 'HStahl', faces='flr', **N0)
        g.box(w, c + q * m - .14, c + q * m + .14, FU, yi + math.sqrt(ri * ri - m * m) + .05, dg - .1, -.08, 'HStahl', faces='flr', **N0)
        stab(g, w, (c + q * 1.62, yi + math.sqrt(ro * ro - 1.62 ** 2) - .02), (c + q * 2.15, YP + math.sqrt(RP * RP - 2.15 ** 2) + .02), .30, -.08, tief=.4)
    g.box(w, c - RP, c + RP, KA - .17, KA + .15, dg - .1, -.12, 'HStahl', faces='ftb', **N0)
    leiste(g, w, c - RP, c + RP, KA + .04, -.12, .7)
    if lmlib.GROB:
        return
    Yu, Yo = np.linspace(SO, KA - .17, 5), np.linspace(KA + .15, KA + .15 + .84 * 6, 7)
    hr = lambda s: yi + np.sqrt(np.maximum(0, ri * ri - (np.asarray(s, float) - c) ** 2))
    for q in (np.linspace(c - ri, c - m - .14, 4), np.linspace(c - m + .14, c + m - .14, 5), np.linspace(c + m + .14, c + ri, 4)):
        verglasung(g, w, q, Yu, None, dg, seite)
        verglasung(g, w, q, Yo, hr, dg, seite)
    for q in (-1, 1):
        S = np.linspace(c + q * ro, c + q * RP, 4)
        S = S if q > 0 else S[::-1]
        verglasung(g, w, S, Yu, None, dg, seite)
        verglasung(g, w, S, np.array([KA + .15, YP - .02]), None, dg, seite)
    # strahlenförmige Teilung zwischen den beiden Bögen
    k = 16
    A = np.linspace(math.pi, 0, k + 1)
    ra = [math.hypot(ro, 0), 5.0, 5.72, RP]
    vor, g.raum = g.raum, seite
    for a0, a1 in zip(A[:-1], A[1:]):
        for r0, r1 in zip(ra[:-1], ra[1:]):
            q = [(r0, a0), (r1, a0), (r1, a1), (r0, a1)]
            S = np.array([c + r * math.cos(t) for r, t in q])
            Y = np.array([(yi if r < 4.5 else YP) + r * math.sin(t) for r, t in q])
            V, N = w.map(S, Y, np.full(4, dg + .012), np.repeat([[0, 0, 1.0]], 4, 0))
            alt = g.grp
            g.grp = 'glas'
            nr = int(abs(S.mean() * 7.1 + Y.mean() * 13.7) * 10) % 128
            g.add('GlasKlar', V, N, np.stack([S - S.mean() + 64 * nr, Y - Y.min() + 64 * seite], 1), [(0, 1, 2), (0, 2, 3)], age=min(1, .8 / 12), ash=min(1, .8 / 8))
            g.grp = alt
    for t in A[1:-1]:
        stab(g, w, (c + ro * math.cos(t), yi + ro * math.sin(t)), (c + RP * math.cos(t), YP + RP * math.sin(t)), .04, dg + .05)
    for r in ra[1:3]:
        reif(g, w, c, YP, r - .02, r + .02, 180, 0, dg, dg + .05, 30)
    g.raum = vor


def stahlfront(g, w, lage, pyl, seite, innen=True):
    """ganze Front: lage(s) = Stelle auf der Wand; pyl = Pylonmitten in Hallenkoordinaten, in Laufrichtung der Wand geordnet"""
    for p in pyl:
        pylon(g, w, lage(p), p in GROSSE)
    for p, q in zip(pyl[:-1], pyl[1:]):
        a, b = lage(p), lage(q)
        o, u = max(p, q), min(p, q)
        if any(abs(o - x) < .01 and abs(u - y) < .01 for x, y in PORTALE):
            portalfeld(g, w, a, b, seite)
        else:
            hallenfeld(g, w, a, b, seite, p in GROSSE and q in GROSSE)


RINNE = 17.40


def rueckseite(g, w, lage, pyl):
    """Innenseite der Front (w liegt .9 m hinter der Außenfläche und blickt in die Halle), darüber Rinne und Rücken der Attika"""
    if lmlib.FLACH:
        return
    P = [lage(p) for p in pyl]
    for (p, a), (q, b) in zip(zip(pyl[:-1], P[:-1]), zip(pyl[1:], P[1:])):
        c, L, s0, s1 = (a + b) / 2, abs(b - a), min(a, b), max(a, b)
        gross = p in GROSSE and q in GROSSE
        portal = L > 12
        # Rücken der Attika über der Dachrinne
        if portal:
            t = np.linspace(s0, s1, 9 if lmlib.GROB else 21)
            g.between(w, t, np.full_like(t, RINNE), YG + np.sqrt(np.maximum(0, RG * RG - (t - c) ** 2)), .66 - .9, 'HStahl', **N0)
        else:
            g.rect(w, s0, s1, RINNE, ATG if gross else AT, .66 - .9, 'HStahl', **N0)
        if lmlib.GROB:
            continue
        r, y = (RP, YP) if portal else (1.80, 12.60) if L < 7 else ((L - 2.23) / 2, 14.98 - (L - 2.23) / 2)
        hi = lambda s, r=r, y=y: y + np.sqrt(np.maximum(0, r * r - (np.asarray(s, float) - c) ** 2))
        if portal:
            t = np.concatenate([[s0], c - r * np.cos(np.linspace(0, math.pi, 25)), [s1]])
            u = np.where(np.abs(t - c) <= r, hi(t), y)
            g.between(w, t, np.minimum(u, RINNE), np.full_like(t, RINNE), .02, 'HStahl', **N0)
            for e, f in ((s0, c - r), (c + r, s1)):
                g.rect(w, e, f, SO, y, .02, 'HStahl', **N0)
        else:
            spandrille(g, w, s0, s1, SO, RINNE, c, hi, r, .02, n=12)
        g.rect(w, s0, s1, FU - .7, SO, .04, 'HStahl', **N0)
        g.box(w, s0, s1, KA - .12, KA + .10, 0, .12, 'HStahl', faces='ftb', **N0)
    if not lmlib.GROB:
        for s in P:
            g.box(w, max(0, s - .45), min(w.L, s + .45), FU - .7, RINNE, -.1, .30, 'HStahl', faces='flr', **N0)


# ---------- Sandsteinsockel
SOCKEL = [(0, 5.72), (.06, 5.76), (.06, 5.92), (.02, 5.96), (.02, 6.22), (.08, 6.26), (.16, 6.32), (.30, 6.46), (.34, 6.48), (.34, 6.62), (.30, 6.66), (-.55, 6.76)]


def sockelgesims(g, w, s0, s1, vor, d=0.0):
    """Gesims über dem Erdgeschoss, um die Pfeilervorlagen verkröpft (vor = [(s, Breite, Vorsprung)])"""
    P = kropf(w, vor, s0, s1, d)
    g.sweep('Stone', P, SOCKEL if not lmlib.FLACH else [(0, 5.72), (.05, 6.2), (.34, 6.5), (.34, 6.65), (-.5, 6.76)], age=.5, ash=0)


def laden(g, w, c, br, y0, y1, d, tief=.35, mat='MAlu', teile=4, raum=4, kaempfer=.72):
    """Ladenfront oder Windfang: Alurahmen, Glas mit Raum dahinter"""
    a, b = c - br / 2, c + br / 2
    if lmlib.GROB:
        g.scheibe_raum(w, a, b, y0, y1, d - tief if not lmlib.FLACH else d + .06, raum)
        return
    k = y0 + (y1 - y0) * kaempfer
    for i in range(teile):
        p, q = a + br * i / teile, a + br * (i + 1) / teile
        for u, o in ((y0 + .08, k - .04), (k + .04, y1 - .05)):
            g.scheibe_raum(w, p + .04, q - .04, u, o, d - tief, raum)
    for i in range(teile + 1):
        s = min(max(a + br * i / teile, a + .04), b - .04)
        g.box(w, s - .04, s + .04, y0, y1, d - tief, d - tief + .07, mat, faces='flr', **N0)
    for y, h in ((y0 + .04, .08), (k, .08), (y1 - .03, .06)):
        g.box(w, a, b, y - h / 2, y + h / 2, d - tief, d - tief + .065, mat, faces='ftb', **N0)


def erdgeschoss(g, w, a, b, typ, yb, rechts=True):
    """Feld des Sandsteinsockels zwischen zwei Pfeilervorlagen; a, b = Pfeilermitten, yb = Pflasterhöhe"""
    c, L = (a + b) / 2, b - a
    k = dict(age=.50, ash=1.0)
    s0, s1, y1 = a, b, 5.72
    if typ == 'f3':
        ops = [Op(c + q * L * .235, 1.20, 2.75, 4.95) for q in (-1, 0, 1)]
    elif typ == 'f1':
        ops = [Op(c, 1.45, 2.95, 5.05)]
    elif typ == 'tor3':
        ops = [Op(c, 6.9, yb, 5.05)]
    elif typ == 'laden':
        ops = [Op(c, 5.2, yb, 4.95)]
    elif typ == 'offen':
        ops = [Op(c, 8.9, yb, 5.45)]
    else:
        ops = []
    g.panel(w, s0, s1, yb - .6, y1, ops, mat='Stone', **k)
    for o in ops:
        if typ == 'offen':
            continue
        if lmlib.FLACH:
            g.scheibe_raum(w, o.a, o.b, o.y0, o.y1, .06, 2 if typ[0] == 'f' else 4)
            continue
        g.sweep('Stone', o.contour(), [(.17, 0), (.17, .03), (0, .03), (0, -.40)], w=w, plane='v', age=.4, ash=0)
        if typ[0] == 'f':
            g.box(w, o.a - .22, o.b + .22, o.y0 - .22, o.y0, -.4, .12, 'Stone', age=.65, ash=0)
            laden(g, w, o.c, o.w, o.y0, o.y1, 0, .30, 'HRahmen', 2, 2 if rechts else 4, .70)
        elif typ == 'tor3':
            g.rect(w, o.a, o.b, o.y0, o.y1, -.32, 'HTor', **N0)
            if not lmlib.GROB:
                for q in range(4):
                    s = o.a + .10 + (o.w - .2) * q / 3
                    g.box(w, s - .10, s + .10, o.y0, o.y1, -.32, -.14, 'HRahmen', faces='flr', **N0)
                g.box(w, o.a, o.b, o.y1 - .3, o.y1, -.32, -.12, 'HRahmen', faces='fb', **N0)
                for q in range(int((o.y1 - o.y0 - .3) / .10)):
                    g.box(w, o.a + .2, o.b - .2, o.y0 + .1 * q, o.y0 + .1 * q + .055, -.32, -.305, 'HTor', faces='ft', **N0)
        else:
            laden(g, w, o.c, o.w, o.y0, o.y1, 0, .55, 'MAlu', 4, 4, .74)
            schild(g, w, c, 4.1, .52, o.y1 - .42, -.40)
            # Segmentgiebel über den Ladeneingängen
            q = Op(c, 5.9, 5.3, 6.70, 'seg', rise=1.05)
            P = [(float(s), float(q.hi(s))) for s in np.linspace(q.a, q.b, 13)]
            g.sweep('Stone', P, [(.18, .34), (.18, .50), (.10, .56), (0, .52), (-.12, .42), (-.16, .30)], w=w, plane='v', age=.55, ash=0, caps=True)
            s = np.linspace(q.a, q.b, 13)
            g.between(w, s, np.full_like(s, 6.66), q.hi(s), .30, 'Stone', age=.4, ash=0)


def schild(g, w, c, br, h, y, d):
    """neutrales, abends leuchtendes Schriftfeld ohne Marke"""
    if lmlib.GROB:
        return
    g.box(w, c - br / 2, c + br / 2, y, y + h, d - .08, d, 'HSchild', faces='flrtb', **N0)


def pfeilervorlage(g, w, s, yb, br=2.0, d=.5):
    k = dict(age=.55, ash=1.0)
    g.box(w, s - br / 2, s + br / 2, yb - .6, 5.72, -.05, d, 'Stone', faces='flr', **k)
    g.box(w, s - br / 2 - .06, s + br / 2 + .06, yb - .6, yb + .75, -.05, d + .06, 'Stone', faces='flrt', age=.75, ash=1.0)


# ---------- Hallendach
def quer_punkte(form, n=9):
    P = weich([(-x, y) for x, y in form] + [(x, y) for x, y in form[::-1][1:]], n)
    return np.array(P)


# Umriss der Binder: außen unter der Membran, innen Untergurt (halbe Breite, Höhe), vom Fuß zum Scheitel
SEITE_A = [(14.9, 7.0), (14.95, 11.2), (14.9, 15.2), (13.8, 18.5), (9.2, 22.7), (4.6, 24.55), (0, 25.1)]
SEITE_I = [(14.1, 7.0), (13.8, 11.2), (13.1, 14.8), (11.7, 17.65), (7.8, 21.4), (3.9, 23.1), (0, 23.6)]
MITTE_A = [(28.8, 2.0), (28.7, 10.0), (28.3, 15.0), (26.5, 19.3), (20.2, 26.3), (10.4, 31.9), (0, 33.4)]
MITTE_I = [(27.8, 2.0), (27.2, 9.0), (26.0, 14.4), (23.7, 18.5), (17.9, 24.5), (9.2, 30.0), (0, 31.6)]


def lauf(P, n):
    """n + 1 Punkte gleichen Abstands auf dem Linienzug P"""
    P = np.asarray(P, float)
    c = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
    t = np.linspace(0, c[-1], n + 1)
    return np.stack([np.interp(t, c, P[:, 0]), np.interp(t, c, P[:, 1])], 1)


def winkel(g, mat, a, b, r, **k):
    """Fachwerkstab als Winkelprofil: zwei schmale Flächen über Eck, beidseitig sichtbar (HGitter ohne Rückseitenausblendung)"""
    a, b = np.asarray(a, float), np.asarray(b, float)
    t = b - a
    l = np.linalg.norm(t)
    t /= l
    ref = np.array([1.0, 0, 0]) if abs(t[0]) < .9 else np.array([0, 1.0, 0])
    p = np.cross(t, ref)
    p /= np.linalg.norm(p)
    q = np.cross(t, p)
    for e, n in ((p, q), (q, p)):
        g.add(mat, np.array([a - e * r, a + e * r, b + e * r, b - e * r]), np.repeat(n[None], 4, 0), np.array([[0, 0], [2 * r, 0], [2 * r, l], [0, l]]), [(0, 1, 2), (0, 2, 3)], **N0)


def balken(g, mat, a, b, br, ho, hoch=(0, 1.0, 0), **k):
    """Kastenprofil zwischen zwei Raumpunkten, vier Seiten"""
    a, b = np.asarray(a, float), np.asarray(b, float)
    t = b - a
    l = np.linalg.norm(t)
    if l < 1e-4:
        return
    t /= l
    q = np.cross(t, hoch)
    q /= np.linalg.norm(q) + 1e-12
    p = np.cross(q, t)
    k = {**N0, **k}
    for e, f, he, hf in ((q, p, br / 2, ho / 2), (-q, p, br / 2, ho / 2), (p, q, ho / 2, br / 2), (-p, q, ho / 2, br / 2)):
        g.add(mat, np.array([a + e * he - f * hf, a + e * he + f * hf, b + e * he + f * hf, b + e * he - f * hf]), np.repeat(e[None], 4, 0),
              np.array([[0, 0], [2 * hf, 0], [2 * hf, l], [0, l]]), [(0, 1, 2), (0, 2, 3)], **k)


def binder(aussen, innen, n, br=.72):
    """genieteter Fachwerkbogen mit Kastenquerschnitt, liegt in der Ebene x = 0, z quer"""
    g = Geo()
    A, I = lauf(quer_punkte(aussen), n), lauf(quer_punkte(innen), n)
    for x in (-br / 2, br / 2):
        for P in (A, I):
            for p, q in zip(P[:-1], P[1:]):
                balken(g, 'HGitter', (x, p[1], p[0]), (x, q[1], q[0]), .13, .11)
        for i in range(n):
            winkel(g, 'HGitter', (x, A[i][1], A[i][0]), (x, I[i + 1][1], I[i + 1][0]), .040)
            winkel(g, 'HGitter', (x, I[i][1], I[i][0]), (x, A[i + 1][1], A[i + 1][0]), .040)
            if i % 2 == 0:
                winkel(g, 'HGitter', (x, A[i][1], A[i][0]), (x, I[i][1], I[i][0]), .035)
    for P in (A, I):
        for i in range(n):
            s = 1 if i % 2 else -1
            winkel(g, 'HGitter', (-s * br / 2, P[i][1], P[i][0]), (s * br / 2, P[i + 1][1], P[i + 1][0]), .035)
    return g


def stuetze():
    """Gitterstütze zwischen den Hallen, unten auf Sandsteinsockel, oben als Gabel auseinanderlaufend"""
    g = Geo()
    Y = np.linspace(2.0, 15.2, 13)
    b = np.interp(Y, [2, 9, 13, 15.2], [.62, .62, 1.05, 2.1])
    for x in (-.45, .45):
        for q in (-1, 1):
            for i in range(12):
                balken(g, 'HGitter', (x, Y[i], q * b[i]), (x, Y[i + 1], q * b[i + 1]), .15, .15, (0, 0, 1.0))
        for i in range(12):
            winkel(g, 'HGitter', (x, Y[i], -b[i]), (x, Y[i + 1], b[i + 1]), .045)
            winkel(g, 'HGitter', (x, Y[i], b[i]), (x, Y[i + 1], -b[i + 1]), .045)
    for q in (-1, 1):
        for i in range(12):
            s = 1 if i % 2 else -1
            winkel(g, 'HGitter', (-s * .45, Y[i], q * b[i]), (s * .45, Y[i + 1], q * b[i + 1]), .045)
    return g


def teile():
    """gemeinsame Netze, im Spiel als Vielfachinstanzen gezeichnet"""
    return {'hb_binder_s': binder(SEITE_A, SEITE_I, 34), 'hb_binder_m': binder(MITTE_A, MITTE_I, 60, .9), 'hb_stuetze': stuetze()}


HAUT_S = [(15.4, 17.55), (14.2, 19.0), (9.2, 23.2), (4.6, 25.03), (0, 25.6)]
# innere Kante des Stirnbogens: am Scheitel nur 1 m unter der Haut, zu den Kämpfern hin breiter
STIRN_S = [(13.9, 13.6), (13.35, 15.5), (9.75, 20.7), (5.4, 23.0), (0, 23.75)]
STIRN_M = [(26.4, 13.5), (25.6, 15.5), (24.0, 19.0), (17.9, 25.3), (9.2, 30.5), (0, 32.2)]
HAUT_M = [(27.6, 17.6), (26.5, 19.7), (20.2, 26.75), (10.4, 32.35), (0, 33.85)]


def haut_quer():
    """Querschnitt der Dachhaut über alle drei Hallen am Binder: [(v, y, Durchhang, Halbe Breite des Oberlichts)]"""
    out = []
    for m, form, xe, hw, nn in ((MN, HAUT_S, 9.8, .95, 5), (MM, HAUT_M, 17.5, 1.10, 7), (MS, HAUT_S, 9.8, .95, 5)):
        P = quer_punkte(form, nn)
        h = P[:, 0].max()
        for x, y in P:
            q = abs(x) / h
            out.append((m + x, y, .80 * (1 - q ** 3) + .12, hw * max(0, 1 - (x / xe) ** 2)))
        if m < MS:
            out.append(((SN if m == MN else SS), 17.05, .05, 0))
    return np.array(out)


def haut(g, t0, t1, v0, v1, rand0=False, rand1=False, m=6):
    """Membranfeld zwischen zwei Bindern: an den Bindern hoch, dazwischen durchhängend; außen und innen je eine Lage.
    rand: Halle endet hier, das Feld läuft bis an den Stirnbogen statt bis ans Oberlicht"""
    Q = haut_quer()
    Q = Q[(Q[:, 0] > v0 - .01) & (Q[:, 0] < v1 + .01)]
    if lmlib.GROB:
        m = 2 if lmlib.FLACH else 4
        Q = Q[::2] if len(Q) % 2 else np.vstack([Q[::2], Q[-1:]])
    T = np.linspace(0, 1, m + 1)
    a = t0 + (0 if rand0 else 1) * Q[:, 3]
    b = t1 - (0 if rand1 else 1) * Q[:, 3]
    S = a[None] + (b - a)[None] * T[:, None]
    lang = abs(t1 - t0)
    Y = Q[:, 1][None] + .10 - Q[:, 2][None] * (4 * T * (1 - T))[:, None] * min(1.5, lang / 9.7)
    Z = np.repeat(Q[:, 0][None], m + 1, 0)
    P = np.stack([S, Y, Z], -1)
    du, dv = np.gradient(P, axis=0), np.gradient(P, axis=1)
    N = np.cross(dv, du)
    N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-12
    N[N[..., 1] < 0] *= -1
    c = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(Q[:, :2], axis=0).T))])
    UV = np.stack([S, np.repeat(c[None], m + 1, 0)], -1)
    g.grid('HMembran', P, N, UV, **N0)
    if not lmlib.GROB:
        g.grid('HMembranInnen', P - N * .02, -N, UV, **N0)


def oberlicht(g, s, m, form, xe, hw, nn):
    """linsenförmiges Schlitzoberlicht über einem Binder: heller Rahmen mit Lamellen, dunkles Glas"""
    P = quer_punkte(form, nn)
    x = np.linspace(-xe, xe, 7 if lmlib.FLACH else 13 if lmlib.GROB else 25)
    y = np.interp(x, P[:, 0], P[:, 1])
    b = hw * np.maximum(0, 1 - (x / xe) ** 2)
    hoch = .12 + .72 * np.sqrt(np.maximum(0, 1 - (x / xe) ** 2))
    k = len(x)
    t = np.gradient(np.stack([x, y], 1), axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    nx, ny = -t[:, 1], t[:, 0]
    # Glas oben, in der Mitte leicht gewölbt; Rahmen steht 12 cm über
    S = np.stack([s - b - .10, s - b * .5, np.full(k, s), s + b * .5, s + b + .10], 1)
    H = np.stack([hoch, hoch + .08, hoch + .11, hoch + .08, hoch], 1)
    V = np.stack([S, y[:, None] + ny[:, None] * H, m + x[:, None] + nx[:, None] * H], -1)
    N = np.repeat(np.stack([np.zeros(k), ny, nx], 1)[:, None], 5, 1)
    g.grid('HOberlicht', V, N, np.stack([S, np.repeat(np.arange(k)[:, None] * .5, 5, 1)], -1), **N0)
    if lmlib.FLACH:
        return
    for q in (-1, 1):
        S = np.repeat((s + q * (b + .12))[:, None], 2, 1)
        H = np.stack([np.zeros(k) - .05, hoch + .02], 1)
        V = np.stack([S, y[:, None] + ny[:, None] * H, m + x[:, None] + nx[:, None] * H], -1)
        g.grid('HDeckel', V, np.tile([float(q), 0, 0], (k, 2, 1)), np.stack([np.repeat(np.arange(k)[:, None] * .5, 2, 1), H], -1), **N0)
        if not lmlib.GROB:
            g.tube('HDeckel', V[:, 1], .045, 5, **N0)


HALLEN = ((MN, HAUT_S, 9.8, .95, 5, -65.2, SN, WEST, OST, BINDER_N), (MM, HAUT_M, 17.5, 1.10, 7, SN, SS, WESTM, OSTM, BINDER_M), (MS, HAUT_S, 9.8, .95, 5, SS, 57.0, WEST, OST, BINDER_S))


def dach(g, s0, s1):
    """Membranen aller Felder mit Mitte in s0..s1, Oberlichter über den Bindern"""
    for m, form, xe, hw, nn, v0, v1, von, bis, B in HALLEN:
        R = [bis - .3] + list(B) + [von + .3]
        for i, (o, u) in enumerate(zip(R[:-1], R[1:])):
            if s0 <= (o + u) / 2 < s1 and o - u > .6:
                haut(g, u, o, v0, v1, i == len(R) - 2, i == 0)
        for p in B:
            if s0 <= p < s1:
                oberlicht(g, p, m, form, xe, hw, nn)


def schuerze(g, s, m, haut_form, innen_form, yu, blick, unten=None):
    """verglaste Stirn einer Halle: Bogenring, Rautengitter, Zugband. blick = +1 nach Osten, -1 nach Westen"""
    A, I = quer_punkte(haut_form), quer_punkte(innen_form)
    x1 = float(np.interp(yu, I[:len(I) // 2, 1], -I[:len(I) // 2, 0]))
    w = Wand([(s, m + 40), (s, m - 40)]) if blick > 0 else Wand([(s, m - 40), (s, m + 40)])
    lage = lambda x: 40 - x * blick
    seite = 3 if blick > 0 else 1
    # Ring zwischen Dachhaut und Untergurt
    n = 12 if lmlib.FLACH else 24 if lmlib.GROB else 56
    a = lauf(A[(A[:, 1] > yu - 1.2)], n)
    b = lauf(I[(I[:, 1] > yu - .2)], n)
    for d, t in ((.42, 1), (-.42, -1)):
        if lmlib.FLACH and t < 0:
            continue
        S = np.stack([lage(a[:, 0]), lage(b[:, 0])], 1)
        Y = np.stack([a[:, 1] + .22, b[:, 1]], 1)
        N = np.zeros(S.shape + (3,))
        N[..., 2] = t
        V, N = w.map(S, Y, np.full(S.shape, d), N)
        g.grid('HStahl', V, N, np.stack([S, Y], -1), **N0)
    for P, dy, sg in ((a, .22, 1), (b, 0, -1)):
        T = np.gradient(P, axis=0)
        T /= np.linalg.norm(T, axis=1, keepdims=True)
        nn = np.stack([-T[:, 1], T[:, 0]], 1) * sg
        nn[nn[:, 1] * sg < 0] *= -1
        S = np.repeat(lage(P[:, 0])[:, None], 2, 1)
        Y = np.repeat(P[:, 1:2] + dy, 2, 1)
        N = np.stack([np.repeat(-blick * nn[:, :1], 2, 1), np.repeat(nn[:, 1:2], 2, 1), np.zeros(S.shape)], -1)
        V, N = w.map(S, Y, np.repeat([[-.42, .42]], len(P), 0), N)
        g.grid('HDeckel' if sg > 0 else 'HStahl', V, N, np.zeros(S.shape + (2,)), **N0)
    hi = lambda q: np.interp((40 - np.asarray(q, float)) * blick, I[:, 0], I[:, 1])
    q = np.linspace(40 - x1, 40 + x1, 21)
    if lmlib.GROB:
        ferngals(g, w, q, np.full_like(q, yu), np.maximum(hi(q), yu), 0, seite)
    else:
        k = int(round(2 * x1 / 2.6))
        X = np.linspace(40 - x1, 40 + x1, k + 1)
        for p0, p1 in zip(X[:-1], X[1:]):
            glasfeld(g, w, p0, p1, yu, 60, hi, 0, seite)
    # Rautengitter: zwei Scharen schräger Stäbe, vom Bogen beschnitten
    if not lmlib.FLACH:
        r = 1.75 if not lmlib.GROB else 3.5
        nst = int(4 * x1 / r) + 20
        for sg in (-1, 1):
            for i in range(-nst, nst):
                p0 = 40 + i * r
                t = np.linspace(0, 40, 400)
                xs, ys = p0 + sg * t * .62, yu + t * .78
                ok = (xs > 40 - x1) & (xs < 40 + x1) & (ys < hi(xs))
                if ok.sum() > 8:
                    j = np.nonzero(ok)[0]
                    stab(g, w, (xs[j[0]], ys[j[0]]), (xs[j[-1]], ys[j[-1]]), .11 if not lmlib.GROB else .15, .10, tief=.10)
    g.box(w, 40 - x1 - .8, 40 + x1 + .8, yu - .55, yu, -.45, .45, 'HStahl', faces='flrtb', **N0)
    if not lmlib.GROB:
        niete(g, w, 40 - x1, 40 + x1, yu - .16, yu - .08, .45)
        niete(g, w, 40 - x1, 40 + x1, yu - .47, yu - .39, .45)
        vor, g.grp = g.grp, 'nah'
        # Wartungsgeländer über dem Bogen
        o = lauf(A[A[:, 1] > yu + 1.5], max(8, int(len(a) / 2)))
        P = [(s + .1 * blick, y + 1.35, m + x) for x, y in o]
        g.tube('HDeckel', P, .028, 5, **N0)
        for (x, y), p in zip(o, P):
            g.tube('HDeckel', [(s + .1 * blick, y + .2, m + x), p], .022, 4, **N0)
        g.grp = vor
    if unten is not None:
        # Westschürze der Mittelhalle: unter dem Zugband stehen noch senkrechte Glasbahnen
        S = np.linspace(40 - x1 - .2, 40 + x1 + .2, 2 if lmlib.FLACH else 37)
        if lmlib.GROB:
            ferngals(g, w, S[[0, -1]], np.full(2, unten), np.full(2, yu - .55), 0, seite)
        else:
            for p0, p1 in zip(S[:-1], S[1:]):
                glasfeld(g, w, p0, p1, unten, yu - .55, None, 0, seite)
                g.box(w, p0 - .035, p0 + .035, unten, yu - .55, 0, .10, 'HStahl', faces='flr', **N0)
        g.box(w, S[0], S[-1], (unten + yu - .55) / 2 - .05, (unten + yu - .55) / 2 + .05, 0, .08, 'HStahl', faces='ftb', **N0)
        g.box(w, S[0], S[-1], unten - .25, unten, -.2, .2, 'HStahl', faces='flrtb', **N0)


def tragwerk(g, s0, s1):
    """Binder, Stützen, Längsträger. In der mittleren Fernstufe nur die Bögen als einfache Rippen"""
    if lmlib.FLACH:
        return
    for m, f, nm, B in ((MN, SEITE_I, 'hb_binder_s', BINDER_N), (MM, MITTE_I, 'hb_binder_m', BINDER_M), (MS, SEITE_I, 'hb_binder_s', BINDER_S)):
        for p in B:
            if not s0 <= p < s1:
                continue
            if lmlib.GROB:
                P = lauf(quer_punkte(f), 16)
                for a, b in zip(P[:-1], P[1:]):
                    balken(g, 'HStahl', (p, a[1] + .6, m + a[0]), (p, b[1] + .6, m + b[0]), .5, 1.0, (1.0, 0, 0))
            else:
                g.fig(nm, p, 0, m + {MN: .25, MS: -.45}.get(m, 0), 0, 1.0, 'HGitter')
    if not lmlib.GROB:
        for v, B in STUETZEN.items():
            for p in B:
                if s0 <= p < s1:
                    g.fig('hb_stuetze', p, 0, v, 0, 1.0, 'HGitter')
    if lmlib.GROB:
        for v, B in STUETZEN.items():
            for p in B:
                if s0 <= p < s1:
                    for x in (-.45, .45):
                        balken(g, 'HStahl', (p + x, 2.0, v), (p + x, 14.5, v), .18, 1.0, (1.0, 0, 0))
        return
    a0, b0 = max(s0, WEST + .6), min(s1, OST - .6)
    am, bm = max(s0, WESTM + .3), min(s1, OSTM)
    laengs = [(m + x, y - .5, a0, b0) for m in (MN, MS) for x, y in ((0, 25.1), (-9.2, 22.7), (9.2, 22.7))]
    laengs += [(MM + x, y - .5, am, bm) for x, y in ((0, 33.4), (-10.4, 31.9), (10.4, 31.9), (-20.2, 26.3), (20.2, 26.3))]
    for v, y, a, b in laengs:
        n = max(1, int(round((b - a) / 10)))
        for i in range(n):
            p, q = a + (b - a) * i / n, a + (b - a) * (i + 1) / n
            for h in (0, -1.0):
                balken(g, 'HStahl', (p, y + h, v), (q, y + h, v), .14, .12)
            k = 7
            for j in range(k):
                u0, u1 = p + (q - p) * j / k, p + (q - p) * (j + 1) / k
                winkel(g, 'HGitter', (u0, y - (j % 2), v), (u1, y - 1 + (j % 2), v), .035)


def stuetzenreihe(g, v, s0, s1):
    """Längsbögen aus Blech zwischen den Gitterstützen, beidseitig sichtbar"""
    B = [OSTM - .5] + STUETZEN[v] + [WESTM + .5]
    for o, u in zip(B[:-1], B[1:]):
        if not s0 <= (o + u) / 2 < s1:
            continue
        for w in (Wand([(u, v + .28), (o, v + .28)]), Wand([(o, v - .28), (u, v - .28)])):
            if lmlib.FLACH:
                g.rect(w, 0, w.L, 12.4, 16.6, 0, 'HStahl', **N0)
                continue
            if w.L < 2.5:
                g.rect(w, 0, w.L, 10.4, 16.6, 0, 'HStahl', **N0)
                continue
            op = Op(w.L / 2, w.L - 1.3, 10.4, 12.0 if w.L > 7 else 13.0, 'seg', rise=2.0 if w.L > 7 else .7)
            s = np.linspace(op.a, op.b, 5 if lmlib.GROB else 11)
            g.between(w, s, op.hi(s), np.full_like(s, 16.6), 0, 'HStahl', **N0)
            g.rect(w, 0, op.a, 10.4, 16.6, 0, 'HStahl', **N0)
            g.rect(w, op.b, w.L, 10.4, 16.6, 0, 'HStahl', **N0)
            if not lmlib.GROB:
                g.sweep('HStahl', [(float(q), float(op.hi(q))) for q in s], [(.12, 0), (.12, .05), (0, .05), (0, -.28)], w=w, plane='v', **N0)
                g.box(w, 0, w.L, 16.3, 16.6, 0, .08, 'HStahl', faces='ftb', **N0)


# ---------- Bahnsteige und Decks
def streifen(g, mat, s0, s1, v0, v1, h, sued, oben=True, weite=6.0, **k):
    """längs geneigte Fläche, h über der Gleislage"""
    n = max(1, int(math.ceil((s1 - s0) / (weite if not lmlib.GROB else 30))))
    q = max(1, int(math.ceil((v1 - v0) / 4.0))) if not lmlib.GROB else 1
    S, Z = np.meshgrid(np.linspace(s0, s1, n + 1), np.linspace(v0, v1, q + 1), indexing='ij')
    Y = np.vectorize(lambda s: hoehe_gleis(s, sued))(S) + h
    N = np.zeros(S.shape + (3,))
    N[..., 1] = 1 if oben else -1
    g.grid(mat, np.stack([S, Y, Z], -1), N, np.stack([S, Z], -1), **{**N0, **k})


def kante(g, mat, s0, s1, v, blick, h0, h1, sued, fest=False, **k):
    """senkrechter Streifen entlang der Gleise (Bahnsteigkante, Stützwand); blick = -1 nach Norden, +1 nach Süden.
    fest: h0 ist die Unterkante als Höhe im Spiel, sonst wie h1 über der Gleislage"""
    n = max(1, int(math.ceil((s1 - s0) / (6.0 if not lmlib.GROB else 30))))
    S = np.repeat(np.linspace(s0, s1, n + 1)[:, None], 2, 1)
    y = np.vectorize(lambda s: hoehe_gleis(s, sued))(S[:, 0])
    Y = np.stack([np.full_like(y, h0) if fest else y + h0, y + h1], 1)
    N = np.zeros(S.shape + (3,))
    N[..., 2] = blick
    g.grid(mat, np.stack([S, Y, np.full(S.shape, v)], -1), N, np.stack([S, Y], -1), **{**N0, **k})


def bahnsteig(g, s0, s1, v0, v1, sued, kanten=(True, True), h=.72):
    """Bahnsteig: helle Platten, dunkler Leitstreifen, Kantenstein mit Überstand"""
    streifen(g, 'HBelag', s0, s1, v0 + (.45 if kanten[0] else 0), v1 - (.45 if kanten[1] else 0), h, sued)
    for an, v, b in ((kanten[0], v0, -1), (kanten[1], v1, 1)):
        if not an:
            continue
        a, c = (v, v + .45) if b < 0 else (v - .45, v)
        streifen(g, 'HKante', s0, s1, a, c, h, sued)
        kante(g, 'HKante', s0, s1, v, b, h - .14, h, sued)
        kante(g, 'HBeton', s0, s1, v - b * .10, b, -.2, h - .14, sued)
        if not lmlib.GROB:
            u = v - b * 1.05
            streifen(g, 'HLeit', s0, s1, u - .15, u + .15, h + .004, sued)


def leuchte(g, s, v, y, h=3.6):
    """Bahnsteigleuchte: schlanker Stahlmast mit zwei Auslegern"""
    if lmlib.GROB:
        return
    vor, g.grp = g.grp, 'nah'
    g.lathe('HMast', (s, v), [(.09, y), (.09, y + h), (.05, y + h + .1)], 10, **N0)
    for q in (-1, 1):
        g.tube('HMast', [(s, y + h - .15, v), (s, y + h + .05, v + q * 1.1)], .03, 5, **N0)
        w = Wand([(s - .75, v + q * 1.1), (s + .75, v + q * 1.1)])
        g.box(w, 0, 1.5, y + h + .02, y + h + .10, -.09, .09, 'HMast', faces='flrt', **N0)
        flaeche(g, 'HLampe', s - .72, s + .72, v + q * 1.1 - .07, v + q * 1.1 + .07, y + h + .015, False, 9)
    g.grp = vor


def tafel(g, s, v, y, br=2.4, h=.62):
    """Zugzielanzeiger ohne lesbaren Text: dunkles Gehäuse mit hellem Feld, quer zum Bahnsteig"""
    if lmlib.GROB:
        return
    vor, g.grp = g.grp, 'nah'
    for q in (-1, 1):
        g.tube('HMast', [(s, y, v + q * (br / 2 - .1)), (s, y + 3.1, v + q * (br / 2 - .1))], .05, 7, **N0)
    for w in (Wand([(s + .09, v + br / 2), (s + .09, v - br / 2)]), Wand([(s - .09, v - br / 2), (s - .09, v + br / 2)])):
        g.box(w, 0, br, y + 2.55, y + 2.55 + h, -.09, 0, 'HTafel', **N0)
        g.rect(w, .10, br * .62, y + 2.63, y + 2.47 + h, .004, 'HAnzeige', **N0)
        g.rect(w, br * .68, br - .10, y + 2.63, y + 2.47 + h, .004, 'HAnzeige', **N0)
    g.grp = vor


def bank(g, s, v, y):
    if lmlib.GROB:
        return
    vor, g.grp = g.grp, 'nah'
    w = Wand([(s - 1.1, v), (s + 1.1, v)])
    for q in range(4):
        a = .06 + q * .54
        for d in (-1, 1):
            g.box(w, a, a + .46, y + .42, y + .46, .02 * d if d > 0 else -.44, .44 if d > 0 else -.02, 'HRotSitz', **N0)
            g.box(w, a, a + .46, y + .46, y + .86, .0 if d > 0 else -.05, .05 if d > 0 else 0, 'HRotSitz', faces='flrtb', **N0)
    for a in (.3, 1.9):
        g.box(w, a - .04, a + .04, y, y + .44, -.3, .3, 'HMast', faces='flr', **N0)
    g.grp = vor


def prellbock(g, s, v, y, blick=-1):
    """gelber Prellbock am Gleisende, Druckbohle zum Gleis"""
    if lmlib.GROB:
        return
    w = Wand([(s, v - 1.35), (s, v + 1.35)]) if blick < 0 else Wand([(s, v + 1.35), (s, v - 1.35)])
    g.box(w, 0, 2.7, y + .80, y + 1.25, 0, .35, 'HGelb', c=.05, **N0)
    for a in (.62, 2.08):
        g.box(w, a - .10, a + .10, y, y + 1.2, -.25, .05, 'HGelb', faces='flrt', **N0)
        x0, x1 = w.xz(a, .05), w.xz(a, -1.9)
        balken(g, 'HGelb', (x0[0], y + 1.1, x0[1]), (x1[0], y + .1, x1[1]), .16, .16)
        g.box(w, a - .22, a + .22, y + .85, y + 1.2, .35, .50, 'HLoch', **N0)


def gelaender_laengs(g, s0, s1, v, blick, sued, h0, hoch=1.05):
    """Stabgeländer entlang der Gleislage"""
    n = max(1, int(round((s1 - s0) / 12)))
    for i in range(n):
        a, b = s0 + (s1 - s0) * i / n, s0 + (s1 - s0) * (i + 1) / n
        y = hoehe_gleis((a + b) / 2, sued) + h0
        w = Wand([(a, v), (b, v)]) if blick > 0 else Wand([(b, v), (a, v)])
        if lmlib.GROB:
            if not lmlib.FLACH:
                g.rect(w, 0, w.L, y + hoch - .08, y + hoch, 0, 'HMast', **N0)
            continue
        gelaender(g, w, 0, w.L, y, 0, holm=(hoch - .06, hoch), dicke=.06, abstand=.14, pf=2.0, mat='HMast', stab='HMast', enden=False)


# ---------- Durchgänge
def gang(g, a, b, v0, v1, y0, y1, nord, ho=5.35):
    """Durchgang vom Portal der Längsseite ins Innere: Ladenfronten, Lichtdecke, hinter dem Portal eine Glaswand mit offenen Schiebetüren"""
    flaeche(g, 'HBoden', a, b, v0, v1, y0, True, 3, y1=y1)
    flaeche(g, 'HDecke', a, b, v0, v1, ho, False, 3)
    for w in (Wand([(a, v0), (a, v1)]), Wand([(b, v1), (b, v0)])):
        # beide Wände blicken in den Gang
        w = Wand([w.p[1], w.p[0]])
        n = max(2, int(round(w.L / 6.2)))
        L = w.L / n
        for i in range(n):
            g.scheibe_raum(w, i * L + .30, (i + 1) * L - .30, 2.72, 4.4, -.05, 4)
        for i in range(n + 1):
            p, q = max(0, i * L - .30), min(w.L, i * L + .30)
            g.box(w, p, q, 1.0, ho, -.1, .05, 'HPutz', faces='flr', **N0)
        g.rect(w, 0, w.L, 4.4, ho, 0, 'HPutz', **N0)
        g.rect(w, 0, w.L, 1.0, 2.72, -.02, 'HRahmen', **N0)
        if not lmlib.GROB:
            for i in range(n):
                schild(g, w, (i + .5) * L, 2.6, .40, 4.62, .06)
    if not lmlib.GROB:
        n = max(3, int((v1 - v0) / 3.6))
        for i in range(n):
            v = v0 + (v1 - v0) * (i + .5) / n
            for s in (a + 1.2, b - 1.35):
                flaeche(g, 'HLampe', s, s + .15, v - 1.2, v + 1.2, ho - .02, False, 9)
    vt = v0 + 2.4 if nord else v1 - 2.4
    w = Wand([(b, vt), (a, vt)]) if nord else Wand([(a, vt), (b, vt)])
    yt = y0 + (y1 - y0) * abs(vt - v0) / (v1 - v0)
    tuerwand(g, w, yt, ho, 2 if nord else 0)
    q = [(a, y0, v0), (b, y0, v0), (b, y1, v1), (a, y1, v1)]
    g.col += [q[0], q[1], q[2], q[0], q[2], q[3]]
    for s in (a, b):
        q = [(s, .5, v0), (s, .5, v1), (s, ho, v1), (s, ho, v0)]
        g.col += [q[0], q[1], q[2], q[0], q[2], q[3]]


def tuerwand(g, w, y0, y1, seite, n=6, offen=(1, 4), k=4.20):
    """Glaswand mit offen stehenden Schiebetüren"""
    for i in range(n):
        p, q = w.L * i / n, w.L * (i + 1) / n
        if i not in offen:
            g.scheibe_klar(w, p + .04, q - .04, y0 + .05, k, 0, seite)
        g.scheibe_klar(w, p + .04, q - .04, k + .08, y1 - .05, 0, seite)
    for i in range(n + 1):
        s = min(max(w.L * i / n, .04), w.L - .04)
        g.box(w, s - .04, s + .04, y0, y1, -.05, .05, 'MAlu', faces='flr', **N0)
    g.box(w, 0, w.L, k, k + .08, -.05, .05, 'MAlu', faces='ftb', **N0)
