"""Bauglieder für die weltlichen Bauten der Altstadt: Kreuzstockfenster, Gitter, Türen, dorische Säulen, Ranken, Dächer mit Höfen.

Ergänzt den Baukasten der Wahrzeichen (tools/blender/landmarks/lmlib.py), gleiche Koordinaten und Vertexfarben.
Eigene Werkstoffe: GlasHaus (Fensterglas mit Räumen dahinter), Rahmen (braunrotes Fensterholz), Eisen (Gitter), Tuer (Eiche).
"""
import math
import numpy as np
import lmlib
from lmlib import *


class Geo(lmlib.Geo):
    """Baukasten mit Fensterscheiben, die ihre Maße kennen: Der Glasshader rechnet hinter jeder Scheibe einen eigenen Raum.

    UV je Scheibe: u ab Fenstermitte + 64 x Kennung, v ab Unterkante + 64 x Raumart; Farbe G = Breite / 8 m, B = Höhe / 12 m.
    Raumart (Geo.raum): 0 Büro, 1 Saal, 2 dunkler Nebenraum, 3 Wohnung oder Hotelzimmer, 4 Gastronomie oder Laden, 5 Museum,
    6 durchgehende Halle hinter einer Glaswand (u läuft über alle Scheiben weiter, sonst bekäme jede einen eigenen Raum)"""

    def __init__(self):
        super().__init__()
        self.raum = 0

    def sweep(self, mat, path, prof, w=None, plane='h', fest=False, **k):
        """wie in lmlib, dreht aber in der Wandebene Profile um, die von innen nach außen notiert sind: Ihre Normalen zeigten sonst
        ins Mauerwerk, der Rahmen erschiene von vorn als dunkle Rückseite.
        fest = Profil unverändert übernehmen, nötig bei Laibungen mit Rücklage an der Innenwand"""
        if plane == 'v' and not fest:
            p = np.asarray(prof, float)
            do = p[-1, 0] - p[0, 0]
            if abs(do) < 1e-6:
                x, y = p[:, 0], p[:, 1]
                do = 1e-7 - .5 * float((x * np.roll(y, -1) - np.roll(x, -1) * y).sum())
                do = do if do > 2e-7 else 0
            if do > 1e-6 or (do > 0 and abs(p[-1, 0] - p[0, 0]) < 1e-6):
                prof = [tuple(q) for q in p[::-1]]
        super().sweep(mat, path, prof, w=w, plane=plane, **k)

    def rect(self, w, s0, s1, y0, y1, d=0.0, *a, **k):
        """wie in lmlib, setzt aber an Wandknicken eigene Stützstellen: Die gleichmäßige Abtastung überspringt sie sonst und schneidet
        die Ecke ab, Gesimse und Dächer folgen ihr aber"""
        S = [s0]
        if len(w.p) > 2:
            x = np.linspace(s0, s1, max(1, int(math.ceil((s1 - s0) / min(w.ds, lmlib.RASTER)))) + 1)
            P = w.at(x)[0]
            A, B = P[:-1], P[1:] - P[:-1]
            for c, q in zip(w.c[1:-1], w.p[1:-1]):
                if s0 + 1e-3 < c < s1 - 1e-3:
                    r = np.clip(((q - A) * B).sum(1) / np.maximum(1e-12, (B ** 2).sum(1)), 0, 1)
                    if np.linalg.norm(A + r[:, None] * B - q, axis=1).min() > (.12 if lmlib.GROB else .03):
                        S.append(float(c))
        if len(S) == 1:
            return super().rect(w, s0, s1, y0, y1, d, *a, **k)
        for u, v in zip(S, S[1:] + [s1]):
            self.rect(w, u, v, y0, y1, d, *a, **k)                 # erneut prüfen: Das Teilstück hat andere Stützstellen

    def between(self, w, s, ya, yb, d, mat='Stone', **k):
        super().between(w, s, ya, yb, d, mat, **k)
        if mat != 'GlasHaus':
            return
        V, N, U, C, F = self.ch[(self.grp, mat)][-1]
        c, br, y0 = (U[:, 0].min() + U[:, 0].max()) / 2, np.ptp(U[:, 0]), U[:, 1].min()
        ho = np.ptp(U[:, 1])
        x, z = w.xz(c / self.uvs)
        kn = int(abs(math.sin(x * 12.9898 + z * 78.233 + y0 * 37.719)) * 43758.5453) % 128
        if self.raum != 6:
            U[:, 0] += 64.0 * kn - c
        U[:, 1] += 64.0 * self.raum - y0
        C[:, 1], C[:, 2] = min(1, br / 8), min(1, ho / 12)


FA = [(.24, 0), (.24, .07), (.17, .10), (.13, .05), (.03, .05), (.0, .02)]          # flache Fasche
FT = [(.36, 0), (.36, .12), (.29, .16), (.23, .16), (.20, .09), (.07, .09), (.04, .04), (0, .04)]      # tiefe Fasche
N0 = dict(age=0, ash=0)


def fen(g, w, s, br, y0, y1, kind='rect', dep=.42, frame=FA, cols=2, rows=2, gitter=False, ohren=False, bank=True, alt=.5, rise=None, glas='GlasHaus', holz='Rahmen', d=0.0):
    """Fenster mit Laibung, Kreuzstock, Sohlbank und auf Wunsch Gitter. Gibt die Öffnung für panel zurück"""
    o = Op(s, br, y0, y1, kind, rise)
    g.fenster(w, o, dep, d=d, frame=frame, cols=cols, rows=rows, bar=.055, rahmen=.075, glas=glas, holz=holz, age=alt, ash=0)
    # Kämpfer: der waagerechte Balken des Kreuzstocks steht vor und wirft einen Schatten
    if rows == 2 and holz and kind == 'rect':
        y = (y0 + y1) / 2
        g.box(w, o.a, o.b, y - .055, y + .055, d - dep + .02, d - dep + .10, holz, faces='ftb', **N0)
    if bank:
        a = .30 if frame else .12
        g.box(w, o.a - a, o.b + a, y0 - .20, y0, 0, .20, age=alt + .25, ash=0)
    if ohren and frame:
        f = frame[0][0]
        for q in (-1, 1):
            x = s + q * (br / 2 + f + .07)
            g.box(w, x - .09, x + .09, y1 - .28, y1 + f, 0, .09, age=alt, ash=0)
    if gitter:
        gitter_(g, w, o, d - .10)
    return o


def wangen(g, w, s0, s1, y0, y1, d0, d1, mat='Stone', faces='lr', **k):
    """nur die genannten Seitenflächen eines Quaders (box zeichnet die Vorderseite immer mit)"""
    k.pop('c', None)
    for f, s in (('l', s0), ('r', s1)):
        if f in faces:
            q = [(s, d0), (s, d1)]
            g.sweep(mat, q if f == 'l' else q[::-1], [(0, y0), (0, y1)], w=w, smooth=False, **k)
    m = max(1, int(math.ceil((s1 - s0) / w.ds)))
    for f, y, ny in (('t', y1, 1), ('b', y0, -1)):
        if f in faces:
            A, B = np.meshgrid(np.linspace(s0, s1, m + 1), [d0, d1], indexing='ij')
            N = np.zeros(A.shape + (3,))
            N[..., 1] = ny
            V, N = w.map(A, np.full(A.shape, y), B, N)
            g.grid(mat, V, N, np.stack([A, B], -1), **k)


def schacht(g, w, s0, s1, y0, y1, d0, d1, mat='Stone', **k):
    """freistehender Block mit allen vier Seiten und Deckel (box lässt die Rückseite weg, weil dort sonst eine Wand steht)"""
    g.sweep(mat, [(s0, d0), (s0, d1), (s1, d1), (s1, d0)], [(0, y0), (0, y1)], w=w, closed=True, smooth=False, **k)
    wangen(g, w, s0, s1, y0, y1, d0, d1, mat, 't', **k)


def kropf(w, vor, s0=0.0, s1=None, d=0.0):
    """Verkröpfte Grundrisslinie. lmlib lässt Wandstücke unter zwei Zentimetern weg: Reicht der Bereich nur einen Zentimeter über ein
    einzelnes Postament hinaus, fehlen dessen Seitenflächen ganz. Hier kehrt die Linie dann bis auf die Wand zurück"""
    P = lmlib.kropf(w, vor, s0, s1, d)
    e = w.L if s1 is None else s1
    if vor and P:
        v = sorted(vor)
        a, b = v[0][0] - v[0][1] / 2, v[-1][0] + v[-1][1] / 2
        if abs(s0) > 1e-6 and -1e-6 <= a - s0 <= .02:
            P = [w.xz(a, d)] + P
        if abs(e - w.L) > 1e-6 and -1e-6 <= e - b <= .02:
            P = P + [w.xz(b, d)]
    return P


def eckstueck(g, u, s, v, t, prof, d=0.0, mat='Stone', **k):
    """Gehrungsstück zwischen zwei getrennt geführten Gesimsen, die an einer Ecke stumpf enden: Ende s der Wand u, Anfang t der Wand v"""
    g.sweep(mat, [u.xz(s - .02, d), u.xz(s, d), v.xz(t + .02, d)], prof, **k)


def kappe(g, P, y, mat='Stone', **k):
    """Deckfläche über einem schmalen verkröpften Postament: Ein weit eingerücktes Profilende würde sich dort selbst überschneiden"""
    g.poly(mat, [(x, y, z) for x, z in P], n=(0, 1, 0), **k)


def lochwand(g, w, s0, s1, y0, y1, ops, **k):
    """Wandfläche mit Öffnungen in mehreren Geschossen: panel kennt nur nebeneinanderliegende, deshalb in Bänder teilen"""
    baender = []
    for o in sorted(ops, key=lambda o: o.y0):
        if baender and o.y0 < max(q.top for q in baender[-1]):
            baender[-1].append(o)
        else:
            baender.append([o])
    u = y0
    for i, b in enumerate(baender):
        v = y1 if i == len(baender) - 1 else (max(q.top for q in b) + min(q.y0 for q in baender[i + 1])) / 2
        g.panel(w, s0, s1, u, v, b, **k)
        u = v
    if not baender:
        g.panel(w, s0, s1, y0, y1, [], **k)


def gitter_(g, w, o, d, step=.135):
    alt = g.grp
    g.grp = 'nah'
    n = max(3, int(round(o.w / step)))
    for i in range(1, n):
        x = o.a + o.w * i / n
        g.box(w, x - .011, x + .011, o.y0 + .02, float(o.hi(x)) - .02, d - .011, d + .011, 'Eisen', faces='flr', **N0)
    k = max(2, int(round((o.top - o.y0) / .62)))
    for j in range(k + 1):
        y = o.y0 + .06 + (o.top - o.y0 - .12) * j / k
        h = o.half(y)
        if h > .1:
            g.box(w, o.c - h, o.c + h, y - .016, y + .016, d - .018, d + .018, 'Eisen', faces='ftb', **N0)
    g.grp = alt


def schlussstein(g, w, s, y0, y1, bo, bu, d=.22, alt=.55, mat='Stone', d0=0.0):
    """Keilstein über dem Fenster, oben breiter als unten"""
    p = [(s - bu / 2, y0), (s - bo / 2, y1), (s + bo / 2, y1), (s + bu / 2, y0)]
    g.sweep(mat, p, [(0, d0), (0, d0 + d - .03), (-.03, d0 + d)], w=w, plane='v', closed=True, age=alt, ash=0)
    m = (bo - bu) / 2 / (y1 - y0)                          # Neigung der Flanken: Stirn schließt genau an die Fase an
    b_ = lambda y: bu / 2 + m * (y - y0) - .03 * math.sqrt(1 + m * m)
    V, N = w.map(np.array([s - b_(y0 + .03), s - b_(y1 - .03), s + b_(y1 - .03), s + b_(y0 + .03)]), np.array([y0 + .03, y1 - .03, y1 - .03, y0 + .03]), np.full(4, d0 + d), np.repeat([[0, 0, 1.0]], 4, 0))
    g.add(mat, V, N, np.array(p), [(0, 1, 2), (0, 2, 3)], age=alt, ash=0)


def giebelfeld(g, w, s, y, br, h, d, alt=.5, mat='Stone'):
    V, N = w.map(np.array([s - br / 2, s + br / 2, s]), np.array([y, y, y + h]), np.full(3, d), np.repeat([[0, 0, 1.0]], 3, 0))
    g.add(mat, V, N, np.array([[0, 0], [br, 0], [br / 2, h]]), [(0, 1, 2)], age=alt, ash=0)


def dorisch(g, w, s, d, r, y0, y1, alt=.6, segs=24, trommel=1.35, teller=None):
    """toskanisch-dorische Säule: attische Basis, Halsring, Echinus, quadratische Platte"""
    hc = r * 1.05
    t = teller or r * 1.32
    g.box(w, s - r * 1.36, s + r * 1.36, y0, y0 + r * .30, d - r * 1.36, d + r * 1.36, age=alt + .1, ash=0)
    g.column((s, d), r, y0 + r * .30, y1, w=w, hb=r * .62, hc=hc, segs=segs, cap=False, trommel=trommel, age=alt, ash=1.0)
    q = r * .86
    b = y1 - hc
    g.lathe('Stone', (s, d), [(q, b), (q + .05, b + .02), (q + .05, b + .08), (q, b + .10), (q, b + .40 * hc), (q + .06, b + .43 * hc), (q + .06, b + .50 * hc),
                              (q + .10, b + .53 * hc), (r * 1.20, b + .72 * hc), (r * 1.22, b + .76 * hc)], segs, w=w, age=alt + .1, ash=0)
    g.box(w, s - t, s + t, b + .75 * hc, y1, d - t, d + t, age=alt + .15, ash=0)


def triglyphen(g, w, s0, s1, y0, y1, d, n, alt=.5):
    """dorischer Fries: Triglyphen mit Tropfenleiste, dazwischen Metopen mit Rundschild"""
    L = (s1 - s0) / n
    b = min(.62, L * .42)
    for i in range(n):
        s = s0 + L * (i + .5)
        for q in (-1, 0, 1):
            g.box(w, s + q * b / 3 - b * .12, s + q * b / 3 + b * .12, y0, y1 - .10, d, d + .09, faces='flr', c=.02, age=alt, ash=0)
        g.box(w, s - b / 2, s + b / 2, y1 - .10, y1, d, d + .11, age=alt + .1, ash=0)
        g.box(w, s - b / 2, s + b / 2, y0 - .14, y0 - .08, d, d + .09, age=alt + .1, ash=0)
    for i in range(1, n):
        g.scheibe(w, s0 + L * i, (y0 + y1) / 2 - .03, [(.26, d), (.25, d + .06), (.14, d + .04), (.08, d + .10), (0, d + .12)], 12, age=alt, ash=0)


def fuellband(g, w, s0, s1, ya, yb, d, dick=.14, mat='Stone', **k):
    """Weitstufe einer Balustrade: Die Docken entfallen, ohne Füllung schwebt der Handlauf vor dem Himmel. ya, yb = Höhen
    oder Paare für schräge Läufe"""
    ya, yb = [np.array(v if np.ndim(v) else (v, v), float) for v in (ya, yb)]
    S = np.unique(np.concatenate([[s0, s1], [c for c in w.c if s0 < c < s1]]))
    A, B = np.interp(S, (s0, s1), ya), np.interp(S, (s0, s1), yb)
    for q in (1, -1):
        V, N = w.map(np.stack([S, S], 1), np.stack([A, B], 1), np.full((len(S), 2), d + q * dick / 2), np.broadcast_to([0, 0, float(q)], (len(S), 2, 3)))
        g.grid(mat, V, N, np.stack([np.stack([S, S], 1), np.stack([A, B], 1)], -1), **k)


def konsolfries(g, w, s0, s1, y0, y1, aus, step=.62, br=.26, d=0.0, alt=.6):
    """Kragsteine unter dem Kranzgesims"""
    if lmlib.FLACH:
        return
    n = max(1, int(round((s1 - s0) / step)))
    for i in range(n):
        s = s0 + (s1 - s0) * (i + .5) / n
        if lmlib.GROB:                                            # Fernstufe: Keil
            g.sweep('Stone', [(s - br / 2, 0), (s + br / 2, 0)], [(0, y0), (aus, y0 + .30), (aus, y1)], w=w, caps=True, age=alt, ash=0)
            continue
        g.sweep('Stone', [(s - br / 2, 0), (s + br / 2, 0)], [(0, y0), (aus * .45, y0 + .02), (aus * .62, y0 + .12), (aus * .66, y0 + .26), (aus, y0 + .34), (aus, y1), (0, y1)], w=w, caps=True, base=0, age=alt, ash=0)


def ranke(g, w, s0, s1, y0, y1, d, alt=.7):
    """Rankenrelief: laufende Voluten mit Blättern (nur in der Nähe)"""
    h = y1 - y0
    n = max(1, int(round((s1 - s0) / (h * 1.15))))
    L = (s1 - s0) / n
    vor = g.grp
    g.grp = 'nah'
    for i in range(n):
        s, up = s0 + L * (i + .5), 1 if i % 2 else -1
        y = y0 + h / 2 + up * h * .08
        r = h * .30
        t = np.linspace(0, 1, 15)
        a = t * 4.2 * math.pi * .5
        rr = r * (1 - .78 * t)
        pts = [w.xz(s + rr[k] * math.cos(a[k] * up), d + .03) for k in range(15)]
        g.tube('Stone', [(p[0], y + rr[k] * math.sin(a[k] * up), p[1]) for k, p in enumerate(pts)], [h * .055 * (1 - .4 * q) for q in t], 5, age=alt, ash=0)
        g.scheibe(w, s, y, [(h * .10, d + .02), (h * .08, d + .09), (0, d + .11)], 8, age=alt, ash=0)
        # Stängel zum nächsten Kreis und zwei Blätter
        q = np.linspace(0, 1, 7)
        P = [w.xz(s + L * (.30 + .45 * u), d + .025) for u in q]
        g.tube('Stone', [(p[0], y0 + h * (.5 - up * .30 * math.cos(u * math.pi)), p[1]) for p, u in zip(P, q)], h * .045, 5, age=alt, ash=0)
        for sx in (-1, 1):
            g.scheibe(w, s + sx * L * .40, y0 + h * (.5 + .27 * up * sx), [(h * .15, d), (h * .10, d + .07), (0, d + .05)], 7, sq=(1.25, .7), age=alt, ash=0)
    g.grp = vor


def girlande(g, w, s0, s1, y, tief, d, r=.13, alt=.5):
    """Frucht- und Blattgehänge zwischen zwei Punkten"""
    n = 19
    t = np.linspace(0, 1, n)
    P = [w.xz(s0 + (s1 - s0) * u, d + r * .6) for u in t]
    R = [r * (.45 + .75 * math.sin(u * math.pi)) * (1.0 + .16 * (-1) ** k) for k, u in enumerate(t)]
    g.tube('Stone', [(p[0], y - tief * math.sin(u * math.pi), p[1]) for p, u in zip(P, t)], R, 8, age=alt, ash=0)
    for s in (s0, s1):
        g.scheibe(w, s, y, [(r * 1.1, d), (r, d + r), (0, d + r * 1.2)], 9, age=alt, ash=0)
        x, z = w.xz(s, d + r * .6)
        g.tube('Stone', [(x, y, z), (x, y - tief * .7, z), (x, y - tief * 1.3, z)], [r * .5, r * .75, r * .2], 6, age=alt, ash=0)


def tuer(g, w, s, br, y0, y1, d, fluegel=2, reihen=3, mat='Tuer', stab=True):
    """Holztür: Flügel mit Rahmen, Kassetten und Schlagleiste"""
    g.rect(w, s - br / 2 - .02, s + br / 2 + .02, y0, y1 + .02, d, mat, **N0)          # greift in die Leibung, sonst Haarritze am Gewände
    if d < -.02:                                         # Schwelle: Leibungen sind unten offen, davor sah man unter dem Türblatt hindurch
        g.box(w, s - br / 2 - .02, s + br / 2 + .02, y0 - .30, y0 + .012, d - .03, 0, faces='ft', age=.7, ash=0)
    b = br / fluegel
    for f in range(fluegel):
        a = s - br / 2 + b * f
        H = y1 - y0
        z = [0, .30, .62, 1] if reihen == 3 else np.linspace(0, 1, reihen + 1)
        for i in range(reihen):
            u, o = y0 + H * z[i] + .11, y0 + H * z[i + 1] - .09
            q = [(a + .12, u), (a + .12, o), (a + b - .12, o), (a + b - .12, u)]
            g.sweep(mat, q, [(0, d), (0, d + .05), (-.05, d + .02), (-.10, d + .02), (-.16, d + .06)], w=w, plane='v', closed=True, **N0)
            g.rect(w, a + .28, a + b - .28, u + .16, o - .16, d + .06, mat, **N0)
    if stab and fluegel == 2:
        g.box(w, s - .045, s + .045, y0, y1, d, d + .10, mat, faces='flr', **N0)
    for q in (-.16, .16) if fluegel == 2 else (br / 2 - .10,):
        g.scheibe(w, s + q, y0 + 1.05, [(.045, d + .02), (.045, d + .10), (0, d + .13)], 8, 'Messing', **N0)


def rohr(g, w, s, y0, y1, d=.12, r=.065, mat='Zink'):
    """Regenfallrohr mit Rinnenkasten und Schellen"""
    x, z = w.xz(s, d)
    g.tube(mat, [(x, y, z) for y in np.linspace(y0, y1, 4)], r, 7, **N0)
    g.box(w, s - .17, s + .17, y1 - .1, y1 + .32, d - .12, d + .17, mat, **N0)
    vor = g.grp
    g.grp = 'nah'
    y = y0 + .8
    while y < y1:
        g.lathe(mat, (x, z), [(r + .012, y), (r + .012, y + .05)], 7, **N0)
        y += 2.4
    g.grp = vor


def flaeche2(P):
    return sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in range(len(P))) / 2


def mit_loechern(ring, loecher):
    """Vieleck mit Löchern zu einem einfachen Vieleck auftrennen (Brücke zum nächsten sichtbaren Eckpunkt)"""
    P = list(ring) if flaeche2(ring) > 0 else list(ring)[::-1]
    rest = [list(l) if flaeche2(l) < 0 else list(l)[::-1] for l in loecher]

    def schnitt(a, b, c, d):
        def o(p, q, r):
            return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
        return o(a, b, c) * o(a, b, d) < -1e-12 and o(c, d, a) * o(c, d, b) < -1e-12
    while rest:
        best = None
        for li, l in enumerate(rest):
            for j, q in enumerate(l):
                for i, p in enumerate(P):
                    e = math.hypot(p[0] - q[0], p[1] - q[1])
                    if best and e >= best[0]:
                        continue
                    if any(schnitt(p, q, X[k], X[(k + 1) % len(X)]) for X in [P] + rest for k in range(len(X))):
                        continue
                    best = (e, li, j, i)
        _, li, j, i = best
        l = rest.pop(li)
        P = P[:i + 1] + l[j:] + l[:j + 1] + P[i:]
    return P


def deck(g, mat, ring, y, loecher=(), **k):
    P = mit_loechern(ring, loecher)
    g.poly(mat, [(x, y, z) for x, z in P], n=(0, 1, 0), **k)


def hof(g, ring, y0, y1, reihen, mat='Putz', alt=.35, step=3.4):
    """Lichthof: Wände nach innen mit einfachen Fenstern, dunkler Boden"""
    R = list(ring) if flaeche2(ring) > 0 else list(ring)[::-1]             # Umlauf so, dass die Wände in den Hof schauen
    for i in range(len(R)):
        w = Wand([R[i], R[(i + 1) % len(R)]])
        n = int(w.L / step)
        x = [w.L * (k + .5) / n for k in range(n)] if n else []
        y = y0
        for r0, r1 in reihen:
            ops = [Op(s, 1.35, r0, r1) for s in x]
            for o in ops:
                g.fenster(w, o, .25, glas='GlasHaus', cols=1 if lmlib.GROB else 2, rows=1 if lmlib.GROB else 2, bar=.06, holz='Rahmen', age=alt, ash=0)
            m = r1 + .6
            g.panel(w, 0, w.L, y, m, ops, mat=mat, age=alt, ash=0)
            y = m
        g.rect(w, 0, w.L, y, y1, 0, mat, age=alt, ash=0)
    g.poly('Stone', [(x, y0, z) for x, z in R], n=(0, 1, 0), age=.8, ash=0)


def gehrung(P, d):
    """geschlossenen Umriss um d nach außen versetzen (Laufrichtung wie bei Wand)"""
    n = len(P)
    out = []
    for i in range(n):
        a, b, c = map(np.array, (P[i - 1], P[i], P[(i + 1) % n]))
        t0, t1 = (b - a) / np.linalg.norm(b - a), (c - b) / np.linalg.norm(c - b)
        n0, n1 = np.array([-t0[1], t0[0]]), np.array([-t1[1], t1[0]])
        m = (n0 + n1) / max(.2, 1 + n0 @ n1)
        q = b + m * d
        out.append((float(q[0]), float(q[1])))
    return out


def marke(g):
    """Stand der Geometrie: heben(…, ab=marke) wirkt nur auf später Gebautes"""
    return {k: len(L) for k, L in g.ch.items()}, len(g.inst), len(g.col)


def heben(g, stufen, oy=0.0, ab=None):
    """Hebt fertige Bauteile auf vermessene Höhen. stufen = [(Höhe im Bauplan, Verschiebung)], dazwischen linear, außerhalb gleichbleibend.

    Die Höhen der Baupläne stammen aus Fotos, deren Maßstab an den Firsten des Stadtmodells hing. Diese Firste liegen bei einigen Häusern
    bis zu zwei Meter neben der Befliegung (amtliches Oberflächenmodell, 1 m). Der Fehler wächst mit der Höhe, deshalb wird gestreckt und
    nicht verschoben: Sockel, Treppen und Terrassen bleiben auf dem Gelände. Knicke nur an Traufen und Firsten setzen, damit Dachflächen eben
    bleiben. Mit den berichtigten Firsten gehen die Kameralösungen ohne senkrechte Verzerrung auf (Rathaus: 1,00 statt 1,05)."""
    X, S = np.array([q[0] for q in stufen], float), np.array([q[1] for q in stufen], float)
    neu = lambda y: y + np.interp(np.asarray(y, float) + oy, X, S)
    k = np.concatenate([[1.0], 1 + np.diff(S) / np.diff(X), [1.0]])
    assert (k > .5).all(), 'Höhen dürfen sich nicht überkreuzen'
    if isinstance(g, list):
        return [((p[0], float(neu(p[1])), p[2]), *rest) for p, *rest in g]
    ab = ab or ({}, 0, 0)
    for q, L in g.ch.items():
        for i in range(ab[0].get(q, 0), len(L)):
            V, N, U, C, F = L[i]
            V, N = V.copy(), N.copy()
            N[:, 1] /= k[np.searchsorted(X, V[:, 1] + oy)]
            N /= np.maximum(1e-9, np.linalg.norm(N, axis=1, keepdims=True))
            V[:, 1] = neu(V[:, 1])
            L[i] = (V, N, U, C, F)
    g.inst[ab[1]:] = [(q[0], (q[1][0], float(neu(q[1][1])), q[1][2]), *q[2:]) for q in g.inst[ab[1]:]]
    g.col[ab[2]:] = [(p[0], float(neu(p[1])), p[2]) for p in g.col[ab[2]:]]
    return g


def umfaerben(g, alt, neu):
    """tauscht einen Werkstoff im ganzen Modell, etwa für Dächer, die neu gedeckt sind"""
    if alt == neu:                                                  # sonst würfe pop() die eben geholte Liste weg
        return g
    for gr, m in [q for q in g.ch if q[1] == alt]:
        g.ch.setdefault((gr, neu), []).extend(g.ch.pop((gr, m)))
    return g


def gehoben(stufen, oy=0.0):
    """Schmückt bau() und strahler() eines Bauplans mit heben()"""
    return lambda f: lambda *a, **kw: heben(f(*a, **kw), stufen, oy)
