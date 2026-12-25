"""Formprüfung ohne Grafikkarte: rechnet den Schadens-Vertexshader (damage_core.gdshaderinc) in numpy nach und zeichnet das
verformte Netz mit einfacher Spiegelung. Eingabe schreibt der Prüfstand mit "dump": 1.
Aufruf: python shape.py <ordner/name ohne Endung> <schadensnetz.glb> <bild.png> [ansicht ...]"""
import json
import sys

import numpy as np

import texture

from meshlib import read_glb  # noqa: F401  (gleiche Achsen und Namen wie beim Bau)
import struct
from preview import png

np.seterr(all="ignore")
TAU = 2 * np.pi
CT = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
NC = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}
VIEWS = {"schraeg": ((3.3, 1.60, -4.7), (0.0, 0.62, -1.1), 38), "nah": ((1.25, 1.35, -3.9), (0.15, 0.70, -1.9), 44), "seite": ((5.6, 1.1, -1.1), (0, 0.7, -0.9), 38),
         "oben": ((0.9, 3.6, -3.6), (0, 0.6, -1.3), 40), "heck": ((3.3, 1.6, 5.0), (0, 0.62, 1.3), 38), "hecknah": ((1.25, 1.35, 4.2), (0.15, 0.7, 2.2), 44),
         "rechts": ((4.6, 1.6, -3.4), (0.2, 0.65, 0.1), 38), "rechtsnah": ((3.0, 1.3, 0.9), (0.7, 0.75, 0.0), 44)}


def load(path):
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

    for nd in j["nodes"]:
        if "mesh" not in nd or nd["name"].startswith("Part_") or nd["name"] == "Far":
            continue
        for p in j["meshes"][nd["mesh"]]["primitives"]:
            at = p["attributes"]
            cu = np.concatenate([acc(at["TEXCOORD_2"]), acc(at["TEXCOORD_3"])], 1)
            yield nd["name"], j["materials"][p["material"]]["name"], acc(at["POSITION"]).astype(float), acc(at["NORMAL"]).astype(float), cu.astype(float), acc(p["indices"]).reshape(-1, 3).astype(int)


class Field:
    def __init__(self, base):
        m = json.load(open(base + ".json"))
        self.m = m
        self.lo, self.size, self.res = (np.array(m[k], float) for k in ("lo", "size", "res"))
        r = self.res.astype(int)
        self.d = np.fromfile(base + ".f32", np.float32).reshape(r[2], r[1], r[0], 4).astype(float)
        self.part = np.array(m["part"]).reshape(-1, 3, 4)
        self.flag = np.array(m["flag"])
        self.hood, self.lid = np.array(m["hood"])

    def at(self, p):
        """kubischer B-Spline wie dmg_at()"""
        c = np.clip((p - self.lo) / self.size, 0, 1) * (self.res - 1)
        i = np.floor(c).astype(int)
        f = c - i
        w = np.stack([(1 - f) ** 3, 3 * f ** 3 - 6 * f ** 2 + 4, -3 * f ** 3 + 3 * f ** 2 + 3 * f + 1, f ** 3]) / 6
        out = np.zeros((len(p), 4))
        top = (self.res - 1).astype(int)
        for a in range(4):
            for b in range(4):
                for g in range(4):
                    k = np.clip(i + np.array([a, b, g]) - 1, 0, top)
                    out += self.d[k[:, 2], k[:, 1], k[:, 0]] * (w[a][:, 0] * w[b][:, 1] * w[g][:, 2])[:, None]
        return out

    def panel(self, p, h, b, local):
        s = np.clip((p[:, 2] - b[0]) / (b[1] - b[0]), -0.05, 1.05)[:, None]
        one = np.ones(len(p))
        a = self.at(np.stack([p[:, 0], one * b[2], one * b[0]], 1))[:, :3]
        e = self.at(np.stack([p[:, 0], one * b[3], one * b[1]], 1))[:, :3]
        mx = a * (1 - s) + e * s
        d = mx + 0.22 * (local - mx) * (1 - s)
        x = p[:, 0] / 0.8
        s = s[:, 0]
        k = np.clip(h[1] + h[2] * x, 0.18, 0.82)
        l = np.where(s < k, s / k, (1 - s) / (1 - k))
        r = 0.045
        t = 0.5 * (l + 1 - np.sqrt((l - 1) ** 2 + r * r))
        d[:, 1] += h[0] * (np.maximum(t, 0) * (1 - 0.22 * x * x) + h[3] * x * s * (1 - s))
        return d

    def disp(self, p, part, boxes):
        q = self.at(p)
        d, fo = q[:, :3].copy(), q[:, 3].copy()
        for i, h, b, k in ((1, self.hood, boxes[0], 0.85), (2, self.lid, boxes[1], 0.8)):
            m = part == i
            if m.any() and h[0] > 0.001 and b is not None:
                d[m] = self.panel(p[m], h, b, d[m])
                fo[m] *= k
        return d, fo


def outward(p, F):
    h = F.size * [0.36, 0.36, 0.44]
    c = F.lo + F.size * 0.5
    c[1] = F.lo[1] + F.size[1] * 0.36
    d = (p - c) / h
    d[:, 1] = np.maximum(d[:, 1], -0.25)
    v = d ** 3 / h + [0, 1e-4, 0]
    return v / np.linalg.norm(v, axis=1, keepdims=True)


V = texture.crumple().astype(np.float32)
KNICK = np.max([np.linalg.norm(np.roll(V[..., :3], -1, k) - V[..., :3], axis=-1) for k in range(3)], 0)


def facets(q):
    """Knickmuster aus derselben Rechnung wie damage_crumple.png, räumlich interpoliert wie auf der Grafikkarte.
    Rückgabe Höhe, Steigung in Gitterkoordinaten, Abstand zum nächsten Knick 0..0.05"""
    n = len(V)
    c = q / texture.CN * n - 0.5
    i = np.floor(c).astype(int)
    f = c - i
    r = np.zeros((len(q), 4))
    for k in range(8):
        o = np.array([k & 1, k >> 1 & 1, k >> 2 & 1])
        j = (i + o) % n
        r += V[j[:, 0], j[:, 1], j[:, 2]] * np.prod(np.where(o, f, 1 - f), 1)[:, None]
    j = np.rint(c).astype(int) % n
    return r[:, 3], r[:, :3], 0.05 * (1 - np.clip(KNICK[j[:, 0], j[:, 1], j[:, 2]] / 0.6, 0, 1))


# Gitter der Falten: Zeilen = Achsen des Gitters in 1/m. Längs gestaucht, quer gestaucht, klein zerknittert
LAT = [np.array([[2.45, 0.85, 0.95], [-0.80, 3.05, 1.30], [0.45, -0.85, 4.10]]), np.array([[2.90, 0.70, 0.95], [-0.95, 2.70, 0.80], [0.55, -0.60, 2.05]]),
       np.array([[6.9, 2.2, -1.9], [-2.6, 7.4, 2.3], [1.7, -2.4, 7.9]])]
AMP = [0.135, 0.097, 0.018]


def folds(p, f, det, seed, soft=False):
    r, g, crest = np.zeros(len(p)), np.zeros((len(p), 3)), np.zeros(len(p))
    s = seed * 17
    W = [np.clip(f[:, 1] * 1.8, 0, 1), np.clip(np.maximum(f[:, 2], 0.8 * f[:, 3]) * 1.5, 0, 1), np.asarray(det) * np.ones(len(p))]
    k = f[:, 0] * (2 - f[:, 0])
    for i in range(3):
        if i == 2 and not np.any(W[2] > 0):
            continue
        A = LAT[i]
        w = np.array([0.075, 0.085, 0.020])[i]
        fr = np.array([4.3, 4.7, 13.0])[i]
        ph = p[:, [1, 2, 0]] * fr + s + i * 2.1
        am = AMP[i] * k * W[i]
        rd = ([0.0065, 0.0065, 0.0035][i] * (0.6 + 1.1 * (0.5 + 0.5 * np.sin(ph @ [0.9, 1.3, 0.7]))))[:, None]
        off = [0 * rd] + ([] if not soft else [rd * o for o in ([1, 1, 1], [1, -1, -1], [-1, 1, -1], [-1, -1, 1])])
        for o in off:
            q = (p + o + w * np.sin(ph)) @ A.T + (s + i * 2.1) * np.array([1.7, 2.3, 0.9])
            h, gq, e = facets(q)
            # Ableitung über die Verzerrung hinweg: dq/dp = A (E + w fr cos(ph) P)
            ga = gq @ A
            J = ga * (w * fr * np.cos(ph))
            gp = ga + J[:, [2, 0, 1]]
            r += h * am / len(off)
            g += gp * (am / len(off))[:, None]
        crest = np.maximum(crest, (1 - np.clip(e / 0.05, 0, 1)) * np.clip(np.abs(h) * 1.6 - 0.35, 0, 1) * np.minimum(W[i] * 1.5, 1))
    return r, g, crest


def deform(F, P, N, cu, boxes, seed):
    part, typ = np.rint(cu[:, 0]).astype(int), np.rint(cu[:, 3]).astype(int)
    d0, fo = F.disp(P, part, boxes)
    ref = np.where(np.abs(N[:, 1:2]) < 0.9, [[0.0, 1.0, 0.0]], [[1.0, 0.0, 0.0]])
    t = np.cross(N, ref)
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    b = np.cross(N, t)
    H = 0.03
    m = np.cross(t * H + F.disp(P + t * H, part, boxes)[0] - d0, b * H + F.disp(P + b * H, part, boxes)[0] - d0)
    on = m * np.sign((np.cross(t, b) * N).sum(1))[:, None] + N * 1e-6
    on /= np.linalg.norm(on, axis=1, keepdims=True)
    z1 = F.at(P + [0, 0, 0.12])[:, :3] - F.at(P - [0, 0, 0.12])[:, :3]
    x1 = F.at(P + [0.12, 0, 0])[:, :3] - F.at(P - [0.12, 0, 0])[:, :3]
    f = np.stack([fo, np.clip(-z1[:, 2] / 0.24 * 2.2 + 0.25 * np.hypot(z1[:, 0], z1[:, 1]), 0, 1),
                  np.clip(-x1[:, 0] / 0.24 * 2.6 + 0.8 * np.abs(x1[:, 2]), 0, 1), np.clip(np.abs(x1[:, 1]) + np.abs(z1[:, 1]) * 1.5, 0, 1)], 1)
    op = P + d0
    sk = typ < 2
    op[sk] += outward(P[sk], F) * folds(P[sk], f[sk], 0.0, seed)[0][:, None]
    op[~sk] -= outward(P[~sk], F) * (0.085 * f[~sk, 0] * (2 - f[~sk, 0]) * np.clip(np.maximum(f[~sk, 1], f[~sk, 2]) * 1.6, 0, 1))[:, None]
    rigid = F.flag[part, 2] >= 0.5
    op[rigid], on[rigid], f[rigid] = P[rigid], N[rigid], 0
    M = F.part[part]
    op = (M[:, :, :3] @ op[:, :, None])[:, :, 0] + M[:, :, 3]
    on = (M[:, :, :3] @ on[:, :, None])[:, :, 0]
    return op, on, f, F.flag[part, 0] > 0.5


def tex(uv):
    """Feinstruktur (damage_detail.png), vorher mit sips nach BMP gewandelt"""
    if TEX[0] is None:
        b = open(TEX[1], "rb").read()
        o, w, h, bpp = *struct.unpack("<I", b[10:14]), *struct.unpack("<ii", b[18:26]), struct.unpack("<H", b[28:30])[0]
        n = bpp // 8
        a = np.frombuffer(b, np.uint8, abs(h) * ((w * n + 3) // 4 * 4), o).reshape(abs(h), -1)[:, :w * n].reshape(abs(h), w, n)
        TEX[0] = (a if h < 0 else a[::-1])[..., 2::-1] / 255.0
    t = TEX[0]
    k = (np.mod(uv, 1.0) * [t.shape[1], t.shape[0]]).astype(int)
    return t[k[:, 1] % t.shape[0], k[:, 0] % t.shape[1]]


TEX = [None, "/tmp/x"]


def sky(d):
    u = d[:, 1]
    c = np.where((u > 0)[:, None], np.array([0.55, 0.68, 0.88]) + (1 - np.clip(u, 0, 1))[:, None] ** 3 * 0.45, np.array([0.20, 0.195, 0.19]))
    house = (np.abs(d[:, 0]) > 0.35) & (u > 0) & (u < 0.38)
    c[house] = [0.42, 0.36, 0.30]
    return c


def draw(parts, F, seed, eye, tgt, fov, size=(1000, 620), step=0.0032):
    eye, tgt = np.array(eye, float), np.array(tgt, float)
    d = tgt - eye
    d /= np.linalg.norm(d)
    rt = np.cross(d, [0, 1, 0])
    rt /= np.linalg.norm(rt)
    up = np.cross(rt, d)
    w, h = size
    k = h / 2 / np.tan(np.radians(fov / 2))
    zb = np.full(w * h, 1e9)
    img = np.full((w * h, 3), 0.80)
    img[w * h // 2:] = 0.62
    rng = np.random.default_rng(1)
    for name, mat, P, N, cu, I, op, on, f, gone in parts:
        T = I[~gone[I].any(1)]
        if not len(T):
            continue
        A, B, C = op[T[:, 0]], op[T[:, 1]], op[T[:, 2]]
        n = np.maximum(1, np.ceil(np.linalg.norm(np.cross(B - A, C - A), axis=1) / 2 / step ** 2 * 1.5)).astype(int)
        i = np.repeat(np.arange(len(T)), n)
        r = rng.random((len(i), 2))
        fl = r.sum(1) > 1
        r[fl] = 1 - r[fl]
        bc = np.stack([1 - r.sum(1), r[:, 0], r[:, 1]], 1)[..., None]
        mixv = lambda a: (a[T[i]] * bc).sum(1)
        q = mixv(op)
        v = q - eye
        z = v @ d
        x, y = (v @ rt / z * k + w / 2).astype(int), (h / 2 - v @ up / z * k).astype(int)
        ok = (z > 0.05) & (x >= 0) & (x < w) & (y >= 0) & (y < h)
        i, bc, v, z, x, y = i[ok], bc[ok], v[ok], z[ok], x[ok], y[ok]
        o = y * w + x
        np.minimum.at(zb, o, z + (0.0 if name != "Glass" else 0.0))
        s = z <= zb[o] + 1e-9
        i, bc, v, o = i[s], bc[s], v[s], o[s]
        p0, m, ff, c0 = mixv(P), mixv(on), mixv(f), cu[T[i, 0]]
        m /= np.maximum(np.linalg.norm(m, axis=1, keepdims=True), 1e-9)
        det = np.clip(ff[:, 0] / 0.30, 0, 1) ** 2
        _, g, cr = folds(p0, ff, det, seed, True)
        n0 = mixv(N)
        hh = np.maximum((outward(p0, F) * n0).sum(1), 0.25)[:, None]
        g = (g - m * (g * m).sum(1, keepdims=True)) * hh
        m = m - g
        m /= np.linalg.norm(m, axis=1, keepdims=True)
        vd = v / np.linalg.norm(v, axis=1, keepdims=True)
        back = (m * vd).sum(1) > 0
        m[back] *= -1
        alb = {"CarPaint": np.array([0.62, 0.54, 0.40]), "CarGlass": np.array([0.03, 0.035, 0.035])}.get(mat, np.array([0.05, 0.05, 0.055]))
        alb = np.repeat(alb[None], len(m), 0)
        if name == "Lights":
            alb[:] = [0.35, 0.33, 0.33]
        an = np.abs(n0)
        uv = np.where((an[:, 1] > np.maximum(an[:, 0], an[:, 2]))[:, None], p0[:, [2, 0]], np.where((an[:, 0] > an[:, 2])[:, None], p0[:, [2, 1]], p0[:, :2]))
        blob = 0.65 * tex(uv * 1.9 + seed)[:, 1] + 0.35 * tex(uv * 6.7 + seed * 3)[:, 1]
        t0 = np.clip((ff[:, 0] - 0.12) / 0.58, 0, 1)
        fold_chip = (mat == "CarPaint") & (cr * t0 * t0 * (3 - 2 * t0) * 0.62 + blob * 0.62 > 0.985)
        alb[fold_chip] = 0.05
        alb[np.rint(c0[:, 3]) == 1] *= 0.6
        dif = 0.30 + 0.85 * np.clip(m @ np.array([0.45, 0.80, -0.40]), 0, 1)
        re = vd - 2 * (vd * m).sum(1, keepdims=True) * m
        fr = (0.04 + 0.96 * (1 - np.clip(-(vd * m).sum(1), 0, 1)) ** 5)[:, None]
        img[o] = alb * dif[:, None] + fr * sky(re) + (0.35 * np.clip(re @ np.array([0.45, 0.80, -0.40]), 0, 1)[:, None] ** 60)
    return (np.clip(img, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8).reshape(h, w, 3)


def main():
    base, glb, out = sys.argv[1:4]
    TEX[1] = base.rsplit("/", 1)[0] + "/detail.bmp"
    F = Field(base)
    meta = json.load(open(glb[:-4] + ".json"))
    k = meta["parts"].get("2")
    boxes = ((meta["hood_front"], meta["hood_rear"], meta["hood_y0"], meta["hood_y1"]), (k["hi"][2], k["lo"][2], k["hi"][1] - 0.06, k["hi"][1]) if k else None)
    parts = []
    for name, mat, P, N, cu, I in load(glb):
        op, on, f, gone = deform(F, P, N, cu, boxes, 0.37)
        parts.append((name, mat, P, N, cu, I, op, on, f, gone))
    ims = [draw(parts, F, 0.37, *VIEWS[v], step=0.0019 if "nah" in v else 0.0032) for v in (sys.argv[4:] or ["schraeg", "nah"])]
    if len(ims) == 4:
        png(out, np.vstack([np.hstack(ims[:2]), np.hstack(ims[2:])]))
    else:
        png(out, np.hstack(ims))
    print(out)


main()
