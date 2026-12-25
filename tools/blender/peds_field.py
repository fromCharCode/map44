"""Körper und Kleidung aus Distanzfeldern: Grundformen, weiche Vereinigung, Netzbildung (Surface Nets), Ausdünnen.

Warum Felder statt Schläuchen: Aneinandergesteckte Rohre ergeben Gliederpuppen. Im Feld wachsen Hals, Schultern, Achseln
und Schritt weich ineinander, Kleidung ist einfach ein größerer Abstand zum Körper, und Säume entstehen als Schnitt.
Blender Z-up, Meter, Blick +Y.
"""
from __future__ import annotations

import math

import bpy
import numpy as np


def sm(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def smin(a, b, k):
    if k <= 0:
        return np.minimum(a, b)
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0.0, 1.0)
    return b + (a - b) * h - k * h * (1.0 - h)


def smax(a, b, k):
    return -smin(-a, -b, k)


# ---- Grundformen: Funktionen (x, y, z) -> Abstand ---------------------------------------------------
def ell(c, r, rot=None):
    """Ellipsoid; rot = (Achse 'x'|'y'|'z', Winkel) dreht es um die eigene Mitte"""
    c, r = np.asarray(c, float), np.asarray(r, float)

    def f(x, y, z):
        x, y, z = x - c[0], y - c[1], z - c[2]
        if rot:
            ca, sa = math.cos(rot[1]), math.sin(rot[1])
            if rot[0] == "x":
                y, z = y * ca + z * sa, z * ca - y * sa
            elif rot[0] == "y":
                x, z = x * ca - z * sa, z * ca + x * sa
            else:
                x, y = x * ca + y * sa, y * ca - x * sa
        k0 = np.sqrt((x / r[0]) ** 2 + (y / r[1]) ** 2 + (z / r[2]) ** 2)
        k1 = np.sqrt((x / r[0] ** 2) ** 2 + (y / r[1] ** 2) ** 2 + (z / r[2] ** 2) ** 2)
        return k0 * (k0 - 1.0) / np.maximum(k1, 1e-6)
    m = float(max(r)) if rot else r
    f.lo, f.hi = c - m, c + m
    return f


def cone(a, b, ra, rb, flat=None):
    """Kapsel mit zwei Halbmessern; flat = (Faktor x, Faktor y) macht den Querschnitt elliptisch"""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = b - a
    L2 = max(float(d @ d), 1e-12)
    fx, fy = flat or (1.0, 1.0)

    def f(x, y, z):
        t = np.clip(((x - a[0]) * d[0] + (y - a[1]) * d[1] + (z - a[2]) * d[2]) / L2, 0.0, 1.0)
        return np.sqrt(((x - a[0] - t * d[0]) / fx) ** 2 + ((y - a[1] - t * d[1]) / fy) ** 2 + (z - a[2] - t * d[2]) ** 2) * min(fx, fy, 1.0) - (ra + (rb - ra) * t) * min(fx, fy, 1.0)
    m = max(ra, rb) * max(fx, fy, 1.0)
    f.lo, f.hi = np.minimum(a, b) - m, np.maximum(a, b) + m
    return f


def rbox(c, half, r, rot=None):
    c, half = np.asarray(c, float), np.asarray(half, float)

    def f(x, y, z):
        x, y, z = x - c[0], y - c[1], z - c[2]
        if rot:
            ca, sa = math.cos(rot[1]), math.sin(rot[1])
            if rot[0] == "x":
                y, z = y * ca + z * sa, z * ca - y * sa
            elif rot[0] == "y":
                x, z = x * ca - z * sa, z * ca + x * sa
            else:
                x, y = x * ca + y * sa, y * ca - x * sa
        qx, qy, qz = np.abs(x) - half[0] + r, np.abs(y) - half[1] + r, np.abs(z) - half[2] + r
        o = np.sqrt(np.maximum(qx, 0) ** 2 + np.maximum(qy, 0) ** 2 + np.maximum(qz, 0) ** 2)
        return o + np.minimum(np.maximum(qx, np.maximum(qy, qz)), 0.0) - r
    m = np.full(3, float(np.linalg.norm(half))) if rot else half
    f.lo, f.hi = c - m, c + m
    return f


def tube(tab, n=2.0, cap=True):
    """Schlauch entlang z. tab: Zeilen (z, Mitte x, Mitte y, Halbmesser x, vorn, hinten), z steigend; glatt verbunden"""
    t = np.asarray(sorted(tab), float)
    zz = np.linspace(t[0, 0], t[-1, 0], 160)
    cols = [_pchip(t[:, 0], t[:, i], zz) for i in range(1, 6)]

    def f(x, y, z):
        zc = np.clip(z, zz[0], zz[-1])
        cx, cy, rx, rf, rb = [np.interp(zc.ravel(), zz, c).reshape(zc.shape) for c in cols]
        dx, dy = np.abs(x - cx) / rx, y - cy
        dy = np.where(dy > 0, dy / rf, -dy / rb)
        q = (dx ** n + dy ** n) ** (1.0 / n)
        # Betrag des Gradienten herausrechnen, damit „Abstand + 1 cm“ ringsum gleich dick wird
        g = np.sqrt((dx / rx) ** 2 + (dy / np.where(y - cy > 0, rf, rb)) ** 2) / np.maximum(np.sqrt(dx * dx + dy * dy), 1e-6)
        d = (q - 1.0) / np.maximum(g, 1e-6)
        if cap:
            d = np.maximum(d, np.maximum(zz[0] - z, z - zz[-1]))
        return d
    rmax = np.max(t[:, 3:], axis=1)
    f.lo = np.array([np.min(t[:, 1] - rmax), np.min(t[:, 2] - rmax), t[0, 0]])
    f.hi = np.array([np.max(t[:, 1] + rmax), np.max(t[:, 2] + rmax), t[-1, 0]])
    return f


def _pchip(x, y, q):
    h, s = np.diff(x), np.diff(y) / np.diff(x)
    m = np.zeros(len(x))
    m[0], m[-1] = s[0], s[-1]
    for i in range(1, len(x) - 1):
        if s[i - 1] * s[i] > 0:
            a, b = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
            m[i] = (a + b) / (a / s[i - 1] + b / s[i])
    i = np.clip(np.searchsorted(x, q) - 1, 0, len(h) - 1)
    t = (q - x[i]) / h[i]
    return (2 * t ** 3 - 3 * t ** 2 + 1) * y[i] + (t ** 3 - 2 * t ** 2 + t) * h[i] * m[i] + (3 * t ** 2 - 2 * t ** 3) * y[i + 1] + (t ** 3 - t ** 2) * h[i] * m[i + 1]


# ---- Rauschen -----------------------------------------------------------------------------------------
_R = np.random.default_rng(7).permutation(256)
_V = np.random.default_rng(8).random(256)


def noise(p, seed=0):
    """Wertrauschen 0..1 an Punkten p (N, 3)"""
    p = np.asarray(p, float) + seed * 17.31
    i = np.floor(p).astype(int)
    f = p - i
    f = f * f * (3 - 2 * f)
    out = 0.0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                h = _V[_R[(_R[(_R[(i[:, 0] + dx) & 255] + i[:, 1] + dy) & 255] + i[:, 2] + dz) & 255]]
                w = (f[:, 0] if dx else 1 - f[:, 0]) * (f[:, 1] if dy else 1 - f[:, 1]) * (f[:, 2] if dz else 1 - f[:, 2])
                out = out + w * h
    return out


def ridge(v):
    return 1.0 - np.abs(2.0 * v - 1.0)


# ---- Feld -----------------------------------------------------------------------------------------------
class Field:
    def __init__(self, lo, hi, h):
        self.lo, self.h = np.asarray(lo, float), h
        self.n = np.ceil((np.asarray(hi, float) - self.lo) / h).astype(int) + 1
        self.f = np.full(self.n, 1.0, np.float32)
        self.ax = [self.lo[i] + h * np.arange(self.n[i]) for i in range(3)]

    def like(self):
        o = Field.__new__(Field)
        o.lo, o.h, o.n, o.ax = self.lo, self.h, self.n, self.ax
        o.f = np.full(self.n, 1.0, np.float32)
        return o

    def copy(self):
        o = self.like()
        o.f = self.f.copy()
        return o

    def _sub(self, lo, hi):
        a = np.clip(np.floor((lo - self.lo) / self.h).astype(int), 0, self.n)
        b = np.clip(np.ceil((hi - self.lo) / self.h).astype(int) + 1, 0, self.n)
        s = tuple(slice(int(p), int(q)) for p, q in zip(a, b))
        x, y, z = self.ax[0][s[0]][:, None, None], self.ax[1][s[1]][None, :, None], self.ax[2][s[2]][None, None, :]
        return s, x, y, z

    def _each(self, fns, k, pad, op):
        for fn in fns if isinstance(fns, (list, tuple)) else [fns]:
            s, x, y, z = self._sub(fn.lo - k - pad, fn.hi + k + pad)
            if min(q.stop - q.start for q in s) <= 0:
                continue
            self.f[s] = op(self.f[s], np.broadcast_to(fn(x, y, z), self.f[s].shape), k)

    def add(self, fns, k=0.0, pad=0.05):
        self._each(fns, k, pad, smin)
        return self

    def cut(self, fns, k=0.0, pad=0.02):
        self._each(fns, k, pad, lambda a, b, q: smax(a, -b, q))
        return self

    def grid(self):
        return self.ax[0][:, None, None], self.ax[1][None, :, None], self.ax[2][None, None, :]

    def clip(self, g, k=0.0):
        """nur den Teil mit g(x, y, z) < 0 behalten"""
        self.f = smax(self.f, np.broadcast_to(g(*self.grid()), self.f.shape), k).astype(np.float32)
        return self

    def displace(self, fn, band=0.035):
        """Fläche nahe der Null um fn(Punkte) nach außen schieben"""
        i = np.nonzero(np.abs(self.f) < band)
        p = np.stack([self.ax[q][i[q]] for q in range(3)], 1)
        self.f[i] -= fn(p)
        return self

    def at(self, p):
        q = (np.asarray(p) - self.lo) / self.h
        i = np.clip(np.floor(q).astype(int), 0, self.n - 2)
        t = np.clip(q - i, 0.0, 1.0)
        r = 0.0
        for dx in (0, 1):
            for dy in (0, 1):
                for dz in (0, 1):
                    w = (t[:, 0] if dx else 1 - t[:, 0]) * (t[:, 1] if dy else 1 - t[:, 1]) * (t[:, 2] if dz else 1 - t[:, 2])
                    r = r + w * self.f[i[:, 0] + dx, i[:, 1] + dy, i[:, 2] + dz]
        return r

    def grad(self, p):
        e = self.h
        g = np.stack([self.at(p + np.eye(3)[i] * e) - self.at(p - np.eye(3)[i] * e) for i in range(3)], 1) / (2 * e)
        return g

    # ---- Netz ----
    def mesh(self, tris=None, keep=None):
        """-> (Punkte, Normalen, Dreiecke). tris = Zielzahl nach dem Ausdünnen, keep(p) verwirft verdeckte Teile"""
        V, F = surface_nets(self.f, self.lo, self.h)
        if keep is not None and len(V):
            ok = keep(V)
            use = ok[F].all(1)
            F = F[use]
            V, F = _compact(V, F)
        if tris and len(F) * 2 > tris:
            V, T = decimate(V, F, tris / (len(F) * 2.0))
        else:
            T = np.concatenate([F[:, [0, 1, 2]], F[:, [0, 2, 3]]])
        for _ in range(2):                                        # zurück auf die Fläche
            g = self.grad(V)
            d = self.at(V)[:, None] * g / np.maximum((g ** 2).sum(1, keepdims=True), 0.05)
            L = np.linalg.norm(d, axis=1, keepdims=True)
            V = V - d * np.minimum(1.0, self.h * 0.7 / np.maximum(L, 1e-9))
        N = self.grad(V)
        N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
        return V, N, T


def _compact(V, F):
    u = np.unique(F)
    m = np.full(len(V), -1)
    m[u] = np.arange(len(u))
    return V[u], m[F]


def surface_nets(f, lo, h):
    s = f < 0
    n = np.array(f.shape)
    c = np.zeros(n - 1, np.int8)
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                c += s[dx:n[0] - 1 + dx, dy:n[1] - 1 + dy, dz:n[2] - 1 + dz]
    act = (c > 0) & (c < 8)
    I = np.stack(np.nonzero(act), 1)
    vid = np.full(n - 1, -1, np.int64)
    vid[act] = np.arange(len(I))
    P, W = np.zeros((len(I), 3)), np.zeros(len(I))
    cor = [(a, b, d) for a in (0, 1) for b in (0, 1) for d in (0, 1)]
    for a in cor:
        for ax in range(3):
            if a[ax]:
                continue
            b = list(a)
            b[ax] = 1
            fa, fb = f[tuple((I + a).T)], f[tuple((I + b).T)]
            x = (fa < 0) != (fb < 0)
            t = fa[x] / (fa[x] - fb[x])
            q = np.tile(np.array(a, float), (int(x.sum()), 1))
            q[:, ax] = t
            P[x] += q
            W[x] += 1
    V = lo + h * (I + P / np.maximum(W, 1)[:, None])
    Q = []
    for ax in range(3):
        u, v = (ax + 1) % 3, (ax + 2) % 3
        A = [slice(None)] * 3
        B = [slice(None)] * 3
        A[ax], B[ax] = slice(0, n[ax] - 1), slice(1, n[ax])
        for w in (u, v):
            A[w] = B[w] = slice(1, n[w] - 1)
        sa, sb = s[tuple(A)], s[tuple(B)]
        for inside in (True, False):
            e = np.stack(np.nonzero((sa == inside) & (sb != inside)), 1)
            if not len(e):
                continue
            e[:, u] += 1
            e[:, v] += 1
            eu, ev = np.eye(3, dtype=int)[u], np.eye(3, dtype=int)[v]
            q = [vid[tuple((e - eu - ev).T)], vid[tuple((e - ev).T)], vid[tuple(e.T)], vid[tuple((e - eu).T)]]
            Q.append(np.stack(q if inside else q[::-1], 1))
    return V, (np.concatenate(Q) if Q else np.zeros((0, 4), int))


def decimate(V, F, ratio):
    me = bpy.data.meshes.new("d")
    me.vertices.add(len(V))
    me.vertices.foreach_set("co", V.astype(np.float32).ravel())
    me.loops.add(F.size)
    me.loops.foreach_set("vertex_index", F.ravel().astype(np.int32))
    me.polygons.add(len(F))
    me.polygons.foreach_set("loop_start", np.arange(0, F.size, F.shape[1], dtype=np.int32))
    me.update()
    ob = bpy.data.objects.new("d", me)
    bpy.context.scene.collection.objects.link(ob)
    m = ob.modifiers.new("d", "DECIMATE")
    m.ratio = min(ratio, 1.0)
    m.use_collapse_triangulate = True
    ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
    r = ev.to_mesh()
    r.calc_loop_triangles()
    v = np.empty(len(r.vertices) * 3)
    r.vertices.foreach_get("co", v)
    t = np.empty(len(r.loop_triangles) * 3, np.int32)
    r.loop_triangles.foreach_get("vertices", t)
    ev.to_mesh_clear()
    bpy.data.objects.remove(ob)
    bpy.data.meshes.remove(me)
    return v.reshape(-1, 3), t.reshape(-1, 3)


def wire(pts, r, seg=5, closed=False):
    """Dünnes Rohr entlang eines Linienzugs -> (Punkte, Normalen, Dreiecke), z. B. Brillenfassung, Henkel"""
    p = np.asarray(pts, float)
    n = len(p)
    d = np.roll(p, -1, 0) - np.roll(p, 1, 0) if closed else np.gradient(p, axis=0)
    d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9)
    ref = np.array([0.0, 0.0, 1.0]) if abs(d[:, 2]).mean() < 0.7 else np.array([0.0, 1.0, 0.0])
    a = np.cross(d, ref)
    a /= np.maximum(np.linalg.norm(a, axis=1, keepdims=True), 1e-9)
    b = np.cross(d, a)
    ph = np.linspace(0, 2 * math.pi, seg, endpoint=False)
    N = a[:, None] * np.cos(ph)[None, :, None] + b[:, None] * np.sin(ph)[None, :, None]
    V = p[:, None] + N * r
    T = []
    for i in range(n if closed else n - 1):
        j = (i + 1) % n
        for k in range(seg):
            q = (k + 1) % seg
            T += [(i * seg + k, i * seg + q, j * seg + q), (i * seg + k, j * seg + q, j * seg + k)]
    T = np.array(T)
    V, N = V.reshape(-1, 3), N.reshape(-1, 3)
    fn = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
    fl = (fn * N[T[:, 0]]).sum(1) < 0
    T[fl] = T[fl][:, ::-1]
    return V, N, T
