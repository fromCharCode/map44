"""Kirchen in Löbtau bauen: python3 tools/loebtau/kirchen/bauen.py -- frieden [...]   (NumPy genügt, Blender ist nicht nötig)

Nutzt den Ablauf der Stadtteilkirchen (tools/blender/kirchen/build_kirchen.py): Verdeckung backen, Fernstufen und Umrissstufe rechnen, GLB schreiben.
Nur der Zielordner und das Verzeichnis der Bauskripte sind andere.
"""
import json
import os
import sys

sys.dont_write_bytecode = True
HIER = os.path.dirname(os.path.abspath(__file__))
WURZEL = os.path.join(HIER, '..', '..', '..')
sys.path[:0] = [HIER, os.path.join(WURZEL, 'tools', 'blender', 'kirchen')]
import build_kirchen as B
import figuren_lk

B.figuren.FIGUREN.update(figuren_lk.FIGUREN)

B.build.ZIEL = os.path.join(WURZEL, 'godot', 'assets', 'models', 'loebtau', 'kirchen')
B._man = os.path.join(B.build.ZIEL, 'MANIFEST.json')
if not os.path.exists(B._man):
    with open(B._man, 'w') as d:
        d.write('[]')

if __name__ == '__main__':
    try:
        for n in sys.argv[sys.argv.index('--') + 1:]:
            B.bauwerk(n)
            L = json.load(open(B._man))
            for e in L:
                if e['file'] == B.STAND['mod'].INFO['file']:
                    e['source'] = f'tools/loebtau/kirchen/{n}.py'
            json.dump(L, open(B._man, 'w'), indent=2, ensure_ascii=False)
    except Exception:
        import traceback
        traceback.print_exc()
        sys.exit(1)
