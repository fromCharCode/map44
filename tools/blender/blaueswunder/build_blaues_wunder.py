"""Blaues Wunder (Loschwitzer Brücke, Dresden, 1891-93, Claus Koepcke) - prozeduraler Stahlüberbau.

Versteifte Hängebrücke / Hängefachwerk mit 3 Gelenken ohne Strompfeiler: je Hauptträger vier dreieckige
Fachwerkwände; die Pylone (senkrechte Dreieckskanten, Gitterstützen mit vorgesetztem Aufstieg und
Türmchen) stehen auf Sandsteinpfeilern an den Ufern, Mittelgelenk in Feldmitte, Gehwege (seit 1935) außen
auf Konsolen. Maße: Mittelöffnung 146,68 m, Fahrbahn 10,20 m (de.wikipedia); Obergurtverlauf, Pylonhöhe,
Trägerabstand und Gehwegbreiten aus GeoSN-DOM1 (dl-de/by-2.0) gemessen (siehe blaues_wunder.json "notes").

Koordinaten (Blender): X quer (+X = oberstrom/SO), Y längs (+Y = Loschwitz/NO, wird Godot -Z), Z oben.
Ursprung = Brückenmitte (Mittelgelenk) auf Fahrbahnoberkante. Fahrbahn selbst ist NICHT enthalten (Spiel nutzt
LoD2-Deck); Gehwegbeläge, Geländer, Leuchten, Pfeiler, Treppen und Türmchen sind enthalten.

Materialien: BridgeSteelBlue, BridgeRail, BridgeStone, BridgeWood (Bohlenbelag), BridgeTimber (Bohlenschranke an der
Fahrbahn), BridgeDark, BridgeLampGlass, BridgeMesh (Maschendraht der Aufstiege).
Die Füllstäbe der Gehweggeländer stehen nicht im Modell: Das Skript schreibt ihre Linien nach <out>_rails.json, das Spiel
setzt dort Einzelstäbe in der Nähe und eine flimmerfreie Füllung in der Ferne (scripts/bridge_parts.gd, wonder_fill).
Leerknoten LampLight_### an jeder Laterne (für Punktlichter im Spiel).

Aufruf: flatpak run --filesystem=host org.blender.Blender -b --python build_blaues_wunder.py -- <out.glb>
Keine fremden Modelle/Texturen.
"""
import bpy, bmesh, sys, os, math, json
from mathutils import Vector

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = ARGS[0] if ARGS else "blaues_wunder.glb"

# ------------------------------------------------------------------------------------------------ Maße
XT = 6.18                 # halber Hauptträgerabstand (Trägerachsen bei ±6,18 m; DOM1: -6,0 / +6,35)
YP = 73.34                # Pylonachse = halbe Mittelöffnung (146,68 m)
PC = 73.34 / 12.0         # Feldweite Mittelöffnung (12 Felder je Hälfte, DOM-Querverbände ~6,1 m)
PS = 6.25                 # Feldweite Seitenöffnung (10 Felder)
YK = YP - 9 * PC          # Knick in der Mittelöffnung (Übergang ins niedrige Mittelstück, 18,34 m)
YKS = YP + 9 * PS         # Knick Seitenöffnung (Obergurt läuft in den Ankerkasten über)
YE = YP + 10 * PS         # Trägerende (135,84 m)
BC = 0.45                 # Oberkante Untergurt über Fahrbahn
TOP_LOW = 2.2             # Oberkante niedriges Mittelstück (DOM: 2,1-2,2 m)
TOP_END = 1.35            # Oberkante Ankerkasten am Ende (DOM: 1,3 m)
CH = 0.9                  # Obergurt-Höhe
SW_Z = 0.21               # Gehwegoberfläche über Fahrbahn (DOM: +0,21)
SW_IN = XT + 0.55         # Gehweg Innenkante
SW_OUT = 9.85             # Gehweg Außenkante (DOM 99%-Kante ±10,3 inkl. Pixelsaum)
CLEAR = 5.0               # Unterkante Querriegel über Fahrbahn
# Überhöhung: Fahrbahnhöhe im Spiel (Deckmesh der Kachel 416_5656) über Station y, Bezug 4,42 m (blaues_wunder.json).
# Ohne sie steckten Gehwege und Geländer in Brückenmitte 1,6 m tief in der Fahrbahn.
DECK = [(-150, 4.53), (-135, 4.65), (-115, 4.815), (-105, 4.96), (-85, 5.48), (-75, 5.74), (-65, 5.86), (-35, 5.94), (-5, 6.02), (5, 6.045),
        (15, 6.04), (55, 6.01), (65, 5.94), (75, 5.78), (95, 5.485), (135, 4.97), (150, 4.77)]


def camber(y):
    y = max(DECK[0][0], min(DECK[-1][0], y))
    for (y0, z0), (y1, z1) in zip(DECK[:-1], DECK[1:]):
        if y <= y1:
            return z0 + (z1 - z0) * (y - y0) / (y1 - y0) - 4.42
    return DECK[-1][1] - 4.42


def top_h(a):
    """Oberkante Obergurt über Fahrbahn bei |Y| = a (aus DOM1 gefittet, Median-Abweichung 0,2 m)."""
    a = abs(a)
    if a <= YK:
        return TOP_LOW
    if a <= YP:
        x = YP - a
        return 24.2 - 0.521 * x + 0.0022 * x * x
    if a <= YKS:
        x = a - YP
        return 24.2 - 0.4906 * x + 0.0015 * x * x
    return TOP_END


def zc(a):
    """Obergurt-Schwerachse."""
    return top_h(a) - CH / 2


# ------------------------------------------------------------------------------------------------ Materialien
def srgb(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


def mat(name, hexc, rough=0.5, metal=0.0, emit=None, alpha=1.0, double=False):
    m = bpy.data.materials.new(name)
    try:
        m.use_nodes = True
    except Exception:
        pass
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*srgb(hexc), 1.0)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = (*srgb(emit), 1.0)
        b.inputs["Emission Strength"].default_value = 1.0
    if alpha < 1.0:
        b.inputs["Alpha"].default_value = alpha
        for attr, val in (("blend_method", "BLEND"), ("surface_render_method", "BLENDED")):
            try:
                setattr(m, attr, val)
            except Exception:
                pass
    m.use_backface_culling = not double
    m.diffuse_color = (*srgb(hexc), alpha)
    return m


bpy.ops.wm.read_factory_settings(use_empty=True)
MATS = {
    "steel": mat("BridgeSteelBlue", "#94BACD", rough=0.6),
    "plate": mat("BridgeSteelPlate", "#94BACD", rough=0.6),
    "rail": mat("BridgeRail", "#80B1D2", rough=0.5, double=True),
    "stone": mat("BridgeStone", "#A39579", rough=0.92),
    "wood": mat("BridgeWood", "#71665A", rough=0.85),
    "timber": mat("BridgeTimber", "#6B5A4C", rough=0.88),
    "dark": mat("BridgeDark", "#3B4449", rough=0.55),
    "lamp": mat("BridgeLampGlass", "#F4E7C8", rough=0.2, emit="#FFE2A6"),
    "mesh": mat("BridgeMesh", "#94BACD", rough=0.6, double=True),
}


# ------------------------------------------------------------------------------------------------ Geometrie-Sammler
class Geo:
    def __init__(self, name):
        self.name = name
        self.v = []
        self.f = []
        self.m = []

    def add(self, verts, faces, m):
        o = len(self.v)
        self.v.extend(tuple(p) for p in verts)
        for fc in faces:
            self.f.append([o + i for i in fc])
            self.m.append(m)


GEOS = {}


def geo(name):
    if name not in GEOS:
        GEOS[name] = Geo(name)
    return GEOS[name]


V = Vector
XA, YA, ZA = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1))


def _frame(a, side):
    u = side - a * side.dot(a)
    if u.length < 1e-6:
        u = ZA - a * ZA.dot(a)
        if u.length < 1e-6:
            u = XA - a * XA.dot(a)
    u.normalize()
    return u, a.cross(u)


def box(g, m, p0, p1, w, d, side=XA, caps=True):
    """Stab von p0 nach p1, Breite w entlang 'side' (senkrecht zur Achse projiziert), Dicke d senkrecht dazu."""
    p0, p1 = V(p0), V(p1)
    ax = p1 - p0
    if ax.length < 1e-4:
        return
    a = ax.normalized()
    u, v = _frame(a, V(side))
    hw, hd = w / 2, d / 2
    ring = [u * hw + v * hd, -u * hw + v * hd, -u * hw - v * hd, u * hw - v * hd]
    vs = [p0 + r for r in ring] + [p1 + r for r in ring]
    fs = [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)]
    if caps:
        fs += [[3, 2, 1, 0], [4, 5, 6, 7]]
    g.add(vs, fs, m)


def aabb(g, m, mn, mx):
    x0, y0, z0 = mn
    x1, y1, z1 = mx
    vs = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    fs = [[3, 2, 1, 0], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]]
    g.add(vs, fs, m)


def hexa(g, m, bot, top):
    """Quader aus 4 Unter- und 4 Oberecken (jeweils gegen den Uhrzeigersinn von oben)."""
    vs = list(bot) + list(top)
    fs = [[3, 2, 1, 0], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]]
    g.add(vs, fs, m)


def sweep(g, m, pts, w, d, sides=None, side=XA, caps=True, ridge=0.0):
    """Kastenprofil entlang Polylinie mit Gehrung; w entlang side (je Punkt oder fest), d senkrecht dazu.
    ridge > 0: Satteldach-Abdeckung (Obergurt), Profil nach oben ausgerichtet."""
    pts = [V(p) for p in pts]
    n = len(pts)
    if n < 2:
        return
    vs = []
    for i in range(n):
        if i == 0:
            t = (pts[1] - pts[0]).normalized()
            k = 1.0
        elif i == n - 1:
            t = (pts[-1] - pts[-2]).normalized()
            k = 1.0
        else:
            d0 = (pts[i] - pts[i - 1]).normalized()
            d1 = (pts[i + 1] - pts[i]).normalized()
            t = (d0 + d1)
            t = t.normalized() if t.length > 1e-6 else d1
            k = 1.0 / max(0.35, t.dot(d1))
        sd = V(sides[i]) if sides is not None else V(side)
        u, v = _frame(t, sd)
        if ridge > 0 and v.z < 0:
            u, v = -u, -v
        hw, hd = w / 2, d / 2 * k
        ring = [u * hw + v * hd]
        if ridge > 0:
            ring.append(v * (hd + ridge * k))
        ring += [-u * hw + v * hd, -u * hw - v * hd, u * hw - v * hd]
        vs += [pts[i] + r for r in ring]
    r = 5 if ridge > 0 else 4
    fs = []
    for i in range(n - 1):
        o = r * i
        fs += [[o + j, o + (j + 1) % r, o + r + (j + 1) % r, o + r + j] for j in range(r)]
    if caps:
        o = r * (n - 1)
        fs += [list(range(r - 1, -1, -1)), list(range(o, o + r))]
    g.add(vs, fs, m)


def frustum(g, m, c, r0, r1, z0, z1, n=12, caps=(True, True), rot=0.0):
    cx, cy = c
    vs = []
    for z, r in ((z0, r0), (z1, r1)):
        for i in range(n):
            t = rot + 2 * math.pi * i / n
            vs.append((cx + r * math.cos(t), cy + r * math.sin(t), z))
    fs = [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)]
    if caps[0]:
        fs.append(list(range(n - 1, -1, -1)))
    if caps[1] and r1 > 1e-4:
        fs.append(list(range(n, 2 * n)))
    g.add(vs, fs, m)


def prism_xy(g, m, poly, z0, z1):
    """Prisma aus Grundriss-Polygon (gegen Uhrzeigersinn von oben)."""
    n = len(poly)
    vs = [(x, y, z0) for x, y in poly] + [(x, y, z1) for x, y in poly]
    fs = [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)]
    fs += [list(range(n - 1, -1, -1)), list(range(n, 2 * n))]
    g.add(vs, fs, m)


def prism_xz(g, m, poly, y0, y1):
    """Prisma aus Profil in der X-Z-Ebene (gegen Uhrzeigersinn mit X nach rechts, Z nach oben), längs Y."""
    n = len(poly)
    # Blick von -Y: X rechts, Z oben -> Normale -Y für die Fläche bei y0
    vs = [(x, y0, z) for x, z in poly] + [(x, y1, z) for x, z in poly]
    fs = [[i, n + i, n + (i + 1) % n, (i + 1) % n] for i in range(n)]
    fs += [list(range(n)), list(range(2 * n - 1, n - 1, -1))]
    g.add(vs, fs, m)


def prism_yz(g, m, poly, x0, x1):
    """Prisma aus Profil in der Y-Z-Ebene (gegen Uhrzeigersinn mit Y nach rechts, Z oben = Blick von +X), quer X."""
    n = len(poly)
    vs = [(x1, y, z) for y, z in poly] + [(x0, y, z) for y, z in poly]
    fs = [[i, n + i, n + (i + 1) % n, (i + 1) % n] for i in range(n)]
    fs += [list(range(n)), list(range(2 * n - 1, n - 1, -1))]
    g.add(vs, fs, m)


def quad(g, m, p0, p1, p2, p3):
    g.add([p0, p1, p2, p3], [[0, 1, 2, 3]], m)


S = "Superstructure"
STEEL = MATS["steel"]

# ------------------------------------------------------------------------------------------------ Knoten
SIGNS = (-1.0, 1.0)
CENTER_NODES = [YP - PC * k for k in range(10)]            # 0 = Pylon … 9 = Knick
SIDE_NODES = [YP + PS * k for k in range(11)]              # 0 = Pylon … 9 = Knick, 10 = Ende
LOW_NODES = [YK - j * PC / 2 for j in range(7)]            # Mittelstück, 6 = Mittelgelenk (0)
TALL = 7.3                                                 # ab dieser Gurt-Oberkante Querverband über Fahrbahn


def laced(g, p0, p1, w, d, side=XA, step=0.62):
    """Vergitterter Stab wie am Original: zwei U-Profile, auf beiden Seiten mit Flachstäben im Zickzack verbunden,
    an den Enden Bindebleche. w = Breite entlang 'side', d = Profilhöhe."""
    p0, p1 = V(p0), V(p1)
    ax = p1 - p0
    L = ax.length
    if L < 1.6:
        box(g, STEEL, p0, p1, w, d, side=side)
        return
    a = ax.normalized()
    u, v = _frame(a, V(side))
    for s in SIGNS:
        o = u * (s * (w / 2 - 0.012))
        box(g, STEEL, p0 + o, p1 + o, 0.024, d, side=side, caps=False)                    # Steg
        for t in SIGNS:                                                                      # Flansche nach innen
            f = u * (s * (w / 2 - 0.045)) + v * (t * (d / 2 - 0.010))
            box(g, STEEL, p0 + f, p1 + f, 0.09, 0.020, side=side, caps=False)
    for t in SIGNS:
        off = v * (t * (d / 2 + 0.006))
        for e in (0.45, L - 0.45):
            box(g, STEEL, p0 + a * (e - 0.22) + off, p0 + a * (e + 0.22) + off, w, 0.012, side=side, caps=False)
        n = max(1, int((L - 1.4) / step))
        st = (L - 1.4) / n
        for i in range(n):
            s = 1.0 if (i + (t > 0)) % 2 else -1.0
            q0 = p0 + a * (0.7 + st * i) + u * (s * (w / 2 - 0.05)) + off
            q1 = p0 + a * (0.7 + st * (i + 1)) - u * (s * (w / 2 - 0.05)) + off
            box(g, STEEL, q0, q1, 0.055, 0.012, side=u, caps=False)


def diag(g, ya, za, yb, zb, x, w=0.24, d=0.27):
    laced(g, (x, ya, za), (x, yb, zb), w + 0.10, d, side=XA)


def gusset(g, x, y, z, hy, hz, up):
    """Knotenbleche beiderseits des Gurts, Ecken gebrochen. up = +1: Bleche ragen vom Untergurt nach oben."""
    c = 0.32
    pr = [(y - hy, 0.0), (y + hy, 0.0), (y + hy, hz * (1 - c)), (y + hy * (1 - c), hz), (y - hy * (1 - c), hz), (y - hy, hz * (1 - c))]
    prof = [(py, z + pz * up) for py, pz in pr]
    if up < 0:
        prof.reverse()
    for s in SIGNS:
        xx = x + s * 0.225
        prism_yz(g, MATS["plate"], prof, xx - 0.009, xx + 0.009)


def truss_half(sx, sy):
    g = geo(S)
    x = sx * XT
    # --- Obergurt Seitenöffnung: Ende -> Knick -> Pylon (Ankerkasten = gleiches Profil, flach)
    pts = [(x, sy * YE, zc(YE))] + [(x, sy * a, zc(a)) for a in reversed(SIDE_NODES[1:10])]
    pts.append((x, sy * (YP + 0.55), zc(YP + 0.55)))
    sweep(g, STEEL, pts, 0.85, CH, ridge=0.12)
    # --- Obergurt Mittelöffnung: Pylon -> Knick
    pts = [(x, sy * (YP - 0.55), zc(YP - 0.55))] + [(x, sy * a, zc(a)) for a in CENTER_NODES[1:10]]
    sweep(g, STEEL, pts, 0.85, CH, ridge=0.12)
    # Knotenblech am Knick (Übergang hoher Obergurt -> niedriges Mittelstück)
    yk = sy * YK
    prof = [(yk - sy * 1.6, BC), (yk + sy * 1.2, BC), (yk + sy * 1.2, TOP_LOW), (yk - sy * 0.4, TOP_LOW + 0.5)]
    if sy < 0:
        prof = list(reversed(prof))
    prism_yz(g, STEEL, prof, x - 0.12, x + 0.12)
    # --- niedriger Obergurt Mittelstück (bis Mittelgelenk, Fuge 0,1 m)
    box(g, STEEL, (x, sy * YK, TOP_LOW - 0.22), (x, sy * 0.05, TOP_LOW - 0.22), 0.62, 0.45, side=XA)
    # --- Pfosten
    for a in SIDE_NODES[1:10] + CENTER_NODES[1:10]:
        if zc(a) - CH / 2 - BC > 2.2:
            laced(g, (x, sy * a, BC), (x, sy * a, zc(a)), 0.42, 0.52, side=XA)
        else:
            box(g, STEEL, (x, sy * a, BC), (x, sy * a, zc(a)), 0.42, 0.52, side=XA, caps=False)
        gh = min(1.05, (zc(a) - CH / 2 - BC) * 0.42)
        if gh > 0.25:
            gusset(g, x, sy * a, BC - 0.05, 0.95, gh, 1.0)
            gusset(g, x, sy * a, zc(a) - CH / 2 + 0.05, 0.95, gh, -1.0)
    for a in LOW_NODES[1:6]:
        box(g, STEEL, (x, sy * a, BC), (x, sy * a, TOP_LOW - 0.4), 0.34, 0.26, side=XA, caps=False)
    box(g, STEEL, (x, sy * 0.3, BC), (x, sy * 0.3, TOP_LOW - 0.1), 0.5, 0.4, side=XA)    # Gelenkpfosten
    # --- Streben: doppeltes Strebenfachwerk (Diagonalen über zwei Felder) + Hilfsriegel in hohen Feldern
    for nodes in (CENTER_NODES, SIDE_NODES[:10]):
        m = len(nodes) - 1
        zt = [zc(a) - 0.3 for a in nodes]
        zb = BC + 0.12
        for k in range(m - 1):
            if zt[k] - zb > 0.9:
                diag(g, sy * nodes[k], zt[k], sy * nodes[k + 2], zb, x)
            if zt[k + 2] - zb > 0.9:
                diag(g, sy * nodes[k + 2], zt[k + 2], sy * nodes[k], zb, x)
        diag(g, sy * nodes[m - 1], zt[m - 1], sy * nodes[m], zb, x, 0.28, 0.26)
        for k in range(m):
            hmin = min(zc(nodes[k]), zc(nodes[k + 1])) - CH / 2 - BC
            if hmin > 6.0:
                zh = BC + 0.55 * hmin
                box(g, STEEL, (x, sy * nodes[k], zh), (x, sy * nodes[k + 1], zh), 0.22, 0.24, side=XA, caps=False)
    # --- Mittelstück: Ständerfachwerk mit wechselnden Streben (Foto Mittelgelenk)
    for j in range(6):
        a0, a1 = LOW_NODES[j], LOW_NODES[j + 1]
        if j == 5:
            a1 = 0.45
        if j % 2 == 0:
            diag(g, sy * a0, TOP_LOW - 0.4, sy * a1, BC + 0.1, x, 0.26, 0.2)
        else:
            diag(g, sy * a0, BC + 0.1, sy * a1, TOP_LOW - 0.4, x, 0.26, 0.2)
    # --- Untergurt über Fahrbahn + Blechträger darunter (je Hälfte, Stoß in Feldmitte)
    box(g, STEEL, (x, 0, (BC - 0.1) / 2), (x, sy * YE, (BC - 0.1) / 2), 0.7, BC + 0.1, side=XA)
    box(g, STEEL, (x, 0, -0.95), (x, sy * YE, -0.95), 0.32, 1.7, side=XA, caps=False)        # Steg
    box(g, STEEL, (x, 0, -1.82), (x, sy * YE, -1.82), 0.62, 0.12, side=XA, caps=False)       # Unterflansch
    # Ende: Stirnblech
    aabb(g, STEEL, (x - 0.5, sy * YE - 0.2, -1.88), (x + 0.5, sy * YE + 0.2, TOP_END + 0.05))


def overhead(sy):
    """Querrahmen (Riegel über Lichtraum, Kopfbänder, Kreuze) und oberer Windverband."""
    g = geo(S)
    tall = [a for a in SIDE_NODES[1:10] + CENTER_NODES[1:10] if top_h(a) >= TALL]
    for a in tall:
        y = sy * a
        z = zc(a)
        box(g, STEEL, (-XT, y, CLEAR + 0.3), (XT, y, CLEAR + 0.3), 0.4, 0.6, side=YA)        # Riegel
        for sx in SIGNS:
            box(g, STEEL, (sx * XT, y, CLEAR - 1.3), (sx * (XT - 1.7), y, CLEAR), 0.22, 0.26, side=YA)   # Kopfband
        if z - 0.45 - (CLEAR + 0.6) > 1.4:
            for sx in SIGNS:
                box(g, STEEL, (sx * XT, y, CLEAR + 0.6), (-sx * XT, y, z - 0.4), 0.2, 0.22, side=YA, caps=False)
        box(g, STEEL, (-XT, y, z), (XT, y, z), 0.32, 0.38, side=YA)                         # oberer Riegel
    # oberer Windverband (Kreuze in Gurtebene) zwischen benachbarten hohen Knoten und vom Pylon aus
    for nodes in (CENTER_NODES, SIDE_NODES):
        seq = [YP] + [a for a in nodes[1:] if top_h(a) >= TALL]
        for a, b in zip(seq[:-1], seq[1:]):
            aa = a + (0.9 if b > a else -0.9) if a == YP else a
            za, zb = zc(aa) + 0.1, zc(b) + 0.1
            for sx in SIGNS:
                box(g, STEEL, (sx * XT, sy * aa, za), (-sx * XT, sy * b, zb), 0.18, 0.2, side=ZA, caps=False)


def underdeck(sy):
    """Querträger unter der Fahrbahn und Gehwegkonsolen."""
    g = geo(S)
    ys = sorted(set([round(a, 3) for a in SIDE_NODES[:11] + CENTER_NODES[:10] + LOW_NODES[:6]]))
    mids = [(ys[i] + ys[i + 1]) / 2 for i in range(len(ys) - 1)]
    for a in ys:
        if a < YE - 0.1:
            box(g, STEEL, (-XT, sy * a, -1.3), (XT, sy * a, -1.3), 0.3, 0.7, side=YA, caps=False)
    gird = [0.0] + [a for a in ys if a < YE - 0.1]
    for a0, a1 in zip(gird[:-1], gird[1:]):                      # unterer Windverband (Kreuze)
        for sx in SIGNS:
            box(g, STEEL, (sx * (XT - 0.2), sy * a0, -1.62), (-sx * (XT - 0.2), sy * a1, -1.62), 0.12, 0.16,
                side=ZA, caps=False)
    for a in ys + mids + [0.0]:
        if a > YE - 0.3 or (sy < 0 and a == 0.0):
            continue
        for sx in SIGNS:
            xo = sw_out(a) - 0.1
            prof = [(XT + 0.17, -1.7), (xo, -0.35), (xo, 0.05), (XT + 0.17, 0.05)]
            if sx < 0:
                prof = [(-px, pz) for px, pz in reversed(prof)]
            prism_xz(g, STEEL, prof, sy * a - 0.09, sy * a + 0.09)


# ------------------------------------------------------------------------------------------------ Gehwege
def sw_out(a):
    """Gehweg-Außenkante bei |Y| = a: Ausbuchtung um Pylon/Aufstieg (OSM-Umriss ±11,5 m) und in Feldmitte."""
    a = abs(a)
    x = SW_OUT
    d = abs(a - YP)
    if d < 4.2:
        x = 11.5
    elif d < 7.4:
        x = 11.5 + (SW_OUT - 11.5) * (d - 4.2) / 3.2
    if a < 2.2:
        x = max(x, 10.6)
    elif a < 3.6:
        x = max(x, 10.6 + (SW_OUT - 10.6) * (a - 2.2) / 1.4)
    return x


def edge_samples():
    ys = set([-YE, YE, 0.0])
    for s in SIGNS:
        for a in (YP - 7.4, YP - 4.2, YP + 4.2, YP + 7.4, 2.2, 3.6):
            ys.add(s * a)
    return sorted(ys)


def deck_underside():
    """Längsträger auf den Querträgern und Buckelbleche unter der Fahrbahn (sonst sähe man von unten durch das Deck)."""
    g = geo("Superstructure")
    for x in (-4.6, -2.3, 0.0, 2.3, 4.6):
        box(g, STEEL, (x, -YE, -0.66), (x, YE, -0.66), 0.05, 0.56, side=XA, caps=False)
        box(g, STEEL, (x, -YE, -0.93), (x, YE, -0.93), 0.24, 0.04, side=XA, caps=False)
    box(g, STEEL, (0, -YE, -0.36), (0, YE, -0.36), 2 * XT - 0.3, 0.05, side=XA, caps=False)


def walkways():
    g = geo("Walkways")
    ys = edge_samples()
    for sx in SIGNS:
        outer = [(sw_out(y), y) for y in ys]
        poly_cw = [(SW_IN, -YE), (SW_IN, YE)] + [(xo, y) for xo, y in reversed(outer)]
        poly = list(reversed(poly_cw)) if sx > 0 else [(-px, py) for px, py in poly_cw]
        prism_xy(g, MATS["wood"], poly, SW_Z - 0.12, SW_Z)
        # Randträger (Blende) außen
        pts = [(sx * (xo + 0.08), y, -0.12) for xo, y in outer]
        sweep(g, STEEL, pts, 0.66, 0.18, side=ZA)


# ------------------------------------------------------------------------------------------------ Geländer
def polyline_samples(pts, step):
    """Punkte im Abstand step entlang Polylinie (x, y) mit Tangente."""
    out = []
    acc = 0.0
    for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
        seg = V((x1 - x0, y1 - y0, 0))
        L = seg.length
        if L < 1e-6:
            continue
        t = seg / L
        s = step - acc if out else 0.0
        while s <= L:
            out.append(((x0 + t.x * s, y0 + t.y * s), t))
            s += step
        acc = L - (s - step)
    return out


RAIL_LINES = []           # Füllstäbe der Gehweggeländer für das Spiel: Linie, Unter- und Oberkante über der Linie


def railing(g, m, path, z0, h, post_step, bar_step=0.0):
    """Geländer aus Flachstahl entlang der Polylinie path [(x, y)], Fuß bei z0, Höhe h: breiter flacher Handlauf, Untergurt
    12 cm über dem Belag, Pfosten im Abstand post_step. Stäbe nur bei bar_step > 0 im Modell, sonst als Linie für das Spiel."""
    sweep(g, m, [(x, y, z0 + h - 0.022) for x, y in path], 0.045, 0.10, side=ZA)
    sweep(g, m, [(x, y, z0 + 0.12) for x, y in path], 0.05, 0.035, side=ZA)
    for (p, t) in polyline_samples(path, post_step):
        box(g, m, (p[0], p[1], z0 - 0.05), (p[0], p[1], z0 + h - 0.04), 0.085, 0.05, side=t, caps=False)
    if bar_step > 0.0:
        for (p, t) in polyline_samples(path, bar_step):
            box(g, m, (p[0], p[1], z0 + 0.12), (p[0], p[1], z0 + h - 0.04), 0.03, 0.012, side=t, caps=False)
    else:
        RAIL_LINES.append(([(x, y, z0) for x, y in path], 0.14, h - 0.045))


def timber_fence(g, path):
    """Bohlenschranke zwischen Fahrbahn und Hauptträger (Fotos 2025): Kanthölzer alle 2,2 m, drei waagerechte Bohlen zur
    Fahrbahn hin, darüber ein flacher Holm."""
    m = MATS["timber"]
    for (p, t) in polyline_samples(path, 2.2):
        box(g, m, (p[0], p[1], -0.05), (p[0], p[1], 1.10), 0.14, 0.14, side=XA)
    s = -1.0 if path[0][0] > 0 else 1.0
    x = path[0][0] + s * 0.10
    (x0, y0), (x1, y1) = path[0], path[-1]
    n = max(1, round(abs(y1 - y0) / 4.4))
    for i in range(n):                                                                   # Bohlen je 4,4 m, 12 mm Stoß
        ya, yb = y0 + (y1 - y0) * i / n + 0.006, y0 + (y1 - y0) * (i + 1) / n - 0.006
        for z, hh in ((0.33, 0.20), (0.66, 0.20), (0.97, 0.16)):
            box(g, m, (x, ya, z), (x, yb, z), 0.055, hh, side=XA)
        box(g, m, (path[0][0] + s * 0.03, ya, 1.125), (path[0][0] + s * 0.03, yb, 1.125), 0.24, 0.05, side=XA)


def railings():
    g = geo("Railings")
    m = MATS["rail"]
    ys = edge_samples()
    cuts = [(-YE + 0.4, -YP - 1.4), (-YP + 1.4, YP - 1.4), (YP + 1.4, YE - 0.4)]         # am Pylon unterbrochen
    for sx in SIGNS:
        railing(g, m, [(sx * (sw_out(y) - 0.1), y) for y in ys], SW_Z, 1.15, 2.1)         # außen, folgt den Ausbuchtungen
        for y0, y1 in cuts:
            railing(g, m, [(sx * (XT + 0.62), y0), (sx * (XT + 0.62), y1)], SW_Z, 1.1, 2.1)
            timber_fence(geo("Fence"), [(sx * (XT - 0.62), y0), (sx * (XT - 0.62), y1)])


# ------------------------------------------------------------------------------------------------ Pylone
def pylon(sx, sy):
    g = geo(S)
    cx, cy = sx * XT, sy * YP
    hw = 0.9
    corners = [(cx + hw, cy + hw), (cx - hw, cy + hw), (cx - hw, cy - hw), (cx + hw, cy - hw)]
    ztop = 24.3
    for px, py in corners:
        box(g, STEEL, (px, py, -1.9), (px, py, ztop - 0.5), 0.34, 0.34, side=XA, caps=False)
    levels = [BC + 0.15 + 2.2 * i for i in range(11)] + [ztop - 0.5]
    for i, zl in enumerate(levels):
        for k in range(4):
            p, q = corners[k], corners[(k + 1) % 4]
            box(g, STEEL, (p[0], p[1], zl), (q[0], q[1], zl), 0.14, 0.16, side=ZA, caps=False)
            if i + 1 < len(levels):
                zh = levels[i + 1]
                if (i + k) % 2:
                    box(g, STEEL, (p[0], p[1], zl), (q[0], q[1], zh), 0.13, 0.13, side=ZA, caps=False)
                else:
                    box(g, STEEL, (q[0], q[1], zl), (p[0], p[1], zh), 0.13, 0.13, side=ZA, caps=False)
    aabb(g, STEEL, (cx - 1.15, cy - 1.15, ztop - 0.5), (cx + 1.15, cy + 1.15, ztop))           # Kopf
    aabb(g, STEEL, (cx - 1.5, cy - 1.5, ztop), (cx + 1.5, cy + 1.5, ztop + 0.15))               # Plattform
    # Türmchen (Aussichtskanzel) mit Fensterband, Dach und Mast
    z0, z1 = ztop + 0.15, ztop + 1.75
    c = 1.2
    for px, py in ((cx + c, cy + c), (cx - c, cy + c), (cx - c, cy - c), (cx + c, cy - c)):
        box(g, STEEL, (px, py, z0), (px, py, z1), 0.14, 0.14, side=XA, caps=False)
    for (ax_, ay_), (bx_, by_) in (((cx - c, cy - c), (cx + c, cy - c)), ((cx + c, cy - c), (cx + c, cy + c)),
                                   ((cx + c, cy + c), (cx - c, cy + c)), ((cx - c, cy + c), (cx - c, cy - c))):
        for zr, hh in ((z0 + 0.10, 0.05), (z0 + 0.92, 0.06), (z1 - 0.10, 0.18)):
            box(g, STEEL, (ax_, ay_, zr), (bx_, by_, zr), hh, 0.05, side=ZA, caps=False)
        for i in range(1, 12):
            f = i / 12.0
            qx, qy = ax_ + (bx_ - ax_) * f, ay_ + (by_ - ay_) * f
            box(g, STEEL, (qx, qy, z0 + 0.10), (qx, qy, z0 + (0.92 if i % 6 else 1.5)), 0.025, 0.025, side=XA, caps=False)
    # flaches Blechdach mit Überstand, darauf der Mast mit dickem Fuß
    aabb(g, MATS["dark"], (cx - 1.55, cy - 1.55, z1), (cx + 1.55, cy + 1.55, z1 + 0.09))
    aabb(g, MATS["dark"], (cx - 1.35, cy - 1.35, z1 + 0.09), (cx + 1.35, cy + 1.35, z1 + 0.16))
    rz = z1 + 0.16
    box(g, STEEL, (cx, cy, rz), (cx, cy, rz + 1.3), 0.13, 0.13, side=XA)
    box(g, MATS["dark"], (cx, cy, rz + 1.3), (cx, cy, rz + 4.7), 0.05, 0.05, side=XA)
    aufstieg(sx, sy)


# ------------------------------------------------------------------------------------------------ Aufstiege
# Nach Fotos 2010 bis 12/2026 (Commons, nur angesehen): Vor jedem Pylon steht auf dem Gehweg ein vergitterter Kasten von
# 5,7 m Höhe. Darüber sitzt oberstrom (+X) eine schlanke Wendeltreppe in Maschendraht, unterstrom (-X) ein geschlossener
# Blechschaft. Beide enden 4 m unter dem Obergurt an einem ausgekragten runden Austritt mit rechteckigem Podest zur Strommitte.
AX_IN = XT + 1.07         # Außenfläche des Pylons
AX_R = 0.78               # Halbmesser Treppenkäfig und Schaft
AX_C = AX_IN + 0.05 + AX_R
AX_OUT = AX_C + AX_R + 0.11
AX_HW = 1.07              # halbe Breite des Kastens längs der Brücke
AX_BOX = 5.9              # Oberkante Kasten
AX_TAP = 10.5             # Ende der schrägen Winkel
AX_GAL = 20.1             # Boden des Austritts


def aufstieg(sx, sy):
    g, w = geo("Stairs"), geo("StairCages")
    wire = MATS["mesh"]
    cy, yr = sy * YP, -sy
    P = lambda x, y, z: (sx * x, cy + y, z)
    ring = lambda r, z, n=24: [P(AX_C + r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z) for i in range(n + 1)]
    helix = sx > 0

    def plate_x(x, y0, y1, z0, z1, d=0.022):                                              # Blech quer zur Brücke (Außenseite)
        box(g, STEEL, P(x, (y0 + y1) / 2, z0), P(x, (y0 + y1) / 2, z1), abs(y1 - y0), d, side=YA)

    def plate_y(y, x0, x1, z0, z1, d=0.022):                                              # Blech längs (Seiten)
        box(g, STEEL, P((x0 + x1) / 2, y, z0), P((x0 + x1) / 2, y, z1), abs(x1 - x0), d, side=XA)

    def angle(p, q, out, b=0.10):                                                         # Winkelprofil: Flansch + abstehender Schenkel
        p, q, out = V(p), V(q), V(out)
        u = (q - p).normalized().cross(out).normalized()
        box(g, STEEL, p, q, b, 0.014, side=u)
        o = u * (b / 2 - 0.007) + out * (b * 0.35)
        box(g, STEEL, p + o, q + o, 0.014, b * 0.7, side=u)

    def net(p0, p1, z0, z1):                                                              # Maschendrahtfeld
        quad(w, wire, (p0[0], p0[1], z0), (p1[0], p1[1], z0), (p1[0], p1[1], z1), (p0[0], p0[1], z1))

    # Kasten: breite Eckbleche, unten geschlossen, außen zwei Kreuze, seitlich enges Strebenwerk, oben ein Kopfband
    zf, zb = SW_Z - 0.05, AX_BOX - 0.55
    for s in SIGNS:
        plate_x(AX_OUT, s * AX_HW, s * (AX_HW - 0.60), zf, zb)
        plate_y(s * AX_HW, AX_OUT - 0.42, AX_OUT + 0.011, zf, zb)
        plate_y(s * AX_HW, AX_IN, AX_IN + 0.28, zf, zb)
        run = AX_OUT - AX_IN
        rise = run * 0.85
        z0 = zf - rise
        while z0 < zb:
            for up in (0, 1):
                f0, f1 = max(0.0, (zf - z0) / rise), min(1.0, (zb - z0) / rise)
                if f1 - f0 < 0.12:
                    continue
                xa = lambda f: AX_IN + run * (f if up else 1.0 - f)
                p, q = P(xa(f0), s * AX_HW, z0 + rise * f0), P(xa(f1), s * AX_HW, z0 + rise * f1)
                if up:
                    angle(V(p) + YA * (s * 0.020), V(q) + YA * (s * 0.020), YA * s)
                else:
                    box(g, STEEL, V(p) - YA * (s * 0.020), V(q) - YA * (s * 0.020), 0.09, 0.014, side=(V(q) - V(p)).cross(YA))
            z0 += rise * 0.62
    plate_x(AX_OUT + 0.020, -AX_HW, AX_HW, zf, 1.50, 0.026)
    zm = (1.50 + zb) / 2
    for z0, z1 in ((1.50, zm), (zm, zb)):
        for s in SIGNS:
            p, q = V(P(AX_OUT + 0.02, -s * (AX_HW - 0.06), z0 + 0.05)), V(P(AX_OUT + 0.02, s * (AX_HW - 0.06), z1 - 0.05))
            if s > 0:
                angle(p + XA * (sx * 0.014), q + XA * (sx * 0.014), XA * sx)
            else:
                box(g, STEEL, p, q, 0.10, 0.014, side=(q - p).cross(XA))
    plate_x(AX_OUT + 0.012, -AX_HW - 0.02, AX_HW + 0.02, zb, AX_BOX, 0.03)
    for s in SIGNS:
        plate_y(s * (AX_HW + 0.012), AX_IN, AX_OUT + 0.02, zb, AX_BOX, 0.03)
        for z in (zb + 0.01, AX_BOX - 0.01):
            box(g, STEEL, P(AX_IN, s * (AX_HW + 0.05), z), P(AX_OUT + 0.10, s * (AX_HW + 0.05), z), 0.12, 0.018, side=YA)
    for z in (zb + 0.01, AX_BOX - 0.01):
        box(g, STEEL, P(AX_OUT + 0.05, -AX_HW - 0.10, z), P(AX_OUT + 0.05, AX_HW + 0.10, z), 0.12, 0.018, side=XA)

    # Übergang vom Kasten zum Schaft: schräge Winkel an den Außenecken, seitlich vergittert. An der Treppe laufen sie zum
    # Pylon zurück, am Blechschaft bleiben sie außen und tragen zwei weitere Kreuze
    x1, y1 = (AX_IN + 0.12, 0.90) if helix else (AX_C + AX_R + 0.05, 0.86)
    xb = lambda z: AX_OUT + (x1 - AX_OUT) * (z - AX_BOX) / (AX_TAP - AX_BOX)
    yb = lambda z: AX_HW + (y1 - AX_HW) * (z - AX_BOX) / (AX_TAP - AX_BOX)
    k = (x1 - AX_OUT) / (AX_TAP - AX_BOX)
    for s in SIGNS:
        angle(P(AX_OUT, s * AX_HW, AX_BOX), P(x1, s * y1, AX_TAP), YA * s, 0.15)
        z0 = AX_BOX - 1.2
        while z0 < AX_TAP - 0.15:
            za = max(z0, AX_BOX)
            ze = (AX_OUT - k * AX_BOX - AX_IN + z0) / (1.0 - k)                          # steigend vom Pylon zum Winkel
            if ze > AX_TAP:
                ze = AX_TAP
            if ze - za > 0.12:
                box(g, STEEL, P(AX_IN + za - z0, s * yb(za), za), P(AX_IN + ze - z0, s * yb(ze), ze), 0.06, 0.012, side=ZA)
            zt = z0 + 0.45                                                                  # fallend vom Pylon zum Winkel
            zl = (AX_IN + zt - AX_OUT + k * AX_BOX) / (1.0 + k)
            zl = max(zl, AX_BOX)
            zh = min(zt, AX_TAP)
            if zh - zl > 0.12:
                box(g, STEEL, P(AX_IN + zt - zh, s * (yb(zh) - 0.014), zh), P(AX_IN + zt - zl, s * (yb(zl) - 0.014), zl), 0.06, 0.012, side=ZA)
            z0 += 0.62
    if not helix:
        zm = (AX_BOX + AX_TAP) / 2
        for z0, z1 in ((AX_BOX, zm), (zm, AX_TAP)):
            for s in SIGNS:
                box(g, STEEL, P(xb(z0) + 0.03, -s * yb(z0), z0), P(xb(z1) + 0.03, s * yb(z1), z1), 0.08, 0.014, side=ZA)
        sweep(g, STEEL, ring(AX_R + 0.02, AX_TAP), 0.16, 0.03, side=ZA, caps=False)

    # Schaft
    zg = AX_GAL - 0.36
    if helix:
        n = 24
        c = ring(AX_R, 0.0, n)
        for p, q in zip(c[:-1], c[1:]):
            net(p, q, SW_Z, zg)
        for i in range(6):
            t = math.pi / 6 + i * math.pi / 3
            p = P(AX_C + (AX_R + 0.01) * math.cos(t), (AX_R + 0.01) * math.sin(t), 0.0)
            box(g, STEEL, (p[0], p[1], SW_Z), (p[0], p[1], zg), 0.045, 0.012, side=(-math.sin(t) * sx, math.cos(t), 0), caps=False)
        z = SW_Z + 0.05
        while z < zg:
            sweep(g, STEEL, ring(AX_R + 0.012, z), 0.035, 0.010, side=ZA, caps=False)
            z += 0.95
        # Treppe: Spindelrohr, Keilstufen mit 20 cm Steigung (13 je Umgang), Handlauf mit Stäben
        frustum(g, STEEL, (sx * AX_C, cy), 0.055, 0.055, SW_Z, AX_GAL + 1.1, n=10, caps=(False, True))
        hand = []
        count = int((AX_GAL - SW_Z) / 0.2)
        rise = (AX_GAL - SW_Z) / count
        for i in range(count):
            t = 2 * math.pi * i / 13 - math.pi / 2
            z = SW_Z + rise * (i + 1)
            d, e = V((math.cos(t), math.sin(t), 0)), V((-math.sin(t), math.cos(t), 0))
            o = V((sx * AX_C, cy, 0))
            poly = [o + d * 0.05 - e * 0.035, o + d * 0.66 - e * 0.17, o + d * 0.70, o + d * 0.66 + e * 0.17, o + d * 0.05 + e * 0.035]
            if i < count - 1:
                prism_xy(g, STEEL, [(p.x, p.y) for p in poly], z - 0.035, z)
            h = o + d * 0.70
            hand.append((h.x, h.y, z + 0.95))
            if i % 2 == 0:
                box(g, STEEL, (h.x, h.y, z), (h.x, h.y, z + 0.95), 0.022, 0.022, side=d, caps=False)
        sweep(g, STEEL, hand, 0.04, 0.04, side=ZA, caps=True)
    else:
        frustum(geo("Shafts"), STEEL, (sx * AX_C, cy), AX_R, AX_R, SW_Z, AX_GAL - 0.02, n=32, caps=(False, False))
        frustum(g, STEEL, (sx * AX_C, cy), AX_R, AX_R, AX_GAL - 0.03, AX_GAL, n=32, caps=(False, True))

    # Austritt: runder Balkon auf gebogenen Konsolen
    arc = [math.radians(-120 + 15 * i) for i in range(17)]
    at = lambda r, t, z: P(AX_C + r * math.cos(t), r * math.sin(t), z)
    R = 1.45
    for t0, t1 in zip(arc[:-1], arc[1:]):
        q = [at(AX_R, t0, 0), at(R, t0, 0), at(R, t1, 0), at(AX_R, t1, 0)]
        q = [(p[0], p[1]) for p in (q if sx > 0 else reversed(q))]
        prism_xy(g, STEEL, q, AX_GAL - 0.04, AX_GAL)
        net(at(R - 0.02, t0, 0), at(R - 0.02, t1, 0), AX_GAL + 0.06, AX_GAL + 1.22)
    sweep(g, STEEL, [at(R, t, AX_GAL - 0.15) for t in arc], 0.38, 0.022, side=ZA)
    sweep(g, STEEL, [at(R - 0.04, t, AX_GAL - 0.33) for t in arc], 0.018, 0.09, side=ZA)
    for z, hh in ((AX_GAL + 1.25, 0.045), (AX_GAL + 0.08, 0.030)):
        sweep(g, STEEL, [at(R, t, z) for t in arc], hh, 0.045, side=ZA)
    for t in arc[::2]:
        p = at(R + 0.015, t, 0)
        box(g, STEEL, (p[0], p[1], AX_GAL - 0.32), (p[0], p[1], AX_GAL + 1.25), 0.055, 0.016, side=(-math.sin(t) * sx, math.cos(t), 0), caps=False)
    for i in range(8):
        t = math.radians(-105 + 30 * i)
        pts = []
        for j in range(6):
            f = math.pi / 2 * j / 5
            pts.append(at(AX_R + 0.03 + 0.58 * (1 - math.cos(f)), t, AX_GAL - 1.20 + 0.84 * math.sin(f)))
        sweep(g, STEEL, pts, 0.10, 0.05, side=(-math.sin(t) * sx, math.cos(t), 0))

    # rechteckiges Podest zur Strommitte
    px0, px1, py0, py1 = XT + 0.44, AX_C, AX_HW, AX_HW + 1.30
    Q = lambda x, y, z: P(x, yr * y, z)
    box(g, STEEL, Q((px0 + px1) / 2, py0, AX_GAL - 0.02), Q((px0 + px1) / 2, py1, AX_GAL - 0.02), px1 - px0, 0.04, side=XA)
    box(g, STEEL, Q(px0, py1, AX_GAL - 0.13), Q(px1, py1, AX_GAL - 0.13), 0.26, 0.022, side=ZA)
    for x in (px0, px1):
        box(g, STEEL, Q(x, py0, AX_GAL - 0.13), Q(x, py1, AX_GAL - 0.13), 0.26, 0.022, side=ZA)
        box(g, STEEL, Q(x, py0, AX_GAL - 1.00), Q(x, py1, AX_GAL - 0.24), 0.10, 0.05, side=XA)
    corners = [(px0, py0 + 0.02), (px0, py1), (px1, py1), (px1, py0 + 0.42)]
    for (xa_, ya_), (xe_, ye_) in zip(corners[:-1], corners[1:]):
        net(Q(xa_, ya_, 0), Q(xe_, ye_, 0), AX_GAL + 0.06, AX_GAL + 1.22)
        for z in (AX_GAL + 0.08, AX_GAL + 1.25):
            box(g, STEEL, Q(xa_, ya_, z), Q(xe_, ye_, z), 0.04, 0.04, side=ZA)
    for x, y in corners + [((px0 + px1) / 2, py1)]:
        box(g, STEEL, Q(x, y, AX_GAL - 0.2), Q(x, y, AX_GAL + 1.25), 0.045, 0.045, side=XA, caps=False)

    # Leiter vom Austritt zur Kanzel, davor ein kleiner Gitterkorb unter der Plattform
    for s in SIGNS:
        box(g, STEEL, P(AX_IN + 0.16, s * 0.20, AX_GAL), P(AX_IN + 0.16, s * 0.20, 24.3), 0.05, 0.014, side=XA, caps=False)
    for i in range(1, 14):
        box(g, STEEL, P(AX_IN + 0.16, -0.20, AX_GAL + 0.3 * i), P(AX_IN + 0.16, 0.20, AX_GAL + 0.3 * i), 0.022, 0.022, side=ZA, caps=False)
    kz0, kz1, kx, ky = 22.35, 23.85, AX_IN + 0.95, 0.78
    for s in SIGNS:                                                                          # Boden mit Durchstieg an der Leiter
        box(g, STEEL, P(AX_IN, s * 0.53, kz0), P(kx, s * 0.53, kz0), 0.50, 0.04, side=YA)
    box(g, STEEL, P(kx - 0.27, -0.28, kz0), P(kx - 0.27, 0.28, kz0), 0.54, 0.04, side=XA)
    kc = [(AX_IN, -ky), (kx, -ky), (kx, ky), (AX_IN, ky)]
    for (xa_, ya_), (xe_, ye_) in zip(kc[:-1], kc[1:]):
        net(P(xa_, ya_, 0), P(xe_, ye_, 0), kz0 + 0.08, kz1 - 0.03)
        for z, hh in ((kz0 + 0.02, 0.20), (kz1, 0.06)):
            box(g, STEEL, P(xa_, ya_, z), P(xe_, ye_, z), hh, 0.03, side=ZA)
    for x, y in kc[1:3] + [(kx, 0.0)]:
        box(g, STEEL, P(x, y, kz0 - 0.08), P(x, y, kz1), 0.05, 0.05, side=XA, caps=False)
    for s in SIGNS:                                                                          # gebogene Stütze unter dem Korb
        pts = [P(AX_IN + 0.02 + 0.80 * (1 - math.cos(math.pi / 2 * j / 5)), s * 0.6, kz0 - 0.85 + 0.76 * math.sin(math.pi / 2 * j / 5)) for j in range(6)]
        sweep(g, STEEL, pts, 0.08, 0.05, side=YA)


def pylon_portal(sy):
    """Querrahmen zwischen den Pylonen (dichtes Gitter über dem Lichtraum) und Galerie oben."""
    g = geo(S)
    cy = sy * YP
    xi = XT - 0.9
    zl = [5.6 + 2.6 * i for i in range(7)] + [23.8]
    for fy in (cy - 0.8, cy + 0.8):
        for z in zl:
            box(g, STEEL, (-xi, fy, z), (xi, fy, z), 0.22, 0.3, side=YA, caps=False)
        box(g, STEEL, (0, fy, zl[0]), (0, fy, zl[-1]), 0.2, 0.2, side=YA, caps=False)
        for z0, z1 in zip(zl[:-1], zl[1:]):
            for xa, xb in ((-xi, 0.0), (0.0, xi)):
                box(g, STEEL, (xa, fy, z0), (xb, fy, z1), 0.14, 0.15, side=YA, caps=False)
                box(g, STEEL, (xb, fy, z0), (xa, fy, z1), 0.14, 0.15, side=YA, caps=False)
        for sx in SIGNS:
            box(g, STEEL, (sx * xi, fy, CLEAR - 1.6), (sx * (xi - 2.0), fy, zl[0]), 0.22, 0.26, side=YA)
    # Galerie zwischen den Türmchen
    zt = 24.3
    aabb(g, STEEL, (-XT + 1.2, cy - 0.65, zt - 0.1), (XT - 1.2, cy + 0.65, zt + 0.05))
    gr = geo("Railings")
    for fy in (cy - 0.62, cy + 0.62):
        railing(gr, MATS["rail"], [(-XT + 1.5, fy), (XT - 1.5, fy)], zt + 0.05, 1.0, 1.6, 0.22)


# ------------------------------------------------------------------------------------------------ Pfeiler & Widerlager
def pier(sy):
    g = geo("Piers")
    m = MATS["stone"]
    cy = sy * YP
    zb, zt = -16.0, -2.35
    # Länge längs 6,4 m (vorher 7,6): der Loschwitzer Wiesenweg führt dicht am Uferpfeiler vorbei (OSM) und
    # streifte ihn sonst um 0,4 m
    hexa(g, m, [(7.3, cy - 3.2, zb), (7.3, cy + 3.2, zb), (-7.3, cy + 3.2, zb), (-7.3, cy - 3.2, zb)],
         [(6.9, cy - 2.85, zt), (6.9, cy + 2.85, zt), (-6.9, cy + 2.85, zt), (-6.9, cy - 2.85, zt)])
    aabb(g, m, (-7.1, cy - 3.0, zt), (7.1, cy + 3.0, -1.92))                                     # Abdeckplatte
    aabb(g, m, (-7.2, cy - 3.1, -6.2), (7.2, cy + 3.1, -5.9))                                    # Gurtgesims
    for sx in SIGNS:
        c = (sx * 7.6, cy)
        frustum(g, m, c, 2.55, 2.35, zb, -3.4, n=16, caps=(False, False))
        frustum(g, m, c, 2.62, 2.62, -6.25, -5.9, n=16, caps=(False, True))
        for i in range(16):                                                                      # Bogenfries-Konsolen
            t = 2 * math.pi * (i + 0.5) / 16
            p0 = (c[0] + 2.3 * math.cos(t), c[1] + 2.3 * math.sin(t), -3.55)
            p1 = (c[0] + 2.62 * math.cos(t), c[1] + 2.62 * math.sin(t), -3.55)
            box(g, m, p0, p1, 0.45, 0.3, side=ZA)
        frustum(g, m, c, 2.68, 2.68, -3.35, -2.6, n=16, caps=(True, True))                       # Brüstung
        for i in range(8):                                                                       # Zinnen
            t = 2 * math.pi * i / 8
            p0 = (c[0] + 2.32 * math.cos(t), c[1] + 2.32 * math.sin(t), -2.32)
            p1 = (c[0] + 2.7 * math.cos(t), c[1] + 2.7 * math.sin(t), -2.32)
            box(g, m, p0, p1, 0.56, 0.75, side=ZA)


def abutment(sy):
    g = geo("Piers")
    m = MATS["stone"]
    # Breite ±8,8 m (vorher ±10,4) und Beginn 0,2 m hinter dem Trägerende: der Wiesenweg unter dem Loschwitzer Ende
    # streifte die Blockecke um 0,8 m
    y0, y1 = sorted((sy * (YE + 0.2), sy * (YE + 5.0)))
    aabb(g, m, (-8.8, y0, -9.0), (8.8, y1, -1.9))
    aabb(g, m, (-9.0, y0 - 0.15, -2.25), (9.0, y1 + 0.15, -1.88))


# ------------------------------------------------------------------------------------------------ Leuchten
LAMP_POS = []


def lantern(g, x, y, z):
    """Sechseckige Laterne nach Foto (2025): Kelch, sich nach oben weitendes Glas mit sechs Sprossen, Kranz, geschweiftes
    Dach mit Rauchhut und Knauf. z = Unterkante des Kelchs, Gesamthöhe rund 1 m."""
    m = MATS["rail"]
    for r0, r1, z0, z1 in ((0.035, 0.05, 0.0, 0.07), (0.05, 0.085, 0.07, 0.11), (0.085, 0.115, 0.11, 0.15), (0.115, 0.115, 0.15, 0.17)):
        frustum(g, m, (x, y), r0, r1, z + z0, z + z1, n=6, caps=(z0 == 0.0, z1 == 0.17))
    frustum(g, MATS["lamp"], (x, y), 0.098, 0.218, z + 0.17, z + 0.60, n=6, caps=(False, False))
    for i in range(6):
        t = 2 * math.pi * i / 6
        c, s_ = math.cos(t), math.sin(t)
        box(g, m, (x + 0.103 * c, y + 0.103 * s_, z + 0.16), (x + 0.224 * c, y + 0.224 * s_, z + 0.61), 0.024, 0.02, side=(-s_, c, 0), caps=False)
        frustum(g, m, (x + 0.245 * c, y + 0.245 * s_), 0.018, 0.0, z + 0.65, z + 0.71, n=4, caps=(False, False))   # Eckspitzen
    for r0, r1, z0, z1 in ((0.225, 0.262, 0.595, 0.615), (0.262, 0.262, 0.615, 0.65), (0.262, 0.20, 0.65, 0.685), (0.20, 0.135, 0.685, 0.755),
                           (0.105, 0.105, 0.755, 0.80), (0.145, 0.14, 0.80, 0.825), (0.14, 0.085, 0.825, 0.885), (0.085, 0.03, 0.885, 0.915),
                           (0.022, 0.034, 0.915, 0.95), (0.034, 0.012, 0.95, 0.985), (0.012, 0.022, 0.985, 1.01), (0.022, 0.0, 1.01, 1.07)):
        frustum(g, m, (x, y), r0, r1, z + z0, z + z1, n=6 if r0 > 0.1 else 8, caps=(z0 in (0.595, 0.80), False))
    LAMP_POS.append((x, y, z + 0.40))


def lamps():
    """Doppellaternen: an hohen Ständern auf einer Konsole über dem Gehweg, sonst auf einem kurzen Mast auf dem Obergurt."""
    g = geo("Lamps")
    m = MATS["rail"]
    pos = [YP - PC * k for k in (1, 3, 5, 7, 9)] + [LOW_NODES[3]] + [YP + PS * k for k in (2, 4, 6, 8)]
    for sy in SIGNS:
        for a in pos:
            for sx in SIGNS:
                y = sy * a
                top = top_h(a)
                if top < 4.7:                                       # Vierkantmast, nach oben verjüngt
                    x, z = sx * XT, top + 1.55
                    frustum(g, m, (x, y), 0.19, 0.115, top - 0.05, z, n=4, caps=(False, True), rot=math.pi / 4)
                    aabb(g, m, (x - 0.19, y - 0.19, top - 0.02), (x + 0.19, y + 0.19, top + 0.05))
                else:                                               # Konsole am Ständer
                    x, z = sx * (XT + 0.62), 4.25
                    box(g, m, (sx * (XT + 0.2), y, z + 0.03), (x + sx * 0.03, y, z + 0.03), 0.06, 0.07, side=YA)
                    box(g, m, (sx * (XT + 0.25), y, z - 0.42), (x - sx * 0.06, y, z), 0.045, 0.045, side=YA)
                    aabb(g, m, (min(sx * (XT + 0.21), sx * (XT + 0.29)), y - 0.10, z - 0.55), (max(sx * (XT + 0.21), sx * (XT + 0.29)), y + 0.10, z + 0.12))
                sweep(g, m, [(x, y - 0.50, z + 0.10), (x, y - 0.42, z + 0.03), (x, y, z + 0.03), (x, y + 0.42, z + 0.03), (x, y + 0.50, z + 0.10)], 0.07, 0.05, side=ZA)
                for dy in (-0.50, 0.50):
                    lantern(g, x, y + dy, z + 0.12)


# ------------------------------------------------------------------------------------------------ Aufbau
for sy in SIGNS:
    for sx in SIGNS:
        truss_half(sx, sy)
        pylon(sx, sy)
    overhead(sy)
    underdeck(sy)
    pylon_portal(sy)
    pier(sy)
    abutment(sy)
aabb(geo(S), STEEL, (-XT - 0.45, -0.7, TOP_LOW), (-XT + 0.45, 0.7, TOP_LOW + 0.1))              # Gelenk-Laschen
aabb(geo(S), STEEL, (XT - 0.45, -0.7, TOP_LOW), (XT + 0.45, 0.7, TOP_LOW + 0.1))
deck_underside()
walkways()
railings()
lamps()

# Bauart je Material für shaders/bridge_steel.gdshader (COLOR.g * 16)
KIND = {"BridgeSteelBlue": 1, "BridgeSteelPlate": 4, "BridgeRail": 3}


def round_coords(poly, ps, uv, uv2, col_at, shaft):
    """Maschendraht: UV = Meter waagerecht (auf Rundungen als Bogenlänge) / Höhe. Blechschaft: zwei Halbschalen, deren Nähte
    längs der Brücke liegen; so laufen Nietreihen nur an den Nähten und nicht an jeder Facette."""
    ax, ay = math.copysign(AX_C, ps[0].x), math.copysign(YP, ps[0].y)
    rs = [math.hypot(p.x - ax, p.y - ay) for p in ps]
    mid = sum(ps, V((0, 0, 0))) / len(ps)
    tm = math.atan2(mid.y - ay, mid.x - ax)
    for i, p, r in zip(poly.loop_indices, ps, rs):
        if max(rs) - min(rs) < 1e-3:
            t = tm + (math.atan2(p.y - ay, p.x - ax) - tm + math.pi) % (2 * math.pi) - math.pi
            h = t * r
        else:
            t, h = 0.0, (p.y if abs(poly.normal.x) > 0.7 else p.x)
        if shaft:
            half = (math.degrees(t) + 90.0) - (180.0 if math.degrees(tm) > 90.0 else (-180.0 if math.degrees(tm) < -90.0 else 0.0))
            uv.data[i].uv = (p.z, 1.0 - half / 180.0 * 2.0)
            col_at.data[i].color = (1.0, KIND["BridgeSteelBlue"] / 16.0, 1.0, 0.0)
        else:
            uv.data[i].uv = (h, 1.0 - p.z)
            col_at.data[i].color = (1.0, 1.0, 1.0, 1.0)
        uv2.data[i].uv = (AX_GAL - p.z, 1.0 - (p.z + 12.0))


def plate_coords(me, used):
    """Blechkoordinaten je Fläche: UV = Meter entlang der längsten Kante / Meter quer ab Blechrand,
    UV2 = Meter unter der Oberkante / Höhe, Farbe = (Verdeckung, Bauart / 16, Blechbreite / 2 m, 0).
    Damit sitzen Nietreihen, Kantenrost und Schmutzläufer an jedem einzelnen Blech richtig."""
    me.uv_layers.new(name="UVMap")
    me.uv_layers.new(name="UV2")
    me.color_attributes.new(name="Col", type="FLOAT_COLOR", domain="CORNER")
    # erst nach dem Anlegen aller Ebenen greifen: jede neue Ebene verschiebt die vorhandenen im Speicher
    uv, uv2, col_at = me.uv_layers["UVMap"], me.uv_layers["UV2"], me.color_attributes["Col"]
    me.color_attributes.active_color = col_at
    me.uv_layers.active = uv
    uv.active_render = True
    for poly in me.polygons:
        ps = [me.vertices[me.loops[i].vertex_index].co for i in poly.loop_indices]
        n = poly.normal
        if used[poly.material_index].name == "BridgeMesh" or me.name == "Shafts":
            round_coords(poly, ps, uv, uv2, col_at, me.name == "Shafts")
            continue
        best, t = 0.0, XA
        for i in range(len(ps)):
            e = ps[(i + 1) % len(ps)] - ps[i]
            if e.length > best:
                best, t = e.length, e.normalized()
        b = n.cross(t)
        if b.z < -0.01:
            b = -b
        us = [p.dot(t) for p in ps]
        vs = [p.dot(b) for p in ps]
        v0, wd = min(vs), max(vs) - min(vs)
        zt = max(p.z for p in ps) if abs(n.z) < 0.6 else ps[0].z + 1.0
        kind = KIND.get(used[poly.material_index].name, 0)
        ao = 0.6 if n.z < -0.5 else 1.0
        for i, p, uu, vv in zip(poly.loop_indices, ps, us, vs):
            uv.data[i].uv = (uu, 1.0 - (vv - v0))                 # glTF spiegelt V
            uv2.data[i].uv = (zt - p.z, 1.0 - (p.z + 12.0))
            # Laternen, Holz und Glas nutzen die Standardmaterialien des Imports: dort färbt die Eckenfarbe, also Weiß
            steel = used[poly.material_index].name in KIND
            col_at.data[i].color = (ao, kind / 16.0, min(wd, 2.0) / 2.0, 0.0) if steel else (1.0, 1.0, 1.0, 1.0)


def bend(me):
    """Bauteile an den Knicken der Fahrbahn schneiden und dem Fahrbahnverlauf nachführen (lange Gurte sind sonst ein einziges Viereck)."""
    bm = bmesh.new()
    bm.from_mesh(me)
    for y, _z in DECK[1:-1]:
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-4, plane_co=(0, y, 0), plane_no=(0, 1, 0))
    for v in bm.verts:
        v.co.z += camber(v.co.y)
    bm.to_mesh(me)
    bm.free()
    me.update()


col = bpy.context.scene.collection
root = bpy.data.objects.new("BlauesWunder", None)
col.objects.link(root)
total = 0
for name, gg in GEOS.items():
    me = bpy.data.meshes.new(name)
    me.from_pydata(gg.v, [], gg.f)
    used = []
    for mm in gg.m:
        if mm not in used:
            used.append(mm)
    for mm in used:
        me.materials.append(mm)
    idx = {mm.name: i for i, mm in enumerate(used)}
    for poly, mm in zip(me.polygons, gg.m):
        poly.material_index = idx[mm.name]
        poly.use_smooth = name == "Shafts"
    bend(me)
    plate_coords(me, used)
    me.validate(clean_customdata=False)
    me.update()
    ob = bpy.data.objects.new(name, me)
    col.objects.link(ob)
    ob.parent = root
    me.calc_loop_triangles()
    tris = len(me.loop_triangles)
    total += tris
    print("  %-16s %7d Dreiecke  %s" % (name, tris, ", ".join(mm.name for mm in used)))
for i, p in enumerate(LAMP_POS):
    e = bpy.data.objects.new("LampLight_%03d" % i, None)
    e.location = (p[0], p[1], p[2] + camber(p[1]))
    e.parent = root
    col.objects.link(e)
print("BLAUES WUNDER: %d Dreiecke, %d Laternen" % (total, len(LAMP_POS)))
opt = {"export_vertex_color": "ACTIVE", "export_all_vertex_colors": True, "export_active_vertex_color_when_no_material": True}
known = bpy.ops.export_scene.gltf.get_rna_type().properties.keys()
bpy.ops.export_scene.gltf(filepath=OUT, export_format="GLB", export_yup=True, export_apply=True,
                          **{k: v for k, v in opt.items() if k in known})
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import schlank
schlank.run(OUT)
# Linien der Füllstäbe in Modellkoordinaten des Spiels (x, Höhe, -y), an den Knicken der Fahrbahn unterteilt
lights = [[round(p[0], 3), round(SW_Z + camber(p[1]), 3), round(-p[1], 3)] for p in LAMP_POS]
lines = []
for pts, lo, hi in RAIL_LINES:
    out = []
    for (x0, y0, z0), (x1, y1, z1) in zip(pts[:-1], pts[1:]):
        cut = [0.0] + sorted((yk - y0) / (y1 - y0) for yk, _z in DECK if y1 != y0 and 0.0 < (yk - y0) / (y1 - y0) < 1.0) + [1.0]
        for f in cut:
            p = (x0 + (x1 - x0) * f, y0 + (y1 - y0) * f, z0 + (z1 - z0) * f)
            q = [round(p[0], 3), round(p[2] + camber(p[1]), 3), round(-p[1], 3)]
            if not out or q != out[-1]:
                out.append(q)
    lines.append({"lo": lo, "hi": round(hi, 3), "pts": out})
with open(OUT.replace(".glb", "_rails.json"), "w") as f:
    json.dump({"tris": total, "bars": lines, "lights": lights}, f)
print("exportiert:", OUT)
