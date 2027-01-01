"""Straßenbahnmuseum, Wagen und Betriebshof bauen, gleicher Ablauf wie bei den Bahnbauten (../bahn/build_bahn.py).

  Blender -b -P tools/blender/strassenbahn/build_strab.py -- tw_309 halle_museum [...]

Die Wagen stehen als Maße in wagen.py, je Eintrag entsteht hier ein Modul mit INFO, bau() und strahler(). Gebäude sind eigene Dateien.
Die Modelle landen in godot/assets/models/strassenbahn.
"""
import importlib
import json
import os
import sys
import types

sys.dont_write_bytecode = True
HIER = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault('MOD_ZIEL', os.path.join(HIER, '..', '..', '..', 'godot', 'assets', 'models', 'strassenbahn'))
sys.path[:0] = [HIER, os.path.join(HIER, '..', 'bahn')]
import numpy as np  # noqa: E402
import build_bahn  # noqa: E402
import wagen  # noqa: E402

ZIEL = os.environ['MOD_ZIEL']


def modul(name):
    # zelle unendlich: ein Netz je Wagen. Ein Raster mit Grenze im Ursprung zerlegte ihn in Viertel und vervierfachte die Zeichenaufrufe
    c = wagen.WAGEN[name]
    m = types.ModuleType(name)
    m.INFO = {'file': name + '.glb', 'teilhoehe': 99.0, 'zelle': float('inf'), 'boden': -.02, 'ao_weite': 2.0, 'notes': 'Eigenes Modell nach Maßen der Typenübersicht und Fotos'}
    m.bau = lambda: wagen.Wagen(c).bau()
    m.strahler = lambda: wagen.strahler(c)
    sys.modules[name] = m



def uv_nachtragen(g):
    """Laibungen kommen ohne Texturkoordinaten aus dem Baukasten. Das Ziegelmuster rechnet daraus die Neigung der Oberfläche, bei lauter Nullen
    entsteht ein unendlich heller Bildpunkt, den das Nachleuchten zu einem weißen Fleck aufbläht. Solche Dreiecke erhalten Koordinaten in Metern"""
    for key, L in g.ch.items():
        for i, (V, N, U, C, F) in enumerate(L):
            V, N, U, C, F = (np.asarray(a) for a in (V, N, U, C, F))
            p, t = V[F], U[F]
            kreuz = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
            a, b = t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]
            leer = (np.linalg.norm(kreuz, axis=1) > 1e-7) & (np.abs(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]) < 1e-7)
            if not leer.any():
                continue
            f = F[leer].reshape(-1)
            n = np.repeat(np.abs(kreuz[leer]), 3, axis=0)
            q = V[f]
            waagerecht = n[:, 1] > np.maximum(n[:, 0], n[:, 2])
            u = np.where(waagerecht | (n[:, 2] >= n[:, 0]), q[:, 0], q[:, 2])
            v = np.where(waagerecht, q[:, 2], q[:, 1])
            k = len(V)
            L[i] = (np.concatenate([V, q]), np.concatenate([N, N[f]]), np.concatenate([U, np.stack([u, v], 1)]), np.concatenate([C, C[f]]),
                    np.concatenate([F[~leer], np.arange(k, k + len(f)).reshape(-1, 3)]))
    return g


def gebaeude(name):
    m = importlib.import_module(name)
    bau = m.bau
    m.bau = lambda: uv_nachtragen(bau())


if __name__ == '__main__':
    try:
        for n in sys.argv[sys.argv.index('--') + 1:]:
            if n in wagen.WAGEN:
                modul(n)
            else:
                gebaeude(n)
            build_bahn.bauwerk(n)
        man = os.path.join(ZIEL, 'MANIFEST.json')
        L = json.load(open(man))
        for e in L:
            n = e['file'][:-4]
            e['source'] = 'tools/blender/strassenbahn/' + ('wagen.py' if n in wagen.WAGEN else n + '.py')
        json.dump(L, open(man, 'w'), indent=2, ensure_ascii=False)
    except Exception:
        import traceback
        traceback.print_exc()
        sys.exit(1)
