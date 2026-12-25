"""Lenkrad und Mantelrohr des Cockpits als weich verschmolzene Körper (Distanzfelder aus peds_field.py).

Wird von cars_cockpit.py aufgerufen und ersetzt die Kastenteile aus interior_build.py. Knoten, Materialnamen, Drehachse
und Kranzmaße bleiben gleich. Radsystem: x rechts, y oben in der Radebene, z entlang der Lenksäule zum Fahrer.
"""
import math

import bmesh
import bpy
import numpy as np

from peds_field import Field, cone, ell, rbox, sm, smin

R, ZC = 0.185, 0.035                       # Kranzradius und Kranzmitte wie in interior_build.py


def outline(p, w, h, n=3.4):
    """Abstand zum Umriss der Prallplatte: oben breit, unten schmaler"""
    y = p[:, 1] + 0.004
    ww = w * (1.0 - 0.16 * sm(0.0, -0.055, y))
    q = (np.abs(p[:, 0]) / ww) ** n + (np.abs(y) / h) ** n
    return (q ** (1.0 / n) - 1.0) * min(w, h)


def rim():
    nu, nv = 96, 14
    V, N, T = [], [], []
    for i in range(nu):
        a = 2 * math.pi * i / nu
        # Daumenmulden: oberhalb der Speichen dicker, unten leicht abgeflacht
        t = sum(math.exp(-((math.atan2(math.sin(a - b), math.cos(a - b))) / 0.26) ** 2) for b in (0.42, math.pi - 0.42))
        rx, rz = 0.0150 + 0.0030 * t, 0.0175 + 0.0032 * t
        for j in range(nv):
            b = 2 * math.pi * j / nv
            c, s = math.cos(b), math.sin(b)
            rr = R + rx * c
            V.append((rr * math.cos(a), rr * math.sin(a), ZC + rz * s))
            n = np.array([c / rx * math.cos(a), c / rx * math.sin(a), s / rz])
            N.append(n / np.linalg.norm(n))
    for i in range(nu):
        for j in range(nv):
            a, b, c, d = i * nv + j, ((i + 1) % nu) * nv + j, ((i + 1) % nu) * nv + (j + 1) % nv, i * nv + (j + 1) % nv
            T += [(a, b, c), (a, c, d)]
    return np.array(V), np.array(N), np.array(T)


def parts():
    out = [(*rim(), "WheelLeather")]
    # Prallplatte: gewölbtes Kissen mit umlaufender Fuge und einem angedeuteten Rund ohne Zeichen
    F = Field((-0.10, -0.09, -0.01), (0.10, 0.08, 0.075), 0.0022)
    F.add(rbox((0, -0.004, 0.026), (0.073, 0.055, 0.021), 0.018))
    F.add(ell((0, -0.002, 0.034), (0.070, 0.054, 0.024)), 0.012)
    F.f = np.maximum(F.f, outline(np.stack(np.meshgrid(*F.ax, indexing="ij"), -1).reshape(-1, 3), 0.071, 0.053).reshape(F.f.shape)).astype(np.float32)
    F.displace(lambda p: -0.0012 * np.exp(-((np.hypot(p[:, 0], p[:, 1] - 0.002) - 0.021) / 0.0011) ** 2) * (p[:, 2] > 0.04), 0.01)
    F.displace(lambda p: -0.0010 * np.exp(-((p[:, 1] + 0.036 - 6.0 * p[:, 0] ** 2) / 0.0010) ** 2) * (p[:, 2] > 0.035) * (np.abs(p[:, 0]) < 0.05), 0.01)
    out.append((*F.mesh(5200), "DashSoft"))
    # Speichen: laufen breit aus dem Nabenkörper und verschmelzen mit der Kranzhülle
    G = Field((-0.19, -0.19, -0.015), (0.19, 0.07, 0.065), 0.0026)
    G.add(rbox((0, -0.006, 0.013), (0.074, 0.056, 0.018), 0.016))
    for s in (-1, 1):
        G.add(rbox((s * 0.122, 0.012, 0.0255), (0.056, 0.0225, 0.0095), 0.009, ("y", s * 0.10)), 0.024)
        G.add(cone((s * 0.150, 0.010, 0.030), (s * 0.176, 0.014, ZC), 0.013, 0.015), 0.012)
        G.add(cone((s * 0.020, -0.055, 0.020), (s * 0.034, -0.172, ZC - 0.001), 0.0085, 0.0080, (1.5, 1.0)), 0.018)
    G.f = np.maximum(G.f, -(outline(np.stack(np.meshgrid(*G.ax, indexing="ij"), -1).reshape(-1, 3), 0.0725, 0.0545).reshape(G.f.shape) + np.where(G.ax[2] > 0.024, 0.0, 1.0)[None, None, :])).astype(np.float32)
    # Mulden für die Tastenfelder
    for s in (-1, 1):
        G.cut(rbox((s * 0.112, 0.013, 0.0385), (0.0275, 0.0165, 0.0045), 0.004, ("y", s * 0.10)), 0.0015)
    keep = lambda p: np.hypot(p[:, 0], p[:, 1]) < R - 0.004
    out.append((*G.mesh(6400, keep), "Plastic"))
    for s in (-1, 1):
        H = Field((min(s * 0.075, s * 0.15), -0.012, 0.02), (max(s * 0.075, s * 0.15), 0.038, 0.055), 0.0012)
        H.add(rbox((s * 0.112, 0.013, 0.0325), (0.0272, 0.0162, 0.0030), 0.0025, ("y", s * 0.10)))
        out.append((*H.mesh(500), "PianoBlack"))
        B = H.like()
        for dx, dy in ((-0.0165, 0.0065), (-0.0165, -0.0065), (0.0165, 0.0065), (0.0165, -0.0065)):
            B.add(rbox((s * 0.112 + dx, 0.013 + dy, 0.0352 + dx * s * -0.1), (0.0082, 0.0052, 0.0022), 0.0018, ("y", s * 0.10)))
        out.append((*B.mesh(1100), "ButtonGrey"))
        W = H.like()
        W.add(ell((s * 0.112, 0.013, 0.0325), (0.0052, 0.0125, 0.0082)))
        W.displace(lambda p: 0.0004 * np.sin(p[:, 1] * 3600.0), 0.004)
        out.append((*W.mesh(800), "TrimAlu"))
    # schmale Zierspange auf den unteren Speichen
    for s in (-1, 1):
        Z = Field((min(s * 0.012, s * 0.048), -0.17, 0.02), (max(s * 0.012, s * 0.048), -0.07, 0.055), 0.0014)
        Z.add(cone((s * 0.0235, -0.082, 0.0290), (s * 0.0325, -0.158, 0.0405), 0.0034, 0.0030, (1.7, 1.0)))
        out.append((*Z.mesh(500), "TrimAlu"))
    return out


def column():
    """Mantelrohr im Radsystem: nach vorn breiter werdende Schale mit Teilungsfuge und Zündschlossmulde"""
    F = Field((-0.085, -0.09, -0.24), (0.085, 0.075, 0.005), 0.0036)
    F.add(rbox((0, -0.012, -0.075), (0.050, 0.043, 0.072), 0.032))
    F.add(rbox((0, -0.020, -0.170), (0.056, 0.050, 0.072), 0.036), 0.03)
    F.displace(lambda p: -0.0016 * np.exp(-((p[:, 1] + 0.014) / 0.0016) ** 2) * (np.abs(p[:, 0]) > 0.03), 0.012)
    F.cut(cone((0, -0.004, 0.02), (0, -0.004, -0.020), 0.040, 0.034), 0.004)
    return (*F.mesh(3200), "Plastic")


def hood(x0, x1, y0, y1, top):
    """Hutze über den Instrumenten als weich gerollte Schale. Die alte war ein Blech mit eckig abgeschnittenen Enden, die
    vor der Kante des Armaturenbretts in der Luft standen. Hier weicht die Lippe zu den Seiten hin zurück und taucht ein."""
    F = Field((x0 - 0.012, y0 - 0.012, top - 0.075), (x1 + 0.012, y1 + 0.006, top + 0.055), 0.0036)
    X, Y, Z = np.meshgrid(*F.ax, indexing="ij")
    a = np.sqrt(np.sin(np.pi * np.clip((X - x0) / (x1 - x0), 0.0, 1.0)))
    lip = y0 + 0.105 * (1.0 - a) ** 1.4
    t = np.clip((Y - y0 - 0.13) / (y1 - y0 - 0.13), 0.0, 1.0)
    hh = 0.05 * (0.5 + 0.5 * np.cos(np.pi * t))
    zt = top - 0.012 - 0.036 + (hh + 0.036) * a - 0.010 * np.exp(-np.maximum(Y - lip, 0.0) / 0.012)
    zt = zt - 0.0013 * np.exp(-((Y - lip - 0.022) / 0.0016) ** 2)          # Naht hinter der Lippe
    slab = np.abs(Z - zt + 0.0075) - 0.0075
    F.f = (-smin(-slab, -(lip - Y), 0.012)).astype(np.float32)
    F.f = np.maximum(F.f, np.maximum(np.maximum(x0 - X, X - x1), Y - y1)).astype(np.float32)
    return (*F.mesh(5200), "DashSoft")


def old_hood(bm, me):
    """Zusammenhängende Schale der alten Hutze: über der Fahrerseite, rund 47 cm breit und 39 cm tief"""
    idx = {i for i, m in enumerate(me.materials) if m.name.split(".")[0] == "DashSoft"}
    todo = {f for f in bm.faces if f.material_index in idx}
    # Der Export trennt Ecken an harten Kanten: Zusammenhang über den Ort statt über gemeinsame Ecken suchen
    at = {}
    for f in todo:
        for v in f.verts:
            at.setdefault(tuple(round(c, 4) for c in v.co), []).append(f)
    while todo:
        st, isl = [todo.pop()], []
        while st:
            f = st.pop()
            isl.append(f)
            for v in f.verts:
                for g in at[tuple(round(c, 4) for c in v.co)]:
                    if g in todo:
                        todo.discard(g)
                        st.append(g)
        q = np.array([tuple(v.co) for f in isl for v in f.verts])
        lo, hi = q.min(0), q.max(0)
        d = hi - lo
        if 0.44 < d[0] < 0.52 and 0.34 < d[1] < 0.45 and d[2] < 0.12:
            return isl, lo, hi
    return [], None, None


def to_object(name, ps, mats):
    V = np.concatenate([p[0] for p in ps])
    N = np.concatenate([p[1] for p in ps])
    o, T, M = 0, [], []
    for p in ps:
        t = p[2]
        fn = np.cross(p[0][t[:, 1]] - p[0][t[:, 0]], p[0][t[:, 2]] - p[0][t[:, 0]])
        fl = (fn * p[1][t].sum(1)).sum(1) < 0
        t = np.where(fl[:, None], t[:, ::-1], t)
        T.append(t + o)
        M += [p[3]] * len(t)
        o += len(p[0])
    T = np.concatenate(T)
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in V], [], [tuple(int(i) for i in t) for t in T])
    used = []
    for m in M:
        if m not in used:
            used.append(m)
    for m in used:
        me.materials.append(mats[m])
    me.polygons.foreach_set("material_index", np.array([used.index(m) for m in M], np.int32))
    me.polygons.foreach_set("use_smooth", np.ones(len(T), bool))
    me.uv_layers.new(name="UVMap")
    me.update()
    me.normals_split_custom_set_from_vertices([tuple(n / max(np.linalg.norm(n), 1e-9)) for n in N])
    return bpy.data.objects.new(name, me)


def rebuild():
    """Lenkrad ersetzen und das alte Mantelrohr aus dem festen Teil herauslösen"""
    wheel, ck = bpy.data.objects["SteeringWheel"], bpy.data.objects["Cockpit"]
    mats = {m.name.split(".")[0]: m for m in bpy.data.materials}
    new = to_object("Rad", parts(), mats)
    old = wheel.data
    wheel.data = new.data
    bpy.data.objects.remove(new)
    bpy.data.meshes.remove(old)
    inv = wheel.matrix_world.inverted() @ ck.matrix_world
    bm = bmesh.new()
    bm.from_mesh(ck.data)
    idx = {i for i, m in enumerate(ck.data.materials) if m.name.split(".")[0] == "Plastic"}
    drop = []
    for f in bm.faces:
        if f.material_index in idx:
            q = [inv @ v.co for v in f.verts]
            if all(abs(p.x) < 0.062 and -0.075 < p.y < 0.045 and -0.25 < p.z < 0.024 for p in q):
                drop.append(f)
    bmesh.ops.delete(bm, geom=drop, context="FACES")
    isl, lo, hi = old_hood(bm, ck.data)
    extra = []
    if isl:
        bmesh.ops.delete(bm, geom=isl, context="FACES")
        h = to_object("Hutze", [hood(lo[0], hi[0], lo[1], hi[1], hi[2] - 0.038)], mats)
        h.matrix_world = ck.matrix_world
        extra.append(h)
        print("[cockpit] Hutze ersetzt: %d Flächen, von %s bis %s" % (len(isl), lo.round(3), hi.round(3)))
    bm.to_mesh(ck.data)
    bm.free()
    co = to_object("Rohr", [column()], mats)
    bpy.context.scene.collection.objects.link(co)
    co.matrix_world = wheel.matrix_world
    bpy.ops.object.select_all(action="DESELECT")
    co.select_set(True)
    for h in extra:
        bpy.context.scene.collection.objects.link(h)
        h.select_set(True)
    ck.select_set(True)
    bpy.context.view_layer.objects.active = ck
    bpy.ops.object.join()
    # Tasten dunkelgrau statt hellgrau: helle Klötze wirkten wie Platzhalter
    b = next(n for n in mats["ButtonGrey"].node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (0.030, 0.030, 0.032, 1.0)
    print("[cockpit] Lenkrad %d Dreiecke, Mantelrohr ersetzt (%d Flächen entfernt)" % (len(wheel.data.polygons), len(drop)))
