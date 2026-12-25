"""Heizkraftwerk Nossener Brücke bauen, Verdeckung backen, als GLB ins Spiel schreiben. Braucht nur Python mit NumPy:

  python3 tools/loebtau/kraftwerk/build_kraftwerk.py -- hkw [...]

Nutzt den Ablauf der Altstadt (tools/blender/altstadt/build_alt.py) mit eigenem Zielordner und eigenen Bauskripten.
"""
import json
import os
import sys

sys.dont_write_bytecode = True
HIER = os.path.dirname(os.path.abspath(__file__))
B = os.path.join(HIER, '..', '..', 'blender')
sys.path[:0] = [HIER, os.path.join(B, 'moderne'), os.path.join(B, 'altstadt'), os.path.join(B, 'landmarks')]
import ohne_blender
ohne_blender.platzhalter()
import numpy as np
import build_alt
import figuren
import stufen

build = build_alt.build
build.ZIEL = os.path.join(HIER, '..', '..', '..', 'godot', 'assets', 'models', 'loebtau', 'kraftwerk')
os.makedirs(build.ZIEL, exist_ok=True)
_man = os.path.join(build.ZIEL, 'MANIFEST.json')
if not os.path.exists(_man):
    with open(_man, 'w') as d:
        d.write('[]')
ohne_blender.einrichten(build_alt, stufen, figuren)


class Naechste:
    """wie ohne_blender.Naechste, aber ohne SciPy: Die Netze sind klein, blockweises Suchen dauert Sekunden"""

    def __init__(self, V, N, W):
        self.V, self.N, self.W = np.asarray(V, np.float32), N, W

    def __call__(self, V, N, k=6):
        k, aus = min(k, len(self.V)), np.empty((len(V), self.W.shape[1]))
        q = (self.V ** 2).sum(1)
        for i in range(0, len(V), 512):
            P = np.asarray(V[i:i + 512], np.float32)
            D = np.maximum((P ** 2).sum(1)[:, None] + q - 2 * P @ self.V.T, 0)
            j = np.argpartition(D, k - 1, 1)[:, :k]
            d2 = np.take_along_axis(D, j, 1)
            g = np.maximum(.02, np.einsum('ijk,ik->ij', self.N[j], N[i:i + 512])) ** 2 / (d2 + .01)
            aus[i:i + 512] = np.einsum('ij,ijk->ik', g, self.W[j]) / g.sum(1)[:, None]
        return aus


stufen.Naechste = Naechste
try:                                                # die Bauten haben keine Figuren, die Bibliothek bleibt zu
    import figurstufen
    figurstufen.laden = lambda: None
except ImportError:
    pass


def bauwerk(name):
    build_alt.bauwerk(name)
    datei = __import__(name).INFO['file']
    L = json.load(open(_man))
    for e in L:
        if e['file'] == datei:
            e.update(source=f'tools/loebtau/kraftwerk/{name}.py')
    json.dump(sorted(L, key=lambda e: e['file']), open(_man, 'w'), indent=2, ensure_ascii=False)


if __name__ == '__main__':
    try:
        for n in sys.argv[sys.argv.index('--') + 1:]:
            bauwerk(n)
    except Exception:
        import traceback
        traceback.print_exc()
        sys.exit(1)
