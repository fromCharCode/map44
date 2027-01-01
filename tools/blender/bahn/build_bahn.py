"""Bahnhöfe, Züge und Lokomotiven bauen, gleicher Ablauf wie bei den modernen Bauten (../moderne/build_mod.py).

  Blender -b -P tools/blender/bahn/build_bahn.py -- zug_lok [...]

Je Bauwerk ein Modul in diesem Ordner mit INFO, bau() und, wenn Lampen gebacken werden, strahler(). Die Modelle landen in
godot/assets/models/bahn. Mit OHNE_BLENDER=1 rechnet der C-Kern (ohne_blender.py) statt Blender.
"""
import json
import os
import sys

sys.dont_write_bytecode = True
HIER = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HIER, os.path.join(HIER, '..', 'moderne'), os.path.join(HIER, '..', 'altstadt'), os.path.join(HIER, '..', 'landmarks')]
import build_mod  # noqa: E402

ZIEL = os.environ.get('MOD_ZIEL') or os.path.join(HIER, '..', '..', '..', 'godot', 'assets', 'models', 'bahn')
build_alt = build_mod.build_alt
build_alt.build.ZIEL = ZIEL
_gelaende = build_alt.netz_objekt


def netz_objekt(name, V, F):
    """Fahrzeuge stehen an vielen Orten, und das Höhenmodell läuft als Böschung durch den Bahnhof Neustadt, wo das Spiel es abträgt. Module
    mit INFO 'boden' bekommen deshalb zum Backen eine Ebene statt des echten Geländes"""
    if name == 'boden' and 'boden' in build_alt.AKT['info']:
        return build_alt._netz(name, V, F)
    return _gelaende(name, V, F)


build_alt.build.netz_objekt = netz_objekt


def bauwerk(name):
    os.makedirs(ZIEL, exist_ok=True)
    man = os.path.join(ZIEL, 'MANIFEST.json')
    if not os.path.exists(man):
        open(man, 'w').write('[]')
    build_mod.bauwerk(name)
    L = json.load(open(man))
    for e in L:
        if e['file'] == sys.modules[name].INFO['file']:
            e['source'] = f'tools/blender/bahn/{name}.py'
    json.dump(L, open(man, 'w'), indent=2, ensure_ascii=False)


if __name__ == '__main__':
    try:
        for n in sys.argv[sys.argv.index('--') + 1:]:
            bauwerk(n)
    except Exception:
        import traceback
        traceback.print_exc()
        sys.exit(1)
