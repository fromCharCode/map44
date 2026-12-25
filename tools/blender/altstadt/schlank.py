"""Nimmt Teilnetzen ohne Texturbedarf (glatte Werkstoffe aus altstadt.gd) die UV- und Farbdaten und fasst gleiche Punkte zusammen.

Glas, Stein, Putz und Dach brauchen beides für ihre Shader; Eisen, Sprossen, Rohre und Türen haben nur Farbe und Rauheit. Das spart
je nach Bauwerk 10 bis 20 Prozent Datei und Grafikspeicher, das Bild bleibt gleich. Aufruf: python schlank.py datei.glb [...]
"""
import json
import os
import re
import struct
import sys
import numpy as np

HIER = os.path.dirname(os.path.realpath(__file__))
TYP = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
TEILE = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}


def glatte():
    t = open(os.path.join(HIER, '../../../godot/scripts/altstadt.gd'), encoding='utf-8').read()
    i = t.index('const GLATT := {')
    return set(re.findall(r'^\t"(\w+)": \[Color', t[i:t.index('\n}', i)], re.M)) | {'Kollision'}


def schlank(pfad):
    b = open(pfad, 'rb').read()
    n = struct.unpack('<I', b[12:16])[0]
    j = json.loads(b[20:20 + n])
    roh = b[20 + n + 8:]
    G = glatte()
    namen = [m['name'] for m in j['materials']]
    alt = j['accessors']

    def lies(i):
        a, v = alt[i], j['bufferViews'][alt[i]['bufferView']]
        k = TEILE[a['type']]
        d = np.frombuffer(roh, TYP[a['componentType']], a['count'] * k, v.get('byteOffset', 0) + a.get('byteOffset', 0))
        return d.reshape(-1, k) if k > 1 else d

    neu, sichten, daten, karte = [], [], bytearray(), {}

    def leg(d, a, ziel):
        while len(daten) % 4:
            daten.append(0)
        sichten.append({'buffer': 0, 'byteOffset': len(daten), 'byteLength': d.nbytes, 'target': ziel})
        daten.extend(d.tobytes())
        e = {k: v for k, v in a.items() if k not in ('bufferView', 'byteOffset', 'count', 'componentType')}
        e.update(bufferView=len(sichten) - 1, componentType={v: k for k, v in TYP.items()}[d.dtype.type], count=len(d))
        neu.append(e)
        return len(neu) - 1

    for m in j['meshes']:
        for p in m['primitives']:
            A, idx = p['attributes'], p['indices']
            if namen[p['material']] in G and set(A) - {'POSITION', 'NORMAL'}:
                q = tuple(A.get(k) for k in ('POSITION', 'NORMAL')) + (idx, 'x')
                if q not in karte:
                    P, N = lies(A['POSITION']), lies(A['NORMAL']) if 'NORMAL' in A else None
                    I = lies(idx).astype(np.int64)
                    S = np.concatenate([np.round(P * 4000), np.round(N * 100)], 1).astype(np.int64) if N is not None else np.round(P * 4000).astype(np.int64)
                    _, erst, zu = np.unique(S, axis=0, return_index=True, return_inverse=True)
                    ordn = np.argsort(erst)                        # alte Reihenfolge behalten, sie ist für die Grafikkarte sortiert
                    rang = np.empty_like(ordn)
                    rang[ordn] = np.arange(len(ordn))
                    I = rang[zu.reshape(-1)][I]
                    erst = erst[ordn]
                    I = I.astype(np.uint16 if len(erst) < 65535 else np.uint32)
                    aus = {'POSITION': leg(P[erst].copy(), alt[A['POSITION']], 34962)}
                    if N is not None:
                        aus['NORMAL'] = leg(N[erst].copy(), alt[A['NORMAL']], 34962)
                    karte[q] = (aus, leg(I, alt[idx], 34963))
                p['attributes'], p['indices'] = dict(karte[q][0]), karte[q][1]
            else:
                for k in list(A) + ['']:
                    i = idx if k == '' else A[k]
                    if i not in karte:
                        karte[i] = leg(lies(i).copy(), alt[i], 34963 if k == '' else 34962)
                    if k == '':
                        p['indices'] = karte[i]
                    else:
                        A[k] = karte[i]
    while len(daten) % 4:
        daten.append(0)
    j['accessors'], j['bufferViews'], j['buffers'] = neu, sichten, [{'byteLength': len(daten)}]
    t = json.dumps(j, separators=(',', ':'), ensure_ascii=False).encode()
    t += b' ' * (-len(t) % 4)
    c = struct.pack('<III', 0x46546C67, 2, 28 + len(t) + len(daten)) + struct.pack('<II', len(t), 0x4E4F534A) + t + struct.pack('<II', len(daten), 0x004E4942) + bytes(daten)
    if len(c) < len(b):
        open(pfad, 'wb').write(c)
    return len(b) / 1e6, len(c) / 1e6


if __name__ == '__main__':
    for f in sys.argv[1:]:
        a, c = schlank(f)
        print('%-26s %5.1f -> %5.1f MB' % (os.path.basename(f), a, c))
