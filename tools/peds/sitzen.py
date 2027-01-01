"""Sitzhaltungen der Fußgängerfiguren für Fahrgäste in Bahn, Bus und Bergbahn (reines Python 3).

Rechnet je Figur aus godot/assets/models/peds und je Haltung die Drehungen aller Gelenke und schreibt sie nach
godot/assets/models/peds/sitzen.json. scripts/fahrgaeste.gd stellt das Skelett damit einmal ein, eine Bewegung gibt es nicht.
Nullpunkt ist die Mitte der Sitzfläche unter den Hüftgelenken, Blick nach -z, der Boden liegt 0,45 m tiefer.

  python3 tools/peds/sitzen.py            schreiben
  python3 tools/peds/sitzen.py bild.png   zusätzlich alle Figuren zeichnen (braucht numpy und Pillow)
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "bikes"))
import haltung as H  # noqa: E402
from haltung import add, dot, gelenk, mm, mt, mul, mv, norm, quat, rx, ry, rz, sub, unit  # noqa: E402

# ohne frau2, frau4, kind2 und seniorin: Ihre Röcke hängen starr an Hüfte und Beinen und stehen im Sitzen ab
FIGUREN = ["frau1", "frau3", "frau5", "frau6", "mann1", "mann2", "mann3", "mann4", "mann5", "kind1", "senior"]
BODEN = -0.45
GESAESS = 0.088                  # Hüftgelenk über der Sitzfläche, das Polster gibt etwas nach

# Die letzte Haltung gehört dem Fahrer: griff = Hände am Lenkrad als feste Orte (seitlich, hoch, vor der Sitzmitte).
# lehne = Rumpf nach hinten (Grad), knie = halber Abstand der Knie, fuss = halber Abstand der Füße und Fußlage vor dem Knie,
# hand = Ziel je Hand: (seitlich, Anteil des Oberschenkels nach vorn, Höhe über dem Oberschenkel), kopf = (nicken, drehen, neigen)
HALTUNGEN = {
    "ruhig": dict(lehne=11, knie=0.125, fuss=(0.125, -0.02), hand=((0.118, 0.66, 0.005), (0.118, 0.66, 0.005)), kopf=(-3, 0, 0)),
    "schoss": dict(lehne=13, knie=0.095, fuss=(0.090, 0.05), hand=((0.030, 0.42, 0.018), (0.040, 0.46, 0.050)), kopf=(-5, 24, 2)),
    "gekreuzt": dict(lehne=16, knie=0.130, fuss=(-0.050, 0.11), hand=((0.020, 0.36, 0.030), (0.110, 0.58, 0.005)), kopf=(-17, -6, -3)),
    "aufrecht": dict(lehne=5, knie=0.110, fuss=(0.115, -0.07), hand=((0.100, 0.52, 0.008), (0.045, 0.50, 0.022)), kopf=(1, -28, 0)),
    "fahrer": dict(lehne=4, knie=0.170, fuss=(0.150, 0.06), hand=(), griff=(0.185, 0.175, -0.47), kopf=(-4, 0, 0)),
}


def bogen(a, b):
    """Kürzeste Drehung von Richtung a nach b"""
    a, b = unit(a), unit(b)
    v, c = H.cross(a, b), dot(a, b)
    if c < -0.9999:
        return rx(180.0)
    k = 1.0 / (1.0 + c)
    x, y, z = v
    return ((1 - k * (y * y + z * z), k * x * y - z, k * x * z + y), (k * x * y + z, 1 - k * (x * x + z * z), k * y * z - x), (k * x * z - y, k * y * z + x, 1 - k * (x * x + y * y)))


def um(u, grad):
    """Drehung um die Achse u"""
    x, y, z = unit(u)
    c, s = math.cos(math.radians(grad)), math.sin(math.radians(grad))
    t = 1 - c
    return ((t * x * x + c, t * x * y - s * z, t * x * z + s * y), (t * x * y + s * z, t * y * y + c, t * y * z - s * x), (t * x * z - s * y, t * y * z + s * x, t * z * z + c))


def hand_legen(f, Q, P, sd, s, a, hg, finger):
    """Arm von der Schulter a zum Handgelenk hg, Handfläche nach unten, Finger nach finger"""
    J, o, u, k = f.J, "UpperArm_" + sd, "LowerArm_" + sd, "Hand_" + sd
    ell, fehl = gelenk(a, hg, f.arm[0], f.arm[1], (s * 0.55, -0.45, 1.0))
    if fehl > 0:
        hg = add(a, mul(unit(sub(hg, a)), 0.9995 * (f.arm[0] + f.arm[1])))
    Q[o] = bogen(sub(J[u], J[o]), sub(ell, a))
    v = sub(hg, ell)
    M = bogen(sub(J[k], J[u]), v)
    # Handfläche nach unten drehen, den Unterarm zur Hälfte mit
    q = f.hand[sd]
    R = mt((finger, H.ortho((0.0, -1.0, 0.0), finger), H.cross(finger, H.ortho((0.0, -1.0, 0.0), finger))))
    R0 = mt((q["f"], q["n"], H.cross(q["f"], q["n"])))
    Q[k] = mm(R, mt(R0))
    n1 = mv(M, q["n"])
    ax = unit(v)
    a1, a2 = H.ortho(n1, ax), H.ortho(mv(Q[k], q["n"]), ax)
    w = math.degrees(math.atan2(dot(H.cross(a1, a2), ax), dot(a1, a2)))
    Q[u] = mm(um(ax, w * 0.5), M)
    P[u], P[k] = ell, hg


def setzen(f, h):
    """Figur f in Haltung h -> ({Gelenk: Drehung gegen die Ruhelage}, {Gelenk: Ort})"""
    J, Q, P = f.J, {}, {}
    lehne = h["lehne"]
    P["Hips"] = add((0.0, GESAESS, 0.0), sub(J["Hips"], mul(add(J["UpperLeg_L"], J["UpperLeg_R"]), 0.5)))
    for n, a in (("Hips", 1.15), ("Spine1", 1.25), ("Spine2", 1.0), ("Chest", 0.75), ("Shoulder_L", 0.75), ("Shoulder_R", 0.75)):
        Q[n] = rx(lehne * a)
    nick, dreh, neig = h["kopf"]
    Q["Neck"] = mm(ry(dreh * 0.4), mm(rz(neig * 0.5), rx(lehne * 0.3 + nick * 0.5)))
    Q["Head"] = mm(ry(dreh), mm(rz(neig), rx(nick)))

    def ort(n):
        if n not in P:
            v = f.parent[n]
            P[n] = add(ort(v), mv(Q[v], sub(J[n], J[v])))
        return P[n]

    bein, arm = f.leg, f.arm
    for i, (sd, s) in enumerate((("L", -1.0), ("R", 1.0))):
        o, u, k = "UpperLeg_" + sd, "LowerLeg_" + sd, "Foot_" + sd
        a = ort(o)
        fx, fz = h["fuss"]
        knoechel = J[k][1]
        # Kinder reichen nicht bis zum Boden: Dann hängen die Unterschenkel
        knie_y = max(min(BODEN + knoechel + bein[1] * 0.995, a[1] + 0.035), a[1] - 0.03)
        dx = s * h["knie"] - a[0]
        dz = math.sqrt(max(bein[0] ** 2 - (knie_y - a[1]) ** 2 - dx * dx, 0.01))
        knie = (s * h["knie"], knie_y, a[2] - dz)
        ziel = (s * fx, max(BODEN + knoechel, knie_y - bein[1] * 0.999), knie[2] - fz - (0.07 * i if fx < 0 else 0.0))
        r = sub(ziel, knie)
        ziel = add(knie, mul(unit(r), bein[1]))
        Q[o] = bogen(sub(J[u], J[o]), sub(knie, a))
        Q[u] = bogen(sub(J[k], J[u]), sub(ziel, knie))
        P[u], P[k] = knie, ziel
        Q[k] = mm(ry(-s * 7.0), rx(-14.0 if ziel[1] > BODEN + knoechel + 0.03 else 0.0))      # frei hängende Füße zeigen etwas nach unten
    for i, (sd, s) in enumerate((("L", -1.0), ("R", 1.0))):
        o, u, k = "UpperArm_" + sd, "LowerArm_" + sd, "Hand_" + sd
        a = ort(o)
        if "griff" in h:
            g = h["griff"]
            hand_legen(f, Q, P, sd, s, a, (s * g[0], g[1], g[2]), unit((-s * 0.30, 0.10, -1.0)))
            continue
        hx, hz, hy = h["hand"][i]
        ob, kn = P["UpperLeg_" + sd], P["LowerLeg_" + sd]
        # Handfläche liegt auf dem Oberschenkel, das Handgelenk also etwas höher und weiter hinten
        auf = add(ob, mul(sub(kn, ob), hz))
        ziel = (s * hx, auf[1] + 0.098 * min(1.0, bein[0] / 0.42) + hy, auf[2])
        innen = 1.0 if hx < 0.08 else 0.0
        finger = unit((-s * (0.75 if innen else 0.10), -0.16, -1.0 if not innen else -0.62))
        hg = sub(ziel, mul(finger, 0.085 * min(1.0, arm[1] / 0.25)))
        hand_legen(f, Q, P, sd, s, a, hg, finger)
    for n in f.names:
        ort(n)
    return Q, P


def lokal(f, Q, P):
    """Drehungen im Achsenkreuz des jeweils oberen Gelenks, dazu die Lage der Hüfte"""
    G = {n: mm(Q[n], f.R[n]) for n in f.names}
    return {n: [round(x, 5) for x in quat(mm(mt(G[f.parent[n]]), G[n]) if f.parent[n] else G[n])] for n in f.names}


def extras(f):
    return next(n["extras"] for n in f.g.j["nodes"] if n.get("name") == "Armature")


def teil(f, v):
    return int(v[3][0] + 0.5) if "skin" in extras(f) else int(v[2][0] * 8.0)


def ablegen(f, v):
    """Taschen und Rucksäcke legt man im Sitzen ab, Schals und Mützen bleiben. Dieselbe Regel steht in ped.gdshader und ped_real.gdshader"""
    z = v[0][1] / extras(f)["height"]
    return "skin" in extras(f) or z < 0.66 or (extras(f)["cut"] != 4 and z < 0.90)


def zeichnen(pfad, alle):
    """Bildkontrolle: je Figur und Haltung schräg von vorn und von der Seite"""
    import numpy as np
    from PIL import Image
    FARBE = {0: (205, 150, 125), 1: (60, 45, 35), 2: (70, 95, 140), 3: (60, 62, 75), 4: (35, 32, 30), 5: (120, 80, 50), 6: (240, 240, 240), 7: (190, 190, 185)}
    W, HO = 250, 330
    bild = np.full((HO * len(alle), W * 2 * len(HALTUNGEN), 3), 226, np.uint8)
    for zeile, f in enumerate(alle):
        teile = []
        for _m, V, I in f.mesh(min(1, len(f.g.j["meshes"]) - 1)):
            T = [teil(f, v) for v in V]
            teile.append((np.array([v[0] if t != 5 or not ablegen(f, v) else (0.0, 1.1, 0.0) for t, v in zip(T, V)]), np.array(T),
                          [[(f.names.index(b), w) for b, w in v[4].items()] for v in V], np.array(I).reshape(-1, 3)))
        for sp, h in enumerate(HALTUNGEN.values()):
            Q, P = setzen(f, h)
            M = np.array([Q[n] for n in f.names])
            A = np.array([f.J[n] for n in f.names])
            B = np.array([P[n] for n in f.names])
            for an, gier in enumerate((35.0, 90.0)):
                R = np.array(mm(rx(8.0), ry(180.0 + gier)))
                tief = np.full((HO, W), -1e9)
                aus = np.full((HO, W, 3), 226, np.uint8)
                # Sitz, Lehne und Boden als Anhalt
                for y0, z0, z1, hell in ((0.0, 0.14, -0.30, 170), (BODEN, 0.3, -0.75, 200)):
                    g = [(x, y0, z) for x in np.linspace(-0.22, 0.22, 90) for z in np.linspace(z0, z1, 160)]
                    punkte(np, aus, tief, np.array(g) @ R.T, hell, W, HO)
                g = [(x, y, 0.15 + 0.10 * y) for x in np.linspace(-0.22, 0.22, 90) for y in np.linspace(0.0, 0.6, 200)]
                punkte(np, aus, tief, np.array(g) @ R.T, 185, W, HO)
                for V, T, G, I in teile:
                    X = np.zeros_like(V)
                    for i, g in enumerate(G):
                        for b, w in g:
                            X[i] += w * (M[b] @ (V[i] - A[b]) + B[b])
                    X = X @ R.T
                    flaeche(np, aus, tief, X, T, I, FARBE, W, HO)
                bild[zeile * HO:(zeile + 1) * HO, (sp * 2 + an) * W:(sp * 2 + an + 1) * W] = aus
    Image.fromarray(bild).save(pfad)


MASS = 215.0


def punkte(np, aus, tief, X, hell, W, HO):
    u, v = (W * 0.5 + X[:, 0] * MASS).astype(int), (HO * 0.60 - X[:, 1] * MASS).astype(int)
    for a, b, z in zip(u, v, X[:, 2]):
        if 0 <= a < W and 0 <= b < HO and z > tief[b, a]:
            tief[b, a] = z
            aus[b, a] = hell


def flaeche(np, aus, tief, X, T, I, FARBE, W, HO):
    U = np.stack([W * 0.5 + X[:, 0] * MASS, HO * 0.60 - X[:, 1] * MASS], 1)
    L = np.array(unit((0.4, 0.8, 0.7)))
    for a, b, c in I:
        n = np.cross(X[b] - X[a], X[c] - X[a])
        l = np.linalg.norm(n)
        if l < 1e-12:
            continue
        hell = 0.45 + 0.55 * abs(float(n @ L) / l)
        p = U[[a, b, c]]
        x0, x1 = max(int(p[:, 0].min()), 0), min(int(p[:, 0].max()) + 1, W - 1)
        y0, y1 = max(int(p[:, 1].min()), 0), min(int(p[:, 1].max()) + 1, HO - 1)
        d = (p[1, 0] - p[0, 0]) * (p[2, 1] - p[0, 1]) - (p[2, 0] - p[0, 0]) * (p[1, 1] - p[0, 1])
        if abs(d) < 1e-9 or x1 < x0 or y1 < y0:
            continue
        gx, gy = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1))
        w1 = ((gx - p[0, 0]) * (p[2, 1] - p[0, 1]) - (p[2, 0] - p[0, 0]) * (gy - p[0, 1])) / d
        w2 = ((p[1, 0] - p[0, 0]) * (gy - p[0, 1]) - (gx - p[0, 0]) * (p[1, 1] - p[0, 1])) / d
        z = X[a, 2] + w1 * (X[b, 2] - X[a, 2]) + w2 * (X[c, 2] - X[a, 2])
        m = (w1 >= -0.02) & (w2 >= -0.02) & (w1 + w2 <= 1.02) & (z > tief[y0:y1 + 1, x0:x1 + 1])
        tief[y0:y1 + 1, x0:x1 + 1][m] = z[m]
        aus[y0:y1 + 1, x0:x1 + 1][m] = [int(k * hell) for k in FARBE.get(int(T[a]), (255, 0, 255))]


def main():
    wer = [a for a in sys.argv[1:] if not a.endswith(".png")] or FIGUREN
    alle = [H.Figur(n) for n in wer]
    aus = {"haltungen": list(HALTUNGEN), "figuren": {}}
    for f in alle:
        e = []
        for h in HALTUNGEN.values():
            Q, P = setzen(f, h)
            e.append({"hip": [round(x, 4) for x in P["Hips"]], "q": lokal(f, Q, P)})
        aus["figuren"]["ped_" + f.name] = e
    if wer == FIGUREN:
        with open(os.path.join(H.PEDS, "sitzen.json"), "w") as d:
            json.dump(aus, d, separators=(",", ":"))
            d.write("\n")
    for p in sys.argv[1:]:
        if p.endswith(".png"):
            zeichnen(p, alle)


if __name__ == "__main__":
    main()
