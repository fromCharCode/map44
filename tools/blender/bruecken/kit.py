"""Baukasten der Elbbrücken: Flächen mit Bauteilkoordinaten für die bridge_*- und eb_*-Shader.

Brückensystem: s längs (Nord +), t quer (Ost +), y Höhe im Spiel. In Blender liegt s auf +Y, t auf +X, y auf +Z,
nach dem Export also s auf -Z, t auf +X, y auf +Y. Lage und Drehung der Brücke stehen in der JSON daneben.

Je Fläche: UV in Metern (u längs des Bauteils, v quer dazu), UV2 = (Abstand unter der Oberkante, Höhe über dem Fuß),
Farbe = (Verdeckung, Bauart / 16, Blechbreite / 2, im Wasser). Netze werden nach Material und Abschnitt getrennt,
damit Sichtbarkeit und LOD je Abschnitt greifen und die Punktgenauigkeit der gepackten Netze unter 1 mm bleibt.
"""
import json
import math
import os
import runpy
import struct
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

DATA = os.environ.get("MAP44_DATA", os.path.expanduser("~/Library/Application Support/Godot/app_userdata/Dresden/data"))

# Bauarten (scripts/bridge_parts.gd)
C_SIDE, C_PIER, C_SOFFIT, C_KAPPE = 0, 1, 2, 3
S_WELD, S_RIVET, S_CAST, S_RAIL = 0, 1, 2, 3


def V(*a):
    return np.array(a, float)


def unit(v):
    v = np.asarray(v, float)
    return v / max(np.linalg.norm(v), 1e-12)


# Fernfassung: das Bauskript läuft ein zweites Mal, Kleinteile entfallen, Querschnitte und Stationen werden auf GROB_TOL ausgedünnt.
# Die Netzvereinfachung beim Import greift an scharfkantigen Einzelteilen kaum (80 % der Dreiecke blieben auch in 600 m Entfernung).
GROB = [False]
GROB_TOL = 0.05
LEUCHTET = ("leuchte_licht", "lichtband", "pfeil_gruen", "kreuz_rot", "tempo_50")      # nachts weit zu sehen, bleiben immer


def _klein(P):
    """zu klein, um aus 150 m noch einen Bildpunkt zu füllen"""
    P = np.asarray(P, float).reshape(-1, 3)
    P = P - P.mean(0)
    d = np.linalg.svd(P, full_matrices=False)[2]
    x = np.sort(np.ptp(P @ d.T, axis=0))
    return x[2] < 0.6 or (x[1] < 0.32 and x[2] < 2.6) or (x[1] < 0.2 and x[2] < 4.0) or x[1] < 0.045


def _duenn(X, tol, zu=False):
    """Nummern der Punkte, die ein Linienzug braucht, damit kein Punkt weiter als tol abweicht. X: (Punkte, Kanäle, 3), geprüft wird
    jeder Kanal für sich gegen die Gerade zwischen den Nachbarn (Verfahren nach Douglas und Peucker)"""
    n = len(X)
    if n < 3:
        return list(range(n))

    def teil(a, b):
        if b - a < 2:
            return []
        p, q = X[a], X[b % n]
        d = q - p
        l2 = np.maximum((d * d).sum(1), 1e-12)
        best, bi = -1.0, a
        for i in range(a + 1, b):
            f = np.clip((((X[i] - p) * d).sum(1) / l2), 0, 1)
            w = float(np.linalg.norm(X[i] - p - d * f[:, None], axis=1).max())
            if w > best:
                best, bi = w, i
        return [] if best <= tol else teil(a, bi) + [bi] + teil(bi, b)
    if not zu:
        return [0] + teil(0, n - 1) + [n - 1]
    j = int(np.linalg.norm(X - X[0], axis=2).max(1).argmax())      # Umlauf: Startpunkt und fernster Gegenpunkt bleiben
    r = [0] + teil(0, j) + [j] + teil(j, n)
    return r if len(r) > 2 else list(range(n))


class Boden:
    """Gelände, wie das Spiel es zeichnet: Eckpunkte auf ganzen Metern, dort das Mittel der vier Rasterzellen ringsum"""
    def __init__(self, tile, origin, axis):
        e, n = (int(x) for x in tile.split("_"))
        self.x0, self.z0 = e * 1000 - 411000, 5656200 - (n + 2) * 1000
        h = np.fromfile(os.path.join(DATA, "tiles", tile, "terrain.f32"), np.float32).reshape(2000, 2000)
        self.v = np.zeros((2001, 2001), np.float32)
        self.v[1:2000, 1:2000] = (h[1:, 1:] + h[:-1, 1:] + h[1:, :-1] + h[:-1, :-1]) / 4
        self.o, a = np.array(origin, float), np.array(axis, float) / math.hypot(*axis)
        self.a, self.q = a, np.array([-a[1], a[0]])

    def __call__(self, s, t):
        x, z = self.o + self.a * s + self.q * t - (self.x0, self.z0)
        i, j = min(max(int(x), 1), 1998), min(max(int(z), 1), 1998)
        fx, fz = x - i, z - j
        a, b, c, d = (float(self.v[j + m, i + n]) for m, n in ((0, 0), (0, 1), (1, 0), (1, 1)))
        return a + (b - a) * fx + (c - a) * fz if fx + fz <= 1 else d + (c - d) * (1 - fx) + (b - d) * (1 - fz)

    def weg(self, s, t, y, rest):
        """Höhe eines Weges, der nirgends unter dem Boden liegt: y oder 2 cm über der höchsten Stelle im Umkreis von 60 cm.
        rest: Weglänge bis zum Ende der Rampe. Dort liegt er 1 cm über dem Boden und endet mit gerader Kante; tauchte er in den
        Boden ein, zeichnete das Raster eine gezackte Linie"""
        f = min(max(rest, 0.0), 1.0)
        r = 0.15 + 0.45 * f
        return max(y, max(self(s + a * r, t + b * r) for a in (-1, -0.5, 0, 0.5, 1) for b in (-1, -0.5, 0, 0.5, 1)) + 0.01 + 0.01 * f)


class Kit:
    def __init__(self, chunk=60.0):
        self.chunk = chunk
        self.grund = None
        self.b = {}
        self.grob = GROB[0]

    def _bucket(self, mat, s):
        k = (mat, int(math.floor(s / self.chunk + 0.5)))
        if k not in self.b:
            self.b[k] = {"p": [], "n": [], "uv": [], "uv2": [], "c": []}
        return self.b[k]

    def tri(self, mat, P, N, UV, kind=0, width=1.0, top=None, base=None, wet=0.0, key=None, uv2=None):
        b = self._bucket(mat, (P[0][0] + P[1][0] + P[2][0]) / 3 if key is None else key)
        P = [np.asarray(p, float) for p in P]
        N = [N] * 3 if np.ndim(N) == 1 else N
        g = np.cross(P[1] - P[0], P[2] - P[0])
        # (s,t,y) ist linkshändig zur Blenderlage (t,s,y): Umlauf danach richten
        flip = np.dot(g, N[0]) > 0
        if np.dot(g, g) < 1e-12:
            return
        for i in ((0, 2, 1) if flip else (0, 1, 2)):
            b["p"].append(P[i])
            b["n"].append(unit(N[i]))
            b["uv"].append(UV[i])
            y = P[i][2]
            b["uv2"].append(uv2[i] if uv2 is not None else ((top - y) if top is not None else 3.0, (y - base) if base is not None else 30.0))
            b["c"].append((1.0, kind / 16.0, min(width / 2.0, 1.0), wet))

    def quad(self, mat, a, b, c, d, n=None, uv=None, **kw):
        """a-b-c-d im Umlauf; n zeigt nach außen; UV: u entlang a-b, v entlang a-d; uv2 je Ecke ersetzt die Abstände zu Oberkante und Fuß"""
        a, b, c, d = (np.asarray(q, float) for q in (a, b, c, d))
        if n is None:
            n = unit(np.cross(c - a, d - b))
        if uv is None:
            lu = np.linalg.norm(b - a)
            lv = np.linalg.norm(d - a)
            uv = [(0, 0), (lu, 0), (np.linalg.norm(c - d), lv), (0, lv)]
            kw.setdefault("width", lv)
        nn = [n] * 4 if np.ndim(n) == 1 else n
        kw.setdefault("key", (a[0] + b[0] + c[0] + d[0]) / 4)
        w = kw.pop("uv2", None)
        for i, j, m in ((0, 1, 2), (0, 2, 3)):
            q = (a, b, c, d)
            self.tri(mat, (q[i], q[j], q[m]), [nn[i], nn[j], nn[m]], (uv[i], uv[j], uv[m]), uv2=w and (w[i], w[j], w[m]), **kw)

    def profil(self, mat, L, pts, **kw):
        """Fernteil: Kantenzug (quer, Höhe) im Uhrzeigersinn, von x = 0 aus gesehen, über die Feldlänge L gezogen, je Kante eine Fläche nach außen"""
        for (a, b), (c, d) in zip(pts[:-1], pts[1:]):
            self.quad(mat, V(0, a, b), V(L, a, b), V(L, c, d), V(0, c, d), unit(V(0, b - d, c - a)), kind=S_RAIL, **kw)

    def doppel(self, mat, x0, x1, t0, t1, z0, z1):
        """Fernteil: nur Vorder- und Rückseite eines liegenden Stabs"""
        for t, e in ((t0, -1), (t1, 1)):
            self.quad(mat, V(x0, t, z0), V(x1, t, z0), V(x1, t, z1), V(x0, t, z1), V(0, e, 0), kind=S_RAIL)

    def poly(self, mat, pts, n, uax, vax, **kw):
        """ebenes konvexes Vieleck, UV aus zwei Achsen"""
        pts = [np.asarray(p, float) for p in pts]
        uv = [(float(p @ uax), float(p @ vax)) for p in pts]
        kw.setdefault("key", sum(p[0] for p in pts) / len(pts))
        for i in range(1, len(pts) - 1):
            self.tri(mat, (pts[0], pts[i], pts[i + 1]), n, (uv[0], uv[i], uv[i + 1]), **kw)

    def sweep(self, mat, secs, kind=0, closed=True, caps=(True, True), u=None, top=None, base=None, smooth=False,
              flip=1.0, wet=0.0, kinds=None):
        """secs: je Station die Punkte des Querschnitts (gleiche Zahl, gleicher Umlauf). Jede Kante des Querschnitts
        wird ein Streifen mit eigener Blechbreite; closed schließt den Umlauf, caps die Enden. flip wendet nur offene Flächen."""
        secs = [[np.asarray(p, float) for p in q] for q in secs]
        m = len(secs[0])
        cen = [sum(q) / m for q in secs]
        if u is None:
            u = [0.0]
            for i in range(1, len(secs)):
                u.append(u[-1] + float(np.linalg.norm(cen[i] - cen[i - 1])))
        if self.grob:
            if mat not in LEUCHTET and _klein(secs):
                return
            X = np.array(secs)
            J = _duenn(X.transpose(1, 0, 2), GROB_TOL, closed)
            I = _duenn(X[:, J], GROB_TOL)
            secs = [[secs[i][j] for j in J] for i in I]
            u, m = [u[i] for i in I], len(J)
            top, base = ([x[min(i, len(x) - 1)] for i in I] if isinstance(x, (list, tuple)) else x for x in (top, base))
            kinds = [kinds[j] for j in J if j < len(kinds)] if kinds else None
            cen = [sum(q) / m for q in secs]
        for j in range(m if closed else m - 1):
            k = (j + 1) % m
            for i in range(len(secs) - 1):
                a, b, c, d = secs[i][j], secs[i + 1][j], secs[i + 1][k], secs[i][k]
                n = np.cross(c - a, d - b)
                if np.dot(n, n) < 1e-14:
                    continue
                n = unit(n)
                if closed:
                    if np.dot(n, (a + b + c + d) / 4 - (cen[i] + cen[i + 1]) / 2) < 0 and _convex(secs[i]):
                        n = -n
                    elif not _convex(secs[i]):
                        n = n * _turn(secs[i], cen[min(i + 1, len(cen) - 1)] - cen[max(i - 1, 0)])
                n = n * (1.0 if closed else flip)
                w0, w1 = np.linalg.norm(d - a), np.linalg.norm(c - b)
                self.quad(mat, a, b, c, d, n, [(u[i], 0), (u[i + 1], 0), (u[i + 1], w1), (u[i], w0)],
                          kind=kinds[j] if kinds else kind, width=max(w0, w1), wet=wet,
                          top=top[i] if isinstance(top, (list, tuple)) else top,
                          base=base[i] if isinstance(base, (list, tuple)) else base)
        if closed and caps:
            for e, on in ((0, caps[0]), (-1, caps[1])):
                if not on:
                    continue
                d = unit(cen[0] - cen[1]) if e == 0 else unit(cen[-1] - cen[-2])
                q = secs[e]
                ax = unit(q[1] - q[0])
                ay = unit(np.cross(d, ax))
                nn = unit(np.cross(q[1] - q[0], q[2] - q[1]))
                nn = nn if np.dot(nn, d) > 0 else -nn
                w = max(abs(float((p - q[0]) @ ay)) for p in q)
                if _convex(q):
                    self.poly(mat, q, nn, ax, ay, kind=kind, width=w)
                else:
                    for t3 in _ears(q, nn):
                        self.poly(mat, t3, nn, ax, ay, kind=kind, width=w)

    def box(self, mat, c, ax, ay, az, kind=0, **kw):
        """Quader: Mitte c, Halbachsen ax (Länge), ay, az"""
        c, ax, ay, az = (np.asarray(q, float) for q in (c, ax, ay, az))
        self.sweep(mat, [[c + e * ax + i * ay + j * az for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for e in (-1, 1)],
                   kind, **kw)

    def beam(self, mat, p0, p1, w0, h0, w1=None, h1=None, side=None, lip=0.0, tf=0.03, n=1, kind=0, caps=(False, False), **kw):
        """Kastenträger von p0 nach p1. w quer (side), h senkrecht zur Achse. lip: Überstand der Gurtbleche über die
        Stege, tf Gurtdicke. Alle Kanten gefast, damit sie Licht fangen."""
        p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
        w1, h1 = w0 if w1 is None else w1, h0 if h1 is None else h1
        ax = unit(p1 - p0)
        sd = unit(side if side is not None else np.cross(ax, V(0, 0, 1)))
        up = unit(np.cross(sd, ax))
        secs = []
        for i in range(n + 1):
            f = i / n
            secs.append(boxsec(p0 + (p1 - p0) * f, sd, up, w0 + (w1 - w0) * f, h0 + (h1 - h0) * f, lip, tf))
        self.sweep(mat, secs, kind, caps=caps, **kw)

    def plate(self, mat, pts, n, th, kind=0, edges=True, immer=False, **kw):
        """Blech: ebenes Vieleck (auch einspringend) der Dicke th, Normale n. immer: bleibt in der Fernfassung vollständig (tragende
        Teile, an denen andere hängen)"""
        n = unit(n)
        pts = [np.asarray(p, float) for p in pts]
        if self.grob:
            if mat not in LEUCHTET and not immer and _klein(pts):
                return
            edges = edges and (immer or th > 0.10)
        ax = unit(pts[1] - pts[0])
        ay = np.cross(n, ax)
        w = max(float(p @ ay) for p in pts) - min(float(p @ ay) for p in pts)
        tr = [pts] if _convex(pts) else _ears(pts, n)
        for sg in (1, -1):
            for q in tr:
                self.poly(mat, [p + n * sg * th / 2 for p in q], n * sg, ax, ay, kind=kind, width=w, **kw)
        if edges:
            m = len(pts)
            area = sum(np.dot(np.cross(pts[i] - pts[0], pts[(i + 1) % m] - pts[0]), n) for i in range(m))
            for i in range(m):
                a, b = pts[i], pts[(i + 1) % m]
                e = np.cross(b - a, n) * (1 if area > 0 else -1)
                if np.dot(e, e) < 1e-12:
                    continue
                self.quad(mat, a - n * th / 2, b - n * th / 2, b + n * th / 2, a + n * th / 2, unit(e), kind=kind, **kw)

    def tube(self, mat, pts, r, seg=8, kind=S_RAIL, caps=(True, True), immer=False, **kw):
        """Rundrohr entlang eines Linienzugs, glatt schattiert. immer: bleibt auch in der Fernfassung (Tragseile)"""
        pts = [np.asarray(p, float) for p in pts]
        if self.grob:
            if not immer and (mat not in LEUCHTET and _klein([p + d for p in pts for d in (V(r, 0, 0), V(-r, 0, 0), V(0, r, 0), V(0, -r, 0), V(0, 0, r), V(0, 0, -r))]) or r < 0.022):
                return
            pts = [pts[i] for i in _duenn(np.array(pts)[:, None], GROB_TOL)]
            seg = min(seg, 4 if r < 0.12 else (6 if r < 0.4 else 10))
        rings = []
        for i, p in enumerate(pts):
            d = unit(pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)])
            a = np.cross(d, V(0, 0, 1))
            a = unit(a) if np.dot(a, a) > 1e-6 else V(1, 0, 0)
            b = np.cross(a, d)
            rings.append([(math.cos(2 * math.pi * k / seg) * a + math.sin(2 * math.pi * k / seg) * b) for k in range(seg)] + [d])
        u = 0.0
        for i in range(len(pts) - 1):
            l = float(np.linalg.norm(pts[i + 1] - pts[i]))
            for k in range(seg):
                q = (k + 1) % seg
                a, b, c, d = rings[i][k], rings[i + 1][k], rings[i + 1][q], rings[i][q]
                w = 2 * math.pi * r / seg
                self.quad(mat, pts[i] + a * r, pts[i + 1] + b * r, pts[i + 1] + c * r, pts[i] + d * r, [a, b, c, d],
                          [(u, k * w), (u + l, k * w), (u + l, k * w + w), (u, k * w + w)], kind=kind, width=2 * math.pi * r, **kw)
            u += l
        for e, on in ((0, caps[0]), (-1, caps[1])):
            if on:
                n = rings[e][seg] * (-1 if e == 0 else 1)
                self.poly(mat, [pts[e] + q * r for q in rings[e][:seg]], n, rings[e][0], rings[e][seg // 4], kind=kind, width=2 * r)

    # ---------------------------------------------------------------------------------------------- Ausgabe
    def split(self, mats, edge, where=None):
        """Lange Kanten halbieren, bis keine länger als edge ist. Ob geteilt wird, hängt nur an der Kante selbst, deshalb
        bleiben Nachbardreiecke dicht. Nötig, wo die Verdeckung je Eckpunkt große Flächen sonst als Ganzes verdunkelt."""
        for (m, _), b in self.b.items():
            if m not in mats:
                continue
            q = ("p", "n", "uv", "uv2", "c")
            todo = [[tuple(np.asarray(b[a][i + j], float) for a in q) for j in range(3)] for i in range(0, len(b["p"]), 3)]
            done = []
            while todo:
                t = todo.pop()
                if where is not None and not where(sum(v[0] for v in t) / 3):
                    done.append(t)
                    continue
                le = [float(np.linalg.norm(t[(j + 1) % 3][0] - t[j][0])) for j in range(3)]
                j = max(range(3), key=lambda x: le[x])
                if le[j] <= edge:
                    done.append(t)
                    continue
                a, c, o = t[j], t[(j + 1) % 3], t[(j + 2) % 3]
                h = [(x + y) / 2 for x, y in zip(a, c)]
                h[1] = unit(h[1])
                todo += [[a, tuple(h), o], [tuple(h), c, o]]
            for x, a in enumerate(q):
                b[a] = [v[x] if a in ("p", "n") else tuple(v[x]) for t in done for v in t]

    def gruenden(self, tile, origin, axis, mats, tief=0.35, spalt=2.2):
        """Wände, deren Unterkante über dem gezeichneten Boden endet, bis unter das Gelände verlängern. mats: Stoffe der Wände.
        Es zählt nur eine Unterkante, unter der im Umkreis von 0,75 m kein anderes Bauteil liegt."""
        self.grund = (tile, origin, axis, mats, tief, spalt)
        if not os.path.exists(os.path.join(DATA, "tiles", tile, "terrain.f32")):
            print("ohne Kartendaten, Wände nicht verlängert")
            return
        boden = Boden(tile, origin, axis)
        lo = {}
        for b in self.b.values():
            P = np.array(b["p"], float).reshape(-1, 3, 3)
            n = np.clip(np.ceil(np.linalg.norm(P[:, [1, 2, 0]] - P, axis=2).max(1) / 0.3), 1, 80).astype(int)
            for q in np.unique(n):
                g = np.array([(x / q, y / q) for x in range(q + 1) for y in range(q + 1 - x)])
                T = P[n == q]
                for t in np.array_split(T, max(1, len(T) * len(g) // 1000000)):
                    X = (t[:, None, 0] * (1 - g.sum(1))[None, :, None] + t[:, None, 1] * g[None, :, :1] + t[:, None, 2] * g[None, :, 1:]).reshape(-1, 3)
                    c = np.floor(X[:, :2] * 2).astype(np.int64)
                    key = (c[:, 0] + 5000) * 20000 + c[:, 1] + 10000
                    o = np.lexsort((X[:, 2], key))
                    f = np.r_[True, key[o][1:] != key[o][:-1]]
                    for a, y in zip(key[o][f].tolist(), X[o][f][:, 2].tolist()):
                        lo[a] = min(y, lo.get(a, 1e9))
        neu, tiefste = 0, 0.0
        for (m, ci), b in list(self.b.items()):
            if m not in mats:
                continue
            for i in range(0, len(b["p"]), 3):
                e = sorted(range(i, i + 3), key=lambda j: b["p"][j][2])
                p, q, r = (b["p"][j] for j in e)
                nn = b["n"][e[0]]
                L = math.hypot(q[0] - p[0], q[1] - p[1])
                if abs(nn[2]) > 0.5 or r[2] - q[2] < 0.02 or L < 0.05 or abs(q[2] - p[2]) > 0.6 * L:
                    continue
                N = max(1, math.ceil(L))
                X = [p + (q - p) * f / N for f in range(N + 1)]
                G = [min(boden(x[0], x[1]), boden(x[0] + nn[0] * 0.5, x[1] + nn[1] * 0.5)) for x in X]
                uv = [np.array(b["uv"][j], float) for j in e]
                # Richtung der Bauteilkoordinaten nach unten: aus der dritten Ecke, ohne den Anteil längs der Kante
                w = (q - p) / max(np.linalg.norm(q - p), 1e-9)
                h = r - p - w * float((r - p) @ w)
                duv = (uv[2] - uv[0] - (uv[1] - uv[0]) * float((r - p) @ w) / max(np.linalg.norm(q - p), 1e-9)) / max(h[2], 1e-6)
                for j in range(N):
                    a, c, ga, gc = X[j], X[j + 1], G[j], G[j + 1]
                    mi = (a + c) / 2
                    k = (int(math.floor(mi[0] * 2)) + 5000) * 20000 + int(math.floor(mi[1] * 2)) + 10000
                    unten = min(lo.get(k + dx * 20000 + dy, 1e9) for dx in (-1, 0, 1) for dy in (-1, 0, 1))
                    lu = max(a[2] - ga, c[2] - gc)
                    if unten < mi[2] - 0.08 or lu < 0.0 or lu > spalt:
                        continue
                    a1, c1 = V(a[0], a[1], min(ga, a[2]) - tief), V(c[0], c[1], min(gc, c[2]) - tief)
                    ua, uc = uv[0] + (uv[1] - uv[0]) * j / N, uv[0] + (uv[1] - uv[0]) * (j + 1) / N
                    top = b["uv2"][e[0]][0] + p[2]
                    col = b["c"][e[0]]
                    self.quad(m, a1, c1, c, a, nn, [tuple(ua - duv * (a[2] - a1[2])), tuple(uc - duv * (c[2] - c1[2])), tuple(uc), tuple(ua)], key=ci * self.chunk,
                              uv2=[(top - a1[2], a1[2] - ga), (top - c1[2], c1[2] - gc), (top - c[2], c[2] - gc), (top - a[2], a[2] - ga)], kind=int(round(col[1] * 16)), width=col[2] * 2, wet=col[3])
                    neu += 1
                    if lu > tiefste:
                        tiefste, wo = lu, mi
        print("Wände bis in den Boden verlängert:", neu, "Stücke", "größte Lücke %.2f m bei s %.1f t %.1f" % (tiefste, wo[0], wo[1]) if tiefste else "")

    def bake_ao(self, rays=28, reach=6.0, skip=(), blockers=(), late=(), lift=None):
        """Verdeckung je Eckpunkt aus Strahlen gegen das ganze Modell: Untersichten, Kehlen und Zwickel werden dunkler.
        late: Stoffe, die selbst nichts verdecken, aber Verdeckung erhalten (Bemalung). lift: Eckpunkte, die im Boden stecken
        (Höhe über base kleiner als lift), werden in ihrer Fläche bis auf diese Höhe gehoben und erst dort gemessen, sonst
        zieht sich ihr Schwarz über das ganze Dreieck.
        Fernteile (Endung _fern) liegen in ihren Nahteilen: Sie verdecken nichts und erhalten deren Mittelwert. Mittelteile
        (Endung _mittel) werden für sich gemessen. Vorher werden alle Netze an den Abschnittsgrenzen geteilt, damit Nah- und
        Fernfassung benachbarter Abschnitte lückenlos aneinanderstoßen."""
        import abschnitte
        abschnitte.schneide(self)
        mitte = Kit(self.chunk)
        mitte.b = {q: b for q, b in self.b.items() if q[0].endswith("_mittel")}
        skip = tuple(skip) + tuple({m for m, _ in self.b if m.endswith(("_fern", "_mittel"))})
        if mitte.b:
            mitte._ao(rays, reach, (), (), (), lift)
        self._ao(rays, reach, skip, blockers, late, lift)
        for (m, _), b in self.b.items():
            nah = [c[0] for (q, _), n in self.b.items() if m == q + "_fern" and q != "gelaender" for c in n["c"]]
            if nah:
                b["c"] = [(sum(nah) / len(nah), *c[1:]) for c in b["c"]]

    def _ao(self, rays, reach, skip, blockers, late, lift):
        P, F, FN = [], [], []
        for (m, _), b in self.b.items():
            if m in skip or m in late:
                continue
            o = len(P)
            P += [Vector(p) for p in b["p"]]
            F += [(o + i, o + i + 1, o + i + 2) for i in range(0, len(b["p"]), 3)]
            FN += [Vector(b["n"][i]) for i in range(0, len(b["p"]), 3)]
        for tr in blockers:
            o = len(P)
            P += [Vector(p) for p in tr]
            F.append((o, o + 1, o + 2))
            FN.append(None)
        if not F:
            return
        tree = BVHTree.FromPolygons(P, F, all_triangles=True)
        g = (1 + 5 ** 0.5) / 2
        dirs = []
        for i in range(rays):
            z = math.sqrt((i + 0.5) / rays)
            r = math.sqrt(1 - z * z)
            f = 2 * math.pi * i / g
            dirs.append((r * math.cos(f), r * math.sin(f), z))
        memo = {}
        for (m, _), b in self.b.items():
            if m in skip:
                continue
            for i in range(len(b["p"])):
                p, n = b["p"][i], b["n"][i]
                if lift is not None and b["uv2"][i][1] < lift:
                    w = V(0, 0, 1) - n * n[2]
                    if w[2] > 0.1:
                        p = p + w * ((lift - b["uv2"][i][1]) / w[2])
                k = (round(p[0], 2), round(p[1], 2), round(p[2], 2), round(n[0], 1), round(n[1], 1), round(n[2], 1))
                if k not in memo:
                    t = unit(np.cross(n, V(0, 0, 1) if abs(n[2]) < 0.9 else V(1, 0, 0)))
                    q = np.cross(n, t)
                    # Leicht zur Dreiecksmitte gerückt, sonst startet der Strahl genau in der Kehle. Steckt der Punkt in einem
                    # Nachbarbauteil (viele Strahlen treffen Rückseiten oder alles ist dicht), weiter zur Mitte hin messen:
                    # Sonst färbt das verdeckte Ende das ganze Bauteil schwarz.
                    j = i - i % 3
                    c = (b["p"][j] + b["p"][j + 1] + b["p"][j + 2]) / 3 + (p - b["p"][i])
                    f0 = min(0.12 / max(np.linalg.norm(c - p), 1e-6), 0.3)
                    best = 0.0
                    for f in (f0, 0.15, 0.3, 0.5, 0.7, 0.9):
                        if f < f0:
                            continue
                        o = Vector(p + (c - p) * f + n * 0.015)
                        s, back = 0.0, 0
                        for dx, dy, dz in dirs:
                            d = Vector(t * dx + q * dy + n * dz)
                            h = tree.ray_cast(o, d, reach)
                            s += 1.0 if h[0] is None else min(h[3] / reach, 1.0) ** 1.5
                            back += h[0] is not None and FN[h[2]] is not None and FN[h[2]].dot(d) > 0
                        if back <= 0.3 * rays:
                            best = max(best, s / rays)
                            if best > 0.08:
                                break
                    memo[k] = best
                c = b["c"][i]
                b["c"][i] = (max(memo[k], 0.05), c[1], c[2], c[3])

    def fern(self, datei, mats, nach=None, **ao):
        """Fernfassung aus einem zweiten Durchlauf des Bauskripts, Netze mit Vorsilbe FERN_. nach(g) ergänzt, was main() nach parts() tut"""
        GROB[0] = True
        try:
            g = runpy.run_path(datei, run_name="fern")
            g["parts"]()
            if nach:
                nach(g)
        finally:
            GROB[0] = False
        f = g["k"]
        if self.grund:
            f.gruenden(*self.grund)
        f.bake_ao(rays=12, **ao)
        obs = f.build(mats, "FERN_")
        # Jeder Abschnitt der Nahfassung braucht sein Gegenstück, sonst fehlt dort ab 150 m ein Stück Brücke
        fehlt = sorted({c for _, c in self.b} - {c for _, c in f.b})
        print("Fernfassung", f.tris(), "statt", self.tris(), "Netze", len(obs), "Abschnitte ohne Gegenstück", fehlt)
        return f

    def tris(self):
        return sum(len(b["p"]) // 3 for b in self.b.values())

    def build(self, mats, prefix=""):
        """Netzobjekte anlegen; mats: Name -> (Farbe hex, Rauheit, Metall) nur für die Vorschau"""
        obs = []
        for (m, ci), b in sorted(self.b.items()):
            b = {q: np.array(v, float) for q, v in b.items()}
            P = b["p"][:, [1, 0, 2]]
            me = bpy.data.meshes.new("%s%s_%+03d" % (prefix, m, ci))
            # gleiche Ecken zusammenlegen (sonst dreifache Punktzahl)
            key = np.round(np.c_[P * 2, b["n"][:, [1, 0, 2]] * 0.05, b["uv"], b["uv2"] * 0.1, b["c"] * 0.2], 3)
            _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
            inv = inv.reshape(-1)
            # entartete Dreiecke weglassen: Blender stürzt sonst beim Setzen der Normalen ab
            t = inv.reshape(-1, 3)
            keep = np.repeat((t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2]), 3)
            inv = inv[keep]
            b = {q: v[keep] for q, v in b.items()}
            n = len(inv)
            if n == 0:
                continue
            me.vertices.add(len(first))
            me.vertices.foreach_set("co", P[first].astype(np.float32).ravel())
            me.loops.add(n)
            me.loops.foreach_set("vertex_index", inv.astype(np.int32))
            me.polygons.add(n // 3)
            me.polygons.foreach_set("loop_start", np.arange(0, n, 3, dtype=np.int32))
            me.polygons.foreach_set("use_smooth", np.ones(n // 3, bool))
            u1 = me.uv_layers.new(name="UVMap")
            uv = b["uv"].astype(np.float32)
            uv[:, 1] = 1.0 - uv[:, 1]          # der Export spiegelt V zurück
            u1.data.foreach_set("uv", uv.ravel())
            u2 = me.uv_layers.new(name="UV2")
            uv = b["uv2"].astype(np.float32)
            uv[:, 1] = 1.0 - uv[:, 1]
            u2.data.foreach_set("uv", uv.ravel())
            ca = me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER")
            ca.data.foreach_set("color", b["c"].astype(np.float32).ravel())
            me.color_attributes.active_color = ca
            me.update(calc_edges=True)
            me.normals_split_custom_set(b["n"][:, [1, 0, 2]].astype(np.float32))
            me.materials.append(material(m, mats))
            ob = bpy.data.objects.new(me.name, me)
            bpy.context.scene.collection.objects.link(ob)
            obs.append(ob)
        return obs


def boxsec(c, sd, up, w, h, lip=0.0, tf=0.03, ch=0.015):
    """Kastenquerschnitt; mit lip stehen die Gurtbleche über (Kontur im Umlauf, einspringend)"""
    a, b = w / 2, h / 2
    if lip <= 0:
        q = [(-a + ch, -b), (a - ch, -b), (a, -b + ch), (a, b - ch), (a - ch, b), (-a + ch, b), (-a, b - ch), (-a, -b + ch)]
    else:
        i = a - lip
        q = [(-a, -b), (a, -b), (a, -b + tf), (i, -b + tf), (i, b - tf), (a, b - tf), (a, b), (-a, b), (-a, b - tf), (-i, b - tf),
             (-i, -b + tf), (-a, -b + tf)]
    return [c + sd * x + up * y for x, y in q]


def _basis(q):
    n = np.zeros(3)
    for i in range(1, len(q) - 1):
        n += np.cross(q[i] - q[0], q[i + 1] - q[0])
    return n


def _convex(q):
    n = unit(_basis(q))
    m = len(q)
    for i in range(m):
        if np.dot(np.cross(q[(i + 1) % m] - q[i], q[(i + 2) % m] - q[(i + 1) % m]), n) < -1e-7:
            return False
    return True


def _turn(q, ax):
    """+1/-1: Vorzeichen, mit dem Kante x Achse nach außen zeigt (für einspringende Querschnitte)"""
    n = _basis(q)
    # Streifennormale = (c-a) x (d-b) mit a->b entlang ax, a->d entlang der Kante = 2 * ax x Kante
    return -1.0 if np.dot(n, ax) > 0 else 1.0


def _ears(pts, n):
    """einspringendes Vieleck in Dreiecke zerlegen (Ohrenverfahren)"""
    q = list(pts)
    if np.dot(_basis(q), n) < 0:
        q.reverse()
    out = []
    guard = 0
    while len(q) > 3 and guard < 500:
        guard += 1
        m = len(q)
        for i in range(m):
            a, b, c = q[i - 1], q[i], q[(i + 1) % m]
            if np.dot(np.cross(b - a, c - b), n) <= 1e-9:
                continue
            ok = True
            for j in range(m):
                p = q[j]
                if p is a or p is b or p is c:
                    continue
                if all(np.dot(np.cross(y - x, p - x), n) > -1e-9 for x, y in ((a, b), (b, c), (c, a))):
                    ok = False
                    break
            if ok:
                out.append([a, b, c])
                q.pop(i)
                break
        else:
            q.pop(0)
    out.append(q)
    return out


def hexrgb(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


def material(name, mats):
    m = bpy.data.materials.get(name)
    if m is None:
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        col, rough, metal = mats.get(name, ("#999999", 0.6, 0.0))
        b.inputs["Base Color"].default_value = (*hexrgb(col), 1.0)
        b.inputs["Roughness"].default_value = rough
        b.inputs["Metallic"].default_value = metal
    return m


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def empty(name, s, t, y):
    o = bpy.data.objects.new(name, None)
    o.location = (t, s, y)
    bpy.context.scene.collection.objects.link(o)
    return o


def export(path):
    vor = {o.name: sum(p.loop_total - 2 for p in o.data.polygons) for o in bpy.context.scene.objects if o.type == "MESH"}
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", export_yup=True, export_apply=False, export_normals=True,
                              export_texcoords=True, export_vertex_color="ACTIVE", export_all_vertex_colors=False,
                              export_materials="EXPORT", export_animations=False, export_cameras=False, export_lights=False,
                              export_tangents=False)
    # Gegenprobe: Kommt jedes Netz mit allen Dreiecken in der Datei an?
    roh = open(path, "rb").read()
    j = json.loads(roh[20:20 + struct.unpack("<I", roh[12:16])[0]])
    nach = {n["name"]: sum(j["accessors"][q["indices"]]["count"] // 3 for q in j["meshes"][n["mesh"]]["primitives"]) for n in j["nodes"] if "mesh" in n}
    ab = {n: (v, nach.get(n, 0)) for n, v in vor.items() if v != nach.get(n, 0)}
    print("VERGLEICH %s: %d Netze, %d Dreiecke vorher, %d nachher, abweichend %s" % (os.path.basename(path), len(vor), sum(vor.values()), sum(nach.values()), ab))


def args():
    return sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def smoothstep(a, b, x):
    x = min(max((x - a) / (b - a), 0.0), 1.0)
    return x * x * (3 - 2 * x)


class Line:
    """stückweise lineare Kurve"""

    def __init__(self, pts):
        self.x = [p[0] for p in pts]
        self.y = [p[1] for p in pts]

    def __call__(self, x):
        return float(np.interp(x, self.x, self.y))


class Curve(Line):
    """glatte Kurve durch dieselben Stützstellen (kubisch, Steigung aus den Nachbarn)"""

    def __call__(self, x):
        X, Y, n = self.x, self.y, len(self.x)
        x = min(max(x, X[0]), X[-1])
        i = min(max(int(np.searchsorted(X, x)) - 1, 0), n - 2)
        m = [(Y[min(j + 1, n - 1)] - Y[max(j - 1, 0)]) / (X[min(j + 1, n - 1)] - X[max(j - 1, 0)]) for j in (i, i + 1)]
        h = X[i + 1] - X[i]
        t = (x - X[i]) / h
        return float((2 * t ** 3 - 3 * t * t + 1) * Y[i] + (t ** 3 - 2 * t * t + t) * h * m[0]
                     + (3 * t * t - 2 * t ** 3) * Y[i + 1] + (t ** 3 - t * t) * h * m[1])


def smoothed(f, half):
    """gleitendes Mittel über +-half: rundet die Knicke einer stückweise linearen Gradiente aus"""
    def g(x):
        k = np.linspace(-half, half, 21)
        return float(np.mean([f(x + d) for d in k]))
    return g
