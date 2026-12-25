"""Fußgänger-Figuren für die Stadt (Blender 5.x, headless):

    flatpak run org.blender.Blender -b --python "<absoluter Pfad>/tools/blender/peds_build.py"
    ... -- ped_frau1 ped_senior        nur einzelne Figuren neu bauen

Erzeugt godot/assets/models/peds/ped_<name>.glb: je Figur EIN Mesh mit EINER Oberfläche, eine Armatur mit
20 Knochen (Namen wie bei den alten Figuren ped_m/ped_f/ped_k) und die Animationen Walk, Run, Idle, Talk,
Look (vor dem Queren nach links/rechts schauen) und Phone.

Farben stecken NICHT im Modell: Jede Fläche trägt in der UV-Koordinate nur ihre Teilnummer und eine Helligkeit
    u = (Teil + 0,5) / 8      Teil: 0 Haut, 1 Haar, 2 Oberteil, 3 Hose/Rock, 4 Schuhe, 5 Zubehör, 6 neutral, 7 Zweitfarbe
    v = Helligkeit (0,5 = Grundfarbe, darunter dunkler, darüber heller)
Der Shader in godot/scripts/peds.gd setzt daraus je Figur Haut-, Haar- und Kleidungsfarben ein (Instanz-Uniforms):
wenige Modelle ergeben so viele verschiedene Menschen, und jede Figur kostet nur einen Zeichenaufruf.

Die Geh-Animation wird gerechnet (Beine über Zwei-Knochen-IK aus einer Fußbahn, die im Stand am Boden haftet):
bei der Gangart-Geschwindigkeit Schrittlänge / Dauer gleiten die Füße nicht. Die Tabelle am Ende der Ausgabe
(Schrittlängen je Figur) gehört in peds.gd (Konstante MODELS).

Konventionen: Blender Z-up, Meter, Ursprung zwischen den Füßen am Boden, Blick +Y (= Godot -Z), links = -X.
"""
import bpy
import math
import numpy as np
import os
import sys
from mathutils import Vector, Quaternion
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from cars_skin import bake_ao  # noqa: E402
from peds_body import Body  # noqa: E402
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, "godot", "assets", "models", "peds")
os.makedirs(OUT, exist_ok=True)

TAU = 2.0 * math.pi
FPS = 30
SKIN, HAIR, TOP, BOTTOM, SHOES, ACC, NEUT, TOP2 = range(8)
V = Vector


def smooth(u):
    u = min(max(u, 0.0), 1.0)
    return u * u * (3.0 - 2.0 * u)


def lerp(a, b, t):
    return a + (b - a) * t


# ------------------------------------------------------------------ Figur
class Figure:
    def __init__(self, spec):
        self.spec = spec
        self.name = spec["name"]
        self.sex = spec["sex"]
        self.kind = spec["kind"]
        H = spec["H"]
        self.H = H
        kid = self.kind == "k"
        self.k = H / 1.76                      # Maßstab der Längen
        b = spec.get("build", 1.0)
        fem = self.sex == "f"
        self.kw = self.k * b * (0.93 if fem else 1.0) * (0.92 if kid else 1.0)     # Maßstab der Breiten
        self.hh = H / (6.3 if kid else 7.5)    # Kopfhöhe Kinn–Scheitel
        self.zChin = H - self.hh
        self.zAnk = 0.045 * H
        self.zKnee = (0.270 if kid else 0.285) * H
        self.zHipJ = (0.505 if kid else 0.527) * H
        self.zHips = self.zHipJ + 0.03 * H
        self.zN = self.zChin - 0.022 * H
        self.zSh = self.zN - 0.028 * H
        sp = self.zN - self.zHips
        self.zS1 = self.zHips + 0.16 * sp
        self.zS2 = self.zHips + 0.38 * sp
        self.zC = self.zHips + 0.60 * sp
        self.zHd = self.zChin + 0.12 * self.hh
        self.zBelt = self.zHips + 0.035 * H
        self.shx = (0.084 if fem else 0.0935) * H * (0.95 if kid else 1.0) * (0.5 + 0.5 * b)
        self.hx = (0.050 if fem else 0.049) * H
        ua = 0.180 * H
        fa = 0.146 * H
        hd = 0.098 * H
        self.zEl = self.zSh - ua
        self.zWr = self.zEl - fa
        self.zHe = self.zWr - hd
        self.xEl = self.shx + 0.024 * self.k      # Arme hängen leicht abgespreizt neben der Hüfte
        self.xWr = self.shx + 0.034 * self.k
        self.yWr = 0.022 * self.k
        self.L1 = self.zHipJ - self.zKnee
        self.L2 = self.zKnee - self.zAnk
        self._torso_table()

    # --- Rumpf ---
    def _torso_table(self):
        H = self.H
        kw = self.kw
        fem = self.sex == "f"
        belly = self.spec.get("belly", 0.0)
        if fem:
            t = [(self.zHipJ - 0.045 * H, .132, .096, .108), (self.zHipJ, .172, .106, .122), (self.zBelt, .158, .104, .108),
                 (0.630 * H, .132, .100, .094), (0.685 * H, .142, .112, .100), (0.735 * H, .153, .130, .104),
                 (0.775 * H, .155, .112, .106), (self.zSh, .147, .090, .096), (self.zSh + 0.019 * H, .100, .070, .080),
                 (self.zN + 0.004 * H, .062, .054, .060)]
        else:
            t = [(self.zHipJ - 0.045 * H, .132, .094, .104), (self.zHipJ, .166, .104, .116), (self.zBelt, .160, .108, .104),
                 (0.625 * H, .150, .110, .098), (0.685 * H, .160, .113, .106), (0.740 * H, .174, .119, .112),
                 (0.785 * H, .176, .109, .112), (self.zSh, .168, .092, .100), (self.zSh + 0.020 * H, .116, .074, .084),
                 (self.zN + 0.004 * H, .072, .060, .066)]
        if self.kind == "k":                       # Kinder: Rumpfhöhen auf die kürzeren Beine umrechnen
            f0 = 0.527 * H
            t = [(z if i < 3 or i >= 7 else self.zBelt + (z - (0.527 + 0.065) * H) / ((0.815 - 0.592) * H) * (self.zSh - self.zBelt),
                  a, bb, c) for i, (z, a, bb, c) in enumerate(t)]
        res = []
        for i, (z, rx, rf, rb) in enumerate(t):
            add = belly * (1.0 if 2 <= i <= 4 else 0.4 if i in (1, 5) else 0.0)
            res.append((z, rx * kw + add * 0.4, rf * kw + add, rb * kw))
        self.torso = res

    def torso_at(self, z):
        t = self.torso
        if z <= t[0][0]:
            return t[0][1:]
        for a, b in zip(t, t[1:]):
            if z <= b[0]:
                u = (z - a[0]) / (b[0] - a[0])
                return tuple(lerp(a[i], b[i], u) for i in (1, 2, 3))
        return t[-1][1:]

    # --- Mesh + Armatur ---
    def bones(self):
        H = self.H
        b = [("Hips", (0, 0, self.zHips), (0, 0, self.zS1), None),
             ("Spine1", (0, 0, self.zS1), (0, 0, self.zS2), "Hips"),
             ("Spine2", (0, 0, self.zS2), (0, 0, self.zC), "Spine1"),
             ("Chest", (0, 0, self.zC), (0, 0, self.zN), "Spine2"),
             ("Neck", (0, 0, self.zN), (0, 0, self.zHd), "Chest"),
             ("Head", (0, 0, self.zHd), (0, 0, H), "Neck")]
        for side, sx in (("L", -1.0), ("R", 1.0)):
            b += [("Shoulder_" + side, (sx * 0.02, 0, self.zSh + 0.02 * H), (sx * self.shx, 0, self.zSh), "Chest"),
                  ("UpperArm_" + side, (sx * self.shx, 0, self.zSh), (sx * self.xEl, 0.004 * self.k, self.zEl), "Shoulder_" + side),
                  ("LowerArm_" + side, (sx * self.xEl, 0.004 * self.k, self.zEl), (sx * self.xWr, self.yWr, self.zWr), "UpperArm_" + side),
                  ("Hand_" + side, (sx * self.xWr, self.yWr, self.zWr), (sx * self.xWr, self.yWr, self.zHe), "LowerArm_" + side),
                  ("UpperLeg_" + side, (sx * self.hx, 0, self.zHipJ), (sx * self.hx, 0, self.zKnee), "Hips"),
                  ("LowerLeg_" + side, (sx * self.hx, 0, self.zKnee), (sx * self.hx, 0, self.zAnk), "UpperLeg_" + side),
                  ("Foot_" + side, (sx * self.hx, 0, self.zAnk), (sx * self.hx, 0.15 * self.k, 0.02), "LowerLeg_" + side)]
        return b


def make_objects(fig):
    """Teile aus peds_body.py zu einem Netz verbinden: Teilnummer und Helligkeit in UV, Ruhelage in UV2, Verdeckung in
    der Eckenfarbe, Normalen aus dem Feld, Gewichte je Knochen."""
    names = [b[0] for b in fig.bones()]
    V, N, F, UV, W = [], [], [], [], []
    o = 0
    for P, M, T, part, shade, A in fig.parts:
        fn = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
        fl = (fn * M[T].sum(1)).sum(1) < 0
        T = np.where(fl[:, None], T[:, ::-1], T)
        V.append(P)
        N.append(M / np.maximum(np.linalg.norm(M, axis=1, keepdims=True), 1e-9))
        F.append(T + o)
        UV.append(np.stack([np.full(len(T), (part + 0.5) / 8.0), shade], 1))
        W.append(A)
        o += len(P)
    V, N, F, UV, W = [np.concatenate(q) for q in (V, N, F, UV, W)]
    me = bpy.data.meshes.new(fig.name)
    me.vertices.add(len(V))
    me.vertices.foreach_set("co", V.astype(np.float32).ravel())
    me.loops.add(F.size)
    me.loops.foreach_set("vertex_index", F.ravel().astype(np.int32))
    me.polygons.add(len(F))
    me.polygons.foreach_set("loop_start", np.arange(0, F.size, 3, dtype=np.int32))
    me.polygons.foreach_set("use_smooth", np.ones(len(F), bool))
    li = F.ravel()
    uv = me.uv_layers.new(name="UVMap")
    uv.data.foreach_set("uv", np.repeat(UV, 3, 0).astype(np.float32).ravel())
    uv2 = me.uv_layers.new(name="Ruhe")
    uv2.data.foreach_set("uv", np.stack([V[li, 0], V[li, 2] * 0.5], 1).ravel().astype(np.float32))
    bvh = BVHTree.FromPolygons([tuple(v) for v in V], [tuple(int(i) for i in f) for f in F])
    ao = bake_ao(V + N * 0.002, N, bvh, 20, 0.30, False)
    col = me.color_attributes.new("Licht", "FLOAT_COLOR", "POINT")
    stub = np.zeros(len(V))
    if fig.stub is not None:                                      # die Kopfhaut ist immer das erste Teil
        stub[:len(fig.stub)] = fig.stub
    c = np.stack([np.clip(ao, 0, 1), np.clip(V[:, 1] * 0.5 + 0.5, 0, 1), stub, np.ones(len(V))], 1)
    col.data.foreach_set("color", c.ravel().astype(np.float32))
    me.update()
    me.color_attributes.active_color = col
    me.uv_layers.active_index = 0
    me.normals_split_custom_set_from_vertices([tuple(n) for n in N])
    me.materials.append(bpy.data.materials.get("Ped") or bpy.data.materials.new("Ped"))
    ob = bpy.data.objects.new(fig.name, me)
    bpy.context.scene.collection.objects.link(ob)
    # höchstens vier Knochen je Ecke
    drop = np.argsort(-W, 1)[:, 4:]
    np.put_along_axis(W, drop, 0.0, 1)
    W[W < 0.01] = 0.0
    W /= np.maximum(W.sum(1, keepdims=True), 1e-9)
    for i, nm in enumerate(names):
        g = ob.vertex_groups.new(name=nm)
        for n in np.nonzero(W[:, i])[0]:
            g.add([int(n)], float(W[n, i]), "REPLACE")
    # Armatur
    ad = bpy.data.armatures.new("Armature")
    arm = bpy.data.objects.new("Armature", ad)
    bpy.context.scene.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    for name, head, tail, parent in fig.bones():
        eb = ad.edit_bones.new(name)
        eb.head = head
        eb.tail = tail
        eb.roll = 0.0
        if parent:
            eb.parent = ad.edit_bones[parent]
            eb.use_connect = False
    bpy.ops.object.mode_set(mode="OBJECT")
    ob.parent = arm
    mod = ob.modifiers.new("Armature", "ARMATURE")
    mod.object = arm
    return ob, arm


# ------------------------------------------------------------------ Animation
def rx(a):
    return Quaternion((1, 0, 0), a)


def ry(a):
    return Quaternion((0, 1, 0), a)


def rz(a):
    return Quaternion((0, 0, 1), a)


def rot2(a, y, z):
    return y * math.cos(a) - z * math.sin(a), y * math.sin(a) + z * math.cos(a)


class Gait:
    """Fußbahn eines Schritts im Bodensystem; die Hüfte steht bei Phase ph an der Stelle S * ph."""

    def __init__(self, fig, S, f, a_hs, a_to, lift, drop):
        self.fig = fig
        self.S = S
        self.f = f
        self.a_hs = a_hs
        self.a_to = a_to
        self.lift = lift
        self.drop = drop
        k = fig.k
        self.heel = (-0.070 * k, -fig.zAnk)
        self.ball = (0.150 * k, -fig.zAnk)
        self.toe = (0.200 * k, -fig.zAnk + 0.012)
        self.Y0 = S * f * 0.37

    def stance(self, ph):
        f = self.f
        p1 = 0.16 * f
        p2 = 0.52 * f
        if ph < p1:
            a = self.a_hs * (1.0 - smooth(ph / p1))
            vy, vz = rot2(a, -self.heel[0], -self.heel[1])
            return self.Y0 + self.heel[0] + vy, vz, a
        if ph < p2:
            return self.Y0, self.fig.zAnk, 0.0
        u = (ph - p2) / (f - p2)
        a = -self.a_to * u * u
        vy, vz = rot2(a, -self.ball[0], -self.ball[1])
        return self.Y0 + self.ball[0] + vy, vz, a

    def track(self, ph):
        ph = ph % 1.0
        f = self.f
        if ph < f:
            return self.stance(ph)
        ys, zs, as_ = self.stance(f - 1e-6)
        ye, ze, ae = self.stance(0.0)
        ye += self.S
        u = (ph - f) / (1.0 - f)
        e = smooth(u)
        y = lerp(ys, ye, e)
        z = lerp(zs, ze, e) + self.lift * math.sin(math.pi * u) ** 2
        a = lerp(as_, ae, smooth(min(u * 1.25, 1.0)))
        # Bodenfreiheit von Spitze und Ferse in der Schwungphase
        w = min(1.0, 4.0 * u * (1.0 - u) * 1.6)
        low = min(z + rot2(a, self.toe[0], self.toe[1])[1], z + rot2(a, self.heel[0], self.heel[1])[1])
        if low < 0.015:
            z += (0.015 - low) * w
        return y, z, a

    def rel(self, ph):
        """Knöchel relativ zum Hüftgelenk (vor/zurück), Höhe über Boden, Fußneigung."""
        ph = ph % 1.0
        y, z, a = self.track(ph)
        return y - self.S * ph, z, a


def leg_ik(fig, yrel, dz):
    """Zwei-Knochen-IK in der Laufebene: Oberschenkelwinkel (vor +) und Kniebeugung."""
    L1 = fig.L1
    L2 = fig.L2
    d = math.hypot(yrel, dz)
    d = min(max(d, abs(L1 - L2) + 0.02), (L1 + L2) * 0.9995)
    al = math.atan2(yrel, dz)
    cb = (L1 * L1 + d * d - L2 * L2) / (2.0 * L1 * d)
    be = math.acos(min(max(cb, -1.0), 1.0))
    cg = (L1 * L1 + L2 * L2 - d * d) / (2.0 * L1 * L2)
    kn = math.pi - math.acos(min(max(cg, -1.0), 1.0))
    return al + be, kn


def legs_pose(fig, pose, feet, hz):
    """feet: {"L": (yrel, z, a), "R": ...}, hz: Höhe des Hüftgelenks über Boden."""
    for side in ("L", "R"):
        y, z, a = feet[side]
        th, kn = leg_ik(fig, y, hz - z)
        pose["UpperLeg_" + side] = rx(th)
        pose["LowerLeg_" + side] = rx(-kn)
        pose["Foot_" + side] = rx(a - (th - kn))
    pose["hips"] = V((0.0, 0.0, hz - fig.zHipJ))


def hip_heights(fig, g, n):
    """Hüfthöhe je Bild: so hoch wie möglich, ohne dass ein Bein überstreckt; geglättet (ergibt das Wippen)."""
    L = (fig.L1 + fig.L2) * 0.9985
    hs = []
    for i in range(n):
        ph = i / n
        h = fig.zHipJ - g.drop
        for off in (0.0, 0.5):
            y, z, a = g.rel(ph + off)
            h = min(h, z + math.sqrt(max(L * L - y * y, 0.0)))
        hs.append(h)
    for _ in range(3):
        hs = [0.25 * hs[i - 1] + 0.5 * hs[i] + 0.25 * hs[(i + 1) % n] for i in range(n)]
    res = []
    for i in range(n):
        ph = i / n
        h = hs[i]
        for off in (0.0, 0.5):
            y, z, a = g.rel(ph + off)
            h = min(h, z + math.sqrt(max(L * L - y * y, 0.0)) - 0.001)
        res.append(h)
    return res


def posture(fig, pose):
    """Grundhaltung (gebeugt bei Älteren) auf jede Pose aufschlagen."""
    st = fig.spec.get("stoop", 0.0)
    if st:
        for bn, fac in (("Spine1", -0.45), ("Spine2", -0.60), ("Chest", -0.70), ("Neck", 0.55), ("Head", 0.55)):
            pose[bn] = rx(st * fac) @ pose.get(bn, Quaternion())
        for side in ("L", "R"):
            pose["Shoulder_" + side] = rx(-st * 0.25) @ pose.get("Shoulder_" + side, Quaternion())
    return pose


def arm_base(fig, pose, swL=0.0, swR=0.0, elL=0.12, elR=0.12):
    ab = fig.spec.get("arm_ab", 0.03 if fig.sex == "m" else 0.05)
    if fig.spec["top"] in ("mantel", "jacke"):
        ab += 0.015
    pose["UpperArm_L"] = rx(swL) @ ry(ab)
    pose["UpperArm_R"] = rx(swR) @ ry(-ab)
    pose["LowerArm_L"] = rx(elL)
    pose["LowerArm_R"] = rx(elR)


def anim_walk(fig, run=False):
    sp = fig.spec
    leg = fig.L1 + fig.L2
    if run:
        S = leg * 2.35
        T = 0.70
        g = Gait(fig, S, 0.36, 0.10, 0.75, 0.16 * fig.k, 0.045 * fig.k)
        lean, arm, el0, el1, yaw = 0.16, 0.70, 1.35, 0.25, 0.10
    else:
        S = leg * sp.get("stride", 1.56)
        T = sp.get("walk_T", 1.02)
        g = Gait(fig, S, 0.61, 0.30, 0.80, 0.035 * fig.k, 0.008 * fig.k)
        lean, arm, el0, el1, yaw = 0.035, sp.get("arm_swing", 0.36), 0.16, 0.20, 0.07
    n = int(round(T * FPS))
    hs = hip_heights(fig, g, n)
    carry = any(a in ("tuete", "aktentasche", "handtasche") for a in sp.get("acc", []))
    frames = []
    for i in range(n + 1):
        ph = (i % n) / n
        pose = {}
        legs_pose(fig, pose, {"L": g.rel(ph), "R": g.rel(ph + 0.5)}, hs[i % n])
        c = math.cos(TAU * ph)
        s = math.sin(TAU * ph)
        pose["hips"] = pose["hips"] + V((-0.012 * fig.k * s, 0.0, 0.0))
        pose["Hips"] = rz(-yaw * c) @ ry(0.035 * s)
        pose["Spine1"] = rx(-lean) @ rz(0.5 * yaw * c) @ ry(-0.035 * s)
        pose["Spine2"] = rz(0.6 * yaw * c)
        pose["Chest"] = rz(0.7 * yaw * c)
        pose["Neck"] = rz(-0.4 * yaw * c)
        pose["Head"] = rx(lean * 0.8) @ rz(-0.4 * yaw * c)
        c2 = math.cos(TAU * (ph - 0.04))
        swL = -arm * c2 + 0.05
        swR = arm * c2 + 0.05
        elL = el0 + el1 * (0.5 - 0.5 * c2)
        elR = el0 + el1 * (0.5 + 0.5 * c2)
        if carry and not run:
            swR = 0.25 * arm * c2 + 0.03
            elR = 0.10
        arm_base(fig, pose, swL, swR, elL, elR)
        frames.append(posture(fig, pose))
    return frames, T, S


def stand_pose(fig, drop=0.006):
    pose = {}
    legs_pose(fig, pose, {"L": (0.0, fig.zAnk, 0.0), "R": (0.0, fig.zAnk, 0.0)}, fig.zHipJ - drop * fig.k - fig.spec.get("stoop", 0.0) * 0.05)
    return pose


def anim_idle(fig, kind):
    T = {"Idle": 4.0, "Talk": 4.0, "Look": 3.2, "Phone": 4.0}[kind]
    n = int(round(T * FPS))
    frames = []
    for i in range(n + 1):
        t = (i % n) / n
        s1 = math.sin(TAU * t)
        s2 = math.sin(TAU * 2 * t)
        pose = stand_pose(fig, 0.006 + 0.003 * s1)
        pose["Chest"] = rx(0.012 * s2)
        swL = 0.03 * s1
        swR = -0.03 * s1
        elL = 0.14
        elR = 0.14
        pose["Head"] = rz(0.10 * s1) @ rx(0.02 * s2)
        pose["Spine1"] = rz(0.02 * s1)
        if kind == "Talk":
            pose["Head"] = rz(0.14 * s1) @ rx(-0.07 * s2)
            pose["Spine2"] = rx(-0.03 - 0.02 * s2)
            swR = 0.38 + 0.10 * s2
            elR = 1.25 + 0.35 * math.sin(TAU * 2 * t + 0.7)
            swL = 0.06 + 0.04 * s1
            elL = 0.30 + 0.08 * s2
        elif kind == "Look":
            # erst nach links, dann nach rechts schauen (Kopf führt, Schultern drehen leicht mit)
            a = 0.95 * math.sin(TAU * t) * (0.75 + 0.25 * math.cos(TAU * t))
            pose["Neck"] = rz(0.40 * a)
            pose["Head"] = rz(0.60 * a)
            pose["Chest"] = rz(0.13 * a)
            pose["Spine2"] = rz(0.08 * a)
        elif kind == "Phone":
            pose["Neck"] = rx(-0.22 + 0.015 * s1)
            pose["Head"] = rx(-0.25 + 0.02 * s2) @ rz(-0.05)
            pose["Spine2"] = rx(-0.05)
            swR = 0.30 + 0.015 * s1
            elR = 1.50 + 0.03 * s2
        arm_base(fig, pose, swL, swR, elL, elR)
        if kind == "Phone":
            pose["UpperArm_R"] = pose["UpperArm_R"] @ rz(0.55)
            pose["Hand_R"] = rx(0.25)
        if kind == "Talk":
            pose["UpperArm_R"] = pose["UpperArm_R"] @ rz(0.30)
        frames.append(posture(fig, pose))
    return frames, T


def bake(arm, name, frames):
    """Posen (Drehungen in den Achsen der Ruhelage) in Knochenkoordinaten umrechnen und als Aktion verschlüsseln."""
    act = bpy.data.actions.new(name)
    act.use_fake_user = True
    arm.animation_data_create()
    arm.animation_data.action = act
    rest = {b.name: b.matrix_local.to_quaternion() for b in arm.data.bones}
    prev = {}
    for fi, pose in enumerate(frames):
        for pb in arm.pose.bones:
            R = rest[pb.name]
            E = pose.get(pb.name, Quaternion())
            q = R.inverted() @ E @ R
            if pb.name in prev and prev[pb.name].dot(q) < 0.0:
                q = -q
            prev[pb.name] = q
            pb.rotation_mode = "QUATERNION"
            pb.rotation_quaternion = q
            pb.keyframe_insert("rotation_quaternion", frame=fi)
            if pb.name == "Hips":
                pb.location = R.inverted() @ pose.get("hips", V((0, 0, 0)))
                pb.keyframe_insert("location", frame=fi)
    arm.animation_data.action = None
    for pb in arm.pose.bones:
        pb.rotation_quaternion = Quaternion()
        pb.location = (0, 0, 0)
    return act


def foot_slip(fig, frames, S, f_stance):
    """Prüfwert: größte Abweichung der Sohle vom Boden-Haftpunkt während der Standphase (m), rein aus den Posen."""
    n = len(frames) - 1
    worst = 0.0
    lo = 9.0
    for side, off in (("L", 0.0), ("R", 0.5)):
        base = None
        for i in range(n):
            ph = (i / n + off) % 1.0
            pose = frames[i]
            hz = fig.zHipJ + pose["hips"].z
            th = pose["UpperLeg_" + side].to_axis_angle()
            a1 = th[1] * (1 if th[0].x >= 0 else -1)
            kq = pose["LowerLeg_" + side].to_axis_angle()
            a2 = a1 + kq[1] * (1 if kq[0].x >= 0 else -1)
            ky, kz = rot2(a1, 0.0, -fig.L1)
            ay, az = rot2(a2, 0.0, -fig.L2)
            y = ky + ay + S * (i / n)                  # Knöchel im Bodensystem
            z = hz + kz + az
            lo = min(lo, z)
            if 0.16 * f_stance <= ph <= 0.52 * f_stance:
                yy = y - S * ph                      # ph läuft je Bein von 0 an: Haftpunkt = fester Wert
                yy = y - S * (i / n) + (S * (i / n) - S * ph) - (S if (i / n + off) >= 1.0 else 0.0) * 0.0
                yy = (ky + ay) + S * ph
                if base is None:
                    base = yy
                worst = max(worst, abs(yy - base))
    return worst, lo


# ------------------------------------------------------------------ Figurenliste
MODELS = [
    dict(name="frau1", sex="f", kind="f", H=1.68, hair="lang", top="jacke", bottom="hose", hose_eng=True, acc=["umhaengetasche"]),
    dict(name="frau2", sex="f", kind="f", H=1.64, hair="zopf", top="pulli", bottom="rock", strumpf=True, rock_len=0.05, acc=["rucksack"]),
    dict(name="frau3", sex="f", kind="f", H=1.71, hair="bob", top="mantel", bottom="hose", stiefel=True, acc=["schal", "tuete"], brille=True),
    dict(name="frau4", sex="f", kind="f", H=1.66, hair="dutt", top="kleid", bottom="kleid", kurzarm=True, rock_len=0.03, rock_weite=0.34, acc=["umhaengetasche"], sohle=0.8),
    dict(name="frau5", sex="f", kind="f", H=1.62, hair="kopftuch", top="mantel", langmantel=True, bottom="hose", acc=["handtasche"], build=1.06),
    dict(name="frau6", sex="f", kind="f", H=1.73, hair="locken", top="tshirt", bottom="hose", acc=[], sohle=0.85, guertel=True),
    dict(name="mann1", sex="m", kind="m", H=1.81, hair="kurz", top="jacke", bottom="hose", acc=[]),
    dict(name="mann2", sex="m", kind="m", H=1.77, hair="kurz2", top="mantel", bottom="hose", acc=["schal", "aktentasche"], brille=True),
    dict(name="mann3", sex="m", kind="m", H=1.86, hair="muetze", top="hoodie", bottom="hose", acc=["rucksack"], sohle=0.85),
    dict(name="mann4", sex="m", kind="m", H=1.75, hair="glatze", bart=True, top="tshirt", bottom="shorts", build=1.12, belly=0.035, acc=[], sohle=0.8, guertel=True),
    dict(name="mann5", sex="m", kind="m", H=1.79, hair="kappe", top="pulli", bottom="hose", hose_eng=True, acc=["umhaengetasche"], bart=True),
    dict(name="kind1", sex="m", kind="k", H=1.30, hair="kurz2", top="pulli", bottom="hose", acc=["rucksack"], walk_T=0.86, stride=1.50, sohle=0.8),
    dict(name="kind2", sex="f", kind="k", H=1.20, hair="zoepfe", top="tshirt", bottom="rock", rock_len=0.05, rock_weite=0.40, acc=[], walk_T=0.82, stride=1.50, sohle=0.85),
    dict(name="seniorin", sex="f", kind="a", H=1.59, hair="dutt_tief", top="mantel", bottom="rock", strumpf=True, rock_len=-0.02, rock_weite=0.16,
         acc=["handtasche"], stoop=0.26, stride=1.24, walk_T=1.14, arm_swing=0.20, build=1.08, belly=0.02, brille=True),
    dict(name="senior", sex="m", kind="a", H=1.71, hair="hut", top="jacke", bottom="hose", acc=[], stoop=0.24, stride=1.28, walk_T=1.14,
         arm_swing=0.22, build=1.06, belly=0.04),
]


def build_model(spec):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps = FPS
    fig = Figure(spec)
    body = Body(fig)
    fig.parts = body.build()
    fig.stub = body.stub
    ob, arm = make_objects(fig)
    info = {"name": "ped_" + spec["name"], "kind": spec["kind"], "tris": sum(len(f.vertices) - 2 for f in ob.data.polygons), "H": fig.H}
    acts = []
    fr, T, St = anim_walk(fig, False)
    slip, lo = foot_slip(fig, fr, St, 0.61)
    info.update(walk=St, walk_T=T, slip=slip)
    acts.append(bake(arm, "Walk", fr))
    fr, T, St = anim_walk(fig, True)
    info.update(run=St, run_T=T)
    acts.append(bake(arm, "Run", fr))
    for kind in ("Idle", "Talk", "Look", "Phone"):
        fr, T = anim_idle(fig, kind)
        acts.append(bake(arm, kind, fr))
    ad = arm.animation_data
    for act in acts:
        tr = ad.nla_tracks.new()
        tr.name = act.name
        st = tr.strips.new(act.name, 0, act)
        st.name = act.name
    arm["walk_len"] = round(info["walk"], 4)          # Schrittzyklen als glTF-"extras" (Godot: Metadaten des Knotens)
    arm["run_len"] = round(info["run"], 4)
    arm["kind"] = spec["kind"]
    arm["height"] = round(spec["H"], 3)
    arm["cut"] = ["tshirt", "pulli", "hoodie", "jacke", "mantel", "kleid"].index(spec["top"])      # Schnitt des Oberteils für ped.gdshader
    for o in bpy.context.scene.objects:
        o.select_set(True)
    bpy.context.view_layer.objects.active = arm
    path = os.path.join(OUT, info["name"] + ".glb")
    kw = dict(filepath=path, export_format="GLB", use_selection=True, export_yup=True, export_apply=False,
              export_skins=True, export_animations=True, export_animation_mode="NLA_TRACKS",
              export_force_sampling=True, export_optimize_animation_size=True, export_frame_range=False,
              export_materials="EXPORT", export_texcoords=True, export_normals=True, export_tangents=False,
              export_cameras=False, export_lights=False, export_extras=True, export_morph=False,
              export_def_bones=False, export_reset_pose_bones=True, export_vertex_color="ACTIVE",
              export_active_vertex_color_when_no_material=True)
    known = bpy.ops.export_scene.gltf.get_rna_type().properties.keys()
    bpy.ops.export_scene.gltf(**{k: v for k, v in kw.items() if k in known})
    return info


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    infos = []
    for spec in MODELS:
        if argv and ("ped_" + spec["name"]) not in argv and spec["name"] not in argv:
            continue
        infos.append(build_model(spec))
    print("\n=== Fußgänger gebaut ===")
    for i in infos:
        print("%-14s %s  %4.2f m  %5d Dreiecke  Gehen %.3f m / %.2f s = %.2f m/s (Standfuß-Abweichung %.1f mm)  Laufen %.3f m / %.2f s" % (
            i["name"], i["kind"], i["H"], i["tris"], i["walk"], i["walk_T"], i["walk"] / i["walk_T"], i["slip"] * 1000.0, i["run"], i["run_T"]))
    print("\n# Tabelle für godot/scripts/peds.gd (MODELS): Datei, Art, Schrittzyklus Gehen (m), Laufen (m)")
    for i in infos:
        print('\t["%s", "%s", %.3f, %.3f],' % (i["name"], i["kind"], i["walk"], i["run"]))


main()
