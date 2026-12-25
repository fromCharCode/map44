"""Körper, Kleidung und Haare aus den CC0-Daten von MakeHuman/MPFB lesen, mischen und in die Ruhelage der vorhandenen Figuren
bringen (Teil von build.py, reines Python 3).

Maße der Quelle: Dezimeter, y nach oben, Blick +z, linke Körperseite +x, Arme schräg abgespreizt.
Maße hier: Meter, y nach oben, Blick -z (Godot), linke Körperseite -x, Arme hängend.

Sichtbar bleiben nur Kopf, Hals und Hände: Haut unter der Kleidung wird schon beim Einlesen verworfen (visible()).
"""
import bisect
import glob
import gzip
import math
import os

SRC = os.environ.get("PEDS_SRC", "")                       # Ordner mit mpfb/repo und mhsys/auszug
DATA = os.path.join(SRC, "mpfb/repo/src/mpfb/data")
PACK = os.path.join(SRC, "mhsys/auszug")
TORSO, HEAD, ARM_L, ARM_R, LEG_L, LEG_R = range(6)


def sub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def add(a, b): return (a[0] + b[0], a[1] + b[1], a[2] + b[2])
def mul(a, s): return (a[0] * s, a[1] * s, a[2] * s)
def dot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
def cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def norm(a): return math.sqrt(dot(a, a))
def unit(a):
    l = norm(a)
    return (a[0] / l, a[1] / l, a[2] / l) if l > 1e-12 else (0.0, 1.0, 0.0)
def lerp3(a, b, t): return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t)
def smooth(x, a, b):
    t = min(max((x - a) / (b - a), 0.0), 1.0)
    return t * t * (3.0 - 2.0 * t)
def rot(v, k, a):
    """v um die Achse k (Einheitsvektor) drehen"""
    c, s = math.cos(a), math.sin(a)
    x = cross(k, v)
    d = dot(k, v) * (1.0 - c)
    return (v[0] * c + x[0] * s + k[0] * d, v[1] * c + x[1] * s + k[1] * d, v[2] * c + x[2] * s + k[2] * d)
def between(a, b):
    """Kleinste Drehung von a nach b als (Achse, Winkel)"""
    a, b = unit(a), unit(b)
    x = cross(a, b)
    l = norm(x)
    return ((1.0, 0.0, 0.0), 0.0) if l < 1e-9 else (mul(x, 1.0 / l), math.atan2(l, dot(a, b)))


def load_obj(path):
    V, T, F, g = [], [], {}, ""
    for l in open(path):
        if l.startswith("v "):
            V.append(tuple(map(float, l.split()[1:4])))
        elif l.startswith("vt "):
            T.append(tuple(map(float, l.split()[1:3])))
        elif l.startswith("g "):
            g = l[2:].strip()
        elif l.startswith("f "):
            F.setdefault(g, []).append([tuple(int(q or 1) - 1 for q in (w.split("/") + ["1"])[:2]) for w in l.split()[1:]])
    return V, T, F


class Base:
    """Grundkörper mit gemischten Formzielen"""
    raw = None

    def __init__(self, shape):
        if Base.raw is None:
            Base.raw = load_obj(os.path.join(DATA, "3dobjs/base.obj"))
        V, self.T, self.F = Base.raw
        self.V = [list(v) for v in V]
        for name, w in shape.items():
            f = os.path.join(DATA, "targets", name + ".target.gz")
            for l in gzip.open(f, "rt"):
                if l[0] == "#" or len(l) < 4:
                    continue
                i, x, y, z = l.split()
                v = self.V[int(i)]
                v[0] += w * float(x)
                v[1] += w * float(y)
                v[2] += w * float(z)
        self.V = [tuple(v) for v in self.V]
        self.J = {}
        for g, f in self.F.items():
            if g.startswith("joint-"):
                I = {i for q in f for i, _ in q}
                self.J[g[6:]] = tuple(sum(self.V[i][k] for i in I) / len(I) for k in range(3))
        B = {i for q in self.F["body"] for i, _ in q}
        self._relax_hands(B)
        self.y0 = min(self.V[i][1] for i in B)
        self.y1 = max(self.V[i][1] for i in B)
        self.size = (self.y1 - self.y0) * 0.1
        self._classes()

    def _relax_hands(self, B, curl=(15.0, 24.0, 13.0), close=0.8):
        """Finger aus der gespreizten Baulage locker krümmen und zusammenführen, sonst hängen die Hände wie bei einer Schaufensterpuppe"""
        V, J = self.V, self.J
        for k, s in (("l", 1.0), ("r", -1.0)):
            C = {f: [J["%s-finger-%d-%d" % (k, f, i)] for i in (1, 2, 3, 4)] for f in (1, 2, 3, 4, 5)}
            wrist = J[k + "-hand"]
            d = unit(sub(C[3][0], wrist))
            across = sub(C[2][0], C[5][0])
            palm = mul(unit(cross(d, across)), s)
            axis = unit(cross(d, palm))
            mid = unit(sub(C[3][3], C[3][0]))
            far = [i for i in B if dot(sub(V[i], wrist), d) > 0.2 and V[i][0] * s > 0.0 and norm(sub(V[i], wrist)) < 2.6]
            for i in far:
                p = V[i]
                best = None
                for f, c in C.items():
                    a = min(norm(sub(p, lerp3(c[n], c[n + 1], min(max(dot(sub(p, c[n]), sub(c[n + 1], c[n])) / max(norm(sub(c[n + 1], c[n])) ** 2, 1e-9), 0.0), 1.0)))) for n in range(3))
                    if best is None or a < best[0]:
                        best = (a, f)
                f = best[1]
                if f == 1:
                    continue                                       # der Daumen liegt schon entspannt an
                c = C[f]
                u = unit(sub(c[3], c[0]))
                along = [smooth(dot(sub(p, c[n]), unit(sub(c[n + 1], c[n]))), -0.07, 0.07) for n in range(3)]
                q = p
                more = 1.0 + 0.12 * (f - 2)                        # zum kleinen Finger hin stärker gebeugt
                for n in (2, 1, 0):
                    q = add(c[n], rot(sub(q, c[n]), axis, math.radians(curl[n]) * more * along[n]))
                side = math.atan2(dot(cross(u, mid), palm), dot(u, mid))
                q = add(c[0], rot(sub(q, c[0]), palm, side * close * along[0]))
                V[i] = q

    def _classes(self):
        """Zugehörigkeit zu Rumpf, Kopf, Armen und Beinen: harte Einteilung nach Abstand, dann über das Netz verlaufen lassen"""
        V, J = self.V, self.J
        crotch = min(V[i][1] for i in {i for q in self.F["body"] for i, _ in q} if abs(V[i][0]) < 0.12 and V[i][1] > J["l-knee"][1] + 1.5)
        hip = J["l-upper-leg"]
        self.cls = {}
        for g in ("body", "helper-tights"):
            nb = {}
            for q in self.F[g]:
                for k in range(len(q)):
                    a, b = q[k][0], q[k - 1][0]
                    nb.setdefault(a, set()).add(b)
                    nb.setdefault(b, set()).add(a)
            C = {}
            for i in nb:
                x, y, z = V[i]
                c = [0.0] * 6
                m = (abs(x), y, z)
                sh, el, ha = J["l-shoulder"], J["l-elbow"], J["l-hand"]
                arm = 9.0
                for a, b in ((sh, el), (el, ha), (ha, add(ha, mul(sub(ha, el), 1.0)))):
                    e = sub(b, a)
                    t = dot(sub(m, a), e) / dot(e, e)
                    arm = min(arm, norm(sub(m, add(a, mul(e, min(max(t, 0.0), 1.0))))))
                out = dot(sub(m, sh), unit(sub(el, sh)))
                trunk = math.hypot(x, (z - 0.1) * 1.2)
                if out > 0.0 and arm / 0.62 < trunk / 1.55:
                    c[ARM_L if x > 0 else ARM_R] = 1.0
                elif y < crotch + 0.62 * abs(x) / max(hip[0], 0.3) * (hip[1] + 0.25 - crotch):
                    c[LEG_L if x > 0 else LEG_R] = 1.0
                else:
                    c[TORSO] = 1.0
                C[i] = c
            for _ in range(14):
                N = {}
                for i, l in nb.items():
                    s = [2.0 * q for q in C[i]]
                    for k in l:
                        for m, q in enumerate(C[k]):
                            s[m] += q
                    d = 2.0 + len(l)
                    N[i] = [q / d for q in s]
                C = N
            self.cls.update(C)

    def class_of(self, i):
        c = self.cls.get(i)
        if c is None:                                              # Augen, Wimpern, Rock und Haarhilfen
            c = [1.0, 0, 0, 0, 0, 0]
        return c

    def visible(self, hidden):
        """Kopf, Hals und Hände, soweit die Kleidung sie nicht verdeckt; ohne Mundhöhle und Augenhöhle"""
        J, V = self.J, self.V
        wrist = unit(sub(J["l-hand"], J["l-elbow"]))
        out = []
        for q in self.F["body"]:
            I = [i for i, _ in q]
            if any(i in hidden for i in I):
                continue
            c = lerp3(V[I[0]], V[I[2]], 0.5)
            u = self.T[q[0][1]]
            if (u[0] < 0.17 and 0.54 < u[1] < 0.64) or (u[0] > 0.755 and u[1] < 0.15):
                continue                                           # Augenhöhlen, Mundhöhle
            neck = c[1] > J["neck"][1] - 1.35 and abs(c[0]) < 1.25
            hand = dot(sub((abs(c[0]), c[1], c[2]), J["l-hand"]), wrist) > -0.55 and abs(c[0]) > J["l-elbow"][0]
            if neck or hand:
                out.append(q)
        return out


class Asset:
    """Angepasstes Teil (mhclo): jede Ecke hängt an drei Ecken des Grundkörpers"""

    def __init__(self, base, path, puff=1.0):
        d = os.path.join(PACK, path)
        f = glob.glob(d + "/*.mhclo")[0]
        self.dir = d
        self.refs, self.hidden = [], set()
        sc = {}
        mode = ""
        for l in open(f):
            w = l.split()
            if not w or w[0][0] == "#":
                continue
            if w[0] == "verts":
                mode = "v"
            elif w[0] == "delete_verts":
                mode = "d"
            elif w[0][0].isalpha():                                # manche Dateien nennen den Werkstoff erst nach "verts"
                if w[0].endswith("_scale") and len(w) == 4:
                    sc[w[0][0]] = abs(base.V[int(w[1])]["xyz".index(w[0][0])] - base.V[int(w[2])]["xyz".index(w[0][0])]) / float(w[3])
                elif w[0] == "obj_file":
                    obj = os.path.join(d, w[1])
            elif mode == "v":
                if len(w) == 1:
                    self.refs.append(((int(w[0]),), (1.0,), (0.0, 0.0, 0.0)))
                else:
                    self.refs.append((tuple(map(int, w[:3])), tuple(map(float, w[3:6])), tuple(map(float, w[6:9])) if len(w) > 8 else (0.0, 0.0, 0.0)))
            elif mode == "d":
                k = 0
                while k < len(w):
                    if k + 2 < len(w) and w[k + 1] == "-":
                        self.hidden.update(range(int(w[k]), int(w[k + 2]) + 1))
                        k += 3
                    else:
                        self.hidden.add(int(w[k]))
                        k += 1
        _, self.T, F = load_obj(obj)
        self.F = [q for l in F.values() for q in l]
        s = tuple(sc.get(k, 1.0) * puff for k in "xyz")            # puff < 1 legt eine Frisur dichter an den Kopf
        self.V, self.C = [], []
        for I, W, D in self.refs:
            p = [sum(w * base.V[i][k] for i, w in zip(I, W)) + D[k] * s[k] for k in range(3)]
            self.V.append(tuple(p))
            c = [0.0] * 6
            t = sum(max(w, 0.0) for w in W) or 1.0
            for i, w in zip(I, W):
                for k, q in enumerate(base.class_of(i)):
                    c[k] += max(w, 0.0) / t * q
            self.C.append(c)

    def pieces(self):
        """Zusammenhängende Netzteile, größtes zuerst: Liste von Flächenlisten"""
        p = list(range(len(self.V)))

        def f(a):
            while p[a] != a:
                p[a] = p[p[a]]
                a = p[a]
            return a
        for q in self.F:
            for i, _ in q[1:]:
                p[f(i)] = f(q[0][0])
        G = {}
        for q in self.F:
            G.setdefault(f(q[0][0]), []).append(q)
        return sorted(G.values(), key=len, reverse=True)


def slim_arms(base, V, C, upper, lower):
    """Ärmel enger nähen: Ecken zur Armachse ziehen, am Bündchen auslaufend"""
    out = []
    for p, c in zip(V, C):
        a = c[ARM_L] + c[ARM_R]
        if a > 0.02:
            k = "l" if p[0] > 0 else "r"
            S, E, W = (base.J[k + n] for n in ("-shoulder", "-elbow", "-hand"))
            best = None
            for A, B, s0, s1 in ((S, E, upper, (upper + lower) / 2), (E, W, (upper + lower) / 2, lower)):
                d = sub(B, A)
                t = min(max(dot(sub(p, A), d) / dot(d, d), 0.0), 1.0)
                q = lerp3(A, B, t)
                l = norm(sub(p, q))
                if best is None or l < best[0]:
                    best = (l, q, s0 + (s1 - s0) * t)
            p = lerp3(best[1], p, 1.0 - (1.0 - best[2]) * a)
        out.append(p)
    return out


class Pose:
    """Aus der Baulage der Quelle in die Ruhelage der vorhandenen Armatur (Gelenke in Metern, Godot)"""

    def __init__(self, base, rig, H, spec):
        J = base.J
        self.H, self.rig = H, rig
        # erst drehen und in Meter: Boden = 0
        self.conv = lambda p: (-p[0] * 0.1, (p[1] - base.y0) * 0.1, -p[2] * 0.1)
        j = {k: self.conv(v) for k, v in J.items()}
        self.g = g = H / base.size
        chin = j["jaw"][1]
        hh = spec.get("head", 0.134) * H
        self.kh = hh / (base.size - chin)
        self.chin = chin
        self.zchin = H - hh
        nz = j["neck"][2]
        self.pivot = (0.0, chin, j["head"][2])
        T = rig
        # Die Armatur trägt die Schultergelenke auf Höhe der Schulterkuppe. Das echte Gelenk liegt darunter, sonst wirken die Schultern hochgezogen
        drop = spec.get("drop", 0.021) * H
        ys = [(0.0, 0.0), (j["l-upper-leg"][1], T["UpperLeg_L"][1]), (j["l-shoulder"][1], T["UpperArm_L"][1] - drop), (chin, self.zchin)]
        ys.append((chin + 1.0, self.zchin + self.kh))
        self.ys = ys
        self.gx = g * spec.get("wide", 1.0)
        # Arme
        self.arm, self.leg = {}, {}
        for k, m in (("l", "L"), ("r", "R")):
            sx = -1.0 if m == "L" else 1.0
            S, E, W = j[k + "-shoulder"], j[k + "-elbow"], j[k + "-hand"]
            F3 = j[k + "-finger-3-1"]
            tip = j[k + "-finger-3-4"]
            ts = self.torso(S)
            ts = (sx * max(abs(T["UpperArm_" + m][0]), abs(ts[0]) * spec.get("shoulder", 0.97)), T["UpperArm_" + m][1] - drop, T["UpperArm_" + m][2])
            dx = ts[0] - T["UpperArm_" + m][0]
            te = add(T["LowerArm_" + m], (dx + sx * spec.get("spread", 0.010), 0.0, 0.0))
            tw = add(T["Hand_" + m], (dx + sx * spec.get("spread", 0.010) * 0.2, 0.0, 0.0))
            du, dl, dh = unit(sub(E, S)), unit(sub(W, E)), unit(sub(F3, W))
            tu, tl = unit(sub(te, ts)), unit(sub(tw, te))
            th = unit((sx * -0.10, -1.0, -0.16))                  # Hand hängt leicht nach vorn und innen
            Ru = [between(du, tu)]
            Rl = Ru + [between(self._r(Ru, dl), tl)]
            Rh = Rl + [between(self._r(Rl, dh), th)]
            # Handfläche zum Schenkel: Daumenseite nach vorn, der Rest der Drehung verteilt sich auf den Unterarm
            thumb = self._r(Rh, sub(j[k + "-finger-2-1"], j[k + "-finger-5-1"]))
            thumb = unit(sub(thumb, mul(th, dot(thumb, th))))
            want = unit(sub((sx * -0.30, 0.0, -1.0), mul(th, dot((sx * -0.30, 0.0, -1.0), th))))
            tw_a = math.atan2(dot(cross(thumb, want), th), dot(thumb, want))
            L1, L2 = norm(sub(E, S)), norm(sub(W, E))
            tipl = norm(sub(tip, W)) * 1.09                        # Gelenkwürfel sitzt vor der Fingerkuppe
            self.arm[m] = dict(S=S, E=E, W=W, ts=ts, te=te, tw=tw, du=du, dl=dl, dh=dh, tu=tu, tl=tl, th=th, Ru=Ru, Rl=Rl, Rh=Rh, tw_a=tw_a,
                               ru=norm(sub(te, ts)) / (L1 * g), rl=norm(sub(tw, te)) / (L2 * g), L2=L2, gh=spec.get("hand", 0.108) * H / tipl,
                               ne=unit(add(du, dl)), nw=unit(add(dl, dh)), move=sub(ts, self.torso(S)))
            # Beine
            Hp, K, A, B1 = j[k + "-upper-leg"], j[k + "-knee"], j[k + "-ankle"], j[k + "-foot-2"]
            hp = self.torso(Hp)
            tp = (sx * max(abs(T["UpperLeg_" + m][0]), abs(hp[0]) * 0.96), T["UpperLeg_" + m][1], hp[2])
            ta = (T["Foot_" + m][0] * 1.06, T["Foot_" + m][1], 0.0)
            tk = (tp[0] * 0.45 + ta[0] * 0.55, T["LowerLeg_" + m][1], -0.004)
            du, dl = unit(sub(K, Hp)), unit(sub(A, K))
            Ru = [between(du, unit(sub(tk, tp)))]
            Rl = Ru + [between(self._r(Ru, dl), unit(sub(ta, tk)))]
            f = sub(B1, A)
            yaw = math.atan2(f[0], -f[2])
            wantyaw = sx * math.radians(7.0)
            self.leg[m] = dict(S=Hp, E=K, W=A, ts=tp, te=tk, tw=ta, du=du, dl=dl, tu=unit(sub(tk, tp)), tl=unit(sub(ta, tk)), Ru=Ru, Rl=Rl,
                               Rh=[((0.0, 1.0, 0.0), -(wantyaw - yaw))], ru=norm(sub(tk, tp)) / (norm(sub(K, Hp)) * g), rl=norm(sub(ta, tk)) / (norm(sub(A, K)) * g),
                               gh=ta[1] / A[1], ne=unit(add(du, dl)), nw=(0.0, -1.0, 0.0), move=sub(tp, self.torso(Hp)))
        self.J = {"neck": j["neck"], "head": j["head"]}
        zz = T
        self.nodes = [(zz["Hips"][1] - 0.02, "Hips"), (zz["Spine1"][1] + 0.02, "Spine1"), (zz["Spine2"][1] + 0.03, "Spine2"), (zz["Chest"][1] + 0.05, "Chest"),
                      (zz["Neck"][1] - 0.012, "Chest"), (zz["Neck"][1] + 0.030, "Neck"), (self.zchin + 0.012, "Neck"), (self.zchin + 0.050, "Head")]

    @staticmethod
    def _r(R, v):
        for k, a in R:
            v = rot(v, k, a)
        return v

    def _y(self, y):
        ys = self.ys
        for (a, b), (c, d) in zip(ys, ys[1:]):
            if y <= c:
                return b + (y - a) * (d - b) / (c - a)
        return ys[-1][1]

    def torso(self, p):
        """Rumpf und Kopf: Höhen stückweise auf die Gelenkhöhen, über 8 cm weich; der Kopf behält seine Form"""
        y = sum(self._y(p[1] + d) for d in (-0.04, -0.02, 0.0, 0.02, 0.04)) / 5.0
        a = (p[0] * self.gx, y, p[2] * self.gx)
        h = smooth(p[1] - (p[2] - self.pivot[2]) * -0.25, self.chin - 0.045, self.chin + 0.035)
        if h <= 0.0:
            return a
        q = (p[0] * self.kh, self.zchin + (p[1] - self.chin) * self.kh, self.pivot[2] * self.gx + (p[2] - self.pivot[2]) * self.kh)
        return lerp3(a, q, h)

    def limb(self, L, p, arm):
        """Anteile und Lagen entlang Arm oder Bein: [(Anteil, Lage)] für Ansatz, oberes, unteres Glied, Hand/Fuß"""
        e = dot(sub(p, L["E"]), L["ne"])
        w = dot(sub(p, L["W"]), L["nw"])
        c = dot(sub(p, L["S"]), L["du"])
        wu = smooth(c, -0.075, 0.060) if arm else smooth(c, -0.09, 0.07)
        wl = smooth(e, -0.040, 0.040) if arm else smooth(e, -0.055, 0.055)
        wh = smooth(w, -0.022, 0.016) if arm else smooth(w, -0.035, 0.010)
        g = self.g

        def seg(S, T, R, d, r, s, twist=0.0, k=None):
            q = sub(p, S)
            q = mul(add(q, mul(d, dot(q, d) * (r - 1.0))), s)
            q = self._r(R, q)
            if twist:
                q = rot(q, k, twist)
            return add(T, q)
        out = [(1.0 - wu, add(self.torso(p), L["move"])), (wu * (1.0 - wl), seg(L["S"], L["ts"], L["Ru"], L["du"], L["ru"], g))]
        tw = L.get("tw_a", 0.0)
        t = min(max(dot(sub(p, L["E"]), L["dl"]) / norm(sub(L["W"], L["E"])), 0.0), 1.0)
        out.append((wu * wl * (1.0 - wh), seg(L["E"], L["te"], L["Rl"], L["dl"], L["rl"], g, tw * t, L["tl"])))
        out.append((wu * wl * wh, seg(L["W"], L["tw"], L["Rh"], (0.0, 1.0, 0.0), 1.0, L["gh"], tw, L.get("th", (0.0, 1.0, 0.0)))))
        return out

    def place(self, p, c):
        """Quellpunkt p (dm) mit Klassenanteilen c: (Ort in m, {Knochen: Gewicht})"""
        p = self.conv(p)
        q = self.torso(p)
        o = mul(q, c[TORSO])
        W = {}
        if c[TORSO] > 0.0:
            y = q[1]
            n = self.nodes
            i = min(max(bisect.bisect([z for z, _ in n], y), 1), len(n) - 1)
            t = min(max((y - n[i - 1][0]) / (n[i][0] - n[i - 1][0]), 0.0), 1.0)
            for b, v in ((n[i - 1][1], 1.0 - t), (n[i][1], t)):
                W[b] = W.get(b, 0.0) + v * c[TORSO]
        for k, m, D, N in ((ARM_L, "L", self.arm, ("Shoulder_L", "UpperArm_L", "LowerArm_L", "Hand_L")), (ARM_R, "R", self.arm, ("Shoulder_R", "UpperArm_R", "LowerArm_R", "Hand_R")),
                           (LEG_L, "L", self.leg, ("Hips", "UpperLeg_L", "LowerLeg_L", "Foot_L")), (LEG_R, "R", self.leg, ("Hips", "UpperLeg_R", "LowerLeg_R", "Foot_R"))):
            if c[k] <= 1e-4:
                continue
            for (w, r), b in zip(self.limb(D[m], p, k in (ARM_L, ARM_R)), N):
                if w > 0.0:
                    o = add(o, mul(r, w * c[k]))
                    W[b] = W.get(b, 0.0) + w * c[k]
        l = sorted(W.items(), key=lambda z: -z[1])[:4]
        s = sum(v for _, v in l)
        return o, {b: v / s for b, v in l if v / s > 0.004}
