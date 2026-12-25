"""Netzbau für Bauten der Stadtteile (Kopie aus tools/blender/loschwitz): schreibt GLB unmittelbar mit numpy, ohne Blender.

Achsen wie im Spiel: x Ost, y oben, z Süd, Meter. Vorderseiten gegen den Uhrzeigersinn. Jeder Eckpunkt trägt
  Stahl (shaders/bridge_steel.gdshader):   COLOR = (Verdeckung, Bauart/16, Blechbreite/2, 1), UV in Metern (längs, quer)
  Stein (shaders/landmark_stone.gdshader): COLOR = (Verdeckung, Fugen, Alter, Anstrahlung),   UV in Metern (längs, hoch)
"""
import json
import struct

import numpy as np

SCHWEISS, NIET, GUSS, GITTER, KNOTEN = 0, 1, 2, 3, 4


def v(*a):
    return np.array(a, float)


def eins(a):
    a = np.asarray(a, float)
    return a / max(np.linalg.norm(a), 1e-12)


def kasten_profil(b, h):
    return [(-b / 2, -h / 2), (b / 2, -h / 2), (b / 2, h / 2), (-b / 2, h / 2)]


def h_profil(b, h, tf=0.02, tw=0.014):
    """Doppel-T: Flansche der Breite b oben und unten im Abstand h"""
    x, y, w = b / 2, h / 2, tw / 2
    return [(-x, -y), (x, -y), (x, -y + tf), (w, -y + tf), (w, y - tf), (x, y - tf), (x, y), (-x, y), (-x, y - tf), (-w, y - tf), (-w, -y + tf), (-x, -y + tf)]


class Netz:
    def __init__(self):
        self.teile = {}

    def _rein(self, mat, P, N, U, C):
        self.teile.setdefault(mat, []).append((np.asarray(P, np.float32), np.asarray(N, np.float32), np.asarray(U, np.float32), np.asarray(C, np.float32)))

    def vieleck(self, mat, pts, farbe=(1, 0, 0.5, 1), uv=None, n=None, doppelt=False):
        """Ebenes konvexes Vieleck, Umlauf gegen den Uhrzeigersinn von außen gesehen"""
        p = np.asarray(pts, float)
        if n is None:
            n = np.zeros(3)
            for i in range(1, len(p) - 1):
                n = n + np.cross(p[i] - p[0], p[i + 1] - p[0])
            n = eins(n)
        if uv is None:
            uv = self.uv_wand(p, n)
        uv = np.asarray(uv, float)
        i = np.array(self.zerlegen(p, np.asarray(n, float) if np.ndim(n) == 1 else None)).ravel()
        N = np.repeat(np.asarray(n, float)[None], len(i), 0) if np.ndim(n) == 1 else np.asarray(n, float)[i]
        F = np.asarray(farbe, float)
        C = np.repeat(F[None], len(i), 0) if F.ndim == 1 else F[i]
        self._rein(mat, p[i], N, uv[i], C)
        if doppelt:
            j = i.reshape(-1, 3)[:, ::-1].ravel()
            self._rein(mat, p[j], -N, uv[j], C if F.ndim == 1 else F[j])

    @staticmethod
    def zerlegen(p, n):
        """Dreiecke eines ebenen Vielecks: Fächer, bei einspringenden Ecken Ohrenverfahren"""
        m = len(p)
        faecher = [(0, k, k + 1) for k in range(1, m - 1)]
        if m < 4 or n is None or all(np.cross(p[b] - p[a], p[c] - p[a]) @ n > -1e-9 for a, b, c in faecher):
            return faecher
        rest, aus = list(range(m)), []
        fl = lambda a, b, c: np.cross(p[b] - p[a], p[c] - p[a]) @ n          # noqa: E731
        while len(rest) > 3:
            for k in range(len(rest)):
                a, b, c = rest[k - 1], rest[k], rest[(k + 1) % len(rest)]
                if fl(a, b, c) > 1e-9 and not any(min(fl(a, b, q), fl(b, c, q), fl(c, a, q)) > -1e-9 for q in rest if q not in (a, b, c)):
                    aus.append((a, b, c))
                    rest.pop(k)
                    break
            else:
                break
        return aus + [(rest[0], rest[k], rest[k + 1]) for k in range(1, len(rest) - 1)]

    @staticmethod
    def uv_wand(p, n):
        """UV in Metern: Wände nach Länge und Höhe, waagerechte Flächen nach x und z"""
        if abs(n[1]) > 0.8:
            return np.c_[p[:, 0], p[:, 2]]
        t = eins(np.cross([0, 1, 0], n))
        hoch = np.cross(n, t)
        return np.c_[p @ t, p[:, 1] if abs(n[1]) < 0.3 else p @ hoch]

    def stab(self, mat, a, b, profil, hoch=(0, 1, 0), art=SCHWEISS, ao=1.0, enden=True, farbe=None):
        """Gerader Stab von a nach b mit geschlossenem Profil [(quer, hoch)]. Bei Doppel-T sind die Enden drei Rechtecke"""
        self.zug(mat, [a, b], profil, hoch, art, ao, enden, farbe)

    def zug(self, mat, punkte, profil, hoch=(0, 1, 0), art=SCHWEISS, ao=1.0, enden=True, farbe=None, quer=None):
        """Profil entlang eines Linienzugs, an den Knicken auf Gehrung. quer: fester Quervektor je Punkt (optional)"""
        P = np.asarray(punkte, float)
        d = np.diff(P, axis=0)
        L = np.linalg.norm(d, axis=1)
        d = d / L[:, None]
        t = np.vstack([d[:1], [eins(d[i] + d[i + 1]) for i in range(len(d) - 1)], d[-1:]]) if len(d) > 1 else np.vstack([d, d])
        s = np.r_[0, np.cumsum(L)]
        S, O = [], []
        for i in range(len(P)):
            q = eins(np.cross(t[i], hoch)) if quer is None else eins(quer[i])
            o = eins(np.cross(q, t[i]))
            S.append(q)
            O.append(o)
        S, O = np.array(S), np.array(O)
        prof = np.asarray(profil, float)
        m = len(prof)
        fl = 0.5 * sum(prof[i][0] * prof[(i + 1) % m][1] - prof[(i + 1) % m][0] * prof[i][1] for i in range(m))
        if fl < 0:
            prof = prof[::-1]
        R = P[:, None] + S[:, None] * prof[None, :, :1] + O[:, None] * prof[None, :, 1:]
        for k in range(m):
            j = (k + 1) % m
            e = prof[j] - prof[k]
            w = float(np.hypot(*e))
            c = farbe or (ao, art / 16.0, min(w / 2, 1.0), 1.0)
            for i in range(len(P) - 1):
                q = [R[i, k], R[i + 1, k], R[i + 1, j], R[i, j]]
                nn = eins(np.cross(q[1] - q[0], q[3] - q[0]))
                self.vieleck(mat, q, c, [(s[i], 0), (s[i + 1], 0), (s[i + 1], w), (s[i], w)], nn)
        if enden:
            for i, vz in ((0, -1), (len(P) - 1, 1)):
                stuecke = [list(range(m))]
                if m == 12:
                    stuecke = [[0, 1, 2, 11], [10, 3, 4, 9], [8, 5, 6, 7]]
                    if fl < 0:
                        stuecke = [[11 - x for x in reversed(r)] for r in stuecke]
                for r in stuecke:
                    q = R[i][r]
                    q = q if vz < 0 else q[::-1]
                    nn = eins(np.cross(q[1] - q[0], q[2] - q[1]))
                    if nn @ t[i] * vz < 0:
                        q, nn = q[::-1], -nn
                    self.vieleck(mat, q, farbe or (ao, art / 16.0, 0.5, 1.0), None, nn)

    def platte(self, mat, umriss, o, ux, uy, dicke, art=KNOTEN, ao=1.0, farbe=None, rand=True, rueck=True):
        """Blech mit konvexem Umriss [(x, y)] in der Ebene o + x*ux + y*uy, Dicke hälftig zu beiden Seiten"""
        p = np.asarray(umriss, float)
        fl = 0.5 * sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p)))
        if fl < 0:
            p = p[::-1]
        ux, uy, o = np.asarray(ux, float), np.asarray(uy, float), np.asarray(o, float)
        n = eins(np.cross(ux, uy))
        q = o + p[:, :1] * ux + p[:, 1:] * uy
        u = p - p.min(0)
        c = farbe or (ao, art / 16.0, min(float(u[:, 1].max()) / 2, 1.0), 1.0)
        self.vieleck(mat, q + n * dicke / 2, c, u, n)
        if rueck:
            self.vieleck(mat, (q - n * dicke / 2)[::-1], c, u[::-1], -n)
        if rand:
            for i in range(len(p)):
                j = (i + 1) % len(p)
                a, b = q[i], q[j]
                e = [a - n * dicke / 2, b - n * dicke / 2, b + n * dicke / 2, a + n * dicke / 2]
                l = float(np.linalg.norm(b - a))
                self.vieleck(mat, e, farbe or (ao, SCHWEISS / 16.0, dicke / 2, 1.0), [(0, 0), (l, 0), (l, dicke), (0, dicke)])

    def quader(self, mat, mitte, gr, ux=(1, 0, 0), uy=(0, 1, 0), farbe=(1, 0, 0.5, 1), ohne=()):
        """Quader: gr = Maße längs ux, uy und ux x uy. ohne: weggelassene Seiten aus '+x -x +y -y +z -z'"""
        ux, uy = eins(ux), eins(uy)
        uz = np.cross(ux, uy)
        m, (a, b, c) = np.asarray(mitte, float), np.asarray(gr, float) / 2
        for nm, n, r, h, x, y, w in (("+x", ux, uy, uz, b, c, a), ("-x", -ux, uz, uy, c, b, a), ("+y", uy, uz, ux, c, a, b), ("-y", -uy, ux, uz, a, c, b), ("+z", uz, ux, uy, a, b, c), ("-z", -uz, uy, ux, b, a, c)):
            if nm in ohne:
                continue
            k = m + n * w
            self.vieleck(mat, [k - r * x - h * y, k + r * x - h * y, k + r * x + h * y, k - r * x + h * y], farbe, None, n)

    def rohr(self, mat, punkte, r, n=8, art=GITTER, ao=1.0, enden=True, farbe=None):
        """Rundstab mit weichen Normalen entlang eines Linienzugs"""
        P = np.asarray(punkte, float)
        d = np.diff(P, axis=0)
        L = np.linalg.norm(d, axis=1)
        d = d / np.maximum(L, 1e-9)[:, None]
        t = np.vstack([d[:1], [eins(d[i] + d[i + 1]) for i in range(len(d) - 1)], d[-1:]]) if len(d) > 1 else np.vstack([d, d])
        s = np.r_[0, np.cumsum(L)]
        h = v(0, 1, 0) if abs(t[0][1]) < 0.9 else v(1, 0, 0)
        R, M = [], []
        for i in range(len(P)):
            q = eins(np.cross(t[i], h))
            o = np.cross(q, t[i])
            h = o
            a = np.arange(n) * 2 * np.pi / n
            nn = np.cos(a)[:, None] * q + np.sin(a)[:, None] * o
            R.append(P[i] + nn * r)
            M.append(nn)
        um = 2 * np.pi * r
        c = farbe or (ao, art / 16.0, min(um / 2, 1.0), 1.0)
        for i in range(len(P) - 1):
            for k in range(n):
                j = (k + 1) % n
                self.vieleck(mat, [R[i][k], R[i + 1][k], R[i + 1][j], R[i][j]], c, [(s[i], um * k / n), (s[i + 1], um * k / n), (s[i + 1], um * (k + 1) / n), (s[i], um * (k + 1) / n)],
                             np.array([M[i][k], M[i + 1][k], M[i + 1][j], M[i][j]]))
        if enden:
            self.vieleck(mat, R[0], c, None, -t[0])
            self.vieleck(mat, R[-1][::-1], c, None, t[-1])

    def dreiecke(self):
        return sum(len(p[0]) for l in self.teile.values() for p in l) // 3

    def fuege(self, anderes, dreh=None, versatz=(0, 0, 0)):
        """Übernimmt ein anderes Netz, wahlweise gedreht (3x3) und verschoben"""
        for mat, l in anderes.teile.items():
            for P, N, U, C in l:
                if dreh is not None:
                    P, N = P @ dreh.T, N @ dreh.T
                self._rein(mat, P + np.asarray(versatz, np.float32), N, U, C)


def _packen(teile):
    """Eckpunkte zusammenfassen: gleiche Lage, Normale, UV und Farbe werden ein Eckpunkt"""
    P, N, U, C = (np.concatenate([t[k] for t in teile]) for k in range(4))
    a, b, c = P[0::3], P[1::3], P[2::3]
    gut = np.repeat(np.linalg.norm(np.cross(b - a, c - a), axis=1) > 1e-9, 3)
    P, N, U, C = P[gut], N[gut], U[gut], C[gut]
    C = np.clip(np.round(C * 255), 0, 255).astype(np.uint8)
    k = np.hstack([np.round(P * 4000).astype(np.int32), np.round(N * 500).astype(np.int32), np.round(U * 1000).astype(np.int32), C.astype(np.int32)])
    _, ers, inv = np.unique(k, axis=0, return_index=True, return_inverse=True)
    return P[ers], N[ers], U[ers], C[ers], inv.ravel().astype(np.uint32)


def _normalen(N):
    """Normalen als vorzeichenbehaftete Bytes mit Füllbyte: 4 statt 12 Byte je Eckpunkt, Fehler höchstens 0,4 Grad"""
    a = np.zeros((len(N), 4), np.int8)
    a[:, :3] = np.clip(np.round(N * 127), -127, 127)
    return a


def schreibe(datei, knoten, extras=None):
    """knoten: {Name: Netz}, {Name: (None, Ort, Winkel)} oder {Name: (Netz, Verschiebung)}. Ein Netzknoten je Eintrag, eine Fläche je Werkstoff"""
    g = {"asset": {"version": "2.0", "generator": "map44"}, "scene": 0, "scenes": [{"nodes": []}], "nodes": [], "meshes": [], "materials": [], "accessors": [], "bufferViews": [], "buffers": [{}],
         "extensionsUsed": ["KHR_mesh_quantization"]}
    puffer = bytearray()
    mats = {}

    def sicht(a, ziel, schritt=0):
        while len(puffer) % 4:
            puffer.append(0)
        g["bufferViews"].append({"buffer": 0, "byteOffset": len(puffer), "byteLength": a.nbytes, "target": ziel, **({"byteStride": schritt} if schritt else {})})
        puffer.extend(a.tobytes())
        return len(g["bufferViews"]) - 1

    def akz(a, typ, art, ziel, schritt=0, **mehr):
        g["accessors"].append({"bufferView": sicht(a, ziel, schritt), "componentType": art, "count": len(a), "type": typ, **mehr})
        return len(g["accessors"]) - 1

    for name, w in knoten.items():
        if isinstance(w, tuple) and w[0] is None:          # leerer Knoten: (None, Ort, Drehung um die Senkrechte)
            g["nodes"].append({"name": name, "translation": [float(x) for x in w[1]], "rotation": [0.0, float(np.sin(w[2] / 2)), 0.0, float(np.cos(w[2] / 2))]})
            g["scenes"][0]["nodes"].append(len(g["nodes"]) - 1)
            continue
        netz, ort = w if isinstance(w, tuple) else (w, None)
        prim = []
        for mat, l in netz.teile.items():
            if mat not in mats:
                mats[mat] = len(g["materials"])
                m = {"name": mat, "pbrMetallicRoughness": {"baseColorFactor": [0.5, 0.5, 0.5, 1], "metallicFactor": 0, "roughnessFactor": 0.7}}
                if mat.startswith("Glas"):
                    m["alphaMode"] = "BLEND"
                g["materials"].append(m)
            P, N, U, C, I = _packen(l)
            if not len(P):
                continue
            I = I.astype(np.uint16) if len(P) < 65535 else I
            prim.append({"attributes": {"POSITION": akz(P.astype("<f4"), "VEC3", 5126, 34962, min=P.min(0).tolist(), max=P.max(0).tolist()),
                                        "NORMAL": akz(_normalen(N), "VEC3", 5120, 34962, 4, normalized=True), "TEXCOORD_0": akz(U.astype("<f4"), "VEC2", 5126, 34962),
                                        "COLOR_0": akz(C, "VEC4", 5121, 34962, normalized=True)},
                         "indices": akz(I.reshape(-1, 1), "SCALAR", 5123 if I.dtype == np.uint16 else 5125, 34963), "material": mats[mat]})
        g["meshes"].append({"name": name, "primitives": prim})
        k = {"name": name, "mesh": len(g["meshes"]) - 1}
        if ort is not None:
            k["translation"] = [float(x) for x in ort]
        g["nodes"].append(k)
        g["scenes"][0]["nodes"].append(len(g["nodes"]) - 1)
    while len(puffer) % 4:
        puffer.append(0)
    g["buffers"][0]["byteLength"] = len(puffer)
    if extras:
        g["asset"]["extras"] = extras
    j = json.dumps(g, separators=(",", ":")).encode()
    j += b" " * (-len(j) % 4)
    with open(datei, "wb") as f:
        f.write(struct.pack("<III", 0x46546C67, 2, 28 + len(j) + len(puffer)) + struct.pack("<II", len(j), 0x4E4F534A) + j + struct.pack("<II", len(puffer), 0x004E4942) + bytes(puffer))
    print("%-34s %6.2f MB  %s" % (datei.split("/")[-1], (28 + len(j) + len(puffer)) / 1e6, "  ".join("%s %d" % (n, (w[0] if isinstance(w, tuple) else w).dreiecke()) for n, w in knoten.items() if not (isinstance(w, tuple) and w[0] is None))))
