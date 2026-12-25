"""Moderne Bauten in Blender bauen, Verdeckung und Lampenlicht backen, als GLB ins Spiel schreiben.

  python3 tools/blender/moderne/build_mod.py -- kulturpalast [...]        (mit NumPy und C-Compiler, siehe ohne_blender.py)
  Blender -b -P tools/blender/moderne/build_mod.py -- kulturpalast [...]

Nutzt den Ablauf der Altstadt (tools/blender/altstadt/build_alt.py) unverändert, nur Zielordner und Quellenangabe weichen ab.
Je Bauwerk ein Modul mit INFO, bau() und strahler(): Letzteres nennt hier die Lampen in Räumen und Untersichten.
"""
import json
import os
import sys

sys.dont_write_bytecode = True
HIER = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HIER, os.path.join(HIER, '..', 'altstadt')]
import numpy as np
try:
    if os.environ.get('OHNE_BLENDER'):              # Blenders eigenes Python brächte bpy mit
        raise ImportError
    import bpy  # noqa: F401
    BLENDER = True
except ImportError:                                 # ohne Blender: Strahlen, Licht und Figuren rechnet rechenkern.c
    import ohne_blender
    ohne_blender.platzhalter()
    BLENDER = False
import build_alt
import figuren
import pflanzen
from figuren import H, Sitzend, V3

build_alt.build.ZIEL = os.environ.get('MOD_ZIEL') or os.path.join(HIER, '..', '..', '..', 'godot', 'assets', 'models', 'moderne')
if not BLENDER and not hasattr(build_alt, 'BLENDER'):       # neuere Fassungen von build_alt.py richten sich selbst ein
    ohne_blender.einrichten(build_alt, build_alt.stufen, figuren)

# Figurengruppe über dem Bahnhofsportal: Saxonia hält den Stab in der erhobenen Rechten, daneben sitzen Wissenschaft und Technik
figuren.FIGUREN.update({
    'mo_saxonia': H(47, 1, kopf='locken', mantel=1, armr=(V3(.19, .70, -.04), V3(.25, .88, -.12)), arml=(V3(-.18, .60, -.02), V3(-.17, .45, -.13)), dreh=.10, schritt=.07),
    'mo_sitz_l': Sitzend(48, 1),
    'mo_sitz_r': Sitzend(49, -1),
})

_figuren = build_alt.build.figuren_bauen


def figuren_bauen():
    """Neben den Figuren (Abstandsfunktionen) gibt es Stabwerke wie die Hallenbinder: teile() des Moduls liefert ihre Netze fertig.
    Sie stehen an vielen Stellen, deshalb bekommen sie einen gleichmäßigen Wert für Verdeckung und Lampenlicht"""
    geo = build_alt.AKT['geo']
    netze = {}
    for nm, t in getattr(build_alt.AKT.get('modul'), 'teile', dict)().items():
        if not any(i[0] == nm for i in geo.inst):
            continue
        T = list(t.merge().values())
        off = np.cumsum([0] + [len(x[0]) for x in T])
        V, N, U, C = (np.concatenate([x[k] for x in T]) for k in range(4))
        F = np.concatenate([x[4] + o for x, o in zip(T, off)])
        C = C.copy()
        C[:, 0], C[:, 3] = .78, .50
        netze[nm] = (V, N, F, C)
    alle, mat = geo.inst, geo.figmat
    # Die Figuren rechnet der Ablauf der Altstadt, dafür die Stabwerke kurz ausblenden
    bleibt = [i for i, e in enumerate(alle) if e[0] not in netze]
    geo.inst, geo.figmat = [alle[i] for i in bleibt], {k: mat[i] for k, i in enumerate(bleibt) if i in mat}
    try:
        out = dict(_figuren()) if geo.inst else {}
    finally:
        geo.inst, geo.figmat = alle, mat
    out.update(netze)
    return out


build_alt.build.figuren_bauen = figuren_bauen


def bauwerk(name):
    build_alt.AKT['modul'] = __import__(name)
    pflanzen.LISTE.clear()
    build_alt.bauwerk(name)
    datei = sys.modules[name].INFO['file']
    pflanzen.schreibe(datei, sys.modules[name].INFO.get('mitte', (0.0, 0.0)), build_alt.build.ZIEL)
    man = os.path.join(build_alt.build.ZIEL, 'MANIFEST.json')
    L = json.load(open(man))
    for e in L:
        if e['file'] == datei:
            e['source'] = f'tools/blender/moderne/{name}.py'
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
