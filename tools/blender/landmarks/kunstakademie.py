"""Glaskuppel der Kunstakademie (Lipsiusbau), Constantin Lipsius 1894: Tambour, gefaltete Glaskuppel, vergoldete Fama.

Nur die Kuppel: der Baukörper darunter bleibt LoD2. Radius 8,65 m nach LoD2, Kuppelhöhe nach Fotos (Wiederaufbau 2005).
"""
import math
import numpy as np
from lmlib import *

INFO = {"file": "kunstakademie_kuppel.glb", "x": 894.25, "z": -228.5, "yaw": 0.0, "teilhoehe": 99.0, "zelle": 60.0,
        "notes": "Kunstakademie: Tambour, Faltkuppel aus Glas und Fama; Radius nach LoD2."}


def bau():
    g = Geo()
    K = dict(ash=0)
    R = 8.65
    w = Wand(bogen(0, 0, R, 90, -270, 96), True, .55)
    # Tambour: Sockel, glatte Zone, Fries mit Lüftungsöffnungen, Gesims
    g.lathe('Stone', (0, 0), [(R + .5, 27.0), (R + .5, 29.2), (R + .35, 29.35), (R + .12, 29.45), (R, 29.6)], 96, age=.30, **K)
    ops = []
    for i in range(24):
        s = w.L * (i + .5) / 24
        if i % 3 == 0:
            o = Op(s, 1.35, 32.0, 32.65)
            g.fenster(w, o, .3, frame=[(.16, 0), (.16, .07), (.05, .07), (0, .02)], glas='Glass', holz=None, age=.3, ash=0)
            for j in range(4):
                y = 32.05 + .15 * j
                g.box(w, o.a, o.b, y, y + .06, -.26, -.08, 'Frame', faces='ftb', age=0, ash=0)
            ops.append(o)
        else:
            g.sweep('Stone', [(s - .65, 32.0), (s - .65, 32.65), (s + .65, 32.65), (s + .65, 32.0)], [(.08, 0), (.08, .06), (0, .06), (0, 0)], w=w, plane='v', closed=True, age=.35, ash=0)
    g.panel(w, 0, w.L, 29.5, 31.4, [], age=.22, ash=1.0)
    g.panel(w, 0, w.L, 31.4, 33.1, ops, age=.24, ash=1.0)
    g.lathe('Stone', (0, 0), [(R, 31.25), (R + .10, 31.3), (R + .16, 31.45), (R + .16, 31.55), (R, 31.62)], 96, age=.4, **K)
    g.lathe('Stone', (0, 0), [(R + a, y) for a, y in profil_gebaelk(33.0, 34.0, .55)[:-1]], 96, age=.4, **K)
    g.lathe('RoofMetal', (0, 0), [(R + .56, 33.98), (R + .5, 34.05), (R + .1, 34.25), (R + .1, 34.75), (R - .05, 34.95), (R - .4, 35.0)], 96, age=.25, **K)
    # Zahnschnitt
    g.grp = 'nah'
    n = 120
    for i in range(n):
        s = w.L * (i + .5) / n
        g.box(w, s - .12, s + .12, 33.52, 33.68, .05, .22, faces='flrb', age=.35, ash=0)
    g.grp = 'main'
    # gefaltete Glaskuppel: 32 Falten mit Grat (Metallprofil) und Kehle
    N = 32
    pr = weich([(8.35, 34.95), (8.32, 36.0), (8.10, 37.4), (7.66, 38.9), (6.98, 40.4), (6.05, 41.8), (4.85, 43.0), (3.45, 43.95), (2.1, 44.5)], 2)
    r, y = np.array([p[0] for p in pr]), np.array([p[1] for p in pr])
    tief = np.interp(np.linspace(0, 1, len(r)), [0, .12, .5, 1], [.10, .46, .50, .20])
    ln = np.concatenate([[0], np.cumsum(np.hypot(np.diff(r), np.diff(y)))])
    tr, ty = np.gradient(r), np.gradient(y)
    q = np.hypot(tr, ty)
    nr, ny = ty / q, -tr / q
    P = lambda a, d: np.stack([(r - nr * d) * math.cos(a), y - ny * d, (r - nr * d) * math.sin(a)], 1)
    for i in range(N):
        a0, a1, a2 = [2 * math.pi * (i + f) / N for f in (0, .5, 1)]
        G, T, G2 = P(a0, 0), P(a1, tief), P(a2, 0)
        for A, B in ((G, T), (T, G2)):
            V = np.stack([A, B])
            n_ = np.cross(np.gradient(A, axis=0), B - A)
            n_ /= np.linalg.norm(n_, axis=1, keepdims=True)
            m = (A + B) / 2
            sg = np.sign((n_ * np.stack([m[:, 0], np.maximum(.1, m[:, 1] - 34), m[:, 2]], 1)).sum(1))[:, None]
            g.grid('GlasKuppel', V, np.stack([n_ * sg] * 2), np.stack([np.stack([np.zeros(len(r)), ln], 1), np.stack([np.ones(len(r)), ln], 1)]), age=0, ash=0)
        g.tube('Zink', G + np.stack([nr * math.cos(a0), ny, nr * math.sin(a0)], 1) * .03, np.linspace(.085, .055, len(r)), 5, age=.3, ash=0)
        g.tube('Zink', T, .05, 4, age=.5, ash=0)
        g0, g.grp = g.grp, 'nah'
        for l in np.arange(1.0, ln[-1] - .3, 1.05):
            z = lambda A: np.array([np.interp(l, ln, A[:, k]) for k in range(3)])
            o = np.array([math.cos(a1) * .02, .02, math.sin(a1) * .02])
            g.tube('Zink', [z(G) + o, z(T) + o], .026, 4, age=.4, ash=0)
            g.tube('Zink', [z(T) + o, z(G2) + o], .026, 4, age=.4, ash=0)
        g.grp = g0
    # Laternenring, Kugel, Fama
    g.lathe('Zink', (0, 0), [(2.3, 44.2), (2.35, 44.5), (2.3, 44.75), (1.7, 44.95), (1.5, 45.1), (1.45, 45.5), (1.6, 45.65), (1.6, 45.8), (1.0, 46.0), (.8, 46.2), (.78, 46.7), (.95, 46.85), (.95, 47.0), (.5, 47.15)], 32, age=.3, **K)
    g.lathe('Gold', (0, 0), [(.86 * math.cos(t), 47.95 + .86 * math.sin(t)) for t in np.linspace(-1.2, 1.5, 12)] + [(0, 48.82)], 24, age=0, ash=0)
    g.fig('engel', 0, 48.72, 0, 0, 4.3, 'Gold')
    g.tube('Gold', [(1.0, 52.45, -.40), (1.1, 53.0, -1.0), (1.17, 53.3, -1.45)], [.04, .05, .14], 8, age=0, ash=0)
    g.kol(bogen(0, 0, R, 90, -270, 16)[:-1], 26, 40)
    return g


def strahler():
    L = []
    for i in range(16):
        a = math.radians(22.5 * i)
        L.append(((13 * math.cos(a), 29.0, 13 * math.sin(a)), 1500.0))
        L.append(((9.4 * math.cos(a), 34.6, 9.4 * math.sin(a)), 160.0))
    return L
