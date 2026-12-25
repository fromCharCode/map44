"""Normalen einer GLB-Datei als 16-Bit-Werte ablegen: 8 statt 12 Byte je Eckpunkt, ohne sichtbaren Unterschied.

Godot rechnet Normalen beim Import ohnehin auf 2 x 16 Bit um. Aufruf: python3 glb_packen.py datei.glb […]"""
import json
import struct
import sys
import numpy as np


def packen(path):
    roh = open(path, 'rb').read()
    n = struct.unpack('<I', roh[12:16])[0]
    j, bin_ = json.loads(roh[20:20 + n]), roh[28 + n:]
    norm = {}
    for m in j['meshes']:
        for p in m['primitives']:
            i = p['attributes'].get('NORMAL')
            if i is not None and j['accessors'][i]['componentType'] == 5126:
                norm[j['accessors'][i]['bufferView']] = i
    if not norm:
        return False
    buf = bytearray()
    for i, w in enumerate(j['bufferViews']):
        a = w.get('byteOffset', 0)
        b = bin_[a:a + w['byteLength']]
        if i in norm:
            v = np.frombuffer(b, np.float32).reshape(-1, 3)
            q = np.zeros((len(v), 4), np.int16)                    # vierter Wert füllt auf 8 Byte auf
            q[:, :3] = np.round(np.clip(v, -1, 1) * 32767)
            b = q.tobytes()
            j['accessors'][norm[i]].update(componentType=5122, normalized=True)
            for k in ('min', 'max'):
                j['accessors'][norm[i]].pop(k, None)
            w['byteStride'] = 8
        buf.extend(bytes(-len(buf) % 4))
        w['byteOffset'], w['byteLength'] = len(buf), len(b)
        buf.extend(b)
    buf.extend(bytes(-len(buf) % 4))
    j['buffers'] = [{'byteLength': len(buf)}]
    j['extensionsUsed'] = sorted(set(j.get('extensionsUsed', [])) | {'KHR_mesh_quantization'})
    q = json.dumps(j, separators=(',', ':')).encode()
    q += b' ' * (-len(q) % 4)
    with open(path, 'wb') as d:
        d.write(struct.pack('<4sII', b'glTF', 2, 28 + len(q) + len(buf)) + struct.pack('<I4s', len(q), b'JSON') + q + struct.pack('<I4s', len(buf), b'BIN\0') + buf)
    return True


if __name__ == '__main__':
    for p in sys.argv[1:]:
        packen(p)
