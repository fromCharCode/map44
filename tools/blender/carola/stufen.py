"""Stufen der Schmuckteile: verringert ein Kit auf eine Zielzahl von Dreiecken (stufen.c) und rechnet Normalen und UV neu.

Jeder Stoff wird für sich verringert, die Zielzahl nach Dreiecken verteilt. UV und Bauart übernimmt jede Ecke vom nächsten ursprünglichen
Eckpunkt; das genügt für Guss und Eisen ohne gerichtetes Muster. Stein mit Fugen (Kragplatte, Pfeiler) wird nicht verringert.
"""
import ctypes as ct
import math

import numpy as np

import strahl
from kit import Kit


def normalen(p, t, knick):
    """Eckennormalen: Mittel der Nachbarflächen innerhalb des Knickwinkels, nach Winkel gewichtet"""
    a, b, c = (p[t[:, i]] for i in range(3))
    f = np.cross(b - a, c - a)
    fl = np.linalg.norm(f, axis=1, keepdims=True)
    f = f / np.maximum(fl, 1e-20)
    w = np.zeros((len(t), 3))
    for i in range(3):
        u, v = p[t[:, (i + 1) % 3]] - p[t[:, i]], p[t[:, (i + 2) % 3]] - p[t[:, i]]
        w[:, i] = np.arccos(np.clip((u * v).sum(1) / np.maximum(np.linalg.norm(u, axis=1) * np.linalg.norm(v, axis=1), 1e-20), -1, 1))
    ecke, drei = t.ravel(), np.repeat(np.arange(len(t)), 3)
    o = np.argsort(ecke, kind="stable")
    e, d, g = ecke[o], drei[o], w.ravel()[o]
    n = np.zeros((len(ecke), 3))
    ck = math.cos(math.radians(knick))
    anf = np.r_[0, np.nonzero(np.diff(e))[0] + 1, len(e)]
    for i, j in zip(anf[:-1], anf[1:]):
        F = f[d[i:j]]
        n[o[i:j]] = ((F @ F.T > ck) * g[i:j]) @ F
    l = np.linalg.norm(n, axis=1, keepdims=True)
    return np.where(l > 1e-9, n / np.maximum(l, 1e-20), f[drei])


def _zusammenhang(t, nv):
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    e = np.concatenate([t[:, [0, 1]], t[:, [1, 2]]])
    return connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (nv, nv)), directed=False)[1]


def _proben(p, abstand):
    """Punkte auf den Ursprungsdreiecken mit deren Nummer: Schwerpunkt, Ecken und bei großen Dreiecken ein Raster"""
    P = p.reshape(-1, 3, 3)
    n = len(P)
    O, I = [P.mean(1)] + [P[:, i] * .9 + P.mean(1) * .1 for i in range(3)], [np.arange(n)] * 4
    l = np.sqrt(np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1))
    for z in (2, 4, 8, 16):
        g = np.nonzero(l > abstand * z / 2)[0]
        for i in range(z + 1):
            for j in range(z + 1 - i):
                u, v = (i + .33) / (z + 1), (j + .33) / (z + 1)
                O.append(P[g, 0] * (1 - u - v) + P[g, 1] * u + P[g, 2] * v)
                I.append(g)
    return np.concatenate(O), np.concatenate(I)


def ein_stein(k):
    """Schmuckteile sind aus einem Block gehauen: u je Dreieck um ganze Stücke verschieben, bis es zwischen zwei Stoßfugen (0,255 bis 1,095 m) liegt"""
    for (m, _), b in k.b.items():
        if m.startswith("elbstein"):
            u = np.asarray(b["uv"], float).reshape(-1, 3, 2)
            c = (u[:, :, 0].min(1) + u[:, :, 0].max(1)) / 2
            u[:, :, 0] = np.clip(u[:, :, 0] - (np.round((c - .675) / .4) * .4)[:, None], .255, 1.095)
            b["uv"] = u.reshape(-1, 2).astype(np.float32)
    return k


def verringern(k, ziel, knick=45.0, grenze=1e9, rand=3.0, name=None, klein=0.0, immer=()):
    """neues Kit mit höchstens rund ziel Dreiecken; name: Umbenennung der Stoffe {alt: neu, None = weglassen}. klein: zusammenhängende
    Einzelteile, deren zweitgrößtes Maß darunter liegt, entfallen; immer: Stoffe, für die das nicht gilt. UV: vom nächsten Ursprungsdreieck
    gleicher Richtung geradlinig fortgesetzt, damit Fugenbilder maßstäblich bleiben; Verdeckung und Abstände vom nächsten Eckpunkt"""
    from scipy.spatial import cKDTree
    L = strahl.laden("stufen.c")
    aus = Kit(k.chunk)
    ges = k.tris()
    for (m, ci), b in k.b.items():
        p = np.asarray(b["p"], float)
        if not len(p) or (name and m in name and name[m] is None):
            continue
        _, i, t = np.unique(np.round(p, 4), axis=0, return_index=True, return_inverse=True)
        v = np.ascontiguousarray(p[i])
        t = t.reshape(-1, 3)
        # Dreiecke ohne Fläche (Flickstellen an T-Stößen) verdecken offene Ränder, ebene Wände schrumpften dann ohne Kosten zusammen
        Q = v[t]
        lang = np.linalg.norm(Q - np.roll(Q, -1, 1), axis=2).max(1)
        t = t[np.linalg.norm(np.cross(Q[:, 1] - Q[:, 0], Q[:, 2] - Q[:, 0]), axis=1) > 2e-4 * np.maximum(lang, 1e-9)]
        if klein and m not in immer:
            z = _zusammenhang(t, len(v))
            o = np.argsort(z, kind="stable")
            g = np.r_[0, np.nonzero(np.diff(z[o]))[0] + 1]
            d = np.sort(np.maximum.reduceat(v[o], g) - np.minimum.reduceat(v[o], g), axis=1)
            weg = (d[:, 1] < klein) & (d[:, 2] < klein * 12)
            t = t[~weg[z[t[:, 0]]]]
        if not len(t):
            continue
        t = np.ascontiguousarray(t, np.int32)
        neu = np.zeros(len(v), np.int32)
        n = L.verringere(v.ctypes.data_as(ct.c_void_p), len(v), t.ctypes.data_as(ct.c_void_p), len(t), int(min(ziel * (len(p) // 3) / ges, len(t))), ct.c_double(grenze), ct.c_double(rand), neu.ctypes.data_as(ct.c_void_p))
        t = t[:n]
        if not n:
            continue
        q = v[t.ravel()]
        nn = -normalen(v, t, knick)                            # Umlauf wie im Kit: Dreiecksnormale zeigt gegen die Außennormale
        N = np.asarray(b["n"], float)
        Q = q.reshape(-1, 3, 3)
        fn = -np.cross(Q[:, 1] - Q[:, 0], Q[:, 2] - Q[:, 0])
        fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-20)
        S, I = _proben(p, .8)
        P3 = p.reshape(-1, 3, 3)
        F = -np.cross(P3[:, 1] - P3[:, 0], P3[:, 2] - P3[:, 0])
        F /= np.maximum(np.linalg.norm(F, axis=1, keepdims=True), 1e-20)
        w = I[cKDTree(np.c_[S, F[I] * .35]).query(np.c_[Q.mean(1), fn * .35])[1]]
        A, U = P3[w], np.asarray(b["uv"], float).reshape(-1, 3, 2)[w]
        e1, e2 = A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]
        a11, a12, a22 = (e1 * e1).sum(1), (e1 * e2).sum(1), (e2 * e2).sum(1)
        det = a11 * a22 - a12 * a12
        ok = det > 1e-12 * np.maximum(a11, a22) ** 2 + 1e-18
        uv = np.zeros((len(Q), 3, 2))
        for j in range(3):
            d = Q[:, j] - A[:, 0]
            b1, b2 = (d * e1).sum(1), (d * e2).sum(1)
            x = np.where(ok, (b1 * a22 - b2 * a12) / np.where(ok, det, 1), 0)[:, None]
            y = np.where(ok, (b2 * a11 - b1 * a12) / np.where(ok, det, 1), 0)[:, None]
            du = (U[:, 1] - U[:, 0]) * x + (U[:, 2] - U[:, 0]) * y
            # UV sind Meter: über schmale Splitter fortgesetzt schießen sie sonst um Hunderte Meter hinaus
            du *= np.minimum(1, 1.5 * np.linalg.norm(d, axis=1) / np.maximum(np.linalg.norm(du, axis=1), 1e-9))[:, None]
            uv[:, j] = U[:, 0] + du
        _, w = cKDTree(np.c_[p, N * .05]).query(np.c_[q, nn * .05])
        z = aus._bucket((name or {}).get(m, m), ci * k.chunk)
        neu = {"p": q, "n": nn, "uv": uv.reshape(-1, 2), "uv2": np.asarray(b["uv2"], float)[w], "c": np.asarray(b["c"], float)[w]}
        for s, x in neu.items():
            z[s] = x.astype(np.float32) if not len(z[s]) else np.concatenate([z[s], x.astype(np.float32)])
    return aus
