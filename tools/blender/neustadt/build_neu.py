"""Bauten der Inneren Neustadt in Blender bauen, Verdeckung und Anstrahlung backen, als GLB ins Spiel schreiben.

  Blender -b -P tools/blender/neustadt/build_neu.py -- palais_portikus [...]
  python3 tools/blender/neustadt/build_neu.py -- palais_portikus [...]        (ohne Blender, siehe tools/blender/altstadt/ohne_blender.py)

Nutzt den Ablauf der Altstadt (tools/blender/altstadt/build_alt.py) unverändert. Abweichend sind Zielordner, Quellenangabe und die Figuren:
Reliefs aus vielen Gestalten brauchen ein feineres Abtastgitter als einzelne Standbilder (Attribut nz der Figur).
"""
import importlib
import json
import os
import sys

import numpy as np

sys.dont_write_bytecode = True
HIER = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HIER, os.path.join(HIER, '..', 'altstadt'), os.path.join(HIER, '..', 'landmarks')]
try:
    import bpy  # noqa: F401
    BLENDER = True
except ImportError:                                 # Strahlen, Licht und Figuren rechnet dann rechenkern.c
    if os.environ.get('OHNE_BLENDER'):              # Ordner mit ohne_blender.py, solange der Stand der Altstadt noch nicht eingemischt ist
        sys.path.append(os.environ['OHNE_BLENDER'])
    import ohne_blender
    ohne_blender.platzhalter()
    BLENDER = False
import build_alt
import fernstufe
import figuren
import figuren_ab
import figuren_ak
import figuren_bh
import figuren_dk
import figuren_fm
import figuren_jh
import figuren_jp
import figuren_ny
import figuren_sk
import unterseite  # noqa: F401  schließt Vorsprünge von unten

build_alt.build.ZIEL = os.environ.get('NEU_ZIEL') or os.path.join(HIER, '..', '..', '..', 'godot', 'assets', 'models', 'neustadt')
os.makedirs(build_alt.build.ZIEL, exist_ok=True)
_man = os.path.join(build_alt.build.ZIEL, 'MANIFEST.json')
if not os.path.exists(_man):
    with open(_man, 'w') as d:
        d.write('[]')
figuren.FIGUREN.update(figuren_jp.FIG)
figuren.FIGUREN.update(figuren_dk.FIG)
figuren.FIGUREN.update(figuren_sk.FIG)
figuren.FIGUREN.update(figuren_fm.FIG)
figuren.FIGUREN.update(figuren_ak.FIG)
figuren.FIGUREN.update(figuren_ab.FIG)
figuren.FIGUREN.update(figuren_bh.FIG)
figuren.FIGUREN.update(figuren_jh.FIG)
figuren.FIGUREN.update(figuren_ny.FIG)
if not BLENDER:
    ohne_blender.einrichten(build_alt, build_alt.stufen, figuren)
_netz = figuren.netz

def _ohne_hohlraum(V, N, F):
    """Hohlräume im Inneren einer Figur weglassen: nach dem Ausdünnen stoßen sie sonst als Loch durch die Oberfläche"""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    F = np.asarray(F)
    e = np.concatenate([F[:, :2], F[:, 1:]])
    k = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(len(V), len(V))), directed=False)[1][F[:, 0]]
    vol = np.bincount(k, np.einsum('ij,ij->i', V[F[:, 0]], np.cross(V[F[:, 1]], V[F[:, 2]])))
    F = F[(vol[k] > 0) == (vol[np.argmax(np.abs(vol))] > 0)]
    nr, F = np.unique(F, return_inverse=True)
    return V[nr], N[nr], F.reshape(-1, 3)


figuren.netz = lambda fn, n, *a, **k: _ohne_hohlraum(*_netz(fn, getattr(fn, 'nz', n), *a, **k))
try:                                                # altstadt.gd kennt die Platzhalter der gemeinsamen Figurenbibliothek nicht
    import figurstufen
    figurstufen.laden = lambda: None
except ImportError:
    pass


_duenn = build_alt.stufen.ausduennen


def _raster(v, f, ziel):
    """Eckpunkte je Rasterzelle zusammenfassen, bis die Dreieckszahl passt: für dünne, vielteilige Figuren, an denen das Verringern stehen bleibt"""
    v, f = np.asarray(v, float), np.asarray(f)
    z, alt = np.ptp(v, axis=0).max() / 40, (v, f)
    while True:
        i = np.unique(np.round((v - v.min(0)) / z).astype(int), axis=0, return_inverse=True)[1].ravel()
        w = np.zeros((i.max() + 1, 3))
        np.add.at(w, i, v)
        w /= np.bincount(i)[:, None]
        g = i[f]
        g = g[(g[:, 0] != g[:, 1]) & (g[:, 1] != g[:, 2]) & (g[:, 0] != g[:, 2])]
        g = g[np.unique(np.sort(g, 1), axis=0, return_index=True)[1]] if len(g) else g
        if len(g) < 12:
            return alt
        alt = w, g
        if len(g) <= 1.5 * ziel:
            return alt
        z *= 1.15


def ausduennen(v, f, ziel):
    """In Schritten von höchstens 1:12. In einem Zug auf weniger als etwa ein halbes Prozent gab Blender das volle Netz zurück
    (Wappen am Finanzministerium: 36.000 Dreiecke in der Weitstufe)"""
    while len(f) > ziel * 12:
        n = len(f)
        v, f = _duenn(v, f, n // 12)
        if len(f) > n // 2:
            v, f = _raster(v, f, ziel)
            break
    v, f = _duenn(v, f, ziel)
    if len(f) > 4 * ziel + 40:
        v, f = _raster(v, f, ziel)
    if len(f) > 4 * ziel + 40:
        raise RuntimeError(f'Ausdünnen endet bei {len(f)} Dreiecken, Ziel {ziel}')
    return v, f


build_alt.stufen.ausduennen = ausduennen
class _Zahlen:
    """numpy für build.py. Dort ist die hellste Zone jedes Modells der Bezug der Anstrahlung. Bauten aus mehreren Modellen brauchen denselben
    Wert (INFO 'flutref'), sonst springt die Helligkeit an den Fugen"""
    fest = None

    def __getattr__(self, n):
        return getattr(np, n)

    def percentile(self, a, q):
        w = np.percentile(a, q)
        if q == 95:
            print(f'   Bezug der Anstrahlung {w:.4g}' + (f', fest {self.fest:.4g}' if self.fest else ''))
        return self.fest if q == 95 and self.fest else w


zahlen = build_alt.build.np = _Zahlen()
_bauen = build_alt.stufen.bauen


def _bauen_neu(mod, figs, *a, **k):
    F = fernstufe.Fernfiguren(figs, mod.INFO.get('grobfig'))
    build_alt.stufen.figur_ziel = F.ziel
    return _bauen(mod, F, *a, **k)


build_alt.stufen.bauen = _bauen_neu


def bauwerk(name):
    zahlen.fest = importlib.import_module(name).INFO.get('flutref')
    build_alt.bauwerk(name)
    datei = sys.modules[name].INFO['file']
    man = os.path.join(build_alt.build.ZIEL, 'MANIFEST.json')
    L = json.load(open(man))
    for e in L:
        if e['file'] == datei:
            e['source'] = f'tools/blender/neustadt/{name}.py'
    json.dump(sorted(L, key=lambda e: e['file']), open(man, 'w'), indent=2, ensure_ascii=False)


if __name__ == '__main__':
    try:
        for n in sys.argv[sys.argv.index('--') + 1:]:
            bauwerk(n)
    except Exception:
        # Blender meldet Fehler im Skript sonst mit Rückgabewert 0
        import traceback
        traceback.print_exc()
        sys.exit(1)
