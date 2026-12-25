"""Schattenkörper der Pkw (Knoten „Shade“): ein einfacher Körper mit Boden, der anstelle der Karosserie den Schatten wirft.

Die Karosserie taugt dafür nicht. Ihr Boden ist einseitig, von oben fällt Licht hindurch. Fugen und kleine Teile kosten im
Schattendurchgang viele Dreiecke, und der wählt gröbere Netzstufen als das Bild: Der Lack lag dadurch stellenweise in seinem
eigenen Schatten und zeigte Zacken. Der Schattenkörper liegt INSET unter dem Blech und kann es deshalb nicht verschatten.
Offen bleiben nur die Scheiben. Sitze, Armaturenbrett, Ablage und Spiegel sind enthalten.
"""
from __future__ import annotations

import bpy
import numpy as np
from mathutils import Vector
from mathutils.kdtree import KDTree

import cars_skin as K
from cars_inner import rot
from cars_parts import Builder
from cars_shape import Shape

INSET = 0.015            # Abstand unter dem Blech (m)
SEAT_IN = 0.035          # Sitze sind innen einfacher geformt als im Bild und müssen überall darin verschwinden


def _skin(s):
    """Außenhaut ohne Fugen und Leuchten, nur mit den Scheibenöffnungen -> (Ecken, Normalen) je Dreieck in (x, d, z)"""
    P, N = [], []
    for sh in s.sheets.values():
        sh.regions = [K.Region(r.poly, None) for r in sh.regions if r.mat in K.GLASS]
        sh.lines = []
        sh.du, sh.dv = sh.du * 1.5, sh.dv * 1.5
        uv, tr, reg, _ = K.triangulate(sh, 0.13)
        tr = tr[reg < 0]
        P.append(sh.func(uv)[tr])
        N.append(sh.normal(uv)[tr])
    return np.concatenate(P), np.concatenate(N)


def _inset(P, N, d):
    """Alle Ecken um d nach innen. An den Nähten der Flächen zählt die gemeinsame Normale, sonst klafft dort ein Lichtspalt."""
    q, n = P.reshape(-1, 3), N.reshape(-1, 3)
    kd = KDTree(len(q))
    for i, p in enumerate(q):
        kd.insert(p, i)
    kd.balance()
    out = np.empty_like(q)
    for i, p in enumerate(q):
        near = [j for _, j, _ in kd.find_range(Vector(p), 0.0025)] or [i]
        m = n[near].sum(0)
        m /= max(np.linalg.norm(m), 1e-9)
        out[i] = q[near].mean(0) - m * d / max(float(m @ n[i]), 0.6)
    out[:, 0] = np.maximum(out[:, 0], 0.0)
    out[q[:, 0] < 1e-4, 0] = 0.0
    return out.reshape(-1, 3, 3)


def liner(spec, bag, node="Interior"):
    """Innenverkleidung von Säulen, Dachrahmen und Scheibenrändern: die Außenhaut des Aufbaus ohne die Scheiben, 18 mm nach innen
    gesetzt und zum Innenraum gewendet. Bleche und Schwarzränder zeigen nur nach außen, durch eine Seitenscheibe gesehen fehlten
    deshalb die Säulen gegenüber, und unter der Frontscheibe schien die Straße durch."""
    s = Shape(spec, False)
    Builder(s, K.Bag(s.yf), False).glass()
    lh, lr = float(s.l_of_q(s.d_head)), float(s.l_of_q(s.d_rend))
    end = s.d_bulk if s.cargo else 99.0
    P, N, kind = [], [], []
    for nm in ("side", "cab"):
        sh = s.sheets[nm]
        sh.regions = [K.Region(r.poly, None) for r in sh.regions if r.mat in K.GLASS]
        sh.lines = []
        sh.du, sh.dv = sh.du * 1.5, sh.dv * 1.5
        uv, tr, reg, _ = K.triangulate(sh, 0.13)
        tr = tr[reg < 0]
        c = uv[tr].mean(1)
        if nm == "side":
            keep, black = c[:, 0] < end, np.zeros(len(c), bool)
        else:
            x, l = np.abs(c[:, 0]), c[:, 1]
            # die Dachmitte deckt der Himmel ab
            keep = ~((l > lh + 0.06) & (l < lr - 0.06) & (x < np.interp(l, s.cl, s.cxe) - 0.14)) & (l < float(s.l_of_q(end)))
            black = (l < 0.07) | (l > s.CL - 0.07)
        P.append(sh.func(uv)[tr][keep])
        N.append(sh.normal(uv)[tr][keep])
        kind.append(np.where(black, K.PART["LampBlack"], K.PART["InteriorLight"])[keep])
    P, N, kind = np.concatenate(P), np.concatenate(N), np.concatenate(kind)
    bag.add(node, "CarDetail", _inset(P, N, 0.018), -N, kind[:, None])


def _cabin(b):
    """Sitze, Armaturenbrett, Trennwand und Ablage; Lage wie in cars_inner.interior()"""
    s = b.s
    yf, zf = s.yf, s.gc + 0.10
    z0 = lambda q: float(np.interp(q, s.cq, s.czb))
    y0, xw = yf - s.d_cowl, float(np.interp(s.d_cowl + 0.25, s.cq, s.cxb)) - 0.075
    zd = z0(s.d_cowl + 0.2) - 0.045
    box = lambda c, size, R=None, taper=(1, 1): b.rbox("Interior", c, [max(q - SEAT_IN, 0.02) for q in size], R=R, r=0.4, n=(2, 8), taper=taper, ends=True, node="Cabin")
    box((0, y0 - 0.16, zd - 0.17), (2 * xw, 0.50, 0.30))
    zs = zf + 0.20 + s.seat_lift

    def seat(x, d, w, bh, tilt, heads):
        box((x, yf - d + 0.02, zs + 0.01), (w, 0.54, 0.17), rot("x", 5))
        rx = rot("x", tilt)
        base = np.array([x, yf - d - 0.24, zs + 0.03])
        box(base + rx @ np.array([0, 0, bh / 2]), (w * 0.98, 0.15, bh), rx, (0.84, 0.8))
        for hx in heads:
            box(base + rx @ np.array([hx, -0.005, bh + 0.105]), (0.255, 0.095, 0.17), rx, (0.88, 0.8))

    xs = min(0.385, xw * 0.5)
    for sx in (-xs, xs):
        seat(sx, s.d_seat, 0.50, 0.60, 21, (0.0,))
    if s.seat_rows >= 2:
        seat(0.0, s.d_rseat, min(1.34, 2 * xw - 0.10), 0.57, 25, (-0.38, 0.38))
    flat = lambda pts: b.bag.poly("Cabin", "CarDetail", pts, space="bl")
    if s.cargo:                                                  # Trennwand zum Laderaum
        q = s.d_bulk + 0.01
        x, l = float(np.interp(q, s.cq, s.cxb)) - 0.05, float(s.l_of_q(q))
        top = [s.cab(np.array([[t * x * 0.93, l]]))[0] for t in (0, 0.5, 0.8, 1.0)]
        flat([(0, yf - q, zf), (x, yf - q, zf), (x, yf - q, z0(q))] + [(p[0], yf - q, p[2] - 0.03) for p in top[::-1]])
    else:                                                        # Ablage bzw. Laderaumabdeckung
        d0, d1 = s.d_rseat + (0.44 if s.seat_rows >= 2 else 0.2), s.d_bl - 0.02
        x0, x1 = float(np.interp(d0, s.cq, s.cxb)) - 0.05, float(np.interp(d1, s.cq, s.cxb)) - 0.05
        za, zb = z0(d0) - 0.045, z0(d1) - 0.045
        flat([(0, yf - d0, za), (x0, yf - d0, za), (x1, yf - d1, zb), (0, yf - d1, zb)])


def build(spec, mirror=1.0, sign=None):
    """-> (Blender-Objekt „Shade“, Dreiecke). mirror = Größe der Spiegel, sign = Funktion, die das Taxizeichen setzt"""
    s = Shape(spec, False)
    bag = K.Bag(s.yf)
    b = Builder(s, bag, False)
    b.glass()
    P, N = _skin(s)
    P = _inset(P, N, INSET)
    bag.add("Shade", "CarPaint", P, np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])[:, None].repeat(3, 1))
    parts = [np.concatenate([q[0] for q in bag.d.pop(("Shade", "CarPaint"))])]
    bag.d.clear()
    # Radhäuser, Schweller und Boden: außen ebenso weit nach innen wie das Blech darüber
    b.wells()
    for l in bag.d.values():
        for q in l:
            w = q[0].copy()
            out = np.abs(w[..., 0]) > s.x_well + 0.04
            w[..., 0] -= np.sign(w[..., 0]) * INSET * out
            parts.append(w)
    bag.d.clear()
    # Spiegel, etwas kleiner als im Bild
    b.mirrors(scale=mirror)
    M = np.concatenate([q[0] for l in bag.d.values() for q in l])
    loose = {}                                                   # Nummer in parts -> Schweißgruppe
    for sg in (-1, 1):
        side = M[np.sign(M[..., 0].mean(1)) == sg]
        c = 0.5 * (side.reshape(-1, 3).min(0) + side.reshape(-1, 3).max(0))
        loose[len(parts)] = 2 + sg
        parts.append(c + (side - c) * [0.97, 0.90, 0.90])
    bag.d.clear()
    _cabin(b)
    if sign is not None:
        sign(b)
    parts += [q[0] for l in bag.d.values() for q in l]
    return finish(parts, loose)


def finish(parts, loose):
    """Dreiecke zu einem Netz verschweißen. loose = {Nummer in parts: Schweißgruppe} für Teile, die eigene Netzstücke bleiben"""
    T = np.concatenate(parts)
    # Auf 1 mm verschweißt, Normalen und UV braucht niemand. Jeder Spiegel bleibt dabei ein eigenes Netzstück (loose), sonst
    # zöge ein abgefallener Spiegel im Schadensmodell die Karosserie mit.
    group = np.concatenate([np.full(len(q) * 3, loose.get(i, 0)) for i, q in enumerate(parts)])
    key = np.column_stack([np.round(T.reshape(-1, 3) * 1000).astype(np.int64), group])
    _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
    F = inv.reshape(-1, 3)
    F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]
    V = T.reshape(-1, 3)[first]
    me = bpy.data.meshes.new("Shade")
    me.from_pydata([tuple(p) for p in V], [], [tuple(int(i) for i in f) for f in F])
    m = bpy.data.materials.get("Shade") or bpy.data.materials.new("Shade")      # ein Sattelzug hat zwei Schattenkörper
    m.use_backface_culling = False                               # Licht trifft den Boden von oben, also von hinten
    me.materials.append(m)
    me.update()
    ob = bpy.data.objects.new("Shade", me)
    bpy.context.scene.collection.objects.link(ob)
    return ob, len(F)
