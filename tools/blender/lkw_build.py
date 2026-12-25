"""Lastwagen (Stil europäischer Frontlenker ab etwa 2015, ohne Marken und Logos) als GLB.

  Blender -b -P tools/blender/lkw_build.py -- [Namen …] [--schnell] [--ziel <Ordner>]

Aufbau: lkw_shape.py (Fahrerhaus als stetige Fläche), lkw_parts.py (Bauteile), lkw_sattel.py (Sattelzug), lkw_schatten.py, dazu
der Baukasten der Pkw (cars_*.py). Knoten, Materialien und Verdeckung wie bei den Pkw, siehe cars_build.py: Car/{Body, Glass,
Interior, Lights, Wheel_FL|FR|RL|RR/{Rim_*, Tire_*}, Far, Shade}. Zwillingsräder sind je Seite ein Knoten. Im MANIFEST steht
zusätzlich cab_end_z, die Rückwand des Fahrerhauses.
Der Sattelzug hat darunter zwei Knoten: Car/Front mit den genannten Teilen (angetriebene Räder ML, MR) und den Leitungen „Hoses“,
und Car/Rear mit Ursprung im Königszapfen: {Rear_Body, Rear_Lights, Wheel_T1L bis T3R, Far_Rear, Rear_Shade, HosePlug}.
"""
from __future__ import annotations

import json
import math
import os
import sys
import time
import traceback

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cars_mesh as M  # noqa: E402
import cars_shade  # noqa: E402
import cars_skin as K  # noqa: E402
from cars_lib import srgb  # noqa: E402
from cars_shade import INSET  # noqa: E402
from lkw_parts import Bau, innenraum, rad  # noqa: E402
from lkw_schatten import kabine_schatten  # noqa: E402
from lkw_sattel import KNICK, auflieger, schatten_auflieger, spec_sattel  # noqa: E402
from lkw_shape import Kabine  # noqa: E402

CARS = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "godot", "assets", "models", "cars"))


# --------------------------------------------------------------------------------------------------
# Entwürfe
# --------------------------------------------------------------------------------------------------
def spec_koffer():
    """Verteiler 12 t mit Kofferaufbau: Radstand 5,0 m, Nahverkehrsfahrerhaus, Koffer 7,2 m"""
    return {
        "klass": "Verteiler-Lkw 12 t, Kofferaufbau", "paint": "#2f4a63",
        "L": 9.108, "wb": 5.0, "fo": 1.32, "W": 2.282, "H": 2.757, "Lc": 1.858, "width": 2.55, "height": 3.60,
        "rw": 0.433, "tw": 0.265, "rim_r": 0.256, "track": 1.975, "track_r": 1.800, "twin": 0.298, "arch_gap": 0.127, "x_well": 0.55,
        "rf": 0.27, "rr": 0.06, "bow": 0.050, "low": 0.36, "step_low": 0.44, "crown": 0.018, "z1": 2.40, "roof": (0.34, 0.17, 0.05),
        "front": [(0.30, 0.045), (0.42, 0.008), (0.60, 0.0), (0.82, 0.0), (1.05, 0.012), (1.40, 0.045), (1.75, 0.120), (2.10, 0.205), (2.40, 0.285), (2.80, 0.370)],
        "tum": [(0.30, 0.985), (0.60, 0.995), (0.95, 1.0), (1.50, 1.0), (2.10, 0.990), (2.40, 0.982), (2.80, 0.975)],
        "z_ws": (1.47, 2.345), "door": (0.345, 1.46), "z_win": (1.535, 2.30), "d_plate": 8.950,
        "box": (1.908, 9.108, 1.275, 1.0, 3.60), "design": design_koffer, "schatten": schatten_koffer,
    }


def front_nah(D):
    """Bug des Nahverkehrsfahrerhauses: Grill in der Wartungsklappe, Leuchten und Kühlluft im Stoßfänger"""
    s = D.s
    zf = s.z_ws[0]
    af = s.a_front
    # Wasserkasten unter der Scheibe
    D.region("front", [(-af - 0.20, zf - 0.085), (af + 0.20, zf - 0.085), (af + 0.22, zf - 0.018), (-af - 0.22, zf - 0.018)], "PlasticBlack", 0.010, r=0.015)
    # Wartungsklappe mit Grill
    D.gap("front", K.rounded([(-0.945, 0.925), (0.945, 0.925), (0.945, zf - 0.105), (-0.945, zf - 0.105)], 0.055, 5), 0.0055, closed=True)
    D.grille([(-0.800, 1.315), (0.800, 1.315)], [(-0.735, 0.985), (0.735, 0.985)], bars=5, bar="PlasticBlack", frame="BlackGloss", depth=0.055, r=0.045, w=0.036, fw=0.014)
    # Stoßfänger: Fuge zur Klappe, Leuchten um die Ecke, Lufteinlass, Kennzeichen
    e = s.fo - math.sqrt(s.Ra ** 2 - (0.875 - s.zca) ** 2)
    D.gap("wall", [(0.0, 0.875), (float(s.uv("side", [(e, 0.875)])[1][0, 0]) - 0.004, 0.875)], 0.0055, smooth=False)
    D.gap("wall", [(af + 0.290, 0.875), (af + 0.290, zf - 0.030)], 0.0050, smooth=False)     # Eckverkleidung
    D.lamp("front", [(0.655, 0.798), (0.90, 0.812), (1.155, 0.800)], [(0.700, 0.602), (0.92, 0.588), (1.130, 0.604)],
           [("bar", "DaylightEmit", 0.04, 0.96, 0.03, 0.12, 0.012), ("proj", 0.27, 0.57, 0.047), ("proj", 0.54, 0.57, 0.047),
            ("bar", "IndicatorEmit", 0.76, 0.95, 0.20, 0.86, 0.016)], depth=0.062, r=0.024)
    D.grille([(-0.520, 0.590), (0.520, 0.590)], [(-0.475, 0.440), (0.475, 0.440)], bars=2, bar="PlasticBlack", depth=0.050, r=0.030, w=0.026)
    D.lamp("front", [(0.690, 0.528), (0.925, 0.528)], [(0.705, 0.452), (0.910, 0.452)], [("bar", "Reflector", 0.08, 0.92, 0.14, 0.86, 0.022)], depth=0.035, r=0.020)
    D.region("front", [(-0.300, 0.650), (0.300, 0.650), (0.300, 0.790), (-0.300, 0.790)], "PlasticBlack", 0.004, r=0.012)
    D.plate("front", 0.720)
    # Seitenblinker hinter der Tür
    D.region("skin", [(1.535, 1.130), (1.615, 1.130), (1.615, 1.098), (1.535, 1.098)], "IndicatorEmit", -0.003 if D.hi else 0.0, "PlasticBlack", r=0.010)


def design_koffer(D):
    s = D.s
    front_nah(D)
    D.kabine()
    d0, d1, x, z0, z1 = s.box
    D.spoiler(0.76, s.Lc - 0.05, z1 - 0.10)
    for sx in (0.62,):                                           # Umrissleuchten vorn am Dach
        p, n = s.at("front", sx, s.z_ws[1] + 0.135)
        D.rbox("PlasticBlack", p + n * 0.008, (0.115, 0.050, 0.030), r=0.5, n=(3, 14), mirror=True)
        D.umriss(sx, float(p[2]), float(s.yf - p[1]) - 0.030, (0, -1), "front", 0.040, 0.010)
    da = s.fo + s.wb
    D.rahmen(1.05, 8.86, 0.883, cross=(2.30, 3.75, 5.05, 7.15, 8.55), sub=(d0 + 0.06, d1 - 0.12, z0 - 0.883 - 0.045))
    D.vorderachse(s.fo, s.rw)
    D.hinterachse(da, s.track_r, s.rw)
    if D.hi:
        D.rohr("Chassis", [(0.0, 1.80, 0.66), (0.0, 3.75, 0.62)], 0.045, 12)
        D.rohr("Chassis", [(0.0, 3.75, 0.62), (0.0, da - 0.20, s.rw + 0.02)], 0.045, 12)
        for dd in np.linspace(4.15, 5.35, 3):                    # Druckluftbehälter quer im Rahmen
            D.dreh("Chassis", (-0.33, float(dd), 0.72), (1, 0, 0), [(0.0, 0.05), (0.03, 0.115), (0.06, 0.122), (0.60, 0.122), (0.63, 0.115), (0.66, 0.05)], 18)
    D.tank(-1, 2.22, 3.52, 0.56, 1.165, 0.405, 0.915)
    D.kasten(-1, 3.58, 3.90, 0.62, 1.150, 0.440, 0.880)
    D.kasten(1, 2.22, 2.98, 0.50, 1.150, 0.430, 0.900, "Satin", rib=4)
    D.kasten(1, 3.05, 3.62, 0.56, 1.150, 0.440, 0.890, rib=1)
    D.seitenschutz(-1, 3.98, da - 0.60, 1.225, (0.520, 0.800), z0)
    D.seitenschutz(1, 3.72, da - 0.60, 1.225, (0.520, 0.800), z0)
    # Kotflügel und Schmutzfänger der Hinterachse
    D.radblech(da, s.rw, 0.505, 22, 158, 0.60, 1.215)
    D.quader("Rubber", (0.64, da + 0.475, 0.20), (1.20, da + 0.485, 0.64), 2, 0.0, mirror=True)
    D.quader("Rubber", (0.58, s.fo + s.Ra - 0.010, 0.18), (1.08, s.fo + s.Ra, 0.42), 2, 0.0, mirror=True)
    D.koffer(d0, d1, x, z0, z1)
    # Heck unter dem Aufbau
    D.unterfahrschutz(8.985, 0.500)
    D.heckleuchten(9.010, 0.775)
    D.quader("Chassis", (-1.10, 8.900, 0.730), (1.10, 8.940, 0.820), 0, 0.006)
    D.quader("PlasticBlack", (-0.29, 8.930, 0.655), (0.29, 8.946, 0.795), 0, 0.006)
    D.plate("rear", 0.725)
    for q in (0.40,):                                            # Rückstrahler
        D.feld("ReflexRed", q, q + 0.09, 0.745, 0.805, 8.9415, (0, 1), 0.008)


SPECS = {"lkw_koffer_12t": spec_koffer, "lkw_sattelzug": spec_sattel}


# --------------------------------------------------------------------------------------------------
# Schattenkörper
# --------------------------------------------------------------------------------------------------
def schatten_koffer(b):
    parts, loose = [], {}
    kabine_schatten(b, parts, loose)
    s = b.s
    d0, d1, x, z0, z1 = s.box
    e = INSET
    box = lambda lo, hi, mirror=False: b.kiste("Shade", "CarDetail", 0, np.array(lo, float), np.array(hi, float), mirror)
    box((-x + e, d0 + e, z0 + e), (x - e, d1 - e - 0.01, z1 - e))
    box((0.37, 1.10, 0.66), (0.42, 8.80, 0.99), True)
    da = s.fo + s.wb
    box((-1.150, 2.24, 0.425), (-0.58, 3.88, 0.895))
    box((0.52, 2.24, 0.450), (1.135, 3.60, 0.880))
    for sg, a in ((-1, 3.98), (1, 3.72)):
        for z in (0.520, 0.800):
            p, q = sorted((sg * 1.200, sg * 1.217))
            box((p, a + 0.01, z - 0.042), (q, da - 0.61, z + 0.042))
    box((-1.15, 8.930, 0.450), (1.15, 8.977, 0.550))
    box((-1.10, 8.910, 0.715), (1.10, 9.000, 0.840))
    box((-0.30, 0.85, 0.50), (0.30, 1.80, 0.95))
    box((0.66, da + 0.476, 0.21), (1.19, da + 0.484, 0.63), True)
    b.radblech(da, s.rw, 0.498, 24, 156, 0.62, 1.205, 0.008, 0.02)
    b.spoiler(0.80, s.Lc - 0.07, z1 - 0.12)
    parts += [q[0] for l in b.bag.d.values() for q in l]
    return cars_shade.finish(parts, loose)


# --------------------------------------------------------------------------------------------------
# Bauen
# --------------------------------------------------------------------------------------------------
class Teil:
    """In sich starrer Teil eines Lkw. knoten = eigener Elternknoten an der Stelle ort (ohne: die Wurzel), pre = Vorsatz der Netznamen"""

    def __init__(self, sh, bag, wheels, places, knoten=None, ort=(0.0, 0.0, 0.0), pre="", far="Far"):
        self.sh, self.bag, self.wheels, self.places = sh, bag, wheels, places
        self.knoten, self.ort, self.pre, self.far = knoten, np.array(ort, float), pre, far

    def placed_wheels(self):
        """Räder an ihren Plätzen -> [(Material, Ecken, Normalen, Teilnummer, v)]"""
        out = []
        for _k, ax, sg, o in self.places:
            R = np.diag([sg, sg, 1.0])
            for (_n, m), l in self.wheels[ax].d.items():
                for P, N, kd, v in l:
                    out.append((m, P @ R + o, N @ R, kd, v))
        return out

    def solids(self):
        """Undurchsichtige Flächen in Koordinaten des ganzen Fahrzeugs"""
        return [q[0] + self.ort for (_n, m), l in self.bag.d.items() if m != "Glass" for q in l]


def make(name, hi):
    """-> Liste der Teile: Fahrzeug bzw. Zugmaschine, dazu gegebenenfalls der Auflieger"""
    spec = SPECS[name]()
    sh = Kabine(spec, hi)
    bag = K.Bag(sh.yf)
    D = Bau(sh, bag, hi)
    spec["design"](D)
    D.emit()
    innenraum(D)
    sattel = "auflieger" in spec
    wheels = {}
    for ax, twin in (("F", 0.0), ("R", sh.twin)):
        wheels[ax] = K.Bag(0.0)
        rad(wheels[ax], sh.rw, sh.tw, sh.rim_r, twin, hi, drive=ax == "R", bolts=spec.get("bolts", 8))
    pl = [(key + sd, ax, sg, np.array([sg * t / 2, y, sh.rw])) for ax, key, t, y in (("F", "F", sh.track, sh.wb / 2), ("R", "M" if sattel else "R", sh.track_r, -sh.wb / 2))
          for sd, sg in (("L", -1), ("R", 1))]
    out = [Teil(sh, bag, wheels, pl, "Front" if sattel else None)]
    if sattel:
        out.append(Teil(*auflieger(hi), "Rear", (0.0, sh.yf - KNICK, 0.0), "Rear_", "Far_Rear"))
    return out


def zaehlen(teile):
    cnt = {}
    for t in teile:
        for (nd, m), l in t.bag.d.items():
            for P, _N, kd, _v in l:
                k = t.pre + nd + "/" + (m if m != "CarDetail" else K.PART_NAMES[int(float(kd.flat[0]) + 0.01)])
                cnt[k] = cnt.get(k, 0) + len(P)
    print("[lkw] Dreiecke", sorted(cnt.items(), key=lambda q: -q[1])[:24])


def build(name, fast=False, out=CARS):
    t0 = time.time()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    spec = SPECS[name]()
    mats = M.materials(srgb(spec["paint"])[:3])
    col = bpy.context.scene.collection
    obs, tris = [], {}

    def leer(nm, parent, ort=(0.0, 0.0, 0.0), turn=0.0):
        e = bpy.data.objects.new(nm, None)
        e.location, e.parent = tuple(ort), parent
        e.rotation_euler = (0, 0, turn)
        col.objects.link(e)
        obs.append(e)
        return e

    root = leer("Car", None)
    teile, fern = make(name, True), make(name, False)
    if os.environ.get("CARS_ZAEHLEN"):
        zaehlen(teile)
    tris["Wheels"], nfar, box = 0, 0, []
    for t, f in zip(teile, fern):
        eltern = leer(t.knoten, root, t.ort) if t.knoten else root
        pw = t.placed_wheels()
        # Der jeweils andere Teil verdeckt mit, in gestreckter Stellung: unter dem Auflieger ist es immer dunkel
        others = [P - t.ort for o in teile if o is not t for P in o.solids()]
        bvh = None if fast else M.occluders(t.bag, [p[1] for p in pw] + others)
        for nd in ("Body", "Glass", "Interior", "Lights"):
            if nd not in t.bag.nodes():
                continue
            ob, n = M.build(t.pre + nd, t.bag, nd, mats, bvh, not fast, 40 if nd != "Interior" else 24, 0.8 if nd != "Interior" else 1.6)
            ob.parent = eltern
            obs.append(ob)
            tris[t.pre + nd] = n
        # Räder: eigene Verdeckung nur aus dem Rad selbst, damit sie sich mitdrehen darf
        parts, plaetze = {}, {ax: sum(p[1] == ax for p in t.places) for ax in t.wheels}
        for ax, wb in t.wheels.items():
            wbvh = None if fast else M.occluders(wb)
            for nd in ("Rim", "Tire"):
                ob, n = M.build(nd, wb, nd, mats, wbvh, not fast, 16, 0.30, sym=False, ground=False)
                parts[ax, nd] = ob.data
                bpy.data.objects.remove(ob)
                tris["Wheels"] += plaetze[ax] * n
        for key, ax, sg, o in t.places:
            w = leer("Wheel_" + key, eltern, o)
            for nd in ("Rim", "Tire"):
                q = bpy.data.objects.new(nd + "_" + key, parts[ax, nd])
                q.parent = w
                if sg < 0:
                    q.rotation_euler = (0, 0, math.pi)
                col.objects.link(q)
                obs.append(q)
        # Fernmodell mit festen Rädern
        far = K.Bag(f.sh.yf)
        for (_nd, m), l in f.bag.d.items():
            far.d.setdefault(("Far", m), []).extend(l)
        for m, P, N, kd, v in f.placed_wheels():
            far.d.setdefault(("Far", m), []).append((P, N, kd, v))
        fbvh = None if fast else M.occluders(far, [P - f.ort for o in fern if o is not f for P in o.solids()])
        ob, n = M.build(t.far, far, "Far", mats, fbvh, not fast, 16, 0.8)
        ob.parent = eltern
        obs.append(ob)
        nfar += n
        box += [p[0].reshape(-1, 3) + t.ort for k, l in t.bag.d.items() for p in l if k[0] in ("Body", "Lights")] + [p[1].reshape(-1, 3) + t.ort for p in pw]
    # Schattenkörper: werfen den Schatten anstelle der Karosserie
    sh = teile[0].sh
    ks = Kabine(SPECS[name](), False)
    so, nshade = spec["schatten"](Bau(ks, K.Bag(ks.yf), False))
    so.parent = bpy.data.objects[teile[0].knoten or "Car"]
    obs.append(so)
    extra = {}
    if len(teile) > 1:
        u = teile[1].sh
        rear = bpy.data.objects["Rear"]
        ro, n = schatten_auflieger(Bau(u, K.Bag(u.yf), False))
        ro.name = ro.data.name = "Rear_Shade"
        ro.parent = rear
        obs.append(ro)
        nshade += n
        hb, ort, turn, plug = spec["beweglich"]()
        ho, tris["Hoses"] = M.build("Hoses", hb, "Hoses", mats, None, False)
        ho.location, ho.rotation_euler, ho.parent = tuple(ort), (0, 0, turn), bpy.data.objects["Front"]
        obs.append(ho)
        leer("HosePlug", rear, plug)
        jz = KNICK - sh.yf
        extra = {"axle_z": {"front": round(-sh.wb / 2, 4), "middle": round(sh.wb / 2, 4), "rear": round(u.axles[1] - sh.yf, 4)}, "joint_z": round(jz, 4),
                 "joint_to_rear_axle": round(u.axles[1] - KNICK, 4), "trailer_front_z": round(u.d0 - KNICK, 4), "trailer_wheel_radius": round(u.rw, 3)}
    path = os.path.join(out, name + ".glb")
    size = M.export(path, obs)
    B = np.concatenate(box)
    lo, hi = B.min(0), B.max(0)
    tot = sum(tris.values())
    print("[lkw] %-20s L %.3f  Breite mit Spiegeln %.3f  Höhe %.3f  %d Dreiecke %s  Fern %d  Schatten %d  %d kB  %.0f s"
          % (name, hi[1] - lo[1], hi[0] - lo[0], hi[2], tot, tris, nfar, nshade, size // 1024, time.time() - t0))
    knoten = ("Car/{Front/{Body,Glass,Interior,Lights,Wheel_FL|FR|ML|MR,Far,Shade,Hoses},Rear/{Rear_Body,Rear_Lights,Wheel_T1L..T3R,Far_Rear,Rear_Shade,HosePlug}}, "
              "Rear dreht um den Königszapfen (joint_z)" if extra else "Car/{Body,Glass,Interior,Lights,Wheel_FL|FR|RL|RR/{Rim_*,Tire_*},Far,Shade}")
    return {
        "file": name + ".glb", "class": spec["klass"], "length": round(sh.L, 3), "width": spec["width"], "height": spec["height"],
        "bbox_length": round(float(hi[1] - lo[1]), 3), "bbox_width_with_mirrors": round(float(hi[0] - lo[0]), 3),
        "bbox_min": [round(float(lo[0]), 3), round(float(lo[2]), 3), round(float(-hi[1]), 3)],
        "bbox_max": [round(float(hi[0]), 3), round(float(hi[2]), 3), round(float(-lo[1]), 3)],
        "wheelbase": round(sh.wb, 3), "axle_z": {"front": round(-sh.wb / 2, 4), "rear": round(sh.wb / 2, 4)},
        "cab_end_z": round(sh.Lc - sh.yf, 4),
        "front_overhang": round(sh.fo, 3), "rear_overhang": round(sh.L - sh.fo - sh.wb, 3), "track_width": round(sh.track, 3), "track_width_rear": round(sh.track_r, 3),
        "wheel_radius": round(sh.rw, 3), "wheel_width": round(sh.tw, 3), "center_of_mass_height_hint": 1.15,
        "tris": tot, "tris_parts": tris, "tris_far": nfar, "tris_shade": nshade, "size_bytes": size, "preview_paint": spec["paint"],
        "materials": list(M.MATS), "notes": "Knoten " + knoten + "; Zwillingsräder je Seite ein Knoten; schaut nach -Z, rechts +X, Ursprung am Boden mittig "
        "zwischen den Achsen des Motorwagens. cab_end_z = Rückwand des Fahrerhauses. Teilnummern in UV.x, Verdeckung in UV2.x. Gebaut mit "
        "tools/blender/lkw_build.py.",
        **extra,
    }


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    fast, out, names = False, CARS, []
    i = 0
    while i < len(argv):
        if argv[i] == "--schnell":
            fast = True
        elif argv[i] == "--ziel":
            i += 1
            out = argv[i]
        else:
            names.append(argv[i])
        i += 1
    p = os.path.join(out, "MANIFEST.json")
    bad = []
    for n in names or list(SPECS):
        try:
            e = build(n, fast, out)
        except Exception:                                       # die übrigen Modelle trotzdem bauen
            traceback.print_exc()
            bad.append(n)
            continue
        man = json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}
        man[e["file"]] = e
        json.dump(man, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    if bad:
        print("[lkw] FEHLGESCHLAGEN:", ", ".join(bad))


if __name__ == "__main__":
    main()
