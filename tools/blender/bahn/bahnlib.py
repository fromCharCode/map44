"""Baukasten für Schienenfahrzeuge: Drehkörper längs der Fahrtrichtung, Räder, Puffer, gewölbte Seitenwände.

Koordinaten der Fahrzeuge: x in Fahrtrichtung, y = 0 auf der Schienenoberkante, z nach rechts. Werkstoffe mit Zug am Anfang gehören zu
den Regionalzügen, mit Lok zu den Dampflokomotiven, mit Em zum Eisenbahnmuseum; die Farben stehen in godot/scripts/bahnhof.gd und
eisenbahnmuseum.gd. Einbuchstabige Kürzel sind in moderne.gd schon vergeben.
"""
import math

import numpy as np
import lmlib
import modlib
from lmlib import Op, Wand
from modlib import flaeche, quader
from stadtlib import N0

FALZ = math.cos(math.radians(38))


class Geo(modlib.Geo):
    pass


def seite(x0, x1, z, q):
    """Wand entlang der Fahrtrichtung: q = 1 rechte Seite (Blick nach +z), -1 linke. s läuft von außen gesehen nach rechts"""
    return Wand([(x0, z), (x1, z)]) if q > 0 else Wand([(x1, -z), (x0, -z)])


def klotz(g, mat, x0, x1, y0, y1, z0, z1, **k):
    if lmlib.GROB and max(x1 - x0, y1 - y0, z1 - z0) < lmlib.GROB * 1.5:
        return
    quader(g, mat, min(x0, x1), max(x0, x1), min(z0, z1), max(z0, z1), y0, y1, oben=True, unten=True, weite=2.0)


def dreh_x(g, mat, prof, y=0.0, z=0.0, segs=24, a0=0.0, a1=360.0, **k):
    """Drehkörper um eine Achse in Fahrtrichtung, prof [(x, r)]; Winkel 0 = oben, 90 = rechts"""
    pr = np.array(prof, float)
    if lmlib.GROB:
        if pr[:, 1].max() < lmlib.GROB * .4:
            return
        segs = max(6, min(segs, 12 if not lmlib.FLACH else 8))
    th = np.radians(np.linspace(a0, a1, segs + 1))
    d = np.diff(pr, axis=0)
    ln = np.maximum(1e-9, np.hypot(d[:, 0], d[:, 1]))
    vor = pr[-1, 0] >= pr[0, 0]
    pn = np.stack([-d[:, 1], d[:, 0]], 1) / ln[:, None] * (1 if vor else -1)
    rm = max(.05, pr[:, 1].max())
    cum = np.concatenate([[0], np.cumsum(ln)])
    k = {**N0, **k}
    for j in range(len(d)):
        if ln[j] < 1e-6:
            continue
        n = [pn[j], pn[j]]
        if j > 0 and pn[j] @ pn[j - 1] > FALZ:
            n[0] = pn[j] + pn[j - 1]
        if j < len(d) - 1 and pn[j] @ pn[j + 1] > FALZ:
            n[1] = pn[j] + pn[j + 1]
        n = np.array([q / np.linalg.norm(q) for q in n])
        R = pr[j:j + 2, 1]
        V = np.stack([np.repeat(pr[j:j + 2, 0][None], segs + 1, 0), y + np.outer(np.cos(th), R), z + np.outer(np.sin(th), R)], -1)
        M = np.stack([np.repeat(n[:, 0][None], segs + 1, 0), np.outer(np.cos(th), n[:, 1]), np.outer(np.sin(th), n[:, 1])], -1)
        U = np.stack([np.repeat((cum[j:j + 2])[None], segs + 1, 0), np.repeat((th * rm)[:, None], 2, 1)], -1)
        g.grid(mat, V, M, U, **k)


def haut(g, mat, prof, x0, x1, weite=2.2, enden=(False, False), **k):
    """Fläche aus einem Querschnitt prof [(z, y)], in Fahrtrichtung gezogen; Außenseite links vom Umlauf (z, y) gesehen.
    enden: Stirnflächen vorn und hinten schließen (nur gewölbte Querschnitte)"""
    P = np.array(prof, float)
    d = np.diff(P, axis=0)
    ln = np.maximum(1e-9, np.hypot(d[:, 0], d[:, 1]))
    pn = np.stack([-d[:, 1], d[:, 0]], 1) / ln[:, None]
    n = max(1, int(math.ceil((x1 - x0) / (weite if not lmlib.GROB else 9.0))))
    X = np.linspace(x0, x1, n + 1)
    cum = np.concatenate([[0], np.cumsum(ln)])
    k = {**N0, **k}
    for j in range(len(d)):
        q = [pn[j], pn[j]]
        if j > 0 and pn[j] @ pn[j - 1] > FALZ:
            q[0] = pn[j] + pn[j - 1]
        if j < len(d) - 1 and pn[j] @ pn[j + 1] > FALZ:
            q[1] = pn[j] + pn[j + 1]
        q = np.array([a / np.linalg.norm(a) for a in q])
        V = np.stack([np.repeat(X[:, None], 2, 1), np.repeat(P[j:j + 2, 1][None], n + 1, 0), np.repeat(P[j:j + 2, 0][None], n + 1, 0)], -1)
        M = np.stack([np.zeros((n + 1, 2)), np.repeat(q[:, 1][None], n + 1, 0), np.repeat(q[:, 0][None], n + 1, 0)], -1)
        U = np.stack([np.repeat(X[:, None], 2, 1), np.repeat(cum[j:j + 2][None], n + 1, 0)], -1)
        g.grid(mat, V, M, U, **k)
    for an, x, s in ((enden[0], x1, 1), (enden[1], x0, -1)):
        if an:
            g.poly(mat, [(x, y, z) for z, y in prof], n=(s, 0, 0), **k)


def verformt(g, h, f):
    """hängt die Teile von h an g an und schiebt dabei jede Seitenwand auf die Breite f(y); h ist eben gebaut (z = f_max)"""
    for (gr, mat), L in h.ch.items():
        for V, N, U, C, F in L:
            V, N = V.copy(), N.copy()
            q = np.sign(V[:, 2])
            z0 = f(np.full(len(V), 1.6))
            st = (f(V[:, 1] + .01) - f(V[:, 1] - .01)) / .02
            V[:, 2] += q * (f(V[:, 1]) - z0)
            a = np.abs(N[:, 2]) > .5
            N[a, 1] -= st[a] * np.abs(N[a, 2])
            N /= np.maximum(1e-9, np.linalg.norm(N, axis=1, keepdims=True))
            g.ch.setdefault((gr, mat), []).append((V, N, U, C, F))


def rad(g, x, z, r, q, speichen=0, mat='LokRot', reif='LokStahl', breit=.135, nabe=.13, gegen=None, segs=36):
    """Rad mit Spurkranz: x Achse, z Außenseite des Reifens, q = 1 rechts, -1 links. Ohne Speichen eine gewellte Scheibe.
    gegen: Richtung des Gegengewichts in Grad (Treibräder)"""
    w = Wand([(x - 1, q * z), (x + 1, q * z)]) if q > 0 else Wand([(x + 1, q * z), (x - 1, q * z)])
    segs = segs if not lmlib.GROB else 12
    g.scheibe(w, 1.0, r, [(r + .028, -breit), (r + .028, -breit + .028), (r, -breit + .045), (r, -.008), (r - .008, 0), (r - .062, 0)], segs, reif, **N0)
    g.scheibe(w, 1.0, r, [(r - .06, -breit), (r + .028, -breit)], segs, reif, **N0)
    ri = r - .062
    if lmlib.GROB or not speichen:
        g.scheibe(w, 1.0, r, [(ri, 0), (ri - .02, -.03), (nabe + .05, -.055), (nabe, -.01), (nabe - .02, .012), (0, .012)], segs, mat, **N0)
        g.scheibe(w, 1.0, r, [(0, -breit + .02), (ri, -breit + .02)], segs, mat, **N0)
        return
    g.scheibe(w, 1.0, r, [(ri, 0), (ri - .055, -.012), (ri - .055, -.10), (ri, -breit)], segs, mat, **N0)
    g.scheibe(w, 1.0, r, [(nabe, -breit + .01), (nabe, .02), (nabe - .03, .035), (0, .035)], 20, mat, **N0)
    s0 = 1.0
    for i in range(speichen):
        a = 2 * math.pi * (i + .5) / speichen
        c, s = math.cos(a), math.sin(a)
        b0, b1 = .034 * (1 + r * .35), .024 * (1 + r * .35)
        R0, R1 = nabe - .01, ri - .05
        P = [(R0, -b0), (R1, -b1), (R1, b1), (R0, b0)]
        S = [s0 + p * c - t * s for p, t in P]
        Y = [r + p * s + t * c for p, t in P]
        vorn, hint = [-.018, -.028, -.028, -.018], [-.085, -.078, -.078, -.085]
        A, D = w.map(np.array(S), np.array(Y), np.array(vorn)), w.map(np.array(S), np.array(Y), np.array(hint))
        nz = (0, 0, q)
        g.poly(mat, A, n=nz, **N0)
        g.poly(mat, D[::-1], n=(0, 0, -q), **N0)
        for i0, i1, t in ((0, 1, -1), (2, 3, 1)):
            nn = w.map(np.array([s0 - t * s]), np.array([t * c]), np.array([0.0]))[0] - w.map(np.array([s0]), np.array([0.0]), np.array([0.0]))[0]
            g.poly(mat, [A[i0], A[i1], D[i1], D[i0]], n=nn, **N0)
    if gegen is not None:
        a = np.radians(np.linspace(gegen - 38, gegen + 38, 9))
        R1, R0 = ri - .04, ri - .04 - r * .30
        aus = [(R1 * math.cos(t), R1 * math.sin(t)) for t in a]
        seh = [(R1 * math.cos(a[-1]), R1 * math.sin(a[-1])), (R0 * math.cos(math.radians(gegen)), R0 * math.sin(math.radians(gegen))), (R1 * math.cos(a[0]), R1 * math.sin(a[0]))]
        P = aus + seh[1:2]
        S, Y = np.array([s0 + p[0] for p in P]), np.array([r + p[1] for p in P])
        for d, n in ((-.004, q), (-.10, -q)):
            g.poly(mat, w.map(S, Y, np.full(len(P), d)), n=(0, 0, n), **N0)


def achse(g, x, r, z=.80, **k):
    """Radsatz: zwei Räder mit Welle, z = Außenseite der Reifen"""
    for q in (1, -1):
        rad(g, x, z, r, q, **k)
    if not lmlib.GROB:
        g.tube('LokRot' if k.get('speichen') else 'ZugDreh', [(x, r, -z + .1), (x, r, z - .1)], .085, 8, **N0)


def puffer(g, x, y=1.06, q=1, a=.875, mat='LokSchwarz', stirn='LokStahl'):
    """zwei Hülsenpuffer an der Bohle bei x, q = Fahrtrichtung"""
    for z in (-a, a):
        L = [(0, .13), (.10 * q, .13), (.12 * q, .115), (.36 * q, .115), (.36 * q, .085), (.52 * q, .085)]
        dreh_x(g, mat, [(x + p, r) for p, r in L], y, z, 12)
        dreh_x(g, stirn, [(x + .52 * q, .085), (x + .52 * q, .20), (x + .555 * q, .225), (x + .575 * q, .20), (x + .585 * q, 0)], y, z, 18)


def kupplung(g, x, q=1, y=1.02, mat='LokSchwarz'):
    """Zughaken mit Schraubenkupplung und Bremsschläuchen"""
    if lmlib.GROB:
        return
    klotz(g, mat, *sorted((x, x + .22 * q)), y - .05, y + .05, -.03, .03)
    g.tube(mat, [(x + .20 * q, y + .02, 0), (x + .30 * q, y + .07, 0), (x + .33 * q, y - .02, 0), (x + .25 * q, y - .06, 0)], .024, 6, **N0)
    g.tube(mat, [(x + .24 * q, y - .02, 0), (x + .20 * q, y - .40, 0)], .028, 6, **N0)
    for z in (-.32, .32):
        g.tube(mat, [(x, y - .12, z), (x + .10 * q, y - .14, z), (x + .14 * q, y - .30, z * .95), (x + .10 * q, y - .52, z * .8)], .022, 6, **N0)


# Werkstoffe, die im Spiel Hallenlicht bekommen und bei Regen trocken bleiben (M_HALLE in eisenbahnmuseum.gd, Einträge mit RAUM)
MIT_HALLE = {'EmKalk', 'EmDecke', 'EmBoden', 'EmBeton', 'EmQuader', 'EmZiegel', 'EmStahl', 'EmTor', 'EmBlech', 'EmSchiene', 'EmNut', 'EmBohle', 'EmRot',
             'LokSchwarz', 'LokRot', 'LokStahl', 'LokMessing', 'LokKupfer', 'LokWeiss', 'LokInnen', 'LokHolz', 'LokKohle'}


def aussen(g, drin=None):
    """Flächen im Freien bekommen den Werkstoff mit angehängtem A: gleiche Farbe, aber Regen und kein Hallenlicht. drin(P) sagt für Punkte
    knapp vor den Flächen, ob sie im Raum liegen; ohne drin steht alles im Freien"""
    neu = {}
    for (gr, mat), L in g.ch.items():
        if mat not in MIT_HALLE:
            neu.setdefault((gr, mat), []).extend(L)
            continue
        for V, N, U, C, F in L:
            F = np.asarray(F)
            if drin is None:
                neu.setdefault((gr, mat + 'A'), []).append((V, N, U, C, F))
                continue
            n = N[F].mean(1)
            n /= np.maximum(1e-9, np.linalg.norm(n, axis=1, keepdims=True))
            i = drin(V[F].mean(1) + n * .25)
            for m, w in ((mat, i), (mat + 'A', ~i)):
                if w.any():
                    k, q = np.unique(F[w], return_inverse=True)
                    neu.setdefault((gr, m), []).append((V[k], N[k], U[k], C[k], q.reshape(F[w].shape)))
    g.ch = neu
    return g
