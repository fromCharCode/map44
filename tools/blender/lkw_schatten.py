"""Schattenkörper der Fahrerhäuser: geschlossen, knapp unter dem Blech, mit offenen Scheiben (Regeln wie in cars_shade.py)."""
from __future__ import annotations

import numpy as np

import cars_shade
from cars_parts import rot
from cars_shade import INSET


def kabine_schatten(b, parts, loose):
    """Fahrerhaus als geschlossener Körper mit offenen Scheiben, dazu Sitze, Tafel und Spiegel (Regeln wie in cars_shade.py)"""
    s, bag = b.s, b.bag
    b.scheiben()
    P, N = cars_shade._skin(s)
    P = cars_shade._inset(P, N, INSET)
    bag.d.clear()
    bag.add("Shade", "CarPaint", P, np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])[:, None].repeat(3, 1))
    b.unterseite()
    for (_n, _m), l in list(bag.d.items()):
        for q in l:
            w = q[0].copy()
            if _m != "CarPaint":                                 # Unterseite so weit nach innen wie das Blech darüber
                w[..., 0] -= np.sign(w[..., 0]) * INSET * (np.abs(w[..., 0]) > s.x_well + 0.04)
            parts.append(w)
    bag.d.clear()
    b.spiegel()
    T = np.concatenate([q[0] for l in bag.d.values() for q in l])
    for sg in (-1, 1):
        side = T[np.sign(T[..., 0].mean(1)) == sg]
        c = 0.5 * (side.reshape(-1, 3).min(0) + side.reshape(-1, 3).max(0))
        loose[len(parts)] = 2 + sg
        parts.append(c + (side - c) * [0.97, 0.90, 0.95])
    bag.d.clear()
    innen_schatten(b)
    parts += [q[0] for l in bag.d.values() for q in l]
    bag.d.clear()


def innen_schatten(b):
    """Sitze, Armaturentafel und Ablage; Lage wie in lkw_parts.innenraum(), überall SEAT_IN kleiner"""
    s = b.s
    box = lambda c, size, R=None, taper=(1, 1): b.rbox("Interior", c, [max(q - cars_shade.SEAT_IN, 0.02) for q in size], R=R, r=0.4, n=(2, 8), taper=taper, node="Cabin")
    zf, zd, xw = s.zf, s.z_win[0] - 0.045, s.xw
    zs, y = zf + 0.315, s.yf - 1.255
    box(b.P(0, 0.44, 0.5 * (zf + zd)), (2 * xw - 0.10, 0.36, zd - zf - 0.05))
    box(b.P(0, 0.5 * (s.shelf + 0.78), 0.5 * (s.z_ws[1] + s.ztop - 0.12)), (2 * xw - 0.20, 0.78 - s.shelf, s.ztop - 0.13 - s.z_ws[1]))
    rx = rot("x", 11)
    beside = (0.62, 0.52, 0.66, (0.0,)) if s.sleeper else (0.42, 0.94, 0.62, (-0.23, 0.23))
    for x, w, bh, heads in ((-0.62, 0.52, 0.66, (0.0,)), beside):
        box((x, y + 0.02, zs + 0.01), (w, 0.54, 0.17), rot("x", 5))
        box((x, y, 0.5 * (zf + zs) - 0.03), (w - 0.10, 0.44, zs - zf - 0.05))
        o = np.array([x, y - 0.24, zs + 0.03])
        box(o + rx @ np.array([0, 0, bh / 2]), (w * 0.98, 0.15, bh), rx, (0.84, 0.8))
        for h in heads:
            box(o + rx @ np.array([h, -0.005, bh + 0.105]), (0.255, 0.095, 0.17), rx, (0.88, 0.8))
    if s.sleeper:                                                # Liegen, siehe lkw_parts.liegen()
        dr = s.Lc - 0.060
        box(b.P(0, dr - 0.305, zf + 0.28), (2 * xw - 0.08, 0.58, 0.56))
        box(b.P(0, dr - 0.090, zf + 1.32), (2 * xw - 0.20, 0.16, 0.60))
