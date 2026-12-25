"""Fahrräder für das Spiel: baut die Räder ohne Person und die Helme (Blender, ohne Fenster).

    blender -b -P tools/blender/rad_build.py -- [Namen] [--schnell] --ziel <Ordner> [--figuren <Ordner mit ped_*.glb>]

Ergebnis je Rad: <Ordner>/<name>_roh.glb mit den Knoten

    Bike
      Body, Lights          Rahmen samt Anbauteilen, Rücklicht
      Wheel_R               Hinterrad, Ursprung in der Nabe
      Fork                  Ursprung auf der Lenkachse, lokale Y-Achse = Lenkachse
        Bar, Lights_F       Gabel, Lenker, Korb; Scheinwerfer
        Wheel_F
      Crank                 Ursprung im Tretlager, dreht um X; rechte Kurbel zeigt nach oben
        Pedal_L, Pedal_R
      Helm                  Orte relativ zum Kopfgelenk der Figur (nur Räder mit Helm)
      Shade                 Schattenkörper ohne Laufräder
      Far                   alles zusammen, vereinfacht

tools/bikes/bau.py setzt danach die Figur darauf und schreibt godot/assets/models/bikes/<name>.glb. Die Werkstoffe sind die der Pkw
(CarPaint, CarDetail, LampEmit), dazu „Spokes“ für die gezeichneten Speichen.
"""
from __future__ import annotations

import json
import math
import os
import sys
import time

import bpy
import numpy as np

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HIER, os.path.join(HIER, "..", "bikes")]
import cars_mesh as M  # noqa: E402
import cars_shade  # noqa: E402
import cars_skin as K  # noqa: E402
from cars_lib import srgb  # noqa: E402
import haltung  # noqa: E402
import rad_parts as T  # noqa: E402

LAMPEN = ("LampEmit",)


def sammeln(bau, node, lampen=None, hi=True, dick=1.0):
    """Bauteil in einen eigenen Sammler bauen und auf die Knoten node und lampen verteilen"""
    b = K.Bag(0.0)
    bau(T.RadBau(b, hi, dick))
    out = K.Bag(0.0)
    for (nd, m), l in b.d.items():
        out.d.setdefault((lampen if lampen and m in LAMPEN else node if nd != "Helm" else nd, m), []).extend(l)
    return out


def lokal(bag, o, R=None):
    """Sammler in das Achsenkreuz des Drehpunkts o (Spielkoordinaten) umrechnen; R = Drehung in Blender-Koordinaten"""
    o = np.array([o[0], -o[2], o[1]], float)
    R = np.eye(3) if R is None else R
    out = K.Bag(0.0)
    for k, l in bag.d.items():
        out.d[k] = [((P - o) @ R, N @ R, kd, v) for P, N, kd, v in l]
    return out


def welt(bag, o):
    """Umkehrung von lokal() ohne Drehung"""
    return lokal(bag, (-o[0], -o[1], -o[2]))


def dazu(ziel, bag, node=None, ohne=()):
    for (nd, m), l in bag.d.items():
        if m not in ohne:
            ziel.d.setdefault((node or nd, m), []).extend(l)


def fest(bag):
    """Sammler ohne die gezeichneten Speichen: Deren Kegel verdecken nichts"""
    out = K.Bag(0.0)
    dazu(out, bag, None, ("Spokes",))
    return out


def dreiecke(bag):
    return [p[0] for (n, m), l in bag.d.items() if m != "Spokes" for p in l]


def alles(R, hi, dick=1.0, raeder=True):
    """Alle Teile an ihrem Platz bei rechter Kurbel vorn, für Ferne, Schatten und Verdeckung"""
    b = K.Bag(0.0)
    dazu(b, sammeln(lambda D: T.rahmen(D, R), "Body", "Lights", hi, dick))
    dazu(b, sammeln(lambda D: T.gabel(D, R), "Body", "Lights", hi, dick))
    if R.helm and raeder:                                         # nur in der Ferne: den Schatten wirft der Helm selbst
        dazu(b, sammeln(lambda D: T.helm_fern(D, R), "Body", None, hi))
    psi = 90.0
    a = math.radians(-psi)                                       # Drehung um X im Spiel, in Blender dieselbe
    c, s = math.cos(a), math.sin(a)
    Rx = np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
    k = sammeln(lambda D: T.kurbel(D, R), "Body", None, hi, dick)
    for key, l in k.d.items():
        k.d[key] = [(P @ Rx.T, N @ Rx.T, kd, v) for P, N, kd, v in l]
    dazu(b, welt(k, R.tret))
    for sd, sg in (("L", -1.0), ("R", 1.0)):
        dazu(b, welt(sammeln(lambda D: T.pedal(D, sg), "Body", None, hi, dick), R.pedal(sd, psi)))
    if raeder:
        for hinten, o in ((True, R.hinten), (False, R.vorn)):
            dazu(b, welt(sammeln(lambda D: T.laufrad(D, R.r, R.tw, hinten, R.schaltung, R.ritzel), "Body", None, hi), o), None, ("Spokes",))
    return b


def build(name, fast, out):
    t0 = time.time()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    R = haltung.Rad(name)
    mats = M.materials(srgb(R.lack)[:3])
    sp = bpy.data.materials.new("Spokes")
    sp.use_backface_culling = False
    mats["Spokes"] = sp
    col = bpy.context.scene.collection
    leer = lambda n, p=None: _leer(col, n, p)
    root = leer("Bike")
    obs, tris = [root], {}

    def netz(nd, bag, parent, ort=(0.0, 0.0, 0.0), bvh=None, nray=24, dist=0.35, boden=False, sym=False, dreh=0.0):
        ob, n = M.build(nd, bag, nd, mats, bvh, not fast and bvh is not None, nray, dist, sym=sym, ground=boden)
        ob.parent = parent
        ob.location = (ort[0], -ort[2], ort[1])
        ob.rotation_euler = (dreh, 0.0, 0.0)
        obs.append(ob)
        tris[nd] = n
        return ob

    rahmen = sammeln(lambda D: T.rahmen(D, R), "Body", "Lights")
    gabel = sammeln(lambda D: T.gabel(D, R), "Bar", "Lights_F")
    rad = {q: sammeln(lambda D: T.laufrad(D, R.r, R.tw, q == "R", R.schaltung, R.ritzel), "Wheel_" + q) for q in "FR"}
    kurbel = sammeln(lambda D: T.kurbel(D, R), "Crank")
    pedal = {q: sammeln(lambda D: T.pedal(D, sg), "Pedal_" + q) for q, sg in (("L", -1.0), ("R", 1.0))}
    # Verdeckung: Rahmen und Gabel sehen das ganze Rad samt Boden, bewegte Teile nur sich selbst
    rest = [p for q, o in (("F", R.vorn), ("R", R.hinten)) for p in dreiecke(welt(rad[q], o))]
    nah = None if fast else M.occluders(rahmen, dreiecke(gabel) + rest)
    netz("Body", rahmen, root, bvh=nah, boden=True)
    netz("Lights", rahmen, root)
    netz("Wheel_R", rad["R"], root, R.hinten, None if fast else M.occluders(fest(rad["R"])), 16, 0.15)
    # Gabel im Achsenkreuz der Lenkachse
    w = math.radians(90.0 - R.steuer)
    c, s = math.cos(w), math.sin(w)
    A = np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
    fork = leer("Fork", root)
    fork.location = (R.lenk0[0], -R.lenk0[2], R.lenk0[1])
    fork.rotation_euler = (w, 0.0, 0.0)
    obs.append(fork)
    gl = lokal(gabel, R.lenk0, A)
    fb = None
    if not fast:
        um = lokal(rahmen, R.lenk0, A)
        fb = M.occluders(gl, dreiecke(um) + dreiecke(lokal(welt(rad["F"], R.vorn), R.lenk0, A)))
    netz("Bar", gl, fork, bvh=fb)
    netz("Lights_F", gl, fork)
    v = np.array([0.0, -(R.vorn[2] - R.lenk0[2]), R.vorn[1] - R.lenk0[1]]) @ A
    netz("Wheel_F", rad["F"], fork, (v[0], v[2], -v[1]), None if fast else M.occluders(fest(rad["F"])), 16, 0.15)
    cr = netz("Crank", kurbel, root, R.tret, None if fast else M.occluders(kurbel), 16, 0.10)
    for sd, sg in (("L", -1.0), ("R", 1.0)):
        netz("Pedal_" + sd, pedal[sd], cr, (sg * T.PEDAL_X, sg * R.kurbel, 0.0), None if fast else M.occluders(pedal[sd]), 16, 0.06)
    if R.helm:
        b = K.Bag(0.0)
        T.helm(b, R.f, R.figur == "frau1")
        netz("Helm", b, root, bvh=None if fast else M.occluders(b), dist=0.08, sym=True)
    far = K.Bag(0.0)
    dazu(far, alles(R, False), "Far")
    netz("Far", far, root, bvh=None if fast else M.occluders(far), nray=12, boden=True)
    # Die Laufräder werfen ihren Schatten selbst, sie drehen sich mit dem Lenker
    sh = alles(R, False, 0.8, False)
    so, nshade = cars_shade.finish([p[0] for (n, m), l in sh.d.items() if m != "LampEmit" for p in l], {})
    so.parent = root
    obs.append(so)
    path = os.path.join(out, name + "_roh.glb")
    size = M.export(path, obs)
    nah_n = sum(n for q, n in tris.items() if q != "Far")
    P = np.concatenate([p.reshape(-1, 3) for p in dreiecke(rahmen) + dreiecke(gabel) + rest])
    lo, hi = P.min(0), P.max(0)
    print("[rad] %-11s L %.3f B %.3f H %.3f  nah %d %s  fern %d  Schatten %d  %d kB  %.0f s"
          % (name, hi[1] - lo[1], hi[0] - lo[0], hi[2], nah_n, tris, tris["Far"], nshade, size // 1024, time.time() - t0))
    return {"file": name + ".glb", "class": "Fahrrad", "rahmen": R.rahmen, "figur": R.figur, "length": round(float(hi[1] - lo[1]), 3), "width": round(float(hi[0] - lo[0]), 3),
            "height": round(float(hi[2]), 3), "wheelbase": R.wb, "wheel_radius": R.r, "development": round(R.development, 3), "steer_deg": R.steuer,
            "tris": nah_n, "tris_parts": tris, "tris_far": tris["Far"], "tris_shade": nshade, "preview_paint": R.lack}


def _leer(col, n, p):
    o = bpy.data.objects.new(n, None)
    o.parent = p
    col.objects.link(o)
    return o


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    fast, out, names, i = False, None, [], 0
    while i < len(argv):
        if argv[i] == "--schnell":
            fast = True
        elif argv[i] == "--ziel":
            i += 1
            out = argv[i]
        elif argv[i] == "--figuren":
            i += 1
            os.environ["PEDS_DIR"] = argv[i]
        else:
            names.append(argv[i])
        i += 1
    if not out:
        raise SystemExit("--ziel fehlt: Ordner für die Rohmodelle")
    os.makedirs(out, exist_ok=True)
    for n in names or list(haltung.RAEDER):
        json.dump(build(n, fast, out), open(os.path.join(out, n + ".json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)


if __name__ == "__main__":
    main()
