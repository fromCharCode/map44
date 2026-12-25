"""Schloss Pillnitz in Blender bauen, Verdeckung und Anstrahlung backen, als GLB ins Spiel schreiben.

  Blender -b -P tools/blender/pillnitz/build_pil.py -- wp_mitte [...]

Nutzt den Ablauf der Altstadt (tools/blender/altstadt/build_alt.py) unverändert. Abweichend sind Zielordner, Figuren, die Liste der glatten
Werkstoffe und das Gelände unter dem Schloss (beides steht in godot/scripts/pillnitz.gd)."""
import json
import math
import os
import re
import struct
import sys

sys.dont_write_bytecode = True
HIER = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HIER, os.path.join(HIER, '..', 'altstadt'), os.path.join(HIER, '..', 'landmarks')]
import numpy as np
import build_alt
import figuren
import figuren_pi
import gelaende
import schlank

ZIEL = build_alt.build.ZIEL = os.path.normpath(os.path.join(HIER, '..', '..', '..', 'godot', 'assets', 'models', 'pillnitz'))
os.makedirs(ZIEL, exist_ok=True)
MAN = os.path.join(ZIEL, 'MANIFEST.json')
if not os.path.exists(MAN):
    with open(MAN, 'w') as d:
        d.write('[]')
figuren.FIGUREN.update(figuren_pi.FIG)
_netz = figuren.netz
figuren.netz = lambda fn, n, *a, **k: _netz(fn, getattr(fn, 'nz', n), *a, **k)
try:                                                # der Einbau kennt die Platzhalter der gemeinsamen Figurenbibliothek nicht
    import figurstufen
    figurstufen.laden = lambda: None
except ImportError:
    pass
GD = open(os.path.join(HIER, '..', '..', '..', 'godot', 'scripts', 'pillnitz.gd'), encoding='utf-8').read()
_glatte = schlank.glatte
_i = GD.index('const EIGEN_GLATT')
EIGEN = set(re.findall(r'^\t"(\w+)": \[Color', GD[_i:GD.index('\n}', _i)], re.M))
schlank.glatte = lambda: _glatte() | EIGEN


def senken():
    """Liste SENKEN aus pillnitz.gd: Umriss und Höhenprofil in Hauskoordinaten"""
    t = GD[GD.index('# SENKEN ANFANG'):GD.index('# SENKEN ENDE')]
    t = re.sub(r'#.*', '', t[t.index('['):])
    return json.loads(re.sub(r',(\s*[\]}])', r'\1', t))


class Feld(gelaende.Feld):
    """Gelände wie im Spiel, unter Terrasse, Treppe und Haus abgesenkt (Pillnitz._senken)"""

    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        for f in senken():
            c, s = math.cos(math.radians(f['yaw'])), math.sin(math.radians(f['yaw']))
            dx, dz = self.X - f['x'], self.Z - f['z']
            x, z = c * dx - s * dz, s * dx + c * dz
            m = gelaende._innen([tuple(q) for q in f['poly']], x, z)
            y = np.interp(z, [q[0] for q in f['profil']], [q[1] for q in f['profil']])
            self.h[m] = np.minimum(self.h, y)[m]


gelaende.Feld = Feld


VOR = {}
_schreiben = build_alt.build.lmlib.write_glb


def write_glb(path, nodes, meshes, *a, **k):
    """merkt sich die Dreiecke je Netz vor dem Schreiben, damit später auffällt, wenn eine Stufe des Ablaufs Flächen verwirft"""
    VOR.clear()
    VOR.update({n: sum(len(f[5]) for f in L) for n, L in meshes.items()})
    return _schreiben(path, nodes, meshes, *a, **k)


build_alt.build.lmlib.write_glb = write_glb


def vergleich(pfad):
    roh = open(pfad, 'rb').read()
    j = json.loads(roh[20:20 + struct.unpack('<I', roh[12:16])[0]])
    nach = {m['name']: sum(j['accessors'][q['indices']]['count'] // 3 for q in m['primitives']) for m in j['meshes']}
    ab = {n: (VOR.get(n, 0), nach.get(n, 0)) for n in sorted(set(VOR) | set(nach)) if VOR.get(n, 0) != nach.get(n, 0)}
    print('VERGLEICH %s: %d Netze, %d Dreiecke vorher, %d nachher, abweichend %s' % (os.path.basename(pfad), len(VOR), sum(VOR.values()), sum(nach.values()), ab))


def bauwerk(name):
    build_alt.bauwerk(name)
    datei = sys.modules[name].INFO['file']
    vergleich(os.path.join(ZIEL, datei))
    L = json.load(open(MAN))
    for e in L:
        if e['file'] == datei:
            e['source'] = f'tools/blender/pillnitz/{name}.py'
    json.dump(sorted(L, key=lambda e: e['file']), open(MAN, 'w'), indent=2, ensure_ascii=False)


if __name__ == '__main__':
    try:
        for n in sys.argv[sys.argv.index('--') + 1:]:
            bauwerk(n)
    except Exception:
        # Blender meldet Fehler im Skript sonst mit Rückgabewert 0
        import traceback
        traceback.print_exc()
        sys.exit(1)
