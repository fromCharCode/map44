"""Schloss Eckberg, Türme: der große Turm übereck an der Südostecke mit Erkern, Eckpfeilern und Maßwerkkrone, der achteckige
Treppenturm im Westen und der runde Turm neben der Eingangshalle. Maße und Quellen siehe ecklib.py.
"""
import math
import numpy as np
import lmlib
from lmlib import *
from stadtlib import *
from ecklib import *
from ecklib import _an_ as _an, seiten
from eck_haus import okt, altan, TN

INFO = {"file": "eck_turm.glb", "x": OX, "z": OZ, "y": OY, "yaw": -GRAD, "teilhoehe": 30.0, "zelle": 14.0, "boden": -.6,
        "notes": "Schloss Eckberg, drei Türme: Grundriss LoD2, Höhen aus dem gelösten Luftbild, Einzelheiten nach Teleaufnahmen."}
ANSICHTEN = {
    'foto14': _an((31, -3.5, 31), (17, 11, 12), 52, (200, 35)), 'foto186': _an((17, 4, 75), (16, 9, 12), 13, (215, 35)), 'foto190': _an((17, 14, 75), (17, 22.5, 12), 11, (215, 35)), 'krone': _an((8, 27, 26), (17, 23, 12), 40, (215, 40)),
    'west': _an((-38.4, 1.7, 19.9), (-14, 12, -2), 40, (215, 38)), 'rund': _an((14, 3, -45), (13, 12, -7), 34, (30, 35)), 'nah': _an((9, 13, 23), (15, 12.5, 14), 62, (215, 40)),
}

TM, HA = (16.95, 12.14), 2.55                                       # Mitte, halbe Seite des Unterbaus
q2 = math.sqrt(.5)
# örtliches Kreuz des Turms: u nach Südwesten gerichtete Seite von West nach Süd, v nach außen
E1, E2 = np.array([q2, q2]), np.array([-q2, q2])                    # Laufrichtung der Südwestseite, ihre Außennormale
tp = lambda a, b: tuple(np.array(TM) + a * E1 + b * E2)
WT, WA = (-14.0, -2.2), 1.97                                        # Westturm: Mitte, Inkreis
AB1, AB2, KR = 14.75, 18.45, 24.34                                  # Absätze und Kranzgesims des großen Turms


def quadrat(h):
    """Umriss in Wandrichtung: Südwest, Südost, Nordost, Nordwest"""
    return [tp(-h, h), tp(h, h), tp(h, -h), tp(-h, -h)]


def grosser_turm(g):
    P = quadrat(HA)
    W = seiten(P + P[:1])
    for i, w in enumerate(W):
        frei = i < 3                                                # die Nordwestseite steckt im Ostbau
        s = HA
        ops = []
        if frei:
            # Erdgeschoss: breites Tudorfenster mit zwei Bahnen in heller Blende
            o = Tudor(s, 2.05, 2.05 if i else 1.95, 4.20, .55)
            licht_tudor(g, w, o)
            ops.append(o)
            if i < 2:
                erker(g, w, s)
            else:
                ops.append(gruppe(g, w, s, 1.10, 7.15, 9.45, 2, holzriegel=(8.6,), rand=.20, oben=.20))
            f = gruppe(g, w, s, 1.16, 11.0 if i < 2 else 11.45, 13.42, 2, holzriegel=(12.45,), rand=.10, oben=.10, rise=.36, bank=i == 2)
            kiel(g, w, s, 13.50, .82)
            ops.append(f)
            lochwand(g, w, 0, w.L, 1.0, AB1, ops, mat=MW, **k(.48, 1.0))
            sockel(g, w, 0, w.L, -.6, 1.06)
        else:
            g.rect(w, 0, w.L, -.6, AB1, 0, MW, **k(.5, 1.0))
    sockelkante(g, [tp(-HA, -HA + 1.2)] + P[:3] + [tp(HA - 1.2, -HA)], 1.06)
    for a, b in ((0, 1), (1, 2)):
        w = W[a]
        gurt(g, [w.xz(0), w.xz(HA - 1.14)], 7.24)
        gurt(g, [w.xz(HA + 1.14), w.xz(w.L)], 7.24)
    gurt(g, [P[2], tp(HA - 1.6, -HA)], 7.24)
    # erster Absatz: die Mitte läuft durch, die Ecken treten zurück und tragen Zinkschrägen
    eckabsatz(g, HA, 2.24, .86, AB1, 15.36)
    stufe2(g)
    eckabsatz(g, 2.24, 1.86, .74, AB2 - .05, AB2 + .36, mitte=False)
    schaft(g)
    krone(g)
    g.kol(ecke_z(P), -.6, AB1)
    g.kol(ecke_z(quadrat(2.24)), AB1, AB2)
    g.kol(ecke_z(quadrat(2.05)), AB2, 25.2)


G0u = 13.0


def licht_tudor(g, w, o):
    """zweibahniges Tudorfenster mit breitem, fast weißem Gewände bis zum Sockel"""
    if lmlib.FLACH:
        o.flach = True
        g.rect(w, o.a - .3, o.b + .3, 1.2, o.y1 + .75, .05, GW, **k(.3))
        g.rect(w, o.a, o.b, o.y0, o.y1 + .2, .08, 'GlasHaus', age=0, ash=0)
        return
    g.fenster(w, o, .34, d=0, frame=[(.30, 0), (.30, .03), (.10, .06), (0, .0)], mat=GW, cols=1, rows=1, holz=None, glas=None, age=.3, ash=0)
    b = (o.w - .16) / 2
    L = [Tudor(o.c + e * (b / 2 + .08), b, o.y0, 4.02, .30) for e in (-1, 1)]
    for l in L:
        licht(g, w, l, .16, -.16, frame=False)
        riegel(g, w, l.a, l.b, 3.52, -.16, .16, .09, HO)
    s = np.array(sorted({float(v) for v in np.concatenate([o.ss(), L[0].ss(), L[1].ss()])}))
    unten_ = np.maximum(L[0].hi(s) * ((s >= L[0].a) & (s <= L[0].b)), L[1].hi(s) * ((s >= L[1].a) & (s <= L[1].b)))
    pf = (s > L[0].b + 1e-6) & (s < L[1].a - 1e-6)
    for l in L:
        t = l.ss()
        g.between(w, t, l.hi(t), np.maximum(o.hi(t), l.hi(t)), -.16, GW, **k(.32))
    g.rect(w, L[0].b, L[1].a, o.y0, float(o.hi(o.c)), -.16, GW, **k(.32))
    g.box(w, o.a - .30, o.b + .30, 1.1, o.y0, -.1, .03, GW, faces='flrt', **k(.32))


def kiel(g, w, s, y, b):
    """Kielbogenverdachung mit Kreuzblume über den Doppelfenstern"""
    if lmlib.GROB:
        return
    P = [(s - b, y - .30), (s - b * .94, y - .05), (s - b * .62, y + .13), (s - b * .24, y + .20), (s - b * .06, y + .40), (s, y + .60), (s + b * .06, y + .40), (s + b * .24, y + .20), (s + b * .62, y + .13), (s + b * .94, y - .05), (s + b, y - .30)]
    platte(g, w, [(s - b, y - .3), (s - b * .94, y - .05), (s - b * .62, y + .13), (s - b * .24, y + .20), (s, y + .52), (s + b * .24, y + .20), (s + b * .62, y + .13), (s + b * .94, y - .05), (s + b, y - .3), (s + .6, y - .04), (s - .6, y - .04)][::1], (), -.02, .03, alt=.35)
    g.sweep(GW, P, [(.07, 0), (.06, .06), (.0, .08), (-.03, .03)], w=w, plane='v', caps=True, smooth=False, **k(.45))


def nase(w, s, a, t):
    """dreieckiger Grundriss eines Erkers: halbe Breite a, Ausladung t"""
    return [w.xz(s - a), w.xz(s, t), w.xz(s + a)]


def erker(g, w, s):
    """spitzer Erker: Kragsteine, Brüstungsfelder, je Seite ein Kleeblattfenster, darüber der Austritt mit Maßwerkbrüstung"""
    a, t = 1.13, 1.10
    P = nase(w, s, a, t)
    # Kragfuß in fünf Stufen, unten ein Zapfen
    st_ = [(.20, 4.98), (.34, 5.24), (.52, 5.46), (.74, 5.70), (.94, 5.96), (1.13, 6.22)]
    for (f0, y0), (f1, y1) in zip(st_, st_[1:]):
        R0, R1 = nase(w, s, f0, f0 * t / a), nase(w, s, f1, f1 * t / a)
        g.sweep(GW, R1, [(-.06, y1 - .10), (0, y1 - .05), (.03, y1), (-.05, y1 + .01)], caps=True, smooth=False, **k(.42))
        for (p, q), (u, v) in zip(zip(R0, R0[1:]), zip(R1, R1[1:])):
            pts = [(p[0], y0, p[1]), (q[0], y0, q[1]), (v[0], y1 - .10, v[1]), (u[0], y1 - .10, u[1])]
            n = Wand([u, v]).n[0]
            g.poly(GW, pts, n=(n[0] * .75, -.66, n[1] * .75), **k(.45))
    R0 = nase(w, s, .20, .20)
    g.poly(GW, [(x, 4.98, z) for x, z in R0], n=(0, -1, 0), **k(.5))
    # schmalere Wand über dem Fuß: Brüstung mit Feldern, Gurt, Fenster, Gebälk
    B = nase(w, s, a - .05, t - .05)
    for q in seiten(B):
        L = q.L
        if not lmlib.FLACH:
            for i in range(2):
                c = L * (i + .5) / 2 * .92 + L * .04
                g.sweep(GW, [(c - .24, 6.46), (c - .24, 6.94), (c + .24, 6.94), (c + .24, 6.46)], [(.045, 0), (.045, .03), (0, .03), (0, .004)], w=q, plane='v', closed=True, **k(.38))
        g.rect(q, 0, L, 6.2, 7.10, 0, GW, **k(.35))
        o = Klee(L / 2, .84, 7.30, 8.80, .74)
        licht(g, q, o, .22, 0, alt=.32)
        riegel(g, q, o.a, o.b, 8.72, 0, .22, .08, HO)
        g.panel(q, 0, L, 7.05, 10.02, [o], mat=GW, **k(.33))
        if not lmlib.GROB:
            g.sweep(GW, [(L / 2 - .60, 7.3), (L / 2 - .60, 9.72), (L / 2 + .60, 9.72), (L / 2 + .60, 7.3)], [(.05, 0), (.05, .05), (.01, .05), (0, .005)], w=q, plane='v', **k(.42))
            vor, g.grp = g.grp, 'nah'
            for e in (-1, 1):
                g.sweep(GW, blase(L / 2 + e * .40, 9.44, .26, 90 - e * 60, e), [(.02, 0), (.015, .025), (0, .005)], w=q, plane='v', closed=True, **k(.5))
                schild(g, q, L / 2 + e * .45, 9.90, .16, .17, 0)
            schild(g, q, L / 2, 9.90, .16, .17, 0)
            g.grp = vor
    gurt(g, B, 7.24, alt=.4)
    g.sweep(GW, B, [(0, 9.98), (.05, 10.02), (.10, 10.14), (.17, 10.20), (.20, 10.24), (.20, 10.34), (-.9, 10.36)], caps=True, smooth=False, **k(.45))
    # Austritt
    for q, m in zip(seiten(B), (0, 1)):
        L = q.L
        g.box(q, 0, .14, 10.35, 11.46, -.16, 0, GW, faces='flrt', **k(.42))
        g.box(q, L - .14, L, 10.35, 11.46, -.16, 0, GW, faces='flrt', **k(.42))
        platte(g, q, [(.14, 10.42), (.14, 11.40), (L - .14, 11.40), (L - .14, 10.42)], stern(L / 2, 10.91, (L - .28) / 2, .49) if not lmlib.GROB else (), -.13, -.02, alt=.42)
    g.sweep(GW, B, [(0, 11.38), (.05, 11.42), (.06, 11.50), (-.22, 11.51), (-.22, 11.40)], caps=True, smooth=False, **k(.55))
    g.kol(ecke_z(P), 6.0, 11.5)


def stern(s, y, a, h):
    """liegende Raute mit Mittelrose und vier Bögen, Muster der Erkerbrüstungen"""
    a, h = a - .07, h - .07
    L = []
    for q in (-1, 1):
        for e in (-1, 1):
            P = [(.16, .10), (.52, .12), (.88, .34), (.50, .52), (.13, .82), (.09, .42)]
            L.append([(s + q * u * a, y + e * v * h) for u, v in P])
            L.append([(s + q * u * a, y + e * v * h) for u, v in ((.30, .92), (.62, .62), (.97, .50), (.97, .95))])
        L.append([(s + q * u * a, y + v * h) for u, v in ((.62, .0), (.97, -.28), (.97, .28))])
    return L


def eckabsatz(g, h0, h1, bm, y0, y1, mitte=True):
    """Rücksprung an den vier Ecken: Gesims, darauf eine flache Zinkpyramide bis an die zurückgesetzte Ecke; bm = halbe Breite der
    durchlaufenden Mitte"""
    for a, b in ((-1, 1), (1, 1), (1, -1), (-1, -1)):
        # zwei Seiten der Ecke, außen und innen
        A = [tp(a * bm, b * h0), tp(a * h0, b * h0), tp(a * h0, b * bm)]
        I = [tp(a * bm, b * h1), tp(a * h1, b * h1), tp(a * h1, b * bm)]
        if a * b > 0:
            A2 = A
        else:
            A2 = A
        ring = A if Wand(A[:2]).n[0] @ (np.array(A[0]) - np.array(TM)) > 0 else A[::-1]
        g.sweep(GW, ring, [(0, y0 - .16), (.05, y0 - .12), (.11, y0 - .03), (.11, y0)], caps=True, smooth=False, **k(.5))
        g.sweep('Zink', ring, [(.12, y0 - .005), (.12, y0 + .015), (.0, y0 + .03)], caps=True, smooth=False, **k(.4))
        for (p, q), (u, v) in zip(zip(A, A[1:]), zip(I, I[1:])):
            g.dach('Zink', [(p[0], y0 + .02, p[1]), (q[0], y0 + .02, q[1]), (v[0], y1, v[1]), (u[0], y1, u[1])], **k(.4))
        # Wangen gegen die durchlaufende Mitte
        for p, u in ((A[0], I[0]), (A[2], I[2])):
            n = np.array(u) - np.array(p)
            g.add('Zink', np.array([(p[0], y0, p[1]), (u[0], y0, u[1]), (u[0], y1, u[1])]), np.repeat([[-(n[1]) / np.hypot(*n), 0, n[0] / np.hypot(*n)]], 3, 0), np.zeros((3, 2)), [(0, 1, 2)], **k(.4))


def stufe2(g):
    """mittlerer Absatz: in jeder Seite eine vortretende Mitte mit Kleeblattfenster und Balkon auf zwei Konsolen"""
    P = quadrat(2.24)
    for i, w in enumerate(seiten(P + P[:1])):
        s, v = 2.24, HA - 2.24
        g.rect(w, 0, s - .86, AB1 - .05, AB2, 0, MW, **k(.5, 1.0))
        g.rect(w, s + .86, w.L, AB1 - .05, AB2, 0, MW, **k(.5, 1.0))
        m = Wand([w.xz(s - .86, v), w.xz(s + .86, v)])
        o = Klee(.86, .36, 15.60, 16.42, .22)
        q = Op(.86, .74, 15.46, 16.86)
        q.flach = True
        licht(g, m, o, .24, .02)
        if not lmlib.FLACH:
            g.panel(m, q.a, q.b, q.y0, q.y1, [o], d=.02, mat=GW, **k(.34))
            g.sweep(GW, [(q.a, q.y0), (q.a, q.y1), (q.b, q.y1), (q.b, q.y0)], [(0, -.02), (0, .02)], w=m, plane='v', closed=True, **k(.34))
        lochwand(g, m, 0, m.L, AB1 - .02, 17.45, [q], mat=MW, **k(.45, 1.0))
        for e in (0, 1):
            f = Wand([w.xz(s - .86), w.xz(s - .86, v)]) if e == 0 else Wand([w.xz(s + .86, v), w.xz(s + .86)])
            g.rect(f, 0, f.L, AB1 - .02, 17.45, 0, GW, **k(.45))
            # Lisene und Volutenkonsole
            c = .12 if e == 0 else 1.60
            g.box(m, c - .12, c + .12, AB1, 16.95, 0, .05, GW, faces='flr', **k(.42))
            if not lmlib.GROB:
                g.sweep(GW, [(c - .10, 0), (c + .10, 0)], [(.05, 16.55), (.10, 16.60), (.13, 16.72), (.08, 16.84), (.14, 16.95), (.30, 17.05), (.38, 17.18), (.36, 17.34), (0, 17.36)], w=m, caps=True, **k(.5))
        # Wand und Boden hinter dem Balkon, Abdeckung bis an das Glockengeschoss
        g.rect(w, s - .86, s + .86, 17.40, AB2, 0, MW, **k(.45, 1.0))
        g.poly(GW, [raum(w, s - .86, 17.54, -.01), raum(w, s + .86, 17.54, -.01), raum(w, s + .86, 17.54, v + .05), raum(w, s - .86, 17.54, v + .05)], n=(0, 1, 0), **k(.6))
        g.poly('Zink', [raum(w, s - .80, AB2 - .01, 0), raum(w, s + .80, AB2 - .01, 0), raum(w, s + .80, AB2 + .02, -.42), raum(w, s - .80, AB2 + .02, -.42)], n=(0, 1, 0), **k(.4))
        # Balkon
        t = .42
        B = [m.xz(-.06), m.xz(-.06, t), m.xz(1.78, t), m.xz(1.78)]
        g.sweep(GW, B, [(-.5, 17.33), (0, 17.33), (.03, 17.38), (.08, 17.44), (.09, 17.52), (0, 17.55), (-.5, 17.55)], caps=True, smooth=False, **k(.5))
        for j, q_ in enumerate(seiten(B)):
            L = q_.L
            g.box(q_, 0, .13, 17.54, 18.36, -.15, 0, GW, faces='flrt', **k(.45))
            g.box(q_, L - .13, L, 17.54, 18.36, -.15, 0, GW, faces='flrt', **k(.45))
            if L > .3:
                platte(g, q_, [(.13, 17.54), (.13, 18.34), (L - .13, 18.34), (L - .13, 17.54)], muster(.17, L - .17, 17.64, 18.24, 'wirbel' if j == 1 else 'blume') if not lmlib.GROB else (), -.12, -.02, alt=.45)
        g.sweep(GW, B, [(0, 18.30), (.05, 18.34), (.05, 18.42), (-.19, 18.43), (-.19, 18.32)], caps=True, smooth=False, **k(.55))
        for s_ in (0.0, 1.72):                                     # Eckposten mit Knauf
            x_, z_ = m.xz(s_ + .02, t - .08)
            if not lmlib.FLACH:
                g.lathe(GW, (x_, z_), [(.09, 18.4), (.09, 18.78), (.12, 18.82), (.11, 18.92), (.06, 18.99), (0, 19.0)], 8, **k(.6))
        g.kol(ecke_z(B), 17.3, 18.4)


def schaft(g):
    """Glockengeschoss: hohe zweibahnige Maßwerkfenster zwischen gegliederten achteckigen Eckpfeilern"""
    h = 1.86
    P = quadrat(h)
    for w in seiten(P + P[:1]):
        s = h
        # Fenster: zwei Bahnen, darüber Vierpass im Kielbogen
        q = Op(s, 1.42, 20.02, 23.92)
        q.flach = True
        L = [Klee(s + e * .30, .48, 20.16, 22.52, .30) for e in (-1, 1)]
        if lmlib.FLACH:
            g.rect(w, q.a, q.b, q.y0, q.y1, .03, GW, **k(.4))
            g.rect(w, s - .54, s + .54, 20.2, 22.75, .08, 'GlasHaus', age=0, ash=0)
        else:
            for o in L:
                licht(g, w, o, .30, -.10, frame=False, rahmen=.03, holz='Eisen')
                for y in (20.75, 21.35, 21.95):
                    g.box(w, o.a, o.b, y - .02, y + .02, -.38, -.34, 'Eisen', faces='f', **k(0))
            ro = [(q.a + .16, q.y0 + .06), (q.a + .16, q.y1 - .16), (q.b - .16, q.y1 - .16), (q.b - .16, q.y0 + .06)]
            g.sweep(GW, ro, [(0, .02), (0, -.10)], w=w, plane='v', **k(.42))
            g.panel(w, q.a + .16, q.b - .16, q.y0 + .06, q.y1 - .16, L, d=-.10, mat=GW, **k(.4))
            g.panel(w, q.a, q.b, q.y0, q.y1, [Op(s, 1.10, q.y0 + .06, q.y1 - .16)], d=.02, mat=GW, **k(.4))
            g.sweep(GW, [(q.a, q.y0), (q.a, q.y1), (q.b, q.y1), (q.b, q.y0)], [(0, -.02), (0, .02)], w=w, plane='v', closed=True, **k(.4))
            if not lmlib.GROB:
                vor, g.grp = g.grp, 'nah'
                g.sweep(GW, [(s - .55, 22.4), (s - .50, 22.85), (s - .25, 23.18), (s - .08, 23.42), (s, 23.74), (s + .08, 23.42), (s + .25, 23.18), (s + .50, 22.85), (s + .55, 22.4)], [(.04, -.10), (.03, -.02), (-.03, -.02), (-.04, -.10)], w=w, plane='v', caps=True, **k(.45))
                g.sweep(GW, vierpass(s, 23.02, .20)[::-1], [(.03, -.10), (.02, -.04), (0, -.09)], w=w, plane='v', closed=True, **k(.7))
                g.poly('GlasHaus', [raum(w, a, b, -.095) for a, b in vierpass(s, 23.02, .18)], n=(w.n[0][0], 0, w.n[0][1]), age=0, ash=0)
                for e in (-1, 1):
                    g.scheibe(w, s + e * .36, 23.50, [(.13, -.10), (.10, -.05), (0, -.03)], 8, GW, **k(.55))
                g.grp = vor
        # Austrittstür mit Holzladen
        t = Klee(s, .62, 18.44, 19.42, .24)
        if lmlib.FLACH:
            t.flach = True
            g.rect(w, t.a, t.b, 18.5, 19.55, .04, 'TuerHolz', **k(0))
        else:
            g.fenster(w, t, .16, d=0, frame=[(.12, 0), (.12, .03), (.03, .04), (0, .0)], mat=GW, glas='TuerHolz', holz=None, sill=False, age=.42, ash=0)
        g.sweep(GW, [(s - .78, 0), (s + .78, 0)], [(0, 19.82), (.05, 19.86), (.13, 19.93), (.13, 19.98), (0, 20.03)], w=w, caps=True, smooth=False, **k(.5))
        lochwand(g, w, 0, w.L, AB2 - .05, KR - .22, [q, t], mat=MW, **k(.48, 1.0))
    # Eckpfeiler: achteckiger Kern mit Rundstäben, Fuß und Kämpferplatte
    for a, b in ((-1, 1), (1, 1), (1, -1), (-1, -1)):
        c = tp(a * 1.74, b * 1.74)
        K = [(.50, AB2 + .05), (.50, 19.42), (.40, 19.60), (.40, 23.52), (.44, 23.58), (.44, 23.70), (.40, 23.74), (.50, 23.98), (.50, 24.10)]
        r8 = lambda r: okt_dreh(c, r)
        for (r0, y0), (r1, y1) in zip(K, K[1:]):
            A, B = r8(r0), r8(r1)
            for i in range(8):
                j = (i + 1) % 8
                g.poly(GW, [(A[i][0], y0, A[i][1]), (A[j][0], y0, A[j][1]), (B[j][0], y1, B[j][1]), (B[i][0], y1, B[i][1])], n=_nrm(A[i], A[j], B[i], y0, y1), **k(.5))
        if not lmlib.GROB:
            E = r8(.415)
            for i in range(8):
                p = E[i]
                if (np.array(p) - np.array(TM)) @ (np.array(c) - np.array(TM)) < (np.array(c) - np.array(TM)) @ (np.array(c) - np.array(TM)):
                    continue
                g.tube(GW, [(p[0], y, p[1]) for y in (19.62, 23.52)], .055, 6, **k(.5))


def okt_dreh(c, r):
    """Achteck im Kreuz des Turms, r = Inkreis"""
    e = r * math.tan(math.pi / 8)
    L = [(-e, r), (e, r), (r, e), (r, -e), (e, -r), (-e, -r), (-r, -e), (-r, e)]
    return [tuple(np.array(c) + u * E1 + v * E2) for u, v in L]


def _nrm(a, b, c, y0, y1):
    p, q, r = np.array([a[0], y0, a[1]]), np.array([b[0], y0, b[1]]), np.array([c[0], y1, c[1]])
    n = np.cross(q - p, r - p)
    m = np.array([a[0] + b[0], 0, a[1] + b[1]]) / 2
    n = n / max(1e-9, np.linalg.norm(n))
    t = np.array([b[0] - a[0], b[1] - a[1]])
    aus = np.array([-t[1], 0, t[0]])
    return n if n @ aus > 0 or abs(n @ aus) < 1e-9 and n[1] > 0 else -n


def krone(g):
    """Kranzgesims mit verkröpften Ecken, Maßwerkbrüstung und vier offene Ecktürmchen, in der Mitte der Zinkaufbau"""
    h, e, m = 1.90, 1.74, .56                                       # Flucht, Achse der Eckpfeiler, deren Inkreis
    t = m * math.tan(math.pi / 8)
    seite = [(-e + m, h), (e - m, h), (e - m + 0, e + t), (e - t, e + m), (e + t, e + m), (e + m, e + t), (e + m, e - t), (e + t, e - m)]
    # eine Viertelrunde: gerade Brüstung, dann fünf Seiten des Ecktürmchens
    vier = [(-(e - m) + .0, h), (e - m, h), (e - m, e + t), (e - t, e + m), (e + t, e + m), (e + m, e + t), (e + m, e - t), (e + t, e - m)]
    R = []
    dre = lambda p, i: [(p[0], p[1]), (p[1], -p[0]), (-p[0], -p[1]), (-p[1], p[0])][i]
    for i in range(4):
        for p in ((e - m, h), (e - m, e + t), (e - t, e + m), (e + t, e + m), (e + m, e + t), (e + m, e - t), (h, e - m)):
            R.append(tp(*dre(p, i)))
    rein = [r for i, r in enumerate(R) if math.dist(r, R[i - 1]) > .02]
    g.sweep(GW, rein, [(0, KR - .30), (.04, KR - .26), (.10, KR - .14), (.20, KR - .08), (.22, KR), (.0, KR + .03)], closed=True, smooth=False, **k(.55))
    g.poly('Zink', [(x, KR + .02, z) for x, z in rein], n=(0, 1, 0), **k(.4))
    P = quadrat(h)
    for w in seiten(P + P[:1]):
        a, b = h - (e - m) - .02, h + (e - m) + .02
        platte(g, w, [(a, KR), (a, KR + .84), (b, KR + .84), (b, KR)], muster(a + .12, b - .12, KR + .16, KR + .72, 'blume') if not lmlib.GROB else (), -.20, -.04, alt=.5)
        g.box(w, a, b, KR + .76, KR + .86, -.24, 0, GW, faces='flrtb', **k(.6))
        r = Wand([w.xz(b, -.24), w.xz(a, -.24)])
        g.rect(r, 0, r.L, KR + .76, KR + .86, 0, GW, **k(.6))
    # Ecktürmchen: acht Stäbe, Ring in Brüstungshöhe, Spitzbögen mit gekappten Fialen, zur Mitte eine Strebe
    for i in range(4):
        c = np.array(tp(*dre((e, e), i)))
        zur = (np.array(TM) - c) / np.linalg.norm(np.array(TM) - c)
        O = okt_dreh(tuple(c), .50)
        if lmlib.FLACH:
            for q in seiten(O + O[:1]):
                g.rect(q, 0, q.L, KR, 26.55, 0, GW, **k(.55))
            g.poly(GW, [(x, 26.55, z) for x, z in O], n=(0, 1, 0), **k(.6))
            continue
        for j in range(8):
            p, q = np.array(O[j]), np.array(O[(j + 1) % 8])
            innen_ = ((p + q) / 2 - c) @ zur > .30
            w = Wand([tuple(p), tuple(q)])
            L = w.L
            spitze = 27.04 if (p - c) @ zur < .2 else 26.3
            s_ = .085                                              # auf den Fotos wirken die Stäbe deutlich kräftiger als die Durchbrüche dazwischen
            g.box(w, -s_, s_, KR, spitze - .16, -.16, .0, GW, faces='flr', **k(.55))
            if not lmlib.GROB:
                g.lathe(GW, w.xz(0, -.05), [(.125, spitze - .17), (.11, spitze - .10), (.085, spitze - .06), (.115, spitze - .03), (.04, spitze + .02), (0, spitze + .02)], 6, **k(.65))
                rr = Wand([w.xz(s_, -.16), w.xz(-s_, -.16)])
                g.rect(rr, 0, rr.L, KR, spitze - .16, 0, GW, **k(.55))
            g.box(w, 0, L, KR + .80, KR + .92, -.12, .02, GW, faces='ftb', **k(.6))
            if innen_:
                continue
            # Bogenkopf mit Durchbruch
            o = Klee(L / 2, L - 2 * s_ + .02, 25.2, 26.05, .22)
            s = o.ss()
            g.between(w, s, o.hi(s), 26.30 + .34 * np.abs(s - L / 2) / (L / 2), -.02, GW, **k(.55))
            if not lmlib.GROB:
                r = Wand([w.xz(L, -.09), w.xz(0, -.09)])
                g.between(r, s, o.hi(s), 26.30 + .34 * np.abs(s - L / 2) / (L / 2), 0, GW, **k(.55))
                g.sweep(GW, [(a_, b_) for a_, b_ in zip(s, o.hi(s))], [(0, -.02), (0, -.09)], w=w, plane='v', smooth=False, **k(.6))
                g.sweep(GW, [(0, 26.64), (L / 2, 26.30), (L, 26.64)], [(0, -.09), (0, -.02)], w=w, plane='v', smooth=False, **k(.6))
        # massive Strebe zur Mitte mit geschweiftem Rücken
        a_ = c + zur * .42
        v = Wand([tuple(a_ - np.array([-zur[1], zur[0]]) * 0 + zur * 0), tuple(a_ + zur * .62)])
        S_ = [(0, KR), (0, 26.45), (.10, 26.42), (.16, 26.05), (.30, 25.72), (.50, 25.45), (.58, 25.2), (.58, KR)]
        platte(g, v, S_, (), -.11, .11, alt=.5)
    # Aufbau
    A = okt_dreh(TM, .98)
    for q in seiten(A + A[:1]):
        g.rect(q, 0, q.L, KR, 26.10, 0, 'Zink', **k(.35))
    g.sweep('Zink', A, [(0, 26.02), (.05, 26.06), (.05, 26.12), (0, 26.15)], closed=True, smooth=False, **k(.4))
    g.poly('Zink', [(x, 26.14, z) for x, z in A], n=(0, 1, 0), **k(.4))
    if not lmlib.GROB:
        g.tube('Eisen', [(TM[0], 26.1, TM[1]), (TM[0], 28.3, TM[1])], .018, 5, **k(0))


# ---------- Westturm
def westturm(g):
    P = okt(WT, WA)
    ws = seiten(P + P[:1])
    G = 21.27
    for i, w in enumerate(ws):
        s = w.L / 2
        ops = []
        if i % 2 == 0:                                              # vier Achsseiten mit Schlitzfenstern, eines je Umlauf
            for y0, y1 in ((9.10, 10.80), (11.72, 13.70), (15.13, 17.12), (18.62, 20.62)):
                o = Tudor(s, .40, y0 + .12, y1 - .30, .16)
                q = Op(s, .74, y0 - .02, y1 + .10)
                q.flach = True
                licht(g, w, o, .24, .02, holz='Eisen', rahmen=.03)
                if not lmlib.FLACH:
                    g.panel(w, q.a, q.b, q.y0, q.y1, [o], d=.02, mat=GW, **k(.34))
                    g.sweep(GW, [(q.a, q.y0), (q.a, q.y1), (q.b, q.y1), (q.b, q.y0)], [(0, -.02), (0, .02)], w=w, plane='v', closed=True, **k(.34))
                ops.append(q)
            if i in (0, 6):
                o = Op(s, .30, 2.4, 4.2)
                licht(g, w, o, .24, 0, holz='Eisen', rahmen=.03)
                ops.append(o)
        lochwand(g, w, 0, w.L, -.6, G - .2, ops, mat=MW, **k(.5, 1.0))
        sockel(g, w, 0, w.L, -.6, 1.06)
    sockelkante(g, P, 1.06, geschlossen=True)
    gurt(g, P, GS - .05, True)
    turmkrone(g, P, G)
    g.kol(ecke_z(P), -.6, 22.4)


def turmkrone(g, P, G, hb=1.06, hz=1.98):
    """Zinnenkranz der Treppentürme: je Seite ein Feld, Zinnen auf den Ecken"""
    g.sweep(GW, P, [(0, G - .30), (.03, G - .28), (.10, G - .14), (.20, G - .08), (.22, G - .02)], closed=True, smooth=False, **k(.55))
    g.sweep('Zink', P, [(.22, G - .02), (.23, G), (-.30, G + .02)], closed=True, smooth=False, **k(.4))
    n = len(P)
    for i, w in enumerate(seiten(P + P[:1])):
        L = w.L
        e = .36
        zinne(g, w, 0, e, G, G + hb, G + hz, -.27, 0, links=False, rechts=True, alt=.5)
        zinne(g, w, L - e, L, G, G + hb, G + hz, -.27, 0, links=True, rechts=False, alt=.5)
        y0, y1 = G, G + hb
        s = L / 2
        lo = wirbel(s, (y0 + y1) / 2, .30, 30 * i) if i % 3 else [vierpass(s, (y0 + y1) / 2, .29)]
        platte(g, w, [(e, y0), (e, y1), (L - e, y1), (L - e, y0)], lo, -.24, -.03, alt=.5)
        g.box(w, e, L - e, y1 - .06, y1 + .02, -.26, 0, GW, faces='ftb', **k(.6))
    g.poly('Zink', [(x, G + .03, z) for x, z in P], n=(0, 1, 0), **k(.4))


# ---------- runder Turm
def rundturm(g):
    r, G = 1.92, 20.95
    seg = 8 if lmlib.FLACH else 16 if lmlib.GROB else 32
    ring = [(TN[0] + r * math.cos(a), TN[1] + r * math.sin(a)) for a in np.linspace(math.radians(200), math.radians(200 - 360), seg + 1)]
    w = Wand(ring[::1] if Wand(ring[:2]).n[0] @ (np.array(ring[0]) - np.array(TN)) > 0 else ring[::-1], glatt=True)
    U = 2 * math.pi * r
    def bei(x, z):                                                  # Lauflänge der Stelle in Richtung (x, z)
        S = np.linspace(0, w.L, 721)
        p, n = w.at(S)
        v = np.array([x, z]) / math.hypot(x, z)
        return float(S[np.argmax(n @ v)])
    ops = []
    for (x, z), hs in (((.45, -1), ((2.45, 4.75), (9.35, 11.75), (17.75, 19.45))), ((-1, .25), ((17.75, 19.45),)), ((.2, 1), ((17.75, 19.45),)), ((1, -.3), ((13.6, 15.4),))):
        s = bei(x, z)
        for y0, y1 in hs:
            o = Tudor(s, .46, y0, y1 - .20, .18)
            q = Op(s, .84, y0 - .14, y1 + .14)
            q.flach = True
            licht(g, w, o, .26, .02, holz=HO, rahmen=.04)
            if not lmlib.FLACH:
                g.panel(w, q.a, q.b, q.y0, q.y1, [o], d=.02, mat=GW, **k(.34))
                g.sweep(GW, [(q.a, q.y0), (q.a, q.y1), (q.b, q.y1), (q.b, q.y0)], [(0, -.02), (0, .02)], w=w, plane='v', closed=True, **k(.34))
            ops.append(q)
    lochwand(g, w, 0, w.L, .9, G - .2, ops, mat=MW, **k(.46, 1.0))
    g.rect(w, 0, w.L, -.6, .9, .10, MW, **k(.6, 1.0))
    g.sweep(GW, [(0, 0), (w.L, 0)], [(.10, .84), (.12, .86), (.12, .92), (0, 1.0)], w=w, smooth=False, **k(.5))
    g.sweep(GW, [(0, 0), (w.L, 0)], [(0, GN + .0), (.03, GN + .01), (.08, GN + .10), (.17, GN + .16), (.19, GN + .27), (0, GN + .32)], w=w, smooth=False, **k(.45))
    for y in (14.6,):
        pass
    P = okt_rund(TN, r)
    g.sweep(GW, [(0, 0), (w.L, 0)], [(0, G - .30), (.03, G - .28), (.10, G - .14), (.20, G - .08), (.22, G - .02), (.22, G), (-.30, G + .02)], w=w, smooth=False, **k(.55))
    n = 8
    e = .30
    for i in range(n):
        a, b = w.L * i / n, w.L * (i + 1) / n
        zinne_rund(g, w, a - e + 0 if i else 0, a + e, G)
        if i == 0:
            zinne_rund(g, w, w.L - e, w.L, G)
        s = (a + b) / 2
        lo = [vierpass(s, G + .53, .29)] if i % 2 else wirbel(s, G + .53, .30, 30 * i)
        platte(g, _sehne(w, a + e, b - e), [(0, G), (0, G + 1.06), (math.dist(w.xz(a + e), w.xz(b - e)), G + 1.06), (math.dist(w.xz(a + e), w.xz(b - e)), G)],
               [[(u - s + math.dist(w.xz(a + e), w.xz(b - e)) / 2, v) for u, v in l] for l in lo], -.22, .02, alt=.5)
    g.poly('Zink', [(x, G + .02, z) for x, z in P], n=(0, 1, 0), **k(.4))
    fallrohr(g, w, bei(-.35, -1), .3, 20.4)
    g.kol(ecke_z(P), -.6, 22.0)


def okt_rund(c, r, n=16):
    return [(c[0] + r * math.cos(a), c[1] + r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, n + 1)[:-1]]


def _sehne(w, a, b):
    return Wand([w.xz(a), w.xz(b)])


def zinne_rund(g, w, a, b, G):
    q = _sehne(w, a, b)
    zinne(g, q, 0, q.L, G, G + 1.06, G + 1.92, -.27, .03, links=a > .01, rechts=b < w.L - .01, alt=.5)


def bau():
    g = Geo()
    grosser_turm(g)
    westturm(g)
    rundturm(g)
    return g


def strahler():
    return [((x, .3, z), w) for x, z, w in ((13.0, 21.0, 90), (23.5, 17.5, 90), (-19.0, 2.5, 60), (15.5, -13.5, 60))]
