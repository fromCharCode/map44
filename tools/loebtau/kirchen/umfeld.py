"""Bauteile für Höfe und Einfriedungen: Mauern, Zäune, Tore und Treppen, die dem Gelände der Kachel folgen.

Alle Lagen in Spielkoordinaten (x nach Osten, z nach Süden), die Bauskripte rechnen über Ort auf die Modellnull um. Geländehöhen kommen
aus denselben Kacheldaten, die das Spiel lädt.
"""
import os
import numpy as np
from putzbau import *

DATEN = os.path.expanduser("~/Library/Application Support/Godot/app_userdata/Dresden/data/tiles/")
W = dict(ash=0, age=.45)
F = dict(ash=1, age=.45)
_gelaende = {}


def gelaende(x, z):
    """Höhe über base_height wie Terrain.height_at, zwischen den Rasterpunkten linear"""
    ek, nk = math.floor((x + 411000) / 2000) * 2, math.floor((5656200 - z) / 2000) * 2
    k = "%d_%d" % (ek, nk)
    if k not in _gelaende:
        _gelaende[k] = np.fromfile(DATEN + k + "/terrain.f32", "<f4").reshape(2000, 2000)
    H = _gelaende[k]
    u, v = x + 411000 - ek * 1000 - .5, z - (5656200 - (nk + 2) * 1000) - .5
    i, j = min(max(int(u), 0), 1998), min(max(int(v), 0), 1998)
    a, b = u - i, v - j
    return float((H[j, i] * (1 - a) + H[j, i + 1] * a) * (1 - b) + (H[j + 1, i] * (1 - a) + H[j + 1, i + 1] * a) * b)


class Ort:
    """rechnet Spielkoordinaten auf ein ungedrehtes Modell mit Nullpunkt (x, z) in Höhe y um"""

    def __init__(self, x, z, y):
        self.x, self.z, self.y = x, z, y

    def p(self, q):
        return (q[0] - self.x, q[1] - self.z)

    def h(self, q):
        return gelaende(q[0], q[1]) - self.y

    def tief(self, a, b, n=5):
        return min(self.h((a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n)) for i in range(n + 1))

    def hoch(self, a, b, n=5):
        return max(self.h((a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n)) for i in range(n + 1))


def teilen(P, schritt):
    """Linie in gleich lange Stücke von höchstens schritt teilen: [(a, b), ...]"""
    aus = []
    for a, b in zip(P[:-1], P[1:]):
        a, b = np.array(a, float), np.array(b, float)
        n = max(1, int(math.ceil(np.linalg.norm(b - a) / schritt)))
        aus += [(tuple(a + (b - a) * i / n), tuple(a + (b - a) * (i + 1) / n)) for i in range(n)]
    return aus


def viereck(g, mat, A, B, C, D, uv, **k):
    """beliebiges Viereck im Raum (Reihenfolge egal gegen den Uhrzeigersinn von außen), uv je Ecke"""
    P = np.array([A, B, C, D], float)
    n = np.cross(P[1] - P[0], P[2] - P[0])
    n = n / (np.linalg.norm(n) + 1e-12)
    g.add(mat, P, np.repeat(n[None], 4, 0), np.array(uv, float), np.array([[0, 1, 2], [0, 2, 3]]), **k)


def mauer(g, o, P, h, d=.40, mat='MauerAnnen', kappe='KappeHell', ueber=.05, stark=.09, schritt=3.0, treppen=False, fest=True, k=F, tief=.45):
    """Mauer entlang P auf dem Gelände; die Krone folgt dem Hang (treppen: sie bleibt je Stück waagerecht); tief: Gründung unter dem Boden"""
    lauf = 0.0
    S = teilen(P, schritt)
    for a, b in S:
        pa, pb = np.array(o.p(a)), np.array(o.p(b))
        L = np.linalg.norm(pb - pa)
        t = (pb - pa) / L
        n = np.array([-t[1], t[0]])
        ha, hb = o.h(a), o.h(b)
        if treppen:
            ha = hb = o.hoch(a, b)
        fu = min(o.tief(a, b), ha, hb) - tief
        ya, yb = ha + h, hb + h
        for e in (1, -1):
            q0, q1 = (pa, pb) if e > 0 else (pb, pa)
            y0, y1 = (ya, yb) if e > 0 else (yb, ya)
            u0, u1 = (lauf, lauf + L) if e > 0 else (-lauf - L, -lauf)
            c, e_ = q0 + n * e * d / 2, q1 + n * e * d / 2
            viereck(g, mat, (c[0], fu, c[1]), (e_[0], fu, e_[1]), (e_[0], y1, e_[1]), (c[0], y0, c[1]), [(u0, fu), (u1, fu), (u1, y1), (u0, y0)], **k)
            if kappe:
                r = d / 2 + ueber
                c, e_ = q0 + n * e * r, q1 + n * e * r
                m0, m1 = q0, q1
                viereck(g, kappe, (c[0], y0, c[1]), (e_[0], y1, e_[1]), (e_[0], y1 + stark * .7, e_[1]), (c[0], y0 + stark * .7, c[1]), [(u0, 0), (u1, 0), (u1, .07), (u0, .07)], **W)
                viereck(g, kappe, (c[0], y0 + stark * .7, c[1]), (e_[0], y1 + stark * .7, e_[1]), (m1[0], y1 + stark * 1.5, m1[1]), (m0[0], y0 + stark * 1.5, m0[1]), [(u0, 0), (u1, 0), (u1, .3), (u0, .3)], **W)
                i0, i1 = q0 + n * e * (d / 2 - .02), q1 + n * e * (d / 2 - .02)
                viereck(g, kappe, (i0[0], y0, i0[1]), (i1[0], y1, i1[1]), (e_[0], y1, e_[1]), (c[0], y0, c[1]), [(u0, 0), (u1, 0), (u1, .05), (u0, .05)], ash=0, age=.7)
            else:
                viereck(g, mat, (c[0], y0, c[1]), (e_[0], y1, e_[1]), (q1[0], y1, q1[1]), (q0[0], y0, q0[1]), [(u0, 0), (u1, 0), (u1, .2), (u0, .2)], **W)
        if fest and not lmlib.GROB:
            r = n * d / 2
            g.kol([tuple(pa + r), tuple(pb + r), tuple(pb - r), tuple(pa - r)], fu, max(ya, yb))
        lauf += L
    for a, b in ((P[1], P[0]), (P[-2], P[-1])):              # Stirnseiten
        pa, pb = np.array(o.p(a)), np.array(o.p(b))
        t = (pb - pa) / np.linalg.norm(pb - pa)
        n = np.array([-t[1], t[0]])
        w = Wand([tuple(pb + n * d / 2), tuple(pb - n * d / 2)])
        if np.dot(w.n[0], t) < 0:
            w = Wand([tuple(pb - n * d / 2), tuple(pb + n * d / 2)])
        g.rect(w, 0, w.L, o.h(b) - tief, o.h(b) + h, 0, mat, **k)
        if kappe:
            v = Wand([w.xz(-ueber, ueber), w.xz(w.L + ueber, ueber)])
            m = v.L / 2
            flaeche(g, v, [(0, o.h(b) + h), (v.L, o.h(b) + h), (v.L, o.h(b) + h + stark * .7), (m, o.h(b) + h + stark * 1.5), (0, o.h(b) + h + stark * .7)], 0, kappe, **W)


def pfeiler(g, o, q, b, h, t=None, mat='MauerAnnen', kappe='KappeHell', dreh=0.0, ueber=.05, spitz=.10, y=None, fest=True):
    """viereckiger Pfeiler mit Abdeckplatte; dreh in Grad um die Senkrechte"""
    t = t or b
    x, z = o.p(q)
    y0 = o.h(q) if y is None else y
    a = math.radians(dreh)
    R = np.array([[math.cos(a), math.sin(a)], [-math.sin(a), math.cos(a)]])
    ring = lambda e: [tuple(np.array([sx * (b / 2 + e), sz * (t / 2 + e)]) @ R + [x, z]) for sx, sz in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
    for w in seiten(ring(0)):
        g.rect(w, 0, w.L, y0 - .5, y0 + h, 0, mat, **F)
    if kappe:
        g.sweep(kappe, ring(0), [(-.02, y0 + h), (ueber, y0 + h), (ueber, y0 + h + .08), (-min(b, t) * .5 + .01, y0 + h + .08 + spitz)], closed=True, smooth=False, **W)
    else:
        g.poly(mat, [(px, y0 + h, pz) for px, pz in ring(0)], n=(0, 1, 0), **W)
    if fest and not lmlib.GROB:
        g.kol(ring(0), y0 - .5, y0 + h)


def stabfeld(g, o, a, b, h, y=None, unten=.10, teil=.125, stab=.007, mat='EisenDunkel', rahmen=.018, pfosten=False, zier=False):
    """Gitterfeld aus senkrechten Stäben zwischen zwei Gurten von a nach b"""
    pa, pb = np.array(o.p(a)), np.array(o.p(b))
    L = np.linalg.norm(pb - pa)
    ya, yb = (o.h(a), o.h(b)) if y is None else (y, y)
    k = dict(ash=0, age=.4)
    lage = lambda f, e: (pa[0] + (pb[0] - pa[0]) * f, ya + (yb - ya) * f + e, pa[1] + (pb[1] - pa[1]) * f)
    for e in (unten, h):
        g.tube(mat, [lage(0, e), lage(1, e)], rahmen, 4, **k)
    if pfosten:
        for f in (0, 1):
            g.tube(mat, [lage(f, 0), lage(f, h + .04)], .03, 6, **k)
    if lmlib.GROB:
        return
    gr, g.grp = g.grp, 'nah'
    n = max(1, int(round(L / teil)))
    for i in range(1, n):
        g.tube(mat, [lage(i / n, unten), lage(i / n, h + (.08 if zier else 0))], stab, 4, **k)
    g.grp = gr


def lattenzaun(g, o, P, h, latte=.055, luecke=.05, feld=2.4, mat='LattenGrau', pfosten='PfostenZaun', pb=.16, ph=.12, pfahl=True):
    """senkrechte Latten auf zwei Riegeln, dazwischen Pfosten"""
    for a, b in teilen(P, feld):
        pa, pb_ = np.array(o.p(a)), np.array(o.p(b))
        L = np.linalg.norm(pb_ - pa)
        t = (pb_ - pa) / L
        n = np.array([-t[1], t[0]])
        ha, hb = o.h(a), o.h(b)
        lage = lambda s, d, e: (pa[0] + t[0] * s + n[0] * d, ha + (hb - ha) * s / L + e, pa[1] + t[1] * s + n[1] * d)
        if pfahl:
            pfeiler(g, o, a, pb, h + ph, mat=pfosten, kappe=None, dreh=math.degrees(math.atan2(-t[1], t[0])), fest=False)
        if lmlib.GROB:
            for e in (1, -1):                                # Fernstufe: ein Band mit dem Mittelton
                A, B = (0, L) if e > 0 else (L, 0)
                viereck(g, mat, lage(A, .02 * e, .08), lage(B, .02 * e, .08), lage(B, .02 * e, h * .9), lage(A, .02 * e, h * .9), [(0, 0), (L, 0), (L, h), (0, h)], **W)
            continue
        for e in (h * .22, h * .78):                         # Riegel hinter den Latten
            for d0, d1, q0, q1 in ((-.045, -.045, -.035, .035), (-.045, 0, .035, .035)):
                viereck(g, mat, lage(L, d0, e + q0), lage(0, d0, e + q0), lage(0, d1, e + q1), lage(L, d1, e + q1), [(0, 0), (L, 0), (L, .07), (0, .07)], **W)
        gr, g.grp = g.grp, 'nah'
        m = max(1, int(L / (latte + luecke)))
        for i in range(m):
            s = (i + .5) * L / m
            w = .5 * latte
            top = h + .02 * math.sin(i * 12.9898 + pa[0]) - .02
            v = dict(ash=0, age=.35 + .3 * (.5 + .5 * math.sin(i * 7.31 + pa[1])))
            for d, q in ((.018, 1), (0, -1)):
                A, B = (s - w, s + w) if q > 0 else (s + w, s - w)
                viereck(g, mat, lage(A, d, .06), lage(B, d, .06), lage(B, d, top), lage(A, d, top), [(A, 0), (B, 0), (B, top), (A, top)], **v)
        g.grp = gr
        if not lmlib.GROB:
            r = n * .05
            g.kol([tuple(pa + r), tuple(pb_ + r), tuple(pb_ - r), tuple(pa - r)], min(ha, hb) - .2, max(ha, hb) + h)


def fluegel(g, o, q, richt, br, h, y=None, unten=.08, mat='EisenDunkel', blech=0.0, zier=False, teil=.12):
    """Torflügel ab Angel q in Richtung richt (Grad, 0 = Osten, 90 = Süden)"""
    a = math.radians(richt)
    e = (q[0] + math.cos(a) * br, q[1] + math.sin(a) * br)
    y0 = o.h(q) if y is None else y
    stabfeld(g, o, q, e, h, y=y0, unten=unten, teil=teil, mat=mat, pfosten=True, zier=zier)
    if blech:
        for A, B in ((q, e), (e, q)):
            w = Wand([o.p(A), o.p(B)])
            g.rect(w, .03, w.L - .03, y0 + unten, y0 + blech, .004, mat, **W)
    if not lmlib.GROB:
        w = Wand([o.p(q), o.p(e)])
        g.kol([w.xz(0, .03), w.xz(w.L, .03), w.xz(w.L, -.03), w.xz(0, -.03)], y0, y0 + h)


def stufen(g, o, a, b, tiefe, y0, y1, n, mat='StufenGranit'):
    """n Stufen von Höhe y0 (Vorderkante a-b) auf y1, ansteigend nach links von a nach b gesehen (Seite der Wandnormalen abgewandt)"""
    w = Wand([o.p(a), o.p(b)])
    dh = (y1 - y0) / n
    for i in range(n):
        g.box(w, 0, w.L, y0 + dh * i - (.6 if i == 0 else .02), y0 + dh * (i + 1), -tiefe / n * (i + 1) - .02, -tiefe / n * i, mat, faces='flrt', **W)
    if not lmlib.GROB:
        q = [w.xz(0, 0), w.xz(w.L, 0), w.xz(w.L, -tiefe), w.xz(0, -tiefe)]
        V = [(q[0][0], y0, q[0][1]), (q[1][0], y0, q[1][1]), (q[2][0], y1, q[2][1]), (q[3][0], y1, q[3][1])]
        g.col += [V[0], V[1], V[2], V[0], V[2], V[3]]


def kreuz_frei(g, x, y, z, h, arm, hoehe_arm, b, t, mat, richt=0.0, doppelt=False):
    """freistehendes Kreuz; richt = Richtung des Querbalkens (Grad, 0 = Osten); h und hoehe_arm über y"""
    a = math.radians(richt)
    c, s = math.cos(a), math.sin(a)
    w = Wand([(x - c * arm / 2, z - s * arm / 2), (x + c * arm / 2, z + s * arm / 2)])
    m = w.L / 2
    if doppelt:                                              # zwei Stiele, die den Querbalken in die Zange nehmen
        for d in (-1, 1):
            g.box(w, m - b / 2, m + b / 2, y - .5, y + h, d * t - t / 2, d * t + t / 2, mat, faces='flrt', **W)
            r = Wand([w.xz(w.L, d * t - t / 2), w.xz(0, d * t - t / 2)])
            g.rect(r, m - b / 2, m + b / 2, y - .5, y + h, 0, mat, **W)
    else:
        for v in seiten([w.xz(m - b / 2, t / 2), w.xz(m + b / 2, t / 2), w.xz(m + b / 2, -t / 2), w.xz(m - b / 2, -t / 2)]):
            g.rect(v, 0, v.L, y - .5, y + h, 0, mat, **W)
        g.poly(mat, [(p[0], y + h, p[1]) for p in (w.xz(m - b / 2, t / 2), w.xz(m + b / 2, t / 2), w.xz(m + b / 2, -t / 2), w.xz(m - b / 2, -t / 2))], n=(0, 1, 0), **W)
    q = [w.xz(0, t / 2), w.xz(w.L, t / 2), w.xz(w.L, -t / 2), w.xz(0, -t / 2)]
    for v in seiten(q):
        g.rect(v, 0, v.L, y + hoehe_arm - b / 2, y + hoehe_arm + b / 2, 0, mat, **W)
    for yy, ny in ((y + hoehe_arm + b / 2, 1), (y + hoehe_arm - b / 2, -1)):
        g.poly(mat, [(p[0], yy, p[1]) for p in q], n=(0, ny, 0), **W)
    if not lmlib.GROB:
        g.kol([w.xz(m - b, t), w.xz(m + b, t), w.xz(m + b, -t), w.xz(m - b, -t)], y - .5, y + h)


def schaukasten(g, o, q, br, h, dreh, y=None, fuss=.85, mat='EisenGrau', aushang='AushangHell'):
    """Schaukasten auf zwei Stützen, Aushänge unleserlich; dreh = Richtung der Vorderseite (Grad, 90 = Süden)"""
    a = math.radians(dreh)
    n = np.array([math.cos(a), math.sin(a)])
    t = np.array([n[1], -n[0]])
    c = np.array(o.p(q))
    w = Wand([tuple(c - t * br / 2), tuple(c + t * br / 2)])
    y0 = o.h(q) if y is None else y
    for s in (.03, w.L - .03):
        g.box(w, s - .03, s + .03, y0 - .3, y0 + fuss + h, -.03, .03, mat, faces='flrt', **W)
        r = Wand([w.xz(s + .03, -.03), w.xz(s - .03, -.03)])
        g.rect(r, 0, r.L, y0 - .3, y0 + fuss + h, 0, mat, **W)
    r = Wand([w.xz(w.L, -.05), w.xz(0, -.05)])
    g.rect(r, 0, w.L, y0 + fuss, y0 + fuss + h, 0, mat, **W)
    g.box(w, 0, w.L, y0 + fuss, y0 + fuss + h, -.05, .05, mat, faces='flrtb', **W)
    g.rect(w, .05, w.L - .05, y0 + fuss + .05, y0 + fuss + h - .05, .052, aushang, **W)
    if not lmlib.GROB:
        R = np.random.RandomState(int(abs(q[0]) * 10))
        s = .10
        while s < w.L - .28:
            b, hh = R.uniform(.18, .24), R.uniform(.26, .33)
            yy = y0 + fuss + .10 + R.uniform(0, max(.02, h - .22 - hh))
            g.rect(w, s, min(s + b, w.L - .08), yy, yy + hh, .054, ('BlattGelb', 'BlattBlau', 'BlattGrau')[R.randint(3)], **W)
            s += b + R.uniform(.03, .10)
        g.kol([w.xz(0, .06), w.xz(w.L, .06), w.xz(w.L, -.06), w.xz(0, -.06)], y0, y0 + fuss + h)


# Druckbuchstaben als Strichzüge im Feld 0..1 (Breite) mal 0..1 (Höhe)
BUCHSTABEN = {
    'A': [[(0, 0), (.5, 1), (1, 0)], [(.2, .36), (.8, .36)]], 'N': [[(0, 0), (0, 1), (1, 0), (1, 1)]], 'E': [[(1, 0), (0, 0), (0, 1), (1, 1)], [(0, .52), (.85, .52)]],
    'F': [[(0, 0), (0, 1), (1, 1)], [(0, .52), (.85, .52)]], 'R': [[(0, 0), (0, 1), (.75, 1), (1, .84), (1, .66), (.75, .5), (0, .5)], [(.55, .5), (1, 0)]], 'I': [[(.5, 0), (.5, 1)]],
    'D': [[(0, 0), (0, 1), (.62, 1), (1, .72), (1, .28), (.62, 0), (0, 0)]], 'H': [[(0, 0), (0, 1)], [(1, 0), (1, 1)], [(0, .52), (1, .52)]],
    'O': [[(.3, 0), (0, .25), (0, .75), (.3, 1), (.7, 1), (1, .75), (1, .25), (.7, 0), (.3, 0)]]}


def schrift(g, w, text, s, y, h, breite=.62, luecke=.32, strich=.13, d=.0, tief=.03, mat='EisenDunkel'):
    """aufgesetzte Metallbuchstaben an Wand w ab s; liefert das Ende"""
    if lmlib.GROB:
        return s
    gr, g.grp = g.grp, 'nah'
    r = strich * h / 2
    for c in text:
        b = h * (breite if c != 'I' else .16)
        for zug in BUCHSTABEN[c]:
            for p, q in zip(zug[:-1], zug[1:]):
                A, B = np.array([s + p[0] * b, y + p[1] * h]), np.array([s + q[0] * b, y + q[1] * h])
                t = (B - A) / np.linalg.norm(B - A)
                A, B = A - t * r, B + t * r
                m = np.array([-t[1], t[0]]) * r
                P = [tuple(A - m), tuple(B - m), tuple(B + m), tuple(A + m)]
                flaeche(g, w, P, d + tief, mat, **W)
                g.sweep(mat, P[::-1], [(0, d), (0, d + tief)], w=w, plane='v', closed=True, smooth=False, **W)
        s += b + h * luecke
    g.grp = gr
    return s


def beet(g, o, P, h=.10, b=.10, stein='KanteStein', erde='MulchDunkel'):
    """Beet mit Steinkante, folgt dem Hang; P geschlossener Ring aus vier Ecken in Spielkoordinaten"""
    Q = [o.p(q) for q in P]
    if sum(Q[i][0] * Q[(i + 1) % 4][1] - Q[(i + 1) % 4][0] * Q[i][1] for i in range(4)) > 0:
        P, Q = P[::-1], Q[::-1]
    mauer(g, o, list(P) + [P[0]], h, b, stein, None, schritt=2.5, fest=False, k=W)
    A, B, C, D = [np.array(q, float) for q in P]
    if np.linalg.norm(B - A) < np.linalg.norm(C - B):        # lange Seite A-B, die Erde folgt in Stücken dem Boden
        A, B, C, D = B, C, D, A
    n = max(1, int(np.linalg.norm(B - A) / .9))
    y = lambda q, e: max(o.h(tuple(q)) + .05, e + h - .05)
    R = []
    for i in range(n + 1):
        u, v = A + (B - A) * i / n, D + (C - D) * i / n
        eu, ev = [o.h(tuple(p)) + (o.h(tuple(q)) - o.h(tuple(p))) * i / n for p, q in ((A, B), (D, C))]
        R.append([(o.p(q)[0], y(q, eu + (ev - eu) * f), o.p(q)[1]) for f in (0, .5, 1) for q in (u + (v - u) * f,)])
    for r, s in zip(R[:-1], R[1:]):
        for j in (0, 1):
            V = [r[j], s[j], s[j + 1], r[j + 1]]
            if np.cross(np.subtract(V[1], V[0]), np.subtract(V[2], V[0]))[1] < 0:
                V = V[::-1]
            viereck(g, erde, *V, [(p[0], p[2]) for p in V], ash=0, age=.5)


def laterne(g, o, q, h=3.6, mat='EisenDunkel'):
    """gusseiserner Mast mit sechseckiger Laterne"""
    x, z = o.p(q)
    y = o.h(q)
    g.lathe(mat, (x, z), [(.16, y - .2), (.16, y + .10), (.11, y + .18), (.11, y + .75), (.13, y + .80), (.065, y + .92), (.05, y + h - .95), (.09, y + h - .90), (.05, y + h - .84), (.05, y + h - .72)], 10, ash=0, age=.4)
    s = lambda r: [(x + r * math.sin(math.radians(60 * i)), z + r * math.cos(math.radians(60 * i))) for i in range(6)]
    for (r0, y0), (r1, y1), m in (((.05, -.72), (.13, -.66), mat), ((.13, -.66), (.22, -.24), 'Milchglas'), ((.27, -.24), (.27, -.20), mat), ((.27, -.20), (.07, -.02), mat), ((.07, -.02), (.02, .08), mat)):
        A, B = s(r0), s(r1)
        for i in range(6):
            j = (i + 1) % 6
            viereck(g, m, (A[i][0], y + h + y0, A[i][1]), (A[j][0], y + h + y0, A[j][1]), (B[j][0], y + h + y1, B[j][1]), (B[i][0], y + h + y1, B[i][1]), [(0, 0), (.2, 0), (.2, .3), (0, .3)], ash=0, age=.4)
    if not lmlib.GROB:
        A, B = s(.135), s(.225)
        for i in range(6):
            g.tube(mat, [(A[i][0], y + h - .66, A[i][1]), (B[i][0], y + h - .24, B[i][1])], .010, 4, ash=0, age=.4)
        g.kol(quadrat(x, z, .1, .1), y, y + h)


def kuebel(g, o, q, br, ti, h, dreh, mat='KuebelBeton', erde='MulchDunkel'):
    """rechteckiger Pflanzkübel aus Beton, unten eingezogen"""
    x, z = o.p(q)
    y = max(o.h(q), o.h((q[0] + .4, q[1])), o.h((q[0] - .4, q[1])))
    a = math.radians(dreh)
    c, s = math.cos(a), math.sin(a)
    ring = [(x + c * sx * br / 2 - s * sz * ti / 2, z + s * sx * br / 2 + c * sz * ti / 2) for sx, sz in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
    g.sweep(mat, ring, [(-.12, y - .15), (-.12, y + .05), (-.02, y + .08), (0, y + h - .10), (.03, y + h - .10), (.03, y + h), (-.07, y + h), (-.07, y + h - .06)], closed=True, smooth=False, ash=0, age=.5)
    i = [(x + c * sx * (br / 2 - .06) - s * sz * (ti / 2 - .06), z + s * sx * (br / 2 - .06) + c * sz * (ti / 2 - .06)) for sx, sz in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
    g.poly(erde, [(p[0], y + h - .05, p[1]) for p in i], n=(0, 1, 0), ash=0, age=.5)
    if not lmlib.GROB:
        g.kol(ring, y, y + h)


def gelaender(g, o, P, h=1.0, gurte=(.35, .68, 1.0), feld=1.8, y=None, mat='EisenGrau', r=.02):
    """Stahlgeländer mit waagerechten Gurten; y = Höhen je Punkt, sonst Gelände"""
    Y = [o.h(q) for q in P] if y is None else y
    for (a, ya), (b, yb) in zip(list(zip(P, Y))[:-1], list(zip(P, Y))[1:]):
        pa, pb = np.array(o.p(a)), np.array(o.p(b))
        n = max(1, int(round(np.linalg.norm(pb - pa) / feld)))
        lage = lambda f, e: (pa[0] + (pb[0] - pa[0]) * f, ya + (yb - ya) * f + e, pa[1] + (pb[1] - pa[1]) * f)
        for e in gurte:
            g.tube(mat, [lage(0, e * h), lage(1, e * h)], r if e == 1 else r * .55, 6, ash=0, age=.4)
        for i in range(n + 1):
            g.tube(mat, [lage(i / n, -.15), lage(i / n, h)], r * .9, 6, ash=0, age=.4)
        if not lmlib.GROB:
            t = (pb - pa) / np.linalg.norm(pb - pa)
            m = np.array([-t[1], t[0]]) * .03
            g.kol([tuple(pa + m), tuple(pb + m), tuple(pb - m), tuple(pa - m)], min(ya, yb), max(ya, yb) + h)


def quader(g, c, y, masse, dreh, neig, mat, rng, k=None):
    """liegender Werkstein mit gebrochenen Kanten: c Mitte im Grundriss, masse (Länge, Höhe, Breite)"""
    L, H, B = masse
    a, n = math.radians(dreh), math.radians(neig)
    E = np.array([[-1, 0, 1], [1, 0, 1], [1, 0, -1], [-1, 0, -1], [-1, 1, 1], [1, 1, 1], [1, 1, -1], [-1, 1, -1]], float) * [L / 2, H, B / 2]
    E += rng.uniform(-.035, .035, E.shape) * [1, 1, 1]
    Rz = np.array([[math.cos(n), -math.sin(n), 0], [math.sin(n), math.cos(n), 0], [0, 0, 1]])
    Ry = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]])
    E = E @ Rz.T @ Ry.T
    E += [c[0], y - E[:, 1].min(), c[1]]
    for f, (l, h_) in (((0, 1, 5, 4), (L, H)), ((1, 2, 6, 5), (B, H)), ((2, 3, 7, 6), (L, H)), ((3, 0, 4, 7), (B, H)), ((4, 5, 6, 7), (L, B))):
        viereck(g, mat, *[E[i] for i in f], [(0, 0), (l, 0), (l, h_), (0, h_)], **(k or W))
