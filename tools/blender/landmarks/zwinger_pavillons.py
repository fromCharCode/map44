"""Wallpavillon und Glockenspielpavillon des Zwingers.

Grundriss: Hauptmaße aus dem LoD2-Umriss, die gebrochene Hoffront (Mittelfeld, zwei schräge Seitenfelder, zwei schmale Eckfelder)
und alle Höhen aus einem fast geraden Frontfoto, geeicht an Podest (0,75 m) und Terrasse (8,75 m). Lage und Höhe der Podeste, Stufen
und der Rampe in der Hofmitte nach dem Höhenmodell.
"""
import math

import numpy as np

import lmlib
from lmlib import *
from zwinger_kronentor import bandbruestung
from zwinger_terrassen import PODEST, TT, steigbruestung, wand_kol, zug

INFO = {"file": "zwinger_pavillons.glb", "x": 280.0, "z": -240.0, "yaw": -150.4, "teilhoehe": 99.0, "zelle": 26.0,
        "notes": "Zwinger: Wallpavillon und Glockenspielpavillon mit Podesten, Freitreppen und Rampe."}

E0, E1, TER = 7.35, 8.75, 8.75
BODEN = 9.22                                # Belag der Dachterrassen, gemessen aus der Befliegung
Y0, Y1, YA = 14.35, 15.57, 16.95            # Gebälk und Attika des Obergeschosses
SIMS = 10.12                                # Fenstersims des Festsaals
KANTE_W, FIRST_W = 20.75, 22.55             # Mansardkante und First des Wallpavillons aus der Befliegung
KANTE_U, FIRST_U = 20.90, 23.65             # der tiefere Glockenspielpavillon hat den höheren First


def _spiegeln(P):
    return [(-a, b) for a, b in P] + [(a, b) for a, b in P[-2::-1]]


# Giebellinien von der Schulter zum Scheitel, abgenommen aus fast geraden Fotos. Mittelfeld: gerundete breite Schulter, Kehle, Rundung
GIEB = _spiegeln([(1, 0), (.97, .10), (.92, .19), (.85, .26), (.75, .32), (.66, .345), (.57, .40), (.48, .52), (.39, .68), (.30, .83), (.21, .93), (.11, .985), (0, 1)])
# Seitenfelder: hohle Schwünge laufen spitz auf einen Schlussstein zu; Eckfelder: Segmentbogen zwischen kurzen Schultern
GIEB_SPITZ = _spiegeln([(1, .07), (.85, .02), (.66, .02), (.52, .11), (.42, .24), (.33, .40), (.25, .58), (.18, .78), (.11, .92), (0, 1)])
# Seitenfelder am Glockenspielpavillon: flacher Karniesbogen ohne Schlussstein
GIEB_KARNIES = _spiegeln([(1, 0), (.86, .03), (.72, .12), (.59, .27), (.47, .48), (.36, .70), (.24, .87), (.12, .97), (0, 1)])
GIEB_RUND = _spiegeln([(1, 0), (.92, .02), (.84, .13), (.72, .39), (.58, .62), (.42, .82), (.22, .96), (0, 1)])
WANGE = [(2.02, 15.35), (2.02, 16.4), (2.10, 17.4), (2.30, 18.4), (2.52, 19.3), (2.61, 19.95), (2.62, 20.6)]


def einzug(P, d):
    """Vieleck (Umlauf mit Außennormale nach außen) um d nach innen versetzt"""
    out = []
    for i in range(len(P)):
        p, a, b = np.array(P[i], float), np.array(P[i - 1], float), np.array(P[(i + 1) % len(P)], float)
        t0, t1 = (p - a) / np.linalg.norm(p - a), (b - p) / np.linalg.norm(b - p)
        n0, n1 = np.array([-t0[1], t0[0]]), np.array([-t1[1], t1[0]])
        out.append(tuple(p - d * (n0 + n1) / (1 + n0 @ n1)))
    return out


def blume(g, w, s, y, h, d=.2):
    """Korbvase mit Blumenkegel, in gemischten Drehungen"""
    x, z = w.xz(s, d)
    g.fig('blumen', x, y, z, w.yaw(s) + (.35 if (round(s * 7) % 2) else -.2), h)


def zierkopf(self, w, s, y, h, d=.2):
    """Kapitell mit Maske und Fruchttuch, Oberkante bei y"""
    self.k += 1
    x, z = w.xz(s, d)
    self.g.fig('kapitell_a' if self.k % 2 else 'kapitell_b', x, y - h, z, w.yaw(s), h / 1.7)


def saalfenster(g, w, o, felder):
    """Fenster des Festsaals: kräftiger Kämpfer am Bogenansatz, darunter vier Scheibenreihen, dahinter die hellen Vorhänge"""
    H, d = 'FrameGruen', -.40
    g.fenster(w, o, .42, frame=[(.30, 0), (.30, .14), (.22, .20), (.14, .10), (.03, .10), (0, .05)], cols=1, rows=1, rahmen=.11, holz=H)
    k, y0, y1 = dict(age=0, ash=0), o.y0 + .05, o.y1 - .16
    # Vorhang: aus der Nähe gefältelt, ab der groben Stufe glatt. Er steht knapp vor der Scheibe, weil das Glas nicht durchsichtig ist
    if lmlib.GROB:
        g.rect(w, o.a + .1, o.b - .1, y0, y1, .09 if lmlib.FLACH else d + .012, 'Vorhang', **k)
    else:
        S = np.linspace(o.a + .08, o.b - .08, int(o.w * 26))
        Y = np.array([y0, (y0 + y1) / 2, y1])
        ph = 2 * math.pi * (S - o.a) / .17 + 1.4 * np.sin((S - o.a) * 3.1)
        T, YY = np.meshgrid(S, Y, indexing='ij')
        N = np.zeros(T.shape + (3,))
        N[..., 0], N[..., 2] = -.55 * np.cos(ph)[:, None], 1
        N /= np.linalg.norm(N, axis=2, keepdims=True)
        V, N = w.map(T, YY, d + .012 + .008 * np.sin(ph)[:, None].repeat(3, 1), N)
        g.grid('Vorhang', V, N, np.stack([T, YY], -1), **k)
    if lmlib.FLACH:
        return
    for i in range(1, felder):
        s = o.a + o.w * i / felder
        g.box(w, s - .042, s + .042, o.y0, float(o.hi(s)) - .02, d, d + .075, H, faces='flr', **k)
    g.box(w, o.a, o.b, o.y1 - .17, o.y1 + .06, d, d + .13, H, faces='ftb', **k)
    g.box(w, o.a, o.b, o.y1 - .05, o.y1 + .02, d + .13, d + .17, H, faces='ftb', **k)
    for i in range(1, 4):
        y, b = y0 + (y1 - y0) * i / 4, .055 if i == 2 else .024
        g.box(w, o.a, o.b, y - b, y + b, d, d + (.085 if i == 2 else .05), H, faces='ftb', **k)
    y = o.y1 + .06 + (o.top - o.y1) * .46
    g.box(w, o.c - o.half(y), o.c + o.half(y), y - .024, y + .024, d, d + .05, H, faces='ftb', **k)


def kaempfer(g, w, o):
    """Bogenansatz des Mittelfensters: kleines Kapitell je Seite, darunter hängt ein schmales Laubgehänge im Gewände"""
    for q in (-1, 1):
        s = o.c + q * (o.w / 2 + .16)
        g.box(w, s - .20, s + .20, o.y1 - .10, o.y1 + .04, 0, .27, 'Stone', faces='flrtb', c=.03, age=.5, ash=0)
        x, z = w.xz(s, .10)
        g.fig('kapitell_a', x, o.y1 - .72, z, w.yaw(s), .36)
        if lmlib.GROB:
            continue
        alt, g.grp = g.grp, 'nah'
        nn = np.array(w.xz(s, 1.0)) - np.array(w.xz(s, 0.0))
        aus, quer = np.array([nn[0], 0, nn[1]]), np.array([-nn[1], 0, nn[0]])
        x, z = w.xz(s, .12)
        n = int((o.y1 - .8 - SIMS - .25) / .115)
        for i in range(n):
            y = o.y1 - .74 - .115 * i
            for e in (-1, 1):
                g.leaf((x, y, z), aus, np.array([0, -.80, 0]) + quer * e * .60, .15, .085, .045, 'Stone', ash=0, age=.5)
            if i % 3 == 1:
                g.scheibe(w, s, y - .03, [(.045, .12), (.038, .165), (0, .185)], 7, ash=0, age=.42)
        g.grp = alt


def rueckseite(g, w, ss, unten, oben, d, **k):
    """Rückseite einer frei stehenden Giebelwand: dieselbe Fläche an der umgekehrten Wand, damit sie nach hinten zeigt"""
    r = Wand([w.xz(w.L), w.xz(0)])
    g.between(r, w.L - ss[::-1], unten[::-1], oben[::-1], -d, **k)


def giebelfeld(g, w, s, b, ya, ys, yt, dick=.5, loch=None, K=.30, linie=GIEB_RUND):
    """geschweifter Giebel: Wandfeld über dem Bogen, Randprofil, eingerollte Schultern"""
    pth = [(s + a * b, ys + (yt - ys) * f) for a, f in linie]
    g.sweep('Stone', pth, [(.30, -.50), (.30, .44), (.22, .54), (.12, .40), (.10, .24), (0, .18), (0, 0)], w=w, plane='v', caps=True, ash=0, age=.62)
    ss = np.array([p[0] for p in pth])
    oben = np.array([p[1] for p in pth]) + .02
    unten = np.full(len(ss), ya) if loch is None else np.where(np.abs(ss - loch.c) < loch.w / 2, np.maximum(ya, loch.hi(np.clip(ss, loch.a, loch.b))), ya)
    g.between(w, ss, unten, oben, .08, age=.30, ash=0)
    rueckseite(g, w, ss, unten, oben, .06, age=.4, ash=0)
    for q in (-1, 1):
        for k, (x, y, r) in enumerate(((b * .93, ys - .34 * b * K / .3, .16 * b), (b * .86, ya + (ys - ya) * .30, .12 * b))):
            g.scheibe(w, s + q * x, y, [(r, .06), (r, .44), (r * .72, .44), (r * .62, .32), (r * .3, .46), (0, .52)], 13, ash=0, age=.45)


def prunkgiebel(self, w, s, o, schwerter, held):
    """hoher Mittelgiebel: nach oben breiter werdende Wand, seitliche Volutenstützen, weit vorgewölbtes Kranzgesims mit Zahnschnitt"""
    g = self.g
    b, ys, yt = 2.94, 20.50, 21.75
    pth = [(s + a * b, ys + (yt - ys) * f) for a, f in GIEB]
    g.sweep('Stone', pth, [(.40, -.75), (.40, .62), (.34, .74), (.22, .78), (.16, .64), (.06, .58), (.02, .40), (-.10, .36), (-.12, .10)], w=w, plane='v', caps=True, ash=0, age=.66)
    ss = np.unique(np.concatenate([np.linspace(-2.62, 2.62, 49), [-2.02, 2.02, -o.w / 2, o.w / 2]]))
    oben = np.interp(ss, [(a * b) for a, _ in GIEB], [ys + (yt - ys) * f for _, f in GIEB]) + .05
    unten = np.where(np.abs(ss) > 2.02, np.interp(np.abs(ss), [a for a, _ in WANGE], [c for _, c in WANGE]), 15.3)
    m = np.abs(ss) < o.w / 2
    unten[m] = np.maximum(15.3, o.hi(np.clip(s + ss[m], o.a, o.b)))
    unten = np.minimum(unten, oben - .01)
    g.between(w, s + ss, unten, oben, .10, age=.34, ash=0)
    rueckseite(g, w, s + ss, np.maximum(unten, 15.3), oben, -.60, age=.6, ash=0)
    L = Wand(pth)
    for q in np.arange(.22, L.L - .1, .27):
        x, y = L.xz(q)
        g.box(w, x - .065, x + .065, y - .20, y + .02, .36, .56, 'Stone', faces='flrb', age=.55, ash=0)
    for q in (-1, 1):
        W = [(s + q * a, y) for a, y in WANGE]
        g.sweep('Stone', W[::-1] if q > 0 else W, [(.08, -.62), (.08, .40), (-.04, .46), (-.34, .46), (-.42, .34), (-.42, .08)], w=w, plane='v', age=.5, ash=0)
        # Voluten am Kopf der Stützen, unten verdecken die Figuren den Ansatz
        for x, y, r, d in ((2.24, 19.90, .46, .66),):
            g.scheibe(w, s + q * x, y, [(r, .05), (r, d - .06), (r * .93, d), (r * .74, d), (r * .66, d - .10), (r * .50, d - .10), (r * .42, d + .02), (r * .2, d + .06), (0, d + .07)], 20, ash=0, age=.46)
        blume(g, w, s + q * 2.42, 20.84, 2.05, .05)
        if not held:
            continue                                # auf der Stadtseite trägt der Giebel nur das Wappen
        x, z = w.xz(s + q * (2.05 if q < 0 else 1.90), .62)
        g.fig('fama_r' if q < 0 else 'fama_l', x, 16.0 if q < 0 else 17.65, z, w.yaw(s) - q * .15, 2.4)
    x, z = w.xz(s + 1.95, .50)
    g.fig('putto_a', x, 15.95, z, w.yaw(s) - .4, 1.5)
    x, z = w.xz(s, .06)
    g.fig('prunk_b' if schwerter else 'prunk_a', x, 15.80, z, w.yaw(s), 1.00)
    # Rollwerk am Scheitel und Sockel der bekrönenden Figur
    for q in (-1, 1):
        g.scheibe(w, s + q * .36, 21.62, [(.34, .5), (.34, .92), (.25, .96), (.21, .84), (.12, .84), (.08, .98), (0, 1.0)], 18, ash=0, age=.55)
    x, z = w.xz(s, .05)
    g.lathe('Stone', (x, z), [(.70, 21.80), (.68, 22.12), (.60, 22.20), (.60, 22.30), (.66, 22.36), (0, 22.38)], 8, a0=22.5, a1=382.5, ash=0, age=.72)
    if held:
        g.fig('herkules', x, 22.36, z, w.yaw(s), 1.80)
    else:
        g.fig('nymphe_c', x, 22.36, z, w.yaw(s), 2.0)


def herme(self, w, s, d, u, h=.90):
    self.k += 1
    x, z = w.xz(s, d)
    self.g.fig('herme_a' if self.k % 2 else 'herme_b', x, u, z, w.yaw(s), h)


def felder(uhr):
    """Umriss (lokal, Hofseite bei -z) und Art jeder Seite"""
    # Seitenfelder 19 Grad, Eckfelder rund 60 Grad aus der Front gedreht (Fensterbreiten im Frontfoto)
    zf = -8.7 if uhr else -5.7
    v = [(4.75, zf), (8.85, zf + 1.4), (11.3 if uhr else 10.9, -4.4 if uhr else -.7)]
    if uhr:
        r = [(x, -z) for x, z in v]
        P = [(-4.75, -zf), r[0], r[1], r[2], v[2], v[1], v[0], (-4.75, zf), (-v[1][0], v[1][1]), (-v[2][0], v[2][1]), (-r[2][0], r[2][1]), (-r[1][0], r[1][1])]
        A = ['tor', 'stadt', 'blind', 'flanke', 'ecke', 'seite', 'mitte', 'seite', 'ecke', 'flanke', 'blind', 'stadt']
    else:
        P = [(-7.3, 5.2), (7.3, 5.2), v[2], v[1], v[0], (-4.75, zf), (-v[1][0], v[1][1]), (-v[2][0], v[2][1])]
        A = ['rueck', 'flanke', 'ecke', 'seite', 'mitte', 'seite', 'ecke', 'flanke']
    return P, A


def pavillon(self, M, uhr=False):
    """self: Zwinger (Zähler, Zufall, Geometrie); M(x, z) bildet auf den Standort ab"""
    g = self.g
    P, A = felder(uhr)
    n = len(P)
    U = PODEST                                          # Fußboden der offenen Halle
    Q = [M(*p) for p in P]
    I = einzug(Q, 1.25)
    F2 = [(.30, 0), (.30, .10), (.20, .15), (.13, .07), (.03, .07), (0, .03)]
    offen_l = []
    eg, og, attika, oberkante = [], [], [], []
    for i in range(n):
        art = A[i]
        w = Wand([Q[i], Q[(i + 1) % n]])
        L, m = w.L, w.L / 2
        # Die schrägen Felder laufen rechts der Mitte auf sie zu, links von ihr weg: r rechnet vom mittelnahen Ende
        li = i > A.index('mitte') if art in ('seite', 'ecke') else i > 6
        r = (lambda s, L=L, li=li: s if li else L - s)
        # ----- Erdgeschoss
        ops, pf, herm, blind = [], [], [], []
        if art in ('mitte', 'tor'):
            ops = [Op(m, 3.55, U - .2, 5.82, 'arch', n=22)]
            pf = [m + q * (m - t) for q in (-1, 1) for t in (.36, 1.30, 2.24)]
        elif art == 'seite':
            ops = [Op(r(1.80), 2.6, U - .2, 5.88, 'arch', n=18)]
            pf = [r(3.85)]
        elif art == 'stadt':
            ops = [Op(r(1.95), 2.55, TT + .05, 5.75, 'arch', n=18)]
            pf = [r(3.85)]
        elif art == 'ecke':
            ops = [Op(r(.5 * L), L - 1.75, U - .2, 6.75, 'rect')]
            pf = [r(.45), r(L - .42)]
        elif art == 'blind':
            pf = [r(.40), r(L - .45)]
        herm = pf if art in ('mitte', 'seite', 'ecke') else []
        g.age = .26
        for o in ops:
            g.fenster(w, o, 1.25, frame=F2 if o.kind == 'arch' else [(.16, 0), (.16, .08), (.05, .10), (0, .04)], glas=None)
            offen_l.append((w, o, i))
        g.age, g.ash = .34, 1.0
        g.panel(w, 0, L, -.6 if uhr else -.3, E1 - .1, ops)
        # In den Dreiergruppen tritt der mittlere Pfeiler vor
        mitt = lambda s: art in ('mitte', 'tor') and abs(abs(s - m) - (m - 1.30)) < .01
        vor = [(s, .84, (.46 if herm else .22) + .26 * mitt(s)) for s in sorted(pf)]
        eg.append((w, vor, ops, art))
        for s in pf:
            if herm:
                # Postament der Herme mit hängendem Zierstück, darüber steht der Satyr frei vor dem Pfeiler
                v = .26 * mitt(s)
                g.box(w, s - .36, s + .36, U, TT - .18, 0, .40 + v, 'Stone', faces='flr', c=.02, age=.42, ash=0)
                g.box(w, s - .30, s + .30, TT, E0, 0, .14 + v, 'Stone', faces='flr', age=.34, ash=0)
                herme(self, w, s, .30 + v, TT + .02)
                zierkopf(self, w, s, TT - .22, 1.35, .40 + v)
            else:
                v = .26 * mitt(s)
                g.pilaster(w, s, .72, .20 + v, TT, E0, hb=.26, hc=.30, cap=False, full=False, age=.34, ash=0)
                zierkopf(self, w, s, E0 - .02, 1.55, .20 + v)
        # Kartusche bricht über dem Bogen durch das Gebälk
        for o in ops:
            if art in ('mitte', 'seite'):
                gr = art == 'mitte'
                x, z = w.xz(o.c, .22)
                g.fig('bogen_a', x, 7.12 if gr else 6.84, z, w.yaw(o.c), 1.0 if gr else .72)
            elif art in ('tor', 'stadt'):
                x, z = w.xz(o.c, .22)
                g.scheibe(w, o.c, o.top + .22, [(.34, .02), (.32, .26), (.20, .40), (0, .44)], 11, sq=(.85, 1.3), ash=0, age=.45)
        if art == 'ecke':
            # freie Säule in der schmalen Öffnung
            x, z = w.xz(ops[0].c, -.62)
            g.lathe('Stone', (x, z), [(.34, U), (.34, U + 1.5), (.38, U + 1.58), (.29, U + 1.72), (.25, U + 1.84), (.24, U + 3.6), (.215, 6.10), (.25, 6.14), (.23, 6.22), (.34, 6.50), (.36, 6.56), (.36, 6.80)], 16, age=.36, ash=0)
        if art == 'stadt':
            # Brüstung unter der Seitenöffnung mit eingetieftem Feld
            s = r(1.95)
            g.sweep('Stone', [(s - 1.1, 1.0), (s - 1.1, 2.5), (s - .9, 2.7), (s + .9, 2.7), (s + 1.1, 2.5), (s + 1.1, 1.0)], [(.05, 0), (.05, .06), (-.03, .06), (-.05, 0)], w=w, plane='v', closed=True, age=.5, ash=0)
        # ----- Obergeschoss
        op2 = []
        if art in ('mitte', 'tor'):
            op2 = [Op(m, 3.50, SIMS, 14.36, 'arch', n=22)]
            st = [m + q * (m - t) for q in (-1, 1) for t in (.36, 1.26, 2.16)]
        elif art in ('seite', 'stadt'):
            op2 = [Op(r(1.80), 2.92, SIMS, 14.45, 'arch', n=18)]
            st = [r(3.88)]
        elif art in ('ecke', 'blind'):
            op2 = [Op(r(.5 * L - .05), L - 2.0, SIMS, 14.35, 'arch', n=14)]
            st = [r(.42), r(L - .42)]
        elif art == 'flanke':
            op2 = [Op(m, 1.7, BODEN, 13.95, 'arch', n=14)]
            st = [.38, L - .38] if L > 5 else [.38, 1.4, L - 1.4, L - .38]
        else:
            op2 = [Op(L * (k + .5) / 3, 2.4, SIMS, 14.15, 'arch', n=14) for k in range(3)]
            st = [.4, L / 3 - .4, L / 3 + .4, 2 * L / 3 - .4, 2 * L / 3 + .4, L - .4]
        for o in op2:
            g.age = .20
            saalfenster(g, w, o, 5 if o.w > 3 else 4 if o.w > 2.3 else 3)
            if art in ('mitte', 'tor'):
                kaempfer(g, w, o)
            if art != 'flanke':
                # durchbrochene Zierfüllung der Brüstung
                g.sweep('Stone', [(o.a + .05, 9.06), (o.a + .05, 9.88), (o.b - .05, 9.88), (o.b - .05, 9.06)], [(.05, .02), (.05, .10), (-.03, .10), (-.05, .02)], w=w, plane='v', closed=True, age=.5, ash=0)
                bandbruestung(g, w, o.a + .08, o.b - .08, 9.06, .82, 0)
        g.age, g.ash = .30, 1.0
        g.panel(w, 0, L, TER, Y0 + .3 if not op2 else max(Y0 + .3, max(o.top for o in op2) + .35), op2)
        mit2 = lambda s: .26 * (art in ('mitte', 'tor') and abs(abs(s - m) - (m - 1.26)) < .01)
        for s in st:
            g.age = .30
            g.pilaster(w, s, .66, .20 + mit2(s), SIMS, Y0, hb=.26, hc=.3, cap=False, full=False, ash=0)
            zierkopf(self, w, s, Y0 - .01, 1.55, .20 + mit2(s))
        og.append((w, [(s, .80, .30 + mit2(s)) for s in sorted(st)], op2, art))
        # Gebälk und Attika nur über den Pfeilern, dazwischen schwingen die Bögen in die Giebel hinein
        gr = []
        for s in sorted(st):
            if gr and s - gr[-1][1] < 1.6 and not any(gr[-1][1] < o.c < s for o in op2):
                gr[-1][1] = s
            else:
                gr.append([s, s])
        pr = profil_gebaelk(Y0, Y1, .55)
        for u, v in gr:
            e0, e1 = max(0, u - .42), min(L, v + .42)
            if e1 > L - .5:
                e1 = L
            if e0 < .5:
                e0 = 0
            g.age = .56
            zug_ = lambda a, b, d, h: [(a, h)] + [(a, d)] + sum(([(s - .42, d), (s - .42, d + mit2(s)), (s + .42, d + mit2(s)), (s + .42, d)] for s in sorted(st) if a < s < b and mit2(s)), []) + [(b, d), (b, h)]
            g.sweep('Stone', [w.xz(*q) for q in zug_(e0, e1, .30, 0)], pr, ash=0)
            A_ = [w.xz(*q) for q in zug_(e0 + .06, e1 - .06, .22, -.9)]
            g.sweep('Stone', A_, [(0, Y1 - .02), (0, YA - .28)], ash=0, age=.5)
            g.poly('Stone', [(x, YA + .01, z) for x, z in A_], n=(0, 1, 0), age=.8, ash=0)
            g.sweep('Stone', A_, [(0, YA - .30), (.05, YA - .28), (.16, YA - .16), (.18, YA - .03), (.10, YA), (-.4, YA + .02)], ash=0, age=.8)
            for s in sorted(st):
                if u - .1 < s < v + .1:
                    vs = mit2(s)
                    g.box(w, s - .22, s + .22, Y1 + .35, YA - .45, .20 + vs, .27 + vs, 'Stone', faces='flrtb', c=.02, age=.6, ash=0)
                    x, z = w.xz(s, .24 + vs)
                    g.fig('maske', x, Y1 + .46, z, w.yaw(s), .58)
            if art == 'rueck':
                continue
            mi = (u + v) / 2
            if v - u > 1.0:
                for k, s in enumerate((u + .08, v - .08)):
                    self.k += 1
                    x, z = w.xz(s, -.18)
                    g.fig(['nymphe_b', 'heil_g', 'nymphe_c', 'heil_d'][self.k % 4], x, YA, z, w.yaw(s) + (.3 if k else -.3), 2.0)
                x, z = w.xz(mi, -.10)
                g.fig('putto_a' if self.k % 4 else 'putto_b', x, YA, z, w.yaw(mi), 1.05)
            elif art in ('ecke', 'blind', 'flanke') and (mi > L - .6 or mi < .6) and abs(mi - r(0)) > 1:
                blume(g, w, mi, YA, 2.1, -.2)
            else:
                self.k += 1
                x, z = w.xz(mi, -.18)
                if self.k % 2:
                    g.fig(['nymphe_c', 'heil_d'][self.k % 4 // 2], x, YA, z, w.yaw(mi), 1.9)
                else:
                    blume(g, w, mi, YA, 1.7, -.15)
        # Giebel
        for o in op2:
            if art in ('mitte', 'tor'):
                prunkgiebel(self, w, o.c, o, uhr, art == 'mitte')
                if uhr and art == 'mitte':
                    glockenspiel(g, w, o)
            elif art in ('seite', 'stadt', 'ecke', 'blind'):
                gross = o.w > 2
                b, ys, yt = (1.62, 17.45, 18.10) if gross and uhr else (1.62, 17.62, 18.72) if gross else (1.02, 17.15, 18.05)
                spitz = art in ('seite', 'stadt')
                giebelfeld(g, w, o.c, b, Y1 - .3, ys, yt, loch=o, linie=GIEB_RUND if not spitz else GIEB_KARNIES if uhr else GIEB_SPITZ)
                if spitz and uhr:
                    g.box(w, o.c - .30, o.c + .30, yt + .12, yt + .40, -.35, .30, 'Stone', faces='flrtb', c=.03, age=.85, ash=0)
                elif spitz:
                    # gefächerter Schlussstein mit Deckplatte trägt die Vase
                    for i, r_ in enumerate((-.17, 0, .17)):
                        g.box(w, o.c + r_ - .07, o.c + r_ + .07, yt - .62, yt + .12, .1, .66 if i == 1 else .60, 'Stone', faces='flrb', c=.03, age=.6, ash=0)
                    g.box(w, o.c - .34, o.c + .34, yt + .10, yt + .24, -.45, .72, 'Stone', faces='flrtb', c=.03, age=.85, ash=0)
                x, z = w.xz(o.c, .12)
                k = (yt - o.top - .05) / 2.42
                g.fig('bogen_b', x, o.top + .02, z, w.yaw(o.c), k * (1.0 if gross else .80))
                blume(g, w, o.c, yt + (.38 if spitz and uhr else .22), 1.35 if gross else 1.1, -.05)
    # ----- umlaufende Gesimse
    g.age = .56
    so = sum((kropf(w, [(s, b + .06, p + .04) for s, b, p in v]) if not any(o.y0 < TT for o in ops) else [] for w, v, ops, art in eg), [])
    for w, v, ops, art in eg:
        # Sockel bricht an den Öffnungen ab
        a = 0
        for o in [o for o in ops if o.y0 < TT] + [None]:
            e = o.a - .02 if o else w.L
            if e - a > .15:
                q = [(s, b, p) for s, b, p in v if a < s < e]
                g.sweep('Stone', kropf(w, [(s, b + .06, p + .04) for s, b, p in q], a, e), [(.10, -.6), (.10, U + .30), (.06, U + .38), (-.05, U + .40)], ash=0, age=.62)
                g.sweep('Stone', kropf(w, [(s, b + .06, p + .04) for s, b, p in q], a, e), [(-.05, TT - .22), (.05, TT - .20), (.12, TT - .10), (.10, TT), (-.3, TT + .02)], ash=0, age=.6)
            a = o.b + .02 if o else 0
        # Architrav und Fries nur über den Pfeilern
        for s, b, p in v:
            u, k = max(0, s - .46), min(w.L, s + .46)
            g.sweep('Stone', [w.xz(u, 0), w.xz(u, p), w.xz(k, p), w.xz(k, 0)], [(-.30, E0 - .02), (0, E0 - .02), (.04, E0), (.05, E0 + .18), (.10, E0 + .20), (.10, E0 + .36), (.17, E0 + .40), (.17, E0 + .46), (.03, E0 + .48), (.03, 8.2)], ash=0, age=.5)
    ge = sum((kropf(w, [(s, b + .14, p) for s, b, p in v]) for w, v, ops, art in eg), [])
    g.sweep('Stone', ge, [(-.1, 8.02), (.05, 8.04), (.10, 8.14), (.24, 8.20), (.44, 8.24), (.44, 8.42), (.52, 8.48), (.60, 8.62), (.60, 8.72), (.54, TER), (-.3, TER + .05)], closed=True, ash=0, age=.72)
    ge = sum((kropf(w, v) for w, v, *_ in og), [])
    g.sweep('Stone', ge, [(-.25, TER), (.10, TER), (.10, TER + .16), (.03, TER + .24), (-.05, TER + .25)], closed=True, ash=0, age=.6)
    g.sweep('Stone', ge, [(-.25, SIMS - .20), (-.05, SIMS - .20), (.04, SIMS - .18), (.10, SIMS - .08), (.08, SIMS), (-.25, SIMS + .01)], closed=True, ash=0, age=.6)
    # Blumenvasen auf dem Gesims vor den Pfeilern
    for w, v, ops, art in eg:
        if art in ('mitte', 'seite', 'ecke'):
            for s, b, p in v:
                g.box(w, s - .26, s + .26, TER, TER + .34, .18, .62, 'Stone', faces='flrt', c=.03, age=.8, ash=0)
                blume(g, w, s, TER + .34, 1.15, .40)
    halle(self, eg, I, M, uhr, A)
    KANTE, FIRST = (KANTE_U, FIRST_U) if uhr else (KANTE_W, FIRST_W)
    # ----- Dach: gewölbte Kupferschräge, Kante, flaches Walmdach. Die Kante liegt seitlich weiter zurück als vorn (Befliegung, Frontfotos)
    if uhr:
        k = [(4.4, 6.9), (6.75, 5.95), (8.65, 3.6)]
        ka = [(-k[0][0], 6.4), (k[0][0], 6.4), (k[1][0], 5.6), (k[2][0], 3.6), (k[2][0], -k[2][1]), (k[1][0], -k[1][1]), (k[0][0], -k[0][1])]
        ka += [(-x, z) for x, z in ka[6:1:-1]]
    else:
        ka = [(-6.6, 3.4), (6.6, 3.4), (8.75, -.6), (7.35, -3.25), (4.5, -4.32), (-4.5, -4.32), (-7.35, -3.25), (-8.75, -.6)]
    ka = [M(*p) for p in ka]
    aus, ein = np.array(einzug(Q, .55)), np.array(einzug(ka, .26))
    lin = [(0, 15.3), (.06, 16.5), (.24, 17.95), (.51, 19.2), (.80, 20.05), (1, KANTE - .20)]
    # Kehle zwischen Mauerkrone und Dachfuß, an den Flanken steht weder Attika noch Giebel davor
    fuss = np.array(einzug(Q, .02))
    for i in range(n):
        j = (i + 1) % n
        ho = max([Y0 + .3] + [o.top + .35 for o in og[i][2]])            # so hoch reicht die Mauer (siehe panel oben)
        yd = max(15.32, ho + .15)
        f = np.interp(yd, [b for _, b in lin], [a for a, _ in lin])
        A_, B_ = aus[i] + (ein[i] - aus[i]) * f, aus[j] + (ein[j] - aus[j]) * f
        g.dach('RoofCopper', [(fuss[i][0], ho - .02, fuss[i][1]), (fuss[j][0], ho - .02, fuss[j][1]), (B_[0], yd, B_[1]), (A_[0], yd, A_[1])], age=.4, ash=0)
    lin = lin[::2] + lin[-1:] if lmlib.FLACH else lin
    ff, yy = np.array([a for a, _ in lin]), np.array([b for _, b in lin])
    for i in range(n):
        j = (i + 1) % n
        e = np.linspace(0, 1, 2)[:, None, None]
        u, v = aus[i] + (ein[i] - aus[i]) * ff[:, None], aus[j] + (ein[j] - aus[j]) * ff[:, None]
        XZ = u[None] * (1 - e) + v[None] * e
        V = np.stack([XZ[..., 0], np.repeat(yy[None], 2, 0), XZ[..., 1]], -1)
        ta, tb = np.gradient(V, axis=1), np.repeat((V[1] - V[0])[None], 2, 0)
        N = np.cross(ta, tb)
        N /= np.linalg.norm(N, axis=-1, keepdims=True)
        mi_ = (aus[i] + aus[j]) / 2 - aus.mean(0)
        if (N[0, 2, 0] * mi_[0] + N[0, 2, 2] * mi_[1]) < 0:
            N = -N
        L_ = np.linalg.norm(V[1, 0] - V[0, 0])
        lauf = np.concatenate([[0], np.cumsum(np.hypot(np.diff(yy), np.linalg.norm(np.diff(u, axis=0), axis=1)))])
        g.grid('RoofCopper', V, N, np.stack(np.meshgrid([0, L_], lauf, indexing='ij'), -1), age=.3, ash=0)
    g.sweep('RoofCopper', ka, [(-.27, KANTE - .21), (-.03, KANTE - .14), (0, KANTE), (-.24, KANTE + .10)], closed=True, age=.3)
    T = [(x, KANTE + .10, z) for x, z in einzug(ka, .24)]
    f1, f2 = M(4.3, -.2), M(-4.3, -.2)
    a, b = (f1[0], FIRST, f1[1]), (f2[0], FIRST, f2[1])
    K = dict(age=.28, ash=0)
    fi = lambda p: a if p[0] > 0 else b
    for i in range(n):
        j = (i + 1) % n
        p, q = fi(P[i]), fi(P[j])
        g.dach('RoofCopper', [T[i], T[j], q] if p == q else [T[i], T[j], q, p], **K)
    # ----- Kollision
    g.kol(Q, TER - .4, 19.5)
    for w, v, ops, art in eg:
        a = 0
        for o in [o for o in ops if o.y0 < TT] + [None]:
            e = o.a if o else w.L
            if e - a > .05:
                R = [w.xz(a, .4), w.xz(e, .4), w.xz(e, -1.25), w.xz(a, -1.25)]
                g.kol(R if sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(R, R[1:] + R[:1])) < 0 else R[::-1], -2, TER - .4)
            a = o.b if o else 0


def glockenspiel(g, w, o):
    """blaue Uhr mit goldenem Strahlenkranz im Bogen des Mittelfensters, beiderseits Glocken aus Meissner Porzellan"""
    s, y, R = o.c, 14.25, .84
    th = np.linspace(0, 2 * math.pi, 41)[:-1]
    A = np.concatenate([[s], s + R * np.cos(th)])
    Y = np.concatenate([[y], y + R * np.sin(th)])
    V, N = w.map(A, Y, np.full(41, .16), np.repeat([[0, 0, 1.0]], 41, 0))
    g.add('Uhr', V, N, np.stack([(A - s) / R * .5 + .5, .5 - (Y - y) / R * .5], 1), [(0, 1 + q, 1 + (q + 1) % 40) for q in range(40)], age=0, ash=0)
    g.scheibe(w, s, y, [(R + .06, -.2), (R + .06, .16), (R, .20), (R - .04, .17)], 40, 'Gold', ash=0, age=0)
    for i in range(12):
        a = i * math.pi / 6
        g.scheibe(w, s + (R + .15) * math.cos(a), y + (R + .15) * math.sin(a), [(.15, .02), (.15, .12), (.09, .17), (0, .18)], 9, 'Gold', ash=0, age=0)
    for q in (-1, 1):
        for i in range(10):
            for k in (0, 1):
                x, z = w.xz(s + q * (o.w / 2 - .16 - .26 * k), .10)
                u = SIMS + .12 + i * .36 + .10 * k
                r = .145 - .006 * i
                g.lathe('Porzellan', (x, z), [(0, u + .02), (r, u), (r * .82, u + .06), (r * .62, u + .16), (r * .45, u + .23), (0, u + .27)], 9, age=0, ash=0)
        g.box(w, s + q * (o.w / 2 - .03) - .02, s + q * (o.w / 2 - .03) + .02, SIMS, 14.0, .02, .08, 'CopperDark', faces='flr', age=0, ash=0)


def halle(self, eg, I, M, uhr, A):
    """offene Halle hinter den Bögen: Innenwände mit denselben Öffnungen, Decke, Boden, Treppen"""
    g = self.g
    n = len(I)
    U = PODEST
    KD = 7.9
    K = dict(age=.42, ash=1.0)
    if uhr:
        ring = I
        # Boden steigt zur Stadt hin auf Straßenhöhe
        lok = lambda p: (p[0] - M(0, 0)[0]) * (M(0, 1)[0] - M(0, 0)[0]) + (p[1] - M(0, 0)[1]) * (M(0, 1)[1] - M(0, 0)[1])
        by = lambda p: U + .012 + .26 * min(1, max(0, (lok(p) + 6.0) / 13.0))
    else:
        # Rückwand der Treppenhalle steht im Wall
        h = [M(8.4, 2.9), M(-8.4, 2.9)]
        ring = None
        by = lambda p: U + .012
    for i in range(n):
        w, v, ops, art = eg[i]
        if not uhr and art in ('rueck', 'flanke'):
            continue
        a, b = np.array(I[(i + 1) % n]), np.array(I[i])
        if not uhr and art == 'ecke':
            # verlängert bis zur Rückwand
            pass
        r = Wand([tuple(a), tuple(b)])
        t = (b - a) / np.linalg.norm(b - a)
        oo = []
        for o in ops:
            c = float((np.array(w.xz(o.c)) - a) @ t)
            if .1 < c - o.w / 2 and c + o.w / 2 < r.L - .1:
                oo.append(Op(c, o.w, o.y0, o.y1, o.kind, n=o.n))
            else:
                oo.append(Op(min(max(c, o.w / 2 + .02), r.L - o.w / 2 - .02), min(o.w, r.L - .1), o.y0, o.y1, o.kind, n=o.n))
        g.panel(r, 0, r.L, 0, KD, oo, **K)
    if uhr:
        rg = list(I)
        rb = [p for p in I]
        tr = [(rb[k], rb[(k + 1) % n], rb[(-k - 2) % n], rb[(-k - 3) % n]) for k in range(0)]
        # Boden als Streifen quer zur Durchfahrt
        for z0, z1 in ((-8.7, -6.0), (-6.0, 7.0), (7.0, 8.7)):
            hw = lambda z: 4.75 + min(3.6, max(0, (8.7 - abs(z)) * 1.6))
            q = [M(-hw(z0), z0), M(hw(z0), z0), M(hw(z1), z1), M(-hw(z1), z1)]
            V = [(x, by((x, z)), z) for x, z in q]
            g.poly('Platten', V, n=(0, 1, 0), age=.4, ash=1)
            g.col += [V[0], V[1], V[2], V[0], V[2], V[3], V[0], V[2], V[1], V[0], V[3], V[2]]
        g.poly('Stone', [(x, KD, z) for x, z in rg], n=(0, -1, 0), **K)
        # Säulenpaare und Treppenläufe beiderseits der Durchfahrt
        for q in (-1, 1):
            for z in (-5.2, -1.8, 1.8, 5.2):
                c = M(q * 2.55, z)
                for v in (-1, 1):                          # beide Seiten, das Postament steht frei
                    g.box(Wand([M(q * 2.55 - v * .36, z), M(q * 2.55 + v * .36, z)]), 0, .72, U, U + 1.3, 0, .36, 'Stone', faces='flrt', age=.45, ash=0)
                g.lathe('Stone', c, [(.34, U + 1.3), (.34, U + 1.42), (.27, U + 1.52), (.25, U + 3.4), (.225, KD - 1.0), (.26, KD - .95), (.24, KD - .88), (.36, KD - .66), (.38, KD - .60)], 14, age=.36, ash=0)
                g.kol([M(q * 2.55 - .36, z + .36), M(q * 2.55 + .36, z + .36), M(q * 2.55 + .36, z - .36), M(q * 2.55 - .36, z - .36)], -1, KD)
            for zz in (-1, 1):
                lauf(g, M(q * 5.6, zz * 5.6), M(q * 5.6, zz * .9), 1.9, U + .02, 4.4, 24, q * zz)
            pl = [M(q * 4.6, -.95), M(q * 6.6, -.95), M(q * 6.6, .95), M(q * 4.6, .95)]
            g.poly('Stone', [(x, 4.42, z) for x, z in pl], n=(0, 1, 0), age=.5, ash=0)
            for z in (-5.2, -1.8, 1.8):
                u = Wand([M(q * 2.55 - .2, z + 1.7), M(q * 2.55 + .2, z + 1.7)])
                g.box(u, 0, .4, KD - .60, KD, -1.75, 1.75, 'Stone', faces='flrb', age=.4, ash=0)
        return
    # ----- Wallpavillon: breiter Lauf zur Mitte, Podest mit Brunnennische, zwei Seitenläufe
    ecke = [I[k] for k in (4, 5, 6, 7)]                 # (4.75), (-4.75), (-8.6), (-10.75) um die Mauerdicke eingezogen
    e2, e3 = I[3], I[2]
    zi = 2.9
    lx = lambda p: ((p[0] - M(0, 0)[0]) * (M(1, 0)[0] - M(0, 0)[0]) + (p[1] - M(0, 0)[1]) * (M(1, 0)[1] - M(0, 0)[1]))
    lz = lambda p: ((p[0] - M(0, 0)[0]) * (M(0, 1)[0] - M(0, 0)[0]) + (p[1] - M(0, 0)[1]) * (M(0, 1)[1] - M(0, 0)[1]))
    # Rückwand nur so breit, wie die schräge Flanke an dieser Stelle Platz lässt, sonst stände sie hinten seitlich heraus
    f = (zi - lz(e3)) / (lz(I[1]) - lz(e3))
    hw = abs(lx(e3)) + (abs(lx(I[1])) - abs(lx(e3))) * f
    B = [M(hw, zi), M(-hw, zi)]
    innen = [e3, e2, ecke[0], ecke[1], ecke[2], ecke[3], B[1], B[0]]
    g.poly('Platten', [(x, U + .012, z) for x, z in innen], n=(0, 1, 0), age=.4, ash=1)
    g.poly('Stone', [(x, KD, z) for x, z in innen], n=(0, -1, 0), **K)
    for a, b in ((ecke[3], B[1]), (B[0], e3)):
        r = Wand([b, a])
        g.panel(r, 0, r.L, U, KD, [], **K)
        wand_kol(g, [a, b], -1, KD)
    r = Wand([B[1], B[0]])                              # Blick von der Hofseite auf die Rückwand
    if np.array(r.xz(1, 1)) @ (np.array(M(0, -1)) - np.array(M(0, 0))) < np.array(r.xz(1, 0)) @ (np.array(M(0, -1)) - np.array(M(0, 0))):
        r = Wand([B[0], B[1]])
    m = r.L / 2
    o = Op(m, 3.3, 3.2, 5.75, 'arch', n=20)
    g.nische(r, o, 1.3, age=.8, ash=0)
    g.sweep('Stone', o.contour(), [(.28, 0), (.28, .10), (.16, .16), (0, .05)], w=r, plane='v', age=.45, ash=0)
    g.panel(r, 0, r.L, U, KD, [o], age=.45, ash=1)
    x, z = r.xz(m, -.2)
    g.fig('nymphe_b', x, 3.2, z, r.yaw(m), 2.2)
    wand_kol(g, [B[0], B[1]], -1, KD)
    yp = 3.15
    lauf(g, M(0, -2.6), M(0, 1.1), 4.0, U + .01, yp, 15, 2)
    pl = [M(-2.0, 1.1), M(2.0, 1.1), M(2.0, zi), M(-2.0, zi)]
    g.poly('Stone', [(x, yp, z) for x, z in pl], n=(0, 1, 0), age=.5, ash=0)
    g.kol(pl if sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(pl, pl[1:] + pl[:1])) < 0 else pl[::-1], -1, yp)
    for q in (-1, 1):
        lauf(g, M(q * 2.0, 2.0), M(q * 6.8, 2.0), 1.75, yp, 6.2, 18, -q)
        # freie Säulen zwischen Halle und Seitenräumen
        for xx, zz in ((3.2, .6), (6.4, -2.6)):
            c = M(q * xx, zz)
            g.lathe('Stone', c, [(.36, U), (.36, U + 1.1), (.40, U + 1.2), (.28, U + 1.35), (.26, U + 3.4), (.235, KD - .95), (.27, KD - .9), (.25, KD - .82), (.37, KD - .58), (.38, KD)], 14, age=.36, ash=0)
            g.kol([M(q * xx - .3, zz + .3), M(q * xx + .3, zz + .3), M(q * xx + .3, zz - .3), M(q * xx - .3, zz - .3)], -1, KD)


def lauf(g, p, q, b, y0, y1, n, offen):
    """gerader Treppenlauf von p nach q; offen: -1 oder 1 nur dort Brüstung, 0 beiderseits, 2 keine"""
    p, q = np.array(p, float), np.array(q, float)
    t = (q - p) / np.linalg.norm(q - p)
    m = np.array([-t[1], t[0]])
    L, dy = np.linalg.norm(q - p), (y1 - y0) / n
    l, r = p - m * b / 2, p + m * b / 2
    A = lambda c, s, y: (c[0] + t[0] * s, y, c[1] + t[1] * s)
    K = dict(age=.5, ash=0)
    for i in range(n):
        s0, s1, y = L * i / n, L * (i + 1) / n, y0 + dy * (i + 1)
        g.poly('Stone', [A(l, s0 - .03, y), A(r, s0 - .03, y), A(r, s1, y), A(l, s1, y)], n=(0, 1, 0), **K)
        g.poly('Stone', [A(l, s0 - .03, y - .05), A(r, s0 - .03, y - .05), A(r, s0 - .03, y), A(l, s0 - .03, y)], n=(-t[0], 0, -t[1]), **K)
        g.poly('Stone', [A(l, s0, y - dy), A(r, s0, y - dy), A(r, s0, y - .04), A(l, s0, y - .04)], n=(-t[0], 0, -t[1]), age=.62, ash=0)
    for c, s in ((l, -1), (r, 1)):
        g.poly('Stone', [A(c, 0, y0 - .2), A(c, L, y0 - .2), A(c, L, y1), A(c, 0, y0 + dy * .5)], n=(m[0] * s, 0, m[1] * s), **K)
        if offen in (0, s):
            e = c - m * s * .02
            steigbruestung(g, [A(e, L * k / 8, y0 + (y1 - y0) * k / 8 + .06) for k in range(9)], .95)
    # Kopfende und Unterseite, unter den oberen Läufen steht man in der offenen Halle
    g.poly('Stone', [A(l, L, y0 - .2), A(r, L, y0 - .2), A(r, L, y1), A(l, L, y1)], n=(t[0], 0, t[1]), **K)
    g.poly('Stone', [A(l, 0, y0 - .2), A(r, 0, y0 - .2), A(r, L, y0 - .2), A(l, L, y0 - .2)], n=(0, -1, 0), **K)
    Q = [A(l, 0, y0), A(r, 0, y0), A(r, L, y1), A(l, L, y1)]
    g.col += [Q[0], Q[1], Q[2], Q[0], Q[2], Q[3], Q[0], Q[2], Q[1], Q[0], Q[3], Q[2]]


# ----- Podeste vor den Pavillons und entlang der Bogengalerien
KANTE_WALL = [(28.8, 98.6), (25.0, 98.7), (25.2, 133.0), (24.7, 136.5), (23.3, 139.8), (21.4, 141.9), (18.4, 143.0), (15.0, 142.0), (11.7, 140.2), (10.3, 139.3), (3.3, 139.3), (1.9, 140.2),
              (-1.4, 142.0), (-4.8, 143.0), (-7.8, 141.9), (-10.2, 139.2), (-12.2, 135.6), (-13.3, 131.0), (-13.6, 100.2), (-17.5, 100.3)]
WAND_WALL = [(-17.4, 104.0), (-16.4, 135.6), (-14.1, 140.4), (-10.9, 144.7), (-6.7, 147.8), (-3.8, 149.1), (17.4, 148.5), (21.6, 146.1), (25.3, 142.7), (27.9, 139.1), (29.9, 134.3), (29.0, 102.0), (28.8, 102.0)]
KANTE_STADT = [(-20.6, -1.2), (-16.9, -1.1), (-17.0, -35.0), (-15.9, -38.6), (-14.0, -41.3), (-12.0, -43.6), (-8.9, -45.0), (-5.5, -44.0), (-2.2, -42.2), (-.8, -41.3), (6.2, -41.3), (7.6, -42.2),
               (10.9, -44.0), (14.3, -45.0), (17.3, -43.6), (19.7, -41.0), (21.9, -37.6), (23.2, -33.0), (23.1, -1.0), (27.4, -1.1)]
WAND_STADT = [(27.4, -4.2), (27.3, -37.0), (24.6, -42.4), (21.6, -45.8), (18.9, -48.0), (14.0, -50.2), (-8.5, -49.6), (-13.0, -47.3), (-16.8, -44.1), (-19.6, -40.1), (-21.4, -35.5), (-20.7, -1.4)]
RAMPE = [(-41.4, PODEST), (-38, .74), (-35, .64), (-32, .55), (-29, .46), (-26, .41), (-23, .37), (-19, .34), (-12, .22), (-5, .10), (1.0, .0)]


def podeste(g):
    for kante, wand, a, b in ((KANTE_WALL, WAND_WALL, 6, 13), (KANTE_STADT, WAND_STADT, 6, 13)):
        stufen = weich(kante[a:b + 1], 5)
        ring = kante[:a] + stufen + kante[b + 1:]
        g.poly('Stone', [(x, PODEST, z) for x, z in ring + wand], n=(0, 1, 0), age=.42, ash=1)
        rg = kante + wand
        g.kol(rg if sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(rg, rg[1:] + rg[:1])) < 0 else rg[::-1], -1, PODEST)
        profil = [(0, -.3), (0, PODEST - .16), (.04, PODEST - .14), (.06, PODEST - .02), (.03, PODEST + .004), (-.45, PODEST + .004)]
        n = 5
        dy = PODEST / n
        tritt = lambda y: [(0, y - dy - .02), (0, y - .05), (.03, y - .04), (.03, y - .01), (0, y), (-.44, y)]
        for ps in (kante[1:a + 1], kante[b:-1]):
            g.sweep('Stone', ps, profil, caps=True, age=.6, ash=0)
        # gerade Treppen an den Enden der Streifen, geschwungene vor dem Pavillon
        enden = [(kante[0], kante[1]), (kante[-2], kante[-1])]
        w = Wand(stufen, True, .5)
        S = np.linspace(0, w.L, 60)
        for i in range(n):
            o = .37 * i
            y = PODEST - dy * i
            g.sweep('Stone', [w.xz(s, o) for s in S], tritt(y), caps=True, age=.46, ash=0)
            for p, q in enden:
                e = Wand([p, q])
                g.sweep('Stone', [e.xz(0, o), e.xz(e.L, o)], tritt(y), caps=True, age=.5, ash=0)
        o = .37 * (n - .5)
        for lin, m in ((w, 12), (Wand(list(enden[0])), 1), (Wand(list(enden[1])), 1)):
            for i in range(m):
                s0, s1 = lin.L * i / m, lin.L * (i + 1) / m
                A, B, C, D = lin.xz(s0), lin.xz(s1), lin.xz(s1, o), lin.xz(s0, o)
                Q = [(A[0], PODEST, A[1]), (B[0], PODEST, B[1]), (C[0], 0, C[1]), (D[0], 0, D[1])]
                g.col += [Q[0], Q[1], Q[2], Q[0], Q[2], Q[3], Q[0], Q[2], Q[1], Q[0], Q[3], Q[2]]
        # Wangen, an denen die Bogenstufen enden
        for s, q in ((0, -1), (w.L, 1)):
            c = Wand([w.xz(s, -.3), w.xz(s, .37 * n + .15)])
            for d0, d1 in ((-.20, .20),):
                g.box(c, 0, c.L, -.2, PODEST + .02, d0, d1, 'Stone', faces='flrtb', c=.02, age=.6, ash=0)
                g.box(c, 0, c.L, -.2, PODEST + .02, -d1, -d0, 'Stone', faces='flrtb', c=.02, age=.6, ash=0)
    # Rampe in der Hofachse zum Glockenspielpavillon
    zs, ys = np.array([a for a, _ in RAMPE], float), np.array([b for _, b in RAMPE], float)
    m = 2.9 + .0202 * (zs + 41.4)
    X = np.stack([m - 2.25 - 2.6 * ys, m - 2.25, m + 2.25, m + 2.25 + 2.6 * ys], 1)
    H = np.stack([0 * ys - .02, ys + .02, ys + .02, 0 * ys - .02], 1)
    for a, b, mat in ((0, 2, 'Splitt'), (1, 3, 'Platten'), (2, 4, 'Splitt')):
        V = np.stack([X[:, a:b], H[:, a:b], np.repeat(zs[:, None], 2, 1)], -1)
        N = np.zeros(V.shape)
        N[..., 1] = 1
        if mat == 'Splitt':
            N[..., 0] = -.35 if a == 0 else .35
            N /= np.linalg.norm(N, axis=-1, keepdims=True)
        g.grid(mat, V, N, V[..., [0, 2]], age=.4, ash=1 if mat == 'Platten' else 0)
    for i in range(len(zs) - 1):
        for k in range(3):
            A, B, C, D = (( X[i, k], H[i, k], zs[i]), (X[i, k + 1], H[i, k + 1], zs[i]), (X[i + 1, k + 1], H[i + 1, k + 1], zs[i + 1]), (X[i + 1, k], H[i + 1, k], zs[i + 1]))
            g.col += [A, B, C, A, C, D, A, C, B, A, D, C]


def auf_podest(x, z):
    for P in (KANTE_WALL + WAND_WALL, KANTE_STADT + WAND_STADT):
        drin = False
        for (x0, z0), (x1, z1) in zip(P, P[1:] + P[:1]):
            if (z0 > z) != (z1 > z) and x < x0 + (z - z0) / (z1 - z0) * (x1 - x0):
                drin = not drin
        if drin:
            return True
    return False


def strahler():
    import zwinger
    return zwinger.strahler()


def bau():
    # erst hier, weil zwinger.py seinerseits dieses Modul lädt
    from zwinger import Zwinger
    return Zwinger().bau('pavillons')
