"""Netzwerkzeuge des Schadensmodells: GLB lesen und schreiben, Dreieckssuppe schneiden, unterteilen, Grundkörper.
Läuft mit jedem Python samt numpy, Blender ist nicht nötig. Koordinaten wie im Spiel: x rechts, y oben, −z vorn."""
from __future__ import annotations

import json
import struct

import numpy as np

CT = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
NC = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}


def read_glb(path):
    b = open(path, "rb").read()
    n = struct.unpack("<I", b[12:16])[0]
    j = json.loads(b[20:20 + n])
    raw = b[28 + n:]

    def acc(i):
        a = j["accessors"][i]
        v = j["bufferViews"][a["bufferView"]]
        c = NC[a["type"]]
        q = np.frombuffer(raw, CT[a["componentType"]], a["count"] * c, v.get("byteOffset", 0) + a.get("byteOffset", 0))
        return q.reshape(-1, c) if c > 1 else q

    out = {}
    for nd in j["nodes"]:
        if "mesh" not in nd:
            continue
        for p in j["meshes"][nd["mesh"]]["primitives"]:
            at = p["attributes"]
            if "TEXCOORD_0" not in at or "NORMAL" not in at:      # der Schattenkörper „Shade“ hat beides nicht, er verformt sich im Spiel
                continue
            out[(nd["name"], j["materials"][p["material"]]["name"])] = dict(
                P=acc(at["POSITION"]).astype(float), N=acc(at["NORMAL"]).astype(float), U=acc(at["TEXCOORD_0"]).astype(float),
                A=acc(at["TEXCOORD_1"])[:, 0].astype(float) if "TEXCOORD_1" in at else None, I=acc(p["indices"]).reshape(-1, 3).astype(int))
    wheels = {nd["name"][6:]: np.array(nd.get("translation", [0, 0, 0]), float) for nd in j["nodes"] if nd["name"].startswith("Wheel_")}
    return out, wheels


class Soup:
    """Dreiecke mit Eckwerten P, N, U (UV), A (Verdeckung), E (Abstand zum Blechrand) und Flächenwerten part, pane, typ."""
    CORNER = ("P", "N", "U", "A", "E")
    FACE = ("part", "pane", "typ")

    def __init__(self, P, N, U, A, part=0, pane=-1, typ=0, E=None):
        P = np.asarray(P, float).reshape(-1, 3, 3)
        t = len(P)
        self.P = P
        self.N = np.broadcast_to(np.asarray(N, float), P.shape).copy()
        self.U = np.broadcast_to(np.asarray(U, float), (t, 3, 2)).copy()
        self.A = np.broadcast_to(np.asarray(A, float), (t, 3)).copy()
        self.E = np.full((t, 3), 0.5) if E is None else np.asarray(E, float)
        for k, v in (("part", part), ("pane", pane), ("typ", typ)):
            setattr(self, k, np.broadcast_to(np.asarray(v), (t,)).astype(int).copy())

    @staticmethod
    def of(d):
        I = d["I"]
        return Soup(d["P"][I], d["N"][I], d["U"][I], d["A"][I] if d["A"] is not None else 1.0)

    def __len__(self):
        return len(self.P)

    def take(self, m):
        s = Soup.__new__(Soup)
        for k in self.CORNER + self.FACE:
            setattr(s, k, getattr(self, k)[m].copy())
        return s

    @staticmethod
    def join(l):
        l = [s for s in l if s is not None and len(s)]
        s = Soup.__new__(Soup)
        for k in Soup.CORNER + Soup.FACE:
            setattr(s, k, np.concatenate([getattr(q, k) for q in l]))
        return s

    @property
    def c(self):
        return self.P.mean(1)

    def fn(self):
        return np.cross(self.P[:, 1] - self.P[:, 0], self.P[:, 2] - self.P[:, 0])

    def flipped(self):
        s = self.take(slice(None))
        for k in self.CORNER:
            setattr(s, k, getattr(s, k)[:, ::-1])
        s.N = -s.N
        return s

    def kind(self):
        return np.floor(self.U[:, 0, 0] + 0.01).astype(int)


def corners(s, k, i, w=None):
    return getattr(s, k)[np.arange(len(s)), i]


def clip(s, sd, mask=None):
    """Suppe an sd = 0 schneiden (sd: Wert je Ecke), beide Seiten bleiben. Rückgabe: (Suppe, liegt auf der positiven Seite)."""
    sd = np.where(np.abs(sd) < 1e-5, 0.0, sd)
    pos, neg = (sd > 0).any(1), (sd < 0).any(1)
    cut = pos & neg
    if mask is not None:
        cut &= mask
    keep = s.take(~cut)
    side = sd[~cut].sum(1) > 0
    if not cut.any():
        return keep, side
    q, d = s.take(cut), sd[cut]
    out, sg = [keep], [side]
    # Ecke, die allein auf ihrer Seite liegt, nach vorn drehen
    sp = np.sign(d)
    alone = np.where((sp > 0).sum(1) == 1, np.argmax(sp > 0, 1), np.argmax(sp < 0, 1))
    onone = (sp == 0).any(1)
    alone = np.where(onone, np.argmax(sp == 0, 1), alone)
    r = (alone[:, None] + np.arange(3)[None]) % 3
    ix = np.arange(len(q))[:, None]
    for k in Soup.CORNER:
        setattr(q, k, getattr(q, k)[ix, r])
    d = d[ix, r]

    def mk(sel, idx):
        """idx: drei Ecken als (i, j): Schnitt auf Kante i-j, bei i == j die Ecke selbst"""
        t = q.take(sel)
        dd = d[sel]
        for k in Soup.CORNER:
            v = getattr(t, k)
            cs = []
            for i, j in idx:
                if i == j:
                    cs.append(v[:, i])
                    continue
                f = dd[:, i] / (dd[:, i] - dd[:, j])
                f = f.reshape((-1,) + (1,) * (v.ndim - 2))
                cs.append(v[:, i] * (1 - f) + v[:, j] * f)
            setattr(t, k, np.stack(cs, 1))
        return t

    z = d[:, 0] == 0
    a = ~z
    if a.any():
        out += [mk(a, ((0, 0), (0, 1), (0, 2))), mk(a, ((0, 1), (1, 1), (2, 2))), mk(a, ((0, 1), (2, 2), (0, 2)))]
        s0 = d[a][:, 0] > 0
        sg += [s0, ~s0, ~s0]
    if z.any():
        out += [mk(z, ((0, 0), (1, 1), (1, 2))), mk(z, ((0, 0), (1, 2), (2, 2)))]
        s1 = d[z][:, 1] > 0
        sg += [s1, ~s1]
    return Soup.join(out), np.concatenate(sg)


def subdivide(s, lmax, passes=5):
    """Kanten halbieren, bis keine länger als lmax(Mitte) ist. Das Maß hängt nur von der Kante ab, Nachbarn bleiben dicht."""
    for _ in range(passes):
        P = s.P
        mid = 0.5 * (P + P[:, [1, 2, 0]])
        L = np.linalg.norm(P - P[:, [1, 2, 0]], axis=2)
        sp = L > lmax(mid.reshape(-1, 3)).reshape(-1, 3)
        n = sp.sum(1)
        if not n.any():
            break
        out = [s.take(n == 0)]

        def build(sel, tris):
            t0 = s.take(sel)
            for tri in tris:
                t = t0.take(slice(None))
                for k in Soup.CORNER:
                    v = getattr(t0, k)
                    cs = [v[:, i] if i == j else 0.5 * (v[:, i] + v[:, j]) for i, j in tri]
                    q = np.stack(cs, 1)
                    if k == "N":
                        q /= np.maximum(np.linalg.norm(q, axis=2, keepdims=True), 1e-9)
                    setattr(t, k, q)
                out.append(t)

        v, m = (lambda i: (i, i)), (lambda i: (i, (i + 1) % 3))
        for e in range(3):
            a, b, c = e, (e + 1) % 3, (e + 2) % 3
            sel = (n == 1) & sp[:, e]
            if sel.any():
                build(sel, ((v(a), m(a), v(c)), (m(a), v(b), v(c))))
            sel = (n == 2) & ~sp[:, e]                           # Kante a-b bleibt, b-c und c-a werden geteilt
            if sel.any():
                build(sel, ((v(c), m(c), m(b)), (m(c), v(a), v(b)), (m(c), v(b), m(b))))
        sel = n == 3
        if sel.any():
            build(sel, ((v(0), m(0), m(2)), (m(0), v(1), m(1)), (m(2), m(1), v(2)), (m(0), m(1), m(2))))
        s = Soup.join(out)
    return s


def weld_ids(P, q=1e-4):
    k = np.round(P.reshape(-1, 3) / q).astype(np.int64)
    _, w = np.unique(k, axis=0, return_inverse=True)
    return w.ravel()


def components(P):
    """Zusammenhängende Teile über gemeinsame Punkte; P: (T, 3, 3)"""
    T = weld_ids(P).reshape(-1, 3)
    lab = np.arange(T.max() + 1)
    while True:
        m = lab[T].min(1)
        new = lab.copy()
        for c in range(3):
            np.minimum.at(new, T[:, c], m)
        new = new[new]
        if (new == lab).all():
            break
        lab = new
    _, r = np.unique(lab[T[:, 0]], return_inverse=True)
    return r.ravel()


def boundary(P):
    """Randkanten einer Suppe: (K, 2, 3) Punkte in Umlaufrichtung und Dreiecksnummer"""
    T = weld_ids(P).reshape(-1, 3)
    n = T.max() + 1
    e = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]])
    ti = np.tile(np.arange(len(T)), 3)
    co = np.concatenate([np.stack([P[:, i], P[:, j]], 1) for i, j in ((0, 1), (1, 2), (2, 0))])
    s = np.sort(e, 1)
    key = s[:, 0] * n + s[:, 1]
    _, inv, cnt = np.unique(key, return_inverse=True, return_counts=True)
    b = (cnt[inv.ravel()] == 1) & (e[:, 0] != e[:, 1])
    return co[b], ti[b]


def seg_dist(q, A, B, chunk=2048):
    out = np.full(len(q), 9.0)
    if len(A) == 0:
        return out
    ab = B - A
    L2 = np.maximum((ab ** 2).sum(1), 1e-18)
    for i in range(0, len(q), chunk):
        p = q[i:i + chunk, None, :] - A[None]
        t = np.clip((p * ab[None]).sum(2) / L2[None], 0, 1)
        d = p - t[..., None] * ab[None]
        out[i:i + chunk] = np.sqrt((d ** 2).sum(2).min(1))
    return out


def nearest(q, ref, chunk=1024):
    r = np.empty(len(q), int)
    old = np.seterr(all="ignore")                                # Accelerate meldet hier Scheinfehler
    rr = (ref ** 2).sum(1)
    for i in range(0, len(q), chunk):
        p = q[i:i + chunk]
        r[i:i + chunk] = np.argmin((p ** 2).sum(1)[:, None] + rr[None] - 2 * p @ ref.T, 1)
    np.seterr(**old)
    return r


# ---- Grundkörper --------------------------------------------------------------------------------------
def box(c, s, b=0.008, R=None):
    """Quader mit gefasten Kanten: Dreiecke und Normalen"""
    h = np.asarray(s, float) / 2
    b = min(b, 0.45 * h.min() * 2 / 2)
    T, N = [], []
    ax = np.eye(3)
    sg = (-1, 1)

    def quad(p, n):
        p, n = np.array(p, float), np.array(n, float)
        if np.dot(np.cross(p[1] - p[0], p[2] - p[0]), n.mean(0)) < 0:
            p, n = p[::-1], n[::-1]
        for t in ((0, 1, 2), (0, 2, 3)):
            T.append(p[list(t)])
            N.append(n[list(t)])

    for a in range(3):
        u, v = (a + 1) % 3, (a + 2) % 3
        for s0 in sg:
            f = lambda i, j: ax[a] * s0 * h[a] + ax[u] * i * (h[u] - b) + ax[v] * j * (h[v] - b)
            quad([f(-1, -1), f(1, -1), f(1, 1), f(-1, 1)], [ax[a] * s0] * 4)
        for s1 in sg:                                           # Fasen parallel zur Achse a
            for s2 in sg:
                g = lambda k, o: ax[a] * k * (h[a] - b) + (ax[u] * s1 * h[u] + ax[v] * s2 * (h[v] - b) if o == 0 else ax[u] * s1 * (h[u] - b) + ax[v] * s2 * h[v])
                quad([g(-1, 0), g(1, 0), g(1, 1), g(-1, 1)], [ax[u] * s1, ax[u] * s1, ax[v] * s2, ax[v] * s2])
    for s1 in sg:
        for s2 in sg:
            for s3 in sg:
                q = np.array([[s1 * h[0], s2 * (h[1] - b), s3 * (h[2] - b)], [s1 * (h[0] - b), s2 * h[1], s3 * (h[2] - b)], [s1 * (h[0] - b), s2 * (h[1] - b), s3 * h[2]]])
                n = np.array([[s1, 0, 0], [0, s2, 0], [0, 0, s3]], float)
                if s1 * s2 * s3 < 0:
                    q, n = q[::-1], n[::-1]
                T.append(q)
                N.append(n)
    T, N = np.array(T), np.array(N)
    if R is not None:
        T, N = T @ np.asarray(R).T, N @ np.asarray(R).T
    return T + np.asarray(c, float), N


def tube(pts, r, n=10, cap=True, closed=False):
    """Rohr entlang eines Linienzugs; r Zahl oder je Punkt"""
    p = np.asarray(pts, float)
    m = len(p)
    r = np.broadcast_to(np.asarray(r, float), (m,))
    t = np.gradient(p, axis=0)
    t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9)
    up = np.array([0, 1.0, 0]) if abs(t[0][1]) < 0.9 else np.array([1.0, 0, 0])
    ring, nr = [], []
    a = 2 * np.pi * np.arange(n) / n
    for i in range(m):
        u = np.cross(up, t[i])
        u /= np.linalg.norm(u)
        v = np.cross(t[i], u)
        d = np.cos(a)[:, None] * u + np.sin(a)[:, None] * v
        up = v
        ring.append(p[i] + d * r[i])
        nr.append(d)
    G, M = np.array(ring), np.array(nr)
    j = (np.arange(n) + 1) % n
    T = np.concatenate([np.stack([G[:-1], G[1:], G[1:][:, j]], 2).reshape(-1, 3, 3), np.stack([G[:-1], G[1:][:, j], G[:-1][:, j]], 2).reshape(-1, 3, 3)])
    N = np.concatenate([np.stack([M[:-1], M[1:], M[1:][:, j]], 2).reshape(-1, 3, 3), np.stack([M[:-1], M[1:][:, j], M[:-1][:, j]], 2).reshape(-1, 3, 3)])
    if cap:
        for i, sg in ((0, -1), (m - 1, 1)):
            c = np.stack([np.broadcast_to(p[i], G[i].shape), G[i], G[i][j]], 1)
            T = np.concatenate([T, c])
            N = np.concatenate([N, np.broadcast_to(t[i] * sg, c.shape)])
    return fix(T, N)


def fix(T, N):
    """Umlaufsinn nach der Normale richten"""
    f = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    q = (f * N.sum(1)).sum(1) < 0
    T, N = T.copy(), N.copy()
    T[q], N[q] = T[q][:, ::-1], N[q][:, ::-1]
    return T, N


def lathe(axis0, axis1, prof, n=24):
    """Drehkörper um die Strecke axis0-axis1; prof = [(Weg 0..Länge, Radius)] mit harten Kanten"""
    a, b = np.asarray(axis0, float), np.asarray(axis1, float)
    t = (b - a) / np.linalg.norm(b - a)
    up = np.array([0, 1.0, 0]) if abs(t[1]) < 0.9 else np.array([1.0, 0, 0])
    u = np.cross(up, t)
    u /= np.linalg.norm(u)
    v = np.cross(t, u)
    an = 2 * np.pi * np.arange(n + 1) / n
    d = np.cos(an)[:, None] * u + np.sin(an)[:, None] * v
    T, N = [], []
    for (s0, r0), (s1, r1) in zip(prof[:-1], prof[1:]):
        p0, p1 = a + t * s0 + d * r0, a + t * s1 + d * r1
        nn = d * (s1 - s0) - t * (r1 - r0)
        nn /= max(np.linalg.norm(nn[0]), 1e-9)
        T += [np.stack([p0[:-1], p1[:-1], p1[1:]], 1), np.stack([p0[:-1], p1[1:], p0[1:]], 1)]
        N += [np.stack([nn[:-1], nn[:-1], nn[1:]], 1), np.stack([nn[:-1], nn[1:], nn[1:]], 1)]
    T, N = np.concatenate(T), np.concatenate(N)
    ok = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) > 1e-10
    return fix(T[ok], N[ok])


def grid(G, out=None):
    """Punktraster -> Dreiecke mit weichen Normalen; out: Richtung, in die die Normalen zeigen sollen"""
    G = np.asarray(G, float)
    N = np.cross(np.gradient(G, axis=0), np.gradient(G, axis=1))
    N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-12)
    if out is not None and (N * np.asarray(out, float)).sum() < 0:
        N = -N
    ix = ((slice(None, -1), slice(None, -1)), (slice(1, None), slice(None, -1)), (slice(1, None), slice(1, None)), (slice(None, -1), slice(1, None)))
    T = np.concatenate([np.stack([G[ix[i]].reshape(-1, 3) for i in q], 1) for q in ((0, 1, 2), (0, 2, 3))])
    M = np.concatenate([np.stack([N[ix[i]].reshape(-1, 3) for i in q], 1) for q in ((0, 1, 2), (0, 2, 3))])
    return fix(T, M)


# ---- Ausgabe -----------------------------------------------------------------------------------------
def index_mesh(s):
    """Ecken zusammenfassen. Bauteil, Scheibe, Randabstand und Art stehen in TEXCOORD_2/3 (in Godot CUSTOM0)."""
    n = len(s) * 3
    f = lambda a: np.repeat(a.astype(float), 3)
    V = np.concatenate([s.P.reshape(n, 3), s.N.reshape(n, 3), s.U.reshape(n, 2), s.A.reshape(n, 1), np.zeros((n, 1)),
                        f(s.part)[:, None], f(s.pane)[:, None], s.E.reshape(n, 1), f(s.typ)[:, None]], 1).astype(np.float32)
    q = np.array([2e-5] * 3 + [0.004] * 3 + [5e-4] * 2 + [0.01, 1.0, 1.0, 1.0, 0.002, 1.0])
    k = np.round(V / q).astype(np.int64)
    h = np.zeros(n, np.uint64)
    for i in range(k.shape[1]):
        h = (h * np.uint64(1099511628211)) ^ (k[:, i].astype(np.uint64) + np.uint64(0x9E3779B97F4A7C15))
    _, first, inv = np.unique(h, return_index=True, return_inverse=True)
    I = inv.ravel().reshape(-1, 3)
    I = I[(I[:, 0] != I[:, 1]) & (I[:, 1] != I[:, 2]) & (I[:, 2] != I[:, 0])]
    return V[first], I.astype(np.uint32)


def apart(V):
    """Bauteile um Hundertstelmillimeter gegeneinander versetzen. Die Netzvereinfachung beim Import verschweißt Ecken gleicher
    Lage, ohne auf die Bauteilnummer zu achten: fällt ein Teil ab, zögen gemeinsame Dreiecke der groben Stufen Fäden."""
    V = V.copy()
    V[:, 1] += (np.rint(V[:, 10]) * 3 + np.rint(V[:, 13])).astype(np.float32) * np.float32(6e-6)
    return V


def write_glb(path, nodes, extras):
    """nodes: {Name: {Material: Soup}}"""
    j = dict(asset=dict(version="2.0", generator="damage_build"), scene=0, scenes=[dict(nodes=[0])], nodes=[dict(name="Damage", children=[], extras=extras)],
             meshes=[], materials=[], accessors=[], bufferViews=[], buffers=[])
    raw = bytearray()
    mats = {}

    def acc(a, typ, target, mm=False):
        while len(raw) % 4:
            raw.append(0)
        j["bufferViews"].append(dict(buffer=0, byteOffset=len(raw), byteLength=a.nbytes, target=target))
        raw.extend(a.tobytes())
        d = dict(bufferView=len(j["bufferViews"]) - 1, componentType=5125 if a.dtype == np.uint32 else 5126, count=len(a), type=typ)
        if mm:
            d.update(min=[float(x) for x in a.min(0)], max=[float(x) for x in a.max(0)])
        j["accessors"].append(d)
        return len(j["accessors"]) - 1

    stat = {}
    for name, surf in nodes.items():
        prims = []
        for mat, s in surf.items():
            if s is None or len(s) == 0:
                continue
            V, I = index_mesh(s)
            V = apart(V)
            stat[name + "/" + mat] = (len(V), len(I))
            if mat not in mats:
                mats[mat] = len(mats)
                j["materials"].append(dict(name=mat, pbrMetallicRoughness=dict(baseColorFactor=[0.6, 0.6, 0.6, 1])))
            at = dict(POSITION=acc(V[:, 0:3].copy(), "VEC3", 34962, True), NORMAL=acc(V[:, 3:6].copy(), "VEC3", 34962), TEXCOORD_0=acc(V[:, 6:8].copy(), "VEC2", 34962),
                      TEXCOORD_1=acc(V[:, 8:10].copy(), "VEC2", 34962), TEXCOORD_2=acc(V[:, 10:12].copy(), "VEC2", 34962), TEXCOORD_3=acc(V[:, 12:14].copy(), "VEC2", 34962))
            prims.append(dict(attributes=at, indices=acc(I.reshape(-1), "SCALAR", 34963), material=mats[mat]))
        if not prims:
            continue
        j["meshes"].append(dict(name=name, primitives=prims))
        j["nodes"].append(dict(name=name, mesh=len(j["meshes"]) - 1))
        j["nodes"][0]["children"].append(len(j["nodes"]) - 1)
    j["buffers"] = [dict(byteLength=len(raw))]
    js = json.dumps(j, ensure_ascii=False).encode()
    js += b" " * (-len(js) % 4)
    raw += b"\0" * (-len(raw) % 4)
    with open(path, "wb") as f:
        f.write(struct.pack("<III", 0x46546C67, 2, 28 + len(js) + len(raw)))
        f.write(struct.pack("<II", len(js), 0x4E4F534A) + js)
        f.write(struct.pack("<II", len(raw), 0x004E4942) + bytes(raw))
    return stat
