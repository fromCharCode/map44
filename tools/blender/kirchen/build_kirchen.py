"""Kirchen und Rathäuser der Stadtteile bauen, Verdeckung backen, als GLB ins Spiel schreiben. Braucht nur Python mit NumPy:

  python3 tools/blender/kirchen/build_kirchen.py -- strehlen [...]

Nutzt den Ablauf der Altstadt (tools/blender/altstadt/build_alt.py), ohne Blender ersetzt ohne_blender.py die Teile, die bpy brauchen. Zusätzlich entsteht je Bau die Umrissstufe umriss_0 aus
umriss() des Bauskripts: unter 1500 Dreiecke, damit die Türme den Stadtteil auch aus zwei Kilometern kenntlich machen.
"""
import json
import os
import sys

sys.dont_write_bytecode = True
HIER = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HIER, os.path.join(HIER, '..', 'altstadt'), os.path.join(HIER, '..', 'landmarks')]
try:
    import bpy  # noqa: F401
    BLENDER = True
except ImportError:
    import ohne_blender
    ohne_blender.platzhalter()
    BLENDER = False
import build_alt
import figuren
import stufen
import figuren_ki
import kirchenlib
import uvlos

GRENZE = 1500
build = build_alt.build
build.ZIEL = os.path.join(HIER, '..', '..', '..', 'godot', 'assets', 'models', 'kirchen')
os.makedirs(build.ZIEL, exist_ok=True)
_man = os.path.join(build.ZIEL, 'MANIFEST.json')
if not os.path.exists(_man):
    with open(_man, 'w') as d:
        d.write('[]')
figuren.FIGUREN.update(figuren_ki.FIGUREN)
if not BLENDER:
    ohne_blender.einrichten(build_alt, stufen, figuren)
_netz = figuren.netz
figuren.netz = lambda fn, n, *a, **k: _netz(fn, getattr(fn, 'nz', n), *a, **k)
try:                                                # altstadt.gd kennt die Platzhalter der gemeinsamen Figurenbibliothek nicht
    import figurstufen
    figurstufen.laden = lambda: None
except ImportError:
    pass
STAND = {}
_schreiben = build.lmlib.write_glb


def write_glb(path, nodes, meshes, *a, **k):
    T = kirchenlib.umrissstufe(STAND['mod'])
    L = []
    for (gr, m), (V, N, U, C, F) in T.items():
        C[:, 0], C[:, 3] = .86, 0
        L.append((m, V, N, U, C, F))
    n = sum(len(t[-1]) for t in L)
    if n >= GRENZE:
        raise ValueError(f'Umrissstufe hat {n} Dreiecke, erlaubt sind unter {GRENZE}')
    meshes['umriss_0'] = L
    nodes.append(('umriss_0', 'umriss_0', (0, 0, 0), 0, 1))
    STAND['umriss'] = n
    STAND['nah'] = sum(len(t[-1]) for q in nodes if q[1] and q[0].split('_')[0] in ('haupt', 'nah', 'fern', 'glas', 'fig') for t in meshes[q[1]])
    _schreiben(path, nodes, meshes, *a, **k)


build.lmlib.write_glb = write_glb


def bauwerk(name):
    STAND['mod'] = __import__(name)
    build_alt.bauwerk(name)
    datei = STAND['mod'].INFO['file']
    a, b = uvlos.entlasten(os.path.join(build.ZIEL, datei))
    print(f'   ohne wirkungslose Eckpunktdaten: {a:.2f} -> {b:.2f} MB')
    L = json.load(open(_man))
    for e in L:
        if e['file'] == datei:
            e.update(source=f'tools/blender/kirchen/{name}.py', tris_nah_mit_figuren=STAND['nah'], tris_umriss=STAND['umriss'])
    json.dump(sorted(L, key=lambda e: e['file']), open(_man, 'w'), indent=2, ensure_ascii=False)
    print(f'   Nahstufe mit Figuren {STAND["nah"]}, Umrissstufe {STAND["umriss"]} Dreiecke')


if __name__ == '__main__':
    try:
        for n in sys.argv[sys.argv.index('--') + 1:]:
            bauwerk(n)
    except Exception:
        # Blender meldet Fehler im Skript sonst mit Rückgabewert 0
        import traceback
        traceback.print_exc()
        sys.exit(1)
