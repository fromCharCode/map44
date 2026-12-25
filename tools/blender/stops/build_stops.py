"""DVB-Haltestellenausstattung (Dresden), prozedural und maßstäblich.

Ausgaben (godot/assets/models/stops/):
  dvb_mast.glb          H-Mast (Rundrohr Ø 76 mm, 3,40 m) mit Schildfahne der aktuellen Generation (weißer Kopf,
                        gelber Schwung, Zeichen 224), modular: Knoten Head (Kopf + Namensfeld), LineRow (eine
                        Linienzeile, im Spiel je Linie duplizieren), Footer (Fußzeile DVB/VVO), Timetable (A4-Kasten)
  dfi_small.glb         LED-Anzeigemodul für die Fahne (wird zwischen Linienzeilen und Fußzeile eingesetzt)
  dfi_large.glb         große Abfahrtstafel am L-Mast („Galgen“), doppelseitig, Uhrfeld
  wall_shelter.glb      Wartehalle Wall/JCDecaux W1 (Flachdach-Glashalle 4,0 x 1,5 m)
  wall_shelter_long.glb dieselbe in 6,0 m
  ticket_machine.glb    Fahrkartenautomat (gelb, graue Front mit Bildschirm)
  platform_rail.glb     Schutzgitter-Segment (2 m Raster) wie an Dresdner Haltestelleninseln
  stop_bin.glb          Edelstahl-Abfallbehälter mit schrägem Deckel (Tram-Bahnsteige)
  stop_bin_city.glb     Stadtreinigungs-Behälter grau mit orangem Deckel
  MANIFEST.json         Anker (Godot-Koordinaten + Normale), Flächengrößen, Zeilenraster, Fußabdruck je Modell

Konventionen: Meter, Ursprung am Fußpunkt (Boden), Vorderseite (Gleis/Fahrbahn) = Blender +Y = Godot -Z.
Leerknoten Anchor_*: lokale Godot +Z = Blickrichtung (Flächennormale), lokale +Y = oben (passt für Label3D).
Maße/Farben: data/research/dvb_haltestellen.md (Fotos Wikimedia Commons nur zur Analyse). Keine fremden Modelle
oder Texturen; Texturen von make_stop_textures.py (selbst gezeichnet).

Aufruf: flatpak run --filesystem=host org.blender.Blender -b --python <abs>/build_stops.py [-- <ausgabeordner>]
"""
import bpy, bmesh, sys, os, math, json
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = ARGS[0] if ARGS else os.path.join(ROOT, "godot", "assets", "models", "stops")
TEX = os.path.join(HERE, "tex")
os.makedirs(OUT, exist_ok=True)

# Atlas dvb_sign.png (identisch mit make_stop_textures.py)
ATLAS = 1024
S_HEAD = 1100.0
S_A4 = 1500.0
REG = {"head": (0, 0), "foot": (0, 700), "a4": (640, 0)}


# ----------------------------------------------------------------------------------------------- Materialien
def srgb(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


MAT_SPECS = {
    # Mast / Fahne
    "StopPole": dict(col="#33363A", rough=0.45, metal=0.5),            # anthrazit, ≈ RAL 7021 / DB 703
    "SignFrame": dict(col="#1C1C1C", rough=0.4, metal=0.3),
    "SignPrint": dict(col="#FFFFFF", rough=0.35, tex="dvb_sign.png"),   # Kopf, Fußzeile, Fahrplanaushang
    "SignYellow": dict(col="#F2B01E", rough=0.35),                      # Namens-/Linienmodule
    "TimetableFrame": dict(col="#3C3F3A", rough=0.5, metal=0.3),
    "StopGlass": dict(col="#DDE6E8", rough=0.05, alpha=0.15, double=True),
    # Anzeigen
    "DfiEmit": dict(col="#050505", rough=0.25),
    "DfiHousing": dict(col="#F2B01E", rough=0.4),                       # gelbes Gehäuse (Schillerplatz)
    "DfiPanel": dict(col="#FFFFFF", rough=0.35, tex="dfi_panel.png"),
    # Wartehalle
    "StopSteel": dict(col="#3D4241", rough=0.45, metal=0.5),
    "NameBlende": dict(col="#F2A93B", rough=0.35),
    "CityLightFrame": dict(col="#1E1E1E", rough=0.4, metal=0.3),
    "PosterEmit": dict(col="#FFFFFF", rough=0.25, tex="shelter_posters.png"),   # Emission setzt stops.gd (Textur)
    "BenchSeat": dict(col="#8E9296", rough=0.35, metal=0.7),
    "BenchWood": dict(col="#FFFFFF", rough=0.6, tex="bench_wood.png"),
    "StopGlassEdge": dict(col="#6FAE98", rough=0.1, alpha=0.6, double=True),     # grünliche ESG-Kante
    "StopGlassRoof": dict(col="#9FAAAD", rough=0.3, alpha=0.4, double=True),     # Dachverglasung, leicht verschmutzt
    "GlassMark": dict(col="#FFFFFF", rough=0.5, tex="glass_marks.png", texalpha=True, double=True),
    "StopSteelLight": dict(col="#B9BDC0", rough=0.3, metal=0.9),                 # Edelstahl (Halter, Bügel)
    "RoofSheet": dict(col="#2C302F", rough=0.55, metal=0.4),
    # Fahrkartenautomat
    "TicketYellow": dict(col="#F2B21B", rough=0.4),
    "TicketFront": dict(col="#FFFFFF", rough=0.35, tex="ticket_front.png"),
    "PosterEmitTicket": dict(col="#FFFFFF", rough=0.15, tex="ticket_front.png"),
    "ShelterLightEmit": dict(col="#F4F2EC", rough=0.3, emit="#FFF4E0"),
    "InfoBoard": dict(col="#FFFFFF", rough=0.3, tex="info_board.png"),
    # Geländer
    "RailSteel": dict(col="#2F3234", rough=0.45, metal=0.5),
    "RailPanel": dict(col="#7E8487", rough=0.5, metal=0.4),
    # Abfallbehälter
    "BinSteel": dict(col="#B8BCC0", rough=0.3, metal=1.0),
    "BinLid": dict(col="#D6D8D9", rough=0.35, metal=0.3),
    "BinInside": dict(col="#101010", rough=0.9),
    "BinBase": dict(col="#2A2B2C", rough=0.6, metal=0.3),
    "BinGrey": dict(col="#8E9192", rough=0.5, metal=0.2),
    "BinLidOrange": dict(col="#D35A22", rough=0.45),
}
_MATS = {}


def mat(name):
    if name in _MATS:
        return _MATS[name]
    sp = MAT_SPECS[name]
    m = bpy.data.materials.new(name)
    try:
        m.use_nodes = True
    except Exception:
        pass
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    col = srgb(sp["col"])
    b.inputs["Base Color"].default_value = (*col, 1.0)
    b.inputs["Roughness"].default_value = sp.get("rough", 0.5)
    b.inputs["Metallic"].default_value = sp.get("metal", 0.0)
    a = sp.get("alpha")
    m.diffuse_color = (*col, a if a is not None else 1.0)
    if sp.get("tex"):
        img = bpy.data.images.load(os.path.join(TEX, sp["tex"]), check_existing=True)
        tn = nt.nodes.new("ShaderNodeTexImage")
        tn.image = img
        tn.location = (-400, 250)
        nt.links.new(tn.outputs["Color"], b.inputs["Base Color"])
        if sp.get("texalpha"):
            nt.links.new(tn.outputs["Alpha"], b.inputs["Alpha"])
            try:
                m.surface_render_method = "BLENDED"
            except Exception:
                m.blend_method = "BLEND"
    if a is not None:
        b.inputs["Alpha"].default_value = a
        try:
            m.surface_render_method = "BLENDED"
        except Exception:
            m.blend_method = "BLEND"
    if sp.get("emit"):
        b.inputs["Emission Color"].default_value = (*srgb(sp["emit"]), 1.0)
        b.inputs["Emission Strength"].default_value = 1.0
    m.use_backface_culling = not sp.get("double", False)
    _MATS[name] = m
    return m


def new_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _MATS.clear()
    ANCHORS.clear()


# ----------------------------------------------------------------------------------------------- Mesh-Bauer
def newell(pts):
    n = Vector((0, 0, 0))
    for i in range(len(pts)):
        a, b = pts[i], pts[(i + 1) % len(pts)]
        n.x += (a.y - b.y) * (a.z + b.z)
        n.y += (a.z - b.z) * (a.x + b.x)
        n.z += (a.x - b.x) * (a.y + b.y)
    return n


class MB:
    """Vertices, Flächen, Material und UV je Fläche."""

    def __init__(self):
        self.v, self.f, self.m, self.uv = [], [], [], []

    def vert(self, p):
        self.v.append(Vector((float(p[0]), float(p[1]), float(p[2]))))
        return len(self.v) - 1

    def face(self, idx, mk, uvs=None, outward=None):
        idx = list(idx)
        if outward is not None:
            n = newell([self.v[i] for i in idx])
            if n.dot(Vector(outward)) < 0.0:
                idx.reverse()
                if uvs is not None:
                    uvs = list(reversed(uvs))
        self.f.append(idx)
        self.m.append(mk)
        self.uv.append(uvs)

    def poly(self, pts, mk, uvs=None, outward=None):
        self.face([self.vert(p) for p in pts], mk, uvs, outward)

    def build(self, name, origin=(0, 0, 0), parent=None, smooth_angle=35.0):
        o = Vector(origin)
        me = bpy.data.meshes.new(name)
        me.from_pydata([v - o for v in self.v], [], self.f)
        used = []
        for k in self.m:
            if k not in used:
                used.append(k)
        for k in used:
            me.materials.append(mat(k))
        uvl = me.uv_layers.new(name="UVMap")
        for i, p in enumerate(me.polygons):
            p.material_index = used.index(self.m[i])
            uvs = self.uv[i]
            for j, li in enumerate(p.loop_indices):
                uvl.data[li].uv = uvs[j] if uvs is not None else (0.0, 0.0)
        me.update()
        bm = bmesh.new()
        bm.from_mesh(me)
        for f in bm.faces:
            f.smooth = True
        lim = math.radians(smooth_angle)
        for e in bm.edges:
            if len(e.link_faces) == 2:
                f1, f2 = e.link_faces
                if f1.normal.angle(f2.normal, 0.0) > lim or f1.material_index != f2.material_index:
                    e.smooth = False
            else:
                e.smooth = False
        bm.to_mesh(me)
        bm.free()
        ob = bpy.data.objects.new(name, me)
        ob.location = o
        bpy.context.collection.objects.link(ob)
        if parent is not None:
            ob.parent = parent
            ob.location = o - parent.location
        return ob


def box(mb, lo, hi, mk, skip=(), ch=None, omit=()):
    """Achsparalleler Quader von lo bis hi; skip: Seiten weglassen ('-x','+x','-y','+y','-z','+z').
    ch = Fasenbreite. Ohne Angabe bekommen alle Teile ab 1,8 cm Dicke eine Fase von 1,5 bis 4 mm: Blech und Holz haben
    nie eine mathematisch scharfe Kante, und erst die Fase fängt das Streiflicht ein. An weggelassenen Seiten keine.
    omit lässt nur die Fläche weg, die Fase bleibt (für eine eingesetzte Platte)."""
    d = min(hi[i] - lo[i] for i in range(3))
    if ch is None:
        ch = min(0.004, max(0.0015, d * 0.08)) if d >= 0.018 else 0.0
    if ch > 0.0:
        has = {(i, s): ("-+"[s] + "xyz"[i]) not in skip for i in range(3) for s in (0, 1)}
        c = Vector(((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, (lo[2] + hi[2]) / 2))
        e = (lo, hi)

        def pt(sg, full):
            """Eckpunkt sg; auf den Achsen in full liegt er außen, sonst um die Fase eingerückt (sofern die Nachbarseite da ist)"""
            q = []
            for i in range(3):
                v = e[sg[i]][i]
                if i not in full and has[(i, sg[i])]:
                    v += ch if sg[i] == 0 else -ch
                q.append(v)
            return Vector(q)
        for i in range(3):
            j, k = (i + 1) % 3, (i + 2) % 3
            for si in (0, 1):
                if has[(i, si)] and ("-+"[si] + "xyz"[i]) not in omit:
                    P = []
                    for a, b in ((0, 0), (1, 0), (1, 1), (0, 1)):
                        sg = [0, 0, 0]
                        sg[i], sg[j], sg[k] = si, a, b
                        P.append(pt(sg, (i,)))
                    mb.poly(P, mk, outward=sum(P, Vector()) / 4 - c)
                for sj in (0, 1):
                    if has[(i, si)] and has[(j, sj)]:         # Kante zwischen den Seiten i und j
                        P = []
                        for b, ax in ((0, i), (0, j), (1, j), (1, i)):
                            sg = [0, 0, 0]
                            sg[i], sg[j], sg[k] = si, sj, b
                            P.append(pt(sg, (ax,)))
                        o = Vector((0, 0, 0))
                        o[i], o[j] = 2 * si - 1, 2 * sj - 1
                        mb.poly(P, mk, outward=o)
        for sg in ((a, b, d_) for a in (0, 1) for b in (0, 1) for d_ in (0, 1)):
            if all(has[(i, sg[i])] for i in range(3)):
                mb.poly([pt(sg, (i,)) for i in range(3)], mk, outward=[2 * q - 1 for q in sg])
        return
    x0, y0, z0 = lo
    x1, y1, z1 = hi
    c = Vector(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
    P = [Vector((x, y, z)) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
    sides = {
        "-x": (0, 1, 3, 2), "+x": (4, 6, 7, 5), "-y": (0, 4, 5, 1),
        "+y": (2, 3, 7, 6), "-z": (0, 2, 6, 4), "+z": (1, 5, 7, 3),
    }
    for k, q in sides.items():
        if k in skip:
            continue
        pts = [P[i] for i in q]
        fc = sum(pts, Vector()) / 4
        mb.poly(pts, mk, outward=fc - c)


def bx(mb, c, s, mk, skip=()):
    box(mb, (c[0] - s[0] / 2, c[1] - s[1] / 2, c[2] - s[2] / 2), (c[0] + s[0] / 2, c[1] + s[1] / 2, c[2] + s[2] / 2),
        mk, skip)


def dedup(path, eps=1e-6):
    out = []
    for p in path:
        p = Vector(p)
        if not out or (p - out[-1]).length > eps:
            out.append(p)
    return out


def tube(mb, path, r, mk, seg=8, cap0=False, cap1=False, closed=False):
    """Rohr entlang eines Polygonzugs (paralleler Transport des Rings)."""
    path = dedup(path)
    n = len(path)
    tans = []
    for i in range(n):
        if closed:
            t = (path[(i + 1) % n] - path[i]).normalized() + (path[i] - path[i - 1]).normalized()
        elif i == 0:
            t = path[1] - path[0]
        elif i == n - 1:
            t = path[-1] - path[-2]
        else:
            t = (path[i + 1] - path[i]).normalized() + (path[i] - path[i - 1]).normalized()
        tans.append(t.normalized())
    ref = Vector((0, 0, 1)) if abs(tans[0].z) < 0.9 else Vector((1, 0, 0))
    nrm = tans[0].cross(ref).normalized()
    rings = []
    for i in range(n):
        if i > 0:
            q = tans[i - 1].rotation_difference(tans[i])
            nrm = (q @ nrm).normalized()
        bin_ = tans[i].cross(nrm).normalized()
        # Gehrung: Radius an Knicken etwas vergrößern
        sc = 1.0
        if 0 < i < n - 1 or closed:
            a = (path[(i + 1) % n] - path[i]).normalized()
            b = (path[i] - path[i - 1]).normalized()
            sc = 1.0 / max(0.5, math.cos(a.angle(b, 0.0) / 2))
        ring = []
        for k in range(seg):
            ang = 2 * math.pi * k / seg
            d = nrm * math.cos(ang) + bin_ * math.sin(ang)
            ring.append(mb.vert(path[i] + d * r * sc))
        rings.append((ring, path[i]))
    m = n if closed else n - 1
    for i in range(m):
        (ra, ca), (rb, cb) = rings[i], rings[(i + 1) % n]
        for k in range(seg):
            k2 = (k + 1) % seg
            idx = [ra[k], ra[k2], rb[k2], rb[k]]
            fc = sum((mb.v[j] for j in idx), Vector()) / 4
            mb.face(idx, mk, outward=fc - (ca + cb) / 2)
    if cap0 and not closed:
        mb.face(rings[0][0], mk, outward=-tans[0])
    if cap1 and not closed:
        mb.face(rings[-1][0], mk, outward=tans[-1])


def cyl(mb, a, b, r, mk, seg=8, caps=True):
    tube(mb, [a, b], r, mk, seg, caps, caps)


def arc2(cy, cz, r, a0, a1, n):
    """Kreisbogen in der (y, z)-Ebene, Winkel in Grad."""
    return [(cy + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cz + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def lathe(mb, prof, mk, seg=12, center=(0, 0)):
    """Rotationskörper um die Z-Achse aus [(r, z), ...] (von unten nach oben)."""
    rings = []
    for r, z in prof:
        if r < 1e-6:
            rings.append([mb.vert((center[0], center[1], z))])
        else:
            rings.append([mb.vert((center[0] + r * math.cos(2 * math.pi * k / seg),
                                   center[1] + r * math.sin(2 * math.pi * k / seg), z)) for k in range(seg)])
    for i in range(len(rings) - 1):
        A, B = rings[i], rings[i + 1]
        zc = (prof[i][1] + prof[i + 1][1]) / 2
        for k in range(seg):
            k2 = (k + 1) % seg
            if len(A) == 1:
                idx = [A[0], B[k2], B[k]]
            elif len(B) == 1:
                idx = [A[k], A[k2], B[0]]
            else:
                idx = [A[k], A[k2], B[k2], B[k]]
            fc = sum((mb.v[j] for j in idx), Vector()) / len(idx)
            out = fc - Vector((center[0], center[1], zc))
            if len(A) == 1:
                out = Vector((0, 0, -1)) + 0.01 * out
            if len(B) == 1:
                out = Vector((0, 0, 1)) + 0.01 * out
            mb.face(idx, mk, outward=out)


def yz_face(mb, x, pts_yz, mk, side, uvf=None):
    """Ebene Fläche bei x mit Umriss in (y, z); side = +1/-1 gibt die Normale ±X; uvf(y, z, side) -> (u, v)."""
    pts = [(x, y, z) for y, z in pts_yz]
    uvs = [uvf(y, z, side) for y, z in pts_yz] if uvf else None
    mb.poly(pts, mk, uvs, outward=(side, 0, 0))


def xz_face(mb, y, pts_xz, mk, side, uvf=None):
    pts = [(x, y, z) for x, z in pts_xz]
    uvs = [uvf(x, z, side) for x, z in pts_xz] if uvf else None
    mb.poly(pts, mk, uvs, outward=(0, side, 0))


# ----------------------------------------------------------------------------------------------- Anker / Manifest
ANCHORS = []


def g(v):
    """Blender -> Godot (Y oben, -Z vorn)."""
    return [round(v[0], 4), round(v[2], 4), round(-v[1], 4)]


def anchor(name, pos, normal, parent=None, size=None, note=None):
    e = bpy.data.objects.new(name, None)
    e.empty_display_type = "ARROWS"
    e.empty_display_size = 0.1
    e.rotation_mode = "QUATERNION"
    e.rotation_quaternion = Vector(normal).normalized().to_track_quat("-Y", "Z")
    bpy.context.collection.objects.link(e)
    p = Vector(pos)
    if parent is not None:
        e.parent = parent
        e.location = p - parent.location
    else:
        e.location = p
    rec = {"name": name, "parent": parent.name if parent else None, "position": g(p), "normal": g(Vector(normal)),
           "local_position": g(e.location)}
    if size:
        rec["size"] = [round(size[0], 4), round(size[1], 4)]
    if note:
        rec["note"] = note
    ANCHORS.append(rec)
    return e


def stats():
    tris = 0
    lo = Vector((1e9, 1e9, 1e9))
    hi = -lo
    mats = set()
    for ob in bpy.context.scene.objects:
        if ob.type != "MESH":
            continue
        mw = ob.matrix_world
        for p in ob.data.polygons:
            tris += len(p.vertices) - 2
        for v in ob.data.vertices:
            w = mw @ v.co
            lo = Vector((min(lo[i], w[i]) for i in range(3)))
            hi = Vector((max(hi[i], w[i]) for i in range(3)))
        for m in ob.data.materials:
            mats.add(m.name)
    gl, gh = g(lo), g(hi)
    bmin = [min(gl[i], gh[i]) for i in range(3)]
    bmax = [max(gl[i], gh[i]) for i in range(3)]
    return {
        "tris": tris,
        "bbox_min": bmin, "bbox_max": bmax,
        "height": round(bmax[1], 3),
        "footprint": {"width_x": round(bmax[0] - bmin[0], 3), "depth_z": round(bmax[2] - bmin[2], 3)},
        "materials": sorted(mats),
    }


MANIFEST = {}


def export(fname, extra):
    bpy.context.view_layer.update()
    path = os.path.join(OUT, fname)
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", export_yup=True, export_apply=True)
    rec = {"file": fname}
    rec.update(stats())
    rec["anchors"] = {a["name"]: {k: v for k, v in a.items() if k != "name"} for a in ANCHORS}
    rec.update(extra)
    rec["size_bytes"] = os.path.getsize(path)
    MANIFEST[fname] = rec
    print("[stops] %-22s %5d Tris  %s" % (fname, rec["tris"], rec["footprint"]))


# =============================================================================================== 1. H-Mast
MAST_R = 0.038           # Rundrohr Ø 76 mm
MAST_H = 3.40
SIGN_W = 0.60            # Fahne Außenbreite inkl. Rahmen
TUBE_R = 0.015           # Rahmenrohr Ø 30 mm
CORNER = 0.08            # Eckradius außen
GAP = 0.06               # Abstand Mastoberfläche - Fahne
Y_NEAR = -(MAST_R + GAP)             # Fahne hängt auf Blender -Y (vom Gleis weg, Godot +Z)
Y_FAR = Y_NEAR - SIGN_W
YC = (Y_NEAR + Y_FAR) / 2
PANEL_IN = 0.022                     # Plattenrand unter dem Rohr
PANEL_W = SIGN_W - 2 * PANEL_IN      # 0.556
VIS_IN = 0.030                       # sichtbarer Rand innen (Rohr außen)
TEXT_W = SIGN_W - 2 * VIS_IN         # 0.54 sichtbare Breite
FACE_X = 0.012                       # Schildfläche bei x = ±FACE_X
Z_TOP = 3.37                         # Oberkante Fahne (Mast steht 3 cm darüber)
HIDE = 0.008
HEAD_WHITE = 0.43
NAME_H = 0.18
Z_PANEL_TOP = Z_TOP - PANEL_IN
Z_STACK = Z_PANEL_TOP - HIDE - HEAD_WHITE - NAME_H     # Unterkante Namensfeld = Oberkante Linienzeile 0
ROW_P = 0.10             # Linienzeilen-Raster
SEP = 0.004              # Trennlinie
FOOT_H = 0.09
FOOT_OUT = FOOT_H + VIS_IN           # Fußzeile inkl. Rahmen unten
DFI_H = 0.28             # LED-Modul (dfi_small)
YC_TUBE_FAR = Y_FAR + TUBE_R
YC_TUBE_NEAR = Y_NEAR - TUBE_R
TT_Z = 1.30              # Mitte Fahrplankasten
TT_W, TT_H, TT_D = 0.25, 0.34, 0.045
TT_PITCH = 0.38


def atlas_uv(region, scale, u_m, v_m):
    x0, y0 = REG[region]
    return ((x0 + u_m * scale) / ATLAS, 1.0 - (y0 + v_m * scale) / ATLAS)


def sign_u(y, side):
    """Meter vom linken Plattenrand aus Sicht des Betrachters (side +1: Blick von +X, rechts = +Y)."""
    return (y - (Y_FAR + PANEL_IN)) if side > 0 else ((Y_NEAR - PANEL_IN) - y)


def head_uv(y, z, side):
    return atlas_uv("head", S_HEAD, sign_u(y, side), Z_PANEL_TOP - z)


def collar(mb, z, h=0.045):
    lathe(mb, [(0.0, z - h / 2), (MAST_R + 0.005, z - h / 2), (MAST_R + 0.005, z + h / 2), (0.0, z + h / 2)],
          "StopPole", seg=12)


def stub(mb, z):
    cyl(mb, (0, -0.02, z), (0, YC_TUBE_NEAR + 0.004, z), 0.011, "StopPole", seg=8, caps=False)
    collar(mb, z)


def side_tubes(mb, z0, z1):
    for y in (YC_TUBE_FAR, YC_TUBE_NEAR):
        cyl(mb, (0, y, z0), (0, y, z1), TUBE_R, "SignFrame", seg=8, caps=False)


def build_head():
    mb = MB()
    cf, cn = Y_FAR + CORNER, Y_NEAR - CORNER
    cz = Z_TOP - CORNER
    rc = CORNER - TUBE_R
    path = [(YC_TUBE_FAR, Z_STACK), (YC_TUBE_FAR, cz)] + arc2(cf, cz, rc, 180, 90, 6) + \
           arc2(cn, cz, rc, 90, 0, 6) + [(YC_TUBE_NEAR, cz), (YC_TUBE_NEAR, Z_STACK)]
    tube(mb, [(0, y, z) for y, z in path], TUBE_R, "SignFrame", seg=8)
    rp = CORNER - PANEL_IN
    outline = [(Y_FAR + PANEL_IN, Z_STACK), (Y_NEAR - PANEL_IN, Z_STACK)] + \
              arc2(cn, cz, rp, 0, 90, 6) + arc2(cf, cz, rp, 90, 180, 6)
    outline = [tuple(p) for p in dedup([(0, y, z) for y, z in outline])]
    outline = [(p[1], p[2]) for p in outline]
    for side in (1, -1):
        yz_face(mb, side * FACE_X, outline, "SignPrint", side, head_uv)
    # Plattenkante oben/seitlich liegt im Rohr; unten (Fuge zur Zeile) schließen
    stub(mb, Z_TOP - 0.10)
    stub(mb, Z_STACK + 0.10)
    ob = mb.build("Head", origin=(0, YC, Z_STACK))
    zc = Z_STACK + NAME_H / 2 + SEP / 2
    for side, nm in ((1, "Anchor_Name"), (-1, "Anchor_Name_Back")):
        anchor(nm, (side * (FACE_X + 0.002), YC, zc), (side, 0, 0), ob, (TEXT_W, NAME_H - SEP),
               "Haltestellenname, 1-2 Zeilen, schwarz, Versalhöhe 45-55 mm")
    # „Steig n“ rechts oben im weißen Kopf (aus Sicht des Betrachters)
    u = PANEL_W - 0.02 - 0.08
    zs = Z_PANEL_TOP - HIDE - 0.025
    for side, nm in ((1, "Anchor_Platform"), (-1, "Anchor_Platform_Back")):
        y = (Y_FAR + PANEL_IN + u) if side > 0 else (Y_NEAR - PANEL_IN - u)
        anchor(nm, (side * (FACE_X + 0.002), y, zs), (side, 0, 0), ob, (0.16, 0.035),
               "„Steig n“, dunkelgrau #4A4A4A, Versalhöhe 25-30 mm, rechtsbündig")
    return ob


def build_row(z_top, name="LineRow"):
    mb = MB()
    z0 = z_top - ROW_P
    y0, y1 = Y_FAR + PANEL_IN, Y_NEAR - PANEL_IN
    for side in (1, -1):
        x = side * FACE_X
        yz_face(mb, x, [(y0, z0), (y1, z0), (y1, z_top), (y0, z_top)], "SignYellow", side)
        xs = side * (FACE_X + 0.0006)
        yz_face(mb, xs, [(y0, z0), (y1, z0), (y1, z0 + SEP), (y0, z0 + SEP)], "SignFrame", side)
    side_tubes(mb, z0, z_top)
    ob = mb.build(name, origin=(0, YC, z_top))
    zc = z_top - (ROW_P - SEP) / 2
    for side, nm in ((1, "Anchor_Row0"), (-1, "Anchor_Row0_Back")):
        anchor(nm, (side * (FACE_X + 0.002), YC, zc), (side, 0, 0), ob, (TEXT_W, ROW_P - SEP),
               "Linienzeile: Nummer fett links (Versalhöhe 55-60 mm), Ziel rechts daneben (22-28 mm)")
    return ob


def build_footer(z_top):
    mb = MB()
    cf, cn = Y_FAR + CORNER, Y_NEAR - CORNER
    cz = z_top - FOOT_OUT + CORNER
    rc = CORNER - TUBE_R
    path = [(YC_TUBE_FAR, z_top), (YC_TUBE_FAR, cz)] + arc2(cf, cz, rc, 180, 270, 6) + \
           arc2(cn, cz, rc, 270, 360, 6) + [(YC_TUBE_NEAR, cz), (YC_TUBE_NEAR, z_top)]
    tube(mb, [(0, y, z) for y, z in path], TUBE_R, "SignFrame", seg=8)
    rp = CORNER - PANEL_IN
    outline = [(Y_NEAR - PANEL_IN, z_top), (Y_FAR + PANEL_IN, z_top)] + \
              arc2(cf, cz, rp, 180, 270, 6) + arc2(cn, cz, rp, 270, 360, 6)
    outline = [(p[1], p[2]) for p in dedup([(0, y, z) for y, z in outline])]

    def fuv(y, z, side):
        return atlas_uv("foot", S_HEAD, sign_u(y, side), z_top - z)

    for side in (1, -1):
        yz_face(mb, side * FACE_X, outline, "SignPrint", side, fuv)
    stub(mb, z_top - 0.025)
    return mb.build("Footer", origin=(0, YC, z_top))


def build_timetable():
    mb = MB()
    xb = MAST_R + 0.012
    xf = xb + TT_D
    y0, y1 = -TT_W / 2, TT_W / 2
    z0, z1 = TT_Z - TT_H / 2, TT_Z + TT_H / 2
    box(mb, (xb, y0, z0), (xf, y1, z1), "TimetableFrame")
    bz = 0.02
    # Rahmenleisten vorn
    for lo, hi in (((xf, y0, z0), (xf + 0.006, y1, z0 + bz)), ((xf, y0, z1 - bz), (xf + 0.006, y1, z1)),
                   ((xf, y0, z0 + bz), (xf + 0.006, y0 + bz, z1 - bz)),
                   ((xf, y1 - bz, z0 + bz), (xf + 0.006, y1, z1 - bz))):
        box(mb, lo, hi, "TimetableFrame", skip=("-x",))
    # A4-Aushang (Atlas) und Glas
    pw, ph = 0.210, 0.297
    pz0, pz1 = TT_Z - ph / 2, TT_Z + ph / 2
    py0, py1 = -pw / 2, pw / 2

    def a4uv(y, z, side):
        return atlas_uv("a4", S_A4, y - py0, pz1 - z)

    yz_face(mb, xf + 0.0008, [(py0, pz0), (py1, pz0), (py1, pz1), (py0, pz1)], "SignPrint", 1, a4uv)
    yz_face(mb, xf + 0.004, [(y0 + bz, z0 + bz), (y1 - bz, z0 + bz), (y1 - bz, z1 - bz), (y0 + bz, z1 - bz)],
            "StopGlass", 1)
    # Schellen am Mast
    for dz in (-0.10, 0.10):
        collar(mb, TT_Z + dz, 0.035)
        box(mb, (MAST_R - 0.005, -0.02, TT_Z + dz - 0.0175), (xb, 0.02, TT_Z + dz + 0.0175), "StopPole")
    return mb.build("Timetable", origin=(xb + TT_D / 2, 0.0, TT_Z))


def build_mast():
    new_scene()
    mb = MB()
    lathe(mb, [(0.0, 0.0), (MAST_R, 0.0), (MAST_R, MAST_H), (MAST_R - 0.003, MAST_H + 0.008),
               (0.024, MAST_H + 0.016), (0.0, MAST_H + 0.018)], "StopPole", seg=12)
    # Fußflansch mit Manschette
    lathe(mb, [(0.0, 0.0), (0.095, 0.0), (0.095, 0.012), (MAST_R + 0.012, 0.016), (MAST_R + 0.012, 0.09),
               (MAST_R, 0.10)], "StopPole", seg=12)
    mb.build("Mast")
    build_head()
    build_row(Z_STACK)
    build_footer(Z_STACK - ROW_P)
    build_timetable()

    def sign_bottom(n, dfi=False):
        return round(Z_STACK - n * ROW_P - (DFI_H if dfi else 0.0) - FOOT_OUT, 4)

    extra = {
        "notes": "DVB-Haltestellenmast mit Schildfahne (Generation ab ca. 2021: weißer Kopf mit gelbem Schwung, "
                 "Zeichen 224, Name/Linien auf Gelb). Fahne doppelseitig, Fläche in der Godot-YZ-Ebene "
                 "(Normalen ±X), hängt auf der +Z-Seite des Masts (vom Gleis weg, freier Lichtraum). Für die andere "
                 "Seite die Instanz um 180° um Y drehen. Material SignYellow der LineRow kann für rote "
                 "Sonderlinien (#C8312A) überschrieben werden.",
        "sign": {
            "outer_width": SIGN_W,
            "text_width": round(TEXT_W, 4),
            "center_z": round(-YC, 4),
            "face_x": FACE_X,
            "top_y": Z_TOP,
            "stack_top_y": round(Z_STACK, 4),
            "row_pitch": ROW_P,
            "row_text_height": round(ROW_P - SEP, 4),
            "footer_height": round(FOOT_OUT, 4),
            "dfi_module_height": DFI_H,
            "module_origins": "Head: Unterkante Namensfeld; LineRow/Footer/DfiModule: jeweilige Oberkante; "
                              "alle bei (x=0, z=center_z)",
            "row_rule": "Zeile i (0-basiert): LineRow duplizieren, position = (0, stack_top_y - i*row_pitch, "
                        "center_z). Anchor_Row0/_Back wandern als Kinder mit.",
            "footer_rule": "Footer.position.y = stack_top_y - n_rows*row_pitch - (dfi ? dfi_module_height : 0)",
            "dfi_rule": "dfi_small.glb als Kind der Mast-Instanz (Identität), Knoten DfiModule.position.y = "
                        "stack_top_y - n_rows*row_pitch",
            "bottom_y_examples": {"1": sign_bottom(1), "2": sign_bottom(2), "3": sign_bottom(3),
                                  "4": sign_bottom(4), "6": sign_bottom(6), "3+dfi": sign_bottom(3, True)},
            "note_height": "Unterkante soll >= 2,20 m bleiben (Lichtraum Gehweg); ab 5 Zeilen ggf. ganze Fahne "
                           "anheben oder zweite Fahne/Stele verwenden",
        },
        "timetable": {"center_y": TT_Z, "size": [TT_W, TT_H], "face": "+X", "stack_pitch": TT_PITCH,
                      "note": "weitere Kästen: Timetable duplizieren, position.y -= stack_pitch (Mitte 1,2-1,4 m)"},
        "mast": {"diameter": 2 * MAST_R, "height": MAST_H},
        "ground_footprint": {"width_x": 2 * MAST_R, "depth_z": 2 * MAST_R, "note": "nur das Rohr steht am Boden"},
    }
    export("dvb_mast.glb", extra)


# =============================================================================================== 2. dfi_small
def build_dfi_small():
    new_scene()
    mb = MB()
    zt = Z_STACK - ROW_P          # Standardlage: direkt unter Linienzeile 0
    z0 = zt - DFI_H
    y0, y1 = Y_FAR + PANEL_IN, Y_NEAR - PANEL_IN
    ww, wh = 0.46, 0.19
    wzc = zt - DFI_H / 2 + 0.005
    wy0, wy1 = YC - ww / 2, YC + ww / 2
    wz0, wz1 = wzc - wh / 2, wzc + wh / 2
    bz = 0.012
    for side in (1, -1):
        x = side * FACE_X
        yz_face(mb, x, [(y0, z0), (y1, z0), (y1, zt), (y0, zt)], "SignYellow", side)
        xs = side * (FACE_X + 0.0006)
        yz_face(mb, xs, [(y0, z0), (y1, z0), (y1, z0 + SEP), (y0, z0 + SEP)], "SignFrame", side)
        # Rahmen um das Fenster (leicht erhaben)
        xb = side * (FACE_X + 0.004)
        for a, b in (((wy0 - bz, wz0 - bz), (wy1 + bz, wz0)), ((wy0 - bz, wz1), (wy1 + bz, wz1 + bz)),
                     ((wy0 - bz, wz0), (wy0, wz1)), ((wy1, wz0), (wy1 + bz, wz1))):
            yz_face(mb, xb, [(a[0], a[1]), (b[0], a[1]), (b[0], b[1]), (a[0], b[1])], "SignFrame", side)
        # Fenster (UV 0..1 in Leserichtung)

        def wuv(y, z, sd):
            u = (y - wy0) / ww if sd > 0 else (wy1 - y) / ww
            return (u, (z - wz0) / wh)

        yz_face(mb, side * (FACE_X + 0.0025), [(wy0, wz0), (wy1, wz0), (wy1, wz1), (wy0, wz1)], "DfiEmit", side, wuv)
        # Seitenwände des erhabenen Rahmens
        for (ya, za), (yb, zb) in (((wy0 - bz, wz0 - bz), (wy1 + bz, wz0 - bz)),
                                   ((wy0 - bz, wz1 + bz), (wy1 + bz, wz1 + bz))):
            mb.poly([(x, ya, za), (x, yb, zb), (xb, yb, zb), (xb, ya, za)], "SignFrame",
                    outward=(0, 0, 1 if za > wzc else -1))
        for (ya, za), (yb, zb) in (((wy0 - bz, wz0 - bz), (wy0 - bz, wz1 + bz)),
                                   ((wy1 + bz, wz0 - bz), (wy1 + bz, wz1 + bz))):
            mb.poly([(x, ya, za), (x, yb, zb), (xb, yb, zb), (xb, ya, za)], "SignFrame",
                    outward=(0, 1 if ya > YC else -1, 0))
    side_tubes(mb, z0, zt)
    ob = mb.build("DfiModule", origin=(0, YC, zt))
    for side, nm in ((1, "Anchor_Display"), (-1, "Anchor_Display_Back")):
        anchor(nm, (side * (FACE_X + 0.0035), YC, wzc), (side, 0, 0), ob, (ww, wh),
               "LED amber #FFA51F auf Schwarz, 3-4 Zeilen (Linie, Ziel, Minuten)")
    extra = {
        "notes": "Kleine LED-Abfahrtsanzeige als Modul der Haltestellenfahne (wie Cotta, Gottfried-Keller-Str.). "
                 "Gleiches Koordinatensystem wie dvb_mast.glb: als Kind der Mast-Instanz einsetzen, dann "
                 "DfiModule.position.y = sign.stack_top_y - n_rows*row_pitch und Footer zusätzlich um "
                 "module_height absenken. Doppelseitig. DfiEmit-Fläche hat UV 0..1 in Leserichtung.",
        "module_height": DFI_H,
        "display": {"width": ww, "height": wh},
        "default_position_y": round(zt, 4),
    }
    export("dfi_small.glb", extra)


# =============================================================================================== 3. dfi_large
def build_dfi_large():
    new_scene()
    mb = MB()
    R = 0.065                # Mastrohr Ø 130 mm
    Z_ARM = 3.62
    RB = 0.28                # Biegeradius
    ARM_L = 1.45             # Auslegerende (Achse) von der Mastachse; Gehäuse steht am Ende etwas über
    BX = 0.08                # halbe Gehäusetiefe
    BY0, BY1 = -1.63, -0.19  # Gehäuse in y (1,44 m)
    BZ0, BZ1 = 2.60, 3.40
    # Fußflansch und Mast mit Bogen
    lathe(mb, [(0.0, 0.0), (0.13, 0.0), (0.13, 0.025), (0.09, 0.03), (0.0, 0.03)], "StopPole", seg=12)
    path = [(0, 0, 0.03), (0, 0, Z_ARM - RB)]
    for i in range(1, 8):
        a = math.radians(90 * i / 8)
        path.append((0, -RB + RB * math.cos(a), Z_ARM - RB + RB * math.sin(a)))
    path.append((0, -RB, Z_ARM))
    path.append((0, -ARM_L, Z_ARM))
    tube(mb, path, R, "StopPole", seg=12, cap1=False)
    # Endkappe des Auslegers (Halbkugel grob)
    cap = []
    ring_c = Vector((0, -ARM_L, Z_ARM))
    seg = 12
    prev = None
    for j, (rr, dy) in enumerate(((R, 0.0), (R * 0.8, -0.03), (R * 0.4, -0.05), (0.0, -0.055))):
        if rr < 1e-6:
            cur = [mb.vert(ring_c + Vector((0, dy, 0)))]
        else:
            # Ring in der xz-Ebene, gleiche Orientierung wie tube(): Startvektor beliebig
            cur = [mb.vert(ring_c + Vector((rr * math.cos(2 * math.pi * k / seg), dy,
                                            rr * math.sin(2 * math.pi * k / seg)))) for k in range(seg)]
        if prev is not None:
            for k in range(seg):
                k2 = (k + 1) % seg
                idx = [prev[k], prev[k2], cur[0]] if len(cur) == 1 else [prev[k], prev[k2], cur[k2], cur[k]]
                fc = sum((mb.v[i] for i in idx), Vector()) / len(idx)
                mb.face(idx, "StopPole", outward=fc - ring_c + Vector((0, -0.01, 0)))
        prev = cur
    # Abhänger
    for yh in (-1.30, BY1 - 0.22):
        box(mb, (-0.025, yh - 0.03, BZ1), (0.025, yh + 0.03, Z_ARM - R + 0.01), "StopPole")
        box(mb, (-0.05, yh - 0.05, BZ1 + 0.005), (0.05, yh + 0.05, BZ1 + 0.025), "StopPole")
    # Gehäuse mit Regendach
    box(mb, (-BX, BY0, BZ0), (BX, BY1, BZ1), "DfiHousing")
    box(mb, (-BX - 0.05, BY0 - 0.015, BZ1), (BX + 0.05, BY1 + 0.015, BZ1 + 0.018), "DfiHousing")      # Regendach
    box(mb, (-BX + 0.02, BY0 + 0.2, BZ0 - 0.012), (BX - 0.02, BY1 - 0.2, BZ0), "StopPole")              # Lüftungsleiste
    cyl(mb, (0, BY1 - 0.22, BZ1 + 0.02), (0, BY1 - 0.22, Z_ARM - R), 0.012, "StopPole", seg=6, caps=False)
    # Frontflächen je Seite: Anzeige am Mastende, Uhrfeld am freien Ende
    bez = 0.04
    DW, DH = 0.80, 0.70
    dz0, dz1 = BZ0 + 0.05, BZ0 + 0.05 + DH
    dy1 = BY1 - bez
    dy0 = dy1 - DW
    cy1 = dy0 - 0.03
    cy0 = BY0 + 0.03
    cz0, cz1 = BZ0 + 0.04, BZ1 - 0.04
    for side in (1, -1):
        x = side * (BX + 0.0015)

        def duv(y, z, sd):
            u = (y - dy0) / DW if sd > 0 else (dy1 - y) / DW
            return (u, (z - dz0) / DH)

        def cuv(y, z, sd):
            w = cy1 - cy0
            u = (y - cy0) / w if sd > 0 else (cy1 - y) / w
            return (u, (z - cz0) / (cz1 - cz0))

        yz_face(mb, x, [(dy0, dz0), (dy1, dz0), (dy1, dz1), (dy0, dz1)], "DfiEmit", side, duv)
        # dunkler Blendrahmen um das LED-Feld (steht 10 mm vor)
        xa, xb = (side * BX, side * (BX + 0.010))
        xa, xb = min(xa, xb), max(xa, xb)
        fr = 0.018
        box(mb, (xa, dy0 - fr, dz0 - fr), (xb, dy1 + fr, dz0), "SignFrame")
        box(mb, (xa, dy0 - fr, dz1), (xb, dy1 + fr, dz1 + fr), "SignFrame")
        box(mb, (xa, dy0 - fr, dz0), (xb, dy0, dz1), "SignFrame")
        box(mb, (xa, dy1, dz0), (xb, dy1 + fr, dz1), "SignFrame")
        yz_face(mb, x, [(cy0, cz0), (cy1, cz0), (cy1, cz1), (cy0, cz1)], "DfiPanel", side, cuv)
    mb.build("DfiLarge")
    yc = (dy0 + dy1) / 2
    zc = (dz0 + dz1) / 2
    anchor("Anchor_Display", (BX + 0.003, yc, zc), (1, 0, 0), None, (DW, DH),
           "LED amber #FFA51F, Kopfzeile + 6 Zeilen: Linie | Ziel | Minuten (sofort)")
    anchor("Anchor_Display_Back", (-BX - 0.003, yc, zc), (-1, 0, 0), None, (DW, DH),
           "Rückseite, gleicher Inhalt")
    extra = {
        "notes": "Große LED-Abfahrtstafel am L-Mast (Bestand wie Schillerplatz): gelbes Gehäuse 1,44 x 0,80 x "
                 "0,16 m, Unterkante 2,60 m, schwarze Anzeige am Mastende, Analoguhr am freien Ende. "
                 "Doppelseitig, Anzeigeflächen in der Godot-YZ-Ebene (Normalen ±X). Mast (Ø 140 mm) steht am "
                 "Ursprung (Bahnsteigkante), Ausleger zeigt nach Godot +Z (vom Gleis weg).",
        "display": {"width": DW, "height": DH, "uv": "0..1 in Leserichtung je Seite"},
        "ground_footprint": {"width_x": 0.26, "depth_z": 0.26, "note": "Fußflansch; Ausleger in 2,6-3,7 m Höhe"},
        "housing": {"width": round(BY1 - BY0, 3), "height": round(BZ1 - BZ0, 3), "depth": 2 * BX,
                    "bottom_y": BZ0},
    }
    export("dfi_large.glb", extra)


# =============================================================================================== 4. Wartehalle
def glass_pane(mb, axis, c, a0, a1, z0, z1, mk="StopGlass", marks=(), t=0.010):
    """Glasscheibe (10 mm ESG) mit sichtbarer grünlicher Kante. axis 'y': Scheibe in der xz-Ebene bei y = c,
    a0..a1 = x; axis 'x': Scheibe in der yz-Ebene bei x = c, a0..a1 = y. marks = Höhen der Kontraststreifen."""
    def P(a, z, off=0.0):
        return (a, c + off, z) if axis == "y" else (c + off, a, z)
    nrm = (0, 1, 0) if axis == "y" else (1, 0, 0)
    mb.poly([P(a0, z0), P(a1, z0), P(a1, z1), P(a0, z1)], mk, outward=nrm)
    h = t / 2
    for (pa, pb) in (((a0, z0), (a1, z0)), ((a1, z0), (a1, z1)), ((a1, z1), (a0, z1)), ((a0, z1), (a0, z0))):
        mb.poly([P(pa[0], pa[1], -h), P(pb[0], pb[1], -h), P(pb[0], pb[1], h), P(pa[0], pa[1], h)], "StopGlassEdge")
    for zm in marks:
        hh = 0.025
        n = (a1 - a0) / 0.20
        for off in (0.0012, -0.0012):
            mb.poly([P(a0, zm - hh, off), P(a1, zm - hh, off), P(a1, zm + hh, off), P(a0, zm + hh, off)], "GlassMark",
                    uvs=[(0, 0), (n, 0), (n, 1), (0, 1)])


def post(mb, x, y, h, w=0.06, d=0.08, mk="StopSteel"):
    """Rechteckrohrpfosten mit Fußplatte und vier Ankerschrauben."""
    bx(mb, (x, y, h / 2), (w, d, h), mk, skip=("-z", "+z"))
    bx(mb, (x, y, 0.006), (w + 0.10, d + 0.10, 0.012), mk, skip=("-z",))
    for sx in (-1, 1):
        for sy in (-1, 1):
            bx(mb, (x + sx * (w / 2 + 0.03), y + sy * (d / 2 + 0.03), 0.019), (0.018, 0.018, 0.014), "StopSteelLight",
               skip=("-z",))


def build_shelter(L, fname, n_fields, front_mid=False, benches=((0.55, 1.6),), posters=(0, 1)):
    new_scene()
    mb = MB()
    D0, D1 = -0.75, 0.75      # Dach in y
    YB = -0.66                # Rückwand (Pfostenmitte)
    YF = 0.47                 # Frontpfosten
    ZR0, ZR1 = 2.38, 2.50     # Dachrand (Stirnband 120 mm)
    PW, PD = 0.06, 0.08       # Pfosten 60 x 80 mm
    xs = [-L / 2 + 0.05 + (L - 0.10) * i / n_fields for i in range(n_fields + 1)]
    for x in xs:
        post(mb, x, YB, ZR0)
    fxs = [xs[0], xs[-1]] + ([0.0] if front_mid else [])
    for x in fxs:
        post(mb, x, YF, ZR0)
    # --- Dach: umlaufendes Stirnband, Querträger, Längspfetten, Verglasung, hinten Rinne mit Fallrohr
    t = 0.05
    box(mb, (-L / 2, D1 - t, ZR0), (L / 2, D1, ZR1), "StopSteel")
    box(mb, (-L / 2, D0, ZR0), (L / 2, D0 + t, ZR1), "StopSteel")
    box(mb, (-L / 2, D0 + t, ZR0), (-L / 2 + t, D1 - t, ZR1), "StopSteel")
    box(mb, (L / 2 - t, D0 + t, ZR0), (L / 2, D1 - t, ZR1), "StopSteel")
    box(mb, (-L / 2 - 0.006, D1, ZR1 - 0.012), (L / 2 + 0.006, D1 + 0.012, ZR1 + 0.004), "StopSteelLight")   # Tropfkante
    for x in xs:
        box(mb, (x - 0.03, D0 + t, ZR0 + 0.01), (x + 0.03, D1 - t, ZR0 + 0.075), "StopSteel")
    for y in (YB, YF):
        box(mb, (-L / 2 + t, y - 0.03, ZR0), (L / 2 - t, y + 0.03, ZR0 + 0.06), "StopSteel")
    zg = ZR0 + 0.082
    for i in range(n_fields):
        x0, x1 = xs[i] + 0.032, xs[i + 1] - 0.032
        mb.poly([(x0, D0 + t, zg), (x1, D0 + t, zg), (x1, D1 - t, zg), (x0, D1 - t, zg)], "StopGlassRoof",
                outward=(0, 0, 1))
        box(mb, (xs[i + 1] - 0.035, D0 + t, zg - 0.004), (xs[i + 1] + 0.035, D1 - t, zg + 0.012), "StopSteel")
    box(mb, (xs[0] - 0.035, D0 + t, zg - 0.004), (xs[0] + 0.035, D1 - t, zg + 0.012), "StopSteel")
    # Rinne hinten (Kastenrinne) + Fallrohr am hinteren Endpfosten
    box(mb, (-L / 2, D0 - 0.07, ZR0 + 0.02), (L / 2, D0, ZR0 + 0.03), "RoofSheet")
    box(mb, (-L / 2, D0 - 0.075, ZR0 + 0.02), (L / 2, D0 - 0.068, ZR0 + 0.09), "RoofSheet")
    for xe in (-L / 2, L / 2 - 0.006):
        box(mb, (xe, D0 - 0.07, ZR0 + 0.02), (xe + 0.006, D0, ZR0 + 0.09), "RoofSheet")
    xr = xs[-1] + 0.0
    yr = YB - PD / 2 - 0.03
    tube(mb, [(xr, D0 - 0.035, ZR0 + 0.025), (xr, D0 - 0.035, ZR0 - 0.06), (xr, yr, ZR0 - 0.16), (xr, yr, 0.06),
              (xr, yr - 0.05, 0.02)], 0.022, "StopSteelLight", seg=8, cap1=True)
    for zc in (0.5, 1.4, 2.1):
        bx(mb, (xr, yr + 0.012, zc), (0.06, 0.03, 0.02), "StopSteel")
    # LED-Leisten unter dem Dach (vorn und Mitte)
    for yl in (D1 - t - 0.09, -0.12):
        box(mb, (-L / 2 + 0.25, yl, ZR0 - 0.03), (L / 2 - 0.25, yl + 0.07, ZR0 + 0.005), "StopSteel")
        zl = ZR0 - 0.0305
        mb.poly([(-L / 2 + 0.28, yl + 0.012, zl), (L / 2 - 0.28, yl + 0.012, zl),
                 (L / 2 - 0.28, yl + 0.058, zl), (-L / 2 + 0.28, yl + 0.058, zl)],
                "ShelterLightEmit", outward=(0, 0, -1))
    # --- Rückwand: Glasfelder mit Klemmhaltern, Kopfriegel, Kontraststreifen
    GZ0, GZ1 = 0.12, 2.26
    for i in range(n_fields):
        x0, x1 = xs[i] + PW / 2 + 0.025, xs[i + 1] - PW / 2 - 0.025
        glass_pane(mb, "y", YB, x0, x1, GZ0, GZ1, marks=(1.05, 1.50))
        for xx, sg in ((x0, -1), (x1, 1)):
            for zc in (0.35, 1.20, 2.05):
                bx(mb, (xx + sg * 0.004, YB, zc), (0.06, 0.036, 0.09), "StopSteelLight")
    box(mb, (xs[0], YB - 0.025, GZ1 + 0.02), (xs[-1], YB + 0.025, ZR0), "StopSteel")
    # --- Glasseitenwand am -X-Ende
    xw = xs[0]
    y0w, y1w = YB + PD / 2 + 0.025, YF - PD / 2 - 0.025
    glass_pane(mb, "x", xw, y0w, y1w, GZ0, GZ1, marks=(1.05, 1.50))
    for yy, sg in ((y0w, -1), (y1w, 1)):
        for zc in (0.35, 1.20, 2.05):
            bx(mb, (xw, yy + sg * 0.004, zc), (0.036, 0.06, 0.09), "StopSteelLight")
    box(mb, (xw - 0.025, YB, GZ1 + 0.02), (xw + 0.025, YF, ZR0), "StopSteel")
    # --- City-Light-Vitrine am +X-Ende (doppelseitig, 4/1-Plakat 1,19 x 1,75), Gehäuse 1,30 x 1,90 x 0,15
    VX0, VX1 = L / 2 - 0.24, L / 2 - 0.09
    VY0, VY1 = -0.60, 0.70
    VZ0, VZ1 = 0.12, 2.02
    for fy in (VY0 + 0.15, VY1 - 0.15):
        box(mb, (VX0 + 0.03, fy - 0.035, 0.0), (VX1 - 0.03, fy + 0.035, VZ0), "CityLightFrame", skip=("-z",))
        box(mb, (VX0 - 0.02, fy - 0.07, 0.0), (VX1 + 0.02, fy + 0.07, 0.012), "CityLightFrame", skip=("-z",))
    vyc = (VY0 + VY1) / 2
    PWD, PHT = 1.19, 1.75
    py0, py1 = vyc - PWD / 2, vyc + PWD / 2
    pz0 = VZ0 + 0.07
    pz1 = pz0 + PHT
    # Korpus (schmaler Rücken) + je Seite ein vorstehender Rahmen um das Plakat
    box(mb, (VX0 + 0.012, VY0 + 0.01, VZ0 + 0.01), (VX1 - 0.012, VY1 - 0.01, VZ1 - 0.01), "CityLightFrame")
    for side, xf in ((1, VX1), (-1, VX0)):
        xa, xb = (xf - 0.012, xf) if side > 0 else (xf, xf + 0.012)
        box(mb, (xa, VY0, VZ0), (xb, py0, VZ1), "CityLightFrame")
        box(mb, (xa, py1, VZ0), (xb, VY1, VZ1), "CityLightFrame")
        box(mb, (xa, py0, VZ0), (xb, py1, pz0), "CityLightFrame")
        box(mb, (xa, py0, pz1), (xb, py1, VZ1), "CityLightFrame")
        cell = posters[0] if side > 0 else posters[1]
        cu, cv = (cell % 2) * 0.5, 0.5 - (cell // 2) * 0.5      # UV-Zelle (v = 0 unten)

        def puv(y, z, sd, cu=cu, cv=cv):
            u = (y - py0) / PWD if sd > 0 else (py1 - y) / PWD
            return (cu + u * 0.5, cv + (z - pz0) / PHT * 0.5)
        xp = xf - side * 0.010
        yz_face(mb, xp, [(py0, pz0), (py1, pz0), (py1, pz1), (py0, pz1)], "PosterEmit", side, puv)
        yz_face(mb, xf - side * 0.003, [(py0, pz0), (py1, pz0), (py1, pz1), (py0, pz1)], "StopGlass", side)
    box(mb, (VX0 - 0.004, VY0 - 0.004, VZ1), (VX1 + 0.004, VY1 + 0.004, VZ1 + 0.02), "CityLightFrame")
    # --- Infovitrine an der Rückwand (innen): Rahmen, Aushang, Glas
    centers = [(xs[i] + xs[i + 1]) / 2 for i in range(n_fields)]
    ix = min(centers, key=lambda c: (abs(c + 0.3), c))
    IW, IH, ID = 1.00, 0.76, 0.045
    iz = 1.52
    iy0 = YB + 0.012
    vw, vh = 0.92, 0.68
    box(mb, (ix - IW / 2, iy0, iz - IH / 2), (ix + IW / 2, iy0 + 0.012, iz + IH / 2), "CityLightFrame")
    for (xa, xb, za, zb) in ((ix - IW / 2, ix - vw / 2, iz - IH / 2, iz + IH / 2), (ix + vw / 2, ix + IW / 2, iz - IH / 2, iz + IH / 2),
                             (ix - vw / 2, ix + vw / 2, iz - IH / 2, iz - vh / 2), (ix - vw / 2, ix + vw / 2, iz + vh / 2, iz + IH / 2)):
        box(mb, (xa, iy0 + 0.012, za), (xb, iy0 + ID, zb), "CityLightFrame")
    xz_face(mb, iy0 + 0.014, [(ix - vw / 2, iz - vh / 2), (ix + vw / 2, iz - vh / 2), (ix + vw / 2, iz + vh / 2),
                              (ix - vw / 2, iz + vh / 2)], "InfoBoard", 1, lambda x, z, s: (
        (ix + vw / 2 - x) / vw, (z - (iz - vh / 2)) / vh))
    xz_face(mb, iy0 + ID - 0.006, [(ix - vw / 2, iz - vh / 2), (ix + vw / 2, iz - vh / 2), (ix + vw / 2, iz + vh / 2),
                                   (ix - vw / 2, iz + vh / 2)], "StopGlass", 1)
    # --- Sitzbank: drei Lärchenlatten auf Stahlkonsolen, Edelstahl-Armbügel als Trenner
    for bxc, bl in benches:
        by0 = -0.56
        for k in range(3):
            y0 = by0 + k * 0.112
            lo, hi = (bxc - bl / 2, y0, 0.425), (bxc + bl / 2, y0 + 0.10, 0.465)
            box(mb, lo, hi, "BenchWood", skip=())
        # UV der Latten: Maserung längs x
        for fi in range(len(mb.f) - 18, len(mb.f)):
            vs = [mb.v[i] for i in mb.f[fi]]
            n = newell(vs)
            if abs(n.x) > max(abs(n.y), abs(n.z)):
                mb.uv[fi] = [(v.y * 3.0, v.z * 3.0) for v in vs]
            else:
                mb.uv[fi] = [(v.x * 0.8, (v.y + v.z) * 2.2) for v in vs]
        for lx in (bxc - bl / 2 + 0.18, bxc + bl / 2 - 0.18):
            box(mb, (lx - 0.025, by0 + 0.01, 0.385), (lx + 0.025, by0 + 0.32, 0.425), "StopSteel")
            box(mb, (lx - 0.03, by0 + 0.12, 0.012), (lx + 0.03, by0 + 0.20, 0.385), "StopSteel")
            box(mb, (lx - 0.07, by0 + 0.06, 0.0), (lx + 0.07, by0 + 0.26, 0.012), "StopSteel", skip=("-z",))
        ax = bxc
        tube(mb, [(ax, by0 + 0.02, 0.465), (ax, by0 + 0.02, 0.63), (ax, by0 + 0.06, 0.66), (ax, by0 + 0.27, 0.66),
                  (ax, by0 + 0.31, 0.63), (ax, by0 + 0.31, 0.465)], 0.014, "StopSteelLight", seg=6)
    # --- Namensblende auf dem Dach, vorn am Glas-Seitenwand-Ende
    NL = 2.0
    nx0 = -L / 2 + 0.10
    nx1 = nx0 + NL
    NY0, NY1 = D1 - 0.09, D1 - 0.01
    NZ0, NZ1 = ZR1, ZR1 + 0.16
    box(mb, (nx0, NY0, NZ0), (nx1, NY1, NZ1), "NameBlende")
    for ex in (nx0 - 0.03, nx1):
        box(mb, (ex, NY0 - 0.005, NZ0), (ex + 0.03, NY1 + 0.005, NZ1 + 0.005), "StopSteel")
    box(mb, (nx0 - 0.03, NY0 - 0.005, NZ1), (nx1 + 0.03, NY1 + 0.005, NZ1 + 0.012), "StopSteel")
    mb.build("Shelter")
    ncx = (nx0 + nx1) / 2
    nzc = (NZ0 + NZ1) / 2
    anchor("Anchor_Name", (ncx, NY1 + 0.002, nzc), (0, 1, 0), None, (NL - 0.10, 0.13),
           "Haltestellenname schwarz, Grotesk, Versalhöhe ≈ 70 mm, linksbündig")
    anchor("Anchor_Name_Back", (ncx, NY0 - 0.002, nzc), (0, -1, 0), None, (NL - 0.10, 0.13),
           "Rückseite (Gehweg)")
    anchor("Anchor_Light", (0.0, 0.0, ZR0 - 0.05), (0, 0, -1), None, None,
           "Lichtquelle der Dach-LED (nachts OmniLight/SpotLight nach unten)")
    for side, nm in ((1, "Anchor_Poster"), (-1, "Anchor_Poster_Back")):
        xx = VX1 + 0.01 if side > 0 else VX0 - 0.01
        anchor(nm, (xx, vyc, (pz0 + pz1) / 2), (side, 0, 0), None, (PWD, PHT),
               "City-Light-Plakat 4/1 (PosterEmit, Zelle aus shelter_posters.png)")
    anchor("Anchor_Ticket", (-L / 2 - 0.75, -0.30, 0.0), (0, 1, 0), None, None,
           "Standplatz Fahrkartenautomat (ticket_machine.glb) neben der Glasseitenwand, Front zum Gleis")
    extra = {
        "notes": "Wall/JCDecaux-Wartehalle Typ W1 (Flachdach-Glashalle): anthrazit #3D4241, Pfosten 60 x 80 mit "
                 "Fußplatten, Stirnband 120 mm, Dachverglasung auf Querträgern, Kastenrinne hinten mit Fallrohr; "
                 "Glasrückwand (10 mm ESG, grünliche Kante, Klemmhalter, Kontraststreifen bei 1,05/1,50 m), "
                 "offene Front zum Gleis (Godot -Z). Godot -X-Ende: Glasseitenwand + gelb-orange Namensblende "
                 "auf dem Dach; +X-Ende: doppelseitige City-Light-Vitrine (PosterEmit, nachts leuchtend). "
                 "Infovitrine (InfoBoard) hinter Glas an der Rückwand, Sitzbank aus Lärchenlatten mit "
                 "Edelstahlbügel. ShelterLightEmit = LED-Leisten unter dem Dach.",
        "length": L,
        "fields": n_fields,
        "name_blende": {"width": NL, "height": round(NZ1 - NZ0, 3), "text_area": [NL - 0.10, 0.13]},
        "poster": {"width": PWD, "height": PHT, "uv": "Zelle 2 x 2 in shelter_posters.png, Leserichtung je Seite"},
    }
    export(fname, extra)


# =============================================================================================== 4b. Automat
def build_ticket_machine():
    """Fahrkartenautomat (gelb mit grauer Front, 0,60 x 0,40 x 1,80 m), Front = Blender +Y (Gleis)."""
    new_scene()
    mb = MB()
    W, D, H = 0.60, 0.40, 1.80
    box(mb, (-W / 2 + 0.04, -D / 2 + 0.04, 0.0), (W / 2 - 0.04, D / 2 - 0.04, 0.10), "StopSteel", skip=("-z",))
    box(mb, (-W / 2, -D / 2, 0.10), (W / 2, D / 2, H), "TicketYellow", ch=0.008, omit=("+y",))
    # Dachhaube mit Überstand vorn
    box(mb, (-W / 2 - 0.015, -D / 2 - 0.01, H), (W / 2 + 0.015, D / 2 + 0.07, H + 0.035), "StopSteel", ch=0.007)
    # Frontplatte 0,50 x 1,30 leicht vorgesetzt; Bedienfelder liegen erhaben darauf, das Entnahmefach ist wirklich vertieft
    FW, FH = 0.50, 1.30
    fz1 = H - 0.08
    fz0 = fz1 - FH
    yf = D / 2 + 0.012
    for x0, x1, z0, z1 in ((-W / 2 + 0.008, -FW / 2, 0.108, H - 0.008), (FW / 2, W / 2 - 0.008, 0.108, H - 0.008), (-FW / 2, FW / 2, 0.108, fz0), (-FW / 2, FW / 2, fz1, H - 0.008)):
        xz_face(mb, D / 2, [(x0, z0), (x1, z0), (x1, z1), (x0, z1)], "TicketYellow", 1)
    box(mb, (-FW / 2 - 0.012, D / 2, fz0 - 0.012), (FW / 2 + 0.012, yf, fz1 + 0.012), "StopSteel", skip=("-y", "+y"), ch=0.0)
    PX = FW / 320.0                                          # Bildpunkte der Frontzeichnung (320 x 832) in Metern

    def fuv(x, z, sd):
        return ((FW / 2 - x) / FW, (z - fz0) / FH)

    def w(px, py):
        return FW / 2 - px * PX, fz1 - py * PX

    def flat(px0, py0, px1, py1, y, mk="TicketFront"):
        (xa, za), (xb, zb) = w(px0, py0), w(px1, py1)
        xz_face(mb, y, [(xa, za), (xb, za), (xb, zb), (xa, zb)], mk, 1, fuv)

    def slab(px0, py0, px1, py1, h, ch=0.003, y0=None, mk="TicketFront"):
        """Erhabenes Feld mit gefaster Kante, Zeichnung läuft durch"""
        y0 = yf if y0 is None else y0
        (xa, za), (xb, zb) = w(px0, py0), w(px1, py1)
        o = [(xa, za), (xb, za), (xb, zb), (xa, zb)]
        n = [(xa - ch, za - ch), (xb + ch, za - ch), (xb + ch, zb + ch), (xa - ch, zb + ch)]
        c = Vector(((xa + xb) / 2, y0, (za + zb) / 2))
        for i in range(4):
            j = (i + 1) % 4
            m = Vector(((o[i][0] + o[j][0]) / 2, y0, (o[i][1] + o[j][1]) / 2)) - c
            uv = [fuv(*n[i], 1), fuv(*n[j], 1)]
            mb.poly([(o[i][0], y0, o[i][1]), (o[j][0], y0, o[j][1]), (o[j][0], y0 + h - ch, o[j][1]), (o[i][0], y0 + h - ch, o[i][1])], mk,
                    [uv[0], uv[1], uv[1], uv[0]], outward=m)
            mb.poly([(o[i][0], y0 + h - ch, o[i][1]), (o[j][0], y0 + h - ch, o[j][1]), (n[j][0], y0 + h, n[j][1]), (n[i][0], y0 + h, n[i][1])], mk,
                    [uv[0], uv[1], uv[1], uv[0]], outward=m.normalized() + Vector((0, 1, 0)))
        xz_face(mb, y0 + h, n, mk, 1, fuv)

    # Tragplatte rund um das Entnahmefach (Bildpunkte 53..267 x 584..696)
    tx0, tx1, ty0, ty1 = 53, 267, 584, 696
    for q in ((0, 0, 320, ty0), (0, ty1, 320, 832), (0, ty0, tx0, ty1), (tx1, ty0, 320, ty1)):
        flat(*q, yf + 0.001)
    (xa, za), (xb, zb) = w(tx0, ty0), w(tx1, ty1)
    yb = yf - 0.095
    for P, o in (([(xa, yb, za), (xb, yb, za), (xb, yb, zb), (xa, yb, zb)], (0, 1, 0)), ([(xa, yb, za), (xb, yb, za), (xb, yf, za), (xa, yf, za)], (0, 0, -1)),
                 ([(xa, yb, zb), (xb, yb, zb), (xb, yf, zb), (xa, yf, zb)], (0, 0, 1)), ([(xa, yb, za), (xa, yb, zb), (xa, yf, zb), (xa, yf, za)], (-1, 0, 0)),
                 ([(xb, yb, za), (xb, yb, zb), (xb, yf, zb), (xb, yf, za)], (1, 0, 0))):
        mb.poly(P, "BinInside", outward=o)
    for z0, z1, x0, x1 in ((za, za + 0.014, xb - 0.014, xa + 0.014), (zb - 0.014, zb, xb - 0.014, xa + 0.014), (zb, za, xa, xa + 0.014), (zb, za, xb - 0.014, xb)):
        box(mb, (x0, yf, z0), (x1, yf + 0.012, z1), "StopSteel", skip=("-y",), ch=0.003)
    # Klappe aus Kunststoff, leicht nach innen gekippt
    mb.poly([(xa - 0.003, yf - 0.006, za - 0.002), (xb + 0.003, yf - 0.006, za - 0.002), (xb + 0.003, yf - 0.045, zb + 0.045), (xa - 0.003, yf - 0.045, zb + 0.045)],
            "TimetableFrame", outward=(0, 1, -0.4))
    cyl(mb, (xa - 0.003, yf - 0.006, za - 0.004), (xb + 0.003, yf - 0.006, za - 0.004), 0.004, "StopSteelLight", seg=8, caps=False)
    # Tastenfeld, Schein- und Münzeinwurf, Hinweisschild
    slab(28, 358, 141, 512, 0.007)
    for i in range(3):
        for j in range(4):
            slab(38.5 + 32 * i, 368.5 + 34.5 * j, 62.5 + 32 * i, 392.5 + 34.5 * j, 0.0055, 0.0018, yf + 0.007)
    slab(172, 358, 292, 422, 0.012)
    slab(172, 442, 292, 512, 0.010)
    slab(28, 742, 292, 794, 0.004, 0.0015)
    for q, y in (((184, 384, 281, 397), 0.012), ((43, 340, 130, 355), 0.0)):      # Lippen über und unter dem Schlitz
        (x1, z1), (x0, z0) = w(q[0], q[1]), w(q[2], q[3])
        for za_, zb_ in ((z1 - 0.004, z1 + 0.004), (z0 - 0.004, z0 + 0.004)):
            box(mb, (x0, yf + y, za_), (x1, yf + y + 0.010, zb_), "StopSteelLight", skip=("-y",), ch=0.002)
    cx, cz = w(256, 477)
    cyl(mb, (cx, yf + 0.010, cz), (cx, yf + 0.017, cz), 0.028, "StopSteelLight", seg=20)
    box(mb, (cx - 0.0025, yf + 0.0165, cz - 0.019), (cx + 0.0025, yf + 0.0178, cz + 0.019), "BinInside", skip=("-y",), ch=0.0)
    # Kartenleser neben dem Bildschirmrahmen, Sprechtaste mit Lautsprecherlochung
    cx, cz = w(232, 536)
    cyl(mb, (cx, yf, cz), (cx, yf + 0.006, cz), 0.015, "StopSteelLight", seg=16)
    cyl(mb, (cx, yf + 0.006, cz), (cx, yf + 0.011, cz), 0.010, "TicketYellow", seg=16)
    for i in range(5):
        for j in range(3):
            px, pz = w(58 + 9 * i, 528 + 9 * j)
            cyl(mb, (px, yf, pz), (px, yf + 0.0014, pz), 0.0026, "BinInside", seg=6)
    # Bildschirm (Texturbereich 0,06..0,44 x 0,165..0,485 von oben) als eigene, nachts leuchtende Fläche in tiefem Rahmen
    sx0, sx1 = -FW / 2 + 0.06, -FW / 2 + 0.44
    sz1, sz0 = fz1 - 0.165, fz1 - 0.485
    box(mb, (sx0 - 0.02, yf, sz0 - 0.02), (sx1 + 0.02, yf + 0.018, sz0), "StopSteel", skip=("-y",), ch=0.004)
    box(mb, (sx0 - 0.02, yf, sz1), (sx1 + 0.02, yf + 0.045, sz1 + 0.012), "StopSteel", skip=("-y",), ch=0.003)      # Blendschutz
    for xa, xb in ((sx0 - 0.02, sx0), (sx1, sx1 + 0.02)):
        box(mb, (xa, yf, sz0), (xb, yf + 0.022, sz1), "StopSteel", skip=("-y",), ch=0.004)
    xz_face(mb, yf + 0.003, [(sx0, sz0), (sx1, sz0), (sx1, sz1), (sx0, sz1)], "PosterEmitTicket", 1, fuv)
    # Türfuge rundum (Front ist die Tür), Scharniere, zwei Schlösser
    for side in (-1, 1):
        yz_face(mb, side * (W / 2 + 0.0008), [(D / 2 - 0.040, 0.13), (D / 2 - 0.036, 0.13), (D / 2 - 0.036, H - 0.02), (D / 2 - 0.040, H - 0.02)], "BinInside", side)
    for z in (0.32, 0.95, 1.58):
        cyl(mb, (W / 2 + 0.004, D / 2 - 0.038, z), (W / 2 + 0.004, D / 2 - 0.038, z + 0.09), 0.007, "StopSteelLight", seg=8)
    for z in (0.55, 1.35):
        cyl(mb, (-W / 2, D / 2 - 0.075, z), (-W / 2 - 0.004, D / 2 - 0.075, z), 0.013, "StopSteelLight", seg=14)
        box(mb, (-W / 2 - 0.0046, D / 2 - 0.0765, z - 0.006), (-W / 2 - 0.004, D / 2 - 0.0735, z + 0.006), "BinInside", ch=0.0)
    # Lüftung: ausgestellte Lamellen statt aufgemalter Striche
    for side in (-1, 1):
        for k in range(6):
            z = 0.28 + k * 0.030
            x0 = side * W / 2
            mb.poly([(x0, -0.13, z + 0.020), (x0, 0.09, z + 0.020), (x0 + side * 0.008, 0.09, z + 0.004), (x0 + side * 0.008, -0.13, z + 0.004)], "TicketYellow", outward=(side, 0, 0.6))
            mb.poly([(x0 + side * 0.001, -0.13, z + 0.004), (x0 + side * 0.001, 0.09, z + 0.004), (x0 + side * 0.008, 0.09, z + 0.004), (x0 + side * 0.008, -0.13, z + 0.004)], "BinInside", outward=(0, 0, -1))
            for y in (-0.13, 0.09):
                mb.poly([(x0, y, z + 0.020), (x0 + side * 0.008, y, z + 0.004), (x0, y, z + 0.004)], "TicketYellow", outward=(0, y + 0.02, 0))
    mb.build("TicketMachine", smooth_angle=30.0)
    extra = {"notes": "DVB-Fahrkartenautomat (frei gestaltet nach Recherche A2: gelb #F2B21B mit grauer Front, "
                      "≈ 0,6 x 0,4 x 1,8 m), Front mit Bildschirm = Godot -Z. PosterEmitTicket = Bildschirm "
                      "(nachts leuchtend wie die Vitrinen).",
             "size": [W, H, D]}
    export("ticket_machine.glb", extra)


# =============================================================================================== 5. Schutzgitter
def build_rail():
    new_scene()
    mb = MB()
    SEGL = 2.0
    HX = 0.95                 # Pfostenachse
    H = 1.00
    RT = 0.025                # Rohr Ø 50 mm
    RBD = 0.14                # Biegeradius oben
    path = [(-HX, 0, 0.0), (-HX, 0, H - RBD)]
    for i in range(1, 6):
        a = math.radians(90 * i / 6)
        path.append((-HX + RBD - RBD * math.cos(a), 0, H - RBD + RBD * math.sin(a)))
    path.append((HX - RBD, 0, H))
    for i in range(1, 6):
        a = math.radians(90 * i / 6)
        path.append((HX - RBD + RBD * math.sin(a), 0, H - RBD + RBD * math.cos(a)))
    path.append((HX, 0, 0.0))
    tube(mb, path, RT, "RailSteel", seg=8)
    cyl(mb, (-HX, 0, 0.12), (HX, 0, 0.12), 0.02, "RailSteel", seg=8, caps=False)
    for x in (-HX, HX):
        box(mb, (x - 0.07, -0.07, 0.0), (x + 0.07, 0.07, 0.012), "RailSteel", skip=("-z",))
    # Füllplatte (Blech) mit Haltern
    px0, px1 = -HX + 0.06, HX - 0.06
    pz0, pz1 = 0.18, H - 0.07
    box(mb, (px0, -0.002, pz0), (px1, 0.002, pz1), "RailPanel")
    for x in (px0 + 0.01, px1 - 0.01):
        for z in (pz0 + 0.08, pz1 - 0.08):
            sgn = -1 if x < 0 else 1
            box(mb, (min(x, sgn * (HX - 0.01)), -0.008, z - 0.02), (max(x, sgn * (HX - 0.01)), 0.008, z + 0.02),
                "RailSteel")
    mb.build("Rail")
    extra = {
        "notes": "Schutzgitter-Segment wie an Dresdner Haltestelleninseln (z. B. Julius-Vahlteich-Straße): "
                 "Rundrohrrahmen Ø 50 mm anthrazit mit gebogenen oberen Ecken, graue Blech-Füllplatte, "
                 "Fußplatten. Länge entlang Godot X, im Raster segment_length aneinanderreihen (10 cm Fuge "
                 "zwischen den Rahmen ist Absicht). Symmetrisch, Vorderseite (Fahrbahn) = Godot -Z.",
        "segment_length": SEGL,
        "height": H,
    }
    export("platform_rail.glb", extra)


# =============================================================================================== 6. Abfallbehälter
def build_bin_steel():
    new_scene()
    mb = MB()
    R = 0.175
    seg = 40
    Z0 = 0.04

    def ztop(y):
        return 0.975 - 0.45 * y      # vorn (+Y) niedrig, hinten hoch (≈ 24°)

    # Sockel
    lathe(mb, [(0.0, 0.0), (R - 0.01, 0.0), (R - 0.01, Z0), (0.0, Z0)], "BinBase", seg=seg)
    # Mantel mit schrägem Abschluss; vorderes Segment unterhalb des Deckels = Einwurföffnung (dunkel)
    ring_lo, ring_mid, ring_hi = [], [], []
    for k in range(seg):
        a = 2 * math.pi * (k + 0.5) / seg
        x, y = R * math.cos(a), R * math.sin(a)
        zt = ztop(y)
        ring_lo.append(mb.vert((x, y, Z0)))
        ring_mid.append(mb.vert((x, y, zt - 0.075)))
        ring_hi.append(mb.vert((x, y, zt)))
    for k in range(seg):
        k2 = (k + 1) % seg
        a = 2 * math.pi * (k + 1.0) / seg
        out = Vector((math.cos(a), math.sin(a), 0))
        mb.face([ring_lo[k], ring_lo[k2], ring_mid[k2], ring_mid[k]], "BinSteel", outward=out)
        front = math.sin(a) > 0.55
        mb.face([ring_mid[k], ring_mid[k2], ring_hi[k2], ring_hi[k]], "BinInside" if front else "BinSteel",
                outward=out)
    # Deckel: elliptische Scheibe in der Schrägebene, leicht überstehend
    ring_t, ring_b = [], []
    for k in range(seg):
        a = 2 * math.pi * (k + 0.5) / seg
        x, y = (R + 0.008) * math.cos(a), (R + 0.008) * math.sin(a)
        ring_b.append(mb.vert((x, y, ztop(y) - 0.004)))
        ring_t.append(mb.vert((x, y, ztop(y) + 0.018)))
    for k in range(seg):
        k2 = (k + 1) % seg
        a = 2 * math.pi * (k + 1.0) / seg
        mb.face([ring_b[k], ring_b[k2], ring_t[k2], ring_t[k]], "BinLid", outward=(math.cos(a), math.sin(a), 0))
    mb.face(ring_t, "BinLid", outward=(0, 0.45, 1))
    mb.face(ring_b, "BinLid", outward=(0, -0.45, -1))
    # Umgebördelte Ringe oben und unten, senkrechter Falz, Schloss, Ascherblech an der Einwurfkante
    for z, r in ((Z0 + 0.012, 0.006), (Z0 + 0.055, 0.004)):
        tube(mb, [((R + 0.001) * math.cos(2 * math.pi * i / seg), (R + 0.001) * math.sin(2 * math.pi * i / seg), z) for i in range(seg)], r, "BinSteel", seg=6, closed=True)
    lip = []
    for i in range(15):
        a = math.radians(34 + (146 - 34) * i / 14)
        x, y = (R + 0.001) * math.cos(a), (R + 0.001) * math.sin(a)
        lip.append((x, y, ztop(y) - 0.077))
    tube(mb, lip, 0.005, "BinSteel", seg=8, cap0=True, cap1=True)
    box(mb, (-0.012, -R - 0.004, Z0 + 0.06), (0.012, -R + 0.004, ztop(-R) - 0.09), "BinSteel", ch=0.0015)
    for a in (-62.0,):
        c, q = math.cos(math.radians(a)), math.sin(math.radians(a))
        cyl(mb, (R * c, R * q, 0.80), ((R + 0.006) * c, (R + 0.006) * q, 0.80), 0.011, "BinLid", seg=12)
    mb.build("Bin", smooth_angle=50.0)
    extra = {"notes": "Edelstahl-Abfallbehälter Ø 0,35 m mit schräg abgeschnittenem Deckel (Tram-Bahnsteige, "
                      "z. B. Walpurgisstraße). Einwurf (dunkel) unter der niedrigen Deckelkante vorn = Godot -Z."}
    export("stop_bin.glb", extra)


def build_bin_city():
    new_scene()
    mb = MB()
    # leicht nach unten verjüngter Korpus
    bw0, bd0, bw1, bd1 = 0.40, 0.30, 0.45, 0.35
    Z0, Z1 = 0.02, 0.86
    # gerundete Ecken, zwei Sicken und ein Randwulst wie bei gespritztem Kunststoff
    def ring(z, grow=0.0):
        t = (z - Z0) / (Z1 - Z0)
        hx, hy = (bw0 + (bw1 - bw0) * t) / 2 + grow, (bd0 + (bd1 - bd0) * t) / 2 + grow
        rc = 0.035
        return [(sx * (hx - rc) + rc * math.cos(a), sy * (hy - rc) + rc * math.sin(a), z)
                for sx, sy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for a in [math.radians(a0 + 22.5 * i) for i in range(5)]]
    prof = [(Z0, -0.006), (Z0 + 0.008, 0.0), (0.24, 0.0), (0.245, -0.004), (0.262, -0.004), (0.267, 0.0), (0.60, 0.0), (0.605, -0.004), (0.622, -0.004), (0.627, 0.0),
            (Z1 - 0.045, 0.0), (Z1 - 0.040, 0.009), (Z1 - 0.006, 0.009), (Z1, 0.004)]
    R_ = [[mb.vert(p) for p in ring(z, q)] for z, q in prof]
    n = len(R_[0])
    for A, B in zip(R_[:-1], R_[1:]):
        for i in range(n):
            j = (i + 1) % n
            f = [A[i], A[j], B[j], B[i]]
            c = sum((mb.v[k] for k in f), Vector()) / 4
            mb.face(f, "BinGrey", outward=(c.x, c.y, 0))
    mb.face(R_[0], "BinGrey", outward=(0, 0, -1))
    mb.face(R_[-1], "BinGrey", outward=(0, 0, 1))
    box(mb, (-bw0 / 2 + 0.03, -bd0 / 2 + 0.03, 0.0), (bw0 / 2 - 0.03, bd0 / 2 - 0.03, Z0), "BinBase", skip=("-z",))
    # Deckel orange mit Einwurfhaube vorn
    box(mb, (-0.25, -0.20, Z1), (0.25, 0.20, Z1 + 0.05), "BinLidOrange", ch=0.008)
    box(mb, (-0.17, -0.12, Z1 + 0.05), (0.17, 0.10, Z1 + 0.09), "BinLidOrange", ch=0.006)
    box(mb, (-0.145, 0.098, Z1 + 0.084), (0.145, 0.128, Z1 + 0.090), "BinLidOrange", ch=0.002)      # Regenlippe
    for x in (-0.14, 0.14):
        cyl(mb, (x - 0.03, -0.202, Z1 + 0.012), (x + 0.03, -0.202, Z1 + 0.012), 0.008, "BinBase", seg=8)      # Scharniere
    cyl(mb, (0, bd1 / 2 + 0.008, Z1 - 0.12), (0, bd1 / 2 + 0.002, Z1 - 0.12), 0.012, "StopSteelLight", seg=12)      # Schloss
    xz_face(mb, 0.1005, [(-0.13, Z1 + 0.055), (0.13, Z1 + 0.055), (0.13, Z1 + 0.085), (-0.13, Z1 + 0.085)],
            "BinInside", 1)
    mb.build("Bin", smooth_angle=40.0)
    extra = {"notes": "Abfallbehälter der Stadtreinigung: grauer, nach unten verjüngter Korpus, oranger Deckel "
                      "mit Einwurfhaube vorn (Godot -Z), ≈ 0,45 x 0,35 x 0,95 m (z. B. Fritz-Förster-Platz)."}
    export("stop_bin_city.glb", extra)


# =============================================================================================== Ablauf
build_mast()
build_dfi_small()
build_dfi_large()
build_shelter(4.0, "wall_shelter.glb", 3, posters=(1, 2))
build_shelter(6.0, "wall_shelter_long.glb", 4, front_mid=True, benches=((-1.35, 1.6), (0.95, 1.6)), posters=(0, 3))
build_ticket_machine()
build_rail()
build_bin_steel()
build_bin_city()

man = {
    "generator": "tools/blender/stops/build_stops.py (Texturen: make_stop_textures.py)",
    "coordinates": "Godot-Koordinaten in Metern, +Y oben, Vorderseite (Gleis/Fahrbahn) = -Z, Ursprung am "
                   "Fußpunkt. footprint = Bodenprojektion der Bounding-Box. Anker: position = Modellraum, local_position = relativ zum Elternknoten, normal = "
                   "Blickrichtung (lokale +Z des Leerknotens), size = [Breite, Höhe] der Text-/Anzeigefläche.",
    "models": MANIFEST,
}
with open(os.path.join(OUT, "MANIFEST.json"), "w", encoding="utf-8") as fh:
    json.dump(man, fh, ensure_ascii=False, indent=2)
print("[stops] fertig:", OUT)
