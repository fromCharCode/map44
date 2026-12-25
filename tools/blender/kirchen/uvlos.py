"""Nimmt fertigen GLB-Dateien der Kirchen Eckpunktdaten, die im Spiel nichts bewirken.

Zwei Fälle, beide ohne Einfluss auf das Bild:
  * Einfache Werkstoffe (EINFACH in kirchen.gd) haben nur Farbe und Rauheit, sie brauchen weder UV noch Vertexfarbe.
  * landmark_stone.gdshader liest die UV nur für Fugen (Vertexfarbe G > 0), Blechfalze und Figuren. Gesimse, Säulen und Profile
    tragen G = 0. Sie kommen deshalb in ein eigenes Teilnetz ohne UV, sofern sich der zusätzliche Zeichenaufruf lohnt.

Aufruf: python3 uvlos.py datei.glb [...]
"""
import json
import os
import re
import struct
import sys

import numpy as np

HIER = os.path.dirname(os.path.realpath(__file__))
TYP = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
TEILE = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}
LOHNT = 800                                         # ab so vielen Eckpunkten ohne Fugen wird geteilt


def werkstoffe():
    """-> einfache Werkstoffe, Werkstoffe mit Fugen, die ohne Fugen keine UV brauchen"""
    t = open(os.path.join(HIER, '../../../godot/scripts/kirchen.gd'), encoding='utf-8').read()

    def block(nm):
        i = t.index('const ' + nm + ' := {')
        return t[i:t.index('\n}', i)]
    einfach = set(re.findall(r'^\t"(\w+)": \[Color', block('EINFACH'), re.M))
    stein = {m[1] for m in re.finditer(r'^\t"(\w+)": \[\[.*$', block('FLAECHEN'), re.M)
             if not float((re.search(r'"falz": ([\d.]+)', m[0]) or [0, 0])[1]) and '"figur"' not in m[0]}
    return einfach, stein


def entlasten(pfad):
    roh = open(pfad, 'rb').read()
    n = struct.unpack('<I', roh[12:16])[0]
    j, b = json.loads(roh[20:20 + n]), roh[28 + n:]
    alt, sicht = j['accessors'], j['bufferViews']
    einfach, stein = werkstoffe()
    namen = [m['name'] for m in j['materials']]
    neu, sichten, daten, karte = [], [], bytearray(), {}

    def lies(i):
        a, v = alt[i], sicht[alt[i]['bufferView']]
        k, t = TEILE[a['type']], np.dtype(TYP[a['componentType']])
        s = v.get('byteStride', k * t.itemsize)
        d = np.frombuffer(b, np.uint8, s * (a['count'] - 1) + k * t.itemsize, v.get('byteOffset', 0) + a.get('byteOffset', 0))
        return np.lib.stride_tricks.as_strided(d, (a['count'], k * t.itemsize), (s, 1)).copy().view(t)

    def leg(d, a, ziel):
        daten.extend(bytes(-len(daten) % 4))
        w = d.shape[1] * d.itemsize
        s = -(-w // 4) * 4 if ziel == 34962 else w
        q = np.zeros((len(d), s), np.uint8)
        q[:, :w] = np.ascontiguousarray(d).view(np.uint8).reshape(len(d), w)
        sichten.append({'buffer': 0, 'byteOffset': len(daten), 'byteLength': q.nbytes, 'target': ziel, **({'byteStride': s} if s != w else {})})
        daten.extend(q.tobytes())
        e = {k: v for k, v in a.items() if k not in ('bufferView', 'byteOffset', 'count', 'min', 'max')}
        e.update(bufferView=len(sichten) - 1, count=len(d), componentType=next(k for k, v in TYP.items() if v == d.dtype.type))
        if 'min' in a and ziel == 34962:
            e.update(min=d.min(0).tolist(), max=d.max(0).tolist())
        neu.append(e)
        return len(neu) - 1

    def teil(p, F, ohne):
        """Teilnetz aus den Dreiecken F, ohne die genannten Eckpunktdaten; gleiche Punkte fallen zusammen"""
        A = {k: lies(i) for k, i in p['attributes'].items() if k not in ohne}
        S = np.concatenate([np.ascontiguousarray(d).view(np.uint8).reshape(len(d), -1) for d in A.values()], 1)
        S = S[F.ravel()]
        _, erst, zu = np.unique(np.ascontiguousarray(S).view([('', f'V{S.shape[1]}')]).ravel(), return_index=True, return_inverse=True)
        o = np.argsort(erst)                        # alte Reihenfolge behalten, sie ist für die Grafikkarte sortiert
        rang = np.empty_like(o)
        rang[o] = np.arange(len(o))
        wo = F.ravel()[erst[o]]
        I = rang[zu.ravel()].astype(np.uint16 if len(o) < 65535 else np.uint32)[:, None]
        q = {k: v for k, v in p.items() if k not in ('attributes', 'indices')}
        q['attributes'] = {k: leg(d[wo], alt[p['attributes'][k]], 34962) for k, d in A.items()}
        q['indices'] = leg(I, alt[p['indices']], 34963)
        return q

    def flaeche(p):
        nm, A = namen[p['material']], p['attributes']
        F = lies(p['indices']).astype(np.int64).reshape(-1, 3)
        if nm in einfach:
            return [teil(p, F, ('TEXCOORD_0', 'COLOR_0'))]
        if nm in stein and 'TEXCOORD_0' in A and 'COLOR_0' in A:
            glatt = (lies(A['COLOR_0'])[:, 1] == 0)[F].all(1)
            if glatt.all():
                return [teil(p, F, ('TEXCOORD_0',))]
            if len(np.unique(F[glatt])) >= LOHNT:
                return [teil(p, F[~glatt], ()), teil(p, F[glatt], ('TEXCOORD_0',))]
        return [teil(p, F, ())]

    for m in j['meshes']:
        L = []
        for p in m['primitives']:
            q = json.dumps([p['attributes'], p['indices'], p.get('material')], sort_keys=True)
            if q not in karte:
                karte[q] = flaeche(p)
            L += [json.loads(json.dumps(e)) for e in karte[q]]
        m['primitives'] = L
    daten.extend(bytes(-len(daten) % 4))
    j['accessors'], j['bufferViews'], j['buffers'] = neu, sichten, [{'byteLength': len(daten)}]
    t = json.dumps(j, separators=(',', ':'), ensure_ascii=False).encode()
    t += b' ' * (-len(t) % 4)
    c = struct.pack('<4sII', b'glTF', 2, 28 + len(t) + len(daten)) + struct.pack('<I4s', len(t), b'JSON') + t + struct.pack('<I4s', len(daten), b'BIN\0') + bytes(daten)
    with open(pfad, 'wb') as d:
        d.write(c)
    return len(roh) / 1e6, len(c) / 1e6


if __name__ == '__main__':
    for f in sys.argv[1:]:
        print('%-26s %5.2f -> %5.2f MB' % (os.path.basename(f), *entlasten(f)))
