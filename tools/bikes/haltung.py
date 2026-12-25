"""Radfahrende: Maße der Räder und Sitzhaltung der Figuren (reines Python 3, ohne Blender und ohne Fremdpakete).

Sattel und Lenker richten sich nach der Figur: Die Sattelhöhe folgt aus der Beinlänge am tiefsten Pedal, die Griffe aus der
Neigung des Oberkörpers und der Armlänge. Danach rechnet pose() für jede Kurbelstellung Beine und Arme so, dass der Fußballen
auf der Pedalachse und die Handfläche auf dem Griff liegt. Dieselben Maße nutzen tools/blender/rad_build.py (Rad) und
tools/bikes/bau.py (Figur, Bewegungen, Zusammenbau).

Koordinaten wie im Spiel: x rechts, y oben, z hinten; Ursprung am Boden mittig zwischen den Radachsen.
"""
from __future__ import annotations

import json
import math
import os
import struct

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PEDS = os.path.join(ROOT, "godot/assets/models/peds")
BIKES = os.path.join(ROOT, "godot/assets/models/bikes")


# ---------------------------------------------------------------------------------------------- Rechnen
def sub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def add(a, b): return (a[0] + b[0], a[1] + b[1], a[2] + b[2])
def mul(a, s): return (a[0] * s, a[1] * s, a[2] * s)
def dot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
def cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def norm(a): return math.sqrt(dot(a, a))
def unit(a): return mul(a, 1.0 / max(norm(a), 1e-12))
def ortho(a, u): return unit(sub(a, mul(u, dot(a, u))))
def mm(A, B): return tuple(tuple(sum(A[r][k] * B[k][c] for k in range(3)) for c in range(3)) for r in range(3))
def mv(A, v): return (dot(A[0], v), dot(A[1], v), dot(A[2], v))
def mt(A): return tuple(zip(*A))


EINS = ((1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0))


def rx(deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return ((1.0, 0.0, 0.0), (0.0, c, -s), (0.0, s, c))


def ry(deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return ((c, 0.0, s), (0.0, 1.0, 0.0), (-s, 0.0, c))


def rz(deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return ((c, -s, 0.0), (s, c, 0.0), (0.0, 0.0, 1.0))


def quat(M):
    """Drehmatrix -> (x, y, z, w)"""
    t = M[0][0] + M[1][1] + M[2][2]
    if t > 0:
        s = math.sqrt(t + 1.0) * 2
        q = ((M[2][1] - M[1][2]) / s, (M[0][2] - M[2][0]) / s, (M[1][0] - M[0][1]) / s, 0.25 * s)
    else:
        i = max(range(3), key=lambda k: M[k][k])
        j, k = (i + 1) % 3, (i + 2) % 3
        s = math.sqrt(max(1.0 + M[i][i] - M[j][j] - M[k][k], 1e-12)) * 2
        q = [0.0] * 4
        q[i], q[j], q[k], q[3] = 0.25 * s, (M[j][i] + M[i][j]) / s, (M[k][i] + M[i][k]) / s, (M[k][j] - M[j][k]) / s
    l = math.sqrt(sum(x * x for x in q))
    return tuple(x / l for x in q)


def basis(u, p):
    """Rechtsdrehendes Achsenkreuz aus Richtung u und Hinweis p, Spalten = Achsen"""
    q = ortho(p, u)
    return mt((u, q, cross(u, q)))


def gelenk(a, b, l1, l2, pole):
    """Knie bzw. Ellbogen zwischen a und b -> (Gelenkpunkt, Fehlbetrag der Reichweite)"""
    v = sub(b, a)
    d = norm(v)
    e = min(d, 0.9995 * (l1 + l2))
    u = unit(v)
    x = (l1 * l1 - l2 * l2 + e * e) / (2 * e)
    return add(add(a, mul(u, x)), mul(ortho(pole, u), math.sqrt(max(l1 * l1 - x * x, 0.0)))), d - e


def loese(f, a, b, n=48):
    """Nullstelle von f zwischen a und b (Halbierung), f(a) und f(b) mit verschiedenem Vorzeichen"""
    fa = f(a)
    assert fa * f(b) <= 0, "kein Vorzeichenwechsel: %.3f %.3f" % (fa, f(b))
    for _ in range(n):
        m = 0.5 * (a + b)
        if f(m) * fa > 0:
            a = m
        else:
            b = m
    return 0.5 * (a + b)


# ---------------------------------------------------------------------------------------------- Dateien
class Glb:
    """GLB lesen: j = JSON-Teil, b = Binärteil"""
    COMP = {5126: ("f", 4), 5123: ("H", 2), 5121: ("B", 1), 5125: ("I", 4), 5122: ("h", 2)}
    NUM = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}

    def __init__(self, path):
        b = open(path, "rb").read()
        n = struct.unpack_from("<I", b, 12)[0]
        self.j = json.loads(b[20:20 + n])
        self.b = b[28 + n:]

    def raw(self, i):
        a = self.j["accessors"][i]
        v = self.j["bufferViews"][a["bufferView"]]
        k, s = self.COMP[a["componentType"]][1], self.NUM[a["type"]]
        o, step = v.get("byteOffset", 0) + a.get("byteOffset", 0), v.get("byteStride", 0)
        if step and step != k * s:
            return b"".join(self.b[o + step * q:o + step * q + k * s] for q in range(a["count"]))
        return self.b[o:o + k * s * a["count"]]

    def rows(self, i):
        """Werte als Liste von Tupeln, normierte Ganzzahlen als 0..1"""
        a = self.j["accessors"][i]
        c, s = self.COMP[a["componentType"]][0], self.NUM[a["type"]]
        v = struct.unpack("<%d%s" % (a["count"] * s, c), self.raw(i))
        if a.get("normalized"):
            m = {"B": 255.0, "H": 65535.0}[c]
            v = [x / m for x in v]
        return [tuple(v[k:k + s]) for k in range(0, len(v), s)]


class Figur:
    """Figur aus der Fußgängerreihe: Gelenke in Ruhe, Knochenlagen, Netze"""

    def __init__(self, name):
        self.name = name
        self.g = g = Glb(os.path.join(os.environ.get("PEDS_DIR", PEDS), "ped_%s.glb" % name))
        j = g.j
        sk = j["skins"][0]
        self.joints = sk["joints"]
        self.names = [j["nodes"][i]["name"] for i in self.joints]
        self.ib = g.rows(sk["inverseBindMatrices"])
        self.J, self.R = {}, {}
        for n, m in zip(self.names, self.ib):
            inv = ((m[0], m[4], m[8]), (m[1], m[5], m[9]), (m[2], m[6], m[10]))      # Welt -> Knochen
            self.R[n] = mt(inv)
            self.J[n] = mul(mv(mt(inv), (m[12], m[13], m[14])), -1.0)
        up = {c: i for i, n in enumerate(j["nodes"]) for c in n.get("children", [])}
        self.parent = {j["nodes"][i]["name"]: (j["nodes"][up[i]]["name"] if up.get(i) in self.joints else None) for i in self.joints}
        self.order = sorted(self.names, key=self._depth)
        self._mass()

    def _depth(self, n):
        k = 0
        while self.parent[n]:
            n, k = self.parent[n], k + 1
        return k

    def schaedel(self):
        """Ellipsoid um den Schädel samt angedrücktem Haar, relativ zum Kopfgelenk -> (Mitte, Halbachsen). Darauf sitzt der Helm"""
        J = self.J["Head"]
        P = [(int(v[3][0] + 0.5), sub(v[0], J)) for m, V, _ in self.mesh() if m == "Ped" for v in V if v[4].get("Head", 0) > 0.5]
        eye = max(p[1] for t, p in P if t == 6)
        Q = [p for t, p in P if t in (0, 1) and p[1] > eye + 0.018]
        z0, z1, top = min(p[2] for p in Q), max(p[2] for p in Q), max(p[1] for p in Q)
        x = max(p[0] for p in Q)
        c = (0.0, eye + 0.012, 0.5 * (z0 + z1))
        return c, (x + 0.013, top - c[1] + 0.012, 0.5 * (z1 - z0) + 0.013)

    def haut(self, o, d):
        """Äußerster Schnitt des Strahls o + s d (relativ zum Kopfgelenk) mit der Gesichtshaut, None ohne Treffer"""
        if not hasattr(self, "_haut"):
            J = self.J["Head"]
            self._haut = []
            for m, V, I in self.mesh():
                if m == "Ped":
                    for k in range(0, len(I), 3):
                        q = [V[i] for i in I[k:k + 3]]
                        if all(v[4].get("Head", 0) > 0.3 for v in q):
                            self._haut.append(tuple(sub(v[0], J) for v in q))
        best = None
        for a, b, c in self._haut:
            e1, e2 = sub(b, a), sub(c, a)
            h = cross(d, e2)
            k = dot(e1, h)
            if abs(k) < 1e-12:
                continue
            s = sub(o, a)
            u = dot(s, h) / k
            q = cross(s, e1)
            v = dot(d, q) / k
            if u < 0 or v < 0 or u + v > 1:
                continue
            t = dot(e2, q) / k
            if t > 0 and (best is None or t > best):
                best = t
        return best

    def mesh(self, k=0):
        """Ecken der Stufe k -> [(Ort, Normale, UV, UV2, {Knochen: Gewicht})] und Indizes je Werkstoff"""
        g, out = self.g, []
        for p in g.j["meshes"][k]["primitives"]:
            a = p["attributes"]
            P, N, U, U2, JO, W = (g.rows(a[q]) for q in ("POSITION", "NORMAL", "TEXCOORD_0", "TEXCOORD_1", "JOINTS_0", "WEIGHTS_0"))
            V = []
            for i in range(len(P)):
                w = {}
                for b, x in zip(JO[i], W[i]):
                    if x > 0:
                        w[self.names[b]] = w.get(self.names[b], 0.0) + x
                V.append((P[i], N[i], U[i], U2[i], w))
            out.append((g.j["materials"][p["material"]]["name"], V, [r[0] for r in g.rows(p["indices"])]))
        return out

    def _mass(self):
        """Fußballen, Handfläche und Fingerrichtung aus dem Netz"""
        J = self.J
        V = [v for _m, vs, _i in self.mesh() for v in vs]
        self.leg = (norm(sub(J["LowerLeg_R"], J["UpperLeg_R"])), norm(sub(J["Foot_R"], J["LowerLeg_R"])))
        self.arm = (norm(sub(J["LowerArm_R"], J["UpperArm_R"])), norm(sub(J["Hand_R"], J["LowerArm_R"])))
        self.ball, self.hand = {}, {}
        for sd in "LR":
            F = [v[0] for v in V if v[4].get("Foot_" + sd, 0) > 0.6]
            z0, z1, y0 = min(p[2] for p in F), max(p[2] for p in F), min(p[1] for p in F)
            zb = z1 + 0.70 * (z0 - z1)                             # Ballen bei 70 % der Schuhlänge ab der Ferse
            B = [p[0] for p in F if abs(p[2] - zb) < 0.025]
            a = J["Foot_" + sd]
            self.ball[sd] = (0.5 * (min(B) + max(B)) - a[0], y0 - a[1], zb - a[2])
            H = [v[0] for v in V if v[4].get("Hand_" + sd, 0) > 0.6]
            w = J["Hand_" + sd]
            H.sort(key=lambda p: -norm(sub(p, w)))
            tip = [sum(p[c] for p in H[:max(len(H) // 6, 1)]) / max(len(H) // 6, 1) for c in range(3)]
            f = unit(sub(tip, w))                                  # Fingerrichtung in Ruhe, nach unten
            n = ortho((1.0 if sd == "L" else -1.0, 0.0, 0.0), f)   # Handfläche zeigt zum Körper
            t = cross(n, f) if dot(cross(n, f), (0, 0, -1.0)) > 0 else cross(f, n)      # Daumenseite, nach vorn
            self.hand[sd] = dict(f=f, n=n, t=t, len=norm(sub(H[0], w)))


# ---------------------------------------------------------------------------------------------- Räder
GRIFF_T, GRIFF_N = 0.078, 0.030      # Griffmitte in der Hand: Abstand vom Handgelenk zu den Fingern hin und zur Handfläche hin
GRIFF_R = 0.0165                     # Halbmesser des Griffs
PEDAL_X, PEDAL_H = 0.122, 0.0125     # Pedalmitte ab Fahrzeugmitte, halbe Dicke
SITZ = 0.098                         # Hüftgelenk über der Satteldecke

GRUND = dict(wb=1.133, r=0.353, ks=0.455, bb_drop=0.070, steuer=70.0, sitz=73.0, rake=0.052, kurbel=0.170, tw=0.040, zaehne=44, ritzel=20,
             korb=False, taschen=False, schutz=True, schaltung=True, helm=True, kopf=(0.402, 0.552))
# neig = Vorneigung des Brustkorbs, ellbogen = Beugung, griff_h = Griffe über dem Sattel, pfeil = Rückschwung der Griffe (Grad),
# stuetze = sichtbare Sattelstütze samt Sattel, vorbau = Lage des Vorbaus auf der Lenkachse (None: auf Höhe der Lenkerklemme)
RAEDER = {
    "rad_stadt": dict(figur="frau1", rahmen="tief", lenker="schwung", neig=9.0, ellbogen=34.0, griff_x=0.285, griff_h=0.115, pfeil=38.0, stuetze=0.170, vorbau=None, korb=True,
                      schaltung=False, helm=False, ritzel=18, lack="#2f5a4a"),
    "rad_touren": dict(figur="mann1", rahmen="diamant", lenker="flach", neig=39.0, ellbogen=15.0, griff_x=0.300, griff_h=0.020, pfeil=8.0, stuetze=0.195, vorbau=0.632, kopf=(0.402, 0.587),
                       taschen=True, lack="#1d2d44"),
    "rad_trapez": dict(figur="frau1", rahmen="trapez", lenker="flach", neig=36.0, ellbogen=16.0, griff_x=0.290, griff_h=0.050, pfeil=12.0, stuetze=0.185, vorbau=0.600, lack="#7d8a94"),
}


class Rad:
    """Maße eines Rads und die dazu passende Haltung der Figur"""

    def __init__(self, name):
        self.name = name
        self.__dict__.update(GRUND)
        self.__dict__.update(RAEDER[name])
        self.f = Figur(self.figur)
        c, s = math.cos(math.radians(self.steuer)), math.sin(math.radians(self.steuer))
        self.hinten = (0.0, self.r, self.wb / 2)
        self.vorn = (0.0, self.r, -self.wb / 2)
        h = math.sqrt(self.ks ** 2 - self.bb_drop ** 2)
        self.tret = (0.0, self.r - self.bb_drop, self.wb / 2 - h)
        self.achse = (0.0, s, c)                                 # Lenkachse, nach oben und hinten
        self.lenk0 = add(self.vorn, mul((0.0, c, -s), -self.rake))      # Fußpunkt auf der Lenkachse in Höhe der Vorderachse
        c, s = math.cos(math.radians(self.sitz)), math.sin(math.radians(self.sitz))
        self.sitzrohr = (0.0, s, c)
        self._sattel()
        self._griffe()

    # ---- Beine -------------------------------------------------------------------------------------
    def pedal(self, sd, psi):
        """Pedalachse; psi = Winkel der rechten Kurbel ab oben, nach vorn wachsend (Grad)"""
        a = math.radians(psi if sd == "R" else psi + 180.0)
        x = PEDAL_X if sd == "R" else -PEDAL_X
        return (x, self.tret[1] + self.kurbel * math.cos(a), self.tret[2] - self.kurbel * math.sin(a))

    @staticmethod
    def neigung(psi, sd="R"):
        """Neigung des Fußes, Spitze nach unten (Grad): vorn fast eben, hinten beim Hochziehen steiler"""
        return 14.0 - 9.0 * math.sin(math.radians(psi if sd == "R" else psi + 180.0))

    def fuss(self, sd, p, pitch):
        """Fußgelenk, wenn der Ballen auf dem Pedal p steht -> (Ort, Drehung)"""
        D = mm(ry(-4.0 if sd == "R" else 4.0), rx(-pitch))
        b = self.f.ball[sd]
        return sub(p, mv(D, (b[0], b[1] - PEDAL_H, b[2]))), D

    def hueften(self, H, D=EINS):
        """Hüftgelenke zur Mitte H zwischen ihnen"""
        a, b = self.f.J["UpperLeg_L"], self.f.J["UpperLeg_R"]
        m = mul(add(a, b), 0.5)
        return {"L": add(H, mv(D, sub(a, m))), "R": add(H, mv(D, sub(b, m)))}

    def _sattel(self):
        l = sum(self.f.leg)

        def reach(s):
            H = add(self._sitzpunkt(s), (0.0, SITZ, 0.0))
            h = self.hueften(H)["R"]
            return max(norm(sub(self.fuss("R", self.pedal("R", q), self.neigung(q))[0], h)) for q in range(130, 231, 10)) - 0.972 * l

        self.sattel_s = loese(reach, 0.45, 0.95)
        self.sattel = self._sitzpunkt(self.sattel_s)             # Mitte der Satteldecke, dort sitzen die Sitzhöcker

    def _sitzpunkt(self, s):
        return add(self.tret, mul(self.sitzrohr, s))

    # ---- Oberkörper und Arme -----------------------------------------------------------------------
    def rumpf(self, H, neig, roll=0.0, dreh=0.0, kopf=0.0, blick=0.0):
        """Drehungen und Orte der Knochen von der Hüfte bis zum Kopf; neig = Vorneigung des Brustkorbs"""
        J = self.f.J
        D = {}
        for n, k in (("Hips", 0.50), ("Spine1", 0.70), ("Spine2", 0.87), ("Chest", 1.0), ("Neck", 0.62), ("Head", 0.16)):
            w = {"Hips": 1.0, "Spine1": 0.5, "Spine2": 0.0, "Chest": -0.45, "Neck": -0.2, "Head": 0.0}[n]
            D[n] = mm(ry(dreh * w + blick * {"Neck": 0.4, "Head": 1.0}.get(n, 0.0)), mm(rz(roll * w), rx(-(neig * k + (4.0 + kopf if n == "Head" else 0.0)))))
        for sd, g in (("L", 1.0), ("R", -1.0)):
            D["Shoulder_" + sd] = mm(D["Chest"], ry(-7.0 * g))    # Schultern etwas nach vorn, die Arme greifen zum Lenker
        P = {"Hips": sub(H, mv(D["Hips"], sub(mul(add(J["UpperLeg_L"], J["UpperLeg_R"]), 0.5), J["Hips"])))}
        for n in self.f.order:
            q = self.f.parent[n]
            if q in D and n != "Hips":
                P[n] = add(P[q], mv(D[q], sub(J[n], J[q])))
        return D, P

    def griffachse(self, sd):
        """Griffachse, zur Mitte hin: Die Griffe sind nach hinten gepfeilt"""
        a = math.radians(self.pfeil)
        g = 1.0 if sd == "L" else -1.0
        return unit((g * math.cos(a), 0.10 if self.lenker == "schwung" else 0.0, -math.sin(a)))

    def hand(self, sd, schulter, griff, achse):
        """Handgelenk und Drehung der Hand: Der Griff liegt quer in der Handfläche, die Finger folgen dem Unterarm"""
        h = self.f.hand[sd]
        w = add(griff, (0.0, 0.03, 0.06))
        l1, l2 = self.f.arm
        g = 1.0 if sd == "L" else -1.0
        pole = (-0.62 * g, -0.85, 0.30)
        for _ in range(8):
            e, _over = gelenk(schulter, w, l1, l2, pole)
            f = ortho(sub(w, e), achse)
            up = cross(achse, f) if cross(achse, f)[1] > 0 else cross(f, achse)
            f = unit(add(mul(f, 0.92), mul(up, -0.16)))           # Finger etwas tiefer als der Unterarm
            f = ortho(f, achse)
            n = cross(achse, f) if cross(achse, f)[1] < 0 else cross(f, achse)       # Handfläche nach unten
            D = mm(mt((achse, f, n)), (h["t"], h["f"], h["n"]))
            w = sub(griff, mv(D, add(mul(h["f"], GRIFF_T), mul(h["n"], GRIFF_N))))
        return w, D, pole

    def _griffe(self):
        """Griffmitte: Höhe über dem Sattel und Breite sind vorgegeben, die Lage nach vorn folgt aus Arm und Neigung"""
        H = add(self.sattel, (0.0, SITZ, 0.0))
        D, P = self.rumpf(H, self.neig)
        a = math.radians(self.ellbogen)
        l1, l2 = self.f.arm
        soll = math.sqrt(l1 * l1 + l2 * l2 + 2 * l1 * l2 * math.cos(a))
        y = self.sattel[1] + self.griff_h

        def f(z):
            q = (self.griff_x, y, z)
            w, _, _ = self.hand("R", P["UpperArm_R"], q, self.griffachse("R"))
            return norm(sub(w, P["UpperArm_R"])) - soll

        z = loese(f, P["UpperArm_R"][2] - 0.03, P["UpperArm_R"][2] - 0.75)
        self.griff = (self.griff_x, y, z)
        # Mitte der Lenkerklemme: am flachen Lenker in der Flucht der Griffe, am geschwungenen kurz vor der Lenkachse
        t = lambda h: (h - self.lenk0[1]) / self.achse[1]
        if self.lenker == "flach":
            self.klemme = (0.0, y - 0.012, z - math.tan(math.radians(self.pfeil)) * self.griff_x)
        else:
            h = y - 0.030
            self.klemme = (0.0, h, add(self.lenk0, mul(self.achse, t(h)))[2] - 0.055)
        if self.vorbau is None:
            self.vorbau = t(self.klemme[1])
        self.schaft = add(self.lenk0, mul(self.achse, self.vorbau))
        self.development = 2 * math.pi * self.r * self.zaehne / self.ritzel       # Weg je Kurbelumdrehung

    # ---- ganze Haltung -----------------------------------------------------------------------------
    def pose(self, psi=90.0, wiege=0.0, stand=False, atem=0.0, kopf=0.0, blick=0.0):
        """Weltlage aller Knochen: {Name: (Drehung gegenüber Ruhe, Ort)}, dazu Fehlbeträge der Reichweite.
        wiege = -1..1 Seitenwiegen beim Treten; atem = -1..1; kopf, blick = Kopf senken bzw. nach links drehen (Grad); stand = steht am Halt mit dem linken Fuß auf dem Boden vor dem Sattel"""
        J, leg = self.f.J, self.f.leg
        H = add(self.sattel, (0.004 * wiege, SITZ, 0.0))
        neig = self.neig + 0.6 * atem
        if stand:
            H = (-0.035, J["UpperLeg_L"][1] - 0.022, self.stand_z())
            neig = 0.55 * self.neig + 0.6 * atem
        D, P = self.rumpf(H, neig, 1.6 * wiege - (2.0 if stand else 0.0), 2.0 * wiege, kopf, blick)
        hip = {sd: P["UpperLeg_" + sd] for sd in "LR"} if "UpperLeg_L" in P else self.hueften(H, D["Hips"])
        over = {}
        for sd in "LR":
            g = 1.0 if sd == "R" else -1.0
            if stand and sd == "L":
                a = (J["Foot_L"][0] - 0.055, J["Foot_L"][1], H[2] - 0.03)
                F = ry(9.0)
            else:
                a, F = self.fuss(sd, self.pedal(sd, psi), self.neigung(psi, sd) if not stand else 6.0)
            pole = (0.10 * g, 0.10, -1.0)
            k, over["Bein_" + sd] = gelenk(hip[sd], a, leg[0], leg[1], pole)
            p0 = (0.0, 0.0, -1.0)
            for n, x, y, r0, r1 in (("UpperLeg_", hip[sd], k, J["UpperLeg_" + sd], J["LowerLeg_" + sd]), ("LowerLeg_", k, a, J["LowerLeg_" + sd], J["Foot_" + sd])):
                D[n + sd] = mm(basis(unit(sub(y, x)), pole), mt(basis(unit(sub(r1, r0)), p0)))
                P[n + sd] = x
            D["Foot_" + sd], P["Foot_" + sd] = F, a
            # Arm
            q = (g * self.griff[0], self.griff[1], self.griff[2])
            s = P["UpperArm_" + sd]
            w, hd, pole = self.hand(sd, s, q, self.griffachse(sd))
            e, over["Arm_" + sd] = gelenk(s, w, self.f.arm[0], self.f.arm[1], pole)
            p0 = (0.0, 0.0, 1.0)                                  # in Ruhe zeigt der Ellbogen nach hinten
            for n, x, y, r0, r1 in (("UpperArm_", s, e, J["UpperArm_" + sd], J["LowerArm_" + sd]), ("LowerArm_", e, w, J["LowerArm_" + sd], J["Hand_" + sd])):
                D[n + sd] = mm(basis(unit(sub(y, x)), pole), mt(basis(unit(sub(r1, r0)), p0)))
                P[n + sd] = x
            # Der Unterarm dreht sich zur Hälfte mit der Hand, sonst reißt der Ärmel am Handgelenk
            D["Hand_" + sd], P["Hand_" + sd] = hd, w
        return {n: (D[n], P[n]) for n in self.f.names}, over

    def stand_z(self):
        """Hüfte im Stand: vor der Sattelspitze"""
        return self.sattel[2] - 0.225

    def lokal(self, welt):
        """Weltlagen -> Drehung je Knochen relativ zum Elternknochen (Quaternion) und Verschiebung der Hüfte"""
        out = {}
        for n in self.f.names:
            D, p = welt[n]
            W = mm(D, self.f.R[n])
            q = self.f.parent[n]
            if q:
                W = mm(mt(mm(welt[q][0], self.f.R[q])), W)
            out[n] = quat(W)
        return out, welt["Hips"][1]


def kante(az, zopf=False):
    """Unterkante des Helms: Höhenwinkel (Grad) über der Schädelmitte beim Seitenwinkel az (0 vorn, 90 am Ohr, 180 hinten)"""
    P = [(0, 20), (25, 19), (62, 13), (88, 4), (105, 0), (135, 6 if zopf else -9), (180, 24 if zopf else -14)]
    az = min(max(az, 0.0), 180.0)
    for (a, x), (b, y) in zip(P, P[1:]):
        if az <= b:
            return x + (y - x) * (az - a) / (b - a)
    return P[-1][1]


def unter_helm(f, V, zopf=False):
    """Haar unter dem Helm andrücken: Was über seiner Kante aus dem Schädelellipsoid ragt, wird darauf zurückgeholt"""
    c, a = f.schaedel()
    c = add(c, f.J["Head"])
    out = []
    for v in V:
        if v[4].get("Head", 0) > 0.5:
            q = sub(v[0], c)
            e = (q[0] / a[0], q[1] / a[1], q[2] / a[2])
            s = norm(e)
            el = math.degrees(math.asin(max(min(e[1] / max(s, 1e-9), 1.0), -1.0)))
            ueber = el - kante(math.degrees(math.atan2(abs(e[0]), -e[2])), zopf)
            if s > 0.97 and ueber > -4.0:
                g = 0.97 / s
                g += (1.0 - g) * min(max(-ueber / 4.0, 0.0), 1.0)      # am Rand weich auslaufend
                v = (add(c, mul(q, g)),) + tuple(v[1:])
        out.append(v)
    return out


def verformt(f, welt, V):
    """Ecken der Figur in der Haltung welt -> [(Ort, Normale)]"""
    out = []
    for v in V:
        p, n = [0.0] * 3, [0.0] * 3
        for b, w in v[4].items():
            D, o = welt[b]
            q, m = add(o, mv(D, sub(v[0], f.J[b]))), mv(D, v[1])
            for c in range(3):
                p[c] += w * q[c]
                n[c] += w * m[c]
        out.append((tuple(p), unit(n)))
    return out


def greifen(f, V):
    """Finger um den Griff legen: Alles jenseits der Griffmitte rollt sich um die Griffachse. Verändert nur die Ruhelage der
    Handecken, die Figur bleibt dabei an denselben Knochen. -> neue Eckenliste"""
    out = list(V)
    for sd in "LR":
        h, w = f.hand[sd], f.J["Hand_" + sd]
        idx = [i for i, v in enumerate(V) if v[4].get("Hand_" + sd, 0) > 0.5]
        L = {i: (dot(sub(V[i][0], w), h["f"]), dot(sub(V[i][0], w), h["n"]), dot(sub(V[i][0], w), h["t"])) for i in idx}
        # Mittellinie der Finger: In Ruhe sind sie schon leicht gekrümmt
        step, bins = 0.010, {}
        for t, n, _s in L.values():
            bins.setdefault(int(t // step), []).append(n)
        mid = {k: 0.5 * (min(q) + max(q)) for k, q in bins.items()}

        def linie(t):
            a = t / step - 0.5
            k = math.floor(a)
            x, y = mid.get(k), mid.get(k + 1)
            x = y if x is None else x
            y = x if y is None else y
            return 0.0 if x is None else x + (y - x) * (a - k)

        m0 = linie(GRIFF_T)
        rho = GRIFF_N - m0
        for i, (t, n, s) in L.items():
            if t <= GRIFF_T:
                # Daumen und Handballen liegen auf dem Griff auf, statt darin zu stecken
                x, y = t - GRIFF_T, n - GRIFF_N
                e = math.hypot(x, y)
                if 1e-6 < e < GRIFF_R + 0.0005:
                    k = (GRIFF_R + 0.0005) / e
                    out[i] = (add(w, add(add(mul(h["f"], GRIFF_T + x * k), mul(h["n"], GRIFF_N + y * k)), mul(h["t"], s))),) + tuple(V[i][1:])
                continue
            a = (t - GRIFF_T) / rho
            r = max(rho - (n - linie(t)), GRIFF_R + 0.0005)       # Abstand zur Griffachse, nie im Griff
            t2, n2 = GRIFF_T + r * math.sin(a), GRIFF_N - r * math.cos(a)
            p = add(w, add(add(mul(h["f"], t2), mul(h["n"], n2)), mul(h["t"], s)))
            v = V[i]
            nf, nn, ns = dot(v[1], h["f"]), dot(v[1], h["n"]), dot(v[1], h["t"])
            c, q = math.cos(a), math.sin(a)
            no = add(add(mul(h["f"], nf * c - nn * q), mul(h["n"], nf * q + nn * c)), mul(h["t"], ns))
            out[i] = (p, unit(no)) + tuple(v[2:])
    return out


if __name__ == "__main__":
    for q in RAEDER:
        r = Rad(q)
        v = sub(r.klemme, r.schaft)
        print("%s  Sattel %.3f m hoch bei z %.3f  Griffe x %.3f y %.3f z %.3f  Vorbau %.3f m, %.0f Grad steigend  Sitzrohr %.3f  Weg je Umdrehung %.2f m"
              % (q, r.sattel[1], r.sattel[2], *r.griff, norm(v), math.degrees(math.atan2(v[1], -v[2])), r.sattel_s - r.stuetze, r.development))
        worst = {}
        for psi in range(0, 360, 15):
            w, over = r.pose(psi, math.sin(math.radians(psi)))
            for k, x in over.items():
                worst[k] = max(worst.get(k, 0.0), x)
            for sd in "LR":
                D, p = w["Foot_" + sd]
                b = r.f.ball[sd]
                e = norm(sub(add(p, mv(D, (b[0], b[1] - PEDAL_H, b[2]))), r.pedal(sd, psi)))
                worst["Pedal"] = max(worst.get("Pedal", 0.0), e)
                # Kette der Knochen muss ohne Lücke bleiben
                for n in r.f.names:
                    if r.f.parent[n]:
                        o = r.f.parent[n]
                        worst["Kette"] = max(worst.get("Kette", 0.0), norm(sub(w[n][1], add(w[o][1], mv(w[o][0], sub(r.f.J[n], r.f.J[o]))))))
        print("   größte Abweichung (m):", {k: round(x, 5) for k, x in worst.items()})
