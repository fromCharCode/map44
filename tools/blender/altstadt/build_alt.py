"""Weltliche Bauten der Altstadt in Blender bauen, Verdeckung und Anstrahlung backen, als GLB ins Spiel schreiben.

  Blender -b -P tools/blender/altstadt/build_alt.py -- staendehaus [...]
  python3 tools/blender/altstadt/build_alt.py -- staendehaus [...]        (mit NumPy, SciPy und C-Compiler, siehe ohne_blender.py)

Nutzt Baukasten und Backen der Wahrzeichen (tools/blender/landmarks). Liegen die nicht daneben, zeigt LANDMARKS_PY auf den Ordner.
Unterschiede: eigener Zielordner, nur die im Bauwerk benutzten Figuren, Dreiecke je Figur nach ihrer größten Verwendung gestaffelt,
und als Boden beim Backen das echte Gelände (die Brühlsche Gasse liegt acht Meter unter der Terrasse).
"""
import importlib
import json
import math
import os
import struct
import sys

sys.dont_write_bytecode = True
HIER = os.path.dirname(os.path.abspath(__file__))
LM = os.environ.get('LANDMARKS_PY', os.path.join(HIER, '..', 'landmarks'))
sys.path[:0] = [HIER, LM]
import numpy as np
try:
    import bpy  # noqa: F401
    BLENDER = True
except ImportError:                                 # ohne Blender: Strahlen, Licht und Figuren rechnet rechenkern.c
    import ohne_blender
    ohne_blender.platzhalter()
    BLENDER = False
import build
import stufen
import figuren
import figuren_alt
import gelaende
import terrassenlib
import schlank
import glb_packen

build.ZIEL = os.environ.get('ALT_ZIEL') or os.path.join(HIER, '..', '..', '..', 'godot', 'assets', 'models', 'altstadt')
figuren.FIGUREN.update(figuren_alt.NEU)
AKT = {}
GRUPPEN = ('nacht', 'abend', 'mittag', 'morgen', 'wa_saxonia', 'wa_mars', 'do_traeger', 'do_ross_l', 'do_ross_r', 'ta_wappen', 'ta_giebel', 'ta_giebel_r', 'ta_mars', 'ta_minerva', 'ta_grotte', 'ta_grotte_r', 'sc_giebel')      # mehrere Figuren in einem Netz


def tris(groesse):
    """Dreiecke einer Figur nach ihrer größten Höhe im Bauwerk: Masken von 60 cm brauchen keine 4000"""
    return int(np.clip(900 + 1150 * groesse, 1200, 6500))


def figuren_bauen():
    """wie build.figuren_bauen, aber nur für die Figuren dieses Bauwerks und mit gestaffelter Auflösung"""
    import bpy
    from mathutils import Vector
    nutz = {}
    putz = set()                                    # Stuck und Holzschnitzerei verwittern nicht schwarz wie Sandstein
    for i, (nm, p, yaw, s) in enumerate(AKT['geo'].inst):
        nutz[nm] = max(nutz.get(nm, 0), s)
        if AKT['geo'].figmat.get(i, '').startswith(('Putz', 'TuerHolz')):
            putz.add(nm)
    sc = build.leeren()
    out, Vs, Fs, Ns, off, teile = {}, [], [], [], 0, []
    for i, (nm, gr) in enumerate(sorted(nutz.items())):
        fn = figuren.FIGUREN[nm]
        V, N, F = figuren.netz(fn, 130)
        ob = build.netz_objekt(nm, V, F)
        md = ob.modifiers.new('d', 'DECIMATE')
        md.ratio = min(1.0, getattr(fn, 'tris', tris(gr) * (2.2 if nm in GRUPPEN else 1)) / len(F))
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
        teile.append((nm, off, len(V)))
        out[nm] = [V, N, F]
        Vs.append(V + [i * 6.0, 0, 0]); Fs.append(F + off); Ns.append(N)
        off += len(V)
    if not teile:
        return {}
    ob = build.netz_objekt('alle', np.concatenate(Vs), np.concatenate(Fs))
    build.normalen_setzen(ob, np.concatenate(Ns))
    sc.world.light_settings.distance = .5
    ao = build.backen(ob, 'AO', 96)
    for k in range(8):
        a = math.radians(45 * k)
        li = bpy.data.lights.new('s', 'SUN')
        li.energy = 1.0 + .8 * math.cos(a)
        o = bpy.data.objects.new('s', li)
        o.rotation_euler = Vector((math.sin(a) * .75, -math.cos(a) * .75, .66)).to_track_quat('-Z', 'Y').to_euler()
        sc.collection.objects.link(o)
    fl = build.backen(ob, 'DIFFUSE', 64, pass_filter={'DIRECT'})
    fl = fl / np.percentile(fl, 97)
    for nm, o0, n in teile:
        C = np.ones((n, 4))
        C[:, 0], C[:, 1], C[:, 2], C[:, 3] = np.clip(ao[o0:o0 + n], 0, 1), 0, .34 if nm in putz else .82, np.sqrt(np.clip(fl[o0:o0 + n] * .75, 0, 1))
        # Bauten ohne Strahler: Figuren dürfen nachts nicht als Einzige leuchten
        C[:, 3] *= math.sqrt(AKT['info'].get('flut', 1.0)) if AKT['strahler'] else 0
        out[nm].append(C)
    return {k: tuple(v) for k, v in out.items()}


_netz = build.netz_objekt


_leeren = build.leeren


def leeren():
    # Die neue Welt leuchtet von Haus aus grau und zählte beim Backen als Anstrahlung mit: Nachts leuchtete dann jede Wand
    # gleichmäßig, auch an Bauten ganz ohne Strahler. Die Verdeckung hängt nicht von der Farbe ab
    sc = _leeren()
    sc.world.color = (0, 0, 0)
    return sc


_stuecke = build.lmlib.chunks


def stuecke(V, N, U, C, F, ky):
    k = AKT['info'].get('flut', 1.0) if AKT['strahler'] else 0.0
    if k < 1 and np.ptp(C[:, 3]) == 0:            # Fernstufe trägt einen festen Wert, der nur für rundum angestrahlte Bauten gilt
        k = 0.0
    C[:, 3] *= math.sqrt(k)
    return _stuecke(V, N, U, C, F, ky)


def netz_objekt(name, V, F):
    if name == 'boden':
        i = AKT['info']
        a, b = math.cos(math.radians(i['yaw'])), math.sin(math.radians(i['yaw']))
        n = 160                                     # 1 m wie im Spiel, sonst verdecken schräge Maschen die Mauerfüße
        g = np.arange(n) - n / 2 + .5
        R = n * .72
        feld = gelaende.Feld(i['x'] - R, i['z'] - R, i['x'] + R, i['z'] + R, gang=True)
        P = []
        for z in g:
            for x in g:
                X, Z = i['x'] + a * x + b * z, i['z'] - b * x + a * z
                P.append((x, feld(X, Z) - i.get('y', 0.0) - .05, z))
        q = (np.arange(n - 1)[:, None] * n + np.arange(n - 1)[None]).ravel()
        V, F = np.array(P), np.concatenate([np.stack([q, q + n, q + 1], 1), np.stack([q + 1, q + n, q + n + 1], 1)])
    return _netz(name, V, F)


build.netz_objekt = netz_objekt
build.figuren_bauen = figuren_bauen
build.leeren = leeren
build.lmlib.chunks = stuecke


def ausduennen(v, f, ziel):
    """Figur für die Fernstufe: Eckpunkte in Würfelzellen zusammenziehen, bis höchstens rund 'ziel' Dreiecke bleiben. Blenders
    Verringerung hält an den vielen losen Teilen der Figuren an und ließ das Dreifache stehen"""
    if len(f) <= ziel:
        return v, f
    lo = v.min(0)
    a, b, gut = np.ptp(v, axis=0).max() / 60, np.ptp(v, axis=0).max() / 3, None
    for i in range(14):
        h = math.sqrt(a * b)
        if i > 8 and gut is None:                   # flache, breite Figuren (Laubkränze) brauchen gröbere Zellen, sonst blieben sie voll stehen
            h = a = b = b * 1.25
        elif i > 8:
            break
        _, inv = np.unique(np.floor((v - lo) / h).astype(np.int64) @ np.array([1 << 40, 1 << 20, 1]), return_inverse=True)
        inv = inv.ravel()
        n = np.bincount(inv)
        P = np.stack([np.bincount(inv, v[:, i]) / n for i in range(3)], 1)
        F = inv[f]
        F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]
        F = F[np.unique(np.sort(F, 1), axis=0, return_index=True)[1]]
        if len(F) > ziel:
            a = h
        elif len(F) or i < 9:
            b, gut = h, (P, F)
    if gut is None or not len(gut[1]):
        return v, f
    P, F = gut
    u, i = np.unique(F, return_inverse=True)
    return P[u], i.reshape(-1, 3)


_schreiben = build.lmlib.write_glb


def write_glb(path, nodes, meshes, *a, **k):
    """wie lmlib.write_glb, Flächen unter 65536 Eckpunkten mit kurzen Indizes (spart ein Sechstel der Dateigröße)"""
    _schreiben(path, nodes, meshes, *a, **k)
    roh = open(path, 'rb').read()
    n = struct.unpack('<I', roh[12:16])[0]
    j, bin_ = json.loads(roh[20:20 + n]), roh[28 + n:]
    kurz = {}
    for m in j['meshes']:
        for p in m['primitives']:
            if j['accessors'][p['indices']]['componentType'] == 5125 and j['accessors'][p['attributes']['POSITION']]['count'] < 65535:
                kurz[j['accessors'][p['indices']]['bufferView']] = p['indices']
    buf = bytearray()
    for i, w in enumerate(j['bufferViews']):
        b = bin_[w['byteOffset']:w['byteOffset'] + w['byteLength']]
        if i in kurz:
            b = np.frombuffer(b, np.uint32).astype(np.uint16).tobytes()
            j['accessors'][kurz[i]]['componentType'] = 5123
        buf.extend(bytes(-len(buf) % 4))
        w['byteOffset'], w['byteLength'] = len(buf), len(b)
        buf.extend(b)
    buf.extend(bytes(-len(buf) % 4))
    j['buffers'] = [{'byteLength': len(buf)}]
    q = json.dumps(j, separators=(',', ':')).encode()
    q += b' ' * (-len(q) % 4)
    with open(path, 'wb') as d:
        d.write(struct.pack('<III', 0x46546C67, 2, 28 + len(q) + len(buf)) + struct.pack('<II', len(q), 0x4E4F534A) + q + struct.pack('<II', len(buf), 0x004E4942) + bytes(buf))


build.lmlib.write_glb = write_glb
stufen.ausduennen = ausduennen
if not BLENDER:
    ohne_blender.einrichten(sys.modules[__name__], stufen, figuren)
try:                                                # altstadt.gd setzt die Figuren selbst und kennt die Platzhalter der Bibliothek nicht
    import figurstufen
    figurstufen.laden = lambda: None
except ImportError:
    pass
stufen.GLIED = .08                                  # Fernstufe steht erst ab gut 70 m: darunter liegen anderthalb Bildpunkte


class _Fertig:
    """Bauwerksmodul, dessen Geometrie schon steht (die Figurenliste wird vor dem Backen gebraucht)"""

    def __init__(self, mod):
        self.INFO = mod.INFO
        # Für die Fernstufe wird ein zweites Mal gebaut, dann mit grober Gliederung
        self.bau = lambda: altern(mod.bau()) if build.lmlib.GROB else AKT['geo']
        self.strahler = getattr(mod, 'strahler', lambda: [])


# Alterswerte der Module (0 frisch, 1 schwarz verkrustet) auf das gemessene Bild gezogen: Wandflächen bleiben ockergelb, nur
# Gesimse, Mauerkronen und Figuren werden fast schwarz. Ohne die Kurve liegt alles im selben Graubraun dazwischen.
ALTER = ([0, .30, .55, .65, .80, 1], [0, .12, .32, .50, .90, 1])
STEIN = ('Stone', 'SteinOcker', 'SteinEck', 'SteinRat', 'Bossen', 'Bruch')


BODEN = ('Kies', 'Rasen', 'Platten', 'Pflaster', 'Gehweg', 'Granit', 'Erde', 'BohlenGrau', 'Blechdeck', 'Dachbahn', 'ZinkDach', 'Zink')


def teilen(t, grenze):
    """Waagerechte Flächen in Dreiecke mit Kanten bis zur Grenze zerlegen. Die Verdeckung liegt an den Eckpunkten: Eine Kiesfläche mit
    40 m langen Kanten zöge den dunklen Punkt an einer Mauer sonst als Schatten quer über den ganzen Garten. Geteilt wird nur nach der
    Kantenlänge, Nachbardreiecke teilen ihre gemeinsame Kante deshalb gleich"""
    V, N, U, C, F = [np.asarray(q) for q in t]
    e = V[F]
    n = np.cross(e[:, 1] - e[:, 0], e[:, 2] - e[:, 0])
    eben = np.abs(n[:, 1]) > .97 * np.maximum(1e-9, np.linalg.norm(n, axis=1))
    fertig, F = [F[~eben]], F[eben]
    while len(F):
        L = np.linalg.norm(V[F] - V[F[:, (1, 2, 0)]], axis=2)          # Kante i läuft von Ecke i zu Ecke i + 1
        gr = L.max(1) > grenze
        fertig.append(F[~gr])
        F, L = F[gr], L[gr]
        if not len(F):
            break
        i, z = L.argmax(1), np.arange(len(F))
        a, b, c = F[z, i], F[z, (i + 1) % 3], F[z, (i + 2) % 3]
        k, inv = np.unique(np.sort(np.stack([a, b], 1), 1), axis=0, return_inverse=True)
        m = len(V) + inv.reshape(-1)
        V, N, U, C = [np.concatenate([q, (q[k[:, 0]] + q[k[:, 1]]) / 2]).astype(q.dtype) for q in (V, N, U, C)]
        F = np.concatenate([np.stack([a, m, c], 1), np.stack([m, b, c], 1)]).astype(F.dtype)
    return V, N, U, C, np.concatenate(fertig)


def altern(g):
    roh = g.merge

    def merge():
        T = roh()
        for k, t in T.items():
            if k[1] in STEIN:
                t[3][:, 2] = np.interp(t[3][:, 2], *ALTER)
        for k in T:
            if k[1] in BODEN:
                T[k] = teilen(T[k], 12.0 if build.lmlib.GROB else 3.5)
        return T
    g.merge = merge
    return g


def bauwerk(name):
    mod = importlib.import_module(name)
    terrassenlib.LAMPEN.clear()
    AKT['geo'], AKT['info'] = altern(mod.bau()), mod.INFO
    AKT['strahler'] = bool(getattr(mod, 'strahler', lambda: [])())
    echt = importlib.import_module
    build.importlib = type('I', (), {'import_module': staticmethod(lambda n: _Fertig(mod) if n == name else echt(n))})
    stufen.GLIED = mod.INFO.get('glied', .08)                      # sehr reich gegliederte Bauten: gröbere Fernstufe
    build.bauwerk(name)
    a, b = schlank.schlank(os.path.join(build.ZIEL, mod.INFO['file']))
    glb_packen.packen(os.path.join(build.ZIEL, mod.INFO['file']))
    print(f'   ohne überflüssige UV: {a:.1f} -> {b:.1f} MB, Normalen gepackt: {os.path.getsize(os.path.join(build.ZIEL, mod.INFO["file"])) / 1e6:.1f} MB')
    man = os.path.join(build.ZIEL, 'MANIFEST.json')
    L = json.load(open(man))
    for e in L:
        if e['file'] == mod.INFO['file']:
            e['source'] = f'tools/blender/altstadt/{name}.py'
    json.dump(L, open(man, 'w'), indent=2, ensure_ascii=False)


if __name__ == '__main__':
    try:
        for n in sys.argv[sys.argv.index('--') + 1:]:
            if not os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), n + '.py')):
                print(f'== {n}: kein Modul dieses Namens, übersprungen')
                continue
            bauwerk(n)
    except Exception:
        import traceback
        traceback.print_exc()
        sys.exit(1)
