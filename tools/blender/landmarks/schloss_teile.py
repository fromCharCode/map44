"""Bauteile des Residenzschlosses: Putzfronten mit Sandsteingliederung, Renaissancegiebel, Zwerchhäuser, Gauben, Schornsteine,
Ecktürme, Sgraffitofelder. Gemeinsam für schloss_west, schloss_hof, schloss_ost und georgenbau.

Alle Wände folgen der Laufrichtung aus lmlib.Wand (außen herum nach +x an der Südseite). Höhen in Metern über Pflaster.
"""
import math

import numpy as np

import lmlib
from lmlib import *
from schloss_masse import *

# Höhen nach der amtlichen Befliegung vom November 2024 und nach eingemessenen Fotos (Sophienstraße, Taschenberg, Schlossplatz).
# Die erste Fassung stützte sich auf ein falsches Teil der Gebäudedaten und war in den Wänden um fast fünf Meter zu niedrig
TRAUFE, FIRST = 19.4, 31.7                                  # Außenfronten; First des Westflügels
FIRST_N, FIRST_O, FIRST_SO, FIRST_S = 30.8, 30.1, 28.4, 29.4  # Nordflügel, Schloßstraße, Südostflügel, Taschenbergfront
TIEF_O = .4                                                 # um so viel liegen die Traufen im Osten und Süden unter der Westfront
TRAUFE_HOF = 18.6                                           # Hofseiten
TRAUFE_S = 23.6                                             # Südseite: über dem Hauptgesims liegt noch ein Dachgeschoss
EG = (3.0, 5.2)                                             # Fenster: Erdgeschoss, erstes und zweites Obergeschoss
OG = ((8.06, 11.15), (13.41, 16.75))
BAND = (6.97, 8.02)                                         # Brüstungsband über dem Gurtgesims
RAHMEN = [(.25, 0), (.25, .05), (.19, .10), (.07, .08), (.05, .04), (0, .03)]        # Sandsteingewände der Fenster
S4 = math.sqrt(.5)


def raum(w, s, y, d):
    x, z = w.xz(s, d)
    return (x, y, z)


# ---------- Bildfelder
def bild(g, w, s0, s1, y0, y1, mat, u0, u1, v0, v1, d=.02, **k):
    """Rechteck mit Bildausschnitt: u0..u1 von links nach rechts, v0 (oben) bis v1 (unten)"""
    if s1 - s0 < .02 or y1 - y0 < .02:
        return
    a = max(1, int(math.ceil((s1 - s0) / min(w.ds, RASTER))))
    S, Y = np.meshgrid(np.linspace(s0, s1, a + 1), [y0, y1], indexing='ij')
    N = np.zeros(S.shape + (3,))
    N[..., 2] = 1
    V, N = w.map(S, Y, np.full(S.shape, d), N)
    k.setdefault('ash', 0.0)
    g.grid(mat, V, N, np.stack([u0 + (S - s0) / (s1 - s0) * (u1 - u0), v1 + (Y - y0) / (y1 - y0) * (v0 - v1)], -1), **k)


def sgraf(g, w, s0, s1, y0, y1, band, x=0.0, breit=None, d=.02, **k):
    """Ausschnitt eines Sgraffitobands ab x Metern; breit = gezeigte Breite im Bild (sonst maßstäblich)"""
    y, h = SG[band]
    b = (s1 - s0) if breit is None else breit
    bild(g, w, s0, s1, y0, y1, 'SchlossSg', x / SG_B, (x + b) / SG_B, (y + 3) / 4096, (y + h * SG_PX - 3) / 4096, d, **k)


def tapete(g, w, s0, s1, y0, y1, ops, band, x=0.0, d=0.0, y_ab=None, **k):
    """Wandfläche mit Öffnungen, bezogen mit einem Sgraffitoband; y_ab = Höhe in Metern im Band, bei der y0 liegt"""
    key = (g.grp, 'SchlossSg')
    n = len(g.ch.get(key, []))
    k.setdefault('ash', 0.0)
    g.panel(w, s0, s1, y0, y1, ops, d, 'SchlossSg', **k)
    y, h = SG[band]
    for i in range(n, len(g.ch[key])):
        V, N, U, C, F = g.ch[key][i]
        q = (U[:, 1] - y0) / (y1 - y0) * h if y_ab is None else U[:, 1] - y0 + y_ab
        g.ch[key][i] = (V, N, np.stack([(U[:, 0] - s0 + x) / SG_B, (y + (h - np.clip(q, .012, h - .012)) * SG_PX) / 4096], 1), C, F)


GLATT_HELL, GLATT_DUNKEL = 10.6, 12.2       # Mitte der glatten Felder im Band 'hoch'


def putz_sg(g, w, s0, s1, y0, y1, ops=(), d=0.0, dunkel=False, **k):
    """einfarbiger Putz des Schlosshofs (heller Kalk oder dunkler Grund)"""
    key = (g.grp, 'SchlossSg')
    n = len(g.ch.get(key, []))
    k.setdefault('ash', 0.0)
    g.panel(w, s0, s1, y0, y1, ops, d, 'SchlossSg', **k)
    y, h = SG['hoch']
    m = GLATT_DUNKEL if dunkel else GLATT_HELL
    for i in range(n, len(g.ch.get(key, []))):
        V, N, U, C, F = g.ch[key][i]
        # Dreieckswelle: läuft im Feld hin und her, ohne den Rand zu erreichen
        dr = lambda t, p: np.abs((t / p) % 2 - 1) * p
        g.ch[key][i] = (V, N, np.stack([(m - .55 + dr(U[:, 0], 1e3) * 0 + 1.1 * ((U[:, 0] - s0) / max(1e-6, s1 - s0))) / SG_B,
                                        (y + (.3 + (h - .6) * (1 - (U[:, 1] - y0) / (y1 - y0))) * SG_PX) / 4096], 1), C, F)


def schrift(g, w, s0, y0, zeile, d=.02, h=SCHRIFT_H, **k):
    text, b, _ = SCHRIFT[zeile]
    b += .5
    bild(g, w, s0, s0 + b, y0, y0 + h, 'SchlossSchrift', 0, b * SCHRIFT_PXM / 4096, (zeile * SCHRIFT_H * SCHRIFT_PXM + 1) / 1024, ((zeile + 1) * SCHRIFT_H * SCHRIFT_PXM - 1) / 1024, d, **k)
    return b


def tafel(g, w, s0, s1, y0, y1, zeile, d=.02, **k):
    """Inschriftzeile auf ein Feld beliebiger Größe gestreckt"""
    b = SCHRIFT[zeile][1] + .12
    q = SCHRIFT_H * SCHRIFT_PXM
    bild(g, w, s0, s1, y0, y1, 'SchlossSchrift', 0, b * SCHRIFT_PXM / 4096, (zeile * q + 6) / 1024, ((zeile + 1) * q - 6) / 1024, d, **k)


def relief(g, w, s0, s1, y0, y1, art, i=0, x=0.0, d=.02, mat='Relief', **k):
    """Relieffeld: 'putten' und 'ranke' laufen ab x maßstäblich zur Höhe durch, die übrigen sind einzelne Felder i"""
    y, h = RE[art]
    v0, v1 = (y + 2) / 2048, (y + h * RE_PX - 2) / 2048
    if art in ('putten', 'ranke'):
        b = (s1 - s0) * h / (y1 - y0)
        bild(g, w, s0, s1, y0, y1, mat, x / RE_B, (x + b) / RE_B, v0, v1, d, **k)
        return
    x0, b = (i * 1.6, 1.6) if art in ('bruest', 'kart') else (i * .5, .5) if i < 6 else (3.0 + (i - 6) * 1.6, 1.6)
    bild(g, w, s0, s1, y0, y1, mat, (x0 + .008) / RE_B, (x0 + b - .008) / RE_B, v0, v1, d, **k)


# ---------- Kleinteile
def flanken(g, w, s0, s1, y0, y1, d0, d1, mat='Stone', oben=False, **k):
    """nur die Seitenflächen eines Quaders (g.box zeichnet die Front immer mit)"""
    k.setdefault('ash', 0.0)
    for s, sg in ((s0, -1), (s1, 1)):
        S = np.full((2, 2), float(s))
        Y, D = np.meshgrid([y0, y1], [d0, d1], indexing='ij')
        N = np.zeros((2, 2, 3))
        N[..., 0] = sg
        V, N = w.map(S, Y, D, N)
        g.grid(mat, V, N, np.stack([D, Y], -1), **k)
    if oben:
        g.poly(mat, [raum(w, s0, y1, d0), raum(w, s1, y1, d0), raum(w, s1, y1, d1), raum(w, s0, y1, d1)], n=(0, 1, 0), **k)


def brett(g, w, pts, d0, d1, mat='Stone', hinten=True, **k):
    """ausgesägte Platte: Umriss (s, y) zwischen den Tiefen d0 und d1 (Voluten, Giebelfelder)"""
    P = np.array(pts, float)
    if lmlib.FLACH:
        if np.ptp(P, axis=0).max() < 1.0:
            return
        h = len(P) // 2
        P = np.vstack([lmlib._strecken(P[:h + 1], .12)[:-1], lmlib._strecken(np.vstack([P[h:], P[:1]]), .12)[:-1]])
        hinten = hinten and np.ptp(P, axis=0).max() > 2.5
    fl = (P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1]).sum()
    if fl < 0:
        P = P[::-1]
    k.setdefault('ash', 0.0)
    _, n = w.at(np.array([P[:, 0].mean()]))
    nv = np.array([n[0, 0], 0, n[0, 1]])
    g.poly(mat, [raum(w, s, y, d1) for s, y in P], uv=P, n=nv, **k)
    if hinten:
        g.poly(mat, [raum(w, s, y, d0) for s, y in P], uv=P, n=-nv, **k)
    q = np.roll(P, -1, 0) - P
    l = np.maximum(1e-9, np.hypot(q[:, 0], q[:, 1]))
    en = np.stack([q[:, 1], -q[:, 0]], 1) / l[:, None]           # gegen den Uhrzeiger laufend zeigt das nach außen
    m = len(P)
    for i in range(m):
        a, b = P[i], P[(i + 1) % m]
        na = en[i] + en[i - 1] if en[i] @ en[i - 1] > CREASE else en[i]
        nb = en[i] + en[(i + 1) % m] if en[i] @ en[(i + 1) % m] > CREASE else en[i]
        S = np.array([[a[0], a[0]], [b[0], b[0]]])
        Y = np.array([[a[1], a[1]], [b[1], b[1]]])
        D = np.array([[d0, d1], [d0, d1]])
        N = np.array([[[na[0], na[1], 0]] * 2, [[nb[0], nb[1], 0]] * 2], float)
        N /= np.linalg.norm(N, axis=-1, keepdims=True)
        V, N = w.map(S, Y, D, N)
        g.grid(mat, V, N, np.stack([D, Y + S], -1), **k)


def vierkant(x, z, r, yaw=0.0):
    """Grundriss eines Quadrats (Laufrichtung wie Wand), um yaw gedreht"""
    c, s = math.cos(yaw), math.sin(yaw)
    return [(x + c * a + s * b, z - s * a + c * b) for a, b in ((-r, r), (r, r), (r, -r), (-r, -r))]


def obelisk(g, x, y, z, h, r=.17, yaw=0.0, mat='Stone', **k):
    """Obelisk auf Sockel mit Kugelspitze, Bekrönung der Giebelstufen"""
    k.setdefault('ash', 0.0)
    q = vierkant(x, z, r, yaw)
    if lmlib.FLACH:
        # nur der Umriss gegen den Himmel: Schaft und Spitze
        g.sweep(mat, q, [(0, y), (0, y + .42 * h), (-r * .8, y + h)], closed=True, smooth=False, **k)
        return
    g.sweep(mat, q, [(.05, y), (.05, y + .10 * h), (0, y + .13 * h), (0, y + .26 * h), (.06, y + .29 * h), (.06, y + .33 * h), (-.02, y + .35 * h), (-.03, y + .39 * h), (.0, y + .42 * h), (-r * .72, y + .86 * h), (-r * .72, y + .88 * h)], closed=True, smooth=False, **k)
    g.lathe(mat, (x, z), [(0, y + .86 * h), (r * .42, y + .885 * h), (r * .5, y + .92 * h), (r * .34, y + .955 * h), (r * .12, y + .97 * h), (0, y + h)], 7, **k)


def kugel(g, x, y, z, r, mat='Stone', **k):
    k.setdefault('ash', 0.0)
    g.lathe(mat, (x, z), [(r * .75, y), (r * .75, y + r * .25), (r * .4, y + r * .4), (r * .4, y + r * .5)] + [(r * math.sin(a), y + r * 1.45 - r * math.cos(a)) for a in np.linspace(.45, math.pi, 7)], 9, **k)


def gitter(g, w, op, d=.0, p=.27, b=.018, mat='Eisen'):
    """geschmiedetes Rautengitter vor einem Fenster: flache Bänder in zwei Richtungen"""
    if lmlib.FLACH:
        return
    K = dict(age=0, ash=0)
    L = op.w + op.top - op.y0
    for sg in (1, -1):
        c = -L
        while c < L:
            t = np.linspace(0, 1, 25)
            y = op.y0 + t * (op.top - op.y0)
            s = op.c + sg * (y - (op.y0 + op.top) / 2) * .8 + c
            inn = (np.abs(s - op.c) < op.w / 2) & (y < op.hi(np.clip(s, op.a + 1e-3, op.b - 1e-3)))
            i = np.nonzero(inn)[0]
            c += p
            if len(i) < 2:
                continue
            a, e = i[0], i[-1]
            S = np.array([[s[a] - b, s[a] + b], [s[e] - b, s[e] + b]])
            Y = np.array([[y[a], y[a]], [y[e], y[e]]])
            N = np.zeros((2, 2, 3))
            N[..., 2] = 1
            V, N = w.map(S, Y, np.full((2, 2), d + .004 * sg), N)
            g.grid(mat, V, N, np.stack([S, Y], -1), **K)


def zahnschnitt(g, w, s0, s1, y, h=.16, b=.17, t=.13, d=.0, raster=.36, mat='Stone', **k):
    k.setdefault('ash', 0.0)
    n = max(1, int((s1 - s0) / raster))
    alt = g.grp
    g.grp = 'nah'
    for i in range(n):
        s = s0 + (i + .5) * (s1 - s0) / n
        g.box(w, s - b / 2, s + b / 2, y, y + h, d, d + t, mat, faces='flrb', **k)
    g.grp = alt


# ---------- Gesimse
HAUPT = [(p, y + 18.15) for p, y in ((0, 0), (.05, 0), (.05, .17), (.10, .21), (.10, .35), (.03, .39), (.03, .70), (.10, .75), (.14, .77), (.14, .95), (.52, .99), (.52, 1.13), (.58, 1.17), (.68, 1.29), (.70, 1.33), (.70, 1.39), (-.2, 1.47))]
GURT = [(p, y + 6.3) for p, y in ((.10, 0), (.16, .05), (.16, .21), (.24, .27), (.30, .39), (.30, .49), (.10, .57), (.06, .65), (.06, .67))]
BRUEST = [(.06, 7.86), (.12, 7.90), (.18, 7.96), (.18, 8.02), (0, 8.05)]        # Abschluss des Brüstungsbands, zugleich Sohlbank des ersten Obergeschosses
DACHGESIMS = [(p, y + TRAUFE_S) for p, y in ((0, -.34), (.06, -.30), (.06, -.16), (.20, -.08), (.40, .02), (.46, .12), (.46, .18), (-.2, .24))]
SOCKEL = [(.42, -1.6), (.42, .42), (.36, .48), (.40, .54), (.42, .64), (.38, .74), (.30, .78), (.30, .98), (.34, 1.04), (.32, 1.14), (.22, 1.20), (.10, 1.24)]


def zug(g, w, s0, s1, prof, mat='Stone', dy=0.0, vor=(), closed=False, **k):
    k.setdefault('ash', 0.0)
    g.sweep(mat, kropf(w, vor, s0, s1), [(a, b + dy) for a, b in prof], **k)


# ---------- Außenfront
def fensterpaar(g, w, s, typ, b, y0, y1, pfosten=.85):
    """Öffnungen einer Achse: 'p' Paar mit Mittelpfosten, 'e' einzeln, 'b' einzeln breit"""
    if typ == 'p':
        m = (b + pfosten) / 2
        return [Op(s - m, b, y0, y1), Op(s + m, b, y0, y1)]
    return [Op(s, b * (1.12 if typ == 'b' else 1.0), y0, y1)]


def fenster_stein(g, w, o, holz='FrameBraun', cols=2, rows=4, dep=.34, rahmen=RAHMEN, mat='Stone', glas='Glass', age=.42, **k):
    g.fenster(w, o, dep, frame=rahmen, cols=cols, rows=rows, bar=.04, rahmen=.075, holz=holz, mat=mat, glas=glas, age=age, **k)


def ohren(g, w, a, b, y0, y1, mat='Stone', **k):
    """seitliche Voluten und Rundscheiben am Gewände"""
    for s in (a, b):
        g.scheibe(w, s, y0 + .12, [(.13, .0), (.13, .12), (.08, .13), (.05, .09), (0, .14)], 8, mat, ash=0, **k)
        g.scheibe(w, s, (y0 + y1) / 2, [(.07, .05), (.07, .11), (0, .13)], 8, mat, ash=0, **k)


def aufsatz(g, w, s, y, b, art, **k):
    """Schmuck über einem Fenster: 'g' gerade Verdachung, 'd' Dreiecksgiebel, 'k' Rollwerkkartusche"""
    k.setdefault('age', .72)
    if art == 'd':
        # Fries zwischen Gewände und Dreieck, die Höhe des Dreiecks wächst mit der Breite
        f, h = .52 if b > 3 else .30, .245 * b
        g.box(w, s - b / 2 + .1, s + b / 2 - .1, y - .02, y + f, 0, .12, 'Stone', faces='flr', ash=0, **k)
        haube(g, w, s, y + f, b + .3, 'drei', h, .22, .42, **k)
        brett(g, w, [(s - b / 2, y + f + .02), (s + b / 2, y + f + .02), (s, y + f - .04 + h)], 0, .12, hinten=False, **k)
        haube(g, w, s, y + f, b + .3, 'gerade', 0, .16, .40, **k)
    elif art == 'g':
        haube(g, w, s, y + .10, b + .2, 'gerade', 0, .20, .30, **k)
    elif art == 'k':
        haube(g, w, s, y + .10, b + .2, 'gerade', 0, .18, .28, **k)
        # geschweifter Aufsatz mit Kartusche
        t = np.linspace(-1, 1, 21 if b < 3 else 45)
        kurve = [(s + q * b * .52, y + .24 + .66 * (max(0, math.cos(q * math.pi / 2)) ** (1.6 if b < 3 else 5)) + .13 * math.cos(q * math.pi * (3.5 if b < 3 else 5.5)) ** 2) for q in t]
        brett(g, w, [(s - b * .52, y + .26)] + kurve + [(s + b * .52, y + .26)], 0, .15, hinten=False, **k)
        relief(g, w, s - .52, s + .52, y + .20, y + 1.06, 'kart', int(abs(s)) % 5, d=.17, age=k['age'])
        for q in (-1, 1):
            g.scheibe(w, s + q * b * .46, y + .40, [(.17, 0), (.17, .22), (.11, .22), (.08, .15), (0, .24)], 9, 'Stone', ash=0, **k)


def fensterfeld(g, w, oo, typ, d=0.0, age=.45):
    """steinerner Pfosten mit Kanneluren zwischen den beiden Fenstern eines Paars"""
    if typ == 'p' and len(oo) == 2:
        a, b, o = oo[0].b + .25, oo[1].a - .25, oo[0]
        if b - a > .12:
            g.box(w, a, b, o.y0, o.y1 + .1, d, d + .09, 'Stone', faces='flr', c=.02, ash=0, age=age)
            for t in (.3, .7):
                m = a + (b - a) * t
                g.box(w, m - .035, m + .035, o.y0 + .25, o.y1 - .2, d + .09, d + .12, 'Stone', faces='flrtb', ash=0, age=age)


def front(g, w, s0, s1, achsen, putz='SchlossPutz', eg='rect', tuer=(), oben=True, b=1.5, holz='FrameBraun', sockel=True, vor=(), eck=(), og=None, rows=(4, 4), eg_y=EG, gesims=True, vergittert=True, tief=0.0):
    """drei Geschosse: gequadertes Erdgeschoss, Brüstungsband, zwei verputzte Obergeschosse, Hauptgesims.
    achsen: (s, Typ, Aufsatz 1. OG, Aufsatz 2. OG); tuer: (s0, s1[, Höhe]) Bereiche ohne Erdgeschossfenster (Portale sitzen davor);
    tief: so viel liegt das Hauptgesims unter dem der Westfront"""
    og = og or (OG[0], (OG[1][0] - tief, OG[1][1] - tief))
    haupt = [(p, y - tief) for p, y in HAUPT]
    zone = lambda s: any(q[0] - .4 < s < q[1] + .4 for q in tuer)
    # Erdgeschoss
    ops = []
    for a in achsen:
        s, typ = a[0], a[1]
        if zone(s):
            continue
        if eg == 'bogen':
            for o in (fensterpaar(g, w, s, 'p', 1.45, eg_y[0] - .4, eg_y[1] - .7, .95) if typ == 'p' else [Op(s, 1.45, eg_y[0] - .4, eg_y[1] - .7)]):
                ops.append(Op(o.c, o.w, o.y0, o.y1, 'arch'))
        else:
            ops += fensterpaar(g, w, s, typ, 1.38, *eg_y, .62)
    T = [Op((q[0] + q[1]) / 2, q[1] - q[0], -1.0, q[2] if len(q) > 2 else 4.0) for q in tuer]
    g.age = .52
    for o in ops:
        g.fenster(w, o, .5, d=.10, frame=[(.20, 0), (.20, .04), (.04, .05), (0, .03)], cols=2, rows=3, bar=.045, holz=holz, mat='Stone')
        if vergittert:
            gitter(g, w, o, d=.02)
    g.panel(w, s0, s1, 1.2, 6.35, ops + [Op(o.c, o.w, 1.2, o.y1) for o in T], d=.10, mat='Stone', ash=1.0)
    for o in ops:
        if eg == 'bogen':
            keilsteine(g, w, o, .55, .06, 9, .10, d0=.10, age=.5)
            g.box(w, o.a, o.b, o.y1 - .10, o.y1 + .10, -.36, .10, 'Stone', faces='ftb', ash=0, age=.5)
        else:
            # scheitrechter Sturz aus fünf Keilsteinen
            for i in range(5):
                q0, q1 = -1 + 2 * i / 5, -1 + 2 * (i + 1) / 5
                hh = o.w / 2 + .2
                brett(g, w, [(o.c + q0 * hh + .012, o.y1 + .20), (o.c + q1 * hh - .012, o.y1 + .20), (o.c + q1 * (hh + .10) - .012, o.y1 + .78 + (.12 if i == 2 else 0)), (o.c + q0 * (hh + .10) + .012, o.y1 + .78 + (.12 if i == 2 else 0))], .10, .135 + (.05 if i == 2 else 0), hinten=False, age=.55)
    if sockel:
        x = s0
        for o in sorted(T, key=lambda o: o.a) + [None]:
            e = s1 if o is None else o.a
            if e - x > .05:
                zug(g, w, x, e, SOCKEL, vor=[v for v in vor if x <= v[0] <= e], age=.62)
            x = e if o is None else o.b
    zug(g, w, s0, s1, GURT, vor=vor, age=.66)
    g.rect(w, s0, s1, BAND[0] - .02, BRUEST[0][1], .06, 'Stone', ash=1.0, age=.58)
    zug(g, w, s0, s1, BRUEST, vor=vor, age=.66)
    # Obergeschosse
    mitte = (og[0][1] + og[1][0]) / 2
    for k, (ya, yb) in enumerate(og):
        ops = []
        for a in achsen:
            s, typ = a[0], a[1]
            sch = a[2 + k] if len(a) > 2 + k else ''
            oo = fensterpaar(g, w, s, typ, b, ya, yb)
            for o in oo:
                fenster_stein(g, w, o, holz, rows=rows[k])
            fensterfeld(g, w, oo, typ)
            ohren(g, w, oo[0].a - .30, oo[-1].b + .30, ya, yb, age=.5)
            if sch:
                aufsatz(g, w, s, yb + (.28 if sch != 'k' else .20), oo[-1].b - oo[0].a + .5, sch)
            else:
                g.box(w, oo[0].a - .32, oo[-1].b + .32, yb + .25, yb + .38, 0, .16, 'Stone', faces='flrtb', ash=0, age=.6)
            # Sohlbank, im ersten Obergeschoss übernimmt sie das Brüstungsband
            if ya - .16 > BRUEST[-1][1]:
                g.box(w, oo[0].a - .30, oo[-1].b + .30, ya - .16, ya, 0, .15, 'Stone', faces='flrtb', ash=0, age=.62)
            ops += oo
        g.panel(w, s0, s1, 8.0 if k == 0 else mitte, mitte if k == 0 else haupt[0][1] + .1, ops, mat=putz, age=.34)
    for s, d in eck:
        eckquader(g, w, s, 8.05, haupt[0][1], d)
    if gesims:
        zug(g, w, s0, s1, haupt, vor=vor, age=.66)
        zahnschnitt(g, w, s0, s1, haupt[0][1] + .77, d=.14, age=.6)


def dachgeschoss(g, w, s0, s1, fenster, pfeiler, putz='SchlossPutz', y1=TRAUFE_S, age=.62):
    """niedriges Geschoss über dem Hauptgesims, bündig mit der Wand: Fenster 1,05 m breit zwischen breiten Quaderpfeilern, eigenes Traufgesims.
    fenster: Mitten (einzeln oder als Tupel für ein Paar), pfeiler: (s0, s1)"""
    y0 = HAUPT[-1][1] - .06
    ops = [Op(s, 1.05, y0 + .32, y0 + 2.52) for f in fenster for s in (f if isinstance(f, tuple) else (f,))]
    for o in ops:
        fenster_stein(g, w, o, rows=3, age=.55, dep=.3)
    g.panel(w, s0, s1, y0, y1 + .02, ops, 0, putz, age=.36)
    for a, e in pfeiler:
        g.box(w, a, e, y0, y1 - .30, 0, .10, 'Stone', faces='flr', c=.03, ash=1, age=age)
        g.box(w, a - .05, e + .05, y0, y0 + .34, 0, .16, 'Stone', faces='flrt', ash=0, age=age)
        g.box(w, a - .05, e + .05, y1 - .52, y1 - .30, 0, .16, 'Stone', faces='flrb', ash=0, age=age)
    zug(g, w, s0, s1, [(a, b - TRAUFE_S + y1) for a, b in DACHGESIMS], age=age)


def aussenecke(g, wa, wb, age=.6, dach=False):
    """schließt Sockel, Erdgeschoss und Gesimse an einer ausspringenden Ecke; wa endet, wo wb beginnt"""
    pfad = [wa.xz(wa.L - .02, 0), wa.xz(wa.L, 0), wb.xz(.02, 0)]
    for prof in (SOCKEL, GURT, BRUEST, HAUPT):
        g.sweep('Stone', pfad, prof, age=age, ash=0)
    g.sweep('Stone', pfad, [(.10, 1.2), (.10, 6.35)], age=.52, ash=0)
    g.sweep('Stone', pfad, [(.06, BAND[0] - .02), (.06, BRUEST[0][1])], age=.58, ash=0)
    if dach:
        g.sweep('Stone', pfad, DACHGESIMS, age=age, ash=0)


def brandwand(g, u, v0, v1, y0, first, nach, mat='SchlossPutz', age=.6, traufe=None, mitte=None):
    """Giebelwand quer zum First: schließt das offene Dachende; nach = Blickrichtung +1/-1 entlang u.
    Der Umriss folgt dem Aufschiebling von satteldach, damit am Dachfuß kein Spalt bleibt"""
    m = (v0 + v1) / 2 if mitte is None else mitte        # Lage des Firsts, wenn er nicht mittig sitzt
    t0, t1 = traufe if isinstance(traufe, tuple) else (traufe or TRAUFE,) * 2          # Traufhöhe bei v0 und bei v1
    g.poly(mat, [(u, y0, v0), (u, y0, v1), (u, t1 + .03, v1), (u, t1 + .36, v1 - .5), (u, first, m), (u, t0 + .36, v0 + .5), (u, t0 + .03, v0)], n=(nach, 0, 0), age=age, ash=0)


def eckquader(g, w, s, y0, y1, seite, lang=.95, kurz=.60, d=.06, mat='Stone', **k):
    """wechselnd lange Eckquader; seite +1: Quader laufen von s nach rechts, -1 nach links"""
    k.setdefault('age', .45)
    n = max(1, int((y1 - y0) / .5))
    for i in range(n):
        ya, yb = y0 + i * (y1 - y0) / n + .01, y0 + (i + 1) * (y1 - y0) / n - .01
        b = lang if i % 2 else kurz
        a, e = (s, s + b) if seite > 0 else (s - b, s)
        g.box(w, a, e, ya, yb, 0, d, mat, faces='flrtb', c=.015, ash=0, **k)


# ---------- Giebel
def volute(g, w, x0, x1, y0, h, d0, d1, mat='Stone', **k):
    """liegende Volute auf der Giebelschulter: x0 innen (hoch), x1 außen (niedrig)"""
    b = x1 - x0
    t = np.linspace(0, 1, 15)
    r = abs(b) * .27
    kur = [(x0 + b * (.96 * (1 - q) ** 1.9), y0 + r * 1.2 + (h - r * 1.2) * q) for q in t]
    brett(g, w, [(x0, y0), (x1, y0), (x1, y0 + r * 1.2)] + kur[1:], d0, d1, mat, **k)
    k = dict(k, ash=0.0)
    g.scheibe(w, x1 - math.copysign(r * .95, b), y0 + r, [(r, d1 - .02), (r, d1 + .10), (r * .74, d1 + .10), (r * .60, d1 + .03), (r * .36, d1 + .12), (0, d1 + .15)], 12, mat, **k)
    r2 = min(.24, h * .12)
    g.scheibe(w, x0 + math.copysign(r2 * .8, b), y0 + h - r2, [(r2, d1 - .02), (r2, d1 + .08), (r2 * .6, d1 + .04), (0, d1 + .11)], 9, mat, **k)


GS = [(0, 0), (.05, .03), (.05, .10), (.16, .16), (.22, .24), (.22, .31), (0, .36)]       # Gesims der Giebelstufen


def giebel(g, w, s, y0, stufen, first=None, mat='Stone', feld='SchlossPutz', dicke=.5, d=0.0, age=.62, holz='FrameBraun', spitze='obelisk', dach=9.0, dachmat='Biber', schulter='obelisk', dachbreite=None, sg=None, seiten=True, yaw=0.0, drei=(1.45, .42), band=(), pfeiler=(), steig=.62, fluegel=None, glas='Glass', dachfuss=0.0):
    """gestufter Renaissancegiebel.
    stufen: (Breite, Höhe, Fenster [(Versatz, b, y0, y1, Art)], Art der Wandvorlagen) von unten nach oben; danach Dreiecksgiebel.
    dach: Tiefe des Zwerchdachs hinter dem Giebel, first dessen Firsthöhe; band: Höhe des Sockelbands über dem Gesims jeder Stufe;
    pfeiler: Quaderfelder der untersten Stufe als (Versatz0, Versatz1); steig: Steigung des Dreiecksgiebels;
    fluegel: Gesamtbreite mit den Voluten neben der untersten Stufe;
    dachfuss: so hoch über dem Giebelfuß beginnt das Zwerchdach, darunter stehen verputzte Wangen (große Giebel, Blick vom Hausmannsturm)"""
    K = dict(age=age, ash=0.0)
    y = y0
    P = lambda a, b, c: raum(w, a, b, c)
    if fluegel:
        for q in (-1, 1):
            b, h = stufen[0][0], stufen[0][1]
            volute(g, w, s + q * b / 2, s + q * (fluegel / 2 - .5), y0, h * .72, d - dicke * .8, d - .06, mat, **K)
            obelisk(g, *raum(w, s + q * (fluegel / 2 - .25), y0, d - dicke / 2), min(2.2, h * .6), .17, yaw, mat, age=age)
    for i, st in enumerate(stufen):
        b, h, fe = st[0], st[1], st[2]
        a, e = s - b / 2, s + b / 2
        ops = [Op(s + f[0], f[1], y + f[2], y + f[3], f[4] if len(f) > 4 else 'rect') for f in fe]
        for o in ops:
            if o.kind == 'oval':
                g.fenster(w, o, .3, d=d, frame=[(.24, 0), (.24, .06), (.16, .13), (.05, .08), (0, .04)], cols=2, rows=2, bar=.04, rahmen=.06, holz=holz, mat=mat, glas=glas, age=age)
            else:
                g.fenster(w, o, .3, d=d, frame=[(.16, 0), (.16, .06), (.06, .08), (0, .03)], cols=2, rows=3, bar=.035, rahmen=.06, holz=holz, mat=mat, glas=glas, age=age)
        if sg:
            sg(g, w, i, a, e, y, y + h, ops, d)
        else:
            g.panel(w, a, e, y, y + h, ops, d, feld[min(i, len(feld) - 1)] if isinstance(feld, tuple) else feld, age=age * .6)
            # Vorlagen: außen und zwischen den Fenstern
            br = max(.30, min(.62, b * .06))
            for q in (a + br / 2, e - br / 2):
                g.box(w, q - br / 2, q + br / 2, y, y + h, d, d + .12, mat, faces='flr', c=.02, **K)
                g.box(w, q - br / 2 - .04, q + br / 2 + .04, y, y + .30, d, d + .17, mat, faces='flrt', **K)
                g.box(w, q - br / 2 - .04, q + br / 2 + .04, y + h - .20, y + h, d, d + .17, mat, faces='flrb', **K)
            xs = sorted(o.c for o in ops)
            for p, q in zip(xs[:-1], xs[1:]):
                if q - p > 1.7:
                    m = (p + q) / 2
                    g.box(w, m - br * .4, m + br * .4, y, y + h, d, d + .09, mat, faces='flr', **K)
            for p, q in pfeiler if i == 0 else ():
                g.box(w, s + p, s + q, y, y + h, d, d + .10, mat, faces='flr', c=.03, age=age, ash=1)
        # Seiten und Rückseite
        flanken(g, w, a, e, y, y + h, d - dicke, d, mat, **K)
        wi = Wand([w.xz(e, d - dicke), w.xz(a, d - dicke)])
        g.rect(wi, 0, wi.L, y, y + h, 0, mat, **K)
        y += h
        ring = [(a, d - dicke), (a, d), (e, d), (e, d - dicke)]
        g.sweep(mat, ring, [(p, y + q) for p, q in GS], w=w, closed=True, **K)
        g.poly(mat, [raum(w, a, y + .36, d - dicke), raum(w, e, y + .36, d - dicke), raum(w, e, y + .36, d), raum(w, a, y + .36, d)], n=(0, 1, 0), **K)
        y += .36
        if i < len(band) and band[i] > .05:
            # Sockelband der nächsten Stufe in voller Breite, darauf stehen Voluten und Spitzen
            hb, p, q = band[i], a + .10, e - .10
            g.box(w, p, q, y - .02, y + hb - .10, d - dicke, d + .03, mat, faces='flr', age=age * .9, ash=1)
            g.rect(Wand([w.xz(q, d - dicke), w.xz(p, d - dicke)]), 0, q - p, y - .02, y + hb - .10, 0, mat, **K)
            for m0, m1 in [(p + (q - p) * j / 3, p + (q - p) * (j + 1) / 3) for j in range(3)]:
                g.box(w, m0 + .14, m1 - .14, y + .10, y + hb - .20, d + .03, d + .07, mat, faces='flrtb', c=.02, **K)
            g.sweep(mat, [(p, d - dicke), (p, d), (q, d), (q, d - dicke)], [(.03, y + hb - .12), (.12, y + hb - .09), (.12, y + hb - .02), (0, y + hb)], w=w, closed=True, **K)
            g.poly(mat, [raum(w, p, y + hb, d - dicke), raum(w, q, y + hb, d - dicke), raum(w, q, y + hb, d), raum(w, p, y + hb, d)], n=(0, 1, 0), **K)
            y += hb
        # Schultern
        nb = stufen[i + 1][0] if i + 1 < len(stufen) else b - .5
        nh = stufen[i + 1][1] if i + 1 < len(stufen) else 0
        sb = (b - nb) / 2
        if nh and sb > .5:
            for q in (-1, 1):
                rand = s + q * (b / 2 - .28)
                fr = .62 if sb > 1.1 else .1
                volute(g, w, s + q * nb / 2, s + q * (b / 2 - fr), y, nh * .92, d - dicke * .8, d - .06, mat, **K)
                if fr > .3 and schulter:
                    x, z = w.xz(rand, d - dicke / 2)
                    if schulter == 'obelisk':
                        obelisk(g, x, y, z, min(2.3, nh * .92), .17, yaw, mat, age=age)
                    else:
                        kugel(g, x, y, z, .26, mat, age=age)
    # Dreiecksgiebel
    b = stufen[-1][0]
    rise = b * .5 * steig + .1
    h0 = .12
    brett(g, w, [(s - b / 2, y - .02), (s + b / 2, y - .02), (s + b / 2, y + h0), (s, y + h0 + rise), (s - b / 2, y + h0)], d - dicke, d, mat if not sg else mat, **K)
    if sg:
        sg(g, w, 'drei', s - b / 2, s + b / 2, y, y + h0 + rise, (), d)
    g.sweep(mat, [(s - b / 2 - .16, y + h0 - .02), (s, y + h0 + rise + .06), (s + b / 2 + .16, y + h0 - .02)],
            [(.24, d - dicke), (.24, d + .26), (.17, d + .26), (.12, d + .17), (.03, d + .12), (0, d + .02), (0, d - dicke), (.24, d - dicke)], w=w, plane='v', caps=True, **K)
    g.scheibe(w, s, y + h0 + rise * .36, [(min(.34, rise * .28), d), (min(.34, rise * .28), d + .09), (min(.24, rise * .2), d + .11), (min(.2, rise * .16), d + .02), (0, d + .02)], 12, mat, **K)
    yt = y + h0 + rise + .28
    x, z = w.xz(s, d - dicke / 2)
    if spitze == 'obelisk':
        g.sweep(mat, vierkant(x, z, .24, yaw), [(.05, yt - .25), (.05, yt + .12), (0, yt + .16)], closed=True, **K)
        obelisk(g, x, yt + .1, z, drei[0], .16, yaw, mat, age=age)
    elif spitze == 'kugel':
        g.sweep(mat, vierkant(x, z, .22, yaw), [(.05, yt - .25), (.05, yt + .12), (0, yt + .16), (-.1, yt + .16)], closed=True, **K)
        kugel(g, x, yt + .14, z, .24, mat, age=age)
    elif spitze:
        g.sweep(mat, vierkant(x, z, .30, yaw), [(.05, yt - .25), (.05, yt + .22), (0, yt + .26), (-.1, yt + .26)], closed=True, **K)
        g.fig(spitze[0], x, yt + .24, z, w.yaw(s), spitze[1], spitze[2] if len(spitze) > 2 else None)
    if dach:
        # Dach bleibt in der Silhouette des Giebels
        bd = stufen[0][0] - .06 if dachfuss else dachbreite or stufen[0][0] * .93
        zwerchdach(g, w, s, bd, y0 + dachfuss, first or yt - .55, d - dicke * .6, -dach, dachmat)
        if dachfuss:
            nw, tw = w.n[0], np.array(raum(w, s + 1, y0, 0)) - np.array(raum(w, s, y0, 0))
            for q in (-1, 1):
                k = s + q * bd / 2
                g.poly('SchlossPutz', [raum(w, k, y0 - .3, d - dicke * .8), raum(w, k, y0 + dachfuss + .04, d - dicke * .8), raum(w, k, y0 + dachfuss + .04, -dach * .6), raum(w, k, y0 - .3, -dach * .6)], n=(tw[0] * q, 0, tw[2] * q), age=.5, ash=0)
    return yt


def zwerchdach(g, w, s, b, y0, y1, d0, d1, mat='Biber', **k):
    """Satteldach quer zur Wand, vom Giebel (Tiefe d0) bis ins Hauptdach (d1)"""
    k.setdefault('age', .45)
    k.setdefault('ash', 1.0)
    for q in (-1, 1):
        g.dach(mat, [raum(w, s + q * b / 2, y0, d0), raum(w, s, y1, d0), raum(w, s, y1, d1), raum(w, s + q * b / 2, y0, d1)], **k)
    # Rückseite: Wo der Giebel höher ist als der First dahinter, ragt das Ende des Querdachs frei heraus
    q = w.n[0]
    g.poly(mat, [raum(w, s - b / 2, y0, d1), raum(w, s + b / 2, y0, d1), raum(w, s, y1, d1)], n=(-q[0], 0, -q[1]), **k)
    g.tube(mat, [raum(w, s, y1 + .02, d0), raum(w, s, y1 + .02, d1)], .13, 6, age=.4, ash=0)


def satteldach(g, a, b, hb, y0, y1, mat='Biber', enden=(False, False), ueber=.55, links=True, rechts=True, **k):
    """Hauptdach über der Firstlinie a-b mit halber Breite hb (Zahl oder links/rechts); enden = abgewalmt;
    y0 = Traufhöhe, bei ungleichen Seiten als (links, rechts)"""
    k.setdefault('age', .45)
    k.setdefault('ash', 1.0)
    a, b = np.array(a, float), np.array(b, float)
    t = (b - a) / np.linalg.norm(b - a)
    n = np.array([-t[1], t[0]])
    hl, hr = (hb, hb) if np.isscalar(hb) else hb
    yl, yr = (y0, y0) if np.isscalar(y0) else y0
    fa, fb = (a + t * (hl + hr) / 2 * .62 if enden[0] else a), (b - t * (hl + hr) / 2 * .62 if enden[1] else b)
    for hh, sg, an, y0 in ((hr, 1, rechts, yr), (hl, -1, links, yl)):
        if not an:
            continue
        u = hh + ueber
        # Aufschiebling: flacher Fuß auf dem Gesims, darüber die steile Fläche; sonst stünden die Giebelfenster im Dach
        A, B, C, D = a + n * sg * u, b + n * sg * u, a + n * sg * (hh - .5), b + n * sg * (hh - .5)
        g.dach(mat, [(A[0], y0 + .05, A[1]), (B[0], y0 + .05, B[1]), (D[0], y0 + .38, D[1]), (C[0], y0 + .38, C[1])], **k)
        g.dach(mat, [(C[0], y0 + .38, C[1]), (D[0], y0 + .38, D[1]), (fb[0], y1, fb[1]), (fa[0], y1, fa[1])], **k)
        # Unterseite der Traufe bis hinter das Gesims, sonst klafft dort eine Handbreit Luft und der Himmel scheint durch
        g.poly('CopperDark', [(A[0], y0 + .05, A[1]), (B[0], y0 + .05, B[1]), (D[0], y0 - .10, D[1]), (C[0], y0 - .10, C[1])], n=(n[0] * sg * .13, -1, n[1] * sg * .13), age=.6, ash=0)
    for e, f, m, sg in ((a, fa, enden[0], -1), (b, fb, enden[1], 1)):
        if m:
            g.dach(mat, [(e[0] + n[0] * hr, yr, e[1] + n[1] * hr), (e[0] - n[0] * hl, yl, e[1] - n[1] * hl), (f[0], y1, f[1])], **k)
            # Gratziegel, sonst stoßen die Ziegelreihen der beiden Flächen offen aneinander
            for p, y in (((e[0] + n[0] * hr, e[1] + n[1] * hr), yr), ((e[0] - n[0] * hl, e[1] - n[1] * hl), yl)):
                g.tube(mat, [(p[0], y + .02, p[1]), (f[0], y1 + .02, f[1])], .12, 6, age=.4, ash=0)
        elif links and rechts:
            # offenes Ende schließen, eine Handbreit innen: Stößt das Dach an ein höheres, liegt die Fläche verdeckt
            e = e - t * sg * .08
            g.poly('SchlossRosa', [(e[0] + n[0] * hr, yr, e[1] + n[1] * hr), (e[0] - n[0] * hl, yl, e[1] - n[1] * hl), (e[0], y1 - .05, e[1])], n=(t[0] * sg, 0, t[1] * sg), age=.5, ash=0)
    g.tube(mat, [(fa[0], y1 + .02, fa[1]), (fb[0], y1 + .02, fb[1])], .15, 6, age=.4, ash=0)


# ---------- Dachaufbauten; die Wand w ist die Traufwand, steil = Dachneigung (Höhe je Meter Tiefe)
def zwerchhaus(g, w, s, y0, steil, b=2.3, h=2.5, paar=True, mat='Stone', age=.62, holz='FrameBraun', vor=.15, feld=None, yaw=0.0, traufe=TRAUFE):
    """steinerne Gaube: ein oder zwei Rundbogenfenster, Voluten, Dreiecksgiebel mit Spitze"""
    d = -(y0 - traufe) / steil + vor
    K = dict(age=age, ash=0.0)
    a, e = s - b / 2, s + b / 2
    f = b * (.27 if paar else .40)
    ops = [Op(s + q * b * .20, f, y0 + .62, y0 + h * .62, 'arch') for q in ((-1, 1) if paar else (0,))]
    for o in ops:
        g.fenster(w, o, .25, d=d, frame=[(.10, 0), (.10, .05), (0, .03)], cols=2, rows=3, bar=.035, rahmen=.05, holz=holz, mat=mat, age=age)
    g.panel(w, a, e, y0, y0 + h, ops, d, feld or mat, age=age)
    for q in (a + .11, s, e - .11) if paar else (a + .11, e - .11):
        g.box(w, q - .11, q + .11, y0 + .3, y0 + h - .1, d, d + .09, mat, faces='flr', **K)
    g.sweep(mat, [(a - .06, d), (e + .06, d)], [(0, y0), (.12, y0), (.12, y0 + .22), (.04, y0 + .30)], w=w, **K)
    tief = (h + 1.0) / steil + .2
    for q, sg in ((a, -1), (e, 1)):
        g.poly('CopperDark', [raum(w, q, y0 - .2, d), raum(w, q, y0 + h, d), raum(w, q, y0 + h, d - tief)], n=(np.array([w.at(np.array([s]))[1][0, 1], 0, -w.at(np.array([s]))[1][0, 0]]) * sg), age=.5, ash=0)
        volute(g, w, q, q + sg * .62, y0, h * .72, d - .18, d, mat, **K)
    y = y0 + h
    g.sweep(mat, [(a, d - .4), (a, d), (e, d), (e, d - .4)], [(p, y + q * .8) for p, q in GS], w=w, **K)
    y += .29
    rise = b * .36
    brett(g, w, [(a, y), (e, y), (s, y + rise)], d - .25, d, mat, **K)
    g.sweep(mat, [(a - .22, y - .02), (s, y + rise + .04), (e + .22, y - .02)], [(.15, d - .3), (.15, d + .22), (.08, d + .20), (0, d + .06), (0, d - .3)], w=w, plane='v', caps=True, **K)
    for sg in (-1, 1):
        g.dach('CopperDark', [raum(w, s + sg * (b / 2 + .25), y - .05, d - .1), raum(w, s, y + rise + .1, d - .1), raum(w, s, y + rise + .1, d - (h + 1.0 + rise) / steil), raum(w, s + sg * (b / 2 + .25), y - .05, d - (h + .6) / steil)], age=.5, ash=0)
    x, z = w.xz(s, d - .12)
    obelisk(g, x, y + rise + .12, z, 1.1, .11, yaw, mat, age=age)


def luke(g, w, s, y0, steil, b=.9, h=.9, mat='Biber', holz='FrameBraun', traufe=TRAUFE):
    """kleine hölzerne Schleppgaube oder Dachluke"""
    d = -(y0 - traufe) / steil + .12
    a, e = s - b / 2, s + b / 2
    g.panel(w, a, e, y0, y0 + h, [Op(s, b - .24, y0 + .16, y0 + h - .1)], d, holz, age=0, ash=0)
    g.fenster(w, Op(s, b - .24, y0 + .16, y0 + h - .1), .08, d=d, cols=2, rows=2, bar=.04, rahmen=.05, holz=holz, mat=holz)
    t = (h + .3) / steil + .5
    g.dach(mat, [raum(w, a - .12, y0 + h - .02, d + .14), raum(w, e + .12, y0 + h - .02, d + .14), raum(w, e + .12, y0 + h + .5, d - t), raum(w, a - .12, y0 + h + .5, d - t)], age=.45, ash=1)
    nx = w.at(np.array([s]))[1][0]
    for q, sg in ((a, -1), (e, 1)):
        g.poly(holz, [raum(w, q, y0 - .2, d), raum(w, q, y0 + h, d), raum(w, q, y0 + h + .4, d - t), raum(w, q, y0 + (t - .2) * steil - .2, d - t)], n=(nx[1] * sg, 0, -nx[0] * sg), age=0, ash=0)


def bandgaube(g, w, s0, s1, y0, steil, h=1.25, holz='FrameBraun', mat='Biber', traufe=TRAUFE):
    """lange Schleppgaube des Wiederaufbaus: durchlaufendes Fensterband unter flacherem Ziegeldach"""
    d = -(y0 - traufe) / steil + .10
    n = max(2, int((s1 - s0) / 1.15))
    b = (s1 - s0) / n
    ops = [Op(s0 + (i + .5) * b, b - .16, y0 + .22, y0 + h - .12) for i in range(n)]
    for o in ops:
        g.fenster(w, o, .08, d=d, cols=2, rows=1, bar=.05, rahmen=.05, holz=holz, mat=holz)
    g.panel(w, s0, s1, y0 - .05, y0 + h, ops, d, holz, age=0, ash=0)
    t = 2.7
    g.dach(mat, [raum(w, s0 - .3, y0 + h - .04, d + .28), raum(w, s1 + .3, y0 + h - .04, d + .28), raum(w, s1 + .3, y0 + t * steil * .86, d - t), raum(w, s0 - .3, y0 + t * steil * .86, d - t)], age=.45, ash=1)
    nx = w.at(np.array([s0]))[1][0]
    for q, sg in ((s0, -1), (s1, 1)):
        g.poly(holz, [raum(w, q, y0 - .1, d), raum(w, q, y0 + h, d), raum(w, q, y0 + t * steil * .84, d - t)], n=(nx[1] * sg, 0, -nx[0] * sg), age=0, ash=0)


def schornstein(g, x, z, y0, y1, a=.75, b=.5, yaw=0.0, mat='SchlossPutz', boegen=1, tonne=False, **k):
    """verputzter Schornstein auf dem First: Gesims, durchbrochener Kopf mit Rundbögen auf den Langseiten, flach geneigte Bleiabdeckung.
    a, b = halbe Länge und Breite, boegen = Bögen je Langseite, y1 = Oberkante der Abdeckung,
    tonne = geschlossener Kopf unter einer liegenden Blechtonne (Westflügel und westlicher Nordflügel)"""
    c, s = math.cos(yaw), math.sin(yaw)
    q = [(x + c * p + s * r, z - s * p + c * r) for p, r in ((-a, b), (a, b), (a, -b), (-a, -b))]
    if tonne:
        rt = b + .06
        yk = y1 - rt - .06
        g.sweep(mat, q, [(0, y0), (0, yk - .30), (.03, yk - .28), (.12, yk - .16), (.14, yk - .02), (.14, yk + .02), (-min(a, b) + .02, yk + .03)], closed=True, age=.55, ash=0)
        W = lambda p, h, r_: (x + c * p + s * r_, yk + h, z - s * p + c * r_)
        bo = [(rt * math.cos(v), rt * math.sin(v)) for v in np.linspace(0, math.pi, 13)]
        for (r0, h0), (r1, h1) in zip(bo[:-1], bo[1:]):
            m = ((r0 + r1) / 2, (h0 + h1) / 2)
            g.poly('CopperDark', [W(-a - .06, h0, r0), W(a + .06, h0, r0), W(a + .06, h1, r1), W(-a - .06, h1, r1)], n=(s * m[0], m[1], c * m[0]), age=.35, ash=0)
        for sg in (-1, 1):
            g.poly('CopperDark', [W(sg * (a + .06), h, r_) for r_, h in bo], n=(c * sg, 0, -s * sg), age=.5, ash=0)
        # aufgelegtes helles Blech über dem Scheitel
        g.poly('RoofMetal', [W(-a * .72, rt * .985 + .03, -rt * .42), W(a * .72, rt * .985 + .03, -rt * .42), W(a * .72, rt * .985 + .03, rt * .42), W(-a * .72, rt * .985 + .03, rt * .42)], n=(0, 1, 0), age=.3, ash=0)
        for sg in (-1, 1):
            g.poly('RoofMetal', [W(-a * .72, rt * .985 + .03, sg * rt * .42), W(a * .72, rt * .985 + .03, sg * rt * .42), W(a * .72, rt * .74, sg * rt * .70), W(-a * .72, rt * .74, sg * rt * .70)], n=(s * sg, 1.0, c * sg), age=.3, ash=0)
        return
    yk = y1 - 1.24                                            # Fuß des durchbrochenen Kopfs
    g.sweep(mat, q, [(0, y0), (0, yk - .16), (.03, yk - .14), (.09, yk - .04), (.09, yk + .03), (0, yk + .06)], closed=True, age=.55, ash=0)
    for i in range(4):
        w = Wand([q[i], q[(i + 1) % 4]])
        n = boegen if i % 2 == 0 else 1
        t = w.L / n
        ops = [Op((j + .5) * t, min(t - .22, .62), yk + .14, yk + .72, 'arch', n=8) for j in range(n)]
        for o in ops:
            g.fenster(w, o, .17, frame=[(.04, 0), (.04, .025), (0, .02)], glas=None, sill=False, mat=mat, age=.6, ash=0)
        g.panel(w, 0, w.L, yk + .05, yk + 1.10, ops, 0, mat, age=.5, ash=0)
    m = -min(a, b)
    g.sweep('CopperDark', q, [(0, yk + 1.05), (.12, yk + 1.08), (.13, yk + 1.13), (m + .02, yk + 1.24)], closed=True, age=.45, ash=0)
    # dunkler Boden, damit durch die Bögen nicht der hohle Schaft zu sehen ist
    g.poly('CopperDark', [(px, yk + .12, pz) for px, pz in q], n=(0, 1, 0), age=.8, ash=0)


# ---------- Türme
def ring8(c, rf, dreh=0.0):
    R = rf / math.cos(math.radians(22.5))
    return [(c[0] + R * math.cos(math.radians(a + dreh)), c[1] + R * math.sin(math.radians(a + dreh))) for a in (112.5 - 45 * k for k in range(8))]


def kreis(c, r, n=36, a0=90.0):
    """geschlossener Kreis mit der Laufrichtung von Wand (Anfang im Süden, erst nach Osten)"""
    return [(c[0] + r * math.cos(math.radians(a0 - 360 * i / n)), c[1] + r * math.sin(math.radians(a0 - 360 * i / n))) for i in range(n + 1)]


def spitze(g, c, y, h, mat='CopperGreen', gold='Gold', fahne=True, yaw=0.0):
    """Laternenspitze: Knäufe, schlanker Schaft, vergoldete Kugel und Wetterfahne"""
    g.lathe(mat, c, [(.34, y), (.42, y + .15), (.30, y + .35), (.16, y + .5), (.30, y + .75), (.34, y + .95), (.22, y + 1.15), (.12, y + 1.3), (.16, y + 1.5), (.10, y + 1.7), (.05, y + h - .8)], 10, age=.4, ash=0)
    K = dict(age=0, ash=0)
    g.lathe(gold, c, [(.17 * math.sin(a), y + h - .7 - .17 * math.cos(a)) for a in np.linspace(0, math.pi, 7)], 9, **K)
    g.tube(gold, [(c[0], y + h - .6, c[1]), (c[0], y + h + .7, c[1])], .025, 5, **K)
    if fahne:
        co, si = math.cos(yaw), math.sin(yaw)
        for sg in (1, -1):
            g.poly(gold, [(c[0] + co * p, y + h + q, c[1] - si * p) for p, q in ((-.55, .05), (.35, .0), (.62, .14), (.35, .30), (-.55, .26), (-.42, .15))], n=(si * sg, 0, co * sg), **K)
