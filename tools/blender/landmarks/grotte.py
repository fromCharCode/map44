"""Grottenwerk des Nymphenbads: Tropfsteinbänder um Säulen und Pfeiler, gebrochene Felsblöcke, Muschelnischen, Wasserschleier.
Gemeinsam genutzt von nymphenbad.py und der Rückseite des Französischen Pavillons (zwinger.py)."""
import math

import numpy as np

import lmlib
from lmlib import *


def gitter(g, mat, V, aussen, **k):
    """Netz [i, j, 3] mit Normalen aus der Form; aussen: Richtung je Punkt, auf deren Seite die Normale liegen muss"""
    V = np.asarray(V, float)
    if lmlib.GROB:
        # Fernstufen: jede zweite, in der Weitstufe jede vierte Reihe, die Ränder bleiben
        if lmlib.FLACH and np.ptp(V.reshape(-1, 3), axis=0).max() < 1.2:
            return
        q = 4 if lmlib.FLACH else 2
        i, j = (np.unique(np.r_[np.arange(0, n, q), n - 1]) for n in V.shape[:2])
        if len(i) > 1 and len(j) > 1:
            aussen = np.broadcast_to(aussen, V.shape)[np.ix_(i, j)]
            V = V[np.ix_(i, j)]
    N = np.cross(np.gradient(V, axis=0), np.gradient(V, axis=1))
    N /= np.maximum(np.linalg.norm(N, axis=-1, keepdims=True), 1e-9)
    A = np.broadcast_to(aussen, V.shape)
    N = np.where(np.einsum('ijk,ijk->ij', N, A)[..., None] < 0, -N, N)
    U = np.concatenate([np.zeros((1, V.shape[1])), np.cumsum(np.linalg.norm(np.diff(V, axis=0), axis=-1), 0)])
    T = np.concatenate([np.zeros((V.shape[0], 1)), np.cumsum(np.linalg.norm(np.diff(V, axis=1), axis=-1), 1)], 1)
    g.grid(mat, V, N, np.stack([U, T], -1), **k)


def zapfenband(g, P, n, y0, y1, dick=.06, ph=0.0, mat='Bossen', **k):
    """Band aus Tropfstein entlang einer Grundrisslinie P mit Normalen n: oben gerundet, unten hängen kurze Zapfen"""
    k.setdefault('age', .62)
    k.setdefault('ash', 0)
    P, n = np.asarray(P, float), np.asarray(n, float)
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    z = .5 + .5 * np.sin(L * 41 + ph)
    q = .5 + .5 * np.sin(L * 23 + 2.1 * ph) * np.cos(L * 57 + ph)
    h = y1 - y0
    reihen = [(0, y1), (dick * .8, y1 - .015), (dick * (.95 + .3 * q), y1 - .28 * h), (dick * (.75 + .5 * z), y0 + .42 * h), (dick * (1.0 + .35 * q), y0 + .16 * h),
              (dick * (.55 + .4 * z), y0 - .10 * h * z), (0, y0 - .08 * h * z + .01)]
    V = np.stack([np.column_stack([P[:, 0] + n[:, 0] * a, np.broadcast_to(y, L.shape), P[:, 1] + n[:, 1] * a]) for a, y in reihen], 1)
    # ab 130 m sieht man die Bänder nicht mehr, der glatte Schaft bleibt
    old, g.grp = g.grp, 'nah'
    gitter(g, mat, V, np.column_stack([n[:, 0], 0 * L, n[:, 1]])[:, None], **k)
    g.grp = old


def ringsaeule(g, w, s, d, r, y0, y1, baender=6, hc=.62, ph=0.0, **k):
    """Säule, deren Schaft zwischen Tropfsteinringen hervortritt"""
    k.setdefault('age', .36)
    g.box(w, s - r * 1.35, s + r * 1.35, y0 - .02, y0 + .34, d - r * 1.35, d + r * 1.35, 'Stone', faces='flrt', c=.02, age=.5, ash=0)
    g.column((s, d), r, y0 + .34, y1, w=w, hb=.24, hc=hc, segs=18, trommel=.9, **k)
    a = np.linspace(0, 2 * math.pi, 31)
    n = np.column_stack([np.cos(a), np.sin(a)])
    c = np.array(w.xz(s, d))
    u, o = y0 + .74, y1 - hc - .10
    p = (o - u) / baender
    for i in range(baender):
        zapfenband(g, c + n * r * (.985 - .02 * i), n, u + p * i + p * .16, u + p * i + p * .76, .058, ph + i * 1.7)


def ringpfeiler(g, w, s, wd, vor, y0, y1, baender=6, hc=.62, ph=0.0, **k):
    """flache Wandvorlage mit denselben Bändern"""
    k.setdefault('age', .36)
    g.pilaster(w, s, wd, vor, y0, y1, hb=.30, hc=hc, full=False, ash=0, **k)
    x = np.concatenate([[(-wd / 2, 0), (-wd / 2, vor * .5)], [(t, vor) for t in np.linspace(-wd / 2, wd / 2, 11)], [(wd / 2, vor * .5), (wd / 2, 0)]])
    m = np.array([(-1, 0), (-1, .2)] + [(-.7, .7)] + [(0, 1)] * 9 + [(.7, .7)] + [(1, .2), (1, 0)], float)
    P = np.array([w.xz(s + a, b) for a, b in x])
    c = np.array(w.xz(s, 0))
    ex, ez = np.array(w.xz(min(w.L, s + .05), 0)) - np.array(w.xz(max(0, s - .05), 0)), np.array(w.xz(s, 1.0)) - c
    ex = ex / np.linalg.norm(ex)
    n = m[:, :1] * ex + m[:, 1:] * ez
    u, o = y0 + .74, y1 - hc - .10
    p = (o - u) / baender
    for i in range(baender):
        zapfenband(g, P, n, u + p * i + p * .16, u + p * i + p * .76, .055, ph + i * 1.7)


def fels(g, c, r, seed=0, mat='Bossen', n=22, unten=True, fein=1.0, **k):
    """gebrochener Block: Durchdringung zufälliger Halbräume, daher ebene Bruchflächen und scharfe Kanten"""
    k.setdefault('age', .85)
    k.setdefault('ash', 0)
    if lmlib.GROB:
        if lmlib.FLACH and np.max(r) < .45:
            return
        fein = min(fein, .3 if lmlib.FLACH else .5)
    rnd = np.random.default_rng(seed)
    E = rnd.normal(size=(n, 3))
    E /= np.linalg.norm(E, axis=1)[:, None]
    D = rnd.uniform(.58, 1.0, n)
    na, nb = int(23 * fein) | 1, int(13 * fein) | 1
    A, B = np.meshgrid(np.linspace(0, 2 * math.pi, na), np.linspace(-1.45 if unten else -.35, 1.5, nb), indexing='ij')
    U = np.stack([np.cos(A) * np.cos(B), np.sin(B), np.sin(A) * np.cos(B)], -1)
    q = np.einsum('ijk,lk->ijl', U, E)
    R = np.where(q > .05, D / np.maximum(q, .05), 9)
    i = R.argmin(-1)
    R = np.minimum(R.min(-1), 1.15)
    R[-1] = R[0]
    r = np.broadcast_to(r, (3,)).astype(float)
    V = U * R[..., None] * r + np.asarray(c, float)
    N = np.where((R < 1.149)[..., None], E[i], U) * .92 + U * .08
    N = N / r
    N /= np.linalg.norm(N, axis=-1, keepdims=True)
    g.grid(mat, V, N, np.stack([A * r[0], B * r[1]], -1), **k)


def muschelnische(g, w, o, tief, **k):
    """Rundbogennische, deren Kalotte als Jakobsmuschel gerippt ist"""
    k.setdefault('age', .34)
    k.setdefault('ash', 0)
    r = o.w / 2
    a = np.linspace(0, math.pi, 13)
    S, D = o.c - r * np.cos(a), -tief * np.sin(a)
    P = np.array([w.xz(s, d) for s, d in zip(S, D)])
    innen = np.array(w.xz(o.c, .8))
    V = np.stack([np.column_stack([P[:, 0], np.full(13, y), P[:, 1]]) for y in (o.y0, o.y1)], 1)
    A = np.column_stack([innen[0] - P[:, 0], 0 * a, innen[1] - P[:, 1]])[:, None]
    gitter(g, 'Stone', V, A, **k)
    g.poly('Stone', [(x, o.y0, z) for x, z in P], n=(0, 1, 0), **dict(k, age=.55))
    # Rippen laufen vom Schloss hinten unten fächerförmig zum Bogen
    ph, t = np.meshgrid(np.linspace(0, math.pi, 53), np.linspace(.04, 1, 9), indexing='ij')
    rippe = 1 - .085 * np.abs(np.sin(ph * 6.5)) ** .7 * np.clip(t * 1.6, 0, 1) * np.clip((1 - t) * 9, 0, 1)
    th = t * math.pi / 2                                        # Winkel vom Schloss aus
    X, Y, Z = -np.sin(th) * np.cos(ph) * rippe, np.sin(th) * np.sin(ph) * rippe, np.cos(th) * rippe
    Q = np.array([[w.xz(o.c + r * float(x), -tief * float(z)) for x, z in zip(xx, zz)] for xx, zz in zip(X, Z)])
    V = np.stack([Q[..., 0], o.y1 + r * Y, Q[..., 1]], -1)
    m = np.array([innen[0], o.y1 - .3, innen[1]])
    gitter(g, 'Stone', V, m - V, **k)
    g.lathe('Stone', w.xz(o.c, -tief + .06), [(.0, o.y1 - .16), (.13, o.y1 - .10), (.17, o.y1), (.10, o.y1 + .10), (0, o.y1 + .13)], 9, age=.45, ash=0)


def vorhang(g, P, y0, y1, bauch=.0, luecken=.18, seed=0):
    """Wasser, das von einer Tropfkante fällt: mehrere schmale Bahnen verschiedener Länge"""
    rnd = np.random.default_rng(seed)
    P = np.array(P, float)
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    pt = lambda s: np.array([np.interp(s, L, P[:, 0]), np.interp(s, L, P[:, 1])])
    s = .05
    while s < L[-1] - .1:
        b = float(rnd.uniform(.12, .42))
        if rnd.random() > luecken:
            a, c = pt(s), pt(min(L[-1], s + b))
            t = (c - a) / max(np.linalg.norm(c - a), 1e-6)
            n = np.array([-t[1], t[0]])
            u = y0 + (y1 - y0) * (0 if rnd.random() < .75 else float(rnd.uniform(.2, .6)))
            f = np.linspace(0, 1, 5)
            V = np.stack([np.stack([np.array([q[0] + n[0] * (.03 + bauch * k ** .5), y1 + (u - y1) * k, q[1] + n[1] * (.03 + bauch * k ** .5)]) for k in f]) for q in (a, c)])
            gitter(g, 'Fontaene', V, np.array([n[0], 0, n[1]]), age=0, ash=0)
        s += b + float(rnd.uniform(.02, .10))


def strahlbogen(g, a, b, hub, r0=.022, r1=.045, n=10):
    """Wurfparabel von a nach b (Raumpunkte), Scheitel um hub über der Verbindungslinie"""
    a, b = np.array(a, float), np.array(b, float)
    t = np.linspace(0, 1, n)
    P = a + (b - a) * t[:, None]
    P[:, 1] += hub * 4 * t * (1 - t)
    g.tube('Fontaene', [tuple(p) for p in P], list(r0 + (r1 - r0) * t), 5, age=0, ash=0)
