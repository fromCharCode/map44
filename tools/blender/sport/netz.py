"""Netzbau für die Sporthallen: schreibt GLB unmittelbar mit numpy, ohne Blender.

Achsen wie im Spiel: x Ost, y oben, z Süd, Meter. Vorderseiten gegen den Uhrzeigersinn. Jeder Eckpunkt trägt
  COLOR.rgb Farbe (sRGB), COLOR.a Bauart/31 (Liste in shaders/sport_innen.gdshader und shaders/sport_huelle.gdshader)
  UV        Lage auf der Fläche in Metern
  UV2.x     Lampenlicht an dieser Stelle (hier vorausgerechnet), UV2.y frei
"""
import json
import struct

import numpy as np


def eins(a):
    a = np.asarray(a, float)
    return a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-12)


class Netz:
    def __init__(self, licht=None):
        self.teile = {}          # Werkstoff -> Liste von Feldern je Dreiecksecke
        self.fest = []           # Dreiecke der Kollision
        self.licht = licht       # licht(P, N, zone) -> Helligkeit
        self.zone = 0
        self.mat = "Innen"
        self.koll = False

    # --- Grundform -------------------------------------------------------------------------------------------------
    def viele(self, Q, farbe, art=0, uv=None, licht=None, koll=None, mat=None, glatt=None, teil=0.0, ao=None):
        """Q (m, 4, 3): Vierecke, Umlauf gegen den Uhrzeigersinn von vorn. teil: größte Kantenlänge, danach wird zerlegt (für das Lampenlicht je Ecke)"""
        Q = np.asarray(Q, float).reshape(-1, 4, 3)
        n = np.cross(Q[:, 2] - Q[:, 0], Q[:, 3] - Q[:, 1])
        gut = np.linalg.norm(n, axis=1) > 1e-7
        Q, n = Q[gut], eins(n[gut])
        if not len(Q):
            return
        if koll if koll is not None else self.koll:
            self.fest.append(Q[:, [0, 1, 2, 0, 2, 3]].reshape(-1, 3))
        if uv is None:
            uv = self.uv_wand(Q, n)
        else:
            uv = np.broadcast_to(np.asarray(uv, float), (len(gut), 4, 2))[gut]
        N = np.repeat(n[:, None], 4, 1) if glatt is None else np.asarray(glatt, float).reshape(-1, 4, 3)[gut]
        L = None if licht is None else np.broadcast_to(np.asarray(licht, float), (len(gut), 4))[gut]
        A = None if ao is None else np.broadcast_to(np.asarray(ao, float), (len(gut), 4))[gut]
        F = np.asarray(farbe, float)
        if F.ndim > 1:
            F = np.broadcast_to(F, (len(gut), 3))[gut]
        if teil > 0:
            k = np.maximum(np.linalg.norm(Q[:, 1] - Q[:, 0], axis=1), np.linalg.norm(Q[:, 2] - Q[:, 3], axis=1))
            m = np.maximum(np.linalg.norm(Q[:, 3] - Q[:, 0], axis=1), np.linalg.norm(Q[:, 2] - Q[:, 1], axis=1))
            nu, nv = np.maximum(1, np.ceil(k / teil - 1e-6)).astype(int), np.maximum(1, np.ceil(m / teil - 1e-6)).astype(int)
            for a, b in sorted(set(zip(nu, nv))):
                w = (nu == a) & (nv == b)
                self._rein(self._raster(Q[w], a, b), self._raster(N[w], a, b), self._raster(uv[w], a, b), F if F.ndim == 1 else np.repeat(F[w], a * b, 0), art,
                           None if L is None else self._raster(L[w][..., None], a, b)[..., 0], None if A is None else self._raster(A[w][..., None], a, b)[..., 0], mat)
        else:
            self._rein(Q, N, uv, F, art, L, A, mat)

    @staticmethod
    def _raster(Q, a, b):
        if a == 1 and b == 1:
            return Q
        u, v = np.meshgrid(np.arange(a + 1) / a, np.arange(b + 1) / b, indexing="ij")
        G = ((1 - u) * (1 - v))[None, :, :, None] * Q[:, None, None, 0] + (u * (1 - v))[None, :, :, None] * Q[:, None, None, 1] + (u * v)[None, :, :, None] * Q[:, None, None, 2] + ((1 - u) * v)[None, :, :, None] * Q[:, None, None, 3]
        return np.stack([G[:, :-1, :-1], G[:, 1:, :-1], G[:, 1:, 1:], G[:, :-1, 1:]], 3).reshape(-1, 4, Q.shape[-1])

    def _rein(self, Q, N, uv, F, art, L, A, mat):
        m = len(Q)
        i = [0, 1, 2, 0, 2, 3]
        P, N = Q[:, i].reshape(-1, 3), eins(N[:, i].reshape(-1, 3))
        if L is None:
            L = self.licht(P, N, self.zone) if self.licht else np.zeros(len(P))
        else:
            L = L[:, i].ravel()
        if A is not None:
            L = L * A[:, i].ravel()
        C = np.empty((len(P), 4))
        C[:, :3] = F if F.ndim == 1 else np.repeat(F, 6, 0)
        C[:, 3] = art / 31.0
        self.teile.setdefault(mat or self.mat, []).append((P, N, uv[:, i].reshape(-1, 2), C, np.c_[L, np.zeros(len(P))]))

    def roh(self, mat, Q, C, uv, n=None):
        """Vierecke mit eigener Belegung von COLOR, für fremde Shader (haus_glas)"""
        Q = np.asarray(Q, float).reshape(-1, 4, 3)
        nn = eins(np.cross(Q[:, 2] - Q[:, 0], Q[:, 3] - Q[:, 1])) if n is None else np.broadcast_to(n, (len(Q), 3))
        i = [0, 1, 2, 0, 2, 3]
        C = np.broadcast_to(np.asarray(C, float).reshape(-1, 1, 4), (len(Q), 6, 4)).reshape(-1, 4)
        self.teile.setdefault(mat, []).append((Q[:, i].reshape(-1, 3), np.repeat(nn, 6, 0), np.asarray(uv, float).reshape(-1, 4, 2)[:, i].reshape(-1, 2), C, np.zeros((len(Q) * 6, 2))))

    @staticmethod
    def uv_wand(Q, n):
        flach = np.abs(n[:, 1]) > 0.8
        t = eins(np.cross([0, 1, 0], n) + np.where(flach[:, None], [1.0, 0, 0], 0))
        hoch = np.cross(n, t)
        W = np.stack([np.einsum("mij,mj->mi", Q, t), np.where((np.abs(n[:, 1]) < 0.3)[:, None], Q[..., 1], np.einsum("mij,mj->mi", Q, hoch))], -1)
        return np.where(flach[:, None, None], Q[..., [0, 2]], W)

    # --- Körper ---------------------------------------------------------------------------------------------------
    def q(self, a, b, c, d, farbe, art=0, **k):
        self.viele([[a, b, c, d]], farbe, art, **k)

    def kasten(self, a, b, farbe, art=0, ohne="", **k):
        """Achsparalleler Quader. ohne: Seiten weglassen aus x X y Y z Z (klein = kleinere Koordinate)"""
        (x0, y0, z0), (x1, y1, z1) = np.minimum(a, b), np.maximum(a, b)
        s = {"X": [(x1, y0, z1), (x1, y0, z0), (x1, y1, z0), (x1, y1, z1)], "x": [(x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)],
             "Y": [(x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0)], "y": [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)],
             "Z": [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], "z": [(x1, y0, z0), (x0, y0, z0), (x0, y1, z0), (x1, y1, z0)]}
        self.viele([s[i] for i in s if i not in ohne], farbe, art, **k)

    def balken(self, a, b, breit, hoch, farbe, art=0, enden=False, oben=(0, 1, 0), **k):
        """Rechteckstäbe von a nach b (auch viele auf einmal)"""
        a, b = np.atleast_2d(np.asarray(a, float)), np.atleast_2d(np.asarray(b, float))
        d = eins(b - a)
        o = np.broadcast_to(np.asarray(oben, float), d.shape)
        steil = np.abs(np.einsum("ij,ij->i", d, o)) > 0.98
        o = np.where(steil[:, None], [1.0, 0, 0], o)
        s = eins(np.cross(d, o)) * breit / 2
        h = eins(np.cross(s, d)) * hoch / 2
        e = [-s - h, s - h, s + h, -s + h]
        Q = []
        for i in range(4):
            j = (i + 1) % 4
            Q.append(np.stack([a + e[i], a + e[j], b + e[j], b + e[i]], 1)[:, ::-1])
        if enden:
            Q.append(np.stack([a + e[3], a + e[2], a + e[1], a + e[0]], 1)[:, ::-1])
            Q.append(np.stack([b + e[0], b + e[1], b + e[2], b + e[3]], 1)[:, ::-1])
        self.viele(np.concatenate(Q), farbe, art, **k)

    def rohr(self, a, b, r, farbe, art=0, n=6, r2=None, deckel=False, **k):
        a, b = np.atleast_2d(np.asarray(a, float)), np.atleast_2d(np.asarray(b, float))
        r2 = r if r2 is None else r2
        d = eins(b - a)
        hilf = np.where((np.abs(d[:, 1]) > 0.9)[:, None], [1.0, 0, 0], [0, 1.0, 0])
        s = eins(np.cross(d, hilf))
        o = np.cross(s, d)
        w = np.arange(n + 1) * 2 * np.pi / n
        R = np.cos(w)[None, :, None] * s[:, None] + np.sin(w)[None, :, None] * o[:, None]
        A, B = a[:, None] + R * r, b[:, None] + R * r2
        Q = np.stack([A[:, :-1], B[:, :-1], B[:, 1:], A[:, 1:]], 2).reshape(-1, 4, 3)
        G = np.stack([R[:, :-1], R[:, :-1], R[:, 1:], R[:, 1:]], 2).reshape(-1, 4, 3)
        if np.einsum("ij,ij->i", np.cross(Q[:, 2] - Q[:, 0], Q[:, 3] - Q[:, 1]), G.mean(1)).sum() < 0:
            Q, G = Q[:, ::-1], G[:, ::-1]
        self.viele(Q, farbe, art, glatt=G, **k)
        if deckel:
            for M, E, vz in ((a, A, -1), (b, B, 1)):
                T = np.stack([np.repeat(M[:, None], n, 1), E[:, :-1], E[:, 1:], np.repeat(M[:, None], n, 1)], 2).reshape(-1, 4, 3)
                # Dreieck als Viereck mit doppeltem Mittelpunkt: Umlauf nach der Achse richten
                nn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
                T = np.where((np.einsum("ij,ij->i", nn, np.repeat(d, n, 0)) * vz < 0)[:, None, None], T[:, [0, 2, 1, 3]], T)
                self.viele(T + 0.0, farbe, art, glatt=np.repeat(np.repeat(d * vz, n, 0)[:, None], 4, 1), **k)

    def prisma(self, umriss, y0, y1, farbe, art=0, oben=True, unten=False, seiten=True, **k):
        """Senkrechtes Prisma über einem konvexen Umriss [(x, z)]"""
        p = np.asarray(umriss, float)
        if sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p))) > 0:
            p = p[::-1]          # in x, z von oben gesehen gegen den Uhrzeigersinn
        m = len(p)
        if seiten:
            self.viele([[(p[i][0], y0, p[i][1]), (p[(i + 1) % m][0], y0, p[(i + 1) % m][1]), (p[(i + 1) % m][0], y1, p[(i + 1) % m][1]), (p[i][0], y1, p[i][1])] for i in range(m)], farbe, art, **k)
        for y, an in ((y1, oben), (y0, unten)):
            if an:
                f = [[p[0], p[i], p[i + 1], p[i + 1] if i + 2 >= m else p[i + 2]] for i in range(1, m - 1, 2)]
                Q = np.array([[(x, y, z) for x, z in w] for w in f])
                self.viele(Q if y == y1 else Q[:, ::-1], farbe, art, **k)

    def lochwand(self, o, u, laenge, y0, y1, loecher, farbe, art=0, **k):
        """Senkrechte Wand ab o in Richtung u (x, z), Vorderseite rechts von u gesehen (u nach Osten: Blickseite Süden). loecher [(a0, a1, y0, y1)] entlang u"""
        o, u = np.asarray(o, float), eins(np.asarray(u, float))
        A = sorted({0.0, float(laenge)} | {min(max(float(v), 0.0), laenge) for l in loecher for v in l[:2]})
        Y = sorted({float(y0), float(y1)} | {min(max(float(v), y0), y1) for l in loecher for v in l[2:4]})
        Q = []
        for a, b in zip(A, A[1:]):
            for c, d in zip(Y, Y[1:]):
                m, h = (a + b) / 2, (c + d) / 2
                if any(l[0] < m < l[1] and l[2] < h < l[3] for l in loecher):
                    continue
                p, r = o + u * a, o + u * b
                Q.append([(p[0], c, p[1]), (r[0], c, r[1]), (r[0], d, r[1]), (p[0], d, p[1])])
        if Q:
            self.viele(Q, farbe, art, **k)

    def wand(self, o, u, laenge, y0, y1, loecher, farbe, art=0, **k):
        """Wie lochwand, dazu eine dunkle Sockelleiste 10 cm hoch, unterbrochen an den Türen"""
        self.lochwand(o, u, laenge, y0, y1, loecher, farbe, art, **k)
        v = eins(np.asarray(u, float))
        self.lochwand(np.asarray(o, float) + np.array([-v[1], v[0]]) * 0.016, u, laenge, y0, y0 + 0.10, [(l[0], l[1], y0 - 1, y0 + 1) for l in loecher if l[2] < y0 + 0.05], (0.24, 0.24, 0.25), 0)

    # --- Zusammenstellung -------------------------------------------------------------------------------------------
    def drehen(self, winkel, ort=(0, 0, 0)):
        c, s = np.cos(winkel), np.sin(winkel)
        M = np.array([[c, 0, -s], [0, 1, 0], [s, 0, c]])
        self.teile = {m: [(P @ M.T + ort, N @ M.T, U, C, L) for P, N, U, C, L in l] for m, l in self.teile.items()}
        self.fest = [P @ M.T + ort for P in self.fest]
        return self

    def dazu(self, n):
        for m, l in n.teile.items():
            self.teile.setdefault(m, []).extend(l)
        self.fest += n.fest

    def dreiecke(self):
        return sum(len(t[0]) // 3 for l in self.teile.values() for t in l)


def _packen(l):
    P, N, U, C, L = (np.concatenate([t[i] for t in l]).astype(np.float32) for i in range(5))
    C = np.clip(np.round(C * 255), 0, 255).astype(np.uint8)
    S = np.concatenate([np.round(P * 2000), np.round(N * 120), np.round(U * 1000), C, np.round(L * 200)], 1).astype(np.int64)
    _, erst, I = np.unique(S, axis=0, return_index=True, return_inverse=True)
    return P[erst], N[erst], U[erst], C[erst], L[erst], I.ravel().astype(np.uint32)


def schreibe(datei, knoten):
    """knoten {Name: Netz}: ein Netzknoten je Eintrag, eine Zeichenfläche je Werkstoff"""
    g = {"asset": {"version": "2.0", "generator": "map44"}, "scene": 0, "scenes": [{"nodes": []}], "nodes": [], "meshes": [], "materials": [], "accessors": [], "bufferViews": [], "buffers": [{}]}
    puffer, mats, zeilen = bytearray(), {}, []

    def akz(a, typ, art, ziel, **mehr):
        while len(puffer) % 4:
            puffer.append(0)
        g["bufferViews"].append({"buffer": 0, "byteOffset": len(puffer), "byteLength": a.nbytes, "target": ziel})
        puffer.extend(a.tobytes())
        g["accessors"].append({"bufferView": len(g["bufferViews"]) - 1, "componentType": art, "count": len(a), "type": typ, **mehr})
        return len(g["accessors"]) - 1

    for name, netz in knoten.items():
        prim = []
        for mat, l in netz.teile.items():
            if mat not in mats:
                mats[mat] = len(g["materials"])
                g["materials"].append({"name": mat, "pbrMetallicRoughness": {"baseColorFactor": [0.5, 0.5, 0.5, 1], "metallicFactor": 0, "roughnessFactor": 0.7}})
            P, N, U, C, L, I = _packen(l)
            I = I.astype(np.uint16) if len(P) < 65535 else I
            prim.append({"attributes": {"POSITION": akz(P.astype("<f4"), "VEC3", 5126, 34962, min=P.min(0).tolist(), max=P.max(0).tolist()), "NORMAL": akz(N.astype("<f4"), "VEC3", 5126, 34962),
                                        "TEXCOORD_0": akz(U.astype("<f4"), "VEC2", 5126, 34962), "TEXCOORD_1": akz(L.astype("<f4"), "VEC2", 5126, 34962), "COLOR_0": akz(C, "VEC4", 5121, 34962, normalized=True)},
                         "indices": akz(I.reshape(-1, 1), "SCALAR", 5123 if I.dtype == np.uint16 else 5125, 34963), "material": mats[mat]})
        g["meshes"].append({"name": name, "primitives": prim})
        g["nodes"].append({"name": name, "mesh": len(g["meshes"]) - 1})
        g["scenes"][0]["nodes"].append(len(g["nodes"]) - 1)
        zeilen.append("%s %d" % (name, netz.dreiecke()))
    while len(puffer) % 4:
        puffer.append(0)
    g["buffers"][0]["byteLength"] = len(puffer)
    j = json.dumps(g, separators=(",", ":")).encode()
    j += b" " * (-len(j) % 4)
    with open(datei, "wb") as f:
        f.write(struct.pack("<III", 0x46546C67, 2, 28 + len(j) + len(puffer)) + struct.pack("<II", len(j), 0x4E4F534A) + j + struct.pack("<II", len(puffer), 0x004E4942) + bytes(puffer))
    print("%-24s %5.2f MB  Dreiecke: %s" % (datei.split("/")[-1], (28 + len(j) + len(puffer)) / 1e6, ", ".join(zeilen)))


def festkoerper(netz):
    """Eigenes Netz nur mit den Dreiecken der Kollision"""
    k = Netz()
    P = np.concatenate(netz.fest)
    m = len(P)
    k.teile["Kollision"] = [(P, np.tile([0.0, 1, 0], (m, 1)), np.zeros((m, 2)), np.ones((m, 4)), np.zeros((m, 2)))]
    return k
