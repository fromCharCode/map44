"""Wahrzeichen in Blender bauen, Verdeckung und Anstrahlung backen und als GLB ins Spiel schreiben.

  Blender -b -P tools/blender/landmarks/build.py -- hofkirche [semperoper ...]
  python3 tools/blender/landmarks/build.py -- hofkirche [semperoper ...]      (mit NumPy, SciPy und C-Compiler, ohne Blender)

Je Bauwerk ein Modul mit INFO (Datei, Lage) und bau() -> Geo. Knoten im GLB:
  haupt_*  Mauerwerk, Dächer, Fenster       nah_* / fern_*  Docken in zwei Genauigkeiten (Sichtweite setzt landmarks.gd)
  glas_*   lichtdurchlässige Hofdächer      grob_*          Fernstufe des ganzen Bauwerks (stufen.py), zugleich Schattenkörper
  fig_*    Figuren (gemeinsame Netze)       kollision       Dreiecke für die Physik, unsichtbar
Liegt die Figurenbibliothek vor (figurstufen.py), stehen statt der fig_* Platzhalter figur__Nummer__Name__Werkstoff ohne Netz im GLB,
dazu grund_Größenklasse_Nummer: die Grundmodelle der Figuren, je Größe und Feld von 24 m ein Netz.
"""
import importlib
import json
import math
import os
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
OHNE = None
try:
    import bpy
except ImportError:
    # Ohne Blender rechnet der Rechenkern der Altstadt Verdeckung und Anstrahlung (tools/blender/altstadt/ohne_blender.py). Liegt der
    # Ordner nicht daneben, zeigt OHNE_BLENDER darauf
    sys.path.append(os.environ.get('OHNE_BLENDER', os.path.join(HIER, '..', 'altstadt')))
    import ohne_blender as OHNE
    OHNE.platzhalter()
    import bpy
import numpy as np

import figuren
import lmlib
import figuren_fein  # Dichter der Semperoper, Nymphen des Nymphenbads
import schloss_figuren  # trägt Reiter, Atlanten und Wappenlöwen in figuren.FIGUREN ein

ZIEL = os.path.join(HIER, '..', '..', '..', 'godot', 'assets', 'models', 'landmarks')
FIG_CACHE = os.path.join(HIER, 'figuren.npz')
FIG_TRIS = 4200


def leeren():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.world = bpy.data.worlds.new('w')
    return sc


def netz_objekt(name, V, F):
    """Spielkoordinaten (y oben) -> Blender (z oben)"""
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(V))
    me.vertices.foreach_set('co', np.column_stack([V[:, 0], -V[:, 2], V[:, 1]]).astype(np.float32).ravel())
    me.loops.add(F.size)
    me.loops.foreach_set('vertex_index', F.astype(np.int32).ravel())
    me.polygons.add(len(F))
    me.polygons.foreach_set('loop_start', np.arange(0, F.size, 3, dtype=np.int32))
    me.polygons.foreach_set('loop_total', np.full(len(F), 3, dtype=np.int32))
    me.update(calc_edges=True)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def normalen_setzen(ob, N):
    ob.data.polygons.foreach_set('use_smooth', np.ones(len(ob.data.polygons), dtype=bool))
    ob.data.normals_split_custom_set_from_vertices(np.column_stack([N[:, 0], -N[:, 2], N[:, 1]]).tolist())


def backen(ob, art, proben, **k):
    sc = bpy.context.scene
    me = ob.data
    at = me.color_attributes.new(art, 'FLOAT_COLOR', 'POINT')
    me.color_attributes.active_color = at
    me.attributes.active_color_name = art
    if not me.materials:
        m = bpy.data.materials.new('weiss')
        m.use_nodes = True
        m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.5, .5, .5, 1)
        m.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = 0
        me.materials.append(m)
    bpy.ops.object.select_all(action='DESELECT')
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    sc.cycles.samples = proben
    sc.render.bake.target = 'VERTEX_COLORS'
    bpy.ops.object.bake(type=art, target='VERTEX_COLORS', **k)
    a = np.empty(len(me.vertices) * 4, np.float32)
    me.color_attributes[art].data.foreach_get('color', a)
    return a.reshape(-1, 4)[:, :3].mean(1)


def punktlicht(p, watt, r=.4):
    li = bpy.data.lights.new('l', 'POINT')
    li.energy, li.shadow_soft_size = watt, r
    o = bpy.data.objects.new('l', li)
    o.location = (p[0], -p[2], p[1])
    bpy.context.scene.collection.objects.link(o)
    return o


def messpunkte(V, N, F, je=.14, hoch=18):
    """Messpunkte im Inneren größerer Dreiecke -> (Dreieck, Anteile der Ecken, Netz aus winzigen Dreiecken knapp vor der Fläche)

    Wandfelder haben Eckpunkte nur am Rand, und der liegt unter Rahmen, Pilastern und Gesimsen. Nur an den Eckpunkten gebacken,
    wäre die ganze Wand schwarz."""
    a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]
    fl = np.linalg.norm(np.cross(b - a, c - a), axis=1) / 2
    k = np.where(fl > .05, np.clip(np.ceil(fl / je), 1, hoch), 0).astype(int)
    d = np.repeat(np.arange(len(F)), k)
    i = np.arange(len(d)) - np.repeat(np.cumsum(k) - k, k) + 1
    u, v = (i * .7548776662 + d * .137) % 1, (i * .5698402910 + d * .371) % 1
    um = u + v > 1
    u[um], v[um] = 1 - u[um], 1 - v[um]
    B = np.stack([1 - u - v, u, v], 1)
    P = np.einsum('ij,ijk->ik', B, V[F[d]])
    n = np.einsum('ij,ijk->ik', B, N[F[d]])
    n /= np.maximum(1e-9, np.linalg.norm(n, axis=1, keepdims=True))
    h = np.where(np.abs(n[:, 1:2]) < .8, [[0., 1, 0]], [[1., 0, 0]])
    t = np.cross(h, n)
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    q = np.cross(n, t)
    P = P + n * .006
    M = np.stack([P + t * .003, P - t * .0015 + q * .0026, P - t * .0015 - q * .0026], 1).reshape(-1, 3)
    return d, B, fl[d] / k[d], M, np.arange(len(M)).reshape(-1, 3)


def ausgleichen(F, d, B, gew, frei_p, frei_v, wert_v, wert_p, runden=90):
    """Eckpunktwerte so wählen, dass die Fläche im Inneren die gemessenen Werte trifft (kleinste Quadrate, konjugierte Gradienten).
    Verdeckte Messungen zählen nicht; Eckpunkte ohne eigene Messung folgen ihren Nachbarn"""
    n = len(wert_v)
    I = F[d][frei_p]
    W = B[frei_p]
    g = gew[frei_p]
    T = np.unique(d)
    E = np.concatenate([F[T][:, [0, 1]], F[T][:, [1, 2]], F[T][:, [2, 0]]])
    beruehrt = np.zeros(n, bool)
    beruehrt[F[T].ravel()] = True
    eigen = np.where(frei_v, .06, 0.0) + np.where(beruehrt, 1e-5, 1e3)
    glatt = .004

    def mal(x):
        y = eigen * x
        r = g * (W * x[I]).sum(1)
        y += np.bincount(I.ravel(), (W * r[:, None]).ravel(), n)
        e = glatt * (x[E[:, 0]] - x[E[:, 1]])
        return y + np.bincount(E[:, 0], e, n) - np.bincount(E[:, 1], e, n)

    b = eigen * wert_v + np.bincount(I.ravel(), (W * (g * wert_p[frei_p])[:, None]).ravel(), n)
    di = eigen + np.bincount(I.ravel(), (W * W * g[:, None]).ravel(), n) + glatt * (np.bincount(E[:, 0], minlength=n) + np.bincount(E[:, 1], minlength=n))
    x = wert_v.astype(float).copy()
    r = b - mal(x)
    z = r / di
    p, rz = z.copy(), r @ z
    for _ in range(runden):
        q = mal(p)
        al = rz / max(p @ q, 1e-30)
        x += al * p
        r -= al * q
        z = r / di
        neu = r @ z
        if neu < 1e-10:
            break
        p, rz = z + neu / rz * p, neu
    return np.clip(x, 0, 1)


def figuren_bauen():
    """alle Figuren einmal ausdünnen und backen, Ergebnis liegt als npz neben dem Skript"""
    stand = max(os.path.getmtime(m.__file__) for m in (figuren, schloss_figuren, figuren_fein))
    if os.path.exists(FIG_CACHE) and os.path.getmtime(FIG_CACHE) > stand:
        d = np.load(FIG_CACHE)
        # nur gültig, wenn alle Figuren darin stehen
        if all('V_' + nm in d.files for nm in figuren.FIGUREN):
            return {nm: tuple(d[p + nm] for p in ('V_', 'N_', 'F_', 'C_')) for nm in figuren.FIGUREN}
    sc = leeren()
    out, Vs, Fs, Ns, off, teile = {}, [], [], [], 0, []
    # Jedes fertige Netz wird sofort abgelegt: Bricht ein Lauf an seiner Zeitgrenze ab, setzt der nächste dort fort
    ablage = FIG_CACHE + '.teile'
    os.makedirs(ablage, exist_ok=True)
    for i, (nm, fn) in enumerate(figuren.FIGUREN.items()):
        teil = os.path.join(ablage, nm + '.npz')
        if os.path.exists(teil) and os.path.getmtime(teil) > stand:
            d = np.load(teil)
            V, N, F = d['V'], d['N'], d['F']
            teile.append((nm, off, len(V)))
            out[nm] = [V, N, F]
            Vs.append(V + [i * 6.0, 0, 0]); Fs.append(F + off); Ns.append(N)
            off += len(V)
            continue
        V, N, F = figuren.netz(fn, getattr(fn, 'nz', 130))
        ob = netz_objekt(nm, V, F)
        md = ob.modifiers.new('d', 'DECIMATE')
        md.ratio = min(1.0, getattr(fn, 'tris', FIG_TRIS) / len(F))
        ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
        ev.calc_loop_triangles()
        v = np.empty(len(ev.vertices) * 3, np.float32)
        ev.vertices.foreach_get('co', v)
        v = v.reshape(-1, 3)
        f = np.empty(len(ev.loop_triangles) * 3, np.int32)
        ev.loop_triangles.foreach_get('vertices', f)
        V = np.column_stack([v[:, 0], v[:, 2], -v[:, 1]]).astype(float)
        F = f.reshape(-1, 3)
        N = figuren.normalen(fn, V)
        bpy.data.objects.remove(ob)
        np.savez(teil + '.neu.npz', V=V, N=N, F=F)
        os.replace(teil + '.neu.npz', teil)
        teile.append((nm, off, len(V)))
        out[nm] = [V, N, F]
        Vs.append(V + [i * 6.0, 0, 0]); Fs.append(F + off); Ns.append(N)
        off += len(V)
    ob = netz_objekt('alle', np.concatenate(Vs), np.concatenate(Fs))
    normalen_setzen(ob, np.concatenate(Ns))
    sc.world.light_settings.distance = .5
    ao = backen(ob, 'AO', 96)
    # Licht von schräg unten aus acht Richtungen, vorn kräftiger
    for k in range(8):
        a = math.radians(45 * k)
        li = bpy.data.lights.new('s', 'SUN')
        li.energy = 1.0 + .8 * math.cos(a)
        o = bpy.data.objects.new('s', li)
        # Lichtrichtung ist -Z der Lampe: von vorn (-z im Spiel = +y in Blender) unten nach oben
        from mathutils import Vector
        d = Vector((math.sin(a) * .75, -math.cos(a) * .75, .66))
        o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
        sc.collection.objects.link(o)
    fl = backen(ob, 'DIFFUSE', 64, pass_filter={'DIRECT'})
    fl = fl / np.percentile(fl, 97)
    for nm, o0, n in teile:
        C = np.ones((n, 4))
        C[:, 0], C[:, 1], C[:, 2], C[:, 3] = np.clip(ao[o0:o0 + n], 0, 1), 0, .82, np.sqrt(np.clip(fl[o0:o0 + n] * .75, 0, 1))
        out[nm].append(C)
    np.savez_compressed(FIG_CACHE, **{p + nm: a.astype(np.float32 if p != 'F_' else np.int32) for nm, t in out.items() for p, a in zip(('V_', 'N_', 'F_', 'C_'), t)})
    return {k: tuple(v) for k, v in out.items()}


def bauwerk(name):
    t0 = time.time()
    mod = importlib.import_module(name)
    figs = figuren_bauen()
    sc = leeren()
    g = mod.bau()
    info = dict(mod.INFO)
    teile = g.merge()
    # ein gemeinsames Netz zum Backen, Figuren als zusätzliche Verschatter
    keys = list(teile)
    Vs, Ns, Fs, off, lage = [], [], [], 0, {}
    for k in keys:
        V, N, U, C, F = teile[k]
        lage[k] = (off, len(V))
        Vs.append(V); Ns.append(N); Fs.append(F + off)
        off += len(V)
    if not all(np.isfinite(a).all() for a in Vs + Ns):
        raise ValueError('ungültige Eckpunkte in ' + ', '.join('/'.join(k) for k, a, b in zip(keys, Vs, Ns) if not (np.isfinite(a).all() and np.isfinite(b).all())))
    alleF = np.concatenate([F for k, F in zip(keys, Fs) if k[0] not in ('fern', 'glas')])
    ob = netz_objekt('bau', np.concatenate(Vs), alleF)
    normalen_setzen(ob, np.concatenate(Ns))
    gross = len(alleF) > 600000          # Zwinger: weniger Messpunkte und Proben, sonst dauert das Backen über eine Viertelstunde
    d, B, gew, MV, MF = messpunkte(np.concatenate(Vs), np.concatenate(Ns), alleF, *((.32, 9) if gross else (.14, 18)))
    mess = netz_objekt('mess', MV, MF)
    for nm, p, yaw, s in g.inst:
        v, n, f, c = figs[nm]
        a, b = math.cos(yaw), math.sin(yaw)
        R = np.array([[a, 0, b], [0, 1, 0], [-b, 0, a]])
        netz_objekt('f', v @ R.T * s + np.array(p), f)
    # Boden
    # die meisten Bauwerke stehen auf Höhe 0, der Zwingergraben liegt tiefer (INFO "boden")
    yb = info.get('boden', -.05)
    netz_objekt('boden', np.array([[-300, yb, -300], [300, yb, -300], [300, yb, 300], [-300, yb, 300]], float), np.array([[0, 2, 1], [0, 3, 2]]))
    sc.world.light_settings.distance = info.get('ao_weite', 3.5)
    ao = backen(ob, 'AO', 72)
    ao_m = backen(mess, 'AO', 32).reshape(-1, 3).mean(1)
    t1 = time.time()
    # Bodenstrahler rund um den Umriss, dazu die im Modul angegebenen Strahler auf Dächern
    for p, w in info.get('strahler') or getattr(mod, 'strahler', lambda: [])():
        punktlicht(p, w)
    fl = backen(ob, 'DIFFUSE', 32 if gross else 48, pass_filter={'DIRECT', 'INDIRECT'})
    ref = np.percentile(fl[fl > 1e-5], 95) if (fl > 1e-5).any() else 1.0
    fl_m = backen(mess, 'DIFFUSE', 14 if gross else 20, pass_filter={'DIRECT', 'INDIRECT'}).reshape(-1, 3).mean(1)
    fl, fl_m = (np.sqrt(1 - np.exp(-1.6 * np.maximum(q, 0) / ref)) for q in (fl, fl_m))
    # hinter der Gliederung liegende Punkte haben keinen freien Himmel und keinen Weg nach außen
    frei_p, frei_v = ao_m > .04, ao > .04
    ao, fl = (ausgleichen(alleF, d, B, gew, frei_p, frei_v, a, b) for a, b in ((np.clip(ao, 0, 1), np.clip(ao_m, 0, 1)), (fl, fl_m)))
    t2 = time.time()
    # Stücke für Ausschnitt und LOD
    zelle = info.get('zelle', 30.0)
    meshes, nodes = {}, []
    grp = {}
    for k in keys:
        V, N, U, C, F = teile[k]
        o0, n = lage[k]
        if k[0] in ('fern', 'glas'):
            C[:, 0], C[:, 3] = .75, .5
        else:
            C[:, 0], C[:, 3] = ao[o0:o0 + n], fl[o0:o0 + n]
        m = V[F].mean(1)
        ky = (np.floor(m[:, 0] / zelle + 50) * 10000 + np.floor(m[:, 2] / zelle + 50) * 10 + (m[:, 1] > info.get('teilhoehe', 21.0))).astype(np.int64)
        for q, t in lmlib.chunks(V, N, U, C, F, ky).items():
            grp.setdefault((k[0], q), []).append((k[1],) + t)
    nm0 = {'main': 'haupt', 'nah': 'nah', 'fern': 'fern', 'glas': 'glas'}
    for i, ((gr, q), surf) in enumerate(sorted(grp.items())):
        nm = f'{nm0[gr]}_{i}'
        # Ursprung in die Mitte legen: Godot misst LOD und Sichtweite am Hüllquader
        meshes[nm] = surf
        nodes.append((nm, nm, (0, 0, 0), 0, 1))
    bib = None
    try:
        import figurstufen
        bib = figurstufen.laden() if g.inst else None
        for kl, surf in (figurstufen.grund_setzen(g, bib) if bib else {}).items():
            meshes[f'grund_{kl}'] = surf
            nodes.append((f'grund_{kl}', f'grund_{kl}', (0, 0, 0), 0, 1))
    except Exception:
        import traceback
        print('Error: Figurenstufen fehlen bei', name)
        traceback.print_exc()
        bib = None
        meshes = {k: v for k, v in meshes.items() if not k.startswith('grund_')}
        nodes = [k for k in nodes if not k[0].startswith('grund_')]
    for i, (nm, p, yaw, s) in enumerate(g.inst):
        mt = g.figmat.get(i, 'Stone')
        if bib:
            nodes.append((f'figur__{i}__{nm}__{mt}', None, p, yaw, s))
            continue
        mn = f'fig_{nm}_{mt}'
        if mn not in meshes:
            v, n, f, c = figs[nm]
            meshes[mn] = [(mt, v, n, np.zeros((len(v), 2)), c, f)]
        nodes.append((f'fig_{i}_{nm}', mn, p, yaw, s))
    grob = weit = 0
    try:
        import stufen
        gut = np.concatenate([np.full(lage[k][1], k[0] not in ('fern', 'glas')) for k in keys])
        meshes['grob_0'] = stufen.bauen(mod, figs, np.concatenate(Vs)[gut], np.concatenate(Ns)[gut], ao[gut], fl[gut], mit_figuren=not bib)
        grob = sum(len(t[-1]) for t in meshes['grob_0'])
        nodes.append(('grob_0', 'grob_0', (0, 0, 0), 0, 1))
        # Der Import vereinfacht die vielen Einzelteile nicht, deshalb für den Blick über die Stadt ein eigenes, flaches Netz
        meshes['weit_0'] = stufen.bauen(mod, figs, np.concatenate(Vs)[gut], np.concatenate(Ns)[gut], ao[gut], fl[gut], mit_figuren=not bib, weit=True)
        weit = sum(len(t[-1]) for t in meshes['weit_0'])
        nodes.append(('weit_0', 'weit_0', (0, 0, 0), 0, 1))
    except Exception:
        # Ohne Fernstufe bleibt das Modell voll nutzbar, nur teurer
        import traceback
        print('Error: Fernstufe fehlt bei', name)
        traceback.print_exc()
        for q in ('grob_0', 'weit_0'):
            if not any(k[0] == q for k in nodes):
                meshes.pop(q, None)
    if g.col:
        P = np.array(g.col, float).reshape(-1, 3, 3)
        # Dreiecke ohne Fläche liefern der Physik keine Normale
        P = P[np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1) > 1e-6].reshape(-1, 3)
        meshes['kollision'] = [('Kollision', P, None, None, None, np.arange(len(P)).reshape(-1, 3))]
        nodes.append(('kollision', 'kollision', (0, 0, 0), 0, 1))
    ziel = os.path.join(ZIEL, info['file'])
    if 'schnitt' in info:
        # großes Bauwerk in zwei Dateien: gemeinsam gerechnet, erst beim Schreiben geteilt
        zweite, hinten = info['schnitt']
        teil2 = haelfte(nodes, meshes, hinten)
        lmlib.write_glb(os.path.join(ZIEL, zweite), *teil2)
        nodes, meshes = haelfte(nodes, meshes, lambda p: ~hinten(p))
    lmlib.write_glb(ziel, nodes, meshes)
    ntri = sum(len(t[-1]) for ms in meshes.values() for t in ms)
    st = {k[0]: 0 for k in keys}
    for k in keys:
        st[k[0]] += len(teile[k][4])
    allV = np.concatenate(Vs)
    print(f'== {name}: {st}, Figuren {len(g.inst)}, Messpunkte {len(d)}, GLB {os.path.getsize(ziel) / 1e6:.1f} MB, Backen {t1 - t0:.0f}+{t2 - t1:.0f} s')
    man = os.path.join(ZIEL, 'MANIFEST.json')
    L = json.load(open(man))
    L = [e for e in L if e['file'] != info['file']]
    if 'schnitt' in info:
        P = np.concatenate([t[1] for k, ms in teil2[1].items() if k.split('_')[0] in ('haupt', 'nah') for t in ms])
        lo, hi = P.min(0), P.max(0)
        L = [e for e in L if e['file'] != zweite]
        L.append({"file": zweite, "width_x": round(float(hi[0] - lo[0]), 2), "depth_z": round(float(hi[2] - lo[2]), 2), "height": round(float(hi[1]), 1),
                  "tris": int(sum(len(t[-1]) for k, ms in teil2[1].items() if k.split('_')[0] in ('haupt', 'nah') for t in ms)),
                  "source": f"tools/blender/landmarks/{name}.py", "notes": f"zweiter Teil zu {info['file']}, gleicher Ursprung"})
    lo, hi = allV.min(0), allV.max(0)
    L.append({"file": info['file'], "width_x": round(float(hi[0] - lo[0]), 2), "depth_z": round(float(hi[2] - lo[2]), 2), "height": round(float(hi[1]), 1),
              "tris": int(st.get('main', 0) + st.get('nah', 0)), "figures": len(g.inst), "tris_far": grob, "tris_weit": weit, "source": f"tools/blender/landmarks/{name}.py", "notes": info.get('notes', '')})
    json.dump(L, open(man, 'w'), indent=2, ensure_ascii=False)


def haelfte(nodes, meshes, wahl):
    """Knoten und Netze, deren Dreiecksmitten (bei Figuren deren Standpunkt) wahl(Punkte) erfüllen"""
    no, me = [], {}
    for nm, mn, p, yaw, s in nodes:
        if mn is None or mn.startswith('fig_'):
            if wahl(np.array([p], float))[0]:
                no.append((nm, mn, p, yaw, s))
                if mn:
                    me[mn] = meshes[mn]
            continue
        surf = []
        for mt, V, N, U, C, F in meshes[mn]:
            F = F[wahl(V[F].mean(1))]
            if len(F):
                q, neu = np.unique(F, return_inverse=True)
                surf.append((mt, V[q]) + tuple(None if t is None else t[q] for t in (N, U, C)) + (neu.reshape(-1, 3),))
        if surf:
            me[mn] = surf
            no.append((nm, mn, p, yaw, s))
    return no, me


def _ohne_blender():
    """ersetzt die Teile, die Blender brauchen: Strahlen, Licht, Verringern und die Suche der nächsten Eckpunkte"""
    import types

    import stufen
    hier = sys.modules[__name__]
    fertig = figuren_bauen
    ba = types.SimpleNamespace(build=hier, AKT={})
    OHNE.einrichten(ba, stufen, figuren)
    hier.netz_objekt = ba._netz
    stufen.ausduennen = lambda v, f, ziel: (v, f) if len(f) <= ziel else OHNE.verringern(v, f, ziel)

    def figuren_frei():
        stand = max(os.path.getmtime(m.__file__) for m in (figuren, schloss_figuren, figuren_fein))
        if os.path.exists(FIG_CACHE) and os.path.getmtime(FIG_CACHE) > stand and all('V_' + nm in np.load(FIG_CACHE).files for nm in figuren.FIGUREN):
            return fertig()
        T = {nm: OHNE.figur(figuren, nm, getattr(fn, 'tris', FIG_TRIS)) for nm, fn in figuren.FIGUREN.items()}
        ref = np.percentile(np.concatenate([t[4] for t in T.values()]), 97)
        out = {}
        for nm, (V, N, F, ao, fl) in T.items():
            C = np.ones((len(V), 4))
            C[:, 0], C[:, 1], C[:, 2], C[:, 3] = np.clip(ao, 0, 1), 0, .82, np.sqrt(np.clip(fl / ref * .75, 0, 1))
            out[nm] = V, N, F, C
        np.savez_compressed(FIG_CACHE, **{p + nm: a.astype(np.float32 if p != 'F_' else np.int32) for nm, t in out.items() for p, a in zip(('V_', 'N_', 'F_', 'C_'), t)})
        return out

    hier.figuren_bauen = figuren_frei


if OHNE:
    _ohne_blender()

if __name__ == '__main__':
    try:
        for n in sys.argv[sys.argv.index('--') + 1:]:
            bauwerk(n)
    except Exception:
        # Blender meldet Fehler im Skript sonst mit Rückgabewert 0
        import traceback
        traceback.print_exc()
        sys.exit(1)
